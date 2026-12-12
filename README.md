# preflight

[![PyPI version](https://img.shields.io/pypi/v/preflight-sci.svg)](https://pypi.org/project/preflight-sci/)
[![Python versions](https://img.shields.io/pypi/pyversions/preflight-sci.svg)](https://pypi.org/project/preflight-sci/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-20%20passing-brightgreen.svg)](tests)

**Lock your analysis before you look, and abstain when you can't answer honestly.**

> Install: `pip install preflight-sci` · import as `import preflight`
> (the `preflight` name was taken on PyPI; the import name is unchanged).

A tiny, dependency-light Python toolkit (numpy only) for the honest core of quantitative
science. It doesn't run your experiment or pick your model — it makes the *rigor* explicit
and hard to fudge:

- **`fingerprint` / `assert_locked`** — pre-register an analysis by hashing its code, so it
  can't be silently re-tuned after the data arrive. Put the assertion in your test suite.
- **`decide`** — make a calibrated call on a confidence interval against a pre-agreed band,
  and **abstain with a reason** when the interval straddles a decision boundary (never report
  a point estimate as if it decided the question).
- **`calibration_aware_bootstrap`** — a confidence interval that resamples the *whole*
  pipeline, calibration included (adding errors in quadrature under-covers).
- **`run_gates`** — pre-registered QC gates that abstain-with-reasons (e.g. a positive
  control that must fire).

## Why this exists

Most tools help you *get a result*. This one helps you not fool yourself getting it. It's the
reusable core of an identifiability-first research method: decide the analysis up front, lock
it, propagate all the uncertainty, and say "I don't know" out loud when the data don't
support a call. That discipline is what keeps a result trustworthy — and it's domain-agnostic.

## Used in a real study

`preflight` is the reusable core extracted from an identifiability-first study of
extracellular-vesicle-borne Wnt signalling in the idiopathic pulmonary fibrosis (IPF) alveolar
niche. The study's analysis code and locked result artefacts — the concrete estimators built on
top of `preflight` — are openly available at
**[AKULA-PRASAD/ipf-ev-wnt-analysis](https://github.com/AKULA-PRASAD/ipf-ev-wnt-analysis)**. The
accompanying manuscript is in preparation (preprint link to be added).

## Install

```bash
pip install -e .          # from this directory
# or just add ./src to your PYTHONPATH; the only runtime dependency is numpy
```

## Quickstart

```python
import numpy as np
from preflight import fingerprint, assert_locked, calibration_aware_bootstrap, decide, run_gates

# 1. Pre-register: hash your estimator + config BEFORE you see the data.
def estimate(d):            # your estimator: dict of arrays -> scalar
    return d["signal"].mean() / d["calibration"].mean()

LOCKED = fingerprint(estimate, version="1.0.0")   # record this; assert it in a test

# 2. Gate on QC (abstain with a reason if a precondition fails).
gates = run_gates((snr >= 3, "SNR below 3"), (control_fired, "positive control did not fire"))

# 3. Calibration-aware CI: resample signal AND calibration jointly.
boot = calibration_aware_bootstrap(estimate, {"signal": sig, "calibration": cal}, seed=0)

# 4. Decide on the interval, abstaining at the boundaries.
d = decide(boot["ci_lo"], boot["ci_hi"], lo=0.10, hi=0.30,
           labels=("NEGLIGIBLE", "INTERMEDIATE", "MEANINGFUL"))
print(d.call, d.reason)     # e.g. "ABSTAIN  CI [0.22,0.35] straddles a boundary of (0.1,0.3)"
```

## Worked example

`examples/ipf_ev_fraction_demo.py` applies all four pieces to a (toy) version of the real
question this package was extracted from — *what fraction of a signal's activity is carried
by extracellular vesicles?* — showing a decisive call, an honest null, a boundary abstention,
and a QC abstention:

```bash
python examples/ipf_ev_fraction_demo.py
```

The full, non-toy pipelines it was distilled from (recovery/purity unmixing, measured
depletion-efficiency correction, and cross-checking a physical estimate against a causal one)
live in the parent research project and are themselves fingerprint-locked.

## Tests

```bash
pip install -e ".[test]" && pytest -q
```

## Status & license

v0.1.0 — early, intentionally small. Licensed under the **MIT License** (see `LICENSE`).

## Provenance

Extracted from an independent, identifiability-first study of cell signalling in idiopathic
pulmonary fibrosis. The method's bias is toward saying less, more honestly.
