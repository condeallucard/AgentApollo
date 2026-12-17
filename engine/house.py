"""A casa que anda sozinha (só o universo com rules/company.json#jobs; achados DEV-20261216-SL-82 a SL-87): o caixa próprio, o
ofício de cada pessoa em todo ciclo, as raides por equipe, os programas de caridade e os convites que a fama traz.

Os ofícios rodam dentro de ``company.plan``; as decisões do PC sobre a casa (depositar, abrir programa, aceitar convite) gravam
``house_moves`` no turno, e o apply refaz a conta.
"""

from __future__ import annotations

import copy

from . import fame, firm, group
from .campaign import Campaign
from .errors import EngineError, Report

HAND = ("cash", "offers", "sponsors", "programs", "training", "kit")  # só o ciclo e os comandos mudam


def _br(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def _place(c: Campaign, lid: str) -> str:
    return (c.location(lid) or {}).get("name") or lid


# ---------------------------------------------------------------- os ofícios no ciclo
def ready(b, s: dict, day: int) -> str | None:
    """O que falta para o ofício render neste ciclo, antes do dado."""
    job = s.get("job")
    if job == "raides" and not teams(b):
        return "sem equipe completa para portal nenhum: a casa precisa de mais caçadores"
    if job == "raides" and not lots(b, day):
        return "nenhum portal livre no quadro para as equipes"
    if job == "caridade" and not active(b.comp):
        return "nenhum programa aberto (rules/company.json#programs)"
    return None


def direcao(b, s: dict, degree: str, day: int) -> str:
    b.lead = {"success": "led", "critical_success": "adv"}.get(degree)
    vacant = [k for k in b.rule["jobs"]["kinds"] if k not in {x.get("job") for x in b.comp.get("staff") or []}]
    said = {"adv": "a casa inteira anda junto", "led": "a casa anda"}.get(b.lead, "cada um por si neste ciclo")
    return said + (f"; cargo vago: {', '.join(vacant)} (rules/economy.json#hiring)" if vacant else "")


def marketing(b, s: dict, degree: str, day: int) -> str:
    from .company import _campanha

    t, said = b.rule["tasks"]["campanha"], []
    b.post = degree  # quem cuida do marketing posta todo ciclo; o mesmo dado diz como o post foi
    if degree == "critical_success":
        b.stories.append((6, b.fid, b.firm["headline"]["says"]["viral"].format(name=b.name), True))
    markets = (b.comp.get("order") or {}).get("markets") or [b.comp["country"]]
    where = next((x for x in markets if int(b.region(x).get("renome", 0) or 0) < int(t["full_from"])), None)
    if where:
        said.append(_campanha(b, {**s, "task": {"where": where}}, degree, day))
    for i in range(int(b.rule["jobs"]["kinds"]["marketing"]["offers"][degree])):
        if got := _offer(b, day, i):
            b.comp.setdefault("offers", []).append(got)
            said.append("📨 " + offer_text(b.c, got))
    return "; ".join(said) or "nada que valesse trazer"


def _offer(b, day: int, i: int) -> dict | None:
    """Um convite filtrado, pelo degrau da fama de onde ele vem: patrocínio ou gente de peso (rules/company.json#offers)."""
    rule, rng = b.rule["offers"], b.seed(day, "convite", i)
    known = [(loc, st["id"]) for loc in sorted({*b.regions, *b.pub["fame"]}) if int(b.best(loc).get("reputacao", 50) or 0) >= 50
             and (st := fame.step_of(b.c, b.best(loc).get("renome", 0)))]
    if not known:
        return None
    loc, step = known[rng(len(known)) - 1]
    got = {"id": f"convite_{day}_{i + 1}", "country": loc, "day": day}
    if rng(2) == 1:
        sp = rule["sponsor"]
        return {**got, "kind": "patrocinio", "who": sp["from"][rng(len(sp["from"])) - 1], "wants": sp["asks"][rng(len(sp["asks"])) - 1],
                "pay": round(int(sp["pay_by_step"][step]) * firm.pay_mult(b)), "cycles": int(sp["cycles"])}
    who = rule["invite"][step]
    return {**got, "kind": "convite", "who": who[rng(len(who)) - 1]}


def offer_text(c: Campaign, o: dict) -> str:
    deal = f"quer {o['wants']} e paga {_br(o['pay'])} por ciclo, {o['cycles']} ciclos" if o["kind"] == "patrocinio" else "quer conhecer o PC"
    return f"{o['who']}, pela fama ({_place(c, o['country'])}), {deal} [{o['id']}]"


def gente(b, s: dict, degree: str, day: int) -> str:
    from .company import _recrutar

    return _recrutar(b, s, degree, day)


def door(b, degree: str, day: int, who: str) -> str:
    """O A e o S que vêm pela fama (rules/company.json#tasks.recrutar.fame.door)."""
    rec = b.best(b.comp["country"])
    step = fame.step_of(b.c, rec.get("renome", 0)) or {}
    if degree not in ("success", "critical_success") or int(rec.get("reputacao", 50) or 0) < 50:
        return ""
    for rank, one_in in (b.rule["tasks"]["recrutar"]["fame"]["door"].get(step.get("id")) or {}).items():
        if b.seed(day, who, "porta", rank)(int(one_in)) == 1:
            b.due.append((day, f"a fama trouxe um caçador {rank} livre de contrato que quer entrar na {b.name}: nasce com nome, ficha e um motivo "
                               f"dele, e quem decide é o PC"))
            b.stories.append((7, b.fid, b.firm["headline"]["says"]["door"].format(name=b.name, rank=rank), True))
            return f"; um {rank} de nome bateu na porta"
    return ""


def teams(b) -> list[str]:
    """As equipes completas, uma entrada por equipe, do rank mais alto para baixo: um do rank do portal (ou acima) e o resto até um
    rank abaixo."""
    from .company import team_need, with_members

    order, have, out = [*b.rule["tasks"]["raide"]["min_team"], "S"], with_members(b.c, b.fac, b.hunters), []
    for i in range(len(order) - 2, -1, -1):
        need = team_need(b.c, b.comp, order[i])
        while True:
            lead = next((r for r in order[i:] if have.get(r, 0)), None)
            crew = [r for r in order[max(0, i - 1):] if have.get(r, 0)]
            if not lead or sum(have[r] for r in crew) < need:
                break
            have[lead], left = have[lead] - 1, need - 1
            for r in crew:
                cut = min(left, have[r])
                have[r], left = have[r] - cut, left - cut
            out.append(order[i])
    return out


def lots(b, day: int) -> list[tuple[str, dict]]:
    """Os portais livres do quadro que as equipes pegam, o mais velho primeiro, até dois por equipe; os do dia são do PC: (tabela, linha)."""
    from .opt_in import world_rules

    want: dict = {}
    for r in teams(b):
        want[r] = want.get(r, 0) + int(b.rule["tasks"]["raide"]["teams"]["per_team"])
    board, out = b.c.load("world/board.json", {}) or {}, []
    for t in world_rules(b.c).get("daily_tables") or []:
        if not t.get("place_prefix"):
            continue
        for row in sorted(board.get(t["id"]) or [], key=lambda x: int(x["day"])):
            taken = row.get("by") or row["id"] in b.taken or b.c.location(t["place_prefix"] + row["id"].lower().replace("-", "_"))
            if not taken and int(row["day"]) < day and want.get(row["category"], 0) > 0:
                want[row["category"]] -= 1
                out.append((t["id"], row))
    return out


def raides(b, s: dict, degree: str, day: int) -> str:
    """As equipes nos portais do quadro, uma rolagem de quem chefia (rules/company.json#tasks.raide.teams)."""
    from .company import losses, raid_gain

    done, gross, rights = {}, 0, 0
    for table, row in lots(b, day):
        gain, right = raid_gain(b, row["category"], degree)
        if right > b.cash - rights:
            continue
        gross, rights = gross + gain, rights + right
        done[row["category"]] = done.get(row["category"], 0) + 1
        b.taken[row["id"]] = table
    if not done:
        return "o caixa não cobriu o direito de nenhum lote"
    net = gross - rights
    b.cash += net
    note = losses(b, s, day) if degree == "critical_failure" else ""
    if degree in ("success", "critical_success"):
        b.stories.append((3 + (degree == "critical_success") + (sum(done.values()) >= 4), b.fid,
                          b.firm["headline"]["says"]["raids"].format(name=b.name, n=sum(done.values()), top=next(iter(done))), True))
    return f"{sum(done.values())} portais fechados ({', '.join(f'{n} {r}' for r, n in done.items())}): {'+' if net >= 0 else '−'}{_br(abs(net))}{note}"


def active(comp: dict) -> list[dict]:
    return [p for p in comp.get("programs") or [] if p.get("status") == "active"]


def reach_of(rule: dict, people: int) -> dict:
    return next(r for r in reversed(rule["programs"]["reach"]) if people >= int(r["min"]))


def caridade(b, s: dict, degree: str, day: int) -> str:
    rule, said = b.rule["programs"], []
    for p in active(b.comp):
        cost, reach = round(int(p["people"]) * int(rule["per_head"][p["type"]]) * firm.law_cost(b.c, p["country"])), reach_of(b.rule, int(p["people"]))
        if cost > b.cash:
            said.append(f"{p['name']} suspenso por falta de caixa (custa {_br(cost)}): {b.raise_fame(p['country'], {'reputacao': -reach['reputacao']})}")
            continue
        b.cash -= cost
        p["paid"] = int(p.get("paid", 0)) + 1
        mult = int(rule["by_degree"][degree])
        text = b.raise_fame(p["country"], {"reputacao": reach["reputacao"] * mult, "renome": reach["renome"] * max(0, mult)}) if mult else "feito, e pouca gente soube"
        if p["paid"] % int(rule["trump_every"]) == 0:
            text += "; " + b.trump(f"{p['id']}_{p['paid']}", reach["scale"], p["country"], p["name"], day)
            b.due.append((day, f"alguém ajudado por {p['name']} ({_place(b.c, p['country'])}) procura a {b.name} para retribuir: um candidato, um "
                               f"aliado ou um voluntário"))
        said.append(f"{p['name']}, {_br(p['people'])} pessoas em {_place(b.c, p['country'])}, −{_br(cost)}: {text}")
    return "; ".join(said)


def financas(b, s: dict, degree: str, day: int) -> str:
    macro = int(b.rule["group"]["macro"]["moods"][group.mood_of(b.c, b.comp["country"], day)]["front_pct"])
    pct = int(b.rule["jobs"]["kinds"]["financas"]["by_degree"][degree]) + macro
    gain = round(b.cash * pct / 100)
    b.cash += gain
    return f"o dinheiro parado rendeu {pct:+d}%: {'+' if gain >= 0 else '−'}{_br(abs(gain))}"


def instrutor(b, s: dict, degree: str, day: int) -> str:
    rule, said = b.rule["jobs"]["kinds"]["instrutor"], []
    level = int(b.comp.get("training", 0))
    if level < int(rule["max"]) and b.cash >= int(rule["cost"]):
        b.cash -= int(rule["cost"])
        b.comp["training"] = min(int(rule["max"]), level + int(rule["by_degree"][degree]))
        said.append(f"treino {b.comp['training']}/{rule['max']}, −{_br(rule['cost'])}")
    budget, kit, spent, n = b.cash * int(rule["kit_cash_pct"]) // 100, b.comp.setdefault("kit", {}), 0, 0
    for r, price in sorted(rule["kit_cost"].items(), key=lambda x: -x[1]):
        k = min(int(b.hunters.get(r, 0)) - int(kit.get(r, 0)), (budget - spent) // int(price))
        if k > 0:
            kit[r], spent, n = int(kit.get(r, 0)) + k, spent + k * int(price), n + k
    b.cash -= spent
    if n:
        said.append(f"equipou {n} caçador(es), −{_br(spent)}")
    return "; ".join(said) or "casa treinada e equipada"


WORK = {"direcao": direcao, "marketing": marketing, "gente": gente, "raides": raides, "caridade": caridade, "financas": financas,
        "instrutor": instrutor}
ORDER = ("direcao", "caridade", "raides", "gente", "marketing", "instrutor", "financas")  # a direção primeiro, o dinheiro que sobra por último


def open_cycle(b, day: int) -> None:
    """Antes do trabalho: o patrocínio do ciclo entra, o convite que ninguém respondeu some, e o programa encerrado cobra."""
    for x in b.comp.get("sponsors") or []:
        b.cash += int(x["pay"])
        x["left"] = int(x["left"]) - 1
        b.lines.append(f"   patrocínio de {x['who']}: +{_br(x['pay'])} (faltam {x['left']})")
    if b.comp.get("sponsors"):
        b.comp["sponsors"] = [x for x in b.comp["sponsors"] if x["left"] > 0]
    if b.comp.get("offers"):
        keep = int(b.rule["offers"]["expires_cycles"]) * int(b.rule["cycle"]["days"])
        b.comp["offers"] = [o for o in b.comp["offers"] if day - int(o["day"]) < keep]
    for p in b.comp.get("programs") or []:
        if p.get("status") == "stopping":
            p["status"] = "done"
            b.lines.append(f"   {p['name']} parou: {b.raise_fame(p['country'], {'reputacao': -reach_of(b.rule, int(p['people']))['reputacao']})}")


# ---------------------------------------------------------------- o que o PC decide sobre a casa
def move_ops(c: Campaign, rec: dict) -> tuple[list[dict], list[str]]:
    """As operações de uma decisão ``{fid, move, …}`` sobre o estado anterior ao turno."""
    from .company import mine, rules

    fid, move, rule, pc = rec.get("fid"), rec.get("move"), rules(c), c.meta.get("player_character")
    if fid not in mine(c):
        raise EngineError("HOUSE", f"{fid} não é a casa do PC ({rule.get('record', 'este universo não tem rules/company.json')})")
    comp, file, why, ops = copy.deepcopy(c.faction(fid)["company"]), f"entities/factions/{fid}.json", f"casa:{move}:{fid}", []

    def put(key, value):
        ops.append({"by": "gm", "op": "set", "file": file, "path": f"company.{key}", "value": value, "reason": why})
    if move in ("depositar", "sacar"):
        n, cash = int(rec.get("value") or 0), int(comp.get("cash", 0) or 0)
        purse = int(((c.character(pc) or {}).get("money") or {}).get("copper", 0) or 0)
        into = n if move == "depositar" else -n
        if n <= 0 or purse - into < 0 or cash + into < 0:
            raise EngineError("HOUSE_FUNDS", f"{move} {_br(n)}: a bolsa tem {_br(purse)} e o caixa {_br(cash)}")
        ops.append({"by": "gm", "op": "inc", "file": c.character_path(pc), "path": "money.copper", "value": -into, "reason": why})
        put("cash", cash + into)
        return ops, [f"🏦 caixa da casa: {_br(cash)} → {_br(cash + into)}; bolsa {_br(purse - into)}"]
    if move == "programa":
        kind, people, where = rec.get("type"), int(rec.get("people") or 0), rec.get("country") or comp["country"]
        heads = rule["programs"]["per_head"]
        if kind not in heads or people < 1 or not c.location(where) or not str(rec.get("value") or "").strip():
            raise EngineError("HOUSE", f"--programa \"<nome>\" --tipo {'|'.join(heads)} --gente N --pais <loc> ({rule['programs']['rule']})")
        have = comp.get("programs") or []
        put("programs", [*have, {"id": f"prog_{len(have) + 1}", "name": rec["value"], "type": kind, "people": people, "country": where,
                                 "since": c.today(), "paid": 0, "status": "active"}])
        return ops, [f"🤲 {rec['value']}: {_br(people)} pessoas em {_place(c, where)}, {_br(people * int(heads[kind]))} por ciclo, alcance "
                     f"{reach_of(rule, people)['scale']} (prog_{len(have) + 1})"]
    if move == "parar":
        rows = comp.get("programs") or []
        if rec.get("value") not in {p["id"] for p in active(comp)}:
            raise EngineError("HOUSE", f"programa {rec.get('value')} não está aberto: {', '.join(p['id'] for p in active(comp)) or 'nenhum'}")
        put("programs", [{**p, "status": "stopping"} if p["id"] == rec["value"] else p for p in rows])
        return ops, [f"🤲 {rec['value']} para no próximo ciclo. {rule['programs']['stop_rule']}"]
    if move in ("aceitar", "recusar"):
        rows = comp.get("offers") or []
        o = next((x for x in rows if x["id"] == rec.get("value")), None)
        if not o:
            raise EngineError("HOUSE", f"convite {rec.get('value')} não está aberto: {', '.join(x['id'] for x in rows) or 'nenhum'}")
        put("offers", [x for x in rows if x["id"] != o["id"]])
        if move == "recusar":
            return ops, [f"📨 {o['who']}: recusado, sem custo"]
        if o["kind"] == "patrocinio":
            put("sponsors", [*(comp.get("sponsors") or []), {"id": o["id"], "who": o["who"], "country": o["country"], "pay": o["pay"],
                                                             "left": o["cycles"], "wants": o["wants"]}])
            return ops, [f"🤝 patrocínio de {o['who']}: {_br(o['pay'])} por ciclo, {o['cycles']} ciclos; em troca, {o['wants']}"]
        ops.append({"by": "gm", "op": "append", "file": "agent_state/world.json", "path": "scheduled", "reason": why, "value": {
            "id": f"CASA_{o['id']}", "day": c.today(), "status": "due", "reminder": True, "consequence_of": fid,
            "description": f"O PC aceitou conhecer {o['who']} ({_place(c, o['country'])}). {rule['offers']['invite_rule']}"}})
        return ops, [f"🤝 {o['who']}: aceito; a cena fica devida (CASA_{o['id']}) e acontece quando o jogador quiser"]
    if move == "trunfo":
        from .company import LEVERAGE, open_leverage

        becomes, x = rule["leverage"]["becomes"], next((t for t in open_leverage(c) if t["id"] == rec.get("value")), None)
        if not x or rec.get("type") not in becomes["kinds"] or len(str(rec.get("text") or "").split()) < 4:
            raise EngineError("HOUSE", f"--trunfo <id aberto: {', '.join(t['id'] for t in open_leverage(c)) or 'nenhum'}> --vira "
                                       f"{'|'.join(becomes['kinds'])} --texto \"<o que passou a existir>\" ({becomes['rule']})")
        at = f"leverage[id={x['id']}]"
        ops += [{"by": "gm", "op": "set", "file": LEVERAGE, "path": f"{at}.status", "value": "spent", "reason": why},
                {"by": "gm", "op": "set", "file": LEVERAGE, "path": f"{at}.became", "reason": why,
                 "value": {"kind": rec["type"], "text": rec["text"], "day": c.today(), "by": "casa"}}]
        return ops, [f"⚖️ {x['gives']} → {rec['type']} em {_place(c, x['country'])}: {rec['text']}. {becomes['kinds'][rec['type']]['effect']}"]
    raise EngineError("HOUSE", f"decisão {move}: depositar, sacar, programa, parar, aceitar, recusar ou trunfo")


def run_move(c: Campaign, rec: dict, turn: str) -> dict:
    """``engine company <c> <fac> --depositar|--sacar|--programa|--parar|--aceitar|--recusar … --turn T``."""
    from .apply_base import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se grava decisão da casa em turno proposto ({turn})")
    if data.get("house_moves") or data.get("company_cycles"):
        raise EngineError("HOUSE_TWICE", "uma decisão da casa por turno, e nunca no turno que fecha o ciclo: aplique um e abra outro")
    rec = {k: v for k, v in rec.items() if v is not None}
    ops, lines = move_ops(c, rec)
    data["house_moves"] = [rec]
    data.setdefault("state_changes", []).extend(ops)
    c.write_now(rel, data)
    return {"move": rec, "lines": lines}


def check(c: Campaign, turn: dict, rep: Report) -> None:
    """apply, antes das operações: refaz a decisão e recusa a conta à mão."""
    want = []
    for rec in turn.get("house_moves") or []:
        try:
            want += move_ops(c, rec)[0]
        except (EngineError, KeyError, TypeError, ValueError) as exc:
            rep.error("HOUSE", f"{rec}: {getattr(exc, 'message', exc)}")

    def key(o):
        return str([o.get(k) for k in ("op", "file", "path", "value", "reason")])
    have = [o for o in turn.get("state_changes") or [] if str(o.get("reason") or "").startswith("casa:")]
    if sorted(map(key, have)) != sorted(map(key, want)):
        rep.error("HOUSE", "operação com reason casa:… só sai do engine company, sem mudança à mão")


def problems(c: Campaign, rule: dict, comp: dict) -> list[str]:
    out = []
    if not isinstance(comp.get("cash", 0), int) or comp.get("cash", 0) < 0:
        out.append("cash é won inteiro, nunca negativo (engine company --depositar)")
    for p in comp.get("programs") or []:
        if p.get("type") not in rule["programs"]["per_head"] or int(p.get("people") or 0) < 1 or not c.location(p.get("country") or ""):
            out.append(f"programa {p.get('id')}: {rule['programs']['how']}")
    if bad := [x for x in (comp.get("order") or {}).get("markets") or [] if not c.location(x)]:
        out.append(f"order.markets com país que não existe: {', '.join(bad)}")
    from . import night
    if (comp.get("order") or {}).get("night"):
        try:
            night._settings(c, comp["order"]["night"].get("ranks"), comp["order"]["night"].get("places"), None)
        except EngineError as exc:
            out.append(f"order.night: {exc.message}")
    return out


def text(c: Campaign, comp: dict, rule: dict) -> list[str]:
    out = [f"   🏦 caixa {_br(comp.get('cash', 0) or 0)} · treino {comp.get('training', 0)}/{rule['jobs']['kinds']['instrutor']['max']}"]
    out += [f"   🤲 {p['id']} «{p['name']}» {p['type']}, {_br(p['people'])} pessoas em {_place(c, p['country'])}, "
            f"{_br(int(p['people']) * int(rule['programs']['per_head'][p['type']]))} por ciclo, {p.get('paid', 0)} pagos" for p in active(comp)]
    out += [f"   📨 {offer_text(c, o)}" for o in comp.get("offers") or []]
    out += [f"   🤝 patrocínio de {x['who']}: {_br(x['pay'])} por ciclo, faltam {x['left']}" for x in comp.get("sponsors") or []]
    return out
