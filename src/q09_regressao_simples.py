"""Questão 9 — Correlação e regressão simples (cap. 8).

Regressão só de ln(perda) sobre tempo_deteccao_h (perdas.csv). A perda bruta entra
apenas no diagrama de dispersão e na correlação do item (a).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson, jarque_bera

from src import util

BETA1_PROGRAMADO = 0.02   # Etapa A5


def dados_regressao(b: dict) -> pd.DataFrame:
    pe = b["perdas"].copy()
    pe["ln_perda"] = np.log(pe["perda_rs"])
    return pe


def ajustar_simples(pe: pd.DataFrame):
    X = sm.add_constant(pe[["tempo_deteccao_h"]])
    return sm.OLS(pe["ln_perda"], X).fit()


def correlacao(x, y) -> dict:
    n = len(x)
    r = float(np.corrcoef(x, y)[0, 1])
    t = r * math.sqrt((n - 2) / (1 - r ** 2))
    return {"n": n, "r": r, "t": t, "gl": n - 2, "p_valor": float(2 * stats.t.sf(abs(t), n - 2)),
            "rejeita_rho_zero_5pct": bool(2 * stats.t.sf(abs(t), n - 2) < util.ALFA)}


def figura_dispersao(pe: pd.DataFrame, fit, ca: dict, cb: dict) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    ax[0].scatter(pe["tempo_deteccao_h"], pe["perda_rs"] / 1e3, s=6, alpha=0.4)
    ax[0].set_xlabel("Tempo de detecção (h)")
    ax[0].set_ylabel("Perda (R$ mil)")
    ax[0].set_title(f"perda × tempo: r = {util.fmt(ca['r'], 3)}")
    ax[1].scatter(pe["tempo_deteccao_h"], pe["ln_perda"], s=6, alpha=0.4)
    xs = np.linspace(0, pe["tempo_deteccao_h"].max(), 100)
    ax[1].plot(xs, fit.params["const"] + fit.params["tempo_deteccao_h"] * xs, color="#c0392b",
               label=f"MQO: β1 = {util.fmt(fit.params['tempo_deteccao_h'], 5)}")
    ax[1].set_xlabel("Tempo de detecção (h)")
    ax[1].set_ylabel("ln(perda)")
    ax[1].set_title(f"ln(perda) × tempo: r = {util.fmt(cb['r'], 3)}")
    ax[1].legend(fontsize=8)
    fig.suptitle("Q9-a — Perdas materializadas (perdas.csv, n = %d)" % len(pe))
    util.salvar_figura(fig, "q09a_dispersao")


def executar(**_kw) -> dict:
    b = util.carregar()
    pe = dados_regressao(b)
    ca = correlacao(pe["tempo_deteccao_h"], pe["perda_rs"])
    cb = correlacao(pe["tempo_deteccao_h"], pe["ln_perda"])
    fit = ajustar_simples(pe)
    figura_dispersao(pe, fit, ca, cb)

    b1 = float(fit.params["tempo_deteccao_h"])
    coef = pd.DataFrame({"coef": fit.params, "ep": fit.bse, "t": fit.tvalues, "p_valor": fit.pvalues})
    util.salvar_tabela(coef.rename_axis("termo").reset_index(), "q09b_coeficientes")

    # d) Gauss-Markov
    dw = durbin_watson(fit.resid)
    bp = het_breuschpagan(fit.resid, fit.model.exog)
    jb = jarque_bera(fit.resid)
    at = b["ataques"]
    sel = pd.DataFrame({
        "tempo_medio_todos": at.groupby("tipo")["tempo_deteccao_h"].mean(),
        "tempo_medio_materializados": at[at["materializou"] == 1].groupby("tipo")["tempo_deteccao_h"].mean(),
        "n_todos": at.groupby("tipo").size(),
        "n_materializados": at[at["materializou"] == 1].groupby("tipo").size(),
    }).reindex(util.TIPOS)
    sel["diferenca_h"] = sel["tempo_medio_materializados"] - sel["tempo_medio_todos"]
    sel["razao"] = sel["tempo_medio_materializados"] / sel["tempo_medio_todos"]
    util.salvar_tabela(sel.rename_axis("tipo").reset_index(), "q09d_selecao_tempo_por_tipo")

    res = {
        "a": {"perda_x_tempo": ca, "ln_perda_x_tempo": cb},
        "b": {"n": int(fit.nobs), "beta0": float(fit.params["const"]), "beta1": b1,
              "ep_beta1": float(fit.bse["tempo_deteccao_h"]), "t_beta1": float(fit.tvalues["tempo_deteccao_h"]),
              "p_beta1": float(fit.pvalues["tempo_deteccao_h"]),
              "variacao_pct_por_hora": 100 * (math.exp(b1) - 1),
              "beta1_programado": BETA1_PROGRAMADO,
              "variacao_pct_por_hora_programada": 100 * (math.exp(BETA1_PROGRAMADO) - 1)},
        "c": {"r2": float(fit.rsquared), "r2_ajustado": float(fit.rsquared_adj),
              "erro_padrao_regressao": float(math.sqrt(fit.mse_resid)),
              "sigma_eps_programado": 0.9},
        "d": {"durbin_watson": float(dw),
              "breusch_pagan_LM": float(bp[0]), "breusch_pagan_p": float(bp[1]),
              "jarque_bera": float(jb[0]), "jarque_bera_p": float(jb[1]),
              "assimetria_residuos": float(jb[2]), "curtose_residuos": float(jb[3]),
              "selecao_tempo_por_tipo": sel.rename_axis("tipo").reset_index(),
              "tempo_medio_todos": float(at["tempo_deteccao_h"].mean()),
              "tempo_medio_materializados": float(at.loc[at["materializou"] == 1, "tempo_deteccao_h"].mean()),
              "tempo_medio_perdas_por_tipo": pe.groupby("tipo")["tempo_deteccao_h"].mean().reindex(util.TIPOS),
              "ln_perda_media_por_tipo": pe.groupby("tipo")["ln_perda"].mean().reindex(util.TIPOS)},
    }
    util.registrar("q09", res)
    print(f"   Q9: r(perda) = {ca['r']:.3f}, r(ln) = {cb['r']:.3f}; β1 = {b1:.5f} "
          f"(+{res['b']['variacao_pct_por_hora']:.2f}%/h); R² = {fit.rsquared:.3f}")
    return {"fit": fit, "dados": pe, "res": res}
