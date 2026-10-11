"""Estresse do menu pendente e da ficha-esboço numa CÓPIA ISOLADA da klein_caelwyn (o workspace real não é tocado).

Rodar: python dev/playtest/esboco_menu_stress.py   (2026-10-05: achados klein_caelwyn T000046)
Mede: ajuste sem narrativa e tick do mundo preservam o menu servido; turno narrado o consome; esboço mínimo (sem stats)
não quebra nenhum comando que percorre fichas; esboço não rola, não é alvo, não entra em cena; completar na 1ª aparição.
"""
import json
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import E, REPO, RESULTS, fill, sandbox, turn  # noqa: E402

root = sandbox("esboco")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
C = "klein_caelwyn"
CH = "entities/characters/npc_vela.json"
NARR = "Chove na cidade baixa.\n\n1. a\n2. b\n3. c\n4. d\n5. e\n6. Outra ação (descreva)"


def menu():
    return json.loads((root / "campaigns" / C / "scene.json").read_text(encoding="utf-8")).get("pending_menu")


def check(label, ok):
    RESULTS.append(bool(ok))
    print(f"{'✅' if ok else '🔴'} {label}")


def apply(tid, **fields):
    fill(C, tid, **fields)
    if "menu" in fields:  # fill() põe um menu de mentira quando vem vazio; aqui o teste é justamente o turno sem menu
        p = root / "campaigns" / C / "turns" / f"{tid}.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["menu"] = fields["menu"]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    r = E("apply", C, tid, ok=False)
    if not r["ok"]:
        E("turn", "discard", C, tid, ok=False)
    return r


print("\n== Menu pendente")
served = menu()
check(f"campanha tem menu em aberto (servido em {served and served.get('served_turn')})", served)
E("time", "advance", C, "--hours", "1", ok=False)
check("tick do mundo (time advance) preserva o menu", menu() == served)
r = apply(turn(C, "ajuste de registro", "meta.ledger"), menu=None, narrative=None)
check(f"ajuste meta sem narrativa preserva o menu (apply {'OK' if r['ok'] else r['errors']})", r["ok"] and menu() == served)

print("\n== Ficha-esboço mínima (sem stats, aparência, inventário)")
stub = {"id": "npc_vela", "kind": "npc", "stub": True, "status": "alive", "profile": {"name": "Vela"}}
r = apply(turn(C, "registrar nome citado", "meta.ledger"), narrative=None, menu=None,
          state_changes=[{"by": "gm", "op": "create", "file": CH, "value": stub}])
check(f"esboço criado (apply {'OK' if r['ok'] else [e['code'] for e in r['errors']]})", r["ok"])
for cmd in (["status", C], ["recap", C], ["validate", C], ["narration", C, "--last", "5"], ["fame", C], ["knows", C, "npc_vela"],
            ["who-knows", C, "npc_vela"], ["time", "advance", C, "--days", "2"]):
    r = E(*cmd, ok=False)
    crashed = r is None or any(e.get("code") in ("INTERNAL", "EXCEPTION") for e in r.get("errors") or [])
    check(f"`{' '.join(cmd[:2])}` com esboço no elenco não quebra" + ("" if r["ok"] else f" (erros: {[e['code'] for e in r['errors']]})"),
          not crashed)
r = E("check", C, "--actor", "npc_vela", "--attr", "AGI", "--dc", "threat:D", ok=False)
check(f"esboço não rola teste ({[e['code'] for e in r['errors']]})", not r["ok"] and r["errors"][0]["code"] == "STUB_SHEET")
r = E("check", C, "--actor", "pc_klein", "--attr", "CAR", "--dc", "passive:npc_vela:CON", ok=False)
check(f"esboço não é alvo ({[e['code'] for e in r['errors']]})", not r["ok"] and r["errors"][0]["code"] == "STUB_SHEET")
r = E("cast", C, "--caster", "npc_vela", "--discipline", "agua", "--rank", "iniciante", "--forma", "bala d'água", ok=False)
check(f"esboço não conjura ({[e['code'] for e in r['errors']]})", not r["ok"] and r["errors"][0]["code"] == "STUB_SHEET")
r = apply(turn(C, "Vela entra na cena", "social.talk"), narrative=NARR, scene={"present": ["pc_klein", "npc_vela"]})
check(f"esboço não entra em cena ({[e['code'] for e in r['errors']]})", not r["ok"] and "STUB_IN_SCENE" in [e["code"] for e in r["errors"]])
# ficha-fonte completa (2026-10-06: o Benedikt virou esboço na campanha real e o stats null derrubava o validate)
pc = json.loads((root / "campaigns" / C / "entities/characters/npc_thomas.json").read_text(encoding="utf-8"))
full = {k: pc[k] for k in ("stats", "abilities", "inventory", "money")}
full.update({"location": "loc_ars", "stub": False,
             "profile": {"name": "Vela", "race": "race_humano", "sex": "f", "appearance": "baixa, avental de couro queimado, olhos de fumaça"}})
ops = [{"by": "gm", "op": "set", "file": CH, "path": k, "value": v} for k, v in full.items()]
r = apply(turn(C, "Vela entra na cena", "social.talk"), narrative=NARR, scene={"present": ["pc_klein", "npc_vela"]},
          state_changes=ops, mentions=["npc_vela"], menu=None)
check(f"1ª aparição completa o esboço no mesmo turno (apply {'OK' if r['ok'] else [e['code'] + ': ' + e['message'][:160] for e in r['errors']]})", r["ok"])
check("turno narrado sem menu consome o menu pendente", menu() is None)

print("\n== Migração: Ossian e Benedikt (texto de espera e atributos 10 em T000046) viram esboço")
mig = []
for npc in ("npc_ossian", "npc_benedikt_arnholt"):
    f = f"entities/characters/{npc}.json"
    mig += [{"by": "gm", "op": "set", "file": f, "path": "stub", "value": True, "reason": "citado, nunca visto (achado T000046)"},
            {"by": "gm", "op": "set", "file": f, "path": "profile.appearance", "value": None},
            {"by": "gm", "op": "set", "file": f, "path": "stats", "value": None}]
r = apply(turn(C, "fichas citadas viram esboço", "meta.ledger"), narrative=None, menu=None, state_changes=mig)
check(f"migração aplicada (apply {'OK' if r['ok'] else [e['code'] for e in r['errors']]})", r["ok"])
for cmd in (["validate", C], ["narration", C, "--last", "10"], ["recap", C], ["time", "advance", C, "--days", "1"]):
    r = E(*cmd, ok=False)
    check(f"`{' '.join(cmd[:2])}` depois da migração" + ("" if r["ok"] else f" (erros: {[e['code'] for e in r['errors']]})"), r["ok"])

print(f"\nplacar: {sum(RESULTS)}/{len(RESULTS)} · sandbox: {root}")
