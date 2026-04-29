# Reproduction plan: Scatterty et al. 2026 (Front. Behav. Neurosci.)

Goal: reproduce every reported statistical finding from `data sheet 1.csv` in Python, and produce a comparison table of "reported vs reproduced" for every test. Source documents:

- `fnbeh-20-1729876.xml` — published article (JATS XML)
- `data sheet 1.csv` — raw participant data, n=35 (one already excluded for bad saliva)
- `supplementary file 1.docx` — extracted via libreoffice; supplementary stat tables S1–S9 are PNG screenshots from JASP (readable), R code for CIF is plain text

## Phase 0 — environment and data sanity

- [ ] `uv init` a project under `sandbox/repro/` (keep raw data and TODO at `sandbox/` root)
- [ ] `uv add pandas numpy scipy statsmodels pingouin scikit-learn matplotlib`
- [ ] Load CSV, confirm shape (35 rows × 65 cols), confirm no nulls in cortisol or condition columns
- [ ] Confirm cell counts: should be 9/9/9/8 across the four condition cells (one cell dropped one participant for bad saliva). Document which cell.
- [ ] Print demographics: age mean=23.471, SEM=1.231, range 18–36; 9 male, 27 female (full sample n=36 — this is reported pre-exclusion)
- [ ] Build a tidy long-format dataframe for cortisol (subject × time × cortisol) for the pre/post mixed model

## Phase 1 — detection χ² (paper §3.1, Fig 2a)

- [ ] χ² of independence on `Thought_Infra_On × Infra_Present`
- [ ] **Target:** p = 0.2406
- [ ] Tool: `scipy.stats.chi2_contingency`

## Phase 2 — PANAS scale-level ANOVAs (Supp Tables S1–S3)

These are 2×2 between-subjects ANOVAs on the six summed PANAS scales:

- [ ] `PANAS_After_Listen_Pos`, `PANAS_After_Listen_Neg`
- [ ] `PANAS_Felt_During_Pos`, `PANAS_Felt_During_Neg`
- [ ] `PANAS_Descript_Pos`, `PANAS_Descript_Neg`
- [ ] Use Type III SS to match JASP (set `typ=3` in `statsmodels.anova_lm` or use `pingouin.anova`)
- [ ] **Targets:** match each cell of Tables S1–S3 (read from PNG images) — F, df, SS, MS, p, η²
- [ ] These are reported as broadly non-significant; values from Table S1 image already verified: e.g., Felt After × Song F=19.009, p<0.001, η²=0.215

## Phase 3 — PANAS item-level ANOVAs (paper Table 1; Supp Tables S10–S13)

Item-level 2×2 between-subjects ANOVAs (`Song × Infra_Present`). Headline targets:

- [ ] `PANAS_Interest_After` → F(1,31)=4.410, p=0.044, η²=0.121, ↓ with infrasound
- [ ] `PANAS_Descript_Interesting` → F(1,31)=4.290, p=0.047, η²=0.118, ↓
- [ ] `PANAS_Descript_Sad` → F(1,31)=11.078, p=0.002, η²=0.253, ↑
- [ ] `PANAS_During_Irritable` → F(1,31)=4.176, p=0.049, η²=0.096, ↑

Also run all other items in the three PANAS blocks for completeness — paper states all others non-sig:

- [ ] All 19 remaining `PANAS_*_After` items
- [ ] All 13 remaining `PANAS_Descript_*` items
- [ ] All 11 remaining `PANAS_During_*` items
- [ ] Cross-check against Tables S10–S13 PNGs

## Phase 4 — cortisol Wilcoxon (paper §3.3)

- [ ] Wilcoxon signed-rank, pre vs post, **infrasound-on participants only** (n≈18)
- [ ] **Target:** W(35)=192, p=0.022, r_rb=0.390
- [ ] Note: the "(35)" in the paper looks suspicious for a within-condition test on ~18 paired observations; investigate whether they pooled or report stat differently. Compute both interpretations.
- [ ] Tool: `scipy.stats.wilcoxon` (effect size r_rb = W / (n(n+1)/2) - 1 ; rank-biserial)

## Phase 5 — cortisol mixed ANOVA (paper §3.3, Fig 2g)

2×2×2 with `time` within-subject and `Song × Infra_Present` between-subject.

- [ ] **Target main effects (unadjusted):**
  - Time (before vs after): p=0.031, η²=0.142
  - Song (calming vs unsettling): p=0.019, η²=0.084
- [ ] **Target Bonferroni post-hocs:**
  - Infrasound × song contrast: p_bonf=0.045, d=0.710
  - Infrasound × time contrast: p_bonf<0.001, d=0.347
- [ ] Tool: `pingouin.mixed_anova` + `pingouin.pairwise_tests(padjust='bonf')`
- [ ] Cross-check Tukey results from `pingouin.pairwise_tukey` for sanity

## Phase 6 — covariate-adjusted cortisol models (paper Table 2; Supp Tables S4–S8)

ANCOVA on cortisol-change with each PANAS item entered as a covariate, one model per item.

- [ ] **Headline targets (Table 2):**
  - Irritability after exposure as covariate → F(1,31)=4.557, p=0.041, η²=0.106
  - Afraid after as covariate → F(1,31)=4.229, p=0.049, η²=0.093
  - Bad during as covariate → F(1,31)=6.612, p=0.015, η²=0.125
  - Irritated during as covariate → F(1,31)=5.609, p=0.025, η²=0.125
- [ ] Also: feeling upset (large main effect on cortisol change, F(1,30)=10.413, p=0.003, η²=0.215 per Supp Table S4)
- [ ] Also: feeling guilty × stimulus interaction (F(1,31)=4.772, p=0.037, η²=0.014 per Supp Table S5)
- [ ] Loop over all PANAS items → produce full S6/S7/S8 equivalents
- [ ] Tool: `pingouin.ancova` (Type III by default)
- [ ] Verify: the response is `Cortisol_Change` (the precomputed column) — but consider also fitting on the long-format pre/post data with covariate to confirm equivalence

## Phase 7 — expectancy effect (paper §3.4, Supp Table S9, Fig S5)

Repeated-measures 2×2 ANOVA: participants' reported belief × actual presence, with cortisol change as response.

- [ ] **Targets:** main effect of self-report F(1,31)=0.019, p=0.891, η²<0.001; interaction F(1,31)=0.166, p=0.687, η²=0.005
- [ ] Tool: `pingouin.rm_anova` or `mixed_anova` depending on exact design — clarify by reading Table S9

## Phase 8 — assumption checks (paper §2.7)

- [ ] D'Agostino–Pearson normality on residuals of each ANOVA → `scipy.stats.normaltest`
- [ ] Bartlett's variance equality across groups → `scipy.stats.bartlett`
- [ ] ROUT outlier detection (Q=1%): no Python equivalent — instead, compute studentized residuals + Cook's distance, confirm no extreme observations in cortisol or PANAS residuals
- [ ] Q–Q and residual-vs-fitted plots for the cortisol mixed model

## Phase 9 — sensitivity analysis (paper §3 opening paragraph)

- [ ] Confirm with G*Power-equivalent calculation that N=36, α=0.05, 80% power detects f≈0.6 between-subjects and f≈0.23–0.35 within–between interaction
- [ ] Tool: `statsmodels.stats.power.FTestAnovaPower` or `pingouin.power_anova`

## Phase 10 — reporting

- [ ] Build a `reproduction_report.md` (or notebook) with one section per phase
- [ ] Each phase ends with a table: `[Test | Reported (paper/supp) | Reproduced (us) | Match? | Notes]`
- [ ] Flag any cell where reproduced p, F, or η² differs by >1% relative — investigate before declaring done
- [ ] Save final tidy dataframes and per-phase results dicts to `results/` for later inspection

## Phase 11 — CIF (deferred per user, paper §3.5, Fig 3, Supp Fig 6)

Approximate the conditional inference forest with sklearn:

- [ ] Build `ss.data` equivalent: predictors are PANAS items + cortisol_after + condition variables; response is `Infra_Present`. Drop redundant scale totals to roughly match their 48-column working frame.
- [ ] `RandomForestClassifier` with comparable params, then `permutation_importance` (sklearn) or `shap.TreeExplainer` for ranking
- [ ] 25 trial averaging loop, threshold μ > 0.002
- [ ] **Reported top variables (paper §3.5):** Music_Sad (μ=0.019), Cortisol_after (μ=0.012), During_Irritable (μ=0.008), Descript_Interesting (μ=0.006), During_Upset (μ=0.006), Interest_After (μ=0.004), Alert (μ=0.003)
- [ ] Document explicitly that Python permutation importance is *unconditional* — exact numerical match not expected; verify rough ranking convergence for the qualitative conclusion
- [ ] Same procedure for the second CIF (response = cortisol change; reported infrasound importance μ=0.06)

## Notes / open questions

- **Excluded participant:** CSV already has 35 rows. Identify which condition cell is short to interpret slight df changes in some models.
- **`ss.data[,-48]`** in the R code implies their working frame had 48 columns. Our CSV has 65 — they presumably dropped scale totals and optical-density columns. Reconstruct by elimination when running CIF.
- **JASP defaults:** Type III SS, partial η². pingouin matches by default; statsmodels needs explicit `typ=3` and effect coding.
- **df in the paper sometimes shows (1, 31), sometimes (1, 30).** With 35 participants and a 2×2 design, residual df should be 31 unadjusted; the (1, 30) shows up only in the upset-covariate model (Table S4) — likely one participant missing that PANAS item. Spot-check for missing values in each PANAS column before the ANCOVAs.
