"""Phase 5 — 2x2x2 mixed ANOVA on cortisol (time within, Song x Infra between).

Targets (from XML body Table 2 unadjusted-effects subtable):
  Stimulus exposure (Before vs After) main:   p=0.031, η²=0.142
  Song (Calming vs Unsettling) main:          p=0.019, η²=0.084

Targets (Table 2 post-hoc subtable, Bonferroni):
  Infrasound by Calming vs Unsettling:        p_bonf=0.045, d=0.710
  Infrasound by Before vs After exposure:     p_bonf<0.001, d=0.347
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd
import pingouin as pg

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide, load_cortisol_long
from src.anova import mixed_2between_1within, rows_to_df

OUT = Path(__file__).resolve().parents[1] / "results" / "phase5.json"


def main() -> None:
    df = load_wide()
    long = load_cortisol_long(df)

    # Mixed ANOVA: Time within, Song × Infra_Present between
    rows = mixed_2between_1within(
        long, dv="Cortisol", within="Time",
        between1="Song", between2="Infra_Present",
    )
    tbl = rows_to_df(rows)
    print("=== Cortisol mixed ANOVA (2 between x 1 within, Type III SS) ===")
    print(tbl.to_string(index=False, float_format=lambda x: f"{x:.4f}" if isinstance(x, float) else str(x)))

    # Add partial-η² (matches paper's η² for cortisol mixed model better than ng2)
    SS_within_resid = next(r.SS for r in rows if r.name == "Within Residuals")
    SS_between_resid = next(r.SS for r in rows if r.name == "Between Residuals")
    print("\n=== Partial η² (paper appears to use this for cortisol mixed model) ===")
    for r in rows:
        if r.F is None:
            continue
        is_within = r.name in ("Time",) or "Time" in r.name and "×" in r.name
        denom = SS_within_resid if is_within else SS_between_resid
        pe2 = r.SS / (r.SS + denom)
        print(f"  {r.name:<32}  partial η² = {pe2:.4f}  (F={r.F:.3f}, p={r.p:.4f})")

    # Pairwise post-hocs.
    # The paper post-hoc table mentions:
    #   - "Infrasound by calming vs unsettling: Infrasound/calming vs Infrasound/unsettling"
    #   - "Infrasound by before vs after: Infrasound/before vs Infrasound/after"
    # Interpretation: simple effects of Song within Infrasound-on (collapsed across time?),
    #                 and simple effects of Time within Infrasound-on (collapsed across song?).
    # We compute multiple framings and figure out which matches the d values.

    print("\n=== Pairwise tests within Infrasound-on subset ===")
    on = long[long["Infra_Present"] == "On"].copy()
    off = long[long["Infra_Present"] == "Off"].copy()

    # Simple effect of Time within Infra=On (paired across pre/post)
    print("\nTime: within Infra=On, paired pre vs post (collapsed song):")
    print(pg.pairwise_tests(data=on, dv="Cortisol", within="Time",
                            subject="Participant", padjust="bonf",
                            effsize="cohen").to_string(index=False))
    print("\nTime: within Infra=Off, paired pre vs post (collapsed song):")
    print(pg.pairwise_tests(data=off, dv="Cortisol", within="Time",
                            subject="Participant", padjust="bonf",
                            effsize="cohen").to_string(index=False))

    # Simple effect of Song within Infra=On (between, collapsed across time)
    on_avg = on.groupby(["Participant", "Song"], as_index=False, observed=True)["Cortisol"].mean()
    off_avg = off.groupby(["Participant", "Song"], as_index=False, observed=True)["Cortisol"].mean()
    print("\nSong: within Infra=On, between calming vs unsettling (subject means across time):")
    print(pg.pairwise_tests(data=on_avg, dv="Cortisol", between="Song",
                            padjust="bonf", effsize="cohen").to_string(index=False))
    print("\nSong: within Infra=Off, between calming vs unsettling (subject means across time):")
    print(pg.pairwise_tests(data=off_avg, dv="Cortisol", between="Song",
                            padjust="bonf", effsize="cohen").to_string(index=False))

    # Also: full pairwise tests on the full mixed design
    print("\n=== pingouin pairwise_tests on mixed design (uncorrected & bonferroni) ===")
    print(pg.pairwise_tests(data=long, dv="Cortisol", within="Time",
                            between="Song", subject="Participant",
                            padjust="bonf", effsize="cohen").to_string(index=False))

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(tbl.to_dict(orient="records"), indent=2, default=str))


if __name__ == "__main__":
    main()
