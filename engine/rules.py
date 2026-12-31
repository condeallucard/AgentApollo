"""Regras genéricas que leem as tabelas do universo.

Nenhuma função aqui recebe a riqueza ou o poder do PC como entrada de CD ou
de preço: é a Justiça Absoluta / Anti-inflação expressa na assinatura.
"""

from __future__ import annotations

import math
import re
import unicodedata

from .calendar import age_years
from .errors import EngineError
from .universe import Universe


def training_daily(u: Universe, cfg: dict, ch: dict) -> dict | None:
    """O treino por dia do universo; o dial de poder do PC pode trocar o teto (training_clock.daily.dial_ceiling)."""
    daily = u.rules("progression")["training_clock"].get("daily")
    lift = ((daily or {}).get("dial_ceiling") or {}).get(cfg.get("starting_power")) if ch.get("kind") == "pc" else None
    return {**daily, **lift} if daily and lift else daily


def modifier(u: Universe, value: int) -> int:
    m = u.rules("attributes")["modifier"]
    return math.floor((int(value) - int(m["base"])) / int(m["divisor"]))


def attack_bonus(u: Universe, rank: str | None) -> int | str:
    if rank is None:
        return 0
    val = u.rules("ranks")["attack_bonus"][rank]
    return val


def spell_damage(u: Universe, rank: str) -> str:
    return u.rules("ranks")["spell_damage"][rank]


def mana_cost(u: Universe, rank: str, overcharge: int = 1) -> int:
    return int(u.rules("ranks")["mana_cost"][rank]) * int(overcharge)


def threat_dc(u: Universe, guild_rank: str, boss: bool = False) -> int:
    table = u.rules("checks")["threat_dc"]
    if guild_rank not in table or guild_rank == "source":
        raise EngineError("BAD_RANK", f"rank de ameaça desconhecido: {guild_rank}")
    row = table[guild_rank]
    value = row["boss"] if boss else row["standard"]
    if value is None:
        raise EngineError("BAD_DC", f"ameaça {guild_rank} não tem CD de chefe")
    return int(value)


def social_dc(u: Universe, category: str, value: int | None = None) -> int:
    table = u.rules("checks")["social_dc"]
    if category not in table or category == "source":
        raise EngineError("BAD_DC", f"categoria social desconhecida: {category}")
    lo, hi = table[category]["range"]
    if value is None:
        return lo + (hi - lo + 1) // 2
    if not lo <= int(value) <= hi:
        raise EngineError("DC_OUT_OF_RANGE", f"CD {value} fora da faixa {lo}–{hi} de '{category}'")
    return int(value)


def degree(u: Universe, total: int, dc: int, natural: int | None = None, crit_from: int = 20) -> str:
    """``crit_from``: o natural a partir do qual o d20 sobe um grau (20; menos só pela regra do universo, opt_in.crit_from)."""
    d = u.rules("checks")["degrees"]
    names = d["names"]  # [critical_failure, failure, success, critical_success]
    margin = int(total) - int(dc)
    crit_s = d.get("critical_success_margin")  # None: crítico só pelo 20 natural
    crit_f = d.get("critical_failure_margin")  # None: falha crítica só pelo 1 natural
    if crit_s is not None and margin >= int(crit_s):
        idx = 3
    elif margin >= 0:
        idx = 2
    elif crit_f is not None and margin <= -int(crit_f):
        idx = 0
    else:
        idx = 1
    if natural is not None and natural != 1 and natural >= min(20, int(crit_from)):
        idx = min(3, idx + int(d["natural_20"]))
    elif natural == 1:
        idx = max(0, idx + int(d["natural_1"]))
    return names[idx]


def attack_scale(u: Universe, actor_rank: str | None, target_rank: str | None) -> str:
    """A escala do golpe: a de sempre, e ``auto_failure`` (não chega, sem dado) com quem ataca 3+ ranks abaixo
    (ranks.json#scale_resolution.narrative_miss_if_rank_below_at_least; decisão do autor, 2026-10-19)."""
    floor = u.rules("ranks")["scale_resolution"].get("narrative_miss_if_rank_below_at_least")
    if floor and actor_rank and target_rank and u.rank_index(target_rank) - u.rank_index(actor_rank) >= int(floor):
        return "auto_failure"
    return scale_resolution(u, actor_rank, target_rank)


def scale_resolution(u: Universe, actor_rank: str | None, target_rank: str | None) -> str:
    """auto_success | advantage | normal | disadvantage."""
    if actor_rank is None or target_rank is None:
        return "normal"
    sr = u.rules("ranks")["scale_resolution"]
    diff = u.rank_index(actor_rank) - u.rank_index(target_rank)
    if diff >= int(sr["narrative_if_rank_diff_at_least"]):
        return "auto_success"
    if diff >= int(sr["advantage_if_rank_diff"]):
        return "advantage"
    if diff <= -1:
        return "disadvantage"
    return "normal"


def margin_band(u: Universe, margin: int) -> dict:
    """Faixa da folga de um sucesso (rules/checks.json#margin_bands): quanto ele entrega."""
    return [b for b in u.rules("checks")["margin_bands"]["bands"] if margin >= b["min"]][-1]


def gap_band(u: Universe, gap: int) -> dict:
    """Sem rolagem por escala, a distância (ranks ou faixas) escolhe o tamanho (rules/checks.json#margin_bands.by_gap)."""
    mb = u.rules("checks")["margin_bands"]
    name = mb["by_gap"][str(min(int(gap), max(int(k) for k in mb["by_gap"])))]
    return next(b for b in mb["bands"] if b["name"] == name)


def person_rolls(u: Universe) -> dict | None:
    """O universo em que contra alguém o dado sempre decide, sem feito casual nem dispensa (rules/checks.json#person_rolls)."""
    rule = u.rules("checks").get("person_rolls")
    return rule if isinstance(rule, dict) else None


def band_index(u: Universe, value: int) -> int:
    """Índice da faixa de rules/attributes.json#scale_bands (0 = gente comum)."""
    bands = u.rules("attributes")["scale_bands"]
    return next((i for i, b in enumerate(bands) if b.get("max") is None or value <= b["max"]), len(bands) - 1)


def task_band(u: Universe, dc_spec: str) -> int | None:
    """Faixa da tarefa pela CD de tabela (social:<cat>, threat:<rank>); None se a CD não diz (rules/attributes.json#task_bands)."""
    head, _, rest = str(dc_spec).partition(":")
    head = "threat" if head == "mundo" else head
    table = u.rules("attributes").get("task_bands", {}).get(head) if head in ("social", "threat") else None
    return table.get(rest.split(":")[0]) if isinstance(table, dict) else None


def guild_rank_as_rank(u: Universe, guild_rank: str) -> str:
    return u.rules("ranks")["scale_resolution"]["guild_rank_to_rank"][guild_rank]


def guild_rank_index(u: Universe, guild_rank: str | None) -> int:
    if guild_rank is None:
        return 0
    order = u.guild_ranks
    if guild_rank not in order:
        raise EngineError("BAD_RANK", f"rank de guilda desconhecido: {guild_rank}")
    return order.index(guild_rank) + 1


def can_accept_quest(u: Universe, adventurer_rank: str | None, quest_rank: str, designated: bool = False) -> bool:
    """O teto do posto (accept_above) vale para o que o PC pede; onde o universo traz designated_above, a designação de
    quem manda passa dele: o posto é título, a força é da ficha (leva 332)."""
    table = u.rules("guild")
    if designated and table.get("designated_above"):
        return True
    return guild_rank_index(u, quest_rank) <= guild_rank_index(u, adventurer_rank or u.guild_ranks[0]) + int(table["accept_above"])


def trait_catalog(u: Universe) -> dict[str, dict]:
    """Traços do universo por id (rules/origins.json#traits, qualquer grupo/tier); guardado no universo, como as regras."""
    if getattr(u, "_trait_catalog", None) is not None:
        return u._trait_catalog  # ~450 chamadas por validate (leva 131)
    out: dict[str, dict] = {}

    def walk(node):
        if isinstance(node, dict):
            if node.get("id") and node.get("name"):
                out[node["id"]] = node
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(u.rules("origins").get("traits", {}))
    u._trait_catalog = out
    return out


def cells_tier(u: Universe, ch: dict | None) -> dict | None:
    """O maior degrau da escada das células (rules/origins.json#cells) que um traço da ficha declara ('cells'); sem a chave, None."""
    tiers = (u.rules("origins").get("cells") or {}).get("tiers") or {}
    cat = trait_catalog(u)
    found = [tiers[k] for t in ((ch or {}).get("abilities") or {}).get("traits") or [] if isinstance(t, dict)
             if (k := t.get("cells") or (cat.get(t.get("id") or "") or {}).get("cells")) in tiers]
    return max(found, key=lambda t: int(t["mana_min"]), default=None)


ANCHOR_DISCIPLINE = "heranca"


def discipline_rank(u: Universe, ch: dict, discipline: str | None) -> str | None:
    """Rank na disciplina. 'heranca' é o poder herdado ancorado num traço: vale o maior rank da ficha, disciplina ou
    espada (rules/origins.json#heritage.anchor)."""
    ab = ch.get("abilities") or {}
    if discipline != ANCHOR_DISCIPLINE:  # a disciplina sobe com o atributo dela onde o universo liga (ranks.json#rank_by_attribute.disciplines)
        own = (ab.get("disciplines") or {}).get(discipline)
        return real_rank(u, ch, own, "disciplines") if own else own
    if not any(isinstance(p, dict) and p.get("discipline") == ANCHOR_DISCIPLINE for p in ab.get("heritage") or []):
        return None
    ranks = [r for r in [*(ab.get("disciplines") or {}).values(), (ab.get("sword") or {}).get("rank")] if r in u.ranks]
    return max(ranks, key=u.rank_index, default=None)


def attribute_rank(u: Universe, ch: dict | None, key: str = "attributes") -> str | None:
    """O rank pelo maior atributo da lista (opt-in do universo, ranks.json#rank_by_attribute; o SL, autor 2026-12-01): o Jogador
    cresce pelo atributo do Sistema, e o rank da arte ou o da Associação ficavam para trás. None sem a regra, no monstro
    (que luta pelo rank dele) ou abaixo da primeira faixa. key escolhe a lista: 'attributes' (corpo e escala) ou
    'disciplines' (a magia, pela INT no SL)."""
    rule = (u.rules("ranks") or {}).get("rank_by_attribute")
    attrs = ((ch or {}).get("stats") or {}).get("attributes") or {}
    if not rule or not rule.get(key) or not attrs or isinstance((ch or {}).get("monster"), dict):
        return None
    best = max((effective_attribute(u, ch, a)[0] for a in rule[key] if a in attrs), default=None)
    return next((r for floor, r in reversed(rule["from"]) if best is not None and best >= floor), None)


def real_rank(u: Universe, ch: dict | None, art_rank: str | None, key: str = "attributes") -> str | None:
    """O maior entre o rank da arte na ficha e o do atributo (attribute_rank); sem a regra, o da arte."""
    ranks = [r for r in (art_rank, attribute_rank(u, ch, key)) if r in u.ranks]
    return max(ranks, key=u.rank_index, default=art_rank)


def school_mechanics(u: Universe, ch: dict) -> tuple[str | None, dict]:
    """Escola e mecânica: a do catálogo; escola própria (fora dele) traz a dela na ficha (swordsmanship.json#own_school)."""
    sword = (ch.get("abilities") or {}).get("sword") or {}
    school = sword.get("school")
    if not school:
        return None, {}
    catalog = u.rules("swordsmanship")["schools"]
    return school, (catalog[school].get("mechanics") or {}) if school in catalog else (sword.get("mechanics") or {})


def own_school_issues(u: Universe, ch: dict) -> list[str]:
    """Escola própria: vocabulário e teto do catálogo (cada número até o maior; regra composta igual à de uma escola)."""
    sword = (ch.get("abilities") or {}).get("sword") or {}
    catalog = [s.get("mechanics") or {} for s in u.rules("swordsmanship")["schools"].values()]
    mech = sword.get("mechanics")
    if not mech:
        return []
    if sword.get("school") in u.rules("swordsmanship")["schools"]:
        return [f"{sword['school']} é escola do mundo: a mecânica é a do catálogo, não a da ficha"]
    issues = []
    for k, v in mech.items():
        known = [m[k] for m in catalog if k in m]
        if not known:
            issues.append(f"{k} fora do vocabulário das escolas")
        elif isinstance(v, bool) or not isinstance(v, (int, float)):
            if not isinstance(v, bool) and v not in known:
                issues.append(f"{k} = {v!r}: regra composta vem igual à de uma escola do catálogo ({known})")
        elif v > max(x for x in known if isinstance(x, (int, float)) and not isinstance(x, bool)):
            issues.append(f"{k} = {v} passa do maior do catálogo ({max(known)})")
    return issues


def trait_mechanics(u: Universe, trait: dict) -> dict:
    """Mecânica do traço: a do catálogo, sobrescrita pela registrada na ficha."""
    base = (trait_catalog(u).get(trait.get("id")) or {}).get("mechanics") or {}
    return {**base, **(trait.get("mechanics") or {})}


def heritage_rules(u: Universe) -> dict:
    """A herança de outra obra (SM XI-5; rules/origins.json#origins.heritage), ou {} no universo que não a declara: o
    engine roda dois mundos e a máquina só existe onde o universo a tem (Demiurgus T-034)."""
    return (u.rules("origins").get("origins") or {}).get("heritage") or {}


def depletion_band(u: Universe, ch: dict, current: int | None = None) -> dict | None:
    """A faixa de esgotamento do recurso (Demiurgus T-044; rules/magic.json#depletion_bands do universo: lista com
    ``below`` decrescente e ``zero``). Sem a chave no universo, None: o MT não tem faixa."""
    rule = u.rules("magic").get("depletion_bands")
    mana = (ch.get("stats") or {}).get("mana") or {}
    if not rule or not mana.get("max"):
        return None
    cur = int(mana.get("current", 0)) if current is None else int(current)
    if cur <= 0:
        return {"name": "zero", **rule["zero"]}
    frac = cur / int(mana["max"])
    hit = [b for b in rule["bands"] if frac < float(b["below"])]
    return hit[-1] if hit else None


def energy_disciplines(u: Universe) -> set[str]:
    """As disciplinas do recurso (rules/magic.json#disciplines): o teste de uma delas é teste de conjuração."""
    return {d for v in (u.rules("magic").get("disciplines") or {}).values() if isinstance(v, list) for d in v}


def effective_attribute(u: Universe, ch: dict, attr: str, states: bool = True) -> tuple[int, list[str]]:
    """Valor efetivo = ficha + Touki (FOR/AGI/VIT) + traços com bônus de atributo; devolve também a procedência.
    ``attr`` é o atributo ou o papel do engine (Universe.attribute resolve o papel no universo, T-034).
    ``states=False`` deixa de fora o estado passageiro (conditions com mechanics): é a ficha que a CA gravada mede; o estado
    vale na CA na hora do golpe (state_ac)."""
    attr = u.attribute(attr)
    value = u.sheet_attribute(ch, attr)
    notes = []
    touki = (ch.get("abilities") or {}).get("touki")
    if touki and attr in ("FOR", "AGI", "VIT"):
        bonus = int(((u.rules("swordsmanship")["touki"]["levels"].get(touki) or {}).get("effective_bonus") or {}).get(attr, 0))
        if bonus:
            value += bonus
            notes.append(f"+{bonus} Touki {touki}")
    for name, mech in powers(u, ch, states):
        bonus = int(mech.get(attr, 0) or 0)
        if bonus:
            value += bonus
            notes.append(f"{bonus:+d} {name}")
    mask = ch.get("_mask")  # a máscara para o efetivo no teto do degrau (masked_sheet; rules/checks.json#mask)
    if mask and value > int(mask["attribute"]):
        notes.append(f"máscara {mask['rank']}: até {mask['attribute']}")
        value = int(mask["attribute"])
    return value, notes


def state_ac(u: Universe, ch: dict) -> tuple[int, str | None]:
    """O que o estado passageiro (o Modo Sábio, o manto) soma na CA gravada, na hora do golpe: a diferença do mod da AGI
    com e sem o estado (stats.ac é a ficha sem ele; rules/attributes.json#derived.ac)."""
    if len(powers(u, ch)) == len(powers(u, ch, states=False)):
        return 0, None  # sem estado com número (e o monstro sem AGI na ficha nem chega à conta)
    now, sheet = effective_attribute(u, ch, "AGI")[0], effective_attribute(u, ch, "AGI", states=False)[0]
    delta = modifier(u, now) - modifier(u, sheet)
    return delta, (f"estado: AGI {sheet} → {now}, CA {delta:+d} (rules/combat.json#conditions)" if delta else None)


MASK_ID = "mascara"


def mask_of(ch: dict | None) -> dict | None:
    """A máscara declarada do PC (rules/checks.json#mask): a condição {id: mascara, rank: <degrau da escada>}."""
    return next((x for x in (ch or {}).get("conditions") or [] if isinstance(x, dict) and x.get("id") == MASK_ID), None)


def masked_sheet(u: Universe, ch: dict) -> dict:
    """A ficha como a máscara a mostra: atributo, domínio, espada e CA no teto do degrau (rules/checks.json#mask.ladder). Cópia:
    a ficha gravada não muda; o atributo efetivo (traço, modo, manto) também para no teto (effective_attribute)."""
    import copy

    mask, rule = mask_of(ch), (u.rules("checks").get("mask") or {})
    step = (rule.get("ladder") or {}).get(str((mask or {}).get("rank")))
    if not step:
        raise EngineError("MASK_RULE", f"{ch.get('id')}: conditions[id=mascara] pede rank de rules/checks.json#mask.ladder "
                                       f"({', '.join(rule.get('ladder') or {}) or 'este universo não tem máscara'})")
    out = copy.deepcopy(ch)
    top, dom = int(step["attribute"]), step["domain"]
    stats = out.setdefault("stats", {})
    stats["attributes"] = {k: min(int(v), top) if isinstance(v, int) else v for k, v in (stats.get("attributes") or {}).items()}
    ab = out.setdefault("abilities", {})
    ab["disciplines"] = {k: (dom if r in u.ranks and u.rank_index(r) > u.rank_index(dom) else r)
                         for k, r in (ab.get("disciplines") or {}).items()}
    sword = ab.get("sword") or {}
    if sword.get("rank") in u.ranks and u.rank_index(sword["rank"]) > u.rank_index(dom):
        ab["sword"] = {**sword, "rank": dom}
    bonus = attack_bonus(u, dom)
    if isinstance(stats.get("ac"), int):
        stats["ac"] = min(stats["ac"], 10 + top + (bonus if isinstance(bonus, int) else 0))
    out["_mask"] = {"rank": mask["rank"], "attribute": top, "domain": dom}
    return out


def techniques(ch: dict) -> list[dict]:
    """As técnicas que valem agora: a presa a uma peça (campo item, o efeito próprio) só com a peça no corpo."""
    worn = set(((ch.get("inventory") or {}).get("equipped") or {}).values())
    return [t for t in (ch.get("abilities") or {}).get("techniques", []) or [] if isinstance(t, dict) and (not t.get("item") or t["item"] in worn)]


def powers(u: Universe, ch: dict, states: bool = True) -> list[tuple[str, dict]]:
    """(nome, mechanics) de tudo que dá número à ficha: traços, técnicas, o item equipado (inventory.equipped) e o título
    ativo (titles[] com active: true; rules/system.json#equipment e #titles do SL)."""
    ab = ch.get("abilities") or {}
    out = [(t.get("id"), trait_mechanics(u, t)) for t in ab.get("traits", []) or [] if isinstance(t, dict)]
    out += [(t.get("name"), technique_mechanics(u, t)) for t in techniques(ch)]
    inv = ch.get("inventory") or {}
    worn = set((inv.get("equipped") or {}).values())
    out += [(i.get("name"), i["mechanics"]) for i in inv.get("carried", []) or []
            if isinstance(i, dict) and i.get("id") in worn and isinstance(i.get("mechanics"), dict)]
    out += set_bonuses(u, ch)
    cond_rules = u.optional_rules("combat").get("conditions") or {}
    out += [(x.get("id"), x["mechanics"] if isinstance(x.get("mechanics"), dict) else cond_rules[x.get("id")]["mechanics"])
            for x in (ch.get("conditions") or [] if states else [])  # o estado que dá número: o da ficha (o manto da Besta) ou o da regra (o Modo Sábio)
            if isinstance(x, dict) and (isinstance(x.get("mechanics"), dict)
                                        or isinstance((cond_rules.get(x.get("id")) or {}).get("mechanics"), dict))]
    out += [(t.get("name"), t["mechanics"]) for t in ch.get("titles") or []
            if isinstance(t, dict) and t.get("active") and isinstance(t.get("mechanics"), dict)]
    return out


def set_bonuses(u: Universe, ch: dict) -> list[tuple[str, dict]]:
    """O efeito do conjunto (rules/system.json#equipment.sets): com N peças diferentes do mesmo 'set' equipadas, vale o maior
    efeito de pieces <= N (o valor é o total, não soma com o de menos peças). O conjunto fora do catálogo (o que o Mestre
    cria em jogo) vem da própria peça: set_name e set_effects."""
    sets = (u.optional_rules("system").get("equipment") or {}).get("sets") or {}
    inv = ch.get("inventory") or {}
    worn = set((inv.get("equipped") or {}).values())
    have: dict[str, set] = {}
    defs: dict[str, dict] = {}
    for i in inv.get("carried", []) or []:
        if isinstance(i, dict) and i.get("id") in worn and i.get("set") and (i["set"] in sets or isinstance(i.get("set_effects"), list)):
            have.setdefault(i["set"], set()).add(i["id"])
            defs.setdefault(i["set"], sets.get(i["set"]) or {"name": i.get("set_name"), "effects": i["set_effects"]})
    out = []
    for sid, ids in have.items():
        tiers = [e for e in defs[sid].get("effects") or [] if isinstance(e, dict) and len(ids) >= int(e.get("pieces") or 99)]
        if tiers:
            top = max(tiers, key=lambda e: int(e["pieces"]))
            out.append((f"{defs[sid].get('name') or sid} ({top['pieces']} peças)", top.get("mechanics") or {}))
    return out


def mechanic_total(u: Universe, ch: dict, key: str) -> tuple[int, list[str]]:
    """A soma de um número de mecânica (ex.: bonus_per_10pct_hp_lost) em tudo de ``powers``, com quem o dá."""
    found = [(name, int(m.get(key) or 0)) for name, m in powers(u, ch) if isinstance(m.get(key), int) and not isinstance(m.get(key), bool)]
    return sum(v for _, v in found), [str(n) for n, v in found if v]


def technique_mechanics(u: Universe, tech: dict) -> dict:
    """Mecânica da técnica: a do catálogo do SM §20 pelo nome (rules/swordsmanship.json#techniques), sobrescrita pela da ficha."""
    catalog = {fold(t["name"]): t for school in u.rules("swordsmanship")["techniques"].values() if isinstance(school, list) for t in school}
    return {**((catalog.get(fold(tech.get("name") or "")) or {}).get("mechanics") or {}), **(tech.get("mechanics") or {})}


def fold(text: str) -> str:
    """Comparação de rótulo sem acento nem caixa ('Persuasão' == 'persuasao')."""
    return unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower().strip()


def generic_place_name(u: Universe, name: str, around: list[str]) -> str | None:
    """O tipo comum (casa de prazer, taverna…) quando o nome do local é só esse tipo + os nomes da cadeia acima dele
    (rules/narration.json#place_names). Achado dante_silbern T000139: 'Salão da casa de prazer em Ars' soava como a única."""
    rule = u.rules("narration").get("place_names") or {}
    text = " ".join(re.findall(r"[a-z]+", fold(name)))
    venue = next((v for v in sorted(rule.get("common_venues") or [], key=len, reverse=True)
                  if re.search(rf"\b{re.escape(v)}\b", text)), None)
    if venue is None:
        return None
    rest = set(re.sub(rf"\b{re.escape(venue)}\b", " ", text).split())
    rest -= set(rule.get("filler") or []) | {w for a in around for w in re.findall(r"[a-z]+", fold(a))}
    return venue if not rest else None


def skill(u: Universe, name: str) -> tuple[str, dict]:
    """Perícia da tabela rules/checks.json#skills, pelo id ou pelo nome."""
    table = {k: v for k, v in (u.rules("checks").get("skills") or {}).items() if isinstance(v, dict)}
    for sid, entry in table.items():
        if fold(name) in (fold(sid), fold(entry.get("name", ""))):
            return sid, entry
    raise EngineError("BAD_SKILL", f"perícia desconhecida: {name} (rules/checks.json#skills: {', '.join(table)})")


def staged_sheet(rel: str, ch: dict | None, staged: list | None) -> dict | None:
    """A ficha com o que o turno aberto grava em abilities.* (o que o personagem sabe fazer: afinidade, disciplinas, técnicas,
    arte) e na máscara (rules/checks.json#mask.record: append, remove, o set do degrau): o comando do mesmo turno já vê (shaka
    T000064, a afinidade; T000065-67, a máscara de C para B). Os recursos (PV, reserva) e as outras condições ficam de fora: o
    gasto do turno o cast e o attack descontam por conta própria, e a condição que o resultado causa não pesa no dado que a
    causou. O op que não aplica fica para o apply."""
    from .ops import apply_op

    if ch is None or not staged:
        return ch
    out = ch
    for op in staged:
        if not isinstance(op, dict) or op.get("file") != rel:
            continue
        path, value = str(op.get("path") or ""), op.get("value")
        mask = path.startswith(f"conditions[id={MASK_ID}]") or path == "conditions" and (
            op.get("op") == "append" and isinstance(value, dict) and value.get("id") == MASK_ID
            or op.get("op") == "remove" and (op.get("match") or {}).get("id") == MASK_ID)
        if path != "abilities" and not path.startswith("abilities.") and not mask:
            continue
        try:
            out = apply_op(out, op)[0]
        except EngineError:
            continue
    return out


def art_name(u: Universe | None, art: str | None, ch: dict | None = None) -> str | None:
    """O nome da arte ao jogador (rules/ranks.json#art_names): a chave interna 'espada' (abilities.sword) é a arte do corpo
    do universo, e o nome dela vem da escola da ficha (by_school) ou do padrão; sem art_names, a chave. Só exibição."""
    names = (u.rules("ranks").get("art_names") or {}) if u is not None else {}
    if art not in ("espada", "sword") or not names:
        return art
    school = (((ch or {}).get("abilities") or {}).get("sword") or {}).get("school")
    return (names.get("by_school") or {}).get(school) or names.get("espada") or art


def art_key(u: Universe | None, name: str | None) -> str | None:
    """A entrada pelo nome do universo (--rank-of taijutsu, train --art kenjutsu) volta à chave interna 'espada'."""
    names = (u.rules("ranks").get("art_names") or {}) if u is not None and name else {}
    return "espada" if names and name in {names.get("espada"), *(names.get("by_school") or {}).values()} else name


def skill_admits_art(entry: dict, art: str) -> bool:
    """A arte (--rank-of) soma rank nesta perícia? 'espada', 'disciplina' (qualquer disciplina) ou o id da disciplina."""
    arts = entry.get("arts") or []
    return art in arts or (art not in ("espada", "sword") and "disciplina" in arts)


def attribute_band(u: Universe, value: int, attr: str | None = None) -> tuple[str | None, str | None]:
    """(faixa da escala, impacto cotidiano) do valor efetivo (rules/attributes.json#scale_bands, #everyday_impact);
    o atributo com régua própria (everyday_impact.<ATR>, o CAR social) lê a dele."""
    a = u.rules("attributes")
    band = next((b["category"] for b in a.get("scale_bands", []) if value >= b["min"] and (b.get("max") is None or value <= b["max"])), None)
    impact = None
    table = a.get("everyday_impact") or {}
    for key, text in (table.get(attr) if isinstance(table.get(attr), dict) else table).items():
        lo, _, hi = key.rstrip("+").partition("-")
        if lo.isdigit() and value >= int(lo) and (key.endswith("+") or (hi.isdigit() and value <= int(hi))):
            impact = text
    return band, impact



def crowd_line(u: Universe, ch: dict, loc: dict | None) -> str | None:
    """A gente em volta reage ao PC de CAR alto em lugar público, sem ficha (rules/social.json#scene_cast.crowd);
    None em lugar privado (private_to ou kind em private_kinds), abaixo do limiar ou no universo sem o papel."""
    cr = (u.rules("social").get("scene_cast") or {}).get("crowd") or {}
    attr = u.role(cr.get("attr") or "") if cr else None
    if not attr or attr not in ((ch.get("stats") or {}).get("attributes") or {}):
        return None
    if loc is not None and ("private_to" in loc or loc.get("kind") in (cr.get("private_kinds") or [])):
        return None
    value = effective_attribute(u, ch, attr)[0]
    if value < int(cr.get("from_value", 18)):
        return None
    from .opt_in import glow_size  # a régua do rosto do Jogador (rules/system.json#glow_up.by_band, leva 269)

    names = [b["category"] for b in u.rules("attributes")["scale_bands"]]
    more = glow_size(u, names[band_index(u, value)], "em_volta") if "level" in (ch.get("stats") or {}) else ""
    return (f"👀 Em volta ({attr} {value}, lugar público): {cr['line']}" + (f"; nesta faixa: {more}" if more else "")
            + " (rules/social.json#scene_cast.crowd)")

def travel_routes(u: Universe) -> list[dict]:
    """A tabela de rotas do universo (rules/travel.json#routes.list; o Naruto guarda a lista solta, DEM-20261130-01)."""
    table = u.rules("travel").get("routes") or {}
    return list(table.get("list", []) if isinstance(table, dict) else table)


def world_pace(u: Universe, cfg: dict | None) -> dict:
    """O ritmo do mundo da mesa (config.world_pace; rules/calendar.json#world_pace): divide, close_days, close_name."""
    wp = u.calendar().get("world_pace") or {}
    levels = wp.get("levels") or {}
    name = (cfg or {}).get("world_pace") or wp.get("default")
    return {"name": name, **(levels.get(name) or {"divide": 1, "close_days": int(u.calendar()["days_per_season"]), "close_name": "estação"})}


def patron_ruler(u: Universe, patron: dict | None) -> str | None:
    """Forma da aparição do patrono pelo dial de presença (rules/origins.json#patron.dials.presence_form): a régua dele.
    A dádiva viva sai dela: fala de dentro do PC (origins.json#patron.gift.voice; don_asura T000006–T000040)."""
    if (patron or {}).get("gift"):
        return None
    form =(u.rules("origins").get("patron", {}).get("dials", {}).get("presence_form", {})).get((patron or {}).get("presence"))
    return f"patrono {patron.get('name')} ({patron.get('presence')}): {form}" if form else None


def patron_gift(ch: dict | None, patron: dict | None) -> dict | None:
    """O traço do PC que É o patrono (config.patron.gift; rules/origins.json#patron.gift)."""
    gid = (patron or {}).get("gift") if isinstance(patron, dict) else None
    traits = ((ch or {}).get("abilities") or {}).get("traits") or []
    return next((t for t in traits if isinstance(t, dict) and t.get("id") == gid), None) if gid else None


def gift_names(gift: dict | None) -> list[str]:
    """Os nomes da dádiva: o name do traço, a cabeça dele antes da vírgula («Raphael, o Senhor…» → Raphael) e os aliases."""
    name = str((gift or {}).get("name") or "")
    return [n for n in dict.fromkeys([name.split(",")[0].strip(), name, *((gift or {}).get("aliases") or [])]) if n]


def gift_name_stale(u: Universe, name: str | None, gift: dict | None, before: dict | None = None) -> bool:
    """O nome (do config.patron ou da ficha da dádiva) ficou para trás da evolução: é de outro estágio de atuação, ou era um
    nome do traço antes do turno e não é mais. Nome próprio da mesa, sem estágio, passa."""
    if not name or not gift or name in gift_names(gift):
        return False
    st, old = gift_stage(u, gift), gift_stage(u, {"name": name})
    return bool(st and old and st[0] != old[0]) or name in gift_names(before)


def gift_stage(u: Universe, gift: dict | None) -> tuple[str, dict] | None:
    """O estágio de atuação da dádiva: o name do traço ou um alias, a chave do stage ou um dos names dele
    (rules/origins.json#patron.gift.acting)."""
    stages = ((u.rules("origins").get("patron") or {}).get("gift", {}).get("acting") or {}).get("stages") or {}
    mine = {(gift or {}).get("name"), *((gift or {}).get("aliases") or [])}
    name = next((k for k, s in stages.items() if mine & {k, *(s.get("names") or [])}), None)
    return (name, stages[name]) if name else None


def gift_address(u: Universe, ch: dict | None, gift: dict | None) -> str | None:
    """O tratamento ao dono no estágio de agora: o de longe, ou o de perto quando a evolução está à vista
    (mechanics.evolves.near, ou as almas na metade do Festival; decisão do autor 14/11)."""
    st = gift_stage(u, gift)
    if not st or not st[1].get("tratamento"):
        return None
    ev = trait_mechanics(u, gift).get("evolves") or {}
    need = int(((u.rules("combat").get("outside_powers") or {}).get("festival") or {}).get("souls") or 0)
    souls = int(((ch or {}).get("stats") or {}).get("souls") or 0)
    near = isinstance(ev, dict) and ev.get("at") == "festival" and (ev.get("near") is True or bool(need and souls * 2 >= need))
    return st[1]["tratamento_perto"] if near and st[1].get("tratamento_perto") else st[1]["tratamento"]


EVOLVES_WHEN = {"festival": "no Festival", "peca": "quando a peça chegar", "nome": "quando o dono lhe der um nome"}


def gift_ruler(u: Universe, patron: dict | None, ch: dict | None) -> str | None:
    """O que a dádiva viva faz, a cada turno: sem isto o Mestre só recebia a voz dela (don_asura T000014–T000016). A fala do
    estágio vai junto: o 🎭 inteiro só saía com gatilho, 1 turno em 20 (don_asura T000106–T000129, leva 170)."""
    t = patron_gift(ch, patron)
    if t is None:
        return None
    anchored = [p.get("name") for p in (ch.get("abilities") or {}).get("heritage") or [] if p.get("anchor") == t["id"]]
    limits = trait_mechanics(u, t).get("gift_limits") or {}
    gift = (u.rules("origins").get("patron") or {}).get("gift", {})
    voice = gift.get("voice") or {}
    st, address = gift_stage(u, t), gift_address(u, ch, t)
    return (f"{t.get('name')} (o patrono é este poder do PC): {t.get('effect')}"
            + (f" · ancorados: {', '.join(anchored)}" if anchored else "")
            + (" · ainda não faz: " + "; ".join(f"{k}: {v}" for k, v in limits.items()) if limits else "")
            + (f" · evolui em {ev['into']} ({EVOLVES_WHEN.get(ev.get('at'), ev.get('at'))})" if isinstance(ev := trait_mechanics(u, t).get("evolves"), dict) and ev.get("into") else "")
            + f" — {gift['card']}"
            + (f" · Voz: {voice['form']}. Rótulos: {' '.join(voice.get('labels') or [])}. {voice.get('how', '')} {voice.get('thought', '')}" if voice else "")
            + (f" · Fala ({st[0]}): {st[1]['resumo']}" if st and st[1].get("resumo") else "")
            + (f". Tratamento: {address}" if address else ""))


def soul_ruler(u: Universe, background: dict | None) -> str | None:
    """Voz do PC cuja alma era um personagem de outra obra (rules/origins.json#existing_character_paths.soul_echo)."""
    soul = (background or {}).get("soul")
    if not isinstance(soul, dict) or not soul.get("voice"):
        return None
    echo = u.rules("origins").get("existing_character_paths", {}).get("soul_echo", {})
    who = f"{soul.get('name')} ({soul.get('work')})"
    head = f"Voz inspirada em {who}, alma própria" if soul.get("kind", echo.get("default_kind")) == "inspirada" else f"Alma de {who}"
    return f"{head}: {soul['voice']}" + (f" — {echo['rule']}" if echo.get("rule") else "")


def training_mod(u: Universe, ch: dict, art: str) -> tuple[int, str]:
    """Modificador do teste semanal de treino: atributo da arte + bônus do rank nela (rules/progression.json#training_clock)."""
    tc = u.rules("progression")["training_clock"]
    ab = ch.get("abilities") or {}
    attr = max(tc["attributes"].get(art, tc["attributes"]["default"]), key=lambda a: effective_attribute(u, ch, a)[0])
    value = effective_attribute(u, ch, attr)[0]
    rank = (ab.get("sword") or {}).get("rank") if art == "espada" else (ab.get("disciplines") or {}).get(art)
    rb = attack_bonus(u, rank) if rank else 0
    rb = 0 if rb == "narrative" else int(rb)
    return modifier(u, value) + rb, f"{attr} {value} → {modifier(u, value):+d} · {art_name(u, art, ch)}={rank or '—'} → {rb:+d}"


def training_unit(u: Universe) -> tuple[int, int]:
    """(dias, horas de cena) de uma rolagem do relógio: a semana de 20 h, ou a unidade do universo (#training_clock.unit_days)."""
    tc = u.rules("progression")["training_clock"]
    return int(tc.get("unit_days", 7)), int(tc.get("hours_per_unit", tc["hours_per_week"]))


def training_yield(u: Universe, ch: dict, from_day: int, weeks: int, tutor: bool = False) -> tuple[list[float], list[str]]:
    """Fator da folga positiva em cada semana a partir de ``from_day`` (rules/progression.json#multipliers, clock_factor):
    vale quando a origem, o traço, a fase da vida naquela semana e o tutor (ou a ficha autodidata) batem; fatores que valem
    se multiplicam."""
    prog = u.rules("progression")
    prof = ch.get("profile") or {}
    own = [t for t in (ch.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)]
    traits = {t.get("id") for t in own}
    taught = tutor or any(trait_mechanics(u, t).get("self_taught") for t in own)
    factors, notes = [1.0] * weeks, []
    for key, m in (prog.get("multipliers") or {}).items():
        if not isinstance(m, dict) or not m.get("clock_factor"):
            continue
        if ("origin" in m and m["origin"] != prof.get("origin")) or ("trait" in m and m["trait"] not in traits) \
                or (m.get("tutor") and not taught):
            continue
        hits = [True] * weeks
        if m.get("phase"):
            if not prof.get("birth"):
                raise EngineError("TRAINING_AGE", f"{ch.get('id')}: {key} depende da idade, e a ficha não tem profile.birth")
            spans = [prog["life_phases"][p]["ages"] for p in (m["phase"] if isinstance(m["phase"], list) else [m["phase"]])]
            ages = [age_years(u.calendar(), prof["birth"], from_day + training_unit(u)[0] * w) for w in range(weeks)]
            hits = [any(lo <= a < (hi if hi is not None else math.inf) for lo, hi in spans) for a in ages]
        if any(hits):
            why = f"{key}{'' if not m.get('tutor') or tutor else ', autodidata'}"
            notes.append(f"folga ×{m['clock_factor']:g} ({why}{'' if all(hits) else f', {sum(hits)} de {weeks} semanas'})"
                         .replace(".", ","))
        factors = [f * float(m["clock_factor"]) if h else f for f, h in zip(factors, hits)]
    return factors, notes


def training_weeks_due(u: Universe, ch: dict) -> list[tuple[str, int, int]]:
    """(arte, semanas devidas, horas de cena ainda não viradas semana) — rules/progression.json#training_clock.hours_rule."""
    per = training_unit(u)[1]
    out = []
    for art, t in (ch.get("training") or {}).items():
        if isinstance(t, dict):
            left = int(t.get("hours") or 0) - int((t.get("clock") or {}).get("hours_at", 0))
            if left >= per:
                out.append((art, left // per, left))
    return out


def daily_credit(units: float, carry: float = 0.0) -> tuple[int, float]:
    """Sucessos inteiros de ``units`` (sucessos × fator de #multipliers) mais a sobra de antes, e a nova sobra: o ×1,5 da
    alma do reencarnado não perde o meio sucesso, ele passa ao dia seguinte (decisão do autor de 2026-12-27)."""
    whole = int(units + carry + 1e-9)
    return whole, round(units + carry - whole, 6)


def training_advance(u: Universe, clock: dict | None, dice: list[int], mod: int, factors: list[float] | None = None) -> dict:
    """Relógio depois das semanas roladas: a folga soma (só a positiva leva o fator de #multipliers; falha desconta,
    piso 0) e o marco fecha no limiar."""
    tc = u.rules("progression")["training_clock"]
    prog, marcos, pend = (int((clock or {}).get(k, 0)) for k in ("progress", "marcos", "pendentes"))
    if tc.get("daily"):  # o dia de treino do universo (Naruto, P-08): sucesso = menor; margem ou natural = médio; N sucessos = médio
        dd, medios, carry = tc["daily"], int((clock or {}).get("medios", 0)), float((clock or {}).get("sobra", 0))
        for i, d in enumerate(dice):
            if d + mod < int(tc["dc"]) and d != int(dd["natural_medium"]):
                continue
            n, carry = daily_credit(factors[i] if factors else 1.0, carry)  # o fator de #multipliers multiplica o sucesso
            for _ in range(n):
                marcos, pend, prog = marcos + 1, pend + 1, prog + 1
                medios += int(d == int(dd["natural_medium"]) or d + mod >= int(tc["dc"]) + int(dd["margin_medium"]))
                if prog >= int(dd["successes_per_medium"]):
                    prog, medios = 0, medios + 1
        return {"progress": prog, "marcos": marcos, "pendentes": pend, "medios": medios, **({"sobra": carry} if carry else {})}
    for i, d in enumerate(dice):
        gain = d + mod - int(tc["dc"])
        prog = max(0, prog + (int(gain * factors[i]) if factors and gain > 0 else gain))  # fator ×1,5: a fração cai
        if prog >= int(tc["threshold_base"]) * (marcos + 1) ** int(tc["threshold_power"]):
            prog, marcos, pend = 0, marcos + 1, pend + 1
    return {"progress": prog, "marcos": marcos, "pendentes": pend}


def form_of(u: Universe, ch: dict | None) -> tuple[dict | None, dict]:
    """(traço, mechanics.form) da forma em que ``ch`` está agora: a condição forma com source forma:<traço>
    (rules/combat.json#outside_powers.form)."""
    on = {str(x.get("source") or "").removeprefix("forma:") for x in (ch or {}).get("conditions") or []
          if isinstance(x, dict) and x.get("id") == "forma"}
    for t in ((ch or {}).get("abilities") or {}).get("traits") or []:
        if isinstance(t, dict) and t.get("id") in on and isinstance(trait_mechanics(u, t).get("form"), dict):
            return t, trait_mechanics(u, t)["form"]
    return None, {}


def speed_mult(u: Universe, ch: dict) -> tuple:
    """(multiplicador, AGI, faixas a mais, por quem) do deslocamento (rules/attributes.json#speed_by_band); multiplicador
    None = além da escala, 1 para quem corre como gente comum ou não tem AGI."""
    sb = u.rules("attributes").get("speed_by_band")
    if not sb or u.role("AGI") not in ((ch.get("stats") or {}).get("attributes") or {}):
        return 1, None, 0, None
    agi = effective_attribute(u, ch, "AGI")[0]
    ab = ch.get("abilities") or {}
    powers = [(t.get("name") or t.get("id"), trait_mechanics(u, t)) for t in ab.get("traits") or [] if isinstance(t, dict)]
    powers += [(p.get("name"), technique_mechanics(u, p)) for p in techniques(ch)]
    powers += [(p.get("name"), p.get("mechanics") or {}) for p in ab.get("heritage") or [] if isinstance(p, dict)]
    form_t, form = form_of(u, ch)
    if form_t:  # as asas valem só na forma (rules/combat.json#outside_powers.form)
        powers.append((f"{form_t.get('name')} ({form.get('name') or 'forma'})", form))
    up, by = max(((int(m.get("speed_band") or 0), name) for name, m in powers), default=(0, None), key=lambda x: x[0])
    mults, more = sb["multipliers"], sb.get("beyond_mult")
    mult = mults[min(band_index(u, agi) + max(up, 0), len(mults) - 1)]
    if mult is None and more:  # o universo em que o atributo passa de 40 dá número ao que vem depois (o Jogador do SL)
        mult = max(m for m in mults if m) + more["add"] * max(0, agi - more["from"]) / more["per"]
    return mult, agi, up, by


def speed(u: Universe, ch: dict) -> str | None:
    """Deslocamento pela faixa da AGI efetiva, subida pelo maior mechanics.speed_band de traço, técnica ou poder herdado
    (rules/attributes.json#speed_by_band); None para quem corre como gente comum."""
    mult, agi, up, by = speed_mult(u, ch)
    sb = u.rules("attributes").get("speed_by_band")
    if mult == 1:
        return None
    via = f" (AGI {agi}" + (f", +{up} faixa por {by})" if up > 0 else ")")
    if mult is None:
        return f"deslocamento: {sb['beyond']}{via}"
    return (f"deslocamento {mult:g}× (≈ {sb['base_run_m_s'] * mult:g} m/s)".replace(".", ",")) + via


def scale_ruler(u: Universe, ch: dict) -> list[str]:
    """Régua do personagem para a prosa (SM §6 impacto cotidiano; SM §35 narrar no rank da ficha, nunca abaixo):
    o atributo efetivo com impacto cotidiano, no uso casual, e o rank das artes, no uso a sério."""
    by_impact: dict[tuple, list[str]] = {}
    for attr in u.attributes:
        if attr not in (ch.get("stats") or {}).get("attributes", {}):
            continue
        value, notes = effective_attribute(u, ch, attr)
        band, impact = attribute_band(u, value, attr)
        if impact:
            by_impact.setdefault((band, impact, value), []).append(f"{attr} {value}{' (' + ', '.join(notes) + ')' if notes else ''}")
    lines = [f"{' · '.join(names)} → {band}: {impact}" for (band, impact, _), names in sorted(by_impact.items(), key=lambda kv: -kv[0][2])]
    if speed(u, ch):
        lines.append(speed(u, ch))
    ab = ch.get("abilities") or {}
    arts = dict(ab.get("disciplines") or {})
    if (ab.get("sword") or {}).get("rank"):
        arts["espada"] = ab["sword"]["rank"]
    ranks = u.rules("ranks")
    scale = ranks.get("impact_scale") or {}
    order = ranks.get("order") or []
    by_rank: dict[str, list[str]] = {}
    for art, rank in arts.items():
        rank = real_rank(u, ch, rank, "disciplines" if art != "espada" else "attributes")  # o rank que o attack e o cast usam: a régua dizia E com a espada NAC (ensaio da leva 281)
        if rank in scale:
            by_rank.setdefault(rank, []).append(art)
    serious = [f"{rank} ({', '.join(art_name(u, n, ch) for n in names)}) → {scale[rank]}" for rank, names in sorted(by_rank.items(), key=lambda kv: -order.index(kv[0]) if kv[0] in order else 0)[:2]]
    if serious:
        lines.append("a sério: " + " · ".join(serious))
    school = (ab.get("sword") or {}).get("school")
    mech = ((u.rules("swordsmanship").get("schools") or {}).get(school) or {}).get("mechanics", {}) if school else {}
    if mech.get("unarmed_as_weapon") and arts.get("espada"):
        lines.append(f"o corpo é arma (escola {school}): golpe desarmado a sério na escala da {art_name(u, 'espada', ch)} {arts['espada']}, não na do atributo")
    # o menu nasce olhando a régua: sem estas linhas o GM tratou a barreira como trava e pôs arma na mão de quem luta sem (achado klein_caelwyn T000190–T000192)
    style = (ch.get("profile") or {}).get("combat_style")
    if style:
        lines.append(f"estilo de luta (do jogador; o menu respeita): {style}")
    for t in ab.get("traits") or []:
        disc = isinstance(t, dict) and (t.get("mechanics") or {}).get("always_on_barrier")
        if disc:
            rule = ((u.rules("origins").get("origins") or {}).get("heritage") or {}).get("body_and_barrier") or {}
            outgoing = (rule.get("always_on_barrier") or {}).get("outgoing", "só para o que entra")
            lines.append(f"barreira sempre ligada — {t.get('name') or t.get('id')} ({disc} {arts.get(disc, 'sem rank')}): {outgoing}"
                         + (f"; cobre o aliado que escolher no local: attack --target <aliado> --cupula {ch.get('id')}, sem reação"
                            if trait_mechanics(u, t).get("barrier_over_others") else ""))
    return lines


def carry_capacity_kg(u: Universe, strength: int) -> float:
    rule = u.rules("attributes")["derived"]["carry_capacity_kg"]
    return float(strength) * float(rule["kg_per_point"])


GOLD_TABLES = (("acquisitions_gold", "imoveis", "SM §25"), ("business.investment_gold", "negocio", "SM §26"))


def price_entry(u: Universe, item: str) -> dict | None:
    """Entrada de preço em cobres: rules/economy.json#items, ou as tabelas em Ouros de aquisições (SM §25) e
    investimento em negócio (SM §26), convertidas pela moeda ouro_asura. Base = meio da faixa (ou o piso, sem teto)."""
    econ = u.rules("economy")
    entry = (econ.get("items") or {}).get(item)
    if entry is not None and "base" in entry:
        return {**entry, "table": f"items.{item}"}
    if item.startswith("aluguel_"):  # por mês, pela regra do economy.json#rent (recado nº 25, autor 2026-11-06)
        home = price_entry(u, item[len("aluguel_"):])
        rate = rent_rate(u, item[len("aluguel_"):]) if home and home.get("category") == "imoveis" else None
        if rate is None:
            return None
        lo, hi = (round(v * rate / 12) if v is not None else None for v in home["range"])
        return {"category": "imoveis", "range": [lo, hi], "base": round(home["base"] * rate / 12), "table": f"rent ({home['table']})",
                "per_month": True, "rate": rate, "advance_months": int((econ.get("rent") or {}).get("advance_months", 1))}
    coin = (econ.get("coins") or {}).get("ouro_asura")  # o universo sem a moeda das tabelas em Ouros não tem essas tabelas
    if not coin:
        return None
    gold = int(coin["copper"])
    for path, category, source in GOLD_TABLES:
        node = econ
        for key in path.split("."):
            node = node.get(key, {})
        rng = node.get(item)
        # só faixa em Ouros inteiros é bem: o maintenance_per_year ([0.05, 0.1]) mora no mesmo nó
        if isinstance(rng, list) and len(rng) == 2 and all(isinstance(v, int) or v is None for v in rng):
            lo = int(rng[0]) * gold
            hi = int(rng[1]) * gold if rng[1] is not None else None
            if item in (node.get("not_for_sale") or []):
                raise EngineError("NOT_FOR_SALE", f"{item} não está à venda: {node.get('note', 'adquirir é evento político')} ({source})")
            return {"category": category, "range": [lo, hi], "base": (lo + hi) // 2 if hi else lo, "table": f"{path}.{item}"}
    return None


def rent_rate(u: Universe, home: str) -> float | None:
    """Taxa ao ano do aluguel de um imóvel (economy.json#rent): maior nas casas pequenas."""
    rent = u.rules("economy").get("rent") or {}
    if not rent:
        return None
    return float(rent["per_year_small"] if home in (rent.get("small") or []) else rent["per_year"])


def price(u: Universe, item: str, region_kinds: list[str] | None = None, conditions: list[dict] | None = None) -> int:
    """Preço em cobres. Entradas: item, região e condições. NUNCA o PC."""
    econ = u.rules("economy")
    entry = price_entry(u, item)
    if entry is None:
        raise EngineError("UNKNOWN_ITEM", f"item sem preço de tabela: {item}")
    value = float(entry["base"])
    mods = econ.get("regional_modifiers", {})
    category = entry.get("category", item)
    for kind in region_kinds or []:
        table = mods.get(kind, {})
        if category in table:
            value *= float(table[category])
    for cond in conditions or []:
        mult = cond.get("price_modifiers", {}).get(category)
        if mult:
            value *= float(mult)
    return max(0, round(value))


def fauna_band(u: Universe, location_chain: list[str], local_bands: dict[str, list] | None = None) -> tuple[str | None, str | None, str | None]:
    """(min, max, de_onde) da primeira localização da cadeia com faixa declarada."""
    bands = u.rules("fauna")["bands"]
    for loc in location_chain:
        pair = band_pair(u, (local_bands or {}).get(loc))
        if pair:
            return *pair, loc
        if loc in bands:
            b = bands[loc]
            return b.get("min"), b.get("max"), loc
    return None, None, None


def band_pair(u: Universe, band) -> tuple[str, str] | None:
    """(min, max) da fauna_band de um lugar, em lista ["D", "S"] ou no formato de rules/fauna.json#bands ({"min", "max"});
    None se malformada (o validate recusa: FAUNA_BAND_FORMAT; achado dante_silbern T000039)."""
    lo, hi = (band.get("min"), band.get("max")) if isinstance(band, dict) else \
        tuple(band) if isinstance(band, (list, tuple)) and len(band) == 2 else (None, None)
    order = u.rules("fauna")["rank_order"]
    return (lo, hi) if lo in order and hi in order and order.index(lo) <= order.index(hi) else None


def fauna_rank_index(u: Universe, rank: str) -> int:
    order = u.rules("fauna")["rank_order"]
    return order.index(rank) + 1


def mystery_rules(u: Universe) -> dict:
    return u.rules("checks").get("mystery") or {}


def oracle_rules(u: Universe) -> dict:
    rules = u.rules("checks").get("oracle")
    if not rules or not rules.get("likelihoods"):
        raise EngineError("NO_ORACLE_TABLE", "rules/checks.json sem 'oracle.likelihoods'")
    return rules


def oracle_chance(u: Universe, likelihood: str) -> int:
    rules = oracle_rules(u)
    if likelihood in (rules.get("no_dice") or {}):  # quase garantido é fato: o GM decide sem dado (checks.json#oracle.no_dice)
        raise EngineError("ORACLE_CERTAIN", f"'{likelihood}' não vai ao dado: {rules['no_dice'][likelihood]}")
    table = rules["likelihoods"]
    if likelihood not in table:
        raise EngineError("BAD_LIKELIHOOD", f"probabilidade desconhecida: {likelihood} ({', '.join(table)})")
    return int(table[likelihood])


def oracle_names(u: Universe, characters: dict) -> set[str]:
    """Palavras dos nomes dos personagens registrados, para a trava de escolha (checks.json#oracle.choice_verbs)."""
    skip = set(oracle_rules(u).get("choice_name_skip", []))
    return {w for ch in characters.values() for w in fold((ch.get("profile") or {}).get("name") or "").split()
            if len(w) > 2 and w not in skip}


def asks_pc_taste(question: str, taste_words: list[str], pc_words: set[str]) -> str | None:
    """O trecho da pergunta que pede ao oráculo o corpo do gosto do PC (achado giraud_ashton T000049): 'gosto dele' ou 'gosto
    do <nome do PC>', ou as palavras do profile.desire.taste_words (todas, até duas; singular ou plural)."""
    toks = [fold(t) for t in re.findall(r"[a-zà-ÿ]+", (question or "").lower())]
    for i, t in enumerate(toks[:-1]):
        n = 2 if toks[i + 1] in ("do", "de") and i + 2 < len(toks) else 1
        if t == "gosto" and (toks[i + n] == "dele" or toks[i + n] in pc_words):
            return " ".join(toks[i:i + n + 1])
    stems = {w.removesuffix("s") for w in toks}
    hit = [w for w in taste_words if all(fold(p).removesuffix("s") in stems for p in str(w).split())]
    return ", ".join(hit) if hit and len(hit) >= min(2, len(taste_words)) else None


def oracle_misuse(u: Universe, question: str, why: str | None, names: set[str] = frozenset(),
                  taste: tuple = ((), frozenset())) -> tuple[str, str] | None:
    """O oráculo responde fato do mundo, com o porquê da faixa gravado; capacidade de quem age é teste (checks.json#oracle).
    ``taste``: (profile.desire.taste_words, palavras do nome do PC), para o ORACLE_IS_DESIRE.
    ponytail: lista de palavras de tentativa; o que fica fora dela passa (checks.json#oracle.known_gaps)."""
    rules = oracle_rules(u)
    if len((why or "").strip()) < int(rules.get("why_min_chars", 12)):
        return "ORACLE_WHY", f"oráculo sem o porquê da faixa (--why): {rules.get('why_rule', '')}"
    if hit := asks_pc_taste(question, *taste):
        return "ORACLE_IS_DESIRE", (f"'{hit}': o corpo do gosto do PC e o desejo de alguém por ele não são fato do oráculo. São o 💗 "
                                    f"e o 💞 da ficha, que o engine rola sozinho no turn add create da pessoa (ou do esboço "
                                    f"que sai do stub); rolar aqui e de novo na ficha desmente o evento (rules/social.json"
                                    f"#pc_desire). Ao oráculo vai só quem está ali ('há mulher na porta da casa de jogo?'); "
                                    f"quem vem à cena ganha ficha e o dado diz o resto")
    folded = " ".join(re.findall(r"[a-z]+", fold(question or "").lower()))
    if hit := next((w for w in rules.get("reaction_words", []) if re.search(rf"\b{re.escape(w)}\b", folded)), None):
        return "ORACLE_IS_REACTION", (f"'{hit}': a reação de alguém ao PC (abordar, puxar conversa, flertar) não é fato do oráculo. "
                                      f"Gente na rua onde a demografia sustenta (cidade, rua de bar, mercado) existe sem dado: a "
                                      f"hora muda o quanto, não o se, e o porquê não desmente a cena já narrada. Ao oráculo vai só "
                                      f"o específico, como provavel ('a que passa é uma mulher sozinha?'); quem vem à cena ganha "
                                      f"ficha e o interesse dela sai pelo "
                                      f"engine com o CAR do PC (o 💞 do degrau, rules/social.json#npc_sheet.ladder), ou a decisão pelo papel NPC "
                                      f"(rpg-npc-act) (rules/checks.json#oracle.reaction_note)")
    skip = "|".join(map(re.escape, rules.get("intimate_not_before", [])))
    if hit := next((w for w in rules.get("intimate_words", []) if re.search(
            rf"\b{re.escape(w)}\b" + (rf"(?!\s+(?:{skip})\b)" if skip else ""), folded)), None):
        return "ORACLE_IS_INTIMATE", (f"'{hit}': como alguém goza (ritmo, um orgasmo ou vários, sensibilidade) não é fato do "
                                      f"oráculo. É o profile.intimate da ficha, que você escreve pela libido, pelo jeito e "
                                      f"pela vida dela, sem desmentir o que a ficha e as cenas já disseram; sem ficha, crie a "
                                      f"pessoa antes da cena (rules/social.json#npc_sheet; "
                                      f"rules/checks.json#oracle.intimate_note)")
    for rb in rules.get("ruled_by", []):  # o que o universo responde por tabela (leva 270, DEV-20261202-SL-30)
        # a pergunta perde o acento no fold; a palavra também (a 'pedra de essência' da leva 300 nunca casava; leva 305)
        if hit := next((w for w in rb["words"] if re.search(rf"\b{re.escape(fold(w))}\b", folded)), None):
            return "ORACLE_IS_RULE", (f"'{hit}': {rb['what']} não é fato do oráculo: sai da tabela ({rb['rule']}). Ao oráculo vai "
                                      f"só o que a tabela não diz (a empresa existe? é listada?)")
    words, if_verb = set(rules.get("ability_words", [])), set(rules.get("ability_words_if_verb", []))
    articles = set(rules.get("articles", []))
    refl = rules.get("reflexive_not_ability") or {}
    pronouns, refl_words = set(refl.get("pronouns", [])), set(refl.get("words", []))
    toks = re.findall(r"[a-zà-ÿ]+", (question or "").lower())

    def ability(i: int, w: str) -> bool:
        if w in refl_words and ((i > 0 and toks[i - 1] in pronouns) or (i + 1 < len(toks) and toks[i + 1] in pronouns)):
            return False  # "se encontram" (reúnem-se), "acha-se" (está): fato do mundo
        return w in words or (w in if_verb and (i == 0 or toks[i - 1] not in articles))

    coins = "|".join(map(re.escape, rules.get("price_words", [])))
    price = coins and re.search(rf"\d[\d.,]*\s*(?:mil\s+)?(?:de\s+)?(?:{coins})\b", (question or "").lower())
    if price:  # recado nº 9 (dante_silbern T000031): o SIM a 70% cravou a recompensa
        return "ORACLE_IS_PRICE", (f"'{price.group(0)}': valor não é fato que o oráculo crava. Sai da tabela (rules/economy.json: "
                                   f"quest_rewards, items, price_rules), rolado na faixa, ou de quem cobra (rpg-npc-act). Ao oráculo "
                                   f"vai só se existe ('há pedido deste rank hoje?'; rules/guild.json#quest_card)")
    hit = next((w for i, w in enumerate(toks) if ability(i, w)), None)
    if hit:
        return "ORACLE_IS_CHECK", (f"'{hit}' pergunta se alguém CONSEGUE ou DECIDE algo: é teste com a ficha de quem age (check, "
                                   f"com a regra de escala; dois sem ficha e sem o PC agir: rules/checks.json#contests.extras) — ou, "
                                   f"se é o que um NPC pensa, quer ou aceita, decisão do NPC (rpg-npc-act). "
                                   f"Pergunte ao oráculo só o fato do mundo, sem o verbo de perceber ou conseguir ('há "
                                   f"criados no pátio?', não 'há criados que veem o treino?') e role a descoberta à parte "
                                   f"(gm/oracle.md)")
    who = next((w for w in toks if fold(w) in names), None)
    verb = next((w for w in toks if w in set(rules.get("choice_verbs", []))), None) if who else None
    if verb:
        return "ORACLE_IS_CHOICE", (f"'{who}' + '{verb}': é escolha de quem age, não fato do mundo — de NPC, papel NPC (rpg-npc-act), "
                                    f"pelo que ele sabe e quer; do PC, o jogador decide. Ao oráculo vai o fato: onde ele está, a "
                                    f"rotina fora de cena, o que sabe ou viu (gm/oracle.md, 'NPC: fato ou escolha?')")
    return None


def oracle_answer(u: Universe, chance: int, value: int, frac: int | None = None) -> str:
    """SIM/NÃO; extremos = excepcional; perto do limite (margin_band) = 'SIM, mas' / 'NÃO, mas' (checks.json#oracle).
    ``frac``: a fração do excepcional de uma regra que a troca."""
    rules = oracle_rules(u)
    frac, band = int(frac or rules.get("exceptional_fraction", 5)), int(rules.get("margin_band", 0))
    if value <= chance:
        if value <= max(1, chance // frac):
            return "SIM (excepcional)"
        return "SIM, mas" if value > chance - band else "SIM"
    if value > 100 - max(1, (100 - chance) // frac):
        return "NÃO (excepcional)"
    return "NÃO, mas" if value <= chance + band else "NÃO"


def race_words(u: Universe, race_id: str) -> list[str]:
    """Como a prosa diz a raça: o nome (e o parêntese dele) e os aliases (rules/races.json#races.<id>; recado nº 19)."""
    race = u.race(race_id) or {}
    name = str(race.get("name") or "")
    words = [w.strip() for w in re.split(r"[()]", name) if w.strip()] + list(race.get("aliases") or [])
    return list(dict.fromkeys(w.lower() for w in words))


def race_said(u: Universe, race_id: str, text: str) -> bool:
    """A prosa diz a raça (palavra inteira; 'meio-daemon' não diz 'daemon'). As linhas 💗/🎲/⚙️ são mecânica, não cena."""
    prose = "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith(("💗", "🎲", "⚙️")))
    return any(re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", prose, re.I) for w in race_words(u, race_id))


def kin_of_pc(u: Universe, character: dict) -> str | None:
    """O parentesco próximo com o PC (rules/social.json#kinship): mãe, irmã, tia, prima de 1º grau… não têm romance com ele,
    nem dado de gosto ou interesse; com os outros, sim. None: não é parente próximo, ou o autor liberou (kin_romance)."""
    prof = character.get("profile") or {}
    kin = prof.get("kin_of_pc")
    close = (u.rules("social").get("kinship") or {}).get("close") or []
    return kin if kin in close and not prof.get("kin_romance") else None


def romance_eligible(u: Universe, character: dict, age: int | None) -> tuple[bool, str]:
    """Política de conteúdo: só adultos, de corpo adulto, de raça sem aparência infantil."""
    profile = character.get("profile", {})
    race = u.race(profile.get("race", "")) or {}
    if race.get("childlike_appearance"):
        return False, f"raça {profile.get('race')} tem aparência infantil (policies/content.md)"
    if profile.get("physically_adult") is False:
        return False, "corpo não adulto"
    if age is None:
        return False, "idade desconhecida"
    if age < u.content_adult_age():
        return False, f"idade {age} < {u.content_adult_age()}"
    return True, "ok"
