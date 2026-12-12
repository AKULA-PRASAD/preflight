import pytest

from preflight import run_gates


def test_all_pass():
    r = run_gates((True, "snr ok"), (True, "control fired"))
    assert r.passed and r.failures == () and bool(r) is True


def test_collects_failures_in_order():
    r = run_gates(
        (True, "snr ok"),
        (False, "positive control did not fire"),
        (False, "recovery below floor"),
    )
    assert not r.passed
    assert r.failures == ("positive control did not fire", "recovery below floor")
    assert bool(r) is False


def test_bad_check_shape_raises():
    with pytest.raises(ValueError):
        run_gates((True,))  # not a (bool, reason) pair
