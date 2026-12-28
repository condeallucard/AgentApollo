"""A ficha nova da pessoa (rules/social.json#npc_sheet; decisões do autor de 2026-12-27, P-11): o validate confere a forma da
ficha curta e da inteira, o íntimo só em adulta, os gatilhos e a escada que só sobe."""

from __future__ import annotations

import re

from . import dice as dice_mod
from . import rules as R
from .campaign import Campaign
from .oracle import intimate_allowed, pc_desire, sheet_rule

RULE = "rules/social.json#npc_sheet"


def _filled(v) -> bool:
    return bool(v.strip()) if isinstance(v, str) else bool(v) if isinstance(v, (dict, list)) else False


def body_scaled(c: Campaign, ch: dict) -> bool:
    """O povo de corpo de gente: a raça com body_scale false (rules/races.json) não tem as marcas."""
    return (c.universe.race((ch.get("profile") or {}).get("race", "")) or {}).get("body_scale", True) is not False


def _validate_skin(c: Campaign, ch: dict, rep, where: str) -> None:
    """A marca de pele da ficha nova só pelo dado (npc_sheet.skin_mark); verruga nunca. A canônica tem as marcas da obra."""
    rule = (c.universe.rules("social").get("npc_sheet") or {}).get("skin_mark") or {}
    prof = ch.get("profile") or {}
    if not rule or ch.get("canon_ref"):
        return
    neg = re.compile(r"\b(?:sem|nenhum\w*|nada de)\s+(?:\w+\s+){0,2}$")
    for field in ("marks", "body", "appearance", "build"):
        text = R.fold(" ; ".join(prof[field]) if isinstance(prof.get(field), list) else str(prof.get(field) or ""))
        for code, rx in (("SKIN_MARK_WART", rule.get("never")), ("SKIN_MARK_NO_DIE", rule.get("image"))):
            hit = next((m for m in re.finditer(rx, text) if not neg.search(text[:m.start()])), None) if rx else None
            if hit and code == "SKIN_MARK_WART" and prof.get("migrated_from"):
                continue  # a ficha que veio da cadeia velha guarda o texto dela (P-11 leva D): a verruga já escrita fica
            if hit and (code == "SKIN_MARK_WART" or not prof.get("skin_mark")):
                rep.error(code, f"profile.{field} «{hit.group(0)}»: " + ("verruga não entra na ficha" if code == "SKIN_MARK_WART" else
                          f"a marca de pele da ficha nova sai do dado (profile.skin_mark: {prof.get('skin_mark')!r}); sem ele, as marcas "
                          f"dela vêm de outra família") + f" ({RULE}.skin_mark)", where)


def ladder_applies(c: Campaign, ch: dict) -> bool:
    """A escada pelo PC: NPC de um sexo do profile.desire.attracted_to dele, adulta e fora do parentesco próximo."""
    desire = pc_desire(c)
    return bool(desire) and (ch.get("profile") or {}).get("sex") in (desire.get("attracted_to") or []) and intimate_allowed(c, ch)


def validate_sheet(c: Campaign, ch: dict, rep, where: str) -> None:
    rule, prof = sheet_rule(c), ch.get("profile") or {}
    tier = prof.get("sheet")
    if tier not in (rule.get("tiers") or {}):
        rep.error("SCHEMA", f"profile.sheet é curta ou inteira ({RULE})", where)
        return
    need, wpc = rule["tiers"][tier], prof.get("with_pc") if isinstance(prof.get("with_pc"), dict) else {}
    person = prof.get("person") if isinstance(prof.get("person"), dict) else {}
    ladder, adult = ladder_applies(c, ch), intimate_allowed(c, ch)
    missing = [f"person.{k}" for k in need.get("person") or [] if not _filled(person.get(k))]
    pc_fields = need.get("with_pc") or [] if ladder else ["pensa"]
    missing += [f"with_pc.{k}" for k in pc_fields if k != "bate" and not _filled(wpc.get(k))]
    if ladder and not isinstance(wpc.get("bate"), list):
        missing.append("with_pc.bate (lista, vazia se o gosto dela não pega nenhum traço do PC)")
    if need.get("taste") and not _filled(prof.get("taste")):
        missing.append("taste (o que a atrai em alguém, da vida dela)")
    if need.get("intimate_body") and ladder and not _filled(prof.get("intimate_body")):
        missing.append("intimate_body")
    scale = rule.get("body_scale") or {}
    regions = (scale.get("by_sex") or {}).get(prof.get("sex")) if adult and body_scaled(c, ch) else None
    if regions and not isinstance(prof.get("body_scale"), dict):
        missing.append("body_scale")
    if missing:
        rep.error("SHEET_FIELD", f"ficha {tier} sem {', '.join(missing)} ({RULE}.tiers)", where)
    if not adult:  # inviolável: o íntimo não existe em quem não é adulta, nem na parente próxima do PC
        bad = [f"with_pc.{k}" for k in (rule.get("adult_only") or {}).get("with_pc") or [] if k in wpc]
        bad += [k for k in (rule.get("adult_only") or {}).get("profile") or [] if k in prof]
        if bad or prof.get("body_scale") is not None:
            rep.error("SHEET_INTIMATE_NOT_ADULT", f"{', '.join(bad + (['body_scale'] if prof.get('body_scale') is not None else []))}: "
                                                  f"o íntimo e as marcas do corpo só em adulta de corpo adulto, fora do "
                                                  f"parentesco próximo do PC ({RULE}.adult_only)", where)
    _validate_skin(c, ch, rep, where)
    if isinstance(prof.get("body_scale"), dict):
        grades, waist = scale.get("grades") or [], (scale.get("waist") or {}).get("grades") or []
        wrong = [f"{k}={v}" for k, v in prof["body_scale"].items()
                 if not ((k == "cintura" and v in waist) or (k in (regions or []) and v in grades))]
        if wrong:
            rep.error("SCHEMA", f"profile.body_scale {', '.join(wrong)}: regiões {regions} em {grades}, cintura em {waist} "
                                f"({RULE}.body_scale)", where)
    for key, keys in (("por_degrau", rule.get("por_degrau") or []), ("primeira_vez", rule.get("primeira_vez") or [])):
        v = wpc.get(key)
        if v is not None and not (isinstance(v, dict) and all(_filled(v.get(k)) for k in keys)):
            rep.error("SCHEMA", f"with_pc.{key} é {{{', '.join(keys)}}} com texto em cada um ({RULE})", where)
    draws = [str(d) for d in (pc_desire(c) or {}).get("draws") or []]
    unknown = [b for b in wpc.get("bate") or [] if b not in draws] if isinstance(wpc.get("bate"), list) else []
    if unknown:
        rep.error("SHEET_DRAW_UNKNOWN", f"with_pc.bate {unknown}: só traços de profile.desire.draws do PC ({draws}) ({RULE}.ladder.start)",
                  where)
    changed = prof.get("changed")
    if changed is not None and not (isinstance(changed, list) and all(isinstance(e, dict) and _filled(e.get("turn")) and _filled(e.get("line"))
                                                                         for e in changed)):
        rep.error("SCHEMA", f"profile.changed é [{{turn, line}}]: o que mudou nela e por quê, um piso ({RULE}.triggers)", where)
    _validate_ladder(c, ch, wpc, rep, where, rule)
    if tier == "inteira":
        _validate_triggers(c, prof.get("triggers"), rep, where, rule.get("triggers") or {})


def _validate_ladder(c: Campaign, ch: dict, wpc: dict, rep, where: str, rule: dict) -> None:
    steps = (rule.get("ladder") or {}).get("steps") or []
    deg = wpc.get("degrau")
    if deg is None:
        return
    if deg not in steps:
        rep.error("SCHEMA", f"with_pc.degrau {deg!r} é um de {steps} ({RULE}.ladder)", where)
        return
    start = ([r["step"] for r in dice_mod.read_log(c.root).values() if r.get("kind") == "ladder" and r.get("npc") == ch.get("id")]
             or [None])[-1]  # o último dado: o que rolou de novo com os draws (Naruto-05) vale
    ups = wpc.get("subiu") or []
    if not isinstance(ups, list) or not all(isinstance(e, dict) and e.get("para") in steps and _filled(e.get("porque"))
                                            and _filled(e.get("turn") or e.get("day")) for e in ups):
        rep.error("SCHEMA", f"with_pc.subiu é [{{turn, para, porque}}] ({RULE}.ladder)", where)
        return
    ups = [e for e in ups if not start or steps.index(e["para"]) > steps.index(start)]  # a subida que o dado novo já passou
    seq = ([start] if start else []) + [e["para"] for e in ups]
    idx = [steps.index(s) for s in seq]
    if any(b <= a for a, b in zip(idx, idx[1:])) or (idx and steps.index(deg) < max(idx)):
        rep.error("LADDER_DOWN", f"with_pc.degrau {deg}: a escada só sobe ({' → '.join(seq)}); a raiva dela vai para a atitude "
                                 f"({RULE}.ladder.rule)", where)
    elif seq and deg != seq[-1]:
        rep.error("LADDER_NO_WHY", f"with_pc.degrau {deg} sem a entrada {{turn, para: {deg}, porque}} em with_pc.subiu, no mesmo "
                                   f"turno ({RULE}.ladder.rule)", where)


def _validate_triggers(c: Campaign, trig, rep, where: str, rule: dict) -> None:
    if not isinstance(trig, list):
        rep.error("SHEET_FIELD", f"ficha inteira sem triggers ({rule.get('min')}–{rule.get('max')}, {rule.get('shape')}; {RULE}.triggers)", where)
        return
    horizons, kinds, bad = rule.get("horizons") or {}, rule.get("anchor_kinds") or [], []
    for t in trig:
        a = t.get("ancora") if isinstance(t, dict) else None
        if not (isinstance(t, dict) and _filled(t.get("id")) and t.get("horizonte") in horizons and _filled(t.get("se"))
                and _filled(t.get("entao")) and t.get("estado") in ("pendente", "disparou")
                and (a is None or (isinstance(a, dict) and a.get("kind") in kinds and _filled(a.get("ref"))))):
            bad.append(str(t.get("id") if isinstance(t, dict) else t))
        elif a and a["kind"] in ("person", "bond") and not c.character(str(a["ref"])):
            rep.error("SHEET_ANCHOR_UNKNOWN", f"gatilho {t['id']}: âncora {a['kind']} {a['ref']} sem ficha ({RULE}.triggers)", where)
    if bad:
        rep.error("SCHEMA", f"gatilhos {bad}: cada um é {rule.get('shape')}, horizonte em {list(horizons)}, âncora em {kinds}", where)
        return
    ids = [t["id"] for t in trig]
    pending = [t for t in trig if t["estado"] == "pendente"]
    fired = len(trig) - len(pending)
    low = int(rule.get("min", 4)) if not fired else int(rule.get("min_pending", 3))
    if len(set(ids)) != len(ids) or not low <= len(pending) <= int(rule.get("max", 6)):
        rep.error("SHEET_TRIGGERS", f"{len(pending)} gatilhos pendentes: {low} a {rule.get('max')} (na criação, {rule.get('min')}; o que "
                                    f"dispara é trocado por um novo, nunca menos de {rule.get('min_pending')}), ids únicos ({RULE}.triggers)", where)
    if pending and sum(1 for t in pending if t.get("ancora")) < float(rule.get("anchored_share", 0.5)) * len(pending):
        rep.error("SHEET_TRIGGERS", f"só {sum(1 for t in pending if t.get('ancora'))} de {len(pending)} gatilhos pendentes ancorados no "
                                    f"estado: ao menos metade ({RULE}.triggers)", where)


# ---------------------------------------------------------------- a ficha viva (leva B)
import json as _json  # noqa: E402

INTIMATE = {"intimidade", "sexual"}
HOW = "set triggers_checked '[{\"npc\": \"<id>\", \"id\": \"G1\", \"fired\": false}]' (fired true: o gatilho vira disparou com o turn, uma linha em profile.changed e um novo no lugar)"


def live_sheets(c: Campaign) -> dict:
    from .oracle import new_sheet

    return {cid: ch for cid, ch in c.characters().items() if ch.get("kind") == "npc" and ch.get("status") != "dead" and new_sheet(ch)}


def _turn_day(c: Campaign, tid) -> int | None:
    t = c.load(f"turns/{tid}.json", {}) if tid else {}
    return (t.get("clock_after") or t.get("clock_before") or {}).get("absolute_day")


def last_change_day(c: Campaign, ch: dict) -> int:
    """O último dia em que a ficha andou: o nascimento (profile.sheet_day), o gatilho que disparou, o degrau que subiu, a mudança."""
    prof = ch.get("profile") or {}
    tids = [t.get("turn") for t in prof.get("triggers") or [] if isinstance(t, dict) and t.get("estado") == "disparou"]
    tids += [e.get("turn") for e in ((prof.get("with_pc") or {}).get("subiu") or []) + (prof.get("changed") or []) if isinstance(e, dict)]
    days = [int(d) for d in [prof.get("sheet_day"), *(_turn_day(c, t) for t in tids)] if d is not None]
    return max(days) if days else c.today()


def trigger_text(t: dict) -> str:
    a = t.get("ancora")
    return f"{t['id']} ({t['horizonte']}) se {t['se']} → {t['entao']}" + (f" [âncora {a['kind']} {a['ref']}]" if a else "")


def promote_reason(c: Campaign, npc: str, ch: dict) -> str | None:
    """Por que a ficha curta vira a inteira (decisão do autor, 2026-12-27): 'quer' ou mais, vínculo ou fio, outro dia em cena."""
    prof = ch.get("profile") or {}
    if prof.get("sheet") != "curta":
        return None
    if (prof.get("with_pc") or {}).get("degrau") in ("quer", "quer_muito"):
        return f"a escada em {prof['with_pc']['degrau']}"
    bonds = [e.get("to") for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges", []) or [] if int(e.get("bond") or 0) >= 1]
    if bonds:
        return f"vínculo com {bonds[0]}"
    if npc in _json.dumps(c.load("threads.json", {"threads": []}), ensure_ascii=False):
        return "um fio passa por ela"
    today, born = c.today(), prof.get("sheet_day")
    if born is not None and int(born) < today and npc in (c.load("scene.json", {}).get("present") or []):
        return "voltou à cena em outro dia"
    return None


def sheet_lines(c: Campaign) -> list[str]:
    """O 🌱 do turn new: os gatilhos pendentes de quem está em cena, a promoção da curta e a revisão do gatilho parado."""
    stale = int((sheet_rule(c).get("triggers") or {}).get("stale_days") or 5)
    out, present = [], c.load("scene.json", {}).get("present") or []
    for npc in present:
        ch = c.character(npc) or {}
        from .oracle import new_sheet

        if ch.get("kind") != "npc" or not new_sheet(ch):
            continue
        prof, name = ch.get("profile") or {}, (ch.get("profile") or {}).get("name") or npc
        pend = [t for t in prof.get("triggers") or [] if isinstance(t, dict) and t.get("estado") == "pendente"]
        if pend:
            out.append(f"🌱 {name} · {(prof.get('with_pc') or {}).get('degrau') or '—'}: " + " · ".join(trigger_text(t) for t in pend)
                       + f"; o turno que mexe numa âncora pede {HOW} (TRIGGER_UNCHECKED)")
        if why := promote_reason(c, npc, ch):
            out.append(f"🌱 Promover {name} à ficha inteira ({why}): pessoa, gosto, o íntimo com o PC, o corpo íntimo e 4 a 6 "
                       f"gatilhos (rules/social.json#npc_sheet.tiers); a cena íntima com ela espera a ficha (SHEET_SHORT_INTIMATE)")
        if prof.get("sheet") == "inteira" and (gap := c.today() - last_change_day(c, ch)) >= stale:
            out.append(f"🌱 {name}: {gap} dias sem gatilho disparar nem a ficha andar: reveja os gatilhos dela pelo que o mundo fez")
    return out


def tick_lines(c: Campaign, start_abs: int, end_abs: int) -> list[str]:
    """O que o dia que virou pede da ficha viva, com ou sem o PC: o gatilho do dia, a reflexão sozinha e a revisão."""
    stale = int((sheet_rule(c).get("triggers") or {}).get("stale_days") or 5)
    out = []
    for npc, ch in sorted(live_sheets(c).items()):
        prof, name = ch.get("profile") or {}, (ch.get("profile") or {}).get("name") or npc
        for t in prof.get("triggers") or []:
            a = t.get("ancora") if isinstance(t, dict) else None
            if t.get("estado") == "pendente" and a and a.get("kind") == "day" and str(a.get("ref")).isdigit() \
                    and start_abs < int(a["ref"]) <= end_abs:
                out.append(f"🌱 {name}: chegou o dia do gatilho {trigger_text(t)}: disparou? (fora de cena também: turno world.* com "
                           f"triggers_checked)")
        wpc = prof.get("with_pc") or {}
        if ladder_applies(c, ch) and wpc.get("degrau") in ("curiosa", "quer") and _filled(wpc.get("sozinha")):
            out.append(f"🌱 {name}, sozinha, pensa no PC ({wpc['degrau']}): {wpc['sozinha']}; a reflexão do dia pode subir a escada "
                       f"(with_pc.degrau + subiu {{turn, para, porque}}), sem cena com ele")
        if prof.get("sheet") == "inteira" and end_abs - last_change_day(c, ch) >= stale:
            out.append(f"🌱 {name}: {end_abs - last_change_day(c, ch)} dias sem a ficha andar: reveja os gatilhos dela pelo que o "
                       f"mundo fez (rules/social.json#npc_sheet.triggers)")
    return out


def _touched(c: Campaign, turn: dict, npc: str, a: dict, before_day: int | None) -> bool:
    """O turno mexe na âncora. shortcut: casa o id no texto das ops; a âncora que só o sentido pega fica com o 🌱 e o Mestre."""
    kind, ref, ops = a.get("kind"), str(a.get("ref")), turn.get("state_changes") or []
    dump = lambda o: _json.dumps(o, ensure_ascii=False)  # noqa: E731
    if kind == "thread":
        return any(o.get("file") == "threads.json" and ref in dump(o) for o in ops)
    if kind == "quest":
        return any(o.get("file") == f"quests/{ref}.json" for o in ops)
    if kind in ("person", "bond"):
        parts = set(turn.get("content_participants") or [])  # a cena íntima dela com a âncora (o PC está sempre nela)
        return any((o.get("file") == f"relationships/{npc}.json" and ref in dump(o))
                   or (o.get("file") == f"relationships/{ref}.json" and npc in dump(o)) for o in ops) \
            or (npc in parts and (ref in parts or ref == c.meta.get("player_character")))
    if kind == "place":
        scene = turn.get("scene") or {}
        return (scene.get("location") == ref and npc in (scene.get("present") or [])) or any(
            o.get("file") == f"entities/characters/{npc}.json" and o.get("path") == "location" and o.get("value") == ref for o in ops)
    if kind == "item":
        return any(o.get("file", "").startswith("entities/characters/") and "inventory" in str(o.get("path") or dump(o)) and ref in dump(o)
                   for o in ops)
    if kind == "day":
        return ref.isdigit() and before_day is not None and before_day < int(ref) <= c.today()
    return False


def check_creation(c: Campaign, turn: dict, rep) -> None:
    """Na mesa com config.npc_sheet nova, a NPC que nasce (create ou o esboço que se completa) vem na ficha da pessoa."""
    if (c.meta.get("config") or {}).get("npc_sheet") != "nova":
        return
    from .oracle import new_sheet

    born = {str(o.get("file")) for o in turn.get("state_changes") or [] if str(o.get("file") or "").startswith("entities/characters/npc_")
            and (o.get("op") == "create" or (o.get("op") == "set" and o.get("path") == "stub" and not o.get("value")))}
    patron = (c.meta.get("config") or {}).get("patron")
    patron = patron.get("id") if isinstance(patron, dict) else None  # o patrono não é gente do mundo (SM XI-3)
    for rel in sorted(born):
        ch = c.load(rel, {}) or {}
        if ch.get("id") != patron and ch.get("kind") == "npc" and not ch.get("stub") and ch.get("monster") is None and not new_sheet(ch):
            rep.error("SHEET_REQUIRED", f"{rel}: nesta mesa a NPC nasce na ficha da pessoa: profile.sheet curta (quem nasce numa fala: "
                                        f"person.{{quem, voz}}, with_pc.{{bate, pensa}}; o corpo e o degrau saem do dado) ou inteira "
                                        f"(quem fica; docs/state_format.md, Ficha nova da pessoa; {RULE})", rel)


def check_triggers(c: Campaign, turn: dict, rep) -> None:
    """No apply (estado já no stage): a âncora mexida pede a resposta do gatilho no turno (TRIGGER_UNCHECKED), o disparado pede a
    mudança (TRIGGER_FIRED_NO_CHANGE), e a cena íntima com a ficha curta espera a inteira (SHEET_SHORT_INTIMATE)."""
    checked = {(str(x.get("npc")), str(x.get("id"))): bool(x.get("fired")) for x in turn.get("triggers_checked") or [] if isinstance(x, dict)}
    before_day = (turn.get("clock_before") or {}).get("absolute_day")
    intimate = bool(set(turn.get("content_flags") or []) & INTIMATE)
    for npc, ch in live_sheets(c).items():
        prof = ch.get("profile") or {}
        where = f"entities/characters/{npc}.json"
        if intimate and npc in (turn.get("content_participants") or []) and prof.get("sheet") == "curta":
            rep.error("SHEET_SHORT_INTIMATE", f"{npc} está na ficha curta: no mesmo turno, a ficha inteira (profile.sheet inteira, com "
                                              f"pessoa, gosto, o íntimo com o PC, o corpo íntimo e os gatilhos; {RULE}.tiers)", where)
        for t in prof.get("triggers") or []:
            if not isinstance(t, dict) or not t.get("ancora"):
                continue
            now = t.get("estado") == "disparou" and t.get("turn") == turn.get("turn")
            if not (t.get("estado") == "pendente" or now) or not _touched(c, turn, npc, t["ancora"], before_day):
                continue
            if (npc, str(t.get("id"))) not in checked:
                rep.error("TRIGGER_UNCHECKED", f"o turno mexe na âncora do gatilho {npc} {trigger_text(t)}: disparou? {HOW}", where)
            elif checked[(npc, str(t.get("id")))] and not (now and any(e.get("turn") == turn.get("turn") for e in prof.get("changed") or []
                                                                         if isinstance(e, dict))):
                rep.error("TRIGGER_FIRED_NO_CHANGE", f"{npc} {t['id']} disparou: o gatilho vira estado disparou com turn {turn.get('turn')}, "
                                                     f"a linha {{turn, line}} em profile.changed (o que mudou e por quê, um piso) e um "
                                                     f"gatilho novo de quem ela virou ({RULE}.triggers)", where)
