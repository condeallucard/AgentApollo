"""Operações do recurso de energia que só um universo liga (Demiurgus T-047, T-048, T-054, T-066).

Cada uma lê a regra do universo e recusa quando ele não a tem: o MT não tem nenhuma delas (inerte).
- estoque (rules/magic.json#stock): energia guardada fora da reserva; encher é lento (fração da reserva por dia, e o
  depósito sai da reserva), sacar é instantâneo, o teto sai do rank da disciplina do selo; nenhum ponto nasce;
- transferência (rules/magic.json#transfer): doar até a fração da reserva por cena; o encaixe diz quanto chega; absorver
  de um inimigo só com a via declarada na ficha (traço com mechanics.absorb_energy);
- roda das naturezas (rules/magic.json#nature_wheel): a vantajosa anula a fraca de rank igual ou menor; rank maior
  atravessa a desvantagem; mesma natureza, decide a energia posta;
- preço no corpo (rules/combat.json#body_price): cada degrau do poder tem o seu preço (texto e, se o universo der, PV);
  o rank da disciplina faz pagar o preço de um degrau mais baixo (``discount_by_rank`` em degraus), com piso no
  primeiro; o último degrau nunca desconta.
Com ``turn``, a operação vai ao turno proposto (``resources`` e ``state_changes``, by rules), como o cast.
"""

from __future__ import annotations

import math

from .campaign import Campaign
from .errors import EngineError


def _rule(c: Campaign, file: str, key: str) -> dict:
    rule = c.universe.rules(file).get(key)
    if not rule:
        raise EngineError("RESOURCE_RULE_ABSENT", f"este universo não tem rules/{file}.json#{key}: a operação não existe aqui")
    return rule


def _sheet(c: Campaign, who: str) -> tuple[dict, dict]:
    ch = c.character(who)
    if ch is None:
        raise EngineError("REF", f"personagem inexistente: {who}")
    pool = (ch.get("stats") or {}).get("mana") or {}
    if not isinstance(pool.get("max"), int):
        raise EngineError("SCHEMA", f"{who} sem stats.mana.max: a reserva sai da ficha")
    return ch, pool


def _attach(c: Campaign, turn: str | None, rec: dict, ops: list[dict]) -> dict:
    if not turn:
        return rec
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa operação de recurso a turno proposto ({turn})")
    recs = data.setdefault("resources", [])
    rec = {**rec, "id": f"r{len(recs) + 1}"}
    recs.append(rec)
    data.setdefault("state_changes", []).extend({"by": "rules", **op, "reason": f"resource:{rec['id']}"} for op in ops)
    c.write_now(rel, data)
    return rec


def _turn_records(c: Campaign, turn: str | None, kind: str, who: str) -> list[dict]:
    if not turn:
        return []
    from .apply import turn_rel

    return [r for r in c.load(turn_rel(c, turn)).get("resources") or [] if r.get("kind") == kind and r.get("who") == who]


# ---------------------------------------------------------------- estoque (T-047)
def stock(c: Campaign, who: str, action: str, amount: int, *, turn: str | None = None) -> dict:
    rule = _rule(c, "magic", "stock")
    u, label = c.universe, c.universe.resource["label"]
    ch, pool = _sheet(c, who)
    if amount < 1:
        raise EngineError("BAD_ARGS", "a quantia é um inteiro ≥ 1")
    st = pool.get("stock") or {}
    rank = ((ch.get("abilities") or {}).get("disciplines") or {}).get(rule["discipline"])
    factor = rule["cap_by_rank"].get(rank) if rank else None
    if factor is None:
        raise EngineError("STOCK_NO_SEAL", f"{who} não tem {rule['discipline']} no rank que guarda {label} "
                                           f"({', '.join(rule['cap_by_rank'])}; rules/magic.json#stock.cap_by_rank)")
    cap = math.floor(int(pool["max"]) * float(factor))
    have, path = int(st.get("current", 0)), c.character_path(who)
    today = c.today()
    if action == "depositar":
        daily = math.floor(int(pool["max"]) * float(rule["daily_fraction"]))
        done = int(st.get("deposited", 0)) if st.get("day") == today else 0
        if done + amount > daily:
            raise EngineError("STOCK_DAILY", f"{who} depositou {done} hoje; o dia aceita {daily} ({rule['daily_fraction']:g} da "
                                             f"reserva; rules/magic.json#stock.daily_fraction): encher é lento e é cena")
        if have + amount > cap:
            raise EngineError("STOCK_CAP", f"o estoque de {who} cabe {cap} ({label} máx {pool['max']} × {factor:g} pelo rank "
                                           f"{rank} em {rule['discipline']}) e tem {have}")
        if amount > int(pool.get("current", 0)):
            raise EngineError("MANA_INSUFFICIENT", f"depósito {amount} > {label} atual {pool.get('current', 0)}: o estoque se paga adiantado")
        ops = [{"op": "inc", "file": path, "path": "stats.mana.current", "value": -amount},
               {"op": "set", "file": path, "path": "stats.mana.stock", "value": {**st, "current": have + amount, "max": cap,
                                                                                 "day": today, "deposited": done + amount}}]
        line = (f"🫙 {who} deposita {amount} {label} no estoque ({have}→{have + amount} de {cap}); hoje não recupera pelo "
                f"descanso (rules/magic.json#stock)")
    elif action == "sacar":
        room = int(pool["max"]) - int(pool.get("current", 0))
        if amount > have:
            raise EngineError("STOCK_EMPTY", f"o estoque de {who} tem {have}")
        got = min(amount, room)  # nenhum ponto nasce acima do máximo
        ops = [{"op": "inc", "file": path, "path": "stats.mana.current", "value": got},
               {"op": "set", "file": path, "path": "stats.mana.stock", "value": {**st, "current": have - got, "max": cap}}]
        line = f"🫙 {who} saca {got} {label} do estoque ({have}→{have - got})" + (f"; a reserva enche e para ({amount - got} ficam)"
                                                                                    if got < amount else "")
    else:
        raise EngineError("BAD_ARGS", "estoque: depositar | sacar")
    rec = _attach(c, turn, {"kind": "stock", "who": who, "action": action, "amount": amount}, ops)
    return {"line": line, "record": rec, "ops": ops}


# ---------------------------------------------------------------- transferência (T-048)
def transfer(c: Campaign, giver: str, receiver: str, amount: int, *, fit: str, absorb: bool = False,
             turn: str | None = None) -> dict:
    rule = _rule(c, "magic", "transfer")
    u, label = c.universe, c.universe.resource["label"]
    gch, gpool = _sheet(c, giver)
    rch, rpool = _sheet(c, receiver)
    if fit not in rule["fit"]:
        raise EngineError("BAD_ARGS", f"encaixe: {', '.join(rule['fit'])} (rules/magic.json#transfer.fit)")
    if absorb:  # quem toma do outro precisa da via na ficha (traço com mechanics.absorb_energy)
        from . import rules as R
        if not any(R.trait_mechanics(u, t).get("absorb_energy") for t in (rch.get("abilities") or {}).get("traits") or []
                   if isinstance(t, dict)):
            raise EngineError("ABSORB_NO_PATH", f"{receiver} não tem via de absorção na ficha (traço com mechanics.absorb_energy; "
                                                f"rules/magic.json#transfer.absorb): absorver não é regra geral")
    else:
        cap = math.floor(int(gpool["max"]) * float(rule["max_fraction_per_scene"]))
        done = sum(int(r["amount"]) for r in _turn_records(c, turn, "transfer", giver))
        if done + amount > cap:
            raise EngineError("TRANSFER_CAP", f"{giver} doa até {cap} por cena ({rule['max_fraction_per_scene']:g} da reserva; já "
                                              f"doou {done}; rules/magic.json#transfer)")
    if amount > int(gpool.get("current", 0)):
        raise EngineError("MANA_INSUFFICIENT", f"{amount} > {label} atual de {giver} ({gpool.get('current', 0)})")
    arrives = math.floor(amount * float(rule["fit"][fit]))
    got = min(arrives, int(rpool["max"]) - int(rpool.get("current", 0)))
    ops = [{"op": "inc", "file": c.character_path(giver), "path": "stats.mana.current", "value": -amount}]
    if got:
        ops.append({"op": "inc", "file": c.character_path(receiver), "path": "stats.mana.current", "value": got})
    line = (f"🔁 {giver} → {receiver}: {amount} {label}, encaixe {fit} ×{rule['fit'][fit]:g} → chegam {got}"
            + (" (a reserva enche e para)" if got < arrives else ""))
    warns = [rule["misfit_note"]] if rule.get("misfit_note") and float(rule["fit"][fit]) < 1 else []
    rec = _attach(c, turn, {"kind": "transfer", "who": giver, "to": receiver, "amount": amount, "fit": fit, "absorb": absorb}, ops)
    return {"line": line, "record": rec, "ops": ops, "warnings": warns}


# ---------------------------------------------------------------- roda das naturezas (T-054)
def clash(c: Campaign, a: str, b: str, *, energy_a: int | None = None, energy_b: int | None = None) -> dict:
    """``a`` e ``b`` são natureza:rank (``katon:B``). Só calcula: quem vence o choque, sem dado."""
    rule = _rule(c, "magic", "nature_wheel")
    u = c.universe
    (na, ra), (nb, rb) = [tuple(x.split(":", 1)) if ":" in x else (x, "") for x in (a, b)]
    for n in (na, nb):
        if n not in rule["beats"]:
            raise EngineError("BAD_ARGS", f"natureza: {', '.join(rule['beats'])} (rules/magic.json#nature_wheel)")
    ia, ib = u.rank_index(ra or None), u.rank_index(rb or None)
    if na == nb:
        same = rule["same_nature"]
        if energy_a is None or energy_b is None:
            raise EngineError("BAD_ARGS", "mesma natureza: decide a energia posta (--energia-a e --energia-b)")
        if energy_a == energy_b:
            verdict = same["equal"]
        else:
            win = a if energy_a > energy_b else b
            verdict = f"{win}: {same['more']}"
    elif rule["beats"][na] == nb:
        verdict = f"{a}: {rule['advantage']}" if ia >= ib else f"{b}: {rule['higher_rank']}"
    elif rule["beats"][nb] == na:
        verdict = f"{b}: {rule['advantage']}" if ib >= ia else f"{a}: {rule['higher_rank']}"
    else:
        verdict = rule["neutral"]
    return {"line": f"☯️ {a} × {b} → {verdict} (rules/magic.json#nature_wheel)", "verdict": verdict}


# ---------------------------------------------------------------- preço no corpo (T-066)
def body_price(c: Campaign, who: str, power: str, stage: int, *, turn: str | None = None) -> dict:
    rule = _rule(c, "combat", "body_price")
    spec = (rule.get("powers") or {}).get(power)
    if not spec:
        raise EngineError("BAD_ARGS", f"poder pago com o corpo: {', '.join(rule.get('powers') or {})} (rules/combat.json#body_price)")
    ch = c.character(who)
    if ch is None:
        raise EngineError("REF", f"personagem inexistente: {who}")
    stages = spec["stages"]
    if not 1 <= stage <= len(stages):
        raise EngineError("BAD_ARGS", f"{power}: degrau de 1 a {len(stages)}")
    from . import rules as R

    art = R.art_key(c.universe, spec["discipline"])  # no Naruto o taijutsu é a arte do corpo (abilities.sword; rules/ranks.json#art_names)
    rank = ((ch.get("abilities") or {}).get("sword") or {}).get("rank") if art == "espada" else ((ch.get("abilities") or {}).get("disciplines") or {}).get(art)
    discount = int((spec.get("discount_by_rank") or {}).get(rank, 0)) if rank else 0
    last = stage == len(stages)
    paid_at = stage if last else max(1, stage - discount)  # piso: o primeiro; o último nunca desconta
    st, price = stages[stage - 1], stages[paid_at - 1]
    ops = [{"op": "inc", "file": c.character_path(who), "path": "stats.hp.current", "value": -int(price["hp"])}] if price.get("hp") else []
    line = (f"🩸 {who}: {power} degrau {stage} ({st.get('name', stage)}) paga o preço do degrau {paid_at}: "
            f"{price.get('price') or str(price.get('hp')) + ' PV'}" +
            (f" (domínio {rank}: −{discount} degrau(s), piso o primeiro)" if paid_at < stage else
             " (o último degrau nunca desconta)" if last else "") + " (rules/combat.json#body_price)")
    warns = [st["warning"]] if st.get("warning") else []
    rec = _attach(c, turn, {"kind": "body_price", "who": who, "power": power, "stage": stage, "paid_at": paid_at}, ops)
    return {"line": line, "record": rec, "ops": ops, "warnings": warns}
