"""Replay do montador de turno (b85dd9d:dev/plano_montador_turno.md §4) sobre uma CÓPIA isolada da klein_caelwyn.

Duas cópias da campanha no estado do commit BASE (revisão 137, próximo turno T000141) jogam os mesmos turnos
reais, um a um: a cópia `json` aplica o registro original como o GM o escreveu; a cópia `montador` cria o turno
com `turn new`, recebe as rolagens/feitiços/oráculo como o `check/cast/oracle --turn` os anexaria, e monta o
resto por pedaços (`turns.add_pieces`, o mesmo do `turn add`). Depois de cada turno, o estado das duas tem de ser
igual. Por fim, reencena na cópia do montador duas recusas medidas (docs/research/turn_builder.md §1).

    python dev/playtest/montador_replay.py            # cópia em %TEMP%/rpg-playtest-montador (nunca a campanha real)
"""

from __future__ import annotations

import io
import json
import shlex
import subprocess
import sys
import tarfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

sys.path.insert(0, str(REPO))  # o engine em teste é o do repositório; universo e campanhas vêm da cópia (RPG_ROOT)

BASE, AFTER = "916614d", "7fc396f"  # estado antes do T000141 · commit que traz T000141–T000156
TURNS = ["T000141", "T000142", "T000143", "T000144", "T000145"]
POST = {"status", "applied", "revision_after", "clock_after", "assigned", "world_tick", "applied_at"}
DIRECT = ("rolls", "casts", "oracle")  # o check/cast/oracle --turn anexam; o montador não escreve
OP_KEYS, EV_KEYS = {"by", "op", "file", "path", "value", "reason", "match"}, {"type", "summary", "actors", "witnesses", "location", "importance"}
NPC_KEYS, KI_KEYS = {"npc", "decision", "uses_knowledge", "perceived", "initiative", "consent", "agent_state"}, \
    {"belief", "about", "source", "via", "confidence", "secret", "accurate", "fact"}
TARGET = (("entities/characters/", ("pc_", "npc_")), ("entities/factions/", ("fac_",)), ("quests/", ("quest_",)), ("world/locations/", ("loc_",)))


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, check=True).stdout


def extract(root: Path, name: str) -> None:
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", BASE, "campaigns/klein_caelwyn"))) as tar:
        tar.extractall(root / "_git", filter="data")
    (root / "_git" / "campaigns" / "klein_caelwyn").rename(root / "campaigns" / name)
    # o log de dados é só acréscimo: o do commit seguinte confere as rolagens dos turnos refeitos
    (root / "campaigns" / name / "dice" / "log.jsonl").write_bytes(git("show", f"{AFTER}:campaigns/klein_caelwyn/dice/log.jsonl"))


def compact(x) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def raw(v) -> str:
    """O valor como o GM o digitaria: texto puro se ele volta igual, senão JSON."""
    if isinstance(v, str) and not v.startswith("-"):
        try:
            json.loads(v)
        except ValueError:
            return v
    return compact(v)


def target(rel: str) -> str:
    for folder, prefixes in TARGET:
        name = rel[len(folder):-5]
        if rel.startswith(folder) and "/" not in name and name.startswith(prefixes):
            return name
    return rel[:-5] if rel.endswith(".json") else rel


def lines_for(orig: dict, scene_loc: str | None, pc: str, narr: Path) -> list[list[str]]:
    """O registro original reescrito em pedaços, com só o que difere do que o montador preenche."""
    out: list[list[str]] = []
    actor = (orig.get("intent") or {}).get("actor")
    for op in orig.get("state_changes") or []:
        if set(op) - OP_KEYS:
            out.append(["set", "state_changes", compact(op), "--append"])
            continue
        line = ["op", op["op"], target(op["file"])] + ([op["path"]] if op.get("path") else [])
        if "value" in op:
            line.append(raw(op["value"]))
        for key in ("reason", "match"):
            if op.get(key):
                line += [f"--{key}", raw(op[key])]
        if op.get("by") != "gm":
            line += ["--by", op["by"]]
        out.append(line)
    loc = (orig.get("scene") or {}).get("location") or scene_loc
    for e in orig.get("events") or []:
        line = ["event", e["type"], e["summary"]]
        if e.get("actors") != ([actor] if actor else []):
            line += ["--actors", ",".join(e.get("actors") or [])]
        if e.get("witnesses"):
            line += ["--witnesses", ",".join(e["witnesses"])]
        extra = {k: v for k, v in e.items() if k not in EV_KEYS}
        if e.get("location") and (e["location"] != loc or e.get("offscreen")):  # fora de cena não tem padrão (24/31 são longe)
            line += ["--location", e["location"]]
        elif not e.get("location"):
            extra["location"] = None
        if e.get("importance", 3) != 3:
            line += ["--importance", str(e["importance"])]
        if extra:
            line += ["--extra", compact(extra)]
        out.append(line)
    own = set((orig.get("assigned") or {}).get("events") or [])
    for d in orig.get("npc_decisions") or []:
        if set(d) - NPC_KEYS:
            out.append(["set", "npc_decisions", compact(d), "--append"])
            continue
        line = ["npc", d["npc"], d.get("decision") or ""]
        if d.get("uses_knowledge"):
            line += ["--uses", ",".join(d["uses_knowledge"])]
        given = d.get("perceived") or []
        if given and not set(given) <= own:  # id do próprio turno o montador põe sozinho (@n)
            line += ["--perceived", ",".join(given)]
        line += [f"--{k}" for k in ("initiative", "consent") if d.get(k)]
        if d.get("agent_state"):
            line += ["--agent-state", compact(d["agent_state"])]
        out.append(line)
    for k in orig.get("knowledge_changes") or []:
        it = k.get("item") or {}
        if k.get("retract") or set(it) - KI_KEYS or not it.get("source"):
            out.append(["set", "knowledge_changes", compact(k), "--append"])
            continue
        line = ["know", k["holder"], it["belief"], "--source", it["source"]]
        if it.get("about"):
            line += ["--about", ",".join(it["about"])]
        for key in ("via", "fact"):
            if it.get(key):
                line += [f"--{key}", it[key]]
        if it.get("confidence", "high") != "high":
            line += ["--confidence", it["confidence"]]
        line += ["--secret"] * bool(it.get("secret")) + ["--false"] * (it.get("accurate") is False)
        out.append(line)
    for f in orig.get("facts") or []:
        if set(f) - {"statement", "about", "tags", "secret", "by", "domain"}:
            out.append(["set", "facts", compact(f), "--append"])
            continue
        line = ["fact", f["statement"]] + (["--about", ",".join(f["about"])] if f.get("about") else []) \
            + (["--tags", ",".join(f["tags"])] if f.get("tags") else []) + ["--secret"] * bool(f.get("secret"))
        line += [x for k in ("by", "domain") if f.get(k) for x in (f"--{k}", f[k])]
        out.append(line)
    if orig.get("menu"):
        out.append(["menu", *orig["menu"]["options"]] + (["--free", orig["menu"]["free"]] if orig["menu"].get("free") != "6. Outra ação (descreva)" else []))
    handled = {"state_changes", "events", "npc_decisions", "knowledge_changes", "facts", "menu", "narrative", "turn", "session",
               "base_revision", "clock_before", "player_input", *POST, *DIRECT}
    blank = {"intent": None, "relevant": True, "consulted": [], "resolution": "", "rumors": [], "mentions": [], "content_flags": [],
             "time": {"advance_minutes": 0}, "scene": {}, "memory": {"episodic": "", "persistent": [], "resolve_persistent": [], "chronicle": None}}
    for key, value in orig.items():
        if key in handled or blank.get(key, object()) == value:
            continue
        if key == "intent":
            out += [["set", f"intent.{k}", raw(v)] for k, v in value.items() if k != "type" and v != {"actor": pc, "targets": [], "summary": ""}.get(k, object())]
        elif key in ("scene", "memory", "time") and isinstance(value, dict):
            out += [["set", f"{key}.{k}", raw(v)] for k, v in value.items() if v != (blank[key] or {}).get(k, object())]
        elif key in ("mentions", "content_flags") and all("," not in str(x) for x in value):
            out.append(["set", key, ",".join(value)])
        elif key == "rumors":
            out += [["set", "rumors", compact(r), "--append"] for r in value]
        else:
            out.append(["set", key, raw(value)])
    if orig.get("narrative"):
        narr.write_text(orig["narrative"], encoding="utf-8")
        out.append(["set", "narrative", "--from", str(narr)])
    return out


def state(root: Path) -> dict:
    """Estado da campanha pelo conteúdo (a ordem das chaves não conta), sem o registro do turno (que o montador
    escreve com outras palavras) e sem o log de dados."""
    out = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and not rel.startswith(("turns/", "dice/")):
            text = p.read_text(encoding="utf-8")
            out[rel] = json.loads(text) if rel.endswith(".json") else text
    return out


def main() -> int:
    root = sandbox("montador")
    from engine import turns
    from engine.apply import ValidationFailed, apply_turn
    from engine.campaign import Campaign
    from engine.universe import clear_cache

    clear_cache()
    for name in ("json", "montador"):
        extract(root, name)
    cj, cm = Campaign.open("json"), Campaign.open("montador")
    ok = True
    total = {"json": 0, "linhas": 0, "fallback": 0, "lotes_s": 0.0}
    print(f"cópia isolada: {root}")
    for tid in TURNS:
        orig = json.loads(git("show", f"{AFTER}:campaigns/klein_caelwyn/turns/{tid}.json").decode("utf-8"))
        proposed = {k: v for k, v in orig.items() if k not in POST}
        proposed["status"] = "proposed"
        cj.write_now(f"turns/{tid}.json", proposed)
        try:
            apply_turn(cj, tid)
        except ValidationFailed as exc:
            print(f"🔴 {tid} original recusado pelo engine atual: {exc.report.codes()}")
            return 1
        new_id, _ = turns.new_turn(cm, orig.get("player_input") or "", orig["intent"].get("type") or "")
        rel = f"turns/{new_id}.json"
        t = cm.load_copy(rel)
        for key in DIRECT:  # o que check/cast/oracle --turn escreveriam
            t[key] = orig.get(key) or []
        cm.write_now(rel, t)
        lines = lines_for(orig, cm.load("scene.json", {}).get("location"), cm.meta["player_character"], root / f"{tid}_narr.md")
        start = time.perf_counter()
        try:
            res = turns.add_pieces(cm, lines)
        except ValidationFailed as exc:
            print(f"🔴 {tid} montado recusado: {exc.report.errors}")
            return 1
        took = time.perf_counter() - start
        apply_turn(cm, new_id)
        same = state(cj.root) == state(cm.root)
        ok &= same
        typed = sum(len(compact(v)) for k, v in orig.items() if k not in POST | set(DIRECT) | {"narrative", "turn", "session",
                                                                                                   "base_revision", "clock_before"})
        built = sum(len(shlex.join(x)) for x in lines if x[:2] != ["set", "narrative"])
        fallback = sum(1 for x in lines if "--append" in x and x[1] in ("state_changes", "npc_decisions", "knowledge_changes", "facts", "events"))
        total["json"] += typed
        total["linhas"] += built
        total["fallback"] += fallback
        total["lotes_s"] += took
        print(f"{'✅' if same else '🔴'} {tid} {orig['intent']['type']}: estado {'igual' if same else 'DIFERENTE'} · "
              f"{len(lines)} pedaços ({fallback} em JSON) · JSON {typed} B × montador {built} B · lote {took:.1f} s"
              + (f" · pendente {[e['code'] for e in res['pending']]}" if res["pending"] else ""))
        cj, cm = Campaign.open("json"), Campaign.open("montador")
        if not same:
            a, b = state(cj.root), state(cm.root)
            for f in sorted(set(a) | set(b)):
                if a.get(f) != b.get(f):
                    print(f"   difere: {f}")
    print(f"total: JSON {total['json']} B × montador {total['linhas']} B ({100 * (1 - total['linhas'] / total['json']):.0f}% a menos), "
          f"{total['fallback']} pedaços em JSON, {total['lotes_s']:.1f} s de lotes")

    # recusas medidas, reencenadas na cópia do montador (nada pode ser gravado)
    turns.new_turn(cm, "reencenação", "social.talk")
    rel = f"turns/{turns.next_turn_id(cm)}.json"
    before = cm.path(rel).read_bytes()
    pc_k = next(i["id"] for i in json.loads(cm.path("knowledge/pc_klein.json").read_text(encoding="utf-8"))["items"])
    for label, batch in (("K de outro dono", ['event social "Klein conversa com Thomas" --witnesses npc_thomas',
                                              f'npc npc_thomas "responde pelo que o Klein sabe" --uses {pc_k}']),
                         ("perceived com descrição", ['event social "Klein tira o disco do nada" --witnesses npc_thomas',
                                                      'npc npc_thomas "se assusta" --perceived "Klein tira o disco do nada"']),
                         ("tipo de evento inventado", ['event magic "Klein acende a lanterna"'])):
        try:
            turns.add_pieces(cm, batch)
            print(f"🔴 {label}: passou")
            ok = False
        except ValidationFailed as exc:
            e = exc.report.errors[0]
            print(f"✅ {label}: [{e['code']}] {e['message'][:160]}")
        ok &= cm.path(rel).read_bytes() == before
    turns.discard_turn(cm, rel)
    print("placar:", "✅ tudo igual" if ok else "🔴 divergiu")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
