"""O Grande Sábio aprende tudo (plano Tensura §1; decisão do autor 2026-11-11). A regra é do sistema, opt-in da ficha:

- learns_resistance: o tipo de dano que fere o portador fica em traits[].resisted e fere à metade dali em diante;
  a Anulação só no Festival (rules/combat.json#outside_powers.learns_resistance).
- copies_on_sight: a cópia do copies_on_touch pela análise, só de quem o portador viu (COPY_UNSEEN).
- o 📖 do portador da dádiva viva manda aprender na hora (heritage com anchor), não treinar pelo grimório.
"""

from __future__ import annotations

import itertools
import json
import unittest

from support import PC, SandboxCase, character, create, op

from engine import combat, grimoire

RIM, RUI = "npc_rimuru_t", "npc_rui_t"
F = lambda cid: f"entities/characters/{cid}.json"  # noqa: E731
SABIO = {"id": "sabio", "kind": "dom", "name": "Sábio", "passive": True, "effect": "analisa o que vê e o que o fere",
         "mechanics": {"learns_resistance": True, "copies_on_sight": True}}
ENCOUNTER = {"active": True, "round": 1, "order": [RUI, RIM],
             "participants": [{"id": RUI, "side": "rival", "initiative": 10}, {"id": RIM, "side": "grupo", "initiative": 5}]}


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: min(sides, next(it))


class LearnsTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        rim = character(RIM, name="Rimuru", hp=400, attrs={"AGI": 10}, traits=[json.loads(json.dumps(SABIO))])
        rim["stats"]["ac"] = 10  # a conta da AGI 10 (a ficha nova do MT nasce nela, leva 287)
        rui = character(RUI, name="Rui", hp=200, attrs={"FOR": 18}, sword_rank="rei",
                        carried=[{"id": "item_espada_rui", "name": "espada", "qty": 1, "weight_kg": 1, "value_copper": 100,
                                  "tags": ["arma"], "weapon": "espada"}])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("world", F(RIM), rim), create("world", F(RUI), rui)])
        self.play(intent={"type": "combat.start"}, state_changes=[create("world", "world/encounter.json", ENCOUNTER)])

    def strike(self):
        from engine.apply import apply_turn

        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), RUI, RIM, weapon="espada", turn=tid, rng=scripted(15, 6))
        apply_turn(self.reopen(), tid)
        return res

    def resisted(self):
        return next(t for t in self.char(RIM)["abilities"]["traits"] if t["id"] == "sabio").get("resisted")

    def test_the_cut_that_hurt_is_halved_after(self):
        first = self.strike()
        self.assertEqual([r["type"] for r in self.resisted()], ["corte"])
        self.assertIn("resistência a corte", first["line"])
        second = self.strike()
        self.assertEqual(second["taken"], first["taken"] // 2)
        self.assertIn("resistencia a corte", second["line"])

    def test_resistance_by_hand_needs_list_wound_and_festival(self):
        path = "abilities.traits[id=sabio].resisted"
        self.assert_refused("RESIST_TYPE", state_changes=[op("rules", "set", F(RIM), path, [{"type": "luz", "stage": "resistencia"}])])
        self.assert_refused("RESIST_UNSEEN", state_changes=[op("rules", "set", F(RIM), path, [{"type": "veneno", "stage": "resistencia"}])])
        self.assert_refused("RESIST_STAGE", state_changes=[op("rules", "set", F(RIM), path, [{"type": "veneno", "stage": "anulacao"}]),
                                                           op("rules", "inc", F(RIM), "stats.hp.current", -3, reason="veneno")])
        self.play(state_changes=[op("rules", "set", F(RIM), path, [{"type": "veneno", "stage": "resistencia"}]),
                                 op("rules", "inc", F(RIM), "stats.hp.current", -3, reason="veneno")])

    def test_copy_by_sight_only_from_who_he_saw(self):
        copy = op("rules", "set", F(RIM), "abilities.sword", {"school": None, "rank": "rei"}, reason=f"copia:{RUI}")
        self.assert_refused("COPY_UNSEEN", state_changes=[copy])
        self.play(knowledge_changes=[{"holder": RIM, "item": {"belief": "Rui luta com espada", "about": [RUI], "source": "deduced"}}])
        self.assert_refused("COPY_ABOVE", state_changes=[
            op("rules", "set", F(RIM), "abilities.sword", {"school": None, "rank": "deus"}, reason=f"copia:{RUI}")])
        self.play(state_changes=[copy])


class GiftHintTest(SandboxCase):
    def test_gift_bearer_learns_now_not_by_training(self):
        """O 📖 mandava o portador da dádiva ao grimório e ao treino (plano Tensura §1, primeiro furo)."""
        trait = {"id": "dom", "kind": "supreme", "name": "Dom Vivo", "effect": "analisa tudo", "mechanics": {"memorize_on_sight": True}}
        patron = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w", "presence": "presente",
                  "counterpart": "graca_livre", "intervention": "i", "gift": "dom"}
        self.play(intent={"type": "creation.patron"},
                  config={"origin": "reincarnated_with_patron", "background": {"previous_life": "x", "profile": "generalista",
                                                                              "domains": ["tudo"]},
                          "patron": patron, "supreme_gifts": ["dom"]},
                  state_changes=[create("gm", F("npc_patrono"), character("npc_patrono", location="loc_mundo_seis_faces")),
                                 op("rules", "set", F(PC), "profile.origin", "reincarnated"),
                                 op("rules", "append", F(PC), "abilities.traits", trait)])
        line = grimoire.hint(self.reopen(), {"rolls": [{"actor": "npc_bruno", "dc": 10}]}, [PC])[0]
        self.assertIn("anchor: dom", line)
        self.assertNotIn("abilities.grimoire", line)


if __name__ == "__main__":
    unittest.main()
