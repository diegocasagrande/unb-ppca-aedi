# Regras do projeto (Prova AEDI — Grupo 4)

## Requisitos
- O enunciado (AEDI_Enunciado_Prova.pdf) é a fonte dos requisitos. Grupo 4, semente 202604.
- Um único comando roda tudo: `python main.py --grupo 4`.
- α = 5%. Toda resposta numérica vem com interpretação no contexto da ANDI. Sempre que a questão pedir, compare o estimado com o parâmetro programado.
- Não invente resultados, validações, decisões, responsáveis, prompts ou anexos. Todo número citado em texto deve vir de saidas/resultados.json ou das tabelas.
- Os prompts trazem valores de referência de uma versão anterior. Se um resultado divergir, investigue a especificação e relate. Nunca ajuste o código para forçar o número e nunca escreva números à mão.
- Mudanças cirúrgicas; preserve as decisões já registradas. Se código, README e relatório entrarem em conflito, pare e mostre o conflito com evidência.
- Cada análise que sorteia números usa o fluxo determinístico especificado no prompt correspondente. Preserve exatamente a inicialização definida para cada etapa (por exemplo, Q1-b usa a semente 202604; Q7, Q11, Q13 e Q14 usam os fluxos compostos indicados nos prompts). Não imponha `default_rng([202604, k])` a uma etapa que especifica outra semente e nunca reaproveite o fluxo do gerador das bases.

## Ambiente (versões fixadas em requirements.txt)
- Python 3.13 (validado com 3.13.18), em ambiente virtual `.venv`.
- numpy==2.5.5, pandas==3.1.2, scipy==1.18.1, matplotlib==3.11.2, statsmodels==0.15.0, scikit-learn==1.9.1, openpyxl==3.1.5, playwright==1.65.2, pypdf==7.2.0.
- Ferramentas externas do relatório: pandoc (validado com 3.1.3) e um Chromium para o Playwright (o do `playwright install chromium` ou, na falta dele, o Chrome/Chromium do sistema).
- matplotlib com backend Agg (sem janela). Para mudar uma versão, atualize requirements.txt e esta seção no mesmo commit.
- Reprodutibilidade: bases CSV byte a byte; resultados.json e tabelas até tolerância relativa de 10⁻⁶; PNG, PDF, DOCX e XLSX sem exigência de igualdade byte a byte (registre o renderizador do PDF). As saídas versionadas devem ser geradas neste ambiente de referência.

## Fluxo de trabalho por etapa (issues, commits e PR)
Cada prompt de etapa diz qual issue atende. Ao fim de cada etapa, faça SEMPRE este fechamento:
1. Comece de main atualizada (git pull) e crie a branch etapa-NN-<assunto>.
2. Rode a validação pedida no prompt e o pipeline afetado. Registre os números-chave obtidos.
3. Faça commits pequenos, com mensagem em português e o número da issue: "feat(q11): regressão múltipla (#9)".
4. Faça push e abra PR com `gh pr create`: título igual ao da etapa, corpo com o resumo e "Closes #N". NÃO faça merge.
5. Comente na issue, com `gh issue comment`, o REGISTRO DA INTERAÇÃO neste formato exato:
   ### Registro da interação — <etapa>
   - Ferramenta: <nome, modelo exato e forma de acesso, por exemplo "Claude Code (claude-opus-5-5) no VS Code">
   - Data e responsável: <saída de `date +%d/%m/%Y`> · <nome informado no prompt>
   - Questão atendida: <Qx-itens>
   - Exigência feita à IA: <o que precisava ser resolvido>
   - Prompt: <o texto INTEGRAL do prompt desta etapa, copiado literalmente num bloco de código, sem resumir>
   - Prompts de correção/refinamento: <cada mensagem adicional do usuário nesta etapa, na ordem e literal; "nenhum" se não houver>
   - Resposta obtida: <síntese da solução; arquivos criados ou alterados; SHAs dos commits; link do PR>
   - Resultados-chave: <números obtidos e comparação com os valores de referência>
   - Erros da IA: <erros da própria IA nesta etapa e como foram corrigidos; "nenhum identificado" se for o caso>
   - Verificação do grupo: PENDENTE — preencher pelo grupo
   - Decisão do grupo: PENDENTE — preencher pelo grupo
6. Marque na issue os itens do checklist que foram cumpridos. Responda ao usuário com: arquivos alterados, resultados, PR e próximos passos. Depois pare.
- Se o usuário mandar correções durante a etapa, acrescente-as literalmente ao registro antes de encerrar.
