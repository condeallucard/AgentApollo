"""O Estado, quem cuida dos portais e a prefeitura (só o universo com rules/civic.json; autor 2026-12-17: 'eles respondem ao
Estado, Governo Local'): em cada país que a campanha tocou, os três têm caixa, aprovação e decisão própria, e rodam sozinhos no
tick do mundo pelo que o jogo gravou. A lei que passa é uma alavanca que os outros módulos leem (``lever``).
"""

from __future__ import annotations

import re

from .campaign import Campaign
from .errors import EngineError, Report
from .opt_in import _roll, seeded

FILE, REASON = "world/civic.json", "civico:"
TAXED = re.compile(r"imposto\D*(\d+)%")


def rules(c: Campaign) -> dict:
    return c.universe.optional_rules("civic")


def _br(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def _bi(n) -> str:
    return f"{round(n / 10**9)} bi"


def _name(c: Campaign, lid: str) -> str:
    return (c.location(lid) or {}).get("name") or lid


def _renome(c: Campaign, country: str) -> int:
    return int((((c.load("world/fame.json", {}) or {}).get("regions") or {}).get(country) or {}).get("renome", 0) or 0)


def state(c: Campaign) -> dict:
    return c.load_copy(FILE, {"countries": {}, "offers": [], "turn": ""})


def country_of(c: Campaign, lid: str | None) -> str | None:
    """O país da cadeia do lugar: o que tem tamanho na regra."""
    return next((x for x in c.location_chain(lid) if x in rules(c)["size"]), None) if lid else None


# ---------------------------------------------------------------- a lei em vigor, que os outros módulos leem
def lever(c: Campaign, country: str | None, name: str) -> float:
    """Quanto a lei do país mexe nessa alavanca (0 sem lei): soma no imposto e no candidato, fração a mais no resto."""
    if not rules(c):
        return 0
    rec = ((c.load(FILE, {}) or {}).get("countries") or {}).get(country) or {}
    return ((rec.get("laws") or {}).get(name) or {}).get("delta", 0)


def tax(c: Campaign, kind: str) -> float:
    """O imposto da venda que vale hoje: o da regra mais o que a lei mudou."""
    rule = c.universe.rules("economy")["sale_tax"]
    return round(float(rule[kind]) + lever(c, rule.get("country"), f"tax_{kind}"), 4)


# ---------------------------------------------------------------- o que aconteceu desde a última volta
def paid(c: Campaign, since: str) -> tuple[dict, str]:
    """O lote e o imposto que o PC pagou desde o turno ``since``, por país."""
    # shortcut: o lote que a raide da casa paga pelo caixa não entra; somar quando company_cycles gravar o direito por rank
    home, rel, out, last = rules(c)["home"], c.character_path(c.meta.get("player_character") or ""), {}, since
    for t in c.listdir("turns"):
        tid = t.rsplit("/", 1)[-1][:-5]
        turn = (c.load(t, {}) or {}) if tid > since else {}
        if turn.get("status") != "applied":
            continue
        last = max(last, tid)
        for o in turn.get("state_changes") or []:
            why, value, got = str(o.get("reason") or ""), o.get("value"), 0
            if o.get("file") != rel or o.get("path") != "money.copper" or o.get("op") != "inc" or not isinstance(value, int):
                continue
            if why.startswith("leilao:") and value < 0:
                got = -value
            elif value > 0 and why.startswith(("saque:", "venda_cristal")) and (pct := TAXED.search(why)) and int(pct[1]) < 100:
                got = round(value * int(pct[1]) / (100 - int(pct[1])))
            if got:
                where = country_of(c, why.partition(":")[2].split(" ")[0]) or home
                out[where] = out.get(where, 0) + got
    return out, last


def facts_of(c: Campaign, country: str, rec: dict, day: int, ws: dict, rng) -> dict:
    """Ruptura, portal do topo fechado, aberto ou rompido, e marco do PC, desde a última volta."""
    rule, every, out = rules(c)["facts"], int(rules(c)["every_days"]), {"ruptures": 0, "closed": 0, "open": 0, "broken": 0}
    seen, new = set(rec["seen"]), []
    if country in rule["recurring"].values():
        out["ruptures"] = sum(s.get("status") == "done" and day - every < int(s.get("day", -99)) <= day
                              and rule["recurring"].get(s.get("recurring")) == country for s in ws.get("scheduled") or [])
    else:  # o país de que o mundo não agenda ruptura
        out["ruptures"] = max(0, _roll(rule["elsewhere"], rng))
    for rel in c.listdir("world/locations"):
        loc = c.load(rel, {}) or {}
        if loc.get("kind") != "portal" or loc.get("instant") or loc.get("rank_real") != rule["rank"] or loc["id"] in seen \
                or country_of(c, loc["id"]) != country:
            continue
        kind = "closed" if loc.get("closed") else "broken" if (loc.get("clock") or {}).get("status") == "complete" else "open"
        out[kind] += 1
        if kind != "open":
            new.append(loc["id"])
    from .coalition import ended

    for sid, kind in ended(c, country):  # o que acabou sem virar lugar da campanha
        if sid not in seen:
            out[kind] += 1
            new.append(sid)
    marks = [m["id"] for m in (c.load("world/fame.json", {}) or {}).get("marks") or [] if m["id"] not in seen and country_of(c, m.get("where")) == country]
    rec["seen"] += new + marks
    return {**out, "marks": len(marks)}


# ---------------------------------------------------------------- quem entra
def _homes(c: Campaign) -> list[tuple[str, set]]:
    """[(nome da casa do PC, os países dela)]: o da sede e os das frentes."""
    from .company import mine

    return [(f.get("name") or fid, {f["company"].get("country"), *(x["country"] for x in (f["company"].get("fronts") or {}).values())})
            for fid, f in mine(c).items()]


def touched(c: Campaign) -> dict:
    """{país: facção que cuida dos portais dele, ou None}: os que a campanha tocou (rules/civic.json#touched)."""
    rule, canon, out = rules(c), c.universe.canon(), {}
    for fid, f in c.factions().items():
        org = canon.get(f.get("canon_ref") or "") or {}
        if str(org.get("id")).startswith(rule["offices"]["associacao"]["canon_prefix"]) and org.get("country") in rule["size"]:
            out[org["country"]] = fid
    houses = set().union(*(x[1] for x in _homes(c)))
    for loc in rule["size"]:
        if loc in houses or _renome(c, loc) >= int(rule["touched"]["renome_from"]):
            out.setdefault(loc, None)
    return out


def _city(c: Campaign, country: str) -> str | None:
    """A cidade da campanha no país: a do PC, ou a primeira do cânone."""
    chain = c.location_chain((c.character(c.meta.get("player_character") or "") or {}).get("location"))
    if country in chain and (got := next((x for x in chain if (c.location(x) or {}).get("kind") == "cidade"), None)):
        return got
    return next((r["id"] for r in c.universe.canon().values() if r.get("kind") == "cidade" and r.get("parent") == country), None)


def _born(c: Campaign, country: str, fid: str | None, lines: list) -> dict:
    rule = rules(c)
    size, city = float(rule["size"][country]), _city(c, country)
    offices = {k: {**o["start"], "cash": round(o["start"]["cash"] * size)} for k, o in rule["offices"].items() if k != "cidade" or city}
    if city:
        offices["cidade"]["location"] = city
    if fid:  # ela responde ao Estado: a ficha deixa de ser soberana e ganha quem a dirige
        offices["associacao"]["faction"] = fid
        fac, boss = c.load_copy(f"entities/factions/{fid}.json"), rule["offices"]["associacao"]["leader"].get(country)
        if (fac.get("sovereignty") or {}).get("kind") == "soberana":
            fac["sovereignty"] = {"kind": "subordinada", "of": country, "note": f"responde ao Estado, por {rule['offices']['associacao']['under']}, com decisão própria; {fac['sovereignty'].get('justification', '')}"}
            lines.append(f"   {fac.get('name', fid)}: a ficha passa a responder ao Estado (sovereignty subordinada)")
        if boss and not fac.get("leader") and c.character(boss):
            fac["leader"] = boss
        c.stage(f"entities/factions/{fid}.json", fac)
    return {"offices": offices, "laws": {}, "bill": None, "ready": 0, "seen": [], "last": []}


def _label(c: Campaign, office: str, o: dict) -> str:
    return rules(c)["offices"][office]["label"] + (f" de {_name(c, o['location'])}" if o.get("location") else "")


# ---------------------------------------------------------------- a volta
def _holds(when: dict | None, m: dict) -> bool:
    """{<medida>_min|_max|_in: valor}."""
    for k, v in (when or {}).items():
        key, _, how = k.rpartition("_")
        if not (m[key] >= v if how == "min" else m[key] <= v if how == "max" else m[key] in v):
            return False
    return True


def _pick(rows: list, rng, weights: dict | None = None) -> dict | None:
    bag = [r for r in rows for _ in range(round(r["weight"] * 2 * float((weights or {}).get(r["id"], 1))))]
    return bag[rng(len(bag)) - 1] if bag else None


def _fits(kind: dict, laws: dict) -> bool:
    now = round(float((laws.get(kind["lever"]) or {}).get("delta", 0)) + float(kind["delta"]), 4)
    return float(kind.get("min", now)) <= now <= float(kind.get("max", now))


def chance(rec: dict, rule: dict) -> int:
    stances = rec["bill"].get("stances") or []
    n = int(rule["bills"]["base"]) + (int(rec["offices"]["estado"]["approval"]) - 50) // 2 + sum(int(s["weight"]) for s in stances)
    sealed = any(abs(int(s["weight"])) >= 100 for s in stances)  # o trunfo de país decide sozinho
    return max(0, min(100, n)) if sealed else max(5, min(95, n))


def _vote(rec: dict, rule: dict, day: int, rng, lines: list, stories: list) -> None:
    bill = rec["bill"]
    if not bill or int(bill["vote_day"]) > day:
        return
    need, roll = chance(rec, rule), rng(100)
    rec["bill"], law = None, roll <= need
    if law:
        old = (rec["laws"].get(bill["lever"]) or {}).get("delta", 0)
        rec["laws"][bill["lever"]] = {"delta": round(float(old) + float(bill["delta"]), 4), "text": bill["what"], "since": day}
    lines.append(f"   ⚖️ votação: {bill['what']}: {'passou e já vale' if law else 'caiu'} (d100 = {roll} em {need}%)")
    stories.append((int(rule["headline"]["law"]), f"o Congresso {'aprovou' if law else 'derrubou'} a lei: {bill['what']}"))


def _money(c: Campaign, country: str, rec: dict, mood: str, pc_paid: int, lines: list) -> None:
    """Lote e imposto entram em quem cuida dos portais, uma parte sobe ao Estado, e a verba desce conforme o nome dela."""
    rule, size, o = rules(c), float(rules(c)["size"][country]), rec["offices"]
    st, boss, spec = o["estado"], o["associacao"], rule["offices"]["associacao"]
    got = round(spec["income"] * size) + pc_paid
    up = round(got * float(spec["remits"]))
    st["cash"] += round(rule["offices"]["estado"]["income"] * size * float(rule["economy_income"][mood])) + up
    full = (rule["ways"].get(country) or {}).get("grant_full")
    if rec.pop("cut", 0):  # ela disse não ao ministro na volta passada
        full, spec = False, {**spec, "grant": spec["grant"] / 2}
        lines.append("   ✂️ o Estado segura metade da verba, porque ouviu não")
    grant = min(st["cash"], round(spec["grant"] * size * (1 if full else min(1.5, boss["approval"] / 50))))
    st["cash"] -= grant
    boss["cash"] = max(0, boss["cash"] + got - up + grant - round(boss["teams"] * spec["upkeep"] * size))
    if "cidade" in o:
        o["cidade"]["cash"] += round(rule["offices"]["cidade"]["income"] * size)
    if pc_paid:
        lines.append(f"   💴 lote e imposto do PC: {_br(pc_paid)} entraram na {spec['label']}, e {_br(round(pc_paid * float(spec['remits'])))} "
                     f"subiram ao Estado")


def _mood_of_people(rec: dict, facts: dict, fr: dict) -> None:
    """Os fatos movem a aprovação de cada um; sem fato, ela volta devagar ao meio."""
    offices = rec["offices"]
    for k in ("ruptures", "closed", "open", "broken", "marks"):
        n = min(facts[k], int(fr[k].get("max", facts[k])))
        for who, o in offices.items():
            hit = int(fr[k][who])
            o["approval"] += n * (min(-1, hit + int(o["shelter"])) if k == "ruptures" and who == "cidade" else hit)
        offices["associacao"]["teams"] = max(5, offices["associacao"]["teams"] + n * int(fr[k].get("teams", 0)))
    for o in offices.values():
        back = max(-int(fr["drift"]), min(int(fr["drift"]), 50 - o["approval"]))
        o["approval"] = max(0, min(100, o["approval"] + back))


def _running(c: Campaign, day: int) -> set:
    """{<país>_<quem>} com contrato do governo que ainda paga à casa."""
    from .company import LEVERAGE

    rule = c.universe.rules("company")
    days = int(rule["leverage"]["becomes"]["kinds"]["contrato"]["cycles"]) * int(rule["cycle"]["days"])
    return {x["id"][4:].rpartition("_")[0] for x in (c.load(LEVERAGE, {}) or {}).get("leverage") or []
            if x["id"].startswith("gov_") and day <= int(x["since"]) + days}


def _run(c: Campaign, country: str, rec: dict, day: int, ws: dict, pc_paid: int, offers: list, lines: list) -> tuple[list, list, dict | None]:
    """Uma volta de um país: a votação, o dinheiro, os fatos, e a decisão de cada um. Devolve (histórias, agendados, economia)."""
    from .firm import lift
    from .group import mood_of

    rule, size, rng = rules(c), float(rules(c)["size"][country]), seeded(c.meta.get("id"), "civic", country, day)
    offices, stories, due, raised, mood = rec["offices"], [], [], None, mood_of(c, country, day)
    st, boss = offices["estado"], offices["associacao"]
    _vote(rec, rule, day, rng, lines, stories)
    facts = facts_of(c, country, rec, day, ws, rng)
    _money(c, country, rec, mood, pc_paid, lines)
    _mood_of_people(rec, facts, rule["facts"])
    if facts["closed"] or facts["broken"]:
        rec["ready"] = 0  # o ensaio valia para o que passou
    house, renome, terms = next((n for n, where in _homes(c) if country in where), None), _renome(c, country), rule["offers"]
    running, free = _running(c, day), rule["offices"]["associacao"]["autonomy"]
    for who, o in offices.items():
        m = {**facts, **o, "teams": boss["teams"], "ready": rec["ready"], "mood": mood, "renome": renome,
             "pressed": rec.get("pressed", 0), "autonomy": free.get(country, free["default"]),
             "boss_approval": boss["approval"], "boss_cash": boss["cash"] / size, "cash": o["cash"] / size}
        bills = [k for k in rule["bills"]["kinds"] if _holds(k.get("when"), m) and _fits(k, rec["laws"])
                 and k["id"] != rec.get("tried")] if not rec["bill"] else []  # a que acabou de ser votada espera a vez de outra
        wanted = house and renome >= int(terms["renome_from"]) and len(offers) < int(terms["max_open"]) \
            and not any(q["country"] == country and q["office"] == who for q in offers) and f"{country}_{who}" not in running
        may = [x for x in rule["moves"][who] if _holds(x.get("when"), m) and round(x.get("cost", 0) * size) <= o["cash"]
               and (bills or not x.get("bill")) and (wanted or not x.get("offer"))]
        before = next((x["move"] for x in reversed(rec["last"]) if x["who"] == who), None)
        may = [x for x in may if x["id"] != before] or may  # ninguém decide a mesma coisa duas vezes seguidas, se há outra
        move, label = _pick(may, rng, (rule["ways"].get(country) or {}).get("weights")), _label(c, who, o)
        if not move:
            lines.append(f"   {label}: {rule['quiet']}")
            continue
        o["cash"] -= round(move.get("cost", 0) * size)
        for k, v in (move.get("gives") or {}).items():
            if k == "ready":
                rec["ready"] += v
            else:
                o[k] = min(100, o[k] + v)
        rec.update(move.get("sets") or {})
        boss["teams"] += int(move.get("teams", 0))
        says = move.get("says") or ""
        says = (says[rng(len(says)) - 1] if isinstance(says, list) else says).format(house=house)
        if move.get("asks"):
            ask = round(move["asks"] * size)
            ok = st["cash"] >= 3 * ask and boss["approval"] >= 40
            says = move["yes" if ok else "no"].format(amount=_br(ask))
            if ok:
                st["cash"], boss["cash"] = st["cash"] - ask, boss["cash"] + ask
        if move.get("bill"):
            k = _pick(bills, rng)
            rec["tried"] = k["id"]
            rec["bill"] = {"id": f"pl_{country}_{day}", "kind": k["id"], "lever": k["lever"], "delta": k["delta"], "what": k["what"], "cause": k["cause"],
                           "day": day, "vote_day": day + int(rule["every_days"]), "stances": []}
            says = f"mandou um projeto de lei ao Congresso, porque {k['cause']}: {k['what']}"
            stories.append((int(rule["headline"]["bill"]), f"o Congresso vota em três dias: {k['what']}"))
        if move.get("lift"):
            raised = {**lift(c, country, int(move["lift"]), says), "since": day}
        if move.get("offer"):
            offers.append({"id": f"gov_{country}_{who}_{day}", "country": country, "office": who, "scale": move["offer"],
                           "text": move["text"].format(house=house), "day": day})
        if move.get("invite"):
            due.append({"id": f"CIVICO_{country}_{day}", "day": day, "status": "due", "reminder": True, "consequence_of": country, "description": move["invite"]})
        if move.get("story"):
            stories.append((int(move["story"]), f"{label}: {says}"))
        rec["last"] = [*rec["last"], {"day": day, "who": who, "move": move["id"], "what": says}][-9:]
        lines.append(f"   {label}: {says}")
    fall = rule["crisis"]
    if st["approval"] < int(fall["approval"]):
        st["approval"] = int(fall["back_to"])
        lines.append(f"   🏛️ o Estado {fall['says']}. {fall['rule']}")
        stories.append((int(rule["headline"]["crisis"]), f"o governo {fall['says']}"))
    return stories, due, raised


def _money_line(c: Campaign, rec: dict) -> str:
    said = []
    for who, o in rec["offices"].items():
        more = f", {o['teams']} equipes" if "teams" in o else f", abrigo {o['shelter']}/4" if "shelter" in o else ""
        said.append(f"{_label(c, who, o)} {_bi(o['cash'])}, aprovação {o['approval']}{more}")
    return "   " + " · ".join(said)


def tick(c: Campaign, end_abs: int, ws: dict, events: list, report: list) -> list[dict]:
    """Na virada do dia: cada volta vencida, país por país. Devolve a notícia (knowledge_changes); ``ws`` recebe o convite."""
    rule = rules(c)
    if not rule:
        return []
    from .group import ECONOMY

    data, every, news, press = state(c), int(rule["every_days"]), [], rule["headline"]
    day = int(data.get("next", end_abs))
    if day > end_abs:
        return []
    pays, data["turn"] = paid(c, data["turn"])
    while day <= end_abs:
        data["offers"] = [o for o in data["offers"] if day - int(o["day"]) < int(rule["offers"]["expires_cycles"]) * every]
        for country, fid in sorted(touched(c).items(), key=lambda x: (x[0] != rule["home"], x[0])):
            said: list[str] = []
            rec = data["countries"].setdefault(country, None) or _born(c, country, fid, said)
            data["countries"][country] = rec
            stories, due, raised = _run(c, country, rec, day, ws, pays.pop(country, 0), data["offers"], said)
            ws.setdefault("scheduled", []).extend(due)
            if raised:
                eco = c.load_copy(ECONOMY, {"countries": {}})
                eco["countries"][country] = raised
                c.stage(ECONOMY, eco)
                said.append(f"   📈 economia de {_name(c, country)}: {raised['mood']}")
            top = max(stories, default=(0, ""), key=lambda s: s[0])
            if top[0] >= int(press["from"]):
                news.append({"holder": "_public", "item": {
                    "belief": f"{_name(c, country)}: {top[1]}", "about": [country], "source": "document", "confidence": "high",
                    "reach": {"band": press["band"], "poster": rec["offices"]["associacao"].get("faction") or country, "origin": country, "rank": "",
                              "cycle": "civic"}}})
                said.append(f"   📰 manchete ({press['band']}): {top[1]}")
            events.append({"type": "world", "location": country, "importance": 6 if top[0] >= int(press["law"]) else 4, "day": day,
                           "actors": [], "witnesses": [], "offscreen": True, "auto_knowledge": False,
                           "summary": f"{_name(c, country)}, o governo nestes {every} dias: " + "; ".join(
                               f"{_label(c, x['who'], rec['offices'][x['who']])} {x['what']}" for x in rec["last"] if x["day"] == day)})
            near = day + every > end_abs and country in c.location_chain((c.character(c.meta.get("player_character") or "") or {}).get("location"))
            report += [f"🏛️ {_name(c, country)}, o governo no dia absoluto {day} (próximo: {day + every})", _money_line(c, rec), *said] if near \
                else [f"🏛️ {_name(c, country)}, dia {day}: " + " · ".join(x.strip() for x in said)]  # longe do PC, ou volta que já passou: uma linha
        day += every
    data["next"] = day
    c.stage(FILE, data)
    report += _pending(c, data)
    return news


# ---------------------------------------------------------------- o que o PC faz com isso
def _pending(c: Campaign, data: dict) -> list[str]:
    """O que espera uma palavra do PC: a lei em votação e o contrato oferecido, com o comando uma vez só."""
    rule, out, how = rules(c), [], []
    for k, rec in data["countries"].items():
        if b := rec["bill"]:
            out.append(f"   🗳️ {_name(c, k)} ({k}) vota no dia absoluto {b['vote_day']}: {b['what']}, chance {chance(rec, rule)}%")
            how = ["o PC pode ficar fora da votação, ou --apoiar|--contra <país> --texto \"…\" [--teste rN | --trunfo <id>]"]
    pays = c.universe.rules("company")["leverage"]["becomes"]["kinds"]["contrato"]
    for o in data["offers"]:
        out.append(f"   📨 {o['id']}: {o['text']}, +{_br(pays['pay'][o['scale']])} por ciclo no caixa da casa, {pays['cycles']} ciclos")
    how += ["--aceitar|--recusar <id do contrato>"] if data["offers"] else []
    return out + ([f"   → engine civic {c.meta.get('id')} --turn T com uma destas: {'; '.join(how)}"] if how else [])


def text(c: Campaign) -> str:
    """``engine civic <c>``: os três de cada país, as leis que valem e o que espera o PC."""
    if not rules(c):
        return "este universo não tem rules/civic.json"
    data, out = state(c), []
    for country, rec in data["countries"].items():
        out += [f"🏛️ {_name(c, country)} · próxima volta no dia absoluto {data['next']} (hoje {c.today()})", _money_line(c, rec)]
        out += [f"   ⚖️ lei em vigor desde o dia {x['since']}: {x['text']} (no total, {k} {x['delta']:+g})" for k, x in rec["laws"].items()]
        out += [f"   dia {x['day']}, {_label(c, x['who'], rec['offices'][x['who']])}: {x['what']}" for x in rec["last"][-3:]]
    return "\n".join(out + _pending(c, data)) or "o governo entra na próxima virada de dia (rules/civic.json)"


def turn_line(c: Campaign) -> str | None:
    """No turn new: só o que espera uma palavra do PC."""
    if not rules(c) or not c.exists(FILE):
        return None
    data = state(c)
    out = [f"🗳️ {_name(c, k)} vota no dia absoluto {v['bill']['vote_day']}: {v['bill']['what']} ({chance(v, rules(c))}%)"
           for k, v in data["countries"].items() if v["bill"]]
    out += [f"📨 {len(data['offers'])} contrato(s) do governo à espera do PC"] if data["offers"] else []
    return " · ".join(out) + f" → engine civic {c.meta.get('id')}" if out else None


def move_ops(c: Campaign, rec: dict, rolls: list) -> tuple[list[dict], list[str]]:
    """As operações de uma decisão do PC ``{move, value, text, test, trump}`` sobre o estado anterior ao turno."""
    from .company import LEVERAGE, mine, open_leverage

    rule, data, move, key, ops = rules(c), state(c), rec.get("move"), rec.get("value"), []
    why = f"{REASON}{move}:{key}"

    def put(op, file, path, value):
        ops.append({"by": "gm", "op": op, "file": file, "path": path, "value": value, "reason": why})
    if move in ("aceitar", "recusar"):
        o = next((x for x in data["offers"] if x["id"] == key), None)
        if not o:
            raise EngineError("CIVIC", f"contrato {key} não está aberto: {', '.join(x['id'] for x in data['offers']) or 'nenhum'}")
        put("set", FILE, "offers", [x for x in data["offers"] if x["id"] != key])
        if move == "recusar":
            return ops, [f"📨 {o['text']}: recusado, sem custo"]
        if not mine(c):
            raise EngineError("CIVIC", "o contrato é da casa do PC, e ela não existe")
        row = {"id": o["id"], "scale": o["scale"], "country": o["country"], "source": rule["offices"][o["office"]]["label"], "gives": rule["offers"]["gives"],
               "since": c.today(), "status": "spent", "became": {"kind": "contrato", "text": o["text"], "day": c.today(), "by": "casa"}}
        if c.exists(LEVERAGE):
            put("append", LEVERAGE, "leverage", row)
        else:
            ops.append({"by": "gm", "op": "create", "file": LEVERAGE, "value": {"leverage": [row]}, "reason": why})
        pays = c.universe.rules("company")["leverage"]["becomes"]["kinds"]["contrato"]
        return ops, [f"🤝 {o['text']}: +{_br(pays['pay'][o['scale']])} por ciclo no caixa da casa, {pays['cycles']} ciclos"]
    if move not in ("apoiar", "contra"):
        raise EngineError("CIVIC", "decisão: apoiar, contra, aceitar ou recusar")
    country = data["countries"].get(key) or {}
    bill, weight = country.get("bill"), rule["bills"]["weight"]
    if not bill:
        raise EngineError("CIVIC", f"{key} não tem lei em votação ({', '.join(k for k, v in data['countries'].items() if v['bill']) or 'nenhum país tem'})")
    if len(str(rec.get("text") or "").split()) < 4:
        raise EngineError("CIVIC", f"--texto diz o que o PC fez. {rule['bills']['how']}")
    if rec.get("trump"):
        x = next((t for t in open_leverage(c) if t["id"] == rec["trump"] and t["country"] in c.location_chain(key)), None)
        if not x:
            raise EngineError("CIVIC", f"trunfo {rec['trump']} não está aberto nesse país: {', '.join(t['id'] for t in open_leverage(c)) or 'nenhum'}")
        by, n, at = "trunfo", int(weight["trump"][x["scale"]]), f"leverage[id={x['id']}]"
        put("set", LEVERAGE, f"{at}.status", "spent")
        put("set", LEVERAGE, f"{at}.became", {"kind": "favor", "text": rec["text"], "day": c.today(), "by": "casa"})
    elif rec.get("test"):
        r = next((r for r in rolls if r.get("id") == rec["test"] and r.get("skill")), None)
        if not r:
            raise EngineError("CIVIC", f"--teste {rec['test']}: não há esse teste de perícia no turno")
        by, n = "conversa", int(weight.get(r.get("degree"), 0))
    else:
        from .coalition import has_title

        by, n = "palavra", _renome(c, key) // int(weight["renome_per"]) * (2 if has_title(c) else 1)
    if any(s["by"] == by for s in bill["stances"]):
        raise EngineError("CIVIC", f"{by}: esse meio já pesou nesse projeto, cada um vale uma vez (rules/civic.json#bills.how)")
    stance = {"by": by, "weight": n if move == "apoiar" else -n, "text": rec["text"], "day": c.today()}
    put("append", FILE, f"countries.{key}.bill.stances", stance)
    before = chance(country, rule)
    bill["stances"].append(stance)
    return ops, [f"🗳️ {bill['what']}: {by} {stance['weight']:+d}, chance {before}% → {chance(country, rule)}%, votação no dia absoluto {bill['vote_day']}"]


def run_move(c: Campaign, rec: dict, turn: str) -> dict:
    from .apply_base import turn_rel

    if not rules(c):
        raise EngineError("CIVIC", "este universo não tem rules/civic.json")
    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se grava decisão em turno proposto ({turn})")
    if data.get("civic_moves"):
        raise EngineError("CIVIC", "uma decisão por turno diante do governo: aplique este e abra outro")
    rec = {k: v for k, v in rec.items() if v is not None}
    ops, lines = move_ops(c, rec, data.get("rolls") or [])
    data["civic_moves"] = [rec]
    data.setdefault("state_changes", []).extend(ops)
    c.write_now(rel, data)
    return {"move": rec, "lines": lines}


def check(c: Campaign, turn: dict, rep: Report) -> None:
    """apply, antes das operações: refaz a decisão do PC e recusa a mão no governo."""
    if not rules(c):
        return
    want = []
    for rec in turn.get("civic_moves") or []:
        try:
            want += move_ops(c, rec, turn.get("rolls") or [])[0]
        except (EngineError, KeyError, TypeError, ValueError) as exc:
            rep.error("CIVIC", f"{rec}: {getattr(exc, 'message', exc)}")

    def key(o):
        return str([o.get(k) for k in ("op", "file", "path", "value", "reason")])
    have = [o for o in turn.get("state_changes") or [] if str(o.get("reason") or "").startswith(REASON) or o.get("file") == FILE]
    if sorted(map(key, have)) != sorted(map(key, want)):
        rep.error("CIVIC", f"{rules(c)['by_hand']}. {rules(c)['bills']['how']}")
