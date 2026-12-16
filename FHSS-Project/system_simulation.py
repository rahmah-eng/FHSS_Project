"""Complete FHSS system integration: Transmitter, Channel and Receiver."""

from collections.abc import Mapping
from dataclasses import asdict

import numpy as np

from config import DEFAULT_CONFIG, SimulationConfig
from transmitter import run_transmitter
from channel import run_channel
from receiver import run_receiver


def _normalize_config(config):
    """Accept the shared dataclass or the dashboard's dictionary settings."""
    if isinstance(config, SimulationConfig):
        config.validate()
        return config
    if not isinstance(config, Mapping):
        raise TypeError("config must be a SimulationConfig or a mapping.")

    values = asdict(DEFAULT_CONFIG)
    unknown = set(config) - set(values)
    if unknown:
        raise ValueError(
            f"Unsupported configuration fields: {sorted(unknown)}"
        )
    values.update(config)

    frequencies = tuple(
        config.get("carrier_frequencies", DEFAULT_CONFIG.carrier_frequencies)
    )
    num_frequencies = int(values["num_frequencies"])
    if num_frequencies > len(frequencies):
        raise ValueError(
            f"Requested {num_frequencies} frequencies, but only "
            f"{len(frequencies)} carrier frequencies are available."
        )
    values["num_frequencies"] = num_frequencies
    values["carrier_frequencies"] = frequencies[:num_frequencies]

    if (
        values["interference_enabled"]
        and values["jammer_frequency"] not in values["carrier_frequencies"]
    ):
        values["jammer_frequency"] = values["carrier_frequencies"][0]

    normalized = SimulationConfig(**values)
    normalized.validate()
    return normalized


# =====================================================
# 1. BER Calculation
# =====================================================

def calculate_ber(transmitted_bits, received_bits):
    transmitted_bits = np.asarray(transmitted_bits)
    received_bits = np.asarray(received_bits)
    if transmitted_bits.ndim != 1 or received_bits.ndim != 1:
        raise ValueError("Bit arrays must be one-dimensional.")
    if transmitted_bits.size == 0:
        raise ValueError("Bit arrays must not be empty.")
    if transmitted_bits.size != received_bits.size:
        raise ValueError(
            "Transmitted and received bit arrays must have equal lengths."
        )

    errors = np.count_nonzero(
        transmitted_bits != received_bits
    )

    total_bits = len(transmitted_bits)

    ber = errors / total_bits

    return errors, total_bits, ber


def run_simulation(config, noise_enabled=True, interference_enabled=None):
    """Run the real FHSS pipeline and return the dashboard's result structure."""
    config = _normalize_config(config)
    tx_output = run_transmitter(config)
    channel_output = run_channel(
        tx_output["tx_signal"],
        config,
        noise_enabled=noise_enabled,
        interference_enabled=interference_enabled,
    )
    receiver_output = run_receiver(
        channel_output, tx_output, config
    )
    errors, total_bits, ber = calculate_ber(
        tx_output["tx_bits"], receiver_output["rx_bits"]
    )

    return {
        "tx": tx_output,
        "channel": channel_output,
        "rx": receiver_output,
        "performance": {
            "num_errors": errors,
            "num_total_bits": total_bits,
            "ber": ber,
        },
    }


# =====================================================
# 2. Complete System Simulation
# =====================================================

def run_system(test_name, tx_output, use_noise, use_jammer):

    transmitted_bits = tx_output["tx_bits"]
    channel_output = run_channel(
        tx_output["tx_signal"],
        DEFAULT_CONFIG,
        noise_enabled=use_noise,
        interference_enabled=use_jammer,
    )
    receiver_output = run_receiver(
        channel_output, tx_output, DEFAULT_CONFIG
    )
    received_signal = channel_output["received_signal"]
    baseband_signal = receiver_output["demodulated_signal"]
    received_bits = receiver_output["rx_bits"]
    decision_values = receiver_output["decision_values"]

    # ----------------------------------
    # BER Calculation
    # ----------------------------------

    errors, total_bits, ber = calculate_ber(
        transmitted_bits,
        received_bits
    )

    # ----------------------------------
    # Display Results
    # ----------------------------------

    print("\n" + "=" * 50)
    print(test_name)
    print("=" * 50)

    print("Total transmitted bits:", total_bits)
    print("Total received bits:", len(received_bits))
    print("Number of bit errors:", errors)
    print(f"Bit Error Rate (BER): {ber:.8f}")

    if ber == 0:
        print("Status: PASSED - No bit errors.")
    else:
        print("Status: Bit errors detected.")

    return {
        "received_signal": received_signal,
        "baseband_signal": baseband_signal,
        "received_bits": received_bits,
        "decision_values": decision_values,
        "bit_errors": errors,
        "total_bits": total_bits,
        "ber": ber
    }


# =====================================================
# 3. Main Simulation
# =====================================================

def main():

    print("\nStarting Complete FHSS System Simulation...")

    DEFAULT_CONFIG.validate()

    # Run the official Member 2 transmitter.
    tx_output = run_transmitter(DEFAULT_CONFIG)

    print("\nTransmitter generated successfully.")
    print("Transmitted bits:", len(tx_output["tx_bits"]))
    print("Transmitted samples:", len(tx_output["tx_signal"]))
    print("Number of hops:", len(tx_output["hop_indices"]))

    # ----------------------------------
    # Test 1: Ideal Channel
    # ----------------------------------

    ideal_results = run_system(
        test_name="TEST 1: IDEAL CHANNEL",
        tx_output=tx_output,
        use_noise=False,
        use_jammer=False
    )

    # ----------------------------------
    # Test 2: AWGN Only
    # ----------------------------------

    awgn_results = run_system(
        test_name="TEST 2: AWGN CHANNEL",
        tx_output=tx_output,
        use_noise=True,
        use_jammer=False
    )

    # ----------------------------------
    # Test 3: AWGN + Jammer
    # ----------------------------------

    jammer_results = run_system(
        test_name="TEST 3: AWGN + NARROWBAND JAMMER",
        tx_output=tx_output,
        use_noise=True,
        use_jammer=True
    )

    # ----------------------------------
    # Final Comparison
    # ----------------------------------

    print("\n" + "=" * 50)
    print("FINAL SYSTEM BER COMPARISON")
    print("=" * 50)

    print(f"Ideal Channel BER : {ideal_results['ber']:.8f}")
    print(f"AWGN Channel BER  : {awgn_results['ber']:.8f}")
    print(f"AWGN + Jammer BER: {jammer_results['ber']:.8f}")

    # The ideal channel must recover every bit correctly.
    assert ideal_results["ber"] == 0, (
        "Ideal channel test failed."
    )

    print("\nIDEAL CHANNEL TEST PASSED.")
    print("COMPLETE FHSS SYSTEM SIMULATION FINISHED.")

    return {
        "ideal": ideal_results,
        "awgn": awgn_results,
        "jammer": jammer_results
    }


if __name__ == "__main__":
    results = main()
