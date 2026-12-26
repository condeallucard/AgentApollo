"""A empresa do PC (só o universo com rules/company.json; achado DEV-20261216-SL-79): cargos com a nota do teste,
o ciclo em que todos rolam e entregam, os projetos e os trunfos. O estado é o bloco ``company`` da facção que o PC lidera.

O ciclo segue o modelo do fechamento de domínio (``domain.season_plan``): o comando rola e anexa o registro e as operações ao
turno, e o apply refaz a conta sobre o estado anterior com os mesmos dados.
"""

from __future__ import annotations

import copy
import math
import re

from . import civic, fame, firm, group, house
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
        ooc = str(s.get("test") or "").startswith("ooc:")
        if ooc and not re.match(r"\s*/?ooc\b", str(c.load(f"turns/{s['test'][4:]}.json", {}).get("player_input") or ""), re.I):
            out.append(f"{who}: test {s['test']} cita um turno sem OOC do jogador ({staff['by_player']})")
        want = s.get("grade") if ooc and s.get("grade") in staff["grades"] else grade_of(_test_roll(c, s.get("test"), who))
        if s.get("grade") != want:
            out.append(f"{who}: grade {s.get('grade')} ≠ {want}, a nota da rolagem {s.get('test')} ({staff['grades'][want]['when']})")
        if staff["grades"][want].get("trait") and not str(s.get("trait") or "").strip():
            out.append(f"{who}: a nota {want} pede trait: {staff['grades'][want]['trait']}")
        if s.get("job") and s["job"] not in rule["jobs"]["kinds"]:
            out.append(f"{who}: job {s['job']} não é um ofício ({'|'.join(rule['jobs']['kinds'])})")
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
    return out + house.problems(c, rule, comp)


def cycles_due(c: Campaign, fac: dict, day: int | None = None) -> int:
    comp = fac.get("company") or {}
    if not comp.get("staff"):
        return 0
    today = int(c.today() if day is None else day)
    return max(0, (today - int((comp.get("cycle") or {}).get("last", today))) // int(rules(c)["cycle"]["days"]))


def team_need(c: Campaign, comp: dict, rank: str) -> int:
    """Quantos a raide da casa pede (a frente de equipamento corta um quarto)."""
    return math.ceil(int(rules(c)["tasks"]["raide"]["min_team"][rank]) * float(group.levers({"company": comp}, group.cfg(c)).get("team", 1)))


def with_members(c: Campaign, fac: dict, hunters: dict) -> dict:
    """Os caçadores da casa por rank: os membros com ficha, fora o PC, e os contados em company.hunters."""
    order = [*rules(c)["tasks"]["raide"]["min_team"], "S"]
    count = {r: int(n) for r, n in hunters.items()}
    for m in fac.get("members") or []:
        ch = c.character(m) or {}
        block, _, key = rules(c)["tasks"]["raide"]["rank_path"].partition(".")
        r = (ch.get(block) or {}).get(key)
        if m != c.meta.get("player_character") and ch.get("status") in (None, "alive") and r in order:
            count[r] = count.get(r, 0) + 1
    return count


def team_for(c: Campaign, fac: dict, hunters: dict, rank: str) -> tuple[int, bool]:
    """(quantos podem ir, há um do rank do portal)."""
    order, count = [*rules(c)["tasks"]["raide"]["min_team"], "S"], with_members(c, fac, hunters)
    at = order.index(rank)
    return (sum(n for r, n in count.items() if order.index(r) >= at - 1),
            any(n for r, n in count.items() if order.index(r) >= at))


def _recruits(c: Campaign, hunters: dict, n: int, *seed, bonus: int = 0) -> dict:
    rng, got = seeded(c.meta.get("id"), *seed), {}
    for _ in range(n):
        d = min(20, rng(20) + bonus)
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
        self.regions = firm.pc_regions(c)
        self.fame: dict = {}  # o que muda na fama do PC; a da casa mora em self.pub (rules/company.json#firm)
        self.firm, self.fans = self.rule["firm"], int((c.load(firm.FAME, {}) or {}).get("followers", 0) or 0)
        self.moved: dict = {}  # a variação e a jogada de cada empresa no ciclo, para o placar
        self.newborn: dict = {}  # as da obra no país da casa que ainda não tinham ficha
        self.firms: dict = {}  # a vida pública de cada rival que mexeu
        self.pub, self.post, self.stories, self.news, self.moods = firm.public(c, fac), None, [], [], {}
        self.start_cash = self.cash = int(self.comp.get("cash", 0) or 0)
        self.purse, self.lines, self.due, self.trumps = 0, [], [], []  # purse: o que o PC recebe como dono de outras empresas
        self.lead, self.taken = None, {}  # como a direção foi no ciclo; os lotes do quadro que a casa pegou
        self.capital = {k: copy.deepcopy(f["capital"]) for k, f in group.groups(c).items()}
        self.levers, self.front_gain, self.reopen = group.levers(fac, group.cfg(c)), 0, []
        group.enroll(self)

    def region(self, loc: str) -> dict:
        """A fama da casa no lugar."""
        return self.pub["fame"].setdefault(loc, dict(firm.BLANK))

    def pc_region(self, loc: str) -> dict:
        return self.fame.setdefault(loc, copy.deepcopy(self.regions.get(loc) or dict(firm.BLANK)))

    def best(self, loc: str) -> dict:
        """Quem bate à porta veio pela casa ou pelo dono: vale o nome maior dos dois."""
        return max(self.region(loc), self.pc_region(loc), key=lambda r: int(r.get("renome", 0) or 0))

    def raise_fame(self, loc: str, gain: dict) -> str:
        rec, said = self.region(loc), []
        for k, label, base in (("renome", "renome", 0), ("reputacao", "reputação", 50)):
            if gain.get(k):
                rec[k] = max(0, min(100, int(rec.get(k, base) or 0) + int(gain[k])))
                said.append(f"{label} {int(gain[k]):+d} (agora {rec[k]})")
        return f"{', '.join(said)} em {_place(self.c, loc)}{firm.to_owner(self, loc, gain)}" if said else "passou batida"

    def trump(self, tid: str, scale: str, country: str, source: str, day: int) -> str:
        gives = self.rule["leverage"]["by_scale"][scale]
        self.trumps.append({"id": f"trunfo_{tid}", "scale": scale, "country": country, "source": f"{source} ({self.fid})", "gives": gives,
                            "since": day, "status": "open"})
        return f"🃏 trunfo em {_place(self.c, country)}: {gives}"

    def seed(self, *parts):
        return seeded(self.c.meta.get("id"), self.fid, *parts)


def _campanha(b: _Books, s: dict, degree: str, day: int) -> str:
    t, where = b.rule["tasks"]["campanha"], s["task"]["where"]
    g = t["by_degree"][degree]
    cost = round(int(t["cost"]) * float(b.levers.get("campaign_cost", 1)))
    if cost > b.cash:
        return f"campanha parada: custa {_br(cost)}, e o caixa tem {_br(b.cash)}"
    b.cash -= cost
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
        renome = int(b.best(b.comp["country"]).get("renome", 0) or 0)
        base, step = _roll(t["base_dice"], b.seed(day, who, "vagas")) + renome // int(t["per_renome"]) + firm.walk_ins(b), (fame.step_of(b.c, renome) or {}).get("id")
        got = _recruits(b.c, b.hunters, base * int(g["mult"]), b.fid, day, who, bonus=int(t["fame"]["bonus"].get(step, 0)))
    if g.get("star"):
        rank = "A" if b.seed(day, who, "star")(4) == 4 else "B"
        b.due.append((day, f"um caçador {rank} com nome quer entrar na {b.name}, por um motivo dele: nasce com ficha, e quem decide é o PC"))
        extra = f" e um {rank} de nome, que quer conversar"
    if g.get("trouble"):
        b.due.append((day, f"{b.name}: {g['trouble']}"))
        extra = f"; {g['trouble']}"
    return f"recrutamento: {_ranks(got)}{extra}{house.door(b, degree, day, who)}"


def raid_gain(b: _Books, rank: str, degree: str) -> tuple[int, int]:
    """(o que o portal deixa para a casa, o direito que ela paga): o resto do saque é da equipe."""
    t, eco = b.rule["tasks"]["raide"], b.c.universe.rules("economy")
    order, haul = list(t["min_team"]), int(eco["raid_haul"]["by_rank"][rank])
    trained = 1 + int(b.comp.get("training", 0)) * float(b.rule["jobs"]["kinds"]["instrutor"]["haul_per_level"])
    tax = civic.tax(b.c, eco["sale_tax"]["seller"]["member"])
    return (round(haul * t["haul_by_degree"][degree] * (1 - tax) * float(t["company_share"]) * trained),
            haul // 3 if order.index(rank) >= order.index(t["rights_from"]) else 0)


def losses(b: _Books, s: dict, day: int) -> str:
    """Quem não voltou sai da conta, e o caixa paga a família na hora (rules/company.json#tasks.raide.indemnity)."""
    t, kit = b.rule["tasks"]["raide"], b.comp.get("kit") or {}
    total, n = sum(int(x) for x in b.hunters.values()), _roll(t["losses"], b.seed(day, s["npc"], "perdas"))
    left = lost = min(n // 2 if total and sum(kit.values()) * 2 >= total else n, total)
    owed, law = 0, 1 + civic.lever(b.c, b.comp["country"], "indemnity")
    for r, each in t["indemnity"].items():  # do rank mais baixo para cima
        cut = min(left, int(b.hunters.get(r, 0)))
        if cut:
            b.hunters[r], left, owed = int(b.hunters[r]) - cut, left - cut, owed + round(cut * int(each) * law)
            if kit.get(r, 0) > b.hunters[r]:
                kit[r] = b.hunters[r]
    if not lost:
        return ""
    if owed > b.cash:
        return f"; {lost} caçador(es) não voltaram, e o caixa não pagou a família: {b.raise_fame(b.comp['country'], {'reputacao': int(t['indemnity_unpaid'])})}"
    b.cash -= owed
    return f"; {lost} caçador(es) não voltaram, e as famílias receberam {_br(owed)}"


def _raide(b: _Books, s: dict, degree: str, day: int) -> str:
    rank = s["task"]["rank"]
    gain, rights = raid_gain(b, rank, degree)
    if rights > b.cash:
        return f"raide {rank} parada: o direito custa {_br(rights)}, e o caixa tem {_br(b.cash)}"
    b.cash += gain - rights
    note = losses(b, s, day) if degree == "critical_failure" else ""
    return f"raide {rank}: {'+' if gain >= rights else '−'}{_br(abs(gain - rights))}{note}"


def _projeto(b: _Books, s: dict, degree: str, day: int) -> str:
    p = b.projects[s["task"]["id"]]
    scale, rush = b.rule["projects"]["scales"][p["scale"]], b.rule["projects"]["rush"] if p.get("rush") else None
    cost = round(int(scale["cost_cycle"]) * (int(rush["cost_mult"]) if rush else 1) * float(b.levers.get("project_cost", 1)) * firm.law_cost(b.c, p["country"]))
    if cost > b.cash:
        return f"{p['name']} parado: o ciclo custa {_br(cost)}, e o caixa tem {_br(b.cash)}"
    parts = int(b.rule["tasks"]["projeto"]["parts"][degree])
    parts += int(rush["extra_parts"]) if rush and parts else 0
    parts += int(b.rule["leverage"]["becomes"]["kinds"]["licenca"]["extra_parts"]) if parts and firm.in_force(b.c, "licenca", p["country"]) else 0
    b.cash -= cost
    p["spent"] = int(p.get("spent", 0)) + cost
    p["crits"] = int(p.get("crits", 0)) + (degree == "critical_success")
    p["filled"] = min(int(scale["segments"]), int(p.get("filled", 0)) + parts)
    said = f"{p['name']}: {p['filled']}/{scale['segments']}; custo −{_br(cost)}"
    if p["filled"] >= int(scale["segments"]):
        p["status"], s["task"] = "done", None
        said += f"\n   🏁 {p['name']} pronto: {_finish(b, p, day)}"
        b.stories.append((int(b.firm["headline"]["project"][p["scale"]]), b.fid, f"a {b.name} entregou {p['name']} em {_place(b.c, p['country'])}", True))
        if steps := int(b.firm["economy"]["project"].get(p["scale"], 0)):
            b.moods[p["country"]] = firm.lift(b.c, p["country"], steps, p["id"])
            said += f"\n   🌐 a economia de {_place(b.c, p['country'])} sentiu a obra: {b.moods[p['country']]['mood']}"
    return said


def _finish(b: _Books, p: dict, day: int) -> str:
    """O projeto cheio paga na hora o que prometeu (rules/company.json#projects.returns)."""
    table, returns, said = b.rule["projects"]["returns"], list(p["returns"]), []
    if p.get("crits") and not p.get("charity"):
        returns += [k for k in ("poder", "dinheiro", "fama", "gente") if k not in returns][:1]
    if "dinheiro" in returns:
        money = int(int(p["spent"]) * float(table["dinheiro"]["mult"]))
        b.cash += money
        said.append(f"+{_br(money)}")
    if "fama" in returns:
        world = table["fama"]["mundo_where"]
        mult = 2 if p.get("crits") and p.get("charity") else 1
        said.append(b.raise_fame(world if p["scale"] == "mundo" and b.c.location(world) else p["country"],
                                 {k: v * mult for k, v in table["fama"]["by_scale"][p["scale"]].items()}))
    if "gente" in returns:
        said.append("caçadores: " + _ranks(_recruits(b.c, b.hunters, int(table["gente"]["by_scale"][p["scale"]]), b.fid, day, p["id"])))
    if "poder" in returns:
        said.append(b.trump(p["id"], p["scale"], p["country"], p["name"], day))
    return "; ".join(said)


WORK = {"campanha": _campanha, "recrutar": _recrutar, "raide": _raide, "projeto": _projeto, "frente": group.front_work}


def close(b: _Books, day: int) -> None:
    """O mundo em volta da casa fecha o ciclo: cada empresa, o placar, as redes e a manchete."""
    group.cycle(b, day)
    firm.board(b)
    firm.followers(b, day)
    firm.headlines(b, day)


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
    b, rolled, pc, dice = _Books(c, fid, fac), {}, c.meta.get("player_character"), []
    for k in range(1, n + 1):
        day = start + every * k
        staff = sorted((s for s in b.comp.get("staff") or [] if int(s["since"]) < day),  # a tarefa dada pelo PC vem antes do dinheiro que sobra
                       key=lambda s: house.ORDER.index(s["job"] if s.get("job") and not s.get("task") else "instrutor"))
        pay = sum(math.ceil(int(s["salary_week"]) * every / 7) for s in staff)
        b.lead = None
        b.lines.append(f"🏢 {b.name}, ciclo do dia {day}: folha −{_br(pay)}")
        firm.sync(b)
        b.post = None
        firm.laws(b, day)
        house.open_cycle(b, day)
        if pay > b.cash:
            b.lines.append(f"   caixa vazio: faltam {_br(pay - b.cash)} para a folha, e ninguém trabalhou (engine company {c.id} {fid} --depositar <won> --turn <T>)")
            close(b, day)
            continue
        b.cash -= pay
        for s in staff:
            who, task, job, ch = s["npc"], s.get("task") or {}, s.get("job"), c.character(s["npc"]) or {}
            name = (ch.get("profile") or {}).get("name", who)
            label = f"   {name} ({s['role']})"
            if task and task["kind"] == "projeto" and b.projects[task["id"]].get("status", "active") != "active":
                task = {}
            if not (task or job) or ch.get("status") not in (None, "alive"):
                b.lines.append(f"{label}: sem ofício nem tarefa, nada rendeu")
                continue
            if task and task["kind"] == "raide":
                able, lead = team_for(c, fac, b.hunters, task["rank"])
                need = team_need(c, b.comp, task["rank"])
                if able < need or not lead:
                    b.lines.append(f"{label}: sem equipe para o {task['rank']} ({able} de {need}{'' if lead else ', nenhum ' + task['rank']}); não saiu")
                    continue
            if not task and (note := house.ready(b, s, day)):
                b.lines.append(f"{label}: {note}")
                continue
            key, led = f"{k}:{who}", b.lead if task or job != "direcao" else None
            mode = "dis" if s["grade"] == "fora" else "adv" if s["grade"] == "vantagem" or led == "adv" else "normal"
            roll = roll_for(key, who, s["skill"], f"rule:company#cycle.{'dc_led' if led else 'dc'}.{s['level']}", mode, f"trabalho: {s['role']}")
            rolled[key], degree = roll["id"], roll["degree"]
            if s["grade"] == "raspando" and degree == "failure":
                degree = "critical_failure"
            dice.append(f"{name.split()[0]} {roll['total']} contra {roll['dc']}")
            done = WORK[task["kind"]](b, s, degree, day) if task else house.WORK[job](b, s, degree, day)
            b.lines.append(f"{label}: {DEGREE[degree]}. {done}")
        close(b, day)
    b.lines += group.news(c, start) if b.capital else []
    b.comp["cycle"]["last"], b.comp["cash"] = start + every * n, b.cash
    if dice:
        b.lines.append(f"🎲 {b.name}: {' · '.join(dice)}")
    b.lines.append(f"   🏦 caixa {_br(b.start_cash)} → {_br(b.cash)}" + (f"; na bolsa do PC, +{_br(b.purse)} como dono" if b.purse else ""))
    purse, fronts = int(((c.character(pc) or {}).get("money") or {}).get("copper", 0) or 0) + b.purse, group.cfg(c).get("fronts") or {}
    if fronts and purse >= int(fronts["idle_from"]) * int(fronts["min_capital"]):
        b.lines.append(f"   💰 dinheiro parado na bolsa: o caixa da casa, um programa, um projeto, uma frente nova ou parte de outra empresa "
                       f"(engine group {c.id}; rules/company.json#programs, #projects, #group)")
    b.lines.append(f"   📋 para a página: {rule['jobs']['report']}")
    return {"record": {"company": fid, "from": start, "to": start + every * n, "rolls": rolled, "net": b.cash - b.start_cash}, "ops": _ops(c, b, pc),
            "news": b.news, "lines": b.lines}


def _ops(c: Campaign, b: _Books, pc: str) -> list[dict]:
    def op(kind, file, path, value):
        return {"by": "gm", "op": kind, "file": file, **({"path": path} if path else {}), "value": value, "reason": f"empresa:{b.fid}"}
    ops = [op("set", f"entities/factions/{b.fid}.json", "company", b.comp), op("set", f"entities/factions/{b.fid}.json", "public", b.pub)]
    ops += [op("create", f"entities/factions/{fid}.json", None, {**doc, "capital": b.capital[fid], "public": b.firms[fid]}) for fid, doc in b.newborn.items()]
    ops += [op("set", f"entities/factions/{fid}.json", "public", pub) for fid, pub in sorted(b.firms.items()) if fid not in b.newborn]
    if b.fans != int((c.load(firm.FAME, {}) or {}).get("followers", 0) or 0):
        ops.append(op("set", firm.FAME, "followers", b.fans))
    for country, rec in sorted(b.moods.items()):
        ops.append(firm.lift_op(c, country, rec, f"empresa:{b.fid}"))
    if b.purse:
        ops.append(op("inc", c.character_path(pc), "money.copper", b.purse))
    ops += [op("set", "world/board.json", f"{table}[id={lot}].by", b.fid) for lot, table in sorted(b.taken.items())]
    ops += [op("set", "world/fame.json", f"regions.{loc}", rec) for loc, rec in sorted(b.fame.items())
            if rec != (b.regions.get(loc) or {"renome": 0, "reputacao": 50})]
    ops += [op("append", "agent_state/world.json", "scheduled", {"id": f"EMPRESA_{b.fid}_{day}_{i}", "day": c.today(), "status": "due", "reminder": True,
                                                                 "consequence_of": b.fid, "description": text})
            for i, (day, text) in enumerate(b.due, 1)]
    ops += [op("set", f"entities/factions/{fid}.json", "capital", cap) for fid, cap in sorted(b.capital.items()) if fid not in b.newborn and cap != c.faction(fid).get("capital")]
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
    if data.get("house_moves") or any(r.get("company") == fid for r in data.get("company_cycles") or []):
        raise EngineError("COMPANY_CYCLE_TWICE", f"{fid} já fechou o ciclo neste turno, ou ele já tem uma decisão da casa: aplique-o e abra outro")
    plan(c, fid, lambda *_: {"id": "r0", "degree": "critical_failure", "total": 0, "dc": 0})  # a recusa vem antes do dado

    def roll_for(key, who, skill, dc, mode, purpose):
        run_check(c, who, None, dc, skill=skill, mode=mode, purpose=purpose, turn=turn, rng=rng)
        return c.load(rel)["rolls"][-1]
    got = plan(c, fid, roll_for)
    data = c.load_copy(rel)
    data.setdefault("company_cycles", []).append(got["record"])
    data.setdefault("state_changes", []).extend(got["ops"])
    data.setdefault("knowledge_changes", []).extend(got["news"])
    c.write_now(rel, data)
    return got


def check_cycles(c: Campaign, turn: dict, rep: Report) -> None:
    """apply, antes das operações: refaz o ciclo com os dados do turno e recusa o ciclo esquecido."""
    if not rules(c):
        return
    rolls, want, done, news = {r.get("id"): r for r in turn.get("rolls") or []}, [], set(), []
    for rec in turn.get("company_cycles") or []:
        fid = rec.get("company")
        done.add(fid)
        try:
            fresh = plan(c, fid, lambda key, *_, rec=rec: rolls[rec["rolls"][key]])
        except (KeyError, EngineError) as exc:
            rep.error("COMPANY_CYCLE", f"{fid}: {getattr(exc, 'message', None) or f'falta a rolagem {exc}'} (descarte o turno e refaça com engine company)")
            continue
        want += fresh["ops"]
        news += fresh["news"]
        if fresh["record"] != rec:
            rep.error("COMPANY_CYCLE", f"{fid}: a conta do ciclo não bate com o estado (descarte o turno e refaça com engine company)")
    have = [o for o in turn.get("state_changes") or [] if str(o.get("reason") or "").startswith("empresa:")]

    def key(o):
        return str([o.get(k) for k in ("op", "file", "path", "value", "reason")])
    if sorted(map(key, have)) != sorted(map(key, want)):
        rep.error("COMPANY_CYCLE", "operação com reason empresa:… só sai do engine company --cycle, sem mudança à mão")
    told = [k.get("item") or {} for k in turn.get("knowledge_changes") or [] if ((k.get("item") or {}).get("reach") or {}).get("cycle")]
    if sorted((i["belief"], i["reach"]["band"]) for i in told) != sorted((k["item"]["belief"], k["item"]["reach"]["band"]) for k in news):
        rep.error("COMPANY_CYCLE", "a manchete do ciclo só sai do engine company --cycle (rules/company.json#firm.headline)")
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
            decided = any(m.get("fid") == fac.get("id") for m in turn.get("house_moves") or [])
            if fac.get("id") not in cycled and not decided and any((old.get(k) or None) != (new.get(k) or None) for k in house.HAND):
                rep.error("COMPANY_HAND", f"{rel}: {', '.join(house.HAND)} só mudam pelo engine company (rules/company.json#cash)")
            if not cycled and before is not None and (before or {}).get("public") != fac.get("public"):
                rep.error("COMPANY_HAND", f"{rel}: public (nome, seguidores, caixa do rival) só muda pelo engine company --cycle (rules/company.json#firm)")
            if fac.get("id") not in cycled and (moved or (old and old.get("cycle") != new.get("cycle"))):
                rep.error("COMPANY_HAND", f"{rel}: {', '.join(moved) or 'cycle'} só anda pelo engine company --cycle")
        elif rel == LEVERAGE:
            was = {x.get("id"): x for x in (before or {}).get("leverage") or []}
            spent = [x["id"] for x in (c.load(rel) or {}).get("leverage") or [] if x.get("status") == "spent"
                     and (was.get(x["id"]) or {}).get("status") == "open"]
            said = any(str(o.get("reason") or "").startswith("trunfo:") and len(str(o["reason"]).split()) >= 4 for o in ops if o.get("file") == rel)
            bare = [x["id"] for x in (c.load(rel) or {}).get("leverage") or [] if x["id"] in spent
                    and (x.get("became") or {}).get("kind") not in rules(c)["leverage"]["becomes"]["kinds"]]
            if bare:
                rep.error("LEVERAGE_BECAME", f"{', '.join(bare)}: o trunfo gasto vira coisa gravada. {rules(c)['leverage']['becomes']['how']}")
            elif any((x.get("became") or {}).get("by") == "casa" for x in (c.load(rel) or {}).get("leverage") or [] if x["id"] in spent):
                pass  # engine company --trunfo: a conta já foi conferida
            elif spent and not (said and (turn.get("facts") or any(o.get("file") != rel for o in ops))):
                rep.error("LEVERAGE_EFFECT", f"{', '.join(spent)}: {rules(c)['leverage']['spend']}")


def open_leverage(c: Campaign) -> list[dict]:
    return [x for x in (c.load(LEVERAGE, {}) or {}).get("leverage") or [] if x.get("status") == "open"] if rules(c) else []


def in_force(c: Campaign, where: str | None = None) -> list[str]:
    """⚖️ O que os trunfos gastos viraram e ainda vale, no mundo ou só na cadeia de ``where``."""
    kinds = (rules(c).get("leverage") or {}).get("becomes", {}).get("kinds") or {}
    chain = c.location_chain(where) if where else None
    return [f"   ⚖️ em vigor em {_place(c, x['country'])}: {x['became']['text']} ({x['became']['kind']}, desde o dia {x['became']['day']}): "
            f"{kinds[x['became']['kind']]['effect']}" for x in (c.load(LEVERAGE, {}) or {}).get("leverage") or []
            if (x.get("became") or {}).get("kind") in kinds and x["became"]["kind"] != "favor" and (chain is None or x["country"] in chain)] if kinds else []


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
                + f" · {_br(s.get('salary_week', 0))}/semana · "
                + (_task_text(c, comp, s.get("task")) if s.get("task") or not s.get("job") else f"ofício: {s['job']}") for s in comp.get("staff") or []]
        out.append("   " + firm.text(c, f))
        out += house.text(c, comp, rule)
        out += [f"   {p['id']} «{p['name']}» {p.get('filled', 0)}/{rule['projects']['scales'][p['scale']]['segments']} · {p['scale']} · "
                f"{_place(c, p['country'])} · devolve {', '.join(p['returns'])} · {p.get('status', 'active')}" for p in comp.get("projects") or []]
        out += [f"   frente {k}: capital {_br(v['capital'])} em {_place(c, v['country'])}" for k, v in (comp.get("fronts") or {}).items()]
        if any((comp.get("hunters") or {}).values()):
            out.append(f"   caçadores sem ficha: {_ranks(comp['hunters'])}")
    out += [f"   🃏 {x['id']} ({_place(c, x['country'])}, {x['scale']}): {x['gives']}" for x in open_leverage(c)]
    out += in_force(c)
    return "\n".join(out) or f"nenhuma empresa do PC. {rule['record']}"


def turn_line(c: Campaign) -> str | None:
    """🏢 no turn new: o ciclo vencido, com o comando, e quem está sem tarefa. Sem nada a dizer, nada."""
    out = []
    for fid, f in mine(c).items():
        if cycles_due(c, f):
            out.append(f"🏢 {f.get('name', fid)}: ciclo vencido → engine company {c.meta.get('id')} {fid} --cycle --turn <T> (recusa amanhã)")
        if idle := [s["npc"] for s in f["company"].get("staff") or [] if not s.get("task") and not s.get("job")]:
            out.append(f"🏢 {f.get('name', fid)}: sem ofício, sem render: {', '.join(idle)} (grave o job pelo cargo: rules/company.json#jobs)")
    out += [x.strip() for x in in_force(c, (c.character(c.meta.get("player_character") or "") or {}).get("location"))]
    return "\n".join(out) or None
