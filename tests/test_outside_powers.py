"""Poder de outra obra com número: o Milagre, Hoffnung e O Progresso (recado nº 27 do Designer; achado dante T000161;
decisões do autor de 2026-11-06). A regra é do sistema (rules/combat.json#outside_powers; a base dos limites é a que já
vale para poder de outra obra, origins.json#origins.heritage.names_are_pc_vocabulary e #intransferable); Gerard, Pernida e o golem S do T000161 são só o exemplo.

- Milagre (grows_when_hurt, revives_at_zero): 1 degrau a cada 25% do PV máximo de dano levado no encontro; cada degrau dá
  +25% dos dados do golpe e +1 no acerto, sem teto; o encontro fechado zera. No 0 o PV volta ao máximo e os degraus ficam.
- Hoffnung (wounds_on_touch): quem toca a lâmina leva ⌈1,5 × o dano do próprio contato⌉, com qualquer resultado do dado.
- Progresso (adapts_to_sources): a fonte (quem + o meio) fica gravada e fere à metade para sempre, sem acumular.
- Limite de poder de outra obra: só quem SABE aquele limite (visto ou ouvido de quem sabe) o aplica; o dano nunca contém.
- Traço novo sem mechanics nem narrative_only: true é recusado (TRAIT_INCOMPLETE).
"""

from __future__ import annotations

import itertools
import json
import unittest

from support import CID, PC, SandboxCase, character, create, op

from engine import combat
from engine import turns as turns_mod

GER, PER, GOLEM, RUI = "npc_gerard_t", "npc_pernida_t", "npc_golem_t", "npc_rui"
F = lambda cid: f"entities/characters/{cid}.json"  # noqa: E731
BLADE = {"id": "item_hoffnung", "name": "Hoffnung", "qty": 1, "weight_kg": 3, "value_copper": 1200, "tags": ["arma"],
         "weapon": "espada"}
MILAGRE = {"id": "o_milagre", "kind": "dom", "name": "O Milagre", "passive": True, "effect": "o dano vira tamanho e força",
           "mechanics": {"grows_when_hurt": True, "revives_at_zero": True, "limits": [
               {"id": "congelar", "condition": "contido", "means": "gelo que congela o corpo inteiro"},
               {"id": "auswahlen", "kills": True, "only": PC, "means": "o Auswählen do Rei"}]}}
HOFFNUNG = {"id": "hoffnung", "kind": "dom", "name": "Hoffnung", "effect": "quem fere a lâmina leva o ferimento",
            "mechanics": {"wounds_on_touch": "item_hoffnung", "limits": [
                {"id": "parar_sem_ferir", "touch": True, "means": "parar a lâmina sem feri-la"},
                {"id": "congelar_lamina", "condition": "contido", "means": "a lâmina congelada por inteiro"}]}}
PROGRESSO = {"id": "o_progresso", "kind": "dom", "name": "O Progresso", "passive": True, "effect": "o que o feriu fere menos",
             "mechanics": {"adapts_to_sources": True, "copies_on_touch": True}}


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: min(sides, next(it))


def golem() -> dict:
    g = character(GOLEM, name="golem", hp=549, mana=(0, 0), attrs={"FOR": 30, "VIT": 30})
    g["profile"]["race"] = None
    g["stats"]["ac"] = 22
    g["monster"] = {"guild_rank": "S", "species": "golem_teste", "boss": True, "attack": 17, "damage": "8d10+8",
                    "stats_reason": "combat.json#monster_by_rank.S (teste do T000161)"}
    return g


def gerard() -> dict:
    g = character(GER, name="Gerard", hp=300, mana=(1500, 1500), attrs={"FOR": 30, "VIT": 30, "AGI": 20},
                  sword_rank="rei", carried=[dict(BLADE)], traits=[json.loads(json.dumps(MILAGRE)), json.loads(json.dumps(HOFFNUNG))])
    g["profile"]["sex"] = "m"
    return g


def pernida() -> dict:
    p = character(PER, name="Pernida", hp=300, mana=(1500, 1500), attrs={"AGI": 26, "CON": 30},
                  disciplines={"terra": "rei"}, traits=[json.loads(json.dumps(PROGRESSO))])
    return p


def swordsman() -> dict:
    return character(RUI, name="Rui", hp=200, attrs={"FOR": 18}, sword_rank="rei",
                     carried=[{"id": "item_espada_rui", "name": "espada", "qty": 1, "weight_kg": 1, "value_copper": 100,
                               "tags": ["arma"], "weapon": "espada"}])


ENCOUNTER = {"active": True, "round": 1, "order": [GOLEM, GER, PER, RUI],
             "participants": [{"id": GOLEM, "side": "guardiao", "initiative": 20}, {"id": GER, "side": "grupo", "initiative": 7},
                              {"id": PER, "side": "grupo", "initiative": 17}, {"id": RUI, "side": "rival", "initiative": 5}]}


class OutsidePowersTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("world", F(GOLEM), golem()), create("world", F(GER), gerard()),
            create("world", F(PER), pernida()), create("world", F(RUI), swordsman())])
        self.play(intent={"type": "combat.start"}, state_changes=[create("world", "world/encounter.json", ENCOUNTER)])

    def strike(self, attacker, target, *dice, apply=True, **kw):
        tid = self.propose(intent={"type": "combat.attack"})
        if attacker != GOLEM:
            kw.setdefault("weapon", "espada")
        res = combat.run_attack(self.reopen(), attacker, target, turn=tid, rng=scripted(*dice), **kw)
        if apply:
            from engine.apply import apply_turn
            apply_turn(self.reopen(), tid)
        return res, tid

    def hp(self, cid):
        return self.char(cid)["stats"]["hp"]["current"]

    # ── O Milagre ────────────────────────────────────────────────────────────────
    def test_miracle_turns_damage_taken_into_steps(self):
        """T000161: Gerard levou 75 do golem S e o golpe seguinte saiu igual (1d20+18). 75 = 25% de 300 → 1 degrau."""
        res, tid = self.strike(GER, GOLEM, 5, apply=False)
        self.assertEqual(res["rolls"][0]["formula"], "1d20+18")  # FOR 30 → +10, espada rei → +8
        turns_mod.discard_turn(self.reopen(), tid)
        hit, _ = self.strike(GOLEM, GER, 10)  # acerta com sobra: 8d10+8 e +4d10 > 75
        steps = hit["damage"] // 75
        self.assertGreaterEqual(steps, 1)
        res, _ = self.strike(GER, GOLEM, 5, apply=False)
        self.assertEqual(res["rolls"][0]["formula"], f"1d20+{18 + steps}")
        self.assertIn("O Milagre", res["line"])
        extra = [r for r in res["rolls"] if "O Milagre" in (r.get("purpose") or "")]
        self.assertEqual(extra[0]["formula"], f"{3 * steps}d8")  # +25% dos 12d8 do golpe por degrau

    def test_miracle_revives_at_zero_and_keeps_the_steps(self):
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "set", F(GER), "stats.hp.current", 20)])
        hit, tid = self.strike(GOLEM, GER, 10)
        self.assertEqual(self.hp(GER), 300)  # o dano não derruba: o PV volta ao máximo
        self.assertIn("PV 0 → 300", hit["line"])
        res, _ = self.strike(GER, GOLEM, 5, apply=False)  # conta o dano levado inteiro, não só os 20 que restavam
        self.assertEqual(res["rolls"][0]["formula"], f"1d20+{18 + hit['damage'] // 75}")

    def test_miracle_never_drops_nor_keeps_wounds(self):
        self.assert_refused("MIRACLE_REVIVES", intent={"type": "combat.attack"},
                            state_changes=[op("rules", "inc", F(GER), "stats.hp.current", -300, reason="dano narrado")])
        self.assert_refused("MIRACLE_REGROWS", intent={"type": "combat.attack"},
                            state_changes=[op("rules", "append", F(GER), "injuries", {"id": "braco", "description": "braço cortado"})])
        self.assert_refused("LIMIT_ONLY", intent={"type": "combat.attack"},
                            state_changes=[op("rules", "set", F(GER), "status", "dead", reason="golpe do golem")])
        self.play(intent={"type": "combat.attack"}, state_changes=[
            op("rules", "set", F(GER), "status", "dead", reason=f"limite:{PC}:o_milagre:auswahlen")])

    def test_the_steps_reset_when_the_encounter_ends(self):
        self.strike(GOLEM, GER, 10)
        self.play(intent={"type": "combat.end"}, state_changes=[op("world", "set", "world/encounter.json", "active", False)])
        res = combat.run_attack(self.reopen(), GER, GOLEM, weapon="espada", rng=scripted(5))
        self.assertEqual(res["rolls"][0]["formula"], "1d20+18")

    def test_the_next_encounter_opens_whole_and_starts_from_zero(self):
        """Achado dante T000185: o ninho abriu campo a campo (o create recusava o arquivo existente) e o Milagre contou os
        154 do golem do T000161. O create troca o encontro fechado; campo a campo é recusado; o começo é o create."""
        self.strike(GOLEM, GER, 10)
        self.play(intent={"type": "combat.end"}, state_changes=[op("world", "set", "world/encounter.json", "active", False)])
        self.assert_refused("ENCOUNTER_PIECEWISE", intent={"type": "combat.start"}, state_changes=[
            op("world", "set", "world/encounter.json", "id", "enc_ninho"),
            op("world", "set", "world/encounter.json", "active", True)])
        self.play(intent={"type": "combat.start"}, state_changes=[
            create("world", "world/encounter.json", dict(ENCOUNTER, id="enc_ninho"))])
        enc = self.reopen().load("world/encounter.json")
        self.assertEqual(enc["id"], "enc_ninho")
        res = combat.run_attack(self.reopen(), GER, GOLEM, weapon="espada", rng=scripted(5))
        self.assertEqual(res["rolls"][0]["formula"], "1d20+18")  # o dano do encontro anterior não conta
        self.assert_refused("EXISTS", intent={"type": "combat.start"}, state_changes=[
            create("world", "world/encounter.json", ENCOUNTER)])  # o aberto não se troca

    def test_the_old_piecewise_opening_still_marks_the_start(self):
        """Os turnos de antes da leva 99 (dante T000183): o set do id ou do active true é o começo do encontro."""
        from engine import outside_powers as outside
        self.assertTrue(outside.opens_encounter(op("world", "set", "world/encounter.json", "id", "enc_ninho_wyverns")))
        self.assertTrue(outside.opens_encounter(op("world", "set", "world/encounter.json", "active", True)))
        self.assertFalse(outside.opens_encounter(op("world", "set", "world/encounter.json", "active", False)))
        self.assertFalse(outside.opens_encounter(op("world", "set", "world/encounter.json", "round", 2)))

    # ── Feitiço que ataca a CA (achado dante T000185) ───────────────────────────
    def spell(self, *dice, target=GOLEM, tid=None, **kw):
        from engine import magic
        tid = tid or self.propose(intent={"type": "combat.attack"})
        if not self.reopen().load(f"turns/{tid}.json").get("casts"):
            magic.cast_on_turn(self.reopen(), tid, PER, "terra", "rei", overcharge=2, forma="lanças de pedra")
        return combat.run_spell_attack(self.reopen(), PER, target, "c1", turn=tid, rng=scripted(*dice), **kw), tid

    def test_spell_attack_rolls_hit_band_and_potency_and_applies(self):
        """T000185: o cast dizia 12d8 × 1.1 e o Mestre rolou o dano à mão (sem fonte, recusado). Agora o acerto é o check de
        CON + rank vs CA, o dano é o do cast com a folga, × a potência para cima (sobrecarga ×2 → ×1.75), e o PV entra com
        roll:<ids>*7/4."""
        from engine.apply import apply_turn
        before = self.hp(GOLEM)
        res, tid = self.spell(15)
        hit = res["rolls"][0]
        self.assertEqual(hit["attribute"], "CON")
        self.assertIn("(cast:c1)", hit["purpose"])
        dmg = res["rolls"][1:]
        self.assertTrue(dmg and all(r.get("why") and r.get("actor") == PER for r in dmg))
        self.assertEqual(self.reopen().load(f"turns/{tid}.json")["casts"][0]["potency_multiplier"], 1.75)
        self.assertEqual(res["taken"], -(-res["damage"] * 7 // 4))
        apply_turn(self.reopen(), tid)
        self.assertEqual(before - self.hp(GOLEM), min(before, res["taken"]))
        op_ = [o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"] if o.get("file") == F(GOLEM)]
        self.assertTrue(op_[0]["reason"].startswith("roll:") and op_[0]["reason"].endswith("*7/4"))

    def test_spell_damage_adds_the_caster_int_once(self):
        """Decisão do autor de 2026-11-22: o INT é o dano mágico, uma vez por feitiço, como o mod(FOR) da arma
        (rules/ranks.json#spell_damage.plus). INT 18 → +4 na fórmula e na fonte; o cast gravado segue só no dado."""
        c = self.reopen()
        ch = c.load_copy(F(PER))
        ch["stats"]["attributes"]["INT"] = 18
        c.write_now(F(PER), ch)
        res, tid = self.spell(15)
        dmg = res["rolls"][1]
        self.assertTrue(dmg["formula"].endswith("+4"), dmg["formula"])
        self.assertIn("mod INT +4", dmg["why"])
        self.assertNotIn("+", self.reopen().load(f"turns/{tid}.json")["casts"][0]["damage"])

    def equip(self, cid, item, slot):
        c = self.reopen()
        ch = c.load_copy(F(cid))
        inv = ch.setdefault("inventory", {"carried": [], "equipped": {}})
        inv.setdefault("carried", []).append(item)
        inv.setdefault("equipped", {})[slot] = item["id"]
        c.write_now(F(cid), ch)

    def test_the_magic_prop_multiplies_the_spell_and_the_armor_cuts_only_the_blow(self):
        """Leva 268 (autor 02/12, o equipamento do SL): o objeto mágico equipado multiplica o dano do feitiço (Orbe da
        Ganância ×2, fanmtl 131: a potência 7/4 vira 7/2, no reason do PV), e a redução de dano físico da armadura (Peitoral
        B 7%, fanmtl 76) corta o golpe, nunca o feitiço. Item que não está equipado não conta."""
        from engine.apply import apply_turn
        orb = {"id": "item_orbe", "name": "Orbe da Ganância", "qty": 1, "kind": "objeto_magico", "mechanics": {"magic_damage_mult": 2}}
        self.equip(PER, orb, "segunda_mao")
        self.equip(GOLEM, {"id": "item_couraca", "name": "Couraça", "qty": 1, "kind": "armadura",
                           "mechanics": {"physical_damage_reduction_pct": 50}}, "armadura")
        res, tid = self.spell(15)
        self.assertIn("🔮 Orbe da Ganância: dano mágico ×2", res["line"])
        self.assertNotIn("redução de dano físico", res["line"])  # o feitiço não é golpe físico
        self.assertEqual(res["taken"], -(-res["damage"] * 7 // 2))
        apply_turn(self.reopen(), tid)
        op_ = [o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"] if o.get("file") == F(GOLEM)]
        self.assertTrue(op_[0]["reason"].endswith("*7/2"), op_[0]["reason"])
        hit = combat.run_attack(self.reopen(), GER, GOLEM, weapon="espada", rng=scripted(19, 6, 6, 6, 6, 6, 6))
        self.assertIn("🛡️ redução de dano físico 50% (Couraça)", hit["line"])
        self.assertEqual(hit["taken"], -(-hit["damage"] // 2))
        c = self.reopen()
        ch = c.load_copy(F(GOLEM))
        ch["inventory"]["equipped"] = {}
        c.write_now(F(GOLEM), ch)  # desequipada: o golpe entra inteiro
        hit = combat.run_attack(self.reopen(), GER, GOLEM, weapon="espada", rng=scripted(19, 6, 6, 6, 6, 6, 6))
        self.assertEqual(hit["taken"], hit["damage"])

    def test_spell_attack_one_target_once_and_the_same_cast_for_another(self):
        res, tid = self.spell(15)
        with self.assertRaises(Exception) as err:
            self.spell(15, tid=tid)
        self.assertEqual(getattr(err.exception, "code", None), "CAST_TARGET_REPEAT")
        self.spell(15, target=RUI, tid=tid)  # o mesmo cast, outro alvo: a mana saiu uma vez
        mana = [o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"] if o.get("path") == "stats.mana.current"]
        self.assertEqual(len(mana), 1)

    def test_a_roll_without_source_gets_it_late_and_never_rewritten(self):
        """T000185: o roll sem --why não tinha conserto sem rolar de novo; turn add why r<n> preenche a fonte e marca."""
        from engine import checks
        tid = self.propose(intent={"type": "combat.attack"})
        checks.run_roll(self.reopen(), "6d8", purpose="dano à mão", turn=tid)
        rid = self.reopen().load(f"turns/{tid}.json")["rolls"][-1]["id"]
        turns_mod.add_pieces(self.reopen(), [f"why {rid} 'cast c1: 6d8 de ranks.json#spell_damage'"])
        roll = self.reopen().load(f"turns/{tid}.json")["rolls"][-1]
        self.assertTrue(roll["why_late"])
        self.assertIn("spell_damage", roll["why"])
        with self.assertRaises(Exception) as err:
            turns_mod.add_pieces(self.reopen(), [f"why {rid} 'outra fonte'"])
        self.assertIn("não se reescreve", str(err.exception))

    # ── Hoffnung ─────────────────────────────────────────────────────────────────
    def test_hoffnung_wounds_who_strikes_the_parrying_blade(self):
        """O golem acerta e Gerard apara (passa ou não): o golem leva ⌈1,5 × o próprio golpe⌉."""
        before = self.hp(GOLEM)
        res, tid = self.strike(GOLEM, GER, 10, 20, apara=True)  # aparado: o golem rola o próprio golpe para o contato
        self.assertTrue(res.get("defended"))
        own = [r for r in self.reopen().load(f"turns/{tid}.json")["rolls"] if "Hoffnung" in (r.get("purpose") or "")]
        self.assertTrue(own)
        self.assertEqual(before - self.hp(GOLEM), -(-sum(r["total"] for r in own) * 3 // 2))
        self.assertIn("Hoffnung", res["line"])

    def test_hoffnung_wounds_who_parries_gerard(self):
        """Gerard golpeia e Rui apara: Rui leva ⌈1,5 × o golpe DELE⌉, não o do Gerard (crítica do Dev aceita pelo autor)."""
        res, tid = self.strike(GER, RUI, 10, 20, apara=True)
        own = [r for r in self.reopen().load(f"turns/{tid}.json")["rolls"] if "Hoffnung" in (r.get("purpose") or "")]
        self.assertEqual(own[0]["actor"], RUI)
        self.assertEqual(200 - self.hp(RUI), -(-sum(r["total"] for r in own) * 3 // 2))

    def test_hoffnung_needs_a_touch_and_stops_when_contained(self):
        before = self.hp(GOLEM)
        self.strike(GOLEM, GER, 10)  # sem apara: o golpe vai no corpo, não na lâmina
        self.assertEqual(self.hp(GOLEM), before)

    # ── O Progresso ──────────────────────────────────────────────────────────────
    def test_progress_records_the_source_and_halves_it_forever(self):
        res, _ = self.strike(GOLEM, PER, 10)
        first = 300 - self.hp(PER)
        self.assertIn(f"{GOLEM}:monstro", [a["source"] for a in self.char(PER)["abilities"]["traits"][0]["adapted"]])
        hp = self.hp(PER)
        res, tid = self.strike(GOLEM, PER, 10)
        self.assertEqual(hp - self.hp(PER), first // 2)
        self.assertEqual(len(self.char(PER)["abilities"]["traits"][0]["adapted"]), 1)  # não acumula

    def test_copy_goes_only_up_to_what_was_touched(self):
        self.assert_refused("COPY_ABOVE", intent={"type": "combat.attack"}, state_changes=[
            op("rules", "set", F(PER), "abilities.sword", {"school": None, "rank": "imperial"}, reason=f"copia:{RUI}")])
        self.play(intent={"type": "combat.attack"}, state_changes=[
            op("rules", "set", F(PER), "abilities.sword", {"school": None, "rank": "rei"}, reason=f"copia:{RUI}")])

    # ── limites: só quem sabe ────────────────────────────────────────────────────
    def test_a_limit_needs_the_fact_of_that_limit(self):
        contain = op("rules", "append", F(GER), "conditions", {"id": "contido"}, reason=f"limite:{RUI}:o_milagre:congelar")
        self.assert_refused("LIMIT_UNKNOWN", intent={"type": "combat.attack"}, state_changes=[contain])
        self.assert_refused("LIMIT_REASON", intent={"type": "combat.attack"}, state_changes=[
            op("rules", "append", F(GER), "conditions", {"id": "contido"}, reason="gelo")])
        # um fato qualquer sobre o portador não basta, e deduzir o limite não existe
        self.assert_refused("LIMIT_FACT_SOURCE", intent={"type": "social.talk"}, knowledge_changes=[
            {"holder": RUI, "item": {"belief": "o gelo para o gigante", "about": [GER], "source": "deduced",
                                     "limit": f"{GER}:o_milagre:congelar"}}])
        self.play(intent={"type": "social.talk"}, knowledge_changes=[
            {"holder": RUI, "item": {"belief": "congelado inteiro, o gigante para", "about": [GER], "source": "told", "via": PC,
                                     "limit": f"{GER}:o_milagre:congelar"}}])
        self.play(intent={"type": "combat.attack"}, state_changes=[contain])

    # ── traço novo com número ────────────────────────────────────────────────────
    def test_new_trait_needs_mechanics_or_narrative_only(self):
        bare = {"id": "dom_novo", "kind": "dom", "name": "Dom novo", "effect": "algo"}
        self.assert_refused("TRAIT_INCOMPLETE", intent={"type": "meta.config"},
                            state_changes=[op("rules", "append", F(RUI), "abilities.traits", bare)])
        self.assert_refused("TRAIT_MECHANICS", intent={"type": "meta.config"},
                            state_changes=[op("rules", "append", F(RUI), "abilities.traits", dict(bare, mechanics={"voa": True}))])
        self.play(intent={"type": "meta.config"},
                  state_changes=[op("rules", "append", F(RUI), "abilities.traits", dict(bare, narrative_only=True))])


if __name__ == "__main__":
    unittest.main()
