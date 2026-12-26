"""A vida própria de cada empresa (só o universo com rules/company.json#firm; achado do autor 2026-12-17: 'a fama da empresa e
do Klein é a mesma? Viu onde que o sistema é raso?'): fama, redes, caixa e manchete, para a casa do PC e para os rivais na
mesma ficha (``public`` da facção). Quem roda é o ciclo da empresa (``company.plan``): o país, cada rival, a casa, a manchete.
"""

from __future__ import annotations

import copy

from . import civic
from .campaign import Campaign

FAME, BLANK = "world/fame.json", {"renome": 0, "reputacao": 50}


def cfg(c: Campaign) -> dict:
    return c.universe.optional_rules("company").get("firm") or {}


def _br(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def short(n) -> str:
    """3,5 tri; 765 bi: o placar se lê de relance."""
    return f"{n / 10**12:.2f} tri".replace(".", ",") if n >= 10**12 else f"{round(n / 10**9)} bi"


def pc_regions(c: Campaign) -> dict:
    return (c.load(FAME, {}) or {}).get("regions") or {}


def natural(c: Campaign, regions: dict) -> int:
    """Quanta gente segue quem tem esse renome (rules/company.json#firm.social.natural)."""
    k, world = cfg(c)["social"]["natural"], c.universe.rules("social")["fame"]["marks"]["where"]
    return sum(int(r.get("renome", 0) or 0) ** 2 * int(k["mundo" if loc == world else "pais"]) for loc, r in regions.items())


def born(c: Campaign, fac: dict, cap: dict | None = None) -> dict:
    """A vida pública de quem ainda não tem uma: a casa sai do nome do dono; o rival, da gente que tem."""
    from .group import people

    rule, pc = cfg(c), pc_regions(c)
    if fac.get("leader") == c.meta.get("player_character"):
        half = {loc: {"renome": int(r.get("renome", 0) or 0) // 2, "reputacao": 50 + int((int(r.get("reputacao", 50) or 0) - 50) / 2)}
                for loc, r in pc.items()}
        return {"fame": half, "followers": 0, "owed": {},
                "seen": {loc: {k: int(r.get(k, v) or 0) for k, v in BLANK.items()} for loc, r in pc.items()}}
    cap = cap or fac.get("capital") or {}
    ranks, r = people(c, fac, cap), rule["rivals"]["born"]
    renome = min(int(r["max"]), int(r["base"]) + sum(int(ranks.get(k, 0)) * int(v) for k, v in r["per"].items())) if ranks else int(r["small"])
    fame = {cap["country"]: {"renome": renome, "reputacao": int(r["reputacao"])}}
    return {"fame": fame, "followers": natural(c, fame), "cash": int(cap["value"]) * int(r["cash_pct"]) // 100}


def public(c: Campaign, fac: dict, cap: dict | None = None) -> dict:
    return copy.deepcopy(fac.get("public")) or born(c, fac, cap)


def sync(b) -> None:
    """O que o PC ganhou ou perdeu de nome desde o último ciclo chega à casa, uma parte em cada quatro; o resto espera."""
    part, moved = int(b.firm["share"]), []
    for loc in sorted(b.regions):
        now, seen, rec = b.pc_region(loc), b.pub["seen"].setdefault(loc, dict(BLANK)), b.region(loc)
        for k, v in BLANK.items():
            if gain := int((int(now.get(k, v) or 0) - int(seen[k])) / part):
                seen[k] += gain * part
                rec[k] = max(0, min(100, rec[k] + gain))
                moved.append(f"{'renome' if k == 'renome' else 'reputação'} {gain:+d} em {(b.c.location(loc) or {}).get('name', loc)}")
    if moved:
        b.lines.append(f"   🌟 o nome do dono passou para a casa: {', '.join(moved)}")


def to_owner(b, loc: str, gain: dict) -> str:
    """O caminho de volta: um quarto do que a casa ganha ou perde de nome é dele (rules/company.json#firm.share)."""
    part, rec, seen, said = int(b.firm["share"]), b.pc_region(loc), b.pub["seen"].setdefault(loc, dict(BLANK)), []
    owed = b.pub["owed"].setdefault(loc, {"renome": 0, "reputacao": 0})
    for k, v in BLANK.items():
        owed[k] += int(gain.get(k) or 0)
        if n := int(owed[k] / part):
            owed[k] -= n * part
            old, rec[k] = int(rec.get(k, v) or 0), max(0, min(100, int(rec.get(k, v) or 0) + n))
            seen[k] += rec[k] - old
            said.append(f"{'renome' if k == 'renome' else 'reputação'} {n:+d}")
    return f", e {', '.join(said)} para o PC" if said else ""


def followers(b, day: int) -> None:
    """As redes do ciclo: a casa posta com quem cuida do marketing, e o PC cresce pelo que saiu dele. Seguidor não cai."""
    c, rule, every = b.c, b.firm["social"], int(b.rule["cycle"]["days"])
    how = rule["post"][b.post or "nobody"]
    old = int(b.pub["followers"])
    new = old + round(max(0, natural(c, b.pub["fame"]) - old) * how["gap_pct"] / 100) + old * int(how["fans_pct"]) // 100
    b.pub["followers"], ads = new, new * int(rule["ads_per_follower"])
    b.cash += ads
    b.lines.append(f"   📲 redes da {b.name}: {_br(old)} → {_br(new)} seguidores ({how['says']}); anúncio +{_br(ads)}")
    pc, best = c.meta.get("player_character"), None
    for i in (c.load("knowledge/_public.json", {}) or {}).get("items") or []:
        mine = pc in (i.get("about") or []) or (i.get("reach") or {}).get("poster") == pc
        if mine and not i.get("retracted") and day - every < int((i.get("learned") or {}).get("day", -99)) <= day:
            best = max(best or 0, int(rule["pc_gap_pct"].get((i.get("reach") or {}).get("band"), 0)))
    old = b.fans
    b.fans = old + round(max(0, natural(c, {**b.regions, **b.fame}) - old) * (best or int(rule["pc_gap_pct"]["nada"])) / 100)
    if b.fans != old:
        b.lines.append(f"   📲 perfil do PC: {_br(old)} → {_br(b.fans)} seguidores")


def pay_mult(b) -> float:
    """O patrocínio paga pelo público da casa e do dono juntos."""
    r = b.firm["social"]["sponsor"]
    return min(float(r["max"]), 1 + (int(b.pub["followers"]) + b.fans) / int(r["double_at"]))


def walk_ins(b) -> int:
    r = b.firm["social"]["walk_ins"]
    return min(int(r["max"]), int(b.pub["followers"]) // int(r["per"])) + int(civic.lever(b.c, b.comp["country"], "recruits"))


def rival(b, fid: str, move: str, rng, day: int) -> str:
    """A vida do rival no ciclo, depois da jogada dele: o que entrou, quem ele perdeu ou contratou, o nome e as redes."""
    from .group import mood_of, people

    c, rule, cap, says = b.c, b.firm["rivals"], b.capital[fid], b.firm["headline"]["says"]
    fac = c.faction(fid) or b.newborn[fid]
    pub, name, home, said = b.firms.setdefault(fid, public(c, fac, cap)), fac.get("name", fid), cap["country"], []
    rec, gain, value = pub["fame"].setdefault(home, dict(BLANK)), rule["moves"].get(move) or {}, b.rule["group"]["people"]["value"]
    worth = int(cap.get("people") or 0) or cap["value"]
    mood = int(b.rule["group"]["macro"]["moods"][mood_of(c, home, day)]["front_pct"])
    pub["cash"] = int(pub.get("cash", 0)) + max(0, round(worth * (float(rule["income_pct"]) * float(gain.get("income", 1)) + mood / 10) / 100))
    roster = cap.get("roster") or people(c, fac, cap)
    if roster:
        cap["roster"] = roster
        if gain.get("loses"):
            rank = gain["loses"][rng(len(gain["loses"])) - 1]
            if roster.get(rank, 0) > 1:
                roster[rank] -= 1
                said.append(f"perdeu um {rank}")
                b.stories.append((4, fid, says["loss"].format(name=name, rank=rank), False))
        else:
            for rank in rule["hires"]:
                if pub["cash"] >= int(value[rank]) * int(rule["keeps"]) and rng(int(rule["hires"][rank])) == 1:
                    roster[rank], pub["cash"] = roster.get(rank, 0) + 1, pub["cash"] - int(value[rank])
                    said.append(f"contratou um {rank}")
                    if rank == next(iter(rule["hires"])):
                        b.stories.append((5, fid, says["hire"].format(name=name, rank=rank, price=_br(value[rank])), True))
                    break
    for k in BLANK:
        rec[k] = max(0, min(int(rule["born"]["max"]) if k == "renome" else 100, rec[k] + int(gain.get(k, 0))))
    if rng(int(rule["viral_one_in"])) == 1:
        pub["followers"] = int(pub["followers"]) * (100 + int(b.firm["social"]["post"]["critical_success"]["fans_pct"])) // 100
        said.append("viralizou nas redes")
        b.stories.append((4, fid, says["viral"].format(name=name), True))
    pub["followers"] = max(int(pub["followers"]), natural(c, pub["fame"]))
    return "".join(f"; {x}" for x in said)


def board(b) -> None:
    """O placar do país da casa pelo valor, e a notícia de quem passou quem."""
    home = b.capital.get(b.fid, {}).get("country")
    rows = sorted((k for k, v in b.capital.items() if v["country"] == home), key=lambda k: -b.capital[k]["value"])
    if b.fid not in rows or len(rows) < 2:
        return
    def name(k):
        return (b.c.faction(k) or b.newborn.get(k) or {}).get("name", k)
    at, was = rows.index(b.fid) + 1, b.pub.get("place")
    if was and at < was:
        b.stories.append((8, b.fid, b.firm["headline"]["says"]["passed"].format(name=b.name, other=name(rows[at]), at=at), True))
    b.pub["place"] = at
    b.lines.append("   🏆 placar: " + " · ".join(f"{i}º {name(k)} {short(b.capital[k]['value'])} ({b.moved.get(k, '')})" for i, k in enumerate(rows, 1)))


def headlines(b, day: int) -> None:
    """A maior história da casa e a maior de um rival viram notícia gravada, com a faixa do nome de quem a fez."""
    c, rule = b.c, b.firm["headline"]
    reach = c.universe.rules("social")["public_reach"]
    bands = [x["id"] for x in reach["bands"]]
    for mine in (True, False):
        pool = [s for s in b.stories if (s[1] == b.fid) == mine and s[0] >= int(rule["from_weight"])]
        if not pool:
            continue
        weight, fid, what, good = max(pool, key=lambda s: s[0])
        pub, home = (b.pub, b.comp["country"]) if mine else (b.firms[fid], b.capital[fid]["country"])
        fame = int((pub["fame"].get(home) or BLANK)["renome"])
        big = weight >= int(rule["big_weight"])
        band = min(len(bands) - (1 if big else 2), sum(fame >= x for x in reach["fame_steps"]) - 1 + big)
        if band < 1:  # só o bairro soube: não é manchete
            continue
        b.news.append({"holder": "_public", "item": {
            "belief": f"{what[0].upper()}{what[1:]}", "about": [fid], "source": "document", "confidence": "high",
            "reach": {"band": bands[band], "poster": fid, "origin": home, "rank": "", "renome": fame, "cycle": b.fid}}})
        text = f"   📰 manchete ({bands[band]}): {what}"
        if good and mine:
            text += f". {b.raise_fame(home, {'renome': int(rule['renome'][bands[band]])})}"
        elif good:
            rec = pub["fame"][home]
            rec["renome"] = min(int(b.firm["rivals"]["born"]["max"]), rec["renome"] + int(rule["renome"][bands[band]]))
        b.lines.append(text)
    b.stories = []


def laws(b, day: int) -> None:
    """O que o trunfo virou e ainda vale: o contrato paga, o cargo devolve um trunfo menor (rules/company.json#leverage.becomes)."""
    from .company import LEVERAGE

    becomes, scales = b.rule["leverage"]["becomes"]["kinds"], list(b.rule["leverage"]["by_scale"])
    every = int(b.rule["cycle"]["days"])
    for x in (b.c.load(LEVERAGE, {}) or {}).get("leverage") or []:
        got = x.get("became") or {}
        if got.get("kind") not in ("contrato", "cargo") or day <= int(got["day"]):
            continue
        n, rule = (day - int(got["day"]) + every - 1) // every, becomes[got["kind"]]
        if got["kind"] == "contrato" and n <= int(rule["cycles"]):
            b.cash += int(rule["pay"][x["scale"]])
            b.lines.append(f"   ⚖️ contrato ({got['text']}): +{_br(rule['pay'][x['scale']])} ({n} de {rule['cycles']})")
        elif got["kind"] == "cargo" and n % int(rule["every_cycles"]) == 0:
            low = scales[max(0, scales.index(x["scale"]) - 1)]
            b.lines.append(f"   ⚖️ cargo ({got['text']}): " + b.trump(f"{x['id']}_{n}", low, x["country"], got["text"], day))


def in_force(c: Campaign, kind: str, country: str) -> bool:
    """Há lei ou licença que o PC arrancou valendo nesse país?"""
    from .company import LEVERAGE

    return any((x.get("became") or {}).get("kind") == kind and x["country"] == country for x in (c.load(LEVERAGE, {}) or {}).get("leverage") or [])


def law_cost(c: Campaign, country: str) -> float:
    """A lei dele no país paga parte da obra e do programa da casa, e a lei geral do país soma."""
    own = float(c.universe.rules("company")["leverage"]["becomes"]["kinds"]["lei"]["cost"]) if in_force(c, "lei", country) else 1.0
    return own * (1 + civic.lever(c, country, "works"))


def lift(c: Campaign, country: str, steps: int, cause: str, now: str | None = None) -> dict:
    """O país um ou mais degraus acima (ou abaixo), por uma causa: {mood, since, cause}; ``now``, o humor já movido no turno."""
    from .group import mood_of

    ladder = list(c.universe.rules("company")["group"]["macro"]["moods"])[::-1]  # do pior para o melhor
    at = ladder.index(now or mood_of(c, country))
    return {"mood": ladder[max(0, min(len(ladder) - 1, at + steps))], "since": c.today(), "cause": cause}


def lift_op(c: Campaign, country: str, rec: dict, why: str) -> dict:
    from .group import ECONOMY

    if c.exists(ECONOMY):
        return {"by": "gm", "op": "set", "file": ECONOMY, "path": f"countries.{country}", "value": rec, "reason": why}
    return {"by": "gm", "op": "create", "file": ECONOMY, "value": {"countries": {country: rec}}, "reason": why}


def text(c: Campaign, fac: dict) -> str:
    """Uma linha: o nome e o público da empresa."""
    if not cfg(c):
        return ""
    pub = public(c, fac)
    fame = ", ".join(f"{(c.location(k) or {}).get('name', k)} {v['renome']}/{v['reputacao']}" for k, v in sorted(pub["fame"].items(), key=lambda x: -x[1]["renome"]))
    return f"🌟 nome próprio (renome/reputação): {fame or 'ninguém conhece'} · 📲 {_br(pub['followers'])} seguidores"
