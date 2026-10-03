"""Regras × JSON: o engine lê os números das tabelas do universo.

Âncoras do Sistema Mestre (SM) conferidas aqui: modificador (SM §6),
bônus de ataque e custo de mana por rank (SM §18, §34), CD de ameaça e
social (SM §35), resolução por escala (SM §34), rank de quest (SM §21),
maturação da mana (SM §18), preço sem o PC (SM §24, Justiça Absoluta).
"""

from __future__ import annotations

import inspect
import itertools
import unittest

from support import PC, SandboxCase

from engine import checks
from engine import dice as dice_mod
from engine import rules as R
from engine.errors import EngineError


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


class TablesTest(SandboxCase):
    with_campaign = False

    def test_modifier_formula(self):
        for value, mod in ((10, 0), (11, 0), (8, -1), (15, 2), (3, -4), (20, 5)):
            self.assertEqual(R.modifier(self.u, value), mod, value)

    def test_rank_anchors(self):
        self.assertEqual(R.attack_bonus(self.u, "santo"), 6)
        self.assertEqual(R.attack_bonus(self.u, "iniciante"), 1)
        self.assertEqual(R.attack_bonus(self.u, "deus"), "narrative")
        self.assertEqual(R.mana_cost(self.u, "rei"), 250)
        self.assertEqual(R.mana_cost(self.u, "santo", overcharge=2), 200)
        self.assertEqual(self.u.maturation_age(), 12)
        self.assertEqual(self.u.content_adult_age(), 18)

    def test_threat_and_social_dc(self):
        self.assertEqual(R.threat_dc(self.u, "C"), 15)
        self.assertEqual(R.threat_dc(self.u, "D", boss=True), 15)
        with self.assertRaises(EngineError):
            R.threat_dc(self.u, "F", boss=True)  # ameaça F não tem chefe
        self.assertEqual(R.social_dc(self.u, "profissional"), 13)
        self.assertEqual(R.social_dc(self.u, "profissional", 14), 14)
        with self.assertRaises(EngineError) as ctx:
            R.social_dc(self.u, "profissional", 16)
        self.assertEqual(ctx.exception.code, "DC_OUT_OF_RANGE")

    def test_degrees_of_success(self):
        self.assertEqual(R.degree(self.u, 25, 15), "critical_success")
        self.assertEqual(R.degree(self.u, 15, 15), "success")
        self.assertEqual(R.degree(self.u, 14, 15), "failure")
        self.assertEqual(R.degree(self.u, 5, 15), "critical_failure")
        self.assertEqual(R.degree(self.u, 14, 15, natural=20), "success")
        self.assertEqual(R.degree(self.u, 16, 15, natural=1), "failure")

    def test_scale_resolution(self):
        self.assertEqual(R.scale_resolution(self.u, "santo", "iniciante"), "auto_success")
        self.assertEqual(R.scale_resolution(self.u, "avancado", "intermediario"), "advantage")
        self.assertEqual(R.scale_resolution(self.u, "avancado", "avancado"), "normal")
        self.assertEqual(R.scale_resolution(self.u, "intermediario", "rei"), "disadvantage")
        self.assertEqual(R.guild_rank_as_rank(self.u, "A"), "santo")

    def test_quest_rank_limit(self):
        self.assertTrue(R.can_accept_quest(self.u, "E", "D"))
        self.assertTrue(R.can_accept_quest(self.u, "E", "F"))
        self.assertFalse(R.can_accept_quest(self.u, "E", "C"))
        self.assertTrue(R.can_accept_quest(self.u, None, "E"))  # sem placa = F

    def test_price_never_depends_on_the_pc(self):
        params = set(inspect.signature(R.price).parameters)
        self.assertEqual(params, {"u", "item", "region_kinds", "conditions"})
        self.assertEqual(R.price(self.u, "refeicao_taberna"), 8)
        self.assertEqual(R.price(self.u, "refeicao_taberna", ["continente_demonio"]), 12)
        self.assertEqual(R.price(self.u, "refeicao_taberna", ["porto"]), 8)  # porto só mexe em peixe/importados
        storm = {"price_modifiers": {"comida": 2.0}}
        self.assertEqual(R.price(self.u, "refeicao_taberna", [], [storm]), 16)
        with self.assertRaises(EngineError):
            R.price(self.u, "item_inventado")

    def test_every_priced_item_has_a_category(self):
        for item, entry in self.u.rules("economy")["items"].items():
            if "base" in entry:
                self.assertTrue(entry.get("category"), f"{item} sem category: modificador regional nunca se aplicaria")

    def test_carry_capacity(self):
        self.assertEqual(R.carry_capacity_kg(self.u, 10), 70.0)

    def test_romance_eligibility(self):
        human = {"profile": {"race": "race_humano"}}
        migurd = {"profile": {"race": "race_migurd"}}
        self.assertTrue(R.romance_eligible(self.u, human, 18)[0])
        self.assertFalse(R.romance_eligible(self.u, human, 17)[0])
        self.assertFalse(R.romance_eligible(self.u, human, None)[0])
        self.assertFalse(R.romance_eligible(self.u, migurd, 40)[0])
        self.assertFalse(R.romance_eligible(self.u, {"profile": {"race": "race_humano", "physically_adult": False}}, 30)[0])


class DiceTest(SandboxCase):
    with_campaign = False

    def test_parse_and_limits(self):
        self.assertEqual(dice_mod.parse("2d6+3"), (2, 6, 3))
        self.assertEqual(dice_mod.parse("d20-1"), (1, 20, -1))
        for bad in ("d1", "0d6", "abc", "101d6", "1d"):
            with self.assertRaises(EngineError, msg=bad):
                dice_mod.parse(bad)

    def test_roll_with_scripted_rng(self):
        res = dice_mod.roll("2d6+1", rng=scripted(4, 5))
        self.assertEqual((res["dice"], res["total"], res["natural"]), ([4, 5], 10, None))
        adv = dice_mod.roll("1d20", mode="adv", rng=scripted(3, 17))
        dis = dice_mod.roll("1d20", mode="dis", rng=scripted(3, 17))
        self.assertEqual((adv["kept"], dis["kept"]), (17, 3))
        self.assertEqual(adv["natural"], 17)
        with self.assertRaises(EngineError):
            dice_mod.roll("2d6", mode="adv")

    def test_default_rng_stays_in_range(self):
        values = {dice_mod.roll("1d6")["total"] for _ in range(300)}
        self.assertTrue(values <= set(range(1, 7)))
        self.assertGreater(len(values), 3)


class CheckProvenanceTest(SandboxCase):
    def test_check_reads_sheet_and_table(self):
        res = checks.run_check(self.c, PC, "CAR", "social:profissional", rng=scripted(12))
        roll = res["roll"]
        self.assertEqual(roll["modifier"], 1)  # CAR 12 na ficha → +1
        self.assertEqual(roll["dc"], 13)  # meio da faixa 12–14
        self.assertEqual(roll["total"], 13)
        self.assertEqual(roll["degree"], "success")
        self.assertIn("ficha pc_ana", res["provenance"])
        self.assertIn("rules/checks.json#social_dc", res["provenance"])
        self.assertFalse(roll["manual"])
        self.assertTrue(res["line"].startswith("🎲 CAR 1d20+1"))

    def test_rank_bonus_and_aliases(self):
        res = checks.run_check(self.c, PC, "PER", "threat:D", rank_of="agua", rng=scripted(10))
        self.assertEqual(res["roll"]["attribute"], "CON")  # PER é apelido de CON no manifesto
        self.assertEqual(res["roll"]["modifier"], 2 + 2)  # CON 15 → +2; agua intermediário → +2
        self.assertEqual(res["roll"]["dc"], 12)

    def test_manual_dc_and_bonus_are_flagged(self):
        res = checks.run_check(self.c, PC, "INT", "17", bonus=2, rng=scripted(10))
        self.assertTrue(res["roll"]["manual"])
        self.assertIn("À MÃO", res["provenance"])

    def test_scale_gives_advantage_against_lower_rank(self):
        # Ana: agua intermediário; Bruno: maior rank = fogo iniciante → diferença 1 → vantagem
        res = checks.run_check(self.c, PC, "INT", "passive:npc_bruno:INT", rank_of="agua", vs="npc_bruno", rng=scripted(4, 15))
        self.assertEqual(res["roll"]["mode"], "adv")
        self.assertEqual(res["roll"]["kept"], 15)
        self.assertEqual(res["roll"]["dc"], 10)

    def test_scale_with_guild_rank_of_target(self):
        # Carla espada intermediário vs ameaça F (= iniciante): diferença 1 → vantagem
        res = checks.run_check(self.c, "npc_carla", "AGI", "threat:F", rank_of="espada", vs="npc_davi", vs_rank="F")
        self.assertEqual(res["roll"]["mode"], "adv")
        # Ana intermediário vs ameaça A (= santo): abaixo do alvo → desvantagem
        res = checks.run_check(self.c, PC, "INT", "threat:B", rank_of="agua", vs="npc_davi", vs_rank="A")
        self.assertEqual(res["roll"]["mode"], "dis")

    def test_scale_auto_success_needs_no_roll(self):
        from support import character, create

        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_mestra.json", character("npc_mestra", disciplines={"agua": "avancado"}))])
        tid = self.propose()
        res = checks.run_check(self.reopen(), "npc_mestra", "INT", "threat:E", rank_of="agua", vs="npc_bruno", turn=tid)
        self.assertEqual(res["roll"]["degree"], "auto_success")  # avançado vs iniciante: 2 ranks
        self.assertEqual(res["roll"]["dice"], [])
        self.assertIn("sem rolagem", res["line"])
        from engine.apply import apply_turn

        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_unknown_dc_spec(self):
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(self.c, PC, "INT", "facil")
        self.assertEqual(ctx.exception.code, "BAD_DC")


class OracleTest(SandboxCase):
    def test_oracle_answer_becomes_fact(self):
        tid = self.propose()
        res = checks.run_oracle(self.c, "provavel", "O moleiro está em casa?", turn=tid, rng=scripted(65))
        self.assertEqual(res["oracle"]["chance"], 70)
        self.assertTrue(res["oracle"]["answer"].startswith("SIM"))
        from engine.apply import apply_turn

        out = apply_turn(self.reopen(), tid)
        facts = self.load("world/facts.json")["facts"]
        self.assertEqual(facts[-1]["id"], out["assigned"]["facts"][0])
        self.assertIn("O moleiro está em casa? → SIM", facts[-1]["statement"])
        self.assertEqual(facts[-1]["established"]["by"], "oracle")

    def test_oracle_no_and_exceptional(self):
        no = checks.run_oracle(self.c, "incerto", "Chove?", rng=scripted(51))
        self.assertEqual(no["oracle"]["answer"], "NÃO")
        exc = checks.run_oracle(self.c, "incerto", "Chove?", rng=scripted(3))
        self.assertEqual(exc["oracle"]["answer"], "SIM (excepcional)")
        with self.assertRaises(EngineError):
            checks.run_oracle(self.c, "talvez", "?")


if __name__ == "__main__":
    unittest.main()
