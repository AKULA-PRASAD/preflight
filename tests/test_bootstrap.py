import numpy as np

from preflight import calibration_aware_bootstrap


def ratio(d):
    denom = d["cal"].mean()
    return d["x"].mean() / denom if denom != 0 else np.nan


def test_point_and_ci_recovered_on_clean_data():
    d = {"x": np.full(80, 2.0), "cal": np.full(80, 4.0)}
    out = calibration_aware_bootstrap(ratio, d, n_boot=500, seed=1)
    assert out is not None
    assert abs(out["point"] - 0.5) < 1e-9
    assert out["ci_lo"] <= 0.5 <= out["ci_hi"]


def test_determinism_same_seed():
    rng = np.random.default_rng(0)
    d = {"x": rng.normal(2, 0.3, 40), "cal": rng.normal(4, 0.3, 40)}
    a = calibration_aware_bootstrap(ratio, d, n_boot=300, seed=7)
    b = calibration_aware_bootstrap(ratio, d, n_boot=300, seed=7)
    assert a == b


def test_calibration_uncertainty_widens_ci():
    # noisy calibration should widen the CI vs a (hypothetical) fixed calibration
    rng = np.random.default_rng(2)
    x = rng.normal(2.0, 0.2, 30)
    noisy = {"x": x, "cal": rng.normal(4.0, 1.2, 30)}
    tight = {"x": x, "cal": np.full(30, 4.0)}
    w_noisy = calibration_aware_bootstrap(ratio, noisy, n_boot=800, seed=3)["ci_width"]
    w_tight = calibration_aware_bootstrap(ratio, tight, n_boot=800, seed=3)["ci_width"]
    assert w_noisy > w_tight


def test_returns_none_when_mostly_undefined():
    # calibration mean ~0 -> estimator returns nan most of the time -> abstain (None)
    d = {"x": np.full(60, 1.0), "cal": np.zeros(60)}
    assert calibration_aware_bootstrap(ratio, d, n_boot=200, seed=1) is None
