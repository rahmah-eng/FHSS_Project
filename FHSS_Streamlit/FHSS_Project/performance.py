"""performance.py  (Member 4)
BER calculation, SNR analysis, Fixed vs FHSS comparison.
Assumption: config is a dict.
"""
import numpy as np
from copy import deepcopy

from system_simulation import run_simulation


def calculate_ber(tx_bits, rx_bits):
    tx_bits = np.asarray(tx_bits).ravel()
    rx_bits = np.asarray(rx_bits).ravel()

    if len(tx_bits) != len(rx_bits):
        raise ValueError(
            f"Length mismatch: tx_bits={len(tx_bits)}, rx_bits={len(rx_bits)}"
        )
    if len(tx_bits) == 0:
        raise ValueError("Empty bit arrays")

    num_errors = int(np.sum(tx_bits != rx_bits))
    num_total_bits = int(len(tx_bits))
    return {
        "num_errors": num_errors,
        "num_total_bits": num_total_bits,
        "ber": num_errors / num_total_bits,
    }


def _run_once(config):
    return run_simulation(config)["performance"]


def simulate_ber_vs_snr(config, snr_values):
    ber_values = []
    for snr in snr_values:
        cfg = deepcopy(config)
        cfg["snr_db"] = snr
        ber_values.append(_run_once(cfg)["ber"])
    return {
        "snr_values": np.array(snr_values),
        "ber_values": np.array(ber_values),
    }


def _fixed_config(config):
    """Fixed-frequency system = one carrier only (jammer sits on it)."""
    cfg = deepcopy(config)
    cfg["num_frequencies"] = 1
    return cfg


def compare_fixed_vs_fhss(config):
    fhss_ber = _run_once(deepcopy(config))["ber"]
    fixed_ber = _run_once(_fixed_config(config))["ber"]
    return {"fixed_ber": fixed_ber, "fhss_ber": fhss_ber}


# ---- extra helpers (not in the agreed interface, used by dashboard) ----

def run_four_scenarios(config):
    """FHSS / Fixed, each with and without interference."""
    out = {}
    for name, base in (("FHSS", config), ("Fixed", _fixed_config(config))):
        for jam in (False, True):
            cfg = deepcopy(base)
            cfg["interference_enabled"] = jam
            label = f"{name} + {'Jammer' if jam else 'No Jammer'}"
            out[label] = _run_once(cfg)["ber"]
    return out


def simulate_ber_vs_num_frequencies(config, freq_counts):
    bers = []
    for n in freq_counts:
        cfg = deepcopy(config)
        cfg["num_frequencies"] = int(n)
        bers.append(_run_once(cfg)["ber"])
    return {"freq_counts": np.array(freq_counts), "ber_values": np.array(bers)}
