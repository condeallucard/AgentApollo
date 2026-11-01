"""Medidas do Designer (F2): o mundo vivo no ledger e a forma da página.

Rodar da raiz do projeto: python3 design/medir.py
klein lê do disco; dante (mesa do Grok, saiu em 2026-11-01) lê da tag de arquivo ou do branch.
Medidas grosseiras por desenho: servem para comparar antes e depois, não como nota.
"""
import collections
import glob
import json
import os
import re
import statistics
import subprocess

# o primeiro ref que existe: a tag que guarda o corpus da dante, ou o branch antigo
BRANCH = next((r for r in ("arquivo/mestre-grokbot", "origin/mestre-grokbot")
               if subprocess.run(["git", "rev-parse", "--verify", "-q", r], capture_output=True).returncode == 0),
              "origin/mestre-grokbot")
MESAS = {"klein": ("campaigns/klein_caelwyn/", None, "Apeiron"),
         "dante": ("campaigns/dante_silverhawk/", BRANCH, "Aden")}
TIQUES = {  # tiques de LLM vistos nas duas mesas (design/DIAGNOSTICO.md §3); contagem, não lista de proibição
    "sem saber por quê": r"sem saber por qu[eê]",
    "gesto congelado": r"\b(para|parou|pára) (a meio caminho|no meio do caminho|no copo|de mastigar)|colher[^.]{0,40}\bpar(a|ou)\b",
    "olhar a mais": r"um instante a mais|um pouco mais do que",
}


def leitor(base, branch):
    if branch is None:
        ls = lambda d: sorted(base + d + os.path.basename(p) for p in glob.glob(base + d + "*.json"))
        rd = lambda p: json.load(open(p, encoding="utf-8"))
    else:
        ls = lambda d: sorted(subprocess.run(["git", "ls-tree", "--name-only", branch, base + d],
                                             capture_output=True, text=True).stdout.split())
        rd = lambda p: json.loads(subprocess.run(["git", "show", f"{branch}:{p}"], capture_output=True).stdout.decode("utf-8"))
    return lambda d: [rd(p) for p in ls(d) if p.endswith(".json")]


def mundo(ler):
    ev = [e for f in ler("events/") for e in f.get("events", []) if e.get("type") != "retcon"]
    pc = {d["id"] for d in ler("entities/characters/") if d["id"].startswith("pc_")}
    sem_pc = [e for e in ev if not pc & set(e.get("actors", []))]
    npc_npc = [e for e in sem_pc if sum(a.startswith("npc_") for a in e.get("actors", [])) >= 2]
    locs = collections.Counter(e.get("location") for e in ev)
    dias = collections.Counter(e["day"] for e in ev if isinstance(e.get("day"), int))
    casa, n = locs.most_common(1)[0]
    return {"eventos": len(ev), "sem o PC": len(sem_pc), "NPC↔NPC sem o PC": len(npc_npc),
            "de facção": sum(e.get("type") == "faction" for e in ev), "lugares": len(locs),
            f"% no lugar mais usado ({casa})": round(100 * n / len(ev)), "dias com evento": len(dias)}


def pagina(ler, patrono, ultimos=20):
    ts = [t for t in ler("turns/") if (t.get("narrative") or "").strip()][-ultimos:]
    linhas = []
    for t in ts:
        corpo = t["narrative"].split("\n1. ")[0]
        paras = [p for p in corpo.split("\n") if p.strip()]
        palavras = len(corpo.split())
        fala = sum(len(p.split()) for p in paras if p.lstrip().startswith("—"))
        linhas.append({"palavras": palavras, "%fala": round(100 * fala / max(palavras, 1)),
                       "cortes": corpo.count("\n---"), "patrono": len(re.findall(patrono, corpo)),
                       "fecha no patrono": bool(paras) and patrono in paras[-1],
                       **{k: len(re.findall(v, corpo, re.I)) for k, v in TIQUES.items()}})
    soma = lambda k: sum(x[k] for x in linhas)
    return {"turnos": len(linhas), "palavras (mediana)": statistics.median(x["palavras"] for x in linhas),
            "%fala (mediana)": statistics.median(x["%fala"] for x in linhas),
            "turnos com corte ---": sum(x["cortes"] > 0 for x in linhas),
            "turnos que fecham no patrono": soma("fecha no patrono"), **{k: soma(k) for k in TIQUES}}


if __name__ == "__main__":
    for nome, (base, branch, patrono) in MESAS.items():
        ler = leitor(base, branch)
        print(f"== {nome}\n  mundo:  {mundo(ler)}\n  página: {pagina(ler, patrono)}")
