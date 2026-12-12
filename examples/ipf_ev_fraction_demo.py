"""Worked example — the rigor layer on a (toy) IPF EV-fraction question.

This is a self-contained, tiny stand-in for the real study this package was extracted from:
"what fraction of a signal's activity is carried by extracellular vesicles vs soluble?"
(estimand f_EV). It shows all four preflight pieces working together:

  1. fingerprint + assert_locked  — pre-register the estimator + config before data
  2. run_gates                    — abstain if a positive control didn't fire
  3. calibration_aware_bootstrap  — CI that includes calibration uncertainty
  4. decide                       — calibrated call on the CI, abstaining at boundaries

The REAL, full pipelines (recovery/purity unmixing, depletion-efficiency correction,
concordance between a physical and a causal estimator) live in the parent project:
  ../../src/hdt_phase1/ev_fraction_pipeline.py      (fingerprint 6e2e784bd04377e1)
  ../../src/hdt_phase1/ev_perturbation_pipeline.py  (fingerprint 308e17c87b93f327)
This demo is deliberately simplified so the rigor layer is the thing on display.

Run:  python examples/ipf_ev_fraction_demo.py
"""
import os
import sys
from dataclasses import dataclass

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from preflight import (  # noqa: E402
    assert_locked,
    calibration_aware_bootstrap,
    decide,
    fingerprint,
    run_gates,
)


# --- 1. pre-register: the estimator + config, frozen before any data -------------------
@dataclass(frozen=True)
class Config:
    band_lo: float = 0.10   # <= this -> EV contribution negligible
    band_hi: float = 0.30   # >= this -> EV contribution meaningful
    min_control_drop: float = 0.50
    version: str = "demo-1.0.0"


def f_ev_estimator(d):
    """Toy f_EV = EV-fraction activity / total, corrected by measured recovery.

    d has: ev, sup (fraction reads), recovery (calibration reads for EV recovery)."""
    rec = d["recovery"].mean()
    if rec <= 0:
        return np.nan
    ev = d["ev"].mean() / rec        # recovery-correct the EV fraction
    sup = d["sup"].mean()
    tot = ev + sup
    return ev / tot if tot > 0 else np.nan


CFG = Config()
LOCKED_FINGERPRINT = fingerprint(f_ev_estimator, CFG, version=CFG.version)


# --- synthetic worlds (stand-ins for real conditioned-medium data) --------------------
def make_world(f_true, recovery_true, control_drop, n, cv, seed):
    rng = np.random.default_rng(seed)
    r = lambda lvl: lvl * np.exp(rng.normal(0, cv, n))  # noqa: E731
    total = 20.0
    ev_true, sup_true = f_true * total, (1 - f_true) * total
    return {
        "ev": r(ev_true * recovery_true),     # measured EV read (recovery-attenuated)
        "sup": r(sup_true),
        "recovery": r(recovery_true),         # calibration: measured EV recovery
        "_control_drop": control_drop,        # positive control (e.g. ligand neutralization)
    }


def analyze(world, cfg=CFG):
    # 0. the analysis must be the pre-registered one
    assert_locked(fingerprint(f_ev_estimator, cfg, version=cfg.version),
                  LOCKED_FINGERPRINT, name="f_EV analysis")
    # 2. QC gate: positive control must fire, else abstain-with-reason
    gates = run_gates(
        (world["_control_drop"] >= cfg.min_control_drop,
         f"positive control drop {world['_control_drop']:.2f} < {cfg.min_control_drop}"),
        (world["recovery"].mean() > 0, "EV recovery not measurable"),
    )
    if not gates.passed:
        return {"decision": "ABSTAIN_QC", "reasons": gates.failures}
    # 3. calibration-aware CI (resamples ev, sup AND recovery jointly)
    boot = calibration_aware_bootstrap(
        f_ev_estimator,
        {k: world[k] for k in ("ev", "sup", "recovery")},
        n_boot=2000, seed=20261212,
    )
    if boot is None:
        return {"decision": "ABSTAIN_UNSTABLE"}
    # 4. calibrated decision on the CI
    d = decide(boot["ci_lo"], boot["ci_hi"], lo=cfg.band_lo, hi=cfg.band_hi,
               labels=("NEGLIGIBLE", "INTERMEDIATE", "MEANINGFUL"))
    return {"decision": d.call, "point": boot["point"],
            "ci": (round(boot["ci_lo"], 3), round(boot["ci_hi"], 3)), "reason": d.reason}


def main():
    print(f"locked analysis fingerprint: {LOCKED_FINGERPRINT}\n")
    scenarios = {
        "strong EV signal (f=0.55)":       make_world(0.55, 0.7, 0.9, 8, 0.12, 1),
        "soluble-only world (f=0.02)":     make_world(0.02, 0.7, 0.9, 12, 0.10, 2),
        "borderline (f=0.25) -> abstain":  make_world(0.25, 0.7, 0.9, 6, 0.18, 3),
        "control failed -> abstain QC":    make_world(0.55, 0.7, 0.1, 8, 0.12, 4),
    }
    for name, world in scenarios.items():
        out = analyze(world)
        print(f"{name:34s} -> {out['decision']:13s} "
              + (f"f_EV~{out['point']:.2f} CI{out['ci']}" if "point" in out else str(out.get('reasons', ''))))


if __name__ == "__main__":
    main()
