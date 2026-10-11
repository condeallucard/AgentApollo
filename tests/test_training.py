"""Relógio de treino (rules/progression.json#training_clock; dev/playtest/bench_escala.py P4).

Um teste por semana: d20 + mod (espada: maior de FOR/AGI; magia: INT) + bônus do rank contra CD 10 fixa; a
folga enche o relógio (falha desconta, piso 0) e o marco fecha em 50·(n+1)². O marco vira +1 atributo ou
técnica com origem 'treino:<arte>', e o gasto baixa os pendentes no mesmo turno. O apply refaz a conta pelos
dados anexados: relógio que não bate com o dado, ou gasto sem marco pendente, é recusado.
"""

from __future__ import annotations

import itertools
import unittest

from support import PC, SandboxCase, op

from engine import checks
from engine.apply import ValidationFailed, apply_turn
from engine.errors import EngineError

PCF = f"entities/characters/{PC}.json"
CLOCK = "training.agua.clock"
TECH = {"name": "Lança d'Água Dupla", "rank": "intermediario", "effect": "duas lanças no mesmo gesto", "source": "treino:agua",
        "mechanics": {"advantage": {"when": "alvo que só defende de um lado", "counter": "barreira que cobre os dois flancos"}}}


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


class TrainingClockTest(SandboxCase):
    def train(self, weeks, *dice):
        tid = self.propose(intent={"type": "training.art"})
        res = checks.run_train(self.reopen(), PC, "agua", weeks, turn=tid, rng=scripted(*dice))
        return tid, res

    def test_slack_fills_the_clock_and_closes_a_milestone(self):
        """Ana INT 14 (+2) e água intermediário (+2): d20 20 dá folga 14 por semana; o 1º marco fecha em 50 (4ª semana)."""
        tid, res = self.train(4, 20)
        self.assertEqual(res["clock"], {"progress": 0, "marcos": 1, "pendentes": 1})
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char()["training"]["agua"]["clock"], {"progress": 0, "marcos": 1, "pendentes": 1})
        tid, res = self.train(14, 20)  # o 2º custa 200: 14 semanas dão 196
        self.assertEqual(res["clock"], {"progress": 196, "marcos": 1, "pendentes": 1})
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_failure_discounts_with_floor_zero(self):
        tid, res = self.train(3, 20, 1, 1)  # +14, −5, −5 → 4
        self.assertEqual(res["clock"]["progress"], 4)
        tid, res = self.train(2, 1)
        self.assertEqual(res["clock"]["progress"], 0)

    def test_long_skips_roll_in_blocks_and_need_a_turn(self):
        tid, res = self.train(130, 10)
        self.assertEqual([len(r["dice"]) for r in res["rolls"]], [100, 30])  # dice.roll aceita até 100 dados
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        with self.assertRaises(EngineError):
            checks.run_train(self.reopen(), PC, "agua", 4)  # sem turno, rolar seria escolher o dado
        with self.assertRaises(EngineError):
            checks.run_train(self.reopen(), PC, "culinaria", 4, turn=tid)

    def test_clock_only_moves_by_the_dice(self):
        self.assert_refused("TRAINING_CLOCK", state_changes=[op("rules", "set", PCF, CLOCK, {"progress": 0, "marcos": 3, "pendentes": 3})])

    def test_milestone_spend_lowers_pending_and_needs_one(self):
        tid, _ = self.train(4, 20)
        apply_turn(self.reopen(), tid)
        spend = op("rules", "append", PCF, "abilities.techniques", TECH)
        self.assert_refused("TRAINING_CLOCK", state_changes=[spend])  # gastou sem baixar o pendente
        self.play(state_changes=[spend, op("rules", "inc", PCF, f"{CLOCK}.pendentes", -1, reason="treino:agua")])
        self.assertEqual(self.char()["training"]["agua"]["clock"]["pendentes"], 0)
        self.assert_refused("TRAINING_SPEND", state_changes=[op("rules", "inc", PCF, "stats.attributes.INT", 1, reason="treino:agua"),
                                                             op("rules", "inc", PCF, f"{CLOCK}.pendentes", -1, reason="treino:agua")])


if __name__ == "__main__":
    unittest.main()
