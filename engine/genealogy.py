"""A Genealogia da Alma: nomear e a árvore de quem foi nomeado (rules/combat.json#outside_powers.names; plano Tensura §2).

world/genealogy.json = {head, named: [{id, name, by, event, bond}], groups: [{id, leader, count, kind, form, bond, event}]}.
O laço é a lealdade: quem está na árvore não age contra o head. O resto é garantia no ponto de uso, no apply.
"""

from __future__ import annotations

from . import rules as R
from .outside_powers import top_rank, trait_with

GEN = "world/genealogy.json"
NAME = "nome:"
BONDS = ("pleno", "ar")
RULE = "rules/combat.json#outside_powers.names"


def _by_id(doc, key: str) -> dict[str, dict]:
    return {x["id"]: x for x in (doc or {}).get(key) or [] if isinstance(x, dict) and x.get("id")}


def cost(u, ch: dict | None) -> int:
    """Mana que o nome gasta: cost_factor × o custo do feitiço do maior rank do nomeado (ranks.json#mana_cost)."""
    table = u.rules("ranks")["mana_cost"]
    factor = int((u.rules("combat")["outside_powers"].get("names") or {}).get("cost_factor", 5))
    return factor * int(table.get(top_rank(u, ch) or u.ranks[0]) or 0)


def members(doc: dict | None) -> set[str]:
    return set(_by_id(doc, "named"))


def check(c, turn: dict, rep, originals: dict) -> None:
    """NAME_UNWANTED, NAME_COST, NAME_NO_TRAIT, GENEALOGY_FORMAT/ORPHAN/MISMATCH/UNSEEN/BETRAYAL."""
    if (turn.get("intent") or {}).get("type", "").startswith("meta.retcon"):
        return
    u = c.universe
    after = c.load(GEN, None)
    before = originals.get(GEN) if GEN in originals else after
    sheets = [r for r in originals if r.startswith("entities/characters/")]
    _lend(c, rep, originals, sheets, after)
    if after is None:
        for rel in sheets:  # o traço do nome sem a árvore
            _mismatch(c, rep, rel, set(), None)
        return
    head = after.get("head")
    named, old_named = _by_id(after, "named"), _by_id(before, "named")
    groups, old_groups = _by_id(after, "groups"), _by_id(before, "groups")
    decided = {d.get("npc"): d for d in turn.get("npc_decisions") or []}
    actors = {a for e in turn.get("events") or [] if isinstance(e, dict) for a in e.get("actors") or []}
    if GEN in originals:
        _format(c, rep, head, named, groups)
    spent: dict[str, list[str]] = {}  # namer -> nomeados com laço pleno neste turno
    for nid, n in named.items():
        if nid in old_named:
            continue
        if not (decided.get(nid) or {}).get("consent"):
            rep.error("NAME_UNWANTED", f"{GEN}: {nid} entra na árvore sem o aceite dele: npc_decisions[] de {nid} com consent: true, "
                                       f"pelo que ele sabe e quer (quem já tem nome precisa querer o novo; {RULE})")
        by = n.get("by")
        if not _namer(c, rep, by, n.get("bond"), nid):
            continue
        if n.get("bond") == "pleno":
            spent.setdefault(by, []).append(nid)
        ch = c.character(nid) or {}
        if not any(isinstance(t, dict) and t.get("source") == f"{NAME}{by}" for t in (ch.get("abilities") or {}).get("traits") or []):
            rep.error("GENEALOGY_MISMATCH", f"{GEN}: {nid} nomeado por {by} sem o traço do nome na ficha (abilities.traits com source "
                                            f"{NAME}{by} e mechanics do ganho, no mesmo turno; {RULE})")
    for by, ids in spent.items():
        _cost(c, rep, turn, originals, by, ids)
    for gid, g in groups.items():
        old = old_groups.get(gid)
        leader = g.get("leader")
        if leader != head and leader not in named:
            rep.error("GENEALOGY_ORPHAN", f"{GEN}: grupo {gid} com líder {leader} fora da árvore (o head ou um named; {RULE})")
        grew = old is None or int(g.get("count") or 0) > int(old.get("count") or 0)
        if not grew:
            continue
        if leader not in actors and head not in actors:
            rep.error("GENEALOGY_UNSEEN", f"{GEN}: grupo {gid} cresce sem evento: gente que se junta a {leader} num evento deste turno "
                                          f"(actors com {leader} ou {head}), com o número em count; em massa, engine crowd ({RULE})")
        if old is None and leader != head and leader not in decided:
            rep.error("NAME_UNWANTED", f"{GEN}: grupo {gid} entra pelo líder {leader} sem a decisão dele (npc_decisions[] de {leader} com "
                                       f"consent: true; {RULE})")
        if old is None and leader == head:
            _namer(c, rep, head, g.get("bond"), gid)
    members_now = set(named)
    for rel in sheets:
        _mismatch(c, rep, rel, members_now, after)
    for m in members_now:  # o laço é a lealdade (decisão do autor, 2026-11-11)
        if f"relationships/{m}.json" not in originals and m in old_named:
            continue
        edge = next((e for e in (c.load(f"relationships/{m}.json", {}) or {}).get("edges") or [] if e.get("to") == head), None)
        if edge and edge.get("attitude") == "hostile":
            rep.error("GENEALOGY_BETRAYAL", f"{m} está na Genealogia de {head} e fica hostil a ele: o laço é a lealdade — discorda, "
                                            f"recusa e opina, mas não age contra {head}; para sair, {head} o tira de named ({RULE})")


LEND = "fornece:"
LEND_RULE = "rules/combat.json#outside_powers.steals_power.lends_power"
KINDS = (("traits", "id"), ("techniques", "name"), ("heritage", "name"))


def _lend(c, rep, originals: dict, sheets: list[str], tree) -> None:
    """Receber e Fornecer: o que entra com source fornece:<quem dá> vem de quem tem traço com mechanics.lends_power, para um
    nomeado da árvore dele, e é poder que ele tem (LEND_OUTSIDE, LEND_UNKNOWN; rules/combat.json#outside_powers.steals_power
    .lends_power). Retomar é tirar por op."""
    u = c.universe
    for rel in sheets:
        before = (originals.get(rel) or {}).get("abilities") or {}
        after = (c.load(rel, {}) or {}).get("abilities") or {}
        cid = rel.rsplit("/", 1)[-1][:-5]
        for kind, key in KINDS:
            old = {x.get(key) for x in before.get(kind) or [] if isinstance(x, dict)}
            for x in after.get(kind) or []:
                src = str(x.get("source") or "") if isinstance(x, dict) else ""
                if not src.startswith(LEND) or x.get(key) in old:
                    continue
                giver = src[len(LEND):].strip()
                gch = c.character(giver)
                ok_tree = (tree or {}).get("head") == giver and cid in members(tree)
                if not gch or not trait_with(u, gch, "lends_power")[0] or not ok_tree:
                    rep.error("LEND_OUTSIDE", f"{rel}: {x.get(key)} com source {src}: só de quem tem traço com mechanics.lends_power "
                                              f"(a Gula) para um nomeado da árvore dele ({GEN}#named; {LEND_RULE})")
                elif x.get(key) not in {y.get(key) for y in (gch.get("abilities") or {}).get(kind) or [] if isinstance(y, dict)}:
                    rep.error("LEND_UNKNOWN", f"{rel}: {x.get(key)} com source {src}: {giver} não tem esse poder em abilities.{kind} "
                                              f"para dar ({LEND_RULE})")


def _format(c, rep, head, named: dict, groups: dict) -> None:
    if not head or c.character(head) is None:
        rep.error("GENEALOGY_FORMAT", f"{GEN}: head é a ficha de quem nomeia primeiro (o PC)")
    for nid, n in named.items():
        miss = [k for k in ("name", "by", "bond") if not n.get(k)]
        if c.character(nid) is None or miss or n.get("bond") not in BONDS or (n.get("by") != head and n.get("by") not in named):
            rep.error("GENEALOGY_FORMAT", f"{GEN}: named {nid}: {{id da ficha, name, by: {head} ou um named, event, bond: pleno|ar}}"
                                          + (f"; falta {', '.join(miss)}" if miss else ""))
    for gid, g in groups.items():
        if not isinstance(g.get("count"), int) or g["count"] < 0 or g.get("bond") not in BONDS or not g.get("kind") or not g.get("form"):
            rep.error("GENEALOGY_FORMAT", f"{GEN}: grupo {gid}: {{id, leader, count (inteiro), kind, form, bond: pleno|ar, event}}")
        if g.get("leader") == head and g.get("bond") != "ar":
            rep.error("GENEALOGY_FORMAT", f"{GEN}: grupo {gid} nomeado em massa por {head}: bond ar (as magículas do ar; {RULE})")


def _namer(c, rep, by, bond, who) -> bool:
    ch = c.character(by)
    if ch is None:
        return False
    if not trait_with(c.universe, ch, "names")[0]:
        rep.error("NAME_NO_TRAIT", f"{GEN}: {by} nomeia {who} sem traço com mechanics.names ({RULE})")
        return False
    if bond == "ar" and not trait_with(c.universe, ch, "mana_absorb")[0]:
        rep.error("NAME_COST", f"{GEN}: {who} com laço ar exige que {by} nomeie pelas magículas do ar (traço mana_absorb); sem ele, "
                               f"laço pleno com o custo de mana ({RULE})")
    return True


def _cost(c, rep, turn: dict, originals: dict, by: str, ids: list[str]) -> None:
    """O custo sai da mana atual; acima dela, dormindo um dia; acima da máxima, a parte que passou sai da máxima para sempre."""
    u = c.universe
    rel = f"entities/characters/{by}.json"
    old = (originals.get(rel) if rel in originals else c.character(by)) or {}
    mana = (old.get("stats") or {}).get("mana") or {}
    cur, top = int(mana.get("current") or 0), int(mana.get("max") or 0)
    need = sum(cost(u, c.character(i)) for i in ids)
    reasons = {f"{NAME}{i}" for i in ids}
    mine = [o for o in turn.get("state_changes") or [] if o.get("file") == rel and o.get("op") == "inc" and o.get("reason") in reasons]
    paid = -sum(int(o.get("value") or 0) for o in mine if o.get("path") == "stats.mana.current")
    lost = -sum(int(o.get("value") or 0) for o in mine if o.get("path") == "stats.mana.max")
    asleep = any(isinstance(x, dict) and x.get("id") == "dormindo" and str(x.get("source") or "").startswith(NAME)
                 for x in (c.character(by) or {}).get("conditions") or [])
    miss = []
    if paid < min(need, cur):
        miss.append(f"op inc {by} stats.mana.current -{min(need, cur)} --reason {NAME}<id> (tem {paid})")
    if need > cur and not asleep:
        miss.append(f"a condição dormindo (baixa atividade, um dia) com source {NAME}<id>, porque o custo passa da mana atual {cur}")
    if need > top and lost < need - top:
        miss.append(f"op inc {by} stats.mana.max -{need - top} --reason {NAME}<id>: o que passa da máxima não volta")
    if miss:
        rep.error("NAME_COST", f"{GEN}: {by} nomeia {', '.join(ids)} por {need} de mana ({u.rules('combat')['outside_powers']['names']['cost_factor']}"
                               f" × ranks.json#mana_cost do maior rank de cada um): falta {'; '.join(miss)} ({RULE})")


def _mismatch(c, rep, rel: str, members_now: set[str], doc) -> None:
    ch = c.load(rel, {}) or {}
    cid = ch.get("id") or rel.rsplit("/", 1)[-1][:-5]
    marked = [t for t in (ch.get("abilities") or {}).get("traits") or [] if isinstance(t, dict) and str(t.get("source") or "").startswith(NAME)]
    if marked and cid not in members_now:
        rep.error("GENEALOGY_MISMATCH", f"{rel}: traço {marked[0].get('name')} (source {marked[0].get('source')}) e {cid} fora de "
                                        f"{GEN}#named: o nome entra na árvore no mesmo turno; nome trocado entre iguais, sem "
                                        f"mestre, é source protecao:<quem dá o nome>, fora da árvore ({RULE})")


def tree_line(c, present: list[str] | None = None) -> str | None:
    """🌳 do turn new (quem da árvore está em cena) e do recap (a árvore resumida, present=None)."""
    doc = c.load(GEN, None)
    if not doc:
        return None
    head = doc.get("head")
    named, groups = _by_id(doc, "named"), _by_id(doc, "groups")
    who = [i for i in named if present is None or i in present]
    flock = [g for g in groups.values() if present is None or g.get("leader") in present]
    if not who and not flock:
        return None
    people = ", ".join(f"{named[i].get('name')} ({i}, {named[i].get('bond')})" for i in who[:12]) + (" …" if len(who) > 12 else "")
    herd = "; ".join(f"{g.get('count')} {g.get('kind')}, {g.get('form')} (líder {g.get('leader')}, {g.get('bond')})" for g in flock)
    where = "em cena" if present is not None else f"{len(named)} nomeados"
    return (f"🌳 Genealogia de {head} ({where}): {people or '—'}" + (f" · grupos: {herd}" if herd else "")
            + f" — o laço é a lealdade: não agem contra {head}; vontade, opinião e discordância seguem (world/genealogy.json)")
