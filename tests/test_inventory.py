"""Inventário e dinheiro.

Regras: dinheiro em cobres, nunca negativo (SM §24); carga acima de
FOR × 7 kg avisa sobrecarga (rules/attributes.json#derived); compra é
atômica — o item só entra se o dinheiro sai (e vice-versa).
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, op

PCF = f"entities/characters/{PC}.json"
ROPE = {"id": "item_corda", "name": "Corda de cânhamo (15 m)", "qty": 1, "weight_kg": 3.0, "value_copper": 20, "tags": []}


class InventoryTest(SandboxCase):
    def carried(self):
        return {i["id"]: i for i in self.char()["inventory"]["carried"]}

    def test_buy_item_moves_money_and_item_together(self):
        self.play(intent={"type": "trade.buy"}, state_changes=[
            op("rules", "inc", PCF, "money.copper", -20),
            op("rules", "append", PCF, "inventory.carried", ROPE)])
        self.assertEqual(self.char()["money"]["copper"], 980)
        self.assertIn("item_corda", self.carried())

    def test_cannot_buy_what_you_cannot_afford(self):
        expensive = dict(ROPE, id="item_espada_mestre", value_copper=8000)
        self.assert_refused("MONEY_NEGATIVE", state_changes=[
            op("rules", "inc", PCF, "money.copper", -8000),
            op("rules", "append", PCF, "inventory.carried", expensive)])
        self.assertNotIn("item_espada_mestre", self.carried())  # nem o item entrou

    def test_quantity_equip_and_remove(self):
        self.play(state_changes=[op("rules", "append", PCF, "inventory.carried", dict(ROPE, qty=2))])
        self.play(state_changes=[op("rules", "inc", PCF, "inventory.carried[id=item_corda].qty", 1),
                                 op("rules", "set", PCF, "inventory.equipped.belt", "item_corda")])
        self.assertEqual(self.carried()["item_corda"]["qty"], 3)
        self.assertEqual(self.char()["inventory"]["equipped"]["belt"], "item_corda")
        self.play(state_changes=[op("rules", "remove", PCF, "inventory.carried", match={"id": "item_corda"})])
        self.assertNotIn("item_corda", self.carried())

    def test_removing_missing_item_is_refused(self):
        self.assert_refused("PATH_NOT_FOUND", state_changes=[
            op("rules", "remove", PCF, "inventory.carried", match={"id": "item_inexistente"})])
        self.assert_refused("PATH_NOT_FOUND", state_changes=[
            op("rules", "inc", PCF, "inventory.carried[id=item_inexistente].qty", 1)])

    def test_overload_is_a_warning_not_an_error(self):
        anvil = {"id": "item_bigorna", "name": "Bigorna", "qty": 1, "weight_kg": 60.0, "value_copper": 500, "tags": []}
        res = self.play(state_changes=[op("rules", "append", PCF, "inventory.carried", anvil)])
        # FOR 8 → capacidade 56 kg
        self.assertIn("OVERLOADED", [w["code"] for w in res["warnings"]])
        self.assertIn("item_bigorna", self.carried())

    def test_item_handover_between_characters_is_atomic(self):
        self.play(state_changes=[op("rules", "append", PCF, "inventory.carried", ROPE)])
        self.play(intent={"type": "social.give", "targets": ["npc_bruno"]}, state_changes=[
            op("rules", "remove", PCF, "inventory.carried", match={"id": "item_corda"}),
            op("rules", "append", "entities/characters/npc_bruno.json", "inventory.carried", ROPE)])
        self.assertNotIn("item_corda", self.carried())
        self.assertIn("item_corda", {i["id"] for i in self.char("npc_bruno")["inventory"]["carried"]})

    def test_inc_requires_number(self):
        self.assert_refused("BAD_OP", state_changes=[op("rules", "inc", PCF, "money.copper", "cem")])
        self.assert_refused("BAD_OP", state_changes=[op("rules", "append", PCF, "money.copper", 1)])


if __name__ == "__main__":
    unittest.main()
