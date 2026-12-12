"""Calibrated decision with honest abstention — decide on the interval, never the point.

The rule (Constitution L6, calibrated abstention): given a confidence interval and a
pre-agreed band [lo, hi], return a call only when the *whole interval* lands on one side of
the band. If the interval straddles a decision boundary, return ABSTAIN with a reason — do
not report a point estimate as if it decided the question.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    call: str          # one of `labels`, or the abstain label
    reason: str
    ci: tuple          # (ci_lo, ci_hi)
    decisive: bool     # False iff abstained


def decide(
    ci_lo: float,
    ci_hi: float,
    *,
    lo: float,
    hi: float,
    labels: tuple = ("BELOW", "BETWEEN", "ABOVE"),
    abstain: str = "ABSTAIN",
) -> Decision:
    """Return a calibrated decision using the confidence interval and a band (lo, hi).

    - CI entirely <= lo            -> labels[0]  (e.g. "negligible")
    - CI entirely >= hi            -> labels[2]  (e.g. "meaningful")
    - CI entirely within (lo, hi)  -> labels[1]  (e.g. "intermediate")
    - CI straddles lo or hi        -> abstain    (needs more data / more precision)

    >>> decide(0.01, 0.08, lo=0.10, hi=0.30).call
    'BELOW'
    >>> decide(0.35, 0.60, lo=0.10, hi=0.30).call
    'ABOVE'
    >>> decide(0.15, 0.28, lo=0.10, hi=0.30).call
    'BETWEEN'
    >>> decide(0.22, 0.35, lo=0.10, hi=0.30).decisive
    False
    """
    if not lo < hi:
        raise ValueError(f"need lo < hi, got lo={lo}, hi={hi}")
    if ci_lo > ci_hi:
        raise ValueError(f"need ci_lo <= ci_hi, got ({ci_lo}, {ci_hi})")
    if len(labels) != 3:
        raise ValueError("labels must be a 3-tuple (below, between, above)")
    ci = (ci_lo, ci_hi)
    if ci_hi <= lo:
        return Decision(labels[0], f"CI [{ci_lo:.3g},{ci_hi:.3g}] <= {lo}", ci, True)
    if ci_lo >= hi:
        return Decision(labels[2], f"CI [{ci_lo:.3g},{ci_hi:.3g}] >= {hi}", ci, True)
    if ci_lo > lo and ci_hi < hi:
        return Decision(labels[1], f"CI [{ci_lo:.3g},{ci_hi:.3g}] within ({lo},{hi})", ci, True)
    return Decision(abstain, f"CI [{ci_lo:.3g},{ci_hi:.3g}] straddles a boundary of ({lo},{hi})", ci, False)
