"""Leva 104 (achado dante T000191, fama de rumor): numa cópia da dante. Uso: RPG_ROOT=<worktree> python3 -X utf8 sim104.py <cópia>.

0. A regra nova (só a operação que cita o rumor o paga) mostra R0001, R0002 e R0003 devidos; o turno de cena recusa;
1. o turno meta do OOC quita R0001 e R0002 (pagos pelo público direto no T000024 e no T000044, sem citar) e troca a conta
   do R0003 para o Dante, com motivo; a fama devida zera e o turno de cena passa;
2. um rumor novo com 'o líder dos Quincy' na conta dos Quincy recusa sem --as-why e passa com ele.
"""
import contextlib
import io
import json
import os
import sys

sys.path.insert(0, os.environ["RPG_ROOT"])
from engine import cli, sm_rules  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

PATH = sys.argv[1]
MENU = {"options": ["Ir ao Palácio", "Falar com Gerard", "Subir ao quarto"], "free": "4. Outra ação (descreva)"}
MENU_TXT = "\n\n1. Ir ao Palácio\n2. Falar com Gerard\n3. Subir ao quarto\n4. Outra ação (descreva)"


def out(*a):
    print(*a, flush=True)


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            cli.main(list(argv))
        except SystemExit:
            pass
    return buf.getvalue().rstrip()


def play(inp, typ, *, narrative="", menu=True, **fields):
    tid = json.loads(run("turn", "new", PATH, "--input", inp, "--type", typ, "--json"))["data"]["turn"]
    c = Campaign.open(PATH)
    t = c.load_copy(f"turns/{tid}.json")
    t.update(fields)
    t["narrative"] = narrative + (MENU_TXT if menu else "")
    t["menu"] = MENU if menu else None
    t["resolution"] = t.get("resolution") or "simulação da leva 104"
    c.write_now(f"turns/{tid}.json", t)
    try:
        r = apply_turn(Campaign.open(PATH), tid)
        out(f"✅ {tid} ({typ}) aplicado; avisos: {sorted({w['code'] for w in r['warnings']})}")
        return True
    except ValidationFailed as e:
        for x in e.report.errors:
            out(f"❌ [{x['code']}] {x['message'][:420]}")
        run("turn", "discard", PATH, tid)
        return False


def due():
    for d in sm_rules.fame_due(Campaign.open(PATH)):
        out("   📢 " + sm_rules.fame_due_label(d))


out("## 0. A fama devida pela regra nova")
for rel in sorted((Campaign.open(PATH).root / "turns").glob("T*.json")):
    if json.loads(rel.read_text(encoding="utf-8")).get("status") == "proposed":
        run("turn", "discard", PATH, rel.stem)
        out(f"   {rel.stem} (proposto ao vivo) descartado na cópia")
due()
play("Dante olha a praça.", "explore.look", narrative="Dante olha a praça da guilda.")

out("\n## 1. O turno meta do OOC")
play("OOC: fama dos rumores antigos (leva 104)", "meta.config", menu=False, rumors=[
    {"rumor": "R0001", "fame_settled": "pago pelo público direto no T000024 (dezenas na guilda), antes de o reason citar o rumor"},
    {"rumor": "R0002", "fame_settled": "pago pelo público direto no T000044 (abate A na guilda), antes de o reason citar o rumor"},
    {"rumor": "R0003", "as": "Dante Silbern", "as_why": "'o líder dos Quincy' é o Dante pelo título (social.json#fame.names); pago na conta dele no T000191"}])
due()
r3 = next(r for r in Campaign.open(PATH).load("world/rumors.json")["rumors"] if r["id"] == "R0003")
out(f"   R0003: as={r3.get('as')!r}, as_changed={r3.get('as_changed')}")
play("Dante olha a praça.", "explore.look", narrative="Dante olha a praça da guilda.")

out("\n## 2. Rumor novo com o título na conta dos Quincy")
rumor = {"statement": "Dizem que o líder dos Quincy abençoou a guilda de Ars", "origin": "loc_guilda_ars", "about": ["pc_dante"],
         "as": "Quincy"}
ev = [{"type": "social", "summary": "Dante abençoa a guilda (simulação)", "actors": ["pc_dante"], "location": "loc_guilda_ars",
       "witnesses": ["npc_albrecht_guilda"], "importance": 4}]
play("Abençoar a guilda.", "social.talk", narrative="Dante ergue a mão sobre o salão.", rumors=[rumor], events=ev)
play("Abençoar a guilda.", "social.talk", narrative="Dante ergue a mão sobre o salão.", events=ev,
     rumors=[dict(rumor, as_why="a bênção foi em nome da casa, diante da guilda inteira (simulação)")])
