"""Pseudo-random frequency-index generation for the FHSS transmitter."""

import numpy as np


def generate_pn_sequence(num_frequencies, seed=42, length=None):
    """
    Generate a reproducible pseudo-random sequence of frequency indices.

    Parameters
    ----------
    num_frequencies : int
        Number of available carrier frequencies.
    seed : int
        Shared PN seed. The transmitter and receiver must use the same seed.
    length : int, optional
        Number of hops required. If omitted, one index per frequency is generated.

    Returns
    -------
    np.ndarray
        Integer indices in the range [0, num_frequencies - 1].
    """
    if not isinstance(num_frequencies, (int, np.integer)) or num_frequencies < 1:
        raise ValueError("num_frequencies must be a positive integer.")
    if length is not None and (
        not isinstance(length, (int, np.integer)) or length < 0
    ):
        raise ValueError("length must be a non-negative integer.")

    sequence_length = num_frequencies if length is None else length
    rng = np.random.default_rng(seed)
    return rng.integers(0, num_frequencies, size=sequence_length, dtype=np.int64)


def generate_hopping_sequence(
    num_bits, bits_per_hop, num_frequencies, pn_seed=42
):
    """Generate one frequency index for every Slow-FHSS hop."""
    if num_bits < 1 or bits_per_hop < 1:
        raise ValueError("num_bits and bits_per_hop must be positive.")

    num_hops = (num_bits + bits_per_hop - 1) // bits_per_hop
    return generate_pn_sequence(
        num_frequencies=num_frequencies,
        seed=pn_seed,
        length=num_hops,
    )
