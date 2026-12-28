"""Montador de turno (`turn add`): o GM monta o registro por pedaços, cada lote validado na hora.

Regras: o `apply` é o único que grava estado e valida (AGENTS.md §4, §7); o montador só edita o turno
proposto, e a validação do lote é o próprio `apply` sem gravar (b85dd9d:dev/plano_montador_turno.md §2). Decisões do
autor (2026-10-18): lote com erro é recusado inteiro; o engine preenche `perceived`, local e ator do evento e o
PV de ficha nova (SM §6). As recusas testadas são as medidas na klein_caelwyn.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys

from support import PC, SandboxCase, character

from engine import cli
from engine import lookup, turns
from engine.apply import ValidationFailed, apply_turn, piece_key_errors
from engine.errors import EngineError
from engine.knowledge import knowledge_ids, knowledge_of
from engine.ops import apply_op
from engine.apply_base import turn_rel
from engine.validate import turn_seal, validate_campaign


class TurnBuilderTest(SandboxCase):
    def new(self, text: str = "procuro com o Bruno o rastro dos lobos") -> tuple[str, str]:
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
            'event social "Ana pergunta a Bruno pelos lobos" --witnesses npc_bruno,npc_carla --importance 3',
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

    def test_the_batch_shows_the_new_state_warning_before_the_prose(self):
        """DEV-20261202-SL-23 (klein T000073): o lote sem narração parava na falta dela e o aviso do estado novo (o OVERLOADED
        de 444 kg, 66 cristais × 6,6 kg) só aparecia depois do apply, com o turno passado. O turn add o mostra já."""
        self.new()
        res = turns.add_pieces(self.c, ["op append pc_ana inventory.carried "
                                        """'{"id": "item_pedra", "name": "Pedras", "qty": 66, "weight_kg": 6.6}' --reason 'achado'"""])
        msg = " ".join(w["message"] for w in res["warnings"] if w["code"] == "OVERLOADED")
        self.assertIn("item_pedra 66 × 6.6 kg (weight_kg é por unidade)", msg)

    def test_defaults_do_not_depend_on_piece_order(self):
        """Achado do replay (arquivo/playtest:dev/playtest/montador_replay.py): o evento escrito antes do `set scene.location` levava o
        local velho da cena. Os padrões saem no fim do lote: local = o da cena do turno, perceived = os eventos dele."""
        tid, rel = self.new("vou para a mata com Bruno")
        turns.add_pieces(self.c, ['npc npc_bruno "segue Ana até a mata"',
                                  'event travel "Ana e Bruno vão para a mata" --actors pc_ana,npc_bruno --importance 3',
                                  'event world "a feira enche a praça" --offscreen --location loc_vila --importance 3',
                                  "set scene.location loc_mata"])
        turn = self.c.load(rel)
        self.assertEqual([e.get("location") for e in turn["events"]], ["loc_mata", "loc_vila"])
        self.assertEqual(turn["npc_decisions"][0]["perceived"], ["@0"])

    def test_repeated_flag_sums_list_and_refuses_single(self):
        """DEV-20261125-02 (giraud T000061): `--motive desejo --motive G2` gravava só G2, calado, e o apply avisava
        DESIRE_UNSHOWN. A flag de lista repetida soma (como o --refused); a de valor único repetida recusa."""
        tid, rel = self.new()
        turns.add_pieces(self.c, ['event social "Ana acena" --witnesses npc_bruno --importance 3',
                                  'event social "Ana sorri" --witnesses npc_bruno --importance 3',
                                  'npc npc_bruno "segue Ana" --motive desejo --motive plano --perceived @0 --perceived=@1'])
        d = self.c.load(rel)["npc_decisions"][0]
        self.assertEqual((d["motive"], d["perceived"]), (["desejo", "plano"], ["@0", "@1"]))
        with self.assertRaises(EngineError) as ctx:
            turns.add_pieces(self.c, ['npc npc_bruno "olha" --keeps "um" --keeps "dois"'])
        self.assertEqual(ctx.exception.code, "BAD_PIECE")
        self.assertIn("--keeps repetido", ctx.exception.message)

    def test_set_of_nested_id_list_takes_ids(self):
        """Achado dante_silbern T000043: 'set events[3].witnesses npc_marta' gravou texto onde o evento tem lista e o lote
        caiu com TypeError (can only concatenate str to list). Campo que já é lista recebe ids separados por vírgula; o
        evento escrito à mão com texto ali recusa legível (SCHEMA), sem exceção."""
        tid, rel = self.new()
        turns.add_pieces(self.c, ['event social "Ana fala com Bruno" --witnesses npc_bruno --importance 3',
                                  "set events[0].witnesses npc_bruno,npc_carla"])
        self.assertEqual(self.c.load(rel)["events"][0]["witnesses"], ["npc_bruno", "npc_carla"])
        turns.add_pieces(self.c, ["set events[0].witnesses npc_carla"])
        self.assertEqual(self.c.load(rel)["events"][0]["witnesses"], ["npc_carla"])
        turns.discard_turn(self.c, tid)
        self.assert_refused("SCHEMA", events=[{"type": "social", "summary": "Ana fala com Bruno", "actors": ["pc_ana"],
                                               "witnesses": "npc_bruno", "importance": 3}])

    def test_set_of_one_object_into_a_list_refuses_on_the_line(self):
        """Achado dante_silbern T000201: 'set memory.persistent {…}' (um objeto, não a lista) caiu com
        BAD_INPUT AttributeError, sem linha nem formato. A recusa diz a linha e o --append; o --append grava;
        o turno escrito à mão com o objeto recusa no apply (SCHEMA), sem exceção. E T000200: 'menu … --free'
        sem texto dá a livre de sempre."""
        item = {"kind": "promise", "text": "Ana jura guardar a vila", "importance": 5}
        tid, rel = self.new()
        with self.assertRaises(EngineError) as ctx:
            turns.add_pieces(self.c, [["set", "memory.persistent", json.dumps(item)]])
        self.assertEqual(ctx.exception.code, "BAD_PIECE")
        self.assertIn("linha 1", ctx.exception.message)
        self.assertIn("--append", ctx.exception.message)
        turns.add_pieces(self.c, [["set", "memory.persistent", json.dumps(item), "--append"],
                                  'menu "Ir ao vau" "Falar com Carla" "Voltar à praça" --free'])
        turn = self.c.load(rel)
        self.assertEqual(turn["memory"]["persistent"], [item])
        self.assertEqual(turn["menu"]["free"], "4. Outra ação (descreva)")
        turns.discard_turn(self.c, tid)
        self.assert_refused("SCHEMA", memory={"episodic": "jura", "persistent": item, "resolve_persistent": [], "chronicle": None})

    def test_bare_list_value_refuses(self):
        """giraud_ashton T000021–T000028: 'set … faction_ids [fac_x]' sem aspas virou o texto "[fac_x]", e a Ingrid saiu da
        Igreja sem ninguém ver (4 de 4 valores assim no histórico, todos errados). A recusa diz o JSON certo."""
        tid, rel = self.new()
        with self.assertRaises(EngineError) as ctx:
            turns.add_pieces(self.c, [["op", "set", "entities/characters/npc_bruno", "faction_ids", "[fac_x]"]])
        self.assertEqual(ctx.exception.code, "BAD_PIECE")
        self.assertIn('[\\"fac_x\\"]', json.dumps(ctx.exception.message))
        turns.add_pieces(self.c, [["op", "set", "entities/characters/npc_bruno", "faction_ids", '["fac_x"]']])
        self.assertEqual(self.c.load(rel)["state_changes"][0]["value"], ["fac_x"])
        turns.discard_turn(self.c, tid)

    def test_piece_refusal_says_where_to_go(self):
        """Leva 109, medido nas recusas BAD_PIECE das mesas: `event … --public` sem texto (11 vezes), o caminho /c/… do
        Git Bash no --from e a flag que o pedaço não tem (`know --type`, `npc --offscreen`), repetidos lote após lote. O
        --public sozinho vale o resumo; a flag errada traz as que valem e a que o Mestre quis dizer."""
        tid, rel = self.new()
        turns.add_pieces(self.c, ['event social "Ana grita na praça" --public --importance 3'])
        self.assertEqual(self.c.load(rel)["events"][0]["public_summary"], "Ana grita na praça")
        for piece, want in (('know npc_bruno "Ana gritou" --source told --type told', "--type → o como soube é o --source"),
                            ('npc npc_bruno "olha" --offscreen', "--offscreen → o fora de cena é do evento"),
                            ('npc npc_bruno "olha" --perceved @0', "--perceved → --perceived")):
            with self.assertRaises(EngineError) as ctx:
                turns.add_pieces(self.c, [piece])
            self.assertIn(want, ctx.exception.message)
            self.assertIn("aceita --", ctx.exception.message)
        if os.name == "nt":
            note = self.root / "nota.txt"
            note.write_text("Bruno ouviu", encoding="utf-8")
            posix = "/" + note.as_posix()[0].lower() + note.as_posix()[2:]
            turns.add_pieces(self.c, [["set", "resolution", "--from", posix]])
            self.assertEqual(self.c.load(rel)["resolution"], "Bruno ouviu")

    def test_persistent_memory_keeps_tags_and_refuses_unknown_keys(self):
        """O apply descartava calado o que não era do formato: as tags da dante (T000191, T000197, T000201) e o about da
        klein (T000187–T000195). As tags ficam e o `engine find` acha a memória por elas; outra chave recusa (SCHEMA)."""
        item = {"kind": "promise", "text": "Ana jura guardar a vila", "importance": 5, "tags": ["juramento"]}
        self.play(memory={"episodic": "jura", "persistent": [item], "resolve_persistent": [], "chronicle": None})
        self.c = self.reopen()
        self.assertEqual(self.c.load("memory/persistent.json")["items"][-1]["tags"], ["juramento"])
        self.assertEqual([m["text"] for m in lookup.find(self.c, "juramento")["memory"]], ["Ana jura guardar a vila"])
        mid = self.c.load("memory/persistent.json")["items"][-1]["id"]  # o perdido se devolve pelo amend, só acrescentando
        self.play(memory={"episodic": "lembra", "persistent": [], "resolve_persistent": [], "chronicle": None,
                          "amend": [{"id": mid, "note": "o que o apply descartou", "tags": ["juramento", "vila"], "related": ["npc_bruno"]}]})
        got = next(m for m in self.reopen().load("memory/persistent.json")["items"] if m["id"] == mid)
        self.assertEqual((got["tags"], got["related"], got["text"]), (["juramento", "vila"], ["npc_bruno"], item["text"]))
        self.c = self.reopen()
        self.assert_refused("SCHEMA", memory={"episodic": "jura", "persistent": [dict(item, about=["npc_bruno"])],
                                              "resolve_persistent": [], "chronicle": None})

    def test_refused_batch_names_the_line_and_whose_knowledge_it_is(self):
        """NPC só usa o que sabe (AGENTS.md §13.4). Medido: 15 recusas NPC_UNKNOWN_KNOWLEDGE, o K era de outro ou
        ainda não existia (o id que o turno ia dar). A mensagem diz qual dos dois e a linha do pedaço."""
        secret = next(i["id"] for i in knowledge_of(self.c, "npc_davi") if i.get("secret"))
        event = 'event social "Ana fala com Bruno" --witnesses npc_bruno --importance 3'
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
        low_ac = character("npc_eva", attrs={"AGI": 16}, location="loc_vila")  # leva 287: a ficha nova do MT nasce na conta (13)
        low_ac["stats"]["ac"] = 10
        cases = [
            ("SCHEMA", ['event magic "Ana conjura uma bolha" --importance 3'], "social"),  # tipo inventado; a mensagem lista os válidos
            ("REF", ['event social "Ana fala" --witnesses npc_bruno --importance 3', 'npc npc_bruno "olha" --perceived "cabelo branco"'], "@n"),
            ("NPC_DID_NOT_PERCEIVE", ['event social "Ana cochicha com Bruno" --witnesses npc_bruno --importance 3',
                                      'npc npc_carla "reage ao cochicho" --perceived @0'], "linha 2"),
            ("REF", ['know npc_carla "Bruno contou do moleiro" --source told'], "via"),
            ("PERMISSION", ["op set world/facts.json facts []"], "facts"),
            ("HP_DERIVED", [["op", "create", "npc_eva", json.dumps(wrong_hp)]], "linha 1"),
            ("AC_DERIVED", [["op", "create", "npc_eva", json.dumps(low_ac)]], "grave stats.ac 13"),
            ("TITLE_UNGRANTED", ['op append pc_ana titles "Guardiã da Vila"'], "concedido"),
        ]
        for code, lines, hint in cases:
            with self.subTest(code=code, lines=lines):
                errs = self.refused(lines)
                self.assertIn(code, [e["code"] for e in errs])
                self.assertIn(hint, " ".join(e["message"] for e in errs))

    def test_wrong_piece_is_fixed_without_hand_editing_the_json(self):
        """O `turn add` só acrescentava; o rumor com o @n errado foi
        corrigido no JSON à mão. `set` aceita caminho com índice, `drop` tira o pedaço e renumera o @n dos seguintes, e a
        saída lista todos os eventos do turno com o @n."""
        tid, rel = self.new("conto à vila o que houve")
        res = turns.add_pieces(self.c, ['event social "Ana fala com Bruno na praça" --witnesses npc_bruno --importance 3',
                                        'event world "a feira enche a praça" --offscreen --location loc_vila --importance 3',
                                        'event social "Carla escuta tudo da janela" --witnesses npc_carla --importance 3',
                                        'rumor "Ana anda atrás dos lobos" --origin loc_vila --event @0'])
        self.assertEqual(res["refs"][2], "@2 social «Carla escuta tudo da janela»")
        turns.add_pieces(self.c, ["set rumors[0].about_event @2"])
        self.assertEqual(self.c.load(rel)["rumors"][0]["about_event"], "@2")
        turns.add_pieces(self.c, ["drop events[1]", "npc npc_carla \"conta à vizinha\""])
        turn = self.c.load(rel)
        self.assertEqual([e["summary"] for e in turn["events"]], ["Ana fala com Bruno na praça", "Carla escuta tudo da janela"])
        self.assertEqual(turn["rumors"][0]["about_event"], "@1")  # renumerado com o evento
        self.assertEqual(turn["npc_decisions"][0]["perceived"], ["@1"])
        with self.assertRaises(EngineError) as ctx:  # quem cita o pedaço tirado recusa o lote
            turns.add_pieces(self.c, ["drop events[1]"])
        self.assertIn("cita @1", ctx.exception.message)
        with self.assertRaises(EngineError):
            turns.add_pieces(self.c, ["drop events[9]"])
        turns.add_pieces(self.c, ['event social "um erro" --witnesses npc_bruno --importance 3', "drop events[2]", "set narrative 'Carla conta.'"])
        self.assertEqual(len(self.c.load(rel)["events"]), 2)  # tirado no mesmo lote em que entrou
        apply_turn(self.reopen(), tid)

    def test_set_refuses_a_field_outside_the_turn_and_drop_takes_an_optional_one_out(self):
        """Achado giraud_ashton T000010: `set profile.desire_match NÃO` criou `profile` no topo do turno e o `drop profile`
        recusava; a saída foi o `turn reset`. O set recusa o campo fora do turno (dizendo o parecido) e o drop tira o campo
        opcional do topo, ou o que um set antigo deixou; o do esqueleto do turno fica."""
        tid, rel = self.new()
        with self.assertRaises(EngineError) as ctx:
            turns.add_pieces(self.c, ["set profile.desire_match NÃO"])
        self.assertEqual(ctx.exception.code, "BAD_PIECE")
        self.assertIn("op set", ctx.exception.message)
        with self.assertRaises(EngineError) as ctx:
            turns.add_pieces(self.c, ["set narative 'x'"])
        self.assertIn("é 'narrative'", ctx.exception.message)
        self.assertNotIn("profile", self.c.load(rel))
        turns.add_pieces(self.c, ["set skip_requested 'pula para a manhã'", "drop skip_requested"])
        self.assertNotIn("skip_requested", self.c.load(rel))
        turn = self.c.load(rel)  # o turno que já tinha o campo solto (o T000010) se conserta pelo montador
        turn["profile"] = {"desire_match": "NÃO"}
        self.c.write_now(rel, turn)
        turns.add_pieces(self.c, ["drop profile"])
        self.assertNotIn("profile", self.c.load(rel))
        with self.assertRaises(EngineError):
            turns.add_pieces(self.c, ["drop narrative"])
        turns.discard_turn(self.c, tid)

    def test_unknown_piece_key_refuses_and_drop_takes_a_key_out(self):
        """Achado dante_silbern T000215: `set events[0].public "<texto>"` gravou a chave solta `public` no evento (a do
        formato é `public_summary`), o apply passou calado e o `drop` não a tirava. A chave fora do formato recusa na linha
        do set, no --extra e no turno escrito à mão (SCHEMA), dizendo o nome certo; `drop <campo>[n].<chave>` a tira.
        Medido nas duas mesas: só esse `public` e o `source` de 7 fatos da klein, que o apply descartava calado."""
        tid, rel = self.new()
        turns.add_pieces(self.c, ['event social "Ana fala com Bruno" --witnesses npc_bruno --importance 3'])
        with self.assertRaises(EngineError) as ctx:
            turns.add_pieces(self.c, ["set events[0].public 'Ana fala alto'"])
        self.assertEqual(ctx.exception.code, "BAD_PIECE")
        self.assertIn("linha 1", ctx.exception.message)
        self.assertIn("'public_summary'", ctx.exception.message)
        with self.assertRaises(EngineError):
            turns.add_pieces(self.c, ["set knowledge_changes[0].item.crenca 'x'"])
        with self.assertRaises(ValidationFailed) as ctx:
            turns.add_pieces(self.c, ['event social "Ana grita" --importance 3 --extra \'{"public": "Ana grita"}\''])
        self.assertIn("é 'public_summary'", ctx.exception.report.errors[0]["message"])
        self.assertIn("linha 1", ctx.exception.report.errors[0]["message"])
        turn = self.c.load(rel)  # o turno que já tinha a chave solta (o T000215) se conserta pelo montador
        turn["events"][0]["public"] = "Ana fala alto"
        self.c.write_now(rel, turn)
        with self.assertRaises(EngineError):
            turns.add_pieces(self.c, ["drop events[0].nada"])
        turns.add_pieces(self.c, ["drop events[0].public", "set events[0].public_summary 'Ana fala alto'", "set narrative 'Ana fala.'"])
        self.assertEqual(self.c.load(rel)["events"][0], {"type": "social", "summary": "Ana fala com Bruno", "witnesses": ["npc_bruno"],
                                                          "importance": 3, "public_summary": "Ana fala alto",
                                                          "actors": [PC], "location": "loc_vila"})
        turns.discard_turn(self.c, tid)
        event = {"type": "social", "summary": "Ana fala", "actors": [PC], "witnesses": ["npc_bruno"], "importance": 3}
        self.assert_refused("SCHEMA", events=[dict(event, public="Ana fala")])
        fact = {"statement": "o vau seca no verão", "about": ["loc_vila"], "source": "npc_bruno"}
        self.assert_refused("SCHEMA", facts=[fact])
        self.assertIn("é 'by'", piece_key_errors({"facts": [fact]})[0])  # quem fixou o fato, como a klein queria
        self.assert_refused("SCHEMA", knowledge_changes=[{"holder": "npc_bruno", "item": {"belief": "Ana fala", "about": [PC],
                                                                                          "source": "witnessed", "crenca": "x"}}])
        self.play(events=[dict(event, public_summary="Ana fala")])  # o formato inteiro passa

    def test_public_takes_the_summary_text_not_a_flag(self):
        """`--public true` gravava "true" como resumo público."""
        with self.assertRaises(EngineError) as ctx:
            self.new()
            turns.add_pieces(self.c, ['event social "Ana fala com Bruno" --witnesses npc_bruno --public true --importance 3'])
        self.assertIn("resumo público", ctx.exception.message)

    def test_event_needs_an_importance(self):
        """Decisão do autor (2026-10-31): sem ela tudo caía no 3 e a crônica (6+) parava; a dante deixou de gravar em 120 de
        218 eventos desde o T141, a klein grava em 341 de 341."""
        tid, rel = self.new()
        for line in ('event social "Ana fala com Bruno" --witnesses npc_bruno',
                     'event social "Ana fala com Bruno" --witnesses npc_bruno --importance 11'):
            with self.assertRaises(EngineError) as ctx:
                turns.add_pieces(self.c, [line])
            self.assertEqual(ctx.exception.code, "EVENT_IMPORTANCE")
        turns.add_pieces(self.c, ['event social "Ana fala com Bruno" --witnesses npc_bruno --extra \'{"importance": 6}\''])
        self.assertEqual(self.reopen().load(rel)["events"][0]["importance"], 6)

    def test_narration_audit_comes_before_the_seal_and_the_menu_is_appended(self):
        """O MENU só acusava depois do apply, com o turno selado. Decisão do
        autor (2026-10-24): o turn add mostra a auditoria antes; o apply só acrescenta o menu no fim de uma narração sem
        linha numerada, e menu diferente do gravado é só aviso."""
        menu = 'menu "Ir ao vau" "Falar com Carla" "Pedir ajuda a Bruno" "Voltar à praça" "Esperar a noite"'
        tid, rel = self.new()
        res = turns.add_pieces(self.c, [menu, "set narrative 'Bruno coça a barba, olha a estrada e diz que os lobos vêm do vau.'"])
        self.assertNotIn("MENU", " ".join(w["message"] for w in res["warnings"] if w["code"] == "NARRATION"))
        self.assertIn("MENU_APPENDED", [w["code"] for w in res["warnings"]])
        res = apply_turn(self.reopen(), tid)
        text = self.reopen().load(rel)["narrative"]
        self.assertTrue(text.startswith("Bruno coça a barba"))
        self.assertTrue(text.endswith("4. Voltar à praça\n5. Esperar a noite\n6. Outra ação (descreva)"))
        tid, rel = self.new("e agora?")
        res = turns.add_pieces(self.c, [menu, "set narrative 'Bruno espera.\n\n1. Ir ao vau\n2. Falar com a Carla'"])
        self.assertIn("MENU: faltam", " ".join(w["message"] for w in res["warnings"] if w["code"] == "NARRATION"))
        apply_turn(self.reopen(), tid)
        self.assertTrue(self.reopen().load(rel)["narrative"].endswith("2. Falar com a Carla"))  # menu diferente: o texto fica

    def test_old_rumor_piece_takes_days_ago_or_a_day(self):
        """Rumor antigo pelo montador, --since -N (dias atrás) ou o dia."""
        tid, rel = self.new("o que se conta na vila")
        today = self.c.today()
        turns.add_pieces(self.c, ['rumor "Uma luz azul caiu na estrada" --origin loc_vila --since -40',
                                  f'rumor "O moinho é assombrado" --origin loc_vila --since {today - 400}',
                                  "set narrative 'A vila conta.'"])
        apply_turn(self.reopen(), tid)
        self.assertEqual([r["started_day"] for r in self.reopen().load("world/rumors.json")["rumors"][-2:]], [today - 40, today - 400])

    def test_time_spans_follow_the_calendar(self):
        """4 anos contados como 1460 dias num ano de 360. O --since e o schedule
        aceitam semanas, estações e anos, e o engine converte pelo rules/calendar.json do universo."""
        cal = self.u.calendar()
        tid, rel = self.new("o que se conta na vila")
        today = self.c.today()
        turns.add_pieces(self.c, ['rumor "A Noite das Flechas Azuis" --origin loc_vila --since "-4 anos"',
                                  'schedule "+2 estações" "A feira grande"', 'schedule "+3 semanas" "O casamento"'])
        turn = self.c.load(rel)
        self.assertEqual(turn["rumors"][0]["started_day"], today - 4 * int(cal["days_per_year"]))
        self.assertEqual([o["value"]["day"] for o in turn["state_changes"]], [today + 2 * int(cal["days_per_season"]), today + 21])
        for line in ('rumor "x" --origin loc_vila --since "+2 anos"', 'schedule -3 "x"', 'schedule "dois anos" "x"'):
            with self.subTest(line=line), self.assertRaises(EngineError):
                turns.add_pieces(self.c, [line])

    def test_turn_new_warns_of_several_actions_before_rolling(self):
        """Quatro ações numa fala, e o TURN_LARGE só veio com o oráculo e os
        casts já no turno. O turn new avisa antes de rolar (decisão do autor: avisar antes, não depois)."""
        self.assertEqual(turns.actions_in("(1) Peço para ver o peito. (2) Conjuro: — Kirchenlied. (3) Aceito. (4) Durmo."), 4)
        self.assertEqual(turns.actions_in("ataco o lobo com 2d8 e 3 flechas às 3. Depois volto"), 1)
        for text, hint in (("(1) vejo o peito (2) curo (3) durmo", True), ("vejo o peito", False)):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                cli.main(["turn", "new", str(self.c.root), "--input", text, "--type", "social.talk"])
            self.assertEqual("✂️ 3 ações" in out.getvalue(), hint)
            turns.discard_turn(self.reopen(), turns.next_turn_id(self.reopen()))

    def test_memory_amend_appends_on_a_new_turn(self):
        """`set memory.amend --append '{…}'`, a forma do engine/README.md, dava
        BAD_OP (o turno novo não tinha a lista)."""
        self.play(memory={"episodic": "jura", "persistent": [{"kind": "promise", "text": "Ana jura guardar a vila", "importance": 5}],
                          "resolve_persistent": [], "chronicle": None})
        self.c = self.reopen()
        mid = self.c.load("memory/persistent.json")["items"][-1]["id"]
        tid, rel = self.new("lembro do juramento")
        turns.add_pieces(self.c, [["set", "memory.amend", json.dumps({"id": mid, "note": "a vila é Vila de Teste"}), "--append"]])
        self.assertEqual(self.c.load(rel)["memory"]["amend"], [{"id": mid, "note": "a vila é Vila de Teste"}])

    def test_remove_takes_an_object_key_out(self):
        """`op remove` num campo de objeto pedia lista e 'match'; sem match, tira
        a chave (docs/state_format.md); campo que não existe é PATH_NOT_FOUND."""
        doc = {"traits": [{"id": "usurpacao", "locked": {"until": "marco:medio"}, "kind": "supreme"}]}
        new, before, after = apply_op(doc, {"op": "remove", "path": "traits[id=usurpacao].locked"})
        self.assertEqual((new["traits"][0], before, after), ({"id": "usurpacao", "kind": "supreme"}, {"until": "marco:medio"}, None))
        self.assertIn("locked", doc["traits"][0])  # a operação trabalha numa cópia
        with self.assertRaises(EngineError) as ctx:
            apply_op(new, {"op": "remove", "path": "traits[id=usurpacao].locked"})
        self.assertEqual(ctx.exception.code, "PATH_NOT_FOUND")
        with self.assertRaises(EngineError) as ctx:  # a lista inteira nunca sai por engano: lista sem match é recusada
            apply_op(doc, {"op": "remove", "path": "traits"})
        self.assertEqual(ctx.exception.code, "BAD_OP")

    def test_rumor_schedule_and_thread_pieces(self):
        """Rumor, agendado e fio só entravam com JSON por set/op, e o id
        do agendado o GM inventava. As peças montam o mesmo registro; o engine dá o id SCH, o dia (+N) e o próximo tique do fio,
        e o '@n' do rumor vira o evento deste turno."""
        tid, rel = self.new("conto na praça como os lobos fugiram")
        today = self.c.today()
        turns.add_pieces(self.c, [
            'event social "Ana conta na praça como os lobos fugiram" --witnesses npc_bruno --importance 3',
            'rumor "A moça da vila espantou os lobos sozinha" --origin loc_vila --about pc_ana --event @0',
            'schedule +3 "O moleiro paga a dívida" --at manhã --location loc_vila --actors npc_bruno --agenda',
            f'schedule {today + 400} "A feira de outono"',
            'thread th_lobos "Os lobos voltam" --nature aventura --hook "a matilha perdeu o vau" --clock 4 --cadence 10',
            "set narrative 'A praça escuta.'",
        ])
        res = apply_turn(self.reopen(), tid)
        c = self.reopen()
        self.assertEqual(c.load("world/rumors.json")["rumors"][-1]["about_event"], res["assigned"]["events"][0])
        sch = c.load("agent_state/world.json")["scheduled"]
        self.assertEqual([(s["id"], s["day"], s.get("at")) for s in sch[1:]], [("SCH0002", today + 3, "manhã"), ("SCH0003", today + 400, None)])
        self.assertEqual(sch[1]["event"], {"type": "world", "location": "loc_vila", "actors": ["npc_bruno"]})
        thread = c.load("threads.json")["threads"][-1]
        self.assertEqual(thread["clock"], {"segments": 4, "filled": 0, "cadence_days": 10, "next_tick_day": today + 10})
        # cabeçalho do turno (decisão do autor, 2026-10-18): o engine monta; no 📅 só o que o PC sabe (--agenda)
        head = turns.header_line(c, {"time": {"advance_minutes": 30}})
        self.assertRegex(head, r"^📍 Vila de Teste · 🕰️ Dia \d+ da \w+ de K\d+, [\w -]+ · 📅 O moleiro paga a dívida \(dia \d+ da \w+, manhã\)$")
        self.assertNotIn("feira", head.lower())
        # o 🧭 do turn add conta o agendado do próprio lote (j3 T000018): o novo com --agenda e o agenda posto num antigo
        tid, _ = self.new()
        res = turns.add_pieces(self.c, ['schedule +1 "A eleição das chaves" --at noite --agenda',
                                        "op set agent_state/world.json scheduled[id=SCH0003].agenda true --reason 'a feira é pública'"])
        self.assertIn("A eleição das chaves", res["header"])
        self.assertIn("A feira de outono", res["header"])
        # o 📅 narrado à mão contra o do estado, pela contagem (j3 T09–T12; a klein parafraseia o texto)
        agenda = lambda r: [w["message"] for w in r["warnings"] if "AGENDA" in w["message"]]  # noqa: E731
        res = turns.add_pieces(self.c, ["set narrative '📍 Vila · 📅 o moleiro · a eleição\n\nA praça escuta.'"])
        self.assertTrue(agenda(res) and "estado tem 3" in agenda(res)[0])
        res = turns.add_pieces(self.c, ["set narrative '📍 Vila · 📅 o moleiro · a eleição · a feira\n\nA praça escuta.'"])
        self.assertFalse(agenda(res))
        self.new()
        for line in ('schedule amanhã "x"', 'schedule +1 "x" --at almoço'):
            with self.assertRaises(EngineError):
                turns.add_pieces(self.c, [line])
        with self.assertRaises(ValidationFailed):  # natureza fora da lista: o validate do fio recusa o lote
            turns.add_pieces(self.c, ['thread th_x "X" --nature romance --hook "y"'])
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            cli.main(["turn", "add", "--help"])
        self.assertIn("schedule <dia|+N|", out.getvalue())

    def test_npc_contest_with_deadline_is_rolled_by_the_engine_without_the_pc(self):
        """Disputa entre NPCs com prazo (Nemesis), decisões do autor
        (2026-10-22): o GM marca o que está em jogo (schedule --contest <caso> --actors a,b; caso da lista de
        rules/checks.json#contests); no prazo, sem o PC, o engine rola com a ficha dos dois, semente fixa pelo id (refazer o
        apply não rerrola e nada vai ao dice/log), põe o vencedor no evento e deixa a pendência ao GM."""
        from engine.checks import run_contest
        from engine.dice import read_log

        for line in ('schedule +2 "o posto" --contest esgrima --actors npc_bruno,npc_carla',
                     'schedule +2 "o posto" --contest debate --actors npc_bruno'):
            tid, _ = self.new()
            with self.assertRaises(EngineError):
                turns.add_pieces(self.c, [line])
            turns.discard_turn(self.c, tid)
        tid, _ = self.new()
        turns.add_pieces(self.c, ['schedule +2 "O posto de sargento da vila" --contest debate --actors npc_bruno,npc_carla',
                                  "set narrative 'Bruno e Carla vão ao conselho.'"])
        apply_turn(self.reopen(), tid)
        sch = self.reopen().load("agent_state/world.json")["scheduled"][-1]
        self.assertEqual(sch["contest"], "debate")
        logged = len(read_log(self.c.root))
        res = turns.advance_time(self.reopen(), 3 * 1440, note="três dias passam")
        c = self.reopen()
        ev = [e for rel in c.listdir("events") for e in c.load(rel)["events"] if e.get("contest")][0]
        line = run_contest(c, "npc_bruno", "debate", "npc_carla", seed=sch["id"])["line"]
        self.assertEqual(ev["contest"]["line"], line)  # a mesma semente, o mesmo dado
        self.assertRegex(ev["summary"], r"(vence|empatam).* na disputa \(debate\): O posto de sargento da vila")
        self.assertTrue(ev["offscreen"])
        self.assertTrue(any(p.startswith(f"Disputa {sch['id']}") and "grave o que muda" in p for p in res["world_tick"]["pending"]))
        self.assertEqual(len(read_log(c.root)), logged)
        bad = {"id": "SCH0098", "day": c.today() + 1, "status": "pending", "description": "x", "contest": "esgrima",
               "event": {"actors": ["npc_bruno", "npc_carla"]}}
        self.assert_refused("CONTEST_SCHEDULE", state_changes=[
            {"op": "append", "file": "agent_state/world.json", "path": "scheduled", "value": bad, "by": "world"}])
        tid, _ = self.new()  # um lado morre antes do prazo: sem dado
        turns.add_pieces(self.c, ['schedule +1 "A herança do moinho" --contest debate --actors npc_bruno,npc_carla',
                                  "op set npc_carla status dead --by rules", "set narrative 'Carla cai.'"])
        apply_turn(self.reopen(), tid)
        res = turns.advance_time(self.reopen(), 2 * 1440, note="dois dias passam")
        self.assertTrue(any("Carla morreu antes do prazo" in p for p in res["world_tick"]["pending"]))

    def test_npc_contest_touching_the_pc_word_waits_for_the_pc(self):
        """Decisão do autor (2026-10-23): disputa que toca a palavra
        empenhada do PC ou o que ele tem em jogo não se rola sem ele. O apply aponta a promessa aberta do PC com um dos lados
        (CONTEST_PC_WORD, pelo nome no texto: na klein metade das promessas tem related vazio); com --stake, o tick não rola e
        a disputa fica vencida até a cena que a joga (--fulfills), nem o dia virando a fecha."""
        self.play(memory={"episodic": "Ana jura", "resolve_persistent": [], "chronicle": None, "persistent": [
            {"kind": "promise", "text": "Ana prometeu a Bruno o posto de sargento", "importance": 7, "related": []}]})
        tid, _ = self.new()
        turns.add_pieces(self.c, ['schedule +2 "O posto de sargento" --contest debate --actors npc_bruno,npc_carla',
                                  "set narrative 'Bruno e Carla vão ao conselho.'"])
        warned = [w for w in apply_turn(self.reopen(), tid)["warnings"] if w["code"] == "CONTEST_PC_WORD"]
        self.assertIn("Ana prometeu a Bruno", warned[0]["message"])
        tid, _ = self.new()
        with self.assertRaises(EngineError):  # --stake é da disputa
            turns.add_pieces(self.c, ['schedule +2 "x" --stake "y"'])
        turns.add_pieces(self.c, ['schedule +3 "A mão de Carla" --contest debate --actors npc_bruno,npc_carla '
                                  '--stake "Ana prometeu o posto a Bruno"', "set narrative 'O conselho marca a data.'"])
        self.assertNotIn("CONTEST_PC_WORD", [w["code"] for w in apply_turn(self.reopen(), tid)["warnings"]])
        sid = self.reopen().load("agent_state/world.json")["scheduled"][-1]["id"]
        res = turns.advance_time(self.reopen(), 5 * 1440, note="cinco dias passam")
        self.assertTrue(any(p.startswith(f"Disputa {sid}") and "não se rola sem o PC" in p for p in res["world_tick"]["pending"]))
        turns.advance_time(self.reopen(), 2 * 1440, note="dois dias passam")
        c = self.reopen()
        self.assertEqual(next(s for s in c.load("agent_state/world.json")["scheduled"] if s["id"] == sid)["status"], "due")
        self.assertEqual(len([e for rel in c.listdir("events") for e in c.load(rel)["events"] if e.get("contest")]), 1)

    def test_new_sheet_gets_the_derived_hp(self):
        """PV de ficha nova é conta da regra (SM §6; rules/attributes.json#derived.hp_max), não número do GM:
        sem PV, o engine põe a fórmula pela VIT ou o piso do rank (medido: 6 recusas HP_DERIVED)."""
        eva = character("npc_eva", attrs={"VIT": 14}, location="loc_vila")
        santa = character("npc_irene", location="loc_vila", disciplines={"agua": "santo"})
        for sheet in (eva, santa):
            del sheet["stats"]["hp"]
        tid, rel = self.new("conheço Eva e Irene")
        turns.add_pieces(self.c, [["op", "create", "npc_eva", json.dumps(eva)], ["op", "create", "npc_irene", json.dumps(santa)],
                                  "set narrative 'Eva e Irene chegam.'"])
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
                           ('event social "sem fim', "linha 1"), ("set narrative --from nao_existe.md", "nao_existe.md"),
                           ("set location loc_vila", "op set <id> location")):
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
            code = cli.main(["turn", "add", root, "event", "social", "Ana acena para Bruno", "--witnesses", "npc_bruno", "--importance", "2", "--json"])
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
        # o pedaço inteiro entre aspas, um argumento só ("invalid choice")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["turn", "add", root, 'npc npc_bruno "sorri"']), 0)
        self.assertEqual(self.reopen().load(f"turns/{turns.next_turn_id(self.c)}.json")["npc_decisions"][-1]["decision"], "sorri")


class OrderTest(SandboxCase):
    """Ordem delegada (autor, 29/11; dev/demiurgus/solo_leveling/rascunho.md, princípio de ritmo): o dia dura 19 turnos na
    mediana do don_asura, e o dante gravava débito, agendado e contrato à mão (7 de 29 débitos). Um pedaço faz os três; a
    entrega chega no fluxo, sem cena nem skip, com o item no inventário."""

    def setUp(self) -> None:
        super().setUp()
        p = self.root / "campaigns" / "teste" / "entities" / "characters" / f"{PC}.json"
        ch = json.loads(p.read_text(encoding="utf-8"))
        ch["money"]["copper"] = 5000
        p.write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
        self.c = self.reopen()

    def order(self, *lines: str) -> dict:
        tid, _ = turns.new_turn(self.c, "encomendo uma espada ao ferreiro", "social.talk")
        res = turns.add_pieces(self.c, [*lines, "set narrative 'O ferreiro anota o pedido.'"])
        apply_turn(self.reopen(), tid)
        self.c = self.reopen()
        return res

    def test_order_debits_schedules_and_arrives_in_the_flow(self):
        unit = self.c.universe.rules("economy")["items"]["espada_boa"]["base"]
        res = self.order('ordem espada_boa "Espada boa do ferreiro"')
        self.assertIn("📦 Espada boa do ferreiro", res["header"])  # o turn new e o 🧭 mostram a entrega como o 📅
        self.assertEqual(self.char()["money"]["copper"], 5000 - unit)
        sch = self.load("agent_state/world.json")["scheduled"][-1]
        self.assertEqual((sch["order"]["paid_copper"], sch["agenda"], sch["status"]), (unit, True, "pending"))
        self.assertEqual(sch["day"] - self.c.today(), 1)  # até 1 ouro: 1 dia (economy.json#orders.lead_by_price)
        self.assertIn("Ordem: 1× Espada boa do ferreiro", self.load("world/facts.json")["facts"][-1]["statement"])
        tid, _ = turns.new_turn(self.c, "treino no pátio", "social.talk")  # um turno qualquer: nada de skip nem cena da entrega
        turns.add_pieces(self.c, ["set time.advance_minutes 1800", "set narrative 'O dia passa no pátio.'"])
        res = apply_turn(self.reopen(), tid)
        c = self.reopen()
        self.assertEqual(c.load("agent_state/world.json")["scheduled"][-1]["status"], "done")
        self.assertEqual([i["qty"] for i in self.char()["inventory"]["carried"] if i["id"] == "espada_boa"], [1])
        self.assertTrue(any(r.startswith("📦 entregue") for r in c.load(f"turns/{tid}.json")["world_tick"]["report"]))

    def test_order_reads_the_practiced_price_of_the_same_batch(self):
        """DEV-20261211-SL-73 (klein T000209): o prédio sem item na tabela ganhou o praticado no lote, e a ordem no mesmo
        turn add o ignorava (lia só o disco); a compra saiu à mão, sem o contrato."""
        price = '{"item": "casa_do_moleiro", "region": "loc_roa", "price_copper": 1200, "turn": "T000002", "basis": "o moleiro pediu"}'
        self.order(f"op append world/prices.json practiced '{price}' --reason 'a casa do moleiro'",
                   'ordem casa_do_moleiro "A casa do moleiro" --location loc_vila')
        self.assertEqual(self.char()["money"]["copper"], 5000 - 1200)
        self.assertEqual(self.load("agent_state/world.json")["scheduled"][-1]["order"]["paid_copper"], 1200)

    def test_order_to_a_place_born_in_the_turn_reads_the_practiced_of_its_parent(self):
        """DEV-20261224-SL-98 (klein T000268): a sede criada no turno não subia ao bairro, e a ordem cobrou a tabela em vez
        do praticado do bairro (28 bi × 2 no lugar de 40 bi × 2)."""
        price = '{"item": "espada_boa", "region": "loc_vila", "price_copper": 900, "turn": "T000002", "basis": "a do topo"}'
        home = '{"id": "loc_sede", "name": "Sede", "kind": "building", "parent": "loc_vila"}'
        self.order(f"op append world/prices.json practiced '{price}' --reason 'o topo'",
                   f"op create world/locations/loc_sede.json '{home}' --reason 'a sede'",
                   'ordem espada_boa "Espada do topo" --location loc_sede')
        self.assertEqual(self.char()["money"]["copper"], 5000 - 900)

    def test_agenda_copied_from_the_header_with_the_clock_is_not_drift(self):
        """DEV-20261211-SL-72 (klein T000208): o 📅 copiado do 🧭 com o 'relógio 10:30→11:00' contava 3 contra 2."""
        head = "📍 Gwanak · 🕰️ Dia 9, meio-dia · 📅 Entrevista, no estúdio 3, às 20h (amanhã, noite) · Fecha o lote (amanhã, madrugada)"
        self.assertIsNone(turns.agenda_drift(head + " · relógio 10:30→11:00\n\nO Klein sai.", head))
        self.assertIn("3 compromisso(s)", turns.agenda_drift(head + " · O jantar com a Isabela\n\nO Klein sai.", head))

    def test_haste_cuts_lead_raises_price_and_instant_is_inert_in_mt(self):
        unit = self.c.universe.rules("economy")["items"]["espada_boa"]["base"]
        self.order('ordem espada_boa "Espada boa" --pressa urgente')
        sch = self.load("agent_state/world.json")["scheduled"][-1]
        self.assertEqual(self.char()["money"]["copper"], 5000 - round(unit * 1.5))
        self.assertLessEqual(sch["day"] - self.c.today(), 1)  # 12 h: hoje ou amanhã, pelo período
        self.assertEqual(set(self.c.universe.rules("economy")["orders"]["haste"]), {"normal", "urgente"})
        for line in ('ordem espada_boa "x" --pressa instantaneo', 'ordem pano_magico "x"', 'ordem espada_boa "x" --qty 0'):
            turns.new_turn(self.c, "x", "social.talk")
            with self.assertRaises(EngineError) as ctx:
                turns.add_pieces(self.c, [line])
            self.assertEqual(ctx.exception.code, "BAD_PIECE")
        with self.assertRaises(ValidationFailed):  # sem saldo: o dry run recusa o débito
            turns.add_pieces(self.c, ['ordem espada_boa "x" --qty 9'])
        mt = json.loads((self.root / "universes" / "mushoku_tensei" / "rules" / "economy.json").read_text(encoding="utf-8"))
        self.assertNotIn("orders", mt)  # inerte_no_mt: o MT herda do _base, sem linha própria


class BatchGapsTest(SandboxCase):
    """Turno aplicado sem nenhum pedaço (o lote
    recusado e o `| grep` engolindo o código de saída), `set config` que trocava o objeto inteiro, `--uses` sem jeito de
    citar o `know` do próprio lote, e o K de outro dono sem a pista do certo."""

    def test_turn_without_any_piece_is_refused(self):
        """Medido: no histórico, só 2 vazios da dante e nenhum dos 203 da klein não têm pedaço,
        resolução nem narração."""
        self.assert_refused("TURN_EMPTY", resolution="", narrative="")
        self.play(resolution="Ana espera; nada muda")  # resolução sozinha vale (meta sem mudança de estado)

    def test_world_turn_without_any_piece_is_refused(self):
        """Turno world.tick com o lote recusado selou vazio; o
        `world.*` ficava de fora do TURN_EMPTY. O tick sem nada a gravar é `time advance`, que sempre avança o relógio."""
        self.assert_refused("TURN_EMPTY", intent={"type": "world.tick"}, resolution="", narrative="")
        self.play(intent={"type": "world.tick"}, resolution="o rumor da Câmara chega a Ars")

    def test_config_merges_deep(self):
        """JSON Merge Patch (RFC 7396): objeto mescla, null apaga, lista troca. Antes o `set config '{"background":
        {"domain_skills": …}}'` trocava o background inteiro (BACKGROUND_REQUIRED)."""
        bg = {"previous_life": "escriba", "profile": "especialista", "domains": ["escrita"], "domain_skills": {"escrita": ["persuasao"]}}
        self.play(intent={"type": "meta.config"}, config={"background": bg}, resolution="antecedente")
        self.play(intent={"type": "meta.config"}, resolution="mais uma perícia",
                  config={"background": {"domain_skills": {"escrita": ["persuasao", "intimidacao"]}, "profile": None}})
        got = self.reopen().meta["config"]["background"]
        self.assertEqual((got["previous_life"], got["domain_skills"]["escrita"], "profile" in got),
                         ("escriba", ["persuasao", "intimidacao"], False))

    def test_uses_can_cite_the_know_of_the_same_batch(self):
        tid, _ = turns.new_turn(self.c, "Bruno repara em Ana", "social.talk")
        turns.add_pieces(self.c, ['event social "Ana sorri para Bruno" --witnesses npc_bruno --importance 3',
                                  'know npc_bruno "Ana está nervosa" --about pc_ana --source deduced --confidence medium',
                                  'npc npc_bruno "pergunta se ela está bem" --uses @k0',
                                  "set resolution 'Bruno repara'", "set narrative 'Bruno repara.'"])
        res = apply_turn(self.reopen(), tid)
        mine = next(i["id"] for i in knowledge_of(self.reopen(), "npc_bruno") if i.get("belief") == "Ana está nervosa")
        self.assertIn(mine, res["assigned"]["knowledge"])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["last_decision"]["uses_knowledge"], [mine])
        turns.new_turn(self.reopen(), "de novo", "social.talk")
        with self.assertRaises(ValidationFailed) as ctx:
            turns.add_pieces(self.c, ['npc npc_bruno "olha" --uses @k3'])
        self.assertIn("@k3", ctx.exception.report.errors[0]["message"])

    def test_someone_elses_k_points_to_his_own_for_the_same_event(self):
        res = self.play(events=[{"type": "social", "summary": "Ana acena na praça", "actors": [PC], "witnesses": ["npc_bruno"],
                                 "location": "loc_vila", "importance": 3}], resolution="aceno")
        ev = res["assigned"]["events"][0]
        pcs = next(i["id"] for i in knowledge_of(self.reopen(), PC) if i.get("event") == ev)
        his = next(i["id"] for i in knowledge_of(self.c, "npc_bruno") if i.get("event") == ev)
        turns.new_turn(self.c, "Bruno lembra", "social.talk")
        with self.assertRaises(ValidationFailed) as ctx:
            turns.add_pieces(self.c, [f'npc npc_bruno "acena de volta" --uses {pcs}'])
        self.assertIn(f"o dele do mesmo evento é {his}", ctx.exception.report.errors[0]["message"])

    def test_fixed_traits_reach_every_turn(self):
        """O GM narrou o Rei Sem Mãos com gesto de mão e olhos
        abertos, com a aparência na ficha. Decisão do autor (2026-10-19): profile.fixed, o que a narração nunca contradiz,
        numa linha 📌 do turn new e do recap para quem está em cena e para o patrono."""
        from engine import memory
        from support import op

        fixed = ["sem a mão esquerda", "manca da perna direita"]
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_bruno.json", "profile.fixed", fixed)])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["turn", "new", str(self.c.root), "--input", "olho Bruno", "--type", "social.talk"])
        self.assertIn("(npc_bruno), a narração nunca contradiz: sem a mão esquerda · manca da perna direita", out.getvalue())
        self.assertIn("📌", memory.recap_text(memory.recap(self.reopen())))

    def test_decision_handed_to_the_pc_shows_while_she_is_in_scene(self):
        """Achado don_asura T000101: o rei disse «onde ela fica, o Don decide» (K0537), e a narração tratou a Vivienne como
        da casa. Decisão do autor (2026-11-14, opção B): profile.pc_decides, numa linha ⏳ do turn new e do recap com quem
        está em cena, até o PC decidir."""
        from engine import memory
        from support import op

        self.play(state_changes=[op("gm", "set", "entities/characters/npc_bruno.json", "profile.pc_decides",
                                    ["onde ele fica e se é da casa (K0001)"])])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["turn", "new", str(self.c.root), "--input", "olho Bruno", "--type", "social.talk"])
        self.assertIn("⏳ Em aberto com o PC sobre", out.getvalue())
        self.assertIn("onde ele fica e se é da casa (K0001)", out.getvalue())
        self.assertIn("⏳", memory.recap_text(memory.recap(self.reopen())))


class NarrationRequiredTest(SandboxCase):
    """
    Decisões do autor (2026-10-24, pop-up): turno de jogo sem narração recusa; viagem pela peça travel; poder novo de dom
    por regra de mesa ou marco (gm/oracle.md, tabela 'Quem age?')."""

    def test_play_turn_needs_its_narrative(self):
        """T000115/T000132/T000145: o lote recusado deixava no turno só o oráculo, e o apply o selava (o TURN_EMPTY contava o
        oráculo). Medido: 36 turnos da dante sem narração desde o T000113, 0 dos turnos de jogo aplicados da klein."""
        oracle_only = {"resolution": "", "narrative": "", "facts": [{"statement": "Há pano branco no solar? → SIM", "by": "oracle", "about": []}]}
        self.assert_refused("NARRATIVE_MISSING", **oracle_only)
        self.play(intent={"type": "meta.ledger"}, resolution="ajuste de mesa")  # mesa e tick não narram
        turns.advance_time(self.c, 60)
        self.play(narrative="Bruno coça a barba.")

    def test_menu_in_narrative_needs_the_menu_piece(self):
        """dante T000173: o lote recusado (know `told` sem `via`) sumiu, o `set narrative` seguinte entrou sozinho e o apply
        selou o turno só com a narração, que trazia o menu 5+1: a cena ficou sem menu em aberto, sem eventos nem conhecimento.
        Medido: 1 de 296 turnos de jogo aplicados (dante 134, klein 161, demo 1) tem menu numerado na narração sem o pedaço
        `menu`, e é esse. No `turn add` a falta fica pendente: o menu pode vir no lote seguinte."""
        told = "Bruno coça a barba.\n\n1. Ir ao vau.\n2. Falar com Carla.\n3. Esperar a noite.\n4. Outra ação (descreva)"
        self.assert_refused("MENU_UNRECORDED", narrative=told)
        tid, _ = turns.new_turn(self.c, "olho Bruno", "social.talk")
        path = self.c.root / "narracao_teste.txt"
        path.write_text(told, encoding="utf-8")
        res = turns.add_pieces(self.c, [f'set narrative --from "{path}"'])
        self.assertIn("MENU_UNRECORDED", [e["code"] for e in res["pending"]])
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, tid)
        self.assertIn("lote", next(e["message"] for e in ctx.exception.report.errors if e["code"] == "MENU_UNRECORDED"))
        turns.add_pieces(self.c, ['menu "Ir ao vau" "Falar com Carla" "Esperar a noite"'])
        apply_turn(self.c, tid)
        self.assertEqual(self.c.load("scene.json")["pending_menu"]["served_turn"], tid)

    def test_plain_schedule_number_is_the_day_of_this_season(self):
        """T000116: 'schedule 14' virou o dia absoluto 14 e venceu no mesmo apply; T000140: o GM somou 162000 + dia (o
        absoluto do dia 18 é 161999 + 18) e marcou a ceia um dia depois. A saída diz o dia por extenso."""
        tid, _ = turns.new_turn(self.c, "marco a feira", "social.talk")
        res = turns.add_pieces(self.c, ['schedule 14 "A feira de Teste" --at manhã'])
        sch = self.c.load(f"turns/{tid}.json")["state_changes"][-1]["value"]
        self.assertEqual(sch["day"], self.c.today() + 13)
        self.assertTrue(any(r.endswith("→ dia 14 da primavera, manhã «A feira de Teste»") for r in res["refs"]), res["refs"])
        turns.discard_turn(self.c, tid)
        turns.advance_time(self.c, 2 * 1440)
        turns.new_turn(self.c, "marco de novo", "social.talk")
        for past in ("2", str(self.c.today() - 1)):
            with self.assertRaises(EngineError) as ctx:
                turns.add_pieces(self.c, [f'schedule {past} "x"'])
            self.assertIn("já passou", ctx.exception.message)

    def test_builder_lists_k_and_f_refs_from_zero(self):
        """T000132: a ajuda dizia 'o n-ésimo know' e o GM usou @k1 para o primeiro."""
        turns.new_turn(self.c, "Bruno e Carla me olham", "social.talk")
        res = turns.add_pieces(self.c, ['know npc_bruno "Ana está nervosa" --about pc_ana --source deduced',
                                        'know npc_carla "Ana mente" --about pc_ana --source deduced',
                                        'fact "o vau seca no verão" --about loc_vila'])
        self.assertIn("@k1 npc_carla «Ana mente»", res["refs"])
        self.assertIn("@f0 «o vau seca no verão»", res["refs"])

    def test_who_acts_in_scene_appears_without_mentions(self):
        """T000113: a bênção de Aden (ator do evento) não contou sem `set mentions`, e PATRON_SILENT/STINGY seguiram."""
        ev = {"type": "social", "summary": "Bruno acena da porta", "actors": ["npc_bruno"], "location": "loc_vila", "importance": 2}
        res = self.play(events=[ev], mentions=[])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["last_appearance_turn"], res["turn"])
        self.play(events=[dict(ev, summary="Bruno vende lã em Ars", offscreen=True, location="loc_ars")], mentions=[])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["last_appearance_turn"], res["turn"])  # fora de cena não aparece

    def test_patron_silence_counts_only_play_turns(self):
        """T000111–T000112: 'sem bênção há 9 turnos' contava retcon e revisão."""
        from engine.validate import validate_campaign
        from support import create

        bg = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}
        patron = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w",
                  "presence": "presente", "counterpart": "graca_livre", "intervention": "i"}
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": bg, "patron": patron},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json", character("npc_patrono", location="loc_mundo_seis_faces")),
                                 create("gm", "agent_state/npc_patrono.json", {"npc": "npc_patrono", "goals": [], "plan": None, "intentions": [],
                                                                               "mood": None, "next_initiative": None, "last_decision": None,
                                                                               "reflections": []})],
                  mentions=[PC, "npc_patrono"])
        limit = self.u.rules("origins")["patron"]["silence_warning_turns"]["presente"]
        for _ in range(limit + 2):
            self.play(intent={"type": "meta.review"}, resolution="revisão de mesa")
        codes = [w["code"] for w in validate_campaign(self.reopen()).warnings]
        self.assertFalse({"PATRON_SILENT", "PATRON_STINGY"} & set(codes), codes)
        for _ in range(limit + 1):
            self.play()
        codes = [w["code"] for w in validate_campaign(self.reopen()).warnings]
        self.assertTrue({"PATRON_SILENT", "PATRON_STINGY"} <= set(codes), codes)

    def test_npc_block_shows_age_from_birth(self):
        """T000117: o GM narrou 24 e 20 anos lidos da aparência; pelo birth eram 23 e 19."""
        from engine import memory

        self.assertTrue(any("(npc_bruno, 20 anos, 1,64 m)" in ln for ln in memory.npc_lines(self.c, [PC, "npc_bruno"])))

    def test_day_turning_without_new_scene_warns(self):
        """T000119–T000121: a cena ficou na 'noite do dia 13' por dias; o TIME_LABEL_CLOCK só via o rótulo. Medido: klein 1 de 17
        viradas de dia (o T000226), dante 4 de 16."""
        res = self.play(time={"advance_minutes": 1440})
        self.assertIn("SCENE_STALE", [w["code"] for w in res["warnings"]])
        res = self.play(time={"advance_minutes": 1440}, scene={"time_label": "manhã", "situation": "a praça no terceiro dia"})
        self.assertNotIn("SCENE_STALE", [w["code"] for w in res["warnings"]])

    def test_applied_event_is_amended_only_by_retcon(self):
        """T000112: o public_summary "true" do E000180 não tinha caminho (events/ é do engine). /retcon aprovado corrige;
        o valor antigo fica em amended."""
        res = self.play(events=[{"type": "social", "summary": "Ana jura na praça", "actors": [PC], "location": "loc_vila",
                                 "importance": 3, "public_summary": "x"}])
        eid = res["assigned"]["events"][0]
        fix = [{"event": eid, "field": "public_summary", "value": "Ana jura vingança na praça", "reason": "resumo público errado"}]
        self.assert_refused("RETRACT_RETCON_ONLY", event_amend=fix)
        self.assert_refused("SCHEMA", intent={"type": "meta.retcon"}, event_amend=[dict(fix[0], field="day")])
        self.assert_refused("REF", intent={"type": "meta.retcon"}, event_amend=[dict(fix[0], event="E999999")])
        self.play(intent={"type": "meta.retcon"}, event_amend=fix)
        c = self.reopen()
        ev = next(e for rel in c.listdir("events") for e in c.load(rel)["events"] if e["id"] == eid)
        self.assertEqual((ev["public_summary"], ev["amended"][0]["old"]), ("Ana jura vingança na praça", "x"))

    def test_event_summary_amend_carries_the_turn_record(self):
        """DEV-20261127-01 (giraud T000062): o amend do summary por E… trocou o ledger e deixou turns/T….json#events[n]
        com o texto velho (5 casos nas mesas); a narração externa lê o do turno. Leva o registro junto e refaz o selo."""
        res = self.play(events=[{"type": "social", "summary": "Ana jura na praça", "actors": [PC], "location": "loc_vila",
                                 "importance": 3}])
        eid = res["assigned"]["events"][0]
        self.play(intent={"type": "meta.retcon"}, event_amend=[
            {"event": eid, "field": "summary", "value": "Ana jura no poço", "reason": "lugar errado"}])
        c = self.reopen()
        tid = next(e for rel in c.listdir("events") for e in c.load(rel)["events"] if e["id"] == eid)["turn"]
        rec = c.load(turn_rel(c, tid))
        self.assertEqual(rec["events"][0]["summary"], "Ana jura no poço")
        self.assertEqual(rec["seal"], turn_seal(rec))
        self.assertEqual(rec["amended"][-1]["old"], "Ana jura na praça")

    def test_event_summary_amend_fixes_the_chronicle(self):
        """DEV-20261217-SL-90 (klein T000250): 19 erratas de summary e a crônica com o texto velho de cada uma."""
        eid = self.play(events=[{"type": "social", "summary": "Ana jura na praça", "actors": [PC], "location": "loc_vila",
                                 "importance": 6}])["assigned"]["events"][0]
        res = self.play(intent={"type": "meta.retcon"}, event_amend=[
            {"event": eid, "field": "summary", "value": "Ana jura no poço", "reason": "lugar errado"}])
        line = next(ln for ln in self.reopen().load_text("memory/chronicle.md").splitlines() if ln.endswith(f"({eid})"))
        self.assertIn("Ana jura no poço", line)
        self.assertNotIn("praça", line)
        self.assertIn(f"corrigido no {res['turn']}", line)

    def test_travel_moves_the_party_and_remembers_the_route(self):
        """T000123–T000129: 4 dias de estrada custaram 5 turnos, 7 fichas movidas à mão e um oráculo para a distância."""
        tid, _ = turns.new_turn(self.c, "vou à mata com Bruno", "travel.go")
        turns.add_pieces(self.c, ["travel loc_mata --party npc_bruno --days 2 --hours 3 --mode estrada", "set narrative 'A estrada sobe.'"])
        apply_turn(self.reopen(), tid)
        c = self.reopen()
        self.assertEqual(c.clock["minute"], 480 + 180)  # saiu às 8h, chega às 11h do segundo dia
        self.assertEqual((c.character(PC)["location"], c.character("npc_bruno")["location"], c.today()), ("loc_mata", "loc_mata", 162002))
        self.assertEqual(c.location("loc_vila")["routes"], [{"to": "loc_mata", "days": 2, "mode": "estrada"}])
        self.assertEqual(c.load("scene.json")["location"], "loc_mata")
        tid, _ = turns.new_turn(c, "volto sozinha", "travel.go")
        turns.add_pieces(c, ["travel loc_vila", "set narrative 'A volta.'"])  # a rota gravada, no outro sentido
        apply_turn(self.reopen(), tid)
        c = self.reopen()
        self.assertEqual((c.character(PC)["location"], c.character("npc_bruno")["location"], c.today()), ("loc_vila", "loc_mata", 162004))
        # o dial do PC encurta a estrada dele; com a coluna (--world-pace) o passo é o do mundo (rules/travel.json#pc_travel_dial)
        self.play(intent={"type": "meta.config"}, config={"travel": "reduzido"}, resolution="ritmo de viagem")
        for line, day in (("travel loc_mata", 162004), ("travel loc_vila --world-pace", 162006)):
            tid, _ = turns.new_turn(self.reopen(), line, "travel.go")
            turns.add_pieces(self.c, [line, "set narrative 'Estrada.'"])
            apply_turn(self.reopen(), tid)
            self.assertEqual(self.reopen().today(), day, line)
        c = self.reopen()
        turns.new_turn(c, "vou longe", "travel.go")
        for line, why in (("travel loc_vila", "diferente de onde o PC está"), ("travel loc_mundo_seis_faces", "--days N")):
            with self.assertRaises(EngineError) as ctx:
                turns.add_pieces(c, [line])
            self.assertIn(why, ctx.exception.message)

    def test_travel_runs_at_the_sheet_speed(self):
        """DEV-20261115-04 (don_asura T000176): AGI 34 (50×) faz 90 dias de caravana em ~2 h, e o dial dava dias; abaixo
        de 3× vale o dial, e o grupo anda no passo do mais lento (rules/travel.json#pc_speed)."""
        def go(agi, party=""):
            self.play(intent={"type": "meta.retcon"}, state_changes=[
                {"by": "rules", "op": "set", "file": f"entities/characters/{PC}.json", "path": "stats.attributes.AGI", "value": agi,
                 "reason": "retcon:teste"}])
            c = self.reopen()
            dest = "loc_mata" if c.character(PC)["location"] != "loc_mata" else "loc_vila"
            start = c.today() * 1440 + c.clock["minute"]
            tid, _ = turns.new_turn(c, "corro", "travel.go")
            turns.add_pieces(self.reopen(), [f"travel {dest} --days 90{party}", "set narrative 'Corre.'"])
            apply_turn(self.reopen(), tid)
            c = self.reopen()
            return c.today() * 1440 + c.clock["minute"] - start
        self.assertEqual(go(34), round(90 * 30 / (7 * 50 * 3.6) * 60))  # 2.700 km a 1.260 km/h
        self.assertEqual(go(12), 90 * 1440)  # gente comum: o dial (canonico)
        self.assertEqual(go(34, " --party npc_bruno"), 90 * 1440)  # o Bruno não corre: o passo é o dele

    def test_travel_to_a_place_created_in_the_same_batch(self):
        """T000115 da dante: op create do destino e travel no mesmo lote davam BAD_PIECE (o travel lia o estado de antes)."""
        loc = json.dumps({"id": "loc_casa_nova", "name": "Casa Nova", "kind": "edificio", "parent": "loc_roa", "description": "casa"})
        npc = json.dumps(character("npc_eva", name="Eva"))
        tid, _ = turns.new_turn(self.c, "vou à casa nova com Eva", "travel.go")
        turns.add_pieces(self.c, [f"op create loc_casa_nova '{loc}'", f"op create npc_eva '{npc}'",
                                  "travel loc_casa_nova --party npc_eva --days 0 --hours 1", "set narrative 'A casa.'"])
        apply_turn(self.reopen(), tid)
        c = self.reopen()
        self.assertEqual((c.character(PC)["location"], c.character("npc_eva")["location"]), ("loc_casa_nova", "loc_casa_nova"))
        self.assertEqual(c.location("loc_vila")["routes"], [{"to": "loc_casa_nova", "days": 0}])
        # saindo de um local só do cânone, a rota fica gravada no local novo
        self.play(state_changes=[{"by": "world", "op": "set", "file": f"entities/characters/{PC}.json", "path": "location", "value": "loc_roa"}])
        tid, _ = turns.new_turn(self.reopen(), "vou ao sítio", "travel.go")
        turns.add_pieces(self.c, ["op create loc_sitio '" + loc.replace("casa_nova", "sitio") + "'", "travel loc_sitio --days 1",
                                  "set narrative 'O sítio.'"])
        apply_turn(self.reopen(), tid)
        self.assertEqual(self.reopen().location("loc_sitio")["routes"], [{"to": "loc_roa", "days": 1}])

    def test_check_reminds_that_the_pc_can_read_too(self):
        """T000142: Mila rolou para ler Ansgar e o PC, ao lado, não teve a chance (rules/checks.json#shared_reading)."""
        def run(actor):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                cli.main(["check", str(self.c.root), "--actor", actor, "--skill", "intuicao", "--vs", "npc_carla"])
            return out.getvalue()
        self.assertIn(f"👁️ {PC} está na cena", run("npc_bruno"))
        self.assertNotIn("👁️", run(PC))
        self.assertNotIn("👁️", run("npc_davi"))  # quem rola fora da cena (em Ars) não chama o PC


class SealedErrataTest(SandboxCase):
    """
    Decisões do autor (2026-10-25, pop-up): errata do registro selado no meta.retcon (o menu fica de fora) e turn reset."""

    NARR = "Edric olha o filho. — Meu herdeiro, Hugo.\nGreta o verá daqui a uma estação.\n\n1. a\n2. b\n3. c\n4. d\n5. e\n6. Outra ação (descreva)"

    def retcon(self, *fix):
        return dict(intent={"type": "meta.retcon"}, resolution="errata", event_amend=list(fix))

    def test_sealed_narrative_takes_an_errata_by_retcon(self):
        """T000153 ('meu herdeiro' para Hugo, F0092) e T000157 ('daqui a uma estação' eram 4 dias): o disco ficou com o erro,
        e a retomada relê a narração dos últimos turnos para o estilo."""
        tid = self.play(narrative=self.NARR, menu={"options": ["a", "b", "c", "d", "e"]})["turn"]
        fix = {"turn": tid, "field": "narrative", "old": "daqui a uma estação", "new": "daqui a poucos dias", "reason": "rota de 4 dias"}
        self.assert_refused("RETRACT_RETCON_ONLY", event_amend=[fix])
        self.assert_refused("AMEND_OLD", **self.retcon(dict(fix, old="daqui a um ano")))
        self.assert_refused("AMEND_MENU", **self.retcon(dict(fix, old="2. b", new="2. c")))
        self.assert_refused("SCHEMA", **self.retcon(dict(fix, field="resolution")))
        self.play(**self.retcon(fix, dict(fix, old="Meu herdeiro", new="Meu filho mais velho", reason="F0092")))
        c = self.reopen()
        turn = c.load(f"turns/{tid}.json")
        self.assertIn("Meu filho mais velho, Hugo.\nGreta o verá daqui a poucos dias.", turn["narrative"])
        self.assertEqual([a["old"] for a in turn["amended"]], ["daqui a uma estação", "Meu herdeiro"])
        self.assertNotIn("TURN_TAMPERED", [e["code"] for e in validate_campaign(c).errors])

    def test_errata_reaches_npc_decision_and_event_summary(self):
        """T000159: o lote reenviado deixou 2 eventos e 2 decisões do Hugo, uma com fato inventado. A errata do evento do
        registro corrige também o mesmo evento no ledger."""
        res = self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "Bruno conta que a mãe o mandava à cozinha", "uses_knowledge": []}],
                        events=[{"type": "social", "summary": "Bruno lembra da cozinha", "actors": [PC, "npc_bruno"], "location": "loc_vila", "importance": 2}])
        tid, eid = res["turn"], res["assigned"]["events"][0]
        self.play(**self.retcon({"turn": tid, "field": "npc_decisions[0].decision", "old": "que a mãe o mandava à cozinha",
                                 "new": "que ria dele à mesa", "reason": "fato inventado"},
                                {"turn": tid, "field": "events[0].summary", "old": "da cozinha", "new": "da mesa", "reason": "fato inventado"}))
        c = self.reopen()
        turn = c.load(f"turns/{tid}.json")
        ev = next(e for rel in c.listdir("events") for e in c.load(rel)["events"] if e["id"] == eid)
        self.assertEqual((turn["npc_decisions"][0]["decision"], turn["events"][0]["summary"], ev["summary"], ev["amended"][0]["old"]),
                         ("Bruno conta que ria dele à mesa", "Bruno lembra da mesa", "Bruno lembra da mesa", "Bruno lembra da cozinha"))
        self.assert_refused("REF", **self.retcon({"turn": tid, "field": "npc_decisions[3].decision", "old": "x", "new": "y", "reason": "z"}))

    def test_reset_redoes_the_batch_and_keeps_the_dice(self):
        """T000159: o primeiro lote só deu aviso e foi gravado; o reenvio corrigido somou em vez de trocar."""
        tid, _ = turns.new_turn(self.c, "procuro o Bruno", "social.talk")
        with contextlib.redirect_stdout(io.StringIO()):
            cli.main(["roll", "1d20", "--campaign", str(self.c.root), "--turn", tid])
        first = turns.add_pieces(self.reopen(), ['event social "Bruno responde" --actors pc_ana,npc_bruno --location loc_vila --importance 3'])
        again = turns.add_pieces(self.c, ['event social "Bruno responde, seco" --actors pc_ana,npc_bruno --location loc_vila --importance 3'])
        self.assertEqual((first["summed"], again["summed"], len(self.c.load(f"turns/{tid}.json")["events"])), (False, True, 2))
        rolls = self.c.load(f"turns/{tid}.json")["rolls"]
        self.assertEqual(len(rolls), 1)
        self.assertEqual(turns.reset_turn(self.c, tid), tid)
        turn = self.c.load(f"turns/{tid}.json")
        self.assertEqual((turn["events"], turn["rolls"], turn["player_input"], turn["intent"]["type"]), ([], rolls, "procuro o Bruno", "social.talk"))
        turns.add_pieces(self.c, ['event social "Bruno responde, seco" --actors pc_ana,npc_bruno --location loc_vila --importance 3', "set narrative 'Bruno dá de ombros.'"])
        apply_turn(self.reopen(), tid)
        with self.assertRaises(EngineError):
            turns.reset_turn(self.reopen(), tid)


class RollLineAndOffscreenTrainingTest(SandboxCase):
    """
    Decisões do autor (2026-10-25, pop-up): rolagem sem a linha não sela; treino fora de cena pelo --training do travel e do
    time advance (teto rules/progression.json#training_clock.offscreen_hours_per_day)."""

    strict_rolls = True

    def test_roll_without_its_line_does_not_seal(self):
        """T000177: o apply selou 3 oráculos sem a linha 🔮 (medido: klein 11 de 179 turnos, dante 5 de 88)."""
        tid, _ = turns.new_turn(self.c, "procuro o Bruno", "social.talk")
        with contextlib.redirect_stdout(io.StringIO()):
            cli.main(["roll", "1d20", "--campaign", str(self.c.root), "--turn", tid])
        total = self.reopen().load(f"turns/{tid}.json")["rolls"][0]["total"]
        with self.assertRaises(ValidationFailed) as ctx:
            turns.add_pieces(self.c, ["set narrative 'Bruno dá de ombros.'"])
        self.assertIn("ROLLS_UNSHOWN", ctx.exception.report.codes())
        turns.add_pieces(self.reopen(), [["set", "narrative", f"Bruno dá de ombros.\n🎲 1d20 = {total}"]])
        apply_turn(self.reopen(), tid)
        self.play(intent={"type": "meta.review"}, resolution="mesa", narrative="")  # mesa não narra dado

    def test_empty_errata_list_is_refused(self):
        """T000182: `set event_amend ''` selou o retcon sem a errata (o lote dela tinha caído antes)."""
        for empty in ("", []):
            self.assert_refused("SCHEMA", intent={"type": "meta.retcon"}, resolution="errata", event_amend=empty)

    def test_know_label_is_cited_by_the_decision(self):
        """T000176 e T000188: o @k<n> conta todos os know do turno; o @k6 num lote de 6 (do @k0 ao @k5) derrubou o lote."""
        tid, _ = turns.new_turn(self.c, "conto ao Bruno", "social.talk")
        res = turns.add_pieces(self.c, ['know npc_carla "Ana anda armada" --about pc_ana --source witnessed',
                                        'know npc_bruno "Ana caça os lobos" --about pc_ana --source told --via pc_ana --label bruno1',
                                        'npc npc_bruno "promete ajudar" --uses @bruno1'])
        self.assertIn("@k1 @bruno1 npc_bruno «Ana caça os lobos»", res["refs"])
        self.assertEqual(self.c.load(f"turns/{tid}.json")["npc_decisions"][0]["uses_knowledge"], ["@k1"])
        for bad, why in (("npc npc_bruno 'x' --uses @carla1", "nenhum know --label carla1"),
                         ("know npc_bruno 'y' --about pc_ana --source deduced --label bruno1", "rótulo único"),
                         ("know npc_bruno 'y' --about pc_ana --source deduced --label k2", "rótulo único")):
            with self.assertRaises(EngineError) as ctx:
                turns.add_pieces(self.c, [bad])
            self.assertIn(why, ctx.exception.message)
        turns.add_pieces(self.c, ["set narrative 'Bruno aperta a mão dela.'"])
        apply_turn(self.reopen(), tid)

    def test_training_on_the_road_and_on_days_off(self):
        """T000167: Otto e Mila treinavam na estrada e nos dias sem cena; o relógio só somava hora de cena e o GM inventava 3 h/dia."""
        tid, _ = turns.new_turn(self.c, "vou à mata com Bruno", "travel.go")
        with self.assertRaises(EngineError) as ctx:
            turns.add_pieces(self.c, ["travel loc_mata --party npc_bruno --days 2 --training npc_bruno:fogo --hours-per-day 4"])
        self.assertIn("de 1 a 3", ctx.exception.message)
        turns.add_pieces(self.c, ["travel loc_mata --party npc_bruno --days 2 --training npc_bruno:fogo,pc_ana:agua", "set narrative 'Estrada.'"])
        apply_turn(self.reopen(), tid)
        self.assertEqual((self.char("npc_bruno")["training"]["fogo"]["hours"], self.char()["training"]["agua"]["hours"]), (6, 6))
        with self.assertRaises(EngineError):
            turns.advance_time(self.reopen(), 300, training="npc_bruno:fogo")  # não vira um dia
        turns.advance_time(self.reopen(), 5 * 1440, kind="time.rest", training="npc_bruno:fogo", hours_per_day=3)
        self.assertEqual(self.char("npc_bruno")["training"]["fogo"]["hours"], 21)
        self.assertIn("TRAINING_WEEK_DUE", [w["code"] for w in validate_campaign(self.reopen()).warnings])

    def test_npc_who_decides_in_scene_appears(self):
        """T000179: Aden decidiu em 5 turnos (relato, aceita vigiar) e o PATRON_SILENT contava 9 sem ele."""
        res = self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "Bruno aceita vigiar o vau", "uses_knowledge": []}], mentions=[])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["last_appearance_turn"], res["turn"])
        self.play(scene={"present": [PC]}, resolution="Bruno sai")
        self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "Bruno dorme cedo em casa", "uses_knowledge": []}], mentions=[])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["last_appearance_turn"], res["turn"])  # fora da cena não aparece

    def test_stale_scene_label_is_redone_from_the_clock(self):
        """T000179 e T000187: 'Primavera 24, pôr do sol' ficou na cena até as 11:29 do dia 25; o TIME_LABEL_CLOCK acusava a
        narração, que não tinha culpa."""
        self.play(time={"advance_minutes": 600}, scene={"situation": "a praça vazia"})  # 8h → 18h, o rótulo 'manhã' ficou
        c = self.reopen()
        self.assertEqual(c.load("scene.json")["time_label"], f"anoitecer do dia {c.clock['day']}")
        self.assertNotIn("TIME_LABEL_CLOCK", [w["code"] for w in validate_campaign(c).warnings])
        self.play(scene={"time_label": "manhã"})  # o rótulo que o GM grava vale, e o aviso volta
        self.assertIn("TIME_LABEL_CLOCK", [w["code"] for w in validate_campaign(self.reopen()).warnings])

    def test_language_and_table_rules_reach_every_turn(self):
        """T000176–T000179: a voz solene puxou o pt-BR para o português de Portugal; T000181: o GM negou a Fala do Rei (TR0002),
        que mora em world/table_rules.json, e o turn new não a mostrava."""
        from engine.narration import audit_turn
        from support import op

        tr = {"id": "TR0001", "name": "Fala do Rei (regra de mesa, só esta campanha)", "scope": "mundo", "text": "Ana fala na mente."}
        self.play(intent={"type": "meta.config"}, config={"language": "pt-BR"}, resolution="mesa",
                  state_changes=[op("gm", "set", "world/table_rules.json", "rules", [tr])])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["turn", "new", str(self.c.root), "--input", "olho o rio", "--type", "explore.look"])
        self.assertIn("📜 Regras de mesa", out.getvalue())
        self.assertIn("TR0001 Fala do Rei\n", out.getvalue() + "\n")
        self.assertIn("🗣️ pt-BR", out.getvalue())

        def lang(text):
            return next((ch for ch in audit_turn(self.reopen(), {"narrative": text})["checks"] if ch["code"] == "LANGUAGE"), None)
        self.assertFalse(lang("Ele estava a olhar o rio húmido; vós sabeis.")["ok"])
        self.assertTrue(lang("Ele estava olhando o rio úmido. — Vossa Senhoria manda, pois não?")["ok"])
        # achado DEV-20261122-06 (giraud T000026): artigo + substantivo em -er/-ar não é «estar a + infinitivo»
        self.assertTrue(lang("Na beira do catre está a mulher que chamam de Fogueira; ele estava a par de tudo.")["ok"])
        self.assertFalse(lang("A mulher estava a esperar no catre.")["ok"])

    def test_table_rule_with_only_text_shows_the_text(self):
        """Recado nº 15 do Designer: a regra no formato do state_format.md (só "text") saía no 📜 só com o id, 7 de 7 no j3."""
        from engine.memory import fixed_lines
        from support import op

        rules = [{"id": "TR0001", "name": "Fala do Rei (regra de mesa)", "scope": "mundo", "text": "Ana fala na mente."},
                 {"id": "TR0002", "scope": "mundo", "text": "Ana não mente."}]
        self.play(intent={"type": "meta.config"}, resolution="mesa",
                  state_changes=[op("gm", "set", "world/table_rules.json", "rules", rules)])
        self.assertIn("TR0001 Fala do Rei · TR0002 Ana não mente.", "\n".join(fixed_lines(self.reopen())))
        # recado nº 16: a linha é índice; o texto longo entra pela cabeça (antes do ":" nos 90 primeiros, ou cortado em 90)
        titled = "Arquivo da Inteligência (ordem do rei, K450): cada informação registrada por escrito com data, fonte e confiança"
        flat = "Pedágio do Vau de Kessel em prova até o fim da primavera, o meio pedágio do tratado acompanha a carga do mercador"
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[op("gm", "set", "world/table_rules.json", "rules", [
            {"id": "TR0003", "scope": "mundo", "text": titled}, {"id": "TR0004", "scope": "mundo", "text": flat}])])
        self.assertIn("TR0003 Arquivo da Inteligência · TR0004 Pedágio do Vau de Kessel em prova até o fim da primavera, o meio "
                      "pedágio do tratado…\n", "\n".join(fixed_lines(self.reopen())) + "\n")

    def test_swordsman_in_scene_without_a_weapon_warns(self):
        """T000173: Mila, Hugo e Otto com espada na ficha e inventário vazio; o attack recusou e o GM usou desarmado."""
        from support import ARMS, create, op

        def warned():
            return [w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "NPC_UNARMED"]
        self.assertEqual(warned(), [])  # Carla leva a espada
        eva = character("npc_eva", name="Eva", location="loc_vila", sword_rank="avancado")
        self.play(state_changes=[create("rules", "entities/characters/npc_eva.json", eva)], scene={"present": [PC, "npc_eva"]},
                  narrative="Eva, uns 30 anos e 1,72 m, apoia a mão no punho vazio.",
                  mentions=[PC, "npc_eva"])
        self.assertEqual([m[:40] for m in warned()], ["npc_eva está em cena com espada avancado"])
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_eva.json", "inventory", {"carried": [ARMS[0]], "equipped": {}})])
        self.assertEqual(warned(), [])


class NpcDriveAndDiceStreakTest(SandboxCase):
    """
    Decisões do autor (2026-10-26, pop-up): objetivo antes da intenção no lance 'avanço', DNA no recap, lembrete a cada 6
    turnos sem dado, a ficha do NPC acompanha a cena; o resto medido nas duas mesas."""

    def warns(self, res, code):
        return [w["message"] for w in res["warnings"] if w["code"] == code]

    def test_accepted_order_becomes_the_initiative_move(self):
        """T000176–T000192: a ordem do Rei virou G2/G3 de Otto e Mila, e o lance 'avanço' citava sempre a 1ª intenção."""
        from engine.world import initiative_moves
        from support import create

        davi = {"npc": "npc_davi", "plan": None, "intentions": ["ficar perto de Ana"], "mood": None, "next_initiative": None,
                "last_decision": None, "reflections": [], "goals": [
                    {"id": "G1", "text": "guardar a vila", "priority": 5, "status": "active"},
                    {"id": "G2", "text": "achar quem tem dom e levar o nome a Ana", "priority": 4, "status": "active"}]}
        self.play(state_changes=[create("world", "agent_state/npc_davi.json", davi)])
        avanco = lambda: dict(initiative_moves(self.reopen(), "npc_davi"))["avanco"]  # noqa: E731
        self.assertIn("(motivo: G1)", avanco())  # a intenção é do momento: o objetivo vem antes, pela prioridade
        self.assertIn("é do papel NPC, sem dado", avanco())  # don_asura T000093: o que ele decide não se rola
        self.play(npc_decisions=[{"npc": "npc_davi", "decision": "dobra a ronda no muro", "uses_knowledge": [],
                                  "perceived": [], "initiative": True, "motive": ["G1"]}])
        self.assertIn("(motivo: G2)", avanco())  # a ordem, parada há mais tempo: G1 acabou de andar

    def test_turns_without_dice_remind_every_six(self):
        """T000174–T000192: 19 turnos sociais com resistência e nenhum teste do PC (o GM só notou no 19º)."""
        for _ in range(5):
            self.play()
        self.assertEqual(turns.rollless_streak(self.reopen()), 5)
        self.play(narrative="⚖️ escala: Ana passa sem dado.")  # o que a ficha passa sem dado conta como régua
        self.assertEqual(turns.rollless_streak(self.reopen()), 0)
        for _ in range(6):
            self.play()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["turn", "new", str(self.c.root), "--input", "convenço o Bruno", "--type", "social.persuade"])
        self.assertIn("🎲 6 turnos de jogo seguidos sem dado", out.getvalue())
        self.assertIn("🎬 Estilo e correções desta mesa", out.getvalue())
        # o perfil a cada turno, com o id antigo cortado antes da fonte (2026-11-23)
        self.assertIn("pulo_para_em_quem_procura · decisao_do_pc_em_aberto", out.getvalue())
        self.assertNotIn("pulo_para_em_quem_procura; leva", out.getvalue())

    def test_recap_brings_the_narration_dna(self):
        """T000174: depois do resumo da conversa o tom e as correções do jogador se perderam; o DNA dizia que o recap o mostrava
        e o recap não mostrava."""
        from engine import memory

        (self.c.root / "memory/narration_dna.md").write_text("# DNA\n\n## Vozes\n- Bruno fala curto e ri do próprio medo.\n",
                                                             encoding="utf-8")
        self.assertIn("- Bruno fala curto e ri do próprio medo.", memory.recap_text(memory.recap(self.reopen())))

    def test_npc_in_scene_is_where_the_scene_is(self):
        """T000192: Ivo jantou no Solar com a ficha em Wishiru, e o 🏠 do turn new nunca o listava entre os de casa."""
        res = self.play(scene={"present": [PC, "npc_bruno", "npc_carla", "npc_davi"]}, mentions=[PC, "npc_davi"],
                        narrative="Davi, uns 40 anos e 1,75 m, entra no solar.")
        self.assertEqual(self.char("npc_davi")["location"], "loc_vila")
        self.assertEqual(len(self.warns(res, "SCENE_MOVED")), 1)
        self.assertEqual(self.warns(self.play(), "SCENE_MOVED"), [])

    def test_pc_follows_the_scene_inside_the_same_town(self):
        """don_asura T000111: a cena subiu do jardim à Ala do Herdeiro, no mesmo palácio, e a ficha do Don só mudou no T000112;
        para outro povoado o PC segue pelo travel e o apply só avisa."""
        self.c.write_now("world/locations/loc_taverna.json", {"id": "loc_taverna", "name": "Taverna", "kind": "taverna", "parent": "loc_vila"})
        self.c.write_now("world/locations/loc_longe.json", {"id": "loc_longe", "name": "Longe", "kind": "vila", "parent": "loc_roa"})
        res = self.play(scene={"location": "loc_taverna", "present": [PC, "npc_bruno"]})
        self.assertEqual(self.char()["location"], "loc_taverna")
        self.assertTrue(any(PC in w for w in self.warns(res, "SCENE_MOVED")))
        res = self.play(scene={"location": "loc_longe", "present": [PC]})
        self.assertEqual(self.char()["location"], "loc_taverna")
        self.assertEqual(len(self.warns(res, "PC_LEFT_BEHIND")), 1)

    def test_event_actor_outside_the_scene_warns(self):
        """T000190: Clara, no pátio, entrou como actor do evento da sala de costura e ganhou o segredo dele."""
        ev = {"type": "social", "summary": "Ana conta a Bruno o segredo do poço", "actors": [PC, "npc_bruno"], "location": "loc_vila",
              "witnesses": [], "importance": 4}
        self.assertEqual(self.warns(self.play(events=[ev]), "EVENT_OUTSIDE_SCENE"), [])
        leak = dict(ev, actors=[PC, "npc_bruno", "npc_davi"])
        self.assertEqual(len(self.warns(self.play(events=[leak]), "EVENT_OUTSIDE_SCENE")), 1)
        far = dict(ev, summary="Na estrada, Davi entrega a carta", actors=[PC, "npc_davi"], location="loc_mata")
        # montagem: só o evento do lugar da cena conta (decisão do autor, 2026-11-07; a Frida do T000176–T000180 da dante)
        both = self.warns(self.play(events=[leak, far]), "EVENT_OUTSIDE_SCENE")
        self.assertEqual(len(both), 1)
        self.assertTrue(both[0].startswith("evento @0: npc_davi"), both)
        self.assertEqual(self.warns(self.play(events=[ev, far]), "EVENT_OUTSIDE_SCENE"), [])  # a estrada fica fora

    def test_who_enters_and_leaves_mid_turn_is_not_outside_the_scene(self):
        """DEV-20261123-02 (giraud_ashton T000038): a Frida segura o PC na escada por iniciativa e sobe; o Otto sai com o lote.
        Quem entra por iniciativa e percebe o evento, ou tem a saída gravada, não é vazamento; o resto segue avisando."""
        from support import op

        ev = {"type": "social", "summary": "Davi segura Ana na escada e sobe", "actors": [PC, "npc_davi"], "location": "loc_vila",
              "witnesses": [PC, "npc_davi"], "importance": 3}
        came = {"npc": "npc_davi", "decision": "segura Ana na escada e sobe", "uses_knowledge": [], "perceived": ["@0"],
                "initiative": True, "motive": ["@0"]}
        self.assertEqual(len(self.warns(self.play(events=[ev]), "EVENT_OUTSIDE_SCENE")), 1)
        self.assertEqual(self.warns(self.play(events=[ev], npc_decisions=[came]), "EVENT_OUTSIDE_SCENE"), [])
        self.assertEqual(len(self.warns(self.play(events=[ev], npc_decisions=[dict(came, initiative=False)]),
                                        "EVENT_OUTSIDE_SCENE")), 1)  # decisão sem iniciativa: presença esquecida (o Konrad da dante)
        left = op("world", "set", "entities/characters/npc_davi.json", "location", "loc_mata")
        self.assertEqual(self.warns(self.play(events=[ev], state_changes=[left]), "EVENT_OUTSIDE_SCENE"), [])
        # DEV-20261201-SL-22 (klein T000068): quem morre no turno não é testemunha que vazou
        dead = op("rules", "set", "entities/characters/npc_davi.json", "status", "dead")
        kill = dict(ev, summary="Ana mata Davi na escada")
        self.assertEqual(self.warns(self.play(events=[kill], state_changes=[dead]), "EVENT_OUTSIDE_SCENE"), [])

    def test_arrival_only_in_knowledge_warns(self):
        """T000181: o criado de Ansgar 'chega em dias' ficou 12 turnos só no saber, sem schedule, e o mundo nunca o trouxe."""
        from support import op

        self.play(intent={"type": "meta.config"}, config={"language": "pt-BR"}, resolution="mesa")
        know = lambda b: [{"holder": "npc_bruno", "item": {"belief": b, "about": [], "source": "told", "via": PC,  # noqa: E731
                                                           "confidence": "high"}}]
        msg = "O mensageiro de Ars chega em poucos dias com a carta do conde"
        self.assertEqual(len(self.warns(self.play(knowledge_changes=know(msg)), "ARRIVAL_UNSCHEDULED")), 1)
        sch = op("world", "append", "agent_state/world.json", "scheduled", {"id": "SCH0009", "day": self.c.today() + 3,
              "status": "pending", "description": "O mensageiro de Ars chega", "event": {"type": "world", "location": "loc_vila"}})
        self.assertEqual(self.warns(self.play(knowledge_changes=know(msg), state_changes=[sch]), "ARRIVAL_UNSCHEDULED"), [])
        retold = know("Bruno contou que a feira mensal enche a praça depois de amanhã")  # já é o SCH0001
        self.assertEqual(self.warns(self.play(knowledge_changes=retold), "ARRIVAL_UNSCHEDULED"), [])
        place = know("O mensageiro da Feira de Ars chega amanhã com a carta")  # só o nome em comum não cala
        self.assertEqual(len(self.warns(self.play(knowledge_changes=place), "ARRIVAL_UNSCHEDULED")), 1)
        self.assertEqual(self.warns(self.play(knowledge_changes=know("O mensageiro chegou ontem")), "ARRIVAL_UNSCHEDULED"), [])

    def test_errata_fixes_who_was_in_the_event(self):
        """T000194: o retcon tirou o K de Clara, e o E000264 seguia com ela em actors (o ledger diz quem esteve lá)."""
        ev = {"type": "social", "summary": "Ana conta a Bruno o segredo do poço", "actors": [PC, "npc_bruno", "npc_carla"],
              "location": "loc_vila", "witnesses": [], "importance": 4}
        eid = self.play(events=[ev])["assigned"]["events"][0]
        fix = {"event": eid, "field": "actors", "value": [PC, "npc_bruno"], "reason": "Carla estava no pátio"}
        retcon = dict(intent={"type": "meta.retcon"}, resolution="errata")
        self.assert_refused("SCHEMA", event_amend=[dict(fix, value="npc_bruno")], **retcon)
        self.play(event_amend=[fix], **retcon)
        led = next(e for rel in self.reopen().listdir("events") for e in self.c.load(rel)["events"] if e.get("id") == eid)
        self.assertEqual(led["actors"], [PC, "npc_bruno"])
        self.assertEqual(led["amended"][0]["old"], [PC, "npc_bruno", "npc_carla"])


class OffstageNamesTest(SandboxCase):
    """Decisões do autor (2026-10-27, pop-up): pack estreito de quem o jogador
    cita fora da cena; o 'evitar' e o aviso de termo novo ficam de fora (mediram mal)."""

    def warns(self, res, code):
        return [w["message"] for w in res["warnings"] if w["code"] == code]

    def test_errata_points_to_knowledge_that_still_says_it(self):
        """T000201: a errata trocou o 'frio' da narração do T000200, e o K1539 da Greta e o K1214 do Hugo seguiram 'frio'."""
        know = lambda b: [{"holder": "npc_bruno", "item": {"belief": b, "about": [PC], "source": "witnessed",  # noqa: E731
                                                           "confidence": "high"}}]
        res = self.play(narrative="Bruno sente um fio frio até Ana.", knowledge_changes=know("sinto um fio frio até Ana"))
        tid, kid = res["turn"], res["assigned"]["knowledge"][0]
        self.play(knowledge_changes=know("o poço da vila é frio"))  # outro turno: a errata não fala dele
        fix = {"turn": tid, "field": "narrative", "old": "um fio frio", "new": "um astro aceso", "reason": "retcon:imagem do Rei"}
        retcon = dict(intent={"type": "meta.retcon"}, resolution="errata", event_amend=[fix])
        msg = self.warns(self.play(**retcon), "AMEND_KNOWLEDGE")
        self.assertEqual(len(msg), 1)
        self.assertIn(f"{kid} npc_bruno «frio»", msg[0])
        self.assertEqual(msg[0].count(" npc_bruno «"), 1)
        fix2 = dict(fix, old="um astro aceso", new="uma estrela contida")  # o mesmo retcon já retira o K: cala
        out = [{"holder": "npc_bruno", "retract": kid, "reason": "retcon:imagem do Rei"}]
        self.assertEqual(self.warns(self.play(**dict(retcon, event_amend=[fix2], knowledge_changes=out)), "AMEND_KNOWLEDGE"), [])

    def test_turn_new_brings_who_the_player_names_from_outside_the_scene(self):
        """World Info do SillyTavern: 'avisar Konrad', 'escrever a Lorenz' (klein T000197–T000198)
        citam quem não está na cena, e nada dele chegava ao GM até ele buscar à mão."""
        from engine.memory import cited_lines

        know = [{"holder": "npc_davi", "item": {"belief": "Ana prometeu voltar a Ars", "about": [PC], "source": "told", "via": PC,
                                               "confidence": "high"}}]
        menu = ["Ficar na praça", "Escrever a Davi", "c", "d", "e"]
        self.play(knowledge_changes=know, narrative="A praça.\n\n" + "\n".join(f"{i}. {o}" for i, o in enumerate(menu + ["Outra ação (descreva)"], 1)),
                  menu={"options": menu})
        c = self.reopen()
        lines = cited_lines(c, "Mando um recado a Davi e conto a Bruno")
        self.assertEqual(len(lines), 2, lines)  # Bruno está na cena: o 🫂 já o traz
        self.assertIn("Davi (npc_davi) · em ", lines[1])
        self.assertIn("lembra do PC: K", lines[1])
        self.assertIn("Ana prometeu voltar a Ars", lines[1])
        self.assertEqual(cited_lines(c, "2"), lines[:1] + [lines[1]])  # a opção do menu pelo número
        self.assertEqual(cited_lines(c, "1"), [])
        self.assertEqual(cited_lines(c, "olho a davina"), [])  # minúscula não é nome
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["turn", "new", str(c.root), "--input", "Mando um recado a Davi"])
        self.assertIn("📇 Citados pelo jogador, fora da cena", buf.getvalue())


class GmArcTest(SandboxCase):
    """Arco do GM inflado: o Mestre criou o Bastien e seguiu
    trazendo NPC; o jogador só reagia e não tinha como sair). Decisões do autor (2026-10-27, pop-up): reagir não é
    escolher; 🏠 teto de iniciativa, 🚪 saída no menu, pedido de avanço honrado."""

    def turn_new(self) -> str:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["turn", "new", str(self.reopen().root), "--input", "ação de teste"])  # o play seguinte reusa o proposto
        return buf.getvalue()

    def warns(self, res, code):
        return [w["message"] for w in res["warnings"] if w["code"] == code]

    def test_house_that_pushes_shows_the_initiative_ceiling_once(self):
        """8 de 10 turnos com iniciativa de NPC (o piso é 1 a cada 3). O 🏠 sai ao cruzar o teto
        (2 × teto(10 ÷ 3) = 8) e não se repete no turno seguinte (social.json#initiative_ceiling)."""
        push = [{"npc": "npc_bruno", "decision": "traz um problema novo ao PC", "uses_knowledge": [], "perceived": [],
                 "initiative": True}]
        for _ in range(3):
            self.play()
        for _ in range(7):
            self.play(npc_decisions=push)
        self.assertNotIn("🏠 Teto de iniciativa", self.turn_new())  # 7 de 10
        self.play(npc_decisions=push)
        self.assertIn("🏠 Teto de iniciativa: 8 dos últimos 10", self.turn_new())
        self.play(npc_decisions=push)
        self.assertNotIn("🏠 Teto de iniciativa", self.turn_new())  # segue no teto: só de novo a cada janela

    def test_long_stay_in_one_place_asks_for_an_exit_in_the_menu(self):
        """35 turnos no solar, cinco falas por menu e nenhuma saída (narration.json#long_stay)."""
        for _ in range(19):
            self.play()
        self.assertEqual(turns.stay_streak(self.reopen()), (19, "loc_vila"))
        self.assertNotIn("🚪", self.turn_new())
        self.play()
        self.assertIn("🚪 20 turnos de jogo seguidos em Vila de Teste", self.turn_new())

    def test_player_asking_to_advance_is_honored(self):
        """'pode avançar até algo que me pare' (50 min) e 'ir pro próximo dia' (4h30): o pulo
        cortado por iniciativa de NPC. Pedido + turno curto avisa SKIP_SHORT; quem pediu o próximo dia vira o dia."""
        ask = "Ir até a arcada. Pode avançar até algo que me pare."
        self.assertEqual(len(self.warns(self.play(player_input=ask, time={"advance_minutes": 50}), "SKIP_SHORT")), 1)
        self.assertEqual(self.warns(self.play(player_input=ask, time={"advance_minutes": 240}), "SKIP_SHORT"), [])
        self.assertEqual(self.warns(self.play(player_input="Olho a praça.", time={"advance_minutes": 10}), "SKIP_SHORT"), [])
        nxt = "Durmo e vamos pro próximo dia."
        msg = self.warns(self.play(player_input=nxt, time={"advance_minutes": 240}), "SKIP_SHORT")
        self.assertIn("sem virar o dia", msg[0])
        self.assertEqual(self.warns(self.play(player_input=nxt, time={"advance_minutes": 1440}), "SKIP_SHORT"), [])

    def test_hour_skip_past_npc_who_wants_the_pc_warns(self):
        """Achado don_asura T000101: a Vivienne, de braço dado, pediu a cama, e o turno andou 4h30 até o treino da tarde.
        Pulo de horas para em quem procura o PC e importa, o íntimo primeiro (decisão do autor, 2026-11-14): aviso, porque
        a NPC que fala no fim do pulo já tem o menu como resposta."""
        wants = [{"npc": "npc_bruno", "decision": "pede que ele venha para a cama agora", "uses_knowledge": [], "perceived": [],
                  "motive": ["desejo"]}]
        here = {"present": [PC, "npc_bruno"]}
        msg = self.warns(self.play(npc_decisions=wants, scene=here, time={"advance_minutes": 273}), "SKIP_PAST_DESIRE")
        self.assertEqual(len(msg), 1)
        self.assertIn("npc_bruno", msg[0])
        self.assertEqual(self.warns(self.play(npc_decisions=wants, scene=here, time={"advance_minutes": 20}), "SKIP_PAST_DESIRE"), [])
        away = {"present": [PC]}
        self.assertEqual(self.warns(self.play(npc_decisions=wants, scene=away, time={"advance_minutes": 273}), "SKIP_PAST_DESIRE"), [])

    def test_npc_who_leaves_mid_skip_is_out_of_the_closing_scene(self):
        """Achado shaka_tenshinkage T000011: a Hinata pediu o bentô no Ichiraku, saiu às 14h com o Time 8 e o pulo de 260 min
        foi até o Kakashi; o GM a deixou no scene.present e o SKIP_PAST_DESIRE avisou. O present é a cena do fim do turno:
        quem saiu no meio fica fora, a decisão dela vale (quem estava na cena antes) e o aviso cala; o aviso diz isso."""
        wants = [{"npc": "npc_bruno", "decision": "promete o bentô de amanhã e sai com o time dela", "uses_knowledge": [],
                  "perceived": [], "initiative": True, "motive": ["desejo"]}]
        self.play(scene={"present": [PC, "npc_bruno"]})
        msg = self.warns(self.play(npc_decisions=wants, scene={"present": [PC, "npc_bruno"]}, time={"advance_minutes": 260}),
                         "SKIP_PAST_DESIRE")
        self.assertIn("scene.present", msg[0])
        rep = self.play(npc_decisions=wants, scene={"present": [PC]}, time={"advance_minutes": 260})
        self.assertEqual(self.warns(rep, "SKIP_PAST_DESIRE"), [])

    def test_skip_bounded_by_the_player_is_not_short(self):
        """Achado dante_silbern T000099: 'Pode pular a cena com Vera. Encerrar o restante da hora em elipse' andou 55 min
        e o SKIP_SHORT avisou. O jogador nomeou o fim (a cena, o resto da hora): o pulo parou onde ele disse
        (rules/narration.json#skip_request.bounded). O pedido aberto curto segue avisando (klein T000195)."""
        bounded = "Pode pular a cena com Vera. Encerrar o restante da hora em elipse."
        self.assertEqual(self.warns(self.play(player_input=bounded, skip_requested="Pode pular.",
                                              time={"advance_minutes": 55}), "SKIP_SHORT"), [])
        self.assertEqual(self.warns(self.play(player_input="Pode pular essa conversa.", time={"advance_minutes": 20}), "SKIP_SHORT"), [])
        self.assertEqual(len(self.warns(self.play(player_input="Pode pular até algo que me pare.",
                                                  time={"advance_minutes": 40}), "SKIP_SHORT")), 1)
        self.assertEqual(len(self.warns(self.play(player_input="Pula a cena e vamos pro próximo dia.",
                                                  time={"advance_minutes": 55}), "SKIP_SHORT")), 1)
