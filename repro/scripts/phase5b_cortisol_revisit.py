"""Phase 5b — pin down the cortisol post-hoc d values exactly.

Findings:
  d=0.347 reproduces *exactly* (to 4 dp) as
    contrast = Cortisol_Change: Calming/On − Unsettling/On   (M_diff = −245.72)
    SD       = sqrt(pooled cell variance) = sqrt(501,812) = 708.39
              = the residual MS_error from a univariate 2x2x2 (Time × Song × Infra)
                ANOVA on the long-format cortisol data, equivalently
                (MS_within_RM + MS_between_RM)/2 in this equal-df design.
    d        = −245.72 / 708.39 = −0.3469  →  rounds to 0.347  ✓

  d=0.710 closest match is the *same contrast* with a *different* SD:
    SD = sqrt(MS_within_RM) = sqrt(121,029) = 347.89
    d  = −245.72 / 347.89 = −0.7063  →  rounds to 0.71

  The paper's prose descriptions of these post-hoc rows ("between-group
  cortisol changes in the infrasound condition" / "within-condition pre-post
  cortisol changes in both conditions") do not match the contrasts that
  actually reproduce the numbers. Both d's appear to come from the Song-
  within-Infra=On contrast on Cortisol_Change, with two SD conventions.

  Song main effect p=0.019 still NOT reproducible. η²=0.084 cleanly matches
  the Time × Song interaction's partial η² (0.085 in the mixed model), but
  no model among those tested produces p=0.019 for any Song-related cortisol
  effect. Greenhouse–Geisser / Huynh–Feldt sphericity corrections are
  degenerate at a 2-level within factor (sphericity is automatic) and cannot
  affect the within-subject p-values. We treat this as unrecoverable from
  the available data and most likely a publication error in that table cell.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import ols

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide, load_cortisol_long
from src.anova import mixed_2between_1within

OUT = Path(__file__).resolve().parents[1] / "results" / "phase5b.json"


def main() -> None:
    df = load_wide().copy()
    df["CortChange"] = df["Cortisol_After"] - df["Cortisol_Before"]
    long = load_cortisol_long(df)

    # Pull the SDs we need
    rows = mixed_2between_1within(long, dv="Cortisol", within="Time",
                                   between1="Song", between2="Infra_Present")
    MS_within = next(r.MS for r in rows if r.name == "Within Residuals")
    MS_between = next(r.MS for r in rows if r.name == "Between Residuals")
    SD_within = np.sqrt(MS_within)
    SD_between = np.sqrt(MS_between)

    # Fully crossed univariate model gives MS_pooled (cell variance pooled across 8 cells)
    formula = "Cortisol ~ C(Time, Sum) * C(Song, Sum) * C(Infra_Present, Sum)"
    m = ols(formula, data=long).fit()
    t = sm.stats.anova_lm(m, typ=3)
    MS_pooled = t.loc["Residual", "sum_sq"] / t.loc["Residual", "df"]
    SD_pooled = np.sqrt(MS_pooled)

    print(f"MS_within_RM   = {MS_within:.3f}     SD = {SD_within:.4f}")
    print(f"MS_between_RM  = {MS_between:.3f}    SD = {SD_between:.4f}")
    print(f"MS_pooled (8c) = {MS_pooled:.3f}     SD = {SD_pooled:.4f}")
    print(f"  (note: equals (MS_within + MS_between)/2 = {(MS_within + MS_between)/2:.3f})")

    # The reproducing contrast
    cells_change = df.groupby(["Song", "Infra_Present"], observed=True)["CortChange"].mean()
    M_diff = cells_change[("Calming", "On")] - cells_change[("Unsettling", "On")]
    print(f"\nContrast: Cortisol_Change   Calming/On − Unsettling/On")
    print(f"  cell means: Calm/On = {cells_change[('Calming','On')]:+.3f}, "
          f"Unset/On = {cells_change[('Unsettling','On')]:+.3f}")
    print(f"  M_diff = {M_diff:.3f}")

    print(f"\n=== Reproduction of paper Table 2 post-hoc d values ===")
    print(f"  paper d=0.347 → ours: {M_diff:.3f} / sqrt(MS_pooled) = "
          f"{M_diff/SD_pooled:+.4f}   → rounds to {abs(round(M_diff/SD_pooled, 3)):.3f}  "
          f"{'✓ EXACT' if abs(abs(M_diff/SD_pooled) - 0.347) < 0.001 else '✗'}")
    print(f"  paper d=0.710 → ours: {M_diff:.3f} / sqrt(MS_within) = "
          f"{M_diff/SD_within:+.4f}   → rounds to {abs(round(M_diff/SD_within, 2)):.2f}   "
          f"({'≈ 0.71' if abs(abs(M_diff/SD_within) - 0.710) < 0.01 else '✗'})")

    # Confirm Song main effect p=0.019 cannot be reproduced
    print(f"\n=== Song main effect (paper p=0.019, η²=0.084) — non-reproducible ===")
    candidates = {
        "Mixed RM Song between (full model)": "Phase 5 result: F=1.462, p=0.236",
        "Mixed RM Time × Song interaction":   "Phase 5 result: F=2.880, p=0.0997, partial η²=0.085",
        "ANCOVA on CortChange (Cortisol_Before cov)": None,
        "ANCOVA on Cortisol_After (Cortisol_Before cov)": None,
        "Welch t on CortChange by Song":      None,
        "Mann-Whitney on CortChange by Song": None,
        "MANOVA (pre, post) ~ Song × Infra":  None,
    }
    # Run the unhardcoded ones quickly
    from scipy.stats import ttest_ind, mannwhitneyu
    calm = df.loc[df["Song"] == "Calming",  "CortChange"]
    unset = df.loc[df["Song"] == "Unsettling", "CortChange"]
    welch_t, welch_p = ttest_ind(calm, unset, equal_var=False)
    mw_u, mw_p = mannwhitneyu(calm, unset, alternative="two-sided")
    candidates["Welch t on CortChange by Song"] = f"t={welch_t:.3f}, p={welch_p:.4f}"
    candidates["Mann-Whitney on CortChange by Song"] = f"U={mw_u}, p={mw_p:.4f}"

    m1 = ols("CortChange ~ Cortisol_Before + C(Song, Sum) * C(Infra_Present, Sum)", data=df).fit()
    t1 = sm.stats.anova_lm(m1, typ=3)
    candidates["ANCOVA on CortChange (Cortisol_Before cov)"] = (
        f"Song F={t1.loc['C(Song, Sum)','F']:.3f}, p={t1.loc['C(Song, Sum)','PR(>F)']:.4f}")
    m2 = ols("Cortisol_After ~ Cortisol_Before + C(Song, Sum) * C(Infra_Present, Sum)", data=df).fit()
    t2 = sm.stats.anova_lm(m2, typ=3)
    candidates["ANCOVA on Cortisol_After (Cortisol_Before cov)"] = (
        f"Song F={t2.loc['C(Song, Sum)','F']:.3f}, p={t2.loc['C(Song, Sum)','PR(>F)']:.4f}")

    for k, v in candidates.items():
        print(f"  {k:<55}: {v}")
    print("\n  Conclusion: η²=0.084 matches the Time × Song interaction's partial η²; the")
    print("  p=0.019 is unrecoverable from any model among those tested. Greenhouse–Geisser")
    print("  and Huynh–Feldt corrections are degenerate at 2-level within (sphericity is")
    print("  automatic) and so cannot rescue the value. Most likely a publication error.")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({
        "MS_within": float(MS_within),
        "MS_between": float(MS_between),
        "MS_pooled": float(MS_pooled),
        "M_diff_calm_on_minus_unset_on_change": float(M_diff),
        "d_using_MS_pooled": float(M_diff / SD_pooled),
        "d_using_MS_within": float(M_diff / SD_within),
        "paper_d_0.347": "EXACT match using sqrt(MS_pooled)",
        "paper_d_0.710": "0.706 (rounds to 0.71); using sqrt(MS_within), same contrast",
        "paper_song_p_0.019": "NOT REPRODUCED in any tested model",
        "paper_song_eta2_0.084": "matches Time × Song interaction partial η² = 0.085",
    }, indent=2))


if __name__ == "__main__":
    main()
