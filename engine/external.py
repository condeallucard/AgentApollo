"""Cena externa: a cena íntima jogada em outro agente, com o mundo parado (decisão do autor, 2026-11-14).

O outro agente rodou o tick, mexeu em NPC de fora da cena e no desejo das NPCs (achado don_asura T000077: o 🌑 levou ao
oráculo «há no quarto da Ala do Herdeiro a gangue…?»). `session external` abre; enquanto aberta, o apply recusa o que não é
da cena (EXTERNAL_SCOPE). `session return` fecha e lista o que mudou, para o Mestre da mesa revisar e corrigir."""
from __future__ import annotations

from .campaign import Campaign
from .errors import EngineError

PATH = "memory/external_scene.json"
WORLD_INTENTS = ("world.", "time.", "creation.")


def current(c: Campaign) -> dict | None:
    return c.load(PATH, None) if c.exists(PATH) else None


def scope(c: Campaign, ext: dict) -> set[str]:
    patron = (c.meta.get("config") or {}).get("patron")
    return set(ext.get("with") or []) | {c.meta.get("player_character")} | ({patron["id"]} if isinstance(patron, dict) and patron.get("id") else set())


def open_scene(c: Campaign, with_ids: list[str]) -> dict:
    if current(c):
        raise EngineError("EXTERNAL_OPEN", f"a cena externa com {', '.join(current(c)['with'])} já está aberta: feche com session return")
    missing = [w for w in with_ids if not c.character(w)]
    if not with_ids or missing:
        raise EngineError("BAD_ARGS", f"--with pede as fichas de quem está na cena (sem ficha: {', '.join(missing) or 'ninguém'})")
    ext = {"with": with_ids, "from_turn": f"T{int(c.meta['counters']['turn']):06d}", "clock": dict(c.clock)}
    c.write_now(PATH, ext)
    return ext


def brief(c: Campaign) -> str | None:
    """A linha do turn new e do recap enquanto a cena externa está aberta."""
    ext = current(c)
    if not ext:
        return None
    return (f"🔞 Cena externa aberta desde {ext['from_turn']} com {', '.join(ext['with'])}: só a cena com quem está nela, em beats; "
            f"o mundo para (sem tick nem virada de dia, sem NPC de fora, agenda, rumor, fio ou NPC nova; EXTERNAL_SCOPE). O jogador "
            f"que pede a cena (/externa) segue nela; o que pede para continuar a mesa (continuar, /continuar) a fecha: rode "
            f"`session return {c.root.name}` antes do menu, revise e corrija o que mudou")


def check_turn(c: Campaign, turn: dict, rep, crosses_day: bool) -> None:
    ext = current(c)
    if not ext:
        return
    inside = scope(c, ext)
    tail = f"a cena externa com {', '.join(ext['with'])} só grava a cena (session return {c.root.name} fecha e o mundo volta)"
    out: list[str] = []
    itype = (turn.get("intent") or {}).get("type") or ""
    if itype.startswith(WORLD_INTENTS):
        out.append(f"turno {itype}")
    if crosses_day:
        out.append("o dia vira (o tick do mundo)")
    owners = {"entities/characters/", "agent_state/", "relationships/", "knowledge/"}
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        who = next((rel[len(p):].removesuffix(".json") for p in owners if rel.startswith(p)), None)
        if o.get("op") == "create" or who not in inside:
            out.append(f"op {o.get('op')} em {rel}")
    out += [f"decisão de {d.get('npc')}" for d in turn.get("npc_decisions") or [] if d.get("npc") not in inside]
    out += [f"conhecimento de {k.get('holder')}" for k in turn.get("knowledge_changes") or [] if k.get("holder") not in inside]
    for e in turn.get("events") or []:
        extra = set(e.get("actors") or []) | set(e.get("witnesses") or [])
        if e.get("offscreen") or extra - inside:
            out.append(f"evento com {', '.join(sorted(extra - inside)) or 'fora de cena'}")
    out += [f"fato sobre {', '.join(f.get('about') or []) or 'o mundo'}" for f in turn.get("facts") or []
            if not f.get("about") or set(f["about"]) - inside]
    out += ["rumor" for _ in turn.get("rumors") or []]
    if out:
        rep.error("EXTERNAL_SCOPE", f"fora da cena: {'; '.join(dict.fromkeys(out))}; {tail}")


def _short(v, n: int = 140) -> str:
    s = v if isinstance(v, str) else str(v)
    return s if len(s) <= n else s[: n - 1] + "…"


def return_scene(c: Campaign) -> dict:
    from .validate import state_seal_issues

    ext = current(c)
    if not ext:
        raise EngineError("EXTERNAL_CLOSED", "nenhuma cena externa aberta")
    turns = sorted((t for t in (c.load(r) for r in c.listdir("turns")) if t.get("status") == "applied"
                    and str(t.get("turn")) >= ext["from_turn"]), key=lambda t: t["turn"])
    rows = []
    for t in turns:
        lines = [f"op {o.get('op')} {o.get('file')} {o.get('path') or ''} = {_short(o.get('value'))}".rstrip(" =")
                 for o in t.get("state_changes") or []]
        lines += [f"sabe {k.get('holder')}: {_short((k.get('item') or {}).get('belief', ''))}" for k in t.get("knowledge_changes") or []]
        lines += [f"decide {d.get('npc')}: {_short(d.get('decision'))}" for d in t.get("npc_decisions") or []]
        lines += [f"evento: {_short(e.get('summary'))}" for e in t.get("events") or []]
        lines += [f"fato: {_short(f.get('statement'))}" for f in t.get("facts") or []]
        rows.append({"turn": t["turn"], "input": _short(t.get("player_input") or "", 100),
                     "minutes": int((t.get("time") or {}).get("advance_minutes") or 0), "changes": lines})
    edited = state_seal_issues(c)
    c.remove_now(PATH)
    return {"with": ext["with"], "from_turn": ext["from_turn"], "turns": rows, "edited_outside": edited}


def return_text(res: dict) -> str:
    out = [f"↩️  Cena externa com {', '.join(res['with'])} fechada ({len(res['turns'])} turno(s) desde {res['from_turn']}). "
           f"O mundo volta: o agendado e a iniciativa que venceram durante ela saem no próximo turno com tempo."]
    for r in res["turns"]:
        out.append(f"• {r['turn']} (+{r['minutes']} min) «{r['input']}»")
        out += [f"    - {line}" for line in r["changes"]] or ["    - (nada gravado)"]
    if res["edited_outside"]:
        out.append(f"⚠️ Editado por fora do engine: {', '.join(res['edited_outside'])} (STATE_EDITED_OUTSIDE no próximo turn new)")
    out.append("Revise contra a ficha e o que a cena mostrou, e corrija pelo turno ou pelo fix: o íntimo e o desejo (intimate, "
               "desire_line; temperamento, fetiche e desire_match são do dado), o vínculo (sobe um por vez), o conhecimento de quem "
               "não viu e a narração que falta no estado.")
    return "\n".join(out)
