"""Phase 1 — chi-squared independence test on infrasound detection.

Paper §3.1 / Figure 2a target: p = 0.2406 (Pearson chi-squared, no continuity correction.)
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import pandas as pd
from scipy.stats import chi2_contingency

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide

OUT = Path(__file__).resolve().parents[1] / "results" / "phase1.json"


def main() -> None:
    df = load_wide()
    table = pd.crosstab(df["Thought_Infra_On"], df["Infra_Present"])

    # Try both Yates-corrected and uncorrected — paper doesn't specify.
    chi2_uncorr, p_uncorr, dof_u, _ = chi2_contingency(table, correction=False)
    chi2_corr, p_corr, dof_c, _ = chi2_contingency(table, correction=True)

    res = {
        "table": table.to_dict(),
        "chi2_uncorrected": float(chi2_uncorr),
        "p_uncorrected": float(p_uncorr),
        "df_uncorrected": int(dof_u),
        "chi2_yates": float(chi2_corr),
        "p_yates": float(p_corr),
        "df_yates": int(dof_c),
        "target_p": 0.2406,
    }

    print("contingency table:")
    print(table)
    print()
    print(f"uncorrected: chi2={chi2_uncorr:.4f}  p={p_uncorr:.4f}  df={dof_u}")
    print(f"Yates       : chi2={chi2_corr:.4f}  p={p_corr:.4f}  df={dof_c}")
    print(f"target p    : 0.2406")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
