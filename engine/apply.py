"""Aplicação atômica de um registro de turno.

Fluxo: identidade (id, revisão-base, sessão) → rolagens auditáveis →
operações com permissão por papel → invariantes por arquivo → decisões de
NPC limitadas ao conhecimento deles → eventos, conhecimento, fatos, rumores,
memória → tempo e tick do mundo → cena e menu → validação do estado
resultante → commit (tudo ou nada; ``campaign.json`` por último).
"""

from __future__ import annotations

import copy
import json
import re
from datetime import datetime, timezone

from . import calendar as cal_mod
from . import dice as dice_mod
from . import rules as R
from .campaign import Campaign, safe_rel
from .errors import EngineError, Report
from .domain import check_seasons, fame_records, pc_names
from .sm_rules import check_rewards
from .magic import check_casts
from .knowledge import SOURCES, group_ok, holder_kind, holder_path, holder_valid, knowledge_ids, knowledge_of, who_knows
from .memory import shown_memories
from .narration import _prose, unseen_rolls
from .ops import apply_op
from .permissions import check as perm_check, load_permissions
from .validate import EVENT_TYPES, MEMORY_KINDS, seal_issue, technique_issues, turn_seal, validate_campaign
from .world import (bond_npcs, bond_with_pc, compute_tick, contest_issue, deliver_rumor, forgotten_offstage, initiative_move, motive_refs,
                    next_initiative_day, recovery_due, rested, review_line, rumor_reach, scheduled_tick, theme_carriers,
                    unrecorded_ties, wants_review)

DEFAULT_SCENE = {"location": None, "time_label": None, "present": [], "situation": "", "recent": [],
                 "last_image": None, "pending_menu": None, "pending_question": None, "updated_turn": None}
LEAK_OVERLAP = 0.25


def _words(text: str) -> set[str]:
    return {w.lower() for w in re.findall(r"[^\W\d_]{5,}", text)}


DEFAULT_WORLD_STATE = {"last_tick": None, "turns_since_npc_initiative": 0, "turns_since_offstage_event": 0, "scheduled": []}
# campos que o engine escreve no registro (o turn add recusa; o teto de tamanho não os conta)
ENGINE_FIELDS = {"turn", "session", "base_revision", "status", "applied", "clock_before", "revision_after", "clock_after",
                 "assigned", "world_tick", "applied_at", "rolls", "casts", "oracle", "seal", "resealed", "amended"}
# registro de estado que o GM escreve: fora do teto de tamanho no turno de cena (o que precisa ficar gravado não se corta)
TURN_RECORD = ("state_changes", "knowledge_changes", "events", "facts", "rumors", "npc_decisions", "memory")


class ApplyResult(dict):
    pass


def turn_rel(c: Campaign, ref: str) -> str:
    ref = ref.replace("\\", "/")
    if "/turns/" in ref:
        ref = "turns/" + ref.split("/turns/")[-1]
    elif not ref.startswith("turns/"):
        ref = f"turns/{ref}" if ref.endswith(".json") else f"turns/{ref}.json"
    return safe_rel(ref)


def apply_turn(c: Campaign, ref: str, dry_run: bool = False) -> ApplyResult:
    """Tudo ou nada: qualquer falha descarta o que estava em staging. ``dry_run`` valida tudo e descarta no fim
    (o montador de turno valida cada lote assim, sem cópia das regras: engine/turns.py#add_pieces)."""
    try:
        return _apply_turn(c, ref, dry_run)
    except BaseException:
        c.discard()
        raise


# achado do Grok Bot (dante T000027, T000038): o apply gravava turno vazio; no histórico, só esses 2 de 242 não têm nada disto
CONTENT = ("rolls", "casts", "oracle", "npc_decisions", "state_changes", "knowledge_changes", "facts", "rumors", "events",
           "config", "scene", "menu", "resolution", "narrative", "event_amend")


def _apply_turn(c: Campaign, ref: str, dry_run: bool = False) -> ApplyResult:
    rel = turn_rel(c, ref)
    turn = c.load_copy(rel)
    meta = c.load_copy("campaign.json")
    if turn.get("status") == "applied":
        issue = seal_issue(meta, turn)
        if issue:
            raise EngineError("TURN_TAMPERED", issue)
        return ApplyResult(ok=True, already_applied=True, turn=turn.get("turn"), written=[], warnings=[])
    if turn.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"turno {turn.get('turn')} está '{turn.get('status')}'")

    rep = Report()
    u = c.universe
    perms = load_permissions()
    standing = {_warning_key(w) for w in validate_campaign(c).warnings}
    expected = f"T{int(meta['counters']['turn']):06d}"
    if turn.get("turn") != expected:
        rep.error("TURN_ID", f"id {turn.get('turn')} ≠ próximo esperado {expected} (use `turn new`)")
    if rel != f"turns/{turn.get('turn')}.json":
        rep.error("TURN_ID", f"arquivo {rel} não corresponde ao id {turn.get('turn')}")
    if turn.get("base_revision") != meta["revision"]:
        rep.error("STALE_REVISION", f"turno escrito sobre a revisão {turn.get('base_revision')}, campanha está na {meta['revision']}")
    if turn.get("session") != meta["session"]["current"]:
        rep.error("SESSION", f"sessão {turn.get('session')} ≠ atual {meta['session']['current']}")
    if not rep.ok:
        raise _fail(rep)

    intent = turn.get("intent") or {}
    relevant = bool(turn.get("relevant", True))
    if relevant and not intent.get("type"):
        rep.error("SCHEMA", "turno relevante sem intent.type")
    if intent.get("actor") and not c.entity_exists(intent["actor"]):
        rep.error("REF", f"ator inexistente: {intent['actor']}")
    if relevant and not any(turn.get(k) for k in CONTENT) and not (turn.get("time") or {}).get("advance_minutes") \
            and not any((turn.get("memory") or {}).values()):
        rep.error("TURN_EMPTY", "turno sem nenhum pedaço, resolução nem narração: quase sempre o lote do `turn add` foi recusado "
                                "(confira a saída dele); monte de novo ou descarte (`turn discard`)")
    # a resposta ao jogador vive no turno: sem ela a auditoria (🎲, menu, agência) não roda, e o turno de lote recusado passava só
    # com o oráculo (decisão do autor, 2026-10-24; achado do Grok Bot, dante T000115/T000132/T000145: 36 turnos sem narração);
    # vale também no turno em branco, para o `turn add` tratá-lo como pendente e não recusar o primeiro lote sem narração
    if relevant and str(turn.get("player_input") or "").strip() and not turn.get("narrative") \
            and not (intent.get("type") or "").startswith(("meta.", "creation.", "world.")):
        rep.error("NARRATIVE_MISSING", "turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, "
                                       "com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo")
    # o dado nunca sai da imaginação e o jogador o vê no ponto da história: rolagem sem a linha não sela (decisão do autor,
    # 2026-10-25; achado do Grok Bot, dante T000177: 3 oráculos sem 🔮; medido klein 11 de 179 turnos, dante 5 de 88)
    if relevant and turn.get("narrative") and not (intent.get("type") or "").startswith(("meta.", "creation.", "world.")):
        unseen = unseen_rolls(turn)
        if unseen:
            rep.error("ROLLS_UNSHOWN", f"rolagem sem a linha 🎲/🔮 com o total na narração: {', '.join(map(str, unseen))} (o 🔮 leva o "
                                       f"d100); ponha a linha no ponto da história com set narrative antes do apply")

    _check_rolls(c, turn, rep)
    check_casts(c, turn, rep)
    check_seasons(c, turn, rep)
    check_rewards(c, turn, rep)
    _apply_config(c, turn, rep)
    _routine_training(c, turn, rep)
    original_docs = _apply_ops(c, turn, rep, perms)
    _check_roll_refs(c, turn, rep)
    _check_death_saves(c, turn, rep, original_docs)
    _check_laws(c, turn, rep, original_docs)
    _check_seal_transfers(c, turn, rep, original_docs)
    _check_heritage_release(c, turn, rep, original_docs)
    _check_absorption(c, turn, rep)
    _check_patron_hidden(c, turn, rep)
    _check_blessing_stage(c, turn, rep, original_docs)
    _check_fame_and_devotion(c, turn, rep, original_docs)
    _check_treasury(c, turn, rep, original_docs)
    _check_population(c, turn, rep, original_docs)
    _check_quest_scale(c, turn, rep, original_docs)
    _check_marriages(c, turn, rep, original_docs)
    _check_file_invariants(c, turn, rep, original_docs)

    # tempo (o relógio do fim do turno data eventos e conhecimento)
    cal = u.calendar()
    clock_before = c.load_copy("world/clock.json")
    start_abs = int(clock_before["absolute_day"])
    minutes = int((turn.get("time") or {}).get("advance_minutes", 0) or 0)
    if minutes < 0:
        rep.error("TIME_BACKWARDS", "advance_minutes negativo")
        minutes = 0
    clock_after = cal_mod.advance(cal, clock_before, minutes) if minutes else clock_before
    if minutes:
        c.stage("world/clock.json", clock_after)
    end_abs = int(clock_after["absolute_day"])

    event_ids, auto_k = _apply_events(c, turn, rep, end_abs, clock_after)
    _amend_events(c, turn, rep)
    k_index: dict[int, str] = {}  # o conhecimento do turno antes da decisão: --uses @k<n> (achado do Grok Bot, dante T000029)
    k_ids = auto_k + _apply_knowledge(c, turn.get("knowledge_changes", []), rep, turn, end_abs, event_ids, k_index)
    _check_npc_decisions(c, turn, rep, event_ids, end_abs, k_index)
    _check_ties(c, turn, rep, original_docs)
    f_ids, f_index = _apply_facts(c, turn, rep, end_abs)
    _resolve_truth_refs(c, rep, event_ids, f_index)
    r_ids, rumor_k, rumor_report = _apply_rumors(c, turn, rep, end_abs, event_ids)
    k_ids += _apply_knowledge(c, rumor_k, rep, turn, end_abs, [])

    _fulfill_scheduled(c, turn, rep, event_ids)  # antes do tick: o que a cena cumpriu não vence de novo
    _check_event_scene(c, turn, rep)  # antes do _apply_scene: compara com a cena de antes do turno
    _check_arrivals(c, turn, rep)
    relabeled = _apply_scene(c, turn, relevant, rep)  # antes do tick: quem está em cena decide "em cena" × "fora de cena"
    stale = [f"scene.{k}" for k in ("time_label", "situation") if k not in (turn.get("scene") or {}) and not (relabeled and k == "time_label")]
    if end_abs > start_abs and relevant and stale:  # a retomada lê a cena (achado do Grok Bot, dante T000120: 'noite do dia 13' por dias)
        rep.warn("SCENE_STALE", f"o dia virou neste turno e a cena segue sem {' nem '.join(stale)} novo: regrave com set "
                                f"(o recap e a retomada partem dela)")
    tick = None
    if end_abs > start_abs or (intent.get("type") or "").startswith("world."):
        tick = compute_tick(c, start_abs, end_abs, clock_after)
    elif minutes:  # horas sem virar o dia: só o agendado e a iniciativa com período (calendar.json#day_periods) vencem
        tick = scheduled_tick(c, end_abs, clock_after, int(clock_before.get("minute", 0)))
        tick = tick if tick["report"] or tick["pending"] else None
    if tick:
        tick_events = [dict(e, auto_knowledge=e.get("auto_knowledge", False)) for e in tick["events"]]
        tick_ids = _append_events(c, turn, rep, tick_events, end_abs, clock_after)
        turn.pop("_auto_knowledge", None)
        event_ids.extend(tick_ids)
        k_ids += _apply_knowledge(c, tick["knowledge"], rep, turn, end_abs, [])
        turn["world_tick"] = {"from_day": start_abs, "to_day": end_abs, "report": tick["report"], "pending": tick["pending"], "events": tick_ids}
    per_day = int(cal["minutes_per_day"])
    pending = recovery_due(c, minutes, per_day, original_docs) if rested(turn, per_day) else []  # o descanso, não a data

    m_ids = _apply_memory(c, turn, rep, event_ids, clock_after)
    pending += _update_world_counters(c, turn, relevant, list(turn.get("events") or []) + (tick["events"] if tick else []))
    if pending or rumor_report:
        wt = turn.setdefault("world_tick", {"from_day": start_abs, "to_day": end_abs, "report": [], "pending": [], "events": []})
        wt["pending"] += pending
        wt["report"] += rumor_report
    _check_mentions_and_content(c, turn, rep)
    _check_menu_tags(c, turn, rep)
    _check_turn_size(c, turn, rep)

    # a narração que falta não para aqui: o `turn add` a carrega pendente, e o lote ainda passa pela validação do estado
    if [e for e in rep.errors if e["code"] != "NARRATIVE_MISSING"]:
        c.discard()
        raise _fail(rep)

    # finalizar registro e índice
    from .narration import with_menu

    full = with_menu(turn)
    if full:
        turn["narrative"] = full
        rep.warn("MENU_APPENDED", "a narração não traz o menu: o apply o põe no fim, igual ao campo menu")
    new_rev = int(meta["revision"]) + 1
    turn["status"] = "applied"
    turn["applied"] = "tool"
    turn["revision_after"] = new_rev
    turn["clock_before"] = {"absolute_day": start_abs, "minute": clock_before.get("minute", 0)}
    turn["clock_after"] = {"absolute_day": end_abs, "minute": clock_after.get("minute", 0), "label": cal_mod.label(cal, clock_after)}
    turn["assigned"] = {"events": event_ids, "knowledge": k_ids, "facts": f_ids, "rumors": r_ids, "memory": m_ids}
    turn["applied_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    turn["seal"] = turn_seal(turn)  # o registro aplicado não muda mais (validate e apply conferem: TURN_TAMPERED)
    c.stage(rel, turn)
    staged_meta = c.load_copy("campaign.json")
    staged_meta.setdefault("sealed_from", turn["turn"])
    staged_meta["revision"] = new_rev
    staged_meta["current"]["turn"] = turn["turn"]
    staged_meta["counters"]["turn"] = int(meta["counters"]["turn"]) + 1
    c.stage("campaign.json", staged_meta)

    post = validate_campaign(c)  # o aviso que já existia antes do turno não se repete aqui: fica no validate do início e do fim da sessão
    born = {rel for rel, before in original_docs.items() if before is None and rel.startswith("entities/characters/")}
    for w in [w for w in post.warnings if w["code"] == "AC_UNSOURCED" and w.get("where") in born]:
        # ficha nova nasce no teto derivado: a copiada de molde trazia a CA dele (achado do Grok Bot, dante_silverhawk T000021)
        post.error("AC_DERIVED", f"ficha nova: {w['message']}", w["where"])
    fresh = rep.warnings + [w for w in post.warnings if _warning_key(w) not in standing]
    if not post.ok:
        c.discard()
        post.errors.insert(0, {"code": "POST_STATE_INVALID", "message": "o estado resultante seria inválido; nada foi gravado", "where": rel})
        post.errors += rep.errors
        post.warnings = fresh  # o aviso de pé não se repete em cada recusa (achado do Grok Bot, dante: 10 linhas por turn add recusado)
        raise _fail(post)
    if not rep.ok:  # só a narração faltava
        c.discard()
        raise _fail(rep)
    if dry_run:
        c.discard()
        return ApplyResult(ok=True, dry_run=True, turn=turn["turn"], written=[], warnings=fresh)
    written = c.commit()
    return ApplyResult(ok=True, already_applied=False, turn=turn["turn"], revision=new_rev, written=written,
                       assigned=turn["assigned"], world_tick=turn.get("world_tick"), warnings=fresh)


def _check_turn_size(c: Campaign, turn: dict, rep: Report) -> None:
    """Teto do que o DM escreve num turno (universe.json#turn_size_cap): turno grande demais faz o DM se perder em sessão
    longa (achado do Grok Bot, dante_silverhawk T000001 com 106 KB; decisão do autor, 2026-10-18)."""
    cap = c.universe.manifest.get("turn_size_cap")
    if not cap:
        return
    creation = ((turn.get("intent") or {}).get("type") or "").startswith("creation.")
    limit = int(cap["creation" if creation else "default"])
    # a fala do jogador não é texto do GM (achado do Grok Bot, dante_silverhawk T000012); na cena, o registro de estado também
    # não conta: integridade antes de tamanho (decisão do autor, 2026-10-21; Grok Bot, dante T000097, montagem honesta de 31 KB)
    skip = {"player_input", *ENGINE_FIELDS, *(() if creation else TURN_RECORD)}
    size = len(json.dumps({k: v for k, v in turn.items() if k not in skip and not k.startswith("_")},
                          ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    if size > limit:
        rolled = any(turn.get(k) for k in ("rolls", "casts", "oracle"))  # dividir agora seria rolar de novo (Grok Bot, dante T000014)
        rep.warn("TURN_LARGE", f"turno com {size / 1000:.0f} KB (teto {limit / 1000:.0f} KB" + (
            " por etapa da criação): divida a criação em etapas (gm/character_creation.md §5)" if creation else
            (", sem o registro de estado): as rolagens já estão neste turno, então enxugue resolution e narrative" if rolled else
             ", sem o registro de estado): enxugue resolution e narrative; duas decisões do jogador num turno se dividem")
            + "; fala longa do jogador mora em player_input, e o evento a resume"))


def _warning_key(w: dict) -> tuple:
    """Aviso de pé é o mesmo ainda que o contador dele ande (achado klein_caelwyn T000094: REWARD_DUE 'há 51 turnos' e
    'há 52 turnos' saíam em todo apply)."""
    return w["code"], re.sub(r"(?<![A-Za-z\d])\d+", "#", w["message"]), w.get("where")  # contador solto, nunca id (E000066)


class ValidationFailed(EngineError):
    def __init__(self, report: Report):
        super().__init__("VALIDATION_FAILED", "; ".join(f"[{e['code']}] {e['message']}" for e in report.errors))
        self.report = report


def _fail(rep: Report) -> ValidationFailed:
    return ValidationFailed(rep)


# ---------------------------------------------------------------- rolagens
def _check_rolls(c: Campaign, turn: dict, rep: Report) -> None:
    u = c.universe
    log = None
    pool = None
    for i, roll in enumerate(turn.get("rolls", []) or []):
        where = f"rolls[{i}]"
        src = str(roll.get("source", ""))
        if roll.get("degree") == "auto_success":
            continue
        dice = roll.get("dice") or []
        if not dice:
            rep.error("ROLL_SCHEMA", f"{where}: rolagem sem dados")
            continue
        kept = roll.get("kept", sum(dice))
        mod = roll.get("modifier", 0)
        if roll.get("total") is not None and int(roll["total"]) != int(kept) + int(mod):
            rep.error("ROLL_MATH", f"{where}: total {roll['total']} ≠ {kept} + {mod}")
        if roll.get("dc") is not None and roll.get("degree"):
            natural = kept if roll.get("formula", "").lower().startswith(("1d20", "d20")) else None
            expected = R.degree(u, int(roll["total"]), int(roll["dc"]), natural)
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
    for i, o in enumerate(turn.get("oracle", []) or []):  # também o oráculo à mão (pool, sem Python): fato do mundo, com o porquê
        misuse = R.oracle_misuse(c.universe, o.get("question", ""), o.get("why"), names)
        if misuse:
            rep.error(misuse[0], f"oracle[{i}]: {misuse[1]}")
        try:  # o oráculo à mão (pool) também não rola o quase garantido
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


def _check_roll_refs(c: Campaign, turn: dict, rep: Report) -> None:
    """Operação que cita rolagem (reason 'roll:r2', 'roll:r2+r3', 'roll:r2/2') grava exatamente o valor rolado (AGENTS §8).

    Exceção: o recurso para em 0 ("PV 0 = caído", checks.json#death_saves) — o excesso do dano se perde.
    """
    totals = {r.get("id"): r.get("total") for r in turn.get("rolls", []) or [] if r.get("id")}
    itype = (turn.get("intent") or {}).get("type") or ""
    pc_file = f"entities/characters/{c.meta.get('player_character')}.json"
    for i, op in enumerate(turn.get("state_changes", []) or []):
        where = f"state_changes[{i}]"
        reason = str(op.get("reason") or "")
        if (op.get("file") == pc_file and op.get("path") == "money.copper" and op.get("op") in ("inc", "set")
                and isinstance(op.get("value"), (int, float)) and op["value"] > 0 and not reason):
            rep.warn("MONEY_UNSOURCED", f"{where}: dinheiro do PC {'vira' if op.get('op') == 'set' else 'ganha'} {op['value']} cobres sem 'reason' (quest:<id>, venda:<item>, "
                                        f"negocio:<id>, roll:<id>…) — anti-inflação e anti-miséria pedem a conta (SM §24)")
        if not reason.startswith("roll:"):
            if (itype.startswith("combat.") and op.get("op") == "inc" and str(op.get("path", "")).endswith("stats.hp.current")
                    and isinstance(op.get("value"), (int, float)) and op["value"] < 0 and not reason):
                rep.warn("DAMAGE_UNSOURCED", f"{where}: dano sem rolagem citada (reason 'roll:<id>' liga o PV ao dado)")
            continue
        spec = reason[len("roll:"):]
        spec, _, div = spec.partition("/")
        ids = [x for x in spec.split("+") if x]
        missing = [x for x in ids if totals.get(x) is None]
        if not ids or missing or (div and not div.isdigit()) or div == "0":
            rep.error("ROLL_REF", f"{where}: reason '{reason}' cita rolagem inexistente neste turno ({', '.join(missing) or 'formato'}; "
                                  f"use roll:<id>[+<id>][/N])")
            continue
        expected = max(0, sum(int(totals[x]) for x in ids)) // (int(div) if div else 1)
        value = op.get("value")
        if op.get("op") == "inc" and isinstance(value, (int, float)) and value < 0 and abs(value) < expected \
                and _staged_value(c, op) == 0:
            continue  # parou em 0: o excesso se perde
        if op.get("op") != "inc" or not isinstance(value, (int, float)) or abs(value) != expected:
            rep.error("ROLL_REF", f"{where}: grava {value!r}, mas '{reason}' rolou {expected} (o dado nunca sai da imaginação; "
                                  f"só um recurso que para em 0 grava menos)")


def _check_laws(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Onde o tema é crime (rules/laws.json, world/table_rules.json), o ato exige evento crime no mesmo turno."""
    from .sm_rules import law_status

    laws = c.universe.rules("laws").get("themes", {}) if (c.universe.root / "rules" / "laws.json").exists() else {}
    has_crime = any(e.get("type") == "crime" for e in turn.get("events", []) or [])
    for theme, t in laws.items():
        conds = set(t.get("conditions", []))
        acts: list[tuple[str, str]] = []
        for rel, before in originals.items():
            after = c.load(rel, None)
            if rel.startswith("entities/characters/") and isinstance(after, dict):
                old = {x.get("id") for x in (before or {}).get("conditions", []) or [] if isinstance(x, dict)}
                new = {x.get("id") for x in after.get("conditions", []) or [] if isinstance(x, dict)}
                if (new - old) & conds:
                    acts.append((after.get("location"), f"{after.get('id')} sob {', '.join(sorted((new - old) & conds))}"))
                elif new & conds and before and before.get("location") != after.get("location") \
                        and law_status(c, theme, before.get("location"))[0] != "crime":
                    acts.append((after.get("location"), f"{after.get('id')} levado sob {', '.join(sorted(new & conds))} para onde é crime"))
            if rel == "world/prices.json" and isinstance(after, dict):
                n = len((before or {}).get("practiced", []) or [])
                for p in (after.get("practiced") or [])[n:]:
                    if t.get("price_tag") in (p.get("tags") or []):
                        acts.append((p.get("region"), f"venda de {p.get('item')}"))
        for loc, what in acts:
            status, source = law_status(c, theme, loc)
            if status == "crime" and not has_crime:
                rep.error("CRIME_UNRECORDED", f"{what} em {loc}: {theme} é crime ali ({source}) — registre o evento type crime "
                                              f"(testemunhas, rumor, lei) no mesmo turno")


def _seal_owners(doc: dict | None) -> dict[str, str]:
    return {x["id"]: x.get("owner") for x in (doc or {}).get("conditions", []) or []
            if isinstance(x, dict) and x.get("id") and "owner" in x}


def _check_seal_transfers(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Quem detém o selo manda na pessoa (L-CULT): a venda passa o owner ao comprador no mesmo turno, e dono trocado
    sem venda nem evento com o novo dono é mudança só narrada (rules/laws.json#transfer; AGENTS.md §4)."""
    sales: dict[str, dict] = {}
    if "world/prices.json" in originals:
        n = len((originals["world/prices.json"] or {}).get("practiced", []) or [])
        for p in (c.load("world/prices.json", {}).get("practiced") or [])[n:]:
            if isinstance(p, dict) and p.get("subject"):
                sales[p["subject"]] = p
    for subject, p in sales.items():
        doc = c.load(c.character_path(subject), None)
        buyer = p.get("buyer")
        if doc is None or not buyer or not (c.character(buyer) or c.faction(buyer)):
            continue  # REF do preço praticado (sm_rules._prices) já reprova
        owners = _seal_owners(doc)
        if not owners:
            rep.error("SEAL_OWNER", f"venda de {subject}, que não está sob selo com owner: escravizar e vender são atos "
                                    f"registrados (condição com owner) (rules/laws.json#transfer)")
        elif any(o != buyer for o in owners.values()):
            stale = ", ".join(f"{k}→{o}" for k, o in owners.items() if o != buyer)
            rep.error("SEAL_OWNER", f"{subject} vendido a {buyer}, mas o selo segue com {stale}: a venda passa o owner ao "
                                    f"comprador no mesmo turno (rules/laws.json#transfer)")
    actors = {a for e in turn.get("events", []) or [] for a in (e.get("actors") or [])}
    for rel, before in originals.items():
        if not rel.startswith("entities/characters/") or before is None:
            continue
        after = c.load(rel, None)
        old, new = _seal_owners(before), _seal_owners(after)
        for cond, owner in new.items():
            if cond in old and old[cond] != owner and (after or {}).get("id") not in sales and owner not in actors:
                rep.error("SEAL_OWNER", f"{(after or {}).get('id')}: {cond} passou de {old[cond]} para {owner} sem venda "
                                        f"(preço praticado com subject/buyer) nem evento com o novo dono (rules/laws.json#transfer)")


def _in_place(c: Campaign, region: str | None, loc: str | None) -> bool:
    return bool(region and loc) and (region in c.location_chain(loc) or loc in c.location_chain(region) or region == loc)


def _place_sourced(c: Campaign, turn: dict, region: str, public: bool = False, name: str | None = None) -> bool:
    """Algo aconteceu ali neste turno (evento; com testemunhas se ``public``) ou a notícia chegou (rumor nascido neste
    turno na cadeia da região ou já entregue a ela) — SM §28: fama viaja por boca, nunca por decreto. O rumor só conta
    para o nome por que conhece o PC ('as'; None é o nome verdadeiro): o do Wyn não sobe a fama do herdeiro."""
    for e in turn.get("events", []) or []:
        if (e.get("witnesses") or not public) and _in_place(c, region, e.get("location")):
            return True
    if any(_in_place(c, region, r.get("origin")) for r in turn.get("rumors", []) or [] if r.get("as") == name):
        return True
    chain = set(c.location_chain(region)) | {region}
    renamed = {r["rumor"]: r.get("as") for r in turn.get("rumors", []) or [] if r.get("rumor")}  # marcados neste turno
    return any(chain & set(r.get("delivered") or []) for r in c.load("world/rumors.json", {"rumors": []}).get("rumors", [])
               if not r.get("retracted") and renamed.get(r.get("id"), r.get("as")) == name)


def _check_fame_and_devotion(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Renome e reputação mudam por feito no lugar ou rumor que chegou (SM §28); devoção sobe devagar e por cena
    pública, lenda ou estação (SM §30-C) — rules/social.json#fame.sourcing, rules/domain.json#popular_sentiment.devotion."""
    if ((turn.get("intent") or {}).get("type") or "").startswith("creation."):
        return
    if "world/fame.json" in originals and not any(r.startswith("sete_potencias:") for r in _reasons_for(turn, "world/fame.json")):
        before = {(n, loc): rec for n, loc, rec in fame_records(originals["world/fame.json"] or {})}
        for name, region, rec in fame_records(c.load("world/fame.json", {})):
            b = before.get((name, region)) or {"renome": 0, "reputacao": 50}
            grew = int(rec.get("renome", 0) or 0) > int(b.get("renome", 0) or 0)
            if (grew or rec.get("reputacao") != b.get("reputacao", 50)) and not _place_sourced(c, turn, region, name=name):
                rep.error("FAME_UNSOURCED", f"fama em {region}{f' (como {name})' if name else ''} muda sem feito ali nem rumor que tenha "
                                            f"chegado: fama viaja por boca, local em dias, regional em meses (SM §28; exceção: reason "
                                            f"sete_potencias:<assento>)")
    dev = c.universe.rules("domain").get("popular_sentiment", {}).get("devotion", {})
    step = int(dev.get("max_step_per_turn", 100))
    for rel, before in originals.items():
        if not rel.startswith("world/domains/") or not before:
            continue
        after = c.load(rel, {}) or {}
        season = any(e.get("domain") == after.get("id") for e in turn.get("events", []) or [])
        old = before.get("sentimento") or {}
        for region, sent in (after.get("sentimento") or {}).items():
            if region not in old:
                continue
            delta = int(sent.get("devocao", 0) or 0) - int(old[region].get("devocao", 0) or 0)
            if abs(delta) > step:
                rep.error("DEVOTION_JUMP", f"{rel}: devoção em {region} {delta:+d} num turno (máx. ±{step}): amor ao governante "
                                           f"é mais lento que a aprovação (SM §30-C; rules/domain.json#popular_sentiment.devotion)")
            if delta and not season and not _place_sourced(c, turn, region, public=True):
                rep.error("DEVOTION_UNSOURCED", f"{rel}: devoção em {region} muda sem cena pública ali (evento com testemunhas), "
                                                f"lenda que chegou (rumor) nem evento da estação (SM §30-C)")


def _check_treasury(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Fazenda (SM §24, §30-A-2; rules/domain.json#fazenda): tesouro e reservas mudam com causa; emissão exige reserva;
    confiança do banco só cai por causa real."""
    from .sm_rules import bank_reserve_need

    events = bool(turn.get("events"))
    for rel, before in originals.items():
        if not rel.startswith("world/domains/") or not before:
            continue
        after = c.load(rel, {}) or {}
        reasons = _reasons_for(turn, rel)
        b_bank, a_bank = before.get("banco") or {}, after.get("banco") or {}
        moved = [k for k, old, new in (("tesouro_copper", before.get("tesouro_copper"), after.get("tesouro_copper")),
                                       ("banco.reservas_copper", b_bank.get("reservas_copper", 0), a_bank.get("reservas_copper", 0)))
                 if old != new]
        if moved and not reasons:
            rep.error("TREASURY_UNSOURCED", f"{rel}: {', '.join(moved)} muda sem reason (domain_season:, banco:, causa:, tributo:…) — "
                                            f"ouro não nasce de decreto (SM §24, §30-A-2)")
        if not isinstance(a_bank, dict) or not a_bank:
            continue
        b_out = int((b_bank.get("moeda") or {}).get("emitido_copper", 0) or 0) + int(b_bank.get("depositos_copper", 0) or 0)
        a_out = int((a_bank.get("moeda") or {}).get("emitido_copper", 0) or 0) + int(a_bank.get("depositos_copper", 0) or 0)
        if a_out > b_out and int(a_bank.get("reservas_copper", 0) or 0) < bank_reserve_need(a_bank):
            rep.error("BANK_RESERVE", f"{rel}: notas/depósitos sobem para {a_out} com reservas {a_bank.get('reservas_copper')} < "
                                      f"{bank_reserve_need(a_bank)} (reserva_minima × emitido+depósitos; rules/domain.json#fazenda)")
        b_conf, a_conf = b_bank.get("confianca"), a_bank.get("confianca")
        if isinstance(b_conf, int) and isinstance(a_conf, int) and a_conf < b_conf:
            mismanaged = int(b_bank.get("reservas_copper", 0) or 0) < bank_reserve_need(b_bank)
            if not any(r.startswith("causa:") for r in reasons) or not (events or mismanaged):
                rep.error("BANK_RUN_UNCAUSED", f"{rel}: confiança do banco {b_conf}→{a_conf} sem reason 'causa:<…>' e causa real "
                                               f"(evento no turno ou reserva já abaixo do mínimo) — nunca punição por prosperar (SM §30-A-2)")


def _check_quest_scale(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Quest de guilda concluída sem dado do PC só é automática pela arte que fica 2+ ranks acima do rank da quest
    (SM §34; achado klein_caelwyn T000143: "PC Santo, 2+ acima" de quest C, que é Avançado, 1 rank abaixo)."""
    u = c.universe
    pc = c.meta.get("player_character")
    if any(r.get("actor") == pc for r in turn.get("rolls") or []) or any(r.get("caster") == pc for r in turn.get("casts") or []):
        return
    ab = (c.character(pc) or {}).get("abilities") or {}
    arts = dict(ab.get("disciplines") or {})
    if (ab.get("sword") or {}).get("rank"):
        arts["espada"] = ab["sword"]["rank"]
    gap = int(u.rules("ranks")["scale_resolution"]["narrative_if_rank_diff_at_least"])
    for rel, before in originals.items():
        q = c.load(rel, {}) if rel.startswith("quests/") else {}
        if q.get("status") != "completed" or (before or {}).get("status") == "completed" or q.get("rank") not in u.guild_ranks:
            continue
        task = R.guild_rank_as_rank(u, q["rank"])
        diff = {a: u.rank_index(r) - u.rank_index(task) for a, r in arts.items()}
        auto = [a for a, d in diff.items() if d >= gap]
        how = q.get("resolved_by")  # a arte que resolveu, ou "sem_resistencia" (gm/dice_and_oracle.md, "Quando NÃO rolar")
        if how == "sem_resistencia" or how in auto or (not how and diff and len(auto) == len(diff)) or _rolled_elsewhere(c, turn, pc, how):
            continue
        said = f"{how} {arts[how]} fica {diff[how]:+d}" if how in diff else ("sem 'resolved_by'" if not how else f"'{how}' não é arte da ficha "
                                                                             "nem dado conferido")
        rep.warn("QUEST_SCALE", f"{q.get('id')} ({q['rank']} = {task}) concluída sem dado do PC ({said}): só é automática pela arte "
                                f"{gap}+ ranks acima ({', '.join(f'{a} {arts[a]}' for a in auto) or 'nenhuma'}), gravada em "
                                f"resolved_by; com outra arte, role check --vs-rank {task}; o PC rolou antes: \"dado:T…[,T…]\"; "
                                f"aliados rolaram neste turno: \"aliados\"; sem resistência real, \"sem_resistencia\" "
                                f"(rules/ranks.json#scale_resolution)")


def _rolled_elsewhere(c: Campaign, turn: dict, pc: str, how) -> bool:
    """A quest decidida com dado fora do turno que a fecha (achado do Grok Bot, dante_silverhawk T000099): 'aliados' = quem
    fecha rolou neste turno; 'dado:T…' = turnos aplicados em que o PC rolou."""
    by = lambda t, who: any(r.get("actor") == who for r in t.get("rolls") or []) or any(r.get("caster") == who for r in t.get("casts") or [])  # noqa: E731
    if how == "aliados":
        return any(r.get("actor") not in (None, pc) for r in turn.get("rolls") or []) or \
            any(r.get("caster") not in (None, pc) for r in turn.get("casts") or [])
    if not (isinstance(how, str) and how.startswith("dado:")):
        return False
    ids = [t.strip() for t in how[5:].split(",") if t.strip()]
    olds = [c.load(f"turns/{t}.json", {}) if re.fullmatch(r"T\d{6}", t) else {} for t in ids]
    return bool(ids) and all(o.get("status") == "applied" and by(o, pc) for o in olds)


def _check_population(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Gente não aparece por decreto (SM §30, §24-A): migração respeita semanas e meses; sem causa, só crescimento orgânico."""
    rules = c.universe.rules("domain").get("population_attraction", {})
    if ((turn.get("intent") or {}).get("type") or "").startswith("creation."):
        return
    for rel, before in originals.items():
        if not rel.startswith("world/domains/") or not before:
            continue
        after = c.load(rel, {}) or {}
        old, new = int(before.get("populacao", 0) or 0), int(after.get("populacao", 0) or 0)
        if new <= old or old <= 0:
            continue
        share = (new - old) / old
        reasons = _reasons_for(turn, rel)
        migr = [r.split(":", 1)[1] for r in reasons if r.startswith("migracao:")]
        if migr:
            camp = (after.get("campanhas_atracao") or {}).get(migr[0])
            if not isinstance(camp, dict):
                rep.error("REF", f"{rel}: reason migracao:{migr[0]} sem campanha em campanhas_atracao")
                continue
            elapsed = c.today() - int(camp.get("inicio_day", c.today()))
            if elapsed < int(rules.get("first_migrants_days", 14)) or (share > float(rules.get("wave_share", 0.1))
                                                                      and elapsed < int(rules.get("wave_days", 60))):
                rep.error("ATTRACTION_TOO_FAST", f"{rel}: +{share:.0%} de gente {elapsed} dia(s) após a campanha {migr[0]}: primeiros migrantes em "
                                                 f"semanas, onda em meses — nunca instantâneo (SM §30)")
        elif not any(":" in r for r in reasons) and share > float(rules.get("organic_share_per_turn", 0.02)):
            rep.error("POPULATION_JUMP", f"{rel}: população {old}→{new} (+{share:.0%}) sem causa (migracao:, conquista:, crescimento:) — "
                                         f"crescimento orgânico é lento (SM §30)")


def _dying_saves(doc: dict | None) -> dict | None:
    for cond in (doc or {}).get("conditions", []) or []:
        if isinstance(cond, dict) and cond.get("id") == "morrendo":
            return {"successes": 0, "failures": 0, **(cond.get("saves") or {})}
    return None


def _check_death_saves(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Teste de morte rolado entra na ficha: +1 sucesso ou +1 falha em conditions[morrendo].saves (checks.json#death_saves)."""
    want: dict[str, dict] = {}
    for roll in turn.get("rolls", []) or []:
        if roll.get("death_save"):
            w = want.setdefault(roll.get("actor"), {"successes": 0, "failures": 0, "nat20": False})
            if roll.get("degree") in ("success", "critical_success"):
                w["successes"] += 1
            else:
                w["failures"] += 1
            w["nat20"] = w["nat20"] or roll.get("kept") == 20
    for actor, w in want.items():
        rel = f"entities/characters/{actor}.json"
        before = _dying_saves(originals.get(rel) if rel in originals else c.load(rel, {}))
        if before is None:
            rep.error("DEATH_SAVE", f"teste de morte de {actor}, que não está 'morrendo' (gm/combat.md §3)")
            continue
        after_doc = c.load(rel, {})
        after = _dying_saves(after_doc)
        conds = {x.get("id") for x in after_doc.get("conditions", []) or [] if isinstance(x, dict)}
        if after is None and (after_doc.get("status") == "dead" or "estabilizado" in conds
                              or int(((after_doc.get("stats") or {}).get("hp") or {}).get("current", 0)) >= 1):
            continue  # saiu de 'morrendo' no mesmo turno: morto, estabilizado ou de pé
        if w["nat20"] and int(((after_doc.get("stats") or {}).get("hp") or {}).get("current", 0)) >= 1:
            continue  # 20 natural: recupera 1 PV (checks.json#death_saves)
        expected = {k: before[k] + w[k] for k in ("successes", "failures")}
        got = {k: (after or {}).get(k) for k in ("successes", "failures")}
        if got != expected:
            rep.error("DEATH_SAVE", f"{actor}: teste de morte rolado não registrado — conditions[id=morrendo].saves deveria ser "
                                    f"{expected}, está {got} (checks.json#death_saves)")


def _staged_value(c: Campaign, op: dict):
    try:
        doc = c.load(safe_rel(op.get("file", "")))
        for key in str(op.get("path", "")).split("."):
            doc = doc[key]
        return doc
    except (EngineError, KeyError, TypeError):
        return None


# ---------------------------------------------------------------- diais
CONFIG_ENUMS = {"origin": "origin", "starting_power": "starting_power", "travel": "travel",
                "difficulty": "difficulty", "pace": "pace"}


def _apply_config(c: Campaign, turn: dict, rep: Report) -> None:
    cfg = turn.get("config")
    if not cfg:
        return
    itype = (turn.get("intent") or {}).get("type") or ""
    if not (itype.startswith("creation.") or itype == "meta.config"):
        rep.error("CONFIG_LOCKED", "diais só mudam em turno creation.* ou meta.config (pedido do jogador)")
        return
    if not isinstance(cfg, dict):
        rep.error("SCHEMA", "config deve ser objeto")
        return
    dials = c.universe.rules("origins").get("mundo_pleno_dials", {})
    for key, enum in CONFIG_ENUMS.items():
        if key in cfg and dials.get(enum) and cfg[key] not in dials[enum]:
            rep.error("BAD_DIAL", f"config.{key}={cfg[key]!r} fora de {dials[enum]}")
    meta = c.load_copy("campaign.json")
    meta["config"] = _merge_patch(meta.get("config", {}), cfg)
    c.stage("campaign.json", meta)


def _merge_patch(base, patch):
    """JSON Merge Patch (RFC 7396): objeto mescla, null apaga, o resto troca. Antes era raso, e o `set config` de um
    campo do background trocava o background inteiro (achado do Grok Bot, dante_silverhawk T000028)."""
    if not isinstance(patch, dict):
        return copy.deepcopy(patch)
    out = dict(base) if isinstance(base, dict) else {}
    for key, value in patch.items():
        if value is None:
            out.pop(key, None)
        else:
            out[key] = _merge_patch(out.get(key), value)
    return out


# ---------------------------------------------------------------- operações
def _apply_ops(c: Campaign, turn: dict, rep: Report, perms: dict) -> dict[str, object]:
    originals: dict[str, object] = {}
    for i, op in enumerate(turn.get("state_changes", []) or []):
        where = f"state_changes[{i}]"
        try:
            rel = safe_rel(op.get("file", ""))
        except EngineError as exc:
            rep.error(exc.code, f"{where}: {exc.message}")
            continue
        if not rel.endswith(".json"):
            rep.error("BAD_PATH", f"{where}: só arquivos .json de estado")
            continue
        if str(op.get("by", "")).startswith("narrator"):
            rep.error("NARRATOR_WRITE", f"{where}: o narrador nunca altera o estado")
            continue
        reason = perm_check(op.get("by"), rel, perms) if op.get("by") else "operação sem 'by'"
        if reason:
            rep.error("PERMISSION", f"{where}: {reason}")
            continue
        try:
            if op.get("op") == "create":
                if c.exists(rel):
                    rep.error("EXISTS", f"{where}: {rel} já existe")
                    continue
                if not isinstance(op.get("value"), dict):
                    rep.error("BAD_OP", f"{where}: create exige objeto em 'value'")
                    continue
                originals.setdefault(rel, None)
                c.stage(rel, copy.deepcopy(op["value"]))
            else:
                doc = c.load_copy(rel)
                originals.setdefault(rel, copy.deepcopy(doc))
                new, _, _ = apply_op(doc, op)
                c.stage(rel, new)
        except EngineError as exc:
            rep.error(exc.code, f"{where}: {exc.message}")
    return originals


def _reasons_for(turn: dict, rel: str) -> list[str]:
    return [str(op.get("reason", "")) for op in turn.get("state_changes", []) or [] if op.get("file") == rel and op.get("reason")]


def _pc_promises_with(c: Campaign, actors) -> list[str]:
    """Promessas abertas (memory/persistent.json, kind promise) que citam o PC e um dos lados, pelo id em related ou pelo
    primeiro nome no texto (na klein, metade das promessas tem related vazio): "M0012 «…»"."""
    def cited(x: str, m: dict) -> bool:
        name = (((c.character(x) or {}).get("profile") or {}).get("name") or "").split()
        return x in (m.get("related") or []) or bool(name and re.search(rf"\b{re.escape(name[0])}\b", m.get("text") or ""))

    pc = c.meta.get("player_character")
    return [f"{m.get('id')} «{(m.get('text') or '')[:80]}»" for m in c.load("memory/persistent.json", {}).get("items", [])
            if m.get("kind") == "promise" and m.get("status") == "open" and cited(pc, m) and any(cited(a, m) for a in actors or [])]


def _check_file_invariants(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    u = c.universe
    intent_type = (turn.get("intent") or {}).get("type") or ""
    for rel, before in originals.items():
        after = c.load(rel)
        reasons = _reasons_for(turn, rel)
        if rel == "agent_state/world.json":  # o repetido de antes fica; o novo não (achado klein_caelwyn T000211)
            ids = [[s.get("id") for s in (d or {}).get("scheduled") or [] if isinstance(s, dict)] for d in (before, after)]
            new = sorted({i for i in ids[1] if i and ids[1].count(i) > max(1, ids[0].count(i))})
            if new:
                rep.error("SCHEDULED_DUP_ID", f"{rel}: {', '.join(new)} já existe em scheduled; o agendado novo leva o id do "
                                              f"engine (turn add schedule …), não um escrito à mão")
            old = {s.get("id") for s in (before or {}).get("scheduled") or [] if isinstance(s, dict)}
            past = [f"{s.get('id')} (day {s.get('day')})" for s in (after or {}).get("scheduled") or [] if isinstance(s, dict)
                    and s.get("id") not in old and isinstance(s.get("day"), int) and s["day"] < c.today()]
            if past:  # o day é absoluto: o 14 escrito à mão venceu no tick seguinte (achado do Grok Bot, dante T000116, SCH0018)
                rep.error("SCHEDULED_PAST", f"{rel}: {', '.join(past)} antes de hoje ({c.today()}): o day é o dia absoluto; "
                                            f"turn add schedule +N|<data> converte")
            for s in (after or {}).get("scheduled") or []:
                problem = contest_issue(c, s["contest"], (s.get("event") or {}).get("actors"))                     if isinstance(s, dict) and s.get("contest") and s.get("id") not in old else None
                if problem:
                    rep.error("CONTEST_SCHEDULE", f"{rel}: {s.get('id')}: {problem}")
                elif isinstance(s, dict) and s.get("contest") and not s.get("stake") and s.get("id") not in old:
                    word = _pc_promises_with(c, (s.get("event") or {}).get("actors"))
                    if word:  # decisão do autor, 2026-10-23 (com o Grok Bot): o GM julga se a disputa toca a palavra do PC
                        rep.warn("CONTEST_PC_WORD", f"{rel}: {s.get('id')}: o PC tem palavra empenhada com um dos lados "
                                                    f"({'; '.join(word)}): se a disputa a toca, ela não se rola sem ele "
                                                    f"(schedule … --stake \"<o que ele tem em jogo>\"; rules/social.json#npc_contest)")
        if rel.startswith("entities/characters/") and isinstance(after, dict):
            b = before or {}
            # mana trava na maturação (SM §18, MT-CAN-02)
            bmax = ((b.get("stats") or {}).get("mana") or {}).get("max")
            amax = ((after.get("stats") or {}).get("mana") or {}).get("max")
            if before is not None and isinstance(bmax, (int, float)) and isinstance(amax, (int, float)) and amax > bmax:
                age = c.age_of(after)
                traits = {t.get("id") for t in (after.get("abilities") or {}).get("traits", []) if isinstance(t, dict)}
                by_trait = any(r.startswith("trait:") and r.split(":", 1)[1] in traits for r in reasons)
                if (age is None or age >= u.maturation_age()) and not by_trait:
                    rep.error("MANA_LOCKED", f"{rel}: mana máxima não cresce após a maturação ({u.maturation_age()} anos) sem traço registrado (SM §18)")
            # Santo+ sobe por feito de demonstração; tutor é bônus (SM §36, rules/progression.json#tutor);
            # rank inválido fica para o validador (BAD_RANK)
            santo = u.rank_index("santo")
            ab_new, ab_old = after.get("abilities") or {}, b.get("abilities") or {}
            promotions = [(d, r, (ab_old.get("disciplines") or {}).get(d)) for d, r in (ab_new.get("disciplines") or {}).items()]
            promotions.append(("espada", (ab_new.get("sword") or {}).get("rank"), (ab_old.get("sword") or {}).get("rank")))
            # /retcon aprovado corrige a ficha: 'retcon:<motivo>' dispensa o feito (como em DEATH_PERMANENT)
            by_retcon = intent_type.startswith("meta.retcon") and any(r.startswith("retcon:") for r in reasons)
            for disc, rank, old in promotions:
                new_i, old_i = _rank_or_none(u, rank), _rank_or_none(u, old)
                if before is not None and new_i is not None and new_i >= santo and new_i > (old_i or 0) and not by_retcon:
                    _check_promotion(c, rep, rel, reasons, disc, rank)
            # rank de guilda: contagem do SM §22 ou decisão de um NPC da guilda (guild.json#promotion.fast_track)
            if before is not None and not intent_type.startswith(("creation.", "meta.retcon")):
                _check_guild_promotion(c, rep, rel, b.get("guild") or {}, after.get("guild") or {}, reasons)
            # título é concedido, nunca autoproclamado (SM §29)
            if before is not None and not intent_type.startswith("creation."):
                old_titles = {json.dumps(t, sort_keys=True, ensure_ascii=False) for t in b.get("titles", []) or []}
                for t in after.get("titles", []) or []:
                    if json.dumps(t, sort_keys=True, ensure_ascii=False) in old_titles:
                        continue
                    granted = any(r.split(":", 1)[0] in ("concedido", "conquista") and c.entity_exists(r.split(":", 1)[1].strip())
                                  for r in reasons if ":" in r)
                    if not granted:
                        label = t.get("name") if isinstance(t, dict) else t
                        rep.error("TITLE_UNGRANTED", f"{rel}: título '{label}' sem reason 'concedido:<quem concede>' ou "
                                                     f"'conquista:<domínio|local>' existente — título se recebe, não se proclama (SM §29)")
            # Herança: o estágio destravado só sobe por marco do nível pedido (SM XI-5); /retcon aprovado corrige sem marco
            # (achado do Grok Bot, dante_silverhawk T000110: a reclassificação aprovada levou um marco que não houve)
            if before is not None and not intent_type.startswith("creation.") and not by_retcon:
                _check_release_unlock(c, rep, rel, b, after, reasons)
            # relógio de treino só anda pelo dado, e o marco gasto sai dos pendentes (rules/progression.json#training_clock)
            if before is not None and not intent_type.startswith(("creation.", "meta.retcon")):
                _check_training(c, rep, rel, turn, b, after)
                # técnica nova entra com mecânica que o engine lê e com origem (rules/swordsmanship.json#technique_mechanics)
                known = {t.get("name") for t in (b.get("abilities") or {}).get("techniques", []) or [] if isinstance(t, dict)}
                for t in (after.get("abilities") or {}).get("techniques", []) or []:
                    missing = technique_issues(c, t)[1] if isinstance(t, dict) and t.get("name") not in known else []
                    if missing:
                        rep.error("TECHNIQUE_INCOMPLETE", f"{rel}: técnica nova '{t.get('name')}': {'; '.join(missing)} "
                                                          f"(rules/swordsmanship.json#technique_mechanics)")
            # morte é permanente (SM §1, §15)
            if b.get("status") == "dead" and after.get("status") != "dead":
                if not any(r.startswith(("ressurreicao:", "retcon:")) for r in reasons):
                    rep.error("DEATH_PERMANENT", f"{rel}: morto não volta sem 'ressurreicao:<cura rank deus>' ou /retcon (SM §15)")
        if rel.startswith("world/domains/") and isinstance(after, dict):
            old = {m.get("npc") for m in (before or {}).get("ministros", []) or []}
            for m in after.get("ministros", []) or []:
                if m.get("npc") and m["npc"] not in old and c.character(m["npc"]) and not _appeared_before(c, m["npc"], turn["turn"]):
                    rep.error("MINISTER_UNINTRODUCED", f"{rel}: {m['npc']} assume a pasta {m.get('pasta')} sem ter sido apresentado em cena "
                                                       f"antes (SM §30-A: processo, não decreto — uma cena com ele primeiro)")
        if rel.startswith("relationships/") and before is not None and isinstance(after, dict) \
                and not intent_type.startswith(("creation.", "time.", "meta.retcon")):
            _check_bond_steps(c, rep, rel, before, after)
        if rel.startswith("relationships/") and intent_type.startswith("time.") and isinstance(after, dict):
            old_edges = {e.get("to"): e.get("bond", 0) for e in (before or {}).get("edges", [])}
            for e in after.get("edges", []):
                if int(e.get("bond", 0)) > int(old_edges.get(e.get("to"), 0)):
                    rep.error("BOND_IN_SKIP", f"{rel}: vínculo com {e.get('to')} não sobe em time skip (SM §32)")


def _check_training(c: Campaign, rep: Report, rel: str, turn: dict, before: dict, after: dict) -> None:
    """Relógio = o de antes + as semanas roladas neste turno (engine train) − os marcos gastos com 'treino:<arte>'."""
    u = c.universe
    cid = after.get("id")
    ops_here = [o for o in turn.get("state_changes", []) or [] if o.get("file") == rel]
    old_tech = {t.get("name") for t in (before.get("abilities") or {}).get("techniques", []) or [] if isinstance(t, dict)}
    spent: dict[str, int] = {}
    for o in ops_here:  # +1 atributo por marco
        art = str(o.get("reason") or "").removeprefix("treino:") if str(o.get("reason") or "").startswith("treino:") else None
        if art and o.get("op") == "inc" and str(o.get("path", "")).startswith("stats.attributes.") and isinstance(o.get("value"), int):
            spent[art] = spent.get(art, 0) + max(0, o["value"])
    for t in (after.get("abilities") or {}).get("techniques", []) or []:  # técnica nova com origem no treino
        if isinstance(t, dict) and t.get("name") not in old_tech and str(t.get("source") or "").startswith("treino:"):
            art = t["source"].removeprefix("treino:")
            spent[art] = spent.get(art, 0) + 1
    b_clocks, a_clocks = ({a: v.get("clock") for a, v in (doc.get("training") or {}).items() if isinstance(v, dict)} for doc in (before, after))
    rolls = [r for r in turn.get("rolls", []) or [] if r.get("actor") == cid and isinstance(r.get("training"), dict)]
    arts = set(spent) | {a for a in set(b_clocks) | set(a_clocks) if b_clocks.get(a) != a_clocks.get(a)} | {r["training"].get("art") for r in rolls}
    for art in sorted(a for a in arts if a):
        clock = b_clocks.get(art) or {}
        mod = R.training_mod(u, before, art)[0]
        for r in (r for r in rolls if r["training"].get("art") == art):
            if r["training"].get("weekly_mod") != mod:
                rep.error("TRAINING_CLOCK", f"{rel}: rolagem de treino em {art} com modificador {r['training'].get('weekly_mod')} ≠ {mod} da ficha")
            dice = r.get("dice") or []
            factors = R.training_yield(u, before, int(r["training"].get("from_day", c.today())), len(dice),
                                       tutor=bool(r["training"].get("tutor")))[0]
            clock = R.training_advance(u, clock, dice, mod, factors)
        expected = {"progress": int(clock.get("progress", 0)), "marcos": int(clock.get("marcos", 0)),
                    "pendentes": int(clock.get("pendentes", 0)) - spent.get(art, 0)}
        got = {k: int((a_clocks.get(art) or {}).get(k, 0)) for k in expected}
        if expected["pendentes"] < 0:
            rep.error("TRAINING_SPEND", f"{rel}: {spent[art]} marco(s) de treino em {art} gastos sem marco pendente "
                                        f"(o relógio fecha marco pelo engine train; rules/progression.json#training_clock)")
        elif got != expected:
            rep.error("TRAINING_CLOCK", f"{rel}: training.{art}.clock = {got}, mas o dado e os gastos dão {expected} — o relógio anda só "
                                        f"pelo engine train, e cada marco gasto ('treino:{art}') baixa 1 pendente no mesmo turno "
                                        f"(rules/progression.json#training_clock)")


def _check_release_unlock(c: Campaign, rep: Report, rel: str, before: dict, after: dict, reasons: list[str]) -> None:
    from .magic import RELEASES

    stages = c.universe.rules("origins")["origins"]["heritage"]["release_stages"]
    old = {p.get("name"): p.get("stage") for p in (before.get("abilities") or {}).get("heritage", []) or [] if isinstance(p, dict)}
    tiers = {r.split(":")[1] for r in reasons if r.startswith("marco:") and r.count(":") >= 2 and r.split(":", 2)[2]}
    for p in (after.get("abilities") or {}).get("heritage", []) or []:
        new = p.get("stage") if isinstance(p, dict) else None
        if new not in RELEASES:
            continue
        prev = old.get(p.get("name"), "contida")
        if RELEASES.index(new) > RELEASES.index(prev if prev in RELEASES else "contida"):
            need = stages[new].get("unlock_milestones", [])
            if not tiers & set(need):
                rep.error("RELEASE_UNLOCK", f"{rel}: {p.get('name')} {prev} → {new} exige reason 'marco:<{'|'.join(need)}>:<feito>' "
                                            f"({stages[new].get('unlock')}; SM XI-5, §36)")
    # traço travado até um marco (traits[].locked_until, achado do Grok Bot dante_silverhawk T000005): a trava sai pelo marco
    order = [k for k, v in c.universe.rules("progression")["milestones"].items() if isinstance(v, list)]
    now = {t.get("id"): t for t in (after.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)}
    for t in (before.get("abilities") or {}).get("traits", []) or []:
        lock = str(t.get("locked_until") or "") if isinstance(t, dict) else ""
        if not lock or t.get("id") not in now or now[t["id"]].get("locked_until"):
            continue
        tier = lock.split(":")[-1]
        need = order[order.index(tier):] if tier in order else order
        if not tiers & set(need):
            rep.error("TRAIT_LOCKED", f"{rel}: {t['id']} destrava ({lock}) só com reason 'marco:<{'|'.join(need)}>:<feito>'")


def _check_patron_hidden(c: Campaign, turn: dict, rep: Report) -> None:
    """Só o PC vê o patrono (rules/origins.json#patron.dials.visibility): evento em que ele age não tem outra testemunha,
    a não ser quem o jogador já escolheu mostrar (config.patron.revealed_to, um marco)."""
    meta = c.load("campaign.json")
    patron = (meta.get("config") or {}).get("patron")
    if not isinstance(patron, dict) or not patron.get("id"):
        return
    shown = {r.get("id") for r in patron.get("revealed_to") or [] if isinstance(r, dict)}
    for i, e in enumerate(turn.get("events", []) or []):
        if patron["id"] in (e.get("actors") or []):
            others = (set(e.get("witnesses") or []) | set(e.get("actors") or [])) - {patron["id"], meta.get("player_character")} - shown
            if others:
                rep.error("PATRON_HIDDEN", f"events[{i}]: {', '.join(sorted(others))} veria(m) {patron['id']}, que só o PC vê; mostrá-lo é "
                                           f"marco a pedido do jogador (config.patron.revealed_to; rules/origins.json#patron.dials.visibility)")


def _check_blessing_stage(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Estágio de bênção sobe 1 por recompensa 'Bênção que cresce' com o id do traço (rules/rewards.json#categories.bencao_melhoria)."""
    grants = [((e.get("reward") or {}).get("item")) for e in turn.get("events", []) or []
              if (e.get("reward") or {}).get("category") == "bencao_melhoria"]
    for rel, before in originals.items():
        if not rel.startswith("entities/characters/") or not isinstance(before, dict):
            continue
        old = {t.get("id"): t.get("stage") for t in (before.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)}
        for t in (c.load(rel, {}).get("abilities") or {}).get("traits", []) or []:
            if not isinstance(t, dict) or t.get("id") not in old or not isinstance(t.get("stage"), int):
                continue
            rise = t["stage"] - int(old[t["id"]] or 1)
            if rise > grants.count(t["id"]):
                rep.error("BLESSING_STAGE", f"{rel}: {t['id']} sobe {rise} estágio(s) com {grants.count(t['id'])} recompensa(s) "
                                            f"'bencao_melhoria' com item '{t['id']}' (rules/rewards.json#categories.bencao_melhoria)")


def _check_absorption(c: Campaign, turn: dict, rep: Report) -> None:
    """Absorção (rules/origins.json#origins.heritage.absorption): inc em stats.mana.current com reason 'absorcao:<traço>',
    só com traço mana_absorb; o dia (relógio) não passa de um descanso leve × mana máxima."""
    def absorbed(t: dict) -> list[dict]:
        return [o for o in t.get("state_changes") or [] if str(o.get("reason") or "").startswith("absorcao:")]

    ops = absorbed(turn)
    if not ops:
        return
    u = c.universe
    frac = float(u.rules("magic")["recovery"]["light_rest"])
    day = (turn.get("clock_before") or {}).get("absolute_day")
    earlier = [o for rel in c.listdir("turns") for t in [c.load(rel, {})] if t.get("status") == "applied"
               and (t.get("clock_before") or {}).get("absolute_day") == day for o in absorbed(t)]
    for rel in sorted({o.get("file") for o in ops}):
        ch = c.load(rel, {}) or {}
        mine = [o for o in ops if o.get("file") == rel]
        traits = {t.get("id"): t for t in (ch.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)}
        if any(o.get("op") != "inc" or o.get("path") != "stats.mana.current" or not isinstance(o.get("value"), int)
               or not R.trait_mechanics(u, traits.get(o["reason"].split(":", 1)[1]) or {}).get("mana_absorb") for o in mine):
            rep.error("ABSORB_CAP", f"{rel}: absorção é inc inteiro em stats.mana.current com reason 'absorcao:<traço com "
                                    f"mechanics.mana_absorb>' (rules/origins.json#origins.heritage.absorption)")
            continue
        cap = int(frac * int(((ch.get("stats") or {}).get("mana") or {}).get("max", 0) or 0))
        total = sum(o["value"] for o in mine) + sum(int(o.get("value") or 0) for o in earlier if o.get("file") == rel)
        if total > cap:
            rep.error("ABSORB_CAP", f"{rel}: {total} de mana absorvida no dia > {cap} (um descanso leve: {frac:g} × mana máxima; "
                                    f"rules/origins.json#origins.heritage.absorption)")


def _check_heritage_release(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Liberação total cobra o esgotamento no mesmo turno; liberação vista vira fama de anomalia (SM XI-5)."""
    stages = c.universe.rules("origins")["origins"]["heritage"]["release_stages"]
    witnessed = any(set(e.get("witnesses") or []) - set(e.get("actors") or []) for e in turn.get("events", []) or [])
    for i, rec in enumerate(turn.get("casts", []) or []):
        stage = stages.get(rec.get("release") or "", {})
        cond = stage.get("exhaustion_condition")
        if cond:
            conds = {x.get("id") for x in (c.load(c.character_path(rec.get("caster", "")), {}) or {}).get("conditions", []) or []
                     if isinstance(x, dict)}
            if cond not in conds:
                rep.error("RELEASE_EXHAUSTION", f"casts[{i}]: liberação total de {rec.get('heritage_power')} sem a condição '{cond}' "
                                                f"no caster — o preço que mantém o drama (SM XI-5)")
        if stage.get("witnesses_fame") and witnessed and "world/fame.json" not in originals:
            rep.error("HERITAGE_FAME", f"casts[{i}]: liberação {rec.get('release')} vista por testemunhas sem mudança em world/fame.json "
                                       f"— testemunhas = fama de anomalia (SM XI-5, §28)")
    # o feito de antes da campanha (evento com 'happened', na criação) que destravou o estágio também foi visto: semeia a
    # fama como em jogo (decisão do autor, 2026-10-18; achado do Grok Bot, dante_silverhawk item 8)
    pc = c.meta.get("player_character")
    rel = c.character_path(pc or "")
    seen = any(e.get("happened") and set(e.get("witnesses") or []) - {pc} for e in turn.get("events", []) or [])
    if not (seen and rel in originals and "world/fame.json" not in originals):
        return
    before = {p.get("name"): p.get("stage") for p in ((originals[rel] or {}).get("abilities") or {}).get("heritage", []) or []
              if isinstance(p, dict)}
    rose = [p.get("name") for p in (c.load(rel).get("abilities") or {}).get("heritage", []) or []
            if isinstance(p, dict) and stages.get(p.get("stage") or "", {}).get("witnesses_fame") and before.get(p.get("name")) != p.get("stage")]
    if rose:
        rep.error("HERITAGE_FAME", f"{', '.join(rose)}: o feito de antes que destravou o estágio teve testemunha, e world/fame.json "
                                   f"não muda — grave a fama na região (número proposto pelo GM, aprovado pelo jogador; SM XI-5, §28)")


def _check_bond_steps(c: Campaign, rep: Report, rel: str, before: dict, after: dict) -> None:
    """SM §32: o vínculo sobe por CENA e esfria com aviso — ±1 por turno, com o porquê em history no mesmo turno."""
    step = int(c.universe.rules("social").get("marriage_and_family", {}).get("bond_step_per_turn", 5))
    old = {e.get("to"): e for e in before.get("edges", []) or []}
    for e in after.get("edges", []) or []:
        b = old.get(e.get("to"))
        if b is None or not isinstance(e.get("bond"), int) or not 0 <= e["bond"] <= 5:
            continue  # aresta nova ou fora de 0–5 (BAD_BOND)
        delta = e["bond"] - int(b.get("bond", 0) or 0)
        if abs(delta) > step:
            rep.error("BOND_JUMP", f"{rel}: vínculo com {e.get('to')} {delta:+d} num turno (máx. ±{step}): sobe por cena, esfria com aviso "
                                   f"antes da ruptura (SM §32). Corrigir um número gravado errado é /retcon: turno meta.retcon "
                                   f"aprovado pelo jogador, num turno só")
        if delta and len(e.get("history", []) or []) <= len(b.get("history", []) or []):
            rep.error("BOND_UNSOURCED", f"{rel}: vínculo com {e.get('to')} muda sem linha em history (turn, change, why) — "
                                        f"o porquê fica na ficha de vínculo (SM §32)")


def _check_marriages(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Casamento novo (SM §32): o NPC decide com consentimento, há cerimônia, e quem já está na casa reage."""
    consent_rules = c.universe.rules("social").get("consent", {})
    blocking = set(consent_rules.get("blocking_conditions", []))
    decisions = {d.get("npc"): d for d in turn.get("npc_decisions", []) or []}
    events = turn.get("events", []) or []
    seen = set()
    for rel, before in originals.items():
        if not rel.startswith("relationships/"):
            continue
        after = c.load(rel, {}) or {}
        src = after.get("from")
        old = {e.get("to") for e in (before or {}).get("edges", []) or [] if e.get("conjuge") is not None}
        old_romance = {e.get("to") for e in (before or {}).get("edges", []) or [] if e.get("romance")}
        for e in after.get("edges", []) or []:
            tgt = e.get("to")
            if e.get("romance") and tgt not in old_romance and e.get("conjuge") is None:
                house = [x.get("to") for x in after.get("edges", []) or [] if x.get("conjuge") is not None and x.get("to") != tgt]
                quiet = [x for x in house if (c.character(x) or {}).get("kind") == "npc" and x not in decisions]
                if quiet:
                    rep.warn("JEALOUSY_UNPLAYED", f"{src} começa romance com {tgt} sendo casado(a) com {', '.join(quiet)}: a casa reage "
                                                  f"(ciúme, aprovação, teste) — decida por npc_decisions ou num turno próximo (SM §32)")
            if e.get("conjuge") is None or tgt in old or frozenset((src, tgt)) in seen:
                continue
            seen.add(frozenset((src, tgt)))
            for who in (src, tgt):
                ch = c.character(who) or {}
                if ch.get("kind") != "npc":
                    continue
                conds = {x.get("id") for x in ch.get("conditions", []) or [] if isinstance(x, dict)}
                if conds & blocking or ch.get("status") == "captive":
                    rep.error("CONSENT_IMPOSSIBLE", f"casamento com {who}, sob {', '.join(sorted(conds & blocking)) or 'cativeiro'}: "
                                                    f"não há consentimento possível (policies/content.md §1.3)")
                elif not (decisions.get(who) or {}).get("consent"):
                    rep.error("MARRIAGE_CONSENT", f"casamento com {who} sem npc_decisions dele/dela com consent: true — o NPC decide no "
                                                  f"próprio turno, mesmo em casamento arranjado (SM §32; policies/content.md §1.3)")
            if not any({src, tgt} <= set(ev.get("actors") or []) for ev in events):
                rep.error("MARRIAGE_UNRECORDED", f"casamento {src}–{tgt} sem evento com os dois entre os actors (a cerimônia, o contrato, o rito) (SM §32)")
            for person, newcomer in ((src, tgt), (tgt, src)):
                prior = [x.get("to") for x in (c.load(f"relationships/{person}.json", {}) or {}).get("edges", []) or []
                         if x.get("conjuge") is not None and x.get("to") != newcomer and x.get("to") not in _entering(seen, person)]
                for spouse in prior:
                    if (c.character(spouse) or {}).get("kind") == "npc" and spouse not in decisions:
                        rep.error("HOUSE_REACTION", f"{newcomer} entra na casa de {person} sem a reação de {spouse} (npc_decisions: aprovação, "
                                                    f"teste, veto, ciúme) — nunca só decisão do PC (SM §32)")


def _entering(seen: set, person: str) -> set:
    """Cônjuges que entram NESTE turno (não reagem a si mesmos)."""
    return {x for pair in seen if person in pair for x in pair if x != person}


def _appeared_before(c: Campaign, npc: str, turn_id: str) -> bool:
    """O NPC esteve em cena (ator ou testemunha de evento) num turno anterior a este."""
    for rel in c.listdir("events"):
        for ev in c.load(rel).get("events", []):
            if str(ev.get("turn", "")) < turn_id and npc in (ev.get("actors") or []) + (ev.get("witnesses") or []):
                return True
    return False


def _rank_or_none(u, rank) -> int | None:
    try:
        return u.rank_index(rank)
    except EngineError:
        return None


def _check_guild_promotion(c: Campaign, rep: Report, rel: str, old: dict, new: dict, reasons: list[str]) -> None:
    ranks = c.universe.guild_ranks
    o, n = old.get("rank"), new.get("rank")
    if o not in ranks or n not in ranks or ranks.index(n) <= ranks.index(o):
        return
    if ranks.index(n) - ranks.index(o) > 1:
        rep.error("GUILD_PROMOTION", f"{rel}: guilda {o} → {n} pula rank; a promoção sobe um por vez (rules/guild.json#promotion)")
        return
    rule = c.universe.rules("guild")["promotion"].get(o) or {}
    done = int((old.get("completed") or {}).get(o, 0) or 0)
    if rule.get("quests_of_rank") and (done >= rule["quests_of_rank"] or int(old.get("consecutive", 0) or 0) >= rule.get("or_consecutive", 10 ** 9)):
        return
    by_guild = [r.split(":", 1)[1].split(";")[0].strip() for r in reasons if r.startswith("guilda:")]
    if not any(c.character(npc) for npc in by_guild):
        rep.error("GUILD_PROMOTION", f"{rel}: guilda {o} → {n} sem a contagem ({done}/{rule.get('quests_of_rank', 'avaliação')}) nem "
                                     f"reason 'guilda:<NPC da guilda>' — a guilda promove, o PC não se promove (SM §22)")
    elif done < 1:
        rep.error("GUILD_PROMOTION", f"{rel}: promoção acelerada exige ao menos 1 quest {o} concluída — é o relatório que a guilda leu "
                                     f"(rules/guild.json#promotion.fast_track)")


def _check_promotion(c: Campaign, rep: Report, rel: str, reasons: list[str], discipline: str, rank: str) -> None:
    """Santo+: o feito de demonstração é obrigatório; o tutor, se citado, tem rank acima (é bônus, não porta).
    Uma reason pode juntar os dois: 'marco:<feito>; tutor:<id>'."""
    u = c.universe
    parts = [p.strip() for r in reasons for p in r.split(";")]
    if not any(p.startswith("marco:") and len(p) > len("marco:") for p in parts):
        rep.error("PROMOTION_FEAT", f"{rel}: {discipline} → {rank} exige reason 'marco:<feito de demonstração>' "
                                    f"(SM §36; o tutor dá vantagem no teste do feito, não o substitui)")
    for p in parts:
        if not p.startswith("tutor:"):
            continue
        tutor = c.character(p.split(":", 1)[1].strip())
        ab = (tutor or {}).get("abilities") or {}
        trank = (ab.get("sword") or {}).get("rank") if discipline == "espada" else (ab.get("disciplines") or {}).get(discipline)
        if not trank or (_rank_or_none(u, trank) or 0) <= (_rank_or_none(u, rank) or 0):
            rep.error("TUTOR_RANK", f"{rel}: {p} não tem {discipline} acima de {rank} — tutor ensina o rank que já tem")


# ---------------------------------------------------------------- eventos
def _append_events(c: Campaign, turn: dict, rep: Report, events: list[dict], end_abs: int, clock: dict) -> list[str]:
    ids = []
    rel = f"events/{turn['session']}.json"
    data = c.load_copy(rel, {"session": turn["session"], "events": []})
    private = [(kc.get("holder"), _words(kc["item"].get("belief") or "")) for kc in turn.get("knowledge_changes") or []
               if isinstance(kc.get("item"), dict) and (kc["item"].get("source") == "deduced" or kc["item"].get("secret"))]
    # nome diz quem, não o que se deduziu: fora da conta (achado do Grok Bot, dante_silverhawk T000019)
    names = {w for ch in c.characters().values() for n in [(ch.get("profile") or {}).get("name") or "",
                                                           *((ch.get("profile") or {}).get("aliases") or [])]
             for w in _words(n)} if private else set()
    private = [(h, w - names) for h, w in private]
    # vaza quem narra o pensamento ("Thomas deduz que…"), não quem repete o que se viu ou se disse (achado do Grok Bot,
    # dante_silverhawk T000051–T000052); universo sem a lista fica só na sobreposição de palavras
    verbs = c.universe.rules("narration").get("summary_mind_verbs", {}).get("verbs") if private else None
    mind = re.compile(r"\b(?:" + "|".join(map(re.escape, verbs)) + r")\b", re.I) if verbs else None
    for i, raw in enumerate(events):
        ev = dict(raw)
        if ev.get("type") not in EVENT_TYPES:
            rep.error("SCHEMA", f"evento {i}: tipo inválido {ev.get('type')} (válidos: {', '.join(EVENT_TYPES)})")
            continue
        if not ev.get("summary"):
            rep.error("SCHEMA", f"evento {i}: summary obrigatório")
        patron = (c.meta.get("config") or {}).get("patron")
        if ev.get("blessing") and isinstance(patron, dict) and patron.get("id") not in (ev.get("actors") or []):
            # testemunha não dá bênção e o PATRON_STINGY não a contaria (achado do Grok Bot, dante_silverhawk T000102)
            rep.error("BLESSING_ACTOR", f"evento {i}: bênção sem o patrono em actors: --actors {patron.get('id')} "
                                        f"(rules/origins.json#patron.unasked_offer)")
        if ev.get("happened") is not None and not (isinstance(ev["happened"], str) and ev["happened"].strip()
                                                   and ((turn.get("intent") or {}).get("type") or "").startswith("creation.")):
            rep.error("EVENT_HAPPENED", f"evento {i}: 'happened' (a data narrada, texto) é só do feito de antes da campanha, "
                                        f"num turno creation.*; em jogo o evento é do relógio")
        eid = c.next_id("event", "E", 6)
        ev["id"] = eid
        ev["turn"] = turn["turn"]
        ev.setdefault("day", end_abs)
        ev.setdefault("minute", clock.get("minute", 0))
        ev.setdefault("actors", [])
        ev.setdefault("witnesses", [])
        ev.setdefault("importance", 3)
        ev.setdefault("offscreen", False)
        for key in ("faction", "hostile_to", "cause", "creature_rank", "location", "domain"):
            ev.setdefault(key, None)
        auto = ev.pop("auto_knowledge", True)
        data["events"].append(ev)
        ids.append(eid)
        if auto:
            present = [w for w in dict.fromkeys(ev["witnesses"] + ev["actors"]) if c.character(w) is not None]
            if ev.get("type") == "retcon":
                # o summary do retcon é da mesa ("Retcon do T…"): vira saber só a linha do mundo, de quem o lote não regrava
                # (achado do Grok Bot, dante T000105: K0928 duplicava o K0948; klein: 15 K vivos com "Retcon do…"/"Correção do…")
                again = {k.get("holder") for k in turn.get("knowledge_changes") or [] if not k.get("retract")}
                present = [w for w in present if w not in again]
                if present and not ev.get("public_summary"):
                    rep.warn("RETCON_KNOWLEDGE", f"evento {i}: o retcon não vira saber de {present}: o que eles passam a saber "
                                                 f"vai na linha do mundo (event retcon … --public \"…\") ou no know de cada um")
                    present = []
            # dedução/segredo de só parte dos presentes, citado no summary: vira 'witnessed' de todos (achado klein_caelwyn T000065)
            # ponytail: sobreposição de palavras ≥ 5 letras ≥ LEAK_OVERLAP (no histórico: sem relação 0–0.09, vazamento ≥ 0.36)
            said = _words(ev["summary"]) - names
            split = {h for h, w in private if h in present and w and len(w & said) / len(w) >= LEAK_OVERLAP}
            thought = mind.search(ev["summary"]) if mind else None
            if split and set(present) - split and not ev.get("public_summary") and (thought or not mind):
                rep.warn("SUMMARY_MAY_LEAK", f"evento {i}: o summary narra o que {sorted(split)} pensaram"
                                             + (f" ('{thought.group(0)}')" if thought else "") + f", e vira conhecimento de "
                                             f"{sorted(set(present) - split)}; grave 'public_summary' só com o que se viu e "
                                             f"ouviu (no montador: event … --public \"o que se viu e ouviu\")")
            for who in present:
                turn.setdefault("_auto_knowledge", []).append({
                    "holder": who,
                    "item": {"belief": ev.get("public_summary") or ev["summary"], "about": ev["actors"], "source": "witnessed",
                             "event": eid, "confidence": "high"},
                })
    c.stage(rel, data)
    return ids


def _apply_events(c: Campaign, turn: dict, rep: Report, end_abs: int, clock: dict) -> tuple[list[str], list[str]]:
    ids = _append_events(c, turn, rep, turn.get("events", []) or [], end_abs, clock)
    auto = turn.pop("_auto_knowledge", [])
    k_ids = _apply_knowledge(c, auto, rep, turn, end_abs, ids) if auto else []
    return ids, k_ids


def _fulfill_scheduled(c: Campaign, turn: dict, rep: Report, event_ids: list[str]) -> None:
    """``fulfills: SCH…`` no evento ou na decisão de NPC fecha o agendado pendente ou vencido que a cena jogou (achado do
    Grok Bot, dante_silverhawk T000033–T000034; decisão do autor, 2026-10-19)."""
    marks = [(f"evento {i}", e.get("fulfills"), event_ids[i] if i < len(event_ids) else None)
             for i, e in enumerate(turn.get("events") or [])]
    marks += [(f"npc_decisions[{i}]", d.get("fulfills"), d.get("npc")) for i, d in enumerate(turn.get("npc_decisions") or [])]
    marks = [m for m in marks if m[1]]
    if not marks:
        return
    ws = c.load_copy("agent_state/world.json", {"scheduled": []})
    for where, sid, by in marks:
        # o id repetido de antes do id do engine: fecha o aberto (achado klein_caelwyn T000211)
        s = next((x for x in ws.get("scheduled", []) if x.get("id") == sid and x.get("status") in ("pending", "due")), None)
        if s is None:
            rep.error("REF", f"{where}: fulfills {sid} não é agendado pendente nem vencido (agent_state/world.json#scheduled)")
            continue
        s["status"], s["fulfilled_by"] = "done", by
    c.stage("agent_state/world.json", ws)


def _resolve_event(turn: dict, ref: str, event_ids: list[str], c: Campaign) -> dict | None:
    if isinstance(ref, str) and ref.startswith("@"):
        try:
            idx = int(ref[1:])
            ev = dict((turn.get("events") or [])[idx])
            ev["id"] = event_ids[idx] if idx < len(event_ids) else None
            return ev
        except (ValueError, IndexError):
            return None
    for rel in c.listdir("events"):
        for ev in c.load(rel).get("events", []):
            if ev.get("id") == ref:
                return ev
    return None


NPC_WANT = ("mood", "intentions", "plan", "goals", "trajectory")  # o que o NPC quer (rules/social.json#npc_in_scene)


def npc_moved(turn: dict, d: dict) -> bool:
    """A decisão mudou o que o NPC quer: na própria decisão (--agent-state) ou por op no agent state dele."""
    rel = f"agent_state/{d.get('npc')}.json"
    return any(k in NPC_WANT for k in d.get("agent_state") or {}) or any(
        o.get("file") == rel and (o.get("op") == "create" or re.split(r"[.\[]", str(o.get("path") or ""))[0] in NPC_WANT)
        for o in turn.get("state_changes", []) or [])


def _check_npc_decisions(c: Campaign, turn: dict, rep: Report, event_ids: list[str], end_abs: int,
                         k_index: dict[int, str]) -> None:
    static_after = int((c.universe.rules("social").get("npc_in_scene") or {}).get("static_after") or 0)
    present = set((turn.get("scene") or {}).get("present") or c.load("scene.json", {}).get("present") or [])
    seen = set(c.load("scene.json", {}).get("present") or [])  # a cena do turn new (o scene.json muda depois, no _apply_scene)
    remembered_by: dict[str, list[dict]] | None = None  # as lembranças do bloco 🫂, só se alguém em cena decidir sem citar
    for i, d in enumerate(turn.get("npc_decisions", []) or []):
        where = f"npc_decisions[{i}]"
        npc = d.get("npc")
        ch = c.character(npc) if npc else None
        if ch is None or ch.get("kind") != "npc":
            rep.error("REF", f"{where}: NPC inexistente {npc}")
            continue
        uses = []
        for kid in d.get("uses_knowledge", []) or []:  # '@k<n>' = knowledge_changes[n] deste turno
            m = re.fullmatch(r"@k(\d+)", str(kid))
            if m and int(m.group(1)) not in k_index:
                rep.error("REF", f"{where}: {kid} não é um know deste turno ('@k<n>' = o n-ésimo know do lote, a partir de 0)")
                continue
            uses.append(k_index[int(m.group(1))] if m else kid)
        d["uses_knowledge"] = uses
        known = knowledge_ids(c, npc)
        for kid in uses:
            if kid not in known:
                # medido: o K era de outro ou era o id que o próprio turno ia dar (docs/research/turn_builder.md §1)
                held = [h for h in who_knows(c, kid) if h["item"].get("id") == kid]
                ev = next((h["item"].get("event") for h in held if h["item"].get("event")), None)
                own = next((k["id"] for k in knowledge_of(c, npc) if ev and k.get("event") == ev), None)
                why = (f"é de {', '.join(sorted({h['holder'] for h in held}))}" + (f"; o dele do mesmo evento é {own}" if own else "")
                       if held else "ainda não existe: o que ele soube neste turno vai como @k<n> (o n-ésimo know do lote) "
                                    "e o que ele percebe agora, em perceived")
                rep.error("NPC_UNKNOWN_KNOWLEDGE", f"{where}: {npc} usou {kid}, que não está no conhecimento dele: {why} (knows)")
        for ref in d.get("perceived", []) or []:
            ev = _resolve_event(turn, ref, event_ids, c)
            if ev is None:
                rep.error("REF", f"{where}: evento percebido inexistente {ref} (perceived é id de evento: E…, ou @n = o n-ésimo "
                                 f"evento deste turno; descrição vai na decisão)")
            elif npc not in (ev.get("witnesses") or []) + (ev.get("actors") or []):
                rep.error("NPC_DID_NOT_PERCEIVE", f"{where}: {npc} não testemunhou {ref}")
        if d.get("initiative") and present and npc not in present:
            _check_offstage_initiative(c, turn, rep, where, d, event_ids)
        # decisão do autor, 2026-10-22: aviso (klein 60 de 67 nos últimos 40 turnos; Grok 0 de 76); só de quem o 🫂 do turn new
        # mostrou, a cena de antes do turno: quem entra agora o GM vê no turn add (achado da simulação, relacoes_sim.py)
        if npc in seen and not uses:
            if remembered_by is None:
                remembered_by = shown_memories(c, sorted(seen))
            remembered = remembered_by.get(npc)
            if remembered:
                rep.warn("NPC_MEMORY_IGNORED", f"{where}: {npc} decidiu sem o que lembra de quem está ali: "
                                               f"{', '.join(i['id'] for i in remembered)} (bloco 🫂 do turn new); decida pelo que "
                                               f"ele lembra e cite em --uses (agents/npc.md)")
        rel = f"agent_state/{npc}.json"
        state = c.load_copy(rel, {"npc": npc, "goals": [], "plan": None, "intentions": [], "mood": None,
                                   "next_initiative": None, "last_decision": None, "reflections": []})
        review = wants_review(c, npc, state, end_abs)
        if review and not d.get("checked"):
            rep.error("NPC_WANTS_UNCHECKED", f"{where}: o que {npc} quer não foi conferido com a história ({review_line(review, end_abs)}). "
                                             f"Antes de usar, confira com o que ele viveu (knows {npc}): feche o que a história "
                                             f"cumpriu ou tornou impossível (op set "
                                             f"agent_state/{npc} goals[id=G…].status done; intenção nova em --agent-state) e marque "
                                             f"--checked na decisão (rules/social.json#npc_in_scene.review_days)")
        if d.get("checked"):
            state["wants_checked"] = end_abs
        if isinstance(d.get("agent_state"), dict):
            upd = dict(d["agent_state"])
            if isinstance(upd.get("reflections"), list):  # reflexão é histórico: acrescenta (achado do Grok Bot, dante T000016)
                old = list(state.get("reflections") or [])
                upd["reflections"] = old + [r for r in upd["reflections"] if r not in old]
            state.update(upd)
        nxt = (state.get("next_initiative") or {}).get("day")
        interval = (c.universe.rules("social").get("npc_initiative") or {}).get("default_interval_days")
        if d.get("initiative") and interval and "next_initiative" not in (d.get("agent_state") or {}) \
                and (nxt is None or int(nxt) <= end_abs):
            # agiu: a iniciativa vencida não fica vencida para sempre (rules/social.json#npc_initiative)
            state["next_initiative"] = {"day": next_initiative_day(npc, end_abs, int(interval))}
        state["last_decision"] = {"turn": turn["turn"], "decision": d.get("decision"), "uses_knowledge": d.get("uses_knowledge", [])}
        if static_after:
            before = int(state.get("static_decisions") or 0)
            still = not npc_moved(turn, d)
            if still and not d.get("keeps") and before >= static_after:
                # decisão do autor, 2026-10-23 (com o Grok Bot): aviso, não recusa; ficar parado é decisão do NPC, e a recusa
                # convidava a inventar movimento para calar o apply (klein 75 de 79 paradas depois de 3; Grok 0)
                rep.warn("NPC_STATIC_UNEXPLAINED", f"{where}: {npc} já decidiu {before} vezes sem mudar humor, intenção nem "
                                                   f"plano: mude o que ele quer pelo que viu (--agent-state) ou diga por que ele "
                                                   f"não muda (--keeps \"<motivo>\"; o firme continua firme, sem troca cosmética)")
            n = state["static_decisions"] = before + 1 if still and not d.get("keeps") else 0
            if n == static_after:
                rep.warn("NPC_STATIC", f"{where}: {npc} decide há {n} vezes sem mudar humor, intenção nem plano: o que ele "
                                       f"quer mudou com o que viu? Grave na decisão (--agent-state '{{\"mood\": \"…\", "
                                       f"\"intentions\": [\"…\"]}}') e decida pelo que ele quer, não pelo que a cena pede; a "
                                       f"próxima parada volta sem --keeps \"<motivo>\" (agents/npc.md; "
                                       f"rules/social.json#npc_in_scene)")
        c.stage(rel, state)


def _check_ties(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Laço citado sem relação gravada, de quem decide no turno ou nasce nele: aviso (decisão do autor, 2026-10-22)."""
    born = [rel.rsplit("/", 1)[-1][:-5] for rel, doc in originals.items() if doc is None and rel.startswith("entities/characters/npc_")]
    for npc in dict.fromkeys([d.get("npc") for d in turn.get("npc_decisions") or []] + born):
        ties = unrecorded_ties(c, npc) if npc and c.character(npc) else []
        if ties:
            edge = f'{{"to": "{ties[0]}", "bond": 0-5, "attitude": "…", "wants": "…"}}'
            how = (f"op append relationships/{npc} edges '{edge}'" if c.exists(f"relationships/{npc}.json")
                   else f"op create relationships/{npc} '{{\"from\": \"{npc}\", \"edges\": [{edge}]}}'")
            rep.warn("NPC_TIE_UNRECORDED", f"{npc} cita {', '.join(ties)} na ficha ou no que quer, sem relação gravada: grave o "
                                           f"laço do ponto de vista dele ({how}), para o contato e a situação dramática da "
                                           f"iniciativa e o bloco 🫂 o enxergarem")


def _check_offstage_initiative(c: Campaign, turn: dict, rep: Report, where: str, d: dict, event_ids: list[str]) -> None:
    """Iniciativa fora de cena: o motivo citado vem do estado dele (recusa) e a notícia tem vetor até o PC (aviso), salvo o
    lance 'nada' (rules/social.json#npc_initiative.moves_note; decisão do autor, 2026-10-22: o NPC do engine nunca age sem um
    motivo que a história explique)."""
    npc, pc = d["npc"], c.meta.get("player_character")
    refs = [str(r) for r in d.get("motive") or []]
    allowed = motive_refs(c, npc)
    bad = [r for r in refs if r not in allowed and not (re.fullmatch(r"E\d+|@\d+", r) and _resolve_event(turn, r, event_ids, c))]
    move, line = initiative_move(c, npc)
    if bad:
        rep.error("NPC_NO_MOTIVE", f"{where}: {', '.join(bad)} não é motivo gravado de {npc} (vale: objetivo, intenção i1…, plano, "
                                   f"evento E…, facção dele, NPC ligado: {', '.join(sorted(allowed)[:8])})")
    elif not refs and not d.get("uses_knowledge"):
        rep.error("NPC_NO_MOTIVE", f"{where}: {npc} age fora de cena com 'initiative' sem motivo citado: o porquê vem do estado "
                                   f"dele, --uses K… ou --motive <objetivo|i1|plano|E…|facção|ligado>; o lance sorteado: {line} "
                                   f"(rules/social.json#npc_initiative)")
    if move == "nada":
        return
    seen = any(set(e.get("witnesses") or []) - {npc, pc} or e.get("public_summary")
               for e in turn.get("events") or [] if npc in (e.get("actors") or []))
    told = any(k.get("holder") not in (npc, pc) for k in turn.get("knowledge_changes") or [])
    scheduled = any(o.get("file") == "agent_state/world.json" and str(o.get("path") or "").startswith("scheduled")
                    for o in turn.get("state_changes") or [])
    if not (seen or told or scheduled or turn.get("rumors")):
        rep.warn("NPC_NO_VECTOR", f"{where}: o que {npc} fez fora de cena não tem caminho até o PC: testemunha além dele, alguém "
                                  f"que fica sabendo (know), rumor ou agendado (Sylvester: só existe o que chega ao jogador)")


# ---------------------------------------------------------------- conhecimento, fatos, rumores
def _apply_knowledge(c: Campaign, changes: list[dict], rep: Report, turn: dict, end_abs: int, event_ids: list[str],
                     by_index: dict[int, str] | None = None) -> list[str]:
    """``by_index``: recebe o id de cada knowledge_changes[n] (o '@k<n>' do --uses do NPC)."""
    ids = []
    for i, kc in enumerate(changes or []):
        where = f"knowledge_changes[{i}]"
        holder = kc.get("holder")
        item = dict(kc.get("item") or {})
        new_group = bool(holder) and holder_kind(holder) == "group" and not holder_valid(c, holder)
        if not holder or not holder_valid(c, holder) and not (new_group and group_ok(c, kc.get("group"))):
            rep.error("REF", f"{where}: holder inexistente {holder}" + ("; grupo novo leva 'group': {who, size ≥ 1, where?} "
                                                                       "(know … --group \"<quem>\" --size N --where <loc>)" if new_group else ""))
            continue
        if kc.get("retract"):
            _retract_knowledge(c, rep, where, holder, kc, turn)
            continue
        if not item.get("belief"):
            rep.error("SCHEMA", f"{where}: belief obrigatório")
            continue
        if item.get("source") not in SOURCES:
            rep.error("SCHEMA", f"{where}: source inválida {item.get('source')} (vale: {', '.join(SOURCES)})")
            continue
        via = str(item.get("via") or "")
        if item["source"] == "told" and not (c.entity_exists(via) or (via.startswith("fora:") and via[5:].strip())):
            rep.error("REF", f"{where}: 'told' exige 'via' com quem contou (id com ficha, ou 'fora:<quem>' para quem não tem ficha)")
        if item.get("domain") == "earth":
            ch = c.character(holder)
            if ch is None or ch.get("profile", {}).get("origin") != "reincarnated":
                rep.error("EARTH_KNOWLEDGE", f"{where}: conhecimento da Terra só no PC reencarnado (SM §5-A)")
                continue
        ev_ref = item.get("event")
        if item["source"] == "witnessed" and ev_ref and holder_kind(holder) == "entity":
            ev = _resolve_event(turn, ev_ref, event_ids, c)
            if ev is not None and holder not in (ev.get("witnesses") or []) + (ev.get("actors") or []):
                rep.error("NPC_DID_NOT_PERCEIVE", f"{where}: {holder} não testemunhou {ev_ref}")
            elif ev is not None and isinstance(ev_ref, str) and ev_ref.startswith("@"):
                item["event"] = ev.get("id")
        kid = c.next_id("knowledge", "K", 4)
        item.update({"id": kid})
        item.setdefault("fact", None)
        item.setdefault("about", [])
        item.setdefault("accurate", True)
        item.setdefault("via", None)
        item.setdefault("confidence", "high")
        item.setdefault("secret", False)
        item.setdefault("domain", "world")
        item["learned"] = {"day": end_abs, "turn": turn["turn"]}
        rel = holder_path(holder)
        data = c.load_copy(rel, {"holder": holder, "kind": holder_kind(holder), "items": []})
        if new_group:
            data["group"] = kc["group"]
        data["items"].append(item)
        c.stage(rel, data)
        ids.append(kid)
        if by_index is not None:
            by_index[i] = kid
    return ids


def _retract_knowledge(c: Campaign, rep: Report, where: str, holder: str, kc: dict, turn: dict) -> None:
    """Anula um conhecimento que nunca deveria ter existido. Só em /retcon aprovado: o item fica
    no arquivo (o ledger não se reescreve), marcado, e sai do `knows` e das decisões de NPC."""
    kid = kc["retract"]
    if not ((turn.get("intent") or {}).get("type") or "").startswith("meta.retcon"):
        rep.error("RETRACT_RETCON_ONLY", f"{where}: retirar {kid} só em turno meta.retcon (/retcon aprovado); "
                                         f"quem esquece ou muda de ideia ganha conhecimento novo, não apaga o antigo")
        return
    if not kc.get("reason"):
        rep.error("SCHEMA", f"{where}: retract exige reason")
        return
    rel = holder_path(holder)
    data = c.load_copy(rel, {"items": []})
    item = next((i for i in data.get("items", []) if i.get("id") == kid), None)
    if item is None or item.get("retracted"):
        rep.error("REF", f"{where}: {holder} não tem {kid} ativo para retirar")
        return
    item["retracted"] = {"turn": turn["turn"], "reason": kc["reason"]}
    c.stage(rel, data)


def _apply_facts(c: Campaign, turn: dict, rep: Report, end_abs: int) -> tuple[list[str], dict[int, str]]:
    """Ids dos fatos gravados e o id de cada facts[n] do turno (o '@f<n>' da verdade do mistério)."""
    ids, by_index = [], {}
    facts = list(turn.get("facts", []) or [])
    # a resposta do oráculo vira fato pelo registro dele, não pelo 'facts' que o turno preenchido pode ter trocado
    # (achado klein_caelwyn T000112: 14 de 42 respostas tinham sumido)
    have = {f.get("statement") for f in facts}
    facts += [{"statement": s, "by": "oracle", "about": []} for o in turn.get("oracle") or []
              if (s := f"{o.get('question')} → {o.get('answer')}") not in have]
    if not facts:
        return ids, by_index
    data = c.load_copy("world/facts.json", {"facts": []})
    for i, f in enumerate(facts):
        if f.get("retract"):  # fato que nunca deveria ter sido gravado: só em /retcon aprovado, como conhecimento e rumor
            rec = next((x for x in data["facts"] if x.get("id") == f["retract"] and not x.get("retracted")), None)
            if not ((turn.get("intent") or {}).get("type") or "").startswith("meta.retcon"):
                rep.error("RETRACT_RETCON_ONLY", f"facts[{i}]: retirar {f['retract']} só em turno meta.retcon (/retcon aprovado); "
                                                 f"o que a ficção muda depois é fato novo, não apaga o antigo")
            elif not f.get("reason"):
                rep.error("SCHEMA", f"facts[{i}]: retract exige reason")
            elif rec is None:
                rep.error("REF", f"facts[{i}]: não há fato {f['retract']} ativo para retirar")
            else:
                rec["retracted"] = {"turn": turn["turn"], "reason": f["reason"]}
            continue
        if f.get("oracle_of"):  # resposta de oráculo de turno antigo que não virou fato (ORACLE_FACT_MISSING): grava com a origem
            old = c.load(f"turns/{f['oracle_of']}.json", None) if re.fullmatch(r"T\d{6}", str(f["oracle_of"])) else None
            if not old or old.get("status") != "applied":
                rep.error("REF", f"facts[{i}]: oracle_of {f['oracle_of']} não é turno aplicado")
                continue
            have = {x.get("statement") for x in data["facts"]}
            for o in old.get("oracle") or []:
                s = f"{o.get('question')} → {o.get('answer')}"
                if s not in have:
                    fid = c.next_id("fact", "F", 4)
                    data["facts"].append({"id": fid, "statement": s, "about": [], "tags": [], "domain": "world", "secret": False,
                                          "established": {"turn": old["turn"], "day": (old.get("clock_after") or {}).get("absolute_day"),
                                                          "by": "oracle"}})
                    ids.append(fid)
            continue
        if not f.get("statement"):
            rep.error("SCHEMA", f"facts[{i}]: statement obrigatório")
            continue
        fid = c.next_id("fact", "F", 4)
        rec = {"id": fid, "statement": f["statement"], "about": f.get("about", []), "tags": f.get("tags", []),
               "domain": f.get("domain", "world"), "secret": bool(f.get("secret", False)),
               "established": {"turn": turn["turn"], "day": end_abs, "by": f.get("by", "event")}}
        data["facts"].append(rec)
        ids.append(fid)
        by_index[i] = fid
    c.stage("world/facts.json", data)
    return ids, by_index


def _resolve_truth_refs(c: Campaign, rep: Report, event_ids: list[str], fact_ids: dict[int, str]) -> None:
    """truth.source '@f<n>' (facts[n] do turno) ou '@<n>' (events[n]) vira o id que o apply acabou de dar: o mistério
    nasce no mesmo turno do fato que fixa a verdade (achado do Grok Bot, dante_silverhawk C3; checks.json#mystery)."""
    data = c.load_copy("threads.json", None)
    changed = False
    for t in (data or {}).get("threads", []) or []:
        mystery = t.get("mystery") if isinstance(t.get("mystery"), dict) else {}
        # a revelação achada no turno também aponta o fato novo (achado do Grok Bot, dante_silverhawk T000099)
        slots = [(mystery.get("truth"), "source", "truth.source")] + \
                [(r, "found", f"revelations[id={r.get('id')}].found") for r in mystery.get("revelations") or [] if isinstance(r, dict)]
        for doc, key, label in slots:
            src = doc.get(key) if isinstance(doc, dict) else None
            if not (isinstance(src, str) and src.startswith("@")):
                continue
            m = re.fullmatch(r"@(f?)(\d+)", src)
            n = int(m.group(2)) if m else -1
            rid = (fact_ids.get(n) if m.group(1) else (event_ids[n] if n < len(event_ids) else None)) if m else None
            if rid is None:
                rep.error("REF", f"fio {t.get('id')}: {label} {src} não é fato nem evento deste turno "
                                 f"('@f<n>' = facts[n], '@<n>' = events[n])", "threads.json")
                continue
            doc[key], changed = rid, True
    if changed:
        c.stage("threads.json", data)


def _retract_rumor(c: Campaign, rep: Report, where: str, data: dict, r: dict, turn: dict) -> None:
    """Anula um rumor que nunca deveria ter nascido (achado klein_caelwyn T000094: o retcon do T000093 não tirava o
    'Calamidade'). Só em /retcon aprovado: o rumor fica no arquivo, marcado, para de se espalhar, deixa de ser fonte
    de fama, e o que ele já espalhou nas regiões (conhecimento 'via' ele) sai junto."""
    rid = r["retract"]
    if not ((turn.get("intent") or {}).get("type") or "").startswith("meta.retcon"):
        rep.error("RETRACT_RETCON_ONLY", f"{where}: retirar {rid} só em turno meta.retcon (/retcon aprovado); rumor que a "
                                         f"ficção desmente é rumor novo, não apaga o antigo")
        return
    if not r.get("reason"):
        rep.error("SCHEMA", f"{where}: retract exige reason")
        return
    rec = next((x for x in data.get("rumors", []) if x.get("id") == rid), None)
    if rec is None or rec.get("retracted"):
        rep.error("REF", f"{where}: não há rumor {rid} ativo para retirar")
        return
    mark = {"turn": turn["turn"], "reason": r["reason"]}
    rec["retracted"] = mark
    for rel in c.listdir("knowledge"):
        kdata = c.load_copy(rel, {"items": []})
        spread = [i for i in kdata.get("items", []) if i.get("via") == rid and not i.get("retracted")]
        for item in spread:
            item["retracted"] = mark
        if spread:
            c.stage(rel, kdata)


def _apply_rumors(c: Campaign, turn: dict, rep: Report, end_abs: int, event_ids: list[str]) -> tuple[list[str], list[dict], list[str]]:
    """Grava os rumores do turno; devolve ids, o conhecimento regional e o relatório do que o rumor antigo (started_day no
    passado) já alcançou (achado do Grok Bot, dante_silverhawk T000010: o rumor vago de anos atrás ficava sem registro)."""
    ids, knowledge, report = [], [], []
    rumors = turn.get("rumors", []) or []
    if not rumors:
        return ids, knowledge, report
    data = c.load_copy("world/rumors.json", {"rumors": []})
    for i, r in enumerate(rumors):
        if r.get("retract"):
            _retract_rumor(c, rep, f"rumors[{i}]", data, r, turn)
            continue
        if r.get("rumor"):  # rumor já gravado que conhece o PC por outro nome (rules/social.json#fame.names)
            rec = next((x for x in data["rumors"] if x.get("id") == r["rumor"] and not x.get("retracted")), None)
            if rec is None or r.get("as") not in pc_names(c) or rec.get("as") not in (None, r.get("as")):
                rep.error("REF", f"rumors[{i}]: marcar {r['rumor']} com 'as' exige rumor ativo sem outro nome e um nome da ficha do PC")
            else:
                rec["as"] = r["as"]
            continue
        if not r.get("statement") or not r.get("origin") or c.location(r.get("origin")) is None:
            rep.error("SCHEMA", f"rumors[{i}]: statement e origin (local existente) obrigatórios")
            continue
        if r.get("as") and r["as"] not in pc_names(c):
            rep.error("REF", f"rumors[{i}]: 'as' '{r['as']}' não é nome do PC na ficha (profile.aliases, guild.alias)")
            continue
        started = r.get("started_day", end_abs)
        if type(started) is not int or started > end_abs:
            rep.error("SCHEMA", f"rumors[{i}]: started_day {started!r} é o dia absoluto em que o rumor nasceu, hoje ({end_abs}) ou antes")
            continue
        about_event = r.get("about_event")
        if isinstance(about_event, str) and about_event.startswith("@"):  # '@n' = events[n] deste turno (turn add rumor --event)
            about_event = (_resolve_event(turn, about_event, event_ids, c) or {}).get("id")
            if about_event is None:
                rep.error("REF", f"rumors[{i}]: about_event {r['about_event']} não é evento deste turno")
                continue
        rid = c.next_id("rumor", "R", 4)
        rec = {"id": rid, "about_event": about_event, "about": r.get("about", []), "statement": r["statement"],
               "accurate": bool(r.get("accurate", False)), "origin": r["origin"], "started_day": started,
               "reach": r.get("reach") or rumor_reach(c, r["origin"], started), "delivered": []}
        if r.get("as"):
            rec["as"] = r["as"]  # o nome por que o rumor conhece o PC: a fama vai para names.<nome> (SM §28)
        k, lines = deliver_rumor(rec, end_abs)  # o rumor antigo já está aonde o tempo o levou; o novo viaja pelo tick
        knowledge += k
        report += lines
        data["rumors"].append(rec)
        ids.append(rid)
    c.stage("world/rumors.json", data)
    return ids, knowledge, report


# ---------------------------------------------------------------- memória, cena, contadores
def _apply_memory(c: Campaign, turn: dict, rep: Report, event_ids: list[str], clock: dict) -> list[str]:
    u = c.universe
    cal = u.calendar()
    mem = turn.get("memory") or {}
    intent = turn.get("intent") or {}
    session = turn["session"]
    text = mem.get("episodic") or intent.get("summary") or (turn.get("player_input") or "")[:160]
    scene_loc = (turn.get("scene") or {}).get("location") or c.load("scene.json", DEFAULT_SCENE).get("location") or "?"
    if text:
        evs = f" ({', '.join(event_ids)})" if event_ids else ""
        c.append_text(f"memory/episodic/{session}.md", f"- {turn['turn']} [{cal_mod.label(cal, clock)} · {scene_loc}] {text}{evs}\n",
                      header=f"# Memória episódica — sessão {session}\n\n")
    ids = []
    persist = mem.get("persistent", []) or []
    resolve = mem.get("resolve_persistent", []) or []
    amend = mem.get("amend", []) or []
    if persist or resolve or amend:
        data = c.load_copy("memory/persistent.json", {"items": []})
        for i, p in enumerate(persist):
            if p.get("kind") not in MEMORY_KINDS or not isinstance(p.get("importance"), int) or not p.get("text"):
                rep.error("SCHEMA", f"memory.persistent[{i}]: kind, text e importance (1–10) obrigatórios")
                continue
            mid = c.next_id("memory", "M", 4)
            data["items"].append({"id": mid, "kind": p["kind"], "text": p["text"], "importance": p["importance"],
                                  "status": p.get("status", "open"), "related": p.get("related", []),
                                  "events": p.get("events", event_ids), "created_turn": turn["turn"], "resolved_turn": None})
            ids.append(mid)
        for mid in resolve:
            target = next((x for x in data["items"] if x.get("id") == mid), None)
            if target is None:
                rep.error("REF", f"memória persistente inexistente: {mid}")
                continue
            target["status"] = "resolved"
            target["resolved_turn"] = turn["turn"]
        for i, a in enumerate(amend):  # o texto nunca muda; a nota se acrescenta, como evento compensatório (achado do Grok Bot, M0003)
            target = next((x for x in data["items"] if isinstance(a, dict) and x.get("id") == a.get("id")), None)
            if target is None or not a.get("note"):
                rep.error("REF", f"memory.amend[{i}]: id de memória persistente existente e note obrigatórios")
                continue
            target.setdefault("notes", []).append({"turn": turn["turn"], "note": a["note"]})
        c.stage("memory/persistent.json", data)
    # crônica: eventos de importância >= 6 (e texto explícito)
    lines = []
    ev_rel = f"events/{session}.json"
    for ev in c.load(ev_rel, {"events": []}).get("events", []):
        if ev.get("id") in event_ids and int(ev.get("importance", 0)) >= 6:
            year, season, day = cal_mod.from_absolute(cal, int(ev["day"]))
            when = ev.get("happened") or f"K{year} {cal.get('season_labels', {}).get(season, season)} {day}"
            off = " [fora de cena]" if ev.get("offscreen") else ""
            lines.append(f"- {when}{off}: {ev['summary']} ({ev['id']})")
    if mem.get("chronicle"):
        lines.append(f"- {cal_mod.label(cal, clock)}: {mem['chronicle']}")
    if lines:
        c.append_text("memory/chronicle.md", "\n".join(lines) + "\n", header="# Crônica da campanha\n\n")
    return ids


TURN_AMEND = re.compile(r"^(?:narrative|npc_decisions\[(\d+)\]\.decision|events\[(\d+)\]\.summary)$")
WORD4 = re.compile(r"[^\W\d_]{4,}")  # 4 letras: "frio"


def _amend_turn(c: Campaign, turn: dict, a: dict, where: str, rep: Report) -> None:
    """Errata no registro selado: troca um trecho que aparece uma vez, o antigo fica em ``amended`` e o turno é selado de
    novo; o menu fica de fora (decisão do autor, 2026-10-19: a escolha vale pelo número). Achados do Grok Bot, dante T000153
    e T000157 (a narração selada com o herdeiro e o prazo errados, que a retomada relê para o estilo) e T000159 (o lote
    reenviado deixou uma decisão do Hugo com fato inventado)."""
    m = TURN_AMEND.match(str(a.get("field") or ""))
    if not m or not a.get("old") or not isinstance(a.get("old"), str) or not isinstance(a.get("new"), str) or not a.get("reason"):
        rep.error("SCHEMA", f'{where}: {{"turn": "T…", "field": "narrative|npc_decisions[n].decision|events[n].summary", '
                            f'"old": "trecho", "new": "…", "reason": "…"}}')
        return
    rel = turn_rel(c, str(a["turn"]))
    target = c.load_copy(rel) if c.exists(rel) else None
    if not target or target.get("status") != "applied":
        rep.error("REF", f"{where}: o turno {a['turn']} não existe ou não foi aplicado")
        return
    dec, ev = m.groups()
    seq = target.get("npc_decisions") if dec else target.get("events") if ev else None
    idx = int(dec or ev or 0)
    if seq is not None and not (isinstance(seq, list) and idx < len(seq)):
        rep.error("REF", f"{where}: {a['turn']} não tem {a['field']}")
        return
    holder, key = (target, "narrative") if seq is None else (seq[idx], "decision" if dec else "summary")
    text = str(holder.get(key) or "")
    if text.count(a["old"]) != 1:
        rep.error("AMEND_OLD", f"{where}: o trecho aparece {text.count(a['old'])} vez(es) em {a['turn']} {a['field']}: "
                               f"use um trecho que aparece uma vez")
        return
    start = text.index(a["old"])
    end = text.find("\n", start + len(a["old"]))
    if key == "narrative" and re.search(r"^\s*\d\.\s", text[text.rfind("\n", 0, start) + 1:end if end >= 0 else None], re.M):
        rep.error("AMEND_MENU", f"{where}: a errata não mexe no menu (decisão do autor, 2026-10-19: a escolha vale pelo número)")
        return
    holder[key] = text.replace(a["old"], a["new"], 1)
    # o saber nascido no turno corrigido que ainda diz o que a errata tirou (achado do Grok Bot, dante T000201: o K1539 da Greta
    # e o K1214 do Hugo seguiam "frio"). Medido na dante: 4 K velhos de verdade em 4 retcons com errata, 6 falsos num só.
    words = lambda s: {w.lower() for w in WORD4.findall(s or "")}  # noqa: E731
    gone = words(a["old"]) - words(holder[key])
    out = {kc.get("retract") for kc in turn.get("knowledge_changes") or []}  # o que o mesmo retcon já retira
    stale = []
    for r in c.listdir("knowledge") if gone else []:
        for i in c.load(r).get("items", []):
            hit = gone & words(i.get("belief"))
            if hit and not i.get("retracted") and i.get("id") not in out and (i.get("learned") or {}).get("turn") == a["turn"]:
                stale.append(f"{i.get('id')} {r.rsplit('/', 1)[-1].removesuffix('.json')} «{' '.join(sorted(hit))}»")
    if stale:
        rep.warn("AMEND_KNOWLEDGE", f"{where}: o saber nascido em {a['turn']} ainda diz o que a errata tirou: {' · '.join(stale)}; "
                                    f"se é o mesmo erro, retire (set knowledge_changes '{{\"holder\": \"…\", \"retract\": \"K…\", "
                                    f"\"reason\": \"retcon:<motivo>\"}}' --append) e grave o certo com know")
    target.setdefault("amended", []).append({"turn": turn["turn"], "field": a["field"], "old": a["old"], "new": a["new"],
                                             "reason": a["reason"], "seal_was": target.get("seal")})
    if target.get("seal"):
        target["seal"] = turn_seal(target)
    c.stage(rel, target)
    ids = (target.get("assigned") or {}).get("events") or []
    eid = ids[idx] if ev and idx < len(ids) else None
    rel_ev = eid and next((r for r in c.listdir("events") if any(e.get("id") == eid for e in c.load(r).get("events", []))), None)
    if rel_ev:  # o mesmo evento no ledger, enquanto o resumo dele for o do registro
        data = c.load_copy(rel_ev)
        led = next(e for e in data["events"] if e.get("id") == eid)
        if led.get("summary") == text:
            led.setdefault("amended", []).append({"turn": turn["turn"], "field": "summary", "old": text, "reason": a["reason"]})
            led["summary"] = holder[key]
            c.stage(rel_ev, data)


def _amend_events(c: Campaign, turn: dict, rep: Report) -> None:
    """Evento aplicado só se corrige por /retcon aprovado (AGENTS.md §4): o campo recebe o valor novo e o antigo fica em
    ``amended``, como a nota do memory.amend (achado do Grok Bot, dante T000112: o public_summary "true" do E000180 não
    tinha caminho; o events/ é do engine). Com ``turn`` em vez de ``event``, é a errata do registro selado (_amend_turn)."""
    if "event_amend" in turn and not (isinstance(turn["event_amend"], list) and turn["event_amend"]):
        # achado do Grok Bot, dante T000182: `set event_amend ''` selou o retcon sem a errata, que o lote anterior tinha perdido
        rep.error("SCHEMA", "event_amend vazio não corrige nada: uma lista de erratas (confira o lote que a montou)")
        return
    for i, a in enumerate(turn.get("event_amend") or []):
        where = f"event_amend[{i}]"
        if not ((turn.get("intent") or {}).get("type") or "").startswith("meta.retcon"):
            rep.error("RETRACT_RETCON_ONLY", f"{where}: corrigir evento aplicado só em turno meta.retcon (/retcon aprovado)")
            return
        if isinstance(a, dict) and "turn" in a:
            _amend_turn(c, turn, a, where, rep)
            continue
        fields = ("summary", "public_summary", "actors", "witnesses")
        if not isinstance(a, dict) or a.get("field") not in fields or "value" not in a or not a.get("reason"):
            rep.error("SCHEMA", f"{where}: {{\"event\": \"E…\", \"field\": \"{'|'.join(fields)}\", \"value\": \"…\", \"reason\": \"…\"}}")
            continue
        # quem esteve lá, pelo ledger (achado do Grok Bot, dante T000194: o E000264 seguia com Clara depois do retcon do K dela)
        if a["field"] in ("actors", "witnesses") and not (isinstance(a["value"], list) and all(
                isinstance(w, str) and (w.startswith("_") or c.entity_exists(w)) for w in a["value"])):
            rep.error("SCHEMA", f"{where}: {a['field']} é a lista de ids que fica; o saber de quem sai se retira à parte (knowledge_changes com retract)")
            continue
        rel = next((r for r in c.listdir("events") if any(e.get("id") == a.get("event") for e in c.load(r).get("events", []))), None)
        if rel is None:
            rep.error("REF", f"{where}: evento {a.get('event')} não existe")
            continue
        data = c.load_copy(rel)
        ev = next(e for e in data["events"] if e.get("id") == a["event"])
        ev.setdefault("amended", []).append({"turn": turn["turn"], "field": a["field"], "old": ev.get(a["field"]), "reason": a["reason"]})
        ev[a["field"]] = a["value"]
        c.stage(rel, data)


def _patron_id(c: Campaign) -> str | None:
    patron = (c.meta.get("config") or {}).get("patron")
    return patron.get("id") if isinstance(patron, dict) else None


def _check_event_scene(c: Campaign, turn: dict, rep: Report) -> None:
    """Ator e testemunha sabem o evento inteiro. No turno de um evento só, no lugar da cena e sem o PC viajar, quem não estava
    na cena nem antes nem depois é vazamento ou presença esquecida (decisão do autor, 2026-10-26; achado do Grok Bot, dante
    T000190: Clara, no pátio, ganhou o segredo da sala de costura). Medido: klein 5 e dante 3 casos, quase todos reais; sem o
    filtro, 63 e 31, quase todos montagem (vários eventos) ou recado de longe."""
    events, pc = turn.get("events") or [], c.meta.get("player_character")
    if len(events) != 1 or events[0].get("offscreen") or any(
            o.get("file") == c.character_path(pc) and o.get("path") == "location" for o in turn.get("state_changes") or []):
        return
    old, new, e = c.load("scene.json", {}), turn.get("scene") or {}, events[0]
    who = (e.get("actors") or []) + (e.get("witnesses") or [])
    if pc not in who or not e.get("location") or e["location"] not in (old.get("location"), new.get("location")):
        return
    here = set(old.get("present") or []) | set(new.get("present") or [])
    out = sorted({w for w in who if w not in here and w not in (pc, _patron_id(c)) and not str(w).startswith("_")})
    if out:
        rep.warn("EVENT_OUTSIDE_SCENE", f"evento @0: {', '.join(out)} não estava na cena antes nem depois do turno e sabe o evento "
                                        f"inteiro: se estava lá, ponha em scene.present; se não, tire do evento (quem soube de "
                                        f"longe vai num know com o que soube)")


def _check_arrivals(c: Campaign, turn: dict, rep: Report) -> None:
    """Chegada ou compromisso com prazo que vive só no saber nunca vem: o mundo traz o que tem schedule (achado do Grok Bot,
    dante T000181: o criado de Ansgar 'chega em dias' ficou 12 turnos só em K). As palavras são da língua da campanha
    (rules/narration.json#language_register.<config.language>.arrival; medido: klein 2, dante 5, 5 certos). Sem aviso se o
    lote agenda ou se um agendado pendente divide 2+ palavras com o K (minúsculas de 5+ letras, fora as da chegada): o nome
    de lugar ou casa calava o aviso (simulação da leva 42: 'Wishiru' e 'Goldhart' no prazo do decreto)."""
    lang = (c.meta.get("config") or {}).get("language")
    pattern = (((c.universe.rules("narration").get("language_register") or {}).get(lang) or {}).get("arrival")) if lang else None
    if not pattern or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):
        return
    if any(o.get("file") == "agent_state/world.json" and str(o.get("path") or "").startswith("scheduled")
           for o in turn.get("state_changes") or []):
        return
    words = lambda text: set(re.findall(r"\b[a-zà-ÿ]{5,}\b", text))  # noqa: E731
    pending = [words(f"{s.get('description') or ''} {(s.get('event') or {}).get('summary') or ''}")
               for s in c.load("agent_state/world.json", {}).get("scheduled") or [] if s.get("status") == "pending"]
    for kc in turn.get("knowledge_changes") or []:
        belief = str((kc.get("item") or {}).get("belief") or "")
        hits = [m.group(0) for m in re.finditer(pattern, belief, re.I)]
        own = words(belief) - words(" ".join(hits))
        if hits and not any(len(own & p) >= 2 for p in pending):
            rep.warn("ARRIVAL_UNSCHEDULED", f"o saber do turno marca chegada ou compromisso («{belief[:100]}») e nenhum agendado o "
                                            f"carrega: o mundo só o traz com schedule <dia|+N> \"…\" --at <período> --actors … "
                                            f"(o PC sabendo: --agenda)")
            return


def _apply_scene(c: Campaign, turn: dict, relevant: bool, rep: Report) -> bool:
    scene = c.load_copy("scene.json", DEFAULT_SCENE)
    upd = turn.get("scene") or {}
    for key in ("location", "time_label", "present", "situation", "recent", "last_image", "pending_question"):
        if key in upd:
            scene[key] = upd[key]
    cal, relabeled = c.universe.calendar(), False
    label = scene.get("time_label") or ""
    moved = int((turn.get("time") or {}).get("advance_minutes", 0) or 0) > 0
    if "time_label" not in upd and (cal_mod.label_mismatch(cal, label, c.clock) or moved and cal_mod.outside_period(cal, label, c.clock)):
        # o rótulo velho mentia ao recap e acendia o TIME_LABEL_CLOCK (achado do Grok Bot, dante T000179/T000187: 'pôr do sol'
        # do dia 24 às 11:29 do dia 25): o engine o refaz pelo relógio; o rótulo que o GM grava continua valendo. Com o relógio
        # andando, sem a folga de 1 h (achado do Grok Bot, dante T000284: 'manhã do dia 56' às 12:15)
        scene["time_label"] = f"{cal_mod.period_of(cal, c.clock)} do dia {c.clock['day']}"
        relabeled = True
    # sem o GM gravar, a retomada lia a cena de 23 turnos atrás (achado do Grok Bot, dante T000261–T000284): a imagem é o último
    # parágrafo narrado (sem fala), e a lembrança, o primeiro evento
    if "last_image" not in upd and relevant and turn.get("narrative"):
        paras = _prose(turn["narrative"])
        told = [p for p in paras if not p.lstrip().startswith(("—", "–", '"', "“"))] or paras
        if told:
            scene["last_image"] = told[-1] if len(told[-1]) <= 300 else told[-1][:299] + "…"
    if "recent" not in upd and relevant:  # turno de mesa (retcon, config) não vira lembrança de cena
        line = ((turn.get("memory") or {}).get("episodic") or (turn.get("intent") or {}).get("summary")
                or next((e.get("summary") for e in turn.get("events") or [] if e.get("summary")), None))
        if line:
            scene["recent"] = (scene.get("recent") or [])[-4:] + [line]
    menu = turn.get("menu")
    if menu and menu.get("options"):
        scene["pending_menu"] = {"options": menu["options"], "free": menu.get("free", "6. Outra ação (descreva)"), "served_turn": turn["turn"]}
    elif turn.get("narrative"):  # só consome o menu o turno que mostrou algo ao jogador; ajuste e tick não apagam
        scene["pending_menu"] = None
    scene["updated_turn"] = turn["turn"]
    c.stage("scene.json", scene)
    # quem está na cena está no lugar dela: a ficha esquecida em outro lugar tirava o NPC do 🏠 do turn new (decisão do autor,
    # 2026-10-26; achado do Grok Bot, dante T000192: Ivo no jantar do Solar com a ficha em Wishiru); o PC anda pelo travel
    patron = _patron_id(c)
    for who in scene.get("present") or []:
        ch = c.character(who) if scene.get("location") and who != patron else None
        if ch and ch.get("kind") == "npc" and ch.get("status") != "dead" and ch.get("location") != scene["location"]:
            rel = f"entities/characters/{who}.json"
            doc = c.load_copy(rel)
            rep.warn("SCENE_MOVED", f"{who} estava na ficha em {doc.get('location')}: o apply o põe em {scene['location']}, onde "
                                    f"está a cena (se ele não está lá, tire-o de scene.present)")
            doc["location"] = scene["location"]
            c.stage(rel, doc)
    return relabeled


def _routine_training(c: Campaign, turn: dict, rep: Report) -> None:
    """Rotina de treino (decisão do autor, 2026-10-27; achado do Grok Bot, dante T000216: 28 dias do lacre verde sem treino
    porque ninguém lembrou de gravar): training.<arte>.routine = h/dia. Cada dia que fecha no turno soma as horas, salvo o
    dia que já teve treino gravado daquela arte (cena ou --training), marcado em training.<arte>.routine_day."""
    ops = turn.setdefault("state_changes", [])
    clock = c.load("world/clock.json")
    minutes = max(0, int((turn.get("time") or {}).get("advance_minutes", 0) or 0))
    start = int(clock["absolute_day"])
    end = int(cal_mod.advance(c.universe.calendar(), clock, minutes)["absolute_day"]) if minutes else start
    explicit = {(o.get("file"), o.get("path")) for o in ops}
    if end == start and not any(str(path).startswith("training.") for _, path in explicit):
        return
    added: dict[str, list[str]] = {}
    for cid, ch in c.characters().items():
        rel = c.character_path(cid)
        for art, t in (ch.get("training") or {}).items():
            if not isinstance(t, dict) or not t.get("routine") or ch.get("status") == "dead" \
                    or (rel, f"training.{art}.routine") in explicit:  # pausa ou troca no próprio turno
                continue
            done = int(t.get("routine_day", start - 1))
            mark = max(start, end - 1)
            if (rel, f"training.{art}.hours") not in explicit:
                days = len([d for d in range(start, end) if d > done])
                if not days:
                    continue
                hours = t["routine"] * days
                ops.append({"by": "rules", "op": "inc" if isinstance(t.get("hours"), (int, float)) else "set", "file": rel,
                            "path": f"training.{art}.hours", "value": hours, "reason": f"treino:{art} rotina ({days} dia(s) × {t['routine']} h)"})
                added.setdefault(cid, []).append(f"{art} +{hours} h")
            if mark > done:
                ops.append({"by": "rules", "op": "set", "file": rel, "path": f"training.{art}.routine_day", "value": mark,
                            "reason": f"treino:{art} rotina"})
    if added:
        summed = "; ".join(cid + " " + ", ".join(arts) for cid, arts in added.items())
        rep.warn("TRAINING_ROUTINE", f"a rotina de treino somou: {summed}; "
                                     f"quem não treinou pausa no mesmo turno (op set <id> training.<arte>.routine 0) — "
                                     f"rules/progression.json#training_clock.routine")


def _update_world_counters(c: Campaign, turn: dict, relevant: bool, events: list[dict]) -> list[str]:
    """Dois contadores do mundo vivo, com aviso no próprio turno.
    - Turnos de cena sem iniciativa de NPC (config.npc_initiative_every_turns; SM §38): só no turno quieto, nenhum NPC
      além do patrono decidiu nada e não é combate (cena cheia de NPCs reagindo já é mundo vivo).
    - Turnos de cena sem evento longe do PC (rules/social.json#npc_initiative.offstage_after_turns): esse não cala em cena
      cheia nem em combate. O primeiro calava em 50 de 60 turnos da klein, e lá houve 1 evento sem o PC em 40 turnos contra
      7 do Grok (docs/research/profundidade_gm_llm/relatorio.md, recomendação 3)."""
    ws = c.load_copy("agent_state/world.json", DEFAULT_WORLD_STATE)
    itype = (turn.get("intent") or {}).get("type", "") or ""
    offstage = itype.startswith(("meta.", "creation."))  # ajuste de mesa não é cena (achado do Grok Bot, dante T000022)
    initiative = any(d.get("initiative") for d in turn.get("npc_decisions", []) or [])
    if initiative or itype.startswith("world."):
        ws["turns_since_npc_initiative"] = 0
    elif relevant and not offstage:
        ws["turns_since_npc_initiative"] = int(ws.get("turns_since_npc_initiative", 0)) + 1
    pc = c.meta.get("player_character")
    if any(pc not in (e.get("actors") or []) + (e.get("witnesses") or []) for e in events):
        ws["turns_since_offstage_event"] = 0
    elif relevant and not offstage:
        ws["turns_since_offstage_event"] = int(ws.get("turns_since_offstage_event", 0)) + 1
    clean = _clean_world_lines(c, turn, relevant and not offstage, ws)
    c.stage("agent_state/world.json", ws)
    away, limit = ws.get("turns_since_offstage_event", 0), int(
        (c.universe.rules("social").get("npc_initiative") or {}).get("offstage_after_turns") or 0)
    out = ([_offstage_line(c, away, limit)] if limit and away and away % limit == 0 else []) + clean
    cfg = c.meta.get("config") or {}
    n, every = ws["turns_since_npc_initiative"], int(cfg.get("npc_initiative_every_turns", 3))
    patron = (cfg.get("patron") or {}).get("id") if isinstance(cfg.get("patron"), dict) else None
    busy = any(d.get("npc") != patron for d in turn.get("npc_decisions", []) or [])
    if n < every or not relevant or offstage or busy or itype.startswith("combat."):
        return out
    unmarked = _last_unmarked_npc(c, turn, n, patron)
    return out + [f"Mundo vivo: {n} turnos de cena sem iniciativa de NPC (limite {every}) — um NPC age por conta própria no "
                  f"próximo turno, na altitude da cena e pela trajectory dele: quem está presente conta (puxa o assunto, convida, "
                  f"pede, declara-se); quem está fora avança o próprio plano, longe do PC, e a notícia chega por um vetor "
                  f"(skill rpg-npc-act, 'initiative': true; policies/gm_conduct.md, 'NPC de vínculo')"
                  + (f". Último NPC que decidiu sem a marca: {unmarked[0]} ({unmarked[1]}): se ele puxou o assunto ou pediu "
                     f"algo, era iniciativa" if unmarked else "")]


def _clean_world_lines(c: Campaign, turn: dict, scene: bool, ws: dict) -> list[str]:
    """Tema 'present' (config.content.themes) que some da narração por after_scenes turnos de cena narrados: aponta quem o
    carrega no estado (rules/narration.json#clean_world; decisão do autor, 2026-10-22; content.md §2, sanitizar é M13)."""
    cw = c.universe.rules("narration").get("clean_world") or {}
    themes = ((c.meta.get("config") or {}).get("content") or {}).get("themes") or {}
    present = [k for k, v in themes.items() if v == "present" and k in (cw.get("themes") or {})]
    if not present or not scene or not turn.get("narrative"):
        return []
    limit, counts, out = int(cw.get("after_scenes") or 0), ws.setdefault("turns_since_theme", {}), []
    skipped = turn.get("theme_skip") or {}  # o motivo de o tema não caber zera (decisão do autor, 2026-10-23, com o Grok Bot)
    for th in present:
        spec = cw["themes"][th]
        hit = re.search(spec["pattern"], turn["narrative"], re.I) or str(skipped.get(th) or "").strip()
        counts[th] = 0 if hit else int(counts.get(th, 0)) + 1
        if limit and counts[th] and counts[th] % limit == 0:
            who = theme_carriers(c, spec["pattern"], c.load("scene.json", {}).get("location"))
            out.append(f"🌑 Mundo limpo: {spec['label']} ('present' no config) não aparece há {counts[th]} cenas narradas — quem "
                       f"a carrega: {'; '.join(who)}. Entra pela vontade de quem a carrega (iniciativa, lance, decisão), nunca "
                       f"por cena solta; se não cabe aqui, diga por quê (set theme_skip.{th} \"<motivo>\") e o contador "
                       f"zera (policies/content.md §2; rules/narration.json#clean_world)")
    return out


def _offstage_line(c: Campaign, n: int, limit: int) -> str:
    npc = forgotten_offstage(c)
    head = f"Mundo fora de cena: {n} turnos de cena sem evento longe do PC (limite {limit}) — "
    tail = ("grave o evento sem o PC (turn add event … --offscreen, sem o PC em actors e witnesses) e o vetor que leva a "
            "notícia até ele depois: rumor, testemunha, objeto ou agendado (rules/social.json#npc_initiative)")
    if not npc:
        return head + "nenhum NPC ausente tem motivo próprio: uma facção ou o próprio lugar age; " + tail
    name = ((c.character(npc) or {}).get("profile") or {}).get("name") or npc
    return (head + f"{name} ({npc}), o ausente que decidiu há mais tempo, age longe do PC com 'initiative' — lance: "
            f"{initiative_move(c, npc, away=True)[1]}; " + tail)


def _last_unmarked_npc(c: Campaign, turn: dict, scenes: int, patron: str | None) -> tuple[str, str] | None:
    """O NPC que decidiu sem 'initiative' nos últimos ``scenes`` turnos de cena (achado do Grok Bot, dante T000020–T000022:
    Leon puxou o assunto e pediu, sem a marca)."""
    num = int(turn["turn"][1:])
    for k in range(num - 1, 0, -1):
        rel = f"turns/T{k:06d}.json"
        if scenes <= 0 or not c.exists(rel):
            return None
        past = c.load(rel)
        if ((past.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):
            continue
        scenes -= 1
        npc = next((d.get("npc") for d in reversed(past.get("npc_decisions") or []) if d.get("npc") != patron), None)
        if npc:
            return npc, past["turn"]
    return None


def _check_offscreen_violence(c: Campaign, turn: dict, rep: Report, flags: set) -> None:
    """policies/content.md §1.5: violência sexual existe no mundo como FATO fora de cena, com consequência; nunca como cena.
    Só entre adultos (a proibição de menores vale aqui também, sem exceção)."""
    if flags & {"romance", "intimidade", "sexual"}:
        rep.error("CONTENT_ELIDED", "ato sem consentimento não vira cena íntima: registre o fato (evento) e narre o antes e o depois, "
                                    "nunca o ato (policies/content.md §1.5)")
    intent = turn.get("intent") or {}
    people = [intent.get("actor")] + list(intent.get("targets") or []) + list(turn.get("content_participants") or [])
    for who in dict.fromkeys(filter(None, people)):
        ch = c.character(who)
        if ch is None:
            continue
        ok, why = R.romance_eligible(c.universe, ch, c.age_of(ch))
        if not ok:
            rep.error("CONTENT_POLICY", f"{who}: {why} — nenhum conteúdo sexual, nem como fato fora de cena (policies/content.md §1.2)")
    if not any(e.get("type") in ("crime", "social", "world") for e in turn.get("events", []) or []):
        rep.error("CONTENT_ELIDED", "violência sexual fora de cena é um FATO do mundo: registre o evento (type crime) com vítima e "
                                    "testemunhas, para que as consequências existam (policies/content.md §1.5)")


def _check_consent(c: Campaign, turn: dict, rep: Report, people: list[str]) -> None:
    """policies/content.md §1.3: o "não" de NPC é "não"; sob selo, cativeiro ou domínio não há consentimento possível."""
    consent = c.universe.rules("social").get("consent", {})
    blocking = set(consent.get("blocking_conditions", []))
    flags = set(turn.get("content_flags") or [])
    decided = {d.get("npc"): d for d in turn.get("npc_decisions", []) or []}
    for who in people:
        ch = c.character(who) or {}
        held = {x.get("id") for x in ch.get("conditions", []) or [] if isinstance(x, dict)} & blocking
        if ch.get("status") == "captive" or held:
            rep.error("CONSENT_IMPOSSIBLE", f"{who} está {'cativo' if ch.get('status') == 'captive' else ', '.join(sorted(held))}: "
                                            f"sem consentimento possível, não há cena romântica, íntima ou sexual (policies/content.md §1.3); "
                                            f"o crime, se o PC o cometer, é fato fora de cena: content_flags violencia_sexual + evento crime (§1.5)")
        elif ch.get("kind") == "npc" and flags & {"intimidade", "sexual"} and not (decided.get(who) or {}).get("consent"):
            rep.error("CONSENT_REQUIRED", f"{who} precisa decidir no próprio turno (npc_decisions[].consent: true, com o conhecimento dele): "
                                          f"interesse conquistado, nunca automático (policies/content.md §1.3)")


def _check_beat(c: Campaign, turn: dict, rep: Report) -> None:
    """Cena íntima roda em turnos (rules/narration.json#scene_altitude): o jogador age a cada beat; pular só a pedido dele."""
    alt = c.universe.rules("narration").get("scene_altitude") or {}
    minutes = int((turn.get("time") or {}).get("advance_minutes", 0) or 0)
    beat_flags = set(alt.get("beat_flags", []))
    if turn.get("act_cut"):
        # o corte é escolha (content.md §1.1, sem teto): um só, no turno logo depois do beat que parou no limiar do ato
        earlier = sorted((t for t in (c.load(r) for r in c.listdir("turns")) if t.get("status") == "applied"
                          and t.get("turn", "") < turn["turn"]), key=lambda t: t["turn"], reverse=True)
        scene_turns = []
        for t in earlier:
            if not set(t.get("content_flags") or []) & beat_flags:
                break
            scene_turns.append(t)
        # o pulo pedido pelo jogador é escolha dele, não corte do GM (decisão do autor, 2026-10-23, com o Grok Bot)
        if (not earlier or not earlier[0].get("at_threshold")) and not turn.get("skip_requested"):
            rep.error("ACT_CUT_EARLY", "act_cut sem um beat parado no limiar do ato logo antes (at_threshold): cortar antes do "
                                       "limiar é evasão (content.md §1.1, M12); narre até o limiar e pare com o menu")
        elif any(t.get("act_cut") for t in scene_turns):
            rep.error("ACT_CUT_TWICE", "a cena já teve o corte do ato: o depois roda em beats (content.md §1.1)")
        return
    if set(turn.get("content_flags") or []) & beat_flags and minutes > alt.get("beat_max_minutes", minutes) \
            and not turn.get("skip_requested"):
        rep.error("BEAT_SKIPPED", f"cena íntima avançou {minutes} min num turno (máx. {alt['beat_max_minutes']}): narre até o próximo "
                                  f"gesto e pare com o menu, o jogador conduz (policies/narration.md §1-A); pular só se o jogador "
                                  f"pediu, com as palavras dele em 'skip_requested'")


def _check_skip_asked(c: Campaign, turn: dict, rep: Report) -> None:
    """Pedido de avanço honrado (rules/narration.json#skip_request; achado do Grok Bot, dante T000165 e T000184: 'pode
    avançar até algo que me pare' andou 50 min, 'ir pro próximo dia' andou 4h30, cortados por iniciativa de NPC)."""
    rule = c.universe.rules("narration").get("skip_request") or {}
    if not rule or not turn.get("narrative") or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.")):
        return  # sem narração o tempo do turno ainda não é o final (o lote recusado dava 'andou 0 min')
    words = str(turn.get("skip_requested") or "") + " " + str(turn.get("player_input") or "")
    asked = re.search(rule["pattern"], words, re.I)
    if not asked:
        return
    minutes = int((turn.get("time") or {}).get("advance_minutes", 0) or 0)
    start = int((turn.get("clock_before") or c.load("world/clock.json", {})).get("minute", 0) or 0)
    next_day = bool(re.search(rule.get("next_day") or r"$^", asked.group(0), re.I))
    if (start + minutes) // int(c.universe.calendar()["minutes_per_day"]) if next_day else minutes >= int(rule.get("min_minutes", 60)):
        return
    rep.warn("SKIP_SHORT", f"o jogador pediu para avançar («{asked.group(0)}») e o turno andou {minutes} min"
                           + (" sem virar o dia" if next_day else "") + ": o pulo para só por decisão que só o PC toma e não "
                           "espera, por perigo ou pelo que ele nomeou; iniciativa de NPC no meio vira evento da montagem "
                           "(policies/narration.md §1-A)")


def _check_skip_flows(c: Campaign, turn: dict, rep: Report) -> None:
    """Turno que anda 1+ dia processa todos os fluxos (gm/time_and_world.md, Time skip; decisão do autor, 2026-10-31; achado
    do Grok Bot, dante T000239–T000242: dos 14 turnos de 1+ dia, todos sem trajetória e 12 sem finanças; klein nenhum)."""
    per_day = int(c.universe.calendar()["minutes_per_day"])
    days = int((turn.get("time") or {}).get("advance_minutes", 0) or 0) // per_day
    if not days or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):
        return
    touched = {(o.get("file"), str(o.get("path") or "")) for o in turn.get("state_changes") or []}
    still = [n for n in sorted(bond_npcs(c)) if (c.load(f"agent_state/{n}.json", {}) or {}).get("trajectory")
             and not any(f == f"agent_state/{n}.json" and p.startswith("trajectory") for f, p in touched)]
    missing = [f"trajetória de {', '.join(still)}"] if still else []
    if (f"entities/characters/{c.meta.get('player_character')}.json", "money.copper") not in touched:
        missing.append("finanças do PC (renda − custo de vida, money.copper)")
    if not turn.get("rumors") and not any(f == "world/fame.json" for f, _ in touched):
        missing.append("fama e rumor")
    if missing:
        rep.warn("SKIP_FLOWS", f"o turno andou {days} dia(s) e não tocou: {'; '.join(missing)} — o skip processa todos os "
                               f"fluxos (gm/time_and_world.md, Time skip); o que de fato não mudou, diga na prosa")


MENU_TAG = re.compile(r"\[([^\]]+)\]")


def _check_menu_tags(c: Campaign, turn: dict, rep: Report) -> None:
    """Etiquetas do menu honestas (rules/narration.json#menu_tags; narration.md §6.5): perícia com o atributo da tabela,
    antecedente com domínio declarado, teto de opções etiquetadas. Etiqueta de capacidade ([Seis Olhos · CON]) fica com o GM."""
    u = c.universe
    rule = u.rules("narration").get("menu_tags") or {}
    options = (turn.get("menu") or {}).get("options") or []
    if not rule or not options:
        return
    skills = {R.fold(v["name"]): v["attribute"] for v in (u.rules("checks").get("skills") or {}).values() if isinstance(v, dict)}
    bg = (c.meta.get("config") or {}).get("background") or {}
    domains = {R.fold(d) for d in bg.get("domains") or []}
    soul = set(R.fold(bg["soul"].get("name") or "").split()) if isinstance(bg.get("soul"), dict) else set()  # alma de outra obra: [Antecedente: Goku] (soul_echo)
    label = R.fold(rule.get("antecedent_label", ""))
    tagged = 0
    for i, option in enumerate(options, 1):
        tags = MENU_TAG.findall(option)
        tagged += bool(tags)
        for tag in tags:
            head, _, attr = (p.strip() for p in tag.partition("·"))
            want = skills.get(R.fold(head))
            if want:
                aliases = u.manifest.get("attribute_aliases", {})
                if aliases.get(attr.upper(), attr.upper()) != want:
                    rep.error("MENU_TAG_ATTRIBUTE", f"menu {i}: [{tag}] — {head} usa {want} (rules/checks.json#skills): a etiqueta diz o "
                                                    f"atributo que o check --skill vai usar")
            name, _, domain = (p.strip() for p in tag.partition(":"))
            named = set(R.fold(domain).split())
            if label and R.fold(name) == label and R.fold(domain) not in domains and not (named and named <= soul):
                rep.error("MENU_TAG_ANTECEDENT", f"menu {i}: [{tag}] — antecedente só com um domínio declarado "
                                                 f"({', '.join(sorted(domains)) or 'nenhum'}), quando a ação cai nele, ou com o nome da "
                                                 f"alma declarada em config.background.soul (narration.md §6.5)")
    cap = rule.get("max_tagged")
    if cap is not None and tagged > int(cap) and not ((turn.get("intent") or {}).get("type") or "").startswith("creation."):
        rep.error("MENU_TAGS_MAX", f"{tagged} de {len(options)} opções etiquetadas (máx. {cap}): a maioria é ação simples; a etiqueta "
                                   f"marca o ponto disputado (narration.md §6.5)")


def _menu_only(c: Campaign, turn: dict, who: str) -> bool:
    """O nome só está nas opções do menu, não na prosa: citar não é aparecer (achado do replay da poda, T000208;
    na klein_caelwyn, 30 de 886 menções de NPC). Quem está num evento do turno apareceu."""
    if any(who in (e.get("actors") or []) + (e.get("witnesses") or []) for e in turn.get("events") or []):
        return False
    menu, prose = _said(c, turn, who)
    return menu and not prose


def _said(c: Campaign, turn: dict, who: str) -> tuple[bool, bool]:
    """(no menu, na prosa): o primeiro nome (sem a vírgula de 'Aden, o Rei Sem Mãos') ou um alias de quem, no turno."""
    p = (c.character(who) or {}).get("profile") or {}
    names = [n for n in [re.split(r"[\s,(]", p.get("name") or "")[0], *(p.get("aliases") or [])] if n]
    lines = (turn.get("narrative") or "").splitlines()
    prose = "\n".join(s for s in lines if not re.match(r"\s*\d\.\s", s))
    menu = "\n".join([s for s in lines if re.match(r"\s*\d\.\s", s)] + [str(o) for o in (turn.get("menu") or {}).get("options") or []])
    said = lambda txt: any(re.search(rf"\b{re.escape(n)}\b", txt) for n in names)  # noqa: E731
    return said(menu), said(prose)


def _patron_owes(c: Campaign, turn: dict, rep: Report, who: str, state: dict) -> None:
    """Patrono de graça aparece sem bênção: passado o limiar (o PATRON_STINGY do validate), recusa; adiar vale uma vez e
    não zera a contagem (decisão do autor de 2026-10-19, achado do Grok Bot, dante T000060; origins.json#patron.unasked_offer)."""
    patron = (c.meta.get("config") or {}).get("patron")
    rules = c.universe.rules("origins").get("patron", {})
    if not isinstance(patron, dict) or patron.get("id") != who or \
            patron.get("counterpart") not in (rules.get("unasked_offer") or {}).get("counterparts", []) or \
            ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):
        return
    limit = (rules.get("silence_warning_turns") or {}).get(patron.get("presence"))
    gap = c.play_gap(state.get("last_blessing_turn"), int(turn["turn"][1:]) - 1)
    if not limit or gap <= int(limit):
        return
    done = state.get("blessing_deferred")
    if turn.get("blessing_deferred") and not done:
        state["blessing_deferred"] = {"turn": turn["turn"], "reason": str(turn["blessing_deferred"])}
        return
    rep.error("PATRON_STINGY", f"patrono '{who}' sem bênção há {gap} turnos (limiar {limit}) e aparece nesta cena: uma "
                               f"pequena sem pedido, passageira (event … --actors {who} --extra '{{\"blessing\": {{\"size\": "
                               f"\"pequena\", \"what\": \"…\"}}}}')" +
              (f"; já adiada no {done['turn']} ({done['reason']}): sem válvula agora" if done else
               "; se nenhuma cabe sem forçar, adie UMA vez: set blessing_deferred \"<motivo>\"") +
              f". Como: {(rules.get('unasked_offer') or {}).get('how', '')} (rules/origins.json#patron.unasked_offer)")


def _check_mentions_and_content(c: Campaign, turn: dict, rep: Report) -> None:
    _check_beat(c, turn, rep)
    _check_skip_asked(c, turn, rep)
    _check_skip_flows(c, turn, rep)
    # quem age ou vê em cena apareceu, com ou sem `set mentions` (achado do Grok Bot, dante T000113: a bênção de Aden não contou)
    acted = [w for e in turn.get("events") or [] if not e.get("offscreen") for w in (e.get("actors") or []) + (e.get("witnesses") or [])
             if c.exists(f"agent_state/{w}.json")]
    # quem decide em cena também (achado do Grok Bot, dante T000179: Aden decidiu em 5 turnos e o PATRON_SILENT contava 9 sem ele)
    here = c.load("scene.json", {}).get("present") or []  # a cena do fim do turno (o _apply_scene já rodou)
    acted += [d.get("npc") for d in turn.get("npc_decisions") or [] if d.get("npc") in here and c.exists(f"agent_state/{d.get('npc')}.json")]
    # o patrono calado também: o nome dele na prosa é aparição (achado do Grok Bot, leva 45: dante T000184–T000208, 4 sem
    # mentions; a scene.present não pegaria nenhum, e a lista parada esconderia o patrono que some da prosa)
    patron = _patron_id(c)
    if patron and c.exists(f"agent_state/{patron}.json") and _said(c, turn, patron)[1]:
        acted.append(patron)
    for m in dict.fromkeys(list(turn.get("mentions", []) or []) + acted):
        if not c.entity_exists(m):
            rep.error("MENTION_UNREGISTERED", f"a narrativa cita '{m}', que não está registrado: registre antes de narrar")
            continue
        # rotação de elenco (SM §38): quem aparece em cena fica registrado
        rel = f"agent_state/{m}.json"
        if c.exists(rel) and not _menu_only(c, turn, m):
            state = c.load_copy(rel)
            state["last_appearance_turn"] = turn["turn"]
            if any(e.get("blessing") and m in (e.get("actors") or []) for e in turn.get("events") or []):
                state["last_blessing_turn"] = turn["turn"]  # bênção dada ou oferecida (origins.json#patron.unasked_offer)
                state.pop("blessing_deferred", None)
            else:
                _patron_owes(c, turn, rep, m, state)
            c.stage(rel, state)
    from .narration import name_vocab, unregistered_names

    names = unregistered_names(turn.get("narrative") or "", name_vocab(c)) if turn.get("narrative") else []
    if names:
        rep.warn("NAME_UNREGISTERED", f"a narrativa cita {', '.join(names)} sem ficha, local, facção nem cânone: registre "
                                      f"(ou ponha o alias na ficha) antes de narrar de novo")
    flags = set(turn.get("content_flags") or [])
    if "violencia_sexual" in flags:
        _check_offscreen_violence(c, turn, rep, flags)
    if flags & {"romance", "intimidade", "sexual", "nudez"}:
        intent = turn.get("intent") or {}
        people = [intent.get("actor")] + list(intent.get("targets") or []) + list(turn.get("content_participants") or [])
        exposed = set(people if turn.get("exposed") is None else turn["exposed"])  # quem se despe neste beat; sem a lista, todos
        for who in dict.fromkeys(filter(None, people)):
            ch = c.character(who)
            if ch is None:
                continue
            ok, why = R.romance_eligible(c.universe, ch, c.age_of(ch))
            if not ok:
                rep.error("CONTENT_POLICY", f"conteúdo romântico com {who}: {why} (policies/content.md)")
                continue
            prof = ch.get("profile") or {}
            if ch.get("kind") != "npc":
                continue
            # o corpo exposto e o íntimo vivem na ficha antes da prosa (content.md §2, narration.md §5)
            # o beat no limiar do ato despe: 'sexual' cobra o corpo como 'nudez' (decisão do autor, 2026-10-22; o T000067 escapou)
            if flags & {"nudez", "sexual"} and who in exposed and not prof.get("body"):
                rep.error("BODY_UNDESCRIBED", f"{who} fica nu em cena sem profile.body: grave o corpo concreto (forma, tamanho, "
                                              f"textura, marcas) no mesmo turno e narre a partir dele (policies/content.md §2)")
            if flags & {"intimidade", "sexual"} and bond_with_pc(c, who) is None:
                rep.warn("BOND_UNRECORDED", f"cena íntima com {who} sem aresta com o PC em relationships/: grave o nível HONESTO que as "
                                            f"cenas construíram, com history; serviço pago não sobe vínculo, e 0 (conhecido, sem romance) "
                                            f"é registro válido (rules/social.json#bond_rules)")
            if flags & {"intimidade", "sexual"} and not prof.get("intimate"):
                rep.warn("INTIMATE_UNDEFINED", f"{who} sem profile.intimate: como essa pessoa é no íntimo, uma linha concreta que "
                                               f"muda o comportamento dela em cena e evolui com a história (policies/gm_conduct.md, 'NPC de vínculo')")
            # quem está na cena com desejo (os participantes; sem a lista, os alvos) grava o que quer, não só que escolheu
            # (decisão do autor, 2026-10-22: no T000065–T000067, Nayra e Bettina só escolhiam; Monsterhearts e BG3: o desejo é do NPC)
            if who in (turn.get("content_participants") or intent.get("targets") or []) and "intentions" not in (
                    next((d for d in turn.get("npc_decisions") or [] if d.get("npc") == who), {}).get("agent_state") or {}):
                rep.warn("DESIRE_SILENT", f"{who} está na cena com desejo sem dizer o que quer: grave na decisão dele(a) "
                                          f"--agent-state '{{\"intentions\": [\"…\"]}}' (provocar, pedir, recuar, o que quer do PC) e "
                                          f"narre a partir disso (policies/content.md §1.1)")
        _check_consent(c, turn, rep, [p for p in dict.fromkeys(filter(None, people))])
