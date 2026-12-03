# Análise das falhas da auditoria final (issue #15)

Branch `etapa-correcoes-auditoria`, a partir de `main` em 33dc416. Os números abaixo vêm de
`auditoria/auditoria.json` e de `auditoria/checklist_entrega.md`, gerados por
`python -m src.auditoria --clone-limpo <json>`.

## 1. Resultado

- Reprodução em clone limpo do branch: **OK**.
  - Bases CSV iguais byte a byte.
  - `saidas/tabelas`, `saidas/figuras` e `saidas/resultados.json` sem diferença.
  - Só DOCX, PDF e XLSX diferem, e a política de reprodutibilidade não exige igualdade byte a byte nesses formatos.
- Checklist e consistência: todos os itens OK, exceto **"Sem pendências atuais no memorial"**.
- Resultado geral: **FALHA**, apenas por pendências que dependem do grupo (seção 4). Por isso, a tag `v1.0-grupo04` e a release não foram criadas, e a issue #15 continua aberta.

## 2. Classificação das marcas no memorial

| Classe | Onde | Quantidade | Tratamento |
|---|---|---|---|
| PENDENTE literal histórico | Registros publicados nas issues e citados literalmente (Verificação/Decisão "PENDENTE — preencher pelo grupo" e listas de pendências de versões anteriores) | 38 linhas | Mantido: é cópia literal. Os comentários das issues #10 e #12 não foram alterados. |
| [RASCUNHO literal histórico | Registros publicados que citam a marca de rascunho | 2 linhas | Mantido como cópia literal. |
| [A ESCREVER literal histórico | Prompt e registro da interação 18 (memorial), que pediam a marca "[A ESCREVER PELO GRUPO]" | 2 linhas | Mantido como cópia literal. A seção de reflexão atual traz o texto aprovado. |
| PENDENTE atual | Campos ausentes no registro da interação 19 (Resposta obtida, Erros da IA, Prompt) | 3 linhas | Listado como pendência real (seção 4). |
| Texto novo aprovado | Reflexão final, com o texto fornecido e aprovado pelo grupo no prompt desta etapa | 1 seção | Inserido sem alteração (`REFLEXAO` em `src/memorial.py`). |

## 3. Classificação dos valores em R$ do memorial

Foram encontrados 93 valores distintos em R$. Destes, 83 conferem com `resultados.json`. Os demais estão classificados abaixo:

- **Arredondamento histórico** (registro da interação 12): R$ 6.568.607,81 e R$ 4.674.150,02.
  - `resultados.json` traz 6.568.607,805 e 4.674.150,015.
  - O registro foi mantido literal e recebeu "Nota de correção posterior".
- **Arredondamento histórico declarado** ("cerca de", registro da interação 13): R$ 35 mi. `resultados.json` traz R$ 34,93 mi.
- **Constantes literais do enunciado:** R$ 30 mi (limiar de perda) e R$ 8 mi (custo do pacote).
- **Somas derivadas** (conferência das derivadas, registro da interação 05): R$ 87.423.560,45, 87.423.560,55 e 87.423.560,66. São as somas do painel, da série e de `perdas.csv`.
- **Hipóteses da triagem** (R04, lista DECISÃO DO GRUPO da issue #13, cálculo fora do pipeline): R$ 0,42 mi e R$ 8,91 mi.
- **Não documentados:** nenhum.

## 4. Pendências reais restantes (dependem do grupo)

1. **Interação 19** ([comentário na issue #14](https://github.com/diegocasagrande/unb-ppca-aedi/issues/14#issuecomment-7363836760)): o registro está incompleto. Faltam Resposta obtida, Erros da IA e Prompt. Só o responsável pela interação pode completá-lo.
2. **Interação 19:** a Verificação e a Decisão do grupo não foram preenchidas.
3. **Interação 19:** o registro não informa os commits. O commit c43ee4d ("decisoes", 02/12/2026) altera os arquivos citados na exigência, e o responsável precisa confirmar.
4. **Commit 33dc416** ("ajustes", 02/12/2026): não há registro de interação. O grupo deve informar se houve uso de IA.

## 5. Falhas das auditorias anteriores e como foram tratadas

| Falha anterior | Tratamento neste branch |
|---|---|
| Decisões R01, R02 e R04 sem registro no relatório | Ressalvas inseridas em `src/relatorio.py`, com números por marcadores. Na Q12: R01 (t = 28 na tendência é hipótese sensível) e R02 (a banda é uma aproximação, sem a incerteza da reta e sem a covariância). Na Q14: R04 (σ_k histórico como hipótese conservadora, com a sensibilidade de ±20% do item f). R13: o parecer foi mantido. |
| Figura q14c gerada mas não citada | Incluída no relatório (21 figuras, 21 arquivos). |
| Memorial reescrevia o texto coletado (substituições de c43ee4d) | Substituições removidas. Os registros ficam literais e recebem "Nota de correção posterior", calculada a partir de `resultados.json`. |
| Interação 18 sem entrada e 14C sem registro | A interação 18 entrou com o anexo. A 14C entrou como interação 19, com os campos literais, e os campos ausentes estão marcados e listados. |
| HTML/CSS temporários versionados | Removidos e incluídos no `.gitignore`. |
| Saídas regeneradas fora do ambiente de referência | Regeneradas no ambiente de referência; ficaram idênticas byte a byte às de da7fd36. A política está documentada no README e no CLAUDE.md. |

## 6. Erros do verificador corrigidos nesta etapa

- A regra de marcas excluía "[A ESCREVER" do teste de cópia literal. Com isso, as duas citações no prompt e no registro da interação 18 contavam como marcas atuais. Agora são tratadas como as demais marcas literais. Os campos ausentes de registro incompleto passaram a ser contados como pendências listadas.
- A regra de R02 exigia a expressão exata "incerteza da reta", e o relatório escreve "incerteza de estimação da reta". Agora é uma expressão regular, que também exige "covariância". O texto do relatório não foi alterado para atender à regra.
