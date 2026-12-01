"""Templates das seções "Leitura do grupo" e do parecer executivo (Q15).

REGRAS
- Nenhum número digitado: todo valor entra por marcador {{chave|formato}} que aponta para
  saidas/resultados.json (ver src/marcadores.py). src/checar_textos.py verifica as chaves e
  procura algarismos fora dos marcadores.
- Cada texto começa com a marca "[RASCUNHO DA IA — revisar pelo grupo]". O grupo reescreve e,
  só então, remove a marca. A IA não remove essa marca por conta própria.
"""

MARCA = "[RASCUNHO DA IA — revisar pelo grupo]"

LEITURA = {
    "q01": MARCA + """ O gerador reproduz a ANDI que a equipe de risco especificou: com a semente
{{q01.gerador_resumo.semente}}, as {{q01.gerador_resumo.n_unidades|int}} unidades (das quais
{{q01.gerador_resumo.n_unidades_com_soc|int}} com SOC) sofreram {{q01.gerador_resumo.n_ataques|int}} ataques em
três anos, contra {{q01.gerador_resumo.lambda_total_programado|n1}} esperados pelo λ programado, e
{{q01.gerador_resumo.n_materializados|int}} viraram perda. As inversas que programamos para a Exponencial e a
Triangular são indistinguíveis das funções do numpy (menor p-valor do KS:
{{q01.q01b_inversa_vs_numpy[caso=Exponencial(θ=4)].ks_p_valor|n3}}), o que dá confiança no sorteio. A escolha
da Lognormal para a severidade é a decisão mais importante da Parte A: uma Normal daria probabilidade a perdas
negativas e esconderia justamente os incidentes caros que dominam o risco.""",

    "q02": MARCA + """ As médias observadas acompanham o λ programado (correlação de
{{q02.a.correlacao_obs_teorica|n3}} entre unidades), com {{q02.a.n_unidades_abs_z_maior_1_96|int}} unidades fora do
IC de 95% contra {{q02.a.esperado_sob_h0|n1}} esperadas ao acaso — um pouco acima, mas compatível com a flutuação de
uma amostra de três anos. Dentro de uma unidade, a contagem é praticamente Poisson; juntar unidades diferentes cria
superdispersão aparente (índice var/média de {{q02.b.agregado_indice_var_media|n2}}): a heterogeneidade entre unidades responde por
{{q02.b.decomposicao_variancia.fracao_entre_unidades|pct0}} da variância. Para a gestão, isso significa que a ANDI
não tem um risco "médio": tem unidades com exposições muito diferentes.""",

    "q03": MARCA + """ A perda típica de um incidente é a mediana, {{q03.c.posicao[tipo=Geral].mediana|rs}}: metade das
perdas fica abaixo desse valor. A média, {{q03.c.posicao[tipo=Geral].media|rs}}, é bem maior porque poucos
incidentes muito caros a puxam para cima — e é ela que deve entrar no orçamento, já que o custo anual é a soma de
todos os incidentes, inclusive os caros. A moda pela classe modal não serve aqui: com perdas tão assimétricas, a
primeira classe concentra {{q03.b.fracao_na_primeira_classe|pct0}} dos casos e seu ponto médio não representa
nenhum incidente real.""",

    "q04": MARCA + """ Os {{q04.b.n_outliers_geral|int}} outliers concentram {{q04.b.fatia_perda_outliers_geral|pct0}} de
toda a perda: removê-los apagaria mais da metade do prejuízo. Eles são a essência do risco cibernético, não erro de
registro. O {{q04.a.tipo_maior_cv}} é o tipo mais imprevisível em termos relativos (CV de {{q04.a.maior_cv|n2}}),
e o efeito protetor do patch só fica visível quando se controla a exposição (correlação simples de
{{q04.d.corr_patch_n_ataques_painel|n3}} com o número de ataques). O VaR histórico mensal de
{{q04.e.var95_mensal|mi}} se apoia em poucos meses da cauda e muda {{q04.e.variacao_pct_sem_maior_mes|pct1}} ao
retirar um único mês.""",

    "q05": MARCA + """ Um ransomware vira perda em {{q05.a.p_materializou_dado_ransomware|pct0}} das vezes, mas é só
{{q05.a.p_ransomware_dado_materializou|pct0}} das perdas, porque é raro. Ter SOC está fortemente associado a menos
materialização ({{q05.b.p_materializou_dado_soc|pct0}} contra {{q05.b.p_materializou_dado_sem_soc|pct0}}). A regra
de triagem por CVSS é seletiva demais: pega {{q05.c.sensibilidade|pct0}} dos ataques que viram perda e, quando
dispara, acerta {{q05.c.vpp_bayes|pct0}} das vezes; se a prevalência cair pela metade, o acerto cai para
{{q05.c.vpp_prevalencia_metade|pct0}}. Uma regra fixa por CVSS não acompanha mudanças no cenário de ameaça.""",

    "q06": MARCA + """ As três distribuições se sustentam nos dados: a Poisson descreve a unidade
{{q06.a.unidade}} (P(N ≥ seis) de {{q06.a.p_N_maior_igual_6_poisson|n3}} contra {{q06.a.p_N_maior_igual_6_empirica|n3}}
observado), a Exponencial descreve o tempo de detecção no expediente e a Lognormal descreve a severidade de
ransomware e phishing (Shapiro p de {{q06.c.Ransomware.shapiro_p|n3}} e {{q06.c.Phishing.shapiro_p|n3}}). As maiores
perdas parecem extremas em reais, mas são esperáveis na escala log — por isso a ANDI deve tratar perdas de centenas
de milhares de reais como parte do cenário normal, não como exceção.""",

    "q07": MARCA + """ O SOC cumpre o tempo de detecção contratado no expediente, mas fora dele o tempo é maior, e a
média geral fica em {{q07.a.tabela[recorte=todos&soc=1].media|n2}} h nas unidades com SOC. A amostra já basta para estimar
a taxa de materialização com margem de {{q07.b.margem_atual|pp1}}. O TCL funciona para o desvio das médias, mas,
com trinta incidentes, as médias ainda são assimétricas (assimetria de
{{q07.c.tabela[m=30].assimetria_das_medias|n2}}): intervalos "normais" para a perda média de poucos incidentes
subestimam o risco.""",

    "q08": MARCA + """ O teste rejeita o "no máximo quatro horas" quando se usam todos os ataques (t =
{{q08.a.todos.t|n2}}), mas não no expediente (t = {{q08.a.expediente.t|n2}}): a cláusula do contrato precisa dizer
se vale fora do horário. A ANDI está acima da meta de materialização (p-valor {{q08.b.p_valor|n3}}). O VaR por
unidade-mês calibrado em 2023–2024 foi excedido {{q08.d.kupiec.N_excecoes|int}} vezes em 2025, contra
{{q08.d.kupiec.esperado|n1}} esperadas, e o teste de Kupiec o rejeita: com a ameaça em alta, um VaR histórico
envelhece rápido e precisa ser recalibrado.""",

    "q09": MARCA + """ Cada hora a mais até a detecção está associada a uma perda mediana
{{q09.b.variacao_pct_por_hora|n2}}% maior. O R² baixo ({{q09.c.r2|n3}}) não enfraquece essa conclusão: o tempo
explica pouco da variação total porque o tipo de ataque pesa muito mais, mas o efeito marginal do tempo é estimado
com precisão. Como só vemos perdas de ataques que se materializaram, e os tipos baratos só viram perda quando a
detecção demora, a regressão simples subestima o efeito do tempo.""",

    "q10": MARCA + """ Controlando o tipo de ataque, o efeito do tempo sobe para
{{q10.d.variacao_pct_por_hora_controlado|n2}}% por hora e o IC passa a ser {{q10.d.ic95_beta1_controlado.0|n4}} a
{{q10.d.ic95_beta1_controlado.1|n4}}, contendo o valor programado. Para um ataque detectado em vinte e quatro horas, a
perda típica fica entre {{q10.c.ic_mediana_rs.0|rs}} e {{q10.c.ic_mediana_rs.1|rs}}, mas uma perda individual pode
ir de {{q10.c.ip_perda_individual_rs.0|rs}} a {{q10.c.ip_perda_individual_rs.1|rs}}: a ANDI consegue prever a perda
média, não a de um incidente específico.""",

    "q11": MARCA + """ O modelo explica {{q11.b.r2|pct0}} da variação dos ataques por unidade-trimestre e todos os
fatores têm o sinal esperado: serviços expostos aumentam os ataques; patch, treino e SOC os reduzem. Só
{{q11.c.n_ic_contem_verdadeiro|int}} dos {{q11.c.de|int}} ICs contêm o valor verdadeiro, principalmente porque a
tendência absorve a campanha de abril/2025; com o indicador de campanha, o coeficiente do trimestre cai para
{{q11.d.betas_modelo_sazonal.trimestre|n3}}. Para 2026, isso alerta que a projeção de frequência pode estar
inflada.""",

    "q12": MARCA + """ Os ataques sobem ano a ano ({{q12.a.total_por_ano.2023|int}}, {{q12.a.total_por_ano.2024|int}} e
{{q12.a.total_por_ano.2025|int}}). A campanha de abril/2025 aparece como um pico de {{q12.a.abril_2025|int}} ataques
e é detectada pela regra dos três sigmas. Excluímos abril/2025 do cálculo dos índices sazonais para que a campanha
não contamine a sazonalidade; com isso, a previsão de 2026 é de {{q12.d.previsao_total_2026|int}} ataques, acima
de 2025 mesmo sem campanha.""",

    "q13": MARCA + """ A regressão logística recupera o mecanismo de materialização (todos os
{{q13.a.n_ic_contem_programado|int}} ICs contêm o valor programado) e prevê melhor que a árvore em 2025 (AUC
{{q13.d.metricas[modelo=logística].auc|n3}} contra {{q13.d.metricas[modelo=árvore (prof. 3)].auc|n3}}). Como um
falso negativo custa {{q13.e.custo_FN_mediana_treino|rs}} e um falso positivo custa
{{q13.e.custo_FP|rs}}, o limiar ótimo é {{q13.e.limiar_otimo_treino|n2}}, e o custo esperado em 2025 cai de
{{q13.e.teste_limiar_0_5.custo_total|mi}} para {{q13.e.teste_limiar_otimo.custo_total|mi}}. A ANDI deve aceitar
muito mais alarmes falsos em troca de deixar escapar menos perdas.""",

    "q14": MARCA + """ A perda esperada para 2026 é de {{q14.b.atual.media|mi}}, e só é superada em um a cada vinte
anos acima de {{q14.b.atual.var95|mi}}. O pacote de controles reduz a perda média em {{q14.e.reducao_media|mi}} por
ano, a um custo de {{q14.e.custo_pacote|mi}}, e se paga em todas as réplicas e em todos os cenários de
sensibilidade. A comparação com o gerador verdadeiro mostra que a SMC acerta a média, mas subestima a dispersão e
a cauda extrema: o VaR e o CVaR devem ser lidos como piso.""",
}

PARECER = """# Parecer executivo — Risco cibernético da ANDI em 2026

**Grupo 4 · Prova AEDI (PPCA/UnB) · entrega em 09/12/2026**

*""" + MARCA + """*

**1. Quanto a ANDI deve perder em 2026?** A perda esperada com incidentes cibernéticos é de
**{{q14.b.atual.media|mi}}** (mediana de {{q14.b.atual.mediana|mi}}). A perda só é superada em 5% dos anos acima de
**{{q14.b.atual.var95|mi}}** (VaR 95%) e em 1% dos anos acima de **{{q14.b.atual.var99|mi}}** (VaR 99%). Nos 5% piores
anos, a perda média é de **{{q14.b.atual.cvar95|mi}}** (CVaR 95%). A chance de perder mais de R$ 30 milhões é de
{{q14.b.atual.p_maior_30mi|pct0}}. Esses números vêm de {{q14.b.n|int}} anos simulados com os modelos estimados
nos dados de 2023–2025: cerca de {{q14.a.ataques_ano_atual|int}} ataques e {{q14.a.perdas_ano_atual|int}} incidentes com
perda por ano.

**2. O pacote de controles vale a pena?** **Sim.** Com cobertura de patches de 95%, 12 horas de treinamento e SOC
dedicado em todas as unidades, a perda esperada cai para **{{q14.d.com_controles.media|mi}}**: uma redução de
{{q14.e.reducao_media|mi}} por ano para um custo de {{q14.e.custo_pacote|mi}}, o que dá **ROI de
{{q14.e.roi|pct0}}**. A cauda também encolhe: o VaR 95% cai para {{q14.d.com_controles.var95|mi}} (redução de
{{q14.d.tabela[metrica=VaR 95%].reducao_pct|pct0}}) e o CVaR 95% cai em {{q14.e.reducao_cvar95|mi}}. Em nenhum dos
anos simulados a perda com controles mais o custo do pacote superou a perda sem controles
({{q14.e.p_controles_mais_custo_maior_que_atual|pct0}}). O pacote continuaria se pagando até um custo de
{{q14.e.custo_maximo_que_se_paga|mi}} por ano. Variando a severidade e a frequência, o benefício líquido fica entre
{{q14.f.beneficio_liquido_min|mi}} e {{q14.f.beneficio_liquido_max|mi}}, e a decisão não muda.

**3. Quão confiáveis são esses números?** A simulação é precisa: o erro de simulação da perda média é de
{{q14.b.atual.ep_media|rs}}. A incerteza relevante é a do modelo. Ao comparar com o processo verdadeiro, a perda média
real seria de {{q14.g.verdadeiro.media|mi}}, próxima da estimada, mas a dispersão real é maior: o desvio estimado
fica {{q14.g.desvio_estimado_abaixo_do_verdadeiro_frac|pct1}} abaixo do verdadeiro, e o VaR 99% verdadeiro é de
{{q14.g.verdadeiro.var99|mi}}. Limitações que a diretoria deve considerar:

- **Frequência projetada a partir de uma tendência curta.** Com só três anos de dados e uma campanha de ataques em
  abril/2025, o modelo projeta {{q14.g.decomposicao.ataques_ano_estimado|int}} ataques por ano, contra
  {{q14.g.decomposicao.ataques_ano_verdadeiro|int}} no processo verdadeiro. A tendência pode mudar.
- **Cauda subestimada.** A severidade foi modelada por uma única Lognormal por tipo de ataque, mais leve na cauda
  que a realidade. O VaR e o CVaR devem ser lidos como piso, não como teto.
- **Modelos envelhecem.** O VaR calibrado em 2023–2024 foi excedido {{q08.d.kupiec.N_excecoes|int}} vezes em 2025,
  contra {{q08.d.kupiec.esperado|n1}} esperadas. O modelo deve ser recalibrado pelo menos uma vez por ano.
- **Efeito dos controles estimado, não observado.** O ganho do pacote vem dos modelos ajustados nas unidades que já
  têm SOC; a implantação real pode render menos.

**Recomendação:** aprovar o pacote de controles e reservar orçamento de risco com base no VaR 95%, revisando o
modelo com os dados de 2026.
"""
