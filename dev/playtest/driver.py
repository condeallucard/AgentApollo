"""Driver de playtest (desenvolvimento): joga turnos pelo CLI do engine numa CÓPIA ISOLADA do workspace.

Uso (de qualquer pasta):
    import sys; sys.path.insert(0, "dev/playtest")
    from driver import *
    sandbox("vilao")                      # cópia isolada em /tmp; RPG_ROOT aponta para ela
    E("new", "camp", "--pc", "pc_x")       # qualquer comando do engine, com --json embutido
    t = turn("camp", "texto do jogador", "social.talk")
    fill("camp", t, intent={...}, events=[...], narrative="...")
    attempt(...)                           # turno que deveria passar ou ser recusado (imprime ✅/🔴)

Nunca aponta para o workspace real: `E` recusa rodar se RPG_ROOT não estiver definido ou for o próprio repositório
(campanha de exemplo só muda em commit próprio, por turno auditado — AGENTS.md §2).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RESULTS: list[bool] = []


def sandbox(name: str, demo: bool = False, base: str | None = None) -> Path:
    """Cópia isolada de universes/, agents/, engine/ e campaigns/_template (e a demo, se pedida)."""
    root = Path(base or tempfile.gettempdir()) / f"rpg-playtest-{name}"
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    for d in ("universes", "agents", "engine"):
        shutil.copytree(REPO / d, root / d)
    (root / "campaigns").mkdir()
    shutil.copytree(REPO / "campaigns" / "_template", root / "campaigns" / "_template")
    if demo:
        shutil.copytree(REPO / "campaigns" / "demo_roa", root / "campaigns" / "demo_roa")
    os.environ["RPG_ROOT"] = str(root)
    return root


def refresh_engine() -> None:
    """Depois de mudar o engine ou as regras no repo, copia de novo para a sandbox atual."""
    root = _root()
    for d in ("engine", "universes"):
        shutil.rmtree(root / d, ignore_errors=True)
        shutil.copytree(REPO / d, root / d)


def _root() -> Path:
    env = os.environ.get("RPG_ROOT")
    if not env or Path(env).resolve() == REPO:
        raise SystemExit("❌ RPG_ROOT ausente ou igual ao repositório: chame sandbox(nome) antes — o playtest nunca toca o workspace real")
    return Path(env)


def E(*args: str, ok: bool = True) -> dict:
    """Roda `python3 -m engine <args> --json` na sandbox e devolve o envelope {ok, errors, warnings, data}."""
    root = _root()
    r = subprocess.run([sys.executable, "-m", "engine", *args, "--json"], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})  # Windows: cp1252 quebrava no acento
    try:
        env = json.loads(r.stdout)
    except json.JSONDecodeError:
        print(r.stdout, r.stderr)
        raise
    if ok and not env["ok"]:
        print("❌", args[:3], json.dumps(env["errors"], ensure_ascii=False))
    return env


def turn(c: str, player_input: str, itype: str) -> str:
    return E("turn", "new", c, "--input", player_input, "--type", itype)["data"]["turn"]


def path(c: str, tid: str) -> Path:
    return _root() / "campaigns" / c / "turns" / f"{tid}.json"


def load_turn(c: str, tid: str) -> dict:
    return json.loads(path(c, tid).read_text(encoding="utf-8"))


def load(c: str, rel: str) -> dict:
    return json.loads((_root() / "campaigns" / c / rel).read_text(encoding="utf-8"))


def fill(c: str, tid: str, **fields) -> None:
    """Preenche o registro do turno; `extra_ops` soma operações às que os comandos (cast, attack, domain) já anexaram."""
    p = path(c, tid)
    d = json.loads(p.read_text(encoding="utf-8"))
    for k, v in fields.items():
        if k == "extra_ops":
            d["state_changes"] = (d.get("state_changes") or []) + v
        else:
            d[k] = v
    if "menu" not in fields and not d.get("menu"):  # menu=None explícito (turno meta) fica None: o recap servia o fictício
        d["menu"] = {"options": ["a", "b", "c", "d", "e"], "free": "6. Outra ação (descreva)"}
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")


def apply(c: str, tid: str, expect_ok: bool = True) -> dict:
    env = E("apply", c, tid, ok=expect_ok)
    tick = (env.get("data") or {}).get("world_tick") if env["ok"] else None
    for line in (tick or {}).get("report", []) + (tick or {}).get("pending", []):
        print("   ▶", line)
    return env


def attempt(c: str, label: str, expect: str, itype: str = "explore.search", **fields) -> dict:
    """Propõe, preenche e aplica um turno; `expect` = "OK", um código de erro, ou "~AVISO". Descarta se recusado."""
    tid = turn(c, label, itype)
    fill(c, tid, **fields)
    r = E("apply", c, tid, ok=False)
    codes = [e["code"] for e in r["errors"]]
    warns = sorted({w["code"] for w in r.get("warnings") or []} - {"UNUSED_TRAIT", "FEW_THREADS"})
    good = (expect == "OK" and r["ok"]) or (expect in codes) or (expect.startswith("~") and expect[1:] in warns and r["ok"])
    got = "OK" if r["ok"] else ",".join(x for x in codes if x != "POST_STATE_INVALID")
    print(f"{'✅' if good else '🔴'} {label}: esperado {expect} · veio {got}" + (f" · avisos {','.join(warns)}" if warns else ""))
    RESULTS.append(good)
    if not r["ok"]:
        E("turn", "discard", c, tid)
    return r


def character(cid: str, **kw) -> dict:
    """Ficha mínima válida (a mesma da suíte de testes: PV e categoria de mana derivados)."""
    sys.path.insert(0, str(REPO / "tests"))
    from support import character as _character

    return _character(cid, **kw)
