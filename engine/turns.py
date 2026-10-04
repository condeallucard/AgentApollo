"""Registros de turno: criar, descartar e o atalho de passagem de tempo.

A CLI (`turn new`, `turn discard`, `time advance`) e os testes usam estas
funções; o agente sem Python segue o mesmo formato à mão
(`docs/state_format.md`).
"""

from __future__ import annotations

from .apply import ApplyResult, apply_turn, turn_rel
from .campaign import Campaign
from .errors import EngineError


def next_turn_id(c: Campaign) -> str:
    return f"T{int(c.meta['counters']['turn']):06d}"


def blank_turn(c: Campaign, player_input: str = "", intent_type: str = "", actor: str | None = "") -> dict:
    meta = c.meta
    clock = c.clock
    return {
        "turn": next_turn_id(c), "session": meta["session"]["current"], "base_revision": meta["revision"], "status": "proposed",
        "applied": None, "clock_before": {"absolute_day": clock["absolute_day"], "minute": clock.get("minute", 0)},
        "player_input": player_input or "",
        "intent": {"type": intent_type or "", "actor": meta["player_character"] if actor == "" else actor, "targets": [], "summary": ""},
        "relevant": True, "consulted": [], "rolls": [], "oracle": [], "resolution": "", "npc_decisions": [],
        "state_changes": [], "knowledge_changes": [], "facts": [], "rumors": [], "events": [],
        "memory": {"episodic": "", "persistent": [], "resolve_persistent": [], "chronicle": None},
        "time": {"advance_minutes": 0}, "scene": {}, "menu": None, "mentions": [], "content_flags": [], "narrative": "",
    }


def new_turn(c: Campaign, player_input: str = "", intent_type: str = "") -> tuple[str, bool]:
    """Cria ``turns/T*.json`` (proposto). Devolve (id, já_existia)."""
    tid = next_turn_id(c)
    rel = f"turns/{tid}.json"
    if c.exists(rel):
        existing = c.load(rel)
        if existing.get("status") == "proposed":
            if (existing.get("player_input") or "") != (player_input or ""):
                n = len(existing.get("rolls") or []) + len(existing.get("casts") or [])
                raise EngineError("PENDING_TURN", f"{tid} está proposto para outra ação ('{existing.get('player_input')}', {n} rolagem(ns)/feitiço(s)): "
                                                  f"aplique ou descarte antes (`turn discard`) — nunca misture rolagens de duas ações")
            return tid, True  # mesma ação: retomada idempotente
        raise EngineError("TURN_ID", f"{rel} existe com status {existing.get('status')}")
    c.write_now(rel, blank_turn(c, player_input, intent_type))
    return tid, False


def discard_turn(c: Campaign, ref: str) -> str:
    rel = turn_rel(c, ref)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", "só se descarta turno proposto")
    data["status"] = "discarded"
    meta = c.load_copy("campaign.json")
    meta["counters"]["turn"] = int(meta["counters"]["turn"]) + 1
    c.stage(rel, data)
    c.stage("campaign.json", meta)
    c.commit()
    return data.get("turn")


def advance_time(c: Campaign, minutes: int, kind: str = "world.tick", note: str | None = None) -> ApplyResult:
    """Turno de passagem de tempo, aplicado na hora (roda o tick do mundo)."""
    if minutes <= 0:
        raise EngineError("BAD_ARGS", "informe --minutes, --hours ou --days positivo")
    tid = next_turn_id(c)
    rel = f"turns/{tid}.json"
    if c.exists(rel):
        raise EngineError("PENDING_TURN", f"{tid} já existe: aplique ou descarte antes de avançar o tempo")
    per_day = int(c.universe.calendar()["minutes_per_day"])
    turn = blank_turn(c, "", kind, actor=None)
    turn["intent"]["summary"] = note or f"Passagem de tempo ({minutes} min)"
    turn["memory"]["episodic"] = note or f"Passagem de tempo: {minutes // per_day} dia(s), {minutes % per_day} min"
    turn["time"]["advance_minutes"] = minutes
    c.write_now(rel, turn)
    try:
        return apply_turn(c, tid)
    except BaseException:
        c.remove_now(rel)
        raise
