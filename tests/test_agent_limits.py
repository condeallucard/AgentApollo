"""Agentes obedecem aos limites do papel; a narrativa não altera o estado.

Regras: "a narrativa não é a fonte da verdade" (AGENTS.md §4); o narrador
nunca escreve (agents/narrator.md); cada papel escreve só no que
agents/permissions.json permite; arquivos gerenciados pelo engine só mudam
pelos campos dedicados do turno; nada escapa da pasta da campanha; toda
entidade citada está registrada antes de narrar (MENTION_UNREGISTERED).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import unittest
from unittest import mock

from support import PC, SandboxCase, character, create, op, snapshot

from engine import turns
from engine.apply import ValidationFailed, apply_turn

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
        tid = self.propose(self.c, mentions=[PC, "npc_estranho"], narrative="Um estranho acena.")
        with self.assertRaises(ValidationFailed) as ctx:  # leva 132: a recusa diz a correção (o Grok a buscava no engine)
            apply_turn(self.c, tid)
        msg = next(e["message"] for e in ctx.exception.report.errors if e["code"] == "MENTION_UNREGISTERED")
        self.assertIn("op create npc_estranho --from", msg)
        turns.discard_turn(self.c, tid)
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


class ScratchWarningTest(SandboxCase):
    """Leva 132: a don_asura juntou 54 rascunhos do Mestre na gm/ (_t26_narr.md, gen_npc.py), no git e no find."""

    def apply(self, dry_run=False):
        tid, _ = turns.new_turn(self.c, "", "meta.audit")
        turns.add_pieces(self.c, ['set resolution "conferência de teste"'])
        return [w for w in apply_turn(self.c, tid, dry_run=dry_run).get("warnings", []) if w["code"] == "GM_SCRATCH"]

    def test_draft_in_gm_warns_and_tmp_name_or_material_does_not(self):
        gm = self.c.path("gm")
        (gm / "research").mkdir(parents=True, exist_ok=True)
        for name in (".tmp-t26_pieces.txt", "research/obra.md", "index.json"):
            (gm / name).write_text("{}", encoding="utf-8")
        self.assertEqual(self.apply(), [])
        for name in ("_t26_narr.md", "gen_npc.py"):
            (gm / name).write_text("x", encoding="utf-8")
        self.assertEqual(self.apply(dry_run=True), [])  # o turn add valida em dry_run: o aviso sai só no apply
        warning, = self.apply()
        self.assertIn("gm/_t26_narr.md, gm/gen_npc.py", warning["message"])
        self.assertIn("gm/.tmp-", warning["message"])


class WorkspaceWarningTest(SandboxCase):
    def setUp(self):
        super().setUp()
        if not shutil.which("git"):
            self.skipTest("git indisponível")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Teste", "-c", "user.email=teste@example.invalid", "commit", "-qm", "base")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def apply_real(self):
        tid, _ = turns.new_turn(self.c, "", "meta.audit")
        turns.add_pieces(self.c, ['set resolution "conferência de teste"'])
        # Só a detecção sai do isolamento de RPG_ROOT; o engine continua na cópia.
        from engine import workspace
        with mock.patch.dict(os.environ, {}, clear=False), mock.patch.object(workspace, "repo_root", return_value=self.root):
            os.environ.pop("RPG_ROOT", None)
            try:
                return apply_turn(self.c, tid)
            finally:
                os.environ["RPG_ROOT"] = str(self.root)

    def test_dirty_protected_paths_warn_without_blocking_apply(self):
        """AP-03: staged, unstaged e untracked, sem confundir campanha/Dev com edição técnica."""
        paths = ("engine/probe.py", "agents/probe.md", "gm/probe.md", "policies/probe.md",
                 "universes/mushoku_tensei/policies/probe.md", "universes/mushoku_tensei/rules/probe.json",
                 "universes/mushoku_tensei/canon/probe.json")
        for rel in paths:
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"probe\n")
        self.git("add", "agents/probe.md")
        p = self.root / "agents/permissions.json"
        p.write_bytes(p.read_bytes() + b"\n")
        res = self.apply_real()
        warnings = [w for w in res["warnings"] if w["code"] == "WORKSPACE_DIRTY"]
        self.assertEqual(len(warnings), 1)
        warning = warnings[0]
        self.assertIn("sem commit", warning["message"])
        self.assertEqual(res["revision"], self.c.meta["revision"])

    def test_clean_checkout_and_campaign_edits_do_not_warn(self):
        self.assertNotIn("WORKSPACE_DIRTY", [w["code"] for w in self.apply_real()["warnings"]])

    def test_without_git_does_not_warn(self):
        from engine import workspace
        with mock.patch.object(workspace.subprocess, "run", side_effect=FileNotFoundError):
            self.assertNotIn("WORKSPACE_DIRTY", [w["code"] for w in self.apply_real()["warnings"]])

    def test_each_protected_directory_is_detected(self):
        from engine import workspace
        for folder in ("engine", "agents", "gm", "policies", "universes/mushoku_tensei/policies",
                       "universes/mushoku_tensei/rules", "universes/mushoku_tensei/canon"):
            with self.subTest(folder=folder):
                p = self.root / folder / "probe.txt"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"probe\n")
                with mock.patch.object(workspace, "repo_root", return_value=self.root):
                    os.environ.pop("RPG_ROOT", None)
                    try:
                        warning = workspace.dirty_warning(self.c)
                    finally:
                        os.environ["RPG_ROOT"] = str(self.root)
                self.assertEqual(warning["code"], "WORKSPACE_DIRTY")
                self.assertIn(folder, warning["message"])
                p.unlink()

    def test_nongit_checkout_does_not_warn(self):
        from engine import workspace
        with mock.patch.object(workspace.subprocess, "run", return_value=subprocess.CompletedProcess([], 128, "")):
            self.assertNotIn("WORKSPACE_DIRTY", [w["code"] for w in self.apply_real()["warnings"]])

    def test_dry_run_does_not_check_git(self):
        with mock.patch("engine.workspace.dirty_warning") as check:
            tid, _ = turns.new_turn(self.c, "", "meta.audit")
            turns.add_pieces(self.c, ['set resolution "conferência de teste"'])
            apply_turn(self.c, tid, dry_run=True)
        check.assert_not_called()

    def test_sandbox_does_not_call_git(self):
        from engine import workspace
        with mock.patch.object(workspace.subprocess, "run") as run:
            self.assertIsNone(workspace.dirty_warning(self.c))
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
