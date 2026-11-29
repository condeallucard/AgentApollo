"""Grimório da Alma pelo catálogo (SM XI-4; rules/origins.json#grimoire; recado nº 32 do Designer, decisões do autor de
2026-11-07). Opt-in da ficha (mechanics do traço), como o resto do poder com número.

- ``memorize_on_sight``: o portador grava em ``abilities.grimoire[]`` o que VIU ser usado (evento com ele e o autor).
- ``memorize_unseen``: entra também o rápido, escondido ou interrompido (o Mestre atesta; o engine só sabe do evento).
- aprender: técnica com ``source: grimorio:<name>`` só se a entrada existe, e gasta 1 marco de treino da arte dela.
- ``understood_control_immune``: controle já no grimoire (``control: true``) não pega mais no portador.
"""

from __future__ import annotations

import re

from . import rules as R
from .outside_powers import trait_with

GRIM = "abilities.grimoire"
CONTROL_PATHS = ("conditions", "stats.attributes.", "abilities.disciplines.", "abilities.sword.rank", "abilities.traits", "abilities.heritage")


def rules(u) -> dict:
    return u.rules("origins").get("grimoire") or {}


def entries(ch: dict | None) -> list[dict]:
    return [g for g in ((ch or {}).get("abilities") or {}).get("grimoire") or [] if isinstance(g, dict)]


def entry(ch: dict | None, name: str) -> dict | None:
    key = R.fold(name or "")
    return next((g for g in entries(ch) if R.fold(g.get("name") or "") == key), None)


def _event(c, turn: dict, ref) -> dict | None:
    """O evento citado: '@n' do turno ou o E… do ledger."""
    if isinstance(ref, str) and re.fullmatch(r"@\d+", ref):
        evs = turn.get("events") or []
        i = int(ref[1:])
        return evs[i] if i < len(evs) else None
    for rel in c.listdir("events"):
        for ev in c.load(rel).get("events", []) or []:
            if ev.get("id") == ref:
                return ev
    return None


def learned_art(after: dict, tech: dict) -> str | None:
    """A arte de uma técnica nova com source grimorio:<name> (o gasto de treino dela), ou None."""
    src = str(tech.get("source") or "")
    if not src.startswith("grimorio:"):
        return None
    g = entry(after, src.split(":", 1)[1].strip())
    return (g or {}).get("art")


def check_sheet(c, rep, rel: str, before: dict, after: dict, ops: list[dict], turn: dict) -> None:
    u = c.universe
    cid = after.get("id") or rel.rsplit("/", 1)[-1][:-5]
    old = {R.fold(g.get("name") or "") for g in entries(before)}
    new = [g for g in entries(after) if R.fold(g.get("name") or "") not in old]
    trait, _ = trait_with(u, after, "memorize_on_sight")
    if new and not trait:
        rep.error("GRIMOIRE_NO_TRAIT", f"{rel}: abilities.grimoire exige traço com mechanics.memorize_on_sight (rules/origins.json#grimoire)")
        return
    for g in new:
        missing = [k for k in ("name", "art", "from", "event") if not g.get(k)]
        if missing:
            rep.error("GRIMOIRE_UNSEEN", f"{rel}: entrada '{g.get('name')}' sem {', '.join(missing)}: {{name, art, rank, from, event, "
                                         f"control?}} (rules/origins.json#grimoire.record)")
            continue
        ev = _event(c, turn, g["event"])
        saw = ev is not None and cid in (ev.get("witnesses") or []) + (ev.get("actors") or []) and g["from"] in (ev.get("actors") or [])
        if not saw:
            rep.error("GRIMOIRE_UNSEEN", f"{rel}: '{g['name']}' de {g['from']} pelo {g['event']}: o evento precisa ter {cid} em witnesses "
                                         f"ou actors e {g['from']} em actors — só entra o que ele viu ser usado "
                                         f"(rules/origins.json#grimoire.record)")
    known = {t.get("name") for t in (before.get("abilities") or {}).get("techniques") or [] if isinstance(t, dict)}
    for t in (after.get("abilities") or {}).get("techniques") or []:
        if not isinstance(t, dict) or t.get("name") in known or not str(t.get("source") or "").startswith("grimorio:"):
            continue
        name = str(t["source"]).split(":", 1)[1].strip()
        if entry(after, name) is None:
            rep.error("GRIMOIRE_UNKNOWN", f"{rel}: técnica '{t.get('name')}' com source grimorio:{name}, que não está em abilities.grimoire "
                                          f"(memorizar vem antes de aprender; rules/origins.json#grimoire.learn)")
    _check_control(c, rep, rel, before, after, ops)


def _check_control(c, rep, rel: str, before: dict, after: dict, ops: list[dict]) -> None:
    """Controle já entendido (no grimoire de ANTES do turno, control: true) não pega no portador imune."""
    immune, _ = trait_with(c.universe, after, "understood_control_immune")
    if not immune:
        return
    understood = {R.fold(g.get("name") or ""): g for g in entries(before) if g.get("control")}
    if not understood:
        return
    hits = []
    for o in ops:
        path = str(o.get("path") or "")
        if not path.startswith(CONTROL_PATHS) or (path.startswith("conditions") and o.get("op") == "remove"):
            continue  # tirar condição não é controle
        names = [p.strip().split(":", 1)[1] for p in str(o.get("reason") or "").split(";") if p.strip().startswith("tecnica:")]
        value = o.get("value")
        if isinstance(value, dict) and value.get("source"):
            names.append(str(value["source"]).removeprefix("tecnica:"))
        hits += [understood[R.fold(n)] for n in names if R.fold(n) in understood]
    old_c = {str(x) for x in before.get("conditions") or []}
    for x in after.get("conditions") or []:  # a condição posta por set da lista inteira também conta
        if isinstance(x, dict) and str(x) not in old_c and R.fold(str(x.get("source") or "").removeprefix("tecnica:")) in understood:
            hits.append(understood[R.fold(str(x["source"]).removeprefix("tecnica:"))])
    for g in {id(h): h for h in hits}.values():
        rep.error("GRIMOIRE_CONTROL_IMMUNE", f"{rel}: '{g['name']}' já está no Grimório de {after.get('id')} (entendida pelo "
                                             f"{g.get('event')}): o controle escorrega nele e não pega — tire a op e narre o efeito "
                                             f"sem efeito (rules/origins.json#grimoire.control; {immune.get('name')})")


def resolve_refs(c, turn: dict, event_ids: list[str]) -> None:
    """O '@n' do event de uma entrada nova vira o E… que o apply deu ao evento do turno."""
    for o in turn.get("state_changes") or []:
        rel = str(o.get("file") or "")
        if not rel.startswith("entities/characters/") or not str(o.get("path") or "").startswith(GRIM):
            continue
        doc = c.load_copy(rel)
        changed = False
        for g in entries(doc):
            ref = g.get("event")
            if isinstance(ref, str) and re.fullmatch(r"@\d+", ref) and int(ref[1:]) < len(event_ids):
                g["event"] = event_ids[int(ref[1:])]
                changed = True
        if changed:
            c.stage(rel, doc)


def hint(c, prev: dict | None, present: list[str]) -> list[str]:
    """📖 no turn new: o portador em cena e check ou attack de outra pessoa no turno anterior (rules/origins.json#grimoire.hint)."""
    if not prev:
        return []
    out = []
    for cid in present or []:
        ch = c.character(cid)
        t, _ = trait_with(c.universe, ch, "memorize_on_sight")
        if not t:
            continue
        others = sorted({r.get("actor") for r in prev.get("rolls") or [] if r.get("actor") not in (None, cid)
                         and (r.get("attack") or r.get("dc") is not None)
                         and not (c.character(r.get("actor")) or {}).get("monster")})  # fera não tem técnica nomeada
        gift = R.patron_gift(ch, (c.meta.get("config") or {}).get("patron"))
        if others and gift and gift.get("id") == t.get("id"):  # a dádiva viva aprende na hora, sem treino (plano Tensura §1)
            out.append(f"📖 {t.get('name')} de {cid}: o que {', '.join(others[:4])} usou diante dele, o {cid} aprende na hora e "
                       f"sem treino: abilities.heritage {{name, discipline: {R.ANCHOR_DISCIPLINE}, stage: total, effect, anchor: "
                       f"{t.get('id')}}}; a arte de quem ele viu (rank de espada ou disciplina) sobe até a do visto com reason "
                       f"copia:<id> (rules/origins.json#patron.gift.card; rules/combat.json#outside_powers.copies_on_sight)")
        elif others:
            out.append(f"📖 {t.get('name')} de {cid}: técnica, feitiço ou forma de escola que {', '.join(others[:4])} usou diante dele "
                       f"entra em abilities.grimoire no mesmo turno ({{name, art, rank, from, event}}; controle: control true; "
                       f"rules/origins.json#grimoire)")
    return out


def sage_cues(c, prev: dict | None) -> list[dict]:
    """🧠 do turn new: o que a dádiva viva diz agora, tirado do estado (rules/origins.json#patron.gift.voice.cues). Cada coisa
    é dita uma vez: quem ela já analisou fica em agent_state/<patrono>.json#sage_told (o apply grava; don_asura T000023–T000040,
    1 fala em 18 turnos)."""
    patron = (c.meta.get("config") or {}).get("patron")
    pc_id = c.meta.get("player_character") or ""
    present = c.load("scene.json", {}).get("present") or []
    if not isinstance(patron, dict) or pc_id not in present or R.patron_gift(c.character(pc_id), patron) is None:
        return []
    pid = patron.get("id")
    told = (c.load(f"agent_state/{pid}.json", {}) or {}).get("sage_told") or {}
    voice = (c.universe.rules("origins").get("patron") or {}).get("gift", {}).get("voice") or {}
    # conhecido = o que ela sabia antes do turno em que a pessoa entrou: o apply desse turno já a grava como testemunha, e o
    # gancho nunca saía (don_asura: 27 NPCs em cena, 0 ganchos; leva 189)
    since = str((prev or {}).get("turn") or "~")
    known = {a for k in (c.load(f"knowledge/{pid}.json", {}) or {}).get("items") or []
             if str((k.get("learned") or {}).get("turn") or "") < since for a in k.get("about") or []}
    others = [p for p in present if p not in (pc_id, pid) and (c.character(p) or {}).get("kind") == "npc"]
    cats = [k for k, v in (c.universe.rules("magic").get("mana_categories") or {}).items() if isinstance(v, int)]
    least = cats.index(voice["novo_from_mana"]) if voice.get("novo_from_mana") in cats else 0
    loud = lambda p: (cats.index(cat) if (cat := (((c.character(p) or {}).get("stats") or {}).get("mana") or {}).get("category")) in cats  # noqa: E731
                      else 0) >= least  # só a mana fora do comum: o anime não analisa cada um que chega (cues_source)
    out = []
    new = [p for p in others if p not in known and p not in (told.get("novo") or []) and loud(p)]
    if new:
        out.append({"cue": "novo", "who": new})
    # a mana de quem está em cena mudou no turno de antes: morte, mana ou rank (anime E14; leva 189)
    moved = [p for p in others for o in (prev or {}).get("state_changes") or [] if o.get("file") == f"entities/characters/{p}.json"
             and (str(o.get("path")) == "status" and o.get("value") == "dead" or str(o.get("path")).startswith(("stats.mana.max", "stats.mana.category", "abilities.disciplines", "abilities.sword.rank")))]
    if moved := [f"{p}:{(prev or {}).get('turn')}" for p in dict.fromkeys(moved) if f"{p}:{(prev or {}).get('turn')}" not in (told.get("mana") or [])]:
        out.append({"cue": "mana", "who": moved})
    # quem passou a temer o dono ou a não suportá-lo: a energia por trás do rosto, uma vez por linha (anime E27; leva 189)
    felt = [f"{p}:{line}" for p in others if (line := ((c.load(f"agent_state/{p}.json", {}) or {}).get("stance_vs_pc") or {}).get("line"))]
    if felt := [f for f in felt if f not in (told.get("emocao") or [])]:
        out.append({"cue": "emocao", "who": felt})
    pcf = f"entities/characters/{pc_id}.json"
    got = [str(v.get("id") or v.get("name")) for o in (prev or {}).get("state_changes") or []  # o E4 do anime: analisa e reproduz
           if o.get("file") == pcf and o.get("op") == "append" and str(o.get("path") or "").startswith("inventory")
           for v in (o.get("value") if isinstance(o.get("value"), list) else [o.get("value")]) if isinstance(v, dict)]
    if got := [g for g in got if g not in (told.get("objeto") or [])]:
        out.append({"cue": "objeto", "who": got})
    gift = R.patron_gift(c.character(pc_id), patron) or {}
    names = [n for n in (gift.get("name"), *(gift.get("aliases") or []), patron.get("name")) if n]
    clues = [f"{t['id']}:{r.get('id')}" for t in c.load("threads.json", {"threads": []}).get("threads", [])  # don_asura T000029/R1
             if t.get("status") == "active" and t.get("mystery") for r in t["mystery"].get("revelations") or []
             if not r.get("found") and any(n.lower() in str(p).lower() for p in r.get("paths") or [] for n in names)]
    if clues := [k for k in clues if k not in (told.get("pista") or [])]:
        out.append({"cue": "pista", "who": clues})
    # o que a análise achou no próprio dono depois da última fala dela e ainda não disse (o Veldora no Estômago; leva 171): só
    # o turno anterior perdia o achado do T000132 com os turnos do Dev e o sono no meio (DEV-20261114-02, leva 173)
    spoke = str((c.load(f"agent_state/{pid}.json", {}) or {}).get("last_appearance_turn") or "")
    found = [k["id"] for k in (c.load(f"knowledge/{pid}.json", {}) or {}).get("items") or [] if k.get("source") == "deduced"
             and pc_id in (k.get("about") or []) and str((k.get("learned") or {}).get("turn") or "") >= spoke and k.get("id")]
    # o dono dormindo não ouve: o achado espera e volta ao acordar (rules/combat.json#outside_powers.auto_mode; leva 172)
    # shortcut: o assistente que volta a agir num turno de sono depois do achado o tira da janela; se a mesa perder, contar só a aparição acordada
    asleep = any(isinstance(x, dict) and x.get("id") == "dormindo" for x in (c.character(pc_id) or {}).get("conditions") or [])
    if not asleep and (found := [k for k in found if k not in (told.get("achado") or [])]):
        out.append({"cue": "achado", "who": found})
    if hint(c, prev, [pc_id]):
        out.append({"cue": "tecnica"})
    if any(o.get("file") == pcf and o.get("path") == "stats.hp.current" and o.get("op") == "inc" and (o.get("value") or 0) < 0
           for o in (prev or {}).get("state_changes") or []):
        out.append({"cue": "dano"})
    hostile = [p for p in others if p not in (told.get("hostil") or []) and any(
        e.get("to") == pc_id and e.get("attitude") == "hostile" for e in (c.load(f"relationships/{p}.json", {}) or {}).get("edges") or [])]
    if hostile:
        out.append({"cue": "hostil", "who": hostile})
    if trait_with(c.universe, c.character(pc_id), "steals_power")[0]:  # o que caiu em cena, o Predador pode devorar (plano Tensura §4)
        # só o morto e o que caiu a 0 PV: quem dorme na cama ao lado não é presa (o subdued vale no apply, não no cue)
        fallen = [p for p in present if p not in (pc_id, pid) and p not in (told.get("devoravel") or []) and (ch := c.character(p))
                  and (ch.get("status") == "dead" or int(((ch.get("stats") or {}).get("hp") or {}).get("current", 1)) <= 0)]
        if fallen:
            out.append({"cue": "devoravel", "who": fallen})
    enc = c.load("world/encounter.json", {}) or {}
    if enc.get("active") and enc.get("id") not in (told.get("luta") or []):
        out.append({"cue": "luta", "who": [enc.get("id")]})
    if "agenda" in (voice.get("cues") or {}):  # o compromisso grande de hoje pede a Sugestão (don_asura T000121, o conselho)
        least, today = int(voice.get("agenda_importance") or 0), c.today()
        due = [s["id"] for s in (c.load("agent_state/world.json", {}) or {}).get("scheduled") or []
               if s.get("agenda") and s.get("status") in ("pending", "due") and int(s.get("day", -1)) == today and s.get("id")
               and pc_id in ((s.get("event") or {}).get("actors") or []) and int((s.get("event") or {}).get("importance") or 0) >= least
               and s["id"] not in (told.get("agenda") or [])]
        if due:
            out.append({"cue": "agenda", "who": due})
    return out


def analysis_due(c, turn: dict) -> list[str]:
    """O que no turno é exame do dono com a dádiva viva: teste de análise do PC (voice.analysis) e oráculo de fio (--thread).
    O apply cobra a fala dela (SAGE_ANALYSIS); o check e o oracle avisam na hora (analysis_note)."""
    patron = (c.meta.get("config") or {}).get("patron")
    pc = c.meta.get("player_character") or ""
    if not isinstance(patron, dict) or R.patron_gift(c.character(pc), patron) is None:
        return []
    an = ((c.universe.rules("origins").get("patron") or {}).get("gift", {}).get("voice") or {}).get("analysis") or {}
    out = [f"teste de {r.get('skill') or r.get('attribute')} do dono ({r.get('id')})" for r in turn.get("rolls") or []
           if isinstance(r, dict) and r.get("actor") == pc
           and (r.get("skill") in (an.get("skills") or []) or (not r.get("skill") and r.get("attribute") in (an.get("attributes") or [])))]
    return out + [f"oráculo do fio {o['thread']} ({o.get('log_id')})" for o in turn.get("oracle") or [] if isinstance(o, dict) and o.get("thread")]


def analysis_note(c, actor: str | None = None, skill: str | None = None, attr: str | None = None, thread: str | None = None) -> str | None:
    """A linha 🧠 do check e do oracle quando o exame é do dono com a dádiva viva (origins.json#patron.gift.voice.analysis)."""
    patron = (c.meta.get("config") or {}).get("patron")
    pc = c.meta.get("player_character") or ""
    an = ((c.universe.rules("origins").get("patron") or {}).get("gift", {}).get("voice") or {}).get("analysis") or {}
    if not isinstance(patron, dict) or not an.get("line") or R.patron_gift(c.character(pc), patron) is None:
        return None
    if thread or (actor == pc and (skill in (an.get("skills") or []) or (not skill and attr in (an.get("attributes") or [])))):
        return an["line"].format(name=patron.get("name"))
    return None


def sage_line(c, cues: list[dict]) -> str:
    """A linha 🧠 do turn new a partir dos cues gravados no turno."""
    patron = (c.meta.get("config") or {}).get("patron") or {}
    voice = (c.universe.rules("origins").get("patron") or {}).get("gift", {}).get("voice") or {}
    agenda = {s.get("id"): s.get("description") for s in (c.load("agent_state/world.json", {}) or {}).get("scheduled") or []}
    said = " · ".join(f"{voice['cues'][q['cue']]}" + (f" ({', '.join(str(agenda.get(w) or w) if q['cue'] == 'agenda' else w for w in q['who'])})"
                                                     if q.get("who") and q["cue"] != "luta" else "")
                      for q in cues)
    line = f"🧠 {patron.get('name')} fala agora, sem pedido: {said}. {voice.get('quiet', '')}"
    act = acting_card(c, R.patron_gift(c.character(c.meta.get("player_character") or ""), patron))
    return line + (f"\n{act}" if act else "")


def acting_card(c, gift: dict | None) -> str | None:
    """🎭 a atuação do estágio em que a dádiva está (o name do traço ou um alias; origins.json#patron.gift.acting): o GM que não
    vê o vídeo recebia só os rótulos (TNS-20261113-13)."""
    st = R.gift_stage(c.universe, gift)
    if not st:
        return None
    name, s = st
    address = R.gift_address(c.universe, c.character(c.meta.get("player_character") or ""), gift)
    ex = " · ".join(f"🧠 {e}" for e in s.get("exemplos") or [])  # sem aspas angulares: a prosa as copiava (leva 162)
    return (f"🎭 Atuação de {gift['name']} (estágio {name}; {s['versao']}): " + (f"Corpo: {s['corpo']}. " if s.get("corpo") else "")
            + f"{s['fala']}. Sem pedido: {s['iniciativa']}. " + (f"Personalidade: {s['personalidade']}. " if s.get("personalidade") else "")
            + (f"Tratamento: {address}. " if address else "")
            + f"Não: {s['nao']}." + (f" Ex. (criados, use a função): {ex}" if ex else "")
            + (f" Ao evoluir: {s['diferenca']}." if s.get("diferenca") else "")
            + f" (cenas e visual: origins.json#patron.gift.acting.stages.{name})")
