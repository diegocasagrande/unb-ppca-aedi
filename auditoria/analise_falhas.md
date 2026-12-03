# Analise das falhas da auditoria final

Resultado geral: **FALHA enquanto o ambiente de referencia não corresponder exatamente à versão fixada**. A tag, o ZIP e o release não foram criados, e a issue #15 continua aberta.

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

## Pendência ambiental real

- A reprodução formal final foi aprovada com Python 3.13.12.
- Enquanto essa versão não estiver disponível ou não for confirmada, não criar tag, ZIP ou release.
