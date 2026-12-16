"""performance_plots.py (Member 4) - light-themed matplotlib figures (each returns a Figure)."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.colors import LinearSegmentedColormap
from scipy.signal import spectrogram
from theme import apply_plot_style, P

apply_plot_style()
_COL = {"FHSS": P["teal"], "Fixed": P["sky"]}
_THEORY = {"Theory (no jammer)": ("#9aa8a3", "--"), "Theory FHSS + jammer": (P["teal"], ":"),
           "Theory Fixed + jammer": (P["sky"], ":")}


def _floor(v, num_bits):
    return np.maximum(np.asarray(v, dtype=float), 0.5 / max(num_bits, 1))


def _grid(ax, axis="both"):
    ax.set_axisbelow(True)
    ax.grid(True, which="major", axis=axis, alpha=.7)
    ax.grid(True, which="minor", axis=axis, alpha=.25)


def _format_log_ticks(ax):
    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda value, _: f"{value:.0e}")
    )


def plot_ber_vs_snr(snr_values, series, num_bits=100000):
    fig, ax = plt.subplots(figsize=(8, 4.4))
    x = np.asarray(snr_values, dtype=float)
    for label, bers in series.items():
        if label.startswith("Theory"):
            b = np.asarray(bers, dtype=float); m = b >= 1e-5
            col, ls = _THEORY.get(label, ("#9aa8a3", "--"))
            ax.semilogy(x[m], b[m], ls, color=col, lw=2, label=label)
        else:
            ax.semilogy(x, _floor(bers, num_bits), marker="o", ms=5, color=_COL.get(label), label=label)
    ax.set_title("BER vs SNR"); ax.set_xlabel("Waveform SNR (dB)"); ax.set_ylabel("BER"); ax.set_ylim(1e-5, 1)
    _format_log_ticks(ax)
    _grid(ax); ax.legend(loc="lower left", fontsize=9); fig.tight_layout()
    return fig


def plot_scenarios(scenarios, num_bits=100000):
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    labels = list(scenarios.keys())
    cols = [P["coral"] if "No" not in l else P["teal"] if l.startswith("FHSS") else P["sky"] for l in labels]
    ax.bar([l.replace(" + ", "\n") for l in labels], _floor(list(scenarios.values()), num_bits), color=cols, width=.55, zorder=3)
    ax.set_title("Four scenarios"); ax.set_yscale("log"); ax.set_ylim(1e-5, 1); ax.set_ylabel("BER")
    _format_log_ticks(ax)
    ax.tick_params(axis="x", labelsize=9); _grid(ax, "y"); fig.tight_layout()
    return fig


def plot_ber_vs_num_frequencies(freq_counts, ber_values, num_bits=100000):
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.semilogy(freq_counts, _floor(ber_values, num_bits), marker="o", ms=5, color=P["teal"])
    ax.set_title("BER vs number of frequencies"); ax.set_xlabel("Number of hopping frequencies")
    ax.set_ylabel("BER"); ax.set_ylim(1e-5, 1)
    _format_log_ticks(ax)
    _grid(ax); fig.tight_layout()
    return fig


def plot_spectrogram(sp):
    """Time x frequency picture of the RECEIVED signal (STFT of what the channel returned).
    Dashed line = the hop schedule, red bands = hops that landed on the jammer channel."""
    x, fs, sph = np.asarray(sp["x"], dtype=float), float(sp["fs"]), float(sp["sph"])
    nper = int(max(32, min(sph, len(x) // 4)))
    f, t, Sxx = spectrogram(x, fs=fs, nperseg=nper, noverlap=int(nper * .85), nfft=1024, mode="psd")
    fmax = float(sp["fmax"]) * 1.15
    keep = f <= fmax
    db = 10 * np.log10(Sxx[keep] + 1e-12)
    cmap = LinearSegmentedColormap.from_list("fh", [P["card"], "#cfe6dd", P["teal"], P["dark"]])
    fig, ax = plt.subplots(figsize=(9, 3.9))
    ax.pcolormesh(t * 1000, f[keep], db, shading="gouraud", cmap=cmap, vmin=np.percentile(db, 35), vmax=db.max())
    hop_t = sph / fs * 1000
    for h, jam in enumerate(sp["jam"]):
        if jam:
            ax.axvspan(h * hop_t, (h + 1) * hop_t, color=P["coral"], alpha=.18, lw=0, zorder=2)
    hf = np.asarray(sp["hops_f"], dtype=float)
    ax.step(np.arange(len(hf) + 1) * hop_t, np.append(hf, hf[-1]), where="post", color=P["gold"], lw=1.6, ls="--", label="hop schedule")
    ax.axhline(sp["jam_f"], color=P["coral"], lw=1.2, ls=":", label="jammer channel")
    ax.set_xlim(0, len(hf) * hop_t); ax.set_ylim(0, fmax)
    ax.set_title("Spectrogram - time vs frequency"); ax.set_xlabel("Time (ms)"); ax.set_ylabel("Frequency (Hz)")
    ax.legend(loc="upper right", fontsize=9); fig.tight_layout()
    return fig
