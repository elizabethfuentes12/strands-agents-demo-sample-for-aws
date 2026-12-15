"""Tests for the demo 01 calculator and current_time tools (no model, no AWS).

Run: python test_tools.py   (or: pytest test_tools.py)
"""
import time

from tools import calculator, current_time


def test_arithmetic():
    assert calculator("23 * 47") == "1081"
    assert calculator("2^10") == "1024"
    assert calculator("sqrt(16) + 1") == "5.0"


def test_code_is_rejected():
    assert calculator("__import__('os')").startswith("Error")
    assert calculator("().__class__").startswith("Error")


def test_huge_powers_are_rejected_fast():
    start = time.monotonic()
    for expr in ("(((9**100)**100)**100)**100", "9**999999", "(10**100)**100", "(2**100)*" * 50 + "1"):
        assert calculator(expr).startswith("Error"), expr
    assert time.monotonic() - start < 1


def test_deep_nesting_and_long_input():
    out = calculator("-" * 5000 + "1")
    assert out.startswith("Error")
    assert len(out) < 200


def test_division_by_zero():
    assert calculator("1/0").startswith("Error")


def test_current_time():
    assert current_time().endswith("+00:00")
    assert current_time("Europe/Madrid")[:4].isdigit()
    assert current_time("Mars/Olympus").startswith("Error")


def test_round_digits_are_capped():
    start = time.monotonic()
    assert calculator("round(5, -10**8)") == "0"
    assert calculator("round(3.14159, 2)") == "3.14"
    assert time.monotonic() - start < 1


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"  PASS {name}")
    print("All tool tests passed.")

