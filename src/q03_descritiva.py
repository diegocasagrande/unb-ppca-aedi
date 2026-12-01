"""Questão 3 — Dos dados à decisão (cap. 1).

As bases são tratadas como dados reais (Parte B). A coluna auxiliar p_programado de
ataques.csv não é usada aqui.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from src import util

# ------------------------------------------------------------------ Q3-a
CLASSIFICACAO = [
    # base, coluna, tipo de variável, estrutura do dado / papel
    ("ataques", "id_ataque", "Qualitativa nominal (código)", "Identificador da observação; não é medida"),
    ("ataques", "unidade", "Qualitativa nominal", "Identificador do grupo (unidade de negócio); chave para unidades.csv"),
    ("ataques", "data", "Quantitativa (tempo) — registrada como data", "Carimbo temporal; base da série mensal"),
    ("ataques", "ano", "Qualitativa ordinal (calendário)", "Dimensão temporal derivada de data"),
    ("ataques", "mes", "Qualitativa ordinal (calendário)", "Dimensão temporal; captura sazonalidade"),
    ("ataques", "trimestre", "Qualitativa ordinal (1 a 12)", "Dimensão temporal; chave do painel trimestral"),
    ("ataques", "tipo", "Qualitativa nominal (6 categorias)", "Atributo do ataque; explicativa"),
    ("ataques", "fora_expediente", "Qualitativa nominal dicotômica (0/1)", "Atributo do ataque; explicativa"),
    ("ataques", "cvss", "Quantitativa contínua (0 a 10, 1 casa)", "Atributo do ataque (gravidade técnica); explicativa"),
    ("ataques", "tempo_deteccao_h", "Quantitativa contínua (horas)", "Atributo do ataque; explicativa da perda"),
    ("ataques", "materializou", "Qualitativa nominal dicotômica (0/1)", "Resposta da classificação (Q13)"),
    ("perdas", "id_perda", "Qualitativa nominal (código)", "Identificador da observação"),
    ("perdas", "id_ataque", "Qualitativa nominal (código)", "Chave estrangeira para ataques.csv"),
    ("perdas", "unidade", "Qualitativa nominal", "Identificador do grupo"),
    ("perdas", "data", "Quantitativa (tempo) — registrada como data", "Carimbo temporal"),
    ("perdas", "tipo", "Qualitativa nominal (6 categorias)", "Explicativa da severidade"),
    ("perdas", "tempo_deteccao_h", "Quantitativa contínua (horas)", "Explicativa da severidade (Q9–Q10)"),
    ("perdas", "perda_rs", "Quantitativa contínua (R$)", "Resposta: severidade da perda"),
]

CONCEITOS = {
    "estrutura_geral": ("Dados em microdados (uma linha por evento) com dimensão temporal (36 meses) e de "
                        "grupo (24 unidades): ataques.csv e perdas.csv são registros transversais empilhados "
                        "no tempo; o painel trimestral é um painel balanceado (unidade × trimestre) e a série "
                        "mensal é uma série temporal."),
    "populacao": ("Todos os ataques cibernéticos (e as perdas decorrentes) a que as 24 unidades da ANDI estão "
                  "e estarão expostas sob o mesmo processo gerador — inclusive 2026."),
    "amostra": "Os ataques registrados pelo SOC de jan/2023 a dez/2025 (ataques.csv) e as perdas materializadas (perdas.csv).",
    "unidade_de_observacao": "O ataque (ataques.csv) e o ataque materializado em perda (perdas.csv); no painel, a unidade-trimestre.",
    "parametro": ("Medidas desconhecidas da população: por exemplo, a perda média e a mediana por incidente, a "
                  "probabilidade de materialização e a taxa média de ataques por unidade-mês. As estatísticas "
                  "calculadas nas bases são suas estimativas."),
}


# ------------------------------------------------------------------ Q3-b
def k_sturges(n: int) -> int:
    return int(round(1 + 3.322 * math.log10(n)))


def classes_sturges(x: np.ndarray, k: int | None = None) -> pd.DataFrame:
    """Classes de largura igual entre mín e máx; última classe fechada à direita."""
    x = np.asarray(x, dtype=float)
    k = k or k_sturges(len(x))
    cont, bordas = np.histogram(x, bins=k, range=(x.min(), x.max()))
    df = pd.DataFrame({
        "classe": np.arange(1, k + 1),
        "lim_inf": bordas[:-1], "lim_sup": bordas[1:],
        "ponto_medio": (bordas[:-1] + bordas[1:]) / 2,
        "freq_abs": cont,
    })
    df["freq_rel"] = df["freq_abs"] / len(x)
    df["freq_abs_acum"] = df["freq_abs"].cumsum()
    df["freq_rel_acum"] = df["freq_rel"].cumsum()
    return df


def moda_classe(x) -> float:
    """Ponto médio da classe modal (Sturges dentro do conjunto)."""
    c = classes_sturges(np.asarray(x))
    return float(c.loc[c["freq_abs"].idxmax(), "ponto_medio"])


def figuras_hist(perda: np.ndarray, k: int) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].hist(perda / 1e3, bins=k, range=(perda.min() / 1e3, perda.max() / 1e3),
               color="#1f77b4", edgecolor="white")
    ax[0].set_xlabel("Perda por incidente (R$ mil)")
    ax[0].set_ylabel("Frequência")
    ax[0].set_title(f"Escala linear ({k} classes, Sturges)")
    lg = np.log10(perda)
    ax[1].hist(lg, bins=k, range=(lg.min(), lg.max()), color="#2ca02c", edgecolor="white")
    ax[1].set_xlabel("log10(perda em R$)")
    ax[1].set_title(f"Escala log10 ({k} classes)")
    fig.suptitle("Q3-b — Distribuição da perda por incidente (perdas.csv)")
    util.salvar_figura(fig, "q03b_histograma_perda")


def executar(**_kw) -> dict:
    b = util.carregar()
    at, pe = b["ataques"], b["perdas"]

    # a) classificação
    clas = pd.DataFrame(CLASSIFICACAO, columns=["base", "coluna", "tipo_variavel", "estrutura_papel"])
    util.salvar_tabela(clas, "q03a_classificacao")

    # b) frequências do tipo e classes de perda
    n_at = len(at)
    ft = at["tipo"].value_counts().rename_axis("tipo").reset_index(name="freq_abs")
    ft = ft.sort_values(["freq_abs", "tipo"], ascending=[False, True], kind="mergesort").reset_index(drop=True)
    ft["freq_rel"] = ft["freq_abs"] / n_at
    ft["freq_abs_acum"] = ft["freq_abs"].cumsum()
    ft["freq_rel_acum"] = ft["freq_rel"].cumsum()
    util.salvar_tabela(ft, "q03b_freq_tipo")

    perda = pe["perda_rs"].to_numpy(dtype=float)
    k = k_sturges(len(perda))
    cl = classes_sturges(perda, k)
    util.salvar_tabela(cl, "q03b_classes_perda")
    figuras_hist(perda, k)

    # c) média, mediana e moda (ponto médio da classe modal)
    linhas = []
    for tipo in util.TIPOS + ["Geral"]:
        x = perda if tipo == "Geral" else pe.loc[pe["tipo"] == tipo, "perda_rs"].to_numpy(dtype=float)
        linhas.append({"tipo": tipo, "n": len(x), "media": x.mean(), "mediana": np.median(x),
                       "moda_classe_modal": moda_classe(x), "k_sturges": k_sturges(len(x)),
                       "media_sobre_mediana": x.mean() / np.median(x)})
    pos = pd.DataFrame(linhas)
    util.salvar_tabela(pos, "q03c_posicao_perda")

    res = {
        "a": {"n_colunas_classificadas": len(clas), **CONCEITOS},
        "b": {"n_ataques": n_at, "freq_tipo": ft, "n_perdas": len(perda), "k_sturges": k,
              "largura_classe": float(cl["lim_sup"].iloc[0] - cl["lim_inf"].iloc[0]),
              "perda_min": float(perda.min()), "perda_max": float(perda.max()),
              "fracao_na_primeira_classe": float(cl["freq_rel"].iloc[0])},
        "c": {"posicao": pos},
    }
    util.registrar("q03", res)
    g = pos.set_index("tipo").loc["Geral"]
    print(f"   Q3: k = {k}; geral média {util.fmt(g['media'])}, mediana {util.fmt(g['mediana'])}, "
          f"moda {util.fmt(g['moda_classe_modal'])}")
    return res
