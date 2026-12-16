"""FHSS receiver: de-hopping and coherent BPSK demodulation."""

import numpy as np

from pn_generator import generate_hopping_sequence


def dehop_signal(received_signal, hopping_sequence, config):
    """
    Remove frequency hopping using the shared hopping sequence.

    Parameters
    ----------
    received_signal : ndarray
        Real-valued received FHSS signal.
    hopping_sequence : ndarray
        Integer carrier indices in the range [0, num_frequencies - 1].
    config : SimulationConfig
        Shared simulation configuration.

    Returns
    -------
    ndarray
        De-hopped baseband signal.
    """

    received_signal = np.asarray(received_signal, dtype=float)
    hopping_sequence = np.asarray(hopping_sequence)

    if received_signal.ndim != 1 or received_signal.size == 0:
        raise ValueError("Received signal must be a non-empty 1D array.")

    if not np.all(np.isfinite(received_signal)):
        raise ValueError("Received signal contains invalid values.")

    if received_signal.size != config.total_samples:
        raise ValueError(
            f"Expected {config.total_samples} samples, "
            f"received {received_signal.size}."
        )

    if hopping_sequence.ndim != 1:
        raise ValueError("Hopping sequence must be a 1D array.")

    if not np.issubdtype(hopping_sequence.dtype, np.integer):
        raise ValueError("Hopping sequence must contain integer indices.")

    if hopping_sequence.size != config.num_hops:
        raise ValueError(
            f"Expected {config.num_hops} hops, "
            f"received {hopping_sequence.size}."
        )

    if np.any(hopping_sequence < 0) or np.any(
        hopping_sequence >= config.num_frequencies
    ):
        raise ValueError("Hopping sequence contains invalid frequency indices.")

    baseband_signal = np.zeros_like(received_signal)

    samples_per_bit = config.samples_per_bit

    for hop_number, frequency_index in enumerate(hopping_sequence):

        first_bit = hop_number * config.bits_per_hop

        last_bit = min(
            first_bit + config.bits_per_hop,
            config.num_bits
        )

        first_sample = first_bit * samples_per_bit
        last_sample = last_bit * samples_per_bit

        carrier_frequency = config.carrier_frequencies[
            frequency_index
        ]

        time = (
            np.arange(first_sample, last_sample)
            / config.sampling_frequency
        )

        local_carrier = np.cos(
            2 * np.pi * carrier_frequency * time
        )

        # Coherent down-conversion
        baseband_signal[first_sample:last_sample] = (
            2
            * received_signal[first_sample:last_sample]
            * local_carrier
        )

    return baseband_signal


def bpsk_demodulate(baseband_signal, config):
    """
    Recover binary data using coherent BPSK decisions.

    Returns
    -------
    received_bits : ndarray
        Recovered binary data.
    decision_values : ndarray
        Average baseband value for each bit.
    """

    baseband_signal = np.asarray(baseband_signal, dtype=float)

    if baseband_signal.ndim != 1:
        raise ValueError("Baseband signal must be a 1D array.")

    if baseband_signal.size != config.total_samples:
        raise ValueError(
            f"Expected {config.total_samples} samples, "
            f"received {baseband_signal.size}."
        )

    if not np.all(np.isfinite(baseband_signal)):
        raise ValueError("Baseband signal contains invalid values.")

    samples_per_bit = config.samples_per_bit

    # Divide the signal into individual bit intervals.
    bit_samples = baseband_signal.reshape(
        config.num_bits,
        samples_per_bit
    )

    # Integrate-and-dump using the average value.
    decision_values = np.mean(bit_samples, axis=1)

    # BPSK decision rule:
    # Positive value -> bit 1
    # Negative value -> bit 0
    received_bits = (
        decision_values >= 0
    ).astype(np.int8)

    return received_bits, decision_values


def run_receiver(channel_output, tx_output, config):
    """Regenerate the shared hop sequence and recover the received bits.

    tx_output remains in the signature for compatibility with the system
    integration interface; de-hopping uses the receiver's local sequence.
    """
    received_signal = np.asarray(
        channel_output["received_signal"], dtype=float
    )
    hop_indices = generate_hopping_sequence(
        num_bits=config.num_bits,
        bits_per_hop=config.bits_per_hop,
        num_frequencies=config.num_frequencies,
        pn_seed=config.pn_seed,
    )
    demodulated_signal = dehop_signal(
        received_signal, hop_indices, config
    )
    received_bits, decision_values = bpsk_demodulate(
        demodulated_signal, config
    )

    return {
        "rx_bits": received_bits,
        "demodulated_signal": demodulated_signal,
        "rx_hop_indices": hop_indices.copy(),
        "rx_signal": received_signal,
        "decision_values": decision_values,
    }