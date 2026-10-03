"""Cânone: índice, consulta e lint (fonte e confiança obrigatórias)."""

from __future__ import annotations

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


def lint(u: Universe) -> Report:
    rep = Report()
    seen: dict[str, str] = {}
    divergences = u.divergences()
    all_ids = set()
    files = u.canon_files()
    for path in files:
        for e in load_json(path).get("entries", []):
            all_ids.add(e.get("id"))
    for path in files:
        rel = str(path.relative_to(u.root))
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
            if not e.get("source"):
                rep.error("CANON_SOURCE", f"{cid}: sem 'source' — todo registro de cânone cita a origem", rel)
            conf = e.get("confidence", defaults.get("confidence"))
            if conf not in CONFIDENCE_LEVELS:
                rep.error("CANON_CONFIDENCE", f"{cid}: confiança inválida ou ausente ({conf})", rel)
            if conf == "rpg_created":
                rep.error("CANON_CREATED", f"{cid}: conteúdo criado para o RPG não pertence ao cânone (mover para adaptation/)", rel)
            for f in e.get("facts", []) or []:
                fc = f.get("confidence", conf)
                if fc not in CONFIDENCE_LEVELS:
                    rep.error("CANON_CONFIDENCE", f"{cid}: fato com confiança inválida", rel)
                if not f.get("claim"):
                    rep.error("CANON_SCHEMA", f"{cid}: fato sem 'claim'", rel)
            for r in e.get("relations", []) or []:
                if r.get("to") not in all_ids:
                    rep.error("CANON_REF", f"{cid}: relação para id inexistente {r.get('to')}", rel)
            if e.get("parent") and e["parent"] not in all_ids:
                rep.error("CANON_REF", f"{cid}: parent inexistente {e['parent']}", rel)
            for d in e.get("adaptation", []) or []:
                if d not in divergences:
                    rep.error("CANON_REF", f"{cid}: divergência inexistente {d}", rel)
            for inv in e.get("invariants", []) or []:
                if inv not in all_ids:
                    rep.error("CANON_REF", f"{cid}: invariante inexistente {inv}", rel)
    for did, d in divergences.items():
        for target in d.get("overrides", []):
            if target not in all_ids:
                rep.error("CANON_REF", f"divergência {did} sobrepõe id inexistente {target}", "adaptation/divergences.json")
    return rep
