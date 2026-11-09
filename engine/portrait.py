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


HEIGHT = re.compile(r"\b\d[,.]\d{1,2}\s?m\b")


def height_of(prof: dict) -> str | None:
    """A altura em metro do profile.build ('1,68 m'), ou None (recado nº 39 A: 16 de 43 fichas adultas da dante sem ela)."""
    m = HEIGHT.search(str(prof.get("build") or ""))
    return m.group(0) if m else None


def compared(c: Campaign, text) -> bool:
    """O tamanho com comparação: 'do tamanho de', 'maior que', a medida, a mão que enche (portrait.comparison)."""
    t = R.fold(text or "")
    return any(re.search(rx, t) for rx in _portrait(c).get("comparison") or [])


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
    return (f"com profile.chest.{' e .'.join(loose)} sem comparação (do tamanho de quê; a medida, ou os menos usados na mesa: "
            f"{least_objects(c)})") if loose else ""  # sem molde fixo: o «do tamanho de» virava a mão de todas (recado nº 39 B)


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
    if not share or not marks or total < max(need, 1):
        return []
    out = []
    text = R.fold(" ".join(marks) + " " + str((ch.get("profile") or {}).get("body") or ""))
    for i in spec.get("images") or []:
        if i in text and img[i] / total > share:
            out.append(f"«{i}» já está em {img[i]} de {total} fichas com marcas")
    fams = [mark_families(c, m) for m in marks]
    if all(fams) and all(fam[k] / total > share for f in fams for k in f):
        hot = sorted({k for f in fams for k in f}, key=lambda k: -fam[k])
        out.append(FAMILY_WARNING + " (" + ", ".join(f"{k.replace('_', ' ')} {fam[k]}/{total}" for k in hot) + ")")
    return out


# ---------------------------------------------------------------- a comparação do peito (recado nº 39 B)
def _chest(prof: dict) -> dict:
    return prof.get("chest") if isinstance(prof.get("chest"), dict) else {}


def chest_objects(c: Campaign, prof: dict) -> set[str]:
    """Os objetos da comparação no chest.size e no chest.areolae (portrait.chest.objects: a mão, o copo, a moeda…)."""
    text = R.fold(f"{_chest(prof).get('size') or ''} {_chest(prof).get('areolae') or ''}")
    return {o for o in (_portrait(c).get("chest") or {}).get("objects") or [] if re.search(rf"\b{re.escape(o)}", text)}


def least_objects(c: Campaign, n: int = 2, skip: str | None = None) -> str:
    """Os n objetos de comparação menos usados nos peitos da mesa: a sugestão do BODY_MISSING em vez de um molde fixo."""
    used = Counter(o for cid, ch in c.characters().items() if cid != skip for o in chest_objects(c, ch.get("profile") or {}))
    objs = list((_portrait(c).get("chest") or {}).get("objects") or [])
    return ", ".join(f"«{o}» ({used[o]})" for o in sorted(objs, key=lambda o: (used[o], objs.index(o)))[:n])


CMP_PHRASE = re.compile(r"\b(?:como|cor de|tamanho de|largura de|feito|que nem)\s+(?=((?:[a-z]+ ?){1,4}))")  # sem consumir
GLUE = {"uma", "um", "os", "as", "de", "do", "da", "dos", "das", "que", "bem", "mais", "muito", "num", "numa",
        "ponta", "lado", "borda", "meio"}  # shortcut: lista curta de palavras de liga e de corpo; crescer se o aviso der falso


def office_words(prof: dict) -> set[str]:
    """Palavra da comparação do chest ou do body que também está nas marks da mesma ficha (recado nº 39 B3: a aréola da
    curtidora 'como casca de carvalho', a da vendedora de cebola 'como casca de cebola roxa')."""
    src = R.fold("; ".join([str(v or "") for v in _chest(prof).values()] + [str(prof.get("body") or "")]))
    words = {w for ph in CMP_PHRASE.findall(src) for w in ph.split() if len(w) >= 3 and w not in GLUE}
    return words & set(re.findall(r"[a-z]{3,}", R.fold(" ".join(m for m in prof.get("marks") or [] if isinstance(m, str)))))


def chest_warnings(c: Campaign, cid: str, ch: dict) -> list[tuple[str, str]]:
    """(código, motivo) do peito da ficha nova ou tocada: o objeto que já está em mais de common_share das fichas com chest
    (variar, não proibir; o autor: «pode usar isso, mas tá começando a usar em todas») e a comparação pelo ofício."""
    spec = _portrait(c).get("trait_families") or {}
    share, need = float(spec.get("common_share") or 0), int(spec.get("min_sheets") or 0)
    prof = ch.get("profile") or {}
    out = []
    sheets = [x for k, x in c.characters().items() if k != cid and _chest(x.get("profile") or {})]
    if share and sheets and len(sheets) + 1 >= max(need, 1):  # a mesa com a própria ficha
        for o in sorted(chest_objects(c, prof)):
            n = sum(1 for x in sheets if o in chest_objects(c, x.get("profile") or {}))
            if n / len(sheets) > share:
                out.append(("CHEST_COMPARISON_COMMON", f"a comparação «{o}» já está em {n} de {len(sheets)} peitos da mesa; varie: "
                                                       f"{least_objects(c, skip=cid)}"))
    if hit := office_words(prof):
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
                rep.error("TASTE_WORD_BARE", f"{rel} profile.{key}: «{s[:120]}» tem o rótulo do gosto sem a forma: diga o tamanho com "
                                             f"comparação (do tamanho de quê), o peso, como se move; o rótulo pode ficar ao lado "
                                             f"(rules/narration.json#portrait.grade_to_form)", rel)
    if not turn.get("narrative"):
        return
    for who, where in label_repeats(c, turn, words, attracted):
        name = ((c.character(who) or {}).get("profile") or {}).get("name") or "a mesma pessoa"
        rep.error("TASTE_WORD_REPEAT", f"o rótulo do gosto ({', '.join(words)}) para {name} {where}: uma vez por pessoa no trecho; "
                                       f"aqui, a forma dela (o peso, como se move, o que só ela tem) (rules/social.json#taste_repeat)")


def check_portrait_touched(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """A ficha antiga que o lote toca (recado nº 38 B e C): o peito mexido passa pelas quatro perguntas (BODY_MISSING, erro) e as
    marcas mexidas pela família que domina a mesa (PORTRAIT_COMMON, aviso). A nova o _check_build já confere."""
    from .validate import body_missing, portrait_applies

    pc = c.meta.get("player_character")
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
        if new.get("chest") != old.get("chest") and (miss := body_missing(c, ch)):
            rep.error("BODY_MISSING", f"{who} {miss}: o peito pelas quatro perguntas (tamanho com comparação, cor com referência, "
                                      f"forma e relevo, o que fazem) (rules/narration.json#portrait.chest)", rel)
        if new.get("marks") != old.get("marks") and portrait_applies(c, ch):
            for why in common_warnings(c, who, ch):
                rep.warn("PORTRAIT_COMMON", f"{who}: {why}; varie, de outra família: {least_used(c, skip=who)} "
                                            f"(rules/narration.json#portrait.trait_families)", rel)
