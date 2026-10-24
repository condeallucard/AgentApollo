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
from engine.ops import apply_op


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

    def test_wrong_piece_is_fixed_without_hand_editing_the_json(self):
        """Achado do Grok Bot (dante_silverhawk T000107): o `turn add` só acrescentava; o rumor com o @n errado foi
        corrigido no JSON à mão. `set` aceita caminho com índice, `drop` tira o pedaço e renumera o @n dos seguintes, e a
        saída lista todos os eventos do turno com o @n."""
        tid, rel = self.new("conto à vila o que houve")
        res = turns.add_pieces(self.c, ['event social "Ana fala com Bruno na praça" --witnesses npc_bruno',
                                        'event world "a feira enche a praça" --offscreen --location loc_vila',
                                        'event social "Carla escuta tudo da janela" --witnesses npc_carla',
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
        turns.add_pieces(self.c, ['event social "um erro" --witnesses npc_bruno', "drop events[2]", "set narrative 'Carla conta.'"])
        self.assertEqual(len(self.c.load(rel)["events"]), 2)  # tirado no mesmo lote em que entrou
        apply_turn(self.reopen(), tid)

    def test_public_takes_the_summary_text_not_a_flag(self):
        """Achado do Grok Bot (dante_silverhawk T000107): `--public true` gravava "true" como resumo público."""
        with self.assertRaises(EngineError) as ctx:
            self.new()
            turns.add_pieces(self.c, ['event social "Ana fala com Bruno" --witnesses npc_bruno --public true'])
        self.assertIn("resumo público", ctx.exception.message)

    def test_narration_audit_comes_before_the_seal_and_the_menu_is_appended(self):
        """Achado do Grok Bot (dante_silverhawk T000107): o MENU só acusava depois do apply, com o turno selado. Decisão do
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
        """Achado do Grok Bot (dante_silverhawk T000010): rumor antigo pelo montador, --since -N (dias atrás) ou o dia."""
        tid, rel = self.new("o que se conta na vila")
        today = self.c.today()
        turns.add_pieces(self.c, ['rumor "Uma luz azul caiu na estrada" --origin loc_vila --since -40',
                                  f'rumor "O moinho é assombrado" --origin loc_vila --since {today - 400}',
                                  "set narrative 'A vila conta.'"])
        apply_turn(self.reopen(), tid)
        self.assertEqual([r["started_day"] for r in self.reopen().load("world/rumors.json")["rumors"][-2:]], [today - 40, today - 400])

    def test_time_spans_follow_the_calendar(self):
        """Achado do Grok Bot (dante_silverhawk T000011): 4 anos contados como 1460 dias num ano de 360. O --since e o schedule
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
        """Achado do Grok Bot (dante_silverhawk T000014): quatro ações numa fala, e o TURN_LARGE só veio com o oráculo e os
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
        """Achado do Grok Bot (dante_silverhawk T000011): `set memory.amend --append '{…}'`, a forma do engine/README.md, dava
        BAD_OP (o turno novo não tinha a lista)."""
        self.play(memory={"episodic": "jura", "persistent": [{"kind": "promise", "text": "Ana jura guardar a vila", "importance": 5}],
                          "resolve_persistent": [], "chronicle": None})
        self.c = self.reopen()
        mid = self.c.load("memory/persistent.json")["items"][-1]["id"]
        tid, rel = self.new("lembro do juramento")
        turns.add_pieces(self.c, [["set", "memory.amend", json.dumps({"id": mid, "note": "a vila é Vila de Teste"}), "--append"]])
        self.assertEqual(self.c.load(rel)["memory"]["amend"], [{"id": mid, "note": "a vila é Vila de Teste"}])

    def test_remove_takes_an_object_key_out(self):
        """Achado do Grok Bot (dante_silverhawk T000011): `op remove` num campo de objeto pedia lista e 'match'; sem match, tira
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
        """Achados do Grok Bot (dante_silverhawk T000004–T000008): rumor, agendado e fio só entravam com JSON por set/op, e o id
        do agendado o GM inventava. As peças montam o mesmo registro; o engine dá o id SCH, o dia (+N) e o próximo tique do fio,
        e o '@n' do rumor vira o evento deste turno."""
        tid, rel = self.new("conto na praça como os lobos fugiram")
        today = self.c.today()
        turns.add_pieces(self.c, [
            'event social "Ana conta na praça como os lobos fugiram" --witnesses npc_bruno',
            'rumor "A moça da vila espantou os lobos sozinha" --origin loc_vila --about pc_ana --event @0',
            'schedule +3 "O moleiro paga a dívida" --at manhã --location loc_vila --actors npc_bruno --agenda',
            'schedule 99999 "A feira de outono"',
            'thread th_lobos "Os lobos voltam" --nature aventura --hook "a matilha perdeu o vau" --clock 4 --cadence 10',
            "set narrative 'A praça escuta.'",
        ])
        res = apply_turn(self.reopen(), tid)
        c = self.reopen()
        self.assertEqual(c.load("world/rumors.json")["rumors"][-1]["about_event"], res["assigned"]["events"][0])
        sch = c.load("agent_state/world.json")["scheduled"]
        self.assertEqual([(s["id"], s["day"], s.get("at")) for s in sch[1:]], [("SCH0002", today + 3, "manhã"), ("SCH0003", 99999, None)])
        self.assertEqual(sch[1]["event"], {"type": "world", "location": "loc_vila", "actors": ["npc_bruno"]})
        thread = c.load("threads.json")["threads"][-1]
        self.assertEqual(thread["clock"], {"segments": 4, "filled": 0, "cadence_days": 10, "next_tick_day": today + 10})
        # cabeçalho do turno (decisão do autor, 2026-10-18): o engine monta; no 📅 só o que o PC sabe (--agenda)
        head = turns.header_line(c, {"time": {"advance_minutes": 30}})
        self.assertRegex(head, r"^📍 Vila de Teste · 🕰️ Dia \d+ da \w+ de K\d+, [\w -]+ · 📅 O moleiro paga a dívida \(dia \d+ da \w+, manhã\)$")
        self.assertNotIn("feira", head.lower())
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
        """Disputa entre NPCs com prazo (Nemesis; docs/research/profundidade_gm_llm/relatorio.md #8), decisões do autor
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
        """Decisão do autor (2026-10-23, com o Grok Bot; revisão do main pelo Grok, item 3): disputa que toca a palavra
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
        # o pedaço inteiro entre aspas, um argumento só (achado do Grok Bot, dante_silverhawk T000021: "invalid choice")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["turn", "add", root, 'npc npc_bruno "sorri"']), 0)
        self.assertEqual(self.reopen().load(f"turns/{turns.next_turn_id(self.c)}.json")["npc_decisions"][-1]["decision"], "sorri")


class GrokT27T38Test(SandboxCase):
    """Achados do Grok Bot (dante_silverhawk T000027–T000038, 2026-10-19): turno aplicado sem nenhum pedaço (o lote
    recusado e o `| grep` engolindo o código de saída), `set config` que trocava o objeto inteiro, `--uses` sem jeito de
    citar o `know` do próprio lote, e o K de outro dono sem a pista do certo."""

    def test_turn_without_any_piece_is_refused(self):
        """Medido: no histórico, só os 2 vazios do Grok (T000027, T000038) e nenhum dos 203 do klein não têm pedaço,
        resolução nem narração."""
        self.assert_refused("TURN_EMPTY", resolution="")
        self.play(resolution="Ana espera; nada muda")  # resolução sozinha vale (meta sem mudança de estado)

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
        turns.add_pieces(self.c, ['event social "Ana sorri para Bruno" --witnesses npc_bruno',
                                  'know npc_bruno "Ana está nervosa" --about pc_ana --source deduced --confidence medium',
                                  'npc npc_bruno "pergunta se ela está bem" --uses @k0',
                                  "set resolution 'Bruno repara'"])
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
        """Achado do Grok Bot (dante_silverhawk T000029/T000033): o GM narrou o Rei Sem Mãos com gesto de mão e olhos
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
