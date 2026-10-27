"""Relações entre personagens.

Regras: vínculo 0–5 (SM §32); vínculo não sobe em time skip (SM §32);
um NPC só altera as próprias relações (agents/permissions.json); romance só
entre adultos de corpo adulto e raça sem aparência infantil
(policies/content.md).
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create, op

BRUNO_REL = "relationships/npc_bruno.json"


def bond_of(case, src="npc_bruno", to=PC):
    data = case.load(f"relationships/{src}.json")
    return next(e for e in data["edges"] if e["to"] == to)


class RelationshipTest(SandboxCase):
    def test_bond_grows_in_scene_with_history(self):
        self.play(intent={"type": "social.talk", "targets": ["npc_bruno"]}, state_changes=[
            op("npc:npc_bruno", "inc", BRUNO_REL, f"edges[to={PC}].bond", 1),
            op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].attitude", "friendly"),
            op("npc:npc_bruno", "append", BRUNO_REL, f"edges[to={PC}].history", {"turn": "T000002", "change": 1, "why": "ela ajudou"})])
        self.reopen()
        edge = bond_of(self)
        self.assertEqual((edge["bond"], edge["attitude"]), (2, "friendly"))
        self.assertEqual(edge["history"][-1]["why"], "ela ajudou")

    def test_bond_stays_within_zero_to_five(self):
        codes = self.assert_refused("POST_STATE_INVALID", state_changes=[
            op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].bond", 6)])
        self.assertIn("BAD_BOND", codes)
        self.assert_refused("BAD_BOND", state_changes=[op("npc:npc_bruno", "inc", BRUNO_REL, f"edges[to={PC}].bond", -2)])
        self.assertEqual(bond_of(self)["bond"], 1)

    def test_bond_does_not_grow_during_time_skip(self):
        self.assert_refused("BOND_IN_SKIP", intent={"type": "time.skip"}, time={"advance_minutes": 1440 * 30},
                            state_changes=[op("npc:npc_bruno", "inc", BRUNO_REL, f"edges[to={PC}].bond", 1)])
        # cair durante o skip pode (distância esfria), subir não
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 1440 * 30},
                  state_changes=[op("npc:npc_bruno", "inc", BRUNO_REL, f"edges[to={PC}].bond", -1)])
        self.assertEqual(bond_of(self)["bond"], 0)

    def test_npc_writes_only_its_own_relationships(self):
        self.assert_refused("PERMISSION", state_changes=[
            op("npc:npc_bruno", "inc", f"relationships/{PC}.json", "edges[to=npc_bruno].bond", 1)])
        self.assert_refused("PERMISSION", state_changes=[
            op("npc:npc_carla", "inc", BRUNO_REL, f"edges[to={PC}].bond", 1)])

    def test_edge_to_unknown_character_is_refused(self):
        codes = self.assert_refused("REF", state_changes=[
            op("npc:npc_bruno", "append", BRUNO_REL, "edges",
               {"to": "npc_fantasma", "bond": 0, "attitude": "neutral", "romance": False, "history": []})])
        self.assertIn("POST_STATE_INVALID", codes)

    def test_second_edge_to_the_same_person_is_refused(self):
        """Uma aresta por par: a segunda para o mesmo 'to' dava duas atitudes no 🫂 (achado 2026-10-22, relacoes_sim T000230)."""
        codes = self.assert_refused("EDGE_DUPLICATE", state_changes=[
            op("npc:npc_bruno", "append", BRUNO_REL, "edges",
               {"to": PC, "bond": 1, "attitude": "hostile", "romance": False, "history": []})])
        self.assertIn("POST_STATE_INVALID", codes)
        self.play(state_changes=[op("npc:npc_bruno", "append", BRUNO_REL, "edges",  # outra pessoa, mesma ficha: passa
                                    {"to": "npc_carla", "bond": 1, "attitude": "neutral", "romance": False, "history": []})])
        self.assertEqual(bond_of(self, to="npc_carla")["bond"], 1)


class RomancePolicyTest(SandboxCase):
    def add(self, cid, **kw):
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", f"entities/characters/{cid}.json", character(cid, **kw))])

    def romance_edge(self, src, to):
        return {"by": f"npc:{src}", "op": "create", "file": f"relationships/{src}.json",
                "value": {"from": src, "edges": [{"to": to, "bond": 2, "attitude": "friendly", "romance": True, "history": []}]}}

    def test_romance_between_adults_is_allowed(self):
        self.add("npc_elena", birth=(425, "verao", 3))  # 24 anos
        self.play(intent={"type": "social.flirt", "targets": [PC]}, content_flags=["romance"],
                  state_changes=[self.romance_edge("npc_elena", PC)])
        self.assertTrue(bond_of(self, "npc_elena")["romance"])

    def test_romance_with_minor_is_refused(self):
        self.add("npc_jovem", birth=(434, "inverno", 1))  # 15 anos
        self.assert_refused("CONTENT_POLICY", state_changes=[self.romance_edge("npc_jovem", PC)])
        self.assert_refused("CONTENT_POLICY", intent={"type": "social.flirt", "targets": ["npc_jovem"]}, content_flags=["romance"])

    def test_romance_with_childlike_race_is_refused_regardless_of_age(self):
        self.add("npc_roxa", race="race_migurd", birth=(380, "outono", 9))  # 70 anos, aparência infantil
        self.assert_refused("CONTENT_POLICY", state_changes=[self.romance_edge("npc_roxa", PC)])


if __name__ == "__main__":
    unittest.main()
