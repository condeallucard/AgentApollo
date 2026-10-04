"""Auditoria da narração (não bloqueia o jogo): o que dá para medir na `narrative` de cada turno.

Critérios de policies/narration.md: menu 5 + 1 igual ao registrado; rolagens visíveis (🎲 com o total, ⚙️ quando há CD);
nada de ids, arquivos ou ferramentas na prosa; nada de sentir/decidir pelo PC; tamanho conforme o registro (vida,
tensão, épico); sem recapitular o jogador; nativo sem conceito da Terra na fala; consequência mecânica do PC visível;
descrição física na primeira aparição. O resto (densidade, voz, escala sentida, as duas faces) é a rubrica humana de
gm/narration_review.md.
"""

from __future__ import annotations

import re

from .campaign import Campaign

IDS = re.compile(r"\b(?:pc|npc|loc|fac|quest|item|creature|char|dom|cult|org|th|prj|div)_[a-z0-9_]+\b|\b[TEKRF]\d{4,6}\b|\.json\b|python3|\bengine\b")
WORD = re.compile(r"[A-Za-zÀ-ÿ]{5,}")


def _prose(narrative: str) -> list[str]:
    paras = []
    for block in re.split(r"\n\s*\n", narrative or ""):
        lines = [ln for ln in block.strip().splitlines()
                 if ln.strip() and not re.match(r"^\s*(🎲|⚙️|✨|💥|🗡️|🌋|⚔️|\d\.\s|\*.*\*\s*$|[#>-])", ln.strip())]
        if lines:
            paras.append(" ".join(lines))
    return paras


def register_of(turn: dict, rules: dict) -> str:
    if turn.get("register") in rules["registers"]:
        return turn["register"]
    epic_at = rules["registers"]["epico"].get("epic_if_importance_at_least", 7)
    if any(int(e.get("importance", 0)) >= epic_at for e in turn.get("events", []) or []) or \
            any(cst.get("narrative_event") for cst in turn.get("casts", []) or []):
        return "epico"
    if str((turn.get("intent") or {}).get("type", "")).startswith("combat."):
        return "tensao"
    return "vida"


def audit_turn(c: Campaign, turn: dict) -> dict:
    rules = c.universe.rules("narration")
    text = turn.get("narrative") or ""
    checks: list[tuple[str, bool, str]] = []

    def add(code: str, ok: bool, note: str = "") -> None:
        checks.append((code, ok, note))

    menu = turn.get("menu") or {}
    if menu.get("options"):
        missing = [f"{i}. {o}" for i, o in enumerate(menu["options"], 1) if not re.search(rf"^\s*{i}\.\s*{re.escape(o)}", text, re.M)]
        free = bool(re.search(r"^\s*6\.\s", text, re.M))
        add("MENU", not missing and free and len(menu["options"]) == 5,
            "" if not missing and free else f"faltam no texto: {', '.join(missing) or '6. Outra ação'}")
    rolls = [r for r in turn.get("rolls", []) or [] if r.get("total") is not None]
    if rolls:
        roll_lines = [ln for ln in text.splitlines() if "🎲" in ln]
        unseen = [r.get("id") for r in rolls if not any(re.search(rf"(?<!\d){r['total']}(?!\d)", ln) for ln in roll_lines)]
        prov = all("⚙️" in text for r in rolls if r.get("dc") is not None)
        add("ROLLS", not unseen and prov, "" if not unseen and prov else f"rolagens sem linha 🎲: {unseen}" + ("" if prov else "; falta a linha ⚙️"))
    prose_lines = "\n".join(ln for ln in text.splitlines() if not re.match(r"^\s*(🎲|⚙️)", ln.strip()))  # procedência é mostrada de propósito
    leaks = sorted(set(m.group(0) for m in IDS.finditer(prose_lines)))
    add("NO_IDS", not leaks, f"expõe: {', '.join(leaks[:5])}" if leaks else "")
    agency = [m.group(0) for p in rules["agency_patterns"]["patterns"] for m in re.finditer(p, text, re.I)]
    add("AGENCY", not agency, f"decide/sente pelo PC: {', '.join(agency[:3])}" if agency else "")
    paras = _prose(text)
    if turn.get("relevant", True) and text:
        reg = register_of(turn, rules)
        lo, hi = rules["registers"][reg]["paragraphs"]
        # sem teto rígido (policies/narration.md §2): reprova o ralo e o inchado, não a cena que pediu um parágrafo a mais
        add("REGISTER", lo <= len(paras) <= hi + 2, f"registro {reg}: {len(paras)} parágrafo(s), esperado {lo}–{hi} (tolera +2)")
    pin = set(w.lower() for w in WORD.findall(turn.get("player_input") or ""))
    if pin and paras:
        first = set(w.lower() for w in WORD.findall(paras[0]))
        add("NO_RECAP", len(pin & first) / len(pin) < 0.7, "o primeiro parágrafo repete o que o jogador escreveu")
    dialogue = " ".join(ln for ln in text.splitlines() if "—" in ln or "\"" in ln or "“" in ln)
    earth = [t for t in rules["earth_terms"]["terms"] if re.search(rf"\b{re.escape(t)}\b", dialogue, re.I)]
    if dialogue:
        add("NO_EARTH", not earth, f"conceito da Terra em fala: {', '.join(earth)}" if earth else "")
    pc_file = f"entities/characters/{c.meta.get('player_character')}.json"
    touched = {o.get("path") for o in turn.get("state_changes", []) or [] if o.get("file") == pc_file}
    if touched & {"stats.hp.current", "stats.mana.current", "money.copper"}:
        add("CONSEQUENCE", bool(re.search(r"\bPV\b|mana|cobre|prata|ouro", text, re.I)), "mudança de PV/mana/dinheiro do PC sem linha visível")
    for o in turn.get("state_changes", []) or []:
        v = o.get("value") if o.get("op") == "create" and str(o.get("file", "")).startswith("entities/characters/") else None
        if isinstance(v, dict) and v.get("id") in (turn.get("mentions") or []) and not v.get("monster") and v.get("kind") == "npc":
            look = {w.lower() for w in WORD.findall((v.get("profile") or {}).get("appearance", ""))}
            seen = look & {w.lower() for w in WORD.findall(text)}
            add("FIRST_LOOK", len(seen) >= 2, f"{v['id']} aparece sem descrição física (SM §6)")
    passed = sum(1 for _, ok, _ in checks if ok)
    return {"turn": turn.get("turn"), "score": round(100 * passed / len(checks)) if checks else None,
            "checks": [{"code": k, "ok": ok, "note": n} for k, ok, n in checks]}


def audit(c: Campaign, turn_ids: list[str] | None = None, last: int | None = None) -> dict:
    turns = []
    for rel in c.listdir("turns"):
        t = c.load(rel)
        if t.get("status") == "applied" and t.get("narrative") and (not turn_ids or t.get("turn") in turn_ids):
            turns.append(t)
    turns.sort(key=lambda t: t.get("turn"))
    if last:
        turns = turns[-last:]
    results = [audit_turn(c, t) for t in turns]
    scored = [r["score"] for r in results if r["score"] is not None]
    fails: dict[str, int] = {}
    for r in results:
        for ch in r["checks"]:
            if not ch["ok"]:
                fails[ch["code"]] = fails.get(ch["code"], 0) + 1
    return {"turns": results, "average": round(sum(scored) / len(scored)) if scored else None, "failures": fails}


def audit_text(rep: dict) -> str:
    lines = []
    for r in rep["turns"]:
        mark = "🟢" if (r["score"] or 0) >= 90 else "🟡" if (r["score"] or 0) >= 70 else "🔴"
        lines.append(f"{mark} {r['turn']}: {r['score']}%")
        lines += [f"   ✗ {ch['code']}: {ch['note']}" for ch in r["checks"] if not ch["ok"]]
    lines.append(f"📏 média {rep['average']}% em {len(rep['turns'])} turno(s)" + (f" · falhas: {rep['failures']}" if rep["failures"] else ""))
    lines.append("   (o que a máquina não mede — densidade, voz, escala sentida, as duas faces — vai na rubrica: gm/narration_review.md)")
    return "\n".join(lines)
