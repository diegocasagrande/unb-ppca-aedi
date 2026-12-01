"""Verificações dos textos (rodado pelo main.py depois do relatório).

Falha (SystemExit) se:
  1. algum template de src/textos_grupo.py citar chave inexistente em saidas/resultados.json;
  2. algum template tiver algarismo fora dos marcadores (número digitado), exceto as constantes
     do enunciado listadas em PERMITIDOS;
  3. o parecer executivo em PDF passar de 1 página (ou o relatório técnico passar de 30).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from src import util
from src.marcadores import PADRAO, ChaveInexistente, carregar_resultados, chaves, formatar, resolver
from src.textos_grupo import LEITURA, PARECER

PDF_PARECER = util.RAIZ / "relatorio" / "parecer_executivo.pdf"
PDF_RELATORIO = util.RAIZ / "relatorio" / "relatorio_tecnico.pdf"
MAX_PAGINAS_PARECER = 1
MAX_PAGINAS_RELATORIO = 30

# Constantes do enunciado ou rótulos que podem aparecer escritos (não são resultados)
PERMITIDOS = [
    r"\bQ\d+\b", r"Seção \d+(\.\d+)*", r"\bGrupo 4\b", r"09/12/2026", r"\b20(23|24|25|26)\b",
    r"\bC?VaR (95|99)%", r"\b(5|1)%\s+(dos|piores)\s+anos", r"\b95%", r"\b12 horas\b", r"R\$ 30 milhões",
    r"α = 5%", r"\bIC de 95%", r"\*\*\d\.",  # numeração das perguntas do parecer
]


def paginas_pdf(caminho: Path) -> int:
    from pypdf import PdfReader
    return len(PdfReader(str(caminho)).pages)


def textos() -> dict[str, str]:
    return {**{f"LEITURA[{k}]": v for k, v in LEITURA.items()}, "PARECER": PARECER}


def verificar_chaves(R: dict) -> list[str]:
    erros = []
    for nome, t in textos().items():
        for chave, fmt in chaves(t):
            try:
                formatar(resolver(R, chave), fmt)
            except ChaveInexistente:
                erros.append(f"{nome}: chave inexistente em resultados.json: {chave}")
            except Exception as e:  # formato inválido para o tipo do valor
                erros.append(f"{nome}: formato '{fmt}' inválido para {chave}: {e}")
    return erros


def verificar_algarismos() -> list[str]:
    erros = []
    for nome, t in textos().items():
        limpo = PADRAO.sub(" ", t)
        for p in PERMITIDOS:
            limpo = re.sub(p, " ", limpo)
        achados = re.findall(r"[^\s]*\d[^\s]*", limpo)
        if achados:
            erros.append(f"{nome}: algarismos fora de marcadores: {achados}")
    return erros


def verificar_rascunhos() -> list[str]:
    return [f"{nome}: marca de rascunho na versão final"
            for nome, t in textos().items() if "[rascunho" in t.casefold()]


def verificar_paginas(exigir_pdf: bool = True) -> tuple[list[str], dict]:
    erros, info = [], {}
    for caminho, limite, rot in [(PDF_PARECER, MAX_PAGINAS_PARECER, "parecer"),
                                 (PDF_RELATORIO, MAX_PAGINAS_RELATORIO, "relatório")]:
        if not caminho.exists():
            if exigir_pdf:
                erros.append(f"{rot}: PDF não encontrado em {caminho}")
            continue
        n = paginas_pdf(caminho)
        info[rot] = n
        if n > limite:
            erros.append(f"{rot}: {n} páginas (máximo {limite})")
    return erros, info


def executar(exigir_pdf: bool = True, **_kw) -> dict:
    R = carregar_resultados()
    erros = verificar_chaves(R) + verificar_algarismos() + verificar_rascunhos()
    e_pag, info = verificar_paginas(exigir_pdf)
    erros += e_pag
    n_marc = sum(len(chaves(t)) for t in textos().values())
    if erros:
        print("   checar_textos: FALHOU")
        for e in erros:
            print("     -", e)
        raise SystemExit(1)
    print(f"   checar_textos: OK — {len(textos())} templates, {n_marc} marcadores válidos; páginas {info}")
    return {"templates": len(textos()), "marcadores": n_marc, "paginas": info}


if __name__ == "__main__":
    executar(exigir_pdf="--sem-pdf" not in sys.argv)
