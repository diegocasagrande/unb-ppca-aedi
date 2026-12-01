# Prova AEDI — ANDI: Risco Cibernético por Simulação de Monte Carlo (Grupo 4)

Trabalho da disciplina Análise Estatística de Dados e Informações (PPCA/UnB), Prof. João Carlos Félix Souza.
Entrega: 09/12/2026. O enunciado está em `prova/AEDI_Enunciado_Prova.pdf`, as regras de execução em `CLAUDE.md` e o plano (issues e etapas) em `PLANO.md`.

## Como rodar

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py --grupo 4            # pipeline completo
.venv/bin/python main.py --grupo 4 --sem-relatorio   # sem relatório, parecer e planilha
```

O comando único `python main.py --grupo 4` executa, em ordem, o gerador das bases (Parte A), as análises das Questões 2 a 13 (Parte B), a SMC de decisão da Questão 14 (Parte C) e a geração do relatório.

## Semente e reprodutibilidade

- A semente do gerador das bases é `202600 + grupo`. Para o **Grupo 4**, é **202604**.
- Rodar o código com essa semente recria exatamente as bases entregues.
- O fluxo aleatório do gerador das bases não é reaproveitado pelas análises. Cada análise que sorteia números usa a inicialização definida para a sua etapa (ver `CLAUDE.md`).
- Nível de significância padrão: α = 5%.

## Estrutura de pastas

| Pasta / arquivo | Conteúdo |
|---|---|
| `main.py` | Ponto de entrada; chama as etapas em ordem |
| `src/` | Código: `util.py` (caminhos, constantes, leitura e registro) e um módulo por etapa |
| `dados/` | Bases geradas pelo código |
| `saidas/resultados.json` | Todos os números citados no relatório |
| `saidas/tabelas/` | Tabelas em CSV |
| `saidas/figuras/` | Gráficos em PNG |
| `relatorio/` | Relatório técnico, parecer executivo (Q15) e planilha Excel |
| `memorial_ia/` | Memorial do Uso de IA; `memorial_ia/anexos/` guarda os anexos |
| `prova/` | Enunciado da prova |

## Entregáveis

1. Código do gerador (Parte A) e das análises (Partes B e C), executável com um único comando e a semente do grupo.
2. Bases geradas em `dados/`: `unidades.csv`, `ataques.csv`, `perdas.csv`, `painel_trimestral.csv` e `serie_mensal.csv`. O arquivo auxiliar `lambda_programado.csv` traz as taxas teóricas λ_{u,t} usadas na verificação. `sha256.json` guarda o hash de cada base, para conferir a reprodutibilidade. A coluna `p_programado` de `ataques.csv` é auxiliar, usada só na Q2 (fora da Parte B).
3. Relatório técnico de até 30 páginas, organizado pelas Questões 1 a 14 (`relatorio/`).
4. Parecer executivo de uma página, a Questão 15 (`relatorio/`).
5. Memorial do Uso de IA (`memorial_ia/`).
