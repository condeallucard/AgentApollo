"""Agentes obedecem aos limites do papel; a narrativa não altera o estado.

Regras: "a narrativa não é a fonte da verdade" (AGENTS.md §4); o narrador
nunca escreve (agents/narrator.md); cada papel escreve só no que
agents/permissions.json permite; arquivos gerenciados pelo engine só mudam
pelos campos dedicados do turno; nada escapa da pasta da campanha; toda
entidade citada está registrada antes de narrar (MENTION_UNREGISTERED).
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create, op, snapshot

PCF = f"entities/characters/{PC}.json"


class NarrativeIsNotTruthTest(SandboxCase):
    def test_narrative_alone_changes_no_world_state(self):
        before = snapshot(self.c.root / "entities")
        self.play(narrative="Ana encontra um baú com mil moedas de ouro e uma espada lendária.",
                  memory={"episodic": "Ana olha o poço"})
        self.assertEqual(before, snapshot(self.c.root / "entities"))
        self.assertEqual(self.char()["money"]["copper"], 1000)

    def test_narrator_never_writes(self):
        self.assert_refused("NARRATOR_WRITE", state_changes=[op("narrator", "inc", PCF, "money.copper", 1000)])
        self.assert_refused("NARRATOR_WRITE", state_changes=[op("narrator", "set", "world/state.json", "conditions", [])])

    def test_mentions_must_be_registered_before_narrating(self):
        self.assert_refused("MENTION_UNREGISTERED", mentions=[PC, "npc_estranho"], narrative="Um estranho acena.")
        self.play(intent={"type": "creation.npc"}, mentions=[PC, "npc_estranho"],
                  state_changes=[create("rules", "entities/characters/npc_estranho.json", character("npc_estranho"))])

    def test_canonical_entities_count_as_registered(self):
        self.play(mentions=["loc_roa", "char_perugius"], narrative="Fala-se de Perugius em Roa.")


class RolePermissionTest(SandboxCase):
    def test_role_matrix(self):
        refused = [
            ("npc:npc_bruno", "inc", PCF, "money.copper", -1),  # NPC não mexe na ficha alheia
            ("npc:npc_bruno", "set", "agent_state/npc_carla.json", "mood", "x"),  # nem no estado de outro NPC
            ("rules", "set", "entities/factions/fac_guarda.json", "agenda", "x"),  # Rules não governa facções
            ("rules", "set", "threads.json", "threads", []),
            ("world", "set", f"relationships/{PC}.json", "edges", []),  # World não decide vínculos
            ("papel_inventado", "inc", PCF, "money.copper", 1),
        ]
        for by, kind, rel, path, value in refused:
            with self.subTest(by=by, rel=rel):
                self.assert_refused("PERMISSION", state_changes=[op(by, kind, rel, path, value)])
        allowed = [
            ("npc:npc_bruno", "set", "agent_state/npc_bruno.json", "mood", "irritado"),
            ("rules", "inc", PCF, "stats.hp.current", -1),
            ("world", "set", "entities/factions/fac_guarda.json", "agenda", "caçar os lobos"),
            ("gm", "set", "world/state.json", "conditions", []),
        ]
        for by, kind, rel, path, value in allowed:
            with self.subTest(by=by, rel=rel):
                self.play(state_changes=[op(by, kind, rel, path, value)])

    def test_operation_without_role_is_refused(self):
        self.assert_refused("PERMISSION", state_changes=[{"op": "inc", "file": PCF, "path": "money.copper", "value": 1}])

    def test_engine_managed_files_are_closed_even_to_gm(self):
        for rel, path, value in (("campaign.json", "revision", 99), ("world/clock.json", "day", 30),
                                 ("world/facts.json", "facts", []), ("scene.json", "situation", "x"),
                                 ("events/S0001.json", "events", []), ("memory/persistent.json", "items", [])):
            with self.subTest(rel=rel):
                self.assert_refused("PERMISSION", state_changes=[op("gm", "set", rel, path, value)])

    def test_refusal_names_the_dedicated_field(self):
        """Achado klein_caelwyn T000082: 'use o campo dedicado do turno' não dizia qual, e o DM gastou uma volta para
        achar `config`. A recusa nomeia o campo (agents/permissions.json#engine_managed)."""
        from engine.permissions import check
        for rel, field in (("campaign.json", "config"), ("knowledge/pc_ana.json", "knowledge_changes"),
                           ("world/clock.json", "time"), ("events/S0001.json", "events")):
            with self.subTest(rel=rel):
                self.assertIn(f"campo dedicado do turno: {field}", check("gm", rel))


class PathSafetyTest(SandboxCase):
    def test_windows_drives_and_anchors_cannot_escape_the_campaign(self):
        """AGENTS §9 / PATH_ESCAPE vale também para drive Windows, mesmo num host Unix (leva 129)."""
        from engine.campaign import safe_rel
        from engine.errors import EngineError

        for rel in ("C:/x.json", "C:x.json", r"D:\x.json", "//srv/share/x.json", r"\\srv\share\x.json", r"\x.json"):
            with self.subTest(rel=rel):
                with self.assertRaises(EngineError) as ctx:
                    safe_rel(rel)
                self.assertEqual(ctx.exception.code, "PATH_ESCAPE")

    def test_relative_paths_keep_both_separator_styles(self):
        """Caminho de estado relativo legítimo continua aceito nos dois hosts (AGENTS §9; leva 129)."""
        from engine.campaign import safe_rel

        for rel in ("world/state.json", r"world\state.json", "./world/state.json"):
            with self.subTest(rel=rel):
                self.assertEqual(safe_rel(rel), "world/state.json")
                self.play(state_changes=[op("gm", "set", rel, "conditions", [])])

    def test_writes_cannot_escape_the_campaign(self):
        canon_before = snapshot(self.root / "universes")
        for rel in ("../../universes/mushoku_tensei/canon/characters/sete_potencias.json", "/etc/passwd.json",
                    "../outra/campaign.json"):
            with self.subTest(rel=rel):
                self.assert_refused("PATH_ESCAPE", state_changes=[op("gm", "set", rel, "x", 1)])
        self.assertEqual(canon_before, snapshot(self.root / "universes"))

    def test_only_json_state_files(self):
        self.assert_refused("BAD_PATH", state_changes=[op("gm", "set", "notas.txt", "x", 1)])

    def test_create_does_not_overwrite(self):
        self.assert_refused("EXISTS", state_changes=[create("rules", PCF, character(PC, "pc"))])


class ConfigDialsTest(SandboxCase):
    def test_dials_change_only_on_creation_or_explicit_request(self):
        self.assert_refused("CONFIG_LOCKED", intent={"type": "social.talk"}, config={"difficulty": "alta"})
        self.play(intent={"type": "meta.config"}, config={"difficulty": "alta"})
        self.assertEqual(self.reopen().meta["config"]["difficulty"], "alta")

    def test_dial_values_come_from_the_universe(self):
        self.assert_refused("BAD_DIAL", intent={"type": "meta.config"}, config={"pace": "lento"})


if __name__ == "__main__":
    unittest.main()
