"""A raça sai raça, pela demografia do lugar (recado nº 19 do Designer, decisões do autor de 2026-11-03).

Regras: rules/races.json#demography (o dado escolhe a raça do NPC novo pelo continente do local, SM §43), a raça
concreta (RACE_NOT_CONCRETE: "demônio" é rótulo político, SM §43), a raça dita na prosa (RACE_NOT_NARRATED) e o local
adult_venue (CHILDLIKE_IN_ADULT_VENUE; policies/content.md). Achado dante_silbern T000085: a Vera nasceu com
race_povos_demonio, o 💗 rolou no default e a prosa não disse o povo.
"""

from __future__ import annotations

import json
import unittest

from support import SandboxCase, character, create, op

from engine import dice as dice_mod
from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn
from engine.oracle import race_pick, race_table

CASA = {"id": "loc_casa", "name": "Casa de prazer de teste", "kind": "edificio", "parent": "loc_vila", "adult_venue": True}
QUARTO = {"id": "loc_quarto", "name": "Quarto da casa de teste", "kind": "quarto", "parent": "loc_casa"}


class RaceTest(SandboxCase):
    def born(self, cid, **kw):
        return dict(intent={"type": "creation.npc"}, state_changes=[create("rules", f"entities/characters/{cid}.json", character(cid, **kw))])

    def refused(self, code, **fields) -> str:
        """A mensagem da recusa (o assert_refused só devolve os códigos)."""
        tid = self.propose(**fields)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, tid)
        turns_mod.discard_turn(self.c, tid)
        said = " ".join(e["message"] for e in ctx.exception.report.errors if e["code"] == code)
        self.assertTrue(said, f"esperava {code}, veio {ctx.exception.report.codes()}")
        return said

    def venue(self):
        self.play(intent={"type": "creation.local"}, state_changes=[create("world", "world/locations/loc_casa.json", CASA),
                                                                    create("world", "world/locations/loc_quarto.json", QUARTO)])

    def test_race_is_concrete_on_the_sheet_the_turn_creates_or_changes(self):
        said = self.refused("RACE_NOT_CONCRETE", **self.born("npc_vera", race="race_povos_demonio"))
        self.assertIn("rótulo político", said)
        self.assertIn("race_meio_daemon", said)
        self.play(**self.born("npc_vera", race="race_meio_daemon"))
        self.assert_refused("RACE_NOT_CONCRETE", intent={"type": "meta.ledger"}, resolution="mesa",
                            state_changes=[op("gm", "set", "entities/characters/npc_vera.json", "profile.race", "race_inventada")])
        # o legado não trava a mesa: só avisa no validate
        self.c.write_now("entities/characters/npc_velha.json", character("npc_velha", race="race_povos_demonio"))
        self.play(intent={"type": "meta.ledger"}, resolution="mesa")

    def test_race_said_in_the_prose_of_the_turn_that_presents_the_npc(self):
        """A linha 💗 do dado é mecânica, não cena; a segunda aparição já não cobra."""
        state = {"npc": "npc_suri", "goals": [], "plan": None, "intentions": [], "mood": None, "next_initiative": None,
                 "last_decision": None, "reflections": []}
        born = self.born("npc_suri", race="race_bestial")["state_changes"] + [create("world", "agent_state/npc_suri.json", state)]
        meet = lambda text: dict(intent={"type": "social.talk"}, state_changes=born, mentions=["npc_suri"], narrative=text)  # noqa: E731
        said = self.refused("RACE_NOT_NARRATED", **meet("Suri sorri do balcão.\n💗 npc_suri: povo-fera"))
        self.assertIn("povo-fera", said)
        self.play(**meet("Suri, uma mulher do povo-fera de orelhas pardas, uns 25 anos e 1,60 m, sorri do balcão."))
        self.play(intent={"type": "social.talk"}, mentions=["npc_suri"], narrative="Suri serve a cerveja.")
        # a raça mais comum da demografia do lugar fica sem nome (decisão do autor, 2026-11-03): humano na vila de Asura
        self.play(**dict(self.born("npc_hans"), intent={"type": "social.talk"}, mentions=["npc_hans"], narrative="Hans, uns 40 anos e 1,75 m, acena."))
        # a ficha criada num turno e vista noutro, sem agent_state (o furo que a simulação jogada achou: arquivo/playtest:dev/playtest/leva71)
        self.play(**self.born("npc_nadia", race="race_mestico"))
        later = lambda text: dict(intent={"type": "social.talk"}, mentions=["npc_nadia"], narrative=text)  # noqa: E731
        self.assert_refused("RACE_NOT_NARRATED", **later("Nadia acena da porta."))
        self.play(**later("Nadia, mestiça de olhos claros, acena da porta."))

    def test_demography_draws_by_the_continent_with_the_filters(self):
        where, rows = race_table(self.reopen(), "loc_vila", [])
        self.assertEqual(where, "loc_continente_central")
        total = sum(w for _, w in rows)
        drawn = [race_pick(rows, v) for v in range(1, total + 1)]
        self.assertEqual({r: drawn.count(r) for r in set(drawn)}, dict(rows))  # cada face do dado cai no peso da raça
        _, rows = race_table(self.reopen(), "loc_vila", ["nao_humana"])
        self.assertNotIn("race_humano", dict(rows))
        _, rows = race_table(self.reopen(), "loc_vila", ["adulta", "nao_humana"])
        self.assertFalse({"race_halfling", "race_migurd", "race_humano"} & set(dict(rows)))
        with self.assertRaises(Exception) as ctx:
            race_table(self.reopen(), "loc_continente_demonio", [])
        self.assertEqual(getattr(ctx.exception, "code", ""), "RACE_NO_DEMOGRAPHY")

    def new_npc(self, cid, value, **sheet):
        """Cria pelo turn add com o dado fixo em `value`; devolve as linhas 🎲/⚙️ e a raça gravada."""
        old = dice_mod.default_rng
        dice_mod.default_rng = lambda sides: value
        try:
            turns_mod.new_turn(self.reopen(), "", "")
            doc = character(cid, **sheet)
            doc["profile"]["apparent_age"] = 25  # a raça sai do dado: a longeva nasce com a aparente (recado nº 39 A)
            if doc["profile"]["race"] is None:
                del doc["profile"]["race"]
            res = turns_mod.add_pieces(self.reopen(), [["op", "create", cid, json.dumps(doc)], ["set", "intent.type", "creation.npc"]])
        finally:
            dice_mod.default_rng = old
        self.assertTrue(self.apply_pending())
        return res["race"], self.char(cid)["profile"]["race"]

    def test_the_engine_rolls_the_race_of_a_new_npc_and_shows_the_hand_choice(self):
        _, rows = race_table(self.reopen(), "loc_vila", [])
        halfling = sum(w for r, w in rows[:[r for r, _ in rows].index("race_halfling") + 1])  # a face que dá halfling na rua
        lines, race = self.new_npc("npc_rua", halfling, race=None)
        self.assertEqual(race, "race_halfling")
        self.assertIn("🎲", "\n".join(lines))
        lines, race = self.new_npc("npc_fera", 1, race="nao_humana")
        self.assertEqual(race, "race_bestial")
        lines, race = self.new_npc("npc_mao", 1, race="race_elfo")
        self.assertEqual(race, "race_elfo")
        self.assertIn("⚙️ npc_mao: raça escolhida pelo Mestre, sem dado", "\n".join(lines))
        log = [r for r in dice_mod.read_log(self.c.root).values() if r.get("kind") == "race"]
        self.assertEqual([(r["npc"], r["answer"]) for r in log], [("npc_rua", "race_halfling"), ("npc_fera", "race_bestial")])

    def test_adult_venue_filters_the_draw_and_refuses_a_childlike_body(self):
        """O quarto herda o adult_venue da casa (parent); sem o campo, o mesmo halfling passa."""
        self.venue()
        _, rows = race_table(self.reopen(), "loc_vila", [])
        halfling = sum(w for r, w in rows[:[r for r, _ in rows].index("race_halfling") + 1])
        _, race = self.new_npc("npc_casa", halfling, race=None, location="loc_quarto")
        self.assertNotIn(race, ("race_halfling", "race_migurd"))
        self.play(**self.born("npc_pip", race="race_halfling"))
        move = lambda where: dict(intent={"type": "meta.ledger"}, resolution="mesa", state_changes=[  # noqa: E731
            op("gm", "set", "entities/characters/npc_pip.json", "location", where)])
        self.assert_refused("CHILDLIKE_IN_ADULT_VENUE", **move("loc_quarto"))
        self.assert_refused("CHILDLIKE_IN_ADULT_VENUE", **self.born("npc_mig", race="race_migurd", location="loc_casa"))
        self.assert_refused("CHILDLIKE_IN_ADULT_VENUE", **self.born("npc_men", birth=(440, "verao", 3), location="loc_casa"))
        self.play(**move("loc_ars"))

    def test_the_house_created_in_the_same_batch_carries_the_draw_and_the_portrait_comes_after_the_dice(self):
        """Achado dante_silbern T000140: `op create loc_lirio…` e depois `op create npc_*` com location nele davam
        RACE_NO_DEMOGRAPHY (a cadeia do local do lote não existia para o dado), o 🧭 mostrava `📍 ?`, e o create exigia
        profile.appearance antes de a raça sair do dado. O local do lote entra na cadeia (e o adult_venue dele no filtro
        'adulta'); o retrato que falta na ficha que o dado acabou de rolar fica pendente para o lote seguinte."""
        _, rows = race_table(self.reopen(), "loc_vila", [])
        halfling = sum(w for r, w in rows[:[r for r, _ in rows].index("race_halfling") + 1])  # a face do halfling na rua
        doc = character("npc_lirio", location="loc_casa")
        del doc["profile"]["race"], doc["profile"]["appearance"]
        doc["profile"]["apparent_age"] = 25  # a raça sai do dado (recado nº 39 A)
        old = dice_mod.default_rng
        dice_mod.default_rng = lambda sides: halfling
        try:
            turns_mod.new_turn(self.reopen(), "", "")
            res = turns_mod.add_pieces(self.reopen(), [["op", "create", "loc_casa", json.dumps(CASA)],
                                                       ["op", "create", "npc_lirio", json.dumps(doc)],
                                                       ["set", "scene.location", "loc_casa"],
                                                       ["set", "intent.type", "creation.npc"]])
        finally:
            dice_mod.default_rng = old
        race = self.reopen().load(f"turns/{res['turn']}.json")["state_changes"][1]["value"]["profile"]["race"]
        self.assertNotIn(race, ("race_halfling", "race_migurd"))  # a casa do lote é adult_venue: o filtro 'adulta' entrou
        self.assertIn("🎲 npc_lirio: raça pela demografia de loc_continente_central (adulta)", "\n".join(res["race"]))
        self.assertTrue(res["header"].startswith(f"📍 {CASA['name']} ·"), res["header"])
        self.assertTrue(any("profile.appearance" in e["message"] for e in res["pending"]), res["pending"])
        portrait = turns_mod.add_pieces(self.reopen(), [["op", "set", "npc_lirio", "profile.appearance", "Alta, de cabelo curto."]])
        self.assertEqual(portrait["pending"], [])
        self.assertTrue(self.apply_pending())
        self.assertEqual(self.char("npc_lirio")["profile"]["race"], race)  # o retrato não rola a raça de novo
        # o retrato que falta em ficha de raça escolhida à mão continua recusando no lote
        hand = character("npc_mao2")
        del hand["profile"]["appearance"]
        turns_mod.new_turn(self.reopen(), "", "")
        with self.assertRaises(ValidationFailed):
            turns_mod.add_pieces(self.reopen(), [["op", "create", "npc_mao2", json.dumps(hand)], ["set", "intent.type", "creation.npc"]])

    def apply_pending(self):
        from engine.apply import apply_turn
        from engine.turns import next_turn_id

        c = self.reopen()
        return apply_turn(c, next_turn_id(c))["ok"]


if __name__ == "__main__":
    unittest.main()
