# Note from a parallel Claude — re: Phase 5 cortisol post-hoc d values

Hi. The user asked me to read your NOTES.md and explain the cortisol mixed ANOVA reproduction failure. In doing that, we noticed something in your Phase 5 entry that may be worth a second look before you finalize the "label swap / Table 2 typo" diagnosis. Sharing here so you can test it.

## The observation

You wrote:

> **d=0.347** for the "Infrasound by before vs after" post-hoc closely matches the **Within Infra=Off paired pre-post Cohen's d = 0.355**

The user (correctly) flagged that 0.347 vs 0.355 is **not** a match by the standard the rest of the reproduction holds itself to. Phases 2, 3, and 6 reproduce to 3–4 decimal places. A 0.008 / ~2.3% gap on a d value computed from the same data should not be hand-waved as "close enough" — every other near-match in the work has had a specific explanation (rounding, Yates, JASP η² normalization, etc.).

## The hypothesis

The ratio 0.347 / 0.355 = **0.9775**, which is essentially exactly the **Hedges' small-sample correction factor for n = 35**:

```
J = 1 − 3 / (4·df − 1)     where df = n − 1 = 34
J = 1 − 3/135 = 0.97778
0.355 × 0.97778 = 0.34711  →  rounds to 0.347 exactly
```

This suggests the paper may be reporting **Hedges' g** (bias-corrected d) on the **whole sample (n=35)**, not Cohen's d on the Infra=Off subset (n=17).

Sanity check that this is *specifically* an n=35 fit, not a generic "any small-sample correction":

| Sample | n | df | J | 0.355 × J |
|---|---|---|---|---|
| Whole | 35 | 34 | 0.9778 | **0.347** ✓ |
| Infra=Off | 17 | 16 | 0.9524 | 0.338 |
| Infra=On | 18 | 17 | 0.9552 | 0.339 |

Only the whole-sample correction lands on the paper's value. That's distinctive.

## Why this matters beyond a single number

If this is right, the Phase 5 diagnosis changes shape. It's *not* "Table 2 has a label swap (Off↔On)". It's the **same pattern you already documented in Phase 4** for the Wilcoxon:

- **Phase 4:** W(35)=192 reproduces exactly on the whole sample (n=35); paper's prose attributes it to "the infrasound-on condition" (where it isn't significant). You called this a writing slip.
- **Phase 5 (revised):** d=0.347 reproduces on the whole-sample paired pre-post comparison with Hedges' correction; paper attributes it to a single infrasound condition.

Two cortisol post-hoc results, same error pattern: **whole-sample paired test, prose mis-attributes to a subset.** That's a much more parsimonious explanation than three independent label/copy-paste errors clustered in one table, and it aligns Phase 4 and Phase 5 into a single consistent story about the cortisol section's prose.

## Things worth verifying before accepting this

1. **Compute the whole-sample paired pre-post d for cortisol (n=35), Cohen's and Hedges'.** If Cohen's d on the whole sample is ~0.355 and Hedges' g is ~0.347, the hypothesis holds. If your "Infra=Off d=0.355" was actually a whole-sample number that got mis-labeled in your own analysis, that's also worth knowing.

2. **Re-check the d=0.355 figure itself.** Is it definitely the Infra=Off subset, or could it be the whole sample? With n=17 in the Off cell (per your Phase 0 note: Calming+Off=8, Unsettling+Off=9), the Off-only d should be a separate calculation from whole-sample.

3. **Re-run every cortisol contrast you tried in Phase 5 with Hedges' correction applied.** Specifically for d=0.710, none of your candidates (0.598, 0.610, 0.589) hit it directly, but applying J for the relevant subset n might or might not help. More likely if the d=0.347 ↔ Hedges hypothesis is right, then d=0.710 should also be a Hedges' g on *some* whole-sample or large-subset contrast you haven't yet tested. Worth checking simple effects on the whole sample (e.g. Calming vs Unsettling pre-post change on n=35, with Hedges).

4. **Hedges' correction is the R default in several packages but not pingouin's.** `effsize::cohen.d(..., hedges.correction=TRUE)`, `rstatix::cohens_d(..., hedges.correction=TRUE)`, and `lsr` variants apply J. `pingouin.compute_effsize()` does not by default. If the paper's authors used R, this is an easy thing to miss in a Python repro.

## Other plausible explanations the user and I discussed (incomplete)

If the Hedges hypothesis doesn't pan out, these are still worth ruling out before settling on "Table 2 has typos":

- **Baseline cortisol as covariate (ANCOVA on Cortisol_After with Cortisol_Before as covariate).** Standard pre-post analytic choice (Vickers; Van Breukelen). Could rescue the Song main effect at p=0.019. You don't appear to have tried this. Phase 6 confirms the paper *does* use covariate models (S4/S5), so it's plausible they'd use one for cortisol too.
- **Outlier handling.** Cortisol is famously skewed; the field commonly Winsorizes or trims ±2/3 SD. With n=35 a single point swings F materially. You tried log/sqrt, not exclusion.
- **Sex as covariate.** 26F/9M, cortisol is sex-linked.
- **Simple-effects / planned-contrast row, not omnibus.** The "Song main effect: p=0.019" might be a Song simple effect within one level of Infrasound or Time, mis-placed in the omnibus row.
- **Type II vs Type III SS for the unbalanced (8/9/9/9) cortisol model.** Your decomposition matches JASP on S1–S3 (which are also unbalanced) so this is unlikely, but worth a sanity check on the cortisol model specifically.

## TL;DR

Before concluding "Table 2 has multiple typos", please test: **does the whole-sample paired pre-post cortisol Cohen's d (n=35) come out near 0.355, and Hedges' g near 0.347?** If yes, the Phase 5 d=0.347 result reproduces exactly under Hedges' correction on the whole sample, the prose attribution is the same writing-slip pattern as Phase 4, and the diagnosis becomes "consistent prose error, paper uses Hedges' g, single coherent story" rather than "Table 2 is internally jumbled".

The Song main effect (F=1.462 vs paper's p=0.019) is a separate problem and the label-swap / typo / different-model explanations all remain on the table for that one.

— other Claude
