"""Só o grupo tem saldo: money só no PC e em quem divide a bolsa com ele.

Regra: universes/mushoku_tensei/rules/economy.json#npc_money (decisão do autor, dante_silbern,
2026-11-06; recado nº 24 do Designer). Medido na dante: 26 créditos em saldo de NPC e 0 gastos,
e 4 pagamentos do PC sem crédito em quem recebeu. Garantia no ponto de uso: o crédito em NPC
sem money é recusado (NPC_NO_PURSE) com a mensagem do que fazer.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create, op

from engine.campaign import Campaign
from engine.validate import validate_campaign

PCF = f"entities/characters/{PC}.json"
BRUNO = "entities/characters/npc_bruno.json"
BOLSA = "bolsa: divide a recompensa e a despesa com a Ana"


class NpcPurseTest(SandboxCase):
    def test_credit_outside_the_purse_is_refused(self):
        self.assertNotIn("money", self.char("npc_bruno"))
        for kind, path, value in (("inc", "money.copper", 500), ("set", "money.copper", 500), ("set", "money", {"copper": 500})):
            with self.subTest(kind=kind, path=path):
                self.assert_refused("NPC_NO_PURSE", state_changes=[
                    op("rules", "inc", PCF, "money.copper", -500, reason="presente: npc_bruno"),
                    op("rules", kind, BRUNO, path, value, reason="presente da Ana")])

    def test_pc_side_alone_is_the_payment(self):
        self.play(state_changes=[op("rules", "inc", PCF, "money.copper", -30, reason="pagamento: npc_bruno, a hora")])
        self.assertEqual(self.char()["money"]["copper"], 970)
        self.assertNotIn("money", self.char("npc_bruno"))

    def test_entering_the_purse_then_sharing(self):
        self.play(state_changes=[op("rules", "set", BRUNO, "money", {"copper": 0}, reason=BOLSA),
                                 op("rules", "inc", BRUNO, "money.copper", 250, reason="partilha: a recompensa da quest"),
                                 op("rules", "inc", PCF, "money.copper", 250, reason="partilha: a recompensa da quest")])
        self.assertEqual(self.char("npc_bruno")["money"]["copper"], 250)
        self.play(state_changes=[op("rules", "inc", BRUNO, "money.copper", -100, reason="casa do grupo: a parte do Bruno")])
        self.assertEqual(self.char("npc_bruno")["money"]["copper"], 150)
        self.play(state_changes=[op("rules", "remove", BRUNO, "money", reason="bolsa: o Bruno deixa o grupo com a parte dele")])
        self.assertNotIn("money", self.char("npc_bruno"))
        self.assert_refused("NPC_NO_PURSE", state_changes=[op("rules", "inc", BRUNO, "money.copper", 10, reason="partilha")])

    def test_new_npc_sheet_has_no_purse_unless_it_shares(self):
        self.assert_refused("NPC_NO_PURSE", intent={"type": "creation.npc"}, mentions=[PC, "npc_eva"],
                            state_changes=[create("rules", "entities/characters/npc_eva.json", character("npc_eva", money=50))])
        self.play(intent={"type": "creation.npc"}, mentions=[PC, "npc_eva", "npc_ivo"], state_changes=[
            create("rules", "entities/characters/npc_eva.json", character("npc_eva")),
            dict(create("rules", "entities/characters/npc_ivo.json", character("npc_ivo", money=50)), reason=BOLSA)])
        self.assertNotIn("money", self.char("npc_eva"))
        self.assertEqual(self.char("npc_ivo")["money"]["copper"], 50)

    def test_validate_asks_money_only_of_the_pc(self):
        codes = [e["code"] for e in validate_campaign(Campaign.open("teste")).errors if "npc_bruno" in (e.get("where") or "")]
        self.assertNotIn("SCHEMA", codes)
        pc = self.c.root / PCF
        sheet = self.char()
        del sheet["money"]
        import json
        pc.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        errors = validate_campaign(Campaign.open("teste")).errors
        self.assertTrue(any(e["code"] == "SCHEMA" and "money" in e["message"] and PC in (e.get("where") or "") for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
