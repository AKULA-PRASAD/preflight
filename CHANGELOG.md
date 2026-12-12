# Changelog

All notable changes to `preflight-sci` are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html): `0.x` releases may
change the API; `1.0.0` marks a stable public API.

## [Unreleased]

_Nothing yet._

## [0.1.0] - 2026-12-12

Initial release — the reusable rigor core extracted from an identifiability-first research
method.

### Added
- **`fingerprint` / `assert_locked`** (`preflight.lock`) — pre-register an analysis by hashing
  its code and assert it hasn't drifted before a result is trusted. Raises `AnalysisDriftError`
  on mismatch.
- **`decide`** (`preflight.decide`) — turn a confidence interval and a pre-agreed decision band
  into `MEANINGFUL` / `NEGLIGIBLE` / `ABSTAIN`, abstaining *with a reason* when the interval
  straddles a boundary (never reports a point estimate as if it settled the question).
- **`calibration_aware_bootstrap`** (`preflight.bootstrap`) — a confidence interval that
  resamples the whole pipeline, calibration included (adding errors in quadrature under-covers).
- **`run_gates`** (`preflight.gates`) — pre-registered QC gates that abstain-with-reasons
  (e.g. a positive control that must fire); fails closed rather than guessing.
- Worked example in `examples/ipf_ev_fraction_demo.py` (the IPF alveolar-niche case the tool
  was extracted from).
- Full test suite (20 tests) and a PyPI publishing checklist (`PUBLISHING.md`).

### Notes
- Distribution name is `preflight-sci` (the `preflight` name was already taken on PyPI);
  the import name is `preflight`.
- Dependencies: `numpy` only. Python 3.9+. MIT licensed.

[Unreleased]: https://github.com/AKULA-PRASAD/preflight/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/AKULA-PRASAD/preflight/releases/tag/v0.1.0
