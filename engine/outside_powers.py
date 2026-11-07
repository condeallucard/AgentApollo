"""Poder de outra obra com número (rules/combat.json#outside_powers; rules/combat.json#outside_powers.limits).

Recado nº 27 do Designer e decisões do autor de 2026-11-06 (achado dante T000161: o Milagre só na prosa, o golpe seguinte
igual). Tudo é opt-in da ficha (mechanics do traço), como a barreira sempre ligada: nenhum traço do catálogo liga isso.

- ``grows_when_hurt``: degraus pelo dano levado no encontro (+dados e +acerto, sem teto; o encontro fechado zera).
- ``revives_at_zero``: o PV volta ao máximo no 0; sem injuries; só sai pelo limite.
- ``wounds_on_touch``: quem toca a lâmina leva ⌈1,5 × o dano do próprio contato⌉.
- ``adapts_to_sources``: a fonte gravada fere à metade, para sempre.
- ``copies_on_touch``: copia rank e técnica até o de quem tocou.
- ``limits``: o limite só vale citado por quem sabe AQUELE limite.
"""

from __future__ import annotations

import math

from . import rules as R

ENCOUNTER = "world/encounter.json"
HP = "stats.hp.current"


def rules(u) -> dict:
    return u.rules("combat").get("outside_powers") or {}


def trait_with(u, ch: dict | None, key: str) -> tuple[dict | None, object]:
    """Primeiro traço de ``ch`` que declara ``mechanics.<key>`` (e o valor)."""
    for t in ((ch or {}).get("abilities") or {}).get("traits", []) or []:
        if isinstance(t, dict):
            v = R.trait_mechanics(u, t).get(key)
            if v:
                return t, v
    return None, None


def limits_of(u, ch: dict | None) -> list[tuple[dict, dict]]:
    """(traço, limite) de cada limite declarado nos traços de ``ch``."""
    out = []
    for t in ((ch or {}).get("abilities") or {}).get("traits", []) or []:
        if isinstance(t, dict):
            out += [(t, lim) for lim in R.trait_mechanics(u, t).get("limits") or [] if isinstance(lim, dict) and lim.get("id")]
    return out


# ── reason roll:<ids>[*M][/N] ────────────────────────────────────────────────────────────────────────────────────────
def parse_roll_reason(reason: str) -> tuple[list[str], int, int, bool] | None:
    """roll:r1+r2 · roll:r1/2 (metade, para baixo) · roll:r1*3/2 (fator, para cima). None se não é roll: ou o formato quebra."""
    if not str(reason or "").startswith("roll:"):
        return None
    spec, _, div = reason[len("roll:"):].partition("/")
    spec, _, mul = spec.partition("*")
    ids = [x for x in spec.split("+") if x]
    if not ids or (div and not div.isdigit()) or div == "0" or (mul and not mul.isdigit()) or mul == "0":
        return None
    return ids, int(mul or 1), int(div or 1), bool(mul)


def roll_expected(totals: dict, ids: list[str], mul: int, div: int, ceil: bool) -> int:
    s = max(0, sum(int(totals[x]) for x in ids)) * mul
    return -(-s // div) if ceil else s // div


def op_damage(turn: dict, op: dict) -> int:
    """Dano que a operação de PV representa: o que o dado citado rolou (o excesso que parou em 0 também é dano levado),
    senão o valor."""
    v = op.get("value")
    if op.get("op") != "inc" or not isinstance(v, (int, float)) or v >= 0:
        return 0
    parsed = parse_roll_reason(op.get("reason") or "")
    totals = {r.get("id"): r.get("total") for r in turn.get("rolls", []) or [] if r.get("id")}
    if parsed and all(totals.get(x) is not None for x in parsed[0]):
        return max(-int(v), roll_expected(totals, *parsed))
    return -int(v)


def opens_encounter(o: dict) -> bool:
    """A operação abre um encontro: o arquivo inteiro (create, ou o set antigo do objeto com participants) ou, nos turnos
    de antes da leva 99, o set campo a campo do id ou do active true (dante T000161, T000183; hoje o apply recusa,
    ENCOUNTER_PIECEWISE)."""
    if o.get("file") != ENCOUNTER or o.get("op") not in ("create", "set"):
        return False
    v, path = o.get("value"), o.get("path")
    return (isinstance(v, dict) and bool(v.get("participants")) and not path) or path == "id" or (path == "active" and v is True)


def _starts_encounter(turn: dict) -> bool:
    return any(opens_encounter(o) for o in turn.get("state_changes", []) or [])


def encounter_hurt(c, turn_id: str | None, cid: str) -> int:
    """Dano levado por ``cid`` no encontro ativo: do turno que o abriu até o proposto. Encontro fechado = 0."""
    from .apply import turn_rel

    current = c.load(turn_rel(c, turn_id), {}) if turn_id else {}
    enc = c.load(ENCOUNTER, {}) or {}
    file = f"entities/characters/{cid}.json"
    hurt = lambda t: sum(op_damage(t, o) for o in t.get("state_changes", []) or []  # noqa: E731
                         if o.get("file") == file and o.get("path") == HP)
    total = hurt(current)
    if _starts_encounter(current):
        return total
    if not enc.get("active"):
        return 0
    for rel in reversed(c.listdir("turns")):
        t = c.load(rel)
        if t.get("status") != "applied" or (turn_id and t.get("turn") == turn_id):
            continue
        total += hurt(t)
        if _starts_encounter(t):
            break
    return total


def growth(c, turn_id: str | None, cid: str, ch: dict) -> tuple[dict | None, int]:
    """(traço, degraus) do grows_when_hurt de ``cid`` agora."""
    t, _ = trait_with(c.universe, ch, "grows_when_hurt")
    if not t:
        return None, 0
    cfg = rules(c.universe).get("grows_when_hurt") or {}
    step = max(1, math.floor(int(ch["stats"]["hp"]["max"]) * float(cfg.get("step_hp_fraction", 0.25))))
    return t, encounter_hurt(c, turn_id, cid) // step


def contained(ch: dict | None) -> str | None:
    """O limite (traço:limite) que contém ``ch`` agora, se houver."""
    for x in (ch or {}).get("conditions", []) or []:
        if isinstance(x, dict) and x.get("id") == "contido":
            return x.get("limit") or "contido"
    return None


def knows_limit(c, actor: str, fact: str) -> str | None:
    """Id do knowledge item de ``actor`` com ``limit == fact``; o PC decide pelo jogador (AGENTS §13.6) e não precisa."""
    if actor == c.meta.get("player_character"):
        return "PC"
    for item in (c.load(f"knowledge/{actor}.json", {}) or {}).get("items", []) or []:
        if isinstance(item, dict) and item.get("limit") == fact and not item.get("retracted"):
            return item.get("id")
    return None


# ── apply: garantias no ponto de uso ─────────────────────────────────────────────────────────────────────────────────
def check_sheet(c, rep, rel: str, before: dict | None, after: dict, ops: list[dict], turn: dict, intent_type: str) -> None:
    """Milagre (PV 0, injuries), limites (contido, morte) e cópia, na ficha que o turno muda."""
    u = c.universe
    if not isinstance(after, dict) or not rel.startswith("entities/characters/") or intent_type.startswith("meta.retcon"):
        return
    cid = after.get("id") or rel.rsplit("/", 1)[-1][:-5]
    reasons = [str(o.get("reason") or "") for o in ops]
    revive, _ = trait_with(u, after, "revives_at_zero")
    if revive and before is not None:
        hp = (after.get("stats") or {}).get("hp") or {}
        if after.get("status", "alive") == "alive" and int(hp.get("current", 1)) <= 0:
            rep.error("MIRACLE_REVIVES", f"{rel}: {revive.get('name')} — o dano nunca derruba: o PV volta ao máximo no mesmo turno "
                                         f"(op inc {cid} {HP} +{hp.get('max')} --reason renasce:{revive.get('id')}; "
                                         f"rules/combat.json#outside_powers.revives_at_zero)")
        old = {json_key(x) for x in (before.get("injuries") or [])}
        if any(json_key(x) not in old for x in after.get("injuries") or []):
            rep.error("MIRACLE_REGROWS", f"{rel}: {revive.get('name')} — o que perde se refaz no clarão; a ficha não ganha injuries "
                                         f"(rules/combat.json#outside_powers.revives_at_zero)")
    for o in ops:
        r = str(o.get("reason") or "")
        if r.startswith("renasce:") and (revive or {}).get("id") != r.split(":", 1)[1]:
            rep.error("MIRACLE_REVIVES", f"{rel}: reason {r} sem traço revives_at_zero com esse id na ficha")
    lims = limits_of(u, after)
    if before is not None and lims:
        old_c = {json_key(x) for x in before.get("conditions") or []}
        new_contained = [x for x in after.get("conditions") or [] if isinstance(x, dict) and x.get("id") == "contido"
                         and json_key(x) not in old_c]
        if new_contained:
            _check_limit_use(c, rep, rel, cid, lims, reasons, want="condition")
        if before.get("status") != "dead" and after.get("status") == "dead" and any(lim.get("kills") for _, lim in lims):
            _check_limit_use(c, rep, rel, cid, lims, reasons, want="kills")
    if before is not None:
        _check_copy(c, rep, rel, before, after, reasons)


def json_key(x) -> str:
    import json

    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def _check_limit_use(c, rep, rel: str, cid: str, lims: list, reasons: list[str], want: str) -> None:
    used = [r for r in reasons if r.startswith("limite:")]
    fit = [(t, lim) for t, lim in lims if (lim.get("condition") == "contido" if want == "condition" else lim.get("kills"))]
    names = ", ".join(f"limite:<quem>:{t['id']}:{lim['id']}" for t, lim in fit)
    if not used:
        code = "LIMIT_ONLY" if want == "kills" else "LIMIT_REASON"
        rep.error(code, f"{rel}: {cid} só {'morre' if want == 'kills' else 'é contido'} pelo limite da ficha, com reason {names} "
                        f"(rules/combat.json#outside_powers.limits; o dano nunca contém)")
        return
    for r in used:
        actor, _, rest = r[len("limite:"):].partition(":")
        tid, _, lid = rest.partition(":")
        match = next(((t, lim) for t, lim in fit if t.get("id") == tid and lim.get("id") == lid), None)
        if match is None:
            rep.error("LIMIT_REASON", f"{rel}: {r} não é limite da ficha de {cid} para isso (vale: {names})")
            continue
        only = match[1].get("only")
        if only and actor != only:
            rep.error("LIMIT_ONLY", f"{rel}: {match[0].get('name')} — {match[1].get('means') or lid} só por {only}, não por {actor}")
            continue
        if not c.entity_exists(actor):
            rep.error("REF", f"{rel}: {r}: quem age ({actor}) não existe")
            continue
        if not only and not knows_limit(c, actor, f"{cid}:{tid}:{lid}"):
            rep.error("LIMIT_UNKNOWN", f"{rel}: {actor} não sabe o limite {cid}:{tid}:{lid}. Poder de outra obra não se deduz aqui: "
                                       f"o fato vem de ver AQUELE limite funcionar ou de ouvir de quem sabe "
                                       f"(knowledge com limit; rules/combat.json#outside_powers.limits)")


def _check_copy(c, rep, rel: str, before: dict, after: dict, reasons: list[str]) -> None:
    u = c.universe
    copies = [p.strip().split(":", 1)[1].strip() for r0 in reasons for p in r0.split(";") if p.strip().startswith("copia:")]
    ab0, ab1 = before.get("abilities") or {}, after.get("abilities") or {}
    old_t = {t.get("name") for t in ab0.get("techniques") or [] if isinstance(t, dict)}
    new_tech = [t for t in ab1.get("techniques") or [] if isinstance(t, dict) and t.get("name") not in old_t
                and str(t.get("source") or "").startswith("copia:")]
    if not copies and not new_tech:
        return
    if not trait_with(u, after, "copies_on_touch")[0]:
        rep.error("COPY_NO_TRAIT", f"{rel}: cópia (copia:<id>) exige traço com mechanics.copies_on_touch "
                                   f"(rules/combat.json#outside_powers.copies_on_touch)")
        return
    for src in copies:
        other = c.character(src)
        if other is None:
            rep.error("REF", f"{rel}: copia:{src} — ficha inexistente")
            continue
        oab = other.get("abilities") or {}
        pairs = [("espada", (ab0.get("sword") or {}).get("rank"), (ab1.get("sword") or {}).get("rank"), (oab.get("sword") or {}).get("rank"))]
        pairs += [(d, (ab0.get("disciplines") or {}).get(d), r, (oab.get("disciplines") or {}).get(d))
                  for d, r in (ab1.get("disciplines") or {}).items()]
        for art, old, new, top in pairs:
            if new and new != old and (not top or u.rank_index(new) > u.rank_index(top)):
                rep.error("COPY_ABOVE", f"{rel}: {art} → {new} por copia:{src}, que tem {top or 'nada'} — a cópia vai até o "
                                        f"nível do que tocou (rules/combat.json#outside_powers.copies_on_touch)")
    for t in new_tech:
        src = str(t["source"]).split(":", 1)[1].strip()
        names = {x.get("name") for x in ((c.character(src) or {}).get("abilities") or {}).get("techniques") or [] if isinstance(x, dict)}
        if t.get("name") not in names:
            rep.error("COPY_UNKNOWN", f"{rel}: técnica '{t.get('name')}' com source copia:{src}, que não a tem na ficha")


def copy_reasons(reasons: list[str]) -> bool:
    """A promoção por cópia substitui o feito de demonstração (só nessa cópia; COPY_ABOVE confere o teto)."""
    return any(p.strip().startswith("copia:") for r in reasons for p in r.split(";"))


def check_limit_fact(c, rep, where: str, holder: str, item: dict) -> None:
    """Knowledge item com ``limit``: só se vê ou se ouve de quem sabe (rules/combat.json#outside_powers.limits)."""
    fact = str(item.get("limit") or "")
    if not fact:
        return
    bearer, _, rest = fact.partition(":")
    tid, _, lid = rest.partition(":")
    ch = c.character(bearer)
    if not any(t.get("id") == tid and lim.get("id") == lid for t, lim in limits_of(c.universe, ch)):
        rep.error("LIMIT_FACT_SOURCE", f"{where}: limit '{fact}' não é limite de traço da ficha de {bearer} (portador:traço:limite)")
        return
    src = item.get("source")
    origin = holder in (bearer, c.meta.get("player_character"))
    if src == "witnessed" and not item.get("event") and not origin:
        rep.error("LIMIT_FACT_SOURCE", f"{where}: ver o limite pede o event em que AQUELE limite funcionou na frente de {holder}")
    elif src == "told":
        via = str(item.get("via") or "")
        if not (via in (bearer, c.meta.get("player_character")) or knows_limit(c, via, fact)):
            rep.error("LIMIT_FACT_SOURCE", f"{where}: {via or 'ninguém'} não sabe o limite {fact}: só ouve quem conta quem já sabe")
    elif src == "canon" and not origin:
        rep.error("LIMIT_FACT_SOURCE", f"{where}: limite de outra obra de origem (canon) só no portador e no PC")
    elif src not in ("witnessed", "told", "canon"):
        rep.error("LIMIT_FACT_SOURCE", f"{where}: o limite de um poder de outra obra não se deduz aqui ({src}): só vendo AQUELE limite "
                                       f"ou ouvindo de quem sabe (rules/combat.json#outside_powers.limits)")


# ── traço novo com número ────────────────────────────────────────────────────────────────────────────────────────────
def trait_issues(u, trait: dict) -> tuple[list[str], list[str]]:
    """(chaves fora do vocabulário, o que falta) do traço (rules/origins.json#trait_mechanics)."""
    vocab = (u.rules("origins").get("trait_mechanics") or {}).get("vocabulary") or {}
    known = {k for key in vocab for k in key.split("|")}
    mech = R.trait_mechanics(u, trait)
    bad = sorted(k for k in (trait.get("mechanics") or {}) if k not in known)
    missing = [] if mech or trait.get("narrative_only") is True else ["sem mechanics do vocabulário nem narrative_only: true"]
    return bad, missing


def check_new_traits(c, rep, rel: str, before: dict | None, after: dict) -> None:
    if not isinstance(after, dict) or not rel.startswith("entities/characters/"):
        return
    old = {t.get("id") for t in ((before or {}).get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)}
    for t in (after.get("abilities") or {}).get("traits", []) or []:
        if not isinstance(t, dict) or not t.get("id") or t.get("id") in old:  # sem id: SCHEMA
            continue
        bad, missing = trait_issues(c.universe, t)
        if bad:
            rep.error("TRAIT_MECHANICS", f"{rel}: traço '{t.get('id')}': {', '.join(bad)} fora do vocabulário "
                                         f"(rules/origins.json#trait_mechanics)")
        if missing:
            rep.error("TRAIT_INCOMPLETE", f"{rel}: traço novo '{t.get('id')}': {missing[0]} — o número que o engine lê, ou a "
                                          f"confirmação de que não tem (rules/origins.json#trait_mechanics)")
