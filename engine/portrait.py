"""O retrato que cabe só nela (rules/narration.json#portrait; recado nº 38 do Designer, 2026-11-08): o peito pelas quatro
perguntas (profile.chest), as famílias do traço único contadas na mesa e o rótulo do gosto uma vez por pessoa no trecho
(rules/social.json#taste_repeat). A lição do recado: exemplo literal no que o Mestre lê vira a resposta dele; por isso a
sugestão sai da contagem da mesa, nunca de um texto fixo.
"""

from __future__ import annotations

import re
from collections import Counter

from . import rules as R
from .campaign import Campaign
from .errors import Report


def _portrait(c: Campaign) -> dict:
    return c.universe.rules("narration").get("portrait") or {}


HEIGHT = re.compile(r"\b\d+(?:[,.]\d{1,2})?\s?m\b")  # "1,68 m", "12,5 m" e "70 m" (a Bijū; Naruto-04)


def height_of(prof: dict) -> str | None:
    """A altura em metro do profile.build ('1,68 m'), ou None (recado nº 39 A: 16 de 43 fichas adultas da dante sem ela)."""
    m = HEIGHT.search(str(prof.get("build") or ""))
    return m.group(0) if m else None


def compared(c: Campaign, text) -> bool:
    """O tamanho com comparação: 'do tamanho de', 'maior que', a medida, a mão que enche (portrait.comparison); o alvo
    da comparação do peito o chest_objects confere."""
    t = R.fold(text or "")
    return any(re.search(rx, t) for rx in _portrait(c).get("comparison") or [])


_ART = r"(?:(?:um|uma|uns|umas|o|a|os|as|dois|duas|tres|meio|meia)\s+){0,2}"
_TARGET = re.compile(r"\b(?:d[oa]s?\s+(?:tamanho|largura|grossura|altura|comprimento|volume)\s+d[eoa]s?\s+" + _ART +
                     r"|como\s+(?:um|uma|o|a|os|as|dois|duas|tres)\s+" + _ART +
                     r"|(?:maior|menor|mais|menos)(?:es)?\s+(?:\w+\s+)?(?:que|do que)\s+" + _ART + r")([a-z]+)(?=((?:\s+\w+){0,8}))")  # o resto em lookahead: a segunda comparação da frase também conta
_CHEST = re.compile(r"\b(?:seios?|peitos?|busto|mamas?)\b")


def chest_objects(c: Campaign, prof: dict) -> list[str]:
    """O alvo das comparações do peito que não é régua nem o corpo dela (portrait.chest.her_body), na ficha: o chest e a
    frase do peito no build e no body (achado don_asura T000003: «do tamanho de um melão», «pesado como um odre»)."""
    spec = (_portrait(c).get("chest") or {}).get("her_body") or {}
    ok, fillers = set(spec.get("targets") or []), set(spec.get("fillers") or [])
    chest = prof.get("chest") if isinstance(prof.get("chest"), dict) else {}
    texts = [str(v or "") for v in chest.values()] + [s for k in ("build", "body") for s in re.split(r"[;.]", str(prof.get(k) or ""))
                                                      if _CHEST.search(R.fold(s))]
    mark_rx = (_portrait(c).get("mark_detail") or {}).get("image")
    out = []
    for t in texts:
        ft = R.fold(t)
        for m in _TARGET.finditer(ft):
            head = ft[:m.start()]
            last = lambda rx: max((h.end() for h in re.finditer(rx, head)), default=-1)  # noqa: E731
            if mark_rx and last(mark_rx) > last(_CHEST):
                continue  # a régua da marca de pele («pinta ... do tamanho de uma cabeça de alfinete»), não do peito (achado don_asura T000033)
            word, rest = m.group(1), m.group(2).split()
            while word in fillers and rest:  # «a ponta do polegar», «o fundo de uma tigela»: o alvo vem depois
                rest = [w for w in rest if w not in ("de", "do", "da", "dos", "das", "um", "uma", "o", "a", "os", "as")]
                word, rest = (rest[0], rest[1:]) if rest else (word, [])
            if word not in ok | fillers and word not in out:
                out.append(word)
    return out if spec else []


def chest_missing(c: Campaign, prof: dict) -> str:
    """O que falta ao profile.chest {shape, size, areolae, nipples}, ou '' (recado nº 38 B)."""
    spec = _portrait(c).get("chest") or {}
    fields, chest = list(spec.get("fields") or {}), prof.get("chest")
    if not fields:
        return ""
    if not isinstance(chest, dict):
        return f"sem profile.chest ({', '.join(fields)})"
    empty = [k for k in fields if not str(chest.get(k) or "").strip()]
    if empty:
        return f"com profile.chest sem {', '.join(empty)}"
    loose = [k for k in spec.get("compared") or [] if not compared(c, chest.get(k))]
    # sem sugerir objeto: a lista empurrava o Mestre para a fruta e a moringa (recado nº 40 A)
    if loose:
        return f"com profile.chest.{' e .'.join(loose)} sem régua (cm ou mãos, e a proporção no corpo dela)"
    objs = chest_objects(c, prof)
    return (f"com o peito comparado a objeto ({', '.join(objs)}): meça pela régua (cm ou mãos) e pela proporção "
            f"no corpo dela, no chest e no build") if objs else ""


# ---------------------------------------------------------------- as famílias do traço (recado nº 38 C)
def _families(c: Campaign) -> dict:
    return (_portrait(c).get("trait_families") or {}).get("families") or {}


def mark_families(c: Campaign, mark: str) -> set[str]:
    t = R.fold(mark or "")
    return {k for k, f in _families(c).items() if f.get("pattern") and re.search(f["pattern"], t)}


def _marks(ch: dict) -> list[str]:
    return [m for m in (ch.get("profile") or {}).get("marks") or [] if isinstance(m, str) and m.strip()]


def same_family(c: Campaign, ch: dict) -> str | None:
    """A família única de todas as marcas, quando cada uma cai só nela (na dante, 1 de 19 fichas: a Grete, calo e
    queimadura). Marca que nenhuma família reconhece conta como outra."""
    fams = [mark_families(c, m) for m in _marks(ch)]
    one = set().union(*fams) if fams else set()
    return next(iter(one)) if len(fams) >= 2 and all(len(f) == 1 for f in fams) and len(one) == 1 else None


def table_counts(c: Campaign, skip: str | None = None) -> tuple[int, Counter, Counter]:
    """(fichas com marcas, família → fichas, imagem → fichas) na mesa, sem a ficha ``skip``. A família pelas marcas; a
    imagem pelas marcas e pelo body (a sarda do peito conta)."""
    images = (_portrait(c).get("trait_families") or {}).get("images") or []
    total, fam, img = 0, Counter(), Counter()
    for cid, ch in c.characters().items():
        marks = _marks(ch)
        if cid == skip or not marks:
            continue
        total += 1
        fam.update(set().union(*(mark_families(c, m) for m in marks)))
        text = R.fold(" ".join(marks) + " " + str((ch.get("profile") or {}).get("body") or ""))
        img.update(i for i in images if i in text)
    return total, fam, img


def least_used(c: Campaign, n: int = 2, skip: str | None = None) -> str:
    """As n famílias menos usadas nas marcas da mesa, com a pergunta de cada uma: a sugestão da recusa e do aviso."""
    _, fam, _ = table_counts(c, skip)
    order = [k for k, f in _families(c).items() if f.get("marks", True)]
    pick = sorted(order, key=lambda k: (fam[k], order.index(k)))[:n]
    return "; ".join(f"{k.replace('_', ' ')} ({_families(c)[k].get('ask')}, {fam[k]} ficha(s))" for k in pick)


FAMILY_WARNING = "todas as marcas em famílias que dominam a mesa"


def common_warnings(c: Campaign, cid: str, ch: dict) -> list[str]:
    """Variar, não proibir (recado nº 38 C6): a imagem que já está em mais de common_share das fichas com marcas, e a ficha
    cujas marcas saem todas de famílias acima disso. Mesa com menos de min_sheets fichas não conta."""
    spec = _portrait(c).get("trait_families") or {}
    share, need = float(spec.get("common_share") or 0), int(spec.get("min_sheets") or 0)
    total, fam, img = table_counts(c, cid)
    marks = _marks(ch)
    if not share or not marks or total < max(need, 1) or ch.get("canon_ref"):
        return []
    out = []
    text = R.fold(" ".join(marks) + " " + str((ch.get("profile") or {}).get("body") or ""))
    rolled = R.fold(str((ch.get("profile") or {}).get("skin_mark") or "")).split(" ")[0]  # a que o dado deu não conta
    for i in spec.get("images") or []:
        if i in text and img[i] / total > share and not (rolled and i.startswith(rolled[:5])):
            out.append(f"«{i}» já está em {img[i]} de {total} fichas com marcas")
    fams = [mark_families(c, m) for m in marks]
    if all(fams) and all(fam[k] / total > share for f in fams for k in f):
        hot = sorted({k for f in fams for k in f}, key=lambda k: -fam[k])
        out.append(FAMILY_WARNING + " (" + ", ".join(f"{k.replace('_', ' ')} {fam[k]}/{total}" for k in hot) + ")")
    return out


# ---------------------------------------------------------------- a comparação do peito (recado nº 39 B)
def _chest(prof: dict) -> dict:
    return prof.get("chest") if isinstance(prof.get("chest"), dict) else {}


CMP_PHRASE = re.compile(r"\b(?:como|cor de|tamanho de|largura de|feito|que nem)\s+(?=((?:[a-z]+ ?){1,4}))")  # sem consumir
GLUE = {"uma", "um", "os", "as", "de", "do", "da", "dos", "das", "que", "bem", "mais", "muito", "num", "numa",
        "ponta", "lado", "borda", "meio"}  # shortcut: lista curta de palavras de liga e de corpo; crescer se o aviso der falso


# o nome da marca vem depois do artigo ou da preposição; o verbo vem depois do nome (achado dante T000262: o avental «cobre»
# o peito da Gunda e os pelos «cor de cobre» dela). shortcut: sem classe de palavra, o verbo depois do pronome «o» ainda conta
MARK_NOUN = re.compile(r"\b(?:o|a|os|as|um|uma|de|do|da|dos|das|no|na|nos|nas|em|com)\s+([a-z]{3,})")


def office_words(prof: dict) -> set[str]:
    """Palavra da comparação do chest ou do body que também está nas marks da mesma ficha (recado nº 39 B3: a aréola da
    curtidora 'como casca de carvalho', a da vendedora de cebola 'como casca de cebola roxa')."""
    src = R.fold("; ".join([str(v or "") for v in _chest(prof).values()] + [str(prof.get("body") or "")]))
    words = {w for ph in CMP_PHRASE.findall(src) for w in ph.split() if len(w) >= 3 and w not in GLUE}
    return words & set(MARK_NOUN.findall(R.fold("; ".join(m for m in prof.get("marks") or [] if isinstance(m, str)))))


def chest_warnings(c: Campaign, cid: str, ch: dict) -> list[tuple[str, str]]:
    """(código, motivo) do peito da ficha nova ou tocada: a comparação pelo ofício. O objeto repetido na mesa deixou de
    avisar (recado nº 40 A: o aviso empurrava para outro objeto, e objeto não é descrição)."""
    out = []
    if hit := office_words(ch.get("profile") or {}):
        out.append(("PORTRAIT_OFFICE", f"a comparação do corpo usa «{', '.join(sorted(hit))}», que também está nas marcas: o corpo "
                                       f"se compara por medida e coisa comum, nunca pelo ofício"))
    return out


# ---------------------------------------------------------------- o rótulo do gosto (recado nº 38 A)
def _clauses_with(text: str, words: list[str]) -> list[str]:
    return [s.strip() for s in re.split(r"[;.]", text or "") if any(w in s.lower() for w in words)]


def bare_label(c: Campaign, prof: dict, words: list[str]) -> list[tuple[str, str]]:
    """(campo, frase) em que o rótulo do gosto está sem comparação: o rótulo sozinho não é forma (recado nº 38 A3; na dante,
    as 8 frases do rótulo nas 5 fichas do gosto antes do T000240 tinham adjetivo e nenhuma comparação)."""
    chest = prof.get("chest") if isinstance(prof.get("chest"), dict) else {}
    fields = [(k, str(prof.get(k) or "")) for k in ("build", "body", "outfit")] + [(f"chest.{k}", str(v or "")) for k, v in chest.items()]
    return [(k, s) for k, text in fields for s in _clauses_with(text, words) if not compared(c, s)]


def _names(ch: dict) -> list[str]:
    p = ch.get("profile") or {}
    return [R.fold(n) for n in [re.split(r"[\s,(]", p.get("name") or "")[0], *(p.get("aliases") or [])] if n]


def people_of(c: Campaign, turn: dict) -> set[str]:
    """Quem aparece no turno: mentions, scene.present, atores e testemunhas em cena, content_participants."""
    s = set(turn.get("mentions") or []) | set((turn.get("scene") or {}).get("present") or []) | set(turn.get("content_participants") or [])
    for e in turn.get("events") or []:
        if not e.get("offscreen"):
            s |= set(e.get("actors") or []) | set(e.get("witnesses") or [])
    return {x for x in s if isinstance(x, str)}


def _words(s: str) -> set[str]:
    return set(re.findall(r"[a-z]{5,}", R.fold(s)))


def label_owners(c: Campaign, turn: dict, words: list[str], attracted: list[str], extra: set = frozenset()) -> list[str]:
    """De quem é cada rótulo na prosa: a pessoa do sexo do attracted_to cuja ficha mais casa com o parágrafo (o nome dela no
    parágrafo vale 5 palavras). Sem ninguém, '?' (conta como uma pessoa só). Medido na dante: 13 de 13 certos."""
    pc = c.meta.get("player_character")
    who = {x: c.character(x) for x in people_of(c, turn) | set(extra) if x != pc}
    who = {x: ch for x, ch in who.items() if ch and (ch.get("profile") or {}).get("sex") in attracted}
    text, low, out = turn.get("narrative") or "", (turn.get("narrative") or "").lower(), []
    sheet = {x: _words(" ".join(str((ch.get("profile") or {}).get(k) or "") for k in ("build", "body", "outfit", "appearance", "marks")))
             for x, ch in who.items()}
    for w in words:
        for m in re.finditer(re.escape(w), low):
            start = text.rfind("\n\n", 0, m.start()) + 1
            par = text[start:m.end() + 80]
            ws, fpar = _words(par) - _words(w), R.fold(par)
            score = sorted(((len(ws & sheet[x]) + (5 if any(re.search(rf"\b{re.escape(n)}\b", fpar) for n in _names(ch)) else 0), x)
                            for x, ch in who.items()), reverse=True)
            out.append((m.start(), score[0][1] if score and score[0][0] > 0 else "?"))
    return [o for _, o in sorted(out)]


def label_repeats(c: Campaign, turn: dict, words: list[str], attracted: list[str]) -> list[tuple[str, str]]:
    """(pessoa, onde) de cada rótulo repetido no trecho: no mesmo turno, ou nas últimas N aparições dela
    (rules/social.json#taste_repeat)."""
    spec = c.universe.rules("social").get("taste_repeat") or {}
    n, scan = int(spec.get("appearances") or 0), int(spec.get("scan_turns") or 0)
    here = set(c.load("scene.json", {}).get("present") or [])
    own = label_owners(c, turn, words, attracted, here)
    if not own:
        return []
    past = []
    for rel in sorted(c.listdir("turns"), reverse=True)[:scan + 1] if n else []:
        t = c.load(rel)
        if t.get("status") == "applied" and t.get("turn") != turn.get("turn"):
            past.append(t)
    out = []
    for k, who in enumerate(own):
        if who in own[:k]:
            out.append((who, "duas vezes neste turno"))
            continue
        seen = [t for t in past if who in people_of(c, t)][:n] if who != "?" else []
        hit = next((t for t in seen if who in label_owners(c, t, words, attracted)), None)
        if hit:
            out.append((who, f"já no {hit['turn']}, dentro das {n} últimas aparições"))
    return out


def check_taste(c: Campaign, turn: dict, rep: Report, originals: dict, words: list[str], attracted: list[str]) -> None:
    """A palavra do gosto volta (recado nº 38 A): na ficha nova ou tocada, só ao lado da comparação (TASTE_WORD_BARE); na
    prosa, uma vez por pessoa no trecho (TASTE_WORD_REPEAT)."""
    pc = c.meta.get("player_character")
    for rel, before in sorted(originals.items()):
        if not rel.startswith("entities/characters/") or rel.endswith(f"/{pc}.json"):
            continue
        old, new = ((before or {}).get("profile") or {}), ((c.load(rel, {}) or {}).get("profile") or {})
        stale = set(bare_label(c, old, words))
        for key, s in bare_label(c, new, words):
            if (key, s) not in stale:
                rep.error("TASTE_WORD_BARE", f"{rel} profile.{key}: «{s[:120]}» tem o rótulo do gosto sem a forma: diga o tamanho "
                                             f"pela régua ou pela proporção no corpo dela, o peso, como se move; o rótulo pode ficar ao lado "
                                             f"(rules/narration.json#portrait.grade_to_form)", rel)
    if not turn.get("narrative"):
        return
    for who, where in label_repeats(c, turn, words, attracted):
        name = ((c.character(who) or {}).get("profile") or {}).get("name") or "a mesma pessoa"
        rep.error("TASTE_WORD_REPEAT", f"o rótulo do gosto ({', '.join(words)}) para {name} {where}: uma vez por pessoa no trecho; "
                                       f"aqui, a forma dela (o peso, como se move, o que só ela tem) (rules/social.json#taste_repeat)")


_MARK_FIELDS = ("marks", "body", "appearance", "build")
_SEGMENT = re.compile(r";|\.(?!\d)")


def vague_marks(c: Campaign, prof: dict) -> list[tuple[str, str, str]]:
    """(campo, trecho, o que falta) de cada marca de pele sem tamanho pela régua ou sem cor com nome (portrait.mark_detail;
    achado don_asura 2026-11-11: «uma pinta escura no alto do seio esquerdo» virou borrão na IA de imagem). O trecho vai
    da marca até a próxima marca ou o fim da frase: a cor da pele antes dela não conta."""
    spec = _portrait(c).get("mark_detail") or {}
    if not spec.get("image"):
        return []
    img, neg, color = re.compile(spec["image"]), re.compile(spec["negated"]), re.compile(spec["color"])
    sizes = [re.compile(rx) for rx in spec.get("size") or []]
    out = []
    for key in _MARK_FIELDS:
        v = prof.get(key)
        for text in (v if isinstance(v, list) else [v]):
            for seg in _SEGMENT.split(R.fold(text or "")):
                hits = []
                for m in img.finditer(seg):
                    if neg.search(seg[:m.start()]) or (hits and re.fullmatch(r"\w+\s+de\s+", seg[hits[-1].start():m.start()])):
                        continue  # «nenhuma cicatriz»; «cicatriz de queimadura» é uma marca só
                    hits.append(m)
                for i, m in enumerate(hits):
                    win = seg[m.start():hits[i + 1].start() if i + 1 < len(hits) else len(seg)]
                    need = [w for w, ok in (("o tamanho", any(rx.search(win) for rx in sizes)), ("a cor com nome", color.search(win))) if not ok]
                    if need:
                        out.append((key, win.strip(" ,"), " e ".join(need)))
    return out


def check_mark_detail(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """MARK_VAGUE: a marca nova ou reescrita na ficha recusa; a antiga avisa quando a pessoa aparece no turno."""
    from .validate import portrait_applies

    def say(who, rows):
        return f"{who}: " + "; ".join(f"profile.{k} «{w[:80]}» sem {n}" for k, w, n in rows) + \
               ": cada marca com o tamanho em mm (ou «do tamanho de»), a cor com nome («escura» sozinha é só contraste) e o ponto " \
               "exato (rules/narration.json#portrait.mark_detail)"
    touched = set()
    for rel, before in sorted(originals.items()):
        if not rel.startswith("entities/characters/") or (before is not None and not isinstance(before, dict)):
            continue
        ch = c.load(rel, {}) or {}
        if not portrait_applies(c, ch):
            continue
        who, old = rel.rsplit("/", 1)[-1].removesuffix(".json"), (before or {}).get("profile") or {}
        if before is not None and all(old.get(k) == (ch.get("profile") or {}).get(k) for k in _MARK_FIELDS):
            continue  # o turno grava a ficha por outro motivo: conta como antiga
        touched.add(who)
        stale = set(vague_marks(c, old))
        if rows := [r for r in vague_marks(c, ch.get("profile") or {}) if r not in stale]:
            rep.error("MARK_VAGUE", say(who, rows), rel)
    for who in sorted(people_of(c, turn) - touched):
        ch = c.character(who) or {}
        if portrait_applies(c, ch) and (rows := vague_marks(c, ch.get("profile") or {})):
            rep.warn("MARK_VAGUE", say(who, rows) + f" (op set {who} profile.<campo> \"…\" --by rules)", f"entities/characters/{who}.json")


def check_portrait_touched(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """A ficha antiga que o lote toca (recado nº 38 B e C): o peito mexido passa pelas quatro perguntas (BODY_MISSING, erro) e as
    marcas mexidas pela família que domina a mesa (PORTRAIT_COMMON, aviso). A nova o _check_build já confere. Fora do turno meta,
    a ficha antiga com o peito comparado a objeto que aparece no turno também recusa: conserta-se no mesmo turno."""
    from .validate import body_missing, portrait_applies

    check_mark_detail(c, turn, rep, originals)
    pc, refused = c.meta.get("player_character"), set()
    for rel, before in sorted(originals.items()):
        if not rel.startswith("entities/characters/") or rel.endswith(f"/{pc}.json") or not isinstance(before, dict):
            continue
        ch = c.load(rel, {}) or {}
        old, new, who = before.get("profile") or {}, ch.get("profile") or {}, rel.rsplit("/", 1)[-1].removesuffix(".json")
        if new.get("build") != old.get("build") and portrait_applies(c, ch) and str(new.get("build") or "").strip() and not height_of(new):
            rep.error("PORTRAIT_HEIGHT", f"{who}: o profile.build abre com a altura em metro (\"1,68 m, …\") "
                                         f"(rules/narration.json#portrait.slots.corpo; recado nº 39 A)", rel)
        if new.get("chest") != old.get("chest") or new.get("body") != old.get("body"):
            for code, why in chest_warnings(c, who, ch):
                rep.warn(code, f"{who}: {why} (rules/narration.json#portrait.chest; recado nº 39 B)", rel)
        miss = body_missing(c, ch) if new.get("chest") != old.get("chest") else ""
        if not miss and new.get("build") != old.get("build") and (objs := chest_objects(c, new)) and body_missing(c, ch):
            miss = f"com o peito comparado a objeto ({', '.join(objs)}): a régua (cm ou mãos) e a proporção no corpo dela"
        if miss:
            refused.add(who)
            rep.error("BODY_MISSING", f"{who} {miss}: o peito pelas quatro perguntas (tamanho pela régua, cor com referência, "
                                      f"forma e relevo, o que fazem) (rules/narration.json#portrait.chest)", rel)
        if new.get("marks") != old.get("marks") and portrait_applies(c, ch):
            for why in common_warnings(c, who, ch):
                rep.warn("PORTRAIT_COMMON", f"{who}: {why}; varie, de outra família: {least_used(c, skip=who)} "
                                            f"(rules/narration.json#portrait.trait_families)", rel)
    if str((turn.get("intent") or {}).get("type") or "").startswith("meta."):
        return  # o turno de mesa conserta a ficha; não cobra
    refused |= {rel.rsplit("/", 1)[-1].removesuffix(".json") for rel, before in originals.items() if before is None}  # a nova: _check_build
    for who in sorted(people_of(c, turn) - refused - {pc}):  # a ficha antiga com objeto não entra em turno (achado don_asura T000003)
        ch = c.character(who) or {}
        if (objs := chest_objects(c, ch.get("profile") or {})) and body_missing(c, ch):
            rep.error("BODY_MISSING", f"{who} aparece com o peito comparado a objeto ({', '.join(objs)}): reescreva neste turno o "
                                      f"profile.chest e a frase do peito do build pela régua (cm ou mãos) e pela proporção no corpo "
                                      f"dela (op set {who} profile.chest.size \"…\" --by rules) (rules/narration.json#portrait.chest.her_body)",
                      f"entities/characters/{who}.json")


# ---------------------------------------------------------------- a prosa reescreve a cada cena (recado nº 40 B)
def _grams(text: str, n: int) -> set[tuple]:
    # o plural dobrado dos dois lados: «mais escuros que as aréolas» da ficha pegava 1 trecho na prosa da Mila (don T000069).
    # Medido em 240 turnos das duas mesas: +1 recusa, a Anke do dante T000249, cópia de verdade; nenhuma da língua comum
    w = [x[:-1] if x.endswith("s") and len(x) > 1 else x for x in re.findall(r"[a-z0-9]+", R.fold(text or ""))]
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def _body_split(c: Campaign, turn: dict) -> tuple[dict[str, list[str]], list[str]]:
    """As frases do corpo (portrait.copy.body: seio, peito, aréola…) de cada pessoa do turno, fora das linhas de procedência,
    e todas as do turno. A frase é de quem foi nomeado por último antes dela, até a janela (window) ou o nome de outra
    pessoa. shortcut: a descrição que vem antes do nome fica com quem foi nomeado antes (a Magda do T000259 cai na Pernida);
    se isso esconder cópia, ancorar também pelo «uma mulher» da apresentação."""
    from .narration import _prose
    from .validate import portrait_applies

    spec = _portrait(c).get("copy") or {}
    body, win = re.compile(spec.get("body") or r"(?!)"), int(spec.get("window") or 0)
    text = R.fold("\n\n".join(_prose(turn.get("narrative") or "")))
    people = {w: ch for w in people_of(c, turn) if (ch := c.character(w)) and portrait_applies(c, ch)}
    marks = sorted((m.start(), w) for w, ch in people.items() for n in _names(ch) for m in re.finditer(rf"\b{re.escape(n)}\b", text))

    def split(chunk: str) -> list[str]:
        return [x for x in re.split(r"(?<=[.;:!?])\s+", chunk) if body.search(x)]

    out: dict[str, list[str]] = {}
    for k, (at, w) in enumerate(marks):
        end = next((p for p, o in marks[k + 1:] if o != w), len(text))
        out.setdefault(w, []).extend(x for x in split(text[at:min(end, at + win)]) if x not in out.get(w, []))
    return out, split(text)


def _past_appearances(c: Campaign, turn: dict, who: str, n: int, scan: int) -> list[dict]:
    """As n últimas aparições narradas dela antes deste turno. A cena desfeita por um meta.retcon logo depois não conta:
    o turno refeito a repete de propósito (dante T000130→T000132 e T000228→T000230, klein T000093→T000095).
    shortcut: qualquer meta.retcon logo depois desconta a cena; se um retcon que não refaz vier a esconder repetição, ler o motivo."""
    names = [r for r in sorted(c.listdir("turns")) if r < f"turns/{turn.get('turn')}.json"][-(scan + 1):]  # só os de antes
    loaded = [c.load(r) for r in names]
    out = []
    for k in range(len(loaded) - 1, -1, -1):
        t = loaded[k]
        nxt = loaded[k + 1] if k + 1 < len(loaded) else {}
        if t.get("status") != "applied" or not t.get("narrative") or str((t.get("intent") or {}).get("type") or "").startswith("meta."):
            continue
        if str((nxt.get("intent") or {}).get("type") or "").startswith("meta.retcon"):
            continue
        if who in people_of(c, t):
            out.append(t)
            if len(out) >= n:
                break
    return out


def copy_hits(c: Campaign, turn: dict) -> list[tuple[str, str]]:
    """(pessoa, motivo) do PORTRAIT_COPY: as frases do corpo dela na prosa com refuse_at+ trechos de gram palavras iguais
    à ficha (build, body, chest) ou às frases do corpo dela nas últimas aparições, ou com a régua (cm, mm). Medido nas duas
    mesas (1.122 janelas): a língua dá de 0 a 4 trechos; a cópia e a repetição, de 6 a 15. A cópia da ficha olha todas as
    frases do corpo do turno, porque a apresentação vem antes do nome (a Liesel do T000259): 5 trechos da ficha dela são dela."""
    from .validate import portrait_applies

    spec = _portrait(c).get("copy") or {}
    n, limit = int(spec.get("gram") or 5), int(spec.get("refuse_at") or 0)
    if not limit or not turn.get("narrative"):
        return []
    ruler, out = re.compile(spec.get("ruler") or r"(?!)"), []
    mine_all, every = _body_split(c, turn)
    seen = set().union(set(), *(_grams(x, n) for x in every))
    for who in sorted(people_of(c, turn)):
        ch = c.character(who) or {}
        if not portrait_applies(c, ch):
            continue
        prof = ch.get("profile") or {}
        sheet = _grams(" ".join([str(prof.get("build") or ""), str(prof.get("body") or "")] + [str(v or "") for v in _chest(prof).values()]), n)
        if len(seen & sheet) >= limit:
            out.append((who, f"{len(seen & sheet)} trechos de {n} palavras iguais à ficha"))
        mine = set().union(set(), *(_grams(x, n) for x in mine_all.get(who, [])))
        for t in _past_appearances(c, turn, who, int(spec.get("appearances") or 0), int(spec.get("scan_turns") or 0)) if mine else []:
            got = mine & set().union(set(), *(_grams(x, n) for x in _body_split(c, t)[0].get(who, [])))
            if len(got) >= limit:
                out.append((who, f"{len(got)} trechos de {n} palavras iguais ao corpo dela no {t['turn']}"))
                break
    if num := next((x for x in every if ruler.search(x)), None):  # a régua vale para o turno: a frase pode vir antes do nome
        out.append(("", f"a régua da ficha na prosa («{num[:80]}»)"))
    return out


def check_copy(c: Campaign, turn: dict, rep: Report) -> None:
    """A prosa reescreve o corpo a cada cena (rules/narration.json#portrait.copy e .reappearance; recado nº 40 B)."""
    for who, why in copy_hits(c, turn):
        name = ((c.character(who) or {}).get("profile") or {}).get("name") or who or "a prosa"
        rep.error("PORTRAIT_COPY", f"{name}: {why}: o corpo pela luz, pela roupa, pelo gesto e pelo olhar desta cena, sem "
                                   f"copiar a ficha nem a última cena, e sem a régua (rules/narration.json#portrait.reappearance)")
