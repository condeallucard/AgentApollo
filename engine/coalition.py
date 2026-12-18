"""A coalizão contra a calamidade (só o universo com rules/coalition.json; autor 2026-12-17: 'Jeju é tudo ele que faz, a
articulação, um chamando o outro'): quem junta a raide do topo liga para cada um pelo nome, cada um decide por vontade, quem aceita
puxa mais um, o que falta vem de fora com cachê, e o resultado e as baixas saem do dado do engine. Também roda a calamidade
dos outros países e o debate do título do PC.
"""

from __future__ import annotations

from . import civic, firm
from .civic import _bi
from .campaign import Campaign
from .errors import EngineError, Report
from .opt_in import _roll, seeded

FILE, REASON, OPEN = "world/coalition.json", "coalizao:", "aberta"


def rules(c: Campaign) -> dict:
    return c.universe.optional_rules("coalition")


def state(c: Campaign) -> dict:
    return c.load_copy(FILE, {"raids": {}, "people": {}, "title": None})


def _sheets(c: Campaign) -> dict:
    """{registro do cânone: id da ficha} de quem tem ficha na campanha."""
    return {ch["canon_ref"]: cid for cid, ch in c.characters().items() if ch.get("canon_ref")}


def _name(c: Campaign, rid: str) -> str:
    return (c.universe.canon().get(rid) or c.character(rid) or {}).get("name") or rid


def _pc(c: Campaign) -> dict:
    return c.character(c.meta.get("player_character") or "") or {}


def has_title(c: Campaign) -> bool:
    return bool(((c.load(FILE, {}) or {}).get("title") or {}).get("since")) if rules(c) else False


def strength(c: Campaign, cid: str) -> float:
    """A força de uma ficha na coalizão: o peso do rank real vezes as cabeças da tropa."""
    from .rules import real_rank

    ch = c.character(cid) or {}
    sword = ((ch.get("abilities") or {}).get("sword") or {}).get("rank")
    n = int((ch.get("troop") or {}).get("reserve") or 1) if ch.get("troop") else 1
    rank = (ch.get("monster") or {}).get("guild_rank") or real_rank(c.universe, ch, sword)  # a sombra luta pelo rank dela
    return float(rules(c)["weight"].get(rank, 0)) * n


def force(raid: dict) -> float:
    return round(len(raid["yes"]) + sum(int(x["n"]) for x in raid["abroad"]) + sum(float(x["force"]) for x in raid["sent"]), 2)


def odds(c: Campaign, raid: dict, ready: int = 0) -> int:
    r = rules(c)["result"]
    ratio = force(raid) / max(1, int(raid["need"]) - (int(r["rehearsed"]) if ready else 0))
    return max(int(r["min"]), min(int(r["max"]), round(int(r["base"]) * ratio * ratio)))


def _boss(c: Campaign, gov: dict) -> dict:
    return ((gov.get("countries") or {}).get(rules(c)["home"]) or {}).get("offices") or {}


# ---------------------------------------------------------------- cada um decide
def _will(c: Campaign, data: dict, raid: dict, row: dict, day: int, gov: dict) -> int:
    k = rules(c)["chance"]
    me = data["people"].get(row["id"]) or {}
    n = int(row["base"]) + min(int(k["accepted_max"]), int(k["per_accepted"]) * len(raid["yes"]))
    n += int(k["pulled"]) * any(row["id"] in r["pulls"] for r in rules(c)["roster"] if r["id"] in raid["yes"])
    n += (int(k["pc_title"]) if has_title(c) else int(k["pc"])) * bool(raid.get("pc") or raid["sent"])
    n += (int((_boss(c, gov).get("associacao") or {}).get("approval", 50)) - 50) // int(k["approval_div"])
    n += int((raid.get("talked") or {}).get(row["id"], 0)) - int(k["again"]) * int(raid["no"].get(row["id"], {}).get("times", 0))
    n -= int(k["tired"]) * (day - int(me.get("last", -99)) < int(k["tired_days"]))
    return 100 if n >= 100 else max(int(k["min"]), min(int(k["max"]), n))


def _out(c: Campaign, data: dict, rid: str, day: int, sheets: dict) -> bool:
    """Morto, ou ferido até hoje."""
    me = data["people"].get(rid) or {}
    return bool(me.get("dead")) or int(me.get("hurt_until", -1)) >= day or (c.character(sheets.get(rid, "")) or {}).get("status") == "dead"


def _call_home(c: Campaign, data: dict, raid: dict, day: int, n: int, rng, gov: dict, said: list) -> None:
    sheets, pulled = _sheets(c), {x for r in rules(c)["roster"] if r["id"] in raid["yes"] for x in r["pulls"]}
    # quem recusou só ouve de novo quando o grupo cresceu, ou quando o PC falou com ele
    free = [r for r in rules(c)["roster"] if r["id"] not in raid["yes"] and not _out(c, data, r["id"], day, sheets)
            and (r["id"] not in raid["no"] or force(raid) > raid["no"][r["id"]]["at"] and _will(c, data, raid, r, day, gov) > int(rules(c)["chance"]["min"])
                 or r["id"] in (raid.get("talked") or {}))]
    for row in sorted(free, key=lambda r: (r["id"] in raid["no"], r["id"] not in pulled, -int(r["base"])))[:n]:
        need, roll = _will(c, data, raid, row, day, gov), rng(100)
        who = _name(c, row["id"]) + (f" ({row['house']})" if row["house"] else "")
        by = next((_name(c, r["id"]) for r in rules(c)["roster"] if r["id"] in raid["yes"] and row["id"] in r["pulls"]), None)
        (raid.get("talked") or {}).pop(row["id"], None)
        if roll <= need:
            raid["yes"].append(row["id"])
            raid["no"].pop(row["id"], None)
            said.append(f"   ✅ {who} vai{f', chamado por {by}' if by else ''}: {row['yes']} (d100 = {roll} em {need}%)")
        else:
            raid["no"][row["id"]] = {"times": int(raid["no"].get(row["id"], {}).get("times", 0)) + 1, "at": force(raid)}
            said.append(f"   ❌ {who} recusa: {row['no']} (d100 = {roll} em {need}%)")


def _call_abroad(c: Campaign, raid: dict, n: int, rng, gov: dict, said: list) -> None:
    done, regions = {x["id"] for x in raid["abroad"]} | set(raid["asked"]), (c.load("world/fame.json", {}) or {}).get("regions") or {}
    rows, queue = [r for r in rules(c)["abroad"] if r["id"] not in done], bool(raid.get("queue"))
    for row in sorted(rows, key=lambda r: -int(r.get("queue_base" if queue else "base", r["base"])))[:n]:
        raid["asked"].append(row["id"])
        need = int(row.get("queue_base", row["base"])) if queue else int(row["base"])
        if raid.get("pc") or raid["sent"]:
            need += int((regions.get(row["country"]) or {}).get("renome", 0) or 0) // 5
        heads = row.get("queue_count", row["count"]) if queue else row["count"]
        heads, roll = heads if isinstance(heads, int) else _roll(heads, rng), rng(100)
        fee, boss = heads * int(row["fee"]), _boss(c, gov)
        payer = next((boss[k] for k in ("associacao", "estado") if k in boss and boss[k]["cash"] >= fee), None)
        if roll > need:
            said.append(f"   ❌ {row['name']}: {row['no']} (d100 = {roll} em {need}%)")
        elif boss and not payer:
            said.append(f"   💸 {row['name']} viria com {heads}, e ninguém tem {civic._br(fee)} para o cachê")
        else:
            if payer:
                payer["cash"] -= fee
            raid["abroad"].append({"id": row["id"], "n": heads})
            said.append(f"   ✈️ {row['name']} {row['yes']}: {heads} rank S, cachê de {civic._br(fee)} (d100 = {roll} em {need}%)")


# ---------------------------------------------------------------- o dia da raide
def _resolve(c: Campaign, data: dict, raid: dict, day: int, rng, ready: int, said: list) -> str:
    """Rola o resultado e as baixas; devolve a manchete."""
    r, sheets = rules(c)["result"], _sheets(c)
    need, roll = odds(c, raid, ready), rng(100)
    won, loose = roll <= need, force(raid) / int(raid["need"]) >= float(r["safe"])
    dead, hurt = [], []
    risk = 0 if won and loose else int(r["dies_tight"] if won else r["dies_lost"])
    for rid in raid["yes"]:
        me = data["people"].setdefault(rid, {})
        me["last"], fate = day, rng(100)
        if fate <= risk:
            me["dead"] = day
            dead.append(_name(c, rid))
            if cid := sheets.get(rid):
                ch = c.load_copy(c.character_path(cid))
                ch["status"] = "dead"
                if (ch.get("stats") or {}).get("hp"):
                    ch["stats"]["hp"]["current"] = 0
                c.stage(c.character_path(cid), ch)
        elif fate <= risk + int(r["hurt"]):
            me["hurt_until"] = day + int(r["hurt_days"])
            hurt.append(_name(c, rid))
    for other in data["raids"].values():  # quem caiu ou se feriu sai da outra lista em que estava, se não sara a tempo
        if other is not raid and other.get("yes"):
            other["yes"] = [x for x in other["yes"] if not _out(c, data, x, int(other["leaves"] or day), sheets)]
    lost = sum(rng(100) <= risk for x in raid["abroad"] for _ in range(int(x["n"])))
    raid.update(status="fechada" if won else "rompida", ended=day, dead=dead, lost_abroad=lost)
    _shut(c, raid, won)
    toll = "; ".join(filter(None, (f"{'morreram' if len(dead) > 1 else 'morreu'} {', '.join(dead)}" if dead else "", f"{lost} de fora {'morreram' if lost > 1 else 'morreu'}" if lost else "",
                                   f"feridos: {', '.join(hurt)}" if hurt else ""))) or "todos voltaram inteiros"
    said.append(f"   {'🏁 a coalizão fechou' if won else '💥 a coalizão caiu, e os monstros saem'}: {toll} (d100 = {roll} em {need}%)")
    return f"a coalizão {'venceu' if won else 'perdeu'}: {toll}"


def _shut(c: Campaign, raid: dict, won: bool) -> None:
    """O lugar, se já existe: fecha, ou o relógio dele enche hoje e a ruptura segue pela regra de sempre."""
    rel = f"world/locations/{raid.get('loc')}.json"
    if not raid.get("loc") or not c.exists(rel):
        return
    loc = c.load_copy(rel)
    if won:
        loc["closed"] = True
    elif loc.get("clock"):
        loc["clock"]["filled"] = max(int(loc["clock"]["filled"]), int(loc["clock"]["segments"]) - 1)
        loc["clock"]["next_tick_day"] = raid["ended"]
    c.stage(rel, loc)


def _blank(label: str, day: int, need: int, **more) -> dict:
    return {"label": label, "opened": day, "next": day, "need": need, "status": OPEN, "yes": [], "no": {}, "abroad": [], "asked": [], "sent": [],
            "pc": False, "talked": {}, "leaves": None, **more}


def _enlist(c: Campaign, data: dict, ws: dict, end_abs: int) -> None:
    """A calamidade que a agenda do mundo já abriu e ainda não tem quem a enfrente."""
    rule = rules(c)
    for s in ws.get("scheduled") or []:
        sid, day = str(s.get("id")), int(s.get("day", 10**9))
        if sid in data["raids"]:
            continue
        if s.get("recurring") == rule["portal"]["recurring"] and s.get("status") == "done" and day <= end_abs:
            loc = rule["portal"]["place"].format(id=sid.lower())
            place = c.location(loc) or {}
            # o que já acabou antes de esta regra valer na mesa fica como está
            over = place.get("closed") or (place.get("clock") or {}).get("status") == "complete" or (not place and end_abs - day > 7)
            data["raids"][sid] = _blank(f"o {place.get('name') or rule['portal']['label']}", day, int(rule["portal"]["need"]), loc=loc, kind="portal",
                                        status="passou" if over else OPEN, next=max(day, end_abs - 1) if place else day)
        elif s.get("recurring") == rule["world"]["recurring"] and s.get("status") == "done" and day <= end_abs:
            rows = rule["world"]["countries"]
            pick, rng = None, seeded(c.meta.get("id"), "world-gate", sid)
            at = rng(sum(int(r["pop"]) for r in rows))
            for pick in rows:
                at -= int(pick["pop"])
                if at <= 0:
                    break
            data["raids"][sid] = {"label": f"o {rule['portal']['label']} ({civic._name(c, pick['id'])})", "opened": day, "next": day, "status": OPEN,
                                  "kind": "fora", "country": pick["id"], "holds": int(pick["holds"]), "loc": rule["portal"]["place"].format(id=sid.lower())}
        elif (q := rule["queue"].get(s.get("canon_queue"))) and s.get("status") == "pending" and end_abs >= day - int(q["opens_before"]):
            data["raids"][sid] = _blank(q["label"], day - int(q["opens_before"]), int(q["need"]), kind="fila", queue=s["canon_queue"], leaves=day,
                                        next=max(end_abs, day - int(q["opens_before"])))


def _day(c: Campaign, data: dict, raid: dict, sid: str, day: int, ws: dict, gov: dict, said: list, due: list) -> str | None:
    """Um dia da coalizão: quem foi chamado, se já dá para ir, e o resultado. Devolve a manchete, se houve."""
    rule, rng, press = rules(c), seeded(c.meta.get("id"), "coalition", sid, day), None
    spec, queue, home = rule["portal"], rule["queue"].get(raid.get("queue")), (gov.get("countries") or {}).get(rule["home"]) or {}
    age, ready = day - int(raid["opened"]), int(home.get("ready", 0) or 0)

    def remind(tag: str, text: str) -> None:
        due.append({"id": f"COALIZAO_{sid}_{tag}", "day": day, "status": "due", "reminder": True, "consequence_of": sid, "description": text})
    if age == 0 and not queue:
        press = "abriu, e é calamidade internacional"
    if raid["leaves"] == day:
        if raid["pc"]:
            raid["status"] = "na mesa"
            remind("parte", f"{raid['label']}: a raide parte hoje com o PC, e se joga na mesa. Vão {_who(c, raid)}")
            return "a raide parte hoje"
        return _resolve(c, data, raid, day, rng, ready, said)
    if age >= (0 if queue else 1) and not raid.get("invited"):
        raid["invited"] = True
        remind("convite", f"{rule['caller_label']} convida o PC para {raid['label']}: ele entra, manda gente, ajuda a convencer alguém ou deixa com eles "
                          f"(engine coalition). Convite, nunca cobrança")
        press = f"{rule['caller_label']} convoca os rank S"
    if not queue or age % int(queue["every"]) == 0:
        before = force(raid)
        _call_home(c, data, raid, day, 1 if queue else int(spec["calls_per_day"]), rng, gov, said)
        if age >= 1:
            _call_abroad(c, raid, 1 if queue else 2, rng, gov, said)
        if queue and force(raid) > before:
            press = f"mais gente entra, e agora são {force(raid):g} rank S"
    if raid["leaves"] is None and (force(raid) >= int(raid["need"]) or age >= int(spec["last_day"]) - 1):
        if force(raid) >= int(spec["min_to_go"]) or raid["pc"]:
            raid["leaves"] = day + 1
        else:
            raid.update(status="desistiu", ended=day)
            said.append(f"   🚧 {rule['caller_label']} não manda {force(raid):g} para morrer: tira o povo do caminho e espera a ruptura")
            return f"{rule['caller_label']} desiste da raide e esvazia a região"
    if raid["leaves"] == day + 1:
        remind("vespera", f"{raid['label']}: a raide parte amanhã com {_who(c, raid)}, chance {odds(c, raid, ready)}%. É a última hora de o PC entrar, mandar "
                          f"gente ou aconselhar")
        press = f"a raide parte amanhã, com força de {force(raid):g} rank S"
    return press


def _world_day(c: Campaign, raid: dict, sid: str, day: int, said: list, due: list) -> str | None:
    """A calamidade em outro país: o pedido de ajuda e o fim sem o PC."""
    rule, age, regions = rules(c)["world"], day - int(raid["opened"]), (c.load("world/fame.json", {}) or {}).get("regions") or {}
    where = civic._name(c, raid["country"])
    if age == 0:
        return "abriu, e é calamidade internacional"
    if age == int(rule["sos_day"]) and raid["holds"] < int(rule["sos_below"]):
        known = max(int((regions.get(k) or {}).get("renome", 0) or 0) for k in (raid["country"], "loc_mundo"))
        if known >= int(rule["sos_renome"]):
            due.append({"id": f"COALIZAO_{sid}_socorro", "day": day, "status": "due", "reminder": True, "consequence_of": sid,
                        "description": f"{where} pede ajuda ao PC contra {raid['label']}: rompe em {int(rule['end_day']) - age} dias se ninguém fechar. Pedido, "
                                       f"nunca cobrança. Se ele vai, o lugar nasce com o id {raid['loc']}"})
        return f"{where} pede ajuda ao mundo"
    if age < int(rule["end_day"]):
        return None
    roll = seeded(c.meta.get("id"), "world-gate-end", sid)(100)
    won = roll <= int(raid["holds"])
    raid.update(status="fechada" if won else "rompida", ended=day)
    _shut(c, raid, won)
    said.append(f"   {'🏁 fechado' if won else '💥 rompeu'} (d100 = {roll} em {raid['holds']}%)")
    if not won and c.universe.optional_rules("company").get("firm"):
        from .group import ECONOMY

        eco = c.load_copy(ECONOMY, {"countries": {}})
        eco["countries"][raid["country"]] = {**firm.lift(c, raid["country"], int(rule["crisis"]), f"a ruptura S em {where}"), "since": day}
        c.stage(ECONOMY, eco)
    return "foi fechado" if won else "rompeu, e a região caiu"


def _who(c: Campaign, raid: dict) -> str:
    names = [_name(c, x) for x in raid["yes"]] + [f"{next(r['name'] for r in rules(c)['abroad'] if r['id'] == x['id'])} ({x['n']} rank S)" for x in raid["abroad"]]
    names += [f"{x['name']} (do PC, força {x['force']:g})" for x in raid["sent"]]
    return ", ".join(names) or "ninguém ainda"


# ---------------------------------------------------------------- o título
def _title_day(c: Campaign, data: dict, day: int, said: list, events: list) -> str | None:
    rule, fame = rules(c)["title"], c.load("world/fame.json", {}) or {}
    t, regions = data["title"], fame.get("regions") or {}
    if not t:
        feat = next((m for m in fame.get("marks") or [] if str(m["id"]).partition("@")[0] in rule["feats"]), None)
        if not feat:
            return None
        own = [x for x in (civic.country_of(c, feat.get("where")), (_pc(c).get("profile") or {}).get("home_country")) if x]
        t = data["title"] = {"feat": feat["id"], "next": day + 1, "own": list(dict.fromkeys(own)), "yes": [], "no": [], "since": None}
    if t["since"] or day < int(t["next"]):
        return None
    t["next"] = day + int(rule["every"])
    line = [x for x in dict.fromkeys([*t["own"], *rule["asks"]]) if x not in t["yes"]]
    if not any(x in t["own"] for x in t["yes"]):
        line = [x for x in line if x in t["own"]] or line
    who = next((x for x in line if x not in t["no"]), line[0])
    if who in t["no"]:  # todos já falaram: começa outra volta
        t["no"] = []
    known = max(int((regions.get(k) or {}).get("renome", 0) or 0) for k in (who, "loc_mundo"))
    need, roll = min(95, int(rule["base"]) + known // int(rule["renome_div"])), seeded(c.meta.get("id"), "title", day)(100)
    ok = roll <= need
    t["yes" if ok else "no"].append(who)
    said.append(f"🎖️ {rule['label']}: {civic._name(c, who)} {rule['yes' if ok else 'no']} o PC ({len(t['yes'])} de {rule['needs']}; d100 = {roll} em {need}%)")
    if len(t["yes"]) >= int(rule["needs"]) and (not t["own"] or any(x in t["own"] for x in t["yes"])):
        t["since"] = day
        events.append({"type": "world", "summary": f"O mundo reconhece {_pc(c).get('name')} como {rule['label']}: {', '.join(civic._name(c, x) for x in t['yes'])} assinam",
                       "actors": [], "witnesses": [], "importance": 9, "day": day, "offscreen": True, "auto_knowledge": False})
        said.append(f"   🏅 o título é dele. {rule['gives']}")
        return f"{_pc(c).get('name')} é reconhecido como {rule['label']}"
    return f"{civic._name(c, who)} {rule['yes' if ok else 'no']} {_pc(c).get('name')} como {rule['label']}"


# ---------------------------------------------------------------- o tick
def tick(c: Campaign, end_abs: int, ws: dict, events: list, report: list, title: bool = True) -> list[dict]:
    """Os dias que faltam de cada coalizão, até ``end_abs``. Roda antes do relógio do lugar (a raide que parte no dia 6 fecha antes
    da ruptura) e depois da agenda (a calamidade que abriu hoje). Devolve a notícia; ``ws`` recebe o convite e a véspera."""
    if not rules(c):
        return []
    data, gov, news, due = state(c), civic.state(c), [], []
    _enlist(c, data, ws, end_abs)
    if not data["raids"] and not data["title"] and not data.get("bounties") and not (c.load("world/fame.json", {}) or {}).get("marks"):
        return []
    inside = c.location_chain(_pc(c).get("location"))

    def tell(head: str, day: int, where: str) -> None:
        news.append({"holder": "_public", "item": {
            "belief": head[0].upper() + head[1:], "about": [where], "source": "document", "confidence": "high",
            "reach": {"band": rules(c)["band"], "poster": (_boss(c, gov).get("associacao") or {}).get("faction") or where, "origin": where, "rank": "",
                      "cycle": "coalition"}}})
    _collect(c, data, gov, end_abs, due, tell)
    for sid, raid in data["raids"].items():
        out, sched = raid["kind"] == "fora", next((s for s in ws.get("scheduled") or [] if s.get("id") == sid), {})
        where = raid.get("country") or (rules(c)["queue"].get(raid.get("queue")) or {}).get("where") or rules(c)["home"]
        while raid["status"] == OPEN and int(raid["next"]) <= end_abs:
            day, said, loc = int(raid["next"]), [], c.location(raid.get("loc") or "") or {}
            raid["next"] = day + 1
            if loc.get("closed") or sched.get("status") == "cancelled" or raid.get("queue") and sched.get("status") == "done" and day < int(raid["leaves"]):
                raid.update(status="passou", ended=day)
                report.append(f"⚔️ {raid['label']}: já não há o que enfrentar, e a coalizão se desfaz")
                break
            if raid.get("loc") in inside:  # o PC está lá dentro: ninguém entra atrás dele nem decide por ele
                raid["next"] = end_abs + 1
                break
            head = _world_day(c, raid, sid, day, said, due) if out else _day(c, data, raid, sid, day, ws, gov, said, due)
            if head:
                tell(f"{raid['label']}: {head}", day, where)
            if raid["status"] == "desistiu" and not loc:  # sem lugar na campanha não há relógio que o rompa depois
                raid["status"] = "rompida"
            if raid["status"] in ("fechada", "rompida") and not loc and not out:
                due.append({"id": f"COALIZAO_{sid}_fim", "day": day, "status": "due", "reminder": True, "consequence_of": sid, "description":
                            f"{raid['label']}: {head}. O resultado já saiu do engine: o World diz o que isso muda no lugar, e quem chora quem"})
            if raid["status"] in ("fechada", "rompida", "desistiu"):
                events.append({"type": "world", "summary": f"{raid['label'][0].upper()}{raid['label'][1:]}: {head}", "location": where if c.location(where) else None, "actors": [], "witnesses": [],
                               "importance": 8, "day": day, "offscreen": True, "auto_knowledge": False})
            if said or head:
                size = "" if out else f", força {force(raid):g} de {raid['need']}"
                report += [f"⚔️ {raid['label']}, dia absoluto {day}{size}" + (f": {head}" if head else ""), *said]
    if title:
        day, said = end_abs, []
        if head := _title_day(c, data, day, said, events):
            tell(head, day, (data["title"]["own"] or [rules(c)["home"]])[0])
        report += said
    have = {s.get("id") for s in ws.setdefault("scheduled", [])}
    ws["scheduled"] += [s for s in due if s["id"] not in have]
    c.stage(FILE, data)
    if gov.get("countries"):
        c.stage(civic.FILE, gov)
    return news


def ended(c: Campaign, country: str) -> list[tuple[str, str]]:
    """[(id, closed|broken)] do que acabou sem virar lugar da campanha, para o governo do país sentir."""
    if not rules(c):
        return []
    return [(sid, "closed" if r["status"] == "fechada" else "broken") for sid, r in ((c.load(FILE, {}) or {}).get("raids") or {}).items()
            if r["status"] in ("fechada", "rompida") and (r.get("country") or rules(c)["home"]) == country and not c.location(r.get("loc") or "")]


# ---------------------------------------------------------------- o que o PC vê e faz
def _open(c: Campaign, data: dict) -> list[tuple[str, dict]]:
    return [(sid, r) for sid, r in data["raids"].items() if r["status"] == OPEN]


def _line(c: Campaign, raid: dict) -> str:
    if raid["kind"] == "fora":
        return f"⚔️ {raid['label']}: aberto no dia absoluto {raid['opened']}, chance de o país dar conta {raid['holds']}%"
    if raid.get("loc") in c.location_chain(_pc(c).get("location")):
        return f"⚔️ {raid['label']}: o PC está lá dentro, e ninguém parte enquanto isso"
    return (f"⚔️ {raid['label']}: força {force(raid):g} de {raid['need']}, chance {odds(c, raid)}%"
            + (f", parte no dia absoluto {raid['leaves']}" if raid["leaves"] else "") + (", o PC vai" if raid["pc"] else ""))


def text(c: Campaign) -> str:
    """``engine coalition <c>``: quem vai, quem recusou, o que pede, e o título."""
    if not rules(c):
        return "este universo não tem rules/coalition.json"
    data, out, rule = state(c), [], rules(c)
    for sid, raid in _open(c, data):
        out.append(f"{_line(c, raid)} ({sid})")
        if raid["kind"] != "fora":
            out.append(f"   vão: {_who(c, raid)}")
            out += [f"   recusou: {_name(c, r['id'])} ({r['id']}): {r['no']}" for r in rule["roster"] if r["id"] in raid["no"]]
    if any(r["kind"] != "fora" for _, r in _open(c, data)):
        out.append(f"   → engine coalition {c.meta.get('id')} --raide <id> --turn T com uma destas: --entrar; --mandar <ficha do PC>; "
                   f"--convencer <id de quem> --texto \"…\" --teste rN")
    out += [f"⚔️ {r['label']}: {r['status']} no dia absoluto {r['ended']}" for r in list(data["raids"].values())[-6:] if r.get("ended")]
    if t := data["title"]:
        out.append(f"🎖️ {rule['title']['label']}: " + (f"do PC desde o dia absoluto {t['since']}. {rule['title']['gives']}" if t["since"] else
                                                       f"{len(t['yes'])} de {rule['title']['needs']} países reconhecem ({', '.join(civic._name(c, x) for x in t['yes']) or 'nenhum'})"))
    return "\n".join(out) or "nenhuma calamidade aberta (rules/coalition.json)"


def turn_line(c: Campaign) -> str | None:
    if not rules(c) or not c.exists(FILE):
        return None
    data = state(c)
    out = [_line(c, r) for _, r in _open(c, data)] + ([f"🎖️ o PC é {rules(c)['title']['label']}"] if has_title(c) else [])
    return " · ".join(out) + f" → engine coalition {c.meta.get('id')}" if out else None


def move_ops(c: Campaign, rec: dict, rolls: list, turn_ops: list | None = None) -> tuple[list[dict], list[str]]:
    """As operações de uma decisão do PC ``{raid, move, who, text, test}`` sobre o estado anterior ao turno."""
    data, sid, move, who = state(c), rec.get("raid"), rec.get("move"), rec.get("who")
    if move == "pagar":
        return _bounty(c, data, str(sid), int(rec.get("entre") or 1), turn_ops or [])
    raid = dict(_open(c, data)).get(sid)
    if not raid or raid["kind"] == "fora":
        raise EngineError("COALITION", f"--raide {sid}: não há coalizão aberta com esse id ({', '.join(k for k, r in _open(c, data) if r['kind'] != 'fora') or 'nenhuma'})")

    def put(path, value):
        return [{"by": "gm", "op": "set", "file": FILE, "path": f"raids.{sid}.{path}", "value": value, "reason": f"{REASON}{move}:{sid}"}]
    if move == "entrar":
        return put("pc", True), [f"⚔️ o PC entra em {raid['label']}: no dia da partida a raide se joga na mesa, e a presença dele anima quem ainda não decidiu"]
    if move == "mandar":
        ch, pc = c.character(who or "") or {}, c.meta.get("player_character")
        mine = pc in ((ch.get("troop") or {}).get("owner"), (ch.get("shadow") or {}).get("owner")) or who in {m for f in _houses(c) for m in f.get("members") or []}
        if not ch or not mine or any(x["id"] == who for x in raid["sent"]):
            raise EngineError("COALITION", f"--mandar {who}: uma tropa do PC ou alguém da casa dele, que ainda não foi mandado")
        got = strength(c, who)
        if not got:
            raise EngineError("COALITION", f"{who}: abaixo do rank A não muda a conta de um portal S (rules/coalition.json#weight)")
        sent = [*raid["sent"], {"id": who, "name": ch.get("name", who), "force": got}]
        return put("sent", sent), [f"⚔️ {ch.get('name', who)} vai: força {force(raid):g} → {force({**raid, 'sent': sent}):g} de {raid['need']}"]
    if move != "convencer":
        raise EngineError("COALITION", "decisão: entrar, mandar, convencer ou pagar")
    row = next((r for r in rules(c)["roster"] if r["id"] == who), None)
    if not row or who in raid["yes"] or who in (raid.get("talked") or {}) or who in (raid.get("heard") or []):
        raise EngineError("COALITION", f"--convencer {who}: alguém da lista que ainda não vai, uma vez por raide ({', '.join(r['id'] for r in rules(c)['roster'] if r['id'] not in raid['yes'])})")
    roll = next((r for r in rolls if r.get("id") == rec.get("test") and r.get("skill")), None)
    if not roll or len(str(rec.get("text") or "").split()) < 4:
        raise EngineError("COALITION", "--convencer pede --texto com o que o PC disse e --teste com o teste de perícia do turno")
    gain = {"critical_success": 45, "success": 30, "partial": 10, "critical_failure": -20}.get(roll.get("degree"), 0)
    ops = put("talked", {**(raid.get("talked") or {}), who: gain}) + put("heard", [*(raid.get("heard") or []), who])
    return ops, [f"🗣️ {_name(c, who)}: {gain:+d} na próxima ligação, que é na virada do dia"]


def _bounty(c: Campaign, data: dict, lid: str, among: int, turn_ops: list) -> tuple[list[dict], list[str]]:
    """O pagamento da calamidade fechada antes de romper (rules/coalition.json#bounty; DEV-20261218-SL-95): a parte do país na
    hora, e a dos outros quando o prazo vence. O caixa dos países anda no tick."""
    spec, loc, old = rules(c)["bounty"], c.location(lid) or {}, (data.get("bounties") or {}).get(lid)
    file, pcf = f"world/locations/{lid}.json", c.character_path(c.meta["player_character"])

    def ops(record: dict, value: int) -> list[dict]:
        why = f"{REASON}pagar:{lid}"
        kept = {**(data.get("bounties") or {}), lid: record}
        return [{"by": "gm", "op": "set", "file": FILE, "path": "bounties", "value": kept, "reason": why} if c.exists(FILE) else
                {"by": "gm", "op": "create", "file": FILE, "value": {**data, "bounties": kept}, "reason": why},
                {"by": "gm", "op": "inc", "file": pcf, "path": "money.copper", "value": value, "reason": why}]
    if old:
        if old["paid"] or c.today() < old["due"]:
            raise EngineError("COALITION", f"{lid}: " + ("a calamidade já foi paga inteira" if old["paid"] else f"a segunda parte cai no dia absoluto {old['due']}"))
        return ops({**old, "paid": True}, old["rest"]), [f"💰 {_bi(old['rest'])} dos outros países: " + _shares(c, old["shares"])]
    closing = next((t for t in [{"state_changes": turn_ops}, *(c.load(x) for x in sorted(c.listdir("turns"), reverse=True)[:30])]
                    if (t.get("clock_after") or {}).get("absolute_day", c.today()) >= c.today() - 1
                    and any(o.get("file") == file and o.get("path") == "closed" and o.get("value") is True for o in t.get("state_changes") or [])), None)
    if loc.get("kind") != "portal" or loc.get("rank_real") != spec["rank"] or (loc.get("clock") or {}).get("status") == "complete" or closing is None:
        raise EngineError("COALITION", f"--pagar {lid}: um portal {spec['rank']} que fechou agora, antes de romper (rules/coalition.json#bounty)")
    if any(str(o.get("reason") or "").startswith("pagamento:") for o in closing.get("state_changes") or []):
        raise EngineError("COALITION", f"{lid}: o turno que o fechou já pagou a calamidade")
    if among < 1:
        raise EngineError("COALITION", "--entre N: quantos entraram, o PC incluído")
    rows = civic.rules(c)["size"]
    here = next((x for x in c.location_chain(lid) if x in rows), None)
    total = round(int(c.universe.rules("economy")["raid_haul"]["by_rank"][spec["rank"]]) * (1 + civic.lever(c, here, "break_bonus")) / among)
    now, others = round(total * float(spec["now"])), {k: v for k, v in rows.items() if k != here}
    rest, size = total - now, sum(others.values())
    shares = {k: round(rest * v / size) for k, v in sorted(others.items(), key=lambda x: -x[1])}
    record = {"country": here, "total": total, "now": now, "rest": rest, "among": among, "shares": shares, "due": c.today() + int(spec["days"]), "paid": False}
    return ops(record, now), [f"💰 calamidade fechada, {_bi(total)} para o PC{f' (um de {among})' if among > 1 else ''}: {_bi(now)} agora, "
                              f"de {_name_of(c, here) if here else 'onde o portal abriu'}; {_bi(rest)} em até {spec['days']} dias, dos outros países: {_shares(c, shares)}"]


def _name_of(c: Campaign, lid: str) -> str:
    return (c.location(lid) or {}).get("name") or civic._name(c, lid)


def _shares(c: Campaign, shares: dict) -> str:
    return ", ".join(f"{_name_of(c, k)} {_bi(v)}" for k, v in shares.items())


def _collect(c: Campaign, data: dict, gov: dict, end_abs: int, due: list, tell) -> None:
    """O caixa dos países na conta da calamidade, e o lembrete da segunda parte."""
    def charge(country: str, value: int) -> None:
        offices = ((gov.get("countries") or {}).get(country) or {}).get("offices") or {}
        for k in ("associacao", "estado"):  # o país sem governo em jogo não tem caixa a mexer
            if k in offices:
                take = min(value, max(0, int(offices[k]["cash"])))
                offices[k]["cash"] -= take
                value -= take
    for lid, b in (data.get("bounties") or {}).items():
        if not b.get("charged") and b.get("country"):
            charge(b["country"], b["now"] * b["among"])
            b["charged"] = True
        if not b["paid"] and end_abs >= b["due"] and not b.get("told"):
            b["told"] = True
            for k, v in b["shares"].items():
                charge(k, v * b["among"])
            due.append({"id": f"CALAMIDADE_{lid}", "day": b["due"], "status": "due", "reminder": True, "consequence_of": lid,
                        "description": f"o resto do pagamento da calamidade caiu: {_bi(b['rest'])} ao PC (engine coalition --pagar {lid} --turn T)"})
            tell(f"os países pagam a conta do portal S fechado a tempo: {_shares(c, {k: v * b['among'] for k, v in b['shares'].items()})}", b["due"],
                 b.get("country") or rules(c)["home"])


def _houses(c: Campaign) -> list[dict]:
    from .company import mine

    return list(mine(c).values())


def run_move(c: Campaign, rec: dict, turn: str) -> dict:
    from .apply_base import turn_rel

    if not rules(c):
        raise EngineError("COALITION", "este universo não tem rules/coalition.json")
    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se grava decisão em turno proposto ({turn})")
    if data.get("coalition_moves"):
        raise EngineError("COALITION", "uma decisão por turno diante da coalizão: aplique este e abra outro")
    rec = {k: v for k, v in rec.items() if v is not None}
    ops, lines = move_ops(c, rec, data.get("rolls") or [], data.get("state_changes") or [])
    data["coalition_moves"] = [rec]
    data.setdefault("state_changes", []).extend(ops)
    c.write_now(rel, data)
    return {"move": rec, "lines": lines}


def check(c: Campaign, turn: dict, rep: Report) -> None:
    """apply, antes das operações: refaz a decisão do PC e recusa a mão na coalizão."""
    if not rules(c):
        return
    want = []
    for rec in turn.get("coalition_moves") or []:
        try:
            want += move_ops(c, rec, turn.get("rolls") or [], turn.get("state_changes") or [])[0]
        except (EngineError, KeyError, TypeError, ValueError) as exc:
            rep.error("COALITION", f"{rec}: {getattr(exc, 'message', exc)}")

    def key(o):
        return str([o.get(k) for k in ("op", "file", "path", "value", "reason")])
    for o in turn.get("state_changes") or []:  # o portal S que fecha sem a conta (rules/coalition.json#bounty)
        loc = c.location(str(o.get("file")).rsplit("/", 1)[-1][:-5]) if str(o.get("file")).startswith("world/locations/") else None
        if loc and o.get("path") == "closed" and o.get("value") is True and loc.get("kind") == "portal" and not loc.get("instant") and not loc.get("floors") \
                and loc.get("rank_real") == rules(c)["bounty"]["rank"] and (loc.get("clock") or {}).get("status") != "complete" \
                and not any(r.get("move") == "pagar" for r in turn.get("coalition_moves") or []):
            rep.warn("BOUNTY_DUE", f"{loc['id']} fechou antes de romper: se o PC entrou, engine coalition {c.id} --pagar {loc['id']} [--entre N] "
                                   f"--turn {turn.get('turn')} (rules/coalition.json#bounty)")
    have = [o for o in turn.get("state_changes") or [] if str(o.get("reason") or "").startswith(REASON) or o.get("file") == FILE]
    if sorted(map(key, have)) != sorted(map(key, want)):
        rep.error("COALITION", f"{rules(c)['by_hand']}. {rules(c)['rule']}")
