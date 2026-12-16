"""Test the FHSS receiver using the official Member 2 transmitter."""

import numpy as np

from config import DEFAULT_CONFIG as config
from transmitter import run_transmitter
from receiver import dehop_signal, bpsk_demodulate


def test_receiver():

    print("\nStarting FHSS Receiver Test...")

    # ----------------------------------
    # 1. Validate configuration
    # ----------------------------------

    config.validate()

    # ----------------------------------
    # 2. Generate official transmitter outputs
    # ----------------------------------

    tx_output = run_transmitter(config)

    transmitted_bits = tx_output["tx_bits"]
    transmitted_signal = tx_output["tx_signal"]
    hopping_sequence = tx_output["hop_indices"]

    print("Transmitter outputs loaded successfully.")

    # ----------------------------------
    # 3. Check transmitter output shapes
    # ----------------------------------

    assert transmitted_bits.shape == (config.num_bits,)
    assert transmitted_signal.shape == (config.total_samples,)
    assert hopping_sequence.shape == (config.num_hops,)

    print("Transmitter output shape checks passed.")

    # ----------------------------------
    # 4. Receiver De-hopping
    # ----------------------------------

    baseband_signal = dehop_signal(
        received_signal=transmitted_signal,
        hopping_sequence=hopping_sequence,
        config=config
    )

    assert baseband_signal.shape == (config.total_samples,)
    assert np.all(np.isfinite(baseband_signal))

    print("De-hopping test passed.")

    # ----------------------------------
    # 5. BPSK Demodulation
    # ----------------------------------

    received_bits, decision_values = bpsk_demodulate(
        baseband_signal=baseband_signal,
        config=config
    )

    assert received_bits.shape == (config.num_bits,)
    assert decision_values.shape == (config.num_bits,)

    print("BPSK demodulation test passed.")

    # ----------------------------------
    # 6. Compare transmitted and received bits
    # ----------------------------------

    bit_errors = np.count_nonzero(
        transmitted_bits != received_bits
    )

    total_bits = len(transmitted_bits)

    ber = bit_errors / total_bits

    print("\n" + "=" * 45)
    print("FHSS RECEIVER TEST RESULTS")
    print("=" * 45)

    print("Transmitted Bits:", total_bits)
    print("Received Bits:", len(received_bits))
    print("Bit Errors:", bit_errors)
    print("BER:", ber)

    # ----------------------------------
    # 7. Final test result
    # ----------------------------------

    assert bit_errors == 0, (
        "Receiver failed: bit errors were detected "
        "in the ideal channel."
    )

    print("\nRECEIVER TEST PASSED.")
    print("All transmitted bits were recovered correctly.")

    return received_bits, decision_values


if __name__ == "__main__":
    test_receiver()