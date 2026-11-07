"""Grimório da Alma pelo catálogo (SM XI-4; rules/origins.json#grimoire; recado nº 32 do Designer, decisões do autor de
2026-11-07). Opt-in da ficha (mechanics do traço), como o resto do poder com número.

- ``memorize_on_sight``: o portador grava em ``abilities.grimoire[]`` o que VIU ser usado (evento com ele e o autor).
- ``memorize_unseen``: entra também o rápido, escondido ou interrompido (o Mestre atesta; o engine só sabe do evento).
- aprender: técnica com ``source: grimorio:<name>`` só se a entrada existe, e gasta 1 marco de treino da arte dela.
- ``understood_control_immune``: controle já no grimoire (``control: true``) não pega mais no portador.
"""

from __future__ import annotations

import re

from . import rules as R
from .outside_powers import trait_with

GRIM = "abilities.grimoire"
CONTROL_PATHS = ("conditions", "stats.attributes.", "abilities.disciplines.", "abilities.sword.rank", "abilities.traits", "abilities.heritage")


def rules(u) -> dict:
    return u.rules("origins").get("grimoire") or {}


def entries(ch: dict | None) -> list[dict]:
    return [g for g in ((ch or {}).get("abilities") or {}).get("grimoire") or [] if isinstance(g, dict)]


def entry(ch: dict | None, name: str) -> dict | None:
    key = R.fold(name or "")
    return next((g for g in entries(ch) if R.fold(g.get("name") or "") == key), None)


def _event(c, turn: dict, ref) -> dict | None:
    """O evento citado: '@n' do turno ou o E… do ledger."""
    if isinstance(ref, str) and re.fullmatch(r"@\d+", ref):
        evs = turn.get("events") or []
        i = int(ref[1:])
        return evs[i] if i < len(evs) else None
    for rel in c.listdir("events"):
        for ev in c.load(rel).get("events", []) or []:
            if ev.get("id") == ref:
                return ev
    return None


def learned_art(after: dict, tech: dict) -> str | None:
    """A arte de uma técnica nova com source grimorio:<name> (o gasto de treino dela), ou None."""
    src = str(tech.get("source") or "")
    if not src.startswith("grimorio:"):
        return None
    g = entry(after, src.split(":", 1)[1].strip())
    return (g or {}).get("art")


def check_sheet(c, rep, rel: str, before: dict, after: dict, ops: list[dict], turn: dict) -> None:
    u = c.universe
    cid = after.get("id") or rel.rsplit("/", 1)[-1][:-5]
    old = {R.fold(g.get("name") or "") for g in entries(before)}
    new = [g for g in entries(after) if R.fold(g.get("name") or "") not in old]
    trait, _ = trait_with(u, after, "memorize_on_sight")
    if new and not trait:
        rep.error("GRIMOIRE_NO_TRAIT", f"{rel}: abilities.grimoire exige traço com mechanics.memorize_on_sight (rules/origins.json#grimoire)")
        return
    for g in new:
        missing = [k for k in ("name", "art", "from", "event") if not g.get(k)]
        if missing:
            rep.error("GRIMOIRE_UNSEEN", f"{rel}: entrada '{g.get('name')}' sem {', '.join(missing)}: {{name, art, rank, from, event, "
                                         f"control?}} (rules/origins.json#grimoire.record)")
            continue
        ev = _event(c, turn, g["event"])
        saw = ev is not None and cid in (ev.get("witnesses") or []) + (ev.get("actors") or []) and g["from"] in (ev.get("actors") or [])
        if not saw:
            rep.error("GRIMOIRE_UNSEEN", f"{rel}: '{g['name']}' de {g['from']} pelo {g['event']}: o evento precisa ter {cid} em witnesses "
                                         f"ou actors e {g['from']} em actors — só entra o que ele viu ser usado "
                                         f"(rules/origins.json#grimoire.record)")
    known = {t.get("name") for t in (before.get("abilities") or {}).get("techniques") or [] if isinstance(t, dict)}
    for t in (after.get("abilities") or {}).get("techniques") or []:
        if not isinstance(t, dict) or t.get("name") in known or not str(t.get("source") or "").startswith("grimorio:"):
            continue
        name = str(t["source"]).split(":", 1)[1].strip()
        if entry(after, name) is None:
            rep.error("GRIMOIRE_UNKNOWN", f"{rel}: técnica '{t.get('name')}' com source grimorio:{name}, que não está em abilities.grimoire "
                                          f"(memorizar vem antes de aprender; rules/origins.json#grimoire.learn)")
    _check_control(c, rep, rel, before, after, ops)


def _check_control(c, rep, rel: str, before: dict, after: dict, ops: list[dict]) -> None:
    """Controle já entendido (no grimoire de ANTES do turno, control: true) não pega no portador imune."""
    immune, _ = trait_with(c.universe, after, "understood_control_immune")
    if not immune:
        return
    understood = {R.fold(g.get("name") or ""): g for g in entries(before) if g.get("control")}
    if not understood:
        return
    hits = []
    for o in ops:
        path = str(o.get("path") or "")
        if not path.startswith(CONTROL_PATHS) or (path.startswith("conditions") and o.get("op") == "remove"):
            continue  # tirar condição não é controle
        names = [p.strip().split(":", 1)[1] for p in str(o.get("reason") or "").split(";") if p.strip().startswith("tecnica:")]
        value = o.get("value")
        if isinstance(value, dict) and value.get("source"):
            names.append(str(value["source"]).removeprefix("tecnica:"))
        hits += [understood[R.fold(n)] for n in names if R.fold(n) in understood]
    old_c = {str(x) for x in before.get("conditions") or []}
    for x in after.get("conditions") or []:  # a condição posta por set da lista inteira também conta
        if isinstance(x, dict) and str(x) not in old_c and R.fold(str(x.get("source") or "").removeprefix("tecnica:")) in understood:
            hits.append(understood[R.fold(str(x["source"]).removeprefix("tecnica:"))])
    for g in {id(h): h for h in hits}.values():
        rep.error("GRIMOIRE_CONTROL_IMMUNE", f"{rel}: '{g['name']}' já está no Grimório de {after.get('id')} (entendida pelo "
                                             f"{g.get('event')}): o controle escorrega nele e não pega — tire a op e narre o efeito "
                                             f"sem efeito (rules/origins.json#grimoire.control; {immune.get('name')})")


def resolve_refs(c, turn: dict, event_ids: list[str]) -> None:
    """O '@n' do event de uma entrada nova vira o E… que o apply deu ao evento do turno."""
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        if not rel.startswith("entities/characters/") or not str(o.get("path") or "").startswith(GRIM):
            continue
        doc = c.load_copy(rel)
        changed = False
        for g in entries(doc):
            ref = g.get("event")
            if isinstance(ref, str) and re.fullmatch(r"@\d+", ref) and int(ref[1:]) < len(event_ids):
                g["event"] = event_ids[int(ref[1:])]
                changed = True
        if changed:
            c.stage(rel, doc)


def hint(c, prev: dict | None, present: list[str]) -> list[str]:
    """📖 no turn new: o portador em cena e check ou attack de outra pessoa no turno anterior (rules/origins.json#grimoire.hint)."""
    if not prev:
        return []
    out = []
    for cid in present or []:
        ch = c.character(cid)
        t, _ = trait_with(c.universe, ch, "memorize_on_sight")
        if not t:
            continue
        others = sorted({r.get("actor") for r in prev.get("rolls") or [] if r.get("actor") not in (None, cid)
                         and (r.get("attack") or r.get("dc") is not None)
                         and not (c.character(r.get("actor")) or {}).get("monster")})  # fera não tem técnica nomeada
        if others:
            out.append(f"📖 {t.get('name')} de {cid}: técnica, feitiço ou forma de escola que {', '.join(others[:4])} usou diante dele "
                       f"entra em abilities.grimoire no mesmo turno ({{name, art, rank, from, event}}; controle: control true; "
                       f"rules/origins.json#grimoire)")
    return out
