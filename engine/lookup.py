"""O caminho do GM: achar a regra (`engine rules`) e o estado (`engine find`) sem ler código nem narração antiga.

Medição e decisão do autor (2026-10-28): 156 regras lidas por `python3 -c json.load`, 88 leituras
do código-fonte em 186 turnos; 26 de 34 códigos de recusa já explicados num doc que a mensagem não dizia.
Agnóstico: lê os docs de regra do projeto (gm/, agents/, skills, AGENTS.md) e os do universo (policies/, rules/*.json,
o índice de situações rules/index.json); nada aqui cita um universo ou uma campanha.
"""

from __future__ import annotations

from .calendar import year_text

import json
import math
import os
import re
from pathlib import Path

from . import calendar as cal_mod
from .paths import repo_root
from .rules import fold

# `arquivo.md §N`, `arquivo.md`, "Título", `arquivo.json#a.b`, `arquivo.py#nome`, `pasta/arquivo.md`.
# `<árvore>:arquivo` (commit, outro projeto) é de fora e não se confere.
POINTER = re.compile(r"(?<![\w:/.<>*-])`?((?:[\w.-]+/)*[\w-]+\.(?:md|json|py))`?"
                     r"(?:#([A-Za-z_][\w.-]*\w)|\s*§\s*([0-9]+(?:-[A-Z0-9]+)?)|,?\s+\"([^\"\n]{3,60})\")?")
CODE = re.compile(r"[A-Z][A-Z0-9]+(?:_[A-Z0-9]+)+")
# arquivo do estado de uma campanha (o formato é o docs/state_format.md; a chave depende do jogo)
STATE = re.compile(r"^(campaign|scene|threads|encounter)\.json$|^(world|agent_state|entities|knowledge|events|memory|turns|quests|relationships|dice)/")
_DIRS: dict = {}  # pastas por raiz (RPG_ROOT muda entre testes): achá-las a cada ponteiro custava segundos na varredura
HEAD = re.compile(r"^(#+)\s+(.+?)\s*$", re.M)
NUMBER = re.compile(r"^(?:§\s*)?([0-9]+(?:-[A-Z0-9]+)?)(?=[.\s:)—–-]|$)")


def project_root() -> Path:
    """Onde estão gm/, agents/ e as skills: a raiz de dados (RPG_ROOT) ou, numa cópia sem eles, a do código."""
    key = ("project", os.environ.get("RPG_ROOT"))
    if key not in _DIRS:
        _DIRS[key] = next((r for r in (repo_root(), Path(__file__).resolve().parent.parent) if (r / "AGENTS.md").exists()),
                          repo_root())
    return _DIRS[key]


def _universes(uid: str | None) -> list[Path]:
    key = (os.environ.get("RPG_ROOT"), uid)
    if key not in _DIRS:
        _DIRS[key] = sorted(p for p in (repo_root() / "universes").glob(uid or "*") if (p / "universe.json").exists())
    return _DIRS[key]


def _rules_dir(u: Path) -> Path:
    if u not in _DIRS:
        _DIRS[u] = u / json.loads((u / "universe.json").read_text(encoding="utf-8")).get("rules_dir", "rules")
    return _DIRS[u]


def _policies(u: Path) -> list[Path]:
    """As políticas do universo: as dele (policies/) e as que o universe.json#policies aponta (o SL e o Naruto herdam as do
    MT; leva 331: a busca de regra não achava condução nenhuma numa mesa deles)."""
    own = sorted((u / "policies").glob("*.md"))
    named = json.loads((u / "universe.json").read_text(encoding="utf-8")).get("policies") or {}
    return own + [p for p in ((u / f).resolve() for f in named.values()) if p.exists() and p not in own]


def rule_docs(uid: str | None = None) -> list[Path]:
    """Os docs que o GM lê, na ordem de quem explica primeiro (protocolo, política, skill, papel, contrato, formato)."""
    root = project_root()
    docs = [*sorted(root.glob("gm/*.md")), *[p for u in _universes(uid) for p in _policies(u)],
            *sorted(root.glob(".agents/skills/*/SKILL.md")), *sorted(root.glob("agents/*.md")), root / "AGENTS.md",
            root / "docs/state_format.md", root / "engine/README.md"]
    return list(dict.fromkeys(p for p in docs if p.exists()))


def _base_rules() -> Path:
    """A camada base (Demiurgus T-017): regra do engine que todo universo herda; não é universo."""
    return repo_root() / "universes" / "_base" / "rules"


def rule_jsons(uid: str | None = None) -> list[Path]:
    return [p for u in _universes(uid) for p in sorted(_rules_dir(u).glob("*.json"))] + sorted(_base_rules().glob("*.json"))


def rel(p: Path) -> str:
    for base in (project_root(), repo_root()):
        try:
            return p.resolve().relative_to(base.resolve()).as_posix()
        except ValueError:
            continue
    return p.as_posix()


# ---------------------------------------------------------------- resolver um ponteiro
def _campaign_of(p: Path | None) -> Path | None:
    if p not in _DIRS:
        _DIRS[p] = next((d for d in (p.parents if p else []) if (d / "campaign.json").exists()), None)
    return _DIRS[p]


def candidates(ref: str, base: Path | None = None) -> list[Path]:
    ref = re.sub(r"^(\./|\.\./)+", "", ref)
    dirs = [project_root(), repo_root(), base.parent if base else None, _campaign_of(base)]
    for u in _universes(None):
        dirs += [u, _rules_dir(u)]
    dirs += [_base_rules().parent, _base_rules()]
    hits = [Path(os.path.normpath(d / ref)) for d in dirs if d and (d / ref).is_file()]
    if not hits and "/" not in ref:  # `narration.md §6`: o nome basta quando é único entre os docs e regras (ou na mesa)
        hits = [p for p in [*rule_docs(), *rule_jsons()] if p.name == ref] or             list(_campaign_of(base).rglob(ref) if _campaign_of(base) else [])
    return list(dict.fromkeys(hits))


def _walk(node, segs):
    for s in segs:
        if isinstance(node, dict) and s in node:
            node = node[s]
        elif isinstance(node, list):
            node = next((x for x in node if isinstance(x, dict) and s in (x.get("id"), x.get("key"), x.get("name"))), None)
            if node is None:
                return None
        else:
            return None
    return node


def json_at(data, path: str) -> tuple[str, object] | None:
    """Bloco pelo caminho; o ponteiro curto (`origins.json#heritage.x` para `origins.heritage.x`) acha a primeira chave
    em qualquer fundura. Devolve o caminho inteiro."""
    segs = path.split(".")
    hit = _walk(data, segs)
    if hit is not None:
        return path, hit
    queue = [((), data)]
    while queue:
        trail, node = queue.pop(0)
        items = node.items() if isinstance(node, dict) else \
            [(x.get("id"), x) for x in node if isinstance(x, dict)] if isinstance(node, list) else []
        for k, v in items:
            if k is None:
                continue
            t = (*trail, str(k))
            if k == segs[0] and (hit := _walk(v, segs[1:])) is not None:
                return ".".join((*t, *segs[1:])), hit
            if isinstance(v, (dict, list)) and len(t) < 6:
                queue.append((t, v))
    return None


def md_sections(text: str) -> list[dict]:
    """Seções com o rótulo de ponteiro: o número da seção numerada mais próxima acima (§N) ou o título entre aspas."""
    heads = list(HEAD.finditer(text))
    out, stack = [], []
    for i, m in enumerate(heads):
        level, title = len(m.group(1)), m.group(2).strip("# ")
        stack = [s for s in stack if s[0] < level] + [(level, title)]
        num = next((n.group(1) for _, t in reversed(stack) if (n := NUMBER.match(t))), None)
        end = next((h.start() for h in heads[i + 1:] if len(h.group(1)) <= level), len(text))
        out.append({"level": level, "title": title, "number": NUMBER.match(title).group(1) if NUMBER.match(title) else None,
                    "label": f"§{num}" if num else f"\"{title}\"", "start": m.start(), "end": end,
                    "body": text[m.end():end].strip()})
    return out


def md_at(text: str, sec: str) -> dict | None:
    """Seção `§N` (pelo número), por um pedaço do título ou pelo rótulo em negrito de um parágrafo (`**Marca, não
    bordão.**`), que vem com o rótulo da seção em que está."""
    secs = md_sections(text)
    hit = next((s for s in secs if s["number"] and s["number"].lower() == sec.lower()), None) or \
        next((s for s in secs if fold(sec) in fold(s["title"])), None)
    if hit or sec[:1].isdigit():
        return hit
    m = re.search(rf"\*\*{re.escape(sec)}", text, re.I)
    if not m:
        return None
    end = text.find("\n\n", m.end())
    sec_in = next((s for s in reversed(secs) if s["start"] <= m.start()), None)
    return {"level": 9, "title": sec, "number": None, "label": f"{sec_in['label'] if sec_in else ''} \"{sec}\"".strip(),
            "start": m.start(), "end": end, "body": text[text.rfind("\n", 0, m.start()) + 1:end if end > 0 else None].strip()}


def _rule_block(name: str, key: str, uid: str | None) -> tuple[Path, object] | None:
    """`rules/<nome>.json#chave` nas regras FUNDIDAS de um universo por vez (base → extends → universo; Demiurgus T-017):
    o da mesa quando se sabe, senão um por um na ordem do nome (o MT primeiro). O arquivo citado é a camada onde a chave
    de topo mora; um mundo nunca resolve o ponteiro no bloco parcial do outro."""
    from .errors import EngineError
    from .universe import get_universe

    for up in _universes(uid):
        u = get_universe(up.name)
        try:
            found = json_at(u.rules(name), key)
        except EngineError:
            continue
        if found is None:
            continue
        top = found[0].split(".")[0]
        for d in reversed(u.rule_dirs()):
            f = d / f"{name}.json"
            if f.exists() and top in json.loads(f.read_text(encoding="utf-8")):
                return f, found
    return None


def resolve(ref: str, key: str | None = None, sec: str | None = None, base: Path | None = None,
            uid: str | None = None) -> tuple[Path, object] | str:
    """Ponteiro → (arquivo, bloco ou seção) ou o motivo de não resolver."""
    rule = re.fullmatch(r"rules/([\w-]+)\.json", ref)
    if rule and key and (got := _rule_block(rule.group(1), key, uid)):
        return got
    files = candidates(ref, base)
    if not files:
        return "arquivo não existe"
    for f in files:
        if sec and f.suffix == ".md":
            if (hit := md_at(f.read_text(encoding="utf-8"), sec)) is not None:
                return f, hit
        elif key and f.suffix == ".json":
            try:
                found = json_at(json.loads(f.read_text(encoding="utf-8")), key)
            except json.JSONDecodeError:
                return "JSON inválido"
            if found is not None:
                return f, found
        elif key and f.suffix == ".py":
            if re.search(rf"^\s*(?:def|class)\s+{re.escape(key.split('.')[0])}\b|^{re.escape(key)}\s*=", f.read_text(encoding="utf-8"), re.M):
                return f, key
        elif not key and not sec:
            return f, None
    return f"seção §{sec} não existe" if sec else f"chave #{key} não existe" if files[0].suffix == ".json" else f"#{key} não existe"


def _strings(node, path=()):
    """Textos de um JSON de regra que o GM lê (`source` é proveniência: SM, outro RPG, commit; não é caminho)."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k != "source":
                yield from _strings(v, (*path, str(k)))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _strings(v, (*path, str(v.get("id")) if isinstance(v, dict) and v.get("id") else str(i)))
    elif isinstance(node, str):
        yield ".".join(path), node


def _local_dir(first: str, base: Path) -> bool:
    dirs = [project_root(), repo_root(), base.parent, _campaign_of(base), *_universes(None)]
    return first in (".", "..") or any(d and (d / first).is_dir() for d in dirs)


def broken_pointers(path: Path) -> list[tuple[int, str, str]]:
    """(linha, ponteiro, motivo) de cada ponteiro que não resolve num doc, num JSON de regra ou num .py."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        lines = [(f"#{p}", s) for p, s in _strings(json.loads(text))]
    else:
        lines = list(enumerate(text.splitlines(), 1))
    state_doc = (project_root() / "docs/state_format.md")
    state_text = state_doc.read_text(encoding="utf-8") if state_doc.exists() else ""
    bad = []
    for ln, line in lines:
        for m in POINTER.finditer(line):
            ref, key, sec, title = m.groups()
            sec = sec or (title if ref.endswith(".md") else None)  # `arquivo.md`, "Título da seção"
            if "/" not in ref and not key and not sec:
                continue  # nome solto ("SKILL.md") é prosa
            if "/" in ref and not _local_dir(ref.split("/")[0], path):
                continue  # shortcut: pasta que não existe aqui é outro projeto (o RPG do autor citado como fonte); erro de digitação na pasta passa
            shown = ref + (f"#{key}" if key else f" §{sec}" if sec and not title else f" \"{title}\"" if title else "")
            if STATE.search(ref):  # na mesa, o arquivo dela; num doc de regra, o formato documentado
                camp = _campaign_of(path)
                if not (camp and (camp / ref).exists()) and Path(ref).name not in state_text:
                    bad.append((ln, shown, "arquivo de estado fora do docs/state_format.md"))
                continue
            got = resolve(ref, key, sec, path)
            if isinstance(got, str):
                bad.append((ln, shown, got))
    return bad


# ---------------------------------------------------------------- onde um código do engine é explicado
def explained_at(code: str, uid: str | None = None, limit: int = 4) -> list[tuple[str, str]]:
    """(ponteiro, linha) dos docs e regras que citam o código, na ordem de quem explica primeiro."""
    word = re.compile(rf"(?<![A-Z0-9_]){re.escape(code)}(?![A-Z0-9_])")
    out: list[tuple[str, str]] = []

    def around(s: str, m) -> str:
        return ("…" if m.start() > 110 else "") + s[max(0, m.start() - 110):m.end() + 110].strip()

    def from_doc(doc):
        text = doc.read_text(encoding="utf-8")
        secs = md_sections(text)
        for m in word.finditer(text):
            sec = next((s for s in reversed(secs) if s["start"] <= m.start()), None)
            a, b = text.rfind("\n", 0, m.start()) + 1, text.find("\n", m.end())
            line = text[a:b if b > 0 else None]
            ptr = f"{rel(doc)} {sec['label']}" if sec else rel(doc)
            if all(p != ptr for p, _ in out):
                out.append((ptr, around(line, word.search(line))))

    docs = rule_docs(uid)
    dev = [d for d in docs if d.name in ("state_format.md", "README.md") and d.parent.name in ("docs", "engine")]
    for doc in [d for d in docs if d not in dev]:  # o protocolo e a política, depois a tabela, por último o formato
        from_doc(doc)
    for f in rule_jsons(uid):
        for p, s in _strings(json.loads(f.read_text(encoding="utf-8"))):
            if (m := word.search(s)):
                out.append((f"{rel(f)}#{p}", around(s, m)))
                break
    for doc in dev:
        from_doc(doc)
    return out[:limit]


def see_for(error: dict, uid: str | None = None) -> str:
    """📚 de uma recusa: o doc que explica o código, se a mensagem ainda não aponta uma regra; com a mesa, só o universo
    dela e a base (uma recusa no Naruto não aponta a regra do Solo Leveling)."""
    msg = error.get("message") or ""
    if not error.get("code") or re.search(r"\.json#|\.md\b", msg):  # "SM §34" é fonte, não caminho
        return ""
    hits = explained_at(error["code"], uid, limit=1)
    return hits[0][0] if hits else ""


def rule_gist(error: dict, width: int = 320) -> str:
    """📚 de uma recusa que cita `x.json#chave`: o como/regra do bloco na própria mensagem. O Mestre abriu JSON de regra à
    mão 544 vezes em 46 sessões de jogo e usou o `engine rules` 48 (leva 109): a corrente parava no ponteiro."""
    m = re.search(r"([\w/.-]+\.json)#([A-Za-z_][\w.-]*\w)", error.get("message") or "")
    if not m:
        return ""
    ref = m.group(1) if "/" in m.group(1) else f"rules/{m.group(1)}"
    got = resolve(ref, m.group(2))
    if isinstance(got, str):
        return ""
    node = got[1][1] if isinstance(got[1], tuple) else got[1]
    text = next((node[k] for k in ("how", "rule", "what", "when") if isinstance(node, dict) and isinstance(node.get(k), str)),
                node if isinstance(node, str) else "")
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return f"{m.group(1)}#{m.group(2)}: " + (text if len(text) <= width else text[:width - 1] + "…")


# ---------------------------------------------------------------- busca por assunto
STOP = set("que com sem para por uma umas uns num numa dos das nos nas como mais quando onde quem tem ser foi ele ela "
           "eles elas isso esse essa este esta todo toda sobre entre pelo pela qual seu sua".split())


STEM = 4  # prefixo que casa flexão ("rolagem"/"rolar" não; "treina"/"treino" sim): medido em arquivo/playtest:dev/playtest/caminho_do_gm/replay.py


def _terms(text: str) -> list[str]:
    return [t[:STEM] for t in re.findall(r"[a-z0-9_]{3,}|\d{2}", fold(text)) if t not in STOP]


def _flat(x) -> str:
    if isinstance(x, dict):
        return " ".join(f"{k} {_flat(v)}" for k, v in x.items() if k != "source")
    if isinstance(x, list):
        return " ".join(_flat(v) for v in x)
    return str(x)


def _preview(node) -> str:
    if isinstance(node, dict):
        for k in ("rule", "what", "when", "how", "note"):
            if isinstance(node.get(k), str):
                return node[k]
    return _flat(node)


_UNITS: dict = {}


def _units(uid: str | None) -> list[tuple[str, list, list, str]]:
    """(ponteiro, termos do título, termos do corpo, prévia) de cada bloco de regra (até 4 níveis) e seção de doc."""
    if uid in _UNITS:
        return _UNITS[uid]
    units = []
    for f in rule_jsons(uid):
        if f.name == "index.json":
            continue

        def walk(node, path):
            for k, v in node.items():
                if k in ("source", "note") or not isinstance(v, (dict, list)):
                    continue
                p = (*path, k)
                units.append((f"{rel(f)}#{'.'.join(p)}", _terms(" ".join(p)), _terms(_flat(v)), _preview(v)))
                if isinstance(v, dict) and len(p) < 4:
                    walk(v, p)
        walk(json.loads(f.read_text(encoding="utf-8")), ())
    for doc in rule_docs(uid):
        for s in md_sections(doc.read_text(encoding="utf-8")):
            units.append((f"{rel(doc)} {s['label']}" if s["number"] else f"{rel(doc)} \"{s['title']}\"",
                          _terms(s["title"]), _terms(s["body"]), s["body"].split("\n", 1)[0]))
    _UNITS[uid] = units
    return units


def index_entries(uid: str | None = None) -> list[dict]:
    """O índice de situações do universo (`rules/index.json#situations`): palavras do GM → ponteiros."""
    out = []
    for p in [*(_rules_dir(u) / "index.json" for u in _universes(uid)), _base_rules() / "index.json"]:
        if p.exists():
            seen = {e.get("when") for e in out}
            out += [e for e in json.loads(p.read_text(encoding="utf-8")).get("situations", []) if e.get("when") not in seen]
    return out


def _fold_keep(text: str) -> str:
    """fold() sem o strip, caractere a caractere: o índice no texto dobrado é o do original (o trecho sai do original)."""
    return "".join((fold(ch) or (" " if ch.isspace() else "?"))[:1] for ch in str(text))  # "…" dobra em "...": 1 por 1


def _phrase_score(phrase: str, text_f: str, glued: str) -> int:
    """Uma frase do `when` no texto: inteira (com ou sem espaço: "Qual Kreis" = "Qualkreis", a palavra comum "qual" não
    some), flexão de até 3 letras. Nome próprio (a frase escrita com maiúscula) vale 2, basta sozinho; palavra comum, 1."""
    words = re.findall(r"[a-z0-9]+", fold(phrase))
    if not words or len("".join(words)) < 4:
        return 0
    pat = r"(?<![a-z0-9])" + r"\W*".join(map(re.escape, words)) + r"[a-z]{0,3}(?![a-z0-9])"
    found = re.search(pat, text_f) or (len(words) > 1 and "".join(words) in glued)
    return (2 if phrase.strip()[:1].isupper() else 1) if found else 0


def table_entries(c) -> list[dict]:
    p = c.path("gm") / "index.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("situations", []) if p.is_file() else []
    except ValueError:
        return []  # o validate acusa o JSON quebrado; o turn new não para por ele


def table_score(entry: dict, text: str) -> int:
    """As frases do `when` no texto, somadas. Por palavra solta, o radical comum ("rei", "alma", "poder") acendia o
    cartão do Auswählen em 21 de 173 falas da dante sem o assunto; por frase, nenhuma (leva 109)."""
    text_f = fold(text)
    glued = re.sub(r"[^a-z0-9]", "", text_f)
    return sum(_phrase_score(ph, text_f, glued) for ph in str(entry.get("when", "")).split(","))


def canon_cast(c, text: str) -> dict[str, list[dict]]:
    """Nome da organização da obra que o texto cita -> os personagens da obra dela ainda sem ficha na mesa (canon_ref).
    O personagem da obra citado pelo nome entra na própria organização, ou em '' (DEV-20261203-SL-36)."""
    from .canon import ORG_TYPES, _kind, canon_in_text, canon_members

    u = c.universe
    have = {ch.get("canon_ref") for ch in c.characters().values() if isinstance(ch, dict)}
    out: dict[str, list[dict]] = {}
    for cid, _cn in canon_in_text(u, text):
        rec = u.canon_get(cid)
        if _kind(rec) in ORG_TYPES:
            free = [m for m in canon_members(u, cid) if m["id"] not in have]
            if free:
                out[rec.get("name") or cid] = free
        elif cid not in have:
            out.setdefault("", []).append(rec)
    return out


def canon_cast_line(c, now: str, prev: str) -> str | None:
    """A linha 📎 dos da obra que o assunto chama (o que o turno anterior já mostrou não volta)."""
    shown = {m["id"] for ms in canon_cast(c, prev).values() for m in ms}
    parts = []
    for org, members in canon_cast(c, now).items():
        fresh = [f"{m.get('name')} ({m['id']}: {str(m.get('summary') or '')[:90]})" for m in members if m["id"] not in shown]
        if fresh:
            parts.append((f"{org}: " if org else "") + "; ".join(fresh))
    if not parts:
        return None
    return ("📎 Da obra, sem ficha na mesa (quem faz o papel é ele; nomeado criado só onde a obra não tem quem faça; ficha "
            "pelo canon_ref, gm/canon_and_sources.md): " + " · ".join(parts))


def table_hits(c, text: str, n: int = 2) -> list[dict]:
    """O material desta mesa que o assunto toca (`campaigns/<c>/gm/index.json#situations`, a forma do rules/index.json):
    um nome próprio do `when`, ou 2+ frases ou palavras dele, no texto. Só por palavra, "Qual Kreis" (o "qual" é palavra
    comum) e um nome sozinho ("Pernida, traga o núcleo") não chegavam ao Mestre (dante, leva 109)."""
    hits = [(table_score(e, text), e) for e in table_entries(c)]
    return [e for k, e in sorted(hits, key=lambda x: -x[0]) if k >= 2][:n]


def table_due(c, turn: dict) -> list[str]:
    """A entrega que o material da mesa promete (situations[].delivers: [{"target": <id>, "path": <lista>, "id": <item>}]) e
    que o turno não deu, quando o próprio turno (resolução, decisões, eventos) toca o assunto. O 📎 só lia a fala do jogador, e
    a análise da carcaça veio da iniciativa do Sábio (don_asura T000108, TNS-20261114-01)."""
    text = " ".join([str(turn.get("resolution") or "")] + [str(d.get("decision") or "") for d in turn.get("npc_decisions") or []]
                    + [str(e.get("summary") or "") for e in turn.get("events") or []])
    out = []
    for e in table_entries(c):
        if not e.get("delivers") or table_score(e, text) < 2:
            continue
        for d in e["delivers"]:
            doc = c.load(c.character_path(d["target"]), {}) if d.get("target") else {}
            node = doc
            for key in str(d.get("path") or "").split("."):
                node = node.get(key) if isinstance(node, dict) else None
            if not any(isinstance(x, dict) and x.get("id") == d.get("id") for x in node or []):
                out.append(f"{d.get('target')} {d.get('path')} sem '{d.get('id')}': {e.get('card') or e.get('note') or e.get('see')}")
    return out


def seed_hit(c, text: str, pc: dict | None) -> dict | None:
    """A semente de atividade que a fala toca (rules/seeds.json; leva E, SIM-20261113-01): 2+ frases do when, e só com os
    meios do PC (needs_mechanic num traço dele). Uma por turno, a mais forte."""
    from .outside_powers import trait_with

    try:
        seeds = c.universe.rules("seeds").get("seeds") or []
    except (OSError, ValueError):
        return None
    hits = [(table_score(e, text), e) for e in seeds if not e.get("needs_mechanic") or trait_with(c.universe, pc, e["needs_mechanic"])[0]]
    return next((e for k, e in sorted(hits, key=lambda x: -x[0]) if k >= 2), None)


def seed_card(e: dict) -> str:
    return (f"🌱 Semente {e['id']} · {e['title']} (opcional, rules/seeds.json; o mundo da mesa preenche nomes, preços e prazos): "
            f"{e['situacao']}. Escolhas: {e['escolhas']}. Entrega: {e['entrega']}. Persistir: {e['persistir']}. Abre: {e['abre']}")


CARD_MAX = 700  # o cartão do gm/index.json sai inteiro no turn new: dois por turno, no máximo ~1,4 KB
# rascunho de turno na gm/: o find o pula e o apply avisa (GM_SCRATCH); `.tmp-*` é o nome certo (o git ignora)
SCRATCH = re.compile(r"^(T\d{6}_|turno\d+_|_|\.tmp-)|_tmp\b|^(diagnostico|preparar_|fechamento_)|\.py$")


def _snippet(text: str, q: str, width: int = 150) -> str | None:
    i = _fold_keep(text).find(q)
    if i < 0:
        return None
    a = max(0, i - width // 3)
    return ("…" if a else "") + re.sub(r"\s+", " ", str(text)[a:a + width]).strip() + ("…" if a + width < len(str(text)) else "")


def _strings_at(node, path=()):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _strings_at(v, (*path, str(k)))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _strings_at(v, (*path, str(i)))
    elif isinstance(node, str):
        yield ".".join(path), node


def table_material(c, term: str, limit: int = 8) -> dict:
    """O que a mesa guarda fora do ledger e cita a palavra: fichas, regras de mesa, o material de gm/ (índice e seções das
    pesquisas, sem os rascunhos de turno) e o DNA. Sem isto o `find` dizia "nada" de Vollständig, Schrift e Ransōtengai,
    que estão na ficha do PC, na TR0003 e em gm/research (achado do autor, leva 109: "não achou, então não existe")."""
    q = _fold_keep(term).strip()
    if len(q) < 3:
        return {"sheets": [], "table_rules": [], "gm": [], "dna": []}
    sheets = []
    for eid, rec in [*c.characters().items(), *c.factions().items()]:
        got = [(k, sn) for k, v in _strings_at(rec) if (sn := _snippet(v, q))][:2]
        sheets += [{"id": eid, "key": k, "text": sn} for k, sn in got]
    rules = [{"id": r.get("id"), "text": sn} for r in c.load("world/table_rules.json", {"rules": []}).get("rules", [])
             if isinstance(r, dict) and (sn := _snippet(r.get("text") or r.get("rule") or "", q))]
    gm, root = [], c.path("gm")
    for e in table_entries(c):
        blob = " · ".join(str(e.get(k, "")) for k in ("when", "card", "note"))
        if (sn := _snippet(blob, q)):
            gm.append({"see": ", ".join(e.get("see", [])), "text": sn})
    for doc in sorted(root.rglob("*.md")) if root.is_dir() else []:
        if SCRATCH.search(doc.name):
            continue
        text = doc.read_text(encoding="utf-8")
        secs, seen = md_sections(text), set()
        for m in re.finditer(re.escape(q), _fold_keep(text)):
            sec = max((s for s in secs if s["start"] <= m.start() < s["end"]), key=lambda s: s["level"], default=None)
            title = sec["title"] if sec else ""
            if title in seen:
                continue
            seen.add(title)
            label = (f"§{title.split()[0].rstrip('.')}" if NUMBER.match(title) else f'"{title}"') if title else ""
            gm.append({"see": f"gm/{doc.relative_to(root).as_posix()} {label}".strip(), "text": _snippet(text[m.start():], q) or ""})
    for doc in sorted(root.rglob("*.json")) if root.is_dir() else []:  # pesquisa em JSON (assinaturas de poder)
        if doc.name == "index.json" or SCRATCH.search(doc.name):
            continue
        try:
            data = json.loads(doc.read_text(encoding="utf-8"))
        except ValueError:
            continue
        gm += [{"see": f"gm/{doc.relative_to(root).as_posix()}#{k}", "text": sn} for k, v in _strings_at(data)
               if (sn := _snippet(f"{k.split('.')[0]}: {v}", q))][:3]  # o nome do poder é a chave
    dna = [sn for line in c.load_text("memory/narration_dna.md", "").splitlines() if (sn := _snippet(line, q, 200))]
    return {"sheets": sheets[:limit * 2], "table_rules": rules, "gm": gm, "dna": dna[:limit]}


def search(query: str, uid: str | None = None, n: int = 5) -> dict:
    """Índice primeiro (exato, escrito a partir dos casos medidos), depois BM25 nos blocos e seções (7 de 15 sozinho)."""
    q = set(_terms(query))
    if not q:
        return {"index": [], "blocks": []}
    scored = []
    for e in index_entries(uid):
        when = set(_terms(e.get("when", "")))
        hit = len(q & when)
        if hit and hit >= min(2, len(q)):
            scored.append((hit, hit / len(when), e))
    scored.sort(key=lambda x: (-x[0], -x[1]))
    scored = [x for x in scored if x[0] >= scored[0][0] - 1]  # a melhor e as quase tão boas; o resto é palavra solta
    units = _units(uid)
    df: dict = {}
    for _, h, b, _p in units:
        for t in set(h) | set(b):
            df[t] = df.get(t, 0) + 1
    avg = sum(len(b) for _, _, b, _ in units) / max(len(units), 1)
    ranked = []
    for ptr, h, b, prev in units:
        score = 0.0
        for t in q & set(h + b):
            tf = b.count(t) + 3 * h.count(t)
            idf = math.log(1 + (len(units) - df[t] + 0.5) / (df[t] + 0.5))
            score += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(b) / avg))
        if score:
            ranked.append((score, ptr, prev))
    ranked.sort(reverse=True)
    shown = {p for _, _, e in scored[:3] for p in e.get("see", [])}
    return {"index": [e for _, _, e in scored[:3]],
            "blocks": [{"pointer": p, "preview": prev[:140]} for _, p, prev in ranked if p not in shown][:n]}


def show(target: str, uid: str | None = None, limit: int = 4000) -> tuple[dict, str]:
    """`engine rules <alvo>`: arquivo#chave ou arquivo §N mostra o bloco; CÓDIGO diz onde se explica; o resto busca;
    sem alvo, o índice inteiro (a palavra do GM pode não casar; o sentido, quem casa é ele: 6 de 15 frases novas
    acharam pela palavra, arquivo/playtest:dev/playtest/caminho_do_gm/replay.py)."""
    target = target.strip()
    if not target:
        entries = index_entries(uid)
        return {"index": entries}, "\n".join(f"📇 {e['when']} → {', '.join(e.get('see', []))}" for e in entries) or \
            "(este universo não tem rules/index.json)"
    if re.fullmatch(r"[A-Z][A-Z0-9_]{2,}", target):  # código do engine (SCHEMA, ORACLE_IS_CHECK)
        hits = explained_at(target, uid)
        text = "\n".join(f"📚 {p}\n   {line}" for p, line in hits) or \
            f"(nenhum doc cita {target}: a mensagem do engine é a explicação inteira)"
        return {"code": target, "explained_at": [{"pointer": p, "line": l} for p, l in hits]}, text
    m = re.fullmatch(r"`?([\w./-]+?)(\.json|\.md|\.py)?`?\s*(?:#(\S+)|§\s*(\S+)|\"(.+)\")?", target)
    if m and (m.group(2) or m.group(3) or m.group(4) or m.group(5)):
        name, ext, key, sec, title = m.groups()
        ref = name + (ext or (".json" if key else ".md"))
        if not candidates(ref) and not ext and key:
            ref = f"rules/{name}.json"
        got = resolve(ref, key, sec or title, uid=uid)
        if isinstance(got, str):
            from .errors import EngineError
            raise EngineError("RULE_NOT_FOUND", f"{target}: {got} (assunto em palavras: engine rules <palavras>)")
        f, found = got
        if isinstance(found, tuple):  # JSON
            path, node = found
            body = json.dumps(node, ensure_ascii=False, indent=1)
            more = ""
            if len(body) > limit:
                more = f"\n… ({len(body)} caracteres; mais fundo: " + ", ".join(
                    f"#{path}.{k}" for k in (node if isinstance(node, dict) else [])) + ")"
                body = body[:limit]
            return {"pointer": f"{rel(f)}#{path}", "block": node}, f"📚 {rel(f)}#{path}\n{body}{more}"
        if isinstance(found, dict):  # seção de doc: inteira (cortada, o GM lia a regra pela metade)
            body = found["body"]
            return {"pointer": f"{rel(f)} {found['label']}", "section": found["title"], "body": body}, \
                f"📚 {rel(f)} {found['label']} — {found['title']}\n{body}"
        if f.suffix == ".md":  # o arquivo sem seção: o sumário
            secs = md_sections(f.read_text(encoding="utf-8"))
            return {"pointer": rel(f), "sections": [s["title"] for s in secs]}, \
                f"📚 {rel(f)}\n" + "\n".join(f"{'  ' * (s['level'] - 1)}{s['title']}" for s in secs)
        return {"pointer": rel(f)}, f"📚 {rel(f)}"
    res = search(target, uid)
    lines = [f"📇 {e['when']} → {', '.join(e.get('see', []))}" for e in res["index"]]
    lines += [f"🔎 {b['pointer']} — {b['preview']}" for b in res["blocks"]]
    lines.append("(não é isso? `engine rules` sem assunto lista o índice inteiro de situações)")
    return res, "\n".join(lines)


# ---------------------------------------------------------------- busca no estado da campanha
def find(c, term: str, limit: int = 8) -> dict:
    """`engine find <c> <nome|id|palavra>`: o ledger, os fatos, quem sabe e a memória, pelo id que o nome resolve.
    É o `grep` do gm/memory.md feito sobre o estado (nunca sobre a narração dos turnos)."""
    q = fold(term)
    ids = {term} if re.fullmatch(r"[a-z]+_\w+|[A-Z]+\d+", term) else set()
    names = {}
    pool = [*c.characters().items(), *c.factions().items(),
            *[(r.get("id"), r) for r in (c.load(p) for p in c.listdir("world/locations")) if not r.get("retracted")]]
    for eid, rec in pool:
        prof = rec.get("profile") or rec
        labels = [prof.get("name") or "", *(prof.get("aliases") or [])]
        if eid == term or any(q and q in fold(lab) for lab in labels if lab):
            ids.add(eid)
            names[eid] = prof.get("name") or eid

    def hit(text, refs) -> bool:
        return bool(ids & {r for r in refs if r}) or (len(q) >= 3 and q in fold(text or ""))

    events, cal = [], c.universe.calendar()
    for p in c.listdir("events"):
        for e in c.load(p).get("events", []):
            if hit(e.get("summary"), [e.get("id"), e.get("location"), *(e.get("actors") or []), *(e.get("witnesses") or []),
                                      *(e.get("related") or [])]):
                events.append({"id": e.get("id"), "day": e.get("day"), "when": _when(cal, e.get("day")), "turn": e.get("turn"),
                               "summary": e.get("summary")})
    facts = [{"id": f.get("id"), "statement": f.get("statement"), "secret": f.get("secret", False)}
             for f in c.load("world/facts.json", {"facts": []}).get("facts", [])
             if hit(f.get("statement"), [f.get("id"), *(f.get("about") or [])])]
    knows = {}
    for p in c.listdir("knowledge"):
        data = c.load(p)
        for k in data.get("items", []):
            if not k.get("retracted") and hit(k.get("belief"), [k.get("id"), k.get("fact"), k.get("event"), *(k.get("about") or [])]):
                knows.setdefault(data.get("holder"), []).append({"id": k.get("id"), "belief": k.get("belief")})
    memory = [{"id": m.get("id"), "importance": m.get("importance"), "status": m.get("status"), "text": m.get("text")}
              for m in c.load("memory/persistent.json", {"items": []}).get("items", [])
              if hit(" ".join([m.get("text") or "", *(m.get("tags") or [])]), [m.get("id"), *(m.get("related") or []), *(m.get("events") or [])])]
    events.sort(key=lambda e: (e.get("day") or 0, e.get("id") or ""), reverse=True)
    return {"term": term, "ids": {i: names.get(i, i) for i in sorted(ids)}, "events": events, "facts": facts,
            "knows": knows, "memory": memory, "limit": limit, **table_material(c, term, limit)}


def _when(cal: dict, day) -> str:
    if day is None:
        return "?"
    y, s, d = cal_mod.from_absolute(cal, int(day))
    return f"{year_text(cal, y)} {cal.get('season_labels', {}).get(s, s)} {d}"


def find_text(res: dict) -> str:
    n = res["limit"]
    out = [f"🔎 {res['term']}" + (" → " + ", ".join(f"{i} ({nm})" if nm != i else i for i, nm in res["ids"].items())
                                  if res["ids"] else " (nenhum id: só palavra)")]
    ev = res["events"]
    if ev:
        out.append(f"📜 eventos: {len(ev)}" + (f" (os {n} mais novos)" if len(ev) > n else ""))
        out += [f"   {e['id']} {e['when']} {e['turn'] or ''} · {(e['summary'] or '')[:150]}" for e in ev[:n]]
    if res["facts"]:
        out.append(f"📌 fatos: {len(res['facts'])}")
        out += [f"   {f['id']}{' (segredo)' if f['secret'] else ''} · {(f['statement'] or '')[:150]}" for f in res["facts"][:n]]
    if res["knows"]:
        out.append(f"🧠 quem sabe: {len(res['knows'])} (o K vai em --uses)")
        for holder, items in sorted(res["knows"].items(), key=lambda kv: -len(kv[1]))[:n]:
            last = items[-1]
            out.append(f"   {holder}: {len(items)} · último {last['id']} {(last['belief'] or '')[:110]}")
    if res["memory"]:
        out.append(f"💭 memória persistente: {len(res['memory'])}")
        out += [f"   {m['id']} imp {m['importance']} {m['status']} · {(m['text'] or '')[:130]}" for m in res["memory"][:n]]
    if res.get("sheets"):
        out.append(f"🗂️ fichas: {len(res['sheets'])}")
        out += [f"   {s['id']} · {s['key']} · {s['text']}" for s in res["sheets"][:n]]
    if res.get("table_rules"):
        out.append(f"📜 regras de mesa (world/table_rules.json; vencem a obra): {len(res['table_rules'])}")
        out += [f"   {r['id']} · {r['text']}" for r in res["table_rules"]]
    if res.get("gm"):
        out.append(f"📎 material da mesa (campaigns/<c>/gm/; leia a seção antes de dizer que não existe): {len(res['gm'])}")
        out += [f"   {g['see']} · {g['text']}" for g in res["gm"][:n]]
    if res.get("dna"):
        out.append(f"🎬 DNA da mesa (memory/narration_dna.md): {len(res['dna'])}")
        out += [f"   {d}" for d in res["dna"][:n]]
    return "\n".join(out) if len(out) > 1 else out[0] + ("\n(nada no ledger, nos fatos, no conhecimento, na memória, nas fichas, "
                                                        "nas regras de mesa, no material de gm/ nem no DNA)")
