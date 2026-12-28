"""Mecanismos que só o universo liga (Demiurgus, Solo Leveling, leva A): sem a chave nas regras do universo, nada roda
e a mesa segue igual. Cada função diz a chave que a liga.

- ``rules/world.json#local_time`` e ``locations[].time_ratio``: o lugar onde o tempo corre mais rápido (T-014);
- ``rules/world.json#clocked_places``: o lugar com relógio que o tick enche (T-010);
- ``rules/world.json#daily_tables``: o fundo gerado por tabela a cada dia (T-011), em ``world/board.json``;
- ``rules/world.json#recurring``: o agendado que volta com intervalo sorteado (T-012), e só no posto do PC com ``while_pc`` {path, in};
- ``rules/social.json#public_reach``: o portador ``_public`` com a faixa de alcance (T-003);
- ``rules/economy.json#extra_currencies``: a segunda carteira em ``money.<chave>`` (T-023);
- ``rules/progression.json#levels`` e ``rules/attributes.json#ceiling``: nível, pontos e o teto do atributo (T-024);
- ``rules/checks.json#critical_by_attribute`` e ``#rerolls_by_attribute``: o crítico e a rerrolagem do PC (T-027);
- ``rules/economy.json#house_games``: o jogo da casa (T-033).

O dado do tick sai fixo pela semente (a campanha, a regra e o dia), como a disputa agendada (``checks.run_contest``):
refazer o apply não rerrola, e quem audita refaz pela semente.
"""

from __future__ import annotations

import functools
import hashlib
import json
import math
import random
import re
from typing import Callable

from . import dice as dice_mod
from . import rules as R
from .campaign import Campaign
from .errors import EngineError, Report


def seeded(*parts) -> Callable[[int], int]:
    gen = random.Random(int(hashlib.md5(":".join(map(str, parts)).encode()).hexdigest(), 16))
    return lambda sides: gen.randint(1, sides)


def _roll(expr: str, rng) -> int:
    return int(dice_mod.roll(expr, rng=rng)["total"])


def world_rules(c: Campaign) -> dict:
    return c.universe.optional_rules("world")


# ---------------------------------------------------------------- T-014: tempo local
def local_time(c: Campaign, at: str | None = None) -> tuple[str, float] | None:
    """(local, razão) do lugar onde o tempo corre mais rápido na cadeia de ``at`` (padrão: o lugar do PC), ou None (sem
    rules/world.json#local_time, sempre None)."""
    if not world_rules(c).get("local_time"):
        return None
    if at is None:
        at = (c.character(c.meta.get("player_character")) or {}).get("location")
    for lid in c.location_chain(at):
        ratio = (c.location(lid) or {}).get("time_ratio")
        if isinstance(ratio, (int, float)) and ratio > 1:
            return lid, ratio
    return None


def world_minutes(c: Campaign, minutes: int, at: str | None = None) -> int:
    """Os minutos que o relógio do mundo anda: dentro do lugar de razão N, minutos ÷ N (para cima); fora, os mesmos."""
    inner = local_time(c, at) if minutes else None
    return minutes if not inner else math.ceil(int(minutes) / inner[1])


def decide_local_time(c: Campaign, turn: dict, originals: dict) -> None:
    """apply: o tempo do turno conta pelo lugar do PC no começo dele (quem entra ou sai no turno anda o turno pelo lugar de
    onde partiu, como o 🕰️ do turn new). Grava as duas contas no turno (campo do engine)."""
    turn.pop("local_time", None)
    minutes = int((turn.get("time") or {}).get("advance_minutes", 0) or 0)
    pc = c.meta.get("player_character")
    rel = c.character_path(pc) if pc else None
    doc = originals.get(rel) if rel in originals else c.character(pc) if pc else None
    inner = local_time(c, (doc or {}).get("location")) if minutes > 0 and isinstance(doc, dict) else None
    if inner:
        turn["local_time"] = {"location": inner[0], "ratio": inner[1], "minutes": minutes,
                              "world_minutes": math.ceil(minutes / inner[1])}


def turn_world_minutes(turn: dict) -> int:
    """Os minutos do mundo do turno: os do tempo local, se houve, senão o advance_minutes."""
    lt = turn.get("local_time")
    return int(lt["world_minutes"]) if lt else max(0, int((turn.get("time") or {}).get("advance_minutes", 0) or 0))


def stage_local_clock(c: Campaign, turn: dict) -> None:
    """O relógio de dentro (fome, frio, cansaço) anda os minutos inteiros e fica no local."""
    lt = turn.get("local_time")
    rel = f"world/locations/{lt['location']}.json" if lt else None
    if not lt or not c.exists(rel):
        return
    loc = c.load_copy(rel)
    lc = loc.setdefault("local_clock", {"minutes": 0})
    lc["minutes"] = int(lc.get("minutes", 0)) + int(lt["minutes"])
    c.stage(rel, loc)


def check_locations(c: Campaign, rep: Report) -> None:
    """validate: razão de tempo e relógio de lugar só nos tipos que o universo declara (world.json)."""
    rules = world_rules(c)
    lt = rules.get("local_time") or {}
    cp = rules.get("clocked_places") or {}
    for rel in c.listdir("world/locations"):
        loc = c.load(rel, {}) or {}
        kind = loc.get("kind")
        if loc.get("time_ratio") is not None and kind not in (lt.get("kinds") or []):
            rep.error("LOCAL_TIME_KIND", f"time_ratio em local '{kind}': só nos tipos de rules/world.json#local_time.kinds "
                                         f"({', '.join(lt.get('kinds') or []) or 'nenhum neste universo'})", rel)
        if loc.get("clock") is not None:
            if kind not in (cp.get("kinds") or []):
                rep.error("PLACE_CLOCK_KIND", f"relógio em local '{kind}': só nos tipos de rules/world.json#clocked_places.kinds "
                                              f"({', '.join(cp.get('kinds') or []) or 'nenhum neste universo'})", rel)
                continue
            miss = [f for f in cp.get("required") or [] if loc.get(f) in (None, "")]
            if miss:
                rep.error("PLACE_FIELDS", f"local '{kind}' com relógio sem {', '.join(miss)}: a verdade se grava na criação "
                                          f"(rules/world.json#clocked_places.required; AGENTS §8)", rel)


def check_floors(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """apply: o lugar de andares (rules/system.json#instant_dungeon.floors; DEV-20261210-SL-65, autor 11/12) nasce com a população
    de cada andar de massa rolada no turno, e passar do andar de um guardião pede a ficha dele em floors.guardian_ids."""
    rule = (c.universe.optional_rules("system").get("instant_dungeon") or {}).get("floors") or {}
    if not rule:
        return
    gone = superseded(turn)
    purposes = {str(r.get("purpose") or "") for r in turn.get("rolls", []) or [] if r.get("id") not in gone}
    for rel in dict.fromkeys(str(o.get("file", "")) for o in turn.get("state_changes", []) or []):
        if not rel.startswith("world/locations/"):
            continue
        loc = c.load(rel, {}) or {}
        fl, before = loc.get("floors") or {}, (originals.get(rel) or {}).get("floors")
        if not fl:
            continue
        castle = (c.universe.optional_rules("system").get("instant_dungeon") or {}).get("demon_castle") or {}
        if castle and before is None:  # a próxima chave S é a do Castelo (DEV-20261218-SL-94)
            if loc.get("id") == castle["place"] and any(fl.get(k) != v for k, v in castle["floors"].items()):
                rep.error("CASTLE_FLOORS", f"{loc['id']}: floors é {castle['floors']} (rules/system.json#instant_dungeon.demon_castle)")
            elif loc.get("id") != castle["place"] and loc.get("rank_real") == "S" and c.location(castle["place"]) is None:
                rep.error("CASTLE_FIRST", f"{loc.get('id')}: a próxima chave S abre o Castelo do Demônio, o lugar {castle['place']} "
                                          f"(rules/system.json#instant_dungeon.demon_castle)")
        guards = [int(g) for g in fl.get("guardians") or []] + ([int(fl["boss_floor"])] if fl.get("boss_floor") else [])
        if before is None:
            pop = fl.get("population") or {}
            mass = [n for n in range(1, int(fl.get("total") or 0) + 1) if n not in guards]
            bad = [n for n in mass if str(n) not in pop or f"população do {loc.get('id')} andar {n}" not in purposes]
            if bad:
                rep.error("FLOORS_POPULATION", f"{loc.get('id')}: {len(bad)} andar(es) de massa sem a população rolada no turno "
                                               f"(andares {bad[0]}…{bad[-1]}): para cada um, engine roll {rule.get('population_roll')} "
                                               f"--purpose 'população do {loc.get('id')} andar <n>' --turn T, e o total em floors.population."
                                               f"<n> (rules/system.json#instant_dungeon.floors)", rel)
            continue
        old, new = int(before.get("cleared") or 0), int(fl.get("cleared") or 0)
        for g in guards:
            gid = (fl.get("guardian_ids") or {}).get(str(g))
            if old < g <= new and not (gid and c.character(gid)):
                rep.error("FLOORS_GUARDIAN", f"{loc.get('id')}: o andar {g} tem guardião e passou sem a ficha dele: crie o NPC de monstro "
                                             f"no turno em que o Jogador entra no andar e grave floors.guardian_ids.{g} "
                                             f"(rules/system.json#instant_dungeon.floors)", rel)


# ---------------------------------------------------------------- T-010: relógio de lugar
def advance_place_clocks(c: Campaign, end_abs: int, events: list, report: list, pending: list, consequences: list, advance) -> None:
    """O relógio do lugar enche pela cadência, como o do fio; cheio, vira evento e consequência devida (a ruptura)."""
    kinds = (world_rules(c).get("clocked_places") or {}).get("kinds") or []
    quiet = (world_rules(c).get("clocked_places") or {}).get("closed_by_others") or {}
    if not kinds:
        return
    for rel in c.listdir("world/locations"):
        loc = c.load_copy(rel)
        clk = loc.get("clock") or {}
        if loc.get("kind") not in kinds or loc.get("closed") or clk.get("status") == "complete" \
                or not clk.get("cadence_days") or clk.get("next_tick_day") is None:
            continue
        steps = advance(clk, end_abs)
        for n in steps:
            report.append(f"⏳ {loc.get('name', loc.get('id'))}: '{clk.get('name')}' {n}/{clk['segments']}")
        pc = c.character(c.meta.get("player_character") or "") or {}
        if loc.get("night_wait") and int(clk["filled"]) >= int(clk["segments"]) - 1 and loc.get("id") not in c.location_chain(pc.get("location")):
            late = c.universe.rules("portals")["night"]["unattended"]  # o que a ordem da noite deixou e o PC não buscou: nunca rompe (autor 17/12)
            clk["status"], loc["closed"], loc["rights_owner"] = "complete", True, late["owner"]
            report.append(f"⏳ {loc.get('name', loc.get('id'))}: {late['what']}")
            c.stage(rel, loc)
            continue
        if int(clk["filled"]) >= int(clk["segments"]):
            clk["status"] = "complete"
            if loc.get(quiet.get("rank_field")) in (quiet.get("ranks") or []) and loc.get("rights_owner") == quiet.get("owner"):
                loc["closed"] = True  # o portal fraco sem dono os independentes fecham: sem ruptura nem consequência (SL-78)
                report.append(f"⏳ {loc.get('name', loc.get('id'))}: {quiet.get('report')}")
                c.stage(rel, loc)
                continue
            events.append({"type": "clock", "summary": f"Relógio cheio — {loc.get('name')}: {clk.get('on_complete', '')}".strip(),
                           "actors": [], "witnesses": [], "location": loc.get("id"), "importance": 6, "offscreen": True,
                           "auto_knowledge": False})
            sid = f"CONSEQ_{loc.get('id')}_{end_abs}"
            consequences.append({"id": sid, "day": end_abs, "status": "due", "reminder": True, "consequence_of": loc.get("id"),
                                 "description": f"Consequência devida — {loc.get('name')}: {clk.get('on_complete', '')}"})
            pending.append(f"Relógio do lugar {loc.get('id')} cheio: consequência natural, nunca punição; fica no recap como {sid} "
                           f"até o evento que a concretiza levar --fulfills {sid}")
        if steps or clk.get("status") == "complete":
            c.stage(rel, loc)


def drop_closed_consequences(c: Campaign) -> None:
    """O lugar com relógio que fechou não deve mais a consequência dele (achado DEV-20261216-SL-78: 17 lembretes de portal
    fechado no recap). Roda depois do --fulfills: o turno que fecha o portal ainda pode citá-la."""
    if not world_rules(c).get("clocked_places"):
        return
    ws = c.load_copy("agent_state/world.json", {"scheduled": []})
    gone = [s for s in ws.get("scheduled") or [] if s.get("status") == "due" and str(s.get("consequence_of") or "").startswith("loc_")
            and (c.location(s["consequence_of"]) or {}).get("closed")]
    for s in gone:
        s["status"], s["fulfilled_by"] = "done", "closed"
    if gone:
        c.stage("agent_state/world.json", ws)


def check_left_open(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """apply: o PC sai de um lugar com relógio (o portal) que fica aberto, sem closed nem agendado dele no turno
    (rules/world.json#clocked_places.left_open; achado DEV-20261202-SL-31, o Duplo da klein correu o relógio 3 dias)."""
    cp = world_rules(c).get("clocked_places") or {}
    pc = c.meta.get("player_character")
    if not cp.get("left_open") or not pc:
        return
    rel = c.character_path(pc)
    ops = turn.get("state_changes", []) or []
    moves = [o.get("value") for o in ops if o.get("file") == rel and o.get("path") == "location" and o.get("op") == "set"]
    if not moves:
        return
    start = (originals.get(rel) if rel in originals else c.character(pc)) or {}
    for lid in dict.fromkeys([start.get("location"), *moves[:-1]]):
        loc = c.location(lid) if lid else None
        if not loc or loc.get("kind") not in (cp.get("kinds") or []) or lid == moves[-1]:
            continue
        mine = [o for o in ops if str(o.get("file", "")).endswith(f"/{lid}.json") or
                (o.get("path") == "scheduled" and ((o.get("value") or {}).get("event") or {}).get("location") == lid)]
        if loc.get("closed") or loc.get("retracted") or any(o.get("path") in ("closed", "scheduled", "retracted") for o in mine):
            continue
        if loc.get("instant") and cp.get("left_open_instant"):  # a instantânea não tem relógio: o aviso do Duplo confundia (ensaio da leva 281)
            rep.warn("PLACE_LEFT_OPEN", f"o PC sai de {lid} ({loc.get('name', '')}), instantânea ainda aberta: {cp['left_open_instant']}")
            continue
        rep.warn("PLACE_LEFT_OPEN", f"o PC sai de {lid} ({loc.get('name', '')}) e o lugar fica aberto, com o relógio "
                                    f"'{(loc.get('clock') or {}).get('name', '')}' correndo: {cp['left_open']}")


# ---------------------------------------------------------------- T-011: tabela diária
def daily_tables(c: Campaign, start_abs: int, end_abs: int, report: list) -> None:
    """Cada dia que o turno alcança ganha o fundo da tabela (quantidade e categoria pelo dado da semente), em
    ``world/board.json#<tabela>``; o que passou de ``keep_days`` sai. O fundo não é entidade: vira lugar só o que alguém
    com ficha mexe."""
    tables = world_rules(c).get("daily_tables") or []
    if not tables:
        return
    board = c.load_copy("world/board.json", {})
    changed = False
    for t in tables:
        keep = int(t.get("keep_days", 1))
        rows = [r for r in board.get(t["id"], []) if int(r["day"]) > end_abs - keep]
        have = {int(r["day"]) for r in rows}
        for day in sorted(set(range(max(start_abs + 1, end_abs - keep + 1), end_abs + 1)) | {end_abs}):  # hoje sempre: a lista existe antes de o PC olhar
            if day in have:
                continue
            rng = seeded(c.meta.get("id"), t["id"], day)
            n = max(0, _roll(t["count"], rng))
            if not n:  # a tabela rara (o IPO: 1d10-9) não lança nada no dia
                continue
            weights = t["weights"]
            got: dict[str, int] = {}
            for k in range(n):
                pick, acc = rng(sum(weights.values())), 0
                cat = next(cat for cat, w in weights.items() if (acc := acc + w) >= pick)
                rows.append({"id": f"{t.get('prefix', t['id'])}{day}-{k + 1}", "day": day, "category": cat})
                got[cat] = got.get(cat, 0) + 1
            report.append(f"🗂️ {t.get('label', t['id'])}, {_age(end_abs, day)} (dia absoluto {day}): {n} novos ("
                          + ", ".join(f"{cat} {got[cat]}" for cat in weights if cat in got) + ")")
        if rows != board.get(t["id"]):
            board[t["id"]] = rows
            changed = True
    if changed:
        c.stage("world/board.json", board)


def _age(today: int, day: int) -> str:
    n = today - day
    return "hoje" if n == 0 else "ontem" if n == 1 else f"há {n} dias"


def board_text(c: Campaign, table: str | None = None) -> str:
    from . import portals

    tables = world_rules(c).get("daily_tables") or []
    if not tables:
        raise EngineError("BOARD_UNDECLARED", "este universo não tem tabela diária (rules/world.json#daily_tables)")
    board = c.load("world/board.json", {})
    today = c.today()
    out = []
    for t in tables:
        if table and t["id"] != table:
            continue
        rows, by = [], {}
        for r in board.get(t["id"], []):  # o id leva o dia absoluto, não o do calendário: a idade dita evita a leitura errada (klein T000192)
            tag = _age(today, int(r["day"]))
            # a linha que virou lugar (place_prefix + id): o fechado sai da lista e o vendido diz o dono (DEV-20261210-SL-68)
            place = c.location(t["place_prefix"] + r["id"].lower().replace("-", "_")) if t.get("place_prefix") else None
            if (place and place.get("closed")) or r.get("by"):  # by: a equipe de uma casa fechou (rules/company.json#tasks.raide.teams)
                continue
            if place and place.get("rights_owner") not in (None, "", "associacao"):
                tag += f", dono: {place['rights_owner']}"
            rows.append(r)
            sale = t.get("place_prefix") and r["category"] in ("C", "B", "A") and portals.rules(c)
            by.setdefault(r["category"], []).append("\n      " + portals.lot_text(c, r, tag) if sale else f"{r['id']} ({tag})")
        out.append(f"🗂️ {t.get('label', t['id'])}: {len(rows)} abertos (" + ", ".join(f"{k} {len(by.get(k, []))}" for k in t["weights"]) + ")"
                   + (f" · {t['note']}" if t.get("note") else ""))
        for k in t["weights"]:
            if by.get(k):
                out.append(f"   {k}: " + ("" if by[k][0].startswith("\n") else ", ").join(by[k][-8:]) + (f" (+{len(by[k]) - 8})" if len(by[k]) > 8 else ""))
    if portals.rules(c).get("abroad") and not table:
        out.append(f"🌍 fora da Coreia: engine board {c.meta.get('id')} --pais loc_<país>. {portals.rules(c)['reach_rule']['rule']}")
    return "\n".join(out)


# ---------------------------------------------------------------- T-012: agendado recorrente
def recurring(c: Campaign, ws: dict, start_abs: int, end_abs: int, report: list) -> None:
    """O agendado que volta: o primeiro em ``first`` dias, cada próximo ``every`` dias depois do anterior (dado da semente),
    até passar do dia do turno; o que vence o tick dispara como todo agendado."""
    rules = world_rules(c).get("recurring") or []
    sched = ws.setdefault("scheduled", [])
    pcs = [ch for ch in c.characters().values() if isinstance(ch, dict) and ch.get("kind") == "pc"]
    field = lambda ch, path: functools.reduce(lambda d, k: d.get(k) if isinstance(d, dict) else None, path.split("."), ch)
    for rule in rules:
        if (w := rule.get("while_pc")) and not any(str(field(ch, w["path"])) in w["in"] for ch in pcs):
            continue  # a regra do posto do PC: o PC promovido sai dela, e o agendado que já existe segue
        mine = sorted((s for s in sched if s.get("recurring") == rule["id"]), key=lambda s: int(s.get("day", 0)))
        if not mine:
            base = start_abs  # o primeiro conta do dia em que a regra começou a valer na mesa
            day = base + max(1, _roll(rule["first"], seeded(c.meta.get("id"), rule["id"], "first")))
            mine.append(_occurrence(c, sched, rule, day))
        while int(mine[-1]["day"]) <= end_abs:
            last = int(mine[-1]["day"])
            mine.append(_occurrence(c, sched, rule, last + max(1, _roll(rule["every"], seeded(c.meta.get("id"), rule["id"], last)))))
        nxt = mine[-1]
        if nxt.get("_new"):
            nxt.pop("_new")
            report.append(f"🔁 {rule.get('label', rule['id'])}: o próximo no dia {nxt['day']} ({nxt['id']})")
        for s in mine:
            s.pop("_new", None)


def _occurrence(c: Campaign, sched: list, rule: dict, day: int) -> dict:
    n = sum(1 for s in sched if s.get("recurring") == rule["id"]) + 1
    s = {"id": f"SCH_{rule['id']}_{n}", "day": day, "status": "pending", "recurring": rule["id"], "_new": True,
         "description": rule["description"],
         "event": {"type": "world", "summary": rule["description"], "importance": int(rule.get("importance", 6)),
                   **({"location": rule["location"]} if rule.get("location") else {})}}
    sched.append(s)
    return s


def recurring_pending(c: Campaign, fired: list[str]) -> list[str]:
    rules = {r["id"]: r for r in world_rules(c).get("recurring") or []}
    return [f"🔁 {rules[r].get('label', r)} disparou: {rules[r]['on_fire']}" for r in fired if rules.get(r, {}).get("on_fire")]


# ---------------------------------------------------------------- T-003: alcance público
PUBLIC = "_public"


def public_rule(c: Campaign) -> dict:
    return c.universe.rules("social").get("public_reach") or {}


def reach_covers(c: Campaign, reach: dict, where: str | None) -> bool:
    """A faixa cobre quem está em ``where``: o primeiro local da cadeia da origem com o tipo da faixa está na cadeia dele."""
    band = next((b for b in public_rule(c).get("bands") or [] if b.get("id") == (reach or {}).get("band")), None)
    if band is None:
        return False
    if band.get("all"):
        return True
    return reach_anchor(c, reach) in c.location_chain(where)


def reach_anchor(c: Campaign, reach: dict) -> str | None:
    """O local que a faixa cobre: o primeiro da cadeia da origem com o tipo dela; a faixa de todos, a raiz da cadeia (o mundo).
    É a região onde o post paga a fama (rules/social.json#fame.gain.by_band)."""
    band = next((b for b in public_rule(c).get("bands") or [] if b.get("id") == (reach or {}).get("band")), None)
    origin = c.location_chain((reach or {}).get("origin"))
    if band is None or not origin:
        return None
    if band.get("all"):
        return origin[-1]
    return next((x for x in origin if (c.location(x) or {}).get("kind") in (band.get("kinds") or [])), reach.get("origin"))


def tied(c: Campaign, a: str, b: str | None) -> bool:
    """Aresta em relationships/ de um para o outro, em qualquer sentido (o vínculo vê fora da faixa)."""
    if not b:
        return False
    if a == b:
        return True
    for src, dst in ((a, b), (b, a)):
        if any(e.get("to") == dst for e in c.load(f"relationships/{src}.json", {}).get("edges", []) or []):
            return True
    return False


def public_items(c: Campaign, character_id: str) -> list[dict]:
    """O que o portador público tem e alcança o personagem (faixa ou vínculo com quem postou)."""
    if not public_rule(c):
        return []
    ch = c.character(character_id) or {}
    out = []
    for item in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", []):
        reach = item.get("reach") or {}
        if not item.get("retracted") and (reach_covers(c, reach, ch.get("location")) or tied(c, character_id, reach.get("poster"))):
            out.append(item)
    return out


def country_of(c: Campaign, loc: str | None) -> str | None:
    """O país do lugar: o primeiro da cadeia com o tipo de press.national.kinds."""
    kinds = (((c.universe.rules("social").get("press") or {}).get("national") or {}).get("kinds")) or []
    return next((x for x in c.location_chain(loc) if (c.location(x) or {}).get("kind") in kinds), None)


def story_countries(c: Campaign) -> dict:
    """país → o registro de fama do PC nele, para os países com história com o PC: o de origem (profile.home_country, escolha do
    jogador na sessão zero) e todo o que tem ``relation`` em world/fame.json (rules/social.json#fame.by_story; autor 16/12)."""
    if not c.universe.rules("social")["fame"].get("by_story"):
        return {}
    regions = c.load("world/fame.json", {}).get("regions") or {}
    home = ((c.character(c.meta.get("player_character") or "") or {}).get("profile") or {}).get("home_country")
    return {loc: regions.get(loc) or {} for loc in {home, *(x for x, r in regions.items() if (r or {}).get("relation"))}
            if loc and country_of(c, loc) == loc}


def story_owed(c: Campaign, item: dict) -> list[str]:
    """Os países com história com o PC que noticiam o fato dele nascido fora deles: o dado diz se a notícia chega (a faixa), e a
    história diz quantos se importam (rules/social.json#fame.by_story)."""
    rule = c.universe.rules("social")["fame"].get("by_story") or {}
    reach, pc = item.get("reach") or {}, c.meta.get("player_character")
    bands = [b["id"] for b in public_rule(c).get("bands") or []]
    if not rule or item.get("retracted") or item.get("as") or pc not in [*(item.get("about") or []), reach.get("poster")] \
            or reach.get("band") not in bands[bands.index(rule["from_band"]):]:
        return []
    return sorted(x for x in story_countries(c) if x != country_of(c, reach.get("origin")))


def story_standing(c: Campaign, loc: str) -> str:
    """Como o país vê o PC, do estado, para o Mestre decidir pela história."""
    rec = (c.load("world/fame.json", {}).get("regions") or {}).get(loc) or {}
    seen = f"«{rec['relation']}»" if rec.get("relation") else "sem relation gravada"
    return f"{(c.location(loc) or {}).get('name', loc)}: {seen}, renome {rec.get('renome', 0)}, reputação {rec.get('reputacao', 50)}"


def homeland_line(c: Campaign) -> str | None:
    """🌍 o PC sem país de origem, ou a origem sem a relação: o jogador escolhe, uma vez (rules/social.json#fame.by_story.home)."""
    pc = c.meta.get("player_character")
    ch = c.character(pc or "")
    if not ch or not c.universe.rules("social")["fame"].get("by_story"):
        return None
    home = (ch.get("profile") or {}).get("home_country")
    if home and (story_countries(c).get(home) or {}).get("relation"):
        return None
    return (f"🌍 {'Como o país de origem vê o PC' if home else 'O país de origem do PC'} não está no estado: pergunte ao jogador, uma vez (de "
            f"que país ele é e como o veem lá: amado, desconhecido, malvisto ou outro), e grave profile.home_country ({pc}) e "
            f"world/fame.json regions.<país>: {{renome, reputacao, epithets, relation}}, reason 'origem:<a resposta>' "
            f"(rules/social.json#fame.by_story)")


def press_channels(c: Campaign, countries) -> dict:
    """Os canais fixos (press.channels) e os de cada país dado, do modelo press.national (leva 252, autor 01/12: o sistema, não
    o exemplo): todo país tem o noticiário nacional, visto de dentro, e a versão dele para fora; o id é <modelo>:<país>, e o
    nome é apresentação (press.national.names.<país>.<modelo>, ou o do modelo com o nome do país)."""
    press = c.universe.rules("social").get("press") or {}
    nat = press.get("national") or {}
    out = dict(press.get("channels") or {})
    for loc in sorted(x for x in countries if x):
        pais = (c.location(loc) or {}).get("name", loc)
        for key, tpl in (nat.get("channels") or {}).items():
            own = ((nat.get("names") or {}).get(loc) or {}).get(key)
            out[f"{key}:{loc}"] = {**tpl, "country": loc, "name": own or str(tpl.get("name", key)).replace("{pais}", pais)}
    return out


def media(c: Campaign) -> dict:
    """O que o PC vê agora na TV, no celular e no em alta (rules/social.json#press; leva 250, autor 01/12). O canal ``local`` é
    o do país onde ele está e passa o fato cuja faixa cobre o lugar dele; ``abroad`` passa o nacional do país do canal para
    quem está fora dele; ``world``, o global. O canal de país que fica sem pauta não aparece. O celular traz o do vínculo que
    canal nenhum passa."""
    press = c.universe.rules("social").get("press") or {}
    pc = c.meta.get("player_character")
    where = (c.character(pc) or {}).get("location")
    here = c.location_chain(where)
    bands = [b["id"] for b in public_rule(c).get("bands") or []]
    pos = lambda b: bands.index(b) if b in bands else -1  # noqa: E731
    day = lambda i: int((i.get("learned") or {}).get("day", 0) or 0)  # noqa: E731
    items = sorted((i for i in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", []) if not i.get("retracted")),
                   key=lambda i: (day(i), str(i.get("id"))), reverse=True)

    def viewable(ch: dict) -> bool:  # de Seul se vê a TV da Coreia e a versão para fora dos outros países
        if ch.get("scope") == "abroad":
            return ch.get("country") not in here
        return ch.get("scope") == "world" or not ch.get("country") or ch["country"] in here

    def airs(ch: dict, i: dict) -> bool:
        r = i.get("reach") or {}
        if pos(r.get("band")) < pos(ch.get("from_band")):
            return False
        if ch.get("scope") == "world" or (":" in ch["id"] and ch["country"] in story_owed(c, i)):  # o país noticia o PC dele
            return True
        if ch.get("scope") == "abroad":
            return ch.get("country") in c.location_chain(r.get("origin"))
        return (not ch.get("country") or ch["country"] in here) and reach_covers(c, r, where)
    every = press_channels(c, {country_of(c, where)} | set(story_countries(c))
                           | {country_of(c, (i.get("reach") or {}).get("origin")) for i in items})
    channels = {cid: [i for i in items if airs({**ch, "id": cid}, i)] for cid, ch in every.items() if viewable(ch)}
    channels = {cid: its for cid, its in channels.items() if its or ":" not in cid or every[cid].get("country") in here}
    shown = {i.get("id") for v in channels.values() for i in v}
    phone = [i for i in items if i.get("id") not in shown and tied(c, pc, (i.get("reach") or {}).get("poster"))]
    tr = press.get("trending") or {}
    seen = {i.get("id") for i in public_items(c, pc)}
    trending = sorted((i for i in items if i.get("id") in seen and pos((i.get("reach") or {}).get("band")) >= pos(tr.get("from_band"))
                       and day(i) >= c.today() - int(tr.get("days", 2))), key=lambda i: -pos((i.get("reach") or {}).get("band")))
    return {"where": where, "channels": channels, "names": {cid: every[cid].get("name", cid) for cid in channels}, "phone": phone,
            "trending": trending[:int(tr.get("top", 3))]}


def media_text(c: Campaign) -> str:
    """A grade para o narrador: cada canal com até 3 fatos, o mais novo primeiro (a tela em rules/narration.json)."""
    m = media(c)
    press = c.universe.rules("social").get("press") or {}
    likes = (c.universe.rules("narration").get("feed") or {}).get("numbers") or {}
    line = lambda i: f"{i.get('id')} «{str(i.get('belief'))[:90]}» ({(i.get('reach') or {}).get('band')}, dia {(i.get('learned') or {}).get('day')})"  # noqa: E731
    out = [f"📺 Mídia agora (o PC em {m['where']}; telas: rules/narration.json#tv.screen, #feed.screen, #trending.screen; a pauta é "
           f"só isto, nunca fato inventado):"]
    name = lambda cid: m["names"][cid]  # noqa: E731
    airs: dict = {}  # o fato uma vez, com os canais que o passam (até 3 por canal, o mais novo primeiro)
    for cid, its in m["channels"].items():
        for i in its[:3]:
            airs.setdefault(i.get("id"), (i, []))[1].append(name(cid))
    out += [f"   📺 {line(i)} — {'; '.join(chs)}" for i, chs in airs.values()]
    if empty := [name(cid) for cid, its in m["channels"].items() if not its]:
        out.append(f"   📺 sem pauta ({'; '.join(empty)}): reprise, esporte, novela, fundo sem fato; a notícia do mundo nasce no "
                   f"World (rules/social.json#press.world_news)")
    if m["phone"]:
        out.append("   📱 pelo vínculo (o celular): " + " · ".join(line(i) for i in m["phone"][:3]))
    for i in m["trending"]:
        band = (i.get("reach") or {}).get("band")
        lo, hi = (likes.get(band) or {}).get("curtidas") or ("?", "?")
        out.append(f"   📈 em alta: {line(i)} → ❤️ {lo}–{hi} curtidas na faixa (#feed.numbers); a hashtag é do assunto")
    return "\n".join(out)


def fame_arrivals(c: Campaign, rule: dict, ws: dict, start_abs: int, end_abs: int) -> list[str]:
    """A fama que atrai gente pelo fato público (rules/social.json#fame.draw.by_public): a cada ``every_days``, uma tirada para
    o mundo inteiro, numa região em que o PC tem renome e uma notícia dele chegou. O dado é da semente; quem vem nasce devido
    em agent_state/world.json. A tirada espera enquanto ``max_waiting`` pessoas ainda não foram recebidas."""
    from .domain import fame_records
    from .world import fame_draw_chance

    every, window, pc = int(rule["every_days"]), int(rule["by_public"]["window_days"]), c.meta.get("player_character")
    last, sched, out = ws.setdefault("fame_draw_last", {}), ws.setdefault("scheduled", []), []
    posts = [i for i in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", [])
             if not i.get("retracted") and (pc in (i.get("about") or []) or (i.get("reach") or {}).get("poster") == pc)]
    for day in range(int(last.setdefault("_public", start_abs)) + every, end_abs + 1, every):
        last["_public"] = day
        if sum(str(s.get("id", "")).startswith("FAMA_") and s.get("status") == "due" for s in sched) >= int(rule["by_public"]["max_waiting"]):
            continue
        near = []
        for name, region, rec in fame_records(c.load("world/fame.json", {"regions": {}})):
            heard = [i for i in posts if 0 <= day - int((i.get("learned") or {}).get("day", -99)) <= window and reach_covers(c, i.get("reach") or {}, region)]
            if name is None and heard and int(rec.get("renome", 0) or 0) >= int(rule["renome_from"]):
                near.append((int(last.get(region, -1)), -int(rec["renome"]), region, rec, heard[-1]))
        if not near:
            continue
        _, _, region, rec, post = min(near, key=lambda x: x[:3])
        rng, chance = seeded(c.meta.get("id"), "fama", day), fame_draw_chance(rule, int(rec["renome"]))
        last[region] = day
        roll, place = rng(100), (c.location(region) or {}).get("name") or region
        if roll > chance:
            out.append(f"📈 fama em {place}: ninguém veio desta vez (d100 = {roll}, chance {chance}%)")
            continue
        who = next(b["who"] for b in rule["by_public"]["who"] if int(rec.get("reputacao", 50) or 0) >= int(b["from"]))
        who = who[rng(len(who)) - 1]
        sched.append({"id": f"FAMA_{day}", "day": day, "status": "due", "reminder": True, "consequence_of": region,
                      "description": f"A fama trouxe alguém ({place}, d100 = {roll} em {chance}%): {who}, por causa de {post.get('id')}. "
                                     f"{rule['by_public']['how']}"})
        out.append(f"📈 fama em {place}: alguém veio (FAMA_{day}): {who}")
    return out


def check_crits(c: Campaign, turn: dict, rep: Report) -> None:
    """O sucesso crítico fora da luta deixa algo gravado (rules/checks.json#crit_effect; DEV-20261216-SL-79)."""
    rule = c.universe.rules("checks").get("crit_effect")
    if not rule or str((turn.get("intent") or {}).get("type") or "").startswith(("combat.", "meta.")):
        return
    told = json.dumps([turn.get(k) for k in ("state_changes", "facts", "events", "knowledge_changes", "rumors")], ensure_ascii=False)
    cycle = {r for rec in turn.get("company_cycles") or [] for r in rec["rolls"].values()}  # o ciclo já paga o crítico
    for r in turn.get("rolls") or []:
        if r.get("degree") == "critical_success" and r.get("skill") and r.get("id") not in cycle \
                and not re.search(rf"critico:{r['id']}\b", told):
            rep.error("CRIT_NO_EFFECT", f"{r['id']} ({r.get('actor')}, {r.get('purpose') or r['skill']}) foi crítico e nada ficou: {rule['how'].replace('<r>', r['id'])}")


def daily_post_line(c: Campaign) -> str | None:
    """📱 o PC famoso em lugar público é filmado e postado sem o jogador pedir (rules/social.json#public_reach.daily_post;
    DEV-20261210-SL-70, autor 11/12): renome no piso numa região da cadeia do lugar e nenhum item do dia sobre ele no _public."""
    from .domain import fame_records

    rule = public_rule(c).get("daily_post") or {}
    pc = c.meta.get("player_character")
    where = (c.character(pc) or {}).get("location")
    if not rule or not where or (c.location(where) or {}).get("kind") in (rule.get("private_kinds") or []):
        return None
    chain = set(c.location_chain(where))
    renome = max([int((r or {}).get("renome", 0) or 0) for name, loc, r in fame_records(c.load("world/fame.json", {}) or {})
                  if name is None and loc in chain] or [0])
    if renome < int(rule.get("from_renome", 0)):
        return None
    today = c.today()
    if any((i.get("learned") or {}).get("day") == today and (pc in (i.get("about") or []) or (i.get("reach") or {}).get("poster") == pc)
           for i in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", []) if not i.get("retracted")):
        return None
    return (f"📱 Quem filma posta (rules/social.json#public_reach.daily_post): {pc} em público ({where}) com renome {renome}, e nada "
            f"dele no _public hoje. A 1ª cena pública do dia gera o post de quem o filmou: engine reach {c.root.name} --poster {pc} --rank "
            f"<o rank do que ele fez; sem feito, E> --origin {where} --turn <T>, o item ao _public e a fama pela faixa, com o 📱 e o 📈 na página")


ASKED = re.compile(r"entrevista:([\w:]+):(K\d{4,})")


def interview_due(c: Campaign) -> list[dict]:
    """O feito do PC (about, quem posta ou o 'as' de um nome dele: o grupo) que chegou à faixa de um canal com entrevista e
    o convite ainda não saiu: o oráculo com --why 'entrevista:<canal>:<K…>' responde se ele chega (fato do mundo, como a tirada de fama), com a faixa
    da escala do oráculo pela faixa do fato (rules/social.json#interview.likelihood_by_band; leva 251, autor 01/12). O canal
    sabe do que aconteceu no país dele (local), do nacional do país dele (abroad) ou do global (world); todo país tem os seus
    (press.national)."""
    from .domain import pc_names

    by_band = (c.universe.rules("social").get("interview") or {}).get("likelihood_by_band") or {}
    if not by_band:
        return []
    pc, names = c.meta.get("player_character"), pc_names(c)
    bands = [b["id"] for b in public_rule(c).get("bands") or []]
    pos = lambda b: bands.index(b) if b in bands else -1  # noqa: E731
    asked = {m.groups() for rel in c.listdir("turns") if (t := c.load(rel)).get("status") == "applied"
             for o in t.get("oracle") or [] for m in ASKED.finditer(str(o.get("why") or ""))}
    out, abroad = [], {}
    for item in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", []):
        r = item.get("reach") or {}
        if item.get("retracted") or r.get("band") not in by_band or not (
                pc in [*(item.get("about") or []), r.get("poster")] or item.get("as") in names):
            continue
        place = c.location_chain(reach_anchor(c, r))
        owed = story_owed(c, item)
        every = press_channels(c, {country_of(c, r.get("origin")), *owed})
        done = (every.get(r.get("channel")) or {}).get("country")
        for cid, ch in every.items():
            scope = ch.get("scope")
            sees = pos(r.get("band")) >= pos(ch.get("from_band")) and (
                scope == "world" or ch.get("country") in (c.location_chain(r.get("origin")) if scope == "abroad" else place)
                or (":" in cid and scope == "local" and ch.get("country") in owed))
            # o país que já entrevistou não convida de novo pela mesma entrevista (nem a versão dele para fora)
            if ch.get("interview") and sees and r.get("channel") != cid and not (done and ch.get("country") == done):
                due = [] if (cid, item.get("id")) in asked else [{
                            "channel": cid, "name": ch.get("name", cid), "item": item.get("id"), "band": r.get("band"),
                            "likelihood": by_band[r["band"]], "as": item.get("as"),
                            "standing": story_standing(c, ch.get("country") or c.location_chain(r.get("origin"))[-1])}]
                if ch.get("country") in owed:  # a redação de fora olha o PC pelo último fato, não um convite por fato antigo
                    abroad[cid] = due
                else:
                    out += due
    return out + [d for due in abroad.values() for d in due]


def interview_misuse(c: Campaign, likelihood: str, why: str | None) -> tuple[str, str] | None:
    """O convite sai da faixa do fato, e a história o move um degrau da escala do oráculo, com o motivo no --why
    (rules/social.json#interview.shift; autor 16/12)."""
    asked = ASKED.search(str(why or ""))
    rule = c.universe.rules("social").get("interview") or {}
    item = next((i for i in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", []) if asked and i.get("id") == asked[2]), None)
    base = (rule.get("likelihood_by_band") or {}).get(((item or {}).get("reach") or {}).get("band"))
    scale = R.oracle_rules(c.universe)["likelihoods"]
    if not rule.get("shift") or not base or likelihood not in scale:
        return None
    ladder = sorted(scale, key=scale.get)
    step = ladder.index(likelihood) - ladder.index(base)
    word = "sobe" if step > 0 else "desce"
    if step == 0 or (abs(step) == 1 and re.search(rf"\b{word}:(\s*\S+){{3}}", str(why))):
        return None
    return ("INTERVIEW_BAND", f"o convite de {asked[2]} sai de '{base}' (a faixa do fato); a história com o canal ou o país o move um degrau, "
                              f"com '{word}: <o motivo, do estado>' no --why (rules/social.json#interview.shift)")


def interview_line(d: dict) -> str:
    return (f"🎙️ {d['name']} tem {d['item']} ({d['band']}{', como ' + d['as'] if d.get('as') else ''}) e o convite ainda não saiu: "
            f"oracle --likelihood {d['likelihood']} --question 'chega ao PC um convite de entrevista do canal?' --why "
            f"'entrevista:{d['channel']}:{d['item']} …' ({d['standing']}; a história com o canal ou o país move um degrau, com 'sobe: <motivo>' ou "
            f"'desce: <motivo>' no --why; fato do mundo, como a tirada de fama; SIM = o convite pelo 📱 e o agendado, e o "
            f"que o produtor quer é papel NPC; rules/social.json#interview)")


def reach_band(c: Campaign, poster: str, rank: str, origin: str, *, turn: str | None = None, rng=None,
               channel: str | None = None) -> dict:
    """``reach``: a faixa do post pela fama de quem posta (o PC: o maior renome do nome verdadeiro numa região da cadeia da
    origem; o NPC: o público próprio, profile.public_band, ou o rank da ficha em npc_rank_path, pela npc_band_by_rank), o rank do fato e o dado (rules/social.json#public_reach). Rola pelo
    engine e anexa ao turno, que é obrigatório: o dado sem turno seria escolher o dado. Com ``channel`` (a entrevista, leva
    251), a base é a faixa do canal (press.channels.<id>.from_band) e o rank não desloca: o dado ainda viraliza."""
    from .checks import _engine_roll, attach_roll
    from .domain import fame_records

    rule = public_rule(c)
    if not rule:
        raise EngineError("PUBLIC_UNDECLARED", "este universo não tem alcance público (rules/social.json#public_reach)")
    if c.location(origin) is None:
        raise EngineError("REF", f"origem inexistente: {origin}")
    if not c.entity_exists(poster):
        raise EngineError("REF", f"quem posta não existe: {poster}")
    if not turn:
        raise EngineError("BAD_ARGS", "reach exige --turn (o dado vai ao turno)")
    bands = [b["id"] for b in rule["bands"]]
    chain = set(c.location_chain(origin))
    ch = press_channels(c, {country_of(c, origin)}).get(channel) if channel else None
    if channel and (ch is None or ch.get("from_band") not in bands):
        raise EngineError("REF", f"canal sem faixa: {channel} (rules/social.json#press.channels)")
    if ch:  # a entrevista: o público é o do canal
        renome, base, rank = None, bands.index(ch["from_band"]), ""
    elif poster == c.meta.get("player_character"):  # a fama do PC: o maior renome numa região da cadeia da origem
        renome = max([int((r or {}).get("renome", 0) or 0) for name, loc, r in fame_records(c.load("world/fame.json", {}) or {})
                      if name is None and loc in chain] or [0])  # o disfarce e o nome do grupo têm a conta deles (fame.names)
        base = sum(1 for step in rule["fame_steps"] if renome >= step) - 1
    else:  # o NPC posta pela fama do rank da ficha (npc_band_by_rank; quem não tem rank, a linha 'default')
        renome = None
        table = rule.get("npc_band_by_rank") or {}
        nrank = c.character(poster) or {}
        for part in str(rule.get("npc_rank_path") or "").split("."):  # o campo da ficha com o rank público (dado do universo)
            nrank = nrank.get(part) if isinstance(nrank, dict) else None
        own = ((c.character(poster) or {}).get("profile") or {}).get("public_band")  # o streamer, o ídolo, o político
        band = own or table.get(nrank, table.get("default"))
        if band not in bands:
            raise EngineError("PUBLIC_NPC_BAND", f"{poster} (rank {nrank}) sem faixa em rules/social.json#public_reach "
                                                 f"(npc_band_by_rank.<rank> ou .default)")
        base = bands.index(band)
    shift = int((rule.get("rank_shift") or {}).get(rank, 0))
    rec = _engine_roll(c, rule["die"], f"alcance do post de {poster}", turn, poster, rng)
    rec.pop("_natural", None)
    dshift = int((rule.get("die_shift") or {}).get(str(rec["total"]), 0))
    idx = max(0, min(len(bands) - 1, base + shift + dshift))
    rec["reach"] = {"band": bands[idx], "poster": poster, "origin": origin, "rank": rank, "renome": renome,
                    **({"channel": channel} if ch else {})}
    if turn:
        attach_roll(c, turn, rec)
    basis = f"canal {ch.get('name', channel)}" if ch else "renome " + str(renome) if renome is not None else "público próprio" if own else "rank da ficha"
    line = (f"📣 alcance de {poster}: {bands[idx]} ({basis} → {bands[max(0, base)]}, fato {rank or '—'} {shift:+d}, "
            f"🎲 {rec['formula']} = {rec['total']} {dshift:+d})")
    return {"line": line, "roll": rec}


def check_public(c: Campaign, turn: dict, rep: Report) -> None:
    """apply: o item do portador público leva a faixa de uma rolagem de alcance do turno (reach: {roll, band})."""
    gone = superseded(turn)
    rolls = {r.get("id"): r for r in turn.get("rolls", []) or [] if r.get("id") not in gone}
    for i, kc in enumerate(turn.get("knowledge_changes", []) or []):
        if kc.get("holder") != PUBLIC or kc.get("retract"):
            if (kc.get("item") or {}).get("reach") is not None:
                rep.error("SCHEMA", f"knowledge_changes[{i}]: reach só no portador {PUBLIC} (rules/social.json#public_reach)")
            continue
        reach = (kc.get("item") or {}).get("reach") or {}
        if reach.get("cycle"):  # a manchete do ciclo: quem a confere é company.check_cycles
            continue
        roll = rolls.get(reach.get("roll"))
        if not roll or not roll.get("reach") or reach.get("band") not in (None, roll["reach"].get("band")):
            rep.error("PUBLIC_REACH", f"knowledge_changes[{i}]: o post vai ao portador público com a faixa do dado: "
                                      f"engine reach --turn, e reach: {{\"roll\": \"r<n>\", \"band\": <a da rolagem>}} "
                                      f"(rules/social.json#public_reach)")
            continue
        (kc.setdefault("item", {}))["reach"] = {**roll["reach"], "roll": reach["roll"]}
        name = (kc.get("item") or {}).get("as")
        if name is not None:  # a conta da fama é de um nome do PC (fame.names): o grupo, o disfarce (leva 251)
            from .domain import pc_names, pc_true_names

            if name not in pc_names(c) | pc_true_names(c):
                rep.error("PUBLIC_AS", f"knowledge_changes[{i}]: as '{name}' não é nome do PC (engine domain.pc_names): "
                                       f"a fama do post vai à conta desse nome (rules/social.json#interview.on_air)")


# ---------------------------------------------------------------- T-023: segunda carteira
def currencies(c: Campaign) -> dict:
    return (c.universe.rules("economy").get("extra_currencies") or {})


def check_money(c: Campaign, ch: dict, rep: Report, where: str) -> None:
    extra = currencies(c)
    for key, value in (ch.get("money") or {}).items():
        if key == "copper":
            continue
        if key not in extra:
            rep.error("MONEY_KEY", f"money.{key}: carteira que o universo não declara (rules/economy.json#extra_currencies"
                                   f"{': ' + ', '.join(extra) if extra else ', nenhuma'})", where)
        elif not isinstance(value, int):
            rep.error("SCHEMA", f"money.{key} deve ser inteiro ({extra[key].get('label', key)})", where)
        elif value < 0:
            rep.error("MONEY_NEGATIVE", f"{extra[key].get('label', key)} negativo", where)


# ---------------------------------------------------------------- T-024: nível, pontos e teto
def check_levels(c: Campaign, ch: dict, rep: Report, where: str) -> None:
    u = c.universe
    stats = ch.get("stats") or {}
    attrs = stats.get("attributes") or {}
    ceiling = u.rules("attributes").get("ceiling") or {}
    levels = u.rules("progression").get("levels") or {}
    if "level" in stats and not levels:
        rep.error("LEVEL_UNDECLARED", "stats.level num universo sem nível (rules/progression.json#levels)", where)
    if levels and "level" in stats:
        base = stats.get("attributes_base") or {}
        pts = stats.get("points") or {}
        if not isinstance(stats["level"], int) or stats["level"] < 1 or set(base) != set(attrs) \
                or not isinstance(pts.get("unspent"), int) or not isinstance(pts.get("extra", 0), int):
            rep.error("SCHEMA", "o nível pede stats.level ≥ 1, stats.attributes_base com os mesmos atributos e "
                                "stats.points.{unspent, extra} inteiros (rules/progression.json#levels)", where)
        else:
            spent = sum(int(attrs[a]) - int(base[a]) for a in attrs)
            earned = int(levels["points_per_level"]) * (stats["level"] - 1) + int(pts.get("extra", 0))
            if spent + pts["unspent"] != earned or pts["unspent"] < 0:
                rep.error("LEVEL_POINTS", f"pontos não fecham: gastos {spent} + livres {pts['unspent']} ≠ "
                                          f"{levels['points_per_level']} × (nível {stats['level']} − 1) + extra {pts.get('extra', 0)} "
                                          f"(rules/progression.json#levels; o ponto de fora do nível entra em points.extra com o porquê)", where)
            xp_table = levels.get("xp")
            if xp_table and isinstance(stats.get("xp"), int):
                due = sum(1 for need in xp_table if stats["xp"] >= need)
                if stats["level"] != due:
                    rep.error("LEVEL_XP", f"nível {stats['level']} com xp {stats['xp']}: a tabela dá {due} "
                                          f"(rules/progression.json#levels.xp)", where)
    if ceiling:
        exc = stats.get("ceiling") or {}
        leveled = bool("level" in stats and levels and ch.get("kind") == "pc")  # acima do teto humano só o PC com nível
        # a tropa e a sombra do Jogador são extensão dele (rules/system.json#shadows.ranks.note): o teto é o do dono, não o humano;
        # a ficha que o engine tropa chamar criava acima de 30 e recusava (achado DEV-20261203-SL-42)
        own = str(((ch.get("troop") if isinstance(ch.get("troop"), dict) else None) or
                   (ch.get("shadow") if isinstance(ch.get("shadow"), dict) else None) or {}).get("owner") or "")
        extension = bool(levels and own.startswith("pc_"))
        # acima do exception_max só a origem divina do PC (Naruto, o autor em 2026-12-27: 'acima de 30 seria para reencarnação divina')
        cfg = c.meta.get("config") or {}  # ou a alma divina, com qualquer origem e sem patrono (Naruto-02: 'Marca da alma')
        divine = ch.get("kind") == "pc" and (cfg.get("origin") in (ceiling.get("divine_origins") or []) or cfg.get("divine_soul") is True)
        top = int(ceiling["leveled_max"]) if leveled or extension else \
            int(exc["max"]) if divine and exc.get("why") and isinstance(exc.get("max"), int) else \
            min(int(exc.get("max", 0)), int(ceiling["exception_max"])) if exc.get("why") and exc.get("max") else int(ceiling["max"])
        tier = R.cells_tier(u, ch) if ch.get("kind") == "pc" else None  # a bênção das células é o porquê (origins.json#cells)
        top = max(top, int(tier["attr_max"])) if tier else top
        over = [f"{a} {v}" for a, v in attrs.items() if isinstance(v, int) and v > top]
        if leveled:  # o nível sobe o atributo; a base de quem nasce segue o teto humano
            over += [f"{a} base {v}" for a, v in (stats.get("attributes_base") or {}).items()
                     if isinstance(v, int) and v > int(ceiling["max"])]
        if over:
            rep.error("ATTRIBUTE_CEILING", f"{', '.join(over)} acima do teto {top} (rules/attributes.json#ceiling: "
                                           f"{ceiling.get('rule', '')})", where)
    system = u.optional_rules("system")
    player = bool(levels and "level" in stats and ch.get("kind") == "pc")
    pm = system.get("player_mana") or {}
    pool = stats.get("mana") or {}
    base_attr = (stats.get("attributes_base") or {}).get(pm.get("attribute"))
    if pm and player and isinstance(base_attr, int) and isinstance(pool.get("max"), int):  # leva 264, autor 01/12
        cat = (u.rules("magic").get("mana_categories") or {}).get(pool.get("category"))
        # shortcut: o INT cru da ficha, sem o +INT de item; se o autor quiser o item no recurso, somar R.effective_attribute aqui
        due = int(cat) + int(pm["per_point"]) * (int(attrs.get(pm["attribute"], base_attr)) - base_attr) if isinstance(cat, int) else None
        if due is not None and pool["max"] != due:
            rep.warn("MANA_INT_STALE", f"{u.resource['label']} máxima {pool['max']}, e a do Jogador é {due} ({pool.get('category')} "
                                       f"{cat} + {pm['per_point']} × {pm['attribute']} acima da base): op set stats.mana.max {due}, "
                                       f"reason sistema:{pm['attribute']} (rules/system.json#player_mana)", where)
    if player:
        from .rules import fold as R_fold  # local, como o glow up abaixo

        have = {R_fold(t.get("name") or "") for t in (ch.get("abilities") or {}).get("techniques", []) or [] if isinstance(t, dict)}
        for sk in system.get("starting_skills", {}).get("skills", []) or []:
            if R_fold(sk["name"]) not in have:
                rep.warn("PLAYER_SKILL_MISSING", f"o Jogador começa com '{sk['name']}' ({sk['effect']}): op append "
                                                 f"abilities.techniques {json.dumps(sk['technique'], ensure_ascii=False)} "
                                                 f"(rules/system.json#starting_skills)", where)
        active = [t.get("name") for t in ch.get("titles") or [] if isinstance(t, dict) and t.get("active")]
        if len(active) > 1:
            rep.warn("TITLES_ACTIVE", f"títulos ativos: {', '.join(map(str, active))}; vale um por vez, os outros ficam "
                                      f"guardados (op set titles[...].active false; rules/system.json#titles)", where)
    glow = system.get("glow_up") or {}
    if glow and levels and "level" in stats and ch.get("kind") == "pc":  # o glow up do Jogador (leva 245; duas vias, leva 269)
        names = [b["category"] for b in u.rules("attributes")["scale_bands"]]
        prof = ch.get("profile") or {}
        for via, track in glow["tracks"].items():  # corpo (FOR/VIT/AGI) e rosto (CAR): cada via sobe sozinha
            idx, attr = max(((R.band_index(u, R.effective_attribute(u, ch, a)[0]), a) for a in track["attributes"] if a in attrs),
                            default=(0, None))
            written = prof.get(track["band_field"])
            if attr and (names.index(written) if written in names else 0) < idx:  # sem faixa gravada: a de baixo
                size = glow_size(u, names[idx], via)
                rep.warn("APPEARANCE_STALE", f"{attr} leva o {via} a '{names[idx]}', e o profile.{track['band_field']} é "
                                             f"{repr(written) if written else 'não gravado'}: reescreva o profile.appearance com o "
                                             f"{via} INTEIRO da faixa nova, nunca um retoque ({size}) e grave profile.{track['band_field']} "
                                             f"= '{names[idx]}', reason glow:{names[idx]}:{attr}; quem o conhecia antes estranha na "
                                             f"primeira cena com ele (rules/system.json#glow_up)", where)
    secret = system.get("secret") or {}
    patron = (c.meta.get("config") or {}).get("patron")
    pid = patron.get("id") if isinstance(patron, dict) else None
    if secret and pid and ch.get("id") == c.meta.get("player_character"):  # DEV-20261202-SL-29: a janela é só do Jogador
        sp = (c.character(pid) or {}).get("profile") or {}
        miss = [w for w in secret["aliases"] if w not in (sp.get("aliases") or [])]
        if ch["id"] not in (sp.get("visible_to") or []) or miss:
            rep.warn("SYSTEM_SECRET_OPEN", f"o Sistema ({pid}) não está fechado no Jogador: op set "
                                           f"entities/characters/{pid} profile.visible_to [\"{ch['id']}\"] e profile.aliases "
                                           f"{json.dumps(sorted(set(sp.get('aliases') or []) | set(secret['aliases'])), ensure_ascii=False)}; "
                                           f"aí o evento que cita a janela com outra testemunha pede o --public (GIFT_VOICE_LEAK; "
                                           f"rules/system.json#secret)", where)


def glow_size(u, category: str, via: str) -> str:
    """O tamanho da mudança da faixa na via (rules/system.json#glow_up.by_band, leva 269), ou ''."""
    row = next((b for b in ((u.optional_rules("system").get("glow_up") or {}).get("by_band") or []) if b["band"] == category), {})
    return row.get(via, "")


# ---------------------------------------------------------------- T-027: crítico e rerrolagem
def _by_attr(c: Campaign, key: str, ch: dict | None, field: str):
    rule = c.universe.rules("checks").get(key) or {}
    if not rule or not ch or ch.get("kind") != "pc":
        return None, rule
    from . import rules as R

    if rule["attribute"] not in ((ch.get("stats") or {}).get("attributes") or {}):  # ficha sem o atributo: sorte nenhuma
        return None, rule
    value = R.effective_attribute(c.universe, ch, rule["attribute"])[0]
    hit = [b[field] for b in rule.get("bands") or [] if value >= int(b["min"])]
    return (hit[-1] if hit else None), rule


def crit_from(c: Campaign, ch: dict | None) -> int:
    """O natural a partir do qual o d20 do PC é crítico (20 sem a regra; nunca abaixo do ``floor``)."""
    got, rule = _by_attr(c, "critical_by_attribute", ch, "natural")
    return 20 if got is None else max(int(rule["floor"]), int(got))  # o teto do crítico é dado do universo, obrigatório


def pc_roll_purpose(c: Campaign, purpose: str) -> bool:
    """O dado que é do PC pela natureza (rules/checks.json#rerolls_by_attribute.pc_purposes, no SL o drop e a caixa do
    Sistema): o ``roll`` o grava com o PC de dono e a Sorte o rerrola (DEV-20261210-SL-67, klein T000198)."""
    words = (c.universe.rules("checks").get("rerolls_by_attribute") or {}).get("pc_purposes") or []
    return bool(purpose) and any(str(w).lower() in purpose.lower() for w in words)


def reroll_hint(c: Campaign, turn: str | None, rid: str | None) -> str:
    """A cota que sobra hoje, na saída do dado do PC: a Sorte alta não aparecia porque ninguém a oferecia (SL-67)."""
    from .apply import turn_rel

    pc = c.meta.get("player_character")
    per_day = rerolls_per_day(c, c.character(pc)) if pc else 0
    if not per_day:
        return ""
    rolls = (c.load(turn_rel(c, turn), {}) or {}).get("rolls") if turn else []
    left = per_day - rerolls_used(c, turn, rolls or [])
    if left <= 0:
        return f"🍀 a Sorte do PC: as {per_day} rerrolagens de hoje já foram usadas"
    how = f": engine reroll {c.meta.get('id')} --turn {turn} --roll {rid}" if turn and rid else ""
    return f"🍀 a Sorte do PC: {left} de {per_day} rerrolagens hoje; ofereça ao jogador se o dado não o serve{how}"


def rerolls_per_day(c: Campaign, ch: dict | None) -> int:
    got, _ = _by_attr(c, "rerolls_by_attribute", ch, "per_day")
    return int(got or 0)


def run_reroll(c: Campaign, turn: str, rid: str, rng=None, de: str | None = None) -> dict:
    """``reroll``: o PC rola de novo um dado dele no turno (a mesma fórmula, modo e CD); o primeiro fica no registro. Com
    ``de``, o dado de um turno aplicado, por /retcon do autor: vai no turno meta.retcon aberto como errata (reroll_from) e
    desconta a cota do dia em que o dado saiu (DEV-20261212-SL-77, autor 13/12)."""
    from . import rules as R
    from .apply import turn_rel
    from .checks import attach_roll

    data = c.load(turn_rel(c, turn))
    if data.get("status") != "proposed":  # antes da cota, que contava a de hoje e enganava (DEV-20261212-SL-76, klein T000198)
        raise EngineError("REROLL_APPLIED", f"{turn} já foi aplicado: a Sorte rerrola na hora, no turno aberto, e o dado de turno "
                                            f"aplicado é passado (AGENTS §4); mudá-lo só por /retcon aprovado pelo autor: num turno "
                                            f"meta.retcon aberto, engine reroll <c> --turn <o retcon> --de {turn} --roll {rid}")
    src, day = data, None
    if de:
        if not str((data.get("intent") or {}).get("type") or "").startswith("meta.retcon"):
            raise EngineError("REROLL_RETCON", f"--de {de}: a rerrolagem do passado vai num turno meta.retcon aberto, pelo /retcon do autor")
        src = c.load(turn_rel(c, de))
        if src.get("status") != "applied":
            raise EngineError("REROLL_RETCON", f"{de} não está aplicado: rerrole nele mesmo (--turn {de}, sem --de)")
        day = int((src.get("clock_before") or {}).get("absolute_day", -1))
    rolls = src.get("rolls") or []
    old = next((r for r in rolls if r.get("id") == rid), None)
    pc = c.meta.get("player_character")
    if old is None:
        raise EngineError("REF", f"rolagem inexistente no turno: {rid}")
    if (old.get("actor") or (pc if pc_roll_purpose(c, str(old.get("purpose") or "")) else None)) != pc or not old.get("formula"):
        raise EngineError("REROLL_NOT_PC", f"{rid} não é dado do PC (a sorte mexe só no que é dele)")
    if any(r.get("reroll_of") == rid and not r.get("reroll_from") for r in rolls) or (de and any(
            r.get("reroll_from") == de and r.get("reroll_of") == rid for rel in c.listdir("turns")
            if (t := c.load(rel, {})).get("status") in ("applied", "proposed") for r in t.get("rolls") or [])):
        raise EngineError("REROLL_TWICE", f"{rid} já foi rerrolada")
    if not (old.get("bet") or (old.get("dc") is not None and old.get("degree")) or pc_roll_purpose(c, str(old.get("purpose") or ""))) \
            or any(old.get(k) for k in REROLL_NEVER):
        raise EngineError("REROLL_KIND", f"{rid} não se rerrola: só o teste do PC com CD, a aposta e o dado de #rerolls_by_attribute.pc_purposes (nunca {', '.join(REROLL_NEVER)}: "
                                         f"o dado que já mexeu na ficha, no dano ou no que os outros sabem)")
    per_day, used = rerolls_per_day(c, c.character(pc)), rerolls_used(c, turn, data.get("rolls") or [], day)
    if used + 1 > per_day:  # antes do dado: o apply recusaria o turno inteiro depois
        raise EngineError("REROLL_LIMIT", f"rerrolagem {used + 1} do dia, e a cota é {per_day} (rules/checks.json#rerolls_by_attribute)")
    res = dice_mod.roll(old["formula"], mode=old.get("mode", "normal"), rng=rng)
    rec = {k: v for k, v in old.items() if k not in ("id", "log_id", "dice", "kept", "total", "margin", "degree", "band")}
    rec.update({"dice": res["dice"], "kept": res["kept"], "total": res["total"], "reroll_of": rid, "source": "engine", "actor": pc})
    if de:
        rec.update(reroll_from=de, day=day)
    if old.get("dc") is not None:
        rec["margin"] = res["total"] - int(old["dc"])
        rec["degree"] = R.degree(c.universe, res["total"], int(old["dc"]), res["natural"], int(old.get("crit_from", 20)))
    if old.get("bet"):
        rec["bet"] = bet_result(c, old["bet"]["game"], int(old["bet"]["stake"]), res["kept"])
    log = dice_mod.append_log(c.root, {"expr": old["formula"], "mode": rec.get("mode", "normal"), "dice": res["dice"], "kept": res["kept"],
                                       "modifier": rec.get("modifier", 0), "total": res["total"], "source": "engine",
                                       "purpose": f"rerrolagem de {(de + ' ') if de else ''}{rid}", "turn": turn, "actor": pc})
    rec["log_id"] = log["id"]
    attach_roll(c, turn, rec)
    line = f"🍀 rerrolagem de {(de + ' ') if de else ''}{rid}: {old['formula']} = {res['dice']} → {res['total']}" + (f" · {rec['degree']}" if rec.get("degree") else "")
    return {"line": line, "roll": rec}


REROLL_NEVER = ("death_save", "training", "initiative", "reach", "attack")


def rerolls_used(c: Campaign, turn_id: str | None, rolls: list, day: int | None = None) -> int:
    """As rerrolagens do dia (hoje, sem ``day``): as dos turnos aplicados e as deste turno; a do retcon conta no dia do dado
    (o campo day da errata)."""
    today = int(c.load("world/clock.json")["absolute_day"])
    day = today if day is None else day
    used = sum(1 for r in rolls or [] if r.get("reroll_of") and r.get("day", today) == day)
    for rel in c.listdir("turns"):
        t = c.load(rel, {})
        if t.get("status") == "applied" and t.get("turn") != turn_id:
            start = int((t.get("clock_before") or {}).get("absolute_day", -1))
            used += sum(1 for r in t.get("rolls", []) or [] if r.get("reroll_of") and r.get("day", start) == day)
    return used


def superseded(turn: dict) -> set[str]:
    return {r.get("reroll_of") for r in turn.get("rolls", []) or [] if r.get("reroll_of") and not r.get("reroll_from")}


def check_rerolls(c: Campaign, turn: dict, rep: Report) -> None:
    """apply: rerrolagem só do PC, só com a regra, e no máximo a cota do dia (contando os turnos do mesmo dia)."""
    mine = [r for r in turn.get("rolls", []) or [] if r.get("reroll_of")]
    if not mine:
        return
    pc_id = c.meta.get("player_character")
    per_day = rerolls_per_day(c, c.character(pc_id))
    used, today = {}, int(c.load("world/clock.json")["absolute_day"])
    for r in mine:
        d = r.get("day", today)
        used[d] = used.get(d, rerolls_used(c, turn.get("turn"), [], d)) + 1
        if r.get("actor") != pc_id or any(r.get(k) for k in REROLL_NEVER):
            rep.error("REROLL_NOT_PC", f"rerrolagem de {r.get('reroll_of')} de quem não é o PC")
        elif used[d] > per_day:
            rep.error("REROLL_LIMIT", f"rerrolagem {used[d]} do dia, e a cota é {per_day} (rules/checks.json#rerolls_by_attribute)")


# ---------------------------------------------------------------- T-033: jogo da casa
def bet_result(c: Campaign, game: str, stake: int, kept: int) -> dict:
    games = c.universe.rules("economy").get("house_games") or {}
    g = games.get(game)
    if not isinstance(g, dict):
        raise EngineError("BET_GAME", f"jogo fora da tabela: {game} ({', '.join(k for k, v in games.items() if isinstance(v, dict)) or 'nenhum'};"
                                      f" rules/economy.json#house_games)")
    win = kept <= int(g["win_pct"])
    return {"game": game, "stake": stake, "win": win, "net": int(stake * g["payout"]) if win else -stake}


def run_bet(c: Campaign, actor: str, game: str, stake: int, *, turn: str | None = None, rng=None) -> dict:
    """``bet``: a aposta contra a casa (d100 ≤ a chance da tabela); o dinheiro muda pela operação do turno com
    reason ``aposta:<r>`` e o valor líquido."""
    from .checks import _engine_roll, attach_roll

    if stake <= 0:
        raise EngineError("BAD_ARGS", "aposta precisa de valor positivo")
    ch = c.character(actor)
    if ch is None:
        raise EngineError("REF", f"inexistente: {actor}")
    if int((ch.get("money") or {}).get("copper", 0)) < stake:
        raise EngineError("BET_FUNDS", f"{actor} não tem {stake} {c.universe.money_label} para apostar")
    if not turn:
        raise EngineError("BAD_ARGS", "bet exige --turn (o dado vai ao turno)")
    bet_result(c, game, stake, 1)  # o jogo da tabela antes do dado: rolagem solta no log seria escolher o dado
    rec = _engine_roll(c, "1d100", f"aposta: {game}", turn, actor, rng)
    rec.pop("_natural", None)
    rec["bet"] = bet_result(c, game, stake, rec["kept"])
    g = c.universe.rules("economy")["house_games"][game]
    attach_roll(c, turn, rec)
    from .apply import turn_rel
    rid = (c.load(turn_rel(c, turn)).get("rolls") or [{}])[-1].get("id")
    b = rec["bet"]
    line = (f"🎰 {g.get('name', game)}: 🎲 1d100 = {rec['kept']} vs ≤ {g['win_pct']} → {'ganha' if b['win'] else 'perde'} "
            f"{abs(b['net'])} {c.universe.money_label}"
            + (f"\n   grave: op inc {actor} money.copper {b['net']} --reason aposta:{rid}" if rid else ""))
    return {"line": line, "roll": rec}


def check_bets(c: Campaign, turn: dict, rep: Report) -> None:
    """apply: a aposta que vale (a última, se rerrolada) paga ou cobra o líquido no dinheiro de quem apostou."""
    gone = superseded(turn)
    ops = turn.get("state_changes", []) or []
    for r in turn.get("rolls", []) or []:
        if not r.get("bet") or r.get("id") in gone:
            continue
        try:
            want = bet_result(c, r["bet"]["game"], int(r["bet"]["stake"]), int(r.get("kept", 0)))
        except EngineError as exc:
            rep.error(exc.code, f"rolls {r.get('id')}: {exc.message}")
            continue
        if want != r["bet"]:
            rep.error("BET_MATH", f"aposta {r.get('id')}: {r['bet']} ≠ {want} pela tabela (rules/economy.json#house_games)")
            continue
        rel = c.character_path(r.get("actor") or "")
        paid = [o for o in ops if o.get("file") == rel and o.get("path") == "money.copper" and o.get("op") == "inc"
                and str(o.get("reason") or "") == f"aposta:{r.get('id')}"]
        if len(paid) != 1 or paid[0].get("value") != want["net"]:
            rep.error("BET_UNPAID", f"aposta {r.get('id')}: grave op inc {r.get('actor')} money.copper {want['net']} "
                                    f"--reason aposta:{r.get('id')} (uma vez)")
