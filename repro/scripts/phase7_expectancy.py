"""Phase 7 — expectancy effect ANOVA (Supp Table S9).

Targets (from S9 PNG image, 2x2 between-subjects ANOVA on Cortisol_Change):
  Infrasound:                 SS=299015.000  F=1.136  p=0.295  η²=0.035
  Think_Infra_On:             SS=5069.991   F=0.019  p=0.891  η²=5.915e-4
  Infrasound × Think_Infra_On: SS=43609.350 F=0.166  p=0.687  η²=0.005
  Residuals:                   SS=8.160e6   df=31    MS=263214.902
"""
from __future__ import annotations
import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide
from src.anova import two_by_two_between

OUT = Path(__file__).resolve().parents[1] / "results" / "phase7.json"


def main() -> None:
    import pandas as pd
    df = load_wide().copy()
    df["CortChange"] = df["Cortisol_After"] - df["Cortisol_Before"]

    # IMPORTANT: Supp Table S9 labels the second factor "Think_Infra_On" but the
    # numbers only reproduce when the actual variable used is Correct_Infra_Present
    # (i.e., whether the participant guessed correctly, not whether they said yes).
    # This is documented in NOTES.md as a labeling issue in the paper.
    df["Correct"] = pd.Categorical(df["Correct_Infra_Present"], categories=["Incorrect", "Correct"])

    print("=== S9 (Correct_Infra_Present) — reproduces the paper exactly ===")
    rows_correct = two_by_two_between(df, dv="CortChange",
                                      between1="Infra_Present", between2="Correct")
    for r in rows_correct:
        if r.F is None:
            print(f"  {r.name:<35}  SS={r.SS:.3f}  df={r.df}  MS={r.MS:.3f}")
        else:
            print(f"  {r.name:<35}  SS={r.SS:.3f}  F={r.F:.3f}  p={r.p:.4f}  η²={r.ng2:.5f}")

    print("\n=== With Thought_Infra_On as labeled in Table S9 — does NOT match ===")
    rows_thought = two_by_two_between(df, dv="CortChange",
                                      between1="Infra_Present", between2="Thought_Infra_On")
    for r in rows_thought:
        if r.F is None:
            print(f"  {r.name:<35}  SS={r.SS:.3f}  df={r.df}  MS={r.MS:.3f}")
        else:
            print(f"  {r.name:<35}  SS={r.SS:.3f}  F={r.F:.3f}  p={r.p:.4f}  η²={r.ng2:.5f}")

    print("\nTargets (from S9 PNG):")
    print("  Infrasound                        F=1.136  p=0.295   η²=0.035")
    print("  Think_Infra_On                    F=0.019  p=0.891   η²=5.915e-4")
    print("  Infrasound × Think_Infra_On       F=0.166  p=0.687   η²=0.005")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({
        "with_correct_infra_present": [r.as_dict() for r in rows_correct],
        "with_thought_infra_on": [r.as_dict() for r in rows_thought],
    }, indent=2, default=str))


if __name__ == "__main__":
    main()
