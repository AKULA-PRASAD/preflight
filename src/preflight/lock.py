"""Pre-registration by fingerprint: freeze an analysis before you see the data.

The idea (Constitution L5, leakage control): decide your estimator, config and decision
rule *first*, hash their source, and assert that hash in a test. If anyone edits the
load-bearing code after data exist, the hash changes and the test fails — so a result can
never be quietly produced by a method that was tuned after seeing the answer.
"""
from __future__ import annotations

import hashlib
import inspect


class AnalysisDriftError(AssertionError):
    """Raised when a locked analysis's fingerprint no longer matches the pre-registered one."""


def fingerprint(*objects, version: str = "", algo: str = "sha256", length: int = 16) -> str:
    """Stable short hash of the *source* of the given objects (functions, classes) and the
    *repr* of anything without source (e.g. frozen-dataclass config instances), plus an
    optional version string.

    Pass every load-bearing piece: the estimator function(s), the config object(s), the
    decision-rule function. Bump `version` to deliberately, visibly cut a new locked version.

    >>> def estimator(x): return sum(x) / len(x)
    >>> fp = fingerprint(estimator, version="1.0.0")
    >>> len(fp)
    16
    """
    if not objects and not version:
        raise ValueError("fingerprint() needs at least one object or a version string")
    parts = []
    for o in objects:
        try:
            parts.append(inspect.getsource(o))
        except (TypeError, OSError):
            parts.append(repr(o))
    blob = "\n".join(parts) + "\x00" + version
    h = hashlib.new(algo)
    h.update(blob.encode("utf-8"))
    return h.hexdigest()[:length]


def assert_locked(actual: str, expected: str, name: str = "analysis") -> None:
    """Assert a freshly computed fingerprint matches the pre-registered one.

    Put this in your test suite. A failure means the locked code changed — which is only
    allowed as a deliberate, documented new version, never as a silent post-hoc re-tune.

    >>> assert_locked("abc123", "abc123")  # ok, returns None
    """
    if actual != expected:
        raise AnalysisDriftError(
            f"{name} fingerprint drifted: expected {expected!r}, got {actual!r}. "
            "The pre-registered analysis code changed. If this change is intentional, cut a "
            "new version (bump `version=` and update the expected fingerprint on purpose); "
            "do not edit a locked analysis quietly after data exist."
        )
