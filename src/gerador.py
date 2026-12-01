"""Parte A — Modelo gerador das bases por Simulação de Monte Carlo (Q1-a).

Organização pelos 4 passos da Seção 12.2:
  1. MODELAR  — parâmetros e relações do enunciado (Etapas A1–A5): bloco "PASSO 1".
  2. SORTEAR  — sorteio de cada entrada a partir de U ~ Uniforme[0,1) com um único
                fluxo default_rng(202604), na ordem fixa abaixo: função `gerar`.
  3. CALCULAR — montagem das bases a partir dos sorteios (unidades, ataques, perdas,
                λ programado): fim de `gerar` e `salvar_lambda`.
  4. ANALISAR — verificação do gerador, feita na Questão 2 (src/q02_verificacao.py).

Justificativa das distribuições pela tabela da Seção 12.4 (Q1-c)
  • servicos  ~ Uniforme discreta{10..30}   — incerteza limitada (mín–máx), sem moda conhecida.
  • patch     ~ Triangular(60; 80; 95)       — incerteza limitada, com valor mais provável
                                               conhecido de especialistas (“pouco dado, só faixa
                                               plausível”).
  • treino    ~ Uniforme contínua(0; 12)     — incerteza limitada, só a faixa plausível.
  • soc       ~ Bernoulli(0,40)              — evento dicotômico (tem / não tem SOC).
  • N_{u,t}   ~ Poisson(λ_{u,t})             — frequência de eventos: contagem de ocorrências
                                               por período.
  • dia       ~ Uniforme discreta{1..dias}   — sem informação sobre o dia: todos igualmente
                                               plausíveis.
  • tipo      ~ Categórica (Multinomial, 1 prova) — generalização da Bernoulli para 6 classes.
  • fora      ~ Bernoulli(0,35)              — evento dicotômico.
  • cvss      ~ Triangular por tipo          — grandeza limitada a [0, 10] com faixa e moda
                                               por especialista.
  • tempo     ~ Exponencial(θ)               — tempo até um evento (a detecção).
  • materializou ~ Bernoulli(p_i), p_i logístico — evento dicotômico (vira perda ou não).
  • ε         ~ Normal(0; 0,9²) em ln(perda) — erro simétrico, soma de muitos fatores (TCL);
                                               logo perda = e^(…+ε) é Lognormal.
  • perda     ~ Lognormal                    — severidade em R$: positiva, assimétrica à direita
                                               e de cauda pesada.
Por que a Normal seria um erro grave para a severidade (Seção 12.4): ela é simétrica e
definida em toda a reta, então atribuiria probabilidade a perdas negativas e, por ter
cauda leve, subestimaria drasticamente os incidentes raros e caros (ransomware), que são
justamente os que dominam o risco, o VaR e o CVaR.

Como cada distribuição sai de U ~ Uniforme[0,1) (Q1-b, Seção 12.5)
  • Uniforme discreta{a..b}: a + ⌊U·(b − a + 1)⌋ (inversa da F em degraus).
  • Uniforme contínua(0; L): L·U.
  • Bernoulli(p): 1 se U < p (inversa da F de dois degraus).
  • Categórica: índice k tal que F(k−1) ≤ U < F(k), com F = soma acumulada de P
    (searchsorted).
  • Triangular e Exponencial: F⁻¹(U) escrita pelo grupo em src/inversa.py.
  • Poisson: rng.poisson do numpy. Conceitualmente é a inversa da F em degraus
    (menor k com F(k) ≥ U); o numpy usa inversão para λ pequeno e o algoritmo de
    rejeição PTRS para λ grande, ambos construídos sobre uniformes.
  • Normal: rng.normal do numpy (algoritmo ziggurat sobre uniformes); conceitualmente
    Φ⁻¹(U), que não tem forma fechada.
"""
from __future__ import annotations

import calendar
import math

import numpy as np
import pandas as pd

from src import util
from src.inversa import exponencial_inversa, triangular_inversa

# =====================================================================
# PASSO 1 — MODELAR: parâmetros do gerador (Etapas A1–A5 do enunciado)
# =====================================================================
SEMENTE_PADRAO = 202604
N_UNIDADES = 24
N_MESES = 36
ANO_INICIAL = 2023

# A1 — perfil das unidades
SERVICOS_MIN, SERVICOS_MAX = 10, 30
PATCH_TRI = (60.0, 80.0, 95.0)          # (mín, moda, máx)
TREINO_MAX = 12.0
P_SOC = 0.40

# A2 — frequência
BETA_FREQ = {"const": 8.0, "servicos": 0.50, "patch": -0.08, "treino": -0.20,
             "soc": -1.40, "trimestre": 0.15}
S_M = np.array([0.90, 0.85, 1.10, 1.10, 1.00, 0.95, 0.90, 0.95, 1.00, 1.05, 1.15, 1.05])
T_CAMPANHA, FATOR_CAMPANHA = 28, 1.8     # abril de 2025

# A3 — atributos de cada ataque (ordem dos tipos = util.TIPOS)
P_TIPO = np.array([0.35, 0.20, 0.15, 0.15, 0.10, 0.05])
CVSS_TRI = np.array([(2, 5, 8), (2, 4, 7), (4, 6, 9), (5, 7.5, 10), (3, 5, 8), (6, 8.5, 10)],
                    dtype=float)
P_FORA = 0.35
THETA_SOC, THETA_SEM_SOC = 4.0, 12.0
FATOR_FORA = 1.5

# A4 — materialização (logística)
BETA_LOGIT = {"const": -2.8, "cvss": 0.45, "tempo": 0.06, "soc": -0.80,
              "treino": -0.08, "fora": 0.50}

# A5 — severidade (Lognormal)
MEDIANA_TIPO = np.array([15000, 10000, 30000, 45000, 25000, 150000], dtype=float)
BETA_TEMPO_PERDA = 0.02
SIGMA_EPS = 0.9


def lambda_mensal(unidades: pd.DataFrame, t: int, campanha: bool = True) -> np.ndarray:
    """λ_{u,t} = λtrim(u, q(t)) / 3 · S_m(t) · C_t, vetor das unidades (ordem do DataFrame)."""
    q = math.ceil(t / 3)
    m = (t - 1) % 12 + 1
    b = BETA_FREQ
    lam_trim = (b["const"] + b["servicos"] * unidades["servicos"].to_numpy()
                + b["patch"] * unidades["patch"].to_numpy()
                + b["treino"] * unidades["treino"].to_numpy()
                + b["soc"] * unidades["soc"].to_numpy() + b["trimestre"] * q)
    c_t = FATOR_CAMPANHA if (campanha and t == T_CAMPANHA) else 1.0
    return lam_trim / 3.0 * S_M[m - 1] * c_t


def _logistica(z):
    return 1.0 / (1.0 + np.exp(-z))


# =====================================================================
# PASSO 2 — SORTEAR (e PASSO 3 — CALCULAR, ao montar as tabelas)
# =====================================================================
def gerar(semente: int = SEMENTE_PADRAO) -> dict[str, pd.DataFrame]:
    """Executa as Etapas A1–A5 com um único fluxo default_rng(semente), na ordem fixa.

    Retorna {"unidades", "ataques", "lambda_programado"}. `ataques` traz, por ataque,
    os atributos sorteados, p_i, materializou e perda (NaN se não materializou).
    """
    rng = np.random.default_rng(semente)

    # ---- A1: perfil das 24 unidades (um vetor rng.random(24) por atributo, nesta ordem)
    servicos = SERVICOS_MIN + np.floor(rng.random(N_UNIDADES) * (SERVICOS_MAX - SERVICOS_MIN + 1))
    patch = triangular_inversa(rng.random(N_UNIDADES), *PATCH_TRI)
    treino = rng.random(N_UNIDADES) * TREINO_MAX
    soc = (rng.random(N_UNIDADES) < P_SOC).astype(int)
    unidades = pd.DataFrame({
        "unidade": np.arange(1, N_UNIDADES + 1),
        "servicos": servicos.astype(int),
        "patch": patch,
        "treino": treino,
        "soc": soc,
    })

    cum_p = np.cumsum(P_TIPO)
    blocos, lambdas = [], []
    for t in range(1, N_MESES + 1):
        ano = ANO_INICIAL + (t - 1) // 12
        mes = (t - 1) % 12 + 1
        q = math.ceil(t / 3)
        dias_mes = calendar.monthrange(ano, mes)[1]

        # ---- A2: frequência — Poisson das 24 unidades de uma vez
        lam = lambda_mensal(unidades, t)
        n_ataques = rng.poisson(lam)
        lambdas.append(pd.DataFrame({
            "unidade": unidades["unidade"], "t": t, "ano": ano, "mes": mes,
            "trimestre": q, "lambda": lam, "n_ataques": n_ataques,
        }))

        for i in range(N_UNIDADES):
            n = int(n_ataques[i])
            if n == 0:
                continue
            soc_u, treino_u = int(soc[i]), float(treino[i])

            # ---- A3: atributos de cada ataque (um rng.random(n) por atributo, nesta ordem)
            dia = 1 + np.floor(rng.random(n) * dias_mes).astype(int)
            tipo = np.minimum(np.searchsorted(cum_p, rng.random(n), side="right"), 5)
            fora = (rng.random(n) < P_FORA).astype(int)
            par = CVSS_TRI[tipo]
            cvss = np.round(triangular_inversa(rng.random(n), par[:, 0], par[:, 1], par[:, 2]), 1)
            theta = THETA_SOC if soc_u == 1 else THETA_SEM_SOC
            tempo = exponencial_inversa(rng.random(n), theta) * np.where(fora == 1, FATOR_FORA, 1.0)

            # ---- A4: materialização (logística com cvss arredondado e tempo sem arredondar)
            b = BETA_LOGIT
            z = (b["const"] + b["cvss"] * cvss + b["tempo"] * tempo + b["soc"] * soc_u
                 + b["treino"] * treino_u + b["fora"] * fora)
            p = _logistica(z)
            materializou = (rng.random(n) < p).astype(int)

            # ---- A5: severidade, só para os materializados (na ordem)
            perda = np.full(n, np.nan)
            idx = np.flatnonzero(materializou == 1)
            k = idx.size
            if k > 0:
                eps = rng.normal(0.0, SIGMA_EPS, k)
                perda[idx] = np.exp(np.log(MEDIANA_TIPO[tipo[idx]])
                                    + BETA_TEMPO_PERDA * tempo[idx] + eps)

            # ---- PASSO 3 — CALCULAR: linhas da base de ataques
            blocos.append(pd.DataFrame({
                "unidade": i + 1, "t": t, "ano": ano, "mes": mes, "trimestre": q,
                "dia": dia, "tipo": np.asarray(util.TIPOS, dtype=object)[tipo],
                "fora_expediente": fora, "cvss": cvss, "tempo_deteccao_h": tempo,
                "p_materializacao": p, "materializou": materializou, "perda_rs": perda,
            }))

    ataques = pd.concat(blocos, ignore_index=True)
    lambda_programado = pd.concat(lambdas, ignore_index=True)
    return {"unidades": unidades, "ataques": ataques, "lambda_programado": lambda_programado}


def salvar_lambda(lambda_programado: pd.DataFrame) -> None:
    """Grava dados/lambda_programado.csv (auxiliar da Q2)."""
    util.DADOS.mkdir(parents=True, exist_ok=True)
    cols = ["unidade", "t", "ano", "mes", "trimestre", "lambda", "n_ataques"]
    lambda_programado[cols].to_csv(util.DADOS / "lambda_programado.csv", index=False)


def montar_bases(g: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """PASSO 3 — CALCULAR: monta as cinco bases a partir dos sorteios (precisão completa).

    Agregações (painel e série) somam as perdas sem arredondar; os arredondamentos
    pedidos para os CSVs são aplicados só em `salvar`.
    """
    un, at = g["unidades"], g["ataques"].copy()
    at.insert(0, "id_ataque", np.arange(1, len(at) + 1))       # ordem: mês → unidade → ataque
    at["data"] = (at["ano"].astype(str) + "-" + at["mes"].map("{:02d}".format) + "-"
                  + at["dia"].map("{:02d}".format))
    ataques = at[["id_ataque", "unidade", "data", "ano", "mes", "trimestre", "tipo",
                  "fora_expediente", "cvss", "tempo_deteccao_h", "materializou"]].copy()
    ataques["p_programado"] = at["p_materializacao"]

    mat = at[at["materializou"] == 1]
    perdas = pd.DataFrame({
        "id_perda": np.arange(1, len(mat) + 1),
        "id_ataque": mat["id_ataque"].to_numpy(),
        "unidade": mat["unidade"].to_numpy(),
        "data": mat["data"].to_numpy(),
        "tipo": mat["tipo"].to_numpy(),
        "tempo_deteccao_h": mat["tempo_deteccao_h"].to_numpy(),
        "perda_rs": mat["perda_rs"].to_numpy(),
    })

    # painel unidade × trimestre: grade completa 24 × 12, com zeros
    grade = pd.MultiIndex.from_product([un["unidade"], range(1, 13)], names=["unidade", "trimestre"])
    ag = at.groupby(["unidade", "trimestre"]).agg(
        n_ataques=("id_ataque", "size"), n_perdas=("materializou", "sum"),
        perda_total=("perda_rs", "sum"))
    painel = ag.reindex(grade, fill_value=0).reset_index()
    painel["n_ataques"] = painel["n_ataques"].astype(int)
    painel["n_perdas"] = painel["n_perdas"].astype(int)
    painel["perda_total"] = painel["perda_total"].astype(float)
    painel = painel.merge(un, on="unidade", how="left")[
        ["unidade", "trimestre", "n_ataques", "n_perdas", "perda_total",
         "servicos", "patch", "treino", "soc"]]

    # série mensal: 36 meses
    at["t"] = (at["ano"] - ANO_INICIAL) * 12 + at["mes"]
    sm = at.groupby("t").agg(n_ataques=("id_ataque", "size"), n_perdas=("materializou", "sum"),
                             perda_total=("perda_rs", "sum")).reindex(range(1, N_MESES + 1),
                                                                     fill_value=0)
    serie = pd.DataFrame({
        "mes_ref": [f"{ANO_INICIAL + (t - 1) // 12}-{(t - 1) % 12 + 1:02d}" for t in sm.index],
        "n_ataques": sm["n_ataques"].astype(int).to_numpy(),
        "n_perdas": sm["n_perdas"].astype(int).to_numpy(),
        "perda_total": sm["perda_total"].astype(float).to_numpy(),
    })
    return {"unidades": un.copy(), "ataques": ataques, "perdas": perdas,
            "painel_trimestral": painel, "serie_mensal": serie}


def salvar(bases: dict[str, pd.DataFrame]) -> dict[str, str]:
    """Exporta as cinco bases para dados/ (to_csv padrão, index=False) e grava dados/sha256.json.

    Arredondamentos só na exportação: cvss 1 casa, tempo_deteccao_h 4, p_programado 10,
    perda_rs e perda_total 2. unidades.csv em precisão total.
    """
    import hashlib
    import json

    util.DADOS.mkdir(parents=True, exist_ok=True)
    out = {k: v.copy() for k, v in bases.items()}
    out["ataques"]["cvss"] = out["ataques"]["cvss"].round(1)
    out["ataques"]["tempo_deteccao_h"] = out["ataques"]["tempo_deteccao_h"].round(4)
    out["ataques"]["p_programado"] = out["ataques"]["p_programado"].round(10)
    out["perdas"]["tempo_deteccao_h"] = out["perdas"]["tempo_deteccao_h"].round(4)
    out["perdas"]["perda_rs"] = out["perdas"]["perda_rs"].round(2)
    out["painel_trimestral"]["perda_total"] = out["painel_trimestral"]["perda_total"].round(2)
    out["serie_mensal"]["perda_total"] = out["serie_mensal"]["perda_total"].round(2)

    hashes = {}
    for nome in util.BASES:
        caminho = util.DADOS / f"{nome}.csv"
        out[nome].to_csv(caminho, index=False)
        hashes[nome] = hashlib.sha256(caminho.read_bytes()).hexdigest()
    (util.DADOS / "sha256.json").write_text(json.dumps(hashes, indent=2) + "\n", encoding="utf-8")
    return hashes


# =====================================================================
# PASSO 4 — ANALISAR: Questão 2 (src/q02_verificacao.py)
# =====================================================================
