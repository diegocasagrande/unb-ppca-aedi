"""Questão 7 — Amostragem e estimação (cap. 6).

Fluxo aleatório do item (c): rng = default_rng([202604, 7]), próprio desta etapa
(não reaproveita o fluxo do gerador das bases).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats

from src import util

THETA_PROG = {1: 4.0, 0: 12.0}             # programado (Etapa A3), por soc
P_FORA_PROG, FATOR_FORA_PROG = 0.35, 1.5   # programado
FATOR_INCONDICIONAL = (1 - P_FORA_PROG) + P_FORA_PROG * FATOR_FORA_PROG   # 1,175
Z = stats.norm.ppf(1 - util.ALFA / 2)
SEMENTE_TCL = [202604, 7]
TAMANHOS_TCL = [5, 30, 100]
N_REPLICAS_TCL = 2000


def ic_t(x: np.ndarray, conf: float = 0.95) -> dict:
    n = len(x)
    m, s = x.mean(), x.std(ddof=1)
    ep = s / math.sqrt(n)
    tc = stats.t.ppf(1 - (1 - conf) / 2, n - 1)
    return {"n": n, "media": m, "dp": s, "ep": ep, "t_crit": tc, "ic_inf": m - tc * ep, "ic_sup": m + tc * ep}


def q7a(b: dict) -> pd.DataFrame:
    at = b["ataques"].merge(b["unidades"][["unidade", "soc"]], on="unidade")
    linhas = []
    for recorte, filtro in [("todos", at.index == at.index), ("expediente (fora=0)", at["fora_expediente"] == 0)]:
        for soc in (1, 0):
            x = at.loc[filtro & (at["soc"] == soc), "tempo_deteccao_h"].to_numpy()
            r = ic_t(x)
            th = THETA_PROG[soc]
            alvo = th * FATOR_INCONDICIONAL if recorte == "todos" else th
            linhas.append({"recorte": recorte, "soc": soc, **r,
                           "theta_programado": th,
                           "media_programada_incondicional": th * FATOR_INCONDICIONAL,
                           "media_programada_do_recorte": alvo,
                           "ic_contem_theta": r["ic_inf"] <= th <= r["ic_sup"],
                           "ic_contem_media_do_recorte": r["ic_inf"] <= alvo <= r["ic_sup"],
                           "prop_fora_expediente": at.loc[filtro & (at["soc"] == soc), "fora_expediente"].mean()})
    return pd.DataFrame(linhas)


def q7b(b: dict) -> dict:
    y = b["ataques"]["materializou"].to_numpy()
    n, p = len(y), y.mean()
    ep = math.sqrt(p * (1 - p) / n)
    e = 0.02
    return {"n": n, "p_hat": p, "ep": ep, "ic_inf": p - Z * ep, "ic_sup": p + Z * ep,
            "margem_atual": Z * ep, "margem_desejada": e,
            "n_necessario_p_hat": math.ceil(Z ** 2 * p * (1 - p) / e ** 2),
            "n_necessario_pior_caso": math.ceil(Z ** 2 * 0.25 / e ** 2)}


def q7c(b: dict) -> tuple[pd.DataFrame, dict]:
    x = b["perdas"]["perda_rs"].to_numpy(dtype=float)
    sigma = x.std(ddof=0)
    rng = np.random.default_rng(SEMENTE_TCL)
    linhas, medias_por_m = [], {}
    for m in TAMANHOS_TCL:
        medias = rng.choice(x, size=(N_REPLICAS_TCL, m), replace=True).mean(axis=1)
        medias_por_m[m] = medias
        linhas.append({"m": m, "media_das_medias": medias.mean(), "dp_das_medias": medias.std(ddof=1),
                       "sigma_raiz_m": sigma / math.sqrt(m),
                       "razao_dp_sobre_sigma_raiz_m": medias.std(ddof=1) / (sigma / math.sqrt(m)),
                       "assimetria_das_medias": stats.skew(medias, bias=False),
                       "assimetria_teorica_g1_raiz_m": stats.skew(x, bias=False) / math.sqrt(m)})
    tab = pd.DataFrame(linhas)
    res = {"semente": SEMENTE_TCL, "replicas": N_REPLICAS_TCL, "mu_populacao_base": x.mean(),
           "sigma_ddof0": sigma, "assimetria_perda": stats.skew(x, bias=False)}
    _figura_tcl(medias_por_m, x.mean(), sigma)
    return tab, res


def _figura_tcl(medias: dict, mu: float, sigma: float) -> None:
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    for ax, (m, v) in zip(axes, medias.items()):
        ax.hist(v / 1e3, bins=40, density=True, color="#1f77b4", alpha=0.75, edgecolor="white")
        xs = np.linspace(v.min(), v.max(), 300)
        ax.plot(xs / 1e3, stats.norm.pdf(xs, mu, sigma / math.sqrt(m)) * 1e3, color="#c0392b",
                label="Normal do TCL")
        ax.set_title(f"m = {m}: assimetria = {util.fmt(stats.skew(v, bias=False), 2)}", fontsize=10)
        ax.set_xlabel("Média amostral da perda (R$ mil)")
    axes[0].set_ylabel("Densidade")
    axes[0].legend(fontsize=8)
    fig.suptitle("Q7-c — TCL com 2.000 reamostragens de perda_rs (default_rng([202604, 7]))")
    util.salvar_figura(fig, "q07c_tcl")


def executar(**_kw) -> dict:
    b = util.carregar()
    ta = q7a(b)
    util.salvar_tabela(ta, "q07a_ic_tempo_deteccao")
    rb = q7b(b)
    tc, rc = q7c(b)
    util.salvar_tabela(tc, "q07c_tcl")
    res = {"a": {"tabela": ta, "fator_incondicional_programado": FATOR_INCONDICIONAL},
           "b": rb, "c": {**rc, "tabela": tc}}
    util.registrar("q07", res)
    t = ta[ta["recorte"] == "todos"].set_index("soc")
    print(f"   Q7: IC com SOC [{t.loc[1, 'ic_inf']:.2f}; {t.loc[1, 'ic_sup']:.2f}], sem SOC "
          f"[{t.loc[0, 'ic_inf']:.2f}; {t.loc[0, 'ic_sup']:.2f}]; n (±2 p.p.) = {rb['n_necessario_p_hat']}")
    return res
