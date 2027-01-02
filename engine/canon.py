"""Cânone: índice, consulta e lint.

O cânone de um universo é o MUNDO DA MESA, em camadas (``universe.py``):
``project`` (os arquivos do autor) vence sempre; ``obra`` (a obra original)
só soma; ``rpg_interpretation`` preenche lacunas. O lint exige camada e fonte
coerentes com a camada, recusa ``rpg_created`` no cânone e recusa texto que
reintroduza o que o projeto removeu ou redefiniu (``adaptation/obra_original.json``,
campo ``blocked_patterns``).
"""

from __future__ import annotations

import re

from .errors import Report
from .jsonio import dump_json, load_json, write_atomic
from .universe import CONFIDENCE_LEVELS, Universe


def build_index(u: Universe) -> dict:
    index = {}
    for cid, rec in sorted(u.canon().items()):
        index[cid] = {"file": rec["_file"], "type": rec.get("type"), "name": rec.get("name"),
                      "parent": rec.get("parent")}
    data = {"universe": u.id, "generated_by": "python3 -m engine canon index", "count": len(index), "entries": index}
    write_atomic(u.canon_dir() / "index.json", dump_json(data))
    return data


def search(u: Universe, term: str, limit: int = 20) -> list[dict]:
    """Registros com a palavra no id, nome, apelidos ou fatos (sem acento nem caixa); id e nome primeiro."""
    from .rules import fold

    q = fold(term)
    hits = []
    for cid, rec in sorted(u.canon().items()):
        texts = [cid, *(t for _layer, t in _texts(rec))]
        where = next((i for i, t in enumerate(texts) if q and q in fold(t)), None)
        if where is not None:
            hits.append((min(where, 2), cid, {"id": cid, "type": rec.get("type"), "name": rec.get("name")}))
    return [h for _rank, _cid, h in sorted(hits, key=lambda x: (x[0], x[1]))][:limit]


ORG_TYPES = ("organization", "faction")
PEOPLE_TYPES = ("character", *ORG_TYPES)


def _kind(rec: dict) -> str | None:
    return rec.get("type") or (rec.get("_defaults") or {}).get("type")


def _names(rec: dict) -> list[str]:
    """O nome sem o parêntese, o de dentro dele (o nome em inglês) e os apelidos, sem acento nem caixa."""
    from .rules import fold

    raw = rec.get("name") or ""
    return [n for n in (fold(x).strip() for x in (re.sub(r"\(.*?\)", "", raw), *re.findall(r"\((.*?)\)", raw),
                                                    *(rec.get("aliases") or []))) if n]


def canon_in_text(u: Universe, text, types=PEOPLE_TYPES) -> list[tuple[str, str]]:
    """(id, nome casado) dos registros cujo nome aparece no texto. O nome mais longo vence onde dois se sobrepõem
    ('Associação de Caçadores do Japão' não é a da Coreia); nome de uma palavra só casa com o texto inteiro (o 'Hans'
    criado não é o 'Hans' da obra por acaso)."""
    from .rules import fold

    t = fold(text or "")
    hits = []
    for cid, rec in u.canon().items():
        if _kind(rec) not in types:
            continue
        for cn in _names(rec):
            spans = [(0, len(t))] if cn == t else [m.span() for m in re.finditer(rf"\b{re.escape(cn)}\b", t)] if " " in cn else []
            if spans:
                hits.append((len(cn), cid, cn, spans))
    out, taken = [], []
    for _n, cid, cn, spans in sorted(hits, key=lambda h: (-h[0], h[1])):
        free = [s for s in spans if not any(a <= s[0] and s[1] <= b for a, b in taken)]
        if free and cid not in (o[0] for o in out):
            out.append((cid, cn))
        taken += free
    return out


def canon_named(u: Universe, name) -> str | None:
    """O id do personagem ou da organização da obra com esse nome: igual, ou contido no nome da campanha
    ('<nome>, sede'). Achado DEV-20261203-SL-36: a facção da klein (T000090) nasceu sem canon_ref e sem líder."""
    hits = canon_in_text(u, name)
    return hits[0][0] if hits else None


def canon_members(u: Universe, org_id: str) -> list[dict]:
    """Os personagens da obra ligados à organização pelo relations.to."""
    return [rec for _cid, rec in sorted(u.canon().items()) if _kind(rec) == "character"
            and any(isinstance(r, dict) and r.get("to") == org_id for r in rec.get("relations") or [])]


def canon_look(u: Universe, cid: str, year: int | None = None) -> str | None:
    """O retrato do card da obra (appearance, idade, altura) que a ficha copia; None quando o card não o tem
    (DEV-20261203-SL-38: o Choi de 44 anos e terno azul saiu da cabeça do Mestre). Com o ano, a idade da era (era_of)."""
    rec = era_of(u.canon_get(cid) or {}, year)
    if not rec.get("appearance"):
        return None
    return " · ".join([rec["appearance"]] + [f"{k} {rec[f]}" for f, k in (("age", "idade"), ("height", "altura")) if rec.get(f)])


def canon_reaction(u: Universe, cid: str) -> str | None:
    """Como o card reage ao PC: o lore.reage_ao_pc da pessoa, ou o fato 'REAÇÃO A UM PC…' da organização (o formato do
    cânone transposto; só o Naruto o tem hoje, nos outros universos é None). Achado shaka T000003/T000090: o fio da Raiz
    fechava num convite, e o cânone do projeto diz ameaça para o PC com vínculos."""
    rec = u.canon_get(cid) or {}
    if (rec.get("lore") or {}).get("reage_ao_pc"):
        return str(rec["lore"]["reage_ao_pc"])
    claim = next((str(f.get("claim")) for f in rec.get("facts") or [] if isinstance(f, dict)
                  and str(f.get("claim") or "").upper().startswith("REAÇÃO A UM PC")), None)
    return re.sub(r"^REAÇÃO A UM PC[^→:]*[→:]?\s*", "", claim) if claim else None


def canon_mind(u: Universe, cid: str, year: int | None = None) -> str | None:
    """O que o card diz da pessoa além do corpo (lore: patamar, retrato, quer, reage_ao_pc, fraqueza; a idade e a altura da
    era), para o papel NPC decidir como a obra o escreveu (leva 342: o Kakashi do Naruto chegava à cena sem nada do card).
    O retrato do lore não é aparência (o da Sakura é o controle de chakra): o CANON_NO_LOOK segue pedindo a pesquisa."""
    rec = era_of(u.canon_get(cid) or {}, year)
    lore = rec.get("lore") or {}
    parts = [f"{k} {lore[f]}" for f, k in (("patamar", "patamar"), ("retrato", "retrato:"), ("quer", "quer:"),
                                          ("reage_ao_pc", "reage ao PC:"), ("fraqueza", "fraqueza:")) if lore.get(f)]
    if lore and not rec.get("appearance"):
        parts += [f"{k} {rec[f]}" for f, k in (("idade", "idade"), ("altura", "altura"), ("posto", "posto")) if rec.get(f)]
    person = rec.get("pessoa") or {}  # a voz pesquisada da obra (P-11): bordão, jeito, como trata cada um
    parts += [f"{k} {person[f]}" for f, k in (("voz", "voz:"), ("tiques", "tiques:"), ("trata", "trata:"), ("quer", "quer:"),
                                              ("teme", "teme:"), ("gosto", "gosto:"), ("ama_na_obra", "ama na obra:"),
                                              ("muda", "muda:"), ("trecho", "fala:")) if person.get(f)]
    if person.get("marcas_da_obra"):  # a canônica leva só as marcas da obra (o autor, 2026-12-27)
        parts.append("marcas (só as da obra, nenhuma inventada): " + "; ".join(person["marcas_da_obra"]))
    return " · ".join(parts) or None


def work_age(u: Universe, cid: str, year: int | None) -> int | None:
    """A idade da obra na data, recuada da primeira era do card com idade (``eras[].idade`` no ``from_year``); None sem idade
    conhecida. Zero ou menos: ainda não nasceu (leva 356: nas entradas antes do ano 0 a geração jovem é criança ou não existe)."""
    rec = u.canon_get(cid) or {}
    if year is None:
        return None
    if isinstance((born := rec.get("born_year")), int):  # o flashback do databook dá a idade da morte (Obito 13): o nascimento vence
        return year - born
    known = [(int(e["from_year"]), int(e["idade"])) for e in rec.get("eras") or [] if str(e.get("idade", "")).isdigit()]
    if not known:
        return None
    start, age = min(known)
    return age - (start - year)


def table_age(u: Universe, cfg: dict, cid: str, year: int | None) -> int | None:
    """A idade da canônica nesta mesa pelo dial config.canon_age (rules/origins.json#mundo_pleno_dials.canon_age_rule): quem
    está abaixo de ``under`` na data vai à idade do databook ``databook`` + ``plus``, nunca abaixo de ``floor``. None: a da
    obra vale (sem o dial, adulta, ou sem idade conhecida). A idade é da campanha, nunca do card (o autor, 2026-12-27)."""
    spec = ((u.rules("origins").get("mundo_pleno_dials") or {}).get("canon_age_rule") or {}).get((cfg or {}).get("canon_age"))
    rec = u.canon_get(cid) or {}
    now = work_age(u, cid, year)
    if not spec or now is None or not 0 < now < int(spec["under"]):  # adulta, ou ainda não nascida na data (CANON_UNBORN)
        return None
    base = [int(e["idade"]) for e in rec.get("eras") or [] if e.get("databook") == spec.get("databook") and str(e.get("idade", "")).isdigit()]
    return max(base[0] + int(spec.get("plus", 0)) if base else 0, int(spec["floor"]))


def canon_body(u: Universe, cid: str) -> dict:
    """O corpo adulto do card (pessoa.corpo_adulto), em graus da escala do corpo; o jogo só o usa na ficha adulta."""
    return dict(((u.canon_get(cid) or {}).get("pessoa") or {}).get("corpo_adulto") or {})


ERA_BACKFILL_YEARS = 2  # antes da primeira era, até 2 anos: a era seguinte com a idade recuada; mais longe, sem era


def era_of(rec: dict, year: int | None) -> dict:
    """O registro na era da data (Demiurgus T-109): ``eras`` = [{from_year, to_year, <campos da era>}], a era vigente
    sobrescreve os campos; sem ``eras`` ou sem data, o registro de sempre. O personagem canônico muda com a história."""
    eras = rec.get("eras") or []
    if year is None or not eras:
        return rec
    hit = [e for e in eras if int(e.get("from_year", -10**9)) <= year <= int(e.get("to_year", 10**9))]
    first = min(eras, key=lambda e: int(e.get("from_year", -10**9)))
    gap = int(first.get("from_year", -10**9)) - year
    if not hit and 0 < gap <= ERA_BACKFILL_YEARS:  # leva 341: o Kakashi sem DB1 sumia no ano 0; a era seguinte, com a idade de então
        era = dict(first)
        if str(era.get("idade", "")).isdigit():
            era["idade"] = str(int(era["idade"]) - gap)
        return {**rec, **{k: v for k, v in era.items() if k not in ("from_year", "to_year")},
                "era": {"from_year": year, "to_year": year, "backfill_from": first.get("from_year")}}
    if not hit:
        return {**rec, "era": None}
    era = hit[-1]
    return {**rec, **{k: v for k, v in era.items() if k not in ("from_year", "to_year")},
            "era": {"from_year": era.get("from_year"), "to_year": era.get("to_year")}}


def named_terms(u: Universe) -> list[tuple[str, int]]:
    """(termo, ano) dos registros com ``named_from`` (Demiurgus T-072): o conceito que o mundo só nomeia a partir de um
    ano; antes dele, NPC não diz a palavra. Sem registro com a chave (o MT), lista vazia."""
    out = []
    for rec in u.canon().values():
        nf = rec.get("named_from")
        if isinstance(nf, dict) and nf.get("year") is not None:
            out += [(t, int(nf["year"])) for t in nf.get("terms") or [rec.get("name")] if t]
    return out


def _sources(value) -> list[str]:
    if value is None:
        return []
    return [value] if isinstance(value, str) else [str(v) for v in value]


def _source_ok(source: str, layer: str, siglas: dict[str, list[str]]) -> bool:
    allowed = siglas.get(layer)
    if allowed is None:  # universo sem siglas declaradas: só exige fonte
        return True
    return any(source == s or source.startswith(s + " ") or source.startswith(s + "-") or source.startswith(s + ":")
               for s in allowed)


def _texts(entry: dict) -> list[tuple[str, str]]:
    """(camada, texto) de tudo que o registro afirma."""
    layer = entry.get("_layer")
    out = [(layer, entry.get("name", "")), (layer, entry.get("summary", ""))]
    out += [(layer, a) for a in entry.get("aliases", []) or []]
    for f in entry.get("facts", []) or []:
        out.append((f.get("confidence", layer), f.get("claim", "")))
    return out


def lint(u: Universe) -> Report:
    rep = Report()
    seen: dict[str, str] = {}
    notes = u.obra_notes()
    siglas = u.source_siglas()
    blocked = []
    for nid, note in notes.items():
        for pat in note.get("blocked_patterns", []) or []:
            blocked.append((nid, re.compile(pat, re.IGNORECASE)))
    all_ids = set()
    files = u.canon_files()
    for path in files:
        for e in load_json(path).get("entries", []):
            all_ids.add(e.get("id"))
    for path in files:
        rel = path.relative_to(u.root).as_posix()
        data = load_json(path)
        defaults = data.get("defaults", {})
        for e in data.get("entries", []):
            cid = e.get("id")
            if not cid:
                rep.error("CANON_SCHEMA", "registro sem id", rel)
                continue
            if cid in seen:
                rep.error("CANON_DUPLICATE", f"id duplicado {cid} (também em {seen[cid]})", rel)
            seen[cid] = rel
            for key in ("type", "name", "summary"):
                if not e.get(key):
                    rep.error("CANON_SCHEMA", f"{cid}: '{key}' obrigatório", rel)
            conf = e.get("confidence", defaults.get("confidence"))
            if conf not in CONFIDENCE_LEVELS:
                rep.error("CANON_CONFIDENCE", f"{cid}: camada inválida ou ausente ({conf}); use {', '.join(CONFIDENCE_LEVELS[:-1])}", rel)
                continue
            if conf == "rpg_created":
                rep.error("CANON_CREATED", f"{cid}: criação do sistema não pertence ao cânone (mover para adaptation/ ou para a campanha)", rel)
            srcs = _sources(e.get("source"))
            if not srcs:
                rep.error("CANON_SOURCE", f"{cid}: sem 'source' — todo registro cita a origem", rel)
            for s in srcs:
                if not _source_ok(s, conf, siglas):
                    rep.error("CANON_SOURCE", f"{cid}: fonte '{s}' não é da camada '{conf}' (siglas em universe.json#source_siglas)", rel)
            for f in e.get("facts", []) or []:
                fc = f.get("confidence", conf)
                if fc not in CONFIDENCE_LEVELS or fc == "rpg_created":
                    rep.error("CANON_CONFIDENCE", f"{cid}: fato com camada inválida ({fc})", rel)
                if not f.get("claim"):
                    rep.error("CANON_SCHEMA", f"{cid}: fato sem 'claim'", rel)
                fsrcs = _sources(f.get("source")) or srcs
                for s in fsrcs:
                    if fc in CONFIDENCE_LEVELS and not _source_ok(s, fc, siglas):
                        rep.error("CANON_SOURCE", f"{cid}: fato com fonte '{s}' fora da camada '{fc}'", rel)
            e["_layer"] = conf
            for layer, text in _texts(e):
                for nid, rx in blocked:
                    if text and rx.search(text):
                        rep.error("CANON_CONTRADICTS_PROJECT",
                                  f"{cid}: '{rx.pattern}' reintroduz o que o projeto removeu/redefiniu ({nid}); camada {layer}", rel)
            for r in e.get("relations", []) or []:
                if r.get("to") not in all_ids:
                    rep.error("CANON_REF", f"{cid}: relação para id inexistente {r.get('to')}", rel)
            if e.get("parent") and e["parent"] not in all_ids:
                rep.error("CANON_REF", f"{cid}: parent inexistente {e['parent']}", rel)
            for d in e.get("obra_notes", []) or []:
                if d not in notes:
                    rep.error("CANON_REF", f"{cid}: nota de obra inexistente {d}", rel)
            for inv in e.get("invariants", []) or []:
                if inv not in all_ids:
                    rep.error("CANON_REF", f"{cid}: invariante inexistente {inv}", rel)
    for nid, note in notes.items():
        for target in note.get("applies_to", []) or []:
            if target not in all_ids:
                rep.error("CANON_REF", f"nota {nid} aponta id inexistente {target}", "adaptation/obra_original.json")
        if not note.get("project") or not note.get("source"):
            rep.error("CANON_SCHEMA", f"nota {nid}: precisa de 'project' (como é neste mundo) e 'source'", "adaptation/obra_original.json")
    return rep
