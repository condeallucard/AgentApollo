"""Fio de mistério: verdade antes das pistas, quadro visível e oráculo amarrado ao fio.

Regra: `rules/checks.json#mystery` (decisão do autor de 2026-10-12, `88334ff:dev/plano_fios_longos.md` P1, P2, P3, P5).
Achado klein_caelwyn T000165: o disco de Ithriel nunca teve verdade (9 de 10 oráculos deram NÃO) e o fio da flecha
vagou 40 turnos por uma pista lateral, achada por pescaria, sem o jogador ver a ligação.
"""

from __future__ import annotations

import copy
import itertools
import unittest

from support import SandboxCase, op

from engine import checks, oracle
from engine import dice as dice_mod
from engine.apply import apply_turn
from engine.errors import EngineError
from engine.memory import recap, recap_text
from engine.validate import validate_campaign

WHY = "a cena não diz e nada no estado aponta para um lado"
TID = "thread_poco"
MYSTERY = {
    "question": "Quem envenenou o poço do moinho?",
    "truth": {"statement": "O moleiro envenenou o próprio poço do moinho para vender a terra", "source": "D000001"},
    "revelations": [
        {"id": "R1", "text": "O veneno é raiz-de-lobo da horta do moleiro", "paths": ["horta", "boticário", "balde do poço"]},
        {"id": "R2", "text": "O moleiro deve dinheiro a um comprador de terras", "paths": ["livro do agiota", "taverna", "cartas"]},
        {"id": "R3", "text": "O comprador visitou o moinho na véspera", "anywhere": True},
    ],
    "open": [{"q": "De onde veio o veneno?", "link": "quem tinha o veneno à mão envenenou o poço"}],
}


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


class MysteryTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        self.board()

    def board(self, **changes) -> None:
        data = self.load("threads.json")
        data["threads"] = [t for t in data["threads"] if t["id"] != TID]
        mystery = {**copy.deepcopy(MYSTERY), **changes}
        data["threads"].append({"id": TID, "title": "O poço envenenado", "nature": "aventura", "status": "active",
                                "hook": "A água do moinho mata as galinhas", "related": [], "mystery": mystery,
                                "clock": {"segments": 6, "filled": 0, "cadence_days": 10, "next_tick_day": 162020}})
        self.c.write_now("threads.json", data)

    def codes(self) -> list[str]:
        return [w["code"] for w in validate_campaign(self.reopen()).warnings]

    def test_truth_names_its_means(self):
        """T-020 (autor, 26/11 e 29/11): a verdade nova diz o meio com fonte (cânone, id do estado ou o criado com rank e quem
        o tem ou vendeu). Medido: na don, o dragão atraído por um 'cristal-isca' sem registro no cânone. O fio antigo não muda."""
        def thread(**truth):
            return {"id": "thread_ponte", "title": "A ponte", "nature": "aventura", "status": "active", "hook": "h",
                    "related": [], "mystery": dict(copy.deepcopy(MYSTERY), truth={"statement": "A ponte caiu de propósito",
                                                                                   "source": "D000001", **truth})}
        add = lambda t: {"state_changes": [op("world", "append", "threads.json", "threads", t)]}
        self.assert_refused("MYSTERY_MEANS", **add(thread()))
        self.assert_refused("MYSTERY_MEANS", **add(thread(means=["npc_ninguem"])))
        self.assert_refused("MYSTERY_MEANS", **add(thread(means=[{"created": "cristal-isca", "rank": "S", "who": "npc_ninguem"}])))
        self.assert_refused("MYSTERY_MEANS", **add(thread(means=[{"created": "cristal-isca", "who": "npc_carla"}])))
        self.play(**add(thread(means=["npc_carla", {"created": "serra de lâmina fina", "rank": "D", "who": "npc_carla"}])))
        path = f"threads[id={TID}].mystery.revelations[id=R1].found"  # o fio de antes, sem means: a pista ainda anda
        self.play(facts=[{"statement": "a horta do moleiro"}], state_changes=[op("gm", "set", "threads.json", path, "@f0")])

    def test_mystery_is_born_with_its_truth(self):
        """P1: sem verdade fixada por dado ou fato (truth.source D/F/E/K), o mistério não se apresenta como mistério."""
        self.assertNotIn("MYSTERY_NO_TRUTH", self.codes())
        self.board(truth={"statement": "O moleiro envenenou o poço", "source": "decidi agora"})
        self.assertIn("MYSTERY_NO_TRUTH", self.codes())
        self.board(truth={})
        self.assertIn("MYSTERY_NO_TRUTH", self.codes())

    def test_revelation_found_points_to_a_fact_of_the_same_turn(self):
        """'@f<n>' só virava id em truth.source; em revelations[].found ficou
        gravado '@f1' literal, o validate não acusou, e o GM precisou de um meta.review para apontar o fato."""
        path = f"threads[id={TID}].mystery.revelations[id=R1].found"
        res = self.play(facts=[{"statement": "A raiz-de-lobo da horta do moleiro foi arrancada até a última"}],
                        state_changes=[op("gm", "set", "threads.json", path, "@f0")])
        rev = next(t for t in self.load("threads.json")["threads"] if t["id"] == TID)["mystery"]["revelations"][0]
        self.assertEqual(rev["found"], res["assigned"]["facts"][0])
        self.assert_refused("REF", facts=[{"statement": "um fato"}],
                            state_changes=[op("gm", "set", "threads.json", path.replace("R1", "R2"), "@f4")])
        self.assertNotIn("MYSTERY_BOARD", self.codes())
        self.board(revelations=[dict(MYSTERY["revelations"][0], found="@f1"), *MYSTERY["revelations"][1:]])
        self.assertIn("MYSTERY_BOARD", self.codes())  # gravado antes do conserto: o validate aponta

    def test_each_revelation_has_three_paths(self):
        """P2 (Three Clue Rule): um NÃO fecha um caminho, não o fio; revelação achada ou 'anywhere' não precisa."""
        self.assertNotIn("REVELATION_PATHS", self.codes())
        revs = copy.deepcopy(MYSTERY["revelations"])
        revs[0]["paths"] = ["horta", "boticário"]
        self.board(revelations=revs)
        self.assertIn("REVELATION_PATHS", self.codes())
        revs[0]["found"] = "F0001"
        self.board(revelations=revs)
        self.assertNotIn("REVELATION_PATHS", self.codes())

    def test_board_shows_one_to_three_linked_questions(self):
        """P3: com revelação por achar, o quadro tem de 1 a 3 perguntas abertas, cada uma com a ligação à central."""
        self.assertNotIn("MYSTERY_BOARD", self.codes())
        self.board(open=[])
        self.assertIn("MYSTERY_BOARD", self.codes())
        self.board(open=[{"q": "Quem comprou cavalos na primavera?"}])
        self.assertIn("MYSTERY_BOARD", self.codes())

    def test_oracle_serves_only_what_is_on_the_board(self):
        """P5: o oráculo do fio diz a que serve (R<n> ou Q<n>); pista lateral fora do quadro é recusada sem dado."""
        tid = self.propose()
        res = oracle.run_oracle(self.reopen(), "provavel", "Há marcas de bota na lama perto do balde?", why=WHY, turn=tid,
                                thread=TID, serves="Q1", rng=scripted(30))
        self.assertEqual((res["oracle"]["thread"], res["oracle"]["serves"]), (TID, "Q1"))
        self.assertIn("🧵 O poço envenenado · serve a Q1 De onde veio o veneno?", res["line"])
        before = len(dice_mod.read_log(self.c.root))
        for thread, serves, code in ((TID, "Q2", "ORACLE_SERVES"), (TID, None, "ORACLE_SERVES"),
                                     ("thread_nada", "R1", "ORACLE_THREAD")):
            with self.assertRaises(EngineError) as ctx:
                oracle.run_oracle(self.reopen(), "provavel", "Há cavalos novos na estrebaria?", why=WHY,
                                  thread=thread, serves=serves)
            self.assertEqual(ctx.exception.code, code)
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before, "consulta recusada não pode gastar dado")

    def test_truth_answers_before_the_oracle(self):
        """P1 + P5: pergunta do fio que toca a verdade é recusada mostrando a verdade ao GM; a verdade responde."""
        q = "O moleiro envenenou o próprio poço do moinho para vender a terra?"
        with self.assertRaises(EngineError) as ctx:
            oracle.run_oracle(self.reopen(), "incerto", q, why=WHY, thread=TID, serves="Q1")
        self.assertEqual(ctx.exception.code, "ORACLE_HAS_FACTS")
        self.assertIn(f"verdade de {TID}", str(ctx.exception))

    def test_fishing_without_thread_is_refused_before_the_dice(self):
        """P5 (decisão do autor de 2026-10-19, achado do replay da poda T000209): pergunta sem --thread que toca o quadro é
        recusada antes do d100 (ORACLE_FISHING); a de outro fio passa com --thread dele, mesmo sem quadro, e a de fio
        nenhum com --seen. A de fora do quadro passa sem nada."""
        q = "Há raiz-de-lobo na horta do moleiro, junto ao moinho?"
        before = len(dice_mod.read_log(self.c.root))
        with self.assertRaises(EngineError) as ctx:
            oracle.run_oracle(self.reopen(), "provavel", q, why=WHY, rng=scripted(30))
        self.assertEqual(ctx.exception.code, "ORACLE_FISHING")
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before, "consulta recusada não pode gastar dado")
        data = self.load("threads.json")
        data["threads"].append({"id": "thread_horta", "title": "A horta do moleiro", "status": "active", "hook": "…"})
        self.c.write_now("threads.json", data)
        res = oracle.run_oracle(self.reopen(), "provavel", q, why=WHY, thread="thread_horta", rng=scripted(30))
        self.assertEqual(res["oracle"]["thread"], "thread_horta")
        self.assertNotIn("serves", res["oracle"])
        with self.assertRaises(EngineError) as ctx:
            oracle.run_oracle(self.reopen(), "provavel", q, why=WHY, thread="thread_horta", serves="R1")
        self.assertEqual(ctx.exception.code, "ORACLE_SERVES")
        self.assertNotIn("thread", oracle.run_oracle(self.reopen(), "provavel", q, why=WHY, seen=True, rng=scripted(30))["oracle"])
        res = oracle.run_oracle(self.reopen(), "provavel", "Chove na vila amanhã de manhã?", why=WHY, rng=scripted(30))
        self.assertNotIn("fishing", res["oracle"])

    def test_exceptional_answer_says_what_to_write(self):
        """Recado nº 21 do Designer, §B: no T000120 da dante (D000061, 4 contra 70%) o Mestre não escreveu o 'mais' do SIM
        excepcional. A resposta excepcional diz, no ponto de uso, o que gravar na resolution; a comum não ganha a linha."""
        res = oracle.run_oracle(self.reopen(), "provavel", "Chove na vila amanhã de manhã?", why=WHY, rng=scripted(4))
        self.assertIn("escreva na resolution qual é o mais", res["line"])
        res = oracle.run_oracle(self.reopen(), "provavel", "Venta na vila amanhã de manhã?", why=WHY, rng=scripted(30))
        self.assertNotIn("escreva na resolution", res["line"])

    def test_dead_scenes_until_the_board_moves(self):
        """P4+P6 (checks.json#mystery.dead_scenes = 2): cena do fio (oráculo --thread ou intent.thread) sem mudança no quadro
        é cena morta; duas seguidas avisam THREAD_STALE (a próxima entrega a revelação por outro caminho). Cena fora do
        fio não conta; achar uma revelação zera. Achado klein_caelwyn T000081/T000083: o disco deu duas cenas em nada."""
        tid = self.propose()
        oracle.run_oracle(self.reopen(), "provavel", "Há pegadas perto do balde de manhã?", why=WHY, turn=tid,
                          thread=TID, serves="R1", rng=scripted(90))
        apply_turn(self.reopen(), tid)
        self.assertNotIn("THREAD_STALE", self.codes())
        self.play()
        self.assertNotIn("THREAD_STALE", self.codes(), "cena fora do fio não é cena morta do fio")
        self.play(intent={"thread": TID})
        self.assertIn("THREAD_STALE", self.codes())
        self.play(intent={"thread": TID}, state_changes=[op("world", "set", "threads.json",
                                                            f"threads[id={TID}].mystery.revelations[id=R1].found", "F0001")])
        self.assertNotIn("THREAD_STALE", self.codes())

    def test_dead_scenes_with_every_revelation_found_ask_for_the_open_question(self):
        """Quadro com as 3 revelações achadas, duas cenas mortas, e o aviso
        pedia 'a próxima revelação', que não existe. Sem revelação por achar, pede avanço numa pergunta aberta ou um passo
        rumo à verdade (o mundo age); quadro abaixo do máximo pode ganhar revelação nova ligada a uma pergunta."""
        self.board(revelations=[{**r, "found": f"F000{i}"} for i, r in enumerate(MYSTERY["revelations"], 1)])
        self.play(intent={"thread": TID})
        self.play(intent={"thread": TID})
        stale = next(w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "THREAD_STALE")
        self.assertNotIn("próxima revelação", stale)
        self.assertIn("pergunta aberta", stale)

    def test_scene_of_the_thread_is_inferred_from_who_is_in_it(self):
        """Decisão do autor (2026-10-27
        cego): sem intent.thread, o turno que põe em cena alguém só do fio (pessoa do 'about' de um fato do fio) é cena
        do fio. Quem está no related de outro fio ativo (o pai em toda cena) e o PC não ancoram."""
        facts = self.load("world/facts.json", {"facts": []})
        facts["facts"].append({"id": "F0900", "statement": "Bruno comprou a raiz-de-lobo", "about": ["npc_bruno"], "tags": [TID]})
        self.c.write_now("world/facts.json", facts)
        bruno = [{"npc": "npc_bruno", "decision": "desconversa sobre o poço", "uses_knowledge": [], "perceived": []}]
        carla = [{"npc": "npc_carla", "decision": "fala da feira", "uses_knowledge": [], "perceived": []}]
        self.play(npc_decisions=bruno)
        self.play(npc_decisions=carla)
        self.assertNotIn("THREAD_STALE", self.codes(), "Carla não é do fio")
        self.play(npc_decisions=bruno)
        self.assertIn("THREAD_STALE", self.codes())
        threads = self.load("threads.json")
        next(t for t in threads["threads"] if t["id"] == "th_lobos")["related"] = ["npc_bruno"]
        self.c.write_now("threads.json", threads)
        self.assertNotIn("THREAD_STALE", self.codes(), "Bruno também é de outro fio ativo: não ancora este")

    def test_recap_shows_the_board(self):
        """P3: o recap mostra a pergunta, as perguntas abertas com a ligação, o que falta achar e a verdade marcada só GM."""
        text = recap_text(recap(self.reopen()))
        self.assertIn("❓ Quem envenenou o poço do moinho?", text)
        self.assertIn("→ Q1 De onde veio o veneno? — quem tinha o veneno à mão envenenou o poço", text)
        self.assertIn("⋯ por achar: R1, R2, R3", text)
        self.assertIn("🔒 verdade (só o GM, nunca na narração): O moleiro envenenou", text)


if __name__ == "__main__":
    unittest.main()
