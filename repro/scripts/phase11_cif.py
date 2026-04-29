"""Phase 11 — approximate the conditional inference forest using sklearn.

The R code uses `party::cforest` with `varimp(..., conditional = TRUE)` which
implements Strobl et al.'s conditional permutation variable importance. Python
has no direct equivalent. We use sklearn's `permutation_importance` as the
closest commonly-available substitute. **It is methodologically different**
(unconditional permutation) and so exact numerical reproduction is not
expected — but the qualitative ranking should converge if the signal is real.

The R `ss.data` had 48 columns (47 predictors + Infrasound response). Most
likely composition: 46 PANAS items + Cortisol_After = 47 predictors. We try
that and report top variables.

Reported top predictors of infrasound presence (paper §3.5):
  Music_Sad:               μ=0.019, SD=0.002
  Cortisol_after:          μ=0.012, SD=0.003
  During_Irritable:        μ=0.008, SD=0.002
  Descript_Interesting:    μ=0.006, SD=0.002
  During_Upset:            μ=0.006, SD=0.002
  Interest_After:          μ=0.004, SD=0.002
  Alert:                   μ=0.003, SD=0.002

Threshold: μ > 0.002 retained.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide, PANAS_AFTER_ITEMS, PANAS_DESCRIPT_ITEMS, PANAS_DURING_ITEMS

OUT = Path(__file__).resolve().parents[1] / "results" / "phase11.json"


def main() -> None:
    df = load_wide().copy()
    predictors = PANAS_AFTER_ITEMS + PANAS_DESCRIPT_ITEMS + PANAS_DURING_ITEMS + ["Cortisol_After"]
    print(f"n predictors: {len(predictors)}  (R's ss.data had 47 predictors + 1 response = 48)")

    X = df[predictors].copy()
    y = (df["Infra_Present"] == "On").astype(int).values

    rng = np.random.default_rng(61)
    importances_per_trial = []
    n_trials = 25
    n_estimators = 500
    mtry = int(np.floor(np.sqrt(len(predictors))))  # sqrt(p) like the R code's final loop

    # Mirror R's `cforest` OOB-style importance: each forest uses bootstrap samples,
    # and we permutation-importance evaluate on the OOB rows. sklearn's
    # `permutation_importance` on training data returns ~0 for forests that
    # perfectly memorise. We therefore evaluate on a held-out subset per trial
    # (90/10 split as in R code's training/test loop).
    from sklearn.model_selection import train_test_split

    for t in range(n_trials):
        X_tr, X_te, y_tr, y_te = train_test_split(
            X, y, test_size=0.10, random_state=int(rng.integers(0, 2**31 - 1)),
            stratify=y,
        )
        rf = RandomForestClassifier(
            n_estimators=n_estimators,
            max_features=mtry,
            random_state=int(rng.integers(0, 2**31 - 1)),
            n_jobs=-1,
            oob_score=True,
        )
        rf.fit(X_tr, y_tr)
        result = permutation_importance(rf, X_te, y_te, n_repeats=10,
                                        random_state=int(rng.integers(0, 2**31 - 1)),
                                        n_jobs=-1)
        importances_per_trial.append(result.importances_mean)

    imp_mat = np.column_stack(importances_per_trial)
    means = imp_mat.mean(axis=1)
    sds = imp_mat.std(axis=1, ddof=1)
    order = np.argsort(means)[::-1]

    print(f"\nTop 15 predictors of Infra_Present (sklearn unconditional permutation importance, {n_trials} trials):")
    for i in order[:15]:
        flag = " *" if means[i] > 0.002 else ""
        print(f"  {predictors[i]:<32}  μ={means[i]:+.4f}  SD={sds[i]:.4f}{flag}")

    print(f"\nThreshold μ>0.002: {(means > 0.002).sum()} predictors qualify.")

    expected_top = ["PANAS_Descript_Sad", "Cortisol_After", "PANAS_During_Irritable",
                    "PANAS_Descript_Interesting", "PANAS_During_Upset",
                    "PANAS_Interest_After", "PANAS_Alert_After"]
    print("\nPaper's expected top-7 (in order, with reported μ):")
    paper_mus = [0.019, 0.012, 0.008, 0.006, 0.006, 0.004, 0.003]
    for var, paper_mu in zip(expected_top, paper_mus):
        if var in predictors:
            i = predictors.index(var)
            rank = list(order).index(i) + 1
            print(f"  {var:<32}  paper μ={paper_mu:.3f}   ours μ={means[i]:+.4f}  rank={rank}/{len(predictors)}")
        else:
            print(f"  {var:<32}  not in our predictor set!")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({
        "predictors": predictors,
        "importance_means": means.tolist(),
        "importance_sds": sds.tolist(),
        "ordered_top_15": [(predictors[i], float(means[i]), float(sds[i])) for i in order[:15]],
    }, indent=2))


if __name__ == "__main__":
    main()
