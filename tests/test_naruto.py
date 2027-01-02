"""O universo Naruto roda no engine daqui (Demiurgus, leva C): a física transposta, o cânone com fonte e a separação
dos mundos.

Provas do plano (dev/demiurgus/naruto/triagem.json#plano, leva C): o método do bench_chakra de lá passa na tabela
transposta (média > 7,5); o canon search de 20 perguntas de mesa acha o registro; a ficha da era (T-109); check, cast e
validate numa mesa do Naruto; e o ponteiro de regra de uma mesa do MT nunca resolve no bloco do Naruto.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import unittest

from support import REPO, SandboxCase, create

from engine import canon as canon_mod
from engine import checks, lookup, magic
from engine.errors import EngineError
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

    def test_body_endures_with_vitality_and_the_spirit_takes_the_torture(self):
        """P-14 (autor, 2026-12-30, os seis atributos base): o corpo que aguenta é a VIT, a energia física (NSM §5), como o
        PV; a dor e a tortura são do Espírito (a Vontade do NSM §32-2); a Intuição segue a Percepção, os dois no ESP, a
        Sabedoria do D&D. Antes (P-10) o corpo era a FOR e a Intuição a INT."""
        skills = self.u.rules("checks")["skills"]
        self.assertEqual((skills["resistencia"]["attribute"], self.u.attribute("VIT")), ("VIT", "VIT"))
        self.assertIn("tortura", skills["vontade"]["verbs"])
        self.assertEqual({skills[k]["attribute"] for k in ("intuicao", "percepcao", "percepcao_corpo", "vontade")}, {"ESP"})
        self.assertEqual((self.u.attribute("CHAKRA"), self.u.attribute("VONT"), self.u.attribute("VEL")), ("ESP", "ESP", "AGI"))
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
    """A mesa 'sonda' do Naruto com o Shin (ESP 14, FOR 11, AGI 13; katon C, goken D; reserva média)."""

    with_campaign = False

    def setUp(self):
        super().setUp()
        new_campaign("sonda", universe="naruto", preset=None, pc="pc_shin")
        c = Campaign.open("sonda")
        sheet = {"id": "pc_shin", "kind": "pc", "status": "alive",
                 "profile": {"name": "Shin", "race": "race_humano", "sex": "m", "birth": {"year": -18, "season": "primavera", "day": 1},
                             "physically_adult": True, "origin": "native", "appearance": "x", "personality": "", "voice": "",
                             "background": ""},
                 "stats": {"attributes": {"FOR": 11, "AGI": 13, "VIT": 11, "INT": 12, "ESP": 14, "CAR": 10},
                           "hp": {"current": 111, "max": 111}, "mana": {"current": 120, "max": 120, "category": "media", "control": "bom"},
                           "ac": 24, "physical_milestones": 0},
                 "abilities": {"disciplines": {"katon": "C"}, "affinity": ["katon"], "silent_casting": [], "sword": {"school": "goken", "rank": "D"},
                               "touki": None, "techniques": [], "traits": [], "languages": ["lingua_comum"]},
                 "training": {}, "inventory": {"carried": [], "equipped": {}}, "money": {"copper": 50000}, "location": None,
                 "conditions": [], "injuries": [], "titles": [], "guild": {"rank": "C", "completed": {}, "consecutive": 0}, "faction_ids": []}
        (c.root / "entities" / "characters").mkdir(parents=True, exist_ok=True)
        (c.root / "entities" / "characters" / "pc_shin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")


class NarutoClockCanonTest(NarutoSheetCase):
    """Achado shaka T000003 (visto no T000090): o Mestre criou o fio da Raiz fechando num convite, e o card do cânone diz
    ameaça para o PC com vínculos; o turn add mostra o 📚 da reação de quem o relógio liga, na hora de escrever o destino."""

    def test_the_clock_destiny_shows_how_the_card_reacts_to_the_pc(self):
        from engine.turns import clock_canon_lines
        fdir = self.c.root / "entities" / "factions"
        fdir.mkdir(parents=True, exist_ok=True)
        (fdir / "fac_raiz.json").write_text(json.dumps({"id": "fac_raiz", "name": "Raiz", "canon_ref": "org_raiz_ne_a_organizacao_de_danzo",
                                                        "clocks": []}), encoding="utf-8")
        (fdir / "fac_sem.json").write_text(json.dumps({"id": "fac_sem", "name": "Sem card", "clocks": []}), encoding="utf-8")
        c = Campaign.open("sonda")
        thread = {"id": "thread_olho", "title": "O olho da Raiz", "status": "active", "related": ["fac_raiz", "fac_sem"],
                  "on_complete": "a Raiz chama o PC para uma conversa"}
        lines = clock_canon_lines(c, {"state_changes": [{"op": "append", "file": "threads.json", "path": "threads", "value": thread}]})
        self.assertEqual(len(lines), 1)
        self.assertIn("AMEAÇA", lines[0])
        self.assertIn("«a Raiz chama o PC para uma conversa»", lines[0])
        clock = [{"op": "set", "file": "entities/factions/fac_raiz.json", "path": "clocks[id=clk_x].on_complete", "value": "o dossiê"}]
        self.assertIn("«o dossiê»", clock_canon_lines(c, {"state_changes": clock})[0])
        self.assertEqual(clock_canon_lines(c, {"state_changes": [{"op": "set", "file": "threads.json", "path": "threads[id=x].hook",
                                                                  "value": "y"}]}), [])
        from engine.world import compute_tick
        day = c.today()
        (c.root / "threads.json").write_text(json.dumps({"threads": [dict(thread, clock={"segments": 1, "filled": 0, "cadence_days": 1,
                                                                                          "next_tick_day": day + 1})]}), encoding="utf-8")
        c = Campaign.open("sonda")
        done = [p for p in compute_tick(c, day, day + 1, {"minute": 0})["pending"] if p.startswith("Fio thread_olho completou")]
        c.discard()
        self.assertIn("📚 Raiz reage ao PC (org_raiz_ne_a_organizacao_de_danzo): Um PC forte", done[0])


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
        res = checks.run_check(self.c, "pc_shin", "ESP", "mundo:B", rank_of="katon", purpose="teste")
        self.assertIn("ESP 1d20+16", res["line"])  # 14 cru + 2 do Proficiente (C)
        cast = magic.plan_cast(self.c, "pc_shin", "katon", "C")
        self.assertEqual(cast["cast"]["cost"], 14)  # C 12 × controle bom 1,5 × afinidade 0,75 = 13,5 → 14
        self.assertIn("chakra", cast["line"])
        self.assertIn("selos", cast["line"])
        self.assertEqual(validate_campaign(self.c).errors, [])

    def test_the_birth_nature_and_the_place_weigh_on_the_cost(self):
        """Leva 331 (N2b; NARUTO RPG §12 e 12-3, que o cast não aplicava): na afinidade o jutsu custa ×0,75, fora dela ×1,25,
        e o ambiente favorável ou hostil multiplica de novo; ficha sem a natureza de nascença recusa (AFFINITY_MISSING)."""
        from engine.errors import EngineError
        self.assertEqual(magic.plan_cast(self.c, "pc_shin", "katon", "C", ambiente="favoravel")["cast"]["cost"], 11)  # 18 × 0,75 × 0,75
        path = self.c.root / "entities" / "characters" / "pc_shin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["abilities"]["affinity"] = ["suiton"]
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(magic.plan_cast(Campaign.open("sonda"), "pc_shin", "katon", "C")["cast"]["cost"], 23)  # 18 × 1,25 = 22,5
        del sheet["abilities"]["affinity"]
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(Campaign.open("sonda"), "pc_shin", "katon", "C")
        self.assertEqual(ctx.exception.code, "AFFINITY_MISSING")

    def test_the_ac_follows_speed_and_taijutsu(self):
        """Leva 287 (autor 05/12, depois do DEV-20261205-SL-52, 'Igual ao SL'): a CA do Naruto é 10 + AGI + o taijutsu + escola,
        e os dois sobem no treino; a CA abaixo da conta recusa (AC_DERIVED), com o valor."""
        path = self.c.root / "entities" / "characters" / "pc_shin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["stats"]["attributes"]["AGI"] = 16
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        rep = validate_campaign(Campaign.open("sonda"))
        self.assertIn("AC_DERIVED", rep.codes())
        self.assertIn(f"CA {sheet['stats']['ac']} < {sheet['stats']['ac'] + 3}", str(rep.errors))

    def test_the_dispelled_clone_gives_back_its_chakra_and_the_narrated_dispel_is_warned(self):
        """Leva 375 (autor, 2026-12-31, 'Sim, os três'; shaka T000035): o Kage Bunshin desfeito só na prosa ficava na ficha e os
        6987 de chakra dele não voltavam. Pela obra a sobra volta (cap. 433): a condição com share devolve chakra_each × os
        desfeitos, até o teto, sem o Mestre fazer a conta; desfazer na ação sem tirar a condição avisa CONDITION_NARRATED_END."""
        from engine.apply import apply_turn
        rel = self.c.character_path("pc_shin")
        sheet = self.c.load_copy(rel)
        sheet["stats"]["mana"]["current"] = 40
        sheet["conditions"] = [{"id": "clones", "count": 2, "chakra_each": 40, "source": "jutsu_kage_bunshin_no_jutsu"}]
        self.c.write_now(rel, sheet)
        scene = {"location": None, "time_label": "manhã", "present": ["pc_shin"], "situation": "campo"}
        menu = lambda n: {"options": [f"a{n}", f"b{n}", f"c{n}"], "free": "4. Outra ação (descreva)"}  # noqa: E731
        tid = self.propose(Campaign.open("sonda"), player_input="Shin desfaz um clone", scene=scene, mentions=["pc_shin"], menu=menu(1),
                           narrative="Pof. O clone vira fumaça.\n\n💧 chakra 40 → 80",
                           state_changes=[{"by": "gm", "op": "inc", "file": rel, "path": "conditions[id=clones].count", "value": -1}])
        res = apply_turn(Campaign.open("sonda"), tid)
        shin = Campaign.open("sonda").character("pc_shin")
        self.assertEqual(shin["stats"]["mana"]["current"], 80)
        self.assertIn("SHARE_RETURNED", [w["code"] for w in res["warnings"]])
        tid = self.propose(Campaign.open("sonda"), player_input="Desfazer o clone e voltar ao campo", scene=scene, mentions=["pc_shin"],
                           menu=menu(2), narrative="Shin fala com a Sakura.\n\n1. Desfazer o clone e deitar")
        res = apply_turn(Campaign.open("sonda"), tid)
        self.assertIn("CONDITION_NARRATED_END", [w["code"] for w in res["warnings"]])
        tid = self.propose(Campaign.open("sonda"), player_input="Shin desfaz o último clone", scene=scene, mentions=["pc_shin"], menu=menu(3),
                           narrative="Pof.\n\n💧 chakra 80 → 120",
                           state_changes=[{"by": "gm", "op": "remove", "file": rel, "path": "conditions[id=clones]"}])
        res = apply_turn(Campaign.open("sonda"), tid)
        shin = Campaign.open("sonda").character("pc_shin")
        self.assertEqual((shin["stats"]["mana"]["current"], shin["conditions"]), (120, []))  # 80 + 40, no teto 120
        self.assertNotIn("CONDITION_NARRATED_END", [w["code"] for w in res["warnings"]])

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
        self.assertIn("💧 chakra 120 → 106", " ".join(e["message"] for e in ctx.exception.report.errors))
        turn["narrative"] += "\n\n💧 chakra 120 → 106"
        self.c.write_now(f"turns/{tid}.json", turn)
        apply_turn(Campaign.open("sonda"), tid)
        self.assertEqual(Campaign.open("sonda").character("pc_shin")["stats"]["mana"]["current"], 106)


class NarutoScaleTest(NarutoSheetCase):
    """A escala calibrada no bench (P-03 + P-01, decisão do autor de 2026-11-29): ~6 golpes limpos no mesmo rank, PV = FOR +
    bônus da reserva com piso do rank, dano pela escada do rank sem o atributo cru, CA = 10 + AGI + domínio, ameaça simétrica."""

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
        self.assertEqual(max(*hp_max(self.c, sheet)[:2]), 11 + 100)  # VIT 11 + média 100 (attributes.json#derived.hp_max.calc)
        sheet["stats"]["mana"]["category"], sheet["stats"]["attributes"]["FOR"] = "biju", 20
        self.assertEqual(hp_max(self.c, sheet)[0], 591)  # P-14: o PV sai da VIT (11), não da FOR
        sheet["stats"]["attributes"]["VIT"] = 20
        self.assertEqual(hp_max(self.c, sheet)[0], 600)  # o teto: Bijū 580 + VIT 20
        sheet["stats"]["mana"]["category"], sheet["abilities"]["disciplines"] = "civil", {"katon": "A"}
        self.assertEqual(hp_max(self.c, sheet)[1], 215)  # Gai, Lee: a reserva modesta não derruba o piso do rank A

    def test_ac_counts_the_taijutsu_domain(self):
        from engine import rules as R
        sheet = self.c.character("pc_shin")
        _, smech = R.school_mechanics(self.c.universe, sheet)
        sheet["stats"]["ac"] = 10 + 13 + 1 + int(smech.get("ac", 0) or 0)  # AGI 13 + Competente (D) +1 + escola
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

    def test_a_walk_inside_the_village_is_hours(self):
        """Playtest da leva 366: do campo de treino ao Ichiraku o travel pedia --days (sem rota gravada); dentro da mesma vila
        a ida é a pé, em horas, e não grava rota. Duas vilas do mesmo país seguem pedindo --days (o teste acima)."""
        from engine import turns as T
        from engine.errors import EngineError
        c = self.c
        for lid, kind, parent in (("loc_konoha", "vila", None), ("loc_campo", "campo_de_treino", "loc_konoha"),
                                  ("loc_ichiraku", "restaurante", "loc_konoha")):
            (c.root / "world" / "locations" / f"{lid}.json").write_text(json.dumps(
                {"id": lid, "name": lid, "kind": kind, "parent": parent, "fauna_band": None}), encoding="utf-8")
        sheet = json.loads((c.root / "entities" / "characters" / "pc_shin.json").read_text(encoding="utf-8"))
        sheet["location"] = "loc_campo"
        (c.root / "entities" / "characters" / "pc_shin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        tid, _ = T.new_turn(Campaign.open("sonda"), "Shin vai almoçar", "social.comercio")
        with self.assertRaises(EngineError) as ctx:
            T.add_pieces(Campaign.open("sonda"), ["travel loc_ichiraku"])
        self.assertIn("--hours", ctx.exception.message)
        T.add_pieces(Campaign.open("sonda"), ["travel loc_ichiraku --hours 0.25"])
        t = Campaign.open("sonda").load(f"turns/{tid}.json")
        self.assertEqual(t["time"]["advance_minutes"], 15)
        self.assertFalse(any(o.get("path") == "routes" for o in t["state_changes"]))

    def test_a_refusal_points_inside_the_table_universe(self):
        """Playtest da leva 366: o 📚 do UNKNOWN_ITEM numa mesa do Naruto apontava universes/solo_leveling/…; e o preço sem
        item não dizia que a tabela tem lamen_barraca."""
        import subprocess
        import sys
        out = subprocess.run([sys.executable, "-m", "engine", "price", "lamen", "--campaign", "sonda", "--json"], capture_output=True,
                             text=True, cwd=REPO, env={**__import__("os").environ, "RPG_ROOT": str(self.c.root.parent.parent)})
        err = json.loads(out.stdout)["errors"][0]
        self.assertIn("lamen_barraca", err["message"])
        from engine import lookup
        wrong = {"code": "UNKNOWN_ITEM", "message": "lamen sem preço"}
        self.assertIn("solo_leveling", lookup.see_for(wrong))  # sem a mesa, qualquer universo (o 📚 de antes)
        self.assertNotIn("solo_leveling", lookup.see_for(wrong, "naruto"))


if __name__ == "__main__":
    unittest.main()


class NarutoDailyTrainingTest(NarutoSheetCase):
    """P-08 (decisão do autor de 2026-11-29): cada dia de treino rola o teste da arte; sucesso = menor; margem 10+ ou 20
    natural = médio na hora; 3 sucessos = médio; o menor sobe atributo até 15, o médio até 20 com a fonte, ou o domínio até C."""

    PCF = "entities/characters/pc_shin.json"

    def train(self, *dice, art="katon"):
        import itertools
        from engine.apply import apply_turn
        it = itertools.cycle(dice)
        tid = self.propose(self.c, intent={"type": "training.art"})
        res = checks.run_train(Campaign.open("sonda"), "pc_shin", art, len(dice), turn=tid, rng=lambda s: next(it))
        apply_turn(Campaign.open("sonda"), tid)
        return res

    def test_the_week_due_speaks_the_day_of_the_universe(self):
        """Leva 380 (shaka T000060): o TRAINING_WEEK_DUE dizia 'já soma semana' com 9 h, e o Mestre leu a semana de 20 h do MT;
        no Naruto 6 h de cena são 1 dia do relógio (#training_clock.hours_per_unit)."""
        from engine.validate import validate_campaign
        sheet = json.loads((self.c.root / self.PCF).read_text(encoding="utf-8"))
        sheet["training"] = {"katon": {"hours": 9}}
        (self.c.root / self.PCF).write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        due = [w["message"] for w in validate_campaign(Campaign.open("sonda")).warnings if w["code"] == "TRAINING_WEEK_DUE"]
        self.assertEqual(len(due), 1)
        self.assertIn("6 h, 1 dia do relógio (o --weeks conta dias)", due[0])

    def spend(self, path, value, reason, counter, op_name="inc", art="katon"):
        from support import op
        return {"state_changes": [op("rules", op_name, self.PCF, path, value, reason=reason),
                                  op("rules", "inc", self.PCF, f"training.{art}.clock.{counter}", -1)]}

    def test_a_jutsu_of_another_is_learned_by_the_table(self):
        """Leva 331 (N2b; TM-27 com a tabela X do autor, 26/12): o P-08 dava 'jutsu de rank baixo' por um sucesso e nada para
        os outros. Agora aprender o de outro é train --jutsu: sem tutor, a fonte e a desvantagem (B pede 10 sucessos); acima do
        teto, sem rank ou sem fonte, recusa; o jutsu entra só com o aprendizado completo."""
        import itertools
        from engine.errors import EngineError
        from support import op
        refusals = {"jutsu_amaterasu": ("NOT_TRAINABLE", {"fonte": "pergaminho"}), "jutsu_katon_daiendan": ("JUTSU_NO_SOURCE", {})}
        for jutsu, (code, kw) in refusals.items():
            tid = self.propose(self.c, intent={"type": "training.art"})
            with self.assertRaises(EngineError) as ctx:
                checks.run_learn(Campaign.open("sonda"), "pc_shin", "katon", 1, jutsu, turn=tid, **kw)
            self.assertEqual(ctx.exception.code, code)
        it = itertools.cycle([20])
        tid = self.propose(self.c, intent={"type": "training.art"})
        res = checks.run_learn(Campaign.open("sonda"), "pc_shin", "katon", 9, "Katon: Daiendan", turn=tid, fonte="pergaminho", rng=lambda s: next(it))
        self.assertIn("9/10 sucessos", res["line"])
        tech = {"name": "Katon: Daiendan", "canon_ref": "jutsu_katon_daiendan", "rank": "B", "source": "treino:katon"}
        turn = Campaign.open("sonda").load_copy(f"turns/{tid}.json")
        turn["state_changes"].append(op("rules", "append", self.PCF, "abilities.techniques", tech))
        Campaign.open("sonda").write_now(f"turns/{tid}.json", turn)
        from engine.apply import ValidationFailed, apply_turn
        with self.assertRaises(ValidationFailed) as bad:
            apply_turn(Campaign.open("sonda"), tid)
        self.assertIn("JUTSU_UNLEARNED", [e["code"] for e in bad.exception.report.errors])
        turn["state_changes"].pop()  # o dia segue: 9 de 10 gravados
        Campaign.open("sonda").write_now(f"turns/{tid}.json", turn)
        apply_turn(Campaign.open("sonda"), tid)
        tid = self.propose(Campaign.open("sonda"), intent={"type": "training.art"})
        res = checks.run_learn(Campaign.open("sonda"), "pc_shin", "katon", 1, "jutsu_katon_daiendan", turn=tid, fonte="pergaminho", rng=lambda s: next(it))
        self.assertIn("🎯 aprendido", res["line"])
        turn = Campaign.open("sonda").load_copy(f"turns/{tid}.json")
        turn["state_changes"].append(op("rules", "append", self.PCF, "abilities.techniques", tech))
        Campaign.open("sonda").write_now(f"turns/{tid}.json", turn)
        apply_turn(Campaign.open("sonda"), tid)
        self.assertIn("Katon: Daiendan", [t["name"] for t in Campaign.open("sonda").character("pc_shin")["abilities"]["techniques"]])

    def test_control_climbs_the_ladder_one_step_a_medium(self):
        """Leva 331 (N2b; NARUTO RPG §6, decisão do autor 26/12 'Degrau por treino diário'): train --art controle era BAD_ART
        e o controle da ficha mudava por set solto. Agora cada médio é um degrau (bom → ótimo na cascata), um só."""
        res = self.train(20, art="controle")  # 20 natural: médio na hora
        self.assertIn("o próximo degrau é cascata", res["line"])
        self.assertNotIn("marco pendente", res["line"])
        self.c = Campaign.open("sonda")
        self.assert_refused("CONTROL_BY_TRAINING", self.c, **self.spend("stats.mana.control", "perfeito", "treino_medio:controle", "medios", "set", art="controle"))
        self.assert_refused("CONTROL_BY_TRAINING", self.c, state_changes=[__import__("support").op("rules", "set", self.PCF, "stats.mana.control", "otimo", reason="treino")])
        self.play(self.c, **self.spend("stats.mana.control", "otimo", "treino_medio:controle", "medios", "set", art="controle"))
        self.assertEqual(Campaign.open("sonda").character("pc_shin")["stats"]["mana"]["control"], "otimo")

    def test_a_day_of_training_and_its_ceilings(self):
        sheet = self.c.load_copy(self.PCF)
        sheet["abilities"]["disciplines"]["katon"] = "D"  # INT 12 + D 1 = 13 contra CD 20
        self.c.write_now(self.PCF, sheet)
        res = self.train(6, 7, 17)  # 19 falha; 20 sucesso; 30 sucesso e médio na hora
        self.assertIn("cada dia +13 vs CD 20", res["line"])
        self.assertEqual({k: res["clock"][k] for k in ("progress", "marcos", "pendentes", "medios")},
                         {"progress": 2, "marcos": 2, "pendentes": 2, "medios": 1})
        self.c = Campaign.open("sonda")
        self.play(self.c, **self.spend("stats.attributes.ESP", 1, "treino:katon", "pendentes"))  # 14 → 15
        self.assert_refused("TRAINING_CEILING", self.c, **self.spend("stats.attributes.ESP", 1, "treino:katon", "pendentes"))
        self.assert_refused("TRAINING_CEILING", self.c, **self.spend("stats.attributes.ESP", 1, "treino_medio:katon", "medios"))
        self.play(self.c, **self.spend("abilities.disciplines.katon", "C", "treino_medio:katon", "medios", "set"))
        self.train(20, 20)  # dois médios na hora e o 3º sucesso somado fecha outro
        self.c = Campaign.open("sonda")
        self.assert_refused("TRAINING_CEILING", self.c, **self.spend("abilities.disciplines.katon", "B", "treino_medio:katon", "medios", "set"))
        self.play(self.c, **self.spend("stats.attributes.ESP", 1, "treino_medio:katon:tutor:o jōnin do clã", "medios"))
        self.assertEqual(Campaign.open("sonda").character("pc_shin")["stats"]["attributes"]["ESP"], 16)

    def test_the_fast_dial_trains_without_ceiling_up_to_ss(self):
        """O autor, 2026-12-27: forte_escala_rapido 'sem piso, de propósito, mas deve chegar ao SS' (pop-up: treino sem teto)."""
        meta = self.c.load_copy("campaign.json")
        meta["config"]["starting_power"] = "forte_escala_rapido"
        self.c.write_now("campaign.json", meta)
        sheet = self.c.load_copy(self.PCF)
        sheet["abilities"]["disciplines"]["katon"] = "S"
        self.c.write_now(self.PCF, sheet)
        res = self.train(20, 20)
        self.assertIn("sobe um degrau até SS", res["line"])
        self.c = Campaign.open("sonda")
        self.play(self.c, **self.spend("stats.attributes.ESP", 1, "treino:katon", "pendentes"))  # 14 → 15
        self.play(Campaign.open("sonda"), **self.spend("stats.attributes.ESP", 1, "treino:katon", "pendentes"))  # 16, sem fonte
        self.play(Campaign.open("sonda"), **self.spend("abilities.disciplines.katon", "SS", "treino_medio:katon", "medios", "set"))
        pc = Campaign.open("sonda").character("pc_shin")
        self.assertEqual((pc["stats"]["attributes"]["ESP"], pc["abilities"]["disciplines"]["katon"]), (16, "SS"))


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

    def test_the_table_compresses_the_canon_and_the_era_walks_with_the_queue(self):
        """Leva 350 (N3, o autor em 27/12: os 2,5 anos da obra são '1 mês e meio a 2 meses e meio' na mesa): o ano do
        cânone anda pela fila (rules/world.json#canon_time), então o evento do ano 3 vem no ano 0 do calendário pelo
        interval do anterior, e a era sobe em reta entre os agendados. Antes, a fila parava no ano do calendário."""
        from engine.world import canon_queue_due, canon_year
        new_campaign("konoha", universe="naruto", pc="pc_shin")
        ws = self.root / "campaigns" / "konoha" / "agent_state" / "world.json"
        data = json.loads(ws.read_text(encoding="utf-8"))
        data["scheduled"] = [{"id": f"SCH_{q}", "canon_queue": q, "day": d, "status": "done"} for q, d in
                             (("fila_01_formacao_dos_times_de_genin", 9), ("fila_02_pais_das_ondas", 39),
                              ("fila_03_exame_chunin_em_konoha", 109), ("fila_04_invasao_de_konoha", 144),
                              ("fila_05_tsunade_a_quinta_hokage", 185), ("fila_06_sasuke_deserta", 190))]
        ws.write_text(json.dumps(data), encoding="utf-8")
        c = Campaign.open("konoha")
        line = canon_queue_due(c, 200)[0]
        self.assertIn("fila_07_naruto_volta_a_akatsuki_comeca_a_coleta", line)
        self.assertIn("entre os dias 235 e 265", line)
        self.assertEqual(canon_year(c, 190), 0)
        data["scheduled"].append({"id": "SCH_7", "canon_queue": "fila_07_naruto_volta_a_akatsuki_comeca_a_coleta", "day": 250})
        ws.write_text(json.dumps(data), encoding="utf-8")
        c = Campaign.open("konoha")
        self.assertEqual((canon_year(c, 220), canon_year(c, 260)), (1.5, 3))
        self.assertLess(c.today(), int(c.universe.calendar()["days_per_year"]))  # tudo isto no ano 0 do calendário


class NarutoSkipTest(NarutoSheetCase):
    """Leva 351 (o autor em 27/12: 'temos que fazer o nosso Skip melhorar'): o skip de 900 dias de Konoha passava pelo Exame, pela
    invasão e pela deserção sem parar, a fila parada no 1º evento, e deixava 360 pendências iguais da designação do time."""

    def konoha(self):
        base = self.c.load_copy(self.c.character_path("pc_shin"))
        base["guild"]["rank"], base["location"] = "D", "loc_konoha"
        new_campaign("konoha", universe="naruto", pc="pc_shin")
        root = self.root / "campaigns" / "konoha"
        meta = json.loads((root / "campaign.json").read_text(encoding="utf-8"))
        meta["config"]["pc_no_lugar_de"] = "char_uzumaki_naruto"
        (root / "campaign.json").write_text(json.dumps(meta), encoding="utf-8")
        c = Campaign.open("konoha")
        c.write_now(c.character_path("pc_shin"), base)
        return c

    def played(self, c, *queue):
        ws = c.root / "agent_state" / "world.json"
        data = json.loads(ws.read_text(encoding="utf-8"))
        data["scheduled"] += [{"id": f"SCH_{q}", "canon_queue": q, "day": c.today(), "status": "done"} for q in queue]
        ws.write_text(json.dumps(data), encoding="utf-8")

    def test_the_skip_stops_at_the_pcs_canon_event_and_does_the_missions_in_a_block(self):
        from engine import turns as turns_mod
        c = self.konoha()
        self.played(c, "fila_01_formacao_dos_times_de_genin")
        money = c.character("pc_shin")["money"]["copper"]
        start = c.today()
        res = turns_mod.advance_time(Campaign.open("konoha"), 900 * 1440, kind="time.skip", note="o treino")
        c = Campaign.open("konoha")
        self.assertEqual((res["skip_stop"]["day"], c.today()), (start + 30, start + 30))  # a Onda: fila_01 + 30 dias
        row = next(x for x in c.load("agent_state/world.json")["scheduled"] if x.get("canon_queue") == "fila_02_pais_das_ondas")
        self.assertEqual((row["event"]["actors"], row["waits_pc"]), (["pc_shin"], True))
        tick = res["world_tick"]
        block = [ln for ln in tick["report"] if ln.startswith("🗂️ designação")]
        self.assertEqual(len(block), 1)
        self.assertFalse([p for p in tick["pending"] if "designação do time genin disparou" in p])
        n = int(re.search(r"(\d+) vezes", block[0])[1])
        self.assertGreaterEqual(n, 10)
        self.assertGreater(c.character("pc_shin")["money"]["copper"], money + 5000 * n - 1)
        self.assertEqual(len([ln for ln in tick["report"] if ln.startswith("⏰ Companhia Gatō")]), 1)  # 1→3/3, uma linha

    def test_turn_add_shows_what_the_skip_block_pays_before_the_prose(self):
        """Achados shaka T000082 e T000090: o skip resolvia as designações e pagava o PC só no apply, com a narração já
        escrita; o turn add mostra o 🌍 com o total, e o apply grava o mesmo número (o dado do ensaio no dice/log)."""
        from engine import turns as turns_mod
        c = self.konoha()
        self.played(c, "fila_01_formacao_dos_times_de_genin")
        money = c.character("pc_shin")["money"]["copper"]
        turns_mod.new_turn(Campaign.open("konoha"), "skip de dez dias", "time.skip")
        res = turns_mod.add_pieces(Campaign.open("konoha"), [f"set time.advance_minutes {10 * 1440}"])
        line = next(ln for ln in res["tick"] if "🗂️ designação" in ln)
        self.assertTrue(res["tick"][0].startswith("🌍 O apply vai gravar"))
        paid = int(re.search(r"pagamento somado (\d+)", line)[1])
        self.assertGreater(paid, 0)
        turns_mod.add_pieces(Campaign.open("konoha"), ["set narrative 'Dez dias de missões D pela vila.'"])
        c = Campaign.open("konoha")
        tid = turns_mod.next_turn_id(c)
        from engine.apply import apply_turn
        done = apply_turn(c, tid)
        self.assertIn(line.strip(), done["world_tick"]["report"])
        self.assertEqual(Campaign.open("konoha").character("pc_shin")["money"]["copper"], money + paid)

    def test_the_narrated_money_counts_what_the_skip_pays(self):
        """Achado shaka T000090: a prosa do skip fechou o dinheiro em 70772 → 100772 (a escolta) e o turno gravou 322.440, com
        as designações do tick; o «💰 a → b» confere com os ops e o tick, e a prosa do dinheiro do PC chega ao que ele fica."""
        from engine import turns as turns_mod
        from engine.apply import ValidationFailed, apply_turn
        c = self.konoha()
        self.played(c, "fila_01_formacao_dos_times_de_genin")
        money = c.character("pc_shin")["money"]["copper"]
        turns_mod.new_turn(Campaign.open("konoha"), "skip de dez dias", "time.skip")
        res = turns_mod.add_pieces(Campaign.open("konoha"), [f"set time.advance_minutes {10 * 1440}",
                                                             "op inc pc_shin money.copper 30000 --reason escolta"])
        paid = int(re.search(r"pagamento somado (\d+)", next(ln for ln in res["tick"] if "🗂️ designação" in ln))[1])
        tid = turns_mod.next_turn_id(Campaign.open("konoha"))
        for prose, ok in ((f"💰 ryō {money} → {money + 30000} (a escolta)", False),
                          (f"💰 ryō {money} → {money + 30000 + paid + 1}", False),
                          (f"💰 ryō {money} → {money + 30000} (a escolta) → e as missões D, {money + 30000} → {money + 30000 + paid}", True)):
            c = Campaign.open("konoha")
            turn = c.load_copy(f"turns/{tid}.json")
            turn["narrative"] = "Dez dias de missões D pela vila. " + prose
            c.write_now(f"turns/{tid}.json", turn)
            if ok:
                self.assertTrue(apply_turn(Campaign.open("konoha"), tid)["ok"])
                continue
            with self.assertRaises(ValidationFailed) as e:
                apply_turn(Campaign.open("konoha"), tid)
            self.assertIn("POOL_NARRATED", e.exception.report.codes(), prose)

    def test_the_queue_event_already_played_says_how_to_close_it(self):
        """Achado shaka T000090: a formação jogada no dia 9 seguia como '📜 ainda não está na agenda' e o agendado passado
        era recusado; a pendência diz o caminho (done com o evento), e o dia de hoje não o diz."""
        from engine.world import canon_queue_due
        c = self.konoha()
        self.assertNotIn("já passou", canon_queue_due(c, c.today())[0])
        root = c.root / "campaign.json"
        meta = json.loads(root.read_text(encoding="utf-8"))
        meta["start_day"] = c.today() - 5
        root.write_text(json.dumps(meta), encoding="utf-8")
        line = canon_queue_due(Campaign.open("konoha"), c.today())[0]
        self.assertIn("fila_01_formacao_dos_times_de_genin", line)
        self.assertIn("status done e fulfilled_by", line)

    def test_the_skip_refuses_to_pass_the_pcs_event_of_today(self):
        from engine import turns as turns_mod
        from engine.errors import EngineError
        c = self.konoha()
        with self.assertRaises(EngineError) as e:
            turns_mod.advance_time(c, 30 * 1440, kind="time.skip")
        self.assertEqual(e.exception.code, "SKIP_TODAY")

    def test_collapse_keeps_one_line_per_repeat(self):
        from engine.world import collapse_lines
        self.assertEqual(collapse_lines(["⏰ A: 'x' 1/3", "b", "⏰ A: 'x' 2/3", "b", "⏰ A: 'x' 3/3", "c"]),
                         ["⏰ A: 'x' 1→3/3", "b (×2)", "c"])


class NarutoToolsClonesExamTest(unittest.TestCase):
    """Leva 352 (N3; o autor em 27/12: 'Grupo com teto', 'Efeito, uso único', 'Exame da obra'): a ferramenta tinha preço e
    nenhum efeito, o Kage Bunshin só existia no treino e o Exame Chūnin era uma linha da promoção."""

    def setUp(self):
        self.u = Universe("naruto", REPO / "universes")

    def test_every_one_use_tool_says_what_it_does_and_the_price_shows_it(self):
        from engine.cli import main
        items = self.u.rules("economy")["items"]
        tools = [k for k, v in items.items() if v.get("category") == "ferramenta ninja" and k not in ("kunai", "pergaminho_selo_branco")]
        self.assertGreaterEqual(len(tools), 9)
        self.assertEqual([k for k in tools if not items[k].get("effect")], [])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["price", "papel_bomba", "--universe", "naruto"])
        self.assertIn("🧰 o efeito: explode", buf.getvalue())

    def test_the_clones_fight_with_a_cap_by_rank_and_the_exam_has_its_phases(self):
        cond = self.u.rules("combat")["conditions"]
        cap = cond["clones"]["attack_cap"]
        self.assertEqual([cap[r] for r in ("D", "C", "B", "A", "S")], sorted(cap[r] for r in ("D", "C", "B", "A", "S")))
        self.assertIn("envenenado", cond)
        exam = self.u.rules("guild")["chunin_exam"]
        self.assertEqual([p["id"] for p in exam["phases"]], ["escrita", "floresta_da_morte", "preliminares", "final"])
        self.assertEqual(next(p["days"] for p in exam["phases"] if p["id"] == "floresta_da_morte"), 5)


class NarutoBijuLadderTest(NarutoSheetCase):
    """Leva 352 (o autor em 27/12: 'você está fazendo essa regra colocando Naruto como régua', e o Killer B se transforma na
    Besta): a escada só tinha número na parceria; agora cada degrau tem número e preço, a parceria tem os dois caminhos, e a
    condição que traz mechanics soma no atributo (rules.powers), como o traço."""

    def test_the_cloak_counts_in_the_attribute_and_every_beast_has_its_body(self):
        from engine.rules import effective_attribute
        ch = self.c.character("pc_shin")
        base = effective_attribute(self.c.universe, ch, "AGI")[0]
        ch["conditions"] = [{"id": "manto_bijuu", "step": "vazamento", "caudas": 2, "mechanics": {"AGI": 4, "FOR": 4}}]
        self.assertEqual(effective_attribute(self.c.universe, ch, "AGI")[0], base + 4)
        steps = self.c.universe.rules("origins")["sealed_power"]["steps"]
        self.assertEqual(set(steps["parceria"]["paths"]), {"modo_de_chakra", "transformacao"})
        body = self.c.universe.rules("races")["races"]["race_biju"]["physicals_by_tails"]["FOR_VEL"]
        self.assertEqual([body[str(n)] for n in range(1, 10)], sorted(body[str(n)] for n in range(1, 10)))
        self.assertEqual((body["1"], body["9"]), (26, 30))


class NarutoEconomyGapsTest(unittest.TestCase):
    """Leva 353 (os furos da varredura, o autor em 27/12, pop-up: os quatro recomendados): o Naruto não tinha aluguel, escala de
    obra, preço por país nem investimento, e o engine respondia nada (aluguel_* UNKNOWN_ITEM, --escala sem obra)."""

    def test_rent_region_work_and_investment(self):
        from engine.rules import price
        u = Universe("naruto", REPO / "universes")
        self.assertEqual((price(u, "aluguel_quarto_de_um_comodo"), price(u, "aluguel_casa_modesta")), (5000, 10000))
        self.assertEqual(price(u, "agua_odre", ["pais_do_vento"]), 3 * price(u, "agua_odre"))
        self.assertIn("instant", u.rules("ranks")["work_scale"]["A"])
        self.assertEqual(u.rules("domain")["investment"]["comum"]["return_per_year"], 0.1)


class NarutoSweepTest(NarutoSheetCase):
    """Leva 354 (a varredura refeita; o autor em 27/12: 'Recusa acima de 20 sem fonte. NPC acima de 20 sem dizer o porque é inflar
    contra o PC'): o Naruto ganha o teto 20 cobrado, o capanga, a horda, o jogo da casa e o efeito do crítico."""

    def test_above_twenty_needs_the_why(self):
        from engine.errors import Report
        from engine.opt_in import check_levels
        ch = self.c.character("pc_shin")
        ch["stats"]["attributes"]["AGI"] = 22
        rep = Report()
        check_levels(self.c, ch, rep, "x")
        self.assertEqual([e["code"] for e in rep.errors], ["ATTRIBUTE_CEILING"])
        ch["stats"]["ceiling"] = {"max": 22, "why": "os Portões"}
        rep = Report()
        check_levels(self.c, ch, rep, "x")
        self.assertEqual(rep.errors, [])

    def test_the_engine_mechanics_are_on(self):
        u = self.c.universe
        self.assertTrue(u.rules("combat").get("minions") and u.rules("combat").get("troops"))
        self.assertEqual(u.rules("economy")["house_games"]["cho_han"]["win_pct"], 50)
        self.assertIn("how", u.rules("checks")["crit_effect"])


class NarutoSixAttributesMigrationTest(NarutoSheetCase):
    def test_the_old_sheet_is_refused_with_the_ops_that_migrate_it(self):
        """P-14 (2026-12-30): a ficha v3.0 (CHAKRA, INT, FOR, VEL, VONT, CAR) recusa com ATTR_RENAMED e as ops exatas:
        AGI = VEL, VIT = FOR (o PV não muda), ESP = máx(CHAKRA, VONT); depois delas a ficha valida."""
        path = self.c.root / "entities" / "characters" / "pc_shin.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["stats"]["attributes"] = {"CHAKRA": 14, "INT": 12, "FOR": 11, "VEL": 13, "VONT": 16, "CAR": 10}
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        rep = validate_campaign(Campaign.open("sonda"))
        msg = next(e["message"] for e in rep.errors if e["code"] == "ATTR_RENAMED")
        for op in ("stats.attributes.AGI 13", "stats.attributes.VIT 11", "stats.attributes.ESP 16", "op remove pc_shin stats.attributes.VONT"):
            self.assertIn(op, msg)
        self.assertNotIn("SCHEMA", [e["code"] for e in rep.errors if "atributo" in e["message"]])
        stats = {"attributes": {"CHAKRA": 30, "VEL": 22, "VONT": 26, "FOR": 11, "INT": 12, "CAR": 10},
                 "casual_feats": {"CHAKRA": ["c1", "c2", "c3"], "VEL": ["v1", "v2"], "VONT": ["w1", "w2"]},
                 "casual_feats_band": {"CHAKRA": "faixa c", "VEL": "faixa v", "VONT": "faixa w"}}
        moved = Campaign.open("sonda").universe.attr_migration(stats["attributes"], stats)  # os feitos casuais vão junto
        self.assertEqual((moved["feats"], moved["bands"]), ({"AGI": ["v1", "v2"], "ESP": ["c1", "c2", "w1"]},
                                                            {"AGI": "faixa v", "ESP": "faixa c"}))
        for run in (lambda: checks.run_check(Campaign.open("sonda"), "pc_shin", "AGI", "mundo:C", purpose="teste"),
                    lambda: checks.run_check(Campaign.open("sonda"), "pc_shin", None, "mundo:C", skill="percepcao", purpose="teste")):
            with self.assertRaises(EngineError) as ctx:  # o check recusa com as ops, nunca KeyError ('faça recusar a ficha velha')
                run()
            self.assertEqual(ctx.exception.code, "ATTR_RENAMED")
            self.assertIn("op set pc_shin stats.attributes.ESP 16", str(ctx.exception))
        sheet["stats"]["attributes"] = {"FOR": 11, "AGI": 13, "VIT": 11, "INT": 12, "ESP": 16, "CAR": 10}
        path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.assertNotIn("ATTR_RENAMED", validate_campaign(Campaign.open("sonda")).codes())


class NarutoCanonEraTest(NarutoSheetCase):
    def test_the_canon_npc_rises_to_the_next_era_and_only_the_pc_deviates(self):
        """Leva 331 (N2b; decisão do autor de 26/12, 'sobem aos poucos até a era'): o piso_atributos das 203 eras do
        databook não valia em lugar nenhum; o Sasuke de ficha ficava com o número do dia em que nasceu. Agora o tick o leva
        pela reta DB2 (ano 1) → DB3 (ano 3); a ficha com canon_era false (o PC o desviou) e a morta ficam."""
        from engine import turns as turns_mod
        base = self.c.load_copy(self.c.character_path("pc_shin"))
        new_campaign("konoha", universe="naruto", pc="pc_shin")
        c = Campaign.open("konoha")
        meta = c.load_copy("campaign.json")
        meta["config"]["canon_age"] = "avancada"  # a escolha da sessão zero (leva 356: o preset não a traz)
        c.write_now("campaign.json", meta)
        c = Campaign.open("konoha")
        c.write_now(c.character_path("pc_shin"), base)
        for cid, extra in (("npc_sasuke", {}), ("npc_sasuke_desviado", {"canon_era": False}), ("npc_sasuke_morto", {"status": "dead"})):
            ch = json.loads(json.dumps(base))
            ch.update({"id": cid, "kind": "npc", "canon_ref": "char_uchiha_sasuke", **extra})
            ch["profile"]["name"] = "Uchiha Sasuke"
            ch["stats"]["attributes"].update({"INT": 8, "FOR": 8, "AGI": 8})
            from engine.validate import ac_derived, hp_max
            ch["stats"]["hp"] = {"current": max(hp_max(c, ch)[:2]), "max": max(hp_max(c, ch)[:2])}
            ch["stats"]["ac"] = ac_derived(c.universe, ch)[0]
            c.write_now(c.character_path(cid), ch)
        days = 60  # o ano da obra anda pela fila (leva 350): 2/3 da reta do ano 0 ao 3, o ano 2, a meia reta de DB2 a DB3
        end = c.today() + days
        ws = c.root / "agent_state" / "world.json"
        data = json.loads(ws.read_text(encoding="utf-8"))
        data["scheduled"] = [{"id": "SCH_6", "canon_queue": "fila_06_sasuke_deserta", "day": end - 40, "status": "done"},
                             {"id": "SCH_7", "canon_queue": "fila_07_naruto_volta_a_akatsuki_comeca_a_coleta", "day": end + 20}]
        ws.write_text(json.dumps(data), encoding="utf-8")
        turns_mod.advance_time(Campaign.open("konoha"), 1440 * days)
        c = Campaign.open("konoha")
        self.assertEqual({k: c.character("npc_sasuke")["stats"]["attributes"][k] for k in ("INT", "FOR", "AGI")},
                         {"INT": 12, "FOR": 13, "AGI": 16})
        for cid in ("npc_sasuke_desviado", "npc_sasuke_morto"):
            self.assertEqual(c.character(cid)["stats"]["attributes"]["INT"], 8)


    def test_the_npc_routine_closes_in_the_tick(self):
        """Leva 331 (N2b; decisão do autor de 26/12): no Naruto o treino é por dia e a rotina só somava horas que nada lia;
        o NPC criado na mesa nunca subia. Agora cada dia fora de cena é um teste semeado, e o marco se gasta sozinho até o teto."""
        from engine import turns as turns_mod
        ch = self.c.load_copy(self.c.character_path("pc_shin"))
        ch.update({"id": "npc_rin", "kind": "npc", "training": {"katon": {"routine": 3}}})
        ch["profile"]["name"] = "Rin"
        self.c.write_now(self.c.character_path("npc_rin"), ch)
        turns_mod.advance_time(Campaign.open("sonda"), 1440 * 30)
        rin = Campaign.open("sonda").character("npc_rin")
        t = rin["training"]["katon"]
        self.assertNotIn("hours", t)
        self.assertEqual(rin["stats"]["attributes"]["INT"], 15)  # o atributo do treino (INT 12), até o teto do menor
        self.assertEqual(rin["abilities"]["disciplines"]["katon"], "C")  # o médio não passa do teto (C)
        self.assertEqual(t["routine_day"], Campaign.open("sonda").today() - 1)


    def test_the_genin_is_designated_every_two_or_three_days_and_the_promoted_is_not(self):
        """Leva 331 (N2b; decisão do autor de 26/12): sem ritmo, a missão do genin ou não vinha ou vinha a cada turno. Agora a
        designação volta a cada 2–3 dias enquanto o PC é D; o chūnin sai pela necessidade da vila, sem agendado."""
        from engine import turns as turns_mod
        turns_mod.advance_time(Campaign.open("sonda"), 1440 * 30)
        days = [s["day"] for s in Campaign.open("sonda").load("agent_state/world.json").get("scheduled", [])
                if s.get("recurring") == "designacao_genin"]
        self.assertEqual(days, [], "o Shin da sonda é C: chūnin, sem designação")
        ch = self.c.load_copy(self.c.character_path("pc_shin"))
        ch["guild"]["rank"] = "D"
        Campaign.open("sonda").write_now(self.c.character_path("pc_shin"), ch)
        turns_mod.advance_time(Campaign.open("sonda"), 1440 * 30)
        days = [s["day"] for s in Campaign.open("sonda").load("agent_state/world.json").get("scheduled", [])
                if s.get("recurring") == "designacao_genin"]
        self.assertTrue(10 <= len(days) <= 16, days)
        self.assertTrue(all(2 <= b - a <= 3 for a, b in zip(days, days[1:])), days)

    def test_a_universe_without_policies_inherits_the_project_conduct(self):
        """Leva 331 (N2b): o Naruto e o SL não tinham policies/, e o rules nunca achava a narração nem a conduta (o Mestre
        do Naruto não lia a altitude da cena). Agora universe.json#policies aponta as do projeto, e a própria vence."""
        docs = [str(p).replace("\\", "/") for p in lookup.rule_docs("naruto")]
        self.assertTrue(any(d.endswith("mushoku_tensei/policies/narration.md") for d in docs), docs[-6:])
        u = Universe("naruto", REPO / "universes")  # e o que a fonte tinha e o rules não achava: KI, dias fora, a 53-4
        seen = {x for s in u.rules("index")["situations"] for x in s["see"]}
        self.assertTrue({"rules/checks.json#killing_intent", "rules/narration.json#canon_figures"} <= seen)
        self.assertIn("duration", u.rules("guild")["quest_card"])
        # a missão de dois times (achado shaka T000007): a regra existe e o rules a acha
        self.assertIn("party", u.rules("guild")["quest_card"]["joint"]["rule"])
        self.assertIn("rules/guild.json#quest_card.joint", seen)


class NarutoPostIsNotPowerTest(NarutoSheetCase):
    """Leva 332 (o autor, 26/12: 'cuidado com o vínculo de Rank, com posto e com o personagem. Posso ter um personagem
    extremamente forte que se disfarça de fraco, ou então não tem interesse em rank'): o QUEST_RANK recusava toda missão
    acima do posto + 1, até a que a vila designa (o Time 7 genin na Onda, rank A). Agora o teto vale para o que o PC pede."""

    def test_the_village_designates_above_the_post_and_the_pc_asks_within_it(self):
        from support import create, op
        hokage = self.c.load_copy(self.c.character_path("pc_shin"))
        hokage.update({"id": "npc_hokage", "kind": "npc"})
        hokage["profile"]["name"] = "Hokage"
        self.c.write_now(self.c.character_path("npc_hokage"), hokage)
        pc = self.c.load_copy(self.c.character_path("pc_shin"))
        pc["guild"]["rank"] = "D"  # genin de registro, com a força que a ficha tem
        self.c.write_now(self.c.character_path("pc_shin"), pc)
        quest = {"id": "quest_onda", "title": "Escolta na Onda", "type": "guild", "rank": "A", "giver": "npc_hokage", "status": "open",
                 "accepted_by": None, "objectives": [{"id": "o1", "text": "proteger o construtor", "done": False}],
                 "briefing": "o construtor da ponte, caçado pelo Gatō; prova: a ponte de pé"}
        self.play(Campaign.open("sonda"), intent={"type": "creation.quest"}, state_changes=[create("world", "quests/quest_onda.json", quest)])
        self.assert_refused("QUEST_RANK", Campaign.open("sonda"), state_changes=[op("rules", "set", "quests/quest_onda.json", "accepted_by", "pc_shin")])
        self.play(Campaign.open("sonda"), state_changes=[op("world", "set", "quests/quest_onda.json", "designated_by", "npc_hokage"),
                                                         op("rules", "set", "quests/quest_onda.json", "accepted_by", "pc_shin")])
        self.assertEqual(Campaign.open("sonda").load("quests/quest_onda.json")["accepted_by"], "pc_shin")


class NarutoBlessingCatalogTest(NarutoDailyTrainingTest):
    """Leva 334 (N2c; o autor, 26/12: 'veja no Naruto RPG as bênçãos que tem lá ... e me dê mais bênçãos no mínimo 5'): o
    Naruto não tinha catálogo nem vocabulário, e toda bênção com número saía TRAIT_MECHANICS. Agora a 43-2 entra na versão
    revista da gojo, com as cinco novas; o Crescimento faz cada sucesso valer dois, e a Memória de Mil Selos é fonte."""

    def grant(self, *ids):
        sheet = self.c.load_copy(self.c.character_path("pc_shin"))
        sheet.setdefault("abilities", {})["traits"] = [{"id": i, "name": i, "source": "patrono"} for i in ids]
        self.c.write_now(self.c.character_path("pc_shin"), sheet)

    def test_the_catalog_carries_every_tier_and_passes_its_own_vocabulary(self):
        from engine import outside_powers, rules as R
        u = Universe("naruto", REPO / "universes")
        ob = u.rules("origins")["traits"]["origin_blessings"]
        self.assertGreaterEqual((len(ob["minor"]), len(ob["major"]), len(ob["supreme"])), (8, 15, 7))
        new = [b["id"] for tier in ("minor", "major", "supreme") for b in ob[tier] if "criada" in b["source"]]
        self.assertGreaterEqual(len(new), 5)
        for t in R.trait_catalog(u).values():
            self.assertEqual(outside_powers.trait_issues(u, t)[0], [], t.get("id"))
        self.assertTrue(all(b["mode"] in ("ativa", "gatilho", "passiva") for tier in ("minor", "major", "supreme") for b in ob[tier]))

    def test_accelerated_growth_makes_each_success_worth_two(self):
        self.assertEqual(self.train(20)["clock"]["marcos"], 1)
        self.c = Campaign.open("sonda")
        self.grant("crescimento_acelerado")
        self.assertEqual(self.train(20)["clock"]["marcos"], 3)  # 1 de antes + o sucesso que vale dois

    def test_the_thousand_seals_memory_is_a_learning_source(self):
        from engine.errors import EngineError
        tid = self.propose(self.c, intent={"type": "training.art"})
        with self.assertRaises(EngineError) as ctx:
            checks.run_learn(Campaign.open("sonda"), "pc_shin", "katon", 1, "jutsu_katon_daiendan", turn=tid, fonte="memoria")
        self.assertEqual(ctx.exception.code, "JUTSU_NO_SOURCE")
        self.grant("memoria_de_mil_selos", "crescimento_acelerado")
        res = checks.run_learn(Campaign.open("sonda"), "pc_shin", "katon", 1, "jutsu_katon_daiendan", turn=tid, fonte="memoria",
                               rng=lambda s: 20)
        self.assertIn("2/10 sucessos", res["line"])  # sem tutor, B pede 10; o Crescimento conta o sucesso duas vezes


class NarutoReincarnatedDailyTest(NarutoDailyTrainingTest):
    """Leva 335 (o autor, 27/12: 'Sim, vale no diário também'): os fatores do reencarnado (#multipliers) não valiam no treino
    por dia, e o da alma pedia fases que o Naruto não tem (KeyError no train). Agora o sucesso do dia vale o produto dos
    fatores, a fração passa ao dia seguinte, e o tutor fica fora (já está na tabela do aprendizado)."""

    def reincarnate(self):
        sheet = self.c.load_copy(self.c.character_path("pc_shin"))
        sheet["profile"]["origin"] = "reincarnated"
        self.c.write_now(self.c.character_path("pc_shin"), sheet)
        meta = self.c.load_copy("campaign.json")
        meta.setdefault("config", {})["background"] = {"previous_life": "engenheiro", "profile": "especialista", "domains": ["engenharia"]}
        self.c.write_now("campaign.json", meta)

    def test_the_soul_factor_carries_the_half_success_to_the_next_day(self):
        self.reincarnate()
        first = self.train(20)["clock"]
        self.assertEqual((first["marcos"], first.get("sobra")), (1, 0.5))
        self.c = Campaign.open("sonda")
        self.assertEqual(self.train(20)["clock"]["marcos"], 3)  # 1,5 + 0,5 de sobra = 2 inteiros

    def test_the_tutor_does_not_double_the_daily_success(self):
        from engine import rules as R
        u = Universe("naruto", REPO / "universes")
        self.assertEqual(R.training_yield(u, self.c.character("pc_shin"), self.c.today(), 1, tutor=True)[0], [1.0])


class NarutoCanonPatronTest(unittest.TestCase):
    """Leva 335 (Opção B, NSM §43): a lista de patronos do cânone apontava para ids que não existiam (char_kurama,
    char_otsutsuki_*), e Hagoromo, Ashura, Kaguya e o Shinigami não tinham registro. Todo patrono nativo existe no cânone."""

    def test_every_native_patron_is_a_canon_record(self):
        u = Universe("naruto", REPO / "universes")
        native = u.rules("origins")["patron"]["native_allowed"]
        self.assertEqual([x for x in native if not u.canon_get(x)], [])
        self.assertTrue({"biju_kurama", "char_ootsutsuki_hagoromo", "char_shinigami"} <= set(native))
        self.assertEqual([x for x in u.rules("origins")["patron"]["ancestors"]["canon"] if not u.canon_get(x)], [])

    def test_an_ancestor_is_patron_only_of_its_own_clan(self):
        from engine.sm_rules import _ancestor_patron
        from engine.validate import Report

        class C:  # só o que _ancestor_patron lê
            def __init__(self, chars):
                self.chars = chars

            def character(self, cid):
                return self.chars.get(cid)
        anc = Universe("naruto", REPO / "universes").rules("origins")["patron"]["ancestors"]
        senju = {"profile": {"clan": "senju"}}
        cases = [({"canon": "char_senju_hashirama"}, senju, {}, []),
                 ({"canon": "char_senju_hashirama"}, {"profile": {"clan": "uchiha"}}, {}, ["PATRON_ANCESTOR"]),
                 ({"ancestor": "npc_avo"}, senju, {"npc_avo": {"status": "dead", "profile": {"clan": "senju"}}}, []),
                 ({"ancestor": "npc_avo"}, senju, {"npc_avo": {"status": "active", "profile": {"clan": "senju"}}}, ["PATRON_ANCESTOR"])]
        for patron, pc, chars, want in cases:
            rep = Report()
            _ancestor_patron(C(chars), rep, patron, pc, anc, "campaign.json")
            self.assertEqual([e["code"] for e in rep.errors], want, patron)


class NarutoCreationSmokeTest(SandboxCase):
    """Leva 336 (o autor, 27/12: 'Pode seguir com a criação 41 e os caminhos 42. Me diga quando estivermos preparados para eu
    começar a campanha'): a criação da campanha planejada pelo caminho do jogo, Konoha na formação dos times, uma criança
    jinchūriki da Kyūbi no lugar do Naruto, reencarnada, com patrono e pacote do catálogo; o validate fecha sem erro."""

    with_campaign = False
    PC = "pc_kaito"

    def sheet(self, c, **over):
        from engine import validate as V
        sheet = json.loads((REPO / "universes" / "naruto" / "templates" / "character.json").read_text(encoding="utf-8"))
        sheet.update({"id": self.PC, "kind": "pc"})
        sheet["profile"].update({"name": "Kaito", "sex": "m", "birth": {"year": -12, "season": "inverno", "day": 10}, "physically_adult": False,
                                 "origin": "reincarnated", "appearance": "menino magro de 12 anos, cabelo castanho espetado, três riscos em cada bochecha",
                                 "personality": "teimoso", "voice": "fala alto", "wants": "ser reconhecido", "wound": "a vila que o odeia"})
        sheet["stats"]["attributes"] = {"FOR": 12, "AGI": 14, "VIT": 12, "INT": 14, "ESP": 18, "CAR": 12}
        sheet["stats"]["mana"] = {"current": 7000, "max": 7000, "category": "biju", "control": "ruim"}
        sheet["abilities"].update({"disciplines": {"ninjutsu": "D"}, "affinity": ["futon"],
                                   "traits": [{"id": "chakra_sem_fundo", "name": "Chakra sem Fundo", "source": "patrono"},
                                              {"id": "crescimento_acelerado", "name": "Crescimento Acelerado", "source": "patrono"},
                                              {"id": "carne_que_volta", "name": "Carne que Volta", "source": "patrono"},
                                              {"id": "olho_do_selo", "name": "Olho do Selo", "source": "patrono"},
                                              {"id": "sorte_discreta", "name": "Sorte Discreta", "source": "patrono"},
                                              {"id": "mao_de_oficio", "name": "Mão de Ofício", "source": "patrono"}]})
        for t in sheet["abilities"]["traits"]:  # a bênção sem número do vocabulário entra confirmada, como no MT
            t.update({"narrative_only": True, "last_relevant_turn": None})
        sheet["guild"]["rank"] = "D"
        sheet.update(over)
        sheet["stats"]["hp"] = {"current": V.hp_max(c, sheet)[0], "max": V.hp_max(c, sheet)[0]}
        sheet["stats"]["ac"] = V.ac_derived(c.universe, sheet)[0]
        return sheet

    def test_the_planned_campaign_is_created_and_validates(self):
        from engine import validate as V
        from engine.validate import validate_campaign
        new_campaign("estreia", universe="naruto", preset="konoha_formacao_dos_times", pc=self.PC)
        c = Campaign.open("estreia")
        patron = {"id": "npc_patrono", "name": "O Que Observa", "domain": "o limiar", "personality": "curioso", "why_this_soul": "a anomalia",
                  "presence": "ativo", "counterpart": "graca_livre", "intervention": "salva da morte uma vez por arco"}
        cfg = {"origin": "reincarnated_with_patron", "starting_post": "genin", "lineage": "jinchuriki", "patron": patron,
               "background": {"previous_life": "engenheiro civil", "profile": "especialista", "domains": ["engenharia"]},
               "supreme_gifts": ["chakra_sem_fundo"], "pc_no_lugar_de": "char_uzumaki_naruto", "canon_age": "obra"}
        from support import character
        god = character("npc_patrono", location="loc_konoha")
        god["profile"]["race"] = "Deus Exterior"
        god["stats"]["attributes"] = {"FOR": 10, "AGI": 10, "VIT": 10, "INT": 10, "ESP": 10, "CAR": 10}
        god["stats"]["mana"] = {"current": 10, "max": 10, "category": "civil"}
        god["stats"]["hp"] = {"current": V.hp_max(c, god)[0], "max": V.hp_max(c, god)[0]}
        god["stats"]["ac"] = V.ac_derived(c.universe, god)[0]
        fox = character("npc_kurama", location=None, name="Kurama")
        fox.update({"canon_ref": "biju_kurama"})
        fox["profile"]["race"] = "race_biju"
        fox["profile"].update(sex="m", sheet="curta", person={"quem": "a raposa de nove caudas, presa no PC", "voz": "grave, desprezo"},
                              with_pc={"pensa": "a prisão dele, por enquanto"})  # a mesa nova cria na ficha da pessoa (P-11)
        fox["stats"]["attributes"] = {"FOR": 30, "AGI": 30, "VIT": 30, "INT": 18, "ESP": 30, "CAR": 14}  # 9 caudas (races.json)
        fox["stats"]["ceiling"] = {"max": 30, "why": "o corpo da Besta (race_biju, rules/attributes.json#ceiling)"}
        fox["stats"]["mana"] = {"current": 7000, "max": 7000, "category": "biju", "control": "bom"}
        fox["stats"]["hp"] = {"current": V.hp_max(c, fox)[0], "max": V.hp_max(c, fox)[0]}
        fox["stats"]["ac"] = V.ac_derived(c.universe, fox)[0]
        fox["conditions"] = [{"id": "selado", "source": "selo:shiki_fujin", "inside": self.PC, "shares_senses_with": self.PC, "access": "vazamento"}]
        self.play(c, intent={"type": "creation.setup", "actor": None}, config=cfg,
                  state_changes=[create("rules", f"entities/characters/{self.PC}.json", self.sheet(c)),
                                 create("gm", "entities/characters/npc_patrono.json", god),
                                 create("gm", "entities/characters/npc_kurama.json", fox)])
        rep = validate_campaign(Campaign.open("estreia"))
        self.assertEqual([(e["code"], e["message"][:200]) for e in rep.errors], [])
        # leva 337 (o autor, 27/12, 'e também o que foi apontado'): o preset traz o mapa político e os fios do cânone, a bênção
        # só cobra cena depois do primeiro turno de jogo; sobra o feito casual, que a própria criação escreve
        self.assertEqual({w["code"] for w in rep.warnings}, {"CASUAL_FEATS_MISSING"})
        c = Campaign.open("estreia")
        self.assertEqual({p["scale"] for p in c.load("world/political_map.json")["powers"]} >= {"reino", "mundo"}, True)
        self.assertEqual(len(c.load("threads.json")["threads"]), 5)
        # leva 339: Konoha viva, os lugares da lore-geografia dentro da vila e o governo da XIII-2-A só com gente do cânone
        inside = [c.load(r) for r in c.listdir("world/locations") if c.load(r).get("parent") == "loc_konoha"]
        self.assertGreaterEqual({x["id"] for x in inside}, {"loc_academia_ninja", "loc_torre_hokage", "loc_campo_de_treino_3",
                                                             "loc_floresta_da_morte", "loc_bairro_uchiha", "loc_ichiraku"})
        gov = c.load("entities/factions/fac_konoha.json")["government"]
        ids = [gov["kage"], *gov["elders"], *gov["clan_council"].values()] + [p for x in inside for p in x.get("people", [])]
        self.assertEqual([i for i in ids if i not in c.universe.canon()], [])

    def test_option_b_a_native_with_the_fox_as_patron(self):
        from engine.validate import validate_campaign
        from engine import validate as V
        from support import character
        new_campaign("estreia", universe="naruto", preset="konoha_formacao_dos_times", pc=self.PC)
        c = Campaign.open("estreia")
        fox = character("npc_kurama", location=None, name="Kurama")
        fox["canon_ref"] = "biju_kurama"
        fox["profile"]["race"] = "race_biju"
        fox["profile"].update(sex="m", sheet="curta", person={"quem": "a raposa de nove caudas, presa no PC", "voz": "grave, desprezo"},
                              with_pc={"pensa": "a prisão dele, por enquanto"})  # a mesa nova cria na ficha da pessoa (P-11)
        fox["stats"]["attributes"] = {"FOR": 30, "AGI": 30, "VIT": 30, "INT": 18, "ESP": 30, "CAR": 14}  # 9 caudas (races.json)
        fox["stats"]["ceiling"] = {"max": 30, "why": "o corpo da Besta (race_biju, rules/attributes.json#ceiling)"}
        fox["stats"]["mana"] = {"current": 7000, "max": 7000, "category": "biju", "control": "bom"}
        fox["stats"]["hp"] = {"current": V.hp_max(c, fox)[0], "max": V.hp_max(c, fox)[0]}
        fox["stats"]["ac"] = V.ac_derived(c.universe, fox)[0]
        fox["conditions"] = [{"id": "selado", "source": "selo:shiki_fujin", "inside": self.PC, "shares_senses_with": self.PC, "access": "vazamento"}]
        patron = {"id": "npc_kurama", "canon": "biju_kurama", "name": "Kurama", "domain": "o chakra do ódio", "personality": "rancorosa",
                  "why_this_soul": "o portador", "presence": "presente", "counterpart": "investidor", "intervention": "o chakra na quase-morte"}
        sheet = self.sheet(c)
        sheet["profile"]["origin"] = "native"
        self.play(c, intent={"type": "creation.setup", "actor": None}, state_changes=[
            create("rules", f"entities/characters/{self.PC}.json", sheet), create("gm", "entities/characters/npc_kurama.json", fox)],
            config={"origin": "native", "starting_post": "genin", "lineage": "jinchuriki", "patron": patron, "pc_no_lugar_de": "char_uzumaki_naruto"})
        self.assertEqual([(e["code"], e["message"][:200]) for e in validate_campaign(Campaign.open("estreia")).errors], [])


class NarutoSuppressionTest(NarutoSheetCase):
    """Leva 333 (o autor, 26/12: 'Supressão é uma coisa treinada no universo de naruto. Se tiver uma falha nisso, temos que
    consertar'): a 32-3 da fonte não veio; a supressão vencida não era estado, e o jutsu sob ela saía sem teste. Agora a
    condição suprimido vale até cair por rolagem, e todo cast sob ela pede o teste com a penalidade do rank."""

    def test_a_jutsu_under_suppression_asks_the_opposed_test_with_the_rank_penalty(self):
        self.assertFalse(any("suprimido" in w for w in magic.plan_cast(self.c, "pc_shin", "katon", "C")["warnings"]))
        sheet = self.c.load_copy(self.c.character_path("pc_shin"))
        sheet["conditions"] = [{"id": "suprimido", "against": ["npc_sensor"]}]
        self.c.write_now(self.c.character_path("pc_shin"), sheet)
        warnings = magic.plan_cast(Campaign.open("sonda"), "pc_shin", "katon", "C")["warnings"]
        self.assertTrue(any("'suprimido'" in w and "penalidade -2" in w for w in warnings), warnings)
        self.assertIn("suprimido", Universe("naruto", REPO / "universes").rules("combat")["conditions"])


class NarutoSourceImportTest(unittest.TestCase):
    """Leva 331 (N2a, auditoria do que não veio do NARUTO RPG): o construtor cortava o lore em 500/700 caracteres (30
    registros, os jōnin e clãs de Konoha paravam em 'INOICHI YAM'), os preços da §36 nunca viraram itens (price kunai:
    UNKNOWN_ITEM), e a régua do S, o Bingo, a velocidade da 38-2 e a reserva dos NPCs (6-2) ficaram na fonte."""

    def test_no_lore_paragraph_of_the_source_is_cut_in_the_canon(self):
        flat = lambda t: re.sub(r"\s+", " ", t.replace("```", " ")).strip()
        texts = []

        def walk(x):
            if isinstance(x, dict):
                [walk(v) for v in x.values()]
            elif isinstance(x, list):
                [walk(v) for v in x]
            elif isinstance(x, str):
                texts.append(x)
        for f in (NARUTO / "canon").rglob("*.json"):
            walk(json.loads(f.read_text(encoding="utf-8")))
        canon = " ".join(texts)
        for src in ("lore-cronologia", "lore-npcs", "lore-geografia", "lore-cultura", "lore-organizacoes"):
            body = (NARUTO / "source" / "world" / f"{src}.md").read_text(encoding="utf-8")
            for para in (flat(x) for x in re.split(r"\n\s*\n", body)):
                if len(para) > 40 and not para.startswith((">", "#")):
                    self.assertIn(para[-60:], canon, f"{src}: o fim do parágrafo não chegou ao cânone: …{para[-60:]}")

    def test_the_source_prices_and_tables_are_rules(self):
        from engine import rules as R
        u = Universe("naruto", REPO / "universes")
        self.assertEqual(R.price(u, "kunai"), 300)
        self.assertEqual(u.rules("social")["threat_registry"]["bounty_by_rank"]["B"], 200000)
        self.assertEqual((u.rules("guild")["rank_s"]["vivo"], u.rules("guild")["rank_s"]["carga"]), (2, 1.5))
        self.assertIn("C", u.rules("guild")["quest_types"])
        self.assertIn("14-16", u.rules("travel")["pc_speed"]["by_vel"])
        self.assertIn("Kakashi", u.rules("magic")["npc_reserve"]["list"]["alta"])

    def test_the_konoha_preset_has_the_background_clocks_of_the_source(self):
        p = json.loads((NARUTO / "adaptation" / "presets" / "konoha_formacao_dos_times.json").read_text(encoding="utf-8"))
        clocks = {k: v["clocks"][0] for k, v in p["seed"].items() if k.startswith("entities/factions/") and v["clocks"]}
        self.assertTrue({"entities/factions/fac_kirigakure.json", "entities/factions/fac_kumogakure.json",
                         "entities/factions/fac_gato.json"} <= set(clocks))
        gato = clocks["entities/factions/fac_gato.json"]  # enche no dia do País das Ondas: marco (D0 = 9) + 30 (fila_02)
        self.assertEqual(gato["next_tick_day"] + gato["cadence_days"] * (gato["segments"] - 1), 9 + 30)


class ConductRulesLiftedTest(unittest.TestCase):
    """Leva 338: as regras de condução que o engine lê com 'or {}' viviam só no MT, e o Naruto e o Solo Leveling rodavam sem
    elas (o dia longo, o menu na beira, a altitude da cena, o pulo pedido, as muletas); o Naruto recusava todo casamento
    (customs vazio). Agora vêm do _base, e o Naruto leva os três costumes da lore-cultura §4, polígamos por regra de mesa."""

    def test_every_universe_runs_the_conduct_rules(self):
        from engine.universe import get_universe
        for uid in ("mushoku_tensei", "naruto", "solo_leveling"):
            u = get_universe(uid)
            for key in ("long_stay", "menu_edge", "scene_altitude", "skip_request", "prose_tics"):
                self.assertIn(key, u.rules("narration"), f"{uid}: {key}")
            self.assertEqual(u.rules("social")["marriage_and_family"]["bond_step_per_turn"], 1, uid)
            self.assertIn("meios_fora", u.rules("laws")["jurisdiction"], uid)

    def test_naruto_marries_by_its_own_customs(self):
        from engine.universe import get_universe
        fam = get_universe("naruto").rules("social")["marriage_and_family"]
        self.assertEqual(set(fam["customs"]), {"cla_grande", "shinobi_comum", "civil"})
        self.assertEqual(set(fam["polygamy_customs"]), set(fam["customs"]))
        self.assertNotIn("milis", fam["customs"])  # o costume do MT não vaza


class NarutoThroneTest(unittest.TestCase):
    """Leva 340 (o autor, 27/12: 'veja se o PC pode virar um Daimyō, Hokage'): no Naruto a régua de legitimidade só tinha
    texto, e todo trono era recusado (SCHEMA) e o domain quebraria (KeyError). Agora o direito é a rota da XIII-2 e o eixo de
    aval é quem está acima (o Daimyō para o Kage), com os anos, a dinastia e o reconhecimento do _base."""

    class _Camp:
        def __init__(self, u):
            self.universe, self.clock = u, {"year": 3}

        def load(self, rel, default=None):
            return default

    def test_the_routes_and_the_daimyo_weigh(self):
        from engine import domain as dom_mod
        from engine.universe import get_universe
        c = self._Camp(get_universe("naruto"))
        score = lambda **t: dom_mod.legitimacy(c, dict({"desde_ano": 3}, **t))["pontos"]  # noqa: E731
        self.assertEqual(score(direito="nomeacao", aval="confirma"), 4)  # Kakashi: o conselho e o Daimyō
        self.assertEqual(score(direito="emergencia"), 1)  # Danzō, candidato à espera do conselho
        self.assertEqual(score(direito="ruptura", aval="contra"), -2)  # o golpe: a legitimidade nunca vem
        self.assertEqual(dom_mod.legitimacy(c, {"desde_ano": -10, "direito": "fundacao"})["pontos"], 2)  # a vila nova cresce com os anos

    def test_the_mt_keeps_milis(self):
        from engine import domain as dom_mod
        from engine.universe import get_universe
        c = self._Camp(get_universe("mushoku_tensei"))
        r = dom_mod.legitimacy(c, {"desde_ano": 3, "direito": "conquista", "milis": "uncao"})
        self.assertEqual((r["pontos"], r["insumos"]["milis"]), (2, 2))


class NarutoCastCardTest(unittest.TestCase):
    """Leva 341: o retrato da lore-npcs (QUER, REAGE AO PC, patamar, alcunha) vivia em blocos de grupo e o canon get do
    Kakashi só dava a linha do databook; agora vai ao card de cada um. E quem não tem DB1 ganha a idade do ano 0."""

    def test_the_year_zero_cast_carries_its_portrait(self):
        from engine.universe import get_universe
        u = get_universe("naruto")
        for cid in ("char_sarutobi_hiruzen", "char_hatake_kakashi", "char_maito_gai", "char_yuuhi_kurenai", "char_umino_iruka",
                    "char_mitokado_homura", "char_utatane_koharu", "char_killer_b"):
            lore = (u.canon_get(cid) or {}).get("lore") or {}
            self.assertTrue(lore.get("retrato") and lore["source"].startswith("N-NPC"), cid)
        self.assertIn("Portões", u.canon_get("char_maito_gai")["lore"]["reage_ao_pc"])
        self.assertEqual(canon_mod.era_of(u.canon_get("char_hatake_kakashi"), 0)["idade"], "26")
        self.assertEqual(canon_mod.lint(u).errors, [])

    def test_the_summon_clans_of_the_canon_exist(self):
        """Leva 341: a fauna do Naruto era só a Bijū; o contrato (magic.json#summon_contract) apontava canon/creatures sem clã."""
        from engine.universe import get_universe
        u = get_universe("naruto")
        for cid, who in (("summon_sapos", "Jiraiya"), ("summon_lesmas", "Tsunade"), ("summon_ninken", "Kakashi"),
                         ("summon_macacos", "Hiruzen"), ("summon_serpentes", "Orochimaru")):
            self.assertIn(who, " ".join(f["claim"] for f in u.canon_get(cid)["facts"]), cid)


class MestreReachTest(SandboxCase):
    """Leva 342 (o autor: 'tem que chegar ao Mestre, ... é o Mestre que roda a história'): o card do canônico chega à cena
    (🎭), a busca por assunto acha casamento, Kage e Daimyō e os clãs, e o poder de outra obra tem as mecânicas gerais."""

    def test_the_canon_card_reaches_the_scene(self):
        from engine import turns
        from engine.campaign import Campaign
        new_campaign("sonda", universe="naruto", pc="pc_shin")
        c = Campaign.open("sonda")
        turn = {"state_changes": [{"op": "create", "file": "entities/characters/npc_kakashi.json",
                                   "value": {"id": "npc_kakashi", "kind": "npc", "canon_ref": "char_hatake_kakashi"}}]}
        lines = turns.canon_look_lines(c, turn)
        self.assertTrue(any(x.startswith("🎭 npc_kakashi") and "Pedra Memorial" in x and "idade 26" in x for x in lines), lines)

    def test_the_mestre_finds_it_by_subject(self):
        import subprocess
        import sys
        for q, want in (("casamento", "marriage_and_family"), ("virar Hokage", "legitimacy"), ("Daimyō", "legitimacy"),
                        ("cópia ao ver", "outside_powers"), ("invocação", "clans_canon")):
            out = subprocess.run([sys.executable, "-m", "engine", "rules", q, "--universe", "naruto"], cwd=REPO, capture_output=True,
                                 text=True, encoding="utf-8", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}).stdout
            self.assertIn(want, out.split("🔎")[0], q)  # no 📇 da situação, não só no achado solto

    def test_a_naruto_trait_can_copy_on_sight(self):
        from engine.outside_powers import trait_issues
        from engine.universe import get_universe
        bad, missing = trait_issues(get_universe("naruto"), {"id": "olho", "name": "Olho", "mechanics": {"copies_on_sight": True}})
        self.assertEqual((bad, missing), ([], []))


class CanonPersonCardTest(SandboxCase):
    """P-11 leva E (2026-12-27): o card canônico traz a voz pesquisada ao Mestre (🎭) e o corpo adulto da obra, que a ficha
    nova da adulta copia sem dado; quem não é adulta na data não recebe corpo nenhum."""

    with_campaign = False

    def test_the_canon_card_brings_the_voice_and_the_adult_body_only_to_an_adult(self):
        from support import character
        from engine import turns as turns_mod
        new_campaign("cartas", universe="naruto", preset="konoha_formacao_dos_times", pc="pc_x")
        c = Campaign.open("cartas")
        self.assertIn("Lendária Otária", canon_mod.canon_mind(c.universe, "char_tsunade", c.clock.get("year")))
        self.assertIn("só as da obra, nenhuma inventada): o Selo da Força de Cem", canon_mod.canon_mind(c.universe, "char_tsunade", 3))
        year = int(c.clock.get("year") or 0)
        for age, body in ((54, {"seio": "muito_grande", "quadril": "grande", "cintura": "fina"}), (16, None)):
            ch = character("npc_tsunade", canon_ref="char_tsunade", birth=(year - age - 1, "primavera", 1))
            ch["profile"].update(sex="f", sheet="inteira")
            turns_mod._sheet_new(c, "entities/characters/npc_tsunade.json", ch)
            self.assertEqual(ch["profile"].get("body_scale"), body, age)
        for age, body in ((18, {"seio": "muito_grande", "quadril": "grande", "cintura": "fina"}), (16, None)):  # a idade é a do Mestre
            ch = character("npc_hinata", canon_ref="char_hyuuga_hinata", birth=(year - age - 1, "primavera", 1))
            ch["profile"].update(sex="f", sheet="inteira")
            turns_mod._sheet_new(c, "entities/characters/npc_hinata.json", ch)
            self.assertEqual(ch["profile"].get("body_scale"), body, age)


class CanonAgeDialTest(SandboxCase):
    """Sessão zero (o autor, 2026-12-27: 'coloque a opção na sessão zero'): o dial config.canon_age leva a geração jovem à
    idade da mesa, sem tocar no card; a ficha canônica mais nova recusa; a recusa do universo lista os mundos."""

    with_campaign = False

    def test_the_dial_ages_the_young_generation_in_the_table_and_never_in_the_card(self):
        from support import character
        from engine.canon import table_age
        from engine.errors import EngineError
        u = Universe("naruto")
        self.assertEqual([table_age(u, {"canon_age": "avancada"}, i, 0) for i in ("char_hyuuga_hinata", "char_temari", "char_tsunade")],
                         [18, 21, None])
        self.assertIsNone(table_age(u, {"canon_age": "obra"}, "char_hyuuga_hinata", 0))
        self.assertNotIn("idade_na_mesa", u.canon_get("char_hyuuga_hinata"))
        new_campaign("idade", universe="naruto", preset="konoha_formacao_dos_times", pc="pc_x")
        c = Campaign.open("idade")
        self.assertNotIn("canon_age", c.meta["config"])  # leva 356: pergunta da sessão zero, sem padrão no preset
        meta = c.load_copy("campaign.json")
        meta["config"]["canon_age"] = "avancada"
        c.write_now("campaign.json", meta)
        c = Campaign.open("idade")
        year = int(c.clock.get("year") or 0)
        young = character("npc_hinata", canon_ref="char_hyuuga_hinata", location=None, birth=(year - 13, "primavera", 1))
        c.write_now("entities/characters/npc_hinata.json", young)
        self.assertIn("CANON_AGE", validate_campaign(Campaign.open("idade")).codes())
        young["profile"]["birth"] = {"year": year - 19, "season": "primavera", "day": 1}
        c.write_now("entities/characters/npc_hinata.json", young)
        self.assertNotIn("CANON_AGE", validate_campaign(Campaign.open("idade")).codes())
        with self.assertRaises(EngineError) as err:
            Universe("nenhum")
        for world in ("mushoku_tensei", "naruto", "solo_leveling"):
            self.assertIn(world, err.exception.message)

    def test_the_advanced_age_does_not_bring_the_power_of_another_era(self):
        """Achado do DEV shaka T000070 (o autor, 2026-12-31: 'Não: poder da era'): com a idade avançada, o Sasuke do ano 0
        nasceu com o DB3 inteiro. O 📊 da ficha criada diz o piso da data, e o CANON_ERA_AHEAD acusa o poder de era futura."""
        from support import character
        from engine import turns
        new_campaign("poder", universe="naruto", preset="konoha_formacao_dos_times", pc="pc_x")
        c = Campaign.open("poder")
        meta = c.load_copy("campaign.json")
        meta["config"]["canon_age"] = "avancada"
        c.write_now("campaign.json", meta)
        c = Campaign.open("poder")
        year = int(c.clock.get("year") or 0)
        db3 = {"INT": 14, "FOR": 14, "AGI": 18, "VIT": 14, "ESP": 16}
        lines = turns.canon_look_lines(c, {"state_changes": [{"op": "create", "file": "entities/characters/npc_sasuke.json",
                                                              "value": {"id": "npc_sasuke", "kind": "npc", "canon_ref": "char_uchiha_sasuke"}}]})
        self.assertTrue(any(x.startswith("📊 npc_sasuke") and "DB1" in x and "AGI 12" in x for x in lines), lines)  # leva 389: o DB1
        sasuke = character("npc_sasuke", canon_ref="char_uchiha_sasuke", location=None, birth=(year - 19, "primavera", 1), attrs=db3)
        c.write_now("entities/characters/npc_sasuke.json", sasuke)
        self.assertIn("CANON_ERA_AHEAD", validate_campaign(Campaign.open("poder")).warning_codes())
        sasuke["stats"]["attributes"].update({"INT": 10, "FOR": 12, "AGI": 14, "VIT": 12, "ESP": 6})  # o piso do DB2: à frente do ano 0
        c.write_now("entities/characters/npc_sasuke.json", sasuke)
        self.assertIn("CANON_ERA_AHEAD", validate_campaign(Campaign.open("poder")).warning_codes())
        sasuke["stats"]["attributes"].update({"INT": 8, "FOR": 8, "AGI": 12, "VIT": 8, "ESP": 6})  # o do DB1 (leva 389, Narutopedia)
        c.write_now("entities/characters/npc_sasuke.json", sasuke)
        self.assertNotIn("CANON_ERA_AHEAD", validate_campaign(Campaign.open("poder")).warning_codes())


class NarutoEntryPointsTest(SandboxCase):
    """Leva 356 (o autor, 2026-12-27: 'as coisas do Naruto RPG não foram trazidas ... Mal tem os pontos de entrada. Só tem 1'):
    as seis eras da fonte viraram um bloco de texto e um preset só; agora cada entrada do cânone abre a era dela pelo engine new,
    a fila do cânone começa no evento da entrada (o que vem antes é passado) e a idade da obra na data guarda quem não nasceu
    e quem é criança. A idade avançada é escolha da sessão zero, nunca padrão do preset."""

    with_campaign = False

    def test_every_entry_point_opens_its_era_with_the_queue_from_the_entry(self):
        from engine.calendar import label as cal_label
        from engine.world import canon_queue, canon_year
        u = Universe("naruto")
        entries = sorted((r for r in u.canon().values() if r.get("type") == "entry_point"), key=lambda r: r["year"])
        self.assertEqual([r["name"] for r in entries], ["ALVORADA", "VÉSPERA", "SOMBRA", "CÂNONE", "RETORNO", "GUERRA"])
        for r in entries:
            p = u.preset(r["preset"])
            self.assertFalse({"canon_age", "starting_power", "starting_post"} & set(p["default_config"]), r["preset"])
            cid = "e_" + r["id"]
            new_campaign(cid, universe="naruto", preset=r["preset"], pc="pc_x")
            c = Campaign.open(cid)
            self.assertEqual(canon_queue(c)[0]["id"], p["canon_queue_from"]["id"], r["preset"])
            self.assertEqual(canon_year(c), r["year"], r["preset"])
            self.assertTrue(cal_label(u.calendar(), c.clock).startswith(f"ano {r['year']} "), r["preset"])  # era "K-13"
            self.assertEqual([e["code"] for e in validate_campaign(c).errors], [], r["preset"])

    def test_the_old_eras_know_who_is_unborn_and_who_is_a_child(self):
        from support import character
        from engine.canon import work_age
        u = Universe("naruto")
        self.assertEqual(work_age(u, "char_uchiha_obito", -13), 13)  # o databook dá 13, a idade da 'morte': o born_year vence
        self.assertEqual(work_age(u, "char_uchiha_itachi", -5), 12)
        self.assertLessEqual(work_age(u, "char_uzumaki_naruto", -13), 0)
        new_campaign("alvorada", universe="naruto", preset="naruto_alvorada_terceira_guerra", pc="pc_x")
        c = Campaign.open("alvorada")
        c.write_now("entities/characters/npc_naruto.json", character("npc_naruto", canon_ref="char_uzumaki_naruto", location=None,
                                                                    birth=(-30, "primavera", 1)))
        self.assertIn("CANON_UNBORN", validate_campaign(Campaign.open("alvorada")).codes())
        new_campaign("sombra", universe="naruto", preset="naruto_sombra_golpe_uchiha", pc="pc_x")
        c = Campaign.open("sombra")
        itachi = character("npc_itachi", canon_ref="char_uchiha_itachi", location=None, birth=(-5 - 19, "primavera", 1))
        c.write_now("entities/characters/npc_itachi.json", itachi)
        self.assertIn("CANON_AGE", validate_campaign(Campaign.open("sombra")).codes())  # menor na obra não vira adulto sem o dial
        itachi["profile"]["birth"] = {"year": -5 - 13, "season": "primavera", "day": 1}
        c.write_now("entities/characters/npc_itachi.json", itachi)
        self.assertNotIn("CANON_AGE", validate_campaign(Campaign.open("sombra")).codes())

    def test_power_and_post_are_two_dials_and_overpower_is_ss(self):
        """Naruto-01 (o autor, 2026-12-27: 'poder inicial tem nada a ver com o Rank'; 'overpower é isso, disciplinas e atributos
        SS'; 'acima de 30 seria para reencarnação divina')."""
        from engine import opt_in
        from engine.errors import Report
        from support import character
        u = Universe("naruto")
        dials = u.rules("origins")["mundo_pleno_dials"]
        self.assertEqual(dials["starting_power"], ["overpower", "forte_escala_rapido", "definido_na_criacao", "canonico"])
        self.assertIn("genin", dials["starting_post"])
        self.assertEqual(dials["starting_power_floor"]["overpower"], {"top_rank": "SS", "every_rank": "SS", "attr_base": 26})
        new_campaign("teto", universe="naruto", preset="konoha_formacao_dos_times", pc="pc_x")
        c = Campaign.open("teto")
        meta = c.load_copy("campaign.json")
        meta["config"]["starting_power"] = "overpower"
        meta["revision"] = 1  # a criação já aplicada: a conferência da sessão zero só roda daí
        c.write_now("campaign.json", meta)
        self.PC = "pc_x"
        sheet = NarutoCreationSmokeTest.sheet(self, c)
        sheet["abilities"]["traits"] = []
        c.write_now(c.character_path("pc_x"), sheet)
        rep = validate_campaign(Campaign.open("teto"))
        codes = {w["code"] for w in rep.errors + rep.warnings}
        self.assertIn("CANON_AGE_UNASKED", codes)  # a idade é pergunta da sessão zero, sem padrão
        self.assertIn("POWER_BELOW_DIAL", codes)  # ninjutsu C e atributo humano abaixo do SS
        c = Campaign.open("teto")
        god = {"id": "pc_x", "kind": "pc", "stats": {"attributes": {"ESP": 32}, "ceiling": {"max": 32, "why": "overpower"}}}
        for origin, refused in (("native", True), ("reincarnated_with_patron", False)):
            c.meta["config"]["origin"] = origin
            rep = Report()
            opt_in.check_levels(c, god, rep, "pc")
            self.assertEqual("ATTRIBUTE_CEILING" in rep.codes(), refused, origin)

    def test_the_divine_soul_needs_no_patron_and_the_sage_cells_sit_above_hashirama(self):
        """Naruto-02 e 03 (o autor, 2026-12-27: 'Marca da alma', 'Só com patrono', 'Indra+Ashura somados'): a alma divina passa de 30
        com qualquer origem e sem patrono; a bênção que é a entidade agindo não existe sem ela; as células do Sábio ficam acima de
        Indra, Ashura e Hashirama em número que o engine lê."""
        from engine import opt_in
        from engine.errors import Report
        from engine.validate import validate_campaign
        cells = Universe("naruto").rules("origins")["cells"]["tiers"]
        self.assertGreater(cells["sabio"]["mana_min"], cells["ashura"]["mana_min"])
        self.assertEqual(cells["ashura"]["mana_min"], cells["indra"]["mana_min"])
        self.assertGreater(cells["indra"]["mana_min"], cells["hashirama"]["mana_min"])
        self.assertGreaterEqual(cells["sabio"]["attr_max"], cells["indra"]["attr_max"])
        self.assertGreater(cells["indra"]["attr_max"], cells["hashirama"]["attr_max"])
        new_campaign("alma", universe="naruto", preset="konoha_formacao_dos_times", pc="pc_x")
        c = Campaign.open("alma")
        c.meta["config"].update({"origin": "native", "divine_soul": True})
        god = {"id": "pc_x", "kind": "pc", "stats": {"attributes": {"ESP": 32}, "ceiling": {"max": 32, "why": "o próximo Sábio"}}}
        rep = Report()
        opt_in.check_levels(c, god, rep, "pc")
        self.assertNotIn("ATTRIBUTE_CEILING", rep.codes())  # nativo, sem patrono, divino
        sage = {"id": "pc_x", "kind": "pc", "stats": {"attributes": {"ESP": 28}},
                "abilities": {"traits": [{"id": "o_chakra_do_sabio", "name": "O Chakra do Sábio"}]}}
        c.meta["config"]["divine_soul"] = False
        rep = Report()
        opt_in.check_levels(c, sage, rep, "pc")
        self.assertNotIn("ATTRIBUTE_CEILING", rep.codes())  # a bênção é o porquê até 30, sem stats.ceiling
        meta = c.load_copy("campaign.json")
        meta["config"].update({"origin": "native", "divine_soul": True, "starting_power": "definido_na_criacao"})
        meta["revision"] = 1
        c.write_now("campaign.json", meta)
        self.PC = "pc_x"
        sheet = NarutoCreationSmokeTest.sheet(self, c)
        sheet["profile"]["origin"] = "native"
        sheet["abilities"]["traits"] = [{"id": "o_chakra_do_sabio", "name": "O Chakra do Sábio", "narrative_only": True},
                                        {"id": "protecao_do_patrono", "name": "Proteção do Patrono", "narrative_only": True}]
        c.write_now(c.character_path("pc_x"), sheet)  # reserva 7000: a de Indra e Ashura, abaixo do Sábio
        codes = validate_campaign(Campaign.open("alma")).codes()
        self.assertIn("CELLS_BELOW", codes)
        self.assertIn("BLESSING_NEEDS_PATRON", codes)
        self.assertNotIn("DIVINE_SOUL", codes)
        sheet["stats"]["mana"].update({"current": 14000, "max": 14000})
        sheet["abilities"]["traits"] = sheet["abilities"]["traits"][:1]
        c.write_now(c.character_path("pc_x"), sheet)
        codes = validate_campaign(Campaign.open("alma")).codes()
        self.assertNotIn("CELLS_BELOW", codes)
        self.assertNotIn("BLESSING_NEEDS_PATRON", codes)


KAKASHI = {"id": "npc_kakashi", "kind": "npc", "status": "alive",
           "profile": {"name": "Hatake Kakashi", "race": "race_humano", "sex": "m", "appearance": "x"},
           "stats": {"attributes": {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16},
                     "hp": {"current": 400, "max": 400}, "mana": {"current": 300, "max": 300, "category": "alta", "control": "bom"},
                     "ac": 34},
           "abilities": {"disciplines": {"ninjutsu": "S", "sensoriamento": "A", "doton": "A", "furtividade": "A"},
                         "sword": {"school": None, "rank": "A"},
                         "traits": [], "techniques": []},
           "inventory": {"carried": [], "equipped": {}}, "location": None, "conditions": [], "injuries": []}


class NarutoWeakerWinsByPlanTest(NarutoSheetCase):
    """Leva 366 (achado shaka T000013–T000028, reescrito pelo Mestre como erro do sistema: 'o mais fraco nunca vence pelo
    plano'). O caso de prova é o do cânone: o genin contra o Kakashi. Decisões do autor (pop-ups, 2026-12-29): contra o PC o
    dado sempre roda (NSM §32-3 ②, §56-2); a abertura, o alvo que não sabe do truque, defende sem o domínio, uma vez por truque
    e por alvo; a supressão × o sensoriamento é disputa d20 contra d20 (NSM §57-1 ③), com o domínio de cada lado."""

    def setUp(self):
        super().setUp()
        sheet = self.c.character("pc_shin")
        sheet["abilities"]["disciplines"]["ninjutsu"] = "C"
        self.write("pc_shin", sheet)
        self.write("npc_kakashi", KAKASHI)

    def write(self, cid, sheet):
        (self.c.root / "entities" / "characters" / f"{cid}.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")

    def test_hiding_the_chakra_is_a_contest_with_both_domains(self):
        res = checks.run_check(self.c, "pc_shin", None, "vs:npc_kakashi", skill="suprimir_chakra", rng=lambda s: 10)
        self.assertEqual(res["roll"]["form"], "disputa")  # era a passiva 36: o genin só passava no 20 natural
        self.assertEqual((res["roll"]["modifier"], res["opponent_roll"]["modifier"]), (16, 24))  # ESP 14 + C +2 × ESP 18 + A +6 (P-14: achar era a INT 20)

    def test_the_actor_adds_its_own_domain_like_the_resister(self):
        sheet = self.c.character("npc_kakashi")
        sheet["abilities"]["disciplines"]["furtividade"] = "A"
        self.write("npc_kakashi", sheet)
        res = checks.run_check(self.c, "npc_kakashi", None, "vs:pc_shin", skill="percepcao_corpo", rng=lambda s: 10)
        self.assertEqual(res["roll"]["modifier"], 24)  # ESP 18 (P-14; era a INT 20) + furtividade A +6 sem --rank-of (o Kabuto rolava sem o ninjutsu A)

    def test_against_the_pc_the_die_always_rolls(self):
        from engine.combat import run_attack
        out = run_attack(self.c, "npc_kakashi", "pc_shin", weapon="desarmado", rng=lambda s: 10)
        self.assertNotEqual(out["degree"], "auto_success")  # A contra D: era o golpe sem dado
        self.assertIn("contra o PC o dado roda", out["line"])
        out = run_attack(Campaign.open("sonda"), "pc_shin", "npc_kakashi", weapon="desarmado", rng=lambda s: 10)
        self.assertNotEqual(out["degree"], "auto_failure")  # D contra A: era 'o golpe não chega'
        hit = run_attack(Campaign.open("sonda"), "pc_shin", "npc_kakashi", weapon="desarmado", rng=lambda s: s)
        self.assertEqual((hit["degree"] in ("success", "critical_success"), hit["damage"], hit.get("gap")), (True, 0, True))  # chega, não fere

    def test_the_opening_drops_the_targets_domain_once_per_trick(self):
        tid = self.propose(self.c, player_input="o clone distrai e o Shin vem por baixo da terra")
        res = checks.run_check(self.c, "pc_shin", None, "vs:npc_kakashi", skill="furtividade", rng=lambda s: 10, turn=tid,
                               opening="clone que cobre o chakra")
        self.assertEqual(res["roll"]["dc"], 28)  # 10 + ESP 18 (P-14), sem a furtividade A +6
        self.assertIn("abertura", res["provenance"])
        with self.assertRaises(Exception) as used:
            checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="furtividade", rng=lambda s: 10,
                             turn=tid, opening="Clone que cobre o chakra")
        self.assertEqual(used.exception.code, "OPENING_USED")
        (self.c.root / "knowledge").mkdir(exist_ok=True)
        (self.c.root / "knowledge" / "npc_kakashi.json").write_text(json.dumps({"holder": "npc_kakashi", "kind": "entity", "items": [
            {"id": "K0001", "belief": "o Shin solta o Doton por baixo da terra", "about": ["pc_shin"], "source": "witnessed"}]},
            ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(Exception) as known:
            checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="furtividade", opening="doton por baixo da terra")
        self.assertEqual(known.exception.code, "OPENING_KNOWN")

    def test_the_opening_strike_meets_the_ac_without_the_defending_domain(self):
        from engine.combat import run_attack
        out = run_attack(self.c, "pc_shin", "npc_kakashi", weapon="desarmado", rng=lambda s: 10, opening="o puxão pelos tornozelos")
        self.assertIn("abertura", out["line"])
        self.assertEqual(out["rolls"][0]["dc"], 34 - 6)  # sem o taijutsu A +6 (attributes.json#derived.ac.rank_bonus_of)

    # Leva 367 (achado do DEV shaka_tenshinkage T000026–T000029, 'AGI 33 contra CD 36 do Kakashi'): a linha punha o atributo cru
    # contra a CD e dava sucesso automático sem dado. NSM §32 v3.3 (o autor, 29/12): contra alguém, a escala decide o SE e o dado
    # roda o QUANTO; quem está acima não perde, e o dado abaixo da CD é o mínimo, raspando.
    def divine_speed(self):
        sheet = self.c.character("pc_shin")
        sheet["stats"]["attributes"]["AGI"] = 33  # o Shaka: a alma divina passa de 20
        self.write("pc_shin", sheet)

    def test_against_someone_the_die_decides_and_below_the_dc_fails(self):
        """O autor, 2026-12-30: 'd20+33, 1 no dado, 34 contra 36: raspando? isso nem sentido faz'. Contra alguém, D&D."""
        self.divine_speed()
        sharp = json.loads(json.dumps(KAKASHI))
        sharp["stats"]["attributes"]["ESP"] = 20  # o caso do autor, CD 36 (a percepção é o ESP desde a P-14; era a INT 20)
        self.write("npc_kakashi", sharp)
        res = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="furtividade", rng=lambda s: 1)
        roll = res["roll"]
        self.assertEqual((roll["dc"], roll["modifier"], roll["dice"], roll["total"]), (36, 33, [1], 34))
        self.assertIn(roll["degree"], ("failure", "critical_failure"))  # 34 < 36: falhou (o 1 natural, a falha crítica de sempre)
        two = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="furtividade", rng=lambda s: 2)
        self.assertEqual((two["roll"]["total"], two["roll"]["degree"]), (35, "failure"))  # 35 < 36
        self.assertNotIn("vs CD 36 · 33", res["line"])  # a linha de antes: o atributo cru contra a CD
        self.assertIn("1d20+33", res["line"])
        self.assertNotIn("raspando", res["line"])
        ok = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="furtividade", rng=lambda s: 3)
        self.assertEqual(ok["roll"]["degree"], "success")  # 36 contra 36: passa, sem dispensa nenhuma

    def test_against_the_world_the_casual_feat_stays_without_a_die(self):
        self.divine_speed()
        res = checks.run_check(self.c, "pc_shin", None, "mundo:D", skill="acrobacia")
        self.assertEqual(res["roll"]["dice"], [])  # NSM §32 TM-15: o feito casual no caminho da cena não se rola
        self.assertIn("se compara com d20+33", res["line"])  # e a CD lê contra o d20 somado, não contra o 33

    def test_the_contest_rolls_and_can_be_lost(self):
        sheet = self.c.character("pc_shin")
        sheet["abilities"]["disciplines"]["ninjutsu"] = "SS"
        self.write("pc_shin", sheet)
        rolls = iter([20, 1])  # o Kakashi rola primeiro (quem resiste), o PC depois
        res = checks.run_check(self.c, "pc_shin", None, "vs:npc_kakashi", skill="suprimir_chakra", rng=lambda s: next(rolls))
        self.assertEqual(len(res["roll"]["dice"]), 1)  # o dado rodou
        self.assertIn(res["roll"]["degree"], ("failure", "critical_failure"))  # SS contra A ainda perde num 1 contra um 20


class NarutoArtNameTest(NarutoSheetCase):
    """Leva 377 (achado do DEV shaka_tenshinkage T000047; o autor, 2026-12-31: 'Pela escola'): a arte do corpo do Naruto mora na
    chave genérica espada (abilities.sword), mas o jogador lê o nome do universo (rules/ranks.json#art_names): taijutsu, e
    kenjutsu na escola da lâmina. O nome entra como sinônimo, e o Hachimon desconta pelo taijutsu da ficha."""

    write = NarutoWeakerWinsByPlanTest.write

    def setUp(self):
        super().setUp()
        self.write("npc_kakashi", {**KAKASHI, "profile": {**KAKASHI["profile"], "name": "Jōnin de teste"}})
        sheet = self.c.character("pc_shin")
        sheet["abilities"]["sword"] = {"school": None, "rank": "A"}
        sheet["conditions"] = []
        self.write("pc_shin", sheet)

    def test_the_player_reads_taijutsu_and_kenjutsu_by_school(self):
        res = checks.run_check(self.c, "pc_shin", None, "vs:npc_kakashi", skill="agarrar", rng=lambda s: 10)
        self.assertIn("rank taijutsu=A", res["provenance"])
        self.assertNotIn("espada", res["provenance"])
        same = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="agarrar", rank_of="taijutsu",
                                rng=lambda s: 10)
        self.assertEqual(same["roll"]["modifier"], res["roll"]["modifier"])  # o nome lido é aceito na entrada: a conta é a mesma
        sheet = self.c.character("pc_shin")
        sheet["abilities"]["sword"]["school"] = "kenjutsu"
        self.write("pc_shin", sheet)
        blade = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="agarrar", rng=lambda s: 10)
        self.assertIn("rank kenjutsu=A", blade["provenance"])

    def test_the_gates_discount_reads_the_body_art(self):
        from engine import resource
        res = resource.body_price(self.c, "pc_shin", "hachimon", 3)
        self.assertIn("domínio A: −2", res["line"])  # taijutsu A: 2 portões de desconto (NSM §18), antes lia uma disciplina que não existe
        self.assertEqual(res["record"]["paid_at"], 1)


class NarutoStagedAbilitiesTest(NarutoSheetCase):
    """Leva 381 (achado do DEV shaka_tenshinkage T000064; o autor, 2026-12-31: 'Sim, os três'): o que o turno aberto grava em
    abilities.* (a afinidade, a arte) vale no cast, no check e no attack do mesmo turno; a ficha com jutsu de natureza e sem
    afinidade avisa AFFINITY_UNSET antes da luta."""

    write = NarutoWeakerWinsByPlanTest.write

    def setUp(self):
        super().setUp()
        self.write("npc_kakashi", {**KAKASHI, "profile": {**KAKASHI["profile"], "name": "Jōnin de teste"}})
        sheet = self.c.character("pc_shin")
        sheet["abilities"]["affinity"] = []
        self.write("pc_shin", sheet)

    def test_the_affinity_set_in_the_turn_counts_in_the_cast(self):
        from engine import magic
        with self.assertRaises(Exception) as ctx:
            magic.plan_cast(self.c, "pc_shin", "katon", "C", staged=[])
        self.assertEqual(ctx.exception.code, "AFFINITY_MISSING")
        born = [{"op": "set", "file": "entities/characters/pc_shin.json", "path": "abilities.affinity", "value": ["katon"],
                 "reason": "a natureza de nascença"}]
        magic.plan_cast(Campaign.open("sonda"), "pc_shin", "katon", "C", staged=born)  # posta no rascunho: o cast do turno já vê

    def test_the_art_set_in_the_turn_counts_in_the_check(self):
        up = [{"op": "set", "file": "entities/characters/pc_shin.json", "path": "abilities.sword.rank", "value": "A", "reason": "x"},
              {"op": "inc", "file": "entities/characters/pc_shin.json", "path": "stats.hp.current", "value": -5, "reason": "x"}]
        tid = self.propose(self.c, state_changes=up)
        res = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="agarrar", rng=lambda s: 10, turn=tid)
        self.assertIn("rank taijutsu=A", res["provenance"])  # a ficha gravada diz D (goken D)
        self.assertEqual(Campaign.open("sonda").character("pc_shin")["stats"]["hp"]["current"], 111)  # o rascunho não grava

    def test_a_nature_jutsu_without_affinity_warns_before_the_fight(self):
        warns = [w["message"] for w in validate_campaign(self.c).warnings if w["code"] == "AFFINITY_UNSET"]
        self.assertEqual(len(warns), 1)
        self.assertIn("pc_shin (katon)", warns[0])


class NarutoMaskTest(NarutoSheetCase):
    """Leva 367 (achado do DEV shaka_tenshinkage T000027/T000029: o jogador declarava 'como genin' e o teste somava a ficha de
    deus; o autor, 29/12): a máscara é condição do PC, e todo teste, golpe, disputa, passiva e CA usam o teto do degrau da escada
    (NSM §56), atributo e domínio. Quem tiver motivo vê através dela contra a ficha verdadeira: a Intuição contra a Enganação dá a
    suspeita; a certeza vem só da Percepção contra a Supressão."""

    write = NarutoWeakerWinsByPlanTest.write

    def setUp(self):
        super().setUp()
        self.write("npc_kakashi", {**KAKASHI, "profile": {**KAKASHI["profile"], "name": "Jōnin de teste"}})  # sem o cânone a ligar
        sheet = self.c.character("pc_shin")
        sheet["stats"]["attributes"] = {"FOR": 30, "AGI": 30, "VIT": 30, "INT": 30, "ESP": 30, "CAR": 30}
        sheet["stats"]["ceiling"] = {"max": 30, "why": "o corpo da Besta (teste da máscara)"}
        sheet["stats"]["hp"] = {"current": 410, "max": 410}
        sheet["abilities"]["disciplines"] = {"ninjutsu": "SS", "katon": "SS"}
        sheet["abilities"]["sword"]["rank"] = "SS"
        sheet["stats"]["ac"] = 53
        sheet["stats"]["mana"] = {"current": 5000, "max": 5000, "category": "vasta", "control": "bom"}
        sheet["conditions"] = [{"id": "mascara", "rank": "C", "source": "declarada pelo jogador"}]
        self.write("pc_shin", sheet)

    def test_the_mask_caps_attribute_and_domain_and_the_failure_is_real(self):
        res = checks.run_check(self.c, "pc_shin", None, "vs:npc_kakashi", skill="furtividade", rng=lambda s: 10)
        self.assertEqual(res["roll"]["modifier"], 10)  # AGI 30 sob a máscara C: até 10
        self.assertEqual(res["roll"]["degree"], "failure")  # 20 contra 36: o genin não passa pelo Kakashi
        self.assertIn("máscara C", res["provenance"])
        from engine.combat import run_attack
        hit = run_attack(Campaign.open("sonda"), "npc_kakashi", "pc_shin", weapon="desarmado", rng=lambda s: 10)["rolls"][0]
        self.assertEqual(hit["dc"], 10 + 10 + 2)  # a CA do genin: 10 + AGI 10 + C +2, não a 53 da ficha
        self.assertEqual(self.c.character("pc_shin")["stats"]["attributes"]["AGI"], 30)  # a ficha gravada não muda

    def test_the_declared_ceiling_needs_the_mask_recorded(self):
        """O achado do d20 (shaka T000029/T000033): 'no teto de genin que o jogador declara' só no texto rolou AGI 33."""
        from engine import magic
        sheet = self.c.character("pc_shin")
        sheet["conditions"] = []
        self.write("pc_shin", sheet)
        with self.assertRaises(Exception) as ctx:
            checks.run_check(self.c, "pc_shin", None, "vs:npc_kakashi", skill="maos_leves", rng=lambda s: 10,
                             purpose="soltar os guizos, no teto de genin que o jogador declara")
        self.assertEqual(ctx.exception.code, "MASK_UNRECORDED")
        on = [{"op": "append", "file": "entities/characters/pc_shin.json", "path": "conditions",
               "value": {"id": "mascara", "rank": "C", "source": "declarada pelo jogador"}, "reason": "o teto de genin"}]
        tid = self.propose(self.c, state_changes=on)
        res = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="maos_leves", rng=lambda s: 10,
                               purpose="soltar os guizos, no teto de genin que o jogador declara", turn=tid)
        self.assertEqual(res["roll"]["modifier"], 10)  # posta no mesmo turno: o teste já rola com os números do degrau
        free = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="maos_leves", rng=lambda s: 10,
                                purpose="soltar os guizos")
        self.assertEqual(free["roll"]["modifier"], 30)  # sem teto dito, a ficha verdadeira
        with self.assertRaises(Exception) as ctx:  # o jutsu acima do degrau no turno que põe a máscara (shaka T000046)
            magic.plan_cast(Campaign.open("sonda"), "pc_shin", "katon", "S", staged=on)
        self.assertEqual(ctx.exception.code, "MASK_ABOVE")

    def test_the_step_changed_in_the_turn_counts_in_the_same_turn(self):
        """Leva 382 (achado do DEV shaka_tenshinkage T000065-67; o autor, 2026-12-31: 'Sim, os dois'): a máscara subiu de C para
        B no rascunho e o attack rolou na C, pelo set do degrau e pelo remove+append; só aplicando num turno à parte."""
        from engine import magic
        from engine.combat import run_attack
        rel = "entities/characters/pc_shin.json"
        ways = {"set": [{"op": "set", "file": rel, "path": "conditions[id=mascara].rank", "value": "B", "reason": "o golpe"}],
                "remove+append": [{"op": "remove", "file": rel, "path": "conditions[id=mascara]", "reason": "o golpe"},
                                  {"op": "append", "file": rel, "path": "conditions", "value": {"id": "mascara", "rank": "B"},
                                   "reason": "o golpe"}]}
        for way, ops in ways.items():
            with self.subTest(way):
                tid = self.propose(self.c, state_changes=ops)
                c = Campaign.open("sonda")
                res = checks.run_check(c, "pc_shin", None, "vs:npc_kakashi", skill="furtividade", rng=lambda s: 10, turn=tid)
                self.assertEqual(res["roll"]["modifier"], 14)  # AGI 30 sob a máscara B: até 14 (C daria 10)
                self.assertIn("máscara B", res["provenance"])
                hit = run_attack(c, "npc_kakashi", "pc_shin", weapon="desarmado", rng=lambda s: 10, turn=tid)["rolls"][0]
                self.assertEqual(hit["dc"], 10 + 14 + 4)  # a CA sob a B: 10 + AGI 14 + B +4
                magic.plan_cast(c, "pc_shin", "katon", "B", staged=ops)  # o jutsu B cabe na B
                (c.root / "turns" / f"{tid}.json").unlink()

    def test_training_is_the_true_sheet_under_the_mask(self):
        """Leva 380 (achado do DEV shaka_tenshinkage T000060; o autor, 2026-12-31: 'Ficha verdadeira'): o train rolava com a
        máscara (+12) e o validador do relógio conferia pela ficha (+43), e o turno caía em TRAINING_CLOCK. O treino é da ficha
        verdadeira; o que o tutor vê segue pela máscara."""
        from engine.apply import apply_turn
        tid = self.propose(self.c, intent={"type": "training.art"})
        res = checks.run_train(Campaign.open("sonda"), "pc_shin", "espada", 1, turn=tid, rng=lambda s: 5)
        self.assertIn("+40", res["line"])  # AGI 30 + taijutsu SS +10, não o C da máscara (AGI 10 + 2)
        self.assertNotIn("máscara", res["line"])
        self.assertTrue(apply_turn(Campaign.open("sonda"), tid)["ok"])

    def test_a_bigger_jutsu_is_taking_the_mask_off(self):
        from engine import magic
        with self.assertRaises(Exception) as ctx:
            magic.plan_cast(self.c, "pc_shin", "katon", "S", staged=[])
        self.assertEqual(ctx.exception.code, "MASK_ABOVE")
        off = [{"op": "remove", "file": "entities/characters/pc_shin.json", "path": "conditions[id=mascara]", "reason": "o Katon S"}]
        magic.plan_cast(self.c, "pc_shin", "katon", "S", staged=off)  # tirada no turno: passa
        tid = self.propose(self.c, state_changes=off)
        res = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_kakashi", skill="furtividade", rng=lambda s: 10, turn=tid)
        self.assertEqual(res["roll"]["modifier"], 30)  # o turno que a tira já rola com a ficha

    def test_suspicion_is_state_and_opens_the_certainty(self):
        with self.assertRaises(Exception) as ctx:
            checks.run_mask_probe(self.c, "npc_kakashi", "pc_shin", "intuicao")
        self.assertEqual(ctx.exception.code, "MASK_NO_MOTIVE")
        sharp = json.loads(json.dumps(KAKASHI))
        sharp["stats"]["attributes"]["ESP"] = 20  # o empate de 40 que o teste mede (a Intuição é o ESP desde a P-14; era a INT 20)
        self.write("npc_kakashi", {**sharp, "profile": {**KAKASHI["profile"], "name": "Jōnin de teste"}})
        tid = self.propose(self.c)
        res = checks.run_mask_probe(Campaign.open("sonda"), "npc_kakashi", "pc_shin", "intuicao", turn=tid, rng=lambda s: 20,
                                    motive="o genin desviou da kunai sem olhar")
        self.assertEqual(res["roll"]["dc"], 10 + 30)  # a Enganação da ficha verdadeira (CAR 30), não a da máscara
        item = res["mask_item"]
        self.assertEqual((item["confidence"], item["source"], item["mask"]), ("medium", "deduced", True))  # 40 contra 40 no 20 natural: o crítico é mais que a suspeita
        from engine.apply import apply_turn
        self.assertTrue(apply_turn(Campaign.open("sonda"), tid)["ok"])
        c = Campaign.open("sonda")
        self.assertEqual(len(checks.mask_suspicions(c, "npc_kakashi", "pc_shin")), 1)  # gravada: agora é estado do Kakashi
        tid2 = self.propose(c)
        sure = checks.run_mask_probe(Campaign.open("sonda"), "npc_kakashi", "pc_shin", "percepcao", turn=tid2, rng=lambda s: 10)
        self.assertEqual(sure["roll"]["contest"], "sensing")  # a certeza é a disputa: supressão (ESP + ninjutsu) × sensoriamento
        self.assertIsNone(sure["mask_item"])  # ninjutsu SS contra sensoriamento A: quem está 2+ acima não perde (NSM §32 v3.3)


class _StealthSheets(NarutoSheetCase):
    """O jōnin genérico INT 20 e o Shin, com os atalhos de ficha e de teste (sem testes próprios)."""

    def setUp(self):
        super().setUp()
        self.put("npc_jonin", {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16},
                 {"furtividade": "A", "sensoriamento": "A", "doton": "A"}, traits=[])

    def put(self, cid, attrs, discs, traits=(), conditions=(), affinity=None):
        sheet = {"id": cid, "kind": "npc", "status": "alive",
                 "profile": {"name": f"Jōnin {cid}", "race": "race_humano", "sex": "m", "appearance": "x"},
                 "stats": {"attributes": attrs, "hp": {"current": 400, "max": 400},
                           "mana": {"current": 300, "max": 300, "category": "alta", "control": "bom"}, "ac": 30},
                 "abilities": {"disciplines": discs, "sword": {"school": None, "rank": None}, "traits": list(traits), "techniques": []},
                 "inventory": {"carried": [], "equipped": {}}, "location": None, "conditions": list(conditions), "injuries": []}
        if affinity:
            sheet["abilities"]["affinity"] = affinity
        (self.c.root / "entities" / "characters" / f"{cid}.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.c = Campaign.open("sonda")

    def hide(self, **kw):
        return checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_jonin", skill=kw.pop("skill", "furtividade"),
                                rng=lambda s: 10, **kw)


class NarutoStealthChannelsTest(_StealthSheets):
    """Achado DEV shaka T000026–T000029, o caminho 2 do autor (2026-12-30): a furtividade é domínio (mãos leves é dela); quem
    procura o corpo soma 10 + INT + a própria furtividade; o sentido de clã é +5 no canal dele; o sensoriamento fica só no
    chakra, e o que vem do dōjutsu só com o olho aberto; névoa, escuridão e fumaça tiram 5 da vista, não do faro. Fichas
    genéricas: um jōnin INT 20 e um genin; nada de campanha."""

    def test_the_body_is_found_with_esp_and_stealth_never_the_sensing(self):
        res = self.hide()
        self.assertEqual(res["roll"]["dc"], 10 + 18 + 6)  # ESP 18 (P-14; era a INT 20) + furtividade A: o sensoriamento A não entra
        self.assertEqual(res["roll"]["modifier"], 13)  # AGI 13, sem furtividade na ficha
        sheet = self.c.character("pc_shin")
        sheet["abilities"]["disciplines"]["furtividade"] = "B"
        (self.c.root / "entities" / "characters" / "pc_shin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(self.hide()["roll"]["modifier"], 13 + 4)  # a furtividade se treina
        self.assertEqual(self.hide(skill="maos_leves")["roll"]["modifier"], 13 + 4)  # mãos leves é da furtividade

    def test_the_sensing_skill_does_not_find_the_body(self):
        with self.assertRaises(Exception) as ctx:
            checks.run_check(self.c, "npc_jonin", None, "vs:pc_shin", skill="percepcao", rng=lambda s: 10)
        self.assertEqual(ctx.exception.code, "SKILL_CHANNEL")

    def test_the_nose_adds_five_and_a_strong_smell_takes_it(self):
        self.put("npc_jonin", {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}, {"furtividade": "A"},
                 traits=[{"id": "faro", "kind": "sense", "sense": "faro", "name": "Faro", "passive": True}])
        self.assertEqual(self.hide()["roll"]["dc"], 39)  # ESP 18 (P-14)
        self.assertEqual(self.hide(sem_faro="o perfume da gueixa")["roll"]["dc"], 34)  # ESP 18 (P-14)
        self.assertEqual(self.hide(skill="maos_leves")["roll"]["dc"], 34)  # ESP 18 (P-14); o faro não vê a mão

    def test_mist_takes_five_from_the_eye_not_from_the_nose(self):
        self.assertEqual(self.hide(encoberto=True)["roll"]["dc"], 29)  # ESP 18 (P-14)
        self.put("npc_jonin", {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}, {"furtividade": "A"},
                 traits=[{"id": "faro", "kind": "sense", "sense": "faro", "name": "Faro", "passive": True}])
        self.assertEqual(self.hide(encoberto=True)["roll"]["dc"], 39)  # ESP 18 (P-14); a névoa do Zabuza contra os ninken

    def test_the_dojutsu_counts_only_open(self):
        eye = [{"id": "sharingan", "kind": "sense", "sense": "sharingan", "name": "Sharingan", "passive": True}]
        self.put("npc_jonin", {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16},
                 {"furtividade": "A", "sensoriamento": "A"}, traits=eye)
        self.assertEqual(self.hide(skill="maos_leves")["roll"]["dc"], 34)  # ESP 18 (P-14); coberto pela bandana
        sup = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_jonin", skill="suprimir_chakra", rng=lambda s: 10)
        self.assertEqual(sup["opponent_roll"]["modifier"], 18)  # ESP 18 (P-14); o sensoriamento A pelo olho fechado soma 0
        self.assertIn("dojutsu_ativo", sup["provenance"])
        self.put("npc_jonin", {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16},
                 {"furtividade": "A", "sensoriamento": "A"}, traits=eye, conditions=[{"id": "dojutsu_ativo"}])
        self.assertEqual(self.hide(skill="maos_leves")["roll"]["dc"], 39)  # ESP 18 (P-14); aberto: lê o movimento
        self.assertEqual(self.hide()["roll"]["dc"], 34)  # ESP 18 (P-14); mas não vê o corpo escondido
        sup = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_jonin", skill="suprimir_chakra", rng=lambda s: 10)
        self.assertEqual(sup["opponent_roll"]["modifier"], 24)  # ESP 18 + A (P-14)

    def test_the_sensor_always_senses_and_old_sheets_keep_it(self):
        sup = checks.run_check(self.c, "pc_shin", None, "vs:npc_jonin", skill="suprimir_chakra", rng=lambda s: 10)
        self.assertEqual(sup["opponent_roll"]["modifier"], 24)  # ESP 18 + A (P-14); ficha sem sentido de porta: sente como antes

    def test_the_hiding_jutsu_counts_unless_an_open_eye_sees_through(self):
        sheet = self.c.character("pc_shin")
        sheet["abilities"]["disciplines"]["doton"] = "A"
        (self.c.root / "entities" / "characters" / "pc_shin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(self.hide(hiding="doton:cobertura")["roll"]["modifier"], 13 + 6)
        self.assertEqual(self.hide(hiding="doton:camuflagem")["roll"]["modifier"], 13 + 6)
        self.put("npc_jonin", {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}, {"furtividade": "A"},
                 traits=[{"id": "sharingan", "kind": "sense", "sense": "sharingan", "name": "Sharingan", "passive": True}],
                 conditions=[{"id": "dojutsu_ativo"}])
        res = self.hide(hiding="doton:camuflagem")
        self.assertEqual(res["roll"]["modifier"], 13)  # o Sharingan vê a camuflagem de chakra
        self.assertIn("vê através", res["provenance"])
        self.assertEqual(self.hide(hiding="doton:cobertura")["roll"]["modifier"], 13 + 6)  # e não vê através da terra
        with self.assertRaises(Exception) as ctx:
            self.hide(hiding="raiton:cobertura")  # o Shin não tem raiton
        self.assertEqual(ctx.exception.code, "BAD_ARGS")

    def test_the_active_search_uses_the_sense_as_advantage(self):
        self.put("npc_jonin", {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}, {"furtividade": "A"},
                 traits=[{"id": "faro", "kind": "sense", "sense": "faro", "name": "Faro", "passive": True}])
        res = checks.run_check(self.c, "npc_jonin", None, "vs:pc_shin", skill="percepcao_corpo", rng=lambda s: 10)
        self.assertEqual((res["roll"]["mode"], res["roll"]["dc"]), ("adv", 10 + 13))  # contra a furtividade passiva dele

    def test_an_unknown_sense_is_refused(self):
        from engine.outside_powers import trait_issues
        bad, _ = trait_issues(self.c.universe, {"id": "x", "name": "X", "sense": "olfato"})
        self.assertTrue(bad)  # fora da lista: recusado no apply (TRAIT_MECHANICS)
        self.assertEqual(trait_issues(self.c.universe, {"id": "f", "name": "F", "sense": "faro"}), ([], []))


class NarutoSageKillingIntentGrappleTest(_StealthSheets):
    """Pop-up da leva 370 (autor, 2026-12-30): o Modo Sábio é estado (ativa; o preço varia) e dá +6 nos dois canais sem
    empilhar; a Intenção de Matar só faz rolar quem está 2+ níveis de domínio abaixo (o engine trava); agarrar e escapar
    somam a arte do corpo dos dois lados. Fichas genéricas."""

    def test_sage_mode_is_a_state_and_counts_only_on(self):
        attrs = {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}
        self.put("npc_jonin", attrs, {"furtividade": "A", "senjutsu": "S"},
                 traits=[{"id": "faro", "kind": "sense", "sense": "faro", "name": "Faro", "passive": True}])
        self.assertEqual(self.hide()["roll"]["dc"], 39)  # sem o modo: o faro (ESP 18, P-14: a percepção era a INT 20)
        self.put("npc_jonin", attrs, {"furtividade": "A", "senjutsu": "S"},
                 traits=[{"id": "faro", "kind": "sense", "sense": "faro", "name": "Faro", "passive": True}],
                 conditions=[{"id": "modo_sabio"}])
        self.assertEqual(self.hide()["roll"]["dc"], 40)  # o maior, não 45 (ESP 18, P-14)
        self.assertEqual(self.hide(encoberto=True)["roll"]["dc"], 40)  # ESP 18 (P-14); sente sem os olhos
        from engine import rules as R
        self.assertEqual(R.effective_attribute(self.c.universe, self.c.character("npc_jonin"), "AGI")[0], 22)  # +4 nos físicos

    def test_entering_sage_mode_keeps_the_sheet_ac_and_the_blow_sees_it(self):
        """P-15, a parte da CA (o autor, 2026-12-30: 'Pode resolver isso da CA'): o +4 da AGI do estado passageiro não
        regrava stats.ac (no código antigo entrar no modo recusava com AC_DERIVED) e a CA sobe na hora do golpe."""
        from engine import rules as R
        from engine.validate import validate_campaign
        attrs = {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}
        self.put("npc_jonin", attrs, {"senjutsu": "S"})
        before = checks.run_check(Campaign.open("sonda"), "pc_shin", "FOR", "ac:npc_jonin", rng=lambda s: 10)["roll"]["dc"]
        codes = lambda c: sorted(e.code for e in validate_campaign(c).errors if "npc_jonin" in str(e))
        plain = codes(Campaign.open("sonda"))
        self.put("npc_jonin", attrs, {"senjutsu": "S"}, conditions=[{"id": "modo_sabio"}])
        c = Campaign.open("sonda")
        self.assertEqual(codes(c), plain)  # nada de AC_DERIVED
        res = checks.run_check(c, "pc_shin", "FOR", "ac:npc_jonin", rng=lambda s: 10)
        self.assertEqual(res["roll"]["dc"] - before, R.modifier(c.universe, 22) - R.modifier(c.universe, 18))
        self.assertIn("estado: AGI 18 → 22", res["provenance"])

    def test_sage_mode_raises_the_vitality_and_the_jutsu_rank(self):
        """P-15 (o autor, 2026-12-30: 'Pode fazer o Vit e o rank'; NSM §25: '+4 em todos os atributos físicos', 'jutsu
        ganham +1 rank efetivo'): o VIT entra nos físicos (P-14) sem regravar o PV, e o cast sobe um rank."""
        from engine import rules as R
        from engine.validate import validate_campaign
        attrs = {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}
        self.put("npc_jonin", attrs, {"katon": "C", "senjutsu": "S"}, affinity=["katon"])
        plain = magic.plan_cast(Campaign.open("sonda"), "npc_jonin", "katon", "C")["cast"]["effective_rank"]
        codes = lambda c: sorted(e.code for e in validate_campaign(c).errors if "npc_jonin" in str(e))
        before = codes(Campaign.open("sonda"))
        self.put("npc_jonin", attrs, {"katon": "C", "senjutsu": "S"}, conditions=[{"id": "modo_sabio"}], affinity=["katon"])
        c = Campaign.open("sonda")
        self.assertEqual([R.effective_attribute(c.universe, c.character("npc_jonin"), a)[0] for a in ("FOR", "AGI", "VIT")], [18, 22, 18])
        self.assertEqual(codes(c), before)  # nada de HP_DERIVED
        cast = magic.plan_cast(c, "npc_jonin", "katon", "C")
        self.assertEqual((plain, cast["cast"]["effective_rank"]), ("C", "B"))
        self.assertIn("+ 1 rank modo_sabio", str(cast))  # a procedência diz de onde veio o rank

    def test_sage_mode_senses_chakra_with_plus_six_even_with_the_eye_closed(self):
        attrs = {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}
        eye = [{"id": "sharingan", "kind": "sense", "sense": "sharingan", "name": "Sharingan", "passive": True}]
        self.put("npc_jonin", attrs, {"sensoriamento": "A"}, traits=eye, conditions=[{"id": "modo_sabio"}])
        sup = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "vs:npc_jonin", skill="suprimir_chakra", rng=lambda s: 10)
        self.assertEqual(sup["opponent_roll"]["modifier"], 18 + 6 + 6)  # ESP 18 (P-14)
        res = checks.run_check(Campaign.open("sonda"), "npc_jonin", None, "mundo:B", skill="percepcao", rng=lambda s: 10)
        self.assertEqual(res["roll"]["modifier"], 18 + 6 + 6)  # ESP 18 (P-14)

    def test_killing_intent_freezes_only_two_levels_below(self):
        attrs = {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}
        self.put("npc_jonin", attrs, {"ninjutsu": "S"})
        self.put("npc_par", attrs, {"ninjutsu": "A"})
        with self.assertRaises(Exception) as ctx:
            checks.run_check(Campaign.open("sonda"), "npc_par", None, "passive:npc_jonin:ESP:ninjutsu", skill="vontade",
                             intent="npc_jonin", rng=lambda s: 10)
        self.assertEqual(ctx.exception.code, "KI_NO_FREEZE")  # A diante de S: sente, não congela
        res = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "passive:npc_jonin:ESP:ninjutsu", skill="vontade",
                               intent="npc_jonin", rng=lambda s: 10)
        self.assertIn("a falha vomita ou desmaia", res["provenance"])  # katon C diante de S: 3 abaixo (Sasuke e o Orochimaru)
        self.put("npc_par", attrs, {"ninjutsu": "B"})
        res = checks.run_check(Campaign.open("sonda"), "npc_par", None, "passive:npc_jonin:ESP:ninjutsu", skill="vontade",
                               intent="npc_jonin", rng=lambda s: 10)
        self.assertIn("a falha congela", res["provenance"])  # B diante de S: 2 abaixo
        with self.assertRaises(Exception) as bad:
            checks.run_check(Campaign.open("sonda"), "pc_shin", None, "passive:npc_par:ESP:ninjutsu", skill="vontade",
                             intent="npc_jonin", rng=lambda s: 10)
        self.assertEqual(bad.exception.code, "BAD_ARGS")

    def test_killing_intent_names_who_in_the_scene_did_not_roll(self):
        """Achado shaka T000098: o Zabuza (A) soltou a intenção de matar, o Mestre rolou só o Tazuna e a Sakura (C, 2 abaixo)
        ficou sem o teste; o apply avisa quem em cena está 2+ níveis abaixo e não rolou, e não pede o dado a quem fica a um."""
        from engine.checks import check_killing_intent
        from engine.errors import Report
        attrs = {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}
        self.put("npc_jonin", attrs, {"ninjutsu": "S"})
        self.put("npc_par", attrs, {"ninjutsu": "A"})
        res = checks.run_check(Campaign.open("sonda"), "pc_shin", None, "passive:npc_jonin:ESP:ninjutsu", skill="vontade",
                               intent="npc_jonin", rng=lambda s: 10)
        turn = {"rolls": [{"actor": "pc_shin", "provenance": res["provenance"]}],
                "scene": {"present": ["pc_shin", "npc_jonin", "npc_par"]}}
        rep = Report()
        check_killing_intent(Campaign.open("sonda"), turn, rep)
        self.assertEqual(rep.warnings, [])  # o A fica a um nível do S: sente, sem dado
        self.put("npc_par", attrs, {"ninjutsu": "B"})
        check_killing_intent(Campaign.open("sonda"), turn, rep)
        self.assertEqual([w["code"] for w in rep.warnings], ["KI_UNROLLED"])
        self.assertIn("npc_par (B, 2 abaixo de S)", rep.warnings[0]["message"])

    def test_grapple_adds_the_body_art_on_both_sides(self):
        attrs = {"FOR": 14, "AGI": 18, "VIT": 14, "INT": 20, "ESP": 18, "CAR": 16}
        self.put("npc_jonin", attrs, {"ninjutsu": "A"})
        res = self.hide(skill="agarrar")
        self.assertEqual((res["roll"]["modifier"], res["roll"]["dc"]), (11 + 1, 10 + 18))  # goken D +1; escapa pela AGI, a maior
        sheet = self.c.character("npc_jonin")
        sheet["abilities"]["sword"] = {"school": "goken", "rank": "S"}
        (self.c.root / "entities" / "characters" / "npc_jonin.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(self.hide(skill="agarrar")["roll"]["dc"], 10 + 18 + 8)
        self.assertEqual(self.hide(skill="agarrar", resist="agarrar")["roll"]["dc"], 10 + 14 + 8)
