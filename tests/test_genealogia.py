"""Nomear e a Genealogia da Alma (plano Tensura §2; decisão do autor 2026-11-11; rules/combat.json#outside_powers.names):

- o aceite do nomeado (NAME_UNWANTED), o custo de mana pelo rank (NAME_COST), o traço do nome nos dois lados (GENEALOGY_MISMATCH);
- o grupo que entra pelo líder: líder na árvore (GENEALOGY_ORPHAN) e crescer só por evento (GENEALOGY_UNSEEN);
- o laço é a lealdade (GENEALOGY_BETRAYAL); o 🌳 do turn new mostra quem da árvore está em cena.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, create, op

from engine.apply import ValidationFailed, apply_turn
from engine.genealogy import GEN, tree_line
from engine.turns import discard_turn

F = lambda cid: f"entities/characters/{cid}.json"  # noqa: E731
NOMEAR = {"id": "nomear", "kind": "dom", "name": "Nomear", "effect": "dá nome e laço de alma", "mechanics": {"names": True}}
AR = {"id": "absorcao", "kind": "dom", "name": "Absorção", "effect": "bebe as magículas do ar", "mechanics": {"mana_absorb": True}}


def yes(npc):
    return {"npc": npc, "decision": "aceita o nome", "consent": True, "uses_knowledge": [], "perceived": []}


def name_trait(name="Rigur"):
    return {"id": "nome_de_ana", "kind": "dom", "name": f"{name}, nome de Ana", "source": f"nome:{PC}",
            "effect": "o nome de Ana: mais forte", "mechanics": {"FOR": 2}}


def tree(named=(), groups=()):
    return {"head": PC, "named": list(named), "groups": list(groups)}


BRUNO = {"id": "npc_bruno", "name": "Rigur", "by": PC, "event": "E", "bond": "pleno"}


class NameTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        self.play(state_changes=[op("rules", "append", F(PC), "abilities.traits", dict(NOMEAR))])

    def name_bruno(self, paid=-25):
        return [create("world", GEN, tree([BRUNO])), op("rules", "append", F("npc_bruno"), "abilities.traits", name_trait()),
                *([op("rules", "inc", F(PC), "stats.mana.current", paid, reason="nome:npc_bruno")] if paid else [])]

    def test_name_needs_consent_cost_and_the_trait(self):
        self.assert_refused("NAME_UNWANTED", state_changes=self.name_bruno())
        self.assert_refused("NAME_COST", state_changes=self.name_bruno(paid=0), npc_decisions=[yes("npc_bruno")])
        self.assert_refused("GENEALOGY_MISMATCH", state_changes=[self.name_bruno()[0], self.name_bruno()[2]],
                            npc_decisions=[yes("npc_bruno")])
        self.play(state_changes=self.name_bruno(), npc_decisions=[yes("npc_bruno")])  # fogo iniciante: 5 × 5
        self.assertEqual(self.char()["stats"]["mana"]["current"], 75)
        self.assertIn("Rigur (npc_bruno, pleno)", tree_line(self.reopen(), [PC, "npc_bruno"]))
        self.assertIsNone(tree_line(self.reopen(), [PC]))

    def test_name_shared_between_equals_is_not_the_tree(self):
        """Nome trocado entre iguais (don_asura T000151, o Tempest do Don e do Veldora): a recusa do nome: sem árvore aponta
        protecao:<quem dá>, e com ele o traço entra sem árvore, custo nem aceite (rules/combat.json#outside_powers.names)."""
        given = {**name_trait("Tempest"), "source": "nome:npc_bruno"}
        tid = self.propose(self.c, state_changes=[op("rules", "append", F(PC), "abilities.traits", given)])
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, tid)
        msg = next(e["message"] for e in ctx.exception.report.errors if e["code"] == "GENEALOGY_MISMATCH")
        self.assertIn("protecao:<quem dá o nome>", msg)
        discard_turn(self.c, tid)
        self.play(state_changes=[op("rules", "append", F(PC), "abilities.traits", {**given, "source": "protecao:npc_bruno"})])
        self.assertIsNone(self.reopen().load(GEN, None))

    def test_without_the_trait_nobody_names(self):
        self.play(state_changes=[op("rules", "remove", F(PC), "abilities.traits", match={"id": "nomear"})])
        self.assert_refused("NAME_NO_TRAIT", state_changes=self.name_bruno(), npc_decisions=[yes("npc_bruno")])

    def test_naming_above_the_pool_sleeps_and_scars_the_maximum(self):
        """Carla, espada intermediária: 5 × 15 = 75; com 50/60 de mana, dorme e perde 15 da máxima para sempre."""
        self.play(state_changes=[op("rules", "set", F(PC), "stats.mana", {"current": 50, "max": 60, "category": "pequena"})])
        carla = {**BRUNO, "id": "npc_carla", "name": "Kaja"}
        base = [create("world", GEN, tree([carla])), op("rules", "append", F("npc_carla"), "abilities.traits", name_trait("Kaja")),
                op("rules", "inc", F(PC), "stats.mana.current", -50, reason="nome:npc_carla")]
        self.assert_refused("NAME_COST", state_changes=base, npc_decisions=[yes("npc_carla")])
        self.play(state_changes=base + [op("rules", "append", F(PC), "conditions", {"id": "dormindo", "source": "nome:npc_carla"}),
                                        op("rules", "inc", F(PC), "stats.mana.max", -15, reason="nome:npc_carla")],
                  npc_decisions=[yes("npc_carla")])
        self.assertEqual(self.char()["stats"]["mana"]["max"], 45)

    def test_group_follows_a_leader_in_the_tree_and_grows_by_event(self):
        self.play(state_changes=self.name_bruno(), npc_decisions=[yes("npc_bruno")])
        flock = {"id": "grp_lobos", "leader": "npc_bruno", "count": 40, "kind": "lobos", "form": "lobo tempestade", "bond": "pleno",
                 "event": "E"}
        seen = [{"type": "social", "summary": "a matilha segue Rigur", "actors": ["npc_bruno"], "location": "loc_vila", "importance": 3}]
        self.assert_refused("GENEALOGY_ORPHAN", state_changes=[op("world", "append", GEN, "groups", {**flock, "leader": "npc_carla"})],
                            events=seen, npc_decisions=[yes("npc_carla")])
        self.assert_refused("GENEALOGY_UNSEEN", state_changes=[op("world", "append", GEN, "groups", flock)], npc_decisions=[yes("npc_bruno")])
        self.play(state_changes=[op("world", "append", GEN, "groups", flock)], events=seen, npc_decisions=[yes("npc_bruno")])
        self.assertIn("40 lobos, lobo tempestade", tree_line(self.reopen()))
        self.assert_refused("GENEALOGY_UNSEEN", state_changes=[op("world", "set", GEN, "groups[id=grp_lobos].count", 300)])

    def test_mass_naming_by_the_air_is_free_with_absorption(self):
        crowd = {"id": "grp_aldeia", "leader": PC, "count": 120, "kind": "aldeões", "form": "aldeões nomeados", "bond": "ar", "event": "E"}
        seen = [{"type": "social", "summary": "Ana nomeia a aldeia", "actors": [PC], "location": "loc_vila", "importance": 4}]
        self.assert_refused("NAME_COST", state_changes=[create("world", GEN, tree(groups=[crowd]))], events=seen)
        self.assert_refused("GENEALOGY_FORMAT", state_changes=[op("rules", "append", F(PC), "abilities.traits", dict(AR)),
                                                               create("world", GEN, tree(groups=[{**crowd, "bond": "pleno"}]))], events=seen)
        self.play(state_changes=[op("rules", "append", F(PC), "abilities.traits", dict(AR)), create("world", GEN, tree(groups=[crowd]))],
                  events=seen)

    def test_the_bond_is_loyalty(self):
        self.play(state_changes=self.name_bruno(), npc_decisions=[yes("npc_bruno")])
        rel = "relationships/npc_bruno.json"
        hostile = op("npc:npc_bruno", "set", rel, f"edges[to={PC}].attitude", "hostile")
        why = op("npc:npc_bruno", "append", rel, f"edges[to={PC}].history",  # rules/social.json#attitude_review (leva 149)
                 {"turn": "T", "change": 0, "from": "neutral", "attitude": "hostile", "why": "traição"})
        self.assert_refused("GENEALOGY_BETRAYAL", state_changes=[hostile, why])
        self.play(state_changes=[op("world", "set", GEN, "named", []),
                                 op("rules", "remove", F("npc_bruno"), "abilities.traits", match={"id": "nome_de_ana"}), hostile, why])


if __name__ == "__main__":
    unittest.main()
