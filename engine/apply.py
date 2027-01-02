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
from .campaign import Campaign, safe_rel
from .errors import EngineError, Report
from .domain import check_seasons
from .sm_rules import check_reward_overdue, check_rewards
from .magic import check_casts
from . import grimoire
from . import rules as R
from . import festival, genealogy
from . import outside_powers as outside
from .narration import _prose, free_line, soundtrack_line_warning, unseen_rolls
from .ops import apply_op
from .permissions import check as perm_check, load_permissions
from . import external
from .validate import mold_issues, seal_issue, stage_state_seal, technique_issues, turn_seal, validate_campaign
from . import civic, coalition, company, fame, gifts, group, house, opt_in, portals, shop
from .checks import check_killing_intent
from .world import compute_tick, contest_issue, recovery_due, rested, scene_city, scheduled_tick, theme_canon, theme_carriers, theme_fact_echo, theme_holders
from .apply_base import DEFAULT_SCENE, _reasons_for, turn_rel
from .apply_domain import (_check_fame_and_devotion, _check_fame_audience, _check_fame_due, _check_feat_marked, _check_laws, _check_population, _check_quest_card, _check_quest_scale,
                           _check_position_scope, _check_seal_transfers, _check_treasury, _check_treaties, _check_world_layers)
from .apply_memory import (_amend_events, _append_events, _apply_events, _apply_facts, _apply_knowledge, _apply_memory, _apply_rumors,
                           _check_mystery_means, _fulfill_scheduled, _resolve_truth_refs)
from .portrait import check_portrait_touched
from .apply_narrative import (_check_combat_round, check_pc_never, _check_mentions_and_content, _check_menu_day, _check_menu_edge, _check_menu_repeat, _check_menu_tags, check_time_span, _patron_id, check_consequence_lines, check_narrated_pools, check_narrated_money,
                               check_desire, check_prose_tics, check_taste_word)
from .apply_npc import (_appeared_before, _check_agenda_met, _check_arrivals, _check_schedule_reach, _check_event_scene, _check_npc_decisions, _check_private_scene, _check_ties,
                        _last_unmarked_npc, check_npc_shape,
                        _offstage_line)
from .apply_rolls import _check_roll_refs, _check_rolls
from .apply_sheet import (_condition_share, _check_absorption, _check_pool_gain, _check_asleep, _check_sealed, _check_blessing_stage, _check_world_voice, _check_attitude_review, _check_attitude_steps, _check_bond_review, _check_intimate_kept, _check_intimate_review, _check_bond_steps, _mark_traits, _check_death_saves, _check_guild_promotion,
                          _check_heritage_release, _check_marriages, _check_patron_hidden, _check_place_names, _check_canon_links, _check_promotion,
                          _check_race_and_venue,
                          _check_release_unlock, _check_training, _rank_or_none)


DEFAULT_WORLD_STATE = {"last_tick": None, "turns_since_npc_initiative": 0, "turns_since_offstage_event": 0, "scheduled": []}
# campos que o engine escreve no registro (o turn add recusa; o teto de tamanho não os conta)
ENGINE_FIELDS = {"turn", "session", "base_revision", "status", "applied", "clock_before", "revision_after", "clock_after",
                 "assigned", "world_tick", "applied_at", "rolls", "casts", "resources", "oracle", "seal", "resealed", "amended", "sage_cues",
                 "local_time"}
# registro de estado que o GM escreve: fora do teto de tamanho no turno de cena (o que precisa ficar gravado não se corta)
TURN_RECORD = ("state_changes", "knowledge_changes", "events", "facts", "rumors", "npc_decisions", "memory")
# as chaves que cada pedaço do turno pode ter (docs/state_format.md): a de fora ia solta ao ledger, ou sumia calada no fato
# (achado dante_silbern T000215: 'public' no lugar de 'public_summary'; medido nas duas mesas: só ele e o 'source' de 7 fatos)
PIECE_KEYS = {
    "events": ("type", "summary", "public_summary", "actors", "witnesses", "location", "importance", "offscreen", "faction",
               "hostile_to", "cause", "creature_rank", "domain", "fulfills", "feat", "feat_rank", "arc_milestone", "echo_of",
               "echo_kind", "reward_of", "reward", "blessing", "world_voice", "happened", "auto_knowledge", "day", "minute"),
    "facts": ("statement", "about", "tags", "secret", "by", "domain", "retract", "reason", "oracle_of"),
    "rumors": ("statement", "origin", "about", "accurate", "about_event", "started_day", "reach", "rumor", "as", "as_why",
               "fame_settled", "retract", "reason", "weight"),
    "knowledge_changes": ("holder", "item", "retract", "reason", "label", "group"),
    "npc_decisions": ("npc", "decision", "uses_knowledge", "perceived", "agent_state", "checked", "motive", "initiative", "keeps",
                      "consent", "stance", "fulfills", "refused"),
    "state_changes": ("by", "op", "file", "path", "value", "reason", "match"),
}
KNOWLEDGE_ITEM_KEYS = ("belief", "about", "source", "confidence", "via", "fact", "event", "link", "limit", "secret", "accurate", "domain",
                       "sealed", "reach", "as", "mask")
PIECE_KEY_MEANT = {"facts": {"source": "by"}}  # o nome que o Mestre usou e o que ele quis (klein: o source dos fatos = quem o fixou)


def xp_unpaid(c: Campaign, turn: dict) -> str | None:
    """O Sistema paga o xp do monstro que o Jogador mata ou ajuda a matar (rules/progression.json#levels.xp_by_kill). Monstro do
    outro lado do encontro morto no turno, sem op stats.xp de reason abate no PC: o op pronto (klein T000068: 11 goblins E, 0 xp)."""
    from collections import Counter

    from .checks import target_rank
    from .combat import encounter_sides

    u, pc = c.universe, c.meta.get("player_character")
    kill = ((u.rules("progression").get("levels") or {}).get("xp_by_kill") or {})
    pcf = c.character_path(pc) if pc else None
    if not kill.get("by_rank") or not pcf or not isinstance(((c.load(pcf, {}) or {}).get("stats") or {}).get("level"), int):
        return None
    ops = turn.get("state_changes") or []
    if any(o.get("file") == pcf and o.get("path") == "stats.xp" and str(o.get("reason") or "").startswith("abate") for o in ops):
        return None
    from .troops import serves

    sides = encounter_sides(c, turn.get("turn"))
    # a sombra que limpa longe do Jogador também paga o xp a ele (rules/system.json#shadows.away, DEV-20261208-SL-60)
    mine = sides.get(pc) or next((s for cid, s in sides.items() if serves(c.character(cid), pc)), None)
    due = Counter()
    for o in ops:
        f = str(o.get("file") or "")
        if mine is None or o.get("path") != "status" or o.get("value") != "dead" or not f.startswith("entities/characters/"):
            continue
        cid = f[len("entities/characters/"):-5]
        ch = c.load(f, {}) or {}
        rank = target_rank(c, ch, None, None) if isinstance(ch.get("monster"), dict) else None  # o rank do monstro (SM §45)
        if rank and sides.get(cid) not in (None, mine):
            due[(rank, bool(ch["monster"].get("boss")))] += 1
    if not due:
        return None
    total = sum(kill["by_rank"].get(r, 0) * (kill.get("boss_factor", 1) if boss else 1) * n for (r, boss), n in due.items())
    why = ", ".join(f"abate:{r}:{n}" + (" (chefe)" if boss else "") for (r, boss), n in due.items())
    return (f"{sum(due.values())} monstro(s) morto(s) na luta do Jogador sem o xp: op inc {pcf} stats.xp {total}, reason {why} "
            f"(rules/progression.json#levels.xp_by_kill; o nível que a tabela alcançar sobe junto)")

def near_key(field: str, key: str, keys: tuple) -> str | None:
    """O nome do formato que o Mestre quis dizer: o medido, ou um parecido."""
    from difflib import get_close_matches

    meant = PIECE_KEY_MEANT.get(field, {}).get(key)
    return meant or next(iter(get_close_matches(key, keys, n=1, cutoff=0.5)), None)


def piece_key_errors(turn: dict) -> list[str]:
    """Chave fora do formato em cada pedaço do turno, com o nome certo quando há um parecido."""
    def bad(where: str, path: str, kind: str, node, keys: tuple) -> list[str]:
        out = []
        for k in sorted(set(node) - set(keys)) if isinstance(node, dict) else []:
            near = near_key(kind, k, keys)
            out.append(f"{where}: chave '{k}' fora do formato" + (f" (é '{near}'?)" if near else "")
                       + f"; vale: {', '.join(keys)}. No turn add: drop {path}.{k}" + (f", e set {path}.{near} …" if near else ""))
        return out
    errs = []
    for field, keys in PIECE_KEYS.items():
        pieces = turn.get(field)
        for i, piece in enumerate(pieces if isinstance(pieces, list) else []):
            where = f"evento {i}" if field == "events" else f"{field}[{i}]"  # 'evento n' é o que o montador acha (WHERE)
            errs += bad(where, f"{field}[{i}]", field, piece, keys)
            if field == "knowledge_changes" and isinstance(piece, dict):
                errs += bad(f"{where}.item", f"{field}[{i}].item", "item", piece.get("item"), KNOWLEDGE_ITEM_KEYS)
    return errs


class ApplyResult(dict):
    pass


def _rewind_clock(c: Campaign, turn: dict, rep: Report, minutes: int) -> dict | None:
    """``time.rewind_to {turn, annuls?}`` num meta.retcon: o relógio volta ao clock_before do turno anulado, se nenhum evento
    de turno aplicado depois dele fica de pé (os de 'annuls' e os do tipo retcon não contam). Decisão do autor 2026-12-04
    (pop-up do DEV-20261204-SL-45, klein T000147: os 13 minutos do turno anulado ficavam como tempo do PC). Também confere
    que ``retracted`` (o arquivo criado por turno anulado) só se grava em meta.retcon."""
    meta = ((turn.get("intent") or {}).get("type") or "").startswith("meta.retcon")
    for op in turn.get("state_changes") or []:
        if op.get("path") == "retracted" and not meta:
            rep.error("RETRACT_RETCON_ONLY", f"{op.get('file')}: retracted só em turno meta.retcon (/retcon aprovado)")
    rew = (turn.get("time") or {}).get("rewind_to")
    if rew is None:
        return None
    if not meta:
        rep.error("TIME_BACKWARDS", "time.rewind_to só em turno meta.retcon (/retcon aprovado)")
        return None
    anchor = rew.get("turn") if isinstance(rew, dict) else rew
    annuls = set((rew.get("annuls") if isinstance(rew, dict) else None) or []) | {anchor}
    t0 = c.load(f"turns/{anchor}.json", {}) if anchor else {}
    if t0.get("status") != "applied" or not isinstance(t0.get("clock_before"), dict):
        rep.error("REWIND_TURN", f"time.rewind_to: {anchor!r} não é turno aplicado com clock_before")
        return None
    if minutes:
        rep.error("REWIND_TURN", "time.rewind_to com advance_minutes: o retcon volta o relógio, um turno de jogo depois o anda")
        return None
    standing = []
    for rel in c.listdir("turns"):
        tid = rel.rsplit("/", 1)[-1].removesuffix(".json")
        t = c.load(rel, {})
        if tid <= anchor or tid in annuls or t.get("status") != "applied" or tid == turn.get("turn"):
            continue
        standing += [f"{tid}:{e.get('summary', '')[:40]}" for e in t.get("events") or [] if e.get("type") != "retcon"]
    if standing:
        rep.error("REWIND_BLOCKED", f"o relógio não volta a {anchor}: eventos depois dele ficam de pé ({'; '.join(standing[:5])}); "
                                    f"anule os turnos deles em time.rewind_to.annuls ou não volte o relógio")
        return None
    absday, minute = int(t0["clock_before"]["absolute_day"]), int(t0["clock_before"]["minute"])
    year, season, day = cal_mod.from_absolute(c.universe.calendar(), absday)
    return {**c.load_copy("world/clock.json"), "year": year, "season": season, "day": day, "absolute_day": absday, "minute": minute}


def apply_turn(c: Campaign, ref: str, dry_run: bool = False) -> ApplyResult:
    """Tudo ou nada: qualquer falha descarta o que estava em staging. ``dry_run`` valida tudo e descarta no fim
    (o montador de turno valida cada lote assim, sem cópia das regras: engine/turns.py#add_pieces)."""
    from .workspace import dirty_warning, scratch_warning

    extra = [] if dry_run else [w for w in (dirty_warning(c), scratch_warning(c)) if w]
    try:
        result = _apply_turn(c, ref, dry_run)
        if extra:
            result.setdefault("warnings", []).extend(extra)
        return result
    except ValidationFailed as exc:
        exc.report.warnings.extend(extra)
        c.discard()
        raise
    except BaseException:
        c.discard()
        raise



PENDING_OK = ("NARRATIVE_MISSING", "MENU_UNRECORDED")  # o `turn add` os carrega pendentes: a narração e o menu podem vir em lotes
PLAY_EXEMPT = ("meta.", "creation.", "world.")
MENU_LINE = re.compile(r"^\s*\d\.\s", re.M)  # o mesmo critério do with_menu: linha numerada é o menu na narração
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
    standing = _standing(c)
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
    # com o oráculo (decisão do autor, 2026-10-24);
    # vale também no turno em branco, para o `turn add` tratá-lo como pendente e não recusar o primeiro lote sem narração
    if relevant and str(turn.get("player_input") or "").strip() and not turn.get("narrative") \
            and not (intent.get("type") or "").startswith(("meta.", "creation.", "world.")):
        rep.error("NARRATIVE_MISSING", "turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, "
                                       "com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo")
    # a narração com o menu numerado e sem o pedaço `menu` deixava a cena sem menu em aberto: no T000173 da dante o lote
    # recusado sumiu e o `set narrative` seguinte selou o turno só com a narração (medido: 1 de 296 turnos de jogo)
    if relevant and str(turn.get("player_input") or "").strip() and not (intent.get("type") or "").startswith(PLAY_EXEMPT) \
            and not ((turn.get("menu") or {}).get("options")) and MENU_LINE.search(turn.get("narrative") or ""):
        rep.error("MENU_UNRECORDED", "a narração traz o menu, mas o turno não tem o pedaço `menu`: a cena ficaria sem menu em aberto "
                                     "(o `--option` do próximo turno não o acha); quase sempre um lote do `turn add` foi recusado e "
                                     "só a narração entrou. Monte de novo o lote recusado (eventos, conhecimento, menu) antes do apply")
    if not dry_run:  # o montador já entrega este aviso pela auditoria completa da narração
        if note := soundtrack_line_warning(turn.get("narrative") or ""):
            rep.warn("NO_SOUNDTRACK_LINE", note, rel)
    # o dado nunca sai da imaginação e o jogador o vê no ponto da história: rolagem sem a linha não sela (decisão do autor,
    # 2026-10-25; medido klein 11 de 179 turnos, dante 5 de 88)
    if relevant and turn.get("narrative") and not (intent.get("type") or "").startswith(("meta.", "creation.", "world.")):
        unseen = unseen_rolls(turn)
        if unseen:
            rep.error("ROLLS_UNSHOWN", f"rolagem sem a linha 🎲/🔮 com o total na narração: {', '.join(map(str, unseen))} (o 🔮 leva o "
                                       f"d100); ponha a linha no ponto da história com set narrative antes do apply")

    if relevant and (note := xp_unpaid(c, turn)):
        rep.warn("XP_UNPAID", note)

    for i, ev in enumerate(turn.get("events") or []):  # achado dante_silbern T000043: texto ali caía em TypeError
        bad = [k for k in ("actors", "witnesses") if isinstance(ev, dict) and ev.get(k) is not None and not isinstance(ev[k], list)]
        if bad:
            rep.error("SCHEMA", f"evento {i}: {', '.join(bad)} é lista de ids ([\"npc_a\", \"npc_b\"]); no turn add, "
                                f"set events[{i}].{bad[0]} npc_a,npc_b")
    for msg in piece_key_errors(turn):
        rep.error("SCHEMA", msg)
    if any(e["code"] == "SCHEMA" and e["message"].startswith("evento ") for e in rep.errors):
        raise _fail(rep)

    _check_rolls(c, turn, rep)
    check_casts(c, turn, rep)
    check_seasons(c, turn, rep)
    opt_in.check_crits(c, turn, rep)
    check_killing_intent(c, turn, rep)  # quem em cena fica sem o teste da intenção de matar (shaka T000098)
    group.check(c, turn, rep)
    house.check(c, turn, rep)  # o caixa, o programa e o convite da casa do PC (rules/company.json#cash)
    coalition.check(c, turn, rep)  # o PC diante da raide do topo (rules/coalition.json)
    civic.check(c, turn, rep)  # a palavra do PC na lei e o contrato do governo (rules/civic.json)
    fame.check(c, turn, rep)  # o marco: o feito que ninguém tinha feito (rules/social.json#fame.marks)
    company.check_cycles(c, turn, rep)  # o ciclo da empresa do PC (rules/company.json#cycle)
    check_desire(c, turn, rep)  # a cena romântica do PC no attracted_to (rules/social.json#pc_desire)
    check_rewards(c, turn, rep)
    _apply_config(c, turn, rep)
    _routine_training(c, turn, rep)
    _condition_share(c, turn, rep)  # a sobra do clone desfeito volta (rules/combat.json#conditions.<id>.share)
    _daily_quest(c, turn)
    _check_scene_training(c, turn, rep)
    original_docs = _apply_ops(c, turn, rep, perms)
    opt_in.decide_local_time(c, turn, original_docs)  # pelo lugar do PC no começo do turno (rules/world.json#local_time)
    _check_roll_refs(c, turn, rep)
    _check_death_saves(c, turn, rep, original_docs)
    _check_asleep(c, turn, rep, original_docs)
    _check_pool_gain(c, turn, rep, original_docs)  # o ganho da máxima pelo atributo entra na atual (DEV-20261204-SL-46)
    _check_sealed(c, turn, rep, original_docs)
    _check_laws(c, turn, rep, original_docs)
    _check_seal_transfers(c, turn, rep, original_docs)
    _check_heritage_release(c, turn, rep, original_docs)
    _check_absorption(c, turn, rep)
    _check_patron_hidden(c, turn, rep)
    _check_blessing_stage(c, turn, rep, original_docs)
    _check_world_voice(c, turn, rep, original_docs)
    _check_fame_and_devotion(c, turn, rep, original_docs)
    _check_treasury(c, turn, rep, original_docs)
    _check_population(c, turn, rep, original_docs)
    _check_treaties(c, rep, original_docs)
    _check_world_layers(c, turn, rep)
    _check_position_scope(c, turn, rep)
    _check_quest_card(c, rep, original_docs)
    _check_quest_scale(c, turn, rep, original_docs)
    _check_feat_marked(c, turn, rep, original_docs)
    check_consequence_lines(c, turn, rep, original_docs)  # 🤝 e 💧 na prosa (recado nº 37 A)
    check_narrated_pools(c, turn, rep, original_docs)  # «PV a → b» da prosa é o que o turno grava (shaka T000094)
    check_prose_tics(c, turn, rep)  # a frase de sempre (auditoria don_asura T000106–T000130)
    from .lookup import table_due

    for line in table_due(c, turn):  # o material da mesa que o turno tocou e a entrega que ele promete (TNS-20261114-01)
        rep.warn("TABLE_DUE", f"📎 o turno toca o material da mesa, e a entrega dele falta ({line}); se o momento dele não chegou, siga")
    check_taste_word(c, turn, rep, original_docs)  # o rótulo do gosto ao lado da forma e uma vez por pessoa no trecho (recado nº 38 A)
    check_portrait_touched(c, turn, rep, original_docs)  # a ficha tocada: o peito e as famílias (recado nº 38 B e C)
    _check_marriages(c, turn, rep, original_docs)
    _check_encounter_opening(c, turn, rep, original_docs)
    outside.check_clones(c, turn, rep, original_docs)
    outside.check_steal(c, turn, rep, original_docs)
    genealogy.check(c, turn, rep, original_docs)
    festival.check(c, turn, rep, original_docs)
    _check_file_invariants(c, turn, rep, original_docs)
    opt_in.check_rerolls(c, turn, rep)  # a Sorte: rerrolagem só do PC e na cota do dia (rules/checks.json#rerolls_by_attribute)
    opt_in.check_bets(c, turn, rep)  # o jogo da casa paga ou cobra o líquido (rules/economy.json#house_games)
    opt_in.check_public(c, turn, rep)  # o post público leva a faixa do dado (rules/social.json#public_reach)
    opt_in.check_floors(c, turn, rep, original_docs)  # a população e o guardião de cada andar (rules/system.json#instant_dungeon.floors)
    portals.check(c, turn, rep)  # o preço do lote, o saque pelo engine haul e o que a página mostra
    company.check_sheets(c, turn, rep, original_docs)  # o bloco company, o projeto e o trunfo gasto
    opt_in.check_left_open(c, turn, rep, original_docs)  # o portal que o PC deixa aberto (rules/world.json#clocked_places.left_open)

    # tempo (o relógio do fim do turno data eventos e conhecimento)
    cal = u.calendar()
    clock_before = c.load_copy("world/clock.json")
    start_abs = int(clock_before["absolute_day"])
    minutes = int((turn.get("time") or {}).get("advance_minutes", 0) or 0)
    if minutes < 0:
        rep.error("TIME_BACKWARDS", "advance_minutes negativo")
        minutes = 0
    rewound = _rewind_clock(c, turn, rep, minutes)  # /retcon: o relógio volta ao de antes do turno anulado (DEV-20261204-SL-45)
    world_min = opt_in.turn_world_minutes(turn) if minutes else 0  # no lugar de tempo rápido, o mundo anda menos
    opt_in.stage_local_clock(c, turn)
    clock_after = rewound or (cal_mod.advance(cal, clock_before, world_min) if world_min else clock_before)
    if world_min or rewound:
        c.stage("world/clock.json", clock_after)
    end_abs = int(clock_after["absolute_day"])
    if said := cal_mod.narrated_hour_off(cal, turn.get("narrative") or "", clock_before, clock_after):
        rep.error("NARRATED_HOUR", f"a narração diz {said}, o relógio do turno vai de {cal_mod.hhmm(clock_before)} a "
                                   f"{cal_mod.hhmm(clock_after)}: a hora da prosa sai do relógio (🧭 do turn new). Narre a do relógio "
                                   f"ou, se a cena andou mais, aumente time.advance_minutes")
    external.check_turn(c, turn, rep, end_abs > start_abs)  # cena externa aberta: o mundo para (EXTERNAL_SCOPE)

    event_ids, auto_k = _apply_events(c, turn, rep, end_abs, clock_after)
    _amend_events(c, turn, rep)
    k_index: dict[int, str] = {}  # o conhecimento do turno antes da decisão: --uses @k<n>
    k_ids = auto_k + _apply_knowledge(c, turn.get("knowledge_changes", []), rep, turn, end_abs, event_ids, k_index)
    _check_npc_decisions(c, turn, rep, event_ids, end_abs, k_index)
    check_npc_shape(c, turn, rep)  # depois das decisões: o agent_state do turno já está no stage
    from .npc_sheet import check_creation, check_triggers

    check_creation(c, turn, rep)  # a mesa nova cria na ficha da pessoa (config.npc_sheet)
    check_triggers(c, turn, rep)  # a ficha viva (rules/social.json#npc_sheet.triggers)
    _check_ties(c, turn, rep, original_docs)
    f_ids, f_index = _apply_facts(c, turn, rep, end_abs)
    _resolve_truth_refs(c, rep, event_ids, f_index)
    _check_mystery_means(c, turn, rep, original_docs)  # depois do '@f<n>': a verdade do turno já tem o id do fato
    r_ids, rumor_k, rumor_report = _apply_rumors(c, turn, rep, end_abs, event_ids)
    k_ids += _apply_knowledge(c, rumor_k, rep, turn, end_abs, [])

    _fulfill_scheduled(c, turn, rep, event_ids)  # antes do tick: o que a cena cumpriu não vence de novo
    opt_in.drop_closed_consequences(c)  # o portal fechado não deve mais a ruptura (SL-78)
    check_reward_overdue(c, turn, rep)  # depois dos eventos e do agendado do turno: o que ele entrega ou marca já quita
    _check_fame_audience(c, turn, rep)
    _check_fame_due(c, turn, rep, original_docs)  # antes do tick: o rumor que chega neste turno ainda não deve nada
    _check_event_scene(c, turn, rep)  # antes do _apply_scene: compara com a cena de antes do turno
    _check_arrivals(c, turn, rep)
    _check_schedule_reach(c, turn, rep)
    _check_agenda_met(c, turn, rep)
    _check_private_scene(c, turn, rep)  # antes do _apply_scene: quem entra é o que não estava na cena de antes
    relabeled = _apply_scene(c, turn, relevant, rep)  # antes do tick: quem está em cena decide "em cena" × "fora de cena"
    _check_bond_review(c, turn, rep)  # depois da cena: quem está nela no fim do turno (rules/social.json#bond_review)
    _check_attitude_review(c, turn, rep)  # a cena do contato que fechou (rules/social.json#attitude_review)
    _check_intimate_review(c, turn, rep)  # a cena íntima com o PC que fechou (rules/social.json#intimate_review)
    if intent.get("type") == "world.revisao":
        _stamp_review(c, turn, end_abs)
    stale = [f"scene.{k}" for k in ("time_label", "situation") if k not in (turn.get("scene") or {}) and not (relabeled and k == "time_label")]
    if end_abs > start_abs and relevant and stale:  # a retomada lê a cena
        rep.warn("SCENE_STALE", f"o dia virou neste turno e a cena segue sem {' nem '.join(stale)} novo: regrave com set "
                                f"(o recap e a retomada partem dela)")
    tick = None
    if end_abs > start_abs or (intent.get("type") or "").startswith("world."):
        tick = compute_tick(c, start_abs, end_abs, clock_after, skip=intent.get("type") == "time.skip")
    elif minutes and not external.current(c):  # horas sem virar o dia: só o agendado e a iniciativa com período (calendar.json#day_periods) vencem
        tick = scheduled_tick(c, end_abs, clock_after, int(clock_before.get("minute", 0)))
        tick = tick if tick["report"] or tick["pending"] else None
    if tick:
        tick_events = [dict(e, auto_knowledge=e.get("auto_knowledge", False)) for e in tick["events"]]
        tick_ids = _append_events(c, turn, rep, tick_events, end_abs, clock_after)
        turn.pop("_auto_knowledge", None)
        event_ids.extend(tick_ids)
        k_ids += _apply_knowledge(c, tick["knowledge"], rep, turn, end_abs, [])
        turn["world_tick"] = {"from_day": start_abs, "to_day": end_abs, "report": tick["report"], "pending": tick["pending"], "events": tick_ids}
    board_lines: list[str] = []
    opt_in.daily_tables(c, start_abs, end_abs, board_lines)  # o fundo do dia, em todo turno (rules/world.json#daily_tables)
    if board_lines:
        turn.setdefault("world_tick", {"from_day": start_abs, "to_day": end_abs, "report": [], "pending": [], "events": []})["report"] += board_lines
    per_day = int(cal["minutes_per_day"])
    pending = recovery_due(c, minutes, per_day, original_docs) if rested(turn, per_day) else []  # o descanso, não a data

    m_ids = _apply_memory(c, turn, rep, event_ids, clock_after)
    grimoire.resolve_refs(c, turn, event_ids)
    pending += _update_world_counters(c, turn, relevant, list(turn.get("events") or []) + (tick["events"] if tick else []), rep)
    if pending or rumor_report:
        wt = turn.setdefault("world_tick", {"from_day": start_abs, "to_day": end_abs, "report": [], "pending": [], "events": []})
        wt["pending"] += pending
        wt["report"] += rumor_report
    _check_race_and_venue(c, rep)
    _check_place_names(c, rep)
    _check_canon_links(c, rep)  # nome da obra nasce com canon_ref (DEV-20261203-SL-36)
    _check_mentions_and_content(c, turn, rep)
    _check_menu_tags(c, turn, rep)
    check_pc_never(c, turn, rep)  # a palavra que o jogador proibiu na fala do PC (DNA, achado DEV-20261202-SL-35)
    _check_menu_edge(c, turn, rep)
    _check_menu_day(c, turn, rep)
    _check_menu_repeat(c, turn, rep)
    check_time_span(c, turn, rep)
    _check_combat_round(c, turn, rep)
    check_narrated_money(c, turn, rep, original_docs)  # «💰 a → b» com o pagamento do tick (shaka T000090)
    _check_turn_size(c, turn, rep)

    # a narração que falta não para aqui: o `turn add` a carrega pendente, e o lote ainda passa pela validação do estado;
    # no dry run nenhum erro para aqui: o pendente (ATTITUDE_STALE) escondia o SCHEMA do lote novo (achado don_asura T000120)
    if not dry_run and [e for e in rep.errors if e["code"] not in PENDING_OK]:
        c.discard()
        raise _fail(rep)

    # finalizar registro e índice
    from .narration import with_menu

    full = with_menu(turn)
    if full:
        turn["narrative"] = full
        rep.warn("MENU_APPENDED", "a narração não traz o menu: o apply o põe no fim, igual ao campo menu")
    _mark_traits(c, turn)  # a bênção que a cena nomeou importou (SM XI-4; origins.json#mandatory_use)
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
    _sync_patron_name(c, staged_meta, original_docs)
    staged_meta["revision"] = new_rev
    staged_meta["current"]["turn"] = turn["turn"]
    staged_meta["counters"]["turn"] = int(meta["counters"]["turn"]) + 1
    c.stage("campaign.json", staged_meta)

    post = validate_campaign(c)  # o aviso que já existia antes do turno não se repete aqui: fica no validate do início e do fim da sessão
    born = {rel for rel, before in original_docs.items() if before is None and rel.startswith("entities/characters/")}
    for w in [w for w in post.warnings if w["code"] in ("AC_UNSOURCED", "AC_BELOW") and w.get("where") in born]:
        # ficha nova nasce no teto derivado: a copiada de molde trazia a CA dele
        post.error("AC_DERIVED", f"ficha nova: {w['message']}", w["where"])
    fresh = rep.warnings + [w for w in post.warnings if _warning_key(w) not in standing]
    if not post.ok:
        c.discard()
        post.errors.insert(0, {"code": "POST_STATE_INVALID", "message": "o estado resultante seria inválido; nada foi gravado", "where": rel})
        post.errors += rep.errors
        post.warnings = fresh  # o aviso de pé não se repete em cada recusa
        raise _fail(post)
    if not rep.ok:  # só a narração faltava
        c.discard()
        rep.warnings = fresh  # o aviso do estado novo chega ao turn add, antes da prosa (DEV-20261202-SL-23: o OVERLOADED de 444 kg)
        rep.world_tick = turn.get("world_tick")  # o que o tick vai gravar chega ao turn add antes da prosa (shaka T000082, T000090)
        raise _fail(rep)
    if dry_run:
        c.discard()
        return ApplyResult(ok=True, dry_run=True, turn=turn["turn"], written=[], warnings=fresh, world_tick=turn.get("world_tick"))
    stage_state_seal(c, tuple(turn.get("adopt") or ()))  # o selo do estado (leva 133: STATE_EDITED_OUTSIDE no turn new)
    written = c.commit()
    _remember_standing(c, post)  # o estado gravado é o que o post validou (o selo o validate não lê)
    return ApplyResult(ok=True, already_applied=False, turn=turn["turn"], revision=new_rev, written=written,
                       assigned=turn["assigned"], world_tick=turn.get("world_tick"), warnings=fresh)


def _check_turn_size(c: Campaign, turn: dict, rep: Report) -> None:
    """Teto do que o DM escreve num turno (universe.json#turn_size_cap): turno grande demais faz o DM se perder em sessão
    longa (decisão do autor, 2026-10-18)."""
    cap = c.universe.manifest.get("turn_size_cap")
    if not cap:
        return
    creation = ((turn.get("intent") or {}).get("type") or "").startswith("creation.")
    limit = int(cap["creation" if creation else "default"])
    # a fala do jogador não é texto do GM; na cena, o registro de estado também
    # não conta: integridade antes de tamanho (decisão do autor, 2026-10-21)
    skip = {"player_input", *ENGINE_FIELDS, *(() if creation else TURN_RECORD)}
    size = len(json.dumps({k: v for k, v in turn.items() if k not in skip and not k.startswith("_")},
                          ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    if size > limit:
        rolled = any(turn.get(k) for k in ("rolls", "casts", "oracle"))  # dividir agora seria rolar de novo
        rep.warn("TURN_LARGE", f"turno com {size / 1000:.0f} KB (teto {limit / 1000:.0f} KB" + (
            " por etapa da criação): divida a criação em etapas (gm/character_creation.md §5)" if creation else
            (", sem o registro de estado): as rolagens já estão neste turno, então enxugue resolution e narrative" if rolled else
             ", sem o registro de estado): enxugue resolution e narrative; duas decisões do jogador num turno se dividem")
            + "; fala longa do jogador mora em player_input, e o evento a resume"))


STANDING_CACHE = ".tmp-validate.json"  # os avisos de pé do último estado validado (o .tmp-* o git ignora)


def _fingerprint(c: Campaign) -> str:
    """Tamanho e data de cada arquivo da mesa e dos universos (~5 ms contra ~0,7 s do validate na dante, 27/12). turns/
    fica de fora: o aplicado não muda (só /retcon), e o proposto o turn add regrava a cada pedaço."""
    import hashlib
    import os

    h, skip = hashlib.sha1(), str(c.root / "turns")
    stack = [str(c.root), str(c.universe.root.parent)]
    while stack:
        for e in sorted(os.scandir(stack.pop()), key=lambda e: e.name):
            if e.name.startswith(".") or e.path == skip:
                continue
            if e.is_dir():
                stack.append(e.path)
            else:
                st = e.stat()
                h.update(f"{e.path}|{st.st_size}|{st.st_mtime_ns}\n".encode())
    return h.hexdigest()


def _standing(c: Campaign) -> set:
    """Os avisos que o estado já tinha antes do turno, para não repeti-los. Eram um validate inteiro a cada apply e a cada
    turn add (dois por turno, ~1/3 do custo); agora vêm do último validate do mesmo estado, quando nada mudou."""
    fp, path = _fingerprint(c), c.root / STANDING_CACHE
    try:
        cached = json.loads(path.read_text(encoding="utf-8"))
        if cached.get("fp") == fp:
            return {tuple(k) for k in cached["keys"]}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    keys = {_warning_key(w) for w in validate_campaign(c).warnings}
    _save_standing(path, fp, keys)
    return keys


def _remember_standing(c: Campaign, post: Report) -> None:
    _save_standing(c.root / STANDING_CACHE, _fingerprint(c), {_warning_key(w) for w in post.warnings})


def _save_standing(path, fp: str, keys: set) -> None:
    from .jsonio import write_atomic

    try:
        write_atomic(path, json.dumps({"fp": fp, "keys": sorted(keys, key=str)}, ensure_ascii=False))
    except OSError:  # o cache é só atalho: sem ele, o próximo apply valida de novo
        pass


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


def _stamp_review(c: Campaign, turn: dict, day: int) -> None:
    """O turno world.revisao carimba o dia em quem ele tocou (DA-20261117-04): o NPC pelo agent_state, o relógio pelo
    powers[id=…] do mapa político. O pente fino (memory.world_due) conta desde o carimbo; o 'fica' é o review.why."""
    from .memory import power_ids_in

    stamp = {"day": day, "turn": turn.get("turn")}
    powers = set()
    pm = c.load_copy("world/political_map.json", {"powers": []})
    for s in turn.get("state_changes") or []:
        rel = str(s.get("file", ""))
        if rel.startswith("agent_state/npc_") and (rel in c.staged_files() or c.exists(rel)):
            doc = c.load_copy(rel)
            doc["review"] = {**(doc.get("review") or {}), **stamp}
            c.stage(rel, doc)
        elif rel == "world/political_map.json":
            powers.update(power_ids_in(s, pm.get("powers", [])))
    if powers:
        for p in pm.get("powers", []):
            if p.get("id") in powers and isinstance(p.get("clock"), dict):
                p["clock"]["review"] = {**(p["clock"].get("review") or {}), **stamp}
        c.stage("world/political_map.json", pm)


def _sync_patron_name(c: Campaign, meta: dict, originals: dict) -> None:
    """O patrono que é dádiva leva o nome do traço dela quando ele evolui: o config.patron, o 🧠 e o recap ficavam com o nome
    velho (achado don_asura T000286–T000292: o Raphael como «Patrono: Grande Sábio»)."""
    patron = (meta.get("config") or {}).get("patron")
    rel = c.character_path(meta.get("player_character") or "")
    gift = R.patron_gift(c.character(meta.get("player_character") or ""), patron)
    if gift and R.gift_name_stale(c.universe, patron.get("name"), gift, R.patron_gift(originals.get(rel), patron)):
        patron["name"] = R.gift_names(gift)[0]


# ---------------------------------------------------------------- diais
CONFIG_ENUMS = {"origin": "origin", "starting_power": "starting_power", "travel": "travel",
                "difficulty": "difficulty", "pace": "pace", "canon_age": "canon_age", "canon_regime": "canon_regime",
                "starting_post": "starting_post"}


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
    campo do background trocava o background inteiro."""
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
            purse = _purse_issue(rel, op, c.load(rel) if rel.startswith("entities/characters/") and op.get("op") != "create" else None)
            if purse:
                rep.error("NPC_NO_PURSE", f"{where}: {purse}")
                continue
            if op.get("op") == "create":
                # o encontro novo troca o fechado inteiro (o fechado já está nos turnos e no ledger); campo a campo sobravam
                # campos do anterior e o começo não se via (achado dante T000185: o Milagre contou o golem do T000161)
                replaces = rel == outside.ENCOUNTER and c.exists(rel) and not (c.load(rel) or {}).get("active")
                if c.exists(rel) and not replaces:
                    rep.error("EXISTS", f"{where}: {rel} já existe" + (" e está ativo: o encontro aberto muda por set; o novo "
                                                                       "começa depois do que fecha (set active false)"
                                                                       if rel == outside.ENCOUNTER else ""))
                    continue
                if not isinstance(op.get("value"), dict):
                    rep.error("BAD_OP", f"{where}: create exige objeto em 'value'")
                    continue
                originals.setdefault(rel, copy.deepcopy(c.load(rel)) if replaces else None)
                c.stage(rel, copy.deepcopy(op["value"]))
            else:
                doc = c.load_copy(rel)
                originals.setdefault(rel, copy.deepcopy(doc))
                new, _, _ = apply_op(doc, op)
                c.stage(rel, new)
        except EngineError as exc:
            rep.error(exc.code, f"{where}: {exc.message}")
    return originals


PURSE_HINT = ("fora da bolsa do PC: grave só o lado do PC; presente ou paga fora do preço de 300 ou mais é decisão dele "
              "no agent_state (economy.json#npc_money). Quem passa a dividir a bolsa entra com set money {\"copper\": N} e "
              "reason 'bolsa: <por quê>'")


def _purse_issue(rel: str, op: dict, doc) -> str | None:
    """Saldo só no PC e em quem divide a bolsa com ele (economy.json#npc_money): NPC sem money não recebe crédito."""
    if not rel.startswith("entities/characters/"):
        return None
    entering = str(op.get("reason") or "").startswith("bolsa:")
    if op.get("op") == "create":
        value = op.get("value") if isinstance(op.get("value"), dict) else {}
        if value.get("kind") == "npc" and "money" in value and not value.get("stub") and not entering:
            return f"ficha de NPC criada com money: {PURSE_HINT}"
        return None
    path = str(op.get("path") or "")
    if not isinstance(doc, dict) or doc.get("kind") != "npc" or "money" in doc or path.split(".")[0].split("[")[0] != "money":
        return None
    if path == "money" and op.get("op") == "set" and entering:
        return None
    return f"{doc.get('id')} não tem money ({op.get('op')} {path}): {PURSE_HINT}"


def _pc_promises_with(c: Campaign, actors) -> list[str]:
    """Promessas abertas (memory/persistent.json, kind promise) que citam o PC e um dos lados, pelo id em related ou pelo
    primeiro nome no texto (na klein, metade das promessas tem related vazio): "M0012 «…»"."""
    def cited(x: str, m: dict) -> bool:
        name = (((c.character(x) or {}).get("profile") or {}).get("name") or "").split()
        return x in (m.get("related") or []) or bool(name and re.search(rf"\b{re.escape(name[0])}\b", m.get("text") or ""))

    pc = c.meta.get("player_character")
    return [f"{m.get('id')} «{(m.get('text') or '')[:80]}»" for m in c.load("memory/persistent.json", {}).get("items", [])
            if m.get("kind") == "promise" and m.get("status") == "open" and cited(pc, m) and any(cited(a, m) for a in actors or [])]


def _check_encounter_opening(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """O encontro abre pelo arquivo inteiro (create troca o fechado): campo a campo, o começo some para quem conta o
    encontro (o Milagre, outside_powers.encounter_hurt) e sobram campos do anterior (achado dante T000185)."""
    rel = outside.ENCOUNTER
    if rel not in originals or (turn.get("intent") or {}).get("type", "").startswith("meta.retcon"):
        return
    whole = any(o.get("file") == rel and o.get("op") == "create" for o in turn.get("state_changes") or [])
    was = (originals[rel] or {}).get("active")
    if not whole and not was and (c.load(rel) or {}).get("active"):
        rep.error("ENCOUNTER_PIECEWISE", f"{rel}: o encontro fechado reabre campo a campo; o novo abre inteiro, "
                                         f"create {rel} com id, active, participants, order… (troca o fechado; skill rpg-combat)")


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
            ledger = {e.get("id") for r in c.listdir("events") for e in c.load(r).get("events", [])}
            # o que já foi jogado entra como registro: done com o evento do ledger que o fez (achado shaka T000090, a fila_01)
            past = [f"{s.get('id')} (day {s.get('day')})" for s in (after or {}).get("scheduled") or [] if isinstance(s, dict)
                    and s.get("id") not in old and isinstance(s.get("day"), int) and s["day"] < c.today()
                    and not (s.get("status") == "done" and s.get("fulfilled_by") in ledger)]
            pc = c.meta.get("player_character")
            loose = [str(s.get("id")) for s in (after or {}).get("scheduled") or [] if isinstance(s, dict) and s.get("id") not in old
                     and pc in ((s.get("event") or {}).get("actors") or []) and not isinstance(s.get("waits_pc"), bool)]
            if loose:  # DEV-20261203-SL-39: o lote que fecha e o anúncio do rank não esperam o PC
                rep.error("SCHEDULED_PC_ROLE", f"{rel}: {', '.join(loose)} com o PC em event.actors sem waits_pc: true espera o "
                                               f"PC (cena com ele), false o mundo faz sem ele (turn add schedule … --waits-pc sim|nao)")
            if past:  # o day é absoluto: o 14 escrito à mão venceu no tick seguinte
                rep.error("SCHEDULED_PAST", f"{rel}: {', '.join(past)} antes de hoje ({c.today()}): o day é o dia absoluto; "
                                            f"turn add schedule +N|<data> converte; o que já foi jogado vai com status done e "
                                            f"fulfilled_by <E… do evento que o fez>")
            for s in (after or {}).get("scheduled") or []:
                problem = contest_issue(c, s["contest"], (s.get("event") or {}).get("actors"))                     if isinstance(s, dict) and s.get("contest") and s.get("id") not in old else None
                if problem:
                    rep.error("CONTEST_SCHEDULE", f"{rel}: {s.get('id')}: {problem}")
                elif isinstance(s, dict) and s.get("contest") and not s.get("stake") and s.get("id") not in old:
                    word = _pc_promises_with(c, (s.get("event") or {}).get("actors"))
                    if word:  # decisão do autor, 2026-10-23: o GM julga se a disputa toca a palavra do PC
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
                # a tabela da categoria mudou (decisão do autor, 2026-11-29, T-042): a ficha só a acompanha, mesma categoria
                cat = ((after.get("stats") or {}).get("mana") or {}).get("category")
                by_table = cat == ((b.get("stats") or {}).get("mana") or {}).get("category") \
                    and amax == (u.rules("magic").get("mana_categories") or {}).get(cat)
                if u.maturation_age() is not None and (age is None or age >= u.maturation_age()) and not by_trait and not by_table:
                    rep.error("MANA_LOCKED", f"{rel}: mana máxima não cresce após a maturação ({u.maturation_age()} anos) sem traço registrado (SM §18); a tabela revista se acompanha no valor exato da categoria da ficha")
            # subir de nível enche PV e o recurso do Jogador (rules/system.json#level_up; leva 264, autor 01/12)
            st_b, st_a = b.get("stats") or {}, after.get("stats") or {}
            if before is not None and isinstance(st_b.get("level"), int) and isinstance(st_a.get("level"), int) \
                    and st_a["level"] > st_b["level"] and (u.optional_rules("system").get("level_up") or {}).get("heals"):
                low = [f"{k} {p['current']}/{p['max']}" for k, p in (("PV", st_a.get("hp") or {}), (u.resource["label"], st_a.get("mana") or {}))
                       if isinstance(p.get("current"), int) and isinstance(p.get("max"), int) and p["current"] < p["max"]]
                # o lugar que diz que o nível não cura (a missão do Job Change da obra): level_heals false nele ou num pai (DEV-20261204-SL-44)
                here = [lid for lid in (c.location_chain(after["location"]) if after.get("location") else [])
                        if (c.location(lid) or {}).get("level_heals") is False]
                if low and not here:
                    rep.warn("LEVEL_UP_HEAL", f"{rel}: nível {st_b['level']} → {st_a['level']} com {', '.join(low)}: o nível enche PV e "
                                              f"{u.resource['label']} (op set stats.hp.current e stats.mana.current no máximo, reason nivel:{st_a['level']}); "
                                              f"o dano depois do nível, no mesmo turno, segue valendo (rules/system.json#level_up)")
            # Santo+ sobe por feito de demonstração; tutor é bônus (SM §36, rules/progression.json#tutor);
            # rank inválido fica para o validador (BAD_RANK)
            santo = u.rank_index(u.rules("progression")["tutor"]["from_rank"])  # o rank do feito de demonstração do universo
            ab_new, ab_old = after.get("abilities") or {}, b.get("abilities") or {}
            promotions = [(d, r, (ab_old.get("disciplines") or {}).get(d)) for d, r in (ab_new.get("disciplines") or {}).items()]
            promotions.append(("espada", (ab_new.get("sword") or {}).get("rank"), (ab_old.get("sword") or {}).get("rank")))
            # /retcon aprovado corrige a ficha: 'retcon:<motivo>' dispensa o feito (como em DEATH_PERMANENT)
            by_retcon = intent_type.startswith("meta.retcon") and any(r.startswith("retcon:") for r in reasons)
            daily = R.training_daily(u, c.meta.get("config") or {}, after) or {}
            for disc, rank, old in promotions:
                if daily.get("medium_domain_max") and _rank_or_none(u, rank) is not None \
                        and u.rank_index(rank) <= u.rank_index(daily["medium_domain_max"]) and f"treino_medio:{disc}" in reasons:
                    continue  # o médio já sobe até ali (o dial que tira o teto do treino é a fonte: progression.json#daily.dial_ceiling)
                new_i, old_i = _rank_or_none(u, rank), _rank_or_none(u, old)
                if before is not None and new_i is not None and new_i >= santo and new_i > (old_i or 0) and not by_retcon \
                        and not outside.copy_reasons(reasons):  # a cópia pelo toque tem o teto dela (COPY_ABOVE)
                    _check_promotion(c, rep, rel, reasons, disc, rank)
            # traço novo entra com número ou com narrative_only (rules/origins.json#trait_mechanics; recado nº 27)
            if not intent_type.startswith("meta.retcon"):
                outside.check_new_traits(c, rep, rel, before, after)
            # rank de guilda: contagem do SM §22 ou decisão de um NPC da guilda (guild.json#promotion.fast_track)
            if before is not None and not intent_type.startswith(("creation.", "meta.retcon")):
                _check_guild_promotion(c, rep, rel, b.get("guild") or {}, after.get("guild") or {}, reasons,
                                       {d.get("npc") for d in turn.get("npc_decisions") or [] if isinstance(d, dict)})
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
            #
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
                # a habilidade forjada nova ou mudada (o Nv.2) recusa fora da linha do molde; a antiga só avisa (rules/system.json#skills.forge)
                shop.check_sheet(c, rep, rel, b, after, [o for o in turn.get("state_changes") or [] if o.get("file") == rel])
                old = {json.dumps(t, sort_keys=True) for t in (b.get("abilities") or {}).get("techniques", []) or []}
                known_t = {t.get("name"): t for t in (b.get("abilities") or {}).get("techniques", []) or [] if isinstance(t, dict)}
                for t in (after.get("abilities") or {}).get("techniques", []) or []:
                    for msg in mold_issues(c.universe, t) if isinstance(t, dict) and json.dumps(t, sort_keys=True) not in old else []:
                        rep.error("SKILL_MOLD", f"{rel}: técnica '{t.get('name')}': {msg} (rules/system.json#skills.forge)")
                    was = known_t.get(t.get("name")) if isinstance(t, dict) else None
                    if was and t.get("level") != was.get("level") and t.get("mechanics") == was.get("mechanics"):
                        rep.error("SKILL_STEP_EMPTY", f"{rel}: '{t.get('name')}' passa do nível {was.get('level')} ao {t.get('level')} com a "
                                                      f"mesma mechanics: o nível sobe com o que ele dá (rules/system.json#skills.canon e "
                                                      f"#skills.forge; DEV-20261218-SL-97)")
            # Grimório da Alma: o que viu, o que aprende e o controle entendido (rules/origins.json#grimoire; recado nº 32)
            if before is not None and not intent_type.startswith(("creation.", "meta.retcon")):
                grimoire.check_sheet(c, rep, rel, b, after, [o for o in turn.get("state_changes", []) or [] if o.get("file") == rel], turn)
            if before is None and (less := gifts.due(c.universe, after)) and not after.get("shadow"):
                rep.error("BOSS_GIFT", f"{rel}: o chefe nasce com o que sabe fazer, falta(m) {less} dom(ns): engine tropa dom {c.id} --turn "
                                       f"{turn.get('turn')} (rules/system.json#shadows.gifts)")
            # poder de outra obra com número: Milagre, limites e cópia (rules/combat.json#outside_powers; recado nº 27)
            if not intent_type.startswith("creation."):
                outside.check_sheet(c, rep, rel, b if before is not None else None, after,
                                    [o for o in turn.get("state_changes", []) or [] if o.get("file") == rel], turn, intent_type)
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
            _check_attitude_steps(c, rep, rel, before, after, turn)
            if not intent_type.startswith("meta."):  # a correção do autor (fix, retcon) reescreve
                _check_intimate_kept(c, rep, rel, before, after)
        if rel.startswith("relationships/") and intent_type.startswith("time.") and isinstance(after, dict):
            old_edges = {e.get("to"): e.get("bond", 0) for e in (before or {}).get("edges", [])}
            for e in after.get("edges", []):
                if int(e.get("bond", 0)) > int(old_edges.get(e.get("to"), 0)):
                    rep.error("BOND_IN_SKIP", f"{rel}: vínculo com {e.get('to')} não sobe em time skip (SM §32)")


def _apply_scene(c: Campaign, turn: dict, relevant: bool, rep: Report) -> bool:
    scene = c.load_copy("scene.json", DEFAULT_SCENE)
    upd = turn.get("scene") or {}
    before_location = scene.get("location")
    for key in ("location", "time_label", "present", "situation", "recent", "last_image", "pending_question"):
        if key in upd:
            scene[key] = upd[key]
    cal, relabeled = c.universe.calendar(), False
    label = scene.get("time_label") or ""
    moved = int((turn.get("time") or {}).get("advance_minutes", 0) or 0) > 0
    if "time_label" not in upd and (cal_mod.label_mismatch(cal, label, c.clock) or moved and cal_mod.outside_period(cal, label, c.clock)):
        # o rótulo velho mentia ao recap e acendia o TIME_LABEL_CLOCK ("pôr do sol"
        # do dia 24 às 11:29 do dia 25): o engine o refaz pelo relógio; o rótulo que o GM grava continua valendo. Com o relógio
        # andando, sem a folga de 1 h
        scene["time_label"] = f"{cal_mod.period_of(cal, c.clock)} do dia {c.clock['day']}"
        relabeled = True
    # sem o GM gravar, a retomada lia a cena de 23 turnos atrás: a imagem é o último
    # parágrafo narrado (sem fala), e a lembrança, o primeiro evento
    kind = str((turn.get("intent") or {}).get("type") or "")
    # o pente fino não é cena: zerava o menu e virava a imagem do recap (achado don_asura DON-20261119-01, T000251)
    table_turn = kind.startswith("meta.") or kind == "world.revisao"
    if "last_image" not in upd and relevant and turn.get("narrative") and not table_turn:  # a nota OOC do meta não é imagem
        paras = _prose(turn["narrative"])
        told = [p for p in paras if not p.lstrip().startswith(("—", "–", '"', "“"))] or paras
        if told:
            scene["last_image"] = told[-1] if len(told[-1]) <= 300 else told[-1][:299] + "…"
    if upd.get("location") not in (None, before_location) and "situation" not in upd:
        scene["situation"] = scene.get("last_image") or ""  # o recap apresentava o lugar anterior como presente (don_asura T000013)
    if "recent" not in upd and relevant and not table_turn:  # turno de mesa (retcon, config) não vira lembrança de cena
        line = ((turn.get("memory") or {}).get("episodic") or (turn.get("intent") or {}).get("summary")
                or next((e.get("summary") for e in turn.get("events") or [] if e.get("summary")), None))
        if line:
            scene["recent"] = (scene.get("recent") or [])[-4:] + [line]
    menu = turn.get("menu")
    if menu and menu.get("options"):
        scene["pending_menu"] = {"options": menu["options"], "free": free_line(len(menu["options"]), menu.get("free")), "served_turn": turn["turn"]}
    elif turn.get("narrative") and not table_turn:  # só a cena consome o menu; ajuste, tick e turno meta (dante T000207) não
        scene["pending_menu"] = None
    scene["updated_turn"] = turn["turn"]
    c.stage("scene.json", scene)
    # quem está na cena está no lugar dela: a ficha esquecida em outro lugar tirava o NPC do 🏠 do turn new (decisão do autor,
    # 2026-10-26); o PC anda pelo travel entre povoados, e dentro do mesmo segue a cena (don_asura T000111: subiu do jardim à
    # Ala do Herdeiro e a ficha só mudou no T000112)
    patron = _patron_id(c)
    pc = c.meta.get("player_character")
    from .world import RUMOR_TOWNS

    def town(lid):
        return next((x for x in c.location_chain(lid) if (c.location(x) or {}).get("kind") in RUMOR_TOWNS), None)

    for who in scene.get("present") or []:
        ch = c.character(who) if scene.get("location") and who != patron else None
        if ch and who == pc and ch.get("location") != scene["location"]:
            if town(ch.get("location")) and town(ch.get("location")) == town(scene["location"]):
                rel = c.character_path(who)
                doc = c.load_copy(rel)
                rep.warn("SCENE_MOVED", f"{who} estava em {doc.get('location')}: a cena foi a {scene['location']}, no mesmo "
                                        f"povoado, e o apply o leva junto")
                doc["location"] = scene["location"]
                c.stage(rel, doc)
            else:
                rep.warn("PC_LEFT_BEHIND", f"a cena está em {scene['location']} e {who} na ficha em {ch.get('location')}, outro "
                                           f"povoado: o PC viaja pelo pedaço travel (ou scene.location volta a onde ele está)")
        elif ch and ch.get("kind") == "npc" and ch.get("status") != "dead" and ch.get("location") != scene["location"]:
            rel = f"entities/characters/{who}.json"
            doc = c.load_copy(rel)
            rep.warn("SCENE_MOVED", f"{who} estava na ficha em {doc.get('location')}: o apply o põe em {scene['location']}, onde "
                                    f"está a cena (se ele não está lá, tire-o de scene.present)")
            doc["location"] = scene["location"]
            c.stage(rel, doc)
    _shadows_follow(c, turn, pc, before_location, rep)
    return relabeled


def _shadows_follow(c: Campaign, turn: dict, pc: str | None, before: str | None, rep: Report) -> None:
    """A sombra nomeada sem ordem anda na sombra do dono (DEV-20261226-SL-101; autor, 26/12: 'Na sombra do dono'). O set
    location do turno numa nomeada é a ordem: grava shadow.post (ou o tira, se ela volta ao dono); a sem posto que estava com ele,
    ou em lugar fechado, vai junto; a que ficou longe sem posto e o posto em lugar fechado, só avisam."""
    here = (c.character(pc or "") or {}).get("location")
    if not here:
        return
    sent = {o["file"].rsplit("/", 1)[-1][:-5]: o.get("value") for o in turn.get("state_changes") or []
            if o.get("op") == "set" and o.get("path") == "location" and str(o.get("file", "")).startswith("entities/characters/")}
    for cid, ch in c.characters().items():
        sh = ch.get("shadow") if isinstance(ch, dict) else None
        if not isinstance(sh, dict) or sh.get("owner") != pc or ch.get("status") == "dead":
            continue
        rel, at, post = c.character_path(cid), ch.get("location"), sh.get("post")
        if cid in sent:
            want = None if sent[cid] == here else sent[cid]
            if want != post:
                doc = c.load_copy(rel)
                doc["shadow"] = {k: v for k, v in {**sh, "post": want}.items() if v is not None}
                c.stage(rel, doc)
            continue
        if post:
            if (c.location(post) or {}).get("closed"):
                rep.warn("SHADOW_POST_CLOSED", f"{cid} guarda {post}, que já fechou: set location no dono (volta à sombra dele) ou "
                                               f"num lugar aberto (rules/system.json#shadows.away)")
            continue
        if at == here:
            continue
        if at in (before, None) or (c.location(at or "") or {}).get("closed"):
            doc = c.load_copy(rel)
            doc["location"] = here
            c.stage(rel, doc)
        else:
            rep.warn("SHADOW_NO_POST", f"{cid} está em {at}, longe de {pc}, sem shadow.post: o set location dela neste turno "
                                       f"grava o posto; sem ele, volta à sombra do dono quando o lugar fechar")


def writes_training(path) -> bool:
    """O op grava treino: um caminho em training.<arte> ou o campo training inteiro (o set da primeira hora; shaka T000055)."""
    return str(path or "") == "training" or str(path or "").startswith("training.")


def _check_scene_training(c: Campaign, turn: dict, rep: Report) -> None:
    """Treino jogado em cena sem as horas gravadas (rules/progression.json#training_clock.scene_unrecorded)."""
    rule = c.universe.rules("progression")["training_clock"].get("scene_unrecorded") or {}
    summary = str((turn.get("intent") or {}).get("summary") or "")
    if not rule or not (re.search(rule["verb"], summary, re.I) and re.search(rule["span"], summary, re.I)):
        return
    if any(writes_training(o.get("path")) for o in turn.get("state_changes") or []) or any(
            isinstance(r.get("training"), dict) for r in turn.get("rolls") or []):
        return
    days, per = R.training_unit(c.universe)
    rep.warn("TRAINING_SCENE_UNRECORDED", "o resumo diz treino com duração e nenhuma hora foi gravada: op inc <aluno> "
                                          f"training.<arte>.hours <h> --reason treino:<arte> ({per} h de cena = 1 {'dia' if days == 1 else 'semana'} "
                                          "do relógio) e, "
                                          "para quem ensina, metade corrigindo ou inteiro praticando junto, --reason ensino:<aluno> "
                                          "(rules/progression.json#training_clock.hours_rule, #tutor.teaching_hours)")


def _daily_quest(c: Campaign, turn: dict) -> None:
    """A missão diária do Jogador do Sistema volta sozinha (rules/system.json#daily_quest.schedule; DEV-20261208-SL-58, klein:
    só o dia 2 agendado, os dias 4 a 6 sem janela). O turno que vira o dia agenda a do dia novo, uma vez por dia; o dia
    pulado inteiro não tem a dele (o dia virou sem a cena). Inerte sem o daily_quest e sem stats.level."""
    rule = (c.universe.optional_rules("system").get("daily_quest") or {}).get("schedule")
    pc = c.meta.get("player_character")
    minutes = max(0, int((turn.get("time") or {}).get("advance_minutes", 0) or 0))
    if not rule or not minutes or not isinstance(((c.character(pc or "") or {}).get("stats") or {}).get("level"), int):
        return
    from .opt_in import world_minutes
    from .turns import _next_sch

    clock = c.load("world/clock.json")
    day = int(cal_mod.advance(c.universe.calendar(), clock, world_minutes(c, minutes))["absolute_day"])
    ops = turn.setdefault("state_changes", [])
    known = json.dumps(c.load("agent_state/world.json", {}).get("scheduled") or []) + json.dumps(ops)
    if day == int(clock["absolute_day"]) or f'"daily_quest": {day}' in known:
        return
    ops.append({"by": "world", "op": "append", "file": "agent_state/world.json", "path": "scheduled", "reason": "sistema:missao_diaria",
                "value": {"id": _next_sch(c, turn), "day": day, "daily_quest": day, "description": rule["description"],
                          "status": "pending", "event": {"type": "training", "actors": [pc], "importance": 5},
                          "waits_pc": True, "at": rule.get("at", "madrugada"), "agenda": True}})


def _routine_training(c: Campaign, turn: dict, rep: Report) -> None:
    """Rotina de treino (decisão do autor, 2026-10-27
    porque ninguém lembrou de gravar): training.<arte>.routine = h/dia. Cada dia que fecha no turno soma as horas, salvo o
    dia que já teve treino gravado daquela arte (cena ou --training), marcado em training.<arte>.routine_day."""
    ops = turn.setdefault("state_changes", [])
    clock = c.load("world/clock.json")
    minutes = max(0, int((turn.get("time") or {}).get("advance_minutes", 0) or 0))
    start = int(clock["absolute_day"])
    from .opt_in import world_minutes

    end = int(cal_mod.advance(c.universe.calendar(), clock, world_minutes(c, minutes))["absolute_day"]) if minutes else start
    explicit = {(o.get("file"), o.get("path")) for o in ops}
    if end == start and not any(writes_training(path) for _, path in explicit):
        return
    added: dict[str, list[str]] = {}
    daily = bool(c.universe.rules("progression")["training_clock"].get("daily"))
    for cid, ch in c.characters().items():
        if daily and ch.get("kind") != "pc":
            continue  # o tick fecha a rotina do NPC no treino por dia (engine/world.py#routine_close)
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


def _update_world_counters(c: Campaign, turn: dict, relevant: bool, events: list[dict], rep: Report) -> list[str]:
    """Dois contadores do mundo vivo, com aviso no próprio turno.
    - Turnos de cena sem iniciativa de NPC (config.npc_initiative_every_turns; SM §38): só no turno quieto, nenhum NPC
      além do patrono decidiu nada e não é combate (cena cheia de NPCs reagindo já é mundo vivo).
    - Turnos de cena sem evento longe do PC (rules/social.json#npc_initiative.offstage_after_turns): esse não cala em cena
      cheia nem em combate. O primeiro calava em 50 de 60 turnos da klein, e lá houve 1 evento sem o PC em 40 turnos contra
      7 na dante."""
    if external.current(c):  # a cena externa não conta para o mundo vivo nem para o 🌑
        return []
    ws = c.load_copy("agent_state/world.json", DEFAULT_WORLD_STATE)
    itype = (turn.get("intent") or {}).get("type", "") or ""
    offstage = itype.startswith(("meta.", "creation."))  # ajuste de mesa não é cena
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
    clean = _clean_world_lines(c, turn, relevant and not offstage, ws, rep)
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
                  f"(skill rpg-npc-act, 'initiative': true; policies/npc_conduct.md, 'NPC de vínculo')"
                  + (f". Último NPC que decidiu sem a marca: {unmarked[0]} ({unmarked[1]}): se ele puxou o assunto ou pediu "
                     f"algo, era iniciativa" if unmarked else "")]


def _clean_world_lines(c: Campaign, turn: dict, scene: bool, ws: dict, rep: Report) -> list[str]:
    """Tema 'present' (config.content.themes) que some da narração por after_scenes turnos de cena narrados: aponta quem o
    carrega no estado (rules/narration.json#clean_world; decisão do autor, 2026-10-22; content.md §2, sanitizar é M13).
    O theme_skip adia skip_rearm cenas e só vale com quem carregue o tema no estado: na dante, dois skips com motivo de cena
    ("ninguém em cena") compraram 20 cenas cada, porque o aviso dizia "quem a carrega: ninguém" (recado nº 13 do Designer)."""
    from .sm_rules import law_status

    cw = c.universe.rules("narration").get("clean_world") or {}
    themes = ((c.meta.get("config") or {}).get("content") or {}).get("themes") or {}
    # o tema que falta no config vale 'present': o Mundo Pleno não tem dial no mundo (recado nº 37 C4)
    present = [k for k in (cw.get("themes") or {}) if themes.get(k, "present") == "present"]
    skipped = {k: v for k, v in (turn.get("theme_skip") or {}).items() if str(v or "").strip()}
    if present and skipped and not scene:  # na dante, o T000054 (world.tick) gravou o skip e o engine o ignorou calado
        rep.error("THEME_SKIP_NO_SCENE", f"theme_skip em turno que não conta como cena ({(turn.get('intent') or {}).get('type')}): "
                                         f"o motivo diz por que o tema não cabe numa cena narrada; grave-o no turno dessa cena "
                                         f"(rules/narration.json#clean_world)")
    if not present or not scene or not turn.get("narrative"):
        return []
    limit, rearm = int(cw.get("after_scenes") or 0), int(cw.get("skip_rearm") or 0)
    counts, streak, out = ws.setdefault("turns_since_theme", {}), ws.setdefault("theme_skips", {}), []
    near = c.load("scene.json", {}).get("location")
    place = (turn.get("scene") or {}).get("location") or near
    city = (c.location(scene_city(c, near) or "") or {}).get("name") or "a região da cena"
    tail = ("entra como quadro de fundo (uma frase do que se vê, sem gancho) ou pela vontade de quem o carrega; nunca por cena solta, "
            "nem o que tratado ou decisão aplicada já resolveu")
    clear = ws.setdefault("theme_clear", {})
    flags = set(turn.get("content_flags") or [])
    due, cands = set(ws.get("theme_due") or []), []
    for th in present:
        spec = cw["themes"][th]
        rx = re.compile(spec["pattern"], re.I) if spec.get("pattern") else None
        th_limit = int(spec.get("after_scenes") or limit)
        if clear.get(th) not in (None, place):  # o NÃO vale enquanto a cena fica no lugar; a volta pede de novo
            clear.pop(th)
        # o ecchi zera pela flag; os demais, pela prosa ou pelo evento configurado com o PC presente
        if ((set(spec.get("zero_by_flags") or []) & flags if not rx else
             rx.search(turn["narrative"]) or theme_fact_echo(c, rx, turn["narrative"], int(cw.get("fact_echo_words") or 0), int(cw.get("fact_echo_letters") or 0)))
                or any(e.get("type") in (spec.get("zero_by_events") or []) and not e.get("offscreen")
                       and c.meta.get("player_character") in (e.get("actors") or []) + (e.get("witnesses") or [])
                       for e in turn.get("events") or [])):
            counts[th], streak[th] = 0, 0
            due.discard(th)
            continue
        if spec.get("law") and law_status(c, spec["law"], place)[0] == "crime":
            # onde a lei do lugar faz do tema um crime (Milis, o Lichtreich), a cena não conta para ele: os outros temas contam
            # igual, e quem o pratica ali entra pelo crime (recado nº 37 B2)
            due.discard(th)
            continue
        if str(skipped.get(th) or "").strip():
            holders, canon = (theme_holders(c, rx, near), theme_canon(c, rx, near)) if rx else ([], None)
            if not holders and canon and canon[2]:
                rep.error("THEME_SKIP_NO_CARRIER", f"theme_skip.{th}: ninguém no estado carrega {spec['label']} em {city}; pelo cânone "
                                                   f"da região ({canon[0]}), «{canon[1]}». Grave quem o carrega ali (um NPC do lugar ou "
                                                   f"um fato do lugar, rpg-npc-act/fact) e deixe-o agir pela vontade dele quando a cena "
                                                   f"cruzar com ele; {tail} (rules/narration.json#clean_world)")
            # o oráculo do turno que disse NÃO neste lugar libera o skip aqui; o próximo lugar tenta de novo (recado nº 20)
            said_no = [o["log_id"] for o in turn.get("oracle") or [] if str(o.get("answer", "")).startswith("NÃO")
                       and o.get("log_id") and o["log_id"] in str(skipped[th])]
            if said_no:
                clear[th] = place
            if int(streak.get(th, 0)) >= 2 and not said_no and clear.get(th) != place:
                # na dante, 8 skips de escravidão com motivo verdadeiro ("o F0018 está noutra casa"): o skip adiava para sempre
                rep.error("THEME_SKIP_LOOP", f"{int(streak[th]) + 1}º theme_skip.{th} sem {spec['label']} na prosa desde a última vez (do "
                          f"terceiro em diante, recusado); {tail}"
                          + (f". Pelo cânone ({canon[0]}), «{canon[1]}»" if canon else "") + f": se ninguém aqui o carrega, um "
                          f"oracle com a chance do cânone ('há … neste lugar?') grava quem o carrega (fact); se disser NÃO, o skip "
                          f"passa citando o id dele (theme_skip.{th} \"D…: <motivo>\") e vale neste lugar (rules/narration.json#clean_world)")
            elif streak.get(th):
                rep.warn("THEME_SKIP_REPEAT", f"segundo theme_skip.{th} seguido sem {spec['label']} na prosa"
                                              + (f"; quem o carrega: {'; '.join(theme_carriers(c, spec['pattern'], near))}" if rx else "")
                                              + f"; {tail}")
            counts[th], streak[th] = min(int(counts.get(th, 0)) + 1, max(0, th_limit - rearm)), int(streak.get(th, 0)) + 1
        else:
            counts[th] = int(counts.get(th, 0)) + 1
        n = counts[th]
        # depois do limite o aviso volta a cada rearm cenas, com ou sem quem o carregue: ignorá-lo não compra outras 20 (recado nº 17);
        # o tema que perdeu a vaga para um mais atrasado sai na cena seguinte (theme_due)
        if th_limit and n and (n % th_limit == 0 or (rearm and n > th_limit and (n - th_limit) % rearm == 0) or (th in due and n >= th_limit)):
            cands.append((n, th))
    order = list(cw["themes"])  # no empate, a ordem das regras (a escravidão primeiro, como antes)
    dark = sorted(((n, th) for n, th in cands if cw["themes"][th].get("pattern")), key=lambda x: (-x[0], order.index(x[1])))
    ws["theme_due"] = [th for _, th in dark[1:]]  # um 🌑 por cena: vence o mais atrasado (recado nº 37 C3)
    faces = ws.setdefault("theme_face", {})

    def face(th: str) -> str:  # rodízio: a próxima face ainda não mostrada
        options = cw["themes"][th].get("faces") or []
        if not options:
            return ""
        i = int(faces.get(th, 0)) % len(options)
        faces[th] = i + 1
        return options[i]

    for n, th in dark[:1]:
        spec = cw["themes"][th]
        who = theme_carriers(c, spec["pattern"], near)
        nobody = who[0].startswith("ninguém no estado em")
        ask = face(th) if who[0].startswith("ninguém no estado") else ""  # a face só sem portador no estado (C2)
        out.append(f"🌑 Mundo limpo: {spec['label']} ('present') não aparece há {n} cenas narradas — quem a carrega: {'; '.join(who)}. "
                   + (f"Grave quem o carrega em {city} (um NPC do lugar ou um fato do lugar, rpg-npc-act/fact) e deixe-o agir "
                      f"pela vontade dele quando a cena cruzar com ele; {tail}; sem quem o carregue, o theme_skip é recusado"
                      if nobody else
                      f"O tema {tail}; se não cabe aqui, diga por quê (set theme_skip.{th} \"<motivo>\"): adia {rearm} cenas")
                   + (f". Uma pergunta ao mundo, pelo oráculo com a chance do cânone: há em {city} {ask}? O oráculo diz se existe na "
                      f"cidade, não no cômodo da cena; quem existe age pela vontade dele, nunca cena pronta" if ask else "")
                   + " (policies/content.md §2; rules/narration.json#clean_world)")
    for n, th in [x for x in cands if not cw["themes"][x[1]].get("pattern")]:  # o ecchi tem vaga própria (C3, C7)
        spec = cw["themes"][th]
        out.append(f"🌶️ {spec['label']}: {n} cenas narradas sem {' nem '.join(spec.get('zero_by_flags') or [])} nas content_flags. "
                   f"Sai do que a cena já tem (por exemplo, {face(th)}): acontece com os NPCs adultos, e o PC reage do jeito dele; "
                   f"com a flag, que roda a trava de idade de quem se expõe. Rubor, decote e retrato não contam; nunca cena solta, "
                   f"NPC posta ali para se expor nem opção no menu; se não cabe, set theme_skip.{th} \"<motivo>\" adia {rearm} cenas "
                   f"(policies/content.md §2; rules/narration.json#clean_world)")
    return out
