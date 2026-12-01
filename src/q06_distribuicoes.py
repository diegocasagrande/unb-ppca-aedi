"""Questão 6 — Distribuições (cap. 4 e 5).

Em cada item fica explícito o que é EMPÍRICO (observado nas bases) e o que é
PROGRAMADO (parâmetro do gerador, só para comparação).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src import util

THETA_SOC_PROGRAMADO = 4.0     # Etapa A3 (programado)
LIMIAR_HORAS = 8.0


def _contagens_unidade_mes(b: dict) -> pd.DataFrame:
    """Grade 24 × 36 com as contagens EMPÍRICAS de ataques.csv (zeros incluídos)."""
    at = b["ataques"]
    meses = [(a, m) for a in (2023, 2024, 2025) for m in range(1, 13)]
    grade = pd.MultiIndex.from_tuples([(u, a, m) for u in b["unidades"]["unidade"] for a, m in meses],
                                      names=["unidade", "ano", "mes"])
    n = at.groupby(["unidade", "ano", "mes"]).size().reindex(grade, fill_value=0).rename("n")
    return n.reset_index().merge(b["unidades"][["unidade", "soc"]], on="unidade")


def unidade_sem_soc_mediana(g: pd.DataFrame) -> int:
    """Mesma regra da Q2-b: sem SOC, média observada mediana (ordem crescente, posição len//2)."""
    medias = g[g["soc"] == 0].groupby("unidade")["n"].mean().sort_values(kind="mergesort")
    return int(medias.index[len(medias) // 2])


def q6a(b: dict) -> tuple[pd.DataFrame, dict]:
    g = _contagens_unidade_mes(b)
    u = unidade_sem_soc_mediana(g)
    n = g.loc[g["unidade"] == u, "n"].to_numpy()
    lam_hat = n.mean()                                   # EMPÍRICO: média das 36 contagens
    p_teo = 1 - stats.poisson.cdf(5, lam_hat)            # Poisson com λ̂ estimado
    p_emp = (n >= 6).mean()                              # frequência empírica
    kmax = max(int(n.max()), 12)
    ks = np.arange(0, kmax + 1)
    dist = pd.DataFrame({"k": ks, "freq_empirica": [(n == k).mean() for k in ks],
                         "poisson_lambda_hat": stats.poisson.pmf(ks, lam_hat)})
    res = {"unidade": u, "n_meses": len(n), "lambda_hat_empirico": lam_hat,
           "p_N_maior_igual_6_poisson": p_teo, "p_N_maior_igual_6_empirica": p_emp,
           "meses_com_N_maior_igual_6": int((n >= 6).sum()),
           "variancia_empirica_ddof1": n.var(ddof=1)}
    return dist, res


def figura_q6a(dist: pd.DataFrame, r: dict) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4))
    w = 0.4
    ax.bar(dist["k"] - w / 2, dist["freq_empirica"], w, label="Frequência empírica (36 meses)")
    ax.bar(dist["k"] + w / 2, dist["poisson_lambda_hat"], w,
           label=f"Poisson(λ̂ = {util.fmt(r['lambda_hat_empirico'], 3)})")
    ax.axvline(5.5, color="#c0392b", ls="--", lw=1)
    ax.text(5.6, ax.get_ylim()[1] * 0.9, f"N ≥ 6: Poisson {util.fmt(r['p_N_maior_igual_6_poisson'], 3)}"
            f" × empírico {util.fmt(r['p_N_maior_igual_6_empirica'], 3)}", fontsize=8, color="#c0392b")
    ax.set_xlabel("Ataques no mês")
    ax.set_ylabel("Probabilidade / frequência relativa")
    ax.set_title(f"Q6-a — Unidade {r['unidade']} (sem SOC): contagem mensal × Poisson")
    ax.legend(fontsize=8)
    util.salvar_figura(fig, "q06a_poisson_unidade")


def q6b(b: dict) -> dict:
    at = b["ataques"].merge(b["unidades"][["unidade", "soc"]], on="unidade")
    t = at.loc[(at["soc"] == 1) & (at["fora_expediente"] == 0), "tempo_deteccao_h"].to_numpy()
    n = len(t)
    p_prog = np.exp(-LIMIAR_HORAS / THETA_SOC_PROGRAMADO)      # PROGRAMADO: θ = 4 h
    theta_hat = t.mean()                                        # EMPÍRICO
    p_est = np.exp(-LIMIAR_HORAS / theta_hat)
    p_obs = (t > LIMIAR_HORAS).mean()                            # EMPÍRICO
    ep = np.sqrt(p_prog * (1 - p_prog) / n)
    z = (p_obs - p_prog) / ep
    return {"n_ataques": n, "theta_programado": THETA_SOC_PROGRAMADO,
            "p_T_maior_8_teorica_theta_programado": p_prog,
            "theta_hat_empirico": theta_hat, "p_T_maior_8_teorica_theta_hat": p_est,
            "p_T_maior_8_observada": p_obs, "ep_sob_programado": ep, "z_obs_vs_programado": z,
            "p_valor_bilateral": 2 * stats.norm.sf(abs(z))}


def q6c(b: dict) -> tuple[dict, dict]:
    pe = b["perdas"]
    res, qq = {}, {}
    for tipo in ["Ransomware", "Phishing"]:
        x = pe.loc[pe["tipo"] == tipo, "perda_rs"].to_numpy(dtype=float)
        lx = np.log(x)
        (osm, osr), (incl, intercep, r) = stats.probplot(lx, dist="norm")
        sw = stats.shapiro(lx)
        z_log = (lx.max() - lx.mean()) / lx.std(ddof=1)
        z_orig = (x.max() - x.mean()) / x.std(ddof=1)
        res[tipo] = {"n": len(x), "media_ln": lx.mean(), "dp_ln_ddof1": lx.std(ddof=1),
                     "qq_r": r, "qq_inclinacao": incl, "qq_intercepto": intercep,
                     "shapiro_W": float(sw.statistic), "shapiro_p": float(sw.pvalue),
                     "shapiro_rejeita_5pct": bool(sw.pvalue < util.ALFA),
                     "perda_maxima": x.max(), "z_max_escala_log": z_log,
                     "z_max_escala_original": z_orig,
                     "p_normal_acima_z_log": float(stats.norm.sf(z_log))}
        qq[tipo] = (osm, osr, incl, intercep)
    return res, qq


def figura_q6c(qq: dict, r: dict) -> None:
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, tipo in zip(axes, ["Ransomware", "Phishing"]):
        osm, osr, incl, intercep = qq[tipo]
        ax.scatter(osm, osr, s=10, alpha=0.7)
        ax.plot(osm, incl * osm + intercep, color="#c0392b", lw=1)
        ax.set_xlabel("Quantis teóricos da Normal")
        ax.set_ylabel("ln(perda) observada")
        rt = r[tipo]
        ax.set_title(f"{tipo} (n = {rt['n']}): r = {util.fmt(rt['qq_r'], 3)}; "
                     f"Shapiro p = {util.fmt(rt['shapiro_p'], 3)}", fontsize=10)
    fig.suptitle("Q6-c — Q-Q de ln(perda) contra a Normal (hipótese Lognormal)")
    util.salvar_figura(fig, "q06c_qq_lnperda")


def executar(**_kw) -> dict:
    b = util.carregar()
    dist, ra = q6a(b)
    util.salvar_tabela(dist, "q06a_distribuicao_unidade")
    figura_q6a(dist, ra)
    rb = q6b(b)
    rc, qq = q6c(b)
    figura_q6c(qq, rc)
    util.salvar_tabela(pd.DataFrame(rc).T.rename_axis("tipo").reset_index(), "q06c_lognormal", index=False)
    res = {"a": ra, "b": rb, "c": rc}
    util.registrar("q06", res)
    print(f"   Q6: unidade {ra['unidade']}: P(N≥6) Poisson {ra['p_N_maior_igual_6_poisson']:.3f} × "
          f"empírico {ra['p_N_maior_igual_6_empirica']:.3f}; P(T>8) programado "
          f"{rb['p_T_maior_8_teorica_theta_programado']:.3f}, observado {rb['p_T_maior_8_observada']:.3f}")
    return res
