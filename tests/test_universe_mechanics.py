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
        # leva 341: antes da primeira era (o Kakashi sem DB1 no ano 0), a era seguinte com a idade recuada; longe, sem era
        late = {"id": "char_k", "eras": [{"from_year": 1, "to_year": 2, "idade": "27", "posto": "Jounin"}]}
        self.assertEqual((canon_mod.era_of(late, 0)["idade"], canon_mod.era_of(late, 0)["posto"]), ("26", "Jounin"))
        self.assertIsNone(canon_mod.era_of(late, -5)["era"])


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

    def _queue(self, **fields) -> None:
        path = self.root / "universes" / "mundo_b" / "canon" / "fila.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for e in data["entries"]:
            e.update(fields.get(e["id"], {}))
        path.write_text(json.dumps(data), encoding="utf-8")
        clear_cache()

    def _schedule(self, *rows) -> None:
        ws = self.root / "campaigns" / "teste" / "agent_state" / "world.json"
        data = json.loads(ws.read_text(encoding="utf-8"))
        data.setdefault("scheduled", []).extend(rows)
        ws.write_text(json.dumps(data), encoding="utf-8")

    def test_queue_interval_gives_the_day(self):
        """Leva 329: a fila tinha só ano e ordem, e o Mestre inventava o dia de cada evento, um por dia virado; o interval do
        cânone (do anterior ou do marco) dá o dia, e a faixa vira o dado."""
        from engine.world import canon_queue_due
        day = self.c.today()
        self._queue(fila_b={"interval": {"from": "fila_a", "dias": 30}})
        self._schedule({"id": "SCH9", "day": day, "canon_queue": "fila_a", "status": "pending"})
        self.assertIn(f"no dia {day + 30}", canon_queue_due(self.reopen(), day + 360 * 50)[0])
        self._queue(fila_b={"interval": {"from": "fila_a", "dias": "3–6"}})
        self.assertIn(f"entre os dias {day + 3} e {day + 6} (roll --why 1d4", canon_queue_due(self.reopen(), day + 360 * 50)[0])

    def test_queue_event_whose_cause_fell_says_so(self):
        """Leva 329: o evento que dependia de outro (o Sasuke que não desertou) seguia na fila com o mesmo texto."""
        from engine.world import canon_queue_due
        self._queue(fila_b={"requires": ["fila_a"]})
        self._schedule({"id": "SCH9", "canon_queue": "fila_a", "status": "cancelled", "description": "x"})
        self.assertIn("depende de fila_a, que caiu", canon_queue_due(self.reopen(), self.c.today() + 360 * 50)[0])

    def test_the_pc_in_the_place_of_the_protagonist(self):
        """Leva 329 (o PC no lugar do Naruto): o evento do protagonista chegava ao PC como notícia do que ele mesmo devia
        viver, e a figura podia nascer no mundo ao lado dele."""
        from engine.validate import validate_campaign
        from engine.world import canon_queue_due
        self._queue(fila_a={"protagonist": "char_heroi"})
        self.assertIn("chega como notícia", canon_queue_due(self.c, self.c.today() + 360 * 50)[0])
        meta = self.root / "campaigns" / "teste" / "campaign.json"
        data = json.loads(meta.read_text(encoding="utf-8"))
        data["config"]["pc_no_lugar_de"] = "char_heroi"
        meta.write_text(json.dumps(data), encoding="utf-8")
        line = canon_queue_due(self.reopen(), self.c.today() + 360 * 50)[0]
        self.assertIn("é evento do PC", line)
        self.assertNotIn("chega como notícia", line)
        self.edit("npc_carla", lambda ch: ch.update(canon_ref="char_heroi"))
        self.assertIn("PC_TOOK_THE_PLACE", validate_campaign(self.reopen()).codes())

    def test_a_full_clock_without_successor_is_asked_for(self):
        """Leva 329 (auditoria das mesas: as Companhias do don e a baronia do dante, relógio cheio e mudas há dezenas de
        turnos): o tick cobra o próximo passo até o World dá-lo ou gravar o successor."""
        from engine.world import compute_tick
        fac = {"id": "fac_x", "name": "Casa X", "agenda": "x", "clocks": [
            {"id": "k1", "name": "Plano", "segments": 4, "filled": 4, "status": "complete", "cadence_days": 5, "next_tick_day": 1, "on_complete": "y"}]}
        path = self.root / "campaigns" / "teste" / "entities" / "factions" / "fac_x.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(fac), encoding="utf-8")
        c = self.reopen()
        day = c.today()
        self.assertTrue(any("fac_x" in x and "sem sucessor" in x for x in compute_tick(c, day, day + 1, c.clock)["pending"]))
        fac["clocks"][0]["successor"] = "a casa se dissolveu"
        path.write_text(json.dumps(fac), encoding="utf-8")
        c = self.reopen()
        self.assertFalse(any("fac_x" in x for x in compute_tick(c, day, day + 1, c.clock)["pending"]))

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


WORLD = {
    "local_time": {"kinds": ["fenda"]},
    "clocked_places": {"kinds": ["fenda"], "required": ["rank_apparent", "rank_real"]},
    "daily_tables": [{"id": "fendas", "label": "fendas do dia", "prefix": "F", "count": "1d4+1", "weights": {"E": 70, "S": 30},
                      "keep_days": 3}],
    "recurring": [{"id": "grande", "label": "fenda grande", "description": "Abre uma fenda grande", "first": "1d7",
                   "every": "1d3+4", "on_fire": "o World cria o lugar com o relógio"}],
}
PUBLIC = {"bands": [{"id": "bairro", "kinds": ["vila"]}, {"id": "cidade", "kinds": ["cidade"]},
                    {"id": "nacional", "kinds": ["reino"]}, {"id": "global", "all": True}],
          "fame_steps": [0, 30, 60, 90], "rank_shift": {"C": 1, "S": 2}, "die": "1d6", "die_shift": {"1": -1, "6": 1}}


class OptInTest(UniverseMechanicsCase):
    """Demiurgus, Solo Leveling leva A: os mecanismos que só o universo liga (engine/opt_in.py). Cada um reprova no
    engine antigo (o mundo_b com a chave não muda nada) e passa no novo; o MT, sem a chave, segue igual (OptInInertTest)."""

    def setUp(self) -> None:
        super().setUp()
        rules = self.root / "universes" / "mundo_b" / "rules"
        (rules / "world.json").write_text(json.dumps(WORLD), encoding="utf-8")
        self._merge(rules / "social.json", {"public_reach": PUBLIC})
        self._merge(rules / "progression.json", {"levels": {"points_per_level": 5, "xp": [0, 100, 300]}})
        self._merge(rules / "attributes.json", {"ceiling": {"max": 30, "exception_max": 40, "leveled_max": 500, "rule": "teste"}})
        self._merge(rules / "economy.json", {"extra_currencies": {"ouro": {"label": "ouro"}},
                                             "house_games": {"roleta": {"name": "Roleta", "win_pct": 47, "payout": 1}}})
        self._merge(rules / "checks.json", {"critical_by_attribute": {"attribute": "CAR", "bands": [{"min": 10, "natural": 15}], "floor": 15},
                                            "rerolls_by_attribute": {"attribute": "CAR", "bands": [{"min": 10, "per_day": 1}],
                                                                     "pc_purposes": ["drop"]}})
        clear_cache()
        self.c = self.reopen()

    def place(self, lid: str, **fields) -> None:
        d = self.root / "campaigns" / "teste" / "world" / "locations"
        (d / f"{lid}.json").write_text(json.dumps({"id": lid, "name": lid, "parent": "loc_vila", **fields}), encoding="utf-8")
        self.c = self.reopen()

    def test_local_time_moves_the_world_an_hour_per_inner_day(self):
        """T-014: dentro da fenda (razão 24), 1 dia de dentro anda 1 hora no mundo; o relógio de dentro anda o dia."""
        self.place("loc_fenda", kind="fenda", time_ratio=24)
        self.edit(PC, lambda ch: ch.update(location="loc_fenda"))
        day, minute = self.c.today(), self.c.clock["minute"]
        self.play(time={"advance_minutes": 1440}, scene={"location": "loc_fenda", "present": [PC]})
        c = self.reopen()
        self.assertEqual((c.today(), c.clock["minute"]), (day, minute + 60))
        self.assertEqual(c.load("world/locations/loc_fenda.json")["local_clock"]["minutes"], 1440)
        # quem sai no turno anda o turno pelo lugar de onde partiu (o 🕰️ do turn new mostra o mesmo)
        self.play(time={"advance_minutes": 240}, scene={"location": "loc_vila", "present": [PC]},
                  state_changes=[{"by": "gm", "op": "set", "file": f"entities/characters/{PC}.json", "path": "location", "value": "loc_vila"}])
        self.assertEqual(self.reopen().clock["minute"], minute + 70)

    def test_place_clock_fills_and_breaks(self):
        """T-010: o relógio do lugar enche pela cadência; cheio, evento e consequência devida; a verdade vem na criação."""
        from engine.validate import validate_campaign
        today = self.c.today()
        self.place("loc_fenda", kind="fenda", rank_apparent="C", rank_real="B",
                   clock={"name": "ruptura", "segments": 3, "filled": 0, "cadence_days": 1, "next_tick_day": today + 1,
                          "on_complete": "os monstros saem"})
        self.play(time={"advance_minutes": 3 * 1440})
        c = self.reopen()
        self.assertEqual(c.load("world/locations/loc_fenda.json")["clock"]["status"], "complete")
        self.assertTrue(any(s.get("consequence_of") == "loc_fenda" for s in c.load("agent_state/world.json")["scheduled"]))
        self.place("loc_fenda2", kind="fenda", clock={"segments": 3, "filled": 0})
        self.assertIn("PLACE_FIELDS", validate_campaign(self.reopen()).codes())

    def test_daily_table_fills_the_board_by_the_seed(self):
        """T-011: cada dia ganha 2–5 do fundo pela semente; o que passa de keep_days sai."""
        from engine import opt_in
        self.play()  # a lista existe antes de o PC olhar: o primeiro turno, sem virar o dia, já traz o dia de hoje
        self.assertEqual({r["day"] for r in self.load("world/board.json")["fendas"]}, {self.c.today()})
        self.play(time={"advance_minutes": 5 * 1440})
        board = self.load("world/board.json")["fendas"]
        days = sorted({r["day"] for r in board})
        self.assertEqual(days, [self.reopen().today() - 2, self.c.today() - 1, self.c.today()])
        for d in days:
            self.assertTrue(2 <= sum(1 for r in board if r["day"] == d) <= 5)
        self.assertIn("fendas do dia", opt_in.board_text(self.reopen()))

    def test_recurring_draws_the_next_interval(self):
        """T-012: o primeiro em 1d7, cada próximo 1d3+4 depois do anterior; o vencido dispara, o último espera."""
        start = self.c.today()
        self.play(time={"advance_minutes": 25 * 1440})
        sched = sorted((s for s in self.load("agent_state/world.json")["scheduled"] if s.get("recurring") == "grande"),
                       key=lambda s: s["day"])
        self.assertTrue(1 <= sched[0]["day"] - start <= 7)
        self.assertTrue(all(5 <= b["day"] - a["day"] <= 7 for a, b in zip(sched, sched[1:])))
        self.assertEqual(sched[-1]["status"], "pending")
        self.assertTrue(sched[-1]["day"] > start + 25)
        self.assertTrue(all(s["status"] == "done" for s in sched[:-1]))

    def test_public_post_reaches_by_band_or_tie(self):
        """T-003: o post na faixa 'cidade' chega a quem está na cidade e a quem tem vínculo com quem postou, nunca ao resto."""
        from engine import opt_in
        from engine.apply import apply_turn
        from engine.knowledge import knowledge_ids
        tid = self.propose()
        res = opt_in.reach_band(self.c, PC, "C", "loc_vila", turn=tid, rng=lambda s: 3)  # renome 0 → bairro, C +1 → cidade
        self.assertEqual(res["roll"]["reach"]["band"], "cidade")
        t = self.load(f"turns/{tid}.json")
        t["knowledge_changes"] = [{"holder": "_public", "item": {"belief": "Ana fechou a fenda C sozinha", "source": "document",
                                                                 "reach": {"roll": "r1", "band": "cidade"}}}]
        self.c.write_now(f"turns/{tid}.json", t)
        apply_turn(self.reopen(), tid)
        c = self.reopen()
        kid = c.load("knowledge/_public.json")["items"][0]["id"]
        self.assertIn(kid, knowledge_ids(c, "npc_bruno"))  # na vila, dentro de Roa
        self.assertNotIn(kid, knowledge_ids(c, "npc_davi"))  # em Ars
        (self.root / "campaigns" / "teste" / "relationships" / "npc_davi.json").write_text(
            json.dumps({"from": "npc_davi", "edges": [{"to": PC, "bond": 1}]}), encoding="utf-8")
        self.assertIn(kid, knowledge_ids(self.reopen(), "npc_davi"))  # o vínculo vê fora da faixa
        self.assert_refused("PUBLIC_REACH", knowledge_changes=[
            {"holder": "_public", "item": {"belief": "x", "source": "document", "reach": {"band": "global"}}}])
        tid = self.propose()
        with self.assertRaises(EngineError) as ctx:  # o NPC posta pelo rank da ficha, e a tabela tem de dizer a faixa dele
            opt_in.reach_band(self.reopen(), "npc_bruno", "C", "loc_vila", turn=tid, rng=lambda s: 3)
        self.assertEqual(ctx.exception.code, "PUBLIC_NPC_BAND")
        with self.assertRaises(EngineError) as ctx:  # a sorte nunca mexe em quem sabe
            opt_in.reach_band(self.c, PC, "C", "loc_vila", turn=tid, rng=lambda s: 3)
            opt_in.run_reroll(self.c, tid, "r1", rng=lambda s: 6)
        self.assertEqual(ctx.exception.code, "REROLL_KIND")

    def test_second_wallet_is_declared(self):
        """T-023: money.ouro só com a carteira declarada, inteira e nunca negativa."""
        from engine.validate import validate_campaign
        self.edit(PC, lambda ch: ch["money"].update(ouro=-5))
        self.assertIn("MONEY_NEGATIVE", validate_campaign(self.c).codes())
        self.edit(PC, lambda ch: ch["money"].update(ouro=10, prata=3))
        codes = validate_campaign(self.c).codes()
        self.assertIn("MONEY_KEY", codes)
        self.assertNotIn("MONEY_NEGATIVE", codes)

    def test_levels_close_the_points_and_the_ceiling(self):
        """T-024: pontos gastos + livres = 5 × (nível − 1) + extra; acima de 30 só quem tem nível (ou a exceção com porquê)."""
        from engine.validate import validate_campaign
        base = dict(self.char()["stats"]["attributes"])

        def lv(ch, level, unspent, bump=0, extra=0):
            ch["stats"].update(level=level, attributes_base=dict(base), points={"unspent": unspent, "extra": extra})
            ch["stats"]["attributes"]["FOR"] = base["FOR"] + bump
        self.edit(PC, lambda ch: lv(ch, 3, 6, bump=4))
        self.assertNotIn("LEVEL_POINTS", validate_campaign(self.c).codes())
        self.edit(PC, lambda ch: lv(ch, 3, 7, bump=4))
        self.assertIn("LEVEL_POINTS", validate_campaign(self.c).codes())
        self.edit(PC, lambda ch: lv(ch, 9, 8, bump=35, extra=3))  # FOR 43: quem tem nível passa de 30
        codes = validate_campaign(self.c).codes()
        self.assertNotIn("ATTRIBUTE_CEILING", codes)
        self.assertNotIn("LEVEL_POINTS", codes)
        self.edit("npc_bruno", lambda ch: ch["stats"]["attributes"].update(FOR=33))
        self.assertIn("ATTRIBUTE_CEILING", validate_campaign(self.c).codes())
        self.edit("npc_bruno", lambda ch: ch["stats"].update(level=2))  # o nível de NPC não abre o teto do Jogador
        self.assertIn("ATTRIBUTE_CEILING", validate_campaign(self.c).codes())
        self.edit("npc_bruno", lambda ch: ch["stats"].pop("level"))
        self.edit(PC, lambda ch: (lv(ch, 9, 8, bump=35, extra=3), ch["stats"]["attributes_base"].update(FOR=31)))
        self.assertIn("ATTRIBUTE_CEILING", validate_campaign(self.c).codes())  # a base nasce no teto humano
        self.edit(PC, lambda ch: lv(ch, 9, 8, bump=35, extra=3))
        self.edit("npc_bruno", lambda ch: ch["stats"].update(ceiling={"max": 35, "why": "Monarca (teste)"}))
        self.assertNotIn("ATTRIBUTE_CEILING", validate_campaign(self.c).codes())

    def test_luck_widens_the_pc_crit_and_rerolls_once_a_day(self):
        """T-027: o natural 16 do PC sobe um grau com o crítico a partir de 15; o do NPC não; uma rerrolagem por dia."""
        from engine import opt_in
        from engine.apply import ValidationFailed, apply_turn
        tid = self.propose()
        r = run_check(self.c, PC, "INT", "25", purpose="teste", turn=tid, rng=lambda s: 16)
        self.assertEqual((r["roll"]["degree"], r["roll"]["crit_from"]), ("success", 15))  # falha + crítico = sucesso
        r = run_check(self.c, "npc_bruno", "INT", "25", purpose="teste", turn=tid, rng=lambda s: 16)
        self.assertEqual(r["roll"]["degree"], "failure")
        opt_in.run_reroll(self.c, tid, "r1", rng=lambda s: 20)
        with self.assertRaises(EngineError):
            opt_in.run_reroll(self.c, tid, "r1", rng=lambda s: 20)  # a mesma duas vezes
        apply_turn(self.reopen(), tid)
        tid = self.propose()
        run_check(self.reopen(), PC, "INT", "25", purpose="teste", turn=tid, rng=lambda s: 2)
        with self.assertRaises(EngineError) as ctx:  # a cota do dia acabou: recusa antes do dado
            opt_in.run_reroll(self.c, tid, "r1", rng=lambda s: 2)
        self.assertEqual(ctx.exception.code, "REROLL_LIMIT")
        t = self.load(f"turns/{tid}.json")  # e o turno que traz a rerrolagem a mais à mão o apply recusa
        t["rolls"].append(dict(t["rolls"][0], id="r2", reroll_of="r1"))
        self.c.write_now(f"turns/{tid}.json", t)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("REROLL_LIMIT", ctx.exception.report.codes())

    def test_the_drop_is_the_pcs_and_luck_rerolls_it(self):
        """DEV-20261210-SL-67 (klein T000198): o drop do Sistema é dado do PC (#rerolls_by_attribute.pc_purposes); o roll o
        grava com o PC de dono e oferece a cota do dia, e o reroll aceita. O dado de outro propósito segue fora."""
        from engine import opt_in
        from engine.apply import apply_turn
        from engine.checks import run_roll
        tid = self.propose()
        r = run_roll(self.c, "1d20", purpose="drop do guardião do 20º andar", turn=tid, rng=lambda s: 12)
        self.assertEqual(r["roll"]["actor"], PC)
        self.assertIn("🍀", r["line"])
        self.assertIn(f"--turn {tid} --roll r1", r["line"])
        run_roll(self.c, "2d6", purpose="dano da armadilha", turn=tid, rng=lambda s: 3)
        with self.assertRaises(EngineError) as ctx:
            opt_in.run_reroll(self.c, tid, "r2", rng=lambda s: 6)
        self.assertEqual(ctx.exception.code, "REROLL_NOT_PC")
        res = opt_in.run_reroll(self.c, tid, "r1", rng=lambda s: 19)
        self.assertEqual((res["roll"]["total"], res["roll"]["actor"]), (19, PC))
        apply_turn(self.reopen(), tid)  # o check_rerolls do apply aceita a rerrolagem do drop
        with self.assertRaises(EngineError) as ctx:  # DEV-20261212-SL-76: o turno aplicado é passado, e a recusa diz isso
            opt_in.run_reroll(self.reopen(), tid, "r1", rng=lambda s: 20)
        self.assertEqual(ctx.exception.code, "REROLL_APPLIED")
        tid = self.propose()
        r = run_roll(self.reopen(), "1d20", purpose="drop", turn=tid, rng=lambda s: 4)
        self.assertIn("já foram usadas", r["line"])  # a cota de 1 do dia acabou: o aviso diz, sem o comando

    def test_the_authors_retcon_rerolls_a_past_die_on_that_days_quota(self):
        """DEV-20261212-SL-77 (klein T000221): o autor aprovou o retcon da Sorte no drop do T000218, e não havia caminho; o
        Mestre rolou um d20 novo e depois rerrolou esse. Agora: reroll --de no meta.retcon, pela cota do dia do dado."""
        from engine import opt_in
        from engine import turns as turns_mod
        from engine.apply import apply_turn
        from engine.checks import run_roll
        old = self.propose()
        for v in (10, 7):
            run_roll(self.c, "1d20", purpose="drop da Matriarca", turn=old, rng=lambda s, v=v: v)
        apply_turn(self.reopen(), old)
        day = self.load("world/clock.json")["absolute_day"]
        turns_mod.advance_time(self.reopen(), 1440)  # o dado fica de ontem
        today = self.propose()  # a cota de hoje (1) acaba antes
        run_roll(self.reopen(), "1d20", purpose="drop", turn=today, rng=lambda s: 3)
        opt_in.run_reroll(self.reopen(), today, "r1", rng=lambda s: 5)
        apply_turn(self.reopen(), today)
        with self.assertRaises(EngineError) as ctx:
            opt_in.run_reroll(self.reopen(), old, "r1")
        self.assertIn(f"--de {old} --roll r1", str(ctx.exception))
        plain = self.propose()
        with self.assertRaises(EngineError) as ctx:
            opt_in.run_reroll(self.reopen(), plain, "r1", de=old)
        self.assertEqual(ctx.exception.code, "REROLL_RETCON")
        turns_mod.discard_turn(self.reopen(), plain)
        fix = self.propose(intent={"type": "meta.retcon"})
        res = opt_in.run_reroll(self.reopen(), fix, "r1", rng=lambda s: 17, de=old)
        self.assertEqual((res["roll"]["total"], res["roll"]["reroll_from"], res["roll"]["day"]), (17, old, day))
        with self.assertRaises(EngineError) as ctx:
            opt_in.run_reroll(self.reopen(), fix, "r1", de=old)
        self.assertEqual(ctx.exception.code, "REROLL_TWICE")
        apply_turn(self.reopen(), fix)  # o check_rerolls conta no dia do dado, não no de hoje
        again = self.propose(intent={"type": "meta.retcon"})
        with self.assertRaises(EngineError) as ctx:  # a cota de ontem (1) foi para o r1
            opt_in.run_reroll(self.reopen(), again, "r2", de=old)
        self.assertEqual(ctx.exception.code, "REROLL_LIMIT")

    def test_house_game_pays_the_net(self):
        """T-033: d100 ≤ 47 ganha o valor apostado; a operação do dinheiro é a do líquido, com aposta:<r>."""
        from engine import opt_in
        from engine.apply import ValidationFailed, apply_turn
        self.edit(PC, lambda ch: ch["money"].update(copper=1000))
        tid = self.propose()
        res = opt_in.run_bet(self.c, PC, "roleta", 200, turn=tid, rng=lambda s: 30)
        self.assertEqual(res["roll"]["bet"]["net"], 200)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("BET_UNPAID", ctx.exception.report.codes())
        t = self.load(f"turns/{tid}.json")
        t["state_changes"] = [{"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "money.copper",
                               "value": 200, "reason": "aposta:r1"}]
        self.c.write_now(f"turns/{tid}.json", t)
        apply_turn(self.reopen(), tid)
        self.assertEqual(self.char()["money"]["copper"], 1200)

    def test_faction_fame_and_world_region_are_data(self):
        """T-006 (pesquisa_dev): a fama do nome da guilda (names.<nome>, guild.alias) numa região que é a raiz do mundo já
        passa sem código: é dado do universo."""
        from engine.validate import validate_campaign
        self.edit(PC, lambda ch: ch.setdefault("guild", {}).update(alias="Os Teste"))
        top = self.c.location_chain("loc_vila")[-1]
        p = self.root / "campaigns" / "teste" / "world" / "fame.json"
        p.write_text(json.dumps({"regions": {}, "names": {"Os Teste": {"regions": {top: {"renome": 5, "reputacao": 50}}}}}),
                     encoding="utf-8")
        codes = validate_campaign(self.reopen()).codes()
        self.assertNotIn("REF", codes)
        self.assertNotIn("FAME_RANGE", codes)


class OptInInertTest(SandboxCase):
    """O MT não declara nenhuma das chaves: os mesmos campos ali são recusados, e o tick não gera nada."""

    def test_mt_refuses_the_fields_and_generates_nothing(self):
        from engine.validate import validate_campaign
        d = self.root / "campaigns" / "teste" / "world" / "locations"
        (d / "loc_x.json").write_text(json.dumps({"id": "loc_x", "name": "x", "kind": "vila", "parent": "loc_vila", "time_ratio": 24,
                                                  "clock": {"segments": 1}}), encoding="utf-8")
        p = self.root / "campaigns" / "teste" / "entities" / "characters" / f"{PC}.json"
        ch = json.loads(p.read_text(encoding="utf-8"))
        ch["money"]["ouro"] = 1
        ch["stats"]["level"] = 2
        p.write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
        codes = validate_campaign(self.reopen()).codes()
        for code in ("LOCAL_TIME_KIND", "PLACE_CLOCK_KIND", "MONEY_KEY", "LEVEL_UNDECLARED"):
            self.assertIn(code, codes)
        (d / "loc_x.json").unlink()
        ch["money"].pop("ouro")
        ch["stats"].pop("level")
        p.write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
        self.play(self.reopen(), time={"advance_minutes": 3 * 1440})
        self.assertIsNone(self.load("world/board.json"))
        self.assertFalse(any(s.get("recurring") for s in self.load("agent_state/world.json")["scheduled"]))


if __name__ == "__main__":
    unittest.main()
