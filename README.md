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

O relatório precisa de duas ferramentas externas: **pandoc** (md → docx/html) e um **Chromium** para o Playwright (html → pdf A4). Use `.venv/bin/playwright install chromium` ou deixe o código usar o Chrome/Chromium instalado no sistema.

Ambiente de referência aprovado pelo grupo: **Python 3.13.12**, com as dependências fixadas em `requirements.txt`, em `.venv`, e Chromium do Playwright ou Chrome/Chromium do sistema. As cinco bases CSV devem ser iguais byte a byte; tabelas e `resultados.json` seguem a política de precisão registrada no projeto; DOCX/PDF/XLSX não são exigidos byte a byte por conterem metadados e artefatos internos do renderizador.

`main.py` termina rodando `src/checar_textos.py`, que falha se algum template de `src/textos_grupo.py` citar uma chave inexistente em `saidas/resultados.json`, se houver número digitado fora dos marcadores, se o parecer passar de 1 página ou se o relatório passar de 30.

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
| `relatorio/` | `relatorio_tecnico.{md,docx,pdf}`, `parecer_executivo.{md,docx,pdf}` (Q15) e `parecer_numeros.csv` (cada número do parecer com a chave de origem) |
| `saidas/resultados.xlsx` | Planilha Excel com as 5 bases e todas as tabelas de `saidas/tabelas/`, uma aba por arquivo |
| `memorial_ia/` | Memorial do Uso de IA: `registro.json` (fonte única), `memorial.{md,docx,pdf}`, `registro.xlsx` e `anexos/` |
| `prova/` | Enunciado da prova |

## Entregáveis

1. Código do gerador (Parte A) e das análises (Partes B e C), executável com um único comando e a semente do grupo.
2. Bases geradas em `dados/`: `unidades.csv`, `ataques.csv`, `perdas.csv`, `painel_trimestral.csv` e `serie_mensal.csv`. O arquivo auxiliar `lambda_programado.csv` traz as taxas teóricas λ_{u,t} usadas na verificação. `sha256.json` guarda o hash de cada base, para conferir a reprodutibilidade. A coluna `p_programado` de `ataques.csv` é auxiliar, usada só na Q2 (fora da Parte B).
3. Relatório técnico de até 30 páginas, organizado pelas Questões 1 a 14 (`relatorio/relatorio_tecnico.pdf`, também em .docx e .md).
4. Parecer executivo de uma página, a Questão 15 (`relatorio/parecer_executivo.pdf`, também em .docx e .md).

Todo número do relatório e do parecer é lido de `saidas/resultados.json` por marcadores `{{chave|formato}}` (`src/marcadores.py`). As seções "Leitura do grupo" e o parecer revisados pelo grupo ficam em `src/textos_grupo.py`; o validador reprova marcas de rascunho nesses templates. Os PDFs, DOCX e o XLSX carregam carimbos de data internos, então não são idênticos byte a byte entre execuções; as cinco bases CSV em `dados/` são idênticas byte a byte (`dados/sha256.json`), enquanto `saidas/resultados.json` e tabelas derivadas são reprodutíveis até a última casa de ponto flutuante IEEE-754 (~10⁻¹⁶, 1 ULP em rotinas matriciais/iterativas), sem alterar nenhum valor formatado nos documentos.
5. Memorial do Uso de IA (`memorial_ia/memorial.{md,docx,pdf}` e `memorial_ia/registro.xlsx`, com os anexos em `memorial_ia/anexos/`).

O memorial não roda pelo `main.py`, porque lê os registros no GitHub. Ele é gerado por `src/memorial.py`, com `gh` autenticado:

O `registro.json` preserva o texto original. As versões geradas omitem o marcador de preenchimento da issue quando o comentário de revisão do grupo já responde explicitamente ao campo correspondente. Nos prompts das interações 01, 14, 17 e 22 e na resposta da interação 14, as omissões de marcas históricas são sinalizadas no texto, com indicação da fonte integral.

```bash
.venv/bin/python -m src.memorial coletar   # memorial_ia/registro.json, fonte única, copiada dos registros das issues e PRs
.venv/bin/python -m src.memorial anexos    # memorial_ia/anexos/: patches dos commits de cada interação e LEIA-ME.md
.venv/bin/python -m src.memorial gerar     # memorial.md → memorial.docx e memorial.pdf; registro.xlsx
.venv/bin/python -m src.memorial validar   # confere se os 4 formatos têm o mesmo conteúdo e lista as pendências
```
