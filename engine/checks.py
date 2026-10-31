"""Testes com procedência: o número vem da ficha e da tabela, não do agente.

"Você não rola, você invoca" (narutorpg): atributo e rank são lidos do
arquivo do personagem; a CD sai de uma tabela nomeada; a saída tem a linha
🎲 (resultado) e a linha ⚙️ (de onde veio cada número). Override manual
aparece marcado, nunca escondido.
"""

from __future__ import annotations

import hashlib
import math
import random
import re
from typing import Callable

from . import dice as dice_mod
from . import rules as R
from .campaign import Campaign
from .errors import EngineError
from .magic import heritage_cost_multiplier, heritage_power

DEGREE_PT = {"critical_success": "SUCESSO CRÍTICO", "success": "SUCESSO", "failure": "FALHA",
             "critical_failure": "FALHA CRÍTICA", "auto_success": "SUCESSO AUTOMÁTICO (escala)"}


def actor_rank(ch: dict, rank_of: str | None, u=None) -> str | None:
    if not rank_of or rank_of == "none":
        return None
    ab = ch.get("abilities") or {}
    if rank_of in ("espada", "sword"):
        return (ab.get("sword") or {}).get("rank")
    if u is not None:  # 'heranca' = poder ancorado num traço (rules/origins.json#origins.heritage.anchor)
        return R.discipline_rank(u, ch, rank_of)
    return (ab.get("disciplines") or {}).get(rank_of)


def target_rank(c: Campaign, target: dict, rank_of: str | None, explicit: str | None) -> str | None:
    u = c.universe
    if explicit:
        if explicit in u.guild_ranks:
            return R.guild_rank_as_rank(u, explicit)
        u.rank_index(explicit)
        return explicit
    monster = target.get("monster") or {}
    if monster.get("guild_rank"):
        return R.guild_rank_as_rank(u, monster["guild_rank"])
    same = actor_rank(target, rank_of, u)
    if same:
        return same
    ab = target.get("abilities") or {}
    ranks = [r for r in (ab.get("disciplines") or {}).values()] + ([ab["sword"]["rank"]] if (ab.get("sword") or {}).get("rank") else [])
    return max(ranks, key=u.rank_index) if ranks else None


def _guard_social_check(c: Campaign, turn: str | None, skill: str | None, attr: str, vs: str | None, rolls: bool) -> None:
    """Teste social do PC (CD social): quem pede o dado é o jogador, pela etiqueta que escolheu no menu, ou alguém que
    resiste (--vs). Sem um nem outro não há teste: a régua decide (gm/dice_and_oracle.md, "Quando NÃO rolar"). Com
    etiqueta escolhida, a perícia é a da etiqueta (achado klein_caelwyn T000093: Intimidação contra um pedido respeitoso).
    ``rolls``: o feito casual não rola e passa, com o 📐 do tamanho (achado do Grok Bot, dante T000205: o CAR 24 contra um
    criado saía como erro, e o GM narrava abaixo de 'com sobra')."""
    from .apply import turn_rel

    said = R.fold((c.load(turn_rel(c, turn), {}) if turn else {}).get("player_input") or "")
    tags = re.findall(r"\[([^\]]+)\]", said)
    table = {k: v for k, v in (c.universe.rules("checks").get("skills") or {}).items() if isinstance(v, dict)}
    chosen = [sid for sid, e in table.items() if any(R.fold(e.get("name", sid)) in t for t in tags)]
    if chosen and skill not in chosen:
        raise EngineError("SKILL_NOT_CHOSEN", f"o jogador escolheu {', '.join(table[s]['name'] for s in chosen)}: role essa perícia "
                                              f"(--skill {chosen[0]}), não outra; a perícia segue a intenção de quem age")
    if rolls and not chosen and not vs and not any(f"· {R.fold(attr)}" in t for t in tags):
        raise EngineError("CHECK_UNASKED", "teste social do PC que o jogador não escolheu e que ninguém resiste: sem oposição não há "
                                           "teste, a régua decide o impacto (narre a faixa dele, nunca abaixo). Se alguém resiste, declare --vs <quem>; "
                                           "se há risco real, ofereça a etiqueta no menu e deixe o jogador escolher "
                                           "(gm/dice_and_oracle.md, 'Quando NÃO rolar')")


SCALE_PT = {"auto_success": "2+ ranks acima: narrativo, sem combate estruturado nem dado",
            "advantage": "1 rank acima: combate estruturado, com vantagem",
            "normal": "mesmo rank: combate pleno",
            "disadvantage": "abaixo: desvantagem; vencer exige plano, terreno, sacrifício ou milagre",
            "auto_failure": "3+ ranks abaixo: o golpe não chega, narrado e sem dado; vencer só por plano, terreno, sacrifício ou milagre"}


def run_scale(c: Campaign, actor: str, rank_of: str, vs: str | None = None, vs_rank: str | None = None,
              potency: str | None = None) -> dict:
    """Escala sem dado (SM §34; ranks.json#scale_resolution): só compara os ranks, não rola nem grava.
    Achado klein_caelwyn T000189: para saber se a luta era narrada, o GM rolou um check de atletismo contra mundo:B.
    ``potency``: rank efetivo do cast no choque de potência pura (decisão do autor, 2026-10-20; #scale_resolution.potency)."""
    if not vs and not vs_rank:
        raise EngineError("BAD_ARGS", "diga contra quem: --vs <id> ou --vs-rank <rank|letra da guilda>")
    ch, target = _who(c, actor), _who(c, vs) if vs else {}
    if ch is None or target is None:
        raise EngineError("REF", f"personagem inexistente: {actor if ch is None else vs}")
    guild = (ch.get("monster") or {}).get("guild_rank")  # monstro age pelo rank de guilda, como no attack
    rank = R.guild_rank_as_rank(c.universe, guild) if guild else actor_rank(ch, rank_of, c.universe)
    trank = target_rank(c, target, rank_of, vs_rank)
    scale = R.attack_scale(c.universe, rank, trank)
    if potency is not None and potency not in c.universe.ranks:
        raise EngineError("BAD_ARGS", f"--potencia: um rank ({', '.join(c.universe.ranks)}), o rank efetivo da linha do cast")
    climb = ""
    if potency and rank and c.universe.rank_index(potency) > c.universe.rank_index(rank) and scale not in ("advantage", "auto_success"):
        steps = ["auto_failure", "disadvantage", "normal", "advantage"]
        scale, climb = steps[steps.index(scale) + 1], f"; potência {potency} sobe um degrau, no máximo até vantagem"
    line = (f"⚖️ escala: {actor} ({rank_of} {rank or '—'}, rank da ficha{climb}) vs {vs or 'oponente'} ({trank or '—'}) → "
            f"{SCALE_PT[scale]} (rules/ranks.json#scale_resolution; sem dado)")
    return {"line": line, "scale": scale, "actor_rank": rank, "target_rank": trank}


def _who(c: Campaign, cid: str, turn: str | None = None) -> dict | None:
    """Ficha aplicada ou, com --turn, a criada por aquele turno proposto (combat.start cria o monstro e rola na mesma hora).
    Esboço (``stub``: nome citado, nunca visto) não tem números: não rola nem é alvo até ser completado."""
    ch = c.character(cid)
    if ch is not None and ch.get("stub"):
        raise EngineError("STUB_SHEET", f"{cid} é esboço (nome citado, nunca visto em cena): complete aparência e atributos "
                                        f"antes de usá-lo em teste, ataque ou feitiço (docs/state_format.md)")
    if ch is not None or not turn:
        return ch
    from .apply import turn_rel

    data = c.load(turn_rel(c, turn), {})
    for o in data.get("state_changes", []) or []:
        if o.get("op") == "create" and o.get("file") == f"entities/characters/{cid}.json" and isinstance(o.get("value"), dict):
            return o["value"]
    return None


def _group_known(c: Campaign, holder: str, turn: str | None) -> bool:
    """Grupo de extras sem ficha já gravado (knowledge/_group_<nome>.json) ou nascido no turno proposto."""
    from .apply import turn_rel
    from .knowledge import group_ok, holder_kind, holder_valid

    if holder_kind(holder) != "group":
        return False
    if holder_valid(c, holder):
        return True
    data = c.load(turn_rel(c, turn), {}) if turn else {}
    return any(k.get("holder") == holder and group_ok(c, k.get("group")) for k in data.get("knowledge_changes") or [])


def resolve_dc(c: Campaign, spec: str, turn: str | None = None) -> tuple[int, str, bool]:
    """(cd, procedência, manual?)."""
    u = c.universe
    parts = str(spec).split(":")
    head = parts[0]
    if head.isdigit() or head == "fixed":
        value = int(parts[-1])
        return value, f"CD {value} ⚠️ À MÃO (sem tabela)", True
    if head in ("threat", "mundo"):  # mundo: o mesmo número, dito pela forma (rules/checks.json#forms)
        boss = len(parts) > 2 and parts[2] == "boss"
        value = R.threat_dc(u, parts[1], boss)
        return value, f"CD {value} = ameaça {parts[1]}{' chefe' if boss else ' padrão'} (rules/checks.json#threat_dc)", False
    if head == "social":
        value = R.social_dc(u, parts[1], int(parts[2]) if len(parts) > 2 else None)
        lo, hi = u.rules("checks")["social_dc"][parts[1]]["range"]
        return value, f"CD {value} = social '{parts[1]}' (faixa {lo}–{hi}, rules/checks.json#social_dc)", False
    if head == "death":
        ds = u.rules("checks")["death_saves"]
        return int(ds["dc"]), f"CD {ds['dc']} = teste de morte {ds['attribute']} (rules/checks.json#death_saves)", False
    if head == "rule":
        ref = spec.split(":", 1)[1]
        file, _, path = ref.partition("#")
        node = u.rules(file)
        try:
            for key in path.split("."):
                node = node[key]
            value = int(node)
        except (KeyError, TypeError, ValueError):
            raise EngineError("BAD_DC", f"rule:{ref} não aponta para uma CD numérica em rules/{file}.json")
        return value, f"CD {value} = rules/{file}.json#{path}", False
    if head == "ac":
        target = _who(c, parts[1], turn)
        if target is None:
            raise EngineError("REF", f"alvo inexistente: {parts[1]}")
        value = int(target["stats"]["ac"])
        return value, f"CD {value} = CA de {parts[1]} (ficha)", False
    if head == "passive":
        target = _who(c, parts[1], turn)
        if target is None:
            raise EngineError("REF", f"alvo inexistente: {parts[1]}")
        attr = u.attribute(parts[2])
        value = 10 + R.modifier(u, target["stats"]["attributes"][attr])
        return value, f"CD {value} = 10 + mod {attr} de {parts[1]} (ficha)", False
    raise EngineError("BAD_DC", f"especificação de CD desconhecida: {spec} (mundo:C · vs:<id|categoria>[,…] · social:profissional · "
                                f"ac:<id> · passive:<id>:ATR · death · rule:<arquivo>#<caminho> · 15)")


def _vs_dc(c: Campaign, spec: str, entry: dict | None, turn: str | None) -> tuple[int, str, int | None]:
    """Forma pessoa (rules/checks.json#forms): a passiva de quem resiste. Categoria = linha de social_dc no meio da faixa (a
    tabela de mortais do SM §35); ficha = 10 + mod do atributo da perícia de resistência + rank da arte que ela admite (no
    social, o treino do ofício no lugar do rank: forms.social_vs_sheet); grupo = a maior. Devolve (cd, procedência, faixa da
    tarefa) — achado klein_caelwyn T000146."""
    u = c.universe
    if not entry or not entry.get("resists_with"):
        raise EngineError("BAD_DC", "vs:<quem> pede --skill com 'resists_with' (rules/checks.json#skills); atributo cru: passive:<id>:<ATR>")
    res = entry["resists_with"]
    attrs = u.rules("attributes")["attributes"]
    rentry = {"name": attrs[res]["name"], "attribute": res, "arts": []} if res in attrs else R.skill(u, res)[1]
    table = u.rules("checks")["social_dc"]
    cats = {k for k in table if k != "source"}
    bands = u.rules("attributes").get("task_bands", {}).get("social", {})
    found = []
    for who in [w.strip() for w in spec.split(":", 1)[1].split(",") if w.strip()]:
        if who in cats:
            v = R.social_dc(u, who)
            found.append((v, f"{who} {v}", bands.get(who)))
            continue
        ch = _who(c, who, turn)
        if ch is None:
            raise EngineError("REF", f"quem resiste não tem ficha nem é categoria: {who} (categorias: {', '.join(sorted(cats))})" +
                              ("; grupo sem ficha resiste pela categoria: --dc vs:<categoria> --vs " + who if who.startswith("_group_")
                               else "" if turn else "; ficha criada no turno proposto vale com --turn T…"))
        ab = ch.get("abilities") or {}
        arts = dict(ab.get("disciplines") or {})
        if (ab.get("sword") or {}).get("rank"):
            arts["espada"] = ab["sword"]["rank"]
        val, _ = R.effective_attribute(u, ch, u.attribute(rentry["attribute"]))
        if entry.get("social"):  # o atributo dele + o treino do ofício; o rank da arte não conta (rules/checks.json#forms.social_vs_sheet)
            cat = (ch.get("profile") or {}).get("social_category") or "comum"
            if cat not in cats:
                raise EngineError("SOCIAL_CATEGORY", f"{who}: profile.social_category '{cat}' não é categoria ({', '.join(sorted(cats))})")
            rk, rb, kind = cat, int(table[cat].get("training", 0)), "treino"
            floor = bands.get(cat)  # o ofício também sobe a faixa: ficha e categoria, mesma margem (achado do Grok Bot, dante T000096)
        else:
            floor = None
            ranks = [r for a, r in arts.items() if R.skill_admits_art(rentry, a)]
            rk = max(ranks, key=u.rank_index) if ranks else None
            rb = R.attack_bonus(u, rk) if rk else 0
            rb, kind = (0 if rb == "narrative" else int(rb)), "rank"
        v = 10 + R.modifier(u, val) + rb
        band = R.band_index(u, val)
        found.append((v, f"{who} {rentry['name']} {v} ({rentry['attribute']} {val}" + (f", {kind} {rk} {rb:+d})" if rb else ")"),
                      max(band, floor) if band is not None and floor is not None else band))
    if not found:
        raise EngineError("BAD_DC", "vs: sem ninguém: vs:<id> ou vs:<categoria>, grupo separado por vírgula")
    dc = max(f[0] for f in found)
    note = (f"CD {dc} = passiva de quem resiste: {' · '.join(f[1] for f in found)}" + (" → a maior" if len(found) > 1 else "")
            + " (rules/checks.json#forms)")
    return dc, note, max((f[2] for f in found if f[2] is not None), default=None)


FORMS = {"threat": "mundo", "mundo": "mundo", "vs": "pessoa", "social": "pessoa", "passive": "pessoa", "ac": "pessoa",
         "death": "regra", "rule": "regra"}


def run_check(c: Campaign, actor: str, attr: str | None, dc_spec: str, *, rank_of: str | None = None, mode: str = "normal",
              vs: str | None = None, vs_rank: str | None = None, bonus: int = 0, purpose: str = "",
              turn: str | None = None, rng: Callable[[int], int] | None = None, use_pool: bool = False,
              skill: str | None = None, domain: str | None = None, tecnica: str | None = None, apara: bool = False,
              tecnica_alvo: str | None = None) -> dict:
    """``skill``: perícia de rules/checks.json#skills (dá o atributo e diz que arte soma rank). ``domain``: domínio do
    antecedente do PC que cobre a perícia (config.background.domain_skills) → vantagem (SM 5-A item 7). ``apara``: o alvo de
    --dc ac:<id> apara o feitiço com Quebra de Feitiço (rules/combat.json#defense.spells)."""
    u = c.universe
    ch = _who(c, actor, turn)
    if ch is None:
        raise EngineError("REF", f"ator inexistente: {actor}")
    skill_note, entry = None, None
    if skill:
        skill, entry = R.skill(u, skill)
        if attr and u.attribute(attr) != entry["attribute"]:
            raise EngineError("SKILL_ATTRIBUTE", f"{entry['name']} usa {entry['attribute']}, não {u.attribute(attr)} (rules/checks.json#skills)")
        attr = entry["attribute"]
        if rank_of and rank_of != "none" and not R.skill_admits_art(entry, rank_of):
            raise EngineError("SKILL_ART", f"{rank_of} não soma rank em {entry['name']} (arts: {entry.get('arts') or 'nenhuma'}; rules/checks.json#skills)")
        skill_note = f"{entry['name']} → {attr} (rules/checks.json#skills)"
    if not attr:
        raise EngineError("BAD_ARGS", "informe --attr ou --skill")
    domain_note = None
    if domain:
        bg = (c.meta.get("config") or {}).get("background") or {}
        declared = next((d for d in bg.get("domains") or [] if R.fold(d) == R.fold(domain)), None)
        covered = next((v for k, v in (bg.get("domain_skills") or {}).items() if R.fold(k) == R.fold(domain)), [])
        if not skill or actor != c.meta.get("player_character") or declared is None or skill not in covered:
            raise EngineError("ANTECEDENT_DOMAIN", f"o antecedente dá vantagem só ao PC, com --skill, num domínio de config.background.domains "
                                                   f"que cubra a perícia em config.background.domain_skills (declarados: "
                                                   f"{bg.get('domain_skills') or bg.get('domains') or 'nenhum'}; SM 5-A item 7)")
        mode = _with_adv(mode)
        domain_note = f"antecedente: {declared} → vantagem (SM 5-A item 7; config.background.domain_skills)"
    style_note, smech = None, {}
    if tecnica:
        style_note, smech = _style(u, ch, actor, tecnica)
        mode = _with_adv(mode, smech)
    attr = u.attribute(attr)
    base_value = int(ch["stats"]["attributes"][attr])
    value, notes = R.effective_attribute(u, ch, attr)
    touki_bonus = value - base_value
    mod = R.modifier(u, value)
    rank = actor_rank(ch, rank_of, u)
    rank_bonus = R.attack_bonus(u, rank) if rank else 0
    if rank_bonus == "narrative":
        rank_bonus = 0
    trade, trade_bonus = None, 0
    if entry and entry.get("social"):  # quem age também soma o ofício (forms.social_vs_sheet; decisão do autor, 2026-10-19)
        table = u.rules("checks")["social_dc"]
        trade = (ch.get("profile") or {}).get("social_category") or "comum"
        if trade not in table or trade == "source":
            raise EngineError("SOCIAL_CATEGORY", f"{actor}: profile.social_category '{trade}' não é categoria "
                                                 f"({', '.join(sorted(k for k in table if k != 'source'))})")
        trade_bonus = int(table[trade].get("training", 0))
    spec = str(dc_spec).split(":")
    if entry and entry.get("against") == "pessoa" and (spec[0] in ("threat", "mundo", "fixed") or spec[0].isdigit()):
        cats = ", ".join(k for k in u.rules("checks")["social_dc"] if k != "source")
        raise EngineError("DC_WRONG_FORM", f"{entry['name']} sempre tem alguém do outro lado: a CD é a passiva de quem resiste, "
                                           f"--dc vs:<id> (ficha) ou vs:<categoria> ({cats}); grupo: vs:a,b,comum (a maior). A ameaça "
                                           f"mede monstro, não quem olha (SM §35; rules/checks.json#forms; achado klein_caelwyn T000146)")
    casual_gap = int((u.rules("attributes").get("task_bands") or {}).get("casual_if_gap_at_least", 2))
    if (spec[0].isdigit() or spec[0] == "fixed") and R.band_index(u, value) >= casual_gap:
        # achado do Grok Bot, dante T000204: CON 24 com --dc 12 rolou, e o feito casual nem foi medido (klein T000125, o outro)
        raise EngineError("DC_HAND_CASUAL", f"{attr} {value} pode fazer isto sem esforço (feito casual, SM §6), e a CD à mão não diz "
                                            f"a faixa da tarefa: --dc mundo:<rank> (ninguém resiste), social:<categoria>, vs:<quem> "
                                            f"ou passive:<quem>:<ATR> (rules/attributes.json#task_bands)")
    task_band = None
    if spec[0] == "vs":
        (dc, dc_note, task_band), manual_dc = _vs_dc(c, str(dc_spec), entry, turn), False
    else:
        dc, dc_note, manual_dc = resolve_dc(c, dc_spec, turn)
    if spec[0] in ("threat", "mundo"):
        dc_note += " · contra o mundo: ninguém resiste (se alguém resiste: --dc vs:<quem>)"
    if manual_dc and skill and entry.get("hidden_dc"):  # achado klein_caelwyn T000125: CD 18 à mão contra a passiva 13 da autora
        dc_note += f" · se alguém escondeu, a CD é a passiva dele: --dc {entry['hidden_dc']} (rules/checks.json#skills)"
    is_pc = actor == c.meta.get("player_character")

    prov = ([skill_note] if skill_note else []) + [f"{attr} {base_value}{(' ' + ' '.join(notes)) if notes else ''} → mod {mod:+d} (ficha {actor})"]
    if domain_note:
        prov.append(domain_note)
    if style_note:
        prov.append(style_note)
    if rank:
        prov.append(f"rank {rank_of}={rank} → {int(rank_bonus):+d} (ficha; rules/ranks.json#attack_bonus)")
    if trade_bonus:
        prov.append(f"ofício {trade} {trade_bonus:+d} (ficha {actor}; rules/checks.json#forms.social_vs_sheet)")
    if bonus:
        prov.append(f"bônus {bonus:+d} ⚠️ À MÃO")
    prov.append(dc_note)

    scale = "normal"
    world = not vs and not vs_rank and rank and spec[0] in ("threat", "mundo") and len(spec) > 1
    if world:
        vs_rank = spec[1]  # a CD de ameaça já diz o rank da tarefa: faixa inferior é narrativa (gm_conduct §9, SM §34)
    if vs or vs_rank:  # sem alvo com ficha (rastro, fechadura, tarefa), --vs-rank sozinho também resolve por escala
        # grupo de extras sem ficha resiste pela categoria do --dc vs: (achado do Grok Bot, dante_silverhawk T000104)
        target = {} if vs and _group_known(c, vs, turn) else _who(c, vs, turn) if vs else {}
        if target is None:
            raise EngineError("REF", f"alvo inexistente: {vs}" + ("" if not vs.startswith("_group_") else
                                                                 " (grupo sem saber gravado: know _group_<nome> … --group)"))
        trank = target_rank(c, target, rank_of, vs_rank)
        scale = R.scale_resolution(u, rank, trank)
        if world and scale != "auto_success":  # sem oponente a CD já mede a tarefa (decisão do autor, 2026-10-20)
            scale = "normal"
        prov.append(f"escala: {rank or '—'} vs {trank or '—'} → {scale} (rules/ranks.json#scale_resolution" +
                    ("; mundo sem oponente: só o piso narrativo)" if world else ")"))

    gap, why = 0, ""
    if scale == "auto_success":
        gap, why = u.rank_index(rank) - u.rank_index(trank), "ranks acima"
    else:  # SM §6: tarefa de faixa inferior = narrativo; a faixa sai da CD de tabela ou do atributo de quem resiste
        tb = task_band if spec[0] == "vs" else R.task_band(u, dc_spec)
        if tb is None and spec[0] == "passive" and len(spec) > 2:
            opp = _who(c, spec[1], turn)
            tb = R.band_index(u, R.effective_attribute(u, opp, u.attribute(spec[2]))[0]) if opp else None
        tbs = u.rules("attributes").get("task_bands", {})
        if tb is not None and R.band_index(u, value) - tb >= int(tbs.get("casual_if_gap_at_least", 2)):
            names = [b["category"] for b in u.rules("attributes")["scale_bands"]]
            scale, gap, why = "auto_success", R.band_index(u, value) - tb, "faixas acima"
            prov.append(f"faixa: {attr} {value} ({names[R.band_index(u, value)]}) vs tarefa '{names[tb]}' → {gap} faixas acima: "
                        f"feito casual, sem dado (SM §6; rules/attributes.json#task_bands)")

    if is_pc and (spec[0] == "social" or (spec[0] == "vs" and entry.get("social"))):
        ids = [w for w in spec[-1].split(",") if spec[0] == "vs" and c.character(w.strip())]  # quem tem ficha resiste de fato
        _guard_social_check(c, turn, skill, attr, vs or (ids[0] if ids else None), rolls=scale != "auto_success")

    total_mod = mod + int(rank_bonus) + trade_bonus + int(bonus)
    record = {"actor": actor, "purpose": purpose, "attribute": attr, "dc": dc, "dc_basis": dc_note, "manual": manual_dc or bool(bonus),
              # derivada = saiu de ficha ou tabela sem escolha; :N na faixa social é escolha (métrica do piloto, plano_cd §3)
              "form": FORMS.get(spec[0], "mao"), "derived": not manual_dc and not (spec[0] == "social" and len(spec) > 2)}
    if skill:
        record["skill"] = skill
    if vs:
        record["vs"] = vs
    if str(dc_spec).split(":")[0] == "death":
        record["death_save"] = True
    if scale == "auto_success":
        mband = R.gap_band(u, gap)
        record.update({"formula": None, "dice": [], "kept": None, "modifier": total_mod, "total": None, "margin": None,
                       "degree": "auto_success", "source": "scale", "band": mband["name"]})
        line = f"🎲 {attr}: sem rolagem — {DEGREE_PT['auto_success']} vs CD {dc} · {mband['name']} ({gap} {why})"
    else:
        if scale == "advantage":
            mode = _with_adv(mode)
        elif scale == "disadvantage":
            mode = _with_dis(mode)
        expr = f"1d20{total_mod:+d}"
        finish = None
        source = "engine"
        if use_pool:
            rng, finish = dice_mod.pool_rng(c.root)
        res = dice_mod.roll(expr, mode=mode, rng=rng)
        if finish:
            used = finish()
            source = f"pool#{used[0]:04d}"
        degree = R.degree(u, res["total"], dc, res["natural"])
        margin = res["total"] - dc
        record.update({"formula": expr, "mode": mode, "dice": res["dice"], "kept": res["kept"], "modifier": total_mod,
                       "total": res["total"], "margin": margin, "degree": degree, "source": source})
        dice_txt = f"[{', '.join(map(str, res['dice']))}]" + (f"→{res['kept']}" if mode != "normal" else "")
        adv = MODE_PT.get(mode, "")
        line = f"🎲 {attr} {expr}{adv} = {dice_txt}{total_mod:+d} = {res['total']} vs CD {dc} → {DEGREE_PT[degree]} (margem {margin:+d})"
        mband = R.margin_band(u, margin) if margin >= 0 else None
        if mband:
            record["band"] = mband["name"]
            line += f" · {mband['name']}"
        if source == "engine":
            log = dice_mod.append_log(c.root, {"expr": expr, "mode": mode, "dice": res["dice"], "kept": res["kept"],
                                               "modifier": total_mod, "total": res["total"], "source": "engine",
                                               "purpose": purpose, "turn": turn, "actor": actor})
            record["log_id"] = log["id"]
    record["provenance"] = " · ".join(prov)
    defense = None
    if apara:
        if spec[0] != "ac" or len(spec) < 2 or not rank:
            raise EngineError("BAD_ARGS", "--apara no check é só contra feitiço que ataca a CA: --rank-of <disciplina> --dc ac:<alvo> "
                                          "(Quebra de Feitiço; golpe físico é engine attack --apara)")
        if record["degree"] in ("success", "critical_success"):
            defense = _defend(c, turn, rng, how="apara", attacker=actor, att=ch, att_rank=rank, tmech=smech, defender=spec[1],
                              de=_who(c, spec[1], turn), target=spec[1], hit_total=record["total"], natural=record["kept"],
                              tecnica_alvo=tecnica_alvo, spell_rank=rank)
            record["defended"] = defense["defended"]
    band, impact = R.attribute_band(u, value)
    scale_line = f"📏 {attr} {value}: {band}" + (f" — {impact}" if impact else "") + " (rules/attributes.json: narrar a faixa, nunca abaixo)"
    if attr == "AGI" and R.speed(u, ch):
        scale_line += f" · {R.speed(u, ch)}"
    out = {"line": line, "provenance": "⚙️ " + record["provenance"], "roll": record, "scale": scale_line}
    if mband:  # a folga mede a escala: o narrador entrega a faixa, nem mais nem menos (rules/checks.json#margin_bands)
        out["band"] = f"📐 {mband['name']}: {mband['means']}"
        medium = u.rules("checks")["margin_bands"].get("medium") or {}
        if mband["name"] in (medium.get("bands") or []):  # por onde sai a folga (achado do Grok Bot, dante T000205/T000208)
            out["band"] += f" · por onde: {medium['rule']}"
        if scale == "auto_success" and rank and why == "ranks acima":
            out["band"] += f" · a sério: {(u.rules('ranks').get('impact_scale') or {}).get(rank, '')}"
    casual = ((ch.get("stats") or {}).get("casual_feats") or {}).get(attr) if why == "faixas acima" else None
    if casual:
        out["casual"] = "✨ feito casual da ficha: " + " · ".join(casual)
    if is_pc and record["degree"] in ("failure", "critical_failure"):  # falha é menos efeito, não o oposto (degrees.failure_meaning)
        out["failure"] = "↪️ " + u.rules("checks")["degrees"]["failure_meaning"]
    if defense:
        out["defense"] = "\n".join(defense["lines"])
    if turn:
        attach_roll(c, turn, record)
        if defense and defense["record"]:
            attach_roll(c, turn, defense["record"])
    return out


def _contest_rank(u, ch: dict, kind: str | None, rank_of: str | None) -> tuple[str | None, str | None]:
    """(arte, rank) que soma na disputa: 'espada', 'disciplina' (a pedida ou a maior) ou 'arte' (a pedida ou a maior de todas)."""
    ab = ch.get("abilities") or {}
    arts = {} if kind in (None, "espada") else dict(ab.get("disciplines") or {})
    if kind in ("espada", "arte") and (ab.get("sword") or {}).get("rank"):
        arts["espada"] = ab["sword"]["rank"]
    if rank_of:
        return (rank_of, arts[rank_of]) if rank_of in arts else (None, None)
    return max(arts.items(), key=lambda kv: u.rank_index(kv[1])) if arts else (None, None)


def run_contest(c: Campaign, actor: str, case: str, vs: str, *, attr: str | None = None, vs_attr: str | None = None,
                rank_of: str | None = None, vs_rank_of: str | None = None, mode: str = "normal", purpose: str = "",
                turn: str | None = None, rng: Callable[[int], int] | None = None, seed: str | None = None) -> dict:
    """Forma disputa (rules/checks.json#forms, #contests): os dois fazem a mesma coisa, d20 contra d20, só nos casos da lista
    (os do SM e os de mesa com fonte). Quem age precisa superar o total do outro (CD = total dele + 1); o empate segue o 'tie'
    do caso. A escala vem antes: rank da arte, ou a faixa do atributo no caso sem arte. Com ``seed`` (o id do agendado de
    disputa), o dado sai fixo pela semente e não vai ao log: refazer o apply não rerrola, e quem audita refaz pela semente."""
    if seed:
        gen = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16))
        rng = lambda sides: gen.randint(1, sides)  # noqa: E731
    u = c.universe
    table = u.rules("checks").get("contests") or {}
    social = u.rules("checks")["social_dc"]
    spec = table.get(case)
    if not isinstance(spec, dict):
        raise EngineError("CONTEST_UNKNOWN", f"disputa fora da lista: {case} "
                                             f"({', '.join(k for k, v in table.items() if isinstance(v, dict))}; rules/checks.json#contests)")
    allowed = [u.attribute(a) for a in spec["attributes"]]
    sides = []
    for who, a, r_of in ((actor, attr, rank_of), (vs, vs_attr, vs_rank_of)):
        ch = _who(c, who, turn)
        if ch is None:
            raise EngineError("REF", f"inexistente: {who} (dois sem ficha e sem o PC agir: rules/checks.json#contests.extras)")
        if a and u.attribute(a) not in allowed:
            raise EngineError("CONTEST_ATTRIBUTE", f"'{case}' usa {'/'.join(allowed)}, não {u.attribute(a)} (rules/checks.json#contests)")
        a = u.attribute(a) if a else max(allowed, key=lambda x: R.effective_attribute(u, ch, x)[0])
        value = R.effective_attribute(u, ch, a)[0]
        art, rank = _contest_rank(u, ch, spec.get("rank"), r_of)
        rb = R.attack_bonus(u, rank) if rank else 0
        school, smech = _school(u, ch)
        cb = int((smech.get("contest_bonus") or {}).get(case, 0))  # Deus-Norte: +fintas/desarmes (SM §19)
        cat = (ch.get("profile") or {}).get("social_category") or "comum"
        tb = int((social.get(cat) or {}).get("training", 0)) if spec.get("training") else 0  # debate: o ofício soma
        sides.append({"who": who, "attr": a, "value": value, "mod": R.modifier(u, value) + (0 if rb == "narrative" else int(rb)) + cb + tb,
                      "art": art, "rank": rank, "note": f"{who}: {a} {value} → {R.modifier(u, value):+d}"
                      + (f" · {art} {rank} → {int(rb):+d}" if rank and rb != "narrative" else "")
                      + (f" · escola {school} {cb:+d} (rules/swordsmanship.json#schools)" if cb else "")
                      + (f" · ofício {cat} {tb:+d}" if tb else "")})
    me, other = sides
    scale = R.scale_resolution(u, me["rank"], other["rank"]) if me["rank"] and other["rank"] else "normal"
    if spec.get("rank") is None:  # caso sem arte: a faixa do atributo é a escala (rules/attributes.json#task_bands)
        gap = R.band_index(u, me["value"]) - R.band_index(u, other["value"])
        far = int(u.rules("attributes")["task_bands"].get("casual_if_gap_at_least", 2))
        scale = "auto_success" if gap >= far else "disadvantage" if gap <= -far else "normal"
    prov = [f"disputa '{case}' ({spec.get('source')})", me["note"], other["note"]]
    if scale != "normal":
        prov.append(f"escala: {me['attr']} {me['value']} vs {other['value']} em faixas → {scale} (rules/attributes.json#task_bands)"
                    if spec.get("rank") is None else f"escala: {me['rank']} vs {other['rank']} → {scale} (rules/ranks.json#scale_resolution)")
    base = {"purpose": purpose or f"disputa {case}", "form": "disputa", "derived": True, "contest": case}
    if scale == "auto_success":
        record = dict(base, actor=actor, attribute=me["attr"], vs=vs, dc=None, dc_basis=f"disputa '{case}': 2+ ranks acima, sem dado",
                      formula=None, dice=[], kept=None, modifier=me["mod"], total=None, margin=None, degree="auto_success", source="scale")
        out = {"line": f"🎲 disputa {case}: sem rolagem — {DEGREE_PT['auto_success']}", "provenance": "⚙️ " + " · ".join(prov), "roll": record}
        if turn:
            attach_roll(c, turn, record)
        return out
    mode = {"advantage": "adv", "disadvantage": "dis"}.get(scale, mode)
    rolls = []
    for side, m in ((other, "normal"), (me, mode)):
        expr = f"1d20{side['mod']:+d}"
        res = dice_mod.roll(expr, mode=m, rng=rng)
        log = {} if seed else dice_mod.append_log(c.root, {"expr": expr, "mode": m, "dice": res["dice"], "kept": res["kept"],
                                                           "modifier": side["mod"], "total": res["total"], "source": "engine",
                                                           "purpose": base["purpose"], "turn": turn, "actor": side["who"]})
        rolls.append(dict(base, actor=side["who"], attribute=side["attr"], formula=expr, mode=m, dice=res["dice"], kept=res["kept"],
                          modifier=side["mod"], total=res["total"], source=f"semente:{seed}" if seed else "engine",
                          log_id=log.get("id"), natural=res["natural"]))
    theirs, mine = rolls
    dc = theirs["total"] + 1
    degree = R.degree(u, mine["total"], dc, mine.pop("natural"))
    theirs.pop("natural")
    margin = mine["total"] - theirs["total"]
    mine.update({"vs": vs, "dc": dc, "dc_basis": f"CD {dc} = total de {vs} ({theirs['total']}) + 1: precisa superar (disputa '{case}')",
                 "degree": degree, "margin": margin})
    line = (f"🎲 disputa {case}: {actor} {mine['formula']} = [{', '.join(map(str, mine['dice']))}] = {mine['total']} × {vs} "
            f"{theirs['formula']} = [{', '.join(map(str, theirs['dice']))}] = {theirs['total']} → {DEGREE_PT[degree]} (margem {margin:+d})")
    out = {"line": line, "provenance": "⚙️ " + " · ".join(prov), "roll": mine, "opponent_roll": theirs}
    if spec.get("effect") and degree in ("success", "critical_success"):
        out["effect"] = f"🎯 {spec['effect']}"
    if margin == 0:
        out["tie"] = f"⚖️ empate: {spec['tie']}"
    elif spec.get("through_margin") is not None:
        out["tie"] = (f"⚡ margem {abs(margin)} ≥ {spec['through_margin']}: a técnica vencedora atravessa" if abs(margin) >= int(spec["through_margin"])
                      else f"⚖️ margem {abs(margin)} < {spec['through_margin']}: {spec['tie']}")
    if turn:
        attach_roll(c, turn, theirs)
        attach_roll(c, turn, mine)
    return out


MODE_PT = {"adv": " (vantagem)", "adv3": " (vantagem dupla)", "dis": " (desvantagem)"}


def _with_adv(mode: str, mech: dict | None = None) -> str:
    """Soma uma vantagem: não acumula, anula a desvantagem; advantage.dice 3 = vantagem dupla (3d20, o maior)."""
    if mode == "dis":
        return "normal"
    double = mode == "adv3" or int(((mech or {}).get("advantage") or {}).get("dice", 2)) == 3
    return "adv3" if double else "adv"


def _with_dis(mode: str) -> str:
    return "normal" if mode in ("adv", "adv3") else "dis"


def _style(u, ch: dict, actor: str, tecnica: str) -> tuple[str, dict]:
    """Estilo declarado (--tecnica, --tecnica-alvo): técnica da ficha com mechanics.advantage; devolve a linha de procedência
    e a mecânica inteira (catálogo + ficha)."""
    tech = next((t for t in (ch.get("abilities") or {}).get("techniques", []) or []
                 if isinstance(t, dict) and R.fold(t.get("name") or "") == R.fold(tecnica)), None)
    mech = R.technique_mechanics(u, tech) if tech else {}
    adv = mech.get("advantage")
    if not isinstance(adv, dict):
        raise EngineError("TECHNIQUE", f"{actor}: '{tecnica}' não é técnica da ficha com mechanics.advantage "
                                       f"(Estilo; rules/swordsmanship.json#technique_mechanics)")
    return (f"estilo {tech['name']}: vantagem{' dupla' if int(adv.get('dice', 2)) == 3 else ''} quando {adv.get('when')} "
            f"(contra-jogo: {adv.get('counter')}; o GM atesta a condição"
            + (f"; limite: {mech['limit']}" if mech.get("limit") else "") + "; rules/swordsmanship.json#technique_mechanics)"), mech


def _check_engagement(c: Campaign, attacker: str, target: str, weapon: str | None, oportunidade: bool) -> None:
    """Golpe corpo a corpo num encontro ativo que marca engajamento exige o alvo em corpo a corpo (rules/combat.json#engagement);
    o ataque de oportunidade também (o alvo está saindo, e a saída só grava no turno)."""
    enc = c.load("world/encounter.json", {}) or {}
    me = next((p for p in enc.get("participants", []) or [] if isinstance(p, dict) and p.get("id") == attacker), None)
    if not enc.get("active") or me is None or "engaged" not in me or weapon in RANGED_WEAPONS:
        return
    if target not in me["engaged"]:
        raise EngineError("NOT_ENGAGED", f"{target} não está em corpo a corpo com {attacker} (world/encounter.json engaged: "
                                         f"{me['engaged'] or 'ninguém'}): ande uma zona antes (rules/combat.json#engagement)"
                                         + ("; oportunidade só contra quem sai do corpo a corpo" if oportunidade else ""))


def _feinted(c: Campaign, turn: str | None, attacker: str, target: str) -> bool:
    """O alvo comprou a finta de quem ataca neste turno e ainda não levou o golpe seguinte (rules/checks.json#contests.finta)."""
    from .apply import turn_rel

    rolls = (c.load(turn_rel(c, turn), {}) if turn else {}).get("rolls", []) or []
    won = [i for i, r in enumerate(rolls) if r.get("contest") == "finta" and r.get("actor") == attacker and r.get("vs") == target
           and r.get("degree") in ("success", "critical_success", "auto_success")]
    return bool(won) and not any(r.get("attack") and r.get("actor") == attacker and r.get("purpose") == f"ataque em {target}"
                                 for r in rolls[won[-1] + 1:])


def _defend(c: Campaign, turn: str | None, rng, *, how: str, attacker: str, att: dict, att_rank: str | None, tmech: dict,
            defender: str, de: dict, target: str, hit_total: int, natural: int | None, tecnica_alvo: str | None = None,
            defesa_total: bool = False, spell_rank: str | None = None) -> dict:
    """Defesa ativa contra o golpe que acertou (rules/combat.json#defense): aparar (rank de espada) ou esquivar (AGI, sem rank).
    Devolve {defended, lines, record}; record None quando não houve dado."""
    u = c.universe
    verb = "aparar" if how == "apara" else "esquivar"
    drank = actor_rank(de, "espada") if how == "apara" else target_rank(c, de, None, None)
    parry_with = None
    if how == "apara" and not drank:  # apara pela disciplina do traço (rules/combat.json#defense.parry_with)
        ptid, pdisc = _trait_mechanic(u, de, "parry_with")
        drank = R.discipline_rank(u, de, pdisc) if ptid else None
        parry_with = f"apara com {pdisc}={drank} (traço {ptid}; rules/combat.json#defense.parry_with)" if drank else None
    if how == "apara" and not drank:
        raise EngineError("PARRY_NO_SWORD", f"{defender} não tem rank de espada: não apara (a reação dele é --esquiva; rules/combat.json#defense)")
    if spell_rank is not None:
        if not any(R.technique_mechanics(u, t).get("parries_spells") for t in (de.get("abilities") or {}).get("techniques", []) or []
                   if isinstance(t, dict)):
            raise EngineError("PARRY_SPELL", f"{defender}: feitiço só se apara com técnica parries_spells (Quebra de Feitiço); "
                                             f"ninguém esquiva feitiço por esta regra (rules/combat.json#defense.spells)")
        if u.rank_index(spell_rank) > u.rank_index(drank):
            return {"defended": False, "record": None,
                    "lines": [f"🛡️ feitiço {spell_rank} acima da espada {drank} de {defender}: não se apara (Quebra de Feitiço, SM §20)"]}
    if natural == 20:
        return {"defended": False, "record": None, "lines": [f"🛡️ 20 natural: golpe perfeito, {defender} não pode {verb} "
                                                              f"(rules/combat.json#defense.no_defense)"]}
    if defender == target and _feinted(c, turn, attacker, target):
        return {"defended": False, "record": None, "lines": [f"🎭 {target} comprou a finta de {attacker}: não pode {verb} este golpe "
                                                              f"(rules/checks.json#contests.finta)"]}
    if tmech.get("ignores_parry_below") and att_rank and drank and u.rank_index(drank) < u.rank_index(att_rank):
        return {"defended": False, "record": None, "lines": [f"⚡ golpe mais rápido que a reação: {defender} ({drank}) abaixo de "
                                                              f"{att_rank} não pode {verb} (Golpe da Luz, SM §20)"]}
    dschool, dmech = _school(u, de)
    aschool, amech = _school(u, att)
    mode, prov, all_reactions = "normal", [parry_with] if parry_with else [], defesa_total
    if how == "apara" and dmech.get("parry_advantage"):
        if amech.get("denies_parry_advantage"):
            prov.append(f"escola {aschool} de {attacker}: mais rápido que a reação, sem a vantagem de {dschool} (SM §20)")
        else:
            mode = _with_adv(mode)
            prov.append(f"escola {dschool}: aparar com vantagem (SM §19)")
    if tecnica_alvo:
        line, smech = _style(u, de, defender, tecnica_alvo)
        mode = _with_adv(mode, smech)
        prov.append(line)
        all_reactions = all_reactions or bool(smech.get("all_reactions"))
    if defesa_total:
        mode = _with_adv(mode)
        prov.append("defesa total: gastou a ação principal em se defender (rules/combat.json#defense.total_defense)")
    scale = R.scale_resolution(u, drank, att_rank)
    if scale == "auto_success":
        return {"defended": True, "record": None, "lines": [f"🛡️ {defender} ({drank}) 2+ ranks acima de {att_rank}: "
                                                             f"{'aparado' if how == 'apara' else 'esquivado'} sem dado (SM §34)"]}
    mode = _with_adv(mode) if scale == "advantage" else _with_dis(mode) if scale == "disadvantage" else mode
    if scale != "normal":
        prov.append(f"escala: {drank} vs {att_rank} → {scale} (rules/ranks.json#scale_resolution)")
    if how == "apara":
        attr = max(("FOR", "AGI"), key=lambda a: R.effective_attribute(u, de, a)[0])
        rb = R.attack_bonus(u, drank)
        rb = 0 if rb == "narrative" else int(rb)
    else:
        attr, rb = "AGI", 0
    value = R.effective_attribute(u, de, attr)[0]
    dmod = R.modifier(u, value) + rb
    prov.insert(0, f"{attr} {value} → {R.modifier(u, value):+d}" + (f" · espada {drank} → {rb:+d}" if rb else "") + f" (ficha {defender})")
    rec = _engine_roll(c, f"1d20{dmod:+d}", f"{verb} golpe de {attacker}", turn, defender, rng, mode)
    rec.pop("_natural")
    margin = rec["total"] - hit_total
    defended = margin >= 0
    rec.update({"defense": how, "vs_total": hit_total, "margin": margin, "defended": defended, "provenance": " · ".join(prov)})
    done = ("aparado" if how == "apara" else "esquivado") if defended else "passa"
    lines = [f"🛡️ {defender} {'apara' if how == 'apara' else 'esquiva'}: {rec['formula']}{MODE_PT.get(mode, '')} = "
             f"[{', '.join(map(str, rec['dice']))}] = {rec['total']} vs golpe {hit_total} → {done} (margem {margin:+d})",
             "⚙️ " + rec["provenance"]]
    if not all_reactions:
        lines.append(f"⏳ reação de {defender} gasta nesta rodada (rules/combat.json#defense.reaction)")
    counter = dmech.get("counter_on_parry")
    if how == "apara" and defended and isinstance(counter, dict) and margin >= int(counter.get("margin", 0)):
        lines.append(f"↩️ contra-ataque: folga {margin} ≥ {counter['margin']} ({dschool}, SM §19): {defender} golpeia {attacker} agora, "
                     f"fora do turno — engine attack --attacker {defender} --target {attacker}")
    return {"defended": defended, "lines": lines, "record": rec}


def _effective_attr(u, ch: dict, attr: str) -> tuple[int, int]:
    """(valor da ficha, bônus efetivo) — Touki em FOR/AGI/VIT e traços com mecânica (rules.effective_attribute)."""
    base = int(ch["stats"]["attributes"][attr])
    value, _ = R.effective_attribute(u, ch, attr)
    return base, value - base


def _school(u, ch: dict) -> tuple[str | None, dict]:
    return R.school_mechanics(u, ch)


def _engine_roll(c: Campaign, expr: str, purpose: str, turn: str | None, actor: str | None, rng, mode: str = "normal") -> dict:
    res = dice_mod.roll(expr, mode=mode, rng=rng)
    rec = {"formula": res["expr"], "mode": mode, "dice": res["dice"], "kept": res["kept"], "modifier": res["modifier"],
           "total": res["total"], "source": "engine", "purpose": purpose, "actor": actor}
    log = dice_mod.append_log(c.root, {"expr": res["expr"], "mode": mode, "dice": res["dice"], "kept": res["kept"], "modifier": res["modifier"],
                                       "total": res["total"], "source": "engine", "purpose": purpose, "turn": turn, "actor": actor})
    rec["log_id"] = log["id"]
    rec["_natural"] = res["natural"]
    return rec


def run_initiative(c: Campaign, actors: list[str], *, turn: str | None = None, rng: Callable[[int], int] | None = None) -> dict:
    """d20 + mod(AGI, com Touki) + bônus de escola (rules/combat.json#initiative, swordsmanship.json#schools)."""
    u = c.universe
    results, lines = [], []
    missing = [a for a in actors if _who(c, a, turn) is None]
    if missing:  # valida tudo antes de rolar: comando que falha não deixa dado pela metade no turno
        raise EngineError("REF", f"ator inexistente: {', '.join(missing)}")
    for actor in actors:
        ch = _who(c, actor, turn)
        base, touki = _effective_attr(u, ch, "AGI")
        mod = R.modifier(u, base + touki)
        school, mech = _school(u, ch)
        sbonus = int(mech.get("initiative", 0))
        prov = [f"AGI {base}{f' {touki:+d} efetivo' if touki else ''} → mod {mod:+d} (ficha {actor})"]
        if sbonus:
            prov.append(f"escola {school} {sbonus:+d} (rules/swordsmanship.json#schools)")
        for t in (ch.get("abilities") or {}).get("techniques", []) or []:
            tb = int(R.technique_mechanics(u, t).get("initiative", 0) or 0) if isinstance(t, dict) else 0
            if tb:
                sbonus += tb
                prov.append(f"técnica {t.get('name')} {tb:+d} (rules/swordsmanship.json#technique_mechanics)")
        rec = _engine_roll(c, f"1d20{mod + sbonus:+d}", "iniciativa", turn, actor, rng)
        rec.pop("_natural")
        rec.update({"initiative": True, "provenance": " · ".join(prov)})
        if turn:
            attach_roll(c, turn, rec)
        results.append(rec)
        lines.append(f"🎲 iniciativa {actor}: {rec['formula']} = [{rec['dice'][0]}]{rec['modifier']:+d} = {rec['total']}  ⚙️ {rec['provenance']}")
    order = [r["actor"] for r in sorted(results, key=lambda r: (-r["total"], -r["modifier"]))]
    lines.append("➡️ ordem: " + " → ".join(order))
    for actor in order:  # o que cada um tem na mão, para o Estilo não sumir da luta (achado do Dev: 4 ataques do Klein, 0 com Estilo)
        lines.append(f"🎴 {actor}: {_kit(c.universe, _who(c, actor, turn))}")
    pc, sides = c.meta.get("player_character"), encounter_sides(c, turn)
    if pc in actors and sides.get(pc):  # a escala que não deixa o PC vencer sem dado (recado nº 3 do Designer; SM §34)
        mine = target_rank(c, _who(c, pc, turn), None, None)
        even = []
        for foe in [a for a in actors if sides.get(a) and sides[a] != sides[pc]]:
            theirs = target_rank(c, _who(c, foe, turn), None, None)
            if R.attack_scale(u, mine, theirs) in ("normal", "disadvantage", "auto_failure"):
                even.append(f"{foe} ({theirs or '—'})")
        if even:
            lines.append(f"☠️ luta pela escala plena: {pc} ({mine or '—'}) vs {', '.join(even)}; morte possível, diga ao jogador no "
                         f"OOC antes da decisão")
    return {"line": "\n".join(lines), "order": order, "rolls": results}


def _kit(u, ch: dict) -> str:
    """Reação e Estilos da ficha (rules/combat.json#defense; swordsmanship.json#technique_mechanics)."""
    srank = actor_rank(ch, "espada")
    kit = [f"reação: {'--apara (espada ' + srank + ') ou ' if srank else ''}--esquiva"]
    for t in (ch.get("abilities") or {}).get("techniques", []) or []:
        adv = R.technique_mechanics(u, t).get("advantage") if isinstance(t, dict) else None
        if isinstance(adv, dict):
            kit.append(f"Estilo {t['name']} (quando {adv.get('when')})")
    return " · ".join(kit)


LIGHT_WEAPONS = ("adaga", "arco", "espada_curta")
RANGED_WEAPONS = ("arco",)
WEAPON_META = ("source", "note", "plus", "improvised_note")
BLUNT_WEAPONS = ("desarmado", "cajado", "improvisada")  # batem sem cortar: não letal sem desvantagem (combat.json#nonlethal)


def _double_dice(expr: str) -> str:
    """Crítico: dados em dobro, modificador não (combat.json#critical)."""
    return re.sub(r"(\d+)d(\d+)", lambda m: f"{2 * int(m.group(1))}d{m.group(2)}", expr)


def _trait_mechanic(u, ch: dict, key: str) -> tuple[str | None, object]:
    """Primeiro traço da ficha que declara ``mechanics.<key>``. Opt-in da ficha: nenhum traço do catálogo liga isso sozinho."""
    for t in (ch.get("abilities") or {}).get("traits", []) or []:
        if isinstance(t, dict) and R.trait_mechanics(u, t).get(key):
            return t.get("id"), R.trait_mechanics(u, t)[key]
    return None, None


def _pool_now(c: Campaign, turn: str | None, cid: str, ch: dict, path: str) -> int:
    """Valor da ficha somado aos ``inc`` já anexados ao turno proposto."""
    cur = ch
    for k in path.split("."):
        cur = cur[k]
    if not turn:
        return int(cur)
    from .apply import turn_rel

    file = f"entities/characters/{cid}.json"
    return int(cur) + sum(int(o.get("value", 0)) for o in c.load(turn_rel(c, turn), {}).get("state_changes", []) or []
                          if o.get("file") == file and o.get("path") == path and o.get("op") == "inc")


def _stage_inc(c: Campaign, turn: str, cid: str, path: str, value: int, reason: str) -> None:
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":  # o custo ia para o registro aplicado antes do attach_roll recusar (achado do Grok Bot)
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa custo a turno proposto ({turn})")
    data.setdefault("state_changes", []).append({"by": "rules", "op": "inc", "file": f"entities/characters/{cid}.json",
                                                 "path": path, "value": value, "reason": reason})
    c.write_now(rel, data)


def _heritage_cost(c: Campaign, ch: dict, discipline: str, rank: str) -> tuple[int, str]:
    """Custo do rank (ranks.json#mana_cost) × redutor da Herança quando a disciplina é de um poder herdado."""
    base = R.mana_cost(c.universe, rank)
    mult, src = heritage_cost_multiplier(c, ch) if heritage_power(ch, discipline) else (1.0, None)
    cost = max(1, math.ceil(base * mult))
    return cost, f"mana {base} (rules/ranks.json#mana_cost[{rank}])" + (f" × {mult} ({src})" if mult < 1 else "") + f" = {cost}"


def _weapon_damage(u, combat: dict, weapon: str, mod: int, sdmg: int, rank: str | None, art: str, school, mech: dict,
                   improvised: bool, discipline: str | None) -> tuple[list, int, bool, list[str]]:
    """O dano da arma: dados, fixo (desarmado), narrativo, e a procedência. O attack rola; o ☠️ lê o máximo sem dado."""
    prov: list[str] = []
    fixed, narrative = 0, False
    die = combat["weapon_damage"][weapon]
    flat = mod + sdmg
    # escola corpo a corpo (Deus-Norte: qualquer arma) trata o corpo como arma: o desarmado ganha o extra do rank
    body = "d" not in die and (bool(mech.get("unarmed_as_weapon")) or bool(discipline))
    extra = combat["sword_rank_extra_damage"].get(rank) if rank and ("d" in die or body) and not improvised else None
    if "d" in die:
        dmg_parts = [(f"{die}{flat:+d}" if flat else die, f"dano {weapon}")]
    elif extra and extra not in ("0", "narrative"):
        via = "Herança" if discipline else f"escola {school}"
        dmg_parts, extra = [(f"{extra}{int(die) + flat:+d}" if int(die) + flat else extra, f"dano {weapon} + extra {art} {rank} ({via})")], None
    else:
        dmg_parts = []
        fixed = max(0, int(die) + flat)  # dano fixo, sem dado (desarmado)
    if extra == "narrative":
        narrative = True
        prov.append(f"{art}={rank}: dano narrativo (rules/combat.json#sword_rank_extra_damage)")
    elif extra and extra != "0":
        dmg_parts.append((extra, f"extra {art} {rank}"))
    prov.append(f"dano {die} + mod {mod:+d}" + (f" + escola {school} {sdmg:+d}" if sdmg else "")
                + (f" + {extra} ({rank})" if extra and extra not in ("0", "narrative") else "")
                + (f" + extra {rank} (corpo como arma)" if body and dmg_parts else "") + " (rules/combat.json)")
    frac = float(mech.get("damage_dice_fraction", 0) or 0)
    groups = [(int(n), int(z)) for e, _ in dmg_parts for n, z in re.findall(r"(\d+)d(\d+)", e)]
    if frac and groups and int(sum(n for n, _ in groups) * frac):  # +dano que escala com o rank (estilo_bench D3c+25%)
        k = int(sum(n for n, _ in groups) * frac)
        dmg_parts.append((f"{k}d{max(groups)[1]}", f"escola {school}: +{frac:g} dos dados"))
        prov.append(f"escola {school}: +{k}d{max(groups)[1]} ({frac:g} dos dados do golpe; rules/swordsmanship.json#schools)")
    return dmg_parts, fixed, narrative, prov


def max_blow(c: Campaign, ch: dict) -> tuple[int, str] | None:
    """O maior dano de um golpe comum de ``ch``, sem crítico: monstro pela tabela, os outros pela melhor arma que carregam ou
    desarmados (rules/combat.json). None = dano narrativo, a escala decide.
    shortcut: sem arma conjurada por traço nem golpe da Herança; se o ☠️ falhar com eles, somar aqui."""
    u, combat = c.universe, c.universe.rules("combat")
    top = lambda expr: dice_mod.roll(expr, rng=lambda sides: sides)["total"]  # noqa: E731 — cada dado no máximo, sem log
    monster = ch.get("monster")
    if monster:
        return top(monster.get("damage", combat["monster_by_rank"][monster["guild_rank"]]["damage"])), "dano do monstro"
    carried = {i.get("weapon") for i in (ch.get("inventory") or {}).get("carried", []) or [] if isinstance(i, dict)}
    best = None
    for weapon in sorted(carried & set(combat["weapon_damage"]) - set(WEAPON_META) | {"desarmado"}):
        base, touki = _effective_attr(u, ch, u.attribute("AGI" if weapon in LIGHT_WEAPONS else "FOR"))
        school, mech = _school(u, ch)
        parts, fixed, narrative, _ = _weapon_damage(u, combat, weapon, R.modifier(u, base + touki), int(mech.get("damage", 0)),
                                                    actor_rank(ch, "espada"), "espada", school, mech,
                                                    weapon == "improvisada" and not mech.get("improvised_keeps_rank"), None)
        if narrative:
            return None
        total = fixed + sum(max(0, top(e)) for e, _ in parts)
        best = max(best or (total, weapon), (total, weapon))
    return best


def encounter_sides(c: Campaign, turn: str | None = None) -> dict[str, str]:
    """Lado de cada participante: o encounter.json, ou o que o turno proposto cria (o combat.start abre e rola junto)."""
    enc = c.load("world/encounter.json", {}) or {}
    if turn:
        from .apply import turn_rel

        for o in c.load(turn_rel(c, turn), {}).get("state_changes", []) or []:
            if o.get("file") == "world/encounter.json" and isinstance(o.get("value"), dict) and o["value"].get("participants"):
                enc = o["value"]
    return {p.get("id"): p.get("side") for p in enc.get("participants") or [] if isinstance(p, dict) and p.get("id")}


def _death_line(c: Campaign, turn: str | None, attacker: str, target: str, before: int, after: int) -> str | None:
    """☠️ quando o PV do PC ou de alguém do lado dele cruza o maior golpe de um inimigo que ainda age (recado nº 3 do Designer,
    decisão do autor, 2026-10-31; t330 do Grok Bot: quem avisa que há chance de morte é o Mestre). Uma vez por cruzamento."""
    pc = c.meta.get("player_character")
    sides = encounter_sides(c, turn)
    if not after or (target != pc and not (sides.get(target) and sides.get(target) == sides.get(pc))):
        return None
    foes = [w for w, s in sides.items() if s != sides.get(target)] if sides.get(target) else [attacker]
    blows = []
    for foe in foes:
        ch = _who(c, foe, turn)
        if ch and ch.get("status", "alive") == "alive" and int(((ch.get("stats") or {}).get("hp") or {}).get("current", 1)) > 0:
            blow = max_blow(c, ch)
            if blow:
                blows.append((blow[0], foe, blow[1]))
    if not blows:
        return None
    y, foe, how = max(blows)
    if not after <= y < before:
        return None
    return f"☠️ {target}: PV {after}; o golpe de {foe} chega a {y} (dano máx., {how}); diga ao jogador no OOC antes da decisão"


def run_attack(c: Campaign, attacker: str, target: str, *, weapon: str | None = None, attr: str | None = None,
               mode: str = "normal", turn: str | None = None, rng: Callable[[int], int] | None = None,
               nonlethal: bool = False, discipline: str | None = None, tecnica: str | None = None, apara: bool = False,
               esquiva: bool = False, tecnica_alvo: str | None = None, protetor: str | None = None, defesa_total: bool = False,
               oportunidade: bool = False) -> dict:
    """Ataque físico ou de monstro: acerto vs CA pela ficha e dano pelas tabelas (SM §34; rules/combat.json).

    Defesa ativa (rules/combat.json#defense): ``apara`` (rank de espada) ou ``esquiva`` (AGI) depois do acerto, com o Estilo de
    quem defende (``tecnica_alvo``), ``defesa_total`` e ``protetor`` (aliado que apara pelo alvo). ``oportunidade``: o golpe é a
    reação de quem tem o alvo saindo do corpo a corpo (rules/combat.json#engagement).

    Com ``--turn``, anexa as rolagens e a operação de PV com ``reason: roll:<ids>`` (para em 0).
    ``nonlethal``: PV 0 deixa o alvo 'estabilizado' (inconsciente), não 'morrendo'; lâmina ataca com desvantagem.
    ``discipline``: golpe carregado por técnica herdada (traço com ``heritage_strike``): rank e custo da disciplina.
    Alvo com traço ``always_on_barrier`` barra o golpe que pousa, depois do acerto e da reação (rules/origins.json#heritage.body_and_barrier)."""
    u = c.universe
    att, tgt = _who(c, attacker, turn), _who(c, target, turn)
    if att is None or tgt is None:
        raise EngineError("REF", f"ator ou alvo inexistente: {attacker} → {target}")
    combat = u.rules("combat")
    ac = int(tgt["stats"]["ac"])
    monster = att.get("monster")
    prov: list[str] = []
    tmech: dict = {}
    if apara and esquiva:
        raise EngineError("BAD_ARGS", "uma reação por golpe: --apara ou --esquiva (rules/combat.json#defense)")
    if (tecnica_alvo or defesa_total or protetor) and not (apara or esquiva):
        raise EngineError("BAD_ARGS", "--tecnica-alvo, --defesa-total e --protetor valem na defesa: com --apara ou --esquiva")
    if protetor and not apara:
        raise EngineError("BAD_ARGS", "o protetor apara pelo aliado (--apara); tomar o golpe no lugar dele é --target <protetor>")
    defender, de = target, tgt
    if protetor:
        de = _who(c, protetor, turn)
        if de is None:
            raise EngineError("REF", f"protetor inexistente: {protetor}")
        if de.get("location") != tgt.get("location"):
            raise EngineError("PROTECTOR_FAR", f"{protetor} ({de.get('location')}) não está no local de {target} ({tgt.get('location')}): "
                                               f"só apara por quem está ao alcance (rules/combat.json#defense.protector)")
        defender = protetor
    if tecnica_alvo:  # técnica inválida de quem defende recusa antes de qualquer dado
        _style(u, de, defender, tecnica_alvo)
    if tecnica:  # antes de qualquer custo: técnica inválida não deixa mana gasta no turno
        line, tmech = _style(u, att, attacker, tecnica)
        prov.append(line)
        mode = _with_adv(mode, tmech)
    if tmech.get("ignores_school_ac"):
        tschool, tsm = _school(u, tgt)
        cut = max(0, int(tsm.get("ac", 0)))
        if cut:
            ac -= cut
            prov.append(f"ignora a CA da escola {tschool} de {target}: −{cut} (Xeque Sujo, SM §20)")
    _check_engagement(c, attacker, target, weapon, oportunidade)
    if oportunidade:
        prov.append(f"ataque de oportunidade: {target} sai do corpo a corpo; reação de {attacker} gasta (rules/combat.json#engagement)")
    fixed = 0
    narrative = False
    if monster:
        rank = R.guild_rank_as_rank(u, monster["guild_rank"])
        table = combat["monster_by_rank"][monster["guild_rank"]]
        hit_mod = int(monster.get("attack", table["attack"]))
        dmg_parts = [(monster.get("damage", table["damage"]), "dano do monstro")]
        prov.append(f"monstro {monster['guild_rank']}: ataque {hit_mod:+d}, dano {dmg_parts[0][0]} (rules/combat.json#monster_by_rank)")
    else:
        if not weapon or weapon not in combat["weapon_damage"] or weapon in WEAPON_META:
            raise EngineError("BAD_WEAPON", f"--weapon ∈ {[k for k in combat['weapon_damage'] if k not in WEAPON_META]}")
        conjured = next((t.get("id") for t in (att.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)
                         and weapon in (lambda w: w if isinstance(w, list) else [w])(R.trait_mechanics(u, t).get("conjured_weapon"))), None)
        carried = any(isinstance(i, dict) and i.get("weapon") == weapon for i in (att.get("inventory") or {}).get("carried", []) or [])
        if weapon not in ("desarmado", "improvisada") and not conjured and not carried:
            raise EngineError("WEAPON_NOT_CARRIED", f"{attacker} não tem {weapon}: item com \"weapon\": \"{weapon}\" no inventário ou traço "
                                                    f"com mechanics.conjured_weapon (rules/combat.json#weapon_carried)")
        if conjured and not carried:
            prov.append(f"{weapon} conjurada pelo traço {conjured}: não é desarmada, some sem mana (rules/combat.json#weapon_carried)")
        attr = u.attribute(attr or ("AGI" if weapon in LIGHT_WEAPONS else "FOR"))
        base, touki = _effective_attr(u, att, attr)
        mod = R.modifier(u, base + touki)
        rank = actor_rank(att, "espada")
        art = "espada"
        if discipline:
            tid_, allowed = _trait_mechanic(u, att, "heritage_strike")
            power = heritage_power(att, discipline)
            drank = R.discipline_rank(u, att, discipline)
            if discipline not in (allowed or []) or not power or not drank:
                raise EngineError("HERITAGE_STRIKE", f"{attacker}: golpe carregado por '{discipline}' exige traço com "
                                                     f"mechanics.heritage_strike contendo a disciplina, técnica herdada nela e rank na ficha "
                                                     f"(rules/origins.json#heritage.body_and_barrier)")
            rank, art = drank, discipline
            cost, cost_note = _heritage_cost(c, att, discipline, rank)
            mana_now = _pool_now(c, turn, attacker, att, "stats.mana.current")
            if mana_now < cost:
                raise EngineError("NO_MANA", f"{attacker}: {cost_note} > mana {mana_now}")
            prov.append(f"golpe carregado por {power.get('name')} ({discipline}={rank}, traço {tid_}): {cost_note}")
            if turn:
                _stage_inc(c, turn, attacker, "stats.mana.current", -cost, f"heranca:{discipline}")
        rbonus = R.attack_bonus(u, rank) if rank else 0
        rbonus = 0 if rbonus == "narrative" else int(rbonus)
        school, mech = _school(u, att)
        improvised = weapon == "improvisada" and not discipline and not mech.get("improvised_keeps_rank")
        if improvised and rank:  # sem a proficiência do rank (5e); o Deus-Norte não perde (SM §19)
            rbonus = 0
            prov.append(f"arma improvisada: sem o bônus nem o extra de espada {rank} (rules/combat.json#weapon_damage.improvised_note)")
        sdmg = int(mech.get("damage", 0))
        hit_mod = mod + rbonus
        prov.append(f"{attr} {base}{f' {touki:+d} efetivo' if touki else ''} → mod {mod:+d} (ficha {attacker})")
        if rank:
            prov.append(f"{art}={rank} → {rbonus:+d} (rules/ranks.json#attack_bonus)")
        dmg_parts, fixed, narrative, more = _weapon_damage(u, combat, weapon, mod, sdmg, rank, art, school, mech, improvised,
                                                           discipline)
        prov += more
        if nonlethal and weapon not in BLUNT_WEAPONS:
            mode = _with_dis(mode)
            prov.append(f"não letal com {weapon}: desvantagem (de chapa; rules/combat.json#nonlethal)")
    trank = target_rank(c, tgt, "espada", None)
    # barreira sempre ligada do alvo (opt-in da ficha): golpe até o rank dela para sem custo; acima custa a mana do rank do golpe
    bid, bdisc = _trait_mechanic(u, tgt, "always_on_barrier")
    brank = R.discipline_rank(u, tgt, bdisc) if bid else None
    held = {x.get("id") for x in tgt.get("conditions", []) or [] if isinstance(x, dict)}
    off = [(t.get("name"), sorted(held & set(R.trait_mechanics(u, t).get("barrier_off_when") or [])))
           for t in (tgt.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)]
    off = [(name, conds) for name, conds in off if conds]
    if brank and off:  # a maldição escolhida desliga a barreira numa situação definida (origins.json#…always_on_barrier.off_when)
        prov.append(f"barreira de {target} desligada: {off[0][0]} ({', '.join(off[0][1])}; mechanics.barrier_off_when)")
        brank = None
    scale = R.attack_scale(u, rank, trank)
    prov.append(f"CA {ac} de {target} (ficha) · escala: {rank or '—'} vs {trank or '—'} → {scale}")
    if scale == "auto_failure":  # 3+ ranks abaixo: sem dado (ranks.json#scale_resolution; decisão do autor, 2026-10-19)
        return {"line": f"🗡️ {attacker} → {target}: o golpe não chega, sem dado ({SCALE_PT[scale]})\n⚙️ " + " · ".join(prov),
                "degree": "auto_failure", "damage": 0, "rolls": []}
    records = []
    if scale == "auto_success":
        hit = {"actor": attacker, "purpose": f"ataque em {target}", "dc": ac, "dc_basis": f"CA de {target} (ficha)", "formula": None,
               "dice": [], "kept": None, "modifier": hit_mod, "total": None, "margin": None, "degree": "auto_success", "source": "scale"}
        degree = "auto_success"
    else:
        if scale == "advantage":
            mode = _with_adv(mode)
        elif scale == "disadvantage":
            mode = _with_dis(mode)
        hit = _engine_roll(c, f"1d20{hit_mod:+d}", f"ataque em {target}", turn, attacker, rng, mode)
        natural = hit.pop("_natural")
        degree = R.degree(u, hit["total"], ac, natural)
        hit.update({"dc": ac, "dc_basis": f"CA de {target} (ficha)", "margin": hit["total"] - ac, "degree": degree})
    hit.update({"attack": True, "provenance": " · ".join(prov)})
    records.append(hit)
    lines = [f"🗡️ {attacker} → {target}: " + (f"{hit['formula']} = {hit['total']} vs CA {ac} → {DEGREE_PT[degree]}" if hit["formula"] else DEGREE_PT[degree]),
             "⚙️ " + hit["provenance"]]    # a folga mede a escala no golpe como no check; sem rolagem, a distância de ranks escolhe (rules/checks.json#margin_bands)
    mband = (R.gap_band(u, u.rank_index(rank) - u.rank_index(trank)) if degree == "auto_success"
             else R.margin_band(u, hit["margin"]) if hit["margin"] >= 0 else None)
    if mband:
        hit["band"] = mband["name"]
        lines.append(f"📐 {mband['name']}: {mband['means']}" + (f" · a sério: {(u.rules('ranks').get('impact_scale') or {}).get(rank, '')}"
                                                                if degree == "auto_success" else ""))
    defended = False
    if (apara or esquiva) and degree in ("success", "critical_success"):
        d = _defend(c, turn, rng, how="apara" if apara else "esquiva", attacker=attacker, att=att, att_rank=rank, tmech=tmech,
                    defender=defender, de=de, target=target, hit_total=hit["total"], natural=hit["kept"],
                    tecnica_alvo=tecnica_alvo, defesa_total=defesa_total)
        if d["record"]:
            records.append(d["record"])
        lines += d["lines"]
        defended = d["defended"]
    elif (apara or esquiva) and degree == "auto_success":
        lines.append(f"🛡️ golpe {rank} 2+ ranks acima: {defender} não se defende, a escala decide (SM §34)")
    if defended:
        out = {"line": "\n".join(lines), "degree": degree, "defended": True, "damage": 0, "rolls": records}
        if turn:
            for rec in records:
                attach_roll(c, turn, rec)
        return out
    if brank and degree in ("success", "critical_success", "auto_success"):
        # a barreira só age no que pousa: escala → acerto → reação → barreira (achado do Grok Bot, dante T000040–T000041;
        # ordem do autor). Errou ou foi esquivado, nada encosta nela, e nada se gasta.
        bname = next((t.get("name") for t in tgt["abilities"]["traits"] if isinstance(t, dict) and t.get("id") == bid), bid)
        below = rank is None or u.rank_index(rank) <= u.rank_index(brank)
        cost, cost_note = (0, "0 mana") if below else _heritage_cost(c, tgt, bdisc, rank)
        mana_now = _pool_now(c, turn, target, tgt, "stats.mana.current")
        if cost <= mana_now:
            if cost and turn:
                _stage_inc(c, turn, target, "stats.mana.current", -cost, f"barreira:{bid}")
            lines.append(f"🛡️ o golpe pousa e para em {bname} ({target} segue agindo: a barreira só para o que entra)\n⚙️ "
                         f"{bname} de {target} ({bdisc}={brank}, traço {bid}): golpe {rank or 'sem rank'} → {cost_note} "
                         f"(rules/origins.json#heritage.body_and_barrier)")
            if turn:
                for rec in records:
                    attach_roll(c, turn, rec)
            return {"line": "\n".join(lines), "degree": "blocked", "damage": 0, "blocked": True, "rolls": records}
        lines.append(f"🛡️ {bname} cai: {cost_note} > mana {mana_now}; o golpe passa")
    damage = 0
    santo = u.rank_index("santo")
    elite = rank and trank and scale != "auto_success" and u.rank_index(rank) >= santo and u.rank_index(trank) >= santo
    if elite:
        lines.append("⚔️ Santo+ contra Santo+: duelo de elite — fases leitura → abertura → escalada → decisão (rules/combat.json#elite_duel)")
    if narrative and degree in ("success", "critical_success", "auto_success"):
        impact = (u.rules("ranks").get("impact_scale") or {}).get(rank, "")
        lines.append(f"🌋 dano narrativo no rank {rank}: o golpe resolve na escala da ficha, sem número — {impact} "
                     f"(rules/ranks.json#impact_scale; o GM registra a consequência: queda, ferimento grave, morte ou fuga)")
        out = {"line": "\n".join(lines), "degree": degree, "damage": None, "narrative_event": True, "rolls": records}
        if turn:
            for rec in records:
                attach_roll(c, turn, rec)
        return out
    if degree in ("success", "critical_success", "auto_success"):
        # 20 natural ou faixa 'escala' dobram os dados; 'com sobra' soma metade; modificador nunca (rules/combat.json#critical)
        extra = max(1.0 if degree == "critical_success" else 0.0, float((combat["critical"].get("by_band") or {}).get(hit.get("band"), 0)))
        why = "crítico" if degree == "critical_success" else hit.get("band")
        if extra >= 1:
            dmg_parts = [(_double_dice(e), p + f" ({why}: dados em dobro)") for e, p in dmg_parts]
        elif extra and dmg_parts:  # metade do total de dados, no tipo do maior grupo (por grupo, 1d8+1d8 viraria o dobro)
            groups = [(int(n), int(s)) for e, _ in dmg_parts for n, s in re.findall(r"(\d+)d(\d+)", e)]
            dmg_parts.append((f"{math.ceil(sum(n for n, _ in groups) * extra)}d{max(groups)[1]}", f"{why}: +{extra:g} dos dados"))
        if fixed and extra:
            fixed += math.ceil(int(combat["weapon_damage"][weapon]) * extra)
        damage += fixed
        if fixed:
            lines.append(f"🎲 dano fixo {weapon}: {fixed}{f' ({why}: base +{extra:g})' if extra else ''} (rules/combat.json#weapon_damage)")
        for expr, purpose in dmg_parts:
            rec = _engine_roll(c, expr, purpose, turn, attacker, rng)
            rec.pop("_natural")
            records.append(rec)
            damage += max(0, rec["total"])
            lines.append(f"🎲 {purpose}: {rec['formula']} = [{', '.join(map(str, rec['dice']))}]{rec['modifier']:+d} = {rec['total']}")
    out = {"line": "\n".join(lines), "degree": degree, "damage": damage, "rolls": records}
    if turn:
        from .apply import turn_rel

        ids = []
        for rec in records:
            attach_roll(c, turn, rec)
            ids.append(c.load(turn_rel(c, turn))["rolls"][-1]["id"])
        if damage:
            rel = turn_rel(c, turn)
            data = c.load_copy(rel)
            file = f"entities/characters/{target}.json"
            hp_now = int(tgt["stats"]["hp"]["current"]) + sum(
                int(o.get("value", 0)) for o in data.get("state_changes", []) or []
                if o.get("file") == file and o.get("path") == "stats.hp.current" and o.get("op") == "inc")
            value = -min(damage, max(0, hp_now))
            if value:
                reason = "roll:" + "+".join(ids[1:]) if len(ids) > 1 else f"fixo:{weapon}"
                data.setdefault("state_changes", []).append({"by": "rules", "op": "inc", "file": file, "path": "stats.hp.current",
                                                             "value": value, "reason": reason})
                c.write_now(rel, data)
            out["hp_after"] = hp_now + value
            down = hp_now + value == 0
            if down and nonlethal and value:
                data = c.load_copy(rel)
                data["state_changes"].append({"by": "rules", "op": "append", "file": file, "path": "conditions",
                                              "value": {"id": "estabilizado", "cause": "nao_letal"}, "reason": "nao_letal:" + attacker})
                c.write_now(rel, data)
            lines.append(f"💥 {target}: PV {hp_now} → {hp_now + value}"
                         + ((" — nocauteado (não letal): 'estabilizado', acorda com 1 PV em 1d4 horas (rules/combat.json#nonlethal)" if nonlethal
                             else " — caído (PV 0): 'morrendo' ou morte, decisão do GM (gm/combat.md §3)") if down else ""))
            death = _death_line(c, turn, attacker, target, hp_now, hp_now + value)
            if death:
                lines.append(death)
            out["line"] = "\n".join(lines)
    return out


def run_train(c: Campaign, actor: str, art: str, weeks: int, *, turn: str | None = None, tutor: str | None = None,
              rng: Callable[[int], int] | None = None) -> dict:
    """Relógio de treino (rules/progression.json#training_clock): um d20 por semana, a folga enche o relógio.

    Exige ``turn``: anexa as rolagens (blocos de até 100 d20) e um ``set`` de ``training.<arte>.clock`` partindo da ficha
    com as operações já anexadas ao turno; o apply refaz a conta pelos dados (TRAINING_CLOCK)."""
    from . import ops
    from .apply import turn_rel

    u = c.universe
    if not turn:
        raise EngineError("BAD_ARGS", "train exige --turn: o relógio muda a ficha, e rolar fora do turno seria escolher o dado")
    if int(weeks) < 1:
        raise EngineError("BAD_ARGS", "--weeks deve ser positivo")
    known = {d for g in u.rules("magic")["disciplines"].values() if isinstance(g, list) for d in g}
    if art != "espada" and art not in known:
        raise EngineError("BAD_ART", f"arte de treino: espada ou disciplina de rules/magic.json#disciplines, não '{art}'")
    ch = _who(c, actor, turn)
    if ch is None:
        raise EngineError("REF", f"ator inexistente: {actor}")
    if tutor:  # tutor ensina o rank que já tem (rules/progression.json#multipliers.tutor, #tutor.tutor_rank)
        t = _who(c, tutor, turn)
        if t is None:
            raise EngineError("REF", f"tutor inexistente: {tutor}")
        rank_in = [((x.get("abilities") or {}).get("sword") or {}).get("rank") if art == "espada"
                   else ((x.get("abilities") or {}).get("disciplines") or {}).get(art) for x in (t, ch)]
        if u.rank_index(rank_in[0]) <= u.rank_index(rank_in[1]):
            raise EngineError("TUTOR_RANK", f"{tutor} não tem {art} acima de {rank_in[1] or 'nenhum rank'} de {actor} — "
                                            f"tutor ensina o rank que já tem")
    file, path = f"entities/characters/{actor}.json", f"training.{art}.clock"
    doc = ch
    for o in c.load(turn_rel(c, turn), {}).get("state_changes", []) or []:
        if o.get("file") == file and o.get("op") != "create":
            try:
                doc = ops.apply_op(doc, o)[0]
            except EngineError:
                pass  # operação inválida fica para o apply recusar
    clock = ((doc.get("training") or {}).get(art) or {}).get("clock") or {}
    mod, prov = R.training_mod(u, ch, art)
    dc = int(u.rules("progression")["training_clock"]["dc"])
    # as semanas começam hoje, depois das já roladas nesta arte neste turno; o dia vai no registro e o apply refaz o fator
    done = sum(len(r.get("dice") or []) for r in c.load(turn_rel(c, turn), {}).get("rolls", []) or []
               if r.get("actor") == actor and (r.get("training") or {}).get("art") == art)
    factors, ynotes = R.training_yield(u, ch, c.today() + 7 * done, int(weeks), tutor=bool(tutor))
    records, dice = [], []
    for left in range(int(weeks), 0, -100):  # dice.roll aceita até 100 dados por expressão
        rec = _engine_roll(c, f"{min(left, 100)}d20", f"treino:{art}", turn, actor, rng)
        rec.pop("_natural")
        rec["training"] = {"art": art, "dc": dc, "weekly_mod": mod, "from_day": c.today() + 7 * (done + len(dice))}
        if tutor:
            rec["training"]["tutor"] = tutor
        records.append(rec)
        dice += rec["dice"]
    new = R.training_advance(u, clock, dice, mod, factors)
    hours = int(((doc.get("training") or {}).get(art) or {}).get("hours") or 0)
    per = int(u.rules("progression")["training_clock"]["hours_per_week"])
    new["hours_at"] = min(hours, int(clock.get("hours_at", 0)) + per * int(weeks))  # semanas consomem as horas de cena
    prov = " · ".join([prov] + ynotes)
    for rec in records:
        attach_roll(c, turn, rec)
    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    data.setdefault("state_changes", []).append({"by": "rules", "op": "set", "file": file, "path": path, "value": new,
                                                 "reason": f"relogio_treino:{art}"})
    c.write_now(rel, data)
    gained = new["marcos"] - int(clock.get("marcos", 0))
    # a linha 🎲 leva o total do registro, como a auditoria pede; o 🏋️ é prosa e vai com o nome (achado do Grok Bot, dante T000098)
    rolled = "\n".join(f"🎲 treino {art}: {r['formula']} = {r['total']} {r['dice']}, cada semana {mod:+d} vs CD {dc} → "
                       + ", ".join(str(d + mod) for d in r["dice"]) for r in records)
    line = (f"{rolled}\n🏋️ {(ch.get('profile') or {}).get('name') or actor} treina {art} por {weeks} semana(s) → progresso {new['progress']}, "
            f"marcos {new['marcos']} ({gained:+d}), pendentes {new['pendentes']}\n⚙️ {prov} (ficha {actor}; rules/progression.json#training_clock)")
    if new["pendentes"]:
        line += (f"\n🎯 marco pendente: +1 atributo (reason 'treino:{art}') ou técnica nova com source 'treino:{art}', "
                 f"e inc {path}.pendentes −1 no mesmo turno")
    return {"line": line, "clock": new, "gained": gained, "rolls": records}


def attach_roll(c: Campaign, turn: str, record: dict) -> None:
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa rolagem a turno proposto ({turn})")
    rolls = data.setdefault("rolls", [])
    record = dict(record)
    record.setdefault("id", f"r{len(rolls) + 1}")
    rolls.append(record)
    c.write_now(rel, data)


def run_roll(c: Campaign | None, expr: str, *, mode: str = "normal", purpose: str = "", turn: str | None = None,
             rng: Callable[[int], int] | None = None, use_pool: bool = False) -> dict:
    finish = None
    source = "engine"
    if use_pool:
        if c is None:
            raise EngineError("BAD_ARGS", "--pool exige campanha")
        rng, finish = dice_mod.pool_rng(c.root)
    res = dice_mod.roll(expr, mode=mode, rng=rng)
    if finish:
        source = f"pool#{finish()[0]:04d}"
    record = {"formula": res["expr"], "mode": mode, "dice": res["dice"], "kept": res["kept"], "modifier": res["modifier"],
              "total": res["total"], "source": source, "purpose": purpose}
    if c is not None and source == "engine":
        log = dice_mod.append_log(c.root, {**{k: record[k] for k in ("mode", "dice", "kept", "modifier", "total", "source", "purpose")},
                                           "expr": res["expr"], "turn": turn})
        record["log_id"] = log["id"]
    line = f"🎲 {res['expr']} = [{', '.join(map(str, res['dice']))}]{res['modifier']:+d} = {res['total']}" if res["modifier"] else \
        f"🎲 {res['expr']} = [{', '.join(map(str, res['dice']))}] = {res['total']}"
    out = {"line": line, "roll": record}
    if turn and c is not None:
        attach_roll(c, turn, record)
    return out


def _oracle_words(rule: dict, s: str) -> set[str]:
    common = set(rule.get("common_words", []))
    return {w for w in re.findall(r"[a-zà-ÿ]{%d,}" % int(rule.get("min_word_len", 5)), s.lower()) if w not in common}


def recorded_facts(c: Campaign, question: str, extra: list[tuple[str, str]] = ()) -> list[tuple[str, str]]:
    """Fatos gravados que tocam a pergunta (checks.json#oracle.recorded_facts); as respostas de oráculo também são fatos,
    e `extra` soma a verdade e as revelações do fio de mistério que a pergunta serve.
    ponytail: palavras em comum, não sentido; pega o mesmo assunto, não a contradição — quem lê o fato é o GM."""
    rule = R.oracle_rules(c.universe).get("recorded_facts") or {}
    if not rule:
        return []
    pool = [(f["id"], f["statement"]) for f in c.load("world/facts.json", {"facts": []}).get("facts", []) if not f.get("retracted")]
    q = _oracle_words(rule, question)
    hits = sorted(((len(q & _oracle_words(rule, s)), fid, s) for fid, s in [*pool, *extra]), reverse=True)
    return [(fid, s) for n, fid, s in hits if n >= int(rule.get("min_shared", 4))][:int(rule.get("max_shown", 3))]


def mystery_threads(c: Campaign) -> list[dict]:
    return [t for t in c.load("threads.json", {"threads": []}).get("threads", []) if t.get("status") == "active" and t.get("mystery")]


def mystery_texts(m: dict) -> list[str]:
    """Tudo o que o quadro do fio diz (pergunta, perguntas abertas, revelações e caminhos, verdade): a régua da pescaria."""
    revs = m.get("revelations") or []
    return [m.get("question", ""), (m.get("truth") or {}).get("statement", ""), *(q.get("q", "") for q in m.get("open") or []),
            *(r.get("text", "") for r in revs), *(p for r in revs for p in r.get("paths") or [])]


def mystery_served(t: dict, serves: str | None) -> str:
    """O que a pergunta serve no quadro: R<n> (revelação) ou Q<n> (pergunta aberta, 1 = a primeira). Nada fora do quadro."""
    m = t["mystery"]
    ref = (serves or "").strip().upper()
    rev = next((r for r in m.get("revelations") or [] if str(r.get("id", "")).upper() == ref), None)
    if rev:
        return f"{rev['id']} {rev.get('text', '')}"
    opens = m.get("open") or []
    if re.fullmatch(r"Q\d+", ref) and 1 <= int(ref[1:]) <= len(opens):
        return f"{ref} {opens[int(ref[1:]) - 1].get('q', '')}"
    board = [str(r.get("id")) for r in m.get("revelations") or []] + [f"Q{i}" for i in range(1, len(opens) + 1)]
    raise EngineError("ORACLE_SERVES", f"--serves {serves or '(vazio)'} não está no quadro de {t['id']} ({', '.join(board)}): "
                                       "pista lateral entra primeiro como pergunta aberta do quadro, com a ligação à pergunta "
                                       "central (checks.json#mystery.rule)")


def run_oracle(c: Campaign, likelihood: str, question: str, *, why: str | None = None, turn: str | None = None,
               rng: Callable[[int], int] | None = None, seen: bool = False, thread: str | None = None,
               serves: str | None = None) -> dict:
    """Fato do mundo que o estado não responde (gm/dice_and_oracle.md). Recusa ANTES de rolar: sem dado gasto nem log."""
    u = c.universe
    chance = R.oracle_chance(u, likelihood)
    misuse = R.oracle_misuse(u, question, why, R.oracle_names(u, c.characters()))
    if misuse:
        raise EngineError(*misuse)
    mysteries = mystery_threads(c)
    fio = served = None
    if thread:
        fio = next((t for t in c.load("threads.json", {"threads": []}).get("threads", [])
                    if t["id"] == thread and t.get("status") == "active"), None)
        if fio is None:
            raise EngineError("ORACLE_THREAD", f"{thread} não é fio ativo (threads.json)")
        if fio.get("mystery"):
            served = mystery_served(fio, serves)
        elif serves:
            raise EngineError("ORACLE_SERVES", f"{thread} não é mistério, não tem quadro: tire o --serves")
    elif not seen:
        # recusa antes do d100 (achado do replay da poda, T000209): pergunta de outro fio diz qual; de nenhum, --seen
        rf = R.oracle_rules(u).get("recorded_facts") or {}
        q = _oracle_words(rf, question)
        need = int(R.mystery_rules(u).get("fishing_min_shared", 3))
        fishing = [t["id"] for t in mysteries
                   if len(q & set().union(*(_oracle_words(rf, s) for s in mystery_texts(t["mystery"])))) >= need]
        if fishing:
            raise EngineError("ORACLE_FISHING", f"a pergunta toca o quadro de {', '.join(fishing)} sem --thread: se é dele, "
                                                f"--thread {fishing[0]} --serves R<n>|Q<n> (pista lateral entra antes como "
                                                "pergunta do quadro); se é de outro fio, --thread <esse fio>; se não é de fio "
                                                "nenhum, --seen (checks.json#mystery)")
    extra = []
    if fio is not None and fio.get("mystery"):
        m = fio["mystery"]
        extra = [(f"verdade de {fio['id']}", (m.get("truth") or {}).get("statement", ""))] + \
                [(f"{fio['id']}:{r.get('id')}", r.get("text", "")) for r in m.get("revelations") or []]
    known = [] if seen else recorded_facts(c, question, extra)
    if known:
        raise EngineError("ORACLE_HAS_FACTS", "já gravado sobre isso — " + " · ".join(f"{fid}: {s}" for fid, s in known)
                          + " — se um responde, o fato vence e não se pergunta; se contradiz, é /retcon (facts retract); se não "
                            "responde, repita com --seen (checks.json#oracle.recorded_facts)")
    rel = data = None
    if turn:
        from .apply import turn_rel

        rel = turn_rel(c, turn)
        data = c.load_copy(rel)
        if data.get("status") != "proposed":
            raise EngineError("TURN_NOT_PROPOSED", f"só se anexa oráculo a turno proposto ({turn})")
    res = dice_mod.roll("1d100", rng=rng)
    value = res["total"]
    answer = R.oracle_answer(u, chance, value)
    log = dice_mod.append_log(c.root, {"expr": "1d100", "mode": "oracle", "dice": res["dice"], "kept": value, "modifier": 0,
                                       "total": value, "source": "engine", "purpose": f"oráculo: {question}", "turn": turn})
    record = {"question": question, "likelihood": likelihood, "chance": chance, "why": why.strip(), "roll": value,
              "answer": answer, "log_id": log["id"]}
    if fio is not None:
        record.update(thread=fio["id"], **({"serves": served.split(" ", 1)[0]} if served else {}))
    if data is not None:
        data.setdefault("oracle", []).append(record)
        data.setdefault("facts", []).append({"statement": f"{question} → {answer}", "by": "oracle", "about": []})
        c.write_now(rel, data)
    line = f"🔮 Oráculo ({likelihood}, {chance}%): {question} → d100 = {value} → {answer}\n⚙️ faixa {likelihood}: {why.strip()}"
    meaning = R.oracle_rules(u).get("margin_meaning", {}).get(answer)
    if meaning:
        line += f"\n   ({answer}: {meaning})"
    if fio is not None:
        line += f"\n🧵 {fio['title']}" + (f" · serve a {served}" if served else "")
    return {"line": line, "oracle": record, "warnings": []}
