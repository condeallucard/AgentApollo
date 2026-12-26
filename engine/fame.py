"""O degrau da fama e o marco (só o universo com rules/social.json#fame.marks; achado DEV-20261216-SL-88: fechar sozinho um
portal S pagava a mesma fama de um vídeo viral).

O marco é o feito que ninguém tinha feito: um por tipo na campanha. O comando grava a fama, o registro em
``world/fame.json#marks`` e as reações devidas; o apply refaz a conta e recusa o marco esquecido e a reação que não veio.
"""

from __future__ import annotations

import copy
import re

from . import firm
from .campaign import Campaign
from .errors import EngineError, Report

FAME = "world/fame.json"


def rules(c: Campaign) -> dict:
    return c.universe.rules("social")["fame"]


def step_of(c: Campaign, renome: int) -> dict | None:
    """O degrau do renome (rules/social.json#fame.steps), do maior para o menor."""
    return next((s for s in reversed(rules(c).get("steps") or []) if int(renome or 0) >= int(s["from"])), None)


def standing(c: Campaign, loc: str | None) -> tuple[dict | None, dict, str | None]:
    """(degrau, registro, região) do nome verdadeiro do PC no lugar: o maior renome da cadeia dele."""
    regions = (c.load(FAME, {}) or {}).get("regions") or {}
    here = [(int((regions[x] or {}).get("renome", 0) or 0), x) for x in c.location_chain(loc) if x in regions]
    if not here:
        return None, {}, None
    top, where = max(here)
    return step_of(c, top), regions[where], where


def turn_line(c: Campaign) -> str | None:
    """🌟 quem ele é onde está, para o Mestre saber o que o desconhecido já sabe. É fato do lugar, sem cota de cena (autor 17/12)."""
    pc = c.character(c.meta.get("player_character") or "") or {}
    step, rec, where = standing(c, pc.get("location"))
    if not step or not step.get("stranger"):
        return None
    return (f"🌟 {(c.location(where) or {}).get('name', where)}: {step['name']} (renome {rec.get('renome')}, reputação {rec.get('reputacao', 50)}). "
            f"{step['stranger']}. Fato do lugar, sem cota de abordagem (rules/social.json#fame.steps)")


def mark_ops(c: Campaign, rec: dict, earlier: list | tuple = ()) -> tuple[list[dict], list[str]]:
    """As operações e as linhas do marco ``{id, place, why, facts}``, sobre o estado anterior ao turno e os marcos que vêm
    antes dele no mesmo turno (``earlier``; DEV-20261226-SL-102: dois portais S no turno, o segundo apagava o primeiro)."""
    from .opt_in import country_of
    from .group import ECONOMY

    rule, data, moods = rules(c).get("marks") or {}, copy.deepcopy(c.load(FAME, {}) or {}), {}
    for i, prev in enumerate(earlier):
        for o in mark_ops(c, prev, earlier[:i])[0]:
            if o.get("file") == FAME and o["path"] == "marks":
                data["marks"] = o["value"]
            elif o.get("file") == FAME:
                data.setdefault("regions", {})[o["path"].removeprefix("regions.")] = o["value"]
            elif o.get("file") == ECONOMY:
                moods.update(o["value"].get("countries") or {} if o["op"] == "create" else {o["path"].removeprefix("countries."): o["value"]})
    kind, place = (rule.get("kinds") or {}).get(rec.get("id")), rec.get("place")
    if not kind:
        raise EngineError("MARK", f"marco: {' · '.join(f'{k} ({v})' for k, v in (rule.get('kinds') or {}).items()) or 'este universo não tem'}")
    again = (rule.get("repeat") or {}).get(rec["id"])  # o que paga de novo, uma vez por lugar
    mid = f"{rec['id']}@{rec.get('place')}" if again else rec["id"]
    if mid in {m["id"] for m in data.get("marks") or []}:
        raise EngineError("MARK_TWICE", f"{rec['id']}: o marco já foi pago; o feito repetido paga como notícia (rules/social.json#fame.gain.by_band)")
    country = country_of(c, place)
    if not country or not c.exists(FAME):
        raise EngineError("MARK", f"--onde {place}: o lugar do feito, num país registrado, e {FAME} já criado")
    if len(str(rec.get("why") or "").split()) < 5:
        raise EngineError("MARK", "--porque \"<o que o mundo viu, e por que ninguém tinha feito>\", numa frase")
    why = f"marco:{rec['id']} {rec['why']}" + (f" ({', '.join(rec['facts'])})" if rec.get("facts") else "")
    world, regions, ops, lines = rule["where"], data.get("regions") or {}, [], []
    for loc, gain in ((world, int((again or rule)["renome"])), (country, int(again["renome"]) if again else 100)):
        old = copy.deepcopy(regions.get(loc) or {"renome": 0, "reputacao": 50, "epithets": []})
        new = {**old, "renome": min(100, int(old.get("renome", 0) or 0) + gain)}
        if new["renome"] != int(old.get("renome", 0) or 0):
            ops.append({"by": "gm", "op": "set", "file": FAME, "path": f"regions.{loc}", "value": new, "reason": why})
            lines.append(f"📈 {(c.location(loc) or {}).get('name', loc)} · renome {old.get('renome', 0)} → {new['renome']}: <o que o mundo ouviu, numa frase>")
    today = c.today()
    ops.append({"by": "gm", "op": "set", "file": FAME, "path": "marks", "reason": why,
                "value": [*(data.get("marks") or []), {"id": mid, "day": today, "where": place, "what": rec["why"]}]})
    echoes = int((again or rule)["echoes"])
    for i in range(1, echoes + 1):
        ops.append({"by": "gm", "op": "append", "file": "agent_state/world.json", "path": "scheduled", "reason": why, "value": {
            "id": f"MARCO_{mid}_{i}", "day": today + i - 1, "status": "due", "reminder": True, "consequence_of": mid,
            "description": f"O marco «{kind}» mexeu com o mundo, reação {i} de {echoes}: {rule['echo_how']}"}})
    if c.universe.optional_rules("company").get("firm"):  # o feito que o mundo viu levanta o país (autor 2026-12-17)
        mood = firm.lift(c, country, int(c.universe.rules("company")["firm"]["economy"]["mark"]), f"marco {rec['id']}",
                         now=(moods.get(country) or {}).get("mood"))
        ops.append(firm.lift_op(c, country, mood, why) if not (moods and not c.exists(ECONOMY)) else
                   {"by": "gm", "op": "set", "file": ECONOMY, "path": f"countries.{country}", "value": mood, "reason": why})
        lines.append(f"🌐 a economia de {(c.location(country) or {}).get('name', country)}: {mood['mood']} por causa do feito")
    lines.append(f"🏆 marco gravado: {kind}; {echoes} reações devidas (MARCO_{mid}_1…), cada uma de um país")
    return ops, lines


def run_mark(c: Campaign, mid: str, place: str | None, why: str | None, facts: str | None, turn: str) -> dict:
    """``engine fame <c> --marco <id> --onde <loc> --porque "…" --turn T``."""
    from .apply_base import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se grava marco em turno proposto ({turn})")
    rec = {"id": mid, "place": place, "why": why, **({"facts": re.findall(r"K\d{4,}", facts)} if facts else {})}
    ops, lines = mark_ops(c, rec, data.get("fame_marks") or [])  # o mesmo marco no mesmo lugar recusa ali (MARK_TWICE)
    data.setdefault("fame_marks", []).append(rec)
    data.setdefault("state_changes", []).extend(ops)
    c.write_now(rel, data)
    return {"mark": rec, "lines": lines}


def check(c: Campaign, turn: dict, rep: Report) -> None:
    """apply, antes das operações: a conta do marco, o feito sem precedente que fechou sem marco e a reação que não veio."""
    rule = rules(c).get("marks")
    if not rule:
        return
    ops, want = turn.get("state_changes") or [], []
    for i, rec in enumerate(turn.get("fame_marks") or []):
        try:
            want += mark_ops(c, rec, (turn.get("fame_marks") or [])[:i])[0]
        except (EngineError, KeyError, TypeError) as exc:
            rep.error("MARK", f"{rec}: {getattr(exc, 'message', exc)}")

    def key(o):
        return str([o.get(k) for k in ("op", "file", "path", "value", "reason")])
    have = [o for o in ops if str(o.get("reason") or "").startswith("marco:") or (o.get("file") == FAME and str(o.get("path")).startswith("marks"))]
    if sorted(map(key, have)) != sorted(map(key, want)):
        rep.error("MARK", "o marco só sai do engine fame --marco, sem mudança à mão")
    paid = [*((c.load(FAME, {}) or {}).get("marks") or []), *(turn.get("fame_marks") or [])]
    done = {m.get("where") or m.get("place") for m in paid}
    closed = rule["closed_portal"]
    for o in ops:
        loc = c.location(str(o.get("file") or "").removeprefix("world/locations/").removesuffix(".json")) or {}
        if o.get("path") == "closed" and o.get("value") is True and loc.get("kind") == "portal" and not loc.get("instant") \
                and loc.get("rank_real") == closed["rank"] and loc["id"] not in done and "sem_marco:" not in str(o.get("reason")):
            rep.error("MARK_MISSING", f"{loc['id']}: portal {closed['rank']} fechado sem o marco. {closed['how']}")
    if str((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.", "combat.")):
        return
    met = {str(x) for part in ("events", "npc_decisions") for e in turn.get(part) or [] if isinstance(e, dict)
           for x in ([e.get("fulfills")] if isinstance(e.get("fulfills"), str) else e.get("fulfills") or [])}
    late = [s for s in (c.load("agent_state/world.json", {}) or {}).get("scheduled") or [] if str(s.get("id")).startswith("MARCO_")
            and s.get("status") == "due" and s["id"] not in met and c.today() - int(s["day"]) >= int(rule["grace_days"])]
    if late:
        rep.error("MARK_ECHO", f"{late[0]['id']}: {late[0]['description']} (evento ou decisão com --fulfills {late[0]['id']})")
