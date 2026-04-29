"""Phase 5c — exhaustive hunt for a model that reproduces Song p=0.019 / η²=0.084.

This goes beyond phase 5b: tests subsets, transforms, alternative DVs (After-only,
Before-only, ratio, log-ratio), sex covariate, alternative ANOVA framings, and
several outlier-exclusion sets. Goal is to either find the unreproduced value
or confirm with a much wider search that it cannot be recovered from these data.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import ttest_ind, mannwhitneyu, f_oneway
import statsmodels.api as sm
from statsmodels.formula.api import ols

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_wide, load_cortisol_long
from src.anova import mixed_2between_1within

OUT = Path(__file__).resolve().parents[1] / "results" / "phase5c.json"
TARGET_P = 0.019
TARGET_E2 = 0.084
TOL_P = 0.003   # 0.016–0.022 counts as a hit


def hit(p: float, eta2: float | None = None) -> str:
    flags = []
    if not np.isnan(p) and abs(p - TARGET_P) < TOL_P:
        flags.append("✓p")
    if eta2 is not None and not np.isnan(eta2) and abs(eta2 - TARGET_E2) < 0.01:
        flags.append("✓η²")
    return " ".join(flags) if flags else ""


def run_song_anova_on_dv(df: pd.DataFrame, dv: str, label: str, results: list,
                         covariate: str | None = None) -> None:
    """Fit Song × Infra between-only ANOVA on `dv`. Optionally add covariate (ANCOVA)."""
    if covariate is not None:
        formula = f'Q("{dv}") ~ Q("{covariate}") + C(Song, Sum) * C(Infra_Present, Sum)'
    else:
        formula = f'Q("{dv}") ~ C(Song, Sum) * C(Infra_Present, Sum)'
    model = ols(formula, data=df).fit()
    t = sm.stats.anova_lm(model, typ=3)
    F = t.loc["C(Song, Sum)", "F"]
    p = t.loc["C(Song, Sum)", "PR(>F)"]
    SS_song = t.loc["C(Song, Sum)", "sum_sq"]
    SS_total = t["sum_sq"].drop("Intercept", errors="ignore").sum()
    eta2 = SS_song / SS_total
    SS_resid = t.loc["Residual", "sum_sq"]
    pe2 = SS_song / (SS_song + SS_resid)
    flag = hit(p, eta2) or hit(p, pe2)
    cov_str = f" + {covariate}" if covariate else ""
    results.append({
        "model": f"{label}: Song × Infra{cov_str}",
        "F": float(F), "p": float(p), "eta2": float(eta2), "partial_eta2": float(pe2),
        "n": int(model.nobs), "flag": flag,
    })
    print(f"  {label:<55} F={F:6.3f} p={p:.4f} η²={eta2:.4f} pη²={pe2:.4f} {flag}")


def run_welch(df: pd.DataFrame, dv: str, label: str, results: list) -> None:
    calm = df.loc[df["Song"] == "Calming", dv].dropna()
    unset = df.loc[df["Song"] == "Unsettling", dv].dropna()
    if len(calm) < 2 or len(unset) < 2:
        return
    t, p = ttest_ind(calm, unset, equal_var=False)
    flag = hit(p)
    results.append({
        "model": f"Welch t: {label} by Song",
        "t": float(t), "p": float(p), "n_calm": len(calm), "n_unset": len(unset), "flag": flag,
    })
    print(f"  Welch t {label:<48} t={t:6.3f} p={p:.4f} {flag}")


def run_mw(df: pd.DataFrame, dv: str, label: str, results: list) -> None:
    calm = df.loc[df["Song"] == "Calming", dv].dropna()
    unset = df.loc[df["Song"] == "Unsettling", dv].dropna()
    if len(calm) < 2 or len(unset) < 2:
        return
    u, p = mannwhitneyu(calm, unset, alternative="two-sided")
    flag = hit(p)
    results.append({
        "model": f"Mann-Whitney: {label} by Song",
        "U": float(u), "p": float(p), "n_calm": len(calm), "n_unset": len(unset), "flag": flag,
    })
    print(f"  MW       {label:<48} U={u:6.1f} p={p:.4f} {flag}")


def run_mixed_song_main(df_long: pd.DataFrame, label: str, results: list) -> None:
    rows = mixed_2between_1within(df_long, dv="Cortisol", within="Time",
                                   between1="Song", between2="Infra_Present")
    rdict = {r.name: r for r in rows}
    if "Song" not in rdict:
        return
    SongR = rdict["Song"]
    BetwR = rdict["Between Residuals"]
    pe2 = SongR.SS / (SongR.SS + BetwR.SS)
    flag = hit(SongR.p, pe2)
    results.append({
        "model": f"Mixed RM ANOVA Song main: {label}",
        "F": float(SongR.F), "p": float(SongR.p), "ng2": float(SongR.ng2),
        "partial_eta2": float(pe2), "flag": flag,
    })
    print(f"  MixedRM  {label:<48} Song F={SongR.F:6.3f} p={SongR.p:.4f} pη²={pe2:.4f} {flag}")


def main() -> None:
    df = load_wide().copy()
    df["CortChange"] = df["Cortisol_After"] - df["Cortisol_Before"]
    # Avoid divide-by-zero / log-of-nonpositive
    df["LogBefore"] = np.log(df["Cortisol_Before"].clip(lower=1))
    df["LogAfter"]  = np.log(df["Cortisol_After"].clip(lower=1))
    df["LogChange"] = df["LogAfter"] - df["LogBefore"]
    df["Ratio"]     = df["Cortisol_After"] / df["Cortisol_Before"].replace(0, np.nan)
    df["SqrtChange"] = np.sign(df["CortChange"]) * np.sqrt(np.abs(df["CortChange"]))

    long = load_cortisol_long(df)

    results: list[dict] = []

    # ============================================================
    # 1. Different DVs in the standard 2x2 between-subjects ANOVA
    # ============================================================
    print("\n=== Family 1: Song × Infra between-subjects ANOVA, different DVs ===")
    for dv, label in [
        ("CortChange",       "ΔCortisol (After − Before)"),
        ("Cortisol_After",   "Cortisol_After"),
        ("Cortisol_Before",  "Cortisol_Before"),
        ("LogChange",        "log(After) − log(Before)"),
        ("LogAfter",         "log(Cortisol_After)"),
        ("Ratio",            "After/Before ratio"),
        ("SqrtChange",       "signed-sqrt(ΔCortisol)"),
    ]:
        run_song_anova_on_dv(df, dv, label, results)

    # ============================================================
    # 2. ANCOVA variants
    # ============================================================
    print("\n=== Family 2: ANCOVA with various covariates ===")
    for cov in ["Cortisol_Before", "Age", "Gender_Code"]:
        if cov not in df.columns:
            # Try to construct
            if cov == "Gender_Code" and "Gender" in df.columns:
                df["Gender_Code"] = pd.Categorical(df["Gender"]).codes
            else:
                continue
        run_song_anova_on_dv(df, "CortChange", f"ΔCort, cov={cov}", results, covariate=cov)
        run_song_anova_on_dv(df, "Cortisol_After", f"After, cov={cov}", results, covariate=cov)

    # ============================================================
    # 3. Subsets
    # ============================================================
    print("\n=== Family 3: subsetted analyses ===")
    for mask, label in [
        (df["Infra_Present"] == "On",      "Infra=On only (n=18)"),
        (df["Infra_Present"] == "Off",     "Infra=Off only"),
        (df["Thought_Infra_On"] == "Yes",  "Thought_Infra=Yes"),
        (df["Thought_Infra_On"] == "No",   "Thought_Infra=No"),
        (df["Correct_Infra_Present"] == "Correct",   "Correct_Infra=Correct"),
        (df["Correct_Infra_Present"] == "Incorrect", "Correct_Infra=Incorrect"),
    ]:
        sub = df.loc[mask]
        run_welch(sub, "CortChange", f"ΔCort, {label}", results)
        run_welch(sub, "Cortisol_After", f"After, {label}", results)
        run_welch(sub, "Cortisol_Before", f"Before, {label}", results)

    # ============================================================
    # 4. Outlier-exclusion sets, then re-run mixed RM
    # ============================================================
    print("\n=== Family 4: outlier exclusions, mixed-RM Song main effect ===")
    # Phase-8-style: studentized residuals > 3 OR Cook's D > 4/n on the CortChange model
    from statsmodels.stats.outliers_influence import OLSInfluence
    base = ols("CortChange ~ C(Song, Sum) * C(Infra_Present, Sum)", data=df).fit()
    inf = OLSInfluence(base)
    stud = inf.resid_studentized_external
    cook = inf.cooks_distance[0]
    n = len(df)
    flagged = (np.abs(stud) > 3) | (cook > 4 / n)
    flagged_pids = df.loc[flagged, "Participant"].tolist()
    print(f"  Phase-8 flagged participants: {flagged_pids}")
    cuts = [
        ("no exclusion", df["Participant"].notna()),
        (f"drop phase-8 flagged ({len(flagged_pids)})", ~df["Participant"].isin(flagged_pids)),
        ("drop largest |z| on CortChange", df["Participant"] != df.loc[df["CortChange"].sub(df["CortChange"].mean()).abs().idxmax(), "Participant"]),
        ("drop top-2 |z| on CortChange",
         ~df["Participant"].isin(df["CortChange"].sub(df["CortChange"].mean()).abs().nlargest(2).index.map(lambda i: df.loc[i, "Participant"]).tolist())),
    ]
    for label, mask in cuts:
        sub = df.loc[mask]
        sub_long = load_cortisol_long(sub)
        run_mixed_song_main(sub_long, label, results)
        run_song_anova_on_dv(sub, "CortChange", f"ΔCort, {label}", results)
        run_song_anova_on_dv(sub, "Cortisol_After", f"After, {label}", results)

    # ============================================================
    # 5. Nonparametric alternatives
    # ============================================================
    print("\n=== Family 5: nonparametric Song-by-cort tests ===")
    for dv, label in [("CortChange", "ΔCort"), ("Cortisol_After", "After"),
                      ("LogChange", "log-change"), ("Ratio", "ratio")]:
        run_mw(df, dv, label, results)

    # ============================================================
    # 6. One-way ANOVA on Song alone (collapsing Infra)
    # ============================================================
    print("\n=== Family 6: one-way Song ANOVA (collapsed Infra) ===")
    for dv, label in [("CortChange", "ΔCort"), ("Cortisol_After", "After"),
                      ("Cortisol_Before", "Before")]:
        calm = df.loc[df["Song"] == "Calming", dv].dropna()
        unset = df.loc[df["Song"] == "Unsettling", dv].dropna()
        F, p = f_oneway(calm, unset)
        flag = hit(p)
        results.append({"model": f"One-way Song on {label}",
                        "F": float(F), "p": float(p), "flag": flag})
        print(f"  one-way Song on {label:<20} F={F:6.3f} p={p:.4f} {flag}")

    # ============================================================
    # 7. Mixed RM with each transform of Cortisol
    # ============================================================
    print("\n=== Family 7: mixed RM Song main effect with Cortisol transforms ===")
    for tcol, label in [("Cortisol", "raw"), ("LogCort", "log"), ("SqrtCort", "sqrt")]:
        long2 = long.copy()
        if label == "log":
            long2["LogCort"] = np.log(long2["Cortisol"].clip(lower=1))
        elif label == "sqrt":
            long2["SqrtCort"] = np.sqrt(long2["Cortisol"].clip(lower=0))
        rows_t = mixed_2between_1within(long2, dv=tcol, within="Time",
                                         between1="Song", between2="Infra_Present")
        rdict = {r.name: r for r in rows_t}
        SongR = rdict["Song"]
        BetwR = rdict["Between Residuals"]
        pe2 = SongR.SS / (SongR.SS + BetwR.SS)
        flag = hit(SongR.p, pe2)
        results.append({"model": f"Mixed RM Song main, {label} cortisol",
                        "F": float(SongR.F), "p": float(SongR.p),
                        "ng2": float(SongR.ng2), "partial_eta2": float(pe2),
                        "flag": flag})
        print(f"  mixedRM  {label:<10} Song F={SongR.F:6.3f} p={SongR.p:.4f} pη²={pe2:.4f} {flag}")

    # ============================================================
    # Summary: any hits?
    # ============================================================
    print("\n=== Hits (target p≈0.019 ± 0.003 or η²≈0.084 ± 0.010) ===")
    hits = [r for r in results if r.get("flag")]
    if not hits:
        print("  NO HITS across", len(results), "candidate models.")
    else:
        for h in hits:
            print(f"  {h['model']:<60}  flag={h['flag']}")
            for k, v in h.items():
                if k not in ("model", "flag"):
                    print(f"    {k:<20} = {v}")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({
        "n_models_tested": len(results),
        "n_hits": len(hits),
        "hits": hits,
        "all_results": results,
    }, indent=2, default=str))


if __name__ == "__main__":
    main()
