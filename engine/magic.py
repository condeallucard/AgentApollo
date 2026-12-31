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
- mana a 0 = rules/magic.json#depletion ou #depletion_bands do universo (MT: desmaio, SM §18);
- Herança (SM XI-5): ``release`` usa um poder herdado no estágio pedido, até o
  DESTRAVADO na ficha — custo × ``cost_multiplier``, efeito ×
  ``effect_multiplier``, +``rank_bonus`` (rules/origins.json#heritage); com
  liberação, a sobrecarga para em ×10 (teto de cena).
- redutor de custo da Herança: traço com ``mechanics.heritage_cost_multiplier``
  (0 < m ≤ 1) multiplica o custo de feitiços na disciplina de um poder
  herdado, com ou sem liberação; arredonda para cima, mínimo 1
  (rules/origins.json#heritage.cost_reduction).

Falar a magia (SM §14, rules/magic.json#speaking; decisões do autor de 2026-10-11):
- a FORMA vai ao registro (o DM sabe que feitiço saiu); a VELOCIDADE só é gravada;
- a POTÊNCIA é mana: ``route_cast`` usa o maior degrau de sobrecarga que cabe nela;
- o efeito pedido (``escala``) escolhe o feitiço no maior rank ≤ min(ficha, escala) e a menor
  sobrecarga que chega lá;
- quem conjura em silêncio encanta por padrão, e o encantamento completo do rank é o canto pleno
  (``amplification_chant.default_for_silent_casters``); silencioso é pedido do jogador;
- o último rank da escada só sai de conjurador desse rank (``effect_ceiling``, SM §17);
- magia mista ``agua+vento``: o mínimo de rank nos dois elementos e o teste de CON; falha = o
  feitiço não sai e custa a fração de mana da regra (``mixed_magic``).
"""

from __future__ import annotations

import math
import re

from . import rules as R
from .campaign import Campaign
from .errors import EngineError

CHANTS = ("nome", "curto", "pleno", "ritual")
RELEASES = ("contida", "inicial", "total")
CHANT_POTENCY = {"nome": 1.10, "curto": 1.50}
FAILED = ("failure", "critical_failure")
STEPS = (2, 3, 5, 10) + tuple(5 * 10 ** k for k in range(1, 8))  # onde o efeito da sobrecarga muda (overcharge_effect)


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


def signature_line(c: Campaign, p: dict) -> str | None:
    """🎨 escala · cor · som (· gesto · antes · impacto · depois) do poder herdado com assinatura (rules/origins.json#origins.heritage.signature): o detalhe
    num arquivo à parte é o passo que o GM pula na hora do golpe (recado nº 2 do Designer, 2026-10-31)."""
    sig = p.get("assinatura")
    if not isinstance(sig, dict):
        return None
    spec = R.heritage_rules(c.universe).get("signature")
    if not spec:
        return None
    keys = spec["fields"] + [k for k in spec.get("optional_fields") or [] if sig.get(k)]  # o gesto e as batidas, quando a mesa os gravou
    label = spec.get("labels") or {}
    return f"🎨 {p.get('name')}: " + " · ".join((f"{label[k]}: " if k in label else "") + str(sig.get(k)) for k in keys)


def named_signatures(c: Campaign, text: str, present: list) -> list[str]:
    """As 🎨 dos poderes de quem está em cena que o texto cita pelo nome exato da ficha, na ordem do texto; o nome mais
    longo vence o que ele contém (a Blut Vene Anhaben não traz a da Blut Vene)."""
    powers = [p for cid in present for p in ((c.character(cid) or {}).get("abilities") or {}).get("heritage") or []
              if isinstance(p, dict) and p.get("name") and isinstance(p.get("assinatura"), dict)]
    hits, rest = [], text or ""
    for p in sorted(powers, key=lambda p: -len(p["name"])):
        if p["name"] in rest:
            hits.append((text.find(p["name"]), signature_line(c, p)))
            rest = rest.replace(p["name"], "\0")
    return [line for _, line in sorted(hits)]


def _release_power(ch: dict, caster: str, discipline: str, name: str | None) -> dict:
    """Poder herdado que se libera: o estágio é do poder (SM XI-5). Com estágios diferentes na disciplina, --power diz
    qual."""
    cands = [p for p in (ch.get("abilities") or {}).get("heritage", []) or [] if isinstance(p, dict) and p.get("discipline") == discipline]
    if name is not None:
        cands = [p for p in cands if p.get("name") == name]
    if not cands:
        raise EngineError("RELEASE_LOCKED", f"{caster} não tem poder herdado {name + ' ' if name else ''}em {discipline} (abilities.heritage; SM XI-5)")
    if len({p.get("stage") for p in cands}) > 1:
        raise EngineError("HERITAGE_AMBIGUOUS", f"{discipline} tem poderes herdados em estágios diferentes: diga qual com --power "
                                              f"({', '.join(repr(p.get('name')) for p in cands)})")
    return cands[0]


def _used_power(ch: dict, caster: str, discipline: str, name: str | None) -> dict | None:
    """O poder herdado que o cast usa (magic.json#speaking.power). Na heranca, que só hospeda poderes herdados, o cast
    sempre é um deles: com mais de um, --power diz qual. Nas outras, o feitiço comum da disciplina não é o poder: só o
    --power o aponta (a klein tem os poderes em terra e barreira, ao lado da magia comum)."""
    cands = [p for p in (ch.get("abilities") or {}).get("heritage", []) or [] if isinstance(p, dict) and p.get("discipline") == discipline]
    if name is not None:
        hit = [p for p in cands if p.get("name") == name]
        if not hit:
            raise EngineError("HERITAGE_UNKNOWN", f"{caster} não tem poder herdado '{name}' em {discipline} "
                                                  f"({', '.join(repr(p.get('name')) for p in cands) or 'nenhum'}; abilities.heritage)")
        return hit[0]
    if discipline != R.ANCHOR_DISCIPLINE or not cands:
        return None
    if len(cands) > 1:
        raise EngineError("HERITAGE_AMBIGUOUS", f"{discipline} tem {len(cands)} poderes herdados: diga qual com --power \"<nome>\" "
                                              f"(magic.json#speaking.power; {', '.join(repr(p.get('name')) for p in cands)})")
    return cands[0]


def nature_cost(u, ch: dict, caster: str, discipline: str, ambiente: str | None) -> tuple[float, str | None]:
    """A natureza do jutsu no custo (leva 331; NARUTO RPG §12 e 12-3): na afinidade de nascença ×inside.cost, fora dela
    ×outside.cost; o ambiente favorável ou hostil multiplica de novo. Só o universo com rules/magic.json#affinity tem a
    chave; disciplina que não é natureza (kekkei genkai, medicina) não muda."""
    mr = u.rules("magic")
    aff = mr.get("affinity")
    if not aff or discipline not in set(aff["paper"].values()):
        if ambiente:
            raise EngineError("BAD_ARGS", f"--ambiente só para jutsu de natureza ({', '.join(sorted(set((aff or {}).get('paper', {}).values()))) or 'nenhuma neste universo'})")
        return 1.0, None
    born = ((ch.get("abilities") or {}).get("affinity")) or []
    if not born:
        raise EngineError("AFFINITY_MISSING", f"{caster}: a ficha não diz a natureza de nascença (abilities.affinity: [\"katon\"…], "
                                              f"o papel de chakra; rules/magic.json#affinity)")
    side = "inside" if discipline in born else "outside"
    mult, notes = float(aff[side]["cost"]), [f"{'afinidade' if side == 'inside' else 'fora da afinidade'} {aff[side]['cost']:g} (rules/magic.json#affinity)"]
    if ambiente:
        env = mr["environment"]
        key = {"favoravel": "favorable", "hostil": "hostile"}.get(ambiente)
        if key is None:
            raise EngineError("BAD_ARGS", "--ambiente favoravel ou hostil (rules/magic.json#environment)")
        mult *= float(env[key])
        notes.append(f"ambiente {ambiente} {env[key]:g} (rules/magic.json#environment)")
    return mult, " × ".join(notes)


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


def with_staged_disciplines(c: Campaign, caster: str, ch: dict | None, staged: list | None) -> dict | None:
    """A ficha com a disciplina que o turno aberto grava (o Job Change dá a classe e o Jogador diz o feitiço no mesmo turno;
    o cast lia só a ficha aplicada e recusava RANK_TOO_LOW — ensaio da leva 281, como o SL-13 no attack)."""
    if ch is None or not staged:
        return ch
    rel = c.character_path(caster)
    discs = dict((ch.get("abilities") or {}).get("disciplines") or {})
    changed = False
    for op in staged:
        if not isinstance(op, dict) or op.get("file") != rel or op.get("op") not in ("set", "merge"):
            continue
        path = str(op.get("path") or "")
        if path == "abilities.disciplines" and isinstance(op.get("value"), dict):
            discs = dict(op["value"]) if op["op"] == "set" else {**discs, **op["value"]}
            changed = True
        elif path.startswith("abilities.disciplines.") and op["op"] == "set":
            discs[path.split(".", 2)[2]] = op.get("value")
            changed = True
    if not changed:
        return ch
    return {**ch, "abilities": {**(ch.get("abilities") or {}), "disciplines": discs}}


def plan_cast(c: Campaign, caster: str, discipline: str, spell_rank: str, *, overcharge: int = 1,
              chant: str | None = None, silent: bool = False, release: str | None = None, metodo: str | None = None,
              power: str | None = None, forma: str | None = None, velocidade: str | None = None, mixed_degree: str | None = None,
              afford: bool = True, verso: str | None = None, power_required: bool = True, nome: str | None = None,
              sem_nome: str | None = None, spent: int = 0, invocado: str | None = None, staged: list | None = None,
              ambiente: str | None = None) -> dict:
    """``mixed_degree``: grau do teste de CON da magia mista (None = ainda não rolado). ``afford=False`` só calcula,
    sem recusar por mana (sondagem do ``route_cast``). ``spent``: a mana dos feitiços já anexados ao mesmo turno por quem
    lança (cast_on_turn), para o antes e o depois de cada um saírem em cadeia (DON-20261118-03)."""
    u = c.universe
    mr = u.rules("magic")
    ch = with_staged_disciplines(c, caster, c.character(caster), staged)
    if ch is None:
        raise EngineError("REF", f"conjurador inexistente: {caster}")
    if ch.get("stub"):
        raise EngineError("STUB_SHEET", f"{caster} é esboço: complete aparência e atributos antes de conjurar (docs/state_format.md)")
    if isinstance(overcharge, bool) or int(overcharge) < 1:
        raise EngineError("BAD_OVERCHARGE", "sobrecarga é um inteiro ≥ 1: ×2 = +75 %, ×3 = +150 %, ×5 = +1 rank, "
                                            "cada ×10 a mais = +1 (SM §18)")
    if chant is not None and chant not in CHANTS:
        raise EngineError("BAD_CHANT", f"canto válido: {', '.join(CHANTS)} (SM §17)")
    u.rank_index(spell_rank)
    from .checks import masked_in, unmasked_in

    mask = R.mask_of(ch) or masked_in(c, caster, None, staged or [])  # a posta no mesmo turno já vale
    if mask:  # o jutsu acima do degrau é a ação de tirar a máscara (rules/checks.json#mask)

        step = ((u.rules("checks").get("mask") or {}).get("ladder") or {}).get(str(mask.get("rank"))) or {}
        if step and u.rank_index(spell_rank) > u.rank_index(step["domain"]) and not unmasked_in(c, caster, None, staged or []):
            raise EngineError("MASK_ABOVE", f"{caster} está de máscara {mask['rank']} (domínio até {step['domain']}): o jutsu {spell_rank} "
                                            f"passa dela, e fazê-lo é tirá-la. No mesmo turno: op remove entities/characters/{caster}.json "
                                            f"conditions[id=mascara] --reason \"<o que ele mostrou>\", e quem vê aprende "
                                            f"(rules/checks.json#mask); ou um jutsu até {step['domain']}")
    discs = (ch.get("abilities") or {}).get("disciplines") or {}
    parts = discipline.split("+")
    mixed = mr.get("mixed_magic") if len(parts) > 1 else None
    if mixed is not None:
        elem = mr["disciplines"]["elementais"]
        if len(parts) != 2 or parts[0] == parts[1] or any(p not in elem for p in parts):
            raise EngineError("BAD_MIXED", f"magia mista junta dois elementos diferentes entre {', '.join(elem)} (SM §14)")
        ranks = [discs.get(p) for p in parts]
        floor = mixed["min_rank"]
        if any(r is None or u.rank_index(r) < u.rank_index(floor) for r in ranks):
            raise EngineError("MIXED_RANK_TOO_LOW", f"{caster} tem {parts[0]}={ranks[0] or '—'} e {parts[1]}={ranks[1] or '—'}; "
                                                    f"mista pede {floor} nos dois (rules/magic.json#mixed_magic; SM §14)")
        disc_rank = min(ranks, key=u.rank_index)
    else:
        disc_rank = R.discipline_rank(u, ch, discipline)
    # a arte da forja: o cast da disciplina sobe n ranks até o teto, pagando o mana_cost do rank novo (rules/system.json#skills.forge)
    cap = ((u.optional_rules("system").get("skills") or {}).get("forge") or {}).get("rank_cap")
    art = next(((t.get("name"), m["discipline_rank_bonus"]) for t in R.techniques(ch)
                if isinstance((m := R.technique_mechanics(u, t)).get("discipline_rank_bonus"), dict)
                and m["discipline_rank_bonus"].get("discipline") == discipline), None) if cap and mixed is None and disc_rank else None
    if art and u.rank_index(disc_rank) < u.rank_index(cap):
        boosted = u.ranks[min(u.rank_index(cap), u.rank_index(disc_rank) + int(art[1].get("n") or 0)) - 1]  # rank_index é 1..n
        art_note = f"{art[0]}: {discipline} {disc_rank} → {boosted} (mechanics.discipline_rank_bonus, teto {cap})"
        disc_rank = boosted
    else:
        art_note = None
    if disc_rank is None or u.rank_index(disc_rank) < u.rank_index(spell_rank):
        raise EngineError("RANK_TOO_LOW", f"{caster} tem {discipline}={disc_rank or '—'}; não conjura feitiço {spell_rank} (SM §15)")

    silents = silent_ranks(ch)
    can_silent = all(p in silents and (silents[p] is None or u.rank_index(silents[p]) >= u.rank_index(spell_rank)) for p in parts)
    if silent and not can_silent:
        raise EngineError("SILENT_NOT_AVAILABLE", f"{caster} não conjura {discipline} {spell_rank} em silêncio (abilities.silent_casting; SM §17)")
    if silent and chant:
        raise EngineError("BAD_CHANT", "silencioso e canto são excludentes: escolha um")
    defaulted = chant is None and not silent and can_silent
    if defaulted:  # o padrão é encantado e anunciado; silencioso é pedido do jogador (decisão do autor 2026-10-11)
        chant = mr["amplification_chant"]["default_for_silent_casters"]
    amplifies = chant is not None and can_silent and not silent

    conds = u.rules("combat").get("conditions", {})
    for cond in ch.get("conditions", []) or []:
        blocks = set((conds.get(cond.get("id")) or {}).get("blocks", [])) if isinstance(cond, dict) else set()
        if ("release" in blocks and release in ("inicial", "total")) or ("overcharge" in blocks and overcharge > 1):
            raise EngineError("EXHAUSTED", f"{caster} está '{cond['id']}': sem liberação nem sobrecarga até se recuperar "
                                           f"(rules/combat.json#conditions; SM XI-5)")
    stage = {}
    if release is not None:
        her = R.heritage_rules(u)
        if not her:
            raise EngineError("HERITAGE_ABSENT", "este universo não tem a herança de outra obra (rules/origins.json#origins.heritage)")
        if release not in RELEASES:
            raise EngineError("BAD_RELEASE", f"estágio de liberação válido: {', '.join(RELEASES)} (SM XI-5)")
        chosen = _release_power(ch, caster, discipline, power)
        if RELEASES.index(release) > RELEASES.index(chosen.get("stage", "contida")):
            raise EngineError("RELEASE_LOCKED", f"{chosen.get('name')}: estágio destravado é '{chosen.get('stage')}', não '{release}' "
                                                f"(destrave por marco, rules/origins.json#heritage.release_stages)")
        if overcharge > int(her.get("max_overcharge_with_release", 10)):
            raise EngineError("BAD_OVERCHARGE", f"com liberação a sobrecarga para em ×{her.get('max_overcharge_with_release', 10)}: "
                                                f"teto absoluto de cena (SM XI-5)")
        stage = her["release_stages"][release]
    used = chosen if release is not None else (_used_power(ch, caster, discipline, power) if power is not None or power_required else None)

    base = int(u.rules("ranks")["mana_cost"][spell_rank])
    cost = raw_cost = base * int(overcharge) * int(stage.get("cost_multiplier", 1))
    label = u.resource["label"]
    control, level = mr.get("control"), ((ch.get("stats") or {}).get("mana") or {}).get("control")
    if control:  # T-041: o eixo de controle do universo multiplica o custo (o MT não tem a chave: ×1)
        mult = control["multipliers"].get(level)
        if mult is None:
            raise EngineError("CONTROL_MISSING", f"{caster}: stats.mana.control {level!r} não é nível de controle "
                                                 f"({', '.join(control['multipliers'])}; rules/magic.json#control)")
        cost = raw_cost = max(1, math.ceil(cost * float(mult)))
    nature_mult, nature_note = nature_cost(u, ch, caster, discipline, ambiente)
    if nature_mult != 1:
        cost = raw_cost = max(1, math.ceil(cost * nature_mult))
    reducer, reducer_src = heritage_cost_multiplier(c, ch) if heritage_power(ch, discipline) else (1.0, None)
    if reducer_src:
        cost = max(1, math.ceil(cost * reducer))
    summon_free = bool((mr.get("summon_contract") or {}).get("free") and invocado
                       and discipline in (mr.get("summon_contract") or {}).get("disciplines", []))
    if summon_free:  # chamar a sombra não custa; refazer a destruída é que paga (rules/system.json#shadows.cost, leva 282)
        cost = raw_cost = 0
    failed = mixed is not None and mixed_degree in FAILED
    if failed:  # o feitiço não sai e custa a fração da regra, como a interrupção (SM §17)
        cost = max(1, math.ceil(cost * float(mixed["failure_mana_fraction"])))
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
    state = [(n, int(m.get("rank_bonus") or 0)) for n, m in R.powers(u, ch) if type(m.get("rank_bonus")) is int and m["rank_bonus"] > 0]
    extra_ranks += sum(n for _, n in state)  # o estado que sobe o jutsu (o Modo Sábio, NSM §25: rules/combat.json#conditions.modo_sabio)
    order = u.ranks
    eff_index = min(len(order) - 1, order.index(spell_rank) + extra_ranks)
    capped = mr.get("effect_ceiling") is not None and eff_index == len(order) - 1 and order.index(disc_rank) < eff_index
    if capped:  # o último rank só de conjurador desse rank (SM §17)
        eff_index -= 1
    effective_rank = order[eff_index]
    # a max da arte da forja: o efeito sai n ranks acima, pelo mesmo custo; o degrau sem dado usa o near_rank (rules/system.json#skills.forge)
    hit_rank = order[min(len(order) - 1, eff_index + int((art[1] if art else {}).get("damage_rank") or 0))]
    table = u.rules("ranks")["spell_damage"]
    damage = {**table, **(table.get("near_rank") or {})}.get(hit_rank) if hit_rank != effective_rank else table.get(effective_rank)
    if narrative:
        damage = "narrative"
    healing = mr.get("healing_table") or {}
    heals = discipline in healing.get("applies_to", [])
    if heals:  # cura e desintoxicação não ferem: a escala é a da cura
        damage = "narrative" if narrative else None
    if failed:
        effective_rank, damage, narrative = None, None, False

    mana = (ch.get("stats") or {}).get("mana") or {}
    current = int(mana.get("current", 0)) - int(spent)
    if afford and cost > current:
        raise EngineError("MANA_INSUFFICIENT", f"custo {cost} > {label} atual {current} (SM §18)")
    after = current - cost
    announced = (mr.get("casting") or {}).get("announced_label") or "encantamento (anuncia; interrompível: CON CD 10 + dano)"
    mode = "silenciosa" if silent else (f"canto de amplificação ({chant})" if amplifies else announced)
    if amplifies and chant in ("pleno", "ritual"):
        mode += " — anuncia; interrompível: CON CD 10 + dano"
    warnings = []
    if capped:
        warnings.append(f"efeito {order[-1]} só de conjurador {order[-1]} na disciplina (SM §17: escala continental é de "
                        f"conjurador Deus): a amplificação parou em {effective_rank} (rules/magic.json#effect_ceiling)")
    if mr.get("depletion_bands"):  # T-044: as faixas do universo no lugar do desmaio e do EXAUSTO do MT
        band = R.depletion_band(u, ch, after)
        if band:
            warnings.append(f"{label} em {band['name']}: {band['body']}" + (f" ({band['penalty']:+d} nos testes de conjuração)"
                            if band.get("penalty") else "") + " (rules/magic.json#depletion_bands)")
    elif after == 0 and mr.get("depletion"):  # o texto do universo (MT: o desmaio do SM §18), nunca o de outro mundo
        warnings.append(f"{label} a 0: {mr['depletion']} (rules/magic.json#depletion)")
    elif after < 0.25 * int(mana.get("max", current) or 1):
        warnings.append("mana abaixo de 25%: condição EXAUSTO (desvantagem em tudo, SM §34)")
    if chant and not can_silent:
        warnings.append("quem não domina a disciplina em silêncio encanta por necessidade: o canto não amplifica (SM §17)")
    default_chant = (mr.get("amplification_chant") or {}).get("default_for_silent_casters")  # o universo sem canto (o Naruto)
    if amplifies and chant != default_chant:
        warnings.append(f"canto {chant} escolhido: o tipo é pedido do jogador (sem pedido, vale o {default_chant}); o texto "
                        f"do canto é fala do PC, só o que ele escreveu (policies/narration.md §1)")
    summon = mr.get("summon_contract")
    born = invocado and any(o.get("op") == "create" and o.get("file") == c.character_path(invocado) for o in staged or [])
    if summon and discipline in summon.get("disciplines", []) and (not invocado or (c.character(invocado) is None and not born)):
        # T-077: o invocado é NPC pleno (ficha, vínculo, recusa, morte real); só o universo com a chave
        warnings.append(f"invocação sem a ficha do invocado ({invocado or '--invocado <id>'}): {summon['rule']} "
                        f"(rules/magic.json#summon_contract)")
    if stage.get("exhaustion_condition"):
        warnings.append(f"liberação total: grave a condição '{stage['exhaustion_condition']}' no caster neste turno "
                        f"(horas de vulnerabilidade real, SM XI-5)")
    if stage.get("witnesses_fame"):
        warnings.append("liberação visível: testemunhas = fama de anomalia (world/fame.json no mesmo turno, SM XI-5; quanto: "
                        "rules/social.json#fame.gain)")

    rec = {"caster": caster, "discipline": discipline, "spell_rank": spell_rank, "caster_rank": disc_rank,
           "overcharge": overcharge, "chant": chant, "silent": silent, "amplifies": amplifies,
           "cost": cost, "mana_before": current, "mana_after": after,
           "effective_rank": effective_rank, "potency_multiplier": round(potency, 3), "damage": damage,
           "narrative_event": narrative, "mode": mode,
           "forma": (str(forma).strip() or None) if forma else None,
           "velocidade": (str(velocidade).strip() or None) if velocidade else None,
           "verso": (str(verso).strip() or None) if verso else None}
    if ambiente:
        rec["ambiente"] = ambiente
    if mixed is not None:
        rec["mixed_check"] = mixed_degree
    if invocado:
        rec["invocado"] = invocado
    if used is not None:
        rec["heritage_power"] = used.get("name")
    if release is not None:
        rec["release"] = release
    if metodo is not None:
        rec["metodo"] = str(metodo).strip()
    for key, val in (("nome", nome), ("sem_nome", sem_nome)):
        if val is not None and str(val).strip():
            rec[key] = str(val).strip()
    prov = [f"{discipline}={disc_rank} (ficha {caster})" if mixed is None else
            f"mista {parts[0]}={ranks[0]} + {parts[1]}={ranks[1]} → feitiço até {disc_rank}; {mixed['check']['attribute']} CD "
            f"{mixed['check']['dc']}: {mixed_degree or 'rola ao anexar ao turno'} (rules/magic.json#mixed_magic; SM §14)",
            f"custo {base} (rules/ranks.json#mana_cost[{spell_rank}]) × sobrecarga {overcharge} = {base * int(overcharge)}" +
            (f" × controle {level} {control['multipliers'][level]:g} → {raw_cost} (rules/magic.json#control)" if control else "") +
            (f" × {nature_note}" if nature_note else "") +
            (" → 0: chamar o invocado não custa (rules/magic.json#summon_contract.free)" if summon_free else ""),
            f"efeito: sobrecarga efetiva ×{effective_oc}" + "".join(f" + {n} rank {k}" for k, n in state)
            + f" → rank efetivo {effective_rank}, potência ×{round(potency, 2)} (rules/magic.json)" +
            (f"; escala pelo rank da ficha ({disc_rank}), o efetivo só no choque de potência pura: scale --potencia {effective_rank} "
             "(rules/ranks.json#scale_resolution.potency)" if effective_rank and effective_rank != disc_rank else "")]
    if release is not None:
        prov.insert(1, f"liberação {release} de {rec['heritage_power']}: custo ×{stage.get('cost_multiplier', 1)}, "
                       f"efeito ×{stage.get('effect_multiplier', 1)}, +{stage.get('rank_bonus', 0)} rank "
                       f"(rules/origins.json#heritage.release_stages.{release})")
    if art_note:
        prov.insert(1, art_note)
    if metodo is not None:
        prov.append(f"Física Aplicada: '{rec['metodo']}' → +1 rank efetivo (SM 5-A, o método; 1×/cena)")
    if defaulted:
        prov.append(f"padrão: encantado e anunciado, canto {chant} (SM §17; silencioso só se o jogador pedir)")
    if failed:
        prov.append(f"teste falhou: o feitiço não sai e custa {mixed['failure_mana_fraction']:g} da mana (rules/magic.json#mixed_magic)")
    if reducer_src:
        prov.insert(3 if release is not None else 2,
                    f"{reducer_src}: custo herdado {raw_cost} × {reducer:g} → {cost} (rules/origins.json#heritage.cost_reduction)")
    if damage and damage != "narrative":
        prov.append(f"dano {damage} (rules/ranks.json#spell_damage[{hit_rank}]" + (f", {art[0]}: um efeito acima do {effective_rank}"
                    if hit_rank != effective_rank else "") + ")" + (f" × {round(potency, 2)}" if potency != 1 else "")
                    + " + mod(INT) do conjurador — no alvo que tem CA: attack --cast <id> --target <alvo> --turn (acerto, folga, potência e PV)")
    cured = hit_rank if art and u.rank_index(hit_rank) <= u.rank_index(cap) else effective_rank  # acima do teto a cura é narrativa
    cure = healing.get(cured) if heals and effective_rank else None
    if cure:
        rec["healing"] = cure
        prov.append(f"cura {cured}: {cure} (rules/magic.json#healing_table[{cured}]); devolve o PV da ferida que "
                    f"fecha, o dano dela, com reason cura:<id> (rules/combat.json#hp_recovery.magic_heal)")
        stand = healing.get("stands_up_from")
        if stand and u.rank_index(cured) < u.rank_index(stand):
            prov.append(f"a PV 0 ('morrendo') só estabiliza: põe de pé a partir de {stand} (rules/magic.json#healing_table.stands_up_from)")
    line = ("✨ " + (f"{rec['forma']} · " if rec["forma"] else "") + f"{discipline} {spell_rank}" +
            (f" ×{overcharge}" if overcharge > 1 else "") +
            (f" · liberação {release} de {rec['heritage_power']}" if release else "") + (f" · {mode}") +
            (" · FALHOU: não sai" if failed else "") +
            f" → custo {cost} {label} ({current}→{after}) · rank efetivo {effective_rank or '—'}" +
            (f" · dano {damage}" if damage and damage != "narrative" else " · EVENTO NARRATIVO" if narrative else "") +
            (f" · cura: {cure}" if cure else ""))
    for cond in ch.get("conditions", []) or []:  # a condição que pede um teste a cada cast (o chakra escondido: rules/combat.json#conditions)
        on = (conds.get(cond.get("id")) or {}).get("on_cast") if isinstance(cond, dict) else None
        if on:
            pen = int((on.get("penalty_by_rank") or {}).get(effective_rank or spell_rank, 0))
            warnings.append(f"{caster} está '{cond['id']}': {on['rule']} (penalidade {pen:+d} pelo rank {effective_rank or spell_rank})")
    return {"line": line, "provenance": "⚙️ " + " · ".join(prov), "cast": rec, "warnings": warnings}


def route_cast(c: Campaign, caster: str, discipline: str, *, rank: str | None = None, escala: str | None = None,
               mana: int | None = None, **kw) -> tuple[str, int]:
    """Falar a magia (SM §14; rules/magic.json#speaking): (rank do feitiço, sobrecarga) a partir do efeito pedido
    (``escala``, lido nas escadas de efeito) ou do rank dito, e da mana declarada (``mana``, a potência). ``kw`` são os
    mesmos de ``plan_cast`` (canto, silêncio, liberação, método), que continua sendo quem calcula e o apply recomputa."""
    u = c.universe
    if (rank is None) == (escala is None):
        raise EngineError("BAD_ARGS", "diga o rank do feitiço (--rank) ou o efeito pedido (--escala), um dos dois")
    spell = rank
    if escala is not None:
        top = plan_cast(c, caster, discipline, u.ranks[0], afford=False, **kw)["cast"]["caster_rank"]
        spell = u.ranks[min(u.rank_index(top), u.rank_index(escala)) - 1]  # rank_index começa em 1
    probe = plan_cast(c, caster, discipline, spell, afford=False, **kw)["cast"]
    mult = 3 if probe["amplifies"] and probe["chant"] == "pleno" else 1  # o canto pleno conta ×3 (SM §17)
    steps = sorted({1} | {math.ceil(t / mult) for t in STEPS})

    def at(oc: int) -> dict | None:
        try:
            return plan_cast(c, caster, discipline, spell, overcharge=oc, afford=False, **kw)["cast"]
        except EngineError as exc:
            if exc.code == "BAD_OVERCHARGE":  # teto de cena da liberação (SM XI-5)
                return None
            raise

    need = 1
    if escala is not None:
        hit = next((p for p in map(at, steps) if p is None or u.rank_index(p["effective_rank"]) >= u.rank_index(escala)), None)
        if hit is None:
            raise EngineError("SCALE_OUT_OF_REACH", f"{discipline} {spell}: nenhuma sobrecarga chega a efeito {escala} "
                                                    f"(o último rank só de conjurador desse rank, rules/magic.json#effect_ceiling)")
        if hit["cost"] > hit["mana_before"]:
            raise EngineError("SCALE_OUT_OF_REACH", f"não alcança: {spell} ×{hit['overcharge']} pediria {hit['cost']} "
                                                    f"de {hit['mana_before']} mana (SM §18)")
        need = hit["overcharge"]
    if mana is not None:
        fits = [oc for oc, p in zip(steps, map(at, steps)) if p is not None and p["cost"] <= int(mana)]
        best = max(fits, default=None)
        if best is None or best < need:
            raise EngineError("MANA_DECLARED_SHORT", f"{mana} de mana não paga {spell} ×{need} "
                                                     f"(custa {at(need)['cost']}; rules/magic.json#speaking)")
        need = best
    return spell, need


def cast_on_turn(c: Campaign, turn: str, caster: str, discipline: str, spell_rank: str, *, rng=None, **kw) -> dict:
    """Valida, rola o teste da magia mista (se for), recalcula com o grau e anexa ao turno. Devolve o plano com o
    registro anexado em ``cast`` e, na mista, a rolagem em ``check``."""
    from .apply import turn_rel
    from .checks import run_check

    kw["staged"] = c.load(turn_rel(c, turn)).get("state_changes") or []
    # o que o turno já tirou do recurso dele (feitiços e o chamar da tropa): sem a tropa, o 💧 do cast partia do valor de antes (ensaio da leva 281)
    kw["spent"] = -sum(int(o.get("value") or 0) for o in kw["staged"] if o.get("op") == "inc" and o.get("path") == "stats.mana.current"
                       and o.get("file") == c.character_path(caster))
    plan = plan_cast(c, caster, discipline, spell_rank, **kw)  # recusa antes de rolar
    if verse_missing(plan["cast"]):
        raise EngineError("CAST_NO_VERSE", verse_missing(plan["cast"]))
    if cast_name_missing(c, plan["cast"]):
        raise EngineError("CAST_NO_NAME", cast_name_missing(c, plan["cast"]))
    if "+" in discipline:
        n = len(c.load(turn_rel(c, turn)).get("casts", []) or []) + 1
        check = c.universe.rules("magic")["mixed_magic"]["check"]
        res = run_check(c, caster, check["attribute"], "rule:magic#mixed_magic.check.dc", turn=turn, rng=rng,
                        purpose=f"magia mista {discipline} (cast:c{n})")
        plan = plan_cast(c, caster, discipline, spell_rank, mixed_degree=res["roll"]["degree"], **kw)
        plan["check"] = res
    plan["cast"] = attach_cast(c, turn, plan["cast"])
    return plan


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


VERSE_EDGE = " \"'“”‘’«».,;:!?…—–-"


def _flat(text: str) -> str:
    return " ".join(str(text).casefold().split())


SPOKEN_SKIP = re.compile(r"^\s*`?(💧|🎲|🔮|⚙️|⚖️|✨|🎨|💥|📐|🔁|📎|📍|🕰️|🗡️|🌋|⚔️|\d+\.\s)")  # procedência e menu


def _name_key(text: str) -> str:
    """Sem caixa e sem pontuação: '— Kirchenlied… Sankt Zwinger!' casa com 'Kirchenlied: Sankt Zwinger'."""
    return " ".join(re.sub(r"[^\w]+", " ", str(text).casefold()).split())


def _pc_voice(c: Campaign, rec: dict) -> bool:
    return rec.get("caster") == c.meta.get("player_character") and not rec.get("silent")


def cast_name_missing(c: Campaign, rec: dict) -> str | None:
    """O cast do PC com voz e sem nome nenhum (magic.json#speaking.name_said; dante T000246: 31 de 32 casts do PC sem poder
    gravado escapavam da cobrança)."""
    if not _pc_voice(c, rec) or rec.get("heritage_power") or rec.get("nome") or rec.get("sem_nome"):
        return None
    lang = ((c.character(rec.get("caster")) or {}).get("profile") or {}).get("spell_language") or "inglês"  # leva 137
    return (f"o PC diz o nome da magia, em {lang} (profile.spell_language; padrão inglês, «Fireball»): passe --nome \"<nome>\" "
            "(o que o jogador escreveu, ou o do feitiço) ou --sem-nome \"<motivo>\" (rules/magic.json#speaking.name_said)")


def power_name_unsaid(c: Campaign, rec: dict, narrative: str) -> str | None:
    """O nome do cast fora da narração (fora das linhas de procedência e do menu): o --nome e o poder herdado do PC com
    voz sempre; o poder herdado de NPC só no canto nome ou no gesto com 'nome' (magic.json#speaking.name_said)."""
    if rec.get("silent") or rec.get("sem_nome") or not str(narrative or "").strip():
        return None
    name, why = rec.get("nome"), "o PC diz o nome da magia"
    if not name:
        name = rec.get("heritage_power")
        if not name:
            return None
        power = next((p for p in ((c.character(rec.get("caster")) or {}).get("abilities") or {}).get("heritage") or []
                      if isinstance(p, dict) and p.get("name") == name), {})
        gesto = str((power.get("assinatura") or {}).get("gesto") or "") if isinstance(power.get("assinatura"), dict) else ""
        why = ("o canto é o nome" if rec.get("chant") == "nome" else f"o gesto diz o nome ('{gesto}')"
               if "nome" in _name_key(gesto).split() else why if _pc_voice(c, rec) else None)
        if why is None:
            return None
    spoken = _name_key("\n".join(ln for ln in str(narrative).splitlines() if not SPOKEN_SKIP.match(ln)))
    if f" {_name_key(name)} " in f" {spoken} ":
        return None
    return (f"{why}, e '{name}' não sai na boca de quem conjura: o nome só nas linhas de procedência ou no menu não conta "
            f"(\"— {name}!\"; rules/magic.json#speaking.name_said)")


def verse_missing(rec: dict) -> str | None:
    """Canto pleno ou ritual sem o verso que se ouve (recado nº 4 do Designer: 2 de 7 turnos de canto pleno sem verso)."""
    if rec.get("chant") in ("pleno", "ritual") and not rec.get("silent") and not str(rec.get("verso") or "").strip():
        return (f"canto {rec['chant']} sem verso: passe --verso \"…\", o verso que se ouve; vai ao registro e, literal, à "
                f"narração (policies/narration.md §4, 'O canto é cena')")
    return None


def check_casts(c: Campaign, turn: dict, rep) -> None:
    """Chamado pelo apply: recomputa cada conjuração e exige o gasto de mana correspondente."""
    methods = [i for i, rec in enumerate(turn.get("casts", []) or []) if rec.get("metodo")]
    if len(methods) > 1:  # shortcut: limite por turno, não por cena (scene.json não tem id de cena); trocar quando ganhar
        rep.error("METHOD_ONCE", f"casts{methods}: Física Aplicada é 1×/cena (SM 5-A; rules/magic.json#applied_physics)")
    for i, rec in enumerate(turn.get("casts", []) or []):
        where = f"casts[{i}]"
        if not str(rec.get("forma") or "").strip():
            rep.error("CAST_NO_FORM", f"{where}: diga a forma do feitiço (--forma): a imagem do efeito vai ao registro "
                                      f"(SM §14; rules/magic.json#speaking)")
        if verse_missing(rec):
            rep.error("CAST_NO_VERSE", f"{where}: {verse_missing(rec)}")
        elif rec.get("verso") and str(turn.get("narrative") or "").strip():
            verse = _flat(rec["verso"]).strip(VERSE_EDGE)  # sem caixa e sem pontuação de borda: comparação exata, como a 🎨
            if verse not in _flat(turn["narrative"]):
                rep.error("VERSE_NOT_NARRATED", f"{where}: o verso do canto não está na narração: \"{rec['verso']}\" "
                                                f"(o canto é cena: policies/narration.md §4)")
        if missing := cast_name_missing(c, rec):
            rep.error("CAST_NO_NAME", f"{where}: {missing}")
        if unsaid := power_name_unsaid(c, rec, turn.get("narrative") or ""):
            rep.error("POWER_NAME_UNSAID", f"{where}: {unsaid}")
        degree, keys = None, ("cost", "effective_rank", "damage")
        if "+" in str(rec.get("discipline", "")):
            rolls = [r for r in turn.get("rolls", []) or [] if f"(cast:{rec.get('id')})" in str(r.get("purpose", ""))
                     and r.get("actor") == rec.get("caster")]
            if not rolls:
                rep.error("CAST_MIXED_CHECK", f"{where}: magia mista sem o teste de CON no turno (engine cast --turn rola; "
                                              f"rules/magic.json#mixed_magic)")
                continue
            degree, keys = rolls[0].get("degree"), keys + ("mixed_check",)
        try:
            fresh = plan_cast(c, rec["caster"], rec["discipline"], rec["spell_rank"], overcharge=int(rec.get("overcharge", 1)),
                              chant=rec.get("chant"), silent=bool(rec.get("silent")), release=rec.get("release"),
                              metodo=rec.get("metodo"), power=rec.get("heritage_power"), mixed_degree=degree, ambiente=rec.get("ambiente"),
                              power_required=False, staged=turn.get("state_changes") or [])["cast"]  # o cast de antes da leva 103 não gravava o poder
        except EngineError as exc:
            rep.error(exc.code, f"{where}: {exc.message}")
            continue
        except (KeyError, TypeError, ValueError) as exc:
            rep.error("CAST_SCHEMA", f"{where}: registro incompleto ({exc})")
            continue
        for key in keys:
            if fresh[key] != rec.get(key):
                rep.error("CAST_MISMATCH", f"{where}: {key} declarado {rec.get(key)!r} ≠ {fresh[key]!r} pelas regras")
        spent = [op for op in turn.get("state_changes", []) or []
                 if op.get("file") == c.character_path(rec["caster"]) and op.get("path") == "stats.mana.current"
                 and op.get("op") == "inc" and op.get("reason") == f"cast:{rec.get('id')}"]
        if not spent or int(spent[0].get("value", 0)) != -int(fresh["cost"]):
            rep.error("CAST_MANA_NOT_SPENT", f"{where}: falta 'inc stats.mana.current {-fresh['cost']}' com reason cast:{rec.get('id')}")
        if fresh.get("effective_rank") is not None:
            _check_heal_effect(c, turn, rec, where, rep)


def _check_heal_stand(c: Campaign, ops: list, rec: dict, where: str, rep) -> None:
    """A cura abaixo de healing_table.stands_up_from não põe de pé quem está 'morrendo': só estabiliza
    (rules/combat.json#hp_recovery.magic_heal; DEV-20261201-SL-12, klein T000020: a cura D levantou o Klein a PV 0)."""
    u = c.universe
    stand, rank = (u.rules("magic").get("healing_table") or {}).get("stands_up_from"), rec.get("effective_rank")
    if not stand or not rank or u.rank_index(rank) >= u.rank_index(stand):
        return
    for o in ops:
        if (o.get("op") == "inc" and o.get("path") == "stats.hp.current" and int(o.get("value") or 0) > 0
                and str(o.get("reason") or "").startswith(f"cura:{rec.get('id')}")
                and any(isinstance(x, dict) and x.get("id") == "morrendo"
                        for x in (c.load(o.get("file", ""), {}) or {}).get("conditions", []) or [])):
            rep.error("HEAL_NO_STAND", f"{where}: a cura {rank} não põe de pé quem está 'morrendo' ({o.get('file')}); só estabiliza: tire "
                                       f"'morrendo', ponha 'estabilizado' e grave op inc stats.hp.current 0 com reason 'cura:{rec.get('id')} "
                                       f"estabiliza' (põe de pé a partir de {stand}: rules/magic.json#healing_table.stands_up_from)")


def _check_heal_effect(c: Campaign, turn: dict, rec: dict, where: str, rep) -> None:
    """A cura muda o estado de quem ela cura (dante T000130 proposto: Cura avançada em Rolf, 80/300, só com o gasto de mana).
    Alvo = intent.targets e quem está em cena citado pelo nome na forma; conta só quem tem ficha e está ferido (a klein
    T000195 curou um guarda e um menino sem ficha). O vínculo é o reason 'cura:<id>': o PV curado ou a condição tirada."""
    applies = (c.universe.rules("magic").get("healing_table") or {}).get("applies_to", [])
    if not set(str(rec.get("discipline") or "").split("+")) & set(applies):
        return
    cid = rec.get("id")
    ops = turn.get("state_changes", []) or []
    _check_heal_stand(c, ops, rec, where, rep)
    if any(str(o.get("reason") or "").startswith(f"cura:{cid}") for o in ops):
        return
    present = (turn.get("scene") or {}).get("present") or c.load("scene.json", {}).get("present", [])
    forma = str(rec.get("forma") or "")
    named = [x for x in present if any(len(w) >= 3 and re.search(rf"\b{re.escape(w)}\b", forma)
                                       for w in str(((c.character(x) or {}).get("profile") or {}).get("name") or "").split()[:1])]
    hurt = []
    for x in dict.fromkeys(list((turn.get("intent") or {}).get("targets") or []) + named):
        hp = ((c.character(x) or {}).get("stats") or {}).get("hp") or {}
        if not hp:
            continue
        now = int(hp.get("current", 0)) + sum(int(o.get("value", 0)) for o in ops if o.get("file") == c.character_path(x)
                                             and o.get("path") == "stats.hp.current" and o.get("op") == "inc")
        if now < int(hp.get("max", 0)) or ((c.character(x) or {}).get("conditions")):
            hurt.append(f"{x} (PV {now}/{hp.get('max')})")
    if hurt:
        rep.error("CAST_NO_HEAL", f"{where}: cura sem efeito no estado; ferido: {', '.join(hurt)}. Grave o que ela fecha com reason "
                                  f"cura:{cid}: op inc <alvo> stats.hp.current +N, N o dano da ferida que o rank fecha "
                                  f"(rules/combat.json#hp_recovery.magic_heal), ou a condição "
                                  f"tirada; se de propósito não fecha nada, op inc <alvo> stats.hp.current 0 --reason "
                                  f"'cura:{cid} sem efeito: <porquê>'")
