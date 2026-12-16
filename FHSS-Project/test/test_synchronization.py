"""Verify PN synchronization between FHSS transmitter and receiver."""

import numpy as np

from config import DEFAULT_CONFIG as config
from transmitter import run_transmitter
from pn_generator import (
    generate_pn_sequence,
    generate_hopping_sequence
)


def test_synchronization():

    print("\nStarting PN Synchronization Test...")

    # ----------------------------------
    # 1. Validate configuration
    # ----------------------------------

    config.validate()

    # ----------------------------------
    # 2. Run official transmitter
    # ----------------------------------

    tx_output = run_transmitter(config)

    transmitter_pn = tx_output["pn_sequence"]
    hopping_sequence = tx_output["hop_indices"]

    # ----------------------------------
    # 3. Generate receiver PN sequence
    # ----------------------------------

    receiver_pn = generate_hopping_sequence(
        num_bits=config.num_bits,
        bits_per_hop=config.bits_per_hop,
        num_frequencies=config.num_frequencies,
        pn_seed=config.pn_seed
    )

    # ----------------------------------
    # 4. Check sequence lengths
    # ----------------------------------

    assert len(transmitter_pn) == config.num_hops
    assert len(receiver_pn) == config.num_hops
    assert len(hopping_sequence) == config.num_hops

    print("PN sequence length test passed.")

    # ----------------------------------
    # 5. Check synchronization
    # ----------------------------------

    assert np.array_equal(
        transmitter_pn,
        receiver_pn
    ), "Transmitter and receiver PN sequences are not synchronized."

    assert np.array_equal(
        transmitter_pn,
        hopping_sequence
    ), "PN sequence and hopping indices do not match."

    print("PN synchronization test passed.")

    # ----------------------------------
    # 6. Check valid frequency indices
    # ----------------------------------

    assert np.all(receiver_pn >= 0)
    assert np.all(receiver_pn < config.num_frequencies)

    print("Frequency index validation passed.")

    # ----------------------------------
    # 7. Check reproducibility
    # ----------------------------------

    repeated_sequence = generate_hopping_sequence(
        num_bits=config.num_bits,
        bits_per_hop=config.bits_per_hop,
        num_frequencies=config.num_frequencies,
        pn_seed=config.pn_seed
    )

    assert np.array_equal(
        receiver_pn,
        repeated_sequence
    ), "PN sequence is not reproducible."

    print("PN reproducibility test passed.")

    # ----------------------------------
    # 8. Verify hop frequencies
    # ----------------------------------

    expected_frequencies = np.asarray(
        config.carrier_frequencies
    )[receiver_pn]

    assert np.array_equal(
        expected_frequencies,
        tx_output["hop_frequencies"]
    ), "Hop frequencies do not match PN indices."

    print("Hop frequency mapping test passed.")

    # ----------------------------------
    # 9. Display results
    # ----------------------------------

    print("\n" + "=" * 45)
    print("PN SYNCHRONIZATION RESULTS")
    print("=" * 45)

    print("Number of frequencies:", config.num_frequencies)
    print("Number of bits:", config.num_bits)
    print("Bits per hop:", config.bits_per_hop)
    print("Number of hops:", config.num_hops)

    print("\nFirst 15 PN indices:")
    print(receiver_pn[:15])

    print("\nFirst 15 hop frequencies (Hz):")
    print(expected_frequencies[:15])

    print("\nALL PN SYNCHRONIZATION TESTS PASSED.")


if __name__ == "__main__":
    test_synchronization()