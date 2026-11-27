"""O mundo anda sem o PC empurrar: tempo, elenco, privacidade e fama.

Recado nº 26 do Designer (2026-11-06), achado dante_silbern T000159 ("ninguém quer e ninguém vai atrás"): 51 turnos em
3 dias; Gerard e Pernida em cena quase sempre, e o G3 deles (recomendar candidatos) nunca virava lance; o Dante sozinho em
12% das cenas; renome 21 em Ars e nenhuma regra fazendo a fama atrair alguém. Regras: rules/narration.json#long_stay
(same_day), rules/social.json#npc_initiative (in_scene, seeks), #scene_cast, #cast_rotation (absent_days) e #fame.draw.
"""

from __future__ import annotations

import contextlib
import io
import json

from support import PC, START_DAY, SandboxCase, create, op

from engine import cli, memory
from engine import turns as turns_mod

DAY = 1440


class WorldMovesTest(SandboxCase):
    def turn_new(self) -> str:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["turn", "new", str(self.reopen().root), "--input", "ação de teste"])  # o play seguinte reusa o proposto
        return buf.getvalue()

    def advance(self, days):
        return turns_mod.advance_time(self.reopen(), days * DAY, kind="world.tick", note=f"{days} dias passam")

    def warns(self, res, code):
        return [w["message"] for w in res["warnings"] if w["code"] == code]

    # ------------------------------------------------------------ A) o dia longo (long_stay.same_day)
    def test_long_day_asks_for_a_cut_with_the_next_clock(self):
        """15 turnos de jogo no mesmo dia: o 🚪 pede no menu uma saída que faça o tempo andar e diz o próximo relógio do
        mundo (o fio dos lobos, dia +3). Antes, só o lugar contava (20 turnos). O ritmo acelerado_total (o do preset) tem
        contagem própria desde o recado nº 30 (tests/test_menu_pace.py); aqui, o acelerado, que segue no long_stay.same_day."""
        meta = self.c.path("campaign.json")
        data = json.loads(meta.read_text(encoding="utf-8"))
        data.setdefault("config", {})["pace"] = "acelerado"
        meta.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        for i in range(14):  # lugares alternados: o 🚪 do lugar não dispara
            self.play(scene={"location": "loc_mata" if i % 2 else "loc_vila"})
        self.assertNotIn("🚪", self.turn_new())
        self.play(scene={"location": "loc_vila"})
        out = self.turn_new()
        self.assertIn("🚪 15 turnos de jogo no mesmo dia", out)
        self.assertIn("o que vence enquanto isso: relógio: Lobos na mata (K450 Primavera 4)", out)
        self.assertEqual(turns_mod.day_streak(self.reopen()), 15)

    def test_long_day_stays_quiet_in_combat_and_resets_with_the_day(self):
        """Fora de combate (a saída não cabe na luta); o dia que vira zera a conta."""
        for _ in range(15):
            self.play()
        self.play(state_changes=[create("rules", "world/encounter.json", {"active": True, "round": 1, "order": [], "participants": []})])
        self.assertNotIn("🚪", self.turn_new())
        self.play(state_changes=[op("rules", "set", "world/encounter.json", "active", False)], time={"advance_minutes": DAY})
        self.assertEqual(turns_mod.day_streak(self.reopen()), 1)

    # ------------------------------------------------------------ B) a iniciativa em cena traz o objetivo
    def test_in_scene_initiative_carries_the_goal_and_the_search(self):
        """A iniciativa em cena dizia só 'age em cena (está presente)': o NPC reagia ao PC e o objetivo dele nunca andava.
        Agora traz o avanço (o objetivo parado há mais tempo) e, com goals[].seeks, o oráculo e o check da busca."""
        self.play(state_changes=[op("world", "set", "agent_state/npc_bruno.json", "goals[0].seeks",
                                    {"what": "um ferreiro adulto que queira aprender", "where": "loc_vila"})])
        pending = self.advance(5)["world_tick"]["pending"]
        line = next(p for p in pending if p.startswith("Iniciativa vencida: npc_bruno age em cena"))
        self.assertIn("pelo que quer: proteger a vila (motivo: G1)", line)
        self.assertIn("procura um ferreiro adulto que queira aprender em Vila de Teste: o oráculo diz se existe", line)
        self.assertNotIn("consentimento", line)
        recap = memory.recap_text(memory.recap(self.reopen()))
        self.assertIn("npc_bruno — lance: em cena — pelo que quer: proteger a vila", recap)

    def test_in_scene_advance_waits_for_the_scene_in_combat(self):
        """Em combate, ele reage à luta e o avanço roda fora de cena quando a cena acabar (social.json#npc_initiative.in_scene)."""
        self.play(state_changes=[create("rules", "world/encounter.json", {"active": True, "round": 1, "order": [], "participants": []})])
        pending = self.advance(5)["world_tick"]["pending"]
        line = next(p for p in pending if p.startswith("Iniciativa vencida: npc_bruno age em cena"))
        self.assertIn("a luta está aberta: reage à cena, e o avanço (proteger a vila (motivo: G1)) roda fora de cena", line)

    def test_seeks_needs_what_and_an_existing_place(self):
        """seeks sem 'what' ou com lugar que não existe é recusado: a busca precisa de onde rolar (rules/domain.json#population_floor)."""
        self.assert_refused("SCHEMA", state_changes=[op("world", "set", "agent_state/npc_bruno.json", "goals[0].seeks",
                                                        {"what": "ferreiro", "where": "loc_nao_existe"})])
        self.play(state_changes=[op("world", "set", "agent_state/npc_bruno.json", "goals[0].seeks", {"what": "ferreiro"})])

    # ------------------------------------------------------------ C) privacidade e elenco
    def room(self, private_to):
        return create("world", "world/locations/loc_quarto_ana.json",
                      {"id": "loc_quarto_ana", "name": "Quarto de Ana", "kind": "edificio", "parent": "loc_vila",
                       "private_to": private_to})

    def test_private_room_warns_who_enters_without_a_motive(self):
        """O quarto do PC: sozinho por padrão. Quem entra sem decisão com motivo no turno leva SCENE_PRIVATE; quem tem
        motivo gravado (bate na porta) ou está em private_to (o cônjuge) entra sem aviso (social.json#scene_cast.private)."""
        self.play(state_changes=[self.room([])])
        res = self.play(scene={"location": "loc_quarto_ana", "present": [PC, "npc_bruno"]})
        self.assertIn("npc_bruno", self.warns(res, "SCENE_PRIVATE")[0])
        self.play(scene={"location": "loc_vila", "present": [PC]})
        knock = {"npc": "npc_bruno", "decision": "bate na porta do quarto para avisar da patrulha", "uses_knowledge": [],
                 "perceived": [], "motive": ["G1"]}
        res = self.play(scene={"location": "loc_quarto_ana", "present": [PC, "npc_bruno"]}, npc_decisions=[knock])
        self.assertEqual(self.warns(res, "SCENE_PRIVATE"), [])
        res = self.play(scene={"location": "loc_quarto_ana", "present": [PC]})
        self.assertEqual(self.warns(res, "SCENE_PRIVATE"), [])

    def test_private_to_lets_the_spouse_in(self):
        self.play(state_changes=[self.room(["npc_bruno"])])
        res = self.play(scene={"location": "loc_quarto_ana", "present": [PC, "npc_bruno"]})
        self.assertEqual(self.warns(res, "SCENE_PRIVATE"), [])

    def test_private_to_lists_characters(self):
        self.assert_refused("SCHEMA", state_changes=[self.room(["npc_ninguem"])])

    def test_cast_rotation_counts_days_and_trusts_recorded_reasons(self):
        """O aviso contava turnos (10): o companheiro que ia dormir em casa já disparava. Agora conta dias de jogo (3) e
        se cala se o NPC tem local na ficha e intenção no agent_state (cast_rotation.absent_days)."""
        tid = turns_mod.next_turn_id(self.reopen())
        bond = [op("npc:npc_bruno", "set", "relationships/npc_bruno.json", f"edges[to={PC}].bond", 2),
                op("npc:npc_bruno", "append", "relationships/npc_bruno.json", f"edges[to={PC}].history",
                   {"turn": tid, "change": 1, "why": "ela o ajudou com a cerca"})]
        self.play(state_changes=bond, narrative="Ação de teste.\n\n🤝 Bruno: afinidade → confiança", events=[{"type": "social", "summary": "Bruno conversa com Ana", "actors": [PC, "npc_bruno"],
                                               "location": "loc_vila", "importance": 2}])
        for _ in range(12):  # 12 turnos no mesmo dia, sem o Bruno: antes era aviso
            self.play(scene={"present": [PC]})
        self.assertEqual(memory.recap(self.reopen())["absent_bond_npcs"], [])
        self.advance(4)
        absent = memory.recap(self.reopen())["absent_bond_npcs"]
        self.assertEqual([a["npc"] for a in absent], ["npc_bruno"])
        self.assertGreater(absent[0]["days"], 3)
        self.play(state_changes=[op("world", "set", "agent_state/npc_bruno.json", "intentions", ["consertar a cerca em casa"]),
                                 op("rules", "set", "entities/characters/npc_bruno.json", "location", "loc_vila")])
        self.assertEqual(memory.recap(self.reopen())["absent_bond_npcs"], [])

    # ------------------------------------------------------------ C2) quem o PC não puxa sai do elenco (Demiurgus T-023)
    def write(self, rel: str, data: dict) -> None:
        path = self.reopen().root / rel
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def edit(self, rel: str, fn) -> None:
        data = json.loads((self.reopen().root / rel).read_text(encoding="utf-8")) if (self.reopen().root / rel).exists() else {}
        fn(data)
        self.write(rel, data)

    def test_npc_the_pc_ignores_leaves_the_active_cast(self):
        """Demiurgus T-023 (decisão do autor, 2026-11-26: 7 dias; rules/social.json#cast_rotation.drop_after_days): o NPC
        que o PC não puxa (nome na fala, alvo do intent, pergunta do oráculo) sai do elenco ativo e não vence iniciativa fora
        de cena; quem só aparece na prosa não conta como puxado. Antes, todo NPC com motivo reagia para sempre (don e dante
        lotavam: 40 de 42 e 45 de 54 citados nos últimos 20 turnos)."""
        from engine import world

        self.play(player_input="Visito o Bruno na oficina", mentions=["npc_bruno", "npc_carla"], scene={"present": [PC]})
        self.assertEqual(world.out_of_cast(self.reopen()), {})  # o Davi nunca apareceu, mas a ficha nasceu hoje: no elenco
        self.advance(6)
        self.assertNotIn("npc_bruno", world.out_of_cast(self.reopen()))  # 6 dias: segue
        self.advance(2)
        self.assertEqual(world.out_of_cast(self.reopen()).get("npc_bruno"), 8)
        self.assertEqual(world.out_of_cast(self.reopen()).get("npc_carla"), 8)  # aparecer na prosa não é ser puxado
        self.assertEqual(world.out_of_cast(self.reopen()).get("npc_davi"), 8)  # o relógio de quem não aparece corre da ficha
        self.edit("agent_state/npc_carla.json", lambda d: d.update({"npc": "npc_carla", "intentions": ["vigiar o portão"]}))
        due = dict(world.initiative_due(self.reopen(), self.reopen().today(), 0))
        self.assertNotIn("npc_carla", due)  # tem motivo, mas saiu do elenco: sem iniciativa fora de cena
        self.play(player_input="Procuro a Carla no portão", scene={"present": [PC]})
        self.assertNotIn("npc_carla", world.out_of_cast(self.reopen()))  # volta pelo PC no mesmo turno

    def test_active_cast_exceptions_hold_the_npc(self):
        """Demiurgus T-023: não saem o vínculo 2+ (o 1 sai), a cena íntima com o PC, o plano vivo, a agenda que o tem como
        ator, o fio against_pc e quem está na cena (rules/social.json#cast_rotation.drop_note)."""
        from engine import world

        self.play(player_input="Visito o Bruno, a Carla e o Davi", mentions=["npc_bruno", "npc_carla", "npc_davi"],
                  scene={"present": [PC]})
        self.advance(8)
        gone = lambda: set(world.out_of_cast(self.reopen()))  # noqa: E731
        self.assertTrue({"npc_bruno", "npc_carla", "npc_davi"} <= gone())
        edge = lambda bond, **kw: {"from": "npc_bruno", "edges": [{"to": PC, "bond": bond, **kw}]}  # noqa: E731
        self.write("relationships/npc_bruno.json", edge(1))
        self.assertIn("npc_bruno", gone())
        self.write("relationships/npc_bruno.json", edge(2))
        self.assertNotIn("npc_bruno", gone())
        self.write("relationships/npc_bruno.json", edge(0, intimate=[{"turn": "T000002", "line": "a primeira noite"}]))
        self.assertNotIn("npc_bruno", gone())
        self.edit("agent_state/npc_carla.json", lambda d: d.update({"npc": "npc_carla", "goals": [{"id": "G1", "text": "subir na guarda", "status": "active"}],
                                                                  "plan": {"goal": "G1", "steps": [{"text": "pedir ao capitão", "status": "active"}]}}))
        self.assertNotIn("npc_carla", gone())
        self.edit("agent_state/world.json", lambda d: d.setdefault("scheduled", []).append(
            {"id": "SCH9", "day": self.reopen().today() + 2, "status": "pending", "event": {"actors": ["npc_davi"], "summary": "visita"}}))
        self.assertNotIn("npc_davi", gone())
        self.edit("agent_state/world.json", lambda d: d.update({"scheduled": []}))
        self.edit("threads.json", lambda d: d.setdefault("threads", []).append({"id": "thread_x", "status": "active", "against_pc": ["npc_davi"]}))
        self.assertNotIn("npc_davi", gone())
        self.edit("threads.json", lambda d: d.update({"threads": [t for t in d["threads"] if t["id"] != "thread_x"]}))
        self.assertIn("npc_davi", gone())
        self.edit("scene.json", lambda d: d.update({"present": [PC, "npc_davi"]}))
        self.assertNotIn("npc_davi", gone())

    # ------------------------------------------------------------ D) a fama atrai gente
    def fame(self, renome=21, rumor=True):
        changes = [op("world", "set", "world/fame.json", "regions", {"loc_vila": {"renome": renome, "reputacao": 60, "epithets": []}})]
        news = [{"about": [PC], "statement": "Ana venceu o urso da mata sozinha", "accurate": True, "origin": "loc_vila",
                 "reach": [{"to": "loc_vila", "day": START_DAY + 1}]}] if rumor else []
        self.play(state_changes=changes, rumors=news,
                  events=[{"type": "combat", "summary": "Ana vence o urso na praça", "actors": [PC], "location": "loc_vila",
                           "witnesses": ["npc_bruno"], "importance": 5}])

    def test_fame_draw_weekly_with_fresh_news(self):
        """Renome 21 e um rumor entregue na região nos últimos 30 dias: a cada 7 dias, o tick lista FAME_DRAW com o oráculo
        --fame (21 × 2 = 42%) e a tabela de quem vem; a semana contada não se conta de novo."""
        self.fame()
        pending = self.advance(7)["world_tick"]["pending"]
        draw = [p for p in pending if p.startswith("FAME_DRAW loc_vila")]
        self.assertEqual(len(draw), 1, pending)
        self.assertIn("1 semana(s) com notícia nova (R0001)", draw[0])
        self.assertIn("--fame loc_vila", draw[0])
        self.assertIn("21 × 2 = 42%", draw[0])
        self.assertIn("rules/social.json#fame.draw.who", draw[0])
        self.assertEqual(self.load("agent_state/world.json")["fame_draw_last"]["loc_vila"], START_DAY + 7)
        self.assertFalse(any(p.startswith("FAME_DRAW") for p in self.advance(3)["world_tick"]["pending"]))

    def test_fame_draw_rolls_the_exact_chance_not_a_band(self):
        """Achado da don_asura (T000062): renome 98 dá 90% (teto), mas a faixa mais alta do oráculo é 70 e o d100 72 saiu NÃO.
        Com --fame a chance é a da fama: 72 é SIM. O GM não passa número, e o apply recusa chance que não é a da fama."""
        from engine import oracle
        from engine.apply_rolls import _check_rolls
        from engine.errors import EngineError, Report

        self.fame(renome=98)
        q, why = "alguém na vila procura Ana pelo que ouviu?", "fame.draw: renome 98 × 2 = 90%"
        res = oracle.run_oracle(self.reopen(), None, q, why=why, seen=True, fame="loc_vila", rng=lambda sides: 72)
        self.assertEqual((res["oracle"]["chance"], res["oracle"]["likelihood"], res["oracle"]["fame"]), (90, "fama", "loc_vila"))
        self.assertTrue(res["oracle"]["answer"].startswith("SIM"), res["oracle"])
        with self.assertRaises(EngineError):
            oracle.run_oracle(self.reopen(), "provavel", q, why=why, seen=True, fame="loc_vila")
        with self.assertRaises(EngineError):
            oracle.run_oracle(self.reopen(), None, q, why=why, seen=True, fame="loc_mata")
        for chance, codes in ((90, []), (99, ["ORACLE_FAME"])):
            rep = Report()
            _check_rolls(self.reopen(), {"turn": "T9", "oracle": [dict(res["oracle"], chance=chance)]}, rep)
            self.assertEqual([e["code"] for e in rep.errors if e["code"].startswith("ORACLE")], codes, rep.errors)

    def test_fame_draw_needs_fresh_news_and_the_threshold(self):
        """Sem rumor novo na região a janela fica fechada (a klein só recebe visita quando volta a ser assunto); abaixo de
        renome 20, nada."""
        self.fame(rumor=False)
        self.assertFalse(any(p.startswith("FAME_DRAW") for p in self.advance(7)["world_tick"]["pending"]))
        self.fame(renome=12)
        self.assertFalse(any(p.startswith("FAME_DRAW") for p in self.advance(7)["world_tick"]["pending"]))

    def test_fame_draw_window_closes_after_the_news_gets_old(self):
        """O rumor do dia +1 abre a janela até o dia +31: a semana do dia +35 já não tira (npc_initiative.discovery_days)."""
        self.fame()
        res = self.advance(35)["world_tick"]["pending"]
        draw = next(p for p in res if p.startswith("FAME_DRAW loc_vila"))
        self.assertIn("4 semana(s) com notícia nova", draw)  # dias +7, +14, +21, +28
