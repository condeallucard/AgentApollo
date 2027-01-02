"""Eventos, conhecimento, fatos, rumores e memória do turno, e a emenda de turno aplicado (gm/memory.md, gm/knowledge.md)."""

from __future__ import annotations

from .calendar import year_text

import json
import re

from . import calendar as cal_mod
from .campaign import Campaign
from .errors import Report
from .domain import group_title, names_in_text, pc_names, pc_true_names
from .knowledge import SOURCES, group_ok, holder_kind, holder_path, holder_valid, own_items
from .validate import EVENT_TYPES, MEMORY_KINDS, turn_seal
from .world import deliver_rumor, rumor_reach
from .apply_base import DEFAULT_SCENE, LEAK_OVERLAP, WORD4, _words, turn_rel

MEMORY_KEYS = ("kind", "text", "importance", "status", "related", "events", "tags")  # o item de memory.persistent no turno


# ---------------------------------------------------------------- eventos
def _world_voice(c: Campaign, turn: dict, rep: Report, i: int, ev: dict) -> list[str]:
    """Anúncio da Voz do Mundo no evento (rules/combat.json#outside_powers.world_voice): só com o poder que a traz, dito
    na prosa como está, e quem a ouve (heard_by) ganha o saber do anúncio. Devolve os ouvintes."""
    from .outside_powers import trait_with

    vo = ev.get("world_voice")
    if vo is None:
        return []
    rule = "rules/combat.json#outside_powers.world_voice"
    heard = vo.get("heard_by") if isinstance(vo, dict) else None
    if not isinstance(vo, dict) or not str(vo.get("says") or "").strip() or not isinstance(heard, list) or not heard:
        rep.error("SCHEMA", f"evento {i}: world_voice = {{\"says\": \"<o anúncio>\", \"heard_by\": [ids]}} ({rule})")
        return []
    # of: o portador cujo feito ela anuncia sem agir (a fase do Festival no sono, com o assistente em actors; leva E LE-03)
    holders = [vo["of"]] if vo.get("of") else ev.get("actors") or []
    if not any(trait_with(c.universe, c.character(a), "world_voice")[0] for a in holders):
        rep.error("WORLD_VOICE_NONE", f"evento {i}: a Voz do Mundo não existe neste mundo (SM §39 erro 20); só anuncia o feito de "
                                      f"quem tem o poder que a traz (traço com mechanics.world_voice em actors, ou o portador em "
                                      f"world_voice.of quando ele não age, como no sono do Festival) ({rule})")
        return []
    if vo["says"].strip() not in (turn.get("narrative") or ""):
        rep.error("WORLD_VOICE_UNSAID", f"evento {i}: o anúncio «{vo['says'].strip()}» vai na prosa como está, impessoal, sem o "
                                        f"nome nem os rótulos do assistente ({rule})")
    # na linha do assistente (🧠 ou o nome dele na frente) o anúncio vira fala dele; o comentário dele vem em outra linha
    # (TNS-20261114-01, sonda do Codex)
    from .rules import patron_gift

    patron = (c.meta.get("config") or {}).get("patron")
    trait = patron_gift(c.character(c.meta.get("player_character") or ""), patron) or {}
    names = [n for n in [(patron or {}).get("name") if trait else None, trait.get("name"), *(trait.get("aliases") or [])] if n]
    for line in (turn.get("narrative") or "").splitlines():
        head = line.strip().lstrip("*_ ")
        if vo["says"].strip() in line and (head.startswith("🧠") or any(re.match(rf"{re.escape(n)}\s*[:—–]", head) for n in names)):
            rep.error("WORLD_VOICE_AS_GIFT", f"evento {i}: «{line.strip()[:90]}»: a Voz do Mundo é outro canal, impessoal; o "
                                             f"anúncio vai numa linha só dele, sem o 🧠 nem o nome do assistente ({rule})")
    scopes = [h for h in heard if isinstance(h, str) and (h == "mundo" or h.startswith("local:"))]
    if bad := [h[6:] for h in scopes if h.startswith("local:") and c.location(h[6:]) is None]:
        rep.error("REF", f"evento {i}: world_voice.heard_by com local sem registro: {', '.join(bad)}")
        return []
    if bad := [h for h in heard if h not in scopes and c.character(h) is None]:
        rep.error("REF", f"evento {i}: world_voice.heard_by sem ficha: {', '.join(map(str, bad))} (ids, \"mundo\" ou "
                         f"\"local:<loc>\"; {rule})")
        return []
    _voice_reach(c, turn, rep, i, scopes, rule)
    return list(dict.fromkeys([h for h in heard if h not in scopes] + _voice_scope(c, scopes)))


def _voice_scope(c: Campaign, scopes: list[str]) -> list[str]:
    """Quem ouve no escopo: todo vivo com ficha ("mundo"), ou com o local na cadeia do lugar dele ("local:<loc>")."""
    if not scopes:
        return []
    locs = {h[6:] for h in scopes if h.startswith("local:")}
    return [cid for cid, ch in c.characters().items() if ch.get("status") != "dead"
            and ("mundo" in scopes or locs & set(c.location_chain(ch.get("location"))))]


def _voice_reach(c: Campaign, turn: dict, rep: Report, i: int, scopes: list[str], rule: str) -> None:
    """O alcance mínimo pelo tamanho do marco ou pelo Festival do turno, quando a mesa o declara em config.world_voice.reach
    (achado don_asura T000285: o anúncio do Festival saiu só no quarto; a TR0001 manda o mundo inteiro)."""
    want = (((c.meta.get("config") or {}).get("world_voice") or {}).get("reach") or {})
    spec = ((c.universe.rules("combat").get("outside_powers") or {}).get("world_voice") or {}).get("reach") or {}
    levels = spec.get("levels") or []
    if not want or not levels:
        return
    texts = [str(o.get("reason") or "") for o in turn.get("state_changes") or []]
    texts += [str((o.get("value") or {}).get("source") or "") for o in turn.get("state_changes") or [] if isinstance(o.get("value"), dict)]
    sizes = {"festival"} if any(t.startswith("festival:") for t in texts) else set()
    sizes |= {t.split(":")[1] for t in texts if t.startswith("marco:")}
    need = max((want[s] for s in sizes if want.get(s) in levels), key=levels.index, default=None)
    if need is None:
        return
    kinds = spec.get("kinds") or {}
    got = [("mundo" if h == "mundo" else kinds.get(str((c.location(h[6:]) or {}).get("kind")), "local")) for h in scopes]
    best = max(got, key=lambda g: levels.index(g) if g in levels else 0, default=levels[0])
    if levels.index(need) > (levels.index(best) if best in levels else 0):
        put = '"mundo"' if need == "mundo" else f'"local:<o {need}>"'
        rep.error("WORLD_VOICE_REACH", f"evento {i}: o {' e o '.join(sorted(sizes))} do turno pede a Voz em alcance {need} "
                                       f"(config.world_voice.reach) e o heard_by chega a {best}: ponha {put} no heard_by, "
                                       f"que dá o saber a todo vivo com ficha no alcance ({rule}.reach)")


def _visible_to(c: Campaign, cid: str) -> list[str]:
    return list(((c.character(cid) or {}).get("profile") or {}).get("visible_to") or [])


def _voice_overheard(c: Campaign, summary: str, present: list[str]) -> list[tuple[str, list[str]]]:
    """Quem aprenderia pelo summary a fala de quem só alguns ouvem (profile.visible_to: a dádiva na cabeça do PC). O selado
    dentro de quem ouve ouve junto (o Veldora e o Raphael no Estômago, Tensura; don_asura, decisão do autor 22/11)."""
    hits = []
    for vid, ch in c.characters().items():
        p = ch.get("profile") or {}
        ok = set(p.get("visible_to") or [])
        if not ok or not any(n and re.search(rf"\b{re.escape(n)}\b", summary, re.I) for n in [p.get("name"), *(p.get("aliases") or [])]):
            continue
        inside = {w: {x.get("inside") for x in (c.character(w) or {}).get("conditions") or [] if isinstance(x, dict)
                      and x.get("id") == "selado"} for w in present}
        if out := [w for w in present if w != vid and w not in ok and not inside[w] & ok]:
            hits.append((vid, out))
    return hits


def _sealed_named(c: Campaign, summary: str, present: list[str], turn: dict) -> list[tuple[str, list[str]]]:
    """Quem aprenderia pelo summary o nome de um selado de que não sabe (shaka T000068: a Kurama no Shaka e o Sasuke). Sabe
    quem o carrega, o próprio selado e quem tem saber com ele no about ou o nome no texto (vigente ou deste turno)."""
    hits = []
    for sid, ch in c.characters().items():
        held = [x for x in ch.get("conditions") or [] if isinstance(x, dict) and x.get("id") == "selado"]
        p = ch.get("profile") or {}
        names = [n for n in [p.get("name"), *(p.get("aliases") or [])] if n]
        if not held or not any(re.search(rf"\b{re.escape(n)}\b", summary, re.I) for n in names):
            continue
        hosts = {sid, held[0].get("inside"), held[0].get("shares_senses_with")}
        staged: dict[str, list] = {}
        for k in turn.get("knowledge_changes") or []:
            if isinstance(k.get("item"), dict):
                staged.setdefault(k.get("holder"), []).append(k["item"])

        def knows(w: str) -> bool:
            return any(sid in (i.get("about") or []) or any(re.search(rf"\b{re.escape(n)}\b", str(i.get("belief") or ""), re.I)
                                                            for n in names) for i in [*own_items(c, w), *staged.get(w, [])])
        if out := [w for w in present if w not in hosts and not knows(w)]:
            hits.append((sid, out))
    return hits


def _append_events(c: Campaign, turn: dict, rep: Report, events: list[dict], end_abs: int, clock: dict) -> list[str]:
    ids = []
    rel = f"events/{turn['session']}.json"
    data = c.load_copy(rel, {"session": turn["session"], "events": []})
    private = [(kc.get("holder"), _words(kc["item"].get("belief") or "")) for kc in turn.get("knowledge_changes") or []
               if isinstance(kc.get("item"), dict) and (kc["item"].get("source") == "deduced" or kc["item"].get("secret"))]
    # nome diz quem, não o que se deduziu: fora da conta
    names = {w for ch in c.characters().values() for n in [(ch.get("profile") or {}).get("name") or "",
                                                           *((ch.get("profile") or {}).get("aliases") or [])]
             for w in _words(n)} if private else set()
    private = [(h, w - names) for h, w in private]
    # vaza quem narra o pensamento ("Thomas deduz que…"), não quem repete o que se viu ou se disse;
    # universo sem a lista fica só na sobreposição de palavras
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
        if ev.get("blessing") and isinstance(patron, dict) and patron.get("gift"):
            # don_asura T000086/T000097: decorar listas e guardar conversa viraram «bênção pequena» (achado de 13/11)
            rep.error("GIFT_BLESSING", f"evento {i}: a dádiva viva não dá bênção: o que ela faz é o poder do PC trabalhando "
                                       f"(analisar, decorar, calcular, fabricar); grave o resultado (knowledge, item, heritage) "
                                       f"sem 'blessing' (rules/origins.json#patron.gift.card)")
        elif ev.get("blessing") and isinstance(patron, dict) and patron.get("id") not in (ev.get("actors") or []):
            # testemunha não dá bênção e o PATRON_STINGY não a contaria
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
        for who in _world_voice(c, turn, rep, i, ev):  # quem ouviu a Voz sabe o anúncio, não o cálculo de quem o pediu
            turn.setdefault("_auto_knowledge", []).append({
                "holder": who, "item": {"belief": f"A Voz do Mundo anunciou: «{ev['world_voice']['says']}»", "about": ev["actors"],
                                        "source": "magic", "event": eid, "confidence": "high"}})  # ouviu por dentro, não viu
        if auto:
            present = [w for w in dict.fromkeys(ev["witnesses"] + ev["actors"]) if c.character(w) is not None
                       and not _slept_through(c, turn, w)]
            if ev.get("type") == "retcon":
                # o summary do retcon é da mesa ("Retcon do T…"): vira saber só a linha do mundo, de quem o lote não regrava
                # (klein: 15 K vivos com "Retcon do…"/"Correção do…")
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
            for vid, out in [] if ev.get("public_summary") else _voice_overheard(c, ev["summary"], present):
                rep.error("GIFT_VOICE_LEAK", f"evento {i}: o summary cita {vid}, que só {', '.join(_visible_to(c, vid))} "
                                             f"ouve, e vira saber de {', '.join(out)}: grave 'public_summary' só com o que se "
                                             f"viu e ouviu (no montador: event … --public \"…\"); quem soube por outro caminho "
                                             f"vai num know (rules/origins.json#patron.gift.voice.heard)")
            for sid, out in [] if ev.get("public_summary") else _sealed_named(c, ev["summary"], present, turn):
                rep.error("SEALED_NAME_LEAK", f"evento {i}: o summary cita {sid}, selado, e vira saber de {', '.join(out)}, que não "
                                              f"sabem dele: grave 'public_summary' só com o que se viu e ouviu (no montador: event … "
                                              f"--public \"…\"); quem soube por outro caminho vai num know (rules/combat.json#conditions.selado)")
            for who in present:
                turn.setdefault("_auto_knowledge", []).append({
                    "holder": who,
                    "item": {"belief": ev.get("public_summary") or ev["summary"], "about": ev["actors"], "source": "witnessed",
                             "event": eid, "confidence": "high"},
                })
    at = dict(zip(range(len(events)), ids)) if len(ids) == len(events) else {}

    def resolve(rec: dict, where: str) -> None:  # reward_of @n: o feito do mesmo turno (recado nº 39 E)
        refs = rec.get("reward_of")
        if isinstance(refs, (str, list)) and "@" in str(refs):
            got = [at.get(int(r[1:])) if isinstance(r, str) and r[1:].isdigit() and r.startswith("@") else r
                   for r in (refs if isinstance(refs, list) else [refs])]
            if None in got:
                rep.error("REF", f"{where}: reward_of {refs} não é evento deste turno")
            rec["reward_of"] = got if isinstance(refs, list) else got[0]

    for ev in data["events"][-len(ids):] if ids else []:
        resolve(ev, ev["id"])
    ws = c.load_copy("agent_state/world.json", {}) if "@" in json.dumps(c.load("agent_state/world.json", {}).get("scheduled") or []) else None
    if ws is not None:
        for s in ws.get("scheduled") or []:
            resolve(s, f"agendado {s.get('id')}")
        c.stage("agent_state/world.json", ws)
    c.stage(rel, data)
    return ids


def _slept_through(c: Campaign, turn: dict, who: str) -> bool:
    """Dormia desde antes do turno: no automático o corpo age pelo assistente, mas o dono não vê nem ouve; sabe depois, pelo
    relato (knowledge told; rules/combat.json#outside_powers.auto_mode; TNS-20261114-01). Quem adormece no turno viu antes."""
    conds = (c.character(who) or {}).get("conditions") or []
    if not any(isinstance(x, dict) and x.get("id") == "dormindo" for x in conds):
        return False
    rel = c.character_path(who)
    return not any(o.get("file") == rel and str(o.get("path") or "").startswith("conditions") and o.get("op") == "append"
                   and isinstance(o.get("value"), dict) and o["value"].get("id") == "dormindo" for o in turn.get("state_changes") or [])


def _apply_events(c: Campaign, turn: dict, rep: Report, end_abs: int, clock: dict) -> tuple[list[str], list[str]]:
    ids = _append_events(c, turn, rep, turn.get("events", []) or [], end_abs, clock)
    auto = turn.pop("_auto_knowledge", [])
    k_ids = _apply_knowledge(c, auto, rep, turn, end_abs, ids) if auto else []
    return ids, k_ids


def _fulfill_scheduled(c: Campaign, turn: dict, rep: Report, event_ids: list[str]) -> None:
    """``fulfills: SCH…`` no evento ou na decisão de NPC fecha o agendado pendente ou vencido que a cena jogou (decisão do
    autor, 2026-10-19)."""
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
        if item.get("limit"):  # o limite de um poder de outra obra só se vê ou se ouve de quem sabe (combat.json#outside_powers.limits)
            from .outside_powers import check_limit_fact
            check_limit_fact(c, rep, where, holder, item)
        via = str(item.get("via") or "")
        if item["source"] == "told" and not (c.entity_exists(via) or (via.startswith("fora:") and via[5:].strip())):
            rep.error("REF", f"{where}: 'told' exige 'via' com quem contou (id com ficha, ou 'fora:<quem>' para quem não tem ficha)")
        if item["source"] == "told" and via.startswith("fora:") and (pc := c.meta.get("player_character")) \
                and holder != pc and pc in (item.get("about") or []) and not _told_source(c, turn, item, event_ids, pc) \
                and not ((turn.get("intent") or {}).get("type") or "").startswith("creation."):  # o passado da criação não tem ledger
            rep.error("KNOWLEDGE_NO_SOURCE", f"{where}: '{via}' conta do PC sem origem no estado: o 'told' por quem não tem "
                                             f"ficha aponta de onde veio: o evento público (--event E…|@n com public_summary), o "
                                             f"evento e o elo, quem o viu além do PC e passou a notícia (--event E… --elo <id>), ou "
                                             f"um fato público (--fact F…|@f<n>); o que só o PC viveu sozinho (o lance no app, a "
                                             f"janela) ninguém conta (achados DEV-20261203-SL-39, shaka T000091)")
        if item["source"] == "told" and c.entity_exists(via):  # T-074: quem tem o selo não consegue contar o assunto
            from .knowledge import own_items
            shut = [k.get("id") for k in own_items(c, via) if k.get("sealed") and (
                (item.get("fact") and k.get("fact") == item.get("fact")) or set(k.get("about") or []) & set(item.get("about") or []))]
            if shut:
                rep.error("SEALED_KNOWLEDGE", f"{where}: {via} tem o assunto selado ({', '.join(shut)}): a língua não conta "
                                              f"(knowledge sealed); o selo se quebra por ação, nunca pela conversa")
                continue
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


def _told_source(c: Campaign, turn: dict, item: dict, event_ids: list[str], pc: str) -> bool:
    """O 'told' de quem não tem ficha vem de algo no estado: o evento que ficou público (public_summary), ou o elo (--elo:
    quem, ator ou testemunha do evento além do PC, passou a notícia ao de fora), ou um fato que não é segredo (F… gravado ou
    '@f<n>' do turno). Achado shaka T000091 (o autor, 2027-01-02: 'Recusa, pede o elo'): o Kiba contou à Hinata a
    designação da Torre, onde ele não estava, e passava porque o evento tinha outras testemunhas."""
    ev = _resolve_event(turn, item["event"], event_ids, c) if item.get("event") else None
    seen = set((ev or {}).get("actors") or []) | set((ev or {}).get("witnesses") or [])
    if ev is not None and (ev.get("public_summary") or item.get("link") in seen - {pc}):
        return True
    ref = str(item.get("fact") or "")
    if m := re.fullmatch(r"@f(\d+)", ref):
        facts = turn.get("facts") or []
        return int(m.group(1)) < len(facts) and not facts[int(m.group(1))].get("secret")
    return bool(ref) and any(f.get("id") == ref and not f.get("secret") and not f.get("retracted")
                             for f in c.load("world/facts.json", {}).get("facts", []))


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
    nasce no mesmo turno do fato que fixa a verdade (checks.json#mystery)."""
    data = c.load_copy("threads.json", None)
    changed = False
    for t in (data or {}).get("threads", []) or []:
        mystery = t.get("mystery") if isinstance(t.get("mystery"), dict) else {}
        # a revelação achada no turno também aponta o fato novo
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


def _means_problem(c: Campaign, m) -> str | None:
    if isinstance(m, str):
        ok = c.entity_exists(m) or m in (c.universe.rules("economy").get("items") or {})
        return None if ok else f"'{m}' não é id do cânone, do estado nem item da tabela"
    if not isinstance(m, dict) or not str(m.get("created") or "").strip():
        return f"{m!r}: o meio criado é {{created, rank, who}}"
    if m.get("rank") not in c.universe.work_ranks:
        return f"{m['created']}: rank '{m.get('rank')}' fora de {c.universe.work_ranks} (o rank do efeito)"
    if not c.entity_exists(str(m.get("who") or "")):
        return f"{m['created']}: who '{m.get('who')}' não existe (quem tem o rank ou vendeu)"
    return None


def _check_mystery_means(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """A verdade nova do mistério diz o meio com fonte (rules/checks.json#mystery.means; Demiurgus T-020)."""
    from . import rules as R
    if "threads.json" not in originals or not R.mystery_rules(c.universe).get("means"):
        return
    before = {t.get("id"): t for t in (originals["threads.json"] or {}).get("threads", []) or []}
    for t in c.load("threads.json", {"threads": []}).get("threads", []) or []:
        truth = (t.get("mystery") or {}).get("truth") if isinstance(t.get("mystery"), dict) else None
        if not isinstance(truth, dict) or not truth.get("statement"):
            continue
        old = ((before.get(t.get("id")) or {}).get("mystery") or {}).get("truth") or {}
        if (old.get("statement"), old.get("means")) == (truth.get("statement"), truth.get("means")):
            continue
        means = truth.get("means") if isinstance(truth.get("means"), list) else []
        bad = [p for p in map(lambda m: _means_problem(c, m), means) if p]
        if not means or bad:
            rep.error("MYSTERY_MEANS", f"fio {t.get('id')}: a verdade diz o meio em truth.means ({'; '.join(bad) or 'vazio'}): id do "
                                       f"cânone ou do estado, item da tabela, ou {{\"created\", \"rank\", \"who\"}} com quem o tem ou "
                                       f"vendeu (rules/checks.json#mystery.means)", "threads.json")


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
    passado) já alcançou."""
    ids, knowledge, report = [], [], []
    rumors = turn.get("rumors", []) or []
    if not rumors:
        return ids, knowledge, report
    data = c.load_copy("world/rumors.json", {"rumors": []})
    weights = list(c.universe.rules("social")["rumor_propagation"].get("weight") or {})
    for i, r in enumerate(rumors):
        if r.get("retract"):
            _retract_rumor(c, rep, f"rumors[{i}]", data, r, turn)
            continue
        if r.get("rumor") and r.get("reach") == "refazer":  # o lugar de origem mudou de pai num retcon (recado nº 22: o campo
            rec = next((x for x in data["rumors"] if x.get("id") == r["rumor"] and not x.get("retracted")), None)  # entrou em Ars)
            if rec is None or not str((turn.get("intent") or {}).get("type") or "").startswith("meta.retcon"):
                rep.error("REF", f"rumors[{i}]: refazer o alcance de {r['rumor']} exige rumor ativo e turno meta.retcon")
                continue
            weight = r.get("weight") or rec.get("weight")
            if weight not in (None, *weights):
                rep.error("SCHEMA", f"rumors[{i}]: weight {weight!r}: {', '.join(weights)} (rules/social.json#rumor_propagation.weight)")
                continue
            if weight:
                rec["weight"] = weight
            rec["reach"] = rumor_reach(c, rec["origin"], int(rec.get("started_day", end_abs)), weight)  # o dado de lugar do lote vale
            k, lines = deliver_rumor(rec, end_abs)
            knowledge += k
            report += lines
            if "as" not in r:
                continue
        if r.get("rumor") and "fame_settled" in r:  # o rumor que chegou e não move a fama ali (rules/social.json#fame.due)
            rec = next((x for x in data["rumors"] if x.get("id") == r["rumor"] and not x.get("retracted")), None)
            if rec is None or c.meta.get("player_character") not in (rec.get("about") or []) or not rec.get("delivered")                     or not str(r.get("fame_settled") or "").strip():
                rep.error("REF", f"rumors[{i}]: quitar a fama de {r['rumor']} exige rumor ativo sobre o PC, já entregue, e o motivo")
            else:
                rec["fame_settled"] = {"day": end_abs, "turn": turn["turn"], "reason": str(r["fame_settled"]).strip()}
            continue
        if r.get("rumor"):  # rumor já gravado que conhece o PC por outro nome (rules/social.json#fame.names)
            rec = next((x for x in data["rumors"] if x.get("id") == r["rumor"] and not x.get("retracted")), None)
            why = str(r.get("as_why") or "").strip()
            to_true = r.get("as") in pc_true_names(c)
            if rec is None or (r.get("as") not in pc_names(c) and not to_true):
                rep.error("REF", f"rumors[{i}]: marcar {r['rumor']} com 'as' exige rumor ativo e um nome do PC (profile.name, "
                                 f"profile.aliases, guild.alias)")
            elif (rec.get("as") or None) == (None if to_true else r["as"]):
                rep.error("REF", f"rumors[{i}]: {r['rumor']} já está nessa conta")
            elif (rec.get("as") or to_true) and not why:  # trocar a conta já marcada (achado dante T000191, o R0003)
                rep.error("REF", f"rumors[{i}]: {r['rumor']} está na conta {rec.get('as') or 'do nome verdadeiro'}: trocar pede o motivo "
                                 f"(\"as_why\": \"<motivo>\"); a fama já paga não se move sozinha, mova-a com operação que cite "
                                 f"{r['rumor']} (rules/social.json#fame.names.change)")
            elif (title := group_title(c, rec.get("statement") or "", None if to_true else r["as"])) and not why:
                rep.error("RUMOR_NAME", f"rumors[{i}]: {r['rumor']} cita '{title}', o PC pelo título: a conta é a dele "
                                        f"(as com o nome verdadeiro) ou diga por que é do grupo (\"as_why\": \"<motivo>\") "
                                        f"(rules/social.json#fame.names.title)")
            else:
                if why:
                    rec.setdefault("as_changed", []).append({"from": rec.get("as"), "to": None if to_true else r["as"],
                                                             "day": end_abs, "turn": turn["turn"], "reason": why})
                rec.pop("as", None)
                if not to_true:
                    rec["as"] = r["as"]
            continue
        if not r.get("statement") or not r.get("origin") or c.location(r.get("origin")) is None:
            rep.error("SCHEMA", f"rumors[{i}]: statement e origin (local existente) obrigatórios")
            continue
        true_name = r.get("as") in pc_true_names(c)  # 'as' com o nome verdadeiro: o PC pelo nome ou pelo título ('o rei dos Quincy')
        if r.get("as") and not true_name and r["as"] not in pc_names(c):
            rep.error("REF", f"rumors[{i}]: 'as' '{r['as']}' não é nome do PC na ficha (profile.aliases, guild.alias)")
            continue
        cited = names_in_text(c, r["statement"]) if c.meta.get("player_character") in (r.get("about") or []) else []
        if cited and not r.get("as"):  # achado dante T000176: 'os Quincy' sem 'as' cobrava a fama na conta do nome verdadeiro
            first = sorted(pc_true_names(c), key=len)[0] if pc_true_names(c) else "<nome verdadeiro>"
            rep.error("RUMOR_NAME", f"rumors[{i}] cita '{cited[0]}', outro nome do PC: diga a conta da fama — --as {cited[0]} "
                                    f"(o que o grupo ou o nome fez: names.{cited[0]}) ou --as {first} (o PC pelo nome ou pelo título, "
                                    f"como 'o rei dos {cited[0]}': regions) (rules/social.json#fame.names)")
            continue
        title = group_title(c, r["statement"], r.get("as")) if not true_name else None
        if title and not str(r.get("as_why") or "").strip():  # achado dante T000191: 'o líder dos Quincy' na conta da casa
            rep.error("RUMOR_NAME", f"rumors[{i}] cita '{title}', o PC pelo título, com --as {r['as']}: o título é da conta dele "
                                    f"(--as com o nome verdadeiro) ou diga por que é do grupo (--as-why \"o feito é do Gerard\") "
                                    f"(rules/social.json#fame.names.title)")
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
        if r.get("weight") not in (None, *weights):
            rep.error("SCHEMA", f"rumors[{i}]: weight {r['weight']!r}: {', '.join(weights)} (rules/social.json#rumor_propagation.weight)")
            continue
        rid = c.next_id("rumor", "R", 4)
        rec = {"id": rid, "about_event": about_event, "about": r.get("about", []), "statement": r["statement"],
               "accurate": bool(r.get("accurate", False)), "origin": r["origin"], "started_day": started,
               "reach": r.get("reach") or rumor_reach(c, r["origin"], started, r.get("weight")), "delivered": []}
        if r.get("weight"):
            rec["weight"] = r["weight"]
        if r.get("as") and not true_name:
            rec["as"] = r["as"]  # o nome por que o rumor conhece o PC: a fama vai para names.<nome> (SM §28)
            if str(r.get("as_why") or "").strip():
                rec["as_why"] = str(r["as_why"]).strip()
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
        if not isinstance(persist, list):  # o turno escrito à mão com um objeto só (achado dante_silbern T000201)
            rep.error("SCHEMA", "memory.persistent é lista: [{\"kind\", \"text\", \"importance\"}, …]")
            persist = []
        for i, p in enumerate(persist):
            extra = sorted(set(p) - set(MEMORY_KEYS)) if isinstance(p, dict) else []
            if extra:  # a chave fora do formato sumia calada (as tags da dante, o about da klein)
                rep.error("SCHEMA", f"memory.persistent[{i}]: {', '.join(extra)} fora do formato (vale: {', '.join(MEMORY_KEYS)}; "
                                    f"ids em related, palavras de busca em tags)")
                continue
            if not isinstance(p, dict) or p.get("kind") not in MEMORY_KINDS or not isinstance(p.get("importance"), int) or not p.get("text") \
                    or not isinstance(p.get("tags", []), list):
                rep.error("SCHEMA", f"memory.persistent[{i}]: kind ({'|'.join(MEMORY_KINDS)}), text e importance (1–10) obrigatórios; "
                                    f"tags em lista")
                continue
            mid = c.next_id("memory", "M", 4)
            data["items"].append({"id": mid, "kind": p["kind"], "text": p["text"], "importance": p["importance"],
                                  "status": p.get("status", "open"), "related": p.get("related", []), "tags": p.get("tags", []),
                                  "events": p.get("events", event_ids), "created_turn": turn["turn"], "resolved_turn": None})
            ids.append(mid)
        for mid in resolve:
            target = next((x for x in data["items"] if x.get("id") == mid), None)
            if target is None:
                rep.error("REF", f"memória persistente inexistente: {mid}")
                continue
            target["status"] = "resolved"
            target["resolved_turn"] = turn["turn"]
        from .memory import superseded

        for old in [x for x in data["items"] if x.get("status") == "open" and x.get("id") not in resolve]:
            newer = superseded(data["items"], old)  # DON-20261118-06: a M0020 ficou aberta com o livro no cofre
            if newer and newer.get("id") in resolve:
                rep.warn("MEMORY_SUPERSEDED", f"{old['id']} segue aberta e fala do mesmo que a {newer['id']}, resolvida agora: o "
                                              f"que ela diz ainda vale? Resolva no mesmo turno (memory.resolve_persistent) ou "
                                              f"anote o que mudou (memory.amend); o recap a mostra ao lado da nova")
        for i, a in enumerate(amend):  # o texto nunca muda; a nota se acrescenta, como evento compensatório
            target = next((x for x in data["items"] if isinstance(a, dict) and x.get("id") == a.get("id")), None)
            if target is None or not a.get("note"):
                rep.error("REF", f"memory.amend[{i}]: id de memória persistente existente e note obrigatórios")
                continue
            if not all(isinstance(a.get(k, []), list) for k in ("related", "tags")):
                rep.error("SCHEMA", f"memory.amend[{i}]: related e tags em lista")
                continue
            target.setdefault("notes", []).append({"turn": turn["turn"], "note": a["note"]})
            for k in ("related", "tags"):  # só acrescenta, como a nota (o que o apply descartava antes da leva 107)
                if a.get(k):
                    target[k] = list(dict.fromkeys([*(target.get(k) or []), *a[k]]))
        c.stage("memory/persistent.json", data)
    # crônica: eventos de importância >= 6 (e texto explícito)
    lines = []
    ev_rel = f"events/{session}.json"
    for ev in c.load(ev_rel, {"events": []}).get("events", []):
        if ev.get("id") in event_ids and int(ev.get("importance", 0)) >= 6:
            year, season, day = cal_mod.from_absolute(cal, int(ev["day"]))
            when = ev.get("happened") or f"{year_text(cal, year)} {cal.get('season_labels', {}).get(season, season)} {day}"
            off = " [fora de cena]" if ev.get("offscreen") else ""
            arc = f"🏛️ Marco de arco ({ev['arc_milestone']}): " if ev.get("arc_milestone") else ""  # progression.json#arc_milestone
            lines.append(f"- {when}{off}: {arc}{ev['summary']} ({ev['id']})")
    if mem.get("chronicle"):
        lines.append(f"- {cal_mod.label(cal, clock)}: {mem['chronicle']}")
    if lines:
        c.append_text("memory/chronicle.md", "\n".join(lines) + "\n", header="# Crônica da campanha\n\n")
    return ids


TURN_AMEND = re.compile(r"^(?:narrative|npc_decisions\[(\d+)\]\.decision|events\[(\d+)\]\.summary)$")


def _amend_turn(c: Campaign, turn: dict, a: dict, where: str, rep: Report) -> None:
    """Errata no registro selado: troca um trecho que aparece uma vez, o antigo fica em ``amended`` e o turno é selado de
    novo; o menu fica de fora (decisão do autor, 2026-10-19: a escolha vale pelo número). Casos: a narração
    selada com o herdeiro e o prazo errados, que a retomada relê para o estilo, e o lote reenviado que deixou uma decisão
    com fato inventado."""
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
    # o saber nascido no turno corrigido que ainda diz o que a errata tirou.
    # Medido na dante: 4 K velhos de verdade em 4 retcons com errata, 6 falsos num só.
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
    ``amended``, como a nota do memory.amend (o events/ é do engine). Com ``turn`` em vez de ``event``, é a errata
    do registro selado (_amend_turn)."""
    if "event_amend" in turn and not (isinstance(turn["event_amend"], list) and turn["event_amend"]):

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
        # feat, feat_rank e importance: marcar o feito que ninguém marcou sem apagar o evento (recado nº 22, dante E000245)
        fields = ("summary", "public_summary", "actors", "witnesses", "feat", "feat_rank", "importance", "arc_milestone")
        if not isinstance(a, dict) or a.get("field") not in fields or "value" not in a or not a.get("reason"):
            rep.error("SCHEMA", f"{where}: {{\"event\": \"E…\", \"field\": \"{'|'.join(fields)}\", \"value\": \"…\", \"reason\": \"…\"}}")
            continue
        # quem esteve lá, pelo ledger
        if a["field"] in ("actors", "witnesses") and not (isinstance(a["value"], list) and all(
                isinstance(w, str) and (w.startswith("_") or c.entity_exists(w)) for w in a["value"])):
            rep.error("SCHEMA", f"{where}: {a['field']} é a lista de ids que fica; o saber de quem sai se retira à parte (knowledge_changes com retract)")
            continue
        bad = {"feat": not isinstance(a["value"], bool),
               "feat_rank": a["value"] not in c.universe.guild_ranks,
               "importance": not (isinstance(a["value"], int) and not isinstance(a["value"], bool) and 1 <= a["value"] <= 10)}.get(a["field"])
        if bad:
            rep.error("SCHEMA", f"{where}: {a['field']} = {a['value']!r} (feat: true|false; feat_rank: {'/'.join(c.universe.guild_ranks)}; "
                                f"importance: 1–10)")
            continue
        rel = next((r for r in c.listdir("events") if any(e.get("id") == a.get("event") for e in c.load(r).get("events", []))), None)
        if rel is None:
            rep.error("REF", f"{where}: evento {a.get('event')} não existe")
            continue
        data = c.load_copy(rel)
        ev = next(e for e in data["events"] if e.get("id") == a["event"])
        ev.setdefault("amended", []).append({"turn": turn["turn"], "field": a["field"], "old": ev.get(a["field"]), "reason": a["reason"]})
        old = ev.get(a["field"])
        ev[a["field"]] = a["value"]
        c.stage(rel, data)
        if a["field"] == "summary":  # o registro do turno vai junto, como no caminho inverso (DEV-20261127-01, giraud T000062)
            t_rel = turn_rel(c, str(ev.get("turn") or ""))
            target = c.load_copy(t_rel) if ev.get("turn") and c.exists(t_rel) else {}
            ids = (target.get("assigned") or {}).get("events") or []
            n = ids.index(a["event"]) if a["event"] in ids else len(ids)
            rec = (target.get("events") or [])[n:n + 1]
            if rec and rec[0].get("summary") == old:
                rec[0]["summary"] = a["value"]
                target.setdefault("amended", []).append({"turn": turn["turn"], "field": f"events[{n}].summary",
                                                         "old": old, "new": a["value"], "reason": a["reason"], "seal_was": target.get("seal")})
                if target.get("seal"):
                    target["seal"] = turn_seal(target)
                c.stage(t_rel, target)
            tail = f"({a['event']})"  # a crônica também (DEV-20261217-SL-90, klein T000250: 19 erratas, a crônica com o texto velho)
            chron = c.load_text("memory/chronicle.md")
            fixed = [ln[:-len(tail)].replace(old, a["value"]) + f"[corrigido no {turn['turn']}] {tail}" if ln.endswith(tail)
                     and isinstance(old, str) and old in ln else ln for ln in chron.split("\n")]
            if fixed != chron.split("\n"):
                c.stage_text("memory/chronicle.md", "\n".join(fixed))
        if a["field"] == "arc_milestone" and a["value"]:  # o marco que chega depois ganha a linha dele; a antiga fica (recado nº 31)
            cal = c.universe.calendar()
            year, season, day = cal_mod.from_absolute(cal, int(ev["day"]))
            when = ev.get("happened") or f"{year_text(cal, year)} {cal.get('season_labels', {}).get(season, season)} {day}"
            c.append_text("memory/chronicle.md", f"- {when}: 🏛️ Marco de arco ({a['value']}): {ev['summary']} ({ev['id']})\n",
                          header="# Crônica da campanha\n\n")
