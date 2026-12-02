# Plano do trabalho — Prova AEDI, Grupo 4 (semente 202604)

Fonte dos requisitos: `prova/AEDI_Enunciado_Prova.pdf`. Regras de execução: `CLAUDE.md`.
Milestone: **Entrega 09/12/2026**. Comando único: `python main.py --grupo 4`.

As etapas de preparação (regras do projeto em `CLAUDE.md` e este plano) não têm PR próprio. O registro das interações delas fica comentado na issue #1.

| Issue | Nº | Rótulo | Prompt do roteiro (previsto) | Branch | Arquivos previstos |
|---|---|---|---|---|---|
| Infraestrutura e reprodutibilidade | #1 | infra | Etapa 01 | `etapa-01-infra` | `main.py`, `requirements.txt`, `README.md`, `src/`, `saidas/resultados.json`, `.gitignore` |
| Parte A — gerador e Q1 | #2 | parte-A | Etapa 02 | `etapa-02-gerador` | `src/gerador.py`, `src/q01_inversas.py`, `saidas/tabelas/q01_*.csv`, `saidas/figuras/q01_*.png` |
| Bases e Q2 — verificação do gerador | #3 | parte-A | Etapa 03 | `etapa-03-bases-q2` | `dados/unidades.csv`, `dados/ataques.csv`, `dados/perdas.csv`, `dados/painel_trimestral.csv`, `dados/serie_mensal.csv`, `src/q02_verificacao.py` |
| Q3 e Q4 — descrição, dispersão e associação | #4 | parte-B | Etapa 04 | `etapa-04-q3-q4` | `src/q03_descritiva.py`, `src/q04_dispersao.py`, `saidas/tabelas/q03_*.csv`, `saidas/tabelas/q04_*.csv`, `saidas/figuras/q04_boxplot_perda_tipo.png` |
| Q5 e Q6 — probabilidade, Bayes e distribuições | #5 | parte-B | Etapa 05 | `etapa-05-q5-q6` | `src/q05_probabilidade.py`, `src/q06_distribuicoes.py`, `saidas/tabelas/q05*.csv`, `saidas/tabelas/q06*.csv`, `saidas/figuras/q05d_arvores_triagem.png`, `saidas/figuras/q06*.png` |
| Q7 e Q8 — estimação, testes e backtesting | #6 | parte-B | Etapa 06 | `etapa-06-q7-q8` | `src/q07_estimacao.py`, `src/q08_testes.py`, `saidas/tabelas/q07*.csv`, `saidas/tabelas/q08*.csv`, `saidas/figuras/q07c_tcl.png`, `saidas/figuras/q08d_excecoes_2025.png` |
| Q9 e Q10 — regressão simples e inferência | #7 | parte-B | Etapa 07 | `etapa-07-q9-q10` | `src/q09_regressao_simples.py`, `src/q10_inferencia_regressao.py`, `saidas/tabelas/q09*.csv`, `saidas/tabelas/q10*.csv`, `saidas/figuras/q09a_dispersao.png` |
| Q11 — regressão múltipla | #8 | parte-B | Etapa 08 | `etapa-08-q11` | `src/q11_regressao_multipla.py` (API `preparar`/`ajustar` para a Q14), `saidas/tabelas/q11*.csv`, `saidas/figuras/q11e_residuos.png` |
| Q12 — séries temporais | #9 | parte-B | Etapa 09 | `etapa-09-q12` | `src/q12_series.py`, `saidas/tabelas/q12*.csv`, `saidas/figuras/q12*.png` |
| Q13 — classificação | #10 | parte-B | Etapa 10 | `etapa-10-q13` | `src/q13_classificacao.py` (API `ajustar` para a Q14), `saidas/tabelas/q13*.csv`, `saidas/tabelas/q13c_regras_arvore.txt`, `saidas/figuras/q13d_roc.png`, `saidas/figuras/q13e_custo_limiar.png` |
| Q14 — SMC de risco e decisão | #11 | parte-C | Etapa 11 | `etapa-11-q14` | `src/q14_smc_risco.py`, `saidas/tabelas/q14*.csv`, `saidas/figuras/q14*.png` |
| Relatório técnico, parecer (Q15) e planilha Excel | #12 | relatorio | Etapa 12 | `etapa-12-relatorio` | `src/relatorio.py`, `src/textos_grupo.py`, `src/marcadores.py`, `src/checar_textos.py`, `src/planilha.py`, `relatorio/relatorio_tecnico.{md,docx,pdf}`, `relatorio/parecer_executivo.{md,docx,pdf}`, `relatorio/parecer_numeros.csv`, `saidas/resultados.xlsx` |
| Validação por outra IA | #13 | revisao-externa | Etapa 13 | `etapa-13-revisao-externa` | `revisao_externa/pacote_revisao.zip`, `revisao_externa/PROMPT_REVISAO.md`, `revisao_externa/LEIA-ME.md`, `revisao_externa/resposta_gemini-4-carbon.md`, `revisao_externa/triagem.md` |
| Memorial do Uso de IA | #14 | memorial | Etapa 14 | `etapa-14-memorial` | `src/memorial.py`, `memorial_ia/registro.json`, `memorial_ia/memorial.{md,docx,pdf}`, `memorial_ia/registro.xlsx`, `memorial_ia/anexos/` |
| Auditoria final e entrega | #15 | auditoria | Etapa 15 | `etapa-15-auditoria` | `auditoria/checklist_entrega.md`, pacote `Grupo4_AEDI.zip` |

A coluna "Prompt do roteiro" mostra a ordem prevista. O prompt efetivamente usado em cada etapa fica no registro da interação comentado na issue correspondente. Os nomes de arquivos são uma previsão e podem mudar na implementação. Se mudarem, a tabela será atualizada.

## Dependências entre etapas
- #2 → #3 → (#4 … #10): as análises da Parte B leem as bases geradas.
- #8 (Q11) e #10 (Q13) alimentam #11 (Q14), junto com os parâmetros de severidade estimados em `perdas.csv`.
- #11 → #12 (o parecer usa os resultados da Q14) → #13 → #14 → #15.
