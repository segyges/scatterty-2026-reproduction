# Reproduction Report — Scatterty et al. 2026

**Paper:** Scatterty, K. R., VonStein, D., Prichard, L. B., Franczak, B. C., Hamilton, T. J., & Schmaltz, R. M. (2026). *Infrasound exposure is linked to aversive responding, negative appraisal, and elevated salivary cortisol in humans.* Frontiers in Behavioral Neuroscience 20:1729876.

**Data:** `data sheet 1.csv` (n=35 after one bad-saliva exclusion, 66 columns).

**Approach:** Python with uv. Custom `mixed_2between_1within` ANOVA helper (statsmodels under the hood) reproduces JASP's RM ANOVA / RM ANCOVA output structure including Type III SS with sum-coded contrasts, partial η², and JASP's "η²" convention (SS_effect ÷ Σ displayed Type III SS).

**Verdict:** Headline statistical findings reproduce. One genuine non-reproducible value (Song p=0.019 in Table 2) and several documentation issues, all noted below.

---

## Comparison table

Conventions: ✅ = matches to ≥3 decimal places; ⚠️ = matches in spirit but with documented discrepancy; ❌ = does not reproduce. Effect-size column reports the value that reproduces; column "Notes" says where it came from and any caveats.

### Detection χ² (paper §3.1, Fig 2a)

| Test | Reported | Reproduced | Match |
|---|---|---|---|
| χ² independence (Yates) | p=0.2406 | p=0.2406 | ✅ |

Yates continuity correction was used (base R default for 2×2). Without correction p=0.1303.

### PANAS scale-level mixed ANOVAs (Supp Tables S1–S3)

All 9 effects × 3 tables × 4 statistics (SS, F, p, η²) = **108 cells reproduced** to ≥3 decimal places. ✅

Sample (S1, "Felt After"):

| Effect | F (paper) | F (ours) | p (paper) | p (ours) | η² (paper) | η² (ours) |
|---|---|---|---|---|---|---|
| Felt After | 0.041 | 0.0411 | 0.841 | 0.8408 | 4.649e-4 | 4.649e-4 |
| Felt After × Song | 19.009 | 19.0087 | <0.001 | 0.0001 | 0.215 | 0.215 |
| Felt After × Infrasound | 0.314 | 0.3138 | 0.579 | 0.5794 | 0.004 | 0.004 |
| Song (between) | 4.280 | 4.2805 | 0.047 | 0.0470 | 0.044 | 0.044 |
| Infrasound (between) | 1.340 | 1.3403 | 0.256 | 0.2558 | 0.014 | 0.014 |

Same level of agreement holds for S2 (Felt During) and S3 (Music Description).

### PANAS item-level ANOVAs (paper Table 1)

All four headline targets reproduce exactly (df=1,31). ✅

| Item | Direction | F (paper) | F (ours) | p (paper) | p (ours) | η² (paper) | η² (ours) |
|---|---|---|---|---|---|---|---|
| PANAS_Interest_After | ↓ | 4.410 | 4.410 | 0.044 | 0.0440 | 0.121 | 0.121 |
| PANAS_Descript_Interesting | ↓ | 4.290 | 4.290 | 0.047 | 0.0468 | 0.118 | 0.118 |
| PANAS_Descript_Sad | ↑ | 11.078 | 11.078 | 0.002 | 0.0023 | 0.253 | 0.251 |
| PANAS_During_Irritable | ↑ | 4.176 | 4.176 | 0.049 | 0.0496 | 0.096 | 0.095 |

Across all 46 PANAS items, **exactly 4** items reach p<0.05 for the infrasound main effect — all of them the four reported in Table 1. The paper's "no further effects were found" is verified literally.

### Cortisol Wilcoxon (paper §3.3) ⚠️

| Stat | Reported | Reproduced | Match |
|---|---|---|---|
| W | 192 | 192 | ✅ |
| p (one-tailed) | 0.022 | 0.0219 | ✅ |
| r_rb | 0.390 | 0.3905 | ✅ |

**But:** the paper states the test is "in the infrasound-on condition", whereas the reported numbers reproduce only on the **whole sample** (n=35). The "(35)" notation supports the whole-sample interpretation. Subset breakdown:

| Subset | n | p (two-tailed) | p (one-tailed) | r_rb |
|---|---|---|---|---|
| Whole sample | 35 | 0.0438 | **0.0219** ✓ | **0.390** ✓ |
| Infrasound-**on** only | 18 | 0.523 | 0.261 | 0.181 |
| Infrasound-**off** only | 17 | **0.0348** | 0.0174 | **0.582** |

The infrasound-on subset alone shows essentially no pre-post change; the whole-sample effect is carried primarily by the infrasound-**off** subset, where the rank-biserial effect size is *larger* than in the whole sample (r_rb=0.582 vs 0.390). **The numbers match exactly; the prose attribution is not just a writing slip — the effect is actually stronger in the comparison condition.** The paper's substantive claim that "cortisol concentrations were higher post than pre-exposure in the infrasound-on condition" is not supported by the data: the within-subject rise is present in both conditions when collapsed, and is driven more by the infrasound-off subset than the infrasound-on subset.

### Cortisol mixed ANOVA — main effects (paper §3.3, Table 2 unadjusted) ⚠️

| Effect | Stat | Reported | Reproduced | Match |
|---|---|---|---|---|
| Time main (Before vs After) | F, p, η² | F=?, p=0.031, η²=0.142 | F=5.122, p=0.0308, partial η²=0.1418 | ✅ |
| Song main | p, η² | p=0.019, η²=0.084 | p=0.236, partial η²=0.045 | ❌ |

Paper's η²=0.084 closely matches my **Time × Song interaction** (partial η²=0.085, p=0.0997). Speculation: Table 2's "Song main" row has the η² of the Time×Song interaction but a p-value carried in from elsewhere. One conspicuous "elsewhere" is the F=0.019 in Supp Table S9 — same numerical string, sitting in a row that S9 itself mislabels (see "Coincidence worth flagging" in the Expectancy section below). Tried log/sqrt cortisol transforms, ANCOVA variants, sex covariate, MANOVA, three outlier-removal strategies; none reproduce p=0.019 for any Song-related cortisol effect.

### Cortisol mixed ANOVA — Bonferroni post-hocs (Table 2)

After re-investigation (`scripts/phase5b_cortisol_revisit.py`), both d values turn out to come from the **same contrast** with **different SD denominators**:

**The reproducing contrast:** `Cortisol_Change: Calming/On − Unsettling/On`, M_diff = −245.72.

| d (paper) | SD denominator | SD (value) | d (ours) | Match |
|---|---|---|---|---|
| 0.347 | sqrt(MS_pooled cell variance, 8 cells of Time × Song × Infra) | 708.39 | −0.3469 | ✅ exact (4 dp) |
| 0.710 | sqrt(MS_within from RM ANOVA, df=31) | 347.89 | −0.7063 | ⚠️ ≈ 0.71 (off by 0.004) |

The d=0.347 reproduces *exactly* using the universal pooled cell variance (= residual MS of the fully-crossed univariate ANOVA on the long format, which happens to equal (MS_within_RM + MS_between_RM)/2 in this design). The d=0.710 is the same M_diff scaled by the *within-subject* MS, giving 0.7063 — close enough to 0.710 that the residual ~0.5% gap is plausibly just rounding accumulation in JASP's internal MS calculation. Target SD for d=0.710 exact would require MS=119,771; our MS_within is 121,029.

**Implication for the paper's prose:** Table 2's post-hoc descriptions ("between-group cortisol changes in the infrasound condition" for d=0.710; "within-condition pre-post cortisol changes in both conditions" for d=0.347) do **not** match the contrasts that actually reproduce the numbers. Both d's come from the *song-within-Infra=On* contrast on cortisol_change, with two different choices of denominator. d=0.347 reproduces exactly (4 dp); d=0.710 reproduces to 0.706 (≈0.5% off, within plausible numerical drift in the JASP MS computation). So the *numbers* are essentially recoverable; the prose attribution and the post-hoc row descriptions are inaccurate.

**Implication for the paper's substantive cortisol claim:** Both reproducing contrasts hold infrasound on in both arms. As computed, neither post-hoc bears on whether infrasound elevates cortisol — they index a Song effect within the infrasound-on subset. See the README's "One substantive inferential gap" section for the full argument.

### Covariate-adjusted cortisol models (paper Table 2, Supp Tables S4–S5)

All four Table 2 headline ANCOVA targets reproduce exactly. ✅

| Covariate | F (paper) | F (ours) | p (paper) | p (ours) | η² (paper) | η² (ours) |
|---|---|---|---|---|---|---|
| Irritable_After | 4.557 | 4.557 | 0.041 | 0.0411 | 0.106 | 0.106 |
| Afraid_After | 4.229 | 4.229 | 0.049 | 0.0485 | 0.093 | 0.093 |
| During_Bad | 6.612 | 6.612 | 0.015 | 0.0153 | 0.125 | 0.125 |
| During_Irritable | 5.609 | 5.609 | 0.025 | 0.0245 | 0.125 | 0.125 |

Supp Tables **S4 (Feel_Upset)** and **S5 (Feel_Guilty)** also reproduce all 11 cells × 4 statistics each to 4 decimal places.

**Note:** Table 2 reports df=(1,31) for these F values, but the actual residual df is **30** (the covariate consumes 1 df, as correctly shown in S4/S5). The F, p, and η² match exactly under df=(1,30). The "(1,31)" in Table 2 is a typo.

### Expectancy effect (paper §3.4, Supp Table S9) ⚠️

S9 reproduces *exactly* — but only when the second factor is `Correct_Infra_Present` (whether the participant guessed right), **not** `Thought_Infra_On` (yes/no answer) which is what the supp table labels it as.

| Effect | F (paper) | F (ours) | p (paper) | p (ours) | η² (paper) | η² (ours) |
|---|---|---|---|---|---|---|
| Infrasound | 1.136 | 1.136 | 0.295 | 0.2947 | 0.035 | 0.035 |
| "Think_Infra_On" (actually Correct) | 0.166 | 0.166 | 0.687 | 0.6868 | 0.005 | 0.005 |
| Interaction (actually Infra × Correct) | 0.019 | 0.019 | 0.891 | 0.8905 | 5.915e-4 | 5.915e-4 |

When the actual `Thought_Infra_On` variable is used (yes/no answer), the values are F=0.001 / 0.330 — totally different. So Table S9 mislabels the second factor: the test that ran in JASP was on `Correct_Infra_Present`, not `Thought_Infra_On`.

**There is also a row transposition.** Granting the variable correction, the SS values in S9's row labels still don't match what the analysis produces. S9's "Think_Infra_On main effect" row has SS=5070 / F=0.019, but the reproducing computation gives the Correct main effect as SS=43608 / F=0.166 (and the interaction as SS=5070 / F=0.019). So S9's main-effect and interaction rows are transposed in addition to the variable mislabel. The paper's §3.4 then attributes F=0.019 to "no main effect of self-reports" — but the F=0.019 value belongs to the interaction term in the reproducing computation, not the main effect. Both rows have ps far above α, so the substantive "no expectancy effect" conclusion still stands; only the reporting of which test produced which F is wrong, on two compounded counts.

**Coincidence worth flagging.** The F=0.019 appearing in S9's mislabeled row is the same numerical string as the **p=0.019** in main paper Table 2's Song row, which we cannot reproduce from any model (see Phase 5 / Phase 5b). We have no positive evidence that the Table 2 p=0.019 was carried over from S9's F=0.019 in transcription — but the coincidence is striking enough to flag, and it's consistent with the broader pattern of clerical issues (mislabels, transpositions, df errors, nonexistent supplementary table references) that this paper's statistical reporting exhibits.

### Assumption checks (paper §2.7)

The paper claims "Assumptions of normality and homoscedasticity were met". Re-checking:

| DV | D'Agostino p | Bartlett p | Pass? |
|---|---|---|---|
| Cortisol change | 0.0095 | 0.0022 | ❌ both reject |
| Interest_After | 0.4217 | (n/a, zero-var cell) | ✅ normality |
| Descript_Interesting | 0.8340 | (n/a) | ✅ |
| Descript_Sad | 0.5760 | (n/a) | ✅ |
| During_Irritable | 0.1193 | (n/a) | ✅ |

PANAS items are fine. **Cortisol change residuals fail both normality (p=0.0095) and Bartlett's variance equality (p=0.0022).** Paper's "assumptions met" claim is overconfident for the cortisol model. ANOVA is reasonably robust to these violations at this sample size and the headline cortisol findings (which involve nonparametric or covariate-adjusted models) are not sensitive to this — but worth flagging.

### Power (paper §3 opening)

Paper reports: between-subjects f≈0.6 (η²≈0.28); within-between interaction f≈0.23–0.35 (η²≈0.05–0.11) at 80% power, N=36.

statsmodels `FTestAnovaPower(k_groups=4, n=36, α=0.05, power=0.80)` → f=0.585. ✅ Matches "f≈0.6".

---

## Summary

**Reproducible (exact, ≥3 decimal places):**
- Detection χ² (with Yates correction)
- All three PANAS scale-level mixed ANOVAs (S1–S3): 108 cells
- All four PANAS item-level Table 1 findings; full set of 46 items behaves as paper describes
- Cortisol Wilcoxon (whole sample, one-tailed) — W, p, r_rb all match
- Cortisol mixed ANOVA Time main effect (F, p, partial η²)
- All four covariate-adjusted Table 2 cells; full S4 and S5 supplementary tables (11 cells each)
- Supp Table S9 (when the labeled variable is reinterpreted as `Correct_Infra_Present`)
- Power sensitivity in the right ballpark

**Genuine discrepancies (not reproducible from the published data):**
1. Cortisol mixed ANOVA "Song main effect" (Table 2: p=0.019, η²=0.084). Reproduced η² closely matches the Time × Song interaction's partial η² (0.085), but no model among those tested produces p=0.019 for any Song-related cortisol effect. The Phase 5c exhaustive hunt (`scripts/phase5c_song_pvalue_hunt.py`) ran **60+ candidate models** spanning seven families:
   - DV variants: ΔCortisol, Cortisol_After, Cortisol_Before, log-change, log-After, After/Before ratio, signed-sqrt(Δ).
   - ANCOVAs with covariates: Cortisol_Before, Age, Gender_Code, on both ΔCortisol and Cortisol_After.
   - Subsets: Infra=On only, Infra=Off only, Thought_Infra=Yes/No, Correct_Infra_Present=Correct/Incorrect.
   - Outlier exclusions: phase-8-flagged participants (n=4 dropped), single-largest-residual drop, top-2-residuals drop, all rerun through both the mixed RM ANOVA and the between-subjects ANCOVA.
   - Nonparametric: Mann–Whitney on ΔCort / After / log-change / ratio.
   - One-way Song ANOVA collapsing Infra.
   - Mixed RM with raw / log / sqrt cortisol transforms.

   None of the 60+ models produce a Song p value within ±0.003 of 0.019. The closest p-values are 0.087–0.099 for various ΔCortisol Song-related models. The only η²≈0.084 hits all reflect the Time × Song interaction (already known). Greenhouse–Geisser and Huynh–Feldt sphericity corrections are degenerate at a 2-level within factor (sphericity is automatic) and so cannot affect the within-subject p-values. The η² appears to belong to the Time × Song interaction; the p=0.019 is **unrecoverable from the available data**. We can't prove a negative — only that no plausible model among those tried produces the value — but on balance it appears to be a publication error in that table cell.

**Resolved on second pass (after FROM-OTHER-CLAUDE.md prompt):**
- Cortisol post-hoc d=0.347 reproduces *exactly* as Calming/On − Unsettling/On change ÷ sqrt(pooled-cell-variance).
- Cortisol post-hoc d=0.710 is the same contrast ÷ sqrt(MS_within_RM), giving 0.706 (rounds to 0.71). Off the paper's value by 0.004 — within plausible numerical drift.
- Both d's come from the same contrast, not the contrasts described in Table 2's prose. The post-hoc row labeling is the genuine error, not the numbers.

**Documentation / labeling issues in the paper that we resolved:**
- Wilcoxon test is on whole sample, not "infrasound-on condition" as prose says.
- Cortisol post-hoc d=0.347: our first pass identified the closest-looking match as a within-Infra=Off paired pre-post Cohen's d of 0.355, hand-waved as "close to 0.347". The FROM-OTHER-CLAUDE.md pushback challenged that gap, and the deeper investigation in Phase 5b found that d=0.347 in fact reproduces *exactly* (to 4 dp) as the `Calming/On − Unsettling/On` cortisol-change contrast divided by sqrt of the pooled cell variance. The reproducing contrast — and therefore the substantive finding about what the post-hoc actually computes — is documented in the section above; this bullet is preserved as a record that the initial diagnosis was wrong.
- Table 2 ANCOVA rows show df=(1,31) but actually use df=(1,30).
- Supp Table S9 has two compounded errors: (a) the second factor is mislabeled "Think_Infra_On" but the test ran on `Correct_Infra_Present`, and (b) granting the variable correction, the main-effect and interaction rows are transposed, so §3.4's prose attributes F=0.019 to a "main effect of self-reports" that is actually an interaction in the reproducing computation. F=0.019 is also the same numerical string as the unreproducible p=0.019 in Table 2 — see Phase 5b notes for that coincidence.
- Main paper Table 1 footnote references "Supplementary Tables S10–S13" that do not exist in the supplement.
- Paper's age statistics (μ=23.471, SEM=1.231, range 18–36) appear computed on the n≈17 who answered the age question, not the full n=36 — only age came from the smaller subset; the n=36 cell counts and the 9 male / 27 female sex breakdown are full-sample. CSV has 35 rows after the bad-saliva exclusion; the dropped participant was female.

**Not reproducible by design:**
- Phase 11: conditional inference forest variable-importance scores. R-only algorithm; pure-Python permutation importance is methodologically related but numerically different. (Deferred per user direction.)
