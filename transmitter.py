

"""FHSS transmitter: random bits, BPSK, and Slow Frequency Hopping."""

import numpy as np

from pn_generator import generate_pn_sequence, generate_hopping_sequence


def _get_config_value(config, name):
    """Read a field from the shared configuration dataclass."""
    try:
        return getattr(config, name)
    except AttributeError as exc:
        raise AttributeError(
            f"The shared config object is missing the required field: {name}"
        ) from exc


def generate_bits(num_bits, seed=42):
    """Generate reproducible binary data containing only 0 and 1."""
    if num_bits < 1:
        raise ValueError("num_bits must be positive.")

    rng = np.random.default_rng(seed)

    return rng.integers(
        0, 2, size=num_bits, dtype=np.int8
    )


def bpsk_modulation(tx_bits):
    """
    BPSK mapping:
    bit 0 -> -1
    bit 1 -> +1
    """
    bits = np.asarray(tx_bits)

    if not np.all(np.isin(bits, [0, 1])):
        raise ValueError("tx_bits must contain only binary values 0 and 1.")

    return (2 * bits.astype(np.int8) - 1).astype(float)


def generate_transmitted_signal(tx_bits, hop_frequencies, config):
    """Generate the real-valued passband Slow-FHSS BPSK signal."""

    bits = np.asarray(tx_bits, dtype=np.int8)
    hop_frequencies = np.asarray(hop_frequencies, dtype=float)

    bit_rate = _get_config_value(config, "bit_rate")
    sampling_frequency = _get_config_value(config, "sampling_frequency")
    bits_per_hop = _get_config_value(config, "bits_per_hop")

    if bit_rate <= 0 or sampling_frequency <= 0:
        raise ValueError("Bit rate and sampling frequency must be positive.")

    if bits_per_hop < 1:
        raise ValueError("bits_per_hop must be positive.")

    samples_per_bit_float = sampling_frequency / bit_rate
    samples_per_bit = int(round(samples_per_bit_float))

    if not np.isclose(samples_per_bit_float, samples_per_bit):
        raise ValueError(
            "sampling_frequency / bit_rate must be an integer."
        )

    expected_hops = (
        len(bits) + bits_per_hop - 1
    ) // bits_per_hop

    if len(hop_frequencies) != expected_hops:
        raise ValueError(
            f"Expected {expected_hops} hop frequencies, "
            f"got {len(hop_frequencies)}."
        )

    total_samples = len(bits) * samples_per_bit

    # Global time vector, shared with the Receiver convention.
    time = np.arange(total_samples, dtype=float) / sampling_frequency

    symbols = bpsk_modulation(bits)

    tx_signal = np.empty(total_samples, dtype=float)

    # Slow Frequency Hopping:
    # Each carrier frequency is used for bits_per_hop bits.
    for hop_number, carrier_frequency in enumerate(hop_frequencies):

        first_bit = hop_number * bits_per_hop
        last_bit = min(first_bit + bits_per_hop, len(bits))

        first_sample = first_bit * samples_per_bit
        last_sample = last_bit * samples_per_bit

        bit_symbols = np.repeat(
            symbols[first_bit:last_bit],
            samples_per_bit
        )

        carrier = np.cos(
            2 * np.pi * carrier_frequency *
            time[first_sample:last_sample]
        )

        tx_signal[first_sample:last_sample] = bit_symbols * carrier

    return tx_signal


def run_transmitter(config):
    """Run the complete FHSS transmitter and return shared outputs."""

    num_bits = _get_config_value(config, "num_bits")
    bits_seed = getattr(config, "bits_seed", 100)
    pn_seed = _get_config_value(config, "pn_seed")

    num_frequencies = _get_config_value(config, "num_frequencies")
    bits_per_hop = _get_config_value(config, "bits_per_hop")

    carrier_frequencies = np.asarray(
        _get_config_value(config, "carrier_frequencies"),
        dtype=float
    )

    hopping_type = _get_config_value(config, "hopping_type")
    modulation = _get_config_value(config, "modulation")

    if modulation.upper() != "BPSK":
        raise ValueError("This transmitter supports BPSK only.")

    if hopping_type.lower() != "slow":
        raise ValueError(
            "This implementation supports Slow Frequency Hopping only."
        )

    if len(carrier_frequencies) != num_frequencies:
        raise ValueError(
            "The number of carrier frequencies must equal num_frequencies."
        )

    if bits_per_hop < 1:
        raise ValueError("bits_per_hop must be positive.")

    # 1. Generate random binary data.
    tx_bits = generate_bits(
        num_bits,
        seed=bits_seed
    )

    # 2. Calculate the required number of hops.
    num_hops = (
        num_bits + bits_per_hop - 1
    ) // bits_per_hop

    # 3. Generate PN sequence.
    pn_sequence = generate_pn_sequence(
        num_frequencies=num_frequencies,
        seed=pn_seed,
        length=num_hops
    )

    # 4. Generate hopping indices using the same PN seed.
    hop_indices = generate_hopping_sequence(
        num_bits=num_bits,
        bits_per_hop=bits_per_hop,
        num_frequencies=num_frequencies,
        pn_seed=pn_seed
    )

    # Ensure both sequences are synchronized.
    if not np.array_equal(pn_sequence, hop_indices):
        raise ValueError(
            "PN sequence and hopping indices are not synchronized."
        )

    # 5. Select actual carrier frequencies.
    hop_frequencies = carrier_frequencies[hop_indices]

    # 6. Generate transmitted BPSK FHSS signal.
    tx_signal = generate_transmitted_signal(
        tx_bits=tx_bits,
        hop_frequencies=hop_frequencies,
        config=config
    )

    # 7. Generate global time vector.
    sampling_frequency = _get_config_value(
        config, "sampling_frequency"
    )

    time = (
        np.arange(len(tx_signal), dtype=float)
        / sampling_frequency
    )

    # 8. Return all shared project outputs.
    return {
        "tx_bits": tx_bits,
        "pn_sequence": pn_sequence,
        "hop_indices": hop_indices,
        "hop_frequencies": hop_frequencies,
        "tx_signal": tx_signal,
        "time": time,
        "carrier_frequencies": carrier_frequencies,

        # Additional aliases used in the integration brief.
        "transmitted_bits": tx_bits,
        "transmitted_signal": tx_signal,
        "hopping_sequence": hop_indices,
    }
