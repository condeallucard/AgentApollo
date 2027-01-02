"""O que a retomada lê depois de um resumo do chat, e o skip que esquece fluxos (leva 50).

Regras: a cena e o recap são o que o GM lê ao voltar (gm/memory.md, camada imediata); o skip processa todos os fluxos
(gm/time_and_world.md, Time skip); o aviso de pé não se repete a cada recusa; o agendado guarda o dia absoluto
(docs/state_format.md). Decisões do autor (2026-10-31, pop-up): SKIP_FLOWS é aviso com a lista; sessão aberta além de
config.session_long_turns (50) lembra o /salvar e o /sair.
"""

from __future__ import annotations

import contextlib
import io
import json

from support import PC, SandboxCase, op

from engine import cli
from engine import memory
from engine.apply import ValidationFailed, apply_turn
from engine.validate import validate_campaign

PCF = f"entities/characters/{PC}.json"
DAY = 1440


def codes(res) -> list[str]:
    return [w["code"] for w in res["warnings"]]


class SceneFallbackTest(SandboxCase):
    def test_last_image_falls_back_to_the_last_narrated_paragraph(self):
        """Sem `set scene.last_image`, a imagem ficava a de 23 turnos atrás."""
        self.play(narrative="Bruno ri.\n\n— Lobos? — pergunta.\n\nO sol desce atrás do moinho.\n\n— Amanhã.\n\n"
                            "1. a\n2. b\n3. c\n4. d\n5. e\n6. Outra ação (descreva)",
                  menu={"options": ["a", "b", "c", "d", "e"]})
        self.assertEqual(self.load("scene.json")["last_image"], "O sol desce atrás do moinho.")  # a fala e o menu ficam fora
        self.play(narrative="Outra coisa.", scene={"last_image": "a imagem que o GM escolheu"})
        self.assertEqual(self.load("scene.json")["last_image"], "a imagem que o GM escolheu")

    def test_recent_falls_back_to_the_first_event(self):
        """Sem memory.episodic nem intent.summary, a lembrança da cena parava."""
        self.play(intent={"summary": ""}, events=[{"type": "social", "summary": "Ana pergunta a Bruno pelos lobos",
                                                   "actors": [PC, "npc_bruno"], "witnesses": [], "importance": 3}])
        self.assertEqual(self.load("scene.json")["recent"][-1], "Ana pergunta a Bruno pelos lobos")

    def test_table_turn_does_not_become_scene_memory(self):
        """23 de 66 turnos meta das mesas (dante T000119, klein T000144…) empurravam um fato da cena para fora do
        scene.recent com o próprio resumo; o comentário do apply já dizia que turno de mesa não vira lembrança de cena."""
        self.play(intent={"summary": "Ana pergunta a Bruno pelos lobos"})
        before = self.load("scene.json")["recent"]
        self.play(intent={"type": "meta.config", "summary": "ajuste de dados da ficha"}, narrative="", menu=None,
                  state_changes=[op("gm", "set", f"entities/characters/{PC}.json", "profile.voice", "rouca")])
        self.assertEqual(self.load("scene.json")["recent"], before)

    def test_old_period_is_relabeled_without_slack_when_the_clock_moves(self):
        """'manhã do dia 56' às 12:15 passava pela folga de 1 h."""
        clock = self.load("world/clock.json")
        to_noon = 12 * 60 + 15 - int(clock["minute"])
        self.play(scene={"time_label": f"manhã do dia {clock['day']}"})
        self.play(time={"advance_minutes": to_noon})
        self.assertEqual(self.load("scene.json")["time_label"], f"meio-dia do dia {clock['day']}")
        self.play(scene={"time_label": f"manhã do dia {clock['day']}"})  # o rótulo que o GM grava continua valendo
        self.assertEqual(self.load("scene.json")["time_label"], f"manhã do dia {clock['day']}")


class SituationHourTest(SandboxCase):
    def test_situation_that_opens_with_the_wrong_hour_warns(self):
        """'Meia-noite do dia 56, no quarto' com o relógio ao meio-dia passava calado."""
        day = self.load("world/clock.json")["day"]
        self.play(scene={"situation": f"Meia-noite do dia {day}, no quarto de Ana"})
        self.assertIn("scene.situation abre", " ".join(w["message"] for w in validate_campaign(self.reopen()).warnings
                                                         if w["code"] == "TIME_LABEL_CLOCK"))

    def test_hour_later_in_the_situation_is_a_plan_not_the_clock(self):
        self.play(scene={"situation": "Ana e Bruno combinam partir para a mata ao anoitecer"})
        self.assertNotIn("scene.situation abre", " ".join(w["message"] for w in validate_campaign(self.reopen()).warnings))


class SkipFlowsTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        for rel, edit in ((f"relationships/npc_bruno.json", lambda d: d["edges"][0].update(bond=2)),
                          ("agent_state/npc_bruno.json", lambda d: d.update(trajectory="desconfia da Ana, mas quer ajuda"))):
            path = self.c.root / rel
            data = json.loads(path.read_text(encoding="utf-8"))
            edit(data)
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.reopen()

    def skip(self, **fields):
        return self.play(intent={"type": "time.skip"}, time={"advance_minutes": 2 * DAY}, **fields)

    def test_skip_of_days_lists_the_flows_it_did_not_touch(self):
        """O salto de 2 dias sem trajetória, finanças, fama nem rumor."""
        res = self.skip()
        msg = next(w["message"] for w in res["warnings"] if w["code"] == "SKIP_FLOWS")
        for part in ("2 dia(s)", "trajetória de npc_bruno", "finanças do PC", "fama e rumor"):
            self.assertIn(part, msg)

    def test_touched_flows_leave_the_list(self):
        res = self.skip(state_changes=[op("gm", "set", "agent_state/npc_bruno.json", "trajectory", {"procura": "confia na Ana"}),
                                       op("rules", "inc", PCF, "money.copper", -20, reason="custo de vida, 2 dias")])
        msg = next(w["message"] for w in res["warnings"] if w["code"] == "SKIP_FLOWS")
        self.assertNotIn("trajetória", msg)
        self.assertNotIn("finanças", msg)
        self.assertIn("fama e rumor", msg)

    def test_hours_inside_the_day_are_not_a_skip(self):
        self.assertNotIn("SKIP_FLOWS", codes(self.play(time={"advance_minutes": 600})))


class ScheduledPastTest(SandboxCase):
    def test_hand_written_relative_day_is_refused(self):
        """Agendado escrito à mão com "day": 14 (relativo) venceu no tick seguinte."""
        self.assert_refused("SCHEDULED_PAST", state_changes=[
            op("world", "append", "agent_state/world.json", "scheduled",
               {"id": "SCH0002", "day": 14, "status": "pending", "description": "casacos prontos"})])
        today = self.load("world/clock.json")["absolute_day"]
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled",
                                    {"id": "SCH0002", "day": today + 3, "status": "pending", "description": "casacos prontos"})])


    def test_what_was_already_played_enters_done_with_its_event(self):
        """Achado shaka T000090: a fila_01 jogada no dia 9 não saía da pendência, porque o agendado passado com status done
        era recusado; entra com fulfilled_by de um evento do ledger, e o id inventado segue recusado."""
        row = {"id": "SCH0003", "day": 1, "status": "done", "description": "a feira que já foi", "fulfilled_by": "E999999"}
        self.assert_refused("SCHEDULED_PAST", state_changes=[op("world", "append", "agent_state/world.json", "scheduled", row)])
        eid = next(e["id"] for r in sorted((self.c.root / "events").glob("*.json"))
                   for e in json.loads(r.read_text(encoding="utf-8")).get("events", []))
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled", dict(row, fulfilled_by=eid))])

class StandingWarningsTest(SandboxCase):
    def test_refused_batch_does_not_repeat_the_standing_warnings(self):
        """Cada `turn add` recusado repetia os avisos crônicos da campanha (UNUSED_TRAIT ×8, CASUAL_FEATS_MISSING, FEW_THREADS)."""
        threads = json.loads((self.c.root / "threads.json").read_text(encoding="utf-8"))
        threads["threads"][2]["status"] = "resolved"  # 2 fios ativos: FEW_THREADS fica de pé
        (self.c.root / "threads.json").write_text(json.dumps(threads, ensure_ascii=False), encoding="utf-8")
        standing = {w["code"] for w in validate_campaign(self.reopen()).warnings}
        self.assertIn("FEW_THREADS", standing)
        tid = self.propose(state_changes=[op("rules", "inc", PCF, "money.copper", -5000)])
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, tid)
        self.assertIn("POST_STATE_INVALID", ctx.exception.report.codes())
        self.assertEqual([w for w in ctx.exception.report.warnings if w["code"] in standing], [])


class RecapTest(SandboxCase):
    def test_open_menu_names_its_turn_and_the_last_applied(self):
        """Depois do resumo do chat, o GM renarrou o T000284 sem gravar."""
        res = self.play(menu={"options": ["a", "b", "c", "d", "e"]})
        text = memory.recap_text(memory.recap(self.reopen()))
        self.assertIn(f"MENU EM ABERTO do {res['turn']} · último turno aplicado {res['turn']}", text)

    def test_recap_carries_the_adult_tone(self):
        """Recado nº 13 do Designer: o Mestre da dante não abriu o content.md em 4 turnos de noitada; o ⚙️ CONFIG omitia o
        config.content. A linha 🔞 leva o tom, as cenas sem cada tema e quem o carrega na cidade da cena."""
        self.assertIn("🔞 tom adulto, sem nível (policies/content.md §2)", memory.recap_text(memory.recap(self.reopen())))
        self.play(intent={"type": "meta.config"}, config={"content": {"themes": {"slavery": "present", "tragedy": "background"}}})
        self.play(narrative="A vila acorda.")
        text = memory.recap_text(memory.recap(self.reopen()))
        self.assertIn("escravidão=present (1 cenas sem; ninguém gravado em Vila de Teste)", text)
        self.assertIn("tragédia=background (0 cenas sem; ninguém gravado em Vila de Teste)", text)
        self.play(intent={"type": "meta.ledger"}, state_changes=[op("world", "set", "world/locations/loc_vila.json", "state",
                                                                    "no moinho, dois homens servem por dívida impagável")])
        self.assertIn("escravidão=present (1 cenas sem; em Vila de Teste: Vila de Teste (loc_vila))",
                      memory.recap_text(memory.recap(self.reopen())))

    def test_option_copies_the_exact_menu_text(self):
        """O "Opção N" era digitado à mão (recado nº 3 do Designer)."""
        self.play(menu={"options": ["a", "Dizer: — Você é bonita.", "c", "d", "e"]})

        def new(*extra):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = cli.main(["turn", "new", "teste", "--json", *extra])
            return code, json.loads(out.getvalue())
        code, env = new("--option", "7")
        self.assertEqual((code, env["errors"][0]["code"]), (1, "MENU_OPTION"))
        code, env = new("--option", "2", "--input", "mas baixinho")
        self.assertEqual(code, 0)
        self.assertEqual(self.reopen().load(f"turns/{env['data']['turn']}.json")["player_input"],
                         "Opção 2: Dizer: — Você é bonita. — mas baixinho")

    def test_long_open_session_is_named_in_the_recap_and_every_tenth_turn_new(self):
        """dante S0005: 194 turnos de jogo abertos; klein, a maior teve 42 (decisão do autor: teto 50)."""
        meta = json.loads((self.c.root / "campaign.json").read_text(encoding="utf-8"))
        meta["config"]["session_long_turns"] = 2
        (self.c.root / "campaign.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        self.reopen()
        self.play()
        self.play()
        self.assertIsNone(memory.session_long_line(self.reopen()))  # 2 turnos: no teto, não acima
        self.play()
        self.assertIn("aberta há 3 turnos de jogo", memory.recap_text(memory.recap(self.reopen())))
        self.assertIsNotNone(memory.session_long_line(self.c, every=10))  # o 1º acima do teto
        self.play()
        self.assertIsNone(memory.session_long_line(self.reopen(), every=10))  # e só de 10 em 10 depois

    def test_checkpoint_counts_play_turns_since_the_table_cursor(self):
        """Recado nº 11 do Designer (dante T000046): 23 e 20 turnos por chat sem cursor nem commit, e o ⏳ da sessão
        não via, porque a sessão atravessa chats. Conta turnos de jogo (sem meta.) depois do cursor da mesa."""
        meta = json.loads((self.c.root / "campaign.json").read_text(encoding="utf-8"))
        meta["config"]["checkpoint_turns"] = 2
        (self.c.root / "campaign.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        self.reopen()
        self.play()
        self.play()
        self.play(intent={"type": "meta.config"}, player_input="")
        self.assertIsNone(memory.checkpoint_line(self.reopen()))  # 2 de jogo: no teto; o meta não conta
        self.play()
        self.assertIn("⏳ checkpoint: 3 turnos de jogo", memory.checkpoint_line(self.reopen()) or "")
        memory.write_retomar("jogo", campaign=self.c.root.name, next_step="teste")  # o /salvar regrava o cursor
        self.assertIsNone(memory.checkpoint_line(self.reopen()))

    def test_checkpoint_also_by_weight_and_every_turn_and_the_save_shows_the_review(self):
        """Recado nº 22: a dante de T000113 a T000127 teve 232 KB de turno e o ⏳ não disparou (12 de jogo, teto 12). O peso
        conta com os meta, e o aviso repete a cada turno acima do teto. O /salvar mostra a revisão de vínculo e fama, que só
        rodava no /sair (a S0003 ficou 45 turnos sem nenhuma)."""
        meta = json.loads((self.c.root / "campaign.json").read_text(encoding="utf-8"))
        meta["config"].update(checkpoint_turns=0, checkpoint_kb=1)
        (self.c.root / "campaign.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        self.play()  # depois da sessão zero, que não pesa
        self.play(intent={"type": "meta.config"}, player_input="", resolution="x" * 1500)
        line = memory.checkpoint_line(self.reopen()) or ""
        self.assertIn("KB de turno (teto 1, config.checkpoint_kb)", line)
        self.assertNotIn("turnos de jogo", line)  # checkpoint_turns 0 desliga a conta por turno
        self.play()
        self.assertIsNotNone(memory.checkpoint_line(self.reopen()))  # e repete
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["retomar", "--mode", "jogo", "--campaign", str(self.c.root), "--next", "teste"])
        self.assertIn("🤝 Vínculos sem revisão", out.getvalue())
        self.assertIsNone(memory.checkpoint_line(self.reopen()))


class KnowsFilterTest(SandboxCase):
    def test_about_and_last_narrow_the_list(self):
        """`knows` da Mila despejava 211 itens (~53 KB) sem filtro."""
        def run(*extra) -> list[dict]:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                cli.main(["knows", "teste", "npc_bruno", "--json", *extra])
            return json.loads(out.getvalue())["data"]["items"]
        everything = run()
        self.assertGreater(len(everything), 1)
        self.assertEqual([i["belief"] for i in run("--about", "moleiro")], ["O moleiro deve dinheiro ao agiota"])
        self.assertEqual(run("--last", "1"), [max(everything, key=lambda i: int(i["id"][1:]))])
