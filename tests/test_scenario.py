"""Cenário de ponta a ponta pelo protocolo de turno (gm/turn.md, gm/combat.md).

1 interpretar → 2 consultar → 3 resolver (dados do engine) → 4 atualizar
(apply) → 5 registrar (eventos, conhecimento, memória) → 6 narrar; depois
fechar o terminal, reabrir com uma instância nova e continuar.
"""

from __future__ import annotations

import itertools
import unittest

from support import PC, SandboxCase, character, create, op

from engine import checks, memory
from engine import dice as dice_mod
from engine import rules as R
from engine.apply import apply_turn
from engine.knowledge import knowledge_of

PCF = f"entities/characters/{PC}.json"
BANDIT = "entities/characters/npc_bandido.json"


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


class CombatScenarioTest(SandboxCase):
    def test_spell_fight_then_restart(self):
        # --- abrir o encontro (combat.start)
        bandit = character("npc_bandido", name="Bandido de capuz", hp=12, attrs={"FOR": 12, "AGI": 12})
        bandit["stats"]["ac"] = 11
        self.play(intent={"type": "combat.start", "targets": ["npc_bandido"]}, state_changes=[
            create("rules", BANDIT, bandit),
            create("world", "world/encounter.json", {"active": True, "sides": {"a": [PC], "b": ["npc_bandido"]},
                                                     "order": [PC, "npc_bandido"], "round": 1, "log": []})],
            events=[{"type": "encounter", "summary": "Um bandido salta do beco e exige a bolsa de Ana", "actors": ["npc_bandido", PC],
                     "location": "loc_vila", "witnesses": ["npc_carla"], "importance": 4}],
            mentions=[PC, "npc_bandido"], narrative="Um bandido de capuz, uns 30 anos e 1,75 m, salta do beco.")  # recado nº 39 A

        # --- resolver: feitiço de Água intermediário contra a CA do bandido
        tid = self.propose(player_input="Lanço uma lança de água no peito dele",
                           intent={"type": "combat.spell", "targets": ["npc_bandido"]})
        c = self.reopen()
        hit = checks.run_check(c, PC, "CON", "ac:npc_bandido", rank_of="agua", turn=tid, rng=scripted(15), purpose="lança de água")
        self.assertEqual(hit["roll"]["total"], 19)  # 15 + CON(+2) + intermediário(+2)
        self.assertEqual(hit["roll"]["degree"], "success")
        dmg_expr = R.spell_damage(c.universe, "intermediario")
        self.assertEqual(dmg_expr, "2d8")
        dmg = checks.run_roll(c, dmg_expr, turn=tid, rng=scripted(5, 6), purpose="dano")
        cost = R.mana_cost(c.universe, "intermediario")

        # --- atualizar: o registro do turno diz o que mudou; o engine valida e grava
        rel = f"turns/{tid}.json"
        turn = c.load_copy(rel)
        turn.update({
            "resolution": "acerta; 11 de dano; o bandido larga a faca e tenta fugir",
            "state_changes": [
                op("rules", "inc", PCF, "stats.mana.current", -cost),
                op("rules", "inc", BANDIT, "stats.hp.current", -dmg["roll"]["total"]),
                op("world", "append", "world/encounter.json", "log", "R1: Ana acerta a lança de água (11)")],
            "events": [{"type": "combat", "summary": "A lança de água de Ana derruba o bandido", "actors": [PC, "npc_bandido"],
                        "location": "loc_vila", "witnesses": ["npc_carla", "npc_bruno"], "importance": 5}],
            "npc_decisions": [{"npc": "npc_bandido", "decision": "larga a faca e tenta fugir", "uses_knowledge": [],
                               "perceived": ["@0"]}],
            "rumors": [{"statement": "Ana, a maga, explodiu um bandido no beco", "origin": "loc_vila", "about": [PC]}],
            "memory": {"episodic": "Ana derruba o bandido com uma lança de água", "persistent": [], "resolve_persistent": [],
                       "chronicle": None},
            "time": {"advance_minutes": 1},
            "menu": {"options": ["Amarrar o bandido", "Interrogar", "Chamar a guarda", "Deixá-lo fugir", "Revistar"],
                     "free": "6. Outra ação (descreva)"},
            "mentions": [PC, "npc_bandido", "npc_carla", "npc_bruno"],
            "narrative": "A água se fecha numa lança e acerta o peito do bandido.\n" + hit["line"] + "\n" + dmg["line"],
        })
        c.write_now(rel, turn)
        res = apply_turn(c, tid)
        self.assertEqual(len(res["assigned"]["events"]), 1)

        # --- fechar o terminal e reabrir: tudo vem do disco
        c = self.reopen()
        self.assertEqual(c.character("npc_bandido")["stats"]["hp"]["current"], 1)
        self.assertEqual(c.character(PC)["stats"]["mana"]["current"], 100 - cost)
        self.assertEqual(c.load("world/encounter.json")["log"], ["R1: Ana acerta a lança de água (11)"])
        applied = c.load(rel)
        self.assertEqual([r["source"] for r in applied["rolls"]], ["engine", "engine"])
        log = dice_mod.read_log(c.root)
        self.assertEqual([log[r["log_id"]]["dice"] for r in applied["rolls"]], [[15], [5, 6]])
        for witness in ("npc_carla", "npc_bruno"):
            self.assertIn("A lança de água de Ana derruba o bandido", [i["belief"] for i in knowledge_of(c, witness)])
        self.assertNotIn("A lança de água de Ana derruba o bandido", [i["belief"] for i in knowledge_of(c, "npc_davi")])
        recap = memory.recap_text(memory.recap(c))
        self.assertIn("1. Amarrar o bandido", recap)
        self.assertIn("mana 85/100", recap)

        # --- continuar depois de reabrir: encerrar o combate
        self.play(c, intent={"type": "combat.end", "targets": ["npc_bandido"]}, state_changes=[
            op("rules", "set", BANDIT, "status", "captive"),
            op("world", "set", "world/encounter.json", "active", False)],
            npc_decisions=[{"npc": "npc_carla", "decision": "leva o bandido à cadeia da guarda", "uses_knowledge": [],
                            "perceived": [res["assigned"]["events"][0]], "initiative": True}])
        c = self.reopen()
        self.assertEqual(c.character("npc_bandido")["status"], "captive")
        self.assertFalse(c.load("world/encounter.json")["active"])

    def test_narrating_a_death_without_applying_it_changes_nothing(self):
        self.play(narrative="Bruno cai morto.", memory={"episodic": "cena tensa"})
        self.assertEqual(self.char("npc_bruno")["status"], "alive")


if __name__ == "__main__":
    unittest.main()
