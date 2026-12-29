"""O mundo evolui com o tempo e as consequências persistem.

Regras: relógios de facção e fios avançam pela cadência (SM §30, §38);
eventos agendados disparam; rumores viajam com atraso pelo tipo de local
(rules/social.json#rumor_propagation); o engine LISTA o que pede decisão
(iniciativa de NPC, prazos, estação) e nunca decide por eles
(agents/world.md); o tempo não volta.
"""

from __future__ import annotations

import json
import re
import unittest
from unittest import mock

from support import PC, START_DAY, SandboxCase, character, create, op

from engine import turns as turns_mod
from engine.apply import apply_turn
from engine.knowledge import knowledge_of
from engine.validate import validate_campaign
from engine.world import next_initiative_day

DAY = 1440


class TickTest(SandboxCase):
    def advance(self, days, kind="world.tick"):
        return turns_mod.advance_time(self.reopen(), days * DAY, kind=kind, note=f"{days} dias passam")

    def test_five_days_move_clocks_schedule_and_list_pending(self):
        res = self.advance(5)
        c = self.reopen()
        self.assertEqual(c.today(), START_DAY + 5)
        guard = c.faction("fac_guarda")["clocks"][0]
        self.assertEqual((guard["filled"], guard["next_tick_day"]), (1, START_DAY + 10))
        wolves = next(t for t in c.load("threads.json")["threads"] if t["id"] == "th_lobos")
        self.assertEqual(wolves["clock"]["filled"], 1)
        sched = c.load("agent_state/world.json")["scheduled"][0]
        self.assertEqual(sched["status"], "done")
        tick = res["world_tick"]
        self.assertTrue(any("Feira na vila" in r for r in tick["report"]))
        fair = [e for e in c.load("events/S0001.json")["events"] if "feira" in e["summary"].lower()][0]
        self.assertTrue(fair["offscreen"])
        self.assertEqual(fair["day"], START_DAY + 2)
        self.assertTrue(any("npc_bruno" in p for p in tick["pending"]))  # iniciativa vencida: o agente decide
        self.assertFalse(any("quest_ratos" in p for p in tick["pending"]))

    def test_thread_completes_without_the_pc(self):
        self.advance(5)
        res = self.advance(4)
        c = self.reopen()
        wolves = next(t for t in c.load("threads.json")["threads"] if t["id"] == "th_lobos")
        self.assertEqual(wolves["status"], "resolved")
        self.assertEqual(wolves["resolved_by"], "clock")
        self.assertIn("Os lobos atacam a vila", c.load_text("memory/chronicle.md"))  # importância 6
        pending = res["world_tick"]["pending"]
        self.assertTrue(any("th_lobos" in p for p in pending))
        self.assertTrue(any("Prazo vencido: quest quest_ratos" in p for p in pending))

    def test_thread_clock_stops_when_its_place_closed(self):
        """DEV-20261210-SL-69 (klein): o portal fechou na história, o fio dele seguiu ativo e o relógio do fio deu a
        ruptura dias depois. O lugar do related fechado (ou rompido pelo relógio dele) para o relógio do fio e avisa."""
        c = self.reopen()
        c.write_now("world/locations/loc_toca.json", {"id": "loc_toca", "type": "location", "name": "Toca", "closed": True})
        threads = c.load_copy("threads.json")
        next(t for t in threads["threads"] if t["id"] == "th_lobos")["related"] = ["npc_bruno", "loc_toca"]
        c.write_now("threads.json", threads)
        res = self.advance(9)
        c = self.reopen()
        wolves = next(t for t in c.load("threads.json")["threads"] if t["id"] == "th_lobos")
        self.assertEqual((wolves["status"], wolves["clock"]["filled"]), ("active", 0))
        self.assertFalse(any(s.get("consequence_of") == "th_lobos" for s in c.load("agent_state/world.json")["scheduled"]))
        self.assertTrue(any("th_lobos" in p and "loc_toca" in p for p in res["world_tick"]["pending"]))

    def test_thread_clock_consequence_survives_until_fulfilled(self):
        """AM-20261111-02: consequência de fio cheio fica devida no recap, sem expirar, até fulfills."""
        from engine import memory

        res = self.advance(9)
        sid = f"CONSEQ_th_lobos_{START_DAY + 9}"

        def scheduled():
            return next((s for s in self.load("agent_state/world.json")["scheduled"] if s["id"] == sid), None)

        s = scheduled()
        self.assertIsNotNone(s)
        self.assertEqual(s, {"id": sid, "day": START_DAY + 9, "status": "due", "reminder": True,
                             "consequence_of": "th_lobos", "description": "Consequência devida — Lobos na mata: Os lobos atacam a vila"})
        self.assertTrue(any(sid in p and f"--fulfills {sid}" in p for p in res["world_tick"]["pending"]))
        for days in (0, 1, 10):
            with self.subTest(days=days):
                if days:
                    self.advance(days)
                self.assertEqual(scheduled()["status"], "due")
                self.assertNotIn("missed", scheduled())
                text = memory.recap_text(memory.recap(self.reopen()))
                self.assertIn(f"⏳ Consequência devida: {s['description']} ({sid})", text)
                self.assertIn(f"--fulfills {sid}", text)
                self.assertEqual(sum(x["id"] == sid for x in self.load("agent_state/world.json")["scheduled"]), 1)
                self.assertFalse(validate_campaign(self.reopen()).errors)
        self.play(events=[{"type": "world", "summary": "A vila fecha os portões após o ataque dos lobos",
                           "actors": [], "importance": 3, "fulfills": sid}])
        self.assertEqual(scheduled()["status"], "done")
        recap = memory.recap(self.reopen())
        self.assertNotIn(sid, [s["id"] for s in recap["scheduled_due"]])
        self.assertNotIn(f"({sid}) — o evento", memory.recap_text(recap))
        self.assertFalse(validate_campaign(self.reopen()).errors)

    def test_quest_deadline_follows_the_choice_after_resume(self):
        """SM §38: aceitar a quest (status ou accepted_by) muda o que o prazo cobra, no tick e na retomada."""
        from engine import memory

        def resumed():
            return memory.recap_text(memory.recap(self.reopen()))

        Q = "quests/quest_ratos.json"
        ignored, failed = "outro aventureiro aceita", "o celeiro perde a safra"
        self.assertNotIn(ignored, resumed())
        self.assertIn(ignored, " ".join(self.advance(6)["world_tick"]["pending"]))
        self.assertIn(ignored, resumed())
        self.play(state_changes=[op("rules", "set", Q, "accepted_by", PC)])  # o Mestre grava quem aceitou e deixa "open"
        for prompt in (" ".join(self.advance(1)["world_tick"]["pending"]), resumed()):
            self.assertIn(failed, prompt)
            self.assertNotIn(ignored, prompt)
        self.play(state_changes=[op("rules", "set", Q, "accepted_by", None), op("rules", "set", Q, "status", "accepted"),
                                 op("rules", "set", Q, "on_fail", "")])
        self.assertIn("prazo vencido", resumed())
        self.assertNotIn(ignored, resumed())
        self.play(state_changes=[op("rules", "set", Q, "status", "failed")])
        self.assertNotIn("prazo vencido", resumed())

    def test_faction_clock_completion_leaves_due_consequence(self):
        """AM-20261111-02: relógio de facção cheio também cria consequência persistente, com ref composta."""
        self.advance(20)
        fac = self.reopen().faction("fac_guarda")
        clk = fac["clocks"][0]
        ref = f"fac_guarda_{clk['id']}"
        scheduled = self.load("agent_state/world.json")["scheduled"]
        s = next((s for s in scheduled if s.get("consequence_of") == ref), None)
        self.assertIsNotNone(s)
        self.assertEqual((s["id"], s["day"], s["status"], s["reminder"]),
                         (f"CONSEQ_{ref}_{START_DAY + 20}", START_DAY + 20, "due", True))
        self.assertEqual(s["description"], f"Consequência devida — {fac['name']}: {clk['on_complete']}")
        self.assertFalse(validate_campaign(self.reopen()).errors)

    def test_political_clock_completion_leaves_due_consequence(self):
        """AM-20261111-02: o relógio de poder do mapa político usa o id e o nome do poder."""
        power = self.load("world/political_map.json")["powers"][0]
        base = f"powers[id={power['id']}].clock"
        self.play(intent={"type": "meta.config"}, state_changes=[
            op("world", "set", "world/political_map.json", base + ".filled", power["clock"]["segments"] - 1),
            op("world", "set", "world/political_map.json", base + ".next_tick_day", START_DAY + 1)])
        self.advance(1)
        s = next((s for s in self.load("agent_state/world.json")["scheduled"]
                  if s.get("consequence_of") == power["id"]), None)
        self.assertIsNotNone(s)
        self.assertEqual((s["id"], s["status"]), (f"CONSEQ_{power['id']}_{START_DAY + 1}", "due"))
        self.assertEqual(s["description"], f"Consequência devida — {power['name']}: {power['clock']['on_complete']}")
        self.assertFalse(validate_campaign(self.reopen()).errors)

    def test_faction_clock_completion_is_an_offscreen_event(self):
        self.advance(20)
        c = self.reopen()
        clk = c.faction("fac_guarda")["clocks"][0]
        self.assertEqual((clk["filled"], clk["status"]), (4, "complete"))
        ev = [e for e in c.load("events/S0001.json")["events"] if e["type"] == "clock" and e.get("faction") == "fac_guarda"]
        self.assertEqual(len(ev), 1)
        self.advance(20)  # relógio completo não avança de novo
        self.assertEqual(self.reopen().faction("fac_guarda")["clocks"][0]["filled"], 4)

    def test_rumors_travel_by_distance(self):
        self.play(intent={"type": "combat.attack"}, events=[
            {"type": "combat", "summary": "Ana vence um urso na praça", "actors": [PC], "location": "loc_vila", "importance": 5}],
            rumors=[{"statement": "Ana matou TRÊS ursos com as mãos", "origin": "loc_vila", "about": [PC], "accurate": False}])
        rumor = self.load("world/rumors.json")["rumors"][0]
        reach = {r["to"]: r["day"] - START_DAY for r in rumor["reach"]}
        self.assertEqual(reach["loc_vila"], 1)
        self.assertEqual(reach["loc_fittoa"], 20)  # decisão do autor, 2026-11-09 (achado dante T000259): o reino em 45, não 90
        self.assertEqual(reach["loc_asura"], 45)
        self.assertEqual(reach["loc_ars"], 13)  # Roa está na cadeia, e a estrada Ars–Roa (rules/travel.json#routes) leva 12 dias
        text = "Ana matou TRÊS ursos com as mãos"

        def knows(who):
            return any(i["belief"] == text for i in knowledge_of(self.reopen(), who))

        self.assertFalse(knows("npc_carla"))  # ainda não chegou nem à vila
        self.advance(2)
        self.assertTrue(knows("npc_carla"))  # mesma vila: 1 dia
        self.assertFalse(knows("npc_davi"))  # Ars fica em outra região do reino
        self.advance(11)
        self.assertTrue(knows("npc_davi"))  # dia 13: chegou pela estrada de Roa
        res = self.advance(78)
        item = next(i for i in knowledge_of(self.c, "npc_davi") if i["belief"] == text)
        self.assertEqual((item["source"], item["accurate"], item["confidence"]), ("rumor", False, "low"))
        self.assertTrue(any("Troca de estação" in p for p in res["world_tick"]["pending"]))

    def test_rumor_weight_and_the_small_territory(self):
        """Achado dante T000259 (decisão do autor, 2026-11-09): o Vale de 350 km² ouvia Freixo em 90 dias, como o reino. O
        território pequeno e os povoados dele ouvem em 2 dias; o peso divide o prazo (rules/social.json#rumor_propagation)."""
        from engine.world import rumor_reach

        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[
            create("world", "world/locations/loc_vale.json", {"id": "loc_vale", "name": "Vale", "kind": "territorio",
                                                              "parent": "loc_asura", "cadastro": {"area_km2": 350}}),
            create("world", "world/locations/loc_freixo.json", {"id": "loc_freixo", "name": "Freixo", "kind": "vila", "parent": "loc_vale",
                                                                "routes": [{"to": "loc_vila", "days": 22, "mode": "terra"}]}),
            create("world", "world/locations/loc_salgueiro.json", {"id": "loc_salgueiro", "name": "Salgueiro", "kind": "aldeia",
                                                                   "parent": "loc_vale"})])
        c = self.reopen()
        days = lambda w=None: {r["to"]: r["day"] - START_DAY for r in rumor_reach(c, "loc_freixo", START_DAY, w)}
        self.assertEqual({k: days()[k] for k in ("loc_freixo", "loc_vale", "loc_salgueiro", "loc_asura")},
                         {"loc_freixo": 1, "loc_vale": 2, "loc_salgueiro": 2, "loc_asura": 45})
        self.assertEqual((days("notavel")["loc_asura"], days("extraordinario")["loc_asura"], days("extraordinario")["loc_vale"]), (23, 12, 1))
        back = {r["to"]: r["day"] - START_DAY for r in rumor_reach(c, "loc_vila", START_DAY)}  # achado dante T000263: a rota só em Freixo
        self.assertEqual((days()["loc_vila"], back["loc_freixo"]), (23, 23))
        self.assert_refused("SCHEMA", rumors=[{"statement": "x", "origin": "loc_freixo", "weight": "enorme"}])
        self.play(rumors=[{"statement": "O palácio subiu", "origin": "loc_freixo", "weight": "extraordinario"}])
        rec = self.load("world/rumors.json")["rumors"][-1]
        self.assertEqual((rec["weight"], {r["to"]: r["day"] - START_DAY for r in rec["reach"]}["loc_asura"]), ("extraordinario", 12))

    def test_rumor_spreading_at_its_origin_says_so(self):
        """"rumor R0001 chegou a loc_vila_alva", a própria origem, um dia
        depois. É a regra (rules/social.json#rumor_propagation, mesmo assentamento: 1 dia; decisão do autor, 2026-10-18):
        o rumor nasce com quem viu e vira conversa do lugar no dia seguinte. A linha diz isso."""
        self.play(rumors=[{"statement": "Ana fala com os lobos", "origin": "loc_vila"}])
        report = [r for r in self.advance(2)["world_tick"]["report"] if r.startswith("🗣️")]
        self.assertTrue(any("espalhou-se" in r and "loc_vila, a origem" in r for r in report), report)
        self.assertFalse(any("chegou a loc_vila" in r for r in report), report)

    def test_old_rumor_arrives_where_time_already_took_it(self):
        """O rumor vago de anos atrás ficou só no conhecimento da vila, escrito
        à mão (K0025; na klein_caelwyn K0017, K0018 e K0280), sem registro em world/rumors.json, e nunca chegou a Wishiru,
        que o fio diz que já falava dele. Rumor com started_day no passado (decisão do autor, 2026-10-18): o alcance conta
        desde aquele dia, o que o tempo já cobriu chega no mesmo apply, o resto viaja pelo tick; dia no futuro é recusado."""
        text = "Dizem que uma luz azul caiu na estrada"
        self.play(rumors=[{"statement": text, "origin": "loc_vila", "about": [PC], "accurate": True, "started_day": START_DAY - 25}])
        rumor = self.load("world/rumors.json")["rumors"][0]
        self.assertEqual(rumor["started_day"], START_DAY - 25)
        self.assertIn("loc_fittoa", rumor["delivered"])  # a região: 20 dias desde o começo
        self.assertNotIn("loc_asura", rumor["delivered"])  # o reino: 45

        def knows(who):
            return any(i["belief"] == text for i in knowledge_of(self.reopen(), who))

        self.assertTrue(knows("npc_carla"))  # a vila já tinha ouvido
        self.assertTrue(knows("npc_davi"))  # Ars, pela estrada de Roa: 13 dias
        self.advance(21)
        self.assertIn("loc_asura", self.load("world/rumors.json")["rumors"][0]["delivered"])
        self.assert_refused("SCHEMA", rumors=[{"statement": "x", "origin": "loc_vila", "started_day": self.reopen().today() + 1}])

    def test_time_never_goes_backwards(self):
        self.assert_refused("TIME_BACKWARDS", time={"advance_minutes": -60})

    def test_world_tick_without_time_still_lists_pending(self):
        self.play(intent={"type": "world.tick"})
        self.assertEqual(self.load("agent_state/world.json")["last_tick"]["day"], START_DAY)

    def test_consequences_of_ticks_survive_restart(self):
        self.advance(5)
        c = self.reopen()
        from engine import memory

        data = memory.recap(c)
        self.assertIn("npc_bruno", data["npc_initiative_due"])
        self.assertEqual(data["date"], "K450 Primavera 6, 08:00")

    def test_initiative_says_whether_the_npc_is_in_scene(self):
        """agents/world.md: NPC presente reage em cena; o tick não o manda agir 'fora de cena'."""
        res = self.advance(5)  # setup: npc_bruno está na cena, iniciativa no dia +4
        here = [p for p in res["world_tick"]["pending"] if p.startswith("Iniciativa vencida: npc_bruno age em cena (está presente)")]
        self.assertEqual(len(here), 1, res["world_tick"]["pending"])
        self.assertNotIn("age fora de cena", here[0])
        self.play(scene={"present": [PC]})
        res = self.advance(1)
        away = [p for p in res["world_tick"]["pending"] if p.startswith("Iniciativa vencida: npc_bruno age fora de cena — lance:")]
        self.assertTrue(away, res["world_tick"]["pending"])
        self.assertIn("(motivo: G1)", away[0])  # o lance traz o motivo do estado dele (rules/social.json#npc_initiative)

    def test_skip_reminds_recovery_of_who_is_hurt(self):
        """combat.json#hp_recovery / magic.json#recovery: o skip lembra quem precisa se recuperar; quem está inteiro não aparece."""
        res = self.advance(1)
        self.assertFalse([p for p in res["world_tick"]["pending"] if p.startswith("Recuperação")])
        self.play(state_changes=[{"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "stats.hp.current", "value": -5}])
        res = self.advance(3)
        rec = [p for p in res["world_tick"]["pending"] if p.startswith("Recuperação")]
        self.assertEqual(len(rec), 1)
        self.assertIn(f"{PC} PV 7/12", rec[0])

    def test_wound_at_the_end_of_the_turn_is_not_recovered_by_that_night(self):
        res = self.play(state_changes=[{"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "stats.hp.current", "value": -5}],
                        time={"advance_minutes": 2 * DAY})
        self.assertFalse([p for p in res["world_tick"]["pending"] if p.startswith("Recuperação")])

    def _hurt(self):
        self.play(state_changes=[{"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "stats.hp.current", "value": -5}])

    @staticmethod
    def _recovery(res):
        return [p for p in (res.get("world_tick") or {}).get("pending", []) if p.startswith("Recuperação")]

    def test_sleep_within_the_same_day_lists_recovery(self):
        """Achado klein_caelwyn T000074: Klein dorme das 03:40 até a manhã do mesmo dia e o engine não lembra a recuperação
        (magic.json#recovery.full_sleep); o gatilho era a virada da data, não o descanso."""
        self._hurt()
        res = self.play(intent={"type": "rest.sleep"}, time={"advance_minutes": 300})
        self.assertEqual(self.reopen().today(), START_DAY)
        self.assertEqual(len(self._recovery(res)), 1)

    def test_rest_declared_in_a_compound_turn_lists_recovery(self):
        """Turno composto (escrever, decalcar, dormir) tem o tipo da ação principal: o descanso vai em time.rest."""
        self._hurt()
        res = self.play(time={"advance_minutes": 300, "rest": "full_sleep"})
        self.assertEqual(len(self._recovery(res)), 1)

    def test_spent_and_slept_in_the_same_turn_is_listed_marked(self):
        """Cura (−mana) e sono no mesmo turno composto não listavam a
        recuperação (a ficha de antes estava cheia). O engine não sabe a ordem: lista marcado, e o GM decide."""
        spend = {"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "stats.hp.current", "value": -5}
        rec = self._recovery(self.play(time={"advance_minutes": 360, "rest": True}, state_changes=[spend]))
        self.assertEqual(len(rec), 1)
        self.assertIn(f"{PC} PV 7/12 (gasto neste turno", rec[0])
        self.assertFalse(self._recovery(self.play(time={"advance_minutes": 360, "rest": True},
                                                  state_changes=[dict(spend, value=5, reason="recovery:full_sleep")])))

    def test_scene_crossing_midnight_is_not_rest(self):
        """Achado klein_caelwyn T000067: uma conversa das 17:50 à 01:40 listou 'Recuperação' só por virar a data."""
        self._hurt()
        res = self.play(intent={"type": "social.talk"}, time={"advance_minutes": 1000})
        self.assertEqual(self.reopen().today(), START_DAY + 1)
        self.assertFalse(self._recovery(res))

    def test_recovery_applied_in_the_same_turn_is_not_listed_again(self):
        """Achado klein_caelwyn T000051: o turno já devolveu a mana e o tick ainda listava a recuperação pela ficha de antes."""
        self._hurt()
        res = self.play(intent={"type": "rest.sleep"}, time={"advance_minutes": DAY},
                        state_changes=[{"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "stats.hp.current",
                                        "value": 5, "reason": "recovery:full_sleep"}])
        self.assertFalse(self._recovery(res))

    def _bond(self, npc, bond):
        self.play(state_changes=[create("rules", f"relationships/{npc}.json", {"from": npc, "edges": [
            {"to": PC, "bond": bond, "attitude": "friendly", "romance": False, "wants": "", "wound": "", "last_scene": None, "history": []}]})])

    def test_bond_npc_without_schedule_takes_initiative(self):
        """Achado klein_caelwyn T000074: Liese (vínculo 4) nunca teve next_initiative e nunca venceu; NPC de vínculo
        (rules/social.json#cast_rotation.bond_at_least) sem agenda entra no ciclo (SM §38, presença contínua). Abaixo do
        vínculo mínimo, sem agenda continua sem iniciativa (o elenco de passagem não enche a lista)."""
        least = self.u.rules("social")["cast_rotation"]["bond_at_least"]
        self._bond("npc_carla", least - 1)
        self.assertFalse(any("npc_carla" in p for p in self.advance(1)["world_tick"]["pending"]))
        self.play(state_changes=[op("rules", "set", "relationships/npc_carla.json", "edges[to=pc_ana].bond", least),
                                 op("rules", "append", "relationships/npc_carla.json", "edges[to=pc_ana].history",
                                    {"turn": "T", "change": 1, "why": "teste"})],
                  narrative="Carla sorri.\n\n🤝 Carla: afinidade → confiança")  # a linha da subida (recado nº 37 A)
        self.assertTrue(any("Iniciativa vencida: npc_carla" in p for p in self.advance(1)["world_tick"]["pending"]))

    def test_story_npc_without_schedule_takes_initiative_by_its_own_reason(self):
        """Pedido do jogador (klein_caelwyn T000078): Ithriel tem vínculo 1, mas tem motivo (ler o disco de dia) e deve
        agir; Greta (a fama do 'Wyn') e Cordélia (a discrição da casa) avançam o próprio plano, quase sempre fora de cena;
        as cortesãs da noite paga (vínculo 0, sem intenção) ficam fora. Sem agenda, entra no ciclo quem tem motivo ativo
        (intenção, objetivo ativo ou plano) ou vínculo ≥ cast_rotation.bond_at_least."""
        def npc(cid, **state):
            self.play(state_changes=[create("rules", f"entities/characters/{cid}.json", character(cid)),
                                     create("world", f"agent_state/{cid}.json", dict({"npc": cid, "goals": [], "plan": None, "intentions": [],
                                                                                       "mood": None, "next_initiative": None}, **state))])
        npc("npc_disco", trajectory={"procura": "da curiosidade à parceria de estudo"}, intentions=["ver o disco com luz de dia"])
        npc("npc_paga", trajectory={"procura": "quer ser chamada de volta", "evita": "dizer o afeto"})
        npc("npc_fama", intentions=["contar a quem quiser ouvir sobre o senhor Wyn"])
        npc("npc_meta", trajectory="não definida", goals=[{"id": "G1", "text": "achar o irmão", "priority": 3, "status": "done"}])
        pending = self.advance(1)["world_tick"]["pending"]
        for inside in ("npc_disco", "npc_fama"):
            self.assertTrue(any(f"Iniciativa vencida: {inside}" in p for p in pending), inside)
        for out in ("npc_paga", "npc_meta"):
            self.assertFalse(any(out in p for p in pending), out)

    def test_offstage_initiatives_are_capped_per_tick(self):
        """Decisão do autor (2026-10-24;
        klein T000187: 15): o tick lista até rules/social.json#npc_initiative.offstage_per_tick fora de cena, plano ou prazo
        primeiro; as outras seguem vencidas para o tick seguinte. Em cena e com agenda (SCH) vencida, sempre, fora da conta."""
        from engine import memory

        changes = []
        for i in range(6):
            cid = f"npc_extra{i}"
            changes += [create("rules", f"entities/characters/{cid}.json", character(cid)),
                        create("world", f"agent_state/{cid}.json", {"npc": cid, "goals": [], "intentions": [f"cuidar da vida {i}"],
                                                                    "plan": {"steps": [{"text": "x", "status": "active"}]} if i == 5 else None,
                                                                    "mood": None, "next_initiative": None})]
        self.play(state_changes=changes + [op("world", "append", "agent_state/world.json", "scheduled", {
            "id": "SCH0099", "day": START_DAY + 1, "description": "extra0 cobra a dívida", "status": "pending",
            "event": {"type": "world", "summary": "extra0 cobra a dívida", "actors": ["npc_extra0"]}})])
        pending = self.advance(5)["world_tick"]["pending"]  # npc_bruno, na cena, vence no dia +4
        away = [p.split(":")[1].split(" age")[0].strip() for p in pending if p.startswith("Iniciativa vencida") and "age fora de cena" in p]
        self.assertIn("npc_extra0", away)  # agenda vencida: fora da conta
        self.assertIn("npc_extra5", away)  # plano: primeiro da fila
        self.assertEqual(len([n for n in away if n != "npc_extra0"]), 3)
        self.assertTrue(any(p.startswith("Iniciativa vencida: npc_bruno age em cena") for p in pending))  # em cena, sempre
        waiting = [p for p in pending if p.startswith("Iniciativas fora de cena que esperam")]
        self.assertTrue(waiting, pending)
        self.assertGreaterEqual(int(waiting[0].rsplit(": ", 1)[1]), 2)  # extra1..extra4 menos as 2 vagas depois do extra5
        # o recap mostra a mesma fila; a agenda do dia +1 já não é 'vencida agora', então o extra0 entra na conta
        self.assertEqual(memory.recap(self.reopen())["npc_initiative_waiting"], int(waiting[0].rsplit(": ", 1)[1]) + 1)

    def test_living_world_alarm_reaches_the_turn(self):
        """Achado klein_caelwyn T000053–T000067: quinze turnos de cena sem NPC tomar iniciativa, e o aviso
        (config.npc_initiative_every_turns) só existia no recap da abertura da sessão. O apply o lista também, mas só no
        turno quieto: no histórico real, alarmar em todo turno passado do limite daria 36 de 73 (conselho e duelo com
        9–12 NPCs decidindo em cena); no turno quieto, 2 (T000031: Klein andando sozinho pela cidade)."""
        every = int(self.reopen().meta["config"].get("npc_initiative_every_turns", 3))
        alarm = lambda res: [p for p in (res.get("world_tick") or {}).get("pending", []) if p.startswith("Mundo vivo")]
        results = [self.play() for _ in range(every + 1)]
        self.assertTrue(alarm(results[-1]))
        reacts = {"npc": "npc_bruno", "decision": "responde", "uses_knowledge": [], "perceived": []}
        self.assertFalse(alarm(self.play(npc_decisions=[reacts])))  # NPC reagindo em cena: o mundo não está quieto
        self.assertFalse(alarm(self.play(intent={"type": "combat.attack"})))
        res = self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "vem contar a notícia", "uses_knowledge": [], "perceived": [],
                                        "initiative": True}])
        self.assertFalse(alarm(res))

    def test_living_world_alarm_skips_meta_turns_and_names_the_unmarked_npc(self):
        """O aviso veio num turno meta.config (ajuste de ficha, sem
        cena), e Leon tinha puxado o assunto e pedido nos dois turnos antes, sem 'initiative'. Turno meta.* e creation.*
        não é cena e não conta; o aviso nomeia o último NPC que decidiu sem a marca."""
        every = int(self.reopen().meta["config"].get("npc_initiative_every_turns", 3))
        alarm = lambda res: [p for p in (res.get("world_tick") or {}).get("pending", []) if p.startswith("Mundo vivo")]
        asks = {"npc": "npc_bruno", "decision": "pede um pedaço só", "uses_knowledge": [], "perceived": []}
        self.play(npc_decisions=[asks])
        for _ in range(every - 1):
            self.play()
        self.assertFalse(alarm(self.play(intent={"type": "meta.config"})))
        msg = alarm(self.play())
        self.assertTrue(msg)
        self.assertIn("npc_bruno", msg[0])

    def test_offstage_trigger_names_the_forgotten_absent_npc(self):
        """Recomendação 3 da pesquisa, decisão do autor (2026-10-21): a
        cada offstage_after_turns turnos de cena sem evento longe do PC, o apply nomeia o NPC ausente com motivo próprio
        que decidiu há mais tempo, para um passo longe do PC. Não cala em cena cheia nem em combate (o aviso antigo calava
        em 50 de 60 turnos da klein); evento sem o PC zera. Replay com N=8: 12 avisos na klein, 2 na dante."""
        limit = int(self.u.rules("social")["npc_initiative"]["offstage_after_turns"])
        alarm = lambda res: [p for p in (res.get("world_tick") or {}).get("pending", []) if p.startswith("Mundo fora de cena")]
        reacts = {"npc": "npc_bruno", "decision": "responde", "uses_knowledge": [], "perceived": [],
                  "keeps": "Bruno só vigia a praça"}  # parado de propósito: NPC_STATIC_UNEXPLAINED não é o assunto aqui
        davi = {"npc": "npc_davi", "goals": [], "plan": None, "intentions": ["achar o tesouro do carvalho"], "mood": None,
                "next_initiative": None, "last_decision": None, "reflections": []}
        results = [self.play(npc_decisions=[reacts], state_changes=[create("world", "agent_state/npc_davi.json", davi)])]
        results += [self.play(npc_decisions=[reacts]) for _ in range(limit - 2)]
        results.append(self.play(intent={"type": "combat.attack"}, npc_decisions=[reacts]))
        self.assertEqual([bool(alarm(r)) for r in results], [False] * (limit - 1) + [True])
        msg = alarm(results[-1])[0]
        self.assertIn("npc_davi", msg)  # ausente e com intenção; Bruno está na cena
        self.assertIn("achar o tesouro do carvalho", msg)
        self.assertNotIn("npc_bruno", msg)
        away = {"type": "social", "summary": "Davi cava sob o carvalho à noite", "actors": ["npc_davi"], "location": "loc_ars",
                "witnesses": [], "importance": 2}
        self.assertFalse(alarm(self.play(events=[away])))
        self.assertEqual(self.load("agent_state/world.json")["turns_since_offstage_event"], 0)

    def test_clean_world_points_to_who_carries_the_theme(self):
        """Direções (a) e (b) da pesquisa, decisão do autor (2026-10-22): tema 'present' que some da narração por
        after_scenes cenas narradas faz o apply apontar quem o carrega no estado, nunca uma cena solta (o medo do autor: o
        engine forçar o que a história não explica). Em MT a escravidão é rede de gente (canon cult_escravidao). Replay
        com 20: violência nunca dispara; escravidão 7 na klein e 2 na dante. Narrar o tema zera o contador."""
        limit, rearm = (int(self.u.rules("narration")["clean_world"][k]) for k in ("after_scenes", "skip_rearm"))
        alarm = lambda res: [p for p in (res.get("world_tick") or {}).get("pending", []) if p.startswith("🌑 Mundo limpo")]  # noqa: E731
        self.play(intent={"type": "meta.config"}, config={"content": {"themes": self._only("slavery")}})
        self.play(intent={"type": "meta.ledger"}, state_changes=[op("world", "set", "world/locations/loc_vila.json", "state",
                                    "Vila de lavradores; no moinho, dois homens servem por dívida impagável ao moleiro")])
        quiet = [self.play(narrative="A vila acorda.") for _ in range(limit)]
        self.assertEqual([bool(alarm(r)) for r in quiet], [False] * (limit - 1) + [True])
        self.assertIn("Vila de Teste (loc_vila) «", alarm(quiet[-1])[0])
        self.assertIn("dívida impagável", alarm(quiet[-1])[0])
        # recado nº 17 do Designer (dante, T055–T058): com quem o carregue gravado, ignorar o aviso comprava outras 20 cenas
        ignored = [self.play(narrative="A vila acorda.") for _ in range(rearm)]
        slavery = [[p for p in alarm(r) if p.startswith("🌑 Mundo limpo: escravidão")] for r in ignored]  # o fixture tem 3 temas
        self.assertEqual([bool(x) for x in slavery], [False] * (rearm - 1) + [True])
        self.play(narrative="No moinho, o escravo por dívida carrega os sacos.")
        self.assertEqual(self.load("agent_state/world.json")["turns_since_theme"]["slavery"], 0)
        # decisão do autor (2026-10-23): o GM diz por que o tema não cabe; sem motivo, não vale. Recado nº 13 do Designer
        # (2026-11-02): o skip adia skip_rearm cenas, não zera (na dante, cada skip comprava 20 cenas)
        self.play(narrative="A vila dorme.")
        self.play(narrative="A vila dorme.", theme_skip={"slavery": " "})
        self.assertEqual(self.load("agent_state/world.json")["turns_since_theme"]["slavery"], 2)
        self.play(narrative="A vila dorme.", theme_skip={"slavery": "a cena é no solar, longe do moinho e do mercado"})
        self.assertEqual(self.load("agent_state/world.json")["turns_since_theme"]["slavery"], 3)

    def test_crime_event_resets_theme_only_with_pc_present_onscreen(self):
        """AM-20261111-09: crime estruturado com o PC em cena zera sem palavra na prosa; fora de cena não conta."""
        rel = "agent_state/world.json"
        crime = {"type": "crime", "summary": "A bolsa muda de mãos", "actors": [PC], "location": "loc_vila",
                 "witnesses": [], "importance": 2}
        for events, prose, expected in (
            ([crime], "Ana recolhe a bolsa caída.", 0),
            ([dict(crime, actors=["npc_bruno"], witnesses=[PC])], "A bolsa muda de mãos.", 0),
            ([dict(crime, offscreen=True)], "A vila acorda.", 6),
            ([dict(crime, actors=["npc_davi"], location="loc_ars")], "A vila acorda.", 6),
            ([], "A vila comenta o roubo.", 0),
        ):
            with self.subTest(events=events, prose=prose):
                self.play(intent={"type": "meta.config"}, state_changes=[
                    op("world", "set", rel, "turns_since_theme.crime", 5),
                    op("world", "set", rel, "theme_skips.crime", 2),
                    op("world", "set", rel, "theme_due", ["crime"])])
                self.play(events=events, narrative=prose)
                ws = self.load(rel)
                self.assertEqual(ws["turns_since_theme"]["crime"], expected)
                if expected == 0:
                    self.assertEqual(ws["theme_skips"]["crime"], 0)
                    self.assertNotIn("crime", ws["theme_due"])

    def test_background_that_paraphrases_the_carrier_fact_counts(self):
        """Achado don_asura T000122 (rules/narration.json#clean_world.note_echo): o quadro de fundo citou o F0023 sem a palavra
        do pattern e o 🌑 voltou; a prosa que repete fact_echo_words palavras seguidas do trecho do fato portador zera o contador,
        e o lugar ou o objeto citado sem o tema não zera (na dante, «casa da rua dos Tanoeiros» e a data casavam)."""
        self.play(intent={"type": "meta.ledger"}, facts=[{"statement": "No moinho, o quadro de giz traz o nome de um ajudante "
                                                                       "e a dívida impagável que o moleiro não fecha.",
                                                          "about": ["loc_vila"], "tags": ["slavery"]}])
        for prose, expected in (("Na parede do moinho, o quadro de giz traz o nome de um ajudante; ninguém apaga.", 0),
                                ("Na taverna, o quadro de giz traz o preço da cerveja.", 8)):
            with self.subTest(prose=prose):
                _, ws = self._clean({"slavery": 7}, narrative=prose)
                self.assertEqual(ws["turns_since_theme"]["slavery"], expected)

    def test_theme_pattern_takes_the_literal_sense_not_the_figurative(self):
        """Achado DEV-20261115-02 (don_asura T000154; rules/narration.json#clean_world.themes): a fome de desejo e de companhia
        não carrega pobreza e fome, o 'elite_mortal' da ficha não carrega violência, nem o sangue da linhagem ou da cor do cabelo;
        e o «criada … cama» do desejo com preço fica na mesma oração (a Ala do Herdeiro casava pelo «;»)."""
        cw = self.u.rules("narration")["clean_world"]["themes"]
        for th, text, hit in (("poverty", "Não esconde a fome: os olhos voltam para ele", False),
                              ("poverty", "Nunca a olhou com fome", False),
                              ("poverty", "Trezentos anos de selo o deixaram faminto de conversa", False),
                              ("poverty", "Que ninguém da rua passe fome", True),
                              ("poverty", "As crianças com fome pedem pão na escadaria", True),
                              ("poverty", "Um menino faminto revira o lixo", True),
                              ("violence", "tímida · elite_mortal · 1,64 m", False),
                              ("violence", "Homem-fera de sangue de lobo", False),
                              ("violence", "cabelo cor de sangue seco", False),
                              ("violence", "subiu sem casa nem sangue", False),
                              ("violence", "Com sangue seco na gola, o guarda morto no chão", True),
                              ("desire_price", "quartos das criadas da ala no corredor; cheiro de cera e a cama feita", False),
                              ("desire_price", "a criada que o patrão chama à cama", True)):
            with self.subTest(theme=th, text=text):
                self.assertEqual(bool(re.search(cw[th]["pattern"], text, re.I)), hit)

    def _only(self, theme: str) -> dict:
        """Um tema 'present' e o resto 'background': o tema fora do config vale 'present' (recado nº 37 C4)."""
        return {k: ("present" if k == theme else "background") for k in self.u.rules("narration")["clean_world"]["themes"]}

    def _clean(self, counts: dict, **turn) -> tuple[list[str], dict]:
        """Um turno de cena pelo _clean_world_lines, com os contadores dados (o replay de 20 cenas fica para os testes acima)."""
        from engine.apply import _clean_world_lines
        from engine.errors import Report

        ws = {"turns_since_theme": dict(counts), **turn.pop("ws", {})}
        return _clean_world_lines(self.reopen(), {"narrative": "A vila acorda.", **turn}, True, ws, Report()), ws

    def test_one_dark_theme_per_scene_with_a_face_and_the_ecchi_apart(self):
        """Recado nº 37 C (autor, 2026-11-08): cinco temas da outra face; o tema fora do config vale 'present'; um 🌑 por cena
        (vence o mais atrasado, o outro sai na cena seguinte); sem portador no estado, uma face como pergunta ao oráculo, em
        rodízio; o ecchi tem vaga própria, lembra a cada 10 cenas e zera só pela flag (o rubor não zera)."""
        cw = self.u.rules("narration")["clean_world"]
        self.assertTrue({"desire_price", "poverty", "crime", "prejudice", "sickness", "ecchi"} <= set(cw["themes"]))
        out, ws = self._clean({"poverty": 19, "crime": 19, "ecchi": 9})
        dark = [x for x in out if x.startswith("🌑")]
        self.assertEqual(len(dark), 1)
        self.assertTrue(dark[0].startswith("🌑 Mundo limpo: pobreza e fome"))
        self.assertIn(f"há em Vila de Teste {cw['themes']['poverty']['faces'][0]}?", dark[0])  # a cidade, não o cômodo (don F0024)
        self.assertEqual(ws["theme_due"], ["crime"])
        self.assertTrue(any(x.startswith("🌶️ ecchi de situação: 10 cenas") for x in out))
        again, ws = self._clean(ws["turns_since_theme"], ws={k: ws[k] for k in ("theme_due", "theme_face")})
        self.assertTrue([x for x in again if x.startswith("🌑")][0].startswith("🌑 Mundo limpo: crime"))  # a vez dele, na seguinte
        self.assertEqual(ws["turns_since_theme"]["ecchi"], 11)
        _, ws = self._clean({"ecchi": 9}, narrative="Ela cora; o rubor sobe ao rosto.")
        self.assertEqual(ws["turns_since_theme"]["ecchi"], 10)
        _, ws = self._clean({"ecchi": 9}, content_flags=["exposicao"])
        self.assertEqual(ws["turns_since_theme"]["ecchi"], 0)
        # o tema 'background' não conta; o novo nasce em 0 (sem retroativo, C5)
        self.play(intent={"type": "meta.config"}, config={"content": {"themes": {"poverty": "background"}}})
        _, ws = self._clean({})
        self.assertNotIn("poverty", ws["turns_since_theme"])
        self.assertEqual(ws["turns_since_theme"]["crime"], 1)

    def test_theme_the_law_forbids_pauses_there_and_retracted_facts_carry_nothing(self):
        """Recado nº 37 B (dante T000228): a chapa e o escrivão desfeitos (F0105, F0106) voltavam ao 🌑 de Freixo; a escravidão
        conta cena em qualquer lugar, até onde a lei a faz crime; a lei de domínio só cobria a capital; e a primeira cena no
        domínio não mostrava o tratado que já tinha perdoado os atrasados."""
        import re as _re

        from engine.campaign import Campaign
        from engine.sm_rules import law_status
        from engine.world import domain_first_scene, theme_holders

        rx = _re.compile(self.u.rules("narration")["clean_world"]["themes"]["slavery"]["pattern"], _re.I)
        c = self.reopen()
        facts = c.load_copy("world/facts.json", {"facts": []})
        facts["facts"].append({"id": "F9001", "statement": "Na praça da vila, a chapa da servidão por dívida", "about": ["loc_vila"],
                               "domain": "world", "retracted": True})
        c.write_now("world/facts.json", facts)
        self.assertFalse([x for x in theme_holders(self.reopen(), rx, "loc_vila") if "F9001" in x[1]])
        # o NÃO do oráculo diz que não há (don_asura F0024: «a gangue no quarto da Ala do Herdeiro? → NÃO» virou portador)
        facts["facts"].append({"id": "F9002", "statement": "Há, na praça da vila agora, servidão por dívida? → NÃO", "about": ["loc_vila"],
                               "domain": "world"})
        c.write_now("world/facts.json", facts)
        self.assertFalse([x for x in theme_holders(self.reopen(), rx, "loc_vila") if "F9002" in x[1]])
        # o domínio do PC: a Vila é a capital e a Mata é um povoado do sentimento
        self.play(intent={"type": "meta.ledger"}, state_changes=[op("world", "set", "entities/factions/fac_guarda.json", "leader", PC)])
        dom = {"id": "dom_vale", "nome": "Vale", "escala": "baronia", "populacao": 2500, "capital": "loc_vila", "casa": "fac_guarda",
               "tesouro_copper": 0, "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano",
               "sentimento": {"loc_vila": {"aprovacao": 50, "devocao": 0}, "loc_mata": {"aprovacao": 50, "devocao": 0}},
               "problemas_abertos": ["a ponte espera conserto"],
               "tratados": [{"com": "pot_asura", "dia": START_DAY - 3, "termos": "perdoa aos moradores os atrasados", "obrigacoes": []}]}
        self.play(intent={"type": "world.domain"}, state_changes=[create("rules", "world/domains/dom_vale.json", dom)])
        first = domain_first_scene(self.reopen(), "loc_mata")
        self.assertIn("Primeira cena em Vale", first)
        self.assertIn("a ponte espera conserto", first)
        self.assertIn("perdoa aos moradores os atrasados", first)
        self.play(intent={"type": "world.domain"}, state_changes=[op("world", "set", "world/table_rules.json", "rules", [
            {"id": "TR0001", "text": "O Vale nunca foi escravista", "scope": "dominio:dom_vale", "lei": {"tema": "escravidao", "status": "crime"}}])])
        self.assertEqual(law_status(Campaign.open("teste"), "escravidao", "loc_mata")[0], "crime")  # o povoado, não só a capital
        self.play(intent={"type": "meta.config"}, config={"content": {"themes": {**self._only("slavery"), "violence": "present"}}})
        self.play(narrative="A mata.", scene={"location": "loc_mata"})
        self.assertIsNone(domain_first_scene(self.reopen(), "loc_vila"))  # a segunda cena no domínio não repete a 📎
        counts = self.load("agent_state/world.json")["turns_since_theme"]
        before = dict(counts)
        self.play(narrative="As árvores de novo.")  # "mata" casa com a violência (mat(a|ou...)): o bosque não diz
        counts = self.load("agent_state/world.json")["turns_since_theme"]
        self.assertEqual(counts.get("slavery", 0), before.get("slavery", 0))  # pausado onde é crime
        self.assertEqual(counts["violence"], before["violence"] + 1)  # o resto do Mundo Pleno conta igual
        self.play(narrative="Ars.", scene={"location": "loc_ars"})
        self.assertEqual(self.load("agent_state/world.json")["turns_since_theme"]["slavery"], before.get("slavery", 0) + 1)

    def test_theme_dose_is_present_or_background(self):
        """Recado nº 13 do Designer, decisão do autor (2026-11-02): o 'absent' tirava o tema do mundo, um dial no mundo
        (gm_conduct.md §8); 'background' o deixa na borda. Nenhuma mesa usava o 'absent'; um valor qualquer passava calado."""
        for dose in ("present", "background"):
            self.play(intent={"type": "meta.config"}, config={"content": {"themes": {"slavery": dose}}})
        self.assert_refused("SCHEMA", intent={"type": "meta.config"}, config={"content": {"themes": {"slavery": "absent"}}})

    def test_clean_world_asks_for_a_face_and_refuses_the_skip_without_one(self):
        """Recado nº 13 do Designer (2026-11-02), na dante: o 🌑 disparou 2 vezes e as 2 viraram theme_skip com motivo de cena
        ("ninguém em cena"), porque o aviso dizia "quem a carrega: ninguém no estado" e mostrava o cânone cortado em 220
        caracteres (o Norte e Milis, sem Asura). Agora: o trecho do cânone sai pela região da cadeia do lugar; sem ninguém no
        estado, o aviso pede quem carrega o tema na cidade e o skip é recusado (THEME_SKIP_NO_CARRIER); com alguém gravado,
        o skip adia skip_rearm cenas, e o segundo seguido avisa (THEME_SKIP_REPEAT). Narrar o tema é o que zera."""
        import re as _re

        from engine.world import theme_canon

        cw = self.u.rules("narration")["clean_world"]
        limit, rearm = int(cw["after_scenes"]), int(cw["skip_rearm"])
        alarm = lambda res: [p for p in (res.get("world_tick") or {}).get("pending", [])  # noqa: E731
                             if p.startswith("🌑 Mundo limpo: escravidão")]  # o fixture tem os três temas 'present'
        rx = _re.compile(cw["themes"]["slavery"]["pattern"], _re.I)
        rid, text, regional = theme_canon(self.reopen(), rx, "loc_vila")  # a vila fica em Roa, Fittoa, Asura
        self.assertEqual((rid, regional), ("cult_escravidao", True))
        self.assertIn("Asura:", text)
        self.assertNotIn("Norte do Central", text)
        self.play(intent={"type": "meta.config"}, config={"content": {"themes": self._only("slavery")}})
        quiet = [self.play(narrative="A vila acorda.") for _ in range(limit)]
        msg = alarm(quiet[-1])[0]
        self.assertIn("ninguém no estado em Vila de Teste", msg)
        self.assertIn("Asura:", msg)
        self.assertIn("quadro de fundo", msg)
        skip = {"slavery": "nenhuma pessoa em cena tem plano ou conhecimento estabelecido que traga o tema"}  # o do T000054
        self.assert_refused("THEME_SKIP_NO_CARRIER", narrative="A vila dorme.", theme_skip=skip)
        # o T000054 da dante era um world.tick: o skip fora de cena sumia calado; agora é recusado
        self.assert_refused("THEME_SKIP_NO_SCENE", intent={"type": "meta.ledger"}, theme_skip=skip)
        # sem ninguém no estado, ignorar o aviso não compra outras 20 cenas: ele volta a cada rearm
        ignored = [self.play(narrative="A vila acorda.") for _ in range(rearm)]
        self.assertEqual([bool(alarm(r)) for r in ignored], [False] * (rearm - 1) + [True])
        # com quem o carrega gravado longe dali, o skip vale e adia; o segundo seguido avisa
        self.play(intent={"type": "meta.ledger"}, facts=[{"statement": "Em Ars, a casa do barão compra serviçais por dívida "
                                                                       "impagável", "about": ["loc_ars"], "domain": "world"}])
        first = self.play(narrative="A vila dorme.", theme_skip=skip)
        self.assertEqual(self.load("agent_state/world.json")["turns_since_theme"]["slavery"], limit - rearm)
        self.assertNotIn("THEME_SKIP_REPEAT", [w["code"] for w in first["warnings"]])
        again = self.play(narrative="A vila dorme.", theme_skip=skip)
        self.assertIn("THEME_SKIP_REPEAT", [w["code"] for w in again["warnings"]])
        # recado nº 20 (dante, 8 skips com motivo verdadeiro): o terceiro seguido é recusado; o oráculo do turno que diz NÃO
        # neste lugar libera o skip aqui, e o próximo lugar tenta de novo
        from engine import oracle

        self.assert_refused("THEME_SKIP_LOOP", narrative="A vila dorme.", theme_skip=skip)
        tid = self.propose(narrative="A vila dorme.")
        d = oracle.run_oracle(self.reopen(), "incerto", "Há serviçal por dívida nesta casa da vila?", turn=tid, seen=True,
                              why="o cânone de Asura: serviçal com dívida impagável", rng=lambda sides: 99)["oracle"]
        self.assertTrue(d["answer"].startswith("NÃO"))
        c = self.reopen()
        t = c.load_copy(f"turns/{tid}.json")
        c.write_now(f"turns/{tid}.json", dict(t, theme_skip={"slavery": f"{d['log_id']}: ninguém por dívida nesta casa"}))
        apply_turn(self.reopen(), tid)
        self.play(narrative="A vila dorme.", theme_skip=skip)  # o mesmo lugar: o NÃO vale aqui
        later = [self.play(narrative="A vila dorme.") for _ in range(rearm)]
        self.assertEqual([bool(alarm(r)) for r in later], [False] * (rearm - 1) + [True])  # adiou rearm cenas, não mais 20
        self.assert_refused("THEME_SKIP_LOOP", narrative="A mata.", theme_skip=skip, scene={"location": "loc_mata"})  # outro lugar
        self.play(narrative="A mata.", scene={"location": "loc_mata"})  # a cena sai da vila e volta
        self.play(narrative="A vila de novo.", scene={"location": "loc_vila"})
        self.assert_refused("THEME_SKIP_LOOP", narrative="A vila dorme.", theme_skip=skip)  # na volta, o NÃO não vale mais
        self.play(narrative="No mercado, o serviçal com o selo de obediência no pulso carrega a água.")
        self.assertEqual(self.load("agent_state/world.json")["turns_since_theme"]["slavery"], 0)

    DAVI = {"npc": "npc_davi", "goals": [], "plan": None, "intentions": ["achar o tesouro do carvalho"], "mood": None,
            "next_initiative": None, "last_decision": None, "reflections": []}

    def test_offstage_initiative_draws_only_moves_the_state_supports(self):
        """Recomendação 5 da pesquisa, decisões do autor (2026-10-22): o
        lance da iniciativa fora de cena sai só dos que o estado do NPC sustenta, cada um com o motivo a citar. O engine nunca
        inventa motivo (o medo do autor: vilão que nem a história explica). Só com intenção: avança ou nada; na facção, mexe
        com quem agiu e descobre o que não viu; relação hostil, situação dramática; o gatilho fora de cena tira o 'nada'."""
        from engine.world import initiative_move, initiative_moves

        kinds = lambda away=False: [k for k, _ in initiative_moves(self.reopen(), "npc_davi", away)]  # noqa: E731
        self.play(state_changes=[create("world", "agent_state/npc_davi.json", self.DAVI)])
        self.assertEqual(kinds(), ["avanco", "nada"])
        self.assertIn("(motivo: i1)", initiative_moves(self.reopen(), "npc_davi")[0][1])
        self.assertIn("(motivo: G1)", initiative_moves(self.reopen(), "npc_bruno")[0][1])  # sem intenção, o objetivo
        # decisão do autor (2026-10-23): o lance que contraria o que ele quer cede ao próximo da lista
        drawn, line = initiative_move(self.reopen(), "npc_davi")
        other = next(text for kind, text in initiative_moves(self.reopen(), "npc_davi") if kind != drawn)
        self.assertIn(f"se contraria o que ele quer, o próximo: {other}", line)
        self.play(state_changes=[op("world", "append", "entities/factions/fac_guarda.json", "members", "npc_davi")],
                  events=[{"type": "social", "summary": "Carla esconde a chave do celeiro", "actors": ["npc_carla"],
                           "location": "loc_vila", "witnesses": [], "importance": 5}])
        self.assertEqual(kinds(), ["avanco", "contato", "descoberta", "nada"])
        moves = dict(initiative_moves(self.reopen(), "npc_davi"))
        self.assertIn("Carla (npc_carla), ligado pela fac_guarda", moves["contato"])
        self.assertIn("Carla esconde a chave", moves["descoberta"])
        self.play(state_changes=[create("rules", "relationships/npc_davi.json", {"from": "npc_davi", "edges": [
            {"to": "npc_bruno", "bond": 0, "attitude": "hostile", "romance": False, "wants": "", "wound": "", "last_scene": None,
             "history": []}]})])
        self.assertIn("dramatica", kinds())
        self.assertNotIn("nada", kinds(away=True))
        self.assertEqual(initiative_move(self.reopen(), "npc_davi"), initiative_move(self.reopen(), "npc_davi"))  # fixo

    def test_plan_of_a_closed_goal_moves_nobody(self):
        """A história cumpriu o G2 do Edric e o plano dele
        seguia com passos pendentes; objetivo fechado leva o plano junto (agents/npc.md). E o passo atual do formato
        (pending + current_step, docs/state_format.md) é o passo do 🫂 e do lance: o engine só lia 'active'."""
        from engine.world import has_own_reason, npc_wants

        steps = [{"text": "Ir a Wishiru", "status": "done"}, {"text": "Nomear o herdeiro", "status": "pending"}]
        live = {"goals": [{"id": "G2", "text": "Herdeiro", "status": "active"}], "plan": {"goal": "G2", "steps": steps}}
        self.assertEqual(npc_wants(live), (["Herdeiro"], "Nomear o herdeiro"))
        closed = {"goals": [{"id": "G2", "text": "Herdeiro", "status": "done"}],
                  "plan": {"goal": "G2", "steps": [{"text": "Nomear o herdeiro", "status": "active"}]}}
        self.assertEqual(npc_wants(closed), ([], None))
        self.assertFalse(has_own_reason(closed))

    def test_plan_is_an_object_or_null_and_legacy_text_does_not_break_the_tick(self):
        """Achado dante_silbern T000080: o T000043 gravou agent_state.plan em texto (decisão de NPC) e o tick quebrou em
        live_plan (AttributeError). O plan é objeto ou null (docs/state_format.md): o apply recusa o texto pelas duas
        portas (decisão e op set) e o tick lê o legado sem quebrar."""
        from engine.world import npc_wants

        self.play(state_changes=[create("world", "agent_state/npc_davi.json", self.DAVI)])
        talk = {"npc": "npc_davi", "decision": "anota a lista", "uses_knowledge": [], "perceived": [], "checked": True}
        self.assert_refused("SCHEMA", npc_decisions=[dict(talk, agent_state={"plan": "conferir preços"})])
        self.assert_refused("SCHEMA", state_changes=[op("world", "set", "agent_state/npc_davi.json", "plan", "conferir preços")])
        self.assert_refused("SCHEMA", state_changes=[op("world", "set", "agent_state/npc_davi.json", "plan", {"steps": ["conferir"]})])
        plan = {"goal": None, "steps": [{"text": "conferir preços", "status": "pending"}], "current_step": 0}
        self.play(npc_decisions=[dict(talk, agent_state={"plan": plan})])
        self.assertEqual(self.load("agent_state/npc_davi.json")["plan"], plan)
        self.assertEqual(npc_wants({"plan": "conferir preços"}), ([], None))  # legado em texto: o tick não quebra

    def test_offstage_initiative_needs_a_motive_and_warns_without_a_vector(self):
        """Decisões do autor (2026-10-22): iniciativa fora de cena sem motivo do estado do NPC é recusada (NPC_NO_MOTIVE;
        histórico: 50 de 61 na klein, 0 de 21 na dante); sem caminho para a notícia chegar ao PC, aviso (NPC_NO_VECTOR; 23 de
        61 e 5 de 21), salvo o lance 'nada'. Em cena, nada disso: o PC vê."""
        from unittest import mock

        self.play(state_changes=[create("world", "agent_state/npc_davi.json", self.DAVI)])
        acts = {"npc": "npc_davi", "decision": "cava sob o carvalho", "uses_knowledge": [], "perceived": [], "initiative": True}
        self.assert_refused("NPC_NO_MOTIVE", npc_decisions=[acts])
        self.assert_refused("NPC_NO_MOTIVE", npc_decisions=[dict(acts, motive=["G9"])])  # não é dele
        warns = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        with mock.patch("engine.apply_npc.initiative_move", return_value=("avanco", "avança")):
            self.assertIn("NPC_NO_VECTOR", warns(self.play(npc_decisions=[dict(acts, motive=["i1"])])))
            dig = {"type": "social", "summary": "Davi cava sob o carvalho", "actors": ["npc_davi"], "location": "loc_ars",
                   "witnesses": ["npc_davi", "npc_carla"], "importance": 3, "offscreen": True}
            self.assertNotIn("NPC_NO_VECTOR", warns(self.play(events=[dig], npc_decisions=[dict(acts, motive=["i1"])])))
        with mock.patch("engine.apply_npc.initiative_move", return_value=("nada", "nada visível")):
            self.assertNotIn("NPC_NO_VECTOR", warns(self.play(npc_decisions=[dict(acts, motive=["i1"])])))
        self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "chama Ana", "uses_knowledge": [], "perceived": [],
                                  "initiative": True}])  # em cena: sem motivo citado passa

    def test_offstage_report_to_pc_is_a_vector_only_via_the_acting_npc(self):
        """AM-20261111-08: relato entregue pelo próprio NPC ao PC já é vetor; outra boca não cala o aviso."""
        from unittest import mock

        self.play(state_changes=[create("world", "agent_state/npc_davi.json", self.DAVI)])
        acts = {"npc": "npc_davi", "decision": "cava sob o carvalho", "uses_knowledge": [], "perceived": [],
                "initiative": True, "motive": ["i1"]}
        with mock.patch("engine.apply_npc.initiative_move", return_value=("avanco", "avança")):
            for via, warned in (("npc_davi", False), ("npc_bruno", True), (None, True)):
                with self.subTest(via=via):
                    know = [{"holder": PC, "item": {"belief": "Davi cavou sob o carvalho", "source": "told",
                                                   "via": via, "confidence": "high"}}] if via else []
                    res = self.play(npc_decisions=[acts], knowledge_changes=know)
                    self.assertEqual("NPC_NO_VECTOR" in [w["code"] for w in res["warnings"]], warned)

    def test_co_actor_is_a_vector(self):
        """Achado dante_silbern T000043: o coautor do evento fora de cena fica sabendo (o apply dá o conhecimento a atores e
        testemunhas) e o NPC_NO_VECTOR não o contava; só a testemunha além do NPC contava."""
        from unittest import mock

        self.play(state_changes=[create("world", "agent_state/npc_davi.json", self.DAVI)])
        acts = {"npc": "npc_davi", "decision": "cava sob o carvalho com Carla", "uses_knowledge": [], "perceived": [],
                "initiative": True, "motive": ["i1"]}
        dig = {"type": "social", "summary": "Davi e Carla cavam sob o carvalho", "actors": ["npc_davi", "npc_carla"],
               "location": "loc_ars", "witnesses": [], "importance": 3, "offscreen": True}
        warns = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        with mock.patch("engine.apply_npc.initiative_move", return_value=("avanco", "avança")):
            self.assertNotIn("NPC_NO_VECTOR", warns(self.play(events=[dig], npc_decisions=[acts])))
            self.assertIn("NPC_NO_VECTOR", warns(self.play(events=[dict(dig, actors=["npc_davi"])], npc_decisions=[acts])))

    def test_pc_witness_is_a_vector(self):
        """DEV-20261123-02 (giraud_ashton T000038): a Frida vem por iniciativa e segura o PC na escada; o PC é testemunha do
        evento em cena, e isso já é o caminho. No evento offscreen o PC não pode estar, e o aviso segue."""
        from unittest import mock

        self.play(state_changes=[create("world", "agent_state/npc_davi.json", self.DAVI)])
        acts = {"npc": "npc_davi", "decision": "segura Ana na escada", "uses_knowledge": [], "perceived": [],
                "initiative": True, "motive": ["i1"]}
        hold = {"type": "social", "summary": "Davi segura Ana na escada", "actors": ["npc_davi"], "location": "loc_ars",
                "witnesses": [PC, "npc_davi"], "importance": 3}
        warns = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        with mock.patch("engine.apply_npc.initiative_move", return_value=("avanco", "avança")):
            self.assertNotIn("NPC_NO_VECTOR", warns(self.play(events=[hold], npc_decisions=[acts])))
            self.assertIn("NPC_NO_VECTOR", warns(self.play(events=[dict(hold, offscreen=True)], npc_decisions=[acts])))

    def test_initiative_taken_pushes_the_next_one(self):
        """Achado klein_caelwyn T000049–T000052: Aurel e Seraphine agiram com 'initiative': true e seguiram em 'Iniciativa
        vencida' até o GM gravar next_initiative à mão. Agir empurra a próxima pelo intervalo (social.json#npc_initiative)."""
        from engine import memory

        self.advance(5)
        today = self.reopen().today()
        act = {"npc": "npc_bruno", "decision": "vai à forja cobrar a dívida", "uses_knowledge": [], "perceived": []}
        self.play(npc_decisions=[act])  # reação sem iniciativa: continua vencida
        self.assertIn("npc_bruno", memory.recap(self.reopen())["npc_initiative_due"])
        self.play(npc_decisions=[dict(act, initiative=True)])
        self.assertNotIn("npc_bruno", memory.recap(self.reopen())["npc_initiative_due"])
        interval = self.u.rules("social")["npc_initiative"]["default_interval_days"]
        nxt = self.load("agent_state/npc_bruno.json")["next_initiative"]["day"]
        self.assertEqual(nxt, next_initiative_day("npc_bruno", today, interval))
        self.advance(nxt - today)
        self.play(npc_decisions=[dict(act, initiative=True, agent_state={"next_initiative": {"day": today + 30}})])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["next_initiative"]["day"], today + 30)  # a do GM vence

    def test_cast_that_acts_together_does_not_fall_due_together(self):
        """Achado klein_caelwyn S0002: com intervalo fixo, o elenco que agiu no mesmo dia vencia todo no mesmo dia de
        novo (13 NPCs no dia 162007). Cada NPC tem a sua fase no ciclo (social.json#npc_initiative)."""
        self.advance(5)
        cast = ["npc_bruno", "npc_carla", "npc_davi"]
        treasure = self.load("knowledge/npc_davi.json")["items"][0]["id"]  # Davi age fora de cena: cita o motivo (NPC_NO_MOTIVE)
        self.play(npc_decisions=[{"npc": n, "decision": "segue o plano", "uses_knowledge": [treasure] if n == "npc_davi" else [],
                                  "perceived": [], "initiative": True} for n in cast])
        days = {self.load(f"agent_state/{n}.json")["next_initiative"]["day"] for n in cast}
        self.assertGreater(len(days), 1)

    def test_initiative_phase_keeps_the_rhythm_for_any_interval(self):
        """Agnóstico ao universo: para qualquer intervalo P, a próxima cai na janela [P - P//2, P + P//2], quem age no
        seu dia volta em P exatos (o ritmo do SM §38 não muda) e um elenco grande se divide em P turmas."""
        from collections import Counter

        cast = [f"npc_{i:03d}" for i in range(150)]
        for P in range(1, 11):
            for d in (162000, 162001, 162007):
                for n in cast:
                    nxt = next_initiative_day(n, d, P)
                    self.assertTrue(d + P - P // 2 <= nxt <= d + P + P // 2, (n, d, P, nxt))
                    self.assertEqual(next_initiative_day(n, nxt, P), nxt + P)
            load = Counter(next_initiative_day(n, 162000, P) for n in cast)
            self.assertEqual(len(load), P)
            ideal = len(cast) / P  # teto do acaso: ideal + 3 desvios (crc32 reprovava aqui: 27 com P=10)
            self.assertLessEqual(max(load.values()), ideal + 3 * ideal ** .5 + 1, P)

    def test_dead_npc_has_no_initiative(self):
        """SM §1: morte é permanente — morto não age fora de cena."""
        self.play(state_changes=[{"by": "rules", "op": "set", "file": "entities/characters/npc_bruno.json", "path": "status", "value": "dead"}])
        res = self.advance(5)
        self.assertFalse([p for p in res["world_tick"]["pending"] if "npc_bruno" in p])
        from engine import memory

        self.assertNotIn("npc_bruno", memory.recap(self.reopen())["npc_initiative_due"])

    def test_tick_is_deterministic(self):
        """Mesmo estado + mesmo intervalo = mesmo resultado (sem aleatoriedade escondida no tick)."""
        from engine.world import compute_tick

        c = self.reopen()
        a = compute_tick(c, START_DAY, START_DAY + 30, {"minute": 480})
        c.discard()
        b = compute_tick(self.reopen(), START_DAY, START_DAY + 30, {"minute": 480})
        self.assertEqual(a, b)


class SceneClockTest(SandboxCase):
    """Achado klein_caelwyn S0002: a cena dizia "começo da noite do dia 3" e o relógio parou às 15:30 — Thomas voltou
    ao anoitecer sem 'time' no turno (persistir antes de narrar; rules/calendar.json#day_periods)."""

    def test_label_reads_period_modifier_and_day(self):
        from engine.calendar import label_mismatch
        cal = self.reopen().universe.calendar()
        at = lambda h, day=3: {"day": day, "minute": int(h * 60)}  # noqa: E731
        self.assertIsNotNone(label_mismatch(cal, "começo da noite do dia 3", at(15.5)))
        self.assertIsNone(label_mismatch(cal, "começo da noite do dia 3", at(18.5)))
        self.assertIsNotNone(label_mismatch(cal, "fim da manhã", at(7)))
        self.assertIsNone(label_mismatch(cal, "meio-dia, guilda de Ars", at(12)))  # não confunde com "dia N"
        self.assertIsNone(label_mismatch(cal, "meia-noite", at(0.3)))
        self.assertIsNotNone(label_mismatch(cal, "noite do dia 2", at(20)))
        self.assertIsNone(label_mismatch(cal, "terceira hora, sala do conselho", at(9)))  # sem período: não opina
        # achado klein_caelwyn T000119: "tarde da noite" é noite alta, não o período da tarde (empate de tamanho com "noite")
        self.assertIsNone(label_mismatch(cal, "tarde da noite do dia 3", at(22.5)))
        self.assertIsNone(label_mismatch(cal, "tarde da noite", at(1, day=4)))
        self.assertIsNotNone(label_mismatch(cal, "tarde da noite", at(15)))
        self.assertIsNone(label_mismatch(cal, "fim da tarde", at(17)))
        # replay da poda T000205–T000206: 19:00 passa pela folga, 19:05 não; o aviso diz o rótulo que cabe
        self.assertIsNone(label_mismatch(cal, "fim da tarde", at(19)))
        self.assertTrue(label_mismatch(cal, "fim da tarde", at(19 + 5 / 60)).endswith("cabe: anoitecer, noite"))
        self.assertIn("cabe: madrugada", label_mismatch(cal, "tarde", at(1)))
        # achado dante_silbern T000243: o período do compromisso ("para o entardecer") não é a hora da cena; vale o que abre
        label = "manhã do dia 3, na praça de Freixo, à porta da capela, com a grande mesa anunciada para o entardecer"
        self.assertIsNone(label_mismatch(cal, label, at(10 + 21 / 60)))
        self.assertIsNotNone(label_mismatch(cal, label, at(17.5)))
        self.assertIsNone(label_mismatch(cal, "na praça, a reunião marcada para a noite", at(10)))  # só o plano: não opina
        self.assertIsNotNone(label_mismatch(cal, "antes do amanhecer do dia 3", at(14)))  # a hora da cena (klein T000128)

    def test_scene_ahead_of_the_clock_warns(self):
        def codes(res):
            return {w["code"] for w in res["warnings"]}
        day = self.reopen().clock["day"]
        self.assertIn("TIME_LABEL_CLOCK", codes(self.play(scene={"time_label": f"começo da noite do dia {day}"})))
        to_evening = 19 * 60 - int(self.reopen().clock["minute"])
        self.assertNotIn("TIME_LABEL_CLOCK", codes(self.play(time={"advance_minutes": to_evening},
                                                             scene={"time_label": f"começo da noite do dia {day}"})))

    def test_narrated_hour_follows_the_clock(self):
        """DEV-20261203-SL-37 (klein T000132–T000134): 'São 17h12' com o relógio de 17:28 a 17:36; o agendado das 17h30 já vencera."""
        from engine.calendar import hhmm, narrated_hour_off
        cal = self.reopen().universe.calendar()
        at = lambda h, m=0, day=5: {"absolute_day": day, "minute": h * 60 + m}  # noqa: E731
        self.assertEqual(narrated_hour_off(cal, "O mentol queima. São 17h12. A So-ra fuma.", at(17, 28), at(17, 36)), "17h12")
        self.assertEqual(narrated_hour_off(cal, "Chove.\n\nÀs 18h30, Klein empurra a lona.", at(11), at(17, 30)), "18h30")
        for ok in ("São 17h30. A porta abre.", "Agora são 17h20.",  # dentro, e na folga de 10 min
                   "— Venha às 19h, aqui na sede.",  # compromisso não é a hora da cena
                   "> **Sun-hee** · 02:10\n> São 2h10, dorme",  # mensagem citada
                   "1. Responder: — São 16h10, eu tô lá"):  # menu
            self.assertIsNone(narrated_hour_off(cal, ok, at(17, 28), at(17, 36)), ok)
        self.assertIsNone(narrated_hour_off(cal, "Às 0h00, a luz azul acende.", at(23, 50), at(23, 58)))  # vira o dia na folga
        self.assertEqual(hhmm(at(7, 5)), "07:05")
        hour, minute = divmod(int(self.reopen().clock["minute"]), 60)
        said = f"Espera. São {(hour + 3) % 24}h15."
        self.assert_refused("NARRATED_HOUR", narrative=said, time={"advance_minutes": 30})
        res = self.play(narrative=said, time={"advance_minutes": 3 * 60 + 15 - minute})
        self.assertNotIn("NARRATED_HOUR", {w["code"] for w in res["warnings"]})
        self.assertRegex(turns_mod.clock_span(self.reopen(), {"time": {"advance_minutes": 5}}), r"^relógio \d\d:\d\d→\d\d:\d\d$")


class SceneLocationTest(SandboxCase):
    """Achado klein_caelwyn T000127: a cena ficou no solar por 6 turnos com a ficha do PC no palácio, e o validate calou.
    Quem está presente tem a ficha no lugar da cena; o patrono aparece de fora sem sair do lugar dele."""

    def mismatched(self):
        return [w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "SCENE_LOCATION_MISMATCH"]

    def test_present_with_sheet_elsewhere_warns(self):
        self.play(scene={"location": "loc_asura", "present": [PC]})
        self.assertEqual(len(self.mismatched()), 1)
        self.play(state_changes=[op("gm", "set", f"entities/characters/{PC}.json", "location", "loc_asura")])
        self.assertEqual(self.mismatched(), [])

    def test_npc_follows_the_scene_and_the_patron_is_not_moved(self):
        """Era só aviso para o NPC também; desde a decisão do autor de 2026-10-26 o apply põe o NPC presente no lugar da cena. O patrono fica onde está."""
        away = op("gm", "set", "entities/characters/npc_bruno.json", "location", "loc_asura")
        self.play(state_changes=[away], scene={"location": "loc_vila", "present": [PC, "npc_bruno"]})
        self.assertEqual((self.char("npc_bruno")["location"], self.mismatched()), ("loc_vila", []))
        meta = self.c.path("campaign.json")
        data = json.loads(meta.read_text(encoding="utf-8"))
        data.setdefault("config", {})["patron"] = {"id": "npc_bruno", "presence": "presente"}  # só o id importa aqui
        meta.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.reopen()  # o config escrito à mão: o self.c guardava o campaign.json de antes
        self.play(state_changes=[away])
        self.assertEqual((self.char("npc_bruno")["location"], self.mismatched()), ("loc_asura", []))


class ScheduledHourTest(SandboxCase):
    """Achado klein_caelwyn T000125: o conselho marcado "de manhã" virou evento fechado à meia-noite, horas antes de
    acontecer em cena. Agendado com período (calendar.json#day_periods) vence quando o relógio chega lá; vencido hoje
    onde o PC está é cena, vira lembrete; e o texto que cita um período sem ``at`` avisa."""

    def schedule(self, location="loc_asura", **s):
        item = {"id": "SCH0009", "day": self.reopen().today() + 1, "status": "pending", "description": "Conselho da vila",
                "event": {"type": "social", "summary": "O conselho da vila se reúne", "location": location, "importance": 4}, **s}
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled", item)])

    def sched(self):
        return next(s for s in self.load("agent_state/world.json")["scheduled"] if s["id"] == "SCH0009")

    def council_events(self):
        return [e for e in self.load("events/S0001.json")["events"] if "conselho da vila" in e["summary"].lower()]

    def test_period_waits_for_the_hour(self):
        self.schedule(at="noite")
        self.play(time={"advance_minutes": DAY})  # 8h do dia marcado
        self.assertEqual(self.sched()["status"], "pending")
        res = self.play(time={"advance_minutes": 10 * 60})  # 18h, mesmo dia: só o agendado roda
        self.assertEqual(self.sched()["status"], "done")
        self.assertTrue(any("Conselho da vila" in r for r in res["world_tick"]["report"]))
        self.assertEqual(len(self.council_events()), 1)

    def test_due_today_where_the_pc_is_becomes_a_reminder(self):
        self.schedule(location="loc_vila")
        res = self.play(time={"advance_minutes": DAY})
        self.assertTrue(self.sched()["reminder"])
        self.assertTrue(any("com o PC no lugar" in r and "--fulfills SCH0009" in r for r in res["world_tick"]["report"]))
        self.assertEqual(self.council_events(), [])  # o evento sai do turno que joga a cena

    def test_due_waits_for_the_piece_that_plays_it(self):
        """O lembrete marcava 'done' na hora (o "depois do jantar"
        venceu às 18:35, no meio do jantar) e nada ligava a cena jogada a ele. Decisão do autor (2026-10-19): fica
        'vencido' e no recap até um pedaço com --fulfills fechar; se o dia vira sem a cena, acontece sem o PC."""
        from engine import memory

        self.schedule(location="loc_vila")
        self.play(time={"advance_minutes": DAY})
        self.assertEqual(self.sched()["status"], "due")
        self.assertIn("SCH0009", memory.recap_text(memory.recap(self.reopen())))
        self.assert_refused("REF", events=[{"type": "social", "summary": "x", "actors": [PC], "fulfills": "SCH0404"}],
                            resolution="x")
        tid, _ = turns_mod.new_turn(self.reopen(), "vou ao conselho", "social.talk")
        turns_mod.add_pieces(self.c, ['event social "O conselho da vila se reúne com Ana" --fulfills SCH0009 --importance 3',
                                      "set resolution 'o conselho'", "set narrative 'O conselho se reúne.'"])
        res = apply_turn(self.reopen(), tid)
        self.assertEqual((self.sched()["status"], self.sched()["fulfilled_by"]), ("done", res["assigned"]["events"][0]))
        self.play(time={"advance_minutes": DAY})
        self.assertEqual(len(self.council_events()), 1)  # o da cena; o agendado não repete

    def test_npc_initiative_fulfills_the_request(self):
        self.schedule()  # amanhã, longe do PC: o NPC pode cumprir antes
        self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "pede o treino agora", "uses_knowledge": [], "perceived": [],
                                  "initiative": True, "fulfills": "SCH0009"}])
        self.assertEqual((self.sched()["status"], self.sched()["fulfilled_by"]), ("done", "npc_bruno"))

    def test_repeated_id_is_refused_and_fulfills_takes_the_open_one(self):
        """Achado klein_caelwyn T000211: SCH0007–SCH0009 estavam duas vezes (escritos à mão no T000142/T000143, antes do id
        do engine) e o --fulfills SCH0008 achou o primeiro, já feito: REF. Append com id já usado é recusado
        (SCHEDULED_DUP_ID); no repetido que já existe, o fulfills fecha o pendente ou vencido."""
        self.assert_refused("SCHEDULED_DUP_ID", state_changes=[op("world", "append", "agent_state/world.json", "scheduled",
                                                                  {"id": "SCH0001", "day": START_DAY + 3, "status": "pending",
                                                                   "description": "Outra feira"})])
        ws = self.load("agent_state/world.json")
        ws["scheduled"] = [dict(ws["scheduled"][0], status="done"), dict(ws["scheduled"][0], description="Segunda feira")]
        self.reopen().write_now("agent_state/world.json", ws)  # o legado: o mesmo id duas vezes no arquivo
        res = self.play(events=[{"type": "social", "summary": "A feira abre com Ana", "actors": [PC], "location": "loc_vila",
                                 "importance": 2, "fulfills": "SCH0001"}])
        second = self.load("agent_state/world.json")["scheduled"][1]
        self.assertEqual((second["status"], second.get("fulfilled_by")), ("done", res["assigned"]["events"][0]))

    def test_due_without_the_scene_happens_without_the_pc(self):
        self.schedule(location="loc_vila")
        self.play(time={"advance_minutes": DAY})
        res = self.play(time={"advance_minutes": DAY})
        self.assertEqual((self.sched()["status"], self.sched().get("missed")), ("done", True))
        self.assertTrue(any("passou sem cena" in r for r in res["world_tick"]["report"]))
        self.assertEqual(len(self.council_events()), 1)

    def test_npc_actor_elsewhere_holds_the_scheduled(self):
        """Achado dante_silbern T000115: o relato de Frida a Gerard "na guilda, à tarde" virou evento com Gerard na
        residência de Walter. NPC do agendado com a ficha fora do local espera (due); o dia virando com ele longe, não
        aconteceu (sem evento). Dentro do local (a vila em Roa) dispara como sempre."""
        council = {"type": "social", "summary": "O conselho da vila se reúne", "location": "loc_mata", "importance": 4,
                   "actors": ["npc_bruno"]}  # Bruno está na vila
        self.schedule(event=council)
        res = self.play(time={"advance_minutes": DAY})
        self.assertEqual((self.sched()["status"], self.council_events()), ("due", []))
        self.assertTrue(any("sem quem o faz no lugar" in r and "npc_bruno em loc_vila" in r for r in res["world_tick"]["report"]))
        res = self.play(time={"advance_minutes": DAY})
        self.assertEqual((self.sched()["status"], self.sched().get("missed"), self.council_events()), ("done", True, []))
        self.assertTrue(any("não aconteceu" in r for r in res["world_tick"]["report"]))
        ws = self.load("agent_state/world.json")
        ws["scheduled"] = [dict(x, id="SCH0010", day=self.reopen().today() + 1, status="pending", missed=False,
                                event=dict(council, location="loc_roa")) for x in ws["scheduled"] if x["id"] == "SCH0009"]
        self.reopen().write_now("agent_state/world.json", ws)
        self.play(time={"advance_minutes": DAY})  # a vila fica em Roa: Bruno está lá
        self.assertEqual(len(self.council_events()), 1)

    def test_pc_inside_the_place_and_pc_as_actor_wait_for_the_pc(self):
        """Achado don_asura DON-20261117-03: o juramento do Erik no conselho do palácio, com o Don na ala do palácio e ator
        do agendado, saiu fora de cena. O PC dentro do local do evento está no lugar (lembrete); o PC ator nunca sai fora de
        cena: espera por ele e, o dia virando ou pulando sem a cena, não aconteceu (sem evento)."""
        self.play(state_changes=[create("world", "world/locations/loc_paco.json", {"id": "loc_paco", "name": "Paço",
                                         "kind": "edificio", "parent": "loc_vila", "fauna_band": None}),
                                 create("world", "world/locations/loc_sala.json", {"id": "loc_sala", "name": "Sala do paço",
                                         "kind": "sala", "parent": "loc_paco", "fauna_band": None})])
        self.play(state_changes=[op("gm", "set", f"entities/characters/{PC}.json", "location", "loc_sala")],
                  scene={"location": "loc_sala", "present": [PC]})
        self.schedule(location="loc_paco")  # Ana na sala, dentro do paço
        res = self.play(time={"advance_minutes": DAY})
        self.assertEqual((self.sched()["status"], self.council_events()), ("due", []))
        self.assertTrue(any("com o PC no lugar" in r for r in res["world_tick"]["report"]))
        ws = self.load("agent_state/world.json")
        oath = {"type": "social", "summary": "O conselho da vila se reúne com Ana", "location": "loc_mata", "importance": 4,
                "actors": [PC]}
        ws["scheduled"] = [x for x in ws["scheduled"] if x["id"] != "SCH0009"]
        self.reopen().write_now("agent_state/world.json", ws)
        self.schedule(event=oath, waits_pc=True)  # amanhã, na mata, longe de Ana
        res = self.play(time={"advance_minutes": DAY})
        self.assertEqual((self.sched()["status"], self.council_events()), ("due", []))
        self.assertTrue(any("o PC é parte dele" in r for r in res["world_tick"]["report"]))
        res = self.play(time={"advance_minutes": DAY})
        self.assertEqual((self.sched()["status"], self.sched().get("missed"), self.council_events()), ("done", True, []))
        self.assertTrue(any("não aconteceu (sem a cena com o PC" in r for r in res["world_tick"]["report"]))
        ws = self.load("agent_state/world.json")
        ws["scheduled"] = [x for x in ws["scheduled"] if x["id"] != "SCH0009"]
        self.reopen().write_now("agent_state/world.json", ws)
        self.schedule(event=oath, waits_pc=True)
        self.play(time={"advance_minutes": 3 * DAY})  # o salto passa por cima do dia
        self.assertEqual((self.sched()["status"], self.sched().get("missed"), self.council_events()), ("done", True, []))

    def test_the_world_does_what_the_pc_is_only_the_subject_of(self):
        """Achado DEV-20261203-SL-39 (klein T000139): o lote do leilão que fecha à meia-noite e o anúncio do rank, com o PC
        em event.actors, esperavam o PC e, o dia virando sem cena, não aconteciam. Agendado novo com o PC entre os atores
        diz se espera por ele (waits_pc); false sai fora de cena, com o PC fora dos atores do evento."""
        lot = {"type": "world", "summary": "Fecha o lote do conselho da vila", "importance": 5, "actors": [PC]}
        self.assert_refused("SCHEDULED_PC_ROLE", state_changes=[op("world", "append", "agent_state/world.json", "scheduled",
            {"id": "SCH0009", "day": self.reopen().today() + 1, "status": "pending", "description": "Conselho da vila", "event": lot})])
        self.schedule(event=lot, waits_pc=False)
        self.play(time={"advance_minutes": 2 * DAY})  # o salto passa por cima do dia: acontece mesmo assim
        self.assertEqual((self.sched()["status"], self.sched().get("missed")), ("done", None))
        ev = self.council_events()
        self.assertEqual((len(ev), ev[0].get("offscreen"), ev[0].get("actors")), (1, True, []))

    def test_the_scheduled_that_the_road_cannot_bring_in_time_is_refused(self):
        """Achado don_asura AC-20261112-03: a comitiva da rainha marcada para esta noite em Ars, e o mesmo turno deixou a
        ficha dela a 4 dias de estrada. Bruno (vila, em Roa) a 12 dias de Ars: amanhã é recusado; daqui a 12 dias, vale."""
        envoy = {"type": "social", "summary": "Bruno chega a Ars", "location": "loc_ars", "importance": 4, "actors": ["npc_bruno"]}
        self.assert_refused("SCHEDULE_UNREACHABLE", state_changes=[op("world", "append", "agent_state/world.json", "scheduled",
            {"id": "SCH0009", "day": self.reopen().today() + 1, "status": "pending", "description": "Bruno em Ars", "event": envoy})])
        self.schedule(day=self.reopen().today() + 12, event=envoy)
        self.assertEqual(self.sched()["status"], "pending")
        ws = self.load("agent_state/world.json")  # meia hora de caminho no mesmo dia não é recusa
        ws["scheduled"] = [x for x in ws["scheduled"] if x["id"] != "SCH0009"]
        self.reopen().write_now("agent_state/world.json", ws)
        with mock.patch("engine.turns._route", return_value={"days": 0.02}):
            self.schedule(day=self.reopen().today(), event=envoy)
        self.assertEqual(self.sched()["status"], "pending")

    def test_agenda_met_before_the_deadline_warns_once(self):
        """Achado don_asura T000270: o SCH0030 («prazo para voltar do sul», com o Don e a rainha) ficou seis dias no 📅
        depois que o Don voltou e esteve com ela. O turno que põe o PC em cena com todos os atores do agendado da agenda,
        antes do prazo, avisa uma vez (AGENDA_MET); quem fecha é o GM. Fulfills no mesmo turno não avisa."""
        oath = {"type": "social", "summary": "Bruno cobra a volta de Ana", "location": "loc_asura", "importance": 4,
                "actors": [PC, "npc_bruno"]}
        self.schedule(day=self.reopen().today() + 5, agenda=True, event=oath, waits_pc=True)
        meet = [{"type": "social", "summary": "Ana encontra Bruno", "location": "loc_asura", "importance": 3,
                 "actors": [PC], "witnesses": ["npc_bruno"]}]
        alone = [dict(meet[0], summary="Ana anda sozinha", witnesses=[])]
        warns = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        self.assertNotIn("AGENDA_MET", warns(self.play(events=alone)))
        self.assertIn("AGENDA_MET", warns(self.play(events=meet)))
        self.assertEqual(self.sched()["status"], "pending")
        self.assertNotIn("AGENDA_MET", warns(self.play(events=meet)))  # uma vez só

    def test_agenda_born_in_the_turn_does_not_warn(self):
        """Achado shaka T000012: o Kakashi marca o teste dos guizos de amanhã com o time em cena; o agendado que nasce no
        lote não se cumpriu nele (AGENDA_MET falso)."""
        bells = {"id": "SCH0009", "day": self.reopen().today() + 1, "status": "pending", "agenda": True, "waits_pc": True,
                 "description": "teste dos guizos", "event": {"type": "world", "location": "loc_asura", "importance": 5,
                                                              "actors": [PC, "npc_bruno"]}}
        meet = [{"type": "social", "summary": "Bruno marca o teste", "location": "loc_asura", "importance": 3,
                 "actors": [PC], "witnesses": ["npc_bruno"]}]
        res = self.play(events=meet, state_changes=[op("world", "append", "agent_state/world.json", "scheduled", bells)])
        self.assertNotIn("AGENDA_MET", [w["code"] for w in res["warnings"]])
        self.assertNotIn("met", self.sched())

    def test_period_in_text_without_at_warns_and_bad_at_is_refused(self):
        self.assert_refused("SCHEMA", state_changes=[op("world", "append", "agent_state/world.json", "scheduled",
                                                        {"id": "SCH0009", "day": START_DAY + 1, "status": "pending",
                                                         "description": "x", "at": "terceira hora"})])
        self.schedule(description="Conselho da vila de manhã")
        warned = [w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "SCHEDULED_NO_TIME"]
        self.assertEqual(len(warned), 1)
        self.assertIn("manhã", warned[0])


class InitiativeHourTest(SandboxCase):
    """Leon marcou a conversa "depois do desjejum", a iniciativa só tinha o
    dia e venceu à meia-noite, horas antes. Com ``at`` (período de calendar.json#day_periods, o mesmo do agendado; decisão
    do autor, 2026-10-18) ela vence quando o relógio chega ao começo do período: a virada do dia não a lista, o turno que
    anda horas a lista uma vez, e o recap segue o relógio."""

    def due(self, res):
        return [p for p in (res.get("world_tick") or {}).get("pending", []) if p.startswith("Iniciativa vencida: npc_bruno")]

    def test_initiative_with_period_waits_for_the_hour(self):
        from engine import memory

        mark = {"day": self.reopen().today() + 1, "at": "noite"}
        self.play(state_changes=[op("world", "set", "agent_state/npc_bruno.json", "next_initiative", mark)])
        self.assertEqual(self.due(self.play(time={"advance_minutes": DAY})), [])  # 8h do dia marcado
        self.assertNotIn("npc_bruno", memory.recap(self.reopen())["npc_initiative_due"])
        self.assertEqual(len(self.due(self.play(time={"advance_minutes": 10 * 60}))), 1)  # 18h, mesmo dia
        self.assertIn("npc_bruno", memory.recap(self.reopen())["npc_initiative_due"])
        self.assertEqual(self.due(self.play(time={"advance_minutes": 60})), [])  # já listada: não repete no mesmo dia
        self.assertEqual(len(self.due(self.play(time={"advance_minutes": DAY}))), 1)  # vencida segue na virada, como sempre

    def test_initiative_period_must_be_a_calendar_period(self):
        self.assert_refused("SCHEMA", state_changes=[op("world", "set", "agent_state/npc_bruno.json", "next_initiative",
                                                        {"day": START_DAY + 1, "at": "depois do desjejum"})])


if __name__ == "__main__":
    unittest.main()
