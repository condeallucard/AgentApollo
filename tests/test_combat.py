"""Combate pelas tabelas: iniciativa, ataque, dano e teste de morte.

Regras: iniciativa = d20 + mod(AGI) + bônus de escola (rules/combat.json#initiative,
swordsmanship.json#schools); ataque físico = d20 + mod + bônus de rank vs CA e dano
da arma + mod + escola + extra do rank (SM §34; combat.json); monstro usa a tabela do
rank (combat.json#monster_by_rank); PV 0 = 'morrendo' e testes de morte VIT CD 10
contados na ficha, 3 falhas = morte (checks.json#death_saves). Nenhum número sai do
agente: tudo vem da ficha, da tabela e do dado do engine.
"""

from __future__ import annotations

import itertools
import unittest

from support import ARMS, PC, SandboxCase, character, create, op

from engine import checks, combat
from engine.apply import ValidationFailed, apply_turn

PCF = f"entities/characters/{PC}.json"


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


def wolf(cid="npc_lobo"):
    w = character(cid, name="Lobo cinzento", hp=30, mana=(0, 0), location="loc_vila", attrs={"AGI": 14})
    w["profile"]["race"] = None
    w["stats"]["ac"] = 13
    w["monster"] = {"guild_rank": "D", "species": "lobo_cinzento", "attack": 4, "damage": "1d8+2"}
    return w


class CombatCase(SandboxCase):
    def setUp(self):
        super().setUp()
        lilia = character("npc_lilia", name="Lilia", attrs={"FOR": 15, "AGI": 15}, hp=12, sword_rank="intermediario", carried=ARMS)
        lilia["abilities"]["sword"]["school"] = "deus_espada"
        lilia["stats"]["ac"] = 11  # a conta: 10 + mod(AGI 15) +2, Deus da Espada −1 (a ficha nova do MT nasce nela, leva 287)
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_lilia.json", lilia),
            create("world", "entities/characters/npc_lobo.json", wolf())])

    def refused(self, tid):
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        return ctx.exception.report.codes()


class InitiativeTest(CombatCase):
    def test_school_bonus_enters_initiative(self):
        tid = self.propose(intent={"type": "combat.start"})
        res = combat.run_initiative(self.reopen(), ["npc_lilia", "npc_lobo"], turn=tid, rng=scripted(10))
        rolls = {r["actor"]: r for r in res["rolls"]}
        self.assertEqual(rolls["npc_lilia"]["total"], 10 + 2 + 2)  # AGI 15 → +2; Deus-Espada +2
        self.assertEqual(rolls["npc_lobo"]["total"], 10 + 2)
        self.assertEqual(res["order"], ["npc_lilia", "npc_lobo"])
        self.assertNotIn("À MÃO", rolls["npc_lilia"]["provenance"])
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])


class SameTurnCreationTest(CombatCase):
    def test_monster_created_in_combat_start_can_roll_at_once(self):
        """gm/combat.md §1: combat.start cria o monstro e já rola iniciativa e ataque no mesmo turno."""
        tid = self.propose(intent={"type": "combat.start"}, state_changes=[create("world", "entities/characters/npc_lobo_2.json", wolf("npc_lobo_2"))])
        res = combat.run_initiative(self.reopen(), ["npc_lilia", "npc_lobo_2"], turn=tid, rng=scripted(10))
        self.assertEqual(len(res["order"]), 2)
        combat.run_attack(self.reopen(), "npc_lobo_2", PC, turn=tid, rng=scripted(10))
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])


class InitiativeIntegrityTest(CombatCase):
    def test_failed_command_rolls_nothing_and_rerolls_are_refused(self):
        from engine.errors import EngineError

        tid = self.propose(intent={"type": "combat.start"})
        with self.assertRaises(EngineError):
            combat.run_initiative(self.reopen(), ["npc_lilia", "npc_fantasma"], turn=tid)
        self.assertFalse(self.reopen().load(f"turns/{tid}.json").get("rolls"))  # nada pela metade
        combat.run_initiative(self.reopen(), ["npc_lilia"], turn=tid, rng=scripted(2))
        with self.assertRaises(EngineError) as ctx:  # a repetida recusa antes do dado (DEV-20261204-SL-44, klein T000145)
            combat.run_initiative(self.reopen(), ["npc_lilia"], turn=tid, rng=scripted(19))
        self.assertEqual(ctx.exception.code, "ROLL_DUPLICATE")
        self.assertEqual(len(self.reopen().load(f"turns/{tid}.json")["rolls"]), 1)
        data = self.reopen().load_copy(f"turns/{tid}.json")  # a rolagem posta à mão, de novo: o apply ainda recusa
        data["rolls"].append({**data["rolls"][0], "id": "r2"})
        self.reopen().write_now(f"turns/{tid}.json", data)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("ROLL_DUPLICATE", ctx.exception.report.codes())


class AttackTest(CombatCase):
    def test_weapon_damage_comes_from_the_tables(self):
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="espada", turn=tid, rng=scripted(15))
        # acerto: 15 + mod FOR 2 + intermediário 2 = 19 vs CA 13; dano 1d8+2(FOR)+2(escola) = 19 e extra 1d8 = 15 → 34
        self.assertEqual(res["degree"], "success")
        self.assertEqual(res["damage"], 34)
        self.assertEqual(res["hp_after"], 0)  # 30 PV: para em 0
        turn = self.reopen().load(f"turns/{tid}.json")
        dmg = [o for o in turn["state_changes"] if o["path"] == "stats.hp.current"]
        self.assertEqual(dmg, [{"by": "rules", "op": "inc", "file": "entities/characters/npc_lobo.json", "path": "stats.hp.current",
                                "value": -30, "reason": "roll:r2+r3"}])
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_miss_rolls_no_damage(self):
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="espada", turn=tid, rng=scripted(2))
        self.assertEqual((res["degree"], res["damage"]), ("failure", 0))
        self.assertFalse(self.reopen().load(f"turns/{tid}.json")["state_changes"])

    def test_monster_uses_its_rank_table(self):
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_lobo", PC, turn=tid, rng=scripted(6))
        hit = res["rolls"][0]
        self.assertEqual(hit["formula"], "1d20+4")  # combat.json#monster_by_rank.D.attack
        self.assertEqual(res["rolls"][1]["formula"], "1d8+2")
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_two_hits_on_the_same_target_stop_at_zero(self):
        tid = self.propose(intent={"type": "combat.attack"})
        c = self.reopen()
        combat.run_attack(c, "npc_lobo", PC, turn=tid, rng=scripted(8))   # 8+4 vs CA 10; dano 8+2 = 10
        res = combat.run_attack(self.reopen(), "npc_lobo", PC, turn=tid, rng=scripted(8))
        self.assertEqual(res["hp_after"], 0)  # Ana tem 12: 12 → 2 → 0
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def north(self):
        norte = character("npc_norte", name="Kurt", attrs={"FOR": 15, "AGI": 15}, hp=20, sword_rank="intermediario", carried=ARMS)
        norte["abilities"]["sword"]["school"] = "deus_norte"
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_norte.json", norte)])

    def test_north_god_punch_scales_other_schools_do_not(self):
        """swordsmanship.json#deus_norte.unarmed_as_weapon: 'qualquer arma' inclui o corpo; Deus-Espada desarmado fica no fixo."""
        self.north()
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_norte", "npc_lobo", weapon="desarmado", turn=tid, rng=scripted(10))
        self.assertEqual(res["rolls"][1]["formula"], "1d8+3")  # extra intermediário 1d8 + (1 + FOR 2)
        self.assertEqual(res["damage"], 13)
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="desarmado", turn=tid, rng=scripted(10))
        self.assertEqual((res["damage"], len(res["rolls"])), (5, 1))  # 1 + FOR 2 + escola 2, sem dado

    def test_critical_doubles_the_dice_not_the_modifier(self):
        """combat.json#critical: margem 10+ ou 20 natural rola os dados de dano em dobro."""
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="espada", turn=tid, rng=scripted(20, 3))
        self.assertEqual(res["degree"], "critical_success")
        self.assertEqual([r["formula"] for r in res["rolls"][1:]], ["2d8+4", "2d8"])
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_nonlethal_knocks_out_and_blade_hits_with_disadvantage(self):
        """combat.json#nonlethal: PV 0 = 'estabilizado' (inconsciente), não 'morrendo'; lâmina de chapa com desvantagem."""
        self.north()
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_norte", "npc_lilia", weapon="desarmado", nonlethal=True, turn=tid, rng=scripted(10))
        self.assertEqual(res["hp_after"], 0)
        self.assertEqual(res["rolls"][0]["mode"], "normal")
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual([x["id"] for x in self.char("npc_lilia")["conditions"]], ["estabilizado"])
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_norte", "npc_lobo", weapon="espada", nonlethal=True, turn=tid, rng=scripted(10))
        self.assertEqual(res["rolls"][0]["mode"], "dis")

    def test_narrated_hp_is_the_one_the_turn_writes(self):
        """A prosa diz o PV que o op grava (achado shaka T000094: a sobra numa linha à parte, gravado 114 → 72, narrado 93);
        e a saída do attack põe o total e o 💥 na primeira linha."""
        from engine.cli import _damage_head

        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="espada", turn=tid, rng=scripted(15, 3))
        after = res["hp_after"]
        self.assertLess(after, 30)
        head = _damage_head(res).splitlines()[0]
        self.assertTrue(head.startswith(f"🧮 dano {res['damage']}"), head)
        self.assertIn(f"npc_lobo: PV 30 → {after}", head)
        c = self.reopen()
        turn = c.load_copy(f"turns/{tid}.json")
        turn["narrative"] = f"O lobo cai de lado. Lobo PV 30 → {after + 1}."
        c.write_now(f"turns/{tid}.json", turn)
        self.assertIn("POOL_NARRATED", self.refused(tid))
        turn["narrative"] = f"O lobo cai de lado. Lobo PV 30 → {after}; a Lilia, PV 12 → 11 ontem, nem sente."
        c.write_now(f"turns/{tid}.json", turn)
        self.assertIn("POOL_NARRATED", self.refused(tid))  # o PV que nenhum op do turno grava
        turn["narrative"] = f"O lobo cai de lado. Lobo PV 30 → {after}. A Lilia o amarra; ele acorda, PV 30 → 1."
        turn["state_changes"].append(op("rules", "set", "entities/characters/npc_lobo.json", "stats.hp.current", 1, reason="acorda"))
        c.write_now(f"turns/{tid}.json", turn)
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])  # o set guarda o valor de antes (sono, nocaute, clone)

    def test_god_rank_damage_is_narrative_not_a_small_number(self):
        """Anti-nerf (SM §35; combat.json#sword_rank_extra_damage): espada Deus não vira '1d8+mod' — resolve na escala."""
        god = character("npc_espada_deus", name="Espada-Deus", attrs={"FOR": 20, "AGI": 20}, sword_rank="deus", carried=ARMS)
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_espada_deus.json", god)])
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_espada_deus", "npc_lilia", weapon="espada", turn=tid, rng=scripted(10))
        self.assertTrue(res["narrative_event"])
        self.assertIsNone(res["damage"])
        self.assertIn("impact_scale", res["line"])
        self.assertFalse(self.reopen().load(f"turns/{tid}.json")["state_changes"])  # nenhum PV inventado
        self.assertNotIn("elite_duel", res["line"])  # Deus contra intermediário: a escala decide, não há duelo

    def test_elite_duel_is_flagged(self):
        santo = character("npc_santo", name="Santo", attrs={"FOR": 16}, sword_rank="santo", carried=ARMS)
        rei = character("npc_rei", name="Rei", attrs={"FOR": 18}, sword_rank="rei", carried=ARMS)
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_santo.json", santo),
                                                                 create("rules", "entities/characters/npc_rei.json", rei)])
        res = combat.run_attack(self.reopen(), "npc_santo", "npc_rei", weapon="espada", rng=scripted(10))
        self.assertIn("elite_duel", res["line"])

    def test_hit_margin_measures_the_scale(self):
        """A folga mede a escala também no golpe (rules/checks.json#margin_bands; bench_escala P1): Lilia +4 vs CA 13."""
        for die, band in ((10, "raspando"), (11, "limpo"), (15, "limpo")):  # raspando 0–1 (decisão do autor, 2026-10-24)
            res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="espada", rng=scripted(die))
            self.assertEqual(res["rolls"][0]["band"], band)
            self.assertIn(f"📐 {band}", res["line"])
        res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="espada", rng=scripted(2))
        self.assertNotIn("band", res["rolls"][0])  # errou: sem faixa

    def test_hit_without_roll_takes_its_size_from_the_rank_gap(self):
        """2+ ranks não rola (SM §34, erro 29) e o tamanho sai da distância, como no check (bench_escala P2): lobo D = intermediário."""
        santo = character("npc_santo", name="Santo", attrs={"FOR": 16}, sword_rank="santo", carried=ARMS)
        rei = character("npc_rei", name="Rei", attrs={"FOR": 18}, sword_rank="rei", carried=ARMS)
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_santo.json", santo),
                                                                 create("rules", "entities/characters/npc_rei.json", rei)])
        res = combat.run_attack(self.reopen(), "npc_santo", "npc_lobo", weapon="espada", rng=scripted(10))
        self.assertEqual((res["degree"], res["rolls"][0]["band"]), ("auto_success", "com sobra"))  # 2 ranks
        self.assertIn("a sério", res["line"])  # a régua do rank vai junto (ranks.json#impact_scale)
        self.assertEqual([r["formula"] for r in res["rolls"][1:]], ["1d8+3", "7d8", "4d8"])  # com sobra: +½ dos 8 dados
        res = combat.run_attack(self.reopen(), "npc_rei", "npc_lobo", weapon="espada", rng=scripted(10))
        self.assertEqual(res["rolls"][0]["band"], "escala")  # 3 ranks
        self.assertEqual([r["formula"] for r in res["rolls"][1:]], ["2d8+4", "22d8"])  # escala: dados em dobro

    def test_surplus_margin_adds_half_the_dice(self):
        """Decisão do autor (2026-10-10): crítico só no 20 natural, e a margem 10–19 ('com sobra') rola metade dos dados a
        mais, arredondado para cima, somando os grupos (rules/combat.json#critical.by_band; simulação no achado do crítico:
        Santo com Estilo 50 de dano médio, nunca cai em ≤ 2 golpes). Lilia +4 vs CA 13: 19 → margem 10."""
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="espada", turn=tid, rng=scripted(19, 3))
        self.assertEqual((res["degree"], res["rolls"][0]["band"]), ("success", "com sobra"))
        self.assertEqual([r["formula"] for r in res["rolls"][1:]], ["1d8+4", "1d8", "1d8"])  # 2 dados → +1, não o dobro
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        res = combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="desarmado", rng=scripted(19))
        self.assertEqual(res["damage"], 5 + 1)  # sem dado: base 1 + FOR 2 + escola 2, e +½ da base (1, arredondado para cima)

    def test_unknown_weapon_is_refused(self):
        from engine.errors import EngineError

        with self.assertRaises(EngineError):
            combat.run_attack(self.reopen(), "npc_lilia", "npc_lobo", weapon="bazuca")


class DeathSaveTest(CombatCase):
    def fall(self):
        self.play(state_changes=[op("rules", "set", PCF, "stats.hp.current", 0),
                                 op("rules", "append", PCF, "conditions", {"id": "morrendo", "since_turn": "T000003"})])

    def save(self, value):
        tid = self.propose(intent={"type": "combat.attack"})
        rec = checks.run_check(self.reopen(), PC, "VIT", "death", turn=tid, rng=scripted(value))["roll"]
        return tid, rec

    def test_death_dc_comes_from_the_table(self):
        self.fall()
        tid, rec = self.save(12)
        self.assertEqual(rec["dc"], 10)
        self.assertFalse(rec["manual"])
        self.assertIn("checks.json#death_saves", rec["provenance"])

    def test_rolled_save_must_be_recorded(self):
        self.fall()
        tid, _ = self.save(12)  # sucesso
        self.assertIn("DEATH_SAVE", self.refused(tid))
        c = self.reopen()
        turn = c.load_copy(f"turns/{tid}.json")
        turn["state_changes"] = [op("rules", "set", PCF, "conditions[id=morrendo].saves", {"successes": 1, "failures": 0})]
        c.write_now(f"turns/{tid}.json", turn)
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_save_in_the_turn_of_the_fall(self):
        """DEV-20261217-SL-92 (klein T000260): cai a 0 e a vez dele chega no mesmo turno; o morrendo do turno já conta."""
        tid, _ = self.save(5)  # falha
        c = self.reopen()
        turn = c.load_copy(f"turns/{tid}.json")
        turn["state_changes"] = [op("rules", "set", PCF, "stats.hp.current", 0),
                                 op("rules", "append", PCF, "conditions", {"id": "morrendo", "since_turn": tid,
                                                                           "saves": {"successes": 0, "failures": 1}})]
        c.write_now(f"turns/{tid}.json", turn)
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_save_of_someone_not_dying_is_refused(self):
        tid, _ = self.save(12)
        self.assertIn("DEATH_SAVE", self.refused(tid))

    def test_stabilized_in_the_same_turn_closes_the_count(self):
        """combat.json#hp_recovery.first_aid: estabilizar no turno do teste encerra 'morrendo'."""
        self.fall()
        tid, _ = self.save(1)  # falha crítica
        c = self.reopen()
        aid = checks.run_check(c, "npc_lilia", "INT", "rule:combat#hp_recovery.first_aid.dc", turn=tid, rng=scripted(15))["roll"]
        self.assertEqual((aid["dc"], aid["manual"]), (10, False))
        turn = c.load_copy(f"turns/{tid}.json")
        turn["state_changes"] = [op("rules", "remove", PCF, "conditions", match={"id": "morrendo"}),
                                 op("rules", "append", PCF, "conditions", {"id": "estabilizado", "since_turn": tid})]
        c.write_now(f"turns/{tid}.json", turn)
        res = apply_turn(self.reopen(), tid)
        self.assertNotIn("HP_ZERO", [w["code"] for w in res["warnings"]])  # estabilizado a 0 PV é legítimo

    def test_rule_dc_must_point_to_a_number(self):
        from engine.errors import EngineError

        with self.assertRaises(EngineError):
            checks.run_check(self.reopen(), PC, "INT", "rule:combat#hp_recovery.first_aid.effect")

    def test_three_failures_is_death(self):
        self.fall()
        self.assert_refused("DEATH_SAVES", state_changes=[
            op("rules", "set", PCF, "conditions[id=morrendo].saves", {"successes": 0, "failures": 3})])
        self.play(state_changes=[op("rules", "set", PCF, "conditions[id=morrendo].saves", {"successes": 0, "failures": 3}),
                                 op("rules", "set", PCF, "status", "dead")])


class AsleepTest(CombatCase):
    """combat.json#conditions.dormindo: achado dante_silbern T000089, Gerard e Pernida dormiam desde o T000045 e agiram em
    6 turnos. Quem dorme e age, vê ou decide acorda no mesmo lote (ASLEEP_ACTS)."""

    def test_sleeper_acts_only_after_waking_in_the_batch(self):
        f = "entities/characters/npc_bruno.json"
        ev = lambda s: [{"type": "world", "summary": s, "actors": ["npc_bruno"], "location": "loc_vila",  # noqa: E731
                         "witnesses": [], "importance": 2}]
        self.play(events=ev("Bruno deita no catre"), state_changes=[op("rules", "append", f, "conditions",
                                                                       {"id": "dormindo", "source": "pouso"})])
        self.assert_refused("ASLEEP_ACTS", events=ev("Bruno sai para a ronda"))
        self.play(events=ev("Bruno sai para a ronda"),
                  state_changes=[op("rules", "remove", f, "conditions", match={"id": "dormindo"})])
        self.assertEqual(self.char("npc_bruno").get("conditions"), [])

    def test_retcon_of_the_past_does_not_wake_the_sleeper(self):
        """Achado don_asura T000287: o retcon que amplia quem ouviu um anúncio já aplicado recusava com ASLEEP_ACTS, porque o
        PC dormia agora; foi preciso set intent.actor "". O turno meta.retcon corrige o passado e não põe ninguém em ação."""
        f = "entities/characters/npc_bruno.json"
        ev = lambda s: [{"type": "world", "summary": s, "actors": ["npc_bruno"], "location": "loc_vila",  # noqa: E731
                         "witnesses": [], "importance": 2}]
        self.play(events=ev("Bruno deita no catre"), state_changes=[op("rules", "append", f, "conditions",
                                                                       {"id": "dormindo", "source": "pouso"})])
        self.assert_refused("ASLEEP_ACTS", events=ev("Bruno sai para a ronda"))
        res = self.play(intent={"type": "meta.retcon", "summary": "a ronda de ontem foi do Bruno"}, events=ev("Bruno fez a ronda de ontem"))
        self.assertNotIn("ASLEEP_ACTS", {e["code"] for e in res.get("errors") or []})


class DeathRiskTest(CombatCase):
    """☠️ quem avisa que há chance de morte é o Mestre, no combate (recado nº 3 do Designer, decisão do
    autor, 2026-10-31: linha do engine + OOC, uma vez por cruzamento do limiar)."""

    def test_line_when_the_pc_falls_within_one_blow_and_only_once(self):
        tid = self.propose(intent={"type": "combat.round"})
        first = combat.run_attack(self.reopen(), "npc_lobo", PC, turn=tid, rng=scripted(11, 1))  # 1d8+2 = 3: PV 12 → 9
        self.assertIn("☠️ pc_ana: PV 9; o golpe de npc_lobo chega a 10 (dano máx., dano do monstro)", first["line"])
        again = combat.run_attack(self.reopen(), "npc_lobo", PC, turn=tid, rng=scripted(11, 1))  # 9 → 6: já estava abaixo
        self.assertNotIn("☠️", again["line"])

    def test_no_line_while_the_pv_is_above_the_biggest_blow(self):
        sheet = self.c.root / PCF
        sheet.write_text(sheet.read_text(encoding="utf-8").replace('"current": 12', '"current": 30', 1), encoding="utf-8")
        tid = self.propose(intent={"type": "combat.round"})
        res = combat.run_attack(self.reopen(), "npc_lobo", PC, turn=tid, rng=scripted(11, 1))
        self.assertEqual(res["hp_after"], 27)
        self.assertNotIn("☠️", res["line"])

    def test_opening_names_the_even_fight_and_not_the_ally(self):
        enc = {"id": "enc_0001", "active": True, "round": 1, "order": [], "log": [],
               "participants": [{"id": PC, "side": "pc"}, {"id": "npc_lilia", "side": "pc"}, {"id": "npc_lobo", "side": "lobos"}]}
        tid = self.propose(intent={"type": "combat.start"}, state_changes=[create("world", "world/encounter.json", enc)])
        line = combat.run_initiative(self.reopen(), [PC, "npc_lilia", "npc_lobo"], turn=tid, rng=scripted(10))["line"]
        self.assertIn("☠️ luta pela escala plena: pc_ana", line)
        self.assertIn("npc_lobo", line.split("☠️")[1])
        self.assertNotIn("npc_lilia", line.split("☠️")[1])  # aliada, não inimiga
        alone = combat.run_initiative(self.reopen(), ["npc_lilia", "npc_lobo"], rng=scripted(10))["line"]
        self.assertNotIn("☠️", alone)  # sem o PC na luta: nada


class RoundAndControlTest(CombatCase):
    """Recado nº 10 (dante_silbern T000040–T000042): os Nervos rolaram contra a CA 19 e a aranha nunca teve vez; duas
    rodadas saíram com menu null e viraram resumo no T000042 (combat.json#round_narration, #conditions.controlado)."""

    MENU = {"options": ["a", "b", "c", "d", "e"], "free": "6. Outra ação (descreva)"}

    def open_fight(self):
        enc = {"id": "enc_0001", "active": True, "round": 1, "order": ["npc_lilia", "npc_lobo"], "log": [],
               "participants": [{"id": "npc_lilia", "side": "pc"}, {"id": "npc_lobo", "side": "lobos"}]}
        self.play(intent={"type": "combat.start"}, state_changes=[create("world", "world/encounter.json", enc)], menu=self.MENU)

    def test_control_is_the_target_saving_against_the_controller(self):
        """Controle não rola contra a CA: o alvo resiste. Monstro pelo bônus da tabela do rank (como no attack); a CD é
        10 + mod do atributo do poder + bônus do rank da arte de quem controla (passive:<id>:ATR:<arte>)."""
        res = checks.run_check(self.c, "npc_lobo", "VIT", f"passive:{PC}:CON:agua", rank_of="monstro", vs=PC, rng=scripted(10))
        self.assertEqual(res["roll"]["modifier"], 4)  # combat.json#monster_by_rank.D.attack, no lugar de atributo + rank
        self.assertEqual(res["roll"]["dc"], 10 + 2 + 2)  # CON 15 → +2; agua intermediário → +2
        self.assertIn("monstro D", res["provenance"])
        with self.assertRaises(Exception):
            checks.run_check(self.c, "npc_lilia", "VIT", f"passive:{PC}:CON:agua", rank_of="monstro", rng=scripted(10))

    def test_round_returns_to_the_player_with_every_turn_in_order(self):
        self.open_fight()
        both = {"n": 1, "turns": [{"actor": "npc_lilia", "did": "corta o flanco"},
                                  {"actor": "npc_lobo", "did": "preso: tenta sair, falha"}]}
        self.assert_refused("ROUND_WITHOUT_MENU", intent={"type": "combat.round"}, round=both)
        codes = self.assert_refused("TURN_SKIPPED", intent={"type": "combat.round"}, menu=self.MENU,
                                    round={"n": 1, "turns": both["turns"][:1]})
        self.assertNotIn("ROUND_WITHOUT_MENU", codes)
        self.assert_refused("TURN_SKIPPED", intent={"type": "combat.round"}, menu=self.MENU)  # sem o registro da rodada
        self.play(intent={"type": "combat.round"}, menu=self.MENU, round=both)
        self.play(intent={"type": "combat.round"}, menu=self.MENU, round={"n": 2, "turns": both["turns"][:1]},
                  state_changes=[op("rules", "set", "entities/characters/npc_lobo.json", "status", "dead")])  # morto não tem vez

    def test_the_simulated_fight_runs_many_rounds_only_when_asked(self):
        """Leva 266 (klein T000055–T000065: 9 turnos de rodada num portal E; autor 01/12): a pedido do jogador, várias rodadas
        num turno (rounds), com o pedido gravado; sem ele, ROUNDS_UNASKED; o chefe só se o pedido o inclui (SIMULATED_BOSS)."""
        self.open_fight()
        r1 = {"n": 1, "turns": [{"actor": "npc_lilia", "did": "corta o flanco"}, {"actor": "npc_lobo", "did": "morde o ar"}]}
        r2 = {"n": 2, "turns": [{"actor": "npc_lilia", "did": "corta de novo"}, {"actor": "npc_lobo", "did": "recua"}]}
        asked = "simula a luta toda num turno só"
        self.assert_refused("ROUNDS_UNASKED", intent={"type": "combat.round"}, menu=self.MENU, rounds=[r1, r2])
        self.play(intent={"type": "combat.round"}, menu=self.MENU, rounds=[r1, r2], player_input=asked, skip_requested=asked)
        boss = self.char("npc_lobo")
        boss["monster"]["boss"] = True
        self.c.write_now("entities/characters/npc_lobo.json", boss)
        self.assert_refused("SIMULATED_BOSS", intent={"type": "combat.round"}, menu=self.MENU, rounds=[r1, r2],
                            player_input="simula o resto dessa luta", skip_requested="simula o resto dessa luta")
        self.play(intent={"type": "combat.round"}, menu=self.MENU, rounds=[r1, r2],
                  player_input="simula até o fim, chefe junto", skip_requested="simula até o fim, chefe junto")

    def test_control_without_the_targets_save_warns(self):
        self.open_fight()
        held = op("gm", "append", "entities/characters/npc_lobo.json", "conditions",
                  {"id": "controlado", "source": PC, "effect": "preso pela água"})
        both = {"n": 1, "turns": [{"actor": "npc_lilia", "did": "corta"}, {"actor": "npc_lobo", "did": "preso"}]}
        tid = self.propose(intent={"type": "combat.round"}, menu=self.MENU, round=both, state_changes=[held])
        self.assertIn("CONTROL_NO_SAVE", [w["code"] for w in apply_turn(self.reopen(), tid)["warnings"]])
        tid = self.propose(intent={"type": "combat.round"}, menu=self.MENU, round=dict(both, n=2))
        checks.run_check(self.reopen(), "npc_lobo", "VIT", f"passive:{PC}:CON:agua", rank_of="monstro", vs=PC, turn=tid,
                         rng=scripted(10))
        self.assertNotIn("CONTROL_NO_SAVE", [w["code"] for w in apply_turn(self.reopen(), tid)["warnings"]])


if __name__ == "__main__":
    unittest.main()
