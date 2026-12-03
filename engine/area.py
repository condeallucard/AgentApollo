"""Golpe em área (rules/combat.json#area; leva 279, autor 03/12: 'feitiço em área tanto meu quanto do inimigo').

Quantos a área pega sai do tamanho dela (a tabela de alvos em área do D&D; a tropa cerrada cabe em dobro). O dano é rolado uma
vez; cada alvo resiste (AGI contra a CD de quem lança) e o sucesso leva metade; o capanga que falha cai, o que resiste não leva
nada. A tropa resiste num registro só, um d20 por cabeça (o golpe dela, rules/combat.json#troops)."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Callable

from . import rules as R
from . import troops
from .campaign import Campaign
from .checks import _engine_roll, _who, attach_roll, floor_rank, target_rank
from .errors import EngineError


def capacity(c: Campaign, shape: str, size: float) -> int:
    """Quantos alvos espalhados cabem na área (rules/combat.json#area.per_target_m)."""
    spec = c.universe.rules("combat")["area"]
    per = spec["per_target_m"]
    if shape not in per:
        raise EngineError("BAD_ARGS", f"--forma ∈ {list(per)} (rules/combat.json#area)")
    if not size or size <= 0:
        raise EngineError("BAD_ARGS", "--tamanho: o raio, o lado ou o comprimento em metros (rules/combat.json#area)")
    return max(1, int(size // float(per[shape])))


def _source(c: Campaign, attacker: str, att: dict, cast: str | None, turn: str, shape: str | None, size: float | None):
    """(dano, rank do golpe, CD, procedência, forma, tamanho, fator, rótulo): o cast do turno ou a área declarada do monstro."""
    from .apply import turn_rel

    u = c.universe
    if cast:
        data = c.load(turn_rel(c, turn))
        rec = next((x for x in data.get("casts") or [] if x.get("id") == cast), None)
        if rec is None or rec.get("caster") != attacker:
            raise EngineError("CAST_REF", f"{cast} não é conjuração de {attacker} neste turno ({turn}): engine cast … --turn {turn} primeiro")
        if rec.get("failed"):
            raise EngineError("CAST_FAILED", f"{cast} falhou no teste da magia mista: não sai (rules/magic.json#mixed_magic)")
        if not rec.get("damage") or rec.get("damage") == "narrative":
            raise EngineError("CAST_NO_DAMAGE", f"{cast} sem dano numérico na tabela (rules/ranks.json#spell_damage)")
        if not shape or not size:
            raise EngineError("BAD_ARGS", "o feitiço em área pede --forma e --tamanho (o que o Mestre narra da forma; rules/combat.json#area)")
        disc = str(rec.get("discipline") or "").split("+")[0]
        imod = R.modifier(u, R.effective_attribute(u, att, "INT")[0]) if u.rules("combat").get("attribute_in_damage", True) else 0
        expr = f"{rec['damage']}{imod:+d}" if imod else rec["damage"]
        pot = Fraction(str(rec.get("potency_multiplier") or 1)).limit_denominator(100)
        mults = [int(m["magic_damage_mult"]) for _n, m in R.powers(u, att) if isinstance(m.get("magic_damage_mult"), int)
                 and not isinstance(m.get("magic_damage_mult"), bool) and m["magic_damage_mult"] > 1]
        pot *= max(mults, default=1)
        return (expr, rec.get("effective_rank"), f"passive:{attacker}:CON:{disc}",
                f"{cast} ({rec.get('forma') or disc}) {rec.get('spell_rank')} → rank efetivo {rec.get('effective_rank')}"
                + (f" + mod INT {imod:+d}" if imod else "") + " (rules/ranks.json#spell_damage)", shape, size,
                (pot.numerator, pot.denominator), f"{attacker}:{disc}", False)
    m = att.get("monster")
    area = (m or {}).get("area") if isinstance(m, dict) else None
    if not isinstance(area, dict):
        raise EngineError("AREA_SOURCE", f"{attacker}: área só por feitiço do turno (--cast c<n>) ou pelo golpe em área da ficha do "
                                         f"monstro (monster.area {{name, shape, size}}; rules/combat.json#area)")
    rank = R.guild_rank_as_rank(u, m["guild_rank"])
    table = u.rules("combat")["monster_by_rank"][m["guild_rank"]]
    threat = u.rules("checks")["threat_dc"][rank]
    dc = int(area.get("dc") or threat["boss" if m.get("boss") else "standard"])
    spec = str(dc) if area.get("dc") else f"mundo:{rank}" + (":boss" if m.get("boss") else "")
    return (area.get("damage") or m.get("damage") or table["damage"], rank, spec,
            f"{area.get('name') or 'golpe em área'} de {attacker}: dano {area.get('damage') or m.get('damage') or table['damage']}, CD {dc} "
            f"(monster.area; rules/checks.json#threat_dc.{rank}, rules/combat.json#monster_by_rank)",
            shape or area.get("shape"), size or area.get("size"), (1, 1), f"{attacker}:area", True)


def run_area(c: Campaign, attacker: str, targets: list[str], *, turn: str, cast: str | None = None, shape: str | None = None,
             size: float | None = None, rng: Callable[[int], int] | None = None) -> dict:
    from .combat import _barrier_of, _barriers_hold, _land, _refuse_stunned, minion_of
    from .checks import run_check

    u = c.universe
    if not turn:
        raise EngineError("BAD_ARGS", "area exige --turn: o dano e as resistências vão no turno proposto")
    att = _who(c, attacker, turn)
    if att is None:
        raise EngineError("REF", f"atacante inexistente: {attacker}")
    _refuse_stunned(c, turn, attacker, att)
    if len(set(targets)) != len(targets) or not targets:
        raise EngineError("BAD_ARGS", "--alvos: ids separados por vírgula, cada um uma vez")
    sheets = {t: _who(c, t, turn) for t in targets}
    if missing := [t for t, s in sheets.items() if s is None]:
        raise EngineError("REF", f"alvo inexistente: {', '.join(missing)}")
    expr, rank, dc_spec, why, shape, size, factor, source, physical = _source(c, attacker, att, cast, turn, shape, size)
    cap = capacity(c, shape, float(size))
    dense = int(u.rules("combat")["area"].get("troop_density", 2))
    singles = [t for t in targets if not troops.is_troop(sheets[t])]
    if len(singles) > cap:
        raise EngineError("AREA_TOO_MANY", f"{shape} de {size:g} m pega {cap} espalhados; pedidos {len(singles)} "
                                           f"(rules/combat.json#area.per_target_m)")
    room = (cap - len(singles)) * dense  # a tropa cerrada ocupa o que sobrou, em dobro
    lines = [f"💥 {attacker}: {shape} de {size:g} m → cabem {cap} espalhados (a tropa cerrada, {dense}×) · {', '.join(targets)}",
             f"⚙️ {why}; cada alvo resiste com AGI, metade no sucesso; o capanga que falha cai, o que resiste não leva nada "
             f"(rules/combat.json#area)"]
    dmg = _engine_roll(c, expr, f"dano em área de {attacker}", turn, attacker, rng)
    dmg.pop("_natural")
    dmg["why"] = why
    attach_roll(c, turn, dmg)
    from .apply import turn_rel

    did = c.load(turn_rel(c, turn))["rolls"][-1]["id"]
    total = max(0, dmg["total"])
    lines.append(f"🎲 dano em área: {dmg['formula']} = [{', '.join(map(str, dmg['dice']))}]{dmg['modifier']:+d} = {total}")
    out = {"damage": total, "targets": {}}
    for t in targets:
        tgt = sheets[t]
        if troops.is_troop(tgt):
            n = min(troops.heads(c, turn, t, tgt), room)
            room -= n
            out["targets"][t] = _troop_save(c, turn, rng, attacker, t, tgt, n, dc_spec, rank, total, factor, lines)
            continue
        res = run_check(c, t, "AGI", dc_spec, vs_rank=rank, turn=turn, rng=rng, purpose=f"resistir à área de {attacker} ({did})",
                        why=why)
        lines += [res["line"], res["provenance"]]
        saved = res["roll"]["degree"] in ("success", "critical_success", "auto_success")
        minion = minion_of(c, turn, attacker, t, tgt)
        if minion and saved:
            lines.append(f"👥 {t}: capanga que resistiu, sai sem dano (rules/combat.json#area)")
            out["targets"][t] = {"saved": True, "taken": 0}
            continue
        if _barriers_hold(c, turn, t, tgt, _barrier_of(u, t, tgt, []), None, rank, lines):
            out["targets"][t] = {"saved": saved, "blocked": True, "taken": 0}
            continue
        sub: dict = {}
        half = (factor[0], factor[1] * 2) if saved else factor
        _land(c, turn, attacker, t, tgt, total, [], 0, source, lines, sub, nonlethal=False, fixed_reason=f"roll:{did}",
              factor=half, physical=physical, dmg_ids=[did])
        out["targets"][t] = {"saved": saved, "taken": sub.get("taken", 0)}
    out["line"] = "\n".join(lines)
    return out


def _troop_save(c: Campaign, turn: str, rng, attacker: str, t: str, tgt: dict, n: int, dc_spec: str, rank: str | None,
                total: int, factor: tuple[int, int], lines: list[str]) -> dict:
    """As n cabeças na área resistem num registro (um d20 por cabeça); a que falha leva o dano, a que resiste metade, nenhuma mais
    que o PV dela; na tropa de capangas a que falha cai e a que resiste fica."""
    from .checks import resolve_dc
    from .combat import _hp_loss, minion_of

    u = c.universe
    if n < 1:
        lines.append(f"🪖 {t}: nenhuma cabeça cabe no que sobrou da área")
        return {"heads": 0, "fallen": 0}
    hh = int(tgt["troop"]["head_hp"])
    dc = int(resolve_dc(c, dc_spec, turn)[0])
    mod = R.modifier(u, R.effective_attribute(u, tgt, u.attribute("AGI"))[0])
    trank = floor_rank(c, tgt, target_rank(c, tgt, None, None))
    scale = R.scale_resolution(u, trank, rank) if rank and trank else "normal"
    if scale in ("auto_success", "auto_failure"):
        fails = 0 if scale == "auto_success" else n
        rec = None
        lines.append(f"🪖 {t}: {n} cabeças na área, escala {trank} vs {rank} → {scale}, sem dado")
    else:
        rec = _engine_roll(c, f"{n}d20", f"{t} resiste à área de {attacker} ({n} cabeças)", turn, t, rng)
        rec.pop("_natural")
        fails = sum(1 for d in rec["dice"] if d == 1 or (d != 20 and d + mod < dc))
        rec.update({"dc": dc, "troop": {"heads": n, "saves": n - fails, "mode": "normal"}})
        attach_roll(c, turn, rec)
        lines.append(f"🪖 {t}: {n}×1d20{mod:+d} = {rec['dice']} vs CD {dc} → {n - fails} resistem, {fails} falham")
    full = -(-total * factor[0] // factor[1]) if factor[0] != 1 else total // factor[1]
    half = full // 2
    if minion_of(c, turn, attacker, t, tgt):
        loss, why = fails * hh, "capanga: a que falha cai, a que resiste fica"
    else:
        loss, why = fails * min(full, hh) + (n - fails) * min(half, hh), f"{full} na que falha, {half} na que resiste, até {hh} cada"
    before = troops.heads(c, turn, t, tgt)
    if loss:
        _hp_loss(c, turn, t, tgt, loss, f"area:{attacker}", lines, attacker=attacker)
    after = troops.heads(c, turn, t, tgt)
    lines.append(f"🪖 {t}: {before} → {after} cabeças ({why}; rules/combat.json#area)")
    return {"heads": n, "fails": fails, "fallen": before - after, "taken": loss}
