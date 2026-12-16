"""Run:  python -m pytest tests/test_performance.py   (from FHSS_Project/)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "FHSS-Project")))
import numpy as np
import pytest

from performance import calculate_ber


def test_zero_errors():
    bits = np.array([0, 1, 1, 0])
    r = calculate_ber(bits, bits.copy())
    assert r == {"num_errors": 0, "num_total_bits": 4, "ber": 0.0}


def test_some_errors():
    r = calculate_ber(np.array([0, 1, 1, 0]), np.array([1, 1, 0, 0]))
    assert r["num_errors"] == 2 and r["ber"] == 0.5


def test_length_mismatch():
    with pytest.raises(ValueError):
        calculate_ber(np.zeros(4), np.zeros(5))
