"""Conjuração com procedência (SM §15–§18, §34).

O GM declara a INTENÇÃO (disciplina, rank do feitiço, sobrecarga, canto);
o engine lê o rank e a mana da ficha e as tabelas de ``rules/`` e devolve o
custo, o rank efetivo e o dano — o mesmo princípio do ``check``: o número
vem da ficha e da tabela, nunca do agente. Com ``turn``, grava o registro em
``turn.casts`` e a operação de mana em ``state_changes``; o ``apply`` confere
que o custo bate com a recomputação.

Leitura do SM codificada aqui (o que é número fica em rules/):
- só se conjura feitiço de rank ≤ ao da disciplina na ficha (SM §15);
- custo = custo do rank × sobrecarga (SM §18);
- efeito da sobrecarga: ×2 = +75 %, ×3 = +150 %, ×5 = 1 rank acima, e cada ×10
  a mais = +1 rank (×50 = +2, ×500 = +3: "cada rank é ~uma ordem de grandeza", SM
  §35; "sem limite além do próprio tanque", SM §18); ×10+ é evento narrativo;
- Física Aplicada (SM 5-A, o MÉTODO do Reencarnado): declarar o princípio físico
  dá +1 rank efetivo, como o canto ritual; só a ficha de origem reencarnada;
- Canto de Amplificação só amplifica quem domina a disciplina EM SILÊNCIO
  (SM §17): nome +10 %, curto +50 %, pleno = sobrecarga ×3 sem pagar a mana
  extra (multiplica com a sobrecarga paga), ritual = +1 rank efetivo;
- mana a 0 = desmaio (SM §18);
- Herança (SM XI-5): ``release`` usa um poder herdado no estágio pedido, até o
  DESTRAVADO na ficha — custo × ``cost_multiplier``, efeito ×
  ``effect_multiplier``, +``rank_bonus`` (rules/origins.json#heritage); com
  liberação, a sobrecarga para em ×10 (teto de cena).
- redutor de custo da Herança: traço com ``mechanics.heritage_cost_multiplier``
  (0 < m ≤ 1) multiplica o custo de feitiços na disciplina de um poder
  herdado, com ou sem liberação; arredonda para cima, mínimo 1
  (rules/origins.json#heritage.cost_reduction).
"""

from __future__ import annotations

import math

from . import rules as R
from .campaign import Campaign
from .errors import EngineError

CHANTS = ("nome", "curto", "pleno", "ritual")
RELEASES = ("contida", "inicial", "total")
CHANT_POTENCY = {"nome": 1.10, "curto": 1.50}


def silent_ranks(ch: dict) -> dict[str, str | None]:
    """Disciplinas que o personagem conjura em silêncio. Aceita 'agua' (todos os ranks dominados) ou 'agua:avancado'."""
    out: dict[str, str | None] = {}
    for item in (ch.get("abilities") or {}).get("silent_casting", []) or []:
        disc, _, rank = str(item).partition(":")
        out[disc] = rank or None
    return out


def overcharge_effect(oc: float) -> tuple[float, int, bool]:
    """(multiplicador de potência, ranks a mais, evento narrativo?) para a sobrecarga EFETIVA.
    ×5 = +1 rank e cada ×10 a mais = +1 (×50 = +2, ×500 = +3): rank é ordem de grandeza (SM §35)."""
    if oc >= 5:
        return 1.0, len(str(int(oc) // 5)), oc >= 10
    if oc >= 3:
        return 2.5, 0, False
    if oc >= 2:
        return 1.75, 0, False
    return 1.0, 0, False


def heritage_power(ch: dict, discipline: str) -> dict | None:
    """Poder herdado (abilities.heritage) que se expressa nesta disciplina."""
    for p in (ch.get("abilities") or {}).get("heritage", []) or []:
        if isinstance(p, dict) and p.get("discipline") == discipline:
            return p
    return None


def heritage_cost_multiplier(c: Campaign, ch: dict) -> tuple[float, str | None]:
    """Menor ``mechanics.heritage_cost_multiplier`` entre os traços (1.0 sem nenhum) e o id do traço que o deu."""
    best, source = 1.0, None
    for t in (ch.get("abilities") or {}).get("traits", []) or []:
        if not isinstance(t, dict):
            continue
        m = R.trait_mechanics(c.universe, t).get("heritage_cost_multiplier")
        if m is None:
            continue
        if isinstance(m, bool) or not isinstance(m, (int, float)) or not 0 < m <= 1:
            raise EngineError("BAD_COST_MULTIPLIER", f"traço {t.get('id')}: heritage_cost_multiplier {m!r} fora de (0, 1] "
                                                     f"(rules/origins.json#heritage.cost_reduction)")
        if m < best:
            best, source = float(m), t.get("id")
    return best, source


def plan_cast(c: Campaign, caster: str, discipline: str, spell_rank: str, *, overcharge: int = 1,
              chant: str | None = None, silent: bool = False, release: str | None = None, metodo: str | None = None) -> dict:
    u = c.universe
    ch = c.character(caster)
    if ch is None:
        raise EngineError("REF", f"conjurador inexistente: {caster}")
    if ch.get("stub"):
        raise EngineError("STUB_SHEET", f"{caster} é esboço: complete aparência e atributos antes de conjurar (docs/state_format.md)")
    if overcharge not in (1, 2, 3, 5) and overcharge < 10:
        raise EngineError("BAD_OVERCHARGE", "sobrecarga válida: 1, 2, 3, 5 ou 10+ (SM §18)")
    if chant is not None and chant not in CHANTS:
        raise EngineError("BAD_CHANT", f"canto válido: {', '.join(CHANTS)} (SM §17)")
    u.rank_index(spell_rank)
    disc_rank = ((ch.get("abilities") or {}).get("disciplines") or {}).get(discipline)
    if disc_rank is None or u.rank_index(disc_rank) < u.rank_index(spell_rank):
        raise EngineError("RANK_TOO_LOW", f"{caster} tem {discipline}={disc_rank or '—'}; não conjura feitiço {spell_rank} (SM §15)")

    silents = silent_ranks(ch)
    can_silent = discipline in silents and (silents[discipline] is None or u.rank_index(silents[discipline]) >= u.rank_index(spell_rank))
    if silent and not can_silent:
        raise EngineError("SILENT_NOT_AVAILABLE", f"{caster} não conjura {discipline} {spell_rank} em silêncio (abilities.silent_casting; SM §17)")
    amplifies = chant is not None and can_silent and not silent
    if silent and chant:
        raise EngineError("BAD_CHANT", "silencioso e canto são excludentes: escolha um")

    conds = u.rules("combat").get("conditions", {})
    for cond in ch.get("conditions", []) or []:
        blocks = set((conds.get(cond.get("id")) or {}).get("blocks", [])) if isinstance(cond, dict) else set()
        if ("release" in blocks and release in ("inicial", "total")) or ("overcharge" in blocks and overcharge > 1):
            raise EngineError("EXHAUSTED", f"{caster} está '{cond['id']}': sem liberação nem sobrecarga até se recuperar "
                                           f"(rules/combat.json#conditions; SM XI-5)")
    stage = {}
    if release is not None:
        her = u.rules("origins")["origins"]["heritage"]
        if release not in RELEASES:
            raise EngineError("BAD_RELEASE", f"estágio de liberação válido: {', '.join(RELEASES)} (SM XI-5)")
        power = heritage_power(ch, discipline)
        if power is None:
            raise EngineError("RELEASE_LOCKED", f"{caster} não tem poder herdado em {discipline} (abilities.heritage; SM XI-5)")
        if RELEASES.index(release) > RELEASES.index(power.get("stage", "contida")):
            raise EngineError("RELEASE_LOCKED", f"{power.get('name')}: estágio destravado é '{power.get('stage')}', não '{release}' "
                                                f"(destrave por marco, rules/origins.json#heritage.release_stages)")
        if overcharge > int(her.get("max_overcharge_with_release", 10)):
            raise EngineError("BAD_OVERCHARGE", f"com liberação a sobrecarga para em ×{her.get('max_overcharge_with_release', 10)}: "
                                                f"teto absoluto de cena (SM XI-5)")
        stage = her["release_stages"][release]

    base = int(u.rules("ranks")["mana_cost"][spell_rank])
    cost = raw_cost = base * int(overcharge) * int(stage.get("cost_multiplier", 1))
    reducer, reducer_src = heritage_cost_multiplier(c, ch) if heritage_power(ch, discipline) else (1.0, None)
    if reducer_src:
        cost = max(1, math.ceil(cost * reducer))
    effective_oc = overcharge * (3 if amplifies and chant == "pleno" else 1)
    potency, extra_ranks, narrative = overcharge_effect(effective_oc)
    if amplifies and chant in CHANT_POTENCY:
        potency *= CHANT_POTENCY[chant]
    if amplifies and chant == "ritual":
        extra_ranks += 1
    if metodo is not None:
        if not str(metodo).strip():
            raise EngineError("METHOD_EMPTY", "Física Aplicada: diga o princípio físico (ex.: 'mais oxigênio, chama azul')")
        if (ch.get("profile") or {}).get("origin") != "reincarnated":
            raise EngineError("METHOD_NOT_REINCARNATED", f"{caster} não é o Reencarnado: o método de outro mundo é dele só (SM 5-A, erro 31)")
        extra_ranks += 1
    potency *= float(stage.get("effect_multiplier", 1))
    extra_ranks += int(stage.get("rank_bonus", 0))
    order = u.ranks
    eff_index = min(len(order) - 1, order.index(spell_rank) + extra_ranks)
    effective_rank = order[eff_index]
    damage = u.rules("ranks")["spell_damage"].get(effective_rank)
    if narrative:
        damage = "narrative"

    mana = (ch.get("stats") or {}).get("mana") or {}
    current = int(mana.get("current", 0))
    if cost > current:
        raise EngineError("MANA_INSUFFICIENT", f"custo {cost} > mana atual {current} (SM §18)")
    after = current - cost
    mode = "silenciosa" if silent else (f"canto de amplificação ({chant})" if amplifies
                                         else "encantamento (anuncia; interrompível: CON CD 10 + dano)")
    warnings = []
    if after == 0:
        warnings.append("mana a 0 = desmaio imediato, horas inconsciente (SM §18)")
    elif after < 0.25 * int(mana.get("max", current) or 1):
        warnings.append("mana abaixo de 25%: condição EXAUSTO (desvantagem em tudo, SM §34)")
    if chant and not can_silent:
        warnings.append("quem não domina a disciplina em silêncio encanta por necessidade: o canto não amplifica (SM §17)")
    if stage.get("exhaustion_condition"):
        warnings.append(f"liberação total: grave a condição '{stage['exhaustion_condition']}' no caster neste turno "
                        f"(horas de vulnerabilidade real, SM XI-5)")
    if stage.get("witnesses_fame"):
        warnings.append("liberação visível: testemunhas = fama de anomalia (world/fame.json no mesmo turno, SM XI-5)")

    rec = {"caster": caster, "discipline": discipline, "spell_rank": spell_rank, "caster_rank": disc_rank,
           "overcharge": overcharge, "chant": chant, "silent": silent, "amplifies": amplifies,
           "cost": cost, "mana_before": current, "mana_after": after,
           "effective_rank": effective_rank, "potency_multiplier": round(potency, 3), "damage": damage,
           "narrative_event": narrative, "mode": mode}
    if release is not None:
        rec["release"] = release
        rec["heritage_power"] = heritage_power(ch, discipline).get("name")
    if metodo is not None:
        rec["metodo"] = str(metodo).strip()
    prov = [f"{discipline}={disc_rank} (ficha {caster})",
            f"custo {base} (rules/ranks.json#mana_cost[{spell_rank}]) × sobrecarga {overcharge} = {base * int(overcharge)}",
            f"efeito: sobrecarga efetiva ×{effective_oc} → rank efetivo {effective_rank}, potência ×{round(potency, 2)} (rules/magic.json)"]
    if release is not None:
        prov.insert(1, f"liberação {release} de {rec['heritage_power']}: custo ×{stage.get('cost_multiplier', 1)}, "
                       f"efeito ×{stage.get('effect_multiplier', 1)}, +{stage.get('rank_bonus', 0)} rank "
                       f"(rules/origins.json#heritage.release_stages.{release})")
    if metodo is not None:
        prov.append(f"Física Aplicada: '{rec['metodo']}' → +1 rank efetivo (SM 5-A, o método; 1×/cena)")
    if reducer_src:
        prov.insert(3 if release is not None else 2,
                    f"{reducer_src}: custo herdado {raw_cost} × {reducer:g} → {cost} (rules/origins.json#heritage.cost_reduction)")
    if damage and damage != "narrative":
        prov.append(f"dano {damage} (rules/ranks.json#spell_damage[{effective_rank}])" + (f" × {round(potency, 2)}" if potency != 1 else ""))
    line = (f"✨ {discipline} {spell_rank}" + (f" ×{overcharge}" if overcharge > 1 else "") +
            (f" · liberação {release}" if release else "") + (f" · {mode}") +
            f" → custo {cost} mana ({current}→{after}) · rank efetivo {effective_rank}" +
            (f" · dano {damage}" if damage and damage != "narrative" else " · EVENTO NARRATIVO" if narrative else ""))
    return {"line": line, "provenance": "⚙️ " + " · ".join(prov), "cast": rec, "warnings": warnings}


def attach_cast(c: Campaign, turn: str, rec: dict) -> dict:
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa conjuração a turno proposto ({turn})")
    casts = data.setdefault("casts", [])
    rec = dict(rec)
    rec["id"] = f"c{len(casts) + 1}"
    casts.append(rec)
    data.setdefault("state_changes", []).append({
        "by": "rules", "op": "inc", "file": c.character_path(rec["caster"]), "path": "stats.mana.current",
        "value": -int(rec["cost"]), "reason": f"cast:{rec['id']}"})
    c.write_now(rel, data)
    return rec


def check_casts(c: Campaign, turn: dict, rep) -> None:
    """Chamado pelo apply: recomputa cada conjuração e exige o gasto de mana correspondente."""
    methods = [i for i, rec in enumerate(turn.get("casts", []) or []) if rec.get("metodo")]
    if len(methods) > 1:  # shortcut: limite por turno, não por cena (scene.json não tem id de cena); trocar quando ganhar
        rep.error("METHOD_ONCE", f"casts{methods}: Física Aplicada é 1×/cena (SM 5-A; rules/magic.json#applied_physics)")
    for i, rec in enumerate(turn.get("casts", []) or []):
        where = f"casts[{i}]"
        try:
            fresh = plan_cast(c, rec["caster"], rec["discipline"], rec["spell_rank"], overcharge=int(rec.get("overcharge", 1)),
                              chant=rec.get("chant"), silent=bool(rec.get("silent")), release=rec.get("release"),
                              metodo=rec.get("metodo"))["cast"]
        except EngineError as exc:
            rep.error(exc.code, f"{where}: {exc.message}")
            continue
        except (KeyError, TypeError, ValueError) as exc:
            rep.error("CAST_SCHEMA", f"{where}: registro incompleto ({exc})")
            continue
        for key in ("cost", "effective_rank", "damage"):
            if fresh[key] != rec.get(key):
                rep.error("CAST_MISMATCH", f"{where}: {key} declarado {rec.get(key)!r} ≠ {fresh[key]!r} pelas regras")
        spent = [op for op in turn.get("state_changes", []) or []
                 if op.get("file") == c.character_path(rec["caster"]) and op.get("path") == "stats.mana.current"
                 and op.get("op") == "inc" and op.get("reason") == f"cast:{rec.get('id')}"]
        if not spent or int(spent[0].get("value", 0)) != -int(fresh["cost"]):
            rep.error("CAST_MANA_NOT_SPENT", f"{where}: falta 'inc stats.mana.current {-fresh['cost']}' com reason cast:{rec.get('id')}")
