# Analise das falhas da auditoria final

Resultado da auditoria anterior: **OK**. Este registro preserva aquela execução; a reauditoria da `main` está documentada ao final.

## Reproducao em clone limpo

- O pipeline corrigido terminou sem erro em 27,9 s em clone limpo da branch corrigida.
- A reprodução usada Python 3.13.12, os pacotes de `requirements.txt` e Playwright/Chromium 159.
- Python 3.13.18 não estava disponível para download nesta máquina. O grupo decidiu formalmente usar Python 3.13.12 como ambiente de referência disponível.
- As 5 bases CSV ficaram iguais byte a byte.
- As 47 tabelas, 21 figuras e `saidas/resultados.json` ficaram iguais byte a byte ao candidato.
- O texto extraído dos três PDFs ficou idêntico ao candidato.

## Falhas documentais resolvidas

1. R01 e R02 foram registrados no relatório com as ressalvas exigidas.
2. R04 registra `sigma_k` histórico como hipótese conservadora.
3. `src/memorial.py` não reescreve mais o texto coletado.
4. A reflexão foi corrigida para não atribuir ações à ferramenta ou aos resultados incorretamente.
5. `q14c_convergencia.png` foi incorporada à seção Q14-c.
6. HTML/CSS temporários não estão mais versionados.
7. O Memorial consolidou as interações 18–22 e não possui pendências internas.

## Itens classificados como históricos

- Os marcadores PENDENTE e RASCUNHO restantes são citações literais de registros publicados.
- Nenhuma pendência ativa aparece em `memorial_ia/registro.json`.
- Os valores em R$ foram separados em valores conferidos, arredondamentos históricos, somas derivadas, constantes do enunciado e hipóteses da triagem.

## Pendência ambiental da execução anterior — resolvida

- O grupo aprovou Python 3.13.12 como ambiente de referência.
- O PR #44 foi integrado à `main` em `913127c`; a reauditoria abaixo avalia esse estado.

## Reauditoria da main — 02/12/2026

Resultado: **FALHA para a condição literal de entrega**. O commit auditado foi `913127c5b89d3fa0f4306a3f8dae2e348615ea06`. Em clone novo, `python main.py --grupo 4` terminou com código 0 em 30 s, usando Python 3.13.12, `requirements.txt` e Playwright 1.65.2 com Chromium instalado. As cinco bases tiveram SHA-256 iguais ao `main`; as 46 tabelas CSV, 21 figuras PNG e `saidas/resultados.json` foram idênticos byte a byte; o texto extraído por `pdftotext` dos PDFs do relatório, parecer e memorial também foi idêntico.

As demais verificações do auditor passaram: bases e contagens, 58 itens Q1–Q14, comparações, relatório de 18 páginas, parecer de 1 página sem fórmulas, memorial com 22 interações e 9 campos, 23 anexos, planilha de 53 abas, consistência numérica, issues externas fechadas e 13 apontamentos com desfecho.

O auditor distingue marcas ativas de citações históricas e encontra zero pendências ativas em `memorial_ia/registro.json`. Porém, a instrução desta auditoria exige que não reste nenhuma ocorrência literal de `PENDENTE` ou `[RASCUNHO`; o memorial ainda reproduz 36 linhas históricas com `PENDENTE` e 2 com `[RASCUNHO`. Localizações em `memorial_ia/memorial.md`:

- `PENDENTE`: linhas 122, 123, 292, 302, 415, 425, 525, 535, 639, 649, 751, 761, 870, 880, 1007, 1017, 1145, 1155, 1251, 1261, 1368, 1378, 1521, 1531, 1647, 1657, 1743, 1753, 1911, 1921, 1968, 2011, 2021, 2294, 2348 e 2358.
- `[RASCUNHO`: linhas 1574 e 1588.

Esses trechos são conteúdo literal de registros e prompts publicados; removê-los alteraria o memorial histórico. Como a regra solicitada não prevê exceção para citações históricas, o resultado estrito é **FALHA**: não criar a tag `v1.0-grupo04`, o `grupo04.zip` ou o release, e manter a issue #15 aberta.
