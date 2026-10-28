"""Que regra o GM foi buscar: arquivo e chave, por turno jogado (play.json do transcripts.py)."""
import json, re, sys, collections
from pathlib import Path

play = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
F = re.compile(r"((?:universes/[\w_]+/(?:rules|policies|canon|adaptation)/[\w_./*-]+)|(?:gm/[\w_]+\.md)|(?:agents/[\w_.]+)|(?:\.agents/skills/[\w-]+/SKILL\.md)|(?:\.claude/skills/[\w-]+/SKILL\.md)|AGENTS\.md|(?:docs/[\w_./-]+)|(?:engine/[\w_]+\.py))")
files = collections.Counter()
keys = collections.Counter()
pyjson = 0
grep_pat = collections.Counter()
game = [t for t in play if t["applied"]]
hops = []
for t in game:
    n = 0
    for c in t["calls"]:
        if "regra_leitura" in c["kind"] or "regra_busca" in c["kind"] or c["kind"] == "Read":
            w = c["what"].replace("\\", "/")
            fs = set(F.findall(w))
            for f in fs:
                files[f] += 1
            if "regra" in c["kind"]:
                n += 1
            if "json.load" in w:
                pyjson += 1
                for k in re.findall(r"\[['\"]([\w_]+)['\"]\]", w):
                    keys[k] += 1
            for g in re.findall(r"grep [^|;&]*?(?:-\w+ )*[\"']([^\"']+)[\"']", w):
                grep_pat[g[:50]] += 1
    hops.append((n, t["file"], t["ts"], t["msg"][:90]))
print("arquivos de regra/protocolo tocados (lidos ou buscados), turnos jogados:", len(game))
for f, n in files.most_common(50):
    print(f"  {n:4d} {f}")
print("\nleituras por python -c json.load:", pyjson)
print("chaves mais puxadas:", keys.most_common(40))
print("\npadrões de grep (top 50):")
for g, n in grep_pat.most_common(50):
    print(f"  {n:3d} {g}")
hops.sort(reverse=True)
print("\nturnos com mais leitura/busca de regra:")
for h in hops[:25]:
    print("  ", h)
dist = collections.Counter(min(h[0], 6) for h in hops)
print("\ndistribuição (6 = 6+):", sorted(dist.items()))
