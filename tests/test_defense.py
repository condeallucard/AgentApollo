"""Defesa ativa e Estilo de quem defende (rules/combat.json#defense, #engagement; swordsmanship.json#schools e
#technique_mechanics; 88334ff:dev/plano_defesa_e_estilo.md, decisões do autor de 2026-10-12).

SM §34: "Reação (aparar, contra de escola)" e "APARAR/CONTRA: reação, teste oposto; Deus-Água com vantagem". SM §19 e §20 dão
as escolas e as técnicas. Bruno: FOR 14 (+2), sem espada; Carla: espada intermediário (+2), atributos 10, CA 10; Ana: AGI 10.
"""

from __future__ import annotations

import itertools
import json
import re
import unittest
from pathlib import Path

from support import ARMS, CID, PC, SandboxCase

from engine import checks, combat
from engine.apply import apply_turn
from engine.errors import EngineError
from engine.validate import technique_issues, validate_campaign

REPO = Path(__file__).resolve().parent.parent


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


class DefenseTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        for cid in ("npc_bruno", "npc_carla", PC):
            self.patch(cid, lambda d: d["inventory"]["carried"].extend(ARMS))

    def patch(self, cid, fn):
        path = self.root / "campaigns" / CID / "entities" / "characters" / f"{cid}.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        fn(doc)
        path.write_bytes(json.dumps(doc, ensure_ascii=False, indent=2).encode("utf-8"))
        self.reopen()

    def sword(self, cid, rank=None, school=None, techniques=()):
        def fn(d):
            d["abilities"]["sword"] = {"school": school, "rank": rank}
            d["abilities"]["techniques"] = [{"name": t, "source": "tutor:npc_carla"} for t in techniques]
        self.patch(cid, fn)

    def hit(self, attacker="npc_bruno", target="npc_carla", *dice, **kw):
        kw.setdefault("weapon", "espada")
        return combat.run_attack(self.reopen(), attacker, target, rng=scripted(*dice), **kw)

    # ── aparar (SM §34) ─────────────────────────────────────────────────────────
    def test_distracted_attacks_and_reacts_with_disadvantage(self):
        """combat.json#conditions.distraido (DEV-20261201-SL-11, klein T000017/T000018): o soldadinho ocupa o lobo; o lobo mordia
        e esquivava como se nada houvesse."""
        res = self.hit("npc_bruno", "npc_carla", 15, 5, 4, apara=True)
        self.assertEqual(len(res["rolls"][0]["dice"]), 1)
        self.patch("npc_bruno", lambda d: d.setdefault("conditions", []).append({"id": "distraido", "source": "teste"}))
        self.patch("npc_carla", lambda d: d.setdefault("conditions", []).append({"id": "distraido", "source": "teste"}))
        res = self.hit("npc_bruno", "npc_carla", 15, 15, 5, 4, 4, apara=True)
        self.assertEqual(len(res["rolls"][0]["dice"]), 2)  # o ataque dele
        self.assertIn("npc_bruno distraído", res["line"])
        self.assertIn("npc_carla distraído", res["line"])  # e a aparada dela

    def test_distracted_written_in_the_open_turn_counts(self):
        """DEV-20261201-SL-13 (klein T000026): o soldadinho entra no turno aberto e o Kang golpeia na mesma rodada; o attack lia só a
        ficha em disco e rolou a esquiva do alfa com um dado. A condição gravada no turno vale, como a zona."""
        distrai = {"by": "gm", "op": "append", "file": "entities/characters/npc_carla.json", "path": "conditions",
                   "value": {"id": "distraido", "source": "teste"}, "reason": "o soldadinho espeta a Carla"}
        tid = self.propose(intent={"type": "combat.attack"}, state_changes=[distrai])
        res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", turn=tid, rng=scripted(15, 15, 5, 4), weapon="espada",
                                apara=True)
        self.assertEqual(len(res["rolls"][1]["dice"]), 2)  # a aparada dela, com desvantagem
        self.assertIn("npc_carla distraído", res["line"])

    def test_distracted_removed_in_the_open_turn_stops_counting(self):
        """DEV-20261201-SL-13, o outro sentido (klein T000028): o Klein dispensa o soldadinho no turno e o alfa morde na mesma rodada;
        a condição que o turno tira (remove com match) já não vale no attack."""
        self.patch("npc_bruno", lambda d: d.setdefault("conditions", []).append({"id": "distraido", "source": "teste"}))
        tira = {"by": "gm", "op": "remove", "file": "entities/characters/npc_bruno.json", "path": "conditions",
                "match": {"id": "distraido"}, "reason": "o soldadinho some"}
        tid = self.propose(intent={"type": "combat.attack"}, state_changes=[tira])
        res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", turn=tid, rng=scripted(15, 5, 4), weapon="espada", apara=True)
        self.assertEqual(len(res["rolls"][0]["dice"]), 1)  # o golpe dele, sem a desvantagem
        self.assertNotIn("distraído", res["line"])

    def test_parry_is_an_opposed_roll_after_the_hit(self):
        res = self.hit("npc_bruno", "npc_carla", 15, 16, apara=True)  # golpe 15+2 = 17; aparar 16+0+2 = 18
        self.assertTrue(res["defended"])
        self.assertEqual(res["damage"], 0)
        res = self.hit("npc_bruno", "npc_carla", 15, 5, 4, apara=True)  # aparar 7 < 17: o golpe passa
        self.assertFalse(res.get("defended"))
        self.assertEqual(res["damage"], 6)  # 1d8 (4) + FOR 2

    def test_failed_parry_stays_out_of_the_damage_reason(self):
        """dante T000127: o acerto foi r5, a aparada falha r6 e o dano r7+r8+r9; o attack citou r6+r7+r8+r9, e o próprio apply recusou
        (ROLL_REF). O reason do PV cita só os dados de dano."""
        from engine.apply import apply_turn

        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", turn=tid, rng=scripted(15, 5, 4), weapon="espada", apara=True)
        self.assertEqual(res["damage"], 6)  # golpe 17; aparar 5+2 = 7 falha; 1d8 (4) + FOR 2
        turn = self.reopen().load(f"turns/{tid}.json")
        self.assertEqual([r["id"] for r in turn["rolls"]], ["r1", "r2", "r3"])
        hp = [o for o in turn["state_changes"] if o["path"] == "stats.hp.current"]
        self.assertEqual([(o["value"], o["reason"]) for o in hp], [(-6, "roll:r3")])
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_natural_20_cannot_be_parried(self):
        """GURPS: o crítico tira a defesa ativa (combat.json#defense.no_defense)."""
        res = self.hit("npc_bruno", "npc_carla", 20, apara=True)
        self.assertIn("20 natural", res["line"])
        self.assertGreater(res["damage"], 0)

    def test_parry_needs_a_sword_and_dodge_does_not(self):
        with self.assertRaises(EngineError) as e:
            self.hit("npc_bruno", PC, 15, apara=True)
        self.assertEqual(e.exception.code, "PARRY_NO_SWORD")
        res = self.hit("npc_bruno", PC, 15, 18, esquiva=True)  # esquiva: AGI 10 (+0), sem rank: 18 ≥ 17
        self.assertTrue(res["defended"])
        self.assertEqual(res["rolls"][-1]["defense"], "esquiva")

    # ── escolas (SM §19) ────────────────────────────────────────────────────────
    def test_water_parries_with_advantage_and_counters_only_with_margin_10(self):
        self.sword("npc_carla", "intermediario", "deus_agua")
        res = self.hit("npc_bruno", "npc_carla", 10, 3, 20, apara=True)  # golpe 12; aparar [3, 20] → 22: folga 10
        self.assertEqual(len(res["rolls"][-1]["dice"]), 2)
        self.assertIn("contra-ataque", res["line"])
        res = self.hit("npc_bruno", "npc_carla", 10, 3, 19, apara=True)  # folga 9: aparado, sem contra
        self.assertTrue(res["defended"])
        self.assertNotIn("contra-ataque", res["line"])

    def test_sword_god_denies_the_water_advantage(self):
        """SM §20: o Golpe da Luz é mais rápido que a reação humana (denies_parry_advantage)."""
        self.sword("npc_carla", "intermediario", "deus_agua")
        self.sword("npc_bruno", None, "deus_espada")
        res = self.hit("npc_bruno", "npc_carla", 10, 15, apara=True)
        self.assertEqual(len(res["rolls"][-1]["dice"]), 1)
        self.assertIn("mais rápido que a reação", res["line"])

    def test_sword_god_damage_scales_with_rank_dice(self):
        """+2 fixo é 5% de um golpe de Santo; o Deus-Espada soma 25% dos dados (estilo_bench D3c+25%)."""
        self.sword("npc_bruno", "santo", "deus_espada")
        res = self.hit("npc_bruno", PC, 15, 4)
        self.assertTrue(any(r.get("purpose", "").startswith("escola deus_espada") and r["formula"].startswith("2d8") for r in res["rolls"]))

    def test_north_god_feint_wins_and_the_next_blow_cannot_be_parried(self):
        self.sword("npc_bruno", None, "deus_norte")
        tid = self.propose(intent={"type": "combat.attack"})
        res = checks.run_contest(self.reopen(), "npc_bruno", "finta", "npc_carla", turn=tid, rng=scripted(10, 15))
        self.assertIn("escola deus_norte +2", res["provenance"])  # contest_bonus (SM §19 '+fintas')
        self.assertIn("effect", res)
        res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", weapon="espada", apara=True, turn=tid, rng=scripted(15, 20, 4))
        self.assertIn("comprou a finta", res["line"])
        self.assertGreater(res["damage"], 0)
        res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", weapon="espada", apara=True, turn=tid, rng=scripted(15, 20))
        self.assertTrue(res["defended"])  # a finta vale só para o golpe seguinte

    def test_feint_with_the_main_action_counts_on_the_next_round(self):
        """checks.json#contests.finta.window (DEV-20261201-SL-10): quem não é Deus-Norte finta com a ação principal e só golpeia na
        rodada seguinte, o turno seguinte do engine; a finta vale lá, uma vez, e não passa de uma rodada."""
        self.sword("npc_bruno", "intermediario")
        feint = self.propose(intent={"type": "combat.attack"})
        checks.run_contest(self.reopen(), "npc_bruno", "finta", "npc_carla", turn=feint, rng=scripted(5, 15))
        apply_turn(self.reopen(), feint)  # a rodada da finta fecha
        nxt = self.propose(self.reopen(), intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", weapon="espada", apara=True, turn=nxt, rng=scripted(15, 20, 4))
        self.assertIn("comprou a finta", res["line"])
        res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", weapon="espada", apara=True, turn=nxt, rng=scripted(15, 20))
        self.assertTrue(res["defended"])  # gasta no golpe seguinte

    def sl_combat(self):
        """As chaves de combate do SL (a finta e a escala da reação) por cima da mesa de teste do MT."""
        from unittest import mock

        from engine.universe import Universe, merge_rules

        sl = Universe("solo_leveling", REPO / "universes")
        extra = {"checks": {"contests": {"finta": sl.rules("checks")["contests"]["finta"]}},
                 "ranks": {"scale_resolution": {"reaction_scale": sl.rules("ranks")["scale_resolution"]["reaction_scale"]}}}
        real = Universe.rules
        return mock.patch.object(Universe, "rules", lambda u, name: merge_rules(real(u, name), extra.get(name, {})))

    def test_sl_feint_strikes_the_same_round_and_stuns_without_lock(self):
        """Autor 2026-12-01 (klein T000026–T000028): no SL a finta é ação bônus; vencer por 5+ atordoa (o golpe do alvo recusa,
        STUNNED) e o mesmo alvo não perde a ação por finta duas rodadas seguidas."""
        self.sword("npc_bruno", "intermediario")
        with self.sl_combat():
            feint = self.propose(intent={"type": "combat.attack"})
            out = checks.run_contest(self.reopen(), "npc_bruno", "finta", "npc_carla", turn=feint, rng=scripted(1, 15))
            self.assertIn("atordoado", out["stun"])
            res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", weapon="espada", apara=True, turn=feint,
                                    rng=scripted(15, 4))
            self.assertIn("comprou a finta", res["line"])  # a mesma rodada
            with self.assertRaises(EngineError) as e:
                combat.run_attack(self.reopen(), "npc_carla", "npc_bruno", weapon="espada", turn=feint, rng=scripted(15, 4))
            self.assertEqual(e.exception.code, "STUNNED")
            self.assertTrue(apply_turn(self.reopen(), feint)["ok"])
            again = self.propose(self.reopen(), intent={"type": "combat.attack"})
            out = checks.run_contest(self.reopen(), "npc_bruno", "finta", "npc_carla", turn=again, rng=scripted(1, 15))
            self.assertIn("não fica atordoado de novo", out["stun"])
            ops = self.reopen().load(f"turns/{again}.json").get("state_changes") or []
            self.assertFalse([o for o in ops if o.get("path") == "conditions"])
        out = checks.run_contest(self.reopen(), "npc_bruno", "finta", "npc_carla", rng=scripted(1, 15))
        self.assertNotIn("stun", out)  # o MT fica como está

    def test_sl_feint_critical_failure_backfires(self):
        self.sword("npc_bruno", "intermediario")
        self.sword("npc_carla", "intermediario")
        with self.sl_combat():
            tid = self.propose(intent={"type": "combat.attack"})
            checks.run_contest(self.reopen(), "npc_carla", "finta", "npc_bruno", turn=tid, rng=scripted(10, 1))
            res = combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", weapon="espada", apara=True, turn=tid, rng=scripted(15, 4))
            self.assertIn("saiu pela culatra", res["line"])

    def test_sl_rank_scale_weighs_only_on_the_strike(self):
        """No SL um rank de diferença pesa no golpe, não na reação (ranks.json#scale_resolution.reaction_scale)."""
        self.sword("npc_bruno", "avancado")
        self.sword("npc_carla", "intermediario")
        res = self.hit("npc_bruno", "npc_carla", 15, 15, 5, 4, apara=True)
        self.assertEqual(len(res["rolls"][1]["dice"]), 2)  # MT: a aparada um rank abaixo leva desvantagem
        with self.sl_combat():
            res = self.hit("npc_bruno", "npc_carla", 15, 15, 5, 4, apara=True)
        self.assertEqual(len(res["rolls"][0]["dice"]), 2)  # o golpe segue com vantagem
        self.assertEqual(len(res["rolls"][1]["dice"]), 1)
        self.assertIn("só no golpe", res["line"])

    def test_improvised_weapon_drops_the_rank_except_for_the_north(self):
        res = combat.run_attack(self.reopen(), "npc_carla", "npc_bruno", weapon="improvisada", rng=scripted(10, 2))
        self.assertEqual(res["rolls"][0]["modifier"], 0)
        self.sword("npc_carla", "intermediario", "deus_norte")
        res = combat.run_attack(self.reopen(), "npc_carla", "npc_bruno", weapon="improvisada", rng=scripted(10, 2))
        self.assertEqual(res["rolls"][0]["modifier"], 2)

    # ── técnicas (SM §20) ───────────────────────────────────────────────────────
    def test_light_strike_ignores_the_parry_of_a_lower_rank(self):
        self.sword("npc_bruno", "santo", "deus_espada", ["Golpe da Luz"])
        self.sword("npc_carla", "avancado", "deus_agua")
        res = self.hit("npc_bruno", "npc_carla", 10, 10, 10, apara=True, tecnica="Golpe da Luz")
        self.assertIn("Golpe da Luz", res["line"])
        self.assertNotIn("defense", res["rolls"][-1])
        self.assertIn("1x/combate", res["line"])  # o limite sai na linha ⚙️

    def test_dirty_check_ignores_the_school_ac(self):
        self.sword("npc_bruno", None, "deus_norte", ["Xeque Sujo"])
        self.sword("npc_carla", "intermediario", "deus_agua")
        res = self.hit("npc_bruno", "npc_carla", 10, 10, 4, tecnica="Xeque Sujo")
        self.assertEqual(res["rolls"][0]["dc"], 8)  # CA 10 da ficha − 2 da escola

    def test_rhythm_theft_rolls_double_advantage(self):
        """'Próximo ataque com vantagem dupla' (SM §20) = 3d20, o maior (Elven Accuracy do 5e)."""
        self.sword("npc_bruno", None, "deus_norte", ["Roubo de Ritmo"])
        res = self.hit("npc_bruno", "npc_carla", 5, 6, 7, 4, tecnica="Roubo de Ritmo")
        self.assertEqual(res["rolls"][0]["dice"], [5, 6, 7])
        self.assertEqual(res["rolls"][0]["kept"], 7)

    def test_defender_style_gives_advantage_on_the_parry(self):
        self.sword("npc_carla", "intermediario", None, ["Espelho d'Água"])
        res = self.hit("npc_bruno", "npc_carla", 15, 3, 18, apara=True, tecnica_alvo="Espelho d'Água")
        self.assertEqual(res["rolls"][-1]["dice"], [3, 18])
        self.assertNotIn("reação de npc_carla gasta", res["line"])  # all_reactions: apara a rodada inteira
        with self.assertRaises(EngineError):
            self.hit("npc_bruno", "npc_carla", 15, tecnica_alvo="Espelho d'Água")  # Estilo de quem defende só na defesa

    def test_spells_are_parried_only_with_spell_breaker(self):
        """O autor: quebrar feitiço é raro no mundo. Sem Quebra de Feitiço, ninguém apara feitiço."""
        with self.assertRaises(EngineError) as e:
            checks.run_check(self.reopen(), "npc_bruno", "CON", "ac:npc_carla", rank_of="fogo", apara=True, rng=scripted(15))
        self.assertEqual(e.exception.code, "PARRY_SPELL")
        self.sword("npc_carla", "intermediario", None, ["Quebra de Feitiço"])
        res = checks.run_check(self.reopen(), "npc_bruno", "CON", "ac:npc_carla", rank_of="fogo", apara=True, rng=scripted(15, 18))
        self.assertTrue(res["roll"]["defended"])  # feitiço 16 (15+0+1); aparar 20

    # ── proteger, defesa total ──────────────────────────────────────────────────
    def test_protector_parries_for_an_ally_in_reach(self):
        res = self.hit("npc_bruno", PC, 15, 16, apara=True, protetor="npc_carla")
        self.assertTrue(res["defended"])
        self.assertEqual(res["rolls"][-1]["actor"], "npc_carla")
        with self.assertRaises(EngineError) as e:
            self.hit("npc_bruno", PC, 15, apara=True, protetor="npc_davi")  # Davi está em Ars
        self.assertEqual(e.exception.code, "PROTECTOR_FAR")

    def test_total_defense_gives_advantage(self):
        res = self.hit("npc_bruno", "npc_carla", 15, 3, 16, apara=True, defesa_total=True)
        self.assertEqual(res["rolls"][-1]["dice"], [3, 16])

    # ── engajamento (13th Age, 5e Disengage) ────────────────────────────────────
    def encounter(self, bruno, carla):
        path = self.root / "campaigns" / CID / "world" / "encounter.json"
        path.write_bytes(json.dumps({"id": "enc_0001", "active": True, "round": 1, "order": ["npc_bruno", "npc_carla"],
                                     "participants": [{"id": "npc_bruno", "side": "a", "initiative": 10, "engaged": bruno},
                                                      {"id": "npc_carla", "side": "b", "initiative": 9, "engaged": carla}],
                                     "log": []}).encode("utf-8"))
        self.reopen()

    def test_melee_needs_engagement_and_zones_are_mutual(self):
        self.encounter([], [])
        with self.assertRaises(EngineError) as e:
            self.hit("npc_bruno", "npc_carla", 15)
        self.assertEqual(e.exception.code, "NOT_ENGAGED")
        self.hit("npc_bruno", "npc_carla", 15, 4, weapon="arco")  # à distância não precisa
        self.encounter(["npc_carla"], ["npc_bruno"])
        self.assertIn("oportunidade", self.hit("npc_bruno", "npc_carla", 15, 4, oportunidade=True)["line"])
        self.assertNotIn("ENGAGEMENT", [e["code"] for e in validate_campaign(self.reopen()).errors])
        self.encounter(["npc_carla"], [])
        self.assertIn("ENGAGEMENT", [e["code"] for e in validate_campaign(self.reopen()).errors])

    def test_move_and_strike_fit_in_one_round(self):
        """klein T000010 (SL-07): o lobo andou uma zona no turno e a mordida deu NOT_ENGAGED, porque o attack lia só o encounter
        gravado. Movimento e ação principal cabem na rodada (rules/combat.json#actions): a zona que o turno grava antes conta."""
        self.encounter([], [])
        moved = [{"id": "npc_bruno", "side": "a", "initiative": 10, "engaged": ["npc_carla"]},
                 {"id": "npc_carla", "side": "b", "initiative": 9, "engaged": ["npc_bruno"]}]
        tid = self.propose(intent={"type": "combat.attack"}, state_changes=[
            {"by": "world", "op": "set", "file": "world/encounter.json", "path": "participants", "value": moved, "reason": "anda uma zona"}])
        self.assertEqual(combat.run_attack(self.reopen(), "npc_bruno", "npc_carla", turn=tid, rng=scripted(15, 4), weapon="espada")["damage"], 6)
        with self.assertRaises(EngineError) as e:  # sem o turno, a zona gravada vale
            self.hit("npc_bruno", "npc_carla", 15)
        self.assertEqual(e.exception.code, "NOT_ENGAGED")

    # ── trava: mecânica sem leitor ──────────────────────────────────────────────
    def test_every_mechanic_key_has_a_reader(self):
        """Achado do Dev (2026-10-12): parry_advantage, counter_on_parry e feint_disarm_bonus estavam na regra e nenhum código
        os lia. Toda chave de mecânica de escola ou do catálogo de técnicas precisa aparecer no engine."""
        rules = json.loads((REPO / "universes/mushoku_tensei/rules/swordsmanship.json").read_text(encoding="utf-8"))
        keys = {k for s in rules["schools"].values() for k in s.get("mechanics", {})}
        keys |= {k for school in rules["techniques"].values() if isinstance(school, list) for t in school for k in t.get("mechanics", {})}
        engine = "".join(p.read_text(encoding="utf-8") for p in (REPO / "engine").glob("*.py"))
        self.assertEqual([k for k in sorted(keys) if not re.search(rf"[\"']{re.escape(k)}[\"']", engine)], [])

    def test_technique_vocabulary_accepts_the_new_flags(self):
        good = {"name": "Golpe Novo", "source": "tutor:npc_carla", "mechanics": {
            "advantage": {"when": "x", "counter": "y", "dice": 3}, "ignores_school_ac": True, "limit": "1x/combate"}}
        self.assertEqual(technique_issues(self.reopen(), good)[0], [])
        bad = dict(good, mechanics={"ignores_school_ac": 1, "advantage": {"when": "x", "counter": "y", "dice": 4}})
        self.assertEqual(len(technique_issues(self.reopen(), bad)[0]), 2)


if __name__ == "__main__":
    unittest.main()
