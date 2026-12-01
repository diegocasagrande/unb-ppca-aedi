"""Questão 14 — SMC de risco e decisão (cap. 12, Seção 12.7).

Itens (a)–(f) usam SÓ o que foi estimado na Parte B:
  • frequência: regressão múltipla da Q11 (m11), trimestres 13–16;
  • materialização: logística da Q13 (m13, ajustada no treino 2023–2024);
  • severidade: Lognormal por tipo estimada em perdas.csv (μ_k, σ_k) e β_tempo da
    regressão ln(perda) ~ tempo + C(tipo) (Q10-d), usado no efeito do SOC na severidade.
Os parâmetros verdadeiros do gerador entram apenas no item (g) (erro de modelo).

Fluxos aleatórios próprios (nunca o do gerador das bases):
  (b)–(e) default_rng([202604, 14]); (f) default_rng([202604, 141]); (g) default_rng([202604, 142]).

Thinning (Q14-a): se os ataques da unidade u seguem Poisson(λ_u) e cada um vira perda,
independentemente, com probabilidade p_u e é do tipo k com probabilidade w_(u,k), então as
perdas do tipo k na unidade u são Poisson(λ_u·p_u·w_(u,k)), e a soma em u de Poissons
independentes é Poisson(Λ_k = Σ_u λ_u·p_u·w_(u,k)). É uma APROXIMAÇÃO por unidade e tipo:
p_u e w_(u,k) são médias sobre os ataques observados, não uma amostragem conjunta exata de
(tipo, cvss, tempo, fora) por ataque; a heterogeneidade dentro da unidade é resumida pela média.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from src import util
from src import q11_regressao_multipla as q11
from src import q13_classificacao as q13

N_REPLICAS = 100_000
LOTE = 5_000
CUSTO_PACOTE = 8_000_000.0
LIMIAR_RELEVANTE = 30_000_000.0
SEMENTE_B = [202604, 14]
SEMENTE_F = [202604, 141]
SEMENTE_G = [202604, 142]
N_CONVERGENCIA = [1_000, 4_000, 16_000, 64_000, 100_000]
TRIMESTRES_2026 = range(13, 17)
CONTROLES = {"patch": 95.0, "treino": 12.0, "soc": 1}


# ============================================================== (a) MODELAR
def entradas(b: dict) -> dict:
    un = b["unidades"].copy()
    pe = b["perdas"].copy()
    pe["ln_perda"] = np.log(pe["perda_rs"])
    pe["tipo_c"] = pd.Categorical(pe["tipo"], categories=util.TIPOS)
    reg = smf.ols("ln_perda ~ tempo_deteccao_h + C(tipo_c, Treatment(reference='Phishing'))", data=pe).fit()
    beta_tempo = float(reg.params["tempo_deteccao_h"])
    mu = pe.groupby("tipo")["ln_perda"].mean().reindex(util.TIPOS).to_numpy()
    sigma = pe.groupby("tipo")["ln_perda"].std(ddof=1).reindex(util.TIPOS).to_numpy()

    at = q13.base_ataques(b)
    theta_soc = float(at.loc[at["soc"] == 1, "tempo_deteccao_h"].mean())
    theta_sem = float(at.loc[at["soc"] == 0, "tempo_deteccao_h"].mean())

    m11 = q11.ajustar(b["painel_trimestral"])
    m13 = q13.ajustar(at[at["ano"] <= 2024])

    def cenario(perfil: pd.DataFrame, ataques: pd.DataFrame) -> dict:
        lam = sum(np.clip(m11.predict(perfil.assign(trimestre=q)).to_numpy(), 0, None) for q in TRIMESTRES_2026)
        a = ataques.assign(p=m13.predict(ataques).to_numpy())
        p_u = a.groupby("unidade")["p"].mean().reindex(perfil["unidade"]).to_numpy()
        sp = a.pivot_table(index="unidade", columns="tipo", values="p", aggfunc="sum", fill_value=0.0)
        sp = sp.reindex(index=perfil["unidade"], columns=util.TIPOS, fill_value=0.0)
        w = (sp.T / sp.sum(axis=1)).T.to_numpy()
        Lam = (lam[:, None] * p_u[:, None] * w).sum(axis=0)
        t_k = (a.assign(pt=a["p"] * a["tempo_deteccao_h"]).groupby("tipo")[["pt", "p"]].sum()
               .reindex(util.TIPOS))
        return {"lambda_u": lam, "p_u": p_u, "w": w, "Lambda_k": Lam,
                "tempo_medio_ponderado_p_k": (t_k["pt"] / t_k["p"]).to_numpy(),
                "ataques_ano": float(lam.sum()), "perdas_ano": float((lam * p_u).sum())}

    atual = cenario(un, at)
    un_c = un.assign(**CONTROLES)
    at_c = at.copy()
    sem_soc = at_c["soc"] == 0
    at_c.loc[sem_soc, "tempo_deteccao_h"] = at_c.loc[sem_soc, "tempo_deteccao_h"] * theta_soc / theta_sem
    at_c["soc"] = 1
    at_c["treino"] = CONTROLES["treino"]
    ctrl = cenario(un_c, at_c)
    mu_c = mu + beta_tempo * (ctrl["tempo_medio_ponderado_p_k"] - atual["tempo_medio_ponderado_p_k"])
    atual.update(mu=mu, sigma=sigma)
    ctrl.update(mu=mu_c, sigma=sigma)
    return {"beta_tempo": beta_tempo, "theta_soc_hat": theta_soc, "theta_sem_soc_hat": theta_sem,
            "atual": atual, "controles": ctrl, "m11": m11, "m13": m13, "unidades": un}


# ============================================================== (b) SORTEAR + CALCULAR
def simular(cenarios: list[dict], n: int, semente, mult_sigma: float = 1.0, mult_lambda: float = 1.0) -> np.ndarray:
    """Perda anual por réplica, com números aleatórios comuns entre os cenários.

    Retorna matriz (n_cenarios, n). Em cada lote: U = rng.random((r, 6)) e, para k = 0..5,
    Z_k = rng.standard_normal((r, M_k)). N_k = poisson.ppf(U[:, k], Λ_k) limitado a M_k.
    """
    rng = np.random.default_rng(semente)
    Lam = [c["Lambda_k"] * mult_lambda for c in cenarios]
    lam_max = np.max(np.vstack(Lam), axis=0)
    M = (stats.poisson.ppf(1 - 1e-10, lam_max) + 1).astype(int)
    out = np.zeros((len(cenarios), n))
    feito = 0
    while feito < n:
        r = min(LOTE, n - feito)
        U = rng.random((r, 6))
        Z = [rng.standard_normal((r, M[k])) for k in range(6)]
        for j, c in enumerate(cenarios):
            tot = np.zeros(r)
            for k in range(6):
                N = np.clip(stats.poisson.ppf(U[:, k], Lam[j][k]), 0, M[k]).astype(int)
                sev = np.exp(c["mu"][k] + c["sigma"][k] * mult_sigma * Z[k])
                mask = np.arange(M[k])[None, :] < N[:, None]
                tot += (sev * mask).sum(axis=1)
            out[j, feito:feito + r] = tot
        feito += r
    return out


# ============================================================== ANALISAR
def metricas(x: np.ndarray) -> dict:
    v95, v99 = np.quantile(x, 0.95), np.quantile(x, 0.99)
    return {"n": len(x), "media": x.mean(), "mediana": np.median(x), "desvio": x.std(ddof=1),
            "var95": v95, "var99": v99, "cvar95": x[x >= v95].mean(),
            "p_maior_30mi": (x > LIMIAR_RELEVANTE).mean(), "ep_media": x.std(ddof=1) / math.sqrt(len(x))}


def figura_hist(x: np.ndarray, m: dict) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.hist(x / 1e6, bins=120, density=True, color="#1f77b4", alpha=0.75)
    for chave, rot, cor, ls in [("media", "Média", "black", "-"), ("var95", "VaR 95%", "#e67e22", "--"),
                                ("var99", "VaR 99%", "#c0392b", "--"), ("cvar95", "CVaR 95%", "#8e44ad", ":")]:
        ax.axvline(m[chave] / 1e6, color=cor, ls=ls, lw=1.3, label=f"{rot}: R$ {util.fmt(m[chave] / 1e6, 2)} mi")
    ax.set_xlabel("Perda anual 2026 (R$ milhões)")
    ax.set_ylabel("Densidade")
    ax.set_title(f"Q14-b — Distribuição simulada da perda anual (cenário atual, {util.fmt(len(x), 0)} réplicas)")
    ax.legend(fontsize=8)
    util.salvar_figura(fig, "q14b_histograma_perda_anual")


def figura_comparacao(xa, xc) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 4.5))
    bins = np.linspace(0, max(np.quantile(xa, 0.999), np.quantile(xc, 0.999)) / 1e6, 150)
    ax.hist(xa / 1e6, bins=bins, density=True, alpha=0.6, label="Atual")
    ax.hist(xc / 1e6, bins=bins, density=True, alpha=0.6, color="#2ca02c", label="Com controles")
    ax.set_xlabel("Perda anual 2026 (R$ milhões)")
    ax.set_ylabel("Densidade")
    ax.set_title("Q14-d — Atual × com controles (mesmos números aleatórios)")
    ax.legend()
    util.salvar_figura(fig, "q14d_atual_vs_controles")


def figura_convergencia(tab: pd.DataFrame) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].errorbar(tab["n"], tab["media"] / 1e6, yerr=1.96 * tab["ep_media"] / 1e6, fmt="o-", capsize=3)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("n (réplicas)")
    ax[0].set_ylabel("Perda média (R$ mi) ± 1,96·EP")
    ax[1].plot(tab["n"], tab["var95"] / 1e6, "o-", color="#e67e22")
    ax[1].set_xscale("log")
    ax[1].set_xlabel("n (réplicas)")
    ax[1].set_ylabel("VaR 95% (R$ mi)")
    fig.suptitle("Q14-c — Convergência (prefixos da mesma sequência)")
    util.salvar_figura(fig, "q14c_convergencia")


def figura_tornado(tab: pd.DataFrame, base: float) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 3.5))
    for i, par in enumerate(["σ da Lognormal (±20%)", "Frequência Λ (±10%)"]):
        sub = tab[tab["parametro"] == par]
        lo, hi = sub["beneficio_liquido"].min(), sub["beneficio_liquido"].max()
        ax.barh(i, (hi - lo) / 1e6, left=lo / 1e6, color="#1f77b4", alpha=0.7)
        for _, r in sub.iterrows():
            ax.text(r["beneficio_liquido"] / 1e6, i + 0.3, r["variacao"], ha="center", fontsize=8)
    ax.axvline(base / 1e6, color="black", lw=1, label=f"Base: R$ {util.fmt(base / 1e6, 2)} mi")
    ax.axvline(0, color="#c0392b", ls="--", lw=1, label="Benefício líquido = 0")
    ax.set_yticks([0, 1], ["σ da Lognormal (±20%)", "Frequência Λ (±10%)"])
    ax.set_xlabel("Benefício líquido médio do pacote (R$ milhões/ano)")
    ax.set_title("Q14-f — Tornado do benefício líquido (50.000 réplicas)")
    ax.legend(fontsize=8)
    util.salvar_figura(fig, "q14f_tornado")


# ============================================================== (g) gerador verdadeiro
def gerador_verdadeiro_2026(unidades: pd.DataFrame, n_anos: int = 10_000) -> dict:
    from src import gerador as g

    rng = np.random.default_rng(SEMENTE_G)
    soc = unidades["soc"].to_numpy()
    treino = unidades["treino"].to_numpy()
    cum = np.cumsum(g.P_TIPO)
    perda_ano = np.zeros(n_anos)
    n_at_ano = np.zeros(n_anos)
    n_pe_ano = np.zeros(n_anos)
    for t in range(37, 49):
        lam = g.lambda_mensal(unidades, t, campanha=False)
        N = rng.poisson(lam, size=(n_anos, len(unidades)))
        flat = N.ravel()                                   # ordem: ano → unidade
        ano_idx = np.repeat(np.repeat(np.arange(n_anos), len(unidades)), flat)
        uni_idx = np.repeat(np.tile(np.arange(len(unidades)), n_anos), flat)
        n = flat.sum()
        tipo = np.minimum(np.searchsorted(cum, rng.random(n), side="right"), 5)
        fora = (rng.random(n) < g.P_FORA).astype(int)
        par = g.CVSS_TRI[tipo]
        cvss = np.round(rng.triangular(par[:, 0], par[:, 1], par[:, 2]), 1)
        theta = np.where(soc[uni_idx] == 1, g.THETA_SOC, g.THETA_SEM_SOC)
        tempo = rng.exponential(theta) * np.where(fora == 1, g.FATOR_FORA, 1.0)
        bl = g.BETA_LOGIT
        z = (bl["const"] + bl["cvss"] * cvss + bl["tempo"] * tempo + bl["soc"] * soc[uni_idx]
             + bl["treino"] * treino[uni_idx] + bl["fora"] * fora)
        mat = rng.random(n) < 1 / (1 + np.exp(-z))
        eps = rng.normal(0.0, g.SIGMA_EPS, n)
        perda = np.exp(np.log(g.MEDIANA_TIPO[tipo]) + g.BETA_TEMPO_PERDA * tempo + eps) * mat
        perda_ano += np.bincount(ano_idx, weights=perda, minlength=n_anos)
        n_at_ano += np.bincount(ano_idx, minlength=n_anos)
        n_pe_ano += np.bincount(ano_idx, weights=mat, minlength=n_anos)
    return {"perda": perda_ano, "n_ataques": n_at_ano, "n_perdas": n_pe_ano}


# ============================================================== execução
def executar(**_kw) -> dict:
    b = util.carregar()
    e = entradas(b)
    A, C = e["atual"], e["controles"]

    tab_a = pd.DataFrame({"tipo": util.TIPOS, "mu_k": A["mu"], "sigma_k": A["sigma"], "mu_k_controles": C["mu"],
                          "tempo_pond_p_atual": A["tempo_medio_ponderado_p_k"],
                          "tempo_pond_p_controles": C["tempo_medio_ponderado_p_k"],
                          "Lambda_k_atual": A["Lambda_k"], "Lambda_k_controles": C["Lambda_k"],
                          "media_lognormal_atual": np.exp(A["mu"] + A["sigma"] ** 2 / 2),
                          "media_lognormal_controles": np.exp(C["mu"] + C["sigma"] ** 2 / 2)})
    util.salvar_tabela(tab_a, "q14a_entradas_por_tipo")
    un = e["unidades"]
    tab_u = pd.DataFrame({"unidade": un["unidade"], "soc": un["soc"], "lambda_u_atual": A["lambda_u"],
                          "p_u_atual": A["p_u"], "lambda_u_controles": C["lambda_u"], "p_u_controles": C["p_u"]})
    util.salvar_tabela(tab_u, "q14a_entradas_por_unidade")
    perda_esp = lambda c: float((c["Lambda_k"] * np.exp(c["mu"] + c["sigma"] ** 2 / 2)).sum())
    ra = {"beta_tempo": e["beta_tempo"], "theta_soc_hat": e["theta_soc_hat"], "theta_sem_soc_hat": e["theta_sem_soc_hat"],
          "fator_tempo_soc": e["theta_soc_hat"] / e["theta_sem_soc_hat"],
          "ataques_ano_atual": A["ataques_ano"], "perdas_ano_atual": A["perdas_ano"],
          "ataques_ano_controles": C["ataques_ano"], "perdas_ano_controles": C["perdas_ano"],
          "perda_esperada_analitica_atual": perda_esp(A), "perda_esperada_analitica_controles": perda_esp(C),
          "por_tipo": tab_a, "por_unidade": tab_u,
          "nota": ("thinning λ·p da Poisson; aproximação por unidade e tipo (médias de p e pesos por p), "
                   "não amostragem conjunta exata dos atributos de cada ataque")}

    # b) simulação principal (CRN entre os cenários)
    sim = simular([A, C], N_REPLICAS, SEMENTE_B)
    xa, xc = sim[0], sim[1]
    ma, mc = metricas(xa), metricas(xc)
    figura_hist(xa, ma)
    rb = {"semente": SEMENTE_B, "n": N_REPLICAS, "lote": LOTE, "atual": ma}

    # c) convergência
    conv = pd.DataFrame([{"n": n, **{k: v for k, v in metricas(xa[:n]).items() if k in ("media", "ep_media", "var95")}}
                         for n in N_CONVERGENCIA])
    conv["razao_ep_anterior"] = conv["ep_media"].shift(1) / conv["ep_media"]
    conv["razao_teorica_raiz_n"] = np.sqrt(conv["n"] / conv["n"].shift(1))
    util.salvar_tabela(conv, "q14c_convergencia")
    figura_convergencia(conv)
    rc = {"tabela": conv}

    # d) atual × com controles
    linhas = []
    for chave, rot in [("media", "Perda média anual"), ("mediana", "Mediana"), ("var95", "VaR 95%"),
                       ("var99", "VaR 99%"), ("cvar95", "CVaR 95%"), ("p_maior_30mi", "P(perda > R$ 30 mi)")]:
        linhas.append({"metrica": rot, "atual": ma[chave], "com_controles": mc[chave],
                       "reducao": ma[chave] - mc[chave],
                       "reducao_pct": (ma[chave] - mc[chave]) / ma[chave] if ma[chave] else np.nan})
    tab_d = pd.DataFrame(linhas)
    util.salvar_tabela(tab_d, "q14d_atual_vs_controles")
    figura_comparacao(xa, xc)
    rd = {"tabela": tab_d, "com_controles": mc,
          "incorporacao_soc": ("SOC = 1 entra na regressão (frequência) e na logística (materialização); "
                               "o tempo dos ataques das unidades sem SOC é multiplicado por θ̂_SOC/θ̂_semSOC, "
                               "o que reduz p (logística) e, via β_tempo, desloca μ_k em β_tempo·(t1_k − t0_k)")}

    # e) decisão
    reducao = xa - xc
    v95a = ma["var95"]
    re_ = {"custo_pacote": CUSTO_PACOTE, "reducao_media": float(reducao.mean()),
           "roi": float((reducao.mean() - CUSTO_PACOTE) / CUSTO_PACOTE),
           "p_controles_mais_custo_maior_que_atual": float((xc + CUSTO_PACOTE > xa).mean()),
           "custo_maximo_que_se_paga": float(reducao.mean()),
           "beneficio_medio_5pct_piores_anos": float(reducao[xa >= v95a].mean()),
           "reducao_cvar95": float(ma["cvar95"] - mc["cvar95"]),
           "reducao_minima_replica": float(reducao.min()), "reducao_p01": float(np.quantile(reducao, 0.01))}

    # f) sensibilidade
    sens = []
    for par, var, ms, ml in [("Base", "base", 1.0, 1.0),
                             ("σ da Lognormal (±20%)", "σ × 0,8", 0.8, 1.0), ("σ da Lognormal (±20%)", "σ × 1,2", 1.2, 1.0),
                             ("Frequência Λ (±10%)", "Λ × 0,9", 1.0, 0.9), ("Frequência Λ (±10%)", "Λ × 1,1", 1.0, 1.1)]:
        s = simular([A, C], 50_000, SEMENTE_F, mult_sigma=ms, mult_lambda=ml)
        red = s[0] - s[1]
        sens.append({"parametro": par, "variacao": var, "media_atual": s[0].mean(), "media_controles": s[1].mean(),
                     "reducao_media": red.mean(), "beneficio_liquido": red.mean() - CUSTO_PACOTE,
                     "roi": (red.mean() - CUSTO_PACOTE) / CUSTO_PACOTE,
                     "decisao_investir": bool(red.mean() > CUSTO_PACOTE)})
    tab_f = pd.DataFrame(sens)
    util.salvar_tabela(tab_f, "q14f_sensibilidade")
    figura_tornado(tab_f[tab_f["parametro"] != "Base"], float(tab_f.iloc[0]["beneficio_liquido"]))
    rf = {"semente": SEMENTE_F, "n": 50_000, "tabela": tab_f,
          "beneficio_liquido_min": float(tab_f["beneficio_liquido"].min()),
          "beneficio_liquido_max": float(tab_f["beneficio_liquido"].max()),
          "decisao_muda": bool(tab_f["decisao_investir"].nunique() > 1)}

    # g) erro de modelo
    gv = gerador_verdadeiro_2026(b["unidades"])
    mg = metricas(gv["perda"])
    xa10 = xa[:10_000]
    comp = pd.DataFrame([{"metrica": k, "verdadeiro_gerador": mg[k], "smc_estimada_100k": ma[k],
                          "razao_verdadeiro_sobre_estimado": mg[k] / ma[k] if ma[k] else np.nan}
                         for k in ("media", "mediana", "desvio", "var95", "var99", "cvar95", "p_maior_30mi")])
    util.salvar_tabela(comp, "q14g_verdadeiro_vs_estimado")
    sev_est = perda_esp(A) / A["perdas_ano"]
    sev_ver = gv["perda"].sum() / gv["n_perdas"].sum()
    decomp = {"ataques_ano_verdadeiro": float(gv["n_ataques"].mean()), "ataques_ano_estimado": A["ataques_ano"],
              "p_materializacao_verdadeira": float(gv["n_perdas"].sum() / gv["n_ataques"].sum()),
              "p_materializacao_estimada": A["perdas_ano"] / A["ataques_ano"],
              "perdas_ano_verdadeiro": float(gv["n_perdas"].mean()), "perdas_ano_estimado": A["perdas_ano"],
              "severidade_media_verdadeira": float(sev_ver), "severidade_media_estimada": float(sev_est),
              "desvio_n_perdas_ano_verdadeiro": float(gv["n_perdas"].std(ddof=1)),
              "desvio_n_perdas_ano_poisson_estimado": math.sqrt(A["perdas_ano"])}
    for k in ("ataques_ano", "perdas_ano", "severidade_media"):
        decomp[f"razao_{k}"] = decomp[f"{k}_verdadeiro" if k != "severidade_media" else "severidade_media_verdadeira"] / \
                               decomp[f"{k}_estimado" if k != "severidade_media" else "severidade_media_estimada"]
    decomp["razao_p_materializacao"] = decomp["p_materializacao_verdadeira"] / decomp["p_materializacao_estimada"]
    figura_erro_modelo(gv["perda"], xa10)
    rg = {"semente": SEMENTE_G, "n_anos": 10_000, "verdadeiro": mg, "comparacao": comp, "decomposicao": decomp,
          "desvio_verdadeiro_sobre_estimado_menos_1": mg["desvio"] / ma["desvio"] - 1,
          "desvio_estimado_abaixo_do_verdadeiro_frac": 1 - ma["desvio"] / mg["desvio"],
          "smc_estimada_primeiros_10k": metricas(xa10)}

    res = {"a": ra, "b": rb, "c": rc, "d": rd, "e": re_, "f": rf, "g": rg}
    util.registrar("q14", res)
    print(f"   Q14: {A['ataques_ano']:.0f} ataques e {A['perdas_ano']:.0f} perdas/ano; média {util.fmt(ma['media'] / 1e6, 2)} mi; "
          f"VaR95 {util.fmt(ma['var95'] / 1e6, 2)}; VaR99 {util.fmt(ma['var99'] / 1e6, 2)}; CVaR95 {util.fmt(ma['cvar95'] / 1e6, 2)}; "
          f"P(>30mi) {ma['p_maior_30mi']:.3f}; controles {util.fmt(mc['media'] / 1e6, 2)} mi; ROI {re_['roi']:.0%}; "
          f"P(pior) {re_['p_controles_mais_custo_maior_que_atual']:.3f}; sens [{util.fmt(rf['beneficio_liquido_min'] / 1e6, 1)}; "
          f"{util.fmt(rf['beneficio_liquido_max'] / 1e6, 1)}] mi; verdadeiro {util.fmt(mg['media'] / 1e6, 2)} mi, "
          f"desvio verdadeiro {rg['desvio_verdadeiro_sobre_estimado_menos_1']:+.1%} sobre o estimado (estimado {rg['desvio_estimado_abaixo_do_verdadeiro_frac']:.1%} abaixo do verdadeiro)")
    return res


def figura_erro_modelo(xv, xe) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 4.5))
    bins = np.linspace(min(xv.min(), xe.min()) / 1e6, max(xv.max(), xe.max()) / 1e6, 100)
    ax.hist(xe / 1e6, bins=bins, density=True, alpha=0.55, label="SMC com modelos estimados (10.000 primeiras)")
    ax.hist(xv / 1e6, bins=bins, density=True, alpha=0.55, color="#c0392b", label="Gerador verdadeiro (10.000 anos)")
    ax.set_xlabel("Perda anual 2026 (R$ milhões)")
    ax.set_ylabel("Densidade")
    ax.set_title("Q14-g — Erro de modelo: distribuição verdadeira × estimada")
    ax.legend(fontsize=8)
    util.salvar_figura(fig, "q14g_erro_modelo")
