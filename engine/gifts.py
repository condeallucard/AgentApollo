"""O dom e a vida da sombra nomeada (rules/system.json#shadows.gifts e #speech, opt-in do universo; DEV-20261218-SL-94 e SL-96).

O chefe nasce com o que sabe fazer, a sombra dele guarda, e o número sai sempre do molde. O mesmo comando grava a voz, a vontade
e a amiga ou rival na legião, uma sombra ou todas de uma vez."""

from __future__ import annotations

from . import rules as R
from .campaign import Campaign
from .errors import EngineError

LIFE = ("personality", "voice", "wants", "bond")


def rules(u) -> dict:
    return ((u.optional_rules("system") or {}).get("shadows") or {}).get("gifts") or {}


def of(ch: dict) -> list[dict]:
    return [t for t in (ch.get("abilities") or {}).get("techniques") or [] if isinstance(t, dict)]


def due(u, ch: dict) -> int:
    """Quantos dons faltam: ao chefe pelo rank, à sombra pela patente. A técnica de quem foi gente conta como dom."""
    spec, mon = rules(u), ch.get("monster") or {}
    if not spec or ch.get("troop"):
        return 0
    if shade := ch.get("shadow"):
        want = spec["shadow_count"].get(shade.get("patente"), 1)
    else:
        want = spec["boss_count"].get(mon.get("guild_rank"), 0) if mon.get("boss") else 0
    return max(0, int(want) - len(of(ch)))


def level(u, owner: dict | None) -> int | str:
    """O nível do dom da legião: o da Extração do dono (#shadows.gifts.level_from)."""
    tech = next((t for t in of(owner or {}) if t.get("name") == rules(u).get("level_from")), {})
    return {"2": 2, "max": "max"}.get(str(tech.get("level")).lower(), 1)


def flame(u, owner: dict | None) -> str:
    return (rules(u).get("flame") or {}).get(str(level(u, owner)), "")


def build(u, spec: dict, rank: str, lv, source: str) -> dict:
    """O dom com a mecânica da linha do molde; o texto (when, counter) é de quem escreve, o número nunca."""
    from .validate import mold_line

    cap = ((u.rules("system").get("skills") or {}).get("forge") or {}).get("rank_cap", u.ranks[-1])
    rank = rank if u.rank_index(rank) <= u.rank_index(cap) else cap
    tech = {"name": spec.get("name"), "gift": True, "mold": spec.get("mold"), "level": lv, "rank": rank, "effect": spec.get("effect"),
            **{k: spec[k] for k in ("when", "counter") if spec.get(k)}, "source": source}
    if not all(str(tech.get(k) or "").strip() for k in ("name", "mold", "effect")):
        raise EngineError("GIFT", f"dom pede mold, name e effect: {spec}")
    if tech["mold"] not in rules(u)["molds"]:
        raise EngineError("GIFT", f"mold {tech['mold']!r} ∈ {', '.join(rules(u)['molds'])} (rules/system.json#shadows.gifts.molds)")
    if any("advantage" in mold_line(u, {**tech, "level": x}) for x in (1, 2, "max")) and not (tech.get("when") and tech.get("counter")):
        raise EngineError("GIFT", f"o dom {tech['name']} ({tech['mold']}) pede when (quando vale) e counter (o que o desfaz)")
    line = mold_line(u, tech)
    if "advantage" in line:
        line["advantage"] = {**line["advantage"], "when": tech["when"], "counter": tech["counter"]}
    return {**tech, "mechanics": line}


def inherit(u, owner: dict, dead: dict, patente: str, grank: str) -> list[dict]:
    """O que a sombra guarda da vida: os primeiros dons do morto, até o da patente, no nível da legião."""
    spec, mine = rules(u), of(dead)
    if not spec:
        return mine
    kept = [t for t in mine if t.get("gift")][:int(spec["shadow_count"].get(patente, 1))]
    return [t for t in mine if not t.get("gift")] + [build(u, t, grank, level(u, owner), t["source"]) for t in kept]


def legion(c: Campaign, owner_id: str) -> dict[str, dict]:
    return {cid: ch for cid, ch in c.characters().items() if (ch.get("shadow") or {}).get("owner") == owner_id}


def _wants(c: Campaign, cid: str) -> bool:
    st = c.load(f"agent_state/{cid}.json", {}) or {}
    return bool(st.get("intentions") or st.get("goals"))


def gaps(c: Campaign, owner_id: str) -> list[tuple[str, str]]:
    """O que falta à legião, numa linha por assunto: o dom, a vida própria e o nível atrasado."""
    u, army = c.universe, legion(c, owner_id)
    if not rules(u) or not army:
        return []
    lv, out = level(u, c.character(owner_id)), []
    show = lambda ids: f"{len(ids)} ({', '.join(ids[:4])}{'…' if len(ids) > 4 else ''})"  # noqa: E731
    if ids := [cid for cid, ch in army.items() if due(u, ch)]:
        out.append(("SHADOW_GIFT", f"sombra nomeada sem o dom que trouxe da vida: {show(ids)}. engine tropa dom --help "
                                   f"(rules/system.json#shadows.gifts)"))
    if ids := [cid for cid, ch in army.items() if not _wants(c, cid) or not (ch.get("profile") or {}).get("voice")]:
        out.append(("SHADOW_LIFE", f"sombra nomeada sem voz ou vontade própria: {show(ids)}. engine tropa dom --help "
                                   f"(rules/system.json#shadows.speech.life)"))
    if ids := [cid for cid, ch in army.items() if any(t.get("gift") and t.get("level") != lv for t in of(ch))]:
        out.append(("SHADOW_LEVEL", f"a Extração está no nível {lv} e o dom não: {show(ids)}. engine tropa dom --dono {owner_id} "
                                    f"--nivelar --turn T (rules/system.json#shadows.gifts)"))
    return out


def _turn(c: Campaign, turn: str) -> tuple[str, dict]:
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se grava dom num turno proposto ({turn})")
    if not rules(c.universe):
        raise EngineError("GIFT_OFF", f"o universo {c.universe.id} não tem dons (rules/system.json#shadows.gifts)")
    return rel, data


def give(c: Campaign, records: list[dict], *, turn: str) -> dict:
    """Grava o dom e a vida de um chefe, de uma sombra ou da legião: ``[{id, dons: [...], personality, voice, wants, bond}]``."""
    u, (rel, data), lines = c.universe, _turn(c, turn), []
    ops = data.setdefault("state_changes", [])
    for rec in records:
        cid, file = rec.get("id"), f"entities/characters/{rec.get('id')}.json"
        born = next((o["value"] for o in ops if o.get("op") == "create" and o.get("file") == file), None)
        ch = born or c.character(cid or "")
        if not ch or not (ch.get("shadow") or (ch.get("monster") or {}).get("boss")):
            raise EngineError("GIFT", f"{cid}: o dom é do chefe (monster.boss) ou da sombra nomeada")
        if extra := set(rec) - {"id", "dons", *LIFE}:
            raise EngineError("GIFT", f"{cid}: campo fora de id, dons, {', '.join(LIFE)}: {', '.join(sorted(extra))}")
        staged = [o["value"] for o in ops if o.get("file") == file and o.get("op") == "append" and o.get("path") == "abilities.techniques"]
        owner = c.character((ch.get("shadow") or {}).get("owner") or "")
        rank = R.guild_rank_as_rank(u, ch["monster"]["guild_rank"]) if (ch.get("monster") or {}).get("guild_rank") else R.attribute_rank(u, ch)
        new = [build(u, g, rank, level(u, owner) if owner else 1, f"sistema:dom:{cid}") for g in rec.get("dons") or []]
        if len(new) > due(u, ch) - (0 if born else len(staged)):
            raise EngineError("GIFT_FULL", f"{cid}: {len(new)} dom(ns), e cabem {max(0, due(u, ch) - (0 if born else len(staged)))} "
                                           f"(rules/system.json#shadows.gifts: boss_count pelo rank, shadow_count pela patente)")
        names = [R.fold(t["name"]) for t in [*of(ch), *staged, *new]]
        if len(set(names)) < len(names):
            raise EngineError("GIFT", f"{cid}: dom repetido ({', '.join(t['name'] for t in new)})")

        def put(op: str, path: str, value, where: str = file) -> None:
            ops.append({"by": "gm", "op": op, "file": where, **({"path": path} if path else {}), "value": value, "reason": f"dom:{cid}"})
        for t in new:
            if born:
                born.setdefault("abilities", {}).setdefault("techniques", []).append(t)
            else:
                put("append", "abilities.techniques", t)
        prof = {k: rec[k] for k in ("personality", "voice", "wants") if rec.get(k)}
        for k, v in prof.items():
            if born:
                born["profile"] = {**(born.get("profile") or {}), k: v}
            else:
                put("set", f"profile.{k}", v)
        if rec.get("wants"):
            mind = f"agent_state/{cid}.json"
            if c.exists(mind):
                put("set", "intentions", [rec["wants"]], mind)
            else:
                put("create", "", {"npc": cid, "goals": [], "plan": None, "intentions": [rec["wants"]], "mood": rec.get("personality") or "",
                                   "next_initiative": None, "last_decision": None, "reflections": []}, mind)
        if bond := rec.get("bond"):
            kinds = {"amiga": (1, "friendly"), "rival": (0, "cold")}
            if bond.get("kind") not in kinds or not str(bond.get("why") or "").strip() or not (c.character(bond.get("to") or "") or {}).get("shadow"):
                raise EngineError("GIFT", f"{cid}: bond = {{to: <sombra da legião>, kind: amiga|rival, why: <por quê>}}")
            n, att = kinds[bond["kind"]]
            edge = {"to": bond["to"], "bond": n, "attitude": att, "romance": False, "wants": bond["why"], "wound": "", "last_scene": None, "history": []}
            ties = f"relationships/{cid}.json"
            if c.exists(ties):
                put("append", "edges", edge, ties)
            else:
                put("create", "", {"from": cid, "edges": [edge]}, ties)
        lines.append(f"🎁 {(ch.get('profile') or {}).get('name') or cid}: "
                     + (" · ".join(f"{t['name']} ({t['mold']} Nv.{t['level']} {t['rank']}): {t['effect']}" for t in new) or "sem dom novo")
                     + (f" · quer: {rec['wants']}" if rec.get("wants") else ""))
    c.write_now(rel, data)
    return {"line": "\n".join(lines), "count": len(records)}


def raise_all(c: Campaign, owner_id: str, *, turn: str) -> dict:
    """A legião inteira sobe ao nível da Extração do dono, com o que o turno já gravou dela."""
    from .ops import apply_op

    u, (rel, data), n = c.universe, _turn(c, turn), 0
    owner = c.character(owner_id) or {}
    for o in data.get("state_changes") or []:
        if o.get("file") == c.character_path(owner_id) and str(o.get("path") or "").startswith("abilities."):
            owner = apply_op(owner, o)[0]
    lv = level(u, owner)
    for cid, ch in legion(c, owner_id).items():
        rank, up = R.guild_rank_as_rank(u, ch["monster"]["guild_rank"]), 0
        for t in of(ch):
            new = build(u, t, rank, lv, t["source"]) if t.get("gift") else t
            for k in ("level", "rank", "mechanics"):
                if new.get(k) != t.get(k):
                    up = 1
                    data.setdefault("state_changes", []).append({
                        "by": "rules", "op": "set", "file": f"entities/characters/{cid}.json",
                        "path": f"abilities.techniques[name={t['name']}].{k}", "value": new[k], "reason": f"dom:nivel:{owner_id}"})
        n += up
    c.write_now(rel, data)
    return {"line": f"🎁 {n} sombra(s) com o dom no nível {lv}; a chama da legião fica {flame(u, owner)} "
                    f"(rules/system.json#shadows.gifts.flame)", "raised": n, "level": lv}


def speaks(c: Campaign, ch: dict) -> str:
    """A linha de cena da sombra: se fala, e a cor da chama dela."""
    sys = c.universe.optional_rules("system").get("shadows") or {}
    shade, sp = ch.get("shadow") or {}, sys.get("speech") or {}
    if not shade or not sp:
        return ""
    order = sys["ranks"]["order"]
    loud = order.index(shade.get("patente", order[0])) >= order.index(sp["from"])
    return (("fala em voz alta" if loud else "não fala: gesto, som do corpo e a sensação que chega ao dono")
            + f"; o dono a ouve em pensamento a qualquer distância; chama {flame(c.universe, c.character(shade.get('owner') or ''))} "
              f"(rules/system.json#shadows.speech)")


def mount(c: Campaign, owner_id: str | None) -> tuple[dict, int] | None:
    """(ficha, quantos leva) da montaria mais veloz do dono, de pé."""
    u, best = c.universe, None
    for ch in legion(c, owner_id or "").values():
        n = R.mechanic_total(u, ch, "carries")[0]
        if n and ch.get("status") == "alive" and (best is None or R.speed_mult(u, ch)[0] > R.speed_mult(u, best[0])[0]):
            best = (ch, n)
    return best


def night_line(c: Campaign, day: int) -> str | None:
    """Uma dupla da legião na virada do dia (#shadows.speech.night): gancho, nunca pendência."""
    from .opt_in import seeded

    if not rules(c.universe):
        return None
    army = legion(c, c.meta.get("player_character") or "")
    pairs = [(a, e) for a in sorted(army) for e in (c.load(f"relationships/{a}.json", {}) or {}).get("edges") or [] if e.get("to") in army]
    if not pairs:
        return None
    a, e = pairs[seeded(c.meta.get("id"), "legiao", day)(len(pairs)) - 1]
    name = lambda x: (army[x].get("profile") or {}).get("name") or x  # noqa: E731
    return f"🌑 entre as sombras (gancho, se a cena couber): {name(a)} e {name(e['to'])}, {'rivais' if e.get('attitude') == 'cold' else 'amigas'}: {e.get('wants')}"
