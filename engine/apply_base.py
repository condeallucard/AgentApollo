"""Ajudantes comuns da aplicação do turno (apply.py e os módulos apply_*): cena padrão, razões, valor em staging."""

from __future__ import annotations

import re

from .campaign import Campaign, safe_rel
from .errors import EngineError


DEFAULT_SCENE = {"location": None, "time_label": None, "present": [], "situation": "", "recent": [],
                 "last_image": None, "pending_menu": None, "pending_question": None, "updated_turn": None}
LEAK_OVERLAP = 0.25


def _words(text: str) -> set[str]:
    return {w.lower() for w in re.findall(r"[^\W\d_]{5,}", text)}


def turn_rel(c: Campaign, ref: str) -> str:
    ref = ref.replace("\\", "/")
    if "/turns/" in ref:
        ref = "turns/" + ref.split("/turns/")[-1]
    elif not ref.startswith("turns/"):
        ref = f"turns/{ref}" if ref.endswith(".json") else f"turns/{ref}.json"
    return safe_rel(ref)


def _staged_value(c: Campaign, op: dict):
    try:
        doc = c.load(safe_rel(op.get("file", "")))
        for key in str(op.get("path", "")).split("."):
            doc = doc[key]
        return doc
    except (EngineError, KeyError, TypeError):
        return None


def _reasons_for(turn: dict, rel: str) -> list[str]:
    return [str(op.get("reason", "")) for op in turn.get("state_changes", []) or [] if op.get("file") == rel and op.get("reason")]
WORD4 = re.compile(r"[^\W\d_]{4,}")  # 4 letras: "frio"
