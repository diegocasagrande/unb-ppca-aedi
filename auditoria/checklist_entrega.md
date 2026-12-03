# Auditoria final e entrega — Prova AEDI, Grupo 4

Resultado geral: **FALHA — há pendências; a entrega não foi fechada**

## 1. Reprodução em clone limpo

Status: **OK**

- Clone de https://github.com/diegocasagrande/unb-ppca-aedi (main, commit da7fd36) em pasta temporária, `.venv` novo com Python 3.13.18 e `pip install -r requirements.txt`.
- `playwright install chromium` falhou: a rede desta sessão bloqueou cdn.playwright.dev (HTTP 403). O PDF foi gerado com o Chrome do sistema (HeadlessChrome 158), a alternativa documentada no CLAUDE.md.
- `python main.py --grupo 4` rodou do início ao fim em 31,6 s, sem erro; checar_textos OK (relatório 17 páginas, parecer 1).
- SHA-256 das 5 bases idênticos aos versionados (unidades d25c28281642, ataques 45b72f1808ad, perdas 2c73b241bd05, painel_trimestral 2ec36b12821a, serie_mensal 166dda27a19a).
- saidas/tabelas: 47 arquivos, 0 diferentes byte a byte; saidas/figuras: 21 arquivos, 0 diferentes; saidas/resultados.json idêntico.
- Texto (pdftotext) de relatorio_tecnico.pdf e memorial.pdf idêntico. parecer_executivo.pdf: uma linha em branco a menos no início, mesmos tokens; o PDF versionado foi gerado com HeadlessChrome 136 e o da reprodução com HeadlessChrome 158.
- Diferem byte a byte (esperado, por carimbos de data e versão do renderizador): relatorio/*.docx, relatorio/*.pdf e saidas/resultados.xlsx.

## 2. Checklist do enunciado

| Item | Status | Evidência |
|---|---|---|
| 5 bases com as colunas mínimas | OK | colunas ausentes: nenhuma; ataques.csv tem a coluna auxiliar extra p_programado (documentada) |
| Contagens 24 / 288 / 36 | OK | unidades=24, painel_trimestral=288, serie_mensal=36; ataques=2965, perdas=1248 |
| Q1 a Q14 com todos os itens | OK | itens ausentes: nenhum (58 itens verificados) |
| Interpretação no contexto da ANDI em cada questão | OK | seções sem "Leitura do grupo": nenhuma; cada item traz também a interpretação técnica |
| Comparação estimado × verdadeiro onde é pedida | OK | questões verificadas [2, 6, 7, 8, 10, 11, 12, 13, 14]; sem evidência: nenhuma |
| Relatório com até 30 páginas | OK | relatorio_tecnico.pdf: 17 páginas |
| Parecer com 1 página e sem fórmulas | OK | parecer_executivo.pdf: 1 página(s); símbolos de fórmula encontrados: nenhum |
| Memorial com os 9 campos por interação | OK | 18 interações × 9 campos, todos não vazios |
| Memorial com anexos identificados | FALHA | 19 anexos + LEIA-ME.md; interações com commits sem anexo: [18] |
| Memorial com reflexão final do grupo | FALHA | reflexão em registro.json: '[A ESCREVER PELO GRUPO]' |
| Planilha Excel | OK | saidas/resultados.xlsx: 53 abas, inclui as 5 bases |
| Comando único | OK | `python main.py --grupo 4` gera bases, análises, relatório, parecer e planilha (ver reprodução em clone limpo) |

## 3. Consistência

| Item | Status | Evidência |
|---|---|---|
| Números do parecer conferem com resultados.json | OK | parecer_executivo.md idêntico ao re-renderizado a partir de resultados.json: True; marcadores inválidos ou números digitados: nenhum |
| Números das leituras (e do relatório) conferem com resultados.json | OK | relatorio_tecnico.md idêntico ao re-renderizado: True |
| Valores em R$ citados no memorial existem em resultados.json | FALHA | 91 valores distintos em R$; sem correspondência: ['R$ 0,42 mi', 'R$ 30 mi', 'R$ 35 mi', 'R$ 4.674.150,02', 'R$ 6.568.607,81', 'R$ 8 mi', 'R$ 8,91 mi', 'R$ 87.423.560,45', 'R$ 87.423.560,55', 'R$ 87.423.560,66'] |
| Datas consistentes entre documentos | OK | datas encontradas: {"relatório": ["09/12/2026"], "parecer": ["09/12/2026"], "memorial": ["02/12/2026", "09/12/2026", "30/11/2026"], "README": ["09/12/2026"]} |
| Páginas e figuras citadas | FALHA | figuras no relatório: 20 (arquivos em saidas/figuras: 21); relatório 17 páginas, parecer 1, memorial 44; citações nos textos: {"memorial": [["30", "páginas"], ["30", "páginas"], ["21", "figuras"], ["1", "página"], ["17", "páginas"], ["1", "página"], ["17", "páginas"], ["30", "páginas"], ["16", "páginas"], ["1", "página"], ["30", "páginas"], ["1", "página"], ["16", "páginas"], ["1", "página"], ["42", "páginas"], ["17", "páginas"], ["1", "página"], ["1", "página"]], "README": [["1", "página"], ["30", "páginas"]]} |
| Nenhuma marca "[RASCUNHO" | FALHA | 2 ocorrências: ['memorial_ia/memorial.md:1551: [RASCUNHO', 'memorial_ia/memorial.md:1565: [RASCUNHO'] |
| Nenhuma marca "PENDENTE" / "[A ESCREVER" | FALHA | 45 linhas com marca, todas em memorial_ia/memorial.md |
| Issues revisao-externa fechadas | OK | 7 issues ([13, 29, 30, 31, 32, 33, 34]); abertas: nenhuma |
| Cada apontamento da triagem tem desfecho | FALHA | 13 apontamentos; R01: decisão do grupo NÃO registrada; R02: decisão do grupo NÃO registrada; R03: corrigido (issue #29 fechada); R04: decisão do grupo NÃO registrada; R05: corrigido (issue #30 fechada); R06: corrigido (issue #31 fechada); R07: corrigido (issue #32 fechada); R08: corrigido (issue #33 fechada); R09: corrigido (issue #34 fechada); R10: refutado com evidência (765 caracteres); R11: refutado com evidência (549 caracteres); R12: refutado com evidência (591 caracteres); R13: decisão do grupo NÃO registrada. Sem desfecho: ['R01', 'R02', 'R04', 'R13'] (nenhum comentário na issue #13 responde à lista de 2026-12-02T23:34:22Z) |
