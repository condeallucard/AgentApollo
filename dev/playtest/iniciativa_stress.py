"""Estresse da iniciativa de NPC numa CÓPIA ISOLADA da klein_caelwyn (o workspace real não é tocado).

Rodar: python dev/playtest/iniciativa_stress.py   (2026-10-05: achado klein_caelwyn T000049–T000052)
Mede: NPC que age com 'initiative': true sai da lista de vencidos sem 'next_initiative' à mão; volta a vencer pelo
intervalo (o mundo vivo não para); a data gravada pelo GM vence; reação sem iniciativa não limpa; morto não volta.
"""
import json
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import E, REPO, RESULTS, fill, sandbox, turn  # noqa: E402

root = sandbox("iniciativa")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
C = "klein_caelwyn"
INTERVAL = json.loads((REPO / "universes/mushoku_tensei/rules/social.json").read_text(encoding="utf-8"))["npc_initiative"]["default_interval_days"]


def check(label, ok):
    RESULTS.append(bool(ok))
    print(f"{'✅' if ok else '🔴'} {label}")


def due():
    return E("recap", C)["data"]["npc_initiative_due"]


def today():
    return json.loads((root / "campaigns" / C / "world/clock.json").read_text(encoding="utf-8"))["absolute_day"]


def act(npcs, initiative=True, extra=None):
    tid = turn(C, "o mundo age fora de cena", "world.offscreen")
    decs = [dict({"npc": n, "decision": f"{n} segue o próprio plano", "uses_knowledge": [], "perceived": [],
                  "initiative": initiative}, **(extra or {})) for n in npcs]
    fill(C, tid, npc_decisions=decs, narrative=None)
    p = root / "campaigns" / C / "turns" / f"{tid}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["menu"] = None
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    r = E("apply", C, tid, ok=False)
    if not r["ok"]:
        print("   apply:", [e["code"] + ": " + e["message"][:80] for e in r["errors"]])
        E("turn", "discard", C, tid, ok=False)
    return r


E("time", "advance", C, "--days", "4")
first = due()
print(f"dia {today()}: {len(first)} NPC(s) com iniciativa vencida: {first}")
check("o elenco tem vencidos para testar", len(first) >= 3)

r = act(first[:1], initiative=False)
check(f"reação sem iniciativa ({first[0]}) não limpa a lista", r["ok"] and first[0] in due())

r = act(first)
left = due()
check(f"todos agiram sem next_initiative à mão → lista vazia (sobrou: {left})", r["ok"] and not left)
days = {n: json.loads((root / "campaigns" / C / f"agent_state/{n}.json").read_text(encoding="utf-8"))["next_initiative"]["day"] for n in first}
check(f"próxima iniciativa = hoje + {INTERVAL} para todos", set(days.values()) == {today() + INTERVAL})

E("time", "advance", C, "--days", str(INTERVAL - 1))
check(f"um dia antes do intervalo ninguém vence ({due()})", not set(first) & set(due()))
E("time", "advance", C, "--days", "1")
check("no dia do intervalo voltam a vencer — o mundo vivo não para", set(first) <= set(due()))

r = act(first[:1], extra={"agent_state": {"next_initiative": {"day": today() + 20}}})
gm_day = json.loads((root / "campaigns" / C / f"agent_state/{first[0]}.json").read_text(encoding="utf-8"))["next_initiative"]["day"]
check("a data gravada pelo GM vence o intervalo padrão", r["ok"] and gm_day == today() + 20)

victim = first[1]
tid = turn(C, f"{victim} morre", "world.offscreen")
fill(C, tid, narrative=None, state_changes=[{"by": "world", "op": "set", "file": f"entities/characters/{victim}.json",
                                              "path": "status", "value": "dead"}])
E("apply", C, tid, ok=False)
check(f"morto ({victim}) não volta à lista", victim not in due())

print(f"\nplacar: {sum(RESULTS)}/{len(RESULTS)} · sandbox: {root}")
