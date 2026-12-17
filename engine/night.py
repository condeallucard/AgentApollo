"""A ordem da noite (só o universo com rules/portals.json#night; achado DEV-20261216-SL-87): o PC escolhe uma vez os ranks e os
lugares, e um comando compra os lotes do dia, manda a tropa dele limpar os que estão abaixo dela, vende o saque e conta o resto
numa tabela curta. O que pede o PC (o portal que se fecha, o forte demais, o chefe que vale uma sombra) para a lista e vira cena.

A verdade de cada lote sai da semente dele, como o tipo e o preço: existe antes de alguém olhar, e ninguém a escolhe.
"""

from __future__ import annotations

from . import dice as dice_mod
from . import portals
from . import rules as R
from .campaign import Campaign
from .errors import EngineError
from .opt_in import _roll, crit_from, seeded, world_rules


def cfg(c: Campaign) -> dict:
    return portals.rules(c).get("night") or {}


def order(c: Campaign) -> dict:
    """A ordem permanente: company.order.night da casa do PC {ranks, places, max}."""
    from .company import mine

    return next((o for f in mine(c).values() if (o := (f["company"].get("order") or {}).get("night"))), {})


def army(c: Campaign) -> int:
    """A faixa da tropa mais forte do PC, pela ficha (a massa com gente na reserva e a nomeada viva); 0 sem tropa."""
    pc, best = c.meta.get("player_character"), 0
    for ch in c.characters().values():
        troop, named = ch.get("troop") or {}, ch.get("shadow") or {}
        ours = (troop.get("owner") == pc and int(troop.get("reserve", 0) or 0) > 0) or (named.get("owner") == pc and ch.get("status") == "alive")
        if ours:
            best = max(best, R.guild_rank_index(c.universe, (ch.get("monster") or {}).get("guild_rank")))
    return best


def free(c: Campaign, ranks: list[str], places: list[str]) -> list[dict]:
    """Os lotes de hoje, abertos por regra (rules/portals.json#auction.owner_at_creation), do rank mais alto para baixo."""
    board, today, out = c.load("world/board.json", {}) or {}, c.today(), []
    for t in world_rules(c).get("daily_tables") or []:
        if t.get("place_prefix") and t["id"] in places:
            out += [{**r, "country": None} for r in board.get(t["id"]) or [] if int(r["day"]) == today and not r.get("by")
                    and not c.location(_lid(r["id"]))]
    for loc in (p for p in places if p.startswith("loc_")):
        out += [{**r, "country": loc} for r in portals.abroad_rows(c, loc, today) if not c.location(_lid(r["id"]))]
    top = c.universe.guild_ranks
    return sorted((r for r in out if r["category"] in ranks), key=lambda r: -top.index(r["category"]))


def _lid(lot: str) -> str:
    return "loc_portal_" + lot.lower().replace("-", "_")


def truth(c: Campaign, row: dict) -> dict:
    """O que há dentro, pela semente do lote (as chances de rules/portals.json#hidden_truth); o aparelho do dia é um só."""
    rule, day, top = portals.rules(c)["hidden_truth"], int(row["day"]), c.universe.guild_ranks
    known = next((x["measure_faulty"] for x in map(c.load, c.listdir("world/locations")) if x.get("kind") == "portal"
                  and x.get("measure_day") == day and "measure_faulty" in x), None)

    def chance(text: str) -> int:  # "1 em 15 por dia de medida" → 15
        return int(text.split(" em ")[1].split()[0])
    faulty = known if known is not None and not row["country"] else \
        seeded(c.meta["id"], "aparelho", row["country"] or "", day)(chance(rule["faulty_device"]["chance"])) == 1
    rng, at = seeded(c.meta["id"], "verdade", row["id"]), top.index(row["category"])
    up, red = rng(2) == 2, rng(chance(rule["red"]["chance"])) == 1 and row["category"] in cfg(c)["red_from"]
    last = top.index("S")
    real = min(last, max(0, at + (1 if up else -1))) if faulty else at
    return {"rank_real": top[min(last, real + 1)] if red else top[real], "red": red, "measure_faulty": bool(faulty),
            "population": _roll(portals.rules(c)["kinds"]["population_dice"], rng), "name_boss": rng(int(cfg(c)["boss"]["one_in"])) == 1,
            "district": rng}


def _place(c: Campaign, row: dict, seen: dict) -> tuple[str, str]:
    """(nome do lugar, parent): o distrito de Seul, a região do país ou o país de fora."""
    where = portals.rules(c)["where"]
    if row["country"]:
        return (c.location(row["country"]) or {}).get("name", row["country"]), row["country"]
    if row["id"].startswith("SEL"):
        names = where["seoul_districts"]["list"]
        return names[seen["district"](len(names)) - 1], "loc_seul"
    return portals.region_of(c, row["id"])["region"], "loc_coreia"


def plan(c: Campaign, ranks: list[str], places: list[str], limit: int | None = None) -> tuple[list[dict], list[dict]]:
    """(os lotes que a bolsa paga, os que ficaram sem dinheiro), com o preço de cada um."""
    purse = int(((c.character(c.meta["player_character"]) or {}).get("money") or {}).get("copper", 0) or 0)
    buy, left = [], []
    for row in free(c, ranks, places):
        pay = portals.price(c, row["id"], row["category"])[0]
        ok = pay <= purse and (limit is None or len(buy) < limit)
        (buy if ok else left).append({**row, "pay": pay})
        purse -= pay if ok else 0
    return buy, left


def _settings(c: Campaign, ranks, places, limit) -> tuple[list[str], list[str], int | None]:
    rule, have = cfg(c), order(c)
    if not rule:
        raise EngineError("NIGHT", "este universo não tem rules/portals.json#night")
    ranks, places = ranks or have.get("ranks") or [], places or have.get("places") or []
    known = {t["id"] for t in world_rules(c).get("daily_tables") or [] if t.get("place_prefix")}
    bad = [x for x in ranks if x not in rule["ranks"]] + [x for x in places if x not in known and not c.location(x)]
    if not ranks or not places or bad:
        raise EngineError("NIGHT", f"a ordem da noite pede ranks ({'|'.join(rule['ranks'])}) e lugares ({'|'.join(sorted(known))}|loc_<país>)"
                                   + (f"; não servem: {', '.join(bad)}" if bad else f": {rule['how']}"))
    return ranks, places, limit or have.get("max")


def preview(c: Campaign, ranks=None, places=None, limit=None) -> dict:
    ranks, places, limit = _settings(c, ranks, places, limit)
    buy, left = plan(c, ranks, places, limit)
    lines = [f"   {r['category']} " + portals.lot_text(c, r, "hoje") for r in buy]
    head = f"🌙 a noite de hoje: {len(buy)} lotes por {portals._bi(sum(r['pay'] for r in buy))}" + (f"; {len(left)} ficam de fora" if left else "")
    return {"lots": buy, "lines": [head, *lines]}


def turn_line(c: Campaign) -> str | None:
    """🌙 no turn new, com a ordem dada: quantos lotes do dia ainda esperam."""
    have = order(c)
    if not cfg(c) or not have.get("ranks"):
        return None
    if wait := [x for x in map(c.load, c.listdir("world/locations")) if x.get("night_wait") and not x.get("closed")]:
        return f"🌙 a tropa parou, e espera o PC: " + " · ".join(
            f"{x['name']}, mais {max(0, int(x['clock']['segments']) - 1 - int(x['clock']['filled']))} dia(s) [{x['id']}]" for x in wait) \
            + f". Sem ele, {cfg(c)['unattended']['what']}"
    buy = plan(c, have["ranks"], have.get("places") or [], have.get("max"))[0]
    return buy and (f"🌙 ordem da noite: {len(buy)} lotes de hoje esperam (engine night {c.root.name} --turn T, no turno que passa a noite)") or None


def run(c: Campaign, tid: str, ranks=None, places=None, limit=None, rng=None) -> dict:
    """``engine night --turn``: compra, limpa, vende e anexa tudo ao turno proposto; devolve a tabela da página."""
    from .apply_base import turn_rel
    from .checks import _engine_roll, attach_roll

    ranks, places, limit = _settings(c, ranks, places, limit)
    rel, pc, rule, u = turn_rel(c, tid), c.meta["player_character"], cfg(c), c.universe
    if c.load_copy(rel).get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se grava a noite em turno proposto ({tid})")
    force = army(c)
    if not force:
        raise EngineError("NIGHT", "o PC não tem tropa dele para mandar: os portais ele limpa em cena")
    buy, left = plan(c, ranks, places, limit)
    if not buy:
        raise EngineError("NIGHT", "nenhum lote de hoje nesses ranks e lugares que a bolsa pague")
    ch, ops, rows, done, stops = c.character(pc), [], {}, [], []

    def op(kind, file, path, value, why):
        ops.append({"by": "gm", "op": kind, "file": file, **({"path": path} if path else {}), "value": value, "reason": why})
    for row in buy:
        seen, lot, lid = truth(c, row), row["id"], _lid(row["id"])
        name, parent = _place(c, row, seen)
        why = "o portal se fechou atrás da tropa: é Vermelho, e só abre com a morte do chefe" if seen["red"] else \
            "o que há dentro é forte demais para a tropa sozinha" if R.guild_rank_index(u, seen["rank_real"]) >= force else \
            "a massa caiu, e o chefe ficou de pé: é dos que valem uma sombra com nome" if seen["name_boss"] else ""
        age = c.today() - int(row["day"])
        op("inc", c.character_path(pc), "money.copper", -row["pay"], f"leilao:{lot} (rules/portals.json#auction.close.pay)")
        op("create", f"world/locations/{lid}.json", None, {
            "id": lid, "canon_ref": None, "name": f"Portal {row['category']} de {name} ({lot})", "kind": "portal",
            "parent": parent if c.location(parent) else "loc_coreia", "fauna_band": [seen["rank_real"]] * 2,
            "state": f"Portal {row['category']} em {name}, tipo {portals.kind_of(c, lot)['label']}, direito do PC pela ordem da noite; "
                     + (f"aberto: {why}" if why else "limpo pela tropa dele, fechado"),
            "rank_apparent": row["category"], "rank_real": seen["rank_real"], "rights_owner": pc, "red": seen["red"],
            **({"time_ratio": portals.rules(c)["red"].get("ratio", 24)} if seen["red"] else {}), "measure_day": int(row["day"]),
            "measure_faulty": seen["measure_faulty"], "population": seen["population"],
            **({"night_wait": True} if why else {}),
            "clock": {"name": "ruptura", "segments": 7, "filled": age, "cadence_days": 1, "next_tick_day": c.today() + 1,
                      "on_complete": "o portal rompe e os monstros saem"}, "closed": not why},
           f"ordem da noite: o direito do {lot} faz o portal lugar (rules/portals.json#place.when)")
        rows[lid] = {**row, **seen, "name": name}
        (stops if why else done).append((lid, why))
    data = c.load_copy(rel)
    data.setdefault("state_changes", []).extend(ops)
    c.write_now(rel, data)
    ops, got = [], portals.haul(c, [x for x, _ in done], tid, rng) if done else {"net": 0, "rows": [], "rolls": []}
    roller, dice, spoils = rng or dice_mod.default_rng, list(got["rolls"]), []
    kills: dict = {}
    for lid, _ in done:
        real, herd = rows[lid]["rank_real"], round(rows[lid]["population"] * portals.kind_of(c, rows[lid]["id"], real=rows[lid]["measure_faulty"])["population"])
        kills.setdefault(real, [0, 0])
        kills[real] = [kills[real][0] + herd, kills[real][1] + 1]
    table, cap = list(c.universe.rules("economy")["essence_stones"]["by_rank"]), "S"
    for rank, (_, bosses) in kills.items():  # o espólio dos chefes do rank: um dado do PC por rank, a mesma regra do chefe em cena
        rec = _engine_roll(c, "1d20", f"drop dos chefes {rank} da noite", tid, None, roller)
        nat = int(rec.pop("_natural", None) or rec["total"])
        attach_roll(c, tid, {**rec, "actor": pc, "why": rule["spoils"]["source_rule"]})
        dice.append((f"drop {rank}", rec["total"]))
        crit, above = nat >= crit_from(c, ch), table[min(table.index(rank) + 1, table.index(cap))]
        spoils += [(rank, bosses), (above, bosses)] if crit else [(rank, bosses * 2)] if nat >= 15 else [(rank, bosses)]
    piles: dict = {}
    for rank, n in spoils:
        piles[rank] = piles.get(rank, 0) + n
    container = (c.universe.rules("system")["shop"]["sell_to_shop"])["container"]
    for rank, n in piles.items():
        op("append", c.character_path(pc), "inventory.carried", {
            "id": f"espolio_{rank.lower()}_{tid.lower()}", "name": f"Espólio dos chefes, rank {rank}", "qty": n, "weight_kg": 0, "value_copper": 0,
            "rank": rank, "kind": "material", "container": container, "note": rule["spoils"]["note"]}, f"drop do Sistema: chefes da noite ({tid})")
    gain = 0
    if "xp" in (ch.get("stats") or {}):
        lv, by = u.rules("progression")["levels"], u.rules("progression")["levels"]["xp_by_kill"]
        gain = sum((herd + bosses * int(by["boss_factor"])) * int(by["by_rank"][rank]) for rank, (herd, bosses) in kills.items())
        xp = int(ch["stats"]["xp"]) + gain
        if gain:
            op("inc", c.character_path(pc), "stats.xp", gain, "abate:" + ", ".join(f"{r}:{h} e {b} chefe(s)" for r, (h, b) in kills.items()))
        up = sum(1 for need in lv["xp"] if xp >= need) - int(ch["stats"]["level"])
        if up > 0:
            op("inc", c.character_path(pc), "stats.level", up, f"nivel:{int(ch['stats']['level']) + up}")
            op("inc", c.character_path(pc), "stats.points.unspent", up * int(lv["points_per_level"]), f"nivel:{int(ch['stats']['level']) + up}")
            for k, box in ch["stats"].items():  # o nível enche as reservas (rules/system.json#level_up)
                if isinstance(box, dict) and {"current", "max"} <= set(box):
                    op("set", c.character_path(pc), f"stats.{k}.current", box["max"], f"nivel:{int(ch['stats']['level']) + up}")
    data = c.load_copy(rel)
    data.setdefault("state_changes", []).extend(ops)
    c.write_now(rel, data)

    by_lot, paid = {x["place"]: x for x in got["rows"]}, sum(r["pay"] for r in buy)

    def inside(lid: str) -> str:
        return f"; por dentro era {rows[lid]['rank_real']}" if rows[lid]["rank_real"] != rows[lid]["category"] else ""
    lines = [f"🌙 A noite: {len(buy)} portais comprados, {len(done)} limpos"]
    lines += [f"   {rows[lid]['category']} {rows[lid]['name']} ({rows[lid]['id']}, {by_lot[lid]['kind']}{inside(lid)}): −{portals._bi(rows[lid]['pay'])}, "
              f"+{portals._bi(by_lot[lid]['net'])}" for lid, _ in done]
    lines += [f"   ⛔ {rows[lid]['category']} {rows[lid]['name']} ({rows[lid]['id']}): {why}. Espera o PC até o dia {int(rows[lid]['day']) + 5} [{lid}]" for lid, why in stops]
    if done:
        total = {k: sum(x[k] for x in got["rows"]) for k in ("stones", "crystals", "material")}
        lines.append(f"   🪨 {portals._bi(total['stones'])} em pedras · 💎 {portals._bi(total['crystals'])} em cristais · 🦴 {portals._bi(total['material'])} em material · "
                     f"líquido +{portals._bi(got['net'])}, menos {portals._bi(paid)} de lotes")
        lines.append("   🎁 espólio dos chefes: " + ", ".join(f"{n} de rank {r}" for r, n in piles.items()) + f". {rule['spoils']['note']}")
    if gain:
        lines.append(f"   [XP] +{portals._br(gain)}" + (f"; subiu {up} nível(is), {up * int(lv['points_per_level'])} pontos livres" if up > 0 else ""))
    if dice:
        lines.append("🎲 a noite: " + " · ".join(f"{k} {v}" for k, v in dice))
    if any(r["measure_faulty"] for r in rows.values()):
        lines.append("   📡 o aparelho da Associação errou a medida do dia, e quem entrou viu (rules/portals.json#hidden_truth.faulty_device.discovered)")
    if left:
        lines.append(f"   {len(left)} lote(s) de fora, pela bolsa ou pelo limite da ordem")
    return {"lines": lines, "net": got["net"] - paid, "stops": [x for x, _ in stops]}
