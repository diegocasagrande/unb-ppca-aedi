"""Marcadores {{chave|formato}} que puxam números de saidas/resultados.json.

Sintaxe da chave: segmentos separados por ponto; um segmento numérico indexa uma lista;
um segmento `nome[campo=valor&campo2=valor2]` escolhe, numa lista de registros, o único registro
que satisfaz todos os filtros.
Exemplos: {{q14.b.atual.media|mi}}, {{q11.c.comparacao[variavel=treino].estimado|n3}}.
"""
from __future__ import annotations

import json
import math
import re

from src import util

PADRAO = re.compile(r"\{\{\s*([^{}|]+?)\s*(?:\|\s*(\w+)\s*)?\}\}")
_SEG = re.compile(r"^(?P<nome>[^\[\]]+)(?:\[(?P<filtro>[^\]]+)\])?$")


class ChaveInexistente(KeyError):
    pass


def carregar_resultados() -> dict:
    return json.loads(util.ARQ_RESULTADOS.read_text(encoding="utf-8"))


def _segmentos(chave: str) -> list[str]:
    """Divide por pontos fora de colchetes (valores como 'Exploração de vulnerabilidade' são permitidos)."""
    out, buf, prof = [], "", 0
    for ch in chave:
        if ch == "[":
            prof += 1
        elif ch == "]":
            prof -= 1
        if ch == "." and prof == 0:
            out.append(buf)
            buf = ""
        else:
            buf += ch
    out.append(buf)
    return out


def resolver(R: dict, chave: str):
    atual = R
    for seg in _segmentos(chave.strip()):
        m = _SEG.match(seg)
        if not m:
            raise ChaveInexistente(chave)
        nome = m.group("nome")
        if isinstance(atual, list):
            if not nome.isdigit() or int(nome) >= len(atual):
                raise ChaveInexistente(chave)
            atual = atual[int(nome)]
        elif isinstance(atual, dict) and nome in atual:
            atual = atual[nome]
        else:
            raise ChaveInexistente(chave)
        if m.group("filtro"):
            pares = [f.split("=", 1) for f in m.group("filtro").split("&")]
            if not isinstance(atual, list) or any(len(p) != 2 for p in pares):
                raise ChaveInexistente(chave)
            achados = [r for r in atual if isinstance(r, dict)
                       and all(str(r.get(c.strip())) == v.strip() for c, v in pares)]
            if len(achados) != 1:
                raise ChaveInexistente(chave)
            atual = achados[0]
    return atual


_SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def formatar(v, fmt: str | None) -> str:
    if fmt in (None, "raw"):
        if isinstance(v, float):
            return util.fmt(v, 3)
        if isinstance(v, list):
            return ", ".join(str(x) for x in v)
        return str(v)
    if v is None:
        return "—"
    if fmt == "mi":
        return f"R$ {util.fmt(v / 1e6, 2)} mi"
    if fmt == "rs":
        return f"R$ {util.fmt(v, 0)}"
    if fmt == "rs2":
        return f"R$ {util.fmt(v, 2)}"
    if fmt in ("pct0", "pct1", "pct2"):
        return f"{util.fmt(100 * v, int(fmt[-1]))}%"
    if fmt in ("pp1",):
        return f"{util.fmt(100 * v, 1)} p.p."
    if fmt == "int":
        return util.fmt(round(v), 0)
    if fmt.startswith("n") and fmt[1:].isdigit():
        return util.fmt(v, int(fmt[1:]))
    if fmt == "pval":
        if v < 1e-4:
            e = math.floor(math.log10(v))
            return f"{util.fmt(v / 10 ** e, 1)}×10{str(e).translate(_SUP)}"
        return util.fmt(v, 4 if v < 0.01 else 3)
    if fmt == "simnao":
        return "sim" if v else "não"
    if fmt == "lista":
        return ", ".join(str(x) for x in v) if v else "nenhum"
    raise ValueError(f"formato desconhecido: {fmt}")


def chaves(template: str) -> list[tuple[str, str | None]]:
    return [(m.group(1).strip(), m.group(2)) for m in PADRAO.finditer(template)]


def renderizar(template: str, R: dict, rastro: list | None = None) -> str:
    def sub(m):
        chave, fmt = m.group(1).strip(), m.group(2)
        valor = resolver(R, chave)
        texto = formatar(valor, fmt)
        if rastro is not None:
            rastro.append({"chave": chave, "formato": fmt or "raw", "valor_bruto": valor, "texto": texto})
        return texto
    return PADRAO.sub(sub, template)


class Valores:
    """Atalho para o relatório técnico: V('q14.b.atual.media', 'mi') → texto formatado."""

    def __init__(self, R: dict, rastro: list | None = None):
        self.R, self.rastro = R, rastro

    def __call__(self, chave: str, fmt: str | None = None) -> str:
        return renderizar("{{" + chave + ("|" + fmt if fmt else "") + "}}", self.R, self.rastro)

    def bruto(self, chave: str):
        return resolver(self.R, chave)
