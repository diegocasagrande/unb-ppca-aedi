"""Questão 8 — Testes de hipóteses e backtesting (cap. 7).

Cada teste segue o roteiro de seis passos da Seção 7.4.
ESCOLHA DO GRUPO (Q8-d): um único VaR 95% agrupado para todas as unidades, estimado nas
576 unidades-mês de 2023–2024, em vez de um VaR por unidade.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats

from src import util

MU0_SOC = 4.0          # promessa contratual do SOC (h)
P0_META = 0.40         # meta institucional de materialização
P_VAR = 0.05           # probabilidade de exceção do VaR 95%


def _seis_passos(h0, ha, estatistica, alfa_tipo, regra, calculo, decisao, conclusao) -> dict:
    return {"passo1_hipoteses": f"H0: {h0}; Ha: {ha}", "passo2_estatistica": estatistica,
            "passo3_alfa_e_tipo": alfa_tipo, "passo4_regra_decisao": regra,
            "passo5_calculo": calculo, "passo6_decisao_conclusao": f"{decisao} {conclusao}"}


def teste_t_unilateral(x: np.ndarray, mu0: float, rotulo: str) -> dict:
    n = len(x)
    m, s = x.mean(), x.std(ddof=1)
    t = (m - mu0) / (s / math.sqrt(n))
    tc = stats.t.ppf(1 - util.ALFA, n - 1)
    p = stats.t.sf(t, n - 1)
    rej = t > tc
    return {"recorte": rotulo, "n": n, "media": m, "dp": s, "t": t, "gl": n - 1, "t_critico": tc,
            "p_valor": p, "rejeita_h0": bool(rej),
            "seis_passos": _seis_passos(
                f"μ ≤ {mu0} h", f"μ > {mu0} h (o SOC descumpre o contrato)",
                "t de Student para uma média, σ desconhecido: t = (x̄ − μ0)/(s/√n)",
                "α = 5%, unilateral à direita",
                f"rejeitar H0 se t > t(0,05; {n - 1}) = {util.fmt(tc, 3)}",
                f"x̄ = {util.fmt(m, 3)} h, s = {util.fmt(s, 3)}, n = {n}: t = {util.fmt(t, 3)}, p = {util.fmt(p, 4)}",
                "Rejeita-se H0." if rej else "Não se rejeita H0.",
                ("Há evidência de que o tempo médio de detecção excede 4 h." if rej else
                 "Não há evidência de que o tempo médio de detecção exceda 4 h."))}


def q8a(b: dict) -> dict:
    at = b["ataques"].merge(b["unidades"][["unidade", "soc"]], on="unidade")
    soc = at[at["soc"] == 1]
    return {"todos": teste_t_unilateral(soc["tempo_deteccao_h"].to_numpy(), MU0_SOC, "todos os ataques em unidades com SOC"),
            "expediente": teste_t_unilateral(soc.loc[soc["fora_expediente"] == 0, "tempo_deteccao_h"].to_numpy(),
                                             MU0_SOC, "só ataques no expediente (fora=0)"),
            "media_programada_incondicional_soc": MU0_SOC * 1.175,
            "prop_fora_expediente_soc": soc["fora_expediente"].mean()}


def q8b(b: dict) -> dict:
    y = b["ataques"]["materializou"].to_numpy()
    n, p = len(y), y.mean()
    ep0 = math.sqrt(P0_META * (1 - P0_META) / n)
    z = (p - P0_META) / ep0
    zc = stats.norm.ppf(1 - util.ALFA)
    pv = stats.norm.sf(z)
    rej = z > zc
    return {"n": n, "p_hat": p, "ep_sob_h0": ep0, "z": z, "z_critico": zc, "p_valor": pv, "rejeita_h0": bool(rej),
            "seis_passos": _seis_passos(
                "p ≤ 0,40", "p > 0,40 (a meta é descumprida)",
                "Z para proporção com erro padrão sob H0: Z = (p̂ − p0)/√(p0(1−p0)/n)",
                "α = 5%, unilateral à direita",
                f"rejeitar H0 se Z > {util.fmt(zc, 3)}",
                f"p̂ = {util.fmt(p, 4)}, n = {n}: Z = {util.fmt(z, 3)}, p = {util.fmt(pv, 4)}",
                "Rejeita-se H0." if rej else "Não se rejeita H0.",
                ("A taxa de materialização excede a meta de 40%." if rej else
                 "Não há evidência de que a taxa exceda a meta de 40%."))}


Q8C = {
    "erro_tipo_I": ("Concluir que o SOC descumpre o contrato (μ > 4 h) quando, na verdade, cumpre. "
                    "Consequência: glosa, renegociação ou troca de fornecedor sem motivo, com custo "
                    "administrativo e desgaste contratual."),
    "erro_tipo_II": ("Não detectar que o SOC descumpre o contrato (μ > 4 h) quando, de fato, descumpre. "
                     "Consequência: detecção mais lenta tolerada, mais ataques viram perda (logística da A4) e "
                     "cada perda fica maior (cerca de 2% por hora, A5)."),
    "mais_caro": ("Para a ANDI, o erro Tipo II tende a ser mais caro: horas a mais de detecção se convertem "
                  "em perdas recorrentes e na cauda (ransomware), enquanto o Tipo I custa uma renegociação. "
                  "Isso justificaria aceitar α maior para ganhar poder."),
}


def _grade_perda_mensal(b: dict) -> pd.DataFrame:
    pe = b["perdas"].copy()
    d = pd.to_datetime(pe["data"])
    pe["ano"], pe["mes"] = d.dt.year, d.dt.month
    grade = pd.MultiIndex.from_product([b["unidades"]["unidade"], [2023, 2024, 2025], range(1, 13)],
                                       names=["unidade", "ano", "mes"])
    s = pe.groupby(["unidade", "ano", "mes"])["perda_rs"].sum().reindex(grade, fill_value=0.0)
    return s.rename("perda_mensal").reset_index()


def kupiec(n: int, x: int, p: float) -> dict:
    ph = x / n
    ll0 = (n - x) * math.log(1 - p) + x * math.log(p)
    ll1 = (n - x) * math.log(1 - ph) + (x * math.log(ph) if x > 0 else 0.0)
    lr = -2 * (ll0 - ll1)
    pv = stats.chi2.sf(lr, 1)
    return {"T": n, "N_excecoes": x, "esperado": n * p, "taxa_observada": ph, "LR_POF": lr,
            "chi2_critico_5pct": stats.chi2.ppf(0.95, 1), "p_valor": pv, "rejeita_h0": bool(pv < util.ALFA)}


def q8d(b: dict) -> tuple[pd.DataFrame, dict]:
    g = _grade_perda_mensal(b)
    treino = g[g["ano"] <= 2024]
    teste = g[g["ano"] == 2025].copy()
    var95 = float(np.percentile(treino["perda_mensal"], 95))
    teste["excecao"] = teste["perda_mensal"] > var95
    k = kupiec(len(teste), int(teste["excecao"].sum()), P_VAR)
    por_mes = teste.groupby("mes").agg(excecoes=("excecao", "sum"), unidades=("excecao", "size")).reset_index()
    por_mes["esperado"] = por_mes["unidades"] * P_VAR
    exc_u = teste.groupby("unidade")["excecao"].sum()
    max_exc_u = int(exc_u.max())
    taxa_treino = float((treino["perda_mensal"] > var95).mean())
    k["seis_passos"] = _seis_passos(
        "a proporção de exceções é 5% (VaR 95% bem calibrado)", "a proporção difere de 5%",
        "razão de verossimilhança de Kupiec (POF), χ² com 1 gl sob H0",
        "α = 5% (teste da cobertura incondicional)",
        f"rejeitar H0 se LR > χ²(0,05; 1) = {util.fmt(k['chi2_critico_5pct'], 2)}",
        f"T = {k['T']}, N = {k['N_excecoes']} (esperado {util.fmt(k['esperado'], 1)}): LR = {util.fmt(k['LR_POF'], 3)}, "
        f"p = {util.fmt(k['p_valor'], 4)}",
        "Rejeita-se H0." if k["rejeita_h0"] else "Não se rejeita H0.",
        ("O VaR estimado em 2023–2024 subestima o risco de 2025." if k["rejeita_h0"] else
         "A cobertura do VaR em 2025 é compatível com 5%."))
    res = {"escolha_do_grupo": ("VaR 95% único e agrupado para as 24 unidades, estimado com np.percentile "
                                "(interpolação linear) nas 576 unidades-mês de 2023–2024, em vez de um VaR por unidade."),
           "var95_unidade_mes": var95, "n_treino": len(treino), "n_teste": len(teste),
           "unidades_mes_com_perda_zero_treino": int((treino["perda_mensal"] == 0).sum()),
           "taxa_excecoes_treino": taxa_treino, "kupiec": k,
           "excecoes_abril_2025": int(por_mes.loc[por_mes["mes"] == 4, "excecoes"].iloc[0]),
           "n_unidades_zero_excecoes_2025": int((exc_u == 0).sum()),
           "max_excecoes_unidade_2025": max_exc_u,
           "n_unidades_max_excecoes_2025": int((exc_u == max_exc_u).sum()),
           "nota": ("Kupiec avalia só a cobertura incondicional (proporção agregada de exceções), não a independência "
                    "nem o agrupamento no tempo; além disso, o VaR único agrupado induz probabilidades de exceção "
                    "heterogêneas entre unidades (unidades mais expostas ou sem SOC violam o limite comum com mais frequência "
                    "que os 5% homogêneos supostos na binomial de Kupiec).")}
    return por_mes, res


def figura_q8d(por_mes: pd.DataFrame, var95: float) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 3.8))
    cores = ["#c0392b" if m == 4 else "#1f77b4" for m in por_mes["mes"]]
    ax.bar(por_mes["mes"], por_mes["excecoes"], color=cores)
    ax.axhline(por_mes["esperado"].iloc[0], color="0.3", ls="--", lw=1, label="Esperado por mês (24 × 5%)")
    ax.set_xticks(range(1, 13), ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"])
    ax.set_ylabel("Exceções (unidades no mês)")
    ax.set_title(f"Q8-d — Exceções ao VaR 95% agrupado (R$ {util.fmt(var95, 0)}) em 2025; abril em destaque")
    ax.legend(fontsize=8)
    util.salvar_figura(fig, "q08d_excecoes_2025")


def executar(**_kw) -> dict:
    b = util.carregar()
    ra, rb = q8a(b), q8b(b)
    por_mes, rd = q8d(b)
    util.salvar_tabela(por_mes, "q08d_excecoes_por_mes_2025")
    figura_q8d(por_mes, rd["var95_unidade_mes"])
    res = {"a": ra, "b": rb, "c": Q8C, "d": rd}
    util.registrar("q08", res)
    k = rd["kupiec"]
    print(f"   Q8: t = {ra['todos']['t']:.2f} (p = {ra['todos']['p_valor']:.2g}); Z = {rb['z']:.2f}; "
          f"VaR {util.fmt(rd['var95_unidade_mes'], 0)}; {k['N_excecoes']} exceções × {k['esperado']:.1f}; "
          f"LR = {k['LR_POF']:.2f} (p = {k['p_valor']:.3f})")
    return res
