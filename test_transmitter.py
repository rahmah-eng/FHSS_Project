
"""Test the FHSS transmitter and save its output files."""

import os
import numpy as np

from config import DEFAULT_CONFIG as config
from transmitter import run_transmitter


def test_transmitter():

    # Validate shared configuration.
    config.validate()

    # Run transmitter.
    results = run_transmitter(config)

    # Extract transmitter outputs.
    tx_bits = results["tx_bits"]
    pn_sequence = results["pn_sequence"]
    hop_indices = results["hop_indices"]
    hop_frequencies = results["hop_frequencies"]
    tx_signal = results["tx_signal"]
    time = results["time"]

    # ----------------------------------
    # 1. Check output shapes
    # ----------------------------------

    expected_hops = (
        config.num_bits + config.bits_per_hop - 1
    ) // config.bits_per_hop

    assert tx_bits.shape == (config.num_bits,)
    assert tx_signal.shape == (config.total_samples,)
    assert pn_sequence.shape == (expected_hops,)
    assert hop_indices.shape == (expected_hops,)
    assert hop_frequencies.shape == (expected_hops,)
    assert time.shape == (config.total_samples,)

    # ----------------------------------
    # 2. Check binary data
    # ----------------------------------

    assert np.all(np.isin(tx_bits, [0, 1])), \
        "Transmitted bits must contain only 0 and 1."

    # ----------------------------------
    # 3. Check PN synchronization
    # ----------------------------------

    assert np.array_equal(pn_sequence, hop_indices), \
        "PN sequence and hopping indices do not match."

    print("PN synchronization test passed.")

    # ----------------------------------
    # 4. Check hopping indices
    # ----------------------------------

    assert np.all(hop_indices >= 0)
    assert np.all(hop_indices < config.num_frequencies)

    # ----------------------------------
    # 5. Check carrier frequencies
    # ----------------------------------

    expected_frequencies = config.carrier_frequencies

    assert np.allclose(
        hop_frequencies,
        np.asarray(expected_frequencies)[hop_indices]
    ), "Hop frequencies do not match hopping indices."

    # ----------------------------------
    # 6. Check transmitted signal
    # ----------------------------------

    assert np.all(np.isfinite(tx_signal)), \
        "Transmitted signal contains invalid values."

    assert np.all(np.isfinite(time))

    # ----------------------------------
    # 7. Check BPSK mapping
    # ----------------------------------

    from transmitter import bpsk_modulation

    symbols = bpsk_modulation(tx_bits)

    assert np.all(np.isin(symbols, [-1.0, 1.0]))

    assert np.array_equal(
        symbols,
        2 * tx_bits - 1
    ), "BPSK mapping is incorrect."

    # ----------------------------------
    # 8. Save results
    # ----------------------------------

    output_folder = os.path.join(
        os.path.dirname(__file__),
        "results"
    )

    os.makedirs(output_folder, exist_ok=True)

    np.save(
        os.path.join(output_folder, "transmitted_bits.npy"),
        tx_bits
    )

    np.save(
        os.path.join(output_folder, "transmitted_signal.npy"),
        tx_signal
    )

    np.save(
        os.path.join(output_folder, "pn_sequence.npy"),
        pn_sequence
    )

    np.save(
        os.path.join(output_folder, "hopping_sequence.npy"),
        hop_indices
    )

    np.save(
        os.path.join(output_folder, "hop_frequencies.npy"),
        hop_frequencies
    )

    np.save(
        os.path.join(output_folder, "time.npy"),
        time
    )

    np.savez(
        os.path.join(output_folder, "transmitter_outputs.npz"),
        tx_bits=tx_bits,
        pn_sequence=pn_sequence,
        hop_indices=hop_indices,
        hop_frequencies=hop_frequencies,
        tx_signal=tx_signal,
        time=time,
        carrier_frequencies=np.asarray(config.carrier_frequencies)
    )

    # ----------------------------------
    # 9. Print test results
    # ----------------------------------

    print("\n" + "=" * 45)
    print("FHSS TRANSMITTER TEST PASSED")
    print("=" * 45)

    print("Transmitted bits shape:", tx_bits.shape)
    print("PN sequence shape:", pn_sequence.shape)
    print("Hopping sequence shape:", hop_indices.shape)
    print("Hop frequencies shape:", hop_frequencies.shape)
    print("Transmitted signal shape:", tx_signal.shape)

    print("\nFirst 10 bits:")
    print(tx_bits[:10])

    print("\nFirst 10 hop indices:")
    print(hop_indices[:10])

    print("\nFirst 10 hop frequencies (Hz):")
    print(hop_frequencies[:10])

    print("\nAll output files saved in:")
    print(output_folder)


if __name__ == "__main__":
    test_transmitter()
