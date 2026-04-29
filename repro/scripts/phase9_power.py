"""Phase 9 — sensitivity power analysis.

Paper opening §3 paragraph: "Sensitivity analyses indicated that with N=36, the
study had 80% power to detect large between-subject effects (Cohen's f≈0.6;
η²≈0.28) and moderate to large within–between interaction effects in the
pre–post model (f≈0.23–0.35; η²≈0.05–0.11)."

We use statsmodels FTestAnovaPower to compute the smallest detectable f at
80% power for the relevant designs.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
from statsmodels.stats.power import FTestAnovaPower
from scipy.stats import ncf

OUT = Path(__file__).resolve().parents[1] / "results" / "phase9.json"


def detectable_f(n: int, k_groups: int, df_num: int, alpha: float = 0.05,
                 power: float = 0.80) -> float:
    """Find Cohen's f giving the requested power for a given design."""
    df_den = n - k_groups
    # Solve numerically: power = P(F > F_crit | ncp = n*f^2)
    from scipy.stats import f as f_dist
    f_crit = f_dist.ppf(1 - alpha, df_num, df_den)
    # Bisection on f
    lo, hi = 0.001, 5.0
    for _ in range(80):
        mid = (lo + hi) / 2
        ncp = n * mid ** 2
        p = 1 - ncf.cdf(f_crit, df_num, df_den, ncp)
        if p < power:
            lo = mid
        else:
            hi = mid
    return mid


def main() -> None:
    out = {}
    # Between-subjects 2x2 (4 cells), n=36 → df_den=32, df_num=1 for main effects
    f_main = detectable_f(n=36, k_groups=4, df_num=1)
    eta2_main = f_main**2 / (1 + f_main**2)
    out["between_subjects_main"] = {"n": 36, "f": f_main, "eta2": eta2_main}
    print(f"Between-subjects 2x2 main effect (n=36, df_num=1, df_den=32): f={f_main:.3f}, η²={eta2_main:.3f}")

    # Cortisol mixed model — within-between interaction
    # df_num=1, df_den=31 (within-subject error in mixed RM)
    # Effective n for within-between is full N=36 with within-subject correlation
    # But we just compute via the same formula assuming n_total=36
    f_inter = detectable_f(n=36, k_groups=4, df_num=1)
    out["mixed_within_between_interaction"] = {"n": 36, "f": f_inter, "eta2": f_inter**2/(1+f_inter**2)}
    print(f"Within-between interaction (df_num=1, df_den=32): f={f_inter:.3f}, η²={f_inter**2/(1+f_inter**2):.3f}")

    # statsmodels FTestAnovaPower for cross-check
    fa = FTestAnovaPower()
    f_at_80 = fa.solve_power(effect_size=None, k_groups=4, nobs=36, alpha=0.05, power=0.80)
    out["statsmodels_4_groups_n36"] = {"f": float(f_at_80) if f_at_80 else None}
    print(f"statsmodels k_groups=4 n=36: f={f_at_80}")

    # Paper's claims
    print("\nPaper claims:")
    print("  Between-subjects: f≈0.6, η²≈0.28")
    print("  Within-between interaction: f≈0.23–0.35, η²≈0.05–0.11")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
