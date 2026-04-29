"""Phase 4 — Wilcoxon signed-rank on cortisol pre vs post.

Paper §3.3: "cortisol concentrations were higher post than pre-exposure in the
infrasound-on condition (Figure 2f; W(35)=192, p=0.022, r_rb=0.390)"

The "(35)" is suspicious: only ~18 participants were in infrasound-on, which
would give max W = 18*19/2 = 171. So the test must actually have been on the
whole sample (35 pairs). We compute both interpretations and report.

scipy returns W = min(sum_pos_ranks, sum_neg_ranks); R wilcox.test's V is
sum_pos_ranks. We compute both.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon, rankdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide

OUT = Path(__file__).resolve().parents[1] / "results" / "phase4.json"


def signed_rank_stats(x: np.ndarray, y: np.ndarray) -> dict:
    diff = y - x  # post minus pre
    nz = diff[diff != 0]
    abs_ranks = rankdata(np.abs(nz))
    pos_sum = float(abs_ranks[nz > 0].sum())
    neg_sum = float(abs_ranks[nz < 0].sum())
    n = len(nz)
    max_W = n * (n + 1) / 2
    # rank-biserial r = (pos - neg) / total
    r_rb = (pos_sum - neg_sum) / max_W if max_W else float("nan")
    # scipy with default settings (two-sided, method='auto')
    sci = wilcoxon(x, y, alternative="two-sided", zero_method="wilcox")
    return {
        "n_nonzero_pairs": n,
        "max_W": max_W,
        "sum_pos_ranks": pos_sum,
        "sum_neg_ranks": neg_sum,
        "scipy_W (min)": float(sci.statistic),
        "scipy_p_two": float(sci.pvalue),
        "r_rb_(pos-neg)/max": r_rb,
    }


def main() -> None:
    df = load_wide()
    out = {"target": {"W": 192, "p": 0.022, "r_rb": 0.390}}

    # Whole sample
    print("=== Whole sample (n=35) ===")
    res_all = signed_rank_stats(df["Cortisol_Before"].values,
                                df["Cortisol_After"].values)
    print(json.dumps(res_all, indent=2))
    out["whole_sample"] = res_all

    # Infrasound-on subset
    on = df[df["Infra_Present"] == "On"]
    print(f"\n=== Infrasound-on only (n={len(on)}) ===")
    res_on = signed_rank_stats(on["Cortisol_Before"].values,
                               on["Cortisol_After"].values)
    print(json.dumps(res_on, indent=2))
    out["infrasound_on_only"] = res_on

    # Infrasound-off subset for completeness
    off = df[df["Infra_Present"] == "Off"]
    print(f"\n=== Infrasound-off only (n={len(off)}) ===")
    res_off = signed_rank_stats(off["Cortisol_Before"].values,
                                off["Cortisol_After"].values)
    print(json.dumps(res_off, indent=2))
    out["infrasound_off_only"] = res_off

    print("\nTargets: W=192, p=0.022, r_rb=0.390")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
