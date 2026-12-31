"""Decisões e chegadas de NPC no turno: só com o que ele sabe, laços, iniciativa fora de cena (agents/npc.md)."""

from __future__ import annotations

import copy
import json
import math
import re

from . import rules as R
from .campaign import Campaign
from .errors import Report
from .knowledge import knowledge_ids, knowledge_of, who_knows
from .memory import pc_terms, shown_memories
from .oracle import pc_minor
from .world import bond_with_pc, cited_in, name_owners
from .world import forgotten_offstage, initiative_move, wants_pc, motive_refs, next_initiative_day, review_line, unrecorded_ties, wants_review
from .apply_memory import _resolve_event
from .apply_narrative import _patron_id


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


NPC_WANT = ("mood", "intentions", "plan", "goals", "trajectory")  # o que o NPC quer (rules/social.json#npc_in_scene)


def npc_moved(turn: dict, d: dict, before: dict | None = None) -> bool:
    """A decisão mudou o que o NPC quer: na própria decisão (--agent-state) ou por op no agent state dele."""
    rel = f"agent_state/{d.get('npc')}.json"
    return any(k in NPC_WANT and (before is None or v != before.get(k)) for k, v in (d.get("agent_state") or {}).items()) or any(
        o.get("file") == rel and (o.get("op") == "create" or re.split(r"[.\[]", str(o.get("path") or ""))[0] in NPC_WANT)
        for o in turn.get("state_changes", []) or [])


def _check_gift_refusals(c: Campaign, turn: dict, rep: Report, event_ids: list[str], patron: dict, gift: dict) -> None:
    """A dádiva viva só nega por limite escrito, barreira gravada ou resposta de fato (rules/origins.json#patron.gift.refused).
    shortcut: conta as palavras de patron.refusal_words na prosa toda, sem saber quem falou; basta para o rótulo próprio dele."""
    if str((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")):
        return
    limits = R.trait_mechanics(c.universe, gift).get("gift_limits") or {}
    refused = [r for d in turn.get("npc_decisions") or [] if d.get("npc") == patron["id"] for r in d.get("refused") or []]
    for r in refused:
        kind, _, ref = str(r.get("basis") or "").partition(":")
        if not r.get("what") or not (kind in ("resposta", "brincadeira") or kind == "limite" and ref in limits
                                     or kind == "barreira" and _resolve_event(turn, ref, event_ids, c) is not None):
            rep.error("PATRON_GIFT_REFUSAL", f"refused {r!r}: {{basis: limite:<id de gift_limits>|barreira:<E…|@n>|resposta|brincadeira, what: <o que negou>}} "
                                             f"(rules/origins.json#patron.gift.refused)")
    said = sum(len(re.findall(rf"(?<!\w){re.escape(w)}(?!\w)", turn.get("narrative") or "")) for w in patron.get("refusal_words") or [])
    if said > len(refused):
        rep.error("PATRON_GIFT_REFUSAL", f"{patron.get('name')} nega {said} vez(es) na prosa e {len(refused)} negativa(s) têm base: o que a ficha "
                                         f"dá sai sem dado e sem marco; a que for de verdade vai em npc --refused "
                                         f"'<limite:id|barreira:E…|resposta|brincadeira>|<o que negou>' (rules/origins.json#patron.gift.refused)")


def desire_silence(c: Campaign, npc: str, upto: int) -> int:
    """Quantas decisões seguidas, nos turnos aplicados mais novos, a NPC tomou em cena com o PC sem --motive desejo (para em
    ``upto``; rules/social.json#npc_interest.desire_unshown_after, leva 133)."""
    pc, n = c.meta.get("player_character"), 0
    for rel in sorted(c.listdir("turns"), reverse=True):
        t = c.load(rel)
        present = (t.get("scene") or {}).get("present")  # sem a cena no registro, a decisão sem initiative é em cena
        if t.get("status") != "applied" or (present is not None and pc not in present):
            continue
        for d in reversed(t.get("npc_decisions") or []):
            if d.get("npc") != npc or (d.get("initiative") and present is not None and npc not in present):
                continue
            if "desejo" in [str(m) for m in d.get("motive") or []]:
                return n
            n += 1
            if n >= upto:
                return n
    return n


def _check_npc_decisions(c: Campaign, turn: dict, rep: Report, event_ids: list[str], end_abs: int,
                         k_index: dict[int, str]) -> None:
    static_after = int((c.universe.rules("social").get("npc_in_scene") or {}).get("static_after") or 0)
    present = set((turn.get("scene") or {}).get("present") or c.load("scene.json", {}).get("present") or [])
    seen = set(c.load("scene.json", {}).get("present") or [])  # a cena do turn new (o scene.json muda depois, no _apply_scene)
    remembered_by: dict[str, list[dict]] | None = None  # as lembranças do bloco 🫂, só se alguém em cena decidir sem citar
    patron = (c.meta.get("config") or {}).get("patron")
    gift = R.patron_gift(c.character(c.meta.get("player_character") or ""), patron)
    gift_id = patron.get("id") if gift else None
    if gift:
        _check_gift_refusals(c, turn, rep, event_ids, patron, gift)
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
        if npc == gift_id:  # a dádiva viva sabe o que o PC sabe (rules/origins.json#patron.gift)
            known = set(known) | set(knowledge_ids(c, c.meta.get("player_character")))
        for kid in uses:
            if kid not in known:
                # medido: o K era de outro ou era o id que o próprio turno ia dar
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
        if d.get("initiative") and present and npc not in present | seen:  # quem estava e saiu no meio decidiu em cena (shaka T000011)
            _check_offstage_initiative(c, turn, rep, where, d, event_ids)
        # decisão do autor, 2026-10-22: aviso (klein 60 de 67 nos últimos 40 turnos; dante 0 de 76); só de quem o 🫂 do turn new
        # mostrou, a cena de antes do turno: quem entra agora o GM vê no turn add (achado da simulação, relacoes_sim.py)
        if npc in seen and not uses and npc != gift_id:  # a dádiva é habilidade, sem agenda (autor 14/11, leva E LE-04)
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
        minor = pc_minor(c) if "desejo" in [str(m) for m in d.get("motive") or []] else None
        if minor:
            rep.error("CONTENT_POLICY", f"{where}: {npc} decide por --motive desejo, e o PC está fora do romance ({minor}): "
                                        f"sem desejo por ele, nem como motivo (policies/content.md)")
        prof, ni = ch.get("profile") or {}, c.universe.rules("social").get("npc_interest") or {}
        # o quer_muito avisa já na 1ª decisão sem o desejo (era a sem guarda; leva 355: o degrau no lugar da guarda)
        step = (prof.get("with_pc") or {}).get("degrau")
        after = int((ni.get("desire_unshown_by_step") or {}).get(step, ni.get("desire_unshown_after") or 0))
        if (after and wants_pc(ch) and not pc_minor(c) and c.meta.get("player_character") in present
                and npc in present and "desejo" not in [str(m) for m in d.get("motive") or []] and not pc_terms(c, npc)
                and desire_silence(c, npc, after - 1) >= after - 1):
            line = str(((prof.get("with_pc") or {}).get("por_degrau") or {}).get(step) or prof.get("desire_line") or "").strip() \
                or "sem with_pc.por_degrau: grave o gesto dela nesse degrau"
            rep.warn("DESIRE_UNSHOWN", f"{where}: {npc} quer o PC ({str(step).replace('_', ' ')}) e decidiu em cena com ele sem o "
                                       f"desejo ({after} seguida(s)): mostre-o nesta decisão, explícito (gesto, olhar, palavra, corpo), "
                                       f"e cite --motive desejo; {line} (rules/social.json#npc_interest)")
        if d.get("stance"):  # a linha da profile.stance que move a decisão (rules/social.json#npc_stance; recado nº 35)
            line = ((c.load(f"entities/characters/{npc}.json", {}).get("profile") or {}).get("stance") or {}).get(d["stance"])
            if not line:
                rep.error("STANCE_UNKNOWN", f"{where}: {npc} decide por --stance {d['stance']}, e a profile.stance dele não tem essa "
                                            f"linha: grave antes o que ele {STANCE_WORD[d['stance']]} (op set {npc} profile.stance.{d['stance']} \"…\")")
            elif d["stance"] != "admira" and c.meta.get("player_character") in present:
                if "mood" not in (d.get("agent_state") or {}) and not any(
                        o.get("file") == rel and str(o.get("path") or "").startswith("mood") for o in turn.get("state_changes") or []):
                    rep.error("STANCE_NO_REACTION", f"{where}: {npc} decide contra o PC pela stance ({d['stance']}: {line}) sem a "
                                                    f"reação gravada: o humor novo em --agent-state '{{\"mood\": \"…\"}}' (e a "
                                                    f"atitude da aresta, se pesar)")
                state["stance_vs_pc"] = {"line": d["stance"], "text": line, "turn": turn["turn"], "day": end_abs}
            elif d["stance"] == "admira" and c.meta.get("player_character") in present:
                state.pop("stance_vs_pc", None)  # a admiração voltada ao PC, depois, encerra a reação (recado nº 35)
        prior = copy.deepcopy({k: state.get(k) for k in NPC_WANT})
        if isinstance(d.get("agent_state"), dict):
            upd = dict(d["agent_state"])
            if isinstance(upd.get("reflections"), list):  # reflexão é histórico: acrescenta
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
        if static_after and npc != gift_id:
            before = int(state.get("static_decisions") or 0)
            still = not npc_moved(turn, d, prior)
            if still and not d.get("keeps") and before >= static_after:
                # decisão do autor, 2026-10-23: aviso, não recusa; ficar parado é decisão do NPC, e a recusa
                # convidava a inventar movimento para calar o apply (klein 75 de 79 paradas depois de 3; dante 0)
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


STANCE_WORD = {"admira": "admira", "nao_suporta": "não suporta", "teme": "teme"}
STANCE_KEYS = tuple(STANCE_WORD)


def check_npc_shape(c: Campaign, turn: dict, rep: Report) -> None:
    """O que o recado nº 35 do Designer cobra no uso, depois das decisões (o agent_state do turno no stage): a stance na NPC
    nova, a trajetória com forma, a que quer ou segura com a trajetória que diz o quê, e o topics de quem pesa com o PC."""
    from .jsonio import load_json
    from .world import bond_with_pc

    pc, patron = c.meta.get("player_character"), _patron_id(c)
    ops = turn.get("state_changes") or []
    for o in ops:
        rel, v = str(o.get("file") or ""), o.get("value")
        stance = ((v.get("profile") or {}).get("stance") if isinstance(v, dict) else None) or {}
        if o.get("op") == "create" and rel.startswith("entities/characters/npc_") and isinstance(v, dict) and v.get("kind") == "npc" \
                and not v.get("stub") and v.get("monster") is None and rel.rsplit("/", 1)[-1][:-5] != patron \
                and not (isinstance(stance, dict) and any(str(t).strip() for t in stance.values())):
            rep.error("STANCE_MISSING", f"{rel}: NPC nova com ficha sem profile.stance: ao menos uma linha de {', '.join(STANCE_KEYS)}, "
                                        f"uma coisa que alguém faz ou é (\"quem mente para o pai\", \"magia que ela não entende\"), não "
                                        f"um traço dela (policies/npc_conduct.md)")
    written = {f"agent_state/{d.get('npc')}.json" for d in turn.get("npc_decisions") or [] if "trajectory" in (d.get("agent_state") or {})}
    written |= {str(o.get("file")) for o in ops if str(o.get("file") or "").startswith("agent_state/")
                and (o.get("op") == "create" or str(o.get("path") or "").startswith("trajectory"))}
    for rel in sorted(written):
        new = (c.load(rel, {}) or {}).get("trajectory")
        old = (load_json(c.path(rel)) if c.path(rel).exists() else {}).get("trajectory")
        if new != old and new is not None and not (isinstance(new, dict) or str(new).strip().lower().startswith("não definida")):
            rep.error("TRAJECTORY_SHAPE", f"{rel}: trajetória nova em texto solto; escreva {{\"procura\": \"…\", \"evita\": \"…\", "
                                          f"\"oferece\": \"…\"}} (uma linha cada, sobre o PC e a vida dela) ou \"não definida\" "
                                          f"(policies/npc_conduct.md, Trajetória)")
    # o NPC de vínculo que decide sem trajetória com forma: o aviso do validate dizia "na próxima decisão dele" e nada cobrava
    # (achado dante T000225: Aden decidiu várias vezes na S0004 com a trajetória em texto solto; klein, 12 NPCs)
    bond_at = int((c.universe.rules("social").get("cast_rotation") or {}).get("bond_at_least", 2))
    for npc in dict.fromkeys(d.get("npc") for d in turn.get("npc_decisions") or []):
        edge = next((e for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges") or [] if e.get("to") == pc), None)
        if not npc or npc in (pc, patron) or not isinstance((edge or {}).get("bond"), int) or edge["bond"] < bond_at:
            continue
        traj = (c.load(f"agent_state/{npc}.json", {}) or {}).get("trajectory")
        if not (isinstance(traj, dict) or str(traj or "").strip().lower().startswith("não definida")):
            rep.error("TRAJECTORY_DUE", f"{npc} decide com vínculo {edge['bond']} com o PC e a trajetória "
                                        f"{'em texto solto' if traj else 'ausente'}: na mesma decisão, --agent-state "
                                        f"'{{\"trajectory\": {{\"procura\": \"…\", \"evita\": \"…\", \"oferece\": \"…\"}}}}' (o texto velho "
                                        f"vira as três linhas) ou \"não definida\" (policies/npc_conduct.md, Trajetória)")
    for o in ops:  # a que chega ao quer (o dado da ficha nova ou o degrau que sobe) diz o que procura no PC (leva 355)
        npc = str(o.get("file") or "").rsplit("/", 1)[-1].removesuffix(".json")
        value = o.get("value")
        got = ((value.get("profile") or {}).get("with_pc") or {}).get("degrau") if o.get("op") == "create" and isinstance(value, dict) \
            else value.get("degrau") if o.get("path") == "profile.with_pc" and isinstance(value, dict) \
            else value if o.get("path") == "profile.with_pc.degrau" else None
        if got in ("quer", "quer_muito"):
            traj = (c.load(f"agent_state/{npc}.json", {}) or {}).get("trajectory")
            if not (isinstance(traj, dict) and str(traj.get("procura") or "").strip()):
                rep.error("INTEREST_NO_TRAJECTORY", f"{npc} está no degrau {got.replace('_', ' ')} pelo PC; no mesmo turno, "
                                                    f"agent_state.trajectory.procura diz o que ela procura no PC e como, pela pessoa "
                                                    f"(op set agent_state/{npc} trajectory '{{\"procura\": \"…\", \"evita\": \"…\", \"oferece\": \"…\"}}', ou, na que "
                                                    f"nasce no turno, op create agent_state/{npc} com a trajectory; rules/social.json#npc_interest)")
    present = set((turn.get("scene") or {}).get("present") or c.load("scene.json", {}).get("present") or [])
    for d in turn.get("npc_decisions") or [] if pc in present else []:
        npc = d.get("npc")
        prof = (c.load(f"entities/characters/{npc}.json", {}) or {}).get("profile") or {}
        topics = [t for t in prof.get("topics") or [] if isinstance(t, str) and t.strip()] if isinstance(prof.get("topics"), list) else []
        hot = (bond_with_pc(c, npc) or 0) >= 2 or wants_pc({"profile": prof})
        if npc in present and npc != patron and hot and len(topics) < 2:
            rep.error("NPC_NO_TOPICS", f"{npc} decide em cena com o PC, pesa com ele (vínculo ≥ 2 ou o quer da escada) e não "
                                       f"tem 2–3 profile.topics: grave os assuntos que ela puxa sozinha (ofício, opinião, preocupação) "
                                       f"antes da conversa (policies/npc_conduct.md, 'Assunto próprio')")


def _private_uncaused(c: Campaign, turn: dict, originals: dict) -> dict[str, list[str]]:
    """Quem é da vida íntima do PC (romance, o quer da escada, vínculo ≥ cast_rotation.bond_at_least) e virou assunto da
    decisão fora de cena de um NPC hostil ou frio ao PC sem causa de antes do turno: laço dele, a mesma facção, um fio com os
    dois ou um evento com os dois (rules/social.json#private_life; autor, 2026-12-31, shaka T000041: o Danzō com o relatório
    da visita da Hinata). Medido: 94 decisões de hostil em 7 mesas, 1 acerto e 0 falso (a família Redbat tem a facção)."""
    pc = c.meta.get("player_character")
    present = set((turn.get("scene") or {}).get("present") or []) | set(c.load("scene.json", {}).get("present") or [])
    least = int((c.universe.rules("social").get("cast_rotation") or {}).get("bond_at_least", 2))
    chars, owners, out = c.characters(), None, {}
    rel = lambda n: (c.load(f"relationships/{n}.json", {}) or {}).get("edges", []) or []  # noqa: E731
    mine = {d.get("to") for d in rel(pc) if d.get("romance")}
    for d in turn.get("npc_decisions") or []:
        npc = d.get("npc")
        if not npc or npc in present or not any(e.get("to") == pc and e.get("attitude") in ("hostile", "cold") for e in rel(npc)):
            continue
        owners = owners or name_owners(c)
        text = json.dumps([d.get("decision"), d.get("agent_state"),
                           [s.get("value") for s in turn.get("state_changes") or [] if s.get("file") == f"relationships/{npc}.json"],
                           [e.get("summary") for e in turn.get("events") or [] if npc in e.get("actors") or []]], ensure_ascii=False)
        cited = {m for m in cited_in(owners, text, chars) - {npc, pc} if (chars.get(m) or {}).get("kind") == "npc"}
        intimate = {m for m in cited if m in mine or wants_pc(chars[m]) or (bond_with_pc(c, m) or 0) >= least
                    or any(e.get("to") == pc and e.get("romance") for e in rel(m))}
        if not intimate:
            continue
        before = originals.get(f"relationships/{npc}.json", c.load(f"relationships/{npc}.json", {}))
        cause = {e.get("to") for e in (before or {}).get("edges", []) or []}
        for f in c.factions().values():
            if npc in (f.get("members") or []):
                cause |= set(f["members"])
        for t in c.load("threads.json", {"threads": []}).get("threads", []) or []:
            if npc in (t.get("related") or []):
                cause |= set(t["related"])
        for e in (e for r in c.listdir("events") for e in c.load(r).get("events", []) if e.get("turn") != turn.get("id")):
            if npc in (e.get("actors") or []) + (e.get("witnesses") or []):
                cause |= set((e.get("actors") or []) + (e.get("witnesses") or []))
        if left := sorted(intimate - cause):
            out[npc] = left
    return out


def _check_ties(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """Laço citado sem relação gravada, de quem decide no turno ou nasce nele: aviso (decisão do autor, 2026-10-22)."""
    private = _private_uncaused(c, turn, originals)
    for npc, who in private.items():
        rep.warn("PC_PRIVATE_LIFE_UNCAUSED", f"{npc} é hostil ao PC e, fora de cena, cita {', '.join(who)}, da vida íntima do PC, "
                                             f"sem causa de antes do turno (laço, facção, fio ou evento com os dois): o vilão age "
                                             f"pelo que quer do PC (a aresta wants, os objetivos), no ritmo do fio dele; a vida "
                                             f"íntima do PC não é informação, alavanca nem gancho sem causa. Tire a citação ou "
                                             f"grave antes a causa que já existe (rules/social.json#private_life)")
    born = [rel.rsplit("/", 1)[-1][:-5] for rel, doc in originals.items() if doc is None and rel.startswith("entities/characters/npc_")]
    for npc in dict.fromkeys([d.get("npc") for d in turn.get("npc_decisions") or []] + born):
        ties = unrecorded_ties(c, npc) if npc and c.character(npc) else []
        ties = [t for t in ties if t not in private.get(npc, [])]  # o laço de alavanca sem causa não se grava
        if ties:
            edge = f'{{"to": "{ties[0]}", "bond": 0-5, "attitude": "…", "wants": "…"}}'
            how = (f"op append relationships/{npc} edges '{edge}'" if c.exists(f"relationships/{npc}.json")
                   else f"op create relationships/{npc} '{{\"from\": \"{npc}\", \"edges\": [{edge}]}}'")
            rep.warn("NPC_TIE_UNRECORDED", f"{npc} cita {', '.join(ties)} na ficha ou no que quer, sem relação gravada: grave o "
                                           f"laço do ponto de vista dele ({how}), para o contato e a situação dramática da "
                                           f"iniciativa e o bloco 🫂 o enxergarem; se o nome é de outro, sem ficha, não grave "
                                           f"laço falso: dê ficha a ele (o nome com dois donos deixa de casar)")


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
    # o PC que testemunha o evento em cena é o caminho (DEV-20261123-02); no offscreen ele não pode estar lá
    seen = any((set(e.get("witnesses") or []) | set(e.get("actors") or [])) - {npc} - ({pc} if e.get("offscreen") else set())
               or e.get("public_summary") for e in turn.get("events") or [] if npc in (e.get("actors") or []))
    told = any(k.get("holder") not in (npc, pc) or k.get("holder") == pc and (k.get("item") or {}).get("via") == npc
               for k in turn.get("knowledge_changes") or [])
    scheduled = any(o.get("file") == "agent_state/world.json" and str(o.get("path") or "").startswith("scheduled")
                    for o in turn.get("state_changes") or [])
    if not (seen or told or scheduled or turn.get("rumors")):
        rep.warn("NPC_NO_VECTOR", f"{where}: o que {npc} fez fora de cena não tem caminho até o PC: testemunha além dele, alguém "
                                  f"que fica sabendo (know), rumor ou agendado (Sylvester: só existe o que chega ao jogador)")


def _senses_host(c: Campaign, who: str) -> str | None:
    """O portador cujos sentidos o selado usa (rules/combat.json#conditions.selado, shares_senses_with; DEV-20261114-03)."""
    held = [x for x in (c.load(c.character_path(who), {}) or {}).get("conditions") or [] if isinstance(x, dict) and x.get("id") == "selado"]
    return held[0].get("shares_senses_with") if held else None


def _check_event_scene(c: Campaign, turn: dict, rep: Report) -> None:
    """Ator e testemunha sabem o evento inteiro. No lugar da cena e sem o PC viajar, quem não estava na cena nem antes nem
    depois é vazamento ou presença esquecida (decisão do autor, 2026-10-26). No turno de um evento só, o lugar é o de antes
    ou o de depois; no de vários, só o evento do lugar da cena depois do turno conta, e o de outro lugar (montagem, o Elo, a
    carta) fica fora (decisão do autor, 2026-11-07: "avisar só nos casos mais claros"; a Frida e o Konrad do T000176–T000180
    da dante, no palácio fora do present).
    Medido: um evento só, klein 5 e dante 3, quase todos reais; sem filtro nenhum, 63 e 31, quase todos montagem ou recado de
    longe; com o lugar da cena depois do turno nos turnos de vários eventos (a viagem não descarta: o evento da estrada fica
    fora pelo lugar), dante 9 de 144 turnos de cena (a Frida e o Konrad do T000176–T000180 e o Albrecht na guilda, todos em
    corpo; o Elo do T000181 fica fora) e klein 24 de 161 (arquivo/playtest:dev/playtest/leva102/transcript.md).
    Quem entra por iniciativa e percebe o evento, ou tem a saída gravada, fica fora (DEV-20261123-02): dante 15→12, don 22→20,
    giraud 3→1; os que saíram são entradas de passagem (a Flora que vem e volta), e a Frida e o Konrad do T000176 seguem."""
    events, pc = turn.get("events") or [], c.meta.get("player_character")
    if not events or (len(events) == 1 and any(o.get("file") == c.character_path(pc) and o.get("path") == "location"
                                               for o in turn.get("state_changes") or [])):
        return  # no de vários eventos, o da estrada já fica fora pelo lugar (o T000176 da dante chega ao palácio viajando)
    old, new = c.load("scene.json", {}), turn.get("scene") or {}
    places = (old.get("location"), new.get("location")) if len(events) == 1 else (new.get("location") or old.get("location"),)
    here = set(old.get("present") or []) | set(new.get("present") or [])
    # quem entra e sai no meio do turno não é vazamento (DEV-20261123-02): a iniciativa que percebe o evento, ou a saída gravada
    moved = {str(o.get("file"))[len("entities/characters/"):-5] for o in turn.get("state_changes") or []
             if o.get("path") == "location" and str(o.get("file") or "").startswith("entities/characters/")}
    moved |= {str(o.get("file"))[len("entities/characters/"):-5] for o in turn.get("state_changes") or []  # morto no turno (SL-22)
              if o.get("path") == "status" and o.get("value") == "dead" and str(o.get("file") or "").startswith("entities/characters/")}
    decisions = turn.get("npc_decisions") or []
    for i, e in enumerate(events):
        who = (e.get("actors") or []) + (e.get("witnesses") or [])
        if e.get("offscreen") or pc not in who or not e.get("location") or e["location"] not in places:
            continue
        came = {d.get("npc") for d in decisions if d.get("initiative")
                and ({f"@{i}", e.get("id")} & set(d.get("perceived") or []))}
        out = sorted({w for w in who if w not in here and w not in (pc, _patron_id(c)) and not str(w).startswith("_")
                      and w not in came and w not in moved
                      and _senses_host(c, w) not in who})  # o selado vê pelo portador que está no evento (DEV-20261114-04)
        if out:
            rep.warn("EVENT_OUTSIDE_SCENE", f"evento @{i}: {', '.join(out)} não estava na cena antes nem depois do turno e sabe o "
                                            f"evento inteiro: se estava lá e ficou, ponha em scene.present; se entrou e saiu, grave "
                                            f"a saída (op set entities/characters/<id> location <para onde foi>) ou a iniciativa "
                                            f"dele com --perceived @{i}; se não estava, tire do evento (quem soube de longe vai num "
                                            f"know com o que soube)")


def _check_private_scene(c: Campaign, turn: dict, rep: Report) -> None:
    """Lugar privado (local com 'private_to'; vazio = só o PC): quem não está na lista e entra no scene.present sem decisão
    com motivo no turno (--motive ou --uses) recebe SCENE_PRIVATE (rules/social.json#scene_cast.private; recado nº 26 do
    Designer). Entrar = não estava na cena de antes no mesmo lugar; o patrono, que só o PC vê, não conta."""
    old, new = c.load("scene.json", {}), turn.get("scene") or {}
    where = new.get("location") or old.get("location")
    loc = c.location(where) if where else None
    if not loc or "private_to" not in loc:
        return
    pc = c.meta.get("player_character")
    allowed = set(loc.get("private_to") or []) | {pc, _patron_id(c)}
    before = set(old.get("present") or []) if old.get("location") == where else set()
    why = {d.get("npc") for d in turn.get("npc_decisions") or [] if d.get("motive") or d.get("uses_knowledge")}
    out = sorted(n for n in (new.get("present") or old.get("present") or []) if n not in allowed | before | why
                 and (c.character(n) or {}).get("kind") == "npc")
    if out:
        rep.warn("SCENE_PRIVATE", f"{', '.join(out)} na cena de {loc.get('name') or where}, lugar privado (private_to: "
                                  f"{', '.join(loc.get('private_to') or [pc])}), sem decisão com motivo neste turno: quem entra "
                                  f"precisa de motivo gravado (chamado, agenda ou decisão com --motive ou --uses) e bate na "
                                  f"porta, e quem abre é o jogador; se não entrou, tire do scene.present "
                                  f"(rules/social.json#scene_cast.private)")


def _check_arrivals(c: Campaign, turn: dict, rep: Report) -> None:
    """Chegada ou compromisso com prazo que vive só no saber nunca vem: o mundo traz o que tem schedule.
    As palavras são da língua da campanha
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


def _check_schedule_reach(c: Campaign, turn: dict, rep: Report) -> None:
    """Agendado com quem a rota não traz a tempo: a ficha longe do local do evento, a mais dias de estrada do que faltam
    (achado don_asura AC-20261112-03: a comitiva da rainha marcada para esta noite em Ars, e o mesmo turno pôs a ficha
    dela nas Terras Bluewolf, a 4 dias; na virada o _fire_scheduled a daria por 'não aconteceu'). Só o que o turno toca:
    o agendado gravado ou a ficha que muda de lugar."""
    from .turns import _route

    ops = turn.get("state_changes") or []
    scheduled = any(o.get("file") == "agent_state/world.json" and str(o.get("path") or "").startswith("scheduled") for o in ops)
    moved = {o.get("file") for o in ops if o.get("path") == "location" or o.get("op") == "create"}
    today = int((turn.get("clock_before") or {}).get("absolute_day") or c.load("world/clock.json", {}).get("absolute_day") or 0)
    pc = c.meta.get("player_character")
    for s in c.load("agent_state/world.json", {}).get("scheduled") or []:
        ev = s.get("event") or {}
        loc = ev.get("location")
        if s.get("status") not in ("pending", "due") or not loc or ev.get("type") == "travel":
            continue
        for a in ev.get("actors") or []:
            where = (c.character(a) or {}).get("location") if a != pc else None
            if not where or not (scheduled or c.character_path(a) in moved):
                continue
            here, there = c.location_chain(where), c.location_chain(loc)
            if loc in here or where in there:
                continue
            legs = [float(r["days"]) for x in here for y in there if (r := _route(c, x, y)) and r.get("days") is not None]
            left = int(s.get("day", today)) - today
            if legs and math.floor(min(legs)) > left:  # dia inteiro de estrada além do que falta: meia hora no mesmo dia vale (Beatriz, 0,02)
                rep.error("SCHEDULE_UNREACHABLE", f"{s.get('id')} ({(s.get('description') or '')[:80]}) é em {left} dia(s) em "
                          f"{loc}, e {a} está em {where}, a {min(legs):g} dia(s) de estrada: se já vem a caminho, a ficha vai "
                          f"para onde está agora (op set {c.character_path(a)} location <local no caminho ou o do evento>); "
                          f"se ainda não saiu, o agendado vai para o dia em que a rota o traz (dia {today + math.ceil(min(legs))})")


def _check_agenda_met(c: Campaign, turn: dict, rep: Report) -> None:
    """O agendado da 📅 com o PC e outro ator, antes do prazo, e o turno põe o PC em cena com todos eles: avisa uma vez
    (carimba met) que ele pode já ter se cumprido (achado don_asura T000270: o prazo para voltar do sul ficou seis dias no
    cabeçalho depois que o Don voltou e esteve com a rainha). Fechar ou não é do GM: --fulfills, cancelar ou deixar."""
    pc = c.meta.get("player_character")
    seen = [set(e.get("actors") or []) | set(e.get("witnesses") or []) for e in turn.get("events") or []
            if isinstance(e, dict) and not e.get("offscreen")]
    born = {(o.get("value") or {}).get("id") for o in turn.get("state_changes") or []  # marcado agora com quem está em cena
            if o.get("file") == "agent_state/world.json" and o.get("op") == "append" and o.get("path") == "scheduled"
            and isinstance(o.get("value"), dict)}  # (achado shaka T000012: o teste dos guizos de amanhã)
    ws = c.load_copy("agent_state/world.json", {})
    hit = False
    for s in ws.get("scheduled") or []:
        who = set((s.get("event") or {}).get("actors") or [])
        if s.get("status") != "pending" or not s.get("agenda") or s.get("met") or s.get("id") in born or pc not in who or len(who) < 2                 or not any(who <= w for w in seen):
            continue
        s["met"], hit = turn["turn"], True
        rep.warn("AGENDA_MET", f"{s.get('id')} ({(s.get('description') or '')[:80]}): o PC está em cena com "
                               f"{', '.join(sorted(who - {pc}))} antes do prazo. Se o encontro já o cumpre, o evento leva "
                               f"--fulfills {s.get('id')}; se perdeu o sentido, cancele (op set agent_state/world.json "
                               f"scheduled[id={s.get('id')}].status cancelled); se ainda vale, deixe")
    if hit:
        c.stage("agent_state/world.json", ws)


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
    """O NPC que decidiu sem 'initiative' nos últimos ``scenes`` turnos de cena."""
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
