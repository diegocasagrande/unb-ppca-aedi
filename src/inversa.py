"""Q1-b — Sorteio pelo método da transformação inversa (Seção 12.5).

Ideia (Seção 12.5): o gerador pseudoaleatório produz U ~ Uniforme[0, 1). Se F é a
função de distribuição acumulada da variável desejada, então X = F⁻¹(U) tem
distribuição F, porque P(X ≤ x) = P(F⁻¹(U) ≤ x) = P(U ≤ F(x)) = F(x).

Exponencial com média θ
    F(x) = 1 − e^(−x/θ), x ≥ 0
    U = 1 − e^(−x/θ)  ⇒  F⁻¹(U) = −θ · ln(1 − U)
    (implementado com log1p(−U) = ln(1 − U), numericamente estável para U pequeno)

Triangular(a = mín; c = moda; b = máx)
    F(x) = (x − a)² / [(b − a)(c − a)]          para a ≤ x ≤ c
    F(x) = 1 − (b − x)² / [(b − a)(b − c)]      para c < x ≤ b
    No ponto da moda, F(c) = Fc = (c − a)/(b − a). Invertendo cada ramo:
    F⁻¹(U) = a + √(U (b − a)(c − a))            se U < Fc
    F⁻¹(U) = b − √((1 − U)(b − a)(b − c))       se U ≥ Fc
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def exponencial_inversa(u, theta):
    """F⁻¹(U) da Exponencial de média θ: −θ·ln(1 − U)."""
    u = np.asarray(u, dtype=float)
    return -np.asarray(theta, dtype=float) * np.log1p(-u)


def triangular_inversa(u, a, c, b):
    """F⁻¹(U) da Triangular(mín a; moda c; máx b), com broadcast de a, c, b para o formato de u."""
    u = np.asarray(u, dtype=float)
    a, c, b = (np.broadcast_to(np.asarray(v, dtype=float), u.shape) for v in (a, c, b))
    fc = (c - a) / (b - a)
    ramo_esq = a + np.sqrt(u * (b - a) * (c - a))
    ramo_dir = b - np.sqrt((1.0 - u) * (b - a) * (b - c))
    return np.where(u < fc, ramo_esq, ramo_dir)


def comparar_com_biblioteca(n: int = 100_000, semente: int = 202604) -> pd.DataFrame:
    """Compara a inversa implementada pelo grupo com a função pronta do numpy.

    Fluxo: rng = default_rng(semente). Para cada caso, nesta ordem, sorteia primeiro
    rng.random(n) (inversa do grupo) e depois a função do numpy (rng.exponential ou
    rng.triangular). Reporta médias, quantis 5/50/95 e o teste KS de duas amostras.
    """
    rng = np.random.default_rng(semente)
    casos = [
        ("Exponencial(θ=4)", "exp", (4.0,), 4.0),
        ("Exponencial(θ=12)", "exp", (12.0,), 12.0),
        ("Triangular(60;80;95)", "tri", (60.0, 80.0, 95.0), (60 + 80 + 95) / 3),
        ("Triangular(5;7,5;10)", "tri", (5.0, 7.5, 10.0), (5 + 7.5 + 10) / 3),
    ]
    linhas = []
    for nome, tipo, par, media_teorica in casos:
        u = rng.random(n)
        if tipo == "exp":
            grupo = exponencial_inversa(u, par[0])
            numpy_ = rng.exponential(par[0], n)
        else:
            a, c, b = par
            grupo = triangular_inversa(u, a, c, b)
            numpy_ = rng.triangular(a, c, b, n)
        ks = stats.ks_2samp(grupo, numpy_)
        qg = np.quantile(grupo, [0.05, 0.50, 0.95])
        qn = np.quantile(numpy_, [0.05, 0.50, 0.95])
        linhas.append({
            "caso": nome,
            "n": n,
            "media_teorica": media_teorica,
            "media_inversa": grupo.mean(),
            "media_numpy": numpy_.mean(),
            "q05_inversa": qg[0], "q05_numpy": qn[0],
            "q50_inversa": qg[1], "q50_numpy": qn[1],
            "q95_inversa": qg[2], "q95_numpy": qn[2],
            "ks_D": ks.statistic,
            "ks_p_valor": ks.pvalue,
            "rejeita_igualdade_5pct": bool(ks.pvalue < 0.05),
        })
    return pd.DataFrame(linhas)
