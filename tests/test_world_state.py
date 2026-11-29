"""Integridade do World State: invariantes que o engine não deixa quebrar.

Cada classe cita a regra protegida (SM = Sistema Mestre v7.8,
universes/mushoku_tensei/source/). Cada checagem tem o caso que reprova e
o caso que passa.
"""

from __future__ import annotations

import unittest

from support import PC, START_DAY, SandboxCase, character, create, op

from engine import turns as turns_mod

from engine.campaign import Campaign
from engine.validate import validate_campaign

PCF = f"entities/characters/{PC}.json"


class PoolsAndSheetTest(SandboxCase):
    def test_pools_never_exceed_max_or_go_negative(self):
        self.assert_refused("POOL_OVER_MAX", state_changes=[op("rules", "inc", PCF, "stats.hp.current", 5)])
        self.assert_refused("POOL_NEGATIVE", state_changes=[op("rules", "inc", PCF, "stats.mana.current", -101)])
        self.play(state_changes=[op("rules", "inc", PCF, "stats.mana.current", -100)])
        self.assertEqual(self.char()["stats"]["mana"]["current"], 0)

    def test_hp_zero_without_dying_condition_warns(self):
        res = self.play(state_changes=[op("rules", "set", PCF, "stats.hp.current", 0)])
        self.assertIn("HP_ZERO", [w["code"] for w in res["warnings"]])
        res = self.play(state_changes=[op("rules", "append", PCF, "conditions", {"id": "morrendo", "since_turn": "T000003"})])
        self.assertNotIn("HP_ZERO", [w["code"] for w in res["warnings"]])

    def test_ranks_and_locations_must_exist(self):
        self.assert_refused("BAD_RANK", state_changes=[op("rules", "set", PCF, "abilities.disciplines.fogo", "lendario")])
        self.assert_refused("BAD_RANK", state_changes=[op("rules", "set", PCF, "guild.rank", "Z")])
        self.assert_refused("REF", state_changes=[op("rules", "set", PCF, "location", "loc_atlantida")])
        self.play(state_changes=[op("rules", "set", PCF, "location", "loc_roa")])  # local canônico vale

    def test_character_needs_physical_description(self):
        bad = character("npc_sem_rosto")
        bad["profile"]["appearance"] = ""
        self.assert_refused("SCHEMA", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_sem_rosto.json", bad)])


class ManaMaturationTest(SandboxCase):
    """SM §18 / MT-CAN-02: a mana máxima trava na maturação (12 anos)."""

    def test_adult_mana_is_locked(self):
        self.assert_refused("MANA_LOCKED", state_changes=[op("rules", "inc", PCF, "stats.mana.max", 50)])

    def test_registered_trait_can_justify_growth(self):
        self.play(state_changes=[op("rules", "append", PCF, "abilities.traits",
                                    {"id": "trait_reservatorio", "name": "Reservatório desperto", "last_relevant_turn": None, "narrative_only": True})])
        self.play(state_changes=[op("rules", "inc", PCF, "stats.mana.max", 50, reason="trait:trait_reservatorio")])
        self.assertEqual(self.char()["stats"]["mana"]["max"], 150)
        self.assert_refused("MANA_LOCKED", state_changes=[op("rules", "inc", PCF, "stats.mana.max", 50, reason="trait:trait_falso")])

    def test_sheet_follows_a_revised_category_table(self):
        """T-042 (2026-11-29): a Grande foi de 200 a 300; a ficha adulta acompanha a tabela no valor exato, sem trocar a categoria."""
        cats = self.u.rules("magic")["mana_categories"]
        self.play(state_changes=[op("rules", "set", PCF, "stats.mana.category", "grande")])
        self.assert_refused("MANA_LOCKED", state_changes=[op("rules", "set", PCF, "stats.mana.max", cats["grande"] + 1)])
        self.assert_refused("MANA_LOCKED", state_changes=[op("rules", "set", PCF, "stats.mana.category", "enorme"),
                                                           op("rules", "set", PCF, "stats.mana.max", cats["enorme"])])
        self.play(state_changes=[op("rules", "set", PCF, "stats.mana.max", cats["grande"])])
        self.assertEqual(self.char()["stats"]["mana"]["max"], cats["grande"])

    def test_child_mana_still_grows(self):
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_crianca.json", character("npc_crianca", birth=(442, "verao", 1)))])
        self.play(intent={"type": "train.magic"},
                  state_changes=[op("rules", "inc", "entities/characters/npc_crianca.json", "stats.mana.max", 10)])


class TutorTest(SandboxCase):
    """SM §36 + decisão do autor (rules/progression.json#tutor): Santo+ exige feito de demonstração; tutor é bônus."""

    def setUp(self):
        super().setUp()
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_rei_agua.json", character("npc_rei_agua", disciplines={"agua": "rei"})),
            create("rules", "entities/characters/npc_santa_agua.json", character("npc_santa_agua", disciplines={"agua": "santo"}))])

    def promote(self, reason=None):
        extra = {"reason": reason} if reason else {}
        return [op("rules", "set", PCF, "abilities.disciplines.agua", "santo", **extra)]

    def test_promotion_needs_a_feat_even_with_tutor(self):
        self.assert_refused("PROMOTION_FEAT", intent={"type": "train.magic"}, state_changes=self.promote())
        self.assert_refused("PROMOTION_FEAT", intent={"type": "train.magic"}, state_changes=self.promote("tutor:npc_rei_agua"))

    def test_self_taught_feat_is_enough(self):
        self.play(intent={"type": "train.magic"}, state_changes=self.promote("marco:derrotou o Rei Hidra sozinha"))
        self.assertEqual(self.char()["abilities"]["disciplines"]["agua"], "santo")

    def test_cited_tutor_must_be_above(self):
        self.assert_refused("TUTOR_RANK", intent={"type": "train.magic"},
                            state_changes=self.promote("marco:feito diante da banca; tutor:npc_santa_agua"))
        self.play(intent={"type": "train.magic"}, state_changes=self.promote("marco:feito diante da banca; tutor:npc_rei_agua"))

    def test_approved_retcon_corrects_the_sheet(self):
        # /retcon aprovado corrige a ficha da criação sem feito; fora de meta.retcon a mesma reason não serve
        self.assert_refused("PROMOTION_FEAT", intent={"type": "train.magic"}, state_changes=self.promote("retcon:build"))
        self.play(intent={"type": "meta.retcon"}, relevant=False, state_changes=self.promote("retcon:build abaixo do conceito"))

    def test_below_santo_needs_no_feat(self):
        self.play(intent={"type": "train.magic"}, state_changes=[op("rules", "set", PCF, "abilities.disciplines.agua", "avancado")])


class GuildPromotionTest(SandboxCase):
    """SM §22 + rules/guild.json#promotion.fast_track: rank de guilda sobe pela contagem ou por decisão de um NPC da guilda."""

    def rank(self, value, reason=None):
        extra = {"reason": reason} if reason else {}
        return [op("rules", "set", PCF, "guild.rank", value, **extra)]

    def test_no_count_no_guild_npc_is_refused(self):
        self.assert_refused("GUILD_PROMOTION", intent={"type": "social.guild"}, state_changes=self.rank("D"))
        self.assert_refused("GUILD_PROMOTION", intent={"type": "social.guild"}, state_changes=self.rank("C", "guilda:npc_bruno"))

    def test_count_or_consecutive_promotes(self):
        self.play(intent={"type": "social.guild"}, state_changes=[op("rules", "set", PCF, "guild.consecutive", 5)])
        self.play(intent={"type": "social.guild"}, state_changes=self.rank("D"))

    def test_fast_track_needs_a_report(self):
        self.assert_refused("GUILD_PROMOTION", intent={"type": "social.guild"}, state_changes=self.rank("D", "guilda:npc_bruno; relatório"))
        self.play(intent={"type": "social.guild"}, state_changes=[op("rules", "set", PCF, "guild.completed", {"E": 1})])
        self.play(intent={"type": "social.guild"}, state_changes=self.rank("D", "guilda:npc_bruno; relatório do porão"))


class DeathTest(SandboxCase):
    """SM §1, §15: a morte é permanente (salvo cura de rank Deus ou /retcon aprovado)."""

    BRUNO = "entities/characters/npc_bruno.json"

    def test_dead_stay_dead(self):
        self.play(intent={"type": "combat.attack"}, state_changes=[op("rules", "set", self.BRUNO, "status", "dead")],
                  events=[{"type": "death", "summary": "Bruno cai na ponte", "actors": ["npc_bruno"], "location": "loc_vila",
                           "importance": 8}])
        self.assert_refused("DEATH_PERMANENT", state_changes=[op("rules", "set", self.BRUNO, "status", "alive")])
        self.play(intent={"type": "meta.retcon"},
                  state_changes=[op("gm", "set", self.BRUNO, "status", "alive", reason="retcon:jogador aprovou desfazer a queda")])
        self.assertEqual(self.char("npc_bruno")["status"], "alive")


class QuestTest(SandboxCase):
    """SM §21: aceitar quest até um rank acima do próprio."""

    def test_accept_within_rank(self):
        self.play(intent={"type": "quest.accept"}, state_changes=[
            op("rules", "set", "quests/quest_ratos.json", "status", "accepted"),
            op("rules", "set", "quests/quest_ratos.json", "accepted_by", PC)])
        self.assertEqual(self.load("quests/quest_ratos.json")["accepted_by"], PC)

    def test_accept_above_rank_is_refused(self):
        self.play(intent={"type": "creation.quest"}, state_changes=[create("rules", "quests/quest_ogro.json", {
            "id": "quest_ogro", "title": "Ogro na ponte", "type": "guild", "rank": "C", "giver": "npc_bruno", "status": "open",
            "accepted_by": None, "objectives": [{"id": "o1", "text": "derrotar o ogro", "done": False}],
            "briefing": "ogro cobra pedágio na ponte; prova: a clava"})])
        self.assert_refused("QUEST_RANK", state_changes=[op("rules", "set", "quests/quest_ogro.json", "accepted_by", PC)])

    def test_quest_status_is_an_enum(self):
        self.assert_refused("SCHEMA", state_changes=[op("rules", "set", "quests/quest_ratos.json", "status", "quase")])


class PoliticsAndFaunaTest(SandboxCase):
    def test_hostile_faction_must_be_on_the_political_map(self):
        """SM §30: facção nova entra no mapa político antes de agir contra o PC."""
        hostile = {"type": "faction", "summary": "Mercenários sem bandeira atacam Ana", "actors": [], "location": "loc_vila",
                   "faction": "fac_mercenarios", "hostile_to": PC, "importance": 5}
        self.assert_refused("POLITICAL_DISCIPLINE", events=[hostile])
        self.play(events=[dict(hostile, faction="fac_guarda", summary="A guarda prende Ana por engano")])

    def test_faction_clock_lives_in_clocks_or_the_political_map(self):
        """don_asura T000199: 'set clock.filled' na ficha da facção criou um relógio que o tick nunca anda."""
        self.assert_refused("FACTION_CLOCK_KEY",
                            state_changes=[op("world", "set", "entities/factions/fac_guarda.json", "clock.filled", 3)])
        self.play(state_changes=[op("world", "set", "entities/factions/fac_guarda.json", "clocks[0].filled", 1)])

    def test_fauna_band(self):
        """SM §45: monstro acima da faixa da região exige causa registrada."""
        wolf = {"type": "encounter", "summary": "Um urso-coruja ataca", "actors": [PC], "location": "loc_vila", "importance": 4}
        self.assert_refused("FAUNA_BAND", events=[dict(wolf, creature_rank="C")])  # Asura: E–D
        self.play(events=[dict(wolf, creature_rank="C", cause="fugiu de um circo ambulante")])
        self.play(events=[dict(wolf, creature_rank="C", location="loc_mata")])  # faixa local E–C
        self.assert_refused("FAUNA_BAND", events=[dict(wolf, creature_rank="B", location="loc_mata")])

    def test_local_fauna_band_in_the_rules_shape_and_malformed(self):
        """Achado dante_silbern T000039: fauna_band {"min": "D", "max": "S"} (o formato de rules/fauna.json#bands) passou
        no validate e derrubou o encontro com ValueError ('max' is not in list). Os dois formatos valem; faixa malformada
        recusa com o formato esperado, sem exceção."""
        loc = {"id": "loc_covil", "name": "Covil do Teste", "kind": "ermo", "parent": "loc_fittoa"}
        self.play(intent={"type": "creation.world"},
                  state_changes=[create("world", "world/locations/loc_covil.json", dict(loc, fauna_band={"min": "D", "max": "S"}))])
        spider = {"type": "encounter", "summary": "A aranha desce da teia", "actors": [PC], "location": "loc_covil",
                  "creature_rank": "A", "importance": 4}
        self.play(events=[spider])
        for bad in ({"min": "D", "max": "Z"}, ["S", "D"], ["D"]):
            self.assert_refused("FAUNA_BAND_FORMAT", state_changes=[op("world", "set", "world/locations/loc_covil.json",
                                                                       "fauna_band", bad)], events=[spider])


    def test_common_venue_needs_a_proper_name(self):
        """Achado dante_silbern T000139: 'Salão da casa de prazer em Ars' soou como a única casa da cidade. Um local que é um de
        muitos (rules/narration.json#place_names.common_venues) só com tipo + nomes da cadeia avisa LOC_GENERIC_NAME na
        criação ou troca do nome. Medido em 2026-11-06: 1 aviso em 53 nomes das duas mesas, 0 falso positivo; o lugar único
        (guilda, palácio) e o nome próprio passam."""
        warns = lambda res: [w for w in res["warnings"] if w["code"] == "LOC_GENERIC_NAME"]  # noqa: E731
        base = {"kind": "edificio", "parent": "loc_vila", "fauna_band": None}
        res = self.play(intent={"type": "creation.world"}, state_changes=[
            create("world", "world/locations/loc_casa_v.json", dict(base, id="loc_casa_v", name="Salão da casa de prazer na Vila de Teste")),
            create("world", "world/locations/loc_guilda_v.json", dict(base, id="loc_guilda_v", name="Guilda de Aventureiros da Vila de Teste")),
            create("world", "world/locations/loc_tav_v.json", dict(base, id="loc_tav_v", name="Taverna do Candeeiro"))])
        self.assertEqual([w["message"].split(":")[0] for w in warns(res)], ["loc_casa_v"])
        self.assertIn("nome próprio", warns(res)[0]["message"])
        res = self.play(state_changes=[op("world", "set", "world/locations/loc_casa_v.json", "name", "Lanterna Vermelha")])
        self.assertEqual(warns(res), [])
        res = self.play(state_changes=[op("world", "set", "world/locations/loc_tav_v.json", "name", "Taverna da Vila de Teste")])
        self.assertEqual(len(warns(res)), 1, "a troca de nome também confere")
        res = self.play(state_changes=[op("world", "set", "world/locations/loc_tav_v.json", "fauna_band", None)])
        self.assertEqual(warns(res), [], "só na criação ou troca do nome: o aviso não se repete a cada turno")


def power(pid: str, scale: str, **extra) -> dict:
    """Poder do mapa político com a ficha inteira (rosto, ferida, relógio com o 'se ninguém impedir')."""
    return {"id": pid, "name": pid, "scale": scale, "capital": "loc_asura", "population": None, "relation_to_pc": "unaware",
            "agenda": "a cadeira do conselho antes do inverno", "face": "Darius", "wound": "perdeu o pai para a corte",
            "clock": {"name": "Votos comprados", "segments": 2, "filled": 0, "cadence_days": 7, "next_tick_day": START_DAY + 7,
                      "on_complete": "o conselho muda de mãos"}, **extra}


class WorldLayersTest(SandboxCase):
    """Decisão do autor (2026-11-01, recado nº 1 do Designer §1): o mundo existe em camadas desde a criação. O mapa político
    tem scale fixo, um poder de reino e um de mundo, e cada poder com rosto, ferida e relógio (rules/domain.json)."""

    def world(self, powers: list) -> dict:
        return {"intent": {"type": "creation.world"}, "player_input": "", "resolution": "mundo da campanha",
                "state_changes": [op("world", "set", "world/political_map.json", "powers", powers)]}

    def test_creation_with_only_houses_is_refused(self):
        self.assert_refused("WORLD_LAYERS", **self.world([power("fac_casa", "feudo"), power("fac_vizinha", "feudo")]))
        self.assert_refused("WORLD_LAYERS", **self.world([power("fac_casa", "feudo"), power("pot_asura", "reino"),
                                                          power("pot_milis", "mundo", wound="")]))
        self.play(**self.world([power("fac_casa", "feudo"), power("pot_asura", "reino"), power("pot_milis", "mundo")]))

    def test_old_map_warns_and_scale_is_fixed(self):
        self.assertNotIn("WORLD_LAYERS", validate_campaign(self.reopen()).warning_codes())  # o mundo de teste já é em camadas
        self.c.write_now("world/political_map.json", {"powers": [
            {"id": "fac_guarda", "name": "Guarda", "scale": "cidade", "relation_to_pc": "neutral", "agenda": "a estrada"},
            {"id": "pot_asura", "name": "Asura", "scale": "reino", "relation_to_pc": "unaware", "agenda": "a coroa"}]})
        warns = {w["code"]: w["message"] for w in validate_campaign(self.reopen()).warnings}
        self.assertIn("nenhum poder de mundo", warns["WORLD_LAYERS"])
        self.assertIn("fac_guarda sem face, wound;", warns["WORLD_LAYERS"])  # facção: o relógio é o dela (clk_patrulha)
        self.assertIn("pot_asura sem face, wound, clock", warns["WORLD_LAYERS"])
        self.assert_refused("SCHEMA", state_changes=[op("world", "set", "world/political_map.json", "powers",
                                                        [power("fac_guarda", "vila")])])

    def test_pc_house_is_exempt(self):
        """[DEV] do Designer liberado pelo autor (05/11, dante T000119): a casa que o PC lidera não pede rosto, ferida nem
        relógio; o 'se ninguém impedir' nela decidiria pelo PC (AGENTS.md §13.6)."""
        house = {"id": "fac_casa_pc", "name": "Casa do PC", "kind": "casa", "agenda": "o império", "members": [PC], "clocks": [],
                 "sovereignty": {"kind": "soberana", "justification": "fundada pelo PC"}, "leader": "npc_outro"}
        self.c.write_now("entities/factions/fac_casa_pc.json", house)
        self.c.write_now("world/political_map.json", {"powers": [power("pot_asura", "reino"), power("pot_milis", "mundo"), {
            "id": "fac_casa_pc", "name": "Casa do PC", "scale": "cidade", "relation_to_pc": "devoted", "agenda": "o império"}]})
        warns = {w["code"]: w["message"] for w in validate_campaign(self.reopen()).warnings}
        self.assertIn("fac_casa_pc sem face, wound, clock", warns["WORLD_LAYERS"])  # liderada por outro: é mundo
        self.c.write_now("entities/factions/fac_casa_pc.json", dict(house, leader=PC))
        self.assertNotIn("WORLD_LAYERS", validate_campaign(self.reopen()).warning_codes())

    def test_power_clock_moves_offstage(self):
        self.play(**self.world([power("fac_casa", "feudo"), power("pot_asura", "reino"), power("pot_milis", "mundo")]))
        res = turns_mod.advance_time(self.reopen(), 14 * 1440, kind="world.tick", note="duas semanas")
        clk = {p["id"]: p["clock"] for p in self.load("world/political_map.json")["powers"]}["pot_asura"]
        self.assertEqual((clk["filled"], clk["status"]), (2, "complete"))
        self.assertTrue(any("pot_asura" in p for p in res["world_tick"]["pending"]))
        self.assertEqual([r for r in res["world_tick"]["report"] if r.startswith("⏰ pot_asura")],
                         ["⏰ pot_asura: 'Votos comprados' 1/2", "⏰ pot_asura: 'Votos comprados' 2/2"])  # cada passo, não o fim 2×
        self.assertIn("o conselho muda de mãos", self.reopen().load_text("memory/chronicle.md"))


class DerivedSheetTest(SandboxCase):
    """SM §6 (rules/attributes.json#derived): PV e CA saem da ficha; disciplinas, Touki e traços existem nas tabelas.
    Personagem overpower é overpower pela ficha (atributos, marcos, bênçãos), nunca por número solto."""

    def test_hp_follows_the_formula(self):
        self.assert_refused("HP_DERIVED", state_changes=[op("rules", "set", PCF, "stats.hp.max", 500)])
        # +1 marco físico registrado → 10 + 0 + 2×2 = 14
        self.play(state_changes=[op("rules", "set", PCF, "stats.physical_milestones", 2), op("rules", "set", PCF, "stats.hp.max", 14)])

    def test_blessing_raises_effective_vit_and_hp(self):
        """origins.json#corpo_abencoado: VIT efetiva +4 entra na fórmula do PV."""
        self.assert_refused("HP_DERIVED", state_changes=[
            op("rules", "append", PCF, "abilities.traits", {"id": "corpo_abencoado", "name": "Corpo Abençoado", "last_relevant_turn": None})])
        self.play(state_changes=[
            op("rules", "append", PCF, "abilities.traits", {"id": "corpo_abencoado", "name": "Corpo Abençoado", "last_relevant_turn": None}),
            op("rules", "set", PCF, "stats.hp.max", 16)])  # VIT 14 efetiva → mod 2 → 10 + 4 + 2 (1 marco)

    def test_passive_blessing_is_not_a_paper_blessing(self):
        """Decisão do autor (klein_caelwyn, 2026-10-07): bênção passiva, sempre ligada (Auge Eterno) ou que só dispara numa
        condição que o DM não provoca (Proteção do Patrono, o golpe que mataria), já está valendo, e o DM não inventa
        história para dispará-la. O UNUSED_TRAIT (SM XI-4) fica para a bênção ativa."""
        def unused():
            return {w["message"].split("'")[1] for w in validate_campaign(self.reopen()).warnings if w["code"] == "UNUSED_TRAIT"}
        self.play(state_changes=[op("rules", "append", PCF, "abilities.traits", {"id": i, "name": i, "last_relevant_turn": None,
                                                                            "narrative_only": True})
                                 for i in ("sorte_discreta", "protecao_do_patrono", "auge_eterno")])
        self.assertIn("sorte_discreta", unused())
        self.assertNotIn("protecao_do_patrono", unused())  # passiva no catálogo (origins.json)
        self.assertIn("auge_eterno", unused())  # bênção sob medida: a ficha declara
        self.play(state_changes=[op("rules", "set", PCF, "abilities.traits[id=auge_eterno].passive", True)])
        self.assertNotIn("auge_eterno", unused())

    def test_ac_needs_a_source(self):
        res = self.play(state_changes=[op("rules", "set", PCF, "stats.ac", 40)])
        self.assertIn("AC_UNSOURCED", [w["code"] for w in res["warnings"]])
        armor = {"id": "item_cota", "name": "Cota de malha", "qty": 1, "weight_kg": 10, "value_copper": 900, "ac_bonus": 3, "tags": ["armadura"]}
        res = self.play(state_changes=[op("rules", "set", PCF, "stats.ac", 13), op("rules", "append", PCF, "inventory.carried", armor),
                                       op("rules", "set", PCF, "inventory.equipped.body", "item_cota")])
        self.assertNotIn("AC_UNSOURCED", [w["code"] for w in res["warnings"]])

    def test_new_sheet_is_born_with_the_derived_ac(self):
        """O padre Anselm, copiado da ficha do Otto, nasceu com a CA 12 do
        molde e o AC_UNSOURCED só avisou. Ficha nova nasce no teto derivado (SM §6; rules/attributes.json#derived.ac):
        acima dele, recusa com a conta; ficha que já existia segue no aviso (test_ac_needs_a_source)."""
        anselm = dict(character("npc_anselm"), stats=dict(character("npc_anselm")["stats"], ac=12))
        self.assert_refused("AC_DERIVED", state_changes=[create("rules", "entities/characters/npc_anselm.json", anselm)])
        self.play(state_changes=[create("rules", "entities/characters/npc_anselm.json", character("npc_anselm"))])

    def test_disciplines_touki_and_traits_must_exist(self):
        self.assert_refused("BAD_DISCIPLINE", state_changes=[op("rules", "set", PCF, "abilities.disciplines.gravidade", "iniciante")])
        self.assert_refused("BAD_TOUKI", state_changes=[op("rules", "set", PCF, "abilities.touki", "absoluto")])
        self.assert_refused("TOUKI_RANK", state_changes=[op("rules", "set", PCF, "abilities.touki", "desperto")])  # Ana não tem espada
        self.assert_refused("SCHEMA", state_changes=[op("rules", "append", PCF, "abilities.traits", {"name": "sem id"})])

    def test_rank_sets_an_hp_floor(self):
        """SM §34 (abaixo, vencer exige plano ou milagre): sem piso, Santo de PV 10 cai com 1,6 feitiços de quem está 2 ranks
        abaixo. Piso = PV mínimo da ameaça equivalente (rules/attributes.json#derived.hp_max.rank_floor; bench_escala P6)."""
        F = "entities/characters/npc_santa.json"
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", F, character("npc_santa", disciplines={"agua": "santo"})),
            create("rules", "entities/characters/npc_imperial.json", character("npc_imperial", sword_rank="imperial")),
            create("rules", "entities/characters/npc_mestre.json", character("npc_mestre", disciplines={"agua": "avancado"}))])

        def below():
            return {w["where"].split("/")[-1]: w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "PV_BELOW_RANK_FLOOR"}

        self.assertEqual(set(below()), {"npc_santa.json", "npc_imperial.json"})  # avançado não tem piso
        self.assertIn("piso 300 do rank imperial", below()["npc_imperial.json"])  # acima do rei vale o piso do rei
        self.play(state_changes=[op("rules", "set", F, "stats.hp.max", 160), op("rules", "set", F, "stats.hp.current", 160)])
        self.assertNotIn("npc_santa.json", below())
        self.assert_refused("HP_DERIVED", state_changes=[op("rules", "set", F, "stats.hp.max", 100)])  # nem fórmula nem piso

    def test_superhuman_attribute_asks_for_casual_feat_images(self):
        """SM §6 ('atributo 25+ narrado com feitos de faixa 18–20 é nerf'; rules/attributes.json#casual_feats): atributo na
        faixa sobre-humana pede 2–3 imagens de feito casual, que o check mostra quando não rola (bench_escala P3)."""
        def missing():
            return [w["code"] for w in validate_campaign(self.reopen()).warnings].count("CASUAL_FEATS_MISSING")

        self.assertEqual(missing(), 0)  # CAR 10: gente comum
        self.play(state_changes=[op("rules", "set", PCF, "stats.attributes.CAR", 22)])
        self.assertEqual(missing(), 1)
        self.play(state_changes=[op("rules", "set", PCF, "stats.casual_feats", {"CAR": ["a sala para quando ela fala"]})])
        self.assertEqual(missing(), 1)  # uma imagem só não basta
        self.play(state_changes=[op("rules", "append", PCF, "stats.casual_feats.CAR", "o guarda abre o portão sem perguntar")])
        self.assertEqual(missing(), 0)

        def stale():  # decisão do autor de 2026-11-22: a imagem grava a faixa em que foi escrita (casual_feats.band_rule)
            return [w["code"] for w in validate_campaign(self.reopen()).warnings].count("CASUAL_FEATS_STALE")
        self.assertEqual(stale(), 1)  # sem faixa gravada
        self.play(state_changes=[op("rules", "set", PCF, "stats.casual_feats_band", {"CAR": "sobre-humano (herói de era)"})])
        self.assertEqual(stale(), 0)
        self.play(state_changes=[op("rules", "set", PCF, "stats.attributes.CAR", 27)])
        self.assertEqual(stale(), 1)  # subiu a 'monstro vivo': as imagens de herói ficam abaixo

        def codes():
            return [w["code"] for w in validate_campaign(self.reopen()).warnings]
        self.assertIn("CASUAL_FEATS_BY_SKILL", codes())  # a lista antiga do CAR: separar por perícia (leva do Carisma, 29/11)
        two = ["a", "b"]
        self.play(state_changes=[op("rules", "set", PCF, "stats.casual_feats.CAR", {"persuasao": two, "enganacao": two})])
        self.assertEqual(missing(), 1)  # por perícia, falta intimidacao e presenca
        self.assertNotIn("CASUAL_FEATS_BY_SKILL", codes())
        self.play(state_changes=[op("rules", "merge", PCF, "stats.casual_feats.CAR", {"intimidacao": two, "presenca": two})])
        self.assertEqual((missing(), stale()), (0, 1))  # a faixa gravada é de herói e o CAR é 27: a velha avisa igual

    def test_mana_category_matches_the_pool(self):
        res = self.play(state_changes=[op("rules", "set", PCF, "stats.mana.category", "calamidade")])
        self.assertIn("MANA_CATEGORY", [w["code"] for w in res["warnings"]])


class MonsterTest(SandboxCase):
    """SM §35 (Justiça Absoluta) e §45: monstro tem espécie, não raça; PV, CA, ataque e dano saem do rank de guilda."""

    def wolf(self, **monster):
        w = character("npc_lobo", name="Lobo cinzento", hp=30, mana=(0, 0), location="loc_mata")
        w["profile"]["race"] = None
        w["stats"]["ac"] = 13
        w["monster"] = {"guild_rank": "D", "species": "lobo_cinzento", "attack": 4, "damage": "1d8+2", **monster}
        return w

    def spawn(self, w, cid="npc_lobo"):
        w = dict(w, id=cid)
        return {"intent": {"type": "combat.start"}, "state_changes": [create("world", f"entities/characters/{cid}.json", w)]}

    def test_monster_needs_species_not_race(self):
        res = self.play(**self.spawn(self.wolf()))
        self.assertNotIn("UNKNOWN_RACE", [w["code"] for w in res["warnings"]])
        self.assert_refused("SCHEMA", **self.spawn(self.wolf(species=None), "npc_lobo_2"))

    def test_hp_outside_the_rank_band_is_refused(self):
        big = self.wolf()
        big["stats"]["hp"] = {"current": 100, "max": 100}
        self.assert_refused("MONSTER_STATS", **self.spawn(big))  # D: 20–45
        big["monster"]["stats_reason"] = "alfa da matilha, guardião do celeiro (chefe)"
        self.play(**self.spawn(big))

    def test_ac_attack_and_damage_come_from_the_table(self):
        self.assert_refused("MONSTER_STATS", **self.spawn(self.wolf(attack=9)))
        self.assert_refused("MONSTER_STATS", **self.spawn(self.wolf(damage="3d10")))
        soft = self.wolf()
        soft["stats"]["ac"] = 8
        self.assert_refused("MONSTER_STATS", **self.spawn(soft))

    def test_canonical_species_keeps_its_rank(self):
        coyote = self.wolf(species="creature_pax_coyote")  # bestiário: D
        self.play(**self.spawn(coyote))
        tougher = self.wolf(species="creature_pax_coyote", guild_rank="C", attack=7, damage="2d8+3")
        tougher["stats"]["ac"] = 15
        tougher["stats"]["hp"] = {"current": 60, "max": 60}
        self.assert_refused("MONSTER_RANK", **self.spawn(tougher, "npc_coiote_2"))
        self.assert_refused("CANON_REF", **self.spawn(self.wolf(species="creature_inexistente"), "npc_lobo_3"))


class ValidatorOnDiskTest(SandboxCase):
    """O validador também pega corrupção feita à mão (agente sem Python)."""

    def corrupt(self, rel, mutate):
        c = Campaign.open("teste")
        data = c.load_copy(rel)
        mutate(data)
        c.write_now(rel, data)
        return validate_campaign(self.reopen())

    def test_clock_mismatch(self):
        rep = self.corrupt("world/clock.json", lambda d: d.update(day=d["day"] + 1))
        self.assertIn("CLOCK_MISMATCH", rep.codes())

    def test_event_in_the_future(self):
        rep = self.corrupt("events/S0001.json", lambda d: d["events"][0].update(day=999999))
        self.assertIn("EVENT_FUTURE", rep.codes())

    def test_duplicate_knowledge_id(self):
        def dup(d):
            d["items"].append(dict(d["items"][0]))
        rep = self.corrupt("knowledge/npc_bruno.json", dup)
        self.assertIn("SCHEMA", rep.codes())

    def test_clean_campaign_validates(self):
        rep = validate_campaign(self.reopen())
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(rep.warning_codes(), [])


class StubSheetTest(SandboxCase):
    """Achado klein_caelwyn T000046: Ossian e Benedikt Arnholt foram citados e nunca vistos; para registrar, o GM inventou
    'aparência de espera' e atributos 10. Esboço: só o nome, sem números; não rola nem entra em cena até ser completado."""

    STUB = {"id": "npc_ossian", "kind": "npc", "stub": True, "status": "missing",
            "profile": {"name": "Ossian", "background": "flecheiro da Rua dos Cordoeiros; sumiu em K439"}}

    def test_stub_registers_a_name_without_inventing_numbers(self):
        from engine import checks
        from engine.errors import EngineError

        self.play(intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_ossian.json", self.STUB)])
        c = self.reopen()
        self.assertTrue(validate_campaign(c).ok)
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(c, "npc_ossian", "AGI", "threat:D")
        self.assertEqual(ctx.exception.code, "STUB_SHEET")
        with self.assertRaises(EngineError):
            checks.run_check(c, PC, "INT", "passive:npc_ossian:INT")  # nem como alvo
        self.assert_refused("SCHEMA", state_changes=[op("rules", "set", "entities/characters/npc_ossian.json", "kind", "pc")])

    def test_existing_sheet_becomes_stub_with_nulls(self):
        """Caminho de migração das fichas da campanha: 'stub' true e os números de espera anulados (campo presente com
        null, não ausente) — a auditoria de narração quebrava com aparência null."""
        from engine import narration

        def to_stub(npc):
            f = f"entities/characters/{npc}.json"
            return [op("rules", "set", f, "stub", True), op("rules", "set", f, "profile.appearance", None),
                    op("rules", "set", f, "stats", None)]
        self.assert_refused("STUB_IN_SCENE", intent={"type": "meta.ledger"}, state_changes=to_stub("npc_bruno"))  # já em cena
        self.play(intent={"type": "meta.ledger"}, state_changes=to_stub("npc_davi"))
        c = self.reopen()
        self.assertTrue(validate_campaign(c).ok)
        narration.audit(c)  # não quebra

    def test_first_appearance_completes_the_stub(self):
        self.play(intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_ossian.json", self.STUB)])
        self.assert_refused("STUB_IN_SCENE", scene={"present": [PC, "npc_ossian"]})
        full = character("npc_ossian", name="Ossian", location="loc_vila")
        full["profile"]["appearance"] = "magro, dedos manchados de cola de pena, barba rala"
        full["status"] = "alive"
        full["stub"] = False
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_ossian.json", k, v) for k, v in full.items()],
                  scene={"present": [PC, "npc_ossian"]})
        self.assertFalse(self.reopen().character("npc_ossian")["stub"])

    def test_completing_a_stub_without_stats_is_refused_not_a_crash(self):
        """Rodada esboco_menu_stress (2026-10-06): completar o esboço com 'stub' false e stats ainda null derrubava o
        validate (AttributeError → BAD_INPUT, sem dizer o que faltava). Ficha completa sem números é SCHEMA."""
        self.play(intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_ossian.json", self.STUB)])
        f = "entities/characters/npc_ossian.json"
        self.assert_refused("SCHEMA", intent={"type": "meta.ledger"}, state_changes=[
            op("rules", "set", f, "stub", False), op("rules", "set", f, "status", "alive"), op("rules", "set", f, "stats", None),
            op("rules", "set", f, "profile.race", "race_humano"), op("rules", "set", f, "profile.appearance", "magro, barba rala")])


if __name__ == "__main__":
    unittest.main()
