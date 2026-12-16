"""Analyze FHSS BER performance at different SNR values."""

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from config import DEFAULT_CONFIG as config
from system_simulation import run_simulation


def calculate_ber(tx_bits, rx_bits):

    errors = np.count_nonzero(tx_bits != rx_bits)
    total_bits = len(tx_bits)
    ber = errors / total_bits

    return errors, total_bits, ber


def simulate_ber_vs_snr(config, snr_values):
    """Run an SNR sweep using the configured channel effects."""
    config.validate()
    results = []

    for snr in snr_values:
        result = run_simulation(replace(config, snr_db=snr))
        performance = result["performance"]

        results.append({
            "snr_db": snr,
            "bit_errors": performance["num_errors"],
            "total_bits": performance["num_total_bits"],
            "ber": performance["ber"]
        })

    return results


def run_snr_analysis():
    print("\nStarting SNR Performance Analysis...")

    config.validate()
    snr_values = [-20, -18, -16, -14, -12, -10, -8, -6, -4, -2, 0]
    results = simulate_ber_vs_snr(config, snr_values)

    print("\nWaveform SNR (dB) | Bit Errors | BER")
    print("-" * 40)
    for item in results:
        print(
            f"{item['snr_db']:7.1f} | "
            f"{item['bit_errors']:10d} | "
            f"{item['ber']:.8f}"
        )

    # Create results directory.
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    # Save numerical results to CSV.
    csv_path = output_dir / "snr_analysis.csv"

    with open(csv_path, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "snr_db",
                "bit_errors",
                "total_bits",
                "ber"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    # Plot BER versus SNR.
    snr_plot = [item["snr_db"] for item in results]
    ber_plot = [item["ber"] for item in results]

    # A small display floor allows zero BER values to appear
    # on a logarithmic graph. Original BER values remain unchanged.
    display_ber = [
        value if value > 0 else 0.5 / config.num_bits
        for value in ber_plot
    ]

    plt.figure(figsize=(9, 5))

    plt.semilogy(
        snr_plot,
        display_ber,
        marker="o",
        linewidth=2
    )

    plt.title("FHSS System BER Performance versus SNR")
    plt.xlabel("Waveform SNR (dB)")
    plt.ylabel("Bit Error Rate (BER)")
    plt.grid(True, which="both")
    plt.xticks(snr_values)
    plt.tight_layout()

    graph_path = output_dir / "ber_vs_snr.png"

    plt.savefig(graph_path, dpi=160)
    plt.show()

    print("\n" + "=" * 45)
    print("SNR ANALYSIS COMPLETED")
    print("=" * 45)

    print("CSV file saved:", csv_path)
    print("BER graph saved:", graph_path)

    return results


if __name__ == "__main__":
    run_snr_analysis()
