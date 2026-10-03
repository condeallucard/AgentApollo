"""Resolução de caminhos.

A raiz é lida NA CHAMADA (nunca fixada na importação): a variável de ambiente
``RPG_ROOT`` permite isolar testes sem tocar o workspace real (lição L-18 do
projeto narutorpg e do Claude-Code-Game-Master).
"""

from __future__ import annotations

import os
from pathlib import Path


def repo_root() -> Path:
    env = os.environ.get("RPG_ROOT")
    if env:
        return Path(env).resolve()
    return Path(__file__).resolve().parent.parent


def campaigns_dir() -> Path:
    return repo_root() / "campaigns"


def universes_dir() -> Path:
    return repo_root() / "universes"


def agents_dir() -> Path:
    return repo_root() / "agents"


def resolve_campaign(ref: str) -> Path:
    """Aceita um id (``demo_roa``) ou um caminho (``campaigns/demo_roa``)."""
    p = Path(ref)
    if p.is_dir() and (p / "campaign.json").exists():
        return p.resolve()
    candidate = campaigns_dir() / ref
    if (candidate / "campaign.json").exists():
        return candidate.resolve()
    rel = repo_root() / ref
    if (rel / "campaign.json").exists():
        return rel.resolve()
    from .errors import EngineError

    raise EngineError("CAMPAIGN_NOT_FOUND", f"campanha não encontrada: {ref}")
