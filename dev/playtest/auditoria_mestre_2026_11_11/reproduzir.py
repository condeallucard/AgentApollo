"""Sondas de auditoria, sem corrigir o engine e sem tocar campanhas reais.

Execute com Python a partir de qualquer pasta. A saída JSON guarda o resultado
observado; dados vêm do engine, sem repetir rolagem até obter falha.
Não é um playtest de comportamento de um Mestre independente.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from support import PC, SandboxCase, op
from test_world_tick import TickTest
from engine import checks, narration
from engine.apply import apply_turn
from engine.memory import recap, recap_text
from engine.world import _advance


class Audit(SandboxCase):
    strict_rolls = review_wants = review_bonds = roll_temperament = True


class TickAudit(TickTest):
    strict_rolls = review_wants = review_bonds = roll_temperament = True


def in_sandbox(cls, probe):
    case = cls()
    case.setUp()
    try:
        return probe(case)
    finally:
        case.tearDown()
        case.doCleanups()


def contradictory_outcome(case):
    tid = case.propose(
        player_input="Empurrar a porta emperrada do celeiro.",
        intent={"type": "explore.search", "summary": "Abrir a porta emperrada."},
    )
    result = checks.run_check(
        case.c, PC, "FOR", "mundo:C", purpose="Abrir a porta emperrada", turn=tid,
    )
    roll = result["roll"]
    failed = roll["degree"] in ("failure", "critical_failure")
    opposite = ("A porta se abre por inteiro, dando passagem livre." if failed else
                "A porta continua fechada, sem dar passagem.")
    rec = case.c.load_copy(f"turns/{tid}.json")
    rec["resolution"] = opposite
    rec["narrative"] = ("O batente de madeira está inchado pela chuva.\n\n" + result["line"] +
                        "\n" + result["provenance"] + "\n\n" + opposite)
    rec["facts"] = [{"statement": opposite, "about": [PC], "by": "gm"}]
    rec["events"] = [{"type": "discovery", "summary": opposite, "actors": [PC],
                      "witnesses": [], "location": "loc_vila", "importance": 3}]
    # Só o registro proposto do sandbox; o apply continua sendo o escritor do estado.
    case.c.write_now(f"turns/{tid}.json", rec)
    applied = apply_turn(case.c, tid)
    audit = narration.audit_turn(case.c, case.c.load(f"turns/{tid}.json"))
    return {"roll": {k: roll.get(k) for k in ("degree", "total", "dc", "dice")},
            "opposite_outcome": opposite, "applied": True,
            "narration_score": audit["score"], "warnings": applied.get("warnings", [])}


def unchanged_npc(case):
    case.play(intent={"type": "meta.config"}, state_changes=[
        op("gm", "set", "agent_state/npc_bruno.json", "mood", "atento"),
        op("gm", "set", "agent_state/npc_bruno.json", "static_decisions", 5),
    ])
    before = case.c.load_copy("agent_state/npc_bruno.json")
    applied = case.play(npc_decisions=[{
        "npc": "npc_bruno", "decision": "Continua observando a praça.",
        "uses_knowledge": [], "perceived": [], "checked": True,
        "agent_state": {"mood": "atento"},
    }], narrative="Bruno continua observando a praça.")
    after = case.c.load("agent_state/npc_bruno.json")
    return {"mood_before": before["mood"], "mood_after": after["mood"],
            "static_before": before["static_decisions"],
            "static_after": after["static_decisions"], "warnings": applied.get("warnings", [])}


def completed_thread(case):
    applied = case.advance(9)
    c = case.reopen()
    pending = applied["world_tick"]["pending"]
    thread = next(t for t in c.load("threads.json")["threads"] if t["id"] == "th_lobos")
    data = recap(c)
    text = recap_text(data)
    retained = any("Fio amadureceu sem o PC" in e.get("summary", "") and
                   "lobos" in e.get("summary", "").lower()
                   for e in c.load("events/S0001.json")["events"])
    later = case.advance(1)
    return {"completion_pending": [p for p in pending if "th_lobos" in p],
            "status": thread["status"], "resolved_by": thread.get("resolved_by"),
            "recap_active_ids": [t["id"] for t in data["threads"]],
            "recap_mentions_consequence": any(w in text.lower() for w in ("th_lobos", "lobos atacam")),
            "next_tick_pending": [p for p in later["world_tick"]["pending"] if "th_lobos" in p],
            "ledger_event_retained": retained}


def main():
    clock = {"segments": 4, "filled": 0, "cadence_days": 3, "next_tick_day": 100}
    before = dict(clock)
    steps = _advance(clock, 109)
    tracked = ["engine/apply_rolls.py", "engine/apply_npc.py", "engine/world.py", "engine/memory.py",
               "engine/narration.py", "tests/support.py"]
    report = {
        "method": "Sondas adversariais do engine em fixtures temporárias; não medem comportamento espontâneo do Mestre.",
        "fixture_guards": {k: True for k in ("strict_rolls", "review_wants", "review_bonds", "roll_temperament")},
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "outcome": in_sandbox(Audit, contradictory_outcome),
        "npc": in_sandbox(Audit, unchanged_npc),
        "clock": {"before": before, "steps": steps, "after": clock, "event_evidence_input": False},
        "thread": in_sandbox(TickAudit, completed_thread),
    }
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
