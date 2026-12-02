# Instruções para a Revisão Externa (Etapa 14B) — Gemini 4 Carbon

Este diretório contém o pacote e o prompt preparados na **Etapa 14A** (Issue `#13` — *Validação por outra IA*) para submeter o trabalho do Grupo 4 a uma revisão independente no **Gemini 4 Carbon**.

## 1. Passo a passo na outra IA (`Gemini 4 Carbon`)

1. Abra uma **conversa nova** no **Gemini 4 Carbon** (sem histórico anterior deste projeto).
2. **Anexe** o arquivo:
   - `revisao_externa/pacote_revisao.zip`
3. **Cole integralmente, sem editar nem resumir**, todo o conteúdo do arquivo:
   - `revisao_externa/PROMPT_REVISAO.md`
4. Envie a mensagem e aguarde a resposta completa.
5. Caso seja necessário enviar mensagens adicionais de esclarecimento (por exemplo, se a resposta truncar e você pedir para continuar), **anote literalmente cada mensagem enviada, na ordem exata**.

## 2. Onde e como salvar a resposta

Salve o resultado em:

```text
revisao_externa/resposta_gemini-4-carbon.md
```

Regras obrigatórias para o arquivo `revisao_externa/resposta_gemini-4-carbon.md`:
- No **topo do arquivo**, registre os metadados da interação para auditoria no Memorial do Uso de IA:
  ```markdown
  # Resposta da revisão externa — Gemini 4 Carbon

  - **Ferramenta e modelo:** Gemini 4 Carbon (<informar forma exata de acesso: ex. chat web / app / API>)
  - **Data:** <DD/MM/AAAA>
  - **Responsável:** Silvio Sznifer (ou o nome de quem efetivamente conduziu a revisão)
  - **Mensagens adicionais de esclarecimento (na ordem):** nenhuma (ou transcrever literalmente cada mensagem adicional enviada)

  ---
  ```
- Logo abaixo do separador `---`, cole o **texto INTEGRAL da resposta gerada pelo Gemini 4 Carbon, sem editar, cortar ou corrigir nada**.
- Se a interface usada permitir exportar a conversa completa (PDF, HTML, JSON ou link compartilhável), salve também essa exportação nesta pasta `revisao_externa/` para compor os anexos do Memorial.

## 3. Próximo passo (Etapa 14C)

Assim que `revisao_externa/resposta_gemini-4-carbon.md` estiver salvo no repositório, retorne ao assistente de código para executar o **Prompt 14C (Triagem e correções)**:
- registro da interação com o `Gemini 4 Carbon` na Issue `#13`;
- verificação independente de cada apontamento (`R01`, `R02`, …) em `revisao_externa/triagem.md` (`CONFIRMADO`, `REFUTADO`, `DECISÃO DO GRUPO` ou `NÃO VERIFICÁVEL`);
- abertura de issues/commits específicos para eventuais erros confirmados e abertura do Pull Request da Etapa 14 (`Closes #13`).
