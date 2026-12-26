"""O universo Naruto roda no engine daqui (Demiurgus, leva C): a física transposta, o cânone com fonte e a separação
dos mundos.

Provas do plano (dev/demiurgus/naruto/triagem.json#plano, leva C): o método do bench_chakra de lá passa na tabela
transposta (média > 7,5); o canon search de 20 perguntas de mesa acha o registro; a ficha da era (T-109); check, cast e
validate numa mesa do Naruto; e o ponteiro de regra de uma mesa do MT nunca resolve no bloco do Naruto.
"""

from __future__ import annotations

import importlib.util
import json
import re
import unittest

from support import REPO, SandboxCase

from engine import canon as canon_mod
from engine import checks, lookup, magic
from engine.campaign import Campaign
from engine.newcamp import new_campaign
from engine.universe import Universe
from engine.validate import validate_campaign

NARUTO = REPO / "universes" / "naruto"


def bench():
    spec = importlib.util.spec_from_file_location("bench_chakra", NARUTO / "source" / "engine" / "bench_chakra.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PhysicsTest(unittest.TestCase):
    def setUp(self):
        self.u = Universe("naruto", REPO / "universes")

    def test_bench_chakra_passes_on_the_transposed_table(self):
        """NSM §6: a tabela foi escolhida por benchmark (7 critérios ancorados no cânone, meta 7,5); a transposta é ela."""
        b = bench()
        cats, cost = self.u.rules("magic")["mana_categories"], self.u.rules("ranks")["mana_cost"]
        keys = ["civil", "baixa", "media", "alta", "vasta", "descomunal", "biju"]
        t = b.Tabela("transposta", dict(zip(b.NIVEIS, [cats[k] for k in keys])), {r: cost[r] for r in b.RANKS})
        media, _ = b.avaliar(t)
        self.assertGreater(media, b.META)
        ctl = self.u.rules("magic")["control"]["multipliers"]
        self.assertEqual(sorted(ctl.values()), sorted(b.CTRL.values()))

    def test_every_block_cites_its_source(self):
        for f in (NARUTO / "rules").glob("*.json"):
            data = json.loads(f.read_text(encoding="utf-8"))
            self.assertTrue(data.get("source"), f.name)

    def test_body_endures_with_strength_and_will_takes_the_torture(self):
        """P-10 (01/12): o corpo que aguenta é FOR (NARUTO RPG ficha.py#ACOES.inevitavel), como o PV (alias VIT → FOR); a dor e a
        tortura são da Vontade (NSM §32-2); a Intuição segue a Percepção (INT, NSM §9-4)."""
        skills = self.u.rules("checks")["skills"]
        self.assertEqual((skills["resistencia"]["attribute"], self.u.attribute("VIT")), ("FOR", "FOR"))
        self.assertIn("tortura", skills["vontade"]["verbs"])
        self.assertEqual(skills["intuicao"]["attribute"], "INT")
        self.assertFalse(any(e.get("provisional") for e in skills.values() if isinstance(e, dict)))

    def test_order_lead_tiers_are_in_ryo(self):
        """Leva 224 (autor, 29/11): as faixas de prazo da ordem delegada estavam em cobre do MT; no Naruto (1 ryō = 1 unidade,
        preços ×9 a ×37) tudo chegava uma faixa mais devagar. O Naruto põe as faixas ×20; o MT segue com as da base."""
        base = json.loads((REPO / "universes" / "_base" / "rules" / "economy.json").read_text(encoding="utf-8"))["orders"]["lead_by_price"]
        tiers = self.u.rules("economy")["orders"]["lead_by_price"]
        self.assertEqual([t.get("max_copper") for t in tiers], [t["max_copper"] * 20 if "max_copper" in t else None for t in base])
        self.assertEqual([(t.get("days"), t.get("hours")) for t in tiers], [(t.get("days"), t.get("hours")) for t in base])
        mt = Universe("mushoku_tensei", REPO / "universes").rules("economy")["orders"]["lead_by_price"]
        self.assertEqual(mt, base)

    def test_the_reward_catalog_is_the_eight_of_the_source(self):
        """DEM-20261129-02 (autor, 29/11): o Naruto paga com as 8 categorias do NARUTO RPG §55-2, mais o atributo da base;
        sem elas, toda recompensa que não é atributo recusava com REWARD_CATEGORY. O peso é o do MT (step 0)."""
        from engine.sm_rules import reward_catalog
        rule = self.u.rules("rewards")
        eight = {"tecnica", "artefato", "contrato", "corpo", "tutor", "acesso", "bencao_melhoria", "poder_politico"}
        self.assertEqual(set(reward_catalog(rule)), eight | {"atributo"})
        self.assertEqual(rule["weight"]["step"], 0)
        self.assertEqual(set(rule["weight"]["by_rank"]), set(self.u.guild_ranks))

    def test_naruto_writes_no_line_in_the_mt(self):
        """Trava 1 do goal: a física do Naruto nunca entra no MT nem na base."""
        words = ("chakra", "jutsu", "shinobi", "hokage", "tenketsu")
        for d in (REPO / "universes" / "mushoku_tensei" / "rules", REPO / "universes" / "_base" / "rules"):
            for f in d.glob("*.json"):
                text = f.read_text(encoding="utf-8").lower()
                self.assertEqual([w for w in words if re.search(rf"\b{w}\b", text)], [], f)


class InstitutionsTest(unittest.TestCase):
    def test_org_anchors_of_the_naruto_ruler(self):
        """T-033: as âncoras da régua de lá saem da conta (world/dados/regua-organizacao.json): um time genin com o sensei
        quase chega a 2 de força; o distrito concedido dos Uchiha fica acima do complexo próprio dos Hyūga."""
        from engine.domain import org_qualities
        rule = Universe("naruto", REPO / "universes").rules("domain")["organization_qualities"]
        team = org_qualities(rule, {"forca": {"genin": 3, "jonin": 1}})["forca"]
        self.assertEqual((team["score"], team["note"]), (7, 1))
        uchiha = org_qualities(rule, {"patrimonio": [{"tipo": "distrito", "posse": "concedida"}]})["patrimonio"]["note"]
        hyuga = org_qualities(rule, {"patrimonio": [{"tipo": "sede", "posse": "propria"}]})["patrimonio"]["note"]
        self.assertGreater(uchiha, hyuga)

    def test_queue_is_ordered_and_dated_by_year_only(self):
        """T-001: a fila tem ano e ordem; o dia sai do interval no tick (leva 329), nunca de um day fixo no cânone."""
        recs = sorted((r for r in Universe("naruto", REPO / "universes").canon().values() if r.get("type") == "queue_event"),
                      key=lambda r: r["order"])
        self.assertEqual([r["year"] for r in recs], sorted(r["year"] for r in recs))
        self.assertFalse(any("day" in r for r in recs))


class CanonTest(unittest.TestCase):
    def setUp(self):
        self.u = Universe("naruto", REPO / "universes")

    def test_lint(self):
        rep = canon_mod.lint(self.u)
        self.assertTrue(rep.ok, rep.errors[:3])

    def test_twenty_table_questions_find_the_record(self):
        for q in ("Kakashi", "Rasengan", "Konoha", "Akatsuki", "Chidori", "Kurama", "Suna", "Exame Chūnin", "Livro Bingo",
                  "Raiz", "Sannin", "Itachi", "Gōkakyū", "Kirigakure", "Byakugan", "Uzumaki", "Jiraiya", "Kage Bunshin",
                  "Oito Portões", "Daimyō"):
            self.assertTrue(canon_mod.search(self.u, q), q)

    def test_the_character_changes_with_the_era(self):
        """T-109 e T-118: uma ficha por databook; a era da data da campanha."""
        rec = self.u.canon_get("char_hyuuga_neji")
        ages = {canon_mod.era_of(rec, y).get("idade") for y in (0, 3)}
        self.assertEqual(len(ages), 2, ages)


class NarutoSheetCase(SandboxCase):
    """A mesa 'sonda' do Naruto com o Shin (CHAKRA 14, FOR 11, VEL 13; katon C, goken D; reserva média)."""

    with_campaign = False

    def setUp(self):
        super().setUp()
        new_campaign("sonda", universe="naruto", preset=None, pc="pc_shin")
        c = Campaign.open("sonda")
        sheet = {"id": "pc_shin", "kind": "pc", "status": "alive",
                 "profile": {"name": "Shin", "race": "race_humano", "sex": "m", "birth": {"year": -18, "season": "primavera", "day": 1},
                             "physically_adult": True, "origin": "native", "appearance": "x", "personality": "", "voice": "",
                             "background": ""},
                 "stats": {"attributes": {"CHAKRA": 14, "INT": 12, "FOR": 11, "VEL": 13, "VONT": 12, "CAR": 10},
                           "hp": {"current": 111, "max": 111}, "mana": {"current": 120, "max": 120, "category": "media", "control": "bom"},
                           "ac": 24, "physical_milestones": 0},
                 "abilities": {"disciplines": {"katon": "C"}, "silent_casting": [], "sword": {"school": "goken", "rank": "D"},
                               "touki": None, "techniques": [], "traits": [], "languages": ["lingua_comum"]},
                 "training": {}, "inventory": {"carried": [], "equipped": {}}, "money": {"copper": 50000}, "location": None,
                 "conditions": [], "injuries": [], "titles": [], "guild": {"rank": "C", "completed": {}, "consecutive": 0}, "faction_ids": []}
        (c.root / "entities" / "characters").mkdir(parents=True, exist_ok=True)
        (c.root / "entities" / "characters" / "pc_shin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")


class NarutoMoneyLabelTest(NarutoSheetCase):
    def test_money_speaks_ryo_and_the_mt_keeps_cobres(self):
        """DEM-20261129-04 (autor, 29/11): o engine dizia 'cobres' em 16 mensagens e no fato da ordem delegada; no Naruto, que
        conta em ryō, o rótulo vem de rules/economy.json#unit_label. O MT segue dizendo cobres."""
        from engine.memory import recap, recap_text
        self.assertIn("50000 ryō", recap_text(recap(self.c)))
        self.assertNotIn("cobres", recap_text(recap(self.c)))
        self.assertEqual(Universe("mushoku_tensei", REPO / "universes").money_label, "cobres")


class NarutoTableTest(NarutoSheetCase):
    """Uma mesa do Naruto: atributo cru + domínio, cast com controle, validate sem erro."""

    def test_check_cast_validate(self):
        res = checks.run_check(self.c, "pc_shin", "CHAKRA", "mundo:B", rank_of="katon", purpose="teste")
        self.assertIn("CHAKRA 1d20+16", res["line"])  # 14 cru + 2 do Proficiente (C)
        cast = magic.plan_cast(self.c, "pc_shin", "katon", "C")
        self.assertEqual(cast["cast"]["cost"], 18)  # C 12 × controle bom 1,5
        self.assertIn("chakra", cast["line"])
        self.assertIn("selos", cast["line"])
        self.assertEqual(validate_campaign(self.c).errors, [])

    def test_the_ac_follows_speed_and_taijutsu(self):
        """Leva 287 (autor 05/12, depois do DEV-20261205-SL-52, 'Igual ao SL'): a CA do Naruto é 10 + VEL + o taijutsu + escola,
        e os dois sobem no treino; a CA abaixo da conta recusa (AC_DERIVED), com o valor."""
        path = self.c.root / "entities" / "characters" / "pc_shin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["stats"]["attributes"]["VEL"] = 16
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        rep = validate_campaign(Campaign.open("sonda"))
        self.assertIn("AC_DERIVED", rep.codes())
        self.assertIn(f"CA {sheet['stats']['ac']} < {sheet['stats']['ac'] + 3}", str(rep.errors))

    def test_a_cast_turn_applies(self):
        """A sandbox achou quatro acessos do engine a máquinas que só o MT tem (herança, dádiva do patrono, poderes de fora) e a
        mensagem da linha 💧 dizendo mana: o turno de jutsu numa mesa do Naruto aplica, e a linha é do chakra."""
        from engine.apply import ValidationFailed, apply_turn
        tid = self.propose(self.c, player_input="Shin solta o Gōkakyū no tronco",
                           scene={"location": None, "time_label": "manhã", "present": ["pc_shin"], "situation": "campo"},
                           mentions=["pc_shin"], menu={"options": ["a", "b", "c"], "free": "4. Outra ação (descreva)"})
        rec = magic.cast_on_turn(self.c, tid, "pc_shin", "katon", "C", forma="Gōkakyū no Jutsu", nome="Katon: Gōkakyū no Jutsu!")
        turn = self.c.load_copy(f"turns/{tid}.json")
        turn["narrative"] = f"Tigre, Serpente, Carneiro.\n\n{rec['line']}\n\n— Katon: Gōkakyū no Jutsu! — e o fogo engole o tronco."
        self.c.write_now(f"turns/{tid}.json", turn)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(Campaign.open("sonda"), tid)
        self.assertIn("💧 chakra 120 → 102", " ".join(e["message"] for e in ctx.exception.report.errors))
        turn["narrative"] += "\n\n💧 chakra 120 → 102"
        self.c.write_now(f"turns/{tid}.json", turn)
        apply_turn(Campaign.open("sonda"), tid)
        self.assertEqual(Campaign.open("sonda").character("pc_shin")["stats"]["mana"]["current"], 102)


class NarutoScaleTest(NarutoSheetCase):
    """A escala calibrada no bench (P-03 + P-01, decisão do autor de 2026-11-29): ~6 golpes limpos no mesmo rank, PV = FOR +
    bônus da reserva com piso do rank, dano pela escada do rank sem o atributo cru, CA = 10 + VEL + domínio, ameaça simétrica."""

    def foe(self, rank="C"):
        u = self.c.universe
        sheet = {"id": "npc_bandido", "kind": "npc", "status": "alive",
                 "profile": {"name": "Bandido", "species": "humano", "sex": "m", "appearance": "x"},
                 "monster": {"species": "humano", "guild_rank": rank},
                 "stats": {"hp": {"current": u.rules("checks")["threat_dc"][rank]["hp"][0],
                                  "max": u.rules("checks")["threat_dc"][rank]["hp"][0]},
                           "ac": u.rules("combat")["monster_by_rank"][rank]["ac"]},
                 "location": None, "conditions": [], "injuries": []}
        (self.c.root / "entities" / "characters" / "npc_bandido.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")

    def test_hp_is_for_plus_reserve_with_the_rank_floor(self):
        from engine.validate import hp_max
        sheet = self.c.character("pc_shin")
        self.assertEqual(max(*hp_max(self.c, sheet)[:2]), 11 + 100)  # FOR 11 + média 100 (attributes.json#derived.hp_max.calc)
        sheet["stats"]["mana"]["category"], sheet["stats"]["attributes"]["FOR"] = "biju", 20
        self.assertEqual(hp_max(self.c, sheet)[0], 600)  # o teto: Bijū 580 + FOR 20
        sheet["stats"]["mana"]["category"], sheet["abilities"]["disciplines"] = "civil", {"katon": "A"}
        self.assertEqual(hp_max(self.c, sheet)[1], 215)  # Gai, Lee: a reserva modesta não derruba o piso do rank A

    def test_ac_counts_the_taijutsu_domain(self):
        from engine import rules as R
        sheet = self.c.character("pc_shin")
        _, smech = R.school_mechanics(self.c.universe, sheet)
        sheet["stats"]["ac"] = 10 + 13 + 1 + int(smech.get("ac", 0) or 0)  # VEL 13 + Competente (D) +1 + escola
        (self.c.root / "entities" / "characters" / "pc_shin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        codes = [w["code"] for w in validate_campaign(Campaign.open("sonda")).warnings]
        self.assertNotIn("AC_UNSOURCED", codes)

    def test_the_threat_is_symmetric(self):
        u = self.c.universe
        for rank, row in u.rules("combat")["monster_by_rank"].items():
            if rank in ("source", "note"):
                continue
            dc = u.rules("checks")["threat_dc"][rank]["standard"]
            self.assertEqual((row["attack"], row["ac"]), (dc - 10, dc), rank)  # d20 + eixo × 10 + eixo (NSM §57-3)
            self.assertEqual(row["damage"], u.rules("ranks")["spell_damage"][rank], rank)

    def test_jutsu_damage_is_the_rank_dice_without_the_raw_attribute(self):
        from engine.combat import run_spell_attack
        self.foe("C")
        tid = self.propose(self.c, player_input="Shin solta o Gōkakyū no bandido",
                           scene={"location": None, "time_label": "manhã", "present": ["pc_shin", "npc_bandido"], "situation": "campo"},
                           mentions=["pc_shin"], menu={"options": ["a", "b", "c"], "free": "4. Outra ação (descreva)"})
        rec = magic.cast_on_turn(self.c, tid, "pc_shin", "katon", "C", forma="Gōkakyū no Jutsu", nome="Katon: Gōkakyū no Jutsu!")
        out = run_spell_attack(Campaign.open("sonda"), "pc_shin", "npc_bandido", rec["cast"]["id"], turn=tid, rng=lambda s: s // 2)
        self.assertEqual(out["damage"], 6)  # C 2d6 (3 + 3), sem o INT 12 cru: era 4d8 + 12 = 28

    def test_taijutsu_strikes_with_the_rank_ladder(self):
        from engine.combat import run_attack
        self.foe("C")
        out = run_attack(Campaign.open("sonda"), "pc_shin", "npc_bandido", weapon="desarmado", rng=lambda s: s // 2)
        self.assertEqual(out["damage"], 4)  # goken D: 1d6 (3) + escola +1, sem a FOR 11 crua (o Naruto não tinha weapon_damage: quebrava)


class WorldsDoNotCrossTest(unittest.TestCase):
    def test_mt_pointer_resolves_in_the_mt(self):
        """O ponteiro de uma recusa do MT (rules/checks.json#forms) achava o bloco parcial do Naruto: o mundo lia o outro."""
        f, (path, node) = lookup.resolve("rules/checks.json", "forms")
        self.assertIn("rule", node)
        self.assertEqual(f.parent.parent.name, "_base")
        f, (path, node) = lookup.resolve("rules/checks.json", "forms", uid="naruto")
        self.assertEqual(node["mundo_why_from_band"], 6)  # o do Naruto, sobre a base
        self.assertIn("rule", node)


class NarutoTravelTest(NarutoSheetCase):
    """DEM-20261130-01: o rules/travel.json do Naruto guarda as rotas como lista com km (sem dias) e o pc_speed como texto
    para o Mestre; o travel quebrava (AttributeError no .get da lista, KeyError no from_multiplier). A rota sem dias não é
    rota do engine (pede --days) e o pc_speed sem os números é só texto; nenhum número do Naruto muda."""

    def test_travel_asks_days_and_moves_with_them(self):
        from engine import turns as T
        from engine.errors import EngineError
        c = self.c
        for lid, kind, parent in (("loc_pais_do_fogo", "pais", None), ("loc_konoha", "vila", "loc_pais_do_fogo"),
                                  ("loc_suna", "vila", "loc_pais_do_fogo")):
            (c.root / "world" / "locations" / f"{lid}.json").write_text(json.dumps(
                {"id": lid, "name": lid, "kind": kind, "parent": parent, "fauna_band": None}), encoding="utf-8")
        sheet = json.loads((c.root / "entities" / "characters" / "pc_shin.json").read_text(encoding="utf-8"))
        sheet["location"] = "loc_konoha"
        (c.root / "entities" / "characters" / "pc_shin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        c = Campaign.open("sonda")
        tid, _ = T.new_turn(c, "Shin vai a Suna", "travel.journey")
        with self.assertRaises(EngineError) as ctx:
            T.add_pieces(Campaign.open("sonda"), ["travel loc_suna"])
        self.assertEqual(ctx.exception.code, "BAD_PIECE")
        self.assertIn("--days", ctx.exception.message)
        T.add_pieces(Campaign.open("sonda"), ["travel loc_suna --days 3"])
        t = Campaign.open("sonda").load(f"turns/{tid}.json")
        self.assertEqual(t["time"]["advance_minutes"], 3 * 1440)
        from engine.world import rumor_reach  # o rumor nascido numa vila lia a mesma tabela como dicionário
        self.assertTrue(rumor_reach(Campaign.open("sonda"), "loc_konoha", Campaign.open("sonda").today()))


if __name__ == "__main__":
    unittest.main()


class NarutoDailyTrainingTest(NarutoSheetCase):
    """P-08 (decisão do autor de 2026-11-29): cada dia de treino rola o teste da arte; sucesso = menor; margem 10+ ou 20
    natural = médio na hora; 3 sucessos = médio; o menor sobe atributo até 15, o médio até 20 com a fonte, ou o domínio até C."""

    PCF = "entities/characters/pc_shin.json"

    def train(self, *dice):
        import itertools
        from engine.apply import apply_turn
        it = itertools.cycle(dice)
        tid = self.propose(self.c, intent={"type": "training.art"})
        res = checks.run_train(Campaign.open("sonda"), "pc_shin", "katon", len(dice), turn=tid, rng=lambda s: next(it))
        apply_turn(Campaign.open("sonda"), tid)
        return res

    def spend(self, path, value, reason, counter, op_name="inc"):
        from support import op
        return {"state_changes": [op("rules", op_name, self.PCF, path, value, reason=reason),
                                  op("rules", "inc", self.PCF, f"training.katon.clock.{counter}", -1)]}

    def test_a_day_of_training_and_its_ceilings(self):
        sheet = self.c.load_copy(self.PCF)
        sheet["abilities"]["disciplines"]["katon"] = "D"  # INT 12 + D 1 = 13 contra CD 20
        self.c.write_now(self.PCF, sheet)
        res = self.train(6, 7, 17)  # 19 falha; 20 sucesso; 30 sucesso e médio na hora
        self.assertIn("cada dia +13 vs CD 20", res["line"])
        self.assertEqual({k: res["clock"][k] for k in ("progress", "marcos", "pendentes", "medios")},
                         {"progress": 2, "marcos": 2, "pendentes": 2, "medios": 1})
        self.c = Campaign.open("sonda")
        self.play(self.c, **self.spend("stats.attributes.CHAKRA", 1, "treino:katon", "pendentes"))  # 14 → 15
        self.assert_refused("TRAINING_CEILING", self.c, **self.spend("stats.attributes.CHAKRA", 1, "treino:katon", "pendentes"))
        self.assert_refused("TRAINING_CEILING", self.c, **self.spend("stats.attributes.CHAKRA", 1, "treino_medio:katon", "medios"))
        self.play(self.c, **self.spend("abilities.disciplines.katon", "C", "treino_medio:katon", "medios", "set"))
        self.train(20, 20)  # dois médios na hora e o 3º sucesso somado fecha outro
        self.c = Campaign.open("sonda")
        self.assert_refused("TRAINING_CEILING", self.c, **self.spend("abilities.disciplines.katon", "B", "treino_medio:katon", "medios", "set"))
        self.play(self.c, **self.spend("stats.attributes.CHAKRA", 1, "treino_medio:katon:tutor:o jōnin do clã", "medios"))
        self.assertEqual(Campaign.open("sonda").character("pc_shin")["stats"]["attributes"]["CHAKRA"], 16)


class KonohaEntryTest(SandboxCase):
    """Leva 329 (auditoria de raso para a campanha de Konoha, PC no lugar do Naruto): sem preset do Naruto, o engine new
    usava o do MT (PRESET_NOT_FOUND) ou nascia no ano 450 do _template, com a fila inteira vencida e o mundo vazio."""

    with_campaign = False

    def test_konoha_is_born_in_the_year_zero_with_its_world(self):
        new_campaign("konoha", universe="naruto", pc="pc_shin")
        c = Campaign.open("konoha")
        self.assertEqual((c.meta["preset"], c.clock["year"]), ("konoha_formacao_dos_times", 0))
        self.assertTrue({"fac_akatsuki", "fac_otogakure", "fac_raiz", "fac_sunagakure"} <= set(c.factions()))
        self.assertIsNotNone(c.location("loc_konoha"))
        self.assertEqual([e for e in validate_campaign(c).errors], [])

    def test_the_queue_gives_the_day_and_the_naruto_events_are_the_pcs(self):
        from engine.world import canon_queue_due
        new_campaign("konoha", universe="naruto", pc="pc_shin")
        meta = self.root / "campaigns" / "konoha" / "campaign.json"
        data = json.loads(meta.read_text(encoding="utf-8"))
        data["config"]["pc_no_lugar_de"] = "char_uzumaki_naruto"
        meta.write_text(json.dumps(data), encoding="utf-8")
        c = Campaign.open("konoha")
        line = canon_queue_due(c, c.today())[0]
        self.assertIn(f"no dia {c.today()}", line)
        self.assertIn("é evento do PC", line)
        self.assertNotIn("chega como notícia", line)
