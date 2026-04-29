"""Phase 0 — sanity-check the loaded CSV against everything the paper reports
about its sample. Prints findings and writes them to results/phase0.txt.
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide, load_cortisol_long, PANAS_SCALES, PANAS_AFTER_ITEMS, PANAS_DESCRIPT_ITEMS, PANAS_DURING_ITEMS

OUT = Path(__file__).resolve().parents[1] / "results" / "phase0.txt"


def main() -> None:
    lines: list[str] = []

    df = load_wide()
    lines.append(f"shape: {df.shape}")
    lines.append(f"columns ({len(df.columns)}): {list(df.columns)}")
    lines.append("")

    # Demographics — paper reports n=36 pre-exclusion; CSV has 35 (one excluded).
    lines.append(f"n participants: {len(df)}")
    lines.append(f"sex counts:\n{df['Sex'].value_counts(dropna=False)}")
    age = pd.to_numeric(df["Age"], errors="coerce")
    lines.append(f"age: mean={age.mean():.3f}  sem={age.sem():.3f}  min={age.min()}  max={age.max()}  n_with_age={age.notna().sum()}")
    lines.append("")

    # Cell counts — should be ~9/9/9/9 (one cell short by one)
    cells = pd.crosstab(df["Song"], df["Infra_Present"])
    lines.append("cell counts (Song x Infra_Present):")
    lines.append(str(cells))
    lines.append("")

    # Detection accuracy — preview for Phase 1
    det = pd.crosstab(df["Thought_Infra_On"], df["Infra_Present"])
    lines.append("Thought_Infra_On x Infra_Present:")
    lines.append(str(det))
    lines.append("")

    # Cortisol completeness
    lines.append(f"cortisol_before nulls: {df['Cortisol_Before'].isna().sum()}")
    lines.append(f"cortisol_after nulls: {df['Cortisol_After'].isna().sum()}")
    lines.append(f"cortisol_change nulls: {df['Cortisol_Change'].isna().sum()}")
    lines.append("")

    # Verify Cortisol_Change == After - Before (sanity)
    diff = (df["Cortisol_After"] - df["Cortisol_Before"]) - df["Cortisol_Change"]
    lines.append(f"max |After-Before-Change|: {diff.abs().max():.6f}")
    lines.append("")

    # PANAS column presence
    expected_cols = PANAS_SCALES + PANAS_AFTER_ITEMS + PANAS_DESCRIPT_ITEMS + PANAS_DURING_ITEMS
    missing = [c for c in expected_cols if c not in df.columns]
    lines.append(f"PANAS columns missing from CSV: {missing}")
    lines.append("")

    # Per-PANAS-column null counts (matters for Phase 6 covariate ANCOVAs)
    null_counts = df[expected_cols].isna().sum()
    null_counts = null_counts[null_counts > 0]
    lines.append(f"PANAS columns with nulls (df adjustment expected for these covariates):")
    lines.append(str(null_counts) if len(null_counts) else "  (none)")
    lines.append("")

    # Long-format cortisol shape
    long = load_cortisol_long(df)
    lines.append(f"long-format cortisol shape: {long.shape}")
    lines.append(str(long.head()))

    text = "\n".join(lines)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
