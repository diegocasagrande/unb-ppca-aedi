"""Auditoria final (issue #15): checklist do enunciado e consistência entre documentos.

Uso: python -m src.auditoria [--clone-limpo caminho/para/relatorio_do_clone.json]
Grava auditoria/checklist_entrega.md e auditoria/auditoria.json. Não altera nenhum outro arquivo.
O passo de reprodução em clone limpo é feito fora deste script; o resultado é anexado por --clone-limpo.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

from src import util
from src.marcadores import carregar_resultados, formatar, renderizar

REPO = "diegocasagrande/unb-ppca-aedi"
DIR = util.RAIZ / "auditoria"
REL_MD = util.RAIZ / "relatorio" / "relatorio_tecnico.md"
PAR_MD = util.RAIZ / "relatorio" / "parecer_executivo.md"
MEM_MD = util.RAIZ / "memorial_ia" / "memorial.md"
MEM_JSON = util.RAIZ / "memorial_ia" / "registro.json"

COLUNAS_MINIMAS = {  # enunciado, "Bases a entregar"
    "unidades": ["unidade", "servicos", "patch", "treino", "soc"],
    "ataques": ["id_ataque", "unidade", "data", "ano", "mes", "trimestre", "tipo", "fora_expediente", "cvss",
                "tempo_deteccao_h", "materializou"],
    "perdas": ["id_perda", "id_ataque", "unidade", "data", "tipo", "tempo_deteccao_h", "perda_rs"],
    "painel_trimestral": ["unidade", "trimestre", "n_ataques", "n_perdas", "perda_total", "servicos", "patch",
                          "treino", "soc"],
    "serie_mensal": ["mes_ref", "n_ataques", "n_perdas", "perda_total"],
}
CONTAGENS = {"unidades": 24, "painel_trimestral": 288, "serie_mensal": 36}
ITENS = {1: "abc", 2: "abc", 3: "abc", 4: "abcde", 5: "abcd", 6: "abc", 7: "abc", 8: "abcd", 9: "abcd", 10: "abcd",
         11: "abcdef", 12: "abcd", 13: "abcde", 14: "abcdefg"}
# Questões em que o enunciado pede comparação estimado × programado/verdadeiro, e o termo que a evidencia no relatório
COMPARACOES = {2: "média de λ", 6: "θ programado", 7: "θ programado", 8: "θ = 4 h", 10: "contém 0,02",
               11: "Verdadeiro", 12: "S_m", 13: "Programado", 14: "Verdadeiro"}


# Valores em R$ do memorial que não são valores de resultados.json, com a classificação conferida na auditoria
CLASSIFICACAO_RS = {
    "R$ 6.568.607,81": "arredondamento histórico (registro da interação 12; nota de correção: resultados.json = 6.568.607,805)",
    "R$ 4.674.150,02": "arredondamento histórico (registro da interação 12; nota de correção: resultados.json = 4.674.150,015)",
    "R$ 35 mi": "arredondamento histórico declarado (\"cerca de\", registro da interação 13; resultados.json = R$ 34,93 mi)",
    "R$ 87.423.560,45": "soma derivada (conferência das derivadas, registro da interação 05: soma do painel)",
    "R$ 87.423.560,55": "soma derivada (conferência das derivadas, registro da interação 05: soma da série)",
    "R$ 87.423.560,66": "soma derivada (conferência das derivadas, registro da interação 05: soma de perdas.csv)",
    "R$ 0,42 mi": "hipótese da triagem (R04, lista DECISÃO DO GRUPO da issue #13; cálculo fora do pipeline)",
    "R$ 8,91 mi": "hipótese da triagem (R04, lista DECISÃO DO GRUPO da issue #13; cálculo fora do pipeline)",
    "R$ 30 mi": "constante literal do enunciado (limiar de perda)",
    "R$ 8 mi": "constante literal do enunciado (custo do pacote)",
}


def _gh(caminho: str):
    return json.loads(subprocess.run(["gh", "api", caminho], capture_output=True, text=True, check=True).stdout)


def _secoes(md: str) -> dict[int, str]:
    partes = re.split(r"(?m)^## Questão (\d+) ", md)
    return {int(partes[i]): partes[i + 1] for i in range(1, len(partes), 2)}


def _paginas(pdf: Path) -> int:
    from pypdf import PdfReader
    return len(PdfReader(str(pdf)).pages)


def checklist() -> list[dict]:
    out = []

    def item(nome, ok, evid):
        out.append({"item": nome, "status": "OK" if ok else "FALHA", "evidencia": evid})

    # 1. Bases
    b = util.carregar()
    falt = {k: [c for c in cols if c not in b[k].columns] for k, cols in COLUNAS_MINIMAS.items()}
    cont = {k: len(b[k]) for k in CONTAGENS}
    item("5 bases com as colunas mínimas", not any(falt.values()),
         "colunas ausentes: " + ("nenhuma" if not any(falt.values()) else json.dumps(falt, ensure_ascii=False)) +
         f"; ataques.csv tem a coluna auxiliar extra p_programado (documentada)")
    item("Contagens 24 / 288 / 36", cont == CONTAGENS,
         f"unidades={cont['unidades']}, painel_trimestral={cont['painel_trimestral']}, serie_mensal={cont['serie_mensal']}; "
         f"ataques={len(b['ataques'])}, perdas={len(b['perdas'])}")

    # 2. Q1–Q14: itens e interpretação
    md = REL_MD.read_text(encoding="utf-8")
    sec = _secoes(md)
    faltam = {q: [l for l in letras if f"**({l})" not in sec.get(q, "") and f"**({l}) " not in sec.get(q, "")]
              for q, letras in ITENS.items()}
    faltam = {q: v for q, v in faltam.items() if v or q not in sec}
    sem_leitura = [q for q in ITENS if "**Leitura do grupo.**" not in sec.get(q, "")]
    item("Q1 a Q14 com todos os itens", not faltam,
         "itens ausentes: " + (json.dumps(faltam) if faltam else "nenhum") + f" ({sum(len(v) for v in ITENS.values())} itens verificados)")
    item("Interpretação no contexto da ANDI em cada questão", not sem_leitura,
         "seções sem \"Leitura do grupo\": " + (str(sem_leitura) if sem_leitura else "nenhuma") +
         "; cada item traz também a interpretação técnica")
    sem_comp = [q for q, termo in COMPARACOES.items() if termo not in sec.get(q, "")]
    item("Comparação estimado × verdadeiro onde é pedida", not sem_comp,
         f"questões verificadas {sorted(COMPARACOES)}; sem evidência: " + (str(sem_comp) if sem_comp else "nenhuma"))

    # 3. páginas e fórmulas
    p_rel, p_par = _paginas(REL_MD.with_suffix(".pdf")), _paginas(PAR_MD.with_suffix(".pdf"))
    item("Relatório com até 30 páginas", p_rel <= 30, f"relatorio_tecnico.pdf: {p_rel} páginas")
    txt_par = subprocess.run(["pdftotext", str(PAR_MD.with_suffix(".pdf")), "-"], capture_output=True, text=True).stdout
    formulas = re.findall(r"[=√∑∫^]|\bln\(|\be\^|[λμσΛθβ]", txt_par)
    item("Parecer com 1 página e sem fórmulas", p_par == 1 and not formulas,
         f"parecer_executivo.pdf: {p_par} página(s); símbolos de fórmula encontrados: {formulas or 'nenhum'}")

    # 4. memorial
    mem = json.loads(MEM_JSON.read_text(encoding="utf-8"))
    campos_ok = all(set(mem["campos"]) <= set(e["campos"]) and all(e["campos"][k].strip() for k in mem["campos"])
                    for e in mem["interacoes"])
    item("Memorial com os 9 campos por interação", campos_ok and len(mem["campos"]) == 9,
         f"{len(mem['interacoes'])} interações × {len(mem['campos'])} campos, todos não vazios")
    anexos = sorted(p.name for p in (util.RAIZ / "memorial_ia" / "anexos").glob("interacao-*"))
    com_commit = [e["interacao"] for e in mem["interacoes"] if e["commits"]]
    sem_anexo = [i for i in com_commit if not any(a.startswith(f"interacao-{i:02d}_") for a in anexos)]
    item("Memorial com anexos identificados", not sem_anexo and (util.RAIZ / "memorial_ia/anexos/LEIA-ME.md").exists(),
         f"{len(anexos)} anexos + LEIA-ME.md; interações com commits sem anexo: {sem_anexo or 'nenhuma'}")
    refl = mem.get("reflexao", "")
    item("Memorial com reflexão final do grupo", bool(refl.strip()) and "[A ESCREVER" not in refl,
         f"reflexão em registro.json: {refl[:80]!r}")
    for f in ["memorial.md", "memorial.docx", "memorial.pdf", "registro.xlsx"]:
        if not (util.RAIZ / "memorial_ia" / f).exists():
            item(f"Memorial: {f}", False, "arquivo ausente")

    # 5. planilha e comando único
    import openpyxl
    wb = openpyxl.load_workbook(util.SAIDAS / "resultados.xlsx", read_only=True)
    item("Planilha Excel", all(k in wb.sheetnames for k in util.BASES),
         f"saidas/resultados.xlsx: {len(wb.sheetnames)} abas, inclui as 5 bases")
    item("Comando único", "def main" in (util.RAIZ / "main.py").read_text(encoding="utf-8"),
         "`python main.py --grupo 4` gera bases, análises, relatório, parecer e planilha (ver reprodução em clone limpo)")
    return out


def consistencia() -> list[dict]:
    out = []

    def item(nome, ok, evid):
        out.append({"item": nome, "status": "OK" if ok else "FALHA", "evidencia": evid})

    R = carregar_resultados()
    # parecer e leituras: re-renderizar a partir de resultados.json e comparar com os .md versionados
    from src.relatorio import montar_relatorio
    from src.textos_grupo import PARECER
    par_ok = renderizar(PARECER, R) == PAR_MD.read_text(encoding="utf-8")
    rel_ok = montar_relatorio(R, []) == REL_MD.read_text(encoding="utf-8")
    from src import checar_textos as ct
    erros_ct = ct.verificar_chaves(R) + ct.verificar_algarismos()
    item("Números do parecer conferem com resultados.json", par_ok and not erros_ct,
         f"parecer_executivo.md idêntico ao re-renderizado a partir de resultados.json: {par_ok}; "
         f"marcadores inválidos ou números digitados: {erros_ct or 'nenhum'}")
    item("Números das leituras (e do relatório) conferem com resultados.json", rel_ok,
         f"relatorio_tecnico.md idêntico ao re-renderizado: {rel_ok}")

    # memorial: valores monetários e percentuais citados × valores existentes em resultados.json
    def folhas(o):
        if isinstance(o, dict):
            for v in o.values():
                yield from folhas(v)
        elif isinstance(o, list):
            for v in o:
                yield from folhas(v)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            yield float(o)
    vals = list(folhas(R))
    form = set()
    for v in vals:
        for f in ("mi", "rs", "rs2", "pct0", "pct1", "pct2"):
            try:
                form.add(formatar(v, f))
            except Exception:
                pass
    mem_txt = MEM_MD.read_text(encoding="utf-8")
    citados = sorted(set(re.findall(r"R\$ \d{1,3}(?:\.\d{3})*(?:,\d{2})? mi|R\$ \d{1,3}(?:\.\d{3})*(?:,\d{2})?", mem_txt)))
    sem_par = [c for c in citados if c not in form and c.replace(",00", "") not in form]
    classif = {c: CLASSIFICACAO_RS[c] for c in sem_par if c in CLASSIFICACAO_RS}
    nao_doc = [c for c in sem_par if c not in CLASSIFICACAO_RS]
    item("Valores em R$ do memorial conferidos e classificados", not nao_doc,
         f"{len(citados)} valores distintos em R$; {len(citados) - len(sem_par)} conferem com resultados.json; "
         + ("; ".join(f"{c}: {v}" for c, v in classif.items()) or "nenhum fora")
         + f". Não documentados: {nao_doc or 'nenhum'}")

    # datas
    docs = {"relatório": REL_MD, "parecer": PAR_MD, "memorial": MEM_MD, "README": util.RAIZ / "README.md"}
    datas = {k: sorted(set(re.findall(r"\b\d{2}/\d{2}/20\d{2}\b", p.read_text(encoding="utf-8")))) for k, p in docs.items()}
    entrega_ok = all("09/12/2026" in datas[k] for k in ("relatório", "parecer"))
    todas = sorted(set(sum(datas.values(), [])))
    item("Datas consistentes entre documentos", entrega_ok and set(todas) <= {"09/12/2026", "30/11/2026", "02/12/2026"},
         f"datas encontradas: {json.dumps(datas, ensure_ascii=False)}")

    # páginas e figuras citadas
    n_fig = len(re.findall(r"!\[", REL_MD.read_text(encoding="utf-8")))
    n_fig_arq = len(list(util.FIGURAS.glob("*.png")))
    citacoes = {k: re.findall(r"(\d+) (páginas?|figuras?)", p.read_text(encoding="utf-8")) for k, p in docs.items()}
    item("Páginas e figuras citadas", n_fig == n_fig_arq,
         f"figuras no relatório: {n_fig} (arquivos em saidas/figuras: {n_fig_arq}); relatório {_paginas(REL_MD.with_suffix('.pdf'))} "
         f"páginas, parecer {_paginas(PAR_MD.with_suffix('.pdf'))}, memorial {_paginas(MEM_MD.with_suffix('.pdf'))}; "
         f"citações nos textos: {json.dumps({k: v for k, v in citacoes.items() if v}, ensure_ascii=False)}")

    # marcas: histórico literal × pendência atual
    mem = json.loads(MEM_JSON.read_text(encoding="utf-8"))
    literais = [e["campos"][k] for e in mem["interacoes"] for k in e["campos"]
                if "campo ausente no registro" not in e["campos"][k]]
    alvos = [REL_MD, PAR_MD, MEM_MD, util.RAIZ / "src" / "textos_grupo.py", util.RAIZ / "README.md"]
    hist, atual, listadas = {"PENDENTE": 0, "[RASCUNHO": 0, "[A ESCREVER": 0}, [], 0
    incompletos = [q for q in mem["pendencias"] if "incompleto" in q]
    for p in alvos:
        for n, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for m in ("[RASCUNHO", "PENDENTE", "[A ESCREVER"):
                if m in ln:
                    if p == MEM_MD and any(ln.strip() and ln.strip() in t for t in literais):
                        hist[m] += 1   # inclui "[A ESCREVER" citado em prompt/registro publicado
                    elif p == MEM_MD and "campo ausente no registro da issue" in ln and incompletos:
                        listadas += 1  # campo faltante de registro incompleto, já na lista de pendências
                    elif p == MEM_MD and ln.startswith("- ") and ln[2:] in mem["pendencias"]:
                        pass   # é a própria lista de pendências atuais (avaliada no item seguinte)
                    else:
                        atual.append(f"{p.relative_to(util.RAIZ)}:{n}: {m}: {ln.strip()[:90]}")
    item("Marcas PENDENTE/[RASCUNHO]: só histórico literal fora da lista de pendências", not atual,
         f"histórico literal (citação de registros publicados): PENDENTE em {hist['PENDENTE']} linhas, [RASCUNHO em "
         f"{hist['[RASCUNHO']} linhas, [A ESCREVER em {hist['[A ESCREVER']} linhas; campos ausentes de registro incompleto "
         f"(listados como pendência): {listadas}; marcas atuais fora da lista de pendências: {atual[:8] or 'nenhuma'}")
    marcas_literais = []
    for p in alvos:
        for n, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for marca in ("[RASCUNHO", "PENDENTE"):
                if marca in ln:
                    marcas_literais.append(f"{p.relative_to(util.RAIZ)}:{n} [{marca}]")
    item("Nenhuma marca literal [RASCUNHO/PENDENTE nos documentos", not marcas_literais,
         f"{len(marcas_literais)} ocorrências: " + ("; ".join(marcas_literais) if marcas_literais else "nenhuma"))

    item("Sem pendências atuais no memorial", not mem["pendencias"],
         f"{len(mem['pendencias'])} pendências em registro.json: " + " | ".join(mem["pendencias"]))

    # revisão externa
    iss = _gh(f"repos/{REPO}/issues?state=all&labels=revisao-externa&per_page=100")
    abertas = [i["number"] for i in iss if i["state"] != "closed"]
    item("Issues revisao-externa fechadas", not abertas,
         f"{len(iss)} issues ({sorted(i['number'] for i in iss)}); abertas: {abertas or 'nenhuma'}")

    tri = (util.RAIZ / "revisao_externa" / "triagem.md").read_text(encoding="utf-8")
    linhas = re.findall(r"(?m)^\| (R\d\d) \| ([^|]+) \| ([^|]*) \| ([^|]*) \|", tri)
    com13 = _gh(f"repos/{REPO}/issues/13/comments?per_page=100")
    lista = next(c for c in com13 if "Itens `DECISÃO DO GRUPO`" in c["body"])
    respostas = [c for c in com13 if c["created_at"] > lista["created_at"]]
    fechadas = {i["number"] for i in iss if i["state"] == "closed"}
    desfechos, sem = [], []
    for rid, cls, evid, acao in linhas:
        cls = cls.strip()
        if cls == "CONFIRMADO":
            m = re.search(r"#(\d+)", acao) or re.search(r"#(\d+)", tri[tri.find(f"`{rid}` → "):][:20])
            ok = bool(m) and int(m.group(1)) in fechadas
            desfechos.append(f"{rid}: corrigido (issue #{m.group(1) if m else '?'} {'fechada' if ok else 'NÃO fechada'})")
        elif cls == "REFUTADO":
            ok = len(evid.strip()) > 50
            desfechos.append(f"{rid}: refutado com evidência ({len(evid.strip())} caracteres)")
        elif cls == "DECISÃO DO GRUPO":
            ok = any(rid in c["body"] for c in respostas)
            desfechos.append(f"{rid}: decisão do grupo {'registrada' if ok else 'NÃO registrada'}")
        else:
            ok = False
            desfechos.append(f"{rid}: {cls}")
        if not ok:
            sem.append(rid)
    item("Cada apontamento da triagem tem desfecho", not sem and len(linhas) == 13,
         f"{len(linhas)} apontamentos; " + "; ".join(desfechos) +
         (f". Sem desfecho: {sem} (nenhum comentário na issue #13 responde à lista de {lista['created_at']})" if sem else ""))
    return out


def entrega() -> list[dict]:
    """Checagens acrescentadas na reexecução de 02/12/2026 (decisões do grupo, integridade do memorial, resíduos)."""
    out = []

    def item(nome, ok, evid):
        out.append({"item": nome, "status": "OK" if ok else "FALHA", "evidencia": evid})

    sec = _secoes(REL_MD.read_text(encoding="utf-8"))
    exig = {  # decisão do grupo na issue #13 → o que o relatório deve registrar (termos que evidenciam)
        "R01": (12, ["sensível"], "Q12: abril/2025 retirado só da sazonalidade e da banda; manter t = 28 na tendência é hipótese sensível"),
        "R02": (12, ["aproximação", r"incerteza (de estimação )?da reta", "covariância"], "Q12: banda é aproximação da decomposição em duas etapas, sem a incerteza da reta e a covariância anual"),
        "R04": (14, ["conservador"], "Q14: σ_k histórico mantido como aproximação conservadora"),
    }
    falta = [f"{r} ({desc})" for r, (q, termos, desc) in exig.items()
             if not all(re.search(t, sec.get(q, "")) for t in termos)]
    item("Decisões do grupo (issue #13) refletidas no relatório", not falta,
         "R13: manter o parecer — nada a mudar. Sem registro no relatório: " + ("; ".join(falta) if falta else "nenhuma"))

    cod = (util.RAIZ / "src" / "memorial.py").read_text(encoding="utf-8")
    subs = re.findall(r'texto\.replace\("([^"]+)", "([^"]+)"\)', cod)
    item("Memorial é cópia literal dos registros", not subs,
         "src/memorial.py reescreve o texto coletado depois da coleta: " + (", ".join(f"'{a}' → '{b}'" for a, b in subs) if subs else "nenhuma substituição") +
         ("; os comentários de origem (issues #10 e #12) continuam com o texto original, então registro.json diverge da fonte" if subs else ""))

    vers = subprocess.run(["git", "ls-files", "relatorio/*.html", "relatorio/*.css"], cwd=util.RAIZ, capture_output=True, text=True).stdout.split()
    item("Sem arquivos temporários versionados", not vers,
         f"arquivos intermediários da conversão versionados: {vers or 'nenhum'} (o converter os apaga ao terminar)")

    from src.memorial import INTERACOES
    mapeados = {cid for _, _, _, cid, _, _ in INTERACOES}
    soltos = []
    for n in range(1, 15):   # a auditoria (issue #15) entra no memorial quando for concluída
        for c in _gh(f"repos/{REPO}/issues/{n}/comments?per_page=100"):
            if c["body"].lstrip().startswith("### Registro da interação") and c["id"] not in mapeados:
                campos = re.findall(r"(?m)^- (Ferramenta|Data e responsável|Questão atendida|Exigência feita à IA|Prompt|"
                                    r"Resposta obtida|Erros da IA|Verificação do grupo|Decisão do grupo):(.*)$", c["body"])
                vazios = [k for k, v in campos if not v.strip() and k != "Prompt"]
                soltos.append(f"issue #{n}, {c['html_url']} — \"{c['body'].splitlines()[0][4:80]}\": "
                              f"{len(campos)} de 9 campos" + (", Prompt vazio" if re.search(r"(?m)^- Prompt:\s*$", c["body"]) and c["body"].rstrip().endswith("Prompt:") else ""))
    item("Todos os registros de interação estão no memorial e completos", not soltos,
         "registros fora do memorial: " + ("; ".join(soltos) if soltos else "nenhum") +
         " (a auditoria, issue #15, entra no memorial quando for concluída)")

    mem = json.loads(MEM_JSON.read_text(encoding="utf-8"))
    refl = mem.get("reflexao", "")
    ferr = " ".join(e["campos"]["Ferramenta"] for e in mem["interacoes"])
    reg15 = [c for c in _gh(f"repos/{REPO}/issues/15/comments?per_page=100") if c["body"].lstrip().startswith("### Registro da interação")]
    f15 = " ".join(re.findall(r"(?m)^- Ferramenta:(.*)$", reg15[0]["body"])) if reg15 else ""
    probs = []
    if "Claude Code" in refl and "Claude Code" not in ferr:
        probs.append("cita \"Claude Code\", mas os registros informam \"Claude (claude-opus-5-5) no app Claude (claude.ai)\"")
    if re.search(r"Copilot[^.]*auditoria", refl) and "Copilot" not in f15:
        probs.append(f"atribui a auditoria ao GitHub Copilot, mas o registro da auditoria (issue #15) informa: {f15.strip()}")
    if "resultados mudaram" in refl:
        probs.append("diz que \"os resultados mudaram\", mas o registro 14C informa que nenhum valor numérico pré-existente mudou")
    item("Reflexão coerente com os registros (texto do grupo; a IA não altera)", not probs,
         "; ".join(probs) if probs else "sem conflito detectado")
    return out


def gravar(chk, cons, clone: dict | None, extra: list[dict] | None = None) -> bool:
    DIR.mkdir(parents=True, exist_ok=True)
    extra = extra or []
    tudo_ok = all(i["status"] == "OK" for i in chk + cons + extra) and (clone is None or clone.get("status") == "OK")
    s = ["# Auditoria final e entrega — Prova AEDI, Grupo 4", "",
         f"Resultado geral: **{'OK — pronto para a entrega' if tudo_ok else 'FALHA — há pendências; a entrega não foi fechada'}**", ""]
    if clone:
        s += ["## 1. Reprodução em clone limpo", "", f"Status: **{clone['status']}**", ""] + [f"- {l}" for l in clone["linhas"]] + [""]
    for titulo, lst in [("## 2. Checklist do enunciado", chk), ("## 3. Consistência", cons),
                        ("## 4. Entrega: decisões, integridade e resíduos", extra)]:
        s += [titulo, "", "| Item | Status | Evidência |", "|---|---|---|"]
        s += [f"| {i['item']} | {i['status']} | {i['evidencia'].replace('|', '/')} |" for i in lst]
        s += [""]
    (DIR / "checklist_entrega.md").write_text("\n".join(s), encoding="utf-8")
    (DIR / "auditoria.json").write_text(json.dumps({"tudo_ok": tudo_ok, "clone_limpo": clone, "checklist": chk,
                                                    "consistencia": cons, "entrega": extra}, ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")
    return tudo_ok


if __name__ == "__main__":
    clone = None
    if "--clone-limpo" in sys.argv:
        clone = json.loads(Path(sys.argv[sys.argv.index("--clone-limpo") + 1]).read_text(encoding="utf-8"))
    chk, cons, extra = checklist(), consistencia(), entrega()
    ok = gravar(chk, cons, clone, extra)
    for i in chk + cons + extra:
        print(f"[{i['status']}] {i['item']}: {i['evidencia'][:260]}")
    print("RESULTADO:", "OK" if ok else "FALHA")
