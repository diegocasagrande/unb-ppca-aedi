# Análise das falhas da auditoria — terceira execução, 02/12/2026 (main em `33dc416`)

`auditoria/checklist_entrega.md` é gerado por `python -m src.auditoria`. São 17 itens OK e 9 FALHA. O resultado geral continua **FALHA**. Por isso o passo 4 do prompt da auditoria (tag `v1.0-grupo04`, `grupo04.zip` e release) **não foi executado**, e a issue #15 continua aberta.

## Resolvido pelo grupo desde a execução anterior

O commit `33dc416` ("ajustes") preencheu, direto em `src/memorial.py`:
- a ferramenta usada na preparação dos prompts: Gemini 4 Carbon (VS Code);
- o modelo do GitHub Copilot: Claude Opus 5.5;
- a declaração do grupo, os responsáveis, a síntese das decisões da issue #13 e a confirmação de uso de IA no PR #28;
- a verificação e a decisão das interações 01 e 02.

Também saiu a pendência sobre a referência do PR #17. A triagem tem desfecho para os 13 apontamentos.

## Falhas atuais

| # | Falha | Evidência | Quem resolve |
|---|---|---|---|
| 1 | As decisões R01, R02 e R04 pedem texto no relatório, que ainda não existe | Na Q12 de `relatorio_tecnico.md` não há "hipótese sensível" (R01) nem "aproximação … sem a incerteza da reta" (R02). Na Q14 não há "aproximação conservadora" para σ_k (R04). As próprias decisões dizem "o relatório deverá registrar/informar". | O grupo escreve, nas leituras da Q12 e da Q14 em `src/textos_grupo.py`, ou autoriza a IA a acrescentar ao texto técnico. |
| 2 | O memorial não é cópia literal | `src/memorial.py` continua substituindo, depois da coleta, ",81" → ",80", ",02" → ",01" e "21 figuras" → "20 figuras". Os comentários de origem nas issues #10 e #12 não foram alterados. | Grupo: manter o literal (os erros já estão em "Erros da IA") ou corrigir na fonte. |
| 3 | A reflexão conflita com os registros | Ela cita "Claude Code", mas o cabeçalho e os registros dizem "Claude (claude-opus-5-5) no app Claude". Atribui a auditoria ao GitHub Copilot, mas o registro da issue #15 diz Claude. Diz que "os resultados mudaram", mas nenhum número exibido mudou: as diferenças ficam abaixo de 10⁻⁷. | Grupo (o texto é dele). |
| 4 | Registros de interação fora do memorial | São três: o registro 18 (memorial, issue #14), que está no PR #38 mas não foi para a `main`; o registro "Etapa 14C" (issue #14), incompleto, que termina em "- Prompt:"; e o registro da auditoria (issue #15), que entra quando ela for concluída. O cabeçalho ainda diz "interações 15–17". | O grupo completa o 14C. A IA inclui o 18 e o 14C e roda de novo os passos 1–3 do memorial. |
| 5 | "PENDENTE" no memorial (33 linhas) | São o "PENDENTE — preencher pelo grupo" literal dos registros das issues, nas interações em que o grupo verificou no PR. Nas interações 01 e 02, a verificação foi preenchida no código, sem comentário de origem no GitHub. | Grupo: editar os comentários de registro nas issues, ou aceitar e documentar que a verificação está nos comentários de revisão dos PRs. |
| 6 | "[RASCUNHO" no memorial (2 linhas) | São citações literais do prompt e da resposta da etapa 12, não marcas esquecidas. | Grupo decide se aceita. |
| 7 | Valores em R$ do memorial fora de `resultados.json` | R$ 35 mi ("cerca de"), as somas de conferência R$ 87.423.560,45 / ,55 / ,66, o hipotético da R04 (R$ 0,42 mi e R$ 8,91 mi) e as constantes do enunciado (R$ 30 mi e R$ 8 mi). | São explicados. O grupo aceita ou pede ajuste. |
| 8 | Figura de convergência fora do relatório | O relatório tem 20 figuras para 21 arquivos; falta `q14c_convergencia.png`. | IA, com autorização: incluir a figura na Q14-c. |
| 9 | Arquivos temporários versionados | `relatorio/relatorio_tecnico.html` e `.css`, desde `c43ee4d`. | IA, com autorização: remover e pôr no `.gitignore`. |
| — | Clone limpo não reproduz byte a byte | As bases são idênticas, e o texto do relatório e do memorial também. Diferem byte a byte 24 tabelas, 21 figuras e o `resultados.json` (no máximo 2×10⁻⁸ relativo; nenhum número exibido muda), porque `c43ee4d` regerou os arquivos em outro ambiente. O parecer tem uma linha em branco a menos, com os mesmos tokens. | Grupo: escolher o ambiente de referência; a IA regera e ajusta o README. |

Os PRs #37 e #38 (auditorias anteriores) ficaram desatualizados em relação a `c43ee4d` e `33dc416`. O grupo deve fechá-los.
