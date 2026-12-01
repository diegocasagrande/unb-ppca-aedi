"""Questão 13 — Classificação (cap. 11, Parte B).

ataques.csv unido às unidades (soc, treino). Treino: 2023–2024; teste: 2025.
API para reuso na Q14: ajustar(at).
Fluxo aleatório da árvore: random_state = int(default_rng([202604, 13]).integers(1e6)).
A coluna auxiliar p_programado não é usada.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score, recall_score,
                             roc_auc_score, roc_curve)
from sklearn.tree import DecisionTreeClassifier, export_text

from src import util

X_VARS = ["cvss", "tempo_deteccao_h", "soc", "treino", "fora_expediente"]
FORMULA = "materializou ~ " + " + ".join(X_VARS)
FORMULA_TIPO = FORMULA + " + C(tipo_c, Treatment(reference='Phishing'))"
FORMULA_TIPO_SEM_CVSS = ("materializou ~ tempo_deteccao_h + soc + treino + fora_expediente"
                         " + C(tipo_c, Treatment(reference='Phishing'))")
PROGRAMADOS = {"Intercept": -2.8, "cvss": 0.45, "tempo_deteccao_h": 0.06, "soc": -0.80,
               "treino": -0.08, "fora_expediente": 0.50}   # Etapa A4 (programado)
CUSTO_FP = 3000.0
LIMIAR_PADRAO = 0.5
SEMENTE_ARVORE = [202604, 13]


def base_ataques(b: dict) -> pd.DataFrame:
    at = b["ataques"].merge(b["unidades"][["unidade", "soc", "treino"]], on="unidade", how="left")
    at["tipo_c"] = pd.Categorical(at["tipo"], categories=util.TIPOS)
    return at


def ajustar(at: pd.DataFrame, formula: str = FORMULA):
    """Regressão logística (statsmodels) de materializou nas 5 variáveis (ou outra fórmula)."""
    if "tipo_c" not in at.columns and "tipo" in at.columns:
        at = at.assign(tipo_c=pd.Categorical(at["tipo"], categories=util.TIPOS))
    return smf.logit(formula, data=at).fit(disp=0)


def metricas(y, prob, limiar=LIMIAR_PADRAO) -> dict:
    pred = (prob >= limiar).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {"limiar": limiar, "VN": int(tn), "FP": int(fp), "FN": int(fn), "VP": int(tp),
            "acuracia": accuracy_score(y, pred), "precisao": precision_score(y, pred, zero_division=0),
            "recall": recall_score(y, pred), "f1": f1_score(y, pred), "auc": roc_auc_score(y, prob)}


def custo(y, prob, limiar, c_fn, c_fp=CUSTO_FP) -> dict:
    pred = (prob >= limiar).astype(int)
    fn = int(((pred == 0) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    return {"limiar": limiar, "FN": fn, "FP": fp, "custo_total": fn * c_fn + fp * c_fp}


def executar(**_kw) -> dict:
    b = util.carregar()
    at = base_ataques(b)
    tr, te = at[at["ano"] <= 2024].copy(), at[at["ano"] == 2025].copy()
    ytr, yte = tr["materializou"].to_numpy(), te["materializou"].to_numpy()

    # a) logística
    lg = ajustar(tr)
    ic = lg.conf_int(alpha=util.ALFA)
    tab_a = pd.DataFrame({"termo": lg.params.index, "coef": lg.params.values, "ep": lg.bse.values,
                          "z": lg.tvalues.values, "p_valor": lg.pvalues.values,
                          "ic95_inf": ic[0].values, "ic95_sup": ic[1].values,
                          "razao_chances": np.exp(lg.params.values),
                          "programado": [PROGRAMADOS[t] for t in lg.params.index]})
    tab_a["ic_contem_programado"] = (tab_a["ic95_inf"] <= tab_a["programado"]) & (tab_a["programado"] <= tab_a["ic95_sup"])
    tab_a["razao_chances_programada"] = np.exp(tab_a["programado"])
    util.salvar_tabela(tab_a, "q13a_logistica")
    ra = {"n_treino": len(tr), "n_teste": len(te), "tabela": tab_a,
          "n_ic_contem_programado": int(tab_a["ic_contem_programado"].sum()), "de": len(tab_a),
          "pseudo_r2_mcfadden": float(lg.prsquared), "llf": float(lg.llf)}

    # b) dummies de tipo
    lt = ajustar(tr, FORMULA_TIPO)
    lr = 2 * (lt.llf - lg.llf)
    gl = int(lt.df_model - lg.df_model)
    ls = ajustar(tr, FORMULA_TIPO_SEM_CVSS)

    def _dummies(f):
        return pd.DataFrame([{"tipo": t, "coef": f.params[n], "ep": f.bse[n], "p_valor": f.pvalues[n]}
                             for t in util.TIPOS[1:]
                             for n in [f"C(tipo_c, Treatment(reference='Phishing'))[T.{t}]"]])

    d_com, d_sem = _dummies(lt), _dummies(ls)
    tab_b = d_com.merge(d_sem, on="tipo", suffixes=("_com_cvss", "_sem_cvss"))
    tab_b["cvss_moda_programada_tipo"] = tab_b["tipo"].map(  # só p/ interpretar o padrão
        dict(zip(util.TIPOS, [5, 4, 6, 7.5, 5, 8.5])))
    tab_b["cvss_medio_observado_treino"] = tab_b["tipo"].map(tr.groupby("tipo")["cvss"].mean())
    util.salvar_tabela(tab_b, "q13b_dummies_tipo")
    rb = {"LR": float(lr), "gl": gl, "p_valor": float(stats.chi2.sf(lr, gl)),
          "rejeita_5pct": bool(stats.chi2.sf(lr, gl) < util.ALFA), "dummies": tab_b,
          "aic_base": float(lg.aic), "aic_com_tipo": float(lt.aic), "aic_tipo_sem_cvss": float(ls.aic),
          "pseudo_r2_tipo_sem_cvss": float(ls.prsquared),
          "coef_cvss_com_tipo": float(lt.params["cvss"]), "coef_cvss_sem_tipo": float(lg.params["cvss"])}

    # c) árvore de decisão
    rs = int(np.random.default_rng(SEMENTE_ARVORE).integers(1e6))
    arv = DecisionTreeClassifier(max_depth=3, random_state=rs).fit(tr[X_VARS], ytr)
    regras = export_text(arv, feature_names=X_VARS, show_weights=True, decimals=2)
    util.TABELAS.mkdir(parents=True, exist_ok=True)
    (util.TABELAS / "q13c_regras_arvore.txt").write_text(regras, encoding="utf-8")
    imp = pd.DataFrame({"variavel": X_VARS, "importancia": arv.feature_importances_}).sort_values(
        "importancia", ascending=False)
    util.salvar_tabela(imp, "q13c_importancias")
    rc = {"random_state": rs, "max_depth": 3, "n_folhas": int(arv.get_n_leaves()), "importancias": imp,
          "regras_arquivo": "saidas/tabelas/q13c_regras_arvore.txt"}

    # d) avaliação no teste (limiar 0,5)
    p_lg = lg.predict(te).to_numpy()
    p_arv = arv.predict_proba(te[X_VARS])[:, 1]
    md = pd.DataFrame([{"modelo": "logística", **metricas(yte, p_lg)},
                       {"modelo": "árvore (prof. 3)", **metricas(yte, p_arv)}])
    util.salvar_tabela(md, "q13d_metricas_teste")
    figura_roc(yte, p_lg, p_arv, md)
    rd = {"metricas": md, "prevalencia_teste": float(yte.mean())}

    # e) limiar de custo mínimo (escolhido no treino, avaliado no teste) — logística
    perdas = b["perdas"]
    c_fn = float(perdas.loc[pd.to_datetime(perdas["data"]).dt.year <= 2024, "perda_rs"].median())
    grade = np.round(np.arange(0.01, 1.0, 0.01), 2)
    p_tr = lg.predict(tr).to_numpy()
    curva = pd.DataFrame([custo(ytr, p_tr, l, c_fn) for l in grade])
    l_otimo = float(curva.loc[curva["custo_total"].idxmin(), "limiar"])
    curva_te = pd.DataFrame([custo(yte, p_lg, l, c_fn) for l in grade])
    curva = curva.merge(curva_te, on="limiar", suffixes=("_treino", "_teste"))
    util.salvar_tabela(curva, "q13e_custo_por_limiar")
    l_teorico = CUSTO_FP / (CUSTO_FP + c_fn)
    teste_05 = custo(yte, p_lg, LIMIAR_PADRAO, c_fn)
    teste_ot = custo(yte, p_lg, l_otimo, c_fn)
    re_ = {"custo_FN_mediana_treino": c_fn, "custo_FP": CUSTO_FP, "limiar_otimo_treino": l_otimo,
           "limiar_teorico": l_teorico, "teste_limiar_0_5": teste_05, "teste_limiar_otimo": teste_ot,
           "metricas_teste_limiar_otimo": metricas(yte, p_lg, l_otimo),
           "reducao_custo_teste": teste_05["custo_total"] - teste_ot["custo_total"],
           "reducao_custo_teste_pct": 1 - teste_ot["custo_total"] / teste_05["custo_total"]}
    figura_custo(curva, l_otimo, l_teorico)

    res = {"a": ra, "b": rb, "c": rc, "d": rd, "e": re_}
    util.registrar("q13", res)
    print(f"   Q13: {ra['n_ic_contem_programado']}/{ra['de']} ICs contêm; LR dummies p = {rb['p_valor']:.2f}; "
          f"AUC {md.iloc[0]['auc']:.3f} × {md.iloc[1]['auc']:.3f}; FN = {util.fmt(c_fn, 0)}; limiar {l_otimo}; "
          f"custo {util.fmt(teste_05['custo_total'], 0)} → {util.fmt(teste_ot['custo_total'], 0)}")
    return res


def figura_roc(y, p_lg, p_arv, md) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(5.5, 5))
    for p, nome, auc in [(p_lg, "Logística", md.iloc[0]["auc"]), (p_arv, "Árvore (prof. 3)", md.iloc[1]["auc"])]:
        fpr, tpr, _ = roc_curve(y, p)
        ax.plot(fpr, tpr, label=f"{nome}: AUC = {util.fmt(auc, 3)}")
    ax.plot([0, 1], [0, 1], "--", color="0.6", lw=1)
    ax.set_xlabel("1 − especificidade (taxa de FP)")
    ax.set_ylabel("Sensibilidade (recall)")
    ax.set_title("Q13-d — Curvas ROC no teste (2025)")
    ax.legend(fontsize=8, loc="lower right")
    util.salvar_figura(fig, "q13d_roc")


def figura_custo(curva, l_otimo, l_teorico) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(curva["limiar"], curva["custo_total_treino"] / 1e6, label="Treino (2023–2024)")
    ax.plot(curva["limiar"], curva["custo_total_teste"] / 1e6, label="Teste (2025)")
    ax.axvline(l_otimo, color="#c0392b", ls="--", lw=1, label=f"Limiar ótimo no treino = {util.fmt(l_otimo, 2)}")
    ax.axvline(l_teorico, color="0.4", ls=":", lw=1, label=f"Limiar teórico = {util.fmt(l_teorico, 3)}")
    ax.axvline(0.5, color="0.6", lw=0.8, label="Limiar 0,5")
    ax.set_xlabel("Limiar de probabilidade")
    ax.set_ylabel("Custo esperado (R$ milhões)")
    ax.set_title("Q13-e — Custo de FN (mediana da perda) e FP (R$ 3.000) por limiar")
    ax.legend(fontsize=8)
    util.salvar_figura(fig, "q13e_custo_limiar")
