# Analise das falhas da auditoria final

Resultado geral: **FALHA**. A tag, o ZIP e o release nao foram criados, e a issue #15 continua aberta.

## Reproducao em clone limpo

- O pipeline terminou sem erro em 39,5 s em uma reproducao de `main`.
- As 5 bases CSV ficaram iguais byte a byte.
- 23 tabelas e 2 figuras diferiram byte a byte em relaçao ao repositório neste ambiente.
- `saidas/resultados.json` tambem diferiu no clone; os numeros exibidos nao mudaram.
- O ambiente disponivel foi Python 3.12.3, nao Python 3.13.18. O Chromium 159 do Playwright foi instalado com sucesso.

## Falhas documentais

1. R01 e R02 nao estao registrados no texto do relatório com as ressalvas exigidas.
2. R04 nao registra `sigma_k` historico como hipotese conservadora.
3. `src/memorial.py` reescreve tres textos coletados em vez de preservar o registro literal.
4. A reflexao do memorial contradiz os registros:
   - cita Claude Code, enquanto os registros informam Claude no app Claude;
   - atribui a auditoria ao Copilot, enquanto o registro identifica Claude no app Claude;
   - nao deve dizer que os resultados mudaram.
5. A figura `q14c_convergencia.png` esta fora do relatório, embora existam 21 arquivos de figura e o texto cite 20.
6. `relatorio/relatorio_tecnico.html` e `.css` estao versionados.
7. O registro da auditoria e a interacao 18/19/20 precisam ser incorporados ao memorial; o registro desta auditoria ainda nao existe em `registro.json`.

## Itens classificados como historicos

- Os marcadores PENDENTE e RASCUNHO encontrados sao principalmente citacoes literais de registros publicados.
- Nenhuma pendencia ativa aparece em `memorial_ia/registro.json`.
- Os valores em R$ foram separados em valores conferidos, arredondamentos historicos, somas derivadas, constantes do enunciado e hipoteses da triagem.

## Pendencias reais

- Resolver R01, R02 e R04 no texto do relatório.
- Corrigir a literalidade do memorial e a reflexao.
- Incluir ou explicar a figura de convergencia.
- Remover HTML/CSS temporarios e ajustar o `.gitignore`.
- Definir formalmente o ambiente de referencia para a reproducao.
- Registrar a auditoria na Issue #15 e inclui-la no memorial.

Nenhuma das pendencias acima autoriza criar tag, ZIP ou release.
