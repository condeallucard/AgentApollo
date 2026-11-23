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

    def test_sale_transfers_the_seal_owner(self):
        """A venda de uma pessoa sob selo muda quem manda nela: o owner do selo passa ao comprador no mesmo turno
        (L-CULT: o selo de obediência obedece a quem o detém; achado do teste de vilão de 2026-10-04)."""
        north = self.person("npc_brann", "loc_basherant")
        self.play(state_changes=[op("rules", "append", north, "conditions", SEAL)])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_garrick.json",
                                                                         character("npc_garrick", name="Garrick", location="loc_basherant"))])
        sale = {"item": "escravo_adulto", "region": "loc_basherant", "price_copper": 6000, "turn": "T000005",
                "basis": "venda no mercado de Basherant", "tags": ["escravo"], "subject": "npc_brann", "buyer": "npc_garrick"}
        self.assert_refused("SEAL_OWNER", state_changes=[op("rules", "append", "world/prices.json", "practiced", sale)])
        moved = dict(SEAL, owner="npc_garrick", since_turn="T000005")
        self.assert_refused("REF", state_changes=[op("rules", "append", "world/prices.json", "practiced", dict(sale, buyer="npc_ninguem")),
                                                  op("rules", "set", north, "conditions", [dict(moved, owner="npc_ninguem")])])
        self.play(state_changes=[op("rules", "append", "world/prices.json", "practiced", sale),
                                 op("rules", "set", north, "conditions", [moved])])

    def test_seal_owner_must_exist_and_change_has_cause(self):
        """Selo sem dono existente é mundo quebrado; dono trocado sem venda nem evento é mudança só narrada (AGENTS.md §4)."""
        north = self.person("npc_brann", "loc_basherant")
        self.assert_refused("REF", state_changes=[op("rules", "append", north, "conditions", dict(SEAL, owner="npc_fantasma"))])
        self.play(state_changes=[op("rules", "append", north, "conditions", SEAL)])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_garrick.json",
                                                                         character("npc_garrick", name="Garrick", location="loc_basherant"))])
        moved = [dict(SEAL, owner="npc_garrick")]
        self.assert_refused("SEAL_OWNER", state_changes=[op("rules", "set", north, "conditions", moved)])
        gift = {"type": "trade", "summary": "Ana cede o selo de Brann a Garrick", "actors": [PC, "npc_garrick"],
                "location": "loc_basherant", "witnesses": [], "importance": 4}
        self.play(state_changes=[op("rules", "set", north, "conditions", moved)], events=[gift])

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

    def test_sovereign_faction_has_law_only_where_it_rules(self):
        """DEV-20261123-01 (giraud_ashton T000036): a Igreja de Milis narrada com lei em Ars. A jurisdição sai da ficha da
        facção, do canon_ref que é local (a coroa) ou do padrão do cânone (rules/laws.json#jurisdiction.canon); fora dela a
        linha 🏛️ diz os meios de fora. Soberana sem jurisdição nenhuma: aviso no validate."""
        from engine.sm_rules import jurisdiction_lines
        from engine.validate import validate_campaign

        base = {"agenda": "a fé", "clocks": [], "members": [],
                "sovereignty": {"kind": "soberana", "justification": "responde ao Papa"}}
        facs = {"fac_igreja": dict(base, id="fac_igreja", name="Igreja de Milis em Ars", canon_ref="org_igreja_milis"),
                "fac_coroa": dict(base, id="fac_coroa", name="Coroa de Asura", canon_ref="loc_asura"),
                "fac_seita": dict(base, id="fac_seita", name="Seita Nova", canon_ref=None)}
        self.play(state_changes=[create("world", f"entities/factions/{f}.json", d) for f, d in facs.items()])
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_ingrid.json",
                   character("npc_ingrid", name="Ingrid", location="loc_ars", faction_ids=["fac_igreja"])),
            create("rules", "entities/characters/npc_otto.json",
                   character("npc_otto", name="Otto", location="loc_ars", faction_ids=["fac_coroa"]))])
        c = Campaign.open("teste")
        lines = jurisdiction_lines(c, ["npc_ingrid", "npc_otto"], "loc_ars")
        self.assertEqual(len(lines), 1, lines)  # a coroa tem lei em Ars
        self.assertIn("npc_ingrid", lines[0])
        self.assertIn("negar sacramento", lines[0])
        self.assertEqual(jurisdiction_lines(c, ["npc_ingrid"], "loc_millishion"), [])  # em Milis a lei é dela
        warned = lambda: [w.get("where") for w in validate_campaign(Campaign.open("teste")).warnings  # noqa: E731
                          if w.get("code") == "FACTION_NO_JURISDICTION"]
        self.assertEqual(warned(), ["entities/factions/fac_seita.json"])
        self.play(state_changes=[op("world", "set", "entities/factions/fac_seita.json", "jurisdiction",
                                    {"lei_em": ["loc_vila"], "meios_fora": "pregação"})])
        self.assertEqual(warned(), [])
        self.assertEqual(len(jurisdiction_lines(Campaign.open("teste"), ["npc_ingrid"], "loc_vila")), 1)


if __name__ == "__main__":
    unittest.main()
