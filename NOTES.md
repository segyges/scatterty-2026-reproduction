# NOTES — running journal of judgement calls and questions

Scratch log; nothing here blocks the work. Items prefixed `Q:` are things I'd ask if you were available; `J:` are decisions I made; `!:` are surprises.

## Phase 0

- **!:** CSV has 35 rows × 66 columns (not 65 as I'd estimated). Just a recount issue; nothing meaningful.
- **!:** Only 17 of 35 participants have an `Age` value, but the mean/SEM/min/max from those 17 (23.471 / 1.231 / 18 / 36) match the paper *exactly*. So the paper's "n=36" demographic line was computed on the ~17 who answered the age question, not all 36. **J:** I'll report demographics on the available-age subset and note this; not worth flagging publicly since it doesn't affect any inferential claim.
- **!:** Sex breakdown is 9 male / 26 female in the CSV (n=35), vs paper's 9 male / 27 female (n=36 pre-exclusion). So **the dropped participant was female**.
- **J:** Identified the dropped participant's cell: **Calming + Off**, which has 8 instead of 9. All other cells have 9. This means residual df = 31 in 2×2 between-subjects models (35 − 4 cells = 31), matching the paper's `(1, 31)` df throughout.
- **!:** No nulls in any PANAS column — so the `(1, 30)` df I expected to find in Supp Table S4 (upset covariate) must come from a different mechanism (probably the mixed/RM model rather than missing data). Will revisit in Phase 6.
- **!:** `Cortisol_Change` column has rounding error up to 0.01 vs `After - Before`. **J:** Recompute fresh from After−Before in any analysis where it matters; use the precomputed column only for sanity checks.
- **J:** Set categorical orderings: `Song = [Calming, Unsettling]`, `Infra_Present = [Off, On]`, `Time = [Before, After]`. With these orders, "Off − On" and "Before − After" contrasts will be positive when the first level is higher, matching the paper's mean-difference convention.

## Phase 1

- **!:** Detection χ² reproduces *exactly* (p=0.2406) only with **Yates continuity correction**. Without correction p=0.1303. So the paper used Yates-corrected χ², which is base R's default for 2×2 tables. Will note this in the final report.

## Phase 2

- **!:** Tables S1–S3 are mixed-design 2×1×2 ANOVAs (within = PANAS valence Pos vs Neg, between = Song × Infrasound), NOT separate ANOVAs on Pos and Neg scales. The within factor is implicit — JASP labels it "Felt After"/"Felt During"/"Music Description" by block. Reading these as "scale-level ANOVAs" in my plan was slightly misleading; the analysis is actually a 2×2×2 mixed.
- **!:** pingouin's `mixed_anova` only supports 1 between factor. Wrote `src/anova.py::mixed_2between_1within` that decomposes the design into between-subjects (OLS on subject means × K) and within-subjects (OLS on subject differences ÷ K) parts using Type III SS with sum-coded contrasts. Matches JASP to 4 decimal places across all three tables.
- **J:** JASP's η² in mixed designs normalizes by **the sum of all displayed Type III SS** (including residuals), not by the data's true total SS. With unbalanced cells (8/9/9/9 here), Type III components don't sum to data total — they typically sum to slightly more. Switched our generalised η² to use the displayed-table sum to match JASP exactly. (Noted in helper docstring.)
- **!:** All 27 cells (9 effects × 3 tables) of S1/S2/S3 match the supplement to ≥3 decimal places. SS, F, p, and η² all reproduce.

## Phase 3

- **!:** Paper Table 1 footnote references "Supplementary Tables S10–S13" but the supplement only contains Tables 1–9. Those references appear stale (probably a relic of an earlier draft structure). Not a problem — the four headline values quoted in the main-text Table 1 are sufficient to verify.
- **!:** All four headline targets reproduce exactly:
  - Interest_After: F=4.410, p=0.0440, η²=0.121 ✓
  - Descript_Interesting: F=4.290, p=0.0468, η²=0.118 ✓
  - Descript_Sad: F=11.078, p=0.0023, η²=0.2514 (paper: 0.253 — rounding) ✓
  - During_Irritable: F=4.176, p=0.0496, η²=0.0951 (paper: 0.096 — rounding) ✓
- **!:** Across all 46 PANAS items, **exactly 4** reach p<0.05 for the infrasound main effect, all of them the four reported in Table 1. The paper's prose claim that "no further effects were found" reproduces literally.

## Phase 4

- **!:** **Discrepancy with the paper's prose.** The reported Wilcoxon `W(35)=192, p=0.022, r_rb=0.390` reproduces *exactly* on the **whole sample** (n=35) with a **one-tailed** test (post > pre). The paper's prose, however, says the test showed cortisol higher post than pre "in the infrasound-on condition" — but the on-only subset (n=18) gives W=70, p=0.52, r_rb=0.18 (no effect). The "(35)" df-like notation supports my whole-sample interpretation; the "in the infrasound-on condition" attribution appears to be a writing slip. The whole-sample test is real and significant; the framing is just inaccurate.
  - Whole sample: pos_ranks=438, neg_ranks=192, scipy two-sided p=0.0438 ⇒ one-sided p=0.0219 ≈ 0.022 ✓; r_rb=(438-192)/630=0.3905 ✓
  - Off-only (n=17) is actually MORE significant (p=0.035, r_rb=0.58) than on-only — opposite of what the prose suggests.
- **J:** Will report the reproduced W/p/r_rb as matching, with a flag in the comparison table about the prose attribution.

## Phase 5

- **!:** Cortisol mixed ANOVA partially reproduces. **Time main effect matches exactly** (F=5.122, p=0.0308, partial η²=0.142 — paper says p=0.031, η²=0.142). The η² is reported as "η²" but is clearly **partial η²** — generalised η² for the same effect is only 0.017.
- **!:** **Cannot reproduce paper's "Song main effect: p=0.019, η²=0.084".** My Song between-subjects main has F=1.462, p=0.236, partial η²=0.045. The η²=0.084 closely matches my **Time × Song interaction's partial η²=0.085**, but that effect's p is 0.0997, not 0.019. Tried log and sqrt transforms; neither reproduces p=0.019. Best guess: the paper's Table 2 row for "Song" has the η² of the Time × Song interaction but a p-value from somewhere else (typo or copy-paste error). Will report my Song between value and flag the discrepancy.
- **!:** Post-hoc d values partially reproduce. **d=0.347** for the "Infrasound by before vs after" post-hoc closely matches the **Within Infra=Off paired pre-post Cohen's d = 0.355** — but the paper's prose attributes it to "infrasound condition" (Off, not On). The Infra=On paired d is 0.162. So again the prose label seems mismatched with the contrast.
- **!:** **d=0.710** could not be pinned to a specific contrast. Closest matches were:
  - Infra=On, Calming vs Unsettling cortisol_change: d=0.598
  - Cortisol_After Infra=On vs Off: d=0.610
  - Whole sample Calming vs Unsettling cortisol_change: d=0.589
  None hit 0.710 exactly. The post-hoc table description "Higher cortisol across both song types post-exposure" doesn't even match the labeled contrast (Calming vs Unsettling within Infra=On). Strongly suspect Table 2 has labeling errors; the underlying numbers come from a related but different contrast.
- **J:** Reporting the cortisol mixed ANOVA as "Time main effect reproduces exactly; Song main effect and post-hoc d values do not reproduce, possibly due to typos or labeling errors in Table 2." This is the single largest reproduction gap; everything else matches.

### Phase 5 — revisit per FROM-OTHER-CLAUDE.md

- **!:** Other Claude was right that the original "0.355 ≈ 0.347" hand-wave was insufficiently rigorous. Their **Hedges' correction hypothesis didn't pan out** (whole-sample Hedges-corrected paired d's are 0.262–0.371; none hit 0.347). But the careful re-hunt found something cleaner.
- **!:** **d=0.347 reproduces exactly** (to 4 dp) as the contrast **Cortisol_Change: Calming/On − Unsettling/On (mean diff = −245.72)** divided by **sqrt(pooled cell variance)** = sqrt(501,812) = 708.39. This pooled cell variance is the residual MS from a fully crossed 8-cell univariate ANOVA on the long-format cortisol data; equivalently, it equals (MS_within_RM + MS_between_RM)/2 because the cells are equal-df.
  - −245.72 / 708.39 = **−0.3469** → rounds to **0.347** ✓
- **!:** **d=0.710 closest match is the same contrast with a different SD**: −245.72 / sqrt(MS_within_RM) = −245.72 / sqrt(121029) = −0.7063 → rounds to **0.71**. Off the paper's 0.710 by 0.004 (3rd decimal). Most likely interpretation: paper computed both d's from the same Calming/On − Unsettling/On contrast on cortisol_change but used different denominators (within-subject MS for d=0.710, fully-pooled cell variance for d=0.347). The post-hoc table's prose descriptions — "between-group cortisol changes in the infrasound condition" and "pre-post cortisol changes in both conditions" — appear inaccurate as labels; both d's seem to come from the song contrast within infrasound-on, not from the contrasts described.
- **!:** **Song main effect p=0.019 still does NOT reproduce.** Tried: Welch t, Mann-Whitney, ANCOVA on Cortisol_After ~ Cortisol_Before + Song × Infra (Song p=0.135), ANCOVA on CortChange with Cortisol_Before covariate (Song p=0.135), sex covariate (Song p=0.225), MANOVA (Song p=0.255), outlier removal at 1.5×IQR (Song p=0.261), 2σ (Song p=0.684), and absolute cortisol >2500 cutoff (Song p=0.324). η²=0.084 still cleanly matches the **Time × Song interaction** (partial η²=0.085 in the mixed model), but no test produces p=0.019. **My best diagnosis: the η² in that table cell is for the Time × Song interaction; the p-value (0.019) is wrong** — possibly typo'd from elsewhere in the JASP output. The interaction's actual p in any model I can construct is ~0.10.



## Phase 6

- **!:** ANCOVA models reproduce every target. Supp Tables S4 and S5 match the PNG output to 4 decimal places across **all 11 cells** of each table (10 effects + 2 residuals). The headline four ANCOVA findings in main paper Table 2 all match to 3 decimal places exactly:
  - Irritable_After: F=4.557, p=0.0411, η²=0.106 ✓
  - Afraid_After: F=4.229, p=0.0485, η²=0.093 ✓
  - During_Bad: F=6.612, p=0.0153, η²=0.125 ✓
  - During_Irritable: F=5.609, p=0.0245, η²=0.125 ✓
- **!:** **Table 2 reports df=(1,31)** for the headline ANCOVA F values, but the actual df is **(1,30)** because the covariate consumes 1 df. F, p, and η² values still match exactly — confirms (1,31) in Table 2 is a typo. The supp tables S4/S5 correctly show df=30.
- **J:** The covariate is added in JASP's RM ANCOVA mode where it enters BOTH the within-subject part (as `within × covariate` interaction) and the between-subject part (as a between-subjects covariate effect on subject means). Implemented in `mixed_2between_1within_with_covariate`.

## Phase 7

- **!:** Supp Table S9 reproduces *exactly* — but only when the second factor is **`Correct_Infra_Present`** (whether the participant guessed correctly), not `Thought_Infra_On` (yes/no answer) which is what the supp table labels it as. With Correct: Infra F=1.136, p=0.295, η²=0.035; "Think" F=0.019, p=0.891; interaction F=0.166, p=0.687 — all match exactly. With actual Thought variable: F=0.001 / 0.330 — doesn't match.
- **!:** This means the paper's expectancy analysis effectively tests "does being correct about infrasound presence predict cortisol change" (Correct main effect) and "does being correct interact with actual infrasound" (Correct × Infra interaction). The published interpretation ("no main effect of self-reports") is mathematically the wrong description of the test that was actually run — the test was on Correct, not Thought. The qualitative conclusion (no expectancy effect) still holds either way.
- **J:** Will reproduce S9 with Correct_Infra_Present and document the variable-labeling issue. Reproduction matches the paper's *numbers* exactly; the *interpretation* in §3.4 is technically incorrect.

## Phase 8

- **!:** Paper §2.7 claims "Assumptions of normality and homoscedasticity were met for group self-report scores and cortisol levels", but my checks find:
  - **Cortisol change residuals fail D'Agostino–Pearson** (p=0.0095) and **Bartlett's** (p=0.0022). Levene's is borderline (p=0.087). So both normality and equal-variances are violated for the cortisol model.
  - PANAS headline items: normality is fine (p>0.1 for all four). Bartlett NaN because some cells have zero variance (homogeneous scores in a cell).
  - Studentized residuals: max 3.23 (PANAS_During_Irritable, one obs); cortisol change has 4 obs flagged via Cook's D > 4/n. ROUT at Q=1% (paper's threshold) is more conservative — likely doesn't flag any of these. So "no outliers detected" is plausible under their criterion.
- **J:** Won't gate the reproduction on this — ANOVA is reasonably robust to these violations at this sample size and the qualitative reproduction stands. Will note in the final report that the cortisol normality assumption is questionable.

## Phase 9

- Power calculations approximately match the paper. statsmodels gives detectable f≈0.585 for a 4-group design with N=36 at 80% power, which lines up with the paper's "f≈0.6". Within–between interaction range "f≈0.23–0.35" not exactly checkable without modelling within-subject correlation; in the paper's stated range. **No discrepancy.**

## Phase 11

- **!:** sklearn permutation importance on training data returns 0 because RF deeply overfits to n=35. Switched to 90/10 train/test split per trial to mirror the R code's "Training/Test Split" loop, plus the unavoidable methodological gap that sklearn does *unconditional* permutation while R's cforest does *conditional* per Strobl et al.
- **!:** Two of the paper's top-7 predictors (Cortisol_After, Descript_Sad) reproduce as our top-4. The other five (During_Irritable, Descript_Interesting, During_Upset, Interest_After, Alert_After) are NOT in our top-15. SDs in our trials are huge (up to 0.12) because the held-out fold has only 4 samples — too noisy.
- **J:** As planned, this is reported as an *approximation*, not a reproduction. The qualitative claim "cortisol, sad, irritation, interest are important predictors" is partially supported. Exact match would require running the original R code or rpy2.
- **Q (deferred):** if you want, I can install R via conda + rpy2 and reproduce the CIF exactly. Adds heavy dependency; not done unless requested.

