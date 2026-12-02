# Revisão técnica independente — Prova AEDI (Grupo 4, semente 202604)

## Contexto

Você está realizando uma **auditoria técnica e estatística independente** do trabalho **"ANDI: Risco Cibernético por Simulação de Monte Carlo"**, elaborado pelo **Grupo 4** (semente `202604 = 202600 + 4`, nível de significância padrão `α = 5%`, entrega em `09/12/2026`) para a disciplina Análise Estatística de Dados e Informações (PPCA/UnB).

- O enunciado oficial (`prova/AEDI_Enunciado_Prova.pdf`, incluído no pacote anexado) é a **única fonte dos requisitos**.
- Seu papel é realizar uma revisão crítica e independente para **apontar erros, inconsistências, omissões ou fragilidades metodológicas e de implementação** — **não reescreva o trabalho**, o código nem os textos do relatório.

O arquivo `pacote_revisao.zip` anexado contém:
- `prova/AEDI_Enunciado_Prova.pdf` — enunciado oficial da prova (Questões 1 a 15, Etapas A1–A5, entregáveis e critérios);
- `README.md`, `requirements.txt` e `main.py` — instruções de execução, versões fixadas e ponto de entrada único (`python main.py --grupo 4`);
- `src/` — todos os módulos Python do gerador (`inversa.py`, `gerador.py`), das análises da Parte B (`q02_verificacao.py` a `q13_classificacao.py`), da Parte C (`q14_smc_risco.py`) e da geração/checagem documental (`relatorio.py`, `textos_grupo.py`, `marcadores.py`, `checar_textos.py`, `planilha.py`, `util.py`);
- `dados/*.csv` e `dados/sha256.json` — as cinco bases geradas (`unidades.csv`, `ataques.csv`, `perdas.csv`, `painel_trimestral.csv`, `serie_mensal.csv`), o arquivo auxiliar `lambda_programado.csv` (usado apenas na verificação da Q2) e os hashes SHA-256;
- `saidas/resultados.json` e `saidas/tabelas/` — todos os resultados estruturados e as 47 tabelas exportadas pelo pipeline;
- `relatorio/relatorio_tecnico.pdf` e `relatorio/parecer_executivo.pdf` — o relatório técnico (Q1 a Q14) e o parecer executivo à diretoria (Q15).

---

## O que revisar

Inspecione de ponta a ponta o código, as bases, os resultados estruturados e os dois PDFs quanto aos oito eixos abaixo:

### (a) Aderência ao enunciado e aos entregáveis (Questões 1 a 15)
- Verifique se todos os subitens de **todas as Questões 1 a 15** pedidos em `prova/AEDI_Enunciado_Prova.pdf` foram integralmente respondidos, com resultado numérico, interpretação no contexto da ANDI e comparação entre estimado e verdadeiro sempre que solicitada pelo enunciado.
- Confira os entregáveis obrigatórios: execução por comando único com a semente do grupo; cinco bases geradas pelo código com as colunas mínimas e contagens esperadas (24 unidades, 288 unidades-trimestre, 36 meses); relatório técnico organizado de Q1 a Q14; parecer executivo (Q15).

### (b) Implementação do gerador contra as Etapas A1–A5
- Confronte `src/inversa.py` e `src/gerador.py` linha a linha com as Etapas A1 a A5 do enunciado:
  - **A1:** distribuições e parâmetros de `servicos` (Uniforme discreta em `{10, …, 30}`), `patch` (`Triangular(60; 80; 95)`), `treino` (`Uniforme(0; 12)`) e `soc` (`Bernoulli(0,40)`), fixos nos 36 meses;
  - **A2:** equação de $\lambda_{u,q}^{\text{trim}}$, divisão por 3, fatores sazonais $S_m$, fator de campanha $C_{28} = 1{,}8$ apenas em abril/2025 ($t = 28$) e sorteio `Poisson(λ_{u,t})`;
  - **A3:** calendário civil de dias do mês, probabilidades dos 6 tipos de ataque, `fora_expediente ~ Bernoulli(0,35)`, parâmetros da Triangular de `cvss` por tipo e arredondamento a 1 casa decimal, e `tempo_deteccao_h` Exponencial ($\theta = 4$ com SOC, $\theta = 12$ sem SOC) multiplicado por $1{,}5$ quando `fora_expediente = 1`;
  - **A4:** equação logística exata de $\text{logit}(p_i)$ e sorteio `Bernoulli(p_i)`;
  - **A5:** sorteio de $\ln(\text{perda}_i) = \ln(\text{mediana}_{\text{tipo}}) + 0{,}02 \cdot \text{tempo}_i + \varepsilon_i$, $\varepsilon_i \sim N(0; 0{,}9^2)$, somente quando `materializou = 1`;
  - transformações inversas analíticas $F^{-1}(U)$ da Exponencial e da Triangular (Q1-b);
  - regras de agregação e arredondamento na montagem de `painel_trimestral.csv` e `serie_mensal.csv` (zeros preservados na grade completa, precisão interna vs. arredondamento de exportação).

### (c) Correção estatística de cada método (Q2 a Q14)
- Verifique a formulação matemática e a implementação computacional de todos os métodos:
  - estatísticas descritivas, regra de Sturges, moda em classes, AIQ/outliers, assimetria, curtose e VaR histórico (Q3–Q4);
  - probabilidades condicionais, independência (qui-quadrado), sensibilidade, especificidade, VPP/VPN por Bayes e árvore de triagem (Q5);
  - aderência e probabilidades em Poisson, Exponencial e Q-Q Lognormal/Normal com escores $Z$ (Q6);
  - intervalos de confiança para médias ($t$) e proporções, tamanho amostral e simulação do TCL (Q7);
  - testes de hipóteses nos seis passos da Seção 7.4 ($H_0$, $H_a$, unilateralidade, estatística de teste, graus de liberdade, erro-padrão sob $H_0$ no teste de proporção, p-valores) e backtesting de VaR com o teste POF de Kupiec (Q8);
  - correlação de Pearson, teste $t$ de $\rho = 0$, MQO de $\ln(\text{perda})$, interpretação percentual $100(e^{\beta_1}-1)$, diagnósticos de Gauss-Markov, ANOVA ($F = t^2$), intervalos de confiança da média vs. previsão em 24 h (incluindo distinção entre mediana $e^{\hat{y}}$ e média lognormal) e dummies de tipo (Q9–Q10);
  - regressão múltipla no painel trimestral, testes $F$ global e parcial (`compare_f_test`), ICs contra parâmetros verdadeiros, sazonalidade/campanha, VIFs, heterocedasticidade Poisson e experimento de sobreajuste treino/teste com ruídos (Q11);
  - médias móveis, suavização exponencial, escolha e cálculo da decomposição multiplicativa, ACF, regra dos $3\sigma$ (graus de liberdade do resíduo) e previsão para 2026 com banda de incerteza (Q12);
  - regressão logística e razões de chances, teste de razão de verossimilhança das dummies de tipo, árvore de decisão (`max_depth=3`), métricas em teste (matriz de confusão, acurácia, precisão, recall, F1, ROC/AUC) e escolha do limiar ótimo pela função de custo sem vazamento do conjunto de teste (Q13);
  - formulação do *thinning* da Poisson, incorporação do efeito do SOC sobre tempo de detecção e severidade, uso correto de **números aleatórios comuns (CRN)** na comparação entre cenários, análise de convergência ($1/\sqrt{n}$), ROI, probabilidade réplica a réplica, análise de sensibilidade e decomposição do erro de modelo (Q14).

### (d) Regra da Parte C: uso exclusivo de parâmetros estimados
- Audite rigorosamente `src/q14_smc_risco.py` (itens `a` a `f`) para confirmar se **nenhum parâmetro verdadeiro do gerador** (nem colunas auxiliares proibidas na Parte B, como `p_programado` ou `lambda_programado.csv`) vazou para a segunda Simulação de Monte Carlo, garantindo que os parâmetros verdadeiros entrem única e exclusivamente no item `14-g`.

### (e) Bugs de código e riscos de reprodutibilidade
- Procure bugs silenciosos (indexação, *broadcasting*, truncamento/recorte, ordenação, *data leakage* entre treino 2023–2024 e teste 2025, mutação de `DataFrame`, tratamento de zeros ou NaNs).
- Verifique a reprodutibilidade: separação estrita entre o fluxo aleatório do gerador (`default_rng(202604)`) e os fluxos determinísticos das etapas subsequentes, determinismo na ordenação de tabelas/categorias e aderência às dependências de `requirements.txt`.

### (f) Consistência numérica entre relatórios, `resultados.json` e tabelas
- Cruze os valores numéricos apresentados em `relatorio/relatorio_tecnico.pdf` e `relatorio/parecer_executivo.pdf` com `saidas/resultados.json` e os CSVs de `saidas/tabelas/`.
- Aponte qualquer número divergente, percentual/unidade trocada, arredondamento inconsistente ou afirmação textual contradita pelas tabelas.

### (g) Interpretações incorretas, exageradas ou limitações omitidas
- Avalie se há erros conceituais nas interpretações (ex.: interpretar nível de confiança de 95% de forma incorreta, confundir correlação com causalidade sem controle, confundir probabilidade condicional $P(A\mid B)$ com $P(B\mid A)$, confundir parâmetro verdadeiro com estimativa amostral, ou omitir limitações essenciais do modelo exigidas na Q14/Q15).

### (h) Clareza e conformidade formal dos documentos
- Verifique se `relatorio/relatorio_tecnico.pdf` respeita o limite máximo de **30 páginas** e cobre Q1 a Q14 com tabelas, referências visuais e interpretações claras.
- Verifique se `relatorio/parecer_executivo.pdf` tem **exatamente 1 página**, **não contém fórmulas matemáticas**, e responde de forma completa e honesta às três perguntas da diretoria (perda esperada e perdas de cauda 5%/1% — VaR e CVaR; decisão sobre o pacote de R$ 8 milhões com ROI e redução de cauda; confiabilidade dos números com pelo menos três limitações explícitas do modelo).

---

## Formato obrigatório da resposta

Estruture sua resposta **exatamente** em três seções, nesta ordem:

### 1. Tabela de apontamentos
Apresente todos os problemas, riscos ou inconsistências encontrados numa única tabela Markdown com estas **8 colunas exatas**:

| ID | Severidade | Questão/item | Arquivo e linha ou página | Descrição | Evidência | Correção sugerida | Confiança |
|---|---|---|---|---|---|---|---|
| R01 | crítico \| importante \| menor | Ex.: Q13-e | Ex.: `src/q13_classificacao.py:142` ou `parecer_executivo.pdf, p. 1` | Descrição clara e objetiva do problema | Trecho literal do código/texto ou cálculo explícito | Como corrigir sem reescrever o trabalho | alta \| média \| baixa |

Use IDs sequenciais (`R01`, `R02`, `R03`, …). Se não houver apontamentos críticos, mantenha a mesma estrutura para os importantes e menores.

### 2. O que foi verificado e está correto
Liste de forma objetiva os módulos, questões, cálculos, hashes, testes estatísticos e requisitos formais que você conferiu diretamente no material e confirmou estarem corretos.

### 3. O que não foi possível verificar
Liste explicitamente qualquer aspecto (por exemplo, execução dinâmica do binário do Chromium, renderização visual de figuras PNG não incluídas no zip ou detalhes externos ao pacote) que você não pôde verificar com os arquivos fornecidos.

---

## Regras obrigatórias desta revisão

1. **Não invente números**, linhas de código, nomes de chaves nem citações que não estejam nos arquivos anexados.
2. **Marque explicitamente como `"hipótese"`** qualquer ponto cuja confirmação exija algo que você não pôde verificar diretamente no material fornecido.
3. **Não reescreva o trabalho**, não gere novas versões completas de módulos nem redija textos substitutivos para o relatório ou parecer: atenha-se ao diagnóstico técnico fundamentado em evidências.
