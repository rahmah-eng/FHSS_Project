from dataclasses import dataclass
import numpy as np


@dataclass
class SimulationConfig:

    # ==============================
    # 1. Simulation Parameters
    # ==============================

    num_bits: int = 10_000

    bit_rate: float = 1_000

    sampling_frequency: float = 100_000

    modulation: str = "BPSK"

    hopping_type: str = "Slow"

    # ==============================
    # 2. Frequency Hopping Parameters
    # ==============================

    num_frequencies: int = 8

    bits_per_hop: int = 3

    carrier_frequencies: tuple = (
        5_000,
        7_000,
        9_000,
        11_000,
        13_000,
        15_000,
        17_000,
        19_000
    )

    # ==============================
    # 3. Channel Parameters
    # ==============================

    snr_db: float = 10.0

    interference_enabled: bool = True

    jammer_frequency: float = 5_000

    jammer_power: float = 0.0

    # ==============================
    # 4. Random Seeds
    # ==============================

    pn_seed: int = 42

    bits_seed: int = 100

    noise_seed: int = 200

    jammer_seed: int = 300

    # ==============================
    # 5. Derived Parameters
    # ==============================

    @property
    def bit_duration(self):
        return 1.0 / self.bit_rate

    @property
    def samples_per_bit(self):
        return int(
            self.sampling_frequency / self.bit_rate
        )

    @property
    def hop_duration(self):
        return self.bits_per_hop * self.bit_duration

    @property
    def num_hops(self):
        return int(np.ceil(
            self.num_bits / self.bits_per_hop
        ))

    @property
    def time_duration(self):
        return self.num_bits * self.bit_duration

    @property
    def total_samples(self):
        return self.num_bits * self.samples_per_bit

    def validate(self):

        if self.num_bits <= 0:
            raise ValueError(
                f"num_bits must be positive, got {self.num_bits}"
            )

        if self.bit_rate <= 0:
            raise ValueError(
                f"bit_rate must be positive, got {self.bit_rate}"
            )

        if self.sampling_frequency <= 0:
            raise ValueError(
                f"sampling_frequency must be positive, "
                f"got {self.sampling_frequency}"
            )

        if self.bits_per_hop <= 0:
            raise ValueError(
                f"bits_per_hop must be positive, got {self.bits_per_hop}"
            )

        if self.num_frequencies != len(self.carrier_frequencies):
            raise ValueError(
                f"num_frequencies ({self.num_frequencies}) must equal "
                f"len(carrier_frequencies) "
                f"({len(self.carrier_frequencies)})"
            )

        if self.samples_per_bit < 2:
            raise ValueError(
                f"samples_per_bit must be >= 2, "
                f"got {self.samples_per_bit}"
            )

        if max(self.carrier_frequencies) >= self.sampling_frequency / 2:
            raise ValueError(
                f"All carrier frequencies must be below Nyquist "
                f"({self.sampling_frequency / 2} Hz), "
                f"got max {max(self.carrier_frequencies)} Hz"
            )

        if self.modulation != "BPSK":
            raise ValueError(
                f"modulation must be 'BPSK', got {self.modulation!r}"
            )

        if self.hopping_type != "Slow":
            raise ValueError(
                f"hopping_type must be 'Slow', got {self.hopping_type!r}"
            )

        if self.interference_enabled and (
            self.jammer_frequency not in self.carrier_frequencies
        ):
            raise ValueError(
                f"jammer_frequency ({self.jammer_frequency}) must be one of "
                f"carrier_frequencies {self.carrier_frequencies}"
            )

        return True


# Default Configuration
DEFAULT_CONFIG = SimulationConfig()


# Run Configuration Test
if __name__ == "__main__":

    config = DEFAULT_CONFIG

    print("FHSS Simulation Configuration")
    print("-----------------------------")

    print("Number of bits:", config.num_bits)
    print("Bit rate:", config.bit_rate)
    print("Sampling frequency:", config.sampling_frequency)
    print("Number of frequencies:", config.num_frequencies)
    print("Bits per hop:", config.bits_per_hop)
    print("Number of hops:", config.num_hops)
    print("Bit duration:", config.bit_duration)
    print("Hop duration:", config.hop_duration)
    print("Samples per bit:", config.samples_per_bit)
    print("Total samples:", config.total_samples)
    print("Configuration valid:", config.validate())