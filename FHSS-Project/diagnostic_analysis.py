"""Generate reproducible receiver-diagnostic plots and CSV files.

This module is reporting-only. It runs the complete existing simulation,
then extracts values for the first nine bits or compares the complete receiver
decision arrays. It does not change modulation, channel, or receiver behavior.
"""

from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import DEFAULT_CONFIG
from system_simulation import run_simulation


PALETTE = {
    "bg": "#f6efe0",
    "card": "#fffaf0",
    "edge": "#e4d8bd",
    "text": "#3d4f4b",
    "dark": "#2c4642",
    "lime": "#8fcf6a",
    "sky": "#4aa3d8",
    "teal": "#5aa392",
    "gold": "#e6c84e",
    "coral": "#e8736b",
}


def _apply_style():
    plt.rcParams.update({
        "figure.facecolor": PALETTE["card"],
        "axes.facecolor": PALETTE["card"],
        "axes.edgecolor": PALETTE["edge"],
        "axes.labelcolor": PALETTE["text"],
        "xtick.color": PALETTE["text"],
        "ytick.color": PALETTE["text"],
        "text.color": PALETTE["text"],
        "axes.titlecolor": PALETTE["dark"],
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.color": "#efe6cf",
    })


def _simulation_config(num_frequencies):
    return replace(
        DEFAULT_CONFIG,
        num_bits=50_000,
        pn_seed=42,
        num_frequencies=num_frequencies,
        carrier_frequencies=tuple(
            DEFAULT_CONFIG.carrier_frequencies[:num_frequencies]
        ),
        bits_per_hop=3,
        snr_db=10.0,
        jammer_frequency=5_000,
        jammer_power=10.0,
        interference_enabled=True,
    )


def _jammed_hop_mask(result):
    config = result["tx"]
    hop_indices = np.asarray(config["hop_indices"], dtype=int)
    carrier_frequencies = np.asarray(config["carrier_frequencies"], dtype=float)
    hop_is_jammed = np.asarray(
        [
            np.isclose(carrier_frequencies[index], 5_000)
            for index in hop_indices
        ],
        dtype=bool,
    )
    return hop_is_jammed


def run_first_nine_diagnostic(output_dir):
    """Run one complete 50,000-bit FHSS simulation and export first-nine data."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    cfg = _simulation_config(8)
    result = run_simulation(cfg)
    tx = result["tx"]
    rx = result["rx"]
    ch = result["channel"]

    tx_bits = np.asarray(tx["tx_bits"], dtype=int)
    rx_bits = np.asarray(rx["rx_bits"], dtype=int)
    decisions = np.asarray(rx["decision_values"], dtype=float)
    hop_indices = np.asarray(tx["hop_indices"], dtype=int)
    carriers = np.asarray(tx["carrier_frequencies"], dtype=float)

    hop_is_jammed = _jammed_hop_mask(result)

    rows = []
    for bit_index in range(9):
        hop_index = bit_index // cfg.bits_per_hop
        carrier_index = hop_indices[hop_index]
        rows.append({
            "bit_index": bit_index,
            "transmitted_bit": int(tx_bits[bit_index]),
            "detected_bit": int(rx_bits[bit_index]),
            "error": int(tx_bits[bit_index] != rx_bits[bit_index]),
            "decision_value": float(decisions[bit_index]),
            "hop_index": hop_index,
            "hop_carrier_index": int(carrier_index),
            "carrier_hz": float(carriers[carrier_index]),
            "jammer_overlap": int(hop_is_jammed[hop_index]),
            "first_sample": bit_index * cfg.samples_per_bit,
            "last_sample": (bit_index + 1) * cfg.samples_per_bit - 1,
        })

    csv_path = output_dir / "fig2_first_nine_bits.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    first_samples = cfg.samples_per_bit * 9
    time_ms = np.asarray(tx["time"][:first_samples], dtype=float) * 1000
    transmitted_waveform = np.asarray(
        tx["tx_signal"][:first_samples], dtype=float
    )
    received_waveform = np.asarray(
        ch["received_signal"][:first_samples], dtype=float
    )

    _apply_style()
    fig, axes = plt.subplots(4, 1, figsize=(9.2, 8.2))

    axes[0].step(
        np.arange(9) + 0.5,
        tx_bits[:9],
        where="mid",
        color=PALETTE["teal"],
        linewidth=2.5,
    )
    axes[0].set_ylabel("TX bit\nRX detected")
    axes[0].set_yticks([0, 1])
    axes[0].set_title(
        "First nine bits: TX step; RX detected bits shown by annotations"
    )

    axes[1].plot(time_ms, transmitted_waveform, color=PALETTE["teal"], linewidth=1.3)
    axes[1].set_ylabel("Transmitted\nBPSK")
    axes[1].set_xlabel("Time (ms)")

    axes[2].plot(time_ms, received_waveform, color=PALETTE["sky"], linewidth=1.1)
    axes[2].set_ylabel("Received\nAWGN + jammer")
    axes[2].set_xlabel("Time (ms)")

    colors = [
        PALETTE["coral"] if rows[i]["error"] else PALETTE["teal"]
        for i in range(9)
    ]
    axes[3].bar(
        np.arange(9),
        decisions[:9],
        color=colors,
        width=0.65,
        edgecolor=PALETTE["edge"],
    )
    axes[3].axhline(0, color=PALETTE["dark"], linewidth=1.3)
    axes[3].set_ylabel("Decision value")
    axes[3].set_xlabel("Bit index")
    axes[3].set_xticks(np.arange(9))

    for hop_index in range(1, 3):
        bit_boundary = hop_index * cfg.bits_per_hop - 0.5
        axes[0].axvline(
            bit_boundary,
            color=PALETTE["dark"],
            linestyle=":",
            linewidth=1.0,
            alpha=0.55,
        )
        axes[3].axvline(
            bit_boundary,
            color=PALETTE["dark"],
            linestyle=":",
            linewidth=1.0,
            alpha=0.55,
        )

    for hop_index in range(1, 3):
        time_boundary_ms = hop_index * cfg.bits_per_hop * cfg.bit_duration * 1000
        axes[1].axvline(
            time_boundary_ms,
            color=PALETTE["dark"],
            linestyle=":",
            linewidth=1.0,
            alpha=0.55,
        )
        axes[2].axvline(
            time_boundary_ms,
            color=PALETTE["dark"],
            linestyle=":",
            linewidth=1.0,
            alpha=0.55,
        )

    for bit_index, row in enumerate(rows):
        axes[0].text(
            bit_index + 0.5,
            tx_bits[bit_index] + 0.08,
            str(row["detected_bit"]),
            ha="center",
            va="bottom",
            fontsize=9,
            color=PALETTE["coral"] if row["error"] else PALETTE["dark"],
        )

    for hop_index in range(3):
        carrier_index = hop_indices[hop_index]
        label = f"Hop {hop_index + 1}: {carriers[carrier_index] / 1000:.0f} kHz"
        if hop_is_jammed[hop_index]:
            label += " (jammed)"
        axes[1].text(
            hop_index * 3 + 1.5,
            1.12,
            label,
            transform=axes[1].get_xaxis_transform(),
            ha="center",
            va="bottom",
            fontsize=9,
            color=PALETTE["coral"] if hop_is_jammed[hop_index] else PALETTE["dark"],
        )

    for ax in axes:
        ax.grid(True, axis="y", alpha=0.5)

    fig.tight_layout()
    plot_path = output_dir / "fig2_first_nine_bits.png"
    fig.savefig(plot_path, dpi=300, format="png", bbox_inches="tight")
    plt.close(fig)

    return {
        "result": result,
        "rows": rows,
        "csv_path": csv_path,
        "plot_path": plot_path,
    }


def run_decision_distribution_diagnostic(output_dir):
    """Run fixed and FHSS simulations, export actual decision values."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    records = []
    results = {}
    for name, num_frequencies in (("Fixed", 1), ("FHSS", 8)):
        cfg = _simulation_config(num_frequencies)
        result = run_simulation(cfg)
        results[name] = result

        tx_bits = np.asarray(result["tx"]["tx_bits"], dtype=int)
        rx_bits = np.asarray(result["rx"]["rx_bits"], dtype=int)
        decisions = np.asarray(result["rx"]["decision_values"], dtype=float)
        hop_indices = np.asarray(result["tx"]["hop_indices"], dtype=int)
        hop_is_jammed = _jammed_hop_mask(result)
        carrier_frequencies = np.asarray(
            result["tx"]["carrier_frequencies"], dtype=float
        )

        for bit_index, decision in enumerate(decisions):
            hop_index = bit_index // cfg.bits_per_hop
            carrier_index = hop_indices[hop_index]
            records.append({
                "mode": name,
                "bit_index": bit_index,
                "transmitted_bit": int(tx_bits[bit_index]),
                "detected_bit": int(rx_bits[bit_index]),
                "error": int(tx_bits[bit_index] != rx_bits[bit_index]),
                "decision_value": float(decision),
                "hop_index": hop_index,
                "carrier_hz": float(carrier_frequencies[carrier_index]),
                "jammer_overlap": int(hop_is_jammed[hop_index]),
            })

    csv_path = output_dir / "fig3_receiver_decision_distribution.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)

    fixed_decisions = np.asarray(
        [r["decision_value"] for r in records if r["mode"] == "Fixed"],
        dtype=float,
    )
    fhss_decisions = np.asarray(
        [r["decision_value"] for r in records if r["mode"] == "FHSS"],
        dtype=float,
    )
    fhss_jammed = np.asarray(
        [
            r["decision_value"]
            for r in records
            if r["mode"] == "FHSS" and r["jammer_overlap"] == 1
        ],
        dtype=float,
    )
    fhss_clear = np.asarray(
        [
            r["decision_value"]
            for r in records
            if r["mode"] == "FHSS" and r["jammer_overlap"] == 0
        ],
        dtype=float,
    )

    all_values = np.concatenate((fixed_decisions, fhss_decisions))
    bins = np.linspace(all_values.min(), all_values.max(), 81)

    _apply_style()
    fig, axes = plt.subplots(2, 1, figsize=(9.2, 7.2), sharex=True)

    axes[0].hist(
        fixed_decisions,
        bins=bins,
        color=PALETTE["sky"],
        alpha=0.86,
        edgecolor=PALETTE["card"],
        label="Fixed: all hops jammed",
    )
    axes[0].set_ylabel("Bits")
    axes[0].set_title("Receiver decision-value distributions")
    axes[0].legend(loc="upper right")

    axes[1].hist(
        fhss_clear,
        bins=bins,
        color=PALETTE["teal"],
        alpha=0.82,
        edgecolor=PALETTE["card"],
        label="FHSS: clear hops",
    )
    axes[1].hist(
        fhss_jammed,
        bins=bins,
        color=PALETTE["coral"],
        alpha=0.82,
        edgecolor=PALETTE["card"],
        label="FHSS: jammed hops",
    )
    axes[1].set_ylabel("Bits")
    axes[1].set_xlabel("Receiver decision value (threshold at 0)")
    axes[1].legend(loc="upper right")

    for ax in axes:
        ax.axvline(0, color=PALETTE["dark"], linewidth=1.5)
        ax.grid(True, axis="y", alpha=0.5)

    fig.tight_layout()
    plot_path = output_dir / "fig3_receiver_decision_distribution.png"
    fig.savefig(plot_path, dpi=300, format="png", bbox_inches="tight")
    plt.close(fig)

    return {
        "fixed_result": results["Fixed"],
        "fhss_result": results["FHSS"],
        "records": records,
        "csv_path": csv_path,
        "plot_path": plot_path,
    }


def generate_diagnostics(output_dir):
    fig2 = run_first_nine_diagnostic(output_dir)
    fig3 = run_decision_distribution_diagnostic(output_dir)
    return fig2, fig3


if __name__ == "__main__":
    submission_root = Path(__file__).resolve().parents[1]
    fig2, fig3 = generate_diagnostics(submission_root)
    print("Saved:", fig2["plot_path"], fig2["csv_path"])
    print("Saved:", fig3["plot_path"], fig3["csv_path"])
