"""Rolagens do turno: auditáveis, com referência e mostradas (gm/dice.md)."""

from __future__ import annotations

import re

from . import dice as dice_mod
from . import rules as R
from .outside_powers import parse_roll_reason, roll_expected
from .campaign import Campaign
from .errors import EngineError, Report
from .apply_base import _staged_value
from .magic import VERSE_EDGE, _flat


# ---------------------------------------------------------------- rolagens
def _check_rolls(c: Campaign, turn: dict, rep: Report) -> None:
    u = c.universe
    log = None
    pool = None
    for i, roll in enumerate(turn.get("rolls", []) or []):
        where = f"rolls[{i}]"
        src = str(roll.get("source", ""))
        if roll.get("degree") == "auto_success":
            if roll.get("casual") and turn.get("narrative"):  # a escala no tamanho de quem age (attributes.json#task_bands.narrate)
                feat, band = str(roll.get("feat") or "").strip(VERSE_EDGE), roll["casual"].get("actor_band")
                if not feat:
                    rep.error("CASUAL_FEAT_MISSING", f"{where}: sucesso sem dado por faixas ({band}) sem o feito: turn add feito "
                                                     f"{roll.get('id', 'r<n>')} \"<o ato no tamanho de '{band}'>\" e a frase na narração "
                                                     f"(rules/attributes.json#task_bands.narrate)")
                elif _flat(feat) not in _flat(turn["narrative"]):
                    rep.error("CASUAL_FEAT_UNNARRATED", f"{where}: o feito não está na narração: \"{roll['feat']}\" (o ato de quem "
                                                        f"age, '{band}', com a sobra de '{roll.get('band') or band}')")
            continue
        dice = roll.get("dice") or []
        if not dice:
            rep.error("ROLL_SCHEMA", f"{where}: rolagem sem dados")
            continue
        kept = roll.get("kept", sum(dice))
        mod = roll.get("modifier", 0)
        if roll.get("total") is not None and int(roll["total"]) != int(kept) + int(mod):
            rep.error("ROLL_MATH", f"{where}: total {roll['total']} ≠ {kept} + {mod}")
        # a tropa rola um d20 por cabeça: o total é a soma, sem grau; o engine attack já conferiu cada cabeça (DEV-20261204-SL-47)
        if roll.get("dc") is not None and roll.get("degree") and not roll.get("troop"):
            natural = kept if roll.get("formula", "").lower().startswith(("1d20", "d20")) else None
            cf = int(roll.get("crit_from", 20))
            if cf != 20:  # o crítico alargado é o da ficha do PC, pela regra do universo (rules/checks.json#critical_by_attribute)
                from .opt_in import crit_from

                if cf != crit_from(c, c.character(roll.get("actor") or "")):
                    rep.error("ROLL_DEGREE", f"{where}: crítico a partir de {cf} não é o da ficha de {roll.get('actor')} "
                                             f"(rules/checks.json#critical_by_attribute)")
            expected = R.degree(u, int(roll["total"]), int(roll["dc"]), natural, cf)
            if expected != roll["degree"]:
                rep.error("ROLL_DEGREE", f"{where}: grau '{roll['degree']}' ≠ '{expected}' pelas regras")
        if src == "engine":
            log = log if log is not None else dice_mod.read_log(c.root)
            rec = log.get(roll.get("log_id"))
            if rec is None or rec.get("dice") != dice:
                rep.error("ROLL_UNVERIFIED", f"{where}: rolagem 'engine' sem registro correspondente em dice/log.jsonl")
        elif src.startswith("pool#"):
            pool = pool if pool is not None else dice_mod.read_pool(c.root)
            try:
                _, sides, _ = dice_mod.parse(roll.get("formula", "d20"))
                first = int(src.split("#", 1)[1])
            except (EngineError, ValueError):
                rep.error("ROLL_SCHEMA", f"{where}: fonte de pool inválida {src}")
                continue
            for k, value in enumerate(dice):
                line = pool.get(first + k, {})
                if line.get(sides) != value:
                    rep.error("ROLL_UNVERIFIED", f"{where}: valor {value} não confere com pool#{first + k:04d}")
        elif src in ("tools/roll", "manual", "player"):
            rep.warn("ROLL_UNVERIFIABLE", f"{where}: rolagem '{src}' não é verificável pelo engine")
        else:
            rep.error("ROLL_SCHEMA", f"{where}: fonte desconhecida '{src}'")
    # nenhuma rolagem feita para este turno some do registro: rolar de novo até gostar é escolher o dado (AGENTS §8)
    names = R.oracle_names(c.universe, c.characters()) if turn.get("oracle") else set()
    if turn.get("oracle"):
        from .oracle import taste_cues

        cues = taste_cues(c)
    for i, o in enumerate(turn.get("oracle", []) or []):  # também o oráculo à mão (pool, sem Python): fato do mundo, com o porquê
        misuse = R.oracle_misuse(c.universe, o.get("question", ""), o.get("why"), names, cues)
        if misuse:
            rep.error(misuse[0], f"oracle[{i}]: {misuse[1]}")
        try:  # o oráculo à mão (pool) também não rola o quase garantido; o da fama, com a chance da fama de agora
            if o.get("fame"):
                from .world import fame_draw_lookup

                if int(o.get("chance", -1)) != fame_draw_lookup(c, o["fame"])[1]:
                    rep.error("ORACLE_FAME", f"oracle[{i}]: chance {o.get('chance')}% não é a da fama de {o['fame']} "
                                             f"({fame_draw_lookup(c, o['fame'])[1]}%, rules/social.json#fame.draw)")
            else:
                R.oracle_chance(c.universe, o.get("likelihood") or "")
        except EngineError as exc:
            rep.error(exc.code, f"oracle[{i}]: {exc.message}")
    log = log if log is not None else dice_mod.read_log(c.root)
    shown ={r.get("log_id") for r in turn.get("rolls", []) or []} | {o.get("log_id") for o in turn.get("oracle", []) or []}
    hidden = sorted(lid for lid, rec in log.items() if rec.get("turn") == turn.get("turn") and lid not in shown)
    if hidden:
        rep.error("ROLL_HIDDEN", f"rolagens feitas para {turn.get('turn')} e ausentes do registro: {', '.join(hidden)} — "
                                 f"todo dado rolado vale; para refazer a ação, descarte o turno")
    seen: dict[str, int] = {}
    for roll in turn.get("rolls", []) or []:
        if roll.get("initiative"):
            seen[roll.get("actor")] = seen.get(roll.get("actor"), 0) + 1
    for actor, n in seen.items():
        if n > 1:
            rep.error("ROLL_DUPLICATE", f"iniciativa de {actor} rolada {n} vezes no mesmo turno: vale a primeira; descarte o turno para recomeçar")
    # número do mundo que o estado não tem (quantos mortos, quantos presos): a faixa do dado também é escolha, e fica escrita
    # (laudo do Designer, j3 T07: 2d4 mortos sem o porquê do 2d4; klein, 14 vezes; decisão do autor, 2026-11-02)
    for i, roll in enumerate(turn.get("rolls", []) or []):
        if _unsourced(roll):
            rep.warn("ROLL_RANGE_UNSOURCED", f"rolls[{i}] {roll.get('formula')} ({roll.get('purpose') or 'sem propósito'}): "
                                             f"rolagem que decide fato do mundo sem a base da faixa; roll --why \"<o que está "
                                             f"gravado e por que esse dado>\" (AGENTS §8: o número nunca sai da imaginação)")


def _unsourced(roll: dict) -> bool:
    """Rolagem livre sem base: sem quem age (ficha), sem CD, fora da iniciativa e sem --why. ponytail: um --actor posto à
    mão também passa; medido em 2026-11-05, o único dano assim nas mesas foi o da dante T000128."""
    return not roll.get("actor") and roll.get("dc") is None and not roll.get("initiative") and not roll.get("why")


def _check_roll_refs(c: Campaign, turn: dict, rep: Report) -> None:
    """Operação que cita rolagem (reason 'roll:r2', 'roll:r2+r3', 'roll:r2/2') grava exatamente o valor rolado (AGENTS §8).

    Exceção: o recurso para em 0 ("PV 0 = caído", checks.json#death_saves) — o excesso do dano se perde.
    """
    totals = {r.get("id"): r.get("total") for r in turn.get("rolls", []) or [] if r.get("id")}
    by_id = {r.get("id"): r for r in turn.get("rolls", []) or [] if r.get("id")}
    itype = (turn.get("intent") or {}).get("type") or ""
    pc_file = f"entities/characters/{c.meta.get('player_character')}.json"
    for i, op in enumerate(turn.get("state_changes", []) or []):
        where = f"state_changes[{i}]"
        reason = str(op.get("reason") or "")
        if (op.get("file") == pc_file and op.get("path") == "money.copper" and op.get("op") in ("inc", "set")
                and isinstance(op.get("value"), (int, float)) and op["value"] > 0 and not reason):
            rep.warn("MONEY_UNSOURCED", f"{where}: dinheiro do PC {'vira' if op.get('op') == 'set' else 'ganha'} {op['value']} {c.universe.money_label} sem 'reason' (quest:<id>, venda:<item>, "
                                        f"negocio:<id>, roll:<id>…) — anti-inflação e anti-miséria pedem a conta (SM §24)")
        if not reason.startswith("roll:"):
            if (itype.startswith("combat.") and op.get("op") == "inc" and str(op.get("path", "")).endswith("stats.hp.current")
                    and isinstance(op.get("value"), (int, float)) and op["value"] < 0 and not reason):
                rep.warn("DAMAGE_UNSOURCED", f"{where}: dano sem rolagem citada (reason 'roll:<id>' liga o PV ao dado)")
            continue
        parsed = parse_roll_reason(reason)  # roll:<ids>[*M][/N] — *M/N: fator para cima (Hoffnung ×3/2; combat.json#outside_powers)
        ids, mul, div, ceil = parsed or ([], 1, 1, False)
        missing = [x for x in ids if totals.get(x) is None]
        if not parsed or missing:
            rep.error("ROLL_REF", f"{where}: reason '{reason}' cita rolagem inexistente neste turno ({', '.join(missing) or 'formato'}; "
                                  f"use roll:<id>[+<id>][*M][/N])")
            continue
        loose = [x for x in ids if _unsourced(by_id.get(x) or {})]
        hurts = op.get("op") == "inc" and isinstance(op.get("value"), (int, float)) and op["value"] < 0
        if loose and hurts and str(op.get("path", "")).endswith("stats.hp.current"):
            rep.error("ROLL_DAMAGE_UNSOURCED", f"{where}: dano de PV por {', '.join(loose)}, dado sem ficha, regra nem --why: a fórmula "
                                               f"do dano sai da ficha ou da tabela (attack; feitiço: attack --cast c<n>), ou o roll leva --why com a "
                                               f"fonte; rolagem já feita: turn add why <id> \"<fonte>\" (dante T000128: 12d8+10 "
                                               f"inventado virou dano; T000185; AGENTS §8)")
        expected = roll_expected(totals, ids, mul, div, ceil)
        value = op.get("value")
        if op.get("op") == "inc" and isinstance(value, (int, float)) and value < 0 and abs(value) < expected \
                and (_staged_value(c, op) == 0 or _revived_after(turn, i, op)):
            continue  # parou em 0: o excesso se perde (no Milagre, o PV volta ao máximo logo depois)
        if op.get("op") != "inc" or not isinstance(value, (int, float)) or abs(value) != expected:
            rep.error("ROLL_REF", f"{where}: grava {value!r}, mas '{reason}' rolou {expected} (o dado nunca sai da imaginação; "
                                  f"só um recurso que para em 0 grava menos)")


def _rolled_elsewhere(c: Campaign, turn: dict, pc: str, how, crew=()) -> bool:
    """A quest decidida com dado fora do turno que a fecha: 'aliados' = quem
    fecha rolou neste turno; 'dado:T…' = turnos aplicados em que o PC ou o grupo
    da quest (crew: accepted_by, party) rolou."""
    who = {pc, *(x for x in crew if x)}
    by = lambda t: any(r.get("actor") in who for r in t.get("rolls") or []) or any(r.get("caster") in who for r in t.get("casts") or [])  # noqa: E731
    if how == "aliados":
        return any(r.get("actor") not in (None, pc) for r in turn.get("rolls") or []) or \
            any(r.get("caster") not in (None, pc) for r in turn.get("casts") or [])
    if not (isinstance(how, str) and how.startswith("dado:")):
        return False
    ids = [t.strip() for t in how[5:].split(",") if t.strip()]
    olds = [c.load(f"turns/{t}.json", {}) if re.fullmatch(r"T\d{6}", t) else {} for t in ids]
    return bool(ids) and all(o.get("status") == "applied" and by(o) for o in olds)


def _revived_after(turn: dict, i: int, op: dict) -> bool:
    """A perda que parou em 0 e o PV de volta ao máximo no mesmo turno (renasce:<traço>; combat.json#outside_powers.revives_at_zero)."""
    nxt = next((o for o in (turn.get("state_changes") or [])[i + 1:] if o.get("file") == op.get("file") and o.get("path") == op.get("path")), None)
    return bool(nxt) and str(nxt.get("reason") or "").startswith("renasce:")
