---
title: "Prova AEDI — ANDI: Risco Cibernético por Simulação de Monte Carlo"
lang: pt-BR
---

**Relatório técnico · Grupo 4 · semente 202604 · entrega em 09/12/2026**  
Disciplina Análise Estatística de Dados e Informações (PPCA/UnB) · Prof. João Carlos Félix Souza  
Integrantes: Diego Casagrande, Mateus Martins, Silvio Sznifer e Vinícius Chiconato.

Todo número deste relatório é lido de `saidas/resultados.json`, gerado por `python main.py --grupo 4`. Nível de significância α = 5%. As seções **Leitura do grupo** foram revisadas pelo grupo; o apoio de IA está documentado no Memorial.

**Reprodutibilidade.** As bases têm os hashes SHA-256 unidades `d25c28281642…`, ataques `45b72f1808ad…`, perdas `2c73b241bd05…`, painel `2ec36b12821a…` e série `166dda27a19a…` (arquivo `dados/sha256.json`).

## Questão 1 — Implementação do gerador

**(a) Os quatro passos da Seção 12.2.** `src/gerador.py` está dividido em blocos: **MODELAR** (parâmetros das Etapas A1–A5), **SORTEAR** (função `gerar`, com um único fluxo `default_rng(202604)` na ordem A1 → por mês: Poisson das 24 unidades → por unidade: dia, tipo, fora, cvss, tempo, materialização, ε), **CALCULAR** (montagem das cinco bases, `montar_bases`) e **ANALISAR** (verificação da Questão 2). O gerador produziu 2.965 ataques e 1.248 perdas (perda total de R$ 87,42 mi).

**(b) Sorteio a partir da uniforme (Seção 12.5).** Uniforme discreta: a + ⌊U·(b − a + 1)⌋; Uniforme contínua: L·U; Bernoulli: 1 se U < p; tipo: menor k com F(k) > U (soma acumulada das probabilidades). Exponencial: F(x) = 1 − e^(−x/θ) ⇒ **F⁻¹(U) = −θ·ln(1 − U)**. Triangular(a; c; b), com Fc = (c − a)/(b − a): **F⁻¹(U) = a + √(U(b − a)(c − a))** se U < Fc e **b − √((1 − U)(b − a)(b − c))** caso contrário. Poisson e Normal usam as funções do numpy (inversão/PTRS e ziggurat, construídas sobre uniformes). As inversas foram implementadas pelo grupo (`src/inversa.py`) e comparadas com o numpy (n = 100.000, semente 202604):

| Caso | Média teórica | Média (inversa) | Média (numpy) | P95 (inversa) | P95 (numpy) | KS D | p-valor |
|---|---|---|---|---|---|---|---|
| Exponencial(θ=4) | 4,000 | 4,011 | 3,984 | 12,075 | 11,953 | 0,00412 | 0,363 |
| Exponencial(θ=12) | 12,000 | 11,939 | 11,954 | 35,673 | 35,657 | 0,00209 | 0,981 |
| Triangular(60;80;95) | 78,333 | 78,355 | 78,330 | 89,873 | 89,901 | 0,00369 | 0,503 |
| Triangular(5;7,5;10) | 7,500 | 7,501 | 7,502 | 9,207 | 9,211 | 0,00392 | 0,425 |

Nenhum caso rejeita a igualdade a 5%: as inversas do grupo geram as mesmas distribuições que a biblioteca.

**(c) Escolha das distribuições (Seção 12.4).** Frequência de eventos → Poisson; eventos dicotômicos (SOC, fora do expediente, materialização) → Bernoulli; tipo → categórica; tempo até a detecção → Exponencial; grandezas com faixa plausível e moda de especialista (patch, CVSS) → Triangular; faixa sem moda (serviços, treino, dia) → Uniforme; erro em ln(perda) → Normal; severidade em R$ → **Lognormal** (positiva, assimétrica, cauda pesada). Usar a Normal na severidade seria erro grave: atribuiria probabilidade a perdas negativas e, com cauda leve, subestimaria os incidentes raros e caros que dominam o VaR e o CVaR.


> **Leitura do grupo.** Na base simulada da ANDI, ocorreram 2.965 ataques, contra 2.956,2 esperados pelo mecanismo programado. Desses ataques, 1.248 geraram perda. A diferença entre o total observado e o esperado não é por si só sinal de erro: o total observado é uma realização do gerador. Os testes KS não indicaram diferença entre as amostras das inversas implementadas e as de referência. A Lognormal permite modelar perdas positivas e assimétricas, inclusive incidentes raros de grande impacto.

## Questão 2 — Verificação do gerador

**(a)** A correlação entre a média mensal observada e a média de λ nas 24 unidades é 0,922. Com EP = √(média λ/36), 3 unidades (nº 5, 9, 13) têm |z| > 1,96, contra 1,2 esperadas ao acaso; o maior |z| é 3,00.

![Média mensal observada × teórica, com IC de 95%](../saidas/figuras/q02a_media_obs_vs_teorica.png)

**(b)** Na unidade sem SOC de média mediana (nº 23), a variância mensal é 3,771 para média 3,333 (índice var/média 1,131; média de (N − λ)²/λ = 1,235): compatível com Poisson. Juntando as 864 unidades-mês, o índice var/média vai a 1,474, enquanto a dispersão em torno do próprio λ é 1,065. A variância total (5,051) = média das variâncias (4,139) + variância das médias (0,912): a superdispersão agregada é **heterogeneidade entre unidades**.

**(c)** Frequências relativas dos tipos × probabilidades programadas (`n = 2.965`):

| Tipo | n obs. | Freq. rel. | p prog. | EP (σ/√n) | z |
|---|---|---|---|---|---|
| Phishing | 1.005 | 33,90% | 35,00% | 0,88% | -1,26 |
| Força bruta | 658 | 22,19% | 20,00% | 0,73% | 2,98 |
| Malware | 422 | 14,23% | 15,00% | 0,66% | -1,17 |
| Exploração de vulnerabilidade | 444 | 14,97% | 15,00% | 0,66% | -0,04 |
| DDoS | 279 | 9,41% | 10,00% | 0,55% | -1,07 |
| Ransomware | 157 | 5,30% | 5,00% | 0,40% | 0,74 |

O qui-quadrado de aderência dá 10,87 (5 gl, p = 0,054), próximo da fronteira mas sem rejeitar a igualdade a 5%; isoladamente, **Força bruta** apresenta o maior desvio padronizado (|z| = 2,98, p bilateral = 0,0028), flutuação amostral pontual entre seis categorias testadas. Materialização: taxa observada 42,09% contra média dos p_i de 43,11%, EP = √Σp(1 − p)/n = 0,80%, z = -1,28, compatível com o erro de simulação σ/√n (Seção 12.3).


> **Leitura do grupo.** As médias observadas acompanham as taxas programadas: a correlação entre elas é 0,922. A comparação por unidade aponta 3 desvios além do limite de referência, contra 1,2 esperados ao acaso. No agregado, diferenças entre unidades respondem por 18% da variância. Para comparar a exposição das unidades da ANDI, a taxa de cada unidade é mais informativa que uma taxa única para toda a organização.

## Questão 3 — Dos dados à decisão

**(a)** Classificação completa das 18 variáveis observadas em `saidas/tabelas/q03a_classificacao.csv` (a 12ª coluna `p_programado` de `dados/ataques.csv` é um artefato auxiliar exclusivo da verificação da Parte A na Q2-c e, tratando as bases como dados reais, fica fora das Partes B e C). Qualitativas nominais: id_ataque, id_perda, unidade, tipo, fora_expediente, materializou; ordinais: ano, mes, trimestre; quantitativas contínuas: cvss, tempo_deteccao_h, perda_rs; data é a dimensão temporal. Estrutura: microdados por evento, empilhados em 36 meses e 24 unidades; o painel é balanceado e a série é mensal. **População:** Todos os ataques cibernéticos (e as perdas decorrentes) a que as 24 unidades da ANDI estão e estarão expostas sob o mesmo processo gerador — inclusive 2026. **Amostra:** Os ataques registrados pelo SOC de jan/2023 a dez/2025 (ataques.csv) e as perdas materializadas (perdas.csv). **Unidade de observação:** O ataque (ataques.csv) e o ataque materializado em perda (perdas.csv); no painel, a unidade-trimestre. **Parâmetro:** Medidas desconhecidas da população: por exemplo, a perda média e a mediana por incidente, a probabilidade de materialização e a taxa média de ataques por unidade-mês. As estatísticas calculadas nas bases são suas estimativas.

**(b)** Frequência dos tipos de ataque:

| Tipo | Freq. | Relativa | Acumulada | Rel. acumulada |
|---|---|---|---|---|
| Phishing | 1.005 | 33,9% | 1.005 | 33,9% |
| Força bruta | 658 | 22,2% | 1.663 | 56,1% |
| Exploração de vulnerabilidade | 444 | 15,0% | 2.107 | 71,1% |
| Malware | 422 | 14,2% | 2.529 | 85,3% |
| DDoS | 279 | 9,4% | 2.808 | 94,7% |
| Ransomware | 157 | 5,3% | 2.965 | 100,0% |

Pela regra de Sturges, k = 11 classes de largura R$ 131.012 entre R$ 944 e R$ 1.442.080; a primeira classe concentra 86,9% das perdas (tabela `q03b_classes_perda.csv`).

![Histograma da perda por incidente, escalas linear e log10](../saidas/figuras/q03b_histograma_perda.png)

**(c)** Medidas de posição (moda = ponto médio da classe modal, Sturges dentro de cada tipo):

| Tipo | n | Média | Mediana | Moda (classe) | Média/mediana |
|---|---|---|---|---|---|
| Phishing | 384 | R$ 34.081 | R$ 20.301 | R$ 17.531 | 1,68 |
| Força bruta | 199 | R$ 22.502 | R$ 15.417 | R$ 11.264 | 1,46 |
| Malware | 192 | R$ 59.771 | R$ 35.752 | R$ 54.945 | 1,67 |
| Exploração de vulnerabilidade | 254 | R$ 95.614 | R$ 56.110 | R$ 76.808 | 1,70 |
| DDoS | 118 | R$ 62.303 | R$ 29.912 | R$ 93.802 | 2,08 |
| Ransomware | 101 | R$ 264.802 | R$ 187.553 | R$ 89.237 | 1,41 |
| Geral | 1.248 | R$ 70.051 | R$ 29.734 | R$ 66.451 | 2,36 |

A **mediana** representa a perda típica: não é arrastada pela cauda. A **média** continua necessária para o orçamento, porque o custo anual esperado é frequência × perda média. A moda por classe é instável com assimetria tão forte.


> **Leitura do grupo.** Para descrever um incidente típico, use a mediana de R$ 29.734. Para estimar a perda total esperada, use a média por incidente, R$ 70.051, em conjunto com a frequência. A diferença entre essas medidas mostra quanto as perdas altas pesam no orçamento. A primeira classe já reúne 87% dos casos, mas isso não torna seu ponto médio uma boa medida da perda típica.

## Questão 4 — Dispersão, formato e associação

**(a)** Dispersão da perda por tipo:

| Tipo | DP | CV | AIQ | Outliers | Fatia da perda |
|---|---|---|---|---|---|
| Phishing | R$ 42.410 | 1,24 | R$ 29.301 | 31 | 34,3% |
| Força bruta | R$ 24.936 | 1,11 | R$ 20.150 | 18 | 34,7% |
| Malware | R$ 94.090 | 1,57 | R$ 47.675 | 12 | 33,2% |
| Exploração de vulnerabilidade | R$ 128.340 | 1,34 | R$ 82.400 | 16 | 30,6% |
| DDoS | R$ 141.372 | 2,27 | R$ 42.843 | 11 | 49,3% |
| Ransomware | R$ 225.345 | 0,85 | R$ 218.176 | 9 | 26,2% |
| Geral | R$ 123.622 | 1,76 | R$ 55.839 | 140 | 52,8% |

O tipo mais arriscado em termos relativos é **DDoS** (CV = 2,27).

![Box-plots da perda por tipo, escalas linear e log](../saidas/figuras/q04b_boxplot_perda_tipo.png)

**(b)** Nos 6 box-plots por tipo (regra de 1,5·AIQ aplicada dentro de cada tipo), **97 perdas** (7,8%) são outliers e somam **31,9%** da perda total da ANDI (uma cerca única sobre o conjunto agregado, em R$ 154.323, marcaria 140 perdas, ou 11,2% e 52,8% da perda total, por misturar severidades distintas — p. ex., 61 das 101 perdas de Ransomware contra apenas 9 no próprio box-plot): **são a essência do risco**, não erros a remover.

**(c)** Assimetria e curtose (Pearson): perda 5,03 e 38,33; ln(perda) 0,24 e 3,00. O logaritmo torna a distribuição quase simétrica e com curtose de Normal, coerente com a Lognormal.

**(d)** No painel, n_ataques se correlaciona positivamente com servicos (0,503) e com perda_total (0,409); soc (-0,141 e -0,319) e treino (-0,092 e -0,140) correlacionam-se negativamente com ataques e perdas, embora treino também tenha seu efeito bivariado atenuado pela correlação amostral com servicos (0,224). **Efeito mascarado:** patch quase não se correlaciona com n_ataques (0,003) porque se correlaciona positivamente com servicos (0,300): o efeito redutor de patch e treino só aparece líquido na regressão múltipla (Q11). Matriz de covariâncias amostrais no painel (288 obs.):

| Variável | n_ataques | perda_total | servicos | patch | treino | soc |
|---|---|---|---|---|---|---|
| n_ataques | 19,51 | 605.568 | 11,15 | 0,09 | -1,55 | -0,29 |
| perda_total | 605.568 | 112.299.301.279 | 124.894 | -317.122 | -178.117 | -50.458 |
| servicos | 11,15 | 124.894 | 25,14 | 9,55 | 4,27 | 0,15 |
| patch | 0,09 | -317.122 | 9,55 | 40,35 | -4,14 | 0,48 |
| treino | -1,55 | -178.117 | 4,27 | -4,14 | 14,48 | -0,10 |
| soc | -0,29 | -50.458 | 0,15 | 0,48 | -0,10 | 0,22 |

![Matriz de correlações no painel trimestral](../saidas/figuras/q04d_correlacoes_painel.png)

**(e)** VaR histórico de 95% da perda mensal = **R$ 4,48 mi**, na posição 34,25 dos 36 meses ordenados (entre R$ 4,27 mi e R$ 5,10 mi); só 2 meses ficam acima. Retirando o maior mês (2024-09), o VaR passa a R$ 4,27 mi (-4,8%): com 36 observações, o quantil depende de dois ou três pontos da cauda.


> **Leitura do grupo.** Os 140 casos extremos somam 53% da perda observada. Excluí-los sem evidência de erro esconderia parte do risco relevante para a ANDI. DDoS apresenta a maior dispersão relativa (CV de 2,27). A correlação de 0,003 entre patches e ataques não isola a exposição das unidades. O VaR histórico mensal de R$ 4,48 mi também merece cautela: a variação ao retirar o mês de maior perda é de -4,8%.

## Questão 5 — Probabilidade e Bayes

**(a)** Tabela de contingência `tipo × materializou` e probabilidades conjuntas e marginais:

| Tipo | Não mat. (n) | Mat. (n) | Total (n) |
|---|---|---|---|
| Phishing | 621 | 384 | 1.005 |
| Força bruta | 459 | 199 | 658 |
| Malware | 230 | 192 | 422 |
| Exploração de vulnerabilidade | 190 | 254 | 444 |
| DDoS | 161 | 118 | 279 |
| Ransomware | 56 | 101 | 157 |
| Total | 1.717 | 1.248 | 2.965 |

| Tipo | P(tipo ∩ não mat.) | P(tipo ∩ mat.) | P(tipo) marginal |
|---|---|---|---|
| Phishing | 0,2094 | 0,1295 | 0,3390 |
| Força bruta | 0,1548 | 0,0671 | 0,2219 |
| Malware | 0,0776 | 0,0648 | 0,1423 |
| Exploração de vulnerabilidade | 0,0641 | 0,0857 | 0,1497 |
| DDoS | 0,0543 | 0,0398 | 0,0941 |
| Ransomware | 0,0189 | 0,0341 | 0,0530 |
| Total | 0,5791 | 0,4209 | 1,0000 |

P(materializou | ransomware) = 101/157 = 0,643; P(ransomware | materializou) = 101/1.248 = 0,081. O numerador conjunto é o mesmo, mas o espaço condicionado muda (ransomwares raros × todas as perdas).

**(b)** P(SOC ∩ materializou) = 0,0728 ≠ P(SOC)·P(materializou) = 0,1283; χ² sem Yates = 176,68 (p = 2,6×10⁻⁴⁰): os eventos **não são independentes**. P(materializou | SOC) = 0,239 contra 0,501 sem SOC.

**(c)** Regra "alarme se cvss ≥ 7": sensibilidade 0,329, especificidade 0,857, prevalência 0,421. Por Bayes, VPP = 0,626, igual à contagem direta (411/(411 + 246) = 0,626); VPN = 0,637.

![Árvores de triagem: prevalência observada e pela metade](../saidas/figuras/q05d_arvores_triagem.png)

**(d)** Com a prevalência pela metade (0,210), o VPP cai para 0,380 e o VPN sobe para 0,827: a maioria dos alarmes passaria a ser falsa.


> **Leitura do grupo.** Ransomware gera perda em 64% dos ataques desse tipo, mas representa 8% dos incidentes com perda. As duas probabilidades respondem a perguntas distintas. A materialização é menos frequente com SOC (24%) do que sem SOC (50%). A triagem por CVSS detecta 33% dos casos com perda, e a proporção de alertas que realmente correspondem a perdas cai de 63% para 38% se a prevalência cair pela metade.

## Questão 6 — Distribuições

**(a)** Unidade 23 (sem SOC, a mesma da Q2-b): λ̂ empírico = 3,333; P(N ≥ 6) pela Poisson = 0,121 contra 0,139 empírico (5 de 36 meses).

![Contagem mensal da unidade × Poisson com λ̂](../saidas/figuras/q06a_poisson_unidade.png)

**(b)** SOC e expediente (591 ataques): P(T > 8) com θ programado = 4 h é 0,135; com θ̂ = 3,905 h, 0,129; observada 0,120 (z = -1,08 contra o programado).

**(c)** Ransomware (n = 101): r do Q-Q = 0,992, Shapiro p = 0,162; maior perda R$ 1.174.959 com z = 2,03 (log) e 4,04 (original). Phishing (n = 384): r = 0,999, Shapiro p = 0,834; maior perda R$ 332.677 com z = 2,83 (log) e 7,04 (original). A Lognormal se sustenta; com n menor, o teste no ransomware tem menos poder.

![Q-Q de ln(perda) contra a Normal](../saidas/figuras/q06c_qq_lnperda.png)


> **Leitura do grupo.** Na unidade 23, a probabilidade mensal de seis ou mais ataques é 0,121 pela Poisson, ante 0,139 pela frequência observada. O ajuste Exponencial para o tempo de detecção se refere ao expediente; não deve ser extrapolado sem verificar o desempenho fora dele. Os testes na escala log para ransomware e phishing não rejeitam a normalidade, o que sustenta o uso da Lognormal sem garantir a precisão das estimativas na cauda.

## Questão 7 — Amostragem e estimação

**(a)** IC t de 95% do tempo médio de detecção (h):

| Recorte | SOC | n | Média | IC 95% | θ programado | Média programada do recorte | Contém θ? |
|---|---|---|---|---|---|---|---|
| todos | 1 | 904 | 4,700 | [4,39; 5,01] | 4,0 | 4,70 | não |
| todos | 0 | 2.061 | 13,889 | [13,27; 14,51] | 12,0 | 14,10 | não |
| expediente (fora=0) | 1 | 591 | 3,905 | [3,59; 4,22] | 4,0 | 4,00 | sim |
| expediente (fora=0) | 0 | 1.341 | 11,531 | [10,91; 12,16] | 12,0 | 12,00 | sim |

Com todos os ataques, os ICs não contêm θ, mas contêm θ·1,175: 34,6% (com SOC) e 34,9% (sem SOC) dos ataques ocorrem fora do expediente, onde o tempo é multiplicado por 1,5. No expediente, os ICs contêm θ.

**(b)** p̂ = 0,4209, IC de 95% [0,4031; 0,4387]. Para margem de ±2 p.p.: n = 2.341 (com p̂) ou 2.401 (p = 0,5).

**(c)** TCL com 2.000 reamostragens (fluxo `default_rng([202604, 7])`):

| m | DP das médias | σ/√m | Razão | Assimetria das médias |
|---|---|---|---|---|
| 5 | R$ 54.543 | R$ 55.264 | 0,987 | 2,22 |
| 30 | R$ 22.932 | R$ 22.561 | 1,016 | 1,00 |
| 100 | R$ 12.250 | R$ 12.357 | 0,991 | 0,46 |

O desvio segue σ/√m, mas a forma converge devagar (assimetria da perda = 5,03): com m = 30, as médias ainda são assimétricas, e a regra "n ≥ 30" não basta para uma perda de cauda pesada.

![Distribuição das médias amostrais e a Normal do TCL](../saidas/figuras/q07c_tcl.png)


> **Leitura do grupo.** Ao incluir os ataques fora do expediente, o tempo médio nas unidades com SOC fica em 4,70 h. Para avaliar o contrato, a ANDI deve definir o horário a que a meta se aplica. A margem de erro atual para a taxa de materialização é de 1,8 p.p.. Na simulação com trinta incidentes, a distribuição da média ainda tem assimetria de 1,00: acertar o erro-padrão não garante que um intervalo simétrico represente bem a distribuição.

## Questão 8 — Testes de hipóteses e backtesting

**(a) SOC, todos os ataques.** H0: μ ≤ 4.0 h; Ha: μ > 4.0 h (o SOC descumpre o contrato) · t de Student para uma média, σ desconhecido: t = (x̄ − μ0)/(s/√n) · α = 5%, unilateral à direita · rejeitar H0 se t > t(0,05; 903) = 1,647 · x̄ = 4,700 h, s = 4,732, n = 904: t = 4,445, p = 0,0000 · Rejeita-se H0. Há evidência de que o tempo médio de detecção excede 4 h.

**(a) SOC, só expediente.** H0: μ ≤ 4.0 h; Ha: μ > 4.0 h (o SOC descumpre o contrato) · t de Student para uma média, σ desconhecido: t = (x̄ − μ0)/(s/√n) · α = 5%, unilateral à direita · rejeitar H0 se t > t(0,05; 590) = 1,647 · x̄ = 3,905 h, s = 3,875, n = 591: t = -0,593, p = 0,7233 · Não se rejeita H0. Não há evidência de que o tempo médio de detecção exceda 4 h.

**(b) Meta de materialização.** H0: p ≤ 0,40; Ha: p > 0,40 (a meta é descumprida) · Z para proporção com erro padrão sob H0: Z = (p̂ − p0)/√(p0(1−p0)/n) · α = 5%, unilateral à direita · rejeitar H0 se Z > 1,645 · p̂ = 0,4209, n = 2965: Z = 2,324, p = 0,0101 · Rejeita-se H0. A taxa de materialização excede a meta de 40%.

O resultado de (a) não surpreende: θ = 4 h vale no expediente; a média de todos os ataques é 4 × 1,175 = 4,70 h.

**(c)** Erro Tipo I: Concluir que o SOC descumpre o contrato (μ > 4 h) quando, na verdade, cumpre. Consequência: glosa, renegociação ou troca de fornecedor sem motivo, com custo administrativo e desgaste contratual. Erro Tipo II: Não detectar que o SOC descumpre o contrato (μ > 4 h) quando, de fato, descumpre. Consequência: detecção mais lenta tolerada, mais ataques viram perda (logística da A4) e cada perda fica maior (cerca de 2% por hora, A5). Para a ANDI, o erro Tipo II tende a ser mais caro: horas a mais de detecção se convertem em perdas recorrentes e na cauda (ransomware), enquanto o Tipo I custa uma renegociação. Isso justificaria aceitar α maior para ganhar poder.

**(d) Backtesting.** VaR 95% único e agrupado para as 24 unidades, estimado com np.percentile (interpolação linear) nas 576 unidades-mês de 2023–2024, em vez de um VaR por unidade. VaR = R$ 346.555; taxa de exceções no próprio treino = 5,03%. H0: a proporção de exceções é 5% (VaR 95% bem calibrado); Ha: a proporção difere de 5% · razão de verossimilhança de Kupiec (POF), χ² com 1 gl sob H0 · α = 5% (teste da cobertura incondicional) · rejeitar H0 se LR > χ²(0,05; 1) = 3,84 · T = 288, N = 25 (esperado 14,4): LR = 6,798, p = 0,0091 · Rejeita-se H0. O VaR estimado em 2023–2024 subestima o risco de 2025. Abril/2025 teve 2 exceções, e em 2025 as violações concentraram-se nas unidades mais expostas (9 unidades tiveram zero exceções, enquanto 3 tiveram 3 cada). Kupiec avalia só a cobertura incondicional (proporção agregada de exceções), não a independência nem o agrupamento no tempo; além disso, o VaR único agrupado induz probabilidades de exceção heterogêneas entre unidades (unidades mais expostas ou sem SOC violam o limite comum com mais frequência que os 5% homogêneos supostos na binomial de Kupiec). Causas: a **tendência** de alta eleva a frequência de 2025 acima do período de calibração e espalha o excesso pelo ano; a **campanha** de abril aumenta o número de ataques naquele mês, mas contribui pouco contra um VaR agrupado.

![Exceções ao VaR por mês em 2025 (abril em destaque)](../saidas/figuras/q08d_excecoes_2025.png)


> **Leitura do grupo.** Para todos os ataques, há evidência de atraso médio acima da meta contratual; no expediente, o teste não indica violação. Isso não prova que o contrato seja cumprido em cada incidente. O teste de materialização indica taxa acima da meta (p-valor 0,010). Em 2025, ocorreram 25 violações do VaR por unidade-mês, ante 14,4 esperadas. A rejeição no teste de Kupiec é motivo para recalibrar o limite e repetir o teste fora da amostra.

## Questão 9 — Correlação e regressão simples

**(a)** r(perda, tempo) = 0,217 (t = 7,85, p = 9,1×10⁻¹⁵); r(ln perda, tempo) = 0,228 (t = 8,27, p = 3,3×10⁻¹⁶): ambos rejeitam ρ = 0.

![Dispersão de perda e ln(perda) contra o tempo de detecção](../saidas/figuras/q09a_dispersao.png)

**(b)** ln(perda) = 10,136 + 0,01661·tempo. Cada hora de atraso eleva a perda mediana em 1,68% (programado: 2,02%).

**(c)** R² = 0,052, erro padrão = 1,159. O R² baixo não invalida a conclusão: β₁ é preciso; o tempo explica pouco porque o **tipo de ataque**, omitido, domina a variação de ln(perda) (Q10-d).

**(d)** Durbin-Watson = 1,944 (sem autocorrelação); Breusch-Pagan p = 0,783 (homocedasticidade); Jarque-Bera p = 0,0039 (rejeita normalidade, mas com assimetria de só 0,23). O pressuposto frágil é a exogeneidade. **Viés de seleção:**

| Tipo | Tempo médio (todos) | Tempo médio (materializados) | Razão |
|---|---|---|---|
| Phishing | 11,11 | 17,01 | 1,53 |
| Força bruta | 11,43 | 19,14 | 1,68 |
| Malware | 10,77 | 14,18 | 1,32 |
| Exploração de vulnerabilidade | 10,73 | 13,69 | 1,28 |
| DDoS | 11,66 | 16,82 | 1,44 |
| Ransomware | 10,32 | 11,61 | 1,13 |

Os tipos baratos só viram perda quando a detecção demora; os graves viram perda mesmo com detecção rápida. Entre as perdas, tempos longos concentram-se nos tipos baratos, o que **atenua β₁**.


> **Leitura do grupo.** Na regressão simples, uma hora adicional até a detecção está associada a uma perda mediana 1,68% maior, abaixo dos 2,02% programados. O ajuste explica pouco da dispersão das perdas. A associação é calculada entre incidentes que geraram perda e não separa o efeito do tempo das diferenças entre tipos de ataque.

## Questão 10 — Inferência na regressão

**(a)** Tabela ANOVA:

| Fonte | SQ | gl | QM | F |
|---|---|---|---|---|
| Regressão | 91,95 | 1 | 91,95 | 68,44 |
| Resíduo | 1.674,03 | 1246 | 1,3435 | |
| Total | 1.765,98 | | | |

t(β₁)² = 8,273² = 68,44 = F.

**(b)** IC de 95% de β₁: [0,0127; 0,0206]; contém 0,02? **sim**.

**(c)** Em 24 h: ln previsto = 10,535. exp(IC) é um **IC da mediana** em reais: [R$ 34.998; R$ 40.423]. Média lognormal (fator e^(s²/2) = 1,958): R$ 73.634. Intervalo de previsão de uma perda: [R$ 3.866; R$ 365.951], 31,6 vezes mais largo em ln, porque soma a dispersão residual à incerteza da reta.

**(d)** Com dummies de tipo, o β₁ **controlado por tipo** é 0,02254 (IC [0,0195; 0,0256], mais estreito), contra o β₁ **simples** 0,01661; R² vai de 0,052 a 0,432. Razões de medianas contra Phishing:

| Tipo | Estimada | Programada | p-valor |
|---|---|---|---|
| Força bruta | 0,654 | 0,667 | 8,0×10⁻⁸ |
| Malware | 1,868 | 2,000 | 8,7×10⁻¹⁵ |
| Exploração de vulnerabilidade | 2,983 | 3,000 | 7,3×10⁻⁴⁷ |
| DDoS | 1,505 | 1,667 | 1,7×10⁻⁵ |
| Ransomware | 9,907 | 10,000 | 6,0×10⁻⁹⁶ |


> **Leitura do grupo.** Ao controlar o tipo de ataque, a variação estimada da mediana passa a 2,28% por hora e o intervalo do coeficiente passa a incluir o valor programado. Para detecção em vinte e quatro horas, o intervalo de confiança da mediana é de R$ 34.998 a R$ 40.423; o intervalo de previsão individual vai de R$ 3.866 a R$ 365.951. A ANDI não deve usar o intervalo mais estreito para provisionar a perda de um incidente específico.

## Questão 11 — Regressão múltipla

**(a)** MQO no painel (288 obs.), formato da Seção 10.7. A resposta é uma contagem; o MQO segue o enunciado, com heterocedasticidade esperada (item e).

| Variável | Coef. | EP | t | p | IC inf. | IC sup. |
|---|---|---|---|---|---|---|
| Intercept | 12,757 | 2,776 | 4,59 | 6,5×10⁻⁶ | 7,292 | 18,222 |
| servicos | 0,564 | 0,044 | 12,79 | 7,6×10⁻³⁰ | 0,477 | 0,650 |
| patch | -0,146 | 0,035 | -4,21 | 3,4×10⁻⁵ | -0,215 | -0,078 |
| treino | -0,325 | 0,056 | -5,78 | 1,9×10⁻⁸ | -0,436 | -0,215 |
| soc | -1,534 | 0,433 | -3,55 | 0,0005 | -2,385 | -0,682 |
| trimestre | 0,265 | 0,058 | 4,54 | 8,2×10⁻⁶ | 0,150 | 0,379 |

**(b)** F = 39,72 (p = 7,8×10⁻³¹), R² = 0,413, R² ajustado = 0,403; todos os t são significativos. Para a gestão: cada serviço a mais exposto à internet acrescenta, em média, 0,564 ataques por trimestre na unidade, mantidos os demais fatores; cada ponto percentual a mais de cobertura de patches muda o número de ataques em -0,146 por trimestre; +10 p.p. equivalem a -1,46; cada hora anual de treinamento muda o número de ataques em -0,325 por trimestre; 12 h equivalem a -3,90; ter SOC dedicado está associado a -1,534 ataques por trimestre em relação a uma unidade comparável sem SOC; a cada trimestre, a unidade típica recebe 0,265 ataques a mais: tendência de alta da ameaça.

**(c)** Estimado × verdadeiro:

| Variável | Estimado | Verdadeiro | z | IC contém? |
|---|---|---|---|---|
| servicos | 0,564 | 0,50 | 1,44 | sim |
| patch | -0,146 | -0,08 | -1,91 | sim |
| treino | -0,325 | -0,20 | -2,23 | não |
| soc | -1,534 | -1,40 | -0,31 | sim |
| trimestre | 0,265 | 0,15 | 1,97 | não |

3 de 5 ICs contêm o verdadeiro. Se independentes, P(todos) = 0,95⁵ = 0,774 e P(≤ 3) = 0,023. "95% de confiança" descreve o procedimento em amostras repetidas, não uma amostra; além de a tendência absorver a campanha e o treino ter só 24 valores distintos, a heterocedasticidade Poisson (item e) e a repetição das 24 unidades nos 12 trimestres estreitam os erros-padrão MQO clássicos (com EP robusto HC3, o EP de trimestre sobe a 0,060 e cobre 0,15; com EP agrupado por unidade, o EP de treino sobe a 0,067 e cobre −0,20, elevando a cobertura para 4/5).

**(d)** Com Q2–Q4 e campanha (trimestre 10): R² ajustado 0,403 → 0,431, F parcial = 4,55 (p = 0,0014). Campanha = 3,13 ataques por unidade (programado ≈ 3,09); Q4 = 0,97 (p = 0,102; implícito pelos S_m ≈ 1,37); Q2 e Q3 não significativos. O coeficiente do trimestre cai para 0,159.

**(e)** VIF máximo = 1,20. Breusch-Pagan p = 0,016; a variância dos resíduos vai de 5,65 (1º quartil de ajustado) a 15,98 (4º): o **funil** é esperado, pois na Poisson a variância é igual à média. 93,1% dos resíduos ficam dentro de ±2√ajustado.

![Resíduos × ajustados (envelope ±2√ajustado) e Q-Q](../saidas/figuras/q11e_residuos.png)

**(f)** Sobreajuste (`default_rng([202604, 11])`, treino nos trimestres 1–8, teste nos 9–12):

| Modelo | R² treino | R² aj. treino | RMSE treino | RMSE teste |
|---|---|---|---|---|
| sem ruído | 0,398 | 0,381 | 3,178 | 3,791 |
| com 5 ruídos | 0,407 | 0,374 | 3,153 | 3,844 |

O ruído sobe o R² de treino e piora a previsão de 2025.


> **Leitura do grupo.** O modelo explica 41% da variação dos ataques por unidade-trimestre. Mais serviços expostos se associam a mais ataques; patches, treinamento e SOC se associam a menos. Apenas 3 dos 5 intervalos contêm o valor programado. Quando a campanha de abril/2025 entra como indicador, o coeficiente do trimestre cai para 0,159. Extrapolar a tendência sem distinguir esse episódio pode inflar a projeção para 2026.

## Questão 12 — Séries temporais

**(a)** Totais anuais: 902, 964 e 1.099; a MM de 12 meses vai de 75,2 a 91,6 ataques/mês (tendência de alta). Suavização exponencial: α = 0,107. Pico em 2025-04: 165 ataques, contra 92,0 na média de março e maio de 2025.

![Série mensal com médias móveis e suavização exponencial](../saidas/figuras/q12a_serie_suavizacao.png)

**(b)** Decomposição **multiplicativa** (o gerador multiplica λ por S_m). **Decisão do grupo:** índices também sem t = 28.

| Mês | S_m | Todos | Sem t = 28 |
|---|---|---|---|
| Jan | 0,90 | 0,902 | 0,932 |
| Fev | 0,85 | 0,840 | 0,867 |
| Mar | 1,10 | 1,137 | 1,175 |
| Abr | 1,10 | 1,381 | 1,027 |
| Mai | 1,00 | 0,892 | 0,921 |
| Jun | 0,95 | 0,840 | 0,868 |
| Jul | 0,90 | 0,917 | 0,947 |
| Ago | 0,95 | 0,964 | 0,996 |
| Set | 1,00 | 1,023 | 1,057 |
| Out | 1,05 | 0,964 | 0,996 |
| Nov | 1,15 | 1,119 | 1,156 |
| Dez | 1,05 | 1,023 | 1,057 |

Erro absoluto médio contra S_m: 0,062 (todos) e 0,048 (sem t = 28); a campanha leva o índice de abril a 1,381.

**(c)** Nenhuma defasagem de 1 a 12 sai da faixa ±0,327: com 36 meses, a ACF não detecta a sazonalidade.

![Índices sazonais × S_m e ACF](../saidas/figuras/q12bc_indices_acf.png)

**(d)** Índices sem t = 28: abril/2025 a 4,80σ (σ global) e **8,60σ** (σ sem o mês); alarmes: 28; falsos alarmes: nenhum. Com índices de todos os meses e σ sem o mês, há falso alarme em t = 16. **Previsão de 2026** (decisão do grupo: índices e σ sem abril/2025): **1.153 ataques**, banda aproximada [1.094; 1.212].

**Ressalvas (decisões do grupo R01 e R02, issue #13).** Abril/2025 (t = 28) foi retirado apenas da estimação dos índices sazonais e do desvio residual da banda (σ = 8,71); a reta de tendência foi ajustada com os 36 meses, incluindo t = 28 (inclinação de 0,574 ataque/mês). Manter t = 28 na tendência é uma **hipótese sensível** a essa observação. A banda de 2026 é uma **aproximação** da decomposição em duas etapas: não inclui a incerteza de estimação da reta de tendência nem a covariância entre os 12 meses previstos.

![Modelo de tendência com sazonalidade e previsão de 2026](../saidas/figuras/q12d_previsao.png)


> **Leitura do grupo.** A série registra crescimento anual dos ataques, além do pico de 165 em abril/2025. O pico foi retirado da estimação dos índices sazonais: uma campanha isolada não deve ser tratada como efeito recorrente de abril. A previsão de 1.153 ataques em 2026 é uma referência para planejar capacidade, não uma previsão de quando haverá nova campanha.

## Questão 13 — Classificação

**(a)** Logística no treino (1.866 ataques de 2023–2024):

| Termo | Coef. | EP | RC | Programado | IC contém? |
|---|---|---|---|---|---|
| Intercept | -2,9473 | 0,2440 | 0,052 | -2,80 | sim |
| cvss | 0,4853 | 0,0357 | 1,625 | 0,45 | sim |
| tempo_deteccao_h | 0,0564 | 0,0055 | 1,058 | 0,06 | sim |
| soc | -0,8633 | 0,1299 | 0,422 | -0,80 | sim |
| treino | -0,0847 | 0,0135 | 0,919 | -0,08 | sim |
| fora_expediente | 0,3589 | 0,1142 | 1,432 | 0,50 | sim |

**(b)** Dummies de tipo: LR = 4,00 (5 gl, p = 0,549), não significativas, como esperado: no gerador, o tipo só age pelo CVSS. Sem o cvss, as dummies absorvem esse efeito (Ransomware 1,329, p = 2,1×10⁻⁸).

**(c)** Árvore (profundidade 3, random_state = 673802): importâncias cvss 0,526 e tempo 0,409. Regras "se-então" (`saidas/tabelas/q13c_regras_arvore.txt`; pesos = [não materializou, materializou] no treino):

```
|--- tempo_deteccao_h <= 15.14
|   |--- cvss <= 6.25
|   |   |--- cvss <= 4.85
|   |   |   |--- weights: [399.00, 78.00] class: 0
|   |   |--- cvss >  4.85
|   |   |   |--- weights: [307.00, 134.00] class: 0
|   |--- cvss >  6.25
|   |   |--- cvss <= 8.15
|   |   |   |--- weights: [192.00, 188.00] class: 0
|   |   |--- cvss >  8.15
|   |   |   |--- weights: [32.00, 80.00] class: 1
|--- tempo_deteccao_h >  15.14
|   |--- treino <= 10.44
|   |   |--- cvss <= 4.95
|   |   |   |--- weights: [50.00, 87.00] class: 1
|   |   |--- cvss >  4.95
|   |   |   |--- weights: [27.00, 140.00] class: 1
|   |--- treino >  10.44
|   |   |--- cvss <= 5.15
|   |   |   |--- weights: [43.00, 20.00] class: 0
|   |   |--- cvss >  5.15
|   |   |   |--- weights: [32.00, 57.00] class: 1
```

**(d)** Teste (2025), limiar 0,5:

| Modelo | VP | FP | FN | VN | Acurácia | Precisão | Recall | F1 | AUC |
|---|---|---|---|---|---|---|---|---|---|
| logística | 251 | 113 | 213 | 522 | 0,703 | 0,690 | 0,541 | 0,606 | 0,770 |
| árvore (prof. 3) | 197 | 87 | 267 | 548 | 0,678 | 0,694 | 0,425 | 0,527 | 0,723 |

![Curvas ROC no teste](../saidas/figuras/q13d_roc.png)

**(e)** FN = mediana da perda de 2023–2024 = R$ 29.247; FP = R$ 3.000. Limiar teórico = 0,093; limiar ótimo no treino = **0,14**. No teste, o custo cai de R$ 6,57 mi (limiar 0,5) para R$ 1,89 mi (71,2%), com recall 0,970. Baixar o limiar troca erros Tipo II (β, perdas não tratadas) por erros Tipo I (α, alarmes falsos): com FN muito mais caro, vale aceitar α maior.

![Custo esperado por limiar](../saidas/figuras/q13e_custo_limiar.png)


> **Leitura do grupo.** Os 6 intervalos da logística contêm os coeficientes programados. No teste de 2025, a logística separa melhor os casos com e sem perda do que a árvore (AUC de 0,770 contra 0,723). Com o limiar de 0,14 escolhido no treino, o custo calculado no teste cai de R$ 6,57 mi para R$ 1,89 mi. A troca para a ANDI é investigar mais alarmes falsos para deixar menos incidentes com perda passarem sem alerta.

## Questão 14 — SMC de risco e decisão

**(a) Modelar.** Perda anual = Σ_k Σ_{i=1..N_k} X_{k,i}, com N_k ~ Poisson(Λ_k) e X ~ Lognormal(μ_k, σ_k). Λ_k = Σ_u λ_u·p_u·w_(u,k): λ_u pela Q11 (trimestres 13–16), p_u pela logística da Q13 e w_(u,k) pela soma de p por tipo. O **thinning** vale porque, se os ataques são Poisson e cada um vira perda do tipo k com probabilidade p·w, as perdas do tipo k também são Poisson; é uma **aproximação** por unidade e tipo. Atual: 1.192 ataques e 493 perdas/ano; com controles: 774 e 140.

| Tipo | μ_k | σ_k | Λ_k atual | Λ_k controles | μ_k controles |
|---|---|---|---|---|---|
| Phishing | 9,951 | 0,978 | 141,7 | 36,2 | 9,705 |
| Força bruta | 9,575 | 0,952 | 80,1 | 17,5 | 9,301 |
| Malware | 10,512 | 0,926 | 81,4 | 24,1 | 10,317 |
| Exploração de vulnerabilidade | 10,969 | 0,984 | 104,9 | 37,0 | 10,789 |
| DDoS | 10,356 | 1,056 | 44,1 | 10,3 | 10,093 |
| Ransomware | 12,123 | 0,912 | 41,0 | 15,3 | 11,951 |

**(b)** 100.000 réplicas (`default_rng([202604, 14])`, números aleatórios comuns): média **R$ 34,93 mi**, mediana R$ 34,75 mi, DP R$ 3,36 mi, VaR 95% **R$ 40,74 mi**, VaR 99% **R$ 43,50 mi**, CVaR 95% **R$ 42,49 mi**, P(> R$ 30 mi) = 94,0%, EP da média R$ 10.618.

![Distribuição simulada da perda anual (estilo da Figura 12.6)](../saidas/figuras/q14b_histograma_perda_anual.png)

**(c)** Convergência:

| n | Média | EP | VaR 95% | Razão EP | √(n/n_ant.) |
|---|---|---|---|---|---|
| 1.000 | R$ 34,87 mi | R$ 107.874 | R$ 40,89 mi | — | — |
| 4.000 | R$ 34,91 mi | R$ 52.516 | R$ 40,70 mi | 2,05 | 2,00 |
| 16.000 | R$ 34,95 mi | R$ 26.529 | R$ 40,73 mi | 1,98 | 2,00 |
| 64.000 | R$ 34,93 mi | R$ 13.276 | R$ 40,73 mi | 2,00 | 2,00 |
| 100.000 | R$ 34,93 mi | R$ 10.618 | R$ 40,74 mi | 1,25 | 1,25 |

A razão entre EPs acompanha √(n/n_anterior): o erro cai como 1/√n.

![Convergência da perda média (± 1,96·EP) e do VaR 95% com n](../saidas/figuras/q14c_convergencia.png)

**(d)** Atual × com controles (formato da Seção 12.7.3):

| Métrica | Atual | Com controles | Redução | % |
|---|---|---|---|---|
| Perda média anual | R$ 34,93 mi | R$ 9,33 mi | R$ 25,60 mi | 73,3% |
| VaR 95% | R$ 40,74 mi | R$ 12,28 mi | R$ 28,46 mi | 69,8% |
| VaR 99% | R$ 43,50 mi | R$ 13,94 mi | R$ 29,56 mi | 68,0% |
| CVaR 95% | R$ 42,49 mi | R$ 13,32 mi | R$ 29,17 mi | 68,7% |

P(> R$ 30 mi) cai de 94,0% para 0,0%. O SOC entra na frequência (Q11) e na materialização (Q13); além disso, o tempo das unidades sem SOC é multiplicado por θ̂_SOC/θ̂_semSOC = 0,338, o que reduz p e, via β_tempo = 0,02254, desloca μ_k para baixo (severidade menor).

**Ressalva (decisão do grupo R04, issue #13).** No cenário com controles, σ_k é mantido igual ao desvio histórico de ln(perda) estimado em `perdas.csv`, como **hipótese conservadora**: apenas μ_k é deslocado pela redução do tempo de detecção. A sensibilidade de ±20% em σ (item f) continua avaliando essa hipótese: o benefício líquido é de R$ 13,70 mi com σ × 0,8 e de R$ 23,33 mi com σ × 1,2.

![Distribuições atual e com controles](../saidas/figuras/q14d_atual_vs_controles.png)

**(e)** Redução média R$ 25,60 mi; custo R$ 8,00 mi; **ROI = 220%**; P(controles + custo > atual) = 0,0%; custo máximo que se paga R$ 25,60 mi; benefício médio nos 5% piores anos R$ 30,27 mi.

**(f)** Sensibilidade (50.000 réplicas, `default_rng([202604, 141])`):

| Cenário | Redução média | Benefício líquido | ROI | Investir? |
|---|---|---|---|---|
| base | R$ 25,60 mi | R$ 17,60 mi | 220% | sim |
| σ × 0,8 | R$ 21,70 mi | R$ 13,70 mi | 171% | sim |
| σ × 1,2 | R$ 31,33 mi | R$ 23,33 mi | 292% | sim |
| Λ × 0,9 | R$ 23,04 mi | R$ 15,04 mi | 188% | sim |
| Λ × 1,1 | R$ 28,15 mi | R$ 20,15 mi | 252% | sim |

A decisão muda? **não**.

![Tornado do benefício líquido](../saidas/figuras/q14f_tornado.png)

**(g) Erro de modelo** (gerador verdadeiro, 10.000 anos, `default_rng([202604, 142])`):

| Métrica | Verdadeiro | SMC estimada | Razão |
|---|---|---|---|
| Média | R$ 34,27 mi | R$ 34,93 mi | 0,981 |
| Mediana | R$ 33,95 mi | R$ 34,75 mi | 0,977 |
| Desvio-padrão | R$ 3,81 mi | R$ 3,36 mi | 1,134 |
| VaR 95% | R$ 40,97 mi | R$ 40,74 mi | 1,006 |
| VaR 99% | R$ 44,72 mi | R$ 43,50 mi | 1,028 |
| CVaR 95% | R$ 43,37 mi | R$ 42,49 mi | 1,021 |
| P(perda > R$ 30 mi) | 88,1% | 94,0% | 0,937 |

O desvio estimado fica 11,8% abaixo do verdadeiro. Decomposição: ataques/ano 1.075,5 (verdadeiro) × 1.191,6 (estimado); materialização 0,431 × 0,414; severidade média R$ 73.973 × R$ 70.842. A frequência é superestimada (a tendência da Q11 carrega a campanha), o que desloca o centro-alto e explica P(> R$ 30 mi) maior na SMC estimada, compensando na média a subestimação de materialização e severidade. Já a **cauda extrema é subestimada** (VaR 99% e CVaR 95% menores que no gerador verdadeiro): a severidade verdadeira é uma mistura de Lognormais (mediana deslocada por e^(0,02·tempo), tempo Exponencial), mais pesada que uma Lognormal única por tipo; e a SMC ignora a incerteza dos parâmetros.

![Distribuição verdadeira × estimada](../saidas/figuras/q14g_erro_modelo.png)


> **Leitura do grupo.** Sem novos controles, a perda anual esperada é de R$ 34,93 mi e R$ 40,74 mi é o limite superado em cerca de 5% dos anos simulados. A redução esperada de R$ 25,60 mi supera o custo anual de R$ 8,00 mi nos cenários avaliados. O gerador programado produz média de R$ 34,27 mi, próxima da estimada, mas maior dispersão e cauda mais pesada. A decisão sobre o pacote e o dimensionamento da reserva devem ser avaliados separadamente: um benefício esperado não elimina o risco de perdas extremas.
