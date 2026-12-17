"""A Loja do Sistema que gasta o ouro: melhoria e habilidade à venda, o reforço +1 a +10 da peça que fica e a peça única da
campanha (rules/system.json#shop.catalog e #equipment.reinforce; autor 2026-12-16, DEV-20261216-SL-80). Inerte sem a Loja."""

from __future__ import annotations

import json
import re

from . import rules as R
from .campaign import Campaign
from .errors import EngineError, Report

REF = "rules/system.json#equipment.reinforce"
SALE = "rules/system.json#shop.sell_to_shop"


def _cfg(c: Campaign) -> tuple[dict, dict, dict]:
    system = c.universe.optional_rules("system")
    catalog = ((system.get("shop") or {}).get("catalog") or {})
    return catalog, catalog.get("items") or {}, (system.get("equipment") or {}).get("reinforce") or {}


def price(c: Campaign, item: str, rank: str, level=None) -> int | None:
    """O preço fixo do catálogo: 'mult' × a tabela do rank, ou o por nível (melhoria). None = a regra não dá preço."""
    catalog, items, _ = _cfg(c)
    spec = items.get(item) or {}
    base = (catalog.get("equipment_by_rank") or {}).get(rank)
    if "price_total" in spec:
        return int(spec["price_total"])
    mult = (spec.get("mult_by_level") or {}).get(str(level).lower()) if "mult_by_level" in spec else spec.get("mult")
    return round(base * mult) if base and mult else None


def steps_cost(c: Campaign, rank: str, old: int, new: int) -> int:
    """O custo de levar a peça de +old a +new: cada + custa o número dele × a fração do preço da peça do rank."""
    catalog, _, cfg = _cfg(c)
    return round(catalog["equipment_by_rank"][rank] * cfg["mult_per_plus"]) * sum(range(old + 1, new + 1))


def bonus(c: Campaign, rank: str, plus: int) -> int:
    """O que o +n soma em cada atributo da peça: no máximo, dobra a tabela do rank."""
    _, _, cfg = _cfg(c)
    table = c.universe.rules("system")["equipment"]["attribute_by_rank"]
    return int(table[rank]) * int(plus) // int(cfg["max"])


def _money(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _pc(c: Campaign) -> dict:
    ch = c.character(c.meta.get("player_character") or "")
    if not ch or not _cfg(c)[2]:
        raise EngineError("NO_SHOP", "este universo ou este PC não tem a Loja (rules/system.json#shop)")
    return ch


def _item(ch: dict, iid: str) -> dict:
    found = next((i for i in (ch.get("inventory") or {}).get("carried") or [] if i.get("id") == iid), None)
    if not found:
        raise EngineError("SHOP_ITEM", f"{iid} não está no inventário do PC")
    return found


def is_piece(c: Campaign, item: dict) -> bool:
    """A peça do Sistema (rank e lugar no corpo): é ela que se reforça e é ela que se gasta no reforço."""
    equipment = c.universe.rules("system")["equipment"]
    kinds = {k for group in equipment["slots"].values() for k in group}
    return item.get("rank") in equipment["attribute_by_rank"] and bool(item.get("weapon") or item.get("kind") in kinds)


def unique_name(c: Campaign) -> str:
    """O nome da peça única é fixo na campanha, pela semente dela: a Loja mostra o mesmo desde o primeiro dia."""
    import hashlib

    names = _cfg(c)[1]["peca_unica"]["names"]
    return names[int(hashlib.sha256(c.id.encode()).hexdigest(), 16) % len(names)]


def _top_attributes(ch: dict) -> list[str]:
    attrs = ch["stats"]["attributes"]
    return sorted(attrs, key=lambda a: -int(attrs[a]))[:2]


def text(c: Campaign) -> str:
    """A janela: cada item com o preço de todos os ranks até o do Jogador, o que o ouro compra e o que dá para reforçar."""
    ch, (catalog, items, cfg) = _pc(c), _cfg(c)
    u, gold = c.universe, int((ch.get("money") or {}).get(_cfg(c)[2]["currency"], 0))
    top = min(u.rank_index(R.attribute_rank(u, ch) or u.ranks[0]), u.rank_index(list(catalog["equipment_by_rank"])[-1]))
    ranks = u.ranks[:top]
    out = [f"[Loja] saldo {_money(gold)} de {cfg['currency']}"]
    for key, spec in items.items():
        rows = [(None, spec)] if "mult_by_level" not in spec else [(lv, spec) for lv in spec["mult_by_level"]]
        for lv, _ in rows:
            name = spec.get("label", key) + (f" → Nv.{lv}" if lv else "")
            if "price_total" in spec:
                out.append(f"  {name} «{unique_name(c)}»: {_money(price(c, key, 'S'))} · +{spec['attribute']} em "
                           f"{' e '.join(_top_attributes(ch))} (os dois maiores dele), uma na campanha"
                           + (" · já comprada" if any(i.get("id") == spec["id"] for i in ch["inventory"]["carried"]) else ""))
            elif price(c, key, ranks[-1], lv):
                out.append(f"  {name}: " + " · ".join(f"{r} {_money(price(c, key, r, lv))}" for r in ranks)
                           + f" → o saldo compra {gold // price(c, key, ranks[-1], lv)} no {ranks[-1]}")
    worn = set((ch["inventory"].get("equipped") or {}).values())
    pieces = [i for i in ch["inventory"]["carried"] if is_piece(c, i)]
    fuel: dict[str, list[str]] = {}
    for i in pieces:
        if i["id"] not in worn and not i.get("plus") and not i.get("set") and not i.get("unique"):
            fuel.setdefault(i["rank"], []).append(i["id"])
    for i in pieces:
        if i["id"] in worn:
            n = int(i.get("plus", 0))
            out.append(f"  reforço: {i.get('name')} (+{n}, {i['rank']})" + (
                " no máximo" if n >= cfg["max"] else f" → +{n + 1}: {_money(steps_cost(c, i['rank'], n, n + 1))} e uma peça {i['rank']} "
                f"(tem {len(fuel.get(i['rank'], []))} fora do corpo)") + f" · {i['id']}")
    for r, ids in fuel.items():
        out.append(f"  peças {r} que servem de material: {', '.join(ids)}")
    out.append("  comprar: engine shop <c> --reforco <item> --pecas <id,id…> | --melhoria \"<habilidade>\" | --unica <arma> | --vender <id,id…> "
               "--turn T (grava as ops); o resto, a op de rules/system.json#shop.catalog.rule")
    return "\n".join(out)


def turn_line(c: Campaign) -> str | None:
    """⚒️ no turn new, uma vez por dia: o ouro parado e o que ele compra (o Mestre não lembrou da Loja com 4,78 bi parados)."""
    from .world import scene_turns

    catalog, _, cfg = _cfg(c)
    ch = c.character(c.meta.get("player_character") or "") or {}
    last = next(iter(scene_turns(c)), None)
    if not cfg or not ch or (last and int((last.get("clock_before") or {}).get("absolute_day", -1)) >= c.today()):
        return None
    gold, rank = int((ch.get("money") or {}).get(cfg["currency"], 0)), list(catalog["equipment_by_rank"])
    rank = rank[min(c.universe.rank_index(R.attribute_rank(c.universe, ch) or c.universe.ranks[0]), len(rank)) - 1]
    if gold < int(cfg["idle_from"]) * catalog["equipment_by_rank"][rank]:
        return None
    worn = set((ch["inventory"].get("equipped") or {}).values())
    fuel = sum(is_piece(c, i) and i["rank"] == rank and i["id"] not in worn and not i.get("plus") for i in ch["inventory"]["carried"])
    return (f"⚒️ {_money(gold)} de {cfg['currency']} parados e {fuel} peça(s) {rank} fora do corpo: a janela da Loja oferece o reforço, a "
            f"melhoria ou a habilidade nova na primeira folga do dia (engine shop {c.root.name}; {REF})")


def _sale(c: Campaign) -> dict:
    return (c.universe.optional_rules("system").get("shop") or {}).get("sell_to_shop") or {}


def _sellable(c: Campaign, ch: dict) -> dict[str, int]:
    """id → ouro de cada item que a Loja compra: a peça ou o material que veio do Sistema, fora do corpo (consumível e chave, não)."""
    table, rule = _cfg(c)[0]["equipment_by_rank"], _sale(c)
    worn = set((ch["inventory"].get("equipped") or {}).values())
    return {i["id"]: table[i["rank"]] // int(rule["divisor"]) * int(i.get("qty", 1)) for i in ch["inventory"]["carried"]
            if i.get("container") == rule["container"] and i.get("rank") in table and i["id"] not in worn and not i.get("unique")
            and (is_piece(c, i) or i.get("kind") in (None, "material"))}


def sale_line(c: Campaign, said: str) -> str | None:
    """🏷️ no turn new, quando o jogador fala em vender: é a Loja, em segredo (autor 2026-12-16; o T000238 da klein levou 32 peças ao leilão)."""
    ch = c.character(c.meta.get("player_character") or "") or {}
    if not _sale(c).get("divisor") or not ch or not re.search(r"\bvend", R.fold(said)) or "leil" in R.fold(said):
        return None
    got = _sellable(c, ch)
    return got and (f"🏷️ Vender item do Sistema é na Loja, por ouro e em segredo: {len(got)} fora do corpo valem {_money(sum(got.values()))} de "
                    f"{_cfg(c)[2]['currency']} (engine shop {c.root.name} --vender <id,id…> --turn T). Leilão e comprador humano, só com o "
                    f"jogador pedindo leilão ({SALE})") or None


def sell(c: Campaign, ids: list[str], tid: str) -> dict:
    """Vende à Loja: o item sai da ficha e o ouro entra, pela conta da regra."""
    ch, coin = _pc(c), _cfg(c)[2]["currency"]
    worth, ops, lines = _sellable(c, ch), [], []
    for iid in dict.fromkeys(ids):
        item = _item(ch, iid)
        if iid not in worth:
            raise EngineError("SHOP_SALE", f"{iid}: a Loja compra a peça e o material com rank que vieram do Sistema, fora do corpo ({SALE})")
        why = f"loja:venda:{item['rank']}:{iid}"
        ops += [{"op": "remove", "path": "inventory.carried", "match": {"id": iid}, "reason": why},
                {"op": "inc", "path": f"money.{coin}", "value": worth[iid], "reason": why}]
        lines.append(f"🏷️ {item['name']} ({item['rank']}) → {_money(worth[iid])} de {coin}")
    _write(c, tid, ops)
    return {"lines": lines, "gold": sum(worth[i] for i in dict.fromkeys(ids))}


def _check_sale(c: Campaign, rep: Report, rel: str, old_i: dict, ops: list[dict]) -> None:
    """O item do Sistema só é vendido a gente quando o jogador pediu o leilão no turno citado (SHOP_SALE)."""
    for o in ops:
        ref = (o.get("match") or {}).get("id") or (re.search(r"^inventory\.carried\[id=([^\]]+)\]$", str(o.get("path"))) or [None, None])[1]
        why = R.fold(str(o.get("reason") or ""))
        if o.get("op") != "remove" or (old_i.get(ref) or {}).get("container") != _sale(c).get("container", "-") \
                or "loja" in why or not re.search(r"vend|leil|mercado", why):
            continue
        asked = re.search(r"leilao:(t\d+)", why)
        said = (c.load(f"turns/{asked[1].upper()}.json", {}) or {}).get("player_input") if asked else ""
        if "leil" not in R.fold(str(said or "")):
            rep.error("SHOP_SALE", f"{rel}: {ref} é do Sistema e se vende na Loja (engine shop {c.id} --vender {ref} --turn T); a gente, só "
                                   f"com reason leilao:<o turno em que o jogador pediu o leilão> ({SALE})")


def _write(c: Campaign, tid: str, ops: list[dict]) -> None:
    rel = f"turns/{tid}.json"
    turn = c.load_copy(rel)
    file = c.character_path(c.meta["player_character"])
    turn.setdefault("state_changes", []).extend({**o, "file": file, "by": "gm"} for o in ops)
    c.write_now(rel, turn)


def _pay(c: Campaign, amount: int, reason: str, ch: dict) -> dict:
    coin = _cfg(c)[2]["currency"]
    have = int((ch.get("money") or {}).get(coin, 0))
    if have < amount:
        raise EngineError("SHOP_FUNDS", f"custa {_money(amount)} de {coin} e o saldo é {_money(have)}")
    return {"op": "inc", "path": f"money.{coin}", "value": -amount, "reason": reason}


def reinforce(c: Campaign, iid: str, pieces: list[str], tid: str) -> dict:
    """Sobe a peça um + por peça do mesmo rank gasta; nunca falha. No +5 e no +10 ela ganha o efeito próprio (a técnica presa)."""
    ch, (_, _, cfg) = _pc(c), _cfg(c)
    item = _item(ch, iid)
    if not is_piece(c, item):
        raise EngineError("REINFORCE", f"{iid} não é peça do Sistema com rank ({REF})")
    worn = set((ch["inventory"].get("equipped") or {}).values())
    for pid in pieces:
        p = _item(ch, pid)
        if pid == iid or pid in worn or pieces.count(pid) > 1 or not is_piece(c, p) or p["rank"] != item["rank"]:
            raise EngineError("REINFORCE", f"{pid}: o material é uma peça {item['rank']} diferente, fora do corpo e gasta uma vez só ({REF})")
    old = int(item.get("plus", 0))
    new = old + len(pieces)
    if not pieces or new > cfg["max"]:
        raise EngineError("REINFORCE", f"{item['name']} está em +{old}: cabem de 1 a {cfg['max'] - old} peças ({REF})")
    cost, why = steps_cost(c, item["rank"], old, new), f"loja:reforco:{item['rank']}:{iid}"
    base = f"inventory.carried[id={iid}]"
    gain = bonus(c, item["rank"], new) - bonus(c, item["rank"], old)
    attrs = [a for a in item.get("mechanics") or {} if a in c.universe.attributes]
    ops = [_pay(c, cost, why, ch)]
    ops += [{"op": "remove", "path": "inventory.carried", "match": {"id": p}, "reason": why} for p in pieces]
    ops += [{"op": "set", "path": f"{base}.plus", "value": new, "reason": why}]
    ops += [{"op": "inc", "path": f"{base}.mechanics.{a}", "value": gain, "reason": why} for a in attrs if gain]
    _write(c, tid, ops)
    lines = [f"⚒️ {item['name']} +{old} → +{new} · {_money(cost)} de {cfg['currency']} e {len(pieces)} peça(s) {item['rank']}"
             + (f" · {', '.join(f'{a} +{gain}' for a in attrs)}" if gain else "")]
    if any(old < n <= new for n in cfg["effect_at"]):
        lines.append(f"  o efeito próprio: {cfg['effect_how'].replace('<item>', iid)}")
    return {"lines": lines, "cost": cost, "plus": new}


def upgrade(c: Campaign, name: str, tid: str, attr: str | None = None) -> dict:
    """Sobe a habilidade da forja um nível pela Loja; a mecânica sai da linha do molde, com o texto que ela já tinha."""
    from .validate import mold_line

    ch, u = _pc(c), c.universe
    tech = next((t for t in ch["abilities"].get("techniques") or [] if R.fold(t.get("name") or "") == R.fold(name)), None)
    level = {"1": 2, "2": "max"}.get(str((tech or {}).get("level")).lower())
    if not tech or not tech.get("mold") or not level or tech.get("item"):
        raise EngineError("SHOP_SKILL", f"'{name}' não sobe na Loja: só a habilidade com molde, abaixo da max e que não é efeito de peça "
                                        f"(rules/system.json#shop.catalog.items.melhoria_de_habilidade)")
    if level == "max" and isinstance(tech["mold"], list):
        raise EngineError("SHOP_SKILL", f"'{name}' já é a forma final (rules/system.json#skills.evolution)")
    old, new, mine = dict(tech.get("mechanics") or {}), {}, [k for k in tech.get("mechanics") or {} if k in u.attributes]
    for k, v in mold_line(u, {**tech, "level": level}).items():
        if k == "<ATR>":
            new[mine[0]] = v
        elif k.startswith("<"):
            if attr not in u.attributes or attr == mine[0]:
                raise EngineError("SHOP_SKILL", f"a max de '{name}' soma um segundo atributo: diga --atributo, outro que não {mine[0]}")
            new[attr] = v
        else:
            new[k] = {kk: (old.get(k) or {}).get(kk) if vv == "*" else vv for kk, vv in v.items()} if isinstance(v, dict) else v
            if isinstance(v, dict) and None in new[k].values():
                raise EngineError("SHOP_SKILL", f"a linha pede texto que a habilidade não tinha ({k}): grave pela op, com "
                                                f"{json.dumps(v, ensure_ascii=False)} (rules/system.json#skills.forge)")
    if new == old:
        raise EngineError("SHOP_DEAD", f"'{name}' Nv.{level} não muda nada no rank {tech['rank']}: a Loja não vende degrau vazio")
    cost, why = price(c, "melhoria_de_habilidade", tech["rank"], level), f"loja:melhoria_de_habilidade:{tech['rank']}:{tech['name']}"
    base = f"abilities.techniques[name={tech['name']}]"
    _write(c, tid, [_pay(c, cost, why, ch), {"op": "set", "path": f"{base}.level", "value": level, "reason": why},
                    {"op": "set", "path": f"{base}.mechanics", "value": new, "reason": why}])
    return {"lines": [f"⭐ {tech['name']} Nv.{tech['level']} → Nv.{level} · {_money(cost)} · {json.dumps(new, ensure_ascii=False)}"],
            "cost": cost, "level": level}


def buy_unique(c: Campaign, weapon: str, tid: str) -> dict:
    """A peça única: a arma do jeito que o Jogador luta, com os dois maiores atributos dele e o nome fixo da campanha."""
    ch, spec = _pc(c), _cfg(c)[1]["peca_unica"]
    if any(i.get("id") == spec["id"] for i in ch["inventory"]["carried"]):
        raise EngineError("SHOP_UNIQUE", "a peça única é uma na campanha e já é dele (rules/system.json#shop.catalog.items.peca_unica)")
    if weapon not in c.universe.rules("combat")["weapon_damage"]:
        raise EngineError("SHOP_UNIQUE", f"arma {weapon!r} fora de rules/combat.json#weapon_damage")
    why = f"loja:peca_unica:{spec['rank']}:{spec['id']}"
    value = {"id": spec["id"], "name": unique_name(c), "qty": 1, "weight_kg": 0.5, "value_copper": 0, "weapon": weapon, "rank": spec["rank"],
             "unique": True, "mechanics": {a: spec["attribute"] for a in _top_attributes(ch)}, "container": spec["container"]}
    _write(c, tid, [_pay(c, price(c, "peca_unica", spec["rank"]), why, ch),
                    {"op": "append", "path": "inventory.carried", "value": value, "reason": why}])
    return {"lines": [f"👑 {value['name']} · {weapon} {spec['rank']} · {json.dumps(value['mechanics'])} · {_money(spec['price_total'])}",
                      f"  o efeito próprio: {spec['effect_how']}"], "item": value}


def check_sheet(c: Campaign, rep: Report, rel: str, before: dict, after: dict, ops: list[dict]) -> None:
    """A compra fecha a conta: o preço do catálogo, o + com o ouro, as peças e a soma certa, o efeito próprio no +5 e no +10."""
    _, items, cfg = _cfg(c)
    if not cfg:
        return
    coin = f"money.{cfg['currency']}"
    paid: dict[tuple, int] = {}
    for o in ops:
        parts = str(o.get("reason") or "").split(":")
        if o.get("path") == coin and o.get("op") == "inc" and parts[0] == "loja" and len(parts) > 2 and parts[1] != "venda":
            key = next((k for k in items if parts[1].startswith(k)), parts[1])
            rank = parts[2].split()[0] if parts[2].split() else ""
            if key in ("reforco", "melhoria_de_habilidade", "habilidade_nova"):
                paid[(key, rank, ":".join(parts[3:]).strip())] = paid.get((key, rank, ":".join(parts[3:]).strip()), 0) - int(o["value"])
            elif key not in items:
                rep.error("SHOP_PRICE", f"{rel}: '{parts[1]}' não está no catálogo da Loja (rules/system.json#shop.catalog.items)")
            elif not price(c, key, rank) or -int(o["value"]) <= 0 or -int(o["value"]) % price(c, key, rank):
                rep.error("SHOP_PRICE", f"{rel}: {key} {rank} custa {_money(price(c, key, rank) or 0)} cada, o preço fixo do catálogo "
                                        f"(engine shop {c.id}; rules/system.json#shop.catalog)")
    old_i = {i.get("id"): i for i in (before.get("inventory") or {}).get("carried") or [] if isinstance(i, dict)}
    new_i = {i.get("id"): i for i in (after.get("inventory") or {}).get("carried") or [] if isinstance(i, dict)}
    old_t = {t.get("name"): t for t in (before.get("abilities") or {}).get("techniques") or [] if isinstance(t, dict)}
    new_t = {t.get("name"): t for t in (after.get("abilities") or {}).get("techniques") or [] if isinstance(t, dict)}
    _check_sale(c, rep, rel, old_i, ops)
    attrs = c.universe.attributes
    for iid, item in new_i.items():
        was, now = int((old_i.get(iid) or {}).get("plus", 0)), int(item.get("plus", 0))
        effect = next((t for t in new_t.values() if t.get("item") == iid), None)
        if now > was:
            rank = item.get("rank")
            got = paid.pop(("reforco", rank, iid), 0)
            spent = [o for o in ops if o.get("op") == "remove" and str(o.get("reason") or "") == f"loja:reforco:{rank}:{iid}"
                     and (old_i.get((o.get("match") or {}).get("id")) or {}).get("rank") == rank
                     and is_piece(c, old_i[o["match"]["id"]])]
            m0, m1 = ((old_i.get(iid) or {}).get("mechanics") or {}), item.get("mechanics") or {}
            gain = bonus(c, rank, now) - bonus(c, rank, was) if rank in c.universe.ranks else 0
            if now > cfg["max"] or got != steps_cost(c, rank, was, now) or len(spent) != now - was \
                    or any(m1.get(a, 0) - m0.get(a, 0) != gain for a in m0 if a in attrs):
                rep.error("REINFORCE", f"{rel}: {item.get('name')} +{was} → +{now} sem a conta da Loja: use engine shop {c.id} --reforco "
                                       f"{iid} --pecas <id,…> --turn T ({REF})")
        want = "max" if item.get("unique") else (None, "1", "2")[sum(now >= n for n in cfg["effect_at"])]
        changed = now > was or (item.get("unique") and iid not in old_i)
        if changed and want and str((effect or {}).get("level")).lower() != want:
            how = items["peca_unica"]["effect_how"] if item.get("unique") else cfg["effect_how"]
            rep.error("REINFORCE_EFFECT", f"{rel}: {item.get('name')} sem o efeito próprio Nv.{want}: {how.replace('<item>', iid)}")
    for (key, rank, name), value in paid.items():
        t0, t1 = old_t.get(name), new_t.get(name)
        level = str((t1 or {}).get("level")).lower()
        fine = False
        if key == "melhoria_de_habilidade" and t0 and t1 and t1.get("mold") and not t1.get("item"):
            fine = (str(t0.get("level")).lower(), level) in (("1", "2"), ("2", "max")) and t0.get("mechanics") != t1.get("mechanics")
        elif key == "habilidade_nova":
            fine = t1 is not None and t0 is None and isinstance(t1.get("mold"), str) and level == "1"
        if not fine or (t1 or {}).get("rank") != rank or value != price(c, key, rank, level):
            rep.error("SHOP_SKILL", f"{rel}: {key} {rank} '{name}' não fecha: a reason é loja:{key}:<rank>:<nome da habilidade>, o preço é o do "
                                    f"catálogo e a ficha muda no mesmo turno (engine shop {c.id}; rules/system.json#shop.catalog.items)")
