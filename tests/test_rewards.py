"""Recompensa com impacto (rules/rewards.json).

Achado klein_caelwyn T000093: "as recompensas boas nunca chegam". Em 93 turnos os feitos foram pagos com convite,
chave de arsenal, lanterna e caderno: eco e acompanhamento, que não mudam a ficha. O eco continua sendo motor de
história (SM §38-A); a recompensa é outra conta: item do catálogo, no rank do feito, que muda a ficha no mesmo turno
(o teste 2 do NARUTO RPG, seção 55), com USO HOJE. Feito antigo vale pela importância; feito novo declara o rank.
"""

from __future__ import annotations

import contextlib
import io
import unittest

from support import PC, SandboxCase, character, create, op

from engine import cli, memory
from engine.validate import validate_campaign

PCF = f"entities/characters/{PC}.json"
FEAT = {"type": "world", "summary": "Ana ergue a represa rompida diante da vila", "actors": [PC], "location": "loc_vila",
        "witnesses": ["npc_bruno", "npc_carla"], "importance": 7, "feat": True, "feat_rank": "C"}
# o feito gravado num turno meta (o Mestre o marca depois): a dívida que estes testes medem. No turno de cena, o feito sem
# recompensa nem data é recusado (FEAT_REWARD_MISSING, recado nº 39 E; test_feat_pays_or_gets_a_date_in_its_own_turn)
LATER = {"intent": {"type": "meta.ledger"}}
RING = {"id": "item_anel_da_represa", "name": "Anel da Represa (Água: segura a correnteza ao redor)", "qty": 1,
        "weight_kg": 0.01, "value_copper": 300, "tags": ["magico"]}


class RewardTest(SandboxCase):
    def reward(self, fid, rank="C", category="artefato", **kw):
        r = {"category": category, "rank": rank, "item": "Anel da Represa",
             "uso_hoje": "segura a água de uma enchente ao redor dela na próxima cena", **kw}
        return {"type": "social", "summary": "O conselho da vila entrega a Ana o anel do velho represeiro", "actors": ["npc_bruno", PC],
                "location": "loc_vila", "reward_of": fid, "reward": r}

    def ring(self):
        return [op("gm", "append", PCF, "inventory.carried", RING)]

    def due(self):
        return [w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "REWARD_DUE"]

    def test_new_feat_declares_its_rank(self):
        self.assert_refused("FEAT_RANK", events=[dict(FEAT, feat_rank=None)])
        self.play(**LATER, events=[FEAT])

    def test_echo_does_not_pay_and_debt_reaches_recap_and_turn_new(self):
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        self.assertEqual(self.due(), [])  # dentro do prazo
        seen = []
        for _ in range(12):  # o prazo vence em turnos de cena, não só em dias (93 turnos de klein_caelwyn = 6 dias)
            seen += [w["code"] for w in self.play()["warnings"] if w["code"] == "REWARD_DUE"]
        self.assertEqual(seen, ["REWARD_DUE"])  # o apply avisa uma vez; o contador que anda não faz aviso novo (achado T000094)
        echo = {"type": "social", "summary": "Bruno dá a Ana a lanterna do avô", "actors": ["npc_bruno", PC], "location": "loc_vila",
                "echo_of": fid, "echo_kind": "presente"}
        self.play(events=[echo])
        self.assertEqual(len(self.due()), 1)  # eco é motor de história, não quita
        self.assertIn("🎁 Recompensa devida", memory.recap_text(memory.recap(self.reopen())))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["turn", "new", str(self.c.root), "--input", "ação de teste"])
        self.assertIn("🎁 Recompensa devida", buf.getvalue())
        self.play(events=[self.reward(fid)], state_changes=self.ring())
        self.assertEqual(self.due(), [])

    def test_house_feat_and_the_retcon_that_marks_it(self):
        """Recado nº 22 (dante T000128): Gerard, da casa do Dante, vence Rolf diante do Dante, da princesa e do barão. O rei
        que delega também tem feito (decisão do autor, 2026-11-05): membro da casa do PC (facção com leader = PC) em actors e o
        PC nas testemunhas. E o feito que ninguém marcou se marca por meta.retcon, sem apagar o evento."""
        from engine.sm_rules import _is_feat

        self.play(state_changes=[op("gm", "set", "entities/factions/fac_guarda.json", "leader", PC)])
        house = dict(FEAT, actors=["npc_carla"], witnesses=[PC, "npc_bruno"], summary="Carla vence o campeão diante de Ana")
        c = self.reopen()
        self.assertTrue(_is_feat(c, house))
        self.assertFalse(_is_feat(c, dict(house, witnesses=["npc_bruno"])))  # o PC não viu: feito da Carla, não da casa
        self.assertFalse(_is_feat(c, dict(house, actors=["npc_bruno"])))  # Bruno não é da casa
        quiet = {k: v for k, v in house.items() if k not in ("feat", "feat_rank")}
        eid = self.play(events=[dict(quiet, importance=5)])["assigned"]["events"][0]
        fix = [{"event": eid, "field": f, "value": v, "reason": "o duelo é feito da casa (decisão do autor)"}
               for f, v in (("feat", True), ("feat_rank", "C"), ("importance", 7))]
        self.assert_refused("SCHEMA", intent={"type": "meta.retcon"}, resolution="errata",
                            event_amend=[dict(fix[1], value="Z")])
        self.play(intent={"type": "meta.retcon"}, resolution="errata", event_amend=fix)
        ev = next(e for rel in self.reopen().listdir("events") for e in self.reopen().load(rel)["events"] if e["id"] == eid)
        self.assertEqual((ev["feat"], ev["feat_rank"], ev["importance"], len(ev["amended"])), (True, "C", 7, 3))
        for _ in range(11):
            self.play()
        self.assertEqual(len(self.due()), 1)

    def test_encounter_closed_before_outsiders_asks_for_the_feat_and_the_feat_for_a_rumor(self):
        """Recado nº 22: FEAT_UNMARKED quando o lote fecha o encontro diante de quem é de fora (dante T000128: Hilda, Walter,
        Aden; klein T000019); FEAT_NO_RUMOR quando o feito não tem rumor no lote."""
        enc = "world/encounter.json"
        side = lambda i: {"id": i, "side": i, "engaged": [], "far": []}  # noqa: E731
        from support import create

        self.play(state_changes=[create("world", enc, {"active": True, "round": 1, "participants": [side(PC), side("npc_carla")]})])
        duel = {"type": "combat", "summary": "Carla se rende a Ana diante de Bruno", "actors": [PC, "npc_carla"],
                "witnesses": ["npc_bruno"], "location": "loc_vila", "importance": 7}
        codes = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        closing = [op("world", "set", enc, "active", False)]
        self.assertIn("FEAT_UNMARKED", codes(self.play(events=[dict(duel, witnesses=["npc_bruno"])], state_changes=closing)))
        self.play(state_changes=[create("world", enc, {"active": True, "round": 1, "participants": [side(PC), side("npc_carla")]})])
        alone = codes(self.play(events=[dict(duel, witnesses=["npc_carla"])], state_changes=closing))  # só quem lutou viu
        self.assertNotIn("FEAT_UNMARKED", alone)
        self.play(state_changes=[create("world", enc, {"active": True, "round": 1, "participants": [side(PC), side("npc_carla")]})])
        marked = codes(self.play(intent={"type": "combat.end"}, events=[dict(duel, feat=True, feat_rank="C")], state_changes=closing))
        self.assertEqual(("FEAT_UNMARKED" in marked, "FEAT_NO_RUMOR" in marked), (False, True))
        # 'feat': false é a resposta: não pergunta de novo (DEV-20261201-SL-22, klein T000071: o chefe E morto por quem golpeia como C)
        self.play(state_changes=[create("world", enc, {"active": True, "round": 1, "participants": [side(PC), side("npc_carla")]})])
        self.assertNotIn("FEAT_UNMARKED", codes(self.play(events=[dict(duel, feat=False)], state_changes=closing)))

    def test_session_review_lists_the_feat_before_its_deadline(self):
        """Achado dante_silbern T000231–T000234: o Silbern (feito S) foi gravado com feat, e nem o apply nem o fechamento
        falaram da recompensa, porque o REWARD_DUE só cobra depois do prazo; o jogador cobrou. O fim da sessão é o ponto em que
        o Mestre propõe: o review lista todo feito da sessão sem recompensa nem entrega marcada, mesmo dentro do prazo."""
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        self.assertEqual(self.due(), [])  # dentro do prazo: o validate ainda não cobra
        rev = memory.session_review(self.reopen())
        self.assertEqual([(d["event"], d["rank"]) for d in rev["rewards"]], [(fid, "C")])
        self.assertIn(f"{fid} (C)", memory.session_review_text(rev))
        self.play(events=[self.reward(fid)], state_changes=self.ring())
        self.assertEqual(memory.session_review(self.reopen())["rewards"], [])

    def test_public_pc_event_of_weight_asks_whether_it_is_a_feat(self):
        """Achado dante_silbern (E000259, a flecha que fez chover sobre o campo de Ars): evento público do PC, importância 7,
        sem feat nem recompensa. FEAT_UNMARKED no apply e no validate quando o feat fica em branco; 'feat: false' é a resposta
        de que não foi feito (o jogador decidiu que a chuva não conta). Medido em 2026-11-08: 3 na dante, 0 na klein."""
        show = {"type": "social", "summary": "Ana faz chover sobre o campo", "actors": [PC], "location": "loc_vila",
                "witnesses": ["npc_bruno"], "importance": 7, "public_summary": "Choveu só sobre o campo da vila."}
        codes = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        unmarked = lambda: [w for w in validate_campaign(self.reopen()).warnings if w["code"] == "FEAT_UNMARKED"]  # noqa: E731
        self.assertIn("FEAT_UNMARKED", codes(self.play(events=[show])))
        self.assertEqual(len(unmarked()), 1)
        self.assertNotIn("FEAT_UNMARKED", codes(self.play(events=[dict(show, feat=False)])))
        self.assertNotIn("FEAT_UNMARKED", codes(self.play(events=[dict(show, importance=6)])))  # peso abaixo: siga
        self.assertNotIn("FEAT_UNMARKED", codes(self.play(events=[{k: v for k, v in show.items() if k != "public_summary"}])))
        self.assertEqual(len(unmarked()), 1)

    def test_meta_turns_do_not_run_the_reward_clock(self):
        """Recado nº 22: o prazo de 10 turnos é de cena; o retcon, a revisão de vínculo e o turno de mesa não contam (na dante,
        três turnos meta depois do duelo venciam o prazo no turno de jogo seguinte)."""
        self.play(**LATER, events=[FEAT])
        for _ in range(12):
            self.play(intent={"type": "meta.config"}, player_input="")
        self.assertEqual(self.due(), [])
        for _ in range(10):
            self.play()
        self.assertEqual(len(self.due()), 1)

    def test_overdue_debt_refuses_until_paid_scheduled_or_deferred_once(self):
        """Achado dante_silbern (E000297, 20+ turnos de 🎁 só no aviso). Medido em 2026-11-07: 8 de 11 recompensas das mesas
        saíram depois do prazo. Escolha do autor: no dobro do prazo (rules/rewards.json#overdue) o apply recusa o turno de
        cena; adiar vale uma vez, com motivo, e dá defer_turns turnos; o turno de combate e o meta não travam."""
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        for _ in range(19):
            self.play()
        self.assert_refused("REWARD_OVERDUE")
        self.play(intent={"type": "meta.config"}, player_input="")  # o turno de mesa não trava
        self.play(intent={"type": "combat.round"}, menu={"options": ["a", "b", "c"], "free": "4. Outra ação (descreva)"})  # nem o meio da luta
        self.assertIn("⛔ vencida", memory.recap_text(memory.recap(self.reopen())))
        self.assert_refused("REWARD_DEFER", reward_deferred=" ")  # motivo em branco não é adiamento
        self.play(reward_deferred="a cerimônia do conselho não cabe no meio da fuga")
        self.assertEqual(self.reopen().load("agent_state/world.json")["reward_deferred"][fid]["reason"],
                         "a cerimônia do conselho não cabe no meio da fuga")
        for _ in range(9):
            self.play()
        self.assert_refused("REWARD_OVERDUE")
        self.assert_refused("REWARD_DEFER", reward_deferred="de novo")  # sem segunda válvula
        self.play(events=[self.reward(fid)], state_changes=self.ring())  # a entrega no próprio turno quita
        self.assertEqual(self.due(), [])

    def test_scheduling_the_delivery_releases_the_overdue_turn(self):
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        for _ in range(19):
            self.play()
        promise = {"id": "SCH0099", "day": self.reopen().today() + 2, "description": "Cerimônia do conselho da vila para Ana",
                   "status": "pending", "reward_of": fid}
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled", promise)])
        self.assert_refused("REWARD_DEFER", reward_deferred="sem dívida")  # nada a adiar: a data já está marcada

    def test_deferral_spends_only_the_valve_of_the_debt_that_blocks(self):
        """Simulação da leva 97 na dante: adiar a mantícora (vencida) gastava também a válvula do golem (E000338, no prazo)."""
        old = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        for _ in range(9):
            self.play()
        new = self.play(**LATER, events=[dict(FEAT, summary="Ana fecha a comporta da represa no meio da cheia")])["assigned"]["events"][0]
        for _ in range(9):  # a antiga em 18 turnos (o feito novo, meta, não conta): o proposto seria o 19º
            self.play()
        self.assert_refused("REWARD_DEFER", reward_deferred="cedo demais")  # as duas devem, nenhuma trava ainda
        self.play()
        self.play(reward_deferred="a cerimônia fica para depois da cheia")
        book = self.reopen().load("agent_state/world.json")["reward_deferred"]
        self.assertEqual((old in book, new in book), (True, False))

    def test_arc_milestone_is_a_feat_of_weight_marked_in_the_chronicle(self):
        """Recado nº 31 do Designer (dante T000178, o Vale do Freixo cedido em soberania): 'marco de arco' tinha efeito
        (origins.json#patron.asked_blessings.large_paths) e nenhuma definição. rules/progression.json#arc_milestone: um kind
        do catálogo, feat: true, importância ≥ 8, o PC ou a casa dele em actors; a crônica marca a linha."""
        arc = dict(FEAT, importance=9, arc_milestone="fundacao", summary="Ana funda a Casa da Represa com a carta do conselho")
        self.assert_refused("ARC_MILESTONE", **LATER, events=[{k: v for k, v in arc.items() if k not in ("feat", "feat_rank")}])
        self.assert_refused("ARC_MILESTONE", **LATER, events=[dict(arc, importance=7)])
        self.assert_refused("ARC_MILESTONE", **LATER, events=[dict(arc, arc_milestone="vitoria")])
        self.play(**LATER, events=[arc])
        chron = (self.reopen().root / "memory" / "chronicle.md").read_text(encoding="utf-8")
        self.assertIn("🏛️ Marco de arco (fundacao): Ana funda a Casa da Represa", chron)

    def test_arc_milestone_marked_later_by_retcon_gains_its_chronicle_line(self):
        """Recado nº 31: a dante marca o E000357 sem reescrever o evento (event_amend, só em meta.retcon, como o feat do nº 22);
        a linha nova entra na crônica e a antiga fica."""
        fid = self.play(**LATER, events=[dict(FEAT, importance=9, summary="Ana sela o tratado da represa com o conde")])["assigned"]["events"][0]
        fix = [{"event": fid, "field": "arc_milestone", "value": "tratado", "reason": "o tratado é marco de arco (recado nº 31)"}]
        self.assert_refused("ARC_MILESTONE", intent={"type": "meta.retcon"}, resolution="errata", event_amend=[dict(fix[0], value="vitoria")])
        self.play(intent={"type": "meta.retcon"}, resolution="errata", event_amend=fix)
        chron = (self.reopen().root / "memory" / "chronicle.md").read_text(encoding="utf-8")
        self.assertIn("Ana sela o tratado da represa com o conde (" + fid + ")", chron)  # a antiga fica
        self.assertIn("🏛️ Marco de arco (tratado): Ana sela o tratado da represa com o conde (" + fid + ")", chron)

    def test_overdue_arc_milestone_points_to_the_free_patron_offer(self):
        """Recado nº 31: com patrono de graça livre, a oferta de poder dele é a via da recompensa devida do marco de arco, e a
        linha 🎁 do recap o diz; com o investidor, não."""
        bg = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}
        patron = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w",
                  "presence": "presente", "counterpart": "graca_livre", "intervention": "i"}
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": bg, "patron": patron},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json", character("npc_patrono", location="loc_mundo_seis_faces")),
                                 create("gm", "agent_state/npc_patrono.json", {"npc": "npc_patrono", "goals": [], "plan": None, "intentions": [],
                                                                               "mood": None, "next_initiative": None, "last_decision": None,
                                                                               "reflections": []})])
        self.play(**LATER, events=[dict(FEAT, importance=9, arc_milestone="fundacao")])
        for _ in range(10):
            self.play()
        via = "marco de arco: a oferta de poder do patrono é a via"
        self.assertIn(via, memory.recap_text(memory.recap(self.reopen())))
        self.play(intent={"type": "meta.config"}, player_input="", config={"patron": dict(patron, counterpart="investidor")})
        self.assertNotIn(via, memory.recap_text(memory.recap(self.reopen())))

    def test_reward_must_change_the_sheet_in_the_same_turn(self):
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        self.assert_refused("REWARD_SHEET_UNCHANGED", events=[self.reward(fid)])

    def test_reward_has_the_weight_of_the_feat(self):
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        self.assert_refused("REWARD_UNDER", events=[self.reward(fid, rank="D")], state_changes=self.ring())
        self.play(events=[self.reward(fid, rank="B")], state_changes=self.ring())

    def test_only_the_catalog_with_a_use_today_pays(self):
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        self.assert_refused("REWARD_CATEGORY", events=[self.reward(fid, category="convite")], state_changes=self.ring())
        self.assert_refused("REWARD_CATEGORY", events=[self.reward(fid, category="dinheiro")], state_changes=self.ring())
        self.assert_refused("REWARD_USE", events=[self.reward(fid, uso_hoje="")], state_changes=self.ring())

    def test_feat_pays_or_gets_a_date_in_its_own_turn(self):
        """Recado nº 39 E (achado dante T000231–T000234: o Silbern, feito S, sem recompensa até o jogador cobrar; nas duas
        mesas, 1 de 16 turnos com feito pagou no próprio turno): o turno de cena com o feito traz a recompensa (reward_of @n)
        ou a data marcada (scheduled com reward_of @n), e o @n vira o id do feito ao gravar (FEAT_REWARD_MISSING)."""
        self.assert_refused("FEAT_REWARD_MISSING", events=[FEAT])
        res = self.play(events=[FEAT, self.reward("@0")], state_changes=self.ring())
        fid, rid = res["assigned"]["events"][:2]
        c = self.reopen()
        stored = next(e for rel in c.listdir("events") for e in c.load(rel)["events"] if e["id"] == rid)
        self.assertEqual(stored["reward_of"], fid)
        self.assertEqual(self.due(), [])
        promise = {"id": "SCH0098", "day": self.reopen().today() + 5, "description": "Cerimônia do conselho", "status": "pending",
                   "reward_of": "@0"}
        later = self.play(events=[dict(FEAT, summary="Ana fecha a comporta na cheia")],
                          state_changes=[op("world", "append", "agent_state/world.json", "scheduled", promise)])["assigned"]["events"][0]
        sched = next(s for s in self.reopen().load("agent_state/world.json")["scheduled"] if s["id"] == "SCH0098")
        self.assertEqual(sched["reward_of"], later)
        self.play(intent={"type": "combat.end"}, events=[dict(FEAT, summary="Ana vence o campeão")])  # o combate não trava

    def test_delivery_can_be_scheduled_without_alarm(self):
        """Pedido do jogador: o feito não tem de ser pago no turno dele (atrapalharia a história). Entrega marcada numa
        data cala o alarme até a data; passada a data sem recompensa, ele volta."""
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        promise = {"id": "SCH0099", "day": self.reopen().today() + 5, "description": "Cerimônia do conselho da vila para Ana",
                   "status": "pending", "reward_of": fid}
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled", promise)])
        for _ in range(10):
            self.play()
        self.assertEqual(self.due(), [])
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 6 * 24 * 60})
        self.assertEqual(len(self.due()), 1)

    def test_scheduled_delivery_paid_in_scene_does_not_happen_again(self):
        """Achado klein_caelwyn T000097: a entrega marcada para hoje (SCH0010, o anel com o selo) é feita em cena; o
        agendamento seguia 'pending', e o tick da virada do dia gravaria a mesma entrega de novo, fora de cena."""
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        promise = {"id": "SCH0099", "day": self.reopen().today(), "description": "Cerimônia do conselho da vila para Ana",
                   "status": "pending", "reward_of": fid,
                   "event": {"type": "social", "summary": "O conselho da vila entrega a Ana o anel", "location": "loc_vila"}}
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled", promise)])
        self.play(events=[self.reward(fid)], state_changes=self.ring())
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 24 * 60})
        c = self.reopen()
        summaries = [e["summary"] for rel in c.listdir("events") for e in c.load(rel)["events"]]
        self.assertNotIn("O conselho da vila entrega a Ana o anel", summaries)
        self.assertEqual(c.load("agent_state/world.json")["scheduled"][-1]["status"], "done")

    def test_scheduled_event_type_is_checked_when_scheduled(self):
        """Achado klein_caelwyn T000097: o agendamento com evento de tipo 'reward' entrou; o erro só viria no tick do dia
        marcado, recusando um turno sem relação com ele."""
        promise = {"id": "SCH0099", "day": self.reopen().today() + 3, "description": "Cerimônia", "status": "pending",
                   "event": {"type": "reward", "summary": "O conselho entrega o anel"}}
        self.assert_refused("SCHEMA", state_changes=[op("world", "append", "agent_state/world.json", "scheduled", promise)])
        promise["event"]["type"] = "social"
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled", promise)])

    def test_attribute_reward_is_common_and_coherent(self):
        """Decisão do autor, 2026-11-29 (Demiurgus P-08): o atributo é recompensa comum (categoria 'atributo', ou junto do corpo
        e da bênção), +1 (+2 em S), com o porquê; saíram a trava 'raro' e o espaçamento de 3 recompensas."""
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        why = "+1 CAR: o banho no veio de mana deixou na voz dela um eco que a sala escuta"

        def plus(n):
            return [op("gm", "inc", PCF, "stats.attributes.CAR", n)]

        self.assert_refused("REWARD_ATTRIBUTE", events=[self.reward(fid, attribute=why)], state_changes=plus(1))  # artefato
        self.assert_refused("REWARD_ATTRIBUTE", events=[self.reward(fid, category="atributo")], state_changes=plus(1))  # sem porquê
        self.assert_refused("REWARD_ATTRIBUTE", events=[self.reward(fid, category="atributo", attribute=why)], state_changes=plus(2))
        self.play(events=[self.reward(fid, category="atributo", attribute=why)], state_changes=plus(1))
        self.play(events=[self.reward(fid, category="atributo", attribute=why)], state_changes=plus(1))  # seguida, pode
        self.play(events=[self.reward(fid, category="corpo", attribute=why)], state_changes=plus(1))

    def test_blessing_is_for_a_patron_pc_and_a_high_rank(self):
        fid = self.play(**LATER, events=[FEAT])["assigned"]["events"][0]
        self.assert_refused("REWARD_BLESSING", events=[self.reward(fid, rank="S", category="bencao_nova")], state_changes=self.ring())


if __name__ == "__main__":
    unittest.main()
