"""Montador de turno (`turn add`): o GM monta o registro por pedaços, cada lote validado na hora.

Regras: o `apply` é o único que grava estado e valida (AGENTS.md §4, §7); o montador só edita o turno
proposto, e a validação do lote é o próprio `apply` sem gravar (b85dd9d:dev/plano_montador_turno.md §2). Decisões do
autor (2026-10-18): lote com erro é recusado inteiro; o engine preenche `perceived`, local e ator do evento e o
PV de ficha nova (SM §6). As recusas testadas são as medidas na klein_caelwyn (docs/research/turn_builder.md §1).
"""

from __future__ import annotations

import contextlib
import io
import json
import sys

from support import PC, SandboxCase, character

from engine import cli
from engine import turns
from engine.apply import ValidationFailed, apply_turn
from engine.errors import EngineError
from engine.knowledge import knowledge_ids, knowledge_of


class TurnBuilderTest(SandboxCase):
    def new(self, text: str = "pergunto ao Bruno pelos lobos") -> tuple[str, str]:
        tid, _ = turns.new_turn(self.c, text, "social.talk")
        return tid, f"turns/{tid}.json"

    def refused(self, lines: list) -> list[dict]:
        """O lote é recusado e o arquivo do turno fica byte a byte como estava (decisão do autor: recusa o lote)."""
        tid, rel = self.new()
        before = (self.c.root / rel).read_bytes()
        with self.assertRaises(ValidationFailed) as ctx:
            turns.add_pieces(self.c, lines)
        self.assertEqual(before, (self.c.root / rel).read_bytes(), "lote recusado alterou o turno")
        self.assertEqual(self.c.staged_files(), [])
        turns.discard_turn(self.c, tid)
        return ctx.exception.report.errors

    def test_batch_builds_a_turn_the_apply_accepts(self):
        tid, rel = self.new()
        k = sorted(knowledge_ids(self.c, "npc_bruno"))[0]
        res = turns.add_pieces(self.c, [
            "# comentário não é pedaço",
            "op inc pc_ana money.copper -5 --reason 'rules/economy.json#coins (gorjeta)'",
            'event social "Ana pergunta a Bruno pelos lobos" --witnesses npc_bruno,npc_carla',
            f'npc npc_bruno "conta o que ouviu do moleiro" --uses {k}',
            'know npc_carla "Ana anda atrás dos lobos" --about pc_ana --source deduced --confidence medium',
            'fact "os lobos descem pelo vau ao anoitecer" --about loc_vila --tags lobos',
            'menu "Ir ao vau" "Falar com Carla" "Pedir ajuda a Bruno" "Voltar à praça" "Esperar a noite"',
            "set resolution 'Bruno fala; ninguém resiste'",
            "set time.advance_minutes 10",
            "set scene.present pc_ana,npc_bruno,npc_carla",
            "set mentions pc_ana,npc_bruno,npc_carla,loc_vila",
            "set narrative 'Bruno coça a barba.'",
        ])
        self.assertEqual((res["turn"], res["added"], res["events"], res["pending"]), (tid, 11, ["@0"], []))
        turn = self.c.load(rel)
        op = turn["state_changes"][0]
        self.assertEqual((op["file"], op["by"], op["value"]), (f"entities/characters/{PC}.json", "gm", -5))
        self.assertEqual(op["reason"], "rules/economy.json#coins (gorjeta)")  # '#' no meio da linha não é comentário
        ev = turn["events"][0]
        self.assertEqual((ev["location"], ev["actors"]), ("loc_vila", [PC]))  # local da cena, ator do turno
        self.assertEqual(turn["npc_decisions"][0]["perceived"], ["@0"])  # o evento em que ele está, não um E… adivinhado
        self.assertEqual(turn["menu"]["free"], "6. Outra ação (descreva)")
        self.assertEqual(turn["scene"]["present"], [PC, "npc_bruno", "npc_carla"])
        self.assertEqual(turn["time"]["advance_minutes"], 10)
        apply_turn(self.reopen(), tid)
        self.assertEqual(self.char()["money"]["copper"], 995)
        self.assertIn("os lobos descem pelo vau ao anoitecer", json.dumps(self.load("world/facts.json"), ensure_ascii=False))

    def test_defaults_do_not_depend_on_piece_order(self):
        """Achado do replay (dev/playtest/montador_replay.py): o evento escrito antes do `set scene.location` levava o
        local velho da cena. Os padrões saem no fim do lote: local = o da cena do turno, perceived = os eventos dele."""
        tid, rel = self.new("vou para a mata com Bruno")
        turns.add_pieces(self.c, ['npc npc_bruno "segue Ana até a mata"',
                                  'event travel "Ana e Bruno vão para a mata" --actors pc_ana,npc_bruno',
                                  'event world "a feira enche a praça" --offscreen --location loc_vila',
                                  "set scene.location loc_mata"])
        turn = self.c.load(rel)
        self.assertEqual([e.get("location") for e in turn["events"]], ["loc_mata", "loc_vila"])
        self.assertEqual(turn["npc_decisions"][0]["perceived"], ["@0"])

    def test_refused_batch_names_the_line_and_whose_knowledge_it_is(self):
        """NPC só usa o que sabe (AGENTS.md §13.4). Medido: 15 recusas NPC_UNKNOWN_KNOWLEDGE, o K era de outro ou
        ainda não existia (o id que o turno ia dar). A mensagem diz qual dos dois e a linha do pedaço."""
        secret = next(i["id"] for i in knowledge_of(self.c, "npc_davi") if i.get("secret"))
        event = 'event social "Ana fala com Bruno" --witnesses npc_bruno'
        errs = self.refused([event, f'npc npc_bruno "age pelo segredo de Davi" --uses {secret}'])
        self.assertEqual([e["code"] for e in errs], ["NPC_UNKNOWN_KNOWLEDGE"])
        self.assertIn("linha 2", errs[0]["message"])
        self.assertIn("npc_davi", errs[0]["message"])
        errs = self.refused([event, 'npc npc_bruno "lembra do que Ana disse" --uses K9999'])
        self.assertIn("ainda não existe", errs[0]["message"])

    def test_measured_refusals_are_caught_at_the_piece(self):
        """Cada recusa medida na klein_caelwyn sai no lote que a causou, com nada gravado."""
        wrong_hp = character("npc_eva", location="loc_vila")
        wrong_hp["stats"]["hp"] = {"current": 30, "max": 30}
        cases = [
            ("SCHEMA", ['event magic "Ana conjura uma bolha"'], "social"),  # tipo inventado; a mensagem lista os válidos
            ("REF", ['event social "Ana fala" --witnesses npc_bruno', 'npc npc_bruno "olha" --perceived "cabelo branco"'], "@n"),
            ("NPC_DID_NOT_PERCEIVE", ['event social "Ana cochicha com Bruno" --witnesses npc_bruno',
                                      'npc npc_carla "reage ao cochicho" --perceived @0'], "linha 2"),
            ("REF", ['know npc_carla "Bruno contou do moleiro" --source told'], "via"),
            ("PERMISSION", ["op set world/facts.json facts []"], "facts"),
            ("HP_DERIVED", [["op", "create", "npc_eva", json.dumps(wrong_hp)]], "linha 1"),
            ("TITLE_UNGRANTED", ['op append pc_ana titles "Guardiã da Vila"'], "concedido"),
        ]
        for code, lines, hint in cases:
            with self.subTest(code=code, lines=lines):
                errs = self.refused(lines)
                self.assertIn(code, [e["code"] for e in errs])
                self.assertIn(hint, " ".join(e["message"] for e in errs))

    def test_new_sheet_gets_the_derived_hp(self):
        """PV de ficha nova é conta da regra (SM §6; rules/attributes.json#derived.hp_max), não número do GM:
        sem PV, o engine põe a fórmula pela VIT ou o piso do rank (medido: 6 recusas HP_DERIVED)."""
        eva = character("npc_eva", attrs={"VIT": 14}, location="loc_vila")
        santa = character("npc_irene", location="loc_vila", disciplines={"agua": "santo"})
        for sheet in (eva, santa):
            del sheet["stats"]["hp"]
        tid, rel = self.new("conheço Eva e Irene")
        turns.add_pieces(self.c, [["op", "create", "npc_eva", json.dumps(eva)], ["op", "create", "npc_irene", json.dumps(santa)]])
        values = [op["value"]["stats"]["hp"] for op in self.c.load(rel)["state_changes"]]
        floor = self.u.rules("attributes")["derived"]["hp_max"]["rank_floor"]["santo"]
        self.assertEqual(values, [{"max": 14, "current": 14}, {"max": floor, "current": floor}])
        apply_turn(self.reopen(), tid)
        self.assertEqual(self.char("npc_eva")["stats"]["hp"]["max"], 14)

    def test_hand_written_error_is_pending_not_blocking(self):
        """O JSON à mão continua valendo (plano §2): erro que já estava no turno sai como pendente e não barra o
        pedaço que não tem nada com ele; o apply segue sendo o portão."""
        tid = self.propose(intent={"type": "social.talk"},
                           events=[{"type": "magic", "summary": "x", "actors": [PC], "location": "loc_vila"}])
        res = turns.add_pieces(self.c, ['menu a b c d e'])
        self.assertEqual([e["code"] for e in res["pending"]], ["SCHEMA"])
        self.assertEqual(self.c.load(f"turns/{tid}.json")["menu"]["options"], ["a", "b", "c", "d", "e"])
        self.assertEqual(turns.add_pieces(self.c, ['set events[0].type social'])["pending"], [])

    def test_guards(self):
        with self.assertRaises(EngineError) as ctx:
            turns.add_pieces(self.c, ["menu a b c d e"])
        self.assertEqual(ctx.exception.code, "NO_PROPOSED_TURN")  # o montador nunca cria turno: isso é do turn new
        self.new()
        for line, hint in (("set rolls []", "check"), ("event social x --extra {quebrado", "linha 1"),
                           ("feitiço agua", "op"), ("op set pc_ana", "valor"), ("op set carroça x 1", "pc_"),
                           ('event social "sem fim', "linha 1"), ("set narrative --from nao_existe.md", "nao_existe.md")):
            with self.subTest(line=line):
                with self.assertRaises(EngineError) as ctx:
                    turns.add_pieces(self.c, [line])
                self.assertEqual(ctx.exception.code, "BAD_PIECE")
                self.assertIn(hint, ctx.exception.message)

    def test_cli_takes_one_piece_in_argv_or_many_in_stdin(self):
        self.new()
        root = str(self.c.root)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(["turn", "add", root, "event", "social", "Ana acena para Bruno", "--witnesses", "npc_bruno", "--json"])
        env = json.loads(out.getvalue())
        self.assertEqual((code, env["ok"], env["data"]["events"]), (0, True, ["@0"]))
        old, sys.stdin = sys.stdin, io.StringIO('npc npc_bruno "acena de volta"\n\nset narrative oi\n')
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["turn", "add", root]), 0)
        finally:
            sys.stdin = old
        turn = self.reopen().load(f"turns/{turns.next_turn_id(self.c)}.json")
        self.assertEqual((turn["npc_decisions"][0]["perceived"], turn["narrative"]), (["@0"], "oi"))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["turn", "add", root, "event", "magic", "x"]), 1)
