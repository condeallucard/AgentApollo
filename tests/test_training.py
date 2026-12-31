"""Relógio de treino (rules/progression.json#training_clock; arquivo/playtest:dev/playtest/bench_escala.py P4).

Um teste por semana: d20 + mod (espada: maior de FOR/AGI; magia: INT) + bônus do rank contra CD 10 fixa; a
folga enche o relógio (falha desconta, piso 0) e o marco fecha em 50·(n+1)². O marco vira +1 atributo ou
técnica com origem 'treino:<arte>', e o gasto baixa os pendentes no mesmo turno. O apply refaz a conta pelos
dados anexados: relógio que não bate com o dado, ou gasto sem marco pendente, é recusado.
"""

from __future__ import annotations

import itertools
import json
import unittest

from support import CID, PC, SandboxCase, character, create, op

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
        self.assertEqual(res["clock"], {"progress": 0, "marcos": 1, "pendentes": 1, "hours_at": 0})
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char()["training"]["agua"]["clock"], {"progress": 0, "marcos": 1, "pendentes": 1, "hours_at": 0})
        tid, res = self.train(14, 20)  # o 2º custa 200: 14 semanas dão 196
        self.assertEqual(res["clock"], {"progress": 196, "marcos": 1, "pendentes": 1, "hours_at": 0})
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

    def test_output_lines_pass_the_narration_audit(self):
        """O train gravava o d20 e só imprimia 🏋️/⚙️, sem a linha 🎲 com o total
        que a auditoria pede (ROLLS), e o 🏋️ levava o id do ator (NO_IDS). Copiadas para a narração, as linhas passam."""
        from engine import narration

        tid, res = self.train(2, 20, 7)
        self.assertNotIn(PC, res["line"].split("🏋️")[1].split("\n")[0])
        turn = {**self.reopen().load(f"turns/{tid}.json"), "narrative": res["line"]}
        got = {ch["code"]: ch["ok"] for ch in narration.audit_turn(self.c, turn)["checks"]}
        self.assertEqual((got["ROLLS"], got["NO_IDS"]), (True, True), res["line"])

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


class TrainingYieldTest(SandboxCase):
    """Multiplicadores do treino (rules/progression.json#multipliers, clock_factor): o reencarnado criança rende em dobro
    (SM §5-A item 1), Crescimento Acelerado rende em dobro (SM XI-4), e os dois juntos dão ×4 (decisão do autor, 2026-10-12).
    Só a folga positiva multiplica; a falha desconta igual. Ana: INT 14 (+2) e água intermediário (+2) → d20+4 vs CD 10."""

    def sheet(self, year, season="primavera", origin="reincarnated", traits=()):
        path = self.root / "campaigns" / CID / PCF
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["profile"].update(origin=origin, birth={"year": year, "season": season, "day": 1})
        doc["abilities"]["traits"] = [{"id": t, "name": t} for t in traits]
        path.write_bytes(json.dumps(doc, ensure_ascii=False, indent=2).encode("utf-8"))
        meta = self.root / "campaigns" / CID / "campaign.json"
        doc = json.loads(meta.read_text(encoding="utf-8"))
        doc.setdefault("config", {})["background"] = {"previous_life": "contador", "profile": "especialista", "domains": ["contabilidade"]}
        meta.write_bytes(json.dumps(doc, ensure_ascii=False, indent=2).encode("utf-8"))
        self.reopen()

    def train(self, weeks, *dice):
        tid = self.propose(intent={"type": "training.art"})
        res = checks.run_train(self.reopen(), PC, "agua", weeks, turn=tid, rng=scripted(*dice))
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])  # o apply refaz a conta com o mesmo fator
        return res

    def test_reincarnated_child_yields_double(self):
        self.sheet(445)  # 5 anos em K450
        self.assertEqual(self.train(4, 10)["clock"]["progress"], 32)  # folga 4 × 2, quatro semanas

    def test_blessing_stacks_to_four_in_childhood(self):
        self.sheet(445, traits=["crescimento_acelerado"])
        self.assertEqual(self.train(4, 10)["clock"], {"progress": 0, "marcos": 1, "pendentes": 1, "hours_at": 0})  # 16 por semana, 64 ≥ 50

    def test_native_child_trains_plain_and_grown_reincarnated_yields_one_and_a_half(self):
        """Decisão do autor (2026-10-31): o reencarnado segue mais rápido que o nativo depois da
        infância (multipliers.reencarnado_alma, ×1,5 a partir dos 10 anos; a fração cai)."""
        self.sheet(445, origin="native")
        self.assertEqual(self.train(4, 10)["clock"]["progress"], 16)
        self.sheet(440)  # 10 anos: a infância acabou
        self.assertEqual(self.train(4, 10)["clock"]["progress"], 16 + 4 * 6)  # folga 4 × 1,5

    def test_failure_is_not_multiplied(self):
        self.sheet(445)
        self.assertEqual(self.train(2, 20, 1)["clock"]["progress"], 23)  # +14 × 2 = 28, depois −5 sem fator

    def test_scene_hours_become_a_due_week(self):
        """Treino em cena soma horas; 20 h desde o último engine train = uma semana devida (decisão do autor, 2026-10-12;
        achado do Dev: as 19 h do Klein nunca chegaram ao relógio)."""
        from engine.validate import validate_campaign

        def due():
            return [w for w in validate_campaign(self.reopen()).warnings if w["code"] == "TRAINING_WEEK_DUE"]

        self.play(state_changes=[op("rules", "set", PCF, "training.agua", {"hours": 19, "target_rank": "avancado", "tutor": None})])
        self.assertEqual(due(), [])
        self.play(state_changes=[op("rules", "inc", PCF, "training.agua.hours", 3, reason="treino em cena")])
        self.assertEqual(len(due()), 1)
        self.train(1, 10)  # a semana devida vira teste e consome 20 h
        self.assertEqual(due(), [])
        self.assertEqual(self.char()["training"]["agua"]["clock"]["hours_at"], 20)

    def test_teacher_hours_follow_the_teaching_rate(self):
        """O SM §36 só diz o que o aluno ganha. Decisão do autor
        (2026-10-19): quem ensina soma na própria arte, inteiro fazendo a forma ao lado, metade só corrigindo; a regra das
        horas em cena aponta para lá, onde o GM a procura ao somar horas."""
        prog = self.u.rules("progression")
        rates = prog["tutor"]["teaching_hours"]
        self.assertEqual((rates["rate_practice"], rates["rate_correcting"]), (1, 0.5))
        self.assertIn("#tutor.teaching_hours", prog["training_clock"]["hours_rule"])

    def test_tutor_doubles_and_self_taught_counts_as_tutor(self):
        """A Mila (+7) levava 27 semanas ao 2º marco e
        o tutor não contava no relógio. Tutor de rank maior na arte dobra a folga (multipliers.tutor); o autodidata
        (mechanics.self_taught) rende assim sozinho, e os dois não somam. O apply refaz a conta pelo tutor do registro."""
        self.sheet(430, origin="native")
        for cid, rank in (("npc_roxy", "avancado"), ("npc_par", "intermediario")):
            self.play(intent={"type": "creation.npc"},
                      state_changes=[create("rules", f"entities/characters/{cid}.json", character(cid, disciplines={"agua": rank}))])
        tid = self.propose(intent={"type": "training.art"})
        with self.assertRaises(EngineError) as ctx:  # o par do mesmo rank não é tutor
            checks.run_train(self.reopen(), PC, "agua", 4, turn=tid, tutor="npc_par", rng=scripted(10))
        self.assertEqual(ctx.exception.code, "TUTOR_RANK")
        res = checks.run_train(self.reopen(), PC, "agua", 4, turn=tid, tutor="npc_roxy", rng=scripted(10))
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(res["clock"]["progress"], 32)  # folga 4 × 2
        self.assertIn("tutor", res["line"])
        self.sheet(430, origin="native", traits=["mestre_de_todas_as_artes"])  # self_taught pelo catálogo
        self.assertEqual(self.train(1, 10)["clock"]["progress"], 32 + 8)
        tid = self.propose(intent={"type": "training.art"})
        res = checks.run_train(self.reopen(), PC, "agua", 1, turn=tid, tutor="npc_roxy", rng=scripted(10))
        self.assertEqual(res["clock"]["progress"], 40 + 8)  # autodidata com tutor: ×2, não ×4

    def test_tenth_birthday_mid_training_ends_the_double(self):
        self.sheet(440, season="verao")  # faz 10 anos no dia 90 do ano: semanas 0–12 dobram, 13–19 não
        self.assertEqual(self.train(20, 7)["clock"]["progress"], 13 * 2 + 7)  # folga 1 por semana


class TrainingRoutineTest(SandboxCase):
    """Rotina de treino (rules/progression.json#training_clock.routine; decisão do autor, 2026-10-27:
    28 dias sem treino porque ninguém lembrou de gravar): cada dia que fecha soma as horas sozinho."""

    def setUp(self):
        super().setUp()
        self.play(state_changes=[op("rules", "set", PCF, "training.agua", {"hours": 0, "routine": 3})])

    def hours(self):
        return self.char()["training"]["agua"]["hours"]

    def test_each_day_that_closes_adds_the_routine(self):
        from engine.turns import advance_time

        self.play(time={"advance_minutes": 120})  # o dia não fecha: nada
        self.assertEqual(self.hours(), 0)
        res = advance_time(self.reopen(), 2 * 1440)
        self.assertIn("TRAINING_ROUTINE", [w["code"] for w in res["warnings"]])
        self.assertEqual(self.hours(), 6)

    def test_day_already_trained_and_pause_do_not_add(self):
        self.play(state_changes=[op("rules", "inc", PCF, "training.agua.hours", 2, reason="treino em cena")])
        self.play(time={"advance_minutes": 1440})  # o dia de hoje já teve o treino da cena
        self.assertEqual(self.hours(), 2)
        self.play(time={"advance_minutes": 1440}, state_changes=[op("rules", "set", PCF, "training.agua.routine", 0)])
        self.play(time={"advance_minutes": 1440})
        self.assertEqual(self.hours(), 2)

    def test_scene_training_without_hours_warns(self):
        """don_asura T000111: «treina o Erik por uma hora», sem hora gravada; o Mestre achou que o relógio era só de semanas."""
        def codes(res):
            return [w["code"] for w in res["warnings"]]

        intent = {"summary": "Ana treina o Bruno por uma hora na praça"}
        self.assertIn("TRAINING_SCENE_UNRECORDED", codes(self.play(intent=intent)))
        self.assertNotIn("TRAINING_SCENE_UNRECORDED", codes(self.play(intent=intent, state_changes=[
            op("rules", "inc", PCF, "training.agua.hours", 1, reason="treino:agua")])))
        self.assertNotIn("TRAINING_SCENE_UNRECORDED", codes(self.play(intent={"summary": "Ana marca o treino com o Bruno"})))
        self.assertNotIn("TRAINING_SCENE_UNRECORDED", codes(self.play(intent=intent, state_changes=[  # shaka T000055: o set da 1ª hora
            op("rules", "set", PCF, "training", {**self.c.character(PC)["training"], "espada": {"hours": 5}}, reason="treino:espada")])))

    def test_the_first_hours_of_an_art_say_the_set(self):
        """shaka T000055: o inc em training.<arte>.hours sem a arte recusava sem dizer que o set cria o caminho."""
        with self.assertRaises(ValidationFailed) as ctx:
            self.play(state_changes=[op("rules", "inc", PCF, "training.espada.hours", 5, reason="treino:espada")])
        err = next(e for e in ctx.exception.report.errors if e["code"] == "PATH_NOT_FOUND")
        self.assertIn("op set no mesmo caminho", err["message"])
        self.play(state_changes=[op("rules", "set", PCF, "training.espada.hours", 5, reason="treino:espada")])
        self.assertEqual(self.c.character(PC)["training"]["espada"]["hours"], 5)

    def test_routine_above_the_offscreen_cap_is_refused(self):
        self.assert_refused("TRAINING_ROUTINE", state_changes=[op("rules", "set", PCF, "training.agua.routine", 5)])


if __name__ == "__main__":
    unittest.main()
