"""Inventário e dinheiro.

Regras: dinheiro em cobres, nunca negativo (SM §24); carga acima de
FOR × 7 kg avisa sobrecarga (rules/attributes.json#derived); compra é
atômica — o item só entra se o dinheiro sai (e vice-versa).
"""

from __future__ import annotations

import unittest

from engine.validate import validate_campaign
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

    def test_remove_by_selector_path_is_the_same_as_match(self):
        """Achado klein_caelwyn T000084: `remove` em `inventory.carried[id=x]` era recusado (BAD_OP) e custou uma volta
        ao DM; o seletor já aponta o item, então remove-o como o `match` faria."""
        self.play(state_changes=[op("rules", "append", PCF, "inventory.carried", ROPE)])
        self.play(state_changes=[op("rules", "remove", PCF, "inventory.carried[id=item_corda]")])
        self.assertNotIn("item_corda", self.carried())
        self.assert_refused("PATH_NOT_FOUND", state_changes=[op("rules", "remove", PCF, "inventory.carried[id=item_corda]")])

    def test_overload_warns_once_not_every_turn(self):
        """Achado klein_caelwyn T000083–T000090: o apply repetia todo aviso já existente da campanha (UNUSED_TRAIT
        em todo turno), e o DM passou a filtrar a saída com `grep -v`. O apply mostra só o que o turno criou; o aviso
        que continua de pé fica no `validate` do início e do fim da sessão."""
        anvil = {"id": "item_bigorna", "name": "Bigorna", "qty": 1, "weight_kg": 60.0, "value_copper": 500, "tags": []}
        self.assertIn("OVERLOADED", [w["code"] for w in self.play(state_changes=[
            op("rules", "append", PCF, "inventory.carried", anvil)])["warnings"]])
        self.assertNotIn("OVERLOADED", [w["code"] for w in self.play(memory={"episodic": "Ana descansa"})["warnings"]])
        self.assertIn("OVERLOADED", [w["code"] for w in validate_campaign(self.c).warnings])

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
        # a pilha mais pesada vai no aviso, por unidade (DEV-20261202-SL-23, klein T000073: 66 cristais × 6,6 kg)
        msg = next(w["message"] for w in res["warnings"] if w["code"] == "OVERLOADED")
        self.assertIn("item_bigorna 1 × 60 kg (weight_kg é por unidade)", msg)

    def test_dimensional_storage_does_not_weigh(self):
        """Achado klein_caelwyn T000056: o Bolso do Viajante (SM XI-4, 'inventário dimensional pessoal') não existia no
        modelo de carga; o GM gravava peso 0 como remendo. Item com 'container' = traço que declara
        mechanics.dimensional_storage (origins.json) não pesa; container que o dono não tem é recusado."""
        anvil = {"id": "item_bigorna", "name": "Bigorna", "qty": 1, "weight_kg": 60.0, "value_copper": 500, "tags": [],
                 "container": "bolso_do_viajante"}
        self.assert_refused("CONTAINER_UNKNOWN", state_changes=[op("rules", "append", PCF, "inventory.carried", anvil)])
        self.assert_refused("CONTAINER_UNKNOWN", state_changes=[op("rules", "append", PCF, "inventory.carried",
                                                                   dict(anvil, container="sorte_discreta"))])
        res = self.play(state_changes=[
            op("rules", "append", PCF, "abilities.traits", {"id": "bolso_do_viajante", "kind": "minor", "name": "Bolso do Viajante"}),
            op("rules", "append", PCF, "inventory.carried", anvil)])
        self.assertNotIn("OVERLOADED", [w["code"] for w in res["warnings"]])
        res = self.play(state_changes=[op("rules", "set", PCF, "inventory.carried[id=item_bigorna].container", None)])
        self.assertIn("OVERLOADED", [w["code"] for w in res["warnings"]])  # tirou do bolso: volta a pesar

    def test_item_handover_between_characters_is_atomic(self):
        self.play(state_changes=[op("rules", "append", PCF, "inventory.carried", ROPE)])
        self.play(intent={"type": "social.give", "targets": ["npc_bruno"]}, state_changes=[
            op("rules", "remove", PCF, "inventory.carried", match={"id": "item_corda"}),
            op("rules", "append", "entities/characters/npc_bruno.json", "inventory.carried", ROPE)])
        self.assertNotIn("item_corda", self.carried())
        self.assertIn("item_corda", {i["id"] for i in self.char("npc_bruno")["inventory"]["carried"]})

    def test_money_from_nowhere_warns(self):
        """SM §24: ganho do PC tem conta (quest, venda, negócio); sem 'reason' o engine avisa."""
        res = self.play(state_changes=[op("rules", "inc", PCF, "money.copper", 1000000)])
        self.assertIn("MONEY_UNSOURCED", [w["code"] for w in res["warnings"]])
        res = self.play(state_changes=[op("rules", "inc", PCF, "money.copper", 40, reason="quest:quest_ratos")])
        self.assertNotIn("MONEY_UNSOURCED", [w["code"] for w in res["warnings"]])

    def test_inc_requires_number(self):
        self.assert_refused("BAD_OP", state_changes=[op("rules", "inc", PCF, "money.copper", "cem")])
        self.assert_refused("BAD_OP", state_changes=[op("rules", "append", PCF, "money.copper", 1)])


PRICES = "world/prices.json"


def practiced(item, price, turn="T000002", region="loc_roa", **extra):
    return op("rules", "append", PRICES, "practiced",
              {"item": item, "region": region, "price_copper": price, "turn": turn, "basis": "teste", **extra})


class PracticedPriceTest(SandboxCase):
    """SM §24: preço segue o mercado da região; o GM registra o praticado e o mantém coerente."""

    def test_table_item_outside_its_range_is_refused(self):
        self.assert_refused("PRICE_RANGE", state_changes=[practiced("equipamento_inicial_usado", 30)])
        self.play(state_changes=[practiced("equipamento_inicial_usado", 200)])

    def test_regional_modifier_widens_the_range(self):
        # continente_demonio: equipamento × 1.3 → teto de 300 vira 390 (rules/economy.json#regional_modifiers)
        self.play(state_changes=[practiced("equipamento_inicial_usado", 380, region="loc_continente_demonio")])

    def test_registered_price_cannot_drift_without_cause(self):
        self.play(state_changes=[practiced("faca_de_cozinha", 20)])
        self.assert_refused("PRICE_DRIFT", state_changes=[practiced("faca_de_cozinha", 5, turn="T000003")])
        self.play(state_changes=[practiced("faca_de_cozinha", 20, turn="T000003")])  # mesmo preço: coerente
        self.play(state_changes=[practiced("faca_de_cozinha", 30, turn="T000004",
                                           variation={"kind": "evento", "note": "ferro racionado pela guerra"})])
        self.play(state_changes=[practiced("faca_de_cozinha", 15, region="loc_ars")])  # outra região, outro mercado

    def test_variation_needs_a_legitimate_kind(self):
        self.assert_refused("SCHEMA", state_changes=[practiced("adaga", 35, variation={"kind": "pc_rico", "note": "pode pagar"})])
        self.assert_refused("SCHEMA", state_changes=[practiced("adaga", None)])

    def test_price_command_reads_table_and_practiced(self):
        self.play(state_changes=[practiced("faca_de_cozinha", 20)])
        code, env = self.price("faca_de_cozinha", "--campaign", "teste", "--region", "loc_roa")
        self.assertEqual((code, env["data"]["price_copper"], env["data"]["table_copper"]), (0, 20, None))
        code, env = self.price("item_que_nao_existe", "--campaign", "teste")
        self.assertEqual((code, env["errors"][0]["code"]), (1, "UNKNOWN_ITEM"))  # ancorar e registrar (SM §24)
        code, env = self.price("corda_15m")
        self.assertEqual((code, env["data"]["price_copper"]), (0, 12))  # bem miúdo da tabela (rpg_adaptation)

    def test_price_follows_the_local_market(self):
        """SM §24: evento (condição do mundo) e região mudam o preço; o PC nunca."""
        code, env = self.price("refeicao_taberna", "--campaign", "teste", "--region", "loc_vila")
        self.assertEqual(env["data"]["price_copper"], 8)
        self.play(state_changes=[op("world", "append", "world/state.json", "conditions",
                                    {"id": "cond_farinha", "kind": "economia", "scope": "loc_roa", "description": "farinha cara",
                                     "since_day": 162000, "until_day": 162060, "price_modifiers": {"comida": 1.25}})])
        code, env = self.price("refeicao_taberna", "--campaign", "teste", "--region", "loc_vila")  # loc_vila fica em Roa
        self.assertEqual((env["data"]["price_copper"], env["data"]["conditions"]), (10, ["cond_farinha"]))
        code, env = self.price("refeicao_taberna", "--campaign", "teste", "--region", "loc_ars")
        self.assertEqual(env["data"]["price_copper"], 8)  # fora do escopo
        code, env = self.price("equipamento_inicial_usado", "--campaign", "teste", "--region", "loc_continente_demonio")
        self.assertEqual((env["data"]["price_copper"], env["data"]["region_kinds"]), (260, ["continente_demonio"]))

    def test_gold_tables_price_property_and_business(self):
        """SM §25–§26: imóvel e negócio têm faixa em Ouros (×2.000 cobres); palácio real não se compra."""
        code, env = self.price("casa_boa_capital")
        self.assertEqual((code, env["data"]["price_copper"]), (0, 175 * 2000))
        code, env = self.price("palacio_real")
        self.assertEqual((code, env["errors"][0]["code"]), (1, "NOT_FOR_SALE"))
        self.assert_refused("PRICE_RANGE", state_changes=[practiced("mansao_nobre_solar", 10)])
        self.play(state_changes=[practiced("loja_urbana", 100 * 2000)])

    def test_small_houses_and_rent(self):
        """economy.json#rent e as casas pequenas (recado nº 25, autor 2026-11-06; achado dante_silbern T000154: o GM inventou
        7% porque a tabela não tinha aluguel): o price mostra o aluguel por mês, e o praticado se confere pela faixa."""
        code, env = self.price("casa_de_artesao")
        self.assertEqual((code, env["data"]["price_copper"]), (0, 23000))  # [8, 15] Ouros, meio da faixa
        code, env = self.price("aluguel_casa_de_artesao")
        self.assertEqual((code, env["data"]["price_copper"]), (0, round(23000 * 0.08 / 12)))
        code, env = self.price("aluguel_casebre")  # casa pequena: 12% ao ano
        self.assertEqual(env["data"]["price_copper"], round(4000 * 0.12 / 12))
        code, env = self.price("maintenance_per_year")  # mora no nó dos imóveis e não é imóvel
        self.assertEqual(env["errors"][0]["code"], "UNKNOWN_ITEM")
        self.assert_refused("PRICE_RANGE", state_changes=[practiced("aluguel_casa_de_artesao", 2000)])
        self.play(state_changes=[practiced("aluguel_casa_de_artesao", 150)])

    def test_practiced_region_must_exist(self):
        self.assert_refused("REF", state_changes=[practiced("adaga", 35, region="loc_atlantida")])

    @staticmethod
    def price(*argv):
        import contextlib
        import io
        import json

        from engine import cli

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["price", *argv, "--json"])
        return code, json.loads(buf.getvalue())

if __name__ == "__main__":
    unittest.main()
