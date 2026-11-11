"""Aviso de edição técnica no checkout do jogo; detecção, não controle de acesso."""

from __future__ import annotations

import os
import subprocess

from .campaign import Campaign
from .paths import repo_root


def scratch_warning(c: Campaign) -> dict | None:
    """Rascunho do Mestre na gm/ com nome que o git guarda (a don_asura juntou 54, ~220 KB, e o find os lia)."""
    from .lookup import SCRATCH

    root = c.path("gm")
    found = sorted(p.relative_to(c.root).as_posix() for p in root.rglob("*") if p.is_file()
                   and SCRATCH.search(p.name) and not p.name.startswith(".tmp-")
                   and "__pycache__" not in p.parts) if root.is_dir() else []
    if not found:
        return None
    shown = ", ".join(found[:5]) + (f" (+{len(found) - 5})" if len(found) > 5 else "")
    return {"code": "GM_SCRATCH", "message": f"rascunho na gm/ com nome que vai para o git: {shown}. Rascunho de turno "
            "(peças, narração, script) se chama gm/.tmp-<nome> (o git ignora; as peças vão com `turn add <c> "
            "@campaigns/<c>/gm/.tmp-pecas.txt`) ou se apaga depois do apply; material "
            "que fica ganha nome próprio e entrada no campaigns/<c>/gm/index.json. Não bloqueia o turno.", "where": "gm/"}


def dirty_warning(c: Campaign) -> dict | None:
    """Uma consulta Git por apply real; sem Git ou no sandbox RPG_ROOT não interfere."""
    if os.environ.get("RPG_ROOT"):
        return None
    root = repo_root()
    if not c.root.resolve().is_relative_to(root / "campaigns"):
        return None
    uid = c.meta["universe"]
    paths = ["engine/", "agents/", "gm/", "policies/",
             *[f"universes/{uid}/{part}/" for part in ("policies", "rules", "canon")]]
    try:
        result = subprocess.run(["git", "--no-optional-locks", "-C", str(root), "status", "--porcelain=v1", "-z",
                                 "--no-renames", "--untracked-files=all", "--", *paths],
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace",
                                timeout=2)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode:
        return None
    changed = [entry[3:] for entry in result.stdout.split("\0") if len(entry) > 3]
    if not changed:
        return None
    shown = ", ".join(changed[:5]) + (f" (+{len(changed) - 5})" if len(changed) > 5 else "")
    return {"code": "WORKSPACE_DIRTY", "message": f"arquivos técnicos sem commit neste checkout: {shown}. "
            "Em JOGO não edite engine, regras ou cânone; informe em OOC e deixe o conserto para o Dev em worktree "
            "(gm/limite_do_modelo.md). O aviso não bloqueia o turno nem impede escrita direta.", "where": str(root)}
