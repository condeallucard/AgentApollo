"""Mecânicas que só um universo liga (Demiurgus, leva B): o engine as tem, o universo que declara a chave as usa,
o MT (sem a chave) segue igual.

T-034 atributos por papel e o nome do recurso · T-041 controle · T-044 faixas de esgotamento · T-047 estoque ·
T-048 transferência · T-054 roda das naturezas · T-066 preço no corpo · T-072 palavra com data · T-074 conhecimento
selado · T-077 invocação com ficha · T-101/T-102 patrono nativo e piso · T-109 a ficha da era.
"""

from __future__ import annotations

import json
import shutil
import unittest

from support import PC, SandboxCase

from engine import canon as canon_mod
from engine import magic, resource, sm_rules
from engine.campaign import Campaign
from engine.checks import run_check
from engine.errors import EngineError, Report
from engine.universe import clear_cache

WHEEL = {"beats": {"katon": "futon", "futon": "raiton", "raiton": "doton", "doton": "suiton", "suiton": "katon"},
         "advantage": "anula a fraca", "higher_rank": "atravessa a desvantagem pelo rank", "neutral": "sem vantagem de natureza",
         "same_nature": {"equal": "as duas se anulam", "more": "atravessa e o outro leva dobrado"}}
MAGIC = {
    "control": {"multipliers": {"ruim": 3, "medio": 2, "bom": 1.5, "otimo": 1, "perfeito": 0.75}},
    "depletion_bands": {"bands": [{"below": 0.5, "name": "ofegante", "penalty": -1, "body": "respiração pesada"},
                                  {"below": 0.25, "name": "tremendo", "penalty": -3, "body": "mãos tremem"},
                                  {"below": 0.10, "name": "de joelhos", "penalty": -6, "body": "de joelhos"}],
                        "zero": {"penalty": 0, "body": "inconsciência; abaixo de zero é morte"}},
    "stock": {"discipline": "selo", "daily_fraction": 0.05, "cap_by_rank": {"avancado": 0.5, "santo": 1}},
    "transfer": {"max_fraction_per_scene": 0.25, "fit": {"casa": 1.0, "nao_casa": 0.5}, "misfit_note": "o excesso queima"},
    "nature_wheel": WHEEL,
    "summon_contract": {"disciplines": ["invocacao"], "rule": "o invocado é NPC pleno"},
}
BODY = {"powers": {"portoes": {"discipline": "corpo", "stages": [{"name": "Kaimon", "hp": 2}, {"name": "Kyumon", "hp": 4},
                                                                 {"name": "Shimon", "hp": 9, "warning": "o último mata"}],
                               "discount_by_rank": {"santo": 1, "rei": 3}}}}  # em degraus


class UniverseMechanicsCase(SandboxCase):
    """A mesa de teste muda para o universo 'mundo_b': cópia do MT com as chaves que só ele tem."""

    rename = {}  # atributo do MT → do mundo_b (o papel do engine fica no manifesto)

    def setUp(self) -> None:
        super().setUp()
        src, dst = self.root / "universes" / "mushoku_tensei", self.root / "universes" / "mundo_b"
        shutil.copytree(src, dst)
        man = json.loads((dst / "universe.json").read_text(encoding="utf-8"))
        man.update(id="mundo_b", resource={"label": "chakra"})
        if self.rename:
            man["attributes"] = [self.rename.get(a, a) for a in man["attributes"]]
            man["attribute_aliases"] = {**{k: v for k, v in self.rename.items()}, **man.get("attribute_aliases", {})}
        (dst / "universe.json").write_text(json.dumps(man, ensure_ascii=False), encoding="utf-8")
        self._merge(dst / "rules" / "magic.json", MAGIC)
        self._merge(dst / "rules" / "combat.json", {"body_price": BODY})
        meta = self.root / "campaigns" / "teste" / "campaign.json"
        data = json.loads(meta.read_text(encoding="utf-8"))
        data["universe"] = "mundo_b"
        meta.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        for p in (self.root / "campaigns" / "teste" / "entities" / "characters").glob("*.json"):
            ch = json.loads(p.read_text(encoding="utf-8"))
            attrs = ch.get("stats", {}).get("attributes")
            if attrs:
                ch["stats"]["attributes"] = {self.rename.get(k, k): v for k, v in attrs.items()}
            p.write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
        clear_cache()
        self.c = Campaign.open("teste")

    @staticmethod
    def _merge(path, extra: dict) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update(extra)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def edit(self, cid: str, fn) -> None:
        p = self.root / "campaigns" / "teste" / "entities" / "characters" / f"{cid}.json"
        ch = json.loads(p.read_text(encoding="utf-8"))
        fn(ch)
        p.write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
        self.c = self.reopen()


class ResourceTest(UniverseMechanicsCase):
    def test_control_multiplies_the_cost(self):
        """T-041: custo ideal × controle; o MT (sem rules/magic.json#control) paga o ideal."""
        self.edit("npc_bruno", lambda ch: ch["stats"]["mana"].update(control="perfeito"))
        self.assertEqual(magic.plan_cast(self.c, "npc_bruno", "fogo", "iniciante")["cast"]["cost"], 4)  # 5 × 0,75 ↑
        self.edit("npc_bruno", lambda ch: ch["stats"]["mana"].update(control="ruim"))
        res = magic.plan_cast(self.c, "npc_bruno", "fogo", "iniciante")
        self.assertEqual(res["cast"]["cost"], 15)
        self.assertIn("chakra", res["line"])  # T-034: o nome do recurso vem do universo
        self.edit("npc_bruno", lambda ch: ch["stats"]["mana"].pop("control"))
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(self.c, "npc_bruno", "fogo", "iniciante")
        self.assertEqual(ctx.exception.code, "CONTROL_MISSING")

    def test_depletion_band_warns_and_costs_the_cast_check(self):
        """T-044: a faixa sai no aviso do cast e pesa no teste de conjuração."""
        self.edit("npc_bruno", lambda ch: ch["stats"]["mana"].update(control="otimo", current=26, max=50))
        warns = " ".join(magic.plan_cast(self.c, "npc_bruno", "fogo", "iniciante")["warnings"])
        self.assertIn("ofegante", warns)  # 21 de 50
        self.edit("npc_bruno", lambda ch: ch["stats"]["mana"].update(current=12))
        res = run_check(self.c, "npc_bruno", "CON", "10", rank_of="fogo", purpose="teste")
        self.assertIn("esgotamento tremendo -3", res["provenance"])
        res = run_check(self.c, "npc_bruno", "FOR", "10", purpose="teste")  # não é conjuração
        self.assertNotIn("esgotamento", res["provenance"])

    def test_stock_fills_slowly_and_never_makes_points(self):
        """T-047: depósito pela taxa do dia e pelo teto do rank do selo; o saque para no máximo da reserva."""
        self.edit("npc_bruno", lambda ch: (ch["abilities"]["disciplines"].update(selo="santo"),
                                          ch["stats"]["mana"].update(current=50, max=100)))
        with self.assertRaises(EngineError) as ctx:
            resource.stock(self.c, "npc_bruno", "depositar", 6)
        self.assertEqual(ctx.exception.code, "STOCK_DAILY")  # 5 % de 100
        res = resource.stock(self.c, "npc_bruno", "depositar", 5)
        self.assertEqual([o["value"] for o in res["ops"]][0], -5)
        self.assertEqual(res["ops"][1]["value"]["max"], 100)  # santo ×1
        self.edit("npc_bruno", lambda ch: ch["stats"]["mana"].update(current=98, stock={"current": 40, "max": 100}))
        res = resource.stock(self.c, "npc_bruno", "sacar", 10)
        self.assertEqual(res["ops"][0]["value"], 2)  # a reserva enche e para: nenhum ponto nasce

    def test_transfer_has_a_cap_and_a_fit(self):
        """T-048: até 25 % por cena; encaixe que não casa entrega a metade; absorver pede a via na ficha."""
        self.edit("npc_carla", lambda ch: ch["stats"]["mana"].update(current=10, max=50))
        with self.assertRaises(EngineError) as ctx:
            resource.transfer(self.c, "npc_bruno", "npc_carla", 13, fit="casa")
        self.assertEqual(ctx.exception.code, "TRANSFER_CAP")
        res = resource.transfer(self.c, "npc_bruno", "npc_carla", 12, fit="nao_casa")
        self.assertEqual(res["ops"][1]["value"], 6)
        self.assertTrue(res["warnings"])
        with self.assertRaises(EngineError) as ctx:
            resource.transfer(self.c, "npc_bruno", "npc_carla", 5, fit="casa", absorb=True)
        self.assertEqual(ctx.exception.code, "ABSORB_NO_PATH")

    def test_nature_wheel(self):
        """T-054 e T-055: a vantajosa anula a fraca de rank igual ou menor; rank maior atravessa; mesma natureza, energia."""
        self.assertIn("katon:santo: anula", resource.clash(self.c, "katon:santo", "futon:santo")["verdict"])
        self.assertIn("futon:rei: atravessa", resource.clash(self.c, "katon:santo", "futon:rei")["verdict"])
        self.assertEqual(resource.clash(self.c, "katon:santo", "doton:santo")["verdict"], "sem vantagem de natureza")
        self.assertIn("atravessa e o outro leva dobrado",
                      resource.clash(self.c, "katon:santo", "katon:santo", energy_a=30, energy_b=12)["verdict"])

    def test_body_price_discount_floor_and_last_stage(self):
        """T-066: o domínio faz pagar o preço de um degrau mais baixo, com piso no primeiro; o último nunca desconta."""
        self.edit("npc_bruno", lambda ch: ch["abilities"]["disciplines"].update(corpo="rei"))
        self.assertEqual(resource.body_price(self.c, "npc_bruno", "portoes", 2)["ops"][0]["value"], -2)  # 2 − 3 degraus, piso 1
        self.edit("npc_bruno", lambda ch: ch["abilities"]["disciplines"].update(corpo="santo"))
        self.assertEqual(resource.body_price(self.c, "npc_bruno", "portoes", 2)["ops"][0]["value"], -2)  # paga o 1º
        self.edit("npc_bruno", lambda ch: ch["abilities"]["disciplines"].pop("corpo"))
        self.assertEqual(resource.body_price(self.c, "npc_bruno", "portoes", 2)["ops"][0]["value"], -4)  # sem domínio, inteiro
        last = resource.body_price(self.c, "npc_bruno", "portoes", 3)
        self.assertEqual(last["ops"][0]["value"], -9)
        self.assertEqual(last["warnings"], ["o último mata"])

    def test_resource_ops_go_to_the_turn(self):
        tid = self.propose()
        resource.transfer(self.c, "npc_bruno", "npc_carla", 4, fit="casa", turn=tid)
        turn = self.c.load(f"turns/{tid}.json")
        self.assertEqual(turn["resources"][0]["kind"], "transfer")
        self.assertTrue(all(o["reason"] == "resource:r1" for o in turn["state_changes"]))

    def test_summon_asks_for_the_sheet(self):
        """T-077: a invocação do universo com summon_contract pede a ficha de quem atende."""
        self.edit("npc_bruno", lambda ch: (ch["abilities"]["disciplines"].update(invocacao="iniciante"),
                                          ch["stats"]["mana"].update(control="otimo")))
        warns = magic.plan_cast(self.c, "npc_bruno", "invocacao", "iniciante")["warnings"]
        self.assertTrue(any("o invocado é NPC pleno" in w for w in warns))
        warns = magic.plan_cast(self.c, "npc_bruno", "invocacao", "iniciante", invocado="npc_carla")["warnings"]
        self.assertFalse(any("o invocado é NPC pleno" in w for w in warns))


class RolesTest(UniverseMechanicsCase):
    """T-034: o universo dá nome próprio aos atributos; o engine pede o papel (AGI, VIT…) e acha o do universo."""

    rename = {"AGI": "VEL", "VIT": "RES"}

    def test_engine_roles_resolve_in_the_universe(self):
        from engine.combat import run_initiative
        res = run_initiative(self.c, ["npc_bruno", "npc_carla"])
        self.assertIn("VEL ", json.dumps(res, ensure_ascii=False))
        res = run_check(self.c, "npc_bruno", "AGI", "10", purpose="teste")
        self.assertIn("VEL", res["provenance"])


class InertInMtTest(SandboxCase):
    """Na mesa do MT nenhuma dessas operações existe."""

    def test_mt_has_none_of_the_keys(self):
        for call in (lambda: resource.stock(self.c, "npc_bruno", "depositar", 1),
                     lambda: resource.transfer(self.c, "npc_bruno", "npc_carla", 1, fit="casa"),
                     lambda: resource.clash(self.c, "katon:santo", "futon:santo"),
                     lambda: resource.body_price(self.c, "npc_bruno", "portoes", 1)):
            with self.assertRaises(EngineError) as ctx:
                call()
            self.assertEqual(ctx.exception.code, "RESOURCE_RULE_ABSENT")
        self.assertEqual(magic.plan_cast(self.c, "npc_bruno", "fogo", "iniciante")["cast"]["cost"], 5)
        self.assertEqual(canon_mod.named_terms(self.c.universe), [])


class CanonEraTest(unittest.TestCase):
    def test_era_of(self):
        """T-109: a ficha da era da data; sem eras, o de sempre."""
        rec = {"id": "char_x", "rank": "genin", "eras": [{"from_year": 0, "to_year": 2, "rank": "genin"},
                                                         {"from_year": 3, "to_year": 9, "rank": "chunin"}]}
        self.assertEqual(canon_mod.era_of(rec, 4)["rank"], "chunin")
        self.assertEqual(canon_mod.era_of(rec, 1)["rank"], "genin")
        self.assertEqual(canon_mod.era_of(rec, None)["rank"], "genin")
        self.assertIsNone(canon_mod.era_of(rec, 20)["era"])
        self.assertEqual(canon_mod.era_of({"id": "y", "rank": "a"}, 4), {"id": "y", "rank": "a"})


class NamedTermTest(UniverseMechanicsCase):
    def test_term_before_its_year(self):
        """T-072: o NPC não diz o conceito que o mundo só nomeia depois da data da campanha."""
        from engine import narration
        canon = self.root / "universes" / "mundo_b" / "canon" / "concepts.json"
        canon.write_text(json.dumps({"category": "concepts", "defaults": {"confidence": "project"}, "entries": [
            {"id": "con_yin", "type": "concept", "name": "Yin", "summary": "x", "source": ["SM §1"],
             "named_from": {"year": 9999, "terms": ["Yin"]}}]}), encoding="utf-8")
        clear_cache()
        self.c = Campaign.open("teste")
        turn = {"player_input": "", "narrative": "— É o Yin, disse a velha.\n\nSilêncio.", "relevant": False}
        checks = {x["code"]: x for x in narration.audit_turn(self.c, turn)["checks"]}
        self.assertFalse(checks["TERM_NOT_YET_NAMED"]["ok"])


class SealedKnowledgeTest(SandboxCase):
    def test_the_sealed_tongue_does_not_tell(self):
        """T-074: quem tem o assunto selado não consegue contar; o outro assunto, conta."""
        self.play(knowledge_changes=[{"holder": "npc_carla", "item": {"belief": "a ordem secreta do conselho", "about": ["npc_davi"],
                                                                      "source": "witnessed", "sealed": True}}])
        told = {"holder": "npc_bruno", "item": {"belief": "o conselho mandou", "about": ["npc_davi"], "source": "told", "via": "npc_carla"}}
        self.assertIn("SEALED_KNOWLEDGE", self.assert_refused("SEALED_KNOWLEDGE", knowledge_changes=[told]))
        ok = dict(told, item=dict(told["item"], about=[PC]))
        self.play(knowledge_changes=[ok])


class NativePatronTest(UniverseMechanicsCase):
    def test_native_patron_and_floor(self):
        """T-101 e T-102: patrono do cânone só o listado; o pacote abaixo do maior nativo avisa, item a item."""
        self._merge(self.root / "universes" / "mundo_b" / "rules" / "origins.json", {"patron": {
            **json.loads((self.root / "universes" / "mundo_b" / "rules" / "origins.json").read_text(encoding="utf-8"))["patron"],
            "native_allowed": ["char_besta"],
            "native_ceiling": {"items": [{"item": "reserva", "path": "stats.mana.max", "min": 2500, "why": "jinchūriki"}]}}})
        clear_cache()
        self.c = Campaign.open("teste")
        rep = Report()
        sm_rules._native_patron(self.c, rep, {"canon": "char_outro"}, self.c.character(PC), "campaign.json")
        self.assertIn("PATRON_NATIVE", rep.codes())
        self.assertIn("PATRON_BELOW_NATIVE", [w["code"] for w in rep.warnings])
        rep = Report()
        sm_rules._native_patron(self.c, rep, {"canon": "char_besta"}, {"stats": {"mana": {"max": 3000}}}, "campaign.json")
        self.assertEqual((rep.codes(), rep.warnings), ([], []))


class WorldInstitutionsTest(UniverseMechanicsCase):
    """Leva D: T-011 a verba do suserano, T-012 a concessão com cargo, T-015 o registro de ameaça, T-001 e T-013 a fila e os
    geradores como lembrete ao World, T-033 as qualidades pelos insumos; no MT nada disso existe."""

    def setUp(self):
        super().setUp()
        rules = self.root / "universes" / "mundo_b" / "rules"
        self._merge(rules / "domain.json", {"suzerain": {"rule": "x"}, "tenure": {"rule": "x"}})
        self._merge(rules / "social.json", {"threat_registry": {"rule": "x"}})
        (self.root / "universes" / "mundo_b" / "canon" / "fila.json").write_text(json.dumps({
            "category": "history", "defaults": {"confidence": "project"}, "entries": [
                {"id": "fila_a", "type": "queue_event", "name": "Primeiro", "summary": "x", "year": 400, "order": 1, "source": ["SM §1"]},
                {"id": "fila_b", "type": "queue_event", "name": "Segundo", "summary": "x", "year": 400, "order": 2, "source": ["SM §1"]},
                {"id": "gen_a", "type": "generator", "name": "A paz desemprega", "summary": "x", "source": ["SM §1"]}]}), encoding="utf-8")
        clear_cache()
        self.c = Campaign.open("teste")

    def _domain(self, **over):
        from test_governance import sheet
        d = sheet(**over)
        (self.root / "campaigns" / "teste" / "world" / "domains").mkdir(parents=True, exist_ok=True)
        (self.root / "campaigns" / "teste" / "world" / "domains" / "dom_vale.json").write_text(json.dumps(d), encoding="utf-8")
        self.c = self.reopen()

    def test_suzerain_pays_the_season(self):
        from engine import domain as dom
        self._domain(suserano={"id": "npc_davi", "verba_estacao_copper": 90000})
        plan = dom.season_plan(self.c, "dom_vale")
        self.assertEqual(plan["record"]["verba_suserano"], 90000)

    def test_grant_points_to_an_office(self):
        from engine.validate import validate_campaign
        self._domain(territorio=[{"id": "t1", "camada": "concessao", "encargo": {}}])
        self.assertIn("TENURE_NO_OFFICE", validate_campaign(self.c).codes())
        self._domain(territorio=[{"id": "t1", "camada": "concessao", "encargo": {"cargo": "npc_bruno"}}])
        self.assertNotIn("TENURE_NO_OFFICE", validate_campaign(self.c).codes())

    def test_threat_registry_entry(self):
        from engine.validate import validate_campaign
        self.edit("npc_carla", lambda ch: ch.update(bingo={"rank": "B", "recompensa_copper": 500}))
        self.assertIn("THREAT_REGISTRY", validate_campaign(self.c).codes())
        self.edit("npc_carla", lambda ch: ch.update(bingo={"rank": "B", "recompensa_copper": 500, "fonte": "E0001"}))
        self.assertNotIn("THREAT_REGISTRY", validate_campaign(self.c).codes())

    def test_queue_reminds_the_world_in_order(self):
        from engine.world import canon_queue_due
        day = self.c.today()
        due = canon_queue_due(self.c, day + 360 * 50)
        self.assertTrue(due and "fila_a" in due[0] and "nunca como menu" in due[0])
        ws = self.root / "campaigns" / "teste" / "agent_state" / "world.json"
        data = json.loads(ws.read_text(encoding="utf-8"))
        data.setdefault("scheduled", []).append({"id": "SCH9", "day": day, "canon_queue": "fila_a", "status": "pending"})
        ws.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("fila_b", canon_queue_due(self.reopen(), day + 360 * 50)[0])

    def test_impossible_queue_event_has_a_named_exit(self):
        """Simulação do Demiurgus (29/11, T-002): o tick só lembra o 1º evento fora da agenda, então o evento que o PC
        tornou impossível travava a fila inteira e a saída não tinha nome; o turn add do agendado sem dia quebrava
        (KeyError 'day') depois de gravar."""
        from engine import turns
        from engine.world import canon_queue_due
        self.assertIn("cancelled", canon_queue_due(self.c, self.c.today() + 360 * 50)[0])
        turns.new_turn(self.c, "o PC matou quem fazia o primeiro evento", "world.tick")
        row = json.dumps({"id": "SCH9", "canon_queue": "fila_a", "status": "cancelled", "description": "x morreu"})
        res = turns.add_pieces(self.reopen(), [f"op append agent_state/world scheduled '{row}' --by world --reason x"])
        self.assertNotIn("BAD_INPUT", [e["code"] for e in res["pending"]])
        ws = self.root / "campaigns" / "teste" / "agent_state" / "world.json"
        data = json.loads(ws.read_text(encoding="utf-8"))
        data.setdefault("scheduled", []).append(json.loads(row))
        ws.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("fila_b", canon_queue_due(self.reopen(), self.c.today() + 360 * 50)[0])

    def test_universe_without_earth_terms_narrates(self):
        """Simulação do Demiurgus (29/11): earth_terms é do MT; sem a chave, todo turno com narração quebrava."""
        from engine import turns
        path = self.root / "universes" / "mundo_b" / "rules" / "narration.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data.pop("earth_terms")
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        clear_cache()
        turns.new_turn(self.reopen(), "olho a rua", "social.talk")
        res = turns.add_pieces(self.reopen(), ["set narrative '— Vamos, disse Bruno.'"])
        self.assertNotIn("BAD_INPUT", [e["code"] for e in res["pending"]])

    def test_generators_only_in_the_open_regime(self):
        from engine.world import canon_queue_due
        meta = self.root / "campaigns" / "teste" / "campaign.json"
        data = json.loads(meta.read_text(encoding="utf-8"))
        data.setdefault("config", {})["canon_regime"] = "aberto"
        meta.write_text(json.dumps(data), encoding="utf-8")
        due = canon_queue_due(self.reopen(), self.c.today())
        self.assertTrue(any("A paz desemprega" in x for x in due))
        self.assertFalse(any("fila do cânone" in x for x in due))

    def test_org_qualities_come_from_inputs(self):
        from engine.domain import org_qualities
        rule = {"forca": {"weights": {"genin": 1, "jonin": 4}, "thresholds": [[1, 1], [8, 2]]},
                "patrimonio": {"weights": {"sede": 4}, "holding_multiplier": {"concedida": 0.5}, "thresholds": [[1, 1], [3, 2]]},
                "lealdade": {"base": {"voluntaria": 4}, "queue_bonus": 1, "limits": [0, 6]}}
        q = org_qualities(rule, {"forca": {"genin": 4, "jonin": 1}, "patrimonio": [{"tipo": "sede", "posse": "concedida"}],
                                 "lealdade": {"adesao": "voluntaria", "fila": True, "fissuras": [{"peso": 2}]}})
        self.assertEqual({k: v["note"] for k, v in q.items()}, {"forca": 2, "patrimonio": 1, "lealdade": 3})


class InstantOrderTest(UniverseMechanicsCase):
    """O nível instantâneo da ordem delegada só existe no universo que o liga (o Solo Leveling, autor 29/11): a fusão por
    chave soma o nível à tabela do _base, e a entrega cai no próprio turno, sem agendado. No MT ele recusa (test_turn_builder)."""

    def test_instant_arrives_in_the_same_turn_at_the_universe_factor(self):
        from engine import turns
        from engine.apply import apply_turn
        self._merge(self.root / "universes" / "mundo_b" / "rules" / "economy.json",
                    {"orders": {"haste": {"instantaneo": {"instant": True, "price_factor": 3}}}})
        clear_cache()
        self.edit(PC, lambda ch: ch["money"].update(copper=5000))
        self.assertEqual(set(self.c.universe.rules("economy")["orders"]["haste"]), {"normal", "urgente", "instantaneo"})
        unit = self.c.universe.rules("economy")["items"]["espada_boa"]["base"]
        sched = len(self.load("agent_state/world.json")["scheduled"])
        tid, _ = turns.new_turn(self.c, "compro a espada na loja do Sistema", "social.talk")
        turns.add_pieces(self.c, ['ordem espada_boa "Espada boa" --pressa instantaneo', "set narrative 'A espada aparece.'"])
        apply_turn(self.reopen(), tid)
        self.c = self.reopen()
        self.assertEqual(self.char()["money"]["copper"], 5000 - unit * 3)
        self.assertEqual([i["qty"] for i in self.char()["inventory"]["carried"] if i["id"] == "espada_boa"], [1])
        self.assertEqual(len(self.load("agent_state/world.json")["scheduled"]), sched)


class WorldInstitutionsInertInMtTest(SandboxCase):
    def test_mt_has_none(self):
        from engine.world import canon_queue_due
        from engine.validate import validate_campaign
        self.assertEqual(canon_queue_due(self.c, self.c.today() + 10 ** 6), [])
        self.assertNotIn("THREAT_REGISTRY", validate_campaign(self.c).codes())


if __name__ == "__main__":
    unittest.main()
