import pytest

from preflight import decide

LABELS = ("NEGLIGIBLE", "INTERMEDIATE", "MEANINGFUL")


def test_below_band():
    d = decide(0.01, 0.08, lo=0.10, hi=0.30, labels=LABELS)
    assert d.call == "NEGLIGIBLE" and d.decisive


def test_above_band():
    d = decide(0.35, 0.60, lo=0.10, hi=0.30, labels=LABELS)
    assert d.call == "MEANINGFUL" and d.decisive


def test_within_band():
    d = decide(0.15, 0.28, lo=0.10, hi=0.30, labels=LABELS)
    assert d.call == "INTERMEDIATE" and d.decisive


def test_straddle_lower_boundary_abstains():
    d = decide(0.05, 0.20, lo=0.10, hi=0.30, labels=LABELS)
    assert d.call == "ABSTAIN" and not d.decisive


def test_straddle_upper_boundary_abstains():
    d = decide(0.22, 0.35, lo=0.10, hi=0.30, labels=LABELS)
    assert d.call == "ABSTAIN" and not d.decisive


def test_touching_boundary_is_decisive_not_straddling():
    # CI exactly at lo counts as entirely <= lo
    assert decide(0.02, 0.10, lo=0.10, hi=0.30, labels=LABELS).call == "NEGLIGIBLE"


def test_validation_errors():
    with pytest.raises(ValueError):
        decide(0.1, 0.2, lo=0.30, hi=0.10)       # lo not < hi
    with pytest.raises(ValueError):
        decide(0.5, 0.1, lo=0.10, hi=0.30)       # ci_lo > ci_hi
    with pytest.raises(ValueError):
        decide(0.1, 0.2, lo=0.10, hi=0.30, labels=("a", "b"))  # not 3 labels
