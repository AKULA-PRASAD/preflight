"""Calibration-aware bootstrap — resample the WHOLE pipeline, calibration included.

Why not add errors in quadrature: when a result depends on calibration/reference
measurements (recovery standards, a measured efficiency, a normalizer), those uncertainties
are *shared* across the estimate and do not simply add in quadrature. Resampling every input
array jointly through the same estimator each iteration propagates all of it, and the
literature on deconvolution/unfolding shows the quadrature shortcut under-covers.
"""
from __future__ import annotations

from typing import Callable, Mapping

import numpy as np


def calibration_aware_bootstrap(
    estimator: Callable[[dict], float],
    data: Mapping[str, np.ndarray],
    *,
    n_boot: int = 2000,
    ci: float = 95.0,
    seed: int = 0,
    min_valid_frac: float = 0.5,
) -> dict | None:
    """Nonparametric bootstrap CI that resamples every array in `data` jointly each iteration.

    Parameters
    ----------
    estimator : callable(dict) -> float
        Takes a dict of the same shape as `data`, returns a scalar estimate (or nan / None to
        signal "undefined for this resample", which is dropped).
    data : mapping name -> 1-D array
        ALL inputs the estimate depends on, *including* calibration/reference arrays. Each is
        resampled with replacement to its own length, independently, every iteration.
    n_boot, ci, seed : bootstrap settings.
    min_valid_frac : if fewer than this fraction of resamples yield a valid value, return None
        (the estimate is too unstable to report a CI — abstain upstream).

    Returns
    -------
    dict with ci_lo, ci_hi, ci_width, point (estimator on the full data), n_valid; or None.

    >>> import numpy as np
    >>> d = {"x": np.full(50, 2.0), "cal": np.full(50, 4.0)}
    >>> out = calibration_aware_bootstrap(lambda z: z["x"].mean()/z["cal"].mean(), d, n_boot=200, seed=1)
    >>> round(out["point"], 3)
    0.5
    """
    data = {k: np.asarray(v) for k, v in data.items()}
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n_boot):
        rs = {k: v[rng.integers(0, len(v), len(v))] for k, v in data.items()}
        x = estimator(rs)
        if x is not None and not np.isnan(x):
            vals.append(float(x))
    vals = np.asarray(vals)
    if len(vals) < max(50, min_valid_frac * n_boot):
        return None
    lo = float(np.percentile(vals, (100 - ci) / 2))
    hi = float(np.percentile(vals, 100 - (100 - ci) / 2))
    point = estimator(dict(data))
    return {
        "ci_lo": lo,
        "ci_hi": hi,
        "ci_width": hi - lo,
        "point": None if point is None or np.isnan(point) else float(point),
        "n_valid": int(len(vals)),
    }
