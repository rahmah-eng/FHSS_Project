
"""Plots required for Member 2 transmitter visualization."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from config import DEFAULT_CONFIG as config
from transmitter import run_transmitter


def plot_transmitter_outputs(tx_output, save_dir="results/figures", max_bits=100):

    save_dir = Path(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    bits = np.asarray(tx_output["tx_bits"])
    pn = np.asarray(tx_output["pn_sequence"])
    hop_idx = np.asarray(tx_output["hop_indices"])
    hop_freq = np.asarray(tx_output["hop_frequencies"])
    time = np.asarray(tx_output["time"])
    signal = np.asarray(tx_output["tx_signal"])

    # 1. Input Binary Data
    n = min(max_bits, len(bits))

    fig, ax = plt.subplots(figsize=(10, 3))
    ax.step(np.arange(n), bits[:n], where="post")
    ax.set_title("Input Binary Data")
    ax.set_xlabel("Bit Index")
    ax.set_ylabel("Bit Value")
    ax.set_ylim(-0.2, 1.2)
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(save_dir / "input_binary_data.png", dpi=160)

    # 2. PN Sequence
    n = min(max_bits, len(pn))

    fig, ax = plt.subplots(figsize=(10, 3))
    ax.step(np.arange(n), pn[:n], where="post")
    ax.set_title("PN Sequence")
    ax.set_xlabel("Hop Index")
    ax.set_ylabel("Frequency Index")
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(save_dir / "pn_sequence.png", dpi=160)

    # 3. Frequency Hopping Sequence
    n = min(max_bits, len(hop_idx))

    fig, ax = plt.subplots(figsize=(10, 3))
    ax.step(np.arange(n), hop_idx[:n], where="post")
    ax.set_title("Frequency Hopping Sequence")
    ax.set_xlabel("Hop Index")
    ax.set_ylabel("Selected Channel Index")
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(save_dir / "frequency_hopping_sequence.png", dpi=160)

    # 4. Carrier Frequency vs Time
    hop_duration = config.bits_per_hop / config.bit_rate
    hop_times = np.arange(len(hop_freq)) * hop_duration

    fig, ax = plt.subplots(figsize=(10, 3))
    ax.step(hop_times, hop_freq, where="post")
    ax.set_title("Carrier Frequency vs Time")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Carrier Frequency (Hz)")
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(save_dir / "frequency_vs_time.png", dpi=160)

    # 5. Transmitted FHSS-BPSK Signal
    n = min(len(signal), 10000)

    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(time[:n], signal[:n], linewidth=0.8)
    ax.set_title("Transmitted FHSS-BPSK Signal")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(save_dir / "transmitted_signal.png", dpi=160)

    return sorted(save_dir.glob("*.png"))


if __name__ == "__main__":

    print("Running FHSS Transmitter...")

    # Generate transmitter outputs
    tx_output = run_transmitter(config)

    # Create all five plots
    output_folder = Path(__file__).parent / "results" / "figures"

    saved_files = plot_transmitter_outputs(
        tx_output,
        save_dir=output_folder
    )

    print("\nFive transmitter plots created successfully!")

    for file in saved_files:
        print(file)

    # Display plots
    plt.show()
