"""Questão 5 — Probabilidade e Bayes (cap. 3).

Todas as probabilidades aqui são EMPÍRICAS (frequências relativas em ataques.csv).
Nenhum parâmetro programado do gerador é usado.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src import util

LIMIAR_CVSS = 7.0


def _ataques_com_soc(b: dict) -> pd.DataFrame:
    return b["ataques"].merge(b["unidades"][["unidade", "soc"]], on="unidade", how="left")


def q5a(at: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    n = len(at)
    cont = pd.crosstab(at["tipo"], at["materializou"]).reindex(util.TIPOS)
    cont.columns = ["nao_materializou", "materializou"]
    cont["total"] = cont.sum(axis=1)
    cont.loc["Total"] = cont.sum()
    conj = cont / n                                  # conjuntas e marginais (linha/coluna Total)
    nr1 = cont.loc["Ransomware", "materializou"]
    cont_df = cont.reset_index()
    conj_df = conj.reset_index()
    res = {
        "n_ataques": n,
        "contingencia": cont_df,
        "probabilidades": conj_df,
        "p_materializou_dado_ransomware": nr1 / cont.loc["Ransomware", "total"],
        "p_ransomware_dado_materializou": nr1 / cont.loc["Total", "materializou"],
        "n_ransomware": int(cont.loc["Ransomware", "total"]),
        "n_ransomware_materializados": int(nr1),
        "n_materializados": int(cont.loc["Total", "materializou"]),
        "p_materializou_marginal": cont.loc["Total", "materializou"] / n,
        "p_ransomware_marginal": cont.loc["Ransomware", "total"] / n,
        "p_materializou_dado_tipo": (cont["materializou"] / cont["total"]).drop("Total"),
    }
    return cont_df, conj_df, res


def q5b(at: pd.DataFrame) -> dict:
    n = len(at)
    a = at["soc"] == 1
    bm = at["materializou"] == 1
    p_a, p_b, p_ab = a.mean(), bm.mean(), (a & bm).mean()
    tab = pd.crosstab(at["soc"], at["materializou"])
    qui = stats.chi2_contingency(tab, correction=False)
    return {
        "p_soc": p_a, "p_materializou": p_b, "p_soc_e_materializou": p_ab,
        "p_soc_vezes_p_materializou": p_a * p_b, "razao_conjunta_produto": p_ab / (p_a * p_b),
        "p_materializou_dado_soc": (a & bm).sum() / a.sum(),
        "p_materializou_dado_sem_soc": (~a & bm).sum() / (~a).sum(),
        "tabela_soc_x_materializou": tab.to_dict(),
        "qui_quadrado": float(qui.statistic), "gl": int(qui.dof), "p_valor": float(qui.pvalue),
        "rejeita_independencia_5pct": bool(qui.pvalue < util.ALFA), "n": n,
    }


def _vpp(sens, espec, prev):
    return sens * prev / (sens * prev + (1 - espec) * (1 - prev))


def _vpn(sens, espec, prev):
    return espec * (1 - prev) / (espec * (1 - prev) + (1 - sens) * prev)


def q5c(at: pd.DataFrame) -> dict:
    alarme = at["cvss"] >= LIMIAR_CVSS
    mat = at["materializou"] == 1
    vp, fp = int((alarme & mat).sum()), int((alarme & ~mat).sum())
    fn, vn = int((~alarme & mat).sum()), int((~alarme & ~mat).sum())
    sens, espec, prev = vp / (vp + fn), vn / (vn + fp), mat.mean()
    vpp_b, vpn_b = _vpp(sens, espec, prev), _vpn(sens, espec, prev)
    prev2 = prev / 2
    return {
        "regra": "alarme se cvss >= 7",
        "vp": vp, "fp": fp, "fn": fn, "vn": vn,
        "sensibilidade": sens, "especificidade": espec, "prevalencia": prev,
        "p_alarme": alarme.mean(),
        "vpp_bayes": vpp_b, "vpp_contagem_direta": vp / (vp + fp),
        "vpn_bayes": vpn_b, "vpn_contagem_direta": vn / (vn + fn),
        "prevalencia_metade": prev2,
        "vpp_prevalencia_metade": _vpp(sens, espec, prev2),
        "vpn_prevalencia_metade": _vpn(sens, espec, prev2),
    }


def figura_arvores(c: dict) -> None:
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    for ax, (prev, titulo) in zip(axes, [(c["prevalencia"], "Prevalência observada"),
                                         (c["prevalencia_metade"], "Prevalência pela metade")]):
        s, e = c["sensibilidade"], c["especificidade"]
        ramos = [  # (rótulo, prob. conjunta, y)
            ("Materializou", prev, 0.75, [("Alarme", prev * s, 0.88), ("Sem alarme", prev * (1 - s), 0.62)]),
            ("Não materializou", 1 - prev, 0.25,
             [("Alarme", (1 - prev) * (1 - e), 0.38), ("Sem alarme", (1 - prev) * e, 0.12)]),
        ]
        ax.text(0.02, 0.5, "Ataque", ha="left", va="center", fontsize=10, weight="bold")
        for rot, p, y, filhos in ramos:
            ax.plot([0.14, 0.38], [0.5, y], color="0.4")
            ax.text(0.26, (0.5 + y) / 2 + 0.03, util.fmt(p, 3), ha="center", fontsize=9, color="#1f4e79")
            ax.text(0.39, y, rot, va="center", fontsize=9)
            for rf, pj, yf in filhos:
                pc = pj / p
                ax.plot([0.62, 0.78], [y, yf], color="0.4")
                ax.text(0.70, (y + yf) / 2 + 0.025, util.fmt(pc, 3), ha="center", fontsize=8, color="#1f4e79")
                cor = "#c0392b" if rf == "Alarme" else "0.2"
                ax.text(0.79, yf, f"{rf}: {util.fmt(pj, 4)}", va="center", fontsize=8.5, color=cor)
        vpp = _vpp(s, e, prev)
        ax.set_title(f"{titulo} ({util.fmt(prev, 3)})\nVPP = P(materializou | alarme) = {util.fmt(vpp, 3)}",
                     fontsize=10)
        ax.set_xlim(0, 1.05)
        ax.set_ylim(0, 1)
        ax.axis("off")
    fig.suptitle("Q5-d — Árvore de triagem do SOC (regra: alarme se CVSS ≥ 7); "
                 "probabilidades empíricas de ataques.csv", fontsize=11, y=1.03)
    util.salvar_figura(fig, "q05d_arvores_triagem")


def executar(**_kw) -> dict:
    b = util.carregar()
    at = _ataques_com_soc(b)
    cont, conj, ra = q5a(at)
    util.salvar_tabela(cont, "q05a_contingencia_tipo_materializou")
    util.salvar_tabela(conj, "q05a_probabilidades_conjuntas_marginais")
    rb = q5b(at)
    rc = q5c(at)
    figura_arvores(rc)
    res = {"a": ra, "b": rb, "c": rc}
    util.registrar("q05", res)
    print(f"   Q5: P(mat|ransom) = {ra['p_materializou_dado_ransomware']:.3f}; "
          f"P(ransom|mat) = {ra['p_ransomware_dado_materializou']:.3f}; "
          f"VPP {rc['vpp_bayes']:.3f} (direto {rc['vpp_contagem_direta']:.3f}) → "
          f"{rc['vpp_prevalencia_metade']:.3f} com prevalência/2; qui² SOC p = {rb['p_valor']:.3g}")
    return res
