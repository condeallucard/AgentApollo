"""Tropa: a massa invocada numa ficha só (rules/combat.json#troops, opt-in do universo; achado DEV-20261203-SL-40).

A ficha é a de monstro (o rank no bloco ``monster``) com ``troop``: {owner, head_hp, kind semente|sombra, species, trait, patente,
reserve}. As cabeças em campo saem do PV: ⌈PV atual / head_hp⌉, sem contagem a manter em dia. Chamar e dispensar staged no
turno proposto; o ataque rola um d20 por cabeça num registro só (o mob do 5e) e cada acerto num capanga derruba um."""

from __future__ import annotations

import math
from typing import Callable

from . import rules as R
from .campaign import Campaign
from .checks import (BOSS_ROUNDS, DEGREE_PT, MODE_PT, SCALE_PT, _engine_roll, _who, _with_adv, _with_dis, attach_roll,
                     floor_rank, is_boss, target_rank)
from .errors import EngineError


def rule(c: Campaign) -> dict:
    spec = c.universe.rules("combat").get("troops")
    if not spec:
        raise EngineError("TROOPS_OFF", f"o universo {c.universe.id} não liga tropas (rules/combat.json#troops): invocado com "
                                        f"ficha própria pelo summon_contract (rules/magic.json)")
    return spec


def is_troop(ch: dict | None) -> bool:
    return isinstance((ch or {}).get("troop"), dict)


def heads(c: Campaign, turn: str | None, cid: str, ch: dict) -> int:
    """Cabeças em campo agora: ⌈PV (com o que o turno já gravou) / PV de uma cabeça⌉."""
    from .combat import _pool_now

    return math.ceil(max(0, _pool_now(c, turn, cid, ch, "stats.hp.current")) / int(ch["troop"]["head_hp"]))


def _guild_rank(u, rank: str | None) -> str:
    """O rank do universo como o rank da ficha de monstro; acima do maior (o Nível Nacional) fica no maior (o teto S)."""
    back = {v: k for k, v in u.rules("ranks")["scale_resolution"]["guild_rank_to_rank"].items()}
    if rank in back:
        return back[rank]
    return u.guild_ranks[0] if rank is None or u.rank_index(rank) < u.rank_index(R.guild_rank_as_rank(u, u.guild_ranks[0])) \
        else u.guild_ranks[-1]


def _rank_of_attribute(u, value: int) -> str | None:
    rba = u.rules("ranks").get("rank_by_attribute") or {}
    return next((r for floor, r in reversed(rba.get("from") or []) if value >= floor), None)


def strength(c: Campaign, owner: dict, kind: str, patente: str | None) -> tuple[str, int, str, int, int]:
    """(rank de monstro de cada cabeça, quantas de uma vez pela faixa, procedência, a nota dos atributos de cada uma, a faixa do
    dono que escolhe a forma). Semente: a faixa abaixo da do atributo do
    dono (a menor nota dela) e quantas pela faixa dele; sombra: a faixa da patente (rules/system.json#shadows.ranks)."""
    u, spec = c.universe, rule(c)
    bands = u.rules("attributes")["scale_bands"]
    if kind == "sombra":
        pat = (((u.rules("system").get("shadows") or {}).get("ranks") or {}).get("bands") or {}).get(patente or "")
        if not pat:
            raise EngineError("BAD_ARGS", f"--patente ∈ {sorted(((u.rules('system').get('shadows') or {}).get('ranks') or {}).get('bands') or {})}")
        if pat.get("one_at_a_time"):
            raise EngineError("TROOP_NAMED", f"{pat['name']} é um por vez: sombra nomeada com ficha própria (rules/magic.json#summon_contract)")
        lo, hi = pat["attribute"]
        value = hi if patente == "elite" else lo  # Elite é o destaque da faixa que divide com Normal (shadows.initial_rank)
        rank = _guild_rank(u, _rank_of_attribute(u, value))
        return rank, 0, f"patente {pat['name']} ({lo}–{hi}) → {value} → rank {rank} (rules/system.json#shadows.ranks)", value, \
            R.band_index(u, value)
    seed = spec["seed"]
    attr = u.attribute(seed["attribute"])
    value = R.effective_attribute(u, owner, attr)[0]
    b = R.band_index(u, value)
    per = [int(x) for x in seed["per_band"]]
    limit = per[min(b, len(per) - 1)]
    below = bands[max(0, b - 1)]
    rank = _guild_rank(u, _rank_of_attribute(u, int(below["min"])))
    return rank, limit, (f"{attr} {value} na faixa '{bands[b]['category'].split(' (')[0]}' → {limit} de uma vez; a força da faixa abaixo "
                         f"({below['min']}) → rank {rank}, teto no maior rank de monstro (rules/combat.json#troops.seed)"), int(below["min"]), b


def _form(c: Campaign, kind: str, band: int) -> str | None:
    """A forma das cabeças pela faixa (rules/combat.json#troops.<seed|shadow>.form: um ponteiro de regra, arquivo e caminho, para uma tabela por
    faixa, na ordem de rules/attributes.json#scale_bands a partir da primeira acima da gente comum)."""
    ref = (rule(c).get("shadow" if kind == "sombra" else "seed") or {}).get("form") or ""
    file, _, path = ref.partition("#")
    node = c.universe.rules(file.removesuffix(".json")) if file else None
    for k in path.split(".") if node else []:
        node = (node or {}).get(k)
    vals = list(node.values()) if isinstance(node, dict) else node if isinstance(node, list) else []
    return vals[min(max(band - 1, 0), len(vals) - 1)] if vals else None


def call(c: Campaign, owner_id: str, troop_id: str, n: int, *, turn: str, trait: str | None = None, species: str | None = None,
         patente: str | None = None, name: str | None = None) -> dict:
    """Chama ``n`` cabeças (ação bônus do dono): paga o custo, cria ou enche a ficha da tropa e a põe no encontro logo depois do dono."""
    from .apply import turn_rel
    from .combat import _encounter_now, _pool_now, _stage_inc

    u, spec = c.universe, rule(c)
    if n < 1:
        raise EngineError("BAD_ARGS", "--n: quantas cabeças chegam, 1 ou mais")
    owner = _who(c, owner_id, turn)
    if owner is None:
        raise EngineError("REF", f"dono inexistente: {owner_id}")
    if int(_pool_now(c, turn, owner_id, owner, "stats.hp.current")) <= 0:
        raise EngineError("TROOP_OWNER_DOWN", f"{owner_id} caído: ninguém chama (rules/combat.json#troops.owner_down)")
    tr = _who(c, troop_id, turn)
    if tr is not None and not is_troop(tr):
        raise EngineError("BAD_ARGS", f"{troop_id} é ficha comum, não tropa")
    if tr is not None and tr["troop"].get("owner") != owner_id:
        raise EngineError("BAD_ARGS", f"a tropa {troop_id} é de {tr['troop'].get('owner')}, não de {owner_id}")
    kind = (tr or {}).get("troop", {}).get("kind") or ("sombra" if patente else "semente")
    patente = patente or (tr or {}).get("troop", {}).get("patente")
    if kind == "semente":
        trait = trait or (tr or {}).get("troop", {}).get("trait")
        if not trait or not any(isinstance(t, dict) and t.get("id") == trait for t in (owner.get("abilities") or {}).get("traits", []) or []):
            raise EngineError("TROOP_TRAIT", f"--traco <id>: o traço de invocação na ficha de {owner_id} (rules/combat.json#troops.seed)")
    elif tr is None:
        raise EngineError("TROOP_RESERVE", f"sombra sem ficha de tropa: a extração cria {troop_id} com troop.reserve (quantas há) "
                                           f"pelo turn add create (rules/combat.json#troops.shadow)")
    rank, limit, why, value, band = strength(c, owner, kind, patente)
    if kind == "sombra":
        limit = int(tr["troop"].get("reserve") or 0)
        why += f" · reserva {limit} extraídas"
    per_head = int(spec[("shadow" if kind == "sombra" else "seed")]["cost_per_head"])
    label, pool = c.universe.resource["label"], _pool_now(c, turn, owner_id, owner, "stats.mana.current")
    out_now = heads(c, turn, troop_id, tr) if tr else 0
    room = limit - out_now
    if n > room:
        raise EngineError("TROOP_LIMIT", f"{out_now} em campo + {n} > {limit} de uma vez ({why})")
    if n * per_head > pool:
        raise EngineError("NO_MANA", f"{n} × {per_head} = {n * per_head} > {label} {pool} de {owner_id} (chega para {pool // per_head})")
    table = u.rules("combat")["monster_by_rank"][rank]
    head_hp = int((tr or {}).get("troop", {}).get("head_hp") or u.rules("checks")["threat_dc"][R.guild_rank_as_rank(u, rank)]["hp"][0])
    rel = turn_rel(c, turn)
    _stage_inc(c, turn, owner_id, "stats.mana.current", -n * per_head, f"invocacao:{turn} ({n} × {per_head}, tropa {troop_id})")
    data = c.load_copy(rel)
    ops = data.setdefault("state_changes", [])
    file = f"entities/characters/{troop_id}.json"
    hp = (out_now + n) * head_hp
    if tr is None:
        sp = species or "invocado"
        ops.append({"by": "rules", "op": "create", "file": file, "value": {
            "id": troop_id, "kind": "npc", "status": "alive",
            "profile": {"name": name or f"Tropa de {sp} de {(owner.get('profile') or {}).get('name') or owner_id}", "race": None,
                        "physically_adult": True, "appearance": _form(c, kind, band) or sp, "personality": f"obedece a {owner_id}",
                        "voice": "", "wants": f"o que {owner_id} mandar"},
            "monster": {"guild_rank": rank, "species": sp, "stats_reason": why},
            "troop": {"owner": owner_id, "kind": kind, "head_hp": head_hp, "species": sp,
                      **({"trait": trait} if trait else {}), **({"patente": patente} if patente else {})},
            "stats": {"attributes": {a: value for a in c.universe.attributes}, "hp": {"current": hp, "max": hp},
                      "mana": {"current": 0, "max": 0}, "ac": int(table["ac"]),
                      "physical_milestones": 0},
            "abilities": {"disciplines": {}, "sword": {"school": None, "rank": None}, "traits": [], "techniques": [],
                          "silent_casting": [], "languages": []},
            "inventory": {"carried": [], "equipped": {}}, "location": owner.get("location"), "conditions": [], "injuries": [],
            "training": {}, "titles": [], "faction_ids": []}, "reason": f"invocacao:{owner_id}"})
    else:
        ops.append({"by": "rules", "op": "inc", "file": file, "path": "stats.hp.current", "value": n * head_hp,
                    "reason": f"invocacao:{owner_id}"})
        if hp > int(tr["stats"]["hp"]["max"]):
            ops.append({"by": "rules", "op": "set", "file": file, "path": "stats.hp.max", "value": hp, "reason": f"invocacao:{owner_id}"})
        if tr.get("location") != owner.get("location"):
            ops.append({"by": "rules", "op": "set", "file": file, "path": "location", "value": owner.get("location"),
                        "reason": f"invocacao:{owner_id}"})
    enc = _encounter_now(c, turn)
    lines = [f"🪖 {owner_id} chama {n} ({kind}, rank {rank}): {out_now} → {out_now + n} em campo, {n * per_head} de {label} "
             f"({pool} → {pool - n * per_head}); cada cabeça PV {head_hp}, CA {table['ac']}, ataque {table['attack']:+d}, dano "
             f"{table['damage']}", f"⚙️ {why}; ação bônus de {owner_id} (rules/combat.json#troops.timing)"]
    if enc.get("active"):
        parts = enc.get("participants") or []
        own = next((p for p in parts if isinstance(p, dict) and p.get("id") == owner_id), None)
        if own and not any(isinstance(p, dict) and p.get("id") == troop_id for p in parts):
            ops.append({"by": "rules", "op": "append", "file": "world/encounter.json", "path": "participants",
                        "value": {"id": troop_id, "side": own.get("side"), "troop_of": owner_id}, "reason": f"invocacao:{owner_id}"})
            order = [x for x in enc.get("order") or [] if x != troop_id]
            if owner_id in order:
                order.insert(order.index(owner_id) + 1, troop_id)
                ops.append({"by": "rules", "op": "set", "file": "world/encounter.json", "path": "order", "value": order,
                            "reason": f"a tropa age logo depois de {owner_id} (rules/combat.json#troops.timing)"})
            lines.append(f"⚔️ {troop_id} entra no encontro no lado {own.get('side')}, logo depois de {owner_id}; ataca nesta "
                         f"rodada: engine attack --attacker {troop_id} --target <alvo> [--cabecas N] [--porte homem|grande|enorme|colossal]")
    c.write_now(rel, data)
    return {"line": "\n".join(lines), "troop": troop_id, "heads": out_now + n, "rank": rank, "cost": n * per_head}


def dismiss(c: Campaign, troop_id: str, n: int | None, *, turn: str) -> dict:
    """Dispensa ``n`` cabeças (todas sem ``n``): ação bônus do dono; a semente some, a sombra volta à reserva. Sem reembolso."""
    from .combat import _stage_inc

    rule(c)
    tr = _who(c, troop_id, turn)
    if not is_troop(tr):
        raise EngineError("REF", f"tropa inexistente: {troop_id}")
    now = heads(c, turn, troop_id, tr)
    k = now if n is None else min(int(n), now)
    if k < 1:
        raise EngineError("TROOP_EMPTY", f"{troop_id} sem cabeça em campo")
    from .combat import _pool_now

    pool = _pool_now(c, turn, troop_id, tr, "stats.hp.current")
    after = (now - k) * int(tr["troop"]["head_hp"])
    _stage_inc(c, turn, troop_id, "stats.hp.current", after - pool, f"dispensa:{tr['troop']['owner']}")
    back = " (voltam à reserva)" if tr["troop"].get("kind") == "sombra" else ""
    line = (f"🪖 {tr['troop']['owner']} dispensa {k} de {troop_id}{back}: {now} → {now - k} em campo; ação bônus "
            f"(rules/combat.json#troops.timing)")
    if now - k == 0:
        line += "; tire o 'distraído' que a tropa punha nos alvos (rules/combat.json#conditions.distraido)"
    return {"line": line, "heads": now - k}


def round_rolls(c: Campaign, turn: str | None) -> tuple[int | None, list[dict]]:
    """(rodada do encontro, registros dela): os do turno proposto e os dos turnos aplicados de trás para a frente até o que
    abriu o encontro ou começou a rodada. Só os registros que gravam ``round`` contam (desde a leva 278)."""
    from .apply import turn_rel
    from .combat import _encounter_now

    enc = _encounter_now(c, turn)
    rnd = enc.get("round") if enc.get("active") else None
    if rnd is None:
        return None, []
    cur = turn_rel(c, turn) if turn else None
    out = [r for r in (c.load(cur, {}).get("rolls") or [] if cur else []) if r.get("round") == rnd]
    for rel in sorted(c.listdir("turns"), reverse=True)[:40]:  # shortcut: 40 turnos para trás bastam numa rodada; mais, ler o índice
        if rel == cur:
            continue
        t = c.load(rel, {})
        if t.get("status") != "applied":
            continue
        out += [r for r in t.get("rolls") or [] if r.get("round") == rnd]
        if any(o.get("file") == "world/encounter.json" and (not o.get("path") or o.get("path") == "round")
               for o in t.get("state_changes") or []):
            break
    return rnd, out


def attack(c: Campaign, attacker: str, att: dict, target: str, tgt: dict, *, turn: str | None, rng: Callable[[int], int] | None,
           heads_n: int | None, porte: str | None, apara: bool, esquiva: bool, tecnica_alvo: str | None, defesa_total: bool,
           mode: str = "normal") -> dict:
    """Golpe da tropa num alvo: um d20 por cabeça (o mob do 5e) contra a CA, a escala pelo rank da tropa, a reação do alvo para
    um acerto, a barreira, e no capanga cada acerto derruba um; no resto o dano é o do rank por acerto."""
    from .combat import (_barrier_of, _barriers_hold, _defend, _distracted, _land, _refuse_minion_defense, minion_of,
                         refuse_spent_reaction)

    u, spec = c.universe, rule(c)
    front = spec["frontage"]
    porte = porte or "homem"
    if porte not in front.get("by_size", {}):
        raise EngineError("BAD_ARGS", f"--porte ∈ {list(front['by_size'])}")
    cap = int(front["by_size"][porte])
    now = heads(c, turn, attacker, att)
    rnd, done = round_rolls(c, turn)
    spent = sum(int((r.get("troop") or {}).get("heads", 0)) for r in done if r.get("actor") == attacker)
    free = now - spent
    n = min(free, cap) if heads_n is None else int(heads_n)
    if now < 1:
        raise EngineError("TROOP_EMPTY", f"{attacker} sem cabeça em campo: chame com engine tropa chamar")
    if n < 1 or n > free:
        raise EngineError("TROOP_HEADS_SPENT", f"{attacker}: {now} em campo, {spent} já golpearam na rodada {rnd}; sobram {free}, "
                                               f"pedidas {n} (rules/combat.json#troops.attack)")
    if n > cap:
        raise EngineError("TROOP_FRONTAGE", f"{n} cabeças em volta de um alvo {porte}: cabem {cap} (rules/combat.json#troops.frontage)")
    _refuse_minion_defense(c, turn, attacker, att, target, tgt, apara or esquiva)
    if apara and esquiva:
        raise EngineError("BAD_ARGS", "uma reação por golpe: --apara ou --esquiva (rules/combat.json#defense)")
    if apara or esquiva:
        refuse_spent_reaction(c, turn, target, tgt, tecnica_alvo, defesa_total)
    table = u.rules("combat")["monster_by_rank"][att["monster"]["guild_rank"]]
    rank = R.guild_rank_as_rank(u, att["monster"]["guild_rank"])
    hit_mod = int(att["monster"].get("attack", table["attack"]))
    dmg = att["monster"].get("damage", table["damage"])
    ac = int(tgt["stats"]["ac"])
    trank = floor_rank(c, tgt, target_rank(c, tgt, "espada", None))
    scale = R.attack_scale(u, rank, trank)
    prov = [f"tropa {att['monster']['guild_rank']}: {n} de {now} cabeças (sobram {free - n} na rodada), ataque {hit_mod:+d}, dano {dmg} "
            f"por acerto (rules/combat.json#monster_by_rank)", f"cabem {cap} em volta de um alvo {porte} (rules/combat.json#troops.frontage)",
            f"CA {ac} de {target} (ficha) · escala: {rank} vs {trank or '—'} → {scale}"]
    head = f"🪖 {attacker} ({n}) → {target}: "
    if scale == "auto_failure":
        return {"line": head + f"não chegam, sem dado ({SCALE_PT[scale]})\n⚙️ " + " · ".join(prov), "degree": "auto_failure",
                "damage": 0, "hits": 0, "rolls": []}
    if scale == "advantage":
        mode = _with_adv(mode)
    elif scale == "disadvantage":
        mode = _with_dis(mode)
    if _distracted(c, turn, attacker, att):
        mode = _with_dis(mode)
        prov.append(f"{attacker} distraído: desvantagem (rules/combat.json#conditions.distraido)")
    per = {"adv": 2, "adv3": 3, "dis": 2}.get(mode, 1)
    if scale == "auto_success":
        hit = {"actor": attacker, "purpose": f"tropa em {target}", "formula": None, "dice": [], "kept": None, "modifier": hit_mod,
               "total": None, "source": "scale", "degree": "auto_success"}
        hits, crits, best = n, 0, None
    else:
        hit = _engine_roll(c, f"{n * per}d20", f"tropa em {target} ({n} cabeças{MODE_PT.get(mode, '')})", turn, attacker, rng)
        hit.pop("_natural")
        dice = hit["dice"]
        kept = [(max if mode in ("adv", "adv3") else min)(dice[i * per:(i + 1) * per]) for i in range(n)]
        degrees = [R.degree(u, d + hit_mod, ac, d) for d in kept]
        hits = sum(g in ("success", "critical_success") for g in degrees)
        crits = degrees.count("critical_success")
        best = max((d + hit_mod for d, g in zip(kept, degrees) if g == "success"), default=None)
        hit.update({"kept_each": kept, "degree": "success" if hits else "failure"})
    hit.update({"attack": True, "dc": ac, "dc_basis": f"CA de {target} (ficha)", "round": rnd,
                "troop": {"heads": n, "hits": hits, "crits": crits, "mode": mode}, "provenance": " · ".join(prov)})
    records = [hit]
    lines = [head + (f"{n}×1d20{hit_mod:+d}{MODE_PT.get(mode, '')} = {hit['kept_each']} vs CA {ac} → {hits} acerto(s)"
                     + (f", {crits} crítico(s)" if crits else "") if hit["formula"] else f"{n} acertos ({DEGREE_PT['auto_success']})"),
             "⚙️ " + hit["provenance"]]
    if scale == "auto_success" and is_boss(tgt):
        lines.append(f"🔁 {BOSS_ROUNDS}")
    if (apara or esquiva) and hits and best is not None:  # a reação para um golpe: o maior que não é 20 natural
        d = _defend(c, turn, rng, how="apara" if apara else "esquiva", attacker=attacker, att=att, att_rank=rank, tmech={},
                    defender=target, de=tgt, target=target, hit_total=best, natural=None, tecnica_alvo=tecnica_alvo,
                    defesa_total=defesa_total)
        if d["record"]:
            records.append(d["record"])
        lines += d["lines"]
        if d["defended"]:
            hits -= 1
    elif (apara or esquiva) and hits:
        lines.append(f"🛡️ só 20 natural ou escala: {target} não para nenhum")
    if hits and _barriers_hold(c, turn, target, tgt, _barrier_of(u, target, tgt, prov), None, rank, lines):
        hits = 0  # shortcut: a barreira pesa uma vez pela tropa; golpe a golpe só se a mesa pedir
    out = {"degree": hit["degree"], "hits": hits, "damage": 0, "rolls": records}
    if not hits:
        if turn:
            for rec in records:
                attach_roll(c, turn, rec)
        out["line"] = "\n".join(lines)
        return out
    minion = minion_of(c, turn, attacker, target, tgt)
    damage = n_dmg = 0
    if not minion:  # o dano do rank por acerto; o crítico dobra os dados dele; até 100 dados por registro
        import re

        k, s, m = (lambda g: (int(g[0]), int(g[1]), int(g[2] or 0)))(re.fullmatch(r"(\d+)d(\d+)([+-]\d+)?", dmg.replace(" ", "")).groups())
        groups = [2 if i < crits else 1 for i in range(hits)]
        while groups:
            take, used = [], 0
            while groups and used + groups[0] * k <= 100:
                used += groups[0] * k
                take.append(groups.pop(0))
            take = take or [groups.pop(0)]
            expr = f"{sum(take) * k}d{s}{len(take) * m:+d}" if m else f"{sum(take) * k}d{s}"
            rec = _engine_roll(c, expr, f"dano da tropa: {len(take)} acerto(s)", turn, attacker, rng)
            rec.pop("_natural")
            records.append(rec)
            n_dmg += 1
            damage += max(0, rec["total"])
            lines.append(f"🎲 dano de {len(take)} acerto(s): {rec['formula']} = {rec['total']}")
    out["damage"] = damage
    _land(c, turn, attacker, target, tgt, damage if not minion else hits, records, n_dmg, f"{attacker}:tropa", lines, out,
          nonlethal=False, fixed_reason=f"tropa:{attacker}", heads_hit=hits)
    out["line"] = "\n".join(lines)
    return out
