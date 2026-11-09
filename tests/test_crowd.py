"""Resposta de multidão na escala da população (rules/social.json#recruitment_call; decisão do autor, 2026-11-09).

Achado dante T000246, T000251: o Mestre rolou 1d6 e 1d6-2 para quantos de Freixo (2.100) viravam Quincy, e o próprio dado
impedia passar de 6. O engine crowd dá os adultos do lugar × (o % do pedido + 1d10% de incentivo + o CAR de quem chama), e o
roll cujo --why cita o lugar e cujo teto fica abaixo de 1% dos adultos é recusado (CROWD_SCALE)."""

from __future__ import annotations

import unittest

from support import SandboxCase, create

from engine import checks
from engine.errors import EngineError


class CrowdTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[
            create("world", "world/locations/loc_freixo.json", {"id": "loc_freixo", "name": "Freixo", "kind": "vila",
                                                                "parent": "loc_roa", "population": 2100, "size": "vila_grande"})])

    def test_crowd_answers_in_the_scale_of_the_place(self):
        c = self.reopen()
        res = checks.run_crowd(c, "loc_freixo", "comum")  # o PC de teste tem CAR efetivo 12: +1%
        self.assertEqual((res["adults"], res["pct"], res["count"]), (1260, 11, 138))
        self.assertEqual(checks.run_crowd(c, "loc_freixo", "comum", reach="centenas")["pool"], 1000)
        res = checks.run_crowd(c, "loc_freixo", "comum", incentive="o vinho do Rei", rng=lambda sides: 7)
        self.assertEqual((res["pct"], res["count"]), (18, 226))
        self.assertIn("🎲 1d10", res["line"])
        with self.assertRaises(EngineError) as ctx:
            checks.run_crowd(c, "loc_mata", "comum")
        self.assertEqual(ctx.exception.code, "CROWD_NO_POPULATION")

    def test_tiny_die_for_a_crowd_is_refused(self):
        c = self.reopen()
        with self.assertRaises(EngineError) as ctx:
            checks.run_roll(c, "1d6", why="quantos adultos de Freixo se levantam")
        self.assertEqual(ctx.exception.code, "CROWD_SCALE")
        checks.run_roll(c, "3d10+10", why="% dos adultos de Freixo que se levantam")  # teto 40 ≥ 12,6
        checks.run_roll(c, "1d4", why="quantos lobos na mata")  # sem lugar com população


if __name__ == "__main__":
    unittest.main()
