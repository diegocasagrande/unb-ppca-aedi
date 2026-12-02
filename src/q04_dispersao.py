"""Questão 4 — Dispersão, formato e associação (cap. 2)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src import util

VARS_PAINEL = ["n_ataques", "perda_total", "servicos", "patch", "treino", "soc"]


def _dispersao(x: np.ndarray) -> dict:
    q1, q3 = np.percentile(x, [25, 75])
    aiq = q3 - q1
    lim_inf, lim_sup = q1 - 1.5 * aiq, q3 + 1.5 * aiq
    out = (x < lim_inf) | (x > lim_sup)
    sd = x.std(ddof=1)
    return {"n": len(x), "media": x.mean(), "desvio_padrao": sd, "cv": sd / x.mean(),
            "q1": q1, "mediana": np.median(x), "q3": q3, "aiq": aiq,
            "lim_sup_outlier": lim_sup, "n_outliers": int(out.sum()),
            "pct_outliers": out.mean(), "fatia_perda_outliers": x[out].sum() / x.sum()}


def boxplots(pe: pd.DataFrame) -> None:
    import matplotlib.pyplot as plt

    dados = [pe.loc[pe["tipo"] == t, "perda_rs"].to_numpy() / 1e3 for t in util.TIPOS]
    rot = ["Phishing", "Força\nbruta", "Malware", "Exploração\nvuln.", "DDoS", "Ransom-\nware"]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    for a, escala in zip(ax, ["linear", "log"]):
        a.boxplot(dados, whis=1.5, flierprops={"marker": ".", "markersize": 4, "alpha": 0.6})
        a.set_xticks(range(1, 7), rot, fontsize=8)
        a.set_yscale(escala)
        a.set_ylabel("Perda por incidente (R$ mil)")
        a.set_title(f"Escala {escala}")
    fig.suptitle("Q4-b — Perda por tipo de ataque (bigodes = 1,5 × AIQ)")
    util.salvar_figura(fig, "q04b_boxplot_perda_tipo")


def mapa_calor(corr: pd.DataFrame) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    im = ax.imshow(corr.to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr)), corr.index)
    for i in range(len(corr)):
        for j in range(len(corr)):
            v = corr.iat[i, j]
            ax.text(j, i, util.fmt(v, 2), ha="center", va="center", fontsize=8,
                    color="white" if abs(v) > 0.6 else "black")
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title("Q4-d — Correlações no painel trimestral (288 obs.)")
    util.salvar_figura(fig, "q04d_correlacoes_painel")


def executar(**_kw) -> dict:
    b = util.carregar()
    pe, painel, serie, un = b["perdas"], b["painel_trimestral"], b["serie_mensal"], b["unidades"]
    perda = pe["perda_rs"].to_numpy(dtype=float)

    # a) dispersão por tipo e geral
    linhas = [{"tipo": t, **_dispersao(pe.loc[pe["tipo"] == t, "perda_rs"].to_numpy(dtype=float))}
              for t in util.TIPOS]
    linhas.append({"tipo": "Geral", **_dispersao(perda)})
    disp = pd.DataFrame(linhas)
    util.salvar_tabela(disp, "q04a_dispersao_tipo")
    por_tipo = disp[disp["tipo"] != "Geral"]
    maior_cv = por_tipo.loc[por_tipo["cv"].idxmax()]

    # b) box-plots
    boxplots(pe)
    n_out_tipo = int(por_tipo["n_outliers"].sum())
    soma_out_tipo = 0.0
    for t_nome in util.TIPOS:
        xt = pe.loc[pe["tipo"] == t_nome, "perda_rs"].to_numpy(dtype=float)
        q1t, q3t = np.percentile(xt, [25, 75])
        aiqt = q3t - q1t
        soma_out_tipo += float(xt[(xt < q1t - 1.5 * aiqt) | (xt > q3t + 1.5 * aiqt)].sum())
    lim_sup_geral = float(disp.iloc[-1]["lim_sup_outlier"])
    n_rw_cerca_geral = int((pe.loc[pe["tipo"] == "Ransomware", "perda_rs"] > lim_sup_geral).sum())

    # c) assimetria e curtose
    lnp = np.log(perda)
    forma = pd.DataFrame([
        {"variavel": "perda_rs", "assimetria": stats.skew(perda, bias=False),
         "curtose_pearson": stats.kurtosis(perda, fisher=False, bias=False)},
        {"variavel": "ln(perda_rs)", "assimetria": stats.skew(lnp, bias=False),
         "curtose_pearson": stats.kurtosis(lnp, fisher=False, bias=False)},
    ])
    util.salvar_tabela(forma, "q04c_forma")

    # d) covariâncias e correlações no painel
    cov = painel[VARS_PAINEL].cov()
    corr = painel[VARS_PAINEL].corr()
    util.salvar_tabela(cov, "q04d_covariancias", index=True)
    util.salvar_tabela(corr, "q04d_correlacoes", index=True)
    mapa_calor(corr)
    corr_un = un[["servicos", "patch", "treino", "soc"]].corr()

    # e) VaR histórico 95% da perda mensal
    pt = serie["perda_total"].to_numpy(dtype=float)
    var95 = float(np.percentile(pt, 95))
    ordenado = np.sort(pt)
    pos = 0.95 * (len(pt) - 1)               # posição (base 0) do método linear
    i = int(np.floor(pos))
    sem_max = np.delete(pt, np.argmax(pt))
    var95_sem_max = float(np.percentile(sem_max, 95))
    mes_max = serie.loc[serie["perda_total"].idxmax(), "mes_ref"]

    res = {
        "a": {"tabela": disp, "tipo_maior_cv": maior_cv["tipo"], "maior_cv": float(maior_cv["cv"]),
              "tipo_maior_fatia_outliers": por_tipo.loc[por_tipo["fatia_perda_outliers"].idxmax(), "tipo"]},
        "b": {"n_outliers_por_tipo": n_out_tipo,
              "pct_outliers_por_tipo": float(n_out_tipo / len(perda)),
              "fatia_perda_outliers_por_tipo": float(soma_out_tipo / perda.sum()),
              "n_outliers_geral": int(disp.iloc[-1]["n_outliers"]),
              "pct_outliers_geral": float(disp.iloc[-1]["pct_outliers"]),
              "fatia_perda_outliers_geral": float(disp.iloc[-1]["fatia_perda_outliers"]),
              "lim_sup_geral": lim_sup_geral,
              "n_ransomware_acima_cerca_geral": n_rw_cerca_geral},
        "c": {"forma": forma},
        "d": {"covariancias": cov.round(10).to_dict(), "correlacoes": corr.round(10).to_dict(),
              "corr_patch_servicos_painel": float(corr.loc["patch", "servicos"]),
              "corr_patch_n_ataques_painel": float(corr.loc["patch", "n_ataques"]),
              "corr_patch_servicos_unidades": float(corr_un.loc["patch", "servicos"]),
              "corr_n_ataques_perda_total": float(corr.loc["n_ataques", "perda_total"])},
        "e": {"var95_mensal": var95, "n_meses": len(pt),
              "posicao_quantil_base1": pos + 1, "entre_ordenados_base1": [i + 1, i + 2],
              "valor_ordenado_inferior": float(ordenado[i]), "valor_ordenado_superior": float(ordenado[i + 1]),
              "meses_acima_do_var": int((pt > var95).sum()),
              "maior_mes": mes_max, "maior_mes_perda": float(pt.max()),
              "var95_sem_maior_mes": var95_sem_max,
              "variacao_pct_sem_maior_mes": var95_sem_max / var95 - 1},
    }
    util.registrar("q04", res)
    print(f"   Q4: maior CV {maior_cv['tipo']} ({maior_cv['cv']:.2f}); assimetria perda "
          f"{forma.iloc[0]['assimetria']:.2f}, ln {forma.iloc[1]['assimetria']:.2f}; "
          f"VaR95 mensal {util.fmt(var95)}")
    return res
