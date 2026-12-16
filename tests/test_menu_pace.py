"""Menu de 3 a 5 decisões e o ritmo da mesa (recado nº 30 do Designer, decisão do autor 2026-11-06).

Achado dante_silbern T000169–T000170: o engine exigia exatamente 5 opções, e a vaga sobrando virava pedaço de
informação e rotina (30 opções de "perguntar a quem está em cena" em 128 menus da dante; 13 em 175 na klein). O
`config.pace = acelerado_total` só aparecia no recap. Regras: policies/narration.md §6.4, rules/narration.json#menu_size
e #pace.
"""

from __future__ import annotations

import contextlib
import io
import json

from support import SandboxCase

from engine import cli, memory, narration, turns
from engine.apply import apply_turn
from engine.errors import EngineError
from engine.validate import validate_campaign

THREE = 'menu "Ir ao vau" "Falar com Carla" "Esperar a noite"'


class MenuSizeTest(SandboxCase):
    def test_three_options_put_the_free_one_in_slot_four(self):
        """Menu de 3: a livre é a 4, sem MENU na auditoria e sem MENU_SHAPE no validate."""
        tid, _ = turns.new_turn(self.c, "procuro com o Bruno o rastro dos lobos", "social.talk")
        text = "Bruno coça a barba.\n\n1. Ir ao vau\n2. Falar com Carla\n3. Esperar a noite\n4. Outra ação (descreva)"
        res = turns.add_pieces(self.c, [THREE, f"set narrative '{text}'"])
        self.assertNotIn("MENU", " ".join(w["message"] for w in res["warnings"] if w["code"] == "NARRATION"))
        apply_turn(self.reopen(), tid)
        c = self.reopen()
        self.assertEqual(c.load("scene.json")["pending_menu"]["free"], "4. Outra ação (descreva)")
        self.assertEqual(c.load(f"turns/{tid}.json")["menu"]["free"], "4. Outra ação (descreva)")
        self.assertNotIn("MENU_SHAPE", [w["code"] for w in validate_campaign(c).warnings])
        checks = {ch["code"]: ch["ok"] for ch in narration.audit_turn(c, c.load(f"turns/{tid}.json"))["checks"]}
        self.assertTrue(checks["MENU"])

    def test_menu_outside_the_range_is_refused(self):
        """2 e 6 opções: o turn add recusa com MENU_SIZE e aponta a regra."""
        turns.new_turn(self.c, "procuro com o Bruno o rastro dos lobos", "social.talk")
        for line in ('menu "a" "b"', 'menu "a" "b" "c" "d" "e" "f"'):
            with self.subTest(line=line):
                with self.assertRaises(EngineError) as ctx:
                    turns.add_pieces(self.c, [line])
                self.assertEqual(ctx.exception.code, "MENU_SIZE")
                self.assertIn("rules/narration.json#menu_size", str(ctx.exception))

    def test_recap_and_option_follow_the_menu_size(self):
        """O recap serve a livre no número certo, e --option 4 num menu de 3 manda a outra ação por --input."""
        self.play(menu={"options": ["a", "b", "c"]})
        recap = memory.recap_text(memory.recap(self.reopen()))
        self.assertIn("   4. Outra ação (descreva)", recap)
        self.assertNotIn("6. Outra ação", recap)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(["turn", "new", "teste", "--json", "--option", "4"])
        self.assertEqual((code, json.loads(out.getvalue())["errors"][0]["code"]), (1, "MENU_OPTION"))


class PaceTest(SandboxCase):
    def set_pace(self, pace: str) -> None:
        meta = self.c.path("campaign.json")
        data = json.loads(meta.read_text(encoding="utf-8"))
        data.setdefault("config", {})["pace"] = pace
        meta.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def turn_new(self) -> str:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["turn", "new", str(self.reopen().root), "--input", "ação de teste"])
        return buf.getvalue()

    def day(self, n: int) -> None:
        for i in range(n):  # lugares alternados: o 🚪 do lugar não dispara
            self.play(scene={"location": "loc_mata" if i % 2 else "loc_vila"})

    def test_acelerado_total_opens_the_door_at_eight_turns(self):
        """acelerado_total: o 🚪 do dia longo vem com 8 turnos de jogo no mesmo dia, e o recap aponta a regra do ritmo."""
        self.set_pace("acelerado_total")
        self.day(7)
        self.assertNotIn("🚪", self.turn_new())
        self.play(scene={"location": "loc_vila"})
        self.assertIn("🚪 8 turnos de jogo no mesmo dia", self.turn_new())
        self.assertIn("pace=acelerado_total (rules/narration.json#pace)", memory.recap_text(memory.recap(self.reopen())))

    def test_acelerado_keeps_the_long_stay_count(self):
        """acelerado (a klein): sem entrada em #pace, segue o long_stay.same_day (15 e a cada 10)."""
        self.set_pace("acelerado")
        self.day(8)
        self.assertNotIn("🚪", self.turn_new())
        recap = memory.recap_text(memory.recap(self.reopen()))
        self.assertIn("pace=acelerado", recap)
        self.assertNotIn("rules/narration.json#pace", recap)


class MenuDayTest(PaceTest):
    """P-09 (decisão do autor de 2026-11-29): no dia longo o menu marca a opção que vira o dia (--day) ou diz por que a cena
    fica (--day-skip); o 🚪 sozinho trouxe a saída em 2 de 19 menus na don e 2 de 16 na dante."""

    MENU = {"options": ["Ir ao vau", "Falar com Carla", "Dormir até a manhã seguinte"], "free": "4. Outra ação (descreva)", "keep": [1, 2, 3]}

    def test_long_day_menu_marks_the_day_option(self):
        self.set_pace("acelerado_total")
        self.day(8)
        self.assertNotIn("🕰️ Dia longo", self.turn_new())
        turns.discard_turn(self.reopen(), "T" + str(len(self.reopen().listdir("turns"))).zfill(6))
        self.play(menu=dict(self.MENU))  # o 9º passa
        self.assertIn("🕰️ Dia longo: 10º turno", self.turn_new())
        turns.discard_turn(self.reopen(), "T" + str(len(self.reopen().listdir("turns"))).zfill(6))
        self.assert_refused("MENU_DAY", menu=dict(self.MENU))
        self.assert_refused("MENU_DAY", menu=dict(self.MENU, day=7))
        self.play(menu=dict(self.MENU, day=3))
        self.play(menu=dict(self.MENU, day_skip="a Carla acabou de chegar com a notícia"))

    def test_fight_intimacy_and_the_turn_that_ends_the_day_do_not_ask(self):
        self.set_pace("acelerado_total")
        self.day(9)
        self.play(menu=dict(self.MENU), content_flags=["intimidade"])
        self.play(menu=dict(self.MENU), intent={"type": "combat.round"})
        self.play(menu=dict(self.MENU), time={"advance_minutes": 24 * 60})

    def test_it_is_a_table_option_by_pace(self):
        """Ritmo mexe com gosto (teste 4 do Demiurgus; autor, 2026-11-29): a mesa fora de menu_day.paces não leva a recusa."""
        self.set_pace("acelerado")
        self.day(12)
        self.assertNotIn("🕰️ Dia longo", self.turn_new())
        turns.discard_turn(self.reopen(), "T" + str(len(self.reopen().listdir("turns"))).zfill(6))
        self.play(menu=dict(self.MENU))


class MenuRepeatTest(SandboxCase):
    """klein_orleans T000227–T000230: a mesma opção em quatro menus, sem mudar nada (autor 16/12: 'Recusa, com saída')."""

    @staticmethod
    def menu(first, **extra):
        return {"options": ["Responder em português e deixar a CNN legendar", *first], "free": "4. Outra ação (descreva)", **extra}

    def test_the_third_menu_in_a_row_drops_the_option_or_says_what_it_changes(self):
        self.play(menu=self.menu(["Ir ao vau", "Falar com Carla"]))
        self.play(menu=self.menu(["Dormir na estalagem", "Comprar pão"]))
        third = ["Abrir a carta", "Treinar com o Bruno"]
        self.assert_refused("MENU_REPEAT", menu=self.menu(third))
        self.assert_refused("MENU_REPEAT", menu=self.menu(third) | {"options": ["**Responder em português, e deixar a CNN legendar.**", *third]})
        self.play(menu=self.menu(third), intent={"type": "meta.retcon"})  # o turno de mesa repete o menu e não conta
        tid, _ = turns.new_turn(self.reopen(), "penso na resposta", "social.talk")
        line = 'menu "Responder em português e deixar a CNN legendar" "Abrir a carta" "Treinar com o Bruno"'
        with self.assertRaises(EngineError):
            turns.add_pieces(self.reopen(), [line + ' --keep 1 "nada"'])
        res = turns.add_pieces(self.reopen(), [line + ' --keep 1 "a emissora perde o furo e se ofende"'])
        self.assertNotIn("MENU_REPEAT", [e["code"] for e in res["pending"]])
        self.assertIn("(a emissora perde o furo e se ofende)", self.reopen().load(f"turns/{tid}.json")["menu"]["options"][0])

    def test_the_option_the_player_chose_may_come_back(self):
        walk = "Seguir a trilha do vau até a noite"
        self.play(menu={"options": [walk, "Ir ao moinho", "Falar com Carla"]})
        self.play(player_input=walk, menu={"options": [walk, "Dormir na estalagem", "Comprar pão"]})
        self.play(menu={"options": [walk, "Abrir a carta", "Treinar com o Bruno"]})

    def test_the_round_of_a_fight_repeats_its_menu(self):
        for _ in range(3):
            self.play(intent={"type": "combat.round"}, menu={"options": ["Atacar o lobo", "Recuar", "Esperar"]})

    def test_the_day_option_may_come_back(self):
        for other in (["Ir ao vau", "Falar com Carla"], ["Dormir na estalagem", "Comprar pão"], ["Abrir a carta", "Treinar com o Bruno"]):
            self.play(menu=self.menu(other, day=1))


class TimeSpanTest(SandboxCase):
    """klein_orleans T000227 e T000230: 'three weeks ago' sobre o PC no 10º dia da campanha (autor 16/12: 'Avisa')."""

    def warned(self, text):
        from engine.apply_narrative import check_time_span
        from engine.errors import Report

        c, rep = self.reopen(), Report()
        check_time_span(c, {"intent": {"type": "social.talk"}, "clock_before": c.clock, "narrative": text}, rep)
        return "TIME_SPAN" in [w["code"] for w in rep.warnings]

    def test_a_span_longer_than_the_campaign_about_the_pc_warns(self):
        self.play()
        name = self.char()["profile"]["name"].split()[0]
        self.assertTrue(self.warned(f"— Three weeks ago, {name} was nobody."))
        self.assertTrue(self.warned(f"{name} chegou aqui há duas semanas."))
        self.assertFalse(self.warned(f"{name} chegou aqui há um dia."))
        self.assertFalse(self.warned("O moinho parou há duas semanas."))
        self.assertFalse(self.warned(f"{name} acordou.\nO moinho parou há duas semanas."))
