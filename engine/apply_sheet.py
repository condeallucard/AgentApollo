"""Ficha no turno: morte, treino, liberação, patrono, bênção, absorção, herança, vínculo, casamento e promoção."""

from __future__ import annotations

import json
import re
from pathlib import PurePosixPath

from . import festival
from . import rules as R
from .campaign import Campaign
from .errors import EngineError, Report
from .apply_npc import _entering, _senses_host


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
        if before is None and any(o.get("file") == rel and o.get("op") == "append" and o.get("path") == "conditions"
                                  and (o.get("value") or {}).get("id") == "morrendo" for o in turn.get("state_changes") or []):
            before = {"successes": 0, "failures": 0}  # caiu neste turno e a vez dele veio depois (DEV-20261217-SL-92, klein T000260)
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


def _check_pool_gain(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """O ponto de atributo que sobe a máxima de um recurso (o PV pela VIT, o recurso pela INT) sobe a atual o mesmo tanto, em todo
    universo (decisão do autor 2026-12-04, pop-up da leva 282; DEV-20261204-SL-46, klein T000147: INT 54 → 64, máxima 654 → 814 e a
    atual parada em 654). Pede um 'inc' de pelo menos o ganho na atual, ou um 'set' dela (a cura do nível)."""
    if str((turn.get("intent") or {}).get("type") or "").startswith(("creation.", "meta.retcon")):  # a ficha nasce; o retcon reescreve
        return
    ops = turn.get("state_changes") or []
    files = {o.get("file") for o in ops if str(o.get("path") or "").startswith("stats.attributes")
             and str(o.get("file") or "").startswith("entities/characters/")}
    for rel in sorted(f for f in files if f):
        before = originals.get(rel) if rel in originals else None
        if before is None:
            continue
        after = c.load(rel, {})
        for key, label in {"hp": "PV", "mana": c.universe.resource["label"]}.items():
            old = int((((before.get("stats") or {}).get(key) or {}).get("max")) or 0)
            new = int((((after.get("stats") or {}).get(key) or {}).get("max")) or 0)
            gain = new - old
            if gain <= 0:
                continue
            here = [o for o in ops if o.get("file") == rel and o.get("path") == f"stats.{key}.current"]
            if any(o.get("op") == "set" for o in here) or sum(int(o.get("value") or 0) for o in here
                                                            if o.get("op") == "inc" and int(o.get("value") or 0) > 0) >= gain:
                continue
            who = rel.rsplit("/", 1)[-1][:-5]
            rep.error("POOL_GAIN_MISSING", f"{who}: o atributo subiu a {label} máxima {old} → {new} e a atual não acompanhou: "
                                           f"op inc {who} stats.{key}.current {gain} --reason \"ganho:{key}.max\" no mesmo turno "
                                           f"(rules/attributes.json#pool_gain)")


def _condition_share(c: Campaign, turn: dict, rep: Report) -> None:
    """A condição que guarda parte de um recurso (rules/combat.json#conditions.<id>.share: o campo da parte e a reserva) devolve
    a sobra ao dono quando o turno baixa o count ou a remove, até o teto: o engine põe o inc (by rules) antes de aplicar. E a
    condição com ends_on que a ação ou a narração desfaz e fica na ficha ganha CONDITION_NARRATED_END (decisão do autor,
    2026-12-31, leva 375; shaka T000035: o Kage Bunshin desfeito só na prosa, a condição clones na ficha até o T000043 e os 6987
    de chakra do clone sem voltar; cânone: a sobra volta, Naruto cap. 433)."""
    from .ops import apply_op

    conds = c.universe.rules("combat").get("conditions") or {}
    shared = {k: v for k, v in conds.items() if isinstance(v, dict) and (v.get("share") or v.get("ends_on"))}
    if not shared:
        return
    ops = turn.setdefault("state_changes", [])
    said = "\n".join([str(turn.get("player_input") or "")] + [ln for ln in str(turn.get("narrative") or "").splitlines()
                                                               if not re.match(r"\s*\d+\.\s", ln)])  # o menu não desfaz
    for cid, ch in c.characters().items():
        held = {x.get("id"): x for x in ch.get("conditions") or [] if isinstance(x, dict) and x.get("id") in shared}
        if not held:
            continue
        rel = c.character_path(cid)
        after = ch
        for o in (o for o in list(ops) if o.get("file") == rel):
            try:
                after = apply_op(after, o)[0]
            except Exception:  # noqa: BLE001 — o op ruim o _apply_ops recusa com a mensagem dele
                pass
        now = {x.get("id"): x for x in after.get("conditions") or [] if isinstance(x, dict)}
        for k, x in held.items():
            rule, left = shared[k], now.get(k)
            gone = int(x.get("count", 1) or 0) - (int(left.get("count", 1) or 0) if left else 0)
            ends = [p for p in rule.get("ends_on") or [] if re.search(p, said, re.I)]
            if ends and gone <= 0:
                rep.warn("CONDITION_NARRATED_END", f"{cid}: a ação ou a narração desfaz {k} e a condição fica na ficha: "
                                                   f"op remove {cid} conditions[id={k}] (ou baixe o count) no mesmo turno "
                                                   f"(rules/combat.json#conditions.{k}.end)")
            share = rule.get("share") or {}
            if gone <= 0 or not share:
                continue
            pool = share["pool"]  # a reserva que a regra declara
            st = (after.get("stats") or {}).get(pool) or {}
            back = min(int(x.get(share["field"]) or 0) * gone, max(0, int(st.get("max") or 0) - int(st.get("current") or 0)))
            if back > 0 and not any(o.get("file") == rel and o.get("path") == f"stats.{pool}.current"  # a volta já gravada
                                    and (o.get("op") == "set" or int(o.get("value") or 0) > 0) for o in ops):
                ops.append({"by": "rules", "op": "inc", "file": rel, "path": f"stats.{pool}.current", "value": back,
                            "reason": f"rules/combat.json#conditions.{k}.share: a sobra de {gone} volta ao desfazer"})
                rep.warn("SHARE_RETURNED", f"💧 {cid}: {k} desfeito ({gone}) devolve {back} a stats.{pool}.current, até o teto "
                                           f"(rules/combat.json#conditions.{k}.share)")


def _check_asleep(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Quem dorme não age, não vê nem decide: o turno que o põe em ação o acorda (rules/combat.json#conditions.dormindo).
    Achado dante_silbern T000089: Gerard e Pernida dormiam desde o T000045 e agiram em 6 turnos; a klein nunca usou a condição."""
    def asleep(doc):
        return next((x for x in (doc or {}).get("conditions") or [] if isinstance(x, dict) and x.get("id") == "dormindo"), None)

    if (turn.get("intent") or {}).get("type", "").startswith("meta.retcon"):  # o retcon corrige o passado, não age agora
        return  # (don_asura T000287: ampliar o alcance da Voz do Festival pedia set intent.actor "" com o Don dormindo)
    acting = [d.get("npc") for d in turn.get("npc_decisions") or []]
    acting += [w for e in turn.get("events") or [] for w in (e.get("actors") or []) + (e.get("witnesses") or [])]
    seeing = {w for e in turn.get("events") or [] for w in e.get("witnesses") or [] if w not in (e.get("actors") or [])}
    for who in dict.fromkeys(filter(None, acting)):
        rel = f"entities/characters/{who}.json"
        was = asleep(originals.get(rel) if rel in originals else c.load(rel, {}))
        now = c.load(rel, {})
        auto = any(isinstance(x, dict) and x.get("id") == "automatico" for x in now.get("conditions") or [])
        # quem adormece neste turno age antes de dormir; no automático o corpo age pelo assistente, mas não assiste: o dono
        # dormindo não vê nem ouve (TNS-20261114-01; o saber vem do relato, apply_memory._slept_through)
        if was and asleep(now) and (not auto or who in seeing):
            rep.error("ASLEEP_ACTS", f"{who} dorme desde '{was.get('source') or '?'}' e age, vê ou decide neste turno: acorde-o no "
                                     f"lote (op remove {who} conditions[id=dormindo] --reason \"<o que o acordou>\") ou tire-o de "
                                     f"actors, witnesses e npc_decisions (rules/combat.json#conditions.dormindo)")


def _check_sealed(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """O ser preso num selo pensa e decide por dentro, mas não age nem assiste fora dele (rules/combat.json#conditions.selado;
    o Veldora no Estômago, TNS-20261114-02). O turno que o liberta (op remove) o deixa agir. Com shares_senses_with: <portador>
    (o portador abriu os sentidos, DEV-20261114-03) ele testemunha o evento em que o portador está, sem agir."""
    events = turn.get("events") or []
    for who in dict.fromkeys(w for e in events for w in (e.get("actors") or []) + (e.get("witnesses") or [])):
        rel = c.character_path(who)
        held = [x for x in (c.load(rel, {}) or {}).get("conditions") or [] if isinstance(x, dict) and x.get("id") == "selado"]
        host = _senses_host(c, who)
        if held and host and all(who not in (e.get("actors") or []) and host in (e.get("actors") or []) + (e.get("witnesses") or [])
                                 for e in events if who in (e.get("actors") or []) + (e.get("witnesses") or [])):
            continue
        if held:
            rep.error("SEALED_ACTS", f"{who} está selado ('{held[0].get('source') or '?'}'{', dentro de ' + held[0]['inside'] if held[0].get('inside') else ''}): "
                                     f"pensa e decide por dentro (npc), não age nem vê fora; liberte-o no lote (op remove {who} "
                                     f"conditions[id=selado] --reason libertacao:<o que abriu>) ou tire-o de actors e witnesses; "
                                     f"para assistir pelos sentidos do portador: shares_senses_with na condição e só em witnesses "
                                     f"de evento com o portador (rules/combat.json#conditions.selado)")


def _spend_daily_medium(u, rep: Report, rel: str, ops_here: list[dict], after: dict, daily: dict) -> dict[str, int]:
    """Treino por dia (rules/progression.json#training_clock.daily; decisão do autor, 2026-11-29, P-08): o menor sobe o
    atributo até minor_attribute_max; o médio ('treino_medio:<arte>') sobe o domínio até medium_domain_max ou o atributo até
    medium_attribute_max, com a fonte acima do menor; além disso, só marco maior. Devolve os médios gastos por arte."""
    attrs = (after.get("stats") or {}).get("attributes") or {}
    lo, hi, top = int(daily["minor_attribute_max"]), int(daily["medium_attribute_max"]), daily["medium_domain_max"]
    where = "(rules/progression.json#training_clock.daily)"
    medio: dict[str, int] = {}
    for o in ops_here:
        reason, path = str(o.get("reason") or ""), str(o.get("path") or "")
        attr = path.removeprefix("stats.attributes.") if path.startswith("stats.attributes.") else None
        value = int(attrs.get(attr, 0) or 0) if attr else 0
        if reason == f"treino:{CONTROL_ART}" and (u.rules("magic").get("control") or {}).get("steps"):
            rep.error("TRAINING_SPEND", f"{rel}: treino de controle não dá atributo nem técnica: o sucesso conta para o degrau da escada "
                                        f"(rules/magic.json#control.steps)")
        if reason.startswith("treino:") and attr and value > lo:
            rep.error("TRAINING_CEILING", f"{rel}: {attr} {value} passa do treino comum ({lo}); acima, o médio com a fonte "
                                          f"('treino_medio:<arte>:<{'|'.join(daily['medium_sources'])}>:<qual>') {where}")
        if not reason.startswith("treino_medio:"):
            continue
        art, *src = reason.removeprefix("treino_medio:").split(":", 2)
        medio[art] = medio.get(art, 0) + 1
        if attr and value > hi:
            rep.error("TRAINING_CEILING", f"{rel}: {attr} {value} passa de {hi}: acima, só marco maior {where}")
        elif attr and value > lo and not (len(src) == 2 and src[0] in daily["medium_sources"] and src[1].strip()):
            rep.error("TRAINING_CEILING", f"{rel}: {attr} de {lo + 1} a {hi} pede a fonte no médio: reason "
                                          f"'treino_medio:{art}:<{'|'.join(daily['medium_sources'])}>:<qual>' {where}")
        elif not attr and path == f"abilities.disciplines.{art}" \
                and u.rank_index(((after.get("abilities") or {}).get("disciplines") or {}).get(art)) > u.rank_index(top):
            rep.error("TRAINING_CEILING", f"{rel}: o médio sobe o domínio em {art} até {top}; acima, marco maior {where}")
        elif not attr and path == "stats.mana.control" and art == CONTROL_ART:
            continue  # o degrau da escada: _check_control_step
        elif not attr and path != f"abilities.disciplines.{art}":
            rep.error("TRAINING_SPEND", f"{rel}: o médio de treino ('treino_medio:{art}') sobe um atributo ou o domínio em {art} "
                                        f"(abilities.disciplines.{art}) {where}")
    return medio


CONTROL_ART = "controle"


def _check_control_step(u, rep: Report, rel: str, ops_here: list[dict], before: dict, after: dict) -> None:
    """A escada de controle (leva 331, N2b; NARUTO RPG §6: o controle sobe SÓ com exercício de precisão): onde o universo dá
    rules/magic.json#control.steps, o controle muda um degrau por médio de treino em 'controle' ('treino_medio:controle'),
    ou por marco ('marco:<nível>:<feito>'); nunca de outro jeito nem dois de uma vez."""
    steps = ((u.rules("magic").get("control") or {}).get("steps")) or []
    if not steps:
        return
    old, new = (((d.get("stats") or {}).get("mana") or {}).get("control") for d in (before, after))
    if old == new or not before:
        return
    order = list(u.rules("magic")["control"]["multipliers"])
    reasons = [str(o.get("reason") or "") for o in ops_here if o.get("path") == "stats.mana.control"]
    where = "(rules/magic.json#control.steps)"
    if any(r.startswith("marco:") for r in reasons):
        return
    if not any(r.startswith(f"treino_medio:{CONTROL_ART}") for r in reasons):
        rep.error("CONTROL_BY_TRAINING", f"{rel}: o controle {old} → {new} só muda pelo médio de treino em controle "
                                         f"(engine train --art controle; reason 'treino_medio:{CONTROL_ART}') ou por marco {where}")
    elif old in order and new in order and order.index(new) != order.index(old) + 1:
        rep.error("CONTROL_BY_TRAINING", f"{rel}: o médio sobe UM degrau da escada: {old} → {order[order.index(old) + 1] if order.index(old) + 1 < len(order) else old}, "
                                         f"não {new} {where}")


def _check_learning(c: Campaign, rep: Report, rel: str, turn: dict, before: dict, after: dict) -> set[str]:
    """O aprendizado de jutsu (leva 331 (N2b); rules/progression.json#training_clock.daily.learn): training.<arte>.learning.<jutsu>
    só anda pelos pares de d20 do engine train --jutsu, e a tabela dá o fim. Devolve os jutsus com o aprendizado completo."""
    from .checks import learn_need, learn_successes

    u, cid = c.universe, after.get("id")
    done: set[str] = set()
    rolls = [r for r in turn.get("rolls", []) or [] if r.get("actor") == cid and (r.get("training") or {}).get("jutsu")]
    arts = {a for d in (before, after) for a, v in (d.get("training") or {}).items() if isinstance(v, dict) and v.get("learning")}
    for art in arts | {r["training"]["art"] for r in rolls}:
        old, new = ((((d.get("training") or {}).get(art) or {}).get("learning") or {}) for d in (before, after))
        for jid in set(old) | set(new):
            mine = [r for r in rolls if r["training"]["art"] == art and r["training"]["jutsu"]["id"] == jid]
            want, carry = int((old.get(jid) or {}).get("successes", 0)), float((old.get(jid) or {}).get("sobra", 0))
            for r in mine:
                raw = learn_successes(r.get("dice") or [], int(r["training"]["weekly_mod"]), int(r["training"]["dc"]),
                                      r["training"]["jutsu"]["mode"])
                n, carry = R.daily_credit(raw * R.training_yield(u, before, int(r["training"]["from_day"]), 1)[0][0], carry)
                want += n
            got = new.get(jid) or {}
            if not mine and got != (old.get(jid) or {}):
                rep.error("TRAINING_CLOCK", f"{rel}: training.{art}.learning.{jid} mudou sem rolagem: anda só pelo engine train --jutsu")
                continue
            if mine and (got.get("mode") != mine[-1]["training"]["jutsu"]["mode"]
                         or got.get("rank") != (u.canon_get(jid) or {}).get("rank")):
                rep.error("TRAINING_CLOCK", f"{rel}: training.{art}.learning.{jid}: o modo e o rank são os da última rolagem e do cânone")
            if mine and r["training"]["weekly_mod"] != R.training_mod(u, before, art)[0]:
                rep.error("TRAINING_CLOCK", f"{rel}: rolagem de {jid} com modificador {r['training']['weekly_mod']} ≠ {R.training_mod(u, before, art)[0]} da ficha")
            if int(got.get("successes", 0)) != want:
                rep.error("TRAINING_CLOCK", f"{rel}: training.{art}.learning.{jid}.successes = {got.get('successes', 0)}, mas os pares de d20 "
                                            f"dão {want} — anda só pelo engine train --jutsu")
            need = learn_need(u, str((u.canon_get(jid) or {}).get("rank")), str(got.get("mode"))) if got else None
            if need is not None and int(got.get("successes", 0)) >= need:
                done.add(jid)
    return done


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
    from .grimoire import learned_art

    daily = R.training_daily(u, c.meta.get("config") or {}, after) or {}
    learning = _check_learning(c, rep, rel, turn, before, after) if daily.get("learn") else set()
    for t in (after.get("abilities") or {}).get("techniques", []) or []:  # técnica nova com origem no treino (ou no Grimório)
        if isinstance(t, dict) and t.get("name") not in old_tech and str(t.get("source") or "").startswith(("treino:", "grimorio:")):
            art = t["source"].removeprefix("treino:") if t["source"].startswith("treino:") else learned_art(after, t)
            if art and daily.get("learn") and t["source"].startswith("treino:"):
                if t.get("canon_ref") not in learning:
                    rep.error("JUTSU_UNLEARNED", f"{rel}: '{t.get('name')}' com source treino:{art} sem o aprendizado completo: o jutsu de outro "
                                                 f"sai de engine train --jutsu até a tabela (training.{art}.learning, canon_ref); o próprio é "
                                                 f"criada:<projeto> (rules/progression.json#training_clock.daily.learn)")
                continue
            if art:
                spent[art] = spent.get(art, 0) + 1
    medio = _spend_daily_medium(u, rep, rel, ops_here, after, daily) if daily else {}
    _check_control_step(u, rep, rel, ops_here, before, after)
    b_clocks, a_clocks = ({a: v.get("clock") for a, v in (doc.get("training") or {}).items() if isinstance(v, dict)} for doc in (before, after))
    rolls = [r for r in turn.get("rolls", []) or [] if r.get("actor") == cid and isinstance(r.get("training"), dict)]
    arts = set(spent) | set(medio) | {a for a in set(b_clocks) | set(a_clocks) if b_clocks.get(a) != a_clocks.get(a)} | {r["training"].get("art") for r in rolls}
    for art in sorted(a for a in arts if a):
        clock = b_clocks.get(art) or {}
        mod = R.training_mod(u, before, art)[0]
        for r in (r for r in rolls if r["training"].get("art") == art and not r["training"].get("jutsu")):
            if r["training"].get("weekly_mod") != mod:
                rep.error("TRAINING_CLOCK", f"{rel}: rolagem de treino em {art} com modificador {r['training'].get('weekly_mod')} ≠ {mod} da ficha")
            dice = r.get("dice") or []
            factors = R.training_yield(u, before, int(r["training"].get("from_day", c.today())), len(dice),
                                       tutor=bool(r["training"].get("tutor")))[0]
            clock = R.training_advance(u, clock, dice, mod, factors)
        expected = {"progress": int(clock.get("progress", 0)), "marcos": int(clock.get("marcos", 0)),
                    "pendentes": int(clock.get("pendentes", 0)) - spent.get(art, 0)}
        if daily:
            expected["medios"] = int(clock.get("medios", 0)) - medio.get(art, 0)
        got = {k: int((a_clocks.get(art) or {}).get(k, 0)) for k in expected}
        if expected["pendentes"] < 0 or expected.get("medios", 0) < 0:
            rep.error("TRAINING_SPEND", f"{rel}: marco de treino em {art} gasto sem marco pendente (menor {spent.get(art, 0)}, "
                                        f"médio {medio.get(art, 0)}; o relógio fecha marco pelo engine train; "
                                        f"rules/progression.json#training_clock)")
        elif got != expected:
            rep.error("TRAINING_CLOCK", f"{rel}: training.{art}.clock = {got}, mas o dado e os gastos dão {expected} — o relógio anda só "
                                        f"pelo engine train, e cada marco gasto ('treino:{art}') baixa 1 pendente no mesmo turno "
                                        f"(rules/progression.json#training_clock)")


def _check_release_unlock(c: Campaign, rep: Report, rel: str, before: dict, after: dict, reasons: list[str]) -> None:
    from .magic import RELEASES

    stages = R.heritage_rules(c.universe).get("release_stages")
    if not stages:
        return
    old = {p.get("name"): p.get("stage") for p in (before.get("abilities") or {}).get("heritage", []) or [] if isinstance(p, dict)}
    tiers = {r.split(":")[1] for r in reasons if r.startswith("marco:") and r.count(":") >= 2 and r.split(":", 2)[2]}
    gift = (R.patron_gift(after, (c.meta.get("config") or {}).get("patron")) or {}).get("id")
    for p in (after.get("abilities") or {}).get("heritage", []) or []:
        new = p.get("stage") if isinstance(p, dict) else None
        if new not in RELEASES or gift and p.get("anchor") == gift and p.get("name") not in old:  # o que a dádiva viva aprende entra pronto
            continue
        prev = old.get(p.get("name"), "contida")
        if RELEASES.index(new) > RELEASES.index(prev if prev in RELEASES else "contida"):
            need = stages[new].get("unlock_milestones", [])
            if not tiers & set(need):
                rep.error("RELEASE_UNLOCK", f"{rel}: {p.get('name')} {prev} → {new} exige reason 'marco:<{'|'.join(need)}>:<feito>' "
                                            f"({stages[new].get('unlock')}; SM XI-5, §36)")
    # traço travado até um marco (traits[].locked_until): a trava sai pelo marco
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
        # o Festival conta como a recompensa de um estágio de cada traço, numa fase do sono ou no despertar
        # (rules/combat.json#outside_powers.festival): o retrato do começo do sono diz se já subiu
        snap = (festival.sleep_of(before) or {}).get("before") or {"stages": old}
        woke = festival.sleep_of(before) is not None
        for t in (c.load(rel, {}).get("abilities") or {}).get("traits", []) or []:
            if not isinstance(t, dict) or t.get("id") not in old or not isinstance(t.get("stage"), int):
                continue
            rise = t["stage"] - int(old[t["id"]] or 1)
            fest = int(woke and int(old[t["id"]] or 1) <= int(snap["stages"].get(t["id"]) or 1))
            if _named_into(c, turn, rel, before, t):  # a evolução at: nome declara o estágio dela (festival._on_name)
                continue
            if rise > grants.count(t["id"]) + fest:
                rep.error("BLESSING_STAGE", f"{rel}: {t['id']} sobe {rise} estágio(s) com {grants.count(t['id'])} recompensa(s) "
                                            f"'bencao_melhoria' com item '{t['id']}' (rules/rewards.json#categories.bencao_melhoria)")


def _named_into(c: Campaign, turn: dict, rel: str, before: dict, t: dict) -> bool:
    """O traço chegou ao estágio que a evolução at: nome declara, no turno em que o dono lhe deu o nome."""
    was = next((x for x in (before.get("abilities") or {}).get("traits") or [] if isinstance(x, dict) and x.get("id") == t.get("id")), {})
    ev = R.trait_mechanics(c.universe, was).get("evolves")
    return isinstance(ev, dict) and ev.get("at") == "nome" and ev.get("stage") == t.get("stage") and any(
        o.get("file") == rel and str(o.get("path")) == f"abilities.traits[id={t.get('id')}].name" and str(o.get("reason") or "").startswith("nome:")
        for o in turn.get("state_changes") or [])


def _check_world_voice(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """O PC com o poder que traz a Voz do Mundo (mechanics.world_voice): o que ele adquire (traço ou heritage novo) a Voz
    anuncia no mesmo turno, no instante em que o trabalho do assistente termina (rules/combat.json#outside_powers.world_voice;
    glossário oficial de Tensura, 世界の言葉; decisão do autor de 13/11)."""
    from .outside_powers import trait_with

    rel = f"entities/characters/{c.meta.get('player_character') or ''}.json"
    before, after = originals.get(rel), c.load(rel, {}) or {}
    if not isinstance(before, dict) or not trait_with(c.universe, after, "world_voice")[0] \
            or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):
        return

    def names(ch: dict) -> set:
        ab = ch.get("abilities") or {}
        return {str(p.get("name")) for k in ("traits", "heritage") for p in ab.get(k) or [] if isinstance(p, dict) and p.get("name")}

    said = " ".join(str((e.get("world_voice") or {}).get("says") or "") for e in turn.get("events") or []).lower()
    # a evolução sem nome novo também é aquisição: estágio que sobe ou limite da dádiva que cai (sonda do Codex,
    # TNS-20261114-01); número que muda não é
    old = {t.get("id"): t for t in (before.get("abilities") or {}).get("traits") or [] if isinstance(t, dict)}
    grown = {str(t.get("name")) for t in (after.get("abilities") or {}).get("traits") or [] if isinstance(t, dict)
             and t.get("id") in old and t.get("name") and (int(t.get("stage") or 1) > int(old[t["id"]].get("stage") or 1) or set(
                 (old[t["id"]].get("mechanics") or {}).get("gift_limits") or {}) - set((t.get("mechanics") or {}).get("gift_limits") or {}))}
    if miss := sorted(n for n in (names(after) - names(before)) | grown if n.lower() not in said):
        rep.error("WORLD_VOICE_MISSING", f"{rel}: {', '.join(miss)} adquirido sem o anúncio da Voz do Mundo: event … --extra "
                                         f"'{{\"world_voice\": {{\"says\": \"Confirmado. {miss[0]} adquirido.\", \"heard_by\": "
                                         f"[\"{c.meta.get('player_character')}\"]}}}}', com o says na prosa "
                                         f"(rules/combat.json#outside_powers.world_voice)")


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
    stages = R.heritage_rules(c.universe).get("release_stages")
    if not stages:
        return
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
    # fama como em jogo (decisão do autor, 2026-10-18)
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


def _check_bond_review(c: Campaign, turn: dict, rep: Report) -> None:
    """SM §32 (sobe por cena): quem passou rules/social.json#bond_review.scenes cenas com o PC sem revisão da aresta tem a
    revisão neste turno — linha em history com change 0 (fica) ou ±1 (achado dante T000225). Depois do _apply_scene: vale
    para quem está na cena no fim do turno."""
    from .world import bond_label, bond_reviewed, bond_scenes

    kind = ((turn.get("intent") or {}).get("type") or "")
    least = int((c.universe.rules("social").get("bond_review") or {}).get("scenes") or 0)
    pc = c.meta.get("player_character")
    present = set(c.load("scene.json", {}).get("present") or [])
    if not least or not turn.get("relevant", True) or pc not in present or kind.startswith(("meta.", "creation.", "world.", "time.")):
        return
    patron = (c.meta.get("config") or {}).get("patron")
    gift = patron.get("id") if isinstance(patron, dict) and patron.get("gift") else None  # habilidade, não companheiro (autor 14/11, LE-04)
    for npc, b in sorted(bond_scenes(c, present - {gift}).items()):
        if b["scenes"] >= least and not bond_reviewed(turn, npc, pc):
            rep.error("BOND_STALE", f"{npc}: {b['scenes']} cenas com o PC desde a última revisão do vínculo "
                                    f"({b['since'] or 'nenhuma'}; vínculo {bond_label(c, b['bond'])}). Revise neste turno: op append "
                                    f"relationships/{npc} 'edges[to={pc}].history' '{{\"turn\": \"{turn.get('turn')}\", \"change\": 0, "
                                    f"\"why\": \"<o que as cenas mostraram>\"}}' (0 = fica; ±1 com o op inc no bond; "
                                    f"rules/social.json#bond_review)", f"relationships/{npc}.json")


def attitude_hint(c: Campaign, npc: str, due: dict, tid: str) -> str:
    """A revisão pronta para copiar: a linha em history com from e attitude, e o set quando muda (rules/social.json#attitude_review)."""
    from .world import attitude_checks

    pc, att = c.meta.get("player_character"), due["attitude"]
    moves = (c.universe.rules("social").get("attitude_review") or {}).get("check_moves") or {}
    won = attitude_checks(c, npc, due.get("since"), only=None if due.get("since") else set(due["turns"]))
    forced = "; ".join(f"{r['skill']} vencido em {r['turn']} → move um degrau "
                       f"({'para cima' if moves.get(r['skill']) == 'up' else 'para onde a ficha dela disser'}, nunca 0)" for r in won)
    return (f"{npc} (atitude {att}; contato em {', '.join(due['turns'])}{'; ' + forced if forced else ''}): op append "
            f"relationships/{npc} 'edges[to={pc}].history' '{{\"turn\": \"{tid}\", \"change\": 0, \"from\": \"{att}\", "
            f"\"attitude\": \"{att}\", \"why\": \"<o que a conduta do PC mostrou>\"}}'")


ATTITUDE_HOW = ("a decisão é da NPC (papel NPC), pela conduta do PC contra a stance e o que ela sabe; sobe 1 (ou cai) com o op set "
                "'edges[to=<pc>].attitude' <nova> e a nova no attitude da linha (rules/social.json#attitude_review)")


def _check_attitude_review(c: Campaign, turn: dict, rep: Report) -> None:
    """A cena do contato fechou: a atitude de quem teve contato com o PC nela é revista no turno de jogo seguinte
    (rules/social.json#attitude_review; achado don_asura T000068: a Vivienne e a Cassandra ficaram onde estavam)."""
    from .world import attitude_due, attitude_reviewed

    kind = (turn.get("intent") or {}).get("type") or ""
    if not turn.get("relevant", True) or kind.startswith(("meta.", "creation.", "world.", "time.")):
        return
    pc = c.meta.get("player_character")
    for npc, due in sorted(attitude_due(c, skip=turn.get("turn")).items()):
        if not attitude_reviewed(turn, npc, pc):
            rep.error("ATTITUDE_STALE", f"a cena do contato fechou sem rever o que a NPC acha do PC ({ATTITUDE_HOW}): "
                                        f"{attitude_hint(c, npc, due, turn.get('turn'))}",
                      f"relationships/{npc}.json")


INTIMATE_HOW = ("uma linha concreta do que ela descobriu, passou a pedir ou deixou de gostar com o PC, pelo que a cena mostrou "
                "e ela sabe, e o mesmo fato na ficha dela no mesmo turno (profile.intimate, ou body, chest, fetish, desire_line; "
                "intimate_review.sheet_fields); nada mudou é {\"turn\", \"fica\": true}; gosto não é vínculo "
                "(rules/social.json#intimate_review)")


def intimate_hint(c: Campaign, npc: str, due: dict, tid: str) -> str:
    """A revisão pronta para copiar: o append na lista da aresta (ou o set quando ela ainda não existe) e a linha do vínculo,
    o que ainda faltar (rules/social.json#intimate_review; don_asura T000093: a Ingrid saiu da cena com o vínculo em 1)."""
    from .world import bond_label

    pc = c.meta.get("player_character")
    edge = next((e for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges") or [] if e.get("to") == pc), {})
    entry = f'{{"turn": "{tid}", "line": "<o que ela descobriu com o PC>"}}'
    how = "append" if isinstance(edge.get("intimate"), list) else "set"
    ops = [f"op {how} relationships/{npc} 'edges[to={pc}].intimate' '{entry if how == 'append' else '[' + entry + ']'}'",
           f"op set entities/characters/{npc} profile.intimate '<como ela é no íntimo agora, com o fato novo>'"] \
        if due.get("intimate") else []
    if due.get("bond"):
        ops.append(f"op append relationships/{npc} 'edges[to={pc}].history' '{{\"turn\": \"{tid}\", \"change\": 0, "
                   f"\"why\": \"<fica, ou +1 com o inc no bond: o porquê>\"}}' (vínculo {bond_label(c, edge.get('bond'))})")
    return f"{npc} (cena íntima em {', '.join(due['turns'])}): " + "; ".join(ops)


def _check_intimate_on_sheet(c: Campaign, turn: dict, rep: Report, op: dict, entries: list) -> None:
    """A linha nova da aresta (deste turno, com line) leva o mesmo fato à ficha dela no mesmo turno, num campo de
    rules/social.json#intimate_review.sheet_fields (Demiurgus T-024; don_asura: 0 de 19 linhas chegavam à ficha)."""
    fields = (c.universe.rules("social").get("intimate_review") or {}).get("sheet_fields") or []
    if str((turn.get("intent") or {}).get("type") or "").startswith("meta."):
        return  # a correção do autor (fix, retcon) reescreve, não descobre
    npc = str(op.get("file")).split("/", 1)[1].removesuffix(".json")
    sheet = f"entities/characters/{npc}.json"
    rel = str(op.get("file"))
    pc = c.meta.get("player_character")
    saved = json.loads(c.path(rel).read_text(encoding="utf-8")) if op.get("op") != "append" and c.path(rel).exists() else {}
    old = next((e.get("intimate") for e in saved.get("edges") or [] if e.get("to") == pc), None) or []
    new = [v for v in entries if isinstance(v, dict) and str(v.get("line") or "").strip() and v not in old]
    paths = [str(o.get("path") or "") for o in turn.get("state_changes") or [] if o.get("file") == sheet]
    if new and fields and not any(p == "profile" or any(p.startswith(f"profile.{f}") for f in fields) for p in paths):
        rep.error("INTIMATE_NOT_ON_SHEET", f"{op.get('file')}: o que ela descobriu com o PC ficou só na aresta; o mesmo fato vai à "
                                           f"ficha dela neste turno: op set entities/characters/{npc} profile.intimate '<como ela é "
                                           f"no íntimo agora>' (ou profile.{', profile.'.join(fields[1:])} quando o fato é de lá; "
                                           f"rules/social.json#intimate_review.sheet_fields)", sheet)


def _check_intimate_review(c: Campaign, turn: dict, rep: Report) -> None:
    """A cena íntima com o PC fechou: o que a NPC descobriu com ele é revisto no turno de jogo seguinte
    (rules/social.json#intimate_review; don_asura T000077: a descoberta da Beatriz ficou só no K0421)."""
    from .world import bond_reviewed, intimate_due, intimate_entry, intimate_reviewed

    pc = c.meta.get("player_character")
    for s in turn.get("state_changes") or []:  # a entrada sem linha nem fica não revê nada
        if str(s.get("file") or "").startswith("relationships/") and str(s.get("path") or "").endswith(".intimate"):
            value = s.get("value")
            entries = value if isinstance(value, list) else [value]
            if not all(intimate_entry(v) for v in entries):
                rep.error("INTIMATE_LINE", f"{s.get('file')}: entrada de {s.get('path')} sem line nem fica: true ({INTIMATE_HOW})",
                          s.get("file"))
            _check_intimate_on_sheet(c, turn, rep, s, entries)
    kind = (turn.get("intent") or {}).get("type") or ""
    if not turn.get("relevant", True) or kind.startswith(("meta.", "creation.", "world.", "time.")):
        return
    now = (c.load("world/clock.json").get("absolute_day"), (turn.get("scene") or {}).get("location"))  # este turno pode sair dela
    for npc, due in sorted(intimate_due(c, skip=turn.get("turn"), now=now).items()):
        due = dict(due, intimate=due["intimate"] and not intimate_reviewed(turn, npc, pc), bond=due["bond"] and not bond_reviewed(turn, npc, pc))
        if due["intimate"] or due["bond"]:
            rep.error("INTIMATE_STALE", f"a cena íntima com o PC fechou sem rever o que a NPC descobriu com ele ({INTIMATE_HOW}) "
                                        f"e o vínculo dela: {intimate_hint(c, npc, due, turn.get('turn'))}", f"relationships/{npc}.json")


def _check_intimate_kept(c: Campaign, rep: Report, rel: str, before: dict, after: dict) -> None:
    """O que ela descobriu com o PC é história: a lista edges[to=<pc>].intimate só cresce (append); set que apaga ou troca
    uma linha gravada recusa, salvo turno meta. (fix, retcon) (rules/social.json#intimate_review)."""
    pc = c.meta.get("player_character")
    old = next((e for e in before.get("edges") or [] if e.get("to") == pc), {}).get("intimate") or []
    new = next((e for e in after.get("edges") or [] if e.get("to") == pc), {}).get("intimate") or []
    if isinstance(old, list) and old and (not isinstance(new, list) or new[:len(old)] != old):
        rep.error("INTIMATE_REWRITE", f"{rel}: edges[to={pc}].intimate perdeu ou trocou linha já gravada ({len(old)} antes): "
                                      f"a nova entra com op append, e a de antes fica (correção só pelo autor: fix ou retcon)")


def _check_attitude_steps(c: Campaign, rep: Report, rel: str, before: dict, after: dict, turn: dict) -> None:
    """A linha da revisão confere com a aresta: from = a atitude de antes, attitude = a de agora (com o set), no máximo max_step
    degrau, e o check social vencido move um (rules/social.json#attitude_review)."""
    from .world import attitude_checks, attitude_due

    rules = c.universe.rules("social")
    order, review = list(rules.get("attitudes") or []), rules.get("attitude_review") or {}
    pc, npc = c.meta.get("player_character"), rel.rsplit("/", 1)[-1].removesuffix(".json")
    old = next((e for e in before.get("edges") or [] if e.get("to") == pc), None)
    new = next((e for e in after.get("edges") or [] if e.get("to") == pc), None)
    if not review or not order or old is None or new is None:
        return
    was, now = old.get("attitude") or "neutral", new.get("attitude") or "neutral"
    lines = [h for h in (new.get("history") or [])[len(old.get("history") or []):] if isinstance(h, dict) and "attitude" in h]
    if was != now and not lines:
        rep.error("ATTITUDE_MISMATCH", f"{rel}: atitude com o PC {was} → {now} sem linha em history com from e attitude "
                                       f"(turn, change, from, attitude, why; rules/social.json#attitude_review)")
    for h in lines:
        if h.get("attitude") not in order or h.get("from") not in order:
            rep.error("ATTITUDE_MISMATCH", f"{rel}: from e attitude da linha são de {', '.join(order)} (veio {h.get('from')!r} → "
                                           f"{h.get('attitude')!r})")
            continue
        if h["from"] != was or h["attitude"] != now:
            rep.error("ATTITUDE_MISMATCH", f"{rel}: a linha diz {h['from']} → {h['attitude']} e a aresta foi de {was} a {now}: from é a "
                                           f"de antes do turno, e a mudança vai também no op set 'edges[to={pc}].attitude'")
            continue
        step, most = order.index(now) - order.index(was), int(review.get("max_up") or 1)
        if step > most:  # a confiança cai de uma vez (a traição); sobe um degrau por revisão
            rep.error("ATTITUDE_JUMP", f"{rel}: atitude {was} → {now} ({step:+d}) numa revisão; sobe no máximo {most} (cai sem limite, "
                                       f"com o porquê)")
        since = max((str(x.get("turn") or "") for x in old.get("history") or [] if isinstance(x, dict) and "attitude" in x), default="")
        only = None if since else set((attitude_due(c, skip=turn.get("turn")).get(npc) or {}).get("turns") or []) | {turn.get("turn")}
        for r in attitude_checks(c, npc, since or None, turn, only=only):
            up = (review.get("check_moves") or {}).get(r["skill"]) == "up"
            if (up and step <= 0 and was != order[-1]) or (not up and step == 0):
                rep.error("ATTITUDE_CHECK", f"{rel}: {r['skill']} do PC vencido contra {npc} em {r['turn']} move a atitude um degrau "
                                            f"({'para cima' if up else 'para onde a ficha dela disser'}), além do sim do momento; "
                                            f"veio {was} → {now}")
                break


def trait_names(traits: list) -> dict[str, str]:
    """Nome em minúsculas → id do traço: o nome, o de antes de '(' ou ':', o que está nos parênteses e os aliases; o nome
    que serve a dois traços fica de fora ('Sorte de Apeiron' de três bênçãos)."""
    owners: dict[str, set] = {}
    for t in traits:
        if not isinstance(t, dict) or not t.get("id"):
            continue
        name = str(t.get("name") or "")
        # o que vem depois do ':' descreve ("o rio") e marcaria qualquer cena; o nome é o de antes e o dos parênteses
        parts = [re.split(r"[(:]", name)[0], *re.findall(r"\(([^)]+)\)", name)]
        for n in {x.strip().lower() for x in [name, *parts, *map(str, t.get("aliases") or [])]}:
            if len(n) >= 4:
                owners.setdefault(n, set()).add(t["id"])
    return {n: next(iter(ids)) for n, ids in owners.items() if len(ids) == 1}


def _mark_traits(c: Campaign, turn: dict) -> list[str]:
    """SM XI-4 (origins.json#mandatory_use): a bênção que importou na cena registra last_relevant_turn. Só à mão, a dante marcou
    4 vezes em 227 turnos, e o UNUSED_TRAIT acusava o Vislumbre que a narração nomeou 9 vezes (achado dante T000225). Marca o
    traço do PC que a narração ou a resolução nomeia, ou que um op, rolagem ou feitiço do turno cita como trait:<id>."""
    kind = (turn.get("intent") or {}).get("type") or ""
    pc = c.meta.get("player_character")
    rel = f"entities/characters/{pc}.json"
    if not pc or kind.startswith(("meta.", "creation.", "world.")) or not c.exists(rel):
        return []
    ch = c.load_copy(rel)
    traits = (ch.get("abilities") or {}).get("traits") or []
    text = f"{turn.get('narrative') or ''}\n{turn.get('resolution') or ''}".lower()
    cited = json.dumps([turn.get(k) for k in ("state_changes", "rolls", "casts")], ensure_ascii=False)
    names = trait_names(traits)
    hit = {tid for n, tid in names.items() if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text)}
    hit |= {t["id"] for t in traits if isinstance(t, dict) and f"trait:{t.get('id')}" in cited}
    # o reason que começa pelo id ou pela 1ª palavra dele também cita (klein T000010: 'invocacao:<turno>', SL-09)
    prefixes = {str(o.get("reason") or "").split(":")[0].strip().lower() for o in turn.get("state_changes") or [] if ":" in str(o.get("reason") or "")}
    heads = [t["id"].split("_")[0] for t in traits if isinstance(t, dict) and t.get("id")]
    hit |= {t["id"] for t in traits if isinstance(t, dict) and t.get("id")
            and (t["id"] in prefixes or (len(h := t["id"].split("_")[0]) >= 5 and heads.count(h) == 1 and h in prefixes))}
    marked = [t["id"] for t in traits if isinstance(t, dict) and t.get("id") in hit and t.get("last_relevant_turn") != turn.get("turn")]
    for t in traits:
        if isinstance(t, dict) and t.get("id") in marked:
            t["last_relevant_turn"] = turn.get("turn")
    if marked:
        c.stage(rel, ch)
    return marked


def _check_marriages(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Casamento novo (SM §32): há cerimônia, e quem já está na casa reage."""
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
            if not any({src, tgt} <= set(ev.get("actors") or []) for ev in events):
                rep.error("MARRIAGE_UNRECORDED", f"casamento {src}–{tgt} sem evento com os dois entre os actors (a cerimônia, o contrato, o rito) (SM §32)")
            for person, newcomer in ((src, tgt), (tgt, src)):
                prior = [x.get("to") for x in (c.load(f"relationships/{person}.json", {}) or {}).get("edges", []) or []
                         if x.get("conjuge") is not None and x.get("to") != newcomer and x.get("to") not in _entering(seen, person)]
                for spouse in prior:
                    if (c.character(spouse) or {}).get("kind") == "npc" and spouse not in decisions:
                        rep.error("HOUSE_REACTION", f"{newcomer} entra na casa de {person} sem a reação de {spouse} (npc_decisions: aprovação, "
                                                    f"teste, veto, ciúme) — nunca só decisão do PC (SM §32)")


def _rank_or_none(u, rank) -> int | None:
    try:
        return u.rank_index(rank)
    except EngineError:
        return None


def _check_canon_calls(c: Campaign, rep: Report, rel: str, calls: dict, decided: set) -> None:
    """CANON_CALLED (DEV-20261203-SL-36; autor 03/12): o rank público que a obra faz notar (reevaluation.calls.<rank> da
    regra do rank) chama os personagens dela: cada um tem ficha pelo canon_ref e decide no turno da promoção (vem, liga,
    espera o anúncio), pela vontade e pelo que sabe. Replay na klein: 1 recusa, o T000126."""
    have = {ch.get("canon_ref"): cid for cid, ch in c.characters().items() if isinstance(ch, dict) and ch.get("canon_ref")}
    for call in calls.get("who") or []:
        ref = call["ref"]
        if ref not in have:
            rep.error("CANON_CALLED", f"{rel}: o rank chama {ref} da obra ({call.get('how')}): crie a ficha com canon_ref "
                                      f"\"{ref}\" e decida por ele em npc_decisions (engine rules reavaliação: reevaluation.calls)")
        elif have[ref] not in decided:
            rep.error("CANON_CALLED", f"{rel}: o rank chama {have[ref]} ({ref}; {call.get('how')}): decida por ele em "
                                      f"npc_decisions neste turno, pelo que ele sabe (engine rules reavaliação: reevaluation.calls)")


def _check_guild_promotion(c: Campaign, rep: Report, rel: str, old: dict, new: dict, reasons: list[str],
                           decided: set = frozenset()) -> None:
    ranks = c.universe.guild_ranks
    o, n = old.get("rank"), new.get("rank")
    if o not in ranks or n not in ranks or ranks.index(n) <= ranks.index(o):
        return
    table = c.universe.rules("guild")
    if (c.character(PurePosixPath(rel).stem) or {}).get("kind") == "pc":
        from .opt_in import country_of

        calls = (table.get("reevaluation") or {}).get("calls") or {}
        where = country_of(c, (c.character(PurePosixPath(rel).stem) or {}).get("location"))
        if where in (None, calls.get("country")) or not calls.get("country"):  # fora dele chama a associação de lá (#by_country)
            _check_canon_calls(c, rep, rel, calls.get(n) or {}, decided)
    promo = table["promotion"]
    measure = bool(promo.get("by_measure"))  # P-SL-08: quem mede de novo salta rank e não conta quest; pede só o NPC que mediu
    if ranks.index(n) - ranks.index(o) > 1 and not measure:
        rep.error("GUILD_PROMOTION", f"{rel}: guilda {o} → {n} pula rank; a promoção sobe um por vez (rules/guild.json#promotion)")
        return
    rule = promo.get(o) or {}
    done = int((old.get("completed") or {}).get(o, 0) or 0)
    if not measure and rule.get("quests_of_rank") and (done >= rule["quests_of_rank"] or int(old.get("consecutive", 0) or 0) >= rule.get("or_consecutive", 10 ** 9)):
        return
    by_guild = [r.split(":", 1)[1].split(";")[0].strip() for r in reasons if r.startswith("guilda:")]
    if not any(c.character(npc) for npc in by_guild):
        rep.error("GUILD_PROMOTION", f"{rel}: guilda {o} → {n} sem a contagem ({done}/{rule.get('quests_of_rank', 'avaliação')}) nem "
                                     f"reason 'guilda:<NPC da guilda>' — a guilda promove, o PC não se promove (SM §22)")
    elif done < 1 and not measure:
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


def _check_place_names(c: Campaign, rep: Report) -> None:
    """LOC_GENERIC_NAME (rules/narration.json#place_names): o local que o lote cria ou renomeia, quando é um de muitos na
    cidade, tem nome próprio. Medido em 2026-11-06: 1 aviso em 53 nomes das mesas, o 'Salão da casa de prazer em Ars'."""
    from .jsonio import load_json

    for rel in c.staged_files():
        if not rel.startswith("world/locations/") or not rel.endswith(".json"):
            continue
        after = c.load(rel)
        before = load_json(c.path(rel)) if c.path(rel).exists() else {}
        name = after.get("name") if isinstance(after, dict) else None
        if not name or name == (before or {}).get("name"):
            continue
        around = [(c.location(lid) or {}).get("name") or "" for lid in c.location_chain(after.get("parent"))]
        venue = R.generic_place_name(c.universe, name, around)
        if venue:
            rep.warn("LOC_GENERIC_NAME", f"{after.get('id')}: \"{name}\" é só {venue} + o lugar: soa como o único da cidade. "
                                         f"Dê um nome próprio, como o do dono ou uma marca da fachada (Lanterna Vermelha, "
                                         f"Taverna do Candeeiro): set name (rules/narration.json#place_names)", rel)


def entity_name(doc: dict) -> str:
    return (doc.get("profile") or {}).get("name") or doc.get("name") or ""


def _check_canon_links(c: Campaign, rep: Report) -> None:
    """CANON_UNLINKED (DEV-20261203-SL-36; autor 03/12): a ficha ou facção que o lote cria com o nome de um personagem
    ou organização da obra nasce com o canon_ref dele, para o líder, os membros e o 📎 do turn new a acharem. Replay nas
    quatro mesas: 1 recusa, a facção da klein no T000090."""
    from .canon import canon_look, canon_named

    for rel in c.staged_files():
        if not rel.startswith(("entities/characters/", "entities/factions/")) or not rel.endswith(".json") or c.path(rel).exists():
            continue
        doc = c.load(rel)
        if not isinstance(doc, dict) or doc.get("kind") == "pc":  # o PC é do jogador
            continue
        if ref := doc.get("canon_ref"):  # o retrato da obra, não o da cabeça do Mestre (DEV-20261203-SL-38)
            if rel.startswith("entities/characters/") and not canon_look(c.universe, ref):
                rep.warn("CANON_NO_LOOK", f"{doc.get('id')}: o card {ref} não traz o retrato da obra; pesquise (cabelo, olhos, rosto, "
                                          f"corpo, roupa, idade, altura) antes de inventar e grave a fonte num fato (gm/canon_and_sources.md)", rel)
            continue
        cid = canon_named(c.universe, entity_name(doc))
        if cid:
            rep.error("CANON_UNLINKED", f"{doc.get('id')}: \"{entity_name(doc)}\" é {cid} da obra: crie com canon_ref \"{cid}\" "
                                        f"(canon get {cid}; o retrato e os números do RPG vão na ficha; gm/canon_and_sources.md)", rel)


def _check_race_and_venue(c: Campaign, rep: Report) -> None:
    """Recado nº 19 do Designer (decisões do autor, 2026-11-03): a ficha que o turno cria ou muda tem povo concreto
    (RACE_NOT_CONCRETE; o legado só avisa no validate), e corpo de aparência infantil ou não adulto não entra em local
    adult_venue (CHILDLIKE_IN_ADULT_VENUE, policies/content.md). Roda depois da cena: quem entra nela vai para o lugar dela."""
    from .apply_narrative import _patron_id
    from .jsonio import load_json
    from .validate import age_written
    from .world import adult_venue

    u, patron = c.universe, _patron_id(c)
    rules = u.rules("races")

    def childlike_here(doc: dict | None) -> str | None:
        if not isinstance(doc, dict) or not adult_venue(c, doc.get("location")):
            return None
        age = c.age_of(doc)  # idade desconhecida não recusa: conta o corpo e a raça
        ok, why = R.romance_eligible(u, doc, u.content_adult_age() if age is None else age)
        return None if ok else why

    for rel in c.staged_files():
        if not rel.startswith("entities/characters/") or not rel.endswith(".json"):
            continue
        after = c.load(rel)
        before = load_json(c.path(rel)) if c.path(rel).exists() else None
        who, race = after.get("id"), (after.get("profile") or {}).get("race")
        if race and u.race(race) is None and not after.get("stub") and after.get("monster") is None and who != patron \
                and race != ((before or {}).get("profile") or {}).get("race"):
            label = (rules.get("political_labels") or {}).get(race)
            filters = sorted(set((rules.get("demography") or {}).get("filters") or {}) | {"adulta"})
            rep.error("RACE_NOT_CONCRETE", f"{who}: profile.race {race!r} " + (f"é {label}" if label else "fora de rules/races.json") +
                                           f". A ficha leva um povo concreto ({', '.join(rules['races'])}); no turn add (op create), "
                                           f"sem raça ou com o filtro ({'+'.join(filters)}) em profile.race, o dado da demografia "
                                           f"escolhe (rules/races.json#demography)", rel)
        said = age_written(c, after)
        if said and said != (age_written(c, before) if before else None):  # a ficha que o lote cria ou cuja idade muda
            rep.error("AGE_WRITTEN", f"{who}: {said}", rel)
        why = childlike_here(after)
        if why and not childlike_here(before):
            rep.error("CHILDLIKE_IN_ADULT_VENUE", f"{who}: {why}, e {after.get('location')} é casa de adultos (adult_venue nele ou num "
                                                  f"pai): ficha de aparência infantil ou de corpo não adulto não entra lá, de "
                                                  f"categoria nenhuma (policies/content.md; docs/state_format.md)", rel)
