# Auditoria final e entrega — Prova AEDI, Grupo 4

Resultado geral: **FALHA — há pendências; a entrega não foi fechada**

## 1. Reprodução em clone limpo

Status: **FALHA**

- Reexecução em 02/12/2026: clone da main atual (commit 33dc416 "ajustes"), `.venv` novo com Python 3.13.18, `pip install -r requirements.txt`; `playwright install chromium` bloqueado pela rede da sessão (HTTP 403 em cdn.playwright.dev), PDF gerado com o Chrome do sistema (HeadlessChrome 158).
- `python main.py --grupo 4` rodou do início ao fim em 32,7 s, sem erro; checar_textos OK (relatório 17 páginas, parecer 1).
- SHA-256 das 5 bases: idênticos aos versionados (d25c2828…, 45b72f18…, 2c73b241…, 2ec36b12…, 166dda27…).
- Tabelas: 24 de 47 diferem byte a byte do versionado; maior diferença relativa em valores numéricos 2,0×10⁻⁸ (shapiro_p em q06c_lognormal.csv); nenhum número exibido muda.
- saidas/resultados.json: 470 valores diferem, só 4 acima de 10⁻¹² em termos relativos; o maior é F − t² (−6,5×10⁻¹³ contra −6,8×10⁻¹³, zero numérico) e depois shapiro_p (2,0×10⁻⁸).
- Figuras: as 21 diferem byte a byte do versionado.
- Causa: o commit c43ee4d (mantido em 33dc416) regenerou tabelas, figuras e resultados.json em outro ambiente (outra build de scipy/LAPACK e matplotlib); a main anterior (da7fd36) era reproduzida byte a byte por este ambiente.
- Texto (pdftotext) de relatorio_tecnico.pdf e memorial.pdf idêntico ao versionado; parecer_executivo.pdf: uma linha em branco a menos, mesmos tokens (HeadlessChrome 136 × 158).
- A execução apagou relatorio/relatorio_tecnico.html e relatorio/relatorio_tecnico.css, que estão versionados desde c43ee4d (resíduos da conversão).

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
| Memorial com os 9 campos por interação | OK | 17 interações × 9 campos, todos não vazios |
| Memorial com anexos identificados | OK | 19 anexos + LEIA-ME.md; interações com commits sem anexo: nenhuma |
| Memorial com reflexão final do grupo | OK | reflexão em registro.json: 'O uso combinado de diferentes IAs foi útil para acelerar implementação, document' |
| Planilha Excel | OK | saidas/resultados.xlsx: 53 abas, inclui as 5 bases |
| Comando único | OK | `python main.py --grupo 4` gera bases, análises, relatório, parecer e planilha (ver reprodução em clone limpo) |

## 3. Consistência

| Item | Status | Evidência |
|---|---|---|
| Números do parecer conferem com resultados.json | OK | parecer_executivo.md idêntico ao re-renderizado a partir de resultados.json: True; marcadores inválidos ou números digitados: nenhum |
| Números das leituras (e do relatório) conferem com resultados.json | OK | relatorio_tecnico.md idêntico ao re-renderizado: True |
| Valores em R$ citados no memorial existem em resultados.json | FALHA | 91 valores distintos em R$; sem correspondência: ['R$ 0,42 mi', 'R$ 30 mi', 'R$ 35 mi', 'R$ 8 mi', 'R$ 8,91 mi', 'R$ 87.423.560,45', 'R$ 87.423.560,55', 'R$ 87.423.560,66'] |
| Datas consistentes entre documentos | OK | datas encontradas: {"relatório": ["09/12/2026"], "parecer": ["09/12/2026"], "memorial": ["02/12/2026", "09/12/2026", "30/11/2026"], "README": ["09/12/2026"]} |
| Páginas e figuras citadas | FALHA | figuras no relatório: 20 (arquivos em saidas/figuras: 21); relatório 17 páginas, parecer 1, memorial 42; citações nos textos: {"memorial": [["30", "páginas"], ["30", "páginas"], ["20", "figuras"], ["1", "página"], ["17", "páginas"], ["1", "página"], ["17", "páginas"], ["30", "páginas"], ["16", "páginas"], ["1", "página"], ["30", "páginas"], ["1", "página"], ["16", "páginas"], ["1", "página"], ["1", "página"], ["1", "página"]], "README": [["1", "página"], ["30", "páginas"]]} |
| Nenhuma marca "[RASCUNHO" | FALHA | 2 ocorrências: ['memorial_ia/memorial.md:1567: [RASCUNHO', 'memorial_ia/memorial.md:1581: [RASCUNHO'] |
| Nenhuma marca "PENDENTE" / "[A ESCREVER" | FALHA | 33 linhas com marca, todas em memorial_ia/memorial.md |
| Issues revisao-externa fechadas | OK | 7 issues ([13, 29, 30, 31, 32, 33, 34]); abertas: nenhuma |
| Cada apontamento da triagem tem desfecho | OK | 13 apontamentos; R01: decisão do grupo registrada; R02: decisão do grupo registrada; R03: corrigido (issue #29 fechada); R04: decisão do grupo registrada; R05: corrigido (issue #30 fechada); R06: corrigido (issue #31 fechada); R07: corrigido (issue #32 fechada); R08: corrigido (issue #33 fechada); R09: corrigido (issue #34 fechada); R10: refutado com evidência (765 caracteres); R11: refutado com evidência (549 caracteres); R12: refutado com evidência (591 caracteres); R13: decisão do grupo registrada |

## 4. Entrega: decisões, integridade e resíduos

| Item | Status | Evidência |
|---|---|---|
| Decisões do grupo (issue #13) refletidas no relatório | FALHA | R13: manter o parecer — nada a mudar. Sem registro no relatório: R01 (Q12: abril/2025 retirado só da sazonalidade e da banda; manter t = 28 na tendência é hipótese sensível); R02 (Q12: banda é aproximação da decomposição em duas etapas, sem a incerteza da reta e a covariância anual); R04 (Q14: σ_k histórico mantido como aproximação conservadora) |
| Memorial é cópia literal dos registros | FALHA | src/memorial.py reescreve o texto coletado depois da coleta: 'R$ 6.568.607,81' → 'R$ 6.568.607,80', 'R$ 4.674.150,02' → 'R$ 4.674.150,01', '21 figuras' → '20 figuras'; os comentários de origem (issues #10 e #12) continuam com o texto original, então registro.json diverge da fonte |
| Sem arquivos temporários versionados | FALHA | arquivos intermediários da conversão versionados: ['relatorio/relatorio_tecnico.css', 'relatorio/relatorio_tecnico.html'] (o converter os apaga ao terminar) |
| Todos os registros de interação estão no memorial e completos | FALHA | registros fora do memorial: issue #14, https://github.com/diegocasagrande/unb-ppca-aedi/issues/14#issuecomment-7362568055 — "Registro da interação — Etapa 14: Memorial do Uso de IA": 9 de 9 campos; issue #14, https://github.com/diegocasagrande/unb-ppca-aedi/issues/14#issuecomment-7363836760 — "Registro da interação — Etapa 14C: Correções pós-merge do Memorial": 5 de 9 campos, Prompt vazio; issue #15, https://github.com/diegocasagrande/unb-ppca-aedi/issues/15#issuecomment-7362809934 — "Registro da interação — Etapa 15: Auditoria final e entrega": 9 de 9 campos (a auditoria, issue #15, entra no memorial quando for concluída) |
| Reflexão coerente com os registros (texto do grupo; a IA não altera) | FALHA | cita "Claude Code", mas os registros informam "Claude (claude-opus-5-5) no app Claude (claude.ai)"; atribui a auditoria ao GitHub Copilot, mas o registro da auditoria (issue #15) informa: Claude (claude-opus-5-5) no app Claude (claude.ai), em sessão com execução de código e acesso ao repositório GitHub; diz que "os resultados mudaram", mas o registro 14C informa que nenhum valor numérico pré-existente mudou |
