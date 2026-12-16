"""End-to-end tests for the real FHSS modules."""

from dataclasses import asdict, replace
from pathlib import Path
import sys

import numpy as np

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[2]
        / "FHSS_Streamlit"
        / "FHSS_Project"
    ),
)

from config import DEFAULT_CONFIG
from performance import compare_fixed_vs_fhss
from receiver import run_receiver
from snr_analysis import simulate_ber_vs_snr
from system_simulation import run_simulation
from transmitter import run_transmitter
from widgets import build_visual


def small_config(**overrides):
    values = {"num_bits": 1000, **overrides}
    return replace(DEFAULT_CONFIG, **values)


def test_ideal_transmission_recovers_all_bits():
    result = run_simulation(
        small_config(interference_enabled=False),
        noise_enabled=False,
    )

    assert result["performance"]["ber"] == 0
    assert result["performance"]["num_errors"] == 0
    assert len(result["rx"]["rx_bits"]) == 1000


def test_receiver_regenerates_hopping_sequence_for_partial_final_hop():
    config = small_config(num_bits=1001, pn_seed=731)
    tx_output = run_transmitter(config)
    receiver_output = run_receiver(
        {"received_signal": tx_output["tx_signal"]},
        {},
        config,
    )

    assert len(tx_output["hop_indices"]) == config.num_hops == 334
    assert config.num_bits % config.bits_per_hop == 2
    assert np.array_equal(
        receiver_output["rx_hop_indices"], tx_output["hop_indices"]
    )
    assert np.array_equal(receiver_output["rx_bits"], tx_output["tx_bits"])


def test_awgn_and_jammer_channel_outputs():
    awgn_result = run_simulation(
        small_config(
            snr_db=0,
            interference_enabled=False,
        )
    )
    assert np.any(awgn_result["channel"]["noise_signal"] != 0)
    assert not np.any(
        awgn_result["channel"]["interference_signal"] != 0
    )

    jammer_result = run_simulation(
        small_config(
            snr_db=0,
            interference_enabled=True,
        )
    )
    assert np.any(jammer_result["channel"]["noise_signal"] != 0)
    assert np.any(
        jammer_result["channel"]["interference_signal"] != 0
    )
    assert jammer_result["channel"]["interference_enabled"]


def test_jammer_power_is_relative_to_transmitted_signal_across_snr():
    config = small_config(num_bits=3000, num_frequencies=1,
                          carrier_frequencies=(5000,), jammer_frequency=5000)
    low_snr = run_simulation(replace(config, snr_db=-20))
    high_snr = run_simulation(replace(config, snr_db=10))

    tx_power = np.mean(low_snr["tx"]["tx_signal"] ** 2)
    low_jammer_power = np.mean(
        low_snr["channel"]["interference_signal"] ** 2
    )
    high_jammer_power = np.mean(
        high_snr["channel"]["interference_signal"] ** 2
    )

    assert np.isclose(low_snr["channel"]["noise_power"],
                      high_snr["channel"]["noise_power"] * 1000)
    assert np.isclose(low_jammer_power, tx_power)
    assert np.isclose(high_jammer_power, tx_power)


def test_fixed_frequency_comparison_accepts_dashboard_config():
    results = compare_fixed_vs_fhss(asdict(small_config()))

    assert set(results) == {"fixed_ber", "fhss_ber"}
    assert all(0 <= ber <= 1 for ber in results.values())


def test_ber_vs_snr_analysis_returns_one_result_per_snr():
    results = simulate_ber_vs_snr(
        small_config(interference_enabled=False),
        [0, 5, 10],
    )

    assert [item["snr_db"] for item in results] == [0, 5, 10]
    assert all(item["total_bits"] == 1000 for item in results)
    assert all(0 <= item["ber"] <= 1 for item in results)


def test_dashboard_marks_only_hops_on_the_jammer_frequency():
    config = small_config()
    result = run_simulation(config)
    visual = build_visual(result, asdict(config))
    expected = [
        config.interference_enabled
        and config.carrier_frequencies[index] == config.jammer_frequency
        for index in visual["hops"]
    ]

    assert visual["jam"] == expected
