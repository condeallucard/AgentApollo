"""O universo Solo Leveling roda no engine daqui (Demiurgus, leva B do goal do SL): as regras com fonte, os mecanismos de
engine/opt_in.py ligados pelo dado do universo, e a separação dos mundos (T-037).

Provas do plano (dev/demiurgus/solo_leveling/triagem.json#plano, leva B): os mundos não se leem; o índice de regras do SL acha
cada chave que o Mestre aplica.
"""

from __future__ import annotations

import json
import re
import unittest

from support import REPO, SandboxCase

from engine import lookup
from engine import ops as ops_mod
from engine import opt_in
from engine import rules as R
from engine.campaign import Campaign
from engine.newcamp import new_campaign
from engine.universe import Universe
from engine.validate import validate_campaign

SL = REPO / "universes" / "solo_leveling"


class RulesTest(unittest.TestCase):
    def setUp(self):
        self.u = Universe("solo_leveling", REPO / "universes")

    def test_every_block_cites_its_source(self):
        for f in (SL / "rules").glob("*.json"):
            self.assertTrue(json.loads(f.read_text(encoding="utf-8")).get("source"), f.name)

    def test_every_rule_file_loads_over_the_base(self):
        for f in (SL / "rules").glob("*.json"):
            self.assertIsInstance(self.u.rules(f.stem), dict, f.name)

    def test_the_opt_in_keys_are_on(self):
        """O que a leva A deixou inerte, o SL liga pelo dado (T-003, T-010–T-014, T-023, T-024, T-027, T-033)."""
        world = self.u.rules("world")
        for key in ("local_time", "clocked_places", "daily_tables", "recurring"):
            self.assertTrue(world.get(key), key)
        self.assertTrue(self.u.rules("social")["public_reach"]["die"])
        self.assertIn("ouro", self.u.rules("economy")["extra_currencies"])
        self.assertTrue(self.u.rules("economy")["house_games"])
        self.assertEqual(self.u.rules("progression")["levels"]["points_per_level"], 5)  # novel cap. 14
        self.assertEqual(self.u.rules("attributes")["ceiling"]["max"], 30)  # S19: o teto humano
        crit = self.u.rules("checks")["critical_by_attribute"]
        self.assertGreaterEqual(int(crit["floor"]), 15)  # o teto do autor: crítico em 15–20 no máximo
        self.assertEqual(self.u.rules("calendar")["world_pace"]["default"], "instantaneo")  # T-002

    def test_zero_mana_tires_without_penalty(self):
        """magic.json#depletion_bands (DEV-20261201-SL-11, klein T000018): no SL a mana a zero cansa, sem penalidade e sem o
        desmaio do MT."""
        band = R.depletion_band(self.u, {"stats": {"mana": {"current": 0, "max": 30}}})
        self.assertEqual((band["name"], band["penalty"]), ("zero", 0))
        self.assertIsNone(R.depletion_band(self.u, {"stats": {"mana": {"current": 3, "max": 30}}}))

    def test_combat_contests_come_from_the_base(self):
        """DEV-20261201-SL-10 (klein T000015): a finta do menu dava CONTEST_UNKNOWN no SL; finta e desarme moram no _base."""
        for uid in ("solo_leveling", "naruto"):
            contests = Universe(uid, REPO / "universes").rules("checks")["contests"]
            self.assertTrue({"finta", "desarme"} <= set(contests), uid)
        self.assertIn("poquer", self.u.rules("checks")["contests"])  # o caso do universo soma, não some

    def test_the_random_box_has_a_table_and_the_potion_an_effect(self):
        """DEV-20261201-SL-16 (klein T000047): a caixa dizia 'um item do catálogo' sem tabela e a poção 'PV ou mana' sem quanto; o
        Mestre montou um d6 na hora. A tabela cobre o d20 inteiro, só com itens do catálogo; a poção lê as tabelas do rank."""
        system = self.u.rules("system")
        table, items = system["daily_quest"]["reward"]["box_table"], system["shop"]["catalog"]["items"]
        faces = [n for row in table["rows"] for n in range(row["range"][0], row["range"][1] + 1)]
        self.assertEqual(sorted(faces), list(range(1, 21)))
        self.assertTrue(all(row["item"] in items for row in table["rows"]))
        self.assertIn("nunca o guild.rank", system["daily_quest"]["reward"]["box_rule"])  # o Sistema vê o poder real, não a Associação
        effect = items["pocao"]["effect"]
        self.assertIn("healing_table", effect["vida"])
        self.assertIn("mana_categories", effect["mana"])

    def test_the_wisdom_role_is_per_not_int(self):
        """DEV-20261201-SL-14 (klein T000039, autor 01/12): o CON do MT (mana fina + percepção + vontade) ia inteiro para o
        INT pelo alias; a Vontade, a mente que resiste ao controle e a leitura da finta são do PER, o papel da Sabedoria."""
        skills = self.u.rules("checks")["skills"]
        self.assertEqual(skills["vontade"]["attribute"], "PER")
        self.assertEqual({self.u.attribute(a) for a in self.u.rules("checks")["contests"]["finta"]["attributes"]}, {"AGI", "PER"})
        self.assertIn("--skill vontade", self.u.rules("combat")["conditions"]["controlado"]["enter"])
        self.assertNotIn("vontade", self.u.rules("attributes")["attributes"]["INT"]["governs"])

    def test_mobilization_comes_only_from_a_table_event(self):
        """T-018: a convocação cita o id do evento de origem, e cada prefixo aceito é de uma regra da tabela (o recorrente do
        S ou da ruptura, a consequência do relógio do lugar), nunca da escolha do Mestre."""
        ids = self.u.rules("portals")["mobilization"]["origin_ids"]
        made = {f"SCH_{r['id']}_" for r in self.u.rules("world")["recurring"]} | {"CONSEQ_loc_portal_"}
        self.assertTrue(ids)
        self.assertEqual(set(ids) - made, set())

    def test_the_index_finds_every_sl_only_key(self):
        """A prova da leva B: o índice de situações do SL aponta cada chave que só o SL tem (portals, system) e os
        mecanismos que o Mestre aplica."""
        seen = {p for sit in self.u.rules("index")["situations"] for p in sit["see"]}
        for name in ("portals", "system"):
            for key in self.u.rules(name):
                if key != "source":
                    self.assertIn(f"rules/{name}.json#{key}", seen, f"{name}#{key}")
        for ptr in seen:
            f, key = ptr.split("#")
            self.assertIsInstance(lookup.resolve(f, key, uid="solo_leveling"), tuple, ptr)

    def test_each_marco_is_a_preset_with_its_own_date(self):
        """A sessão zero escolhe o marco pelo preset: o relógio nasce no dia, sem andar o tick na criação."""
        marco = self.u.preset("sessao_zero_sl")["session_zero"]["choices"]["marco"]["by_preset"]
        days = [self.u.preset(p)["start_date"] for p in marco.values()]
        self.assertEqual(len({(d["season"], d["day"]) for d in days}), 3)

    def test_the_canon_lints(self):
        from engine import canon as canon_mod
        rep = canon_mod.lint(self.u)
        self.assertTrue(rep.ok, rep.errors[:3])

    def test_twenty_table_questions_find_the_record(self):
        """A prova da leva C: o canon search de 20 perguntas de mesa acha o registro (T-036)."""
        from engine import canon as canon_mod
        for q in ("Associação", "Go Gunhee", "Cha Hae-in", "Choi Jong-in", "Tigre Branco", "Jeju", "Vermelho", "Rei Formiga",
                  "Monarca", "Rakan", "Sillad", "Antares", "Ashborn", "Thomas Andre", "Goto Ryuji", "Governantes", "Nível Nacional",
                  "Fiend", "Seul", "Tóquio"):
            self.assertTrue(canon_mod.search(self.u, q), q)

    def test_the_queue_flags_what_the_jinwoo_solved(self):
        """T-038 e T-040: a fila em ordem, toda provisional; o que a obra resolveu pelo Jinwoo sai do oráculo; sem o reset (T-039)."""
        queue = sorted((r for r in self.u.canon().values() if r.get("type") == "queue_event"), key=lambda r: r["order"])
        self.assertEqual([r["order"] for r in queue], list(range(1, len(queue) + 1)))
        self.assertTrue(all(r.get("provisional") and r.get("interval") for r in queue))
        solved = [r["id"] for r in queue if r.get("resolvido_pelo_jinwoo")]
        self.assertIn("fila_01_quarta_operacao_jeju", solved)
        self.assertTrue(all("oráculo" in self.u.canon_get(i)["oracle"] for i in solved))
        self.assertIn("obra_taca_reencarnacao", self.u.obra_notes())

    def test_money_speaks_won(self):
        self.assertEqual(self.u.money_label, "won")

    def test_a_price_off_the_table_is_none_not_a_crash(self):
        """O price_entry lia econ['coins']['ouro_asura'] (o ouro do MT) para todo item fora da tabela: KeyError no Naruto e no
        SL. Sem a moeda das tabelas em Ouros, essas tabelas não existem ali."""
        for uid in ("solo_leveling", "naruto"):
            self.assertIsNone(R.price_entry(Universe(uid, REPO / "universes"), "item_que_nao_existe"), uid)

    def test_sl_writes_no_line_in_the_mt(self):
        """Trava 1 do goal: a física do SL nunca entra no MT, no Naruto nem na base."""
        words = ("solo leveling", "portal vermelho", "jinwoo", "monarca", "won", "sung jin")
        for d in ("mushoku_tensei", "naruto", "_base"):
            for f in (REPO / "universes" / d / "rules").glob("*.json"):
                text = f.read_text(encoding="utf-8").lower()
                self.assertEqual([w for w in words if re.search(rf"\b{w}\b", text)], [], f)


class WorldsDoNotCrossTest(unittest.TestCase):
    def test_sl_pointer_resolves_only_in_the_sl(self):
        """T-037: o ponteiro de regra resolve nas regras fundidas do universo da mesa; o MT não tem portal."""
        f, (_, node) = lookup.resolve("rules/economy.json", "orders", uid="solo_leveling")
        self.assertIn("instantaneo", node["haste"])  # o do SL, sobre a base
        for uid in ("mushoku_tensei", "naruto", None):
            f, (_, node) = lookup.resolve("rules/economy.json", "orders", uid=uid)
            self.assertNotIn("instantaneo", node["haste"], uid)  # o MT e o Naruto nunca leem o bloco do SL
            self.assertNotIn("solo_leveling", f.as_posix(), uid)

    def test_each_world_has_its_own_dark_themes(self):
        """Leva 244 (autor 30/11): a mecânica do 🌑 é da base e cada mundo traz os próprios temas; a escravidão é só do MT,
        o crime urbano é do SL e o do Naruto é de estrada (rules/narration.json#clean_world.themes)."""
        from engine.universe import get_universe
        got = {uid: get_universe(uid).rules("narration")["clean_world"] for uid in ("mushoku_tensei", "naruto", "solo_leveling")}
        self.assertTrue(all(cw["after_scenes"] == 20 and cw["skip_rearm"] == 5 for cw in got.values()))
        self.assertIn("slavery", got["mushoku_tensei"]["themes"])
        self.assertEqual(set(got["naruto"]["themes"]), {"violence", "tragedy", "desire_price", "poverty", "crime", "ecchi"})
        self.assertEqual(set(got["solo_leveling"]["themes"]),
                         {"violence", "tragedy", "desire_price", "poverty", "crime", "sickness", "prejudice", "ecchi"})
        self.assertEqual((got["naruto"]["themes"]["crime"]["label"], got["solo_leveling"]["themes"]["crime"]["label"]),
                         ("crime de estrada", "crime urbano"))


class SlTableTest(SandboxCase):
    """Uma mesa do SL: a ficha do Jogador do Sistema com nível e Sorte, o quadro dos portais, o validate verde."""

    with_campaign = False

    def setUp(self):
        super().setUp()
        new_campaign("sonda", universe="solo_leveling", preset="sessao_zero_sl", pc="pc_jin")
        c = Campaign.open("sonda")
        attrs = {"FOR": 14, "VIT": 12, "AGI": 13, "INT": 11, "PER": 12, "CAR": 10, "SOR": 10}
        sheet = {"id": "pc_jin", "kind": "pc", "status": "alive",
                 "profile": {"name": "Jin", "race": "race_humano", "sex": "m", "birth": {"year": -22, "season": "primavera", "day": 1},
                             "physically_adult": True, "origin": "native", "appearance": "x", "personality": "", "voice": "",
                             "background": ""},
                 "stats": {"attributes": dict(attrs), "attributes_base": dict(attrs), "level": 1, "points": {"unspent": 0, "extra": 0},
                           "hp": {"current": 30, "max": 30}, "mana": {"current": 20, "max": 20}, "ac": 11, "physical_milestones": 0},
                 "abilities": {"disciplines": {}, "silent_casting": [], "sword": {"school": None, "rank": None},
                               "touki": None, "techniques": [], "traits": [], "languages": []},
                 "training": {}, "inventory": {"carried": [], "equipped": {}}, "money": {"copper": 500000, "ouro": 0},
                 "location": None, "conditions": [], "injuries": [], "titles": [],
                 "guild": {"rank": "E", "completed": {}, "consecutive": 0}, "faction_ids": []}
        (c.root / "entities" / "characters").mkdir(parents=True, exist_ok=True)
        (c.root / "entities" / "characters" / "pc_jin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")

    def test_the_will_check_rolls_perception(self):
        """DEV-20261201-SL-14 (klein T000039): --skill vontade rola com o PER (12 → +1), não com o INT (11 → +0); a resistência
        ao controle da mente vai pela mesma perícia, com a CD passiva de quem controla."""
        from engine.checks import run_check
        res = run_check(self.c, "pc_jin", None, "15", skill="vontade", purpose="não desviar das armas", rng=lambda n: 10)
        self.assertIn("PER 12", res["provenance"])
        res = run_check(self.c, "pc_jin", None, "passive:pc_jin:INT", skill="vontade", purpose="controle", rng=lambda n: 10)
        self.assertIn("PER 12", res["provenance"])

    def test_the_combat_class_is_named_by_the_hunter_class(self):
        """Leva 379 (o autor, 2026-12-31: 'classe de combate muda de acordo com a classe do caçador'): a arte do corpo do SL
        (abilities.sword) se lê pela classe da ficha (rules/ranks.json#art_names), e a classe entra como sinônimo."""
        from engine.checks import run_check
        sheet = self.c.character("pc_jin")
        sheet["abilities"]["sword"] = {"school": "assassino", "rank": "C"}
        (self.c.root / "entities" / "characters" / "pc_jin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        res = run_check(Campaign.open("sonda"), "pc_jin", None, "mundo:C", skill="acrobacia", rank_of="espada", rng=lambda n: 10)
        self.assertIn("rank assassino=", res["provenance"])
        same = run_check(Campaign.open("sonda"), "pc_jin", None, "mundo:C", skill="acrobacia", rank_of="assassino", rng=lambda n: 10)
        self.assertEqual(same["roll"]["modifier"], res["roll"]["modifier"])
        sheet["abilities"]["sword"]["school"] = None
        (self.c.root / "entities" / "characters" / "pc_jin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        bare = run_check(Campaign.open("sonda"), "pc_jin", None, "mundo:C", skill="acrobacia", rank_of="espada", rng=lambda n: 10)
        self.assertIn("rank classe de combate=", bare["provenance"])

    def test_the_sheet_validates_with_level_and_gold(self):
        codes = validate_campaign(self.c).codes()
        for code in ("MONEY_KEY", "LEVEL_UNDECLARED", "LEVEL_POINTS", "ATTRIBUTE_CEILING"):
            self.assertNotIn(code, codes)

    def test_the_ac_follows_the_agility(self):
        """DEV-20261205-SL-52 (klein T000165; autor 05/12, pop-up da leva 286, 'Fórmula, só no SL'): a CA do Klein ficou em 13
        com a AGI em 103 (o ataque e a aparada já usavam o +46). No SL a CA abaixo da fórmula recusa (AC_DERIVED) e a recusa
        diz o valor; o MT e o Naruto não ligam a conferência."""
        from engine.universe import get_universe
        self.assertNotIn("AC_DERIVED", validate_campaign(self.c).codes())  # AGI 13 → CA 11
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["stats"]["attributes"]["AGI"] = 30
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        rep = validate_campaign(Campaign.open("sonda"))
        self.assertIn("AC_DERIVED", rep.codes())
        self.assertIn("CA 11 < 20", str(rep.errors))
        enforced = {u: get_universe(u).rules("attributes")["derived"]["ac"].get("enforced") for u in ("mushoku_tensei", "naruto")}
        self.assertEqual(enforced, {"mushoku_tensei": "new", "naruto": True})  # leva 287: o MT só na ficha nova

    def test_the_system_pays_the_feat_from_its_catalog(self):
        """DEV-20261208-SL-53 (klein T000172; autor 08/12, 'Job Change = 1 feito S'): o catálogo do SL era só o atributo da base,
        e o Job Change (classe, habilidades, título) não cabia; os pontos de nível do mesmo turno saíam lidos como atributo da
        recompensa. O catálogo é o do system.json#feat_payment; com nível, o ponto de recompensa é o que sobe em points.extra."""
        from engine.errors import Report
        from engine.sm_rules import check_rewards, reward_catalog
        cats = reward_catalog(self.c.universe.rules("rewards"))
        self.assertEqual(set(cats), {"atributo", "bencao_nova", "bencao_melhoria", "titulo", "item"})
        self.assertFalse(any(v.get("requires_patron") for v in cats.values()))  # quem paga é o Sistema
        pcf = "entities/characters/pc_jin.json"
        feat = {"type": "quest", "summary": "o Jin fecha a missão da classe", "feat": True, "feat_rank": "S"}

        def turn(category, ops, **extra):
            reward = {"category": category, "rank": "S", "item": "a classe Necromante", "uso_hoje": "extrai a sombra do chefe", **extra}
            return {"intent": {"type": "quest.complete"}, "state_changes": ops,
                    "events": [feat, {"type": "quest", "summary": "o Sistema dá a classe", "reward_of": "@0", "reward": reward}]}

        def codes(t):
            rep = Report()
            check_rewards(self.c, t, rep)
            return [e["code"] for e in rep.errors]
        level_points = [{"by": "rules", "op": "set", "file": pcf, "path": "stats.attributes.VIT", "value": 22, "reason": "sistema:VIT"},
                        {"by": "rules", "op": "set", "file": pcf, "path": "stats.points.unspent", "value": 0, "reason": "sistema:pontos"},
                        {"by": "rules", "op": "append", "file": pcf, "path": "abilities.techniques",
                         "value": {"name": "Extração de Sombras", "level": 1, "source": "sistema:@0"}, "reason": "sistema:classe"}]
        self.assertEqual(codes(turn("bencao_nova", level_points)), [])  # os 10 pontos do nível não são a recompensa
        extra = lambda n: [{"by": "rules", "op": "inc", "file": pcf, "path": "stats.points.extra", "value": n, "reason": "sistema:recompensa"}]  # noqa: E731
        why = {"attribute": "+2 VIT: a missão foi aguentar a horda"}
        self.assertIn("REWARD_ATTRIBUTE", codes(turn("atributo", extra(3), **why)))  # +3 passa do +2 do S
        self.assertEqual(codes(turn("atributo", extra(2), **why)), [])

    def test_the_weak_portal_closes_and_the_closed_one_owes_nothing(self):
        """DEV-20261216-SL-78 (klein T000237): 17 consequências de portais E e D da Associação ficaram devidas, com o lugar já
        fechado. O E/D da Associação que ninguém pega fecha no prazo; o C rompe e deve; o lugar que fecha apaga a dele."""
        from engine.opt_in import advance_place_clocks, drop_closed_consequences
        from engine.world import _advance

        def place(lid, rank, **extra):
            loc = {"id": lid, "name": lid, "kind": "portal", "rank_apparent": rank, "rights_owner": "associacao",
                   "clock": {"name": "ruptura", "segments": 1, "filled": 0, "cadence_days": 1, "next_tick_day": 1, "on_complete": "rompe"}, **extra}
            self.c.write_now(f"world/locations/{lid}.json", loc)
        place("loc_p_d", "D")
        place("loc_p_c", "C")
        place("loc_p_d_vendido", "D", rights_owner="fac_x")
        place("loc_p_fechado", "C", closed=True)
        ws = self.c.load_copy("agent_state/world.json", {"scheduled": []})
        ws["scheduled"] = [{"id": f"CONSEQ_{x}_1", "day": 1, "status": "due", "consequence_of": x} for x in ("loc_p_fechado", "loc_p_c")]
        self.c.write_now("agent_state/world.json", ws)
        c, owed = Campaign.open("sonda"), []
        advance_place_clocks(c, 1, [], [], [], owed, _advance)
        self.assertEqual({x["consequence_of"] for x in owed}, {"loc_p_c", "loc_p_d_vendido"})
        self.assertTrue(c.location("loc_p_d")["closed"])
        drop_closed_consequences(c)
        self.assertEqual({s["consequence_of"]: s["status"] for s in c.load("agent_state/world.json")["scheduled"]},
                         {"loc_p_fechado": "done", "loc_p_c": "due"})

    def _house(self, **staff):
        """A empresa do Jin, com a Do na direção e o teste dela num turno aplicado."""
        sheet = json.loads((self.c.root / "entities/characters/pc_jin.json").read_text(encoding="utf-8"))
        sheet["stats"]["hp"] = {"current": 12, "max": 12}
        do = {**sheet, "id": "npc_do", "kind": "npc", "profile": {**sheet["profile"], "name": "Do"}}
        do.pop("guild")
        for cid, ch in (("pc_jin", sheet), ("npc_do", do)):
            (self.c.root / f"entities/characters/{cid}.json").write_text(json.dumps(ch), encoding="utf-8")
        c = Campaign.open("sonda")
        money = c.load_copy(c.character_path("pc_jin"))
        money["money"]["copper"] = 10**10
        c.write_now(c.character_path("pc_jin"), money)
        who = {"npc": "npc_do", "role": "Diretora", "level": "direcao", "skill": "conhecimento", "test": "T000900:r1", "grade": "vantagem",
               "trait": "negocia sem levantar a voz", "salary_week": 700, "since": -9, "task": {"kind": "projeto", "id": "proj_x"}, **staff}
        c.write_now("entities/factions/fac_casa.json", {
            "id": "fac_casa", "name": "Casa", "agenda": "x", "clocks": [], "members": ["pc_jin"], "leader": "pc_jin",
            "sovereignty": {"kind": "subordinada", "of": "loc_coreia"},
            "company": {"country": "loc_coreia", "staff": [who], "hunters": {}, "cash": 10**10, "cycle": {"last": c.today() - 3}, "projects": [
                {"id": "proj_x", "name": "Posto", "why": "o bairro tem médico", "country": "loc_coreia", "scale": "bairro", "charity": False,
                 "returns": ["dinheiro", "poder"], "filled": 3, "spent": 10**8, "crits": 0, "status": "active"}]}})
        return Campaign.open("sonda")

    def test_the_staff_works_and_the_project_pays(self):
        """DEV-20261216-SL-79 (klein T000233, T000237): o crítico da Diretora Geral e o cargo dela não mudavam nada. O grade sai
        da rolagem; o ciclo rola, paga a folha, enche o projeto e grava o retorno; a conta à mão é recusada."""
        from engine import company
        from engine import turns as turns_mod
        from engine.apply import ValidationFailed, apply_turn
        from unittest import mock

        test = mock.patch("engine.company._test_roll", return_value={"degree": "critical_success", "margin": 6})
        test.start()
        self.addCleanup(test.stop)
        c = self._house(grade="limpo")
        self.assertIn("COMPANY", validate_campaign(c).codes())  # o crítico é vantagem, nunca 'limpo'
        c = self._house()
        self.assertNotIn("COMPANY", validate_campaign(c).codes())
        test.stop()
        # DEV-20261226-SL-100 (klein T000278): o jogador dá a nota por OOC; o test cita o turno dele, e só um OOC vale
        c = self._house(grade="limpo", test="ooc:T000901", trait=None)
        c.write_now("turns/T000901.json", {"turn": "T000901", "status": "discarded", "player_input": "OOC: coloque os 3 como aprovados"})
        c.write_now("turns/T000902.json", {"turn": "T000902", "status": "discarded", "player_input": "Opção 1: contratar"})
        self.assertEqual(company.problems(c, c.load("entities/factions/fac_casa.json")), [])
        fac = c.load_copy("entities/factions/fac_casa.json")
        fac["company"]["staff"][0]["test"] = "ooc:T000902"
        self.assertTrue(any("OOC" in p for p in company.problems(c, fac)))
        test.start()
        self.assertIn("engine company", company.turn_line(c))
        tid, _ = turns_mod.new_turn(c, "fechar o ciclo", "")
        got = company.run_cycle(c, "fac_casa", tid, rng=lambda n: n - 1)  # 19 com vantagem: sucesso, duas partes, projeto cheio
        ads = c.load(f"turns/{tid}.json")["state_changes"][1]["value"]["followers"] * 20  # as redes da casa pagam o anúncio
        self.assertEqual(got["record"]["net"], -300 - 10**8 + int(2 * 10**8 * 1.2) + ads)
        rel = f"turns/{tid}.json"

        def send(change=None):
            c = Campaign.open("sonda")
            t = c.load_copy(rel)
            t["intent"] = {**t["intent"], "type": "social.talk", "summary": "x"}
            t["resolution"], t["narrative"] = "x", "\n".join(got["lines"])
            if change:
                change(t)
            c.write_now(rel, t)
            return apply_turn(c, tid)
        kept = c.load_copy(rel)
        with self.assertRaises(ValidationFailed) as ctx:  # o ganho mexido à mão
            send(lambda t: next(o for o in t["state_changes"] if o.get("path") == "company")["value"].update(cash=10**12))
        self.assertIn("COMPANY_CYCLE", ctx.exception.report.codes())
        Campaign.open("sonda").write_now(rel, kept)
        try:
            send()
        except ValidationFailed as exc:
            self.fail(str(exc.report.errors))
        c = Campaign.open("sonda")
        self.assertEqual(c.faction("fac_casa")["company"]["projects"][0]["status"], "done")
        self.assertEqual(c.faction("fac_casa")["company"]["cash"], 10**10 + got["record"]["net"])  # a bolsa do PC não entra na conta
        self.assertEqual(c.character("pc_jin")["money"]["copper"], 10**10)
        self.assertEqual([x["id"] for x in company.open_leverage(c)], ["trunfo_proj_x"])
        self.assertEqual(company.cycles_due(c, c.faction("fac_casa")), 0)

    def test_the_house_works_without_orders(self):
        """DEV-20261216-SL-82 a SL-87 ('se eu tiver que ficar falando toda hora com eles isso não é delegar'): cada ofício rende
        todo ciclo sem tarefa, só com o dinheiro do caixa; as equipes tiram lotes do quadro; o caixa à mão é recusado."""
        from engine import company, house
        from engine import turns as turns_mod
        from engine.errors import EngineError, Report
        from unittest import mock

        test = mock.patch("engine.company._test_roll", return_value={"degree": "critical_success", "margin": 6})
        test.start()
        self.addCleanup(test.stop)
        c = self._house()
        sheet = c.load_copy(c.character_path("npc_do"))
        fac = c.load_copy("entities/factions/fac_casa.json")
        comp, boss = fac["company"], fac["company"]["staff"][0]
        comp["staff"] = []
        for job in house.ORDER:
            c.write_now(f"entities/characters/npc_{job}.json", {**sheet, "id": f"npc_{job}"})
            comp["staff"].append({**boss, "npc": f"npc_{job}", "job": job, "task": None})
        comp.update(hunters={"C": 12}, cash=10**12, projects=[], programs=[
            {"id": "prog_1", "name": "Cozinha", "type": "comida", "people": 30000, "country": "loc_coreia", "paid": 2, "status": "active"}])
        c.write_now("entities/factions/fac_casa.json", fac)
        c.write_now("world/fame.json", {"regions": {"loc_coreia": {"renome": 95, "reputacao": 78}}})
        c.write_now("world/board.json", {"portais_seul": [{"id": f"SEL1-{n}", "day": c.today() - 1, "category": "C"} for n in range(1, 7)]})
        c = Campaign.open("sonda")

        def plan(total, degree):
            seen = []

            def roll(key, who, skill, dc, mode, purpose):
                seen.append((who, dc, mode))
                return {"id": "r1", "total": total, "dc": 15, "degree": degree}
            return company.plan(c, "fac_casa", roll), seen
        got, seen = plan(20, "success")
        after = got["ops"][0]["value"]
        self.assertEqual([w for w, *_ in seen], [f"npc_{j}" for j in house.ORDER])
        self.assertEqual([dc.split(".")[1] for _, dc, _ in seen], ["dc"] + ["dc_led"] * 6)  # a direção que acerta ajuda o resto
        self.assertEqual(sum(o["file"] == "world/board.json" for o in got["ops"]), 4)  # duas equipes, dois portais cada
        self.assertEqual((after["training"], after["programs"][0]["paid"], len(after["offers"])), (1, 3, 1))
        self.assertTrue(after["kit"] and sum(after["hunters"].values()) > 12)
        self.assertTrue(any(o["file"] == company.LEVERAGE for o in got["ops"]))  # o terceiro ciclo pago do programa vira trunfo
        self.assertEqual(sum("🎲" in x for x in got["lines"]), 1)
        bad, _ = plan(1, "critical_failure")
        self.assertLess(sum(bad["ops"][0]["value"]["hunters"].values()), 12)
        self.assertFalse(any(o.get("path") == "money.copper" for o in bad["ops"]))  # erro da equipe nunca toca a bolsa

        comp["cash"] = 1
        c.write_now("entities/factions/fac_casa.json", fac)
        c = Campaign.open("sonda")
        broke, seen = plan(20, "success")
        self.assertEqual((seen, broke["ops"][0]["value"]["cash"]), ([], 1 + 20 * broke["ops"][1]["value"]["followers"]))
        tid, _ = turns_mod.new_turn(c, "pôr dinheiro na casa", "")
        with self.assertRaises(EngineError):
            house.run_move(c, {"fid": "fac_casa", "move": "depositar", "value": 10**15}, tid)
        house.run_move(c, {"fid": "fac_casa", "move": "depositar", "value": 5}, tid)
        turn = c.load_copy(f"turns/{tid}.json")
        self.assertEqual([o["value"] for o in turn["state_changes"]], [-5, 6])
        rep = Report()
        house.check(c, turn, rep)
        self.assertEqual(rep.codes(), [])
        turn["state_changes"][1]["value"] = 6000
        house.check(c, turn, rep)
        self.assertEqual(rep.codes(), ["HOUSE"])
        offer = {"id": "convite_1_1", "country": "loc_coreia", "day": 1, "kind": "patrocinio", "who": "um banco", "wants": "x", "pay": 9, "cycles": 5}
        comp["offers"] = [offer]
        c.write_now("entities/factions/fac_casa.json", fac)
        ops, _ = house.move_ops(Campaign.open("sonda"), {"fid": "fac_casa", "move": "aceitar", "value": "convite_1_1"})
        self.assertEqual([o["path"] for o in ops], ["company.offers", "company.sponsors"])

    def test_the_unprecedented_feat_moves_the_world(self):
        """DEV-20261216-SL-88 (klein T000244: o portal S fechado sozinho pagava como um vídeo viral): o marco sobe o mundo 40 e o
        país a 100, uma vez; o S fechado sem marco, a conta à mão e a reação esquecida são recusados."""
        from engine import fame
        from engine import turns as turns_mod
        from engine.errors import EngineError, Report

        c = self.c
        c.write_now("world/fame.json", {"regions": {"loc_coreia": {"renome": 90, "reputacao": 78, "epithets": ["o S"]},
                                                    "loc_mundo": {"renome": 50, "reputacao": 75, "epithets": []}}})
        c.write_now("world/locations/loc_portal_s.json", {"id": "loc_portal_s", "name": "x", "kind": "portal", "parent": "loc_coreia", "rank_real": "S"})
        c = Campaign.open("sonda")
        self.assertEqual([(fame.step_of(c, n) or {}).get("id") for n in (0, 15, 69, 70, 90)], [None, "conhecido", "famoso", "estrela", "lenda"])

        def codes(turn):
            rep = Report()
            fame.check(Campaign.open("sonda"), {"intent": {"type": "social.talk"}, **turn}, rep)
            return rep.codes()
        shut = {"op": "set", "file": "world/locations/loc_portal_s.json", "path": "closed", "value": True, "reason": "fechou"}
        self.assertEqual(codes({"state_changes": [shut]}), ["MARK_MISSING"])
        self.assertEqual(codes({"state_changes": [{**shut, "reason": "sem_marco:a Associação e cinco S"}]}), [])
        tid, _ = turns_mod.new_turn(c, "sair do portal", "")
        fame.run_mark(c, "s_sozinho", "loc_portal_s", "entrou só e saiu com o portal fechado atrás dele", None, tid)
        turn = c.load_copy(f"turns/{tid}.json")
        regions = {o["path"]: o["value"]["renome"] for o in turn["state_changes"] if str(o.get("path")).startswith("regions.")}
        self.assertEqual(next(o for o in turn["state_changes"] if o["file"] == "world/economy.json")["value"]["countries"]["loc_coreia"]["mood"], "alta")
        self.assertEqual(regions, {"regions.loc_mundo": 90, "regions.loc_coreia": 100})
        self.assertEqual(codes({**turn, "state_changes": [*turn["state_changes"], shut]}), [])
        next(o for o in turn["state_changes"] if o.get("path") == "regions.loc_mundo")["value"]["renome"] = 100
        self.assertEqual(codes(turn), ["MARK"])
        c.write_now("world/fame.json", {"regions": {}, "marks": [{"id": "s_sozinho"}]})
        with self.assertRaises(EngineError):
            fame.run_mark(c, "s_sozinho", "loc_portal_s", "entrou só e saiu com outro portal fechado", None, turns_mod.new_turn(c, "x", "")[0])
        ws = c.load_copy("agent_state/world.json", {})
        ws["scheduled"] = [{"id": "MARCO_s_sozinho_1", "day": c.today() - 2, "status": "due", "description": "x"}]
        c.write_now("agent_state/world.json", ws)
        self.assertEqual(codes({}), ["MARK_ECHO"])
        self.assertEqual(codes({"events": [{"fulfills": "MARCO_s_sozinho_1"}]}), [])

    def test_portals_differ_and_the_lot_has_its_price(self):
        """Autor, 2026-12-16 (klein): 'toda dungeon tem o mesmo drop', 'não vejo os cristais', o medo do Mestre encarecer o
        lote, e 'ele me prende aos bairros'. O tipo e o preço saem da semente, o saque do engine, e o país inteiro é listado."""
        from engine import portals
        from engine import turns as turns_mod
        from engine.errors import EngineError, Report

        c, lots = self.c, [f"SEL{d}-{n}" for d in range(30) for n in range(30)]
        table, gross = portals.rules(c)["kinds"]["table"], {}
        for k in table:
            gross[k["id"]] = portals.expected(c, "A", k)
            self.assertGreater(gross[k["id"]] * 0.6, 10**10, k["id"])  # nem o pior tipo, sem guilda, dá prejuízo no mínimo
        self.assertEqual(len({portals.kind_of(c, x)["id"] for x in lots}), len(table))
        paid = [portals.price(c, x, "A") for x in lots]
        self.assertLessEqual(max(p for p, _ in paid), 15 * 10**9)  # o rival nunca passa de metade do saque do rank
        self.assertLess(sum(r for _, r in paid) / len(paid), 0.1)
        lid = "loc_portal_sel1_1"
        c.write_now(f"world/locations/{lid}.json", {"id": lid, "name": "x", "kind": "portal", "parent": "loc_seul_gwanak", "rank_apparent": "A",
                                                    "rank_real": "A", "rights_owner": "pc_jin", "population": 50})
        self.assertNotIn("population_floor", str(validate_campaign(Campaign.open("sonda")).errors))  # a população do portal é de monstro
        want, rep = portals.price(c, "SEL1-1", "A")[0], Report()
        portals.check(c, {"state_changes": [{"op": "inc", "path": "money.copper", "value": -want - 1, "reason": "leilao:SEL1-1"},
                                            {"op": "inc", "path": "money.copper", "value": 5, "reason": "venda_cristal:T1 (SEL1-1)"}]}, rep)
        self.assertEqual(set(rep.codes()), {"AUCTION_PRICE", "HAUL_BY_HAND"})
        tid, _ = turns_mod.new_turn(c, "minerar", "")
        got = portals.haul(c, [lid], tid, rng=lambda n: 5)  # veio 49, sem 10 natural
        self.assertTrue(all(mark in got["lines"][1] for mark in ("🪨", "💎", "🦴")), got["lines"])
        kind = portals.kind_of(c, "SEL1-1")
        stones = (round(50 * kind["population"]) + 10) * 5 * 10**8
        self.assertEqual(got["net"], round((stones * (1 + kind["material"] / 5) + round(49 * kind["crystals"]) * 10**8) * 0.6))
        rep = Report()
        portals.check(c, {"narrative": "vendeu tudo", "state_changes": c.load(f"turns/{tid}.json")["state_changes"]}, rep)
        self.assertEqual(rep.codes(), ["HAUL_UNSHOWN"])
        c.write_now(f"world/locations/{lid}.json", {**c.location(lid), "hauled": True})
        with self.assertRaises(EngineError):
            portals.haul(c, [lid], tid)
        # DEV-20261226-SL-103 (klein T000284): o turn reset tira o saque e deixa os dados; o haul de novo lê o veio que já saiu
        c.write_now(f"world/locations/{lid}.json", {k: v for k, v in c.location(lid).items() if k != "hauled"})
        data = c.load_copy(f"turns/{tid}.json")
        data["state_changes"] = [o for o in data["state_changes"] if not str(o.get("reason")).startswith("saque:")]
        c.write_now(f"turns/{tid}.json", data)
        again = portals.haul(c, [lid], tid, rng=lambda n: 9)  # outro dado mudaria a conta
        self.assertEqual((again["net"], len(c.load(f"turns/{tid}.json")["rolls"])), (got["net"], len(data["rolls"])))

    def test_distance_does_not_bar_the_player(self):
        """A AGI acima de 40 dá número (a klein, AGI 193, viajava como quem tem 40), e o quadro lista o país e o mundo."""
        from engine import portals

        sheet = self.c.load_copy(self.c.character_path("pc_jin"))
        sheet["stats"]["attributes"]["AGI"] = 133
        self.c.write_now(self.c.character_path("pc_jin"), sheet)
        c = Campaign.open("sonda")
        self.assertEqual(R.speed_mult(c.universe, c.character("pc_jin"))[0], 515)
        self.assertIn("m/s", R.speed(c.universe, c.character("pc_jin")))
        opt_in.daily_tables(c, c.today() - 1, c.today(), [])
        text = opt_in.board_text(c)
        self.assertRegex(text, r"COR\d+-\d+ \(\w.*o PC chega em \d+ s")
        self.assertIn("distância nunca barra", text)
        self.assertRegex(portals.abroad(c, "loc_brasil"), r"o PC chega em 85 min|o PC chega em 1,4 h")

    def test_the_group_owns_lists_and_the_economy_moves_it(self):
        """Autor, 2026-12-16 ('guildas que são empresas… IPO', 'investidores', 'economia macro', 'expandir minha empresa para além
        da guilda'): a mesma ficha para o PC e os rivais, o preço pela fatia, a frente com alavanca, e o rival que nunca tira dele."""
        from engine import company, group
        from engine import turns as turns_mod
        from engine.errors import EngineError, Report

        c, fid = self._house(), "fac_casa"
        rel = c.character_path("pc_jin")
        sheet = c.load_copy(rel)
        sheet["money"]["copper"] = 10**12
        c.write_now(rel, sheet)
        rival = {**c.load_copy(f"entities/factions/{fid}.json"), "id": "fac_rival", "name": "Rival", "leader": None, "members": []}
        rival.pop("company")
        c.write_now("entities/factions/fac_rival.json", rival)
        c = Campaign.open("sonda")

        def move(name, **args):
            """Um negócio inteiro: o comando, a conferência do apply e as operações na ficha."""
            tid, _ = turns_mod.new_turn(c, name, "")
            try:
                group.run(c, name, args, tid)
                turn, rep = c.load_copy(f"turns/{tid}.json"), Report()
                group.check(c, turn, rep)
                docs = {}
                for o in turn["state_changes"]:
                    if o["op"] == "create":
                        docs[o["file"]] = o["value"]
                    else:
                        docs[o["file"]] = ops_mod.apply_op(docs.get(o["file"]) or c.load_copy(o["file"]), o)[0]
                if not rep.errors:
                    for f, doc in docs.items():
                        c.write_now(f, doc)
                return rep.codes()
            finally:
                turns_mod.discard_turn(c, tid)

        country = c.faction(fid)["company"]["country"]
        self.assertEqual(move("abrir", fid="fac_rival", size="grande", country=country), [])
        # a fatia inteira paga o prêmio: aos poucos custa o mesmo
        self.assertEqual(group.stake_cost(10**9, 0, 20, 0.6) + group.stake_cost(10**9, 20, 51, 0.6), group.stake_cost(10**9, 0, 51, 0.6))
        before = c.load(rel)["money"]["copper"]
        self.assertEqual(move("comprar", fid="fac_rival", pct=20), [])
        self.assertEqual(before - c.load(rel)["money"]["copper"], 112 * 10**9)
        self.assertEqual([x["id"] for x in company.open_leverage(c)], ["trunfo_conselho_fac_rival"])
        # o dono com nome só vende por decisão dele, e a empresa pequena não vai à bolsa
        doc = c.load_copy("entities/factions/fac_rival.json")
        doc["capital"]["owners"] = {"pc_jin": 20, "npc_do": 80}
        c.write_now("entities/factions/fac_rival.json", doc)
        self.assertEqual(move("comprar", fid="fac_rival", pct=40, seller="npc_do"), ["GROUP_DECISION"])
        self.assertEqual(move("abrir", fid=fid), [])
        with self.assertRaises(EngineError):
            move("ipo", fid=fid, pct=30)
        # a frente abre, entra no valor e muda o resto da casa
        self.assertEqual(move("frente", fid=fid, kind="construtora", amount=50 * 10**9), [])
        self.assertEqual(group.levers(c.faction(fid), group.cfg(c)), {"project_cost": 0.8})
        self.assertEqual(move("ipo", fid=fid, pct=30), [])
        self.assertEqual(c.faction(fid)["capital"]["owners"], {"pc_jin": 70, "publico": 30})
        # a economia só muda com causa gravada, passa sozinha, e nunca por mão
        with self.assertRaises(EngineError):
            move("economia", fid=country, mood="crise", cause="E999999")
        c.write_now("world/economy.json", {"countries": {country: {"mood": "crise", "since": c.today(), "cause": "F0001"}}})
        self.assertEqual((group.mood_of(c, country), group.mood_of(c, country, c.today() + 12)), ("crise", "estavel"))
        rep = Report()
        group.check(c, {"state_changes": [{"op": "set", "file": "entities/factions/fac_rival.json", "path": "capital.value", "value": 1}]}, rep)
        self.assertEqual(rep.codes(), ["GROUP_HAND"])
        # o ciclo: 14 rodadas de rival, e a casa do PC nunca perde dono, gente nem lote por elas
        books = company._Books(c, fid, c.faction(fid))
        owners = dict(books.capital[fid]["owners"])
        for day in range(3, 45, 3):
            group.cycle(books, day)
        self.assertEqual(books.capital[fid]["owners"], owners)
        self.assertGreater(books.purse, 0)  # 20% do rival rendem
        rows = [f for x in c.universe.rules("company")["group"]["rivals"]["table"] for f in x["faces"]]
        self.assertEqual(sorted(rows), [1, 2, 3, 4, 5, 6])

    def test_the_guild_is_worth_its_people_and_they_change_house(self):
        """DEV-20261216-SL-81: o valor das guildas era um número por porte. Vale a gente que tem; o passe paga o que a pessoa vale e
        pede a decisão dela; o rival troca gente com rival, e nunca com a casa do PC."""
        from engine import company, group
        from engine import turns as turns_mod
        from engine.errors import EngineError, Report

        c = self._house()
        rule = c.universe.rules("company")["group"]
        sheet = c.load_copy(c.character_path("npc_do"))
        for who, rank in (("npc_mestre", "S"), ("npc_alvo", "B"), ("npc_livre", "C")):
            c.write_now(f"entities/characters/{who}.json", {**sheet, "id": who, "guild": {"rank": rank}})
        base = {"kind": "guilda", "sovereignty": "subject"}
        old = {"value": 5 * 10**11, "listed": True, "country": "loc_coreia", "owners": {"npc_mestre": 35, "socios": 20, "publico": 45}}
        c.write_now("entities/factions/fac_a.json", {**base, "id": "fac_a", "name": "A", "canon_ref": "org_guilda_cacadores", "leader": "npc_mestre",
                                                     "members": ["npc_mestre", "npc_alvo"], "capital": old})
        c.write_now("entities/factions/fac_b.json", {**base, "id": "fac_b", "name": "B", "canon_ref": "org_guilda_tigre_branco", "leader": None,
                                                     "members": []})
        pc = c.load_copy(c.character_path("pc_jin"))
        pc["money"]["copper"], pc["guild"] = 10**13, {"rank": "S"}
        c.write_now(c.character_path("pc_jin"), pc)
        c = Campaign.open("sonda")
        self.assertEqual(group.deal(c, "abrir", {"fid": "fac_b"}).ops[0]["value"]["value"], 22 * 10**11)  # o quadro da obra dispensa o porte
        self.assertGreaterEqual(group.deal(c, "abrir", {"fid": "fac_casa"}).ops[0]["value"]["value"], 10**12)  # o PC rank S é gente dela
        with self.assertRaises(EngineError):
            group.deal(c, "passe", {"fid": "fac_casa", "hunter": "npc_mestre"})  # o mestre não tem passe
        free = group.deal(c, "passe", {"fid": "fac_casa", "hunter": "npc_livre", "amount": 7})
        self.assertEqual((free.ops[0]["value"], free.asks), (-7, ["npc_livre"]))

        tid, _ = turns_mod.new_turn(c, "chamar o caçador da guilda rival", "")
        group.run(c, "passe", {"fid": "fac_casa", "hunter": "npc_alvo", "amount": 10**9}, tid)
        turn, rep = c.load_copy(f"turns/{tid}.json"), Report()
        group.check(c, turn, rep)
        self.assertEqual(rep.codes(), ["GROUP_DECISION"])
        ops = {(o["file"].split("/")[-1], o["path"]): o["value"] for o in turn["state_changes"]}
        self.assertEqual(ops[("pc_jin.json", "money.copper")], -(5 * 10**9 + 10**9))
        self.assertEqual((ops[("fac_a.json", "members")], ops[("fac_casa.json", "members")]), (["npc_mestre"], "npc_alvo"))
        self.assertEqual(ops[("fac_a.json", "capital")]["roster"]["B"], rule["people"]["rosters"]["org_guilda_cacadores"]["roster"]["B"] - 1)

        b_fac = c.load_copy("entities/factions/fac_b.json")
        b_fac["capital"] = group.deal(c, "abrir", {"fid": "fac_b"}).ops[0]["value"]
        c.write_now("entities/factions/fac_b.json", b_fac)
        c = Campaign.open("sonda")
        books = company._Books(c, "fac_casa", c.faction("fac_casa"))
        group.cycle(books, 3)
        self.assertGreater(books.capital["fac_a"]["value"], 3 * 10**12)  # a ficha velha, pelo porte, passa a valer a gente
        for day in range(6, 120, 3):
            group.cycle(books, day)
        crew = [sum(books.capital[k]["roster"].values()) for k in ("fac_a", "fac_b")]
        self.assertNotEqual(crew, [77, 61])  # contratam, perdem e trocam gente, sem o PC mexer em nada
        self.assertEqual([books.capital[k]["roster"]["S"] for k in ("fac_a", "fac_b")], [2, 1])  # e nunca um S pela tabela
        self.assertEqual(len([k for k, v in books.capital.items() if v["country"] == "loc_coreia"]), 7)  # as seis da obra e a casa
        self.assertIn("grandes juntas", group.text(c))

    def test_the_government_has_a_life_of_its_own(self):
        """Autor 2026-12-17 ('eles respondem ao Estado, Governo Local'): na klein a Associação era soberana, sem líder, e parada em
        229 turnos. Os três andam no tick, a lei só vale depois da votação, e o PC pesa nela uma vez por meio."""
        from unittest import mock

        from engine import civic, firm
        from engine.errors import EngineError, Report

        c = self._house(task=None, job="marketing")
        c.write_now("world/fame.json", {"regions": {"loc_coreia": {"renome": 80, "reputacao": 78}}})
        c.write_now("entities/factions/fac_assoc.json", {"id": "fac_assoc", "canon_ref": "org_associacao", "name": "Associação", "kind": "institucional",
                                                         "sovereignty": {"kind": "soberana", "justification": "órgão"}, "agenda": "x", "members": [], "clocks": [],
                                                         "jurisdiction": {"lei_em": ["loc_coreia"], "meios_fora": "acordos"}})
        purse = {"op": "inc", "file": c.character_path(c.meta["player_character"]), "path": "money.copper"}
        c.write_now("turns/T900000.json", {"turn": "T900000", "status": "applied", "state_changes": [
            {**purse, "value": -1000, "reason": "leilao:SEL1-1 (x)"}, {**purse, "value": 900, "reason": "saque:loc_x (pedras 1, imposto 10%)"}]})
        c = Campaign.open("sonda")
        self.assertEqual(civic.paid(c, "")[0], {"loc_coreia": 1100})  # o lote e o imposto dele, won por won
        base, ws, day = civic.tax(c, "guild"), {"scheduled": []}, c.today()
        for n in range(8):
            events, report = [], []
            civic.tick(c, day + 3 * n, ws, events, report)
            self.assertTrue(events and "Estado" in events[0]["summary"])
        data, fac = c.load_copy(civic.FILE), c.faction("fac_assoc")
        self.assertEqual((fac["sovereignty"]["kind"], fac["sovereignty"]["of"], data["next"]), ("subordinada", "loc_coreia", day + 24))
        self.assertGreater(len({x["move"] for x in data["countries"]["loc_coreia"]["last"]}), 3)
        self.assertEqual(civic.tick(c, day + 22, ws, events, report), [])  # antes do dia, nada

        rec, kind = data["countries"]["loc_coreia"], next(k for k in civic.rules(c)["bills"]["kinds"] if k["id"] == "imposto_menor")
        rec.update(laws={}, bill={**kind, "day": day, "vote_day": data["next"], "stances": []})
        c.write_now(civic.FILE, data)
        c = Campaign.open("sonda")
        self.assertEqual(civic.tax(c, "guild"), base)  # em votação não vale
        say = {"move": "apoiar", "value": "loc_coreia", "text": "falou a favor na porta do Congresso"}
        ops, _ = civic.move_ops(c, say, [])
        self.assertEqual(ops[0]["value"]["weight"], 20)
        with self.assertRaises(EngineError):
            civic.move_ops(c, {**say, "test": "r1"}, [{"id": "r1", "degree": "success"}])  # sem perícia não é conversa
        for turn, ok in (({"civic_moves": [say], "state_changes": ops}, True), ({"state_changes": ops}, False),
                         ({"state_changes": [{"op": "set", "file": civic.FILE, "path": "next", "value": 1}]}, False)):
            rep = Report()
            civic.check(c, turn, rep)
            self.assertEqual(rep.ok, ok, turn)
        rec["bill"]["stances"] = [ops[0]["value"], {**ops[0]["value"], "by": "trunfo", "weight": 100}]
        self.assertEqual(civic.chance(rec, civic.rules(c)), 100)
        c.stage(civic.FILE, data)
        with self.assertRaises(EngineError):
            civic.move_ops(c, say, [])  # a palavra já pesou
        report = []
        civic.tick(c, data["next"], ws, [], report)
        self.assertTrue(any("passou e já vale" in x for x in report))
        self.assertAlmostEqual(civic.tax(c, "guild"), base - 0.02)

        data["countries"]["loc_coreia"]["laws"] = {"works": {"delta": -0.1, "text": "x", "since": 1}}
        data["offers"] = [{"id": "gov_loc_coreia_estado_1", "country": "loc_coreia", "office": "estado", "scale": "pais", "text": "contrato", "day": day}]
        c.stage(civic.FILE, data)
        self.assertAlmostEqual(firm.law_cost(c, "loc_coreia"), 0.9)
        ops, _ = civic.move_ops(c, {"move": "aceitar", "value": "gov_loc_coreia_estado_1"}, [])
        self.assertEqual(ops[-1]["value"]["leverage"][0]["became"]["kind"], "contrato")  # paga pelo ciclo da casa, como o trunfo
        with mock.patch.object(type(c.universe), "optional_rules", return_value={}):  # o universo sem a regra não tem governo
            self.assertEqual((civic.tick(c, 999, ws, [], []), civic.lever(c, "loc_coreia", "works"), civic.turn_line(c)), ([], 0, None))

    def test_the_coalition_gathers_itself(self):
        """Autor 2026-12-17 ('Jeju é tudo ele que faz, a articulação com as guildas, as guildas chamando outros S'; 'o Kamish foram 5 que
        sobraram'): o Mestre dizia que um portal S pede cinco S. Pede 16, cada um decide, um puxa o outro, e o dado do engine fecha."""
        from unittest import mock

        from engine import civic, coalition, fame
        from engine.errors import EngineError, Report

        c = self._house(task=None, job="marketing")
        rule, today = coalition.rules(c), c.today()
        self.assertEqual((rule["portal"]["need"], c.universe.rules("world")["recurring"][0]["every"]), (16, "1d11+9"))
        c.write_now("world/fame.json", {"regions": {"loc_coreia": {"renome": 80}, "loc_mundo": {"renome": 60}}})
        c.write_now("entities/characters/npc_ma.json", {"id": "npc_ma", "kind": "npc", "name": "Ma", "canon_ref": "char_ma_dongwook", "status": "alive",
                                                        "location": "loc_seul", "stats": {"hp": {"current": 300, "max": 300}}})
        c = Campaign.open("sonda")
        ws = {"scheduled": [{"id": "SCH_s_coreia_1", "day": today, "status": "done", "recurring": "s_coreia"},
                            {"id": "SCH_s_mundo_1", "day": today, "status": "done", "recurring": "s_mundo"},
                            {"id": "SCHJ", "day": today + 3, "status": "pending", "canon_queue": "fila_01_quarta_operacao_jeju"}]}
        low = mock.patch("engine.coalition.seeded", lambda *a: lambda n: n if "world-gate" in a else 1)  # tudo no 1: todos aceitam e a raide vence
        with low:
            events, report = [], []
            news = coalition.tick(c, today, ws, events, report)
            self.assertEqual(len(news), 3)  # o S da Coreia, o de fora e a lista de Jeju são notícia do mundo
            raid = coalition.state(c)["raids"]["SCH_s_coreia_1"]
            self.assertEqual((len(raid["yes"]), raid["abroad"]), (3, []))
            self.assertTrue(any("chamado por Choi Jong-in" in x for x in report))
            coalition.tick(c, today + 2, ws, events, report)
            self.assertTrue({"COALIZAO_SCH_s_coreia_1_convite", "COALIZAO_SCH_s_mundo_1_socorro"} <= {s["id"] for s in ws["scheduled"]})
            self.assertEqual(coalition.tick(c, today + 2, ws, events, report), [])  # o mesmo dia não roda duas vezes
            coalition.tick(c, today + 6, ws, events, report)
        data = coalition.state(c)
        self.assertEqual([r["status"] for r in data["raids"].values()], ["fechada"] * 3)
        self.assertEqual(coalition.ended(c, "loc_coreia"), [("SCH_s_coreia_1", "closed"), ("SCHJ", "closed")])
        self.assertTrue(any(s["id"].endswith("_vespera") for s in ws["scheduled"]))  # ninguém parte sem o PC saber na véspera

        raid = {**coalition._blank("o portal S", today, 16, kind="portal", loc="loc_x"), "yes": ["char_ma_dongwook", "char_cha_haein"]}
        data.update(people={}, raids={"SCH_s_coreia_2": raid, "SCHJ": {**raid, "kind": "fila", "leaves": today + 30}})
        rolls = iter([100, 1, 100])  # perdeu; o Ma morre; a Cha volta
        coalition._resolve(c, data, raid, today, lambda n: next(rolls), 0, [])
        self.assertEqual((raid["status"], raid["dead"], c.character("npc_ma")["status"]), ("rompida", ["Ma Dong-wook"], "dead"))
        self.assertEqual(data["raids"]["SCHJ"]["yes"], ["char_cha_haein"])  # o morto sai da lista de Jeju
        self.assertEqual(coalition.odds(c, {**raid, "need": 2}), 65)

        # o PC: entra, convence uma vez, e ninguém mexe à mão
        raid.update(status="aberta", yes=[], no={}, dead=[])
        c.stage(coalition.FILE, data)
        talk = {"raid": "SCH_s_coreia_2", "move": "convencer", "who": "char_cha_haein", "text": "eu fico na frente dela", "test": "r1"}
        ops, _ = coalition.move_ops(c, talk, [{"id": "r1", "skill": "persuasao", "degree": "success"}])
        self.assertEqual(ops[0]["value"], {"char_cha_haein": 30})
        with self.assertRaises(EngineError):
            coalition.move_ops(c, talk, [])
        go = {"raid": "SCH_s_coreia_2", "move": "entrar"}
        for turn, ok in (({"coalition_moves": [go], "state_changes": coalition.move_ops(c, go, [])[0]}, True),
                         ({"state_changes": coalition.move_ops(c, go, [])[0]}, False)):
            rep = Report()
            coalition.check(c, turn, rep)
            self.assertEqual(rep.ok, ok)
        c.stage("entities/characters/tropa_x.json", {"id": "tropa_x", "kind": "npc", "name": "Tropa", "monster": {"guild_rank": "S"},
                                                     "troop": {"owner": c.meta["player_character"], "reserve": 5}})
        ops, _ = coalition.move_ops(c, {**go, "move": "mandar", "who": "tropa_x"}, [])
        self.assertEqual(ops[0]["value"][0]["force"], 5)
        with self.assertRaises(EngineError):
            coalition.move_ops(c, {**go, "move": "mandar", "who": "npc_ma"}, [])  # não é dele
        raid.update(pc=True, leaves=today)
        self.assertEqual(coalition._day(c, data, raid, "SCH_s_coreia_2", today, ws, {}, [], []), "a raide parte hoje")
        self.assertEqual(raid["status"], "na mesa")  # com ele, quem rola é a mesa

        # o título: só depois do feito, três países, um deles dele
        c.discard()
        c.write_now("world/fame.json", {"regions": {"loc_coreia": {"renome": 80}}, "marks": [{"id": "s_sozinho", "day": today, "where": "loc_coreia"}]})
        c = Campaign.open("sonda")
        with low:
            for n in range(8):
                coalition.tick(c, today + n, {"scheduled": []}, [], [])
        title = coalition.state(c)["title"]
        self.assertEqual((len(title["yes"]), title["yes"][0], title["since"]), (3, "loc_coreia", today + 5))
        self.assertTrue(coalition.has_title(c))
        for who, ok in (("loc_coreia", True), ("loc_china", False)):  # a Associação diz não ao ministro onde tem autonomia
            move = next(m for m in civic.rules(c)["moves"]["associacao"] if m["id"] == "recusa")
            free = civic.rules(c)["offices"]["associacao"]["autonomy"]
            self.assertEqual(civic._holds(move["when"], {"pressed": 1, "autonomy": free.get(who, free["default"])}), ok)

        # fechar outro portal S também é marco, e cada portal paga uma vez
        c.discard()
        c.write_now("world/locations/loc_portal_s2.json", {"id": "loc_portal_s2", "name": "S2", "kind": "portal", "parent": "loc_seul", "rank_real": "S"})
        c = Campaign.open("sonda")
        shut = {"op": "set", "file": "world/locations/loc_portal_s2.json", "path": "closed", "value": True, "reason": "fechou"}
        rep = Report()
        fame.check(c, {"state_changes": [shut]}, rep)
        self.assertIn("MARK_MISSING", [e["code"] for e in rep.errors])
        again = {"id": "s_de_novo", "place": "loc_portal_s2", "why": "entrou só e fechou mais um portal S"}
        ops, _ = fame.mark_ops(c, again)
        self.assertEqual(next(o for o in ops if o["path"] == "regions.loc_mundo")["value"]["renome"], 20)
        c.write_now("world/fame.json", {"regions": {}, "marks": [{"id": "s_de_novo@loc_portal_s2", "where": "loc_portal_s2"}]})
        with self.assertRaises(EngineError):
            fame.mark_ops(Campaign.open("sonda"), again)
        # DEV-20261226-SL-102 (klein T000284): dois portais S no mesmo turno pagam um marco cada, um sobre o outro
        from engine import turns as turns_mod
        c.write_now("world/fame.json", {"regions": {}, "marks": []})
        for lid in ("loc_portal_s2", "loc_portal_s3"):
            c.write_now(f"world/locations/{lid}.json", {"id": lid, "name": lid, "kind": "portal", "parent": "loc_seul", "rank_real": "S"})
        c = Campaign.open("sonda")
        tid = turns_mod.new_turn(c, "as sombras fecham dois", "")[0]
        for lid in ("loc_portal_s2", "loc_portal_s3"):
            fame.run_mark(c, "s_de_novo", lid, "entrou só e fechou mais um portal S", None, tid)
        with self.assertRaises(EngineError):
            fame.run_mark(c, "s_de_novo", "loc_portal_s3", "entrou só e fechou mais um portal S", None, tid)
        turn = c.load(f"turns/{tid}.json")
        last = {o["path"]: o["value"] for o in turn["state_changes"] if o.get("file") == "world/fame.json"}
        self.assertEqual((last["regions.loc_mundo"]["renome"], [m["id"] for m in last["marks"]]),
                         (40, ["s_de_novo@loc_portal_s2", "s_de_novo@loc_portal_s3"]))
        rep = Report()
        fame.check(c, {**turn, "state_changes": [*turn["state_changes"], *({**shut, "file": f"world/locations/{x}.json"}
                                                                            for x in ("loc_portal_s2", "loc_portal_s3"))]}, rep)
        self.assertEqual([e["code"] for e in rep.errors], [])
        with mock.patch.object(type(c.universe), "optional_rules", return_value={}):
            self.assertEqual((coalition.tick(c, 999, ws, [], []), coalition.turn_line(c)), ([], None))

    def test_the_house_has_a_life_of_its_own(self):
        """Autor 2026-12-17 ('a fama da empresa e do Klein é a mesma? Viu onde que o sistema é raso?'): a campanha da casa subia o
        renome do PC. Cada empresa tem nome, seguidores e caixa; um quarto passa entre a casa e o dono, sem eco."""
        from unittest import mock

        from engine import company, firm, house
        from engine import turns as turns_mod
        from engine.errors import EngineError, Report

        test = mock.patch("engine.company._test_roll", return_value={"degree": "critical_success", "margin": 6})
        test.start()
        self.addCleanup(test.stop)
        c = self._house(task=None, job="marketing")
        c.write_now("world/fame.json", {"followers": 49000, "regions": {"loc_coreia": {"renome": 60, "reputacao": 78}}})
        c = Campaign.open("sonda")

        def plan(degree, c=c):
            return company.plan(c, "fac_casa", lambda *_: {"id": "r1", "total": 20, "dc": 15, "degree": degree})
        got = plan("critical_success")
        ops = {(o["file"].split("/")[-1], o.get("path")): o["value"] for o in got["ops"]}
        pub = ops[("fac_casa.json", "public")]
        self.assertGreaterEqual(pub["fame"]["loc_coreia"]["renome"], 30 + 8)  # metade do nome dele, e a campanha que viralizou
        self.assertIn(ops[("fame.json", "regions.loc_coreia")]["renome"], (62, 63))  # ao PC, um quarto
        self.assertGreater(pub["followers"], 0)
        self.assertGreater(ops[("fame.json", "followers")], 49000)
        self.assertEqual(sum(k.endswith(".json") and p == "public" for k, p in ops), 1)  # as da obra nascem inteiras, com a ficha
        born = [o["value"] for o in got["ops"] if o["op"] == "create" and "factions" in o["file"]]
        self.assertEqual((len(born), all(x["public"]["followers"] > 0 and x["capital"]["roster"] for x in born)), (6, True))
        self.assertTrue(any(k["item"]["about"] == ["fac_casa"] for k in got["news"]))
        self.assertTrue(any("🏆" in x for x in got["lines"]))
        self.assertNotIn("reputação -", " ".join(plan("critical_failure")["lines"]))  # post ruim não vira polêmica por enquanto

        fac = c.load_copy("entities/factions/fac_casa.json")  # o eco: o que a casa deu ao dono não volta para ela
        fac["public"] = pub
        c.write_now("entities/factions/fac_casa.json", fac)
        c.write_now("world/fame.json", {"regions": {"loc_coreia": ops[("fame.json", "regions.loc_coreia")]}})
        c = Campaign.open("sonda")
        books = company._Books(c, "fac_casa", c.faction("fac_casa"))
        firm.sync(books)
        self.assertEqual(books.pub["fame"], pub["fame"])
        books.regions["loc_coreia"]["renome"] += 8
        books.fame.clear()
        firm.sync(books)
        self.assertEqual(books.pub["fame"]["loc_coreia"]["renome"], pub["fame"]["loc_coreia"]["renome"] + 2)

        c.write_now("world/leverage.json", {"leverage": [{"id": "t1", "scale": "pais", "country": "loc_coreia", "gives": "o ministério move uma lei",
                                                          "source": "x", "since": 0, "status": "open"}]})
        c = Campaign.open("sonda")
        tid, _ = turns_mod.new_turn(c, "cobrar a lei", "")
        with self.assertRaises(EngineError):
            house.run_move(c, {"fid": "fac_casa", "move": "trunfo", "value": "t1", "type": "milagre", "text": "uma coisa que passou a valer"}, tid)
        house.run_move(c, {"fid": "fac_casa", "move": "trunfo", "value": "t1", "type": "lei", "text": "o seguro do caçador E passa a ser lei"}, tid)
        turn, rep = c.load_copy(f"turns/{tid}.json"), Report()
        house.check(c, turn, rep)
        self.assertEqual(rep.codes(), [])
        lev = c.load_copy("world/leverage.json")
        lev["leverage"][0].update(status="spent")
        before = {"world/leverage.json": c.load_copy("world/leverage.json")}
        c.write_now("world/leverage.json", lev)
        c = Campaign.open("sonda")
        rep = Report()
        company.check_sheets(c, {"state_changes": [], "facts": ["x"]}, rep, before)
        self.assertEqual(rep.codes(), ["LEVERAGE_BECAME"])  # gasto sem virar nada
        lev["leverage"][0]["became"] = turn["state_changes"][1]["value"]
        c.write_now("world/leverage.json", lev)
        c = Campaign.open("sonda")
        self.assertEqual((firm.law_cost(c, "loc_coreia"), firm.law_cost(c, "loc_mundo")), (0.75, 1.0))
        self.assertIn("seguro do caçador", company.text(c))

    def test_the_lot_the_night_left_never_breaks(self):
        """Autor 2026-12-17 ('A Associação fecha no 6º dia'): só o lote da ordem da noite; o que o PC comprou à mão rompe no 7º."""
        from engine import opt_in

        def lot(**kw):
            self.c.write_now("world/locations/loc_portal_n.json", {
                "id": "loc_portal_n", "name": "Portal N", "kind": "portal", "parent": "loc_coreia", "rank_real": "A", "rights_owner": "pc_jin", "closed": False,
                "clock": {"name": "ruptura", "segments": 7, "filled": 0, "cadence_days": 1, "next_tick_day": 1, "on_complete": "rompe"}, **kw})
            c, due = Campaign.open("sonda"), []
            opt_in.advance_place_clocks(c, 8, [], [], [], due, _steps)
            return c.load("world/locations/loc_portal_n.json"), due

        def _steps(clk, end):
            done = []
            while clk["next_tick_day"] <= end and clk["filled"] < clk["segments"]:
                clk["filled"], clk["next_tick_day"] = clk["filled"] + 1, clk["next_tick_day"] + 1
                done.append(clk["filled"])
            return done
        loc, due = lot(night_wait=True)
        self.assertEqual((loc["closed"], loc["rights_owner"], due), (True, "associacao", []))
        loc, due = lot()
        self.assertEqual((loc["closed"], len(due)), (False, 1))

    def test_the_night_order_buys_cleans_and_sells(self):
        """DEV-20261216-SL-87 ('Compra, limpa e vende'): um comando compra os lotes do dia, a tropa limpa os que estão abaixo dela, e
        o que pede o PC fica aberto à espera dele."""
        import random
        from unittest import mock

        from engine import night
        from engine import turns as turns_mod
        from engine.errors import EngineError

        c = self.c
        day, pc = c.today(), c.load_copy(c.character_path("pc_jin"))
        pc["money"]["copper"] = 3 * 10**9
        pc["stats"].update(level=1, xp=0)
        c.write_now(c.character_path("pc_jin"), pc)
        c.write_now("world/board.json", {"portais_seul": [{"id": f"SEL{day}-{n}", "day": day, "category": "B"} for n in (1, 2, 3, 4)]
                                         + [{"id": f"SEL{day}-5", "day": day, "category": "E"}]})
        c = Campaign.open("sonda")
        with self.assertRaises(EngineError):
            night.preview(c)  # sem ordem gravada nem ranks
        self.assertEqual(len(night.preview(c, ["B"], ["portais_seul"])["lots"]), 3)  # a bolsa paga três
        tid, _ = turns_mod.new_turn(c, "passo a noite", "")
        with self.assertRaises(EngineError):
            night.run(c, tid, ["B"], ["portais_seul"])  # sem tropa, o PC limpa em cena
        c.write_now("entities/characters/tropa_x.json", {"id": "tropa_x", "kind": "npc", "status": "alive", "profile": {"name": "x"},
                                                         "monster": {"guild_rank": "S"}, "troop": {"owner": "pc_jin", "reserve": 9}})
        c = Campaign.open("sonda")
        real = night.truth

        def truth(c, row):
            seen = {**real(c, row), "rank_real": "B", "red": False, "measure_faulty": False, "name_boss": False}
            return {**seen, "name_boss": True} if row["id"].endswith("-1") else {**seen, "rank_real": "S"} if row["id"].endswith("-2") else seen
        rng = random.Random(3)
        with mock.patch.object(night, "truth", truth):
            got = night.run(c, tid, ["B"], ["portais_seul"], rng=lambda n: rng.randint(1, n))
        turn = c.load_copy(f"turns/{tid}.json")
        made = {o["value"]["id"][-1]: o["value"] for o in turn["state_changes"] if o["op"] == "create"}
        self.assertEqual({k: v["closed"] for k, v in made.items()}, {"1": False, "2": False, "3": True})
        self.assertEqual(len(got["stops"]), 2)
        self.assertEqual(sum(str(o["reason"]).startswith("leilao:") for o in turn["state_changes"]), 3)
        self.assertTrue(any(o.get("path") == "stats.xp" and o["value"] > 6400 for o in turn["state_changes"]))
        self.assertTrue(any(o.get("path") == "stats.level" for o in turn["state_changes"]))
        loot = [o["value"] for o in turn["state_changes"] if o.get("path") == "inventory.carried"]
        self.assertTrue(loot and all(x["kind"] == "material" for x in loot))  # a Loja compra o espólio como está
        seen = [ln for ln in got["lines"] if "🎲" in ln]
        self.assertEqual(len(seen), 1)
        self.assertTrue(all(str(r["total"]) in seen[0] for r in turn["rolls"]))
        row = {"id": "BRA1-1", "day": 1, "category": "B", "country": "loc_brasil"}
        self.assertEqual({k: v for k, v in real(c, row).items() if k != "district"}, {k: v for k, v in real(c, row).items() if k != "district"})

    def test_the_fame_brings_people_by_itself(self):
        """DEV-20261216-SL-79: renome 90 e nenhuma visita em 237 turnos da klein. O tick tira, e quem vem nasce devido."""
        from engine.world import fame_draw_due

        self.c.write_now("world/fame.json", {"regions": {"loc_coreia": {"renome": 90, "reputacao": 80}}})
        self.c.write_now("knowledge/_public.json", {"holder": "_public", "items": [
            {"id": "K0001", "about": ["pc_jin"], "learned": {"day": 0}, "reach": {"band": "global", "origin": "loc_coreia", "poster": "pc_jin"}}]})
        ws = {"scheduled": []}
        lines = fame_draw_due(Campaign.open("sonda"), [], ws, 0, 30)
        came = [s for s in ws["scheduled"] if s["id"].startswith("FAMA_")]
        self.assertEqual(len(came), 2, lines)  # a terceira espera as duas serem recebidas
        self.assertTrue(all(s["status"] == "due" and "K0001" in s["description"] for s in came))
        self.assertEqual(fame_draw_due(Campaign.open("sonda"), [], ws, 0, 30), [])  # o mesmo período não tira de novo

    def test_a_critical_outside_the_fight_leaves_something(self):
        from engine.errors import Report

        turn = {"intent": {"type": "social.talk"}, "facts": [], "rolls": [
            {"id": "r1", "actor": "npc_do", "skill": "conhecimento", "degree": "critical_success"}]}
        rep = Report()
        opt_in.check_crits(self.c, turn, rep)
        self.assertIn("CRIT_NO_EFFECT", rep.codes())
        turn["state_changes"], rep = [{"reason": "critico:r1 a Do ganha um dom"}], Report()
        opt_in.check_crits(self.c, turn, rep)
        self.assertEqual(rep.codes(), [])

    def test_a_theme_the_world_lacks_is_refused(self):
        """Leva 244: o preset do SL nasce sem a escravidão; a chave de um tema que o mundo não tem é THEME_UNKNOWN."""
        self.assertNotIn("THEME_UNKNOWN", validate_campaign(self.c).codes())
        path = self.c.root / "campaign.json"
        meta = json.loads(path.read_text(encoding="utf-8"))
        meta["config"]["content"]["themes"]["slavery"] = "present"
        path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        rep = validate_campaign(Campaign.open("sonda"))
        self.assertIn("THEME_UNKNOWN", rep.codes())
        self.assertIn('"slavery": null', str(rep.errors))  # a recusa diz como tirar (klein_orleans, 30/11)

    def test_the_portrait_is_every_worlds(self):
        """Leva 247 (DEV-20261130-SL-04, klein_orleans T000004): o portrait só existia no MT, e o profile.chest certo de toda
        NPC adulta do SL recusava (SCHEMA, sem campos). O portrait é da base (rules/narration.json#portrait)."""
        chest = {"shape": "redondos e firmes", "size": "cada um enche uma mão de homem aberta",
                 "areolae": "uns 4 cm, rosadas como pêssego", "nipples": "pequenos, estufados, endurecem ao frio"}
        npc = {"id": "npc_seoah", "kind": "npc", "status": "alive", "profile": {"name": "Seo-ah", "chest": chest}}
        (self.c.root / "entities" / "characters" / "npc_seoah.json").write_text(json.dumps(npc, ensure_ascii=False), encoding="utf-8")
        rep = validate_campaign(Campaign.open("sonda"))
        self.assertEqual([e for e in rep.errors if "profile.chest" in e["message"]], [])
        from engine.validate import apparent_age_missing  # o humano do SL vive 85, o do MT 80: o humano não pede idade aparente
        self.assertFalse(apparent_age_missing(self.c, {"profile": {"race": "race_humano"}}))
        from engine.universe import get_universe
        self.assertEqual(get_universe("naruto").rules("narration")["portrait"], get_universe("mushoku_tensei").rules("narration")["portrait"])

    def test_the_deed_on_air_brings_the_interview(self):
        """Leva 251 (autor, 01/12: o feito relevante do caçador, da guilda ou da empresa traz o convite de entrevista; o membro
        delegado pode dar a entrevista em outro país). O fato sobre o PC na faixa de um canal com entrevista deixa a decisão
        da emissora pendente, com a chance da escala do oráculo pela faixa, até o oráculo citar 'entrevista:<canal>:<K…>'. A
        entrevista grava pelo reach --channel (a faixa base é a do canal), e o 'as' leva a fama ao nome da guilda."""
        from engine.opt_in import interview_due, reach_band
        from engine.sm_rules import fame_due

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["guild"]["alias"] = "Guilda Aurora"
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        item = {"id": "K0001", "belief": "O Jin fechou sozinho um portal B", "about": ["pc_jin"], "learned": {"day": 0, "turn": "T000001"},
                "reach": {"band": "nacional", "poster": "org_associacao", "origin": "loc_seul", "rank": "B", "roll": "r1"}}
        (self.c.root / "knowledge" / "_public.json").write_text(json.dumps({"holder": "_public", "items": [item]}), encoding="utf-8")
        due = {(d["channel"], d["item"]): d["likelihood"] for d in interview_due(Campaign.open("sonda"))}
        self.assertEqual(due, {("nacional:loc_coreia", "K0001"): "incerto", ("canal_cacadores", "K0001"): "incerto"})
        asked = {"turn": "T000002", "status": "applied", "intent": {"type": "world.npc"}, "clock_after": {"absolute_day": 0},
                 "oracle": [{"question": "chega o convite?", "why": "entrevista:nacional:loc_coreia:K0001 o vídeo", "answer": "SIM"}]}
        (self.c.root / "turns" / "T000002.json").write_text(json.dumps(asked), encoding="utf-8")
        self.assertEqual([d["channel"] for d in interview_due(Campaign.open("sonda"))], ["canal_cacadores"])
        # leva 252 (autor: o sistema, não o exemplo): o membro dá entrevista em outro país, no noticiário nacional de lá; a faixa
        # base é a do canal (nacional), o dado ainda sobe, e a fama vai à guilda no país do canal
        npc = {"id": "npc_lia", "kind": "npc", "status": "alive", "profile": {"name": "Lia"}}
        (self.c.root / "entities" / "characters" / "npc_lia.json").write_text(json.dumps(npc), encoding="utf-8")
        tid = self.propose()
        res = reach_band(Campaign.open("sonda"), "npc_lia", "", "loc_japao", turn=tid, channel="nacional:loc_japao", rng=lambda n: 3)
        self.assertEqual(res["roll"]["reach"]["band"], "nacional")
        guild = {"id": "K0002", "belief": "A Lia, da Guilda Aurora, no noticiário do Japão", "about": ["npc_lia"], "as": "Guilda Aurora",
                 "learned": {"day": 0, "turn": "T000002"}, "reach": dict(res["roll"]["reach"], roll="r1")}
        (self.c.root / "knowledge" / "_public.json").write_text(json.dumps({"holder": "_public", "items": [guild]}), encoding="utf-8")
        self.assertEqual([(d["rumor"], d["name"], d["loc"]) for d in fame_due(Campaign.open("sonda"))],
                         [("K0002", "Guilda Aurora", "loc_japao")])
        # o noticiário do Japão não convida de novo pela entrevista que ele mesmo fez (nem a versão dele para fora)
        self.assertEqual([d for d in interview_due(Campaign.open("sonda")) if d["item"] == "K0002"], [])

    def test_the_tv_shows_the_world_by_channel(self):
        """Leva 250 (autor, 01/12: TV, celular e rede numa interface só): o engine midia monta a grade pelo lugar do PC. O canal
        local passa o fato cuja faixa cobre onde ele está; a versão internacional do noticiário de um país (leva 252: todo país
        tem a sua, a Globo Internacional é um caso) passa o nacional de lá em qualquer lugar; a CNN, o global; o celular, o do vínculo que nenhum canal passa; o em alta, o da faixa cidade ou maior que chegou a ele."""
        from engine.opt_in import media

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["location"] = "loc_seul"
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        (self.c.root / "relationships" / "pc_jin.json").write_text(json.dumps({"edges": [{"to": "npc_lia"}]}), encoding="utf-8")
        posts = [("K0001", "nacional", "loc_seul", "org_associacao"), ("K0002", "nacional", "loc_japao", "npc_lia"),
                 ("K0003", "cidade", "loc_seul", "pc_jin"), ("K0004", "global", "loc_eua", "org_associacao"),
                 ("K0005", "bairro", "loc_japao", "npc_lia")]
        items = [{"id": k, "belief": k, "about": [], "learned": {"day": 0, "turn": "T000001"},
                  "reach": {"band": b, "poster": p, "origin": o, "rank": "C", "roll": "r1"}} for k, b, o, p in posts]
        (self.c.root / "knowledge" / "_public.json").write_text(json.dumps({"holder": "_public", "items": items}), encoding="utf-8")
        m = media(Campaign.open("sonda"))
        got = {ch: {i["id"] for i in v} for ch, v in m["channels"].items()}
        self.assertEqual(got, {"nacional:loc_coreia": {"K0001", "K0004"}, "canal_cacadores": {"K0001", "K0003", "K0004"},
                               "portal": {"K0001", "K0003", "K0004"}, "internacional": {"K0004"},
                               "internacional:loc_japao": {"K0002"}, "internacional:loc_eua": {"K0004"}})
        # de Seul não se vê o noticiário nacional do Japão nem a versão da Coreia para fora: só o que chega a quem está aqui
        self.assertEqual([i["id"] for i in m["phone"]], ["K0005"])  # a Lia tem vínculo; o bairro dela no Japão só pelo celular
        self.assertEqual([i["id"] for i in m["trending"]][:1], ["K0004"])
        import contextlib
        import io

        from engine import cli, narration
        for said, shown in (("ligo a TV no telejornal", True), ("ataco o goblin", False)):  # a grade chega quando o jogador liga
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cli.main(["turn", "new", "sonda", "--input", said, "--type", "social.talk"])
            self.assertEqual("📺 Mídia agora" in buf.getvalue(), shown, said)
            turns_dir = self.c.root / "turns"
            for f in turns_dir.glob("T*.json"):
                f.unlink()
        tv = 'A voz da apresentadora desce da TV: *"...a Associação confirma a quarta operação de Jeju..."*'
        checks = narration.audit_turn(Campaign.open("sonda"), {"narrative": tv, "relevant": False})["checks"]
        self.assertIn("SCREEN", [ch["code"] for ch in checks if not ch["ok"]])

    def test_the_famous_pc_in_public_is_filmed_once_a_day(self):
        """DEV-20261210-SL-70 (klein T000202: o vídeo da diária nunca passou pelo reach; autor 11/12, «1 post por dia em
        público»): com renome 15+ na cadeia do lugar e nada dele no _public hoje, o turn new lembra o post de quem filmou;
        em casa ou no portal, abaixo do piso ou com o item do dia, não."""
        from engine.opt_in import daily_post_line

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["location"] = "loc_seul"
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        fame = self.c.root / "world" / "fame.json"
        fame.write_text(json.dumps({"regions": {"loc_coreia": {"renome": 14, "reputacao": 50}}}), encoding="utf-8")
        self.assertIsNone(daily_post_line(Campaign.open("sonda")))
        fame.write_text(json.dumps({"regions": {"loc_coreia": {"renome": 35, "reputacao": 50}}}), encoding="utf-8")
        line = daily_post_line(Campaign.open("sonda"))
        self.assertIn("engine reach sonda --poster pc_jin --rank", line)
        self.assertIn("renome 35", line)
        (self.c.root / "world" / "locations" / "loc_casa_jin.json").write_text(json.dumps(
            {"id": "loc_casa_jin", "name": "Casa do Jin", "kind": "moradia", "parent": "loc_seul"}), encoding="utf-8")
        sheet["location"] = "loc_casa_jin"
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.assertIsNone(daily_post_line(Campaign.open("sonda")))
        sheet["location"] = "loc_seul"
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        today = Campaign.open("sonda").today()
        item = {"id": "K0001", "belief": "Um estudante filma o Jin no metrô", "about": ["pc_jin"],
                "learned": {"day": today, "turn": "T000001"},
                "reach": {"band": "bairro", "poster": "pc_jin", "origin": "loc_seul", "rank": "E", "renome": 35, "roll": "r1"}}
        (self.c.root / "knowledge" / "_public.json").write_text(json.dumps({"holder": "_public", "items": [item]}), encoding="utf-8")
        self.assertIsNone(daily_post_line(Campaign.open("sonda")))
        item["learned"]["day"] = today - 1
        (self.c.root / "knowledge" / "_public.json").write_text(json.dumps({"holder": "_public", "items": [item]}), encoding="utf-8")
        self.assertIsNotNone(daily_post_line(Campaign.open("sonda")))

    def _brazilian(self, relation="o país torce por ele desde Imbituba", home="loc_brasil", **reach):
        """O PC brasileiro em Seul com um fato nacional nascido na Coreia."""
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["location"], sheet["profile"]["home_country"] = "loc_seul", home
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        regions = {"loc_coreia": {"renome": 50, "reputacao": 60, "epithets": []}}
        if relation:
            regions["loc_brasil"] = {"renome": 30, "reputacao": 80, "epithets": [], "relation": relation}
        (self.c.root / "world" / "fame.json").write_text(json.dumps({"regions": regions}), encoding="utf-8")
        item = {"id": "K0001", "belief": "O Jin fechou sozinho um portal S em Seul", "about": ["pc_jin"],
                "learned": {"day": 0, "turn": "T000001"}, "reach": {"band": "nacional", "poster": "org_associacao", "origin": "loc_seul",
                                                                    "rank": "S", "roll": "r1", **reach}}
        (self.c.root / "knowledge" / "_public.json").write_text(json.dumps({"holder": "_public", "items": [item]}), encoding="utf-8")
        return Campaign.open("sonda")

    def test_the_home_country_hears_and_the_story_says_how_much(self):
        """klein T000230 (a imprensa do Brasil não dava nada do PC brasileiro em Seul; autor 16/12: 'A história, com motivo',
        ancorado no engine): o fato nacional nascido na Coreia fica devido no país com história com o PC, sem número de tabela;
        o noticiário de lá o passa e convida; a fama paga só com público:<…> e o porquê; e a Coreia segue na conta dela."""
        from engine.apply_domain import _check_fame_audience, _check_fame_due, _place_sourced
        from engine.errors import Report
        from engine.opt_in import homeland_line, interview_due, media
        from engine.sm_rules import fame_due, fame_due_label

        self.assertIn("🌍", homeland_line(self.c))
        c = self._brazilian()
        self.assertIsNone(homeland_line(c))
        self.assertEqual([(d["rumor"], d["loc"]) for d in fame_due(c)], [("K0001", "loc_brasil"), ("K0001", "loc_coreia")])
        label = fame_due_label(fame_due(c)[0])
        self.assertIn("torce por ele", label)
        self.assertNotIn("+15", label)
        self.assertIn("K0001", {i["id"] for i in media(c)["channels"]["internacional:loc_brasil"]})
        self.assertIn("nacional:loc_brasil", {d["channel"] for d in interview_due(c)})

        def turn(reason, loc="loc_brasil"):
            return {"intent": {"type": "social.talk"}, "clock_before": {"absolute_day": 0}, "clock_after": {"absolute_day": 0}, "state_changes": [
                {"by": "world", "op": "set", "file": "world/fame.json", "path": f"regions.{loc}.renome", "value": 40, "reason": reason}]}

        def codes(check, t, *extra):
            rep = Report()
            check(Campaign.open("sonda"), t, rep, *extra)
            return rep.codes()
        self.assertTrue(_place_sourced(c, turn("K0001 público:centenas o gol de quem saiu do cais"), "loc_brasil", fame=True))
        self.assertFalse(_place_sourced(c, turn("K0001"), "loc_japao", fame=True))
        self.assertEqual(codes(_check_fame_audience, turn("K0001 chegou ao Brasil")), ["FAME_AUDIENCE"])
        self.assertEqual(codes(_check_fame_audience, turn("K0001 público:centenas o gol de quem saiu do cais")), [])
        # esquecida dois turnos de cena, a dívida do Brasil recusa, e pagar a Coreia não a quita
        for n in (2, 3):
            (self.c.root / "turns" / f"T00000{n}.json").write_text(json.dumps(
                {"turn": f"T00000{n}", "status": "applied", **turn("K0001 passou na Coreia", "loc_coreia")}), encoding="utf-8")
        self.assertEqual(codes(_check_fame_due, {"intent": {"type": "social.talk"}}, {}), ["FAME_OVERDUE"])
        self.assertEqual(codes(_check_fame_due, turn("K0001 público:nenhum ninguém lá viu o vídeo"), {}), [])

    def test_the_global_fact_owes_the_world_and_the_home_country(self):
        from engine.sm_rules import fame_due

        self.assertEqual([d["loc"] for d in fame_due(self._brazilian(band="global"))], ["loc_brasil", "loc_mundo"])
        self.assertEqual([d["loc"] for d in fame_due(self._brazilian(band="cidade"))], ["loc_seul"])  # não saiu da cidade
        self.assertEqual([d["loc"] for d in fame_due(self._brazilian(home="loc_coreia", relation=None))], ["loc_coreia"])

    def test_the_story_moves_the_interview_one_step(self):
        """Autor 16/12: a faixa dá a base do convite (nacional = incerto), e a história a move um degrau, com o motivo."""
        from engine.errors import EngineError
        from engine.oracle import run_oracle

        c, q = self._brazilian(), "chega ao PC um convite de entrevista do canal?"
        for likelihood, why in (("provavel", "entrevista:nacional:loc_brasil:K0001 o feito é grande"),
                                ("quase_impossivel", "entrevista:nacional:loc_brasil:K0001 desce: ele recusou duas vezes")):
            with self.assertRaises(EngineError) as e:
                run_oracle(c, likelihood, q, why=why, rng=lambda n: 10)
            self.assertEqual(e.exception.code, "INTERVIEW_BAND")
        res = run_oracle(c, "provavel", q, why="entrevista:nacional:loc_brasil:K0001 sobe: o país torce por ele", rng=lambda n: 10)
        self.assertEqual(res["oracle"]["chance"], 70)

    def test_the_streamer_posts_from_her_own_audience(self):
        """Autor 16/12: a streamer de 180 mil inscritos, sem rank, partia de bairro; profile.public_band é o público dela."""
        from engine.opt_in import reach_band

        path = self.c.root / "entities" / "characters" / "npc_yuri.json"
        for band, want in ((None, "bairro"), ("nacional", "nacional")):
            path.write_text(json.dumps({"id": "npc_yuri", "kind": "npc", "status": "alive",
                                        "profile": {"name": "Yuri", "public_band": band}}), encoding="utf-8")
            res = reach_band(Campaign.open("sonda"), "npc_yuri", "D", "loc_seul", turn=self.propose(), rng=lambda n: 3)
            self.assertEqual(res["roll"]["reach"]["band"], want)

    def test_every_country_has_its_association_and_korea_keeps_its_rules(self):
        """Autor 16/12 ('Regras por país', 'crie a dos outros países'): cada associação tem país no mapa e jeito próprio, e o S
        novo fora da Coreia não chama os mestres das guildas coreanas."""
        from engine.apply_sheet import _check_guild_promotion
        from engine.errors import Report

        orgs = {e["country"]: e for e in self.c.universe.canon().values() if e.get("country")}
        self.assertGreaterEqual(len(orgs), 12)
        for loc, e in orgs.items():
            self.assertEqual(self.c.location(loc)["kind"], "territorio", loc)
            self.assertTrue(e.get("way") or loc == "loc_coreia", loc)
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        for where, want in (("loc_brasil", []), ("loc_seul", ["CANON_CALLED", "CANON_CALLED"])):
            path.write_text(json.dumps({**sheet, "location": where}, ensure_ascii=False), encoding="utf-8")
            rep = Report()
            _check_guild_promotion(Campaign.open("sonda"), rep, "entities/characters/pc_jin.json", {"rank": "E", "completed": {}},
                                   {"rank": "S"}, ["guilda:npc_x"], set())
            self.assertEqual([x for x in rep.codes() if x == "CANON_CALLED"], want, where)

    def test_the_public_post_pays_fame_like_a_rumor(self):
        """Leva 249 (autor, 01/12: o viral, a hashtag e a entrevista sobem a fama, coeso com o sistema): o fato público com faixa
        sobre o PC é fonte de fama na região que a faixa cobre e fica devido até a operação de fama que cita o id dele
        (social.json#fame.due), como o rumor. O nacional paga na Coreia; o global, no mundo."""
        from engine.apply_domain import _place_sourced
        from engine.sm_rules import fame_due

        def post(band):
            item = {"id": "K0001", "belief": "O Jin fechou sozinho um portal C em Sillim", "about": ["pc_jin"],
                    "learned": {"day": 0, "turn": "T000001"},
                    "reach": {"band": band, "poster": "pc_jin", "origin": "loc_seul", "rank": "C", "renome": 0, "roll": "r1"}}
            (self.c.root / "knowledge" / "_public.json").write_text(json.dumps({"holder": "_public", "items": [item]}), encoding="utf-8")
            return Campaign.open("sonda")
        c = post("nacional")
        self.assertEqual([(d["rumor"], d["loc"]) for d in fame_due(c)], [("K0001", "loc_coreia")])
        from engine.sm_rules import fame_due_label
        self.assertIn("faixa nacional = regiao, +15–20", fame_due_label(fame_due(c)[0]))
        self.assertTrue(_place_sourced(c, {}, "loc_coreia", fame=True))
        self.assertFalse(_place_sourced(c, {}, "loc_japao", fame=True))  # a faixa nacional não sai do país
        self.assertEqual([d["loc"] for d in fame_due(post("global"))], ["loc_mundo"])
        paid = {"turn": "T000002", "status": "applied", "intent": {"type": "social.post"}, "clock_before": {"absolute_day": 0},
                "clock_after": {"absolute_day": 0}, "state_changes": [{"op": "set", "file": "world/fame.json",
                "path": "regions.loc_mundo.renome", "value": 15, "reason": "K0001 viralizou no mundo (região)"}]}
        (self.c.root / "turns" / "T000002.json").write_text(json.dumps(paid), encoding="utf-8")
        self.assertEqual(fame_due(Campaign.open("sonda")), [])

    def test_the_phone_is_a_screen_not_bold_dialogue(self):
        """Leva 248 (DEV-20261130-SL-05, klein_orleans T000005 e T000006; pedido do autor): mensagem e chamada perdida saíam
        como `**Nome (hh:mm):**` na prosa. O SL declara a tela (rules/narration.json#feed.phone_screen) e o padrão errado
        (#screen_check): o NARRATION avisa SCREEN. Medido em 1104 turnos aplicados: 12 acertos, todos esses, nenhum falso."""
        from engine import narration

        def screen(text):
            checks = narration.audit_turn(self.c, {"narrative": text, "relevant": False})["checks"]
            return [ch for ch in checks if ch["code"] == "SCREEN"]
        for bad in ("**Kang Dae-sik (06:12):** Garoto, tá confirmado.", "**Seo Mi-rae — chamada perdida (07:41)**"):
            self.assertEqual([ch["ok"] for ch in screen(bad)], [False], bad)
        good = ("> 📱 **Park Min-gyu**\n>\n> **Klein** · 12:04 ✓✓\n> 17h na barraca\n\n"
                "> 📞 Seo Mi-rae · chamada perdida · 07:41\n\nÀs **08:00** ele sai.")
        self.assertEqual(screen(good), [])
        from engine.universe import get_universe  # o MT não tem celular: não declara
        self.assertNotIn("screen_check", get_universe("mushoku_tensei").rules("narration"))

    def test_the_body_climbs_with_the_band(self):
        """Leva 245 (DEV-20261130-SL-02; autor 30/11): o corpo do Jogador sobe um degrau quando o maior entre FOR, VIT, AGI
        e CAR cruza a faixa (rules/system.json#glow_up): FOR 14 é 'Rank E–D', e o appearance da faixa abaixo avisa."""
        def stale(band):
            path = self.c.root / "entities" / "characters" / "pc_jin.json"
            sheet = json.loads(path.read_text(encoding="utf-8"))
            sheet["profile"]["appearance_band"] = band
            path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
            return [w for w in validate_campaign(Campaign.open("sonda")).warnings if w["code"] == "APPEARANCE_STALE"]
        names = [b["category"] for b in self.c.universe.rules("attributes")["scale_bands"]]
        self.assertIn("glow:Rank E–D (o caçador fraco):FOR", stale(names[0])[0]["message"])
        self.assertEqual(stale(names[1]), [])

    def test_the_face_climbs_on_its_own_track_with_its_size(self):
        """Leva 269 (autor 02/12, klein T000077–T000081: 'o glow-up está muito fraco; são duas vias'): o CAR sobe o rosto
        mesmo quando a AGI é o maior atributo, a mensagem traz o tamanho da faixa (#glow_up.by_band) e o 👀 cresce com o CAR."""
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        names = [b["category"] for b in self.c.universe.rules("attributes")["scale_bands"]]
        sheet["stats"]["attributes"].update(AGI=24, CAR=20)
        sheet["profile"]["appearance_band"] = names[3]  # o corpo já na faixa A
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        warns = [w["message"] for w in validate_campaign(Campaign.open("sonda")).warnings if w["code"] == "APPEARANCE_STALE"]
        self.assertEqual(len(warns), 1)
        self.assertIn("CAR leva o rosto", warns[0])
        self.assertIn("bonito que se nota", warns[0])
        self.assertIn("profile.face_band", warns[0])
        crowd = R.crowd_line(self.c.universe, json.loads(path.read_text(encoding="utf-8")), None)
        self.assertIn("olham de novo", crowd)
        sheet["stats"]["attributes"]["CAR"] = 27
        self.assertIn("pergunta se ele é ator ou ídolo", R.crowd_line(self.c.universe, sheet, None))
        common = dict(sheet, stats={"attributes": {"CAR": 27}})  # sem nível (o caçador comum): a linha de antes, sem a faixa
        self.assertNotIn("nesta faixa", R.crowd_line(self.c.universe, common, None))

    def test_the_system_window_is_the_players_secret(self):
        """DEV-20261202-SL-29 (klein T000076 e T000078: a Sun-hee aprendeu 'a janela do Sistema' pelo summary): o Sistema sem
        visible_to avisa SYSTEM_SECRET_OPEN; fechado, o evento que cita a janela com outra testemunha é recusado (GIFT_VOICE_LEAK),
        em minúscula também, até ganhar o public_summary."""
        secret = self.c.universe.rules("system")["secret"]
        meta = json.loads((self.c.root / "campaign.json").read_text(encoding="utf-8"))
        meta["config"]["patron"] = {"id": "npc_sistema", "name": "O Sistema"}
        (self.c.root / "campaign.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        sistema = {"id": "npc_sistema", "kind": "npc", "status": "alive", "profile": {"name": "O Sistema"}}
        path = self.c.root / "entities" / "characters" / "npc_sistema.json"
        path.write_text(json.dumps(sistema, ensure_ascii=False), encoding="utf-8")
        codes = lambda: [w["code"] for w in validate_campaign(Campaign.open("sonda")).warnings]  # noqa: E731
        self.assertIn("SYSTEM_SECRET_OPEN", codes())
        sistema["profile"].update(visible_to=["pc_jin"], aliases=secret["aliases"])
        path.write_text(json.dumps(sistema, ensure_ascii=False), encoding="utf-8")
        self.assertNotIn("SYSTEM_SECRET_OPEN", codes())
        ana = {"id": "npc_ana", "kind": "npc", "status": "alive", "profile": {"name": "Ana"}, "location": None}
        (self.c.root / "entities" / "characters" / "npc_ana.json").write_text(json.dumps(ana), encoding="utf-8")
        event = {"type": "social", "summary": "De manhã o Jin fica na janela da missão diária; a Ana desce para a barraca",
                 "actors": ["pc_jin"], "witnesses": ["npc_ana"], "importance": 2}
        self.assert_refused("GIFT_VOICE_LEAK", Campaign.open("sonda"), events=[event])
        from engine.apply import ValidationFailed, apply_turn

        c = Campaign.open("sonda")
        tid = self.propose(c, events=[dict(event, public_summary="De manhã o Jin fica parado olhando o nada; a Ana desce")])
        with self.assertRaises(ValidationFailed) as ctx:  # a ficha magra da sonda falha no estado final: só o vazamento conta
            apply_turn(c, tid)
        self.assertNotIn("GIFT_VOICE_LEAK", ctx.exception.report.codes())

    def test_the_hidden_quest_and_the_box_stop_at_s(self):
        """Leva 269 (autor 02/12): a Oculta dá +3 também na SOR e vem no lugar da diária (SL-25); a caixa para no S e o degrau
        que sobra vira item (SL-27); a mana do Jogador pela INT não avisa MANA_CATEGORY (SL-25); a renda sem calote (SL-24)."""
        sys_rules = self.c.universe.rules("system")["daily_quest"]
        self.assertIn("PER, CAR e SOR", sys_rules["hidden_quest"]["reward"])  # leva 272: o CAR entra (SL-33)
        self.assertTrue(sys_rules["hidden_quest"]["replaces_daily"].startswith("true"))
        self.assertEqual(sys_rules["reward"]["rank_cap"], "S")
        self.assertIn("mais um item", sys_rules["reward"]["rank_overflow"])
        drop = self.c.universe.rules("system")["shop"]["system_drop"]  # leva 283: o drop de chefe para no S igual (SL-48)
        self.assertIn("#daily_quest.reward.rank_cap", drop["rank_cap"])
        self.assertIn("3 itens S", drop["rank_cap"])
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["stats"]["mana"] = {"current": 142, "max": 142, "category": "rank_e"}
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.assertNotIn("MANA_CATEGORY", [w["code"] for w in validate_campaign(Campaign.open("sonda")).warnings])

    def test_the_real_rank_is_the_attribute_and_common_monsters_are_minions(self):
        """Leva 266 (klein T000055–T000065, autor 01/12): o Klein de AGI 17 lutava como E pela espada da ficha. O rank real é o
        maior entre a arte e o maior atributo (16–17 = D), nunca o guild.rank; o monstro comum de rank até o do lado de quem
        golpeia é capanga: não defende e cai com o golpe que pousa (reason capanga:<quem>); o chefe tem a ficha cheia."""
        from engine import checks, combat
        from engine.errors import EngineError

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["abilities"]["sword"] = {"school": "assassino", "rank": "E"}
        sheet["stats"]["attributes"]["AGI"] = 17
        sheet["inventory"]["carried"] = [{"id": "item_adaga", "name": "Adaga", "weapon": "adaga", "qty": 1}]
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        u = self.c.universe
        pc = Campaign.open("sonda").character("pc_jin")
        self.assertEqual(checks.actor_rank(pc, "espada", u), "D")  # a espada E sobe ao D da AGI 17; o guild.rank E não entra
        self.assertEqual(R.attribute_rank(Universe("mushoku_tensei", REPO / "universes"), pc), None)  # inerte fora do SL
        for value, rank in ((15, "E"), (19, "C"), (20, "B"), (24, "A"), (27, "S"), (29, "NAC")):
            self.assertEqual(R.attribute_rank(u, {"stats": {"attributes": {"FOR": value}}}), rank)

        # leva 267 (autor 01/12): a disciplina de mana que a ficha tem sobe pela INT (o maior entre a ficha e a INT); sem a arte, nada
        mage = {"abilities": {"disciplines": {"fogo": "E"}}, "stats": {"attributes": {"INT": 19, "AGI": 26}}}
        self.assertEqual(R.discipline_rank(u, mage, "fogo"), "C")  # a INT 19 dá C; a AGI 26 (S) não entra na magia
        self.assertIsNone(R.discipline_rank(u, mage, "gelo"))
        self.assertEqual(R.discipline_rank(u, {**mage, "abilities": {"disciplines": {"fogo": "A"}}}, "fogo"), "A")  # o treino acima vale
        self.assertEqual(R.discipline_rank(Universe("mushoku_tensei", REPO / "universes"), mage, "fogo"), "E")  # inerte fora do SL

        def monster(cid, rank, boss=False):
            m = {"id": cid, "kind": "npc", "status": "alive", "profile": {"name": cid, "race": "race_humano"},
                 "monster": {"guild_rank": rank, **({"boss": True} if boss else {})},
                 "stats": {"attributes": {}, "hp": {"current": 40, "max": 40}, "ac": 5}, "location": None, "conditions": []}
            (self.c.root / "entities" / "characters" / f"{cid}.json").write_text(json.dumps(m), encoding="utf-8")
        monster("npc_goblin", "E")
        monster("npc_rei", "E", boss=True)
        monster("npc_orc", "C")
        c = Campaign.open("sonda")
        self.assertIn("esquiva", combat.run_attack(c, "npc_goblin", "pc_jin", esquiva=True, rng=lambda n: 15)["line"])  # o PC defende
        with self.assertRaises(EngineError) as ctx:
            combat.run_attack(c, "pc_jin", "npc_goblin", weapon="adaga", esquiva=True, rng=lambda n: 15)
        self.assertEqual(ctx.exception.code, "MINION_NO_DEFENSE")
        out = combat.run_attack(c, "pc_jin", "npc_goblin", weapon="adaga", rng=lambda n: 15)
        self.assertEqual(out["taken"], 40)  # cai com o golpe que pousa
        self.assertIn("assassino=D → +2", out["line"])  # o acerto do rank real
        self.assertNotIn("capanga", combat.run_attack(c, "pc_jin", "npc_rei", weapon="adaga", rng=lambda n: 15)["line"])
        self.assertNotIn("capanga", combat.run_attack(c, "pc_jin", "npc_orc", weapon="adaga", rng=lambda n: 15)["line"])
        ally = {**json.loads(path.read_text(encoding="utf-8")), "id": "npc_aliada", "kind": "npc"}
        ally["stats"] = {**ally["stats"], "attributes": {**ally["stats"]["attributes"], "FOR": 19}}  # C pela FOR
        (self.c.root / "entities" / "characters" / "npc_aliada.json").write_text(json.dumps(ally, ensure_ascii=False), encoding="utf-8")
        enc = {"id": "enc_0001", "active": True, "round": 1, "order": [], "log": [],
               "participants": [{"id": "pc_jin", "side": "jin"}, {"id": "npc_aliada", "side": "jin"}, {"id": "npc_orc", "side": "orcs"}]}
        (self.c.root / "world" / "encounter.json").write_text(json.dumps(enc), encoding="utf-8")
        self.assertIn("rank real C de npc_aliada", combat.run_attack(Campaign.open("sonda"), "pc_jin", "npc_orc", weapon="adaga",
                                                                      rng=lambda n: 15)["line"])  # o aliado C torna o orc C capanga

    def test_the_national_blow_has_dice_one_rank_away(self):
        """DEV-20261205-SL-50 (klein T000159, T000153): o Klein NAC acertou o chefe S sem crítico e o golpe 'narrativo' o matou.
        NAC contra S é 1 rank (vantagem, combate pleno): o golpe e o feitiço têm dado (near_rank); só a 2+ ranks segue narrativo.
        O MT não tem near_rank: o imperial segue como era (só o SL decidiu)."""
        from engine import combat
        from engine.universe import get_universe

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        pc = json.loads(path.read_text(encoding="utf-8"))
        pc["abilities"]["sword"] = {"school": "assassino", "rank": "E"}
        pc["stats"]["attributes"] = {**pc["stats"]["attributes"], "AGI": 30}  # a espada sobe ao NAC da AGI (rules/ranks.json#rank_by_attribute)
        pc["inventory"]["carried"] = [{"id": "item_adaga", "name": "adaga", "weapon": "adaga"}]
        path.write_text(json.dumps(pc, ensure_ascii=False), encoding="utf-8")
        for cid, rank in (("npc_chefe_s", "S"), ("npc_chefe_a", "A")):
            m = {"id": cid, "kind": "npc", "status": "alive", "profile": {"name": cid, "race": "race_humano"},
                 "monster": {"guild_rank": rank, "boss": True}, "stats": {"attributes": {}, "hp": {"current": 600, "max": 600}, "ac": 5},
                 "location": None, "conditions": []}
            (self.c.root / "entities" / "characters" / f"{cid}.json").write_text(json.dumps(m), encoding="utf-8")
        c = Campaign.open("sonda")
        out = combat.run_attack(c, "pc_jin", "npc_chefe_s", weapon="adaga", rng=lambda n: 10)
        self.assertNotIn("narrative_event", out)
        self.assertIn("15d8", out["line"])
        self.assertGreater(out["damage"], 0)
        self.assertLess(out["damage"], 600)  # um acerto comum não mata o chefe S
        far = combat.run_attack(Campaign.open("sonda"), "pc_jin", "npc_chefe_a", weapon="adaga", rng=lambda n: 10)
        self.assertTrue(far.get("narrative_event"))  # 2 ranks: a escala decide, sem número
        # o feitiço NAC no chefe S: 16d8 (ranks.json#spell_damage.near_rank), não o CAST_NO_DAMAGE do narrativo
        from engine import magic
        pc = json.loads(path.read_text(encoding="utf-8"))
        pc["abilities"]["disciplines"] = {"fogo": "E"}
        pc["stats"]["attributes"]["INT"] = 30
        pc["stats"]["mana"] = {"current": 99999, "max": 99999}
        path.write_text(json.dumps(pc, ensure_ascii=False), encoding="utf-8")
        tid = self.propose(Campaign.open("sonda"), player_input="Jin lança fogo no chefe",
                           scene={"location": None, "time_label": "noite", "present": ["pc_jin", "npc_chefe_s"], "situation": "portal"},
                           mentions=["pc_jin"], menu={"options": ["a", "b", "c"], "free": "4. Outra ação (descreva)"})
        rec = magic.cast_on_turn(Campaign.open("sonda"), tid, "pc_jin", "fogo", "NAC", forma="Lança de Fogo", nome="Lança de Fogo!")
        self.assertEqual(rec["cast"]["damage"], "narrative")
        hit = combat.run_spell_attack(Campaign.open("sonda"), "pc_jin", "npc_chefe_s", rec["cast"]["id"], turn=tid, rng=lambda n: 10)
        self.assertIn("16d8 a menos de 2 ranks", hit["rolls"][-1]["why"])
        self.assertLess(hit["damage"], 600)
        self.assertNotIn("near_rank", get_universe("mushoku_tensei").rules("combat")["sword_rank_extra_damage"])
        self.assertNotIn("near_rank", get_universe("mushoku_tensei").rules("ranks")["spell_damage"])

    def test_the_unknown_passive_is_inert_like_the_canon(self):
        """DEV-20261201-SL-19 (klein depois do T000060, autor 01/12): a primeira janela de status (fanmtl 20) traz a passiva
        (Desconhecida) Nv. MAX ao lado da Tenacidade; todo Jogador a tem, sem efeito nem mecânica, e a ficha sem ela avisa."""
        skills = {s["name"]: s for s in self.c.universe.rules("system")["starting_skills"]["skills"]}
        unknown = skills["(Desconhecida)"]["technique"]
        self.assertEqual((unknown["level"], unknown["mechanics"]), ("MAX", {}))
        missing = [w["message"] for w in validate_campaign(self.c).warnings if w["code"] == "PLAYER_SKILL_MISSING"]
        self.assertTrue(any("(Desconhecida)" in m for m in missing), missing)
        # DEV-20261201-SL-20 (klein T000065): o apply recusava o op que o PLAYER_SKILL_MISSING manda (TECHNIQUE_INCOMPLETE)
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["stats"]["hp"] = {"current": 12, "max": 12}  # a ficha da sonda nasce fora do PV derivado do SL
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")
        out = self.play(intent={"type": "system.window"}, state_changes=[
            {"by": "rules", "op": "append", "file": "entities/characters/pc_jin.json", "path": "abilities.techniques",
             "value": unknown, "reason": "sistema:janela"}])
        self.assertNotIn("TECHNIQUE_INCOMPLETE", str(out))
        self.assertIn("(Desconhecida)", str(Campaign.open("sonda").character("pc_jin")["abilities"]["techniques"]))
        self.assert_refused("TECHNIQUE_INCOMPLETE", Campaign.open("sonda"), intent={"type": "system.window"}, state_changes=[
            {"by": "rules", "op": "append", "file": "entities/characters/pc_jin.json", "path": "abilities.techniques",
             "value": {**unknown, "name": "Golpe sem regra"}, "reason": "sistema:janela"}])  # fora do catálogo segue recusada

    def test_the_system_pays_skill_title_gear_and_mana(self):
        """Leva 264 (DEV-20261201-SL-18 e 'o Sistema está raso', autor 01/12): o Jogador começa com a Tenacidade (o dano cai à
        metade abaixo de 30% do PV), a mana sobe 16 por INT acima da base (leva 267), um título ativo por vez (o da Adversidade soma no
        acerto e no dano pelo PV perdido; o de vantagem vale por --tecnica), a arma do Sistema soma o dado do rank dela, o item
        equipado soma atributo e o nível que sobe enche PV e mana."""
        from engine import combat
        from engine.apply import apply_turn

        sys_rules = self.c.universe.rules("system")
        warns = lambda rep: [w["code"] for w in rep.warnings]  # noqa: E731
        self.assertIn("PLAYER_SKILL_MISSING", warns(validate_campaign(self.c)))
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["abilities"]["techniques"] += [sk["technique"] for sk in sys_rules["starting_skills"]["skills"]]
        sheet["stats"]["mana"] = {"current": 30, "max": 30, "category": "rank_e"}
        sheet["stats"]["attributes"]["INT"] += 2
        sheet["stats"]["points"]["extra"] = 2
        sheet["titles"] = [{"name": "Quem Superou a Adversidade", "effect": "x", "active": True, "mechanics": {"bonus_per_10pct_hp_lost": 1}},
                           {"name": "Matador de Lobos", "effect": "x", "active": True,
                            "mechanics": {"advantage": {"when": "contra fera", "counter": "o que não é fera"}}}]
        sheet["inventory"] = {"carried": [{"id": "item_presa", "name": "Presa de Kasaka", "weapon": "adaga", "rank": "C", "qty": 1},
                                          {"id": "item_brinco", "name": "Brinco", "qty": 1, "kind": "brincos", "mechanics": {"FOR": 3}}],
                              "equipped": {"brincos": "item_brinco"}}
        sheet["stats"]["hp"]["current"] = 15
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        goblin = {"id": "npc_goblin", "kind": "npc", "status": "alive", "profile": {"name": "Goblin", "race": "race_humano"},
                  "monster": {"guild_rank": "E"}, "stats": {"attributes": {}, "hp": {"current": 10, "max": 10}, "ac": 5},
                  "location": None, "conditions": []}
        (self.c.root / "entities" / "characters" / "npc_goblin.json").write_text(json.dumps(goblin), encoding="utf-8")
        c = Campaign.open("sonda")
        rep = validate_campaign(c)
        self.assertNotIn("PLAYER_SKILL_MISSING", warns(rep))
        self.assertIn("op set stats.mana.max 62", str(rep.warnings))  # E 30 + 16 × 2 de INT (leva 267: 10 dava ~60% do Jinwoo)
        self.assertIn("TITLES_ACTIVE", warns(rep))
        self.assertEqual(R.effective_attribute(c.universe, c.character("pc_jin"), "FOR")[0], 17)  # o brinco equipado

        line = combat.run_attack(c, "pc_jin", "npc_goblin", weapon="adaga", rng=lambda n: 15)["line"]
        self.assertIn("Presa de Kasaka (item C): +2d8", line)
        self.assertIn("15/30 de PV perdido → +5", line)  # 50% perdido: +5 no acerto e no dano
        combat.run_attack(c, "pc_jin", "npc_goblin", weapon="adaga", tecnica="Matador de Lobos", rng=lambda n: 15)
        sheet["stats"]["hp"]["current"] = 8  # abaixo de 30%: a Tenacidade parte o golpe ao meio
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        out = combat.run_attack(Campaign.open("sonda"), "npc_goblin", "pc_jin", rng=lambda n: 19)
        self.assertIn("🛡️ Tenacidade", out["line"])
        self.assertEqual(out["taken"], out["damage"] // 2)

        (self.c.root / "entities" / "characters" / "npc_goblin.json").unlink()  # a sonda do golpe, sem ficha completa
        sheet["stats"]["hp"] = {"current": 5, "max": 12}  # o PV derivado da VIT 12 (HP_DERIVED)
        sheet["stats"]["mana"]["max"] = 50
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        tid, _ = __import__("engine.turns", fromlist=["new_turn"]).new_turn(c, "abate", "")
        rel = f"turns/{tid}.json"
        turn = c.load_copy(rel)
        turn["intent"] = {**turn["intent"], "type": "combat.attack", "summary": "abate"}
        turn["resolution"], turn["narrative"] = "abate", "Subiu de nível."
        file = "entities/characters/pc_jin.json"
        turn["state_changes"] = [{"by": "rules", "op": "set", "file": file, "path": "stats.xp", "value": 200, "reason": "abate:E:20"},
                                 {"by": "rules", "op": "set", "file": file, "path": "stats.level", "value": 2, "reason": "nivel:2"},
                                 {"by": "rules", "op": "inc", "file": file, "path": "stats.points.unspent", "value": 5, "reason": "nivel:2"}]
        c.write_now(rel, turn)
        warned = str(apply_turn(Campaign.open("sonda"), tid))
        self.assertIn("LEVEL_UP_HEAL", warned)

    def gear(self, carried, equipped, traits=()):
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["inventory"] = {"carried": carried, "equipped": equipped}
        sheet["abilities"]["traits"] = list(traits)
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        return Campaign.open("sonda")

    def test_the_slots_take_only_their_kind(self):
        """Leva 268 (autor 02/12, 'nem os slots de equipamento bem feitos'): o SL declara os slots do cânone mais mãos e pés
        (rules/system.json#equipment.slots); o apply recusa slot que não existe, item fora do inventário, tipo que não cabe e
        o mesmo item em dois slots. O par de adagas são dois itens, um em cada mão."""
        colar = {"id": "item_colar", "name": "Colar", "qty": 1, "kind": "colar"}
        adaga = lambda i: {"id": f"item_adaga_{i}", "name": "Adaga", "qty": 1, "weapon": "adaga"}  # noqa: E731
        ok = self.gear([colar, adaga(1), adaga(2)], {"colar": "item_colar", "arma": "item_adaga_1", "segunda_mao": "item_adaga_2"})
        self.assertFalse({"SLOT_UNKNOWN", "SLOT_KIND", "SLOT_TWICE", "SLOT_ITEM_MISSING"} & set(validate_campaign(ok).codes()))
        for equipped, code in (({"orelha": "item_colar"}, "SLOT_UNKNOWN"), ({"anel": "item_colar"}, "SLOT_KIND"),
                               ({"colar": "item_sumido"}, "SLOT_ITEM_MISSING"),
                               ({"arma": "item_adaga_1", "segunda_mao": "item_adaga_1"}, "SLOT_TWICE")):
            self.assertIn(code, validate_campaign(self.gear([colar, adaga(1)], equipped)).codes(), equipped)
        from engine.universe import get_universe  # o MT não declara slots: o nome do slot segue livre
        self.assertEqual((get_universe("mushoku_tensei").optional_rules("system").get("equipment") or {}).get("slots"), None)

    def test_the_set_pays_its_top_tier_and_the_dagger_pair_adds_strength(self):
        """Leva 268 (autor 02/12): a Coroa do Monarca dos Demônios (fanmtl 131, 135) com 2 peças dá todos +5, com 3 todos +10
        (o degrau é o total, não soma); o conjunto que o Mestre cria grava os degraus na peça (set_effects). O par das Adagas
        do Rei Demônio (fanmtl 237) soma o mod de FOR no golpe da adaga, por cima da AGI (finesse)."""
        from engine import combat
        crown = lambda k, a, b: {"id": f"item_{k}", "name": k, "qty": 1, "kind": k, "set": "coroa_monarca_demonios",  # noqa: E731
                                 "mechanics": {a: 20, b: 20}}
        pieces = [crown("brincos", "FOR", "VIT"), crown("colar", "AGI", "INT"), crown("anel", "PER", "INT")]
        u = self.c.universe
        two = self.gear(pieces, {"brincos": "item_brincos", "colar": "item_colar"}).character("pc_jin")
        self.assertEqual(R.effective_attribute(u, two, "FOR")[0], 14 + 20 + 5)
        self.assertEqual(R.effective_attribute(u, two, "PER")[0], 12 + 5)
        three = self.gear(pieces, {"brincos": "item_brincos", "colar": "item_colar", "anel": "item_anel"}).character("pc_jin")
        self.assertEqual(R.effective_attribute(u, three, "PER")[0], 12 + 20 + 10)
        self.assertIn("Coroa do Monarca dos Demônios (3 peças)", " ".join(R.effective_attribute(u, three, "PER")[1]))
        own = [{"id": f"item_luva_{i}", "name": "Luva", "qty": 1, "kind": k, "set": "set_lobo", "set_name": "Pele do Lobo",
                "set_effects": [{"pieces": 2, "mechanics": {"AGI": 1}}]} for i, k in ((1, "luvas"), (2, "botas"))]
        mine = self.gear(own, {"maos": "item_luva_1", "pes": "item_luva_2"}).character("pc_jin")
        self.assertEqual(R.effective_attribute(u, mine, "AGI")[0], 13 + 1)
        dagger = lambda i: {"id": f"item_dk_{i}", "name": "Adaga do Rei Demônio", "qty": 1, "weapon": "adaga", "rank": "S",  # noqa: E731
                            "set": "adagas_rei_demonio"}
        goblin = {"id": "npc_goblin", "kind": "npc", "status": "alive", "profile": {"name": "Goblin", "race": "race_humano"},
                  "monster": {"guild_rank": "E"}, "stats": {"attributes": {}, "hp": {"current": 99, "max": 99}, "ac": 5},
                  "location": None, "conditions": []}
        (self.c.root / "entities" / "characters" / "npc_goblin.json").write_text(json.dumps(goblin), encoding="utf-8")
        one = self.gear([dagger(1), dagger(2)], {"arma": "item_dk_1"})
        self.assertNotIn("damage_mod_of", combat.run_attack(one, "pc_jin", "npc_goblin", weapon="adaga", rng=lambda n: 15)["line"])
        pair = self.gear([dagger(1), dagger(2)], {"arma": "item_dk_1", "segunda_mao": "item_dk_2"})
        line = combat.run_attack(pair, "pc_jin", "npc_goblin", weapon="adaga", rng=lambda n: 15)["line"]
        self.assertIn("Adagas do Rei Demônio (2 peças): + mod FOR +2 no dano", line)
        self.assertIn("AGI 13", line)  # a finesse segue: a AGI acerta e fere

    def test_the_system_inventory_weighs_nothing(self):
        """Leva 268 (fanmtl 19, 21, 27; SL-23 da klein: 66 cristais pesavam 444 kg): o traço jogador_do_sistema do catálogo do SL
        é dimensional; o item com container nele não pesa, e quem não tem o traço não guarda nele."""
        stack = {"id": "item_cristal", "name": "Cristal de mana E", "qty": 66, "weight_kg": 6.6}
        trait = {"id": "jogador_do_sistema", "kind": "dadiva", "name": "Jogador do Sistema", "effect": "x", "source": "x"}
        warns = lambda c: [w["code"] for w in validate_campaign(c).warnings]  # noqa: E731
        self.assertIn("OVERLOADED", warns(self.gear([stack], {}, [trait])))
        kept = self.gear([dict(stack, container="jogador_do_sistema")], {}, [trait])
        self.assertNotIn("OVERLOADED", warns(kept))
        self.assertNotIn("CONTAINER_UNKNOWN", validate_campaign(kept).codes())  # o catálogo do SL dá o dimensional_storage
        self.assertIn("CONTAINER_UNKNOWN", validate_campaign(self.gear([dict(stack, container="jogador_do_sistema")], {})).codes())

    def test_the_kill_without_xp_warns(self):
        """DEV-20261201-SL-22 (klein T000068): 11 goblins E mortos na luta simulada e o Jogador sem o xp; o apply avisa com o op
        pronto (rules/progression.json#levels.xp_by_kill); com o xp pago, nada."""
        from support import op

        for cid, boss in (("npc_goblin", False), ("npc_goblin_2", False), ("npc_rei", True)):
            m = {"id": cid, "kind": "npc", "status": "alive", "profile": {"name": cid, "race": "race_humano"},
                 "monster": {"guild_rank": "E", **({"boss": True} if boss else {})},
                 "stats": {"attributes": {}, "hp": {"current": 10, "max": 10}, "ac": 5}, "location": None, "conditions": []}
            (self.c.root / "entities" / "characters" / f"{cid}.json").write_text(json.dumps(m), encoding="utf-8")
        enc = {"id": "enc_0001", "active": True, "round": 1, "order": [], "log": [],
               "participants": [{"id": "pc_jin", "side": "jin"}, *({"id": g, "side": "gob"} for g in ("npc_goblin", "npc_goblin_2", "npc_rei"))]}
        (self.c.root / "world" / "encounter.json").write_text(json.dumps(enc), encoding="utf-8")
        from engine.apply import xp_unpaid

        c = Campaign.open("sonda")
        kills = [op("rules", "set", f"entities/characters/{g}.json", "status", "dead") for g in ("npc_goblin", "npc_goblin_2", "npc_rei")]
        warned = xp_unpaid(c, {"state_changes": kills})
        self.assertIn("stats.xp 120", warned)  # 2 × 10 + o chefe E × 10
        self.assertIn("abate:E:2", warned)
        paid = op("rules", "inc", "entities/characters/pc_jin.json", "stats.xp", 120, reason="abate:E:2, abate:E:1 (chefe)")
        self.assertIsNone(xp_unpaid(c, {"state_changes": [*kills, paid]}))
        self.assertIsNone(xp_unpaid(c, {"state_changes": kills[:0]}))
        # o reforço que entra por append no turno também é do outro lado (klein T000068: 9 dos 11 goblins)
        tid = self.propose(intent={"type": "combat.attack"}, state_changes=[
            op("rules", "append", "world/encounter.json", "participants", {"id": "npc_goblin_3", "side": "gob"}),
            op("rules", "set", "entities/characters/npc_goblin_3.json", "status", "dead")])
        (self.c.root / "entities" / "characters" / "npc_goblin_3.json").write_text(
            (self.c.root / "entities" / "characters" / "npc_goblin.json").read_text(encoding="utf-8"), encoding="utf-8")
        self.assertIn("abate:E:1", xp_unpaid(Campaign.open("sonda"), Campaign.open("sonda").load(f"turns/{tid}.json")))

    def test_the_money_runs_on_the_pcs_clock(self):
        """Leva 270 (DEV-20261202-SL-30, autor 02/12: 'ano é mais de 10 campanhas'): o que o PC aplica rende por semana, cada
        tabela tem a média que diz, a financeira roda a 20% a cada 3 dias com a perda só em número, e o imóvel começa no
        officetel do KB; o oráculo não decide dividendo nem rendimento (ORACLE_IS_RULE)."""
        inv = self.c.universe.rules("economy")["investments"]
        for name, piece in inv["pieces"].items():
            rows = piece["weekly_table"]
            self.assertEqual([r["range"][0] for r in rows][0], 1, name)
            self.assertEqual(rows[-1]["range"][1], 20, name)
            mean = sum((r["range"][1] - r["range"][0] + 1) * r["change_pct"] for r in rows) / 20
            self.assertAlmostEqual(mean, piece["mean_pct"], places=2, msg=name)
        rows = inv["ipo"]["first_week_table"]  # o IPO: a 1ª semana da cota
        self.assertAlmostEqual(sum((r["range"][1] - r["range"][0] + 1) * r["change_pct"] for r in rows) / 20,
                               inv["ipo"]["mean_pct"], places=2)
        self.assertIn("negocio", inv["pieces"])
        self.assertIn("40%", inv["financiamento"]["limit"])
        self.assertIn("20%", inv["financeira"]["rule"])
        self.assertIn("sem cena", inv["financeira"]["loss"])
        self.assertIn("taxa anual", inv["never"])
        self.assertEqual(self.c.universe.rules("economy")["items"]["officetel_seul"]["base"], 308000000)
        why = "a faixa vem do que se sabe da guilda e da obra"
        self.assertEqual(R.oracle_misuse(self.c.universe, "As guildas pagam dividendo aos acionistas?", why)[0], "ORACLE_IS_RULE")
        self.assertIsNone(R.oracle_misuse(self.c.universe, "A Guilda dos Caçadores é listada na bolsa?", why))
        from engine.universe import get_universe  # o MT não tem a tabela: o rio que rende peixe é do oráculo
        self.assertIsNone(R.oracle_misuse(get_universe("mushoku_tensei"), "O rio rende peixe nesta época?", why))

    def test_the_hiring_party_rolls_its_hidden_truth(self):
        """Leva 271 (autor 02/12: 'até agora não aconteceu uma vez'): o grupo que contrata caçador fraco rola se é predador
        (1 em 8; 1d4: contrato do Taeshik ou saque do Dongsuk) ao virar estado, e o Sistema reage pela missão de emergência
        que já existe; a consulta 'carregador' leva à regra."""
        hp = self.c.universe.rules("portals")["hired_party"]
        self.assertIn("1d8", hp["roll"])
        self.assertIn("1 = predador", hp["roll"])
        self.assertEqual(set(hp["kinds"]), {"saque", "contrato"})
        self.assertIn("antes de o PC entrar no portal", hp["when"])
        self.assertIn("rules/system.json#daily_quest.emergency_quest", hp["system"])
        self.assertIn("rank público", hp["never"])
        found = [e for e in lookup.index_entries("solo_leveling") if lookup.table_score(e, "carregador na raide do Bae") > 0]
        self.assertTrue(any("rules/portals.json#hired_party" in e["see"] for e in found), found)

    def test_the_portal_left_open_warns(self):
        """Leva 272 (DEV-20261202-SL-31, klein T000043–T000092: o Duplo ficou aberto e o relógio de ruptura correu 3 dias): o PC
        que sai de um portal aberto, sem closed nem agendado dele no turno, ganha PLACE_LEFT_OPEN; o Duplo tem regra de
        fechamento."""
        from engine.errors import Report

        self.assertIn("condição do templo", self.c.universe.rules("portals")["double"]["close"])
        loc = {"id": "loc_portal_x", "name": "Portal D", "kind": "portal", "parent": None, "closed": False,
               "clock": {"name": "ruptura", "segments": 7, "filled": 1, "cadence_days": 1, "next_tick_day": 1}}
        (self.c.root / "world" / "locations").mkdir(parents=True, exist_ok=True)
        (self.c.root / "world" / "locations" / "loc_portal_x.json").write_text(json.dumps(loc), encoding="utf-8")
        c = Campaign.open("sonda")
        rel = c.character_path("pc_jin")
        start = dict(c.character("pc_jin"), location="loc_portal_x")
        leave = {"by": "gm", "op": "set", "file": rel, "path": "location", "value": "loc_rua"}

        def codes(*extra):
            rep = Report()
            opt_in.check_left_open(c, {"state_changes": [leave, *extra]}, rep, {rel: start})
            return [w["code"] for w in rep.warnings]

        self.assertIn("PLACE_LEFT_OPEN", codes())
        self.assertNotIn("PLACE_LEFT_OPEN", codes({"op": "set", "file": "world/locations/loc_portal_x.json", "path": "closed",
                                                   "value": True}))
        self.assertNotIn("PLACE_LEFT_OPEN", codes({"op": "append", "file": "agent_state/world.json", "path": "scheduled",
                                                   "value": {"id": "SCH9", "event": {"location": "loc_portal_x"}}}))

    def test_a_public_job_post_has_candidates_by_its_band(self):
        """DEV-20261212-SL-74 (klein T000211: 'há candidatura de primeira linha?' ao oráculo numa vaga divulgada à Coreia por um
        S de fama global; autor 12/12, 'Pela faixa, 3 finalistas', 'Perícia da função, CD pelo cargo', a recusa 'Sempre'): quem se
        candidata sai da faixa do post, o oráculo recusa a pergunta e o teste lê a CD do cargo na regra."""
        from engine.checks import resolve_dc

        why = "a vaga saiu de um perfil com fama global"
        for q in ("Entre as candidaturas à vaga de marketing há alguém de primeira linha?",
                  "Chega um currículo bom para o Diretor Geral até as 13h?"):
            self.assertEqual(R.oracle_misuse(self.c.universe, q, why)[0], "ORACLE_IS_RULE", q)
        hiring = self.c.universe.rules("economy")["hiring"]
        self.assertEqual((hiring["finalists"], hiring["by_band"]["nacional"]["attribute"]), (3, [18, 19]))
        self.assertEqual(resolve_dc(self.c, "rule:economy#hiring.dc.direcao")[0], 18)
        found = [e for e in lookup.index_entries("solo_leveling") if lookup.table_score(e, "abrir vaga e testar candidato") > 0]
        self.assertTrue(any("rules/economy.json#hiring" in e["see"] for e in found), found)

    def test_the_tower_rolls_each_floor_and_its_guardians_have_a_sheet(self):
        """DEV-20261210-SL-65 (klein T000195–T000196; autor 11/12, '2d10+39, como o portal' e 'Quando o PC chega ao andar'): o
        lugar de andares nasce com a população de cada andar de massa rolada no turno; passar do andar do guardião pede a
        ficha dele em floors.guardian_ids."""
        from engine.errors import Report

        rel = "world/locations/loc_torre.json"
        fl = {"total": 5, "cleared": 0, "guardians": [3], "boss_floor": 5, "population": {"1": 44, "2": 51, "4": 39}}
        tower = {"id": "loc_torre", "name": "Torre", "kind": "portal", "parent": None, "floors": fl}
        rolls = [{"id": f"r{n}", "purpose": f"população do loc_torre andar {n}"} for n in (1, 2, 4)]
        create = {"by": "gm", "op": "create", "file": rel, "value": tower}

        def codes(turn, before, now):
            c = Campaign.open("sonda")
            (c.root / "world" / "locations").mkdir(parents=True, exist_ok=True)
            (c.root / rel).write_text(json.dumps(now), encoding="utf-8")
            rep = Report()
            opt_in.check_floors(Campaign.open("sonda"), turn, rep, {rel: before})
            return [e["code"] for e in rep.errors]

        self.assertEqual(codes({"state_changes": [create], "rolls": rolls}, None, tower), [])
        self.assertEqual(codes({"state_changes": [create], "rolls": rolls[:2]}, None, tower), ["FLOORS_POPULATION"])
        no_pop = dict(tower, floors=dict(fl, population={"1": 44}))
        self.assertEqual(codes({"state_changes": [create], "rolls": rolls}, None, no_pop), ["FLOORS_POPULATION"])
        climb = {"state_changes": [{"by": "gm", "op": "set", "file": rel, "path": "floors.cleared", "value": 3}]}
        up = dict(tower, floors=dict(fl, cleared=3))
        self.assertEqual(codes(climb, tower, up), ["FLOORS_GUARDIAN"])
        self.assertEqual(codes(climb, tower, dict(up, floors=dict(up["floors"], guardian_ids={"3": "pc_jin"}))), [])
        self.assertEqual(codes(climb, tower, dict(tower, floors=dict(fl, cleared=2))), [])

    def test_beyond_the_army_is_the_max_mana(self):
        """DEV-20261210-SL-66 (klein T000196: INT 96, os 122 afogados se desfizeram nas 300 vagas; autor 11/12, 'A mana
        máxima'): da faixa além para cima a reserva é a mana máxima, com piso no limite da semente."""
        from engine import troops

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))

        def cap(intel, mana):
            jin["stats"]["attributes"]["INT"] = jin["stats"]["attributes_base"]["INT"] = intel
            jin["stats"]["mana"] = {"current": mana, "max": mana}
            path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
            c = Campaign.open("sonda")
            return troops.capacity(c, c.character("pc_jin"))
        self.assertEqual(cap(101, 1406)[0], 1406)
        self.assertIn("stats.mana.max, 1406", cap(101, 1406)[1])
        self.assertEqual(cap(50, 200)[0], 300)
        self.assertEqual(cap(35, 900)[0], 100)

    def test_the_seed_grows_the_shop_shows_the_rank_and_the_crystal_has_a_buyer(self):
        """Leva 272 (autor 02/12, pop-ups): a semente segue a curva ×3 até o além, paga ao chamar, com teto de força no S até
        o Job Change e forma pela faixa (SL-32); 'em todos' são os sete atributos (SL-33); a Loja mostra o rank do Jogador e
        o cristal tem comprador 24 h, sem oráculo (SL-34)."""
        sysr = self.c.universe.rules("system")
        seed = sysr["summon_seed"]
        self.assertEqual(list(seed["by_band"].values()), [1, 3, 10, 30, 100, 300])
        self.assertEqual(set(seed["form_by_band"]), set(seed["by_band"]))
        self.assertIn("ao chamar", seed["cost"]["mana_per_head"])
        self.assertIn("26–30", seed["strength_cap"])
        self.assertIn("CAR e SOR", sysr["status_window"]["rule"])
        self.assertIn("rank real", sysr["shop"]["catalog"]["window"])
        self.assertIn("24 h", self.c.universe.rules("economy")["crystals"]["buyers"]["who"])
        hit = R.oracle_misuse(self.c.universe, "O posto de compra de cristais atende de madrugada?", "a raide acaba tarde")
        self.assertEqual(hit[0], "ORACLE_IS_RULE")
        # leva 305: a palavra com acento casa com a pergunta dobrada (a 'pedra de essência' da leva 300 nunca casava)
        self.assertEqual(R.oracle_misuse(self.c.universe, "O posto compra pedra de essência à noite?", "a raide acaba tarde")[0],
                         "ORACLE_IS_RULE")
        found = [e for e in lookup.index_entries("solo_leveling") if lookup.table_score(e, "vender cristal de madrugada") > 0]
        self.assertTrue(any("rules/economy.json#crystals.buyers" in e["see"] for e in found), found)

    def test_luck_ten_gives_nothing(self):
        """Sorte 10 em toda ficha é sorte nenhuma: crítico só no 20 e nenhuma rerrolagem."""
        pc = self.c.character("pc_jin")
        self.assertEqual(opt_in.crit_from(self.c, pc), 20)
        self.assertEqual(opt_in.rerolls_per_day(self.c, pc), 0)

    def test_the_board_lists_seoul_today(self):
        """T-011: a lista de portais existe antes de o PC olhar (o board do dia de hoje)."""
        report: list = []
        opt_in.daily_tables(self.c, self.c.today(), self.c.today(), report)
        seoul = [line for line in report if "portais de Seul" in line]
        self.assertEqual(len(seoul), 1)
        n = int(re.search(r": (\d+) novos", seoul[0]).group(1))
        self.assertTrue(20 <= n <= 40, seoul[0])  # Seul: 20–40 por dia (T-011)

    def test_the_board_says_today_not_the_absolute_day(self):
        """DEV-20261210-SL-64 (klein T000192): o id SEL7-6 é do dia absoluto 7, o relógio mostrava 'dia 8' e o Mestre leu
        'dia anterior' (provavel 70%) no portal do dia (incerto 50%). O quadro e o relatório dizem a idade de cada portal."""
        report: list = []
        today = self.c.today()
        opt_in.daily_tables(self.c, today - 3, today, report)  # o turno começa no dia seguinte ao start
        self.assertTrue(any(f"portais de Seul, hoje (dia absoluto {today})" in line for line in report), report)
        self.assertTrue(any("portais de Seul, há 2 dias" in line for line in report), report)
        text = opt_in.board_text(self.c, "portais_seul")
        self.assertIn(f"SEL{today}-", text)
        self.assertRegex(text, rf"SEL{today}-\d+ \(hoje\)")
        self.assertRegex(text, rf"SEL{today - 1}-\d+ \(ontem\)")
        # DEV-20261210-SL-68 (klein, dia 9: SEL3-1, SEL7-6 e SEL7-14 fechados na lista dos B abertos): o lugar fechado sai,
        # o vendido diz o dono
        closed, sold = f"SEL{today}-1", f"SEL{today}-2"
        for rid, extra in ((closed, {"closed": True, "rights_owner": "pc_jin"}), (sold, {"rights_owner": "fac_tigre"})):
            self.c.write_now(f"world/locations/loc_portal_{rid.lower().replace('-', '_')}.json",
                             {"id": f"loc_portal_{rid.lower().replace('-', '_')}", "name": rid, "kind": "portal", **extra})
        text = opt_in.board_text(self.c, "portais_seul")
        self.assertNotRegex(text, rf"{closed} \(")
        self.assertIn(f"{sold} (hoje, dono: fac_tigre)", text)

    def test_the_s_is_the_associations_and_the_b_has_a_way_in(self):
        """DEV-20261210-SL-64 (autor 10/12): o S sai do leilão (coalizão da Associação, o saque de quem entra); o lote C–A
        tem alerta no dia, dono visível e revenda como rota."""
        portals = json.loads((REPO / "universes/solo_leveling/rules/portals.json").read_text(encoding="utf-8"))
        self.assertEqual(portals["auction"]["ranks"], ["C", "B", "A"])
        self.assertIn("aberto por regra", portals["auction"]["alert"]["rule"])  # o lote fecha à meia-noite do 1º lance (#close)
        self.assertNotIn("do dia: incerto", portals["auction"]["owner_at_creation"])
        self.assertIn("steps", portals["mobilization"]["coalition"])
        self.assertIn("raid_split", portals["mobilization"]["coalition"]["haul"])
        routes = {r["id"] for r in portals["entry_routes"]["routes"]}
        self.assertTrue({"revenda", "alerta", "convocacao"} <= routes, routes)

    def test_the_body_pays_the_stone_and_the_guild_can_be_founded(self):
        """DEV-20261210-SL-68 (autor 10/12): a pedra de essência por corpo é a renda (a tabela ×10 que era do cristal), o
        chefe 10×; o cristal minerado vira o extra a 1/5; o material a 1/5 da pedra; a guilda se registra com mestre + 1."""
        rules = REPO / "universes/solo_leveling/rules"
        eco = json.loads((rules / "economy.json").read_text(encoding="utf-8"))
        stone, crystal = eco["essence_stones"]["by_rank"], eco["crystals"]["by_rank"]
        self.assertEqual((stone["C"], stone["B"]), (5_000_000, 50_000_000))
        self.assertEqual({r: v * 5 for r, v in crystal.items()}, stone)
        self.assertEqual(eco["essence_stones"]["boss_multiplier"], 10)
        self.assertIn("1/5", eco["body_material"]["rule"])
        self.assertEqual(eco["raid_haul"]["by_rank"]["B"], 3_000_000_000)  # a régua do lance não mudou
        guild = json.loads((rules / "guild.json").read_text(encoding="utf-8"))
        self.assertIn("mais 1 caçador", guild["founding"]["requires"])
        self.assertIn("10%", guild["founding"]["after"])
        portals = json.loads((rules / "portals.json").read_text(encoding="utf-8"))
        self.assertIn("2d10+39", portals["place"]["fields"]["population"])

    def test_the_rare_table_skips_the_empty_day(self):
        """Leva 270: o IPO (1d10-9) cai em ~1 dia de 10; o dia sem nada não lança linha nem relatório."""
        report: list = []
        today = self.c.today()
        opt_in.daily_tables(self.c, today - 29, today, report)
        ipo = [line for line in report if "IPOs" in line]
        self.assertTrue(1 <= len(ipo) <= 9, report)  # 30 dias: nunca todo dia, quase nunca nenhum (semente fixa)
        board = self.c.load_copy("world/board.json", {})
        self.assertEqual(len({r["day"] for r in board.get("ipo_seul", [])}), len(ipo))

    def test_the_system_is_a_checked_patron_of_a_native(self):
        """P-SL-14: o Jogador é nativo e tem o Sistema como patrono; o config.patron dele é conferido como o do reencarnado
        (origins.json#patron.native_origin). Sem a chave, só o aviso PATRON_WITHOUT_ORIGIN e nada conferido."""
        from engine import sm_rules
        from engine.errors import Report
        meta = json.loads((self.c.root / "campaign.json").read_text(encoding="utf-8"))
        meta["config"]["patron"] = {"id": "npc_sistema", "name": "o Sistema", "presence": "ativo", "counterpart": "investidor"}
        (self.c.root / "campaign.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        rep = Report()
        sm_rules._config_and_origin(c, rep, {"pc_jin": c.character("pc_jin")}, 1)
        self.assertIn("PATRON_INCOMPLETE", rep.codes())  # faltam domain, personality, why_this_soul, intervention
        self.assertNotIn("PATRON_WITHOUT_ORIGIN", [w["code"] for w in rep.warnings])

    def test_the_association_measures_and_the_rank_jumps(self):
        """P-SL-08: a reavaliação (anime S2 ep. 7) leva o Jogador de E a S numa medida, sem quest no rank;
        sem o NPC que mediu, recusa (rules/guild.json#promotion.by_measure)."""
        from engine.apply_sheet import _check_guild_promotion
        from engine.errors import Report
        (self.c.root / "entities" / "characters" / "npc_woo.json").write_text(json.dumps(
            {"id": "npc_woo", "kind": "npc", "status": "alive", "profile": {"name": "Woo Jinchul"}}), encoding="utf-8")
        c, old, new = Campaign.open("sonda"), {"rank": "E", "completed": {}}, {"rank": "S", "completed": {}}
        rep = Report()
        _check_guild_promotion(c, rep, "pc_jin", old, new, [])
        self.assertIn("GUILD_PROMOTION", rep.codes())
        rep = Report()
        _check_guild_promotion(c, rep, "pc_jin", old, new, ["guilda:npc_woo; a reavaliação"])
        self.assertEqual(rep.codes(), ["CANON_CALLED", "CANON_CALLED"])  # o S chama o Choi e o Baek (o teste abaixo)

    def test_the_new_s_calls_the_works_guild_masters(self):
        """DEV-20261203-SL-36 (klein T000126; autor 03/12): o S novo chama o Choi Jong-in e o Baek Yoonho (anime S2 ep. 7);
        sem a ficha pelo canon_ref e a decisão deles no turno, a promoção recusa (rules/guild.json#reevaluation.calls).
        O rank que a lista não tem (A) não chama ninguém."""
        from engine.apply_sheet import _check_guild_promotion
        from engine.errors import Report
        chars = self.c.root / "entities" / "characters"
        for cid, ref, name in (("npc_woo", None, "Han"), ("npc_choi", "char_choi_jongin", "Choi Jong-in"),
                               ("npc_baek", "char_baek_yoonho", "Baek Yoonho")):
            (chars / f"{cid}.json").write_text(json.dumps({"id": cid, "kind": "npc", "status": "alive", "canon_ref": ref,
                                                           "profile": {"name": name}}), encoding="utf-8")
        c, old, reason = Campaign.open("sonda"), {"rank": "E", "completed": {}}, ["guilda:npc_woo"]
        rep = Report()
        _check_guild_promotion(c, rep, "entities/characters/pc_jin.json", old, {"rank": "S"}, reason, {"npc_choi"})
        self.assertEqual(rep.codes(), ["CANON_CALLED"])
        self.assertIn("npc_baek", str(rep.errors))
        rep = Report()
        _check_guild_promotion(c, rep, "entities/characters/pc_jin.json", old, {"rank": "S"}, reason, {"npc_choi", "npc_baek"})
        self.assertEqual(rep.codes(), [])
        rep = Report()
        _check_guild_promotion(c, rep, "entities/characters/pc_jin.json", old, {"rank": "A"}, reason, set())
        self.assertEqual(rep.codes(), [])

    def test_the_works_people_enter_by_canon_ref(self):
        """DEV-20261203-SL-36 (klein T000090): a 'Guilda Tigre Branco' criada sem canon_ref recusa (CANON_UNLINKED, o
        apply e o validate); o nome da obra no parêntese e o apelido também casam; o da Associação do Japão não é o da
        Coreia; e o turn new aponta (📎) os da obra da organização citada que ainda não têm ficha."""
        from engine.apply_sheet import _check_canon_links
        from engine.canon import canon_named
        from engine.errors import Report
        from engine.lookup import canon_cast_line
        u = self.c.universe
        self.assertEqual(canon_named(u, "Guilda Tigre Branco"), "org_guilda_tigre_branco")
        self.assertEqual(canon_named(u, "White Tiger Guild"), "org_guilda_tigre_branco")
        self.assertEqual(canon_named(u, "Associação de Caçadores do Japão"), "org_associacao_japao")
        self.assertEqual(canon_named(u, "Associação de Caçadores da Coreia"), "org_associacao")
        self.assertIsNone(canon_named(u, "Lâmina Negra"))
        c = Campaign.open("sonda")
        c.stage("entities/factions/fac_tb.json", {"id": "fac_tb", "name": "Guilda Tigre Branco", "agenda": "", "clocks": [],
                                                  "members": [], "canon_ref": None})
        rep = Report()
        _check_canon_links(c, rep)
        self.assertEqual(rep.codes(), ["CANON_UNLINKED"])
        (c.root / "entities" / "factions").mkdir(parents=True, exist_ok=True)
        (c.root / "entities" / "factions" / "fac_tb.json").write_text(json.dumps(c.load("entities/factions/fac_tb.json")),
                                                                     encoding="utf-8")
        self.assertIn("CANON_UNLINKED", validate_campaign(Campaign.open("sonda")).codes())
        line = canon_cast_line(self.c, "ir à Guilda Tigre Branco", "")
        self.assertIn("char_baek_yoonho", line)
        self.assertIn("char_ahn_sangmin", line)
        self.assertIsNone(canon_cast_line(self.c, "ir à Guilda Tigre Branco", "a Guilda Tigre Branco de novo"))
        self.assertIsNone(canon_cast_line(self.c, "comer tteokbokki na barraca", ""))

    def _arena(self):
        """O Jin de INT 27 (faixa S: 30 de uma vez; a força da faixa abaixo, A) com o traço de invocação, um orc C, um chefe S
        e o encontro na rodada 1."""
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["stats"]["attributes"]["INT"] = sheet["stats"]["attributes_base"]["INT"] = 27
        sheet["stats"]["hp"] = {"current": 300, "max": 300}  # o piso de PV do rank S
        sheet["stats"]["mana"] = {"current": 200, "max": 200}
        sheet["abilities"]["traits"] = [{"id": "invocacao", "name": "Invocação", "effect": "chama criaturas de mana"}]
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")

        def monster(cid, rank, hp, ac, boss=False):
            m = {"id": cid, "kind": "npc", "status": "alive",
                 "profile": {"name": cid, "race": None, "physically_adult": True, "appearance": "monstro"},
                 "monster": {"guild_rank": rank, "species": cid, "stats_reason": "teste", **({"boss": True} if boss else {})},
                 "stats": {"attributes": {a: 20 for a in ("FOR", "VIT", "AGI", "INT", "PER", "CAR", "SOR")}, "hp": {"current": hp, "max": hp},
                           "mana": {"current": 0, "max": 0}, "ac": ac},
                 "abilities": {"disciplines": {}, "sword": {"school": None, "rank": None}, "touki": None, "traits": [], "techniques": [],
                               "silent_casting": [], "languages": []},
                 "inventory": {"carried": [], "equipped": {}}, "location": None, "conditions": []}
            (self.c.root / "entities" / "characters" / f"{cid}.json").write_text(json.dumps(m), encoding="utf-8")
        monster("npc_orc", "C", 80, 15)
        monster("npc_rei", "S", 600, 22, boss=True)
        enc = {"id": "enc_0001", "active": True, "round": 1, "order": ["pc_jin", "npc_rei", "npc_orc"], "log": [],
               "participants": [{"id": "pc_jin", "side": "jin"}, {"id": "npc_orc", "side": "monstros"},
                                {"id": "npc_rei", "side": "monstros"}]}
        (self.c.root / "world" / "encounter.json").write_text(json.dumps(enc), encoding="utf-8")
        self.c = Campaign.open("sonda")

    def test_the_summoned_army_fights_as_a_troop(self):
        """DEV-20261203-SL-40 (klein T000141, autor 03/12: 'O meu personagem deveria invocar e atacar também'; 'imagine quando eu
        tiver as sombras'): a legião chamada só distraía. A massa é uma ficha de tropa: engine tropa chamar paga a mana e a põe no
        encontro logo depois do dono; o golpe rola um d20 por cabeça, cada acerto num capanga derruba um, no resto o dano do rank
        por acerto; quantas cabem em volta pelo porte; cada cabeça uma vez por rodada; capanga dos dois lados (o golpe que pousa
        na tropa tira uma cabeça); o abate é do dono (XP)."""
        from engine import combat, troops
        from engine.errors import EngineError

        spec = self.c.universe.rules("combat")["troops"]
        self.assertEqual(spec["seed"]["per_band"][1:], list(self.c.universe.rules("system")["summon_seed"]["by_band"].values()))
        self._arena()
        c = self.c
        tid = self.propose(c, intent={"type": "combat.attack"})

        def refused(code, fn, *a, **k):
            with self.assertRaises(EngineError) as ctx:
                fn(*a, **k)
            self.assertEqual(ctx.exception.code, code, ctx.exception)
        refused("TROOP_TRAIT", troops.call, c, "pc_jin", "tropa_jin", 5, turn=tid)
        refused("TROOP_LIMIT", troops.call, c, "pc_jin", "tropa_jin", 31, turn=tid, trait="invocacao")  # INT 27: 30 de uma vez
        refused("TROOP_RESERVE", troops.call, c, "pc_jin", "sombras_jin", 5, turn=tid, patente="normal")  # sombra nasce na extração
        res = troops.call(c, "pc_jin", "tropa_jin", 10, turn=tid, trait="invocacao", species="cavaleiro de mana")
        self.assertEqual((res["rank"], res["heads"], res["cost"]), ("A", 10, 50))  # a faixa abaixo da S (21–25) = A
        turn = c.load(f"turns/{tid}.json")
        ops = turn["state_changes"]
        self.assertIn({"by": "rules", "op": "inc", "file": "entities/characters/pc_jin.json", "path": "stats.mana.current", "value": -50,
                       "reason": f"invocacao:{tid} (10 × 5, tropa tropa_jin)"}, ops)
        sheet = next(o["value"] for o in ops if o["op"] == "create")
        self.assertEqual((sheet["troop"]["head_hp"], sheet["stats"]["hp"]["max"], sheet["stats"]["ac"]), (160, 1600, 19))
        self.assertEqual(next(o["value"] for o in ops if o.get("path") == "order"), ["pc_jin", "tropa_jin", "npc_rei", "npc_orc"])
        refused("TROOP_LIMIT", troops.call, c, "pc_jin", "tropa_jin", 21, turn=tid)  # 10 em campo + 21 > 30

        d20 = lambda n: min(15, n)  # noqa: E731 — todo dado no 15 (ou no máximo dele)
        refused("BAD_ARGS", combat.run_attack, c, "tropa_jin", "npc_orc", weapon="adaga", turn=tid, rng=d20)
        refused("TROOP_FRONTAGE", combat.run_attack, c, "tropa_jin", "npc_rei", cabecas=9, turn=tid, rng=d20)  # homem: 8 em volta
        out = combat.run_attack(c, "tropa_jin", "npc_orc", cabecas=1, turn=tid, rng=d20)  # o orc C é capanga do lado do Jin
        self.assertEqual((out["hits"], out["taken"]), (1, 80))
        self.assertIn("capanga", out["line"])
        boss = combat.run_attack(c, "tropa_jin", "npc_rei", cabecas=3, porte="enorme", turn=tid, rng=d20)  # A contra S: desvantagem
        self.assertEqual((boss["hits"], boss["damage"]), (3, 15 * 10 + 15))  # 3 × 5d10+5, cada d10 no 10
        refused("TROOP_HEADS_SPENT", combat.run_attack, c, "tropa_jin", "npc_rei", cabecas=7, turn=tid, rng=d20)  # 10 − 4 = 6
        roll = c.load(f"turns/{tid}.json")["rolls"][-2]
        self.assertEqual((roll["troop"]["heads"], roll["round"], roll["formula"]), (3, 1, "6d20"))  # o par da desvantagem

        hit = combat.run_attack(c, "npc_rei", "tropa_jin", turn=tid, rng=d20)  # S contra a tropa A: capanga, uma cabeça cai
        self.assertIn("10 → 9 cabeças", hit["line"])
        self.assertEqual(troops.heads(c, tid, "tropa_jin", combat._who(c, "tropa_jin", tid)), 9)
        out = troops.dismiss(c, "tropa_jin", None, turn=tid)
        self.assertEqual(out["heads"], 0)
        self.assertIn("distraído", out["line"])
        from engine.apply import apply_turn
        data = c.load_copy(f"turns/{tid}.json")
        data["state_changes"].append({"by": "gm", "op": "set", "file": "entities/characters/npc_orc.json", "path": "status",
                                      "value": "dead", "reason": "abatido pela tropa"})
        c.write_now(f"turns/{tid}.json", data)
        res = apply_turn(c, tid)  # o turno inteiro passa no apply: a ficha criada, o encontro e os registros da tropa
        self.assertIn("abate:C:1", str(res))  # o orc que a tropa abateu cobra o XP do dono
        self.assertFalse([w for w in res["warnings"] if w["code"] == "HP_ZERO" and "tropa_jin" in w["where"]])  # fora de campo
        c = Campaign.open("sonda")
        troop = c.character("tropa_jin")
        self.assertEqual((troop["stats"]["hp"]["current"], troop["troop"]["owner"]), (0, "pc_jin"))
        self.assertIn("cavaleiro de dois metros", troop["profile"]["appearance"])  # a forma da faixa S do INT
        self.assertEqual(c.character("pc_jin")["stats"]["mana"]["current"], 150)

    def test_troop_roll_below_the_ac_in_sum_still_applies(self):
        """DEV-20261204-SL-47 (klein T000148: 3d20 = [9, 8, 3], 2 acertos com +17 contra CA 22): o ROLL_DEGREE conferia a soma
        dos d20 da tropa contra a CA e recusava o apply. Cada cabeça já é conferida no engine attack; o registro da tropa passa."""
        from engine import combat, troops
        from engine.apply import apply_turn

        self._arena()
        c = self.c
        tid = self.propose(c, intent={"type": "combat.attack"})
        troops.call(c, "pc_jin", "tropa_jin", 10, turn=tid, trait="invocacao", species="cavaleiro de mana")
        orc = c.load_copy("entities/characters/npc_orc.json")
        orc["monster"]["guild_rank"] = "A"  # o mesmo rank da tropa: sem escala, um d20 por cabeça
        c.write_now("entities/characters/npc_orc.json", orc)
        out = combat.run_attack(c, "tropa_jin", "npc_orc", cabecas=2, turn=tid, rng=lambda n: min(6, n))
        roll = c.load(f"turns/{tid}.json")["rolls"][-1]
        self.assertGreater(out["hits"], 0)
        self.assertLess(roll["total"], roll["dc"])  # a soma (12) fica abaixo da CA; o acerto é por cabeça
        data = c.load_copy(f"turns/{tid}.json")
        data["state_changes"].append({"by": "gm", "op": "set", "file": "entities/characters/npc_orc.json", "path": "status",
                                      "value": "dead", "reason": "abatido pela tropa"})
        c.write_now(f"turns/{tid}.json", data)
        apply_turn(c, tid)  # antes: ROLL_DEGREE 'success' ≠ 'failure'

    def test_one_reaction_per_round(self):
        """DEV-20261203-SL-41 (klein T000141: a r5, segunda aparada do Klein na rodada 1, passou): o engine só escrevia 'reação
        gasta'. A defesa e o ataque de oportunidade gravam round e reaction no registro; a segunda reação na mesma rodada
        recusa (REACTION_SPENT), no mesmo turno ou num turno seguinte; defesa total reage a todos; a rodada nova libera."""
        from engine import combat
        from engine.apply import apply_turn
        from engine.errors import EngineError

        self._arena()
        c = self.c
        tid = self.propose(c, intent={"type": "combat.attack"})
        d20 = lambda n: min(15, n)  # noqa: E731
        first = combat.run_attack(c, "npc_rei", "pc_jin", esquiva=True, turn=tid, rng=d20)
        self.assertIn("esquiva", first["line"])
        with self.assertRaises(EngineError) as ctx:
            combat.run_attack(c, "npc_rei", "pc_jin", esquiva=True, turn=tid, rng=d20)
        self.assertEqual(ctx.exception.code, "REACTION_SPENT")
        combat.run_attack(c, "npc_rei", "pc_jin", esquiva=True, defesa_total=True, turn=tid, rng=d20)  # a defesa total reage a todos
        turn = c.load_copy(f"turns/{tid}.json")
        turn["state_changes"] = [o for o in turn.get("state_changes") or [] if o.get("path") != "stats.hp.current"]
        c.write_now(f"turns/{tid}.json", turn)
        apply_turn(c, tid)
        c = Campaign.open("sonda")
        nxt = self.propose(c, intent={"type": "combat.attack"})
        with self.assertRaises(EngineError) as ctx:  # o turno seguinte na mesma rodada
            combat.run_attack(c, "npc_rei", "pc_jin", esquiva=True, turn=nxt, rng=d20)
        self.assertEqual(ctx.exception.code, "REACTION_SPENT")
        data = c.load_copy(f"turns/{nxt}.json")
        data.setdefault("state_changes", []).append({"by": "world", "op": "set", "file": "world/encounter.json", "path": "round",
                                                     "value": 2, "reason": "fim da rodada 1"})
        c.write_now(f"turns/{nxt}.json", data)
        self.assertIn("esquiva", combat.run_attack(c, "npc_rei", "pc_jin", esquiva=True, turn=nxt, rng=d20)["line"])

    def test_a_reaction_annulled_by_a_retcon_is_not_spent(self):
        """DEV-20261205-SL-51 (klein T000163): a esquiva do turno anulado pelo /retcon (time.rewind_to) ainda contava na rodada
        (REACTION_SPENT). O round_rolls pula a âncora e os annuls de um retcon aplicado."""
        from engine import combat
        from engine.apply import apply_turn

        self._arena()
        d20 = lambda n: min(15, n)  # noqa: E731
        tid = self.propose(self.c, intent={"type": "combat.attack"})
        combat.run_attack(self.c, "npc_rei", "pc_jin", esquiva=True, turn=tid, rng=d20)
        turn = self.c.load_copy(f"turns/{tid}.json")
        turn["state_changes"] = [o for o in turn.get("state_changes") or [] if o.get("path") != "stats.hp.current"]
        self.c.write_now(f"turns/{tid}.json", turn)
        apply_turn(self.c, tid)
        retcon = self.propose(Campaign.open("sonda"), intent={"type": "meta.retcon"}, player_input="/retcon",
                              time={"rewind_to": {"turn": tid}},
                              events=[{"type": "retcon", "summary": "a esquiva não houve", "importance": 2, "actors": ["pc_jin"]}])
        apply_turn(Campaign.open("sonda"), retcon)
        c = Campaign.open("sonda")
        nxt = self.propose(c, intent={"type": "combat.attack"})
        self.assertIn("esquiva", combat.run_attack(c, "npc_rei", "pc_jin", esquiva=True, turn=nxt, rng=d20)["line"])

    def test_area_hits_the_troop_and_the_crowd_both_ways(self):
        """Leva 279 (autor 03/12: 'feitiço em área tanto meu quanto do inimigo'): a área pegava um alvo por chamada e uma cabeça
        da tropa. Quantos cabem sai do tamanho (esfera de 6 m: 4 espalhados, a tropa em dobro); o dano rola uma vez; cada alvo
        resiste com AGI e leva metade no sucesso; o capanga que falha cai e o que resiste sai ileso; a tropa resiste um d20 por
        cabeça. O monstro só faz área com monster.area na ficha; o feitiço, pelo cast do turno."""
        from engine import area, magic, troops
        from engine.apply import apply_turn
        from engine.errors import EngineError

        self._arena()
        rei = self.c.root / "entities" / "characters" / "npc_rei.json"
        sheet = json.loads(rei.read_text(encoding="utf-8"))
        sheet["monster"]["area"] = {"name": "sopro de cinza", "shape": "esfera", "size": 6}
        rei.write_text(json.dumps(sheet), encoding="utf-8")
        c = Campaign.open("sonda")
        self.assertEqual((area.capacity(c, "esfera", 6), area.capacity(c, "cone", 9), area.capacity(c, "linha", 30)), (4, 3, 3))
        tid = self.propose(c, intent={"type": "combat.attack"})
        troops.call(c, "pc_jin", "tropa_jin", 10, turn=tid, trait="invocacao")
        d20 = lambda n: min(15, n)  # noqa: E731

        def refused(code, *a, **k):
            with self.assertRaises(EngineError) as ctx:
                area.run_area(c, *a, turn=tid, rng=d20, **k)
            self.assertEqual(ctx.exception.code, code, ctx.exception)
        refused("AREA_SOURCE", "npc_orc", ["pc_jin"])  # o orc não tem golpe em área
        refused("AREA_TOO_MANY", "npc_rei", ["pc_jin", "npc_orc"], shape="cone", size=3)  # um cone de 3 m pega 1

        out = area.run_area(c, "npc_rei", ["pc_jin", "tropa_jin"], turn=tid, rng=d20)
        self.assertEqual(out["damage"], 88)  # 8d10+8 com cada d10 no 10, uma vez para todos
        self.assertEqual(out["targets"]["pc_jin"], {"saved": False, "taken": 88})  # AGI 13 + 15 = 16 contra a CD de chefe S, 30
        self.assertEqual(out["targets"]["tropa_jin"]["heads"], 6)  # sobraram 3 vagas, a tropa cerrada em dobro
        self.assertEqual(out["targets"]["tropa_jin"]["fallen"], 6)  # capanga do lado do chefe S: a que falha cai
        self.assertEqual(troops.heads(c, tid, "tropa_jin", troops._who(c, "tropa_jin", tid)), 4)

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin["abilities"]["disciplines"] = {"fogo": "E"}
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        magic.cast_on_turn(c, tid, "pc_jin", "fogo", "C", forma="chuva de brasas", nome="Ember Rain")
        cast = c.load(f"turns/{tid}.json")["casts"][-1]["id"]
        mine = area.run_area(c, "pc_jin", ["npc_orc"], cast=cast, shape="esfera", size=6, turn=tid, rng=d20)
        self.assertEqual(mine["targets"]["npc_orc"]["taken"], 80)  # o orc C é capanga do Jin S: falhou e caiu inteiro
        data = c.load_copy(f"turns/{tid}.json")
        data["state_changes"].append({"by": "gm", "op": "set", "file": "entities/characters/npc_orc.json", "path": "status",
                                      "value": "dead", "reason": "a chuva de brasas"})
        data["narrative"] = "Jin ergue a mão. — Ember Rain!\n💧 mana 200 → 175\nAs brasas caem sobre o orc."
        c.write_now(f"turns/{tid}.json", data)
        apply_turn(c, tid)  # o turno inteiro passa: o dano citado uma vez para dois alvos, a tropa por cabeças
        self.assertEqual(Campaign.open("sonda").character("pc_jin")["stats"]["hp"]["current"], 212)

    def test_the_job_change_trial_has_one_form_and_its_horde_is_a_troop(self):
        """DEV-20261203-SL-43 e SL-44 (klein T000144–T000146; autor 04/12: as duas fases da obra, os pontos viram opções de
        classe, só a chave de portal guarda o progresso, e 'Regras todas elas são agnósticas'): a missão tinha só 'sob medida' e
        o Mestre inventou 60 minutos de ondas, cada afogado uma ficha. Agora a forma é da obra (calabouço com chefe S, sala de
        teste com 5 invocadores A e a horda deles como tropa), a força fixa pela régua do Jogador do nível 40 (nunca pela mesa);
        o lugar com level_heals false cala o LEVEL_UP_HEAL; a iniciativa repetida recusa antes do dado."""
        from engine import combat, troops
        from engine.apply import apply_turn
        from engine.errors import EngineError
        from engine.turns import discard_turn, new_turn

        u = self.c.universe
        sysr, trial = u.rules("system"), u.rules("system")["class"]["trial"]
        self.assertIn("rank S", trial["enemies"]["boss"])
        self.assertIn("5 invocadores rank A", trial["enemies"]["summoners"])
        self.assertIn("4 opções", trial["points"])
        self.assertIn("level_heals: false", trial["rule"])
        self.assertIn("fecha", sysr["instant_dungeon"]["exit"])
        self.assertIn("kind: 'horda'", u.rules("combat")["troops"]["horde"])
        # a régua da força fixa: 10 em cada e os pontos de 39 níveis nos sete atributos, sem mesa nenhuma
        avg = (10 * 7 + 39 * u.rules("progression")["levels"]["points_per_level"]) // 7
        table = u.rules("ranks")["rank_by_attribute"]["from"]
        self.assertEqual((avg, [r for v, r in table if v <= avg][-1]), (37, "NAC"))

        self._arena()
        root = self.c.root / "entities" / "characters"
        orc = json.loads((root / "npc_orc.json").read_text(encoding="utf-8"))
        mage = {**orc, "id": "npc_mago", "monster": {**orc["monster"], "guild_rank": "A", "species": "mago"},
                "stats": {**orc["stats"], "hp": {"current": 300, "max": 300}, "ac": 19}}
        horde = {**orc, "id": "tropa_horda", "monster": {**orc["monster"], "guild_rank": "A", "species": "cavaleiro"},
                 "troop": {"owner": "npc_mago", "kind": "horda", "head_hp": 160, "species": "cavaleiro"},
                 "stats": {**orc["stats"], "hp": {"current": 8 * 160, "max": 8 * 160}, "ac": 19}}
        for ch in (mage, horde):
            (root / f"{ch['id']}.json").write_text(json.dumps(ch), encoding="utf-8")
        enc_path = self.c.root / "world" / "encounter.json"
        enc = json.loads(enc_path.read_text(encoding="utf-8"))
        enc["order"] += ["npc_mago", "tropa_horda"]
        enc["participants"] += [{"id": "npc_mago", "side": "monstros"}, {"id": "tropa_horda", "side": "monstros", "troop_of": "npc_mago"}]
        enc_path.write_text(json.dumps(enc), encoding="utf-8")
        c = Campaign.open("sonda")
        self.assertEqual([e for e in validate_campaign(c).errors if "tropa_horda" in str(e) or "npc_mago" in str(e)], [])
        tid = self.propose(c, intent={"type": "combat.attack"})
        d20 = lambda n: min(15, n)  # noqa: E731

        combat.run_initiative(c, ["pc_jin", "npc_mago"], turn=tid, rng=d20)
        with self.assertRaises(EngineError) as ctx:
            combat.run_initiative(c, ["npc_mago"], turn=tid, rng=d20)  # o mesmo turno: recusa antes do dado
        self.assertEqual(ctx.exception.code, "ROLL_DUPLICATE")
        self.assertEqual(sum(1 for r in c.load(f"turns/{tid}.json")["rolls"] if r.get("initiative")), 2)

        out = combat.run_attack(c, "tropa_horda", "pc_jin", cabecas=8, turn=tid, rng=d20)  # a horda golpeia como tropa
        self.assertEqual([r for r in c.load(f"turns/{tid}.json")["rolls"] if r.get("troop")][-1]["troop"]["heads"], 8)
        hit = combat.run_attack(c, "pc_jin", "tropa_horda", weapon="desarmado", turn=tid, rng=lambda n: min(19, n))  # A diante do Jin S: capanga, uma cabeça cai
        self.assertIn("8 → 7 cabeças", hit["line"])
        self.assertEqual(troops.heads(c, tid, "tropa_horda", combat._who(c, "tropa_horda", tid)), 7)
        self.assertTrue(out["line"])

        # o nível sobe dentro da missão: o lugar diz que não cura, e o aviso se cala
        loc = self.c.root / "world" / "locations"
        loc.mkdir(parents=True, exist_ok=True)
        (loc / "loc_prova.json").write_text(json.dumps({"id": "loc_prova", "name": "Prova", "parent": None, "level_heals": False}),
                                            encoding="utf-8")
        path = root / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin["location"], jin["stats"]["level"], jin["stats"]["xp"] = "loc_prova", 1, 0
        jin["stats"]["hp"]["current"] = 100
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        enc_path.write_text(json.dumps({**enc, "active": False}), encoding="utf-8")
        c = Campaign.open("sonda")
        discard_turn(c, tid)
        lid, _ = new_turn(c, "abate", "")
        rel = f"turns/{lid}.json"
        turn = c.load_copy(rel)
        turn["intent"] = {**turn["intent"], "type": "combat.attack", "summary": "abate"}
        turn["resolution"], turn["narrative"] = "abate", "Subiu de nível."
        file = "entities/characters/pc_jin.json"
        turn["state_changes"] = [{"by": "rules", "op": "set", "file": file, "path": "stats.xp", "value": 200, "reason": "abate:E:20"},
                                 {"by": "rules", "op": "set", "file": file, "path": "stats.level", "value": 2, "reason": "nivel:2"},
                                 {"by": "rules", "op": "inc", "file": file, "path": "stats.points.unspent", "value": 5, "reason": "nivel:2"}]
        c.write_now(rel, turn)
        self.assertNotIn("LEVEL_UP_HEAL", str(apply_turn(Campaign.open("sonda"), lid)))

    def test_the_shop_lists_every_rank_and_a_rule_edited_outside_is_flagged(self):
        """Leva 279: o Mestre da klein reescreveu system.json#shop.catalog.window no DEV, sem achado nem commit, a pedido do jogador
        (T000111, T000112). O texto é adotado (todos os ranks, de E até o real, e o que o ouro compra hoje), e o turn new
        avisa RULES_EDITED_OUTSIDE quando regra ou engine mudam sem commit na árvore da mesa."""
        import subprocess
        import tempfile
        from pathlib import Path

        from engine import turns

        window = self.c.universe.rules("system")["shop"]["catalog"]["window"]
        self.assertIn("do E até o rank real", window)
        self.assertIn("o que o saldo compra hoje", window)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = lambda *a: subprocess.run(["git", "-C", tmp, *a], capture_output=True, check=True)  # noqa: E731
            git("init", "-q")
            git("config", "user.email", "t@t")
            git("config", "user.name", "t")
            (root / "universes").mkdir()
            (root / "universes" / "r.json").write_text("{}", encoding="utf-8")
            (root / "campaigns").mkdir()
            (root / "campaigns" / "s.json").write_text("{}", encoding="utf-8")
            git("add", "-A")
            git("commit", "-q", "-m", "x")
            self.assertEqual(turns.rules_edited_outside(root), [])
            (root / "campaigns" / "s.json").write_text("{\"a\": 1}", encoding="utf-8")
            self.assertEqual(turns.rules_edited_outside(root), [])  # o estado da mesa não é regra
            (root / "universes" / "r.json").write_text("{\"a\": 1}", encoding="utf-8")
            self.assertEqual(turns.rules_edited_outside(root), ["universes/r.json"])

    def test_the_auction_is_anonymous_and_closes_at_midnight(self):
        """Leva 277 (DEV-20261203-SL-39 da klein, T000136 e T000139; autor 03/12): 'alguma guilda cobre o lance?' a 30%
        trouxe o Baek, que soube do lance anônimo por um 'fora:'; o lote não dizia quando fecha. O lance de guilda é papel
        NPC (o oráculo com 'lance' recusa), o app não mostra quem deu, e o lote fecha à meia-noite do primeiro lance, sem
        esperar o PC, que paga no fechamento."""
        auction = self.c.universe.rules("portals")["auction"]
        self.assertIn("anônimo", auction["bidders"]["rule"])
        self.assertIn("--at madrugada", auction["close"]["when"])
        self.assertIn("--waits-pc nao", auction["close"]["when"])
        self.assertIn("no fechamento", auction["close"]["pay"])
        self.assertIn("ORACLE_IS_RULE", auction["who_wins"])
        q = "alguma guilda cobre o lance de 1 bilhão do Klein no SEL0-11 antes do fechamento?"
        self.assertEqual(R.oracle_misuse(self.c.universe, q, "ninguém deu lance em cinco dias")[0], "ORACLE_IS_RULE")
        self.assertIsNone(R.oracle_misuse(self.c.universe, "o direito de raide do SEL0-11 já foi vendido em leilão?",
                                          "portal de dia anterior: os altos quase todos reservados"))
        found = [e for e in lookup.index_entries("solo_leveling") if lookup.table_score(e, "quando o lote fecha") > 0]
        self.assertTrue(any("rules/portals.json#auction" in e["see"] for e in found), found)

    def test_the_works_people_keep_the_works_look(self):
        """DEV-20261203-SL-38 (klein T000135, T000138): o Choi nasceu de 44 anos e terno azul, e o Baek de olhos amarelos, porque o
        card não tinha retrato ou dava o da fera. O card traz o retrato da obra (com idade e altura onde a fonte as dá), o turn add o
        mostra (🪞) e a ficha criada de card sem retrato avisa (CANON_NO_LOOK)."""
        from engine.apply_sheet import _check_canon_links
        from engine.canon import canon_look
        from engine.errors import Report
        from engine.turns import canon_look_lines
        u = self.c.universe
        choi, baek = canon_look(u, "char_choi_jongin"), canon_look(u, "char_baek_yoonho")
        self.assertIn("ruivo", choi)
        self.assertIn("idade 22–27", choi)
        self.assertIn("olhos laranja", baek)
        self.assertLess(baek.index("olhos laranja"), baek.index("transformado"))  # o amarelo é da fera, não o de sempre
        self.assertIsNone(canon_look(u, "char_park_jongsoo"))
        sheet = lambda ref: {"id": "npc_x", "kind": "npc", "canon_ref": ref, "profile": {"name": "X"}}  # noqa: E731
        lines = canon_look_lines(self.c, {"state_changes": [
            {"op": "create", "file": "entities/characters/npc_choi.json", "value": sheet("char_choi_jongin")},
            {"op": "create", "file": "entities/characters/npc_park.json", "value": sheet("char_park_jongsoo")}]})
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("🪞 npc_choi: o retrato sai do card char_choi_jongin: jovem alto e magro"))
        c = Campaign.open("sonda")
        for ref in ("char_choi_jongin", "char_park_jongsoo"):
            c.stage(f"entities/characters/npc_{ref}.json", sheet(ref))
        rep = Report()
        _check_canon_links(c, rep)
        self.assertEqual([(w["code"], w["where"]) for w in rep.warnings],
                         [("CANON_NO_LOOK", "entities/characters/npc_char_park_jongsoo.json")])


    def _class_turn(self, kill=()):
        """A arena com a classe das sombras gravada no turno aberto (o Job Change) e os mortos do turno."""
        self._arena()
        c = self.c
        tid = self.propose(c, intent={"type": "combat.attack"})
        data = c.load_copy(f"turns/{tid}.json")
        data.setdefault("state_changes", []).append({"by": "gm", "op": "set", "file": "entities/characters/pc_jin.json",
                                                     "path": "abilities.disciplines", "value": {"sombras": "E"}, "reason": "classe"})
        for cid in kill:
            data["state_changes"] += [{"by": "gm", "op": "set", "file": f"entities/characters/{cid}.json", "path": "stats.hp.current",
                                       "value": 0, "reason": "morto"},
                                      {"by": "gm", "op": "set", "file": f"entities/characters/{cid}.json", "path": "status",
                                       "value": "dead", "reason": "morto"}]
        c.write_now(f"turns/{tid}.json", data)
        return c, tid

    def test_the_seed_legion_becomes_the_army_and_the_dead_rise(self):
        """Leva 281 (revisão do arco das sombras pedida depois do DEV-20261204-SL-45; autor 04/12: 'Vira o exército', 'Comando
        + prazo'): no Job Change a legião da semente vira tropa de sombra (patente pela força que já tem, reserva = quantas a
        semente chamava); a extração é um comando: vários mortos num registro, 3 tentativas, a escala (2+ faixas acima levanta
        sem dado), o nomeado ganha ficha na faixa da patente, a massa vai à reserva da tropa da espécie; o mesmo morto não
        levanta duas vezes; vivo, mais forte ou velho demais recusa."""
        from engine import troops
        from engine.errors import EngineError

        def refused(code, fn, *a, **k):
            with self.assertRaises(EngineError) as ctx:
                fn(*a, **k)
            self.assertEqual(ctx.exception.code, code, ctx.exception)

        self._arena()
        tid0 = self.propose(self.c, intent={"type": "combat.attack"})
        refused("EXTRACT_NO_CLASS", troops.extract, self.c, "pc_jin", ["npc_orc"], turn=tid0)
        from engine.turns import discard_turn
        discard_turn(self.c, tid0)

        c, tid = self._class_turn()
        u = c.universe
        refused("EXTRACT_ALIVE", troops.extract, c, "pc_jin", ["npc_orc"], turn=tid)
        # a legião da semente (a do jogador antes da classe) converte no próximo chamar
        root = c.root / "entities" / "characters"
        orc = json.loads((root / "npc_orc.json").read_text(encoding="utf-8"))
        seed = {**orc, "id": "tropa_jin", "monster": {**orc["monster"], "guild_rank": "A", "species": "cavaleiro de mana"},
                "troop": {"owner": "pc_jin", "kind": "semente", "head_hp": 160, "species": "cavaleiro de mana", "trait": "invocacao"},
                "stats": {**orc["stats"], "hp": {"current": 0, "max": 1600}, "ac": 19}}
        (root / "tropa_jin.json").write_text(json.dumps(seed), encoding="utf-8")
        c = Campaign.open("sonda")
        troops.call(c, "pc_jin", "tropa_jin", 5, turn=tid)
        ops = c.load(f"turns/{tid}.json")["state_changes"]
        sets = {o["path"]: o["value"] for o in ops if o.get("file") == "entities/characters/tropa_jin.json" and o["op"] == "set"}
        owner = c.character("pc_jin")
        value = troops.strength(c, owner, "semente", None)[3]
        self.assertEqual((sets["troop.kind"], sets["troop.reserve"], sets["troop.patente"]),
                         ("sombra", 30, troops.patente_for(u, owner, value)))  # INT 27: a semente chamava 30

        data = c.load_copy(f"turns/{tid}.json")
        for cid in ("npc_orc", "npc_rei"):
            data["state_changes"] += [{"by": "gm", "op": "set", "file": f"entities/characters/{cid}.json", "path": "stats.hp.current",
                                       "value": 0, "reason": "morto"}]
        c.write_now(f"turns/{tid}.json", data)
        refused("BAD_ARGS", troops.extract, c, "pc_jin", ["npc_orc", "npc_orc"], turn=tid)
        out = troops.extract(c, "pc_jin", ["npc_orc", "npc_rei"], turn=tid, names={"npc_rei": "Rei"}, rng=lambda n: 20)
        by = {e["id"]: e for e in out["extraction"]}
        self.assertEqual((by["npc_orc"]["scale"], by["npc_orc"]["ok"]), ("auto_success", 1))  # C diante da faixa S: sem dado
        self.assertEqual((by["npc_rei"]["scale"], by["npc_rei"]["ok"]), ("normal", 1))  # S diante de S: rola, o 20 levanta
        ops = c.load(f"turns/{tid}.json")["state_changes"]
        named = next(o["value"] for o in ops if o["op"] == "create" and o["file"].endswith("npc_sombra_rei.json"))
        lo, hi, _ = troops.shadow_band(u, owner, named["shadow"]["patente"])
        self.assertEqual((named["profile"]["name"], named["shadow"]["owner"]), ("Rei", "pc_jin"))
        self.assertTrue(all(lo <= v <= hi for v in named["stats"]["attributes"].values()))
        mass = next(o["value"] for o in ops if o["op"] == "create" and o["file"].startswith("entities/characters/tropa_sombra_jin_npc_orc"))
        self.assertEqual((mass["troop"]["reserve"], mass["troop"]["kind"], mass["stats"]["hp"]["current"]), (1, "sombra", 0))
        refused("EXTRACT_DONE", troops.extract, c, "pc_jin", ["npc_orc"], turn=tid)  # o mesmo morto, o mesmo turno
        roll = [r for r in c.load(f"turns/{tid}.json")["rolls"] if r.get("extraction")]
        self.assertEqual(len(roll), 1)  # um comando, um registro

    def test_the_extraction_window_and_the_stronger_dead(self):
        """Leva 281 (autor 04/12, 'Comando + prazo'; a obra: o morto velho não dá sombra): na mesma cena é normal, depois da
        hora com desvantagem, depois de um dia recusa; o morto acima do rank real do dono recusa."""
        from engine import troops
        from engine.errors import EngineError

        c, tid = self._class_turn()
        clock = c.clock
        now = int(clock["absolute_day"]) * 1440 + int(clock["minute"])

        def died(cid, minutes_ago):
            t = {"turn": "T000000", "status": "applied", "state_changes": [
                {"by": "gm", "op": "set", "file": f"entities/characters/{cid}.json", "path": "stats.hp.current", "value": 0, "reason": "x"}],
                "clock_after": {"absolute_day": (now - minutes_ago) // 1440, "minute": (now - minutes_ago) % 1440}}
            c.write_now("turns/T000000.json", t)
            path = c.root / "entities" / "characters" / f"{cid}.json"
            ch = json.loads(path.read_text(encoding="utf-8"))
            ch["stats"]["hp"]["current"], ch["status"] = 0, "dead"
            path.write_text(json.dumps(ch), encoding="utf-8")

        died("npc_rei", 2000)
        with self.assertRaises(EngineError) as ctx:
            troops.extract(Campaign.open("sonda"), "pc_jin", ["npc_rei"], turn=tid)
        self.assertEqual(ctx.exception.code, "EXTRACT_TOO_LATE")
        died("npc_rei", 120)
        out = troops.extract(Campaign.open("sonda"), "pc_jin", ["npc_rei"], turn=tid, rng=lambda n: 20)
        self.assertEqual((out["extraction"][0]["ago"], out["extraction"][0]["scale"]), (120, "dis"))  # S diante de S, depois da hora
        roll = [r for r in Campaign.open("sonda").load(f"turns/{tid}.json")["rolls"] if r.get("extraction")][-1]
        self.assertEqual(len(roll["dice"]), 2 * 3)  # a desvantagem: dois dados por tentativa, as 3 roladas de uma vez
        died("npc_orc", 10)
        path = c.root / "entities" / "characters" / "npc_orc.json"
        orc = json.loads(path.read_text(encoding="utf-8"))
        orc["monster"]["guild_rank"] = "S"
        path.write_text(json.dumps(orc), encoding="utf-8")
        path = c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin["stats"]["attributes"]["INT"] = jin["stats"]["attributes_base"]["INT"] = 14  # o dono cai para baixo do morto S
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(EngineError) as ctx:
            troops.extract(Campaign.open("sonda"), "pc_jin", ["npc_orc"], turn=tid)
        self.assertEqual(ctx.exception.code, "EXTRACT_STRONGER")

    def test_the_system_shows_the_true_name_from_the_first_round(self):
        """DEV-20261208-SL-54 (klein T000174; autor 08/12, 'deveria mostrar desde o início do combate'): a sombra do Bento nasceu
        'Contramestre', o nome que o Mestre deu. Na iniciativa o Sistema mostra o nome da ficha de cada inimigo, com a cor pela
        diferença de rank (branco, laranja, vermelho); na extração o chefe e a pessoa levantam com esse nome, sem --nomear."""
        from engine import combat, troops

        self._arena()
        rei = self.c.root / "entities" / "characters" / "npc_rei.json"
        sheet = json.loads(rei.read_text(encoding="utf-8"))
        sheet["profile"]["name"] = "Bento, o Contramestre"
        rei.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        for value, color in ((27, "branco"), (22, "laranja"), (18, "vermelho")):  # S, A e C diante do chefe S
            jin["stats"]["attributes"]["INT"] = jin["stats"]["attributes_base"]["INT"] = value
            path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
            line = combat.run_initiative(Campaign.open("sonda"), ["pc_jin", "npc_rei", "npc_orc"], rng=lambda n: 10)["line"]
            self.assertIn(f"🪟 [Bento, o Contramestre] {color}", line, line)
            self.assertIn("🪟 [npc_orc] branco", line)
        c, tid = self._class_turn(kill=("npc_orc", "npc_rei"))  # refaz a arena: o Jin volta ao INT 27
        rei.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        out = troops.extract(c, "pc_jin", ["npc_orc", "npc_rei"], turn=tid, rng=lambda n: 20)
        ops = c.load(f"turns/{tid}.json")["state_changes"]
        named = next(o["value"] for o in ops if o["op"] == "create" and o["file"].endswith("npc_sombra_rei.json"))
        self.assertEqual(named["profile"]["name"], "Bento, o Contramestre")  # o chefe, sem --nomear
        self.assertIn("nome da ficha", out["line"])
        self.assertFalse([o for o in ops if o["op"] == "create" and o["file"].endswith("npc_sombra_orc.json")])  # o comum vai à massa

    def test_the_troop_name_is_not_a_vocative(self):
        """DEV-20261208-SL-55 (klein T000176): a ficha da massa 'Os redeiros do armazém 7' tornava vocativo «extrair os cinco
        redeiros, mortos há poucos minutos» e a entrada inteira era cobrada como fala em travessão. O nome da tropa é comum;
        o nome de uma pessoa da mesa continua vocativo."""
        from engine.apply_narrative import check_pc_speech
        from engine.errors import Report

        chars = self.c.root / "entities" / "characters"
        (chars / "tropa_redeiros.json").write_text(json.dumps({"id": "tropa_redeiros", "kind": "npc", "profile": {
            "name": "Os redeiros do armazém 7"}, "troop": {"owner": "npc_sistema", "kind": "horda", "head_hp": 160}},
            ensure_ascii=False), encoding="utf-8")
        (chars / "npc_bento.json").write_text(json.dumps({"id": "npc_bento", "kind": "npc", "profile": {"name": "Bento"}},
                                                         ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        prose = "O Jin ergue a mão sobre os corpos.\n\n— Levantem-se."
        for said, code in (("extrair os cinco redeiros, mortos há poucos minutos", []),
                           ("Bento, traga as redes do armazém agora", ["PC_SPEECH_INDIRECT"])):
            rep = Report()
            check_pc_speech(c, {"player_input": said, "narrative": prose, "intent": {"type": "acao.magia"}}, rep)
            self.assertEqual([e["code"] for e in rep.errors], code, said)

    def test_the_system_is_the_feat_witness(self):
        """DEV-20261208-SL-56/57 (klein T000181; autor 08/12, 'Sistema é a testemunha' e o retroativo): 1 feito em 291 eventos, a
        Dungeon Instantânea S limpa a sós sem feito e nenhuma habilidade subiu pelo uso. A luta do Jogador (ou da sombra dele) pede
        o feito sem plateia, o validate lista as antigas sem resposta e o pagamento mostra o uso das técnicas."""
        from engine import sm_rules

        self._arena()
        chars = self.c.root / "entities" / "characters"
        (chars / "tropa_sombra.json").write_text(json.dumps({"id": "tropa_sombra", "kind": "npc", "profile": {"name": "Sombras"},
                                                             "troop": {"owner": "pc_jin", "kind": "sombra", "head_hp": 20}}), encoding="utf-8")
        jin = json.loads((chars / "pc_jin.json").read_text(encoding="utf-8"))
        jin["abilities"]["techniques"] = [{"name": "Furtividade", "level": 1}, {"name": "Golpe Fatal", "level": 1}]
        (chars / "pc_jin.json").write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        self.assertTrue(sm_rules.system_witness(c, [{"id": "pc_jin"}, {"id": "npc_orc"}]))
        self.assertTrue(sm_rules.system_witness(c, [{"id": "tropa_sombra"}, {"id": "npc_orc"}]))  # a sombra longe dele
        self.assertFalse(sm_rules.system_witness(c, [{"id": "npc_orc"}]))
        close = {"by": "rules", "op": "set", "file": "world/encounter.json", "path": "active", "value": False}
        for n, itype, text, ops in ((4, "combat.round", "Ele some na Furtividade.", []),
                                    (5, "combat.end", "Da Furtividade, o Golpe Fatal abre o orc.", [close])):
            (c.root / "turns" / f"T00000{n}.json").write_text(json.dumps({
                "turn": f"T00000{n}", "status": "applied", "intent": {"type": itype}, "narrative": text, "rolls": [],
                "state_changes": ops}, ensure_ascii=False), encoding="utf-8")
        event = {"id": "E000009", "turn": "T000005", "type": "combat", "summary": "O Jin mata o orc", "actors": ["pc_jin"],
                 "witnesses": [], "importance": 6}
        (c.root / "events" / "S9999.json").write_text(json.dumps({"events": [event]}, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        self.assertEqual([x[:7] for x in sm_rules.system_feats_unanswered(c)], ["T000005"])  # o retroativo
        line = sm_rules.skill_use_line(c, event)
        self.assertIn("Furtividade em 2 turno(s), Golpe Fatal em 1 turno(s)", line)
        (c.root / "events" / "S9999.json").write_text(json.dumps({"events": [{**event, "feat": False}]}), encoding="utf-8")
        self.assertEqual(sm_rules.system_feats_unanswered(Campaign.open("sonda")), [])  # respondida
        # DEV-20261208-SL-61 (klein T000140–T000153): o retcon no meio da luta a cortava, e a prosa diz "a legião" e "a adaga",
        # nunca o nome da técnica: o ataque rolado da tropa e do Jogador conta
        troop = {"attack": True, "actor": "tropa_sombra", "total": 20}
        for n, itype, text, rolls in ((1, "combat.start", "A legião sai da sombra dele.", [troop]),
                                      (2, "meta.retcon", "", []),
                                      (3, "combat.round", "A adaga entra no pescoço.", [{"attack": True, "actor": "pc_jin"}, troop]),
                                      (4, "combat.round", "Ele some na furtividade.", [troop])):
            (c.root / "turns" / f"T00000{n}.json").write_text(json.dumps({
                "turn": f"T00000{n}", "status": "applied", "intent": {"type": itype}, "narrative": text, "rolls": rolls},
                ensure_ascii=False), encoding="utf-8")
        line = sm_rules.skill_use_line(Campaign.open("sonda"), event)
        self.assertIn("Sombras em 3 turno(s), Furtividade em 2 turno(s), ", line)
        self.assertIn("os golpes do Jogador em 1 turno(s)", line)

    def test_the_shadow_away_pays_the_player(self):
        """DEV-20261208-SL-60 (autor 08/12, 'Vale como o Jogador'): a sombra que limpa um portal longe do Jogador paga o xp a ele."""
        from engine.apply import xp_unpaid

        self._arena()
        chars = self.c.root / "entities" / "characters"
        (chars / "tropa_sombra.json").write_text(json.dumps({"id": "tropa_sombra", "kind": "npc", "profile": {"name": "Sombras"},
                                                             "troop": {"owner": "pc_jin", "kind": "sombra", "head_hp": 20}}), encoding="utf-8")
        enc = {"id": "enc_0002", "active": True, "round": 1, "order": ["tropa_sombra", "npc_orc"], "log": [],
               "participants": [{"id": "tropa_sombra", "side": "jin"}, {"id": "npc_orc", "side": "monstros"}]}
        (self.c.root / "world" / "encounter.json").write_text(json.dumps(enc), encoding="utf-8")
        turn = {"turn": "T000009", "state_changes": [{"by": "rules", "op": "set", "file": "entities/characters/npc_orc.json",
                                                      "path": "status", "value": "dead"}]}
        self.assertIn("stats.xp 160, reason abate:C:1", xp_unpaid(Campaign.open("sonda"), turn) or "")

    def test_the_daily_quest_comes_back(self):
        """DEV-20261208-SL-58 (klein: só o dia 2 agendado, os dias 4 a 6 sem janela; autor 08/12, 'Engine agenda sozinho'): o turno
        que vira o dia agenda a diária do dia novo, uma vez."""
        from engine import turns as turns_mod

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin["stats"]["hp"] = {"current": 12, "max": 12}  # a conta da VIT 12 (o validate do apply confere)
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")
        day = self.c.today()
        turns_mod.advance_time(self.c, 1440)
        daily = [s for s in Campaign.open("sonda").load("agent_state/world.json", {}).get("scheduled") or [] if s.get("daily_quest")]
        self.assertEqual([(s["day"], s["waits_pc"], s["agenda"]) for s in daily], [(day + 1, True, True)])
        self.assertIn("Missão diária", daily[0]["description"])

    def test_the_shop_spends_the_gold(self):
        """DEV-20261216-SL-80 (autor, klein T000238: 'não existe como gastar' e 'itens que não mudem toda hora'): a Loja vende
        melhoria e habilidade nova, a peça cresce de +1 a +10 com o drop de material, e o topo é a peça única da campanha."""
        from unittest import mock

        from engine import shop
        from engine import turns as turns_mod
        from engine.errors import EngineError, Report
        from engine.validate import mold_issues

        rel = self.c.character_path("pc_jin")
        sheet = self.c.load_copy(rel)
        piece = lambda i, **k: {"id": i, "name": i, "qty": 1, "weight_kg": 0, "rank": "S", "kind": "anel", "mechanics": {"AGI": 20}, **k}  # noqa: E731
        sheet["inventory"]["carried"] += [piece("item_a", weapon="adaga", kind="arma")] + [piece(f"item_m{n}") for n in range(10)] + [piece("item_r", rank="A")]
        sheet["inventory"]["equipped"] = {"arma": "item_a"}
        body = {"name": "Braço", "mold": "reforco", "level": 1, "rank": "S", "mechanics": {"FOR": 20}, "source": "sistema:x"}
        sheet["abilities"]["techniques"] += [body]
        sheet["money"]["ouro"] = 20 * 10**9
        self.c.write_now(rel, sheet)
        c = Campaign.open("sonda")

        def after(tid):  # a ficha com as ops do turno
            doc = c.load_copy(rel)
            got = [o for o in c.load(f"turns/{tid}.json")["state_changes"] if o.get("file") == rel]
            for o in got:
                doc = ops_mod.apply_op(doc, o)[0]
            return doc, got

        def codes(doc, got):
            rep = Report()
            shop.check_sheet(c, rep, rel, sheet, doc, got)
            return rep.codes()

        # o reforço: 1+2+3+4+5 = 15 × 140 mi, +2 por +, e o efeito próprio no +5
        tid, _ = turns_mod.new_turn(c, "reforçar", "")
        for bad in (["item_r"], ["item_a"], ["item_m0", "item_m0"], []):
            with self.assertRaises(EngineError):
                shop.reinforce(c, "item_a", bad, tid)
        got = shop.reinforce(c, "item_a", [f"item_m{n}" for n in range(5)], tid)
        self.assertEqual((got["cost"], got["plus"]), (2_100_000_000, 5))
        doc, done = after(tid)
        mine = next(i for i in doc["inventory"]["carried"] if i["id"] == "item_a")
        self.assertEqual((mine["mechanics"]["AGI"], len(doc["inventory"]["carried"])), (30, len(sheet["inventory"]["carried"]) - 5))
        self.assertEqual(codes(doc, done), ["REINFORCE_EFFECT"])
        effect = {"name": "Dente", "item": "item_a", "mold": "reforco", "level": 1, "rank": "S", "mechanics": {"PER": 20}, "source": "sistema:reforco:item_a:E000001"}
        doc["abilities"]["techniques"].append(effect)
        self.assertEqual(codes(doc, done), [])
        self.assertEqual(codes(doc, [o for o in done if o["op"] != "remove"]), ["REINFORCE"])  # sem gastar as peças
        self.assertEqual(shop.steps_cost(c, "S", 0, 10), 7_700_000_000)
        self.assertEqual(shop.bonus(c, "S", 10), 20)
        # o efeito da peça só vale com ela no corpo
        self.assertIn(("Dente", {"PER": 20}), R.powers(c.universe, doc))
        doc["inventory"]["equipped"] = {}
        self.assertNotIn(("Dente", {"PER": 20}), R.powers(c.universe, doc))
        # a melhoria: o Nv.2 no S muda o número, e a max pede o segundo atributo
        turns_mod.discard_turn(c, tid)
        tid, _ = turns_mod.new_turn(c, "melhorar", "")
        self.assertEqual(shop.upgrade(c, "braço", tid)["cost"], 2 * 10**9)
        doc, done = after(tid)
        raised = next(t for t in doc["abilities"]["techniques"] if t["name"] == "Braço")
        self.assertEqual((raised["level"], raised["mechanics"], mold_issues(c.universe, raised)), (2, {"FOR": 30}, []))
        self.assertEqual(codes(doc, done), [])
        done[0]["value"] += 1
        self.assertEqual(codes(doc, done), ["SHOP_SKILL"])
        # o dado do golpe acima do S existe, e o topo da Loja é um na campanha
        blow = {"name": "g", "mold": "golpe_de_assinatura", "level": 2, "rank": "S", "mechanics": {"extra_damage_rank": "NAC", "limit": "1x por rodada"}}
        self.assertEqual(mold_issues(c.universe, blow), [])
        self.assertEqual(c.universe.rules("combat")["sword_rank_extra_damage"]["near_rank"]["NAC"], "15d8")
        turns_mod.discard_turn(c, tid)
        tid, _ = turns_mod.new_turn(c, "comprar", "")
        item = shop.buy_unique(c, "adaga", tid)["item"]
        self.assertEqual((sorted(item["mechanics"].values()), item["name"]), ([40, 40], shop.unique_name(c)))
        doc, done = after(tid)
        self.assertEqual(codes(doc, done), ["REINFORCE_EFFECT"])
        self.assertIn(f"«{item['name']}»", shop.text(c))
        # o ouro parado é lembrado uma vez por dia: no primeiro turno dele
        self.assertIn("⚒️", shop.turn_line(c))
        with mock.patch("engine.world.scene_turns", return_value=[{"clock_before": {"absolute_day": c.today()}}]):
            self.assertIsNone(shop.turn_line(c))
        # preço fora do catálogo, e o reforço à mão
        buy = lambda value, why: [{"op": "inc", "path": "money.ouro", "value": value, "reason": why}]  # noqa: E731
        self.assertEqual(codes(sheet, buy(-84, "loja:pocao_vida:E ×3 a 28")), [])
        self.assertEqual(codes(sheet, buy(-1000, "loja:equipamento:S")), ["SHOP_PRICE"])
        self.assertEqual(codes(sheet, buy(-28, "loja:elixir:E")), ["SHOP_PRICE"])
        doc = json.loads(json.dumps(sheet))
        next(i for i in doc["inventory"]["carried"] if i["id"] == "item_a")["plus"] = 3
        self.assertEqual(codes(doc, []), ["REINFORCE"])

    def test_the_shadow_follows_its_owner(self):
        """Leva 281 (autor 04/12, 'Acompanha o dono'): a patente é o lugar no exército; a faixa cresce com o INT do dono acima da
        referência, sempre abaixo do maior atributo dele; a sombra nomeada fora da faixa avisa (SHADOW_BAND); a ficha da tropa
        e da sombra do Jogador tem o teto do dono (DEV-20261203-SL-42) e o prefixo tropa_ vai a entities/characters."""
        from engine import troops
        from engine.turns import FOLDERS

        u = self.c.universe
        ref = int(u.optional_rules("system")["shadows"]["scale"]["ref"])
        base = troops.shadow_band(u, None, "normal")[:2]
        strong = {"stats": {"attributes": {"INT": ref * 2, "FOR": 90}}}
        mild = {"stats": {"attributes": {"INT": 40, "FOR": 90}}}
        self.assertEqual(troops.shadow_band(u, mild, "normal")[:2], (round(base[0] * 40 / ref), round(base[1] * 40 / ref)))
        # leva 282: o teto da patente é o do mundo (medido: sem ele o Normal do Jogador nível 60 chegava a S)
        ceil = u.optional_rules("system")["shadows"]["scale"]["ceiling"]
        self.assertEqual(troops.shadow_band(u, strong, "normal")[:2], (ceil["normal"], ceil["normal"]))
        self.assertEqual(troops.shadow_band(u, strong, "marechal")[1], ceil["marechal"])
        self.assertLessEqual(max(ceil.values()), 35)  # o comandante de Monarca; 41+ é só o Jogador
        weak_top = {"stats": {"attributes": {"INT": ref * 2, "FOR": 10}}}
        self.assertLessEqual(troops.shadow_band(u, weak_top, "marechal")[1], ref * 2 - 1)
        self.assertIn(("tropa_", "entities/characters"), FOLDERS)

        self._arena()
        root = self.c.root / "entities" / "characters"
        orc = json.loads((root / "npc_orc.json").read_text(encoding="utf-8"))
        shade = {**orc, "id": "npc_sombra_x", "shadow": {"owner": "pc_jin", "patente": "normal"},
                 "stats": {**orc["stats"], "attributes": {a: 60 for a in orc["stats"]["attributes"]}}}
        (root / "npc_sombra_x.json").write_text(json.dumps(shade), encoding="utf-8")
        legion = {**orc, "id": "tropa_jin", "monster": {"guild_rank": "S", "species": "cavaleiro"},  # sem stats_reason: o PV vale por cabeça
                  "troop": {"owner": "pc_jin", "kind": "sombra", "head_hp": 300, "species": "cavaleiro", "patente": "normal"},
                  "stats": {**orc["stats"], "attributes": {a: 32 for a in orc["stats"]["attributes"]},
                            "hp": {"current": 3000, "max": 3000}, "ac": 22}}
        (root / "tropa_jin.json").write_text(json.dumps(legion), encoding="utf-8")
        rep = validate_campaign(Campaign.open("sonda"))
        self.assertIn(("SHADOW_BAND", "entities/characters/npc_sombra_x.json"), [(w["code"], w.get("where")) for w in rep.warnings])
        self.assertNotIn("entities/characters/tropa_jin.json", [e.get("where") for e in rep.errors + rep.warnings
                                                                if e["code"] in ("ATTRIBUTE_CEILING", "MONSTER_STATS")])

    def test_a_retcon_rewinds_the_clock_and_retracts_what_never_was(self):
        """DEV-20261204-SL-45 (klein T000147; autor 04/12, 'Marcar e voltar'): o turno anulado deixava os 13 minutos e o lugar
        criado de pé. O meta.retcon com time.rewind_to volta ao clock_before do turno anulado, se nenhum evento de turno depois
        dele fica de pé; retracted tira o arquivo da listagem e da busca (o histórico fica); fora do retcon os dois recusam; a
        ficha ou a cena que ficam no lugar anulado recusam (RETRACTED_IN_USE)."""
        from engine.apply import apply_turn
        from engine.errors import EngineError
        from engine import lookup as lk

        c = self.c
        loc = c.root / "world" / "locations"
        loc.mkdir(parents=True, exist_ok=True)
        (loc / "loc_prova.json").write_text(json.dumps({"id": "loc_prova", "name": "Prova", "parent": None, "instant": True,
                                                        "kind": "portal"}), encoding="utf-8")
        path = c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin["stats"]["hp"] = {"current": 12, "max": 12}  # o PV derivado da ficha da sonda
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        before = c.clock

        def attempt(intent, **fields):
            tid = self.propose(Campaign.open("sonda"), intent={"type": intent}, **fields)
            try:
                return apply_turn(Campaign.open("sonda"), tid)
            except EngineError as exc:
                from engine.turns import discard_turn
                discard_turn(Campaign.open("sonda"), tid)
                return exc

        def ev(text):
            return [{"type": "combat", "summary": text, "importance": 3, "actors": ["pc_jin"]}]
        self.assertNotIsInstance(attempt("combat.attack", time={"advance_minutes": 13}, events=ev("luta na prova")), EngineError)
        t1 = Campaign.open("sonda").meta["current"]["turn"]
        attempt("combat.attack", time={"advance_minutes": 5}, events=ev("outra luta"))
        t2 = Campaign.open("sonda").meta["current"]["turn"]
        self.assertNotEqual(Campaign.open("sonda").clock["minute"], before["minute"])
        retcon = {"player_input": "/retcon", "events": [{"type": "retcon", "summary": "não houve", "importance": 2, "actors": ["pc_jin"]}]}
        self.assertIn("REWIND_BLOCKED", str(attempt("meta.retcon", time={"rewind_to": t1}, **retcon)))  # o t2 fica de pé
        self.assertIn("TIME_BACKWARDS", str(attempt("combat.attack", time={"rewind_to": t1})))
        res = attempt("meta.retcon", time={"rewind_to": {"turn": t1, "annuls": [t2]}}, **retcon)
        self.assertNotIsInstance(res, EngineError, res)
        c = Campaign.open("sonda")
        self.assertEqual((c.clock["absolute_day"], c.clock["minute"]), (before["absolute_day"], before["minute"]))

        retract = {"by": "gm", "op": "set", "file": "world/locations/loc_prova.json", "path": "retracted",
                   "value": {"by": "retcon", "reason": "não houve"}, "reason": "/retcon"}
        self.assertIn("RETRACT_RETCON_ONLY", str(attempt("explore.search", state_changes=[retract])))
        path = c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin["location"] = "loc_prova"
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        self.assertIn("RETRACTED_IN_USE", str(attempt("meta.retcon", state_changes=[retract], **retcon)))  # o PC ficava no lugar anulado
        move = {"by": "gm", "op": "set", "file": "entities/characters/pc_jin.json", "path": "location", "value": None, "reason": "/retcon"}
        res = attempt("meta.retcon", state_changes=[retract, move], **retcon)
        self.assertNotIsInstance(res, EngineError, res)
        self.assertNotIn("Prova", str(lk.find(Campaign.open("sonda"), "loc_prova")))
        self.assertEqual(json.loads((loc / "loc_prova.json").read_text(encoding="utf-8"))["name"], "Prova")  # o histórico fica

    def test_the_class_turn_casts_and_reads_what_it_staged(self):
        """Leva 281 (ensaio do arco das sombras): a disciplina que o turno do Job Change grava vale no cast do mesmo turno (o
        cast lia só a ficha e recusava), a mana que o chamar da tropa tirou entra no 💧 do cast, a técnica que é um comando do
        engine (mechanics.engine) não é TECHNIQUE_INCOMPLETE e a régua do 'a sério' diz o rank real que o attack usa."""
        from engine import magic, troops
        from engine.validate import technique_issues

        c, tid = self._class_turn()
        before = int(c.character("pc_jin")["stats"]["mana"]["current"])
        paid = troops.call(c, "pc_jin", "tropa_jin", 5, turn=tid, trait="invocacao")["cost"]
        out = magic.cast_on_turn(c, tid, "pc_jin", "sombras", "E", forma="a sombra sobe do chão", nome="Arise", rng=lambda n: 10)
        cast = out["cast"]
        self.assertEqual(cast["mana_before"], before - paid)
        self.assertEqual(technique_issues(c, {"name": "Extração de Sombras", "level": 1, "effect": "extrai a sombra",
                                              "source": "sistema:job_change", "mechanics": {"engine": "engine tropa extrair"}})[0], [])
        self.assertTrue(technique_issues(c, {"name": "X", "level": 1, "effect": "x", "source": "x", "mechanics": {"engine": "faz"}})[0])
        u = c.universe
        ch = {"stats": {"attributes": {a: 40 for a in u.attributes}}, "abilities": {"sword": {"school": "x", "rank": "E"}, "disciplines": {}}}
        line = " ".join(R.scale_ruler(u, ch))
        self.assertIn(R.real_rank(u, ch, "E", "attributes"), line)
        self.assertNotEqual(R.real_rank(u, ch, "E", "attributes"), "E")

    def test_leaving_an_instant_says_it_closes(self):
        """Leva 281: o PLACE_LEFT_OPEN da instantânea falava do relógio do Duplo; agora diz que sair a fecha (#instant_dungeon.exit),
        e o lugar que o /retcon anula não avisa."""
        from engine.errors import Report

        c = self.c
        loc = c.root / "world" / "locations"
        loc.mkdir(parents=True, exist_ok=True)
        for lid, extra in (("loc_inst", {"instant": True}), ("loc_fora", {})):
            (loc / f"{lid}.json").write_text(json.dumps({"id": lid, "name": lid, "parent": None, "kind": "portal", **extra}), encoding="utf-8")
        path = c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin["location"] = "loc_inst"
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        move = {"op": "set", "file": "entities/characters/pc_jin.json", "path": "location", "value": "loc_fora"}
        rep = Report()
        opt_in.check_left_open(c, {"state_changes": [move]}, rep, {})
        self.assertIn("fecha", str(rep.warnings))
        rep = Report()
        opt_in.check_left_open(c, {"state_changes": [move, {"op": "set", "file": "world/locations/loc_inst.json", "path": "retracted",
                                                             "value": {}}]}, rep, {})
        self.assertEqual(rep.warnings, [])

    def test_rules_reads_the_tables_world(self):
        """Leva 281: 'engine rules klein_orleans sombra' buscava a palavra 'klein_orleans' no MT e o Mestre do SL concluía que a
        regra não existia; a mesa no 1º alvo vale como --campaign."""
        import contextlib
        import io

        from engine import cli

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["rules", "sonda", "extração", "--json"])
        self.assertIn("shadows", buf.getvalue())

    def test_the_shadow_costs_nothing_to_call_and_mana_to_remake(self):
        """Leva 282 (autor 04/12, 'Chamar grátis, refazer paga' e 'Pela curva do INT'; a obra: a sombra fica guardada na sombra do
        Jinwoo, mana só para curá-la; ele guardava 20 no começo e o limite cresceu com a mana): chamar a sombra não custa, a
        cabeça destruída em luta fica quebrada até o engine tropa refazer (5 por cabeça), a nomeada se chama sem custo e se
        refaz pelo custo do rank; a reserva de massa cabe no limite da semente pela faixa do INT."""
        from engine import magic, troops
        from engine.errors import EngineError

        c, tid = self._class_turn()
        u = c.universe
        root = c.root / "entities" / "characters"
        orc = json.loads((root / "npc_orc.json").read_text(encoding="utf-8"))
        army = {**orc, "id": "tropa_jin", "monster": {"guild_rank": "A", "species": "cavaleiro"},
                "troop": {"owner": "pc_jin", "kind": "sombra", "head_hp": 160, "species": "cavaleiro", "patente": "cavaleiro",
                          "reserve": 10, "out": 0},
                "stats": {**orc["stats"], "hp": {"current": 0, "max": 1600}, "ac": 19}}
        (root / "tropa_jin.json").write_text(json.dumps(army), encoding="utf-8")
        c = Campaign.open("sonda")
        mana = lambda: [o for o in c.load(f"turns/{tid}.json")["state_changes"]  # noqa: E731
                        if o.get("path") == "stats.mana.current" and o.get("file", "").endswith("pc_jin.json")]
        troops.call(c, "pc_jin", "tropa_jin", 6, turn=tid)
        self.assertEqual(mana(), [])  # chamar não custa
        data = c.load_copy(f"turns/{tid}.json")  # a luta derruba 2 cabeças
        data["state_changes"].append({"by": "rules", "op": "inc", "file": "entities/characters/tropa_jin.json",
                                      "path": "stats.hp.current", "value": -320, "reason": "golpe"})
        c.write_now(f"turns/{tid}.json", data)
        out = troops.dismiss(c, "tropa_jin", None, turn=tid)
        self.assertEqual(out["heads"], 0)
        sets = {o["path"]: o["value"] for o in c.load(f"turns/{tid}.json")["state_changes"]
                if o.get("file") == "entities/characters/tropa_jin.json" and o["op"] == "set"}
        self.assertEqual((sets["troop.broken"], sets["troop.out"]), (2, 0))
        with self.assertRaises(EngineError) as ctx:
            troops.call(c, "pc_jin", "tropa_jin", 9, turn=tid)  # 10 − 2 quebradas
        self.assertEqual(ctx.exception.code, "TROOP_LIMIT")
        res = troops.remake(c, "pc_jin", "tropa_jin", None, turn=tid)
        self.assertEqual(res["cost"], 2 * int(u.rules("combat")["troops"]["shadow"]["remake_per_head"]))
        troops.call(c, "pc_jin", "tropa_jin", 10, turn=tid)
        with self.assertRaises(EngineError) as ctx:
            troops.remake(c, "pc_jin", "tropa_jin", None, turn=tid)
        self.assertEqual(ctx.exception.code, "REMAKE_NONE")

        # a nomeada: chamar sem custo, refazer pelo rank
        shade = {**orc, "id": "npc_sombra_rei", "monster": {"guild_rank": "S", "species": "rei", "stats_reason": "teste"},
                 "shadow": {"owner": "pc_jin", "patente": "marechal", "from": "npc_rei"},
                 "stats": {**orc["stats"], "attributes": {a: 30 for a in orc["stats"]["attributes"]}, "hp": {"current": 0, "max": 600}},
                 "status": "dead"}
        (root / "npc_sombra_rei.json").write_text(json.dumps(shade), encoding="utf-8")
        jin = json.loads((root / "pc_jin.json").read_text(encoding="utf-8"))
        jin["stats"]["mana"] = {"current": 1000, "max": 1000}
        (root / "pc_jin.json").write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        res = troops.remake(c, "pc_jin", "npc_sombra_rei", None, turn=tid)
        self.assertEqual(res["cost"], int(u.rules("ranks")["mana_cost"]["S"]))
        cast = magic.cast_on_turn(c, tid, "pc_jin", "sombras", "E", forma="o rei sobe", nome="Arise", invocado="npc_sombra_rei",
                                  rng=lambda n: 10)["cast"]
        self.assertEqual(cast["cost"], 0)

    def test_shadow_exchange_swaps_the_places(self):
        """DEV-20261217-SL-91 (klein T000257/T000259): a regra citava a Troca de Sombras sem fonte nem comando; o Mestre a deu à
        mão e o engine não movia ninguém. Sem a técnica recusa; com ela, o Jogador vai ao lugar da nomeada e ela ao dele, e a
        cena vai junto."""
        from engine import troops
        from engine.errors import EngineError

        c, tid = self._class_turn()
        root = c.root / "entities" / "characters"
        orc = json.loads((root / "npc_orc.json").read_text(encoding="utf-8"))
        shade = {**orc, "id": "npc_sombra_rei", "location": "loc_longe", "shadow": {"owner": "pc_jin", "patente": "marechal"}}
        (root / "npc_sombra_rei.json").write_text(json.dumps(shade), encoding="utf-8")
        c = Campaign.open("sonda")
        with self.assertRaises(EngineError) as ctx:
            troops.exchange(c, "pc_jin", "npc_sombra_rei", turn=tid)
        self.assertEqual(ctx.exception.code, "EXCHANGE_NOT_LEARNED")
        jin = json.loads((root / "pc_jin.json").read_text(encoding="utf-8"))
        jin.setdefault("abilities", {}).setdefault("techniques", []).append({"name": "Troca de Sombras"})
        (root / "pc_jin.json").write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        with self.assertRaises(EngineError) as ctx:
            troops.exchange(c, "pc_jin", "npc_orc", turn=tid)
        self.assertEqual(ctx.exception.code, "EXCHANGE_NOT_SHADOW")
        here = jin["location"]
        res = troops.exchange(c, "pc_jin", "npc_sombra_rei", turn=tid)
        self.assertTrue(res["moved"])
        data = c.load(f"turns/{tid}.json")
        sets = {o["file"].rsplit("/", 1)[-1]: o["value"] for o in data["state_changes"] if o.get("path") == "location"}
        self.assertEqual((sets["pc_jin.json"], sets["npc_sombra_rei.json"], data["scene"]["location"]), ("loc_longe", here, "loc_longe"))

    def test_the_named_shadow_rides_in_the_owner_shadow(self):
        """DEV-20261226-SL-101 (klein T000280): as 26 nomeadas ficaram no portal S onde nasceram, já fechado, e a guarda das bocas
        só existia na fala do Bento. Sem ordem a nomeada anda com o dono (autor, 26/12); o set location do turno é a ordem e
        grava shadow.post; a que ficou longe sem posto e o posto fechado avisam."""
        from engine.apply import apply_turn

        c = self.c
        a, b, gone, far = (f"loc_t{i}" for i in range(4))
        for lid in (a, b, gone, far):
            c.write_now(f"world/locations/{lid}.json", {"id": lid, "name": lid, "kind": "portal", "parent": "loc_coreia",
                                                        "closed": lid == gone})
        jin = c.load_copy("entities/characters/pc_jin.json")
        jin["location"], jin["stats"]["hp"] = a, {"current": 12, "max": 12}
        c.write_now("entities/characters/pc_jin.json", jin)
        for cid, at in (("npc_sombra_um", a), ("npc_sombra_velha", gone), ("npc_sombra_boca", b), ("npc_sombra_longe", far)):
            c.write_now(f"entities/characters/{cid}.json", {**jin, "id": cid, "kind": "npc", "location": at, "guild": None,
                                                            "money": {"copper": 0, "ouro": 0},
                                                            "shadow": {"owner": "pc_jin", "patente": "cavaleiro", "from": "x"}})
        c.write_now("scene.json", {**c.load("scene.json"), "location": a})
        c = Campaign.open("sonda")
        go = lambda cid, lid: {"by": "gm", "op": "set", "file": f"entities/characters/{cid}.json", "path": "location", "value": lid,
                               "reason": "teste"}
        tid = self.propose(c, state_changes=[go("pc_jin", far), go("npc_sombra_boca", b)], scene={"location": far})
        res = apply_turn(c, tid)
        c = Campaign.open("sonda")
        where = {cid: (c.character(cid)["location"], c.character(cid)["shadow"].get("post"))
                 for cid in ("npc_sombra_um", "npc_sombra_velha", "npc_sombra_boca", "npc_sombra_longe")}
        self.assertEqual(where, {"npc_sombra_um": (far, None), "npc_sombra_velha": (far, None), "npc_sombra_boca": (b, b),
                                 "npc_sombra_longe": (far, None)})  # a de longe: o dono chegou a ela
        tid = self.propose(c, state_changes=[go("pc_jin", a), go("npc_sombra_boca", a)], scene={"location": a})
        apply_turn(c, tid)
        c = Campaign.open("sonda")
        self.assertEqual((c.character("npc_sombra_boca")["location"], c.character("npc_sombra_boca")["shadow"].get("post")), (a, None))
        sh = c.load_copy("entities/characters/npc_sombra_boca.json")
        sh["location"], sh["shadow"]["post"] = gone, gone
        c.write_now("entities/characters/npc_sombra_boca.json", sh)
        sh = c.load_copy("entities/characters/npc_sombra_longe.json")
        sh["location"] = b
        c.write_now("entities/characters/npc_sombra_longe.json", sh)
        c = Campaign.open("sonda")
        res = apply_turn(c, self.propose(c))
        codes = {w["code"] for w in res["warnings"]}
        self.assertTrue({"SHADOW_POST_CLOSED", "SHADOW_NO_POST"} <= codes, codes)

    def test_shadow_exchange_reaches_the_night_troop_inside_the_red_gate(self):
        """DEV-20261226-SL-99 (klein T000276): a tropa da ordem da noite ficou dentro do Vermelho, sem ficha no lugar, e o
        tropa trocar não a achava; o Mestre moveu o PC à mão. O portal da noite que espera o dono é alvo da Troca, e o selo
        não a segura (autor, 26/12: nos dois sentidos); o portal de outro dono, ou sem tropa esperando, recusa."""
        from engine import troops
        from engine.errors import EngineError

        c, tid = self._class_turn()
        root = c.root / "entities" / "characters"
        jin = json.loads((root / "pc_jin.json").read_text(encoding="utf-8"))
        jin.setdefault("abilities", {}).setdefault("techniques", []).append({"name": "Troca de Sombras"})
        (root / "pc_jin.json").write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        red = {"id": "loc_portal_vermelho", "name": "Portal B", "kind": "portal", "red": True, "rights_owner": "pc_jin",
               "night_wait": True, "closed": False}
        c.write_now("world/locations/loc_portal_vermelho.json", red)
        c.write_now("world/locations/loc_portal_alheio.json", {**red, "id": "loc_portal_alheio", "rights_owner": "fac_x"})
        c = Campaign.open("sonda")
        with self.assertRaises(EngineError) as ctx:
            troops.exchange(c, "pc_jin", "loc_portal_alheio", turn=tid)
        self.assertEqual(ctx.exception.code, "EXCHANGE_NOT_SHADOW")
        res = troops.exchange(c, "pc_jin", "loc_portal_vermelho", turn=tid)
        self.assertTrue(res["moved"])
        data = c.load(f"turns/{tid}.json")
        sets = [o["value"] for o in data["state_changes"] if o.get("path") == "location" and o["file"].endswith("pc_jin.json")]
        self.assertEqual((sets, data["scene"]["location"]), (["loc_portal_vermelho"], "loc_portal_vermelho"))
        self.assertIn("exchange", c.universe.rules("portals")["red"])

    def _boss(self, c, cid="npc_tita", rank="S", **more):
        orc = c.character("npc_orc")
        return {**orc, "id": cid, "profile": {**orc["profile"], "name": "Hugo"}, "status": "dead",
                "monster": {**orc["monster"], "guild_rank": rank, "boss": True},
                "stats": {**orc["stats"], "attributes": {a: 30 for a in orc["stats"]["attributes"]}, "hp": {"current": 0, "max": 600}},
                "abilities": {**orc["abilities"], "techniques": []}, **more}

    def test_the_boss_is_born_with_gifts_and_the_shadow_keeps_them(self):
        """DEV-20261218-SL-94 e SL-96 (klein: 27 nomeadas e 32 chefes sem técnica; 26 sem vontade; autor 18/12): o chefe criado sem
        dom é recusado, a sombra guarda os da patente no nível da Extração, sobe com ela, e ganha voz, vontade e rival."""
        from engine import gifts, portals, troops
        from engine.combat import run_attack
        from engine.errors import EngineError

        c, tid = self._class_turn()
        u, root = c.universe, c.root / "entities" / "characters"
        boss, jin = self._boss(c), json.loads((root / "pc_jin.json").read_text(encoding="utf-8"))
        self.assertEqual((gifts.due(u, boss), gifts.due(u, self._boss(c, rank="C")), gifts.due(u, {**boss, "monster": {"guild_rank": "S"}})), (3, 1, 0))
        dons = [{"mold": "montaria", "name": "Asas", "effect": "voa com gente"},
                {"mold": "golpe_de_assinatura", "name": "Cauda", "effect": "a cauda desce"},
                {"mold": "estilo", "name": "Do Alto", "effect": "mergulha", "when": "o alvo no chão", "counter": "teto baixo"}]
        with self.assertRaises(EngineError):  # o estilo sem quando
            gifts.build(u, {"mold": "estilo", "name": "X", "effect": "y"}, "S", 1, "sistema:dom:x")
        boss["abilities"]["techniques"] = [gifts.build(u, d, "S", 1, "sistema:dom:npc_tita") for d in dons]
        self.assertEqual(boss["abilities"]["techniques"][1]["mechanics"]["extra_damage_rank"], "S")
        jin["stats"]["attributes"]["INT"] = 36
        jin.setdefault("abilities", {}).setdefault("techniques", []).append({"name": "Extração de Sombras", "level": 2, "source": "sistema:classe"})
        for ch in (boss, jin):
            (root / f"{ch['id']}.json").write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        out = troops.extract(c, "pc_jin", ["npc_tita"], turn=tid, rng=lambda n: 20)
        self.assertIn("guarda da vida: Asas Nv.2", out["line"])
        made = next(o["value"] for o in c.load(f"turns/{tid}.json")["state_changes"] if o["op"] == "create")
        kept = made["abilities"]["techniques"]
        self.assertEqual(len(kept), u.rules("system")["shadows"]["gifts"]["shadow_count"][made["shadow"]["patente"]])
        self.assertEqual(kept[0]["mechanics"]["carries"], 12)  # o Nv.2 da Extração

        shade = {**made, "shadow": {**made["shadow"], "patente": "marechal"}}
        (root / "npc_sombra_tita.json").write_text(json.dumps(shade, ensure_ascii=False), encoding="utf-8")
        (root / "npc_sombra_b.json").write_text(json.dumps({**shade, "id": "npc_sombra_b", "shadow": {"owner": "pc_jin", "patente": "elite"}},
                                                           ensure_ascii=False), encoding="utf-8")
        jin["abilities"]["techniques"][-1]["level"] = "max"
        (root / "pc_jin.json").write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        self.assertIn("SHADOW_LIFE", [k for k, _ in gifts.gaps(c, "pc_jin")])
        self.assertIn("SHADOW_LEVEL", [k for k, _ in gifts.gaps(c, "pc_jin")])
        self.assertEqual(gifts.raise_all(c, "pc_jin", turn=tid)["raised"], 2)
        self.assertIn("fala em voz alta", gifts.speaks(c, c.character("npc_sombra_tita")))
        self.assertIn("não fala", gifts.speaks(c, c.character("npc_sombra_b")))
        life = {"id": "npc_sombra_tita", "voice": "grave", "wants": "voar de dia", "bond": {"to": "npc_sombra_b", "kind": "rival", "why": "a outra ronca"}}
        gifts.give(c, [life], turn=tid)
        ops = {o["file"]: o for o in c.load(f"turns/{tid}.json")["state_changes"]}
        self.assertEqual(ops["agent_state/npc_sombra_tita.json"]["value"]["intentions"], ["voar de dia"])
        c.write_now("relationships/npc_sombra_tita.json", ops["relationships/npc_sombra_tita.json"]["value"])
        self.assertIn("rivais: a outra ronca", gifts.night_line(Campaign.open("sonda"), 3))
        with self.assertRaises(EngineError) as ctx:  # a elite guarda um, e já tem mais
            gifts.give(c, [{"id": "npc_sombra_b", "dons": dons[1:2]}], turn=tid)
        self.assertEqual(ctx.exception.code, "GIFT_FULL")
        self.assertIn("voando com até", portals.travel_time(c, 300))

        # o alvo no ar: quem é lento e não atira não chega; quem voa chega
        fly = {**shade, "id": "npc_voa", "shadow": None, "conditions": [{"id": "voando"}], "status": "alive"}
        fly["monster"] = {**fly["monster"], "boss": False}
        slow = {**fly, "id": "npc_lento", "conditions": [], "stats": {**fly["stats"], "attributes": {a: 10 for a in fly["stats"]["attributes"]}}}
        for ch in (fly, slow):
            (root / f"{ch['id']}.json").write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        with self.assertRaises(EngineError) as ctx:
            run_attack(c, "npc_lento", "npc_voa", rng=lambda n: n)
        self.assertEqual(ctx.exception.code, "OUT_OF_REACH")
        self.assertIn("técnica Cauda", run_attack(c, "npc_voa", "npc_lento", tecnica="Cauda", rng=lambda n: n - 1)["line"])

    def test_the_boss_sheet_without_gifts_is_refused(self):
        """SL-94: o turno que cria o chefe sem dom não passa; a ficha que o Mestre já escreveu recebe o dom no mesmo turno."""
        from engine import gifts

        c, tid = self._class_turn()
        boss = {**self._boss(c), "status": "alive", "stats": {**self._boss(c)["stats"], "hp": {"current": 600, "max": 600}}}
        data = c.load_copy(f"turns/{tid}.json")
        data["state_changes"] = [{"by": "gm", "op": "create", "file": "entities/characters/npc_tita.json", "value": boss, "reason": "chefe"}]
        c.write_now(f"turns/{tid}.json", data)
        self.assertIn("BOSS_GIFT", self._apply_codes(tid))
        gifts.give(Campaign.open("sonda"), [{"id": "npc_tita", "dons": [{"mold": "corrida", "name": n, "effect": "corre"} for n in "abc"]}], turn=tid)
        self.assertNotIn("BOSS_GIFT", self._apply_codes(tid))

    def _apply_codes(self, tid):
        from engine.apply import ValidationFailed, apply_turn

        try:
            apply_turn(Campaign.open("sonda"), tid)
        except ValidationFailed as exc:
            return [e["code"] for e in exc.report.errors]
        return []

    def test_every_level_of_a_canon_skill_changes_something(self):
        """DEV-20261218-SL-97 (klein T000206, T000238, T000263): o Golpe Fatal na max sem o dano do texto e a Extração Nv.2 igual à
        Nv.1. Toda habilidade da obra tem os degraus, nenhum repete o anterior, e o apply recusa o nível vazio."""
        from engine import troops
        from engine.validate import mold_issues, mold_line, mold_table, promise_issues

        u = self.c.universe
        for name in u.rules("system")["skills"]["canon"]["skills"]:
            rows = [mold_line(u, {"name": name, "level": lv}) for lv in mold_table(u, {"name": name})[name]["levels"]]
            self.assertEqual(len({json.dumps(r, sort_keys=True) for r in rows}), len(rows), name)
        vital = {"name": "Golpe Fatal", "level": "max", "rank": "S", "effect": "soma o dano extra",
                 "mechanics": {"ignores_parry_below": True, "limit": "10 de mana"}}
        self.assertTrue(mold_issues(u, vital) and promise_issues(u, vital))
        vital["mechanics"]["extra_damage_rank"] = "NAC"
        self.assertEqual(mold_issues(u, vital) + promise_issues(u, vital), [])
        self.assertEqual(promise_issues(u, {"name": "x", "effect": "um dia, com desvantagem", "mechanics": {}}), [])
        own = {"name": "Assobio", "level": 1, "effect": "chama", "mechanics": {"initiative": 1}, "source": "sistema:x"}
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin.setdefault("abilities", {}).setdefault("techniques", []).append(own)
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        self.assert_refused("SKILL_STEP_EMPTY", Campaign.open("sonda"), intent={"type": "system.window"}, state_changes=[
            {"by": "gm", "op": "set", "file": "entities/characters/pc_jin.json", "path": "abilities.techniques[name=Assobio].level", "value": 2,
             "reason": "sistema:x"}])
        base = troops.capacity(self.c, jin)[0]
        jin["abilities"]["techniques"].append({"name": "Armazenamento de Sombras", "mechanics": {"reserve_pct": 150}})
        self.assertEqual(troops.capacity(self.c, jin)[0], base * 3 // 2)

    def test_the_world_pays_for_the_closed_calamity(self):
        """DEV-20261218-SL-95 (klein T000263: a Associação de 70 bi pagou 300 bi; autor 18/12, 'com o mundo pagando'): um terço do
        país na hora, o resto dos outros em 3 dias, uma vez só, e o caixa deles sente."""
        from engine import civic, coalition
        from engine.errors import EngineError, Report

        c, lid = self.c, "loc_portal_s"
        place = {"id": lid, "name": "Portal S", "kind": "portal", "parent": "loc_coreia", "rank_real": "S", "clock": {"status": "active"}}
        c.write_now(f"world/locations/{lid}.json", place)
        c = Campaign.open("sonda")
        shut = [{"by": "gm", "op": "set", "file": f"world/locations/{lid}.json", "path": "closed", "value": True, "reason": "fim"}]
        rec = {"raid": lid, "move": "pagar", "entre": 2}
        with self.assertRaises(EngineError):  # ainda aberto
            coalition.move_ops(c, rec, [])
        rep = Report()
        coalition.check(c, {"turn": "T9", "state_changes": shut}, rep)
        self.assertEqual([w["code"] for w in rep.warnings], ["BOUNTY_DUE"])
        ops, _ = coalition.move_ops(c, rec, [], shut)
        self.assertEqual(ops[1]["value"], round(150e9 * 0.3333))
        rep = Report()
        coalition.check(c, {"turn": "T9", "coalition_moves": [rec], "state_changes": shut + ops}, rep)
        self.assertEqual((rep.ok, rep.warnings), (True, []))
        with self.assertRaises(EngineError):  # o turno que fechou já pagou à mão
            coalition.move_ops(c, rec, [], shut + [{"reason": "pagamento:associacao"}])
        c.write_now(coalition.FILE, ops[0]["value"])
        gov = {"countries": {"loc_coreia": {"offices": {"associacao": {"cash": 70e9}, "estado": {"cash": 250e9}}}}}
        data, due, news = coalition.state(c), [], []
        coalition._collect(c, data, gov, c.today(), due, lambda *a: news.append(a))
        coffers = {k: v["cash"] for k, v in gov["countries"]["loc_coreia"]["offices"].items()}
        self.assertEqual((coffers["associacao"], round(coffers["estado"] / 1e9), due), (0, 220, []))
        with self.assertRaises(EngineError):  # antes do prazo
            coalition.move_ops(c, rec, [])
        coalition._collect(c, data, gov, c.today() + 3, due, lambda *a: news.append(a))
        coalition._collect(c, data, gov, c.today() + 4, due, lambda *a: news.append(a))
        self.assertEqual((len(due), len(news)), (1, 1))
        data["bounties"][lid]["due"] = c.today()
        c.write_now(coalition.FILE, data)
        again, _ = coalition.move_ops(c, rec, [])
        self.assertEqual(ops[1]["value"] + again[1]["value"], 150000000000)

    def test_the_reach_already_answers_and_the_next_s_key_is_the_castle(self):
        """DEV-20261218-SL-93 (klein T000260: alcance global, e 'a Globo entra em plantão?' deu NÃO) e SL-94 (a próxima chave S é a
        do Castelo do Demônio)."""
        from engine.errors import EngineError, Report
        from engine.narration import name_vocab, unregistered_names
        from engine.opt_in import check_floors
        from engine.oracle import run_oracle

        c, tid = self._class_turn()
        data = c.load_copy(f"turns/{tid}.json")
        data["rolls"] = [{"id": "r1", "reach": {"band": "global", "poster": "pc_jin"}}]
        c.write_now(f"turns/{tid}.json", data)
        ask = lambda q: run_oracle(c, "provavel", q, why="o sinal é aberto a todas", turn=tid, seen=True, rng=lambda n: 50)  # noqa: E731
        with self.assertRaises(EngineError) as ctx:
            ask("a Globo pega o sinal aberto da Associação e entra em plantão ao vivo no Brasil?")
        self.assertEqual(ctx.exception.code, "ORACLE_COVERED")
        self.assertTrue(ask("chega ao PC um convite de entrevista do telejornal da TV aberta que cobriu a live?"))
        self.assertEqual(unregistered_names("O povo parou na Paulista, em Lisboa e em Ohio, no ritmo do Samba.", name_vocab(c)), [])

        def codes(lid, total, guards, boss):
            c.stage(f"world/locations/{lid}.json", {"id": lid, "kind": "portal", "rank_real": "S",
                                                    "floors": {"total": total, "cleared": 0, "guardians": guards, "boss_floor": boss}})
            rep = Report()
            check_floors(c, {"rolls": [], "state_changes": [{"file": f"world/locations/{lid}.json", "op": "create"}]}, rep, {})
            return {e["code"] for e in rep.errors} - {"FLOORS_POPULATION"}
        self.assertEqual(codes("loc_torre_x", 50, [10], 50), {"CASTLE_FIRST"})
        self.assertEqual(codes("loc_castelo_demonio", 50, [10], 50), {"CASTLE_FLOORS"})
        self.assertEqual(codes("loc_castelo_demonio", 100, [1, 50, 75], 100), set())
        self.assertEqual(codes("loc_torre_y", 50, [10], 50), set())

    def test_the_army_has_room_for_what_the_int_allows(self):
        """Leva 282 (autor 04/12, 'Pela curva do INT'): a extração além do armazenamento (o limite da semente pela faixa do INT,
        o Jin de INT 27 guarda 30) não guarda a sombra e diz quantas ficaram de fora."""
        from engine import troops

        c, tid = self._class_turn()
        root = c.root / "entities" / "characters"
        orc = json.loads((root / "npc_orc.json").read_text(encoding="utf-8"))
        horde = {**orc, "id": "tropa_horda", "monster": {**orc["monster"], "guild_rank": "C", "species": "goblin"},
                 "troop": {"owner": "npc_rei", "kind": "horda", "head_hp": 80, "species": "goblin"},
                 "stats": {**orc["stats"], "hp": {"current": 0, "max": 40 * 80}}, "status": "dead"}
        (root / "tropa_horda.json").write_text(json.dumps(horde), encoding="utf-8")
        c = Campaign.open("sonda")
        self.assertEqual(troops.capacity(c, c.character("pc_jin"))[0], 30)
        out = troops.extract(c, "pc_jin", ["tropa_horda:40"], turn=tid, rng=lambda n: 20)
        rec = out["extraction"][0]
        self.assertEqual((rec["ok"], rec["unstored"]), (30, 10))
        self.assertIn("sem lugar", out["line"])
        made = next(o["value"] for o in c.load(f"turns/{tid}.json")["state_changes"] if o["op"] == "create")
        self.assertEqual(made["troop"]["reserve"], 30)

    def test_a_point_that_raises_the_max_raises_the_current(self):
        """DEV-20261204-SL-46 (klein T000147: INT 54 → 64, máxima 654 → 814 e a atual parada; autor 04/12, 'O ganho entra na
        atual', todo universo): o atributo que sobe a máxima pede o mesmo ganho na atual (POOL_GAIN_MISSING)."""
        from engine.apply import apply_turn
        from engine.errors import EngineError

        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        jin = json.loads(path.read_text(encoding="utf-8"))
        jin["stats"]["hp"] = {"current": 12, "max": 12}
        jin["stats"]["level"], jin["stats"]["points"] = 2, {"unspent": 5, "extra": 0}
        path.write_text(json.dumps(jin, ensure_ascii=False), encoding="utf-8")
        file = "entities/characters/pc_jin.json"
        base = [{"by": "gm", "op": "set", "file": file, "path": "stats.attributes.INT", "value": 13, "reason": "nivel:pontos"},
                {"by": "gm", "op": "inc", "file": file, "path": "stats.points.unspent", "value": -2, "reason": "nivel:pontos"},
                {"by": "gm", "op": "set", "file": file, "path": "stats.mana.max", "value": 52, "reason": "sistema:INT"}]
        tid = self.propose(Campaign.open("sonda"), state_changes=base)
        with self.assertRaises(EngineError) as ctx:
            apply_turn(Campaign.open("sonda"), tid)
        self.assertIn("POOL_GAIN_MISSING", str(ctx.exception))
        data = Campaign.open("sonda").load_copy(f"turns/{tid}.json")
        data["state_changes"].append({"by": "gm", "op": "inc", "file": file, "path": "stats.mana.current", "value": 32,
                                      "reason": "ganho:mana.max"})
        Campaign.open("sonda").write_now(f"turns/{tid}.json", data)
        res = apply_turn(Campaign.open("sonda"), tid)
        self.assertNotIn("POOL_GAIN_MISSING", str(res))
        self.assertEqual(Campaign.open("sonda").character("pc_jin")["stats"]["mana"]["current"], 52)

    def _forged(self, tech: dict, **sheet_kw) -> None:
        """A técnica forjada na ficha do Jin (rules/system.json#skills.forge), e o que mais o teste pedir na ficha."""
        path = self.c.root / "entities" / "characters" / "pc_jin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["abilities"]["techniques"] = [tech]
        for key, val in sheet_kw.items():
            sheet["abilities" if key == "disciplines" else "stats"][key] = val
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")

    def test_the_forge_molds_read_existing_tables(self):
        """Leva 292 (autor 08/12, pop-ups: opção A, molde + trapping): as linhas 13–16 da caixa apontam para a forja, não para a
        Loja; cada degrau de cada molde, em cada rank até o teto S, sai de tabela que existe (nenhum número do Mestre)."""
        from engine.validate import mold_issues

        system = self.c.universe.rules("system")
        rows = {r["item"]: r for r in system["daily_quest"]["reward"]["box_table"]["rows"]}
        for item in ("habilidade_nova", "melhoria_de_habilidade"):
            self.assertIn("#skills.forge", rows[item]["effect"])
        forge = system["skills"]["forge"]
        self.assertEqual((forge["rank_cap"], len(forge["molds"])), ("S", 10))
        tech = {"name": "x", "mold": "reforco", "level": 1, "rank": "A", "mechanics": {"FOR": 10}}
        self.assertEqual(mold_issues(self.c.universe, tech), [])
        self.assertTrue(mold_issues(self.c.universe, {**tech, "rank": "NAC"}))  # o teto S, como o item
        from engine.universe import get_universe
        self.assertEqual(mold_issues(get_universe("mushoku_tensei"), {**tech, "mechanics": {"FOR": 99}}), [])  # o MT não tem forja

    def test_the_forged_blow_adds_the_die_of_its_rank(self):
        """Leva 292 (autor 08/12, 'molde de corpo paga com limite, sem mana'): o golpe_de_assinatura sem vantagem vale no
        attack --tecnica e soma o dado do rank dele (rules/combat.json#sword_rank_extra_damage, a conta da arma do Sistema)."""
        from engine import combat

        self._arena()
        self._forged({"name": "Punho de Fundição", "level": 1, "rank": "B", "mold": "golpe_de_assinatura", "source": "sistema:feito",
                      "effect": "o soco que fecha a luta", "mechanics": {"extra_damage_rank": "B", "limit": "1x por rodada"}})
        res = combat.run_attack(self.c, "pc_jin", "npc_orc", weapon="desarmado", tecnica="Punho de Fundição", rng=lambda n: min(n, 15))
        self.assertIn("técnica Punho de Fundição: +3d8 do rank B", res["line"])
        self.assertIn(("3d8", "técnica Punho de Fundição B"), [(r["formula"], r["purpose"]) for r in res["rolls"]])

    def test_the_mana_art_casts_one_rank_above(self):
        """Leva 292 (autor 08/12, 'o molde de mana paga o mana_cost do rank'): a arte_de_mana Nv.1 de cura E conjura a cura D,
        pagando o rules/ranks.json#mana_cost do D; sem ela, RANK_TOO_LOW."""
        from engine import magic
        from engine.errors import EngineError

        with self.assertRaises(EngineError):
            magic.plan_cast(self.c, "pc_jin", "cura", "D", power_required=False)
        self._forged({"name": "Mãos de Aurora", "level": 1, "rank": "C", "mold": "arte_de_mana", "source": "sistema:feito",
                      "effect": "a cura sai um rank acima", "mechanics": {"discipline_rank_bonus": {"discipline": "cura", "n": 1}}},
                     disciplines={"cura": "E"})
        rec = magic.plan_cast(self.c, "pc_jin", "cura", "D", power_required=False)
        self.assertEqual((rec["cast"]["caster_rank"], rec["cast"]["cost"]), ("D", self.c.universe.rules("ranks")["mana_cost"]["D"]))
        self.assertIn("Mãos de Aurora: cura E → D", rec["provenance"])

    def test_selling_a_system_item_is_at_the_shop(self):
        """Leva 317 (autor 16/12, klein T000238 e T000240): 'vender o que não uso' foi ao Leilão dos Caçadores; vender é na Loja, em
        segredo, e a gente só com o jogador pedindo o leilão."""
        from engine import shop
        from engine import turns as turns_mod
        from engine.errors import EngineError, Report

        rel = self.c.character_path("pc_jin")
        sheet = self.c.load_copy(rel)
        item = lambda i, **k: {"id": i, "name": i, "qty": 1, "weight_kg": 0, "rank": "S", "kind": "anel", "container": "jogador_do_sistema", **k}  # noqa: E731
        sheet["inventory"]["carried"] += [item("item_a"), item("item_b"), item("item_p", kind="pocao"), item("item_h", container=None)]
        sheet["inventory"]["equipped"] = {"anel": "item_b"}
        self.c.write_now(rel, sheet)
        c = Campaign.open("sonda")
        self.assertIn("1 fora do corpo valem 14.000.000", shop.sale_line(c, "Equipar os melhores e vender o que não uso"))
        self.assertIsNone(shop.sale_line(c, "levar o anel ao leilão e vender lá"))
        self.assertIsNone(shop.sale_line(c, "conversar com a Do"))
        tid, _ = turns_mod.new_turn(c, "vender o que não uso", "")
        for bad in ("item_b", "item_p", "item_h", "item_x"):  # vestido, consumível, de gente, inexistente
            with self.assertRaises(EngineError):
                shop.sell(c, [bad], tid)
        self.assertEqual(shop.sell(c, ["item_a", "item_a"], tid)["gold"], 14_000_000)
        doc, done = c.load_copy(rel), c.load(f"turns/{tid}.json")["state_changes"]
        for o in done:
            doc = ops_mod.apply_op(doc, o)[0]

        def codes(ops):
            rep = Report()
            shop.check_sheet(c, rep, rel, sheet, doc, ops)
            return rep.codes()

        self.assertEqual(codes(done), [])
        out = [{"op": "remove", "path": "inventory.carried", "match": {"id": "item_a"}, "reason": f"leilao:{tid}"}]
        self.assertEqual(codes(out), ["SHOP_SALE"])  # o turno citado não pede leilão
        self.assertEqual(codes([{**out[0], "path": "inventory.carried[id=item_a]", "match": None, "reason": "vendido à Tigre Branco"}]), ["SHOP_SALE"])
        turn = c.load_copy(f"turns/{tid}.json")
        c.write_now(f"turns/{tid}.json", {**turn, "player_input": "quero o anel no leilão"})
        self.assertEqual(codes(out), [])

    def test_the_max_mana_art_hits_one_rank_above_for_the_same_mana(self):
        """Leva 316 (autor 16/12, 'Dano um rank acima'): a max bate como o rank seguinte pelo mesmo custo, o S pelo near_rank do
        NAC, e a cura fecha a linha seguinte até o S; antes a max era o Nv.2."""
        from engine import magic
        from engine.validate import mold_line, technique_issues

        u = self.c.universe
        bonus = mold_line(u, {"mold": "arte_de_mana", "level": "max", "rank": "S"})["discipline_rank_bonus"]
        dmg, heal = u.rules("ranks")["spell_damage"], u.rules("magic")["healing_table"]
        fire = next(d for d in u.rules("magic")["disciplines"]["mago"])

        def cast(discipline, sheet, spell, **change):
            tech = {"name": "Arte", "level": "max", "rank": "S", "mold": "arte_de_mana", "source": "sistema:feito", "effect": "a arte",
                    "mechanics": {"discipline_rank_bonus": {**bonus, "discipline": discipline, **change}}}
            self._forged(tech, disciplines={discipline: sheet}, mana={"current": 5000, "max": 5000, "category": "rank_s"})
            return magic.plan_cast(self.c, "pc_jin", discipline, spell, power_required=False)["cast"]

        for sheet, spell, want in (("E", "C", dmg["B"]), ("S", "S", dmg["near_rank"]["NAC"])):
            with self.subTest(spell=spell):
                got, plain = cast(fire, sheet, spell), cast(fire, sheet, spell, damage_rank=0)
                self.assertEqual((got["damage"], got["cost"], got["effective_rank"]), (want, plain["cost"], spell))
                self.assertEqual(plain["damage"], dmg[spell])
                cast(fire, sheet, spell)  # a ficha com a arte de um elemento passa (a conferência lia o grupo, "mago")
                self.assertEqual(technique_issues(self.c, self.c.character("pc_jin")["abilities"]["techniques"][0])[0], [])
        self.assertEqual([cast("cura", "S", r)["healing"] for r in ("A", "S")], [heal["S"], heal["S"]])

    def test_the_forged_skill_follows_its_mold(self):
        """Leva 292 (autor 08/12: o Mestre não escreve número): a técnica com mold fora da linha do molde no level e no rank
        dela avisa no validate (a antiga) e recusa no apply (a nova ou mudada, SKILL_MOLD); dentro da linha passa."""
        ok = {"name": "Couro de Bigorna", "level": 2, "rank": "C", "mold": "tenacidade", "source": "sistema:caixa",
              "effect": "apanha e fica de pé", "mechanics": {"damage_halved_below_pct": 30, "bonus_per_10pct_hp_lost": 1}}
        bad = {**ok, "mechanics": {"damage_halved_below_pct": 50}}
        self._forged(bad, hp={"current": 12, "max": 12})
        self.assertIn("SKILL_MOLD", [w["code"] for w in validate_campaign(self.c).warnings])
        self._forged(ok, hp={"current": 12, "max": 12})
        self.assertNotIn("SKILL_MOLD", [w["code"] for w in validate_campaign(self.c).warnings])
        file = "entities/characters/pc_jin.json"
        self.assert_refused("SKILL_MOLD", Campaign.open("sonda"), intent={"type": "system.window"}, state_changes=[
            {"by": "rules", "op": "append", "file": file, "path": "abilities.techniques",
             "value": {**bad, "name": "Pele de Ferro"}, "reason": "sistema:caixa"}])
        out = self.play(Campaign.open("sonda"), intent={"type": "system.window"}, state_changes=[
            {"by": "rules", "op": "append", "file": file, "path": "abilities.techniques",
             "value": {**ok, "name": "Pele de Ferro", "mold": "reforco", "level": 1, "mechanics": {"PER": 3}}, "reason": "sistema:caixa"}])
        self.assertNotIn("SKILL_MOLD", str(out))

if __name__ == "__main__":
    unittest.main()
