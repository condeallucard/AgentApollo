"""Permissões de escrita por papel (``agents/permissions.json``)."""

from __future__ import annotations

from fnmatch import fnmatch

from .errors import EngineError
from .jsonio import load_json
from .paths import agents_dir


def load_permissions() -> dict:
    return load_json(agents_dir() / "permissions.json")


def role_of(by: str) -> tuple[str, str | None]:
    if not isinstance(by, str) or not by:
        raise EngineError("MISSING_BY", "operação sem 'by' (gm, rules, world, npc:<id>)")
    if by.startswith("npc:"):
        return "npc", by[4:]
    return by, None


def is_engine_managed(rel: str, perms: dict | None = None) -> bool:
    perms = perms or load_permissions()
    return any(fnmatch(rel, pat) for pat in perms.get("engine_managed", []))


def check(by: str, rel: str, perms: dict | None = None) -> str | None:
    """Devolve None se permitido, ou a razão da recusa."""
    perms = perms or load_permissions()
    role, self_id = role_of(by)
    roles = perms.get("roles", {})
    if role not in roles:
        return f"papel desconhecido: {by}"
    if is_engine_managed(rel, perms):
        field = next(v for k, v in perms["engine_managed"].items() if fnmatch(rel, k))
        return f"{rel} é gerenciado pelo engine; use o campo dedicado do turno: {field}"
    for pat in roles[role].get("write", []):
        pattern = pat.replace("{self}", self_id or "\0")
        if fnmatch(rel, pattern):
            return None
    return f"papel '{role}' não pode escrever {rel}"
