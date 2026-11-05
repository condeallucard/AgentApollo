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
        self.play(events=[FEAT], rumors=[{"statement": "uma maga segurou o rio", "origin": "loc_vila", "about": [PC]}])
        self.assertTrue(warns(self.play(intent={"type": "time.skip"}, time={"advance_minutes": 2 * 24 * 60})))
        self.assertFalse(warns(self.play(state_changes=[op("world", "set", FAME, "regions", {"loc_roa": {"renome": 10, "reputacao": 60}})])))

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
        res = self.play(state_changes=[op("world", "set", FAME, "names", {"Lua": {"regions": {"loc_roa": {"renome": 60, "reputacao": 70}}}})])
        self.assertNotIn("FAME_NOT_RECORDED", {w["code"] for w in res["warnings"]})
        c = self.reopen()
        self.assertEqual(c.load(FAME).get("regions") or {}, {})  # o nome verdadeiro de Ana não ganhou nada
        self.assertIn("Lua", domain.fame_text(c))
        self.assertTrue(any("loc_roa (Lua)" in p for p in anomaly_reaction_due(c)))  # renome 60 do nome: a Igreja reage
        rid = self.play(rumors=[{"statement": "a do cajado torto afastou a cheia", "origin": "loc_vila", "about": [PC]}])["assigned"]["rumors"][0]
        self.assert_refused("REF", rumors=[{"rumor": rid, "as": "Sol"}])
        self.play(rumors=[{"rumor": rid, "as": "Lua"}])  # rumor gravado antes da regra (os do Wyn): marca o nome que ele conhece
        self.assertEqual(self.reopen().load("world/rumors.json")["rumors"][-1]["as"], "Lua")


class VictoryEchoTest(SandboxCase):
    """SM §38-A: vitória que o mundo ignora = recompensa roubada (achado klein_caelwyn T000037/38: consequência do que o
    PC construiu não é eco; eco é o mundo dar ou oferecer algo, de preferência positivo)."""

    def echo(self, fid, kind):
        return {"type": "social", "summary": f"eco ({kind})", "actors": ["npc_bruno", PC], "location": "loc_vila",
                "echo_of": fid, "echo_kind": kind}

    def codes(self, res):
        return {w["code"] for w in res["warnings"]}

    def test_feat_needs_a_positive_echo(self):
        fid = self.play(events=[dict(FEAT, feat=True, feat_rank="C")])["assigned"]["events"][0]
        self.assertNotIn("ECHO_MISSING", self.codes(self.play()))  # dentro do prazo
        self.assertIn("ECHO_MISSING", self.codes(self.play(intent={"type": "time.skip"}, time={"advance_minutes": 8 * 24 * 60})))
        self.assertIn("ECHO_ONLY_NEGATIVE", self.codes(self.play(events=[self.echo(fid, "medo")])))
        self.assertFalse({"ECHO_MISSING", "ECHO_ONLY_NEGATIVE"} & self.codes(self.play(events=[self.echo(fid, "presente")])))

    def test_echo_must_point_to_a_feat_with_a_known_kind(self):
        fid = self.play(events=[dict(FEAT, feat=True, feat_rank="C")])["assigned"]["events"][0]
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
