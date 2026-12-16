"""dashboard.py (Member 4)  -  run:  streamlit run dashboard.py

The dashboard does NOT simulate anything itself. It only CALLS the other members' functions
(run_simulation / performance.*) and shows what they return."""
import io
import json
import sys
from copy import deepcopy
from dataclasses import asdict
from pathlib import Path

import numpy as np

import streamlit as st
import streamlit.components.v1 as components

REAL_PROJECT_DIR = Path(__file__).resolve().parents[2] / "FHSS-Project"
sys.path.insert(0, str(REAL_PROJECT_DIR))

from performance import (calculate_ber, simulate_ber_vs_snr, run_four_scenarios,
                         simulate_ber_vs_num_frequencies)
from config import DEFAULT_CONFIG as SYSTEM_DEFAULT_CONFIG
from system_simulation import run_simulation
from theme import CSS, HOME_CSS
from home import bg_css
from widgets import topbar, link_quality, scenario_list, build_visual, visuals_html, TIPS
from visualizations.performance_plots import (plot_ber_vs_snr, plot_scenarios,
                                              plot_ber_vs_num_frequencies, plot_spectrogram)

# ---------------- config from the real Member 1 module ----------------
BASE_CONFIG = asdict(SYSTEM_DEFAULT_CONFIG)
MAX_FREQUENCIES = len(BASE_CONFIG["carrier_frequencies"])

PAGES = [("Single run", ":material/graphic_eq:"), ("BER vs SNR", ":material/show_chart:"),
         ("Scenarios", ":material/shield:"), ("Frequencies", ":material/equalizer:")]
MODES = ["Visitor", "Researcher"]
BITS_OPTIONS = [5000, 20000, 50000, 100000]
WIDGET_DEFAULTS = {"w_bits": min(BITS_OPTIONS, key=lambda o: abs(o - BASE_CONFIG["num_bits"])), "w_nf": int(BASE_CONFIG["num_frequencies"]),
                   "w_bph": int(BASE_CONFIG["bits_per_hop"]), "w_snr": int(BASE_CONFIG["snr_db"]),
                   "w_jam": bool(BASE_CONFIG["interference_enabled"]),
                   "w_jsr": int(BASE_CONFIG["jammer_power"]), "w_seed": int(BASE_CONFIG["pn_seed"])}

st.set_page_config(page_title="FHSS Studio", page_icon="📡", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
S = st.session_state
S.setdefault("mode", "Visitor"); S.setdefault("screen", "home"); S.setdefault("page", PAGES[0][0]); S.setdefault("sel", "FHSS + Jammer")
for k, v in WIDGET_DEFAULTS.items():
    S.setdefault(k, v)


def go(screen, page=None):
    S["screen"] = screen
    if page:
        S["page"] = page


def reset_values():
    for k, v in WIDGET_DEFAULTS.items():
        S[k] = v


# ---------------- cached calls into the team's modules ----------------
def spectrogram_data(res, cfg, vis):
    """Slice the first hops of the received signal for the spectrogram (nothing is simulated here)."""
    tx, ch = res["tx"], res["channel"]
    rx = np.asarray(ch["received_signal"], dtype=float)
    t = np.asarray(tx["time"], dtype=float)
    fs = 1.0 / float(t[1] - t[0]) if len(t) > 1 else float(cfg["sampling_frequency"])
    sph = len(rx) / len(tx["tx_bits"]) * cfg["bits_per_hop"]
    nh = len(vis["hops"]); L = int(round(nh * sph)); freqs = np.asarray(tx["carrier_frequencies"], dtype=float)
    return {"x": rx[:L], "fs": fs, "sph": sph, "jam": vis["jam"], "fmax": float(freqs.max()),
            "jam_f": float(cfg["jammer_frequency"]),
            "hops_f": [float(freqs[h]) for h in vis["hops"]]}


@st.cache_data(show_spinner=False)
def c_single(key):
    cfg = json.loads(key)
    res = run_simulation(cfg)
    perf = res.get("performance") or calculate_ber(res["tx"]["tx_bits"], res["rx"]["rx_bits"])
    vis = build_visual(res, cfg)
    return perf, vis, spectrogram_data(res, cfg, vis)


@st.cache_data(show_spinner=False)
def c_snr(key, snrs):
    cfg = json.loads(key); fixed = dict(cfg, num_frequencies=1)
    return (list(simulate_ber_vs_snr(cfg, list(snrs))["ber_values"]),
            list(simulate_ber_vs_snr(fixed, list(snrs))["ber_values"]))


@st.cache_data(show_spinner=False)
def c_scen(key):
    return run_four_scenarios(json.loads(key))


@st.cache_data(show_spinner=False)
def c_freq(key, counts):
    r = simulate_ber_vs_num_frequencies(json.loads(key), list(counts))
    return list(r["freq_counts"]), list(r["ber_values"])


def png(fig):
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=170, bbox_inches="tight"); return buf.getvalue()


def csv(header, rows):
    return "\n".join([",".join(header)] + [",".join(str(v) for v in r) for r in rows]).encode()


def downloads(name, fig, data, key):
    """PNG of the figure + CSV of the numbers behind it."""
    c1, c2, _ = st.columns([1, 1, 3])
    c1.download_button("Save image", png(fig), file_name=name + ".png", mime="image/png", icon=":material/image:",
                       key="dl_png_" + key, use_container_width=True)
    c2.download_button("Save CSV", data, file_name=name + ".csv", mime="text/csv", icon=":material/download:",
                       key="dl_csv_" + key, use_container_width=True)


# ---------------- screens ----------------
def home():
    st.markdown(bg_css(), unsafe_allow_html=True)
    st.markdown(HOME_CSS, unsafe_allow_html=True)
    left, _ = st.columns([1.1, 1.7])
    with left:
        st.markdown("<div class='ttl'><h1>FHSS <em>Studio</em></h1><p class='q'>&ldquo;Don&rsquo;t stay where the noise is.&rdquo;</p>"
                    "<p>Frequency hopping spreads a signal across many channels, switching on a secret pseudo-random schedule. "
                    "A jammer parked on one channel only catches the hops that land on it.</p>"
                    "<span>BPSK &middot; SLOW HOPPING</span></div>", unsafe_allow_html=True)
        with st.container(key="play"):
            st.button("Play", icon=":material/play_arrow:", on_click=go, args=("dash", PAGES[0][0]), use_container_width=True)
        st.markdown("<div class='or'>or jump straight to</div>", unsafe_allow_html=True)
        with st.container(key="cards"):
            for name, icon in PAGES:
                st.button(name, key="card_" + name, icon=icon, on_click=go, args=("dash", name), use_container_width=True)


def dash():
    st.markdown(bg_css(dash=True), unsafe_allow_html=True)
    sb = st.sidebar
    if S["w_bits"] not in BITS_OPTIONS:          # the pills can be un-picked: fall back to the default
        S["w_bits"] = WIDGET_DEFAULTS["w_bits"]
    sb.markdown("### FHSS Studio")
    sb.segmented_control("Mode", MODES, key="mode", label_visibility="collapsed")
    if S["mode"] not in MODES:                   # un-picked: fall back to the visitor view
        S["mode"] = "Visitor"
    research = S["mode"] == "Researcher"
    sb.caption("Change a value, see the result." if not research else "Full control: every parameter and the raw simulation results.")
    sb.slider("Waveform SNR", -20, 30, key="w_snr", format="%d dB", help=TIPS["snr"])
    sb.slider("Frequencies", 1, MAX_FREQUENCIES, key="w_nf")
    if research:
        sb.slider("Bits per hop", 1, 8, key="w_bph")
        sb.pills("Number of bits", BITS_OPTIONS, key="w_bits", format_func=lambda n: f"{n // 1000}k")
    sb.toggle("Jammer", key="w_jam")
    sb.slider("Jammer power", -5, 15, key="w_jsr", format="%+d dB", disabled=not S["w_jam"])
    if research:
        sb.number_input("PN seed", 1, 9999, key="w_seed")
    else:                                         # keep the hidden values alive (Streamlit drops unrendered widgets)
        for k in ("w_bph", "w_bits", "w_seed"):
            S[k] = S[k]
    sb.button("Reset values", icon=":material/restart_alt:", on_click=reset_values)

    cfg = deepcopy(BASE_CONFIG)
    cfg.update(num_bits=S["w_bits"], num_frequencies=S["w_nf"], bits_per_hop=S["w_bph"], snr_db=S["w_snr"],
               interference_enabled=S["w_jam"], jammer_power=S["w_jsr"], pn_seed=S["w_seed"])
    key = json.dumps(cfg, sort_keys=True, default=str)

    h1, h2 = st.columns([1, 6])
    h1.button("Home", icon=":material/home:", on_click=go, args=("home",), use_container_width=True)
    h2.markdown(topbar(cfg), unsafe_allow_html=True)
    with st.container(key="nav"):
        cols = st.columns(4)
        for c, (name, icon) in zip(cols, PAGES):
            c.button(name, key="nav_" + name, icon=icon, on_click=go, args=("dash", name), use_container_width=True,
                     type="primary" if S["page"] == name else "secondary")
    page = S["page"]
    research = S["mode"] == "Researcher"
    if st.button("Run again", icon=":material/sync:"):
        st.cache_data.clear()

    if page == "Single run":
        with st.spinner("Transmitting..."):
            perf, vis, sp = c_single(key)
        m1, m2, m3 = st.columns(3)
        m1.metric("BER", f"{perf['ber']:.2e}"); m2.metric("Errors", f"{perf['num_errors']:,}")
        m3.metric("Total bits", f"{perf['num_total_bits']:,}")
        st.markdown(link_quality(perf["ber"]), unsafe_allow_html=True)
        visual_html = visuals_html(vis)
        if hasattr(st, "iframe"):
            st.iframe(visual_html, height=560)
        else:
            components.html(visual_html, height=560)
        if not research:
            st.caption("Try it: switch the jammer on and off, then raise Frequencies and watch the link quality.")
            return
        fig = plot_spectrogram(sp); st.pyplot(fig)
        st.caption("Each hop lights up a different band. Red = hops that landed on the jammer channel.")
        downloads("fhss_single_run", fig, csv(
            ["snr_db", "num_bits", "num_frequencies", "bits_per_hop", "jammer", "jammer_power_db", "pn_seed", "ber", "errors", "total_bits"],
            [[cfg["snr_db"], cfg["num_bits"], cfg["num_frequencies"], cfg["bits_per_hop"], cfg["interference_enabled"],
              cfg["jammer_power"], cfg["pn_seed"], f"{perf['ber']:.6e}", perf["num_errors"], perf["num_total_bits"]]]), "single")

    elif page == "BER vs SNR":
        snrs = tuple(range(-20, -2, 2))
        with st.spinner("Sweeping the SNR..."):
            fhss, fixed = c_snr(key, snrs)
        series = {"Fixed": fixed, "FHSS": fhss}
        fig = plot_ber_vs_snr(snrs, series, cfg["num_bits"]); st.pyplot(fig)
        if not research:
            st.caption("Lower is better. Compare simulated FHSS and fixed-frequency BER at each SNR.")
            return
        st.caption("Curves show simulated BER from the real FHSS channel; no theoretical approximation is overlaid.")
        downloads("fhss_ber_vs_snr", fig, csv(["snr_db"] + list(series), [[s] + [f"{v[i]:.6e}" for v in series.values()]
                                                                         for i, s in enumerate(snrs)]), "snr")

    elif page == "Scenarios":
        with st.spinner("Running 4 scenarios..."):
            scen = c_scen(key)
        pick = st.pills("Pick a scenario", list(scen.keys()), default=S["sel"], key="w_sel")
        S["sel"] = pick or S["sel"]
        left, right = st.columns(2)
        with left:
            st.markdown(scenario_list(scen, S["sel"]), unsafe_allow_html=True)
        fig = plot_scenarios(scen, cfg["num_bits"]); right.pyplot(fig)
        if not research:
            return
        downloads("fhss_scenarios", fig, csv(["scenario", "ber"], [[k, f"{v:.6e}"] for k, v in scen.items()]), "scen")

    else:
        counts = tuple(n for n in (1, 2, 4, 8) if n <= MAX_FREQUENCIES)
        with st.spinner("Counting the channels..."):
            xs, ys = c_freq(key, counts)
        fig = plot_ber_vs_num_frequencies(xs, ys, cfg["num_bits"]); st.pyplot(fig)
        st.caption("Each point is a real simulation using the selected jammer setting.")
        if not research:
            return
        downloads("fhss_frequencies", fig, csv(["num_frequencies", "ber"], [[x, f"{y:.6e}"] for x, y in zip(xs, ys)]), "freq")


if S["screen"] == "home":
    home()
else:
    dash()
