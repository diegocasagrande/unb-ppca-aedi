"""Questão 10 — Inferência na regressão (cap. 9).

Usa a regressão simples da Q9: ln(perda) = β0 + β1·tempo (perdas.csv).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

from src import util
from src.q09_regressao_simples import BETA1_PROGRAMADO, ajustar_simples, dados_regressao

TEMPO_PREVISAO = 24.0
MEDIANA_PROGRAMADA = dict(zip(util.TIPOS, [15000, 10000, 30000, 45000, 25000, 150000]))  # só p/ comparação


def anova(fit) -> tuple[pd.DataFrame, dict]:
    y = fit.model.endog
    sqt = float(((y - y.mean()) ** 2).sum())
    sqres = float((fit.resid ** 2).sum())
    sqreg = sqt - sqres
    glreg, glres = int(fit.df_model), int(fit.df_resid)
    qmreg, qmres = sqreg / glreg, sqres / glres
    f = qmreg / qmres
    p = float(stats.f.sf(f, glreg, glres))
    tab = pd.DataFrame({
        "fonte": ["Regressão", "Resíduo", "Total"],
        "SQ": [sqreg, sqres, sqt], "gl": [glreg, glres, glreg + glres],
        "QM": [qmreg, qmres, np.nan], "F": [f, np.nan, np.nan], "p_valor": [p, np.nan, np.nan],
    })
    t = float(fit.tvalues.iloc[1])
    return tab, {"SQReg": sqreg, "SQRes": sqres, "SQT": sqt, "gl_reg": glreg, "gl_res": glres,
                 "QMReg": qmreg, "QMRes": qmres, "F": f, "p_valor": p,
                 "t_beta1": t, "t_quadrado": t ** 2, "F_menos_t2": f - t ** 2,
                 "r2_pela_anova": sqreg / sqt}


def executar(**_kw) -> dict:
    b = util.carregar()
    pe = dados_regressao(b)
    fit = ajustar_simples(pe)

    # a) ANOVA
    tab_anova, ra = anova(fit)
    util.salvar_tabela(tab_anova, "q10a_anova")

    # b) IC de β1
    ic = fit.conf_int(alpha=util.ALFA).loc["tempo_deteccao_h"]
    rb = {"beta1": float(fit.params["tempo_deteccao_h"]), "ic95_inf": float(ic[0]), "ic95_sup": float(ic[1]),
          "largura_ic": float(ic[1] - ic[0]), "beta1_programado": BETA1_PROGRAMADO,
          "ic_contem_programado": bool(ic[0] <= BETA1_PROGRAMADO <= ic[1])}

    # c) IC da média e intervalo de previsão em tempo = 24 h
    x0 = pd.DataFrame({"const": [1.0], "tempo_deteccao_h": [TEMPO_PREVISAO]})
    sf = fit.get_prediction(x0).summary_frame(alpha=util.ALFA).iloc[0]
    s2 = float(fit.mse_resid)
    rc = {"tempo_h": TEMPO_PREVISAO, "ln_previsto": float(sf["mean"]),
          "ic_ln_media": [float(sf["mean_ci_lower"]), float(sf["mean_ci_upper"])],
          "ip_ln_individual": [float(sf["obs_ci_lower"]), float(sf["obs_ci_upper"])],
          "mediana_rs": math.exp(sf["mean"]),
          "ic_mediana_rs": [math.exp(sf["mean_ci_lower"]), math.exp(sf["mean_ci_upper"])],
          "ip_perda_individual_rs": [math.exp(sf["obs_ci_lower"]), math.exp(sf["obs_ci_upper"])],
          "s2_residual": s2, "fator_lognormal_e_s2_2": math.exp(s2 / 2),
          "media_lognormal_rs": math.exp(sf["mean"] + s2 / 2),
          "ic_media_lognormal_rs": [math.exp(sf["mean_ci_lower"] + s2 / 2), math.exp(sf["mean_ci_upper"] + s2 / 2)],
          "ep_media_ln": float(sf["mean_se"]),
          "ep_previsao_ln": math.sqrt(float(sf["mean_se"]) ** 2 + s2),
          "razao_larguras_ip_sobre_ic_ln": (sf["obs_ci_upper"] - sf["obs_ci_lower"]) /
                                          (sf["mean_ci_upper"] - sf["mean_ci_lower"])}

    # d) com dummies de tipo (referência: Phishing)
    pe["tipo_c"] = pd.Categorical(pe["tipo"], categories=util.TIPOS)
    fd = smf.ols("ln_perda ~ tempo_deteccao_h + C(tipo_c, Treatment(reference='Phishing'))", data=pe).fit()
    icd = fd.conf_int(alpha=util.ALFA).loc["tempo_deteccao_h"]
    razoes = []
    for t in util.TIPOS[1:]:
        nome = f"C(tipo_c, Treatment(reference='Phishing'))[T.{t}]"
        coef = float(fd.params[nome])
        razoes.append({"tipo": t, "coef_dummy": coef, "ep": float(fd.bse[nome]), "p_valor": float(fd.pvalues[nome]),
                       "razao_medianas_estimada": math.exp(coef),
                       "razao_medianas_programada": MEDIANA_PROGRAMADA[t] / MEDIANA_PROGRAMADA["Phishing"]})
    tab_raz = pd.DataFrame(razoes)
    util.salvar_tabela(tab_raz, "q10d_razoes_medianas")
    rd = {"beta1_simples": rb["beta1"], "beta1_controlado_por_tipo": float(fd.params["tempo_deteccao_h"]),
          "ic95_beta1_controlado": [float(icd[0]), float(icd[1])],
          "largura_ic_controlado": float(icd[1] - icd[0]), "largura_ic_simples": rb["largura_ic"],
          "ic_controlado_contem_programado": bool(icd[0] <= BETA1_PROGRAMADO <= icd[1]),
          "r2_simples": float(fit.rsquared), "r2_com_dummies": float(fd.rsquared),
          "r2_ajustado_com_dummies": float(fd.rsquared_adj),
          "erro_padrao_com_dummies": math.sqrt(fd.mse_resid),
          "intercepto_com_dummies": float(fd.params["Intercept"]),
          "mediana_phishing_tempo0_estimada": math.exp(fd.params["Intercept"]),
          "mediana_phishing_programada": MEDIANA_PROGRAMADA["Phishing"],
          "variacao_pct_por_hora_controlado": 100 * (math.exp(fd.params["tempo_deteccao_h"]) - 1),
          "razoes_medianas": tab_raz}

    res = {"a": ra, "b": rb, "c": rc, "d": rd}
    util.registrar("q10", res)
    print(f"   Q10: F = {ra['F']:.2f} = t² {ra['t_quadrado']:.2f}; IC β1 [{rb['ic95_inf']:.4f}; {rb['ic95_sup']:.4f}]; "
          f"com dummies β1 = {rd['beta1_controlado_por_tipo']:.5f}, R² = {rd['r2_com_dummies']:.3f}")
    return res
