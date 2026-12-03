# Auditoria final e entrega — Prova AEDI, Grupo 4

Resultado geral: **FALHA — há pendências; a entrega não foi fechada**

## 1. Reprodução em clone limpo

Status: **FALHA**

- git clone -b etapa-correcao-pendencias-auditoria em diretório vazio; python main.py --grupo 4 com rc=0 em 27,9 s
- ambiente reproduzido: Python 3.13.12, packages de requirements.txt e Playwright/Chromium 159
- Python 3.13.18 fixado no projeto não estava disponível para download nesta máquina
- bases CSV: 5 arquivos; diferenças byte a byte: 0
- saidas/tabelas: 47 arquivos; diferenças byte a byte: 0
- saidas/figuras: 21 arquivos; diferenças byte a byte: 0
- saidas/resultados.json: diferenças byte a byte: 0
- relatório, parecer e memorial PDF: texto extraído idêntico ao candidato na reprodução
- DOCX e XLSX podem diferir por metadados/compactação e não são exigidos byte a byte

## 2. Checklist do enunciado

| Item | Status | Evidência |
|---|---|---|
| 5 bases com as colunas mínimas | OK | colunas ausentes: nenhuma; ataques.csv tem a coluna auxiliar extra p_programado (documentada) |
| Contagens 24 / 288 / 36 | OK | unidades=24, painel_trimestral=288, serie_mensal=36; ataques=2965, perdas=1248 |
| Q1 a Q14 com todos os itens | OK | itens ausentes: nenhum (58 itens verificados) |
| Interpretação no contexto da ANDI em cada questão | OK | seções sem "Leitura do grupo": nenhuma; cada item traz também a interpretação técnica |
| Comparação estimado × verdadeiro onde é pedida | OK | questões verificadas [2, 6, 7, 8, 10, 11, 12, 13, 14]; sem evidência: nenhuma |
| Relatório com até 30 páginas | OK | relatorio_tecnico.pdf: 18 páginas |
| Parecer com 1 página e sem fórmulas | OK | parecer_executivo.pdf: 1 página(s); símbolos de fórmula encontrados: nenhum |
| Memorial com os 9 campos por interação | OK | 22 interações × 9 campos, todos não vazios |
| Memorial com anexos identificados | OK | 23 anexos + LEIA-ME.md; interações com commits sem anexo: nenhuma |
| Memorial com reflexão final do grupo | OK | reflexão em registro.json: 'O uso combinado de diferentes IAs foi útil para acelerar a implementação, a docu' |
| Planilha Excel | OK | saidas/resultados.xlsx: 53 abas, inclui as 5 bases |
| Comando único | OK | `python main.py --grupo 4` gera bases, análises, relatório, parecer e planilha (ver reprodução em clone limpo) |

## 3. Consistência

| Item | Status | Evidência |
|---|---|---|
| Números do parecer conferem com resultados.json | OK | parecer_executivo.md idêntico ao re-renderizado a partir de resultados.json: True; marcadores inválidos ou números digitados: nenhum |
| Números das leituras (e do relatório) conferem com resultados.json | OK | relatorio_tecnico.md idêntico ao re-renderizado: True |
| Valores em R$ do memorial conferidos e classificados | OK | 93 valores distintos em R$; 83 conferem com resultados.json; R$ 0,42 mi: hipótese da triagem (R04, lista DECISÃO DO GRUPO da issue #13; cálculo fora do pipeline); R$ 30 mi: constante literal do enunciado (limiar de perda); R$ 35 mi: arredondamento histórico declarado ("cerca de", registro da interação 13; resultados.json = R$ 34,93 mi); R$ 4.674.150,02: arredondamento histórico (registro da interação 12; nota de correção: resultados.json = 4.674.150,015); R$ 6.568.607,81: arredondamento histórico (registro da interação 12; nota de correção: resultados.json = 6.568.607,805); R$ 8 mi: constante literal do enunciado (custo do pacote); R$ 8,91 mi: hipótese da triagem (R04, lista DECISÃO DO GRUPO da issue #13; cálculo fora do pipeline); R$ 87.423.560,45: soma derivada (conferência das derivadas, registro da interação 05: soma do painel); R$ 87.423.560,55: soma derivada (conferência das derivadas, registro da interação 05: soma da série); R$ 87.423.560,66: soma derivada (conferência das derivadas, registro da interação 05: soma de perdas.csv). Não documentados: nenhum |
| Datas consistentes entre documentos | OK | datas encontradas: {"relatório": ["09/12/2026"], "parecer": ["09/12/2026"], "memorial": ["02/12/2026", "09/12/2026", "30/11/2026"], "README": ["09/12/2026"]} |
| Páginas e figuras citadas | OK | figuras no relatório: 21 (arquivos em saidas/figuras: 21); relatório 18 páginas, parecer 1, memorial 48; citações nos textos: {"memorial": [["30", "páginas"], ["30", "páginas"], ["21", "figuras"], ["1", "página"], ["17", "páginas"], ["1", "página"], ["17", "páginas"], ["21", "figuras"], ["21", "figuras"], ["30", "páginas"], ["16", "páginas"], ["1", "página"], ["30", "páginas"], ["1", "página"], ["16", "páginas"], ["1", "página"], ["30", "páginas"], ["1", "página"], ["2", "figuras"], ["17", "páginas"], ["1", "página"], ["42", "páginas"], ["17", "páginas"], ["1", "página"], ["1", "página"]], "README": [["1", "página"], ["30", "páginas"]]} |
| Marcas PENDENTE/[RASCUNHO]: só histórico literal fora da lista de pendências | OK | histórico literal (citação de registros publicados): PENDENTE em 37 linhas, [RASCUNHO em 3 linhas, [A ESCREVER em 2 linhas; campos ausentes de registro incompleto (listados como pendência): 0; marcas atuais fora da lista de pendências: nenhuma |
| Sem pendências atuais no memorial | OK | 0 pendências em registro.json:  |
| Issues revisao-externa fechadas | OK | 7 issues ([13, 29, 30, 31, 32, 33, 34]); abertas: nenhuma |
| Cada apontamento da triagem tem desfecho | OK | 13 apontamentos; R01: decisão do grupo registrada; R02: decisão do grupo registrada; R03: corrigido (issue #29 fechada); R04: decisão do grupo registrada; R05: corrigido (issue #30 fechada); R06: corrigido (issue #31 fechada); R07: corrigido (issue #32 fechada); R08: corrigido (issue #33 fechada); R09: corrigido (issue #34 fechada); R10: refutado com evidência (765 caracteres); R11: refutado com evidência (549 caracteres); R12: refutado com evidência (591 caracteres); R13: decisão do grupo registrada |

## 4. Entrega: decisões, integridade e resíduos

| Item | Status | Evidência |
|---|---|---|
| Decisões do grupo (issue #13) refletidas no relatório | OK | R13: manter o parecer — nada a mudar. Sem registro no relatório: nenhuma |
| Memorial é cópia literal dos registros | OK | src/memorial.py reescreve o texto coletado depois da coleta: nenhuma substituição |
| Sem arquivos temporários versionados | OK | arquivos intermediários da conversão versionados: nenhum (o converter os apaga ao terminar) |
| Todos os registros de interação estão no memorial e completos | OK | registros fora do memorial: nenhum (a auditoria, issue #15, entra no memorial quando for concluída) |
| Reflexão coerente com os registros (texto do grupo; a IA não altera) | OK | sem conflito detectado |
