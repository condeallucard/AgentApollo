"""A empresa do PC (só o universo com rules/company.json; achado DEV-20261216-SL-79): cargos com a nota do teste,
o ciclo em que todos rolam e entregam, os projetos e os trunfos. O estado é o bloco ``company`` da facção que o PC lidera.

O ciclo segue o modelo do fechamento de domínio (``domain.season_plan``): o comando rola e anexa o registro e as operações ao
turno, e o apply refaz a conta sobre o estado anterior com os mesmos dados.
"""

from __future__ import annotations

import copy
import math

from . import group
from .campaign import Campaign
from .errors import EngineError, Report
from .opt_in import _roll, seeded

LEVERAGE = "world/leverage.json"
START = {"filled": 0, "spent": 0, "crits": 0, "status": "active"}  # o andamento do projeto: só o ciclo o move
DEGREE = {"critical_success": "sucesso crítico", "success": "sucesso", "failure": "falha", "critical_failure": "falha crítica"}


def rules(c: Campaign) -> dict:
    return c.universe.optional_rules("company")


def mine(c: Campaign) -> dict:
    """As facções que o PC lidera com o bloco company."""
    pc = c.meta.get("player_character")
    if not rules(c) or not pc:
        return {}
    return {fid: f for fid, f in c.factions().items() if f.get("leader") == pc and isinstance(f.get("company"), dict)}


def _br(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def _place(c: Campaign, lid: str) -> str:
    return (c.location(lid) or {}).get("name") or lid


def grade_of(roll: dict | None) -> str:
    """A nota da pessoa pela rolagem do teste (rules/company.json#staff.grades)."""
    if not roll or roll.get("degree") not in ("success", "critical_success"):
        return "fora"
    margin = int(roll.get("margin", 0) or 0)
    return "vantagem" if roll["degree"] == "critical_success" or margin >= 10 else "raspando" if margin <= 1 else "limpo"


def _test_roll(c: Campaign, ref: str | None, npc: str) -> dict | None:
    tid, _, rid = str(ref or "").partition(":")
    turn = c.load(f"turns/{tid}.json", {}) if tid.startswith("T") else {}
    return next((r for r in (turn or {}).get("rolls") or [] if r.get("id") == rid and r.get("actor") == npc), None)


def task_problem(c: Campaign, comp: dict, task) -> str | None:
    rule = rules(c)["tasks"]
    if task is None:
        return None
    kinds = ("campanha", "recrutar", "raide", "projeto", "frente")
    kind = task.get("kind") if isinstance(task, dict) else None
    if kind not in kinds:
        return f"a tarefa é uma destas: {' · '.join(rule[k]['form'] for k in kinds)}"
    if kind == "campanha" and not c.location(task.get("where") or ""):
        return f"campanha sem o país: {rule['campanha']['form']}"
    if kind == "raide" and task.get("rank") not in rule["raide"]["min_team"]:
        return f"raide de rank {'|'.join(rule['raide']['min_team'])}: {rule['raide']['form']}"
    if kind == "frente" and task.get("id") not in (comp.get("fronts") or {}):
        return f"a frente '{task.get('id')}' não está aberta (rules/company.json#group.fronts.how)"
    if kind == "projeto" and not any(p.get("id") == task.get("id") for p in comp.get("projects") or []):
        return f"o projeto '{task.get('id')}' não está em company.projects"
    return None


def problems(c: Campaign, fac: dict) -> list[str]:
    """O que está errado no bloco company (validate e apply)."""
    rule, comp = rules(c), fac.get("company")
    if not rule or comp is None:
        return []
    if not isinstance(comp, dict) or not isinstance((comp.get("cycle") or {}).get("last"), int) or not c.location(comp.get("country") or ""):
        return [f"company pede country (um país) e cycle.last (o dia absoluto): {rule['record']}"]
    out, taken, staff = [], set(), rule["staff"]
    for s in comp.get("staff") or []:
        who = s.get("npc") if isinstance(s, dict) else None
        if not c.character(who or ""):
            out.append(f"staff sem npc com ficha: {who} ({staff['how']})")
            continue
        if s.get("level") not in staff["levels"] or not s.get("role") or not s.get("skill") \
                or not isinstance(s.get("salary_week"), int) or not isinstance(s.get("since"), int):
            out.append(f"{who}: role, level ({'|'.join(staff['levels'])}), skill, salary_week e since são obrigatórios")
        want = grade_of(_test_roll(c, s.get("test"), who))
        if s.get("grade") != want:
            out.append(f"{who}: grade {s.get('grade')} ≠ {want}, a nota da rolagem {s.get('test')} ({staff['grades'][want]['when']})")
        if staff["grades"][want].get("trait") and not str(s.get("trait") or "").strip():
            out.append(f"{who}: a nota {want} pede trait: {staff['grades'][want]['trait']}")
        if note := task_problem(c, comp, s.get("task")):
            out.append(f"{who}: {note}")
        elif (pid := (s.get("task") or {}).get("id")) in taken:
            out.append(f"{pid}: um responsável por projeto ou frente")
        elif pid:
            taken.add(pid)
    kinds, scales = rule["projects"]["returns"], rule["projects"]["scales"]
    for p in comp.get("projects") or []:
        want, got = 3 if p.get("charity") else int(rule["projects"]["returns_count"]), set(p.get("returns") or [])
        if p.get("scale") not in scales or not all(p.get(k) for k in ("id", "name", "why")) or not c.location(p.get("country") or ""):
            out.append(f"projeto {p.get('id')}: id, name, why, country e scale ({'|'.join(scales)}) são obrigatórios")
        elif len(got) != want or not got <= set(kinds) or (p.get("charity") and "dinheiro" in got):
            out.append(f"projeto {p['id']}: returns pede {want} de {'|'.join(kinds)}" + (" (caridade: fama, gente e poder)" if p.get("charity") else ""))
    return out


def cycles_due(c: Campaign, fac: dict, day: int | None = None) -> int:
    comp = fac.get("company") or {}
    if not comp.get("staff"):
        return 0
    today = int(c.today() if day is None else day)
    return max(0, (today - int((comp.get("cycle") or {}).get("last", today))) // int(rules(c)["cycle"]["days"]))


def team_need(c: Campaign, comp: dict, rank: str) -> int:
    """Quantos a raide da casa pede (a frente de equipamento corta um quarto)."""
    return math.ceil(int(rules(c)["tasks"]["raide"]["min_team"][rank]) * float(group.levers({"company": comp}, group.cfg(c)).get("team", 1)))


def team_for(c: Campaign, fac: dict, hunters: dict, rank: str) -> tuple[int, bool]:
    """(quantos podem ir, há um do rank do portal): membros com ficha, fora o PC, e os contados em company.hunters."""
    order = [*rules(c)["tasks"]["raide"]["min_team"], "S"]
    count = {r: int(n) for r, n in hunters.items()}
    for m in fac.get("members") or []:
        ch = c.character(m) or {}
        block, _, key = rules(c)["tasks"]["raide"]["rank_path"].partition(".")
        r = (ch.get(block) or {}).get(key)
        if m != c.meta.get("player_character") and ch.get("status") in (None, "alive") and r in order:
            count[r] = count.get(r, 0) + 1
    at = order.index(rank)
    return (sum(n for r, n in count.items() if order.index(r) >= at - 1),
            any(n for r, n in count.items() if order.index(r) >= at))


def _recruits(c: Campaign, hunters: dict, n: int, *seed) -> dict:
    rng, got = seeded(c.meta.get("id"), *seed), {}
    for _ in range(n):
        d = rng(20)
        rank = next(x["rank"] for x in rules(c)["tasks"]["recrutar"]["rank_table"] if d <= x["upto"])
        got[rank] = got.get(rank, 0) + 1
    for r, k in got.items():
        hunters[r] = int(hunters.get(r, 0)) + k
    return got


def _ranks(got: dict) -> str:
    return ", ".join(f"{n} {r}" for r, n in sorted(got.items(), key=lambda x: "SABCDE".index(x[0])) if n) or "ninguém"


class _Books:
    """O que o ciclo muda, enquanto roda: a ficha da empresa, o dinheiro, a fama, quem chega e os trunfos."""

    def __init__(self, c: Campaign, fid: str, fac: dict):
        self.c, self.fid, self.fac, self.rule = c, fid, fac, rules(c)
        self.name = fac.get("name") or fid
        self.comp = copy.deepcopy(fac["company"])
        self.hunters = self.comp.setdefault("hunters", {})
        self.projects = {p["id"]: p for p in self.comp.setdefault("projects", [])}
        self.regions = (c.load("world/fame.json", {}) or {}).get("regions") or {}
        self.fame: dict = {}
        self.net, self.lines, self.due, self.trumps = 0, [], [], []
        self.capital = {k: copy.deepcopy(f["capital"]) for k, f in group.groups(c).items()}
        self.levers, self.front_gain, self.reopen = group.levers(fac, group.cfg(c)), 0, []

    def region(self, loc: str) -> dict:
        return self.fame.setdefault(loc, copy.deepcopy(self.regions.get(loc) or {"renome": 0, "reputacao": 50}))

    def raise_fame(self, loc: str, gain: dict) -> str:
        rec, said = self.region(loc), []
        for k, label, base in (("renome", "renome", 0), ("reputacao", "reputação", 50)):
            if gain.get(k):
                rec[k] = max(0, min(100, int(rec.get(k, base) or 0) + int(gain[k])))
                said.append(f"{label} {int(gain[k]):+d} (agora {rec[k]})")
        return f"{', '.join(said)} em {_place(self.c, loc)}" if said else "passou batida"

    def seed(self, *parts):
        return seeded(self.c.meta.get("id"), self.fid, *parts)


def _campanha(b: _Books, s: dict, degree: str, day: int) -> str:
    t, where = b.rule["tasks"]["campanha"], s["task"]["where"]
    g = t["by_degree"][degree]
    cost = round(int(t["cost"]) * float(b.levers.get("campaign_cost", 1)))
    b.net -= cost
    full = int(b.region(where).get("renome", 0) or 0) >= int(t["full_from"])
    what = b.raise_fame(where, g)
    if g.get("arrival") or (full and degree == "success"):
        b.due.append((day, f"a campanha em {_place(b.c, where)} trouxe alguém que procura a {b.name} pelo que ouviu: um aliado, um "
                           f"investidor ou um candidato a cargo"))
        what += "; alguém vem procurar"
    return f"campanha: {what}; custo −{_br(cost)}"


def _recrutar(b: _Books, s: dict, degree: str, day: int) -> str:
    t, who = b.rule["tasks"]["recrutar"], s["npc"]
    g, got, extra = t["by_degree"][degree], {}, ""
    if g.get("mult"):
        base = _roll(t["base_dice"], b.seed(day, who, "vagas")) + int(b.region(b.comp["country"]).get("renome", 0) or 0) // int(t["per_renome"])
        got = _recruits(b.c, b.hunters, base * int(g["mult"]), b.fid, day, who)
    if g.get("star"):
        rank = "A" if b.seed(day, who, "star")(4) == 4 else "B"
        b.due.append((day, f"um caçador {rank} com nome quer entrar na {b.name}, por um motivo dele: nasce com ficha, e quem decide é o PC"))
        extra = f" e um {rank} de nome, que quer conversar"
    if g.get("trouble"):
        b.due.append((day, f"{b.name}: {g['trouble']}"))
        extra = f"; {g['trouble']}"
    return f"recrutamento: {_ranks(got)}{extra}"


def _raide(b: _Books, s: dict, degree: str, day: int) -> str:
    t, rank, eco = b.rule["tasks"]["raide"], s["task"]["rank"], b.c.universe.rules("economy")
    order, haul, note = list(t["min_team"]), int(eco["raid_haul"]["by_rank"][rank]), ""
    rights = haul // 3 if order.index(rank) >= order.index(t["rights_from"]) else 0
    gain = int(haul * t["haul_by_degree"][degree] * (1 - float(eco["sale_tax"][eco["sale_tax"]["seller"]["member"]])) * float(t["company_share"])) - rights
    b.net += gain
    if degree == "critical_failure":
        left = lost = min(_roll(t["losses"], b.seed(day, s["npc"], "perdas")), sum(int(x) for x in b.hunters.values()))
        for r in order:
            cut = min(left, int(b.hunters.get(r, 0)))
            if cut:
                b.hunters[r], left = int(b.hunters[r]) - cut, left - cut
        if lost:
            b.due.append((day, f"{b.name}: a raide {rank} deu errado, {lost} caçador(es) não voltaram inteiros, e a família espera notícia"))
            note = f"; {lost} caçador(es) fora da conta"
    return f"raide {rank}: {'+' if gain >= 0 else '−'}{_br(abs(gain))}{note}"


def _projeto(b: _Books, s: dict, degree: str, day: int) -> str:
    p = b.projects[s["task"]["id"]]
    scale, rush = b.rule["projects"]["scales"][p["scale"]], b.rule["projects"]["rush"] if p.get("rush") else None
    cost = round(int(scale["cost_cycle"]) * (int(rush["cost_mult"]) if rush else 1) * float(b.levers.get("project_cost", 1)))
    parts = int(b.rule["tasks"]["projeto"]["parts"][degree])
    parts += int(rush["extra_parts"]) if rush and parts else 0
    b.net -= cost
    p["spent"] = int(p.get("spent", 0)) + cost
    p["crits"] = int(p.get("crits", 0)) + (degree == "critical_success")
    p["filled"] = min(int(scale["segments"]), int(p.get("filled", 0)) + parts)
    said = f"{p['name']}: {p['filled']}/{scale['segments']}; custo −{_br(cost)}"
    if p["filled"] >= int(scale["segments"]):
        p["status"], s["task"] = "done", None
        said += f"\n   🏁 {p['name']} pronto: {_finish(b, p, day)}"
    return said


def _finish(b: _Books, p: dict, day: int) -> str:
    """O projeto cheio paga na hora o que prometeu (rules/company.json#projects.returns)."""
    table, returns, said = b.rule["projects"]["returns"], list(p["returns"]), []
    if p.get("crits") and not p.get("charity"):
        returns += [k for k in ("poder", "dinheiro", "fama", "gente") if k not in returns][:1]
    if "dinheiro" in returns:
        money = int(int(p["spent"]) * float(table["dinheiro"]["mult"]))
        b.net += money
        said.append(f"+{_br(money)}")
    if "fama" in returns:
        world = table["fama"]["mundo_where"]
        mult = 2 if p.get("crits") and p.get("charity") else 1
        said.append(b.raise_fame(world if p["scale"] == "mundo" and b.c.location(world) else p["country"],
                                 {k: v * mult for k, v in table["fama"]["by_scale"][p["scale"]].items()}))
    if "gente" in returns:
        said.append("caçadores: " + _ranks(_recruits(b.c, b.hunters, int(table["gente"]["by_scale"][p["scale"]]), b.fid, day, p["id"])))
    if "poder" in returns:
        gives = b.rule["leverage"]["by_scale"][p["scale"]]
        b.trumps.append({"id": f"trunfo_{p['id']}", "scale": p["scale"], "country": p["country"], "source": f"{p['name']} ({b.fid})",
                         "gives": gives, "since": day, "status": "open"})
        said.append(f"🃏 trunfo em {_place(b.c, p['country'])}: {gives}")
    return "; ".join(said)


WORK = {"campanha": _campanha, "recrutar": _recrutar, "raide": _raide, "projeto": _projeto, "frente": group.front_work}


def plan(c: Campaign, fid: str, roll_for) -> dict:
    """Os ciclos vencidos da facção: ``roll_for(chave, pessoa, perícia, cd, modo, propósito)`` dá a rolagem. Devolve o
    registro do turno, as operações e as linhas para a mesa."""
    rule, fac = rules(c), c.faction(fid)
    if not rule or fac is None or not isinstance(fac.get("company"), dict):
        raise EngineError("COMPANY_ABSENT", f"{fid}: sem o bloco company. {rule.get('record', 'Este universo não tem rules/company.json')}")
    if bad := problems(c, fac):
        raise EngineError("COMPANY", f"{fid}: " + " · ".join(bad))
    every, n = int(rule["cycle"]["days"]), cycles_due(c, fac)
    start = int(fac["company"]["cycle"]["last"])
    if not n:
        raise EngineError("COMPANY_CYCLE_EARLY", f"{fid}: " + (f"o próximo ciclo fecha no dia absoluto {start + every} (hoje é {c.today()})"
                                                              if fac["company"].get("staff") else "ninguém em company.staff"))
    b, rolled, pc = _Books(c, fid, fac), {}, c.meta.get("player_character")
    for k in range(1, n + 1):
        day = start + every * k
        staff = [s for s in b.comp.get("staff") or [] if int(s["since"]) < day]
        pay = sum(math.ceil(int(s["salary_week"]) * every / 7) for s in staff)
        b.net -= pay
        b.lines.append(f"🏢 {b.name}, ciclo do dia {day}: folha −{_br(pay)}")
        for s in staff:
            who, task, ch = s["npc"], s.get("task") or {}, c.character(s["npc"]) or {}
            label = f"   {(ch.get('profile') or {}).get('name', who)} ({s['role']})"
            if not task or ch.get("status") not in (None, "alive") \
                    or (task["kind"] == "projeto" and b.projects[task["id"]].get("status", "active") != "active"):
                b.lines.append(f"{label}: sem tarefa, nada rendeu")
                continue
            if task["kind"] == "raide":
                able, lead = team_for(c, fac, b.hunters, task["rank"])
                need = team_need(c, b.comp, task["rank"])
                if able < need or not lead:
                    b.lines.append(f"{label}: sem equipe para o {task['rank']} ({able} de {need}{'' if lead else ', nenhum ' + task['rank']}); não saiu")
                    continue
            key = f"{k}:{who}"
            roll = roll_for(key, who, s["skill"], f"rule:company#cycle.dc.{s['level']}", {"vantagem": "adv", "fora": "dis"}.get(s["grade"], "normal"),
                            f"trabalho: {s['role']}")
            rolled[key], degree = roll["id"], roll["degree"]
            if s["grade"] == "raspando" and degree == "failure":
                degree = "critical_failure"
            b.lines.append(f"{label}: 🎲 {roll['total']} contra {roll['dc']}, {DEGREE[degree]}. {WORK[task['kind']](b, s, degree, day)}")
        group.cycle(b, day)
    b.lines += group.news(c, start) if b.capital else []
    b.comp["cycle"]["last"] = start + every * n
    purse = int(((c.character(pc) or {}).get("money") or {}).get("copper", 0) or 0)
    if purse + b.net < 0:
        raise EngineError("COMPANY_BROKE", f"{fid}: o ciclo custa {_br(-b.net)} e a bolsa tem {_br(purse)}: pare um projeto ou uma campanha (task null) antes")
    b.lines.append(f"   total {'+' if b.net >= 0 else '−'}{_br(abs(b.net))}; bolsa {_br(purse + b.net)}")
    fronts = group.cfg(c).get("fronts") or {}
    if fronts and purse + b.net >= int(fronts["idle_from"]) * int(fronts["min_capital"]):
        b.lines.append(f"   💰 dinheiro parado: um projeto, uma frente nova ou parte de outra empresa, e a Diretoria traz a proposta "
                       f"(engine group {c.id}; rules/company.json#group)")
    return {"record": {"company": fid, "from": start, "to": start + every * n, "rolls": rolled, "net": b.net}, "ops": _ops(c, b, pc), "lines": b.lines}


def _ops(c: Campaign, b: _Books, pc: str) -> list[dict]:
    def op(kind, file, path, value):
        return {"by": "gm", "op": kind, "file": file, **({"path": path} if path else {}), "value": value, "reason": f"empresa:{b.fid}"}
    ops = [op("set", f"entities/factions/{b.fid}.json", "company", b.comp)]
    if b.net:
        ops.append(op("inc", c.character_path(pc), "money.copper", b.net))
    ops += [op("set", "world/fame.json", f"regions.{loc}", rec) for loc, rec in sorted(b.fame.items())
            if rec != (b.regions.get(loc) or {"renome": 0, "reputacao": 50})]
    ops += [op("append", "agent_state/world.json", "scheduled", {"id": f"EMPRESA_{b.fid}_{day}_{i}", "day": c.today(), "status": "due", "reminder": True,
                                                                 "consequence_of": b.fid, "description": text})
            for i, (day, text) in enumerate(b.due, 1)]
    ops += [op("set", f"entities/factions/{fid}.json", "capital", cap) for fid, cap in sorted(b.capital.items()) if cap != c.faction(fid)["capital"]]
    ops += [op("set", LEVERAGE, f"leverage[id={x['id']}].status", "open") for x in (c.load(LEVERAGE, {}) or {}).get("leverage") or []
            if x.get("id") in b.reopen and x.get("status") == "spent"]
    if b.trumps and c.exists(LEVERAGE):
        ops += [op("append", LEVERAGE, "leverage", x) for x in b.trumps]
    elif b.trumps:
        ops.append(op("create", LEVERAGE, None, {"leverage": b.trumps}))
    return ops


def run_cycle(c: Campaign, fid: str, turn: str, rng=None) -> dict:
    """``engine company <c> <fac> --cycle --turn``: rola, anexa o registro e as operações ao turno proposto."""
    from .apply_base import turn_rel
    from .checks import run_check

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa ciclo a turno proposto ({turn})")
    if any(r.get("company") == fid for r in data.get("company_cycles") or []):
        raise EngineError("COMPANY_CYCLE_TWICE", f"{fid} já fechou o ciclo neste turno")
    plan(c, fid, lambda *_: {"id": "r0", "degree": "critical_failure", "total": 0, "dc": 0})  # a recusa vem antes do dado

    def roll_for(key, who, skill, dc, mode, purpose):
        run_check(c, who, None, dc, skill=skill, mode=mode, purpose=purpose, turn=turn, rng=rng)
        return c.load(rel)["rolls"][-1]
    got = plan(c, fid, roll_for)
    data = c.load_copy(rel)
    data.setdefault("company_cycles", []).append(got["record"])
    data.setdefault("state_changes", []).extend(got["ops"])
    c.write_now(rel, data)
    return got


def check_cycles(c: Campaign, turn: dict, rep: Report) -> None:
    """apply, antes das operações: refaz o ciclo com os dados do turno e recusa o ciclo esquecido."""
    if not rules(c):
        return
    rolls, want, done = {r.get("id"): r for r in turn.get("rolls") or []}, [], set()
    for rec in turn.get("company_cycles") or []:
        fid = rec.get("company")
        done.add(fid)
        try:
            fresh = plan(c, fid, lambda key, *_, rec=rec: rolls[rec["rolls"][key]])
        except (KeyError, EngineError) as exc:
            rep.error("COMPANY_CYCLE", f"{fid}: {getattr(exc, 'message', None) or f'falta a rolagem {exc}'} (descarte o turno e refaça com engine company)")
            continue
        want += fresh["ops"]
        if fresh["record"] != rec:
            rep.error("COMPANY_CYCLE", f"{fid}: a conta do ciclo não bate com o estado (descarte o turno e refaça com engine company)")
    have = [o for o in turn.get("state_changes") or [] if str(o.get("reason") or "").startswith("empresa:")]

    def key(o):
        return str([o.get(k) for k in ("op", "file", "path", "value", "reason")])
    if sorted(map(key, have)) != sorted(map(key, want)):
        rep.error("COMPANY_CYCLE", "operação com reason empresa:… só sai do engine company --cycle, sem mudança à mão")
    if str((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.", "combat.")):
        return
    late = [fid for fid, f in mine(c).items() if fid not in done and cycles_due(c, f, c.today() - int(rules(c)["cycle"]["grace_days"]))]
    if late:
        rep.error("COMPANY_CYCLE_DUE", f"ciclo vencido: engine company {c.meta.get('id')} {late[0]} --cycle --turn {turn.get('turn')} rola a equipe, "
                                       f"paga a folha e entrega (rules/company.json#cycle)")


def check_sheets(c: Campaign, turn: dict, rep: Report, originals: dict) -> None:
    """apply, depois das operações: o bloco certo, o andamento só pelo ciclo, e o trunfo gasto com o que mudou."""
    if not rules(c):
        return
    cycled, ops = {r.get("company") for r in turn.get("company_cycles") or []}, turn.get("state_changes") or []
    for rel, before in originals.items():
        if rel.startswith("entities/factions/"):
            fac = c.load(rel) or {}
            for p in problems(c, fac) + group.problems(c, fac):
                rep.error("COMPANY", f"{rel}: {p}")
            old, new = (before or {}).get("company") or {}, fac.get("company") or {}
            was = {p.get("id"): p for p in old.get("projects") or []}
            moved = [str(p.get("id")) for p in new.get("projects") or [] if any(
                p.get(k, v) != (was.get(p.get("id")) or START).get(k, v) and not (k == "status" and p.get(k) in ("active", "stopped"))
                for k, v in START.items())]
            if fac.get("id") not in cycled and (moved or (old and old.get("cycle") != new.get("cycle"))):
                rep.error("COMPANY_HAND", f"{rel}: {', '.join(moved) or 'cycle'} só anda pelo engine company --cycle")
        elif rel == LEVERAGE:
            was = {x.get("id"): x for x in (before or {}).get("leverage") or []}
            spent = [x["id"] for x in (c.load(rel) or {}).get("leverage") or [] if x.get("status") == "spent"
                     and (was.get(x["id"]) or {}).get("status") == "open"]
            said = any(str(o.get("reason") or "").startswith("trunfo:") and len(str(o["reason"]).split()) >= 4 for o in ops if o.get("file") == rel)
            if spent and not (said and (turn.get("facts") or any(o.get("file") != rel for o in ops))):
                rep.error("LEVERAGE_EFFECT", f"{', '.join(spent)}: {rules(c)['leverage']['spend']}")


def open_leverage(c: Campaign) -> list[dict]:
    return [x for x in (c.load(LEVERAGE, {}) or {}).get("leverage") or [] if x.get("status") == "open"] if rules(c) else []


def _task_text(c: Campaign, comp: dict, task: dict | None) -> str:
    if not task:
        return "sem tarefa"
    if task["kind"] == "projeto":
        return "projeto " + next((p.get("name") or p["id"] for p in comp.get("projects") or [] if p.get("id") == task["id"]), task["id"])
    return {"campanha": f"campanha em {_place(c, task.get('where') or '')}", "recrutar": "recruta caçadores",
            "raide": f"raide {task.get('rank')} da casa", "frente": f"toca a frente {task.get('id')}"}[task["kind"]]


def text(c: Campaign, fid: str | None = None) -> str:
    """O estado: quem faz o quê, projetos, caçadores, trunfos e o próximo ciclo."""
    rule, out = rules(c), []
    if not rule:
        return "este universo não tem rules/company.json"
    for x, f in mine(c).items():
        if fid not in (None, x):
            continue
        comp = f["company"]
        out.append(f"🏢 {f.get('name', x)} ({x}) · próximo ciclo no dia absoluto {int(comp['cycle']['last']) + int(rule['cycle']['days'])} (hoje {c.today()})")
        out += [f"   {s['npc']} · {s.get('role')} · {s.get('grade')}" + (f" («{s['trait']}»)" if s.get("trait") else "")
                + f" · {_br(s.get('salary_week', 0))}/semana · {_task_text(c, comp, s.get('task'))}" for s in comp.get("staff") or []]
        out += [f"   {p['id']} «{p['name']}» {p.get('filled', 0)}/{rule['projects']['scales'][p['scale']]['segments']} · {p['scale']} · "
                f"{_place(c, p['country'])} · devolve {', '.join(p['returns'])} · {p.get('status', 'active')}" for p in comp.get("projects") or []]
        out += [f"   frente {k}: capital {_br(v['capital'])} em {_place(c, v['country'])}" for k, v in (comp.get("fronts") or {}).items()]
        if any((comp.get("hunters") or {}).values()):
            out.append(f"   caçadores sem ficha: {_ranks(comp['hunters'])}")
    out += [f"   🃏 {x['id']} ({_place(c, x['country'])}, {x['scale']}): {x['gives']}" for x in open_leverage(c)]
    return "\n".join(out) or f"nenhuma empresa do PC. {rule['record']}"


def turn_line(c: Campaign) -> str | None:
    """🏢 no turn new: o ciclo vencido, com o comando, e quem está sem tarefa. Sem nada a dizer, nada."""
    out = []
    for fid, f in mine(c).items():
        if cycles_due(c, f):
            out.append(f"🏢 {f.get('name', fid)}: ciclo vencido → engine company {c.meta.get('id')} {fid} --cycle --turn <T> (recusa amanhã)")
        if idle := [s["npc"] for s in f["company"].get("staff") or [] if not s.get("task")]:
            out.append(f"🏢 {f.get('name', fid)}: sem tarefa, sem render: {', '.join(idle)} (o jogador escolhe: rules/company.json#tasks)")
    return "\n".join(out) or None
