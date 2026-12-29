"""Auditoria da narração (não bloqueia o jogo): o que dá para medir na `narrative` de cada turno.

Critérios de policies/narration.md: menu 5 + 1 igual ao registrado; rolagens visíveis (🎲 ou 🔮 com o total, ⚙️ quando há CD);
nada de ids, arquivos ou ferramentas na prosa; nada de sentir/decidir pelo PC; tamanho conforme o registro (vida,
tensão, épico); sem recapitular o jogador; nativo sem conceito da Terra na fala; consequência mecânica do PC visível;
descrição física na primeira aparição; fala do PC em batidas com quem fala. O resto (densidade, voz, escala sentida, as duas faces) é a rubrica humana de
gm/narration_review.md.
"""

from __future__ import annotations

import math
import re
import unicodedata

from . import canon as canon_mod
from .campaign import Campaign

IDS = re.compile(r"\b(?:pc|npc|loc|fac|quest|item|creature|char|dom|cult|org|th|prj|div)_[a-z0-9_]+\b|\b[TEKRF]\d{4,6}\b|\.json\b|python3|\bengine\b")
WORD = re.compile(r"[A-Za-zÀ-ÿ]{5,}")


def soundtrack_line_warning(text: str) -> str | None:
    if re.search("[🎵🎶]", text):  # nenhum uso legítimo do emoji na prosa (3 em 390 turnos, todos trilha)
        return "leve o som para a prosa, junto da ação (rules/narration.json#soundtrack)"
    return None


def consequence_words(u) -> re.Pattern:
    """A linha de PV, recurso ou dinheiro que conta como visível, pelos rótulos do universo (achado shaka T000018: o
    «💧 chakra 14000 → 13997» que o CONSEQUENCE_LINE pede não passava, a lista era a do MT)."""
    eco = u.rules("economy")
    money = [w for w in (eco.get("unit_label"), eco.get("unit"), eco.get("unit_symbol")) if w] if eco.get("unit_label") \
        else ["cobre", "prata", "ouro"]
    return re.compile("|".join([r"\bPV\b", "💧", "💰", *map(re.escape, [u.resource["label"], *money])]), re.I)


def _prose(narrative: str) -> list[str]:
    paras = []
    for block in re.split(r"\n\s*\n", narrative or ""):
        lines = [ln for ln in block.strip().splitlines()
                 if ln.strip() and not re.match(r"^\s*`?(🎲|🔮|⚙️|⚖️|✨|💥|🗡️|🌋|⚔️|\d\.\s|\*.*\*\s*$|[#>-])", ln.strip())]
        if lines:
            paras.append(" ".join(lines))
    return paras


def _narration_only(paragraph: str) -> str:
    """Tira as falas (entre travessões ou aspas): a fala declarada do PC em discurso direto não é recapitular."""
    p = re.sub(r"[\"“][^\"”]*[\"”]", " ", paragraph)
    return " ".join(p.split("—")[0::2])  # narração — fala — narração — fala: os trechos pares são narração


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


FREE_TEXT = "Outra ação (descreva)"


def menu_size(c: Campaign) -> tuple[int, int]:
    """A faixa de opções do menu, sem a livre (rules/narration.json#menu_size; recado nº 30)."""
    rule = c.universe.rules("narration").get("menu_size") or {}
    return int(rule.get("min", 5)), int(rule.get("max", 5))


def free_line(n_options: int, free: str | None = None) -> str:
    """A livre do menu no número seguinte ao da última opção (rules/narration.json#menu_size): o texto gravado fica, o
    número sai da contagem. Menu de 5 com '6. Outra ação (descreva)' dá a mesma linha de antes."""
    text = re.sub(r"^\s*\d+\.\s*", "", str(free or "")).strip() or FREE_TEXT
    return f"{n_options + 1}. {text}"


def with_menu(turn: dict) -> str | None:
    """A narração com o menu no fim, quando ela não traz nenhuma linha numerada; None = nada a acrescentar. Só acrescenta,
    nunca reescreve: menu diferente do gravado fica no aviso MENU (decisão do autor, 2026-10-24: o MENU
    só acusava depois do apply, com o turno selado)."""
    text = turn.get("narrative") or ""
    menu = turn.get("menu") or {}
    if not text.strip() or not menu.get("options") or re.search(r"^\s*\d\.\s", text, re.M):
        return None
    lines = [f"{i}. {o}" for i, o in enumerate(menu["options"], 1)] + [free_line(len(menu["options"]), menu.get("free"))]
    return text.rstrip() + "\n\n" + "\n".join(lines)


def unseen_rolls(turn: dict) -> list:
    """Rolagens do turno cujo total não aparece numa linha 🎲/🔮 da narração; o d100 do oráculo também é rolagem visível
."""
    # a luta simulada a pedido mostra os dados no rounds; a prosa traz só o decisivo (combat.json#round_narration.simulated; SL-22)
    simulated = {i for r in turn.get("rounds") or [] if isinstance(r, dict) for t in r.get("turns") or [] if isinstance(t, dict)
                 for i in t.get("rolls") or []} if str(turn.get("skip_requested") or "").strip() else set()
    rolls = [r for r in turn.get("rolls", []) or [] if r.get("total") is not None and r.get("id") not in simulated]
    rolls += [{"id": o.get("log_id"), "total": o["roll"]} for o in turn.get("oracle", []) or [] if o.get("roll") is not None]
    lines = [ln for ln in (turn.get("narrative") or "").splitlines() if "🎲" in ln or "🔮" in ln]
    return [r.get("id") for r in rolls if not any(re.search(rf"(?<!\d){r['total']}(?!\d)", ln) for ln in lines)]


def _game_turns_before(c: Campaign, tid: str | None, n: int) -> list[dict]:
    """Os n turnos de jogo aplicados antes de tid, do mais novo ao mais velho (fora de meta, criação e mundo)."""
    out: list[dict] = []
    for rel in reversed(c.listdir("turns")):
        if len(out) >= n:
            break
        t = c.load(rel)
        if (tid and str(t.get("turn") or "") >= tid) or t.get("status") != "applied" or not t.get("narrative") \
                or ((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.")):
            continue
        out.append(t)
    return out


def audit_turn(c: Campaign, turn: dict) -> dict:
    rules = c.universe.rules("narration")
    text = turn.get("narrative") or ""
    checks: list[tuple[str, bool, str]] = []

    def add(code: str, ok: bool, note: str = "") -> None:
        checks.append((code, ok, note))

    menu = turn.get("menu") or {}
    if menu.get("options"):
        missing = [f"{i}. {o}" for i, o in enumerate(menu["options"], 1) if not re.search(rf"^\s*{i}\.\s*{re.escape(o)}", text, re.M)]
        n = len(menu["options"])
        lo, hi = menu_size(c)
        free = bool(re.search(rf"^\s*{n + 1}\.\s", text, re.M))  # a livre no número seguinte (recado nº 30)
        first = re.search(r"^\s*1\.\s", text, re.M)
        fenced = bool(first) and text[:first.start()].count("```") % 2 == 1
        add("MENU", not missing and free and lo <= n <= hi and not fenced,
            "menu em bloco de código: linhas numeradas simples" if fenced else
            f"menu com {n} opções: a faixa é de {lo} a {hi} + a livre (rules/narration.json#menu_size)" if not lo <= n <= hi
            and not missing and free else
            "" if not missing and free else f"faltam no texto: {', '.join(missing) or free_line(n)} (turno que emendou no "
                                            f"seguinte vai com menu null)")
    rolls = [r for r in turn.get("rolls", []) or [] if r.get("total") is not None]
    if rolls or any(o.get("roll") is not None for o in turn.get("oracle", []) or []):
        unseen = unseen_rolls(turn)
        prov = all("⚙️" in text for r in rolls if r.get("dc") is not None)
        add("ROLLS", not unseen and prov, "" if not unseen and prov else f"rolagens sem a linha 🎲/🔮 com o total (o 🔮 leva o d100): {unseen}" + ("" if prov else "; falta a linha ⚙️"))
    # o dado no ponto da história (policies/narration.md §6 itens 2–3): 2+ linhas 🎲/🔮 todas depois da prosa são o bloco de
    # contabilidade do fim (medido em 2026-10-27: 3 em 80 turnos com dado, todos assim)
    body = [s for s in (ln.strip().lstrip("`") for ln in text.splitlines()) if s and not re.match(r"\d\.\s", s)]
    dice = [i for i, s in enumerate(body) if s.startswith(("🎲", "🔮"))]
    prose = [i for i, s in enumerate(body) if re.match(r"[\w—\"“*(]", s)]
    if len(dice) >= 2 and prose:
        add("ROLLS_AT_END", dice[0] < prose[-1], f"as {len(dice)} linhas 🎲/🔮 ficam todas depois da prosa: cada uma vai no ponto "
                                                  f"da história em que o dado cai, e a prosa do desfecho vem depois dela")
    sourced = [r for r in turn.get("rolls", []) or [] if "derived" in r]  # registro anterior às formas não tem o campo
    if sourced:  # CD que não saiu de ficha nem de tabela: a métrica do piloto (88334ff:dev/plano_cd_quem_resiste.md §4)
        loose = [f"{r.get('id')} ({r.get('dc_basis', '')[:40]})" for r in sourced if r["derived"] is False]
        add("DC_SOURCE", not loose, f"CD sem fonte (à mão ou escolhida na faixa): {', '.join(loose)}" if loose else "")
    prose_lines = "\n".join(ln for ln in text.splitlines() if not re.match(r"^`?(🎲|⚙️|⚖️)", ln.strip()))  # procedência é mostrada de propósito (também em `code`)
    leaks = sorted(set(m.group(0) for m in IDS.finditer(prose_lines)))
    add("NO_IDS", not leaks, f"expõe: {', '.join(leaks[:5])}" if leaks else "")
    links = re.findall(r"https?://\S+|\bwww\.\S+", text)  # livro não tem link (o autor, dante T000126 e T000128: 2 em 373 turnos)
    if links:
        add("NO_LINKS", False, f"link na narração ({links[0][:50]}): a fonte fica no caderno; descreva o som na prosa "
                               f"(rules/narration.json#soundtrack)")
    if note := soundtrack_line_warning(text):
        add("NO_SOUNDTRACK_LINE", False, note)
    # fala e opção do menu não são o narrador; linha a linha porque
    # duas falas no mesmo bloco inverteriam os trechos pares do _narration_only
    narrator = "\n".join(_narration_only(ln) for ln in text.splitlines() if not re.match(r"\s*\d\.\s", ln))
    agency = [m.group(0) for p in rules["agency_patterns"]["patterns"] for m in re.finditer(p, narrator, re.I)]
    add("AGENCY", not agency, f"decide/sente pelo PC: {', '.join(agency[:3])}" if agency else "")
    lang = (c.meta.get("config") or {}).get("language")
    register = (rules.get("language_register") or {}).get(lang) if lang else None
    if register:  # a deriva de língua
        drift = [m.group(0) for p in register.get("drift") or [] for m in re.finditer(p, text, re.I)]
        add("LANGUAGE", not drift, f"fora do {lang}: {', '.join(drift[:4])} — {register.get('note')}" if drift else "")
    paras = _prose(text)
    if turn.get("relevant", True) and text:
        reg = register_of(turn, rules)
        lo, hi = rules["registers"][reg]["paragraphs"]
        # sem teto (policies/narration.md §2–§3): diálogo abre um parágrafo por fala; o inchado é densidade, vai na rubrica
        add("REGISTER", lo <= len(paras), f"registro {reg}: {len(paras)} parágrafo(s), mínimo {lo} (ritmo típico {lo}–{hi})")
    pin = set(w.lower() for w in WORD.findall(turn.get("player_input") or ""))
    if pin and paras:
        first = set(w.lower() for w in WORD.findall(_narration_only(paras[0])))
        add("NO_RECAP", len(pin & first) / len(pin) < 0.7, "o primeiro parágrafo repete o que o jogador escreveu")
    # fala = linha de prosa com travessão ou aspas; linha que começa com símbolo (⚙️ ✨ 💧…) é mecânica e opção é menu
    dialogue = " ".join(s for s in (ln.strip() for ln in text.splitlines())
                        if s and unicodedata.category(s[0]) != "So" and not re.match(r"\d\.\s", s)
                        and ("—" in s or "\"" in s or "“" in s))
    et = rules.get("earth_terms") or {}  # só o universo que tem a Terra como origem (o MT) declara
    # termo com maiúscula é nome próprio (Japão), sensível à caixa; contexto fino vai em patterns (regex do universo)
    earth = [t for t in et.get("terms", []) if re.search(rf"\b{re.escape(t)}\b", dialogue, 0 if t[:1].isupper() else re.I)]
    earth += [m.group(0) for p in et.get("patterns", []) for m in re.finditer(p, dialogue)]
    if dialogue:
        add("NO_EARTH", not earth, f"conceito da Terra em fala: {', '.join(earth)}" if earth else "")
    if sc := rules.get("screen_check"):  # só o universo com celular e TV declara (o SL); a linha em citação (>) já é a tela
        outside = "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith(">"))
        slips = [m.group(0) for p in sc["patterns"] for m in re.finditer(p, outside, re.I)]
        if slips:
            add("SCREEN", False, f"{', '.join(slips[:3])}: {sc['note']}")
    named = canon_mod.named_terms(c.universe)  # T-072: só o universo com named_from no cânone
    if named and dialogue:
        from .world import canon_year
        year = math.floor(canon_year(c))
        early = [f"{t} (nomeado em {y})" for t, y in named if year < y and re.search(rf"\b{re.escape(t)}\b", dialogue, re.I)]
        add("TERM_NOT_YET_NAMED", not early, f"a fala usa o que o mundo ainda não nomeou no ano {year}: {', '.join(early)} "
            f"(canon named_from)" if early else "")
    pc_file = f"entities/characters/{c.meta.get('player_character')}.json"
    touched = {o.get("path") for o in turn.get("state_changes", []) or [] if o.get("file") == pc_file}
    if touched & {"stats.hp.current", "stats.mana.current", "money.copper"}:
        add("CONSEQUENCE", bool(consequence_words(c.universe).search(text)), "mudança de PV/mana/dinheiro do PC sem linha visível")
    for o in turn.get("state_changes", []) or []:
        v = o.get("value") if o.get("op") == "create" and str(o.get("file", "")).startswith("entities/characters/") else None
        if isinstance(v, dict) and v.get("id") in (turn.get("mentions") or []) and not v.get("monster") and v.get("kind") == "npc":
            words = {w.lower() for w in WORD.findall(text)}
            look = {w.lower() for w in WORD.findall((v.get("profile") or {}).get("appearance") or "")}
            # o corpo vestido da ficha também chega à prosa (profile.build; recado nº 13 do Designer)
            build = {w.lower() for w in WORD.findall((v.get("profile") or {}).get("build") or "")}
            add("FIRST_LOOK", len(look & words) >= 2 and (not build or len(build & words) >= 2),
                f"{v['id']} aparece sem descrição física (SM §6)" if len(look & words) < 2
                else f"{v['id']} aparece sem a compleição da ficha (profile.build)")
    pc = c.character(c.meta.get("player_character")) or {}
    inv = pc.get("inventory") or {}
    worn = set((inv.get("equipped") or {}).values())
    # o substantivo é a 1ª palavra que não é artigo nem número (dante T000159: 'Três conjuntos brancos' casava 'tira três garrafas')
    lead = {"o", "a", "os", "as", "um", "uma", "uns", "umas", "dois", "duas", "três", "quatro", "cinco", "par", "meia", "meio"}
    nouns = {next((w for w in i["name"].lower().split() if w not in lead), "") for i in inv.get("carried", []) or []
             if i.get("name") and ("vestuario" in (i.get("tags") or []) or i.get("id") in worn)} - {""}
    if nouns and text:
        # item que o PC usa por escolha só sai pela ação dele; NPC que tira é evento (NARUTO RPG 53-5)
        # quem está na cena também é sujeito, com ou sem mentions (don_asura T000101: 'O Erik tira a espada')
        cast = (turn.get("mentions") or []) + ((turn.get("scene") or {}).get("present") or []) + ((turn.get("intent") or {}).get("targets") or [])
        npcs = {((c.character(m) or {}).get("profile") or {}).get("name", "").split(" ")[0]
                for m in cast if m != c.meta.get("player_character")} - {""}
        said = (turn.get("player_input") or "").lower()
        taken = []
        for sent in re.split(r"(?<=[.!?])\s+", prose_lines):
            for n in nouns - {w for w in nouns if w in said}:
                m = re.search(rf"\b(?:tir|remov|desfe|desfaz|desamarr|desat|arranc)\w*\b[^.!?]{{0,40}}\b{re.escape(n)}\b", sent, re.I)
                if m and not any(re.search(rf"\b{re.escape(x)}\b", sent[:m.start()]) for x in npcs):
                    taken.append(n)
        add("PC_ITEM", not taken, f"o PC tira {', '.join(sorted(set(taken)))} sem o jogador dizer" if taken else "")
    if {"nudez", "sexual", "exposicao"} & set(turn.get("content_flags") or []):  # o beat 'sexual' despe (decisão do autor, 2026-10-22)
        intent = turn.get("intent") or {}
        seen_words = {w.lower() for w in WORD.findall(text)}
        # a exposição em parte mostra a parte que aparece, da ficha: só o piso de 3 palavras, sem catálogo (recado nº 36)
        whole = {"nudez", "sexual"} & set(turn.get("content_flags") or [])
        share = float((rules.get("scene_altitude") or {}).get("body_shown_min_share", 0.5)) if whole else 0.0
        thin = []
        people = list(intent.get("targets") or []) + list(turn.get("content_participants") or [])
        for who in dict.fromkeys(people if turn.get("exposed") is None else turn["exposed"]):  # quem se despe neste beat
            body = ((c.character(who) or {}).get("profile") or {}).get("body") or ""
            words = {w.lower() for w in WORD.findall(body)}
            need = min(len(words), max(3, math.ceil(share * len(words))))
            if (c.character(who) or {}).get("kind") == "npc" and len(words & seen_words) < need:
                # o aviso dizia só 'sem o que a ficha descreve' e seguia depois da correção (achado don_asura T000268)
                gone = [w for w in dict.fromkeys(x.lower() for x in WORD.findall(body)) if w not in seen_words]
                thin.append(f"{who} ({len(words & seen_words)} de {need} palavras; faltam: {', '.join(gone[:8])})")
        add("BODY_SHOWN", not thin, f"corpo de {'; '.join(thin)} narrado sem o que a ficha descreve (profile.body); o que a "
                                    f"roupa da cena cobre não precisa sair" if thin else "")
    patron = (c.meta.get("config") or {}).get("patron")
    closing = (c.universe.rules("origins").get("patron") or {}).get("closing") or {}
    pname = re.split(r"[,(]", patron.get("name") or "")[0].strip() if isinstance(patron, dict) else ""
    if pname and patron.get("presence") in (closing.get("presences") or []) and not patron.get("gift"):  # a dádiva fala de dentro (patron.gift.voice)
        tail = int(closing.get("paragraphs", 2))

        def closes(t: dict) -> bool:
            """O fecho é o último parágrafo de prosa; os anteriores (até `tail`) só contam enquanto o seguinte é fala sem
            sujeito ("— Olha só."), que o leitor dá a quem agiu antes. Calado antes de uma linha do mundo não fecha
            (dante T000138–T000139: 10 falsos na klein e 10 na dante, todos assim)."""
            paras = _prose(t.get("narrative") or "")
            block = paras[-1:]
            while block and len(block) < min(tail, len(paras)) and block[0].lstrip().startswith("—"):
                block = paras[-len(block) - 1:]
            return any(re.search(rf"\b{re.escape(pname)}\b", p) for p in block)

        if closes(turn):  # presença calada não conta: só o fecho (leva 45; klein 25 de 28 turnos, dante 7 de 29)
            prev = _game_turns_before(c, turn.get("turn"), int(closing["window"]) - 1)
            n = 1 + sum(map(closes, prev))
            add("PATRON_CLOSING", n < int(closing["limit"]),
                f"{pname} fecha a cena em {n} dos últimos {len(prev) + 1} turnos de jogo: fala por gatilho, e o fecho é do "
                f"mundo ou do PC (rules/origins.json#patron.closing)")
    pc_id = c.meta.get("player_character")
    names = {cid: _sheet_names(ch) for cid, ch in c.characters().items()}
    owned, unowned = pc_speech(text, turn.get("player_input") or "", names.get(pc_id, set()),
                               set().union(*(v for k, v in names.items() if k != pc_id)) - names.get(pc_id, set()))
    if owned or unowned:
        add("SPEAKER", not unowned, f"fala do PC logo depois do gesto de outro, sem marca de quem fala: {'; '.join(unowned[:2])}"
            if unowned else "")
    passed = sum(1 for _, ok, _ in checks if ok)
    return {"turn": turn.get("turn"), "score": round(100 * passed / len(checks)) if checks else None,
            "checks": [{"code": k, "ok": ok, "note": n} for k, ok, n in checks]}


def _sheet_names(ch: dict) -> set[str]:
    p = ch.get("profile") or {}
    return {w for n in [p.get("name") or "", *(p.get("aliases") or [])] for w in n.split() if w[:1].isupper() and len(w) >= 3}


def pc_speech(text: str, player_input: str, pc_names: set[str], others: set[str]) -> tuple[int, list[str]]:
    """Falas do PC (o parágrafo de travessão com as palavras do jogador) e as que vêm logo depois de um parágrafo cuja
    última frase abre com outro personagem, sem o nome do PC: o leitor as dá a quem agiu antes.
    Medido em 2026-10-19: 10 em 109 falas do PC nas duas campanhas, todas assim.
    ponytail: sujeito com pronome ("Ele não sabe…") passa; o nome na abertura da frase é a régua barata."""
    said = {w.lower() for w in WORD.findall(player_input)}
    near = lambda txt, names: any(re.search(rf"\b{re.escape(n)}\b", txt) for n in names)  # noqa: E731
    owned, unowned, prev = 0, [], ""
    for block in (b.strip() for b in re.split(r"\n\s*\n", text)):
        if not block:
            continue
        if block.startswith("—"):
            speech, after = (block.split("—", 2) + [""])[1:3]
            words = {w.lower() for w in WORD.findall(speech)}
            if len(words) >= 3 and len(words & said) / len(words) >= 0.7:
                opening = " ".join(re.split(r"(?<=[.!?])\s+", prev)[-1].split()[:5])
                if prev and not prev.startswith("—") and not near(after + prev, pc_names) and near(opening, others):
                    unowned.append(f"«{prev[-40:]}» → «—{speech[:40]}»")
                else:
                    owned += 1
        if not re.match(r"[`*]|\d\.\s", block) and unicodedata.category(block[0]) != "So":
            prev = block
    return owned, unowned


NAME = re.compile(r"[A-ZÀ-Ý][a-zà-ÿ]{2,}")
LOWER = re.compile(r"(?<![A-Za-zÀ-ÿ])[a-zà-ÿ]{3,}")


def _words(text) -> set[str]:
    return {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]{3,}", text or "")}


def name_vocab(c: Campaign) -> tuple[set[str], set[str]]:
    """(conhecidos, minúsculas). Conhecido: nome de ficha (com apelido e alias de guilda), facção, local, cânone, palavra
    com maiúscula nos arquivos do universo (ranks, títulos, termos de regra) e pronome de tratamento. Minúscula: toda
    palavra que aparece minúscula no universo ou nas narrações — nome próprio de verdade nunca aparece assim."""
    known: set[str] = set()
    from .jsonio import load_json

    sheets = list(c.characters().values())  # a ficha de antes do lote também: o traço que o turno remove (don_asura T000286)
    sheets += [load_json(c.root / rel) for rel in c.listdir("entities/characters") if rel in c._staged and (c.root / rel).exists()]
    for ch in sheets:
        p = ch.get("profile") or {}
        known |= _words(p.get("name")) | _words(" ".join(p.get("aliases") or [])) | _words((ch.get("guild") or {}).get("alias"))
        known |= _words(" ".join(str(t) for t in ch.get("titles") or []))
        ab = ch.get("abilities") or {}  # técnica, herança e traço da ficha (com apelidos, ex. nome de estágio): vocabulário de quem os tem
        known |= _words(" ".join(" ".join([str(x.get("name"))] + [str(a) for a in x.get("aliases") or []]) if isinstance(x, dict) else str(x)
                                 for k in ("heritage", "techniques", "traits") for x in ab.get(k) or []))
        # nome com maiúscula no effect do traço: a habilidade que ele traz (Réplica Reforçada, don_asura T000291)
        known |= {w.lower() for x in ab.get("traits") or [] if isinstance(x, dict) for w in NAME.findall(str(x.get("effect") or ""))}
        # e o nome dentro de item que a ficha carrega (DEV-20261202-SL-23, klein T000073: a licença de Seo Jun, morto)
        known |= {w.lower() for i in (ch.get("inventory") or {}).get("carried") or [] if isinstance(i, dict)
                  for w in NAME.findall(str(i.get("name") or ""))}
    for rec in list(c.factions().values()) + [c.load(rel) for rel in c.listdir("world/locations")]:  # apelido de corte, nome popular
        known |= _words(" ".join(_record_names(rec)))  # e o nome de um projeto dela (achado dante_silbern T000146: o império a construir)
    for rec in c.universe.canon().values():
        known |= _words(rec.get("name")) | _words(" ".join(rec.get("aliases") or []))
    known |= _words(" ".join(c.universe.rules("narration").get("honorifics", {}).get("terms", [])))
    soul = ((c.meta.get("config") or {}).get("background") or {}).get("soul")
    if isinstance(soul, dict):  # alma declarada do PC (origins.json#existing_character_paths.soul_echo)
        known |= _words(soul.get("name"))
    # o título de obra ou objeto nomeado que o estado já fixou (achado giraud_ashton T000006: «Jardim», o livro do PC): o
    # 📌 Fixo do PC, os fatos e os rumores; não tem ficha onde morar como alias
    pc = c.character(c.meta.get("player_character") or "") or {}
    fixed = (pc.get("profile") or {}).get("fixed")
    said = [fixed] if isinstance(fixed, str) else list(fixed or [])
    said += [r.get("statement") for f, k in (("world/facts.json", "facts"), ("world/rumors.json", "rumors"))
             for r in (c.load(f, {}) or {}).get(k) or [] if isinstance(r, dict) and not r.get("retract")]
    # e o texto do agendado gravado, que o 📅 do cabeçalho repete (DEV-20261129-01, giraud T000067: a Lene, mentira do Aldric)
    said += [s.get("description") for s in (c.load("agent_state/world.json", {}) or {}).get("scheduled") or [] if isinstance(s, dict)]
    known |= {w.lower() for t in said for w in NAME.findall(str(t or ""))}
    u_known, u_lower = _universe_words(c.universe)
    known |= u_known
    lower = set(u_lower)
    for rel in c.listdir("turns"):
        lower |= set(LOWER.findall(c.load(rel).get("narrative") or ""))
    return known, lower


def _universe_words(u) -> tuple[frozenset[str], frozenset[str]]:
    """As palavras dos arquivos do universo, lidas uma vez por objeto Universe (como `rules()`): eram ~70% do
    name_vocab e uma releitura do universo inteiro a cada apply (leva 132)."""
    if (got := getattr(u, "_name_words", None)) is None:
        known, lower = set(), set()
        for f in u.root.rglob("*"):
            if f.suffix in (".json", ".md") and "source" not in f.parts:
                txt = f.read_text(encoding="utf-8")
                lower |= set(LOWER.findall(txt))
                known |= {w.lower() for w in NAME.findall(txt)}
        got = u._name_words = (frozenset(known), frozenset(lower))
    return got


def _record_names(rec) -> list[str]:
    """name e aliases do registro e dos blocos dentro dele (projeto, palácio, sala): tudo que o estado já nomeou."""
    if isinstance(rec, list):
        return [n for v in rec for n in _record_names(v)]
    if not isinstance(rec, dict):
        return []
    own = [str(rec["name"])] if isinstance(rec.get("name"), str) else []
    own += [str(a) for a in rec.get("aliases") or [] if isinstance(a, str)] if isinstance(rec.get("aliases"), list) else []
    return own + [n for k, v in rec.items() if k not in ("name", "aliases") for n in _record_names(v)]


def unregistered_names(text: str, vocab: tuple[set[str], set[str]]) -> list[str]:
    """Nomes próprios na prosa (maiúscula fora do começo de frase ou de fala) sem ficha, local, facção nem cânone.
    ponytail: heurística de maiúscula; nome que coincide com palavra comum ("Rosa") passa despercebido."""
    known, lower = vocab
    found: dict[str, None] = {}
    for ln in (text or "").splitlines():
        if re.match(r"^`?(🎲|⚙️|\d\.\s)", ln.strip()):
            continue
        for m in NAME.finditer(ln):
            pre = ln[:m.start()].rstrip()
            w = m.group(0)
            if (not pre.lstrip("> -*+#|") or pre[-1] in ".!?—“\"«:…(*·"
                    or unicodedata.category(pre[-1])[0] in "SM"):  # citação, lista, título ou emoji abre frase
                continue
            low = w.lower()
            if low in known or low in lower or (low.endswith("s") and low[:-1] in known):
                continue
            found[w] = None
    return list(found)


def _epithets_in(value) -> list[str]:
    if isinstance(value, dict):
        return [e for k, v in value.items() for e in (v if k == "epithets" and isinstance(v, list) else _epithets_in(v))]
    if isinstance(value, list):
        return [e for v in value for e in _epithets_in(v)]
    return []


def _registered_later(applied: list[dict], c: Campaign | None = None) -> dict[str, list[tuple[str, str, set | str]]]:
    """Por turno: o que só passou a existir no estado DEPOIS dele — NPC com aparência e epíteto (persistir antes de narrar).
    Par que aparece na ficha de 2+ personagens ("cabelo grisalho") é genérico e não identifica ninguém."""
    seen: dict[tuple[str, str], int] = {}
    for ch in (c.characters().values() if c else []):
        for pair in _pairs((ch.get("profile") or {}).get("appearance") or ""):
            seen[pair] = seen.get(pair, 0) + 1
    generic = {p for p, n in seen.items() if n >= 2}
    intro: list[tuple[str, str, str, set | str]] = []  # (turno, tipo, quem, palavras|frase)
    for t in applied:
        for o in t.get("state_changes", []) or []:
            v = o.get("value")
            if o.get("op") == "create" and str(o.get("file", "")).startswith("entities/characters/") and isinstance(v, dict):
                look = _pairs((v.get("profile") or {}).get("appearance") or "") - generic
                if len(look) >= 2:
                    intro.append((t["turn"], "npc", v.get("id"), look))
            if o.get("file") == "world/fame.json":
                eps = _epithets_in(v) + ([x for x in v] if str(o.get("path", "")).endswith("epithets") and isinstance(v, list) else [])
                intro += [(t["turn"], "epiteto", str(e), str(e)) for e in eps]
    first: dict[tuple[str, str], tuple[str, set | str]] = {}
    for tid, kind, who, data in intro:
        first.setdefault((kind, who), (tid, data))
    out: dict[str, list] = {}
    for t in applied:
        out[t["turn"]] = [(kind, who, data) for (kind, who), (tid, data) in first.items() if tid > t["turn"]]
    return out


def _pairs(text: str) -> set[tuple[str, str]]:
    """Pares de palavras longas em sequência ("trança loira", "loira cintura"): palavra solta casa com qualquer narração
    longa ("cabelo", "olhos"); a sequência é o que identifica uma descrição."""
    out: set[tuple[str, str]] = set()
    for clause in re.split(r"[,.;:!?—()\n]", text):  # par não atravessa pontuação ("ombros; cabelo")
        ws = [w.lower() for w in WORD.findall(clause)]
        out |= set(zip(ws, ws[1:]))
    return out


def _persist_first(turn: dict, later: list) -> tuple[bool, str]:
    text = turn.get("narrative") or ""
    pairs = _pairs(text)
    leaks = []
    for kind, who, data in later:
        if kind == "npc" and len(data & pairs) >= 2:
            leaks.append(f"{who} descrito antes de existir na ficha")
        elif kind == "epiteto" and len(data) >= 6 and data.lower() in text.lower():
            leaks.append(f"epíteto '{data}' antes de registrado")
    return not leaks, "; ".join(leaks)


def audit(c: Campaign, turn_ids: list[str] | None = None, last: int | None = None) -> dict:
    applied = sorted((c.load(rel) for rel in c.listdir("turns")), key=lambda t: t.get("turn"))
    applied = [t for t in applied if t.get("status") == "applied"]
    later = _registered_later(applied, c)
    vocab = name_vocab(c)
    turns = [t for t in applied if t.get("narrative") and (not turn_ids or t.get("turn") in turn_ids)]
    if last:
        turns = turns[-last:]
    results = []
    for t in turns:
        r = audit_turn(c, t)
        ok, note = _persist_first(t, later.get(t["turn"], []))
        r["checks"].append({"code": "PERSIST_FIRST", "ok": ok, "note": note})
        names = unregistered_names(t.get("narrative") or "", vocab)
        r["checks"].append({"code": "NAMES", "ok": not names, "note": f"nome sem registro: {', '.join(names)}" if names else ""})
        passed = sum(1 for ch in r["checks"] if ch["ok"])
        r["score"] = round(100 * passed / len(r["checks"]))
        results.append(r)
    scored = [r["score"] for r in results if r["score"] is not None]
    fails: dict[str, int] = {}
    for r in results:
        for ch in r["checks"]:
            if not ch["ok"]:
                fails[ch["code"]] = fails.get(ch["code"], 0) + 1
    return {"turns": results, "average": round(sum(scored) / len(scored)) if scored else None, "failures": fails}


def depth(c: Campaign, last: int | None = None) -> dict:
    """Profundidade do mundo, a régua das duas mesas a cada leva:
    decisão de NPC que cita o que ele sabe e que muda o que ele quer, oráculo por turno, eventos sem o PC
    e a maior sequência de decisões paradas por NPC. Só turnos de cena (fora meta./creation.)."""
    from .apply_npc import NPC_WANT, npc_moved
    from .knowledge import knowledge_ids

    scenes = sorted((t for t in (c.load(rel) for rel in c.listdir("turns")) if t.get("status") == "applied"
                     and not str((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation."))),
                    key=lambda t: t["turn"])[-(last or 0):]
    ids, pc = {t["turn"] for t in scenes}, c.meta.get("player_character")
    known: dict[str, set] = {}
    decisions = cited = moved = 0
    run: dict[str, int] = {}
    longest: dict[str, int] = {}
    wants: dict[str, dict] = {}
    for t in scenes:
        for d in t.get("npc_decisions") or []:
            npc = d.get("npc")
            decisions += 1
            known.setdefault(npc, knowledge_ids(c, npc))
            cited += any(k in known[npc] for k in d.get("uses_knowledge") or [])  # citação válida: o K é dele
            if npc_moved(t, d, wants.get(npc)):
                moved, run[npc] = moved + 1, 0
            else:
                run[npc] = run.get(npc, 0) + 1
                longest[npc] = max(longest.get(npc, 0), run[npc])
            upd = {k: v for k, v in (d.get("agent_state") or {}).items() if k in NPC_WANT}
            if upd:
                wants.setdefault(npc, {}).update(upd)
    offstage = [e["turn"] for rel in c.listdir("events") for e in c.load(rel).get("events", [])
                if e.get("turn") in ids and pc not in (e.get("actors") or []) + (e.get("witnesses") or [])]
    gap = widest = 0  # cadência: seis eventos num turno só não são um mundo que anda (klein T000213)
    for t in scenes:
        gap = 0 if t["turn"] in offstage else gap + 1
        widest = max(widest, gap)
    return {"turns": len(scenes), "from": scenes[0]["turn"] if scenes else None, "to": scenes[-1]["turn"] if scenes else None,
            "decisions": decisions, "cited": cited, "moved": moved,
            "oracle": sum(len(t.get("oracle") or []) for t in scenes), "offstage_events": len(offstage),
            "offstage_turns": len(set(offstage)), "offstage_widest_gap": widest,
            "static_streaks": sorted(longest.items(), key=lambda kv: -kv[1])[:3]}


def depth_text(rep: dict) -> str:
    pct = lambda n: f"{round(100 * n / rep['decisions'])}%" if rep["decisions"] else "—"  # noqa: E731
    per = f"{rep['oracle'] / rep['turns']:.2f}".replace(".", ",") if rep["turns"] else "—"
    streaks = ", ".join(f"{npc} {n}" for npc, n in rep["static_streaks"]) or "nenhuma"
    return "\n".join([
        f"🫂 profundidade em {rep['turns']} turno(s) de cena ({rep['from']}–{rep['to']})",
        f"   decisões de NPC: {rep['decisions']} · citam o que sabem: {rep['cited']} ({pct(rep['cited'])})"
        f" · mudam humor, intenção ou plano: {rep['moved']} ({pct(rep['moved'])})",
        f"   oráculo: {rep['oracle']} ({per} por turno) · eventos sem o PC: {rep['offstage_events']} em "
        f"{rep['offstage_turns']} turno(s); maior intervalo sem nenhum: {rep['offstage_widest_gap']} turno(s)",
        f"   maior sequência parada (decisões seguidas sem mudar o que quer): {streaks}"])


def audit_text(rep: dict) -> str:
    lines = []
    for r in rep["turns"]:
        mark = "🟢" if (r["score"] or 0) >= 90 else "🟡" if (r["score"] or 0) >= 70 else "🔴"
        lines.append(f"{mark} {r['turn']}: {r['score']}%")
        lines += [f"   ✗ {ch['code']}: {ch['note']}" for ch in r["checks"] if not ch["ok"]]
    lines.append(f"📏 média {rep['average']}% em {len(rep['turns'])} turno(s)" + (f" · falhas: {rep['failures']}" if rep["failures"] else ""))
    lines.append("   (o que a máquina não mede — densidade, voz, escala sentida, as duas faces — vai na rubrica: gm/narration_review.md)")
    return "\n".join(lines)
