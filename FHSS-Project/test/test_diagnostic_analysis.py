"""Tests for the report-only FHSS diagnostic figures and CSV files."""

import csv
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1]),
)

from diagnostic_analysis import (
    run_first_nine_diagnostic,
    run_decision_distribution_diagnostic,
)


def test_first_nine_diagnostic_runs_full_simulation_and_reproduces(tmp_path):
    first = run_first_nine_diagnostic(tmp_path)
    second = run_first_nine_diagnostic(tmp_path)

    assert first["plot_path"].exists()
    assert first["csv_path"].exists()

    transmitted = first["result"]["tx"]["tx_bits"]
    first_decisions = first["result"]["rx"]["decision_values"]
    second_decisions = second["result"]["rx"]["decision_values"]

    assert len(transmitted) == 50_000
    assert np.array_equal(first_decisions, second_decisions)
    assert transmitted[:9].tolist() == [1, 1, 0, 1, 0, 0, 1, 1, 0]

    with first["csv_path"].open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 9
    assert [int(row["error"]) for row in rows] == [1, 1, 0, 0, 0, 0, 0, 0, 0]
    assert [int(row["jammer_overlap"]) for row in rows] == [1, 1, 1, 0, 0, 0, 0, 0, 0]
    assert [
        float(rows[index]["carrier_hz"])
        for index in (0, 3, 6)
    ] == [5000.0, 17000.0, 15000.0]
    assert [
        float(rows[index]["decision_value"])
        for index in range(9)
    ] == pytest.approx(first_decisions[:9].tolist())


def test_decision_distribution_uses_actual_fixed_and_fhss_outputs(tmp_path):
    diagnostic = run_decision_distribution_diagnostic(tmp_path)

    assert diagnostic["plot_path"].exists()
    assert diagnostic["csv_path"].exists()

    fixed_errors = diagnostic["fixed_result"]["performance"]["num_errors"]
    fhss_errors = diagnostic["fhss_result"]["performance"]["num_errors"]
    assert fixed_errors == 24_956
    assert fhss_errors == 3_096

    with diagnostic["csv_path"].open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 100_000
    assert sum(row["mode"] == "Fixed" for row in rows) == 50_000
    assert sum(row["mode"] == "FHSS" for row in rows) == 50_000

    fixed_values = np.asarray(
        [float(row["decision_value"]) for row in rows if row["mode"] == "Fixed"],
        dtype=float,
    )
    fhss_values = np.asarray(
        [float(row["decision_value"]) for row in rows if row["mode"] == "FHSS"],
        dtype=float,
    )
    assert fixed_values.size == 50_000
    assert fhss_values.size == 50_000
    assert fixed_values == pytest.approx(
        diagnostic["fixed_result"]["rx"]["decision_values"]
    )
    assert fhss_values == pytest.approx(
        diagnostic["fhss_result"]["rx"]["decision_values"]
    )
