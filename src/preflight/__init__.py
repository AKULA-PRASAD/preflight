"""preflight — lock your analysis before you look, and abstain when you can't answer honestly.

A tiny, dependency-light toolkit for the honest core of quantitative science:

- `fingerprint` / `assert_locked`  — pre-register an analysis by hashing its code, so it
  can't be silently re-tuned after the data arrive.
- `decide`                         — make a calibrated call on a confidence interval, and
  abstain (with a reason) when the interval straddles a decision boundary.
- `calibration_aware_bootstrap`    — a CI that resamples the whole pipeline, calibration
  included (quadrature under-covers).
- `run_gates`                      — pre-registered QC gates that abstain-with-reasons.

Extracted from a real identifiability-first study (the IPF alveolar-niche work); see the
`examples/` directory for the worked case.
"""
from .bootstrap import calibration_aware_bootstrap
from .decide import Decision, decide
from .gates import GateResult, run_gates
from .lock import AnalysisDriftError, assert_locked, fingerprint

__version__ = "0.1.0"
__all__ = [
    "fingerprint",
    "assert_locked",
    "AnalysisDriftError",
    "decide",
    "Decision",
    "calibration_aware_bootstrap",
    "run_gates",
    "GateResult",
    "__version__",
]
