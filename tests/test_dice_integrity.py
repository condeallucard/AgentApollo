"""Dados verificáveis: o agente não escolhe o resultado.

Regras: rolagem "engine" precisa existir em dice/log.jsonl; rolagem de pool
precisa bater com dice/pool.txt; total e grau são recomputados pelas regras;
rolagem de tools/roll ou à mão é aceita com aviso de "não verificável"
(gm/dice.md).
"""

from __future__ import annotations

import itertools
import shutil
import subprocess
import unittest

from support import PC, REPO, SandboxCase

from engine import checks
from engine import dice as dice_mod
from engine.apply import ValidationFailed, apply_turn


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


class RollAuditTest(SandboxCase):
    def rolled_turn(self, **kw):
        tid = self.propose()
        checks.run_check(self.reopen(), PC, "INT", "threat:D", turn=tid, **kw)
        return tid

    def tamper(self, tid, **changes):
        rel = f"turns/{tid}.json"
        c = self.reopen()
        turn = c.load_copy(rel)
        turn["rolls"][0].update(changes)
        c.write_now(rel, turn)

    def refused(self, tid):
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        return ctx.exception.report.codes()

    def test_world_fact_roll_names_the_base_of_its_range(self):
        """Laudo do Designer, j3 T07: "2d4 mortos em serviço" sem o porquê do 2d4; na klein, 14 vezes (1d4 prisioneiros).
        A faixa também é escolha; decisão do autor (2026-11-02): roll --why, e sem ele um aviso."""
        def codes(**kw):
            tid = self.propose()
            checks.run_roll(self.reopen(), "2d4", purpose="mortos em serviço", turn=tid, rng=scripted(2), **kw)
            return [w["code"] for w in apply_turn(self.reopen(), tid)["warnings"]]

        self.assertIn("ROLL_RANGE_UNSOURCED", codes())
        self.assertNotIn("ROLL_RANGE_UNSOURCED", codes(why="1.800 guardas em dois anos de paz: poucos, nunca zero"))

    def test_unsourced_roll_cannot_become_damage(self):
        """dante T000128: "12d8+10" inventado para a Hoffnung, rolado sem --why, virou inc hp, e o aviso ficou "formalmente".
        Medido nas mesas: o único dano assim. O dado livre que fere PV leva a fonte (--why) ou o apply recusa."""
        def turn(**kw):
            tid = self.propose(intent={"type": "combat.attack"})
            checks.run_roll(self.reopen(), "1d6", purpose="lasca no fio", turn=tid, rng=scripted(3), **kw)
            c = self.reopen()
            t = c.load_copy(f"turns/{tid}.json")
            t["state_changes"] = [{"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "stats.hp.current",
                                   "value": -3, "reason": "roll:r1"}]
            c.write_now(f"turns/{tid}.json", t)
            return tid

        tid = turn(why="armadilha de agulha: rules/x#armadilha, 1d6")
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertIn("ROLL_DAMAGE_UNSOURCED", self.refused(turn()))

    def test_engine_roll_is_accepted(self):
        tid = self.rolled_turn(rng=scripted(11))
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        log = dice_mod.read_log(self.c.root)
        self.assertEqual(len(log), 1)

    def test_invented_result_is_refused(self):
        tid = self.rolled_turn(rng=scripted(3))
        self.tamper(tid, dice=[19], kept=19, total=21, margin=9, degree="success")
        self.assertIn("ROLL_UNVERIFIED", self.refused(tid))

    def test_wrong_math_is_refused(self):
        tid = self.rolled_turn(rng=scripted(11))
        self.tamper(tid, total=30)
        self.assertIn("ROLL_MATH", self.refused(tid))

    def test_wrong_degree_is_refused(self):
        tid = self.rolled_turn(rng=scripted(5))  # 5 + 2 = 7 vs 12: falha
        self.tamper(tid, degree="success")
        self.assertIn("ROLL_DEGREE", self.refused(tid))

    def test_pool_roll_is_checked_against_the_pool(self):
        tid = self.rolled_turn(use_pool=True)
        rel = f"turns/{tid}.json"
        roll = self.reopen().load(rel)["rolls"][0]
        self.assertEqual(roll["source"], "pool#0001")
        self.assertEqual(roll["dice"], [dice_mod.read_pool(self.c.root)[1][20]])
        self.assertEqual(self.reopen().load("dice/cursor.json")["next"], 2)
        fake = 1 + roll["dice"][0] % 20
        self.tamper(tid, dice=[fake], kept=fake, total=fake + 2, margin=None, degree=None)
        self.assertIn("ROLL_UNVERIFIED", self.refused(tid))

    def test_hidden_roll_is_refused(self):
        """AGENTS §8: rolar, não gostar, apagar e rolar de novo é escolher o dado — o log denuncia."""
        tid = self.rolled_turn(rng=scripted(2))
        checks.run_check(self.reopen(), PC, "INT", "threat:D", turn=tid, rng=scripted(19))
        rel = f"turns/{tid}.json"
        c = self.reopen()
        turn = c.load_copy(rel)
        turn["rolls"] = turn["rolls"][1:]  # some com o 2 e fica o 19
        c.write_now(rel, turn)
        self.assertIn("ROLL_HIDDEN", self.refused(tid))

    def test_unverifiable_sources_only_warn(self):
        tid = self.propose(rolls=[{"actor": PC, "formula": "1d20+2", "dice": [12], "kept": 12, "modifier": 2, "total": 14,
                                   "dc": 12, "degree": "success", "source": "tools/roll"}])
        res = apply_turn(self.c, tid)
        self.assertIn("ROLL_UNVERIFIABLE", [w["code"] for w in res["warnings"]])

    def test_unknown_source_is_refused(self):
        tid = self.propose(rolls=[{"formula": "1d20", "dice": [20], "kept": 20, "modifier": 0, "total": 20, "source": "minha_cabeca"}])
        self.assertIn("ROLL_SCHEMA", self.refused(tid))

    def test_log_is_append_only_and_numbered(self):
        for _ in range(3):
            checks.run_roll(self.c, "1d6")
        ids = list(dice_mod.read_log(self.c.root))
        self.assertEqual(ids, ["D000001", "D000002", "D000003"])


class RollRefTest(SandboxCase):
    """AGENTS §8: operação que cita a rolagem (reason 'roll:<id>') grava exatamente o que o dado deu."""

    def damage_turn(self, *values, expr="2d8"):
        tid = self.propose(intent={"type": "combat.attack"})
        c = self.reopen()
        for v in values:
            checks.run_roll(c, expr, turn=tid, purpose="dano", rng=scripted(v), why="rules/combat.json#weapon_damage")  # dano livre leva a fonte
        return tid

    def hit(self, tid, value, reason):
        rel = f"turns/{tid}.json"
        c = self.reopen()
        turn = c.load_copy(rel)
        turn["state_changes"] = [{"by": "rules", "op": "inc", "file": "entities/characters/npc_bruno.json",
                                  "path": "stats.hp.current", "value": value, **({"reason": reason} if reason else {})}]
        c.write_now(rel, turn)
        return tid

    def refused(self, tid):
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        return ctx.exception.report.codes()

    def test_damage_must_match_the_cited_roll(self):
        tid = self.hit(self.damage_turn(3), -12, "roll:r1")  # 2d8 = 3+3 = 6
        self.assertIn("ROLL_REF", self.refused(tid))
        self.hit(tid, -6, "roll:r1")
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char("npc_bruno")["stats"]["hp"]["current"], 8)

    def test_sum_and_halving(self):
        tid = self.hit(self.damage_turn(2, 4), -5, "roll:r1+r2/2")  # (4 + 8) / 2 = 6
        self.assertIn("ROLL_REF", self.refused(tid))
        self.hit(tid, -6, "roll:r1+r2/2")
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_damage_beyond_zero_is_lost(self):
        """checks.json#death_saves: PV 0 = caído; o excesso do dano não vira PV negativo."""
        tid = self.hit(self.damage_turn(8), -14, "roll:r1")  # 2d8 = 16; Bruno tem 14 PV
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char("npc_bruno")["stats"]["hp"]["current"], 0)
        self.play(state_changes=[{"by": "rules", "op": "set", "file": "entities/characters/npc_bruno.json", "path": "stats.hp.current", "value": 14}])
        tid = self.hit(self.damage_turn(8), -10, "roll:r1")  # para em 4, não em 0: menos que o dado é invenção
        self.assertIn("ROLL_REF", self.refused(tid))

    def test_citing_a_missing_roll_is_refused(self):
        tid = self.hit(self.damage_turn(3), -6, "roll:r9")
        self.assertIn("ROLL_REF", self.refused(tid))

    def test_unsourced_damage_in_combat_only_warns(self):
        tid = self.hit(self.damage_turn(3), -6, None)
        res = apply_turn(self.reopen(), tid)
        self.assertIn("DAMAGE_UNSOURCED", [w["code"] for w in res["warnings"]])


class PortableRollerTest(unittest.TestCase):
    """tools/roll: rolador POSIX para jogar sem Python."""

    @unittest.skipIf(shutil.which("sh") is None, "sem sh")
    def test_tools_roll(self):
        # o sh do Git no Windows, frio e com a suíte paralela, passou de 20 s (12 de 12 numa rodada); o teto só pega travamento
        out = subprocess.run(["sh", str(REPO / "tools" / "roll"), "2d6+1"], capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("2d6+1", out.stdout)
        total = int(out.stdout.strip().split("=")[-1].split()[0])
        self.assertTrue(3 <= total <= 13)
        out = subprocess.run(["sh", str(REPO / "tools" / "roll"), "1d20", "adv"], capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        bad = subprocess.run(["sh", str(REPO / "tools" / "roll"), "banana"], capture_output=True, text=True, timeout=120)
        self.assertNotEqual(bad.returncode, 0)


if __name__ == "__main__":
    unittest.main()
