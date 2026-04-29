"""Phase 6 — covariate-adjusted cortisol mixed ANOVAs.

Each PANAS item is entered as a covariate into the 2x2x2 mixed ANOVA model
(Time within, Song x Infra between). The covariate enters both the within-
and between-subject parts, matching JASP's "RM ANCOVA" output structure.

Targets we can verify against supp Tables S4 and S5 (full PNG outputs):

S4 (Feel_Upset covariate, PANAS_Upset_After):
  Within Stimulus Exposure:           SS=144320.575     F=1.155   p=0.291    η²=0.004
  Within × Infrasound:                SS=165632.488     F=1.325   p=0.259    η²=0.005
  Within × Song:                      SS=329915.914     F=2.640   p=0.115    η²=0.010
  Within × Feel_Upset:                SS=2622.464       F=0.021   p=0.886    η²=7.992e-5
  Within × Infrasound × Song:         SS=7598.050       F=0.061   p=0.807    η²=2.315e-4
  Within Residuals:                   SS=3.749e6        df=30     MS=124976.348
  Between Infrasound:                 SS=940463.190     F=1.389   p=0.248    η²=0.029
  Between Song:                       SS=39955.483      F=0.059   p=0.810    η²=0.001
  Between Feel_Upset:                 SS=7.050e6        F=10.413  p=0.003    η²=0.215
  Between Infrasound × Song:          SS=74418.437      F=0.110   p=0.743    η²=0.002
  Between Residuals:                  SS=2.031e7        df=30     MS=677025.610

S5 (Feel_Guilty covariate, PANAS_Guilty_After):
  Within Stimulus Exposure:           SS=878960.232     F=8.146   p=0.008    η²=0.024
  Within × Feel_Guilty:               SS=514919.143     F=4.772   p=0.037    η²=0.014
  Between Feel_Guilty:                SS=33990.330      F=0.037   p=0.848    η²=9.193e-4

Headline targets from main paper Table 2 (these are the "infrasound main"
F values from each ANCOVA model — i.e., the Between Infrasound row when
that PANAS item is entered as covariate):
  Irritability_after as covariate → F(1,31)=4.557, p=0.041, η²=0.106
  Afraid_after as covariate       → F(1,31)=4.229, p=0.049, η²=0.093
  Bad_during as covariate         → F(1,31)=6.612, p=0.015, η²=0.125
  Irritated_during as covariate   → F(1,31)=5.609, p=0.025, η²=0.125

NB: Table 2 reports df=(1,31), but the supp tables S4/S5 actually have df=30
in residuals (since adding a covariate reduces df by 1). The (1,31) in Table 2
might be a typo, or those infrasound F values come from a different (possibly
non-ANCOVA) model. We compute and report both.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import (
    load_wide, load_cortisol_long,
    PANAS_AFTER_ITEMS, PANAS_DESCRIPT_ITEMS, PANAS_DURING_ITEMS,
)
from src.anova import mixed_2between_1within_with_covariate, rows_to_df

OUT = Path(__file__).resolve().parents[1] / "results" / "phase6.json"


def run_one(long: pd.DataFrame, covariate: str) -> list[dict]:
    rows = mixed_2between_1within_with_covariate(
        long, dv="Cortisol", within="Time",
        between1="Song", between2="Infra_Present",
        covariate=covariate,
    )
    return [r.as_dict() for r in rows]


def main() -> None:
    df = load_wide()

    out: dict = {"S4_upset": None, "S5_guilty": None, "Table2_headlines": []}

    # Verify S4 by running with PANAS_Upset_After as covariate
    long = load_cortisol_long(df).merge(df[["Participant", "PANAS_Upset_After"]], on="Participant")
    s4 = run_one(long, "PANAS_Upset_After")
    print("=== S4: ANCOVA with PANAS_Upset_After ===")
    print(pd.DataFrame(s4).to_string(index=False, float_format=lambda x: f"{x:.4f}" if isinstance(x, float) else str(x)))
    out["S4_upset"] = s4

    # S5 with PANAS_Guilty_After
    long_g = load_cortisol_long(df).merge(df[["Participant", "PANAS_Guilty_After"]], on="Participant")
    s5 = run_one(long_g, "PANAS_Guilty_After")
    print("\n=== S5: ANCOVA with PANAS_Guilty_After ===")
    print(pd.DataFrame(s5).to_string(index=False, float_format=lambda x: f"{x:.4f}" if isinstance(x, float) else str(x)))
    out["S5_guilty"] = s5

    # Table 2 headlines: extract "Between Infrasound" row from each ANCOVA
    print("\n=== Table 2 headlines ===")
    print(f"  {'covariate':<32}  {'F':>8}  {'p':>7}  {'ng2':>7}  {'F_paper':>9}  {'p_paper':>9}  {'eta_paper':>10}")
    targets = {
        "PANAS_Irritable_After": (4.557, 0.041, 0.106),
        "PANAS_Afraid_After":    (4.229, 0.049, 0.093),
        "PANAS_During_Bad":      (6.612, 0.015, 0.125),
        "PANAS_During_Irritable":(5.609, 0.025, 0.125),
    }
    for cov, (F_t, p_t, e_t) in targets.items():
        long_c = load_cortisol_long(df).merge(df[["Participant", cov]], on="Participant")
        rows = run_one(long_c, cov)
        infra_row = next(r for r in rows if r["effect"] == "Infra_Present")
        # Also find what label JASP would use for "infrasound main effect with covariate"
        out["Table2_headlines"].append({"covariate": cov, **infra_row, "target_F": F_t, "target_p": p_t, "target_ng2": e_t})
        print(f"  {cov:<32}  {infra_row['F']:8.3f}  {infra_row['p']:7.4f}  {infra_row['ng2']:7.4f}  {F_t:9.3f}  {p_t:9.3f}  {e_t:10.3f}")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
