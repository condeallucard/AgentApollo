"""O Festival da Colheita e as almas (rules/combat.json#outside_powers.festival e souls; plano Tensura §3; decisão do autor
2026-11-11). Tudo é opt-in da ficha: só quem tem traço com mechanics.awakens desperta e conta almas.

- a Iniciação: a condição dormindo com source festival:<E…>, por uma das duas portas (FESTIVAL_DOOR); o engine carimba o dia;
- o despertar: o turno que tira esse sono, depois dos dias, com todas as partes (FESTIVAL_EARLY, FESTIVAL_INCOMPLETE,
  FESTIVAL_GIFT_MISSING);
- stats.souls sobe só pelas mortes do turno, com o portador ou um nomeado em actors (SOULS_UNSEEN).
"""

from __future__ import annotations

from . import rules as R
from .genealogy import GEN, _by_id
from .outside_powers import top_rank, trait_with

FEST = "festival:"
RULE = "rules/combat.json#outside_powers.festival"


def rule(u) -> dict:
    return u.rules("combat")["outside_powers"].get("festival") or {}


def sleep_of(ch: dict | None) -> dict | None:
    """A condição do sono do Festival (dormindo com source festival:<E…>), ou None."""
    return next((x for x in (ch or {}).get("conditions") or [] if isinstance(x, dict) and x.get("id") == "dormindo"
                 and str(x.get("source") or "").startswith(FEST)), None)


def soul_weight(u, ch: dict | None) -> int:
    """Pessoa comum 1, cada rank acima ×per_rank (o maior rank da ficha; rules/combat.json#outside_powers.souls)."""
    w = u.rules("combat")["outside_powers"]["souls"]["weight"]
    top = top_rank(u, ch)
    return int(w["base"]) * int(w["per_rank"]) ** (u.rank_index(top) if top else 0)


def check(c, turn: dict, rep, originals: dict) -> None:
    if (turn.get("intent") or {}).get("type", "").startswith("meta.retcon"):
        return
    _souls(c, turn, rep, originals)
    clock = dict(c.load("world/clock.json", {}) or {})  # o dia do fim do turno: o despertar pode trazer o próprio time advance
    per_day = int(c.universe.calendar()["minutes_per_day"])
    mins = int(clock.get("minute") or 0) + max(0, int((turn.get("time") or {}).get("advance_minutes") or 0))
    clock["absolute_day"] = int(clock.get("absolute_day") or 0) + mins // per_day
    for rel, before in originals.items():
        if not rel.startswith("entities/characters/") or not isinstance(before, dict):
            continue
        after = c.load(rel, {}) or {}
        was, now = sleep_of(before), sleep_of(after)
        if now and not was:
            _initiation(c, turn, rep, rel, before, after, now, clock)
        elif was and not now:
            _awakening(c, turn, rep, originals, rel, before, after, was, clock)


def _initiation(c, turn, rep, rel, before, after, cond, clock) -> None:
    u = c.universe
    if not trait_with(u, after, "awakens")[0]:
        rep.error("FESTIVAL_DOOR", f"{rel}: o sono do Festival só de quem tem traço com mechanics.awakens ({RULE})")
        return
    need = int(rule(u).get("souls", 10000))
    reasons = [str(o.get("reason") or "") for o in turn.get("state_changes") or []]
    tiers = {r.split(":")[1] for r in reasons if r.startswith("marco:") and r.count(":") >= 2}
    paid = -sum(int(o.get("value") or 0) for o in turn.get("state_changes") or [] if o.get("file") == rel and o.get("op") == "inc"
                and o.get("path") == "stats.souls" and str(o.get("reason") or "").startswith(FEST))
    had = int((before.get("stats") or {}).get("souls") or 0)
    if not tiers & set(rule(u).get("milestones") or []) and not (had >= need and paid >= need):
        rep.error("FESTIVAL_DOOR", f"{rel}: o Festival abre por uma das portas — (a) reason marco:<{'|'.join(rule(u).get('milestones') or [])}>:"
                                   f"<feito> no turno, ou (b) stats.souls ≥ {need} (tem {had}) consumidas: op inc stats.souls -{need} "
                                   f"--reason {cond.get('source')} ({RULE})")
    data = c.load_copy(rel)  # o dia em que dormiu, carimbado pelo engine: o despertar conta os dias dele
    for x in data.get("conditions") or []:
        if isinstance(x, dict) and x.get("id") == "dormindo" and x.get("source") == cond.get("source"):
            x["since_day"] = int(clock.get("absolute_day") or 0)
    c.stage(rel, data)


def _awakening(c, turn, rep, originals, rel, before, after, cond, clock) -> None:
    u = c.universe
    cid = after.get("id") or rel.rsplit("/", 1)[-1][:-5]
    days = int(rule(u).get("days", 3))
    gone = int(clock.get("absolute_day") or 0) - int(cond.get("since_day") or 0)
    if gone < days:
        rep.error("FESTIVAL_EARLY", f"{rel}: {cid} dorme há {gone} dia(s); a Iniciação dura {days} (o tempo passa com ele dormindo: time advance, ou advance_minutes no turno; {RULE})")
    old_t = {t.get("id"): t for t in (before.get("abilities") or {}).get("traits") or [] if isinstance(t, dict)}
    new_t = [t for t in (after.get("abilities") or {}).get("traits") or [] if isinstance(t, dict)]
    miss = []
    gift = R.patron_gift(after, (c.meta.get("config") or {}).get("patron"))
    if gift and int(gift.get("stage") or 1) <= int((old_t.get(gift.get("id")) or {}).get("stage") or 1):
        miss.append(f"{gift.get('name')} sobe um estágio (set abilities.traits[id={gift.get('id')}].stage)")
    for t in new_t:
        m = R.trait_mechanics(u, t)
        if m.get("steals_power") and not (m.get("steals_above") and m.get("lends_power")):
            miss.append(f"{t.get('name')} evolui (mechanics.steals_above e lends_power: a Gula)")
        if m.get("learns_resistance") and any(isinstance(x, dict) and x.get("stage") == "resistencia" for x in t.get("resisted") or []):
            miss.append(f"toda resistência de {t.get('name')} vira anulacao")
    if not any(str(t.get("source") or "").startswith(FEST) and R.trait_mechanics(u, t).get("revives_at_zero")
               for t in new_t if t.get("id") not in old_t):
        miss.append(f"o traço do despertar com source {cond.get('source')} e mechanics.revives_at_zero")
    factor = int(rule(u).get("mana_factor", 3))
    top0 = int(((before.get("stats") or {}).get("mana") or {}).get("max") or 0)
    if int(((after.get("stats") or {}).get("mana") or {}).get("max") or 0) < factor * top0:
        miss.append(f"mana máxima ×{factor} ({factor * top0}; op inc stats.mana.max --reason trait:<o traço do despertar>)")
    if not any(isinstance(e, dict) and e.get("feat") and e.get("feat_rank") and cid in (e.get("actors") or [])
               for e in turn.get("events") or []):  # a Voz do Mundo anuncia: o feito liga o eco e a fama que já existem
        miss.append(f"o evento do despertar como feito (feat: true, feat_rank, {cid} em actors, testemunhas e public_summary: "
                    f"a Voz do Mundo; a fama corre pelo feito, rules/social.json#victory_echo.feat; o despertar é a recompensa dele: "
                    f"reward_of @<o próprio evento>, reward {{category: corpo, item: <o traço do despertar>, uso_hoje}})")
    if miss:
        rep.error("FESTIVAL_INCOMPLETE", f"{rel}: o despertar é num turno só, tudo ou nada — falta: {'; '.join(miss)} ({RULE})")
    tree = c.load(GEN, None) or {}
    if tree.get("head") != cid:
        return
    old_tree = originals.get(GEN) if GEN in originals else tree
    lack = []
    for nid in _by_id(tree, "named"):
        nrel = f"entities/characters/{nid}.json"
        had = {t.get("id") for t in ((originals.get(nrel) if nrel in originals else c.character(nid)) or {}).get("abilities", {}).get("traits") or []
               if isinstance(t, dict)}
        if not any(isinstance(t, dict) and t.get("id") not in had and str(t.get("source") or "").startswith("presente:")
                   for t in ((c.character(nid) or {}).get("abilities") or {}).get("traits") or []):
            lack.append(f"{nid} (traço com source presente:<E…>, o desejo dele pelo profile.wants e a decisão do papel NPC)")
    olds = _by_id(old_tree, "groups")
    lack += [f"grupo {gid} sobe uma forma (form nova)" for gid, g in _by_id(tree, "groups").items()
             if gid in olds and g.get("form") == olds[gid].get("form")]
    if lack:
        rep.error("FESTIVAL_GIFT_MISSING", f"{GEN}: o Presente desce pela árvore no despertar — falta: {'; '.join(lack)} ({RULE})")


def _souls(c, turn: dict, rep, originals: dict) -> None:
    """stats.souls sobe só pelas mortes do turno: as fichas que morreram (pelo peso do rank) e a população que caiu, com o
    portador ou um nomeado dele em actors (rules/combat.json#outside_powers.souls)."""
    u = c.universe
    ups = [o for o in turn.get("state_changes") or [] if o.get("path") == "stats.souls" and o.get("op") in ("inc", "set")]
    if not ups:
        return
    dead = sum(soul_weight(u, b) for r, b in originals.items() if r.startswith("entities/characters/") and isinstance(b, dict)
               and b.get("status") != "dead" and (c.load(r, {}) or {}).get("status") == "dead")
    dead += sum(max(0, int((b or {}).get("population") or 0) - int((c.load(r, {}) or {}).get("population") or 0))
                for r, b in originals.items() if r.startswith("world/locations/"))
    actors = {a for e in turn.get("events") or [] if isinstance(e, dict) for a in e.get("actors") or []}
    for rel in dict.fromkeys(o.get("file") for o in ups):
        before, after = originals.get(rel) or {}, c.load(rel, {}) or {}
        cid = after.get("id")
        tree = c.load(GEN, None) or {}
        side = {cid} | (set(_by_id(tree, "named")) if tree.get("head") == cid else set())
        got = int((after.get("stats") or {}).get("souls") or 0) - int((before.get("stats") or {}).get("souls") or 0)
        if got <= 0:  # só a subida pede as mortes; consumir é do Festival
            continue
        bad = not trait_with(u, after, "awakens")[0] or not (actors & side) or got > dead or \
            any(not str(o.get("reason") or "").startswith(("almas:", FEST)) for o in ups if o.get("file") == rel)
        if bad:
            rep.error("SOULS_UNSEEN", f"{rel}: stats.souls +{got} com {dead} de mortes neste turno: só quem tem traço com "
                                      f"mechanics.awakens, por op inc (set na primeira vez) --reason almas:<E…>, num evento com {cid} ou um nomeado dele "
                                      f"em actors, até as fichas que morreram (o peso do rank) e a população que caiu "
                                      f"(rules/combat.json#outside_powers.souls)")
