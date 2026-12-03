"""Relatório técnico (Q1–Q14) e parecer executivo (Q15).

Todo número dos textos vem de saidas/resultados.json, por meio de Valores/renderizar
(src/marcadores.py). Nenhum valor é digitado. As seções "Leitura do grupo" e o parecer vêm de
src/textos_grupo.py (textos revisados pelo grupo).

Saídas em relatorio/: relatorio_tecnico.{md,docx,pdf}, parecer_executivo.{md,docx,pdf} e
parecer_numeros.csv (cada número do parecer com a chave de origem).
Conversão: pandoc (md → docx; md → html) e Playwright/Chromium (html → pdf, A4).
"""
from __future__ import annotations

import csv
import shutil
import subprocess
from pathlib import Path

from src import util
from src.marcadores import Valores, carregar_resultados, renderizar
from src.textos_grupo import LEITURA, PARECER

DIR = util.RAIZ / "relatorio"
FIG = "../saidas/figuras"

CSS_RELATORIO = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 9.6pt; line-height: 1.32; max-width: none; margin: 0; padding: 0; }
h1 { font-size: 16pt; margin: 0 0 4pt 0; } h2 { font-size: 12.5pt; margin: 12pt 0 4pt 0; border-bottom: 1px solid #999; page-break-after: avoid; }
h3 { font-size: 10.5pt; margin: 8pt 0 3pt 0; page-break-after: avoid; }
p { margin: 3pt 0; text-align: justify; } ul { margin: 2pt 0 2pt 14pt; padding: 0; } li { margin: 1pt 0; }
table { border-collapse: collapse; margin: 4pt 0; font-size: 8.4pt; page-break-inside: avoid; }
th, td { border: 1px solid #bbb; padding: 1.5pt 4pt; } th { background: #eee; }
figure { margin: 4pt 0; text-align: center; page-break-inside: avoid; }
figure img { max-width: 82%; max-height: 7.2cm; } figcaption { font-size: 8pt; color: #444; }
blockquote { margin: 4pt 0; padding: 3pt 8pt; background: #f5f5f0; border-left: 3px solid #b08900; font-size: 9pt; }
nav#TOC { font-size: 8.6pt; columns: 2; } nav#TOC ul { list-style: none; margin-left: 8pt; }
header#title-block-header h1.title { font-size: 16pt; margin: 0 0 6pt 0; text-align: left; }
"""

CSS_PARECER = """
@page { size: A4; margin: 13mm 15mm 12mm 15mm; }
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 9.4pt; line-height: 1.3; max-width: none; margin: 0; padding: 0; }
h1 { font-size: 14pt; margin: 0 0 3pt 0; } p { margin: 3pt 0; text-align: justify; }
ul { margin: 2pt 0 2pt 14pt; padding: 0; } li { margin: 1.5pt 0; text-align: justify; }
header#title-block-header { display: none; }
"""


# ---------------------------------------------------------------- utilidades de texto
def figura(nome: str, legenda: str) -> str:
    return f"![{legenda}]({FIG}/{nome}.png)\n"


def tabela(V: Valores, base: str, chave_linha: str | None, linhas: list, colunas: list[tuple[str, str, str]]) -> str:
    """Tabela Markdown; cada célula é um marcador resolvido (base[filtro].campo)."""
    cab = "| " + " | ".join(h for _, h, _ in colunas) + " |\n|" + "---|" * len(colunas) + "\n"
    corpo = ""
    for ln in linhas:
        sel = f"{base}[{chave_linha}={ln}]" if chave_linha else f"{base}.{ln}"
        corpo += "| " + " | ".join(V(f"{sel}.{campo}", fmt) for campo, _, fmt in colunas) + " |\n"
    return cab + corpo


def leitura(q: str, R: dict, rastro: list) -> str:
    txt = renderizar(LEITURA[q], R, rastro).replace("\n", " ")
    return f"\n> **Leitura do grupo.** {txt}\n"


# ---------------------------------------------------------------- relatório técnico
def montar_relatorio(R: dict, rastro: list) -> str:
    V = Valores(R, rastro)
    TIPOS = util.TIPOS
    s = []
    s.append("---\ntitle: \"Prova AEDI — ANDI: Risco Cibernético por Simulação de Monte Carlo\"\nlang: pt-BR\n---\n")
    s.append(f"**Relatório técnico · Grupo 4 · semente {V('q01.gerador_resumo.semente')} · entrega em 09/12/2026**  \n"
             "Disciplina Análise Estatística de Dados e Informações (PPCA/UnB) · Prof. João Carlos Félix Souza  \n"
             "Integrantes: Diego Casagrande, Mateus Martins, Silvio Sznifer e Vinícius Chiconato.\n")
    s.append("Todo número deste relatório é lido de `saidas/resultados.json`, gerado por `python main.py --grupo 4`. "
             "Nível de significância α = 5%. As seções **Leitura do grupo** foram revisadas pelo grupo; "
             "o apoio de IA está documentado no Memorial.\n")
    s.append("**Reprodutibilidade.** As bases têm os hashes SHA-256 "
             f"unidades `{V('bases.sha256.unidades')[:12]}…`, ataques `{V('bases.sha256.ataques')[:12]}…`, "
             f"perdas `{V('bases.sha256.perdas')[:12]}…`, painel `{V('bases.sha256.painel_trimestral')[:12]}…` e "
             f"série `{V('bases.sha256.serie_mensal')[:12]}…` (arquivo `dados/sha256.json`).\n")

    # ----------------------------------------------------------- Q1
    s.append("## Questão 1 — Implementação do gerador\n")
    s.append("**(a) Os quatro passos da Seção 12.2.** `src/gerador.py` está dividido em blocos: **MODELAR** (parâmetros "
             "das Etapas A1–A5), **SORTEAR** (função `gerar`, com um único fluxo `default_rng(202604)` na ordem A1 → por mês: "
             "Poisson das 24 unidades → por unidade: dia, tipo, fora, cvss, tempo, materialização, ε), **CALCULAR** "
             "(montagem das cinco bases, `montar_bases`) e **ANALISAR** (verificação da Questão 2). "
             f"O gerador produziu {V('q01.gerador_resumo.n_ataques', 'int')} ataques e {V('q01.gerador_resumo.n_materializados', 'int')} perdas "
             f"(perda total de {V('q01.gerador_resumo.perda_total_rs', 'mi')}).\n")
    s.append("**(b) Sorteio a partir da uniforme (Seção 12.5).** Uniforme discreta: a + ⌊U·(b − a + 1)⌋; Uniforme contínua: L·U; "
             "Bernoulli: 1 se U < p; tipo: menor k com F(k) > U (soma acumulada das probabilidades). "
             "Exponencial: F(x) = 1 − e^(−x/θ) ⇒ **F⁻¹(U) = −θ·ln(1 − U)**. Triangular(a; c; b), com Fc = (c − a)/(b − a): "
             "**F⁻¹(U) = a + √(U(b − a)(c − a))** se U < Fc e **b − √((1 − U)(b − a)(b − c))** caso contrário. "
             "Poisson e Normal usam as funções do numpy (inversão/PTRS e ziggurat, construídas sobre uniformes). "
             "As inversas foram implementadas pelo grupo (`src/inversa.py`) e comparadas com o numpy (n = 100.000, semente 202604):\n")
    s.append(tabela(V, "q01.q01b_inversa_vs_numpy", "caso",
                    ["Exponencial(θ=4)", "Exponencial(θ=12)", "Triangular(60;80;95)", "Triangular(5;7,5;10)"],
                    [("caso", "Caso", None), ("media_teorica", "Média teórica", "n3"), ("media_inversa", "Média (inversa)", "n3"),
                     ("media_numpy", "Média (numpy)", "n3"), ("q95_inversa", "P95 (inversa)", "n3"), ("q95_numpy", "P95 (numpy)", "n3"),
                     ("ks_D", "KS D", "n5"), ("ks_p_valor", "p-valor", "n3")]))
    s.append("Nenhum caso rejeita a igualdade a 5%: as inversas do grupo geram as mesmas distribuições que a biblioteca.\n")
    s.append("**(c) Escolha das distribuições (Seção 12.4).** Frequência de eventos → Poisson; eventos dicotômicos (SOC, fora do "
             "expediente, materialização) → Bernoulli; tipo → categórica; tempo até a detecção → Exponencial; grandezas com faixa "
             "plausível e moda de especialista (patch, CVSS) → Triangular; faixa sem moda (serviços, treino, dia) → Uniforme; erro em "
             "ln(perda) → Normal; severidade em R$ → **Lognormal** (positiva, assimétrica, cauda pesada). Usar a Normal na severidade "
             "seria erro grave: atribuiria probabilidade a perdas negativas e, com cauda leve, subestimaria os incidentes raros e caros "
             "que dominam o VaR e o CVaR.\n")
    s.append(leitura("q01", R, rastro))

    # ----------------------------------------------------------- Q2
    s.append("## Questão 2 — Verificação do gerador\n")
    s.append(f"**(a)** A correlação entre a média mensal observada e a média de λ nas 24 unidades é {V('q02.a.correlacao_obs_teorica', 'n3')}. "
             f"Com EP = √(média λ/36), {V('q02.a.n_unidades_abs_z_maior_1_96', 'int')} unidades (nº {V('q02.a.unidades_abs_z_maior_1_96', 'lista')}) "
             f"têm |z| > 1,96, contra {V('q02.a.esperado_sob_h0', 'n1')} esperadas ao acaso; o maior |z| é {V('q02.a.z_max_abs', 'n2')}.\n")
    s.append(figura("q02a_media_obs_vs_teorica", "Média mensal observada × teórica, com IC de 95%"))
    s.append(f"**(b)** Na unidade sem SOC de média mediana (nº {V('q02.b.unidade_sem_soc_escolhida')}), a variância mensal é "
             f"{V('q02.b.escolhida_var_obs_ddof1', 'n3')} para média {V('q02.b.escolhida_media_obs', 'n3')} (índice var/média "
             f"{V('q02.b.escolhida_indice_var_media', 'n3')}; média de (N − λ)²/λ = {V('q02.b.escolhida_media_desvio_quad_rel', 'n3')}): "
             f"compatível com Poisson. Juntando as {V('q02.b.agregado_n_unidades_mes', 'int')} unidades-mês, o índice var/média vai a "
             f"{V('q02.b.agregado_indice_var_media', 'n3')}, enquanto a dispersão em torno do próprio λ é {V('q02.b.agregado_media_desvio_quad_rel', 'n3')}. "
             f"A variância total ({V('q02.b.decomposicao_variancia.variancia_total_ddof0', 'n3')}) = média das variâncias "
             f"({V('q02.b.decomposicao_variancia.media_das_variancias_ddof0', 'n3')}) + variância das médias "
             f"({V('q02.b.decomposicao_variancia.variancia_das_medias_ddof0', 'n3')}): a superdispersão agregada é **heterogeneidade entre unidades**.\n")
    s.append(f"**(c)** Frequências relativas dos tipos × probabilidades programadas (`n = {V('q02.c.n_ataques', 'int')}`):\n")
    s.append(tabela(V, "q02.c.tabela_tipos", "tipo", TIPOS,
                    [("tipo", "Tipo", None), ("n_obs", "n obs.", "int"), ("freq_rel", "Freq. rel.", "pct2"),
                     ("p_programada", "p prog.", "pct2"), ("ep_sigma_raiz_n", "EP (σ/√n)", "pct2"), ("z", "z", "n2")]))
    s.append(f"O qui-quadrado de aderência dá {V('q02.c.qui_quadrado', 'n2')} ({V('q02.c.qui_quadrado_gl')} gl, "
             f"p = {V('q02.c.qui_quadrado_p_valor', 'n3')}), próximo da fronteira mas sem rejeitar a igualdade a 5%; "
             f"isoladamente, **{V('q02.c.tipo_max_abs_z')}** apresenta o maior desvio padronizado (|z| = {V('q02.c.tipos_max_abs_z', 'n2')}, "
             f"p bilateral = {V('q02.c.p_valor_max_abs_z', 'n4')}), flutuação amostral pontual entre seis categorias testadas. "
             f"Materialização: taxa observada {V('q02.c.taxa_materializacao_obs', 'pct2')} contra média dos p_i de "
             f"{V('q02.c.media_p_programado', 'pct2')}, EP = √Σp(1 − p)/n = {V('q02.c.ep_materializacao', 'pct2')}, "
             f"z = {V('q02.c.z_materializacao', 'n2')}, compatível com o erro de simulação σ/√n (Seção 12.3).\n")
    s.append(leitura("q02", R, rastro))

    # ----------------------------------------------------------- Q3
    s.append("## Questão 3 — Dos dados à decisão\n")
    s.append(f"**(a)** Classificação completa das {V('q03.a.n_colunas_classificadas', 'int')} variáveis observadas em "
             "`saidas/tabelas/q03a_classificacao.csv` (a 12ª coluna `p_programado` de `dados/ataques.csv` é um artefato "
             "auxiliar exclusivo da verificação da Parte A na Q2-c e, tratando as bases como dados reais, fica fora das "
             "Partes B e C). Qualitativas nominais: id_ataque, id_perda, "
             "unidade, tipo, fora_expediente, materializou; ordinais: ano, mes, trimestre; quantitativas contínuas: cvss, "
             "tempo_deteccao_h, perda_rs; data é a dimensão temporal. Estrutura: microdados por evento, empilhados em 36 meses "
             "e 24 unidades; o painel é balanceado e a série é mensal. "
             f"**População:** {V('q03.a.populacao')} **Amostra:** {V('q03.a.amostra')} "
             f"**Unidade de observação:** {V('q03.a.unidade_de_observacao')} **Parâmetro:** {V('q03.a.parametro')}\n")
    s.append("**(b)** Frequência dos tipos de ataque:\n")
    s.append(tabela(V, "q03.b.freq_tipo", "tipo", [r["tipo"] for r in R["q03"]["b"]["freq_tipo"]],
                    [("tipo", "Tipo", None), ("freq_abs", "Freq.", "int"), ("freq_rel", "Relativa", "pct1"),
                     ("freq_abs_acum", "Acumulada", "int"), ("freq_rel_acum", "Rel. acumulada", "pct1")]))
    s.append(f"Pela regra de Sturges, k = {V('q03.b.k_sturges', 'int')} classes de largura {V('q03.b.largura_classe', 'rs')} entre "
             f"{V('q03.b.perda_min', 'rs')} e {V('q03.b.perda_max', 'rs')}; a primeira classe concentra "
             f"{V('q03.b.fracao_na_primeira_classe', 'pct1')} das perdas (tabela `q03b_classes_perda.csv`).\n")
    s.append(figura("q03b_histograma_perda", "Histograma da perda por incidente, escalas linear e log10"))
    s.append("**(c)** Medidas de posição (moda = ponto médio da classe modal, Sturges dentro de cada tipo):\n")
    s.append(tabela(V, "q03.c.posicao", "tipo", TIPOS + ["Geral"],
                    [("tipo", "Tipo", None), ("n", "n", "int"), ("media", "Média", "rs"), ("mediana", "Mediana", "rs"),
                     ("moda_classe_modal", "Moda (classe)", "rs"), ("media_sobre_mediana", "Média/mediana", "n2")]))
    s.append("A **mediana** representa a perda típica: não é arrastada pela cauda. A **média** continua necessária para o "
             "orçamento, porque o custo anual esperado é frequência × perda média. A moda por classe é instável com "
             "assimetria tão forte.\n")
    s.append(leitura("q03", R, rastro))

    # ----------------------------------------------------------- Q4
    s.append("## Questão 4 — Dispersão, formato e associação\n")
    s.append("**(a)** Dispersão da perda por tipo:\n")
    s.append(tabela(V, "q04.a.tabela", "tipo", TIPOS + ["Geral"],
                    [("tipo", "Tipo", None), ("desvio_padrao", "DP", "rs"), ("cv", "CV", "n2"), ("aiq", "AIQ", "rs"),
                     ("n_outliers", "Outliers", "int"), ("fatia_perda_outliers", "Fatia da perda", "pct1")]))
    s.append(f"O tipo mais arriscado em termos relativos é **{V('q04.a.tipo_maior_cv')}** (CV = {V('q04.a.maior_cv', 'n2')}).\n")
    s.append(figura("q04b_boxplot_perda_tipo", "Box-plots da perda por tipo, escalas linear e log"))
    s.append(f"**(b)** Nos 6 box-plots por tipo (regra de 1,5·AIQ aplicada dentro de cada tipo), "
             f"**{V('q04.b.n_outliers_por_tipo', 'int')} perdas** ({V('q04.b.pct_outliers_por_tipo', 'pct1')}) "
             f"são outliers e somam **{V('q04.b.fatia_perda_outliers_por_tipo', 'pct1')}** da perda total da ANDI "
             f"(uma cerca única sobre o conjunto agregado, em {V('q04.b.lim_sup_geral', 'rs')}, marcaria "
             f"{V('q04.b.n_outliers_geral', 'int')} perdas, ou {V('q04.b.pct_outliers_geral', 'pct1')} e "
             f"{V('q04.b.fatia_perda_outliers_geral', 'pct1')} da perda total, por misturar severidades distintas — "
             f"p. ex., {V('q04.b.n_ransomware_acima_cerca_geral', 'int')} das {V('q03.c.posicao[tipo=Ransomware].n', 'int')} "
             f"perdas de Ransomware contra apenas {V('q04.a.tabela[tipo=Ransomware].n_outliers', 'int')} no próprio box-plot): "
             "**são a essência do risco**, não erros a remover.\n")
    s.append(f"**(c)** Assimetria e curtose (Pearson): perda {V('q04.c.forma[variavel=perda_rs].assimetria', 'n2')} e "
             f"{V('q04.c.forma[variavel=perda_rs].curtose_pearson', 'n2')}; ln(perda) {V('q04.c.forma[variavel=ln(perda_rs)].assimetria', 'n2')} e "
             f"{V('q04.c.forma[variavel=ln(perda_rs)].curtose_pearson', 'n2')}. O logaritmo torna a distribuição quase simétrica e "
             "com curtose de Normal, coerente com a Lognormal.\n")
    s.append(f"**(d)** No painel, n_ataques se correlaciona positivamente com servicos ({V('q04.d.correlacoes.n_ataques.servicos', 'n3')}) e com "
             f"perda_total ({V('q04.d.correlacoes.n_ataques.perda_total', 'n3')}); soc ({V('q04.d.correlacoes.soc.n_ataques', 'n3')} e "
             f"{V('q04.d.correlacoes.soc.perda_total', 'n3')}) e treino ({V('q04.d.correlacoes.treino.n_ataques', 'n3')} e "
             f"{V('q04.d.correlacoes.treino.perda_total', 'n3')}) correlacionam-se negativamente com ataques e perdas, embora treino também "
             f"tenha seu efeito bivariado atenuado pela correlação amostral com servicos ({V('q04.d.correlacoes.treino.servicos', 'n3')}). "
             f"**Efeito mascarado:** patch quase não se correlaciona com n_ataques ({V('q04.d.corr_patch_n_ataques_painel', 'n3')}) porque se "
             f"correlaciona positivamente com servicos ({V('q04.d.corr_patch_servicos_painel', 'n3')}): o efeito redutor de patch e treino só "
             "aparece líquido na regressão múltipla (Q11). Matriz de covariâncias amostrais no painel (288 obs.):\n")
    vars_p = ["n_ataques", "perda_total", "servicos", "patch", "treino", "soc"]
    cab_cov = "| Variável | " + " | ".join(vars_p) + " |\n|---|" + "---|" * len(vars_p) + "\n"
    for rv in vars_p:
        cab_cov += "| " + rv + " | " + " | ".join(
            V(f"q04.d.covariancias.{rv}.{cv}", "n0" if "perda_total" in (rv, cv) else "n2") for cv in vars_p
        ) + " |\n"
    s.append(cab_cov)
    s.append(figura("q04d_correlacoes_painel", "Matriz de correlações no painel trimestral"))
    s.append(f"**(e)** VaR histórico de 95% da perda mensal = **{V('q04.e.var95_mensal', 'mi')}**, na posição "
             f"{V('q04.e.posicao_quantil_base1', 'n2')} dos {V('q04.e.n_meses', 'int')} meses ordenados (entre "
             f"{V('q04.e.valor_ordenado_inferior', 'mi')} e {V('q04.e.valor_ordenado_superior', 'mi')}); só "
             f"{V('q04.e.meses_acima_do_var', 'int')} meses ficam acima. Retirando o maior mês ({V('q04.e.maior_mes')}), o VaR passa a "
             f"{V('q04.e.var95_sem_maior_mes', 'mi')} ({V('q04.e.variacao_pct_sem_maior_mes', 'pct1')}): com 36 observações, o quantil "
             "depende de dois ou três pontos da cauda.\n")
    s.append(leitura("q04", R, rastro))

    # ----------------------------------------------------------- Q5
    s.append("## Questão 5 — Probabilidade e Bayes\n")
    s.append("**(a)** Tabela de contingência `tipo × materializou` e probabilidades conjuntas e marginais:\n")
    s.append(tabela(V, "q05.a.contingencia", "tipo", TIPOS + ["Total"],
                    [("tipo", "Tipo", None), ("nao_materializou", "Não mat. (n)", "int"),
                     ("materializou", "Mat. (n)", "int"), ("total", "Total (n)", "int")]))
    s.append(tabela(V, "q05.a.probabilidades", "tipo", TIPOS + ["Total"],
                    [("tipo", "Tipo", None), ("nao_materializou", "P(tipo ∩ não mat.)", "n4"),
                     ("materializou", "P(tipo ∩ mat.)", "n4"), ("total", "P(tipo) marginal", "n4")]))
    s.append(f"P(materializou | ransomware) = {V('q05.a.n_ransomware_materializados', 'int')}/{V('q05.a.n_ransomware', 'int')} = "
             f"{V('q05.a.p_materializou_dado_ransomware', 'n3')}; P(ransomware | materializou) = "
             f"{V('q05.a.n_ransomware_materializados', 'int')}/{V('q05.a.n_materializados', 'int')} = {V('q05.a.p_ransomware_dado_materializou', 'n3')}. "
             "O numerador conjunto é o mesmo, mas o espaço condicionado muda (ransomwares raros × todas as perdas).\n")
    s.append(f"**(b)** P(SOC ∩ materializou) = {V('q05.b.p_soc_e_materializou', 'n4')} ≠ P(SOC)·P(materializou) = "
             f"{V('q05.b.p_soc_vezes_p_materializou', 'n4')}; χ² sem Yates = {V('q05.b.qui_quadrado', 'n2')} "
             f"(p = {V('q05.b.p_valor', 'pval')}): os eventos **não são independentes**. P(materializou | SOC) = "
             f"{V('q05.b.p_materializou_dado_soc', 'n3')} contra {V('q05.b.p_materializou_dado_sem_soc', 'n3')} sem SOC.\n")
    s.append(f"**(c)** Regra \"alarme se cvss ≥ 7\": sensibilidade {V('q05.c.sensibilidade', 'n3')}, especificidade "
             f"{V('q05.c.especificidade', 'n3')}, prevalência {V('q05.c.prevalencia', 'n3')}. Por Bayes, VPP = "
             f"{V('q05.c.vpp_bayes', 'n3')}, igual à contagem direta ({V('q05.c.vp', 'int')}/({V('q05.c.vp', 'int')} + {V('q05.c.fp', 'int')}) = "
             f"{V('q05.c.vpp_contagem_direta', 'n3')}); VPN = {V('q05.c.vpn_bayes', 'n3')}.\n")
    s.append(figura("q05d_arvores_triagem", "Árvores de triagem: prevalência observada e pela metade"))
    s.append(f"**(d)** Com a prevalência pela metade ({V('q05.c.prevalencia_metade', 'n3')}), o VPP cai para "
             f"{V('q05.c.vpp_prevalencia_metade', 'n3')} e o VPN sobe para {V('q05.c.vpn_prevalencia_metade', 'n3')}: a maioria dos "
             "alarmes passaria a ser falsa.\n")
    s.append(leitura("q05", R, rastro))

    # ----------------------------------------------------------- Q6
    s.append("## Questão 6 — Distribuições\n")
    s.append(f"**(a)** Unidade {V('q06.a.unidade')} (sem SOC, a mesma da Q2-b): λ̂ empírico = {V('q06.a.lambda_hat_empirico', 'n3')}; "
             f"P(N ≥ 6) pela Poisson = {V('q06.a.p_N_maior_igual_6_poisson', 'n3')} contra {V('q06.a.p_N_maior_igual_6_empirica', 'n3')} empírico "
             f"({V('q06.a.meses_com_N_maior_igual_6', 'int')} de {V('q06.a.n_meses', 'int')} meses).\n")
    s.append(figura("q06a_poisson_unidade", "Contagem mensal da unidade × Poisson com λ̂"))
    s.append(f"**(b)** SOC e expediente ({V('q06.b.n_ataques', 'int')} ataques): P(T > 8) com θ programado = 4 h é "
             f"{V('q06.b.p_T_maior_8_teorica_theta_programado', 'n3')}; com θ̂ = {V('q06.b.theta_hat_empirico', 'n3')} h, "
             f"{V('q06.b.p_T_maior_8_teorica_theta_hat', 'n3')}; observada {V('q06.b.p_T_maior_8_observada', 'n3')} "
             f"(z = {V('q06.b.z_obs_vs_programado', 'n2')} contra o programado).\n")
    s.append(f"**(c)** Ransomware (n = {V('q06.c.Ransomware.n', 'int')}): r do Q-Q = {V('q06.c.Ransomware.qq_r', 'n3')}, Shapiro "
             f"p = {V('q06.c.Ransomware.shapiro_p', 'n3')}; maior perda {V('q06.c.Ransomware.perda_maxima', 'rs')} com z = "
             f"{V('q06.c.Ransomware.z_max_escala_log', 'n2')} (log) e {V('q06.c.Ransomware.z_max_escala_original', 'n2')} (original). "
             f"Phishing (n = {V('q06.c.Phishing.n', 'int')}): r = {V('q06.c.Phishing.qq_r', 'n3')}, Shapiro p = {V('q06.c.Phishing.shapiro_p', 'n3')}; "
             f"maior perda {V('q06.c.Phishing.perda_maxima', 'rs')} com z = {V('q06.c.Phishing.z_max_escala_log', 'n2')} (log) e "
             f"{V('q06.c.Phishing.z_max_escala_original', 'n2')} (original). A Lognormal se sustenta; com n menor, o teste no "
             "ransomware tem menos poder.\n")
    s.append(figura("q06c_qq_lnperda", "Q-Q de ln(perda) contra a Normal"))
    s.append(leitura("q06", R, rastro))

    # ----------------------------------------------------------- Q7
    s.append("## Questão 7 — Amostragem e estimação\n")
    s.append("**(a)** IC t de 95% do tempo médio de detecção (h):\n")
    linhas_q7 = R["q07"]["a"]["tabela"]
    cab = "| Recorte | SOC | n | Média | IC 95% | θ programado | Média programada do recorte | Contém θ? |\n|---|---|---|---|---|---|---|---|\n"
    for i, _ in enumerate(linhas_q7):
        b = f"q07.a.tabela.{i}"
        cab += (f"| {V(b + '.recorte')} | {V(b + '.soc')} | {V(b + '.n', 'int')} | {V(b + '.media', 'n3')} | "
                f"[{V(b + '.ic_inf', 'n2')}; {V(b + '.ic_sup', 'n2')}] | {V(b + '.theta_programado', 'n1')} | "
                f"{V(b + '.media_programada_do_recorte', 'n2')} | {V(b + '.ic_contem_theta', 'simnao')} |\n")
    s.append(cab)
    s.append(f"Com todos os ataques, os ICs não contêm θ, mas contêm θ·{V('q07.a.fator_incondicional_programado', 'n3')}: "
             f"{V('q07.a.tabela[recorte=todos&soc=1].prop_fora_expediente', 'pct1')} (com SOC) e "
             f"{V('q07.a.tabela[recorte=todos&soc=0].prop_fora_expediente', 'pct1')} (sem SOC) dos ataques ocorrem fora do expediente, "
             "onde o tempo é multiplicado por 1,5. No expediente, os ICs contêm θ.\n")
    s.append(f"**(b)** p̂ = {V('q07.b.p_hat', 'n4')}, IC de 95% [{V('q07.b.ic_inf', 'n4')}; {V('q07.b.ic_sup', 'n4')}]. Para margem de "
             f"±2 p.p.: n = {V('q07.b.n_necessario_p_hat', 'int')} (com p̂) ou {V('q07.b.n_necessario_pior_caso', 'int')} (p = 0,5).\n")
    s.append("**(c)** TCL com 2.000 reamostragens (fluxo `default_rng([202604, 7])`):\n")
    s.append(tabela(V, "q07.c.tabela", "m", ["5", "30", "100"],
                    [("m", "m", "int"), ("dp_das_medias", "DP das médias", "rs"), ("sigma_raiz_m", "σ/√m", "rs"),
                     ("razao_dp_sobre_sigma_raiz_m", "Razão", "n3"), ("assimetria_das_medias", "Assimetria das médias", "n2")]))
    s.append(f"O desvio segue σ/√m, mas a forma converge devagar (assimetria da perda = {V('q07.c.assimetria_perda', 'n2')}): com m = 30, as "
             "médias ainda são assimétricas, e a regra \"n ≥ 30\" não basta para uma perda de cauda pesada.\n")
    s.append(figura("q07c_tcl", "Distribuição das médias amostrais e a Normal do TCL"))
    s.append(leitura("q07", R, rastro))

    # ----------------------------------------------------------- Q8
    s.append("## Questão 8 — Testes de hipóteses e backtesting\n")
    for chave, rot in [("q08.a.todos", "(a) SOC, todos os ataques"), ("q08.a.expediente", "(a) SOC, só expediente"),
                       ("q08.b", "(b) Meta de materialização")]:
        s.append(f"**{rot}.** " + " · ".join(V(f"{chave}.seis_passos.{p}") for p in
                 ["passo1_hipoteses", "passo2_estatistica", "passo3_alfa_e_tipo", "passo4_regra_decisao", "passo5_calculo",
                  "passo6_decisao_conclusao"]) + "\n")
    s.append(f"O resultado de (a) não surpreende: θ = 4 h vale no expediente; a média de todos os ataques é 4 × 1,175 = "
             f"{V('q08.a.media_programada_incondicional_soc', 'n2')} h.\n")
    s.append(f"**(c)** Erro Tipo I: {V('q08.c.erro_tipo_I')} Erro Tipo II: {V('q08.c.erro_tipo_II')} {V('q08.c.mais_caro')}\n")
    s.append(f"**(d) Backtesting.** {V('q08.d.escolha_do_grupo')} VaR = {V('q08.d.var95_unidade_mes', 'rs')}; taxa de exceções no próprio "
             f"treino = {V('q08.d.taxa_excecoes_treino', 'pct2')}. " +
             " · ".join(V(f"q08.d.kupiec.seis_passos.{p}") for p in
                        ["passo1_hipoteses", "passo2_estatistica", "passo3_alfa_e_tipo", "passo4_regra_decisao",
                         "passo5_calculo", "passo6_decisao_conclusao"]) +
             f" Abril/2025 teve {V('q08.d.excecoes_abril_2025', 'int')} exceções, e em 2025 as violações concentraram-se nas "
             f"unidades mais expostas ({V('q08.d.n_unidades_zero_excecoes_2025', 'int')} unidades tiveram zero exceções, enquanto "
             f"{V('q08.d.n_unidades_max_excecoes_2025', 'int')} tiveram {V('q08.d.max_excecoes_unidade_2025', 'int')} cada). "
             f"{V('q08.d.nota')} Causas: a **tendência** de alta "
             "eleva a frequência de 2025 acima do período de calibração e espalha o excesso pelo ano; a **campanha** de abril "
             "aumenta o número de ataques naquele mês, mas contribui pouco contra um VaR agrupado.\n")
    s.append(figura("q08d_excecoes_2025", "Exceções ao VaR por mês em 2025 (abril em destaque)"))
    s.append(leitura("q08", R, rastro))

    # ----------------------------------------------------------- Q9
    s.append("## Questão 9 — Correlação e regressão simples\n")
    s.append(f"**(a)** r(perda, tempo) = {V('q09.a.perda_x_tempo.r', 'n3')} (t = {V('q09.a.perda_x_tempo.t', 'n2')}, p = "
             f"{V('q09.a.perda_x_tempo.p_valor', 'pval')}); r(ln perda, tempo) = {V('q09.a.ln_perda_x_tempo.r', 'n3')} "
             f"(t = {V('q09.a.ln_perda_x_tempo.t', 'n2')}, p = {V('q09.a.ln_perda_x_tempo.p_valor', 'pval')}): ambos rejeitam ρ = 0.\n")
    s.append(figura("q09a_dispersao", "Dispersão de perda e ln(perda) contra o tempo de detecção"))
    s.append(f"**(b)** ln(perda) = {V('q09.b.beta0', 'n3')} + {V('q09.b.beta1', 'n5')}·tempo. Cada hora de atraso eleva a perda mediana "
             f"em {V('q09.b.variacao_pct_por_hora', 'n2')}% (programado: {V('q09.b.variacao_pct_por_hora_programada', 'n2')}%).\n")
    s.append(f"**(c)** R² = {V('q09.c.r2', 'n3')}, erro padrão = {V('q09.c.erro_padrao_regressao', 'n3')}. O R² baixo não invalida a "
             "conclusão: β₁ é preciso; o tempo explica pouco porque o **tipo de ataque**, omitido, domina a variação de ln(perda) "
             "(Q10-d).\n")
    s.append(f"**(d)** Durbin-Watson = {V('q09.d.durbin_watson', 'n3')} (sem autocorrelação); Breusch-Pagan p = "
             f"{V('q09.d.breusch_pagan_p', 'n3')} (homocedasticidade); Jarque-Bera p = {V('q09.d.jarque_bera_p', 'n4')} (rejeita normalidade, "
             f"mas com assimetria de só {V('q09.d.assimetria_residuos', 'n2')}). O pressuposto frágil é a exogeneidade. **Viés de seleção:**\n")
    s.append(tabela(V, "q09.d.selecao_tempo_por_tipo", "tipo", TIPOS,
                    [("tipo", "Tipo", None), ("tempo_medio_todos", "Tempo médio (todos)", "n2"),
                     ("tempo_medio_materializados", "Tempo médio (materializados)", "n2"), ("razao", "Razão", "n2")]))
    s.append("Os tipos baratos só viram perda quando a detecção demora; os graves viram perda mesmo com detecção rápida. "
             "Entre as perdas, tempos longos concentram-se nos tipos baratos, o que **atenua β₁**.\n")
    s.append(leitura("q09", R, rastro))

    # ----------------------------------------------------------- Q10
    s.append("## Questão 10 — Inferência na regressão\n")
    s.append("**(a)** Tabela ANOVA:\n\n| Fonte | SQ | gl | QM | F |\n|---|---|---|---|---|\n"
             f"| Regressão | {V('q10.a.SQReg', 'n2')} | {V('q10.a.gl_reg')} | {V('q10.a.QMReg', 'n2')} | {V('q10.a.F', 'n2')} |\n"
             f"| Resíduo | {V('q10.a.SQRes', 'n2')} | {V('q10.a.gl_res')} | {V('q10.a.QMRes', 'n4')} | |\n"
             f"| Total | {V('q10.a.SQT', 'n2')} | | | |\n\n"
             f"t(β₁)² = {V('q10.a.t_beta1', 'n3')}² = {V('q10.a.t_quadrado', 'n2')} = F.\n")
    s.append(f"**(b)** IC de 95% de β₁: [{V('q10.b.ic95_inf', 'n4')}; {V('q10.b.ic95_sup', 'n4')}]; contém 0,02? "
             f"**{V('q10.b.ic_contem_programado', 'simnao')}**.\n")
    s.append(f"**(c)** Em 24 h: ln previsto = {V('q10.c.ln_previsto', 'n3')}. exp(IC) é um **IC da mediana** em reais: "
             f"[{V('q10.c.ic_mediana_rs.0', 'rs')}; {V('q10.c.ic_mediana_rs.1', 'rs')}]. Média lognormal (fator e^(s²/2) = "
             f"{V('q10.c.fator_lognormal_e_s2_2', 'n3')}): {V('q10.c.media_lognormal_rs', 'rs')}. Intervalo de previsão de uma perda: "
             f"[{V('q10.c.ip_perda_individual_rs.0', 'rs')}; {V('q10.c.ip_perda_individual_rs.1', 'rs')}], "
             f"{V('q10.c.razao_larguras_ip_sobre_ic_ln', 'n1')} vezes mais largo em ln, porque soma a dispersão residual à incerteza da reta.\n")
    s.append(f"**(d)** Com dummies de tipo, o β₁ **controlado por tipo** é {V('q10.d.beta1_controlado_por_tipo', 'n5')} "
             f"(IC [{V('q10.d.ic95_beta1_controlado.0', 'n4')}; {V('q10.d.ic95_beta1_controlado.1', 'n4')}], mais estreito), contra o β₁ "
             f"**simples** {V('q10.d.beta1_simples', 'n5')}; R² vai de {V('q10.d.r2_simples', 'n3')} a {V('q10.d.r2_com_dummies', 'n3')}. "
             "Razões de medianas contra Phishing:\n")
    s.append(tabela(V, "q10.d.razoes_medianas", "tipo", TIPOS[1:],
                    [("tipo", "Tipo", None), ("razao_medianas_estimada", "Estimada", "n3"),
                     ("razao_medianas_programada", "Programada", "n3"), ("p_valor", "p-valor", "pval")]))
    s.append(leitura("q10", R, rastro))

    # ----------------------------------------------------------- Q11
    s.append("## Questão 11 — Regressão múltipla\n")
    s.append("**(a)** MQO no painel (288 obs.), formato da Seção 10.7. A resposta é uma contagem; o MQO segue o enunciado, "
             "com heterocedasticidade esperada (item e).\n")
    s.append(tabela(V, "q11.a.tabela", "variavel", ["Intercept", "servicos", "patch", "treino", "soc", "trimestre"],
                    [("variavel", "Variável", None), ("coeficiente", "Coef.", "n3"), ("erro_padrao", "EP", "n3"),
                     ("t", "t", "n2"), ("p_valor", "p", "pval"), ("ic95_inf", "IC inf.", "n3"), ("ic95_sup", "IC sup.", "n3")]))
    s.append(f"**(b)** F = {V('q11.b.F', 'n2')} (p = {V('q11.b.F_p_valor', 'pval')}), R² = {V('q11.b.r2', 'n3')}, R² ajustado = "
             f"{V('q11.b.r2_ajustado', 'n3')}; todos os t são significativos. Para a gestão: {V('q11.b.interpretacao.servicos')}; "
             f"{V('q11.b.interpretacao.patch')}; {V('q11.b.interpretacao.treino')}; {V('q11.b.interpretacao.soc')}; "
             f"{V('q11.b.interpretacao.trimestre')}.\n")
    s.append("**(c)** Estimado × verdadeiro:\n")
    s.append(tabela(V, "q11.c.comparacao", "variavel", ["servicos", "patch", "treino", "soc", "trimestre"],
                    [("variavel", "Variável", None), ("estimado", "Estimado", "n3"), ("verdadeiro", "Verdadeiro", "n2"),
                     ("z_contra_verdadeiro", "z", "n2"), ("ic_contem_verdadeiro", "IC contém?", "simnao")]))
    s.append(f"{V('q11.c.n_ic_contem_verdadeiro', 'int')} de {V('q11.c.de', 'int')} ICs contêm o verdadeiro. Se independentes, P(todos) = "
             f"0,95⁵ = {V('q11.c.p_todos_5_contem_se_independentes', 'n3')} e P(≤ 3) = {V('q11.c.p_3_ou_menos_de_5_binomial', 'n3')}. "
             "\"95% de confiança\" descreve o procedimento em amostras repetidas, não uma amostra; além de a tendência absorver a "
             "campanha e o treino ter só 24 valores distintos, a heterocedasticidade Poisson (item e) e a repetição das 24 unidades "
             f"nos 12 trimestres estreitam os erros-padrão MQO clássicos (com EP robusto HC3, o EP de trimestre sobe a "
             f"{V('q11.c.ep_hc3_trimestre', 'n3')} e cobre 0,15; com EP agrupado por unidade, o EP de treino sobe a "
             f"{V('q11.c.ep_cluster_unidade_treino', 'n3')} e cobre −0,20, elevando a cobertura para "
             f"{V('q11.c.n_ic_contem_cluster_unidade', 'int')}/{V('q11.c.de', 'int')}).\n")
    s.append(f"**(d)** Com Q2–Q4 e campanha (trimestre 10): R² ajustado {V('q11.d.r2_ajustado_base', 'n3')} → {V('q11.d.r2_ajustado', 'n3')}, "
             f"F parcial = {V('q11.d.F_parcial', 'n2')} (p = {V('q11.d.F_parcial_p', 'n4')}). Campanha = "
             f"{V('q11.d.dummies[termo=campanha].coeficiente', 'n2')} ataques por unidade (programado ≈ "
             f"{V('q11.d.extra_campanha_programado_por_unidade', 'n2')}); Q4 = {V('q11.d.dummies[termo=Q4].coeficiente', 'n2')} "
             f"(p = {V('q11.d.dummies[termo=Q4].p_valor', 'n3')}; implícito pelos S_m ≈ {V('q11.d.dummies[termo=Q4].efeito_implicito_programado_aprox', 'n2')}); "
             f"Q2 e Q3 não significativos. O coeficiente do trimestre cai para {V('q11.d.betas_modelo_sazonal.trimestre', 'n3')}.\n")
    s.append(f"**(e)** VIF máximo = {V('q11.e.vif_max', 'n2')}. Breusch-Pagan p = {V('q11.e.breusch_pagan_p', 'n3')}; a variância dos "
             f"resíduos vai de {V('q11.e.variancia_por_quartil[quartil_ajustado=Q1].variancia_residuos', 'n2')} (1º quartil de ajustado) a "
             f"{V('q11.e.variancia_por_quartil[quartil_ajustado=Q4].variancia_residuos', 'n2')} (4º): o **funil** é esperado, pois na Poisson a "
             f"variância é igual à média. {V('q11.e.fracao_residuos_dentro_envelope', 'pct1')} dos resíduos ficam dentro de ±2√ajustado.\n")
    s.append(figura("q11e_residuos", "Resíduos × ajustados (envelope ±2√ajustado) e Q-Q"))
    s.append("**(f)** Sobreajuste (`default_rng([202604, 11])`, treino nos trimestres 1–8, teste nos 9–12):\n")
    s.append(tabela(V, "q11.f.tabela", "modelo", ["sem ruído", "com 5 ruídos"],
                    [("modelo", "Modelo", None), ("r2_treino", "R² treino", "n3"), ("r2_ajustado_treino", "R² aj. treino", "n3"),
                     ("rmse_treino", "RMSE treino", "n3"), ("rmse_teste", "RMSE teste", "n3")]))
    s.append("O ruído sobe o R² de treino e piora a previsão de 2025.\n")
    s.append(leitura("q11", R, rastro))

    # ----------------------------------------------------------- Q12
    s.append("## Questão 12 — Séries temporais\n")
    s.append(f"**(a)** Totais anuais: {V('q12.a.total_por_ano.2023', 'int')}, {V('q12.a.total_por_ano.2024', 'int')} e "
             f"{V('q12.a.total_por_ano.2025', 'int')}; a MM de 12 meses vai de {V('q12.a.mm12_primeiro', 'n1')} a "
             f"{V('q12.a.mm12_ultimo', 'n1')} ataques/mês (tendência de alta). Suavização exponencial: α = {V('q12.a.alpha_ses', 'n3')}. "
             f"Pico em {V('q12.a.mes_maximo')}: {V('q12.a.abril_2025', 'int')} ataques, contra {V('q12.a.media_marco_maio_2025', 'n1')} "
             "na média de março e maio de 2025.\n")
    s.append(figura("q12a_serie_suavizacao", "Série mensal com médias móveis e suavização exponencial"))
    s.append("**(b)** Decomposição **multiplicativa** (o gerador multiplica λ por S_m). **Decisão do grupo:** índices também sem t = 28.\n")
    s.append(tabela(V, "q12.b.indices", "mes", ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"],
                    [("mes", "Mês", None), ("S_m_programado", "S_m", "n2"), ("indice_todos_meses", "Todos", "n3"),
                     ("indice_sem_t28", "Sem t = 28", "n3")]))
    s.append(f"Erro absoluto médio contra S_m: {V('q12.b.eam_todos', 'n3')} (todos) e {V('q12.b.eam_sem_t28', 'n3')} (sem t = 28); "
             f"a campanha leva o índice de abril a {V('q12.b.abril_todos', 'n3')}.\n")
    s.append(f"**(c)** Nenhuma defasagem de 1 a 12 sai da faixa ±{V('q12.c.faixa_95', 'n3')}: com 36 meses, a ACF não detecta a "
             "sazonalidade.\n")
    s.append(figura("q12bc_indices_acf", "Índices sazonais × S_m e ACF"))
    s.append(f"**(d)** Índices sem t = 28: abril/2025 a {V('q12.d.indices_sem_t28.z_t28_sigma_global', 'n2')}σ (σ global) e "
             f"**{V('q12.d.indices_sem_t28.z_t28_sigma_sem_o_mes', 'n2')}σ** (σ sem o mês); alarmes: "
             f"{V('q12.d.indices_sem_t28.alarmes_sigma_sem_o_mes', 'lista')}; falsos alarmes: "
             f"{V('q12.d.indices_sem_t28.falsos_alarmes_sigma_sem_o_mes', 'lista')}. Com índices de todos os meses e σ sem o mês, há "
             f"falso alarme em t = {V('q12.d.indices_todos.falsos_alarmes_sigma_sem_o_mes', 'lista')}. **Previsão de 2026** "
             f"(decisão do grupo: índices e σ sem abril/2025): **{V('q12.d.previsao_total_2026', 'int')} ataques**, banda aproximada "
             f"[{V('q12.d.banda_total_2026_aprox_independente.0', 'int')}; {V('q12.d.banda_total_2026_aprox_independente.1', 'int')}].\n")
    s.append("**Ressalvas (decisões do grupo R01 e R02, issue #13).** Abril/2025 (t = 28) foi retirado apenas da estimação dos "
             f"índices sazonais e do desvio residual da banda (σ = {V('q12.d.sigma_sem_abril', 'n2')}); a reta de tendência foi ajustada "
             f"com os 36 meses, incluindo t = 28 (inclinação de {V('q12.d.indices_sem_t28.b1_tendencia_por_mes', 'n3')} ataque/mês). "
             "Manter t = 28 na tendência é uma **hipótese sensível** a essa observação. A banda de 2026 é uma **aproximação** da "
             "decomposição em duas etapas: não inclui a incerteza de estimação da reta de tendência nem a covariância entre os "
             "12 meses previstos.\n")
    s.append(figura("q12d_previsao", "Modelo de tendência com sazonalidade e previsão de 2026"))
    s.append(leitura("q12", R, rastro))

    # ----------------------------------------------------------- Q13
    s.append("## Questão 13 — Classificação\n")
    s.append(f"**(a)** Logística no treino ({V('q13.a.n_treino', 'int')} ataques de 2023–2024):\n")
    s.append(tabela(V, "q13.a.tabela", "termo", ["Intercept", "cvss", "tempo_deteccao_h", "soc", "treino", "fora_expediente"],
                    [("termo", "Termo", None), ("coef", "Coef.", "n4"), ("ep", "EP", "n4"), ("razao_chances", "RC", "n3"),
                     ("programado", "Programado", "n2"), ("ic_contem_programado", "IC contém?", "simnao")]))
    s.append(f"**(b)** Dummies de tipo: LR = {V('q13.b.LR', 'n2')} ({V('q13.b.gl')} gl, p = {V('q13.b.p_valor', 'n3')}), não significativas, "
             "como esperado: no gerador, o tipo só age pelo CVSS. Sem o cvss, as dummies absorvem esse efeito (Ransomware "
             f"{V('q13.b.dummies[tipo=Ransomware].coef_sem_cvss', 'n3')}, p = {V('q13.b.dummies[tipo=Ransomware].p_valor_sem_cvss', 'pval')}).\n")
    s.append(f"**(c)** Árvore (profundidade 3, random_state = {V('q13.c.random_state')}): importâncias cvss "
             f"{V('q13.c.importancias[variavel=cvss].importancia', 'n3')} e tempo {V('q13.c.importancias[variavel=tempo_deteccao_h].importancia', 'n3')}. "
             "Regras \"se-então\" (`saidas/tabelas/q13c_regras_arvore.txt`; pesos = [não materializou, materializou] no treino):\n")
    s.append("```\n" + (util.TABELAS / "q13c_regras_arvore.txt").read_text(encoding="utf-8") + "```\n")
    s.append("**(d)** Teste (2025), limiar 0,5:\n")
    s.append(tabela(V, "q13.d.metricas", "modelo", ["logística", "árvore (prof. 3)"],
                    [("modelo", "Modelo", None), ("VP", "VP", "int"), ("FP", "FP", "int"), ("FN", "FN", "int"), ("VN", "VN", "int"),
                     ("acuracia", "Acurácia", "n3"), ("precisao", "Precisão", "n3"), ("recall", "Recall", "n3"),
                     ("f1", "F1", "n3"), ("auc", "AUC", "n3")]))
    s.append(figura("q13d_roc", "Curvas ROC no teste"))
    s.append(f"**(e)** FN = mediana da perda de 2023–2024 = {V('q13.e.custo_FN_mediana_treino', 'rs')}; FP = {V('q13.e.custo_FP', 'rs')}. "
             f"Limiar teórico = {V('q13.e.limiar_teorico', 'n3')}; limiar ótimo no treino = **{V('q13.e.limiar_otimo_treino', 'n2')}**. No teste, "
             f"o custo cai de {V('q13.e.teste_limiar_0_5.custo_total', 'mi')} (limiar 0,5) para {V('q13.e.teste_limiar_otimo.custo_total', 'mi')} "
             f"({V('q13.e.reducao_custo_teste_pct', 'pct1')}), com recall {V('q13.e.metricas_teste_limiar_otimo.recall', 'n3')}. Baixar o limiar "
             "troca erros Tipo II (β, perdas não tratadas) por erros Tipo I (α, alarmes falsos): com FN muito mais caro, vale aceitar α maior.\n")
    s.append(figura("q13e_custo_limiar", "Custo esperado por limiar"))
    s.append(leitura("q13", R, rastro))

    # ----------------------------------------------------------- Q14
    s.append("## Questão 14 — SMC de risco e decisão\n")
    s.append("**(a) Modelar.** Perda anual = Σ_k Σ_{i=1..N_k} X_{k,i}, com N_k ~ Poisson(Λ_k) e X ~ Lognormal(μ_k, σ_k). "
             "Λ_k = Σ_u λ_u·p_u·w_(u,k): λ_u pela Q11 (trimestres 13–16), p_u pela logística da Q13 e w_(u,k) pela soma de p "
             "por tipo. O **thinning** vale porque, se os ataques são Poisson e cada um vira perda do tipo k com probabilidade "
             "p·w, as perdas do tipo k também são Poisson; é uma **aproximação** por unidade e tipo. "
             f"Atual: {V('q14.a.ataques_ano_atual', 'int')} ataques e {V('q14.a.perdas_ano_atual', 'int')} perdas/ano; com controles: "
             f"{V('q14.a.ataques_ano_controles', 'int')} e {V('q14.a.perdas_ano_controles', 'int')}.\n")
    s.append(tabela(V, "q14.a.por_tipo", "tipo", TIPOS,
                    [("tipo", "Tipo", None), ("mu_k", "μ_k", "n3"), ("sigma_k", "σ_k", "n3"), ("Lambda_k_atual", "Λ_k atual", "n1"),
                     ("Lambda_k_controles", "Λ_k controles", "n1"), ("mu_k_controles", "μ_k controles", "n3")]))
    s.append(f"**(b)** {V('q14.b.n', 'int')} réplicas (`default_rng([202604, 14])`, números aleatórios comuns): média "
             f"**{V('q14.b.atual.media', 'mi')}**, mediana {V('q14.b.atual.mediana', 'mi')}, DP {V('q14.b.atual.desvio', 'mi')}, "
             f"VaR 95% **{V('q14.b.atual.var95', 'mi')}**, VaR 99% **{V('q14.b.atual.var99', 'mi')}**, CVaR 95% **{V('q14.b.atual.cvar95', 'mi')}**, "
             f"P(> R$ 30 mi) = {V('q14.b.atual.p_maior_30mi', 'pct1')}, EP da média {V('q14.b.atual.ep_media', 'rs')}.\n")
    s.append(figura("q14b_histograma_perda_anual", "Distribuição simulada da perda anual (estilo da Figura 12.6)"))
    s.append("**(c)** Convergência:\n")
    s.append(tabela(V, "q14.c.tabela", "n", ["1000", "4000", "16000", "64000", "100000"],
                    [("n", "n", "int"), ("media", "Média", "mi"), ("ep_media", "EP", "rs"), ("var95", "VaR 95%", "mi"),
                     ("razao_ep_anterior", "Razão EP", "n2"), ("razao_teorica_raiz_n", "√(n/n_ant.)", "n2")]))
    s.append("A razão entre EPs acompanha √(n/n_anterior): o erro cai como 1/√n.\n")
    s.append(figura("q14c_convergencia", "Convergência da perda média (± 1,96·EP) e do VaR 95% com n"))
    s.append("**(d)** Atual × com controles (formato da Seção 12.7.3):\n")
    s.append(tabela(V, "q14.d.tabela", "metrica", ["Perda média anual", "VaR 95%", "VaR 99%", "CVaR 95%"],
                    [("metrica", "Métrica", None), ("atual", "Atual", "mi"), ("com_controles", "Com controles", "mi"),
                     ("reducao", "Redução", "mi"), ("reducao_pct", "%", "pct1")]))
    s.append(f"P(> R$ 30 mi) cai de {V('q14.b.atual.p_maior_30mi', 'pct1')} para {V('q14.d.com_controles.p_maior_30mi', 'pct1')}. "
             f"O SOC entra na frequência (Q11) e na materialização (Q13); além disso, o tempo das unidades sem SOC é multiplicado por "
             f"θ̂_SOC/θ̂_semSOC = {V('q14.a.fator_tempo_soc', 'n3')}, o que reduz p e, via β_tempo = {V('q14.a.beta_tempo', 'n5')}, desloca μ_k "
             "para baixo (severidade menor).\n")
    s.append("**Ressalva (decisão do grupo R04, issue #13).** No cenário com controles, σ_k é mantido igual ao desvio histórico de "
             "ln(perda) estimado em `perdas.csv`, como **hipótese conservadora**: apenas μ_k é deslocado pela redução do tempo de "
             "detecção. A sensibilidade de ±20% em σ (item f) continua avaliando essa hipótese: o benefício líquido é de "
             f"{V('q14.f.tabela[variacao=σ × 0,8].beneficio_liquido', 'mi')} com σ × 0,8 e de "
             f"{V('q14.f.tabela[variacao=σ × 1,2].beneficio_liquido', 'mi')} com σ × 1,2.\n")
    s.append(figura("q14d_atual_vs_controles", "Distribuições atual e com controles"))
    s.append(f"**(e)** Redução média {V('q14.e.reducao_media', 'mi')}; custo {V('q14.e.custo_pacote', 'mi')}; **ROI = {V('q14.e.roi', 'pct0')}**; "
             f"P(controles + custo > atual) = {V('q14.e.p_controles_mais_custo_maior_que_atual', 'pct1')}; custo máximo que se paga "
             f"{V('q14.e.custo_maximo_que_se_paga', 'mi')}; benefício médio nos 5% piores anos {V('q14.e.beneficio_medio_5pct_piores_anos', 'mi')}.\n")
    s.append("**(f)** Sensibilidade (50.000 réplicas, `default_rng([202604, 141])`):\n")
    s.append(tabela(V, "q14.f.tabela", "variacao", ["base", "σ × 0,8", "σ × 1,2", "Λ × 0,9", "Λ × 1,1"],
                    [("variacao", "Cenário", None), ("reducao_media", "Redução média", "mi"),
                     ("beneficio_liquido", "Benefício líquido", "mi"), ("roi", "ROI", "pct0"), ("decisao_investir", "Investir?", "simnao")]))
    s.append(f"A decisão muda? **{V('q14.f.decisao_muda', 'simnao')}**.\n")
    s.append(figura("q14f_tornado", "Tornado do benefício líquido"))
    s.append(f"**(g) Erro de modelo** (gerador verdadeiro, {V('q14.g.n_anos', 'int')} anos, `default_rng([202604, 142])`):\n")
    cab_14g = "| Métrica | Verdadeiro | SMC estimada | Razão |\n|---|---|---|---|\n"
    for chave_m, rot_m, fmt_m in [("media", "Média", "mi"), ("mediana", "Mediana", "mi"),
                                  ("desvio", "Desvio-padrão", "mi"), ("var95", "VaR 95%", "mi"),
                                  ("var99", "VaR 99%", "mi"), ("cvar95", "CVaR 95%", "mi"),
                                  ("p_maior_30mi", "P(perda > R$ 30 mi)", "pct1")]:
        sel_m = f"q14.g.comparacao[metrica={chave_m}]"
        cab_14g += (f"| {rot_m} | {V(sel_m + '.verdadeiro_gerador', fmt_m)} | "
                    f"{V(sel_m + '.smc_estimada_100k', fmt_m)} | {V(sel_m + '.razao_verdadeiro_sobre_estimado', 'n3')} |\n")
    s.append(cab_14g)
    s.append(f"O desvio estimado fica {V('q14.g.desvio_estimado_abaixo_do_verdadeiro_frac', 'pct1')} abaixo do verdadeiro. Decomposição: "
             f"ataques/ano {V('q14.g.decomposicao.ataques_ano_verdadeiro', 'n1')} (verdadeiro) × {V('q14.g.decomposicao.ataques_ano_estimado', 'n1')} "
             f"(estimado); materialização {V('q14.g.decomposicao.p_materializacao_verdadeira', 'n3')} × {V('q14.g.decomposicao.p_materializacao_estimada', 'n3')}; "
             f"severidade média {V('q14.g.decomposicao.severidade_media_verdadeira', 'rs')} × {V('q14.g.decomposicao.severidade_media_estimada', 'rs')}. "
             "A frequência é superestimada (a tendência da Q11 carrega a campanha), o que desloca o centro-alto e explica P(> R$ 30 mi) "
             "maior na SMC estimada, compensando na média a subestimação de materialização e severidade. Já a **cauda extrema é subestimada** "
             "(VaR 99% e CVaR 95% menores que no gerador verdadeiro): a severidade verdadeira é uma mistura de Lognormais "
             "(mediana deslocada por e^(0,02·tempo), tempo Exponencial), mais pesada que uma Lognormal única por tipo; e a SMC "
             "ignora a incerteza dos parâmetros.\n")
    s.append(figura("q14g_erro_modelo", "Distribuição verdadeira × estimada"))
    s.append(leitura("q14", R, rastro))
    return "\n".join(s)


# ---------------------------------------------------------------- conversões
def _pandoc(md: Path, saida: Path, extra: list[str], entrada: str | None = None) -> None:
    cmd = (["pandoc", str(md), "-o", str(saida), "--resource-path", f"{md.parent}:{util.RAIZ}"]
           + (["-f", entrada] if entrada else []) + extra)
    subprocess.run(cmd, check=True, cwd=md.parent)


def _chromium_pdf(html: Path, pdf: Path, rodape: bool) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        try:
            nav = p.chromium.launch()
        except Exception:
            exe = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
            if not exe:
                raise
            nav = p.chromium.launch(executable_path=exe)
        pg = nav.new_page()
        pg.goto(html.resolve().as_uri(), wait_until="networkidle")
        opts = {"path": str(pdf), "format": "A4", "print_background": True, "prefer_css_page_size": True}
        if rodape:
            opts.update(display_header_footer=True, header_template="<span></span>",
                        footer_template="<div style='font-size:7pt;width:100%;text-align:center;color:#666'>"
                                        "Prova AEDI · Grupo 4 · <span class='pageNumber'></span>/<span class='totalPages'></span></div>")
        pg.pdf(**opts)
        nav.close()


def converter(md: Path, css: str, titulo: str, toc: bool, rodape: bool, entrada: str | None = None) -> None:
    css_arq = md.with_suffix(".css")
    css_arq.write_text(css, encoding="utf-8")
    _pandoc(md, md.with_suffix(".docx"), (["--toc", "--toc-depth=2"] if toc else []), entrada)
    html = md.with_suffix(".html")
    meta = [] if toc else ["--metadata", f"title={titulo}"]   # o relatório traz o título no YAML do .md
    _pandoc(md, html, ["--standalone", "--embed-resources", f"--css={css_arq.name}", "--metadata", "lang=pt-BR"]
            + meta + (["--toc", "--toc-depth=2"] if toc else []), entrada)
    _chromium_pdf(html, md.with_suffix(".pdf"), rodape)
    html.unlink()
    css_arq.unlink()


def executar(**_kw) -> dict:
    R = carregar_resultados()
    DIR.mkdir(parents=True, exist_ok=True)

    rastro_rel: list = []
    md_rel = DIR / "relatorio_tecnico.md"
    md_rel.write_text(montar_relatorio(R, rastro_rel), encoding="utf-8")

    rastro_par: list = []
    md_par = DIR / "parecer_executivo.md"
    md_par.write_text(renderizar(PARECER, R, rastro_par), encoding="utf-8")
    with open(DIR / "parecer_numeros.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["texto", "chave", "formato", "valor_bruto"])
        w.writeheader()
        for r in rastro_par:
            w.writerow({k: r[k] for k in ["texto", "chave", "formato", "valor_bruto"]})

    converter(md_rel, CSS_RELATORIO, "Relatório técnico — Prova AEDI, Grupo 4", toc=True, rodape=True)
    converter(md_par, CSS_PARECER, "Parecer executivo — Prova AEDI, Grupo 4", toc=False, rodape=False)
    print(f"   Relatório: {len(rastro_rel)} números via marcadores; parecer: {len(rastro_par)} números "
          "(origem em relatorio/parecer_numeros.csv)")
    return {"numeros_relatorio": len(rastro_rel), "numeros_parecer": len(rastro_par)}
