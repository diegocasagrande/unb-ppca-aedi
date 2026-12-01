"""Prova AEDI — ANDI: Risco Cibernético por Simulação de Monte Carlo.

Executa o trabalho do início ao fim com um único comando:

    python main.py --grupo 4

A semente do gerador das bases é 202600 + grupo (Grupo 4 -> 202604).
Cada etapa é ligada em ETAPAS quando o respectivo módulo existir.
"""
from __future__ import annotations

import argparse
import sys
import time

from src import util


def etapa_a(semente: int, **_kw):
    """Parte A e Q1: comparação inversa × numpy (Q1-b) e gerador das bases."""
    from src import gerador, inversa

    # Q1-b: inversa do grupo × numpy (fluxo próprio, default_rng(202604))
    comp = inversa.comparar_com_biblioteca(n=100_000, semente=202604)
    util.salvar_tabela(comp, "q01b_inversa_vs_numpy")
    print(comp[["caso", "media_teorica", "media_inversa", "media_numpy", "ks_D", "ks_p_valor"]]
          .to_string(index=False))

    # Gerador (Etapas A1–A5), fluxo único default_rng(semente)
    bases = gerador.gerar(semente)
    gerador.salvar_lambda(bases["lambda_programado"])
    at = bases["ataques"]
    resumo = {
        "semente": semente,
        "n_unidades": len(bases["unidades"]),
        "n_unidades_com_soc": int(bases["unidades"]["soc"].sum()),
        "n_ataques": len(at),
        "n_materializados": int(at["materializou"].sum()),
        "perda_total_rs": float(at["perda_rs"].sum()),
        "lambda_total_programado": float(bases["lambda_programado"]["lambda"].sum()),
    }
    print("   Gerador:", resumo)
    util.registrar("q01", {"q01b_inversa_vs_numpy": comp, "gerador_resumo": resumo})

    # Exportação das cinco bases (PASSO 3 — CALCULAR) e sha256
    finais = gerador.montar_bases(bases)
    hashes = gerador.salvar(finais)
    util.registrar("bases", {
        "linhas": {k: len(v) for k, v in finais.items()},
        "sha256": hashes,
    })
    print("   Bases:", {k: f"{len(v)} linhas, sha256 {hashes[k][:8]}" for k, v in finais.items()})
    return finais


def _q02(**kw):
    from src import q02_verificacao
    return q02_verificacao.executar(**kw)


def _q03_q04(**kw):
    from src import q03_descritiva, q04_dispersao
    q03_descritiva.executar(**kw)
    q04_dispersao.executar(**kw)


def _q05_q06(**kw):
    from src import q05_probabilidade, q06_distribuicoes
    q05_probabilidade.executar(**kw)
    q06_distribuicoes.executar(**kw)


def _q07_q08(**kw):
    from src import q07_estimacao, q08_testes
    q07_estimacao.executar(**kw)
    q08_testes.executar(**kw)


def _q09_q10(**kw):
    from src import q09_regressao_simples, q10_inferencia_regressao
    q09_regressao_simples.executar(**kw)
    q10_inferencia_regressao.executar(**kw)


def _q11(**kw):
    from src import q11_regressao_multipla
    q11_regressao_multipla.executar(**kw)


def _q12(**kw):
    from src import q12_series
    q12_series.executar(**kw)


def _q13(**kw):
    from src import q13_classificacao
    q13_classificacao.executar(**kw)


def _q14(**kw):
    from src import q14_smc_risco
    q14_smc_risco.executar(**kw)


def _relatorio(**kw):
    from src import checar_textos, planilha, relatorio
    planilha.executar(**kw)
    relatorio.executar(**kw)
    checar_textos.executar(exigir_pdf=True)


# (identificador, descrição, função(semente=..., grupo=...), faz_parte_do_relatorio)
ETAPAS = [
    ("A",   "Parte A — gerador das bases e Q1",                 etapa_a,                  False),
    ("Q2",  "Verificação do gerador",                           _q02,                     False),
    ("Q3-4", "Descrição, dispersão e associação",               _q03_q04,                 False),
    ("Q5-6", "Probabilidade, Bayes e distribuições",            _q05_q06,                 False),
    ("Q7-8", "Estimação, testes e backtesting",                 _q07_q08,                 False),
    ("Q9-10", "Regressão simples e inferência",                 _q09_q10,                 False),
    ("Q11", "Regressão múltipla",                               _q11,                     False),
    ("Q12", "Séries temporais",                                 _q12,                     False),
    ("Q13", "Classificação",                                    _q13,                     False),
    ("Q14", "SMC de risco e decisão",                           _q14,                     False),
    ("REL", "Relatório técnico, parecer (Q15) e planilha Excel", _relatorio,               True),
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Prova AEDI — pipeline completo do grupo")
    ap.add_argument("--grupo", type=int, default=4, help="número do grupo (padrão: 4)")
    ap.add_argument("--sem-relatorio", action="store_true",
                    help="não gera relatório, parecer e planilha")
    args = ap.parse_args(argv)

    semente = 202600 + args.grupo
    print(f"Prova AEDI — Grupo {args.grupo} — semente {semente}")
    util._garantir_pastas()

    t0 = time.time()
    for ident, descricao, funcao, relatorio in ETAPAS:
        if relatorio and args.sem_relatorio:
            print(f"[{ident}] {descricao}: pulada (--sem-relatorio)")
            continue
        print(f"[{ident}] {descricao}")
        funcao(semente=semente, grupo=args.grupo)
    if args.sem_relatorio:   # sem relatório, ainda confere as chaves dos templates
        from src import checar_textos
        checar_textos.executar(exigir_pdf=False)
    print(f"Concluído em {time.time() - t0:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
