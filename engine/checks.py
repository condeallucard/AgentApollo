"""Testes com procedência: o número vem da ficha e da tabela, não do agente.

"Você não rola, você invoca" (narutorpg): atributo e rank são lidos do
arquivo do personagem; a CD sai de uma tabela nomeada; a saída tem a linha
🎲 (resultado) e a linha ⚙️ (de onde veio cada número). Override manual
aparece marcado, nunca escondido.
"""

from __future__ import annotations

from typing import Callable

from . import dice as dice_mod
from . import rules as R
from .campaign import Campaign
from .errors import EngineError
from .jsonio import dump_json

DEGREE_PT = {"critical_success": "SUCESSO CRÍTICO", "success": "SUCESSO", "failure": "FALHA",
             "critical_failure": "FALHA CRÍTICA", "auto_success": "SUCESSO AUTOMÁTICO (escala)"}


def actor_rank(ch: dict, rank_of: str | None) -> str | None:
    if not rank_of or rank_of == "none":
        return None
    ab = ch.get("abilities") or {}
    if rank_of in ("espada", "sword"):
        return (ab.get("sword") or {}).get("rank")
    return (ab.get("disciplines") or {}).get(rank_of)


def target_rank(c: Campaign, target: dict, rank_of: str | None, explicit: str | None) -> str | None:
    u = c.universe
    if explicit:
        if explicit in u.guild_ranks:
            return R.guild_rank_as_rank(u, explicit)
        u.rank_index(explicit)
        return explicit
    monster = target.get("monster") or {}
    if monster.get("guild_rank"):
        return R.guild_rank_as_rank(u, monster["guild_rank"])
    same = actor_rank(target, rank_of)
    if same:
        return same
    ab = target.get("abilities") or {}
    ranks = [r for r in (ab.get("disciplines") or {}).values()] + ([ab["sword"]["rank"]] if (ab.get("sword") or {}).get("rank") else [])
    return max(ranks, key=u.rank_index) if ranks else None


def resolve_dc(c: Campaign, spec: str) -> tuple[int, str, bool]:
    """(cd, procedência, manual?)."""
    u = c.universe
    parts = str(spec).split(":")
    head = parts[0]
    if head.isdigit() or head == "fixed":
        value = int(parts[-1])
        return value, f"CD {value} ⚠️ À MÃO (sem tabela)", True
    if head == "threat":
        boss = len(parts) > 2 and parts[2] == "boss"
        value = R.threat_dc(u, parts[1], boss)
        return value, f"CD {value} = ameaça {parts[1]}{' chefe' if boss else ' padrão'} (rules/checks.json#threat_dc)", False
    if head == "social":
        value = R.social_dc(u, parts[1], int(parts[2]) if len(parts) > 2 else None)
        lo, hi = u.rules("checks")["social_dc"][parts[1]]["range"]
        return value, f"CD {value} = social '{parts[1]}' (faixa {lo}–{hi}, rules/checks.json#social_dc)", False
    if head == "ac":
        target = c.character(parts[1])
        if target is None:
            raise EngineError("REF", f"alvo inexistente: {parts[1]}")
        value = int(target["stats"]["ac"])
        return value, f"CD {value} = CA de {parts[1]} (ficha)", False
    if head == "passive":
        target = c.character(parts[1])
        if target is None:
            raise EngineError("REF", f"alvo inexistente: {parts[1]}")
        attr = u.attribute(parts[2])
        value = 10 + R.modifier(u, target["stats"]["attributes"][attr])
        return value, f"CD {value} = 10 + mod {attr} de {parts[1]} (ficha)", False
    raise EngineError("BAD_DC", f"especificação de CD desconhecida: {spec} (threat:C · social:profissional · ac:<id> · passive:<id>:ATR · 15)")


def run_check(c: Campaign, actor: str, attr: str, dc_spec: str, *, rank_of: str | None = None, mode: str = "normal",
              vs: str | None = None, vs_rank: str | None = None, bonus: int = 0, purpose: str = "",
              turn: str | None = None, rng: Callable[[int], int] | None = None, use_pool: bool = False) -> dict:
    u = c.universe
    ch = c.character(actor)
    if ch is None:
        raise EngineError("REF", f"ator inexistente: {actor}")
    attr = u.attribute(attr)
    base_value = int(ch["stats"]["attributes"][attr])
    touki_bonus = 0
    touki = (ch.get("abilities") or {}).get("touki")
    if touki and attr in ("FOR", "AGI", "VIT"):
        touki_bonus = int(u.rules("swordsmanship")["touki"]["levels"][touki]["effective_bonus"].get(attr, 0))
    value = base_value + touki_bonus
    mod = R.modifier(u, value)
    rank = actor_rank(ch, rank_of)
    rank_bonus = R.attack_bonus(u, rank) if rank else 0
    if rank_bonus == "narrative":
        rank_bonus = 0
    dc, dc_note, manual_dc = resolve_dc(c, dc_spec)

    prov = [f"{attr} {base_value}{f' +{touki_bonus} Touki {touki}' if touki_bonus else ''} → mod {mod:+d} (ficha {actor})"]
    if rank:
        prov.append(f"rank {rank_of}={rank} → {int(rank_bonus):+d} (ficha; rules/ranks.json#attack_bonus)")
    if bonus:
        prov.append(f"bônus {bonus:+d} ⚠️ À MÃO")
    prov.append(dc_note)

    scale = "normal"
    if vs:
        target = c.character(vs)
        if target is None:
            raise EngineError("REF", f"alvo inexistente: {vs}")
        trank = target_rank(c, target, rank_of, vs_rank)
        scale = R.scale_resolution(u, rank, trank)
        prov.append(f"escala: {rank or '—'} vs {trank or '—'} → {scale} (rules/ranks.json#scale_resolution)")

    total_mod = mod + int(rank_bonus) + int(bonus)
    record = {"actor": actor, "purpose": purpose, "attribute": attr, "dc": dc, "dc_basis": dc_note, "manual": manual_dc or bool(bonus)}
    if scale == "auto_success":
        record.update({"formula": None, "dice": [], "kept": None, "modifier": total_mod, "total": None, "margin": None,
                       "degree": "auto_success", "source": "scale"})
        line = f"🎲 {attr}: sem rolagem — {DEGREE_PT['auto_success']} vs CD {dc}"
    else:
        if scale == "advantage":
            mode = "adv" if mode != "dis" else "normal"
        elif scale == "disadvantage":
            mode = "dis" if mode != "adv" else "normal"
        expr = f"1d20{total_mod:+d}"
        finish = None
        source = "engine"
        if use_pool:
            rng, finish = dice_mod.pool_rng(c.root)
        res = dice_mod.roll(expr, mode=mode, rng=rng)
        if finish:
            used = finish()
            source = f"pool#{used[0]:04d}"
        degree = R.degree(u, res["total"], dc, res["natural"])
        margin = res["total"] - dc
        record.update({"formula": expr, "mode": mode, "dice": res["dice"], "kept": res["kept"], "modifier": total_mod,
                       "total": res["total"], "margin": margin, "degree": degree, "source": source})
        dice_txt = f"[{', '.join(map(str, res['dice']))}]" + (f"→{res['kept']}" if mode != "normal" else "")
        adv = {"adv": " (vantagem)", "dis": " (desvantagem)"}.get(mode, "")
        line = f"🎲 {attr} {expr}{adv} = {dice_txt}{total_mod:+d} = {res['total']} vs CD {dc} → {DEGREE_PT[degree]} (margem {margin:+d})"
        if source == "engine":
            log = dice_mod.append_log(c.root, {"expr": expr, "mode": mode, "dice": res["dice"], "kept": res["kept"],
                                               "modifier": total_mod, "total": res["total"], "source": "engine",
                                               "purpose": purpose, "turn": turn, "actor": actor})
            record["log_id"] = log["id"]
    record["provenance"] = " · ".join(prov)
    out = {"line": line, "provenance": "⚙️ " + record["provenance"], "roll": record}
    if turn:
        attach_roll(c, turn, record)
    return out


def attach_roll(c: Campaign, turn: str, record: dict) -> None:
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa rolagem a turno proposto ({turn})")
    rolls = data.setdefault("rolls", [])
    record = dict(record)
    record.setdefault("id", f"r{len(rolls) + 1}")
    rolls.append(record)
    from .jsonio import write_atomic

    write_atomic(c.path(rel), dump_json(data))


def run_roll(c: Campaign | None, expr: str, *, mode: str = "normal", purpose: str = "", turn: str | None = None,
             rng: Callable[[int], int] | None = None, use_pool: bool = False) -> dict:
    finish = None
    source = "engine"
    if use_pool:
        if c is None:
            raise EngineError("BAD_ARGS", "--pool exige campanha")
        rng, finish = dice_mod.pool_rng(c.root)
    res = dice_mod.roll(expr, mode=mode, rng=rng)
    if finish:
        source = f"pool#{finish()[0]:04d}"
    record = {"formula": res["expr"], "mode": mode, "dice": res["dice"], "kept": res["kept"], "modifier": res["modifier"],
              "total": res["total"], "source": source, "purpose": purpose}
    if c is not None and source == "engine":
        log = dice_mod.append_log(c.root, {**{k: record[k] for k in ("mode", "dice", "kept", "modifier", "total", "source", "purpose")},
                                           "expr": res["expr"], "turn": turn})
        record["log_id"] = log["id"]
    line = f"🎲 {res['expr']} = [{', '.join(map(str, res['dice']))}]{res['modifier']:+d} = {res['total']}" if res["modifier"] else \
        f"🎲 {res['expr']} = [{', '.join(map(str, res['dice']))}] = {res['total']}"
    out = {"line": line, "roll": record}
    if turn and c is not None:
        attach_roll(c, turn, record)
    return out


def run_oracle(c: Campaign, likelihood: str, question: str, *, turn: str | None = None,
               rng: Callable[[int], int] | None = None) -> dict:
    u = c.universe
    chance = R.oracle_chance(u, likelihood)
    res = dice_mod.roll("1d100", rng=rng)
    value = res["total"]
    yes = value <= chance
    exceptional = value <= max(1, chance // 5) if yes else value > 100 - max(1, (100 - chance) // 5)
    answer = ("SIM" if yes else "NÃO") + (" (excepcional)" if exceptional else "")
    log = dice_mod.append_log(c.root, {"expr": "1d100", "mode": "oracle", "dice": res["dice"], "kept": value, "modifier": 0,
                                       "total": value, "source": "engine", "purpose": f"oráculo: {question}", "turn": turn})
    record = {"question": question, "likelihood": likelihood, "chance": chance, "roll": value, "answer": answer, "log_id": log["id"]}
    if turn:
        from .apply import turn_rel
        from .jsonio import write_atomic

        rel = turn_rel(c, turn)
        data = c.load_copy(rel)
        if data.get("status") != "proposed":
            raise EngineError("TURN_NOT_PROPOSED", f"só se anexa oráculo a turno proposto ({turn})")
        data.setdefault("oracle", []).append(record)
        data.setdefault("facts", []).append({"statement": f"{question} → {answer}", "by": "oracle", "about": []})
        write_atomic(c.path(rel), dump_json(data))
    line = f"🔮 Oráculo ({likelihood}, {chance}%): {question} → d100 = {value} → {answer}"
    return {"line": line, "oracle": record}
