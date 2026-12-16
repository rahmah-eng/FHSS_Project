"""Test AWGN and narrowband jammer channel models."""

import numpy as np
import matplotlib.pyplot as plt
from dataclasses import replace

from config import DEFAULT_CONFIG
from channel import add_awgn, add_narrowband_jammer


config = DEFAULT_CONFIG
config.validate()

# Generate a test carrier signal.
number_of_samples = 2000

time = (
    np.arange(number_of_samples) /
    config.sampling_frequency
)

test_signal = np.cos(
    2 * np.pi * 7000 * time
)

# Test 1: AWGN
noisy_signal, noise = add_awgn(
    test_signal,
    snr_db=config.snr_db,
    noise_seed=config.noise_seed
)

assert noisy_signal.shape == test_signal.shape
assert noise.shape == test_signal.shape
assert np.all(np.isfinite(noisy_signal))

measured_noise_power = np.mean(noise ** 2)

print("TEST 1: AWGN")
print("Input signal power:", np.mean(test_signal ** 2))
print("Measured noise power:", measured_noise_power)
print("AWGN test passed.")


# Test 2: Narrowband jammer
jammer_config = replace(
    config,
    interference_enabled=True
)

jammed_signal, jammer = add_narrowband_jammer(
    test_signal,
    jammer_config
)

assert jammed_signal.shape == test_signal.shape
assert jammer.shape == test_signal.shape
assert np.all(np.isfinite(jammed_signal))

print("\nTEST 2: NARROWBAND JAMMER")
print("Jammer frequency:", config.jammer_frequency, "Hz")
print("Jammer power setting:", config.jammer_power, "dB")
print("Jammer test passed.")


# Test 3: Jammer disabled
disabled_config = replace(
    config,
    interference_enabled=False
)

unchanged_signal, zero_jammer = add_narrowband_jammer(
    test_signal,
    disabled_config
)

assert np.allclose(unchanged_signal, test_signal)
assert np.allclose(zero_jammer, 0)

print("\nTEST 3: JAMMER DISABLED")
print("Jammer disabled test passed.")


# Plot results
plt.figure(figsize=(12, 9))

plt.subplot(3, 1, 1)
plt.plot(time[:300], test_signal[:300])
plt.title("Original Signal")
plt.ylabel("Amplitude")
plt.grid(True)

plt.subplot(3, 1, 2)
plt.plot(time[:300], noisy_signal[:300])
plt.title("Signal After AWGN")
plt.ylabel("Amplitude")
plt.grid(True)

plt.subplot(3, 1, 3)
plt.plot(time[:300], jammed_signal[:300])
plt.title("Signal After Narrowband Jammer")
plt.xlabel("Time (seconds)")
plt.ylabel("Amplitude")
plt.grid(True)

plt.tight_layout()
plt.show()

print("\nALL CHANNEL TESTS PASSED.")
