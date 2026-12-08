MEMBER 2 — FHSS TRANSMITTER

Files
-----
pn_generator.py
    Generates reproducible pseudo-random frequency indices.

transmitter.py
    Generates random binary data, applies BPSK mapping, performs Slow
    Frequency Hopping, and returns the agreed transmitter dictionary.

test_transmitter.py
    Tests array shapes and index ranges, then exports the outputs to results/.

Shared interfaces
-----------------
generate_bits(num_bits, seed=42)
generate_pn_sequence(num_frequencies, seed=42, length=None)
generate_hopping_sequence(num_bits, bits_per_hop, num_frequencies, pn_seed=42)
bpsk_modulation(tx_bits)
generate_transmitted_signal(tx_bits, hop_frequencies, config)
run_transmitter(config)

Important implementation details
---------------------------------
1. BPSK mapping is exactly: 0 -> -1 and 1 -> +1.
2. Slow FHSS assigns one carrier frequency to each group of 3 bits.
3. The final hop contains the remaining bit(s).
4. hop_indices / hopping_sequence contain integer indices 0..7, not Hz values.
5. hop_frequencies contains the actual carrier frequencies in Hz.
6. The time vector is global: t = arange(total_samples) / sampling_frequency.
   The carrier is generated from this global time vector in every hop.
7. The PN sequence is reproducible from pn_seed. The Receiver must reproduce
   the same sequence using the same algorithm, seed, number of frequencies,
   number of bits, and bits_per_hop.

Expected values for the supplied setup
--------------------------------------
Number of bits: 10000
Samples per bit: 100
Total samples: 1000000
Number of hops: ceil(10000 / 3) = 3334

Integration note
----------------
The test script currently assumes that config.py exposes a dataclass instance
named `config`. If the existing file uses another instance name, update only
the import line in test_transmitter.py. Do not change config.py to match this
assumption.
