# Análise das falhas da auditoria (02/12/2026)

Este arquivo comenta cada FALHA de `auditoria/checklist_entrega.md`, que é gerado por `python -m src.auditoria`. O resultado geral é **FALHA**. Por isso **não foram criados a tag `v1.0-grupo04`, o `grupo04.zip` nem o release**, e a issue #15 continua aberta.

## A. Pendências que só o grupo pode resolver

| # | Falha | Evidência | O que o grupo precisa fazer |
|---|---|---|---|
| A1 | Reflexão final do memorial | `memorial_ia/registro.json` → `"reflexao": "[A ESCREVER PELO GRUPO]"` | Escrever a reflexão (até uma página) e informar o texto, para entrar em `registro.json`. |
| A2 | Itens DECISÃO DO GRUPO sem desfecho | Triagem: R01, R02, R04 e R13. Nenhum comentário na issue #13 responde à lista (https://github.com/diegocasagrande/unb-ppca-aedi/issues/13#issuecomment-7362167515). O PR #35 foi aprovado com "Pendências do grupo: nenhuma". | Responder na issue #13, item a item, opção (a) ou (b). |
| A3 | "PENDENTE" nos campos Verificação e Decisão do memorial | 38 linhas "PENDENTE — preencher pelo grupo" copiadas literalmente dos registros das issues. Nas interações 03–18, o grupo deu a verificação no comentário "Revisão do grupo" do PR, que também está no memorial; nas interações 01 e 02 (sem PR), não há verificação. | Preencher a verificação e a decisão das interações 01 e 02. Para tirar o "PENDENTE" literal, editar os comentários de registro nas issues (o memorial copia o texto como está) e rodar de novo `python -m src.memorial coletar` e `gerar`. |
| A4 | Ferramentas não identificadas | Cabeçalho do memorial: a ferramenta, o modelo e a forma de acesso usados na preparação dos prompts (30/11/2026) não foram informados. Interações 15 e 17: o registro diz "GitHub Copilot (Copilot SDK no VS Code)", sem o modelo. | Informar esses dados. |
| A5 | Referências trocadas nos comentários de revisão do grupo | O PR #17 cita "issue #3", mas fecha a #2. O PR #36 cita "PR #14", mas a revisão é do PR #36, que fecha a issue #14. | Corrigir os comentários ou confirmar a intenção. |
| A6 | Uso de IA no PR #28 | O commit `22dfc84` ("Ajustes e leituras do grupo") não tem registro de interação com IA. | Confirmar se houve uso de IA. Se houve, registrar. |

## B. Itens que a IA pode corrigir quando o grupo autorizar

| # | Falha | Evidência | Correção proposta |
|---|---|---|---|
| B1 | Falta o anexo da interação 18 | Depois do merge do PR #36, só os passos 1 e 3 do memorial foram rodados de novo, como pedia o prompt da etapa 14. O passo 2 (anexos) não foi. | Rodar `python -m src.memorial anexos`, que gera `interacao-18_issue-14_memorial.patch`. |
| B2 | Uma figura gerada fica fora do relatório | `saidas/figuras/q14c_convergencia.png` existe, mas o relatório só mostra a Q14-c em tabela: são 20 figuras no relatório e 21 arquivos. | Incluir a figura na Q14-c do relatório, ou registrar que a tabela basta. O enunciado não exige figura na Q14-c. |

## C. Diferenças em textos históricos copiados literalmente no memorial (não se corrigem, se explicam)

O memorial copia os registros literalmente. Estes valores em R$ não vêm de `saidas/resultados.json`:

| Valor no memorial | Origem | Classificação |
|---|---|---|
| R$ 6.568.607,81 e R$ 4.674.150,02 | Registro da etapa 10 (interação 12) | **Erro da IA (Claude):** arredondamento manual. Os valores em `resultados.json` são 6.568.607,805 e 4.674.150,015, que o relatório formata como R$ 6.568.607,80 e R$ 4.674.150,01. A diferença é de 1 centavo; o relatório está consistente. |
| "21 figuras" | Registro da etapa 12 (interação 14) | **Erro da IA (Claude):** o relatório tem 20 figuras (ver B2). |
| R$ 35 mi | Registro da etapa 11 (interação 13): "cerca de R$ 35 mi" | Arredondamento declarado de R$ 34,93 mi. |
| R$ 87.423.560,45 / ,55 / ,66 | Registro da etapa 03 (interação 05) | Somas de conferência das derivadas, calculadas na hora e registradas como tal. Não estão em `resultados.json`. |
| R$ 0,42 mi e R$ 8,91 mi | Lista DECISÃO DO GRUPO da issue #13 (GitHub Copilot, item R04) | Cálculo hipotético da triagem, fora do pipeline. |
| R$ 30 mi e R$ 8 mi | Enunciado | Constantes: o limiar de perda e o custo do pacote. |
| "16 páginas" | Registros 14A e 14B (interações 15 e 16) | Número de páginas na época. O relatório passou a 17 páginas com as correções do PR #35. |
| "[RASCUNHO" (2 linhas) | Prompt e resposta da etapa 12 (interação 14) | Citação literal da instrução e da resposta, não uma marca esquecida. O texto final das leituras e do parecer não tem a marca (verificado por `checar_textos`). |

## D. Reprodução em clone limpo

- Tudo bate: os SHA-256 das bases, as 47 tabelas, as 21 figuras, o `resultados.json` e o texto do relatório e do memorial.
- `playwright install chromium` foi bloqueado pela rede desta sessão (HTTP 403 em cdn.playwright.dev). O PDF foi gerado com o Chrome do sistema, como prevê o `CLAUDE.md`.
- O texto do parecer em PDF tem uma linha em branco a menos, com os mesmos tokens. O arquivo versionado foi gerado com HeadlessChrome 136 e o da reprodução com HeadlessChrome 158.
