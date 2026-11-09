"""Build overpower da sessão zero (lacunas 22–33, decisões do autor de 2026-10-17).

Escola própria na ficha com o teto do catálogo (rules/swordsmanship.json#own_school);
arma no inventário ou conjurada por traço (rules/combat.json#weapon_carried); aparar pela disciplina por traço
(rules/combat.json#defense.parry_with); bônus de CA de visão não soma (rules/attributes.json#derived.ac); o patrono só
o PC vê, e mostrá-lo é marco a pedido do jogador (rules/origins.json#patron.visibility); estágio de bênção sobe só com
a recompensa 'Bênção que cresce' (rules/rewards.json#categories.bencao_melhoria).
"""

from __future__ import annotations

import itertools
import unittest

from support import PC, SandboxCase, character, create, op

from engine import checks, combat
from engine.errors import EngineError
from engine.validate import validate_campaign

PCF = f"entities/characters/{PC}.json"
SWORD = {"id": "item_espada", "name": "Espada longa", "qty": 1, "weight_kg": 1.5, "value_copper": 800, "weapon": "espada"}


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


def codes(c) -> list[str]:
    rep = validate_campaign(c)
    return [e["code"] for e in rep.errors] + [w["code"] for w in rep.warnings]


class OwnSchoolTest(SandboxCase):
    def test_own_school_mechanics_live_on_the_sheet_under_the_catalog_ceiling(self):
        mine = {"school": "escola_do_rei", "rank": "intermediario", "mechanics": {"ac": 2, "initiative": 2, "unarmed_as_weapon": True}}
        self.assert_refused("SCHOOL_MECHANICS", state_changes=[op("rules", "set", PCF, "abilities.sword",
                                                                  dict(mine, mechanics={"ac": 3}))])  # passa do maior (Deus-Água +2)
        self.assert_refused("SCHOOL_MECHANICS", state_changes=[op("rules", "set", PCF, "abilities.sword",
                                                                  dict(mine, mechanics={"voa": True}))])  # fora do vocabulário
        self.assert_refused("SCHOOL_MECHANICS", state_changes=[op("rules", "set", PCF, "abilities.sword",
                                                                  dict(mine, school="deus_agua"))])  # escola do mundo: a do catálogo
        self.play(state_changes=[op("rules", "set", PCF, "abilities.sword", mine), op("rules", "set", PCF, "stats.ac", 12)])
        self.assertEqual(checks._school(self.reopen().universe, self.char())[1]["initiative"], 2)
        self.assertNotIn("AC_UNSOURCED", codes(self.reopen()))  # 10 + AGI 0 + escola 2


class WeaponCarriedTest(SandboxCase):
    def test_weapon_must_be_carried_or_conjured(self):
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("world", "entities/characters/npc_alvo.json", character("npc_alvo", name="Alvo", hp=40))])
        with self.assertRaises(EngineError) as ctx:
            combat.run_attack(self.reopen(), PC, "npc_alvo", weapon="espada", rng=scripted(15, 4))
        self.assertEqual(ctx.exception.code, "WEAPON_NOT_CARRIED")
        combat.run_attack(self.reopen(), PC, "npc_alvo", weapon="desarmado", rng=scripted(15))  # o corpo sempre está
        combat.run_attack(self.reopen(), PC, "npc_alvo", weapon="improvisada", rng=scripted(15, 2))
        self.play(state_changes=[op("rules", "append", PCF, "abilities.traits",
                                    {"id": "espada_de_mana", "name": "Espada de Mana", "mechanics": {"conjured_weapon": "espada"}})])
        res = combat.run_attack(self.reopen(), PC, "npc_alvo", weapon="espada", rng=scripted(15, 4))
        self.assertIn("conjurada pelo traço espada_de_mana", res["line"])
        self.play(state_changes=[op("rules", "set", PCF, "abilities.traits", []), op("gm", "append", PCF, "inventory.carried", SWORD)])
        combat.run_attack(self.reopen(), PC, "npc_alvo", weapon="espada", rng=scripted(15, 4))


class ParryWithTest(SandboxCase):
    def test_trait_parries_with_a_discipline_rank(self):
        self.play(state_changes=[op("rules", "append", "entities/characters/npc_bruno.json", "inventory.carried", SWORD)])
        with self.assertRaises(EngineError) as ctx:
            combat.run_attack(self.reopen(), "npc_bruno", PC, weapon="espada", apara=True, rng=scripted(15, 16))
        self.assertEqual(ctx.exception.code, "PARRY_NO_SWORD")
        self.play(state_changes=[op("rules", "append", PCF, "abilities.traits",
                                    {"id": "palma", "name": "Palma da Barreira", "mechanics": {"parry_with": "agua"}})])
        res = combat.run_attack(self.reopen(), "npc_bruno", PC, weapon="espada", apara=True, rng=scripted(15, 16))
        self.assertTrue(res["defended"])  # agua = intermediario no lugar do rank de espada
        self.assertIn("traço palma", res["line"])


class VisionAcTest(SandboxCase):
    def test_seeing_the_blow_does_not_stack(self):
        eyes = [{"id": "olho_a", "name": "Olho A", "mechanics": {"ac_max": 5}}, {"id": "olho_b", "name": "Olho B", "mechanics": {"ac_max": 5}}]
        self.play(state_changes=[op("rules", "set", PCF, "abilities.traits", eyes), op("rules", "set", PCF, "stats.ac", 20)])
        self.assertIn("AC_UNSOURCED", codes(self.reopen()))  # 10 + 5 (o maior), não 10 + 10
        self.play(state_changes=[op("rules", "set", PCF, "stats.ac", 15)])
        self.assertNotIn("AC_UNSOURCED", codes(self.reopen()))


PATRON = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w",
          "presence": "presente", "counterpart": "graca_livre", "intervention": "i"}
BG = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}


class PatronHiddenTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": BG, "patron": PATRON},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json", character("npc_patrono", location="loc_mundo_seis_faces")),
                                 op("rules", "set", PCF, "profile.origin", "reincarnated")])

    def seen_by_bruno(self) -> dict:
        return {"type": "social", "summary": "P conversa com Ana no pátio", "actors": ["npc_patrono", PC], "location": "loc_vila",
                "witnesses": ["npc_bruno"], "importance": 4}

    def test_only_the_pc_sees_the_patron_until_the_player_shows_him(self):
        self.assert_refused("PATRON_HIDDEN", events=[self.seen_by_bruno()])
        self.play(events=[dict(self.seen_by_bruno(), actors=[PC], summary="Ana fala sozinha no pátio")])  # quem age é só ela
        self.assert_refused("PATRON_REVEAL", intent={"type": "meta.config"},
                            config={"patron": dict(PATRON, revealed_to=[{"id": "npc_bruno"}])})  # sem o marco
        self.play(intent={"type": "meta.config"},
                  config={"patron": dict(PATRON, revealed_to=[{"id": "npc_bruno", "marco": "medio:Ana mostra P a Bruno, a pedido do jogador"}])})
        self.play(events=[self.seen_by_bruno()])


class BlessingStageTest(SandboxCase):
    def test_stage_rises_only_with_the_blessing_that_grows(self):
        from test_rewards import FEAT  # feito C da represa

        patron_cfg = {"origin": "reincarnated_with_patron", "background": BG, "patron": PATRON}
        self.play(intent={"type": "creation.patron"}, config=patron_cfg,
                  state_changes=[create("gm", "entities/characters/npc_patrono.json", character("npc_patrono", location="loc_mundo_seis_faces")),
                                 op("rules", "set", PCF, "profile.origin", "reincarnated"),
                                 op("rules", "set", PCF, "abilities.traits", [{"id": "olhos_do_pai", "name": "Olhos do Pai", "stage": 1, "narrative_only": True}])])
        grown = [op("rules", "set", PCF, "abilities.traits", [{"id": "olhos_do_pai", "name": "Olhos do Pai", "stage": 2, "narrative_only": True}])]
        self.assert_refused("BLESSING_STAGE", state_changes=grown)
        fid = self.play(intent={"type": "meta.ledger"}, events=[dict(FEAT, feat_rank="A")])["assigned"]["events"][0]  # recado nº 39 E
        reward = {"type": "social", "summary": "P aprofunda os Olhos do Pai", "actors": ["npc_patrono", PC], "location": "loc_vila",
                  "reward_of": fid, "reward": {"category": "bencao_melhoria", "rank": "A", "item": "olhos_do_pai",
                                               "uso_hoje": "vê o golpe vindo de mais longe na próxima luta"}}
        self.play(events=[reward], state_changes=grown)
        self.assertEqual(self.char()["abilities"]["traits"][0]["stage"], 2)


if __name__ == "__main__":
    unittest.main()
