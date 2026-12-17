"""O grupo empresarial (só o universo com rules/company.json#group; achado DEV-20261216-SL-79): quem é dono de quanto, para a
casa do PC e os rivais na mesma ficha (``capital`` da facção), as frentes fora da casa e a economia de cada país.

O negócio grava em ``group_moves`` o que foi pedido, e o apply refaz a conta sobre o estado anterior. O ciclo da empresa
(``company.plan``) chama ``cycle`` para o valor, o lucro e a jogada de cada rival.
"""

from __future__ import annotations

import copy

from .campaign import Campaign
from . import firm
from .errors import EngineError, Report

ECONOMY = "world/economy.json"
PUBLIC, PARTNERS = "publico", "socios"


def cfg(c: Campaign) -> dict:
    return c.universe.optional_rules("company").get("group") or {}


def _br(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def _pct(x) -> str:
    return f"{x:g}".replace(".", ",") + "%"


def groups(c: Campaign) -> dict:
    return {fid: f for fid, f in c.factions().items() if isinstance(f.get("capital"), dict)} if cfg(c) else {}


def house(c: Campaign) -> str:
    """A casa do PC: a facção que ele lidera com o bloco company."""
    from .company import mine

    found = list(mine(c))
    if not found:
        raise EngineError("GROUP", f"o PC não tem empresa gravada: {c.universe.optional_rules('company').get('record', 'sem rules/company.json')}")
    return found[0]


def mood_of(c: Campaign, country: str, day: int | None = None) -> str:
    """Como anda a economia do país: o último momento gravado, enquanto dura; depois, o padrão."""
    rule = cfg(c)["macro"]
    rec = ((c.load(ECONOMY, {}) or {}).get("countries") or {}).get(country) or {}
    today = c.today() if day is None else day
    return rec["mood"] if rec and today < int(rec["since"]) + int(rule["days"]) else rule["default"]


def levers(fac: dict, rule: dict) -> dict:
    """O que as frentes da casa mudam no resto dela (rules/company.json#group.fronts.kinds.*.lever)."""
    out: dict = {}
    for k in (fac.get("company") or {}).get("fronts") or {}:
        out.update(((rule.get("fronts") or {}).get("kinds") or {}).get(k, {}).get("lever") or {})
    return out


def stake_cost(value: int, old: float, new: float, premium: float) -> int:
    """O preço de ir de old% a new%: o prêmio é da fatia inteira, e comprar aos poucos não o contorna."""
    def full(p):
        return value * p / 100 * (1 + premium * p / 100)
    return round(full(new) - full(old))


def worth(rule: dict, ranks: dict) -> int:
    """Quanto vale a gente, por rank (rules/company.json#group.people.value)."""
    return sum(int(n) * int(rule["people"]["value"].get(r, 0)) for r, n in ranks.items())


def _card(c: Campaign, who: str | None) -> dict:
    """O bloco da carteira do caçador na ficha (rank, affiliation): o nome dele vem do universo."""
    ch = c.character(who or "") or {}
    block = c.universe.rules("company")["tasks"]["raide"]["rank_path"].partition(".")[0]
    return (ch.get(block) or {}) if ch.get("status") in (None, "alive") else {}


def people(c: Campaign, fac: dict, cap: dict | None = None, hunters: dict | None = None) -> dict:
    """Os caçadores de uma empresa por rank: o quadro dela (o rival; o da obra até ter um), ou a gente gravada da casa do PC."""
    if fac.get("leader") != c.meta.get("player_character"):
        roster = (cap or fac.get("capital") or {}).get("roster") or (cfg(c)["people"]["rosters"].get(fac.get("canon_ref")) or {}).get("roster")
        return dict(roster or {})  # o rival sem quadro fica no valor do porte
    out = {r: int(n) for r, n in (hunters if hunters is not None else (fac.get("company") or {}).get("hunters") or {}).items()}
    for who in fac.get("members") or []:
        if r := _card(c, who).get("rank"):
            out[r] = out.get(r, 0) + 1
    return out


def revalue(c: Campaign, rule: dict, fac: dict, cap: dict, hunters: dict | None = None) -> int:
    """A empresa vale a gente que tem: o valor anda com quem entrou e quem saiu desde a última conta; devolve a diferença."""
    ranks = people(c, fac, cap, hunters)
    now = worth(rule, ranks)
    if not now:
        return 0
    if "people" not in cap:  # a ficha anterior a esta conta, pelo porte: fica a gente e o que as frentes põem
        cap["people"] = cap["value"] - sum(int(f["capital"]) for f in ((fac.get("company") or {}).get("fronts") or {}).values())
    if fac.get("leader") != c.meta.get("player_character"):
        cap["roster"] = ranks
    moved = now - cap["people"]
    cap["value"], cap["people"] = max(1, cap["value"] + moved), now
    return moved


def _owners(c: Campaign, cap: dict) -> str:
    def name(k):
        return ((c.character(k) or {}).get("profile") or {}).get("name", k)
    return ", ".join(f"{name(k)} {_pct(v)}" for k, v in sorted(cap["owners"].items(), key=lambda x: -x[1]))


def _capital(c: Campaign, fid: str) -> dict:
    fac = c.faction(fid)
    if fac is None or not isinstance(fac.get("capital"), dict):
        raise EngineError("GROUP", f"{fid} sem a ficha de capital: engine group {c.id} --abrir {fid} --porte <grande|media|pequena> --pais <loc>")
    cap = copy.deepcopy(fac["capital"])
    revalue(c, cfg(c), fac, cap)  # o preço é o da gente de hoje, mesmo na ficha gravada antes desta conta
    return cap


class _Deal:
    """As operações de um negócio, com a mesma razão, para o apply refazer e comparar."""

    def __init__(self, c: Campaign, move: str, fid: str):
        self.c, self.pc, self.why = c, c.meta.get("player_character"), f"grupo:{move}:{fid}"
        self.ops, self.lines, self.asks = [], [], []

    def op(self, kind, file, path, value) -> None:
        self.ops.append({"by": "gm", "op": kind, "file": file, **({"path": path} if path else {}), "value": value, "reason": self.why})

    def money(self, n: int) -> None:
        have = int(((self.c.character(self.pc) or {}).get("money") or {}).get("copper", 0) or 0)
        if have + n < 0:
            raise EngineError("GROUP_FUNDS", f"custa {_br(-n)} e a bolsa tem {_br(have)}")
        self.op("inc", self.c.character_path(self.pc), "money.copper", n)

    def capital(self, fid: str, cap: dict) -> None:
        cap["owners"] = {k: round(v, 4) for k, v in cap["owners"].items() if v > 0}
        self.op("set", f"entities/factions/{fid}.json", "capital", cap)

    def trumps(self, recs: list[dict]) -> None:
        from .company import LEVERAGE

        known = {x.get("id") for x in (self.c.load(LEVERAGE, {}) or {}).get("leverage") or []}
        recs = [r for r in recs if r["id"] not in known]
        if recs and not self.c.exists(LEVERAGE):
            self.op("create", LEVERAGE, None, {"leverage": recs})
        elif recs:
            for r in recs:
                self.op("append", LEVERAGE, "leverage", r)


def new_capital(c: Campaign, fac: dict, size: str, country: str) -> dict:
    """A ficha de capital de quem ainda não tem, pelo porte e pela gente: a casa inteira do PC, ou os donos da tabela."""
    rule, pc = cfg(c), c.meta.get("player_character")
    cap = {"value": int(c.universe.rules("economy")["investments"]["porte"][size]["value_copper"]), "listed": False, "country": country}
    if fac.get("leader") == pc:  # nasce inteira dele, e o que já pôs nas frentes conta
        now = worth(rule, people(c, fac))
        cap["owners"], cap["people"] = {pc: 100}, now
        cap["value"] = max(1, now) + sum(int(f["capital"]) for f in ((fac.get("company") or {}).get("fronts") or {}).values())
        return cap
    cap["owners"], cap["listed"] = {}, PUBLIC in rule["open_owners"][size]
    for k, v in rule["open_owners"][size].items():
        who = (fac.get("leader") or PARTNERS) if k == "leader" else k
        cap["owners"][who] = cap["owners"].get(who, 0) + v
    revalue(c, rule, fac, cap)
    return cap


def enroll(b) -> None:
    """Quem joga o ciclo: a casa e as da obra no país dela, com ficha de capital; a que a mesa ainda não gravou nasce aqui."""
    c, rule, home = b.c, b.rule["group"], b.comp["country"]
    if b.fid not in b.capital:
        b.capital[b.fid] = new_capital(c, b.fac, "pequena", home)
    byref = {f.get("canon_ref"): f for f in c.factions().values()}
    for ref, r in rule["people"]["rosters"].items():
        fac = byref.get(ref)
        if r["country"] != home or (fac and fac.get("capital")):
            continue
        if not fac:
            name = (c.universe.canon_get(ref) or {}).get("name", ref).split(" (")[0]
            fac = {"id": "fac_" + ref.split("_", 2)[-1], "canon_ref": ref, "name": name, "members": [], "leader": None, "clocks": [], "resources": [],
                   **{k: v for k, v in rule["people"]["newborn"].items()}, "sovereignty": {"kind": "subordinada", "of": home}}
            b.newborn[fac["id"]] = fac
        b.capital[fac["id"]] = new_capital(c, fac, r["size"], home)


def _abrir(d: _Deal, fid: str, size: str | None = None, country: str | None = None, **_) -> None:
    c, rule, fac = d.c, cfg(d.c), d.c.faction(fid)
    if fac is None or fac.get("capital"):
        raise EngineError("GROUP", f"{fid}: " + ("já tem a ficha de capital" if fac else "facção inexistente"))
    own = fac.get("leader") == d.pc
    canon = rule["people"]["rosters"].get(fac.get("canon_ref")) or {}
    size = size or canon.get("size") or ("pequena" if own else None)
    country = country or canon.get("country")
    country = country or (fac.get("company") or {}).get("country")
    if size not in rule["open_owners"] or not c.location(country or ""):
        raise EngineError("GROUP", f"{fid}: porte {'|'.join(rule['open_owners'])} e --pais <loc> existente ({rule['record']})")
    cap = new_capital(c, fac, size, country)
    d.capital(fid, cap)
    d.lines.append(f"🏛️ {fac.get('name', fid)}: vale {_br(cap['value'])}; donos: {_owners(c, cap)}")


def _comprar(d: _Deal, fid: str, pct: float = 0, seller: str | None = None, **_) -> None:
    c, rule, cap = d.c, cfg(d.c), _capital(d.c, fid)
    seller = seller or (PUBLIC if cap["listed"] else PARTNERS)
    have, old = cap["owners"].get(seller, 0), cap["owners"].get(d.pc, 0)
    if pct <= 0 or pct > have or seller == d.pc:
        raise EngineError("GROUP", f"{fid}: {seller} tem {_pct(have)}; donos: {_owners(c, cap)} (--de <dono>)")
    premium = float(rule["premium"]) * float(levers(c.faction(house(c)), rule).get("premium", 1))
    cost, name, won = stake_cost(cap["value"], old, old + pct, premium), c.faction(fid).get("name", fid), []
    d.money(-cost)
    cap["owners"][seller], cap["owners"][d.pc] = have - pct, old + pct
    d.capital(fid, cap)
    d.lines.append(f"🏛️ {name}: +{_pct(pct)} por {_br(cost)} (agora {_pct(old + pct)})")
    if seller not in (PUBLIC, PARTNERS):
        d.asks.append(seller)
    for s in rule["steps"]:
        if old < s["pct"] <= old + pct:
            d.lines.append(f"   {_pct(s['pct'])}, {s['name']}: {s['gives']}")
            if s.get("trump"):
                won.append({"id": f"trunfo_{s['id']}_{fid}", "scale": s["trump"], "country": cap["country"], "source": f"{name} ({s['name']})",
                            "gives": f"{name}: {s['favor']}", "since": c.today(), "status": "open"})
    d.trumps(won)


def _vender(d: _Deal, fid: str, pct: float = 0, buyer: str | None = None, **_) -> None:
    c, cap = d.c, _capital(d.c, fid)
    have, buyer = cap["owners"].get(d.pc, 0), buyer or PUBLIC
    if pct <= 0 or pct > have or buyer == d.pc or (not cap["listed"] if buyer == PUBLIC else not c.character(buyer)):
        raise EngineError("GROUP", f"{fid}: o PC tem {_pct(have)}; capital fechado só se vende a quem tem ficha (--para npc_x)")
    got = round(cap["value"] * pct / 100)
    d.money(got)
    cap["owners"][d.pc], cap["owners"][buyer] = have - pct, cap["owners"].get(buyer, 0) + pct
    d.capital(fid, cap)
    d.lines.append(f"🏛️ vendeu {_pct(pct)} por {_br(got)} (fica com {_pct(have - pct)})")
    if buyer != PUBLIC:
        d.asks.append(buyer)


def _ipo(d: _Deal, fid: str, pct: float = 0, **_) -> None:
    c, rule, cap = d.c, cfg(d.c)["ipo"], _capital(d.c, fid)
    if cap["listed"] or not 0 < pct <= rule["max_pct"] or cap["value"] < rule["min_value"] or cap["owners"].get(d.pc, 0) <= pct:
        raise EngineError("GROUP", f"o IPO é da casa fechada que vale {_br(rule['min_value'])} ou mais (vale {_br(cap['value'])}), até "
                                   f"{_pct(rule['max_pct'])}, uma vez")
    got = round(cap["value"] * pct / 100)
    d.money(got)
    cap["owners"][d.pc] -= pct
    cap["owners"][PUBLIC] = pct
    cap.update(listed=True, ipo_day=c.today())
    d.capital(fid, cap)
    d.lines.append(f"🔔 {c.faction(fid).get('name', fid)} na bolsa: {_pct(pct)} por {_br(got)}; o PC fica com {_pct(cap['owners'][d.pc])}")


def _investidor(d: _Deal, fid: str, pct: float = 0, investor: str | None = None, demand: str | None = None, **_) -> None:
    c, rule, cap = d.c, cfg(d.c)["investor"], _capital(d.c, fid)
    left = cap["owners"].get(d.pc, 0) - pct
    if not c.character(investor or "") or investor == d.pc or pct <= 0 or left < rule["keep_pct"] or len((demand or "").split()) < 4:
        raise EngineError("GROUP", f"--investidor npc_x --pct N --exige \"<o que ele quer em troca>\", e o PC fica com ao menos "
                                   f"{_pct(rule['keep_pct'])} ({rule['rule']})")
    got = round(cap["value"] * pct / 100)
    d.money(got)
    cap["owners"][d.pc], cap["owners"][investor] = left, cap["owners"].get(investor, 0) + pct
    cap.setdefault("demands", []).append({"npc": investor, "wants": demand, "since": c.today(), "status": "open"})
    d.capital(fid, cap)
    d.asks.append(investor)
    d.lines.append(f"🤝 {investor} põe {_br(got)} por {_pct(pct)} e exige: {demand}")


def _frente(d: _Deal, fid: str, kind: str | None = None, amount: int = 0, country: str | None = None, **_) -> None:
    c, rule, fac = d.c, cfg(d.c)["fronts"], d.c.faction(fid)
    fronts = copy.deepcopy(fac["company"].get("fronts") or {})
    if kind not in rule["kinds"] or amount < (1 if kind in fronts else rule["min_capital"]):
        raise EngineError("GROUP", f"frente: {'|'.join(rule['kinds'])}, com ao menos {_br(rule['min_capital'])} para abrir (--capital)")
    where = country or (fronts.get(kind) or {}).get("country") or fac["company"]["country"]
    if not c.location(where):
        raise EngineError("GROUP", f"--pais {where} não existe no mundo")
    d.money(-amount)
    fronts[kind] = {"capital": int((fronts.get(kind) or {}).get("capital", 0)) + amount, "country": where}
    d.op("set", f"entities/factions/{fid}.json", "company.fronts", fronts)
    if fac.get("capital"):
        cap = _capital(c, fid)
        cap["value"] += amount
        d.capital(fid, cap)
    d.lines.append(f"🏗️ {kind} em {c.location(where).get('name', where)}: capital {_br(fronts[kind]['capital'])}. {rule['kinds'][kind]['what']}. "
                   f"Dê um responsável: a tarefa {rule['form']}")


def _economia(d: _Deal, fid: str, mood: str | None = None, cause: str | None = None, **_) -> None:
    c, rule = d.c, cfg(d.c)["macro"]
    known = {f.get("id") for f in (c.load("world/facts.json", {}) or {}).get("facts") or []}
    known |= {e.get("id") for rel in c.listdir("events") for e in c.load(rel).get("events") or []}
    if not c.location(fid) or mood not in rule["moods"] or cause not in known:
        raise EngineError("GROUP", f"--economia <loc do país> --momento {'|'.join(rule['moods'])} --causa <E#### ou F#### gravado> ({rule['rule']})")
    rec = {"mood": mood, "since": c.today(), "cause": cause}
    if c.exists(ECONOMY):
        d.op("set", ECONOMY, f"countries.{fid}", rec)
    else:
        d.op("create", ECONOMY, None, {"countries": {fid: rec}})
    d.lines.append(f"🌐 {c.location(fid).get('name', fid)}: {mood} por {rule['days']} dias ({cause})")


def _passe(d: _Deal, fid: str, hunter: str | None = None, amount: int = 0, **_) -> None:
    """O caçador que troca de casa: da empresa dele pelo passe (o que a pessoa vale) mais as luvas; o autônomo, só as luvas."""
    c, rule, fac = d.c, cfg(d.c), d.c.faction(fid)
    rank, name = _card(c, hunter).get("rank"), ((c.character(hunter or "") or {}).get("profile") or {}).get("name", hunter)
    home = next((k for k, f in c.factions().items() if hunter in (f.get("members") or []) and f.get("kind") in rule["kinds"]), None) \
        or _card(c, hunter).get("affiliation")
    if not rank or hunter == d.pc or amount < 0 or home == fid:
        raise EngineError("GROUP", f"--passe npc_x: caçador vivo com ficha e rank, de fora da casa (--luvas <won>; {rule['transfers']['rule']})")
    src = c.faction(home) if home else None
    if src and src.get("leader") == hunter:
        raise EngineError("GROUP", f"{name} é o mestre da {src.get('name', home)}: o caminho é a sociedade (--comprar {home}) ou ele sair por vontade própria")
    price = int(rule["people"]["value"][rank]) if src and src.get("kind") in rule["kinds"] else 0
    d.money(-price - amount)
    if src and hunter in (src.get("members") or []):
        d.op("set", f"entities/factions/{home}.json", "members", [x for x in src["members"] if x != hunter])
    if src and src.get("capital"):
        cap = _capital(c, home)
        if cap.get("roster", {}).get(rank, 0) > 0:
            cap["roster"][rank] -= 1
            cap["value"], cap["people"] = max(1, cap["value"] - price), cap["people"] - price
        d.capital(home, cap)
    if hunter not in (fac.get("members") or []):
        d.op("append", f"entities/factions/{fid}.json", "members", hunter)
    d.op("set", c.character_path(hunter), c.universe.rules("economy")["sale_tax"]["seller"]["path"], fid)
    if amount and "money" in (c.character(hunter) or {}):
        d.op("inc", c.character_path(hunter), "money.copper", amount)
    d.asks.append(hunter)
    d.lines.append(f"🔁 {name} ({rank}) na {fac.get('name', fid)}: " + (f"passe {_br(price)} à {src.get('name', home)}, " if price else "sem passe, ")
                   + f"luvas {_br(amount)}. O valor da casa anda no próximo ciclo")


MOVES = {"passe": _passe, "abrir": _abrir, "comprar": _comprar, "vender": _vender, "ipo": _ipo, "investidor": _investidor, "frente": _frente, "economia": _economia}


def deal(c: Campaign, move: str, args: dict) -> _Deal:
    d = _Deal(c, move, args["fid"])
    MOVES[move](d, **args)
    return d


def run(c: Campaign, move: str, args: dict, tid: str) -> dict:
    """``engine group … --turn``: calcula, anexa o registro e as operações ao turno proposto."""
    from .apply_base import turn_rel

    rel = turn_rel(c, tid)
    turn = c.load_copy(rel)
    if turn.get("status") != "proposed" or not cfg(c):
        raise EngineError("GROUP", f"{tid} não é turno proposto, ou este universo não tem rules/company.json#group")
    args = {k: v for k, v in args.items() if v is not None}
    d = deal(c, move, args)
    turn.setdefault("group_moves", []).append({"move": move, **args})
    turn.setdefault("state_changes", []).extend(d.ops)
    c.write_now(rel, turn)
    if d.asks:
        d.lines.append(f"   pede a decisão de {', '.join(d.asks)} neste turno (npc_decisions), pelo que essa pessoa quer e sabe")
    return {"lines": d.lines}


def check(c: Campaign, turn: dict, rep: Report) -> None:
    """apply, antes das operações: refaz cada negócio, recusa capital mexido à mão e o dono que vendeu sem decidir."""
    if not cfg(c):
        return
    want, seen, deciders = [], set(), {x.get("npc") for x in turn.get("npc_decisions") or [] if isinstance(x, dict)}
    for rec in turn.get("group_moves") or []:
        args = {k: v for k, v in rec.items() if k != "move"}
        if args.get("fid") in seen or turn.get("company_cycles"):
            rep.error("GROUP_MOVE", f"{args.get('fid')}: um negócio por empresa no turno, e nunca no turno que fecha o ciclo: aplique um e abra outro")
        seen.add(args.get("fid"))
        try:
            d = deal(c, rec.get("move"), args)
        except (EngineError, KeyError, TypeError) as exc:
            rep.error("GROUP_MOVE", f"{rec}: {getattr(exc, 'message', exc)}")
            continue
        want += d.ops
        for who in set(d.asks) - deciders:
            rep.error("GROUP_DECISION", f"{who} vende, compra ou investe por decisão própria: grave a npc_decision (o que quer, o que sabe) neste turno")

    def key(o):
        return str([o.get(k) for k in ("op", "file", "path", "value", "reason")])
    ops = turn.get("state_changes") or []
    if sorted(key(o) for o in ops if str(o.get("reason") or "").startswith("grupo:")) != sorted(map(key, want)):
        rep.error("GROUP_MOVE", "operação com reason grupo:… só sai do engine group, sem mudança à mão")
    for o in ops:
        path, file = str(o.get("path") or ""), str(o.get("file") or "")
        hand = file == ECONOMY or (file.startswith("entities/factions/") and (path.split(".")[0] == "capital" or path.startswith("company.fronts")))
        demand = path.startswith("capital.demands[") and path.endswith(".status")  # cumprir ou romper a exigência é da mesa
        if hand and not demand and not str(o.get("reason") or "").startswith(("grupo:", "empresa:", "marco:", "retcon:")):
            rep.error("GROUP_HAND", f"{file} {path}: dono, valor, frente e economia só mudam pelo engine group (rules/company.json#group)")


def problems(c: Campaign, fac: dict) -> list[str]:
    cap = fac.get("capital")
    if not cfg(c) or cap is None:
        return []
    owners = cap.get("owners") if isinstance(cap, dict) else None
    if not isinstance(owners, dict) or abs(sum(owners.values()) - 100) > 0.01 or not isinstance(cap.get("value"), int) or cap["value"] <= 0 \
            or not c.location(cap.get("country") or ""):
        return [f"capital pede value, country e owners que somem 100: {cfg(c)['record']}"]
    return []


def front_work(b, s: dict, degree: str, day: int) -> str:
    """A tarefa 'frente' do ciclo: o lucro sobre o capital, com a economia do país dela."""
    rule, kind = b.rule["group"], s["task"]["id"]
    front = b.comp["fronts"][kind]
    mood = mood_of(b.c, front["country"], day)
    pct = rule["fronts"]["by_degree"][degree] + rule["macro"]["moods"][mood]["front_pct"]
    pct = max(0, pct) if b.levers.get("floor") else pct
    gain = round(front["capital"] * pct / 100)
    gain = max(gain, -b.cash)
    b.cash += gain
    b.front_gain += gain
    return f"frente {kind}: {'+' if gain >= 0 else '−'}{_br(abs(gain))} ({pct:+d}% do capital; economia: {mood})"


def _rival(b, fid: str, rng, day: int, called: bool) -> tuple[int, str, bool]:
    """A jogada do rival no ciclo, pelo dado, e a vida dele depois dela: (o que muda no valor, a frase, se procurou o PC)."""
    pct, note, called, move = _rival_move(b, fid, rng, day, called)
    return pct, note + firm.rival(b, fid, move, rng, day), called


def _rival_move(b, fid: str, rng, day: int, called: bool) -> tuple[int, str, bool, str]:
    table, c = b.rule["group"]["rivals"]["table"], b.c
    face = rng(6)
    move = next(x for x in table if face in x["faces"])
    if move["id"] == "compra":
        target = next((k for k, v in sorted(b.capital.items()) if k not in (fid, b.fid) and v["owners"].get(PUBLIC, 0) >= move["pct"]), None)
        if not target:
            return 0, "", called, move["id"]
        own = b.capital[target]["owners"]
        own[PUBLIC], own[fid] = own[PUBLIC] - move["pct"], own.get(fid, 0) + move["pct"]
        return move["value_pct"], f"; comprou {_pct(move['pct'])} de {who(b, target)}", called, move["id"]
    if move["id"] == "procura":
        if called:
            return 0, "", called, move["id"]
        b.due.append((day, f"{who(b, fid)}: {move['says']}"))
        return 0, "; quer conversar com o PC", True, move["id"]
    return move["value_pct"], f"; {move['says']}", called, move["id"]


def who(b, fid: str) -> str:
    return (b.c.faction(fid) or b.newborn.get(fid) or {}).get("name", fid)


def _swap(b, day: int) -> None:
    """A transferência do país entre rivais, pelo dado: um caçador sai de um quadro e entra no outro; nunca da casa do PC."""
    rule, rng = b.rule["group"]["transfers"]["rivals"], b.seed(day, "transferencia")
    if rng(int(rule["one_in"])) != 1:
        return
    rank = rule["ranks"][rng(len(rule["ranks"])) - 1]
    have = [k for k, v in sorted(b.capital.items()) if k != b.fid and (v.get("roster") or {}).get(rank, 0) > 1]
    if not have:
        return
    src = have[rng(len(have)) - 1]
    to = [k for k, v in sorted(b.capital.items()) if k not in (b.fid, src) and v.get("roster") and v["country"] == b.capital[src]["country"]]
    if not to:
        return
    dst = to[rng(len(to)) - 1]
    b.capital[src]["roster"][rank] -= 1
    b.capital[dst]["roster"][rank] = b.capital[dst]["roster"].get(rank, 0) + 1
    b.lines.append(f"   🔁 um {rank} trocou a {who(b, src)} pela {who(b, dst)}")


def cycle(b, day: int) -> None:
    """O fim do ciclo: o valor de cada empresa, o que o PC recebe como dono e a jogada de cada rival."""
    c, rule, pc, called = b.c, b.rule.get("group") or {}, b.c.meta.get("player_character"), False
    for fid, cap in sorted(b.capital.items()):
        moved = revalue(c, rule, c.faction(fid) or b.newborn[fid], cap, b.hunters if fid == b.fid else None)
        if moved and fid == b.fid:
            b.lines.append(f"   👥 {who(b, fid)}: {'+' if moved > 0 else '−'}{_br(abs(moved))} pela gente que tem")
    _swap(b, day)
    for fid in sorted(b.capital):
        cap, rng, name = b.capital[fid], b.seed(day, "grupo", fid), who(b, fid)
        mine, note = cap["owners"].get(pc, 0), ""
        pct = rule["macro"]["moods"][mood_of(c, cap["country"], day)]["value_pct"] + rule["drift"][rng(len(rule["drift"])) - 1]
        if "ipo_day" in cap:  # o primeiro ciclo na bolsa tem a tabela dele
            face, table = rng(20), c.universe.rules("economy")["investments"]["ipo"]["first_week_table"]
            pct = next(x["change_pct"] for x in table if x["range"][0] <= face <= x["range"][1])
            del cap["ipo_day"]
            note = " na estreia"
        if fid == b.fid:
            cap["value"] += int(rule["fronts"]["value_mult"]) * b.front_gain
        elif mine < rule["control_pct"]:  # a controlada segue o PC; o rival com dono próprio joga
            extra, note, called = _rival(b, fid, rng, day, called)
            pct += extra
        cap["value"] = max(1, round(cap["value"] * (1 + pct / 100)))
        b.moved[fid] = f"{pct:+d}%{note}"
        line = f"   📈 {name}: {pct:+d}%{note} (vale {_br(cap['value'])})"
        if fid != b.fid and mine >= rule["steps"][0]["pct"]:
            gain = round(cap["value"] * mine / 100 * rule["dividend_pct"]["control" if mine >= rule["control_pct"] else "holder"] / 100)
            b.purse += gain
            line += f"; o PC recebe {_br(gain)} pelos {_pct(mine)}"
            if mine >= rule["control_pct"]:
                b.reopen.append(f"trunfo_controle_{fid}")
        if fid != b.fid and mine < rule["steps"][0]["pct"]:
            line = ""  # o rival em que o PC não tem parte vai só no placar
        b.lines += [line] if line else []
        b.lines += [f"   🤝 {x['npc']} ainda espera: {x['wants']}" for x in cap.get("demands") or []
                    if x.get("status") == "open" and day - int(x["since"]) >= int(rule["investor"]["patience_days"])]
    b.front_gain = 0


def news(c: Campaign, since: int) -> list[str]:
    """Os acontecimentos grandes desde o último ciclo podem mudar a economia de um país, e quem diz é o Mestre."""
    rule = cfg(c)["macro"]
    used = {x.get("cause") for x in ((c.load(ECONOMY, {}) or {}).get("countries") or {}).values()}
    big = [e for rel in c.listdir("events") for e in c.load(rel).get("events") or []
           if int(e.get("day") or 0) >= since and int(e.get("importance") or 0) >= rule["importance"] and e.get("id") not in used]
    return [f"   🌐 mexeu na economia de algum país? {e['id']}: {str(e.get('summary'))[:90]} (engine group {c.id} --economia)" for e in big[-2:]]


def text(c: Campaign) -> str:
    rule, pc, out = cfg(c), c.meta.get("player_character"), []
    if not rule:
        return "este universo não tem rules/company.json#group"
    for fid, f in groups(c).items():
        cap = _capital(c, fid)
        mine = cap["owners"].get(pc, 0)
        step = next((s for s in rule["steps"] if s["pct"] > mine), None)
        out.append(f"🏛️ {f.get('name', fid)} ({fid}) · vale {_br(cap['value'])} · {'na bolsa' if cap['listed'] else 'capital fechado'} · "
                   f"{c.location(cap['country']).get('name')}, economia: {mood_of(c, cap['country'])} · donos: {_owners(c, cap)}")
        if said := firm.text(c, f):
            out.append(f"   {said}")
        if step and f.get("leader") != pc:
            out.append(f"   {_pct(step['pct'])} ({step['name']}: {step['gives']}) custa {_br(stake_cost(cap['value'], mine, step['pct'], rule['premium']))}")
    total: dict = {}  # as da obra pelo quadro, com a ficha de capital ou sem ela
    byref = {f.get("canon_ref"): f for f in c.factions().values()}
    for ref, r in rule["people"]["rosters"].items():
        fac = byref.get(ref) or {}
        value = _capital(c, fac["id"])["value"] if fac.get("capital") else worth(rule, r["roster"])
        total.setdefault(r["country"], []).append((value, fac.get("name") or (c.universe.canon_get(ref) or {}).get("name", ref)))
    for loc, rows in total.items():
        out.append(f"   {(c.location(loc) or {}).get('name', loc)}, as {len(rows)} grandes juntas: {_br(sum(v for v, _ in rows))} ("
                   + " · ".join(f"{n} {_br(v)}" for v, n in sorted(rows, key=lambda x: -x[0])) + ")")
    closed = [fid for fid, f in c.factions().items() if not f.get("capital") and f.get("kind") in rule["kinds"]]
    if closed:
        out.append(f"   sem ficha de capital: {', '.join(closed)} (--abrir <fac> --porte grande|media|pequena --pais <loc>)")
    out.append("   frentes: " + " · ".join(f"{k} ({v['what']})" for k, v in rule["fronts"]["kinds"].items()))
    return "\n".join(out)
