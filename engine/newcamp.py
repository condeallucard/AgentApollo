"""Criação de campanha a partir de ``campaigns/_template`` + preset do universo."""

from __future__ import annotations

import copy
import re
import shutil

from . import calendar as cal_mod
from . import dice as dice_mod
from .errors import EngineError
from .jsonio import dump_json, load_json, write_atomic
from .paths import campaigns_dir
from .universe import get_universe

ID_RE = re.compile(r"^[a-z][a-z0-9_]{1,40}$")


SEED_DIRS = ("entities/factions/", "world/locations/", "agent_state/npc_")


def new_campaign(cid: str, universe: str = "mushoku_tensei", preset: str | None = "", title: str | None = None,
                 pc: str = "pc_jogador", pool_lines: int = 500) -> str:
    if not ID_RE.match(cid) or cid.startswith("_"):
        raise EngineError("BAD_ID", "id de campanha: minúsculas, números e _ (ex.: minha_campanha)")
    template = campaigns_dir() / "_template"
    target = campaigns_dir() / cid
    if target.exists():
        raise EngineError("EXISTS", f"campanha já existe: {cid}")
    if not template.exists():
        raise EngineError("FILE_NOT_FOUND", "campaigns/_template não existe")
    u = get_universe(universe)
    shutil.copytree(template, target)
    (target / "README.md").unlink(missing_ok=True)
    try:
        meta = load_json(target / "campaign.json")
        meta["id"] = cid
        meta["title"] = title or cid
        meta["universe"] = universe
        if not ID_RE.match(pc) or not pc.startswith("pc_"):
            raise EngineError("BAD_ID", "id do PC deve começar com pc_ (ex.: pc_rudi)")
        meta["player_character"] = pc
        if preset == "":  # o padrão é o 1º preset do universo (o MT: mundo_pleno_v7); sem preset no universo, nenhum
            preset = next(iter(u.manifest.get("presets") or {}), None)
        if preset:
            p = u.preset(preset)
            meta["preset"] = preset
            meta["config"] = copy.deepcopy(p.get("default_config", meta.get("config", {})))
            start = p.get("start_date")
        else:
            meta["preset"] = None
            start = None
        meta.setdefault("config", {})["npc_sheet"] = "nova"  # a ficha da pessoa (rules/social.json#npc_sheet; P-11 de 2026-12-27)
        cal = u.calendar()
        clock = load_json(target / "world" / "clock.json")
        if start:
            clock.update({"year": start["year"], "season": start["season"], "day": start["day"], "minute": start.get("minute", 480)})
        clock["calendar"] = cal["id"]
        clock["absolute_day"] = cal_mod.clock_absolute(cal, clock)
        meta["start_day"] = clock["absolute_day"]  # o marco da fila do cânone (interval.from: marco)
        for rel, value in ((p.get("seed") or {}) if preset else {}).items():  # o mundo que o ponto de entrada já traz
            if not rel.startswith(SEED_DIRS) or ".." in rel or (target / rel).exists():
                raise EngineError("BAD_SEED", f"preset {preset}: seed {rel} fora de {', '.join(SEED_DIRS)} ou já existe no _template")
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            write_atomic(target / rel, dump_json(value))
        for rel, lists in ((p.get("append") or {}) if preset else {}).items():  # listas do _template que o ponto de entrada já enche
            if rel == "source":
                continue
            base = load_json(target / rel) if (target / rel).exists() and ".." not in rel else None
            if not isinstance(base, dict) or not isinstance(lists, dict) or any(not isinstance(base.get(k), list) for k in lists):
                raise EngineError("BAD_SEED", f"preset {preset}: append {rel} pede um arquivo do _template com as listas {list(lists or {})}")
            for k, items in lists.items():
                base[k] += items
            write_atomic(target / rel, dump_json(base))
        write_atomic(target / "world" / "clock.json", dump_json(clock))
        write_atomic(target / "campaign.json", dump_json(meta))
        dice_mod.generate_pool(target, pool_lines)
    except BaseException:
        shutil.rmtree(target, ignore_errors=True)
        raise
    return str(target)
