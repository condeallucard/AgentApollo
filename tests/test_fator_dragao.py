"""O Fator Dragão, estágio 1 (plano Tensura §5; decisão do autor 2026-11-11). A regra é do sistema, opt-in da ficha:

- from_analysis: traço novo com source analise:<x> só de quem analisa (copies_on_sight) e do que ele carrega ou viu (FACTOR_UNSEEN);
- form: a CA e o deslocamento do mechanics.form valem só com a condição forma do traço (FORM_NO_TRAIT)
  (rules/combat.json#outside_powers.form e from_analysis).
"""

from __future__ import annotations

import itertools
import json
import unittest

from support import PC, SandboxCase, character, create, op

from engine import combat
from engine import rules as R

RIM, RUI = "npc_rimuru_f", "npc_rui_f"
F = lambda cid: f"entities/characters/{cid}.json"  # noqa: E731
SABIO = {"id": "sabio", "kind": "dom", "name": "Sábio", "passive": True, "effect": "analisa", "mechanics": {"copies_on_sight": True}}
CARCASS = {"id": "item_carcaca", "name": "Carcaça do dragão (no Estômago)", "qty": 1, "weight_kg": 0, "value_copper": 0}
FATOR = {"id": "fator", "kind": "supreme", "name": "Fator Dragão", "source": "analise:item_carcaca", "stage": 1,
         "effect": "o corpo dracônico quando quer: escamas e asas",
         "mechanics": {"form": {"name": "corpo dracônico", "ac": 4, "speed_band": 1}}}
FORM = {"id": "forma", "source": "forma:fator"}


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: min(sides, next(it))


class AnalysisTest(SandboxCase):
    def test_factor_only_from_what_the_analyst_holds(self):
        add = op("rules", "append", F(PC), "abilities.traits", json.loads(json.dumps(FATOR)))
        self.play(state_changes=[op("rules", "append", F(PC), "inventory.carried", dict(CARCASS))])
        self.assert_refused("FACTOR_UNSEEN", state_changes=[add])  # sem quem analisa
        self.play(state_changes=[op("rules", "append", F(PC), "abilities.traits", dict(SABIO))])
        self.assert_refused("FACTOR_UNSEEN", state_changes=[op("rules", "append", F(PC), "abilities.traits",
                                                               {**FATOR, "source": "analise:item_que_nao_tem"})])
        self.play(state_changes=[add])

    def test_form_needs_the_trait_and_moves_only_in_form(self):
        self.play(state_changes=[op("rules", "append", F(PC), "inventory.carried", dict(CARCASS)),
                                 op("rules", "append", F(PC), "abilities.traits", dict(SABIO)),
                                 op("rules", "append", F(PC), "abilities.traits", json.loads(json.dumps(FATOR)))])
        self.assert_refused("FORM_NO_TRAIT", state_changes=[op("rules", "append", F(PC), "conditions", {"id": "forma", "source": "forma:sabio"})])
        before = R.speed(self.u, self.char())
        self.play(state_changes=[op("rules", "append", F(PC), "conditions", dict(FORM))])
        self.assertEqual(R.form_of(self.u, self.char())[1].get("ac"), 4)
        self.assertNotEqual(R.speed(self.u, self.char()), before)
        self.assertIn("corpo dracônico", R.speed(self.u, self.char()) or "")


class FormArmorTest(SandboxCase):
    def test_scales_add_ac_only_in_form(self):
        from engine.apply import apply_turn

        rim = character(RIM, name="Rimuru", hp=400, carried=[dict(CARCASS)], traits=[dict(SABIO), json.loads(json.dumps(FATOR))])
        rim["stats"]["ac"] = 10  # a conta da AGI 10 (a ficha nova do MT nasce nela, leva 287)
        rui = character(RUI, name="Rui", hp=200, attrs={"FOR": 18}, sword_rank="rei",
                        carried=[{"id": "item_espada_rui", "name": "espada", "qty": 1, "weight_kg": 1, "value_copper": 100,
                                  "tags": ["arma"], "weapon": "espada"}])
        enc = {"active": True, "round": 1, "order": [RUI, RIM],
               "participants": [{"id": RUI, "side": "rival", "initiative": 10}, {"id": RIM, "side": "grupo", "initiative": 5}]}
        self.play(intent={"type": "creation.npc"}, state_changes=[create("world", F(RIM), rim), create("world", F(RUI), rui)])
        self.play(intent={"type": "combat.start"}, state_changes=[create("world", "world/encounter.json", enc)])
        tid = self.propose(intent={"type": "combat.attack"})
        plain = combat.run_attack(self.reopen(), RUI, RIM, weapon="espada", turn=tid, rng=scripted(15, 6))
        apply_turn(self.reopen(), tid)
        self.assertNotIn("corpo dracônico", plain["line"])
        self.play(state_changes=[op("rules", "append", F(RIM), "conditions", dict(FORM))])
        tid = self.propose(intent={"type": "combat.attack"})
        scaled = combat.run_attack(self.reopen(), RUI, RIM, weapon="espada", turn=tid, rng=scripted(15, 6))
        self.assertIn("corpo dracônico, CA +4", scaled["line"])


if __name__ == "__main__":
    unittest.main()
