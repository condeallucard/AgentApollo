"""Mundo base para os playtests da rodada 2 (sempre numa sandbox do driver)."""
import copy
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_REPO / "dev" / "playtest"))
sys.path.insert(0, str(_REPO / "tests"))
from driver import *  # noqa
import support

C = "pleno"
PC = "pc_edric"
PCF = f"entities/characters/{PC}.json"

def op(by, kind, rel, p, value=None, **extra):
    return support.op(by, kind, rel, p, value, **extra)

def create(by, rel, value):
    return support.create(by, rel, value)

def world(name, pc_kw=None, heritage=None, cfg_extra=None):
    sandbox(name)
    E("new", C, "--pc", PC)
    f = support.setup_fields()
    # troca Ana pelo PC high-end
    ops = [o for o in f["state_changes"] if o.get("file") != "entities/characters/pc_ana.json"
           and o.get("file") not in ("relationships/pc_ana.json",)]
    kw = dict(name="Edric Whitestag", birth=(420, "primavera", 1), attrs={"INT": 18, "CON": 18, "CAR": 16, "FOR": 14, "VIT": 16, "AGI": 14},
              hp=30, mana=(4200, 4200), disciplines={"agua": "rei", "fogo": "imperial", "cura": "santo"}, guild_rank="S", money=200000,
              origin="reincarnated")
    kw.update(pc_kw or {})
    pc = support.character(PC, "pc", **kw)
    pc["abilities"]["silent_casting"] = ["agua", "fogo"]
    if heritage is not None:
        pc["abilities"]["heritage"] = heritage
    ops.insert(2, create("rules", PCF, pc))
    for o in ops:
        if o.get("file") == "relationships/npc_bruno.json":
            o["value"]["edges"][0]["to"] = PC
    ops.append(create("rules", f"relationships/{PC}.json", {"from": PC, "edges": [{"to": "npc_bruno", "bond": 1, "attitude": "neutral", "romance": False,
               "wants": "", "wound": "", "last_scene": None, "history": []}]}))
    f["state_changes"] = ops
    s = json.dumps(f, ensure_ascii=False).replace("pc_ana", PC).replace("Ana ", "Edric ")
    f = json.loads(s)
    cfg = {"origin": "reincarnated_no_patron", "starting_power": "overpower",
           "background": {"previous_life": "engenheiro de estruturas em Porto", "profile": "especialista", "domains": ["engenharia", "finanças"]}}
    if heritage is not None:
        cfg["heritage"] = "on"
    cfg.update(cfg_extra or {})
    f["config"] = cfg
    t = turn(C, "sessão zero", "creation.setup")
    fill(C, t, **{k: v for k, v in f.items() if k != "player_input"})
    r = apply(C, t)
    assert r["ok"], r["errors"]
    return r
