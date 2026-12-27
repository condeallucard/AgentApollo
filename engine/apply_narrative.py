"""Narração, menu e conteúdo do turno: violência fora de cena, beat, skip, etiquetas do menu, menções (policies/narration.md)."""

from __future__ import annotations

import difflib
import json
import re
from pathlib import PurePosixPath

from . import rules as R
from .campaign import Campaign
from .errors import Report
from .world import bond_npcs, bond_with_pc
from .portrait import FAMILY_WARNING, check_copy, chest_warnings, common_warnings, height_of, least_used, same_family
from .validate import apparent_age_missing, body_missing, marks_ok, outfit_ok, portrait_applies


def _patron_id(c: Campaign) -> str | None:
    patron = (c.meta.get("config") or {}).get("patron")
    return patron.get("id") if isinstance(patron, dict) else None


def _check_offscreen_violence(c: Campaign, turn: dict, rep: Report, flags: set) -> None:
    """policies/content.md §1.5: violência sexual existe no mundo como FATO fora de cena, com consequência; nunca como cena.
    Só entre adultos (a proibição de menores vale aqui também, sem exceção)."""
    if flags & {"romance", "intimidade", "sexual"}:
        rep.error("CONTENT_ELIDED", "violência sexual não vira cena íntima: registre o fato (evento) e narre o antes e o depois, "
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


AUTHOR_RETCON = re.compile(r"^retcon:autor:\s*\S")


def author_way(path: str) -> str:
    """O caminho da troca a pedido, dito na recusa (DEV-20261212-SL-75, klein T000214: o Mestre não sabia que o /retcon do
    autor troca o dado e o jogador ficou sem resposta)."""
    return (f". A pedido do autor (o jogador da mesa), a troca existe: turno meta.retcon com op set {path} <valor da tabela> "
            f"--reason 'retcon:autor:<o pedido, nas palavras dele>'; o dado fica no log (rules/social.json#pc_desire.author_override)")


def author_override(c: Campaign, turn: dict, o: dict, rep: Report, paths: tuple) -> bool:
    """A troca do autor no campo do dado (achado dante T000255: Greta narrada com o gosto contra o NÃO excepcional): só num
    meta.retcon, com op set no caminho exato e reason 'retcon:autor:<motivo>'. O dado fica no dice/log, a troca no ledger
    (rules/social.json#pc_desire.author_override). True: a op é a troca (o valor fora da regra vira erro aqui)."""
    if not (o.get("path") in paths and str((turn.get("intent") or {}).get("type") or "").startswith("meta.retcon") and o.get("op") == "set"
            and AUTHOR_RETCON.match(str(o.get("reason") or ""))):
        return False
    social = c.universe.rules("social")
    allowed = {"profile.desire_match": list(social["pc_desire"]["bands"]),
               "profile.pc_interest": sorted(set(social["npc_interest"]["reading"].values())),
               "profile.temperament": list(social["npc_temperament"]["temperaments"]),
               "profile.guard": list(social["npc_temperament"].get("guards") or {}),
               "profile.fetish_kind": list(social["npc_temperament"].get("fetishes") or {})}.get(o.get("path"))
    if allowed is None:
        return False
    value = o.get("value")  # o fetish_kind e o temperamento podem juntar tipos (a Mila: cheiro e obediência; leva 136; leva 242)
    if not (value in allowed or (o.get("path") in ("profile.fetish_kind", "profile.temperament") and isinstance(value, list) and value
                                 and all(v in allowed for v in value))):
        rep.error("AUTHOR_OVERRIDE_VALUE", f"{o.get('file')}: {o.get('path')} {o.get('value')!r} fora da regra ({', '.join(allowed)})")
    return True


def author_overrides(c: Campaign) -> set[tuple[str, str]]:
    """(file, path) que o autor já trocou num meta.retcon aplicado: o dado do dice/log não volta por cima da troca no turno
    seguinte (achado dante_silbern T000262: a guarda da Magda); e a evolução gravada pela cena íntima (reason 'cena:', leva 242)."""
    out = set()
    for rel in c.listdir("turns"):
        t = c.load(rel)
        if t.get("status") != "applied":
            continue
        retcon = str((t.get("intent") or {}).get("type") or "").startswith("meta.retcon")
        out |= {(o.get("file"), o.get("path")) for o in t.get("state_changes") or [] if o.get("op") == "set" and (
            (retcon and AUTHOR_RETCON.match(str(o.get("reason") or "")))
            or (o.get("path") in EVOLVES and str(o.get("reason") or "").startswith("cena:")))}
    return out


EVOLVES = ("profile.temperament", "profile.fetish_kind")


def scene_evolves(c: Campaign, turn: dict, npc: str, o: dict) -> bool:
    """Leva 242 (decisão do autor, 2026-11-30: 'ele evolui e ainda pode mudar o fetiche'): depois de cena íntima gravada, ou
    nesta, o temperamento e o fetiche somam ou trocam pelo que a cena mostrou: op set com reason 'cena:<turno>'; o dado
    fica no dice/log e não volta por cima (author_overrides)."""
    from .oracle import intimate_history

    if o.get("path") not in EVOLVES or o.get("op") != "set" or not str(o.get("reason") or "").startswith("cena:"):
        return False
    here = npc in (turn.get("content_participants") or []) and set(turn.get("content_flags") or []) & {"intimidade", "sexual"}
    return bool(here) or intimate_history(c, npc)


def check_desire(c: Campaign, turn: dict, rep: Report) -> None:
    """O desejo do PC (rules/social.json#pc_desire; recado nº 18 do Designer): a cena romântica do PC respeita o attracted_to,
    e o corpo do gosto na NPC nova é o do dado do engine, nunca o do Mestre. Roda antes das operações (a ficha ainda não existe)."""
    from .oracle import desire_roll, pc_desire

    desire, pc = pc_desire(c), c.meta.get("player_character")
    intent = turn.get("intent") or {}
    people = set(filter(None, [intent.get("actor") or pc, *(intent.get("targets") or []), *(turn.get("content_participants") or [])]))
    if desire and set(turn.get("content_flags") or []) & {"romance", "intimidade", "sexual"} and pc in people:
        off = sorted(w for w in people if (c.character(w) or {}).get("kind") == "npc"
                     and ((c.character(w) or {}).get("profile") or {}).get("sex") not in (desire.get("attracted_to") or []))
        if off:
            rep.error("DESIRE_ORIENTATION", f"cena romântica, íntima ou sexual do PC com {', '.join(off)}, fora do profile.desire.attracted_to "
                                            f"({', '.join(desire.get('attracted_to') or [])}): o NPC pode desejar quem quiser, mas a cena "
                                            f"não vira romance com o PC (rules/social.json#pc_desire)")
    from .turns import stub_completed

    completed = stub_completed(c, turn)
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        if not rel.startswith("entities/characters/"):
            continue
        npc, value = rel.rsplit("/", 1)[-1].removesuffix(".json"), o.get("value")
        if o.get("op") == "create" and isinstance(value, dict) and not c.exists(rel):
            roll = desire_roll(c, npc, value, draw=False)  # o dado sai no turn add (op create), antes da prosa
            got = (value.get("profile") or {}).get("desire_match")
            if roll == {}:
                rep.error("DESIRE_ROLL_OVERRIDE", f"{npc}: NPC nova do sexo do profile.desire do PC sem o dado do engine: crie a ficha "
                                                  f"com o turn add (op create {npc} …), que rola e grava o profile.desire_match antes "
                                                  f"da prosa (rules/social.json#pc_desire)")
            elif (roll or {}).get("answer") != got:
                rep.error("DESIRE_ROLL_OVERRIDE", f"{npc}: profile.desire_match {got!r}, e o dado do engine deu "
                                                  f"{(roll or {}).get('answer')!r}: só o engine grava o campo (rules/social.json#pc_desire)")
        elif author_override(c, turn, o, rep, ("profile.desire_match",)):
            continue
        elif o.get("path") == "profile.desire_match" and npc in completed:  # o esboço que sai no turno (achado giraud T000010)
            roll = desire_roll(c, npc, completed[npc], draw=False)
            if (roll or {}).get("answer") != value:
                rep.error("DESIRE_ROLL_OVERRIDE", f"{npc}: profile.desire_match {value!r}, e o dado do engine deu "
                                                  f"{(roll or {}).get('answer')!r}: o turn add rola o esboço que sai (op set stub false)")
        elif "desire_match" in str(o.get("path") or "") or (isinstance(value, dict) and "desire_match" in value):
            rep.error("DESIRE_ROLL_OVERRIDE", f"{npc}: profile.desire_match é do dado do engine na criação da ficha; o Mestre não o "
                                              f"troca nem o grava depois (rules/social.json#pc_desire)" + author_way("profile.desire_match"))


def check_interest(c: Campaign, turn: dict, rep: Report) -> None:
    """O interesse da NPC pelo PC é o do dado do engine (rules/social.json#npc_interest; recado nº 35 do Designer): na ficha
    nova pelo create do turn add, na antiga pela op que o turn new ou o turn add gravam. Roda antes das operações."""
    from .dice import read_log
    from .oracle import interest_roll

    log = {r.get("npc"): r for r in read_log(c.root).values() if r.get("kind") == "interest"}
    how = "pelo turn new ou turn add, que rolam e gravam o profile.pc_interest antes da prosa (rules/social.json#npc_interest)"
    touched = set()
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        if not rel.startswith("entities/characters/"):
            continue
        npc, value = rel.rsplit("/", 1)[-1].removesuffix(".json"), o.get("value")
        if o.get("op") == "create" and isinstance(value, dict) and not c.exists(rel):
            touched.add(npc)
            roll, got = interest_roll(c, npc, value, draw=False, new=True), (value.get("profile") or {}).get("pc_interest")
            if roll == {}:
                rep.error("INTEREST_ROLL_OVERRIDE", f"{npc}: NPC nova do sexo do profile.desire do PC sem o dado do interesse: crie a "
                                                    f"ficha {how}")
            elif (roll or {}).get("reading") != got:
                rep.error("INTEREST_ROLL_OVERRIDE", f"{npc}: profile.pc_interest {got!r}, e o dado do engine deu "
                                                    f"{(roll or {}).get('reading')!r}: só o engine grava o campo")
        elif author_override(c, turn, o, rep, ("profile.pc_interest",)):
            touched.add(npc)
        elif o.get("path") == "profile.pc_interest" or "pc_interest" in str(o.get("path") or "") or (
                isinstance(value, dict) and "pc_interest" in value):
            touched.add(npc)
            if o.get("path") != "profile.pc_interest" or (log.get(npc) or {}).get("reading") != value:
                rep.error("INTEREST_ROLL_OVERRIDE", f"{npc}: profile.pc_interest é do dado do engine ({(log.get(npc) or {}).get('reading')!r}); "
                                                    f"o Mestre não o troca nem o grava" + author_way("profile.pc_interest"))
    pc = c.meta.get("player_character")
    present = set(c.load("scene.json", {}).get("present") or []) | set((turn.get("scene") or {}).get("present") or [])
    mine = author_overrides(c) if pc in present else set()
    for npc in sorted(present - touched) if pc in present else []:
        ch = c.character(npc)
        if ch and (f"entities/characters/{npc}.json", "profile.pc_interest") not in mine and interest_roll(c, npc, ch, draw=False) == {}:
            rep.error("INTEREST_ROLL_OVERRIDE", f"{npc} está em cena com o PC e o dado do interesse ainda não rolou (ou o vínculo "
                                                f"subiu desde o último): monte o turno {how}")


TEMPER_PATHS = ("profile.temperament", "profile.guard")


def check_temperament(c: Campaign, turn: dict, rep: Report) -> None:
    """O temperamento e a guarda da NPC são os do dado do engine (rules/social.json#npc_temperament; recado nº 38 D), como o
    pc_interest. A que já teve cena íntima gravada não rola: o Mestre os grava pelo que a mesa mostrou. A ficha criada sem o
    turn add (sem o dado) rola na primeira cena com o PC. Roda antes das operações."""
    from .dice import read_log
    from .oracle import intimate_history, temper_list, temperament_applies, temperament_roll

    rule = c.universe.rules("social").get("npc_temperament") or {}
    if not rule:
        return
    log = {r.get("npc"): r for r in read_log(c.root).values() if r.get("kind") == "temperament"}
    how = "pelo turn new ou turn add, que rolam e gravam os dois antes da prosa (rules/social.json#npc_temperament)"
    from .turns import stub_completed

    completed = stub_completed(c, turn)
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        if not rel.startswith("entities/characters/"):
            continue
        npc, value, r = rel.rsplit("/", 1)[-1].removesuffix(".json"), o.get("value"), None
        if o.get("op") == "create" and isinstance(value, dict) and not c.exists(rel):
            prof = value.get("profile") or {}
            if prof.get("temperament") is None and prof.get("guard") is None:
                continue  # sem o dado na criação: rola na primeira cena com o PC
            r = temperament_roll(c, npc, value, draw=False, new=True)
            if (temper_list(prof.get("temperament")), prof.get("guard")) != (temper_list((r or {}).get("temperament")), (r or {}).get("guard")):
                rep.error("TEMPERAMENT_ROLL_OVERRIDE", f"{npc}: profile.temperament/guard {prof.get('temperament')!r}/{prof.get('guard')!r}, "
                                                       f"e o dado do engine deu {(r or {}).get('temperament')!r}/{(r or {}).get('guard')!r}: "
                                                       f"crie a ficha {how}")
        elif author_override(c, turn, o, rep, TEMPER_PATHS + ("profile.fetish_kind",)):
            continue
        elif scene_evolves(c, turn, npc, o):
            table = (rule.get("fetishes") if o.get("path") == "profile.fetish_kind" else rule.get("temperaments")) or {}
            if not temper_list(value) or any(v not in table for v in temper_list(value)):
                rep.error("TEMPERAMENT_ROLL_OVERRIDE", f"{npc}: {o.get('path')} {value!r} pela cena: um id ou lista de ids de "
                                                       f"{', '.join(table)} (rules/social.json#npc_temperament.evolves)")
        elif o.get("path") == "profile.fetish_kind" and o.get("op") != "remove":
            from .oracle import fetish_roll, fetish_shown

            r = fetish_roll(c, npc, draw=False)
            kinds = (rule.get("fetishes") or {}) if rule else {}
            shown = not r and fetish_shown(c, npc) and bool(value) and all(
                isinstance(v, str) and v in kinds for v in (value if isinstance(value, list) else [value]))
            if temper_list((r or {}).get("fetish_kind")) != temper_list(value) and not shown:  # a que já teve cena íntima: pelo que a mesa mostrou
                rep.error("FETISH_ROLL_OVERRIDE", f"{npc}: profile.fetish_kind é do dado do engine ({(r or {}).get('fetish_kind')!r}), "
                                                  f"que o turn new ou o turn add rolam na cena com o PC; o detalhe dela vai em "
                                                  f"profile.fetish (rules/social.json#npc_temperament.fetishes)" + author_way("profile.fetish_kind"))
        elif o.get("path") in TEMPER_PATHS or str(o.get("path") or "").startswith(("profile.temperament.", "profile.guard.")) or (
                o.get("path") in ("profile", None, "") and isinstance(value, dict) and ({"temperament", "guard"} & set(value))):
            if not temperament_applies(c, completed.get(npc) or c.character(npc) or {}):  # achado dante_silbern T000241 (decisão do autor, 2026-11-09)
                if not (o.get("op") == "remove" and o.get("path") in TEMPER_PATHS):  # o que rolou fora da regra só sai
                    rep.error("TEMPERAMENT_ROLL_OVERRIDE", f"{npc}: fora do 🌹 (só a NPC adulta de um sexo do "
                                                           f"profile.desire.attracted_to do PC tem temperamento e guarda); o que "
                                                           f"já rolou sai com op remove (TEMPERAMENT_OFF_RULE)")
                continue
            r = log.get(npc)
            key = str(o.get("path") or "").removeprefix("profile.")
            if r and o.get("path") in TEMPER_PATHS and (temper_list(r.get(key)) == temper_list(value) if key == "temperament"
                                                         else r.get(key) == value):
                continue
            if not r and o.get("path") in TEMPER_PATHS and intimate_history(c, npc) and temper_list(value) and \
                    all(v in (rule.get("temperaments") if key == "temperament" else rule.get("guards") or {}) for v in temper_list(value)) \
                    and (key == "temperament" or not isinstance(value, list)):
                continue  # a que já teve cena íntima: pelo que a mesa mostrou, sem dado (recado nº 38 D9)
            rep.error("TEMPERAMENT_ROLL_OVERRIDE", f"{npc}: profile.{key or 'temperament'} é do dado do engine "
                                                   f"({(r or {}).get(key)!r}); o Mestre só o grava, pelo que a mesa mostrou, na NPC que "
                                                   f"já teve cena íntima e nunca rolou" + author_way(f"profile.{key or 'temperament'}"))


def check_temperament_lines(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Com guarda, profile.guard_line (como o temperamento aparece com ela); com fetiche, profile.fetish (qual). Cobrados no
    turno de jogo que grava os dois (recado nº 38 D4; o turn add deixa pendente o lote que acabou de rolar) e, no ponto de
    uso, na cena com desejo de quem ainda não os tem (o dado que saiu num turno meta, o OOC de mesa, não trava o OOC)."""
    def need(prof: dict) -> list[str]:
        return (["profile.desire_line (como o temperamento aparece nela, concreto, pelo shows, sem contradizer a personality)"]
                if prof.get("temperament") and not str(prof.get("desire_line") or "").strip() else []) \
            + (["profile.guard_line (como o temperamento aparece com a guarda: a tímida exibicionista)"]
               if prof.get("guard") not in (None, "nenhuma") and not str(prof.get("guard_line") or "").strip() else []) \
            + ([f"profile.fetish (o detalhe dela no tipo {prof.get('fetish_kind') or 'do dado'}, nunca o ofício; pode ser o traço do PC do 💞, e ele inteiro só na obcecada)"]
               if "fetiche" in temper_list(prof.get("temperament")) and not str(prof.get("fetish") or "").strip() else [])

    intent = turn.get("intent") or {}
    rolled = [] if str(intent.get("type") or "").startswith("meta.") else [
        str(o.get("file")) for o in turn.get("state_changes") or [] if str(o.get("file") or "").startswith("entities/characters/")
        and (o.get("op") == "create" or o.get("path") in TEMPER_PATHS)]
    if set(turn.get("content_flags") or []) & {"romance", "intimidade", "sexual"}:
        rolled += [f"entities/characters/{w}.json" for w in [*(intent.get("targets") or []), *(turn.get("content_participants") or [])]]
    from .oracle import temper_list, temperament_applies

    for rel in dict.fromkeys(rolled):
        sheet = c.load(rel, {}) or {}
        prof = sheet.get("profile") or {}
        miss = need(prof)
        if miss and prof.get("temperament") and temperament_applies(c, sheet):  # fora da regra, sai (TEMPERAMENT_OFF_RULE)
            npc = rel.rsplit("/", 1)[-1].removesuffix(".json")
            rep.error("TEMPERAMENT_LINE", f"{npc}: {prof.get('temperament')} com guarda {prof.get('guard')}: grave {' e '.join(miss)} "
                                          f"neste turno; costuma ser o traço único dela (rules/social.json#npc_temperament)", rel)


def _check_romance_flag(c: Campaign, turn: dict, rep: Report, flags: set) -> None:
    """Na cena íntima, a flag romance é o interesse romântico que a aresta guarda (romance: true), não o clima da cena (autor,
    2026-11-22; dante_silbern T000280–T000281: a Magda e o Dante sem romance na aresta, com romance no turno)."""
    if "romance" not in flags or not flags & {"intimidade", "sexual"}:
        return
    intent = turn.get("intent") or {}
    people = set(filter(None, [intent.get("actor")] + list(intent.get("targets") or []) + list(turn.get("content_participants") or [])))
    if any(e.get("romance") and e.get("to") in people for who in people
           for e in (c.load(f"relationships/{who}.json", {}) or {}).get("edges", []) or []):
        return
    rep.error("ROMANCE_UNBACKED", "content_flags romance numa cena íntima sem aresta romance: true entre os participantes: desejo, beijo "
                                  "ou sexo sem promessa é intimidade ou sexual, sem romance; romance é paixão, namoro ou promessa dita "
                                  "ou mostrada, gravada na aresta no mesmo turno (rules/social.json#romance)")


def _check_beat(c: Campaign, turn: dict, rep: Report) -> None:
    """Cena íntima roda em turnos (rules/narration.json#scene_altitude): o jogador age a cada beat; pular só a pedido dele."""
    requested = turn.get("skip_requested")
    if "skip_requested" in turn and (not isinstance(requested, str) or not requested.strip()):
        rep.error("SKIP_REQUEST_TEXT", "skip_requested exige texto não vazio: ponha as palavras do jogador que pediu o pulo "
                                      "(docs/state_format.md); não use true, número ou lista")
        return  # valor recusado nunca serve como autorização para as exceções abaixo
    alt = c.universe.rules("narration").get("scene_altitude") or {}
    minutes = int((turn.get("time") or {}).get("advance_minutes", 0) or 0)
    beat_flags = set(alt.get("beat_flags", []))
    over = set(turn.get("content_flags") or []) & beat_flags and minutes > alt.get("beat_max_minutes", minutes)
    stale = _stale_skip(c, turn) if over and requested else []
    if stale:
        rep.error("BEAT_SKIP_STALE", f"skip_requested traz palavras de um turno anterior («{stale[0]}»), fora do pedido deste: o "
                                     f"pulo vale no turno em que o jogador o pede; sem pedido agora, narre o beat e pare com o menu "
                                     f"(policies/narration.md §1-A)")
    elif over and not requested:
        rep.error("BEAT_SKIPPED", f"cena íntima avançou {minutes} min num turno (máx. {alt['beat_max_minutes']}): narre até o próximo "
                                  f"gesto e pare com o menu, o jogador conduz (policies/narration.md §1-A); pular só se o jogador "
                                  f"pediu, com as palavras dele em 'skip_requested'")


def _stale_skip(c: Campaign, turn: dict, back: int = 6) -> list[str]:
    """Trechos do skip_requested (4+ palavras) que já estavam no pedido ou no input de um dos turnos anteriores e não estão no
    player_input deste (achado don_asura T000267: a frase do pulo do T000266 autorizou o corte de 60 min sem o jogador pedir)."""
    norm = lambda t: " ".join(re.findall(r"\w+", R.fold(t or "")))  # noqa: E731
    frags = [norm(f) for f in re.split(r"\s+/\s+|\n|(?<=[.!?;])\s+", str(turn.get("skip_requested") or ""))]
    frags = [f for f in frags if len(f.split()) >= 4]
    own = norm(turn.get("player_input"))
    rels = [r for r in c.listdir("turns") if PurePosixPath(r).stem < str(turn.get("turn") or "~")][-back:]
    past = [norm(str(t.get("skip_requested") or "") + " " + str(t.get("player_input") or ""))
            for t in map(c.load, rels) if t.get("status") == "applied"]
    return [f for f in frags if f not in own and any(f in p for p in past)]


def _check_skip_asked(c: Campaign, turn: dict, rep: Report) -> None:
    """Pedido de avanço honrado (rules/narration.json#skip_request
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
    if not next_day and re.search(rule.get("bounded") or r"$^", words, re.I):
        return  # o jogador nomeou o fim (a cena, o resto da hora): o pulo parou onde ele disse (achado dante T000099)
    if (start + minutes) // int(c.universe.calendar()["minutes_per_day"]) if next_day else minutes >= int(rule.get("min_minutes", 60)):
        return
    rep.warn("SKIP_SHORT", f"o jogador pediu para avançar («{asked.group(0)}») e o turno andou {minutes} min"
                           + (" sem virar o dia" if next_day else "") + ": o pulo para só por decisão que só o PC toma e não "
                           "espera, por perigo, pelo que ele nomeou ou por quem o procura e importa (o íntimo primeiro); "
                           "o resto da iniciativa de NPC no meio vira evento da montagem (rules/narration.json#skip_request)")


def _check_skip_past_desire(c: Campaign, turn: dict, rep: Report) -> None:
    """Pulo de horas é turno composto e para em quem procura o PC e importa, o íntimo primeiro (decisão do autor, 2026-11-14;
    achado don_asura T000101: a Vivienne pediu a cama e o turno andou 4h30 até o treino). Aviso, não recusa: a NPC que fala
    no fim do pulo (T000093, a Mila de manhã) já tem o menu como resposta."""
    rule = c.universe.rules("narration").get("skip_request") or {}
    minutes = int((turn.get("time") or {}).get("advance_minutes", 0) or 0)
    itype = (turn.get("intent") or {}).get("type") or ""
    beat = set((c.universe.rules("narration").get("scene_altitude") or {}).get("beat_flags", []))
    if minutes < int(rule.get("min_minutes", 60)) or itype.startswith(("meta.", "creation.", "world.", "combat.")) \
            or set(turn.get("content_flags") or []) & beat:  # a cena íntima no turno é do BEAT_SKIPPED
        return
    present = set((turn.get("scene") or {}).get("present") or c.load("scene.json", {}).get("present") or [])
    wants = sorted({d.get("npc") for d in turn.get("npc_decisions") or [] if d.get("npc") in present
                    and d.get("npc") != _patron_id(c) and "desejo" in [str(m) for m in d.get("motive") or []]})
    if wants:
        rep.warn("SKIP_PAST_DESIRE", f"o turno andou {minutes} min com {', '.join(wants)} em cena querendo o PC (--motive desejo): "
                                     f"pulo de horas para em quem o procura e importa, o íntimo primeiro; se o pedido dela veio "
                                     f"antes do pulo, corte o turno nele e sirva o menu; se ela fala no fim, o menu já responde "
                                     f"(rules/narration.json#skip_request)")


def _check_skip_flows(c: Campaign, turn: dict, rep: Report) -> None:
    """Turno que anda 1+ dia processa todos os fluxos (gm/time_and_world.md, Time skip; decisão do autor, 2026-10-31)."""
    per_day = int(c.universe.calendar()["minutes_per_day"])
    from .opt_in import turn_world_minutes  # dentro do lugar de tempo rápido, o mundo anda menos (rules/world.json#local_time)

    days = turn_world_minutes(turn) // per_day
    if not days or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):
        return
    touched = {(o.get("file"), str(o.get("path") or "")) for o in turn.get("state_changes") or []}
    still = [n for n in sorted(bond_npcs(c)) if (c.load(f"agent_state/{n}.json", {}) or {}).get("trajectory")
             and not any(f == f"agent_state/{n}.json" and p.startswith("trajectory") for f, p in touched)]
    missing = [f"trajetória de {', '.join(still)}"] if still else []
    review = (c.universe.rules("social").get("sheet_change_line") or {}).get("skip_review") or []
    pc = c.meta.get("player_character")
    patron = (c.meta.get("config") or {}).get("patron")
    gift = patron.get("id") if isinstance(patron, dict) and patron.get("gift") else None  # a dádiva é poder, não pessoa
    close = bond_npcs(c) | {n for n, ch in c.characters().items() if ch.get("kind") == "npc" and any(
        e.get("to") == pc and e.get("intimate") for e in (c.load(f"relationships/{n}.json", {}) or {}).get("edges") or [])}
    unseen = [n for n in sorted(close - {gift}) if (c.character(n) or {}).get("status") != "dead" and not any(
        f == f"entities/characters/{n}.json" and (p == "profile" or any(p.startswith(f"profile.{k}") for k in review))
        for f, p in touched)]
    if review and unseen:  # Demiurgus T-024: o caráter anda pela trajetória em período e skip (rules/social.json#sheet_change_line)
        missing.append(f"ficha de {', '.join(unseen)} ({', '.join(review)}: o que o tempo com o PC mudou nela, com a linha 🌱)")
    paid = any(str(ln).startswith("🗂️") for ln in (turn.get("world_tick") or {}).get("report") or [])  # o bloco do skip
    if (f"entities/characters/{c.meta.get('player_character')}.json", "money.copper") not in touched and not paid:
        missing.append("finanças do PC (renda − custo de vida, money.copper)")
    if not turn.get("rumors") and not any(f == "world/fame.json" for f, _ in touched):
        missing.append("fama e rumor")
    if missing:
        rep.warn("SKIP_FLOWS", f"o turno andou {days} dia(s) e não tocou: {'; '.join(missing)} — o skip processa todos os "
                               f"fluxos (gm/time_and_world.md, Time skip); o que de fato não mudou, diga na prosa")


def _simulated_rounds(c: Campaign, turn: dict, rep: Report) -> list:
    """A luta simulada (rules/combat.json#round_narration.simulated; autor 2026-12-01, klein T000055–T000065): várias rodadas num
    turno só a pedido do jogador (skip_requested com as palavras dele, deste turno), cada uma com os dados do engine; o chefe
    inimigo só se o pedido o inclui. Devolve as rodadas (lista vazia sem 'rounds')."""
    rounds = turn.get("rounds")
    if rounds is None:
        return []
    requested = str(turn.get("skip_requested") or "").strip()
    if not isinstance(rounds, list) or not rounds or not all(isinstance(r, dict) for r in rounds):
        rep.error("ROUNDS_FORMAT", "rounds é a lista das rodadas simuladas, cada uma {n, turns: [{actor, did}]} como o round")
        return []
    if not requested:
        rep.error("ROUNDS_UNASKED", "várias rodadas num turno só a pedido do jogador: skip_requested com as palavras dele; sem o "
                                    "pedido, uma rodada por turno com menu (rules/combat.json#round_narration)")
        return rounds
    stale = _stale_skip(c, turn)
    if stale:
        rep.error("COMBAT_SKIP_STALE", f"skip_requested traz palavras de um turno anterior («{stale[0]}»): a luta simulada vale no "
                                       f"turno em que o jogador a pede")
    from .combat import encounter_sides

    sides = encounter_sides(c, turn.get("turn"))  # o chefe que entra por append no turno também (SIMULATED_BOSS)
    mine = sides.get(c.meta.get("player_character"))

    def enemy_boss(a: str) -> bool:  # o chefe do outro lado: monster.boss, ou pessoa com ficha contra o lado do PC
        ch = c.load(c.character_path(a), {}) or {}
        other = mine is None or sides.get(a) not in (None, mine)
        return other and (bool(ch["monster"].get("boss")) if isinstance(ch.get("monster"), dict)
                          else mine is not None and ch.get("kind") == "npc")
    actors = {t.get("actor") for r in rounds for t in r.get("turns") or [] if isinstance(t, dict) and t.get("actor")}
    bosses = [a for a in actors if enemy_boss(a)]
    if bosses and not any(w in R.fold(requested) for w in ("chefe", "boss")):
        rep.error("SIMULATED_BOSS", f"o chefe ({', '.join(sorted(bosses))}) não entra na luta simulada sem o jogador pedir: a "
                                    f"simulação para na porta dele, que vai em rodadas com menu (rules/combat.json#round_narration.simulated)")
    return rounds


def _check_combat_round(c: Campaign, turn: dict, rep: Report) -> None:
    """Uma rodada por turno, com menu, e a vez de cada um na ordem (rules/combat.json#round_narration); controlado tenta
    sair (#conditions.controlado). Recado nº 10, dante_silbern T000040–T000042: rodadas sem menu, aranha sem vez."""
    itype = str((turn.get("intent") or {}).get("type", ""))
    if not itype.startswith("combat."):
        return
    rounds = _simulated_rounds(c, turn, rep)  # o combat.end que fecha a simulação também
    order = (c.load("world/encounter.json", {}) or {}).get("order") or []
    sheets = {a: c.load(c.character_path(a), {}) or {} for a in order}
    for a, ch in sheets.items():
        held = any(isinstance(x, dict) and str(x.get("id", "")).startswith("controlado") for x in ch.get("conditions") or [])
        if held and not any(r.get("actor") == a and r.get("dc") is not None for r in turn.get("rolls") or []):
            rep.warn("CONTROL_NO_SAVE", f"{a} está controlado e não testou para sair neste turno: no fim da vez dele e a cada "
                                        f"dano, check --actor {a} --attr VIT (corpo) ou --skill vontade (mente) --dc passive:<quem controla>:<ATR>:<arte> --vs "
                                        f"<quem controla> (monstro: --rank-of monstro; rules/combat.json#conditions.controlado)")
    if itype != "combat.round":
        return
    if not turn.get("menu"):
        rep.error("ROUND_WITHOUT_MENU", "rodada sem menu: uma rodada por turno, narrada, e a vez volta ao jogador, mesmo com o PC "
                                        "fora da luta (entrar, ordenar, seguir olhando); nunca resumo de várias "
                                        "(rules/combat.json#round_narration)")
    last = rounds[-1] if rounds else turn.get("round") or {}
    done = {t.get("actor") for t in (last if isinstance(last, dict) else {}).get("turns") or [] if isinstance(t, dict) and t.get("did")}
    alive = [a for a, ch in sheets.items() if ch.get("status") != "dead" and (ch.get("stats", {}).get("hp") or {}).get("current", 1) > 0]
    missing = [a for a in alive if a not in done]
    if missing:
        rep.error("TURN_SKIPPED", f"sem a vez de {', '.join(missing)} na rodada: set round '{{\"n\": N, \"turns\": [{{\"actor\": "
                                  f"\"<id>\", \"did\": \"o que tentou, a reação de quem recebeu\"}}, …]}}', um por vivo da ordem "
                                  f"do encounter.json, o inimigo também; 'did' pode ser sem dado ('preso: tenta sair, falha, r4') "
                                  f"(rules/combat.json#round_narration)")


MENU_TAG = re.compile(r"\[([^\]]+)\]")


EXTERNAL_OFFER = re.compile(r"/externa\b|\boutr[oa]s? (?:modelos?|agentes?|ias?)\b")  # T000171: o menu empurrava a cena para fora
WRITE_IN = re.compile(r"\((?:escreva|diga|descreva|conte|fale)\b[^)]*\)\s*[.!?]?\s*$")  # «(escreva o que diz)», «(diga como)»


def _check_menu_tags(c: Campaign, turn: dict, rep: Report) -> None:
    """Etiquetas do menu honestas (rules/narration.json#menu_tags; narration.md §6.5): perícia com o atributo da tabela,
    antecedente com domínio declarado, teto de opções etiquetadas. Etiqueta de capacidade ([Seis Olhos · CON]) fica com o GM."""
    u = c.universe
    rule = u.rules("narration").get("menu_tags") or {}
    options = (turn.get("menu") or {}).get("options") or []
    write_in = [str(o) for o in options if WRITE_IN.search(R.fold(str(o)))]
    if len(write_in) >= 2:  # recado nº 39 C: na dante, 6 de 47 menus (T000231–T000234, T000253, T000259)
        rep.error("MENU_WRITE_IN", f"{len(write_in)} opções pedem que o jogador escreva ({'; '.join(o[:60] for o in write_in)}): a "
                                   f"opção de fala traz a fala, e a decisão diz o quê e a quem; só uma pode pedir que ele escreva "
                                   f"(policies/narration.md §6.4)")
    for i, option in enumerate(options, 1):
        if EXTERNAL_OFFER.search(R.fold(str(option))):
            rep.error("MENU_EXTERNAL", f"menu {i}: o Mestre não oferece outro modelo nem o /externa: a cena segue com ele, em beats; "
                                       f"o /externa é comando do jogador (docs/player_guide.md)")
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


def long_day_turn(c: Campaign) -> int:
    """O número, no dia de hoje, do turno de jogo que se abre agora quando o dia já é longo (rules/narration.json#menu_day),
    ou 0: fora de luta e com from_turn turnos de jogo ou mais no dia."""
    from .turns import day_streak

    rule = c.universe.rules("narration").get("menu_day") or {}
    if str((c.meta.get("config") or {}).get("pace") or "") not in (rule.get("paces") or []):
        return 0  # opção de mesa: liga pelo ritmo da sessão zero (teste 4 do Demiurgus; autor, 2026-11-29)
    n = day_streak(c) + 1 if rule.get("from_turn") else 0
    return n if n >= int(rule.get("from_turn") or 0) > 0 and not (c.load("world/encounter.json", {}) or {}).get("active") else 0


def _check_menu_day(c: Campaign, turn: dict, rep: Report) -> None:
    """No dia longo, o menu marca a opção que vira o dia ou diz por que a cena fica (P-09, decisão do autor de 2026-11-29: o 🚪
    do turn new saiu 19 vezes na don e 16 na dante, e o menu trouxe a saída só 2 e 2; a garantia fica no ponto de uso)."""
    rule = c.universe.rules("narration").get("menu_day") or {}
    menu = turn.get("menu") or {}
    options = menu.get("options") or []
    itype = (turn.get("intent") or {}).get("type") or ""
    if not rule or not options or itype.startswith(tuple(rule.get("skip_types") or ())) \
            or set(turn.get("content_flags") or []) & set(rule.get("skip_flags") or []):
        return
    day = menu.get("day")
    if day is not None:
        if not (isinstance(day, int) and 1 <= day <= len(options)):
            rep.error("MENU_DAY", f"menu --day {day}: não é opção do menu (1 a {len(options)})")
        return
    start = int((turn.get("clock_before") or c.clock).get("minute", 0) or 0)
    from .opt_in import turn_world_minutes

    ends_today = start + turn_world_minutes(turn) < int(c.universe.calendar()["minutes_per_day"])
    n = long_day_turn(c)
    if n and ends_today and not str(menu.get("day_skip") or "").strip():
        rep.error("MENU_DAY", f"{n}º turno de jogo no mesmo dia: o menu traz uma opção que vira o dia (dormir, viajar, a semana de "
                              f"treino, pular até o próximo compromisso) e a marca com menu --day <n>, ou diz por que a cena "
                              f"fica com --day-skip \"<porquê>\"; luta e cena íntima não pedem (rules/narration.json#menu_day)")


def _menu_text(option) -> str:
    """O texto da opção sem etiqueta, marca de prosa nem o parêntese do fim (o efeito), para comparar menus."""
    text = re.sub(r"^\s*\[[^\]]*\]\s*|\s*\([^()]*\)\s*$", "", str(option))
    return R.fold(re.sub(r"[*_`\"«»]", "", text))


def _check_menu_repeat(c: Campaign, turn: dict, rep: Report) -> None:
    """A opção que o jogador deixou passar em dois menus seguidos sai do terceiro ou diz o que muda (rules/narration.json#menu_repeat;
    klein T000227–T000230; autor 16/12). Os de skip_types não contam: o turno de mesa repete o menu, e a rodada de luta também."""
    rule = c.universe.rules("narration").get("menu_repeat") or {}
    menu = turn.get("menu") or {}
    options = menu.get("options") or []
    play = lambda t: not str((t.get("intent") or {}).get("type") or "").startswith(tuple(rule["skip_types"]))  # noqa: E731
    if not rule or not options or not play(turn):
        return
    before: list[list[str]] = []
    said = _menu_text(turn.get("player_input") or "")  # a que o jogador escolheu não foi deixada passar
    for rel in sorted(c.listdir("turns"), reverse=True):
        t = c.load(rel)
        if t.get("status") == "applied" and t.get("turn") != turn.get("turn") and play(t) and (t.get("menu") or {}).get("options"):
            before.append([_menu_text(o) for o in t["menu"]["options"]])
            if len(before) == int(rule["after"]):
                break
            said += "\n" + _menu_text(t.get("player_input") or "")
    if len(before) < int(rule["after"]):
        return
    same = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio() >= float(rule["similar"])  # noqa: E731
    for i, option in enumerate(options, 1):
        text = _menu_text(option)
        if i in (menu.get("day"), menu.get("edge"), *(menu.get("keep") or [])) or text in said or not all(any(same(text, o) for o in m) for m in before):
            continue
        rep.error("MENU_REPEAT", f"menu {i} «{str(option)[:80]}»: {len(before) + 1}º menu seguido com a mesma opção, e o jogador a deixou "
                                 f"passar: troque-a, ou diga o que ela muda (quem reage, o que se ganha ou se arrisca) com "
                                 f"menu --keep {i} \"<o que muda>\" (rules/narration.json#menu_repeat)")


SPAN_N = {"um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10,
          "a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
SPAN_U = {"dia": 1, "semana": 7, "mes": 30, "day": 1, "week": 7, "month": 30}
_N, _U = "|".join(SPAN_N) + r"|\d+", r"dias?|semanas?|mes(?:es)?|days?|weeks?|months?"
SPAN = re.compile(rf"\b(?:(?:ha|faz|havia|fazia)\s+({_N})\s+({_U})|({_N})\s+({_U})\s+(?:atras|ago))\b")


def check_time_span(c: Campaign, turn: dict, rep: Report) -> None:
    """TIME_SPAN: o prazo maior que a campanha num parágrafo que cita o PC (klein T000227 e T000230: 'three weeks ago' no 10º dia;
    autor 16/12, aviso). 'Há anos' fica fora: é quase sempre passado legítimo."""
    pc = c.character(c.meta.get("player_character") or "") or {}
    prof = pc.get("profile") or {}
    names = [R.fold(n) for n in [*str(prof.get("name") or "").split(), *(prof.get("aliases") or [])] if len(str(n)) > 2]
    first = next((t for rel in sorted(c.listdir("turns")) if (t := c.load(rel)).get("status") == "applied" and t.get("clock_before")), None)
    if not names or not first or str((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):
        return
    days = int((turn.get("clock_before") or c.clock)["absolute_day"]) - int(first["clock_before"]["absolute_day"]) + 1
    who = re.compile(r"\b(?:" + "|".join(map(re.escape, names)) + r")\b")
    said = [("a narração", turn.get("narrative") or "")] + [("o evento", e.get("summary") or "") for e in turn.get("events") or []]
    for where, text in said:
        for par in map(R.fold, text.split("\n")):
            for m in SPAN.finditer(par) if who.search(par) else ():
                n, unit = (m[1], m[2]) if m[1] else (m[3], m[4])
                span = (SPAN_N.get(n) or int(n)) * next(v for k, v in SPAN_U.items() if unit.startswith(k))
                if span > days:
                    rep.warn("TIME_SPAN", f"{where} cita o PC com «{m[0]}», e a campanha tem {days} dia(s): confira a data no registro "
                                          f"(engine find) antes de gravar; se é fato de antes da campanha, siga")


def _check_menu_edge(c: Campaign, turn: dict, rep: Report) -> None:
    """Cena de fio against_pc declara a opção mais dura ou por que nenhuma cabe (rules/narration.json#menu_edge;
    achado DON-20261118-05: o menu diante de quem mandou o dragão só trazia exílio e esperar na cela)."""
    rule = c.universe.rules("narration").get("menu_edge") or {}
    menu = turn.get("menu") or {}
    options = menu.get("options") or []
    if not rule or not options or ((turn.get("intent") or {}).get("type") or "").startswith(tuple(rule.get("skip_types") or ())):
        return
    edge = menu.get("edge")
    if edge is not None and not (isinstance(edge, int) and 1 <= edge <= len(options)):
        rep.error("MENU_EDGE", f"menu --edge {edge}: não é opção do menu (1 a {len(options)})")
        return
    skip = str(menu.get("edge_skip") or "").strip()
    from .validate import turn_touches

    named = (turn.get("intent") or {}).get("thread")
    ops = [str(o.get("path") or "") for o in turn.get("state_changes") or [] if o.get("file") == "threads.json"]
    for t in c.load("threads.json", {"threads": []}).get("threads", []):
        tid, who = t.get("id"), t.get("against_pc")
        if not who or t.get("status") != "active":
            continue
        # as âncoras do fio não servem: o rei está em toda cena da corte (replay don_asura: 61 de 159 menus contra 5)
        culprits = set(who) if isinstance(who, list) else set()
        mine = [p for p in ops if f"[id={tid}]" in p]
        if not (named == tid or mine or turn_touches(turn, culprits)):
            continue
        if who is True and any(p.endswith(".found") for p in mine):  # leva 193: o true não acha o culpado em cena
            rep.warn("AGAINST_PC_WHO", f"fio {tid}: o turno achou uma revelação; se ela diz quem atentou contra o PC, grave-o "
                                       f"(op set threads.json \"threads[id={tid}].against_pc\" '[\"<id>\"]'): a cena com ele "
                                       f"passa a pedir o --edge")
        if edge is not None:
            return
        if skip:
            limit = int(rule.get("skip_in_row", 2))
            row = _edge_skips_in_a_row(c, limit)
            if row >= limit:
                rep.error("MENU_EDGE_LOOP", f"fio {tid}: {row} --edge-skip seguidos; este menu traz a opção dura (--edge <n>). "
                                            f"O pulo é para cena em que nenhuma cabe, não para toda cena do fio "
                                            f"(rules/narration.json#menu_edge.skip_in_row)")
            elif row:
                rep.warn("MENU_EDGE_REPEAT", f"fio {tid}: 2º --edge-skip seguido; o próximo é recusado (skip_in_row {limit})")
            return
        rep.error("MENU_EDGE", f"fio {tid} é contra o PC: o menu traz a opção mais dura que o PC justifica (castigar, ferir, "
                               f"matar, passar por cima de quem manda; a palavra de NPC não trava o PC) e a marca com "
                               f"menu --edge <n>, ou diz por que nenhuma cabe agora com --edge-skip \"<porquê>\" "
                               f"(rules/narration.json#menu_edge)")
        return


def _edge_skips_in_a_row(c: Campaign, limit: int) -> int:
    """Quantos dos últimos menus marcados (edge ou edge_skip) pularam a opção dura sem um --edge no meio (até o limit).
    shortcut: conta todos os fios juntos; separar por fio quando a mesa tiver dois against_pc ativos ao mesmo tempo."""
    row = 0
    for rel in sorted(c.listdir("turns"), reverse=True):
        t = c.load(rel)
        menu = (t.get("menu") or {}) if t.get("status") == "applied" else {}
        if menu.get("edge") is not None or row >= limit:
            break
        row += bool(str(menu.get("edge_skip") or "").strip())
    return row


def _menu_only(c: Campaign, turn: dict, who: str) -> bool:
    """O nome só está no menu ou em linha de dados, não na prosa: citar não é aparecer (SM §38; leva 129).
    Quem está num evento do turno apareceu."""
    if any(who in (e.get("actors") or []) + (e.get("witnesses") or []) for e in turn.get("events") or []):
        return False
    menu, prose = _said(c, turn, who)
    return menu and not prose


def _said(c: Campaign, turn: dict, who: str) -> tuple[bool, bool]:
    """(em citação, na prosa): primeiro nome ou alias; menu e linhas 🔮/⚙️/🎲 são citação (SM §38; leva 129)."""
    p = (c.character(who) or {}).get("profile") or {}
    names = [n for n in [re.split(r"[\s,(]", p.get("name") or "")[0], *(p.get("aliases") or [])] if n]
    lines = (turn.get("narrative") or "").splitlines()
    cited = lambda s: re.match(r"\s*\d\.\s", s) or s.lstrip(" `>*-_").startswith(("🔮", "⚙", "🎲"))  # noqa: E731
    prose = "\n".join(s for s in lines if not cited(s))
    menu = "\n".join([s for s in lines if cited(s)] + [str(o) for o in (turn.get("menu") or {}).get("options") or []])
    said = lambda txt: any(re.search(rf"\b{re.escape(n)}\b", txt) for n in names)  # noqa: E731
    return said(menu), said(prose)


def _patron_owes(c: Campaign, turn: dict, rep: Report, who: str, state: dict) -> None:
    """Patrono de graça aparece sem bênção: passado o limiar (o PATRON_STINGY do validate), recusa; adiar vale uma vez e
    não zera a contagem (decisão do autor de 2026-10-19; origins.json#patron.unasked_offer)."""
    patron = (c.meta.get("config") or {}).get("patron")
    rules = c.universe.rules("origins").get("patron", {})
    if not isinstance(patron, dict) or patron.get("id") != who or patron.get("gift") or \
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


def _sage_voice(c: Campaign, turn: dict, rep: Report) -> None:
    """A dádiva viva diz o que o 🧠 do turn new listou (turn.sage_cues), ou o turno cala com motivo (sage_quiet); o que ela
    disse fica em agent_state/<patrono>.json#sage_told e não volta (origins.json#patron.gift.voice; decisão do autor
    2026-11-11, don_asura T000023–T000040: 1 fala em 18 turnos). Na cena íntima, cala."""
    cues = turn.get("sage_cues") or []
    pid = _patron_id(c)
    if not cues or not pid or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.", "time.")) \
            or {"nudez", "sexual"} & set(turn.get("content_flags") or []):
        return
    voice = (c.universe.rules("origins").get("patron") or {}).get("gift", {}).get("voice") or {}
    prose = "\n".join(s for s in (turn.get("narrative") or "").splitlines() if not re.match(r"\s*\d\.\s", s))
    st = R.gift_stage(c.universe, R.patron_gift(c.character(c.meta.get("player_character") or ""), (c.meta.get("config") or {}).get("patron")))
    by_name = not (st and st[1].get("rotulo"))  # «O Grande Sábio permanece calado» contava como fala (Codex, leva 170)
    if not ((by_name and _said(c, turn, pid)[1]) or any(lb in prose for lb in voice.get("labels") or [])):
        if not str(turn.get("sage_quiet") or "").strip():
            rep.error("SAGE_SILENT", "o 🧠 do turn new listou o que " + str(((c.meta.get("config") or {}).get("patron") or {}).get("name"))
                      + " diz agora (" + ", ".join(q["cue"] for q in cues) + ") e a prosa não traz a fala dele: " + voice.get("quiet", ""))
        return
    found = {str(o.get("path")) for o in turn.get("state_changes") or [] if o.get("file") == "threads.json" and o.get("op") == "set"}
    for clue in (w for q in cues if q["cue"] == "pista" for w in q.get("who") or []):
        fio, rid = clue.split(":", 1)
        if f"threads[id={fio}].mystery.revelations[id={rid}].found" not in found:  # a pista dita fica no quadro (GS-08)
            rep.error("SAGE_CLUE_UNFOUND", f"{clue}: a fala que entrega a pista grava no turno op set threads.json "
                                           f"threads[id={fio}].mystery.revelations[id={rid}].found <turno>; sem ela a pista some do 🧠 sem ter saído")
    rel = f"agent_state/{pid}.json"
    state = c.load_copy(rel, {}) or {"npc": pid}
    told = state.setdefault("sage_told", {})
    for q in cues:
        if q.get("who"):
            told[q["cue"]] = list(dict.fromkeys((told.get(q["cue"]) or []) + q["who"]))
    c.stage(rel, state)


def _sage_analysis(c: Campaign, turn: dict, rep: Report) -> None:
    """O exame do dono sai pela análise da dádiva viva (SAGE_ANALYSIS), e a mentira só quando há (SAGE_NO_LIE): leva 189,
    transcrições do anime (origins.json#patron.gift.voice.cues_source); don_asura T000226–T000227, os livros de carga lidos
    pelo INT do Don sem o Sábio, e 43 de 94 falas dele com sem mentira de rotina."""
    from .grimoire import analysis_due

    pid = _patron_id(c)
    if not pid or not ((c.meta.get("config") or {}).get("patron") or {}).get("gift") \
            or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.", "time.")) \
            or {"nudez", "sexual"} & set(turn.get("content_flags") or []):
        return
    voice = (c.universe.rules("origins").get("patron") or {}).get("gift", {}).get("voice") or {}
    prose = "\n".join(s for s in (turn.get("narrative") or "").splitlines() if not re.match(r"\s*\d\.\s", s))
    lines = [s.strip() for s in prose.splitlines() if s.strip().startswith("🧠") or any(s.strip().startswith(lb) for lb in voice.get("labels") or [])]
    if (why := analysis_due(c, turn)) and not lines and not str(turn.get("sage_quiet") or "").strip():
        rep.error("SAGE_ANALYSIS", f"{'; '.join(why)}: {(voice.get('analysis') or {}).get('rule')}")
    lie = voice.get("lie") or {}
    if lie.get("routine") and not re.search(lie.get("asked") or r"(?!)", str(turn.get("player_input") or ""), re.I):
        for line in lines:
            if re.search(lie["routine"], line, re.I):
                rep.error("SAGE_NO_LIE", f"«{line[:90]}»: {lie.get('rule')}")


def _sage_words(c: Campaign, turn: dict, rep: Report) -> None:
    """A dádiva viva fala do mundo, nunca da mesa (SAGE_META), e o menu não pede a ela o que ela já faz sozinha (SAGE_MENU)
    (origins.json#patron.gift.voice; decisão do autor 2026-11-11, don_asura T000011–T000017)."""
    pid = _patron_id(c)
    voice = (c.universe.rules("origins").get("patron") or {}).get("gift", {}).get("voice") or {}
    if not pid or not ((c.meta.get("config") or {}).get("patron") or {}).get("gift") or not voice.get("never_words") \
            or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):  # a mesa fala de ficha
        return
    p = (c.character(pid) or {}).get("profile") or {}
    trait = R.patron_gift(c.character(c.meta.get("player_character") or ""), (c.meta.get("config") or {}).get("patron")) or {}
    names = [n for n in dict.fromkeys([p.get("name"), *(p.get("aliases") or []), *(trait.get("aliases") or []),  # don_asura: «Sábio» só no traço
                                       str(trait.get("name") or "").split(",")[0].strip()]) if n]  # «Raphael, o Senhor…» → Raphael
    named = "|".join(re.escape(n) for n in names)
    lines = (turn.get("narrative") or "").splitlines()
    menu = [s for s in lines if re.match(r"\s*\d\.\s", s)] + [str(o) for o in (turn.get("menu") or {}).get("options") or []]
    prose = "\n".join(s for s in lines if not re.match(r"\s*\d\.\s", s))
    for para in re.split(r"\n\s*\n", prose):
        if any(lb in para for lb in voice.get("labels") or []) or (named and re.search(rf"\b({named})\b", para)):
            if hit := re.findall(voice["never_words"], para, re.I):
                rep.error("SAGE_META", f"«{', '.join(dict.fromkeys(hit))}» na fala de {p.get('name')}: {voice.get('never_rule')}")
            if voice.get("never_future") and (m := re.search(voice["never_future"], para, re.I)):
                rep.error("SAGE_FUTURE", f"«{m.group(0)}» na fala de {p.get('name')}: {voice.get('future_rule')}")
    sug, said = voice.get("suggestion") or {}, str(turn.get("player_input") or "")
    pc = c.meta.get("player_character")
    if sug and re.search(sug["asks"], said, re.I) and not re.search(sug["orders"], said, re.I) \
            and any(x.get("caster") == pc for x in turn.get("casts") or []):  # pediu a proposta, não a execução (leva E LE-06)
        rep.error("GIFT_SUGGESTION_RUN", sug.get("rule") or "sugestão pedida não é ordem de executar")
    if sug.get("missing") and named and re.search(rf"\b({named})\b", said) and re.search(sug["asks"], said, re.I) \
            and "Sugestão:" not in prose:  # pediu a ela a proposta: a proposta é dela, não do Mestre (don_asura T000108)
        rep.error("GIFT_SUGGESTION_MISSING", sug["missing"])
    aloud = voice.get("aloud") or {}
    others = _in_scene(c, turn) - {pid, c.meta.get("player_character")}  # sozinho, o PC fala com ela em voz alta à vontade
    if named and aloud and others and not re.search(aloud.get("allowed", r"(?!)"), str(turn.get("player_input") or ""), re.I):
        for para in re.split(r"\n\s*\n", prose):
            if para.strip().startswith("—") and re.search(rf"\b({named})\b\s*[,?!]", para):
                rep.error("SAGE_ALOUD", f"«{para.strip()[:90]}»: {aloud.get('rule')}")
    body = voice.get("never_body") or {}
    thing = "|".join(x for x in (body.get("thing"), named and rf"\b({named})\b") if x)
    for sent in re.split(r"(?<=[.!?…])\s+|\n", prose) if thing and body.get("place") else []:
        if re.search(thing, sent, re.I) and re.search(body["place"], sent, re.I):
            rep.error("SAGE_BODY", f"«{sent.strip()[:90]}»: {voice.get('body_rule')}")
    asks = rf"\b(pedir|pe[çc]a|perguntar|pergunte|mandar|mande|deixar|deixe)\b[^.]*\b({named})\b|\b({named}),"
    for opt in dict.fromkeys(menu):
        if named and re.search(asks, opt, re.I) and re.search(voice.get("menu_asks") or r"(?!)", opt, re.I):
            rep.error("SAGE_MENU", f"opção «{opt.strip()[:90]}»: {voice.get('menu_rule')}")
    _sage_style(c, trait, voice, prose, rep)


def _sage_style(c: Campaign, trait: dict, voice: dict, prose: str, rep: Report) -> None:
    """Avisos da atuação do estágio, na linha da fala dele (🧠 ou rótulo no começo): a fala longa (SAGE_LONG), o tratamento
    antes da hora (SAGE_ADDRESS) e o PC surpreendido por quem a dádiva sente (SAGE_SURPRISE). Leva 170, auditoria da
    don_asura T000106–T000129."""
    labels = voice.get("labels") or []
    said = [s.strip().lstrip("🧠").strip() for s in prose.splitlines()
            if s.strip().startswith("🧠") or any(s.strip().startswith(lb) for lb in labels)]
    st = R.gift_stage(c.universe, trait)
    short = (st[1].get("curta") if st else None) or {}
    pc = c.character(c.meta.get("player_character") or "") or {}
    far = st and st[1].get("tratamento_perto") and R.gift_address(c.universe, pc, trait) == st[1].get("tratamento")
    for line in said:
        body = next((line[len(lb):].strip() for lb in labels if line.startswith(lb)), line)
        n = len([x for x in re.split(r"(?<=[.!?…])\s+", body) if x.strip()])
        if short and n > int(short.get("frases") or 99) and len(body) > int(short.get("chars") or 0):
            rep.warn("SAGE_LONG", f"«{line[:90]}…» ({n} frases): {(voice.get('long') or {}).get('rule')}")
        if far and voice.get("address_words") and (m := re.search(voice["address_words"], line)):
            rep.warn("SAGE_ADDRESS", f"«{m.group(0)}» em «{line[:80]}»: {voice.get('address_rule')}")
    who = str((pc.get("profile") or {}).get("name") or "").split(" ")[0]
    if who and voice.get("never_surprise"):
        for sent in re.split(r"(?<=[.!?…])\s+|\n", prose):
            if re.search(rf"\b{re.escape(who)}\b\s+(\w+\s+){{0,2}}{voice['never_surprise']}", sent):
                rep.warn("SAGE_SURPRISE", f"«{sent.strip()[:90]}»: {voice.get('surprise_rule')}")


def _check_build(c: Campaign, turn: dict, rep: Report, in_scene: set) -> None:
    """NPC adulto que aparece pela primeira vez (criado no turno ou sem o 'stub') chega com o corpo vestido na ficha
    (profile.build; policies/content.md §2). Quem fica em scene.present o validate já cobra (BUILD_MISSING, uma vez, como o
    NPC_NO_TOPICS); aqui só quem passa pela prosa sem entrar na cena. Recado nº 13 do Designer."""
    first = {o["file"].rsplit("/", 1)[-1][:-5] for o in turn.get("state_changes", []) or []
             if str(o.get("file", "")).startswith("entities/characters/") and str(o.get("file", "")).endswith(".json")
             and (o.get("op") == "create" or str(o.get("path", "")) == "stub")}
    present = set(c.load("scene.json", {}).get("present") or [])
    for who in sorted(first):  # a ficha nasce desenhável: 2 marcas só dela (rules/narration.json#portrait; recado nº 31)
        ch = c.character(who) or {}
        if portrait_applies(c, ch) and (not marks_ok(ch) or same_family(c, ch)):  # sem exemplo literal: a Hilda copiou o dele (recado nº 38 C)
            rep.error("PORTRAIT_MARKS", f"{who}: NPC adulto nasce com profile.marks, 2 ou mais detalhes que só essa pessoa tem, "
                                        + (f"de famílias diferentes (as {len(ch['profile']['marks'])} são de {same_family(c, ch).replace('_', ' ')}); "
                                           if marks_ok(ch) else "de famílias diferentes, nenhuma obrigatória; ")
                                        + f"as menos usadas na mesa: {least_used(c, skip=who)} (rules/narration.json#portrait.trait_families)")
        if portrait_applies(c, ch):  # a imagem que domina a mesa avisa; a família acima de 1/4 recusa (recado nº 38 C6, nº 39 B1)
            for why in common_warnings(c, who, ch):
                (rep.error if why.startswith(FAMILY_WARNING) else rep.warn)(
                    "PORTRAIT_COMMON", f"{who}: {why}; varie, de outra família: {least_used(c, skip=who)} "
                                       f"(rules/narration.json#portrait.trait_families)")
            for code, why in chest_warnings(c, who, ch):
                rep.warn(code, f"{who}: {why} (rules/narration.json#portrait.chest; recado nº 39 B)")
        if portrait_applies(c, c.character(who) or {}) and not outfit_ok(c.character(who) or {}):  # na mesma volta das marcas
            rep.error("OUTFIT_MISSING", f"{who}: NPC adulto nasce com profile.outfit, o que veste agora (peças, material, cor, "
                                        f"comprimento e calçado: \"outfit\": \"avental de couro sobre vestido de lã parda até a canela; "
                                        f"tamancos\"); o appearance e o build ficam só com o corpo (rules/narration.json#portrait)")
        if body_missing(c, c.character(who) or {}):  # recado nº 36, na mesma volta: a NPC do gosto do PC nasce com o body
            rep.error("BODY_MISSING", f"{who} {body_missing(c, c.character(who) or {})}: NPC adulta de um sexo do "
                                      f"profile.desire.attracted_to do PC nasce com profile.body (pele, ventre, pelos; pele sem "
                                      f"marca também é resposta) e profile.chest {{shape, size, areolae, nipples}}: tamanho pela "
                                      f"régua, cor com referência, forma e relevo, o que fazem; o build fica vestido "
                                      f"(rules/narration.json#portrait.chest)")
    for who in sorted(in_scene - first - present):
        ch = c.character(who) or {}
        if portrait_applies(c, ch) and not marks_ok(ch):  # a ficha antiga cresce no turno em que a pessoa aparece
            rep.warn("PORTRAIT_MARKS", f"{who} aparece sem profile.marks: grave 2 detalhes que só essa pessoa tem, de famílias "
                                       f"diferentes (as menos usadas na mesa: {least_used(c, skip=who)}), e narre a reaparição pelo "
                                       f"que mudou (rules/narration.json#portrait.trait_families)")
        if portrait_applies(c, ch) and not outfit_ok(ch):  # recado nº 33: a migração é gradual, pela aparição
            rep.warn("OUTFIT_MISSING", f"{who} aparece sem profile.outfit: grave o que veste agora (peças, material, cor, "
                                       f"comprimento, calçado) e tire a roupa do appearance e do build (rules/narration.json#portrait)")
        if body_missing(c, ch):  # a ficha cresce no turno em que ela aparece; o build fica vestido
            rep.warn("BODY_MISSING", f"{who} aparece {body_missing(c, ch)}: grave o corpo sob a roupa (profile.body; profile.chest "
                                     f"com as quatro perguntas: tamanho pela régua, cor com referência, forma e relevo, o que "
                                     f"fazem) e tire-o do build (rules/narration.json#portrait.chest)")
    for who in sorted(first | (in_scene - present)):
        ch = c.character(who) or {}
        if portrait_applies(c, ch) and apparent_age_missing(c, ch):  # a ficha nova: recusa (recado nº 39 A)
            (rep.error if who in first else rep.warn)(
                "APPARENT_AGE_MISSING", f"{who} não tem profile.apparent_age, e a raça dele não envelhece como a humana: "
                                        f"grave a idade que o corpo mostra (número; a elfa de 120 com corpo de uns 25), e a "
                                        f"linha do NPC a diz (rules/narration.json#portrait)")
        if who in first and portrait_applies(c, ch) and str((ch.get("profile") or {}).get("build") or "").strip() and not height_of(ch.get("profile") or {}):
            rep.error("PORTRAIT_HEIGHT", f"{who}: o profile.build abre com a altura em metro (\"1,68 m, …\"); a linha do NPC a diz "
                                         f"(rules/narration.json#portrait.slots.corpo; recado nº 39 A)")
    for who in sorted(first & in_scene - present):
        ch = c.character(who) or {}
        if ch.get("kind") != "npc" or ch.get("monster") is not None or ch.get("stub") or (ch.get("profile") or {}).get("build"):
            continue
        if R.romance_eligible(c.universe, ch, c.age_of(ch))[0]:  # criança, corpo não adulto e raça de aparência infantil ficam fora
            rep.warn("BUILD_MISSING", f"{who} aparece pela primeira vez sem profile.build: a compleição e a proporção que se veem "
                                      f"vestido, uma linha (\"forte, ombros largos, cintura marcada sob o cinto\"), e a prosa a "
                                      f"usa (policies/content.md §2)")


def _check_race_said(c: Campaign, turn: dict, rep: Report, introduced: list[str]) -> None:
    """O NPC que o turno apresenta tem a raça dita na prosa (recado nº 19 do Designer; decisão do autor, 2026-11-03: "o Mestre
    tem que na descrição dizer a raça"). A raça mais comum da demografia do lugar pode ficar sem nome (decisão do autor, 2026-11-03:
    no histórico, 38 de 43 humanos de Ars apresentados sem "humano"). Sem a narração ainda, nada: o turn add cobra no lote que a traz."""
    from .oracle import common_race

    text, patron = turn.get("narrative") or "", _patron_id(c)
    where = c.load("scene.json", {}).get("location")
    for who in introduced if text else []:
        ch = c.character(who) or {}
        race = (ch.get("profile") or {}).get("race") or ""
        if ch.get("kind") != "npc" or ch.get("stub") or ch.get("monster") is not None or who == patron or c.universe.race(race) is None \
                or race == common_race(c, ch.get("location") or where):
            continue
        if not R.race_said(c.universe, race, text):
            rep.error("RACE_NOT_NARRATED", f"{who} ({ch['profile'].get('name')}) aparece pela primeira vez e a prosa não diz a raça: "
                                           f"diga-a na narrative ({', '.join(R.race_words(c.universe, race))}); a linha 💗 é mecânica, "
                                           f"não cena (rules/races.json#races.{race}.aliases)")


# "um curtidor, Otto" / "uma ama chamada Hilde": a prosa apresenta alguém novo pelo ofício
INTRO = re.compile(r"\b(?:um|uma)\s+((?:[a-zà-ÿ]{3,}\s+)?[a-zà-ÿ]{3,})(?:\s*,\s*|\s+chamad[oa]\s+)([A-ZÀ-Ý][\w-]+)")


def _check_name_clash(c: Campaign, turn: dict, rep: Report, acted: list[str]) -> None:
    """Achado dante_silbern T000087: o curtidor Otto entrou só na prosa, e o nome era do carroceiro npc_otto; o
    NAME_UNREGISTERED calou (o nome existe) e o engine casou o texto com o carroceiro. No histórico, o aviso por nome
    solto daria 84 turnos para 1 acerto; a apresentação pelo ofício dá 1 para 1.
    ponytail: só a forma 'um <ofício>, <Nome>' ou 'chamado <Nome>'; outra forma de apresentar passa."""
    hon = {w.lower() for w in c.universe.rules("narration").get("honorifics", {}).get("terms", [])}

    def given(p: dict) -> str:
        return next((w for w in (p.get("name") or "").split() if w.lower() not in hon), "")

    texts = [turn.get("narrative") or ""] + [f.get("statement") or "" for f in turn.get("facts") or []] \
        + [(k.get("item") or {}).get("belief") or "" for k in turn.get("knowledge_changes") or []]
    here = set(turn.get("mentions") or []) | set(acted) | set(c.load("scene.json", {}).get("present") or [])
    born = {given(o["value"].get("profile") or {}) for o in turn.get("state_changes") or []
            if o.get("op") == "create" and str(o.get("file", "")).startswith("entities/characters/") and isinstance(o.get("value"), dict)}
    warned = set()
    for m in INTRO.finditer("\n".join(texts)):
        name = m.group(2)
        if name in born or name in warned:
            continue
        for cid, ch in c.characters().items():
            p = ch.get("profile") or {}
            if ch.get("kind") == "npc" and cid not in here and given(p) == name:
                role = " ".join(re.split(r"[.;,]", p.get("background") or p.get("appearance") or "")[0].split()[:8])
                warned.add(name)
                rep.warn("NAME_CLASH", f"a prosa apresenta \"{m.group(0)}\" como alguém novo, mas {name} já é {cid} ({role}): se "
                                       f"é ele, ponha {cid} em mentions; se é outro, dê ficha a ele antes de narrar de novo, de "
                                       f"preferência com outro nome (o mesmo nome em duas fichas confunde o jogador e o engine)")
                break


def _check_mentions_and_content(c: Campaign, turn: dict, rep: Report) -> None:
    _check_beat(c, turn, rep)
    _check_skip_asked(c, turn, rep)
    _check_skip_past_desire(c, turn, rep)
    _check_skip_flows(c, turn, rep)
    # quem age ou vê em cena apareceu, com ou sem `set mentions`
    acted = [w for e in turn.get("events") or [] if not e.get("offscreen") for w in (e.get("actors") or []) + (e.get("witnesses") or [])
             if c.exists(f"agent_state/{w}.json")]
    # quem decide em cena também
    here = c.load("scene.json", {}).get("present") or []  # a cena do fim do turno (o _apply_scene já rodou)
    acted += [d.get("npc") for d in turn.get("npc_decisions") or [] if d.get("npc") in here and c.exists(f"agent_state/{d.get('npc')}.json")]
    # o patrono calado também: o nome dele na prosa é aparição (leva 45: na dante, 4 turnos sem
    # mentions; a scene.present não pegaria nenhum, e a lista parada esconderia o patrono que some da prosa)
    patron = _patron_id(c)
    if patron and c.exists(f"agent_state/{patron}.json") and _said(c, turn, patron)[1]:
        acted.append(patron)
    from .apply_npc import _appeared_before

    # a primeira aparição: sem last_appearance_turn e sem evento anterior (a ficha criada antes e vista agora também)
    # shortcut: NPC sem agent_state citado só na prosa de turnos antigos é cobrado de novo; se aparecer, gravar a aparição sem agent_state
    introduced = []
    for m in dict.fromkeys(list(turn.get("mentions", []) or []) + acted):
        if not c.entity_exists(m):
            rep.error("MENTION_UNREGISTERED", f"a narrativa cita '{m}', que não tem ficha: crie no mesmo turno "
                                              f"(op create {m} --from <ficha.json>) ou tire '{m}' de mentions")
            continue
        # rotação de elenco (SM §38): quem aparece em cena fica registrado
        rel = f"agent_state/{m}.json"
        if (c.character(m) or {}).get("kind") == "npc" and not _menu_only(c, turn, m) \
                and not (c.load(rel, {}) or {}).get("last_appearance_turn") and not _appeared_before(c, m, turn["turn"]):
            introduced.append(m)
        if c.exists(rel) and not _menu_only(c, turn, m):
            state = c.load_copy(rel)
            state["last_appearance_turn"] = turn["turn"]
            if any(e.get("blessing") and m in (e.get("actors") or []) for e in turn.get("events") or []):
                state["last_blessing_turn"] = turn["turn"]  # bênção dada ou oferecida (origins.json#patron.unasked_offer)
                state.pop("blessing_deferred", None)
            else:
                _patron_owes(c, turn, rep, m, state)
            c.stage(rel, state)
    _sage_voice(c, turn, rep)
    _sage_analysis(c, turn, rep)
    _sage_words(c, turn, rep)
    _check_build(c, turn, rep, set(turn.get("mentions", []) or []) | set(acted))
    _check_race_said(c, turn, rep, introduced)
    here = _in_scene(c, turn)  # quem aparece com o PC: apresentado e em cena com ele, não só citado (recado nº 39 A)
    from .jsonio import load_json  # quem já estava em cena antes do turno já apareceu: o scene.json do disco (o staged é o do fim)

    before = set((load_json(c.root / "scene.json") if (c.root / "scene.json").exists() else {}).get("present") or [])
    looks = [m for m in introduced if m in here and m not in before] if c.meta.get("player_character") in here else []
    check_roll_lines(c, turn, rep, looks)  # 💗 💞 🌹 chegam ao jogador (achado dante T000252; recado nº 39 I)
    check_first_look(c, turn, rep, looks)  # idade, altura e o peito na primeira aparição (recado nº 39 A)
    check_pc_speech(c, turn, rep)  # a fala que o jogador deu vai em travessão (don_asura T000008)
    check_pc_silent_menu(c, turn, rep)
    check_angle_quotes(c, turn, rep)
    if _play_turn(turn):
        check_copy(c, turn, rep)  # o corpo reescrito a cada cena, sem a ficha nem a última cena (recado nº 40 B)
    from .narration import name_vocab, unregistered_names

    names = unregistered_names(turn.get("narrative") or "", name_vocab(c)) if turn.get("narrative") else []
    if names:
        rep.warn("NAME_UNREGISTERED", f"a narrativa cita {', '.join(names)} sem ficha, local, facção nem cânone: registre "
                                      f"(ou ponha o alias na ficha) antes de narrar de novo")
    _check_name_clash(c, turn, rep, acted)
    _check_copy_threat(c, turn, rep)
    flags = set(turn.get("content_flags") or [])
    if "violencia_sexual" in flags:
        _check_offscreen_violence(c, turn, rep, flags)
    _check_exposure_flagged(c, turn, rep, flags)
    _check_romance_flag(c, turn, rep, flags)
    check_nipple_prose(c, turn, rep, flags)  # mamilo é mamilo, com cor, nunca só «ponta» (don_asura T000009)
    desire = flags & {"romance", "intimidade", "sexual", "nudez"}
    if desire or "exposicao" in flags:  # o corpo à mostra em parte também passa pela trava de idade e corpo (recado nº 36)
        intent = turn.get("intent") or {}
        people = [intent.get("actor")] + list(intent.get("targets") or []) + list(turn.get("content_participants") or [])
        exposed = set(people if turn.get("exposed") is None else turn["exposed"])  # quem se despe neste beat; sem a lista, todos
        people += sorted(exposed - set(people))  # quem se expõe passa pela trava de idade, alvo ou não (recado nº 36)
        for who in dict.fromkeys(filter(None, people)):
            ch = c.character(who)
            if ch is None:
                continue
            ok, why = R.romance_eligible(c.universe, ch, c.age_of(ch))
            if not ok:
                rep.error("CONTENT_POLICY", f"{'conteúdo romântico' if desire else 'corpo exposto'} com {who}: {why} (policies/content.md)")
                continue
            kin = R.kin_of_pc(c.universe, ch)
            if desire and kin and c.meta.get("player_character") in people:
                rep.error("CONTENT_KIN", f"{who} é {kin} do PC: com ele, só família (rules/social.json#kinship; o autor libera "
                                         f"por meta.retcon com profile.kin_romance)")
                continue
            prof = ch.get("profile") or {}
            if ch.get("kind") != "npc":
                continue
            if not desire:  # a blusa molhada na chuva: idade e corpo, sem vínculo (não é cena de desejo)
                if who in exposed and not prof.get("body"):
                    rep.error("BODY_UNDESCRIBED", f"{who} fica exposto(a) em cena sem profile.body: grave o corpo sob a roupa "
                                                  f"no mesmo turno e narre a parte que aparece a partir dele (policies/content.md §2)")
                continue
            # o corpo exposto e o íntimo vivem na ficha antes da prosa (content.md §2, narration.md §5)
            # o beat do ato despe: 'sexual' cobra o corpo como 'nudez' (decisão do autor, 2026-10-22; o T000067 escapou)
            if flags & {"nudez", "sexual"} and who in exposed and not prof.get("body"):
                rep.error("BODY_UNDESCRIBED", f"{who} fica nu em cena sem profile.body: grave o corpo concreto (forma, tamanho, "
                                              f"textura, marcas) no mesmo turno e narre a partir dele (policies/content.md §2)")
            if flags & {"intimidade", "sexual"} and bond_with_pc(c, who) is None:
                rep.warn("BOND_UNRECORDED", f"cena íntima com {who} sem aresta com o PC em relationships/: grave o nível HONESTO que as "
                                            f"cenas construíram, com history; serviço pago não sobe vínculo, e 0 (conhecido, sem romance) "
                                            f"é registro válido (rules/social.json#bond_rules)")
            if flags & {"intimidade", "sexual"} and not prof.get("intimate"):
                rep.warn("INTIMATE_UNDEFINED", f"{who} sem profile.intimate: como essa pessoa é no íntimo, uma linha concreta que "
                                               f"muda o comportamento dela em cena e evolui com a história (policies/npc_conduct.md, 'NPC de vínculo')")
            # quem está na cena com desejo (os participantes; sem a lista, os alvos) grava o que quer, não só que escolheu
            # (decisão do autor, 2026-10-22: no T000065–T000067, Nayra e Bettina só escolhiam; Monsterhearts e BG3: o desejo é do NPC)
            # a op no agent_state vale como o --agent-state da decisão (giraud_ashton T000014: o aviso seguia com as intenções gravadas)
            if who in (turn.get("content_participants") or intent.get("targets") or []) and "intentions" not in (
                    next((d for d in turn.get("npc_decisions") or [] if d.get("npc") == who), {}).get("agent_state") or {}) \
                    and not any(o.get("file") == f"agent_state/{who}.json" and str(o.get("path") or "").startswith("intentions")
                                for o in turn.get("state_changes") or []):
                rep.warn("DESIRE_SILENT", f"{who} está na cena com desejo sem dizer o que quer: grave na decisão dele(a) "
                                          f"--agent-state '{{\"intentions\": [\"…\"]}}' ou op set agent_state/{who} intentions "
                                          f"(provocar, pedir, recuar, o que quer do PC) e narre a partir disso (policies/content.md §1.1)")


def _check_copy_threat(c: Campaign, turn: dict, rep: Report) -> None:
    """Achado giraud_ashton T000003/T000018: a sessão zero pôs «cópias piratas» do livro do PC num fio e o menu ofereceu caçar
    o pirata. Com PC reencarnado, cópia que divide a procura em fio, rumor, evento ou menu é aviso (COPY_THREAT): a obra dele
    ninguém replica; imitação pior é fato e não entra na lista (rules/domain.json#investment.inovacao.copy_words)."""
    words = (((c.universe.rules("domain").get("investment") or {}).get("inovacao") or {}).get("copy_words")) or []
    pc = c.character(c.meta.get("player_character")) or {}
    if not words or (pc.get("profile") or {}).get("origin") != "reincarnated":
        return
    values = [o.get("value") for o in turn.get("state_changes") or []]  # o valor gravado; o reason pode citar a regra («sem cópia pirata»)
    text = R.fold(json.dumps([turn.get("menu"), turn.get("rumors"), turn.get("events"), values], ensure_ascii=False))
    hit = re.search(rf"\b(?:{'|'.join(re.escape(R.fold(w)) for w in words)})", text)
    if hit:
        rep.warn("COPY_THREAT", f"«{hit.group()}…» no fio, rumor, evento ou menu: o que o reencarnado trouxe ou escreveu (livro, arte, "
                                f"produto, método) ninguém replica nem vende em concorrência; o nativo faz no máximo imitação pior, "
                                f"que não divide a procura (rules/domain.json#investment.inovacao.copy)")


def _check_exposure_flagged(c: Campaign, turn: dict, rep: Report, flags: set) -> None:
    """A prosa que mostra aréola, mamilo ou seios nus vem com a flag do corpo à mostra: sem ela, a trava de idade não confere
    quem está exposto (recado nº 36; dante T000218, a blusa molhada com content_flags []). A lista é estreita
    (rules/narration.json#scene_altitude.exposure_words): nas duas mesas, 1 turno sem flag, 0 falso; a larga dava 10 falsos em 11."""
    intent = turn.get("intent") or {}
    if "exposicao" in flags and not (turn.get("exposed") or intent.get("targets") or turn.get("content_participants")):
        rep.error("EXPOSURE_UNFLAGGED", "content_flags exposicao sem quem se expõe: liste em exposed (ou em intent.targets), e a "
                                        "trava de idade e o profile.body conferem cada um (rules/narration.json#scene_altitude.exposure_words)")
    words = (c.universe.rules("narration").get("scene_altitude") or {}).get("exposure_words") or []
    if not words or flags & {"nudez", "exposicao", "sexual", "intimidade"} or \
            (intent.get("type") or "").startswith("meta."):
        return
    seen = sorted({m.group(0).lower() for m in re.finditer(rf"\b(?:{'|'.join(map(re.escape, words))})\w*", turn.get("narrative") or "", re.I)})
    if seen:
        rep.error("EXPOSURE_UNFLAGGED", f"a prosa mostra {', '.join(seen)} sem content_flags nudez, exposicao, sexual ou intimidade: "
                                        f"o corpo à mostra em parte (pano molhado ou transparente, roupa rasgada) é 'exposicao', "
                                        f"que confere a idade e o profile.body de quem fica exposto (exposed) "
                                        f"(rules/narration.json#scene_altitude.exposure_words)")


def check_nipple_prose(c: Campaign, turn: dict, rep: Report, flags: set) -> None:
    """O autor (don_asura T000009: «pontas grossas» não é descrição de mamilo; saiu duas vezes): no corpo à mostra, a «ponta»
    junto do seio ou da aréola sem nomear mamilo nem bico recusa (NIPPLE_AS_TIP); no corpo nu, o mamilo e a aréola nomeados
    levam cada um a sua cor, ao menos uma vez (NIPPLE_UNDESCRIBED; giraud_ashton T000014: a cor da aréola passava pelo mamilo).
    A cor é da parte nomeada antes dela na janela, e também da seguinte quando a liga «da», «das», «como as» («rosado das
    aréolas»). O resto (tamanho, tipo, sensibilidade) vem da ficha (rules/narration.json#scene_altitude.nipple).
    shortcut: dono da cor por proximidade, não por sintaxe; troque por análise de frase se o falso positivo aparecer."""
    cfg = (c.universe.rules("narration").get("scene_altitude") or {}).get("nipple") or {}
    text = str(turn.get("narrative") or "")
    if not cfg or not text or not flags & {"nudez", "exposicao", "sexual", "intimidade"}:
        return
    low, win = R.fold(text), int(cfg.get("window", 160))
    named = [m.start() for m in re.finditer(r"\bmamil|\bbicos?\b", low)]
    near = [R.fold(w) for w in cfg.get("near_words") or []]
    tips = [m.start() for m in re.finditer(rf"\b(?:{'|'.join(map(re.escape, cfg.get('tip_words') or []))})\b", low)]
    if not named and any(any(w in low[max(0, i - win):i + win] for w in near) for i in tips):
        rep.error("NIPPLE_AS_TIP", "a prosa chama o mamilo de «ponta»: nomeie mamilo ou bico, com a cor, o tamanho, o tipo, o "
                                   "que faz ao endurecer e a sensibilidade da ficha (rules/narration.json#scene_altitude.nipple)")
    if not flags & {"nudez", "sexual", "intimidade"}:
        return
    color = re.compile(rf"\b(?:{'|'.join(re.escape(R.fold(w)) for w in cfg.get('color_stems') or [])})[\w-]*")  # início de palavra: «grossos» não é «ros»
    parts = [(m.start(), "aréola" if m.group().startswith("a") else "mamilo")
             for m in re.finditer(r"\bmamil|\bbicos?\b|\bau?reol", low)]
    colored = set()
    for m in color.finditer(low):
        before = [p for p in parts if m.start() - win <= p[0] < m.start()]
        after = next((p for p in parts if p[0] >= m.end()), None)
        if before:
            colored.add(before[-1][1])
        if after and re.fullmatch(r"\s+(?:d[aoe]s?|como(?: [ao]s?)?)\s+(?:\w+\s+)?", low[m.end():after[0]]):
            colored.add(after[1])
    missing = sorted({k for _, k in parts} - colored)
    if missing:
        rep.error("NIPPLE_UNDESCRIBED", f"o corpo nu mostra {' e '.join(missing)} sem a cor: cada um com a sua, da ficha, ao menos "
                                        f"uma vez, e da ficha o tamanho, o tipo e o que faz ao endurecer "
                                        f"(rules/narration.json#scene_altitude.nipple)")


def _has_line(text: str, mark: str, *words: str) -> bool:
    """Uma linha da narração que começa com a marca (crase, citação ou negrito antes valem) e traz as palavras."""
    return any(ln.lstrip(" `>*-_").startswith(mark) and all(w in ln for w in words) for ln in (text or "").splitlines())


def bond_changes(c: Campaign, originals: dict) -> list[tuple[tuple[str, str, str], str]]:
    """Os vínculos de NPC para o PC que mudaram no lote: ((primeiro nome, nível de, nível para), a linha 🤝 pronta). A aresta
    nova não é mudança."""
    pc, levels = c.meta.get("player_character"), c.universe.rules("social").get("bond_levels") or {}
    out = []
    for rel, before in sorted(originals.items()):
        if not rel.startswith("relationships/") or not isinstance(before, dict):
            continue
        old = next((e.get("bond") for e in before.get("edges") or [] if e.get("to") == pc), None)
        new = next((e.get("bond") for e in (c.load(rel, {}) or {}).get("edges") or [] if e.get("to") == pc), None)
        if isinstance(old, int) and isinstance(new, int) and old != new and 0 <= new <= 5:  # fora de 0–5 é do POST_STATE
            npc = rel.rsplit("/", 1)[-1].removesuffix(".json")
            first = (((c.character(npc) or {}).get("profile") or {}).get("name") or npc).split()[0]
            de, para = str(levels.get(str(old), old)), str(levels.get(str(new), new))
            out.append(((first, de, para), f"🤝 {first}: {de} → {para}"))
    return out


def _rewritten(old, new) -> bool:
    """O valor que já existia mudou; o vazio que se preenche (o retrato que se completa antes de narrar) não conta."""
    if isinstance(old, dict) and isinstance(new, dict):
        return any(_rewritten(v, new.get(k)) for k, v in old.items())
    return bool(old) and old != new


def sheet_changes(c: Campaign, originals: dict) -> list[tuple[str, str]]:
    """Os campos da ficha de NPC que mudaram no lote (rules/social.json#sheet_change_line.fields): (primeiro nome, a linha 🌱
    pronta). Ficha nova não é mudança (Demiurgus T-024: o jogador acompanha a NPC que muda, autor 2026-11-27)."""
    rule = c.universe.rules("social").get("sheet_change_line") or {}
    fields, mark = rule.get("fields") or {}, rule.get("mark") or "🌱"
    out = []
    for rel, before in sorted(originals.items()):
        if not rel.startswith("entities/characters/") or not isinstance(before, dict) or before.get("kind") != "npc":
            continue
        old, new = before.get("profile") or {}, ((c.load(rel, {}) or {}).get("profile") or {})
        moved = [label for f, label in fields.items() if _rewritten(old.get(f), new.get(f))]
        if moved:
            first = str(new.get("name") or rel.rsplit("/", 1)[-1].removesuffix(".json")).split()[0]
            out.append((first, f"{mark} {first} · {', '.join(moved)}: <o que mudou nela, numa frase>"))
    return out


def fame_changes(c: Campaign, originals: dict) -> list[tuple[str, str]]:
    """As regiões cuja fama mudou no lote (rules/social.json#fame_line): (a palavra que a linha traz, a linha 📈 pronta)."""
    if "world/fame.json" not in originals:
        return []
    from .domain import fame_records

    mark = (c.universe.rules("social").get("fame_line") or {}).get("mark") or "📈"
    before = {(n, loc): r or {} for n, loc, r in fame_records(originals["world/fame.json"] or {})}
    out = []
    for name, loc, rec in fame_records(c.load("world/fame.json", {}) or {}):
        old, rec = before.get((name, loc), {}), rec or {}
        parts = [f"{k} {old.get(k, '—')} → {rec[k]}" for k in ("renome", "reputacao") if rec.get(k) is not None and rec[k] != old.get(k)]
        parts += [f"epíteto *{e}*" for e in rec.get("epithets") or [] if e not in (old.get("epithets") or [])]  # sem «»: ANGLE_QUOTES (SL-71)
        if parts:
            word = str((c.location(loc) or {}).get("name") or loc)  # o nome inteiro: «O mundo» virava «O» (SL-71)
            out.append((word, f"{mark} {word}{f' (como {name})' if name else ''} · {' · '.join(parts)}: <o que o mundo ouviu, numa frase>"))
    return out


def check_consequence_lines(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """A consequência mecânica numa linha no ponto da prosa (policies/narration.md §6.3), conferida para o vínculo que muda e o
    feitiço do PC com custo (recado nº 37 A, decisão do autor de 2026-11-08). Medido: klein 6 subidas de vínculo em turno de
    jogo e 0 linhas; casts do PC sem o 💧, dante 7 de 18 turnos, klein 3 de 11. O NPC que lança não pede linha: a mana dele
    não é recurso do jogador (nas duas mesas, 0 turnos com cast só de NPC). O turno meta (a revisão do /salvar) não tem prosa:
    o 🤝 sai como aviso, para o fechamento mostrá-lo (rpg-end-session, passo 6)."""
    itype = str((turn.get("intent") or {}).get("type") or "")
    if itype.startswith("creation."):
        return
    bonds = bond_changes(c, originals)
    sheets = sheet_changes(c, originals)
    fames = fame_changes(c, originals)
    if itype.startswith("meta."):
        for _, line in bonds + sheets + fames:
            rep.warn("BOND_CHANGED", f"{line}: o jogador não viu; mostre-a no fechamento (rpg-end-session, passo 6)")
        return
    text = turn.get("narrative") or ""
    mark = (c.universe.rules("social").get("sheet_change_line") or {}).get("mark") or "🌱"
    for first, line in sheets if text else []:  # skip e tick também: o tempo é quando o caráter anda
        if not _has_line(text, mark, first):
            rep.error("CONSEQUENCE_LINE", f"a ficha da NPC mudou e a narração não mostra: ponha «{line}» no ponto da prosa em que "
                                          f"ela muda, para o jogador acompanhar (rules/social.json#sheet_change_line)")
    for word, line in fames if text else []:  # DEV-20261210-SL-70: a fama subia calada e o jogador tinha de pedir
        if not _has_line(text, (c.universe.rules("social").get("fame_line") or {}).get("mark") or "📈", word):
            rep.error("FAME_LINE", f"a fama mudou e a narração não mostra: ponha «{line}» no ponto da prosa em que a notícia chega "
                                   f"(rules/social.json#fame_line)")
    from .domain import treasury_line  # a 🏛️ do domínio que nasce ou fecha a estação (recado nº 39 F)

    doms = {str(o.get("file")).rsplit("/", 1)[-1].removesuffix(".json") for o in turn.get("state_changes") or []
            if o.get("op") == "create" and str(o.get("file") or "").startswith("world/domains/")}
    doms |= {r.get("domain") for r in turn.get("domain_seasons") or [] if r.get("domain")}
    for did in sorted(doms) if text else []:
        d = c.load(f"world/domains/{did}.json", {}) or {}
        if not _has_line(text, "🏛️", str(d.get("nome") or did).split()[0]):
            rep.error("CONSEQUENCE_LINE", f"o domínio nasceu ou fechou a estação e a narração não tem a conta: ponha «{treasury_line(d)}» "
                                          f"no ponto da prosa (policies/narration.md §6.3; recado nº 39 F)")
    if not text or itype.startswith("world."):
        return
    for words, line in bonds:  # os dois níveis pelo nome das regras: «afinidade → próximo» passava (DON-20261118-01)
        if not _has_line(text, "🤝", *words):
            rep.error("CONSEQUENCE_LINE", f"o vínculo mudou e a narração não tem a linha com os níveis das regras: ponha «{line}» "
                                          f"no ponto da prosa em que muda (policies/narration.md §6.3)")
    pc = c.meta.get("player_character")
    casts = [x for x in turn.get("casts") or [] if x.get("caster") == pc and (x.get("cost") or 0) > 0]
    if casts and not _has_line(text, "💧"):
        res = c.universe.resource["label"]
        rep.error("CONSEQUENCE_LINE", f"feitiço com custo e a narração sem a linha da {res}: ponha «💧 {res} {casts[0].get('mana_before')} → "
                                      f"{int(casts[0].get('mana_before') or 0) - sum(int(x.get('cost') or 0) for x in casts)}» no ponto da prosa em que ele sai (policies/narration.md §6.3)")


def check_taste_word(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """O rótulo do gosto do PC (profile.desire.taste_words) volta, contra a repetição (recado nº 38 A; o nº 37 D o proibia, e o
    autor queria variedade): na ficha de outro, só ao lado da forma; na prosa, uma vez por pessoa no trecho (engine/portrait.py)."""
    from .oracle import pc_desire
    from .portrait import check_taste

    desire = pc_desire(c) or {}
    words = [str(w).lower() for w in desire.get("taste_words") or [] if str(w).strip()]
    if not words or str((turn.get("intent") or {}).get("type") or "").startswith("meta.retcon"):
        return
    check_taste(c, turn, rep, originals, words, desire.get("attracted_to") or [])


def dna_list(c: Campaign, title: str) -> list[str]:
    """Os itens ('- x') de uma seção '## <title>' de memory/narration_dna.md."""
    dna = c.root / "memory/narration_dna.md"
    part = re.split(rf"(?im)^##\s*{re.escape(title)}\s*$", dna.read_text(encoding="utf-8"), maxsplit=1) if dna.exists() else []
    return [m.strip() for m in re.findall(r"(?m)^-\s*(.+)$", re.split(r"(?m)^##\s", part[1], maxsplit=1)[0])] if len(part) == 2 else []


PC_NEVER = "Nunca na boca do PC"


def check_pc_never(c: Campaign, turn: dict, rep: Report) -> None:
    """A palavra que o jogador proibiu na fala do PC (DNA, '## Nunca na boca do PC': '- tio — o porquê, o turno') não volta
    na fala sugerida do menu (o trecho depois do travessão); achado DEV-20261202-SL-35, klein T000095, T000096 e T000101:
    a DNA guardou 'coroa, nunca tio' presa ao Kang e o menu pôs 'tio' no Gu Man-sik e 'tia' na Sun-hee."""
    words = [R.fold(w.split(" — ")[0].split(" (")[0]).strip().lower() for w in dna_list(c, PC_NEVER)]
    for i, option in enumerate((turn.get("menu") or {}).get("options") or [], 1):
        speech = str(option).split("—", 1)  # a fala sugerida vem depois do travessão (o fold o apaga)
        said = R.fold(speech[1]).lower() if len(speech) == 2 else ""
        hit = [w for w in words if w and re.search(rf"\b{re.escape(w)}\b", said)]
        if hit:
            rep.error("PC_WORD_NEVER", f"menu {i}: «{hit[0]}» na fala do PC, e o jogador a proibiu (memory/narration_dna.md, "
                                       f"'## {PC_NEVER}'; o alcance é o do porquê dele, não a pessoa de quando ele corrigiu): "
                                       f"troque pela palavra que a DNA dá")


def tic_phrases(c: Campaign) -> list[str]:
    """As muletas da prosa (rules/narration.json#prose_tics) e as da mesa (memory/narration_dna.md, '## Muletas')."""
    rule = c.universe.rules("narration").get("prose_tics") or {}
    own = [p.lower() for p in dna_list(c, "muletas")]
    return list(dict.fromkeys([str(p).lower() for p in rule.get("phrases") or []] + own))


def check_prose_tics(c: Campaign, turn: dict, rep: Report) -> None:
    """A frase de sempre na prosa (rules/narration.json#prose_tics; auditoria don_asura T000106–T000130: «devagar» em todas)."""
    from .world import scene_turns

    rule = c.universe.rules("narration").get("prose_tics") or {}
    text = str(turn.get("narrative") or "").lower()
    kind = str((turn.get("intent") or {}).get("type") or "")
    if not rule or not text or kind.startswith(("meta.", "creation.", "world.")):
        return
    window = int(rule.get("window", 4))
    before = [str(t.get("narrative") or "").lower() for t in scene_turns(c)[:window]]
    hits = []
    for p in tic_phrases(c):
        n = len(re.findall(rf"\b{re.escape(p)}\b", text))
        seen = sum(bool(re.search(rf"\b{re.escape(p)}\b", b)) for b in before)
        if n and (seen >= int(rule.get("in", 3)) or n > int(rule.get("per_turn", 2))):
            hits.append(f"«{p}» {n}× aqui e em {seen} dos {len(before)} turnos antes")
    if hits:
        rep.warn("PROSE_TIC", "muleta da prosa: " + "; ".join(hits) + ": troque o gesto, mostre a coisa ou corte "
                                                                      "(rules/narration.json#prose_tics)")


BODY_TEXT = ("build", "body", "outfit")


def _body_text(prof: dict) -> str:
    chest = prof.get("chest") if isinstance(prof.get("chest"), dict) else {}
    return R.fold(" ".join([str(prof.get(k) or "") for k in BODY_TEXT] + [str(v or "") for v in chest.values()]))


def _in_scene(c: Campaign, turn: dict) -> set[str]:
    """Quem está na cena do turno: o scene.present (do turno ou o gravado) e as fichas que o turno cria."""
    return set((turn.get("scene") or {}).get("present") or c.load("scene.json", {}).get("present") or []) \
        | {str(o.get("file")).rsplit("/", 1)[-1].removesuffix(".json") for o in turn.get("state_changes") or []
           if o.get("op") == "create" and str(o.get("file") or "").startswith("entities/characters/")}


SPEECH_WORD = re.compile(r"[^\W\d_]{4,}")
# nome depois de preposição é complemento, não vocativo («o baú de Erik, alinhando», «avanço até Erik, seguro-o»; leva E LE-01);
# «como» é o nome dado («extrair o Sineiro como Badalo, o Sineiro», DEV-20261210-NR-02: nas 5 mesas, só essa entrada muda)
NAME_PREP = {"a", "à", "ao", "até", "com", "como", "contra", "da", "de", "do", "em", "entre", "na", "no", "o", "para", "pela", "pelo",
             "por", "pra", "sem", "sobre"}


def _vocative(text: str, name: str) -> bool:
    if re.search(rf",\s*{re.escape(name)}\b", text):
        return True
    for m in re.finditer(rf"\b{re.escape(name)}\s*[,?]", text):
        before = re.findall(r"[^\W\d_]+", text[:m.start()])
        if not before or before[-1].lower() not in NAME_PREP:
            return True
    return False


def check_pc_speech(c: Campaign, turn: dict, rep: Report) -> None:
    """Fala declarada = discurso direto (policies/narration.md §1; o autor, don_asura T000008: «Don deveria conversar, não
    você dizer que ele ditou, ele fez a piada»). A entrada com fala (aspas, travessão, ou o nome de alguém da mesa em
    vocativo: «Bom dia, Mila.», «né Mila?») pede na prosa um parágrafo de travessão com 2+ palavras dela, fora os nomes.
    shortcut: vocativo pela vírgula ou «?» junto do nome; fala sem nome nem aspas passa, troque por marca na entrada se
    escapar de novo."""
    said_text = str(turn.get("player_input") or "")
    if not _play_turn(turn) or not said_text.strip():
        return
    pid = _patron_id(c) if ((c.meta.get("config") or {}).get("patron") or {}).get("gift") else None
    words = {cid: set(re.findall(r"[^\W\d_]{3,}", str((ch.get("profile") or {}).get("name") or ""))) for cid, ch in c.characters().items()}
    pc = c.meta.get("player_character")
    # o nome do próprio PC é a 3ª pessoa do jogador («No meio do caminho, Giraud compra»), nunca vocativo (DEV-20261122-07)
    # e falar com a dádiva viva é pensamento, não fala (SAGE_ALOUD)
    names = set().union(*[w for cid, w in words.items() if cid not in (pid, pc)])
    # a tropa (rules/combat.json#troops, só no SL) tem nome comum: «os cinco redeiros, mortos…» não é vocativo (DEV-20261208-SL-55)
    people = set().union(*[w for cid, w in words.items() if cid not in (pid, pc) and not isinstance(c.character(cid).get("troop"), dict)])
    vocative = any(_vocative(said_text, n) for n in people)
    if not (vocative or re.search(r"[«»\"“”]|^\s*—", said_text, re.M)):
        check_said_by_verb(c, turn, rep, names | words.get(pc, set()) | (words.get(pid, set()) if pid else set()))
        return
    said = {w.lower() for w in SPEECH_WORD.findall(said_text)} - {n.lower() for n in names | words.get(pc, set())}
    blocks = [b.strip() for b in re.split(r"\n\s*\n", str(turn.get("narrative") or ""))]
    spoken = {w.lower() for b in blocks if b.startswith("—") for w in SPEECH_WORD.findall(b)}
    if len(said) >= 2 and len(said & spoken) < 2:
        rep.error("PC_SPEECH_INDIRECT", "o jogador deu fala ao PC e a prosa não a traz em travessão: o PC diz, em parágrafo próprio "
                                        "(— …), as palavras do jogador, nunca em resumo («ele agradece», «ele faz a piada») "
                                        "(policies/narration.md §1)")


# a intenção de fala sem a fala (DEV-20261123-03, giraud T000039: «avisar o Lukas que o volume 5 saiu»); medido em 2026-11-23:
# 138 entradas com verbo de fala nas mesas, 2 recusas (as duas eram resumo), Elo e bilhete passam
SPEECH_VERB = re.compile(r"(?<!sem )(?<!antes de )\b(?:avis(?:ar|o)|agradec(?:er|o)|agradeço|pergunt(?:ar|o)|dizer|digo|"
                         r"fal(?:ar|o) (?:com|para|pra|a|ao|à)|respond(?:er|o)|explic(?:ar|o)|elogi(?:ar|o)|cumpriment(?:ar|o)|"
                         r"promet(?:er|o)|propor|proponho|convid(?:ar|o)|mand(?:ar|o) (?:dizer|avisar|falar))\b(?P<msg>[^.;!?\n]*)",
                         re.I)
OOC_PART = re.compile(r"\[[^\]]*OOC[^\]]*\]|\([^)]*OOC[^)]*\)|OOC:?.*", re.I | re.S)
MSG_SKIP = {"para", "pela", "pelo", "onde", "como", "dela", "dele", "quem", "quando"}
ACTION_AFTER = re.compile(r"\s+e\s+(?=[^\W\d_]*(?:ar|er|ir|or)\b)", re.I)


def speech_intent(player_input: str) -> re.Match | None:
    """O verbo de fala na entrada do jogador, sem aspas nem travessão (o OOC não conta)."""
    text = OOC_PART.sub("", str(player_input or ""))
    return None if re.search(r"[«»\"“”]|—", text) else SPEECH_VERB.search(text)


def check_said_by_verb(c: Campaign, turn: dict, rep: Report, names: set[str]) -> None:
    """Só a intenção de fala («agradecer a Mara», «avisar o Lukas que…») também é fala: o PC a diz em travessão, numa
    frase mínima (policies/narration.md §1). Recusa quando não há fala nenhuma na prosa (travessão, bilhete, pensamento
    pelo Elo com o nome do PC) ou quando o recado do jogador sai contado num parágrafo de prosa («O recado sai curto: …»).
    shortcut: o recado se mede por palavras de 4+ letras; fala parafraseada que repete o recado na prosa escapa."""
    m = speech_intent(turn.get("player_input") or "")
    if not m:
        return
    if pid := _patron_id(c):  # pedir à dádiva viva é pensamento (SAGE_ALOUD), não travessão
        if any(re.search(rf"\b{re.escape(w)}\b", m.group(0)) for w in _sheet_words(c, pid)):
            return
    blocks = [b.strip() for b in re.split(r"\n\s*\n", str(turn.get("narrative") or "")) if b.strip()]
    pc_words = _sheet_words(c, c.meta.get("player_character") or "")
    spoken = any(b.startswith(("—", ">")) or (re.search(r"\*[^*\n]{3,}\*", b) and any(w in b for w in pc_words)) for b in blocks)
    words = lambda s: {w.lower() for w in re.findall(r"[^\W_]{4,}", s)}  # noqa: E731
    # o recado acaba no «e <infinitivo>»: «responder à Ji-na e ir ao posto assinar» é fala e ação (DEV-20261210-NR-01)
    # shortcut: substantivo em -ar/-er/-ir/-or logo depois do «e» («e amor») corta o recado; troque por lista de verbos se morder
    msg = words(ACTION_AFTER.split(m.group("msg"), 1)[0]) - MSG_SKIP - {n.lower() for n in names}
    prose = [re.sub(r"\*[^*]+\*", "", b) for b in blocks if not b.startswith(("—", ">")) and not PROCEDURE.match(b)]
    told = next((b for b in prose if len(msg) >= 3 and len(msg & words(b)) >= 0.6 * len(msg)), None)
    if not spoken or told:
        rep.error("PC_SPEECH_INDIRECT", f"a entrada tem fala do PC («{m.group(0).strip()}») e a prosa "
                                        + (f"a conta em resumo no parágrafo «{told[:80]}…» ({', '.join(sorted(msg & words(told)))})"
                                           if told else "não a traz (nenhum parágrafo em — …)")
                                        + ": o PC a diz em travessão, na voz dele, numa frase mínima, sem fato que o jogador "
                                          "não declarou (policies/narration.md §1)")


def _sheet_words(c: Campaign, cid: str) -> set[str]:
    p = ((c.characters().get(cid) or {}).get("profile") or {}) if cid else {}
    return {w for n in [p.get("name") or "", *(p.get("aliases") or [])] for w in re.findall(r"[^\W\d_]{3,}", str(n))}


SPEAKS_LAST = 3  # um NPC fala nos 3 últimos parágrafos de cena: a vez é do PC


def check_pc_silent_menu(c: Campaign, turn: dict, rep: Report) -> None:
    """Falar com um mudo (o autor, giraud T000040; DEV-20261123-03): o NPC fala com o PC no fim do turno, o jogador não deu
    fala e o menu não traz nenhuma com a fala escrita. A prosa não inventa a fala (§1); o menu a oferece. Aviso: medido em
    2026-11-23, 62 de 431 turnos de jogo (14%)."""
    t = str((turn.get("intent") or {}).get("type") or "")
    options = [str(o) for o in ((turn.get("menu") or {}).get("options") or [])]
    if not _play_turn(turn) or t.startswith(("combat.", "creation.", "world.")) or not options:
        return
    said = str(turn.get("player_input") or "")
    if re.search(r"[«»\"“”]|—", said) or speech_intent(said):
        return
    blocks = [b.strip() for b in re.split(r"\n\s*\n", str(turn.get("narrative") or "")) if b.strip()]
    scene = [b for b in blocks if not b.startswith("*") and not PROCEDURE.match(b)]
    if any(b.startswith("—") for b in scene[-SPEAKS_LAST:]) and not any(re.search(r"—|[«“\"]", o) for o in options):
        rep.warn("PC_SILENT_MENU", "um NPC fala com o PC no fim do turno e o menu não traz fala dele: uma opção com a fala "
                                   "escrita, na voz dele (policies/narration.md §1), para o jogador escolher ou trocar")


ANGLE = re.compile(r"[«»]")
# o cabeçalho 📍/🕰️/📅 é procedimento, nunca o recado contado (DEV-20261125-01)
PROCEDURE = re.compile(r"^\s*`?(📍|📅|💧|🎲|🔮|⚙️|⚖️|✨|🎨|💥|📐|🔁|📎|🕰️|🗡️|🌋|⚔️|💗|\d+\.\s)")


def check_angle_quotes(c: Campaign, turn: dict, rep: Report) -> None:
    """Aspas angulares não entram na prosa: são hábito de outro modelo (o autor, don_asura T000100 e leva 162). Fala com
    travessão; a da dádiva viva na linha 🧠, com o rótulo e sem aspas; pensamento do PC em itálico. As linhas de
    procedência e o menu ficam de fora."""
    if not _play_turn(turn):
        return
    hits = [s.strip() for s in str(turn.get("narrative") or "").splitlines() if ANGLE.search(s) and not PROCEDURE.match(s)]
    if hits:
        rep.error("ANGLE_QUOTES", f"aspas angulares na prosa ({hits[0][:80]}…): fala com travessão, a da dádiva na linha 🧠 com o "
                                  f"rótulo e sem aspas, pensamento do PC em itálico; título ou nome citado vai sem aspas "
                                  f"(policies/narration.md §1)")


def _play_turn(turn: dict) -> bool:
    return bool(str(turn.get("narrative") or "").strip()) and not str((turn.get("intent") or {}).get("type") or "").startswith("meta.")


def check_desire_body(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """O corpo escrito segue o 💗 (achado dante T000249; recado nº 39 I): a palavra do gosto (profile.desire.taste_words) no
    build ou no chest em todo SIM, nenhuma no NÃO (rules/social.json#pc_desire). Recusa na ficha nova ou tocada, aviso na
    que está em cena no turno de jogo. O grau da faixa, quando o PC o tem (profile.desire.taste_words_by_band), também se
    confere: o SIM (excepcional) com UMA das palavras do grau, que o Mestre varia (achado klein T000158, DEV-20261205-SL-49;
    autor: 'Não precisa ser literal, interprete')."""
    from .oracle import pc_desire

    desire = pc_desire(c) or {}
    words = [R.fold(w) for w in desire.get("taste_words") or [] if str(w).strip()]
    if not words:
        return
    by_band = {b: [R.fold(w) for w in ws if str(w).strip()] for b, ws in (desire.get("taste_words_by_band") or {}).items()}

    def wrong(prof: dict) -> str | None:
        band, hit = str(prof.get("desire_match") or ""), [w for w in words if w in _body_text(prof)]
        need = by_band.get(band)  # o vocabulário do grau substitui a palavra do gosto nesta faixa
        if band.startswith("SIM") and not hit and not need:
            return f"o 💗 deu {band}, e o corpo não tem a palavra do gosto («{words[0]}»), ao lado da forma"
        if need and not any(w in _body_text(prof) for w in need):
            return (f"o 💗 deu {band}, e o corpo não diz o grau: uma das palavras de profile.desire.taste_words_by_band "
                    f"({', '.join('«' + w + '»' for w in need[:4])}...), variando de uma NPC para outra")
        if band.startswith("NÃO") and hit:
            return f"o 💗 deu {band}, e o corpo tem «{hit[0]}»: o NÃO tira o grau do gosto"
        return None

    touched = set()
    for rel, before in sorted(originals.items()):
        if not rel.startswith("entities/characters/"):
            continue
        new = (c.load(rel, {}) or {}).get("profile") or {}
        old = (before or {}).get("profile") or {}
        if _body_text(new) != _body_text(old) or new.get("desire_match") != old.get("desire_match"):
            touched.add(rel.rsplit("/", 1)[-1].removesuffix(".json"))
            # a altura acrescentada ao build (o texto velho inteiro dentro do novo) não é retrato novo: avisa (recado nº 39 G4)
            grown = before is not None and new.get("desire_match") == old.get("desire_match") and new.get("chest") == old.get("chest") \
                and all(str(old.get(k) or "") in str(new.get(k) or "") for k in BODY_TEXT)
            if why := wrong(new):
                (rep.warn if grown else rep.error)("DESIRE_BODY_MISMATCH", f"{rel}: {why} (rules/social.json#pc_desire)", rel)
    for npc in sorted(_in_scene(c, turn) - touched) if _play_turn(turn) else []:
        if why := wrong((c.character(npc) or {}).get("profile") or {}):
            rep.warn("DESIRE_BODY_MISMATCH", f"{npc} aparece e {why}: grave o corpo na faixa (rules/social.json#pc_desire)")


def _keys(c: Campaign, npc: str) -> list[str]:
    name = str(((c.character(npc) or {}).get("profile") or {}).get("name") or "")
    return [npc] + [R.fold(w) for w in re.split(r"[\s,()]+", name) if len(w) >= 4]  # «Princesa Hilda»: qualquer palavra


def _shown(c: Campaign, text, npc: str, emoji: str) -> bool:
    return any(ln.lstrip().startswith(emoji) and any(k in R.fold(ln) for k in _keys(c, npc)) for ln in str(text or "").splitlines())


ROLL_LINES = (("desire", "💗", "desire_match"), ("interest", "💞", "pc_interest"), ("temperament", "🌹", "temperament"))


def check_roll_lines(c: Campaign, turn: dict, rep: Report, looks: list[str]) -> None:
    """As linhas do dado chegam ao jogador (achado dante T000249, T000252: «não vi rolagem»; recado nº 39 I; decisão do autor,
    2026-11-09): a 💗 que o jogador nunca viu, na cena em que a NPC está; a 💞 e a 🌹 no turno de jogo em que rolam ou em que
    a NPC aparece pela primeira vez com o PC. Só a ficha que tem o campo. Numa recusa só, com as linhas prontas."""
    from .dice import read_log
    from .oracle import temper_label
    from .turns import interest_lines, temperament_lines

    if not _play_turn(turn):
        return
    logs = {kind: {r.get("npc"): r for r in read_log(c.root).values() if r.get("kind") == kind} for kind, _, _ in ROLL_LINES}
    here = _in_scene(c, turn)
    rolled = {line.split(":", 1)[0].split(" ", 1)[1] for line in interest_lines(c, turn) + temperament_lines(c, turn)}
    past = None
    lines = []
    for kind, emoji, field in ROLL_LINES:
        for npc in sorted(here):
            r, prof = logs[kind].get(npc), (c.character(npc) or {}).get("profile") or {}
            if not r or prof.get(field) is None or _shown(c, turn["narrative"], npc, emoji):
                continue
            # a ficha vence o log: a troca do autor (meta.retcon) não volta como o dado velho (achado don_asura T000056)
            rolled_value = {"desire": r.get("answer"), "interest": r.get("reading"),
                            "temperament": f"{temper_label(c, prof, r.get('temperament'))}, guarda {r.get('guard')}"}[kind]
            sheet = f"{temper_label(c, prof, prof.get('temperament'))}, guarda {prof.get('guard')}" if kind == "temperament" else prof.get(field)
            moved = f"«{emoji} {npc}: {sheet} (da ficha; o dado {r.get('id')} deu {rolled_value})»" if sheet != rolled_value else None
            if kind == "desire":
                if past is None:
                    past = [c.load(rel).get("narrative") for rel in c.listdir("turns") if c.load(rel).get("status") == "applied"]
                if any(_shown(c, t, npc, emoji) for t in past):
                    continue
                lines.append(moved or f"«💗 {npc}: d100 {r['total']} contra {r['chance']}% → {r['answer']}»")
            elif npc in rolled or npc in looks:
                lines.append(moved or (f"«💞 {npc}: d100 {r['total']} → {r['reading']}»" if kind == "interest"
                                       else f"«🌹 {npc}: {temper_label(c, prof, r['temperament'])}, guarda {r['guard']}»"))
    if lines:  # numa recusa só: a cena com cinco pendentes dava cinco erros e cinco 📚 iguais (simulação da leva 123)
        rep.error("DESIRE_LINE_UNSHOWN", f"o jogador não viu o dado: ponha na narração, uma por linha (o turn add as imprime; o nome "
                                         f"no lugar do id, se quiser), {' '.join(lines)} (rules/social.json#pc_desire)")


AGE_SAID = re.compile(r"\banos\b|aparenta|beirando|na casa dos|\buns? \d{2}\b|\bidade\b")
HEIGHT_SAID = re.compile(r"\d[,.]\d{1,2}\s?m\b|\bmais alt|\bmais baix|\baltura\b|\bpalmos?\b")


def check_first_look(c: Campaign, turn: dict, rep: Report, looks: list[str]) -> None:
    """A primeira aparição da pessoa adulta com o PC traz a idade e a altura na prosa (recado nº 39 A: na dante, a idade saía
    em 9 de 30 e a altura em 8); na adulta do gosto (desire_match SIM), também os seios nomeados. A janela é de 900
    caracteres antes e depois da primeira menção pelo nome (PORTRAIT_FIRST_LOOK): o retrato que vem antes do nome conta
    (don_asura T000158, «um homem humano de cinquenta e seis anos» e só depois «— Gerd»; DEV-20261115-03). Comparação e palavra da ficha não se cobram mais:
    empurravam a cópia (recado nº 40 B; a qualidade fica com a regra e com o PORTRAIT_COPY)."""
    if not _play_turn(turn):
        return
    text = str(turn.get("narrative") or "")
    for npc in looks:
        ch = c.character(npc) or {}
        if not portrait_applies(c, ch):
            continue
        prof, low = ch.get("profile") or {}, R.fold(text)
        at = min([i for i in (low.find(k) for k in _keys(c, npc)) if i >= 0], default=0)
        win = low[max(0, at - 900):at + 900]
        need = [w for w, rx in (("a idade (número ou faixa; na raça que vive mais, a real e a aparente)", AGE_SAID),
                                ("a altura (metro, ou comparada à do PC)", HEIGHT_SAID)) if not rx.search(win)]
        if str(prof.get("desire_match") or "").startswith("SIM") and prof.get("chest") and not re.search(r"\bseios?\b", win):
            need.append("os seios (pela luz, pela roupa e pelo gesto da cena; a régua fica na ficha)")
        if need:
            rep.error("PORTRAIT_FIRST_LOOK", f"{npc} aparece pela primeira vez com o PC e a prosa não traz {'; '.join(need)} "
                                             f"a até 900 caracteres da primeira vez que o nome aparece (rules/narration.json#portrait.slots; recado nº 39 A)")


