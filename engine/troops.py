"""Tropa: a massa invocada numa ficha só (rules/combat.json#troops, opt-in do universo; achado DEV-20261203-SL-40).

A ficha é a de monstro (o rank no bloco ``monster``) com ``troop``: {owner, head_hp, kind semente|sombra, species, trait, patente,
reserve}. As cabeças em campo saem do PV: ⌈PV atual / head_hp⌉, sem contagem a manter em dia. Chamar e dispensar staged no
turno proposto; o ataque rola um d20 por cabeça num registro só (o mob do 5e) e cada acerto num capanga derruba um."""

from __future__ import annotations

import math
from typing import Callable

from . import gifts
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


def serves(ch: dict | None, owner: str | None) -> bool:
    """A sombra nomeada ou a tropa do dono: luta por ele, perto ou longe (rules/system.json#shadows.away)."""
    ch = ch or {}
    return bool(owner) and owner in ((ch.get("shadow") or {}).get("owner"), (ch.get("troop") or {}).get("owner") if is_troop(ch) else None)


def heads(c: Campaign, turn: str | None, cid: str, ch: dict) -> int:
    """Cabeças em campo agora: ⌈PV (com o que o turno já gravou) / PV de uma cabeça⌉."""
    from .combat import _pool_now

    hh = int(_staged_set(c, turn, cid, "troop.head_hp", None) or ch["troop"]["head_hp"])  # a conversão do turno troca o PV de cabeça
    return math.ceil(max(0, _pool_now(c, turn, cid, ch, "stats.hp.current")) / hh)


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


def _shadows(u) -> dict:
    return (u.optional_rules("system") or {}).get("shadows") or {}


def shadow_band(u, owner: dict, patente: str) -> tuple[int, int, str]:
    """(piso, teto, nota) da patente pelo dono de hoje (rules/system.json#shadows.scale; decisão do autor 2026-12-04, leva 281):
    a faixa da régua até a INT ref; acima, cada ponta × INT ÷ ref, nunca acima do maior atributo efetivo do dono − 1."""
    sh = _shadows(u)
    lo, hi = (sh.get("ranks") or {}).get("bands", {})[patente]["attribute"]
    sc = sh.get("scale") or {}
    if not sc or not owner:
        return int(lo), int(hi), ""
    attr = u.attribute(sc["attribute"])
    val = R.effective_attribute(u, owner, attr)[0]
    if val <= int(sc["ref"]):
        return int(lo), int(hi), ""
    f = val / int(sc["ref"])
    top = max(R.effective_attribute(u, owner, a)[0] for a in (owner.get("stats") or {}).get("attributes", {})) - 1
    # o teto da patente é o do mundo: sem ele o Normal de um Jogador nível 60 chegava a S e o Marechal passava dos Monarcas (leva 282)
    top = min(top, int((sc.get("ceiling") or {}).get(patente, top)))
    lo2, hi2 = max(int(lo), min(round(lo * f), top)), max(int(hi), min(round(hi * f), top))
    return lo2, hi2, f"; pelo dono: {attr} {val} ÷ {sc['ref']}, teto {top} (rules/system.json#shadows.scale)"


def patente_for(u, owner: dict, value: int) -> str:
    """A patente cuja faixa de hoje cabe na força ``value`` (a maior com piso ≤ value; Normal no mínimo; a de um por vez fica de fora)."""
    bands = (_shadows(u).get("ranks") or {}).get("bands") or {}
    order = (_shadows(u).get("ranks") or {}).get("order") or list(bands)
    best = order[0]
    for p in order:
        if not bands[p].get("one_at_a_time") and shadow_band(u, owner, p)[0] <= value:
            best = p
    return best


def strength(c: Campaign, owner: dict, kind: str, patente: str | None) -> tuple[str, int, str, int, int]:
    """(rank de monstro de cada cabeça, quantas de uma vez pela faixa, procedência, a nota dos atributos de cada uma, a faixa do
    dono que escolhe a forma). Semente: a faixa abaixo da do atributo do
    dono (a menor nota dela) e quantas pela faixa dele; sombra: a faixa da patente (rules/system.json#shadows.ranks)."""
    u, spec = c.universe, rule(c)
    if kind != "sombra" and "seed" not in spec:  # o universo que liga só a horda e o exército (rules/combat.json#troops)
        raise EngineError("TROOP_SUMMON_OFF", f"o universo {u.id} não chama tropa pela semente: a massa é horda ou exército, "
                                              f"criada pelo turn add create (rules/combat.json#troops.horde)")
    bands = u.rules("attributes")["scale_bands"]
    if kind == "sombra":
        pat = (((u.rules("system").get("shadows") or {}).get("ranks") or {}).get("bands") or {}).get(patente or "")
        if not pat:
            raise EngineError("BAD_ARGS", f"--patente ∈ {sorted(((u.rules('system').get('shadows') or {}).get('ranks') or {}).get('bands') or {})}")
        if pat.get("one_at_a_time"):
            raise EngineError("TROOP_NAMED", f"{pat['name']} é um por vez: sombra nomeada com ficha própria (rules/magic.json#summon_contract)")
        lo, hi, note = shadow_band(u, owner, patente)
        value = hi if patente == "elite" else lo  # Elite é o destaque da faixa que divide com Normal (shadows.initial_rank)
        rank = _guild_rank(u, _rank_of_attribute(u, value))
        return rank, 0, f"patente {pat['name']} ({lo}–{hi}{note}) → {value} → rank {rank} (rules/system.json#shadows.ranks)", value, \
            R.band_index(u, value)
    seed = spec["seed"]
    attr = u.attribute(seed["attribute"])
    value = R.effective_attribute(u, owner, attr)[0]
    b = R.band_index(u, value)
    per = [int(x) for x in seed["per_band"]]
    limit = per[min(b, len(per) - 1)]
    below = bands[max(0, b - 1)]
    # a semente para no teto humano até o Job Change (system.json#summon_seed.strength_cap): o rank parava em S e a nota ia a 31
    # (a raiz do DEV-20261203-SL-42; ensaio da leva 282)
    top = int((u.rules("attributes").get("ceiling") or {}).get("max") or below["min"])
    force = min(int(below["min"]), top)
    rank = _guild_rank(u, _rank_of_attribute(u, force))
    return rank, limit, (f"{attr} {value} na faixa '{bands[b]['category'].split(' (')[0]}' → {limit} de uma vez; a força da faixa abaixo "
                         f"({below['min']}{f', no teto {top}' if force < int(below['min']) else ''}) → rank {rank} (rules/combat.json#troops.seed)"), force, b


def _has_shadow_class(u, owner: dict) -> bool:
    """O dono tem a disciplina das sombras (a classe do Job Change; rules/magic.json#summon_contract.disciplines)."""
    discs = (u.optional_rules("magic").get("summon_contract") or {}).get("disciplines") or []
    return any(d in ((owner.get("abilities") or {}).get("disciplines") or {}) for d in discs)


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
    convert = None
    from .apply import turn_rel as _tr
    from .magic import with_staged_disciplines
    staged = c.load(_tr(c, turn), {}).get("state_changes") or [] if turn else []
    if kind == "semente" and _has_shadow_class(u, with_staged_disciplines(c, owner_id, owner, staged)):  # o Job Change das sombras: a legião vira o exército (shadows.seed_to_army)
        trait = trait or (tr or {}).get("troop", {}).get("trait")
        s_rank, s_limit, _, s_value, _ = strength(c, owner, "semente", None)
        kind, patente = "sombra", patente_for(u, owner, s_value)
        convert = {"reserve": s_limit, "patente": patente, "from_value": s_value}
    if kind == "semente":
        trait = trait or (tr or {}).get("troop", {}).get("trait")
        if not trait or not any(isinstance(t, dict) and t.get("id") == trait for t in (owner.get("abilities") or {}).get("traits", []) or []):
            raise EngineError("TROOP_TRAIT", f"--traco <id>: o traço de invocação na ficha de {owner_id} (rules/combat.json#troops.seed); sombra: --patente, e a ficha nasce no engine tropa extrair")
    elif tr is None and convert is None:
        raise EngineError("TROOP_RESERVE", f"sombra sem ficha de tropa: a extração cria {troop_id} com troop.reserve (quantas há) "
                                           f"pelo turn add create (rules/combat.json#troops.shadow)")
    rank, limit, why, value, band = strength(c, owner, kind, patente)
    if convert:
        limit = int(convert["reserve"])
        why += (f" · a legião da semente vira o exército de sombras (força {convert['from_value']} → patente {patente}, reserva {limit}; "
                f"rules/system.json#shadows.seed_to_army)")
    elif kind == "sombra":
        alive, broken, lost = _settle(c, turn, troop_id, tr)
        limit = int(tr["troop"].get("reserve") or 0) - broken - lost
        why += (f" · reserva {tr['troop'].get('reserve') or 0} extraídas"
                + (f", {broken + lost} quebradas (engine tropa refazer)" if broken + lost else ""))
    per_head = int(spec[("shadow" if kind == "sombra" else "seed")]["cost_per_head"])
    label, pool = c.universe.resource["label"], _pool_now(c, turn, owner_id, owner, "stats.mana.current")
    out_now = heads(c, turn, troop_id, tr) if tr else 0
    room = limit - out_now
    if n > room:
        raise EngineError("TROOP_LIMIT", f"{out_now} em campo + {n} > {limit} de uma vez ({why})")
    if n * per_head > pool:
        raise EngineError("NO_MANA", f"{n} × {per_head} = {n * per_head} > {label} {pool} de {owner_id} (chega para {pool // per_head})")
    table = u.rules("combat")["monster_by_rank"][rank]
    head_hp = int((not convert and (tr or {}).get("troop", {}).get("head_hp")) or u.rules("checks")["threat_dc"][R.guild_rank_as_rank(u, rank)]["hp"][0])
    rel = turn_rel(c, turn)
    if per_head:  # a sombra não custa ao chamar (rules/system.json#shadows.cost)
        _stage_inc(c, turn, owner_id, "stats.mana.current", -n * per_head, f"invocacao:{turn} ({n} × {per_head}, tropa {troop_id})")
    data = c.load_copy(rel)
    ops = data.setdefault("state_changes", [])
    file = f"entities/characters/{troop_id}.json"
    if kind == "sombra":  # as em campo e as quebradas: a destruída em luta só volta pelo engine tropa refazer
        if not convert and lost:
            ops.append({"by": "rules", "op": "set", "file": file, "path": "troop.broken", "value": broken + lost,
                        "reason": f"quebradas em luta: {lost} (rules/system.json#shadows.cost)"})
        if tr is not None:
            ops.append({"by": "rules", "op": "set", "file": file, "path": "troop.out", "value": out_now + n,
                        "reason": f"invocacao:{owner_id}"})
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
                      **({"trait": trait} if trait else {}), **({"patente": patente} if patente else {}),
                      **({"reserve": convert["reserve"], "out": n} if convert else {})},
            "stats": {"attributes": {a: value for a in c.universe.attributes}, "hp": {"current": hp, "max": hp},
                      "mana": {"current": 0, "max": 0}, "ac": int(table["ac"]),
                      "physical_milestones": 0},
            "abilities": {"disciplines": {}, "sword": {"school": None, "rank": None}, "traits": [], "techniques": [],
                          "silent_casting": [], "languages": []},
            "inventory": {"carried": [], "equipped": {}}, "location": owner.get("location"), "conditions": [], "injuries": [],
            "training": {}, "titles": [], "faction_ids": []}, "reason": f"invocacao:{owner_id}"})
    else:
        if convert:  # a ficha da semente vira a da sombra: rank, nota, CA, PV de cabeça e o PV das que ficam em campo
            for path, val in (("troop.kind", "sombra"), ("troop.patente", patente), ("troop.reserve", convert["reserve"]),
                              ("troop.head_hp", head_hp), ("monster.guild_rank", rank),
                              ("stats.attributes", {a: value for a in c.universe.attributes}), ("stats.ac", int(table["ac"])),
                              ("stats.hp.max", hp), ("stats.hp.current", hp)):
                ops.append({"by": "rules", "op": "set", "file": file, "path": path, "value": val,
                            "reason": "classe:sombras (rules/system.json#shadows.seed_to_army)"})
        else:
            ops.append({"by": "rules", "op": "inc", "file": file, "path": "stats.hp.current", "value": n * head_hp,
                        "reason": f"invocacao:{owner_id}"})
        if not convert and hp > int(tr["stats"]["hp"]["max"]):
            ops.append({"by": "rules", "op": "set", "file": file, "path": "stats.hp.max", "value": hp, "reason": f"invocacao:{owner_id}"})
        if tr.get("location") != owner.get("location"):
            ops.append({"by": "rules", "op": "set", "file": file, "path": "location", "value": owner.get("location"),
                        "reason": f"invocacao:{owner_id}"})
    enc = _encounter_now(c, turn)
    paid = f"{n * per_head} de {label} ({pool} → {pool - n * per_head})" if per_head else "sem custo (rules/system.json#shadows.cost)"
    lines = [f"🪖 {owner_id} chama {n} ({kind}, rank {rank}): {out_now} → {out_now + n} em campo, {paid}; cada cabeça PV {head_hp}, "
             f"CA {table['ac']}, ataque {table['attack']:+d}, dano {table['damage']}", f"⚙️ {why}; ação bônus de {owner_id} (rules/combat.json#troops.timing)"]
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
    shadow = _staged_set(c, turn, troop_id, "troop.kind", tr["troop"].get("kind")) == "sombra"  # a conversão do mesmo turno conta
    if shadow:
        alive, broken, lost = _settle(c, turn, troop_id, tr)
        _stage_set(c, turn, troop_id, [*([("troop.broken", broken + lost)] if lost else []), ("troop.out", alive - k)],
                   f"dispensa:{tr['troop']['owner']}")
    _stage_inc(c, turn, troop_id, "stats.hp.current", after - pool, f"dispensa:{tr['troop']['owner']}")
    back = " (voltam à reserva)" if shadow else ""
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
    annulled: set[str] = set()  # o turno anulado por um /retcon (time.rewind_to) não aconteceu (DEV-20261205-SL-51)
    for rel in sorted(c.listdir("turns"), reverse=True)[:40]:  # shortcut: 40 turnos para trás bastam numa rodada; mais, ler o índice
        if rel == cur:
            continue
        t = c.load(rel, {})
        if t.get("status") != "applied" or t.get("turn") in annulled:
            continue
        if rew := (t.get("time") or {}).get("rewind_to"):
            annulled |= {rew.get("turn"), *(rew.get("annuls") or [])} if isinstance(rew, dict) else {rew}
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
    from .checks import pc_always_rolls

    scale, vs_pc = pc_always_rolls(c, attacker, target, R.attack_scale(u, rank, trank))
    prov = [f"tropa {att['monster']['guild_rank']}: {n} de {now} cabeças (sobram {free - n} na rodada), ataque {hit_mod:+d}, dano {dmg} "
            f"por acerto (rules/combat.json#monster_by_rank)", f"cabem {cap} em volta de um alvo {porte} (rules/combat.json#troops.frontage)",
            f"CA {ac} de {target} (ficha) · escala: {rank} vs {trank or '—'} → {scale}" + (f" ({vs_pc})" if vs_pc else "")]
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


# ── Extração de sombras (rules/system.json#shadows.extraction; decisão do autor 2026-12-04, leva 281) ─────────────────────────
def _settle(c: Campaign, turn: str | None, tid: str, tr: dict) -> tuple[int, int, int]:
    """(em campo agora, quebradas gravadas, as que caíram em luta desde o último chamar/dispensar): troop.out conta as que
    foram a campo; a diferença para as vivas é a destruída, que fica quebrada até o refazer (rules/system.json#shadows.cost)."""
    alive = heads(c, turn, tid, tr)
    out = _staged_set(c, turn, tid, "troop.out", None)
    broken = int(_staged_set(c, turn, tid, "troop.broken", 0) or 0)
    return alive, broken, max(0, int(out) - alive) if out is not None else 0


def _stage_set(c: Campaign, turn: str, cid: str, pairs: list, reason: str) -> None:
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    for path, value in pairs:
        data.setdefault("state_changes", []).append({"by": "rules", "op": "set", "file": f"entities/characters/{cid}.json",
                                                     "path": path, "value": value, "reason": reason})
    c.write_now(rel, data)


def exchange(c: Campaign, owner_id: str, target: str, *, turn: str) -> dict:
    """Troca de Sombras (rules/system.json#shadows.exchange; DEV-20261217-SL-91): o dono vai ao lugar da sombra e a nomeada ao
    dele (a tropa fica: uma cabeça vai); a cena segue o dono. Sem custo e sem recarga."""
    from .apply import turn_rel

    spec = _shadows(c.universe).get("exchange") or {}
    if not spec:
        raise EngineError("EXCHANGE_OFF", f"o universo {c.universe.id} não tem a Troca de Sombras (rules/system.json#shadows.exchange)")
    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se troca num turno proposto ({turn})")
    owner, ch = _who(c, owner_id, turn), _who(c, target, turn)
    gate = c.location(target) if ch is None else None  # a tropa da ordem da noite que espera dentro do portal (DEV-20261226-SL-99)
    if owner is None or (ch is None and gate is None):
        raise EngineError("REF", f"inexistente: {owner_id if owner is None else target}")
    if not any(t.get("name") == spec.get("name") for t in (owner.get("abilities") or {}).get("techniques") or [] if isinstance(t, dict)):
        raise EngineError("EXCHANGE_NOT_LEARNED", f"{owner_id} sem a técnica {spec.get('name')}: {spec.get('gets')}")
    if gate is not None and not (gate.get("night_wait") and not gate.get("closed") and gate.get("rights_owner") == owner_id):
        raise EngineError("EXCHANGE_NOT_SHADOW", f"{target} não é portal da ordem da noite de {owner_id} com a tropa esperando "
                                                 f"(night_wait; rules/portals.json#night.stops)")
    if gate is None and not serves(ch, owner_id):
        raise EngineError("EXCHANGE_NOT_SHADOW", f"{target} não é sombra nem tropa de {owner_id}")
    here = _staged_set(c, turn, owner_id, "location")
    there = target if gate is not None else _staged_set(c, turn, target, "location")
    if not there or here == there:
        return {"line": f"🔀 {owner_id} troca de lugar com {target} no mesmo lugar ({here}): só a posição no encontro muda; "
                        f"{spec.get('attack_style')}", "moved": False}
    _stage_set(c, turn, owner_id, [("location", there)], f"troca:{target}")
    if ch is not None and not is_troop(ch):
        _stage_set(c, turn, target, [("location", here)], f"troca:{owner_id}")
    data = c.load_copy(rel)
    data.setdefault("scene", {})["location"] = there
    c.write_now(rel, data)
    stays = " (a tropa da noite fica lá dentro; uma cabeça ocupa o lugar dele)" if ch is None else \
        " (a tropa fica; uma cabeça ocupa o lugar dele)" if is_troop(ch) else f"; {target} fica em {here}"
    if gate is not None or (c.location(here) or {}).get("red") or (c.location(there) or {}).get("red"):
        stays += "; o selo do Vermelho não segura a Troca (rules/portals.json#red.exchange)"
    return {"line": f"🔀 {owner_id} troca de lugar com {target}: {here} → {there}{stays}; a cena vai junto (scene.location); "
                    f"{spec.get('cost')}; {spec.get('attack_style')} (rules/system.json#shadows.exchange)", "moved": True}


def remake(c: Campaign, owner_id: str, target: str, n: int | None, *, turn: str) -> dict:
    """Refaz a sombra destruída pagando o recurso (rules/system.json#shadows.cost): a cabeça quebrada da tropa pelo
    remake_per_head, a nomeada pelo custo do rank dela (rules/ranks.json#mana_cost)."""
    from .apply import turn_rel
    from .combat import _pool_now, _stage_inc

    u = c.universe
    spec = rule(c)
    if c.load(turn_rel(c, turn), {}).get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se refaz num turno proposto ({turn})")
    owner, ch = _who(c, owner_id, turn), _who(c, target, turn)
    if owner is None or ch is None:
        raise EngineError("REF", f"inexistente: {owner_id if owner is None else target}")
    label, pool = u.resource["label"], _pool_now(c, turn, owner_id, owner, "stats.mana.current")
    if is_troop(ch):
        if ch["troop"].get("kind") != "sombra" or ch["troop"].get("owner") != owner_id:
            raise EngineError("BAD_ARGS", f"{target} não é tropa de sombra de {owner_id}")
        alive, broken, lost = _settle(c, turn, target, ch)
        k = broken + lost if n is None else int(n)
        if k < 1 or k > broken + lost:
            raise EngineError("REMAKE_NONE", f"{target}: {broken + lost} quebrada(s), pedidas {k}")
        per = int(spec["shadow"].get("remake_per_head") or 0)
        if k * per > pool:
            raise EngineError("NO_MANA", f"{k} × {per} = {k * per} > {label} {pool} de {owner_id} (chega para {pool // per if per else k})")
        if per:
            _stage_inc(c, turn, owner_id, "stats.mana.current", -k * per, f"refazer:{target} ({k} × {per})")
        _stage_set(c, turn, target, [("troop.broken", broken + lost - k), *([("troop.out", alive)] if lost else [])], f"refazer:{owner_id}")
        return {"line": f"🌑 {owner_id} refaz {k} de {target}: quebradas {broken + lost} → {broken + lost - k}; {k * per} de {label} "
                        f"({pool} → {pool - k * per}) (rules/system.json#shadows.cost)", "cost": k * per}
    sh = ch.get("shadow")
    if not isinstance(sh, dict) or sh.get("owner") != owner_id:
        raise EngineError("BAD_ARGS", f"{target} não é sombra nomeada de {owner_id} (shadow.owner)")
    hp = (ch.get("stats") or {}).get("hp") or {}
    if ch.get("status") != "dead" and int(_pool_now(c, turn, target, ch, "stats.hp.current")) > 0:
        raise EngineError("REMAKE_NONE", f"{target} não foi destruída: refazer é para a sombra que caiu")
    grank = R.guild_rank_as_rank(u, (ch.get("monster") or {}).get("guild_rank") or u.guild_ranks[0])
    cost = int(u.rules("ranks")["mana_cost"][grank])
    if cost > pool:
        raise EngineError("NO_MANA", f"refazer {target} (rank {grank}) custa {cost} > {label} {pool} de {owner_id}")
    _stage_inc(c, turn, owner_id, "stats.mana.current", -cost, f"refazer:{target} (rank {grank})")
    _stage_set(c, turn, target, [("stats.hp.current", int(hp.get("max") or 0)), ("status", "alive"), ("conditions", [])],
               f"refazer:{owner_id}")
    return {"line": f"🌑 {owner_id} refaz {target}: PV {hp.get('max')}, de pé; {cost} de {label} ({pool} → {pool - cost}), o custo do "
                    f"rank {grank} (rules/ranks.json#mana_cost; rules/system.json#shadows.cost)", "cost": cost}


def capacity(c: Campaign, owner: dict) -> tuple[int, str]:
    """Quantas sombras de massa o Jogador guarda (rules/system.json#shadows.capacity): o limite da semente pela faixa do INT; da
    faixa mana_max_from para cima, o stats.mana.max, com piso no limite (DEV-20261210-SL-66, autor 11/12)."""
    _, limit, why, _, b = strength(c, owner, "semente", None)
    why = why.split(";")[0]
    start = ((c.universe.rules("system").get("shadows") or {}).get("capacity") or {}).get("mana_max_from")
    bands = c.universe.rules("attributes")["scale_bands"]
    first = next((i for i, x in enumerate(bands) if start and x["category"].startswith(start)), None)
    top = int((((owner.get("stats") or {}).get("mana") or {}).get("max")) or 0)
    if first is not None and b >= first and top > limit:
        limit, why = top, f"{why}; da faixa '{start}' a reserva é o stats.mana.max, {top} (rules/system.json#shadows.capacity)"
    if pct := R.mechanic_total(c.universe, owner, "reserve_pct")[0]:  # o Armazenamento na max (#skills.canon)
        limit, why = limit * pct // 100, f"{why}; o Armazenamento na max guarda {pct}%"
    return limit, why


def _mass_reserve(c: Campaign, turn: str | None, owner_id: str) -> int:
    """A soma de troop.reserve das tropas de sombra do dono, com o que o turno aberto já gravou ou criou."""
    ids = {cid for cid, ch in c.characters().items() if isinstance(ch.get("troop"), dict)}
    ids |= {o["file"].rsplit("/", 1)[-1][:-5] for o in _turn_ops(c, turn) if o.get("op") == "create"
            and isinstance(o.get("value"), dict) and isinstance(o["value"].get("troop"), dict)}
    total = 0
    for cid in ids:
        tr = _who(c, cid, turn) or {}
        if (tr.get("troop") or {}).get("owner") == owner_id and tr["troop"].get("kind") == "sombra":
            total += int(_staged_set(c, turn, cid, "troop.reserve", 0) or 0)
    return total


def _turn_ops(c: Campaign, turn: str | None) -> list:
    from .apply import turn_rel

    return c.load(turn_rel(c, turn), {}).get("state_changes") or [] if turn else []


def _abs(clock: dict) -> int:
    return int(clock.get("absolute_day", 0)) * 1440 + int(clock.get("minute", 0))


def _death_minutes_ago(c: Campaign, turn: str | None, cid: str) -> int:
    """Minutos desde a morte: o turno aplicado mais novo que mexeu no PV ou no status da ficha (o aberto conta como agora)."""
    from .apply import turn_rel

    file = f"entities/characters/{cid}.json"
    if any(o.get("file") == file and o.get("path") in ("stats.hp.current", "status") for o in _turn_ops(c, turn)):
        return 0
    cur = turn_rel(c, turn) if turn else None
    for rel in sorted(c.listdir("turns"), reverse=True)[:300]:  # shortcut: 300 turnos para trás; morto mais velho já passou do prazo
        if rel == cur:
            continue
        t = c.load(rel, {})
        if t.get("status") == "applied" and any(o.get("file") == file and o.get("path") in ("stats.hp.current", "status")
                                                for o in t.get("state_changes") or []):
            return max(0, _abs(c.clock) - _abs(t.get("clock_after") or c.clock))
    return 0


def _staged_set(c: Campaign, turn: str | None, cid: str, path: str, default=None):
    """O último 'set' do turno aberto no caminho da ficha, ou o valor dela (a extração do mesmo turno conta: sem isso o mesmo morto
    levantava duas vezes, ensaio da leva 281)."""
    file = f"entities/characters/{cid}.json"
    sets = [o for o in _turn_ops(c, turn) if o.get("file") == file and o.get("path") == path and o.get("op") == "set"]
    if sets:
        return sets[-1].get("value")
    node = _who(c, cid, turn) or {}
    for k in path.split("."):
        node = node.get(k) if isinstance(node, dict) else None
    return default if node is None else node


def _dead_heads(c: Campaign, turn: str | None, cid: str, ch: dict) -> int:
    """Cabeças mortas de uma tropa ou horda que ainda dão sombra: as que o PV perdeu menos as já extraídas."""
    hh = int(ch["troop"]["head_hp"])
    alive = max(0, _pool_now_any(c, turn, cid, ch))
    return max(0, int(ch["stats"]["hp"]["max"]) // hh - math.ceil(alive / hh) - int(_staged_set(c, turn, cid, "troop.extracted", 0) or 0))


def _pool_now_any(c: Campaign, turn: str | None, cid: str, ch: dict) -> int:
    """O PV agora: o 'set' do turno aberto vence, depois os 'inc' (o _pool_now só soma os inc)."""
    from .combat import _pool_now

    file = f"entities/characters/{cid}.json"
    sets = [o for o in _turn_ops(c, turn) if o.get("file") == file and o.get("path") == "stats.hp.current" and o.get("op") == "set"]
    return int(sets[-1]["value"]) if sets else _pool_now(c, turn, cid, ch, "stats.hp.current")


def _is_dead(c: Campaign, turn: str | None, cid: str, ch: dict) -> bool:
    file = f"entities/characters/{cid}.json"
    if any(o.get("file") == file and o.get("path") == "status" and o.get("value") == "dead" for o in _turn_ops(c, turn)):
        return True
    return ch.get("status") == "dead" or _pool_now_any(c, turn, cid, ch) <= 0


def initial_patente(u, value: int, boss: bool) -> str:
    """A patente na hora da extração pela régua base (rules/system.json#shadows.initial_rank): a faixa do maior atributo do
    extraído; abaixo de 18, Normal; o chefe na faixa da Normal é Elite; a de um por vez fica de fora (é nomeada)."""
    ranks = _shadows(u).get("ranks") or {}
    bands, best = ranks.get("bands") or {}, None
    for p in ranks.get("order") or list(bands):
        if not bands[p].get("one_at_a_time") and int(bands[p]["attribute"][0]) <= value and p != "elite":
            best = p
    best = best or "normal"
    return "elite" if best == "normal" and boss else best


def extract(c: Campaign, owner_id: str, specs: list[str], *, turn: str, rng=None, names: dict | None = None,
            into: str | None = None) -> dict:
    """Extrai sombras de mortos num registro só: 3 tentativas por morto (um d20 cada; a escala vale), o prazo desde a morte, a
    patente inicial; a massa vai à tropa de sombra da espécie e da patente (troop.reserve) e o nomeado ganha ficha."""
    from .apply import turn_rel
    from .magic import with_staged_disciplines

    u, names = c.universe, names or {}
    rule(c)
    if c.load(turn_rel(c, turn), {}).get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se extrai num turno proposto ({turn})")
    ext = _shadows(u).get("extraction") or {}
    if not ext:
        raise EngineError("EXTRACT_OFF", f"o universo {u.id} não tem extração (rules/system.json#shadows.extraction)")
    owner = with_staged_disciplines(c, owner_id, _who(c, owner_id, turn), _turn_ops(c, turn))
    if owner is None:
        raise EngineError("REF", f"dono inexistente: {owner_id}")
    if not _has_shadow_class(u, owner):
        raise EngineError("EXTRACT_NO_CLASS", f"{owner_id} sem a classe das sombras: a Extração vem no Job Change "
                                              f"(rules/system.json#class.gives)")
    win = ext.get("window") or {}
    tries = int(ext.get("tries", 3))
    attr = u.attribute((_shadows(u).get("scale") or {}).get("attribute") or "INT")
    val = R.effective_attribute(u, owner, attr)[0]
    mod = R.modifier(u, val)
    own_rank = R.attribute_rank(u, owner) or R.guild_rank_as_rank(u, u.guild_ranks[0])
    far = int(u.rules("attributes").get("task_bands", {}).get("casual_if_gap_at_least", 2))
    plan = []
    ids = [x.partition(":")[0] for x in specs]
    if len(set(ids)) != len(ids):
        raise EngineError("BAD_ARGS", f"--alvos repete morto: {', '.join(sorted({i for i in ids if ids.count(i) > 1}))}")
    for spec in specs:
        cid, _, k = spec.partition(":")
        tgt = _who(c, cid, turn)
        if tgt is None:
            raise EngineError("REF", f"morto inexistente: {cid}")
        if is_troop(tgt):
            n = int(k or _dead_heads(c, turn, cid, tgt))
            if n < 1 or n > _dead_heads(c, turn, cid, tgt):
                raise EngineError("EXTRACT_HEADS", f"{cid}: {_dead_heads(c, turn, cid, tgt)} cabeça(s) morta(s) sem extração, pedidas {n}")
        else:
            n = 1
            if not _is_dead(c, turn, cid, tgt):
                raise EngineError("EXTRACT_ALIVE", f"{cid} não está morto: a extração é do cadáver (rules/system.json#shadows.extraction)")
            if done := _staged_set(c, turn, cid, "shadow_extracted"):
                raise EngineError("EXTRACT_DONE", f"{cid} já passou pela extração ({done})")
        grank = (tgt.get("monster") or {}).get("guild_rank") or _guild_rank(u, target_rank(c, tgt, "espada", None))
        trank = R.guild_rank_as_rank(u, grank)
        if u.rank_index(trank) > u.rank_index(own_rank):
            raise EngineError("EXTRACT_STRONGER", f"{cid} é {trank}, acima do rank real {own_rank} de {owner_id} "
                                                  f"(rules/system.json#shadows.extraction.never)")
        ago = _death_minutes_ago(c, turn, cid)
        if win and ago > int(win["disadvantage_minutes"]):
            raise EngineError("EXTRACT_TOO_LATE", f"{cid} morto há {ago} min (> {win['disadvantage_minutes']}): não dá mais sombra "
                                                  f"(rules/system.json#shadows.extraction.window)")
        mode = "dis" if win and ago > int(win["normal_minutes"]) else "normal"
        boss = is_boss(tgt)
        dc = int(u.rules("checks")["threat_dc"][grank]["boss" if boss else "standard"])
        gap = R.band_index(u, val) - (R.task_band(u, f"mundo:{grank}") or 0)
        scale = "auto_success" if gap >= far else "auto_failure" if gap <= -far else mode
        attrs = (tgt.get("stats") or {}).get("attributes") or {}
        plan.append({"id": cid, "n": n, "troop": is_troop(tgt), "grank": grank, "dc": dc, "ago": ago, "scale": scale,
                     "patente": initial_patente(u, max(attrs.values(), default=0), boss), "sp": (tgt.get("troop") or {}).get("species")
                     or (tgt.get("monster") or {}).get("species") or "morto", "tgt": tgt})
    for cid in names:
        if not any(p["id"] == cid and not p["troop"] for p in plan):
            raise EngineError("BAD_ARGS", f"--nomear {cid}: só um morto da lista, com ficha própria (não tropa)")
    # os dados: 3 tentativas por cabeça, num registro por até 100 dados
    need = sum(p["n"] * tries * (2 if p["scale"] == "dis" else 1) for p in plan if p["scale"] in ("normal", "dis"))
    dice, records = [], []
    while len(dice) < need:
        k = min(100, need - len(dice))
        rec = _engine_roll(c, f"{k}d20", f"extração de sombras ({len(plan)} morto(s))", turn, owner_id, rng)
        rec.pop("_natural")
        dice += rec["dice"]
        records.append(rec)
    it = iter(dice)
    lines, prov = [], [f"{attr} {val} → mod {mod:+d} (ficha {owner_id}) · {tries} tentativas por morto · rank real {own_rank}"]
    for p in plan:
        ok = lost = 0
        each = []
        for _ in range(p["n"]):
            if p["scale"] == "auto_success":
                ok += 1
                continue
            if p["scale"] == "auto_failure":
                lost += 1
                continue
            got = []
            for _t in range(tries):
                d = min(next(it), next(it)) if p["scale"] == "dis" else next(it)
                got.append(d)
                if d == 20 or (d != 1 and d + mod >= p["dc"]):
                    break
            each.append(got)
            if got[-1] == 20 or (got[-1] != 1 and got[-1] + mod >= p["dc"]):
                ok += 1
            else:
                lost += 1
        p.update(ok=ok, lost=lost, each=each)
        how = {"auto_success": "sem dado (escala: 2+ faixas acima)", "auto_failure": "sem dado (escala: 2+ faixas abaixo)",
               "dis": f"desvantagem (morto há {p['ago']} min)", "normal": "normal"}[p["scale"]]
        lines.append(f"🌑 {p['id']}{' ×' + str(p['n']) if p['troop'] else ''} (CD {p['dc']}, ameaça {p['grank']}{' chefe' if is_boss(p['tgt']) else ''}, "
                     f"{how}): {ok} levanta(m), {lost} perdido(s){' · ' + str(each[:12]) if each else ''}")
    rec0 = {"actor": owner_id, "purpose": "extração de sombras", "source": "engine" if records else "scale", "formula": None,
            "dice": [], "kept": None, "modifier": mod, "total": None,
            "degree": ("success" if any(p["ok"] for p in plan) else "failure") if records else "auto_success", "dc_basis": "rules/checks.json#threat_dc pela ameaça do morto",
            "extraction": [{k: p[k] for k in ("id", "n", "dc", "scale", "ok", "lost", "patente", "ago")} for p in plan],
            "provenance": " · ".join(prov) + " (rules/system.json#shadows.extraction)"}
    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    ops = data.setdefault("state_changes", [])
    reason = "extracao:" + owner_id
    short = owner_id.split("_", 1)[-1]
    cap, cap_why = capacity(c, owner)
    room = cap - _mass_reserve(c, turn, owner_id)  # o armazenamento do Jogador (rules/system.json#shadows.capacity)
    for p in plan:
        file = f"entities/characters/{p['id']}.json"
        if p["troop"]:
            ops.append({"by": "rules", "op": "set", "file": file, "path": "troop.extracted",
                        "value": int(_staged_set(c, turn, p["id"], "troop.extracted", 0) or 0) + p["n"], "reason": reason})
        else:
            ops.append({"by": "rules", "op": "set", "file": file, "path": "shadow_extracted",
                        "value": {"by": owner_id, "turn": turn, "ok": bool(p["ok"])}, "reason": reason})
        if not p["ok"]:
            continue
        # o chefe e a pessoa levantam com o nome da ficha, o que o Sistema mostrou na luta; --nomear dá outro (só no universo com
        # #windows.enemy_name, o SL: DEV-20261208-SL-54); o monstro comum vai à massa, salvo o --nomear
        true_name = bool(((u.optional_rules("system") or {}).get("windows") or {}).get("enemy_name")) and is_boss(p["tgt"])
        if p["id"] in names or (not p["troop"] and true_name):
            name = names.get(p["id"]) or (p["tgt"].get("profile") or {}).get("name") or p["id"]
            nid = "npc_sombra_" + p["id"].split("_", 1)[-1]
            lo, hi, note = shadow_band(u, owner, p["patente"])
            sheet = json_copy(p["tgt"])
            attrs = {a: max(lo, min(hi, int(v))) for a, v in (sheet.get("stats") or {}).get("attributes", {}).items()}
            grank = _guild_rank(u, _rank_of_attribute(u, max(attrs.values())))
            table = u.rules("combat")["monster_by_rank"][grank]
            hpr = u.rules("checks")["threat_dc"][grank]["hp"]
            sheet.update({"id": nid, "status": "alive", "location": owner.get("location"), "conditions": [], "injuries": [],
                          "shadow": {"owner": owner_id, "patente": p["patente"], "from": p["id"]}})
            sheet.pop("shadow_extracted", None)
            sheet["abilities"] = {**(sheet.get("abilities") or {}), "techniques": gifts.inherit(u, owner, p["tgt"], p["patente"], R.guild_rank_as_rank(u, grank))}
            sheet["profile"] = {**(sheet.get("profile") or {}), "name": name}
            sheet["monster"] = {**(sheet.get("monster") or {}), "guild_rank": grank, "attack": table["attack"], "damage": table["damage"],
                                "stats_reason": f"sombra nomeada de {p['id']}: patente {p['patente']} ({lo}–{hi}{note})"}
            sheet["stats"] = {**sheet["stats"], "attributes": attrs, "ac": int(table["ac"]), "hp": {"current": hpr[1], "max": hpr[1]}}
            ops.append({"by": "rules", "op": "create", "file": f"entities/characters/{nid}.json", "value": sheet, "reason": reason})
            lines.append(f"👤 {nid} «{name}» ({'o nome do jogador' if p['id'] in names else 'o nome da ficha, o que o Sistema mostrou'}): "
                         f"sombra nomeada, patente {p['patente']} ({lo}–{hi}), rank {grank}; "
                         f"chama com engine cast --discipline sombras --invocado {nid} --rank <o dela>")
            if gifts.rules(u):
                kept = " · ".join(f"{t['name']} Nv.{t.get('level')}" for t in sheet["abilities"]["techniques"])
                less = gifts.due(u, sheet)
                lines.append(f"   🎁 guarda da vida: {kept or 'nada gravado'}" + (f"; falta(m) {less} dom(ns)" if less else "")
                             + f" · {gifts.speaks(c, sheet)} · a voz, a vontade e a amiga ou rival entram já, pelo engine tropa dom --help")
            continue
        keep = max(0, min(p["ok"], room))
        if keep < p["ok"]:
            lines.append(f"🌑 {p['ok'] - keep} sombra(s) de {p['id']} sem lugar: o exército guarda {cap} ({cap_why}; "
                         f"rules/system.json#shadows.capacity)")
            p["ok"], p["unstored"] = keep, p["ok"] - keep
        room -= keep
        if not keep:
            continue
        tid = into or f"tropa_sombra_{short}_{p['sp']}_{p['patente']}"
        tr = _who(c, tid, turn)
        if tr is not None:
            was = int(_staged_set(c, turn, tid, "troop.reserve", 0) or tr["troop"].get("reserve") or 0)
            ops.append({"by": "rules", "op": "set", "file": f"entities/characters/{tid}.json", "path": "troop.reserve",
                        "value": was + p["ok"], "reason": reason})
            lines.append(f"🪖 {tid}: reserva {was} → {was + p['ok']}")
            continue
        rank, _, why, value, band = strength(c, owner, "sombra", p["patente"])
        table = u.rules("combat")["monster_by_rank"][rank]
        head_hp = int(u.rules("checks")["threat_dc"][rank]["hp"][0])
        ops.append({"by": "rules", "op": "create", "file": f"entities/characters/{tid}.json", "value": {
            "id": tid, "kind": "npc", "status": "alive",
            "profile": {"name": f"Sombras de {p['sp']} ({p['patente']})", "race": None, "physically_adult": True,
                        "appearance": _form(c, "sombra", band) or p["sp"], "personality": f"obedece a {owner_id}", "voice": "",
                        "wants": f"o que {owner_id} mandar"},
            "monster": {"guild_rank": rank, "species": p["sp"], "stats_reason": why},
            "troop": {"owner": owner_id, "kind": "sombra", "head_hp": head_hp, "species": p["sp"], "patente": p["patente"],
                      "reserve": p["ok"]},
            "stats": {"attributes": {a: value for a in u.attributes}, "hp": {"current": 0, "max": head_hp * p["ok"]},
                      "mana": {"current": 0, "max": 0}, "ac": int(table["ac"]), "physical_milestones": 0},
            "abilities": {"disciplines": {}, "sword": {"school": None, "rank": None}, "traits": [], "techniques": [],
                          "silent_casting": [], "languages": []},
            "inventory": {"carried": [], "equipped": {}}, "location": owner.get("location"), "conditions": [], "injuries": [],
            "training": {}, "titles": [], "faction_ids": []}, "reason": reason})
        lines.append(f"🪖 {tid} nasce na reserva com {p['ok']} (patente {p['patente']}, rank {rank}); "
                     f"engine tropa chamar --tropa {tid} --dono {owner_id} --n N")
    rec0["extraction"] = [{k: p.get(k, 0) for k in ("id", "n", "dc", "scale", "ok", "lost", "unstored", "patente", "ago")} for p in plan]
    c.write_now(rel, data)
    if records:  # o resultado vai no primeiro registro; os outros só levam os dados que passaram de 100
        records[0].update({k: v for k, v in rec0.items() if k in ("extraction", "provenance", "dc_basis", "degree")})
    for rec in records or [rec0]:
        attach_roll(c, turn, rec)
    return {"line": "\n".join(lines + ["⚙️ " + rec0["provenance"]]), "extraction": rec0["extraction"]}


def json_copy(d: dict) -> dict:
    import json

    return json.loads(json.dumps(d))
