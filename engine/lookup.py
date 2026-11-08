"""O caminho do GM: achar a regra (`engine rules`) e o estado (`engine find`) sem ler código nem narração antiga.

Medição e decisão do autor (2026-10-28): 156 regras lidas por `python3 -c json.load`, 88 leituras
do código-fonte em 186 turnos; 26 de 34 códigos de recusa já explicados num doc que a mensagem não dizia.
Agnóstico: lê os docs de regra do projeto (gm/, agents/, skills, AGENTS.md) e os do universo (policies/, rules/*.json,
o índice de situações rules/index.json); nada aqui cita um universo ou uma campanha.
"""

from __future__ import annotations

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


def rule_docs(uid: str | None = None) -> list[Path]:
    """Os docs que o GM lê, na ordem de quem explica primeiro (protocolo, política, skill, papel, contrato, formato)."""
    root = project_root()
    docs = [*sorted(root.glob("gm/*.md")), *[p for u in _universes(uid) for p in sorted((u / "policies").glob("*.md"))],
            *sorted(root.glob(".agents/skills/*/SKILL.md")), *sorted(root.glob("agents/*.md")), root / "AGENTS.md",
            root / "docs/state_format.md", root / "engine/README.md"]
    return [p for p in docs if p.exists()]


def rule_jsons(uid: str | None = None) -> list[Path]:
    return [p for u in _universes(uid) for p in sorted(_rules_dir(u).glob("*.json"))]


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


def resolve(ref: str, key: str | None = None, sec: str | None = None, base: Path | None = None) -> tuple[Path, object] | str:
    """Ponteiro → (arquivo, bloco ou seção) ou o motivo de não resolver."""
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


def see_for(error: dict) -> str:
    """📚 de uma recusa: o doc que explica o código, se a mensagem ainda não aponta uma regra."""
    msg = error.get("message") or ""
    if not error.get("code") or re.search(r"\.json#|\.md\b", msg):  # "SM §34" é fonte, não caminho
        return ""
    hits = explained_at(error["code"], limit=1)
    return hits[0][0] if hits else ""


# ---------------------------------------------------------------- busca por assunto
STOP = set("que com sem para por uma umas uns num numa dos das nos nas como mais quando onde quem tem ser foi ele ela "
           "eles elas isso esse essa este esta todo toda sobre entre pelo pela qual seu sua".split())


STEM = 4  # prefixo que casa flexão ("rolagem"/"rolar" não; "treina"/"treino" sim): medido em dev/playtest/caminho_do_gm/replay.py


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
    for u in _universes(uid):
        p = _rules_dir(u) / "index.json"
        if p.exists():
            out += json.loads(p.read_text(encoding="utf-8")).get("situations", [])
    return out


def table_hits(c, text: str, n: int = 2) -> list[dict]:
    """O material desta mesa que o assunto toca (`campaigns/<c>/gm/index.json#situations`, a forma do rules/index.json):
    2+ palavras do `when` no texto. Na dante, o material de gm/ foi aberto 3 vezes em 31 sessões, com o caderno listando."""
    p = c.path("gm") / "index.json"
    try:
        entries = json.loads(p.read_text(encoding="utf-8")).get("situations", []) if p.is_file() else []
    except ValueError:
        return []  # o validate acusa o JSON quebrado; o turn new não para por ele
    q = set(_terms(text))
    hits = [(len(q & set(_terms(e.get("when", "")))), e) for e in entries]
    return [e for k, e in sorted(hits, key=lambda x: -x[0]) if k >= 2][:n]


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
    acharam pela palavra, dev/playtest/caminho_do_gm/replay.py)."""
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
        got = resolve(ref, key, sec or title)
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
            return {"pointer": f"{rel(f)} {found['label']}", "section": found["title"]}, \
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
            *[(r.get("id"), r) for r in (c.load(p) for p in c.listdir("world/locations"))]]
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
            "knows": knows, "memory": memory, "limit": limit}


def _when(cal: dict, day) -> str:
    if day is None:
        return "?"
    y, s, d = cal_mod.from_absolute(cal, int(day))
    return f"K{y} {cal.get('season_labels', {}).get(s, s)} {d}"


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
    return "\n".join(out) if len(out) > 1 else out[0] + "\n(nada no ledger, nos fatos, no conhecimento nem na memória)"
