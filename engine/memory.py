"""Retomada, sessões e cursores de retomada (RETOMAR.md, um por mesa).

O recap é montado do ESTADO, nunca da memória do modelo. Sessão só abre ou
fecha por declaração do jogador (narutorpg 49-3: chat novo ≠ sessão nova).
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from . import calendar as cal_mod
from . import rules as R
from .campaign import Campaign
from .festival import door_line
from .genealogy import tree_line
from .gifts import speaks
from .sm_rules import echoes_due, fame_due, fame_due_label, reward_due_label, rewards_due
from .world import (anomaly_reaction_due, out_of_cast, scene_advance, initiative_due, initiative_move, initiative_pick, npc_wants, review_line, scene_city,
                    quest_deadline, theme_holders, wants_review)
from .errors import EngineError
from .jsonio import write_atomic
from .paths import campaigns_dir, repo_root, resolve_campaign

SUMMARY_SECTIONS = ("## Aconteceu", "## Mudou no mundo", "## Fios abertos", "## Onde parou", "## Próximos ganchos")


def fixed_lines(c: Campaign) -> list[str]:
    """profile.fixed (o que a narração nunca contradiz) de quem está em cena e do patrono: o GM narrou o Rei Sem Mãos
    com gesto de mão, com a aparência na ficha (decisão do autor, 2026-10-19)."""
    patron = (c.meta.get("config") or {}).get("patron")
    ids = list(c.load("scene.json", {}).get("present", [])) + ([patron["id"]] if isinstance(patron, dict) and patron.get("id") else [])
    out = []
    for cid in dict.fromkeys(ids):
        prof = (c.character(cid) or {}).get("profile") or {}
        fixed = [prof["fixed"]] if isinstance(prof.get("fixed"), str) else prof.get("fixed") or []
        if fixed:
            out.append(f"📌 Fixo de {prof.get('name') or cid} ({cid}), a narração nunca contradiz: {' · '.join(fixed)}")
        # a decisão que o mundo entregou ao PC e ele ainda não tomou (achado don_asura T000101: «onde ela fica, o Don decide»)
        open_ = [prof["pc_decides"]] if isinstance(prof.get("pc_decides"), str) else prof.get("pc_decides") or []
        if open_:
            out.append(f"⏳ Em aberto com o PC sobre {prof.get('name') or cid} ({cid}): {' · '.join(open_)} — só ele decide; a "
                       f"narração, os NPCs e o menu não a dão por tomada (quem está em cena reage ao que ainda está solto); "
                       f"quando ele decidir, op remove {cid} profile.pc_decides no mesmo turno")
    # a regra de mesa também, pela cabeça: a linha é índice (recado nº 16 do Designer: o texto inteiro dava 3.068 caracteres no j3)
    def head(r: dict) -> str:
        if r.get("name"):
            return str(r["name"])
        text = str(r.get("text") or (r.get("lei") or {}).get("tema") or "")
        cut = text.find(":", 0, 90)
        return text[:cut] if cut > 0 else text if len(text) <= 90 else text[:90].rsplit(" ", 1)[0] + "…"
    rules = [(r.get("id"), re.sub(r"\s*\([^)]*\)\s*$", "", head(r)))
             for r in c.load("world/table_rules.json", {"rules": []}).get("rules") or [] if isinstance(r, dict)]
    rules = [f"{i} {name}".strip() for i, name in rules]
    if rules:
        out.append(f"📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): {' · '.join(rules)}")
    from .external import brief
    if ext := brief(c):  # a cena externa aberta: o outro agente lê o escopo no turn new
        out.insert(0, ext)
    lang = (c.meta.get("config") or {}).get("language")
    note = (((c.universe.rules("narration").get("language_register") or {}).get(lang) or {}).get("note")) if lang else None
    if note:  # e a língua
        out.append(f"🗣️ {note}")
    return out


def shown_memories(c: Campaign, present: list[str]) -> dict[str, list[dict]]:
    """As lembranças de cada NPC presente, de antes de hoje, sobre os outros presentes, que o bloco 🫂 mostra
    (rules/social.json#npc_in_scene); o apply usa as mesmas para o NPC_MEMORY_IGNORED."""
    from .knowledge import own_items

    n = int((c.universe.rules("social").get("npc_in_scene") or {}).get("memories_shown") or 0)
    today = c.today()
    ledger = [e for rel in c.listdir("events") for e in c.load(rel).get("events", [])] if n else []
    importance = {e.get("id"): int(e.get("importance") or 0) for e in ledger}
    for e in ledger:  # lembrança sem evento (know de conversa, dedução) pesa pelo maior evento do turno em que nasceu
        importance[e.get("turn")] = max(importance.get(e.get("turn"), 0), int(e.get("importance") or 0))
    shown: dict[str, list[dict]] = {}
    for cid in present:
        if (c.character(cid) or {}).get("kind") != "npc":
            continue
        others = set(present) - {cid}  # o de hoje o GM já tem na cena; falta a ele o que o NPC lembra de antes
        mem = [i for i in own_items(c, cid) if others & set(i.get("about") or [])
               and int((i.get("learned") or {}).get("day") or today) < today] if n else []
        # uma pela importância do evento de origem (desempate: presentes no about, a mais nova) e o resto pela recência:
        # a dívida antiga não perde para o cumprimento de ontem (decisão do autor, 2026-10-21; Park 2023)
        def weight(k: int) -> tuple:
            i = mem[k]
            return (importance.get(i.get("event")) or importance.get((i.get("learned") or {}).get("turn")) or 0,
                    len(others & set(i.get("about") or [])), k)
        top = mem[max(range(len(mem)), key=weight)] if mem else None
        rest = [i for i in mem if i is not top]
        shown[cid] = ([top] if top else []) + (rest[-(n - 1):] if n > 1 else [])
    return shown


def npc_head(c: Campaign, cid: str) -> str:
    """O nome com a idade de hoje pelo birth (o texto da aparência envelhece) e, na raça longeva ou em quem passou do tempo
    da raça, a idade que o corpo mostra (profile.apparent_age; recado nº 33)."""
    from .portrait import height_of

    ch = c.character(cid) or {}
    age, seems, tall = c.age_of(ch), (ch.get("profile") or {}).get("apparent_age"), height_of(ch.get("profile") or {})
    return (f"{(ch.get('profile') or {}).get('name') or cid} ({cid}{f', {age} anos' if age is not None else ''}"
            f"{f', aparenta ~{seems}' if seems is not None else ''}{f', {tall}' if tall else ''})")  # a altura: recado nº 39 A


def dress_line(c: Campaign, cid: str) -> str | None:
    """A roupa gravada (profile.outfit), ou o aviso de que falta, para a linha do NPC (recado nº 33)."""
    from .validate import portrait_applies

    ch = c.character(cid) or {}
    outfit = str((ch.get("profile") or {}).get("outfit") or "").strip()
    if ch.get("kind") != "npc" or not (outfit or portrait_applies(c, ch)):
        return None
    return f"      veste: {outfit or 'sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)'}"


def pc_terms(c: Campaign, npc: str) -> str | None:
    """O limite que o jogador disse para o PC com a NPC (relationships edges[to=PC].pc_terms: casual, nao), ou None."""
    pc = c.meta.get("player_character")
    terms = next((e.get("pc_terms") for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges") or [] if e.get("to") == pc), None)
    return terms if terms in ((c.universe.rules("social").get("npc_interest") or {}).get("pc_terms") or {}).get("values", {}) else None


def npc_lines(c: Campaign, present: list[str] | None = None, dress: set[str] | None = None) -> list[str]:
    """Os NPCs da cena no turn new, como o PC já vai: humor, o que quer e o que lembra de quem está ali. Com as mesmas
    regras, a dante lia isso a cada decisão e a klein não (rules/social.json#npc_in_scene; pedido do autor, 2026-10-21).
    '⏳ sem prazo': o NPC quer algo e nenhum agendado pendente o tem (decisão do autor, 2026-10-22: só no bloco, sem aviso,
    porque a dante também não agenda; o prazo de um plano é um schedule --actors <npc>)."""
    present = list(dict.fromkeys(c.load("scene.json", {}).get("present", []) if present is None else present))
    shown = shown_memories(c, present)
    pending = json.dumps([s for s in c.load("agent_state/world.json", {}).get("scheduled") or []
                          if s.get("status", "pending") == "pending"], ensure_ascii=False)
    witnesses: dict[str, list[str]] = {}
    for cid, mem in shown.items():
        for i in mem:
            if i.get("event") and cid not in witnesses.get(i["event"], []):
                witnesses.setdefault(i["event"], []).append(cid)
    together = {ev for ev, who in witnesses.items() if len(who) > 1}  # o mesmo fato numa linha só, com o K de cada um
    clip = lambda b: b[:140] + ("…" if len(b) > 140 else "")  # noqa: E731 — shortcut: o inteiro está no knows
    out, stanced = [], False
    from .world import bond_label, bond_scenes

    patron = (c.meta.get("config") or {}).get("patron")
    gift = patron.get("id") if isinstance(patron, dict) and patron.get("gift") else None  # fora da revisão (social.json#bond_review)
    bonds = bond_scenes(c, set(shown) - {gift}) if c.meta.get("player_character") in present else {}
    review_at = int((c.universe.rules("social").get("bond_review") or {}).get("scenes") or 0)
    for cid, mem in shown.items():
        ch = c.character(cid) or {}
        st = c.load(f"agent_state/{cid}.json", {})
        wants, step = npc_wants(st)
        line = (f"   {npc_head(c, cid)}{treatment(ch.get('profile') or {})} · {st.get('mood') or 'humor não gravado'} · quer: "
                f"{'; '.join(wants) or 'nada gravado'}" + (f" · plano: {step}" if step else "")
                + (" · ⏳ sem prazo" if (wants or step) and f'"{cid}"' not in pending else ""))
        review = wants_review(c, cid, st, c.today())
        if review:  # a decisão dele recusa sem --checked (NPC_WANTS_UNCHECKED): a conferência vem antes de usar
            line += f"\n      🔎 confira com a história (knows) antes de decidir, e --checked: {review_line(review, c.today())}"
        worn = dress_line(c, cid) if cid in (dress or ()) else None  # a roupa chega na entrada e na troca de local (recado nº 33)
        if worn:
            line += f"\n{worn}"
        prof, pc = ch.get("profile") or {}, c.meta.get("player_character")
        if pc in present:  # o que ela sente e pensa do PC (recado nº 35 do Designer; rules/social.json#npc_interest)
            from .dice import read_log
            from .oracle import obsessed

            seen = {"quer": "quer o PC", "segura": "quer o PC, e algo a segura", "nota": "nota o PC"}.get(prof.get("pc_interest"))
            seen = f"{seen}, obcecada" if obsessed(c, cid) else seen  # rules/social.json#npc_interest.obsession
            draw = next((r.get("draw") for r in reversed(list(read_log(c.root).values()))
                         if r.get("kind") == "interest" and r.get("npc") == cid), None) if prof.get("pc_interest") in ("quer", "segura") else None
            seen = f"{seen}, pelo traço: {draw}" if draw and seen and "obcecada" not in seen else seen  # #npc_interest.draws (leva 246)
            stance = prof.get("stance") if isinstance(prof.get("stance"), dict) else {}
            traj = st.get("trajectory") if isinstance(st.get("trajectory"), dict) else {}
            bits = ([seen] if seen else []) + [f"{w} {stance[k]}" for k, w in (("admira", "admira"), ("nao_suporta", "não suporta"),
                                                                              ("teme", "teme")) if stance.get(k)]
            bits += [f"{k} {traj[k]}" for k in ("procura", "evita", "oferece") if str(traj.get(k) or "").strip()]
            att = next((e.get("attitude") for e in (c.load(f"relationships/{cid}.json", {}) or {}).get("edges") or []
                        if e.get("to") == pc and e.get("attitude")), None)
            if att:  # o que ela acha dele, revisto no contato (rules/social.json#attitude_review)
                bits.insert(0, f"atitude {att}")
            b = bonds.get(cid)
            if b:  # o nível e a idade da revisão (rules/social.json#bond_review; achado dante T000225: o 🫂 só dava os laços entre eles)
                due = review_at and b["scenes"] >= review_at
                bits.insert(0, f"vínculo {bond_label(c, b['bond'])} · revisto {b['since'] or 'nunca'} · {b['scenes']} cena(s) desde"
                               + (" · revise neste turno (history change 0 = fica, ±1 com o inc; BOND_STALE)" if due else ""))
            temper = temperament_bit(c, cid, ch, b["bond"] if b else None)  # a guarda no estado de agora (recado nº 38 D6)
            if temper:
                bits.append(temper)
            if bits:
                line += "\n      com o PC: " + " · ".join(bits)
                stanced = stanced or bool(stance)
            if close := intimate_bit(c, cid, prof):
                line += f"\n      no íntimo: {close}"
            terms = pc_terms(c, cid)  # o limite que o jogador disse (rules/social.json#npc_interest.pc_terms; leva 269)
            if prof.get("pc_interest") in ("quer", "segura") and terms != "nao":  # rules/social.json#npc_interest (leva 133)
                from .oracle import grammatical_gender

                # linha própria e no imperativo: dentro do «com o PC» virava descrição que o Mestre não aplicava (leva 136)
                lead = ("age primeiro, sem esperar o PC pedir nem convidar (sem guarda)" if prof.get("pc_interest") == "quer"
                        and prof.get("guard") in (None, "nenhuma") else "na medida da guarda")
                shows = f"aparece nesta cena, explícito (gesto, olhar, palavra, corpo); {lead}"
                if terms:  # o limite do jogador troca o 'aparece e age' (rules/social.json#npc_interest.pc_terms)
                    shows = f"segue no limite que o jogador disse ({terms}): {c.universe.rules('social')['npc_interest']['pc_terms']['values'][terms]}"
                line += (f"\n      💗 o desejo {'dele' if grammatical_gender(prof) == 'm' else 'dela'} {shows}; "
                         f"o pretexto e o medo saem do que existe (o lugar, a ficha, o que "
                         f"{'ele' if grammatical_gender(prof) == 'm' else 'ela'} sabe), sem fato novo; "  # achado DON-20261117-02: a porta que não tranca
                         f"a decisão que ele move leva --motive desejo")
        if (ch.get("profile") or {}).get("voice"):  # a fala sai na voz da ficha, não na do narrador (leva 45)
            line += f"\n      voz: {ch['profile']['voice']}"
        if ch.get("shadow") and (how := speaks(c, ch)):  # quem fala e quem só sente (rules/system.json#shadows.speech)
            line += f"\n      🌑 {how}"
        own = [i for i in mem if i.get("event") not in together]
        if own:
            line += "\n      lembra: " + " · ".join(f"{i.get('id')} {clip(i.get('belief') or '')}" for i in own)
        out.append(line)
    for ev in together:
        items = [(cid, i) for cid in witnesses[ev] for i in shown[cid] if i.get("event") == ev]
        out.append(f"   lembram juntos: {clip(items[0][1].get('belief') or '')} — "
                   + " · ".join(f"{cid} {i.get('id')}" for cid, i in items))  # o id é o que vai no --uses de cada um
    name = lambda x: ((c.character(x) or {}).get("profile") or {}).get("name") or x  # noqa: E731
    for a in shown:  # o laço gravado entre quem está na cena: eles se cobram e conversam, não só com o PC (decisão do autor, 2026-10-22)
        for e in (c.load(f"relationships/{a}.json", {}) or {}).get("edges", []) or []:
            if e.get("to") in shown and e["to"] != a:
                out.append(f"   entre eles: {name(a)} → {name(e['to'])} ({e.get('attitude') or 'atitude não gravada'}, "
                           f"{e.get('bond', '?')})" + (f": quer {clip(e['wants'])}" if e.get("wants") else ""))
    if out:
        out.insert(0, "🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo "
                      + ("em --agent-state; a decisão movida por uma linha da stance leva --stance <chave>; agents/npc.md):"
                         if stanced else "em --agent-state; agents/npc.md):"))
    return out


def treatment(p: dict) -> str:
    """Sexo que não é m nem f, com o gênero gramatical da prosa (achado dante_silbern T000138/T000146: Pernida, andrógino
    e sem sexo, saiu no feminino; o 🫂 não dizia o sexo, e o GM de conversa resumida chutou pelo nome). m e f: nada."""
    sex = p.get("sex")
    if not sex or sex in ("m", "f"):
        return ""
    g = {"m": "masculino", "f": "feminino"}.get(p.get("grammatical_gender"))
    return (f" · {sex}, tratar no {g} gramatical" if g else
            f" · {sex}, sem gênero gramatical gravado: pergunte ao jogador e grave profile.grammatical_gender (m|f)")


def place_lines(c: Campaign, cap: int = 8) -> list[str]:
    """Quem vive ou trabalha no lugar da cena e não está nela, com o que quer (decisão do autor, 2026-10-22: o Jardim Âmbar
    tinha 7 fichas e 2 com vontade própria, e a casa saía como fila de cortesãs). Sem vontade gravada: 'sem vida própria'."""
    scene = c.load("scene.json", {})
    loc, present = scene.get("location"), set(scene.get("present") or [])
    out = []
    for cid, ch in sorted(c.characters().items()):
        if ch.get("kind") != "npc" or ch.get("location") != loc or cid in present or ch.get("status") == "dead":
            continue
        wants, step = npc_wants(c.load(f"agent_state/{cid}.json", {}))
        want = "; ".join(wants) or step
        out.append(f"   {(ch.get('profile') or {}).get('name') or cid} ({cid}) · "
                   + (f"quer: {want}" if want else "sem vida própria: grave o que quer (agent_state) antes de pôr em cena"))
    if out:
        more = f" (+{len(out) - cap})" if len(out) > cap else ""
        out = [f"🏠 Também aqui, fora da cena ({(c.location(loc) or {}).get('name') or loc}){more}: gente com vida própria, "
               f"não fila; quem entra traz o que quer"] + out[:cap]
    return out


CAPITAL = re.compile(r"[A-ZÀ-Ý][a-zà-ÿ]{2,}")


def cited_lines(c: Campaign, text: str, cap: int = 3) -> list[str]:
    """Quem o jogador cita (na fala ou na opção do menu que ele escolheu pelo número) e não está na cena: onde está, o que
    quer e o que lembra do PC (decisão do autor, 2026-10-27; World Info do SillyTavern). Medido: a fala
    cita alguém fora da cena em 50 de 171 turnos de jogo da klein e 25 de 151 da dante. Nome com maiúscula; o que serve a
    dois (sobrenome da casa) fica de fora, e quem está no lugar da cena já vem no 🏠. shortcut: só NPC por nome e apelido; lugar e facção quando fizer falta."""
    from .knowledge import own_items

    scene = c.load("scene.json", {})
    opts = (scene.get("pending_menu") or {}).get("options") or []
    m = re.match(r"\s*(?:op[çc][ãa]o\s*)?(\d)\b", text or "", re.I)
    if m and 0 < int(m.group(1)) <= len(opts):
        text = f"{text} {opts[int(m.group(1)) - 1]}"
    owners: dict[str, set[str]] = {}
    for cid, ch in c.characters().items():
        p = ch.get("profile") or {}
        for w in CAPITAL.findall(" ".join([str(p.get("name") or ""), *map(str, p.get("aliases") or [])])):
            owners.setdefault(w, set()).add(cid)
    patron = (c.meta.get("config") or {}).get("patron")
    skip = set(scene.get("present") or []) | {patron.get("id") if isinstance(patron, dict) else None}
    cited = [x for w in CAPITAL.findall(text or "") if len(owners.get(w, ())) == 1 for x in owners[w]]
    cited = [x for x in dict.fromkeys(cited) if x not in skip and (c.character(x) or {}).get("kind") == "npc"
             and (c.character(x) or {}).get("location") != scene.get("location")]  # quem está no lugar já vem no 🏠
    pc, out = c.meta.get("player_character"), []
    for cid in cited[:cap]:
        ch = c.character(cid) or {}
        wants, step = npc_wants(c.load(f"agent_state/{cid}.json", {}))
        loc = (c.location(ch.get("location") or "") or {}).get("name") or ch.get("location") or "lugar não gravado"
        line = (f"   {(ch.get('profile') or {}).get('name') or cid} ({cid}){treatment(ch.get('profile') or {})} · "
                f"{'morto · ' if ch.get('status') == 'dead' else ''}"
                f"em {loc} · quer: {'; '.join(wants) or step or 'nada gravado'}")
        mem = [i for i in own_items(c, cid) if pc in (i.get("about") or [])]
        if mem:
            b = str(mem[-1].get("belief") or "")
            line += f"\n      lembra do PC: {mem[-1].get('id')} {b[:140] + ('…' if len(b) > 140 else '')}"
        out.append(line)
    if out:
        more = f" (+{len(cited) - cap})" if len(cited) > cap else ""
        out.insert(0, f"📇 Citados pelo jogador, fora da cena{more} (onde estão, o que querem e lembram do PC; o resto no knows <id>):")
    return out


def session_long_line(c: Campaign, every: int = 0) -> str | None:
    """Sessão aberta há mais de config.session_long_turns turnos de jogo (decisão do autor, 2026-10-31
    dante S0005: 194 turnos, resumo parado no T105 e a revisão de vínculo, fama e ganchos nunca rodou; klein, no máximo 42).
    Com every, só no 1º turno acima do teto e a cada every depois (o turn new; o recap mostra sempre)."""
    session = c.meta["session"]
    limit = int((c.meta.get("config") or {}).get("session_long_turns", 50))
    if not session.get("open") or not limit:
        return None
    n = sum(1 for t in (c.load(rel) for rel in c.listdir("turns")) if t.get("session") == session["current"]
            and t.get("status") == "applied" and not str((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")))
    if n <= limit or every and (n - limit - 1) % every:
        return None
    # o recap lê só 6 memórias abertas e o começo do último resumo, nunca a crônica (recado nº 3 do Designer; dante: a M0006,
    # importância 9 com prazo no dia 2, aberta em todo recap até o dia 56)
    return (f"⏳ sessão {session['current']} aberta há {n} turnos de jogo (teto {limit}, config.session_long_turns): session "
            f"review, feche as memórias vencidas (memory.resolve_persistent) e proponha /salvar ao jogador no OOC; fechar "
            f"é decisão dele")


def turns_after_cursor(c: Campaign) -> list[tuple[str, dict]]:
    """Os turnos aplicados depois do cursor da mesa (o /salvar e o /fechar o regravam); sem cursor, todos."""
    path = c.root / CURSOR
    fields = dict(m.groups() for m in map(_CURSOR_FIELD.match, path.read_text(encoding="utf-8").splitlines()) if m) \
        if path.exists() else {}
    try:
        since = datetime.strptime(fields.get("Escrito em", "").strip(), "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc)
    except ValueError:  # sem cursor: conta desde o primeiro turno
        since = None
    return [(rel, t) for rel, t in ((rel, c.load(rel)) for rel in c.listdir("turns")) if t.get("status") == "applied"
            and (since is None or bool(t.get("applied_at"))  # aplicado à mão, sem hora: não se sabe se veio depois
                 and datetime.fromisoformat(t["applied_at"]).replace(second=0, microsecond=0) > since)]


def world_review_gate(c: Campaign) -> str | None:
    """O aviso do pente fino (autor, 17/11; aviso e não trava desde 21/11, pelo uso que a revisão obrigatória gastava): na
    retomada (nenhum turno de jogo depois do cursor) e na virada de dia (hoje passou do último world.revisao), com algo em
    world_due, o turn new de jogo mostra a linha 🔎. Nunca no combate ativo nem com a cena íntima aberta. Devolve a linha, ou None."""
    from .world import intimate_due

    if (c.load("world/encounter.json", {}) or {}).get("active") or intimate_due(c, now=("?", None)):
        return None
    due = world_due(c)
    if not due:
        return None
    game = lambda t: not str((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world."))  # noqa: E731
    played = [t for _, t in turns_after_cursor(c) if game(t)]
    reviews = [int((t.get("clock_after") or {}).get("absolute_day") or 0) for t in (c.load(rel) for rel in c.listdir("turns"))
               if t.get("status") == "applied" and (t.get("intent") or {}).get("type") == "world.revisao"]
    if played and reviews and c.today() <= max(reviews):
        return None
    why = "retomada" if not played else "virada de dia"
    lines = "; ".join(f"{d['who']}: {', '.join(d['why'])}" for d in due[:12]) + (f"; +{len(due) - 12}" if len(due) > 12 else "")
    return (f"Pente fino do mundo ({why}, {len(due)} pendente(s); aviso, não trava): revise quando o mundo pesar na cena, "
            f"{REVIEW_HOW}. A lista inteira: python3 -m engine session review <c>. {lines}")


def checkpoint_line(c: Campaign) -> str | None:
    """Turnos de jogo aplicados depois do cursor da mesa, acima de config.checkpoint_turns (recado nº 11 do Designer,
    dante T000046: 23 e 20 turnos por chat sem cursor nem commit; o ⏳ da sessão não vê, porque a sessão atravessa chats).
    Teto 12 sem os meta (decisão do autor, 2026-11-02): dispara na dante no T000019 e no T000044, antes da reclamação.
    E pelo peso (recado nº 22): os KB dos turnos aplicados depois do cursor, com os meta, acima de config.checkpoint_kb
    (padrão 120). Medido em 2026-11-05: 12 turnos seguidos pesam 124–142 KB na mediana das três mesas; a dante de T000113 a
    T000127 teve 232 KB e o ⏳ não disparou (12 de jogo, teto 12); com 120 KB, dispara no T000120. Repete a cada turno
    acima de um dos tetos; o /salvar regrava o cursor e zera a conta."""
    cfg = c.meta.get("config") or {}
    limit, kb_limit = int(cfg.get("checkpoint_turns", 12)), int(cfg.get("checkpoint_kb", 120))
    after = turns_after_cursor(c)
    kind = lambda t: str((t.get("intent") or {}).get("type") or "")  # noqa: E731
    lead = next((i for i, (_, t) in enumerate(after) if not kind(t).startswith(("meta.", "creation."))), len(after))
    if any(kind(t).startswith("creation.") for _, t in after[:lead]):  # a sessão zero não é peso do chat de jogo (don_asura T000007)
        after = after[lead:]
    n = sum(1 for _, t in after if not kind(t).startswith(("meta.", "creation.")))
    kb = round(sum(c.path(rel).stat().st_size for rel, _ in after if c.path(rel).exists()) / 1024)
    over = [f"{n} turnos de jogo (teto {limit}, config.checkpoint_turns)"] if limit and n > limit else []
    over += [f"{kb} KB de turno (teto {kb_limit}, config.checkpoint_kb)"] if kb_limit and kb > kb_limit else []
    if not over:
        return None
    return (f"⏳ checkpoint: {' e '.join(over)} desde o último cursor da mesa: no próximo menu fora de luta, /salvar sem "
            f"fechar a sessão e uma linha OOC sugerindo chat novo")


def content_tone(c: Campaign, ws: dict, near: str | None) -> dict:
    """A linha 🔞 do recap: por tema do config, a dose, as cenas narradas sem ele e quem o carrega na cidade da cena. Recado
    nº 13 do Designer: a regra positiva do tom morava só no content.md, que o Mestre não abria, e o buraco só aparecia no 🌑."""
    cw = c.universe.rules("narration").get("clean_world") or {}
    out = []
    doses = (((c.meta.get("config") or {}).get("content") or {}).get("themes")) or {}
    for th, spec in (cw.get("themes") or {}).items():  # o tema fora do config vale 'present' (recado nº 37 C4)
        dose = doses.get(th, "present")
        if spec:
            held = [label.split(" «")[0] for here, label in theme_holders(c, re.compile(spec["pattern"], re.I), near) if here] \
                if spec.get("pattern") else None  # o ecchi não tem portador: zera pela flag
            out.append({"label": spec["label"], "dose": dose, "scenes_without": int((ws.get("turns_since_theme") or {}).get(th, 0)),
                        "carriers": None if held is None else held[:2]})
    from .oracle import pc_desire

    desire = pc_desire(c)  # o desejo do PC, uma vez por retomada (recado nº 18 do Designer; rules/social.json#pc_desire)
    pc = ((c.character(c.meta.get("player_character") or "") or {}).get("profile") or {}).get("name")
    return {"city": (c.location(scene_city(c, near) or "") or {}).get("name") or "a região da cena", "themes": out,
            "desire": f"desejo de {pc}: {', '.join(desire.get('attracted_to') or [])}; gosto: {desire.get('taste')}{never_words(desire)}"
            if desire else None}


def never_words(desire: dict) -> str:
    """O rótulo do gosto, marcado onde o Mestre lê o gosto: no recap e no 💗 (recado nº 37 D3; nº 38 A: volta, sem repetir)."""
    words = desire.get("taste_words") or []
    return (f" (o rótulo {', '.join(f'«{w}»' for w in words)}: só ao lado da forma, uma vez por pessoa no trecho; a forma "
            f"e o que só ela tem)") if words else ""


def intimate_bit(c: Campaign, cid: str, prof: dict) -> str | None:
    """De quem já teve cena íntima com o PC: como é no íntimo e as últimas descobertas com ele, da aresta
    (rules/social.json#intimate_review; don_asura T000077: a descoberta da Beatriz não chegava à cena seguinte)."""
    from .oracle import intimate_history

    pc, show = c.meta.get("player_character"), int((c.universe.rules("social").get("intimate_review") or {}).get("show") or 0)
    edge = next((e for e in (c.load(f"relationships/{cid}.json", {}) or {}).get("edges") or [] if e.get("to") == pc), {})
    found = [e for e in edge.get("intimate") or [] if isinstance(e, dict) and str(e.get("line") or "").strip()][-show:] if show else []
    if not found and not (str(prof.get("intimate") or "").strip() and intimate_history(c, cid)):
        return None
    head = str(prof.get("intimate") or "").strip() or "profile.intimate não escrito"
    return head + "".join(f" · com o PC ({e.get('turn')}): {e['line']}" for e in found)


def temperament_bit(c: Campaign, cid: str, ch: dict, bond) -> str | None:
    """O temperamento e a guarda no estado de agora, pelo vínculo com o PC (rules/social.json#npc_temperament.opens), ou o
    pedido de gravá-los pela história na NPC que já teve cena íntima e nunca rolou (recado nº 38 D)."""
    from .oracle import fetish_shown, grammatical_gender, intimate_history, temper_label, temper_list, temperament_applies, temperament_form

    rule, prof = c.universe.rules("social").get("npc_temperament") or {}, ch.get("profile") or {}
    temper, guard = prof.get("temperament"), prof.get("guard")
    temps = temper_list(temper)
    if not rule or not temperament_applies(c, ch):
        return None
    if not temper:
        return ("temperamento e guarda: grave pelo que a mesa já mostrou, sem dado (set profile.temperament e profile.guard; "
                "rules/social.json#npc_temperament)") if intimate_history(c, cid) else None
    kind = prof.get("fetish_kind")
    kinds = "; ".join(filter(None, ((rule.get("fetishes") or {}).get(k) for k in (kind if isinstance(kind, list) else [kind] if kind else []))))
    fetish = ": ".join(x for x in (kinds, prof.get("fetish")) if x)
    out = f"temperamento {temper_label(c, prof, temper)}" + (f" ({fetish})" if "fetiche" in temps and fetish else "")
    if prof.get("desire_only_pc"):  # rules/social.json#npc_temperament.only_pc (leva 136)
        pcp = (c.character(c.meta.get("player_character")) or {}).get("profile") or {}
        out += f" · só com {'ela' if grammatical_gender(pcp) == 'f' else 'ele'}, o PC: com os outros, a postura de sempre"
    if "fetiche" in temps and not kind and fetish_shown(c, cid):  # não rola: o tipo vem do que a mesa já mostrou
        out += f" · grave profile.fetish_kind pelo que a mesa mostrou ({', '.join(rule.get('fetishes') or {})})"
    if guard and guard != "nenhuma":
        level = bond if isinstance(bond, int) else 0
        state = [o for o in rule.get("opens") or [] if level >= int(o["min"])][-1:]
        word = ((state[0].get("state_m") if grammatical_gender(prof) == "m" else None) or state[0]["state"]) if state else ""
        pc = (c.character(c.meta.get("player_character")) or {}).get("profile") or {}
        them = "com ela" if grammatical_gender(pc) == "f" else "com ele"  # o PC (o rótulo no gênero da ficha: decisão de 2026-11-09)
        out += f" · guarda {temperament_form(c, prof, guard)}" + (f": {word} {them}, vínculo {level} ({state[0]['meaning']})" if state else "")
        out += f"; {prof['guard_line']}" if str(prof.get("guard_line") or "").strip() else ""
    line = str(prof.get("desire_line") or "").strip()  # o dela, senão o shows de cada temperamento (leva 133; leva 242)
    shows = "; ".join(filter(None, ((rule.get("shows") or {}).get(t) for t in temps)))
    out += f" — {line}" if line else (f" — em cena: {shows} (grave profile.desire_line: como aparece "
                                      f"{'nele' if grammatical_gender(prof) == 'm' else 'nela'})" if shows else "")
    return out


SUPERSEDE_WORDS = 5  # medido (leva 193): don_asura 4 avisos, todos memórias velhas de verdade; dante_silbern 0


def superseded(items: list, mem: dict) -> dict | None:
    """A memória resolvida mais nova que fala do mesmo que a aberta (5+ palavras de 5+ letras em comum; achado
    DON-20261118-06: a M0020 dizia o livro no cofre, a M0021 resolvida já o punha na gaveta do rei, e o menu ofereceu o cofre)."""
    from .apply_base import _words

    later = items[next((n for n, x in enumerate(items) if x.get("id") == mem.get("id")), len(items)) + 1:]
    w = _words(str(mem.get("text") or ""))
    hits = [b for b in later if b.get("status") == "resolved" and len(w & _words(str(b.get("text") or ""))) >= SUPERSEDE_WORDS]
    return hits[-1] if hits else None


def recap(c: Campaign) -> dict:
    meta = c.meta
    u = c.universe
    cal = u.calendar()
    clock = c.clock
    pc_id = meta["player_character"]
    pc = c.character(pc_id) or {}
    scene = c.load("scene.json", {})
    items = c.load("memory/persistent.json", {"items": []}).get("items", [])
    persistent = sorted((i for i in items if i.get("status") == "open"), key=lambda i: -int(i.get("importance", 0)))
    threads = [t for t in c.load("threads.json", {"threads": []}).get("threads", []) if t.get("status") == "active"]
    quests = [q for q in c.quests().values() if q.get("status") in ("open", "accepted")]
    pending_turns = [rel for rel in c.listdir("turns") if c.load(rel).get("status") == "proposed"]
    due_pairs, waiting = initiative_pick(c, initiative_due(c, c.today(), int(c.clock.get("minute", 0))))  # o mesmo teto do tick
    due = [npc for npc, _ in due_pairs]
    session = meta["session"]
    last_summary = None
    for rel in sorted(c.root.joinpath("memory/sessions").glob("S*.md"), reverse=True) if c.root.joinpath("memory/sessions").exists() else []:
        last_summary = {"file": rel.relative_to(c.root).as_posix(), "text": rel.read_text(encoding="utf-8")[:1500]}
        break
    ws = c.load("agent_state/world.json", {})
    # rotação de elenco (SM §38): NPC de vínculo ausente há muitos turnos
    rot = u.rules("social").get("cast_rotation", {})
    absent = []
    for rel in c.listdir("relationships"):
        data = c.load(rel)
        src = data.get("from")
        edge = next((e for e in data.get("edges", []) if e.get("to") == pc_id), None)
        if not edge or src == pc_id or int(edge.get("bond", 0)) < int(rot.get("bond_at_least", 2)):
            continue
        st = c.load(f"agent_state/{src}.json", {})
        if (c.character(src) or {}).get("location") and st.get("intentions"):
            continue  # a razão da ausência já está no estado (rules/social.json#cast_rotation, recado nº 26)
        last = st.get("last_appearance_turn")
        seen = int((c.load(f"turns/{last}.json", {}).get("clock_after") or {}).get("absolute_day", -1)) if last else -1
        gap = c.today() - seen if seen >= 0 else None
        if gap is None or gap > int(rot.get("absent_days", 3)):
            absent.append({"npc": src, "days": gap})
    cfg = meta.get("config") or {}
    patron = cfg.get("patron") if isinstance(cfg.get("patron"), dict) else None
    dna = c.load_text("memory/narration_dna.md", "")
    from .paths import agents_dir

    prof_path = agents_dir() / "author_profile.json"  # o jeito do autor em toda mesa (leva 137)
    prof = json.loads(prof_path.read_text(encoding="utf-8")) if prof_path.exists() else {}
    profile = prof.get("directives") or []
    return {
        "author_about": prof.get("about") or [],  # o "sobre mim" do autor, como ele escreveu (2026-11-23)
        "author_profile": [f"{d['do']}" + (f" (de: {d['from']})" if d.get("from") else "") for d in profile],
        "campaign": {"id": meta["id"], "title": meta.get("title"), "universe": meta["universe"], "preset": meta.get("preset"),
                     "revision": meta["revision"], "session": session, "last_turn": (meta.get("current") or {}).get("turn")},
        "session_long": session_long_line(c),
        "world_due": len(world_due(c)),
        "date": cal_mod.label(cal, clock),
        "pc_ruler": R.scale_ruler(u, pc) if pc.get("stats") else [],
        "patron_ruler": R.patron_ruler(u, patron),
        "gift_ruler": R.gift_ruler(u, patron, pc),
        "festival_door": door_line(u, pc),
        "soul_ruler": R.soul_ruler(u, cfg.get("background")),
        "fixed": fixed_lines(c),
        "genealogy": tree_line(c),
        "scheduled_due": [s for s in ws.get("scheduled", []) if s.get("status") == "due"],
        "pc": {"id": pc_id, "name": pc.get("profile", {}).get("name"), "hp": pc.get("stats", {}).get("hp"),
               "mana": pc.get("stats", {}).get("mana"), "money_copper": pc.get("money", {}).get("copper"), "money_label": u.money_label,
               "location": pc.get("location"), "conditions": pc.get("conditions", []), "injuries": pc.get("injuries", []),
               "speed": R.speed(u, pc) if pc.get("stats") else None},
        "scene": scene,
        "open_memory": [dict(m, superseded=superseded(items, m)) for m in persistent[:6]],
        "threads": threads,
        "quests": quests,
        "quest_deadlines": {q.get("id"): why for q in quests if (why := quest_deadline(q, c.today()))},
        "npc_initiative_due": due,
        "npc_initiative_in_scene": [npc for npc, in_scene in due_pairs if in_scene],
        "npc_initiative_waiting": waiting,
        "npc_initiative_moves": {npc: initiative_move(c, npc)[1] if not in_scene else "em cena" + scene_advance(c, npc)
                                 for npc, in_scene in due_pairs},
        "turns_since_npc_initiative": ws.get("turns_since_npc_initiative", 0),
        "npc_initiative_every_turns": meta["config"].get("npc_initiative_every_turns", 3),
        "pending_turns": pending_turns,
        "last_session_summary": last_summary,
        "absent_bond_npcs": absent,
        "out_of_cast": out_of_cast(c),
        "cast_drop_days": rot.get("drop_after_days"),  # rules/social.json#cast_rotation.drop_after_days (Demiurgus T-023)
        "patron": patron,
        "config": cfg,
        "pace_rule": isinstance((u.rules("narration").get("pace") or {}).get(str(cfg.get("pace") or "")), dict),
        "content_tone": content_tone(c, ws, scene.get("location")),
        "narration_dna_filled": "## Trechos-exemplo reais\n(" not in dna and bool(dna.strip()),
        "narration_dna": dna.strip(),
        "anomaly_reaction": anomaly_reaction_due(c),
        "echoes_due": echoes_due(c),
        "rewards_due": [dict(d, label=reward_due_label(c, d)) for d in rewards_due(c)],
        "fame_due": [dict(d, label=fame_due_label(d)) for d in fame_due(c)],
    }


def recap_text(data: dict) -> str:
    cp = data["campaign"]
    pc = data["pc"]
    sc = data["scene"] or {}
    lines = [
        f"📜 {cp['title']} ({cp['id']}) · {cp['universe']} · revisão {cp['revision']} · sessão {cp['session']['current']}"
        f"{' (aberta)' if cp['session'].get('open') else ' (fechada)'}",
        f"📆 {data['date']}",
        f"🧍 {pc['name']} ({pc['id']}) · PV {pc['hp']['current']}/{pc['hp']['max']} · mana {pc['mana']['current']}/{pc['mana']['max']}"
        f" · {pc['money_copper']} {pc.get('money_label', 'cobres')} · em {pc['location']}" if pc.get("hp") and pc.get("mana") else f"🧍 {pc['id']}",
        f"📍 Cena: {sc.get('location')} · {sc.get('time_label') or ''} · presentes: {', '.join(sc.get('present', []))}",
        f"   {sc.get('situation') or ''}",
    ]
    if data.get("pc_ruler"):
        lines.append("📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo — SM §6, §35):")
        lines += [f"   {r}" for r in data["pc_ruler"]]
    if data.get("patron_ruler"):
        lines.append(f"🌌 Régua do {data['patron_ruler']}")
    if data.get("gift_ruler"):
        lines.append(f"🧠 Dádiva viva: {data['gift_ruler']}")
    if data.get("soul_ruler"):
        lines.append(f"🎭 {data['soul_ruler']}")
    if data.get("festival_door"):
        lines.append(data["festival_door"])
    lines += data.get("fixed") or []
    if data.get("genealogy"):
        lines.append(data["genealogy"])
    if sc.get("last_image"):
        lines.append(f"🎞️ Última imagem: {sc['last_image']}")
    menu = sc.get("pending_menu")
    if menu:
        # o número no disco antes de narrar: depois do resumo do chat, o GM renarrou o turno aplicado
        lines.append(f"⚠️ MENU EM ABERTO do {menu.get('served_turn') or '?'} · último turno aplicado {cp.get('last_turn') or '?'} "
                     f"(servir igual, sem re-narrar; a escolha do jogador abre o turn new seguinte):")
        for i, opt in enumerate(menu.get("options", []), 1):
            lines.append(f"   {i}. {opt}")
        from .narration import free_line

        lines.append(f"   {free_line(len(menu.get('options') or []), menu.get('free'))}")
    if sc.get("pending_question"):
        lines.append(f"❓ Pergunta pendente ao jogador: {sc['pending_question']}")
    if data["open_memory"]:
        lines.append("🤝 Pendências (memória persistente):")
        for m in data["open_memory"]:
            lines.append(f"   [{m['importance']}] {m['kind']}: {m['text']} ({m['id']})")
            lines += [f"      ↳ {n.get('note')} ({n.get('turn')})" for n in m.get("notes") or []]
            if m.get("superseded"):
                b = m["superseded"]
                lines.append(f"      ↳ ⚠️ mais nova e resolvida, do mesmo assunto: {b['id']} ({b.get('resolved_turn')}): "
                             f"{str(b.get('text') or '')[:200]} — o que a {m['id']} diz ainda vale? resolva ou amende")
    if data["threads"]:
        lines.append("🧵 Fios vivos:")
        for t in data["threads"]:
            clk = t.get("clock") or {}
            lines.append(f"   {t['title']} [{t['nature']}] {clk.get('filled', '?')}/{clk.get('segments', '?')} — {t.get('hook', '')}")
            who = t.get("against_pc")
            if who:  # rules/narration.json#menu_edge: com quem, a cena com ele pede o --edge
                lines.append(f"      ⚔️ contra o PC: {', '.join(who)}" if isinstance(who, list) else
                             "      ⚔️ contra o PC, ainda sem quem: quando o estado souber, op set no against_pc com a lista")
            m = t.get("mystery")
            if m:  # o quadro do mistério (checks.json#mystery); /fios mostra ao jogador tudo menos a verdade
                lines.append(f"      ❓ {m.get('question', '')}")
                revs = m.get("revelations") or []
                lines += [f"      ✔ {r.get('id')} {r.get('text', '')} ({r['found']})" for r in revs if r.get("found")]
                lines += [f"      → Q{i} {q.get('q', '')} — {q.get('link', '')}" for i, q in enumerate(m.get("open") or [], 1)]
                pend = [r.get("id") for r in revs if not r.get("found")]
                if pend:
                    lines.append(f"      ⋯ por achar: {', '.join(map(str, pend))} (só o GM vê o texto e os caminhos)")
                lines.append(f"      🔒 verdade (só o GM, nunca na narração): {(m.get('truth') or {}).get('statement', '—')}")
    for s in data.get("scheduled_due") or []:  # vencido onde o PC está, à espera da cena (decisão do autor, 2026-10-19)
        if s.get("consequence_of"):
            lines.append(f"⏳ Consequência devida: {s.get('description')} ({s.get('id')}) — o evento ou a decisão que a concretiza "
                         f"leva --fulfills {s.get('id')}")
        else:
            lines.append(f"📅 Vencido, à espera da cena: {s.get('description')} ({s.get('id')}) — quem a joga leva --fulfills {s.get('id')}")
    if data["quests"]:
        late = data.get("quest_deadlines", {})
        lines.append("📋 Quests: " + "; ".join(
            f"{q['title']} ({q['status']})" + (f" — prazo vencido: {late[q.get('id')]}" if q.get("id") in late else "")
            for q in data["quests"]))
    if data["npc_initiative_due"]:
        lines.append("🎬 Iniciativa vencida: " + ", ".join(
            n + (" (em cena)" if n in data["npc_initiative_in_scene"] else "") for n in data["npc_initiative_due"]))
        lines += [f"   {n} — lance: {move}" for n, move in data.get("npc_initiative_moves", {}).items()]
        if data.get("npc_initiative_waiting"):
            lines.append(f"   +{data['npc_initiative_waiting']} fora de cena esperam o próximo tick (rules/social.json#npc_initiative.offstage_per_tick)")
    if data["turns_since_npc_initiative"] >= data["npc_initiative_every_turns"]:
        lines.append(f"🎬 Mundo vivo: {data['turns_since_npc_initiative']} turnos sem iniciativa de NPC (limite {data['npc_initiative_every_turns']})")
    if data["pending_turns"]:
        lines.append("⚠️ Turnos propostos não aplicados: " + ", ".join(data["pending_turns"]))
    if data.get("session_long"):
        lines.append(data["session_long"])
    if data.get("world_due"):  # na retomada, com tempo; o /sair não espera a revisão (DA-20261117-04)
        lines.append(f"🔎 Pente fino: {data['world_due']} pendente(s) no mundo; python3 -m engine session review <c> lista. Aviso, "
                     f"não trava: o world.revisao vem quando o mundo pesar na cena")
    for line in data.get("anomaly_reaction") or []:
        lines.append(f"⛪ {line}")
    for d in data.get("echoes_due") or []:
        what = "sem eco do mundo" if d["problem"] == "ECHO_MISSING" else "só com eco negativo"
        lines.append(f"📣 Feito {what} (SM §38-A): {d['event']} — {d['summary']}")
    for d in data.get("rewards_due") or []:
        lines.append(f"🎁 Recompensa devida (rules/rewards.json): {d.get('label') or d['event']} — {d['summary']}")
    for d in data.get("fame_due") or []:
        lines.append(f"📢 Fama devida (rules/social.json#fame.due): {d['label']}")
    cfg = data.get("config") or {}
    lines.append("⚙️ CONFIG: " + " · ".join(f"{k}={cfg.get(k)}" + (" (rules/narration.json#pace)" if k == "pace" and data.get("pace_rule") else "")
                                         for k in ("origin", "starting_power", "travel", "heritage", "pace", "difficulty", "canon_age", "canon_regime")
                                         if k in cfg))
    tone = data.get("content_tone") or {"themes": []}
    lines.append(" · ".join(["🔞 tom adulto, sem nível (policies/content.md §2)"] + [
        f"{t['label']}={t['dose']} ({t['scenes_without']} cenas sem; "
        + (f"em {tone['city']}: {', '.join(t['carriers'])}" if t["carriers"] else f"ninguém gravado em {tone['city']}" if t["carriers"] is not None else "pela flag") + ")"
        for t in tone["themes"]] + ([tone["desire"]] if tone.get("desire") else [])))
    if data.get("patron"):
        p = data["patron"]
        lines.append(f"🌌 Patrono: {p.get('name')} ({p.get('domain')}) · presença {p.get('presence')} · contrapartida {p.get('counterpart')} — é NPC do mundo vivo")
    if data.get("absent_bond_npcs"):
        lines.append("🔁 Rotação de elenco (vínculo ≥2 sem aparecer): " + ", ".join(f"{a['npc']} (" + (f"{a['days']} dias" if a["days"] is not None else "nunca apareceu")
                                                                                + ")" for a in data["absent_bond_npcs"]))
    if data.get("out_of_cast"):  # o Mestre acha quem existe e sabe por que não vence iniciativa (Demiurgus T-023)
        lines.append(f"🗂️ Fora do elenco ativo (sem o PC puxar há {data['cast_drop_days']}+ dias; sem iniciativa fora de cena; voltam "
                     f"pelo PC, pelo oráculo ou pela agenda): " + ", ".join(f"{n} ({d} dias)" if d is not None else f"{n} (nunca apareceu)"
                                                                           for n, d in data["out_of_cast"].items()))
    if data.get("author_profile"):  # vale em toda mesa, sem o jogador ensinar de novo (decisão do autor, leva 137)
        lines.append("🎯 Como o autor joga, em toda mesa (agents/author_profile.json; faça sem ele pedir):")
        lines += [f"   {x}" for x in data.get("author_about") or []]
        lines += [f"   - {d}" for d in data["author_profile"]]
    if data.get("narration_dna"):  # o estilo da mesa volta com a retomada, não só quando alguém lembra de abrir o arquivo
        # (decisão do autor, 2026-10-26)
        lines.append("🎬 DNA da narração (memory/narration_dna.md; o que é só desta mesa, leia antes de narrar; o 🎯 vence):")
        lines.append(data["narration_dna"])
    if not data.get("narration_dna_filled"):
        lines.append("🎬 memory/narration_dna.md ainda sem trechos-exemplo: preencha ao fim da sessão (SM §42-A)")
    if data["last_session_summary"]:
        lines.append(f"📖 Último resumo: {data['last_session_summary']['file']}")
    return "\n".join(lines)


def session_open(c: Campaign) -> dict:
    meta = c.load_copy("campaign.json")
    session = meta["session"]
    if session.get("open"):
        raise EngineError("SESSION_OPEN", f"a sessão {session['current']} já está aberta; feche-a antes (/sair)")
    num = int(session["current"][1:]) + 1
    sid = f"S{num:04d}"
    meta["session"] = {"current": sid, "open": True}
    c.stage("campaign.json", meta)
    c.stage(f"events/{sid}.json", {"session": sid, "events": []})
    c.stage_text(f"memory/episodic/{sid}.md", f"# Memória episódica — sessão {sid}\n\n")
    c.commit()
    return {"session": sid}


def _edge_targets(value) -> set:
    """O `to` da aresta (append) ou das arestas (set edges com a lista inteira: don_asura T000011)."""
    edges = value if isinstance(value, list) else [value]
    return {e.get("to") for e in edges if isinstance(e, dict)}


def session_review(c: Campaign) -> dict:
    """Fim de sessão: o que ficou sem revisão — NPC com cena e vínculo parado (SM §32: sobe por cena), feito ou rumor do PC
    sem mudança de fama (SM §28). Só lista; o DM decide. Revisão do autor (2026-10-07): na klein_caelwyn o vínculo mudou 7
    vezes em 104 turnos, todas até T019, e o renome foi gravado uma vez (T027)."""
    sid, pc = c.meta["session"]["current"], c.meta.get("player_character")
    turns = [t for t in (c.load(rel) for rel in c.listdir("turns")) if t.get("session") == sid and t.get("status") == "applied"]
    scenes: dict[str, int] = {}
    moved, fame_moved, born = set(), False, set()
    for t in turns:
        for d in t.get("npc_decisions") or []:
            scenes[d.get("npc")] = scenes.get(d.get("npc"), 0) + 1
        for s in t.get("state_changes") or []:
            f = str(s.get("file", ""))
            # "fica" = history com change 0; a aresta nova para o PC também é revisão (recado nº 22: Hilda, Frida e Rolf)
            if f.startswith("relationships/") and (re.search(r"bond|history", str(s.get("path", ""))) or (
                    s.get("path") == "edges" and pc in _edge_targets(s.get("value")))):
                moved.add(f.rsplit("/", 1)[-1][:-5])
            fame_moved = fame_moved or f == "world/fame.json"
        born.update((t.get("assigned") or {}).get("events", []) + (t.get("assigned") or {}).get("rumors", []))
    bonds = []
    for npc, n in sorted(scenes.items(), key=lambda kv: -kv[1]):
        if npc in moved or npc == pc or c.character(npc) is None:
            continue
        edge = next((e for e in c.load(f"relationships/{npc}.json", {}).get("edges", []) if e.get("to") == pc), None)
        bonds.append({"npc": npc, "scenes": n, "bond": (edge or {}).get("bond")})
    fame = []
    if not fame_moved:
        fame = [{"id": e["id"], "summary": e.get("summary")} for e in c.load(f"events/{sid}.json", {"events": []}).get("events", [])
                if e.get("id") in born and e.get("feat")]
        fame += [{"id": r["id"], "summary": (f"(como {r['as']}) " if r.get("as") else "") + str(r.get("statement"))}
                 for r in c.load("world/rumors.json", {"rumors": []}).get("rumors", [])
                 if r.get("id") in born and pc in (r.get("about") or []) and not r.get("retracted")]
    # o gancho é texto: o engine não sabe se o fato que ele cita mudou; lista o dos fios tocados
    played = json.dumps(turns, ensure_ascii=False)
    hooks = [{"id": t["id"], "hook": t.get("hook")} for t in c.load("threads.json", {"threads": []}).get("threads", [])
             if t.get("status") == "active" and t.get("hook") and any(f'"{x}"' in played for x in [t.get("id")] + list(t.get("related") or []))]
    rewards = [{"event": d["event"], "rank": d["rank"], "summary": d.get("summary"), "arc": d.get("arc")}
               for d in rewards_due(c, early=True) if d["event"] in born]
    return {"session": sid, "bonds": bonds, "fame": fame, "hooks": hooks, "rewards": rewards, "world": world_due(c)}


RELATIVE_TIME = re.compile(r"\b(amanhã|esta noite|hoje à noite|esta tarde|esta manhã|logo mais|daqui a pouco)\b", re.I)
REVIEW_HOW = ("num turno world.revisao, a mudança no campo, ou o que fica com o porquê: op set agent_state/<npc>.json "
              "review.why \"…\" (no relógio: world/political_map.json powers[id=<id>].clock.review.why); o apply carimba o dia")


def power_ids_in(op: dict, powers: list) -> list[str]:
    """Os poderes que uma op no mapa político toca: o powers[id=…] do caminho ou o id na lista inteira (o set powers)."""
    blob = json.dumps(op, ensure_ascii=False)
    return [str(p.get("id")) for p in powers if p.get("id") and re.search(rf"\b{re.escape(str(p['id']))}\b", blob)]


def world_due(c: Campaign) -> list[dict]:
    """O pente fino do mundo (DA-20261117-03 e 04, don_asura T000199–T000203, revisão à mão; decisões do autor em 17/11).
    Todo NPC vivo com ficha que já decidiu em cena, e o relógio de poder. Desde a última revisão dele (`review.day`, que o
    apply carimba no turno world.revisao; sem ela, desde o início da sessão): soube de evento ≥7; humor ou intenção presos a
    'amanhã' de uma decisão de outro dia. Sem revisão, ou com notícia nova: sem objetivo ativo, plano todo feito, sem aresta
    para o PC, devoted com vínculo ≤ 1. Relógio: o turno mudou ou decidiu algo do poder depois da revisão dele. O que pede
    leitura (premissa, desejo, bolsa, teia da casa) vem junto, para o GM ler na mesma revisão."""
    pc, today = c.meta.get("player_character"), c.today()
    turns = sorted((t for t in (c.load(rel) for rel in c.listdir("turns")) if t.get("status") == "applied"),
                   key=lambda t: str(t.get("turn")))
    day_of = {t.get("turn"): int((t.get("clock_after") or {}).get("absolute_day") or 0) for t in turns}
    sid = c.meta["session"]["current"]
    first = min([str(t.get("turn")) for t in turns if t.get("session") == sid] or [str(turns[-1].get("turn")) if turns else "T000001"])
    start = f"T{int(first[1:]) - 1:06d}"  # sem revisão: desde o início da sessão (a ordem do turno, não o dia)
    big = {e["id"] for rel in c.listdir("events") for e in c.load(rel, {"events": []}).get("events", [])
           if int(e.get("importance") or 0) >= 7}
    powers = c.load("world/political_map.json", {"powers": []}).get("powers", [])
    retro: dict = {}  # o world.revisao de antes do carimbo também conta (don_asura T000199 e T000205–T000207, à mão),
    for t in turns:  # e a criação, que monta o mapa: o 1º turno de jogo da campanha nova travava nos relógios recém-criados
        kind = str((t.get("intent") or {}).get("type") or "")
        if kind == "world.revisao" or kind.startswith("creation."):
            for s in t.get("state_changes") or []:
                f = str(s.get("file", ""))
                keys = [f[12:-5]] if f.startswith("agent_state/npc_") else power_ids_in(s, powers) \
                    if f == "world/political_map.json" else []
                for k in keys:
                    retro[k] = max(retro.get(k, ""), str(t.get("turn")))
    out = []
    for npc in sorted({d.get("npc") for t in turns for d in t.get("npc_decisions") or []} - {pc, None}):
        ch = c.character(npc)
        if ch is None or ch.get("status") == "dead":
            continue
        st = c.load(f"agent_state/{npc}.json", {})
        seen = (st.get("review") or {}).get("turn", retro.get(npc))
        since = str(seen) if seen else start
        news = list(dict.fromkeys(k["event"] for k in c.load(f"knowledge/{npc}.json", {"items": []}).get("items", [])
                                  if k.get("event") in big and str((k.get("learned") or {}).get("turn") or "") > since))
        why = [f"soube de {', '.join(news[-3:])}" + (f" (+{len(news) - 3})" if len(news) > 3 else "")] if news else []
        if not seen or news:
            steps = (st.get("plan") or {}).get("steps") or []
            edge = next((e for e in c.load(f"relationships/{npc}.json", {}).get("edges", []) if e.get("to") == pc), None)
            why += ["sem agent_state (create)"] if not st else []
            why += ["plano todo feito"] if steps and all(s.get("status") == "done" for s in steps) else []
            why += ["sem objetivo ativo"] if st and not any(g.get("status", "active") == "active" for g in st.get("goals") or []) else []
            why += ["sem aresta para o PC"] if edge is None else []
            why += [f"devoted com vínculo {edge.get('bond')}"] if edge and edge.get("attitude") == "devoted" and int(edge.get("bond") or 0) <= 1 else []
        last = (st.get("last_decision") or {}).get("turn")
        when = RELATIVE_TIME.findall(" ".join([str(st.get("mood") or "")] + [str(i) for i in st.get("intentions") or []]))
        if when and last in day_of and day_of[last] < today and since <= str(last):
            why.append(f"«{when[0].lower()}» desde o {last}")
        if why:
            out.append({"who": npc, "why": why})
    # tocado = no que o turno mudou ou decidiu (o cabeçalho do turno cita todo poder: pot_asura em todo sandbox)
    for p in powers:
        clk = p.get("clock") or {}
        if not clk.get("on_complete"):
            continue
        since = str((clk.get("review") or {}).get("turn", retro.get(p.get("id"))) or start)
        pat = re.compile(rf"\b{re.escape(str(p.get('id')))}\b")
        if any(str(t.get("turn")) > since and pat.search(json.dumps([t.get(k) for k in ("state_changes", "events", "npc_decisions")],
                                                                    ensure_ascii=False)) for t in turns):
            out.append({"who": p["id"], "why": [f"relógio: {clk['on_complete']}"]})
    return out


def session_review_text(rev: dict) -> str:
    lines = ["🤝 Vínculos sem revisão na sessão (SM §32, sobe por cena): sobe ±1 com o porquê, fica ou desce — o lado do PC é do jogador"]
    lines += [f"   {b['npc']}: {b['scenes']} cena(s) · vínculo {'sem aresta' if b['bond'] is None else b['bond']}" for b in rev["bonds"]] or ["   (nenhum)"]
    lines.append("📢 Fama sem revisão na sessão (SM §28, por região, com feito ali ou rumor que chegou): renome e reputação mudam?")
    lines += [f"   {f['id']}: {f['summary']}" for f in rev["fame"]] or ["   (nada)"]
    if rev.get("rewards"):
        lines.append("🎁 Feitos da sessão sem recompensa nem entrega marcada: proponha ao jogador no rank do feito ou marque a data "
                     "(rules/rewards.json#defer), antes de fechar")
        lines += [f"   {r['event']} ({r['rank']}{', marco de arco' if r.get('arc') else ''}): {r['summary']}" for r in rev["rewards"]]
    if rev.get("hooks"):
        lines.append("🧵 Ganchos dos fios tocados na sessão: ainda são verdade? (o que mudou vai por op set no hook)")
        lines += [f"   {h['id']}: {h['hook']}" for h in rev["hooks"]]
    if rev.get("world"):
        lines.append(f"🔎 Pente fino do mundo ({REVIEW_HOW}; desejo, fetiche e vínculo vão antes ao jogador):")
        by: dict = {}  # o mesmo porquê numa linha (dante S0007: 15 NPCs com as mesmas 3 notícias)
        for w in rev["world"]:
            for why in w["why"]:
                by.setdefault(why, []).append(w["who"])
        lines += [f"   {', '.join(who)}: {why}" for why, who in by.items()]
    return "\n".join(lines)


def session_close(c: Campaign, next_step: str | None = None) -> dict:
    meta = c.load_copy("campaign.json")
    sid = meta["session"]["current"]
    summary_rel = f"memory/sessions/{sid}.md"
    text = c.load_text(summary_rel, "")
    missing = [s for s in SUMMARY_SECTIONS if s not in text]
    if missing:
        raise EngineError("SUMMARY_MISSING", f"escreva {summary_rel} com as seções {', '.join(missing)} antes de fechar")
    pending = [rel for rel in c.listdir("turns") if c.load(rel).get("status") == "proposed"]
    if pending:
        raise EngineError("PENDING_TURN", f"aplique ou descarte os turnos propostos: {', '.join(pending)}")
    meta["session"]["open"] = False
    meta["last_checkpoint"] = {"revision": meta["revision"], "note": f"fim da sessão {sid}"}
    c.stage("campaign.json", meta)
    c.commit()
    write_retomar("jogo", campaign=meta["id"], next_step=next_step or "retomar a cena de scene.json (servir o menu em aberto, se houver)")
    return {"session": sid, "closed": True}


CURSOR = "RETOMAR.md"
_CURSOR_FIELD = re.compile(r"- \*\*(Modo|Campanha|Próximo passo|Escrito em):\*\* (.*)")


def cursor_path(mode: str, campaign: str | None = None, persona: str | None = None) -> Path:
    """Um cursor por mesa: a campanha guarda o dela, o Dev e o Designer os deles,
    para o /fechar de uma mesa nunca sobrescrever o de outra. Uma persona do Dev ou do Designer (pasta própria, como
    dev/demiurgus/ ou dev/demiurgus/naruto/) guarda o seu na pasta dela: o Dev e o Demiurgus escreviam no mesmo
    dev/RETOMAR.md, e quem fechava por último apagava o outro."""
    if persona and mode not in ("dev", "design"):
        raise EngineError("BAD_ARGS", "--persona é do Dev ou do Designer: passe --mode dev ou design")
    if mode in ("dev", "design"):
        if not persona:
            return repo_root() / mode / CURSOR
        base = (repo_root() / mode).resolve()
        folder = (base / persona).resolve()
        if folder == base or base not in folder.parents or not folder.is_dir():
            raise EngineError("BAD_ARGS", f"persona sem pasta: {mode}/{persona}/ não existe (crie a pasta com o contrato "
                                          f"dela antes do primeiro cursor)")
        return folder / CURSOR
    if mode != "jogo":
        raise EngineError("BAD_ARGS", "modo deve ser 'jogo', 'dev' ou 'design'")
    if not campaign:
        raise EngineError("BAD_ARGS", "o cursor de jogo é da campanha: passe --campaign")
    return resolve_campaign(campaign) / CURSOR


def _read_cursor(path: Path, legacy: bool = False) -> dict:
    fields = dict(m.groups() for m in map(_CURSOR_FIELD.match, path.read_text(encoding="utf-8").splitlines()) if m)
    campaign = fields.get("Campanha", "—").strip()
    rel = path.relative_to(repo_root()).as_posix()
    parts = rel.split("/")
    persona = "/".join(parts[1:-1]) if parts[0] in ("dev", "design") and len(parts) > 2 else None
    x = {"file": rel, "persona": persona, "mode": fields.get("Modo", "?").strip(),
         "campaign": None if campaign == "—" else campaign, "next": fields.get("Próximo passo", "").strip(),
         "written": fields.get("Escrito em", "").strip(), "legacy": legacy}
    x["stale_after"] = _applied_after(x)
    return x


def _applied_after(x: dict) -> str | None:
    """O último turno da mesa, se foi aplicado depois do cursor: o /salvar não regravava o cursor, e a klein ficou com
    'abrir a S0009' e quatro turnos jogados depois. O recap vence o cursor."""
    if not x["campaign"] or not x["written"]:
        return None
    root = campaigns_dir() / x["campaign"]
    try:
        tid = json.loads((root / "campaign.json").read_text(encoding="utf-8"))["current"]["turn"]
        at = json.loads((root / "turns" / f"{tid}.json").read_text(encoding="utf-8")).get("applied_at")
        written = datetime.strptime(x["written"], "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc)
        return tid if at and datetime.fromisoformat(at).replace(second=0, microsecond=0) > written else None
    except (OSError, KeyError, TypeError, ValueError):  # cursor ou campanha à mão, sem o turno: nada a comparar
        return None


def list_cursors(persona: str | None = None) -> list[dict]:
    """Todos os cursores, o mais recente primeiro. O da raiz é o formato antigo (um só para todas as mesas).
    Com ``persona`` (o nome da pasta: demiurgus), só os dela e das subpastas dela, para ela escolher o trabalho."""
    root = repo_root()
    paths = [*(p for m in ("dev", "design") for p in sorted((root / m).glob(f"**/{CURSOR}"))),
             *sorted(campaigns_dir().glob(f"*/{CURSOR}"))]
    out = [_read_cursor(p) for p in paths if p.exists()]
    if persona:
        name = persona.strip("/")
        # a persona (demiurgus) e as subpastas dela; a subpasta também pelo nome (solo_leveling → demiurgus/solo_leveling)
        out = [x for x in out if x["persona"] and (x["persona"] == name or x["persona"].startswith(name + "/")
                                                   or x["persona"].endswith("/" + name))]
        if not out:
            raise EngineError("BAD_ARGS", f"nenhum cursor da persona {name} (dev/{name}/ ou design/{name}/): "
                                          f"grave o primeiro com retomar --mode dev --persona {name} --next ...")
    elif (root / CURSOR).exists():
        out.append(_read_cursor(root / CURSOR, legacy=True))
    return sorted(out, key=lambda x: x["written"], reverse=True)


def cursors_text(cursors: list[dict], persona: str | None = None) -> str:
    if not cursors:
        return "nenhum cursor de retomada: pergunte o modo (AGENTS §2)"
    lines = ["cursores de retomada (o mais recente primeiro):"]
    if persona:  # o que o /retomar <persona> faz sai daqui, não da skill
        home = "/".join(cursors[0]["file"].split("/")[:2])
        lines = [f"persona {persona}: leia {home}/README.md (o contrato dela vence o modo). Um cursor por trabalho: escolha pelo "
                 f"pedido do autor; sem pedido, mostre cada um com o próximo passo e a sua recomendação. Ao fechar: retomar "
                 f"--mode {cursors[0]['file'].split('/')[0]} --persona <persona>/<trabalho> --next ... (nunca o cursor do Dev).",
                 *lines]
    for x in cursors:
        old = " · antigo, da raiz (sai quando essa mesa fechar de novo)" if x["legacy"] else ""
        who = x["campaign"] or x.get("persona") or ("design" if x["mode"] == "DESIGN" else "dev")
        lines.append(f"- {x['mode']} · {who} · {x['written'] or 'sem data'} · {x['file']}{old}")
        lines.append(f"  próximo passo: {x['next'] or '—'}")
        if x.get("stale_after"):
            lines.append(f"  ⚠️ o {x['stale_after']} foi aplicado depois deste cursor: a cena e o menu vêm do recap, não do "
                         f"próximo passo (o /salvar regrava o cursor)")
    return "\n".join(lines)


def write_retomar(mode: str, campaign: str | None = None, next_step: str = "", persona: str | None = None) -> str:
    path = cursor_path(mode, campaign, persona)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    label, table = {"jogo": ("JOGO", f"da campanha `{campaign}`"), "dev": ("DESENVOLVIMENTO", "do desenvolvimento"),
                    "design": ("DESIGN", "do Designer")}[mode]
    if persona:
        table = f"da persona `{persona.strip('/')}` ({mode}/{persona.strip('/')}/, contrato no README.md da pasta)"
    body = [
        "# RETOMAR — cursor de retomada",
        "",
        f"> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o {table}.",
        "> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.",
        "",
        f"- **Modo:** {label}",
        f"- **Campanha:** {campaign or '—'}",
        f"- **Próximo passo:** {next_step}",
        f"- **Escrito em:** {now}",
        "",
        "Modo JOGO → skill `rpg-resume` (`python3 -m engine recap " + (campaign or "<id>") + "`).",
        "Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.",
        "Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.",
        "",
    ]
    text = "\n".join(body)
    write_atomic(path, text)
    legacy = repo_root() / CURSOR
    if legacy.exists() and not persona:  # migração: o cursor único da raiz sai quando a mesa dele grava o próprio
        old = _read_cursor(legacy, legacy=True)
        if (mode == "dev" and old["mode"] == "DESENVOLVIMENTO") or (mode == "jogo" and old["campaign"] == campaign):
            legacy.unlink()
    return text
