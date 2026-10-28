"""Depois de um código ❌/⚠️ do engine, o GM foi ler o código-fonte ou buscar a regra? (play.json do transcripts.py)"""
import json, re, sys, collections
from pathlib import Path

play = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
CODE = re.compile(r"(?:❌|⚠️|⚠)\s*\[([A-Z][A-Z0-9_]+)\]")
SRC = re.compile(r"engine/[\w_]+\.py|docs/state_format\.md")
RULEF = re.compile(r"universes/[\w_]+/(?:rules|policies)/[\w_.]+|gm/[\w_]+\.md|agents/[\w_.]+|\.agents/skills/[\w-]+")
game = [t for t in play if t["applied"]]
code_then_src = collections.Counter()
code_then_rule = collections.Counter()
examples = collections.defaultdict(list)
src_reads_total = 0
src_after_code = 0
rule_json = collections.Counter()
by_period = collections.defaultdict(lambda: collections.Counter())
for t in game:
    period = "até 17/10" if t["ts"] < "2026-10-18" else "18/10+"
    by_period[period]["turnos"] += 1
    last_codes = []
    for c in t["calls"]:
        w = c["what"].replace("\\", "/")
        kinds = c["kind"]
        is_src = ("regra_leitura" in kinds or "regra_busca" in kinds or kinds == "Read") and SRC.search(w) and "-m engine" not in w.split("&&")[-1][:30]
        if is_src:
            src_reads_total += 1
            by_period[period]["leitura_de_codigo_ou_formato"] += 1
            if last_codes:
                src_after_code += 1
                for cd in last_codes:
                    code_then_src[cd] += 1
                    if len(examples[cd]) < 2:
                        examples[cd].append((t["file"], t["ts"][:10], w[-160:]))
        if ("regra_leitura" in kinds or "regra_busca" in kinds) and RULEF.search(w):
            by_period[period]["leitura_de_regra"] += 1
            if last_codes:
                for cd in last_codes:
                    code_then_rule[cd] += 1
        if "json.load" in w:
            for f in re.findall(r"rules/([\w_]+)\.json", w):
                chain = re.findall(r"\[['\"]([\w_]+)['\"]\]", w)
                rule_json[f + "#" + ".".join(chain[:2])] += 1
                by_period[period]["python_json_load_regra"] += 1
        if "help" in kinds:
            by_period[period]["help"] += 1
        out = c.get("out", "")
        found = CODE.findall(out)
        if found:
            last_codes = found
    by_period[period]["apply_recusado"] += len(t["refused"])
print("leituras de engine/*.py ou docs/state_format.md em turno jogado:", src_reads_total, "| logo depois de um código do engine:", src_after_code)
print("código → leitura do código-fonte/formato:")
for cd, n in code_then_src.most_common(30):
    print(f"  {n:3d} {cd}  {examples[cd][:1]}")
print("\ncódigo → leitura de regra/protocolo:")
for cd, n in code_then_rule.most_common(30):
    print(f"  {n:3d} {cd}")
print("\nblocos de regra puxados por python -c json.load:")
for k, n in rule_json.most_common(40):
    print(f"  {n:3d} {k}")
print("\npor período:")
for p, cnt in sorted(by_period.items()):
    tt = cnt["turnos"]
    print(" ", p, dict(cnt), {k: round(v / tt, 2) for k, v in cnt.items() if k != "turnos"})
