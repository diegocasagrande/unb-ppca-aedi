# Parecer executivo — Risco cibernético da ANDI em 2026

**Grupo 4 · Prova AEDI (PPCA/UnB) · entrega em 09/12/2026**

*[RASCUNHO DA IA — revisar pelo grupo]*

**1. Quanto a ANDI deve perder em 2026?** A perda esperada com incidentes cibernéticos é de
**R$ 34,93 mi** (mediana de R$ 34,75 mi). A perda só é superada em 5% dos anos acima de
**R$ 40,74 mi** (VaR 95%) e em 1% dos anos acima de **R$ 43,50 mi** (VaR 99%). Nos 5% piores
anos, a perda média é de **R$ 42,49 mi** (CVaR 95%). A chance de perder mais de R$ 30 milhões é de
94%. Esses números vêm de 100.000 anos simulados com os modelos estimados
nos dados de 2023–2025: cerca de 1.192 ataques e 493 incidentes com
perda por ano.

**2. O pacote de controles vale a pena?** **Sim.** Com cobertura de patches de 95%, 12 horas de treinamento e SOC
dedicado em todas as unidades, a perda esperada cai para **R$ 9,33 mi**: uma redução de
R$ 25,60 mi por ano para um custo de R$ 8,00 mi, o que dá **ROI de
220%**. A cauda também encolhe: o VaR 95% cai para R$ 12,28 mi (redução de
70%) e o CVaR 95% cai em R$ 29,17 mi. Em nenhum dos
anos simulados a perda com controles mais o custo do pacote superou a perda sem controles
(0%). O pacote continuaria se pagando até um custo de
R$ 25,60 mi por ano. Variando a severidade e a frequência, o benefício líquido fica entre
R$ 13,70 mi e R$ 23,33 mi, e a decisão não muda.

**3. Quão confiáveis são esses números?** A simulação é precisa: o erro de simulação da perda média é de
R$ 10.618. A incerteza relevante é a do modelo. Ao comparar com o processo verdadeiro, a perda média
real seria de R$ 34,27 mi, próxima da estimada, mas a dispersão real é maior: o desvio estimado
fica 11,8% abaixo do verdadeiro, e o VaR 99% verdadeiro é de
R$ 44,72 mi. Limitações que a diretoria deve considerar:

- **Frequência projetada a partir de uma tendência curta.** Com só três anos de dados e uma campanha de ataques em
  abril/2025, o modelo projeta 1.192 ataques por ano, contra
  1.076 no processo verdadeiro. A tendência pode mudar.
- **Cauda subestimada.** A severidade foi modelada por uma única Lognormal por tipo de ataque, mais leve na cauda
  que a realidade. O VaR e o CVaR devem ser lidos como piso, não como teto.
- **Modelos envelhecem.** O VaR calibrado em 2023–2024 foi excedido 25 vezes em 2025,
  contra 14,4 esperadas. O modelo deve ser recalibrado pelo menos uma vez por ano.
- **Efeito dos controles estimado, não observado.** O ganho do pacote vem dos modelos ajustados nas unidades que já
  têm SOC; a implantação real pode render menos.

**Recomendação:** aprovar o pacote de controles e reservar orçamento de risco com base no VaR 95%, revisando o
modelo com os dados de 2026.
