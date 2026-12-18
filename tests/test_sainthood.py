"""Caminho da santidade: fama, devoção, culto próprio, título e a reação da Igreja.

Regras: SM §28 (fama viaja por boca — local em dias, regional em meses; exceção global
única: as Sete Potências), SM §30-C (devoção é amor ao governante, mais lenta que a
aprovação, nasce de feito testemunhado, presença e lenda), SM §29 (título se recebe),
L-ORG §3/§6 e canon org_igreja_milis (reação teológica à anomalia: a Aceitação corteja,
a Expulsão investiga — ao mesmo tempo). Achados da rodada 2 do Mundo Pleno
(dev/achados_feitos.md): Millishion "ouvia" o feito de Roa no mesmo turno, a devoção ia de
40 a 100 num turno sem ninguém ver, o PC se autoproclamava Santo Vivo, um culto podia
venerar ninguém e o mundo seguia calado diante de um culto a pessoa viva.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, create, op

from engine import domain, memory
from engine.campaign import Campaign
from engine.validate import validate_campaign
from engine.world import anomaly_reaction_due

PCF = f"entities/characters/{PC}.json"
FAME = "world/fame.json"
DOM = "world/domains/dom_vale.json"
FEAT = {"type": "world", "summary": "Ana ergue a represa rompida diante da vila", "actors": [PC], "location": "loc_vila",
        "witnesses": ["npc_bruno", "npc_carla"], "importance": 7}
PRIVATE = dict(FEAT, summary="Ana reza sozinha no santuário", witnesses=[])
CULT = {"id": "fac_os_da_mare", "canon_ref": None, "name": "Os da Maré", "kind": "culto", "base": "loc_vila", "venerates": PC,
        "sovereignty": {"kind": "subordinada", "of": "loc_asura"}, "agenda": "erguer um santuário a Ana",
        "members": ["npc_bruno"], "clocks": []}


class FameTest(SandboxCase):
    def test_fame_travels_by_mouth(self):
        self.play(events=[FEAT], state_changes=[op("world", "set", FAME, "regions", {"loc_roa": {"renome": 20, "reputacao": 70}})])
        self.assert_refused("FAME_UNSOURCED", events=[FEAT],  # Millishion não ouve no mesmo turno
                            state_changes=[op("world", "set", FAME, "regions.loc_millishion", {"renome": 60, "reputacao": 80})])
        self.assert_refused("FAME_UNSOURCED", state_changes=[op("world", "set", FAME, "regions.loc_roa.renome", 45)])
        self.play(state_changes=[op("world", "set", FAME, "regions.loc_roa.renome", 15)])  # esquecer não precisa de causa
        self.play(state_changes=[op("world", "set", FAME, "regions.loc_millishion", {"renome": 90, "reputacao": 60},
                                    reason="sete_potencias:assento 7")])  # monumentos: exceção global (SM §28)

    def test_rumor_that_arrived_carries_fame(self):
        self.play(events=[FEAT], rumors=[{"statement": "uma maga segurou o rio com as mãos", "origin": "loc_vila"}])
        self.assert_refused("FAME_UNSOURCED", state_changes=[op("world", "set", FAME, "regions.loc_fittoa", {"renome": 10, "reputacao": 60})])
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 40 * 24 * 60})  # regional em meses: 30 dias
        self.play(state_changes=[op("world", "set", FAME, "regions.loc_fittoa", {"renome": 10, "reputacao": 60})])
        # o lugar de origem muda de pai num retcon: o alcance se refaz pelo engine (recado nº 22, o campo que entrou em Ars)
        rid = self.reopen().load("world/rumors.json")["rumors"][0]["id"]
        self.assert_refused("REF", rumors=[{"rumor": rid, "reach": "refazer"}])  # só no meta.retcon
        self.play(intent={"type": "meta.retcon"}, resolution="errata", rumors=[{"rumor": rid, "reach": "refazer"}])
        # o rumor que já pagou não paga de novo (ensaio do recado nº 22: R0001 e R0002, de dias antes, liberavam o +2 do duelo)
        self.assert_refused("FAME_UNSOURCED", state_changes=[op("world", "set", FAME, "regions.loc_fittoa.renome", 12)])

    def test_rumor_about_the_pc_without_fame_line_warns(self):
        # achado klein_caelwyn T000027: 26 turnos de rumor entregue em Ars sem fama registrada ali
        def warns(res):
            return "FAME_NOT_RECORDED" in {w["code"] for w in res["warnings"]}
        rid = self.play(events=[FEAT], rumors=[{"statement": "uma maga segurou o rio", "origin": "loc_vila", "about": [PC]}])["assigned"]["rumors"][0]
        self.assertTrue(warns(self.play(intent={"type": "time.skip"}, time={"advance_minutes": 2 * 24 * 60})))
        self.assertFalse(warns(self.play(state_changes=[op("world", "set", FAME, "regions", {"loc_roa": {"renome": 10, "reputacao": 60}},
                                                           reason=f"rumor {rid} chegou a Roa")])))

    def test_delivered_rumor_moves_fame_or_is_settled(self):
        """Achado dante_silbern T000176–T000179: o R0006 chegou a Ars e o renome só entrou três turnos depois, à mão; o aviso
        só olhava se a região tinha alguma linha. Escolha do autor (rules/social.json#fame.due): o turno seguinte à chegada
        avisa, o 2º recusa até gravar a fama desse nome ali ou quitar o rumor com motivo."""
        def warns(res):
            return "FAME_NOT_RECORDED" in {w["code"] for w in res["warnings"]}
        self.play(state_changes=[op("world", "set", FAME, "regions", {"loc_roa": {"renome": 10, "reputacao": 60}})], events=[FEAT])
        rid = self.play(events=[FEAT], rumors=[{"statement": "uma maga segurou o rio", "origin": "loc_vila", "about": [PC]}])["assigned"]["rumors"][0]
        self.assertTrue(warns(self.play(intent={"type": "time.skip"}, time={"advance_minutes": 2 * 24 * 60})))  # chegou: a linha de Roa não basta
        self.play()  # o turno seguinte só avisa
        self.assert_refused("FAME_OVERDUE")
        self.play(intent={"type": "combat.round"}, menu={"options": ["a", "b", "c"], "free": "4. Outra ação (descreva)"})  # o meio da luta não trava
        self.play(state_changes=[op("world", "inc", FAME, "regions.loc_roa.renome", 4, reason=f"{rid}: a vila ouviu, dezenas")])
        self.play()
        rid2 = self.play(events=[FEAT], rumors=[{"statement": "a maga ergueu a represa de novo", "origin": "loc_vila", "about": [PC]}])["assigned"]["rumors"][0]
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 2 * 24 * 60})
        self.play()
        self.assert_refused("FAME_OVERDUE")
        self.assert_refused("REF", rumors=[{"rumor": rid2, "fame_settled": ""}])  # quitar pede o motivo
        self.play(rumors=[{"rumor": rid2, "fame_settled": "a vila já tinha ouvido da represa"}])
        self.play()
        self.assertEqual(self.reopen().load("world/rumors.json")["rumors"][-1]["fame_settled"]["reason"], "a vila já tinha ouvido da represa")
        self.assertNotIn(rid, {w["message"].split()[0] for w in validate_campaign(self.reopen()).warnings if w["code"] == "FAME_NOT_RECORDED"})

    def test_rumor_citing_another_name_of_the_pc_says_the_account(self):
        """Achado dante_silbern T000176 (e klein R0014–R0015, 'o Wyn' sem 'as'): o rumor 'os Quincy trouxeram o elmo' nasceu sem
        'as' e a fama ia para a conta do nome verdadeiro. Decisão do autor (2026-11-07): os Quincy são a casa, Dante o rei;
        o rumor que cita outro nome do PC diz a conta — o grupo (as: <nome>) ou o PC pelo nome ou título (as: o nome verdadeiro)."""
        self.play(state_changes=[op("gm", "set", PCF, "guild.alias", "Lua"), op("gm", "set", PCF, "guild.party_name", "Lua")])
        house = {"statement": "os Lua trouxeram o elmo do gigante", "origin": "loc_vila", "about": [PC]}
        self.assert_refused("RUMOR_NAME", events=[FEAT], rumors=[house])
        self.play(events=[FEAT], rumors=[dict(house, **{"as": "Lua"})])
        self.play(events=[FEAT], rumors=[{"statement": "a rainha dos Lua curou o velho", "origin": "loc_vila", "about": [PC], "as": "Ana"}])
        self.play(events=[FEAT], rumors=[{"statement": "Bruno, dos Lua, venceu o duelo", "origin": "loc_vila", "about": ["npc_bruno"]}])
        rumors = self.reopen().load("world/rumors.json")["rumors"]
        self.assertEqual([r.get("as") for r in rumors[-3:]], ["Lua", None, None])  # o título é do PC; o de Bruno não é sobre ela
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 2 * 24 * 60})  # os rumores chegam a Roa
        self.play(state_changes=[op("world", "set", FAME, "names", {"Lua": {"regions": {"loc_roa": {"renome": 5, "reputacao": 55}}}})])
        self.assertIn("(grupo Lua)", domain.fame_text(self.reopen()))

    def test_fame_under_another_name_is_kept_apart(self):
        """Achado klein_caelwyn T000104 (recuperação de fama): os rumores do 'Wyn', o nome de guilda do Klein, estavam
        marcados como do PC, e Ars não sabe que o Wyn é o herdeiro; não havia onde guardar a fama do Wyn. SM §28: o nome
        vira marca e fama — a fama é do nome que a região conhece (names.<nome>), e o rumor diz qual ('as')."""
        lua = {"statement": "a Lua segurou o rio com as mãos", "origin": "loc_vila", "about": [PC], "as": "Lua"}
        self.assert_refused("REF", events=[FEAT], rumors=[lua])  # nome que a ficha não tem
        self.play(state_changes=[op("gm", "set", PCF, "guild.alias", "Lua")])
        self.play(events=[FEAT], rumors=[lua])
        res = self.play(intent={"type": "time.skip"}, time={"advance_minutes": 2 * 24 * 60})
        self.assertTrue(any("names.Lua" in w["message"] for w in res["warnings"] if w["code"] == "FAME_NOT_RECORDED"))
        self.assert_refused("REF", state_changes=[op("world", "set", FAME, "names", {"Sol": {"regions": {"loc_roa": {"renome": 0, "reputacao": 50}}}})])
        self.assert_refused("FAME_UNSOURCED", state_changes=[op("world", "set", FAME, "names", {"Lua": {"regions": {"loc_fittoa": {"renome": 60, "reputacao": 70}}}})])
        self.assert_refused("FAME_UNSOURCED",  # em Roa só chegou o rumor da Lua: o nome de Ana não sobe com ele
                            state_changes=[op("world", "set", FAME, "regions", {"loc_roa": {"renome": 20, "reputacao": 60}})])
        lua_id = next(r["id"] for r in self.reopen().load("world/rumors.json")["rumors"] if r.get("as") == "Lua")
        res = self.play(state_changes=[op("world", "set", FAME, "names", {"Lua": {"regions": {"loc_roa": {"renome": 60, "reputacao": 70}}}},
                                          reason=f"{lua_id} chegou a Roa")])
        self.assertNotIn("FAME_NOT_RECORDED", {w["code"] for w in res["warnings"]})
        c = self.reopen()
        self.assertEqual(c.load(FAME).get("regions") or {}, {})  # o nome verdadeiro de Ana não ganhou nada
        self.assertIn("Lua", domain.fame_text(c))
        self.assertTrue(any("loc_roa (Lua)" in p for p in anomaly_reaction_due(c)))  # renome 60 do nome: a Igreja reage
        rid = self.play(rumors=[{"statement": "a do cajado torto afastou a cheia", "origin": "loc_vila", "about": [PC]}])["assigned"]["rumors"][0]
        self.assert_refused("REF", rumors=[{"rumor": rid, "as": "Sol"}])
        self.play(rumors=[{"rumor": rid, "as": "Lua"}])  # rumor gravado antes da regra (os do Wyn): marca o nome que ele conhece
        self.assertEqual(self.reopen().load("world/rumors.json")["rumors"][-1]["as"], "Lua")


    def test_fame_pays_only_the_rumor_it_cites(self):
        """Achado dante_silbern T000191: R0003 e R0004 chegaram a Ars no dia 16 e nunca pagaram fama; o +8 do R0005, no dia
        17, os dava por pagos, porque bastava a conta mudar depois da chegada. Decisão do autor (2026-11-07): só a operação
        que cita o rumor no reason o paga, na conta do 'as' dele (rules/social.json#fame.due.paid_by)."""
        def due(_=None):
            return {w["message"].split()[0] for w in validate_campaign(self.reopen()).warnings if w["code"] == "FAME_NOT_RECORDED"}
        self.play(state_changes=[op("world", "set", FAME, "regions", {"loc_roa": {"renome": 10, "reputacao": 60}})], events=[FEAT])
        new = lambda s: self.play(events=[FEAT], rumors=[{"statement": s, "origin": "loc_vila", "about": [PC]}])["assigned"]["rumors"][0]
        rain, duel = new("choveu só no capim"), new("o duelo no campo")
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 2 * 24 * 60})
        res = self.play(state_changes=[op("world", "inc", FAME, "regions.loc_roa.renome", 4, reason=f"{rain} chegou a Roa")])
        self.assertEqual(due(res), {duel})  # o +4 da chuva não paga o duelo
        self.assert_refused("FAME_OVERDUE", state_changes=[op("world", "inc", FAME, "regions.loc_roa.renome", 1, reason="a vila comenta")])
        self.play(state_changes=[op("world", "inc", FAME, "regions.loc_roa.renome", 4, reason=f"{duel} chegou a Roa")])
        self.assertEqual(due(), set())

    def test_title_of_the_group_and_changing_the_account(self):
        """Achado dante_silbern T000191: o R0003 ('dizem que foi o líder dos Quincy') ficou com as: Quincy, e o título vai
        para a conta do PC (rules/social.json#fame.names); trocar a conta de um rumor já marcado era recusado (REF). Decisão
        do autor: título com a conta do grupo pede o motivo (as_why); trocar a conta pede o motivo e fica no histórico."""
        self.play(state_changes=[op("gm", "set", PCF, "guild.alias", "Lua"), op("gm", "set", PCF, "guild.party_name", "Lua")])
        rain = {"statement": "choveu no capim; dizem que foi a líder dos Lua", "origin": "loc_vila", "about": [PC], "as": "Lua"}
        self.assert_refused("RUMOR_NAME", events=[FEAT], rumors=[rain])
        self.play(events=[FEAT], rumors=[dict(rain, as_why="o grupo inteiro estava no campo")])
        self.play(events=[FEAT], rumors=[dict(rain, **{"as": "Ana"})])  # pelo título, na conta dela
        rumors = self.reopen().load("world/rumors.json")["rumors"]
        self.assertEqual([(r.get("as"), r.get("as_why")) for r in rumors[-2:]], [("Lua", "o grupo inteiro estava no campo"), (None, None)])
        rid = rumors[-2]["id"]
        self.assert_refused("REF", rumors=[{"rumor": rid, "as": "Ana"}])  # trocar a conta pede o motivo
        self.play(rumors=[{"rumor": rid, "as": "Ana", "as_why": "auditoria: a chuva foi dela, pelo título"}])
        rec = next(r for r in self.reopen().load("world/rumors.json")["rumors"] if r["id"] == rid)
        self.assertNotIn("as", rec)
        self.assertEqual((rec["as_changed"][0]["from"], rec["as_changed"][0]["to"]), ("Lua", None))
        self.assert_refused("REF", rumors=[{"rumor": rid, "as": "Ana", "as_why": "de novo"}])  # já está nessa conta
        # marcar um nome em rumor sem 'as' que cita o título: pede o motivo, como no nascimento
        plain = self.play(events=[FEAT], rumors=[dict(rain, **{"as": "Ana"})])["assigned"]["rumors"][0]
        self.assert_refused("RUMOR_NAME", rumors=[{"rumor": plain, "as": "Lua"}])


class VictoryEchoTest(SandboxCase):
    """SM §38-A: vitória que o mundo ignora = recompensa roubada (achado klein_caelwyn T000037/38: consequência do que o
    PC construiu não é eco; eco é o mundo dar ou oferecer algo, de preferência positivo)."""

    def echo(self, fid, kind):
        return {"type": "social", "summary": f"eco ({kind})", "actors": ["npc_bruno", PC], "location": "loc_vila",
                "echo_of": fid, "echo_kind": kind}

    def codes(self, res):
        return {w["code"] for w in res["warnings"]}

    def test_feat_needs_a_positive_echo(self):
        fid = self.play(intent={"type": "meta.ledger"}, events=[dict(FEAT, feat=True, feat_rank="C")])["assigned"]["events"][0]  # sem recompensa: só no meta (recado nº 39 E)
        self.assertNotIn("ECHO_MISSING", self.codes(self.play()))  # dentro do prazo
        self.assertIn("ECHO_MISSING", self.codes(self.play(intent={"type": "time.skip"}, time={"advance_minutes": 8 * 24 * 60})))
        self.assertIn("ECHO_ONLY_NEGATIVE", self.codes(self.play(events=[self.echo(fid, "medo")])))
        self.assertFalse({"ECHO_MISSING", "ECHO_ONLY_NEGATIVE"} & self.codes(self.play(events=[self.echo(fid, "presente")])))

    def test_secret_feat_asks_no_echo(self):
        """DEV-20261217-SL-89 (klein E000264, E000276): só o PC (o patrono, as sombras dele) viu; ninguém do mundo dá nada."""
        self.play(intent={"type": "meta.ledger"}, events=[dict(FEAT, feat=True, feat_rank="C", witnesses=[PC])])
        self.assertNotIn("ECHO_MISSING", self.codes(self.play(intent={"type": "time.skip"}, time={"advance_minutes": 8 * 24 * 60})))

    def test_echo_must_point_to_a_feat_with_a_known_kind(self):
        fid = self.play(intent={"type": "meta.ledger"}, events=[dict(FEAT, feat=True, feat_rank="C")])["assigned"]["events"][0]  # sem recompensa: só no meta (recado nº 39 E)
        self.assert_refused("ECHO_KIND", events=[self.echo(fid, "abraco")])
        self.assert_refused("REF", events=[self.echo("E999999", "presente")])


class DevotionTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        dom = {"id": "dom_vale", "nome": "Vale", "escala": "baronia", "populacao": 2500, "capital": "loc_vila", "tesouro_copper": 0,
               "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano",
               "sentimento": {"loc_vila": {"aprovacao": 50, "devocao": 40}}}
        self.play(intent={"type": "world.domain"}, state_changes=[create("rules", DOM, dom)])

    def test_devotion_is_slow_and_needs_a_public_scene(self):
        self.assert_refused("DEVOTION_JUMP", events=[FEAT], state_changes=[op("world", "set", DOM, "sentimento.loc_vila.devocao", 100)])
        self.assert_refused("DEVOTION_UNSOURCED", state_changes=[op("world", "set", DOM, "sentimento.loc_vila.devocao", 48)])
        self.assert_refused("DEVOTION_UNSOURCED", events=[PRIVATE], state_changes=[op("world", "set", DOM, "sentimento.loc_vila.devocao", 48)])
        self.play(events=[FEAT], state_changes=[op("world", "set", DOM, "sentimento.loc_vila.devocao", 48)])
        # aprovação segue a decisão, pelo passo do alcance (leva B, decisão do autor de 2026-11-02): o reino move até 10
        self.assert_refused("APPROVAL_STEP", state_changes=[op("world", "set", DOM, "sentimento.loc_vila.aprovacao", 35, reason="alcance:reino")])
        self.play(state_changes=[op("world", "set", DOM, "sentimento.loc_vila.aprovacao", 40, reason="alcance:reino")])
        self.assertEqual(self.reopen().load(DOM)["sentimento"]["loc_vila"], {"aprovacao": 40, "devocao": 48})


class SainthoodTest(SandboxCase):
    def test_title_is_granted_never_proclaimed(self):
        self.assert_refused("TITLE_UNGRANTED", state_changes=[op("rules", "append", PCF, "titles", "Santa Viva de Milis")])
        self.assert_refused("TITLE_UNGRANTED", state_changes=[op("rules", "append", PCF, "titles", "Santa Viva de Milis",
                                                                 reason="concedido:npc_fantasma")])
        self.play(state_changes=[op("rules", "append", PCF, "titles", "Bem-aventurada de Roa", reason="concedido:org_igreja_milis")])
        self.play(state_changes=[op("rules", "append", PCF, "titles", "Senhora do Vau", reason="conquista:loc_vila")])

    def test_cult_venerates_someone_real_and_the_church_reacts(self):
        self.assert_refused("REF", state_changes=[create("world", "entities/factions/fac_x.json", dict(CULT, id="fac_x", venerates="npc_fantasma"))])
        self.assertEqual(anomaly_reaction_due(Campaign.open("teste")), [])
        res = self.play(intent={"type": "world.faction"}, events=[FEAT],
                        state_changes=[create("world", "entities/factions/fac_os_da_mare.json", CULT)])
        self.assertTrue(any("org_igreja_milis" in p for p in res["world_tick"]["pending"]))
        self.assertIn("⛪", memory.recap_text(memory.recap(self.reopen())))  # e na retomada
        thread = {"id": "th_igreja", "title": "A Igreja pergunta o que Ana significa", "nature": "politico", "status": "active",
                  "hook": "um padre da Aceitação e um inquisidor chegam no mesmo dia",
                  "clock": {"segments": 6, "filled": 0, "cadence_days": 10, "next_tick_day": None}, "on_complete": "",
                  "related": ["org_igreja_milis", "fac_os_da_mare"]}
        res = self.play(intent={"type": "world.thread"}, state_changes=[op("world", "append", "threads.json", "threads", thread)])
        self.assertFalse(any("org_igreja_milis" in p for p in res["world_tick"]["pending"]))


if __name__ == "__main__":
    unittest.main()
