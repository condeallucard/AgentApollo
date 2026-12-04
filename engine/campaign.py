"""Uma campanha = uma pasta de JSON. Leitura com camada de staging.

Toda escrita passa por ``stage`` / ``stage_text`` e só chega ao disco em
``commit``, que grava o conjunto em ``.commit.json`` e depois cada arquivo por
tmp + rename, o ``campaign.json`` por último. Assim a validação enxerga o
estado depois da mudança antes de qualquer byte ser gravado, e um commit
interrompido termina na próxima abertura (tudo ou nada).
"""

from __future__ import annotations

import copy
import json
import os
from functools import lru_cache
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

from . import calendar as cal_mod
from .errors import EngineError
from .jsonio import dump_json, load_json, write_atomic
from .paths import resolve_campaign
from .universe import Universe, get_universe

_MISSING = object()


def safe_rel(rel: str) -> str:
    """Normaliza um caminho relativo à campanha e recusa fuga da pasta."""
    if not isinstance(rel, str) or not rel.strip():
        raise EngineError("BAD_PATH", "caminho vazio")
    return _safe_rel(rel)


@lru_cache(maxsize=4096)  # função pura, ~10 mil chamadas por validate (leva 131); a recusa não entra no cache
def _safe_rel(rel: str) -> str:
    p = PurePosixPath(rel.replace("\\", "/"))
    win = PureWindowsPath(rel)
    if p.is_absolute() or ".." in p.parts or win.drive or win.anchor:
        raise EngineError("PATH_ESCAPE", f"caminho fora da campanha: {rel}")
    return str(p)


JOURNAL = ".commit.json"  # o commit em curso; existe só entre o primeiro e o último arquivo gravado


def _play(root: Path, files: list) -> None:
    for rel, text in files:
        write_atomic(root / safe_rel(rel), text)
    (root / JOURNAL).unlink()


class Campaign:
    def __init__(self, root: Path):
        self.root = Path(root)
        self._staged: dict[str, Any] = {}
        self._staged_text: dict[str, str] = {}
        self._cache: dict[str, Any] = {}
        if (self.root / JOURNAL).exists():  # commit interrompido: termina antes de qualquer leitura
            _play(self.root, load_json(self.root / JOURNAL)["files"])

    @classmethod
    def open(cls, ref: str) -> "Campaign":
        return cls(resolve_campaign(ref))

    # ------------------------------------------------------------- reading
    def path(self, rel: str) -> Path:
        return self.root / safe_rel(rel)

    def exists(self, rel: str) -> bool:
        rel = safe_rel(rel)
        return rel in self._staged or rel in self._staged_text or (self.root / rel).exists()

    def load(self, rel: str, default: Any = _MISSING) -> Any:
        rel = safe_rel(rel)
        if rel in self._staged:
            return self._staged[rel]
        if rel not in self._cache:
            path = self.root / rel
            if not path.exists():
                if default is _MISSING:
                    raise EngineError("FILE_NOT_FOUND", f"{rel} não existe na campanha")
                return copy.deepcopy(default)
            self._cache[rel] = load_json(path)
        return self._cache[rel]

    def load_copy(self, rel: str, default: Any = _MISSING) -> Any:
        return copy.deepcopy(self.load(rel, default))

    def load_text(self, rel: str, default: str = "") -> str:
        rel = safe_rel(rel)
        if rel in self._staged_text:
            return self._staged_text[rel]
        path = self.root / rel
        return path.read_text(encoding="utf-8") if path.exists() else default

    def listdir(self, rel_dir: str, suffix: str = ".json") -> list[str]:
        rel_dir = safe_rel(rel_dir)
        names: set[str] = set()
        base = self.root / rel_dir
        if base.is_dir():
            # scandir traz o tipo na listagem: o is_file() do Path era um stat por arquivo, ~10% da suíte (leva 132)
            with os.scandir(base) as it:
                names.update(f"{rel_dir}/{e.name}" for e in it if e.name.endswith(suffix) and not e.name.startswith(".") and e.is_file())
        names.update(k for k in list(self._staged) + list(self._staged_text) if k.startswith(rel_dir + "/") and k.endswith(suffix) and "/" not in k[len(rel_dir) + 1 :])
        return sorted(names)

    # ------------------------------------------------------------- staging
    def stage(self, rel: str, data: Any) -> None:
        self._staged[safe_rel(rel)] = data

    def stage_text(self, rel: str, text: str) -> None:
        self._staged_text[safe_rel(rel)] = text

    def append_text(self, rel: str, text: str, header: str = "") -> None:
        current = self.load_text(rel, header)
        if current and not current.endswith("\n"):
            current += "\n"
        self.stage_text(rel, current + text)

    def write_now(self, rel: str, data: Any) -> None:
        """Grava fora do ciclo de turno (rascunho de turno proposto) mantendo o cache coerente."""
        rel = safe_rel(rel)
        write_atomic(self.root / rel, dump_json(data))
        self._cache[rel] = data

    def remove_now(self, rel: str) -> None:
        rel = safe_rel(rel)
        (self.root / rel).unlink(missing_ok=True)
        self._cache.pop(rel, None)

    def staged_files(self) -> list[str]:
        return sorted(set(self._staged) | set(self._staged_text))

    def unstage(self, rel: str) -> None:
        """Tira um arquivo encenado, sem mexer nos outros."""
        self._staged.pop(safe_rel(rel), None)

    def discard(self) -> None:
        self._staged.clear()
        self._staged_text.clear()

    def commit(self) -> list[str]:
        """O conjunto vai primeiro ao JOURNAL e só então arquivo por arquivo; parou no meio, a próxima abertura termina
        (roll-forward: o conteúdo já foi validado). Sem ele, o ledger novo ficava com o campaign.json velho."""
        files = [(rel, dump_json(self._staged[rel])) for rel in sorted(k for k in self._staged if k != "campaign.json")]
        files += [(rel, self._staged_text[rel]) for rel in sorted(self._staged_text)]
        if "campaign.json" in self._staged:
            files.append(("campaign.json", dump_json(self._staged["campaign.json"])))
        write_atomic(self.root / JOURNAL, json.dumps({"files": files}, ensure_ascii=False))
        try:
            _play(self.root, files)
        except OSError as exc:
            raise EngineError("COMMIT_INTERRUPTED", f"a gravação parou no meio ({exc}); o conjunto validado está em "
                                                    f"{JOURNAL} e o próximo comando nesta campanha termina de gravar") from exc
        written = [rel for rel, _ in files]
        for rel in list(self._staged):
            self._cache[rel] = self._staged[rel]
        self.discard()
        return written

    # ------------------------------------------------------------- helpers
    @property
    def meta(self) -> dict:
        return self.load("campaign.json")

    @property
    def id(self) -> str:
        return self.meta["id"]

    @property
    def universe(self) -> Universe:
        return get_universe(self.meta["universe"])

    @property
    def clock(self) -> dict:
        return self.load("world/clock.json")

    def today(self) -> int:
        return int(self.clock["absolute_day"])

    def character_path(self, cid: str) -> str:
        return f"entities/characters/{cid}.json"

    def character(self, cid: str) -> dict | None:
        rel = self.character_path(cid)
        return self.load(rel) if self.exists(rel) else None

    def characters(self) -> dict[str, dict]:
        """As fichas de pé: a de ``retracted`` (criada por turno que um /retcon anulou; DEV-20261204-SL-45) fica de fora da
        listagem (status, cena, pente fino, busca) e segue legível pelo id (character), para o histórico."""
        out = {PurePosixPath(rel).stem: self.load(rel) for rel in self.listdir("entities/characters")}
        return {k: v for k, v in out.items() if not (isinstance(v, dict) and v.get("retracted"))}

    def faction(self, fid: str) -> dict | None:
        rel = f"entities/factions/{fid}.json"
        return self.load(rel) if self.exists(rel) else None

    def factions(self) -> dict[str, dict]:
        return {PurePosixPath(rel).stem: self.load(rel) for rel in self.listdir("entities/factions")}

    def quests(self) -> dict[str, dict]:
        return {PurePosixPath(rel).stem: self.load(rel) for rel in self.listdir("quests")}

    def location(self, lid: str) -> dict | None:
        rel = f"world/locations/{lid}.json"
        if self.exists(rel):
            return self.load(rel)
        rec = self.universe.canon_get(lid)
        if rec and rec.get("type") == "location":
            return rec
        return None

    def location_chain(self, lid: str | None) -> list[str]:
        chain: list[str] = []
        current = lid
        while current and current not in chain:
            loc = self.location(current)
            if loc is None:
                break
            chain.append(current)
            current = loc.get("parent")
        return chain

    def entity_exists(self, eid: str) -> bool:
        """Personagem, facção, local, quest, domínio, fio ou registro canônico."""
        if not eid:
            return False
        if self.exists(self.character_path(eid)) or self.exists(f"entities/factions/{eid}.json"):
            return True
        if self.exists(f"quests/{eid}.json") or self.location(eid) is not None or self.exists(f"world/domains/{eid}.json"):
            return True
        threads = self.load("threads.json", {"threads": []}).get("threads", [])
        if any(t.get("id") == eid for t in threads):
            return True
        return self.universe.canon_get(eid) is not None

    def age_of(self, character: dict) -> int | None:
        birth = character.get("profile", {}).get("birth")
        if not birth:
            return None
        return cal_mod.age_years(self.universe.calendar(), birth, self.today())

    def play_gap(self, since: str | None, now: int) -> int:
        """Turnos de jogo depois de ``since`` (T…) até o número ``now``: meta e criação não são cena (o PATRON_STINGY
        contava retcon e revisão)."""
        start = int(str(since or "T0")[1:] or 0)
        return sum(1 for k in range(start + 1, now + 1) if not str(
            (self.load(f"turns/T{k:06d}.json", {}).get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")))

    def session_id(self) -> str:
        return self.meta["session"]["current"]

    def next_id(self, series: str, prefix: str, width: int) -> str:
        meta = self.load_copy("campaign.json")
        n = int(meta["counters"].get(series, 1))
        meta["counters"][series] = n + 1
        self.stage("campaign.json", meta)
        return f"{prefix}{n:0{width}d}"
