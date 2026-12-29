"""Regras × JSON: o engine lê os números das tabelas do universo.

Âncoras do Sistema Mestre (SM) conferidas aqui: modificador (SM §6),
bônus de ataque e custo de mana por rank (SM §18, §34), CD de ameaça e
social (SM §35), resolução por escala (SM §34), rank de quest (SM §21),
maturação da mana (SM §18), preço sem o PC (SM §24, Justiça Absoluta).
"""

from __future__ import annotations

import contextlib
import inspect
import io
import itertools
import json
import unittest

from support import PC, SandboxCase, op

from engine import checks, cli, oracle
from engine import turns as turns_mod
from engine.apply import apply_turn
from engine import dice as dice_mod
from engine import rules as R
from engine.errors import EngineError


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


class TablesTest(SandboxCase):
    with_campaign = False

    def test_mana_trace_lasts_longer_the_stronger_the_spell(self):
        """Nenhuma regra dizia quanto dura e como se lê o resto de um feitiço;
        a mesa leu contra a ameaça do rank (o fogo santo ficava MAIS difícil de sentir). Decisão do autor (2026-10-21):
        magic.json#trace, prazo que cresce com o rank (como a aura que fica do D&D 3.5/PF1) e CD pelo terço passado."""
        trace = self.u.rules("magic")["trace"]
        days = [trace["by_rank_days"][r] for r in self.u.ranks]
        self.assertEqual(days, sorted(set(days)))  # todo rank do universo, estritamente crescente
        self.assertEqual([R.threat_dc(self.u, s.split(":")[1], False) for s in trace["sense_dc"]], [10, 15, 21])
        # decisão do autor (2026-10-23): a contida deixa o resto da disciplina hospedeira; o patrono, nenhum
        self.assertIn("magia comum da disciplina que a hospeda, no rank da ficha", trace["sources"]["liberacao_contida"])
        self.assertIn("não deixa resto de mana", trace["sources"]["patrono"])

    def test_modifier_formula(self):
        for value, mod in ((10, 0), (11, 0), (8, -1), (15, 2), (3, -4), (20, 5)):
            self.assertEqual(R.modifier(self.u, value), mod, value)

    def test_rank_anchors(self):
        self.assertEqual(R.attack_bonus(self.u, "santo"), 6)
        self.assertEqual(R.attack_bonus(self.u, "iniciante"), 1)
        self.assertEqual(R.attack_bonus(self.u, "deus"), "narrative")
        self.assertEqual(R.mana_cost(self.u, "rei"), 250)
        self.assertEqual(R.mana_cost(self.u, "santo", overcharge=2), 200)
        self.assertEqual(self.u.maturation_age(), 12)
        self.assertEqual(self.u.content_adult_age(), 18)

    def test_native_prodigy_tank_casts_its_own_rank_once(self):
        """T-042 (2026-11-29): o nativo prodígio raramente passa de Grande (SM §5-A); com 200, o mago Rei nativo não lançava um
        feitiço Rei (250). A maga Rei nativa da obra lança um por dia e quase cai; a sobrecarga ×10 do Avançado segue fora da Grande."""
        grande = self.u.rules("magic")["mana_categories"]["grande"]
        self.assertTrue(R.mana_cost(self.u, "rei") <= grande < 2 * R.mana_cost(self.u, "rei"))
        self.assertLess(grande, R.mana_cost(self.u, "avancado", overcharge=10))

    def test_threat_and_social_dc(self):
        self.assertEqual(R.threat_dc(self.u, "C"), 15)
        self.assertEqual(R.threat_dc(self.u, "D", boss=True), 15)
        with self.assertRaises(EngineError):
            R.threat_dc(self.u, "F", boss=True)  # ameaça F não tem chefe
        self.assertEqual(R.social_dc(self.u, "profissional"), 13)
        self.assertEqual(R.social_dc(self.u, "profissional", 14), 14)
        with self.assertRaises(EngineError) as ctx:
            R.social_dc(self.u, "profissional", 16)
        self.assertEqual(ctx.exception.code, "DC_OUT_OF_RANGE")

    def test_degrees_of_success(self):
        """Crítico só no 20 natural (padrão d20, combat.json#critical; decisão do autor 2026-10-04, reafirmada 2026-10-10):
        a margem 10+ é a faixa 'com sobra' (checks.json#margin_bands), não crítico. Com vantagem e CA baixa, a margem fazia
        o Klein critar ~58% contra o Lorenz (arquivo/playtest:dev/playtest/escala_replay.py). Falha crítica simétrica, só no 1 natural
        (decisão do autor 2026-10-11): margem −10 é falha comum; 0 falhas críticas em 32 rolagens reais."""
        self.assertEqual(R.degree(self.u, 25, 15), "success")
        self.assertEqual(R.degree(self.u, 35, 15), "success")
        self.assertEqual(R.degree(self.u, 25, 15, natural=20), "critical_success")
        self.assertEqual(R.degree(self.u, 15, 15), "success")
        self.assertEqual(R.degree(self.u, 14, 15), "failure")
        self.assertEqual(R.degree(self.u, 5, 15), "failure")
        self.assertEqual(R.degree(self.u, 5, 15, natural=1), "critical_failure")
        self.assertEqual(R.degree(self.u, 14, 15, natural=1), "critical_failure")
        self.assertEqual(R.degree(self.u, 14, 15, natural=20), "success")
        self.assertEqual(R.degree(self.u, 16, 15, natural=1), "failure")

    def test_scale_resolution(self):
        self.assertEqual(R.scale_resolution(self.u, "santo", "iniciante"), "auto_success")
        self.assertEqual(R.scale_resolution(self.u, "avancado", "intermediario"), "advantage")
        self.assertEqual(R.scale_resolution(self.u, "avancado", "avancado"), "normal")
        self.assertEqual(R.scale_resolution(self.u, "intermediario", "rei"), "disadvantage")
        self.assertEqual(R.guild_rank_as_rank(self.u, "A"), "santo")

    def test_quest_rank_limit(self):
        self.assertTrue(R.can_accept_quest(self.u, "E", "D"))
        self.assertTrue(R.can_accept_quest(self.u, "E", "F"))
        self.assertFalse(R.can_accept_quest(self.u, "E", "C"))
        self.assertTrue(R.can_accept_quest(self.u, None, "E"))  # sem placa = F

    def test_price_never_depends_on_the_pc(self):
        params = set(inspect.signature(R.price).parameters)
        self.assertEqual(params, {"u", "item", "region_kinds", "conditions"})
        self.assertEqual(R.price(self.u, "refeicao_taberna"), 8)
        self.assertEqual(R.price(self.u, "refeicao_taberna", ["continente_demonio"]), 12)
        self.assertEqual(R.price(self.u, "refeicao_taberna", ["porto"]), 8)  # porto só mexe em peixe/importados
        storm = {"price_modifiers": {"comida": 2.0}}
        self.assertEqual(R.price(self.u, "refeicao_taberna", [], [storm]), 16)
        with self.assertRaises(EngineError):
            R.price(self.u, "item_inventado")

    def test_every_priced_item_has_a_category(self):
        for item, entry in self.u.rules("economy")["items"].items():
            if "base" in entry:
                self.assertTrue(entry.get("category"), f"{item} sem category: modificador regional nunca se aplicaria")

    def test_carry_capacity(self):
        self.assertEqual(R.carry_capacity_kg(self.u, 10), 70.0)

    def test_romance_eligibility(self):
        human = {"profile": {"race": "race_humano"}}
        migurd = {"profile": {"race": "race_migurd"}}
        self.assertTrue(R.romance_eligible(self.u, human, 18)[0])
        self.assertFalse(R.romance_eligible(self.u, human, 17)[0])
        self.assertFalse(R.romance_eligible(self.u, human, None)[0])
        self.assertFalse(R.romance_eligible(self.u, migurd, 40)[0])
        self.assertFalse(R.romance_eligible(self.u, {"profile": {"race": "race_humano", "physically_adult": False}}, 30)[0])


class DiceTest(SandboxCase):
    with_campaign = False

    def test_parse_and_limits(self):
        self.assertEqual(dice_mod.parse("2d6+3"), (2, 6, 3))
        self.assertEqual(dice_mod.parse("d20-1"), (1, 20, -1))
        for bad in ("d1", "0d6", "abc", "101d6", "1d"):
            with self.assertRaises(EngineError, msg=bad):
                dice_mod.parse(bad)

    def test_roll_with_scripted_rng(self):
        res = dice_mod.roll("2d6+1", rng=scripted(4, 5))
        self.assertEqual((res["dice"], res["total"], res["natural"]), ([4, 5], 10, None))
        adv = dice_mod.roll("1d20", mode="adv", rng=scripted(3, 17))
        dis = dice_mod.roll("1d20", mode="dis", rng=scripted(3, 17))
        self.assertEqual((adv["kept"], dis["kept"]), (17, 3))
        self.assertEqual(adv["natural"], 17)
        with self.assertRaises(EngineError):
            dice_mod.roll("2d6", mode="adv")

    def test_default_rng_stays_in_range(self):
        values = {dice_mod.roll("1d6")["total"] for _ in range(300)}
        self.assertTrue(values <= set(range(1, 7)))
        self.assertGreater(len(values), 3)


class CheckProvenanceTest(SandboxCase):
    def test_check_reads_sheet_and_table(self):
        res = checks.run_check(self.c, PC, "CAR", "social:profissional", vs="npc_bruno", rng=scripted(12))
        roll = res["roll"]
        self.assertEqual(roll["modifier"], 1)  # CAR 12 na ficha → +1
        self.assertEqual(roll["dc"], 13)  # meio da faixa 12–14
        self.assertEqual(roll["total"], 13)
        self.assertEqual(roll["degree"], "success")
        self.assertIn("ficha pc_ana", res["provenance"])
        self.assertIn("rules/checks.json#social_dc", res["provenance"])
        self.assertFalse(roll["manual"])
        self.assertTrue(res["line"].startswith("🎲 CAR 1d20+1"))

    def test_rank_bonus_and_aliases(self):
        res = checks.run_check(self.c, PC, "PER", "threat:D", rank_of="agua", rng=scripted(10))
        self.assertEqual(res["roll"]["attribute"], "CON")  # PER é apelido de CON no manifesto
        self.assertEqual(res["roll"]["modifier"], 2 + 2)  # CON 15 → +2; agua intermediário → +2
        self.assertEqual(res["roll"]["dc"], 12)

    def test_manual_dc_and_bonus_are_flagged(self):
        res = checks.run_check(self.c, PC, "INT", "17", bonus=2, rng=scripted(10))
        self.assertTrue(res["roll"]["manual"])
        self.assertIn("À MÃO", res["provenance"])

    def test_hand_dc_to_find_what_someone_hid_points_to_their_passive(self):
        """Achado klein_caelwyn T000125: CD 18 à mão para achar o que a tesoureira escondeu no livro-caixa, quando a régua
        é a passiva dela (passive:npc_odilia:INT = 13). Investigação e Percepção com CD crua apontam a passiva."""
        res = checks.run_check(self.c, PC, None, "18", skill="investigacao", rng=scripted(10))
        self.assertIn("--dc passive:<quem escondeu>", res["provenance"])
        res = checks.run_check(self.c, PC, None, "passive:npc_bruno:INT", skill="investigacao", rng=scripted(10))
        self.assertNotIn("quem escondeu", res["provenance"])
        res = checks.run_check(self.c, PC, "FOR", "18", rng=scripted(10))
        self.assertNotIn("quem escondeu", res["provenance"])

    def test_world_dc_above_the_mortal_ceiling_needs_why(self):
        """Recado nº 9 (dante_silbern T000037): 'percepcao --dc mundo:A' (CD 21) para achar uma bolsa nas teias; o GM pôs o rank
        do contrato. CD acima do teto mortal (attributes.json#scale_bands) pede --why: o que faz o obstáculo ser daquele rank."""
        for spec in ("mundo:A", "mundo:B:boss", "threat:S"):
            with self.assertRaises(EngineError) as ctx:
                checks.run_check(self.c, PC, None, spec, skill="percepcao", rng=scripted(10))
            self.assertEqual(ctx.exception.code, "DC_WORLD_ABOVE_MORTAL", spec)
        res = checks.run_check(self.c, PC, "CON", "mundo:A", why="veneno da aranha A do pedido", rng=scripted(10))
        self.assertIn("veneno da aranha A", res["roll"]["dc_basis"])
        self.assertEqual(checks.run_check(self.c, PC, None, "mundo:B", skill="percepcao", rng=scripted(10))["roll"]["dc"], 18)

    def test_will_is_control(self):
        """Decisão do autor de 2026-11-22: a Vontade (medo, pressão de mana) é do CON, o papel da Sabedoria do D&D
        (rules/checks.json#skills.vontade, check.attribute_aliases.VONT); a resistência social segue no CAR."""
        self.assertEqual(checks.run_check(self.c, PC, None, "mundo:C", skill="vontade", rng=scripted(10))["roll"]["attribute"], "CON")
        self.assertEqual(checks.run_check(self.c, PC, "VONT", "12", rng=scripted(10))["roll"]["attribute"], "CON")
        self.assertEqual(self.c.universe.rules("checks")["skills"]["persuasao"]["attribute"], "CAR")

    def test_control_reads_in_full_on_the_dice_line(self):
        """Decisão do autor de 2026-11-22: a sigla CON bate com a Constituição do D&D; a linha 🎲 diz «CON (Controle)»
        (rules/attributes.json#attributes.CON.label) e CTL é atalho de entrada. As outras siglas seguem curtas."""
        res = checks.run_check(self.c, PC, "CTL", "12", rng=scripted(10))
        self.assertEqual(res["roll"]["attribute"], "CON")
        self.assertTrue(res["line"].startswith("🎲 CON (Controle) 1d20"), res["line"])
        self.assertTrue(checks.run_check(self.c, PC, "INT", "12", rng=scripted(10))["line"].startswith("🎲 INT 1d20"))

    def test_scale_gives_advantage_against_lower_rank(self):
        # Ana: agua intermediário; Bruno: maior rank = fogo iniciante → diferença 1 → vantagem
        res = checks.run_check(self.c, PC, "INT", "passive:npc_bruno:INT", rank_of="agua", vs="npc_bruno", rng=scripted(4, 15))
        self.assertEqual(res["roll"]["mode"], "adv")
        self.assertEqual(res["roll"]["kept"], 15)
        self.assertEqual(res["roll"]["dc"], 10)

    def test_scale_with_guild_rank_of_target(self):
        # Carla espada intermediário vs ameaça F (= iniciante): diferença 1 → vantagem
        res = checks.run_check(self.c, "npc_carla", "AGI", "threat:F", rank_of="espada", vs="npc_davi", vs_rank="F")
        self.assertEqual(res["roll"]["mode"], "adv")
        # Ana intermediário vs ameaça A (= santo): abaixo do alvo → desvantagem
        res = checks.run_check(self.c, PC, "INT", "threat:B", rank_of="agua", vs="npc_davi", vs_rank="A")
        self.assertEqual(res["roll"]["mode"], "dis")

    def test_target_without_rank_is_the_floor(self):
        """Achado don_asura DON-20261119-02 (T000254): a Consorte, sem arte na ficha, contra a espada deus saiu 'mesmo rank:
        combate pleno'. Pessoa com ficha e sem rank conta como o piso (rules/ranks.json#scale_resolution)."""
        c = self.c
        sheet = c.character("npc_bruno")
        sheet["abilities"] = {"traits": []}
        c.write_now("entities/characters/npc_bruno.json", sheet)
        res = checks.run_scale(self.reopen(), PC, "agua", vs="npc_bruno")
        self.assertEqual((res["scale"], res["target_rank"]), ("advantage", "iniciante"))
        self.assertIn("sem arte na ficha: o piso", res["line"])

    def test_scale_query_rolls_nothing(self):
        """Achado klein_caelwyn T000189: para saber se a luta era narrada, o GM rolou atletismo contra mundo:B e o jogador viu
        uma CD sem sentido. `engine scale` responde a escala (ranks.json#scale_resolution) sem dado nem log."""
        before = len(dice_mod.read_log(self.c.root))
        self.assertEqual(checks.run_scale(self.c, "npc_carla", "espada", vs_rank="F")["scale"], "advantage")
        res = checks.run_scale(self.c, PC, "agua", vs="npc_bruno")
        self.assertEqual((res["scale"], res["target_rank"]), ("advantage", "iniciante"))
        self.assertEqual(checks.run_scale(self.c, PC, "agua", vs_rank="A")["scale"], "disadvantage")
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before, "consulta de escala não rola dado")
        with self.assertRaises(EngineError) as ctx:
            checks.run_scale(self.c, PC, "agua")
        self.assertEqual(ctx.exception.code, "BAD_ARGS")

    def test_boss_two_ranks_below_goes_in_rounds(self):
        """Achado dante_silbern T000150: a mantícora guardiã A caiu num lance só, porque o narrativo dizia 'sem combate
        estruturado'. Decisão do jogador (2026-11-06), geral: fauna e capanga de passagem; chefe, guardião ou nomeado vai em
        rodadas com menu, sem dado (ranks.json#scale_resolution.boss_rounds). Monstro: monster.boss; pessoa com ficha já conta;
        sem ficha: --chefe. A dica aparece no narrativo de fauna, para o GM marcar o chefe que não marcou."""
        from support import character, create
        fauna = character("npc_lobo", name="Lobo", hp=30, mana=(0, 0), location="loc_vila")
        fauna["profile"]["race"], fauna["monster"] = None, {"guild_rank": "F", "species": "lobo_teste", "stats_reason": "teste"}
        chefe = json.loads(json.dumps(fauna))
        chefe["id"], chefe["monster"]["boss"] = "npc_alfa", True
        self.play(state_changes=[op("rules", "set", f"entities/characters/{PC}.json", "abilities.disciplines.agua", "avancado",
                                    reason="marco:teste"),
                                 create("world", "entities/characters/npc_lobo.json", fauna),
                                 create("world", "entities/characters/npc_alfa.json", chefe)])
        c = self.reopen()
        lobo = checks.run_scale(c, PC, "agua", vs="npc_lobo")
        self.assertEqual((lobo["scale"], lobo["boss"]), ("auto_success", False))
        self.assertIn("fauna e capanga caem de passagem", lobo["line"])
        self.assertIn("--chefe", lobo["line"])
        for res in (checks.run_scale(c, PC, "agua", vs="npc_alfa"), checks.run_scale(c, PC, "agua", vs_rank="F", boss=True),
                    checks.run_scale(c, PC, "agua", vs="npc_bruno")):  # Bruno: pessoa com ficha, nomeado
            self.assertEqual((res["scale"], res["boss"]), ("auto_success", True), res["line"])
            self.assertIn("EM RODADAS", res["line"])
            self.assertIn("boss_rounds", res["line"])
        near = checks.run_scale(c, PC, "agua", vs_rank="intermediario", boss=True)
        self.assertEqual((near["scale"], near["boss"]), ("advantage", False), "1 rank: combate estruturado, nada muda")
        self.assertIn("boss_rounds", self.u.rules("ranks")["scale_resolution"])
        bad = json.loads(json.dumps(chefe))
        bad["id"], bad["monster"]["boss"] = "npc_ruim", "sim"
        self.assert_refused("SCHEMA", state_changes=[create("world", "entities/characters/npc_ruim.json", bad)])

    def test_overcharge_potency_climbs_one_step_up_to_advantage(self):
        """O cast dizia 'rank efetivo rei' e o scale usava a ficha (santo).
        Decisão do autor (2026-10-20): a escala é da ficha; no choque de potência pura, o rank efetivo acima dela sobe um
        degrau, no máximo até vantagem, nunca a narrado (ranks.json#scale_resolution.potency; o Canhão de Pedra fura o Touki,
        e quem o lança não vira rei)."""
        scale = lambda vs_rank, potency=None: checks.run_scale(self.c, PC, "agua", vs_rank=vs_rank, potency=potency)["scale"]  # noqa: E731
        self.assertEqual(scale("intermediario"), "normal")
        self.assertEqual(scale("intermediario", "avancado"), "advantage")
        self.assertEqual(scale("avancado", "santo"), "normal")
        self.assertEqual(scale("iniciante", "rei"), "advantage")  # nunca o salto para narrado
        self.assertEqual(scale("intermediario", "intermediario"), "normal")  # não acima da ficha: nada muda
        self.assertIn("rank da ficha", checks.run_scale(self.c, PC, "agua", vs_rank="avancado", potency="santo")["line"])

    def test_scale_without_a_target_sheet(self):
        """Rodada do oráculo (2026-10-05): Klein (Rei) lendo um rastro de rank D rolou dado — '--vs-rank' sem '--vs' era
        ignorado em silêncio, e a CD de ameaça não dizia o rank da tarefa. Faixa inferior é narrativa (SM §34)."""
        from support import character, create

        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_mestra.json", character("npc_mestra", disciplines={"agua": "avancado"}))])
        c = self.reopen()
        self.assertEqual(checks.run_check(c, "npc_mestra", "CON", "threat:B", rank_of="agua", vs_rank="F")["roll"]["degree"],
                         "auto_success")  # rastro sem ficha: --vs-rank sozinho
        self.assertEqual(checks.run_check(c, "npc_mestra", "CON", "threat:F", rank_of="agua")["roll"]["degree"],
                         "auto_success")  # a CD de ameaça já diz o rank da tarefa
        # 1 rank acima, sem oponente: nem vantagem nem desvantagem, a CD já mede a tarefa (decisão do autor de 2026-10-20,

        self.assertEqual(checks.run_check(c, PC, "CON", "threat:F", rank_of="agua", rng=scripted(4, 15))["roll"]["mode"], "normal")
        self.assertEqual(checks.run_check(c, PC, "CON", "mundo:F", rank_of="agua", vs_rank="F", rng=scripted(4, 15))["roll"]["mode"],
                         "adv")  # rank do alvo dito à parte: é oponente, a escala de sempre
        plain = checks.run_check(c, "npc_mestra", "CON", "threat:F", rng=scripted(9))  # sem rank da ficha: só atributo, rola
        self.assertEqual(plain["roll"]["kept"], 9)

    def test_scale_auto_success_needs_no_roll(self):
        from support import character, create

        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_mestra.json", character("npc_mestra", disciplines={"agua": "avancado"}))])
        tid = self.propose()
        res = checks.run_check(self.reopen(), "npc_mestra", "INT", "threat:E", rank_of="agua", vs="npc_bruno", turn=tid)
        self.assertEqual(res["roll"]["degree"], "auto_success")  # avançado vs iniciante: 2 ranks
        self.assertEqual(res["roll"]["dice"], [])
        self.assertIn("sem rolagem", res["line"])
        from engine.apply import apply_turn

        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_margin_band_measures_the_scale(self):
        """A folga mede a escala (rules/checks.json#margin_bands; arquivo/playtest:dev/playtest/bench_escala.py P1): a margem diz quanto o
        sucesso entrega. Ana INT 14 (+2) contra CD 12 rola (mesma faixa da tarefa). Raspando é só 0–1 (decisão do autor,
        2026-10-24)."""
        for die, band in ((10, "raspando"), (11, "raspando"), (12, "limpo"), (20, "com sobra")):
            res = checks.run_check(self.c, PC, "INT", "threat:D", rng=scripted(die))
            self.assertEqual(res["roll"]["band"], band)
            self.assertIn(band, res["band"])
        self.assertNotIn("band", checks.run_check(self.c, PC, "INT", "threat:D", rng=scripted(2))["roll"])  # falha não tem faixa

    def test_auto_success_takes_its_size_from_the_gap(self):
        """2+ ranks não rola (SM §34, erro 29), e o tamanho sai da distância, não do narrador (bench_escala P2)."""
        from support import character, create

        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_mestra.json", character("npc_mestra", disciplines={"agua": "avancado"})),
            create("rules", "entities/characters/npc_santa.json", character("npc_santa", disciplines={"agua": "santo"}))])
        c = self.reopen()
        res = checks.run_check(c, "npc_mestra", "CON", "threat:E", rank_of="agua")
        self.assertEqual((res["roll"]["degree"], res["roll"]["band"]), ("auto_success", "com sobra"))  # 2 ranks
        res = checks.run_check(c, "npc_santa", "CON", "threat:E", rank_of="agua")
        self.assertEqual(res["roll"]["band"], "escala")  # 3 ranks
        self.assertIn("a sério", res["band"])  # a régua do rank vai junto (ranks.json#impact_scale)

    def test_attribute_two_bands_above_is_a_casual_feat(self):
        """SM §6: 'teste contra tarefa de faixa inferior = narrativo'. CAR 22 contra gente comum não rola e mostra o feito
        casual da ficha; contra elite mortal, rola (rules/attributes.json#task_bands; bench_escala P3)."""
        from support import character, create

        lenda = character("npc_lenda", attrs={"CAR": 22})
        lenda["stats"]["casual_feats"] = {"CAR": ["a sala se reorganiza quando ele entra", "o vendedor baixa o preço sem saber por quê"]}
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_lenda.json", lenda)])
        c = self.reopen()
        res = checks.run_check(c, "npc_lenda", "CAR", "social:comum")
        self.assertEqual((res["roll"]["degree"], res["roll"]["dice"]), ("auto_success", []))
        # o casual vale a faixa da distância (decisão do autor de 2026-11-29, que revê a de 22/11): 3+ faixas = escala
        self.assertEqual(res["roll"]["band"], "escala")
        self.assertEqual(res["roll"]["casual"], {"gap": 3, "actor_band": "sobre-humano (herói de era)", "task_band": "gente comum"})
        self.assertIn("· escala", res["line"])
        self.assertIn("📐 escala (feito casual, 3 faixas acima): muda a CATEGORIA", res["band"])
        self.assertIn("sobre-humano (herói de era)", res["band"])
        self.assertIn("feito casual", res["provenance"])
        self.assertIn("vendedor baixa o preço", res["casual"])
        res = checks.run_check(c, "npc_lenda", "CAR", "social:profissional")
        self.assertEqual(res["roll"]["band"], "com sobra")  # 2 faixas: UMA coisa a mais
        self.assertIn("📐 com sobra (feito casual, 2 faixas acima): UMA coisa a mais", res["band"])
        res = checks.run_check(c, "npc_lenda", "CAR", "social:elite_mortal", rng=scripted(10))
        self.assertEqual(res["roll"]["kept"], 10)  # 1 faixa acima: o dado decide

    def test_unknown_dc_spec(self):
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(self.c, PC, "INT", "facil")
        self.assertEqual(ctx.exception.code, "BAD_DC")


WHY = "a cena não diz e nada no estado aponta para um lado"

# Achado klein_caelwyn (2026-10-05): 3 de 5 consultas trocaram teste de personagem por cara ou coroa.
CAMPAIGN_ABILITY = [  # literais da campanha (T000031, T000044 ×2)
    "Na oficina vazia do flecheiro (Rua dos Cordoeiros), há algum vestígio que os Seis Olhos percebam e os homens de "
    "Lorenz não viram onze anos atrás?",
    "Thomas descobriu, num dia de perguntas no cais, para onde Ossian foi (vivo ou morto)?",
    "Thomas achou alguém que viu Ossian com o cliente da 'casa de cima' antes de sumir?",
]
CAMPAIGN_FACT = [  # literais da campanha (T000020, T000037): lacunas do mundo, uso certo
    "Lorenz Valdric sabe de algo concreto (que nunca contou) sobre alguma das duas tentativas contra Klein?",
    "A guilda de Ars tem algum registro útil sobre o flecheiro Ossian (fornecedor, contrato, pedido) de onze anos atrás?",
]
STRESS_ABILITY = [
    "Klein consegue abrir a fechadura sem chave?", "O guarda percebe Klein entrando pelos fundos?",
    "Mirabel vence o próximo duelo?", "Os bandidos encontraram o esconderijo enquanto Klein dormia?",
    "Konrad reconhece o nome falso de Wyn?", "Greta acha que Klein mente?",  # opinião de NPC: papel NPC, não oráculo
    "Lorenz convence o conselho a adiar a votação?", "A sentinela ouve os passos no telhado?",
    "Klein vê o símbolo gravado na viga?", "Thomas localiza a casa de cima antes do anoitecer?",
    # reformulações que passavam na 1ª rodada de estresse (capacidade disfarçada de fato)
    "Há chance de Klein abrir a fechadura?", "Klein ganha a luta contra a rata-mãe?", "O plano de Klein funciona?",
    "Thomas tem sucesso nas perguntas do cais?", "A investigação de Thomas dá resultado?",
    "Os Seis Olhos captam algum resíduo na oficina?", "Klein repara em algo estranho?", "O guarda sente o cheiro de fumaça?",
    # 2ª rodada: percepção disfarçada de propriedade, decisão de NPC, 'nota' verbo
    "O resíduo é visível para os Seis Olhos?", "Os Seis Olhos detectam o resíduo?", "O flecheiro é perceptível na multidão?",
    "Lorenz aceita a proposta de Klein?", "Greta recusa o pedido de Klein?", "Klein nota o resíduo?",
    # sem pronome reflexivo, 'encontrar/achar' continua tentativa (achado T000050 não abre brecha)
    "Thomas encontra a casa de banhos antes da meia-noite?", "Se Thomas encontrar a casa, ela está aberta?",
    "Klein acha a entrada dos fundos?",
]
STRESS_FACT = [  # inclusive as três da campanha reescritas sobre o fato (a descoberta vira check à parte)
    "Ainda há na oficina do flecheiro algum resíduo de mana de onze anos atrás?",
    "Alguém no cais sabe para onde Ossian foi?",
    "Existe no cais alguém que viu Ossian com o cliente da 'casa de cima'?",  # 'viu' = fato passado, não tentativa
    "Ossian fugiu da cidade por conta própria?", "O moleiro sobreviveu ao inverno?",
    "Tem guarda na porta dos fundos esta noite?", "A notícia do duelo já chegou à Rua do Malte?",
    "O corpo de Ossian já foi encontrado por alguém?", "A nota de Mirabel ainda está na mesa?",
    "Chove em Ars amanhã de manhã?",
    # achado T000050: reflexivo de reunião/lugar é fato ('se encontram' = reúnem-se; 'acha-se' = está)
    "Existe em Ars, na cidade alta, uma casa de banhos aberta à noite onde adultos de dinheiro se encontram, com salas "
    "reservadas para mais do que o banho?",
    "Ossian encontrou-se com alguém da casa de cima antes de sumir?", "A chave do arsenal acha-se no gabinete de Gerhardt?",
    "Os conspiradores se encontravam na Rua Larga?", "Nos encontramos com a caravana na estrada?",
]


class OracleTest(SandboxCase):
    def test_oracle_answer_becomes_fact(self):
        tid = self.propose()
        res = oracle.run_oracle(self.c, "provavel", "O moleiro está em casa?", why=WHY, turn=tid, rng=scripted(65))
        self.assertEqual(res["oracle"]["chance"], 70)
        self.assertEqual(res["oracle"]["why"], WHY)
        self.assertTrue(res["oracle"]["answer"].startswith("SIM"))
        from engine.apply import apply_turn

        out = apply_turn(self.reopen(), tid)
        facts = self.load("world/facts.json")["facts"]
        self.assertEqual(facts[-1]["id"], out["assigned"]["facts"][0])
        self.assertIn("O moleiro está em casa? → SIM", facts[-1]["statement"])
        self.assertEqual(facts[-1]["established"]["by"], "oracle")

    def test_oracle_fact_survives_a_filled_turn(self):
        """Achado klein_caelwyn T000112: o script do DM preenche o turno trocando 'facts' inteiro, e a resposta do oráculo
        sumia (14 de 42 na campanha, entre elas as do valete). O apply grava o fato a partir do registro do oráculo."""
        tid = self.propose()
        oracle.run_oracle(self.c, "provavel", "O moleiro está em casa?", why=WHY, turn=tid, rng=scripted(65))
        turn = self.load(f"turns/{tid}.json")
        turn["facts"] = [{"statement": "A porta do moinho está aberta"}]
        self.c.write_now(f"turns/{tid}.json", turn)
        from engine.apply import apply_turn

        apply_turn(self.reopen(), tid)
        statements = [f["statement"] for f in self.load("world/facts.json")["facts"]]
        self.assertIn("A porta do moinho está aberta", statements)
        self.assertEqual(sum("O moleiro está em casa? → SIM" in s for s in statements), 1)

    def test_lost_oracle_answer_is_restored_with_its_turn(self):
        """Achado klein_caelwyn T000112: as respostas perdidas antes da correção (a errada do T000104 entre elas) não tinham
        como ser retiradas. O validate avisa, e facts: [{"oracle_of": "T…"}] as grava com o turno de origem."""
        from engine.apply import apply_turn
        from engine.validate import validate_campaign

        tid = self.propose()
        oracle.run_oracle(self.c, "provavel", "O moleiro está em casa?", why=WHY, turn=tid, rng=scripted(65))
        apply_turn(self.reopen(), tid)
        data = self.load("world/facts.json")
        data["facts"] = [f for f in data["facts"] if "moleiro" not in f["statement"]]
        self.c.write_now("world/facts.json", data)  # como ficou na campanha antes da correção

        def codes():
            return {w["code"] for w in validate_campaign(self.reopen()).warnings}
        self.assertIn("ORACLE_FACT_MISSING", codes())
        self.assert_refused("REF", facts=[{"oracle_of": "T999999"}])
        self.play(facts=[{"oracle_of": tid}])
        fact = next(f for f in self.load("world/facts.json")["facts"] if "moleiro" in f["statement"])
        self.assertEqual((fact["established"]["turn"], fact["established"]["by"]), (tid, "oracle"))
        self.assertNotIn("ORACLE_FACT_MISSING", codes())

    def test_oracle_shows_what_is_recorded_before_rolling(self):
        """Achado klein_caelwyn T000112: o DM perguntou se 'o homem voltou' e se 'era gente da casa' sem ver o F0062
        ('um homem de fora da Casa Caelwyn'), e o oráculo contradisse o fato. Pergunta que toca fato gravado é recusada
        sem dado, mostrando o fato; com --seen (o fato não responde), rola."""
        self.play(facts=[{"statement": "No dia 4, um homem de fora da vila perguntou na ponte velha pelo moleiro desaparecido"}])
        before = len(dice_mod.read_log(self.c.root))
        q = "O homem que perguntou na ponte velha pelo moleiro desaparecido voltou hoje?"
        with self.assertRaises(EngineError) as ctx:
            oracle.run_oracle(self.reopen(), "incerto", q, why=WHY)
        self.assertEqual(ctx.exception.code, "ORACLE_HAS_FACTS")
        self.assertIn("homem de fora da vila", str(ctx.exception))
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before, "consulta recusada não pode gastar dado")
        oracle.run_oracle(self.reopen(), "incerto", q, why=WHY, seen=True, rng=scripted(30))
        oracle.run_oracle(self.reopen(), "incerto", "Chove na vila amanhã de manhã?", why=WHY, rng=scripted(30))

    def test_answer_bands(self):
        """checks.json#oracle: extremos = excepcional; até 5 pontos do limite = 'SIM, mas' / 'NÃO, mas'."""
        cases = {"incerto": {3: "SIM (excepcional)", 10: "SIM (excepcional)", 11: "SIM", 45: "SIM", 46: "SIM, mas",
                             50: "SIM, mas", 51: "NÃO, mas", 55: "NÃO, mas", 56: "NÃO", 90: "NÃO", 91: "NÃO (excepcional)"},
                 "quase_impossivel": {2: "SIM (excepcional)", 3: "SIM", 6: "SIM, mas", 11: "NÃO, mas", 16: "NÃO",
                                      82: "NÃO", 83: "NÃO (excepcional)"},
                 "provavel": {14: "SIM (excepcional)", 15: "SIM", 66: "SIM, mas", 71: "NÃO, mas", 76: "NÃO", 94: "NÃO",
                              95: "NÃO (excepcional)"}}
        for likelihood, rolls in cases.items():
            for value, answer in rolls.items():
                got = oracle.run_oracle(self.c, likelihood, "Chove?", why=WHY, rng=scripted(value))["oracle"]["answer"]
                self.assertEqual(got, answer, f"{likelihood} d100={value}")
        with self.assertRaises(EngineError):
            oracle.run_oracle(self.c, "talvez", "Chove?", why=WHY)

    def test_almost_certain_does_not_go_to_the_dice(self):
        """Decisão do autor (2026-10-22), achado klein_caelwyn T000223: a 90%, um 96 apagou a taverna quase bordel pedida na
        rua das casas de prazer. O quase garantido é fato e o GM o põe em cena: 'certo' é recusado antes do dado
        (ORACLE_CERTAIN), sem gastar dado, e também no oráculo à mão do turno; 'provavel' segue indo ao dado."""
        before = len(dice_mod.read_log(self.c.root))
        with self.assertRaises(EngineError) as ctx:
            oracle.run_oracle(self.c, "certo", "Há uma taverna na rua das casas de prazer?", why=WHY)
        self.assertEqual(ctx.exception.code, "ORACLE_CERTAIN")
        # decisão do autor (2026-10-23): só o genérico; o específico ou o que dá vantagem vai como provavel
        self.assertIn("dá vantagem ao PC (o ferreiro rúnico, o receptador que não pergunta) não é certo: vai ao oráculo como "
                      "provavel", ctx.exception.message)
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before, "o quase garantido não gasta dado")
        self.assert_refused("ORACLE_CERTAIN", oracle=[{"question": "Há uma taverna na rua?", "likelihood": "certo", "chance": 90,
                                                       "why": WHY, "roll": 40, "answer": "SIM", "source": "manual"}])
        oracle.run_oracle(self.reopen(), "provavel", "Há uma taverna na rua das casas de prazer?", why=WHY, rng=scripted(40))

    def test_roll_without_turn_warns(self):
        """Oráculo rolado antes do `turn new`, sem --turn; o dado ficou só no
        dice/log, sem aviso. Rolagem de cena vai ao turno; sem --turn o engine avisa (no klein, 2 de 158 rolagens soltas)."""
        def out(*extra: str) -> str:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cli.main(["oracle", str(self.c.root), "--likelihood", "provavel", "--why", WHY, *extra])
            return buf.getvalue()

        self.assertIn("ROLL_UNATTACHED", out("--question", "Chove?"))
        tid = self.propose()
        self.assertIn(f"--turn {tid}", out("--question", "Venta?"))
        self.assertNotIn("ROLL_UNATTACHED", out("--question", "Neva?", "--turn", tid))

    def test_why_is_required_and_refusal_rolls_nothing(self):
        before = len(dice_mod.read_log(self.c.root))
        for why in (None, "", "porque sim"):
            with self.assertRaises(EngineError) as ctx:
                oracle.run_oracle(self.c, "incerto", "Chove?", why=why)
            self.assertEqual(ctx.exception.code, "ORACLE_WHY")
        with self.assertRaises(EngineError) as ctx:
            oracle.run_oracle(self.c, "incerto", CAMPAIGN_ABILITY[0], why=WHY)
        self.assertEqual(ctx.exception.code, "ORACLE_IS_CHECK")
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before, "consulta recusada não pode gastar dado")

    def test_who_acts_is_a_check_not_an_oracle(self):
        for q in CAMPAIGN_ABILITY + STRESS_ABILITY:
            self.assertEqual((R.oracle_misuse(self.c.universe, q, WHY) or ("ok",))[0], "ORACLE_IS_CHECK", q)
        for q in CAMPAIGN_FACT + STRESS_FACT:
            self.assertIsNone(R.oracle_misuse(self.c.universe, q, WHY), q)

    def test_apply_checks_hand_written_oracle(self):
        """Oráculo à mão (pool, sem Python) passa pelas mesmas regras no apply."""
        rec = {"question": "Chove?", "likelihood": "incerto", "chance": 50, "roll": 40, "answer": "SIM", "source": "pool#0001"}
        self.assert_refused("ORACLE_WHY", oracle=[rec])
        self.assert_refused("ORACLE_IS_CHECK", oracle=[dict(rec, question=CAMPAIGN_ABILITY[1], why=WHY)])
        self.assert_refused("ORACLE_IS_CHOICE", oracle=[dict(rec, question="Bruno vai junto à feira?", why=WHY)])

    def test_choice_of_a_named_character_is_not_an_oracle(self):
        """Revisão do autor (achado klein_caelwyn T000090): 'Aurel vai junto à apresentação?' foi ao dado; escolha de
        personagem registrado é papel NPC (ou do jogador, se é o PC). Onde ele está, a rotina e o que sabe ou viu são fato."""
        before = len(dice_mod.read_log(self.c.root))
        for q in ("Bruno vai junto à feira?", "Ana volta para a vila hoje?"):
            with self.assertRaises(EngineError) as ctx:
                oracle.run_oracle(self.c, "provavel", q, why=WHY)
            self.assertEqual(ctx.exception.code, "ORACLE_IS_CHOICE", q)
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before, "consulta recusada não pode gastar dado")
        for q in ("Bruno está em casa?", "A caravana vai chegar antes da chuva?", "Bruno viu alguém na estrada?"):
            oracle.run_oracle(self.c, "provavel", q, why=WHY)
        u, names = self.c.universe, {"aurel", "mirabel", "ossian", "thomas", "lorenz", "klein"}
        self.assertEqual(R.oracle_misuse(u, "Aurel vai junto à apresentação do filho na corte?", WHY, names)[0], "ORACLE_IS_CHOICE")
        for q in CAMPAIGN_FACT + STRESS_FACT:  # nenhum fato do estresse cai na trava (o 'por conta própria' de Ossian)
            self.assertIsNone(R.oracle_misuse(u, q, WHY, names), q)

    def test_price_is_a_table_not_an_oracle(self):
        """Recado nº 9 (dante_silbern T000031): 'com recompensa de 10000 cobres?' a 70% cravou o piso da faixa A; valor sai
        da tabela (economy.json) ou de quem cobra. Medido nos 108 oráculos das duas mesas: 2 disparos, os 2 certos."""
        u = self.c.universe
        for q in ("O pedido A disponível é uma expedição de combate em um labirinto, com recompensa de 10000 cobres pelo grupo?",
                  "O tributo regular mensal da taverna é de 10 cobres?", "O frete custa 3 mil pratas?"):
            self.assertEqual((R.oracle_misuse(u, q, WHY) or ("ok",))[0], "ORACLE_IS_PRICE", q)
        for q in ("O livro-caixa da Casa Caelwyn de K439 tem uma saída de ouro sem destino claro nos dias do outono em que "
                  "Ossian recebeu a encomenda paga em ouro?", "Há 3 pedidos de rank A no quadro hoje?"):
            self.assertIsNone(R.oracle_misuse(u, q, WHY), q)
        rec = {"question": "A recompensa é de 500 pratas?", "likelihood": "incerto", "chance": 50, "roll": 40, "answer": "SIM",
               "source": "pool#0001", "why": WHY}
        self.assert_refused("ORACLE_IS_PRICE", oracle=[rec])

    def test_pc_taste_is_the_sheet_roll_not_an_oracle(self):
        """Achado DEV-20261124-02 (giraud_ashton T000049): o oráculo deu SIM ao gosto do PC numa figurante, a ficha rolou o 💗
        de novo (NÃO) e desmentiu o evento. Nos 128 oráculos das três mesas, 3 disparos (giraud T010, T039, T049), os 3 certos."""
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[
            op("gm", "set", f"entities/characters/{PC}.json", "profile.desire",
               {"attracted_to": ["f"], "taste": "mulher de peito farto, grande e pesado", "taste_words": ["fartos", "grandes"]})])
        name = R.fold(self.c.character(PC)["profile"]["name"]).split()[0]
        before = len(dice_mod.read_log(self.c.root))
        for q in (f"O corpo da Madame Serafina tem o peito farto, grande e pesado do gosto do {name}?",
                  "Há, entre os que compram o volume 5 hoje, uma mulher adulta de peito farto, grande e pesado?",
                  "A mulher que olha para ele no cais tem o gosto dele?"):
            with self.assertRaises(EngineError) as ctx:
                oracle.run_oracle(self.reopen(), "incerto", q, why=WHY)
            self.assertEqual(ctx.exception.code, "ORACLE_IS_DESIRE", q)
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before, "consulta recusada não pode gastar dado")
        for q in ("Há uma mulher na porta da casa de jogo?", "A casa grande do moleiro tem forno?", "O vinho tem gosto de mel?"):
            self.assertIsNone(R.oracle_misuse(self.c.universe, q, WHY, taste=oracle.taste_cues(self.reopen())), q)
        rec = {"question": "A porteira tem o gosto dele?", "likelihood": "incerto", "chance": 50, "roll": 40, "answer": "SIM",
               "source": "pool#0001", "why": WHY}
        self.assert_refused("ORACLE_IS_DESIRE", oracle=[rec])

    def test_someone_reacting_to_the_pc_is_not_an_oracle_fact(self):
        """Achado DEV-20261201-SL-15 (klein_orleans T000045): 'alguma mulher puxa conversa com ele?' juntou o fato (há alguém
        ali?) com a reação dela (aborda ou não), que é do 💞 da ficha ou do papel NPC. Nos 284 oráculos das quatro mesas,
        1 disparo, o certo (klein T000045), nenhum falso."""
        u = self.c.universe
        for q in ("Na corrida do Klein pela ladeira, alguma mulher puxa conversa com ele?", "A garçonete dá em cima dele?",
                  "Alguém se aproxima dele no bar?", "As duas aprendizes flertam com o forasteiro?"):
            self.assertEqual((R.oracle_misuse(u, q, WHY) or ("ok",))[0], "ORACLE_IS_REACTION", q)
        for q in ("Há uma mulher acordada na rota da corrida a essa hora?", "A conveniência da esquina está aberta de madrugada?",
                  "O guarda puxa a corda do sino ao meio-dia, como todo dia?"):
            self.assertIsNone(R.oracle_misuse(u, q, WHY), q)

    def test_how_someone_comes_is_the_sheet_not_the_oracle(self):
        """Achado DEV-20261201-SL-17 (klein_orleans T000050, autor 01/12): 'a Sun-hee tem orgasmos múltiplos?' saiu NÃO
        excepcional e desmentiu a ficha. Como alguém goza é do profile.intimate, escrito pelo Mestre. Nos 285 oráculos das
        quatro mesas, 2 disparos, os 2 certos; 'goza de prestígio' passa."""
        u = self.c.universe
        for q in ("O corpo da Sun-hee goza mais de uma vez na mesma transa (orgasmos múltiplos)?",
                  "Algum amante já levou Beatriz Whitestag ao orgasmo?", "Ele ejacula rápido?"):
            self.assertEqual((R.oracle_misuse(u, q, WHY) or ("ok",))[0], "ORACLE_IS_INTIMATE", q)
        for q in ("O velho mestre goza de prestígio na guilda?", "A casa de banhos está aberta à noite?"):
            self.assertIsNone(R.oracle_misuse(u, q, WHY), q)

    def test_oracle_on_applied_turn_rolls_nothing(self):
        tid = self.play()["turn"]
        before = len(dice_mod.read_log(self.c.root))
        with self.assertRaises(EngineError) as ctx:
            oracle.run_oracle(self.reopen(), "incerto", "Chove?", why=WHY, turn=tid)
        self.assertEqual(ctx.exception.code, "TURN_NOT_PROPOSED")
        self.assertEqual(len(dice_mod.read_log(self.c.root)), before)


if __name__ == "__main__":
    unittest.main()


class WhoResistsTest(SandboxCase):
    """Achado klein_caelwyn T000146: furtividade contra desertores com --dc threat:B (18, a CD de ENFRENTAR um bando B),
    quando a régua é a Percepção de quem olha. Nada ligava a CD a quem resiste: 3 de 30 CDs da campanha usaram a ameaça
    contra pessoas, todas para cima. Quem resiste? Ninguém: mundo (a tabela de ameaça). Alguém: a passiva dele (ficha) ou
    a linha da tabela de mortais do SM §35 no meio da faixa (extra); grupo = a maior. Os dois fazendo o mesmo: disputa,
    só nos casos do SM (rules/checks.json#forms, #contests; 88334ff:dev/plano_cd_quem_resiste.md)."""

    def code(self, *a, **kw):
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(self.c, *a, **kw)
        return ctx.exception.code

    def superhuman(self, attr: str) -> None:
        feats = ["fala e a sala inteira escuta", "um olhar basta"]
        self.play(state_changes=[op("rules", "set", f"entities/characters/{PC}.json", f"stats.attributes.{attr}", 24),
                                 op("rules", "set", f"entities/characters/{PC}.json", f"stats.casual_feats.{attr}", feats)])

    def test_casual_social_feat_is_not_an_unasked_roll(self):
        """CAR 24 contra um criado comum, sem etiqueta, dava CHECK_UNASKED,
        sem 📐 nem ✨, e o GM narrou no mínimo. O feito casual não rola: passa, e o tamanho é o do 📐 (3 faixas = escala)."""
        ask = dict(player_input="Usar o CAR para fazê-lo contar por que o mestre tem medo")
        free = self.propose(**ask)
        self.assertEqual(self.code(PC, None, "vs:comum", skill="persuasao", turn=free, rng=scripted(10)), "CHECK_UNASKED")
        turns_mod.discard_turn(self.c, free)
        self.superhuman("CAR")
        free = self.propose(self.reopen(), **ask)
        res = checks.run_check(self.c, PC, None, "vs:comum", skill="persuasao", turn=free, rng=scripted(10))
        self.assertEqual((res["roll"]["degree"], res["roll"]["dice"]), ("auto_success", []))
        self.assertIn("📐 escala (feito casual, 3 faixas acima)", res["band"])
        # T000205/T000208: sem dizer por onde, a escala do CAR foi para o chão e o vento; ela sai em gente
        self.assertIn("por onde: a folga sai pelo que se testou: perícia social e presença mexem em gente", res["band"])
        self.assertIn("✨ feito casual da ficha: fala e a sala inteira escuta", res["casual"])
        self.assertEqual(self.code(PC, None, "vs:elite_mortal", skill="persuasao", turn=free, rng=scripted(10)), "CHECK_UNASKED")  # 1 faixa: rolaria

    def test_casual_feat_images_follow_the_skill(self):
        """Leva do Carisma (autor, 29/11): a mentira saía com a imagem de presença. Com stats.casual_feats.CAR por perícia
        (casual_feats.by_skill), o check mostra só as da perícia testada; sem elas, as de presença com o pedido; a lista
        antiga ainda vale, com o aviso de separar."""
        self.superhuman("CAR")
        res = checks.run_check(self.reopen(), PC, None, "social:comum", skill="enganacao")
        self.assertIn("separe por perícia em stats.casual_feats.CAR", res["casual"])  # a ficha antiga funciona
        self.assertIn("fala e a sala inteira escuta", res["casual"])
        by_skill = {"enganacao": ["mente olhando nos olhos e quem ouve já repete a mentira", "o mercador corrige a conta a favor dele"],
                    "presenca": ["a feira baixa a voz quando ele passa", "quem o olha esquece o que dizia"]}
        self.play(state_changes=[op("rules", "set", f"entities/characters/{PC}.json", "stats.casual_feats.CAR", by_skill)])
        res = checks.run_check(self.reopen(), PC, None, "social:comum", skill="enganacao")
        self.assertIn("já repete a mentira", res["casual"])
        self.assertNotIn("a feira baixa a voz", res["casual"])
        self.assertNotIn("separe", res["casual"])
        res = checks.run_check(self.reopen(), PC, None, "social:comum", skill="intimidacao")
        self.assertIn("a feira baixa a voz", res["casual"])  # sem imagem da perícia: as de presença
        self.assertIn("sem imagem de intimidacao: grave stats.casual_feats.CAR.intimidacao", res["casual"])

    def test_casual_feat_is_the_actor_size_and_goes_to_the_narration(self):
        """Decisão do autor de 2026-11-22 (don_asura T000231: AGI 34 contra a Percepção 10 do Ulf narrada como ladrão bem
        feito, «a casa inteira sem ver»): o sucesso por faixas não sela sem o feito gravado (turn add feito r<n>) e literal
        na narração (rules/attributes.json#task_bands.narrate)."""
        from engine.apply import ValidationFailed, apply_turn

        def refused(tid):
            with self.assertRaises(ValidationFailed) as ctx:
                apply_turn(self.reopen(), tid)
            return [e["code"] for e in ctx.exception.report.errors]

        self.superhuman("AGI")
        tid = self.propose(self.reopen(), player_input="Passo pelo guarda sem ser visto")
        res = checks.run_check(self.reopen(), PC, None, "vs:comum", skill="furtividade", turn=tid, rng=scripted(10))
        self.assertIn("turn add feito r1", res["band"])
        feat = "passa entre uma batida de coração e outra, e o guarda só sente o vento na nuca"
        def narrate(text):  # a linha 🎲 tem aspas simples: direto no registro
            c = self.reopen()
            turn = c.load_copy(f"turns/{tid}.json")
            turn["narrative"] = f"{res['line']}\n{text}"
            c.write_now(f"turns/{tid}.json", turn)

        narrate("O guarda pisca.")
        self.assertIn("CASUAL_FEAT_MISSING", refused(tid))
        with self.assertRaises(EngineError):
            turns_mod.add_pieces(self.reopen(), ["feito r9 'nada'"])  # só o sucesso por faixas do turno
        with self.assertRaises(Exception) as ctx:  # o montador audita o lote: o feito fora da narração não entra
            turns_mod.add_pieces(self.reopen(), [f"feito r1 '{feat}'"])
        self.assertIn("CASUAL_FEAT_UNNARRATED", str(ctx.exception))
        narrate(f"Ele {feat}.")
        turns_mod.add_pieces(self.reopen(), [f"feito r1 '{feat}'"])
        narrate("O guarda pisca.")  # a narração reescrita sem o feito
        self.assertIn("CASUAL_FEAT_UNNARRATED", refused(tid))
        narrate(f"Ele {feat}.")
        apply_turn(self.reopen(), tid)

    def test_hand_dc_hides_the_casual_feat(self):
        """CON 24 com --dc 12 rolou (26, com sobra), e o feito casual nem foi medido;
        no histórico, 2 casos assim (klein T000125), os dois com a faixa da tabela à mão."""
        self.superhuman("CON")
        self.reopen()
        self.assertEqual(self.code(PC, "CON", "12"), "DC_HAND_CASUAL")
        self.assertEqual(checks.run_check(self.c, PC, "CON", "mundo:F", rng=scripted(10))["roll"]["degree"], "auto_success")
        checks.run_check(self.c, "npc_bruno", "FOR", "12", rng=scripted(10))  # FOR 14: a CD à mão segue valendo

    def test_person_skill_refuses_the_threat_table_and_hand_dc(self):
        for dc in ("threat:B", "mundo:B", "18"):
            self.assertEqual(self.code(PC, None, dc, skill="furtividade"), "DC_WRONG_FORM", dc)
        self.assertEqual(self.code(PC, "AGI", "vs:comum"), "BAD_DC")  # sem perícia não se sabe com o que se resiste

    def test_extra_is_the_sm_row_and_a_sheet_reads_the_resisting_skill(self):
        res = checks.run_check(self.c, PC, None, "vs:comum", skill="furtividade", rng=scripted(10))
        self.assertEqual((res["roll"]["dc"], res["roll"]["form"], res["roll"]["derived"]), (9, "pessoa", True))
        res = checks.run_check(self.c, PC, None, "vs:npc_bruno", skill="furtividade", rng=scripted(10))
        self.assertEqual(res["roll"]["dc"], 10)  # Percepção de Bruno: CON 10 → 10 + 0
        self.assertIn("npc_bruno Percepção 10", res["provenance"])
        res = checks.run_check(self.c, PC, None, "vs:npc_carla", skill="atletismo", rng=scripted(10))
        self.assertEqual(res["roll"]["dc"], 12)  # Atletismo admite espada: FOR 10 + espada intermediário +2
        res = checks.run_check(self.c, PC, None, "vs:npc_bruno,comum,profissional", skill="furtividade", rng=scripted(10))
        self.assertEqual(res["roll"]["dc"], 13)  # o grupo passa pelo mais atento
        self.assertIn("a maior", res["provenance"])

    def test_world_form_is_said_and_a_chosen_number_is_not_derived(self):
        res = checks.run_check(self.c, PC, "INT", "mundo:C", rng=scripted(10))
        self.assertEqual((res["roll"]["dc"], res["roll"]["form"]), (15, "mundo"))
        self.assertIn("contra o mundo: ninguém resiste", res["provenance"])
        self.assertFalse(checks.run_check(self.c, PC, "CAR", "social:elite_mortal:16", vs="npc_bruno", rng=scripted(10))["roll"]["derived"])
        self.assertFalse(checks.run_check(self.c, PC, "INT", "17", rng=scripted(10))["roll"]["derived"])

    def test_social_against_a_sheet_is_his_attribute_plus_the_trade(self):
        """rules/checks.json#forms.social_vs_sheet (decisão do autor, 2026-10-18):
        a Vontade dele (CON) contra o CAR do PC desde o T-022 (2026-11-26), + o treino do ofício (social_category); o rank da
        arte não blinda a mente."""
        res = checks.run_check(self.c, PC, None, "vs:npc_bruno", skill="persuasao", vs="npc_bruno", rng=scripted(10))
        self.assertEqual(res["roll"]["dc"], 10)  # sem categoria = comum: CON 10 → 10 + 0 + 0
        self.assertIn("npc_bruno Vontade 10 (CON 10)", res["provenance"])
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "profile.social_category", "elite_mortal")])
        res = checks.run_check(self.reopen(), PC, None, "vs:npc_bruno", skill="intimidacao", rng=scripted(10))
        self.assertEqual(res["roll"]["dc"], 14)  # o conselheiro veterano resiste pelo ofício: 10 + 0 + 4
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_carla.json", "abilities.sword.rank", "santo",
                                    reason="marco:teste")])
        res = checks.run_check(self.reopen(), PC, None, "vs:npc_carla", skill="enganacao", vs="npc_carla", rng=scripted(10),
                               listener="neutro")
        self.assertEqual(res["roll"]["dc"], 10)  # Santo de espada: a Intuição dela (CON 10), o rank não conta (antes, 17)
        from engine.validate import validate_campaign
        self.assertNotIn("SOCIAL_CATEGORY", {w["code"] for w in validate_campaign(self.reopen()).warnings})
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_carla.json", "profile.social_category", "comerciante")])
        self.assertEqual(self.code(PC, None, "vs:npc_carla", skill="persuasao", vs="npc_carla"), "SOCIAL_CATEGORY")
        self.assertIn("SOCIAL_CATEGORY", {w["code"] for w in validate_campaign(self.reopen()).warnings})  # klein_caelwyn: npc_matthias

    def test_will_resists_persuasion_and_intimidation(self):
        """Demiurgus T-022 (decisão do autor, 2026-11-26): Persuasão e Intimidação resistidas pela Vontade (CON), não
        pelo CAR de quem ouve (rules/checks.json#skills.*.resists_with; PF2e: Will DC)."""
        from support import character, create

        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_bardo.json", character("npc_bardo", attrs={"CAR": 18, "CON": 8}))])
        for skill in ("persuasao", "intimidacao"):
            res = checks.run_check(self.reopen(), PC, None, "vs:npc_bardo", skill=skill, vs="npc_bardo", rng=scripted(10))
            self.assertEqual(res["roll"]["dc"], 9)  # 10 + mod CON 8 (−1); pelo CAR 18 seria 14
            self.assertIn("Vontade 9 (CON 8)", res["provenance"])

    def test_lie_declares_the_listener(self):
        """Demiurgus T-022 (decisão do autor, 2026-11-26): toda mentira a quem tem ficha declara o ouvinte; confia =
        vantagem, contradiz = desvantagem, sabe a verdade = cai sem dado (rules/checks.json#skills.enganacao.listener).
        Vale igual para PC e NPC, e contra o PC o dado fica visível e só informa."""
        self.assertEqual(self.code("npc_bruno", None, f"vs:{PC}", skill="enganacao"), "LIE_CONTEXT")
        self.assertEqual(self.code("npc_bruno", None, f"vs:{PC}", skill="enganacao", listener="sabe"), "LIE_KNOWN")
        trust = checks.run_check(self.c, "npc_bruno", None, f"vs:{PC}", skill="enganacao", listener="confia", rng=scripted(4, 15))
        self.assertEqual((trust["roll"]["mode"], trust["roll"]["kept"]), ("adv", 15))
        self.assertIn("ouvinte: confia → vantagem", trust["provenance"])
        self.assertIn("contra o PC", trust["informs"])  # o dado informa, o jogador decide (AGENTS §13.6)
        doubt = checks.run_check(self.c, PC, None, "vs:npc_bruno", skill="enganacao", vs="npc_bruno", listener="contradiz",
                                 rng=scripted(4, 15))
        self.assertEqual((doubt["roll"]["mode"], doubt["roll"]["kept"]), ("dis", 4))
        self.assertNotIn("informs", doubt)
        self.assertEqual(self.code(PC, None, "vs:npc_bruno", skill="persuasao", vs="npc_bruno", listener="confia"), "BAD_ARGS")

    def test_pc_insight_is_declared(self):
        """Demiurgus T-022, caso dante T000142: o PC rolou Intuição contra a Talia sem o jogador desconfiar. A Intuição
        ativa do PC pede a etiqueta ou o trecho da fala (rules/checks.json#skills.intuicao.pc_declares)."""
        tid = self.propose(player_input="Pergunto o nome dele e convido para a garrafa; será que está mentindo?")
        self.assertEqual(self.code(PC, None, "vs:npc_bruno", skill="intuicao", vs="npc_bruno", turn=tid), "INSIGHT_UNDECLARED")
        self.assertEqual(self.code(PC, None, "vs:npc_bruno", skill="intuicao", vs="npc_bruno", turn=tid,
                                   declared="vejo se ela mente"), "INSIGHT_UNDECLARED")  # o trecho não está na fala
        checks.run_check(self.reopen(), PC, None, "vs:npc_bruno", skill="intuicao", vs="npc_bruno", turn=tid,
                         declared="será que está mentindo", rng=scripted(10))
        checks.run_check(self.reopen(), "npc_bruno", None, f"vs:{PC}", skill="intuicao", rng=scripted(10))  # NPC não declara

    def test_living_gift_is_not_a_social_target(self):
        """Demiurgus T-022 (autor, 2026-11-26: «não deveria nem ser possível intimidar o Raphael; ele é uma Skill»): a dádiva
        viva (config.patron.gift) não resiste a perícia social, recusa sem dado; o mesmo NPC como patrono comum resiste."""
        self.c.meta.setdefault("config", {})["patron"] = {"id": "npc_bruno", "name": "Bruno", "gift": "t_sabio"}
        self.assertEqual(self.code(PC, None, "vs:npc_bruno", skill="intimidacao", vs="npc_bruno"), "GIFT_NOT_PERSON")
        self.c.meta["config"]["patron"] = {"id": "npc_bruno", "name": "Bruno"}
        checks.run_check(self.c, PC, None, "vs:npc_bruno", skill="intimidacao", vs="npc_bruno", rng=scripted(10))

    def test_athletics_target_picks_the_better(self):
        """Demiurgus T-022 (autor, 2026-11-27): contra Atletismo (agarrar, empurrar) o alvo resiste por Atletismo ou Acrobacia,
        a maior, ou a que declara com --resiste, como no 5e (rules/checks.json#skills.atletismo.resists_choice)."""
        from support import character, create

        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_gata.json", character("npc_gata", attrs={"FOR": 8, "AGI": 16}))])
        res = checks.run_check(self.reopen(), "npc_bruno", None, "vs:npc_gata", skill="atletismo", rng=scripted(10))
        self.assertEqual(res["roll"]["dc"], 13)  # Acrobacia AGI 16 (+3); Atletismo FOR 8 daria 9
        res = checks.run_check(self.reopen(), "npc_bruno", None, "vs:npc_gata", skill="atletismo", resist="atletismo", rng=scripted(10))
        self.assertEqual(res["roll"]["dc"], 9)
        self.assertEqual(self.code("npc_bruno", None, "vs:npc_gata", skill="atletismo", resist="furtividade"), "BAD_ARGS")

    def test_sheet_and_category_give_the_same_band(self):
        """A mesma CD social, e a faixa da tarefa saía do CAR cru da
        ficha (gente comum) em vez do ofício (profissional): ganhar ficha deixava o NPC mais fácil de quebrar. O ofício
        também sobe a faixa (rules/checks.json#forms.social_vs_sheet; attributes.json#task_bands.social)."""
        from support import character, create

        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_lenda.json", character("npc_lenda", attrs={"CAR": 22}))])
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "profile.social_category", "elite_mortal")])
        c = self.reopen()
        sheet = checks.run_check(c, "npc_lenda", None, "vs:npc_bruno", skill="intimidacao", vs="npc_bruno", rng=scripted(10))
        cat = checks.run_check(c, "npc_lenda", None, "vs:elite_mortal", skill="intimidacao", rng=scripted(10))
        self.assertEqual((sheet["roll"]["kept"], cat["roll"]["kept"]), (10, 10))  # 1 faixa acima nos dois: o dado decide

    def test_sheet_created_in_the_turn_resists_in_the_same_turn(self):
        """O mago ganhou ficha no turno proposto e o check sem --turn
        não a achou; o GM queimou um número de turno. Com --turn, o check lê a ficha criada no turno; sem, a recusa diz isso."""
        from support import character, create

        tid = self.propose(state_changes=[create("rules", "entities/characters/npc_mago.json", character("npc_mago"))])
        res = checks.run_check(self.reopen(), PC, None, "vs:npc_mago", skill="intimidacao", vs="npc_mago", turn=tid, rng=scripted(10))
        self.assertIn("npc_mago", res["provenance"])
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(self.reopen(), PC, None, "vs:npc_mago", skill="intimidacao", rng=scripted(10))
        self.assertIn("--turn", ctx.exception.message)

    def test_who_acts_adds_the_trade_too(self):
        """Decisão do autor (2026-10-19): o ofício soma dos dois lados,
        como a proficiência do D&D 5e/PF2e e como já somava no debate; elite contra elite volta a ser Carisma contra
        Carisma, e a vantagem do antecedente soma junto (rules/checks.json#forms.social_vs_sheet)."""
        raw = checks.run_check(self.c, PC, "CAR", "mundo:C", rng=scripted(10))["roll"]["modifier"]
        for who in (PC, "npc_bruno"):
            self.play(state_changes=[op("rules", "set", f"entities/characters/{who}.json", "profile.social_category", "elite_mortal")])
        res = checks.run_check(self.reopen(), PC, None, "vs:npc_bruno", skill="persuasao", vs="npc_bruno", rng=scripted(10))
        self.assertEqual((res["roll"]["modifier"], res["roll"]["dc"]), (raw + 4, 14))  # +4 contra 10 + 0 + 4
        self.assertIn(f"ofício elite_mortal +4 (ficha {PC}", res["provenance"])
        res = checks.run_check(self.reopen(), "npc_bruno", None, f"vs:{PC}", skill="intimidacao", rng=scripted(10))
        self.assertEqual(res["roll"]["modifier"], 4)  # o NPC que age também: CAR 10 → +0, elite +4
        self.assertEqual(checks.run_check(self.reopen(), PC, "CAR", "mundo:C", rng=scripted(10))["roll"]["modifier"], raw)  # sem perícia social, sem ofício

    def test_social_form_still_needs_the_player_or_someone_who_resists(self):
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "profile.social_category", "comum")])
        free = self.propose(player_input="Pedir ao guarda que me deixe passar")
        self.assertEqual(self.code(PC, None, "vs:comum", skill="persuasao", turn=free, rng=scripted(10)), "CHECK_UNASKED")
        checks.run_check(self.reopen(), PC, None, "vs:npc_bruno", skill="persuasao", turn=free, rng=scripted(10))  # Bruno resiste

    def test_vs_alone_is_who_resists(self):
        """`check --skill … --vs <id>` sem --dc nem --disputa dava BAD_ARGS;
        o caso social mais comum é --dc vs:<id>, e --vs sozinho já diz quem resiste (rules/checks.json#forms)."""
        def out(*extra: str) -> dict:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cli.main(["check", str(self.c.root), "--actor", PC, "--json", *extra])
            return json.loads(buf.getvalue())

        res = out("--skill", "persuasao", "--vs", "npc_bruno")
        self.assertTrue(res["ok"], res["errors"])
        self.assertEqual((res["data"]["roll"]["dc"], res["data"]["roll"]["form"]), (10, "pessoa"))  # = --dc vs:npc_bruno
        self.assertEqual(out("--skill", "persuasao")["errors"][0]["code"], "BAD_ARGS")  # sem ninguém, segue perguntando

    def test_one_roll_per_action(self):
        """Demiurgus T-022: uma rolagem por ação. A mesma perícia de quem age contra quem resiste, de novo no turno, avisa
        CHECK_REPEAT (aviso até medir; rules/checks.json#forms.social_vs_sheet)."""
        tid = self.propose(player_input="[Persuasão · CAR] peço ao Bruno")

        def warn(*extra: str) -> set:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cli.main(["check", str(self.c.root), "--actor", PC, "--json", "--turn", tid, *extra])
            return {w["code"] for w in json.loads(buf.getvalue())["warnings"]}

        self.assertNotIn("CHECK_REPEAT", warn("--skill", "persuasao", "--vs", "npc_bruno"))
        self.assertIn("CHECK_REPEAT", warn("--skill", "persuasao", "--vs", "npc_bruno"))

    def test_group_without_sheet_resists_by_category(self):
        """Persuasão contra o conselho de três anciãos sem ficha. `--dc
        vs:elite_mortal` sozinho era CHECK_UNASKED e `--vs _group_anciaos` dava REF; o GM criou ficha só para destravar.
        O grupo gravado (ou nascido no turno) resiste pela categoria do --dc (rules/checks.json#forms: grupo = a maior)."""
        council = {"holder": "_group_anciaos", "group": {"who": "os três anciãos do conselho", "size": 3, "where": "loc_vila"},
                   "item": {"belief": "O rapaz pede pelos cinco presos", "source": "witnessed", "about": [PC]}}
        tid = self.propose(player_input="Pedir ao conselho que solte os cinco", knowledge_changes=[council])
        self.assertEqual(self.code(PC, None, "vs:elite_mortal", skill="persuasao", turn=tid), "CHECK_UNASKED")
        self.assertEqual(self.code(PC, None, "vs:elite_mortal", skill="persuasao", vs="_group_nada", turn=tid), "REF")
        self.assertEqual(self.code(PC, None, "vs:elite_mortal", skill="persuasao", vs="_group_anciaos"), "REF")  # sem o turno
        res = checks.run_check(self.c, PC, None, "vs:elite_mortal", skill="persuasao", vs="_group_anciaos", turn=tid,
                               rng=scripted(10))  # grupo nascido no turno proposto
        self.assertEqual((res["roll"]["vs"], res["roll"]["form"]), ("_group_anciaos", "pessoa"))
        apply_turn(self.c, tid)
        later = self.propose(player_input="Insistir com o conselho")
        checks.run_check(self.reopen(), PC, None, "vs:elite_mortal", skill="persuasao", vs="_group_anciaos", turn=later,
                         rng=scripted(10))  # grupo já gravado
        self.assertEqual(self.code(PC, None, "vs:_group_anciaos", skill="persuasao", turn=later), "REF")  # a CD é da categoria

    def test_table_contests_with_a_source_scale_by_attribute_band(self):
        """rules/checks.json#contests (decisão do autor, 2026-10-18: a lista fechada no SM recusava queda de braço e corrida):
        caso de mesa com fonte; sem arte, a faixa do atributo é a escala; no debate, o ofício soma como na resistência social."""
        res = checks.run_contest(self.c, PC, "queda_de_braco", "npc_bruno", rng=scripted(15, 10))
        self.assertEqual((res["roll"]["modifier"], res["opponent_roll"]["modifier"], res["roll"]["mode"]), (-1, 2, "normal"))
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "stats.attributes.FOR", 18, reason="marco:teste")])
        # contra o PC o dado roda (leva 366, rules/checks.json#scale_vs_pc): o NPC 2+ faixas acima rola com vantagem
        self.assertEqual(checks.run_contest(self.reopen(), "npc_bruno", "queda_de_braco", PC, rng=scripted(10, 10, 10))["roll"]["mode"], "adv")
        self.assertEqual(checks.run_contest(self.reopen(), PC, "queda_de_braco", "npc_bruno", rng=scripted(10))["roll"]["mode"], "dis")
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "profile.social_category", "elite_mortal")])
        res = checks.run_contest(self.reopen(), PC, "debate", "npc_bruno", rng=scripted(10))
        self.assertEqual(res["opponent_roll"]["modifier"], 4)  # CAR 10 → +0, elite +4
        self.assertIn("ofício elite_mortal +4", res["provenance"])

    def test_contest_is_a_closed_list_and_the_actor_must_beat_the_total(self):
        with self.assertRaises(EngineError) as ctx:
            checks.run_contest(self.c, PC, "duelo_de_poesia", "npc_bruno")
        self.assertEqual(ctx.exception.code, "CONTEST_UNKNOWN")
        with self.assertRaises(EngineError) as ctx:
            checks.run_contest(self.c, PC, "contramagia", "npc_bruno", attr="CAR")
        self.assertEqual(ctx.exception.code, "CONTEST_ATTRIBUTE")
        # contramagia: Ana CON 15 +2, água intermediário +2 = +4; Bruno CON 10, fogo iniciante +1; 1 rank acima → vantagem
        res = checks.run_contest(self.c, PC, "contramagia", "npc_bruno", rng=scripted(10))
        self.assertEqual((res["opponent_roll"]["total"], res["roll"]["total"], res["roll"]["mode"]), (11, 14, "adv"))
        self.assertEqual((res["roll"]["dc"], res["roll"]["degree"], res["roll"]["form"]), (12, "success", "disputa"))
        # desarme: Ana sem espada (FOR 8, AGI 10 → +0) contra Carla (espada intermediário, +2): 14 contra 12+2 → empate, ninguém solta
        res = checks.run_contest(self.c, PC, "desarme", "npc_carla", rng=scripted(12, 14))
        self.assertEqual(res["roll"]["degree"], "failure")
        self.assertIn("empate", res["tie"])
        # aparar deixou de ser disputa: é a reação ao golpe (engine attack --apara; rules/combat.json#defense)
        with self.assertRaises(EngineError) as ctx:
            checks.run_contest(self.c, PC, "aparar", "npc_carla", rng=scripted(12, 14))
        self.assertEqual(ctx.exception.code, "CONTEST_UNKNOWN")

    def test_contest_rolls_go_to_the_turn_and_apply(self):
        tid = self.propose()
        checks.run_contest(self.c, PC, "contramagia", "npc_bruno", turn=tid, rng=scripted(10))
        rolls = self.c.load(f"turns/{tid}.json")["rolls"]
        self.assertEqual([r["actor"] for r in rolls], ["npc_bruno", PC])
        apply_turn(self.c, tid)  # as duas rolagens estão no log e no registro: ROLL_HIDDEN e ROLL_DEGREE passam


class SkillCheckTest(SandboxCase):
    """Achado klein_caelwyn T000081: o check recebia --attr cru e o DM escolhia de cabeça; a vantagem do antecedente
    ia por --adv à mão (26 etiquetas [Antecedente] em 68 menus). A tabela rules/checks.json#skills diz o atributo,
    a arte que soma rank e, pelo config.background.domain_skills, onde o antecedente dá vantagem (SM 5-A item 7).
    Sem bônus de proficiência: os números do SM não mudam."""

    BG = {"previous_life": "físico em Tóquio", "profile": "especialista", "domains": ["física", "didática"],
          "domain_skills": {"física": ["investigacao", "conhecimento"], "didática": ["persuasao"]}}

    def test_skill_gives_the_attribute(self):
        res = checks.run_check(self.c, PC, None, "vs:comum", skill="persuasao", vs="npc_bruno", rng=scripted(10))
        self.assertEqual(res["roll"]["attribute"], "CAR")
        self.assertEqual(res["roll"]["skill"], "persuasao")
        self.assertIn("Persuasão → CAR (rules/checks.json#skills)", res["provenance"])
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(self.c, PC, "INT", "15", skill="persuasao")
        self.assertEqual(ctx.exception.code, "SKILL_ATTRIBUTE")
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(self.c, PC, None, "15", skill="arcana")
        self.assertEqual(ctx.exception.code, "BAD_SKILL")

    def test_social_test_of_the_pc_is_asked_by_the_player_or_by_who_resists(self):
        """Achado klein_caelwyn T000093: o jogador pediu um efeito respeitoso na posse, ninguém resistia, e o DM rolou
        Intimidação contra a corte; a falha virou medo e 'Calamidade'. Teste social do PC só com a etiqueta que o
        jogador escolheu (e então a perícia é a dela) ou com quem resiste declarado (--vs); fora disso, a régua decide."""
        def code(**kw):
            with self.assertRaises(EngineError) as ctx:
                checks.run_check(self.c, PC, None, "social:elite_mortal", rng=scripted(10), **kw)
            return ctx.exception.code

        free = self.propose(player_input="Assinar tirando a faixa, deixando o poder aparecer, com respeito")
        self.assertEqual(code(skill="intimidacao", turn=free), "CHECK_UNASKED")
        self.assertEqual(code(skill="intimidacao"), "CHECK_UNASKED")
        checks.run_check(self.c, PC, None, "social:elite_mortal", skill="persuasao", vs="npc_bruno", turn=free, rng=scripted(10))
        checks.run_check(self.c, "npc_bruno", None, "social:elite_mortal", skill="intimidacao", rng=scripted(10))  # NPC não é guardado
        checks.run_check(self.c, PC, None, "threat:E", skill="atletismo", turn=free, rng=scripted(10))  # risco físico segue com o DM
        from engine import turns as turns_mod

        turns_mod.discard_turn(self.c, free)
        tagged = self.propose(player_input="[Persuasão · CAR] Pegar o selo e pedir desculpas, leve, à sala")
        self.assertEqual(code(skill="intimidacao", turn=tagged), "SKILL_NOT_CHOSEN")
        self.assertEqual(code(skill="intimidacao", vs="npc_bruno", turn=tagged), "SKILL_NOT_CHOSEN")
        checks.run_check(self.c, PC, None, "social:elite_mortal", skill="persuasao", turn=tagged, rng=scripted(10))

    def test_failure_of_the_pc_is_less_effect_not_the_opposite(self):
        """Achado klein_caelwyn T000093: a falha deve render menos do que o PC quis, não o contrário
        (rules/checks.json#degrees.failure_meaning); o check lembra isso só quando o PC falha."""
        fail = checks.run_check(self.c, PC, None, "social:elite_mortal", skill="persuasao", vs="npc_bruno", rng=scripted(2))
        self.assertIn("não se cumpre, ou se cumpre menos", fail["failure"])
        self.assertNotIn("failure", checks.run_check(self.c, PC, None, "social:elite_mortal", skill="persuasao", vs="npc_bruno",
                                                     rng=scripted(19)))

    def test_rank_counts_only_for_an_art_of_the_skill(self):
        self.assertEqual(checks.run_check(self.c, PC, None, "15", skill="conhecimento", rank_of="agua", rng=scripted(10))["roll"]["modifier"],
                         checks.run_check(self.c, PC, "INT", "15", rank_of="agua", rng=scripted(10))["roll"]["modifier"])
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(self.c, PC, None, "15", skill="persuasao", rank_of="agua")
        self.assertEqual(ctx.exception.code, "SKILL_ART")

    def test_antecedent_domain_gives_advantage_only_where_declared(self):
        self.play(intent={"type": "meta.config"}, config={"origin": "reincarnated_no_patron", "background": self.BG})
        c = self.reopen()
        res = checks.run_check(c, PC, None, "15", skill="investigacao", domain="física", rng=scripted(4, 15))
        self.assertEqual((res["roll"]["mode"], res["roll"]["kept"]), ("adv", 15))
        self.assertIn("antecedente: física → vantagem (SM 5-A item 7; config.background.domain_skills)", res["provenance"])
        for skill, domain in (("persuasao", "física"), ("investigacao", "medicina")):
            with self.assertRaises(EngineError) as ctx:
                checks.run_check(c, PC, None, "15", skill=skill, domain=domain)
            self.assertEqual(ctx.exception.code, "ANTECEDENT_DOMAIN", (skill, domain))

    def test_domain_skills_name_real_domains_and_skills(self):
        for bad in ({"medicina": ["investigacao"]}, {"física": ["arcana"]}):
            self.assert_refused("BAD_DOMAIN_SKILLS", intent={"type": "meta.config"},
                                config={"origin": "reincarnated_no_patron", "background": dict(self.BG, domain_skills=bad)})

    def test_pc_ruler_reaches_recap_and_names_the_serious_scale(self):
        """Achado klein_caelwyn T000081: 'um soco meu deveria ter impacto até de voar, mas a régua fica lá embaixo' — o
        dano já era da escala Santo (7d8+4 = 36 em T000029), a prosa narrava pelo FOR. A régua do PC (atributo efetivo
        com impacto cotidiano no uso casual; rank das artes no uso a sério) sai no recap e no turn new."""
        from engine import memory

        ruler = R.scale_ruler(self.u, self.char())
        self.assertTrue(any(line.startswith("a sério: intermediario (agua)") for line in ruler), ruler)
        data = memory.recap(self.reopen())
        self.assertEqual(data["pc_ruler"], ruler)
        self.assertIn("📏 Régua do PC", memory.recap_text(data))

    def test_charisma_has_its_own_social_ruler(self):
        """Leva do Carisma (autor, 29/11): o CAR 34 saía na régua com o texto físico (lenda ambulante), igual à FOR.
        O CAR lê everyday_impact.CAR (o que a sala, a rua e a multidão fazem); os outros atributos seguem iguais."""
        from support import character

        ch = character("npc_x", attrs={"CAR": 34, "FOR": 34})
        ruler = R.scale_ruler(self.u, ch)
        car = next(line for line in ruler if line.startswith("CAR 34"))
        self.assertIn("girassol", car)
        self.assertNotIn("lenda ambulante", car)
        self.assertIn("lenda ambulante", next(line for line in ruler if line.startswith("FOR 34")))
        self.assertIn("a sala reage", R.attribute_band(self.u, 19, "CAR")[1])
        self.assertEqual(R.attribute_band(self.u, 19)[1], "assombro — a sala reage e comenta")  # sem atributo: a régua geral
        self.play(state_changes=[op("rules", "set", f"entities/characters/{PC}.json", "stats.attributes.CAR", 34)])
        self.assertIn("girassol", checks.run_check(self.reopen(), PC, "CAR", "social:comum")["scale"])

    def test_crowd_reacts_to_high_charisma_in_public(self):
        """Leva do Carisma (autor, 29/11): CAR efetivo 18+ em lugar público pede, no turn new, a reação da gente em volta,
        sem ficha (social.json#scene_cast.crowd, anel em_volta); fora de lugar privado (private_to, quarto, aposento)."""
        from support import character

        hi, lo = character("npc_x", attrs={"CAR": 34}), character("npc_x", attrs={"CAR": 17})
        self.assertIn("👀 Em volta (CAR 34, lugar público)", R.crowd_line(self.u, hi, {"kind": "mercado"}))
        self.assertIn("sem NPC novo", R.crowd_line(self.u, hi, None))  # lugar sem ficha: a rua
        self.assertIsNone(R.crowd_line(self.u, lo, {"kind": "mercado"}))
        self.assertIsNone(R.crowd_line(self.u, hi, {"kind": "mercado", "private_to": []}))
        self.assertIsNone(R.crowd_line(self.u, hi, {"kind": "quarto"}))

        def turn_new():
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cli.main(["turn", "new", str(self.c.root), "--input", "atravesso a feira"])
            turns_mod.discard_turn(self.reopen(), buf.getvalue().split()[1])  # «📝 T000xxx criado»: o turno em branco sai
            return buf.getvalue()

        self.assertNotIn("👀 Em volta", turn_new())
        self.play(state_changes=[op("rules", "set", f"entities/characters/{PC}.json", "stats.attributes.CAR", 34)])
        self.assertIn("👀 Em volta (CAR 34, lugar público)", turn_new())

    def test_ruler_carries_the_players_combat_style(self):
        """Achado klein_caelwyn T000190–T000192: o menu pôs a espada do inimigo na mão do PC que luta de mãos nuas.
        O jeito de lutar que o jogador declarou (profile.combat_style) sai na régua do turn new, a cada turno; sem o
        campo, nada muda."""
        self.assertFalse(any(line.startswith("estilo de luta") for line in R.scale_ruler(self.u, self.char())))
        ch = self.char()
        ch["profile"]["combat_style"] = "mãos nuas, nunca arma"
        self.assertIn("estilo de luta (do jogador; o menu respeita): mãos nuas, nunca arma", R.scale_ruler(self.u, ch))

    def test_check_prints_the_scale_of_the_attribute(self):
        """Impacto cotidiano (SM §6): a faixa do atributo efetivo sai junto com o dado, para a prosa narrar no piso."""
        res = checks.run_check(self.c, PC, "CAR", "15", rng=scripted(10))
        self.assertTrue(res["scale"].startswith("📏 CAR 12: gente comum"))

    def test_speed_follows_the_agi_band(self):
        """SM §6: AGI 21-25 corre mais que cavalo; 26-30 o olho comum não acompanha; 31-40 deixa o som para trás
        (rules/attributes.json#speed_by_band; bench_escala P5: 30× reprovou, 50× passa). Poder com mechanics.speed_band
        sobe a faixa; dois não somam."""
        from support import character, op

        self.assertIsNone(R.speed(self.u, character("npc_x")))  # gente comum: nada a dizer
        self.assertIn("3× (≈ 21 m/s)", R.speed(self.u, character("npc_x", attrs={"AGI": 22})))
        ao = character("npc_x", attrs={"AGI": 18})
        ao["abilities"]["traits"] = [{"id": "passo", "name": "Passo", "mechanics": {"speed_band": 1}}]
        self.assertIn("3× (≈ 21 m/s)", R.speed(self.u, ao))  # 1,5× sobe uma faixa
        ao["abilities"]["heritage"] = [{"name": "Ao", "discipline": "terra", "mechanics": {"speed_band": 2}}]
        self.assertIn("10× (≈ 70 m/s) (AGI 18, +2 faixa por Ao)", R.speed(self.u, ao))  # vale o maior; somados dariam 50×
        self.assertIn("fenômeno", R.speed(self.u, character("npc_x", attrs={"AGI": 45})))
        self.play(state_changes=[op("rules", "set", f"entities/characters/{PC}.json", "stats.attributes.AGI", 22)])
        self.assertIn("deslocamento 3×", checks.run_check(self.reopen(), PC, "AGI", "mundo:A", why="corrida contra a fera A",
                                                                     rng=scripted(10))["scale"])
        self.assertTrue(any("deslocamento 3×" in line for line in R.scale_ruler(self.u, self.char())))
        from engine import memory

        self.assertIn("deslocamento 3×", memory.recap(self.reopen())["pc"]["speed"])  # o status mostra
