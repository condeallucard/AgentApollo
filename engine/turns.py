"""Registros de turno: criar, montar por pedaços, descartar e o atalho de passagem de tempo.

A CLI (`turn new`, `turn add`, `turn discard`, `time advance`) e os testes usam
estas funções; o agente sem Python segue o mesmo formato à mão
(`docs/state_format.md`).
"""

from __future__ import annotations

import argparse
import contextlib
import math
import copy
import difflib
import itertools
import json
import os
import re
import shlex
from datetime import datetime, timezone
from pathlib import Path

from .apply import ENGINE_FIELDS, KNOWLEDGE_ITEM_KEYS, PIECE_KEYS, TURN_RECORD, near_key, ApplyResult, ValidationFailed, apply_turn, turn_rel
from . import calendar as cal_mod
from .campaign import Campaign
from .errors import EngineError, Report
from .ops import OPS, _step, apply_op, parse_path
from .validate import hp_max, turn_seal
from .domain import treasury_line
from .world import contest_issue, domain_first_scene, initiative_load, scene_turns as _scene_turns  # noqa: F401 (o cli lê turns.initiative_load)


def next_turn_id(c: Campaign) -> str:
    return f"T{int(c.meta['counters']['turn']):06d}"


def blank_turn(c: Campaign, player_input: str = "", intent_type: str = "", actor: str | None = "") -> dict:
    meta = c.meta
    clock = c.clock
    if actor == "" and (intent_type or "").startswith("creation."):
        actor = None  # o turno de criação não tem ator (gm/character_creation.md §5)
    return {
        "turn": next_turn_id(c), "session": meta["session"]["current"], "base_revision": meta["revision"], "status": "proposed",
        "applied": None, "clock_before": {"absolute_day": clock["absolute_day"], "minute": clock.get("minute", 0)},
        "player_input": player_input or "",
        "intent": {"type": intent_type or "", "actor": meta["player_character"] if actor == "" else actor, "targets": [], "summary": ""},
        "relevant": True, "consulted": [], "rolls": [], "oracle": [], "resolution": "", "npc_decisions": [],
        "state_changes": [], "knowledge_changes": [], "facts": [], "rumors": [], "events": [],
        "memory": {"episodic": "", "persistent": [], "resolve_persistent": [], "amend": [], "chronicle": None},
        "time": {"advance_minutes": 0}, "scene": {}, "menu": None, "mentions": [], "content_flags": [], "narrative": "",
    }


def option_input(c: Campaign, n: int, extra: str = "") -> str:
    """turn new --option N: o texto exato da opção do menu em aberto (recado nº 3 do Designer
    T000284: o "Opção N" era digitado à mão, e o menu do disco não chegava ao Mestre)."""
    menu = c.load("scene.json", {}).get("pending_menu") or {}
    opts = menu.get("options") or []
    if not 1 <= n <= len(opts):
        raise EngineError("MENU_OPTION", f"--option {n}: o menu em aberto{' do ' + menu['served_turn'] if menu.get('served_turn') else ''} "
                                         f"tem {len(opts)} opções; a outra ação vai só por --input")
    return f"Opção {n}: {opts[n - 1]}" + (f" — {extra}" if extra else "")


def actions_in(player_input: str) -> int:
    """Ações numeradas na fala do jogador ("(1) … (2) …", "1. … 2) …"): a rolagem fica presa ao turno, então dividir é
    antes de rolar."""
    return len(set(re.findall(r"(?:^|\s)\(?(\d{1,2})[).](?=\s)", player_input or "")))


def rollless_streak(c: Campaign) -> int:
    """Turnos de jogo narrados seguidos, até o último, sem dado nem oráculo no registro e sem ⚖️/⚙️ na narração
    (rules/checks.json#roll_streak)."""
    n = 0
    for rel in reversed(c.listdir("turns")):
        t = c.load(rel)
        if t.get("status") != "applied" or not t.get("narrative") \
                or ((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.")):
            continue
        if t.get("rolls") or t.get("oracle") or "⚖" in t["narrative"] or "⚙" in t["narrative"]:
            return n
        n += 1
    return n


def stay_streak(c: Campaign) -> tuple[int, str]:
    """Turnos de jogo seguidos no lugar da cena atual, até o último (o lugar do turno é scene.location ou o do evento
    em cena; turno sem lugar fica no anterior)."""
    here = c.load("scene.json", {}).get("location") or ""
    n = 0
    for t in _scene_turns(c):
        loc = (t.get("scene") or {}).get("location") or next(
            (e["location"] for e in t.get("events") or [] if e.get("location") and not e.get("offscreen")), None)
        if loc and loc != here:
            break
        n += 1
    return n, here


def day_streak(c: Campaign) -> int:
    """Turnos de jogo seguidos, até o último, que terminam no dia de hoje (rules/narration.json#long_stay.same_day)."""
    today, n = c.today(), 0
    for t in _scene_turns(c):
        if int((t.get("clock_after") or {}).get("absolute_day", -1)) != today:
            break
        n += 1
    return n


def next_clock(c: Campaign) -> str | None:
    """O que vence enquanto o PC deixa o tempo passar (rules/narration.json#long_stay): o próximo relógio do mundo (facção,
    poder do mapa político, fio) e o próximo compromisso que o PC conhece (agendado com agenda), cada um com o dia."""
    cal = c.universe.calendar()
    clocks = [(f.get("name") or fid, k) for fid, f in c.factions().items() for k in f.get("clocks") or []]
    clocks += [(p.get("name") or p.get("id"), p.get("clock") or {}) for p in c.load("world/political_map.json", {}).get("powers") or []]
    clocks += [(t.get("title"), t.get("clock") or {}) for t in c.load("threads.json", {}).get("threads") or [] if t.get("status") == "active"]
    found = [(int(k["next_tick_day"]), k.get("name") or who if (k.get("name") or who) == who else f"{k['name']} ({who})")
             for who, k in clocks if k.get("status") != "complete" and k.get("cadence_days") and k.get("next_tick_day") is not None]
    agenda = [(int(s["day"]), s.get("description") or s.get("id")) for s in c.load("agent_state/world.json", {}).get("scheduled") or []
              if s.get("status") == "pending" and s.get("agenda") and s.get("day") is not None]

    def first(items: list[tuple[int, str]]) -> str | None:
        if not items:
            return None
        day = min(d for d, _ in items)
        year, season, d = cal_mod.from_absolute(cal, day)
        when = cal_mod.label(cal, {"year": year, "season": season, "day": d}).rsplit(",", 1)[0]
        names = {w.split(" (")[0]: w for k, w in reversed(items) if k == day}  # o fio com o nome do relógio da facção: um só
        return f"{', '.join(reversed(names.values()))} ({when})"
    parts = [f"relógio: {x}" for x in [first(found)] if x] + [f"compromisso: {x}" for x in [first(agenda)] if x]
    return "; ".join(parts) or None


def new_turn(c: Campaign, player_input: str = "", intent_type: str = "") -> tuple[str, bool]:
    """Cria ``turns/T*.json`` (proposto). Devolve (id, já_existia)."""
    tid = next_turn_id(c)
    rel = f"turns/{tid}.json"
    if c.exists(rel):
        existing = c.load(rel)
        if existing.get("status") == "proposed":
            if (existing.get("player_input") or "") != (player_input or ""):
                n = len(existing.get("rolls") or []) + len(existing.get("casts") or [])
                raise EngineError("PENDING_TURN", f"{tid} está proposto para outra ação ('{existing.get('player_input')}', {n} rolagem(ns)/feitiço(s)): "
                                                  f"aplique ou descarte antes (`turn discard`) — nunca misture rolagens de duas ações")
            return tid, True  # mesma ação: retomada idempotente
        raise EngineError("TURN_ID", f"{rel} existe com status {existing.get('status')}")
    turn = blank_turn(c, player_input, intent_type)
    if not intent_type.startswith("meta."):
        interest_ops(c, turn)  # quem já está na cena com o PC rola antes da prosa (rules/social.json#npc_interest)
        temperament_ops(c, turn)  # e o temperamento e a guarda (rules/social.json#npc_temperament)
        from .grimoire import sage_cues

        prev = f"turns/T{int(tid[1:]) - 1:06d}.json"
        if cues := sage_cues(c, c.load(prev) if c.exists(prev) else None):  # o que a dádiva diz, o apply cobra (SAGE_SILENT)
            turn["sage_cues"] = cues
    c.write_now(rel, turn)
    return tid, False


# ---------------------------------------------------------------- montador (turn add)
FOLDERS = (("pc_", "entities/characters"), ("npc_", "entities/characters"), ("fac_", "entities/factions"),
           ("quest_", "quests"), ("loc_", "world/locations"),
           ("tropa_", "entities/characters"))  # a tropa que o engine tropa chamar cria (achado DEV-20261203-SL-42)
LIST_FIELDS = {"mentions", "consulted", "content_flags", "content_participants", "intent.targets", "scene.present", "scene.recent"}
# o topo do turno que o Mestre escreve (docs/state_format.md; medido nas mesas): o resto ia solto ao registro e o drop não o
# tirava (achado giraud_ashton T000010: 'set profile.desire_match' criou 'profile' no turno). Os do blank_turn ficam no drop.
TURN_SKELETON = {"player_input", "intent", "relevant", "consulted", "resolution", "npc_decisions", "state_changes",
                 "knowledge_changes", "facts", "rumors", "events", "memory", "time", "scene", "menu", "mentions",
                 "content_flags", "narrative"}
TURN_OPTIONAL = {"theme_skip", "exposed", "content_participants", "skip_requested", "event_amend", "config", "round", "rounds",
                 "blessing_deferred", "reward_deferred", "sage_quiet", "adopt", "register", "domain_reports", "domain_seasons",
                 "company_cycles", "group_moves", "fame_marks", "house_moves", "civic_moves", "coalition_moves",
                 "triggers_checked"}
WHERE = re.compile(r"\b(state_changes|npc_decisions|knowledge_changes|facts|rumors)\[(\d+)\]|\bevento (\d+)\b")


class _PieceParser(argparse.ArgumentParser):
    def error(self, message):  # o lote inteiro é recusado, nunca o processo
        raise EngineError("BAD_PIECE", message)


# o que o Mestre quis dizer com a flag que o pedaço não tem (medido nas recusas BAD_PIECE das mesas, leva 109)
FLAG_MEANT = {("know", "--type"): "o como soube é o --source (witnessed, told, rumor…); quem contou vai em --via <id>",
              ("npc", "--offscreen"): "o fora de cena é do evento (event … --offscreen); a decisão do npc vai sem ele",
              ("event", "--since"): "--since é do rumor; o evento é do turno",
              ("rumor", "--public"): "o rumor já é público; --accurate se for verdade"}


def _flag_hint(parser: argparse.ArgumentParser, argv: list, message: str) -> str:
    """A flag que o pedaço não tem: as que ele tem e a mais parecida (o Mestre repetia o lote com a mesma flag errada:
    `know --type`, `npc --offscreen`; leva 109)."""
    if "unrecognized arguments" not in message or not argv:
        return ""
    sub = next((a.choices.get(argv[0]) for a in parser._actions if isinstance(a, argparse._SubParsersAction)), None)
    if sub is None:
        return ""
    flags = sorted(f for f in sub._option_string_actions if f.startswith("--"))
    wrong = [w for w in message.split(":", 1)[1].split() if w.startswith("--")]
    near = {w: FLAG_MEANT.get((argv[0], w)) or next(iter(difflib.get_close_matches(w, flags, n=1, cutoff=0.75)), None) for w in wrong}
    tips = "; ".join(f"{w} → {m}" for w, m in near.items() if m)
    return f" ({argv[0]} aceita {' '.join(flags)}{'; ' + tips if tips else ''})"


# as flags de lista (lidas por _ids): repetir soma, como o --refused (DEV-20261125-02, giraud T000061: o 2º --motive apagava o desejo)
LIST_FLAGS = {"--uses", "--perceived", "--motive", "--witnesses", "--actors", "--about", "--tags", "--party", "--related"}


def _merge_repeats(parser: argparse.ArgumentParser, argv: list) -> list:
    """A flag repetida no pedaço: a de lista junta os valores por vírgula; a de valor único recusa (o argparse guardava só o
    último, calado)."""
    sub = next((a.choices.get(argv[0]) for a in parser._actions if isinstance(a, argparse._SubParsersAction)), None) if argv else None
    if sub is None:
        return argv
    out, seen, i = [], {}, 0
    while i < len(argv):
        tok, val = argv[i], None
        flag = tok.split("=", 1)[0] if tok.startswith("--") else None
        act = sub._option_string_actions.get(flag) if flag else None
        if act is None or act.nargs is not None or not isinstance(act, argparse._StoreAction):
            out.append(tok)
            i += 1
            continue
        val, i = (tok.split("=", 1)[1], i + 1) if "=" in tok else (argv[i + 1] if i + 1 < len(argv) else None, i + 2)
        if val is None:
            out.append(tok)  # o argparse recusa a flag sem valor
            continue
        if flag in seen:
            if flag not in LIST_FLAGS:
                raise EngineError("BAD_PIECE", f"{flag} repetido em {argv[0]}: vale um só (o segundo apagava o primeiro)")
            out[seen[flag]] += "," + val
            continue
        out += [flag, val]
        seen[flag] = len(out) - 1
    return out


def piece_usage(piece: str) -> str:
    """As linhas do PIECE_HELP do pedaço (a dele e as de continuação), para a recusa de sintaxe."""
    lines = PIECE_HELP.splitlines()
    k = next((i for i, line in enumerate(lines) if line.startswith(f"  {piece} ")), None)
    if k is None:
        return " (turn add --help)"
    out = [lines[k], *itertools.takewhile(lambda x: x.startswith("      "), lines[k + 1:])]
    return "\n   gramática:\n" + "\n".join(out)


PIECE_HELP = """pedaços (um por linha; aspas como no shell; valor JSON quando é JSON, senão texto; lista por vírgula ou flag repetida,
  que soma: --motive desejo --motive G2; flag de valor único repetida recusa):
  op <set|inc|append|merge|remove|create> <alvo> [caminho] [valor]   --reason --by --match JSON --from arq
      alvo: pc_/npc_/fac_/quest_/loc_/tropa_<id> ou caminho (agent_state/npc_x, relationships/npc_x, threads.json)
  event <tipo> <resumo> --importance 1–10   --actors --witnesses --location --public ["<o que os de fora viram>"; sozinho = o resumo] --offscreen --extra JSON --fulfills SCH…
                                   (actors e witnesses sabem o resumo inteiro: só o que viram e ouviram ali; o antes, outro lugar, a intenção não dita e quem só chega no fim vão em evento à parte)
  npc <id> <decisão>               --uses K…|@k<n> (do 0, como o @n)|@<rótulo> --perceived --motive G…|i1|plano|E…|fac_…|npc_…|desejo --keeps "<por que não muda>" --stance admira|nao_suporta|teme (a linha da profile.stance que move a decisão) --agent-state JSON --fulfills SCH… --checked (conferiu o que ele quer com a história)
                                   --initiative --consent (sinais, sem valor: escrever 'true' recusa o lote)
                                   --refused "<limite:id|barreira:E…|resposta>|<o que negou>" (repete; negativa da dádiva viva, origins.json#patron.gift)
  know <quem> <crença> --source …  --about --via --confidence --secret --false --fact --label <rótulo> (o npc cita @<rótulo>)
                                   --event E… (o que viu) --limit <portador>:<traço>:<limite> (o fato de UM limite de poder de outra obra)
                                   --reach r<n> (no portador _public: a faixa da rolagem do engine reach; rules/social.json#public_reach)
                                   retirar (só meta.retcon): set knowledge_changes '{"holder": "npc_x", "retract": "K…", "reason": "retcon:<motivo>"}' --append
  fact <afirmação>                 --about --tags --by --domain --secret
  rumor <afirmação> --origin <loc> --about --event @n|E… --accurate --as <outro nome do PC, ou o verdadeiro> --as-why <conta do grupo com título> --since <dia|-N|"-4 anos"> (antigo) --peso notavel|extraordinario (prazo ÷2, ÷4)
  schedule <dia|+N|"+2 estações"> <descrição>   --at <período> --agenda (o PC sabe: vai ao 📅) --type --location --actors --importance
                                    --waits-pc sim|nao (obrigatório com o PC em --actors: espera por ele, ou o mundo faz sem ele)
                                   --contest <caso> (disputa entre os 2 de --actors: o engine rola no prazo; rules/checks.json#contests)
                                   --stake "<o que o PC tem em jogo>" (palavra ou interesse dele: a disputa espera o PC)
  ordem <item> "<o que chega>"    --qty N --pressa <nível> (rules/economy.json#orders.haste) --to <quem recebe> --payer <quem paga> --location <onde chega>
                                   (encomenda a terceiro: debita pela tabela, agenda a entrega no prazo da faixa de custo, 📦 no 📅,
                                   e grava o contrato; a entrega chega sozinha no turno em que o relógio passa, item no inventário)
  travel <loc destino> --party a,b --days N (distância no ritmo do mundo; sem ela, a rota gravada) --hours H --mode --world-pace
                                   (move o PC e o grupo, avança o relógio no ritmo do PC (o dial, ou a corrida da ficha de 3× em
                                   diante: rules/travel.json#pc_speed), ou no da coluna com --world-pace,
                                   grava a rota nova; a cena é montagem)
                                   --training "quem:arte,…" [--hours-per-day H] (treino na estrada: H h por dia, teto 3)
  thread <id> <título> --nature <n> --hook <…>   --clock N --cadence D --on-complete <…> --related a,b
                                   --against-pc [quem,…] (alguém tentou matar, ferir ou derrubar o PC; com quem, a cena
                                   com ele também conta; fio velho: op set no against_pc, true ou a lista)
  menu <1> <2> <3> [<4> <5>]       --free ["<texto>"] (de 3 a 5 opções; a livre leva o número seguinte; sem texto, "Outra ação (descreva)")
                                   --edge <n> | --edge-skip "<porquê>" (cena de fio against_pc: a opção mais dura; MENU_EDGE; o 3º pulo seguido recusa)
                                   --day <n> | --day-skip "<porquê>" (dia longo, o 🕰️ do turn new: a opção que vira o dia; MENU_DAY)
                                   --keep <n> "<o que muda>" (a opção que volta pelo 3º menu seguido; o efeito entra no texto dela; MENU_REPEAT)
  set <campo> <valor>              --from arq --append  (intent.summary, resolution, scene.location, time.advance_minutes,
                                   memory.episodic, memory.persistent, memory.amend, narrative…; rumors[0].about_event @3)
  drop <campo>[n]                  tira um pedaço do turno (events[2], rumors[0]); o @n dos seguintes é renumerado
  drop <campo>[n].<chave>          tira uma chave do pedaço (events[0].public); chave fora do formato recusa (SCHEMA)
  drop <campo>                     tira um campo opcional do topo do turno (skip_requested, theme_skip…)
  why r<n> "<fonte>"               a fonte de uma rolagem do turno feita sem --why (o dado fica; marca why_late)
  feito r<n> "<o ato>"             o feito casual (sucesso sem dado por faixas), no tamanho de quem age, com a sobra do 📐; vai literal à narração
  clone <portador> <parte>         a parte cortada vira cópia que dura a luta (clones_on_cut; ficha, encontro e cena)
o lote soma ao turno, nunca troca: para refazer tudo, turn reset <c> <T> (as rolagens ficam)
o prazo de um plano de NPC é um schedule; ajuda completa: engine/README.md (Montador de turno)"""


def piece_parser() -> argparse.ArgumentParser:
    p = _PieceParser(prog="turn add <c>", add_help=False)
    sub = p.add_subparsers(dest="piece", required=True, metavar="op|event|npc|know|fact|rumor|schedule|ordem|travel|thread|menu|set|drop|why|clone")
    o = sub.add_parser("op", add_help=False)
    o.add_argument("kind", choices=OPS)
    o.add_argument("target", help="pc_/npc_/fac_/quest_/loc_/tropa_<id> ou caminho (agent_state/npc_x, threads.json)")
    o.add_argument("rest", nargs="*", help="[caminho] [valor JSON ou texto]")
    o.add_argument("--reason")
    o.add_argument("--by", default="gm")
    o.add_argument("--match")
    o.add_argument("--from", dest="src")
    e = sub.add_parser("event", add_help=False)
    e.add_argument("type")
    e.add_argument("summary")
    for flag in ("--actors", "--witnesses", "--location", "--extra", "--fulfills"):
        e.add_argument(flag)
    e.add_argument("--public", nargs="?", const=True)  # sozinho = os de fora viram o mesmo resumo (11 recusas nas mesas)
    e.add_argument("--importance", type=int)
    e.add_argument("--offscreen", action="store_true")
    n = sub.add_parser("npc", add_help=False)
    n.add_argument("npc")
    n.add_argument("decision")
    for flag in ("--uses", "--perceived", "--agent-state", "--fulfills", "--motive", "--keeps"):
        n.add_argument(flag)
    n.add_argument("--stance", choices=("admira", "nao_suporta", "teme"))
    n.add_argument("--refused", action="append")
    n.add_argument("--initiative", action="store_true")
    n.add_argument("--consent", action="store_true")
    n.add_argument("--checked", action="store_true")
    k = sub.add_parser("know", add_help=False)
    k.add_argument("holder")
    k.add_argument("belief")
    k.add_argument("--source", required=True)
    for flag in ("--about", "--via", "--fact", "--event", "--limit", "--reach"):  # --limit <portador>:<traço>:<limite> (combat.json#outside_powers.limits)
        k.add_argument(flag)  # --reach r<n>: o post no portador _public, com a faixa da rolagem do engine reach
    k.add_argument("--confidence", default="high")
    k.add_argument("--label")
    k.add_argument("--secret", action="store_true")
    k.add_argument("--false", action="store_true", dest="inaccurate")
    for flag in ("--group", "--where"):  # grupo de extras sem ficha, no primeiro saber dele (holder _group_<nome>)
        k.add_argument(flag)
    k.add_argument("--size", type=int)
    f = sub.add_parser("fact", add_help=False)
    f.add_argument("statement")
    for flag in ("--about", "--tags", "--by", "--domain"):
        f.add_argument(flag)
    f.add_argument("--secret", action="store_true")
    r = sub.add_parser("rumor", add_help=False)
    r.add_argument("statement")
    r.add_argument("--origin", required=True)
    for flag in ("--about", "--event", "--as", "--as-why", "--since"):
        r.add_argument(flag)
    r.add_argument("--accurate", action="store_true")
    r.add_argument("--peso", choices=["comum", "notavel", "extraordinario"])
    sc = sub.add_parser("schedule", add_help=False)
    sc.add_argument("day")
    sc.add_argument("description")
    for flag in ("--at", "--type", "--location", "--actors", "--contest", "--stake"):
        sc.add_argument(flag)
    sc.add_argument("--importance", type=int)
    sc.add_argument("--agenda", action="store_true")
    sc.add_argument("--waits-pc", choices=["sim", "nao"], dest="waits_pc")
    od = sub.add_parser("ordem", add_help=False)
    od.add_argument("item", help="chave de rules/economy.json ou de world/prices.json")
    od.add_argument("description")
    od.add_argument("--qty", type=int, default=1)
    od.add_argument("--pressa", default="normal")
    for flag in ("--to", "--payer", "--location"):
        od.add_argument(flag)
    tv = sub.add_parser("travel", add_help=False)
    tv.add_argument("to")
    tv.add_argument("--party")
    tv.add_argument("--days", type=float)
    tv.add_argument("--hours", type=float)
    tv.add_argument("--mode")
    tv.add_argument("--world-pace", action="store_true")
    tv.add_argument("--training")
    tv.add_argument("--hours-per-day", type=int)
    th = sub.add_parser("thread", add_help=False)
    th.add_argument("id")
    th.add_argument("title")
    for flag in ("--nature", "--hook"):
        th.add_argument(flag, required=True)
    for flag in ("--on-complete", "--related"):
        th.add_argument(flag)
    th.add_argument("--clock", type=int)
    th.add_argument("--cadence", type=int)
    th.add_argument("--against-pc", nargs="?", const=True)
    m = sub.add_parser("menu", add_help=False)
    m.add_argument("options", nargs="+")
    m.add_argument("--free", nargs="?")  # --free sozinho = a livre de sempre (achado dante_silbern T000200)
    m.add_argument("--edge", type=int)  # a opção mais dura, no fio against_pc (rules/narration.json#menu_edge)
    m.add_argument("--edge-skip")
    m.add_argument("--day", type=int)  # a opção que vira o dia, no dia longo (rules/narration.json#menu_day)
    m.add_argument("--day-skip")
    m.add_argument("--keep", nargs=2, action="append")  # a opção que volta pela 3ª vez e o que ela muda (rules/narration.json#menu_repeat)
    s = sub.add_parser("set", add_help=False)
    s.add_argument("field")
    s.add_argument("value", nargs="?")
    s.add_argument("--from", dest="src")
    s.add_argument("--append", action="store_true")
    sub.add_parser("drop", add_help=False).add_argument("item")
    cl = sub.add_parser("clone", add_help=False)
    cl.add_argument("bearer", help="quem tem clones_on_cut")
    cl.add_argument("part", help="a parte cortada (dedo, mão…): o GM atesta o golpe")
    ft = sub.add_parser("feito", add_help=False)
    ft.add_argument("roll", help="r<n>: o sucesso automático por faixas deste turno")
    ft.add_argument("text", help="o ato no tamanho de quem age, com a sobra da faixa do 📐 (rules/attributes.json#task_bands.narrate)")
    w = sub.add_parser("why", add_help=False)
    w.add_argument("roll", help="r<n>: rolagem deste turno sem fonte")
    w.add_argument("source", help="de onde sai a fórmula (cast c1 + tabela, ficha, regra)")
    return p


def _ids(text: str | None) -> list[str]:
    return [x.strip() for x in (text or "").split(",") if x.strip()]


def _obj(text: str, flag: str):
    try:
        return json.loads(text)
    except ValueError as exc:
        raise EngineError("BAD_PIECE", f"{flag}: JSON inválido ({exc})") from None


def _value(raw: str | None, src: str | None):
    """Valor JSON se for JSON (número, lista, objeto, true), senão o texto; --from lê de arquivo (.json = JSON)."""
    if src:
        if os.name == "nt" and re.match(r"^/[a-zA-Z]/", src):  # caminho do Git Bash (/c/Users/…) que o Python do Windows não abre
            src = f"{src[1]}:{src[2:]}"
        try:
            text = Path(src).read_text(encoding="utf-8")
        except OSError as exc:
            raise EngineError("BAD_PIECE", f"--from: {exc}") from None
        return _obj(text, "--from") if src.endswith(".json") else text.rstrip("\n")
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        # '[fac_x]' sem aspas virava o texto "[fac_x]" e o NPC saía da facção (giraud_ashton T000021–T000028; 4 de 4 no histórico)
        if isinstance(raw, str) and raw.strip()[:1] in "[{" and raw.strip():
            raise EngineError("BAD_PIECE", f"valor {raw.strip()[:40]} parece JSON e não é: lista e objeto vão em JSON, com "
                                           f"aspas (ex.: '[\"fac_x\"]'); texto que começa com colchete vai com --from") from None
        return raw


def _file_of(target: str) -> str:
    if target.endswith(".json"):
        return target
    if "/" in target:
        return target + ".json"
    for prefix, folder in FOLDERS:
        if target.startswith(prefix):
            return f"{folder}/{target}.json"
    raise EngineError("BAD_PIECE", f"alvo '{target}': id com prefixo {'/'.join(p for p, _ in FOLDERS)} ou caminho "
                                   f"(agent_state/npc_x, relationships/npc_x, threads.json)")


def _derive_hp(c: Campaign, sheet) -> None:
    """Ficha nova sem PV ganha o da regra (SM §6): fórmula pela VIT ou o piso do rank (decisão do autor, 2026-10-18)."""
    stats = sheet.get("stats") if isinstance(sheet, dict) and not sheet.get("stub") and not sheet.get("monster") else None
    if not isinstance(stats, dict) or not isinstance((stats.get("attributes") or {}).get(c.universe.role("VIT")), int):
        return
    hp = stats["hp"] = stats.get("hp") or {}
    if isinstance(hp, dict) and hp.get("max") is None:
        expected, floor, _, _ = hp_max(c, sheet)
        hp["max"] = max(expected, floor)
        hp.setdefault("current", hp["max"])


@contextlib.contextmanager
def batch_locations(c: Campaign, turn: dict):
    """Os locais que o lote cria (`op create world/locations/…`) valem na cadeia enquanto o lote se monta: o dado da raça
    e o 🧭 liam só o disco, e a ficha da casa nova dava RACE_NO_DEMOGRAPHY e `📍 ?` (achado dante T000140). Só os que
    nem existem nem estão encenados; saem ao fim, e o resto do que estava encenado fica."""
    added = []
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        if o.get("op") == "create" and rel.startswith("world/locations/") and isinstance(o.get("value"), dict) and not c.exists(rel):
            c.stage(rel, o["value"])
            added.append(rel)
    try:
        yield
    finally:
        for rel in added:
            c.unstage(rel)


def _race_of(c: Campaign, turn: dict, rel: str, sheet) -> None:
    """O NPC novo sem raça concreta ganha a do dado pela demografia do lugar (rules/races.json#demography; recado nº 19 do
    Designer): o Mestre passa só o filtro em profile.race; 'adulta' entra sozinha em cena íntima e em local adult_venue."""
    from .oracle import race_roll
    from .world import adult_venue

    if not isinstance(sheet, dict) or sheet.get("kind") != "npc" or sheet.get("stub") or sheet.get("monster") is not None or c.exists(rel):
        return
    prof = sheet.setdefault("profile", {})
    asked = str(prof.get("race") or "")
    filters = [f for f in asked.split("+") if f]
    known = set((c.universe.rules("races").get("demography") or {}).get("filters") or {}) | {"adulta"}
    if c.universe.race(asked) is not None or not set(filters) <= known:
        return  # à mão: o ⚙️ do turn add a mostra; fora da tabela, o apply recusa (RACE_NOT_CONCRETE)
    lid = sheet.get("location") or (turn.get("scene") or {}).get("location") or c.load("scene.json", {}).get("location")
    with batch_locations(c, turn):  # a casa criada num pedaço anterior do lote (achado dante T000140)
        if set(turn.get("content_flags") or []) & {"romance", "intimidade", "sexual"} or adult_venue(c, lid):
            filters.append("adulta")
        prof["race"] = race_roll(c, rel.rsplit("/", 1)[-1].removesuffix(".json"), lid, sorted(set(filters)))["answer"]


def race_lines(c: Campaign, turn: dict) -> list[str]:
    """O 🎲 da raça que o engine rolou para cada NPC novo do turno, ou o ⚙️ da escolhida pelo Mestre, e como a prosa a diz."""
    from .dice import read_log
    from .rules import race_words

    log = [r for r in read_log(c.root).values() if r.get("kind") == "race"]
    out = []
    for o in turn.get("state_changes") or []:
        rel, v = str(o.get("file") or ""), o.get("value")
        if o.get("op") != "create" or not rel.startswith("entities/characters/") or not isinstance(v, dict) \
                or v.get("kind") != "npc" or v.get("stub") or v.get("monster") is not None:
            continue
        npc, race = rel.rsplit("/", 1)[-1].removesuffix(".json"), (v.get("profile") or {}).get("race") or ""
        if c.universe.race(race) is None:
            continue
        said = f"; a prosa diz a raça ({', '.join(race_words(c.universe, race)[:4])})"
        r = next((r for r in reversed(log) if r.get("npc") == npc and r.get("answer") == race), None)
        out.append(f"🎲 {npc}: raça pela demografia de {r['where']}" + (f" ({'+'.join(r['filters'])})" if r["filters"] else "")
                   + f", {r['expr']} → {r['total']}: {race}{said}" if r else f"⚙️ {npc}: raça escolhida pelo Mestre, sem dado ({race}){said}")
    return out


def canon_look_lines(c: Campaign, turn: dict) -> list[str]:
    """O retrato do card da obra para cada ficha que o turno cria com canon_ref (DEV-20261203-SL-38): a ficha o copia."""
    from .canon import canon_look, canon_mind, table_age
    from .world import canon_year

    cy = math.floor(canon_year(c))  # o ano da obra na mesa (rules/world.json#canon_time), não o do calendário
    out = []
    for o in turn.get("state_changes") or []:
        rel, v = str(o.get("file") or ""), o.get("value")
        if o.get("op") == "create" and rel.startswith("entities/characters/") and isinstance(v, dict) and v.get("canon_ref") \
                and v.get("kind") != "pc":
            who = rel.rsplit('/', 1)[-1].removesuffix('.json')
            if look := canon_look(c.universe, v["canon_ref"], cy):
                out.append(f"🪞 {who}: o retrato sai do card {v['canon_ref']}: {look}")
            if age := table_age(c.universe, c.meta.get("config"), v["canon_ref"], cy):
                out.append(f"🎂 {who}: nesta mesa tem {age} anos (config.canon_age={c.meta['config']['canon_age']}: a idade da obra "
                           f"avançada, corpo adulto); o profile.birth segue, e o card fica como está")
            if mind := canon_mind(c.universe, v["canon_ref"], cy):
                out.append(f"🎭 {who}: a pessoa do card {v['canon_ref']}, que a ficha copia (profile; o quer e o reage ao PC no "
                           f"agent_state: goals e trajectory), porque o papel NPC só lê a ficha: {mind}")
    return out


def _desire_match(c: Campaign, rel: str, sheet) -> None:
    """A NPC nova chega com o dado do corpo do gosto do PC, antes da prosa (rules/social.json#pc_desire)."""
    from .oracle import desire_roll

    roll = desire_roll(c, rel.rsplit("/", 1)[-1].removesuffix(".json"), sheet) if isinstance(sheet, dict) and not c.exists(rel) else None
    if roll:
        sheet.setdefault("profile", {})["desire_match"] = roll["answer"]


def _interest_new(c: Campaign, rel: str, sheet) -> None:
    """A NPC nova chega com o dado do interesse pelo PC (rules/social.json#npc_interest)."""
    from .oracle import interest_roll

    roll = interest_roll(c, rel.rsplit("/", 1)[-1].removesuffix(".json"), sheet, new=True) if isinstance(sheet, dict) and not c.exists(rel) else None
    if roll:
        sheet.setdefault("profile", {})["pc_interest"] = roll["reading"]


def _temperament_new(c: Campaign, rel: str, sheet) -> None:
    """A NPC nova chega com o temperamento e a guarda do dado (rules/social.json#npc_temperament; recado nº 38 D)."""
    from .oracle import temperament_roll

    roll = temperament_roll(c, rel.rsplit("/", 1)[-1].removesuffix(".json"), sheet, new=True) \
            if isinstance(sheet, dict) and not c.exists(rel) else None
    if roll:
        sheet.setdefault("profile", {}).update(temperament=roll["temperament"], guard=roll["guard"])
        from .oracle import temper_list

        if "fetiche" in temper_list(roll["temperament"]):
            from .oracle import fetish_roll

            kind = fetish_roll(c, rel.rsplit("/", 1)[-1].removesuffix(".json"))
            if kind:
                sheet["profile"]["fetish_kind"] = kind["fetish_kind"]


def _sheet_new(c: Campaign, rel: str, sheet) -> None:
    """A ficha nova da pessoa nasce com as marcas do corpo e o degrau da escada do dado (rules/social.json#npc_sheet); a
    marca que o Mestre já escreveu fica (a canônica não rola)."""
    from .canon import canon_body
    from .oracle import body_scale_roll, intimate_allowed, ladder_start_roll, new_sheet, skin_mark_roll

    if not new_sheet(sheet) or c.exists(rel):
        return
    npc, prof = rel.rsplit("/", 1)[-1].removesuffix(".json"), sheet["profile"]
    prof.setdefault("sheet_day", c.today())  # o dia em que a ficha nasce: a régua da revisão dos gatilhos
    if sheet.get("canon_ref") and intimate_allowed(c, sheet) and (body := canon_body(c.universe, sheet["canon_ref"])):
        prof["body_scale"] = {**body, **(prof.get("body_scale") or {})}  # a canônica adulta: o corpo da obra, sem dado
    if roll := body_scale_roll(c, npc, sheet):
        prof["body_scale"] = {**roll["marks"], **(prof.get("body_scale") or {})}
    if roll := ladder_start_roll(c, npc, sheet):
        prof.setdefault("with_pc", {})["degrau"] = roll["step"]
    if roll := skin_mark_roll(c, npc, sheet):
        prof["skin_mark"] = roll["mark"] or False


def stub_completed(c: Campaign, turn: dict) -> dict:
    """{npc: a ficha como fica} do esboço que o turno completa (op set stub false): é a criação da ficha para os dados do
    gosto, do interesse e do temperamento (achado giraud_ashton T000010: a Serafina saiu do esboço sem 💗, 💞 nem 🌹)."""
    out = {}
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        npc = rel.rsplit("/", 1)[-1].removesuffix(".json")
        ch = c.character(npc) if rel.startswith("entities/characters/") else None
        if ch and ch.get("stub") and o.get("op") == "set" and o.get("path") == "stub" and not o.get("value"):
            after = ch
            for p in turn["state_changes"]:
                if p.get("file") == rel and p.get("op") != "create" and p.get("path"):
                    with contextlib.suppress(EngineError):
                        after = apply_op(after, p)[0]
            out[npc] = after
    return out


def stub_roll_ops(c: Campaign, turn: dict) -> None:
    """O esboço completado no turno rola como a ficha nova (o create do _op), antes da prosa; o dado vira op, e refazer o
    lote devolve o mesmo dado do log."""
    from .oracle import desire_roll, fetish_roll, interest_roll, temper_list, temperament_roll

    ops = turn.setdefault("state_changes", [])
    for npc, after in stub_completed(c, turn).items():
        rel, got = f"entities/characters/{npc}.json", {}
        if roll := desire_roll(c, npc, after):
            got["desire_match"] = roll["answer"]
        if roll := interest_roll(c, npc, after, new=True):
            got["pc_interest"] = roll["reading"]
        if roll := temperament_roll(c, npc, after, new=True):
            got.update(temperament=roll["temperament"], guard=roll["guard"])
            if "fetiche" in temper_list(roll["temperament"]) and (kind := fetish_roll(c, npc)):
                got["fetish_kind"] = kind["fetish_kind"]
        from .oracle import body_scale_roll, ladder_start_roll, new_sheet, skin_mark_roll  # a ficha nova (rules/social.json#npc_sheet)

        if (roll := body_scale_roll(c, npc, after)) and not ((after.get("profile") or {}).get("body_scale")):
            got["body_scale"] = roll["marks"]
        if roll := ladder_start_roll(c, npc, after):
            got["with_pc.degrau"] = roll["step"]
        if new_sheet(after) and (roll := skin_mark_roll(c, npc, after)):
            got["skin_mark"] = roll["mark"] or False
        for key, value in got.items():
            if not any(o.get("file") == rel and o.get("path") == f"profile.{key}" for o in ops):
                ops.append({"by": "rules", "op": "set", "file": rel, "path": f"profile.{key}", "value": value,
                            "reason": "dado da ficha que sai do esboço (rules/social.json#pc_desire, #npc_interest, #npc_temperament)"})


def temperament_ops(c: Campaign, turn: dict) -> None:
    """A ficha antiga em cena com o PC rola uma vez (rules/social.json#npc_temperament), como o interest_ops: o dado vira as
    ops que gravam profile.temperament e profile.guard; refazer o lote devolve o mesmo dado."""
    from .apply_narrative import author_overrides
    from .oracle import temper_list, temperament_roll

    pc = c.meta.get("player_character")
    present = list(dict.fromkeys((c.load("scene.json", {}).get("present") or []) + ((turn.get("scene") or {}).get("present") or [])))
    if pc not in present:
        return
    ops, mine = turn.setdefault("state_changes", []), None
    for npc in present:
        ch, rel = c.character(npc), f"entities/characters/{npc}.json"
        if not ch or any(o.get("file") == rel and (o.get("op") == "create" or o.get("path") in ("profile.temperament", "profile.guard"))
                         for o in ops):
            continue
        mine = author_overrides(c) if mine is None else mine
        if {(rel, "profile.temperament"), (rel, "profile.guard")} & mine:
            continue  # a troca do autor vence o dado do log (achado dante_silbern T000262)
        roll = temperament_roll(c, npc, ch)
        prof = ch.get("profile") or {}
        if roll and (temper_list(prof.get("temperament")), prof.get("guard")) != (temper_list(roll["temperament"]), roll["guard"]):
            why = f"dado do temperamento e da guarda ({roll['id']}; rules/social.json#npc_temperament)"
            ops += [{"by": "rules", "op": "set", "file": rel, "path": "profile.temperament", "value": roll["temperament"], "reason": why},
                    {"by": "rules", "op": "set", "file": rel, "path": "profile.guard", "value": roll["guard"], "reason": why}]
        temper = (roll or {}).get("temperament") or prof.get("temperament")
        if "fetiche" in temper_list(temper) and not prof.get("fetish_kind") and (rel, "profile.fetish_kind") not in mine \
                and not any(o.get("file") == rel and o.get("path") == "profile.fetish_kind" for o in ops):
            from .oracle import fetish_roll, fetish_shown  # a de fetiche sem o tipo rola uma vez (leva 133)

            kind = None if fetish_shown(c, npc) else fetish_roll(c, npc)  # a que a mesa já mostrou: o Mestre grava
            if kind:
                ops.append({"by": "rules", "op": "set", "file": rel, "path": "profile.fetish_kind", "value": kind["fetish_kind"],
                            "reason": f"dado do tipo de fetiche ({kind['id']}; rules/social.json#npc_temperament.fetishes)"})


def temperament_lines(c: Campaign, turn: dict) -> list[str]:
    """O 🌹 do turno: o dado do temperamento e da guarda de cada NPC que o turno grava, com o que a ficha ainda pede."""
    from .dice import read_log
    from .oracle import grammatical_gender, roll_text, temper_label, temper_list, temperament_form

    rule = c.universe.rules("social").get("npc_temperament") or {}
    log = {r.get("npc"): r for r in read_log(c.root).values() if r.get("kind") == "temperament"}
    out, seen = [], set()
    for o in turn.get("state_changes") or []:
        npc = str(o.get("file") or "").rsplit("/", 1)[-1].removesuffix(".json")
        r = log.get(npc) if str(o.get("file")).startswith("entities/characters/") and npc not in seen and (
            o.get("op") == "create" or (o.get("path") == "profile.temperament" and o.get("op") != "remove")) else None
        if not r:
            continue
        seen.add(npc)
        prof = ((o.get("value") if o.get("op") == "create" else c.character(npc)) or {}).get("profile") or {}
        need = (["profile.guard_line (como o temperamento aparece com a guarda)"] if r["guard"] != "nenhuma"
                and not str(prof.get("guard_line") or "").strip() else []) \
            + (["profile.fetish (qual)"] if "fetiche" in temper_list(r["temperament"]) and not str(prof.get("fetish") or "").strip() else [])
        male = grammatical_gender(prof) == "m"
        meaning = "; ".join((((rule.get("forms") or {}).get("meaning_m") or {}).get(t) if male else None)
                            or (rule.get("temperaments") or {}).get(t, "") for t in temper_list(r["temperament"]))
        lk = r.get("likes") or {}
        liked = (f"gosto do PC d100 {lk['total']} contra {lk['chance']}% → {lk['answer']}"
                 + (f" ({lk['pick_expr']}: {lk['pick'].replace('fetiche:', 'fetiche ')})" if lk.get("pick") else "") + "; ") if lk else ""
        out.append(f"🌹 {npc}: {liked}temperamento {roll_text(r)}: {temper_label(c, prof, r['temperament'])} ({meaning}); "
                   f"guarda {r['guard_expr']} → {r['guard_total']}: {temperament_form(c, prof, r['guard'])}"
                   + (f"; grave {' e '.join(need)} neste turno" if need else "")
                   + ("; na ficha antiga, é o que já era e não se mostrou: revela-se daqui em diante, sem retcon"
                      if o.get("op") != "create" else f"; {rule['own_line']}" if rule.get("own_line") else ""))
    return out


def interest_ops(c: Campaign, turn: dict) -> None:
    """A ficha antiga em cena com o PC rola uma vez (rules/social.json#npc_interest): no turn new, quem já está; no turn add,
    quem o lote põe no scene.present. O dado vira a op que grava profile.pc_interest; refazer o lote devolve o mesmo dado."""
    from .apply_narrative import author_overrides
    from .oracle import interest_roll

    from .dice import read_log
    from .world import attitude_rose_since

    pc = c.meta.get("player_character")
    present = list(dict.fromkeys((c.load("scene.json", {}).get("present") or []) + ((turn.get("scene") or {}).get("present") or [])))
    if pc not in present:
        return
    # a de fora da cena cuja atitude subiu depois do último dado (o recado; rules/social.json#attitude_review, leva 149)
    log = {r.get("npc"): r for r in read_log(c.root).values() if r.get("kind") == "interest"}
    present += [n for n, r in log.items() if n not in present and attitude_rose_since(c, n, r.get("rolled_in"))]
    ops, mine = turn.setdefault("state_changes", []), None
    for npc in present:
        ch, rel = c.character(npc), f"entities/characters/{npc}.json"
        if not ch or any(o.get("file") == rel and (o.get("op") == "create" or o.get("path") == "profile.pc_interest") for o in ops):
            continue
        mine = author_overrides(c) if mine is None else mine
        if (rel, "profile.pc_interest") in mine:
            continue  # a troca do autor vence o dado do log (achado dante_silbern T000262)
        roll = interest_roll(c, npc, ch)
        # o dado deste turno sai na op mesmo se a leitura fica (o 💞 o mostra: o interesse não desce)
        if roll and ((ch.get("profile") or {}).get("pc_interest") != roll["reading"] or roll.get("rolled_in") == turn.get("turn")):
            ops.append({"by": "rules", "op": "set", "file": rel, "path": "profile.pc_interest", "value": roll["reading"],
                        "reason": f"dado do interesse pelo PC ({roll['id']}; rules/social.json#npc_interest)"})


def interest_lines(c: Campaign, turn: dict) -> list[str]:
    """O 💞 do turno: o dado do interesse de cada NPC que o turno grava, com o que a leitura pede."""
    from .dice import read_log
    from .oracle import obsession_roll

    rule = c.universe.rules("social").get("npc_interest") or {}
    log = {r.get("npc"): r for r in read_log(c.root).values() if r.get("kind") == "interest"}
    out = []
    for o in turn.get("state_changes") or []:
        npc = str(o.get("file") or "").rsplit("/", 1)[-1].removesuffix(".json")
        r = log.get(npc) if str(o.get("file")).startswith("entities/characters/") and (
            o.get("op") == "create" or o.get("path") == "profile.pc_interest") else None
        if r:
            frac = f", fração {r['exceptional_fraction']}" if r.get("exceptional_fraction") else ""
            again = (f"a atitude subiu, rola de novo (era {r['before']}); " if r.get("by") == "atitude" else
                     f"o vínculo subiu a {r['bond']}, rola de novo (era {r['before']}); ") if r.get("before") else ""
            kept = f" (o dado deu {r['rolled']}; o interesse não desce)" if r.get("rolled", r["reading"]) != r["reading"] else ""
            obs = f"; {rule['obsession']['line']}" if r["reading"] == "quer" and obsession_roll(c, r) and rule.get("obsession") else ""
            why = (f"; o porquê: {r['draw']}{' (' + r['draw_expr'] + ')' if r.get('draw_expr') else ''}, o traço dele que a acende, "
                   f"pela personalidade dela, no trajectory.procura; pode ancorar o profile.fetish" if r.get("draw") else "")
            out.append(f"💞 {npc}: interesse pelo PC ({again}CAR {r['car']}, {r['likelihood']} {r['chance']}%{frac}), d100 {r['total']} → "
                       f"{r['answer']} → {r['reading']}{kept}: {(rule.get('meaning') or {}).get(r['reading'], '')}{obs}{why}"
                       + ("; na ficha antiga, é o que já existia e não se mostrou: revela-se daqui em diante, sem retcon"
                          if o.get("op") != "create" and not r.get("before") else ""))
    return out + sheet_roll_lines(c, turn)


def sheet_roll_lines(c: Campaign, turn: dict) -> list[str]:
    """Os dois dados da ficha nova (rules/social.json#npc_sheet): as marcas do corpo e o degrau em que ela começa."""
    from .dice import read_log

    logs = {(r.get("kind"), r.get("npc")): r for r in read_log(c.root).values() if r.get("kind") in ("body_scale", "ladder", "skin_mark")}
    out = []
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        if not rel.startswith("entities/characters/") or not (o.get("op") == "create" or o.get("path") in ("stub", "profile.with_pc.degrau")):
            continue
        npc = rel.rsplit("/", 1)[-1].removesuffix(".json")
        if r := logs.get(("body_scale", npc)):
            marks = " · ".join(f"{k} {v.replace('_', ' ')}" for k, v in r["marks"].items())
            out.append(f"💗 {npc}: o corpo pelo povo dela, {marks} (d100 {', '.join(f'{k} {v}' for k, v in r['rolls'].items())}): o "
                       f"retrato (build, chest, body) segue a marca; a que o Mestre já escreveu fica")
        if r := logs.get(("ladder", npc)):
            out.append(f"💞 {npc}: começa em {r['step'].replace('_', ' ')} pelo PC (o gosto dela pega {r['bate']} traço(s) dele, CAR "
                       f"{r['car']} na faixa {r['band']}; d100 {r['total']}, cortes {r['cuts']}): só sobe, com o porquê em with_pc.subiu")
        if r := logs.get(("skin_mark", npc)):
            out.append(f"🔸 {npc}: marca de pele à vista: " + (f"{r['mark']} (d100 {r['total']} ≤ {r['share']}): com tamanho, cor com "
                       f"nome e ponto" if r["mark"] else f"nenhuma (d100 {r['total']} > {r['share']}): as marcas dela vêm de "
                       f"outra família (gesto, voz, cabelo, adorno, roupa, cicatriz com motivo)"))
    return out


def desire_lines(c: Campaign, turn: dict) -> list[str]:
    """O 💗 do turn add: o dado que o engine rolou para cada NPC nova do turno, com o que a faixa quer dizer."""
    from .dice import read_log
    from .memory import never_words
    from .oracle import pc_desire

    rules = c.universe.rules("social").get("pc_desire") or {}
    log = {r.get("npc"): r for r in read_log(c.root).values() if r.get("kind") == "desire"}
    out = []
    for o in turn.get("state_changes") or []:
        npc = str(o.get("file") or "").rsplit("/", 1)[-1].removesuffix(".json")
        r = log.get(npc) if (o.get("op") == "create" or o.get("path") == "profile.desire_match") \
                and str(o.get("file")).startswith("entities/characters/") else None
        if r:
            out.append(f"💗 {npc}: o corpo do gosto do PC, d100 {r['total']} contra {r['chance']}% ({r['likelihood']}) → {r['answer']}: "
                       f"{rules['bands'].get(r['answer'], '')}" + (f". {rules['line']}{never_words(pc_desire(c) or {})}"
                                                                   if r["answer"].startswith("SIM") else ""))
    return out


def _op(c: Campaign, turn: dict, a) -> tuple:
    rel = _file_of(a.target)
    op = {"by": a.by, "op": a.kind, "file": rel}
    rest = list(a.rest)
    if a.kind == "create":
        if len(rest) + bool(a.src) != 1:
            raise EngineError("BAD_PIECE", "create <alvo> <documento JSON> (ou --from arquivo.json)")
        op["value"] = _value(rest[0] if rest else None, a.src)
        if rel.startswith("entities/characters/"):
            _race_of(c, turn, rel, op["value"])  # antes do PV e do 💗: o dado do desejo lê a raça
            _derive_hp(c, op["value"])
            _desire_match(c, rel, op["value"])
            _interest_new(c, rel, op["value"])
            _temperament_new(c, rel, op["value"])
            _sheet_new(c, rel, op["value"])
    else:
        if not rest:
            raise EngineError("BAD_PIECE", f"{a.kind} <alvo> <caminho> <valor>: falta o caminho")
        op["path"] = rest.pop(0)
        if a.kind == "remove":
            if rest:
                raise EngineError("BAD_PIECE", "remove <alvo> <caminho> [--match JSON]: sem valor")
            if a.match:
                op["match"] = _obj(a.match, "--match")
        elif len(rest) + bool(a.src) != 1:
            raise EngineError("BAD_PIECE", f"{a.kind} <alvo> <caminho> <valor>: um valor só (texto com espaço vai entre aspas; "
                                           f"valor com aspas dentro, como JSON com apóstrofo: --from <arquivo>)")
        else:
            op["value"] = _value(rest[0] if rest else None, a.src)
    if a.reason:
        op["reason"] = a.reason
    turn.setdefault("state_changes", []).append(op)
    return "state_changes", len(turn["state_changes"]) - 1, rel


def _event(c: Campaign, turn: dict, a) -> tuple:
    ev = {"type": a.type, "summary": a.summary, "witnesses": _ids(a.witnesses)}  # ator e local sem valor: _late_defaults
    if a.actors is not None:
        ev["actors"] = _ids(a.actors)
    if a.location:
        ev["location"] = a.location
    extra = _obj(a.extra, "--extra") if a.extra else {}
    if not isinstance(extra, dict):
        raise EngineError("BAD_PIECE", "--extra: objeto JSON (ex.: {\"feat\": true, \"feat_rank\": \"B\"})")
    if a.public is True:
        ev["public_summary"] = a.summary
    elif a.public:
        if a.public.strip().lower() in ("true", "false", "sim", "não", "nao"):
            raise EngineError("BAD_PIECE", f"--public é o resumo público em texto (o que os de fora viram), não '{a.public}'")
        ev["public_summary"] = a.public
    if a.offscreen:
        ev["offscreen"] = True
    if a.fulfills:
        ev["fulfills"] = a.fulfills
    in_extra = extra.pop("importance", None)
    importance = a.importance if a.importance is not None else in_extra
    if not isinstance(importance, int) or not 1 <= importance <= 10:
        # sem ela tudo caía no 3 e a crônica (6+) parava (decisão do autor, 2026-10-31)
        raise EngineError("EVENT_IMPORTANCE", f"event sem --importance 1–10 ({importance!r}): 1–3 cor local · 4–6 relevante "
                                              f"para um fio · 7–8 define arcos · 9–10 muda a campanha; 6+ entra na crônica "
                                              f"(gm/memory.md)")
    ev["importance"] = importance
    ev.update(extra)
    turn.setdefault("events", []).append(ev)
    return "events", len(turn["events"]) - 1, None


def _label_ref(turn: dict, ref: str) -> str:
    """'@<rótulo>' do know --label vira '@k<n>' (o @k<n> conta todos os know do
    turno, e o índice errado derrubava o lote)."""
    if not ref.startswith("@") or re.fullmatch(r"@[kf]?\d+", ref):
        return ref
    hit = next((i for i, k in enumerate(turn.get("knowledge_changes") or []) if k.get("label") == ref[1:]), None)
    if hit is None:
        raise EngineError("BAD_PIECE", f"{ref}: nenhum know --label {ref[1:]} neste turno (o know vem antes da decisão)")
    return f"@k{hit}"


def _npc(c: Campaign, turn: dict, a) -> tuple:
    d = {"npc": a.npc, "decision": a.decision, "uses_knowledge": [_label_ref(turn, x) for x in _ids(a.uses)]}  # perceived sem valor: _late_defaults
    if a.perceived is not None:
        d["perceived"] = _ids(a.perceived)
    if a.initiative:
        d["initiative"] = True
    if a.motive:
        d["motive"] = _ids(a.motive)
    if a.keeps:
        d["keeps"] = a.keeps
    if a.stance:
        d["stance"] = a.stance
    if a.consent:
        d["consent"] = True
    if a.checked:
        d["checked"] = True
    if a.fulfills:
        d["fulfills"] = a.fulfills
    if a.agent_state:
        d["agent_state"] = _obj(a.agent_state, "--agent-state")
    if a.refused:
        d["refused"] = [dict(zip(("basis", "what"), (p.strip() for p in r.split("|", 1)))) for r in a.refused]
    turn.setdefault("npc_decisions", []).append(d)
    return "npc_decisions", len(turn["npc_decisions"]) - 1, None


def _know(c: Campaign, turn: dict, a) -> tuple:
    item = {"belief": a.belief, "about": _ids(a.about), "source": a.source, "confidence": a.confidence}
    for key, value in (("via", a.via), ("fact", a.fact), ("event", a.event), ("limit", a.limit), ("secret", a.secret or None),
                       ("accurate", False if a.inaccurate else None), ("reach", {"roll": a.reach} if a.reach else None)):
        if value is not None:
            item[key] = value
    kc = {"holder": a.holder, "item": item}
    if a.label:
        if re.fullmatch(r"[kf]?\d+", a.label) or any(k.get("label") == a.label for k in turn.get("knowledge_changes") or []):
            raise EngineError("BAD_PIECE", f"know --label {a.label}: rótulo único no turno e que não seja número (@k3 já é índice)")
        kc["label"] = a.label
    if a.group:
        kc["group"] = {k: v for k, v in (("who", a.group), ("size", a.size), ("where", a.where)) if v is not None}
    turn.setdefault("knowledge_changes", []).append(kc)
    return "knowledge_changes", len(turn["knowledge_changes"]) - 1, None


def _fact(c: Campaign, turn: dict, a) -> tuple:
    fact = {"statement": a.statement, "about": _ids(a.about), "tags": _ids(a.tags), "secret": a.secret}
    fact.update({k: v for k, v in (("by", a.by), ("domain", a.domain)) if v})
    turn.setdefault("facts", []).append(fact)
    return "facts", len(turn["facts"]) - 1, None


def _rumor(c: Campaign, turn: dict, a) -> tuple:
    r = {"statement": a.statement, "origin": a.origin, "about": _ids(a.about), "accurate": a.accurate}
    r.update({k: v for k, v in (("about_event", a.event), ("as", getattr(a, "as")), ("as_why", a.as_why), ("weight", a.peso)) if v})
    if a.since:  # rumor antigo: dia absoluto ou tempo atrás, -40 / -4 anos
        span = cal_mod.span_days(c.universe.calendar(), a.since)
        if span and span[0] == "+":
            raise EngineError("BAD_PIECE", f"rumor --since: o rumor já corria, então é tempo atrás (-4 anos), não '{a.since}'")
        r["started_day"] = c.today() - span[1] if span else _plain_day(c, a.since)
    turn.setdefault("rumors", []).append(r)
    return "rumors", len(turn["rumors"]) - 1, None


def _plain_day(c: Campaign, text: str) -> int:
    """Número sem sinal: até o tamanho da estação é o dia da estação corrente (o '14' do GM); acima, dia absoluto. O GM
    errava a conta do absoluto."""
    cal, n = c.universe.calendar(), int(text)
    return cal_mod.absolute_day(cal, c.clock["year"], c.clock["season"], n) if 1 <= n <= int(cal["days_per_season"]) else n


def _when(cal: dict, today: int, s: dict) -> str:
    """'hoje', 'amanhã' ou 'dia 18 da primavera', com o período do agendado."""
    labels = cal.get("season_labels", {})
    _, sea, dd = cal_mod.from_absolute(cal, int(s["day"]))
    d = int(s["day"]) - today
    day = "hoje" if d == 0 else "amanhã" if d == 1 else f"dia {dd} da {labels.get(sea, sea).lower()}"
    return day + (f", {s['at']}" if s.get("at") else "")


def _world_op(turn: dict, rel: str, path: str, value: dict) -> tuple:
    turn.setdefault("state_changes", []).append({"by": "world", "op": "append", "file": rel, "path": path, "value": value})
    return "state_changes", len(turn["state_changes"]) - 1, rel


def _schedule(c: Campaign, turn: dict, a) -> tuple:
    """Agendado com id do engine (o GM inventava o SCH): dia absoluto ou tempo
    adiante (+3, +2 estações)."""
    span = cal_mod.span_days(c.universe.calendar(), a.day)
    if span and span[0] == "-":
        raise EngineError("BAD_PIECE", f"schedule: dia absoluto ou tempo adiante, +3 / +2 estações (não '{a.day}')")
    periods = c.universe.calendar().get("day_periods", {})
    if a.at and a.at not in periods:
        raise EngineError("BAD_PIECE", f"schedule --at: um período de rules/calendar.json#day_periods ({', '.join(periods)})")
    ev = {"type": a.type or "world"}
    ev.update({k: v for k, v in (("location", a.location), ("actors", _ids(a.actors)), ("importance", a.importance)) if v})
    day = c.today() + span[1] if span else _plain_day(c, a.day)
    if day < c.today():  # no passado o agendado vencia no mesmo apply
        raise EngineError("BAD_PIECE", f"schedule {a.day}: {_when(c.universe.calendar(), c.today(), {'day': day})} já passou; "
                                       f"hoje é o dia {c.clock['day']} (+N = N dias adiante, '+1 estação')")
    s = {"id": _next_sch(c, turn), "day": day, "description": a.description, "status": "pending", "event": ev}
    if c.meta.get("player_character") in (ev.get("actors") or []):
        if a.waits_pc is None:
            raise EngineError("BAD_PIECE", f"schedule: o PC está em --actors; diga se o agendado espera por ele: --waits-pc sim "
                                           f"(é cena com ele: longe, fica due; o dia virando sem a cena, não aconteceu) ou "
                                           f"--waits-pc nao (o mundo faz sem ele: anúncio, fechamento, prazo; sai fora de cena e "
                                           f"o PC fica fora dos atores do evento)")
        s["waits_pc"] = a.waits_pc == "sim"
    elif a.waits_pc:
        raise EngineError("BAD_PIECE", "schedule --waits-pc: só com o PC em --actors")
    if a.at:
        s["at"] = a.at
    if a.agenda:  # o PC sabe: entra no 📅 do cabeçalho (o agendado do mundo fica com o GM)
        s["agenda"] = True
    if a.contest:
        problem = contest_issue(c, a.contest, ev.get("actors"))
        if problem:
            raise EngineError("BAD_PIECE", f"schedule --contest: {problem}")
        s["contest"] = a.contest
    if a.stake:
        if not a.contest:
            raise EngineError("BAD_PIECE", "schedule --stake: só com --contest (a disputa que espera o PC)")
        s["stake"] = a.stake
    return _world_op(turn, "agent_state/world.json", "scheduled", s)


def _next_sch(c: Campaign, turn: dict) -> str:
    taken = re.findall(r"SCH(\d+)", json.dumps(c.load("agent_state/world.json", {}).get("scheduled", [])) + json.dumps(turn.get("state_changes", [])))
    return f"SCH{max(map(int, taken), default=0) + 1:04d}"


def _order_due(c: Campaign, minutes: int) -> tuple[int, str | None]:
    """O dia e o período em que a entrega vence: o primeiro período que começa na hora da entrega ou depois; sem
    nenhum no dia, a virada do dia seguinte (o agendado sem at vence na virada)."""
    cal = c.universe.calendar()
    per_day = int(cal["minutes_per_day"])
    day, minute = divmod(c.today() * per_day + int(c.clock.get("minute", 0)) + minutes, per_day)
    if not minute:
        return day, None
    starts = sorted((int(v[0]) * 60, k) for k, v in cal.get("day_periods", {}).items() if int(v[0]) * 60 >= minute)
    return (day, starts[0][1]) if starts else (day + 1, None)


def _order(c: Campaign, turn: dict, a) -> tuple:
    """Ordem delegada (autor, 29/11): no mesmo pedaço debita pela tabela, agenda a entrega no prazo da faixa de custo e
    grava o contrato como fato (rules/economy.json#orders); a entrega chega no fluxo (world._fire_scheduled), sem cena."""
    from . import rules as R, sm_rules
    from .world import order_item_op

    orders = c.universe.rules("economy").get("orders") or {}
    haste = (orders.get("haste") or {}).get(a.pressa)
    if haste is None:
        raise EngineError("BAD_PIECE", f"ordem --pressa {a.pressa}: fora da tabela do universo "
                                       f"(rules/economy.json#orders.haste: {', '.join(orders.get('haste') or {}) or 'nenhuma'})")
    if a.qty < 1:
        raise EngineError("BAD_PIECE", "ordem --qty: 1 ou mais")
    pc = c.meta.get("player_character")
    payer, to = a.payer or pc, a.to or a.payer or pc
    for who in (payer, to):
        if c.character(who) is None:
            raise EngineError("BAD_PIECE", f"ordem: {who} sem ficha")
    place = a.location or c.load("scene.json", {}).get("location") or (c.character(to) or {}).get("location")
    # o lugar de entrega criado no mesmo turno sobe pelo parent dele (DEV-20261224-SL-98, klein T000268: a sede nova não
    # achava o praticado de Gangnam e a ordem cobrou a tabela)
    made = {o["file"]: o["value"] for o in turn.get("state_changes") or [] if o.get("op") == "create" and isinstance(o.get("value"), dict)}
    chain, cur = [], place
    while cur and cur not in chain and (loc := c.location(cur) or made.get(f"world/locations/{cur}.json")) is not None:
        chain, cur = chain + [cur], loc.get("parent")
    place = next((x for x in chain if c.location(x)), place)  # a feira é a do primeiro lugar já gravado
    # o praticado que o mesmo lote grava vale (DEV-20261211-SL-73, klein T000209: o append e a ordem no mesmo turn add)
    known = sm_rules.practiced_prices(c, a.item) + [o["value"] for o in turn.get("state_changes") or [] if o.get("op") == "append"
                                                    and o.get("file") == "world/prices.json" and o.get("path") == "practiced"
                                                    and isinstance(o.get("value"), dict) and o["value"].get("item") == a.item]
    practiced = next((p for lid in chain for p in reversed(known) if p.get("region") == lid), None)
    if practiced:
        unit, basis = int(practiced["price_copper"]), f"praticado em {practiced['region']}"
    else:
        try:
            kinds, conds = sm_rules.market(c, place) if place else ([], [])
            unit, basis = R.price(c.universe, a.item, kinds, conds), "rules/economy.json"
        except EngineError as exc:
            if exc.code != "UNKNOWN_ITEM":
                raise
            raise EngineError("BAD_PIECE", f"ordem {a.item}: sem preço de tabela nem praticado em {place}; ancore pelo "
                                           f"`engine price` e registre em world/prices.json antes (SM §24)") from None
    total = round(unit * a.qty * float(haste.get("price_factor", 1)))
    order = {"item": a.item, "name": a.description, "qty": a.qty, "to": to, "unit_copper": unit, "paid_copper": total, "pressa": a.pressa}
    turn.setdefault("state_changes", []).append(
        {"by": "gm", "op": "inc", "file": c.character_path(payer), "path": "money.copper", "value": -total,
         "reason": f"ordem: {a.qty}× {a.description} ({a.item}, {unit} {c.universe.money_label}, {basis}; pressa {a.pressa})"})
    if haste.get("instant"):  # só o universo que liga o nível (inerte no MT): chega no próprio turno
        turn["state_changes"].append(order_item_op(c, order))
        when = "no ato"
    else:
        lead = next((t for t in orders.get("lead_by_price") or [] if t.get("max_copper") is None or unit * a.qty <= t["max_copper"]), {})
        minutes = (int(lead.get("days", 0)) * int(c.universe.calendar()["minutes_per_day"]) + int(lead.get("hours", 0)) * 60)
        day, at = _order_due(c, minutes // int(haste.get("lead_divisor", 1)))
        s = {"id": _next_sch(c, turn), "day": day, "description": a.description, "status": "pending", "agenda": True,
             "order": order, "event": {"type": "world", **({"location": place} if place else {}), "importance": 3}}
        if at:
            s["at"] = at
        _world_op(turn, "agent_state/world.json", "scheduled", s)
        when = f"{_when(c.universe.calendar(), c.today(), s)} ({s['id']})"
    turn.setdefault("facts", []).append({"statement": f"Ordem: {a.qty}× {a.description} para {to}, {total} {c.universe.money_label} pagos por {payer}; "
                                                      f"entrega {when}", "about": sorted({payer, to}), "tags": ["ordem"], "secret": False})
    return "facts", len(turn["facts"]) - 1, None


def _route(c: Campaign, a: str, b: str) -> dict | None:
    """A rota gravada nos dois locais (routes) ou na tabela do universo (rules/travel.json#routes), nos dois sentidos."""
    for x, y in ((a, b), (b, a)):
        hit = next((r for r in (c.location(x) or {}).get("routes") or [] if r.get("to") == y), None)
        if hit:
            return hit
    from .rules import travel_routes

    table = travel_routes(c.universe)
    # rota sem dias (o Naruto dá km) não é rota do engine: o travel pede --days, e a distância em km fica para o Mestre
    return next((r for r in table if {r.get("from"), r.get("to")} == {a, b} and r.get("days") is not None), None)


def training_ops(c: Campaign, spec: str, days: int, per_day: int | None = None) -> list[dict]:
    """Treino fora de cena nos dias que passam (decisão do autor, 2026-10-25
    treinavam na estrada e o relógio só somava hora de cena): 'quem:arte,…' ganha horas/dia × dias inteiros em
    training.<arte>.hours, que viram semana do relógio (TRAINING_WEEK_DUE). Teto em progression.json#training_clock."""
    cap = int(c.universe.rules("progression")["training_clock"]["offscreen_hours_per_day"])
    hours = cap if per_day is None else int(per_day)
    if not 0 < hours <= cap:
        raise EngineError("BAD_PIECE", f"--hours-per-day: de 1 a {cap} (rules/progression.json#training_clock.offscreen_hours_per_day)")
    if days < 1:
        raise EngineError("BAD_PIECE", "--training: conta os dias inteiros que passam, e este passo não vira um dia")
    known = {"espada"} | {d for g in c.universe.rules("magic")["disciplines"].values() if isinstance(g, list) for d in g}
    ops = []
    for item in _ids(spec):
        who, _, art = item.partition(":")
        ch = c.character(who)
        if ch is None or art not in known:
            raise EngineError("BAD_PIECE", f"--training quem:arte (ficha e espada ou disciplina de rules/magic.json), não '{item}'")
        has = isinstance(((ch.get("training") or {}).get(art) or {}).get("hours"), (int, float))
        ops.append({"by": "rules", "op": "inc" if has else "set", "file": c.character_path(who), "path": f"training.{art}.hours",
                    "value": hours * days, "reason": f"treino:{art} fora de cena ({days} dia(s) × {hours} h)"})
    return ops


def _travel(c: Campaign, turn: dict, a) -> tuple:
    """O grupo do PC viaja (decisão do autor, 2026-10-24
    7 fichas movidas à mão e um oráculo para a distância, que não ficava gravada). Move o grupo, avança o relógio pelos dias
    da rota no ritmo do PC (rules/travel.json#pc_travel_dial) e grava a rota nova; a cena é montagem (travel.json#conduct)."""
    pc = c.meta["player_character"]
    origin = (c.character(pc) or {}).get("location")
    # o destino ou a ficha criados num pedaço anterior do mesmo lote valem (T000115 da dante: op create + travel, BAD_PIECE)
    made = {o["file"]: o.get("value") for o in turn.get("state_changes") or [] if o.get("op") == "create"}
    dest = c.location(a.to) or made.get(f"world/locations/{a.to}.json")
    if dest is None or a.to == origin:
        raise EngineError("BAD_PIECE", f"travel: destino registrado e diferente de onde o PC está ({origin}), não '{a.to}'")
    party = list(dict.fromkeys([pc, *_ids(a.party)]))
    missing = [x for x in party if c.character(x) is None and c.character_path(x) not in made]
    if missing:
        raise EngineError("BAD_PIECE", f"travel --party: sem ficha: {', '.join(missing)}")
    route = _route(c, origin, a.to)
    if a.days is None and route is None:
        raise EngineError("BAD_PIECE", f"travel: sem rota gravada de {origin} a {a.to}; --days N no ritmo do mundo (a distância "
                                       f"fica gravada para a próxima vez)")
    days = float(a.days if a.days is not None else route["days"])
    # quem anda com coluna, caravana ou exército vai no passo dela (T000123: a coluna do visconde, 4 dias com travel 'reduzido')
    dial = 1.0 if a.world_pace else (c.universe.rules("travel").get("pc_travel_dial") or {}).get(
        (c.meta.get("config") or {}).get("travel") or "canonico", 1.0)
    pc_days, why = days * float(dial), None
    ps = c.universe.rules("travel").get("pc_speed")
    if ps and "from_multiplier" in ps and not a.world_pace:  # sem os números, o pc_speed é texto para o Mestre (o Naruto)  # DEV-20261115-04: o Don (50×) corria 2.700 km em 2 h e o dial dava 4,5 dias
        from .rules import speed_mult
        finite = [m for m in c.universe.rules("attributes")["speed_by_band"]["multipliers"] if m is not None]
        mult = min((speed_mult(c.universe, c.character(x) or made.get(c.character_path(x)) or {})[0] or max(finite)) for x in party)
        if mult >= ps["from_multiplier"]:
            hours = days * ps["km_per_world_day"] / (c.universe.rules("attributes")["speed_by_band"]["base_run_m_s"] * mult * 3.6)
            run = hours / 24 if hours <= ps["moving_hours_per_day"] else hours / ps["moving_hours_per_day"]
            if run < pc_days:
                pc_days, why = run, f"travel: {days:g} dia(s) do mundo em {hours:.1f} h de corrida a {mult:g}× (rules/travel.json#pc_speed)"
    for x in party:
        turn.setdefault("state_changes", []).append({"by": "world", "op": "set", "file": c.character_path(x), "path": "location", "value": a.to,
                                                     **({"reason": why} if why and x == pc else {})})
    home = next((x for x in (origin, a.to) if c.exists(f"world/locations/{x}.json")), None)
    leg = {"days": int(days) if days.is_integer() else days, **({"mode": a.mode} if a.mode else {})}
    if route is None and home:  # shortcut: entre dois locais só do cânone a rota não se grava; o --days volta a ser pedido
        turn["state_changes"].append({"by": "world", "op": "set", "file": f"world/locations/{home}.json", "path": "routes",
                                      "value": list(c.location(home).get("routes") or []) + [{"to": a.to if home == origin else origin, **leg}]})
    elif route is None and isinstance(made.get(f"world/locations/{a.to}.json"), dict):  # origem só do cânone: a rota vai no local novo
        dest["routes"] = list(dest.get("routes") or []) + [{"to": origin, **leg}]
    tm = turn.setdefault("time", {})
    # --hours: a hora da chegada (saiu ao meio-dia, chega ao fim da tarde), fora do dial; o set time.advance_minutes trocaria os dias
    tm["advance_minutes"] = int(tm.get("advance_minutes") or 0) + round(pc_days * int(c.universe.calendar()["minutes_per_day"]))         + round(float(a.hours or 0) * 60)
    if a.training:
        turn["state_changes"] += training_ops(c, a.training, int(pc_days), a.hours_per_day)
    scene = turn.setdefault("scene", {})
    scene.setdefault("location", a.to)
    scene.setdefault("present", party)
    return "state_changes", len(turn["state_changes"]) - 1, None


def _thread(c: Campaign, turn: dict, a) -> tuple:
    t = {"id": a.id, "title": a.title, "nature": a.nature, "status": "active", "hook": a.hook, "related": _ids(a.related)}
    if a.clock:
        t["clock"] = {"segments": a.clock, "filled": 0}
        if a.cadence:
            t["clock"].update(cadence_days=a.cadence, next_tick_day=c.today() + a.cadence)
    if a.on_complete:
        t["on_complete"] = a.on_complete
    if a.against_pc:
        t["against_pc"] = True if a.against_pc is True else _ids(a.against_pc)
    return _world_op(turn, "threads.json", "threads", t)


def _menu(c: Campaign, turn: dict, a) -> tuple:
    from .narration import free_line, menu_size

    lo, hi = menu_size(c)
    if not lo <= len(a.options) <= hi:  # vaga não se enche (policies/narration.md §6.4; recado nº 30)
        raise EngineError("MENU_SIZE", f"menu com {len(a.options)} opções: a faixa é de {lo} a {hi} + a livre, que leva o "
                                       f"número seguinte (rules/narration.json#menu_size)")
    turn["menu"] = {"options": a.options, "free": free_line(len(a.options), a.free)}
    if a.edge is not None:
        turn["menu"]["edge"] = a.edge
    if a.edge_skip:
        turn["menu"]["edge_skip"] = a.edge_skip
    if a.day is not None:
        turn["menu"]["day"] = a.day
    if a.day_skip:
        turn["menu"]["day_skip"] = a.day_skip
    for n, effect in a.keep or []:
        if not n.isdigit() or not 1 <= int(n) <= len(a.options) or len(effect.split()) < 3:
            raise EngineError("MENU_REPEAT", f"menu --keep <n> \"<o que muda>\": n de 1 a {len(a.options)}, e o efeito em 3 palavras ou mais")
        if effect not in a.options[int(n) - 1]:  # o jogador lê o que a opção muda
            a.options[int(n) - 1] += f" ({effect})"
        turn["menu"].setdefault("keep", []).append(int(n))
    return "menu", None, None


def _at(turn: dict, field: str):
    """O que o turno tem no caminho, ou None."""
    node = turn
    try:
        for step in parse_path(field):
            node = _step(node, step, False, field)
    except EngineError:
        return None
    return node


def _set(c: Campaign, turn: dict, a) -> tuple:
    head = re.split(r"[.\[]", a.field, maxsplit=1)[0]
    if head == "location":  # o turno não tem lugar: o campo ficava gravado sem mover ninguém
        raise EngineError("BAD_PIECE", "o turno não tem lugar: a ficha anda com op set <id> location <loc> (o PC e o grupo que "
                                       "viajam: travel <loc>); o lugar da cena é set scene.location")
    if head in ENGINE_FIELDS:
        raise EngineError("BAD_PIECE", f"'{head}' é do engine: rolagem vem de check/roll/attack --turn, feitiço de cast --turn, "
                                       f"oráculo de oracle --turn; o resto o apply preenche")
    if head not in TURN_SKELETON | TURN_OPTIONAL:
        near = next(iter(difflib.get_close_matches(head, sorted(TURN_SKELETON | TURN_OPTIONAL), n=1, cutoff=0.6)), None)
        raise EngineError("BAD_PIECE", f"'{head}' não é campo do turno" + (f" (é '{near}'?)" if near else "")
                                       + "; a ficha muda por op set <id> <caminho> <valor>")
    if (a.value is None) == (a.src is None):
        raise EngineError("BAD_PIECE", "set <campo> <valor> (ou --from arquivo)")
    key = re.fullmatch(r"(\w+)\[\d+\]\.(item\.)?(\w+)", a.field)  # achado dante_silbern T000215: 'public' gravado solto no evento
    if key and key.group(1) in PIECE_KEYS and (key.group(2) is None or key.group(1) == "knowledge_changes"):
        keys = KNOWLEDGE_ITEM_KEYS if key.group(2) else PIECE_KEYS[key.group(1)]
        if key.group(3) not in keys:
            near = near_key("item" if key.group(2) else key.group(1), key.group(3), keys)
            raise EngineError("BAD_PIECE", f"{key.group(1)}: chave '{key.group(3)}' fora do formato"
                                           + (f" (é '{near}'?)" if near else "") + f"; vale: {', '.join(keys)}")
    value = _value(a.value, a.src)
    is_list = a.field in LIST_FIELDS or isinstance(_at(turn, a.field), list)
    if isinstance(value, dict) and is_list and not a.append:  # achado dante_silbern T000201: o objeto no lugar da lista caía no apply
        raise EngineError("BAD_PIECE", f"'{a.field}' é lista: um item entra com set {a.field} '{{…}}' --append; a lista inteira, '[{{…}}, …]'")
    if isinstance(value, str) and not a.src and not a.append and is_list:
        value = _ids(value)  # campo que já é lista (events[3].witnesses) leva ids; achado dante_silbern T000043
    new, _, _ = apply_op(turn, {"op": "append" if a.append else "set", "path": a.field, "value": value})
    turn.clear()
    turn.update(new)
    return a.field, None, None


REF_PREFIX = {"events": "", "facts": "f", "knowledge_changes": "k"}  # @n, @f<n>, @k<n> dentro do turno


def _drop(c: Campaign, turn: dict, a) -> tuple:
    """Tira o pedaço n de uma lista do turno; o montador só acrescentava e o GM corrigia o JSON à mão.
    Quem cita o pedaço tirado recusa; quem cita um seguinte é renumerado."""
    if a.item in turn and a.item not in ENGINE_FIELDS | TURN_SKELETON:  # o campo opcional, ou o que o set antigo criou
        turn.pop(a.item)
        return "drop", None, None
    m = re.fullmatch(r"(\w+)\[(\d+)\]((?:\.\w+)*)", a.item)
    field, i = (m.group(1), int(m.group(2))) if m else (None, 0)
    items = turn.get(field) if field and field not in ENGINE_FIELDS else None
    if not isinstance(items, list) or i >= len(items):
        raise EngineError("BAD_PIECE", f"drop <campo>[n]: um pedaço que está no turno (events[2], rumors[0]…), não '{a.item}'")
    if m.group(3):  # a chave de um pedaço (achado dante_silbern T000215: o 'public' solto no evento não tinha como sair)
        *steps, key = m.group(3)[1:].split(".")
        node = items[i]
        for s in steps:
            node = node.get(s) if isinstance(node, dict) else None
        if not isinstance(node, dict) or key not in node:
            raise EngineError("BAD_PIECE", f"drop {a.item}: o pedaço não tem essa chave")
        node.pop(key)
        return "drop", None, None
    items.pop(i)
    pre = REF_PREFIX.get(field)
    if pre is None:
        return field, i, None
    ref = re.compile(rf"@{pre}(\d+)")
    cited = []

    def shift(node):
        if isinstance(node, dict):
            return {k: shift(v) for k, v in node.items()}
        if isinstance(node, list):
            return [shift(v) for v in node]
        hit = ref.fullmatch(node) if isinstance(node, str) else None
        if not hit or int(hit.group(1)) < i:
            return node
        if int(hit.group(1)) == i:
            cited.append(node)
        return f"@{pre}{int(hit.group(1)) - 1}"
    new = shift(turn)
    if cited:
        raise EngineError("BAD_PIECE", f"drop {a.item}: outro pedaço cita {cited[0]}; troque a citação com set antes")
    turn.clear()
    turn.update(new)
    return field, i, None


def _why(c: Campaign, turn: dict, a) -> tuple:
    """A fonte de uma rolagem já feita sem --why (achado dante T000185: o dano do cast rolado com roll sem --why não tinha
    conserto, e rolar de novo é escolher o resultado). Só preenche: o dado, a fórmula e quem rolou ficam; a rolagem com
    fonte não se reescreve, e a escrita depois do dado fica marcada (why_late)."""
    roll = next((r for r in turn.get("rolls") or [] if r.get("id") == a.roll), None)
    if roll is None:
        raise EngineError("BAD_PIECE", f"why {a.roll}: rolagem que não está neste turno (ids: "
                                       f"{', '.join(r.get('id') for r in turn.get('rolls') or [] if r.get('id')) or 'nenhum'})")
    if roll.get("why") or roll.get("dc") is not None or roll.get("initiative"):
        raise EngineError("BAD_PIECE", f"why {a.roll}: a rolagem já tem fonte (why, CD ou iniciativa); a fonte não se reescreve")
    if not a.source.strip():
        raise EngineError("BAD_PIECE", f"why {a.roll}: a fonte é texto (cast c1: 12d8 de ranks.json#spell_damage, folga com sobra…)")
    roll.update(why=a.source.strip(), why_late=True)
    return "rolls", None, None


def _feat(c: Campaign, turn: dict, a) -> tuple:
    """O feito casual de quem age 2+ faixas acima da tarefa: o ato no tamanho da faixa dele, que a narração traz literal
    e com a faixa da distância, a do 📐 (decisão do autor de 2026-11-29; rules/attributes.json#task_bands.narrate)."""
    roll = next((r for r in turn.get("rolls") or [] if r.get("id") == a.roll), None)
    if roll is None or not roll.get("casual"):
        raise EngineError("BAD_PIECE", f"feito {a.roll}: não é sucesso automático por faixas deste turno (ids: "
                                       f"{', '.join(r.get('id') for r in turn.get('rolls') or [] if r.get('casual')) or 'nenhum'})")
    if not a.text.strip():
        raise EngineError("BAD_PIECE", f"feito {a.roll}: o ato é texto, no tamanho de '{roll['casual']['actor_band']}'")
    roll["feat"] = a.text.strip()
    return "rolls", None, None


def _clone(c: Campaign, turn: dict, a) -> tuple:
    """A parte cortada vira cópia que dura a luta (rules/combat.json#outside_powers.clones_on_cut): a ficha do portador com
    clone_of, PV cheio e a marca, no encontro do lado dele e na cena."""
    from . import outside_powers as outside

    bearer = c.character(a.bearer)
    if bearer is None:
        raise EngineError("REF", f"clone {a.bearer}: ficha inexistente")
    if not outside.trait_with(c.universe, bearer, "clones_on_cut")[0]:
        raise EngineError("CLONE_NO_TRAIT", f"clone {a.bearer}: sem traço com mechanics.clones_on_cut")
    enc = c.load(outside.ENCOUNTER, {}) or {}
    if not enc.get("active"):
        raise EngineError("CLONE_OUTSIDE", "fora de encontro ativo o corte não faz cópia, a parte só volta "
                                           "(rules/combat.json#outside_powers.clones_on_cut)")
    cid, sheet = outside.clone_sheet(c, a.bearer, a.part)
    taken = {o.get("file") for o in turn.get("state_changes") or []}
    while f"entities/characters/{cid}.json" in taken:  # duas cópias no mesmo turno
        n = int(cid.rsplit("copia", 1)[1]) + 1
        cid = f"{a.bearer}_copia{n}"
        sheet["id"] = cid
        sheet["profile"]["name"] = re.sub(r"cópia \d+", f"cópia {n}", sheet["profile"]["name"])
    me = next((p for p in enc.get("participants") or [] if p.get("id") == a.bearer), {})
    ops = turn.setdefault("state_changes", [])
    first = len(ops)
    ops.append({"by": "world", "op": "create", "file": f"entities/characters/{cid}.json", "value": sheet, "reason": f"corte:{a.part}"})
    ops.append({"by": "world", "op": "append", "file": outside.ENCOUNTER, "path": "participants",
                "value": {"id": cid, "side": me.get("side"), "initiative": me.get("initiative"),  # nasce onde o dedo caiu
                          "engaged": list(me.get("engaged") or []), "far": list(me.get("far") or [])},
                "reason": f"corte:{a.part}"})
    for key in ("engaged", "far"):  # a zona é dos dois (rules/combat.json#engagement)
        for other in me.get(key) or []:
            ops.append({"by": "world", "op": "append", "file": outside.ENCOUNTER, "path": f"participants[id={other}].{key}", "value": cid,
                        "reason": f"corte:{a.part}"})
    ops.append({"by": "world", "op": "append", "file": outside.ENCOUNTER, "path": "order", "value": cid, "reason": f"corte:{a.part}"})
    scene = turn.setdefault("scene", {})
    present = scene.get("present") or list(c.load("scene.json", {}).get("present") or [])
    scene["present"] = present + [cid]
    return "state_changes", first, f"entities/characters/{cid}.json"


def _dissolve_clones(c: Campaign, turn: dict) -> None:
    """O lote que fecha o encontro desfaz as cópias vivas no mesmo turno (CLONE_DISSOLVED no apply sem isto)."""
    from . import outside_powers as outside

    ops = turn.get("state_changes") or []
    if not any(o.get("file") == outside.ENCOUNTER and o.get("path") == "active" and o.get("value") is False for o in ops):
        return
    scene = turn.setdefault("scene", {})
    for ch in outside.clones_of(c):
        rel = f"entities/characters/{ch['id']}.json"
        if any(o.get("file") == rel and o.get("path") == "status" for o in ops):
            continue
        ops.append({"by": "world", "op": "set", "file": rel, "path": "status", "value": "dissolved", "reason": "fim_do_encontro"})
        present = scene.get("present") or list(c.load("scene.json", {}).get("present") or [])
        scene["present"] = [p for p in present if p != ch["id"]]
        turn.setdefault("events", []).append({"type": "combat", "summary": f"{(ch.get('profile') or {}).get('name') or ch['id']} se "
                                              f"desfaz: o encontro acabou (combat.json#outside_powers.clones_on_cut)",
                                              "actors": [ch["id"], ch["clone_of"]], "importance": 3})


PIECES = {"op": _op, "event": _event, "npc": _npc, "know": _know, "fact": _fact, "rumor": _rumor, "schedule": _schedule,
          "ordem": _order, "travel": _travel, "thread": _thread, "menu": _menu, "set": _set, "drop": _drop, "why": _why, "feito": _feat, "clone": _clone}


def clock_span(c: Campaign, turn: dict) -> str:
    """O relógio do turno em hh:mm, do início ao fim, só para o Mestre: a hora que a prosa diz sai daqui (NARRATED_HOUR)."""
    from .opt_in import world_minutes

    end = cal_mod.advance(c.universe.calendar(), c.clock, world_minutes(c, int((turn.get("time") or {}).get("advance_minutes") or 0)))
    start, stop = cal_mod.hhmm(c.clock), cal_mod.hhmm(end)
    return f"relógio {start}" + (f"→{stop}" if (stop, end["absolute_day"]) != (start, c.clock["absolute_day"]) else "")


def header_line(c: Campaign, turn: dict) -> str:
    """A linha que abre todo turno narrado (decisão do autor, 2026-10-18; policies/narration.md §6 item 1): 📍 lugar · 🕰️ dia e
    período · 📅 até 4 agendados, no fim do turno (relógio + time.advance_minutes), com nomes do mundo e sem id."""
    cal = c.universe.calendar()
    from .opt_in import world_minutes

    clock = cal_mod.advance(cal, c.clock, world_minutes(c, int((turn.get("time") or {}).get("advance_minutes") or 0)))
    loc = (turn.get("scene") or {}).get("location") or c.load("scene.json", {}).get("location")
    with batch_locations(c, turn):  # o local que o próprio lote cria (achado dante T000140: `📍 ?`)
        place = ((c.location(loc) if loc else None) or {}).get("name") or "?"
    period = cal_mod.period_of(cal, clock)
    labels = cal.get("season_labels", {})
    season = labels.get(clock["season"], clock["season"]).lower()
    today = int(clock["absolute_day"])
    world = c.load("agent_state/world.json", {})
    for op in turn.get("state_changes") or []:  # o agendado do lote entra no 🧭 (j3 T000018: SCH0009 e o agenda do SCH0002 sumiram)
        if op.get("file") == "agent_state/world.json" and str(op.get("path") or "").startswith("scheduled"):
            try:
                world = apply_op(world, op)[0]
            except (EngineError, ValueError, TypeError, KeyError, StopIteration):
                pass  # op que não se aplica: o dry run do lote já a recusa
    agenda = sorted((s for s in world.get("scheduled", []) or []
                     if s.get("agenda") and s.get("status") in ("pending", "due") and int(s.get("day", -1)) >= today), key=lambda s: int(s["day"]))[:4]
    line = f"📍 {place} · 🕰️ Dia {clock['day']} da {season} de K{clock['year']}, {period}"
    return line + (" · 📅 " + " · ".join(f"{'📦 ' if s.get('order') else ''}{s.get('description')} ({_when(cal, today, s)})" for s in agenda) if agenda else "")


def agenda_drift(narrative: str, head: str) -> str | None:
    """O 📅 narrado à mão contra o do estado (j3 T09–T12: a eleição das chaves e a revisão do pedágio no texto, sem agendado
    com agenda; no T13 o 📅 saiu do engine e os dois sumiram). Conta os itens, não o texto: a klein parafraseia todo 📅
    ("dia 18 de manhã: revista…"), e comparar palavras daria 287 alarmes falsos em 119 turnos."""
    said = re.search(r"📅([^\n]*)", narrative)
    if not said:
        return None
    # o 'relógio hh:mm→hh:mm' do 🧭 é do Mestre e não é compromisso (DEV-20261211-SL-72: o 📅 copiado inteiro dava 3 contra 2)
    count = lambda s: len([x for x in s.split(" · ") if x.strip(" *`_") and not x.strip(" *`_").startswith("relógio ")])  # noqa: E731
    n, m = count(said.group(1)), count(head.split("📅", 1)[1]) if "📅" in head else 0
    if n > m and m < 4:
        return (f"o 📅 narrado tem {n} compromisso(s) e o estado tem {m}: o que o PC sabe com dia vira schedule --agenda (ou op set "
                f"agent_state/world.json scheduled[id=SCH…].agenda true); o 📅 se copia do 🧭")
    if n < m:
        return f"o 📅 narrado tem {n} compromisso(s) e o estado tem {m}: copie o 📅 do 🧭"
    return None


def _late_defaults(c: Campaign, turn: dict, origin: list[dict]) -> None:
    """O que se deriva sai no fim do lote, para a ordem dos pedaços não mudar o turno (o replay achou eventos com o
    local velho quando o `set scene.location` vinha depois): ator do turno, local da cena (fora de cena não tem
    padrão) e perceived = os eventos do turno em que o NPC está (decisão do autor, 2026-10-18)."""
    loc = (turn.get("scene") or {}).get("location") or c.load("scene.json", {}).get("location")
    actor = (turn.get("intent") or {}).get("actor")
    events = turn.get("events") or []
    for o in origin:
        if o["field"] == "events":
            ev = events[o["index"]]
            ev.setdefault("actors", [actor] if actor else [])
            if loc and not ev.get("offscreen"):
                ev.setdefault("location", loc)
        elif o["field"] == "npc_decisions":
            d = turn["npc_decisions"][o["index"]]
            d.setdefault("perceived", [f"@{i}" for i, e in enumerate(events) if d["npc"] in (e.get("actors") or []) + (e.get("witnesses") or [])])


def _dry_run(c: Campaign, rel: str, turn: dict) -> tuple[list[dict], list[dict]]:
    c.stage(rel, turn)
    try:
        return [], apply_turn(c, rel, dry_run=True).get("warnings", [])
    except ValidationFailed as exc:
        return exc.report.errors, exc.report.warnings
    except EngineError as exc:
        return [{"code": exc.code, "message": exc.message, "where": None}], []
    except (ValueError, TypeError, KeyError, AttributeError) as exc:  # pedaço com tipo errado não derruba o engine
        return [{"code": "BAD_INPUT", "message": f"{type(exc).__name__}: {exc}", "where": None}], []
    finally:
        c.discard()


def _key(e: dict) -> tuple:
    return e.get("code"), e.get("message"), e.get("where")


def _blame(err: dict, origin: list[dict]) -> dict:
    """A linha do lote que causou o erro (o índice que o pedaço ganhou, ou o arquivo da operação)."""
    m = WHERE.search(err.get("message") or "")
    spot = None if not m else (m.group(1), int(m.group(2))) if m.group(1) else ("events", int(m.group(3)))
    hit = next((o for o in origin if (o["field"], o["index"]) == spot or (o["file"] and o["file"] == err.get("where"))), None)
    return dict(err, message=f"linha {hit['line']} ({hit['text']}): {err['message']}") if hit else err


def _portrait_after_dice(c: Campaign, turn: dict, errors: list[dict]) -> list[dict]:
    """Os erros de profile.appearance das fichas que este turno cria com a raça pelo dado: o retrato depende da raça, que
    só sai do dado dentro do create, e o Mestre o escreve no lote seguinte (achado dante T000140, o placeholder trocado)."""
    from .dice import read_log

    rolled = {r.get("npc") for r in read_log(c.root).values() if r.get("kind") == "race"}
    born = {str(o.get("file")) for o in turn.get("state_changes") or [] if o.get("op") == "create"
            and str(o.get("file") or "").startswith("entities/characters/")
            and str(o.get("file")).rsplit("/", 1)[-1].removesuffix(".json") in rolled}
    return [e for e in errors if e.get("code") == "SCHEMA" and e.get("where") in born
            and "profile.appearance obrigatório" in (e.get("message") or "")]


def add_pieces(c: Campaign, lines: list) -> dict:
    """Acrescenta pedaços ao turno proposto. Cada linha é um pedaço (str no formato da CLI, ou lista de argumentos).
    O lote é validado pelo próprio apply sem gravar: erro novo recusa o lote inteiro, nada é gravado
    (decisão do autor, 2026-10-18); erro que já estava no turno sai como pendente, e o retrato da ficha que o dado
    acabou de rolar também (_portrait_after_dice)."""
    tid = next_turn_id(c)
    rel = f"turns/{tid}.json"
    before = c.load_copy(rel) if c.exists(rel) else None
    if not before or before.get("status") != "proposed":
        raise EngineError("NO_PROPOSED_TURN", f"não há turno proposto {tid}: crie com `turn new <c> --input \"…\" --type …`")
    turn = copy.deepcopy(before)
    summed = bool(before.get("narrative") or any(before.get(k) for k in TURN_RECORD if k != "memory")
                  or any((before.get("memory") or {}).values()))
    parser = piece_parser()
    origin = []
    for n, line in enumerate(lines, 1):
        if isinstance(line, str) and line.lstrip().startswith("#"):
            continue
        try:
            argv = shlex.split(line) if isinstance(line, str) else [str(x) for x in line]
        except ValueError as exc:  # aspas sem par
            raise EngineError("BAD_PIECE", f"linha {n}: {exc} (valor com aspas dentro: --from <arquivo>); nada gravado") from None
        if not argv:
            continue
        text = shlex.join(argv)
        text = text if len(text) <= 80 else text[:77] + "…"
        try:
            a = parser.parse_args(_merge_repeats(parser, argv))
        except EngineError as exc:  # a gramática do pedaço vem junto: o Mestre ia ler o turns.py atrás dela (leva 133)
            raise EngineError(exc.code, f"linha {n} ({text}): {exc.message}{_flag_hint(parser, argv, exc.message)}; nada gravado"
                                        f"{piece_usage(argv[0])}") from None
        try:
            field, index, file = PIECES[a.piece](c, turn, a)
        except EngineError as exc:
            raise EngineError(exc.code, f"linha {n} ({text}): {exc.message}{_flag_hint(parser, argv, exc.message)}; nada gravado") from None
        if a.piece == "drop" and field != "drop":  # o pedaço tirado sai da origem e os seguintes do mesmo campo descem um
            origin = [dict(o, index=o["index"] - 1) if o["field"] == field and (o["index"] or 0) > index else o
                      for o in origin if (o["field"], o["index"]) != (field, index)]
            field, index = "drop", None
        origin.append({"line": n, "text": text, "field": field, "index": index, "file": file})
    if not origin:
        raise EngineError("BAD_PIECE", "nenhum pedaço (turn add --help)")
    _entering_unread(c, before, turn, origin)
    stub_roll_ops(c, turn)  # o esboço que o lote completa rola como ficha nova, antes do interest_ops da ficha antiga
    interest_ops(c, turn)  # quem o lote põe na cena com o PC rola antes da prosa (rules/social.json#npc_interest)
    temperament_ops(c, turn)  # e o temperamento e a guarda (rules/social.json#npc_temperament)
    _dissolve_clones(c, turn)
    _late_defaults(c, turn, origin)
    errors, warnings = _dry_run(c, rel, turn)
    # shortcut: erro pendente que para o apply antes do validate final esconde o erro de estado do lote novo
    # (o apply final ainda o pega); se o JSON à mão com erro virar comum, validar o lote também sem os pendentes
    if errors:  # o turno de antes só roda de novo quando há erro: o lote limpo custa um apply sem gravar
        old = {_key(e) for e in _dry_run(c, rel, before)[0]}
        # o menu que a narração já traz pode vir no lote seguinte: fica pendente, e o apply final o cobra (MENU_UNRECORDED)
        # e a trajetória da que o dado do lote acabou de dizer que quer ou segura (rules/social.json#npc_interest)
        new = [e for e in errors if _key(e) not in old and e["code"] not in ("MENU_UNRECORDED", "MENU_DAY", "INTEREST_NO_TRAJECTORY", "TEMPERAMENT_LINE")]
        later = _portrait_after_dice(c, turn, new)
        if later and all(e in later or e["code"] == "POST_STATE_INVALID" for e in new):
            new = []  # só falta o retrato da ficha que o dado acabou de rolar: fica pendente, e o apply final ainda o cobra
        if new:
            rep = Report()
            rep.errors = [_blame(e, origin) for e in new if e["code"] != "POST_STATE_INVALID"] or new
            rep.warnings = warnings
            raise ValidationFailed(rep)
    c.write_now(rel, turn)
    # a auditoria da narração antes do selo, que depois do apply não se corrige; o OOC do turno de mesa não é cena (leva 110)
    if turn.get("narrative") and not ((turn.get("intent") or {}).get("type") or "").startswith("meta."):
        from .narration import audit_turn, with_menu

        probe = dict(turn, narrative=with_menu(turn) or turn["narrative"])
        warnings = warnings + [{"code": "NARRATION", "message": f"{ch['code']}: {ch['note']} (corrija com set narrative antes do apply)",
                                "where": rel} for ch in audit_turn(c, probe)["checks"] if not ch["ok"]]
    head = header_line(c, turn)
    drift = agenda_drift(turn.get("narrative") or "", head)
    if drift:
        warnings = warnings + [{"code": "NARRATION", "message": f"AGENDA: {drift}", "where": rel}]
    from .magic import named_signatures

    present = (turn.get("scene") or {}).get("present") or c.load("scene.json", {}).get("present", [])
    signatures = named_signatures(c, turn.get("narrative") or "", present)  # o GM confere a 🎨 antes do apply (recado nº 2 do Designer)
    events = [f"@{o['index']}" for o in origin if o["field"] == "events"]
    words = lambda s: " ".join(str(s or "").split()[:6])  # noqa: E731
    refs = [f"@{i} {e.get('type')} «{words(e.get('summary'))}»" for i, e in enumerate(turn.get("events") or [])]
    # os @k e @f contam do 0 como o @n, e o agendado diz o dia por extenso
    refs += [f"@k{i}{' @' + k['label'] if k.get('label') else ''} {k.get('holder')} «{words((k.get('item') or {}).get('belief')) or 'retira ' + str(k.get('retract'))}»"
             for i, k in enumerate(turn.get("knowledge_changes") or [])]
    refs += [f"@f{i} «{words(f.get('statement'))}»" for i, f in enumerate(turn.get("facts") or [])]
    refs += [f"{s['value']['id']} → {_when(c.universe.calendar(), c.today(), s['value']) if s['value'].get('day') is not None else s['value'].get('status')} "
             f"«{words(s['value'].get('description'))}»"
             for s in turn.get("state_changes") or [] if s.get("path") == "scheduled" and isinstance(s.get("value"), dict)]
    return {"turn": tid, "file": str(c.path(rel)), "added": len(origin), "summed": summed, "events": events, "refs": refs, "pending": errors, "warnings": warnings,
            "header": head, "clock": clock_span(c, turn), "npcs_entering": entering_lines(c, turn), "signatures": signatures,
            "desire": desire_lines(c, turn), "interest": interest_lines(c, turn), "temperament": temperament_lines(c, turn),
            "race": race_lines(c, turn), "look": canon_look_lines(c, turn),
            "domain": ([x for x in [domain_first_scene(c, moved)] if x] if (moved := (turn.get("scene") or {}).get("location")) else [])
            + [treasury_line(o["value"]) + " (vai à prosa: recado nº 39 F)" for o in turn.get("state_changes") or []
               if o.get("op") == "create" and str(o.get("file") or "").startswith("world/domains/") and isinstance(o.get("value"), dict)]}


def _entering_unread(c: Campaign, before: dict, turn: dict, origin: list) -> None:
    """Quem entra na cena com plano gravado não decide no lote que o põe nela: o 🫂 dele só saía depois da decisão
    escrita, e na simulação o GM fez o Ulrich esconder o guarda que o plano dele mandava apontar (leva 45, decisão do
    autor, 2026-10-27). A recusa traz o 🫂; o lote seguinte decide já lido."""
    from .memory import npc_wants

    was = set(c.load("scene.json", {}).get("present", [])) | set((before.get("scene") or {}).get("present") or [])
    entering = set((turn.get("scene") or {}).get("present") or []) - was
    batch = [turn["npc_decisions"][o["index"]].get("npc") for o in origin if o["field"] == "npc_decisions"]
    unread = [n for n in dict.fromkeys(batch) if n in entering and any(npc_wants(c.load(f"agent_state/{n}.json", {})))]
    if unread:
        lines = [ln for ln in entering_lines(c, turn) if any(f"({n}" in ln for n in unread)]
        raise EngineError("NPC_ENTERING_UNREAD", f"{', '.join(unread)} entra na cena e decide no mesmo lote, sem o plano "
                                                 f"gravado lido: mande antes o lote que o põe na cena (scene.present) e "
                                                 f"depois a decisão, conferida com o que ele quer; nada gravado\n" + "\n".join(lines))


def entering_lines(c: Campaign, turn: dict) -> list[str]:
    """O 🫂 de quem entra na cena neste turno (scene.present novo): o turn new não o mostrou (achado da simulação,
    arquivo/playtest:dev/playtest/relacoes_sim.py, 2026-10-22). Só as linhas que falam dele; o aviso NPC_MEMORY_IGNORED não o cobra."""
    from .memory import dress_line, npc_head, npc_lines

    tscene, here = turn.get("scene") or {}, c.load("scene.json", {})
    present = tscene.get("present")
    npc = lambda p: (c.character(p) or {}).get("kind") == "npc"  # noqa: E731
    new = [p for p in present or [] if p not in here.get("present", []) and npc(p)]
    # o local muda: quem já estava sai de novo só com o nome e a roupa, porque o bloco inteiro já saiu no turn new (os
    # companheiros não 'entram'; recado nº 33, a Frida de branco; o bloco inteiro de todos deu 3.118 bytes numa troca)
    moved = bool(tscene.get("location")) and tscene["location"] != here.get("location")
    stay = [p for p in (present or here.get("present") or []) if npc(p) and p not in new] if moved else []
    brief = [f"   {npc_head(c, p)}" + (f"\n{dress_line(c, p)}" if dress_line(c, p) else "") for p in stay]
    from .sm_rules import jurisdiction_lines

    # a facção de quem entra, ou de todos no lugar novo (DEV-20261123-01)
    brief += jurisdiction_lines(c, new + stay, tscene.get("location") or here.get("location"))
    if not new:
        return brief
    names = [((c.character(p) or {}).get("profile") or {}).get("name") or p for p in new]
    return [ln for ln in npc_lines(c, present, dress=set(new))[1:]
            if any(p in ln for p in new) or (ln.lstrip().startswith("entre eles") and any(n in ln for n in names))] + brief


def discard_turn(c: Campaign, ref: str) -> str:
    rel = turn_rel(c, ref)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", "só se descarta turno proposto")
    data["status"] = "discarded"
    meta = c.load_copy("campaign.json")
    meta["counters"]["turn"] = int(meta["counters"]["turn"]) + 1
    c.stage(rel, data)
    c.stage("campaign.json", meta)
    c.commit()
    return data.get("turn")


def rules_edited_outside(root=None) -> list[str]:
    """Regra ou engine mudados sem commit na árvore da mesa (leva 279: o Mestre da klein reescreveu a janela da Loja no
    DEV, sem achado nem commit). O Dev trabalha em worktree; na árvore que joga, mudança em universes/ ou engine/ é de fora.
    Sem git, nada a dizer."""
    import subprocess

    from .paths import repo_root

    try:
        out = subprocess.run(["git", "-C", str(root or repo_root()), "status", "--porcelain", "--", "universes", "engine"],
                             capture_output=True, text=True, encoding="utf-8", timeout=10)
    except (OSError, subprocess.SubprocessError):
        return []
    return [line[3:].strip() for line in out.stdout.splitlines() if line.strip()] if out.returncode == 0 else []


def refuse_outside_edits(c: Campaign) -> None:
    """O turn new recusa enquanto um arquivo de estado estiver diferente do que o último apply gravou (validate.STATE_SEAL)."""
    from .validate import state_seal_issues

    bad, cid = state_seal_issues(c), c.root.name
    if bad:
        raise EngineError("STATE_EDITED_OUTSIDE",
                          f"{', '.join(bad)} mudou por fora do engine depois do último apply (AGENTS.md §4: o estado muda só pelo "
                          f"engine). Restaure o arquivo (git checkout -- campaigns/{cid}/<arquivo>) e refaça a mudança com "
                          f"`fix {cid} --ooc \"<pedido>\" <op>`; se a edição foi do autor, `fix {cid} --ooc \"<o que o autor "
                          f"pediu>\" --adopt <arquivo>` a grava no ledger como está. O que o engine não sabe fazer vai ao "
                          f"jogador como OOC (`ooc {cid} \"<o que falta>\"`), nunca no JSON à mão")


def fix_now(c: Campaign, ooc: str, ops: list[list[str]], adopt: list[str] | None = None) -> dict:
    """A correção pedida no OOC num comando só (leva 133): abre um meta.config, soma as ops, aplica e sela. Medido em 2026-11-11:
    o Mestre gravou estado por fora do engine em 24 de 57 sessões de jogo do Claude e 19 de 46 do Codex, quase sempre a
    correção do jogador (o corpo da ficha, o gancho do fio). Recusada, o turno é descartado e nada muda."""
    from .apply import ValidationFailed, apply_turn

    from .validate import state_seal_issues

    if set(state_seal_issues(c)) - set(adopt or ()):  # o fix não lava a edição de fora: ela volta do git ou vai no --adopt
        refuse_outside_edits(c)
    if not ops and not adopt:
        raise EngineError("BAD_PIECE", "fix sem op: fix <c> --ooc \"<pedido>\" set npc_x profile.build '\"…\"' (a gramática do op do turn add)")
    tid, _ = new_turn(c, f"OOC: {ooc}", "meta.config")
    try:
        why = f"correção pedida no OOC: {ooc}" + (f"; adota como está a edição de fora em {', '.join(adopt)}" if adopt else "")
        add_pieces(c, [["op", *o] + ([] if "--reason" in o else ["--reason", f"ooc: {ooc}"]) for o in ops]
                   + [["set", "intent.summary", f"OOC: {ooc}"], ["set", "resolution", why]])
        if adopt:  # o selo aceita o arquivo como está, e o porquê fica no registro selado do turno
            rel = f"turns/{tid}.json"
            c.write_now(rel, dict(c.load_copy(rel), adopt=list(adopt)))
        return apply_turn(c, tid)
    except (ValidationFailed, EngineError):
        discard_turn(c, tid)
        raise


def reset_turn(c: Campaign, ref: str) -> str:
    """Volta o turno proposto ao começo (mesmo id, relógio e revisão) para refazer o lote: o turn add soma, nunca troca
    (o lote corrigido somava ao primeiro, e o turno saía em dobro). O que o engine gravou (rolagens, feitiços, oráculo) fica: o dado não rola de novo."""
    rel = turn_rel(c, ref)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se refaz turno proposto ({data.get('turn')} está {data.get('status')})")
    intent = data.get("intent") or {}
    fresh = blank_turn(c, data.get("player_input") or "", intent.get("type") or "", intent.get("actor"))
    fresh.update({k: data[k] for k in ("turn", "session", "base_revision", "clock_before", "rolls", "casts", "oracle") if k in data})
    c.write_now(rel, fresh)
    return data["turn"]


def reseal_turn(c: Campaign, ref: str, reason: str) -> str:
    """Sela de novo um registro aplicado que foi reconstruído (TURN_TAMPERED sem o original no git): só com /retcon
    aprovado, e o motivo e o selo antigo ficam no registro."""
    if not (reason or "").strip():
        raise EngineError("BAD_ARGS", "turn reseal exige --reason (o /retcon aprovado que reconstruiu o registro)")
    rel = turn_rel(c, ref)
    data = c.load_copy(rel)
    if data.get("status") != "applied":
        raise EngineError("TURN_NOT_APPLIED", f"só se sela de novo turno aplicado ({data.get('turn')} está {data.get('status')})")
    data.setdefault("resealed", []).append({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                            "reason": reason.strip(), "seal_was": data.get("seal")})
    data["seal"] = turn_seal(data)
    c.write_now(rel, data)
    return data["turn"]


def advance_time(c: Campaign, minutes: int, kind: str = "world.tick", note: str | None = None, training: str | None = None,
                 hours_per_day: int | None = None) -> ApplyResult:
    """Turno de passagem de tempo, aplicado na hora (roda o tick do mundo)."""
    if minutes <= 0:
        raise EngineError("BAD_ARGS", "informe --minutes, --hours ou --days positivo")
    tid = next_turn_id(c)
    rel = f"turns/{tid}.json"
    if c.exists(rel):
        raise EngineError("PENDING_TURN", f"{tid} já existe: aplique ou descarte antes de avançar o tempo")
    per_day = int(c.universe.calendar()["minutes_per_day"])
    turn = blank_turn(c, "", kind, actor=None)
    turn["intent"]["summary"] = note or f"Passagem de tempo ({minutes} min)"
    turn["memory"]["episodic"] = note or f"Passagem de tempo: {minutes // per_day} dia(s), {minutes % per_day} min"
    turn["time"]["advance_minutes"] = minutes
    stop = None
    if kind == "time.skip":  # o skip agenda a fila que atravessa e para no primeiro dia do PC (world.skip_stop)
        from .world import skip_queue_rows, skip_stop

        start = c.today()
        end = start + (int(c.clock.get("minute", 0)) + minutes) // per_day
        rows = skip_queue_rows(c, start, end)
        if (stop := skip_stop(c, start, end, rows)) and stop[0] == start:
            raise EngineError("SKIP_TODAY", f"o skip não passa de hoje: {stop[1]} é do PC e está pendente hoje; jogue-o (cena, "
                                            f"menu ou recusa registrada) e então siga com o skip")
        if stop:
            minutes = (stop[0] - start) * per_day
            turn["time"]["advance_minutes"] = minutes
            rows = [x for x in rows if x["day"] <= stop[0]]
            turn["memory"]["episodic"] += f" O skip parou no dia {stop[0]}, {end - stop[0]} dia(s) antes do pedido: {stop[1]}."
        turn["state_changes"] = [{"by": "world", "op": "append", "file": "agent_state/world.json", "path": "scheduled",
                                  "value": x, "reason": "a fila do cânone que o skip atravessa (world.skip_queue_rows)"} for x in rows]
    if training:
        turn["state_changes"] = turn.get("state_changes", []) + training_ops(c, training, minutes // per_day, hours_per_day)
    c.write_now(rel, turn)
    try:
        res = apply_turn(c, tid)
    except BaseException:
        c.remove_now(rel)
        raise
    if stop:
        res["skip_stop"] = {"day": stop[0], "why": stop[1], "asked_until": end}
    return res
