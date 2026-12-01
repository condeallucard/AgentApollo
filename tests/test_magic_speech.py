"""Falar a magia (SM §14: forma, potência, velocidade): o jogador declara o efeito e o engine acha rank e sobrecarga.

Decisões do autor de 2026-10-11 sobre o achado do encantamento (dev/achados_feitos.md; bench arquivo/playtest:dev/playtest/magia_bench.py):
1 rota pelo efeito (--escala) · 2 potência em mana (--mana, maior degrau que cabe) · 3 forma obrigatória · 4 velocidade
só registro · 5 quem conjura em silêncio encanta por padrão, e encantar o que domina em silêncio é o canto pleno (SM §17)
· 6 efeito do último rank só de conjurador desse rank (SM §17) · 7 magia mista com CON CD 15; falha = metade da mana.
"""

from __future__ import annotations

import json
import unittest

from support import SandboxCase, character, create

from engine import magic
from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn
from engine.errors import EngineError

MAGA = "npc_maga"


def maga(disciplines: dict, silent: list, mana: int = 1500, cid: str = MAGA) -> dict:
    return dict(character(cid, disciplines=disciplines, mana=(mana, mana), attrs={"CON": 14}),
                abilities={"disciplines": disciplines, "silent_casting": silent, "sword": {"school": None, "rank": None},
                           "touki": None, "techniques": [], "traits": [], "languages": ["lingua_humana"]})


class SpeakMagicTest(SandboxCase):
    def setUp(self):
        super().setUp()
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", f"entities/characters/{MAGA}.json",
                   maga({"agua": "santo", "fogo": "avancado", "vento": "avancado"}, ["agua", "vento"]))])

    def code(self, fn, *a, **kw) -> str:
        with self.assertRaises(EngineError) as ctx:
            fn(*a, **kw)
        return ctx.exception.code

    def test_silent_caster_chants_full_by_default(self):
        """Decisão 5: o padrão do mundo é encantar (SM §17); quem domina em silêncio e encanta SEMPRE amplifica, e o
        encantamento completo do rank é o canto pleno (×3 sem pagar a mana extra, 1 rodada, anuncia)."""
        c = self.reopen()
        r = magic.plan_cast(c, MAGA, "agua", "avancado")["cast"]
        self.assertEqual((r["chant"], r["amplifies"], r["potency_multiplier"]), ("pleno", True, 2.5))
        r = magic.plan_cast(c, MAGA, "agua", "avancado", silent=True)["cast"]
        self.assertEqual((r["chant"], r["amplifies"], r["potency_multiplier"]), (None, False, 1.0))  # silêncio é pedido
        r = magic.plan_cast(c, MAGA, "fogo", "avancado")["cast"]
        self.assertEqual((r["chant"], r["amplifies"]), (None, False))  # fogo não é silencioso: encanta por necessidade

    def test_chosen_chant_is_the_players(self):
        """`--chant nome` sem o jogador dizer o nome. Sem pedido vale o pleno
        (decisão 5); outro canto é pedido do jogador, e o texto do canto é fala do PC."""
        c = self.reopen()
        said = lambda **kw: any("canto nome escolhido" in w for w in magic.plan_cast(c, MAGA, "agua", "avancado", **kw)["warnings"])
        self.assertFalse(said())
        self.assertFalse(said(chant="pleno"))
        self.assertTrue(said(chant="nome"))

    def test_route_by_effect_picks_rank_and_overcharge(self):
        """Decisão 1: o DM lê o efeito na escada (ranks.json#impact_scale…) e o engine escolhe o feitiço no maior rank
        ≤ min(ficha, escala) e a menor sobrecarga que chega lá; acima do tanque, não alcança."""
        c = self.reopen()
        self.assertEqual(magic.route_cast(c, MAGA, "agua", escala="avancado", silent=True), ("avancado", 1))
        self.assertEqual(magic.route_cast(c, MAGA, "agua", escala="rei", silent=True), ("santo", 5))  # ×5 = +1 rank
        self.assertEqual(magic.route_cast(c, MAGA, "agua", escala="rei"), ("santo", 2))  # canto pleno: ×2 pago = ×6
        self.assertEqual(self.code(magic.route_cast, c, MAGA, "agua", escala="imperial", silent=True), "SCALE_OUT_OF_REACH")
        self.assertEqual(self.code(magic.route_cast, c, MAGA, "agua", rank="santo", escala="rei"), "BAD_ARGS")

    def test_potency_in_mana_takes_the_largest_step_that_fits(self):
        """Decisão 2: --mana N é a potência; o engine usa o maior degrau de sobrecarga que cabe em N e não gasta a sobra."""
        c = self.reopen()
        self.assertEqual(magic.route_cast(c, MAGA, "agua", rank="avancado", mana=230, silent=True), ("avancado", 5))
        self.assertEqual(magic.route_cast(c, MAGA, "agua", rank="avancado", mana=100, silent=True), ("avancado", 2))
        self.assertEqual(magic.route_cast(c, MAGA, "agua", escala="avancado", mana=1200, silent=True), ("avancado", 10))
        self.assertEqual(self.code(magic.route_cast, c, MAGA, "agua", escala="rei", mana=300, silent=True), "MANA_DECLARED_SHORT")

    def test_top_rank_effect_needs_a_caster_of_that_rank(self):
        """Decisão 6: 'só escala CONTINENTAL toma dias reais a um conjurador de rank Deus' (SM §17). Antes, Santo com canto
        ritual + ×50 chegava a Deus (o Klein por 100 de mana, com o redutor dos Seis Olhos); a amplificação para no penúltimo
        rank."""
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_rainha.json", maga({"agua": "rei"}, ["agua"], cid="npc_rainha"))])
        c = self.reopen()
        r = magic.plan_cast(c, "npc_rainha", "agua", "rei", overcharge=5, chant="ritual")
        self.assertEqual(r["cast"]["effective_rank"], "imperial")  # rei +1 ritual +1 ×5 = deus, que pede conjuradora Deus
        self.assertTrue(any("SM §17" in w for w in r["warnings"]))
        self.assertEqual(self.code(magic.route_cast, c, "npc_rainha", "agua", escala="deus", chant="ritual"), "SCALE_OUT_OF_REACH")
        self.assertEqual(magic.route_cast(c, "npc_rainha", "agua", escala="imperial", chant="ritual"), ("rei", 1))

    def test_form_is_required_and_speed_is_recorded(self):
        """Decisões 3 e 4: a forma vai ao registro (o DM sabe que feitiço saiu); a velocidade só é gravada."""
        tid = self.propose()
        c = self.reopen()
        plan = magic.plan_cast(c, MAGA, "agua", "avancado", silent=True, forma="lâmina de gelo girando rente ao chão",
                               velocidade="rápida como flecha")
        self.assertIn("lâmina de gelo", plan["line"])
        rec = magic.attach_cast(c, tid, plan["cast"])
        self.assertEqual(rec["velocidade"], "rápida como flecha")
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        tid = self.propose()
        c = self.reopen()
        magic.attach_cast(c, tid, magic.plan_cast(c, MAGA, "agua", "avancado", silent=True)["cast"])
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("CAST_NO_FORM", ctx.exception.report.codes())

    def test_mixed_magic_needs_both_ranks_and_the_con_check(self):
        """Decisão 7 (SM §14): mista exige Avançado nos dois elementos e CON CD 15; o feitiço fica no rank do menor. Falha
        no teste = o feitiço não sai e custa metade da mana (como a interrupção, SM §17)."""
        c = self.reopen()
        r = magic.plan_cast(c, MAGA, "agua+vento", "avancado", forma="tempestade elétrica")["cast"]
        self.assertEqual((r["caster_rank"], r["cost"], r["mixed_check"]), ("avancado", 40, None))
        self.assertEqual(self.code(magic.plan_cast, c, MAGA, "agua+vento", "santo"), "RANK_TOO_LOW")
        self.assertEqual(self.code(magic.plan_cast, c, MAGA, "agua+cura", "avancado"), "BAD_MIXED")
        failed = magic.plan_cast(c, MAGA, "agua+vento", "avancado", mixed_degree="failure")["cast"]
        self.assertEqual((failed["cost"], failed["effective_rank"], failed["damage"]), (20, None, None))
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_aprendiz.json", maga({"agua": "santo", "vento": "intermediario"}, [],
                                                                         cid="npc_aprendiz"))])
        self.assertEqual(self.code(magic.plan_cast, self.reopen(), "npc_aprendiz", "agua+vento", "intermediario"),
                         "MIXED_RANK_TOO_LOW")

    def test_apply_reads_the_mixed_check_from_the_turn(self):
        tid = self.propose(narrative="— Vento e água, rasguem o céu! — e a tempestade estala.")
        c = self.reopen()
        rec = magic.cast_on_turn(c, tid, MAGA, "agua+vento", "avancado", forma="tempestade elétrica", rng=lambda n: 1,
                                 verso="Vento e água, rasguem o céu")["cast"]
        self.assertEqual((rec["mixed_check"], rec["cost"]), ("critical_failure", 20))
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char(MAGA)["stats"]["mana"]["current"], 1480)
        tid = self.propose()
        c = self.reopen()
        plan = magic.plan_cast(c, MAGA, "agua+vento", "avancado", forma="tempestade elétrica")
        magic.attach_cast(c, tid, plan["cast"])
        with self.assertRaises(ValidationFailed) as ctx:  # sem o teste de CON no turno
            apply_turn(self.reopen(), tid)
        self.assertIn("CAST_MIXED_CHECK", ctx.exception.report.codes())

    def test_full_chant_needs_its_verse_in_the_narrative(self):
        """Recado nº 4 do Designer: 2 de 7 turnos de canto pleno saíram sem verso (policies/narration.md §4, 'O canto é
        cena'). O pleno e o ritual pedem --verso, recusado antes de rolar (CAST_NO_VERSE), e o verso vai literal à
        narração, sem caixa nem pontuação de borda (VERSE_NOT_NARRATED); o canto curto não pede."""
        verse = "Água que dorme, levanta"
        tid = self.propose(narrative="A maga ergue a mão. — Água que dorme, levanta! — e o rio sobe.")
        self.assertEqual(self.code(magic.cast_on_turn, self.reopen(), tid, MAGA, "agua", "avancado", forma="o rio sobe"),
                         "CAST_NO_VERSE")
        magic.cast_on_turn(self.reopen(), tid, MAGA, "agua", "avancado", forma="a margem treme", chant="curto")
        rec = magic.cast_on_turn(self.reopen(), tid, MAGA, "agua", "avancado", forma="o rio sobe", verso=verse)["cast"]
        self.assertEqual(rec["verso"], verse)
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        tid = self.propose(narrative="A maga ergue a mão, e o rio sobe.")
        magic.cast_on_turn(self.reopen(), tid, MAGA, "agua", "avancado", forma="o rio sobe", verso=verse)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("VERSE_NOT_NARRATED", ctx.exception.report.codes())

    def test_healing_cast_shows_the_healing_scale_not_damage(self):
        """A cura saía com "dano 4d8 × 2.5". Cura e desintoxicação
        (rules/magic.json#healing_table.applies_to) medem pela escada da cura (SM §15); o fogo segue com dano."""
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_cura.json",
                   maga({"cura": "santo", "desintoxicacao": "santo", "fogo": "avancado"}, ["cura"], cid="npc_cura"))])
        c, table = self.reopen(), self.u.rules("magic")["healing_table"]
        for disc in ("cura", "desintoxicacao"):
            res = magic.plan_cast(c, "npc_cura", disc, "avancado", forma="luz azul")
            self.assertEqual((res["cast"]["damage"], res["cast"]["healing"]), (None, table[res["cast"]["effective_rank"]]))
            self.assertNotRegex(res["line"] + res["provenance"], r"dano \d")
            self.assertIn("cura: ", res["line"])
            self.assertIn("combat.json#hp_recovery.magic_heal", res["provenance"])  # klein T000013 (SL-08): quantos PV
        self.assertIn("magic_heal", self.u.rules("combat")["hp_recovery"])
        fire =magic.plan_cast(c, "npc_cura", "fogo", "avancado", forma="chama")["cast"]
        self.assertEqual((fire["damage"], "healing" in fire), ("4d8", False))

    def test_healing_cast_needs_the_healing_in_the_state(self):
        """dante T000130 proposto: Cura avançada em Rolf (80/300) só com o gasto de mana. Alvo ferido com ficha (intent.targets
        ou o nome na forma) pede a operação com reason cura:<id>; alvo sem ficha (klein T000195) passa."""
        from support import op

        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_cura.json", maga({"cura": "santo"}, ["cura"], cid="npc_cura")),
            op("rules", "inc", "entities/characters/npc_bruno.json", "stats.hp.current", -6, reason="queda")])
        bruno = "entities/characters/npc_bruno.json"
        for intent, forma in (({"type": "magic.cast", "targets": ["npc_bruno"]}, "luz azul"),
                              ({"type": "magic.cast"}, "luz azul no ombro de Bruno")):
            tid = self.propose(intent=intent, scene={"present": ["npc_cura", "npc_bruno"]})
            magic.cast_on_turn(self.reopen(), tid, "npc_cura", "cura", "iniciante", forma=forma, silent=True)
            with self.assertRaises(ValidationFailed) as ctx:
                apply_turn(self.reopen(), tid)
            self.assertIn("CAST_NO_HEAL", ctx.exception.report.codes())
        c = self.reopen()
        rel = f"turns/{tid}.json"
        t = c.load_copy(rel)
        t["state_changes"].append(op("rules", "inc", bruno, "stats.hp.current", 6, reason="cura:c1 fecha o ombro"))
        c.write_now(rel, t)
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        tid = self.propose(intent={"type": "magic.cast"})  # ninguém com ficha ferido: o guarda sem ficha
        magic.cast_on_turn(self.reopen(), tid, "npc_cura", "cura", "iniciante", forma="mão na coxa do guarda", silent=True)
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])

    def test_healing_below_the_stand_rank_only_stabilizes_the_dying(self):
        """healing_table.stands_up_from (DEV-20261201-SL-12, klein T000020): a cura D levantou o Klein a PV 0, e o SL reserva ao B
        o 'põe de pé quem caiu'. Abaixo do rank a cura só estabiliza; do rank em diante devolve o PV. O MT não tem a chave."""
        from support import op

        path = self.root / "universes" / "mushoku_tensei" / "rules" / "magic.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["healing_table"]["stands_up_from"] = "avancado"
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        bruno = "entities/characters/npc_bruno.json"
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_cura.json", maga({"cura": "santo"}, ["cura"], cid="npc_cura")),
            op("rules", "inc", bruno, "stats.hp.current", -50, reason="queda"),
            op("rules", "append", bruno, "conditions", {"id": "morrendo"}, reason="queda")])
        for rank, refused in (("iniciante", True), ("avancado", False)):
            tid = self.propose(intent={"type": "magic.cast", "targets": ["npc_bruno"]}, scene={"present": ["npc_cura", "npc_bruno"]})
            res = magic.cast_on_turn(self.reopen(), tid, "npc_cura", "cura", rank, forma="luz azul", silent=True)
            self.assertEqual("só estabiliza" in res["provenance"], refused)
            c = self.reopen()
            t = c.load_copy(f"turns/{tid}.json")
            t["state_changes"].append(op("rules", "inc", bruno, "stats.hp.current", 6, reason=f"cura:{res['cast']['id']} fecha"))
            c.write_now(f"turns/{tid}.json", t)
            if refused:
                with self.assertRaises(ValidationFailed) as ctx:
                    apply_turn(self.reopen(), tid)
                self.assertIn("HEAL_NO_STAND", ctx.exception.report.codes())
                turns_mod.discard_turn(self.reopen(), tid)
            else:
                self.assertTrue(apply_turn(self.reopen(), tid)["ok"])


if __name__ == "__main__":
    unittest.main()
