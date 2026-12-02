"""Questão 2 — Verificação do gerador (PASSO 4 — ANALISAR da Seção 12.2).

Lê as bases exportadas em dados/ e o auxiliar dados/lambda_programado.csv e compara o
que foi observado com o que foi programado (cap. 4, 5 e 12).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src import util

P_TIPO = dict(zip(util.TIPOS, [0.35, 0.20, 0.15, 0.15, 0.10, 0.05]))
Z_CRIT = stats.norm.ppf(1 - util.ALFA / 2)  # 1,96


def _contagens_mensais(b: dict) -> pd.DataFrame:
    """Grade unidade × mês (864 linhas) com N observado (de ataques.csv) e λ programado."""
    at = b["ataques"]
    lam = b["lambda_programado"][["unidade", "t", "ano", "mes", "lambda"]].copy()
    obs = at.groupby(["unidade", "ano", "mes"]).size().rename("n_obs").reset_index()
    g = lam.merge(obs, on=["unidade", "ano", "mes"], how="left")
    g["n_obs"] = g["n_obs"].fillna(0).astype(int)
    return g.merge(b["unidades"][["unidade", "soc"]], on="unidade")


def q2a(g: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Média mensal observada × média teórica dos λ, por unidade."""
    por = g.groupby("unidade").agg(soc=("soc", "first"), media_obs=("n_obs", "mean"),
                                   media_lambda=("lambda", "mean"), meses=("n_obs", "size"))
    por["ep"] = np.sqrt(por["media_lambda"] / por["meses"])
    por["z"] = (por["media_obs"] - por["media_lambda"]) / por["ep"]
    por["ic95_inf"] = por["media_lambda"] - Z_CRIT * por["ep"]
    por["ic95_sup"] = por["media_lambda"] + Z_CRIT * por["ep"]
    por["fora_ic95"] = por["z"].abs() > Z_CRIT
    por = por.reset_index()
    res = {
        "n_unidades_abs_z_maior_1_96": int(por["fora_ic95"].sum()),
        "unidades_abs_z_maior_1_96": por.loc[por["fora_ic95"], "unidade"].tolist(),
        "esperado_sob_h0": float(len(por) * util.ALFA),
        "correlacao_obs_teorica": float(np.corrcoef(por["media_obs"], por["media_lambda"])[0, 1]),
        "z_max_abs": float(por["z"].abs().max()),
    }
    return por, res


def figura_q2a(por: pd.DataFrame) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 4.5))
    x = por["unidade"].to_numpy()
    ax.errorbar(x, por["media_lambda"], yerr=Z_CRIT * por["ep"], fmt="none", ecolor="0.6",
                capsize=3, label="Média teórica ± 1,96·EP (IC 95%)")
    ax.scatter(x, por["media_lambda"], marker="_", s=120, color="0.3")
    cor = np.where(por["fora_ic95"], "#c0392b", "#1f77b4")
    ax.scatter(x, por["media_obs"], color=cor, zorder=3, label="Média observada")
    ax.set_xticks(x)
    ax.set_xlabel("Unidade")
    ax.set_ylabel("Ataques por mês")
    ax.set_title("Q2-a — Média mensal de ataques: observada × teórica (λ programado)")
    ax.legend(loc="upper left", fontsize=8)
    util.salvar_figura(fig, "q02a_media_obs_vs_teorica")


def q2b(g: pd.DataFrame, por_a: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Dispersão: var/média por unidade, (N−λ)²/λ e índice agregado com decomposição."""
    g = g.assign(desvio_quad_rel=(g["n_obs"] - g["lambda"]) ** 2 / g["lambda"])
    por = g.groupby("unidade").agg(
        soc=("soc", "first"), media_obs=("n_obs", "mean"),
        var_obs=("n_obs", lambda s: s.var(ddof=1)),
        media_desvio_quad_rel=("desvio_quad_rel", "mean")).reset_index()
    por["indice_var_media"] = por["var_obs"] / por["media_obs"]

    sem_soc = por[por["soc"] == 0].sort_values("media_obs", kind="mergesort")
    escolhida = sem_soc.iloc[len(sem_soc) // 2]

    n = g["n_obs"].to_numpy()
    media_unid = g.groupby("unidade")["n_obs"].mean()
    var_unid0 = g.groupby("unidade")["n_obs"].var(ddof=0)
    decomposicao = {
        "variancia_total_ddof0": float(n.var(ddof=0)),
        "media_das_variancias_ddof0": float(var_unid0.mean()),
        "variancia_das_medias_ddof0": float(media_unid.var(ddof=0)),
    }
    decomposicao["soma_componentes"] = (decomposicao["media_das_variancias_ddof0"]
                                       + decomposicao["variancia_das_medias_ddof0"])
    decomposicao["fracao_entre_unidades"] = (decomposicao["variancia_das_medias_ddof0"]
                                             / decomposicao["variancia_total_ddof0"])
    res = {
        "unidade_sem_soc_escolhida": int(escolhida["unidade"]),
        "criterio_escolha": "média observada mediana entre as sem SOC (ordem crescente, posição len//2)",
        "escolhida_media_obs": float(escolhida["media_obs"]),
        "escolhida_var_obs_ddof1": float(escolhida["var_obs"]),
        "escolhida_indice_var_media": float(escolhida["indice_var_media"]),
        "escolhida_media_desvio_quad_rel": float(escolhida["media_desvio_quad_rel"]),
        "indice_var_media_mediano_sem_soc": float(sem_soc["indice_var_media"].median()),
        "media_desvio_quad_rel_mediano_sem_soc": float(sem_soc["media_desvio_quad_rel"].median()),
        "agregado_n_unidades_mes": int(len(n)),
        "agregado_media": float(n.mean()),
        "agregado_var_ddof1": float(n.var(ddof=1)),
        "agregado_indice_var_media": float(n.var(ddof=1) / n.mean()),
        "agregado_media_desvio_quad_rel": float(g["desvio_quad_rel"].mean()),
        "decomposicao_variancia": decomposicao,
    }
    return por, res


def q2c(b: dict) -> tuple[pd.DataFrame, dict]:
    """Tipos: frequência × probabilidade programada; materialização: taxa × média dos p_i."""
    at = b["ataques"]
    n = len(at)
    cont = at["tipo"].value_counts().reindex(util.TIPOS, fill_value=0)
    tab = pd.DataFrame({"tipo": util.TIPOS, "n_obs": cont.to_numpy(),
                        "p_programada": [P_TIPO[t] for t in util.TIPOS]})
    tab["freq_rel"] = tab["n_obs"] / n
    tab["ep_sigma_raiz_n"] = np.sqrt(tab["p_programada"] * (1 - tab["p_programada"]) / n)
    tab["z"] = (tab["freq_rel"] - tab["p_programada"]) / tab["ep_sigma_raiz_n"]
    tab["n_esperado"] = n * tab["p_programada"]
    qui = stats.chisquare(tab["n_obs"], tab["n_esperado"])

    p = at["p_programado"].to_numpy()
    taxa = at["materializou"].mean()
    ep_mat = np.sqrt(np.sum(p * (1 - p))) / n
    idx_max_z = int(tab["z"].abs().idxmax())
    res = {
        "n_ataques": int(n),
        "tabela_tipos": tab,
        "tipo_max_abs_z": str(tab.loc[idx_max_z, "tipo"]),
        "tipos_max_abs_z": float(tab["z"].abs().max()),
        "p_valor_max_abs_z": float(2 * stats.norm.sf(abs(tab.loc[idx_max_z, "z"]))),
        "qui_quadrado": float(qui.statistic),
        "qui_quadrado_gl": len(tab) - 1,
        "qui_quadrado_p_valor": float(qui.pvalue),
        "qui_quadrado_rejeita_5pct": bool(qui.pvalue < util.ALFA),
        "taxa_materializacao_obs": float(taxa),
        "media_p_programado": float(p.mean()),
        "ep_materializacao": float(ep_mat),
        "z_materializacao": float((taxa - p.mean()) / ep_mat),
        "n_materializados": int(at["materializou"].sum()),
    }
    return tab, res


def executar(**_kw) -> dict:
    b = util.carregar()
    g = _contagens_mensais(b)
    por_a, res_a = q2a(g)
    figura_q2a(por_a)
    por_b, res_b = q2b(g, por_a)
    tab_c, res_c = q2c(b)
    util.salvar_tabela(por_a, "q02a_media_por_unidade")
    util.salvar_tabela(por_b, "q02b_dispersao_por_unidade")
    util.salvar_tabela(tab_c, "q02c_tipos")
    util.registrar("q02", {"a": res_a, "b": res_b, "c": res_c})
    print(f"   Q2-a: {res_a['n_unidades_abs_z_maior_1_96']} unidades com |z|>1,96; "
          f"corr = {res_a['correlacao_obs_teorica']:.4f}")
    print(f"   Q2-b: unidade {res_b['unidade_sem_soc_escolhida']}; índice agregado "
          f"{res_b['agregado_indice_var_media']:.3f} × {res_b['agregado_media_desvio_quad_rel']:.3f} em torno de λ")
    print(f"   Q2-c: qui² p = {res_c['qui_quadrado_p_valor']:.4f}; taxa "
          f"{res_c['taxa_materializacao_obs']:.4%} × média p {res_c['media_p_programado']:.4%}")
    return {"a": res_a, "b": res_b, "c": res_c}
