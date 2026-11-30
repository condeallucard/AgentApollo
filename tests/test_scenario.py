"""Cenário de ponta a ponta pelo protocolo de turno (gm/turn.md, gm/combat.md).

1 interpretar → 2 consultar → 3 resolver (dados do engine) → 4 atualizar
(apply) → 5 registrar (eventos, conhecimento, memória) → 6 narrar; depois
fechar o terminal, reabrir com uma instância nova e continuar.
"""

from __future__ import annotations

import itertools
import json
import unittest
from unittest import mock

from support import BODY, CHEST, PC, SandboxCase, character, create, op

from engine import checks, memory
from engine import dice as dice_mod
from engine import rules as R
from engine import turns
from engine.apply import ValidationFailed, apply_turn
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


class AllChecksOn:
    """Revisão da leva 129 (P2): a SandboxCase desliga quatro travas por padrão; aqui todas ligadas, no fluxo real."""
    strict_rolls = review_wants = review_bonds = roll_temperament = True


class CombatAllChecksTest(AllChecksOn, CombatScenarioTest):
    """O combate e a retomada de ponta a ponta, sem nenhuma trava desligada."""


class BuilderAllChecksTest(AllChecksOn, SandboxCase):
    def turn(self, text, kind, pieces, rng=None):
        """turn new → turn add → apply, como o Mestre faz; o rng fixa o dado do temperamento."""
        with mock.patch.object(dice_mod, "default_rng", rng or scripted(1)):
            tid, _ = turns.new_turn(self.reopen(), text, kind)
            turns.add_pieces(self.reopen(), pieces)
        return apply_turn(self.reopen(), tid)

    def test_consult_new_npc_decision_and_bond_through_the_builder(self):
        c = self.reopen()
        pc = c.character(PC)
        pc["profile"].update(sex="m", desire={"attracted_to": ["f"], "taste": "ruivas"})
        c.write_now(PCF, pc)  # o PC que deseja: a NPC nova rola o temperamento
        # consulta: o dado sem a linha 🎲 e a decisão sem conferir o que o NPC quer são recusados no lote
        with mock.patch("engine.dice.default_rng", lambda sides: sides):  # o interesse do Bruno no dado máximo: nem nota (era 1 em 4)
            tid, _ = turns.new_turn(self.reopen(), "procuro com o Bruno o rastro do lobo", "social.talk")
        roll = checks.run_roll(self.reopen(), "1d20", turn=tid, rng=scripted(12), purpose="Bruno lembra?")
        c, t = self.reopen(), self.reopen().load(f"turns/{tid}.json")  # o 💞/🌹 que o turn new rolou: o turn add os imprime
        said = "Bruno coça a barba.\n" + "\n".join([roll["line"]] + turns.interest_lines(c, t) + turns.temperament_lines(c, t))
        dec = 'npc npc_bruno "conta do lobo na mata"'
        for pieces, code in ((["set narrative 'Bruno coça a barba.'"], "ROLLS_UNSHOWN"), ([dec], "NPC_WANTS_UNCHECKED")):
            with self.assertRaises(ValidationFailed) as ctx:
                turns.add_pieces(self.reopen(), pieces + ([["set", "narrative", said]] if code != "ROLLS_UNSHOWN" else []))
            self.assertIn(code, ctx.exception.report.codes())
        turns.add_pieces(self.reopen(), [dec + " --checked", ["set", "narrative", said]])
        apply_turn(self.reopen(), tid)
        # NPC nova pelo montador: o dado dá o temperamento e a guarda
        gerda = character("npc_gerda", name="Gerda")
        gerda["profile"].update(body=BODY, chest=dict(CHEST))
        self.turn("", "creation.npc", [["op", "create", "npc_gerda", json.dumps(gerda)]], rng=(lambda it: lambda sides: 1 if sides == 3 else it(sides))(scripted(4, 70)))  # o 1d3 da quantidade dá 1 (leva 242)
        prof = self.reopen().character("npc_gerda")["profile"]
        self.assertEqual((prof["temperament"], prof["guard"]), (["exibicionista"], "timida"))
        # vínculo: cenas novas com Bruno até a revisão ser cobrada, e a revisão pelo montador
        for loc in ("loc_mata", "loc_fittoa", "loc_roa", "loc_ars", "loc_vila") * 2:
            tid = self.propose(scene={"location": loc, "present": [PC, "npc_bruno"]})
            try:
                apply_turn(self.reopen(), tid)
            except ValidationFailed as e:
                self.assertEqual(e.report.codes(), ["BOND_STALE"])
                turns.discard_turn(self.reopen(), tid)
                break
        else:
            self.fail("o vínculo nunca pediu revisão")
        why = "fica: só trabalho junto"
        self.turn("sigo com Bruno", "social.talk", [
            ["op", "append", "relationships/npc_bruno.json", f"edges[to={PC}].history",
             json.dumps({"turn": "T", "change": 0, "why": why}), "--by", "npc:npc_bruno"],
            ["set", "narrative", "Bruno anda ao lado, calado."]])
        c = self.reopen()  # a retomada lê tudo do disco
        edge = next(e for e in c.load("relationships/npc_bruno.json")["edges"] if e["to"] == PC)
        self.assertEqual(edge["history"][-1]["why"], why)
        self.assertIn("Bruno anda ao lado", memory.recap_text(memory.recap(c)))


if __name__ == "__main__":
    unittest.main()
