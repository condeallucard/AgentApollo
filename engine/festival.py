"""O Festival da Colheita e as almas (rules/combat.json#outside_powers.festival e souls; plano Tensura §3; decisão do autor
2026-11-11). Tudo é opt-in da ficha: só quem tem traço com mechanics.awakens desperta e conta almas.

- a Iniciação: a condição dormindo com source festival:<E…>, por uma das duas portas (FESTIVAL_DOOR); o engine carimba o dia
  e o retrato da ficha (before): as fases vêm em turnos do sono, e o despertar confere contra ele (leva D, autor 13/11);
- o despertar: o turno que tira esse sono, depois dos dias, com todas as partes desde a Iniciação (FESTIVAL_EARLY,
  FESTIVAL_INCOMPLETE, FESTIVAL_GIFT_MISSING);
- a evolução é a que cada traço declara (mechanics.evolves {into, at: festival|peca, needs?, mechanics?}): a do Festival
  só com a peça (needs = mechanics.piece de outro traço), a da peça no turno em que ela chega; a que vai esperar o jogador
  sabe antes da Iniciação (FESTIVAL_PIECE_MISSING, EVOLVE_ON_PIECE; TNS-04, autor 14/11);
- a ressurreição de um morto é fase opcional, só de quem tem a alma guardada pelo portador e pagando almas (FESTIVAL_REVIVE);
- stats.souls sobe só pelas mortes do turno, com o portador ou um nomeado em actors (SOULS_UNSEEN).
"""

from __future__ import annotations

from . import rules as R
from .genealogy import GEN, _by_id
from .outside_powers import top_rank, trait_with

FEST = "festival:"
RULE = "rules/combat.json#outside_powers.festival"


def rule(u) -> dict:
    return (u.rules("combat").get("outside_powers") or {}).get("festival") or {}


def sleep_of(ch: dict | None) -> dict | None:
    """A condição do sono do Festival (dormindo com source festival:<E…>), ou None."""
    return next((x for x in (ch or {}).get("conditions") or [] if isinstance(x, dict) and x.get("id") == "dormindo"
                 and str(x.get("source") or "").startswith(FEST)), None)


def soul_weight(u, ch: dict | None) -> int:
    """Pessoa comum 1, cada rank acima ×per_rank (o maior rank da ficha; rules/combat.json#outside_powers.souls)."""
    w = ((u.rules("combat").get("outside_powers") or {}).get("souls") or {}).get("weight") or {}
    if not w:  # o universo sem o Festival (Demiurgus T-034): ninguém pesa
        return 0
    top = top_rank(u, ch)
    return int(w["base"]) * int(w["per_rank"]) ** (u.rank_index(top) if top else 0)


def door_line(u, ch: dict | None) -> str | None:
    """A porta do Festival a cada turno e no recap, enquanto falta a evolução que ele traz (achado don_asura T000263: o menu
    ofereceu caçar um Dragão Vermelho S como caminho do Festival, e monstro pesa 0)."""
    if not ch or not trait_with(u, ch, "awakens")[0] or sleep_of(ch):
        return None
    if not any(not evolved(u, t, ev, ch) for t, ev in evolutions(u, ch, "festival")):
        return None
    w = ((u.rules("combat").get("outside_powers") or {}).get("souls") or {}).get("weight") or {}
    return (f"🌾 Festival de {(ch.get('profile') or {}).get('name') or ch.get('id')}: {int((ch.get('stats') or {}).get('souls') or 0)}/"
            f"{int(rule(u).get('souls', 10000))} almas (só gente: pessoa comum {w['base']}, cada rank ×{w['per_rank']}; monstro e "
            f"fauna 0) ou um marco {' ou '.join(rule(u).get('milestones') or [])} no turno. Caça de monstro não abre a porta: "
            f"opção de menu ou fala de NPC não a promete ({RULE})")


def evolutions(u, ch: dict | None, at: str) -> list[tuple[dict, dict]]:
    """(traço, evolves) de cada traço que declara mechanics.evolves com esse at."""
    return [(t, ev) for t in ((ch or {}).get("abilities") or {}).get("traits") or [] if isinstance(t, dict)
            for ev in [R.trait_mechanics(u, t).get("evolves")] if isinstance(ev, dict) and ev.get("at") == at]


def has_piece(u, ch: dict | None, needs) -> bool:
    return not needs or any(R.trait_mechanics(u, t).get("piece") == needs
                            for t in ((ch or {}).get("abilities") or {}).get("traits") or [] if isinstance(t, dict))


def evolved(u, t: dict | None, ev: dict, ch: dict | None = None) -> bool:
    """O traço virou o que declarou: o nome, as mechanics que a evolução pede e, quando declarados, o estágio, os limites que
    caem (drops_limits) e a peça sacrificada (consumes). O nome sozinho passava com o Degenerado e o limite de antes
    (TNS-20261114-01, sonda do Codex); a evolução sem sacrifício declarado segue valendo só pelo nome."""
    m = R.trait_mechanics(u, t or {})
    if (t or {}).get("name") != ev.get("into") or not all(m.get(k) for k in ev.get("mechanics") or {}):
        return False
    if ev.get("stage") is not None and int((t or {}).get("stage") or 1) != int(ev["stage"]):
        return False
    if any(k in (m.get("gift_limits") or {}) for k in ev.get("drops_limits") or []):
        return False
    return not (ev.get("consumes") and ch is not None and has_piece(u, ch, ev.get("needs")))


def snapshot(c, ch: dict) -> dict:
    """A ficha no começo do sono, no que o despertar confere: estágio de cada traço, mana máxima, resistências e as formas
    dos grupos da árvore (se ele é a cabeça)."""
    tree = c.load(GEN, None) or {}
    traits = [t for t in (ch.get("abilities") or {}).get("traits") or [] if isinstance(t, dict)]
    return {"stages": {t.get("id"): int(t.get("stage") or 1) for t in traits},
            "mana_max": int(((ch.get("stats") or {}).get("mana") or {}).get("max") or 0),
            "resisted": {t.get("id"): {x.get("type"): x.get("stage") for x in t.get("resisted") or [] if isinstance(x, dict)}
                         for t in traits if t.get("resisted")},
            "groups": {gid: g.get("form") for gid, g in _by_id(tree, "groups").items()} if tree.get("head") == ch.get("id") else {},
            "evolves": {t.get("id"): dict(ev, ready=has_piece(c.universe, ch, ev.get("needs")))
                        for t, ev in evolutions(c.universe, ch, "festival")}}


def check(c, turn: dict, rep, originals: dict) -> None:
    if (turn.get("intent") or {}).get("type", "").startswith("meta.retcon"):
        return
    _souls(c, turn, rep, originals)
    _revive(c, turn, rep, originals)
    clock = dict(c.load("world/clock.json", {}) or {})  # o dia do fim do turno: o despertar pode trazer o próprio time advance
    per_day = int(c.universe.calendar()["minutes_per_day"])
    mins = int(clock.get("minute") or 0) + max(0, int((turn.get("time") or {}).get("advance_minutes") or 0))
    clock["absolute_day"] = int(clock.get("absolute_day") or 0) + mins // per_day
    for rel, before in originals.items():
        if not rel.startswith("entities/characters/") or not isinstance(before, dict):
            continue
        after = c.load(rel, {}) or {}
        was, now = sleep_of(before), sleep_of(after)
        _on_piece(c.universe, rep, rel, before, after)
        _on_name(c.universe, turn, rep, rel, before, after)
        _souls_piece(c.universe, turn, rep, rel, before, after)
        if now and not was:
            _initiation(c, turn, rep, rel, before, after, now, clock)
        elif was and not now:
            _awakening(c, turn, rep, originals, rel, before, after, was, clock)


def _initiation(c, turn, rep, rel, before, after, cond, clock) -> None:
    u = c.universe
    if not trait_with(u, after, "awakens")[0]:
        rep.error("FESTIVAL_DOOR", f"{rel}: o sono do Festival só de quem tem traço com mechanics.awakens ({RULE})")
        return
    need = int(rule(u).get("souls", 10000))
    reasons = [str(o.get("reason") or "") for o in turn.get("state_changes") or []]
    tiers = {r.split(":")[1] for r in reasons if r.startswith("marco:") and r.count(":") >= 2}
    paid = -sum(int(o.get("value") or 0) for o in turn.get("state_changes") or [] if o.get("file") == rel and o.get("op") == "inc"
                and o.get("path") == "stats.souls" and str(o.get("reason") or "").startswith(FEST))
    had = int((before.get("stats") or {}).get("souls") or 0)
    if not tiers & set(rule(u).get("milestones") or []) and not (had >= need and paid >= need):
        rep.error("FESTIVAL_DOOR", f"{rel}: o Festival abre por uma das portas — (a) reason marco:<{'|'.join(rule(u).get('milestones') or [])}>:"
                                   f"<feito> no turno, ou (b) stats.souls ≥ {need} (tem {had}) consumidas: op inc stats.souls -{need} "
                                   f"--reason {cond.get('source')} ({RULE})")
    waits = sorted(f"{ev.get('into')} (falta {ev.get('needs')})" for at in ("festival", "peca") for _, ev in evolutions(u, after, at)
                   if not has_piece(u, after, ev.get("needs")))  # a da peça ainda por vir também: na obra viria antes
    if waits and sorted(cond.get("waits") or []) != waits:
        rep.error("FESTIVAL_PIECE_MISSING", f"{rel}: o Festival vai acontecer sem: {'; '.join(waits)}. O jogador sabe ANTES de "
                                            f"iniciar (na confirmação da intenção, quem o portador ouve diz o que fica para depois e "
                                            f"por quê; ele pode esperar a peça), e a condição grava waits: {waits} ({RULE})")
    data = c.load_copy(rel)  # o dia em que dormiu e a ficha de antes, carimbados pelo engine: o despertar conta dali
    for x in data.get("conditions") or []:
        if isinstance(x, dict) and x.get("id") == "dormindo" and x.get("source") == cond.get("source"):
            x["since_day"] = int(clock.get("absolute_day") or 0)
            x["before"] = snapshot(c, before)
    c.stage(rel, data)


def _awakening(c, turn, rep, originals, rel, before, after, cond, clock) -> None:
    u = c.universe
    cid = after.get("id") or rel.rsplit("/", 1)[-1][:-5]
    days = int(rule(u).get("days", 3))
    gone = int(clock.get("absolute_day") or 0) - int(cond.get("since_day") or 0)
    if gone < days:
        rep.error("FESTIVAL_EARLY", f"{rel}: {cid} dorme há {gone} dia(s); a Iniciação dura {days} (o tempo passa com ele dormindo: time advance, ou advance_minutes no turno; {RULE})")
    snap = cond.get("before") or snapshot(c, before)  # sono de antes da leva D, sem retrato: vale a ficha do turno
    new_t = [t for t in (after.get("abilities") or {}).get("traits") or [] if isinstance(t, dict)]
    eid = str(cond.get("source"))[len(FEST):]
    miss = []
    by_id = {t.get("id"): t for t in new_t}
    for tid, ev in (snap.get("evolves") or {}).items():  # só o que a ficha declarou, e só com a peça
        if (ev.get("ready") or has_piece(u, after, ev.get("needs"))) and not evolved(u, by_id.get(tid), ev, after):
            need = ", ".join(ev.get("mechanics") or {})
            miss.append(f"{tid} evolui em {ev.get('into')} (set name {ev.get('into')}{'; mechanics ' + need if need else ''}"
                        f"{'; stage ' + str(ev['stage']) if ev.get('stage') is not None else ''}"
                        f"{'; sai de gift_limits: ' + ', '.join(ev['drops_limits']) if ev.get('drops_limits') else ''}"
                        f"{'; a peça ' + str(ev.get('needs')) + (' é sacrificada (op remove o traço dela)' if ev.get('consumes') else ' entra nele') if ev.get('needs') else ''})")
    for t in new_t:
        m = R.trait_mechanics(u, t)
        if m.get("learns_resistance") and t.get("id") in snap["resisted"] and \
                {x.get("type"): x.get("stage") for x in t.get("resisted") or [] if isinstance(x, dict)} == snap["resisted"][t.get("id")]:
            miss.append(f"{t.get('name')}: ao menos uma resistência sobe a anulacao ou um tipo novo entra, cada um pelo efeito e "
                        f"dito no anúncio (reason {cond.get('source')})")
    lorde = next((t for t in new_t if t.get("source") == cond.get("source") and t.get("id") not in snap["stages"]
                  and R.trait_mechanics(u, t).get("revives_at_zero")), None)
    if not lorde:
        miss.append(f"o traço do despertar com source {cond.get('source')} e mechanics.revives_at_zero (a regeneração)")
    factor = int(R.trait_mechanics(u, lorde or {}).get("mana_factor") or rule(u).get("mana_factor", 3))
    top0 = int(snap["mana_max"])
    if int(((after.get("stats") or {}).get("mana") or {}).get("max") or 0) < factor * top0:
        miss.append(f"mana máxima ×{factor} ({factor * top0}; op inc stats.mana.max --reason trait:<o traço do despertar>; o fator é "
                    f"mechanics.mana_factor do traço, senão o da regra)")
    if not any(isinstance(e, dict) and e.get("feat") and e.get("feat_rank") and cid in (e.get("actors") or [])
               for e in turn.get("events") or []):  # o feito liga o eco e a fama que já existem
        miss.append(f"o evento do despertar como feito (feat: true, feat_rank, {cid} em actors, testemunhas e public_summary; "
                    f"a fama corre pelo feito, rules/social.json#victory_echo.feat; o despertar é a recompensa dele: "
                    f"reward_of @<o próprio evento>, reward {{category: corpo, item: <o traço do despertar>, uso_hoje}})")
    if trait_with(u, after, "world_voice")[0] and not any(isinstance(e, dict) and e.get("world_voice") for e in turn.get("events") or []):
        miss.append("a Voz do Mundo anuncia a conclusão (event … world_voice {says, heard_by}; rules/combat.json#outside_powers.world_voice)")
    if miss:
        rep.error("FESTIVAL_INCOMPLETE", f"{rel}: o despertar confere tudo desde a Iniciação — falta: {'; '.join(miss)} ({RULE})")
    tree = c.load(GEN, None) or {}
    if tree.get("head") != cid:
        return
    lack = []
    for nid in _by_id(tree, "named"):  # o Presente pode vir numa fase do sono: o source diz de qual Festival
        if not any(isinstance(t, dict) and t.get("source") == f"presente:{eid}"
                   for t in ((c.character(nid) or {}).get("abilities") or {}).get("traits") or []):
            lack.append(f"{nid} (traço com source presente:{eid}, o desejo dele pelo profile.wants e a decisão do papel NPC)")
    lack += [f"grupo {gid} sobe uma forma (form nova)" for gid, g in _by_id(tree, "groups").items()
             if gid in snap["groups"] and g.get("form") == snap["groups"][gid]]
    if lack:
        rep.error("FESTIVAL_GIFT_MISSING", f"{GEN}: o Presente desce pela árvore no despertar — falta: {'; '.join(lack)} ({RULE})")


def _on_piece(u, rep, rel: str, before: dict, after: dict) -> None:
    """A evolução at: peca acontece no turno em que a peça chega à ficha (a Gula ao devorar a fome; TNS-04)."""
    for t, ev in evolutions(u, before, "peca"):
        if not has_piece(u, before, ev.get("needs")) and has_piece(u, after, ev.get("needs")):
            now = next((x for x in (after.get("abilities") or {}).get("traits") or [] if isinstance(x, dict) and x.get("id") == t.get("id")), None)
            if not evolved(u, now, ev, after):
                need = ", ".join(ev.get("mechanics") or {})
                rep.error("EVOLVE_ON_PIECE", f"{rel}: a peça {ev.get('needs')} chegou: {t.get('name')} evolui em {ev.get('into')} neste "
                                             f"turno (set name {ev.get('into')}{'; mechanics ' + need if need else ''}; a próxima "
                                             f"evolução, se houver, em mechanics.evolves) ({RULE})")


def _on_name(u, turn: dict, rep, rel: str, before: dict, after: dict) -> None:
    """A evolução at: nome vem no turno em que o dono dá um nome ao traço (op set …traits[id=<t>].name <nome> --reason
    nome:<o dono>), e só nele: o Raphael vira Manas quando o Rimuru o nomeia Ciel (LN 15, cap. 2; achado don_asura T000291,
    autor 21/11). O nome dado é o name; o into fica nos aliases, para o cartão do estágio achar."""
    for t, ev in evolutions(u, before, "nome"):
        now = next((x for x in (after.get("abilities") or {}).get("traits") or [] if isinstance(x, dict) and x.get("id") == t.get("id")), None)
        named = any(o.get("file") == rel and str(o.get("path")) == f"abilities.traits[id={t.get('id')}].name"
                    and str(o.get("reason") or "").startswith("nome:") for o in turn.get("state_changes") or [])
        done = now is not None and ev.get("into") in (now.get("aliases") or []) and evolved(u, now, dict(ev, into=now.get("name")), after)
        if named and not done:
            rep.error("EVOLVE_ON_NAME", f"{rel}: o dono deu nome a {t.get('name')}: ele evolui em {ev.get('into')} neste turno "
                                        f"(o nome dado é o name; {ev.get('into')} em aliases"
                                        f"{'; stage ' + str(ev['stage']) if ev.get('stage') is not None else ''}"
                                        f"{'; sai de gift_limits: ' + ', '.join(ev['drops_limits']) if ev.get('drops_limits') else ''}; "
                                        f"set mechanics.evolves null ou a próxima) ({RULE})")
        elif done and not named:
            rep.error("EVOLVE_ON_NAME", f"{rel}: {t.get('name')} vira {ev.get('into')} só quando o dono lhe dá um nome: op set "
                                        f"abilities.traits[id={t.get('id')}].name \"<o nome>\" --reason nome:{after.get('id')} ({RULE})")


def _souls_piece(u, turn: dict, rep, rel: str, before: dict, after: dict) -> None:
    """A peça que nasce da colheita (o Impiedoso do Rimuru, em Falmuth) entra só no turno em que as almas do portador chegam
    ao total do Festival, com ele em actors (rules/combat.json#outside_powers.festival.souls_pieces; autor 15/11)."""
    sp = rule(u).get("souls_pieces") or {}
    for piece in sp.get("pieces") or []:
        if has_piece(u, before, piece) or not has_piece(u, after, piece):
            continue
        need, had = int(rule(u).get("souls", 10000)), int((before.get("stats") or {}).get("souls") or 0)
        ups = [o for o in turn.get("state_changes") or [] if o.get("file") == rel and o.get("path") == "stats.souls"
               and str(o.get("reason") or "").startswith("almas:")]
        peak = had + sum(int(o.get("value") or 0) for o in ups if o.get("op") == "inc") \
            + sum(int(o.get("value") or 0) - had for o in ups if o.get("op") == "set")
        own = any(after.get("id") in (e.get("actors") or []) for e in turn.get("events") or [] if isinstance(e, dict))
        if not (had < need <= peak and own):
            rep.error("PIECE_BEFORE_SOULS", f"{rel}: a peça {piece} nasce só no turno em que as almas do portador chegam a {need} "
                                            f"pelas mortes do turno (op inc stats.souls --reason almas:<E…>; tem {had}, chegaria a "
                                            f"{peak}), com ele em actors do evento; a colheita dos nomeados não conta "
                                            f"({RULE}.souls_pieces)")


def _souls(c, turn: dict, rep, originals: dict) -> None:
    """stats.souls sobe só pelas mortes do turno: as fichas que morreram (pelo peso do rank) e a população que caiu, com o
    portador ou um nomeado dele em actors (rules/combat.json#outside_powers.souls)."""
    u = c.universe
    ups = [o for o in turn.get("state_changes") or [] if o.get("path") == "stats.souls" and o.get("op") in ("inc", "set")]
    if not ups:
        return
    # só gente pesa, como na obra: monstro (bloco monster) vale 0 (DEV-20261115-05, o King Dragon do don_asura)
    dead = sum(soul_weight(u, b) for r, b in originals.items() if r.startswith("entities/characters/") and isinstance(b, dict)
               and b.get("monster") is None and b.get("status") != "dead" and (c.load(r, {}) or {}).get("status") == "dead")
    dead += sum(max(0, int((b or {}).get("population") or 0) - int((c.load(r, {}) or {}).get("population") or 0))
                for r, b in originals.items() if r.startswith("world/locations/"))
    actors = {a for e in turn.get("events") or [] if isinstance(e, dict) for a in e.get("actors") or []}
    for rel in dict.fromkeys(o.get("file") for o in ups):
        before, after = originals.get(rel) or {}, c.load(rel, {}) or {}
        cid = after.get("id")
        tree = c.load(GEN, None) or {}
        side = {cid} | (set(_by_id(tree, "named")) if tree.get("head") == cid else set())
        got = int((after.get("stats") or {}).get("souls") or 0) - int((before.get("stats") or {}).get("souls") or 0)
        if got <= 0:  # só a subida pede as mortes; consumir é do Festival
            continue
        bad = not trait_with(u, after, "awakens")[0] or not (actors & side) or got > dead or \
            any(not str(o.get("reason") or "").startswith(("almas:", FEST)) for o in ups if o.get("file") == rel)
        if bad:
            rep.error("SOULS_UNSEEN", f"{rel}: stats.souls +{got} com {dead} de mortes neste turno: só quem tem traço com "
                                      f"mechanics.awakens, por op inc (set na primeira vez) --reason almas:<E…>, num evento com {cid} ou um nomeado dele "
                                      f"em actors, até as fichas que morreram (o peso do rank) e a população que caiu "
                                      f"(rules/combat.json#outside_powers.souls)")


def _revive(c, turn: dict, rep, originals: dict) -> None:
    """A ressurreição no Festival (reason ressurreicao:festival:<E…>): fase opcional, no sono ou no despertar desse Festival,
    só de quem tem a alma guardada pelo portador (soul_kept_by) e com as almas pagas pelo peso dele (FESTIVAL_REVIVE)."""
    u = c.universe
    for rel, b in originals.items():
        after = c.load(rel, {}) if rel.startswith("entities/characters/") else None
        if not isinstance(b, dict) or not isinstance(after, dict) or b.get("status") != "dead" or after.get("status") == "dead":
            continue
        src = next((str(o.get("reason")) for o in turn.get("state_changes") or [] if o.get("file") == rel
                    and str(o.get("reason") or "").startswith("ressurreicao:" + FEST)), None)
        if not src:
            continue
        fest = src[len("ressurreicao:"):]
        bearer = b.get("soul_kept_by")
        brel = f"entities/characters/{bearer}.json"
        asleep = bool(bearer) and any(isinstance(x, dict) and x.get("id") == "dormindo" and x.get("source") == fest
                                      for x in ((originals.get(brel) if brel in originals else c.character(bearer)) or {}).get("conditions") or [])
        paid = -sum(int(o.get("value") or 0) for o in turn.get("state_changes") or [] if o.get("file") == brel and o.get("op") == "inc"
                    and o.get("path") == "stats.souls" and o.get("reason") == f"ressurreicao:{after.get('id')}")
        need = soul_weight(u, b)
        if not asleep or paid < need:
            rep.error("FESTIVAL_REVIVE", f"{rel}: a ressurreição no Festival é de quem tem a alma guardada pelo portador "
                                         f"(soul_kept_by: <o portador>, gravado na morte), no sono dele por {fest}, e com as almas "
                                         f"pagas pelo peso do morto: op inc <o portador> stats.souls -{need} --reason "
                                         f"ressurreicao:{after.get('id')} ({RULE})")
