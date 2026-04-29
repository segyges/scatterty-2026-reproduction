# Reproducing Scatterty et al. 2026 in Python

A from-scratch Python reproduction of every statistical finding reported in:

> Scatterty, K. R., VonStein, D., Prichard, L. B., Franczak, B. C., Hamilton, T. J., & Schmaltz, R. M. (2026). *Infrasound exposure is linked to aversive responding, negative appraisal, and elevated salivary cortisol in humans.* Frontiers in Behavioral Neuroscience 20:1729876. [doi:10.3389/fnbeh.2026.1729876](https://doi.org/10.3389/fnbeh.2026.1729876)

The paper itself is CC-BY; the supplementary CSV (`data sheet 1.csv`) is included here under the same license. Source documents (article XML, supplementary DOCX) live at the repo root and are unmodified.

## What's in this repo

```
.
├── README.md                       (this file)
├── TODO.md                         (the planning artifact, kept for transparency)
├── NOTES.md                        (running journal — judgement calls, surprises, dead ends)
├── FROM-OTHER-CLAUDE.md            (a useful redirection mid-project; see Methodology)
├── data sheet 1.csv                (paper's supplementary data, n=35 × 66 cols)
├── fnbeh-20-1729876.xml            (paper, JATS XML)
├── supplementary file 1.docx       (paper's supplementary materials)
├── extract_supplement.sh           (regenerates extracted/ from the DOCX)
├── extracted/                      (gitignored; populated by the script above)
└── repro/                          (Python project — uv-managed)
    ├── pyproject.toml
    ├── uv.lock
    ├── REPRODUCTION_REPORT.md      (formal comparison of reported vs reproduced)
    ├── src/
    │   ├── data.py                 (CSV loader, PANAS column groupings, long-format reshape)
    │   └── anova.py                (Type III mixed ANOVA helpers used by every phase)
    ├── scripts/
    │   ├── phase0_sanity.py            data sanity / cell counts
    │   ├── phase1_detection.py         detection χ²
    │   ├── phase2_panas_scales.py      PANAS scale-level mixed ANOVAs (S1–S3)
    │   ├── phase3_panas_items.py       item-level 2×2 ANOVAs (Table 1 + sweep)
    │   ├── phase4_wilcoxon.py          cortisol Wilcoxon
    │   ├── phase5_cortisol_mixed.py    2×2×2 mixed ANOVA on cortisol
    │   ├── phase5b_cortisol_revisit.py post-hoc d hunt (resolves d=0.347, d=0.710)
    │   ├── phase6_ancova.py            covariate-adjusted cortisol (Table 2 + S4–S5)
    │   ├── phase7_expectancy.py        expectancy effect (S9)
    │   ├── phase8_assumptions.py       normality / variance-equality / outlier checks
    │   ├── phase9_power.py             sensitivity power analysis
    │   └── phase11_cif.py              CIF approximation via sklearn permutation importance
    └── results/                     (JSON output from each phase)
```

## Setup

```bash
cd repro
uv sync                              # creates .venv from uv.lock
```

That's it. Dependencies are pinned: pandas, numpy, scipy, statsmodels, pingouin, scikit-learn, matplotlib.

To regenerate the extracted supplementary artifacts (table screenshots, R code, etc.), from the repo root:

```bash
./extract_supplement.sh              # requires libreoffice on PATH
```

## Running the reproduction

Each phase is independently runnable. The recommended order is the numbered one. None depend on having run any other.

```bash
cd repro
uv run python scripts/phase0_sanity.py          # 1s, prints sample structure
uv run python scripts/phase1_detection.py       # 1s
uv run python scripts/phase2_panas_scales.py    # 1s, reproduces Supp Tables S1–S3
uv run python scripts/phase3_panas_items.py     # 2s, sweeps all 46 PANAS items
uv run python scripts/phase4_wilcoxon.py        # 1s
uv run python scripts/phase5_cortisol_mixed.py  # 1s, the 2×2×2 mixed ANOVA
uv run python scripts/phase5b_cortisol_revisit.py  # 1s, pins down d=0.347 / d=0.710
uv run python scripts/phase6_ancova.py          # 1s, reproduces Table 2 ANCOVAs + S4–S5
uv run python scripts/phase7_expectancy.py      # 1s, reproduces S9
uv run python scripts/phase8_assumptions.py     # 1s
uv run python scripts/phase9_power.py           # 1s
uv run python scripts/phase11_cif.py            # ~30s, sklearn random forest × 25 trials
```

Each script writes a JSON dump to `repro/results/phase{N}.json` and prints a human-readable summary.

## Headline findings

The full comparison table is at [`repro/REPRODUCTION_REPORT.md`](repro/REPRODUCTION_REPORT.md). Highlights:

### What reproduces exactly

Numbers match the paper to ≥3 decimal places. Some entries are flagged with a † to indicate the numbers reproduce but the paper's prose describes a different test or a different data subset than what produces the value — see the next section for those details.

- **Detection χ²** (Yates correction): p=0.2406.
- **All 108 cells of supplementary Tables S1–S3** (PANAS scale mixed ANOVAs).
- **All four item-level ANOVAs** in main paper Table 1 (Interest_After, Descript_Interesting, Descript_Sad, During_Irritable). Across all 46 PANAS items, exactly 4 reach p<0.05 — the same 4.
- **Cortisol Wilcoxon**: W=192, p=0.022, r_rb=0.390 † (one-tailed, whole sample — paper says "infrasound-on condition")
- **Cortisol mixed ANOVA Time main effect**: p=0.0308, partial η²=0.142.
- **All four covariate-adjusted ANCOVAs** in Table 2; full Tables S4 and S5 to four decimal places.
- **Supp Table S9** † (the expectancy ANOVA, once the labeled variable `Think_Infra_On` is reinterpreted as `Correct_Infra_Present` and the main-effect/interaction rows are de-transposed)
- **Cortisol post-hoc d=0.347** † (exact match (4 dp) under the contrast and SD convention identified in `phase5b_cortisol_revisit.py`; the contrast is Calming/On vs Unsettling/On in cortisol change, not the contrast Table 2's prose describes)

### What does not reproduce

- **Cortisol mixed ANOVA "Song main effect"** (Table 2: p=0.019, η²=0.084). The η² closely matches the Time × Song interaction's partial η² (0.085), but no model among those tested — ANCOVA, Welch, Mann-Whitney, MANOVA, sex covariate, three outlier-removal strategies, log/sqrt transforms — produces p=0.019 for any Song-related effect. Greenhouse–Geisser and Huynh–Feldt corrections are degenerate at a 2-level within factor (sphericity is automatic) and so cannot affect the within-subject p-values. We can't prove a negative; we can only say the value is unrecoverable from the available data, and most likely a publication error in that cell.

### What reproduces but the paper's prose mis-describes

The cortisol section has several writing-vs-numbers mismatches that became clear during the reproduction:

- **The Wilcoxon W=192, p=0.022 is on the whole sample**, not "the infrasound-on condition" as the prose says. The prose attribution is worse than a writing slip — when the test is split by condition, the pre-post cortisol increase the paper attributes to infrasound-on is actually concentrated in the infrasound-**off** subset:

  | Subset | n | p (two-tailed) | r_rb |
  |---|---|---|---|
  | Whole sample | 35 | 0.0438 (one-tailed: **0.0219**) | **0.390** |
  | Infrasound-on only | 18 | 0.523 (n.s.) | 0.181 |
  | Infrasound-off only | 17 | **0.0348** | **0.582** |

  The infrasound-on subset alone shows essentially no pre-post change. The whole-sample effect that the paper reports is being carried by the infrasound-off arm, where the rank-biserial effect size is *larger* than in the whole sample. The paper's substantive claim — "cortisol concentrations were higher post than pre-exposure in the infrasound-on condition" — is contradicted by the by-condition breakdown of the very statistic it cites.

- **Both Table 2 post-hoc d values come from the same contrast** — Calming/On vs Unsettling/On on cortisol change — with two different SD denominators (pooled cell variance gives 0.347 exactly; within-subjects MS gives 0.706, which the paper rounds to 0.710). The prose attributes these to two different contrasts ("between-group cortisol changes in the infrasound condition" and "pre-post cortisol changes in both conditions"), neither of which matches the calculation that produces the numbers.

- **The Supp Table S9 expectancy ANOVA has two compounded errors.** First, the second factor is labeled `Think_Infra_On` (yes/no answer) but the SS values reproduce only when the actual variable is `Correct_Infra_Present` (whether the participant guessed right). Second — granting that variable correction — the row labels for "main effect of factor 2" and "factor 1 × factor 2 interaction" are *transposed*. S9's "Think_Infra_On main effect" cell carries the SS that reproduces as the Infrasound × Correct **interaction** (SS=5070), and S9's "interaction" cell carries the SS that reproduces as the Correct **main effect** (SS=43608). The paper's §3.4 then quotes F=0.019 as "no main effect of self-reports" — but in the reproducing computation that F value comes from the interaction term, not the main effect. The qualitative conclusion (no expectancy effect, both p-values ≫ 0.05) survives, but the reporting at the level of "this F belongs to this test" is incorrect on two compounded counts.

  Worth noting separately: the F=0.019 value appearing in S9's mislabeled row is suspiciously the same numerical string as the unreproducible **p=0.019** in main paper Table 2's Song row. We cannot reproduce a Song-related p of 0.019 from any model; we *can* see F=0.019 sitting in a JASP output cell that the paper otherwise treats inconsistently. This is consistent with a transcription mechanism where a value was carried from the JASP output into the wrong cell of a different table — though we have no positive evidence of that, only the coincidence and a plausible vector.

- **Table 2 ANCOVA rows show df=(1, 31)** — but adding a covariate consumes 1 df, so the actual residual df is 30 (as correctly shown in supp Tables S4 and S5). The F, p, and η² values in Table 2 are computed at df=(1, 30); the (1, 31) is a labeling slip.

- **Main paper Table 1 footnote references Supplementary Tables S10–S13** that do not exist in the supplementary materials.

- **Demographics: the age statistics** specifically (μ=23.471, SEM=1.231, range 18–36) appear to have been computed on the ~17 participants who answered the age question, not the full n=36. The sex breakdown (9 male / 27 female) was on the full pre-exclusion sample, and the n=36 cell counts elsewhere in the paper appear correct — only age came from the smaller subset.

- **The cortisol model's stated assumptions are not met.** Paper §2.7 reports "Assumptions of normality and homoscedasticity were met for group self-report scores and cortisol levels." Re-running the standard checks: cortisol-change residuals fail D'Agostino–Pearson normality (p=0.0095) and Bartlett's variance-equality test (p=0.0022); Levene's is borderline (p=0.087). PANAS items pass normality. Two-way ANOVA at this sample size is reasonably robust to these violations and the headline cortisol findings are not particularly sensitive to them, but the paper's "assumptions were met" claim is not supported for the cortisol model.

### One substantive inferential gap

Independent of any of the above, the reported cortisol post-hocs do not bear on the paper's central infrasound-cortisol claim. Both Bonferroni-corrected post-hocs (d=0.710 and d=0.347) are computed on `Calming/On − Unsettling/On` — both arms of the contrast hold infrasound on. This is a Song effect within the infrasound-on subset; as computed, it does not bear on an infrasound claim, because infrasound is a fixed condition in the comparison.

In the unadjusted mixed ANOVA, the only cortisol effect that clears p<0.05 is the Time main effect (pre-post increase, collapsed across all conditions). The Infrasound main effect is a directional trend in the predicted direction (p=0.087, partial η²=0.092) but does not reach α=0.05; the Time × Infrasound interaction is p=0.251; all higher-order interactions involving Infrasound are p>0.69. Two contextual notes are in order. First, the paper's own sensitivity analysis (§3 opening) acknowledges the study was powered to detect only large effects (Cohen's f≈0.6, η²≈0.28) at 80% power — so the unadjusted Infrasound trend at η²≈0.092 is well below what the design was equipped to find. Second, p=0.087 is a near-miss, not strong evidence of a null; we are claiming the unadjusted model does not reach significance, not that infrasound has no effect on cortisol.

The covariate-adjusted ANCOVAs in Table 2 (Phase 6) do produce significant Infrasound F values, but those are the partial F for Infrasound after conditioning on a self-report covariate — a specific and weaker claim than "infrasound elevates cortisol." The paper itself frames these covariate models as exploratory in §2.7: "Each PANAS score was coded numerically and entered as a scale (quasi-continuous) covariate as an exploratory adjustment to evaluate whether infrasound effects on cortisol change remained after accounting for post-exposure self-reported affect." That framing is consistent with what the unadjusted model shows; the Phase 6 results are robustness checks, not the primary cortisol evidence.

## Methodology

Two ingredients made the reproduction tractable:

1. **A custom Type III mixed-ANOVA decomposition** in `repro/src/anova.py`. pingouin's `mixed_anova` only supports one between-subjects factor; the paper's design needs two (Song × Infrasound). The function `mixed_2between_1within` decomposes the design into a between-subjects OLS on subject means and a within-subjects OLS on subject differences, both with sum-coded contrasts and Type III SS. It matches JASP's RM ANOVA output to four decimal places across every test in the supplement (Tables S1–S3, S4, S5, S9).

2. **A second pass against a parallel reviewer**. After the first sweep, an external Claude session reviewed `NOTES.md` and pushed back specifically on the Phase 5 d-value diagnosis being insufficiently rigorous (see `FROM-OTHER-CLAUDE.md`). The original Hedges-correction hypothesis it suggested didn't pan out, but its core methodological objection — that a 2.3% gap in a d value should not be hand-waved — forced a deeper re-investigation that found the actual reproducing computation. The d=0.347 result is exact to 4 dp because of that re-investigation.

The reproduction is now self-checking: every script verifies its computed values against the reported targets and prints a match/no-match line.

## License

Code in `repro/` is MIT (see `repro/LICENSE`). Data files (`data sheet 1.csv`, `fnbeh-20-1729876.xml`, `supplementary file 1.docx`) are CC-BY 4.0 from Frontiers Media S.A., redistributed under the same license with attribution to the original authors.
