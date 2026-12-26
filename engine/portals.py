"""O portal como negócio (só o universo com rules/portals.json#kinds): o tipo, o preço do lote, os lotes de outro país, o tempo
de chegada pela ficha e a conta do saque. Autor, 2026-12-16: 'me incomoda que toda dungeon tenha o mesmo drop', 'não vejo os
cristais sendo retirados', 'o Mestre me prende aos bairros'.

O tipo e o preço saem da semente do lote (campanha + id), sem estado: o lote antigo já tem os dele, e ninguém escolhe.
"""

from __future__ import annotations

import re

from . import civic
from .campaign import Campaign
from .errors import EngineError, Report
from .opt_in import _age, _roll, seeded

LOT = re.compile(r"\b[A-Z]{3}\d+-\d+\b")


def rules(c: Campaign) -> dict:
    p = c.universe.optional_rules("portals")
    return p if p.get("kinds") else {}


def _br(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def _bi(n) -> str:
    n = float(n)
    return (f"{n / 1e9:.1f} bi" if n >= 1e9 else f"{n / 1e6:.0f} mi").replace(".0 ", " ").replace(".", ",")


def lot_of(place_id: str) -> str:
    """loc_portal_sel13_29 → SEL13-29; o portal sem linha no quadro (o S, a ruptura) fica com o próprio id."""
    m = re.fullmatch(r"loc_portal_([a-z]{3}\d+)_(\d+)", place_id)
    return f"{m.group(1).upper()}-{m.group(2)}" if m else place_id


def kind_of(c: Campaign, lot: str, *, real: bool = False) -> dict:
    """O tipo do portal. ``real``: o que havia dentro do portal medido pelo aparelho falho (o app mostrou outro)."""
    face = seeded(c.meta.get("id"), "tipo", lot, "real" if real else "")(100)
    return next(k for k in rules(c)["kinds"]["table"] if face <= int(k["upto"]))


def expected(c: Campaign, rank: str, kind: dict) -> int:
    """O saque bruto esperado do tipo, com a população e o veio médios."""
    k, eco = rules(c)["kinds"], c.universe.rules("economy")
    stone, crystal = int(eco["essence_stones"]["by_rank"][rank]), int(eco["crystals"]["by_rank"][rank])
    stones = (k["mean_population"] * kind["population"] + int(eco["essence_stones"]["boss_multiplier"])) * stone
    return round(stones * (1 + kind["material"] / 5) + k["mean_crystals"] * kind["crystals"] * crystal)


def price(c: Campaign, lot: str, rank: str) -> tuple[int, bool]:
    """(o lance que leva o lote, há rival): o mínimo, ou o lance único do rival, sempre até ``rival.cap`` do saque do rank."""
    rule = rules(c)["auction"]["rival"]
    base, rng = int(c.universe.rules("economy")["raid_haul"]["by_rank"][rank]), seeded(c.meta.get("id"), "lance", lot)
    if rng(int(rule["one_in"])) != 1:
        return base // 3, False
    lo, hi = (round(float(rule[k]) * 100) for k in ("from", "cap"))
    return base * (lo + rng(hi - lo + 1) - 1) // 100, True


# ---------------------------------------------------------------- onde fica e em quanto tempo o PC chega
def travel_time(c: Campaign, km: float) -> str:
    """O tempo do PC a pé, pela AGI da ficha (rules/attributes.json#speed_by_band), e o da montaria dele com gente nas costas
    (rules/system.json#shadows.gifts.mount)."""
    from .gifts import mount
    from .rules import speed_mult

    def took(ch: dict) -> str:
        secs = km * 1000 / (float(c.universe.rules("attributes")["speed_by_band"]["base_run_m_s"]) * float(speed_mult(c.universe, ch)[0] or 1))
        return f"{max(1, round(secs))} s" if secs < 90 else f"{round(secs / 60)} min" if secs < 5400 else f"{secs / 3600:.1f} h".replace(".", ",")
    ride = mount(c, c.meta.get("player_character"))
    return took(c.character(c.meta.get("player_character")) or {}) + (
        f" a pé, ou {took(ride[0])} voando com até {ride[1]} pessoas em {(ride[0].get('profile') or {}).get('name') or ride[0]['id']}" if ride else "")


def region_of(c: Campaign, lot: str) -> dict:
    """A região do lote de fora de Seul, pela população (rules/portals.json#where.korea)."""
    table = [r for r in rules(c)["where"]["korea"]["table"] if r["region"] != "Seul"]
    pick, acc = seeded(c.meta.get("id"), "regiao", lot)(sum(round(r["pop_mi"] * 100) for r in table)), 0
    return next(r for r in table if (acc := acc + round(r["pop_mi"] * 100)) >= pick)


def lot_text(c: Campaign, row: dict, tag: str) -> str:
    """A linha do lote à venda: tipo, saque esperado, preço que leva, onde fica e em quanto tempo o PC chega."""
    kind, (pay, rival) = kind_of(c, row["id"]), price(c, row["id"], row["category"])
    if not row["id"].startswith("SEL"):
        where = region_of(c, row["id"]) if row["id"].startswith("COR") else None
        tag = (f"{where['region']}, o PC chega em {travel_time(c, where['km'])}; " if where else "") + tag
    return (f"{row['id']} ({tag}): {kind['label']}, saque ~{_bi(expected(c, row['category'], kind))}, "
            f"{'⚔️ um rival já deu lance, leva por' if rival else 'leva pelo mínimo,'} {_bi(pay)}")


def abroad_rows(c: Campaign, country: str, day: int) -> list[dict]:
    """Os lotes medidos num dia em outro país, pela semente, sem estado."""
    rule = rules(c)["abroad"]
    info, weights = rule["countries"].get(country) or rule["countries"]["other"], rule["weights"]
    prefix, rng, out = (re.sub(r"[^A-Z]", "", country.removeprefix("loc_").upper()) + "XXX")[:3], seeded(c.meta.get("id"), "fora", country, day), []
    for n in range(1, _roll(rule["count"], rng) * int(info["mult"]) + 1):
        pick, acc = rng(sum(weights.values())), 0
        out.append({"id": f"{prefix}{day}-{n}", "day": day, "category": next(k for k, w in weights.items() if (acc := acc + w) >= pick)})
    return out


def abroad(c: Campaign, country: str) -> str:
    """Os lotes livres de outro país, hoje e ontem: gerados da semente quando alguém olha, sem estado."""
    rule = rules(c).get("abroad")
    loc = c.location(country)
    if not rule or not loc:
        raise EngineError("BOARD_UNDECLARED", f"{country}: país não registrado (engine canon search) ou universo sem portals.json#abroad")
    info = rule["countries"].get(country) or rule["countries"]["other"]
    today, order, out = c.today(), list(rule["weights"]), []
    for day in (today, today - 1):
        for row in abroad_rows(c, country, day):
            place = c.location(f"loc_portal_{row['id'].lower().replace('-', '_')}") or {}
            if not place.get("closed"):
                owner = place.get("rights_owner")
                out.append((order.index(row["category"]), row["category"] + " " + lot_text(c, row, f"dono: {owner}" if owner not in (None, "", "associacao") else _age(today, day))))
    km = info.get("km")
    head = f"🌍 {loc.get('name', country)}: {len(out)} lotes livres" + (f"; de Seul, o PC chega em {travel_time(c, km)}" if km else "")
    return "\n".join([head + f". {rule['rule']}", *("   " + x for _, x in sorted(out, reverse=True))])


# ---------------------------------------------------------------- o saque
def haul(c: Campaign, places: list[str], turn: str, rng=None) -> dict:
    """``engine haul``: rola o veio de cada portal limpo, soma pedras, cristais e material pelo tipo, desconta o imposto e
    anexa a venda ao turno. Uma vez por portal."""
    from .apply_base import turn_rel
    from .checks import _engine_roll, attach_roll
    from . import dice as dice_mod

    if not rules(c):
        raise EngineError("HAUL_UNDECLARED", "este universo não tem rules/portals.json#kinds")
    if c.load_copy(turn_rel(c, turn)).get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa saque a turno proposto ({turn})")
    now = c.load(turn_rel(c, turn))
    ops_now = {o.get("file"): o for o in now.get("state_changes") or [] if o.get("op") == "create"}
    sold = {o.get("file") for o in now.get("state_changes") or [] if o.get("path") == "hauled"}
    # o turn reset tira o saque e deixa os dados (DEV-20261226-SL-103): o veio e a população que já saíram valem de novo
    kept = [r for r in now.get("rolls") or [] if str(r.get("purpose") or "").startswith(("veio de cristal do ", "população do "))]
    locs = {}
    for lid in dict.fromkeys(places):
        loc = c.location(lid) or (ops_now.get(f"world/locations/{lid}.json") or {}).get("value")
        if not loc or loc.get("kind") != "portal" or loc.get("instant"):
            raise EngineError("HAUL_PLACE", f"{lid}: o saque é de portal registrado (a dungeon do Sistema não tem pedra nem cristal)")
        if loc.get("hauled") or f"world/locations/{lid}.json" in sold:
            raise EngineError("HAUL_TWICE", f"{lid}: o saque já foi vendido")
        if loc.get("rank_real") not in c.universe.rules("economy")["essence_stones"]["by_rank"]:
            raise EngineError("HAUL_PLACE", f"{lid}: sem rank_real na ficha (rules/portals.json#place.fields)")
        locs[lid] = loc
    eco, pc = c.universe.rules("economy"), c.meta["player_character"]
    seller = eco["sale_tax"]["seller"]
    block, _, key = seller["path"].partition(".")
    tax = civic.tax(c, seller["member"] if ((c.character(pc) or {}).get(block) or {}).get(key) else seller["alone"])  # com a lei que passou
    roller, lines, ops, total, rows, veined = rng or dice_mod.default_rng, [], [], 0, [], []

    def roll(dice: str, purpose: str, why: str) -> tuple[str, dict]:
        if old := next((r for r in kept if r.get("purpose") == purpose), None):
            kept.remove(old)
            return old["id"], old
        rec = _engine_roll(c, dice, purpose, turn, None, roller)
        rec.pop("_natural", None)
        return attach_roll(c, turn, {**rec, "why": why}), rec
    for lid, loc in locs.items():
        kind, rank = kind_of(c, lot_of(lid), real=bool(loc.get("measure_faulty"))), loc["rank_real"]
        herd = loc.get("population") or next((int(x) for x in re.findall(r"população (\d+)", str(loc.get("state")))), None)
        if not herd:  # a contagem que ninguém rolou na criação do lugar
            rid, rec = roll(rules(c)["kinds"]["population_dice"], f"população do {lot_of(lid)}", "rules/portals.json#place.fields.population")
            lines.append(f"🎲 {rid} população do {lot_of(lid)}: {rec['total']}")
            herd = int(rec["total"])
        veins, crystals = 1, 0
        while veins:
            rid, rec = roll(eco["raid_haul"]["roll"]["dice"], f"veio de cristal do {lot_of(lid)}", "rules/economy.json#raid_haul.roll")
            veins += sum(d == 10 for d in rec["dice"]) - 1
            crystals += int(rec["total"])
            lines.append(f"🎲 {rid} veio do {lot_of(lid)}: {rec['total']}")
            veined.append((lot_of(lid), rec["total"]))
        stone, boss = int(eco["essence_stones"]["by_rank"][rank]), int(eco["essence_stones"]["boss_multiplier"])
        herd, crystals = round(herd * kind["population"]), round(crystals * kind["crystals"])
        stones = (herd + boss) * stone
        material, shine = round(stones / 5 * kind["material"]), crystals * int(eco["crystals"]["by_rank"][rank])
        net = round((stones + material + shine) * (1 - tax))
        total += net
        rows.append({"place": lid, "kind": kind["label"], "net": net, "stones": stones, "crystals": shine, "material": material})
        lines.append(f"{lot_of(lid)} ({rank}, {kind['label']}): " + rules(c)["kinds"]["haul_line"].format(
            stones=herd, stones_value=_bi(stones), crystals=crystals, crystals_value=_bi(shine), material_value=_bi(material)) + f" · imposto {tax:.0%} · +{_br(net)}")
        ops += [{"by": "gm", "op": "inc", "file": c.character_path(pc), "path": "money.copper", "value": net,
                 "reason": f"saque:{lid} (pedras {_br(stones)}, cristais {_br(shine)}, material {_br(material)}, imposto {tax:.0%})"},
                {"by": "world", "op": "set", "file": f"world/locations/{lid}.json", "path": "hauled", "value": True, "reason": f"saque:{lid}"}]
    lines.append(f"total +{_br(total)} {c.universe.money_label}")
    data = c.load_copy(turn_rel(c, turn))
    data.setdefault("state_changes", []).extend(ops)
    c.write_now(turn_rel(c, turn), data)
    return {"lines": lines, "net": total, "rows": rows, "rolls": veined}


def check(c: Campaign, turn: dict, rep: Report) -> None:
    """apply: o lote paga o preço do quadro, o saque sai do engine haul, e a página mostra pedra e cristal."""
    if not rules(c):
        return
    text = str(turn.get("narrative") or "")
    for o in turn.get("state_changes") or []:
        why, value = str(o.get("reason") or ""), o.get("value")
        if o.get("path") != "money.copper" or o.get("op") != "inc":
            continue
        head = why.partition("(")[0]
        if why.startswith("leilao:") and value < 0:
            lots = LOT.findall(head)
            ranks = {x: (c.location("loc_portal_" + x.lower().replace("-", "_")) or {}).get("rank_apparent") for x in lots}
            if lots and all(r in ("C", "B", "A") for r in ranks.values()):
                want = sum(price(c, x, r)[0] for x, r in ranks.items())
                if -value != want:
                    rep.error("AUCTION_PRICE", f"{', '.join(lots)}: o lote custa {_br(want)}, o preço do engine board; ninguém cobre depois "
                                               f"(rules/portals.json#auction.rival)")
        if why.startswith("venda_cristal:") and LOT.search(why):
            rep.error("HAUL_BY_HAND", f"o saque de portal sai do engine haul {c.meta.get('id')} <loc_portal…> --turn {turn.get('turn')}, que rola o veio "
                                      f"e separa pedra, cristal e material (rules/economy.json#raid_haul)")
        if why.startswith("saque:") and text and not ("🪨" in text and "💎" in text) and "HAUL_UNSHOWN" not in rep.codes():
            rep.error("HAUL_UNSHOWN", "a página não mostra o que saiu do portal: ponha a linha do engine haul (🪨 pedras, 💎 cristais, 🦴 material)")
