"""Questão 12 — Séries temporais (cap. 11, Parte A), serie_mensal.n_ataques (36 meses).

DECISÃO DO GRUPO (não exigida pelo enunciado): calcular os índices sazonais com todos os
meses e também excluindo t = 28 (abril/2025, campanha), e usar os índices sem abril na
previsão de 2026 e no σ da banda, para que a campanha não contamine a sazonalidade nem a
dispersão "normal" da série.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import SimpleExpSmoothing
from statsmodels.tsa.stattools import acf

from src import util

S_M_PROGRAMADO = np.array([0.90, 0.85, 1.10, 1.10, 1.00, 0.95, 0.90, 0.95, 1.00, 1.05, 1.15, 1.05])
T_CAMPANHA = 28
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def indices_sazonais(y: pd.Series, m: np.ndarray, excluir_t: int | None = None) -> pd.Series:
    """Decomposição multiplicativa: razão y / MM centrada 2×12, média por mês, normalizada para média 1."""
    mm = y.rolling(12, center=True).mean().rolling(2).mean().shift(-1)
    razao = y / mm
    if excluir_t is not None:
        razao = razao.copy()
        razao.iloc[excluir_t - 1] = np.nan
    med = razao.groupby(m).mean()
    return med / med.mean()


def modelo_tendencia(y: np.ndarray, t: np.ndarray, m: np.ndarray, idx: pd.Series) -> dict:
    """Dessazonaliza, ajusta tendência linear (polyfit nos 36 meses) e ressazonaliza."""
    f = idx.loc[m].to_numpy()
    b1, b0 = np.polyfit(t, y / f, 1)
    ajust = (b0 + b1 * t) * f
    res = y - ajust
    return {"b0": b0, "b1": b1, "ajustado": ajust, "residuo": res, "sigma": res.std(ddof=2)}


def alarmes(res: np.ndarray, sigma_global: float) -> pd.DataFrame:
    """z com σ global e com σ sem o mês testado (leave-one-out), regra |z| > 3."""
    n = len(res)
    sig_loo = np.array([np.delete(res, i).std(ddof=2) for i in range(n)])
    return pd.DataFrame({"t": np.arange(1, n + 1), "residuo": res,
                         "z_sigma_global": res / sigma_global, "z_sigma_sem_o_mes": res / sig_loo,
                         "alarme_sigma_global": np.abs(res) > 3 * sigma_global,
                         "alarme_sigma_sem_o_mes": np.abs(res) > 3 * sig_loo})


def executar(**_kw) -> dict:
    b = util.carregar()
    s = b["serie_mensal"]
    y = s["n_ataques"].astype(float).reset_index(drop=True)
    t = np.arange(1, len(y) + 1)
    m = (t - 1) % 12 + 1

    # a) médias móveis e suavização exponencial
    ses = SimpleExpSmoothing(y, initialization_method="estimated").fit()
    suav = pd.DataFrame({"mes_ref": s["mes_ref"], "n_ataques": y, "mm3": y.rolling(3).mean(),
                         "mm12": y.rolling(12).mean(), "ses": ses.fittedvalues})
    util.salvar_tabela(suav, "q12a_suavizacao")
    anos = y.groupby((t - 1) // 12).sum()
    ra = {"alpha_ses": float(ses.params["smoothing_level"]), "nivel_final_ses": float(ses.level.iloc[-1]),
          "total_por_ano": {str(2023 + k): float(v) for k, v in anos.items()},
          "mm12_primeiro": float(suav["mm12"].dropna().iloc[0]), "mm12_ultimo": float(suav["mm12"].iloc[-1]),
          "abril_2025": float(y.iloc[T_CAMPANHA - 1]),
          "media_marco_maio_2025": float((y.iloc[26] + y.iloc[28]) / 2),
          "media_abril_2023_2024": float((y.iloc[3] + y.iloc[15]) / 2),
          "mes_maximo": s["mes_ref"].iloc[int(y.idxmax())], "valor_maximo": float(y.max())}

    # b) decomposição multiplicativa
    idx_todos = indices_sazonais(y, m)
    idx_sem = indices_sazonais(y, m, excluir_t=T_CAMPANHA)
    tab_idx = pd.DataFrame({"mes": MESES, "S_m_programado": S_M_PROGRAMADO,
                            "indice_todos_meses": idx_todos.to_numpy(), "indice_sem_t28": idx_sem.to_numpy()})
    tab_idx["erro_todos"] = tab_idx["indice_todos_meses"] - tab_idx["S_m_programado"]
    tab_idx["erro_sem_t28"] = tab_idx["indice_sem_t28"] - tab_idx["S_m_programado"]
    util.salvar_tabela(tab_idx, "q12b_indices_sazonais")
    rb = {"modelo": "multiplicativo", "indices": tab_idx,
          "eam_todos": float(tab_idx["erro_todos"].abs().mean()),
          "eam_sem_t28": float(tab_idx["erro_sem_t28"].abs().mean()),
          "abril_todos": float(idx_todos.loc[4]), "abril_sem_t28": float(idx_sem.loc[4]),
          "corr_todos_programado": float(np.corrcoef(idx_todos, S_M_PROGRAMADO)[0, 1]),
          "corr_sem_t28_programado": float(np.corrcoef(idx_sem, S_M_PROGRAMADO)[0, 1]),
          "decisao_do_grupo": "índices também calculados sem t = 28 (campanha), não exigido pelo enunciado"}

    # c) ACF
    r = acf(y, nlags=12, fft=False)
    faixa = 1.96 / np.sqrt(len(y))
    tab_acf = pd.DataFrame({"defasagem": range(13), "acf": r, "faixa_95": faixa,
                            "fora_da_faixa": np.abs(r) > faixa})
    util.salvar_tabela(tab_acf, "q12c_acf")
    rc = {"acf": tab_acf, "faixa_95": faixa,
          "defasagens_significativas": [int(k) for k in tab_acf.loc[(tab_acf["defasagem"] > 0) & tab_acf["fora_da_faixa"], "defasagem"]]}

    # d) tendência, regra 3σ e previsão
    yv = y.to_numpy()
    mod_t, mod_s = modelo_tendencia(yv, t, m, idx_todos), modelo_tendencia(yv, t, m, idx_sem)
    al_t, al_s = alarmes(mod_t["residuo"], mod_t["sigma"]), alarmes(mod_s["residuo"], mod_s["sigma"])
    al = al_s.add_suffix("_idx_sem_t28").rename(columns={"t_idx_sem_t28": "t"}).merge(
        al_t.add_suffix("_idx_todos").rename(columns={"t_idx_todos": "t"}), on="t")
    al.insert(1, "mes_ref", s["mes_ref"])
    util.salvar_tabela(al, "q12d_residuos_alarmes")

    def resumo(a, mod):
        ga = a.loc[a["alarme_sigma_global"], "t"].tolist()
        la = a.loc[a["alarme_sigma_sem_o_mes"], "t"].tolist()
        return {"b0": mod["b0"], "b1_tendencia_por_mes": mod["b1"], "sigma_ddof2": mod["sigma"],
                "z_t28_sigma_global": float(a.loc[T_CAMPANHA - 1, "z_sigma_global"]),
                "z_t28_sigma_sem_o_mes": float(a.loc[T_CAMPANHA - 1, "z_sigma_sem_o_mes"]),
                "alarmes_sigma_global": ga, "alarmes_sigma_sem_o_mes": la,
                "encontra_abril_2025": T_CAMPANHA in la or T_CAMPANHA in ga,
                "falsos_alarmes_sigma_global": [x for x in ga if x != T_CAMPANHA],
                "falsos_alarmes_sigma_sem_o_mes": [x for x in la if x != T_CAMPANHA]}

    sigma_sem_abril = float(np.delete(mod_s["residuo"], T_CAMPANHA - 1).std(ddof=2))
    tf = np.arange(37, 49)
    mf = (tf - 1) % 12 + 1
    prev = (mod_s["b0"] + mod_s["b1"] * tf) * idx_sem.loc[mf].to_numpy()
    tab_prev = pd.DataFrame({"mes_ref": [f"2026-{k:02d}" for k in range(1, 13)], "t": tf, "previsao": prev,
                             "banda_inf": prev - 1.96 * sigma_sem_abril, "banda_sup": prev + 1.96 * sigma_sem_abril})
    util.salvar_tabela(tab_prev, "q12d_previsao_2026")
    rd = {"indices_todos": resumo(al_t, mod_t), "indices_sem_t28": resumo(al_s, mod_s),
          "sigma_sem_abril": sigma_sem_abril, "previsao_2026": tab_prev,
          "previsao_total_2026": float(prev.sum()),
          "banda_total_2026_aprox_independente": [float(prev.sum() - 1.96 * sigma_sem_abril * np.sqrt(12)),
                                                  float(prev.sum() + 1.96 * sigma_sem_abril * np.sqrt(12))],
          "decisao_do_grupo": ("previsão com índices sem abril/2025 e banda ±1,96·σ, com σ sem abril, "
                               "para lidar com a campanha (não exigido pelo enunciado)")}

    figuras(suav, tab_idx, tab_acf, y, mod_s, tab_prev, s["mes_ref"])
    res = {"a": ra, "b": rb, "c": rc, "d": rd}
    util.registrar("q12", res)
    print(f"   Q12: α = {ra['alpha_ses']:.3f}; previsão 2026 = {rd['previsao_total_2026']:.0f}; "
          f"abril/2025 a {rd['indices_sem_t28']['z_t28_sigma_sem_o_mes']:.1f}σ (σ sem o mês); "
          f"alarmes {rd['indices_sem_t28']['alarmes_sigma_sem_o_mes']}")
    return res


def figuras(suav, tab_idx, tab_acf, y, mod, tab_prev, mes_ref) -> None:
    import matplotlib.pyplot as plt

    x = np.arange(1, len(y) + 1)
    rot = [r if i % 3 == 0 else "" for i, r in enumerate(mes_ref)]
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(x, suav["n_ataques"], "o-", ms=3, label="n_ataques", color="0.3")
    ax.plot(x, suav["mm3"], label="MM 3 meses")
    ax.plot(x, suav["mm12"], label="MM 12 meses")
    ax.plot(x, suav["ses"], "--", label="Suavização exponencial")
    ax.annotate("abr/2025\n(campanha)", (T_CAMPANHA, y.iloc[T_CAMPANHA - 1]), xytext=(T_CAMPANHA - 7, y.max()),
                arrowprops={"arrowstyle": "->"}, fontsize=8)
    ax.set_xticks(x, rot, rotation=45, fontsize=7)
    ax.set_ylabel("Ataques no mês")
    ax.set_title("Q12-a — Série mensal de ataques da ANDI")
    ax.legend(fontsize=8)
    util.salvar_figura(fig, "q12a_serie_suavizacao")

    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    k = np.arange(12)
    ax[0].bar(k - 0.27, tab_idx["S_m_programado"], 0.27, label="S_m programado")
    ax[0].bar(k, tab_idx["indice_todos_meses"], 0.27, label="Índice (todos os meses)")
    ax[0].bar(k + 0.27, tab_idx["indice_sem_t28"], 0.27, label="Índice (sem t = 28)")
    ax[0].set_xticks(k, MESES, fontsize=8)
    ax[0].set_ylim(0.6, 1.5)
    ax[0].axhline(1, color="0.5", lw=0.8)
    ax[0].legend(fontsize=7)
    ax[0].set_title("Q12-b — Índices sazonais multiplicativos")
    ax[1].bar(tab_acf["defasagem"], tab_acf["acf"], width=0.4)
    f = tab_acf["faixa_95"].iloc[0]
    ax[1].axhline(f, ls="--", color="#c0392b", lw=1)
    ax[1].axhline(-f, ls="--", color="#c0392b", lw=1)
    ax[1].set_xlabel("Defasagem (meses)")
    ax[1].set_title("Q12-c — ACF de n_ataques (±1,96/√36)")
    util.salvar_figura(fig, "q12bc_indices_acf")

    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(x, y, "o-", ms=3, color="0.3", label="Observado")
    ax.plot(x, mod["ajustado"], color="#1f77b4", label="Tendência × índice (sem t = 28)")
    ax.plot(tab_prev["t"], tab_prev["previsao"], color="#2ca02c", label="Previsão 2026")
    ax.fill_between(tab_prev["t"], tab_prev["banda_inf"], tab_prev["banda_sup"], color="#2ca02c", alpha=0.2,
                    label="±1,96·σ (σ sem abril/2025)")
    ax.scatter([T_CAMPANHA], [y.iloc[T_CAMPANHA - 1]], color="#c0392b", zorder=4, label="Alarme 3σ (abr/2025)")
    ax.set_xlabel("t (mês; 1 = jan/2023)")
    ax.set_ylabel("Ataques no mês")
    ax.set_title("Q12-d — Modelo de tendência com sazonalidade e previsão de 2026")
    ax.legend(fontsize=7, loc="upper left")
    util.salvar_figura(fig, "q12d_previsao")
