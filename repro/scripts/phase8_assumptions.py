"""Phase 8 — assumption checks.

Paper §2.7: ROUT (Q=1%) outlier detection found no outliers; normality
verified by D'Agostino–Pearson on residuals; Bartlett's variance test.

ROUT is GraphPad-specific. We substitute studentized residuals + Cook's
distance flagging for cortisol_change and the four headline PANAS items.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import numpy as np
from scipy.stats import normaltest, bartlett, levene
from statsmodels.formula.api import ols
from statsmodels.stats.outliers_influence import OLSInfluence

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide

OUT = Path(__file__).resolve().parents[1] / "results" / "phase8.json"


def screen(df, dv: str, label: str) -> dict:
    formula = f'Q("{dv}") ~ C(Song, Sum) * C(Infra_Present, Sum)'
    model = ols(formula, data=df).fit()
    resid = model.resid

    # Normality
    nt_stat, nt_p = normaltest(resid)

    # Variance equality across the 4 cells
    groups = []
    for s in df["Song"].cat.categories:
        for i in df["Infra_Present"].cat.categories:
            mask = (df["Song"] == s) & (df["Infra_Present"] == i)
            groups.append(df.loc[mask, dv].values)
    # Bartlett breaks if any group has zero variance.
    try:
        bart_stat, bart_p = bartlett(*groups)
    except (ValueError, FloatingPointError):
        bart_stat, bart_p = float("nan"), float("nan")
    try:
        lev_stat, lev_p = levene(*groups, center="median")
    except (ValueError, FloatingPointError):
        lev_stat, lev_p = float("nan"), float("nan")

    # Outlier candidates: |studentized residuals| > 3 OR Cook's D > 4/n
    inf = OLSInfluence(model)
    stud = inf.resid_studentized_external
    cook_d = inf.cooks_distance[0]
    n = len(df)
    flags = (np.abs(stud) > 3) | (cook_d > 4 / n)
    n_flagged = int(flags.sum())

    return {
        "label": label,
        "n": n,
        "normal_p_dagostino": float(nt_p),
        "bartlett_p": float(bart_p),
        "levene_p": float(lev_p),
        "max_abs_studentized_resid": float(np.abs(stud).max()),
        "max_cooks_d": float(cook_d.max()),
        "n_flagged_potential_outliers": n_flagged,
    }


def main() -> None:
    df = load_wide().copy()
    df["CortChange"] = df["Cortisol_After"] - df["Cortisol_Before"]

    items = [
        ("CortChange", "Cortisol change"),
        ("PANAS_Interest_After", "Interest_After"),
        ("PANAS_Descript_Interesting", "Descript_Interesting"),
        ("PANAS_Descript_Sad", "Descript_Sad"),
        ("PANAS_During_Irritable", "During_Irritable"),
    ]
    out = []
    for dv, lab in items:
        r = screen(df, dv, lab)
        out.append(r)
        print(f"{lab:<22}  n={r['n']:2}  normal_p={r['normal_p_dagostino']:.4f}"
              f"  bartlett={r['bartlett_p']:.4f}  levene={r['levene_p']:.4f}"
              f"  max|stud|={r['max_abs_studentized_resid']:.2f}"
              f"  max_cookD={r['max_cooks_d']:.3f}  n_flagged={r['n_flagged_potential_outliers']}")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
