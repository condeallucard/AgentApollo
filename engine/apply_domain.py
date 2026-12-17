"""Turno que mexe em domínio, política e economia: leis, selo, fama, tesouro, população, quest e o mundo em camadas (gm/governance.md, gm/domain.md)."""

from __future__ import annotations

import re

from . import rules as R
from .campaign import Campaign
from .errors import Report
from .domain import fame_records
from .validate import world_layer_gaps
from .apply_base import _reasons_for
from .apply_rolls import _rolled_elsewhere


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


def _place_sourced(c: Campaign, turn: dict, region: str, public: bool = False, name: str | None = None, fame: bool = False) -> bool:
    """Algo aconteceu ali neste turno (evento; com testemunhas se ``public``) ou a notícia chegou (rumor nascido neste
    turno na cadeia da região ou já entregue a ela) — SM §28: fama viaja por boca, nunca por decreto. O rumor só conta
    para o nome por que conhece o PC ('as'; None é o nome verdadeiro): o do Wyn não sobe a fama do herdeiro. Na fama
    (``fame``), o rumor entregue conta só se chegou no dia da última mudança de fama desse nome ali ou depois
    (social.json#fame.gain.lock): o que chegou antes já pagou."""
    for e in turn.get("events", []) or []:
        if (e.get("witnesses") or not public) and _in_place(c, region, e.get("location")):
            return True
    if any(_in_place(c, region, r.get("origin")) for r in turn.get("rumors", []) or [] if r.get("as") == name):
        return True
    chain = set(c.location_chain(region)) | {region}
    renamed = {r["rumor"]: r.get("as") for r in turn.get("rumors", []) or [] if r.get("rumor")}  # marcados neste turno
    since = _last_fame_day(c).get((name, region), -1) if fame else -1
    if fame and _public_sourced(c, turn, region, name, since):
        return True
    cited = {rid for o in turn.get("state_changes") or [] if o.get("file") == "world/fame.json"
             for rid in re.findall(r"(?<!\w)R\d{4}(?!\w)", str(o.get("reason") or ""))} if fame else set()
    pays = rumor_payments(c) if cited else {}
    for r in c.load("world/rumors.json", {"rumors": []}).get("rumors", []):
        if r.get("retracted") or renamed.get(r.get("id"), r.get("as")) != name:
            continue
        arrived = {x.get("to"): int(x.get("day", 0)) for x in r.get("reach") or []}
        arrived.setdefault(r.get("origin"), int(r.get("started_day", 0) or 0))
        here = chain & set(r.get("delivered") or [])
        if any(arrived.get(loc, since) >= since for loc in here):
            return True
        # o rumor citado na operação, entregue ali e ainda não pago (achado dante T000191: a fama de outro rumor depois da
        # chegada não o paga; social.json#fame.due.paid_by)
        if here and r.get("id") in cited and not r.get("fame_settled") and not any(
                n == name and _in_place(c, loc, region) for n, loc, _ in pays.get(r["id"], [])):
            return True
    return False


def _public_sourced(c: Campaign, turn: dict, region: str, name: str | None, since: int) -> bool:
    """O post com faixa que cobre a região é a notícia que chegou (leva 249, autor 01/12): o deste turno (a faixa do dado do
    reach) ou o gravado no dia da última mudança de fama desse nome ali ou depois. Só o do PC (about ou quem posta), ou o
    do nome em ``as`` (o grupo, o disfarce)."""
    from .opt_in import PUBLIC, reach_covers, story_owed

    pc = c.meta.get("player_character")
    rolls = {r.get("id"): r.get("reach") for r in turn.get("rolls", []) or [] if r.get("reach")}
    new = [dict(i, reach=rolls.get((i.get("reach") or {}).get("roll")) or i.get("reach"))
           for i in (kc.get("item") or {} for kc in turn.get("knowledge_changes", []) or []
                     if kc.get("holder") == PUBLIC and not kc.get("retract"))]
    old = [i for i in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", [])
           if int((i.get("learned") or {}).get("day", 0) or 0) >= since]
    cited = {k for o in turn.get("state_changes") or [] if o.get("file") == "world/fame.json"
             for k in re.findall(r"(?<!\w)K\d{4}(?!\w)", str(o.get("reason") or ""))}
    pays = rumor_payments(c) if cited else {}
    due = [i for i in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", [])  # o citado que esse país ainda não pagou
           if i.get("id") in cited and not any(n is None and loc == region for n, loc, _ in pays.get(i["id"], []))]
    if name is None and any(region in story_owed(c, i) for i in new + old + due):  # o país com história com o PC (#fame.by_story)
        return True
    return any(not i.get("retracted") and i.get("as") == name and (name or pc in [*(i.get("about") or []), (i.get("reach") or {}).get("poster")])
               and reach_covers(c, i.get("reach") or {}, region) for i in new + old)


def _fame_pairs(o: dict) -> list[tuple]:
    """(nome, região) que uma operação em world/fame.json toca (None é o nome verdadeiro)."""
    tree = o.get("value")
    for key in reversed([k for k in re.split(r"\.", str(o.get("path") or "")) if k]):
        tree = {key: tree}
    if not isinstance(tree, dict):
        return []
    pairs = [(None, loc) for loc in (tree.get("regions") or {})]
    return pairs + [(n, loc) for n, v in (tree.get("names") or {}).items() if isinstance(v, dict) for loc in (v.get("regions") or {})]


def rumor_payments(c: Campaign) -> dict:
    """rumor → [(nome, região, dia)] das operações de fama aplicadas que citam o id dele no reason
    (rules/social.json#fame.due.paid_by): achado dante T000191, o +8 do R0005 no dia 17 dava por pagos o R0003 e o R0004,
    chegados no dia 16, porque bastava a conta mudar depois da chegada."""
    out: dict = {}
    for rel in c.listdir("turns"):
        t = c.load(rel)
        if t.get("status") != "applied":
            continue
        day = int((t.get("clock_before") or {}).get("absolute_day", 0) or 0)
        for o in t.get("state_changes") or []:
            if o.get("file") != "world/fame.json":
                continue
            for rid in set(re.findall(r"(?<!\w)[RK]\d{4}(?!\w)", str(o.get("reason") or ""))):
                out.setdefault(rid, []).extend((n, loc, day) for n, loc in _fame_pairs(o))
    return out


def _last_fame_day(c: Campaign) -> dict:
    """(nome, região) → dia da última mudança de fama aplicada ali (None é o nome verdadeiro). Ensaio do recado nº 22: R0001
    e R0002, entregues em Ars nos dias 8 e 9 e já pagos, liberavam qualquer subida do renome Quincy em Ars (o T000115 do dia
    16, e o +2 do duelo). O entregue que ainda não pagou segue valendo num turno depois (klein T000105, T000112, T000145:
    'rumor:R… chegou a Ars', medido em 2026-11-05)."""
    last: dict = {}
    for rel in c.listdir("turns"):
        t = c.load(rel)
        if t.get("status") != "applied":
            continue
        day = int((t.get("clock_before") or {}).get("absolute_day", 0) or 0)
        for o in t.get("state_changes") or []:
            if o.get("file") != "world/fame.json":
                continue
            for p in _fame_pairs(o):
                last[p] = max(last.get(p, -1), day)
    return last


def _check_fame_and_devotion(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Renome e reputação mudam por feito no lugar ou rumor que chegou (SM §28); devoção sobe devagar e por cena
    pública, lenda ou estação (SM §30-C) — rules/social.json#fame.sourcing, rules/domain.json#popular_sentiment.devotion.
    A fama da criação também nasce de feito (evento com happened) ou de rumor (decisão do autor, 2026-11-13)."""
    if "world/fame.json" in originals and not any(r.startswith("sete_potencias:") for r in _reasons_for(turn, "world/fame.json")):
        before = {(n, loc): rec for n, loc, rec in fame_records(originals["world/fame.json"] or {})}
        cycled = {o.get("path") for o in turn.get("state_changes") or [] if str(o.get("reason") or "").startswith(("empresa:", "marco:"))}
        for name, region, rec in fame_records(c.load("world/fame.json", {})):
            if name is None and f"regions.{region}" in cycled:
                continue  # a empresa do PC, rolada pelo engine (rules/company.json#tasks), e o marco (engine fame --marco)
            b = before.get((name, region)) or {"renome": 0, "reputacao": 50}
            if name is None and (name, region) not in before and _is_home(c, region) \
                    and any(r.startswith("origem:") for r in _reasons_for(turn, "world/fame.json")):
                continue  # como o país de origem vê o PC é escolha do jogador na sessão zero (social.json#fame.by_story.home)
            grew = int(rec.get("renome", 0) or 0) > int(b.get("renome", 0) or 0)
            if (grew or rec.get("reputacao") != b.get("reputacao", 50)) and not _place_sourced(c, turn, region, name=name, fame=True):
                rep.error("FAME_UNSOURCED", f"fama em {region}{f' (como {name})' if name else ''} muda sem feito ali nem rumor que tenha "
                                            f"chegado: fama viaja por boca, local em dias, regional em meses (SM §28; exceção: reason "
                                            f"sete_potencias:<assento>)")
    if ((turn.get("intent") or {}).get("type") or "").startswith("creation."):
        return
    dev = c.universe.rules("domain").get("popular_sentiment", {}).get("devotion", {})
    step = int(dev.get("max_step_per_turn", 100))
    steps = c.universe.rules("domain").get("popular_sentiment", {}).get("approval", {}).get("steps") or {}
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
            # a aprovação anda pelo alcance da decisão (leva B; no j3, o +2/+2 do T10 saiu de cabeça)
            moved = int(sent.get("aprovacao", 50) or 0) - int(old[region].get("aprovacao", 50) or 0)
            touch = ("sentimento", f"sentimento.{region}", f"sentimento.{region}.aprovacao")
            allowed = sum(int(steps.get(str(o["reason"])[len("alcance:"):], 0)) for o in turn.get("state_changes", []) or []
                          if o.get("file") == rel and o.get("path") in touch and str(o.get("reason") or "").startswith("alcance:"))
            if abs(moved) > allowed:
                rep.error("APPROVAL_STEP", f"{rel}: aprovação em {region} {moved:+d} num turno, com passo {allowed}: a decisão pública "
                                           f"move pelo alcance, reason alcance:<local|regiao|reino> no op (±{'/±'.join(map(str, steps.values()))}; "
                                           f"rules/domain.json#popular_sentiment.approval)")


def _is_home(c: Campaign, region: str) -> bool:
    pc = c.character(c.meta.get("player_character") or "") or {}
    return (pc.get("profile") or {}).get("home_country") == region


def _check_fame_audience(c: Campaign, turn: dict, rep: Report) -> None:
    """FAME_AUDIENCE: a fama num país com história com o PC, por fato nascido fora dele, diz o público que se importou e por quê,
    com a relação gravada: a história decide, e o engine não deixa o Mestre esquecer (social.json#fame.by_story; autor 16/12)."""
    from .opt_in import PUBLIC, story_countries, story_owed

    rule = c.universe.rules("social")["fame"].get("by_story") or {}
    stories = story_countries(c) if rule else {}
    items = {i.get("id"): i for i in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", [])} if stories else {}
    for o in turn.get("state_changes") or []:
        reason = str(o.get("reason") or "")
        if not stories or o.get("file") != "world/fame.json":
            continue
        cited = [items[k] for k in re.findall(r"(?<!\w)K\d{4}(?!\w)", reason) if k in items]
        for loc in sorted({loc for n, loc in _fame_pairs(o) if n is None and loc in stories and any(loc in story_owed(c, i) for i in cited)}):
            said = re.search(r"publico:(\w+)((?:\s+\S+){3})", R.fold(reason))
            if not said or said[1] not in rule["audiences"]:
                rep.error("FAME_AUDIENCE", f"fama em {loc} por {', '.join(i['id'] for i in cited)}: diga no reason público:<"
                                           f"{'|'.join(rule['audiences'])}> e o porquê, pela história do PC com o país (social.json#fame.by_story)")
            if not stories[loc].get("relation"):
                rep.error("FAME_AUDIENCE", f"regions.{loc} sem relation: como o país vê o PC e por quê (social.json#fame.by_story)")


def _check_fame_due(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Rumor sobre o PC que chegou e não mexeu na fama: o turno seguinte avisa (validate) e, a partir de
    rules/social.json#fame.due.refuse_turns turnos de cena depois da chegada, o apply recusa até gravar a fama desse nome ali
    ou quitar o rumor com motivo (achado dante T000176–T000179; escolha do autor, 2026-11-07)."""
    from .sm_rules import fame_due, fame_due_label

    due = c.universe.rules("social")["fame"].get("due") or {}
    itype = str((turn.get("intent") or {}).get("type") or "")
    if not due or itype.startswith(("meta.", "creation.", "world.", *(due.get("exempt") or []))):
        return
    paid = {(rid, n, loc) for o in turn.get("state_changes") or [] if o.get("file") == "world/fame.json"  # só o que cita o rumor
            for rid in re.findall(r"(?<!\w)[RK]\d{4}(?!\w)", str(o.get("reason") or "")) for n, loc in _fame_pairs(o)}
    late = [d for d in fame_due(c) if d["turns"] + 1 >= int(due.get("refuse_turns", 2))
            and not any(rid == d["rumor"] and n == d["name"] and (loc == d["loc"] if d.get("story") else
                        loc not in d.get("apart", ()) and _in_place(c, loc, d["loc"])) for rid, n, loc in paid)]
    if late:
        rep.error("FAME_OVERDUE", f"fama devida: {' · '.join(fame_due_label(d) for d in late)} — {due.get('how', '')} "
                                  f"(rules/social.json#fame.due)")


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
        paid = [str(o.get("reason") or "") for o in turn.get("state_changes") or []]
        b_cap = {x.get("id"): int(x.get("capital_copper", 0) or 0) for x in before.get("investimentos") or [] if isinstance(x, dict)}
        for x in after.get("investimentos") or []:
            key = f"investimento:{x.get('id')}" if isinstance(x, dict) else ""
            if key and int(x.get("capital_copper", 0) or 0) > b_cap.get(x.get("id"), 0) \
                    and not any(re.match(rf"{re.escape(key)}(?!\w)", r) for r in paid):
                rep.error("INVESTMENT_UNPAID", f"{rel}: o capital de {x.get('id')} sobe sem quem pague: no mesmo turno, inc "
                                               f"tesouro_copper (ou money.copper do PC) negativo com reason '{key}' "
                                               f"(rules/domain.json#investment)")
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


def _check_quest_card(c: Campaign, rep: Report, originals: dict) -> None:
    """O pedido de guilda nasce inteiro (rules/guild.json#quest_card; recado nº 9, dante_silbern T000031–T000035: 7 oráculos
    e 4 turnos para um papel). Só na criação: quest antiga sem briefing segue valendo."""
    for rel, before in originals.items():
        q = c.load(rel, {}) if rel.startswith("quests/") and not before else {}
        if q.get("type") == "guild" and not str(q.get("briefing") or "").strip():
            rep.error("QUEST_NO_BRIEFING", f"{q.get('id')}: pedido de guilda nasce com o papel inteiro em 'briefing' (tipo, alvo, "
                                           f"local, prova, prazo; recompensa rolada na faixa do rank) no turno em que aparece "
                                           f"(rules/guild.json#quest_card)", rel)


def _check_feat_marked(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Recado nº 22 do Designer: eco, recompensa e fama só ligam depois da marca 'feat', que o Mestre põe à mão; na dante,
    1 feito em 133 turnos. FEAT_UNMARKED: o lote fecha o encontro diante de quem é de fora (nem o PC, nem a casa dele, nem
    quem lutou) ou conclui quest A+, sem feito no lote. Medido em 2026-11-05: 2 disparos nas três mesas (dante T000128, klein
    T000019, o duelo de honra), os dois feitos; o pulo de dia que só fecha a ficha do encontro (klein T000200) fica de fora.
    FEAT_NO_RUMOR: feito sem rumor nascido no lote (o rumor anda em horas numa cidade grande, social.json#fame.travel)."""
    from .sm_rules import feat_undecided, house_of_pc, system_witness

    itype = str((turn.get("intent") or {}).get("type") or "")
    if itype.startswith(("creation.", "meta.", "skip.", "world.")):
        return
    events = turn.get("events") or []
    if any(e.get("feat") for e in events):
        born = turn.get("rumors") or [op for op in turn.get("state_changes") or [] if op.get("file") == "world/rumors.json"]
        if not born:
            rep.warn("FEAT_NO_RUMOR", "feito no lote sem rumor: quem viu conta (rumor --origin <lugar> --about <pc> --event @n), e "
                                      "a fama sobe pelo rumor que chega (rules/social.json#fame.travel)")
        return
    if any(e.get("feat") is False for e in events):  # 'feat': false é a resposta do Mestre (DEV-20261201-SL-22, klein T000071)
        return
    why = []
    if "world/encounter.json" in originals:
        before = originals["world/encounter.json"] or {}
        if before.get("active") and not (c.load("world/encounter.json", {}) or {}).get("active"):
            inside = {c.meta.get("player_character")} | house_of_pc(c) | {p.get("id") for p in before.get("participants") or []}
            outside = sorted({w for e in events for w in e.get("witnesses") or []} - inside - {None})
            if outside:
                why.append(f"o encontro fecha diante de {', '.join(outside[:4])}")
            elif system_witness(c, before.get("participants")):
                why.append("o encontro do Jogador fecha, e o Sistema é a testemunha (rules/system.json#feat_payment.witness)")
    ranks = c.universe.guild_ranks
    for rel, before in originals.items():
        q = c.load(rel, {}) if rel.startswith("quests/") else {}
        if q.get("status") == "completed" and (before or {}).get("status") != "completed" and q.get("rank") in ranks \
                and "A" in ranks and ranks.index(q["rank"]) >= ranks.index("A"):
            why.append(f"a quest {q.get('id')} ({q['rank']}) se conclui")
    why += [f"events[{i}] é público, do PC, de importância {e.get('importance')}" for i, e in enumerate(events) if feat_undecided(c, e)]
    if why:
        rep.warn("FEAT_UNMARKED", f"{'; '.join(why)}, e nenhum evento do lote tem 'feat': se foi feito do PC ou da casa dele, "
                                  f"--extra '{{\"feat\": true, \"feat_rank\": \"<rank>\"}}' no evento (liga eco, recompensa e fama; "
                                  f"rules/social.json#victory_echo.feat); se não foi, siga (no evento público de peso, 'feat': false)")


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
        how = q.get("resolved_by")  # a arte que resolveu, ou "sem_resistencia" (gm/dice.md, "Quando NÃO rolar")
        if how == "sem_resistencia" or how in auto or (not how and diff and len(auto) == len(diff)) or \
                _rolled_elsewhere(c, turn, pc, how, [q.get("accepted_by"), *(q.get("party") or [])]):
            continue
        said = f"{how} {arts[how]} fica {diff[how]:+d}" if how in diff else ("sem 'resolved_by'" if not how else f"'{how}' não é arte da ficha "
                                                                             "nem dado conferido")
        rep.warn("QUEST_SCALE", f"{q.get('id')} ({q['rank']} = {task}) concluída sem dado do PC ({said}): só é automática pela arte "
                                f"{gap}+ ranks acima ({', '.join(f'{a} {arts[a]}' for a in auto) or 'nenhuma'}), gravada em "
                                f"resolved_by; com outra arte, role check --vs-rank {task}; o PC ou o grupo da quest (party) rolou "
                                f"antes: \"dado:T…[,T…]\"; "
                                f"aliados rolaram neste turno: \"aliados\"; sem resistência real, \"sem_resistencia\" "
                                f"(rules/ranks.json#scale_resolution)")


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
            div = float(R.world_pace(c.universe, c.meta.get("config"))["divide"])  # rules/calendar.json#world_pace
            first, wave = (max(1, round(int(rules.get(k, d)) / div)) for k, d in (("first_migrants_days", 14), ("wave_days", 60)))
            if elapsed < first or (share > float(rules.get("wave_share", 0.1)) and elapsed < wave):
                rep.error("ATTRACTION_TOO_FAST", f"{rel}: +{share:.0%} de gente {elapsed} dia(s) após a campanha {migr[0]}: primeiros migrantes "
                                                 f"em {first} dias, onda em {wave} (SM §30; ritmo do mundo, rules/calendar.json#world_pace)")
        elif not any(":" in r for r in reasons) and share > float(rules.get("organic_share_per_turn", 0.02)):
            rep.error("POPULATION_JUMP", f"{rel}: população {old}→{new} (+{share:.0%}) sem causa (migracao:, conquista:, crescimento:) — "
                                         f"crescimento orgânico é lento (SM §30)")


def _check_treaties(c: Campaign, rep: Report, originals: dict) -> None:
    """Tratado novo diz as obrigações (rules/domain.json#treaty_obligations; achado dante_silbern T000231–T000234: a ponte e
    os 40 guardas da Coroa ficaram sem data). O antigo sem a lista só avisa no validate."""
    for rel, before in originals.items():
        if not rel.startswith("world/domains/"):
            continue
        old = {(t.get("com"), t.get("dia")) for t in (before or {}).get("tratados") or []}
        for t in (c.load(rel, {}) or {}).get("tratados") or []:
            if (t.get("com"), t.get("dia")) not in old and "obrigacoes" not in t:
                rep.error("TREATY_OBLIGATIONS", f"{rel}: tratado novo com {t.get('com')} sem 'obrigacoes' [{{quem, o_que, schedule | "
                                                f"sem_prazo}}]: a obrigação com prazo vira agendamento neste turno, e [] se não há "
                                                f"(rules/domain.json#treaty_obligations)")


def _check_position_scope(c: Campaign, turn: dict, rep: Report) -> None:
    """creation.posicao liga fama e domínio iniciais numa mesa que já começou: só toca os arquivos da posição e os títulos do
    PC; o resto da criação (ficha, rank, treino) não se reescreve por ele (rules/origins.json#starting_position)."""
    if ((turn.get("intent") or {}).get("type") or "") != "creation.posicao":
        return
    files = tuple(c.universe.rules("origins")["starting_position"]["files"])
    pc = c.character_path(c.meta.get("player_character") or "")
    for o in turn.get("state_changes") or []:
        f, path = str(o.get("file") or ""), str(o.get("path") or "")
        if not f.startswith(files) and not (f == pc and re.match(r"titles(?![\w])", path)):
            rep.error("POSITION_SCOPE", f"creation.posicao toca {f}{'#' + path if path else ''}: só {', '.join(files)} e os títulos do PC "
                                        f"(rules/origins.json#starting_position)")


def _check_world_layers(c: Campaign, turn: dict, rep: Report) -> None:
    """A criação entrega o mundo em camadas (rules/domain.json#political_discipline): o creation.world deixa um poder de
    cada camada exigida, cada um com a ficha inteira. Fora dele, o validate avisa (WORLD_LAYERS)."""
    if ((turn.get("intent") or {}).get("type") or "") == "creation.world":
        for gap in world_layer_gaps(c):
            rep.error("WORLD_LAYERS", f"criação: {gap} (gm/character_creation.md, creation.world; poderes do cânone)")
