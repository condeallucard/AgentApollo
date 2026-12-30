"""Combate com procedência: ataque, defesa, iniciativa, dano e morte (SM §34, rules/combat.json).

Saiu de checks.py (leva 53): o teste e a escala ficam lá; daqui usa o rank, a CD e a vantagem de lá.
"""

from __future__ import annotations

import math
import re
from pathlib import PurePosixPath
from typing import Callable

from . import dice as dice_mod
from . import festival
from . import rules as R
from .campaign import Campaign
from .errors import EngineError
from .magic import heritage_cost_multiplier, heritage_power
from . import outside_powers as outside
from . import troops
from .checks import (BOSS_ROUNDS, DEGREE_PT, MODE_PT, SCALE_PT, _engine_roll, _school, _style, _who, _with_adv, _with_dis, mask_note,
                     actor_rank, attach_roll, floor_rank, is_boss, target_rank)


def _check_engagement(c: Campaign, attacker: str, target: str, weapon: str | None, oportunidade: bool, turn: str | None = None) -> None:
    """Golpe corpo a corpo num encontro ativo que marca engajamento exige o alvo em corpo a corpo (rules/combat.json#engagement);
    o ataque de oportunidade também (o alvo está saindo, e a saída só grava no turno). A zona que o turno já grava conta:
    movimento e ação principal cabem na mesma rodada (rules/combat.json#actions; klein T000010)."""
    if troops.is_troop(_who(c, target, turn)):  # a massa cerca quem a golpeia: sem zona própria (rules/combat.json#troops.frontage)
        return
    enc = _encounter_now(c, turn)
    me = next((p for p in enc.get("participants", []) or [] if isinstance(p, dict) and p.get("id") == attacker), None)
    if not enc.get("active") or me is None or "engaged" not in me or weapon in RANGED_WEAPONS:
        return
    if target not in me["engaged"]:
        raise EngineError("NOT_ENGAGED", f"{target} não está em corpo a corpo com {attacker} (world/encounter.json engaged: "
                                         f"{me['engaged'] or 'ninguém'}): grave no turno a zona andada (engaged dos dois) antes do attack "
                                         f"(rules/combat.json#engagement)"
                                         + ("; oportunidade só contra quem sai do corpo a corpo" if oportunidade else ""))


def _encounter_now(c: Campaign, turn: str | None) -> dict:
    """O world/encounter.json com o que o turno proposto já gravou nele (zona, rodada, reforço)."""
    from .ops import apply_op

    enc = c.load("world/encounter.json", {}) or {}
    if turn:
        from .apply import turn_rel

        for o in c.load(turn_rel(c, turn), {}).get("state_changes", []) or []:
            if o.get("file") != "world/encounter.json":
                continue
            if not o.get("path") and isinstance(o.get("value"), dict):
                enc = o["value"]
            else:
                try:
                    enc = apply_op(enc, o)[0]
                except EngineError:  # op que o apply vai recusar não move ninguém aqui
                    pass
    return enc


def _reaction_spent(c: Campaign, turn: str | None, who: str) -> int | None:
    """A rodada em que ``who`` já gastou a reação (aparar, esquivar, oportunidade; rules/combat.json#defense.reaction), ou None.
    Conta os registros que gravam round e reaction (leva 278, achado DEV-20261203-SL-41)."""
    from .troops import round_rolls

    rnd, done = round_rolls(c, turn)
    return rnd if any(r.get("actor") == who and r.get("reaction") for r in done) else None


def refuse_spent_reaction(c: Campaign, turn: str | None, defender: str, de: dict, tecnica_alvo: str | None = None,
                          defesa_total: bool = False) -> None:
    """Antes de qualquer dado: quem já reagiu nesta rodada não apara nem esquiva de novo (REACTION_SPENT), salvo a defesa
    total ou o Estilo com all_reactions (rules/combat.json#defense.reaction)."""
    if defesa_total or (tecnica_alvo and _style(c.universe, de, defender, tecnica_alvo)[1].get("all_reactions")):
        return
    if (rnd := _reaction_spent(c, turn, defender)) is not None:
        raise EngineError("REACTION_SPENT", f"{defender} já gastou a reação na rodada {rnd}: não apara nem esquiva este golpe; tire "
                                            f"--apara/--esquiva (uma reação por rodada, rules/combat.json#defense.reaction; defesa "
                                            f"total ou o Estilo all_reactions reagem a todos)")


def _has_condition(c: Campaign, turn: str | None, cid: str, ch: dict, cond: str) -> bool:
    """A condição da ficha, com a que o turno já grava (append ou remove), como a zona (_check_engagement; klein T000026: o
    soldadinho entra e o Kang golpeia na mesma rodada)."""
    from .ops import apply_op

    if turn:
        from .apply import turn_rel

        for o in c.load(turn_rel(c, turn), {}).get("state_changes", []) or []:
            if o.get("file") == f"entities/characters/{cid}.json" and str(o.get("path") or "").startswith("conditions"):
                try:
                    ch = apply_op(ch, o)[0]
                except EngineError:  # op que o apply vai recusar não distrai ninguém aqui
                    pass
    return any(isinstance(x, dict) and x.get("id") == cond for x in ch.get("conditions", []) or [])


def _check_reach(c: Campaign, turn: str | None, attacker: str, att: dict, target: str, tgt: dict, weapon: str | None) -> None:
    """O alvo no ar (condição voando, só o universo que a tem): de perto só chega quem voa, atira ou é tão rápido quanto ele
    (o salto). DEV-20261218-SL-94."""
    u = c.universe
    if "voando" not in (u.rules("combat").get("conditions") or {}) or not _has_condition(c, turn, target, tgt, "voando") \
            or weapon in RANGED_WEAPONS or (att.get("monster") or {}).get("ranged") or _has_condition(c, turn, attacker, att, "voando"):
        return
    band = lambda ch: R.band_index(u, sum(_effective_attr(u, ch, "AGI")))  # noqa: E731
    if band(att) < band(tgt):
        raise EngineError("OUT_OF_REACH", f"{target} está no ar e {attacker} não voa, não atira e é mais lento: espera ele descer, "
                                          f"atira, lança magia ou monta em quem voa (rules/combat.json#conditions.voando)")


def _forge_extra(combat: dict, tecnica: str | None, tmech: dict, dmg_parts: list, prov: list) -> None:
    """O golpe da forja soma o dado do rank dele, a conta da arma do Sistema (leva 292); o degrau acima do teto tem dado (near_rank)."""
    table = combat["sword_rank_extra_damage"]
    tx = {**table, **(table.get("near_rank") or {})}.get(tmech.get("extra_damage_rank") or "")
    if tx and tx not in ("0", "narrative"):
        dmg_parts.append((tx, f"técnica {tecnica} {tmech['extra_damage_rank']}"))
        prov.append(f"técnica {tecnica}: +{tx} do rank {tmech['extra_damage_rank']} (mechanics.extra_damage_rank; "
                    f"rules/combat.json#sword_rank_extra_damage)")


def _distracted(c: Campaign, turn: str | None, cid: str, ch: dict) -> bool:
    """A condição distraído (rules/combat.json#conditions.distraido): ataca e reage com desvantagem."""
    return _has_condition(c, turn, cid, ch, "distraido")


def _refuse_stunned(c: Campaign, turn: str | None, attacker: str, att: dict) -> None:
    """Atordoado perde a próxima ação (rules/combat.json#conditions.atordoado): o golpe dele recusa até o Mestre tirar a condição."""
    if _has_condition(c, turn, attacker, att, "atordoado"):
        raise EngineError("STUNNED", f"{attacker} está atordoado: perde esta ação. Grave no turno op remove "
                                     f"entities/characters/{attacker}.json conditions[id=atordoado] (a ação perdida) e siga "
                                     f"sem o golpe dele (rules/combat.json#conditions.atordoado)")


def _feint_open(c: Campaign, turn: str | None, feinter: str, vs: str, degrees: tuple, striker: str, struck: str) -> bool:
    """A finta de ``feinter`` contra ``vs`` com grau em ``degrees``, nesta rodada ou na anterior (o último turno aplicado), ainda sem
    o golpe de ``striker`` em ``struck`` depois dela (rules/checks.json#contests.finta.window)."""
    from .apply import turn_rel
    from .checks import prev_applied_turn

    if not turn:
        return False
    rolls = [r for rel in [*prev_applied_turn(c, turn), turn_rel(c, turn)] for r in c.load(rel, {}).get("rolls", []) or []]
    won = [i for i, r in enumerate(rolls) if r.get("contest") == "finta" and r.get("actor") == feinter and r.get("vs") == vs
           and r.get("degree") in degrees]
    return bool(won) and not any(r.get("attack") and r.get("actor") == striker and r.get("purpose") == f"ataque em {struck}"
                                 for r in rolls[won[-1] + 1:])


def _feinted(c: Campaign, turn: str | None, attacker: str, target: str) -> bool:
    """O alvo comprou a finta de quem ataca e ainda não levou o golpe seguinte."""
    return _feint_open(c, turn, attacker, target, ("success", "critical_success", "auto_success"), attacker, target)


def _feint_backfired(c: Campaign, turn: str | None, attacker: str, target: str) -> bool:
    """A finta do alvo contra quem ataca saiu em falha crítica e o universo a faz sair pela culatra (#contests.finta.backfire):
    o próximo golpe de quem a leu não se defende (PF2e Feint)."""
    spec = (c.universe.rules("checks").get("contests") or {}).get("finta") or {}
    return bool(spec.get("backfire")) and _feint_open(c, turn, target, attacker, ("critical_failure",), attacker, target)


def _defend(c: Campaign, turn: str | None, rng, *, how: str, attacker: str, att: dict, att_rank: str | None, tmech: dict,
            defender: str, de: dict, target: str, hit_total: int, natural: int | None, tecnica_alvo: str | None = None,
            defesa_total: bool = False, spell_rank: str | None = None) -> dict:
    """Defesa ativa contra o golpe que acertou (rules/combat.json#defense): aparar (rank de espada) ou esquivar (AGI, sem rank).
    Devolve {defended, lines, record}; record None quando não houve dado."""
    u = c.universe
    verb = "aparar" if how == "apara" else "esquivar"
    drank = actor_rank(de, "espada", u) if how == "apara" else target_rank(c, de, None, None)
    parry_with = None
    if how == "apara" and not drank:  # apara pela disciplina do traço (rules/combat.json#defense.parry_with)
        ptid, pdisc = _trait_mechanic(u, de, "parry_with")
        drank = R.discipline_rank(u, de, pdisc) if ptid else None
        parry_with = f"apara com {pdisc}={drank} (traço {ptid}; rules/combat.json#defense.parry_with)" if drank else None
    if how == "apara" and not drank:
        raise EngineError("PARRY_NO_SWORD", f"{defender} não tem rank de espada: não apara (a reação dele é --esquiva; rules/combat.json#defense)")
    if spell_rank is not None:
        if not any(R.technique_mechanics(u, t).get("parries_spells") for t in R.techniques(de)):
            raise EngineError("PARRY_SPELL", f"{defender}: feitiço só se apara com técnica parries_spells (Quebra de Feitiço); "
                                             f"ninguém esquiva feitiço por esta regra (rules/combat.json#defense.spells)")
        if u.rank_index(spell_rank) > u.rank_index(drank):
            return {"defended": False, "record": None,
                    "lines": [f"🛡️ feitiço {spell_rank} acima da espada {drank} de {defender}: não se apara (Quebra de Feitiço, SM §20)"]}
    if natural == 20:
        return {"defended": False, "record": None, "lines": [f"🛡️ 20 natural: golpe perfeito, {defender} não pode {verb} "
                                                              f"(rules/combat.json#defense.no_defense)"]}
    if defender == target and _feinted(c, turn, attacker, target):
        return {"defended": False, "record": None, "lines": [f"🎭 {target} comprou a finta de {attacker}: não pode {verb} este golpe "
                                                              f"(rules/checks.json#contests.finta)"]}
    if defender == target and _feint_backfired(c, turn, attacker, target):
        return {"defended": False, "record": None, "lines": [f"🎭 a finta de {target} saiu pela culatra: não pode {verb} o golpe de "
                                                              f"{attacker} (rules/checks.json#contests.finta.backfire)"]}
    if tmech.get("ignores_parry_below") and att_rank and drank and u.rank_index(drank) < u.rank_index(att_rank):
        return {"defended": False, "record": None, "lines": [f"⚡ golpe mais rápido que a reação: {defender} ({drank}) abaixo de "
                                                              f"{att_rank} não pode {verb} (Golpe da Luz, SM §20)"]}
    dschool, dmech = _school(u, de)
    aschool, amech = _school(u, att)
    mode, prov, all_reactions = "normal", [parry_with] if parry_with else [], defesa_total
    if how == "apara" and dmech.get("parry_advantage"):
        if amech.get("denies_parry_advantage"):
            prov.append(f"escola {aschool} de {attacker}: mais rápido que a reação, sem a vantagem de {dschool} (SM §20)")
        else:
            mode = _with_adv(mode)
            prov.append(f"escola {dschool}: aparar com vantagem (SM §19)")
    if tecnica_alvo:
        line, smech = _style(u, de, defender, tecnica_alvo)
        mode = _with_adv(mode, smech)
        prov.append(line)
        all_reactions = all_reactions or bool(smech.get("all_reactions"))
    if defesa_total:
        mode = _with_adv(mode)
        prov.append("defesa total: gastou a ação principal em se defender (rules/combat.json#defense.total_defense)")
    scale = R.scale_resolution(u, drank, att_rank)
    if scale == "auto_success":
        return {"defended": True, "record": None, "lines": [f"🛡️ {defender} ({drank}) 2+ ranks acima de {att_rank}: "
                                                             f"{'aparado' if how == 'apara' else 'esquivado'} sem dado (SM §34)"]}
    if scale != "normal" and u.rules("ranks")["scale_resolution"].get("reaction_scale") is False:
        prov.append(f"escala {drank} vs {att_rank} só no golpe, não na reação (rules/ranks.json#scale_resolution.reaction_scale)")
        scale = "normal"
    mode = _with_adv(mode) if scale == "advantage" else _with_dis(mode) if scale == "disadvantage" else mode
    if scale != "normal":
        prov.append(f"escala: {drank} vs {att_rank} → {scale} (rules/ranks.json#scale_resolution)")
    if _distracted(c, turn, defender, de):
        mode = _with_dis(mode)
        prov.append(f"{defender} distraído: desvantagem na reação (rules/combat.json#conditions.distraido)")
    if how == "apara":
        attr = max((u.attribute("FOR"), u.attribute("AGI")), key=lambda a: R.effective_attribute(u, de, a)[0])
        rb = R.attack_bonus(u, drank)
        rb = 0 if rb == "narrative" else int(rb)
    else:
        attr, rb = u.attribute("AGI"), 0
    value = R.effective_attribute(u, de, attr)[0]
    dmod = R.modifier(u, value) + rb
    prov.insert(0, f"{attr} {value} → {R.modifier(u, value):+d}" + (f" · espada {drank} → {rb:+d}" if rb else "") + f" (ficha {defender})")
    rec = _engine_roll(c, f"1d20{dmod:+d}", f"{verb} golpe de {attacker}", turn, defender, rng, mode)
    rec.pop("_natural")
    from .troops import round_rolls

    rec.update({"round": round_rolls(c, turn)[0], "reaction": not all_reactions})
    margin = rec["total"] - hit_total
    defended = margin >= 0
    rec.update({"defense": how, "vs_total": hit_total, "margin": margin, "defended": defended, "provenance": " · ".join(prov)})
    done = ("aparado" if how == "apara" else "esquivado") if defended else "passa"
    lines = [f"🛡️ {defender} {'apara' if how == 'apara' else 'esquiva'}: {rec['formula']}{MODE_PT.get(mode, '')} = "
             f"[{', '.join(map(str, rec['dice']))}] = {rec['total']} vs golpe {hit_total} → {done} (margem {margin:+d})",
             "⚙️ " + rec["provenance"]]
    if not all_reactions:
        lines.append(f"⏳ reação de {defender} gasta nesta rodada (rules/combat.json#defense.reaction)")
    counter = dmech.get("counter_on_parry")
    if how == "apara" and defended and isinstance(counter, dict) and margin >= int(counter.get("margin", 0)):
        lines.append(f"↩️ contra-ataque: folga {margin} ≥ {counter['margin']} ({dschool}, SM §19): {defender} golpeia {attacker} agora, "
                     f"fora do turno — engine attack --attacker {defender} --target {attacker}")
    return {"defended": defended, "lines": lines, "record": rec}


def _effective_attr(u, ch: dict, attr: str) -> tuple[int, int]:
    """(valor da ficha, bônus efetivo) — Touki em FOR/AGI/VIT e traços com mecânica (rules.effective_attribute)."""
    attr = u.attribute(attr)
    base = int(ch["stats"]["attributes"][attr])
    value, _ = R.effective_attribute(u, ch, attr)
    return base, value - base


def run_initiative(c: Campaign, actors: list[str], *, turn: str | None = None, rng: Callable[[int], int] | None = None) -> dict:
    """d20 + mod(AGI, com Touki) + bônus de escola (rules/combat.json#initiative, swordsmanship.json#schools)."""
    u = c.universe
    results, lines = [], []
    missing = [a for a in actors if _who(c, a, turn) is None]
    if missing:  # valida tudo antes de rolar: comando que falha não deixa dado pela metade no turno
        raise EngineError("REF", f"ator inexistente: {', '.join(missing)}")
    if turn:  # a iniciativa repetida no turno recusa antes do dado (klein T000145: o turno inteiro descartado pelo ROLL_DUPLICATE)
        from .apply import turn_rel

        done = [a for a in actors if any(r.get("initiative") and r.get("actor") == a
                                         for r in c.load(turn_rel(c, turn), {}).get("rolls", []) or [])]
        if done:
            raise EngineError("ROLL_DUPLICATE", f"iniciativa de {', '.join(done)} já rolada neste turno: vale a que está lá; rode "
                                                f"--actors só com quem falta")
    for actor in actors:
        ch = _who(c, actor, turn)
        base, touki = _effective_attr(u, ch, "AGI")
        mod = R.modifier(u, base + touki)
        school, mech = _school(u, ch)
        sbonus = int(mech.get("initiative", 0))
        prov = [f"{u.attribute('AGI')} {base}{f' {touki:+d} efetivo' if touki else ''} → mod {mod:+d} (ficha {actor})"]
        if sbonus:
            prov.append(f"escola {school} {sbonus:+d} (rules/swordsmanship.json#schools)")
        for t in R.techniques(ch):
            tb = int(R.technique_mechanics(u, t).get("initiative", 0) or 0)
            if tb:
                sbonus += tb
                prov.append(f"técnica {t.get('name')} {tb:+d} (rules/swordsmanship.json#technique_mechanics)")
        rec = _engine_roll(c, f"1d20{mod + sbonus:+d}", "iniciativa", turn, actor, rng)
        rec.pop("_natural")
        rec.update({"initiative": True, "provenance": " · ".join(prov)})
        if turn:
            attach_roll(c, turn, rec)
        results.append(rec)
        lines.append(f"🎲 iniciativa {actor}: {rec['formula']} = [{rec['dice'][0]}]{rec['modifier']:+d} = {rec['total']}  ⚙️ {rec['provenance']}")
    order = [r["actor"] for r in sorted(results, key=lambda r: (-r["total"], -r["modifier"]))]
    lines.append("➡️ ordem: " + " → ".join(order))
    for actor in order:  # o que cada um tem na mão, para o Estilo não sumir da luta (achado do Dev: 4 ataques do Klein, 0 com Estilo)
        lines.append(f"🎴 {actor}: {_kit(c.universe, _who(c, actor, turn))}")
    pc, sides = c.meta.get("player_character"), encounter_sides(c, turn)
    if pc in actors and sides.get(pc):  # a escala que não deixa o PC vencer sem dado (recado nº 3 do Designer; SM §34)
        mine = target_rank(c, _who(c, pc, turn), None, None)
        even = []
        for foe in [a for a in actors if sides.get(a) and sides[a] != sides[pc]]:
            theirs = target_rank(c, _who(c, foe, turn), None, None)
            if R.attack_scale(u, mine, theirs) in ("normal", "disadvantage", "auto_failure"):
                even.append(f"{foe} ({theirs or '—'})")
        if even:
            lines.append(f"☠️ luta pela escala plena: {pc} ({mine or '—'}) vs {', '.join(even)}; morte possível, diga ao jogador no "
                         f"OOC antes da decisão")
        win = ((u.optional_rules("system") or {}).get("windows") or {}).get("enemy_name")  # só o SL (DEV-20261208-SL-54)
        for foe in [a for a in actors if win and sides.get(a) and sides[a] != sides[pc]]:
            theirs = target_rank(c, _who(c, foe, turn), None, None)
            gap = u.rank_index(theirs) - u.rank_index(mine) if theirs and mine else 0
            color = [x for x in win["colors"] if gap >= x[0]][-1] if gap > 0 else win["colors"][0]
            lines.append(f"🪟 [{(_who(c, foe, turn).get('profile') or {}).get('name') or foe}] {color[1]} ({color[2]}; {theirs or '—'} "
                         f"diante de {mine or '—'}): o Sistema mostra a {pc} o nome da ficha; grave o saber (know {pc} … --source "
                         f"sistema) (rules/system.json#windows.enemy_name)")
    return {"line": "\n".join(lines), "order": order, "rolls": results}


def _kit(u, ch: dict) -> str:
    """Reação e Estilos da ficha (rules/combat.json#defense; swordsmanship.json#technique_mechanics)."""
    srank = actor_rank(ch, "espada", u)
    kit = [f"reação: {'--apara (espada ' + srank + ') ou ' if srank else ''}--esquiva"]
    for t in R.techniques(ch):
        adv = R.technique_mechanics(u, t).get("advantage")
        if isinstance(adv, dict):
            kit.append(f"Estilo {t['name']} (quando {adv.get('when')})")
    return " · ".join(kit)


LIGHT_WEAPONS = ("adaga", "arco", "espada_curta")
RANGED_WEAPONS = ("arco",)
WEAPON_META = ("source", "note", "plus", "improvised_note")
BLUNT_WEAPONS = ("desarmado", "cajado", "improvisada")  # batem sem cortar: não letal sem desvantagem (combat.json#nonlethal)


def _double_dice(expr: str) -> str:
    """Crítico: dados em dobro, modificador não (combat.json#critical)."""
    return re.sub(r"(\d+)d(\d+)", lambda m: f"{2 * int(m.group(1))}d{m.group(2)}", expr)


def _trait_mechanic(u, ch: dict, key: str) -> tuple[str | None, object]:
    """Primeiro traço da ficha que declara ``mechanics.<key>``. Opt-in da ficha: nenhum traço do catálogo liga isso sozinho."""
    for t in (ch.get("abilities") or {}).get("traits", []) or []:
        if isinstance(t, dict) and R.trait_mechanics(u, t).get(key):
            return t.get("id"), R.trait_mechanics(u, t)[key]
    return None, None


def _pool_now(c: Campaign, turn: str | None, cid: str, ch: dict, path: str) -> int:
    """Valor da ficha com o que o turno proposto já gravou nele, em ordem: o ``set`` troca, o ``inc`` soma (só o inc contava, e a
    conversão da legião, que grava o PV por set, sumia do dispensar seguinte; ensaio da leva 282)."""
    cur = ch
    for k in path.split("."):
        cur = cur[k]
    if not turn:
        return int(cur)
    from .apply import turn_rel

    file = f"entities/characters/{cid}.json"
    val = int(cur)
    for o in c.load(turn_rel(c, turn), {}).get("state_changes", []) or []:
        if o.get("file") == file and o.get("path") == path:
            val = int(o.get("value", 0)) if o.get("op") == "set" else val + int(o.get("value", 0)) if o.get("op") == "inc" else val
    return val


def _stage_inc(c: Campaign, turn: str, cid: str, path: str, value: int, reason: str) -> None:
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":  # o custo ia para o registro aplicado antes do attach_roll recusar
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa custo a turno proposto ({turn})")
    data.setdefault("state_changes", []).append({"by": "rules", "op": "inc", "file": f"entities/characters/{cid}.json",
                                                 "path": path, "value": value, "reason": reason})
    c.write_now(rel, data)


def _heritage_cost(c: Campaign, ch: dict, discipline: str, rank: str) -> tuple[int, str]:
    """Custo do rank (ranks.json#mana_cost) × redutor da Herança quando a disciplina é de um poder herdado."""
    base = R.mana_cost(c.universe, rank)
    mult, src = heritage_cost_multiplier(c, ch) if heritage_power(ch, discipline) else (1.0, None)
    cost = max(1, math.ceil(base * mult))
    return cost, f"mana {base} (rules/ranks.json#mana_cost[{rank}])" + (f" × {mult} ({src})" if mult < 1 else "") + f" = {cost}"


def _weapon_damage(u, combat: dict, weapon: str, mod: int, sdmg: int, rank: str | None, art: str, school, mech: dict,
                   improvised: bool, discipline: str | None) -> tuple[list, int, bool, list[str]]:
    """O dano da arma: dados, fixo (desarmado), narrativo, e a procedência. O attack rola; o ☠️ lê o máximo sem dado."""
    prov: list[str] = []
    fixed, narrative = 0, False
    die = combat["weapon_damage"][weapon]
    mod = mod if combat.get("attribute_in_damage", True) else 0  # o Naruto não soma o atributo cru (a escada do rank é o dano)
    flat = mod + sdmg
    # escola corpo a corpo (Deus-Norte: qualquer arma) trata o corpo como arma: o desarmado ganha o extra do rank
    body = "d" not in die and (bool(mech.get("unarmed_as_weapon")) or bool(discipline) or bool(combat.get("body_as_weapon")))
    extra = combat["sword_rank_extra_damage"].get(rank) if rank and ("d" in die or body) and not improvised else None
    if "d" in die:
        dmg_parts = [(f"{die}{flat:+d}" if flat else die, f"dano {weapon}")]
    elif extra and extra not in ("0", "narrative"):
        via = "Herança" if discipline else f"escola {school}"
        dmg_parts, extra = [(f"{extra}{int(die) + flat:+d}" if int(die) + flat else extra, f"dano {weapon} + extra {art} {rank} ({via})")], None
    else:
        dmg_parts = []
        fixed = max(0, int(die) + flat)  # dano fixo, sem dado (desarmado)
    if extra == "narrative":
        narrative = True
        prov.append(f"{art}={rank}: dano narrativo (rules/combat.json#sword_rank_extra_damage)")
    elif extra and extra != "0":
        dmg_parts.append((extra, f"extra {art} {rank}"))
    prov.append(f"dano {die} + mod {mod:+d}" + (f" + escola {school} {sdmg:+d}" if sdmg else "")
                + (f" + {extra} ({rank})" if extra and extra not in ("0", "narrative") else "")
                + (f" + extra {rank} (corpo como arma)" if body and dmg_parts else "") + " (rules/combat.json)")
    frac = float(mech.get("damage_dice_fraction", 0) or 0)
    groups = [(int(n), int(z)) for e, _ in dmg_parts for n, z in re.findall(r"(\d+)d(\d+)", e)]
    if frac and groups and int(sum(n for n, _ in groups) * frac):  # +dano que escala com o rank (estilo_bench D3c+25%)
        k = int(sum(n for n, _ in groups) * frac)
        dmg_parts.append((f"{k}d{max(groups)[1]}", f"escola {school}: +{frac:g} dos dados"))
        prov.append(f"escola {school}: +{k}d{max(groups)[1]} ({frac:g} dos dados do golpe; rules/swordsmanship.json#schools)")
    return dmg_parts, fixed, narrative, prov


def _item_extra(u, ch: dict, weapon: str) -> tuple[str, str] | None:
    """O dado extra do rank do item do Sistema empunhado (rules/system.json#equipment.weapon): a do equipado desse tipo, senão
    a melhor que carrega; a tabela é a mesma do rank da arte (rules/combat.json#sword_rank_extra_damage)."""
    if not (u.optional_rules("system").get("equipment") or {}).get("weapon"):
        return None
    table = u.rules("combat")["sword_rank_extra_damage"]
    inv = ch.get("inventory") or {}
    worn = set((inv.get("equipped") or {}).values())
    items = [i for i in inv.get("carried", []) or [] if isinstance(i, dict) and i.get("weapon") == weapon and i.get("rank") in table]
    pick = max(items, key=lambda i: (i.get("id") in worn, u.rank_index(i["rank"])), default=None)
    extra = table.get(pick["rank"]) if pick else None
    if not extra or extra in ("0", "narrative"):
        return None
    return extra, f"{pick.get('name') or pick.get('id')} (item {pick['rank']})"


def max_blow(c: Campaign, ch: dict) -> tuple[int, str] | None:
    """O maior dano de um golpe comum de ``ch``, sem crítico: monstro pela tabela, os outros pela melhor arma que carregam ou
    desarmados (rules/combat.json). None = dano narrativo, a escala decide.
    shortcut: sem arma conjurada por traço nem golpe da Herança; se o ☠️ falhar com eles, somar aqui."""
    u, combat = c.universe, c.universe.rules("combat")
    top = lambda expr: dice_mod.roll(expr, rng=lambda sides: sides)["total"]  # noqa: E731 — cada dado no máximo, sem log
    monster = ch.get("monster")
    if monster:
        return top(monster.get("damage", combat["monster_by_rank"][monster["guild_rank"]]["damage"])), "dano do monstro"
    carried = {i.get("weapon") for i in (ch.get("inventory") or {}).get("carried", []) or [] if isinstance(i, dict)}
    best = None
    for weapon in sorted(carried & set(combat["weapon_damage"]) - set(WEAPON_META) | {"desarmado"}):
        base, touki = _effective_attr(u, ch, u.attribute("AGI" if weapon in LIGHT_WEAPONS else "FOR"))
        school, mech = _school(u, ch)
        parts, fixed, narrative, _ = _weapon_damage(u, combat, weapon, R.modifier(u, base + touki), int(mech.get("damage", 0)),
                                                    actor_rank(ch, "espada", u), "espada", school, mech,
                                                    weapon == "improvisada" and not mech.get("improvised_keeps_rank"), None)
        if narrative:
            return None
        parts += [x for x in [_item_extra(u, ch, weapon)] if x and weapon != "improvisada"]
        total = fixed + sum(max(0, top(e)) for e, _ in parts)
        best = max(best or (total, weapon), (total, weapon))
    return best


def encounter_sides(c: Campaign, turn: str | None = None) -> dict[str, str]:
    """Lado de cada participante: o encounter.json, ou o que o turno proposto cria (o combat.start abre e rola junto)."""
    enc = c.load("world/encounter.json", {}) or {}
    if turn:
        from .apply import turn_rel

        for o in c.load(turn_rel(c, turn), {}).get("state_changes", []) or []:
            if o.get("file") == "world/encounter.json" and isinstance(o.get("value"), dict) and o["value"].get("participants"):
                enc = o["value"]
            elif o.get("file") == "world/encounter.json" and o.get("path") == "participants" and isinstance(o.get("value"), list):
                enc = {"participants": o["value"]}  # o lote que troca os participantes (reforço) também diz os lados
            elif o.get("file") == "world/encounter.json" and o.get("op") == "append" and o.get("path") == "participants"                     and isinstance(o.get("value"), dict):  # o reforço que chega um a um (klein T000068: 11 goblins por append)
                enc = {**enc, "participants": [*(enc.get("participants") or []), o["value"]]}
    return {p.get("id"): p.get("side") for p in enc.get("participants") or [] if isinstance(p, dict) and p.get("id")}


def _death_line(c: Campaign, turn: str | None, attacker: str, target: str, before: int, after: int) -> str | None:
    """☠️ quando o PV do PC ou de alguém do lado dele cruza o maior golpe de um inimigo que ainda age (recado nº 3 do Designer,
    decisão do autor, 2026-10-31: quem avisa que há chance de morte é o Mestre). Uma vez por cruzamento."""
    pc = c.meta.get("player_character")
    sides = encounter_sides(c, turn)
    if troops.is_troop(_who(c, target, turn)):  # a tropa perde cabeças, não morre de uma vez
        return None
    if not after or (target != pc and not (sides.get(target) and sides.get(target) == sides.get(pc))):
        return None
    foes = [w for w, s in sides.items() if s != sides.get(target)] if sides.get(target) else [attacker]
    blows = []
    for foe in foes:
        ch = _who(c, foe, turn)
        if ch and ch.get("status", "alive") == "alive" and int(((ch.get("stats") or {}).get("hp") or {}).get("current", 1)) > 0:
            blow = max_blow(c, ch)
            if blow:
                blows.append((blow[0], foe, blow[1]))
    if not blows:
        return None
    y, foe, how = max(blows)
    if not after <= y < before:
        return None
    return f"☠️ {target}: PV {after}; o golpe de {foe} chega a {y} (dano máx., {how}); diga ao jogador no OOC antes da decisão"


def run_attack(c: Campaign, attacker: str, target: str, *, weapon: str | None = None, attr: str | None = None,
               mode: str = "normal", turn: str | None = None, rng: Callable[[int], int] | None = None,
               nonlethal: bool = False, discipline: str | None = None, tecnica: str | None = None, apara: bool = False,
               esquiva: bool = False, tecnica_alvo: str | None = None, protetor: str | None = None, defesa_total: bool = False,
               oportunidade: bool = False, sem_ferir: str | None = None, cupula: str | None = None, cabecas: int | None = None,
               porte: str | None = None, opening: str | None = None) -> dict:
    """Ataque físico ou de monstro: acerto vs CA pela ficha e dano pelas tabelas (SM §34; rules/combat.json).

    Defesa ativa (rules/combat.json#defense): ``apara`` (rank de espada) ou ``esquiva`` (AGI) depois do acerto, com o Estilo de
    quem defende (``tecnica_alvo``), ``defesa_total`` e ``protetor`` (aliado que apara pelo alvo). ``oportunidade``: o golpe é a
    reação de quem tem o alvo saindo do corpo a corpo (rules/combat.json#engagement).

    Com ``--turn``, anexa as rolagens e a operação de PV com ``reason: roll:<ids>`` (para em 0).
    ``nonlethal``: PV 0 deixa o alvo 'estabilizado' (inconsciente), não 'morrendo'; lâmina ataca com desvantagem.
    ``discipline``: golpe carregado por técnica herdada (traço com ``heritage_strike``): rank e custo da disciplina.
    Alvo com traço ``always_on_barrier`` barra o golpe que pousa, depois do acerto e da reação (rules/origins.json#heritage.body_and_barrier).
    ``cupula``: o portador de ``barrier_over_others`` cobre o alvo com a barreira dele (body_and_barrier.always_on_barrier.over_others)."""
    u = c.universe
    att, tgt = _who(c, attacker, turn), _who(c, target, turn)
    if att is None or tgt is None:
        raise EngineError("REF", f"ator ou alvo inexistente: {attacker} → {target}")
    _refuse_stunned(c, turn, attacker, att)
    _check_reach(c, turn, attacker, att, target, tgt, weapon)
    if troops.is_troop(att):  # a massa num d20 por cabeça (rules/combat.json#troops.attack)
        bad = [f for f, v in (("weapon", weapon), ("attr", attr), ("discipline", discipline), ("tecnica", tecnica), ("protetor", protetor),
                              ("oportunidade", oportunidade), ("sem-ferir", sem_ferir), ("cupula", cupula), ("nonlethal", nonlethal)) if v]
        if bad:
            raise EngineError("BAD_ARGS", "a tropa golpeia pela tabela do rank, sem " + ", ".join("--" + b for b in bad))
        return troops.attack(c, attacker, att, target, tgt, turn=turn, rng=rng, heads_n=cabecas, porte=porte, apara=apara,
                             esquiva=esquiva, tecnica_alvo=tecnica_alvo, defesa_total=defesa_total, mode=mode)
    if cabecas is not None or porte:
        raise EngineError("BAD_ARGS", f"--cabecas e --porte são da tropa (ficha com troop); {attacker} golpeia sozinho")
    _refuse_minion_defense(c, turn, attacker, att, target, tgt, apara or esquiva)
    dome = _dome(c, cupula, target, tgt, turn)
    combat = u.rules("combat")
    ac = int(tgt["stats"]["ac"])
    monster = att.get("monster")
    prov: list[str] = []
    prov += [mask_note(x) for x in (att, tgt) if x.get("_mask")]  # rules/checks.json#mask
    tmech: dict = {}
    if apara and esquiva:
        raise EngineError("BAD_ARGS", "uma reação por golpe: --apara ou --esquiva (rules/combat.json#defense)")
    if (tecnica_alvo or defesa_total or protetor) and not (apara or esquiva):
        raise EngineError("BAD_ARGS", "--tecnica-alvo, --defesa-total e --protetor valem na defesa: com --apara ou --esquiva")
    if protetor and not apara:
        raise EngineError("BAD_ARGS", "o protetor apara pelo aliado (--apara); tomar o golpe no lugar dele é --target <protetor>")
    defender, de = target, tgt
    if protetor:
        de = _who(c, protetor, turn)
        if de is None:
            raise EngineError("REF", f"protetor inexistente: {protetor}")
        if de.get("location") != tgt.get("location"):
            raise EngineError("PROTECTOR_FAR", f"{protetor} ({de.get('location')}) não está no local de {target} ({tgt.get('location')}): "
                                               f"só apara por quem está ao alcance (rules/combat.json#defense.protector)")
        defender = protetor
    if tecnica_alvo:  # técnica inválida de quem defende recusa antes de qualquer dado
        _style(u, de, defender, tecnica_alvo)
    if apara or esquiva:
        refuse_spent_reaction(c, turn, defender, de, tecnica_alvo, defesa_total)
    if tecnica:  # antes de qualquer custo: técnica inválida não deixa mana gasta no turno
        line, tmech = _style(u, att, attacker, tecnica)
        prov.append(line)
        mode = _with_adv(mode, tmech)
    form_t, form = R.form_of(u, tgt)
    if form_t and int(form.get("ac") or 0) and not festival.sleep_of(tgt):  # as escamas valem só na forma (rules/combat.json#outside_powers.form)
        ac += int(form["ac"])
        prov.append(f"{form_t.get('name')}: {target} na {form.get('name') or 'forma'}, CA {int(form['ac']):+d} "
                    f"(rules/combat.json#outside_powers.form)")
    if tmech.get("ignores_school_ac"):
        tschool, tsm = _school(u, tgt)
        cut = max(0, int(tsm.get("ac", 0)))
        if cut:
            ac -= cut
            prov.append(f"ignora a CA da escola {tschool} de {target}: −{cut} (Xeque Sujo, SM §20)")
    opening_note = None
    if opening is not None:  # a abertura: o alvo que não sabe do truque defende sem o domínio nem a escola (checks.json#opening)
        from .checks import opening_unknown

        opening_note = opening_unknown(c, turn, target, opening)
        from .checks import opening_ac_cut

        cut, cut_note = opening_ac_cut(c, tgt)
        ac -= cut
        prov.append(f"{opening_note}: {cut_note} de {target}")
    _check_engagement(c, attacker, target, weapon, oportunidade, turn)
    if oportunidade:
        if (rnd := _reaction_spent(c, turn, attacker)) is not None:
            raise EngineError("REACTION_SPENT", f"{attacker} já gastou a reação na rodada {rnd}: sem ataque de oportunidade "
                                                f"(rules/combat.json#defense.reaction)")
        prov.append(f"ataque de oportunidade: {target} sai do corpo a corpo; reação de {attacker} gasta (rules/combat.json#engagement)")
    fixed = 0
    narrative = False
    if monster:
        rank = R.guild_rank_as_rank(u, monster["guild_rank"])
        table = combat["monster_by_rank"][monster["guild_rank"]]
        hit_mod = int(monster.get("attack", table["attack"]))
        dmg_parts = [(monster.get("damage", table["damage"]), "dano do monstro")]
        prov.append(f"monstro {monster['guild_rank']}: ataque {hit_mod:+d}, dano {dmg_parts[0][0]} (rules/combat.json#monster_by_rank)")
        _forge_extra(combat, tecnica, tmech, dmg_parts, prov)  # o golpe do dom (rules/system.json#shadows.gifts)
    else:
        if not weapon or weapon not in combat["weapon_damage"] or weapon in WEAPON_META:
            raise EngineError("BAD_WEAPON", f"--weapon ∈ {[k for k in combat['weapon_damage'] if k not in WEAPON_META]}")
        conjured = next((t.get("id") for t in (att.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)
                         and weapon in (lambda w: w if isinstance(w, list) else [w])(R.trait_mechanics(u, t).get("conjured_weapon"))), None)
        carried = any(isinstance(i, dict) and i.get("weapon") == weapon for i in (att.get("inventory") or {}).get("carried", []) or [])
        if weapon not in ("desarmado", "improvisada") and not conjured and not carried:
            raise EngineError("WEAPON_NOT_CARRIED", f"{attacker} não tem {weapon}: item com \"weapon\": \"{weapon}\" no inventário ou traço "
                                                    f"com mechanics.conjured_weapon (rules/combat.json#weapon_carried)")
        if conjured and not carried:
            prov.append(f"{weapon} conjurada pelo traço {conjured}: não é desarmada, some sem mana (rules/combat.json#weapon_carried)")
        attr = u.attribute(attr or ("AGI" if weapon in LIGHT_WEAPONS else "FOR"))
        base, touki = _effective_attr(u, att, attr)
        mod = R.modifier(u, base + touki)
        rank = actor_rank(att, "espada", u)
        art = "espada"
        if discipline:
            tid_, allowed = _trait_mechanic(u, att, "heritage_strike")
            power = heritage_power(att, discipline)
            drank = R.discipline_rank(u, att, discipline)
            if discipline not in (allowed or []) or not power or not drank:
                raise EngineError("HERITAGE_STRIKE", f"{attacker}: golpe carregado por '{discipline}' exige traço com "
                                                     f"mechanics.heritage_strike contendo a disciplina, técnica herdada nela e rank na ficha "
                                                     f"(rules/origins.json#heritage.body_and_barrier)")
            rank, art = drank, discipline
            cost, cost_note = _heritage_cost(c, att, discipline, rank)
            mana_now = _pool_now(c, turn, attacker, att, "stats.mana.current")
            if mana_now < cost:
                raise EngineError("NO_MANA", f"{attacker}: {cost_note} > mana {mana_now}")
            prov.append(f"golpe carregado por {power.get('name')} ({discipline}={rank}, traço {tid_}): {cost_note}")
            if turn:
                _stage_inc(c, turn, attacker, "stats.mana.current", -cost, f"heranca:{discipline}")
        rbonus = R.attack_bonus(u, rank) if rank else 0
        rbonus = 0 if rbonus == "narrative" else int(rbonus)
        school, mech = _school(u, att)
        improvised = weapon == "improvisada" and not discipline and not mech.get("improvised_keeps_rank")
        if improvised and rank:  # sem a proficiência do rank (5e); o Deus-Norte não perde (SM §19)
            rbonus = 0
            prov.append(f"arma improvisada: sem o bônus nem o extra de espada {rank} (rules/combat.json#weapon_damage.improvised_note)")
        sdmg = int(mech.get("damage", 0))
        hit_mod = mod + rbonus
        prov.append(f"{attr} {base}{f' {touki:+d} efetivo' if touki else ''} → mod {mod:+d} (ficha {attacker})")
        if rank:
            prov.append(f"{art}={rank} → {rbonus:+d} (rules/ranks.json#attack_bonus)")
        per, by = R.mechanic_total(u, att, "bonus_per_10pct_hp_lost")
        hp_max = int(((att.get("stats") or {}).get("hp") or {}).get("max") or 0)
        if per and hp_max:  # Quem Superou a Adversidade: quanto menos PV, mais forte (rules/system.json#titles)
            lost = hp_max - _pool_now(c, turn, attacker, att, "stats.hp.current")
            k = per * max(0, lost) * 10 // hp_max
            if k:
                hit_mod += k
                sdmg += k
                prov.append(f"{', '.join(by)}: {lost}/{hp_max} de PV perdido → +{k} no acerto e no dano (mechanics.bonus_per_10pct_hp_lost)")
        for pname, pm in R.powers(u, att):
            of = pm.get("damage_mod_of")
            if of and weapon in (pm.get("weapons") or [weapon]):
                k = R.modifier(u, R.effective_attribute(u, att, u.attribute(of))[0])
                if k:
                    sdmg += k
                    prov.append(f"{pname}: + mod {of} {k:+d} no dano (mechanics.damage_mod_of)")
        dmg_parts, fixed, narrative, more = _weapon_damage(u, combat, weapon, mod, sdmg, rank, art, school, mech, improvised,
                                                           discipline)
        prov += more
        near = (combat["sword_rank_extra_damage"].get("near_rank") or {}).get(rank) if narrative else None
        if near and R.attack_scale(u, rank, floor_rank(c, tgt, target_rank(c, tgt, "espada", None))) != "auto_success":
            # o rank de topo a menos de 2 ranks do alvo tem dado; o narrativo é só a 2+ (rules/ranks.json#scale_resolution)
            narrative = False
            dmg_parts.append((near, f"extra {art} {rank} a menos de 2 ranks"))
            prov[:] = [x for x in prov if "dano narrativo" not in x]
            prov.append(f"{art}={rank} a menos de 2 ranks do alvo: +{near} (rules/combat.json#sword_rank_extra_damage.near_rank)")
        ix = None if narrative or improvised or discipline else _item_extra(u, att, weapon)
        if ix:
            dmg_parts.append(ix)
            prov.append(f"{ix[1]}: +{ix[0]} do rank do item (rules/system.json#equipment.weapon)")
        if not (narrative or improvised):
            _forge_extra(combat, tecnica, tmech, dmg_parts, prov)
        if nonlethal and weapon not in BLUNT_WEAPONS:
            mode = _with_dis(mode)
            prov.append(f"não letal com {weapon}: desvantagem (de chapa; rules/combat.json#nonlethal)")
    gtrait, steps = outside.growth(c, turn, attacker, att)
    if steps:  # o dano levado no encontro vira tamanho e força (rules/combat.json#outside_powers.grows_when_hurt)
        gcfg = outside.rules(u).get("grows_when_hurt") or {}
        plus = steps * int(gcfg.get("attack_per_step", 1))
        hit_mod += plus
        groups = [(int(n), int(z)) for e, _ in dmg_parts for n, z in re.findall(r"(\d+)d(\d+)", e)]
        k = int(sum(n for n, _ in groups) * float(gcfg.get("dice_fraction_per_step", 0.25)) * steps) if groups else 0
        if k:
            dmg_parts.append((f"{k}d{max(groups)[1]}", f"{gtrait.get('name')}: {steps} degrau(s)"))
        prov.append(f"{gtrait.get('name')}: {steps} degrau(s) pelo dano levado no encontro → acerto +{plus}"
                    + (f", +{k}d{max(groups)[1]} de dano" if k else "") + " (rules/combat.json#outside_powers.grows_when_hurt)")
    base_parts = list(dmg_parts)  # o golpe sem a folga: o contato de quem golpeia a lâmina (Hoffnung)
    trank = floor_rank(c, tgt, target_rank(c, tgt, "espada", None))
    bid, bdisc, brank = _barrier_of(u, target, tgt, prov)
    scale = R.attack_scale(u, rank, trank)
    if opening is not None:
        from .checks import _favor_only

        scale = _favor_only(scale)
    from .checks import pc_always_rolls

    gap = scale == "auto_failure"  # 3+ abaixo: o PC rola, mas o acerto não fere (rules/checks.json#scale_vs_pc, combat.json#gap_ceiling)
    scale, vs_pc = pc_always_rolls(c, attacker, target, scale)
    prov.append(f"CA {ac} de {target} (ficha) · escala: {rank or '—'} vs {trank or '—'} → {scale}" + (f" ({vs_pc})" if vs_pc else ""))
    if scale == "auto_failure":  # 3+ ranks abaixo: sem dado (ranks.json#scale_resolution; decisão do autor, 2026-10-19)
        return {"line": f"🗡️ {attacker} → {target}: o golpe não chega, sem dado ({SCALE_PT[scale]})\n⚙️ " + " · ".join(prov),
                "degree": "auto_failure", "damage": 0, "rolls": []}
    records = []
    floor = scale == "auto_success" and R.scale_rolls(u) is not None  # NSM §32 v3.3: o se é da escala, o quanto é do dado
    if scale == "auto_success" and not floor:
        hit = {"actor": attacker, "purpose": f"ataque em {target}", "dc": ac, "dc_basis": f"CA de {target} (ficha)", "formula": None,
               "dice": [], "kept": None, "modifier": hit_mod, "total": None, "margin": None, "degree": "auto_success", "source": "scale"}
        degree = "auto_success"
    else:
        if scale == "advantage":
            mode = _with_adv(mode)
        elif scale == "disadvantage":
            mode = _with_dis(mode)
        if _distracted(c, turn, attacker, att):
            mode = _with_dis(mode)
            prov.append(f"{attacker} distraído: desvantagem no ataque (rules/combat.json#conditions.distraido)")
        hit = _engine_roll(c, f"1d20{hit_mod:+d}", f"ataque em {target}", turn, attacker, rng, mode)
        natural = hit.pop("_natural")
        from .opt_in import crit_from  # a Sorte do PC alarga o crítico (rules/checks.json#critical_by_attribute; sem ela, 20)

        cf = crit_from(c, att if attacker == c.meta.get("player_character") else None)
        degree = "auto_success" if floor else R.degree(u, hit["total"], ac, natural, cf)  # acima não erra; o 1 é o mínimo
        if cf != 20:
            hit["crit_from"] = cf
        hit.update({"dc": ac, "dc_basis": f"CA de {target} (ficha)", "margin": hit["total"] - ac, "degree": degree})
        if floor:
            hit["scale_floor"] = True
            prov.append(f"a escala decide o se, o dado o quanto: o golpe 2+ acima não erra, e o dado abaixo da CA é o mínimo, "
                        f"raspando ({R.scale_rolls(u).get('source')}; rules/checks.json#scale_rolls)")
    hit.update({"attack": True, "provenance": " · ".join(prov)})
    if oportunidade:
        hit.update({"round": troops.round_rolls(c, turn)[0], "reaction": True})
    records.append(hit)
    if opening is not None:
        hit.update(opening=opening.strip(), target=target)
    lines = [f"🗡️ {attacker} → {target}: " + (f"{hit['formula']} = {hit['total']} vs CA {ac} → {DEGREE_PT[degree]}" if hit["formula"] else DEGREE_PT[degree]),
             "⚙️ " + hit["provenance"]]    # a folga mede a escala no golpe como no check; sem rolagem, a distância de ranks escolhe (rules/checks.json#margin_bands)
    mband = (R.margin_band(u, max(hit["margin"], 0)) if floor
             else R.gap_band(u, u.rank_index(rank) - u.rank_index(trank)) if degree == "auto_success"
             else R.margin_band(u, hit["margin"]) if hit["margin"] >= 0 else None)
    if mband:
        hit["band"] = mband["name"]
        lines.append(f"📐 {mband['name']}: {mband['means']}" + (f" · a sério: {(u.rules('ranks').get('impact_scale') or {}).get(rank, '')}"
                                                                if degree == "auto_success" else ""))
    if degree == "auto_success" and is_boss(tgt):  # achado dante_silbern T000150: chefe 2+ abaixo não cai num lance só
        lines.append(f"🔁 {BOSS_ROUNDS}")
    defended = False
    touch = None  # (quem toca, ficha, traço, portador): toda apara do portador e toda apara contra a lâmina dele
    if (apara or esquiva) and degree in ("success", "critical_success"):
        d = _defend(c, turn, rng, how="apara" if apara else "esquiva", attacker=attacker, att=att, att_rank=rank, tmech=tmech,
                    defender=defender, de=de, target=target, hit_total=hit["total"], natural=hit["kept"],
                    tecnica_alvo=tecnica_alvo, defesa_total=defesa_total)
        if d["record"]:
            records.append(d["record"])
        lines += d["lines"]
        defended = d["defended"]
        if apara and (d["record"] is not None or defended):
            touch = _hoffnung_touch(c, attacker, att, defender, de, weapon, sem_ferir, lines)
    elif (apara or esquiva) and degree == "auto_success":
        lines.append(f"🛡️ golpe {rank} 2+ ranks acima: {defender} não se defende, a escala decide (SM §34)")
    if defended:
        out = {"line": "\n".join(lines), "degree": degree, "defended": True, "damage": 0, "rolls": records}
        if turn:
            for rec in records:
                attach_roll(c, turn, rec)
        if touch:  # aparado: o contato é o golpe de quem tocou, rolado agora (rules/combat.json#outside_powers.wounds_on_touch)
            _hoffnung_wound(c, turn, rng, touch, base_parts if touch[0] == attacker else _own_blow(c, touch[1]), None, lines, out)
        out["line"] = "\n".join(lines)
        return out
    if degree in ("success", "critical_success", "auto_success") and _barriers_hold(c, turn, target, tgt, (bid, bdisc, brank), dome,
                                                                                   rank, lines):
        if turn:
            for rec in records:
                attach_roll(c, turn, rec)
        return {"line": "\n".join(lines), "degree": "blocked", "damage": 0, "blocked": True, "rolls": records}
    if gap and degree in ("success", "critical_success"):
        lines.append(f"🧱 acertou, e o muito mais fraco não fere quem está 3+ ranks acima: o acerto ganha posição, tempo ou o "
                     f"objetivo (o guizo, a janela, a fuga), sem PV (rules/checks.json#scale_vs_pc)")
        if turn:
            for rec in records:
                attach_roll(c, turn, rec)
        return {"line": "\n".join(lines), "degree": degree, "damage": 0, "gap": True, "rolls": records}
    damage = n_dmg = 0  # n_dmg: os últimos registros são os dados de dano, os únicos que o reason do PV cita
    santo = u.rank_index(u.rules("ranks").get("elite_from") or u.ranks[3])  # duelo de elite: o MT a partir de Santo
    elite = rank and trank and scale != "auto_success" and u.rank_index(rank) >= santo and u.rank_index(trank) >= santo \
        and not troops.is_troop(tgt)  # a massa não duela
    if elite:
        top = u.rules("ranks").get("elite_from") or u.ranks[3]  # o nome do rank é do universo (A+ no Naruto, Santo+ no MT)
        lines.append(f"⚔️ {top}+ contra {top}+: duelo de elite — fases leitura → abertura → escalada → decisão (rules/combat.json#elite_duel)")
    if narrative and degree in ("success", "critical_success", "auto_success"):
        impact = (u.rules("ranks").get("impact_scale") or {}).get(rank, "")
        lines.append(f"🌋 dano narrativo no rank {rank}: o golpe resolve na escala da ficha, sem número — {impact} "
                     f"(rules/ranks.json#impact_scale; o GM registra a consequência: queda, ferimento grave, morte ou fuga)")
        out = {"line": "\n".join(lines), "degree": degree, "damage": None, "narrative_event": True, "rolls": records}
        if turn:
            for rec in records:
                attach_roll(c, turn, rec)
        return out
    if degree in ("success", "critical_success", "auto_success"):
        # 20 natural ou faixa 'escala' dobram os dados; 'com sobra' soma metade; modificador nunca (rules/combat.json#critical)
        dmg_parts, extra, why = _band_dice(combat, degree, hit.get("band"), dmg_parts)
        if fixed and extra:
            fixed += math.ceil(int(combat["weapon_damage"][weapon]) * extra)
        damage += fixed
        if fixed:
            lines.append(f"🎲 dano fixo {weapon}: {fixed}{f' ({why}: base +{extra:g})' if extra else ''} (rules/combat.json#weapon_damage)")
        for expr, purpose in dmg_parts:
            rec = _engine_roll(c, expr, purpose, turn, attacker, rng)
            rec.pop("_natural")
            records.append(rec)
            n_dmg += 1
            damage += max(0, rec["total"])
            lines.append(f"🎲 {purpose}: {rec['formula']} = [{', '.join(map(str, rec['dice']))}]{rec['modifier']:+d} = {rec['total']}")
    out = {"line": "\n".join(lines), "degree": degree, "damage": damage, "rolls": records}
    source = f"{attacker}:{discipline or ('monstro' if monster else weapon)}"
    ids = _land(c, turn, attacker, target, tgt, damage, records, n_dmg, source, lines, out, nonlethal=nonlethal,
                fixed_reason=f"fixo:{weapon}")
    if touch:  # apara que não segurou: o contato é o golpe que passou (de quem golpeia) ou o golpe da arma de quem aparou
        given = (damage, ids) if touch[0] == attacker else None
        _hoffnung_wound(c, turn, rng, touch, base_parts if touch[0] == attacker else _own_blow(c, touch[1]), given, lines, out)
    out["line"] = "\n".join(lines)
    return out


def _barrier_of(u, target: str, tgt: dict, prov: list[str]) -> tuple[str | None, str | None, str | None]:
    """Barreira sempre ligada do alvo (opt-in da ficha): (traço, disciplina, rank), ou rank None se desligada agora."""
    bid, bdisc = _trait_mechanic(u, tgt, "always_on_barrier")
    brank = R.discipline_rank(u, tgt, bdisc) if bid else None
    held = {x.get("id") for x in tgt.get("conditions", []) or [] if isinstance(x, dict)}
    off = [(t.get("name"), sorted(held & set(R.trait_mechanics(u, t).get("barrier_off_when") or [])))
           for t in (tgt.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)]
    off = [(name, conds) for name, conds in off if conds]
    if brank and festival.sleep_of(tgt):  # na Iniciação nem as defesas valem (rules/combat.json#outside_powers.festival)
        off = [("o sono do Festival", ["dormindo"])]
    if brank and off:  # a maldição escolhida desliga a barreira numa situação definida (origins.json#…always_on_barrier.off_when)
        prov.append(f"barreira de {target} desligada: {off[0][0]} ({', '.join(off[0][1])}; mechanics.barrier_off_when)")
        brank = None
    return bid, bdisc, brank


def _dome(c: Campaign, owner: str | None, target: str, tgt: dict, turn: str | None) -> tuple[str, dict] | None:
    """O portador da cúpula (``--cupula``), conferido antes de qualquer dado: traço com ``always_on_barrier`` e
    ``barrier_over_others``, outro que não o alvo, no mesmo local (rules/origins.json#heritage.body_and_barrier.always_on_barrier.over_others)."""
    if not owner:
        return None
    own = _who(c, owner, turn)
    if own is None:
        raise EngineError("REF", f"portador da cúpula inexistente: {owner}")
    if owner == target:
        raise EngineError("BAD_ARGS", f"--cupula é a barreira de outro sobre o alvo; a do próprio {target} já age sozinha")
    if not (_trait_mechanic(c.universe, own, "always_on_barrier")[0] and _trait_mechanic(c.universe, own, "barrier_over_others")[0]):
        raise EngineError("DOME", f"{owner} sem traço com mechanics.always_on_barrier e barrier_over_others: true "
                                  f"(rules/origins.json#heritage.body_and_barrier.always_on_barrier.over_others)")
    if own.get("location") != tgt.get("location"):
        raise EngineError("DOME_FAR", f"{owner} ({own.get('location')}) não está no local de {target} ({tgt.get('location')}): "
                                      f"a cúpula cobre quem está na vista (rules/origins.json#heritage.body_and_barrier.always_on_barrier.over_others)")
    return owner, own


def _barriers_hold(c: Campaign, turn: str | None, target: str, tgt: dict, own_barrier: tuple, dome: tuple[str, dict] | None,
                   rank: str | None, lines: list[str]) -> bool:
    """No que pousa: a barreira do próprio alvo; se não tem ou caiu, a cúpula de quem o cobre (rank e mana do portador)."""
    bid, bdisc, brank = own_barrier
    if brank and _barrier_holds(c, turn, target, tgt, bid, bdisc, brank, rank, lines):
        return True
    if dome:
        owner, own = dome
        prov: list[str] = []
        oid, odisc, orank = _barrier_of(c.universe, owner, own, prov)
        lines += [f"⚙️ {p}" for p in prov]
        return bool(orank) and _barrier_holds(c, turn, owner, own, oid, odisc, orank, rank, lines, covered=target)
    return False


def _barrier_holds(c: Campaign, turn: str | None, target: str, tgt: dict, bid: str, bdisc: str, brank: str, rank: str | None,
                   lines: list[str], covered: str | None = None) -> bool:
    """A barreira só age no que pousa: escala → acerto → reação → barreira (ordem do autor). Golpe até o rank dela para sem
    custo; acima custa a mana do rank do golpe; sem a mana, cai e o golpe passa."""
    u = c.universe
    bname = next((t.get("name") for t in tgt["abilities"]["traits"] if isinstance(t, dict) and t.get("id") == bid), bid)
    below = rank is None or u.rank_index(rank) <= u.rank_index(brank)
    cost, cost_note = (0, "0 mana") if below else _heritage_cost(c, tgt, bdisc, rank)
    mana_now = _pool_now(c, turn, target, tgt, "stats.mana.current")
    if cost <= mana_now:
        if cost and turn:
            _stage_inc(c, turn, target, "stats.mana.current", -cost, f"barreira:{bid}")
        where = (f"a cúpula de {target} sobre {covered}; a mana é de {target}, sem reação (rules/origins.json#heritage."
                 f"body_and_barrier.always_on_barrier.over_others)") if covered else f"{target} segue agindo: a barreira só para o que entra"
        lines.append(f"🛡️ o golpe pousa e para em {bname} ({where})\n⚙️ "
                     f"{bname} de {target} ({bdisc}={brank}, traço {bid}): golpe {rank or 'sem rank'} → {cost_note} "
                     f"(rules/origins.json#heritage.body_and_barrier)")
        return True
    lines.append(f"🛡️ {bname}{f' sobre {covered}' if covered else ''} cai: {cost_note} > mana {mana_now} de {target}; o golpe passa")
    return False


def _band_dice(combat: dict, degree: str, band: str | None, parts: list) -> tuple[list, float, str | None]:
    """20 natural ou faixa 'escala' dobram os dados; 'com sobra' soma metade; modificador nunca (rules/combat.json#critical)."""
    extra = max(1.0 if degree == "critical_success" else 0.0, float((combat["critical"].get("by_band") or {}).get(band, 0)))
    why = "crítico" if degree == "critical_success" else band
    if extra >= 1:
        parts = [(_double_dice(e), p + f" ({why}: dados em dobro)") for e, p in parts]
    elif extra and parts:  # metade do total de dados, no tipo do maior grupo (por grupo, 1d8+1d8 viraria o dobro)
        groups = [(int(n), int(s)) for e, _ in parts for n, s in re.findall(r"(\d+)d(\d+)", e)]
        parts = parts + [(f"{math.ceil(sum(n for n, _ in groups) * extra)}d{max(groups)[1]}", f"{why}: +{extra:g} dos dados")]
    return parts, extra, why


def minion_of(c: Campaign, turn: str | None, attacker: str, target: str, tgt: dict) -> str | None:
    """O monstro comum é capanga quando o rank dele não passa do maior rank real do lado de quem golpeia (o lutador ou um aliado
    vivo do mesmo side no encontro; rules/combat.json#minions, opt-in do universo). Devolve a linha do porquê, ou None."""
    u = c.universe
    monster = tgt.get("monster")
    trank = target_rank(c, tgt, None, None) if isinstance(monster, dict) else None  # o rank do monstro
    if not u.rules("combat").get("minions") or trank is None or monster.get("boss"):
        return None
    sides = encounter_sides(c, turn)
    crew = [attacker] + [a for a, s in sides.items() if a != attacker and s is not None and s == sides.get(attacker) and a != target]
    best = None
    for cid in crew:
        ch = _who(c, cid, turn) or {}
        if ch.get("status") == "dead" or int(((ch.get("stats") or {}).get("hp") or {}).get("current", 1) or 0) <= 0:
            continue
        r = target_rank(c, ch, None, None)
        if r and (best is None or u.rank_index(r) > u.rank_index(best[0])):
            best = (r, cid)
    if best is None or u.rank_index(best[0]) < u.rank_index(trank):
        return None
    return f"capanga {trank} (rank real {best[0]} de {best[1]})"


def _refuse_minion_defense(c: Campaign, turn: str | None, attacker: str, att: dict, target: str, tgt: dict, defends: bool) -> None:
    if defends and minion_of(c, turn, attacker, target, tgt):
        raise EngineError("MINION_NO_DEFENSE", f"{target} é capanga ({minion_of(c, turn, attacker, target, tgt)}): não apara nem esquiva, "
                                               f"cai com o golpe que pousa; tire --apara/--esquiva (rules/combat.json#minions)")


def _land(c: Campaign, turn: str | None, attacker: str, target: str, tgt: dict, damage: int, records: list, n_dmg: int,
          source: str, lines: list[str], out: dict, *, nonlethal: bool, fixed_reason: str, factor: tuple[int, int] = (1, 1),
          physical: bool = True, heads_hit: int = 1, dmg_ids: list[str] | None = None) -> list[str]:
    """O dano que pousa: O Progresso do alvo (a fonte gravada fere à metade), as rolagens no turno, o PV (para em 0; o
    Milagre volta) e o ☠️. ``factor`` (M, N): a potência do feitiço, ⌈dano × M/N⌉, o mesmo roll:<ids>*M/N do apply.
    Devolve os ids das rolagens de dano."""
    u = c.universe
    bare = festival.sleep_of(tgt) is not None  # na Iniciação nem as defesas valem (rules/combat.json#outside_powers.festival)
    adapt_t, _ = (None, None) if bare else outside.trait_with(u, tgt, "adapts_to_sources")
    halved = bool(adapt_t) and source in {a.get("source") for a in adapt_t.get("adapted") or [] if isinstance(a, dict)}
    den = int((outside.rules(u).get("adapts_to_sources") or {}).get("factor_den", 2)) if halved else 1
    res_t, _ = (None, None) if bare else outside.trait_with(u, tgt, "learns_resistance")  # o tipo que já feriu, o Sábio analisou (plano Tensura §1.1)
    res_rule = outside.rules(u).get("learns_resistance") or {}
    rtype = outside.damage_type(u, source) if res_t else None
    stage = next((r.get("stage") for r in (res_t or {}).get("resisted") or [] if isinstance(r, dict) and r.get("type") == rtype), None)
    den *= int(res_rule.get("factor_den", 2)) if stage == "resistencia" else 1
    below, tby = R.mechanic_total(u, tgt, "damage_halved_below_pct")
    hp_max = int(((tgt.get("stats") or {}).get("hp") or {}).get("max") or 0)
    hp_cur = _pool_now(c, turn, target, tgt, "stats.hp.current") if below and hp_max else 0
    tenacity = bool(below and hp_max and not bare and damage and hp_cur * 100 < below * hp_max)
    if tenacity:  # Tenacidade: abaixo de 30% do PV, o dano recebido cai à metade (rules/system.json#starting_skills)
        den *= 2
    mul, div = factor[0], factor[1] * den
    # redução de dano físico da armadura e do traço (rules/system.json#equipment.physical_damage_reduction; o feitiço não);
    # o teto 99 só guarda o formato do reason (roll:*0 não existe): pelos slots, a tabela não passa de ~80%
    pdr, pby = R.mechanic_total(u, tgt, "physical_damage_reduction_pct") if physical and not bare else (0, [])
    pdr = max(0, min(pdr, 99))
    rmul, rdiv = (mul * (100 - pdr), div * 100) if pdr else (mul, div)
    g = math.gcd(rmul, rdiv)
    rmul, rdiv = rmul // g, rdiv // g
    taken = 0 if stage == "anulacao" else -(-damage * rmul // rdiv) if rmul != 1 else damage // rdiv
    if mul != 1 and damage:
        lines.append(f"✨ potência ×{mul}/{factor[1]}: {damage} → {-(-damage * mul // factor[1])} (para cima; rules/magic.json#speaking)")
    if halved and damage:
        lines.append(f"🧬 {adapt_t.get('name')}: {source} já feriu {target} → metade, {damage} → {taken} "
                     f"(rules/combat.json#outside_powers.adapts_to_sources)")
    if stage and damage:
        lines.append(f"🧠 {res_t.get('name')}: {stage} a {rtype} → {damage} → {taken} (rules/combat.json#outside_powers.learns_resistance)")
    if tenacity:
        lines.append(f"🛡️ {', '.join(tby)}: {target} com PV {hp_cur}/{hp_max}, abaixo de {below}% → o dano cai à metade, "
                     f"{damage} → {taken} (mechanics.damage_halved_below_pct)")
    if pdr and damage:
        lines.append(f"🛡️ redução de dano físico {pdr}% ({', '.join(pby)}): {target} leva {taken} (para cima; "
                     f"rules/system.json#equipment.physical_damage_reduction)")
    minion = minion_of(c, turn, attacker, target, tgt) if taken else None
    if minion and troops.is_troop(tgt):  # tropa de capangas: cada golpe que pousa derruba uma cabeça (rules/combat.json#troops)
        pool = _pool_now(c, turn, target, tgt, "stats.hp.current")
        hh = int(tgt["troop"]["head_hp"])
        left = max(0, math.ceil(pool / hh) - heads_hit)
        taken = pool - left * hh
        lines.append(f"👥 {minion}: {heads_hit} cabeça(s) de {target} caem (rules/combat.json#troops.damage)")
    elif minion:  # capanga: cai com o golpe que pousa, sem número de dano (rules/combat.json#minions)
        taken = _pool_now(c, turn, target, tgt, "stats.hp.current")
        lines.append(f"👥 {minion}: {target} cai com o golpe (rules/combat.json#minions)"
                     + (f"; {heads_hit - 1} acerto(s) sobraram: reparta as cabeças com --cabecas" if heads_hit > 1 else ""))
    out["taken"] = taken
    ids: list[str] = []
    if not turn:
        return ids
    from .apply import turn_rel

    for rec in records:
        attach_roll(c, turn, rec)
        ids.append(c.load(turn_rel(c, turn))["rolls"][-1]["id"])
    ids = ids[len(ids) - n_dmg:] if n_dmg else []  # acerto e defesa rolada ficam fora (dante T000127: r6 da aparada)
    if dmg_ids is not None:  # o dano já anexado (a área: um dado para todos os alvos)
        ids = list(dmg_ids)
    if not taken:
        return ids
    rel = turn_rel(c, turn)
    scale_txt = (f"*{rmul}" if rmul != 1 else "") + (f"/{rdiv}" if rdiv != 1 else "")
    reason = f"capanga:{attacker}" if minion else ("roll:" + "+".join(ids) + scale_txt) if ids else fixed_reason
    hp_now, after = _hp_loss(c, turn, target, tgt, taken, reason, lines, attacker=attacker, nonlethal=nonlethal)
    out["hp_after"] = after
    if troops.is_troop(tgt):
        hh = int(tgt["troop"]["head_hp"])
        lines.append(f"🪖 {target}: {math.ceil(hp_now / hh)} → {math.ceil(after / hh)} cabeças"
                     + (" — a tropa se desfaz; volta só chamada de novo, pagando outra vez (rules/combat.json#troops.damage)" if not after else ""))
    if adapt_t and not halved:  # a fonte fica gravada no traço: dela em diante fere à metade, para sempre
        data = c.load_copy(rel)
        file = f"entities/characters/{target}.json"
        path = f"abilities.traits[id={adapt_t.get('id')}].adapted"
        if not any(o.get("file") == file and o.get("path") == path and (o.get("value") or {}).get("source") == source
                   for o in data.get("state_changes", []) or []):
            entry = {"source": source, "turn": turn}
            first = "adapted" not in adapt_t and not any(o.get("file") == file and o.get("path") == path
                                                        for o in data.get("state_changes", []) or [])
            data.setdefault("state_changes", []).append({"by": "rules", "op": "set" if first else "append", "file": file,
                                                         "path": path, "value": [entry] if first else entry,
                                                         "reason": f"adapta:{adapt_t.get('id')}"})
            c.write_now(rel, data)
        lines.append(f"🧬 {adapt_t.get('name')}: {source} gravada em {target}; da próxima vez fere à metade")
    if res_t and rtype and not stage:  # o primeiro golpe daquele tipo ensina: «Informe: resistência adquirida»
        data = c.load_copy(rel)
        file = f"entities/characters/{target}.json"
        path = f"abilities.traits[id={res_t.get('id')}].resisted"
        mine = [o for o in data.get("state_changes", []) or [] if o.get("file") == file and o.get("path") == path]
        vals = [v for o in mine for v in (o["value"] if isinstance(o.get("value"), list) else [o.get("value")])]
        if not any(isinstance(v, dict) and v.get("type") == rtype for v in vals):
            entry = {"type": rtype, "stage": "resistencia", "turn": turn}
            first = "resisted" not in res_t and not mine
            data.setdefault("state_changes", []).append({"by": "rules", "op": "set" if first else "append", "file": file, "path": path,
                                                         "value": [entry] if first else entry, "reason": f"resiste:{res_t.get('id')}"})
            c.write_now(rel, data)
        lines.append(f"🧠 {res_t.get('name')}: {rtype} feriu {target} e foi analisado; da próxima vez fere à metade (o Sábio diz: "
                     f"«Informe: resistência a {rtype} adquirida»)")
    death =_death_line(c, turn, attacker, target, hp_now, after)
    if death:
        lines.append(death)
    return ids


def run_spell_attack(c: Campaign, attacker: str, target: str, cast: str, *, turn: str, rng: Callable[[int], int] | None = None,
                     nonlethal: bool = False, apara: bool = False, tecnica_alvo: str | None = None, cupula: str | None = None,
                     opening: str | None = None) -> dict:
    """O feitiço que ataca a CA (achado dante T000185): o acerto é o check de CON + rank da disciplina contra a CA (com a escala
    e a Quebra de Feitiço do alvo, --apara), e o dano sai do cast do turno (rules/ranks.json#spell_damage) com a folga do
    acerto (combat.json#critical), a potência (⌈× potency_multiplier⌉), a barreira, O Progresso e o PV, como no golpe.
    Um alvo por chamada; o mesmo cast vale para vários alvos (a mana já saiu no cast), cada alvo uma vez."""
    from fractions import Fraction

    from .apply import turn_rel
    from .checks import run_check

    u = c.universe
    att, tgt = _who(c, attacker, turn), _who(c, target, turn)
    if att is None or tgt is None:
        raise EngineError("REF", f"ator ou alvo inexistente: {attacker} → {target}")
    _refuse_stunned(c, turn, attacker, att)
    _refuse_minion_defense(c, turn, attacker, att, target, tgt, apara)
    data = c.load(turn_rel(c, turn))
    rec = next((x for x in data.get("casts") or [] if x.get("id") == cast), None)
    if rec is None:
        raise EngineError("CAST_REF", f"{cast} não é conjuração deste turno ({turn}): engine cast … --turn {turn} primeiro")
    if rec.get("caster") != attacker:
        raise EngineError("CAST_REF", f"{cast} é de {rec.get('caster')}, não de {attacker}")
    dome = _dome(c, cupula, target, tgt, turn)
    if rec.get("failed"):
        raise EngineError("CAST_FAILED", f"{cast} falhou no teste da magia mista: não sai (rules/magic.json#mixed_magic)")
    dmg = rec.get("damage")
    near = (u.rules("ranks")["spell_damage"].get("near_rank") or {}).get(rec.get("effective_rank"))
    if dmg == "narrative" and near and not rec.get("narrative_event") and R.attack_scale(
            u, rec.get("effective_rank"), floor_rank(c, tgt, target_rank(c, tgt, str(rec.get("discipline") or "").split("+")[0], None))) != "auto_success":
        dmg = near  # o feitiço do rank de topo a menos de 2 ranks do alvo tem dado (rules/ranks.json#spell_damage.near_rank)
    if not dmg or dmg == "narrative":
        raise EngineError("CAST_NO_DAMAGE", f"{cast} sem dano numérico (" + ("evento narrativo: a consequência é do GM, rules/ranks.json#impact_scale"
                                            if dmg == "narrative" else "feitiço sem dano na tabela") + ")")
    mark = f"(cast:{cast})"
    if any(r.get("vs") == target and mark in (r.get("purpose") or "") for r in data.get("rolls") or []):
        raise EngineError("CAST_TARGET_REPEAT", f"{cast} já atacou {target} neste turno: cada alvo uma vez por conjuração")
    disc = str(rec.get("discipline") or "")
    name = rec.get("forma") or disc
    res = run_check(c, attacker, "CON", f"ac:{target}", rank_of=disc.split("+")[0], vs=target, turn=turn, rng=rng,
                    purpose=f"{disc} {rec.get('spell_rank')} em {target} {mark}", apara=apara, tecnica_alvo=tecnica_alvo,
                    opening=opening)
    hit = res["roll"]
    degree = hit["degree"]
    lines = [res["line"], res["provenance"]] + [res[k] for k in ("band", "defense") if res.get(k)]
    out = {"line": "", "degree": degree, "damage": 0, "rolls": [hit]}
    if hit.get("defended") or degree not in ("success", "critical_success", "auto_success"):
        out.update(defended=bool(hit.get("defended")), line="\n".join(lines))
        return out
    if hit.get("gap"):
        lines.append("🧱 acertou, e o muito mais fraco não fere quem está 3+ ranks acima: o acerto ganha posição, tempo ou o objetivo, "
                     "sem PV (rules/checks.json#scale_vs_pc)")
        out.update(gap=True, line="\n".join(lines))
        return out
    rank = rec.get("effective_rank")
    if _barriers_hold(c, turn, target, tgt, _barrier_of(u, target, tgt, []), dome, rank, lines):
        out.update(degree="blocked", blocked=True, line="\n".join(lines))
        return out
    # o INT entra no ataque: o cast guarda só o dado da tabela, que o check_casts do apply compara (rules/ranks.json#spell_damage.plus)
    imod = R.modifier(u, R.effective_attribute(u, att, "INT")[0]) if u.rules("combat").get("attribute_in_damage", True) else 0
    expr = f"{dmg}{imod:+d}" if imod else dmg
    parts, _, _ = _band_dice(u.rules("combat"), degree, hit.get("band"), [(expr, f"dano de {cast} ({name})")])
    records, damage = [], 0
    for expr, purpose in parts:
        r = _engine_roll(c, expr, purpose, turn, attacker, rng)
        r.pop("_natural")
        r["why"] = (f"{cast}: {disc} {rec.get('spell_rank')} → rank efetivo {rank}, {dmg}"
                    + (" a menos de 2 ranks do alvo (near_rank)" if dmg != rec.get("damage") else "")
                    + (f" + mod INT {imod:+d}" if imod else "") + " (rules/ranks.json#spell_damage); "
                    f"folga do acerto {hit.get('band') or degree} (rules/combat.json#critical)")
        records.append(r)
        damage += max(0, r["total"])
        lines.append(f"🎲 {purpose}: {r['formula']} = [{', '.join(map(str, r['dice']))}]{r['modifier']:+d} = {r['total']}")
    pot = Fraction(str(rec.get("potency_multiplier") or 1)).limit_denominator(100)
    # o objeto mágico equipado multiplica o dano do feitiço (Orbe da Ganância ×2, fanmtl 131; rules/system.json#equipment.magic)
    mults = [(n, int(m["magic_damage_mult"])) for n, m in R.powers(u, att) if isinstance(m.get("magic_damage_mult"), int)
             and not isinstance(m.get("magic_damage_mult"), bool) and m["magic_damage_mult"] > 1]
    if mults:
        name_m, k = max(mults, key=lambda x: x[1])
        pot *= k
        lines.append(f"🔮 {name_m}: dano mágico ×{k} (mechanics.magic_damage_mult)")
    out["damage"] = damage
    out["rolls"] += records
    _land(c, turn, attacker, target, tgt, damage, records, len(records), f"{attacker}:{disc}", lines, out, nonlethal=nonlethal,
          fixed_reason=f"cast:{cast}", factor=(pot.numerator, pot.denominator), physical=False)
    out["line"] = "\n".join(lines)
    return out


def _hp_loss(c: Campaign, turn: str, cid: str, ch: dict, amount: int, reason: str, lines: list[str], *, attacker: str | None = None,
             nonlethal: bool = False) -> tuple[int, int]:
    """Grava a perda de PV (para em 0) e, no portador do revives_at_zero, o PV de volta ao máximo no mesmo turno.
    Devolve (PV antes, PV depois)."""
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    file = f"entities/characters/{cid}.json"
    hp_now = int(ch["stats"]["hp"]["current"]) + sum(
        int(o.get("value", 0)) for o in data.get("state_changes", []) or []
        if o.get("file") == file and o.get("path") == "stats.hp.current" and o.get("op") == "inc")
    value = -min(amount, max(0, hp_now))
    if value:
        data.setdefault("state_changes", []).append({"by": "rules", "op": "inc", "file": file, "path": "stats.hp.current",
                                                     "value": value, "reason": reason})
    after = hp_now + value
    revive, _ = outside.trait_with(c.universe, ch, "revives_at_zero")
    if after == 0 and revive and ch.get("status", "alive") == "alive":
        top = int(ch["stats"]["hp"]["max"])
        data.setdefault("state_changes", []).append({"by": "rules", "op": "inc", "file": file, "path": "stats.hp.current",
                                                     "value": top, "reason": f"renasce:{revive.get('id')}"})
        c.write_now(rel, data)
        lines.append(f"💥 {cid}: PV {hp_now} → 0\n✨ {revive.get('name')}: PV 0 → {top} — o dano não derruba; o que perdeu se refaz "
                     f"e os degraus ficam (rules/combat.json#outside_powers.revives_at_zero)")
        return hp_now, top
    down = after == 0
    if down and nonlethal and value:
        data["state_changes"].append({"by": "rules", "op": "append", "file": file, "path": "conditions",
                                      "value": {"id": "estabilizado", "cause": "nao_letal"}, "reason": "nao_letal:" + str(attacker)})
    c.write_now(rel, data)
    lines.append(f"💥 {cid}: PV {hp_now} → {after}"
                 + ("" if ch.get("troop") else (" — nocauteado (não letal): 'estabilizado', acorda com 1 PV em 1d4 horas (rules/combat.json#nonlethal)" if nonlethal
                     else " — caído (PV 0): 'morrendo' ou morte, decisão do GM (gm/combat.md §3)") if down else ""))
    return hp_now, after


def _hoffnung_touch(c: Campaign, attacker: str, att: dict, defender: str, de: dict, weapon: str | None, sem_ferir: str | None,
                    lines: list[str]) -> tuple | None:
    """Quem toca a lâmina do wounds_on_touch nesta apara: o atacante (o portador aparou) ou quem aparou (o portador golpeou com
    ela). None se ninguém toca, o portador está contido ou quem toca para a lâmina sem feri-la sabendo o limite."""
    u = c.universe
    for bearer, bch, toucher, tch, mine in ((defender, de, attacker, att, True), (attacker, att, defender, de, False)):
        t, item = outside.trait_with(u, bch, "wounds_on_touch")
        if not t:
            continue
        blade = next((i for i in (bch.get("inventory") or {}).get("carried", []) or [] if isinstance(i, dict) and i.get("id") == item), None)
        if blade is None or (not mine and weapon != blade.get("weapon")):
            continue
        held = outside.contained(bch)
        if held:
            lines.append(f"🧊 {t.get('name')} de {bearer} contida ({held}): o toque não fere")
            return None
        if sem_ferir:
            lim = next((lim for tt, lim in outside.limits_of(u, bch) if tt.get("id") == t.get("id") and lim.get("touch")), None)
            fact = f"{bearer}:{t.get('id')}:{(lim or {}).get('id')}"
            got = outside.knows_limit(c, toucher, fact) if lim else None
            if not got or (got != "PC" and got != sem_ferir):
                raise EngineError("LIMIT_UNKNOWN", f"--sem-ferir {sem_ferir}: {toucher} não tem o fato do limite {fact} "
                                                   f"(rules/combat.json#outside_powers.limits)")
            lines.append(f"🫳 {toucher} para {t.get('name')} sem feri-la ({lim.get('means')}; sabe: {got}): o toque não fere")
            return None
        return toucher, tch, t, bearer
    return None


def _own_blow(c: Campaign, ch: dict) -> list[tuple[str, str]]:
    """O golpe comum de ``ch`` (o contato de quem apara): monstro pela tabela; os outros pela arma empunhada, ou a melhor que
    carregam, ou desarmados (rules/combat.json#weapon_damage)."""
    u, combat = c.universe, c.universe.rules("combat")
    monster = ch.get("monster")
    if monster:
        return [(monster.get("damage", combat["monster_by_rank"][monster["guild_rank"]]["damage"]), "dano do monstro")]
    eq = ((ch.get("inventory") or {}).get("equipped") or {}).get("arma")
    carried = (ch.get("inventory") or {}).get("carried", []) or []
    weapon = next((i.get("weapon") for i in carried if isinstance(i, dict) and i.get("id") == eq and i.get("weapon")), None)
    weapon = weapon or (max_blow(c, ch) or (0, "desarmado"))[1]
    base, touki = _effective_attr(u, ch, u.attribute("AGI" if weapon in LIGHT_WEAPONS else "FOR"))
    school, mech = _school(u, ch)
    parts, fixed, _, _ = _weapon_damage(u, combat, weapon, R.modifier(u, base + touki), int(mech.get("damage", 0)),
                                        actor_rank(ch, "espada", u), "espada", school, mech, weapon == "improvisada", None)
    return parts or [(f"{max(1, fixed)}d1", f"{weapon} (fixo)")]


def _hoffnung_wound(c: Campaign, turn: str | None, rng, touch: tuple, parts: list, given: tuple | None, lines: list[str],
                    out: dict) -> None:
    """Quem tocou leva ⌈1,5 × o dano do próprio contato⌉, sem dado de resistência (rules/combat.json#outside_powers.wounds_on_touch)."""
    toucher, tch, t, bearer = touch
    cfg = outside.rules(c.universe).get("wounds_on_touch") or {}
    num, den = int(cfg.get("factor_num", 3)), int(cfg.get("factor_den", 2))
    if given and given[1]:
        base, ids = given
    else:
        ids, base = [], 0
        for expr, purpose in parts:
            rec = _engine_roll(c, expr, f"{t.get('name')}: o golpe de {toucher} na lâmina ({purpose})", turn, toucher, rng)
            rec.pop("_natural")
            base += max(0, rec["total"])
            if turn:
                from .apply import turn_rel

                attach_roll(c, turn, rec)
                ids.append(c.load(turn_rel(c, turn))["rolls"][-1]["id"])
            out["rolls"].append(rec)
            lines.append(f"🎲 {rec['purpose']}: {rec['formula']} = [{', '.join(map(str, rec['dice']))}]{rec['modifier']:+d} = {rec['total']}")
    wound = -(-base * num // den)
    lines.append(f"🗡️ {t.get('name')} de {bearer}: {toucher} tocou a lâmina e leva ⌈{num}/{den} × {base}⌉ = {wound} no próprio corpo "
                 f"(rules/combat.json#outside_powers.wounds_on_touch)")
    out["touch"] = {"toucher": toucher, "contact": base, "wound": wound}
    if turn and wound and ids:
        _hp_loss(c, turn, toucher, tch, wound, "roll:" + "+".join(ids) + f"*{num}/{den}", lines)
