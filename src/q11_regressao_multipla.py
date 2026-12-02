"""Questão 11 — Regressão múltipla (cap. 10), painel_trimestral.csv (288 obs.).

Limitação registrada: n_ataques é uma contagem (Poisson no gerador), mas o enunciado pede
MQO, como na Seção 10.7. O MQO estima bem a média condicional linear, porém viola a
homocedasticidade (variância Poisson = média), o que aparece como funil nos resíduos (e).

API para reuso na Q14: preparar(painel) e ajustar(painel).
Fluxo aleatório do item (f): default_rng([202604, 11]), próprio desta etapa.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor

from src import util

FORMULA_BASE = "n_ataques ~ servicos + patch + treino + soc + trimestre"
FORMULA_SAZONAL = FORMULA_BASE + " + Q2 + Q3 + Q4 + campanha"
VARIAVEIS = ["servicos", "patch", "treino", "soc", "trimestre"]
VERDADEIROS = {"servicos": 0.50, "patch": -0.08, "treino": -0.20, "soc": -1.40, "trimestre": 0.15}  # programado
TRIMESTRE_CAMPANHA = 10            # abr–jun/2025, contém t = 28
S_M_PROGRAMADO = [0.90, 0.85, 1.10, 1.10, 1.00, 0.95, 0.90, 0.95, 1.00, 1.05, 1.15, 1.05]
SEMENTE_RUIDO = [202604, 11]


def preparar(painel: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta tri_ano, dummies Q2–Q4 (base Q1) e o indicador de campanha."""
    p = painel.copy()
    p["tri_ano"] = (p["trimestre"] - 1) % 4 + 1
    for q in (2, 3, 4):
        p[f"Q{q}"] = (p["tri_ano"] == q).astype(int)
    p["campanha"] = (p["trimestre"] == TRIMESTRE_CAMPANHA).astype(int)
    return p


def ajustar(painel: pd.DataFrame, formula: str = FORMULA_BASE):
    """MQO do modelo da Q11-a (ou de outra fórmula) no painel preparado."""
    return smf.ols(formula, data=preparar(painel)).fit()


def tabela_10_7(fit) -> pd.DataFrame:
    ic = fit.conf_int(alpha=util.ALFA)
    return pd.DataFrame({"variavel": fit.params.index, "coeficiente": fit.params.values,
                         "erro_padrao": fit.bse.values, "t": fit.tvalues.values, "p_valor": fit.pvalues.values,
                         "ic95_inf": ic[0].values, "ic95_sup": ic[1].values})


INTERPRETACAO = {
    "servicos": "cada serviço a mais exposto à internet acrescenta, em média, {c} ataques por trimestre na unidade, mantidos os demais fatores",
    "patch": "cada ponto percentual a mais de cobertura de patches muda o número de ataques em {c} por trimestre; +10 p.p. equivalem a {c10}",
    "treino": "cada hora anual de treinamento muda o número de ataques em {c} por trimestre; 12 h equivalem a {c12}",
    "soc": "ter SOC dedicado está associado a {c} ataques por trimestre em relação a uma unidade comparável sem SOC",
    "trimestre": "a cada trimestre, a unidade típica recebe {c} ataques a mais: tendência de alta da ameaça",
}


def figura_residuos(fit) -> None:
    import matplotlib.pyplot as plt

    aj, r = fit.fittedvalues.to_numpy(), fit.resid.to_numpy()
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    ax[0].scatter(aj, r, s=10, alpha=0.6)
    xs = np.linspace(max(aj.min(), 0.01), aj.max(), 200)
    ax[0].plot(xs, 2 * np.sqrt(xs), "--", color="#c0392b", lw=1, label="±2√ajustado (Poisson)")
    ax[0].plot(xs, -2 * np.sqrt(xs), "--", color="#c0392b", lw=1)
    ax[0].axhline(0, color="0.4", lw=0.8)
    ax[0].set_xlabel("Valor ajustado (ataques no trimestre)")
    ax[0].set_ylabel("Resíduo")
    ax[0].set_title("Resíduos × ajustados")
    ax[0].legend(fontsize=8)
    (osm, osr), (sl, ic, rq) = stats.probplot(r, dist="norm")
    ax[1].scatter(osm, osr, s=10, alpha=0.6)
    ax[1].plot(osm, sl * osm + ic, color="#c0392b", lw=1)
    ax[1].set_xlabel("Quantis teóricos da Normal")
    ax[1].set_ylabel("Resíduos ordenados")
    ax[1].set_title(f"Q-Q dos resíduos (r = {util.fmt(rq, 3)})")
    fig.suptitle("Q11-e — Diagnóstico de resíduos do modelo da Q11-a")
    util.salvar_figura(fig, "q11e_residuos")


def item_f(painel: pd.DataFrame) -> pd.DataFrame:
    p = preparar(painel)
    rng = np.random.default_rng(SEMENTE_RUIDO)
    for k in range(1, 6):
        p[f"ruido_{k}"] = rng.standard_normal(len(p))
    treino, teste = p[p["trimestre"] <= 8], p[p["trimestre"] >= 9]
    linhas = []
    for nome, formula in [("sem ruído", FORMULA_BASE),
                          ("com 5 ruídos", FORMULA_BASE + " + " + " + ".join(f"ruido_{k}" for k in range(1, 6)))]:
        f = smf.ols(formula, data=treino).fit()
        prev = f.predict(teste)
        rmse = math.sqrt(((teste["n_ataques"] - prev) ** 2).mean())
        rmse_tr = math.sqrt((f.resid ** 2).mean())
        linhas.append({"modelo": nome, "n_treino": len(treino), "n_teste": len(teste), "k_regressores": int(f.df_model),
                       "r2_treino": f.rsquared, "r2_ajustado_treino": f.rsquared_adj,
                       "rmse_treino": rmse_tr, "rmse_teste": rmse})
    return pd.DataFrame(linhas)


def executar(**_kw) -> dict:
    b = util.carregar()
    painel = b["painel_trimestral"]
    fit = ajustar(painel)

    # a) tabela no formato da Seção 10.7
    tab = tabela_10_7(fit)
    util.salvar_tabela(tab, "q11a_coeficientes")

    # b) F global, R², interpretação
    c = fit.params
    interp = {v: INTERPRETACAO[v].format(c=util.fmt(c[v], 3), c10=util.fmt(10 * c[v], 2), c12=util.fmt(12 * c[v], 2))
              for v in VARIAVEIS}
    rb = {"n": int(fit.nobs), "F": float(fit.fvalue), "F_p_valor": float(fit.f_pvalue),
          "gl": [int(fit.df_model), int(fit.df_resid)], "r2": float(fit.rsquared), "r2_ajustado": float(fit.rsquared_adj),
          "erro_padrao_regressao": math.sqrt(fit.mse_resid),
          "todos_t_significativos_5pct": bool((fit.pvalues[VARIAVEIS] < util.ALFA).all()),
          "interpretacao": interp,
          "limitacao": "Resposta é contagem (Poisson); MQO usado porque o enunciado pede, com heterocedasticidade esperada."}

    # c) comparação com os verdadeiros
    ic = fit.conf_int(alpha=util.ALFA)
    comp = pd.DataFrame([{"variavel": v, "estimado": c[v], "verdadeiro": VERDADEIROS[v], "erro_padrao": fit.bse[v],
                          "ic95_inf": ic.loc[v, 0], "ic95_sup": ic.loc[v, 1],
                          "ic_contem_verdadeiro": bool(ic.loc[v, 0] <= VERDADEIROS[v] <= ic.loc[v, 1]),
                          "z_contra_verdadeiro": (c[v] - VERDADEIROS[v]) / fit.bse[v]} for v in VARIAVEIS])
    util.salvar_tabela(comp, "q11c_estimado_vs_verdadeiro")
    n_contem = int(comp["ic_contem_verdadeiro"].sum())
    fit_hc3 = smf.ols(FORMULA_BASE, data=preparar(painel)).fit(cov_type="HC3")
    fit_clu = smf.ols(FORMULA_BASE, data=preparar(painel)).fit(cov_type="cluster", cov_kwds={"groups": painel["unidade"]})
    ic_hc3 = fit_hc3.conf_int(alpha=util.ALFA)
    ic_clu = fit_clu.conf_int(alpha=util.ALFA)
    n_contem_hc3 = sum(bool(ic_hc3.loc[v, 0] <= VERDADEIROS[v] <= ic_hc3.loc[v, 1]) for v in VARIAVEIS)
    n_contem_clu = sum(bool(ic_clu.loc[v, 0] <= VERDADEIROS[v] <= ic_clu.loc[v, 1]) for v in VARIAVEIS)
    rc = {"comparacao": comp, "n_ic_contem_verdadeiro": n_contem, "de": len(VARIAVEIS),
          "p_todos_5_contem_se_independentes": 0.95 ** 5,
          "p_3_ou_menos_de_5_binomial": float(stats.binom.cdf(3, 5, 0.95)),
          "ep_hc3_trimestre": float(fit_hc3.bse["trimestre"]),
          "n_ic_contem_hc3": int(n_contem_hc3),
          "ep_cluster_unidade_treino": float(fit_clu.bse["treino"]),
          "n_ic_contem_cluster_unidade": int(n_contem_clu)}

    # d) sazonalidade e campanha
    fs = ajustar(painel, FORMULA_SAZONAL)
    ftest = fs.compare_f_test(fit)
    s = np.array(S_M_PROGRAMADO)
    s_tri = [s[3 * q:3 * q + 3].mean() for q in range(4)]
    media_n = float(painel["n_ataques"].mean())
    dummies = pd.DataFrame([{"termo": t, "coeficiente": fs.params[t], "erro_padrao": fs.bse[t],
                             "p_valor": fs.pvalues[t], "ic95_inf": fs.conf_int().loc[t, 0],
                             "ic95_sup": fs.conf_int().loc[t, 1]} for t in ["Q2", "Q3", "Q4", "campanha"]])
    lam28 = b["lambda_programado"].query("t == 28")["lambda"]
    extra_campanha = float((lam28 - lam28 / 1.8).mean())   # ataques extras por unidade no trimestre 10 (programado)
    dummies["efeito_implicito_programado_aprox"] = [media_n * (s_tri[1] - s_tri[0]), media_n * (s_tri[2] - s_tri[0]),
                                                    media_n * (s_tri[3] - s_tri[0]), extra_campanha]
    util.salvar_tabela(dummies, "q11d_dummies")
    util.salvar_tabela(tabela_10_7(fs), "q11d_coeficientes_modelo_sazonal")
    rd = {"r2": float(fs.rsquared), "r2_ajustado": float(fs.rsquared_adj),
          "r2_ajustado_base": float(fit.rsquared_adj),
          "F_parcial": float(ftest[0]), "F_parcial_p": float(ftest[1]), "gl_F_parcial": float(ftest[2]),
          "dummies": dummies, "media_S_m_por_trimestre_do_ano_programado": s_tri,
          "media_n_ataques_painel": media_n,
          "nota_efeito_implicito": ("aproximação: média de n_ataques × (S̄_q − S̄_Q1), com S̄ = média programada dos S_m "
                                    "no trimestre do ano; a campanha implica, por unidade, a média de "
                                    "λ_{u,28} − λ_{u,28}/1,8 (ataques extras em abril/2025, de lambda_programado.csv)"),
          "betas_modelo_sazonal": {v: float(fs.params[v]) for v in VARIAVEIS},
          "extra_campanha_programado_por_unidade": extra_campanha}

    # e) VIF e resíduos
    X = fit.model.exog
    vif = pd.DataFrame({"variavel": VARIAVEIS,
                        "vif": [variance_inflation_factor(X, i) for i in range(1, X.shape[1])]})
    util.salvar_tabela(vif, "q11e_vif")
    figura_residuos(fit)
    bp = het_breuschpagan(fit.resid, X)
    quart = pd.qcut(fit.fittedvalues, 4, labels=["Q1", "Q2", "Q3", "Q4"])
    var_q = pd.DataFrame({"ajustado_medio": fit.fittedvalues.groupby(quart, observed=True).mean(),
                          "variancia_residuos": fit.resid.groupby(quart, observed=True).var(ddof=1)})
    var_q["razao_var_sobre_media"] = var_q["variancia_residuos"] / var_q["ajustado_medio"]
    util.salvar_tabela(var_q.rename_axis("quartil_ajustado").reset_index(), "q11e_variancia_por_quartil")
    re_ = {"vif": vif, "vif_max": float(vif["vif"].max()),
           "breusch_pagan_LM": float(bp[0]), "breusch_pagan_p": float(bp[1]),
           "variancia_por_quartil": var_q.rename_axis("quartil_ajustado").reset_index(),
           "fracao_residuos_dentro_envelope": float((fit.resid.abs() <= 2 * np.sqrt(fit.fittedvalues.clip(lower=0))).mean())}

    # f) sobreajuste
    tf = item_f(painel)
    util.salvar_tabela(tf, "q11f_sobreajuste")
    rf = {"semente": SEMENTE_RUIDO, "tabela": tf}

    res = {"a": {"tabela": tab}, "b": rb, "c": rc, "d": rd, "e": re_, "f": rf}
    util.registrar("q11", res)
    print(f"   Q11: " + ", ".join(f"{v} {c[v]:.3f}" for v in VARIAVEIS) +
          f"; R² = {fit.rsquared:.3f}; {n_contem}/5 ICs contêm; R²aj sazonal {fs.rsquared_adj:.3f}; "
          f"RMSE teste {tf.iloc[0]['rmse_teste']:.2f} × {tf.iloc[1]['rmse_teste']:.2f}")
    return res
