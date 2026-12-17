"""Detector de sistema raso: lê uma mesa jogada e aponta onde o sistema existe no papel e nada muda no jogo.

    python dev/raso.py <pasta da campanha> [--dias 23]

Oito sinais, cada um com o porquê (achado DEV-20261216-SL-79: 'muito sistema, mas tudo raso demais'). É suspeita, nunca
sentença: o Dev abre o assunto inteiro, e o autor decide. Roda no começo de toda leva de achado e depois do ensaio dela.
"""
from __future__ import annotations

import ast
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WRITERS = {"validate", "apply", "apply_base", "ops", "memory", "cli", "turns"}  # gravar, conferir e imprimir não é usar
NOISE = re.compile(r"encounter|locations|\.(day|turn|minute|age|id|since|last)$|qty|weight|established|next_tick|height|xp$")


def load(path: Path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def numbers(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from numbers(v, f"{path}.{k}")
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        yield path, value


def applied(camp: Path) -> list[dict]:
    return [t for t in (load(f) for f in sorted(camp.glob("turns/T*.json"))) if t.get("status") == "applied"]


def moves(turns: list[dict]) -> dict:
    """{(tipo de arquivo, campo): [subiu, desceu, último valor]}: cada número que a mesa gravou."""
    out, seen = collections.defaultdict(lambda: [0, 0, None]), {}
    for t in turns:
        for o in t.get("state_changes") or []:
            file, path = str(o.get("file")), str(o.get("path") or "")
            kind = re.sub(r"(npc|tropa|loc|fac|quest)_\w+", r"\1", file)
            base = re.sub(r"(npc|loc|fac)_\w+", "*", re.sub(r"\[[^\]]*\]", "[]", path))
            for sub, v in numbers(o.get("value")):
                key = (kind, (base + sub).strip("."))
                if NOISE.search(key[0] + "." + key[1]):
                    continue
                row, where = out[key], (file, path + sub)
                delta = v if o.get("op") == "inc" else v - seen.get(where, v)
                row[0] += delta > 0
                row[1] += delta < 0
                if o.get("op") != "inc":
                    seen[where] = row[2] = v
    return out


def only_up(mv: dict) -> list[str]:
    return [f"{k[0].split('/')[-1]} {k[1]}: subiu {up}×, nunca desceu" + (f", está em {last}" if last is not None else "")
            for k, (up, down, last) in sorted(mv.items(), key=lambda x: -x[1][0]) if up >= 5 and not down]


def unread(mv: dict) -> list[str]:
    code = {f.stem: f.read_text(encoding="utf-8") for f in (ROOT / "engine").glob("*.py") if f.stem not in WRITERS}
    out = []
    for k, (up, down, _) in sorted(mv.items(), key=lambda x: -sum(x[1][:2])):
        field = k[1].split(".")[-1].strip("[]")
        if re.search(r"attributes|mechanics|daily_quest", k[1]):  # o engine lê o atributo pelo papel dele, sem o nome no código
            continue
        if up + down >= 3 and field not in ("", "*") and not any(re.search(rf"[\"'.]{re.escape(field)}\b", s) for s in code.values()):
            out.append(f"{k[0].split('/')[-1]} {k[1]}: mudou {up + down}×, e nenhuma regra do engine lê")
    return out


def idle_money(camp: Path, turns: list[dict], pc: str) -> list[str]:
    flow, purse = collections.defaultdict(lambda: [0, 0]), (load(camp / f"entities/characters/{pc}.json", {}) or {}).get("money") or {}
    days = [int((t.get("clock_before") or {}).get("absolute_day", 0) or 0) for t in turns]
    for t, day in zip(turns, days):
        for o in t.get("state_changes") or []:
            m = re.fullmatch(r"money\.(\w+)", str(o.get("path") or ""))
            if m and pc in str(o.get("file")) and o.get("op") == "inc" and day >= days[-1] - 7:
                flow[m.group(1)][o["value"] < 0] += abs(o["value"])
    return [f"{coin}: entrou {got:,} e saiu {spent:,} nos últimos 7 dias; {purse.get(coin, 0):,} parados" for coin, (got, spent) in flow.items()
            if got and spent < got / 4]


def unused_rules(camp: Path, turns: list[dict], universe: str) -> list[str]:
    said = " ".join(json.dumps(t, ensure_ascii=False) for t in turns)
    out = []
    for f in sorted((ROOT / "universes" / universe / "rules").glob("*.json")):
        keys = [k for k, v in load(f).items() if isinstance(v, dict) and k not in ("source", "situations")]
        never = [k for k in keys if f"#{k}" not in said]
        if never and f.stem != "index":
            out.append(f"{f.name}: {len(never)} de {len(keys)} blocos sem uma citação: {', '.join(never)}")
    return out


def stuck_clocks(camp: Path, horizon: int) -> list[str]:
    out = []

    def walk(x, where):
        if isinstance(x, dict):
            if isinstance(x.get("segments"), int) and "filled" in x:
                left = x["segments"] - int(x["filled"] or 0)
                days = left * int(x.get("cadence_days") or 0)
                if left > 0 and (not days or days > horizon):
                    out.append(f"{where}: {x['filled']}/{x['segments']}, " + (f"enche em {days} dias" if days else "sem cadência: só anda à mão"))
            for k, v in x.items():
                walk(v, f"{where}.{x.get('id') or k}" if isinstance(v, (dict, list)) else where)
        elif isinstance(x, list):
            for v in x:
                walk(v, where)
    for f in [*camp.glob("entities/factions/*.json"), camp / "threads.json", camp / "world/political_map.json"]:
        walk([x for x in (load(f) or {}).get("threads", []) if x.get("status") == "active"] if f.name == "threads.json" else load(f, {}), f.stem)
    for f in camp.glob("world/locations/*.json"):
        if not (load(f) or {}).get("closed"):
            walk(load(f), f.stem)
    return out


def flat_tests(turns: list[dict]) -> list[str]:
    out = []
    for t in turns:
        told = json.dumps([t.get(k) for k in ("state_changes", "facts", "events", "knowledge_changes", "company_cycles")], ensure_ascii=False)
        for r in t.get("rolls") or []:
            if r.get("skill") and r.get("degree") in ("critical_success", "critical_failure") and not re.search(rf"\b{r.get('id')}\b", told):
                out.append(f"{t['turn']} {r['id']}: {r.get('actor')} {r['skill']} {r['degree']} ({r.get('purpose') or 'sem propósito'}), e nada no turno o cita")
    return out


def forgotten(camp: Path, turns: list[dict]) -> list[str]:
    today = int((load(camp / "world/clock.json", {}) or {}).get("absolute_day", 0))
    recent = " ".join(json.dumps(t, ensure_ascii=False) for t in turns[-40:])
    out = [f"fio ativo fora dos últimos 40 turnos: {t['id']} ({t.get('title')})" for t in (load(camp / "threads.json", {}) or {}).get("threads", [])
           if t.get("status") == "active" and t["id"] not in recent and str(t.get("title")) not in recent]
    old = [s["id"] for s in (load(camp / "agent_state/world.json", {}) or {}).get("scheduled", []) if s.get("status") == "due" and today - int(s.get("day", today)) > 3]
    return out + ([f"{len(old)} devido(s) há mais de 3 dias: {', '.join(old[:12])}"] if old else [])


def lifeless(camp: Path, turns: list[dict]) -> list[str]:
    """Quem nasceu há mais de 40 turnos aplicados e nunca mais mudou: facção parada, e NPC com objetivo que nenhum turno andou."""
    made, moved, out = {}, collections.Counter(), []
    for n, t in enumerate(turns):
        for o in t.get("state_changes") or []:
            who = Path(str(o.get("file") or "")).stem
            if o.get("op") == "create" or who not in made:
                made.setdefault(who, n)
            if o.get("op") != "create":
                moved[who] += 1
    for rec in ((load(camp / "world/civic.json", {}) or {}).get("countries") or {}).values():  # o governo anda pelo tick, sem operação no turno
        moved[rec["offices"]["associacao"].get("faction")] += 1
    names = {p.stem: load(p) or {} for p in camp.glob("entities/factions/*.json")}
    for fid, fac in names.items():
        if not moved[fid] and len(turns) - made.get(fid, 0) > 40:
            out.append(f"facção {fid} ({fac.get('name')}): nenhuma mudança gravada em {len(turns) - made.get(fid, 0)} turnos")
    return out


def talks() -> dict[str, set]:
    """{sistema: os que ele lê ou mexe junto}: a mesma função do engine toca os dois (dev/mapa.json#systems)."""
    systems, out = load(ROOT / "dev/mapa.json")["systems"], collections.defaultdict(set)
    for f in (ROOT / "engine").glob("*.py"):
        if f.stem in WRITERS - {"apply", "memory"}:
            continue
        src = f.read_text(encoding="utf-8")
        lines = src.splitlines()
        for fn in (n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef)):
            hit = [s for s, rx in systems.items() if re.search(rx, "\n".join(lines[fn.lineno - 1:fn.end_lineno]))]
            for s in hit:
                out[s] |= set(hit) - {s}
    return {s: out[s] for s in systems}


def islands(got: dict[str, set]) -> list[str]:
    return sorted(s for s, others in got.items() if len(others) <= 2)


def unlinked() -> list[str]:
    got = talks()
    return [f"ilha: {s} só conversa com {', '.join(sorted(got[s])) or 'ninguém'}" for s in islands(got)] + \
        [f"{w['a']} × {w['b']}: {w['why']}" for w in load(ROOT / "dev/mapa.json")["wanted"] if w["status"] == "aberta"]


def report(camp: Path, horizon: int = 23) -> dict[str, list[str]]:
    meta, turns = load(camp / "campaign.json"), applied(camp)
    mv = moves(turns)
    return {"1. número que só sobe": only_up(mv),
            "2. número que nenhuma regra lê": unread(mv),
            "3. dinheiro que entra e não tem onde gastar": idle_money(camp, turns, meta["player_character"]) if turns else [],
            "4. regra que a mesa nunca usou": unused_rules(camp, turns, meta["universe"]),
            f"5. relógio que não enche em {horizon} dias": stuck_clocks(camp, horizon),
            "6. teste extremo que não mudou nada": flat_tests(turns),
            "7. fio ou dívida esquecida": forgotten(camp, turns),
            "8. sistema que não conversa com outro": unlinked(),
            "9. coisa sem vida própria": lifeless(camp, turns)}


if __name__ == "__main__":
    args = sys.argv[1:]
    for title, rows in report(Path(args[0]), int(args[2]) if args[1:2] == ["--dias"] else 23).items():
        print(f"\n## {title}: {len(rows)}")
        print("\n".join("- " + r for r in rows) or "- nada")
