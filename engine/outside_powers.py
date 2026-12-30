"""Poder de outra obra com número (rules/combat.json#outside_powers; rules/combat.json#outside_powers.limits).

Recado nº 27 do Designer e decisões do autor de 2026-11-06 (achado dante T000161: o Milagre só na prosa, o golpe seguinte
igual). Tudo é opt-in da ficha (mechanics do traço), como a barreira sempre ligada: nenhum traço do catálogo liga isso.

- ``grows_when_hurt``: degraus pelo dano levado no encontro (+dados e +acerto, sem teto; o encontro fechado zera).
- ``revives_at_zero``: o PV volta ao máximo no 0; sem injuries; só sai pelo limite.
- ``wounds_on_touch``: quem toca a lâmina leva ⌈1,5 × o dano do próprio contato⌉.
- ``adapts_to_sources``: a fonte gravada fere à metade, para sempre.
- ``copies_on_touch``: copia rank e técnica até o de quem tocou.
- ``limits``: o limite só vale citado por quem sabe AQUELE limite.
"""

from __future__ import annotations

import math

from . import rules as R

ENCOUNTER = "world/encounter.json"
HP = "stats.hp.current"


def rules(u) -> dict:
    return u.rules("combat").get("outside_powers") or {}


def trait_with(u, ch: dict | None, key: str) -> tuple[dict | None, object]:
    """Primeiro traço de ``ch`` que declara ``mechanics.<key>`` (e o valor)."""
    for t in ((ch or {}).get("abilities") or {}).get("traits", []) or []:
        if isinstance(t, dict):
            v = R.trait_mechanics(u, t).get(key)
            if v:
                return t, v
    return None, None


def damage_type(u, source: str) -> str | None:
    """O tipo do dano pela fonte '<quem>:<meio>' (a disciplina, ou a arma por by_means; combat.json#outside_powers.learns_resistance)."""
    rule = rules(u).get("learns_resistance") or {}
    means = str(source or "").split(":", 1)[-1]
    return means if means in (rule.get("types") or []) else (rule.get("by_means") or {}).get(means)


def _check_resisted(c, rep, rel: str, before: dict, after: dict, ops: list[dict], reasons: list[str], turn: dict | None = None) -> None:
    """resisted[] gravado à mão: tipo da lista, o golpe levado no turno e a Anulação só pelo Festival (RESIST_*)."""
    u = c.universe
    rule = rules(u).get("learns_resistance") or {}
    old = {t.get("id"): {json_key(x) for x in t.get("resisted") or []} for t in (before.get("abilities") or {}).get("traits") or []
           if isinstance(t, dict)}
    hurt = any(o.get("path") == HP and o.get("op") == "inc" and int(o.get("value") or 0) < 0 for o in ops) or \
        any(json_key(x) not in {json_key(y) for y in before.get("conditions") or []} for x in after.get("conditions") or [])
    # no sono do Festival a resistência sobe pelo efeito, sem golpe, e a Voz diz cada uma (leva D, autor 13/11)
    fest = any(r.startswith("festival:") for r in reasons) and any(
        isinstance(x, dict) and x.get("id") == "dormindo" and str(x.get("source") or "").startswith("festival:") for x in before.get("conditions") or [])
    said = R.fold(" ".join(str((e.get("world_voice") or {}).get("says") or "") for e in (turn or {}).get("events") or [] if isinstance(e, dict))).replace("_", " ")
    voiced = trait_with(u, after, "world_voice")[0] is not None
    for t in (after.get("abilities") or {}).get("traits") or []:
        if not isinstance(t, dict):
            continue
        had = {x.get("type"): x.get("stage") for x in next((b for b in (before.get("abilities") or {}).get("traits") or []
                                                           if isinstance(b, dict) and b.get("id") == t.get("id")), {}).get("resisted") or []
               if isinstance(x, dict)}
        for x in t.get("resisted") or []:
            if json_key(x) in old.get(t.get("id"), set()):
                continue
            x = x if isinstance(x, dict) else {}
            where = f"{rel}: {t.get('name')} resisted {x.get('type')!r}"
            if not R.trait_mechanics(u, t).get("learns_resistance"):
                rep.error("RESIST_TYPE", f"{where}: o traço não tem mechanics.learns_resistance")
            elif x.get("type") not in (rule.get("types") or []):
                rep.error("RESIST_TYPE", f"{where}: tipo fora da lista ({', '.join(rule.get('types') or [])}; "
                                         f"rules/combat.json#outside_powers.learns_resistance)")
            elif x.get("stage") not in ("resistencia", "anulacao") or (
                    x.get("stage") == "anulacao" and not any(r.startswith("festival:") for r in reasons)):
                rep.error("RESIST_STAGE", f"{where}: stage resistencia; anulacao só no turno do Festival (reason festival:<E…>)")
            elif not hurt and not fest and had.get(x.get("type")) != "resistencia":
                rep.error("RESIST_UNSEEN", f"{where}: resistência só do que feriu o portador neste turno (dano ou condição nele; "
                                           f"o attack grava sozinho)")
            elif fest and voiced and R.fold(str(x.get("type"))).replace("_", " ") not in said:
                rep.error("RESIST_UNSAID", f"{where}: o que o Festival muda a Voz do Mundo diz, cada efeito pelo nome "
                                           f"(world_voice.says com «{x.get('type')}»; rules/combat.json#outside_powers.festival)")


def limits_of(u, ch: dict | None) -> list[tuple[dict, dict]]:
    """(traço, limite) de cada limite declarado nos traços de ``ch``."""
    out = []
    for t in ((ch or {}).get("abilities") or {}).get("traits", []) or []:
        if isinstance(t, dict):
            out += [(t, lim) for lim in R.trait_mechanics(u, t).get("limits") or [] if isinstance(lim, dict) and lim.get("id")]
    return out


# ── reason roll:<ids>[*M][/N] ────────────────────────────────────────────────────────────────────────────────────────
def parse_roll_reason(reason: str) -> tuple[list[str], int, int, bool] | None:
    """roll:r1+r2 · roll:r1/2 (metade, para baixo) · roll:r1*3/2 (fator, para cima). None se não é roll: ou o formato quebra."""
    if not str(reason or "").startswith("roll:"):
        return None
    spec, _, div = reason[len("roll:"):].partition("/")
    spec, _, mul = spec.partition("*")
    ids = [x for x in spec.split("+") if x]
    if not ids or (div and not div.isdigit()) or div == "0" or (mul and not mul.isdigit()) or mul == "0":
        return None
    return ids, int(mul or 1), int(div or 1), bool(mul)


def roll_expected(totals: dict, ids: list[str], mul: int, div: int, ceil: bool) -> int:
    s = max(0, sum(int(totals[x]) for x in ids)) * mul
    return -(-s // div) if ceil else s // div


def op_damage(turn: dict, op: dict) -> int:
    """Dano que a operação de PV representa: o que o dado citado rolou (o excesso que parou em 0 também é dano levado),
    senão o valor."""
    v = op.get("value")
    if op.get("op") != "inc" or not isinstance(v, (int, float)) or v >= 0:
        return 0
    parsed = parse_roll_reason(op.get("reason") or "")
    totals = {r.get("id"): r.get("total") for r in turn.get("rolls", []) or [] if r.get("id")}
    if parsed and all(totals.get(x) is not None for x in parsed[0]):
        return max(-int(v), roll_expected(totals, *parsed))
    return -int(v)


def opens_encounter(o: dict) -> bool:
    """A operação abre um encontro: o arquivo inteiro (create, ou o set antigo do objeto com participants) ou, nos turnos
    de antes da leva 99, o set campo a campo do id ou do active true (dante T000161, T000183; hoje o apply recusa,
    ENCOUNTER_PIECEWISE)."""
    if o.get("file") != ENCOUNTER or o.get("op") not in ("create", "set"):
        return False
    v, path = o.get("value"), o.get("path")
    return (isinstance(v, dict) and bool(v.get("participants")) and not path) or path == "id" or (path == "active" and v is True)


def _starts_encounter(turn: dict) -> bool:
    return any(opens_encounter(o) for o in turn.get("state_changes", []) or [])


def encounter_hurt(c, turn_id: str | None, cid: str) -> int:
    """Dano levado por ``cid`` no encontro ativo: do turno que o abriu até o proposto. Encontro fechado = 0."""
    from .apply import turn_rel

    current = c.load(turn_rel(c, turn_id), {}) if turn_id else {}
    enc = c.load(ENCOUNTER, {}) or {}
    file = f"entities/characters/{cid}.json"
    hurt = lambda t: sum(op_damage(t, o) for o in t.get("state_changes", []) or []  # noqa: E731
                         if o.get("file") == file and o.get("path") == HP)
    total = hurt(current)
    if _starts_encounter(current):
        return total
    if not enc.get("active"):
        return 0
    for rel in reversed(c.listdir("turns")):
        t = c.load(rel)
        if t.get("status") != "applied" or (turn_id and t.get("turn") == turn_id):
            continue
        total += hurt(t)
        if _starts_encounter(t):
            break
    return total


def growth(c, turn_id: str | None, cid: str, ch: dict) -> tuple[dict | None, int]:
    """(traço, degraus) do grows_when_hurt de ``cid`` agora."""
    t, _ = trait_with(c.universe, ch, "grows_when_hurt")
    if not t:
        return None, 0
    cfg = rules(c.universe).get("grows_when_hurt") or {}
    step = max(1, math.floor(int(ch["stats"]["hp"]["max"]) * float(cfg.get("step_hp_fraction", 0.25))))
    return t, encounter_hurt(c, turn_id, cid) // step


def contained(ch: dict | None) -> str | None:
    """O limite (traço:limite) que contém ``ch`` agora, se houver."""
    for x in (ch or {}).get("conditions", []) or []:
        if isinstance(x, dict) and x.get("id") == "contido":
            return x.get("limit") or "contido"
    return None


def knows_limit(c, actor: str, fact: str) -> str | None:
    """Id do knowledge item de ``actor`` com ``limit == fact``; o PC decide pelo jogador (AGENTS §13.6) e não precisa."""
    if actor == c.meta.get("player_character"):
        return "PC"
    for item in (c.load(f"knowledge/{actor}.json", {}) or {}).get("items", []) or []:
        if isinstance(item, dict) and item.get("limit") == fact and not item.get("retracted"):
            return item.get("id")
    return None


# ── apply: garantias no ponto de uso ─────────────────────────────────────────────────────────────────────────────────
def check_sheet(c, rep, rel: str, before: dict | None, after: dict, ops: list[dict], turn: dict, intent_type: str) -> None:
    """Milagre (PV 0, injuries), limites (contido, morte) e cópia, na ficha que o turno muda."""
    u = c.universe
    if not isinstance(after, dict) or not rel.startswith("entities/characters/") or intent_type.startswith("meta.retcon"):
        return
    cid = after.get("id") or rel.rsplit("/", 1)[-1][:-5]
    reasons = [str(o.get("reason") or "") for o in ops]
    revive, _ = trait_with(u, after, "revives_at_zero")
    if revive and before is not None:
        hp = (after.get("stats") or {}).get("hp") or {}
        if after.get("status", "alive") == "alive" and int(hp.get("current", 1)) <= 0:
            rep.error("MIRACLE_REVIVES", f"{rel}: {revive.get('name')} — o dano nunca derruba: o PV volta ao máximo no mesmo turno "
                                         f"(op inc {cid} {HP} +{hp.get('max')} --reason renasce:{revive.get('id')}; "
                                         f"rules/combat.json#outside_powers.revives_at_zero)")
        old = {json_key(x) for x in (before.get("injuries") or [])}
        if any(json_key(x) not in old for x in after.get("injuries") or []):
            rep.error("MIRACLE_REGROWS", f"{rel}: {revive.get('name')} — o que perde se refaz no clarão; a ficha não ganha injuries "
                                         f"(rules/combat.json#outside_powers.revives_at_zero)")
    for o in ops:
        r = str(o.get("reason") or "")
        if r.startswith("renasce:") and (revive or {}).get("id") != r.split(":", 1)[1]:
            rep.error("MIRACLE_REVIVES", f"{rel}: reason {r} sem traço revives_at_zero com esse id na ficha")
    lims = limits_of(u, after)
    if before is not None and lims:
        old_c = {json_key(x) for x in before.get("conditions") or []}
        new_contained = [x for x in after.get("conditions") or [] if isinstance(x, dict) and x.get("id") == "contido"
                         and json_key(x) not in old_c]
        if new_contained:
            _check_limit_use(c, rep, rel, cid, lims, reasons, want="condition")
        if before.get("status") != "dead" and after.get("status") == "dead" and any(lim.get("kills") for _, lim in lims):
            _check_limit_use(c, rep, rel, cid, lims, reasons, want="kills")
    if before is not None:
        _check_copy(c, rep, rel, before, after, reasons)
        _check_resisted(c, rep, rel, before, after, ops, reasons, turn)
        _check_form_and_analysis(c, rep, rel, cid, before, after)


def _check_form_and_analysis(c, rep, rel: str, cid: str, before: dict, after: dict) -> None:
    """A forma só de traço com mechanics.form (FORM_NO_TRAIT); o traço novo com source analise:<x> só do que o portador
    guarda ou viu, e com quem analisa (FACTOR_UNSEEN) (rules/combat.json#outside_powers.form e from_analysis)."""
    u = c.universe
    old_c = {json_key(x) for x in before.get("conditions") or []}
    traits = {t.get("id"): t for t in (after.get("abilities") or {}).get("traits") or [] if isinstance(t, dict)}
    for x in after.get("conditions") or []:
        if isinstance(x, dict) and x.get("id") == "forma" and json_key(x) not in old_c:
            t = traits.get(str(x.get("source") or "").removeprefix("forma:"))
            if not t or not isinstance(R.trait_mechanics(u, t).get("form"), dict):
                rep.error("FORM_NO_TRAIT", f"{rel}: condição forma com source {x.get('source')!r}: forma:<traço com mechanics.form> "
                                           f"de {cid} (rules/combat.json#outside_powers.form)")
        if isinstance(x, dict) and x.get("id") == "automatico" and json_key(x) not in old_c:
            t = traits.get(str(x.get("source") or "").removeprefix("automatico:"))
            gift = ((c.meta.get("config") or {}).get("patron") or {}).get("gift")
            if not t or not (R.trait_mechanics(u, t).get("auto_mode") or (t.get("id") == gift and cid == c.meta.get("player_character"))):
                rep.error("AUTO_NO_TRAIT", f"{rel}: condição automatico com source {x.get('source')!r}: automatico:<a dádiva viva ou "
                                           f"traço com mechanics.auto_mode> de {cid} (rules/combat.json#outside_powers.auto_mode)")
            if not str(x.get("goal") or "").strip():
                rep.error("AUTO_GOAL", f"{rel}: condição automatico sem goal: o assistente age só pelo objetivo dado ou pelo de "
                                       f"proteger o portador (rules/combat.json#outside_powers.auto_mode)")
    old_t = {t.get("id") for t in (before.get("abilities") or {}).get("traits") or [] if isinstance(t, dict)}
    for t in traits.values():
        src = str(t.get("source") or "")
        if t.get("id") in old_t or not src.startswith("analise:"):
            continue
        what = src.split(":", 1)[1].strip()
        held = {i.get("id") for i in (after.get("inventory") or {}).get("carried") or [] if isinstance(i, dict)}
        seen = {a for k in (c.load(f"knowledge/{cid}.json", {}) or {}).get("items") or [] for a in k.get("about") or []}
        if not trait_with(u, after, "copies_on_sight")[0] or what not in held | seen:
            rep.error("FACTOR_UNSEEN", f"{rel}: traço {t.get('name')} com source {src}: só da análise de quem tem traço com "
                                       f"mechanics.copies_on_sight, do item que {cid} carrega (o Estômago conta) ou de quem está "
                                       f"no knowledge dele (rules/combat.json#outside_powers.from_analysis)")


def json_key(x) -> str:
    import json

    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def _check_limit_use(c, rep, rel: str, cid: str, lims: list, reasons: list[str], want: str) -> None:
    used = [r for r in reasons if r.startswith("limite:")]
    fit = [(t, lim) for t, lim in lims if (lim.get("condition") == "contido" if want == "condition" else lim.get("kills"))]
    names = ", ".join(f"limite:<quem>:{t['id']}:{lim['id']}" for t, lim in fit)
    if not used:
        code = "LIMIT_ONLY" if want == "kills" else "LIMIT_REASON"
        rep.error(code, f"{rel}: {cid} só {'morre' if want == 'kills' else 'é contido'} pelo limite da ficha, com reason {names} "
                        f"(rules/combat.json#outside_powers.limits; o dano nunca contém)")
        return
    for r in used:
        actor, _, rest = r[len("limite:"):].partition(":")
        tid, _, lid = rest.partition(":")
        match = next(((t, lim) for t, lim in fit if t.get("id") == tid and lim.get("id") == lid), None)
        if match is None:
            rep.error("LIMIT_REASON", f"{rel}: {r} não é limite da ficha de {cid} para isso (vale: {names})")
            continue
        only = match[1].get("only")
        if only and actor != only:
            rep.error("LIMIT_ONLY", f"{rel}: {match[0].get('name')} — {match[1].get('means') or lid} só por {only}, não por {actor}")
            continue
        if not c.entity_exists(actor):
            rep.error("REF", f"{rel}: {r}: quem age ({actor}) não existe")
            continue
        if not only and not knows_limit(c, actor, f"{cid}:{tid}:{lid}"):
            rep.error("LIMIT_UNKNOWN", f"{rel}: {actor} não sabe o limite {cid}:{tid}:{lid}. Poder de outra obra não se deduz aqui: "
                                       f"o fato vem de ver AQUELE limite funcionar ou de ouvir de quem sabe "
                                       f"(knowledge com limit; rules/combat.json#outside_powers.limits)")


def _check_copy(c, rep, rel: str, before: dict, after: dict, reasons: list[str]) -> None:
    u = c.universe
    copies = [p.strip().split(":", 1)[1].strip() for r0 in reasons for p in r0.split(";") if p.strip().startswith("copia:")]
    ab0, ab1 = before.get("abilities") or {}, after.get("abilities") or {}
    old_t = {t.get("name") for t in ab0.get("techniques") or [] if isinstance(t, dict)}
    new_tech = [t for t in ab1.get("techniques") or [] if isinstance(t, dict) and t.get("name") not in old_t
                and str(t.get("source") or "").startswith("copia:")]
    if not copies and not new_tech:
        return
    if not trait_with(u, after, "copies_on_touch")[0]:
        if not trait_with(u, after, "copies_on_sight")[0]:
            rep.error("COPY_NO_TRAIT", f"{rel}: cópia (copia:<id>) exige traço com mechanics.copies_on_touch ou copies_on_sight "
                                       f"(rules/combat.json#outside_powers.copies_on_touch)")
            return
        # pela análise: só de quem o portador viu (plano Tensura §1, a lição pelo que vê)
        cid = after.get("id") or rel.rsplit("/", 1)[-1][:-5]
        seen = {a for k in (c.load(f"knowledge/{cid}.json", {}) or {}).get("items") or [] for a in k.get("about") or []}
        for src in dict.fromkeys(copies + [str(t["source"]).split(":", 1)[1].strip() for t in new_tech]):
            if src not in seen:
                rep.error("COPY_UNSEEN", f"{rel}: copia:{src} pela análise, e {cid} nunca viu {src} (knowledge com about {src}; "
                                         f"rules/combat.json#outside_powers.copies_on_sight)")
    for src in copies:
        other = c.character(src)
        if other is None:
            rep.error("REF", f"{rel}: copia:{src} — ficha inexistente")
            continue
        oab = other.get("abilities") or {}
        pairs = [("espada", (ab0.get("sword") or {}).get("rank"), (ab1.get("sword") or {}).get("rank"), (oab.get("sword") or {}).get("rank"))]
        pairs += [(d, (ab0.get("disciplines") or {}).get(d), r, (oab.get("disciplines") or {}).get(d))
                  for d, r in (ab1.get("disciplines") or {}).items()]
        for art, old, new, top in pairs:
            if new and new != old and (not top or u.rank_index(new) > u.rank_index(top)):
                rep.error("COPY_ABOVE", f"{rel}: {art} → {new} por copia:{src}, que tem {top or 'nada'} — a cópia vai até o "
                                        f"nível do que tocou (rules/combat.json#outside_powers.copies_on_touch)")
    for t in new_tech:
        src = str(t["source"]).split(":", 1)[1].strip()
        names = {x.get("name") for x in ((c.character(src) or {}).get("abilities") or {}).get("techniques") or [] if isinstance(x, dict)}
        if t.get("name") not in names:
            rep.error("COPY_UNKNOWN", f"{rel}: técnica '{t.get('name')}' com source copia:{src}, que não a tem na ficha")


def copy_reasons(reasons: list[str]) -> bool:
    """A promoção por cópia substitui o feito de demonstração (só nessa cópia; COPY_ABOVE confere o teto)."""
    return any(p.strip().startswith("copia:") for r in reasons for p in r.split(";"))


def check_limit_fact(c, rep, where: str, holder: str, item: dict) -> None:
    """Knowledge item com ``limit``: só se vê ou se ouve de quem sabe (rules/combat.json#outside_powers.limits)."""
    fact = str(item.get("limit") or "")
    if not fact:
        return
    bearer, _, rest = fact.partition(":")
    tid, _, lid = rest.partition(":")
    ch = c.character(bearer)
    if not any(t.get("id") == tid and lim.get("id") == lid for t, lim in limits_of(c.universe, ch)):
        rep.error("LIMIT_FACT_SOURCE", f"{where}: limit '{fact}' não é limite de traço da ficha de {bearer} (portador:traço:limite)")
        return
    src = item.get("source")
    origin = holder in (bearer, c.meta.get("player_character"))
    if src == "witnessed" and not item.get("event") and not origin:
        rep.error("LIMIT_FACT_SOURCE", f"{where}: ver o limite pede o event em que AQUELE limite funcionou na frente de {holder}")
    elif src == "told":
        via = str(item.get("via") or "")
        if not (via in (bearer, c.meta.get("player_character")) or knows_limit(c, via, fact)):
            rep.error("LIMIT_FACT_SOURCE", f"{where}: {via or 'ninguém'} não sabe o limite {fact}: só ouve quem conta quem já sabe")
    elif src == "canon" and not origin:
        rep.error("LIMIT_FACT_SOURCE", f"{where}: limite de outra obra de origem (canon) só no portador e no PC")
    elif src not in ("witnessed", "told", "canon"):
        rep.error("LIMIT_FACT_SOURCE", f"{where}: o limite de um poder de outra obra não se deduz aqui ({src}): só vendo AQUELE limite "
                                       f"ou ouvindo de quem sabe (rules/combat.json#outside_powers.limits)")


# ── traço novo com número ────────────────────────────────────────────────────────────────────────────────────────────
def trait_issues(u, trait: dict) -> tuple[list[str], list[str]]:
    """(chaves fora do vocabulário, o que falta) do traço (rules/origins.json#trait_mechanics)."""
    vocab = (u.rules("origins").get("trait_mechanics") or {}).get("vocabulary") or {}
    known = {k for key in vocab for k in key.split("|")}
    mech = R.trait_mechanics(u, trait)
    bad = sorted(k for k in (trait.get("mechanics") or {}) if k not in known)
    ev = (trait.get("mechanics") or {}).get("evolves")
    if ev is not None and not (isinstance(ev, dict) and isinstance(ev.get("into"), str) and ev.get("at") in ("festival", "peca", "nome")):
        bad.append("evolves (= {into, at: festival|peca|nome, needs?, mechanics?, stage?, drops_limits?, consumes?})")
    senses = ((u.rules("checks").get("senses") or {}).get("list") or {})
    if trait.get("sense") is not None and trait["sense"] not in senses:  # o sentido (rules/checks.json#senses) é o número que o engine lê
        bad.append(f"sense '{trait['sense']}' (rules/checks.json#senses.list: {', '.join(senses) or 'este universo não tem'})")
    missing = [] if mech or trait.get("narrative_only") is True or trait.get("sense") in senses else \
        ["sem mechanics do vocabulário nem narrative_only: true"]
    return bad, missing


def check_new_traits(c, rep, rel: str, before: dict | None, after: dict) -> None:
    if not isinstance(after, dict) or not rel.startswith("entities/characters/"):
        return
    old = {t.get("id") for t in ((before or {}).get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)}
    for t in (after.get("abilities") or {}).get("traits", []) or []:
        if not isinstance(t, dict) or not t.get("id") or t.get("id") in old:  # sem id: SCHEMA
            continue
        bad, missing = trait_issues(c.universe, t)
        if bad:
            rep.error("TRAIT_MECHANICS", f"{rel}: traço '{t.get('id')}': {', '.join(bad)} fora do vocabulário "
                                         f"(rules/origins.json#trait_mechanics)")
        if missing:
            rep.error("TRAIT_INCOMPLETE", f"{rel}: traço novo '{t.get('id')}': {missing[0]} — o número que o engine lê, ou a "
                                          f"confirmação de que não tem (rules/origins.json#trait_mechanics)")


# ── a cópia que dura a luta (clones_on_cut; recado nº 32) ────────────────────────────────────────────────────────────
def clones_of(c, bearer: str | None = None, alive: bool = True) -> list[dict]:
    """Fichas de cópia (clone_of), de ``bearer`` ou de todos; só as vivas por padrão."""
    return [ch for ch in c.characters().values() if ch.get("clone_of") and (bearer is None or ch["clone_of"] == bearer)
            and (not alive or ch.get("status", "alive") == "alive")]



def _power(ch: dict) -> tuple:
    import json

    ab = dict((ch or {}).get("abilities") or {})
    ab.pop("grimoire", None)
    return json.dumps(((ch.get("stats") or {}).get("attributes"), ab), sort_keys=True, ensure_ascii=False)


def clone_sheet(c, bearer: str, part: str) -> tuple[str, dict]:
    """(id, ficha) da cópia nova: a ficha de poder do portador, PV cheio, sem condições nem ferimentos, a marca no appearance."""
    import copy

    ch = c.character(bearer)
    n = 1
    while c.exists(f"entities/characters/{bearer}_copia{n}.json"):
        n += 1
    cid = f"{bearer}_copia{n}"
    sheet = copy.deepcopy(ch)
    sheet.pop("money", None)
    sheet.update(id=cid, clone_of=bearer, conditions=[], injuries=[], status="alive")
    sheet["stats"]["hp"]["current"] = sheet["stats"]["hp"]["max"]
    prof = sheet.setdefault("profile", {})
    mark = (rules(c.universe).get("clones_on_cut") or {}).get("mark") or "a marca da cópia"
    prof["name"] = f"{prof.get('name') or bearer} (cópia {n}, do {part})"
    prof["appearance"] = (str(prof.get("appearance") or "").rstrip(". ") + f". Cópia nascida do {part} cortado: {mark}.").lstrip(". ")
    return cid, sheet


def check_clones(c, turn: dict, rep, originals: dict) -> None:
    """Cópia nasce só do portador, em luta e com a ficha dele; o encontro que fecha desfaz as cópias vivas."""
    u = c.universe
    if (turn.get("intent") or {}).get("type", "").startswith("meta.retcon"):
        return
    enc = c.load(ENCOUNTER, {}) or {}
    for o in turn.get("state_changes") or []:
        v = o.get("value")
        if o.get("op") != "create" or not str(o.get("file", "")).startswith("entities/characters/") or not isinstance(v, dict) \
                or not v.get("clone_of"):
            continue
        bearer = c.character(v["clone_of"])
        trait, _ = trait_with(u, bearer, "clones_on_cut")
        where = f"{o['file']}"
        if not trait:
            rep.error("CLONE_NO_TRAIT", f"{where}: clone_of {v['clone_of']} sem traço com mechanics.clones_on_cut "
                                        f"(rules/combat.json#outside_powers.clones_on_cut)")
            continue
        if not enc.get("active"):
            rep.error("CLONE_OUTSIDE", f"{where}: fora de encontro ativo o corte não faz cópia, a parte só volta "
                                       f"(rules/combat.json#outside_powers.clones_on_cut)")
        if _power(v) != _power(bearer):
            rep.error("CLONE_SHEET", f"{where}: a cópia tem a mesma ficha de poder de {v['clone_of']} (atributos, ranks, traços, "
                                     f"técnicas, herança): turn add clone {v['clone_of']} <parte> a monta")
        if not str(o.get("reason") or "").startswith("corte:"):
            rep.error("CLONE_SHEET", f"{where}: a cópia nasce do corte: reason corte:<parte> (o GM atesta o golpe que cortou)")
    before = originals.get(ENCOUNTER)
    if ENCOUNTER in originals and (before or {}).get("active") and not enc.get("active"):
        left = [ch["id"] for ch in clones_of(c)]
        if left:
            rep.error("CLONE_DISSOLVED", f"o encontro fecha e a cópia segue de pé: {', '.join(left)} se desfaz no mesmo turno "
                                         f"(op set <id> status dissolved; fora da cena). O turn add põe as ops quando o lote fecha "
                                         f"o encontro (rules/combat.json#outside_powers.clones_on_cut)")


# ── o roubo de poder (steals_power; Sankt Altar; recado nº 32) ───────────────────────────────────────────────────────
STEAL = "sankt_altar:"


def power_with(u, ch: dict | None, key: str) -> tuple[dict | None, str | None]:
    """(traço ou item de herança, disciplina) que declara ``mechanics.<key>``."""
    t, _ = trait_with(u, ch, key)
    if t:
        return t, None
    for h in ((ch or {}).get("abilities") or {}).get("heritage") or []:
        if isinstance(h, dict) and (h.get("mechanics") or {}).get(key):
            return h, h.get("discipline")
    return None, None


def top_rank(u, ch: dict | None) -> str | None:
    ab = (ch or {}).get("abilities") or {}
    ranks = [r for r in [*(ab.get("disciplines") or {}).values(), (ab.get("sword") or {}).get("rank")] if r in u.ranks]
    return max(ranks, key=u.rank_index, default=None)


def _powers(u, ch: dict | None) -> dict[str, tuple[str, str | None]]:
    """{chave: (rótulo, rank do poder)} do que se pode tomar: traço, item de herança, técnica, rank de disciplina
    (combat.json#outside_powers.steals_power.rank_of_power)."""
    ab = (ch or {}).get("abilities") or {}
    top = top_rank(u, ch)
    out = {}
    for t in ab.get("traits") or []:
        if isinstance(t, dict) and t.get("id"):
            out[f"trait:{t['id']}"] = (t.get("name") or t["id"], top)
    for h in ab.get("heritage") or []:
        if isinstance(h, dict) and h.get("name"):
            out[f"heritage:{R.fold(h['name'])}"] = (h["name"], h.get("rank") or R.discipline_rank(u, ch, h.get("discipline")) or top)
    for t in ab.get("techniques") or []:
        if isinstance(t, dict) and t.get("name"):
            art = t.get("art") or t.get("discipline")
            own = (ab.get("sword") or {}).get("rank") if art in (None, "espada") else R.discipline_rank(u, ch, art)
            out[f"technique:{R.fold(t['name'])}"] = (t["name"], t.get("rank") or own or top)
    for d, r in (ab.get("disciplines") or {}).items():
        out[f"discipline:{d}"] = (f"{d} {r}", r)
    return out


def _stolen_marks(ch: dict | None, who: str) -> set[str]:
    """Chaves das entradas do portador com source sankt_altar:<who>."""
    ab = (ch or {}).get("abilities") or {}
    keys = {f"trait:{t.get('id')}" for t in ab.get("traits") or [] if isinstance(t, dict) and t.get("source") == STEAL + who}
    keys |= {f"heritage:{R.fold(h.get('name') or '')}" for h in ab.get("heritage") or [] if isinstance(h, dict) and h.get("source") == STEAL + who}
    keys |= {f"technique:{R.fold(t.get('name') or '')}" for t in ab.get("techniques") or [] if isinstance(t, dict) and t.get("source") == STEAL + who}
    return keys


def check_steal(c, turn: dict, rep, originals: dict) -> None:
    """Tira de um e põe no outro, no mesmo turno, até o rank do portador (STEAL_HALF, STEAL_ABOVE, STEAL_NO_TRAIT)."""
    u = c.universe
    if (turn.get("intent") or {}).get("type", "").startswith("meta.retcon"):
        return
    pairs = set()
    for o in turn.get("state_changes") or []:
        f = str(o.get("file") or "")
        if not f.startswith("entities/characters/"):
            continue
        me = f.rsplit("/", 1)[-1][:-5]
        marks = [p.strip()[len(STEAL):] for p in str(o.get("reason") or "").split(";") if p.strip().startswith(STEAL)]
        v = o.get("value")
        if isinstance(v, dict) and str(v.get("source") or "").startswith(STEAL):
            marks.append(str(v["source"])[len(STEAL):])
        pairs |= {tuple(sorted((me, x.strip()))) for x in marks if x.strip()}
    for a, b in sorted(pairs):
        ca, cb = c.character(a), c.character(b)
        if ca is None or cb is None:
            rep.error("REF", f"{STEAL}{b if ca else a}: ficha inexistente")
            continue
        (pa, da), (pb, db) = power_with(u, ca, "steals_power"), power_with(u, cb, "steals_power")
        if not pa and not pb:
            rep.error("STEAL_NO_TRAIT", f"{STEAL}: nem {a} nem {b} tem dom com mechanics.steals_power "
                                        f"(rules/combat.json#outside_powers.steals_power)")
            continue
        holder, target, power, disc = (a, b, pa, da) if pa else (b, a, pb, db)
        h_rel, t_rel = f"entities/characters/{holder}.json", f"entities/characters/{target}.json"
        t_before = originals.get(t_rel) if t_rel in originals else c.character(target)
        h_before = originals.get(h_rel) if h_rel in originals else c.character(holder)
        t_after, h_after = c.character(target), c.character(holder)
        before_p, after_p = _powers(u, t_before), _powers(u, t_after)
        taken = {k for k in before_p if k not in after_p}
        taken |= {k for k in before_p if k.startswith("discipline:") and k in after_p and after_p[k][1] != before_p[k][1]}
        given = _stolen_marks(h_after, target) - _stolen_marks(h_before, target)
        hb, ha = ((h_before or {}).get("abilities") or {}).get("disciplines") or {}, ((h_after or {}).get("abilities") or {}).get("disciplines") or {}
        rank_reasons = {o.get("path") for o in turn.get("state_changes") or [] if o.get("file") == h_rel and STEAL + target in str(o.get("reason") or "")}
        given |= {f"discipline:{d}" for d in ha if ha.get(d) != hb.get(d) and f"abilities.disciplines.{d}" in rank_reasons}
        if not taken or not given or {k.split(":", 1)[0] + ":" + k.split(":", 1)[1] for k in taken} != given:
            rep.error("STEAL_HALF", f"{power.get('name')}: o poder sai de {target} e entra em {holder} no mesmo turno — tirado: "
                                    f"{', '.join(sorted(taken)) or 'nada'}; posto (source {STEAL}{target}): {', '.join(sorted(given)) or 'nada'} "
                                    f"(rules/combat.json#outside_powers.steals_power)")
        mine = R.discipline_rank(u, h_before or {}, disc) if disc else top_rank(u, h_before)
        if R.trait_mechanics(u, power).get("steals_above"):  # a Gula: sem teto de rank, mas o vivo resiste até vencido
            _check_predation(c, turn, rep, power, holder, target, t_before)
            continue
        for k in sorted(taken):
            label, rank = before_p[k]
            if rank and (not mine or u.rank_index(rank) > u.rank_index(mine)):
                rep.error("STEAL_ABOVE", f"{power.get('name')}: {label} de {target} é {rank}, acima de {mine or 'nada'} de {holder} — "
                                         f"toma só o de rank igual ou menor (rules/combat.json#outside_powers.steals_power)")


def _check_predation(c, turn: dict, rep, power: dict, holder: str, target: str, t_before: dict | None) -> None:
    """Sem teto de rank, o vivo inteiro resiste: só morto, vencido (PV 0 ou uma condição de subdued) ou se entregando
    (rules/combat.json#outside_powers.steals_power.steals_above; plano Tensura §4)."""
    rule = rules(c.universe).get("steals_power") or {}
    t = t_before or {}
    held = {x.get("id") for x in t.get("conditions") or [] if isinstance(x, dict)}
    down = t.get("status") == "dead" or int(((t.get("stats") or {}).get("hp") or {}).get("current", 1)) <= 0 or \
        held & set(rule.get("subdued") or [])
    agreed = any(d.get("npc") == target and d.get("consent") for d in turn.get("npc_decisions") or [])
    if not down and not agreed:
        rep.error("PREDATION_RESISTED", f"{power.get('name')}: {target} está de pé e resiste — {holder} devora o que já morreu, quem "
                                        f"caiu (PV 0; {', '.join(rule.get('subdued') or [])}) ou quem se entrega (npc_decisions[] de "
                                        f"{target} com consent: true) (rules/combat.json#outside_powers.steals_power.steals_above)")
