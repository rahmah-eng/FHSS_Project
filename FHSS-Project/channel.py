"""Channel models for the FHSS simulation."""

import numpy as np
from dataclasses import replace


def _validate_signal(signal):
    """Validate and convert an input signal to a 1D float array."""
    signal = np.asarray(signal, dtype=float)

    if signal.ndim != 1 or signal.size == 0:
        raise ValueError("Signal must be a non-empty 1D array.")

    if not np.all(np.isfinite(signal)):
        raise ValueError("Signal contains invalid values.")

    return signal


def add_awgn(signal, snr_db, noise_seed=200):
    """
    Add Additive White Gaussian Noise.

    Returns
    -------
    noisy_signal : ndarray
    noise : ndarray
    """
    signal = _validate_signal(signal)

    if not np.isfinite(snr_db):
        raise ValueError("SNR must be finite.")

    signal_power = np.mean(signal ** 2)

    if signal_power <= 0:
        raise ValueError("Input signal power must be greater than zero.")

    snr_linear = 10 ** (snr_db / 10)
    noise_power = signal_power / snr_linear
    noise_std = np.sqrt(noise_power)

    rng = np.random.default_rng(noise_seed)

    noise = rng.normal(
        loc=0.0,
        scale=noise_std,
        size=signal.shape
    )

    noisy_signal = signal + noise

    return noisy_signal, noise


def add_narrowband_jammer(signal, config):
    """
    Add a sinusoidal narrowband jammer to the input signal.

    config.jammer_power is expressed in dB relative to
    the power of the input signal.
    """
    signal = _validate_signal(signal)

    if not config.interference_enabled:
        return signal.copy(), np.zeros_like(signal)

    if config.sampling_frequency <= 0:
        raise ValueError("Sampling frequency must be positive.")

    if config.jammer_frequency <= 0:
        raise ValueError("Jammer frequency must be positive.")

    if config.jammer_frequency >= config.sampling_frequency / 2:
        raise ValueError("Jammer frequency must be below Nyquist frequency.")

    signal_power = np.mean(signal ** 2)

    if signal_power <= 0:
        raise ValueError("Input signal power must be greater than zero.")

    jammer_power = signal_power * (
        10 ** (config.jammer_power / 10)
    )

    jammer_amplitude = np.sqrt(2 * jammer_power)

    time = (
        np.arange(signal.size) / config.sampling_frequency
    )

    rng = np.random.default_rng(config.jammer_seed)

    phase = rng.uniform(0, 2 * np.pi)

    jammer = jammer_amplitude * np.sin(
        2 * np.pi * config.jammer_frequency * time + phase
    )

    jammed_signal = signal + jammer

    return jammed_signal, jammer


def run_channel(
    tx_signal, config, noise_enabled=True, interference_enabled=None
):
    """Apply the configured channel and return its signal components."""
    tx_signal = _validate_signal(tx_signal)
    if interference_enabled is None:
        interference_enabled = config.interference_enabled

    channel_config = (
        config if config.interference_enabled == interference_enabled
        else replace(config, interference_enabled=interference_enabled)
    )

    if noise_enabled:
        signal, noise = add_awgn(
            tx_signal,
            snr_db=config.snr_db,
            noise_seed=config.noise_seed,
        )
    else:
        signal = tx_signal.copy()
        noise = np.zeros_like(tx_signal)

    if interference_enabled:
        _, interference = add_narrowband_jammer(
            tx_signal, channel_config
        )
        signal = signal + interference
    else:
        interference = np.zeros_like(tx_signal)

    return {
        "received_signal": signal,
        "noise_signal": noise,
        "interference_signal": interference,
        "noise_power": float(np.mean(noise ** 2)),
        "interference_enabled": bool(interference_enabled),
    }
