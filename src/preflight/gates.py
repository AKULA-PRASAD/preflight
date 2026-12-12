"""QC gates — abstain with reasons, don't guess.

A gate is a pre-registered precondition for trusting a result (minimum signal-to-noise, a
positive control that must fire, a calibration that must be measurable). If any gate fails,
the honest output is an abstention that *names the reason*, not a number.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class GateResult:
    passed: bool
    failures: tuple = field(default_factory=tuple)

    def __bool__(self) -> bool:
        return self.passed


def run_gates(*checks: tuple) -> GateResult:
    """Evaluate (ok: bool, reason: str) pairs; pass only if all are ok.

    >>> run_gates((True, "snr ok"), (True, "control fired")).passed
    True
    >>> r = run_gates((True, "snr ok"), (False, "positive control did not fire"))
    >>> r.passed, r.failures
    (False, ('positive control did not fire',))
    """
    fails = []
    for i, chk in enumerate(checks):
        if not (isinstance(chk, tuple) and len(chk) == 2):
            raise ValueError(f"check #{i} must be a (bool, reason) tuple, got {chk!r}")
        ok, reason = chk
        if not ok:
            fails.append(str(reason))
    return GateResult(passed=(len(fails) == 0), failures=tuple(fails))
