"""ANOVA helpers — pingouin's mixed_anova supports only one between factor, but
the paper uses 2 (Song x Infrasound) x 1 (within) designs. We fit those by
splitting the design into the standard two-step decomposition:

  Between-subjects part: OLS on subject means ~ Song * Infrasound
  Within-subjects  part: OLS on subject differences (level1 - level2) ~ Song * Infrasound,
                         where the intercept of this model is the within main
                         effect, and Song/Infra/Song:Infra terms are the
                         within x between interactions.

We multiply between-subjects SS by K (the number of within-levels) so that they
sum correctly with within-subjects SS to the grand total. We use Type III SS
with sum (effect) coding so unbalanced cells are handled the way JASP does.

generalised η² = SS_effect / SS_total_of_all_observations.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import ols


@dataclass
class AnovaRow:
    name: str
    SS: float
    df: int
    MS: float
    F: float | None
    p: float | None
    ng2: float | None  # generalised eta squared, vs grand total SS

    def as_dict(self) -> dict:
        return {"effect": self.name, "SS": self.SS, "df": self.df, "MS": self.MS,
                "F": self.F, "p": self.p, "ng2": self.ng2}


def _typeIII_table(formula: str, data: pd.DataFrame) -> pd.DataFrame:
    model = ols(formula, data=data).fit()
    # Type III with sum-coded contrasts (default with C(.., Sum) in formulas)
    return sm.stats.anova_lm(model, typ=3)


def mixed_2between_1within(
    data_long: pd.DataFrame,
    dv: str,
    within: str,           # 2-level within factor name
    between1: str,         # e.g. "Song"
    between2: str,         # e.g. "Infra_Present"
    subject: str = "Participant",
) -> list[AnovaRow]:
    """Returns ANOVA rows in this order, matching JASP's layout:

      [within_main, within×b1, within×b2, within×b1×b2, within_resid,
       b1, b2, b1×b2, between_resid]
    """
    levels = list(data_long[within].cat.categories) if hasattr(data_long[within], "cat") else sorted(data_long[within].unique())
    assert len(levels) == 2, f"within factor must be 2-level, got {levels}"
    K = 2

    wide = data_long.pivot_table(index=[subject, between1, between2], columns=within, values=dv).reset_index()
    wide["mean_"] = (wide[levels[0]] + wide[levels[1]]) / 2.0
    wide["diff_"] = wide[levels[0]] - wide[levels[1]]

    # SS_total used for the η² denominator. In an unbalanced design with Type III
    # SS, the displayed components don't sum to the data's true total SS — JASP
    # appears to compute η² as SS_effect / (sum of all displayed Type III SS).
    # We compute that sum at the end instead of the data-level total.

    # ---------- Between-subjects part ----------
    # Multiply SS by K because we work on per-subject means; SS_total of an
    # all-mean column scales as 1/K relative to the original observations.
    # That is: SS_means_total * K  =  SS_between_total in the original obs.
    formula_b = f'mean_ ~ C({between1}, Sum) * C({between2}, Sum)'
    tb = _typeIII_table(formula_b, wide)
    # Rows: Intercept, C(b1), C(b2), C(b1):C(b2), Residual
    def get(table, key):
        return table.loc[key]

    rows: list[AnovaRow] = []
    b1_row = get(tb, f'C({between1}, Sum)')
    b2_row = get(tb, f'C({between2}, Sum)')
    b12_row = get(tb, f'C({between1}, Sum):C({between2}, Sum)')
    bres_row = get(tb, 'Residual')

    SS_b1 = b1_row['sum_sq'] * K
    SS_b2 = b2_row['sum_sq'] * K
    SS_b12 = b12_row['sum_sq'] * K
    SS_bres = bres_row['sum_sq'] * K
    df_b1 = int(b1_row['df']); df_b2 = int(b2_row['df'])
    df_b12 = int(b12_row['df']); df_bres = int(bres_row['df'])

    MS_bres = SS_bres / df_bres
    F_b1 = (SS_b1 / df_b1) / MS_bres
    F_b2 = (SS_b2 / df_b2) / MS_bres
    F_b12 = (SS_b12 / df_b12) / MS_bres
    from scipy.stats import f as f_dist
    p_b1 = float(f_dist.sf(F_b1, df_b1, df_bres))
    p_b2 = float(f_dist.sf(F_b2, df_b2, df_bres))
    p_b12 = float(f_dist.sf(F_b12, df_b12, df_bres))

    # ---------- Within-subjects part ----------
    # Differences contain only within-related variation. Total SS of differences
    # divided by 2 equals the SS_within_subjects in the original obs metric.
    # Equivalently: SS_within_obs = SS_diff / K  ... but to compose nicely with
    # between, we rescale within SS by 1/K so each within SS in the final table
    # is "in the same units as observations". Standard derivation: for K=2,
    # SS_obs_for_a_within_effect = SS_diff_for_that_effect / 2.
    formula_w = f'diff_ ~ C({between1}, Sum) * C({between2}, Sum)'
    tw = _typeIII_table(formula_w, wide)
    intercept_row = get(tw, 'Intercept')
    w_b1 = get(tw, f'C({between1}, Sum)')
    w_b2 = get(tw, f'C({between2}, Sum)')
    w_b12 = get(tw, f'C({between1}, Sum):C({between2}, Sum)')
    w_res = get(tw, 'Residual')

    SS_w_main = intercept_row['sum_sq'] / K
    SS_w_b1 = w_b1['sum_sq'] / K
    SS_w_b2 = w_b2['sum_sq'] / K
    SS_w_b12 = w_b12['sum_sq'] / K
    SS_w_res = w_res['sum_sq'] / K
    df_w_main = int(intercept_row['df']); df_w_b1 = int(w_b1['df'])
    df_w_b2 = int(w_b2['df']); df_w_b12 = int(w_b12['df'])
    df_w_res = int(w_res['df'])

    MS_w_res = SS_w_res / df_w_res
    F_w_main = (SS_w_main / df_w_main) / MS_w_res
    F_w_b1 = (SS_w_b1 / df_w_b1) / MS_w_res
    F_w_b2 = (SS_w_b2 / df_w_b2) / MS_w_res
    F_w_b12 = (SS_w_b12 / df_w_b12) / MS_w_res
    p_w_main = float(f_dist.sf(F_w_main, df_w_main, df_w_res))
    p_w_b1 = float(f_dist.sf(F_w_b1, df_w_b1, df_w_res))
    p_w_b2 = float(f_dist.sf(F_w_b2, df_w_b2, df_w_res))
    p_w_b12 = float(f_dist.sf(F_w_b12, df_w_b12, df_w_res))

    SS_total_table = (SS_w_main + SS_w_b1 + SS_w_b2 + SS_w_b12 + SS_w_res
                      + SS_b1 + SS_b2 + SS_b12 + SS_bres)
    def ng2(SS): return SS / SS_total_table

    rows = [
        AnovaRow(within,                  SS_w_main, df_w_main, SS_w_main / df_w_main, F_w_main, p_w_main, ng2(SS_w_main)),
        AnovaRow(f"{within} × {between1}", SS_w_b1,   df_w_b1,   SS_w_b1 / df_w_b1,     F_w_b1,   p_w_b1,   ng2(SS_w_b1)),
        AnovaRow(f"{within} × {between2}", SS_w_b2,   df_w_b2,   SS_w_b2 / df_w_b2,     F_w_b2,   p_w_b2,   ng2(SS_w_b2)),
        AnovaRow(f"{within} × {between1} × {between2}",
                                          SS_w_b12,  df_w_b12,  SS_w_b12 / df_w_b12,   F_w_b12,  p_w_b12,  ng2(SS_w_b12)),
        AnovaRow("Within Residuals",      SS_w_res,  df_w_res,  MS_w_res,              None,     None,     None),
        AnovaRow(between1,                SS_b1,     df_b1,     SS_b1 / df_b1,         F_b1,     p_b1,     ng2(SS_b1)),
        AnovaRow(between2,                SS_b2,     df_b2,     SS_b2 / df_b2,         F_b2,     p_b2,     ng2(SS_b2)),
        AnovaRow(f"{between1} × {between2}",
                                          SS_b12,    df_b12,    SS_b12 / df_b12,       F_b12,    p_b12,    ng2(SS_b12)),
        AnovaRow("Between Residuals",     SS_bres,   df_bres,   MS_bres,               None,     None,     None),
    ]
    return rows


def rows_to_df(rows: list[AnovaRow]) -> pd.DataFrame:
    return pd.DataFrame([r.as_dict() for r in rows])


def mixed_2between_1within_with_covariate(
    data_long: pd.DataFrame,
    dv: str,
    within: str,
    between1: str,
    between2: str,
    covariate: str,
    subject: str = "Participant",
) -> list[AnovaRow]:
    """Mixed ANOVA with a between-subject covariate that also enters the within
    part as covariate × within interaction.

    Layout matches JASP's RM ANCOVA when you add a covariate via the
    "Covariates" slot:
      Within rows:  within_main, within×between1, within×between2,
                    within×covariate, within×between1×between2, residual
      Between rows: between1, between2, covariate, between1×between2, residual
    """
    levels = list(data_long[within].cat.categories) if hasattr(data_long[within], "cat") else sorted(data_long[within].unique())
    assert len(levels) == 2
    K = 2

    wide = data_long.pivot_table(index=[subject, between1, between2, covariate], columns=within, values=dv).reset_index()
    wide["mean_"] = (wide[levels[0]] + wide[levels[1]]) / 2.0
    wide["diff_"] = wide[levels[0]] - wide[levels[1]]

    # Between part with covariate
    formula_b = f'mean_ ~ C({between1}, Sum) * C({between2}, Sum) + Q("{covariate}")'
    tb = _typeIII_table(formula_b, wide)

    b1_row = tb.loc[f'C({between1}, Sum)']
    b2_row = tb.loc[f'C({between2}, Sum)']
    b12_row = tb.loc[f'C({between1}, Sum):C({between2}, Sum)']
    cov_row = tb.loc[f'Q("{covariate}")']
    bres_row = tb.loc['Residual']

    SS_b1 = b1_row['sum_sq'] * K
    SS_b2 = b2_row['sum_sq'] * K
    SS_b12 = b12_row['sum_sq'] * K
    SS_cov_b = cov_row['sum_sq'] * K
    SS_bres = bres_row['sum_sq'] * K
    df_b1 = int(b1_row['df']); df_b2 = int(b2_row['df'])
    df_b12 = int(b12_row['df']); df_cov_b = int(cov_row['df'])
    df_bres = int(bres_row['df'])

    MS_bres = SS_bres / df_bres
    from scipy.stats import f as f_dist
    F_b1 = (SS_b1/df_b1) / MS_bres; p_b1 = float(f_dist.sf(F_b1, df_b1, df_bres))
    F_b2 = (SS_b2/df_b2) / MS_bres; p_b2 = float(f_dist.sf(F_b2, df_b2, df_bres))
    F_b12 = (SS_b12/df_b12) / MS_bres; p_b12 = float(f_dist.sf(F_b12, df_b12, df_bres))
    F_cov_b = (SS_cov_b/df_cov_b) / MS_bres; p_cov_b = float(f_dist.sf(F_cov_b, df_cov_b, df_bres))

    # Within part with covariate
    formula_w = f'diff_ ~ C({between1}, Sum) * C({between2}, Sum) + Q("{covariate}")'
    tw = _typeIII_table(formula_w, wide)
    int_row = tw.loc['Intercept']
    w_b1 = tw.loc[f'C({between1}, Sum)']
    w_b2 = tw.loc[f'C({between2}, Sum)']
    w_b12 = tw.loc[f'C({between1}, Sum):C({between2}, Sum)']
    w_cov = tw.loc[f'Q("{covariate}")']
    w_res = tw.loc['Residual']

    SS_w_main = int_row['sum_sq'] / K
    SS_w_b1 = w_b1['sum_sq'] / K
    SS_w_b2 = w_b2['sum_sq'] / K
    SS_w_b12 = w_b12['sum_sq'] / K
    SS_w_cov = w_cov['sum_sq'] / K
    SS_w_res = w_res['sum_sq'] / K
    df_w_main = int(int_row['df']); df_w_b1 = int(w_b1['df'])
    df_w_b2 = int(w_b2['df']); df_w_b12 = int(w_b12['df'])
    df_w_cov = int(w_cov['df']); df_w_res = int(w_res['df'])

    MS_w_res = SS_w_res / df_w_res
    F_w_main = (SS_w_main/df_w_main) / MS_w_res; p_w_main = float(f_dist.sf(F_w_main, df_w_main, df_w_res))
    F_w_b1 = (SS_w_b1/df_w_b1) / MS_w_res; p_w_b1 = float(f_dist.sf(F_w_b1, df_w_b1, df_w_res))
    F_w_b2 = (SS_w_b2/df_w_b2) / MS_w_res; p_w_b2 = float(f_dist.sf(F_w_b2, df_w_b2, df_w_res))
    F_w_b12 = (SS_w_b12/df_w_b12) / MS_w_res; p_w_b12 = float(f_dist.sf(F_w_b12, df_w_b12, df_w_res))
    F_w_cov = (SS_w_cov/df_w_cov) / MS_w_res; p_w_cov = float(f_dist.sf(F_w_cov, df_w_cov, df_w_res))

    SS_total = (SS_w_main + SS_w_b1 + SS_w_b2 + SS_w_b12 + SS_w_cov + SS_w_res
                + SS_b1 + SS_b2 + SS_b12 + SS_cov_b + SS_bres)
    def ng2(SS): return SS / SS_total

    rows = [
        AnovaRow(within,                              SS_w_main, df_w_main, SS_w_main/df_w_main, F_w_main, p_w_main, ng2(SS_w_main)),
        AnovaRow(f"{within} × {between2}",            SS_w_b2,   df_w_b2,   SS_w_b2/df_w_b2,     F_w_b2,   p_w_b2,   ng2(SS_w_b2)),
        AnovaRow(f"{within} × {between1}",            SS_w_b1,   df_w_b1,   SS_w_b1/df_w_b1,     F_w_b1,   p_w_b1,   ng2(SS_w_b1)),
        AnovaRow(f"{within} × {covariate}",           SS_w_cov,  df_w_cov,  SS_w_cov/df_w_cov,   F_w_cov,  p_w_cov,  ng2(SS_w_cov)),
        AnovaRow(f"{within} × {between1} × {between2}", SS_w_b12, df_w_b12, SS_w_b12/df_w_b12,   F_w_b12,  p_w_b12,  ng2(SS_w_b12)),
        AnovaRow("Within Residuals",                  SS_w_res,  df_w_res,  MS_w_res,            None, None, None),
        AnovaRow(between2,                            SS_b2,     df_b2,     SS_b2/df_b2,         F_b2,     p_b2,     ng2(SS_b2)),
        AnovaRow(between1,                            SS_b1,     df_b1,     SS_b1/df_b1,         F_b1,     p_b1,     ng2(SS_b1)),
        AnovaRow(covariate,                           SS_cov_b,  df_cov_b,  SS_cov_b/df_cov_b,   F_cov_b,  p_cov_b,  ng2(SS_cov_b)),
        AnovaRow(f"{between1} × {between2}",          SS_b12,    df_b12,    SS_b12/df_b12,       F_b12,    p_b12,    ng2(SS_b12)),
        AnovaRow("Between Residuals",                 SS_bres,   df_bres,   MS_bres,             None, None, None),
    ]
    return rows


def two_by_two_between(
    data: pd.DataFrame,
    dv: str,
    between1: str = "Song",
    between2: str = "Infra_Present",
) -> list[AnovaRow]:
    """Standard 2x2 between-subjects ANOVA with Type III SS (sum-coded).

    Returns 4 rows: between1, between2, between1×between2, Residual.
    η² (generalised) = SS / sum_all_SS_in_table (matches JASP convention).
    """
    formula = f'Q("{dv}") ~ C({between1}, Sum) * C({between2}, Sum)'
    table = _typeIII_table(formula, data)

    b1_row = table.loc[f'C({between1}, Sum)']
    b2_row = table.loc[f'C({between2}, Sum)']
    b12_row = table.loc[f'C({between1}, Sum):C({between2}, Sum)']
    res_row = table.loc['Residual']

    SS_b1, SS_b2, SS_b12, SS_res = (b1_row['sum_sq'], b2_row['sum_sq'],
                                    b12_row['sum_sq'], res_row['sum_sq'])
    df_b1, df_b2, df_b12, df_res = (int(b1_row['df']), int(b2_row['df']),
                                    int(b12_row['df']), int(res_row['df']))
    SS_total = SS_b1 + SS_b2 + SS_b12 + SS_res
    MS_res = SS_res / df_res

    from scipy.stats import f as f_dist
    def make(name, SS, df_):
        MS = SS / df_
        F = MS / MS_res
        p = float(f_dist.sf(F, df_, df_res))
        return AnovaRow(name, SS, df_, MS, F, p, SS / SS_total)

    return [
        make(between1, SS_b1, df_b1),
        make(between2, SS_b2, df_b2),
        make(f"{between1} × {between2}", SS_b12, df_b12),
        AnovaRow("Residual", SS_res, df_res, MS_res, None, None, None),
    ]
