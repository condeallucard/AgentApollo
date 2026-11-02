"""Helpers do GM do piloto j3: cópia fixa (nunca chama sandbox, que apagaria a cópia)."""
import json, os, sys
from pathlib import Path
SP = Path(r"C:\Users\Daniel\AppData\Local\Temp\claude\C--Users-Daniel-OneDrive-Documentos-MUSHOKU-TENSEI-RPG\0c398e3b-a865-446f-8cf5-04116e6f9fcc\scratchpad")
ROOT = SP / "rpg-playtest-rodada3_rei"
os.environ["RPG_ROOT"] = str(ROOT)
sys.path.insert(0, r"C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest")
from driver import E, fill, load, load_turn  # noqa: E402
C = "rei_que_delega"
SP_GM = Path(__file__).resolve().parent
CAMP = ROOT / "campaigns" / C


def narr(name):
    return (Path(__file__).resolve().parent / "narr" / f"{name}.md").read_text(encoding="utf-8").strip()


def menu_of(text):
    import re
    return [m.group(1).strip() for m in re.finditer(r"^[1-5]\. (.+)$", text, re.M)]


def go(tid, narrative_name, **fields):
    text = narr(narrative_name)
    fill(C, tid, narrative=text, menu={"options": menu_of(text), "free": "6. Outra ação (descreva)"}, **fields)
    r = E("apply", C, tid, ok=False)
    print("apply:", "✅" if r["ok"] else "❌")
    for e in r["errors"]:
        print("  ERR", e["code"], e.get("message", "")[:400])
    for w in r.get("warnings") or []:
        print("  warn", w["code"], w.get("message", "")[:300])
    tick = (r.get("data") or {}).get("world_tick") or {}
    for line in tick.get("report", []) + tick.get("pending", []):
        print("   ▶", line)
    return r
