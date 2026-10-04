"""Acesso ao módulo de universo: manifesto, regras (JSON) e cânone.

O engine não tem cópia própria de nenhuma tabela: tudo vem de
``universes/<id>/rules/*.json``. As chaves lidas estão listadas em
``engine/README.md``.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from .errors import EngineError
from .jsonio import load_json
from .paths import universes_dir

# Camadas de autoridade (a de cima sempre vence):
#   project            — o mundo e o RPG do autor (transpostos para canon/ e rules/)
#   obra               — a obra original: só SOMA onde o projeto não fala, nunca contradiz
#   rpg_interpretation — lacuna preenchida pelo sistema / outros RPGs, adaptada ao mundo
#   rpg_created        — criação nova do sistema: NÃO pertence ao cânone
CONFIDENCE_LEVELS = ("project", "obra", "rpg_interpretation", "rpg_created")


class Universe:
    def __init__(self, uid: str, root: Path | None = None):
        self.id = uid
        self.root = (root or universes_dir()) / uid
        manifest = self.root / "universe.json"
        if not manifest.exists():
            raise EngineError("UNIVERSE_NOT_FOUND", f"universo não encontrado: {uid}")
        self.manifest = load_json(manifest)
        self._rules: dict[str, Any] = {}
        self._canon: dict[str, dict] | None = None

    # ---------------------------------------------------------------- rules
    def rules(self, name: str) -> dict:
        if name not in self._rules:
            path = self.root / self.manifest.get("rules_dir", "rules") / f"{name}.json"
            self._rules[name] = load_json(path)
        return self._rules[name]

    @property
    def ranks(self) -> list[str]:
        return list(self.rules("ranks")["order"])

    def rank_index(self, rank: str | None) -> int:
        """1..7 para ranks válidos; 0 para ausente."""
        if rank is None:
            return 0
        order = self.ranks
        if rank not in order:
            raise EngineError("BAD_RANK", f"rank desconhecido: {rank}")
        return order.index(rank) + 1

    @property
    def guild_ranks(self) -> list[str]:
        return list(self.rules("guild")["ranks"])

    @property
    def attributes(self) -> list[str]:
        return list(self.manifest["attributes"])

    def attribute(self, name: str) -> str:
        aliases = self.manifest.get("attribute_aliases", {})
        name = aliases.get(name.upper(), name.upper())
        if name not in self.attributes:
            raise EngineError("BAD_ATTRIBUTE", f"atributo desconhecido: {name}")
        return name

    def calendar(self) -> dict:
        return self.rules("calendar")

    def maturation_age(self) -> int:
        return int(self.rules("magic")["maturation_age"])

    def content_adult_age(self) -> int:
        return int(self.rules("races")["content_adult_age"])

    def race(self, race_id: str) -> dict | None:
        return self.rules("races")["races"].get(race_id)

    # ---------------------------------------------------------------- canon
    def canon_dir(self) -> Path:
        return self.root / self.manifest.get("canon_dir", "canon")

    def canon_files(self) -> list[Path]:
        return sorted(p for p in self.canon_dir().rglob("*.json") if p.name != "index.json")

    def canon(self) -> dict[str, dict]:
        """id -> registro (com '_file' e '_defaults'). Construído na hora."""
        if self._canon is None:
            index: dict[str, dict] = {}
            for path in self.canon_files():
                data = load_json(path)
                defaults = data.get("defaults", {})
                for entry in data.get("entries", []):
                    rec = dict(entry)
                    rec["_file"] = path.relative_to(self.root).as_posix()
                    rec["_defaults"] = defaults
                    index.setdefault(entry["id"], rec)
            self._canon = index
        return self._canon

    def canon_get(self, cid: str) -> dict | None:
        return self.canon().get(cid)

    def obra_notes(self) -> dict[str, dict]:
        """Notas 'obra original ≠ este mundo' (adaptation/obra_original.json): o que NÃO importar."""
        path = self.root / self.manifest.get("adaptation_dir", "adaptation") / "obra_original.json"
        if not path.exists():
            return {}
        return {d["id"]: d for d in load_json(path).get("entries", [])}

    def source_siglas(self) -> dict[str, list[str]]:
        """Siglas de fonte aceitas por camada (manifesto ``source_siglas``)."""
        return {k: list(v) for k, v in self.manifest.get("source_siglas", {}).items()}

    def preset(self, name: str) -> dict:
        rel = self.manifest.get("presets", {}).get(name)
        if not rel:
            raise EngineError("PRESET_NOT_FOUND", f"preset não encontrado: {name}")
        return load_json(self.root / rel)


@lru_cache(maxsize=8)
def _cached(uid: str, root: str) -> Universe:
    return Universe(uid, Path(root))


def get_universe(uid: str) -> Universe:
    return _cached(uid, str(universes_dir()))


def clear_cache() -> None:
    _cached.cache_clear()
