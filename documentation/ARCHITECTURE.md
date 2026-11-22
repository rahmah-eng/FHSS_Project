
# SFHSS Project - Interface Contract

## 1. Shared Configuration

All members must use:

from config import SimulationConfig, DEFAULT_CONFIG

Configuration type: SimulationConfig

Access parameters using dot notation.

Example:
config.num_bits
config.sampling_frequency
config.carrier_frequencies

## 2. Naming and Data Conventions

- Signal arrays: NumPy arrays
- Binary data: Integer arrays containing 0 and 1
- Frequency unit: Hz
- Time unit: Seconds
- SNR unit: dB
- Jammer power unit: dB relative to signal power
- Transmitted signal: Real-valued passband samples

## 3. Transmitter

Main function:
run_transmitter(config)

Required output fields:
tx_bits
pn_sequence
hop_indices
hop_frequencies
tx_signal
time
carrier_frequencies

## 4. Channel

Main function:
run_channel(tx_signal, config)

Required output fields:
received_signal
noise_signal
interference_signal
noise_power
interference_enabled

All output signal arrays must have the same
length as tx_signal.

## 5. Receiver

Main function:
run_receiver(channel_output, tx_output, config)

Required output fields:
rx_bits
demodulated_signal
rx_hop_indices
rx_signal

rx_bits must have the same length as tx_bits.

## 6. Performance

Main functions:
calculate_ber(tx_bits, rx_bits)
simulate_ber_vs_snr(config, snr_values)
compare_fixed_vs_fhss(config)

BER output:
num_errors
num_total_bits
ber

## 7. Integration Rules

- Do not rename agreed fields.
- Do not change function signatures without team approval.
- Validate array lengths before processing.
- All modules must use the same configuration.
- All random generators must use the agreed seeds.
