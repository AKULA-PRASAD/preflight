import pytest

from preflight import AnalysisDriftError, assert_locked, fingerprint


def estimator_a(x):
    return sum(x) / len(x)


def estimator_a_reworded(x):
    return sum(x) / len(x)  # same source text? no — comment differs


def test_fingerprint_is_stable_and_16_chars():
    fp1 = fingerprint(estimator_a, version="1.0.0")
    fp2 = fingerprint(estimator_a, version="1.0.0")
    assert fp1 == fp2
    assert len(fp1) == 16


def test_fingerprint_changes_on_source_edit():
    assert fingerprint(estimator_a) != fingerprint(estimator_a_reworded)


def test_fingerprint_changes_on_version_bump():
    assert fingerprint(estimator_a, version="1.0.0") != fingerprint(estimator_a, version="1.0.1")


def test_fingerprint_captures_config_values_via_repr():
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class Cfg:
        threshold: float

    assert fingerprint(estimator_a, Cfg(0.10)) != fingerprint(estimator_a, Cfg(0.30))


def test_assert_locked_passes_and_fails():
    fp = fingerprint(estimator_a, version="1.0.0")
    assert_locked(fp, fp)  # no raise
    with pytest.raises(AnalysisDriftError):
        assert_locked(fp, "deadbeefdeadbeef")


def test_fingerprint_requires_something():
    with pytest.raises(ValueError):
        fingerprint()
