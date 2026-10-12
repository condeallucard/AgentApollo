"""Dados fora do modelo.

Fonte padrão: ``secrets.SystemRandom`` (RNG do sistema). Testes injetam um RNG
roteirizado. Rolagens feitas com campanha são gravadas em
``dice/log.jsonl`` (append-only) para o validador conferir que uma rolagem
declarada como ``engine`` existiu de verdade.
"""

from __future__ import annotations

import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .errors import EngineError
from .jsonio import load_json, write_atomic, dump_json

EXPR = re.compile(r"^\s*(\d*)d(\d+)\s*([+-]\s*\d+)?\s*$", re.IGNORECASE)
POOL_SIDES = (4, 6, 8, 10, 12, 20, 100)

_sysrand = secrets.SystemRandom()


def default_rng(sides: int) -> int:
    return _sysrand.randint(1, sides)


def parse(expr: str) -> tuple[int, int, int]:
    m = EXPR.match(expr)
    if not m:
        raise EngineError("BAD_DICE", f"expressão de dado inválida: {expr!r} (use NdS+M)")
    count = int(m.group(1) or 1)
    sides = int(m.group(2))
    mod = int(m.group(3).replace(" ", "")) if m.group(3) else 0
    if not 1 <= count <= 100 or sides < 2:
        raise EngineError("BAD_DICE", f"expressão fora dos limites: {expr!r}")
    return count, sides, mod


def roll(expr: str, mode: str = "normal", rng: Callable[[int], int] | None = None) -> dict:
    """Rola ``expr``. ``mode``: normal | adv | adv3 (vantagem dupla: 3d20, o maior) | dis (vantagem só em 1d20)."""
    rng = rng or default_rng
    count, sides, mod = parse(expr)
    if mode in ("adv", "adv3", "dis"):
        if not (count == 1 and sides == 20):
            raise EngineError("BAD_DICE", "vantagem/desvantagem só vale para 1d20")
        dice = [rng(20) for _ in range(3 if mode == "adv3" else 2)]
        kept = min(dice) if mode == "dis" else max(dice)
    else:
        dice = [rng(sides) for _ in range(count)]
        kept = sum(dice)
    return {
        "expr": expr.replace(" ", ""),
        "mode": mode,
        "dice": dice,
        "kept": kept,
        "modifier": mod,
        "total": kept + mod,
        "natural": kept if (count == 1 and sides == 20) else None,
    }


# ------------------------------------------------------------------ log
def log_path(campaign_root: Path) -> Path:
    return campaign_root / "dice" / "log.jsonl"


def read_log(campaign_root: Path) -> dict[str, dict]:
    path = log_path(campaign_root)
    out: dict[str, dict] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            out[rec["id"]] = rec
    return out


def append_log(campaign_root: Path, record: dict) -> dict:
    path = log_path(campaign_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    n = sum(1 for line in existing.splitlines() if line.strip()) + 1
    rec = {"id": f"D{n:06d}", **record, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    write_atomic(path, existing + json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


# ------------------------------------------------------------------ pool
def pool_paths(campaign_root: Path) -> tuple[Path, Path]:
    return campaign_root / "dice" / "pool.txt", campaign_root / "dice" / "cursor.json"


def generate_pool(campaign_root: Path, lines: int = 500, rng: Callable[[int], int] | None = None) -> None:
    rng = rng or default_rng
    pool, cursor = pool_paths(campaign_root)
    rows = []
    for i in range(1, lines + 1):
        vals = " ".join(f"d{s}={rng(s)}" for s in POOL_SIDES)
        rows.append(f"{i:04d} {vals}")
    write_atomic(pool, "\n".join(rows) + "\n")
    write_atomic(cursor, dump_json({"next": 1}))


def read_pool(campaign_root: Path) -> dict[int, dict[int, int]]:
    pool, _ = pool_paths(campaign_root)
    out: dict[int, dict[int, int]] = {}
    if not pool.exists():
        return out
    for line in pool.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if not parts:
            continue
        out[int(parts[0])] = {int(k[1:]): int(v) for k, v in (p.split("=") for p in parts[1:])}
    return out


def pool_rng(campaign_root: Path) -> tuple[Callable[[int], int], Callable[[], list[int]]]:
    """RNG que consome o pool; devolve também a função que informa as linhas usadas."""
    pool = read_pool(campaign_root)
    _, cursor_path = pool_paths(campaign_root)
    state = load_json(cursor_path) if cursor_path.exists() else {"next": 1}
    used: list[int] = []

    def take(sides: int) -> int:
        line = int(state["next"])
        if line not in pool:
            raise EngineError("POOL_EXHAUSTED", "pool de dados esgotado: rode `engine dicepool`")
        if sides not in pool[line]:
            raise EngineError("BAD_DICE", f"o pool não tem d{sides}")
        state["next"] = line + 1
        used.append(line)
        return pool[line][sides]

    def finish() -> list[int]:
        write_atomic(cursor_path, dump_json(state))
        return used

    return take, finish
