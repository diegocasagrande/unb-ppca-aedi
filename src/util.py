"""Utilidades comuns: caminhos, constantes, leitura das bases e registro de resultados.

Todo número citado no relatório deve sair de `saidas/resultados.json` (via `registrar`)
ou das tabelas salvas com `salvar_tabela`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend sem janela: o pipeline roda em terminal/servidor

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- caminhos
RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
SAIDAS = RAIZ / "saidas"
TABELAS = SAIDAS / "tabelas"
FIGURAS = SAIDAS / "figuras"
ARQ_RESULTADOS = SAIDAS / "resultados.json"

# ---------------------------------------------------------------- constantes
ALFA = 0.05
TIPOS = [
    "Phishing",
    "Força bruta",
    "Malware",
    "Exploração de vulnerabilidade",
    "DDoS",
    "Ransomware",
]

BASES = ["unidades", "ataques", "perdas", "painel_trimestral", "serie_mensal"]


# ---------------------------------------------------------------- leitura
def carregar() -> dict[str, pd.DataFrame]:
    """Lê as 5 bases e `dados/lambda_programado.csv`.

    Retorna um dicionário {nome: DataFrame}, com as chaves
    unidades, ataques, perdas, painel_trimestral, serie_mensal e lambda_programado.
    """
    nomes = BASES + ["lambda_programado"]
    faltando = [n for n in nomes if not (DADOS / f"{n}.csv").exists()]
    if faltando:
        raise FileNotFoundError(
            f"Bases ausentes em {DADOS}: {', '.join(faltando)}. Rode o gerador antes."
        )
    return {n: pd.read_csv(DADOS / f"{n}.csv") for n in nomes}


# ---------------------------------------------------------------- gravação
def _garantir_pastas() -> None:
    for p in (DADOS, TABELAS, FIGURAS):
        p.mkdir(parents=True, exist_ok=True)


def salvar_tabela(df: pd.DataFrame, nome: str, index: bool = False) -> Path:
    """Salva `df` em saidas/tabelas/<nome>.csv (UTF-8) e devolve o caminho."""
    _garantir_pastas()
    nome = nome if nome.endswith(".csv") else f"{nome}.csv"
    caminho = TABELAS / nome
    df.to_csv(caminho, index=index, encoding="utf-8")
    return caminho


def salvar_figura(fig, nome: str) -> Path:
    """Salva a figura em saidas/figuras/<nome>.png (150 dpi) e a fecha."""
    import matplotlib.pyplot as plt

    _garantir_pastas()
    nome = nome if nome.endswith(".png") else f"{nome}.png"
    caminho = FIGURAS / nome
    fig.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return caminho


def _converter(obj):
    """Converte tipos numpy/pandas em tipos nativos serializáveis em JSON."""
    if isinstance(obj, pd.DataFrame):
        return [_converter(r) for r in obj.to_dict(orient="records")]
    if isinstance(obj, pd.Series):
        return {str(k): _converter(v) for k, v in obj.to_dict().items()}
    if isinstance(obj, dict):
        return {str(k): _converter(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_converter(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return [_converter(v) for v in obj.tolist()]
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        v = float(obj)
        return None if math.isnan(v) or math.isinf(v) else v
    if isinstance(obj, (pd.Timestamp, np.datetime64)):
        return str(pd.Timestamp(obj).date())
    if obj is pd.NA or obj is pd.NaT:
        return None
    return obj


def registrar(questao: str, resultados: dict) -> None:
    """Acrescenta (ou atualiza) `resultados` sob a chave `questao` em saidas/resultados.json."""
    _garantir_pastas()
    atual = {}
    if ARQ_RESULTADOS.exists():
        atual = json.loads(ARQ_RESULTADOS.read_text(encoding="utf-8"))
    bloco = atual.get(questao, {})
    bloco.update(_converter(resultados))
    atual[questao] = bloco
    ARQ_RESULTADOS.write_text(
        json.dumps(atual, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------- formatação
def fmt(x, casas: int = 2) -> str:
    """Formata número no padrão brasileiro: 1234.567 -> '1.234,57'."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    s = f"{float(x):,.{casas}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")
