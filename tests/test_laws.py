"""Leis por região: o mesmo ato é comércio num lugar e crime noutro.

Regras: rules/laws.json (L-CULT, canon cult_escravidao: legal no Norte do Central,
crime na doutrina de Milis) e world/table_rules.json com escopo (SM §29: toda regra
tem escopo; SM §31: o governante pode abolir no próprio domínio). Onde é crime,
escravizar alguém ou vender escravo exige evento crime no mesmo turno — senão o
mundo não teria testemunhas, rumor nem lei para reagir.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create, op

from engine.campaign import Campaign
from engine.sm_rules import law_status

SEAL = {"id": "selo_obediencia", "owner": PC, "since_turn": "T000003"}


def crime(loc):
    return {"type": "crime", "summary": "Um homem é posto sob selo de obediência", "actors": [PC], "location": loc,
            "witnesses": [], "importance": 5}


class LawsTest(SandboxCase):
    def person(self, cid, loc):
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", f"entities/characters/{cid}.json",
                                                                         character(cid, name="Brann", location=loc))])
        return f"entities/characters/{cid}.json"

    def test_same_act_is_trade_in_the_north_and_crime_in_milis(self):
        north = self.person("npc_brann", "loc_basherant")
        self.play(state_changes=[op("rules", "append", north, "conditions", SEAL)])  # legal: comércio
        milis = self.person("npc_aldric", "loc_millishion")
        self.assert_refused("CRIME_UNRECORDED", state_changes=[op("rules", "append", milis, "conditions", SEAL)])
        self.play(state_changes=[op("rules", "append", milis, "conditions", SEAL)], events=[crime("loc_millishion")])

    def test_bringing_an_enslaved_person_into_milis(self):
        """Manter alguém sob selo onde é crime também é ato: o fato precisa existir, mesmo sem testemunha."""
        north = self.person("npc_brann", "loc_basherant")
        self.play(state_changes=[op("rules", "append", north, "conditions", SEAL)])
        self.assert_refused("CRIME_UNRECORDED", state_changes=[op("rules", "set", north, "location", "loc_millishion")])
        self.play(state_changes=[op("rules", "set", north, "location", "loc_millishion")], events=[crime("loc_millishion")])

    def test_selling_a_slave_where_it_is_crime(self):
        sale = {"item": "escravo_adulto", "region": "loc_millishion", "price_copper": 6000, "turn": "T000002",
                "basis": "mercado escondido", "tags": ["escravo"]}
        self.assert_refused("CRIME_UNRECORDED", state_changes=[op("rules", "append", "world/prices.json", "practiced", sale)])
        self.play(state_changes=[op("rules", "append", "world/prices.json", "practiced", sale)], events=[crime("loc_millishion")])

    def test_ruler_abolishes_in_own_domain(self):
        """SM §31: abolir custa a economia de quem te sustenta — e vale só no escopo do domínio (SM §29)."""
        dom = {"id": "dom_vale", "nome": "Vale", "escala": "baronia", "populacao": 2500, "capital": "loc_vila",
               "tesouro_copper": 0, "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano"}
        self.play(intent={"type": "world.domain"}, state_changes=[create("rules", "world/domains/dom_vale.json", dom)])
        self.play(state_changes=[op("world", "set", "world/table_rules.json", "rules", [
            {"id": "TR0001", "text": "Escravidão abolida no Vale", "scope": "dominio:dom_vale", "lei": {"tema": "escravidao", "status": "crime"}}])])
        self.assertEqual(law_status(Campaign.open("teste"), "escravidao", "loc_vila")[0], "crime")
        self.assertEqual(law_status(Campaign.open("teste"), "escravidao", "loc_ars")[0], "legal")  # Asura segue igual
        vila = self.person("npc_brann", "loc_vila")
        self.assert_refused("CRIME_UNRECORDED", state_changes=[op("rules", "append", vila, "conditions", SEAL)])


if __name__ == "__main__":
    unittest.main()
