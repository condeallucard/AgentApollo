"""Leva 130: pedido de pulo textual e aviso de edição técnica (AP-01/AP-03)."""

import os
import shutil
import subprocess
import unittest
from unittest import mock

from support import SandboxCase
from engine import turns
from engine.apply import ValidationFailed, apply_turn


class SkipRequestTest(SandboxCase):
    def test_nontext_and_blank_requests_are_refused_by_apply(self):
        """AP-01: uma declaração não textual nunca autoriza pular (content.md §1.1)."""
        for value in (True, False, 1, 0, [], ["pular"], {}, None, "", "   "):
            with self.subTest(value=value):
                self.assert_refused("SKIP_REQUEST_TEXT", skip_requested=value)

    def test_builder_rejects_boolean_and_preserves_the_proposal(self):
        """AP-01: set interpreta JSON; a recusa precisa acontecer já no montador."""
        tid, _ = turns.new_turn(self.c, "Olho a praça.", "explore.look")
        before = self.c.path(f"turns/{tid}.json").read_bytes()
        with self.assertRaises(ValidationFailed) as got:
            turns.add_pieces(self.c, ["set skip_requested true"])
        self.assertIn("SKIP_REQUEST_TEXT", [e["code"] for e in got.exception.report.errors])
        self.assertEqual(self.c.path(f"turns/{tid}.json").read_bytes(), before)
        # O turno em branco continua válido para receber o primeiro lote legítimo.
        turns.add_pieces(self.c, ['set skip_requested "Pode avançar até o dia seguinte."'])
        self.assertEqual(self.c.load(f"turns/{tid}.json")["skip_requested"], "Pode avançar até o dia seguinte.")

    def test_paraphrase_keeps_the_legitimate_exception(self):
        """Leva 130: não exigir cópia literal de player_input; o pedido pode ser parafraseado."""
        self.play(player_input="Vamos para a manhã.", skip_requested="Pode passar ao dia seguinte.",
                  act_cut=True, time={"advance_minutes": 120})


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
