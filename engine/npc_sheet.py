"""A ficha nova da pessoa (rules/social.json#npc_sheet; decisões do autor de 2026-12-27, P-11): o validate confere a forma da
ficha curta e da inteira, o íntimo só em adulta, os gatilhos e a escada que só sobe."""

from __future__ import annotations

from . import dice as dice_mod
from .campaign import Campaign
from .oracle import intimate_allowed, pc_desire, sheet_rule

RULE = "rules/social.json#npc_sheet"


def _filled(v) -> bool:
    return bool(v.strip()) if isinstance(v, str) else bool(v) if isinstance(v, (dict, list)) else False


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
    regions = (scale.get("by_sex") or {}).get(prof.get("sex")) if adult else None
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
    start = next((r["step"] for r in dice_mod.read_log(c.root).values() if r.get("kind") == "ladder" and r.get("npc") == ch.get("id")), None)
    ups = wpc.get("subiu") or []
    if not isinstance(ups, list) or not all(isinstance(e, dict) and e.get("para") in steps and _filled(e.get("porque"))
                                            and _filled(e.get("turn") or e.get("day")) for e in ups):
        rep.error("SCHEMA", f"with_pc.subiu é [{{turn, para, porque}}] ({RULE}.ladder)", where)
        return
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
