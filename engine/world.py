"""Tick determinístico do mundo.

Avança relógios de facção e de fios pela cadência, dispara eventos agendados,
entrega rumores às regiões e LISTA (sem decidir) o que pede decisão do agente:
NPCs com iniciativa vencida, relógios cheios, prazos de quest, troca de
estação. O significado ficcional dessas pendências é do agente (papéis World
e NPC), nunca do engine.
"""

from __future__ import annotations

from .calendar import year_text

import copy
import math
import functools
import hashlib
import json
import re

from . import calendar as cal_mod
from . import civic, coalition, opt_in
from . import rules as R
from .campaign import Campaign
from .domain import fame_records
from .errors import EngineError
from .knowledge import own_items
from .ops import apply_op
from .sm_rules import _ids, rewards_paid

SETTLEMENT_KINDS = {"edificio", "distrito", "cidade", "vila", "porto", "fortaleza", "masmorra", "estrada", "passo"}
CITY_KINDS = {"cidade", "vila", "porto", "fortaleza"}
REGION_KINDS = {"regiao", "floresta", "lago", "montanha", "cordilheira", "ilha", "ermo"}
REALM_KINDS = {"reino", "territorio"}
CONTINENT_KINDS = {"continente", "mar"}


def adult_venue(c: Campaign, lid: str | None) -> bool:
    """O local (ou um pai dele) é casa de adultos: adult_venue (docs/state_format.md; recado nº 19 do Designer)."""
    return any((c.location(x) or {}).get("adult_venue") for x in c.location_chain(lid))


RUMOR_TOWNS = SETTLEMENT_KINDS | {"aldeia"}


def _small_territory(c: Campaign, loc: dict, prop: dict) -> bool:
    """O feudo e o território com cadastro.area_km2 até o teto (rules/social.json#rumor_propagation.small_territory_km2)."""
    area = (loc.get("cadastro") or {}).get("area_km2") if isinstance(loc.get("cadastro"), dict) else None
    return loc.get("kind") == "feudo" or (loc.get("kind") == "territorio" and isinstance(area, (int, float))
                                          and area <= float(prop["small_territory_km2"]))


def rumor_reach(c: Campaign, origin: str, start_day: int, weight: str | None = None) -> list[dict]:
    """O alcance de um rumor pela cadeia de locais, pelos povoados do domínio pequeno e pelas rotas gravadas, com o prazo ÷
    o peso (rules/social.json#rumor_propagation; achado dante T000259: o Vale de 350 km² ouvia Freixo em 90 dias)."""
    prop = c.universe.rules("social")["rumor_propagation"]
    div = float((prop.get("weight") or {}).get(weight or "comum", 1))
    div *= float(R.world_pace(c.universe, c.meta.get("config"))["divide"])  # o ritmo do mundo (rules/calendar.json#world_pace)
    days: dict[str, float] = {}

    def at(lid: str, delay: float) -> None:
        days[lid] = min(days.get(lid, delay), delay)

    chain = c.location_chain(origin)
    for lid in chain:
        loc = c.location(lid) or {}
        kind = loc.get("kind", "")
        if kind in RUMOR_TOWNS:
            at(lid, prop["same_settlement_days"])
        elif _small_territory(c, loc, prop):
            at(lid, prop["small_territory_days"])
            for rel in c.listdir("world/locations"):
                sib = c.load(rel) or {}
                if sib.get("parent") == lid and sib.get("kind") in RUMOR_TOWNS and sib.get("id") not in chain:
                    at(sib["id"], prop["neighbor_settlement_days"])
        elif kind in REGION_KINDS:
            at(lid, prop["same_region_days"])
        elif kind in REALM_KINDS:
            at(lid, prop["other_region_days"])
        elif kind in CONTINENT_KINDS:
            at(lid, prop["other_continent_days"])
    towns = [x for x in chain if (c.location(x) or {}).get("kind") in RUMOR_TOWNS]
    locs = [c.load(rel) or {} for rel in c.listdir("world/locations")] if towns else []
    for town in towns:  # a estrada sai de cada povoado da cadeia
        for r in (c.location(town) or {}).get("routes") or []:
            if r.get("to") and r.get("days") is not None:
                at(r["to"], days[town] + float(r["days"]))
        for loc in locs:  # a rota gravada só no outro povoado vale nos dois sentidos, como no travel (achado dante T000263)
            for r in loc.get("routes") or []:
                if r.get("to") == town and loc.get("id") and r.get("days") is not None:
                    at(loc["id"], days[town] + float(r["days"]))
        for r in R.travel_routes(c.universe):
            if town in (r.get("from"), r.get("to")) and r.get("days") is not None:
                at(r["to"] if r.get("from") == town else r["from"], days[town] + float(r["days"]))
    return [{"to": lid, "day": int(start_day) + max(1, math.ceil(d / div))} for lid, d in days.items()]


def deliver_rumor(r: dict, day: int) -> tuple[list[dict], list[str]]:
    """Entrega o rumor (muda ``r``) aos lugares cujo dia de chegada já veio: o conhecimento regional e a linha do relatório.
    Na origem ele não chega, espalha-se (mesmo assentamento: um dia)."""
    knowledge, report = [], []
    delivered = r.setdefault("delivered", [])
    for reach in r.get("reach", []):
        if int(reach["day"]) <= day and reach["to"] not in delivered:
            delivered.append(reach["to"])
            knowledge.append({
                "holder": f"_region_{reach['to']}",
                "item": {"belief": r.get("statement"), "about": r.get("about", []), "source": "rumor", "via": r.get("id"),
                         "accurate": bool(r.get("accurate", False)), "confidence": "low"},
            })
            report.append(f"🗣️ rumor {r.get('id')} " + (f"espalhou-se em {reach['to']}, a origem" if reach["to"] == r.get("origin")
                                                         else f"chegou a {reach['to']}"))
    return knowledge, report


def anomaly_reaction_due(c: Campaign) -> list[str]:
    """Culto a pessoa viva ou renome alto: os reatores da anomalia agem até existir fio ativo com eles (L-ORG §3, §6)."""
    rule = c.universe.rules("social").get("fame", {}).get("anomaly_reaction") or {}
    cults = sorted(fid for fid, f in c.factions().items() if f.get("venerates"))
    hot = sorted(r + (f" ({name})" if name else "") for name, r, rec in fame_records(c.load("world/fame.json", {"regions": {}}))
                 if int(rec.get("renome", 0) or 0) >= int(rule.get("renome_threshold", 101)))
    if not rule or not (cults or hot):
        return []
    threads = [t for t in c.load("threads.json", {"threads": []}).get("threads", []) if t.get("status") == "active"]
    why = "; ".join(x for x in (f"culto: {', '.join(cults)}" if cults else "", f"renome alto: {', '.join(hot)}" if hot else "") if x)
    return [f"Reação à anomalia: {org} sem fio ativo ({why}) — Aceitação corteja e canoniza informalmente, Expulsão investiga "
            f"e isola, ao mesmo tempo (L-ORG §3, §6; registre o fio com '{org}' em related)"
            for org in rule.get("reactors", []) if not any(org in (t.get("related") or []) for t in threads)]


def fame_draw_chance(rule: dict, renome: int) -> int:
    """A chance exata da tirada de fama (renome × chance_per_renome, teto chance_cap): o oráculo --fame rola contra ela, sem
    arredondar para faixa (renome 98 caía em provavel 70%; a faixa mais alta do oráculo é 70)."""
    return min(int(rule.get("chance_cap", 90)), renome * int(rule.get("chance_per_renome", 2)))


def fame_draw_lookup(c: Campaign, key: str) -> tuple[int, int]:
    """(renome, chance) de '<região>' ou '<nome>@<região>', a chave que o FAME_DRAW imprime."""
    rule = (c.universe.rules("social").get("fame") or {}).get("draw") or {}
    for name, region, rec in fame_records(c.load("world/fame.json", {"regions": {}})):
        if (f"{name}@{region}" if name else region) == key:
            renome = int(rec.get("renome", 0) or 0)
            if renome < int(rule.get("renome_from", 20)):
                raise EngineError("ORACLE_FAME", f"{key}: renome {renome} abaixo de {rule.get('renome_from', 20)}, a fama não puxa ninguém")
            return renome, fame_draw_chance(rule, renome)
    raise EngineError("ORACLE_FAME", f"{key}: sem fama registrada (world/fame.json; a chave é a que o FAME_DRAW imprime)")


def fame_draw_due(c: Campaign, rumors: list[dict], ws: dict, start_abs: int, end_abs: int) -> list[str]:
    """A fama atrai gente (rules/social.json#fame.draw; recado nº 26 do Designer, decisão do autor de 2026-11-06): uma tirada
    por semana de jogo, por região com renome ≥ renome_from, só com rumor sobre o PC por esse nome entregue ali nos últimos
    npc_initiative.discovery_days dias. Muda ``ws`` (fame_draw_last, o dia da última semana contada: um salto não conta a
    mesma semana duas vezes; a primeira vez conta do começo do tick, sem semanas retroativas)."""
    social = c.universe.rules("social")
    rule = (social.get("fame") or {}).get("draw") or {}
    if not rule:
        return []
    if rule.get("by_public"):  # o universo com rede e TV: o tick tira sozinho (DEV-20261216-SL-79: 0 tiradas em 237 turnos da klein)
        from .opt_in import fame_arrivals

        return fame_arrivals(c, rule, ws, start_abs, end_abs)
    every, window = int(rule.get("every_days", 7)), int((social.get("npc_initiative") or {}).get("discovery_days", 30))
    pc, last, out = c.meta.get("player_character"), ws.setdefault("fame_draw_last", {}), []
    for name, region, rec in fame_records(c.load("world/fame.json", {"regions": {}})):
        renome = int(rec.get("renome", 0) or 0)
        if renome < int(rule.get("renome_from", 20)):
            continue
        key = f"{name}@{region}" if name else region
        marks = list(range(int(last.get(key, start_abs)) + every, end_abs + 1, every))
        last.setdefault(key, start_abs)
        if not marks:
            continue
        last[key] = marks[-1]
        fresh = {m: sorted(r["id"] for r in rumors if not r.get("retracted") and r.get("as") == name and pc in (r.get("about") or [])
                           and any(x.get("to") == region and m - window <= int(x.get("day", -1)) <= m for x in r.get("reach") or []))
                 for m in marks}
        weeks = [m for m in marks if fresh[m]]
        if not weeks:
            continue
        chance = fame_draw_chance(rule, renome)
        rep = int(rec.get("reputacao", 50) or 50)
        low = rule.get("low_reputation") or {}
        swap = (f"; reputação {rep}: o 1 vira {low.get('1')} e o 2, {low.get('2')}" if rep < int(low.get("below", 0)) else "")
        who = name or ((c.character(pc) or {}).get("profile") or {}).get("name") or pc
        ids = ", ".join(sorted({i for m in weeks for i in fresh[m]}))
        place = (c.location(region) or {}).get("name") or region
        out.append(f"FAME_DRAW {region}{f' (como {name})' if name else ''}: {len(weeks)} semana(s) com notícia nova ({ids}). "
                   f"Por semana: oracle --fame {key} --question \"alguém em {place} procura {who} pelo que ouviu?\" "
                   f"--why \"fame.draw: renome {renome} × {rule.get('chance_per_renome', 2)} = {chance}%\"; com SIM, "
                   f"roll 1d6 em rules/social.json#fame.draw.who{swap}. A linha cabe num rumor citado, senão a próxima; a pessoa "
                   f"nasce com ficha mínima, cita o R… que ouviu e decide por si; o renome não sobe com a visita")
    return out


def monopoly_reaction_due(c: Campaign) -> list[str]:
    """Domínio com banco: os vizinhos do mapa político notam e reagem (SM §30-A-2) até existir fio ativo ligando os dois."""
    powers = {p.get("id") for p in c.load("world/political_map.json", {"powers": []}).get("powers", [])}
    threads = [set(t.get("related") or []) for t in c.load("threads.json", {"threads": []}).get("threads", []) if t.get("status") == "active"]
    out = []
    for rel in c.listdir("world/domains"):
        d = c.load(rel)
        if d.get("banco") and not any(d.get("id") in rel_ and rel_ & powers for rel_ in threads):
            out.append(f"Monopólio da Fazenda em {d.get('id')}: vizinhos notam o banco (inveja, aliança, espionagem — roubar o segredo, "
                       f"sequestrar o ministro); registre o fio com o domínio e um poder do mapa político em related (SM §30-A-2)")
    return out


def attraction_reaction_due(c: Campaign) -> list[str]:
    """Campanha de atração: a reação do alvo é garantida (SM §30) — o tick lembra até existir fio com o alvo e o domínio."""
    threads = [set(t.get("related") or []) for t in c.load("threads.json", {"threads": []}).get("threads", []) if t.get("status") == "active"]
    out = []
    for rel in c.listdir("world/domains"):
        d = c.load(rel)
        for cid, camp in (d.get("campanhas_atracao") or {}).items():
            alvo = (camp or {}).get("alvo")
            if alvo and alvo != "sem_reino" and not any({d.get("id"), alvo} <= rel_ for rel_ in threads):
                out.append(f"Atração populacional {cid} ({d.get('id')}): {alvo} perde gente — 'traição', fronteira fechada, saída "
                           f"criminalizada; registre o fio com {alvo} e {d.get('id')} em related (SM §30)")
    return out


def bond_with_pc(c: Campaign, npc: str) -> int | None:
    """Vínculo registrado entre o NPC e o PC, pelo arquivo de qualquer um dos dois (o maior); None sem aresta."""
    pc = c.meta.get("player_character")
    bonds = [int(e.get("bond", 0) or 0) for src, dst in ((npc, pc), (pc, npc))
             for e in (c.load(f"relationships/{src}.json", {}) or {}).get("edges", []) or [] if e.get("to") == dst]
    return max(bonds) if bonds else None


def bond_reviewed(turn: dict, npc: str, pc: str) -> bool:
    """O turno revisa o vínculo do NPC com o PC: op na aresta dele para o PC que toca bond ou history (change 0 = fica),
    ou a aresta nova para o PC (rules/social.json#bond_review)."""
    for s in turn.get("state_changes") or []:
        if s.get("file") != f"relationships/{npc}.json":
            continue
        path = str(s.get("path") or "")
        if (f"to={pc}]" in path and re.search(r"\]\.(bond|history)\b", path)) or (
                path == "edges" and isinstance(s.get("value"), dict) and s["value"].get("to") == pc):
            return True
    return False


def bond_scenes(c: Campaign, npcs: set[str] | None = None) -> dict[str, dict]:
    """Por NPC com aresta para o PC: o vínculo, o turno da última revisão (op na aresta, ou o 'turn' da última linha de
    history) e as cenas com o PC desde ela; cena = (dia, lugar) de um turno de jogo em que ele estava na cena ou decidiu
    (rules/social.json#bond_review; achado dante T000225: 52 turnos sem revisão, só o /salvar lembrava)."""
    pc = c.meta.get("player_character")
    out: dict[str, dict] = {}
    for rel in c.listdir("relationships"):
        npc = c.load(rel).get("from") or rel.rsplit("/", 1)[-1][:-5]
        if npc == pc or (npcs is not None and npc not in npcs) or (c.character(npc) or {}).get("kind") != "npc":
            continue
        edge = next((e for e in c.load(rel).get("edges") or [] if e.get("to") == pc), None)
        if edge is None:
            continue
        lines = [str(h.get("turn") or "") for h in edge.get("history") or [] if isinstance(h, dict)]
        out[npc] = {"bond": edge.get("bond"), "since": max(lines) if any(lines) else None, "scenes": set()}
    if not out:
        return {}
    loc, present = None, []
    for rel in c.listdir("turns"):  # do mais velho ao mais novo: a cena (lugar e presentes) passa de um turno ao outro
        t = c.load(rel)
        if t.get("status") != "applied":
            continue
        scene = t.get("scene") or {}
        loc, present = scene.get("location", loc), scene.get("present", present) or []
        play = not ((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.", "time."))
        here = set(present) | {d.get("npc") for d in t.get("npc_decisions") or [] if not d.get("initiative")}
        day = (t.get("clock_after") or {}).get("absolute_day")
        for npc, b in out.items():
            if t.get("turn") == b["since"] or bond_reviewed(t, npc, pc):
                b["since"], b["scenes"] = t.get("turn"), set()
            elif play and npc in here and pc in present:
                b["scenes"].add((day, loc))
    return {npc: dict(b, scenes=len(b["scenes"])) for npc, b in out.items()}


def attitude_reviewed(turn: dict, npc: str, pc: str) -> bool:
    """O turno revê a atitude do NPC com o PC: linha em history da aresta dele para o PC com 'attitude'
    (rules/social.json#attitude_review)."""
    return any(s.get("file") == f"relationships/{npc}.json" and f"to={pc}]" in str(s.get("path") or "")
               and str(s.get("path")).endswith(".history") and isinstance(s.get("value"), dict) and "attitude" in s["value"]
               for s in turn.get("state_changes") or [])


def attitude_due(c: Campaign, skip: str | None = None) -> dict[str, dict]:
    """Quem teve contato com o PC na cena anterior dele e não teve a atitude revista depois (rules/social.json#attitude_review).
    Cena = (dia, lugar) de turno de jogo aplicado, como o bond_scenes; contato = decidir na cena com o PC pela stance ou sob
    check social do PC, ou reagir de fora ao que ele fez, sem ser por iniciativa (o recado que chega). A cena anterior fecha quando o PC está noutro dia ou lugar: a revisão vem no turno de
    jogo seguinte. Só NPC com aresta própria para o PC, fora o patrono. ``skip``: o turno que se aplica agora."""
    pc = c.meta.get("player_character")
    patron = ((c.meta.get("config") or {}).get("patron") or {}).get("id")
    moves = (c.universe.rules("social").get("attitude_review") or {}).get("check_moves") or {}
    loc, present, spans, contact, reviewed = None, [], [], {}, {}
    for rel in c.listdir("turns"):
        t = c.load(rel)
        if t.get("status") != "applied" or t.get("turn") == skip:
            continue
        scene = t.get("scene") or {}
        loc, present = scene.get("location", loc), scene.get("present", present) or []
        for s in t.get("state_changes") or []:
            npc = str(s.get("file") or "").rsplit("/", 1)[-1].removesuffix(".json")
            if str(s.get("file") or "").startswith("relationships/") and attitude_reviewed(t, npc, pc):
                reviewed[npc] = t["turn"]
        if ((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.", "time.")) or pc not in present:
            continue
        span = ((t.get("clock_after") or {}).get("absolute_day"), loc)
        if not spans or spans[-1] != span:
            spans.append(span)
        # contato: na cena, a decisão movida pela stance ou o check social do PC contra ela; de fora, a reação ao que ele fez
        # (o recado). Só decidir na sala não conta: na dante, 207 revisões em 166 turnos, 16 numa assembleia (leva 149)
        checked = {r.get("vs") for r in t.get("rolls") or [] if r.get("actor") == pc and r.get("skill") in moves}
        here = {d.get("npc") for d in t.get("npc_decisions") or []
                if (d.get("npc") in present and (d.get("stance") or d.get("npc") in checked))
                or (d.get("npc") not in present and not d.get("initiative"))}
        for npc in here - {pc, patron, None}:
            contact.setdefault(npc, []).append((span, t["turn"]))
    if len(spans) < 2:
        return {}
    prev, out = spans[-2], {}
    for npc, seen in contact.items():
        turns = [tid for span, tid in seen if span == prev]
        if not turns or reviewed.get(npc, "") > turns[-1] or (c.character(npc) or {}).get("kind") != "npc":
            continue
        edge = next((e for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges") or [] if e.get("to") == pc), None)
        if edge is not None:
            out[npc] = {"attitude": edge.get("attitude") or "neutral", "turns": turns, "since": reviewed.get(npc)}
    return out


def intimate_entry(value) -> bool:
    """Uma entrada válida de edges[to=<pc>].intimate: {turn, line} com a linha, ou {turn, fica: true}."""
    return isinstance(value, dict) and bool(str(value.get("line") or "").strip() or value.get("fica") is True)


def intimate_reviewed(turn: dict, npc: str, pc: str) -> bool:
    """O turno revê o íntimo da NPC com o PC: append de entrada válida em edges[to=<pc>].intimate, ou o set da lista
    (a primeira) terminando numa (rules/social.json#intimate_review)."""
    for s in turn.get("state_changes") or []:
        if s.get("file") != f"relationships/{npc}.json" or str(s.get("path") or "") != f"edges[to={pc}].intimate":
            continue
        value = s.get("value")
        if intimate_entry(value[-1] if isinstance(value, list) and value else value):
            return True
    return False


def intimate_due(c: Campaign, skip: str | None = None, now: tuple | None = None) -> dict[str, dict]:
    """Quem teve cena íntima com o PC na cena anterior dele sem a revisão depois: npc → {turns: turnos da cena,
    intimate/bond: True se ainda falta a linha íntima / a do vínculo} (rules/social.json#intimate_review). Cena = (dia,
    lugar) de turno de jogo aplicado, como no attitude_due; só NPC com aresta própria para o PC. ``skip``: o turno que se
    aplica agora; ``now``: o (dia, lugar) dele (lugar None = o mesmo), e a cena íntima que ele deixa já fecha nele."""
    pc = c.meta.get("player_character")
    rule = c.universe.rules("social").get("intimate_review") or {}
    flags = set(rule.get("flags") or [])
    if not rule or not flags:
        return {}
    loc, present, spans, close, reviewed, bonded = None, [], [], {}, {}, {}
    for rel in c.listdir("turns"):
        t = c.load(rel)
        if t.get("status") != "applied" or t.get("turn") == skip:
            continue
        scene = t.get("scene") or {}
        loc, present = scene.get("location", loc), scene.get("present", present) or []
        for s in t.get("state_changes") or []:
            npc = str(s.get("file") or "").rsplit("/", 1)[-1].removesuffix(".json")
            if str(s.get("file") or "").startswith("relationships/") and intimate_reviewed(t, npc, pc):
                reviewed[npc] = t["turn"]
            if str(s.get("file") or "").startswith("relationships/") and bond_reviewed(t, npc, pc):
                bonded[npc] = t["turn"]
        if ((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.", "time.")) or pc not in present:
            continue
        span = ((t.get("clock_after") or {}).get("absolute_day"), loc)
        if not spans or spans[-1] != span:
            spans.append(span)
        if set(t.get("content_flags") or []) & flags:
            intent = t.get("intent") or {}
            who = set(t.get("content_participants") or []) | set(intent.get("targets") or []) | {intent.get("actor")}
            for npc in who - {pc, None} if pc in who else ():
                close.setdefault(npc, []).append((span, t["turn"]))
    if now is not None and spans and spans[-1] != (now[0], now[1] or loc):  # o turno que se aplica sai da cena
        spans.append((now[0], now[1] or loc))
    if len(spans) < 2:
        return {}
    out = {}
    for npc, seen in close.items():
        last = min(reviewed.get(npc, ""), bonded.get(npc, ""))
        turns = [tid for span, tid in seen if span == spans[-2] and tid > last]  # só o que veio depois da revisão
        if not turns or (c.character(npc) or {}).get("kind") != "npc":
            continue
        if any(e.get("to") == pc for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges") or []):
            out[npc] = {"turns": turns, "intimate": reviewed.get(npc, "") < turns[-1], "bond": bonded.get(npc, "") < turns[-1]}
    return out


def attitude_checks(c: Campaign, npc: str, since: str | None, turn: dict | None = None, only: set | None = None) -> list[dict]:
    """Os checks sociais vencidos pelo PC contra o NPC depois da última revisão da atitude (ou, sem revisão ainda, só nos
    turnos ``only``: o contato da cena que fechou), contando o turno que se aplica (rules/social.json#attitude_review)."""
    pc, moves = c.meta.get("player_character"), (c.universe.rules("social").get("attitude_review") or {}).get("check_moves") or {}
    won = ("success", "critical_success", "auto_success")
    tid = (turn or {}).get("turn")
    turns = [t for t in (c.load(rel) for rel in c.listdir("turns")) if t.get("status") == "applied" and t.get("turn") != tid]
    turns += [turn] if turn else []
    keep = (lambda x: x in only) if only is not None else (lambda x: str(x or "") > str(since or ""))
    return [dict(r, turn=t.get("turn")) for t in turns if keep(t.get("turn")) for r in t.get("rolls") or []
            if r.get("actor") == pc and r.get("vs") == npc and r.get("skill") in moves and r.get("degree") in won]


def attitude_rose_since(c: Campaign, npc: str, since: str | None) -> bool:
    """A atitude do NPC com o PC subiu numa revisão depois do turno ``since`` (o do último dado do interesse)."""
    pc, order = c.meta.get("player_character"), list(c.universe.rules("social").get("attitudes") or [])
    edge = next((e for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges") or [] if e.get("to") == pc), None)
    return any(isinstance(h, dict) and str(h.get("turn") or "") > str(since or "") and h.get("attitude") in order
               and h.get("from") in order and order.index(h["attitude"]) > order.index(h["from"])
               for h in (edge or {}).get("history") or [])


def bond_label(c: Campaign, bond) -> str:
    """O nível com o nome (rules/social.json#bond_levels)."""
    name = (c.universe.rules("social").get("bond_levels") or {}).get(str(bond))
    return f"{bond} ({name})" if name else str(bond)


def bond_npcs(c: Campaign) -> set[str]:
    """NPCs de vínculo: vínculo com o PC ≥ rules/social.json#cast_rotation.bond_at_least."""
    pc = c.meta.get("player_character")
    least = int((c.universe.rules("social").get("cast_rotation") or {}).get("bond_at_least", 2))
    who = {(c.load(rel).get("from") or "") for rel in c.listdir("relationships")}
    who |= {e.get("to") for e in (c.load(f"relationships/{pc}.json", {}) or {}).get("edges", []) or []}
    return {n for n in who if n and n != pc and (bond_with_pc(c, n) or 0) >= least}


def live_plan(state: dict) -> dict:
    """O plano do NPC enquanto o objetivo dele está ativo: objetivo fechado leva o plano junto (o objetivo
    cumprido seguia com passos pendentes)."""
    plan = state.get("plan") if isinstance(state.get("plan"), dict) else {}  # legado em texto: o validate o recusa
    closed = any(isinstance(g, dict) and g.get("id") == plan.get("goal") and g.get("status", "active") != "active"
                 for g in state.get("goals") or [])
    return {} if closed else plan


def has_own_reason(state: dict) -> bool:
    """O NPC tem motivo ativo para agir: intenção, objetivo ativo ou plano (agent_state)."""
    goals = any(isinstance(g, dict) and g.get("status", "active") == "active" for g in state.get("goals") or [])
    return bool(state.get("intentions") or goals or live_plan(state))


def npc_wants(state: dict) -> tuple[list[str], str | None]:
    """O que o NPC quer (intenções; sem elas, o objetivo ativo) e o passo atual do plano: o 'active' ou o 1º 'pending'
    (docs/state_format.md)."""
    wants = list(state.get("intentions") or [])[:2] or [g.get("text") for g in state.get("goals") or [] if g.get("status") == "active"][:1]
    steps = live_plan(state).get("steps") or []
    step = next((s.get("text") for k in ("active", "pending") for s in steps if s.get("status") == k), None)
    return wants, step


def wants_review(c: Campaign, npc: str, state: dict, today: int) -> dict | None:
    """O que o NPC quer (objetivos ativos e intenções) sem conferência com a história há review_days dias ou nunca: cada
    objetivo com o dia em que moveu uma decisão por último (rules/social.json#npc_in_scene; decisão do autor, 2026-10-28)."""
    days = int((c.universe.rules("social").get("npc_in_scene") or {}).get("review_days") or 0)
    since = state.get("wants_checked")
    goals = [g for g in state.get("goals") or [] if isinstance(g, dict) and g.get("status", "active") == "active"]
    if not days or not (goals or state.get("intentions")) or (since is not None and today - int(since) < days):
        return None
    # a idade de cada objetivo é a última decisão dele que o citou em motive: a ordem velha aparece velha
    moved: dict[str, int] = {}
    for t in (c.load(rel) for rel in c.listdir("turns")):
        day = (t.get("clock_after") or {}).get("absolute_day")
        if t.get("status") == "applied" and day is not None:
            for d in t.get("npc_decisions") or []:
                if d.get("npc") == npc:
                    moved.update({str(m): int(day) for m in d.get("motive") or []})
                    moved["_last"] = int(day)
    return {"since": since, "goals": [(g.get("id"), g.get("text") or "", moved.get(str(g.get("id")))) for g in goals],
            "intentions": len(state.get("intentions") or []), "last": moved.get("_last")}


def review_line(review: dict, today: int) -> str:
    """A conferência pendente numa linha, com a idade de cada coisa que ele quer (o 🫂 e o NPC_WANTS_UNCHECKED)."""
    ago = lambda day: ("nunca" if day is None else "hoje" if today - day <= 0  # noqa: E731
                       else f"há {today - day} dia{'s' if today - day > 1 else ''}")
    parts = [f"{gid} {text[:70]}{'…' if len(text) > 70 else ''} (moveu decisão: {ago(day)})" for gid, text, day in review["goals"]]
    if review["intentions"]:
        parts.append(f"intenções da última decisão ({ago(review['last'])})")
    return f"conferido {ago(review['since'])}: " + "; ".join(parts)


def forgotten_offstage(c: Campaign) -> str | None:
    """Quem dá o passo fora de cena quando o mundo parou (rules/social.json#npc_initiative.offstage_after_turns): o NPC
    ausente da cena, com motivo próprio, que decidiu há mais tempo (decisão do autor, 2026-10-21: o esquecido, o que pega
    também o vilão que sumiu da tela). Patrono, morto e quem saiu do elenco ativo (out_of_cast) não; sem ninguém, None."""
    present = set(c.load("scene.json", {}).get("present", []))
    patron = (c.meta.get("config") or {}).get("patron")
    patron = patron.get("id") if isinstance(patron, dict) else None
    gone = out_of_cast(c)
    best = None
    for rel in c.listdir("agent_state"):
        if rel.endswith("/world.json"):
            continue
        st = c.load(rel)
        npc = st.get("npc")
        ch = c.character(npc) if npc else None
        if ch and ch.get("kind") == "npc" and ch.get("status") != "dead" and npc not in present and npc != patron \
                and npc not in gone and has_own_reason(st):
            key = ((st.get("last_decision") or {}).get("turn") or "", npc)
            best = min(best, key) if best else key
    return best[1] if best else None


def linked_npcs(c: Campaign, npc: str) -> dict[str, str | None]:
    """Quem o NPC tem ligado no estado: aresta de relação com outro NPC (None) ou a mesma facção (o id dela). Vivos."""
    pc = c.meta.get("player_character")
    out: dict[str, str | None] = {e["to"]: None for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges", []) or []
                                  if e.get("to") and e["to"] != pc}
    for fid, f in c.factions().items():
        if npc in (f.get("members") or []):
            for m in f["members"]:
                out.setdefault(m, fid)
    return {n: why for n, why in out.items() if n not in (npc, pc) and c.character(n) and c.character(n).get("status") != "dead"}


def name_owners(c: Campaign) -> dict[str, set[str]]:
    """Como o texto cita cada personagem: o primeiro nome sem título e o apelido inteiro sem o artigo → quem o tem."""
    hon = {w.lower() for w in c.universe.rules("narration").get("honorifics", {}).get("terms", [])}
    owners: dict[str, set[str]] = {}
    for cid, ch in c.characters().items():
        p = ch.get("profile") or {}
        given = [w for w in (p.get("name") or "").split() if w.lower() not in hon][:1]
        for k in set(given) | {re.sub(r"^(?:o|a|os|as)\s+", "", str(a).strip()) for a in p.get("aliases") or []}:
            if len(k) >= 3 and any(w[:1].isupper() and w.lower() not in hon for w in k.split()):
                owners.setdefault(k, set()).add(cid)
    return owners


def cited_in(owners: dict[str, set[str]], text: str, ids) -> set[str]:
    """Quem o texto cita pelo nome que só ele tem (name_owners) ou pelo id (``ids``)."""
    hit = {cid for w, who in owners.items() if len(who) == 1 and re.search(rf"\b{re.escape(w)}\b", text) for cid in who}
    return hit | {cid for cid in ids if cid in text}


def out_of_cast(c: Campaign) -> dict[str, int | None]:
    """Quem saiu do elenco ativo (rules/social.json#cast_rotation.drop_after_days; Demiurgus T-023, decisão do autor de
    2026-11-26): NPC vivo que o PC não puxa há N dias de jogo → os dias (None: nunca apareceu). Puxar = o nome na fala do
    jogador ou o id em intent.targets de turno de jogo, ou o nome na pergunta de um oráculo; o relógio começa na primeira
    aparição. Não saem: patrono, companheiro (em metade ou mais dos turnos de jogo da janela), vínculo com o PC em
    bond_at_least, quem teve cena íntima com ele, plano vivo, agenda que o tem como ator, fio against_pc e quem está na cena."""
    window = (c.universe.rules("social").get("cast_rotation") or {}).get("drop_after_days")
    if not window:
        return {}
    window, today, pc = int(window), c.today(), c.meta.get("player_character")
    npcs = {cid for cid, ch in c.characters().items() if ch.get("kind") == "npc" and ch.get("status") != "dead"}
    owners = name_owners(c)
    last: dict[str, int] = {}
    seen_in: dict[str, int] = {}
    play = 0
    for t in (c.load(rel) for rel in c.listdir("turns")):
        day = (t.get("clock_after") or {}).get("absolute_day")
        if t.get("status") != "applied" or day is None:
            continue
        day = int(day)
        appeared = set(t.get("mentions") or []) | set((t.get("scene") or {}).get("present") or []) \
            | {d.get("npc") for d in t.get("npc_decisions") or []} \
            | {str(o.get("file")).rsplit("/", 1)[-1].removesuffix(".json") for o in t.get("state_changes") or []
               if o.get("op") == "create" and str(o.get("file") or "").startswith("entities/characters/")}  # nasce no elenco
        pulled = cited_in(owners, " ".join(str(o.get("question") or "") for o in t.get("oracle") or []), npcs)
        if not ((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.")):
            pulled |= cited_in(owners, t.get("player_input") or "", npcs) | set((t.get("intent") or {}).get("targets") or [])
            if today - day < window:
                play += 1
                for n in appeared & npcs:
                    seen_in[n] = seen_in.get(n, 0) + 1
        for n in (appeared | pulled) & npcs:
            last.setdefault(n, day)  # a primeira aparição dá a partida
        for n in pulled & npcs:
            last[n] = max(last[n], day)
    patron = (c.meta.get("config") or {}).get("patron")
    keep = {patron.get("id")} if isinstance(patron, dict) else set()
    keep |= {n for n, k in seen_in.items() if 2 * k >= play}
    keep |= bond_npcs(c) | set(c.load("scene.json", {}).get("present") or [])
    keep |= {n for n in npcs if any(e.get("to") == pc and e.get("intimate")
                                    for e in (c.load(f"relationships/{n}.json", {}) or {}).get("edges") or [])}
    keep |= {n for n in npcs if live_plan(c.load(f"agent_state/{n}.json", {}))}
    keep |= {a for s in c.load("agent_state/world.json", {}).get("scheduled", []) or [] if s.get("status") in ("pending", "due")
             for a in (s.get("event") or {}).get("actors") or []}
    keep |= {a for t in c.load("threads.json", {}).get("threads", []) or [] if t.get("status", "active") == "active"
             and isinstance(t.get("against_pc"), list) for a in t["against_pc"]}
    gaps = {n: (today - last[n] if n in last else None) for n in sorted(npcs - keep)}
    return {n: g for n, g in gaps.items() if g is None or g >= window}


def unrecorded_ties(c: Campaign, npc: str) -> list[str]:
    """NPCs vivos que a ficha dele (fora o nome) ou o que ele quer (objetivos, plano, intenções) cita pelo id, pelo primeiro
    nome sem título ou por apelido inteiro que só um personagem tem, sem relação gravada dele com eles (decisão do autor,
    2026-10-22: klein 18 laços citados e 0 gravados, dante 7 e 1; o laço só no texto não chega ao contato nem à situação
    dramática). O apelido casa inteiro, sem o artigo: palavra solta dele é lugar ou outro dono («o Bispo de Ars» fazia
    todo «Ars» citar o bispo, 13 avisos falsos na don_asura T000151; «o criado do Gustav» tirava o Gustav de quem o cita).
    ponytail: casa por palavra; nome que é palavra comum ("Homem da lama") pode casar no começo de frase."""
    pc = c.meta.get("player_character")
    chars = c.characters()
    st = c.load(f"agent_state/{npc}.json", {})
    # a voz descreve, não cita laço: «Clara e cortante» não é a NPC Clara (don_asura T000014)
    text = json.dumps([{k: v for k, v in ((chars.get(npc) or {}).get("profile") or {}).items()
                        if k not in ("name", "aliases", "voice")},
                       st.get("goals"), st.get("plan"), st.get("intentions")], ensure_ascii=False)
    cited = cited_in(name_owners(c), text, chars)
    edges ={e.get("to") for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges", []) or []}
    return sorted(b for b in cited - edges - {npc, pc}
                  if chars[b].get("kind") == "npc" and chars[b].get("status") != "dead")


def seal_host(c: Campaign, npc: str) -> str | None:
    """Quem guarda o selado (rules/combat.json#conditions.selado: o inside, ou o portador dos sentidos); None se não está selado."""
    held = next((x for x in (c.character(npc) or {}).get("conditions") or [] if isinstance(x, dict) and x.get("id") == "selado"), None)
    return None if held is None else str(held.get("inside") or held.get("shares_senses_with") or held.get("source") or "o selo")


def motive_refs(c: Campaign, npc: str) -> set[str]:
    """O que vale como motivo citado (--motive) de uma iniciativa fora de cena: objetivo (G…), intenção (i1, i2…), 'plano',
    evento do ledger (E…), facção dele, NPC ligado e o PC se há vínculo; o K vai em --uses (rules/social.json#npc_initiative)."""
    st = c.load(f"agent_state/{npc}.json", {})
    refs = {g.get("id") for g in st.get("goals") or [] if isinstance(g, dict) and g.get("id")}
    refs |= {f"i{k}" for k in range(1, len(st.get("intentions") or []) + 1)} | ({"plano"} if live_plan(st) else set())
    linked = linked_npcs(c, npc)
    refs |= set(linked) | {f for f in linked.values() if f}
    pc = c.meta.get("player_character")
    prof = (c.character(npc) or {}).get("profile") or {}
    from .oracle import pc_minor

    wants = wants_pc(c.character(npc) or {}) and not pc_minor(c)
    refs |= {f"gatilho:{t['id']}" for t in prof.get("triggers") or [] if isinstance(t, dict) and t.get("estado") == "pendente"}
    toward = bond_with_pc(c, npc) is not None or st.get("stance_vs_pc") or wants  # recado nº 35 do Designer
    refs |= {seal_host(c, npc)} - {None}  # o selado age por dentro, pelo portador
    return refs | ({pc} if toward else set()) | ({"desejo"} if wants else set())  # o desejo dela é motivo (leva 133)


def scene_city(c: Campaign, near: str | None) -> str | None:
    """O assentamento da cadeia do lugar (a taverna fica em Ars): é ali que o 🌑 e o recap procuram quem carrega um tema."""
    return next((l for l in c.location_chain(near) if (c.location(l) or {}).get("kind") in CITY_KINDS), None)


def domain_places(d: dict) -> set[str]:
    """Os lugares de um domínio: a capital e os povoados do sentimento (o Vale do Freixo tem cinco; recado nº 37 B3)."""
    return ({d["capital"]} if d.get("capital") else set()) | set(d.get("sentimento") or {})


def domain_first_scene(c: Campaign, place: str | None) -> str | None:
    """A 📎 da primeira cena num domínio do PC (recado nº 37 B4; dante T000228: a servidão que o tratado do dia 21 já tinha
    perdoado custou um retcon). Primeira = nenhum turno de jogo anterior pôs a cena num lugar do domínio."""
    pc, chain = c.meta.get("player_character"), set(c.location_chain(place))
    for rel in c.listdir("world/domains"):
        d = c.load(rel)
        places = domain_places(d)
        if not chain & places or (c.faction(d.get("casa") or "") or {}).get("leader") != pc:
            continue
        if any(set(c.location_chain((t.get("scene") or {}).get("location"))) & places for t in scene_turns(c)):
            return None
        cal = c.universe.calendar()
        deals = []
        for t in d.get("tratados") or []:
            y, s, day = cal_mod.from_absolute(cal, int(t["dia"])) if isinstance(t.get("dia"), int) else (None, None, None)
            when = f"{year_text(cal, y)} {cal.get('season_labels', {}).get(s, s)} {day}" if y is not None else "sem data"
            deals.append(f"com {t.get('com')} ({when}): {t.get('termos')}")
        return (f"📎 Primeira cena em {d.get('nome') or rel} (domínio do PC). Pauta aberta: {'; '.join(d.get('problemas_abertos') or []) or '—'}. "
                f"Tratados: {' | '.join(deals) or 'nenhum'}. A primeira cena serve à fundação; o que um tratado resolveu vale desde "
                f"a data dele (o povo que não sabe é ironia, não a condição de volta)")
    return None


ORACLE_NO = re.compile(r"→\s*NÃO(?:\s*\([^)]*\))?\s*$")


def theme_holders(c: Campaign, rx: re.Pattern, near: str | None) -> list[tuple[bool, str]]:
    """Quem carrega um tema no estado: local (nome e estado), NPC (perfil e o que quer), facção (agenda) e fato do lugar, com o
    trecho que casou; (está na cidade da cena, rótulo), os da cidade primeiro."""
    city = scene_city(c, near)
    region = {city} if city else set(c.location_chain(near)[:2])
    found: list[tuple[bool, str]] = []

    def add(where: str | None, label: str, text: str) -> None:
        m = rx.search(text or "")
        if m:
            found.append((bool(region & set(c.location_chain(where))), f"{label} «…{theme_snippet(text, m)}…»"))

    for rel in c.listdir("world/locations"):
        loc = c.load(rel)
        add(loc.get("id"), f"{loc.get('name')} ({loc.get('id')})", f"{loc.get('name')}: {loc.get('state') or ''}")
    for cid, ch in c.characters().items():
        if ch.get("kind") == "npc" and ch.get("status") != "dead":
            st = c.load(f"agent_state/{cid}.json", {})
            said = [v for v in (ch.get("profile") or {}).values() if isinstance(v, str)] + list(st.get("intentions") or []) \
                + [g.get("text") or "" for g in st.get("goals") or [] if isinstance(g, dict)]
            add(ch.get("location"), f"{(ch.get('profile') or {}).get('name') or cid} ({cid})", " · ".join(said))
    for fid, f in c.factions().items():
        add(f.get("base"), f"{f.get('name')} ({fid})", f.get("agenda") or "")
    for f in c.load("world/facts.json", {"facts": []}).get("facts", []):  # o fato mora no lugar (ou com a pessoa) de que fala
        if f.get("retracted"):  # a chapa e o escrivão desfeitos de Freixo (dante F0105, F0106) voltavam ao 🌑 (recado nº 37 B1)
            continue
        if ORACLE_NO.search(f.get("statement") or ""):  # o NÃO do oráculo diz que não há: «a gangue no quarto? → NÃO» (don F0024)
            continue
        where = [a if c.location(a) else (c.character(a) or {}).get("location") for a in f.get("about") or []]
        add(next(filter(None, where), None), f"fato {f.get('id')}", f.get("statement") or "")
    return sorted(found, key=lambda x: not x[0])


def theme_snippet(text: str, m: re.Match) -> str:
    """O trecho de quem carrega o tema que o 🌑 mostra, em volta da palavra do pattern."""
    return text[max(0, m.start() - 50):m.end() + 40]


def theme_fact_echo(c: Campaign, rx: re.Pattern, text: str, run: int, letters: int) -> str | None:
    """O fato portador que a prosa parafraseia: `run` palavras seguidas de `letters` letras ou mais iguais às do trecho do
    fato que o 🌑 mostra (rules/narration.json#clean_world.note_echo; achado don_asura T000122)."""
    if run <= 0:
        return None
    grams = lambda s: (lambda w: {tuple(w[i:i + run]) for i in range(len(w) - run + 1)})(  # noqa: E731
        [w for w in re.findall(r"\w+", R.fold(s)) if len(w) >= letters])
    said = grams(text)
    for f in c.load("world/facts.json", {"facts": []}).get("facts", []):
        statement = f.get("statement") or ""
        m = rx.search(statement)
        if m and not f.get("retracted") and not ORACLE_NO.search(statement) and said & grams(theme_snippet(statement, m)):
            return f.get("id")
    return None


def theme_canon(c: Campaign, rx: re.Pattern, near: str | None) -> tuple[str, str, bool] | None:
    """O cânone do tema: (id, trecho, é da região). O resumo por região ("Asura: serviçal com dívida impagável.") dá a frase
    do lugar mais perto na cadeia da cena; sem frase da região, o resumo inteiro. Recado nº 13 do Designer: o corte em 220
    caracteres mostrava o Norte e Milis numa cena em Ars, e a linha de Asura ficava de fora."""
    chain = c.location_chain(near)
    names = [((c.location(l) or {}).get("name") or "").lower() for l in chain]
    hits = [r for r in c.universe.canon().values() if rx.search(json.dumps(r, ensure_ascii=False))]
    best: tuple[int, str, str] | None = None
    for r in hits:
        summary = r.get("summary") or r.get("name") or ""
        if r.get("id") in chain:
            rank, text = chain.index(r["id"]), summary
        else:
            heads = [(s, s.split(":", 1)[0].strip().lower()) for s in re.split(r"(?<=\.)\s+", summary) if ":" in s]
            ranked = [(i, s) for s, h in heads for i, n in enumerate(names)
                      if n and (rx.search(s) or rx.search(r.get("name") or ""))
                      and (re.search(rf"\b{re.escape(h)}\b", n) or re.search(rf"\b{re.escape(n)}\b", h))]
            if not ranked:
                continue
            rank, text = min(ranked)
        if best is None or rank < best[0]:
            best = (rank, r["id"], text)
    if best:
        return best[1], best[2], True
    return (hits[0]["id"], hits[0].get("summary") or hits[0].get("name") or "", False) if hits else None


def theme_carriers(c: Campaign, pattern: str, near: str | None, cap: int = 3) -> list[str]:
    """Quem carrega um tema, para o 🌑: os do estado (theme_holders) e, sem ninguém, o cânone da região (rules/narration.json
    #clean_world; decisão do autor, 2026-10-22: o tema entra por quem o carrega, nunca por cena solta)."""
    rx = re.compile(pattern, re.I)
    found = theme_holders(c, rx, near)
    if found:
        return [label for _, label in found[:cap]]
    canon, city = theme_canon(c, rx, near), (c.location(scene_city(c, near) or "") or {}).get("name") or "a região da cena"
    if canon and canon[2]:
        return [f"ninguém no estado em {city}; pelo cânone da região ({canon[0]}), «{canon[1]}»"]
    return [f"ninguém no estado; cânone {canon[0]} «{canon[1]}»"] if canon \
        else ["ninguém no estado nem no cânone: estabeleça quem, pela região"]


def scene_turns(c: Campaign) -> list[dict]:
    """Turnos de jogo aplicados, do mais novo ao mais velho (fora de meta, criação e mundo, como no rollless_streak)."""
    return [t for t in (c.load(rel) for rel in reversed(c.listdir("turns"))) if t.get("status") == "applied"
            and not ((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world."))]


def initiative_load(c: Campaign, window: int) -> list[int]:
    """Por turno de jogo, do mais novo ao mais velho: quantos dos 'window' turnos até ele tiveram decisão de NPC com
    initiative (rules/social.json#initiative_ceiling)."""
    flags = [any(d.get("initiative") for d in t.get("npc_decisions") or []) for t in scene_turns(c)]
    return [sum(flags[i:i + window]) for i in range(max(0, len(flags) - window + 1))]


def ceiling_over(c: Campaign) -> tuple[list[int], int, int]:
    """O teto de iniciativa (rules/social.json#initiative_ceiling): (cargas por janela, do turno mais novo ao mais velho; o
    teto; quantas janelas seguidas, até o último turno, estão no teto). Ativo = a última > 0."""
    ceil = c.universe.rules("social").get("initiative_ceiling") or {}
    window, every_n = int(ceil.get("window") or 0), int((c.meta.get("config") or {}).get("npc_initiative_every_turns", 3) or 0)
    top = int(ceil.get("factor") or 0) * -(-window // every_n) if window and every_n else 0
    loads = initiative_load(c, window) if top else []
    return loads, top, next((i for i, k in enumerate(loads) if k < top), len(loads))


NOTHING = ("nada", "nada visível: o plano anda sem rastro que chegue ao PC agora")


def wants_pc(ch: dict) -> bool:
    """Quer o PC: o degrau quer ou quer_muito da ficha (rules/social.json#npc_sheet.ladder)."""
    return ((ch.get("profile") or {}).get("with_pc") or {}).get("degrau") in ("quer", "quer_muito")


def move_weights(c: Campaign, npc: str) -> dict:
    """Os pesos dos lances (rules/social.json#npc_initiative.moves); a NPC que quer o PC usa moves_if_wants_pc (leva 133)."""
    ni = c.universe.rules("social").get("npc_initiative") or {}
    weights = dict(ni.get("moves") or {})
    if wants_pc(c.character(npc) or {}):
        weights.update(ni.get("moves_if_wants_pc") or {})
    return weights


def initiative_move(c: Campaign, npc: str, away: bool = False) -> tuple[str, str]:
    """O lance da iniciativa fora de cena, sorteado pelos pesos (rules/social.json#npc_initiative.moves) entre os que o estado
    do NPC sustenta. Fixo por NPC e data da iniciativa (md5), como a fase: o mesmo lance até o GM agir. (lance, linha)
    O lance que contraria o que o NPC quer cede ao próximo da lista (decisão do autor, 2026-10-23)."""
    from .oracle import obsessed

    weights = move_weights(c, npc)
    moves = initiative_moves(c, npc, away)
    seek = next((m for m in moves if m[0] == "procura_pc"), None)
    if seek and obsessed(c, npc):  # a obcecada (quer_muito) não sorteia (rules/social.json#npc_interest.obsession)
        return seek
    pool = [m for m in moves for _ in range(int(weights.get(m[0], 1)))]
    if not pool:
        return NOTHING
    seed = (c.load(f"agent_state/{npc}.json", {}).get("next_initiative") or {}).get("day") or 0
    move = pool[int(hashlib.md5(f"{npc}:{seed}".encode()).hexdigest(), 16) % len(pool)]
    k = moves.index(move)
    rest = moves[k + 1:] + moves[:k]
    if not rest:
        return move
    return move[0], (f"{move[1]} — se contraria o que ele quer, o próximo: {rest[0][1]}"
                     + (f" (depois: {', '.join(m for m, _ in rest[1:])})" if rest[1:] else ""))


def stalest_want(c: Campaign, npc: str, st: dict) -> tuple[str | None, str | None, dict | None]:
    """O que anda dele: o passo do plano; sem plano, o objetivo ativo parado há mais tempo (o último turno em que uma decisão
    dele o citou em motive; desempate: priority); só sem objetivo, a 1ª intenção, que é do momento (decisão do autor,
    2026-10-26: ordem aceita em G2/G3 nunca virava lance, porque a 1ª intenção 'Guardar o Rei' vencia sempre).
    (motivo, o que quer, o objetivo)."""
    _, step = npc_wants(st)
    goals = [g for g in st.get("goals") or [] if isinstance(g, dict) and g.get("id") and g.get("status", "active") == "active"]
    cited = {str(m): t["turn"] for t in (c.load(rel) for rel in c.listdir("turns")) if t.get("status") == "applied"
             for d in t.get("npc_decisions") or [] if d.get("npc") == npc for m in d.get("motive") or []} if goals else {}
    goal = min(goals, key=lambda g: (cited.get(g["id"], ""), -int(g.get("priority") or 0)), default=None)
    if step:
        ref = live_plan(st).get("goal") or "plano"
        return ref, step, next((g for g in goals if g["id"] == ref), None)
    if goal:
        return goal["id"], goal.get("text"), goal
    if st.get("intentions"):
        return "i1", st["intentions"][0], None
    return None, None, None


def advance_text(c: Campaign, npc: str, st: dict | None = None) -> str | None:
    """O lance de avanço, com a busca do objetivo que procura (rules/social.json#npc_initiative.seeks; AGENTS §8)."""
    ref, want, goal = stalest_want(c, npc, c.load(f"agent_state/{npc}.json", {}) if st is None else st)
    if not ref:
        return None
    seeks = (goal or {}).get("seeks") or {}
    where = seeks.get("where")
    place = ((c.location(where) or {}).get("name") or where) if where else "onde ele está"
    return (f"{want} (motivo: {ref})" + (
        f"; procura {seeks.get('what') or 'o que o objetivo diz'} em {place}: o oráculo diz se existe (faixa pelo tamanho do "
        f"lugar, rules/domain.json#population_floor, e pelo que se procura), o check de quem procura diz se acha; o achado vem "
        f"com nome, ofício, rank observado e o que a pessoa quer" if seeks else ""))


def initiative_moves(c: Campaign, npc: str, away: bool = False) -> list[tuple[str, str]]:
    """Os lances que o estado do NPC sustenta, cada um com o motivo a citar (decisão do autor, 2026-10-22). O engine nunca
    inventa motivo: o impulso da ameaça limita os lances (Apocalypse World), e justificativa escrita depois sai plausível e
    falsa (Turpin 2023). ``away``: o gatilho fora de cena (nem procurar o PC nem 'nada': o mundo parou e algo tem de andar)."""
    rules = c.universe.rules("social")
    ni = rules.get("npc_initiative") or {}
    st = c.load(f"agent_state/{npc}.json", {})
    pc = c.meta.get("player_character")
    name = lambda n: ((c.character(n) or {}).get("profile") or {}).get("name") or n  # noqa: E731
    if host := seal_host(c, npc):  # a Kurama no Shaka sorteou 'situação dramática com o Sasuke' (shaka T000098)
        return [("por_dentro", f"está selado dentro de {name(host)} ({host}): age só por dentro do selo, falando com o portador "
                               f"ou pressionando o selo pelo que quer; nada fora dele nem com terceiros (rules/combat.json#"
                               f"conditions.selado) (motivo: {host})"), NOTHING]
    ledger = [e for rel in c.listdir("events") for e in c.load(rel).get("events", [])]
    eligible: list[tuple[str, str]] = []
    adv = advance_text(c, npc, st)
    if adv:
        # o que ele decide não se rola (don_asura T000093: o Roland rolou INT para contar os próprios homens)
        eligible.append(("avanco", f"avança o próprio plano: {adv}; só o incerto no mundo (estrada, gente de fora, prazo) é "
                                   f"check com a ficha dele, e a falha é revés; o que ele decide e o que sabe de si (a própria "
                                   f"gente, a bolsa) é do papel NPC, sem dado"))
    linked = linked_npcs(c, npc)
    if linked:  # quem agiu por último no mundo: o assunto que está andando
        last = {a: e.get("id") or "" for e in ledger for a in e.get("actors") or [] if a in linked}
        who = max(linked, key=lambda n: (last.get(n, ""), n))
        via = linked[who]
        eligible.append(("contato", f"mexe com {name(who)} ({who}), ligado {'pela ' + via if via else 'por relação'}: aliança, "
                                    f"pedido, atrito ou recrutamento, pelo que ele quer (motivo: {who})"))
        known = {i.get("event") for i in own_items(c, npc)}
        today = c.today()
        fresh = [e for e in ledger if set(linked) & set(e.get("actors") or []) and e.get("id") and e["id"] not in known
                 and npc not in (e.get("actors") or []) + (e.get("witnesses") or [])
                 and today - int(e.get("day") or 0) <= int(ni.get("discovery_days", 30))]
        if fresh:
            e = max(fresh, key=lambda e: (int(e.get("importance") or 0), e["id"]))
            said = e.get("summary") or ""
            eligible.append(("descoberta", f"descobre o que não viu: {e['id']} «{said[:100] + ('…' if len(said) > 100 else '')}» "
                                           f"(motivo: {e['id']}); grave como ele soube"))
        enemies = [e["to"] for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges", []) or []
                   if e.get("to") in linked and e.get("attitude") == "hostile"]
        if enemies:
            eligible.append(("dramatica", f"situação dramática com {name(enemies[0])} ({enemies[0]}): vingança, súplica, "
                                          f"rivalidade ou revolta, pelo que um quer do outro (motivo: {enemies[0]}); se os "
                                          f"dois querem a mesma coisa, marque a disputa com prazo (schedule <prazo> \"<o que está "
                                          f"em jogo>\" --contest <caso> --actors {npc},{enemies[0]})"))
    mine = next((e for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges", []) or [] if e.get("to") == pc), {})
    against = st.get("stance_vs_pc") if isinstance(st.get("stance_vs_pc"), dict) else None
    stance = ((c.character(npc) or {}).get("profile") or {}).get("stance") or {}
    if against and (c.today() - int(against.get("day") or 0) > int(ni.get("discovery_days", 30))
                    or not isinstance(stance, dict) or stance.get(against.get("line")) != against.get("text")):
        against = None  # a reação passa: prazo sem reação nova pela mesma linha, ou a linha saiu da ficha (recado nº 35)
    if not any(m == "dramatica" for m, _ in eligible) and (against or mine.get("attitude") in ("cold", "hostile")):
        # o PC não está em linked_npcs: o atrito com ele entra à parte, só com causa gravada (recado nº 35 do Designer)
        why = f"a stance ({against['line']}: {against.get('text')}, {against.get('turn')})" if against else f"a aresta {mine['attitude']}"
        wants = f" ({mine['wants']})" if mine.get("wants") else ""
        eligible.append(("dramatica", f"situação dramática com o PC ({pc}) por {why}: confronto, súplica, rivalidade ou recusa "
                                      f"aberta, pelo que ele quer do PC{wants}, no ritmo do fio dele; a vida íntima do PC (quem "
                                      f"ele ama, a casa, o desejo) não é informação nem alavanca sem causa gravada "
                                      f"(rules/social.json#private_life) (motivo: {pc})"))
    pend = [t for t in ((c.character(npc) or {}).get("profile") or {}).get("triggers") or [] if isinstance(t, dict) and t.get("estado") == "pendente"]
    if pend and ((c.character(npc) or {}).get("profile") or {}).get("sheet") == "inteira":  # a ficha viva (rules/social.json#npc_sheet)
        from .npc_sheet import trigger_text

        t = pend[int(c.today()) % len(pend)]
        eligible.append(("evoluir", f"anda pelo gatilho dela {trigger_text(t)}: faz o que a leva até lá, longe do PC; se o mundo o "
                                    f"dispara, grave a mudança (triggers_checked fired true, profile.changed) (motivo: gatilho:{t['id']})"))
    if away:
        return eligible
    if (bond_with_pc(c, npc) or 0) >= int((rules.get("cast_rotation") or {}).get("bond_at_least", 2)) \
            or wants_pc(c.character(npc) or {}):  # rules/social.json#npc_interest e #npc_sheet.ladder
        eligible.append(("procura_pc", f"procura o PC pelo que quer dele (motivo: {pc})"))
    return eligible + [NOTHING]


def initiative_due(c: Campaign, day: int, minute: int) -> list[tuple[str, bool]]:
    """NPCs com iniciativa vencida até ``day`` às ``minute``: (id, presente na cena). Morto não age. Sem agenda, vence logo
    (SM §38, presença contínua) o NPC de vínculo e quem tem motivo próprio (has_own_reason): sem isso, quem nunca agiu com
    'initiative' só aparecia se o PC fosse atrás. Iniciativa é o NPC avançar o próprio plano (quase sempre fora de cena),
    não vir procurar o PC. Vínculo baixo sem motivo (serviço pago, elenco de passagem) fica fora. Com ``at`` (período de
    calendar.json#day_periods), no próprio dia só vence no começo do período (a conversa
    "depois do desjejum" vencia à meia-noite)."""
    periods = c.universe.calendar().get("day_periods", {})
    present = set(c.load("scene.json", {}).get("present", []))
    bonds = bond_npcs(c) | {cid for cid, ch in c.characters().items()  # a que quer o PC anda como a de vínculo (npc_interest)
                            if ch.get("kind") == "npc" and wants_pc(ch)}
    due, seen = [], set()
    gone = out_of_cast(c)  # fora do elenco ativo: sem iniciativa fora de cena (rules/social.json#cast_rotation.drop_after_days)
    for rel in c.listdir("agent_state"):
        if rel.endswith("/world.json"):
            continue
        data = c.load(rel)
        npc = data.get("npc")
        seen.add(npc)
        mark = data.get("next_initiative") or {}
        nxt = mark.get("day")
        early = nxt is not None and int(nxt) == day and mark.get("at") in periods and minute < periods[mark["at"]][0] * 60
        if not npc or (nxt is None and npc not in bonds and not has_own_reason(data)) or (nxt is not None and int(nxt) > day) or early:
            continue
        due.append(npc)
    due += sorted(bonds - seen)
    patron = (c.meta.get("config") or {}).get("patron")
    gift = patron.get("id") if isinstance(patron, dict) and patron.get("gift") else None  # a dádiva viva é poder do PC, não age por conta (origins.json#patron.gift.card)
    return [(n, n in present) for n in due if n != gift and c.character(n) and c.character(n).get("status") != "dead"
            and (n in present or n not in gone)]


def initiative_pick(c: Campaign, pairs: list[tuple[str, bool]], since: int | None = None) -> tuple[list[tuple[str, bool]], int]:
    """Fora de cena, até rules/social.json#npc_initiative.offstage_per_tick por tick: primeiro quem tem plano ou prazo, depois
    quem decidiu há mais tempo; as outras seguem vencidas e voltam no tick seguinte, sem gravar nada. Em cena e com agenda
    (SCH) vencida sempre aparecem, fora da conta (decisão do autor, 2026-10-24
    10 vencidas num salto de dois dias; Dungeon World, "think offscreen": o mundo se move, nem todo mundo é chamado).
    Agenda vencida: a que segue pendente com o dia passado e a que disparou depois de ``since`` (o começo do tick)."""
    cap = (c.universe.rules("social").get("npc_initiative") or {}).get("offstage_per_tick")
    today = c.today()
    since = today - 1 if since is None else since
    sched = c.load("agent_state/world.json", {}).get("scheduled", []) or []
    actors = lambda s: (s.get("event") or {}).get("actors") or []  # noqa: E731
    day = lambda s: int(s.get("day", 10**9))  # noqa: E731
    overdue = {a for s in sched if s.get("status") == "due" or (s.get("status") == "pending" and day(s) <= today)
               or (s.get("status") == "done" and since < day(s) <= today) for a in actors(s)}
    deadline = {a for s in sched if s.get("status") in ("pending", "due") for a in actors(s)}

    def rank(npc: str) -> tuple:
        st = c.load(f"agent_state/{npc}.json", {})
        return (not (npc in deadline or live_plan(st)), (st.get("last_decision") or {}).get("turn") or "", npc)
    queue = sorted((n for n, here in pairs if not here and n not in overdue), key=rank)
    keep = set(queue[:cap] if cap else queue)
    return [p for p in pairs if p[1] or p[0] in overdue or p[0] in keep], len(queue) - len(keep)


def scene_advance(c: Campaign, npc: str) -> str:
    """Em cena, o que anda dele (rules/social.json#npc_initiative.in_scene): o mesmo avanço de fora de cena; com o teto de
    iniciativa ou em combate, o avanço roda fora de cena quando a cena acabar (recado nº 26 do Designer)."""
    adv = advance_text(c, npc)
    if not adv:
        return ""
    later = "a luta está aberta" if (c.load("world/encounter.json", {}) or {}).get("active") else (
        "o 🏠 do teto de iniciativa está ativo" if ceiling_over(c)[2] else "")
    if later:
        return f" — {later}: reage à cena, e o avanço ({adv}) roda fora de cena quando a cena acabar"
    return (f" — pelo que quer: {adv}; se a cena não comporta o objetivo, ele reage e o avanço roda fora de cena quando a "
            f"cena acabar")


def initiative_lines(c: Campaign, pairs: list[tuple[str, bool]], since: int | None = None) -> list[str]:
    shown, waiting = initiative_pick(c, pairs, since)
    lines = [f"Iniciativa vencida: {npc} age em cena (está presente){scene_advance(c, npc)} (skill rpg-npc-act)" if in_scene else
             f"Iniciativa vencida: {npc} age fora de cena — lance: {initiative_move(c, npc)[1]}; cite o motivo (--motive ou "
             f"--uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)" for npc, in_scene in shown]
    if waiting:
        lines.append(f"Iniciativas fora de cena que esperam o próximo tick (seguem vencidas, sem gravar nada): {waiting}")
    return lines


def next_initiative_day(npc: str, day: int, interval: int) -> int:
    """Próxima iniciativa de quem agiu em ``day`` (rules/social.json#npc_initiative): o dia do ciclo de cada NPC
    (fase = md5 do id mod intervalo; crc32 é linear e aglomera ids parecidos) dentro da janela [P - P//2, P + P//2]. Quem age no seu dia volta em P exatos;
    o elenco se divide em P turmas em vez de vencer todo no mesmo dia, e se reespalha logo depois de um salto."""
    base = day + interval - interval // 2
    return base + (int(hashlib.md5(npc.encode()).hexdigest(), 16) - base) % interval


def rested(turn: dict, minutes_per_day: int) -> bool:
    """O turno teve descanso (combat.json#hp_recovery, magic.json#recovery): tipo rest.* ou time.rest, repouso declarado em
    time.rest num turno composto, ou um dia inteiro passado no tick/skip. Virar a data no meio de uma cena não é descanso."""
    kind = (turn.get("intent") or {}).get("type") or ""
    tm = turn.get("time") or {}
    minutes = int(tm.get("advance_minutes", 0) or 0)
    return minutes > 0 and (kind.startswith(("rest.", "time.rest")) or bool(tm.get("rest"))
                            or (kind.startswith(("time.", "world.")) and minutes >= minutes_per_day))


def recovery_due(c: Campaign, minutes: int, minutes_per_day: int, before: dict | None = None) -> list[str]:
    """Quem descansou abaixo do máximo: PC e presentes na cena (combat.json#hp_recovery, magic.json#recovery).
    Abaixo do máximo DEPOIS do turno (quem já se recuperou no próprio turno não volta à lista). Cheio ANTES e gasto no
    turno, o engine não sabe a ordem: entra marcado, e o GM recupera se o gasto veio antes do descanso (cura e
    sono no mesmo turno: o ferimento do fim do turno não se recupera nele)."""
    span = f"{minutes // minutes_per_day} dia(s)" if minutes >= minutes_per_day else f"{minutes // 60}h de descanso"
    who = [c.meta.get("player_character")] + list(c.load("scene.json", {}).get("present", []))
    out = []
    for cid in dict.fromkeys(w for w in who if w):
        rel = f"entities/characters/{cid}.json"
        after = c.character(cid) or {}
        ch = (before or {}).get(rel) or after
        if ch.get("status") != "alive" or ch.get("monster"):
            continue
        low = []
        for label, key in (("PV", "hp"), ("mana", "mana")):
            b, a = [(x.get("stats") or {}).get(key) or {} for x in (ch, after)]
            nums = [isinstance(p.get("current"), (int, float)) and isinstance(p.get("max"), (int, float)) for p in (b, a)]
            if not all(nums):
                continue
            # o emprestado não volta no descanso (origins.json#origins.heritage.lent_power)
            cap_b, cap_a = [p["max"] - sum(r.get("amount") or 0 for r in p.get("reserved") or [] if isinstance(r, dict)
                                           and isinstance(r.get("amount"), int)) for p in (b, a)]
            if a["current"] >= cap_a:
                continue
            low.append(f"{label} {b['current']}/{cap_b}" if b["current"] < cap_b else
                       f"{label} {a['current']}/{cap_a} (gasto neste turno: recupera se foi antes do descanso)")
        if low:
            out.append(f"Recuperação em {span}: {cid} {', '.join(low)} — aplicar pelo repouso do período "
                       f"(rules/combat.json#hp_recovery, magic.json#recovery; ferimento grave só com cura)")
    return out


def contest_issue(c: Campaign, case: str, actors) -> str | None:
    """Por que um agendado de disputa não serve: caso fora de rules/checks.json#contests ou sem dois lados com ficha."""
    cases = [k for k, v in (c.universe.rules("checks").get("contests") or {}).items() if isinstance(v, dict)]
    if case not in cases:
        return f"caso fora da lista: {case} ({', '.join(cases)}; rules/checks.json#contests)"
    who = list(actors or [])
    if len(who) != 2 or who[0] == who[1] or not all(c.character(x) for x in who):
        return f"--actors com os dois lados, cada um com ficha (veio: {', '.join(who) or 'nada'})"
    return None


def _contest(c: Campaign, s: dict, report: list, pending: list) -> None:
    """Disputa entre NPCs com prazo que vence sem o PC (Nemesis; decisões do autor, 2026-10-22): o engine rola o caso de
    rules/checks.json#contests com a ficha dos dois, semente fixa pelo id do agendado, põe vencedor e 🎲 no evento, e o GM
    grava o que muda. O que está em jogo é do GM; o engine nunca o inventa."""
    from .checks import run_contest

    ev = s.setdefault("event", {})
    a, b = (list(ev.get("actors") or []) + [None, None])[:2]
    name = lambda x: ((c.character(x) or {}).get("profile") or {}).get("name") or x  # noqa: E731
    dead = [name(x) for x in (a, b) if (c.character(x) or {}).get("status") == "dead"]
    if dead:
        report.append(f"⚔️ disputa {s.get('id')} sem dado: {', '.join(dead)} morreu antes do prazo")
        pending.append(f"Disputa {s.get('id')} ({s.get('description')}): {', '.join(dead)} morreu antes do prazo — grave o "
                       f"que fica com o outro lado e o caminho da notícia até o PC")
        return
    try:
        res = run_contest(c, a, s["contest"], b, seed=s.get("id"), purpose=f"disputa: {s.get('description')}")
    except EngineError as exc:
        report.append(f"⚔️ disputa {s.get('id')} sem resolução ({exc.message}): o agendado sai como evento comum")
        return
    roll = res["roll"]
    won = None if roll.get("margin") == 0 else (a, b) if roll["degree"] in ("success", "critical_success", "auto_success") else (b, a)
    said = f"{name(won[0])} vence {name(won[1])}" if won else f"{name(a)} e {name(b)} empatam ({res.get('tie', '')})"
    ev["summary"] = f"{said} na disputa ({s['contest']}): {s.get('description')}"
    ev["contest"] = {"case": s["contest"], "winner": won[0] if won else None, "line": res["line"]}
    report.append(f"⚔️ disputa sem o PC: {res['line']}")
    pending.append(f"Disputa {s.get('id')} ({s.get('description')}): {said} — grave o que muda (posto, plano, humor de cada "
                   f"um, a relação entre eles), o que cada lado sabe e o caminho da notícia até o PC (rumor, quem fica "
                   f"sabendo); consequência natural, nunca punição")


def _fire_scheduled(c: Campaign, ws: dict, end_abs: int, minute: int, events: list, report: list, pending: list) -> bool:
    """Agendado vencido dispara. Com ``at`` (período de ``calendar.json#day_periods``), só quando o relógio chega ao
    começo do período; sem ``at``, na virada do dia. Vencido hoje onde o PC está (ficha, ou cena com ele presente) é
    cena: vira lembrete e o evento sai do turno que a joga (achado klein_caelwyn T000125: o conselho "de manhã" fechado à meia-noite).
    NPC de ``event.actors`` com a ficha noutro lugar também segura o agendado: o ledger não grava quem não estava lá
    (achado dante_silbern T000115: o relato de Frida a Gerard na guilda, com Gerard na residência de Walter). O PC dentro do
    local do evento (a ala dentro do palácio) está no lugar; o PC em ``event.actors`` nunca sai fora de cena: espera por ele e,
    o dia virando sem a cena, não aconteceu (achado don_asura DON-20261117-03: o juramento do Erik na alvorada, sem o Don)."""
    periods = c.universe.calendar().get("day_periods", {})
    paid = rewards_paid(c)
    pc = c.meta.get("player_character")
    scene = c.load("scene.json", {})
    here = {(c.character(pc) or {}).get("location")} | ({scene.get("location")} if pc in scene.get("present", []) else set())
    here |= {x for h in here if h for x in _inside(c, h)}  # o PC na ala está no palácio; na cidade, não em todo lugar dela
    fired = False

    def with_pc(s: dict) -> bool:  # o PC é ator: o ledger não grava o que ele não fez; waits_pc false, o mundo faz sem ele
        return pc in ((s.get("event") or {}).get("actors") or []) and s.get("waits_pc") is not False

    def away(s: dict) -> list:  # NPC do agendado com a ficha fora do local do evento (nem dentro dele, nem num local maior)
        ev = s.get("event") or {}
        loc = ev.get("location")
        if not loc or ev.get("type") == "travel":  # a chegada de viagem é o próprio deslocamento
            return []
        out = []
        for a in ev.get("actors") or []:
            where = (c.character(a) or {}).get("location") if a != pc else None
            if where and loc not in c.location_chain(where) and where not in c.location_chain(loc):
                out.append(f"{a} em {where}")
        return out

    for s in ws.get("scheduled", []):
        if s.get("consequence_of"):
            continue
        day = int(s.get("day", 10**9))
        if s.get("order"):  # a ordem delegada chega no fluxo, sem cena nem espera pelo PC (economy.json#orders)
            if s.get("status") == "pending" and (day < end_abs or day == end_abs and not (
                    s.get("at") in periods and minute < periods[s["at"]][0] * 60)):
                s["status"], fired = "done", True
                report.append(_deliver(c, s))
                _offscreen(s, day, events, pc)
            continue
        if s.get("status") == "due" and s.get("contest") and s.get("stake"):
            continue  # espera o PC até a cena que a joga (--fulfills)
        if s.get("status") in ("due", "pending") and day < end_abs and with_pc(s):  # o dia virou sem a cena com o PC
            s["status"], s["missed"], fired = "done", True, True
            report.append(f"📅 não aconteceu (sem a cena com o PC, que é parte dele): {s.get('description')} ({s.get('id')}); "
                          f"o que cada um quer segue no agent_state dele")
            continue
        if s.get("status") == "due" and day < end_abs and away(s):  # o dia virou e quem faz segue longe: não aconteceu
            s["status"], s["missed"], fired = "done", True, True
            report.append(f"📅 não aconteceu ({'; '.join(away(s))}, longe de {(s.get('event') or {}).get('location')}): "
                          f"{s.get('description')} ({s.get('id')}); o que cada um quer segue no agent_state dele")
            continue
        if s.get("status") == "due" and day < end_abs:  # o dia virou sem a cena: acontece sem o PC (mundo vivo)
            s["status"], s["missed"], fired = "done", True, True
            report.append(f"📅 passou sem cena (aconteceu sem o PC): {s.get('description')} ({s.get('id')})")
            if s.get("contest"):
                _contest(c, s, report, pending)
            _offscreen(s, day, events, pc)
            continue
        if s.get("status") != "pending" or day > end_abs:
            continue
        if day == end_abs and s.get("at") in periods and minute < periods[s["at"]][0] * 60:
            continue
        fired = True
        if s.get("reward_of") and all(f in paid for f in _ids(s["reward_of"])):
            s["status"] = "done"
            report.append(f"📅 agendado já entregue em cena: {s.get('description')}")  # não repete a entrega (achado klein_caelwyn T000097)
            continue
        ev = dict(s.get("event") or {})
        if day == end_abs and ev.get("location") and ev["location"] in here:  # vence hoje onde o PC está; num salto de dias, já passou
            # vencido até a cena: o pedaço que a joga fecha (decisão do autor, 2026-10-19)
            s["status"], s["reminder"] = "due", True
            report.append(f"📅 venceu, com o PC no lugar: {s.get('description')} — é cena: jogue quando couber; o evento ou a "
                          f"decisão que a joga leva --fulfills {s.get('id')} (fica no recap até lá; o dia virando, acontece sem o PC)"
                          + (f"; a disputa: check --disputa {s['contest']} --actor {ev['actors'][0]} --vs {ev['actors'][1]}"
                             if s.get("contest") and len(ev.get("actors") or []) == 2 else ""))
            continue
        if with_pc(s):
            s["status"], s["reminder"] = "due", True
            report.append(f"📅 venceu, e o PC é parte dele (longe de {ev.get('location')}): {s.get('description')} — espera o PC: "
                          f"o evento ou a decisão que o joga leva --fulfills {s.get('id')}; o dia virando sem a cena, não aconteceu")
            continue
        if away(s):
            s["status"], s["reminder"] = "due", True
            report.append(f"📅 venceu sem quem o faz no lugar ({'; '.join(away(s))}, longe de {ev.get('location')}): "
                          f"{s.get('description')} — espera a volta: o evento ou a decisão que o joga leva --fulfills {s.get('id')}; "
                          f"o dia virando com ele longe, não aconteceu")
            continue
        if s.get("contest") and s.get("stake"):
            # o PC tem palavra ou interesse nela: não se rola sem ele (decisão do autor, 2026-10-23)
            s["status"], s["reminder"] = "due", True
            report.append(f"⚔️ disputa {s.get('id')} espera o PC (ele tem em jogo: {s['stake']}): {s.get('description')}")
            pending.append(f"Disputa {s.get('id')} ({s.get('description')}) não se rola sem o PC, que tem em jogo: {s['stake']} — "
                           f"é cena com ele quando puder estar (check --disputa {s['contest']}), e o que a joga leva --fulfills "
                           f"{s.get('id')}; até lá os dois lados agem por ela, e a notícia do prazo chega a ele")
            continue
        s["status"] = "done"
        report.append(f"📅 agendado: {s.get('description')}")
        if s.get("contest"):
            _contest(c, s, report, pending)
        _offscreen(s, day, events, pc)
    return fired


OPEN_KINDS = CITY_KINDS | REGION_KINDS | REALM_KINDS | CONTINENT_KINDS | {"aldeia", "vale", "feudo", "face", "mundo"}


def _inside(c: Campaign, lid: str) -> list[str]:
    """O local e os que o contêm até antes da povoação ou da terra aberta: o quarto, a ala e o palácio, nunca a cidade."""
    out = []
    for x in c.location_chain(lid)[1:]:
        if (c.location(x) or {}).get("kind") in OPEN_KINDS:
            break
        out.append(x)
    return out


def order_item_op(c: Campaign, order: dict) -> dict:
    """O item da ordem no inventário de quem recebe: soma à pilha do mesmo id, senão entra novo."""
    rel = c.character_path(order["to"])
    carried = ((c.load(rel, {}) or {}).get("inventory") or {}).get("carried") or []
    held = next((i for i in carried if isinstance(i, dict) and i.get("id") == order["item"]), None)
    why = f"ordem entregue: {order['qty']}× {order['name']}"
    if held:
        return {"by": "world", "op": "inc", "file": rel, "path": f"inventory.carried[id={order['item']}].qty", "value": order["qty"], "reason": why}
    return {"by": "world", "op": "append", "file": rel, "path": "inventory.carried", "reason": why,
            "value": {"id": order["item"], "name": order["name"], "qty": order["qty"], "value_copper": order["unit_copper"]}}


def _deliver(c: Campaign, s: dict) -> str:
    order = s["order"]
    if c.character(order.get("to")) is None:
        return f"📦 não entregue: {order.get('name')} ({s.get('id')}): {order.get('to')} sem ficha"
    op = order_item_op(c, order)
    c.stage(op["file"], apply_op(c.load_copy(op["file"]), op)[0])
    return f"📦 entregue: {order['qty']}× {order['name']} a {order['to']} ({s.get('id')}; o item já está no inventário)"


def _offscreen(s: dict, day: int, events: list, pc: str | None = None) -> None:
    ev = dict(s.get("event") or {})
    if ev and s.get("waits_pc") is False:  # o PC é o assunto, não quem faz (waits_pc false)
        ev["actors"] = [a for a in ev.get("actors") or [] if a != pc]
    if ev:
        ev.setdefault("type", "world")
        ev.setdefault("summary", s.get("description"))
        ev.setdefault("offscreen", True)
        ev["day"] = day
        events.append(ev)


def scheduled_tick(c: Campaign, end_abs: int, end_clock: dict, start_minute: int) -> dict:
    """No turno que anda horas sem virar o dia (o tick inteiro roda na virada): os agendados e a iniciativa com período
    que o relógio alcançou neste turno."""
    ws = c.load_copy("agent_state/world.json", {"last_tick": None, "turns_since_npc_initiative": 0, "scheduled": []})
    events: list[dict] = []
    report: list[str] = []
    minute = int(end_clock.get("minute", 0))
    pending: list[str] = []
    if _fire_scheduled(c, ws, end_abs, minute, events, report, pending):
        c.stage("agent_state/world.json", ws)
    before = initiative_due(c, end_abs, start_minute)
    return {"events": events, "knowledge": [], "report": report,
            "pending": pending + initiative_lines(c, [p for p in initiative_due(c, end_abs, minute) if p not in before], end_abs - 1)}


def _advance(clk: dict, end_abs: int) -> list[int]:
    """Enche o relógio um segmento por cadência vencida até o dia end_abs; devolve cada valor novo de filled."""
    steps = []
    while int(clk["next_tick_day"]) <= end_abs and int(clk["filled"]) < int(clk["segments"]):
        clk["filled"] = int(clk["filled"]) + 1
        clk["next_tick_day"] = int(clk["next_tick_day"]) + int(clk["cadence_days"])
        steps.append(clk["filled"])
    return steps


def quest_deadline(quest: dict, day: int) -> str | None:
    """Prazo vencido de quest aberta: aceita (status ou accepted_by, que o Mestre grava deixando "open") cobra on_fail."""
    deadline = quest.get("deadline_day")
    if deadline is None or int(deadline) > day or quest.get("status") not in ("open", "accepted"):
        return None
    accepted = quest.get("status") == "accepted" or bool(quest.get("accepted_by"))
    return quest.get("on_fail" if accepted else "on_ignore") or "decidir a consequência pelo estado da quest"


def _no_successor(c: Campaign, fid: str, fac: dict, where: str = "") -> str | None:
    """A facção cujo relógio encheu e não ganhou outro parava para sempre (auditoria da leva 329: as Companhias do don e a
    baronia do dante, cheias e mudas): o tick cobra o próximo passo até o World dá-lo ou dizer por que ela para (successor).
    A casa que o PC lidera fica de fora: o passo dela é do jogador."""
    clocks = [k for k in fac.get("clocks") or [] if k]
    if not clocks or fac.get("leader") == c.meta.get("player_character") or any(k.get("status") != "complete" for k in clocks) \
            or any(k.get("successor") for k in clocks):
        return None
    return (f"⏰ {fac.get('name', fid)} ({fid}): relógio cheio sem sucessor, a facção parou. O World dá o próximo passo pela "
            f"agenda dela (um relógio novo com cadence_days e on_complete em {where or f'entities/factions/{fid}.json clocks'}) "
            f"ou grava no relógio cheio successor com o porquê de ela parar")


def canon_queue(c: Campaign) -> list[dict]:
    """A fila do cânone (registros ``queue_event``, por ano e ordem) a partir do ponto de entrada da mesa: o preset diz em
    ``canon_queue_from.id`` o primeiro evento que ainda não aconteceu; o que vem antes dele é passado e nunca se agenda.
    Sem o campo, a fila inteira (leva 356: a Alvorada e a Véspera punham a Terceira Guerra na mesa do ano 0)."""
    queue = sorted((r for r in c.universe.canon().values() if r.get("type") == "queue_event"),
                   key=lambda r: (r.get("year", 0), r.get("order", 0)))
    start = _queue_entry(c).get("id")
    ids = [r["id"] for r in queue]
    return queue[ids.index(start):] if start in ids else queue


def _queue_entry(c: Campaign) -> dict:
    preset = c.meta.get("preset")
    if not preset:
        return {}
    try:
        return c.universe.preset(preset).get("canon_queue_from") or {}
    except Exception:  # preset apagado do universo: a fila inteira, como antes
        return {}


def _queue_interval(c: Campaign, r: dict) -> dict:
    """O interval do evento; o primeiro do ponto de entrada conta do marco (o dia em que a mesa nasce), com os dias do preset."""
    entry = _queue_entry(c)
    if entry.get("id") == r.get("id"):
        return {"from": "marco", "dias": entry.get("dias", 0), "nota": entry.get("nota") or "o ponto de entrada da mesa (preset)"}
    return r.get("interval") or {}


def canon_year(c: Campaign, day: int | None = None) -> float:
    """O ano do cânone na data. Por padrão é o ano do calendário; no universo com ``rules/world.json#canon_time.by: fila``
    (a mesa comprime o tempo da obra) é o da fila: o ano do evento da fila agendado, em reta de um agendado ao outro pelo dia,
    e depois do último, o dele. A era do card, o piso da era, a idade da mesa e o que o mundo já nomeou leem este ano."""
    day = c.today() if day is None else day
    cal = c.universe.calendar()
    if (c.universe.optional_rules("world").get("canon_time") or {}).get("by") != "fila":
        return day / int(cal["days_per_year"])
    canon = c.universe.canon()
    pts = sorted((int(s["day"]), float(canon[s["canon_queue"]].get("year", 0)))
                 for s in c.load("agent_state/world.json", {}).get("scheduled", []) or []
                 if s.get("canon_queue") in canon and isinstance(s.get("day"), int) and s.get("status") != "cancelled")
    if not pts:
        return float(next((r.get("year", 0) for r in canon_queue(c)), 0))
    if day <= pts[0][0]:
        return pts[0][1]
    for (d0, y0), (d1, y1) in zip(pts, pts[1:]):
        if d0 <= day < d1:
            return y0 + (y1 - y0) * (day - d0) / (d1 - d0)
    return pts[-1][1]


def era_floor(c: Campaign, rec: dict, absday: int) -> dict[str, int]:
    """O piso de atributos do personagem canônico na data (leva 331 (N2b), decisão do autor de 2026-12-26: 'sobem aos poucos até a
    era'): entre duas eras com ``piso_atributos``, a reta de uma à outra pelo dia; antes da primeira, nada; depois da última, ela."""
    eras = sorted((e for e in rec.get("eras") or [] if e.get("piso_atributos")), key=lambda e: int(e.get("from_year", 0)))
    t = canon_year(c, absday)
    out: dict[str, int] = {}
    for a, b in zip(eras, eras[1:] + [None]):
        y0 = int(a["from_year"])
        if t < y0:
            break
        if b is None or t < int(b["from_year"]):
            f = 0 if b is None else (t - y0) / (int(b["from_year"]) - y0)
            return {k: int(v + ((b or {}).get("piso_atributos", {}).get(k, v) - v) * f) for k, v in a["piso_atributos"].items()}
    return out


def date_floor(c: Campaign, rec: dict, absday: int) -> tuple[dict[str, int], str | None]:
    """O piso da data e o databook dele: o era_floor ou, antes da primeira era com piso, a era recuada do era_of (leva 341)."""
    from .canon import era_of

    era = era_of(rec, math.floor(canon_year(c, absday)))
    return era_floor(c, rec, absday) or dict(era.get("piso_atributos") or {}), era.get("databook")


def era_ahead(c: Campaign, rec: dict, attrs: dict, absday: int) -> dict[str, tuple[int, int, str]]:
    """Os atributos que já chegam ao piso de uma era futura acima do piso da data, {atributo: (ficha, piso, databook)}
    (achado do DEV shaka T000070, decisão do autor de 2026-12-31: a idade da mesa não traz o poder de outra era)."""
    from .canon import era_of

    era = era_of(rec, math.floor(canon_year(c, absday)))
    start = int((era.get("era") or {}).get("backfill_from") or (era.get("era") or {}).get("from_year") or -10**9)
    cur, out = date_floor(c, rec, absday)[0], {}
    if not cur:  # sem fotografia na data (o Iruka só tem o DB3): não há poder da data para comparar
        return out
    for e in sorted(rec.get("eras") or [], key=lambda e: int(e.get("from_year", 0))):
        if int(e.get("from_year", 0)) <= start or not e.get("piso_atributos"):
            continue
        for k, v in e["piso_atributos"].items():
            have = attrs.get(k)
            if k not in out and isinstance(have, int) and have >= v > int(cur.get(k, 0)):
                out[k] = (have, int(v), str(e.get("databook") or e.get("from_year")))
    return out


def era_rise(c: Campaign, end_abs: int, report: list[str]) -> None:
    """O NPC canônico vivo sobe sozinho até o piso da era (o PC é o único que desvia: canon_era false na ficha, posto pelo
    World quando o PC muda a trajetória, tira a ficha da reta). Só sobe, nunca desce."""
    for cid, ch in c.characters().items():
        rec = c.universe.canon_get(str(ch.get("canon_ref") or "")) if isinstance(ch, dict) else None
        if not rec or ch.get("kind") == "pc" or ch.get("status") == "dead" or ch.get("canon_era") is False:
            continue
        attrs = ((ch.get("stats") or {}).get("attributes")) or {}
        up = {k: v for k, v in era_floor(c, rec, end_abs).items() if k in attrs and int(attrs[k] or 0) < v}
        if up:
            new = c.load_copy(c.character_path(cid))
            new["stats"]["attributes"].update(up)
            from .validate import ac_derived, hp_max
            st = new["stats"]
            if isinstance(st.get("hp"), dict):  # o PV e a CA acompanham o corpo novo (SM §6)
                top = max(hp_max(c, new)[:2])
                st["hp"]["current"] = min(top, int(st["hp"].get("current", 0)) + max(0, top - int(st["hp"].get("max", 0))))
                st["hp"]["max"] = top
            if isinstance(st.get("ac"), int):
                st["ac"] = max(st["ac"], ac_derived(c.universe, new)[0])
            c.stage(c.character_path(cid), new)
            report.append(f"📈 {(ch.get('profile') or {}).get('name') or cid} sobe com a obra ({rec['id']}): "
                          + ", ".join(f"{k} {attrs[k]}→{v}" for k, v in up.items()) + " (o piso da era; canon_era false se o PC o desviou)")


def routine_close(c: Campaign, start_abs: int, end_abs: int, report: list[str]) -> None:
    """O treino de rotina do NPC no universo de treino por dia (leva 331 (N2b), decisão do autor de 2026-12-26; P-08): cada dia
    fora de cena é um teste da arte com dado semeado, e o marco se gasta sozinho: o menor no atributo da arte até
    minor_attribute_max, o médio no domínio até medium_domain_max. O PC treina pelo engine train; acima do teto, marco."""
    from .opt_in import seeded

    u = c.universe
    tc = u.rules("progression")["training_clock"]
    daily = tc.get("daily")
    if not daily:
        return
    for cid, ch in c.characters().items():
        if not isinstance(ch, dict) or ch.get("kind") == "pc" or ch.get("status") == "dead":
            continue
        new, said = None, []
        for art, t in (ch.get("training") or {}).items():
            if not isinstance(t, dict) or not t.get("routine"):
                continue
            days = [d for d in range(start_abs, end_abs) if d > int(t.get("routine_day", start_abs - 1))]
            if not days:
                continue
            new = new or c.load_copy(c.character_path(cid))
            rng = seeded(c.meta.get("id"), "rotina", cid, art, days[0], days[-1])
            mod = R.training_mod(u, new, art)[0]
            try:
                factors = R.training_yield(u, new, days[0], len(days))[0]
            except EngineError:  # NPC reencarnado sem profile.birth: a rotina segue sem o fator, o validate cobra a ficha
                factors = None
            clock = R.training_advance(u, t.get("clock") or {}, [rng(20) for _ in days], mod, factors)
            attrs, ab = new["stats"]["attributes"], new.setdefault("abilities", {})
            attr = max(tc["attributes"].get(art, tc["attributes"]["default"]), key=lambda a: int(attrs.get(a, 0) or 0))
            gained = []
            while clock.get("pendentes") and int(attrs.get(attr, 0) or 0) < int(daily["minor_attribute_max"]):
                attrs[attr] = int(attrs.get(attr, 0) or 0) + 1
                clock["pendentes"] -= 1
                gained.append(f"{attr} {attrs[attr]}")
            disc = ab.setdefault("disciplines", {}) if art != "espada" else None
            while clock.get("medios") and disc is not None and u.rank_index(disc.get(art)) < u.rank_index(daily["medium_domain_max"]):
                disc[art] = u.ranks[u.rank_index(disc.get(art)) + 1] if disc.get(art) else u.ranks[0]
                clock["medios"] -= 1
                gained.append(f"{art} {disc[art]}")
            new["training"][art] = {**t, "clock": clock, "routine_day": days[-1]}
            said.append(f"{art} {len(days)} dia(s)" + (f": {', '.join(gained)}" if gained else ""))
        if new:
            from .validate import ac_derived, hp_max
            st = new["stats"]
            if isinstance(st.get("hp"), dict):  # o PV e a CA acompanham o corpo novo (SM §6)
                top = max(hp_max(c, new)[:2])
                st["hp"]["current"] = min(top, int(st["hp"].get("current", 0)) + max(0, top - int(st["hp"].get("max", 0))))
                st["hp"]["max"] = top
            if isinstance(st.get("ac"), int):
                st["ac"] = max(st["ac"], ac_derived(u, new)[0])
            c.stage(c.character_path(cid), new)
            report.append(f"🏋️ {(ch.get('profile') or {}).get('name') or cid} treinou fora de cena (rotina, dado semeado): {'; '.join(said)}")


def canon_react(c: Campaign, ids: list) -> str:
    """O card de quem o relógio liga, na consequência que o World decide (achado shaka T000003: o fio da Raiz fechava num
    convite contra o card do Danzō); vazio sem card com reação."""
    return "".join(f"; {o}" for o in canon_react_lines(c, ids))


def canon_react_lines(c: Campaign, ids: list) -> list[str]:
    from .canon import canon_reaction

    out = []
    for x in dict.fromkeys(ids):
        ent = c.character(str(x)) or c.faction(str(x)) or {}
        if ent.get("kind") != "pc" and ent.get("canon_ref") and (how := canon_reaction(c.universe, ent["canon_ref"])):
            out.append(f"📚 {(ent.get('profile') or {}).get('name') or ent.get('name') or x} reage ao PC ({ent['canon_ref']}): {how}")
    return out


def compute_tick(c: Campaign, start_abs: int, end_abs: int, end_clock: dict, skip: bool = False) -> dict:
    """Prepara (stage) as mudanças do tick e devolve eventos, conhecimento e relatório. ``skip``: o turno time.skip, em que o
    recorrente com skip_block se resolve em bloco (skip_block)."""
    events: list[dict] = []
    knowledge: list[dict] = []
    report: list[str] = []
    pending: list[str] = []
    consequences: list[dict] = []

    # relógios de facção
    for fid, fac in c.factions().items():
        new = copy.deepcopy(fac)
        changed = False
        for clk in new.get("clocks", []):
            if clk.get("status") == "complete" or not clk.get("cadence_days") or clk.get("next_tick_day") is None:
                continue
            for n in _advance(clk, end_abs):
                changed = True
                report.append(f"⏰ {fac.get('name', fid)}: '{clk.get('name')}' {n}/{clk['segments']}")
            if int(clk["filled"]) >= int(clk["segments"]) and clk.get("status") != "complete":
                clk["status"] = "complete"
                changed = True
                events.append({
                    "type": "clock", "summary": f"Relógio cheio — {fac.get('name', fid)}: {clk.get('name')}. {clk.get('on_complete', '')}".strip(),
                    "actors": [fid], "witnesses": [], "location": fac.get("base"), "importance": 6,
                    "offscreen": True, "faction": fid, "auto_knowledge": False,
                })
                sid = f"CONSEQ_{fid}_{clk.get('id')}_{end_abs}"
                consequences.append({"id": sid, "day": end_abs, "status": "due", "reminder": True,
                                     "consequence_of": f"{fid}_{clk.get('id')}",
                                     "description": f"Consequência devida — {fac.get('name', fid)}: {clk.get('on_complete', '')}"})
                pending.append(f"Relógio cheio ({fid}/{clk.get('id')}): decidir o que isso muda na ficção (papel World)"
                               f"{canon_react(c, [fid])}"
                               f"; fica no recap como {sid} até o evento ou a decisão que a concretiza levar --fulfills {sid} "
                               f"(sem efeito além do que já se vê: um evento world que diga por quê, com --fulfills)")
        if changed:
            c.stage(f"entities/factions/{fid}.json", new)
        if (line := _no_successor(c, fid, new)):
            pending.append(line)

    # relógios dos poderes do mapa político (a ficha de poder: o on_complete é o "se ninguém impedir")
    pm = c.load_copy("world/political_map.json", {"powers": []})
    pchanged = False
    for p in pm.get("powers", []):
        clk = p.get("clock") or {}
        if clk.get("status") == "complete" or not clk.get("cadence_days") or clk.get("next_tick_day") is None:
            continue
        for n in _advance(clk, end_abs):
            pchanged = True
            report.append(f"⏰ {p.get('name')}: '{clk.get('name')}' {n}/{clk['segments']}")
        if int(clk["filled"]) >= int(clk["segments"]):
            clk["status"] = "complete"
            pchanged = True
            events.append({
                "type": "clock", "summary": f"Relógio cheio — {p.get('name')}: {clk.get('name')}. {clk.get('on_complete', '')}".strip(),
                "actors": [], "witnesses": [], "location": p.get("capital") if c.location(p.get("capital") or "") else None,
                "importance": 6, "offscreen": True, "faction": p.get("id"), "auto_knowledge": False,
            })
            sid = f"CONSEQ_{p.get('id')}_{end_abs}"
            consequences.append({"id": sid, "day": end_abs, "status": "due", "reminder": True,
                                 "consequence_of": p.get("id"),
                                 "description": f"Consequência devida — {p.get('name')}: {clk.get('on_complete', '')}"})
            pending.append(f"Relógio cheio ({p.get('id')}): o mundo muda sem o PC; decidir o que chega e por onde (papel World)"
                           f"; fica no recap como {sid} até o evento ou a decisão que a concretiza levar --fulfills {sid} "
                           f"(sem efeito além do que já se vê: um evento world que diga por quê, com --fulfills)")
    if pchanged:
        c.stage("world/political_map.json", pm)
    for p in pm.get("powers", []):
        if not (c.faction(p.get("id") or "") or {}).get("clocks") and (line := _no_successor(c, p.get("id"), {"name": p.get("name"), "clocks": [p.get("clock") or {}]},
                                                                         where=f"world/political_map powers[{p.get('id')}].clock")):
            pending.append(line)

    # relógios de fios
    threads = c.load_copy("threads.json", {"threads": []})
    tchanged = False
    for t in threads.get("threads", []):
        clk = t.get("clock") or {}
        if t.get("status") != "active" or not clk.get("cadence_days") or clk.get("next_tick_day") is None:
            continue
        # o lugar do fio já fechou ou rompeu pelo relógio dele: o do fio, que conta o mesmo, para (DEV-20261210-SL-69, klein:
        # o portal D de Gwanak fechou no dia 2, o fio seguiu ativo e o relógio dele deu a ruptura no dia 7)
        shut = [r for r in t.get("related") or [] if (loc := c.location(str(r))) and loc.get("type", "location") == "location"
                and (loc.get("closed") or (loc.get("clock") or {}).get("status") == "complete")]
        if shut:
            pending.append(f"Fio {t.get('id')} ('{t.get('title')}'): o lugar {', '.join(shut)} já fechou ou rompeu e o relógio do "
                           f"fio parou; resolva o fio (status) ou tire o lugar de related")
            continue
        for n in _advance(clk, end_abs):
            tchanged = True
            report.append(f"🧵 fio '{t.get('title')}' {n}/{clk['segments']}")
        if int(clk["filled"]) >= int(clk["segments"]) and t.get("status") == "active":
            t["status"] = "resolved"
            t["resolved_by"] = "clock"
            tchanged = True
            events.append({
                "type": "clock", "summary": f"Fio amadureceu sem o PC — {t.get('title')}: {t.get('on_complete', '')}".strip(),
                "actors": [], "witnesses": [], "location": None, "importance": 6, "offscreen": True, "auto_knowledge": False,
            })
            sid = f"CONSEQ_{t.get('id')}_{end_abs}"
            consequences.append({"id": sid, "day": end_abs, "status": "due", "reminder": True,
                                 "consequence_of": t.get("id"),
                                 "description": f"Consequência devida — {t.get('title')}: {t.get('on_complete', '')}"})
            pending.append(f"Fio {t.get('id')} completou: consequência natural, nunca punição (SM §38)"
                           f"{canon_react(c, t.get('related') or [])}"
                           f"; fica no recap como {sid} até o evento ou a decisão que a concretiza levar --fulfills {sid} "
                           f"(sem efeito além do que já se vê: um evento world que diga por quê, com --fulfills)")
    if tchanged:
        c.stage("threads.json", threads)

    # o que só o universo liga (opt_in, rules/world.json): o relógio do lugar e o agendado que volta
    ws = c.load_copy("agent_state/world.json", {"last_tick": None, "turns_since_npc_initiative": 0, "scheduled": []})
    knowledge += coalition.tick(c, end_abs, ws, events, report, title=False)  # a raide que parte antes de o lugar romper
    c.stage("agent_state/world.json", ws)
    opt_in.advance_place_clocks(c, end_abs, events, report, pending, consequences, _advance)

    # eventos agendados
    ws = c.load_copy("agent_state/world.json", {"last_tick": None, "turns_since_npc_initiative": 0, "scheduled": []})
    opt_in.recurring(c, ws, start_abs, end_abs, report)
    if skip:
        skip_block(c, ws, start_abs, end_abs, report, pending)
    before_rec = {s.get("id") for s in ws.get("scheduled", []) if s.get("recurring") and s.get("status") == "done"}
    _fire_scheduled(c, ws, end_abs, int(end_clock.get("minute", 0)), events, report, pending)
    pending += opt_in.recurring_pending(c, [s["recurring"] for s in ws.get("scheduled", [])
                                            if s.get("recurring") and s.get("status") == "done" and s.get("id") not in before_rec])
    for consequence in consequences:
        if not any(s.get("id") == consequence["id"] for s in ws.setdefault("scheduled", [])):
            ws["scheduled"].append(consequence)
    knowledge += coalition.tick(c, end_abs, ws, events, report)  # o portal do topo que abriu hoje, e o título (rules/coalition.json)
    knowledge += civic.tick(c, end_abs, ws, events, report)  # o governo de cada país que a campanha tocou (rules/civic.json)
    ws["last_tick"] = {"day": end_abs, "minute": end_clock.get("minute", 0)}
    c.stage("agent_state/world.json", ws)

    # rumores
    rumors = c.load_copy("world/rumors.json", {"rumors": []})
    rchanged = False
    for r in rumors.get("rumors", []):
        if r.get("retracted"):  # anulado por /retcon: não se espalha mais
            continue
        k, lines = deliver_rumor(r, end_abs)
        rchanged = rchanged or bool(k)
        knowledge += k
        report += lines
    if rchanged:
        c.stage("world/rumors.json", rumors)
    pending += fame_draw_due(c, rumors.get("rumors", []), ws, start_abs, end_abs)  # depois da entrega: o rumor de hoje abre a janela
    c.stage("agent_state/world.json", ws)

    # pendências que pedem decisão do agente
    pending += initiative_lines(c, initiative_due(c, end_abs, int(end_clock.get("minute", 0))), start_abs)
    pending += anomaly_reaction_due(c)
    pending += monopoly_reaction_due(c)
    pending += attraction_reaction_due(c)
    for qid, q in c.quests().items():
        if consequence := quest_deadline(q, end_abs):
            pending.append(f"Prazo vencido: quest {qid} ({consequence})")
    for cond in c.load("world/state.json", {"conditions": []}).get("conditions", []):
        if cond.get("until_day") is not None and int(cond["until_day"]) <= end_abs and not cond.get("expired"):
            pending.append(f"Condição terminou: {cond.get('id')} — marcar expired (papel World)")
    cal = c.universe.calendar()
    s_start = cal_mod.from_absolute(cal, start_abs)[1]
    s_end = cal_mod.from_absolute(cal, end_abs)[1]
    if s_start != s_end or end_abs - start_abs >= int(cal["days_per_season"]):
        pending.append("Troca de estação: ciclo de domínio/economia (rules/domain.json#season_cycle)")
    pace = R.world_pace(c.universe, c.meta.get("config"))
    per = int(pace["close_days"])
    if start_abs // per != end_abs // per:  # o fechamento do domínio no ritmo do mundo (rules/calendar.json#world_pace)
        for rel in c.listdir("world/domains"):
            dom = c.load(rel)
            pending.append(f"Período novo em {dom.get('id')} ({pace['close_name']}): fechar o que terminou "
                           f"(`domain <c> {dom.get('id')} --season --turn T…` + evento de domínio + relatórios das pastas)")
    pending += canon_queue_due(c, end_abs)
    if end_abs > start_abs:
        from .npc_sheet import tick_lines

        pending += tick_lines(c, start_abs, end_abs)  # a ficha viva anda sem o PC (rules/social.json#npc_sheet)
        routine_close(c, start_abs, end_abs, report)
        era_rise(c, end_abs, report)
    from .gifts import night_line
    if end_abs > start_abs and (pair := night_line(c, end_abs)):
        report.append(pair)
    return {"events": events, "knowledge": knowledge, "report": collapse_lines(report), "pending": collapse_lines(pending)}


def collapse_lines(lines: list[str]) -> list[str]:
    """O tick de muitos dias repetia a mesma linha (o skip de 900 dias deu 360 iguais e 8 ⏰ do mesmo relógio): a igual vira
    uma com (×N), e o mesmo relógio que andou vários segmentos, uma linha de/até. A ordem é a da primeira vez."""
    out: list[str] = []
    seen: dict[str, int] = {}
    count: dict[str, int] = {}
    for ln in lines:
        m = re.fullmatch(r"(⏰ .+) (\d+)/(\d+)", ln)
        key = f"{m[1]}/{m[3]}" if m else ln
        if key in seen:
            count[key] += 1
            if m:
                out[seen[key]] = re.sub(r"(\d+)(?:→\d+)?/(\d+)$", lambda x: f"{x[1]}→{m[2]}/{x[2]}", out[seen[key]])
            continue
        seen[key], count[key] = len(out), 1
        out.append(ln)
    return [ln + (f" (×{count[k]})" if count[k] > 1 and not re.search(r"→\d+/\d+$", ln) else "")
            for k, ln in zip(seen, out)]


def skip_block(c: Campaign, ws: dict, start_abs: int, end_abs: int, report: list[str], pending: list[str]) -> None:
    """O recorrente com ``skip_block`` (rules/world.json#recurring) se resolve em bloco no time.skip (decisão do autor de
    2026-12-27, o downtime do Blades in the Dark e do Xanathar's): as vezes que ele vence no skip saem feitas, o pagamento de
    cada uma rolado na faixa do rank do PC (economy.json#quest_rewards) e somado no dinheiro dele, e uma complicação rolada a
    cada every_days, que fica pendente para o World. O dado vai ao dice/log uma vez por janela (a recusa refeita não rola outra)."""
    from .dice import append_log, read_log, roll
    from .opt_in import world_rules

    pc_id = c.meta.get("player_character")
    pc = c.character(pc_id) or {}
    for rule in world_rules(c).get("recurring") or []:
        b = rule.get("skip_block")
        rows = [x for x in ws.get("scheduled", []) or [] if x.get("recurring") == rule["id"] and x.get("status") == "pending"
                and start_abs < int(x.get("day", 0)) <= end_abs]
        if not b or not rows:
            continue
        key = f"{rule['id']}:{start_abs}:{end_abs}"
        done = next((r for r in read_log(c.root).values() if r.get("kind") == "skip_block" and r.get("key") == key), None)
        if done is None:
            rank = str(functools.reduce(lambda d, k: d.get(k) if isinstance(d, dict) else None, b["rank_path"].split("."), pc))
            band = (c.universe.rules("economy").get("quest_rewards") or {}).get(rank) or [0, 0]
            lo = int(band[0] or 0)
            hi = int(band[1]) if band[1] is not None else lo
            pay = sum(lo + roll(f"1d{hi - lo + 1}")["total"] - 1 for _ in rows) if hi > lo else lo * len(rows)
            comp = b["complication"]
            every = int(comp["every_days"])
            hits = [min(end_abs, start_abs + i * every + every // 2) for i in range(max(1, math.ceil((end_abs - start_abs) / every)))
                    if roll(comp["die"])["total"] in comp["on"]]
            done = append_log(c.root, {"kind": "skip_block", "key": key, "rule": rule["id"], "n": len(rows), "rank": rank,
                                       "expr": f"{len(rows)}× faixa {rank}; {comp['die']} a cada {every} dias", "total": pay,
                                       "complications": hits})
        for x in rows:
            x["status"], x["skip_block"] = "done", True
        if done["total"] and pc_id:
            new = c.load_copy(c.character_path(pc_id))
            new.setdefault("money", {})["copper"] = int((new.get("money") or {}).get("copper") or 0) + int(done["total"])
            c.stage(c.character_path(pc_id), new)
        label = rule.get("label", rule["id"])
        report.append(f"🗂️ {label} no skip: {done['n']} vezes (dias {rows[0]['day']}–{rows[-1]['day']}), pagamento somado "
                      f"{done['total']} no dinheiro do PC ({done['n']} × a faixa {done['rank']} de economy.json#quest_rewards, "
                      f"dice/log), {len(done['complications'])} complicação(ões) ({done['expr'].split('; ')[1]}, "
                      f"{'/'.join(map(str, b['complication']['on']))} = complicação)")
        pending.extend(f"🗂️ complicação de {label} no skip, perto do dia {d}: {b['complication']['rule']}" for d in done["complications"])
        if b.get("fame"):
            pending.append(f"🗂️ {label}: {b['fame']} ({done['n']} vezes)")


def skip_queue_rows(c: Campaign, start_abs: int, end_abs: int) -> list[dict]:
    """O time.skip agenda a fila do cânone que atravessa (decisão do autor de 2026-12-27: o skip de 900 dias passou pelo
    Exame e pela invasão com a fila parada no 1º evento): do evento agendado, o próximo da ordem pelo interval dele, com o
    dado no dice/log, até o primeiro que cai depois do skip. Para no que o World decide: o que depende de um evento que caiu,
    o sem interval legível e o regime aberto. Devolve as linhas novas de agent_state/world.json#scheduled."""
    from .dice import append_log, read_log, roll
    from .validate import pc_took

    if (c.meta.get("config") or {}).get("canon_regime", "sincronizado") != "sincronizado":
        return []
    canon = c.universe.canon()
    queue = canon_queue(c)
    rows = {x.get("canon_queue"): x for x in c.load("agent_state/world.json", {}).get("scheduled", []) or [] if x.get("canon_queue")}
    log = read_log(c.root).values()
    pc, took = c.meta.get("player_character"), pc_took(c)
    out: list[dict] = []
    for r in queue:
        if r["id"] in rows:
            continue
        iv = _queue_interval(c, r)
        prev = rows.get(iv.get("from")) or {}
        base = c.meta.get("start_day") if iv.get("from") == "marco" else prev.get("day")
        m = re.fullmatch(r"\s*(\d+)\s*(?:[–-]\s*(\d+))?\s*", str(iv.get("dias", "")))
        if not isinstance(base, int) or not m or prev.get("status") == "cancelled" \
                or any((rows.get(q) or {}).get("status") == "cancelled" for q in r.get("requires") or []):
            break
        lo, hi = int(m[1]), int(m[2] or m[1])
        done = next((x for x in log if x.get("kind") == "skip_queue" and x.get("queue") == r["id"]), None)
        if done is None and hi > lo:
            done = append_log(c.root, {"kind": "skip_queue", "queue": r["id"], "expr": f"1d{hi - lo + 1}",
                                       "total": roll(f"1d{hi - lo + 1}")["total"]})
        day = int(base) + lo + (int(done["total"]) - 1 if done else 0)
        if day > end_abs:
            break
        mine = r.get("protagonist") in took
        rows[r["id"]] = row = {
            "id": f"SCH_{r['id']}", "day": day, "status": "pending", "canon_queue": r["id"],
            "description": f"{r['name']} (fila do cânone, agendado pelo skip: {iv['from']} + {lo}{f'–{hi}' if hi > lo else ''} dias"
                           f"{', ' + iv['nota'] if iv.get('nota') else ''})",
            "event": {"type": "world", "importance": 8, "summary": r.get("summary") or r["name"], **({"actors": [pc]} if mine and pc else {})},
            **({"waits_pc": True} if mine and pc else {})}
        out.append(row)
    return out


def skip_stop(c: Campaign, start_abs: int, end_abs: int, new_rows: list[dict]) -> tuple[int, str] | None:
    """O primeiro dia do skip que é do PC (decisão do autor de 2026-12-27, 'o skip para sozinho'): o agendado com ele em
    event.actors ou na agenda dele, o evento da fila cujo protagonista ele substitui e o prazo da quest aberta. Devolve
    (dia, porquê) ou None; o de hoje ainda pendente também conta (o skip recusa: o turno de hoje o joga)."""
    from .validate import pc_took

    pc, took, canon = c.meta.get("player_character"), pc_took(c), c.universe.canon()
    found: list[tuple[int, str]] = []
    for x in [*(c.load("agent_state/world.json", {}).get("scheduled", []) or []), *new_rows]:
        d = x.get("day")
        if x.get("status") in ("done", "cancelled") or not isinstance(d, int) or not start_abs <= d <= end_abs:
            continue
        if pc in ((x.get("event") or {}).get("actors") or []) or x.get("agenda") \
                or (canon.get(x.get("canon_queue") or "") or {}).get("protagonist") in took:
            found.append((d, f"{x.get('id')}: {x.get('description')}"))
    for qid, q in c.quests().items():
        d = q.get("deadline_day")
        if q.get("status") in ("open", "accepted") and isinstance(d, int) and start_abs <= d <= end_abs:
            found.append((d, f"prazo da quest {qid}"))
    return min(found) if found else None


def _queue_when(c: Campaign, ws: dict, r: dict) -> str:
    """O dia do evento da fila pelo interval do cânone ({from: <id da fila>|marco, dias: N | "a–b"}): do dia em que o anterior
    foi agendado, ou do marco (o dia em que a campanha nasceu, campaign.json#start_day). Sem interval legível, o World dá o dia."""
    iv = _queue_interval(c, r)
    rows = {s.get("canon_queue"): s for s in ws.get("scheduled", []) or [] if s.get("canon_queue")}
    gone = [q for q in [iv.get("from"), *(r.get("requires") or [])] if (rows.get(q) or {}).get("status") == "cancelled"]
    if gone:  # o anterior caiu: a data e o próprio evento são decisão do World, com o porquê
        return (f"só se ainda fizer sentido, porque depende de {', '.join(gone)}, que caiu: cancelled com o porquê, ou o que "
                f"mudou no lugar dele, com dia e porquê ")
    base = c.meta.get("start_day") if iv.get("from") == "marco" else (rows.get(iv.get("from")) or {}).get("day")
    m = re.fullmatch(r"\s*(\d+)\s*(?:[–-]\s*(\d+))?\s*", str(iv.get("dias", "")))
    if base is None or not m:
        return "com dia e porquê "
    lo, hi = int(m[1]), int(m[2] or m[1])
    played = (f"; o dia já passou: se a mesa o jogou, o agendado vai com status done e fulfilled_by <E… do evento> "
              if int(base) + hi < c.today() else " ")  # achado shaka T000090: a fila_01 jogada no dia 9 não tinha como sair
    if lo == hi:
        return f"no dia {int(base) + lo} ({iv['from']} + {lo} dias, rules do cânone: interval){played}"
    return f"entre os dias {int(base) + lo} e {int(base) + hi} (roll --why 1d{hi - lo + 1}, somar {int(base) + lo - 1}){played}"


def _queue_how(c: Campaign, r: dict) -> str:
    """Como o evento chega: notícia, ou, quando o protagonista dele é a figura cujo lugar o PC ocupa
    (config.pc_no_lugar_de), o evento é do PC."""
    from .validate import pc_took
    if r.get("protagonist") and r["protagonist"] in pc_took(c):
        return (f"é evento do PC, no lugar de {r['protagonist']} (config.pc_no_lugar_de): o agendado leva o PC em event.actors e o "
                f"local, e chega a ele como cena, missão ou convocação, que pode ir ao menu e ser recusada; sem a parte do PC, "
                f"sai o plausível pelos NPCs e pelo dado, nunca o canônico de graça")
    return "chega como notícia, nunca como menu ou chamado"


def canon_queue_due(c: Campaign, day: int) -> list[str]:
    """Demiurgus T-001 e T-013: a fila datada do cânone (registros ``queue_event``) e os geradores do regime aberto
    (``generator``) do universo. O cânone dá o ano e a ordem, nunca o dia: o tick só lembra o World do que o ano já traz e
    ainda não está na agenda (``scheduled[].canon_queue``) nem no relógio (``clocks[].generator``); quem agenda dá a data e o
    porquê, e chega como notícia, nunca como menu nem chamado. Sem os registros no universo (o MT), nada."""
    canon = c.universe.canon()
    queue = canon_queue(c)
    gens = [r for r in canon.values() if r.get("type") == "generator"]
    if not queue and not gens:
        return []
    year = int(canon_year(c, day))
    ws = c.load("agent_state/world.json", {})
    have = {s.get("canon_queue") for s in ws.get("scheduled", []) or []}
    out = []
    regime = (c.meta.get("config") or {}).get("canon_regime", "sincronizado")
    # o ano só barra o evento sem interval do anterior já agendado: com ele, a ordem e o intervalo dão o dia
    nxt = [r for r in queue if r["id"] not in have and (r.get("year", 0) <= year or _queue_interval(c, r).get("from") in have)]
    if regime == "sincronizado" and nxt:
        r = nxt[0]
        out.append(f"📜 fila do cânone, ano {r.get('year')}: {r['name']} ({r['id']}) ainda não está na agenda: o World a agenda "
                   f"{_queue_when(c, ws, r)}(scheduled canon_queue: {r['id']}); {_queue_how(c, r)}; se o estado o tornou "
                   f"impossível, o agendado vai sem dia, com status cancelled e o porquê na description, e a fila anda")
    if regime == "aberto":
        clocks = {k.get("generator") for f in c.factions().values() for k in f.get("clocks", []) or []}
        miss = [g["name"] for g in gens if g["id"] not in clocks]
        if miss:
            out.append(f"⚙️ regime aberto: geradores sem relógio ({', '.join(miss[:4])}): o World os põe como relógio de facção "
                       f"(clocks[].generator); nunca menu")
    return out
