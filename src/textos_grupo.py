"""Templates das seções "Leitura do grupo" e do parecer executivo (Q15).

REGRAS
- Nenhum número digitado: todo valor entra por marcador {{chave|formato}} que aponta para
  saidas/resultados.json (ver src/marcadores.py). src/checar_textos.py verifica as chaves e
  procura algarismos fora dos marcadores.
"""

LEITURA = {
    "q01": """Na base simulada da ANDI, ocorreram {{q01.gerador_resumo.n_ataques|int}} ataques,
contra {{q01.gerador_resumo.lambda_total_programado|n1}} esperados pelo mecanismo programado. Desses ataques,
{{q01.gerador_resumo.n_materializados|int}} geraram perda. A diferença entre o total observado e o esperado
não é por si só sinal de erro: o total observado é uma realização do gerador. Os testes KS não indicaram
diferença entre as amostras das inversas implementadas e as de referência. A Lognormal permite modelar perdas
positivas e assimétricas, inclusive incidentes raros de grande impacto.""",

    "q02": """As médias observadas acompanham as taxas programadas: a correlação entre elas é
{{q02.a.correlacao_obs_teorica|n3}}. A comparação por unidade aponta
{{q02.a.n_unidades_abs_z_maior_1_96|int}} desvios além do limite de referência, contra
{{q02.a.esperado_sob_h0|n1}} esperados ao acaso. No agregado, diferenças entre unidades respondem por
{{q02.b.decomposicao_variancia.fracao_entre_unidades|pct0}} da variância. Para comparar a exposição das
unidades da ANDI, a taxa de cada unidade é mais informativa que uma taxa única para toda a organização.""",

    "q03": """Para descrever um incidente típico, use a mediana de
{{q03.c.posicao[tipo=Geral].mediana|rs}}. Para estimar a perda total esperada, use a média por incidente,
{{q03.c.posicao[tipo=Geral].media|rs}}, em conjunto com a frequência. A diferença entre essas medidas mostra
quanto as perdas altas pesam no orçamento. A primeira classe já reúne
{{q03.b.fracao_na_primeira_classe|pct0}} dos casos, mas isso não torna seu ponto médio uma boa medida da perda típica.""",

    "q04": """Os {{q04.b.n_outliers_geral|int}} casos extremos somam
{{q04.b.fatia_perda_outliers_geral|pct0}} da perda observada. Excluí-los sem evidência de erro esconderia parte
do risco relevante para a ANDI. {{q04.a.tipo_maior_cv}} apresenta a maior dispersão relativa
(CV de {{q04.a.maior_cv|n2}}). A correlação de {{q04.d.corr_patch_n_ataques_painel|n3}} entre patches e ataques
não isola a exposição das unidades. O VaR histórico mensal de {{q04.e.var95_mensal|mi}} também merece cautela:
a variação ao retirar o mês de maior perda é de {{q04.e.variacao_pct_sem_maior_mes|pct1}}.""",

    "q05": """Ransomware gera perda em {{q05.a.p_materializou_dado_ransomware|pct0}} dos ataques desse
tipo, mas representa {{q05.a.p_ransomware_dado_materializou|pct0}} dos incidentes com perda. As duas
probabilidades respondem a perguntas distintas. A materialização é menos frequente com SOC
({{q05.b.p_materializou_dado_soc|pct0}}) do que sem SOC ({{q05.b.p_materializou_dado_sem_soc|pct0}}).
A triagem por CVSS detecta {{q05.c.sensibilidade|pct0}} dos casos com perda, e a proporção de alertas
que realmente correspondem a perdas cai de {{q05.c.vpp_bayes|pct0}} para
{{q05.c.vpp_prevalencia_metade|pct0}} se a prevalência cair pela metade.""",

    "q06": """Na unidade {{q06.a.unidade}}, a probabilidade mensal de seis ou mais ataques é
{{q06.a.p_N_maior_igual_6_poisson|n3}} pela Poisson, ante {{q06.a.p_N_maior_igual_6_empirica|n3}} pela frequência
observada. O ajuste Exponencial para o tempo de detecção se refere ao expediente; não deve ser extrapolado
sem verificar o desempenho fora dele. Os testes na escala log para ransomware e phishing não rejeitam
a normalidade, o que sustenta o uso da Lognormal sem garantir a precisão das estimativas na cauda.""",

    "q07": """Ao incluir os ataques fora do expediente, o tempo médio nas unidades com SOC fica em
{{q07.a.tabela[recorte=todos&soc=1].media|n2}} h. Para avaliar o contrato, a ANDI deve definir o horário
a que a meta se aplica. A margem de erro atual para a taxa de materialização é de
{{q07.b.margem_atual|pp1}}. Na simulação com trinta incidentes, a distribuição da média ainda tem assimetria de
{{q07.c.tabela[m=30].assimetria_das_medias|n2}}: acertar o erro-padrão não garante que um intervalo simétrico
represente bem a distribuição.""",

    "q08": """Para todos os ataques, há evidência de atraso médio acima da meta contratual;
no expediente, o teste não indica violação. Isso não prova que o contrato seja cumprido em cada incidente.
O teste de materialização indica taxa acima da meta (p-valor {{q08.b.p_valor|n3}}). Em 2025, ocorreram
{{q08.d.kupiec.N_excecoes|int}} violações do VaR por unidade-mês, ante {{q08.d.kupiec.esperado|n1}}
esperadas. A rejeição no teste de Kupiec é motivo para recalibrar o limite e repetir o teste fora da amostra.""",

    "q09": """Na regressão simples, uma hora adicional até a detecção está associada a uma perda
mediana {{q09.b.variacao_pct_por_hora|n2}}% maior, abaixo dos {{q09.b.variacao_pct_por_hora_programada|n2}}%
programados. O ajuste explica pouco da dispersão das perdas. A associação é calculada entre incidentes
que geraram perda e não separa o efeito do tempo das diferenças entre tipos de ataque.""",

    "q10": """Ao controlar o tipo de ataque, a variação estimada da mediana passa a
{{q10.d.variacao_pct_por_hora_controlado|n2}}% por hora e o intervalo do coeficiente passa a incluir o valor
programado. Para detecção em vinte e quatro horas, o intervalo de confiança da mediana é de
{{q10.c.ic_mediana_rs.0|rs}} a {{q10.c.ic_mediana_rs.1|rs}}; o intervalo de previsão individual vai de
{{q10.c.ip_perda_individual_rs.0|rs}} a {{q10.c.ip_perda_individual_rs.1|rs}}. A ANDI não deve usar
o intervalo mais estreito para provisionar a perda de um incidente específico.""",

    "q11": """O modelo explica {{q11.b.r2|pct0}} da variação dos ataques por unidade-trimestre.
Mais serviços expostos se associam a mais ataques; patches, treinamento e SOC se associam a menos.
Apenas {{q11.c.n_ic_contem_verdadeiro|int}} dos {{q11.c.de|int}} intervalos contêm o valor programado.
Quando a campanha de abril/2025 entra como indicador, o coeficiente do trimestre cai para
{{q11.d.betas_modelo_sazonal.trimestre|n3}}. Extrapolar a tendência sem distinguir esse episódio pode
inflar a projeção para 2026.""",

    "q12": """A série registra crescimento anual dos ataques, além do pico de
{{q12.a.abril_2025|int}} em abril/2025. O pico foi retirado da estimação dos índices sazonais: uma campanha
isolada não deve ser tratada como efeito recorrente de abril. A previsão de
{{q12.d.previsao_total_2026|int}} ataques em 2026 é uma referência para planejar capacidade, não uma previsão
de quando haverá nova campanha.""",

    "q13": """Os {{q13.a.n_ic_contem_programado|int}} intervalos da logística contêm os coeficientes
programados. No teste de 2025, a logística separa melhor os casos com e sem perda do que a árvore (AUC de
{{q13.d.metricas[modelo=logística].auc|n3}} contra {{q13.d.metricas[modelo=árvore (prof. 3)].auc|n3}}).
Com o limiar de {{q13.e.limiar_otimo_treino|n2}} escolhido no treino, o custo calculado no teste cai de
{{q13.e.teste_limiar_0_5.custo_total|mi}} para {{q13.e.teste_limiar_otimo.custo_total|mi}}. A troca para a ANDI
é investigar mais alarmes falsos para deixar menos incidentes com perda passarem sem alerta.""",

    "q14": """Sem novos controles, a perda anual esperada é de {{q14.b.atual.media|mi}} e
{{q14.b.atual.var95|mi}} é o limite superado em cerca de 5% dos anos simulados. A redução esperada de
{{q14.e.reducao_media|mi}} supera o custo anual de {{q14.e.custo_pacote|mi}} nos cenários avaliados.
O gerador programado produz média de {{q14.g.verdadeiro.media|mi}}, próxima da estimada, mas maior dispersão
e cauda mais pesada. A decisão sobre o pacote e o dimensionamento da reserva devem ser avaliados
separadamente: um benefício esperado não elimina o risco de perdas extremas.""",
}

PARECER = """# Parecer executivo — Risco cibernético da ANDI em 2026

**Grupo 4 · Prova AEDI (PPCA/UnB) · entrega em 09/12/2026**

**1. Quanto a ANDI pode perder em 2026?** Sem novos controles, a perda esperada é de
**{{q14.b.atual.media|mi}}**. Nos anos simulados, a perda supera **{{q14.b.atual.var95|mi}}** em cerca de 5% dos
anos (VaR 95%) e **{{q14.b.atual.var99|mi}}** em cerca de 1% dos anos (VaR 99%). Nos 5% piores anos, a perda
média sobe para **{{q14.b.atual.cvar95|mi}}** (CVaR 95%). O VaR ajuda a dimensionar a reserva; o CVaR mostra
quanto a ANDI pode perder, em média, quando esse limite é ultrapassado.

**2. Vale a pena adotar o pacote?** **Recomendação: aprovar.** Com 95% de cobertura de patches, 12 horas de
treinamento e SOC dedicado em todas as unidades, a redução anual esperada é de **{{q14.e.reducao_media|mi}}**,
para um custo de {{q14.e.custo_pacote|mi}} (**ROI de {{q14.e.roi|pct0}}**). O VaR 95% cai para
{{q14.d.com_controles.var95|mi}} e o CVaR 95% diminui em {{q14.e.reducao_cvar95|mi}}. Nos cenários de
sensibilidade, o benefício líquido varia de {{q14.f.beneficio_liquido_min|mi}} a
{{q14.f.beneficio_liquido_max|mi}}. O retorno projetado não é garantia de economia em um ano real.

**3. O que pode mudar a decisão ou a reserva?** A perda média estimada está próxima da média do gerador
programado, de {{q14.g.verdadeiro.media|mi}}, mas o VaR 99% desse gerador é maior:
{{q14.g.verdadeiro.var99|mi}}. As limitações mais importantes para a diretoria são:

- **Histórico curto.** A campanha de abril/2025 pode influenciar a tendência usada para projetar ataques.
- **Perdas extremas subestimadas.** Uma única Lognormal por tipo de ataque não reproduz toda a cauda do
  gerador programado. A reserva não deve tratar o VaR como teto.
- **Calibração perde validade.** O VaR histórico teve {{q08.d.kupiec.N_excecoes|int}} violações em 2025,
  ante {{q08.d.kupiec.esperado|n1}} esperadas.
- **Benefício ainda não observado.** O efeito do pacote vem dos modelos; deve ser conferido depois da implantação.

Use o VaR 95% como referência inicial de orçamento, preserve margem para cenários mais severos e
recalibre as estimativas com os dados de 2026.
"""
