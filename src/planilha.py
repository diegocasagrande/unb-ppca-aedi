"""Planilha Excel saidas/resultados.xlsx: as 5 bases e todas as tabelas de saidas/tabelas/, uma aba por arquivo.

Abas com nome do arquivo (sem extensão), truncado a 31 caracteres (limite do Excel) e sem repetição.
A primeira aba ("indice") lista cada aba e o arquivo de origem. O .txt das regras da árvore entra
como uma aba de uma coluna, uma linha por linha do arquivo.
"""
from __future__ import annotations

from datetime import datetime

import pandas as pd

from src import util

ARQ_XLSX = util.SAIDAS / "resultados.xlsx"


def _nome_aba(stem: str, usados: set[str]) -> str:
    nome = stem[:31]
    k = 2
    while nome in usados:
        suf = f"_{k}"
        nome = stem[:31 - len(suf)] + suf
        k += 1
    usados.add(nome)
    return nome


def executar(**_kw) -> dict:
    fontes = [(util.DADOS / f"{b}.csv") for b in util.BASES]
    fontes += sorted(util.TABELAS.glob("*.csv")) + sorted(util.TABELAS.glob("*.txt"))
    usados: set[str] = {"indice"}
    indice = []
    with pd.ExcelWriter(ARQ_XLSX, engine="openpyxl") as w:
        pd.DataFrame().to_excel(w, sheet_name="indice")          # reserva a 1ª posição
        for arq in fontes:
            aba = _nome_aba(arq.stem, usados)
            if arq.suffix == ".csv":
                df = pd.read_csv(arq)
            else:
                df = pd.DataFrame({arq.name: arq.read_text(encoding="utf-8").splitlines()})
            df.to_excel(w, sheet_name=aba, index=False)
            indice.append({"aba": aba, "arquivo": str(arq.relative_to(util.RAIZ)), "linhas": len(df),
                           "colunas": df.shape[1]})
        pd.DataFrame(indice).to_excel(w, sheet_name="indice", index=False)
        w.book.properties.creator = "Prova AEDI — Grupo 4 (gerado por main.py)"
        w.book.properties.created = datetime(2026, 12, 9)
    print(f"   Planilha: {ARQ_XLSX.relative_to(util.RAIZ)} com {len(indice)} abas de dados + índice")
    return {"abas": len(indice)}
