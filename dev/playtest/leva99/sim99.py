"""Leva 99 (achados [DEV] da dante T000185): simulação numa cópia da dante. Uso: RPG_ROOT=<worktree> python3 sim99.py <cópia>.

1. O Milagre do Gerard no ninho (aberto campo a campo no T000183): os degraus contam do T000183, não do golem do T000161;
2. o Qual Kreis do Dante (herança rei, canto do nome ×1.1) em duas wyverns por attack --cast: acerto, folga, potência e PV;
3. o dano rolado à mão sem --why: recusado; turn add why r<n> "<fonte>" o conserta sem rolar de novo;
4. o ninho fecha e o encontro seguinte abre: campo a campo é recusado; o create troca o fechado inteiro.
"""
import contextlib
import io
import json
import os
import sys

sys.path.insert(0, os.environ["RPG_ROOT"])
from engine import cli, outside_powers as outside  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

PATH = sys.argv[1]
ROUND_CODES = {"ROUND_WITHOUT_MENU", "TURN_SKIPPED", "NARRATIVE_MISSING", "MENU_UNRECORDED"}  # o que falta para uma rodada narrada


def out(*a):
    print(*a, flush=True)


def run(*argv, quiet=False):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            cli.main(list(argv))
        except SystemExit:
            pass
    text = buf.getvalue().rstrip()
    if not quiet:
        out("$ engine " + " ".join(a if " " not in a else repr(a) for a in argv[:1] + argv[2:]))
        out(text)
    return text


def new(inp, typ):
    return json.loads(run("turn", "new", PATH, "--input", inp, "--type", typ, "--json", quiet=True))["data"]["turn"]


def dry(tid):
    try:
        apply_turn(Campaign.open(PATH), tid, dry_run=True)
        out(f"✅ {tid}: o apply passa")
    except ValidationFailed as e:
        codes = sorted({x["code"] for x in e.report.errors})
        rest = [c for c in codes if c not in ROUND_CODES]
        out(f"{'✅' if not rest else '❌'} {tid}: recusas além da rodada narrada: {rest or 'nenhuma'} (faltam só: {sorted(set(codes) & ROUND_CODES)})")
        for x in e.report.errors:
            if x["code"] in rest:
                out(f"   [{x['code']}] {x['message'][:260]}")


c = Campaign.open(PATH)
out("## 1. O Milagre do Gerard no ninho")
ger = c.character("npc_gerard")
_, steps = outside.growth(c, None, "npc_gerard", ger)
out(f"dano levado no encontro: {outside.encounter_hurt(c, None, 'npc_gerard')} (PV máx {ger['stats']['hp']['max']}) → {steps} degrau(s)")
out("(no engine antigo: 268 = 75 + 79 do golem no T000161/T000163 + 114 da menor no T000185 → 3 degraus)")

out("\n## 2. O Qual Kreis em duas wyverns, por attack --cast")
tid = new("Dante solta o Qual Kreis de novo na crista e no ferrão", "combat.round")
run("cast", PATH, "--caster", "pc_dante", "--discipline", "heranca", "--rank", "rei", "--chant", "nome", "--forma",
    "pilares de mana pura viram arcos em volta da crista e do ferrão e disparam de todos os lados", "--turn", tid)
for w in ("npc_wyvern_crista", "npc_wyvern_ferrao"):
    run("attack", PATH, "--attacker", "pc_dante", "--target", w, "--cast", "c1", "--turn", tid)
run("attack", PATH, "--attacker", "pc_dante", "--target", "npc_wyvern_crista", "--cast", "c1", "--turn", tid)
t = Campaign.open(PATH).load(f"turns/{tid}.json")
for o in t["state_changes"]:
    if o.get("path") in ("stats.hp.current", "stats.mana.current"):
        out(f"   op: {o['op']} {o['file'].rsplit('/', 1)[-1][:-5]} {o['path']} {o['value']} (reason {o['reason']})")
dry(tid)
run("turn", "discard", PATH, tid, quiet=True)

out("\n## 3. Dano rolado à mão sem --why, e o conserto")
tid = new("Pernida corta a cinza com os nervos", "combat.round")
run("roll", "6d8", "--campaign", PATH, "--purpose", "dano dos nervos na cinza", "--turn", tid, quiet=True)
roll = Campaign.open(PATH).load(f"turns/{tid}.json")["rolls"][-1]
rid = roll["id"]
out(f"roll 6d8 sem --why → {rid} = {roll['total']}")
cc = Campaign.open(PATH)
rel = f"turns/{tid}.json"
tt = cc.load_copy(rel)
tt["state_changes"].append({"by": "rules", "op": "inc", "file": "entities/characters/npc_wyvern_cinza.json", "path": "stats.hp.current",
                            "value": -roll["total"], "reason": f"roll:{rid}"})
cc.write_now(rel, tt)
dry(tid)
from engine import turns as turns_mod  # noqa: E402
r = turns_mod.add_pieces(Campaign.open(PATH), [f"why {rid} 'disciplina terra de Pernida, rank rei: 6d8 (exemplo da simulação)'"])
roll_now = Campaign.open(PATH).load(rel)["rolls"][-1]
out(f"turn add why {rid} … → why_late={roll_now.get('why_late')}, why={roll_now.get('why')!r}")
dry(tid)
run("turn", "discard", PATH, tid, quiet=True)

out("\n## 4. O ninho fecha e o encontro seguinte abre")
tid = new("o ninho acaba", "combat.end")
cc = Campaign.open(PATH)
tt = cc.load_copy(f"turns/{tid}.json")
tt["state_changes"].append({"by": "world", "op": "set", "file": "world/encounter.json", "path": "active", "value": False})
tt.update(narrative="O ninho fica em silêncio.", resolution="fim do encontro (simulação)")
cc.write_now(f"turns/{tid}.json", tt)
try:
    apply_turn(Campaign.open(PATH), tid)
    out(f"✅ {tid}: o ninho fecha")
except ValidationFailed as e:
    out(f"   (fecho com recusas de cena: {sorted({x['code'] for x in e.report.errors})}; força pelo arquivo)")
    run("turn", "discard", PATH, tid, quiet=True)
    enc = Campaign.open(PATH).load_copy("world/encounter.json")
    enc["active"] = False
    Campaign.open(PATH).write_now("world/encounter.json", enc)
for label, ops in (("campo a campo", [{"by": "world", "op": "set", "file": "world/encounter.json", "path": "id", "value": "enc_sim"},
                                       {"by": "world", "op": "set", "file": "world/encounter.json", "path": "active", "value": True}]),
                   ("inteiro (create)", [{"by": "world", "op": "create", "file": "world/encounter.json", "value": {
                       "id": "enc_sim", "active": True, "round": 1, "order": ["pc_dante", "npc_gerard"],
                       "participants": [{"id": "pc_dante", "side": "quincy", "initiative": 20},
                                        {"id": "npc_gerard", "side": "quincy", "initiative": 10}]}}])):
    tid = new(f"um encontro novo, aberto {label}", "combat.start")
    cc = Campaign.open(PATH)
    tt = cc.load_copy(f"turns/{tid}.json")
    tt["state_changes"] += ops
    cc.write_now(f"turns/{tid}.json", tt)
    out(f"abrir {label}:")
    dry(tid)
    run("turn", "discard", PATH, tid, quiet=True)
