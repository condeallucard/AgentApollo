"""Estruturas do Sistema Mestre que o estado da campanha precisa respeitar.

Cada checagem cita a seção do SM. Chamado por ``validate.validate_campaign``
(e portanto pelo ``apply``, sobre o estado resultante). Erros bloqueiam;
avisos são auditoria de condução (o GM decide).
"""

from __future__ import annotations

import json
from pathlib import PurePosixPath

from . import rules as R
from .campaign import Campaign
from .domain import fame_records, pc_names
from .errors import EngineError, Report

BACKGROUND_PROFILES = ("especialista", "generalista")
SOVEREIGNTY = ("vassala", "mercante_sem_titulo", "soberana", "subordinada")
RELEASE_STAGES = ("contida", "inicial", "total")


def validate_sm(c: Campaign, rep: Report, chars: dict) -> None:
    meta = c.meta
    revision = int(meta.get("revision", 0))
    _config_and_origin(c, rep, chars, revision)
    _fame(c, rep)
    _domains(c, rep, chars)
    _table_rules(c, rep)
    _sovereignty(c, rep)
    _quest_rewards(c, rep)
    _echoes(c, rep)
    _rewards(c, rep)
    _arc_milestones(c, rep)
    _prices(c, rep)
    _population(c, rep)
    _cast_rotation(c, rep, chars)
    cap = c.universe.rules("progression")["training_clock"]["offscreen_hours_per_day"]
    for cid, ch in chars.items():
        bad = [art for art, t in (ch.get("training") or {}).items() if isinstance(t, dict) and "routine" in t
               and not (isinstance(t["routine"], (int, float)) and 0 <= t["routine"] <= cap)]
        if bad:
            rep.error("TRAINING_ROUTINE", f"{cid}: training.<arte>.routine de 0 a {cap} h/dia em {', '.join(bad)} "
                                          f"(rules/progression.json#training_clock.routine)", c.character_path(cid))
    aff = c.universe.rules("magic").get("affinity") or {}
    natures = set((aff.get("paper") or {}).values())
    unset = [f"{cid} ({', '.join(sorted(set((ch.get('abilities') or {}).get('disciplines') or {}) & natures))})" for cid, ch in chars.items()
             if natures and not ch.get("stub") and set((ch.get("abilities") or {}).get("disciplines") or {}) & natures
             and not (ch.get("abilities") or {}).get("affinity")]
    if unset:  # o cast de natureza recusa AFFINITY_MISSING no meio da cena (shaka T000064): grave antes da luta
        rep.warn("AFFINITY_UNSET", f"ficha com jutsu de natureza e sem abilities.affinity (a natureza de nascença, pela obra ou "
                                   f"pela criação): {'; '.join(unset)}; o cast de natureza recusa até lá (rules/magic.json#affinity)")
    # treino que já soma uma semana (rules/progression.json#training_clock.hours_rule); uma linha só: com a rotina, várias
    # artes vencem juntas (leva 47: 7 linhas por apply na simulação da dante)
    due = [f"{cid} {art} {left} h → engine train --actor {cid} --art {art} --weeks {weeks}"
           for cid, ch in chars.items() for art, weeks, left in R.training_weeks_due(c.universe, ch)]
    if due:
        days, per = R.training_unit(c.universe)
        rep.warn("TRAINING_WEEK_DUE", f"treino (cena, --training ou rotina) que já soma {per} h, 1 {'dia' if days == 1 else 'semana'} do "
                                      f"relógio (o --weeks conta {'dias' if days == 1 else 'semanas'}), desde o último engine train: "
                                      f"{'; '.join(due)} (rules/progression.json#training_clock)")


def _native_patron(c: Campaign, rep: Report, patron, pc: dict, where: str) -> None:
    """Demiurgus T-101 e T-102: o patrono pode ser entidade do cânone (``config.patron.canon``) só se o universo a lista em
    rules/origins.json#patron.native_allowed; e o pacote do patrono fica acima do maior pacote nativo do universo, item a
    item (#patron.native_ceiling). Sem as chaves (o MT), nada: só o patrono externo, como sempre."""
    if not isinstance(patron, dict):
        return
    rule = c.universe.rules("origins").get("patron", {})
    anc = rule.get("ancestors") or {}
    native = (rule.get("native_allowed") or []) + list(anc.get("canon") or {})
    if patron.get("canon") and patron["canon"] not in native:
        rep.error("PATRON_NATIVE", f"patron.canon {patron['canon']!r}: este universo aceita como patrono do cânone só "
                                   f"{', '.join(native) or 'nenhum'} (rules/origins.json#patron.native_allowed, #patron.ancestors)", where)
    _ancestor_patron(c, rep, patron, pc, anc, where)
    low = []
    for item in (rule.get("native_ceiling") or {}).get("items") or []:
        node = pc
        for seg in item["path"].split("."):
            node = node.get(seg) if isinstance(node, dict) else None
        if not isinstance(node, (int, float)) or node < item["min"]:
            low.append(f"{item['item']} {node if node is not None else '—'} < {item['min']} ({item['why']})")
    if low:
        rep.warn("PATRON_BELOW_NATIVE", f"o pacote do patrono fica abaixo do maior pacote nativo: {'; '.join(low)} "
                                        f"(rules/origins.json#patron.native_ceiling: patrono é acima do nativo)", where)


def _ancestor_patron(c: Campaign, rep: Report, patron: dict, pc: dict, anc: dict, where: str) -> None:
    """Leva 335 (NSM §43, Opção B; decisão do autor de 2026-12-27): o espírito de um antepassado é patrono só do PC do mesmo
    clã (profile.clan): o do cânone pela tabela #patron.ancestors.canon, o criado (config.patron.ancestor) é ficha morta."""
    mine = (pc.get("profile") or {}).get("clan")
    canon_clan = (anc.get("canon") or {}).get(patron.get("canon"))
    if canon_clan and canon_clan != mine:
        rep.error("PATRON_ANCESTOR", f"patron.canon {patron['canon']!r} é antepassado do clã {canon_clan}, e o PC tem profile.clan "
                                     f"{mine!r} (rules/origins.json#patron.ancestors)", where)
    if not patron.get("ancestor"):
        return
    if not anc:
        rep.error("PATRON_ANCESTOR", "patron.ancestor: este universo não tem antepassado patrono (rules/origins.json#patron.ancestors)", where)
        return
    a = c.character(patron["ancestor"]) or {}
    clan = (a.get("profile") or {}).get("clan")
    if not a or a.get("status") != "dead" or not clan or clan != mine:
        rep.error("PATRON_ANCESTOR", f"patron.ancestor {patron['ancestor']!r}: o antepassado criado é uma ficha com status dead e o "
                                     f"mesmo profile.clan do PC ({mine!r}; o dele: {clan!r}) (rules/origins.json#patron.ancestors)", where)


# ---------------------------------------------------------------- criação (SM §5-A, §8, XI-1..XI-5)
def _config_and_origin(c: Campaign, rep: Report, chars: dict, revision: int) -> None:
    u = c.universe
    meta = c.meta
    cfg = meta.get("config") or {}
    pc = chars.get(meta.get("player_character"))
    if pc is None or revision == 0:
        return
    where = "campaign.json#config"
    paces = (u.calendar().get("world_pace") or {}).get("levels") or {}
    if cfg.get("world_pace") is not None and cfg["world_pace"] not in paces:
        rep.error("WORLD_PACE", f"config.world_pace {cfg['world_pace']!r}: um de {', '.join(paces)} (rules/calendar.json#world_pace)", where)
    origin = cfg.get("origin")
    pc_origin = (pc.get("profile") or {}).get("origin")
    reincarnated = origin in ("reincarnated_with_patron", "reincarnated_no_patron") or pc_origin == "reincarnated"
    if reincarnated:
        bg = cfg.get("background")
        if not isinstance(bg, dict) or not bg.get("previous_life") or bg.get("profile") not in BACKGROUND_PROFILES or not bg.get("domains"):
            rep.error("BACKGROUND_REQUIRED",
                      "Reencarnado exige antecedente: config.background = {previous_life, profile: especialista|generalista, domains: [...]} (SM §5-A item 7)",
                      where)
        elif bg.get("domain_skills") is not None:
            # onde o antecedente dá vantagem no check --skill --domain: domínio declarado → perícias da tabela
            skills = {k for k, v in (u.rules("checks").get("skills") or {}).items() if isinstance(v, dict)}
            domains = {R.fold(d) for d in bg["domains"]}
            ds = bg["domain_skills"] if isinstance(bg["domain_skills"], dict) else {"?": ["?"]}
            bad = [k for k in ds if R.fold(k) not in domains] + [s for v in ds.values() for s in (v or []) if s not in skills]
            if bad:
                rep.error("BAD_DOMAIN_SKILLS", f"config.background.domain_skills: {bad} — chave é domínio de config.background.domains, "
                                               f"valor é perícia de rules/checks.json#skills (SM 5-A item 7)", where)
        soul = bg.get("soul") if isinstance(bg, dict) else None
        echo = u.rules("origins").get("existing_character_paths", {}).get("soul_echo", {})
        kinds = echo.get("kinds") or {}
        if soul is not None and not (isinstance(soul, dict) and all(str(soul.get(k) or "").strip() for k in ("name", "work", "voice"))
                                     and soul.get("kind", echo.get("default_kind")) in kinds):
            rep.error("BACKGROUND_SOUL", f"config.background.soul = {{name, work, voice, kind: {'|'.join(kinds)}}}: a voz desse personagem "
                                         f"governa as falas do PC (rules/origins.json#existing_character_paths.soul_echo)", where)
    patron = cfg.get("patron")
    dials = u.rules("origins").get("patron", {}).get("dials", {})
    # P-SL-14: o universo que dá patrono a nativo (o Sistema do SL) liga origins.json#patron.native_origin; sem a chave (o MT), só o reencarnado
    native_ok = origin == "native" and bool(patron) and bool(u.rules("origins").get("patron", {}).get("native_origin"))
    if origin == "reincarnated_with_patron" or native_ok:
        need = ("id", "name", "domain", "personality", "why_this_soul", "presence", "counterpart", "intervention")
        if not isinstance(patron, dict) or any(not patron.get(k) for k in need):
            rep.error("PATRON_INCOMPLETE", f"origem com patrono exige config.patron com {', '.join(need)} — desenhado na criação, junto com o PC (SM XI-3)", where)
        else:
            if patron["presence"] not in [k for k in dials.get("presence", {}) if k != "binding"]:
                rep.error("PATRON_DIAL", f"patron.presence inválido: {patron['presence']} (SM XI-3)", where)
            if patron["counterpart"] not in [k for k in dials.get("counterpart", {}) if k != "lock"]:
                rep.error("PATRON_DIAL", f"patron.counterpart inválido: {patron['counterpart']} (SM XI-3)", where)
            if c.character(patron["id"]) is None:
                rep.error("REF", f"o patrono {patron['id']} precisa existir como entidade (entities/characters/) — é NPC do mundo vivo (SM XI-3)", where)
            tiers = [k for k, v in u.rules("progression").get("milestones", {}).items() if isinstance(v, list)]
            for r in patron.get("revealed_to") or []:
                ok = (isinstance(r, dict) and c.entity_exists(r.get("id") or "") and str(r.get("marco") or "").split(":", 1)[0] in tiers
                      and len(str(r.get("marco")).split(":", 1)) == 2 and str(r["marco"]).split(":", 1)[1].strip())
                if not ok:
                    rep.error("PATRON_REVEAL", f"patron.revealed_to: {r!r} = {{id, marco: '<{'|'.join(tiers)}>:<o que aconteceu>'}}: "
                                               f"mostrar o patrono é marco a pedido do jogador (rules/origins.json#patron.dials.visibility)", where)
            if patron.get("gift") and (patron["gift"] not in (cfg.get("supreme_gifts") or [])
                                       or R.patron_gift(c.character(c.meta.get("player_character") or ""), patron) is None):
                rep.error("PATRON_GIFT", f"patron.gift {patron['gift']!r}: id de um traço do PC listado em config.supreme_gifts "
                                         f"(rules/origins.json#patron.gift)", where)
            elif patron.get("gift") and (names := R.gift_names(gift := R.patron_gift(c.character(c.meta.get("player_character") or ""), patron)))                     and R.gift_name_stale(u, ((c.character(patron["id"]) or {}).get("profile") or {}).get("name"), gift):
                rep.error("PATRON_NAME_STALE", f"{patron['id']}: a ficha da dádiva chama "
                                               f"«{((c.character(patron['id']) or {}).get('profile') or {}).get('name')}» e o traço dela é "
                                               f"«{names[1] if len(names) > 1 else names[0]}»: a evolução leva o nome junto "
                                               f"(op set {patron['id']} profile.name \"{names[0]}\" no mesmo lote, com a voz e a "
                                               f"personalidade do estágio novo; rules/origins.json#patron.gift.acting)", c.character_path(patron["id"]))
    elif patron:
        rep.warn("PATRON_WITHOUT_ORIGIN", "há patrono, mas a origem não é 'reincarnated_with_patron' (SM XI-1)", where)
    _native_patron(c, rep, patron, pc, where)
    _divine_soul_and_cells(c, rep, cfg, pc, where)
    if cfg.get("heritage") == "on":
        powers = (pc.get("abilities") or {}).get("heritage") or []
        if not powers:
            rep.error("HERITAGE_SCHEMA", "Herança ativa exige abilities.heritage com os poderes mapeados (SM XI-5)", c.character_path(pc["id"]))
        sig = R.heritage_rules(u).get("signature") or {}
        for p in powers:
            opt = sig.get("optional_fields") or []  # o gesto (recado nº 34): a ficha sem ele não reprova
            if "assinatura" in p and not (isinstance(p["assinatura"], dict) and set(sig["fields"]) <= set(p["assinatura"]) <= set(sig["fields"] + opt)
                                          and all(isinstance(v, str) and 0 < len(v.strip()) <= sig["max_chars"] for v in p["assinatura"].values())):
                rep.error("HERITAGE_SCHEMA", f"{p.get('name')}: assinatura = {{{', '.join(sig['fields'] + [k + '?' for k in opt])}}}, cada um texto curto até "
                                             f"{sig['max_chars']} caracteres (rules/origins.json#origins.heritage.signature)", c.character_path(pc["id"]))
            if not all(p.get(k) for k in ("name", "effect", "discipline")) or p.get("stage") not in RELEASE_STAGES:
                rep.error("HERITAGE_SCHEMA", f"poder herdado precisa de name, effect, discipline e stage ({'/'.join(RELEASE_STAGES)}) (SM XI-5)",
                          c.character_path(pc["id"]))
            elif p["discipline"] == R.ANCHOR_DISCIPLINE:
                traits = {t.get("id") for t in (pc.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)}
                if p.get("anchor") not in traits or not R.discipline_rank(u, pc, R.ANCHOR_DISCIPLINE):
                    rep.error("HERITAGE_SCHEMA", f"{p['name']}: poder ancorado precisa de anchor = id de um traço da ficha e de um rank "
                                                 f"na ficha (rules/origins.json#origins.heritage.anchor)", c.character_path(pc["id"]))
            elif p["discipline"] not in ((pc.get("abilities") or {}).get("disciplines") or {}):
                rep.error("HERITAGE_SCHEMA", f"{p['name']}: disciplina {p['discipline']} sem rank na ficha — o poder herdado É magia deste "
                                             f"mundo, com rank atual documentado (SM XI-5)", c.character_path(pc["id"]))
    _power_floor(c, rep, cfg, pc)
    if c.universe.rules("origins").get("mundo_pleno_dials", {}).get("canon_age") and not cfg.get("canon_age"):
        rep.warn("CANON_AGE_UNASKED", "a idade das canônicas (rules/origins.json#mundo_pleno_dials.canon_age) é pergunta da sessão "
                                      "zero, sem padrão: o jogador escolhe obra ou avançada (creation.* com config.canon_age); na da "
                                      "obra, menor de 18 fica fora do íntimo", "campaign.json")
    _heritage_exclusive(c, rep, chars, pc)
    _lent_power(c, rep, chars, pc)


def _lent_power(c: Campaign, rep: Report, chars: dict, pc: dict) -> None:
    """Dom emprestado (rules/origins.json#origins.heritage.lent_power): traço do NPC com source 'dom:<PC>' anda junto
    com a reserva na mana do PC, salvo traço do PC com mechanics.lend_free; o dom de quem morreu volta."""
    where = c.character_path(pc["id"])
    mana = (pc.get("stats") or {}).get("mana") or {}
    reserved = [r for r in mana.get("reserved") or [] if isinstance(r, dict)]
    keys = {(r.get("to"), r.get("trait")) for r in reserved}
    free = any(R.trait_mechanics(c.universe, t).get("lend_free")
               for t in (pc.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict))
    for cid, ch in chars.items():
        for t in (ch.get("abilities") or {}).get("traits", []) or []:
            if (not free and isinstance(t, dict) and t.get("source") == f"dom:{pc['id']}" and ch.get("status") != "dead"
                    and (cid, t.get("id")) not in keys):
                rep.error("LENT_POWER", f"{cid}: dom '{t.get('id')}' de {pc['id']} sem a reserva em stats.mana.reserved do PC "
                                        f"(rules/origins.json#origins.heritage.lent_power)", c.character_path(cid))
    for r in reserved:
        ch = chars.get(r.get("to"))
        if not isinstance(r.get("amount"), int) or isinstance(r.get("amount"), bool) or r["amount"] <= 0:
            rep.error("LENT_POWER", f"stats.mana.reserved: amount é inteiro positivo ({r})", where)
        elif ch is None or ch.get("status") == "dead":
            rep.warn("LENT_POWER_BACK", f"o dom '{r.get('trait')}' de {r.get('to')} volta: tire a reserva de stats.mana.reserved "
                                        f"(rules/origins.json#origins.heritage.lent_power)", where)
        elif r.get("trait") not in {t.get("id") for t in (ch.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)}:
            rep.error("LENT_POWER", f"reserva para o dom '{r.get('trait')}', que {r.get('to')} não tem", where)
    total = sum(r["amount"] for r in reserved if isinstance(r.get("amount"), int) and not isinstance(r.get("amount"), bool))
    if total and isinstance(mana.get("current"), (int, float)) and isinstance(mana.get("max"), (int, float)) \
            and mana["current"] > mana["max"] - total:
        rep.error("LENT_POWER", f"mana atual {mana['current']} > máximo {mana['max']} − {total} emprestados", where)


def _divine_soul_and_cells(c: Campaign, rep: Report, cfg: dict, pc: dict, where: str) -> None:
    """Naruto-02 e 03 (o autor, 2026-12-27): a alma divina é marca de qualquer origem, só no universo que a declara; a bênção
    que é a entidade agindo (requires_patron) não existe sem patrono; o traço com 'cells' não deixa a reserva abaixo do degrau."""
    u = c.universe
    dials = u.rules("origins").get("mundo_pleno_dials") or {}
    if "divine_soul" in cfg and (not isinstance(cfg["divine_soul"], bool) or "divine_soul" not in dials):
        rep.error("DIVINE_SOUL", "config.divine_soul é true ou false, e só no universo que o declara "
                                 "(rules/origins.json#mundo_pleno_dials.divine_soul)", where)
    cat = R.trait_catalog(u)
    rel = c.character_path(pc["id"])
    if not isinstance(cfg.get("patron"), dict):
        need = [t.get("name") or t["id"] for t in (pc.get("abilities") or {}).get("traits") or []
                if isinstance(t, dict) and (cat.get(t.get("id") or "") or {}).get("requires_patron")]
        if need:
            rep.error("BLESSING_NEEDS_PATRON", f"{', '.join(need)}: a bênção é a entidade agindo, e o PC não tem patrono "
                                               f"(config.patron; rules/origins.json#traits.origin_blessings, requires_patron)", rel)
    tier = R.cells_tier(u, pc)
    reserve = ((pc.get("stats") or {}).get("mana") or {}).get("max")
    if tier and not (isinstance(reserve, (int, float)) and reserve >= int(tier["mana_min"])):
        rep.error("CELLS_BELOW", f"{tier['name']}: reserva {reserve if reserve is not None else '—'} < {tier['mana_min']} "
                                 f"(stats.mana.max; rules/origins.json#cells: {tier['note']})", rel)


def _power_floor(c: Campaign, rep: Report, cfg: dict, pc: dict) -> None:
    """Piso do dial de poder (rules/origins.json#mundo_pleno_dials.starting_power_floor): aviso, nunca teto."""
    u = c.universe
    floor = (u.rules("origins").get("mundo_pleno_dials", {}).get("starting_power_floor") or {}).get(cfg.get("starting_power"))
    if not isinstance(floor, dict):
        return
    ab = pc.get("abilities") or {}
    arts = {**(ab.get("disciplines") or {}), "espada": (ab.get("sword") or {}).get("rank")}
    arts = {k: r for k, r in arts.items() if r in u.ranks}
    low = [] if arts and max(map(u.rank_index, arts.values())) >= u.rank_index(floor["top_rank"]) else [f"maior rank < {floor['top_rank']}"]
    low += [f"{k}={r} < {floor['every_rank']}" for k, r in arts.items() if u.rank_index(r) < u.rank_index(floor["every_rank"])]
    attrs = (pc.get("stats") or {}).get("attributes") or {}
    mental = [a for a in (u.role("INT"), u.role("SAB"), u.role("CAR")) if a]
    if "mental_base" in floor:
        low += [f"{a} {attrs.get(a)} < {floor['mental_base']}" for a in mental if int(attrs.get(a) or 0) < floor["mental_base"]]
    if "attr_base" in floor:  # todo atributo do universo (Naruto-01: o overpower é atributo SS)
        low += [f"{a} {attrs.get(a)} < {floor['attr_base']}" for a in u.rules("attributes").get("attributes") or {}
                if int(attrs.get(a) or 0) < floor["attr_base"]]
    if low:
        rep.warn("POWER_BELOW_DIAL", f"{pc['id']} abaixo do piso do dial '{cfg.get('starting_power')}': {'; '.join(low)} — a proposta "
                                     f"erra para cima (rules/origins.json#mundo_pleno_dials.starting_power_floor; SM XI-2)",
                 c.character_path(pc["id"]))


def _heritage_exclusive(c: Campaign, rep: Report, chars: dict, pc: dict) -> None:
    """Intransferível por alma (SM XI-5, 5-A): nativo nenhum carrega o poder nem a técnica pelo nome; o mundo apelida."""
    names = {str(p.get("name", "")).strip().lower() for p in (pc.get("abilities") or {}).get("heritage", []) or []
             if isinstance(p, dict) and p.get("name")}
    # regra de mesa abre o NOME da técnica a quem carrega um traço dessas fontes, nunca a Herança em ficha de NPC
    # (world/table_rules.json#nomes_herdados)
    opened = {s for r in c.load("world/table_rules.json", {"rules": []}).get("rules", []) or [] for s in r.get("nomes_herdados") or []}
    for cid, ch in chars.items():
        if ch.get("kind") == "pc":
            continue
        ab = ch.get("abilities") or {}
        if ab.get("heritage"):
            rep.error("HERITAGE_NOT_PC", f"{cid}: abilities.heritage em ficha de NPC — a Herança é da alma do Reencarnado, intransferível (SM XI-5)",
                      c.character_path(cid))
        if opened & {t.get("source") for t in ab.get("traits", []) or [] if isinstance(t, dict)}:
            continue
        techs = {str(t.get("name") if isinstance(t, dict) else t).strip().lower() for t in ab.get("techniques", []) or []}
        for leak in sorted(techs & names):
            rep.error("HERITAGE_NOT_PC", f"{cid} conhece a técnica herdada '{leak}': nativo nenhum aprende, mesmo ensinado (SM XI-5)",
                      c.character_path(cid))
    for _name, loc, rec in fame_records(c.load("world/fame.json", {"regions": {}})):
        for ep in rec.get("epithets", []) or []:
            if str(ep).strip().lower() in names:
                rep.warn("HERITAGE_NAME_LEAK", f"epíteto '{ep}' em {loc} é o nome verdadeiro do poder: o mundo apelida com palavras "
                                               f"próprias (SM XI-5)", "world/fame.json")


# ---------------------------------------------------------------- fama (SM §28)
def _fame(c: Campaign, rep: Report) -> None:
    data = c.load("world/fame.json", {"regions": {}})
    lo_hi = c.universe.rules("social")["fame"]["metrics"]
    names = pc_names(c)
    for name in sorted(set(data.get("names") or {}) - names):
        rep.error("REF", f"fama sob o nome '{name}', que a ficha do PC não tem (profile.aliases, guild.alias)", "world/fame.json")
    for name, loc, rec in fame_records(data):
        where = f"names.{name}.regions.{loc}" if name else loc
        if c.location(loc) is None:
            rep.error("REF", f"fama em região inexistente: {where}", "world/fame.json")
        for metric in ("renome", "reputacao"):
            v = rec.get(metric)
            lo, hi = lo_hi[metric]
            if not isinstance(v, int) or not lo <= v <= hi:
                rep.error("FAME_RANGE", f"{where}.{metric}={v} fora de {lo}–{hi} (SM §28)", "world/fame.json")
    # rumor sobre o PC que chegou numa região e não mexeu na fama do nome que ele conhece, nem foi quitado (SM §28; o apply
    # recusa a partir de rules/social.json#fame.due.refuse_turns)
    due = c.universe.rules("social")["fame"].get("due") or {}
    for d in fame_due(c):
        post = str(d["rumor"]).startswith("K")  # o post público com faixa (leva 249): sem rumors.json, quita pela operação
        settle = ("ou, se aquele público já tinha ouvido, a mesma operação com o valor de hoje, o id no reason" if post else
                  f"ou dê por quitado (set rumors '{{\"rumor\": \"{d['rumor']}\", \"fame_settled\": \"<motivo>\"}}' --append). "
                  f"{due.get('wrong_name', '')}")
        rep.warn("FAME_NOT_RECORDED", f"{d['rumor']} sobre o PC{f' (como {d['name']})' if d['name'] else ''} chegou a {d['loc']} há "
                                      f"{d['turns']} turno(s) sem fama paga ali que o cite (o id {d['rumor']} no reason): registre renome/reputação em "
                                      f"{fame_due_label(d).split(': ', 1)[1]}"
                                      f"{'' if d['regions'] else ' (a linha não existe: crie a da região)'} {settle} "
                                      f"(rules/social.json#fame.due)", "world/fame.json")


# ---------------------------------------------------------------- instituição do domínio (rules/domain.json#institutions)
def _investments(c: Campaign, d: dict, rep: Report, rel: str, rules: dict) -> None:
    """investimentos[] da ficha (rules/domain.json#investment): forma; a inovação é do PC reencarnado e vende onde o domínio,
    a rota ou a fama dele alcançam."""
    from .domain import fame_records
    from .world import CONTINENT_KINDS, REALM_KINDS

    inv = rules.get("investment") or {}
    natures = (inv.get("inovacao") or {}).get("natures") or {}
    pc = c.character(c.meta.get("player_character") or "") or {}
    famed = {loc for _, loc, r in fame_records(c.load("world/fame.json", {}) or {}) if int((r or {}).get("renome", 0) or 0) > 0}
    home: set = set()
    for x in c.location_chain(d.get("capital")):  # a cadeia da capital até o reino, sem ele: o domínio e a região dele
        if (c.location(x) or {}).get("kind") in REALM_KINDS | CONTINENT_KINDS:
            break
        home.add(x)
    roads = {r.get("to") for r in (c.location(d.get("capital")) or {}).get("routes") or [] if isinstance(r, dict)}
    seen: set = set()
    for x in d.get("investimentos") or []:
        if not (isinstance(x, dict) and x.get("id") and x["id"] not in seen and x.get("nome") and x.get("tipo") in ("comum", "inovacao")
                and isinstance(x.get("capital_copper"), int) and x["capital_copper"] >= 0):
            rep.error("SCHEMA", "investimento exige id único, nome, tipo comum|inovacao e capital_copper inteiro ≥ 0 "
                                "(rules/domain.json#investment)", rel)
            continue
        seen.add(x["id"])
        if x["tipo"] == "comum":
            continue
        pracas = x.get("pracas")
        if x.get("natureza") not in natures or not isinstance(x.get("margem"), (int, float)) or x["margem"] <= 0 \
                or not pracas or not isinstance(pracas, list) \
                or any(not isinstance((c.location(p) or {}).get("population"), int) for p in pracas):
            rep.error("SCHEMA", f"inovação {x['id']}: natureza ∈ {list(natures)}, margem > 0 e pracas "
                                f"(locais com population) (rules/domain.json#investment.inovacao)", rel)
            continue
        if "concorrentes" in x:
            rep.error("INNOVATION_COPIED", f"inovação {x['id']}: o que o reencarnado trouxe ninguém replica nem abre concorrência; quem viu, "
                                           f"roubou ou trabalhou com ele faz no máximo uma imitação pior, que não divide a procura "
                                           f"(rules/domain.json#investment.inovacao.copy)", rel)
        if (pc.get("profile") or {}).get("origin") != "reincarnated":
            rep.error("INNOVATION_NATIVE", f"inovação {x['id']}: o que o mundo não tem só o PC reencarnado traz; o nativo investe como "
                                           f"comum (rules/domain.json#investment.inovacao)", rel)
        far = [p for p in pracas if p not in roads and not (set(c.location_chain(p)) & (home | famed))]
        if far:
            rep.error("INVESTMENT_REACH", f"inovação {x['id']}: {', '.join(far)} fora do alcance — praça no domínio, com rota da capital "
                                          f"ou com renome do PC (rules/domain.json#investment.inovacao)", rel)


def _institutions(c: Campaign, d: dict, rep: Report, rel: str, rules: dict) -> None:
    from .domain import face_ids, faced

    inst_rules = rules.get("institutions") or {}
    maturation = inst_rules.get("maturation_seasons") or {}
    trs = {r.get("id") for r in c.load("world/table_rules.json", {"rules": []}).get("rules") or [] if isinstance(r, dict)}
    seen = set()
    for i in d.get("instituicoes", []) or []:
        i = i if isinstance(i, dict) else {}
        f = i.get("fundo")
        fund_ok = f is None or isinstance(f, dict) and all(isinstance(f.get(k, 0), int) and f.get(k, 0) >= 0
                                                           for k in ("saldo_copper", "entrada_estacao_copper")) \
            and f.get("garantidor") in (None, "tesouro") \
            and all(isinstance(s, dict) and s.get("para") and isinstance(s.get("copper_estacao"), int) and s["copper_estacao"] >= 0
                    for s in f.get("saidas") or [])
        mat = maturation.get(i.get("tipo"))
        if not i.get("id") or i["id"] in seen or not i.get("nome") or mat is None or not fund_ok \
                or not isinstance(i.get("custo_estacao_copper", 0), int) or i.get("custo_estacao_copper", 0) < 0 \
                or not all(isinstance(i.get(k, []), list) for k in ("ganha", "perde", "eixos")) \
                or not set(i.get("eixos") or []) <= set(rules.get("throne_axes") or []) \
                or i.get("estado", "nova") not in inst_rules.get("states", []) \
                or not isinstance(i.get("maturacao", 0), int) or not 0 <= i.get("maturacao", 0) <= mat \
                or (i.get("estado") == "funcionando" and i.get("maturacao") != 0):
            rep.error("SCHEMA", f"instituição {i.get('id')}: id único, nome, tipo ∈ {list(maturation)}, custo_estacao_copper ≥ 0, "
                                f"ganha/perde/eixos listas (eixos do trono), estado ∈ {inst_rules.get('states')} (funcionando só madura), "
                                f"maturacao 0 até a do tipo, fundo {{saldo_copper, entrada_estacao_copper, saidas [{{para, copper_estacao}}], "
                                f"garantidor: tesouro}} (rules/domain.json#institutions)", rel)
            continue
        seen.add(i["id"])
        if i.get("regra") and i["regra"] not in trs:
            rep.error("REF", f"instituição {i['id']}: regra {i['regra']} não está em world/table_rules.json", rel)
        sem = [x for x in [i.get("dono")] if not faced(c, [x])] \
            + [x for x in i.get("perde") or [] if not (isinstance(x, str) and faced(c, face_ids(c, x)))]
        if sem:
            rep.error("INSTITUTION_FACELESS", f"instituição {i['id']}: sem rosto que o mundo vivo alcance: {', '.join(map(str, sem))}. "
                                              f"O dono é NPC com ficha e agent_state, que opera e responde; quem perde é NPC assim ou "
                                              f"poder do mapa com face ou membro assim, senão ninguém cobra (rules/domain.json#institutions)", rel)


# ---------------------------------------------------------------- governo do domínio (SM §29, §30, §30-A, §30-A-2, §30-B)
def _domain_governance(c: Campaign, d: dict, rep: Report, rel: str, chars: dict) -> None:
    rules = c.universe.rules("domain")
    modes = list(rules.get("delegation", {}).get("modes", {}))
    pop = int(d.get("populacao", 0) or 0)
    verbas = 0
    pastas = [m.get("pasta") for m in d.get("ministros", []) or []]
    for dup in sorted({p for p in pastas if pastas.count(p) > 1}):
        rep.error("SCHEMA", f"pasta '{dup}' com mais de um titular: cada pasta é UMA pessoa (SM §30-A)", rel)
    for m in d.get("ministros", []) or []:
        if (chars.get(m.get("npc")) or {}).get("kind") == "pc":
            rep.error("MINISTER_REF", f"o governante não ocupa pasta: ministro é NPC de confiança (SM §30-A): {m.get('npc')}", rel)
        v = m.get("verba_estacao_copper", 0)
        if not isinstance(v, int) or v < 0:
            rep.error("SCHEMA", f"ministro {m.get('npc')}: verba_estacao_copper deve ser inteiro ≥ 0", rel)
            continue
        verbas += v
        mode = m.get("delegacao", "verba")
        if mode not in modes:
            rep.error("SCHEMA", f"ministro {m.get('npc')}: delegacao ∈ {modes} (SM §30)", rel)
        if mode == "circuito_fechado" and not m.get("gatilhos"):
            rep.error("SCHEMA", f"ministro {m.get('npc')}: circuito fechado exige 'gatilhos' objetivos (SM §30)", rel)
        if (chars.get(m.get("npc")) or {}).get("status") not in (None, "alive"):
            rep.error("MINISTER_REF", f"ministro {m.get('npc')} não está vivo e presente: a pasta precisa de novo titular (SM §30-A)", rel)
    if isinstance(d.get("despesa_estacao"), int) and verbas > d["despesa_estacao"]:
        rep.error("DOMAIN_BUDGET", f"verbas das pastas somam {verbas} > despesa da estação {d['despesa_estacao']}: a verba aprovada é parte da despesa (SM §30)", rel)
    tax = d.get("imposto")
    if tax is not None:
        lo, hi = rules["gdp"]["tax_share"]
        if not isinstance(tax, (int, float)) or not 0 <= tax <= 1:
            rep.error("SCHEMA", "imposto é fração da produção entre 0 e 1 (SM §30-B)", rel)
        elif not lo <= tax <= hi:
            rep.warn("TAX_OUT_OF_BAND", f"imposto {tax:.0%} fora de {lo:.0%}–{hi:.0%}: alto = ouro e rancor; baixo = amor e cofre vazio (SM §30) — refletir no sentimento", rel)
    debt = 0
    for x in d.get("divida", []) or []:
        if not x.get("credor") or not isinstance(x.get("principal_copper"), int) or x["principal_copper"] < 0 \
                or not isinstance(x.get("juros_estacao", 0), (int, float)) or not 0 <= x.get("juros_estacao", 0) <= 1:
            rep.error("SCHEMA", "dívida exige credor, principal_copper (inteiro ≥ 0) e juros_estacao (0–1) (SM §30-A-2)", rel)
            continue
        debt += x["principal_copper"]
    if isinstance(d.get("tesouro_copper"), (int, float)) and d["tesouro_copper"] < 0 and debt < -d["tesouro_copper"]:
        rep.error("DEBT_UNREGISTERED", f"tesouro {d['tesouro_copper']} sem dívida registrada que o cubra ({debt}) (SM §30-A-2)", rel)
    for p in d.get("projetos", []) or []:
        if not (p.get("nome") or p.get("id")) or not isinstance(p.get("estacoes_restantes", 0), int) or p.get("estacoes_restantes", 0) < 0 \
                or not isinstance(p.get("custo_estacao_copper", 0), int) or p.get("status", "andamento") not in ("andamento", "concluido", "suspenso"):
            rep.error("SCHEMA", "projeto exige nome, custo_estacao_copper e estacoes_restantes inteiros ≥ 0, status andamento|concluido|suspenso (SM §30)", rel)
    _institutions(c, d, rep, rel, rules)
    _investments(c, d, rep, rel, rules)
    lg = rules.get("legitimacy") or {}
    trono = d.get("trono")
    axis = (lg.get("endorsement") or {}).get("field")  # o eixo de aval do universo
    vals = lg.get(axis, {}) if axis else {}
    if trono is not None and not (isinstance(trono, dict) and isinstance(trono.get("desde_ano"), int)
                                  and trono.get("direito") in lg.get("right", {})
                                  and (not axis or trono.get(axis, lg["endorsement"].get("default")) in vals)):
        rep.error("SCHEMA", f"trono exige desde_ano (inteiro), direito ∈ {list(lg.get('right', {}))}"
                            + (f", {axis} ∈ {list(vals)}" if axis else "") + " e dinastia opcional (rules/domain.json#legitimacy)", rel)
    fontes = d.get("fontes") or []
    if any(not isinstance(f, dict) for f in fontes):
        rep.warn("DOMAIN_SOURCES", "fonte da renda em texto: a petição ou a política sobre ela não tem conta; grave "
                                   "[{nome, renda_estacao_copper, regiao}] com a soma igual a renda_estacao (rules/domain.json#sources)", rel)
    elif fontes and (not all(f.get("nome") and isinstance(f.get("renda_estacao_copper"), int) and f["renda_estacao_copper"] >= 0 for f in fontes)
                     or sum(f["renda_estacao_copper"] for f in fontes) != d.get("renda_estacao")):
        rep.error("DOMAIN_SOURCES", f"fontes: cada uma com nome e renda_estacao_copper ≥ 0, e a soma igual a renda_estacao "
                                    f"({d.get('renda_estacao')}) (rules/domain.json#sources)", rel)
    mil = d.get("militar")
    if isinstance(mil, dict) and pop and not mil.get("reason"):
        prop = rules.get("military_proportionality", {})
        standing = int(mil.get("guarda", 0) or 0) + int(mil.get("cavaleiros", 0) or 0)
        if standing > pop * float(prop.get("standing_max_share", 1)):
            rep.error("MILITARY_PROPORTION", f"tropa permanente {standing} > {prop['standing_max_share']:.0%} de {pop} habitantes: casa pequena não banca exército de reino (SM §30-B)", rel)
        if int(mil.get("leva", 0) or 0) > pop * float(prop.get("levy_max_share", 1)):
            rep.error("MILITARY_PROPORTION", f"leva {mil['leva']} > {prop['levy_max_share']:.0%} de {pop} habitantes (SM §30-B)", rel)
    if d.get("regente"):
        if (chars.get(d["regente"]) or {}).get("status") != "alive":
            rep.error("REF", f"regente precisa ser NPC vivo estabelecido: {d['regente']} (SM §30: governar à distância)", rel)
    if d.get("suserano") and not c.entity_exists(d["suserano"]):
        rep.error("REF", f"suserano inexistente: {d['suserano']} (SM §29)", rel)
    if d.get("tributo") is not None:
        lo, hi = rules.get("vassal_obligations", {}).get("tribute_share", [0, 1])
        if not isinstance(d["tributo"], (int, float)) or not 0 <= d["tributo"] <= 1:
            rep.error("SCHEMA", "tributo é fração da renda da estação entre 0 e 1 (SM §29)", rel)
        elif not lo <= d["tributo"] <= hi:
            rep.warn("TRIBUTE_OUT_OF_BAND", f"tributo {d['tributo']:.0%} fora de {lo:.0%}–{hi:.0%} (rules/domain.json#vassal_obligations)", rel)
    casa = c.faction(d["casa"]) if d.get("casa") else None
    if casa and (casa.get("sovereignty") or {}).get("kind") == "vassala" and (not d.get("suserano") or d.get("tributo") is None):
        rep.warn("VASSAL_OBLIGATIONS", "domínio de casa vassala sem 'suserano' e 'tributo': o título traz impostos à coroa e leva (SM §29)", rel)
    powers = {p.get("id") for p in c.load("world/political_map.json", {"powers": []}).get("powers", [])}
    sched = {s.get("id") for s in c.load("agent_state/world.json", {}).get("scheduled", []) or []}
    for t in d.get("tratados", []) or []:
        if t.get("com") not in powers:
            rep.error("POLITICAL_DISCIPLINE", f"tratado com {t.get('com')}, que não está no mapa político (SM §30)", rel)
        if "obrigacoes" not in t:
            rep.warn("TREATY_OBLIGATIONS", f"tratado com {t.get('com')} sem 'obrigacoes': o que tem prazo vira agendamento "
                                           f"(rules/domain.json#treaty_obligations)", rel)
        for i, o in enumerate(t.get("obrigacoes") or [] if isinstance(t.get("obrigacoes", []), list) else [None]):
            if not (isinstance(o, dict) and str(o.get("quem") or "").strip() and str(o.get("o_que") or "").strip()
                    and (o.get("schedule") or str(o.get("sem_prazo") or "").strip())):
                rep.error("SCHEMA", f"tratado com {t.get('com')}, obrigacoes[{i}]: {{quem, o_que, schedule | sem_prazo}} "
                                    f"(rules/domain.json#treaty_obligations)", rel)
            elif o.get("schedule") and o["schedule"] not in sched:
                rep.error("REF", f"tratado com {t.get('com')}, obrigacoes[{i}]: {o['schedule']} não está em agent_state/world.json#scheduled", rel)
    if d.get("estacao_processada") is not None:
        from .domain import season_index

        idx, label = season_index(c)
        if idx - int(d["estacao_processada"]) >= 2:
            rep.warn("DOMAIN_SEASON_OPEN", f"o fechamento anterior a {label} não foi feito: renda, projetos e pastas pararam (SM §30; domain --season)", rel)


# ---------------------------------------------------------------- domínio (SM §30–30-C)
def _domains(c: Campaign, rep: Report, chars: dict) -> None:
    for rel in c.listdir("world/domains"):
        d = c.load(rel)
        for key in ("id", "nome", "escala", "populacao", "capital", "tesouro_copper", "renda_estacao", "despesa_estacao"):
            if key not in d:
                rep.error("SCHEMA", f"ficha de domínio sem '{key}' (SM §30)", rel)
        _domain_governance(c, d, rep, rel, chars)
        if c.universe.rules("domain").get("tenure"):  # T-012: posse em três camadas (só o universo com a regra)
            for t in d.get("territorio") or []:
                if t.get("camada") not in ("jurisdicao", "propriedade", "concessao"):
                    rep.error("SCHEMA", f"territorio: camada {t.get('camada')!r} (jurisdicao | propriedade | concessao; "
                                        f"rules/domain.json#tenure)", rel)
                elif t["camada"] == "concessao" and not ((t.get("encargo") or {}).get("cargo")):
                    rep.error("TENURE_NO_OFFICE", f"concessão {t.get('id') or t.get('nome')}: o encargo aponta um cargo (encargo.cargo: "
                                                  f"o titular resolve fora de cena, nunca anzol no PC; rules/domain.json#tenure)", rel)
        for region, s in (d.get("sentimento") or {}).items():
            for metric in ("aprovacao", "devocao"):
                v = s.get(metric)
                if not isinstance(v, int) or not 0 <= v <= 100:
                    rep.error("SENTIMENT_RANGE", f"{region}.{metric}={v} fora de 0–100 (SM §30-C)", rel)
        if "banco" in d:
            _bank(c, d["banco"], rep, rel, chars)
        _wars(c, d, rep, rel, chars)
        _attraction(c, d, rep, rel)
        for m in d.get("mesadas", []) or []:  # rules/domain.json#household
            if m.get("para") not in chars or not isinstance(m.get("copper"), int) or m["copper"] < 0 or not m.get("decidido"):
                rep.error("SCHEMA", f"mesada {{para: <ficha>, copper: <int ≥ 0>, decidido: <turno e motivo do chefe>}}, não {m} "
                                    f"(rules/domain.json#household)", rel)
        for m in d.get("ministros", []) or []:
            if m.get("npc") not in chars:
                rep.error("MINISTER_REF", f"ministro precisa ser NPC estabelecido: {m.get('npc')} (SM §30-A)", rel)
            for key in ("pasta", "traco", "origem_da_confianca"):
                if not m.get(key):
                    rep.error("SCHEMA", f"ministro {m.get('npc')} sem '{key}' (SM §30-A)", rel)


def _powers(c: Campaign) -> set:
    return {p.get("id") for p in c.load("world/political_map.json", {"powers": []}).get("powers", [])}


def _wars(c: Campaign, d: dict, rep: Report, rel: str, chars: dict) -> None:
    """Guerra de domínio em 3 camadas (SM §30, §34; rules/domain.json#war): estratégica → tática → consequência."""
    from .dice import read_log

    wars = d.get("guerras")
    if not wars:
        return
    rules = c.universe.rules("domain")["war"]
    phases = rules["phases"]
    if not isinstance(wars, dict):
        rep.error("WAR_SCHEMA", "guerras é objeto {<id>: {...}} (rules/domain.json#war.sheet)", rel)
        return
    log = read_log(c.root)
    powers = _powers(c)
    for wid, w in wars.items():
        where = f"guerras.{wid}"
        if not isinstance(w, dict) or w.get("fase") not in phases or not isinstance(w.get("batalhas", []), list):
            rep.error("WAR_SCHEMA", f"{where}: fase ∈ {phases} e batalhas lista (rules/domain.json#war.sheet)", rel)
            continue
        if w.get("contra") not in powers:
            rep.error("POLITICAL_DISCIPLINE", f"{where}: guerra contra {w.get('contra')}, que não está no mapa político (SM §30)", rel)
        stage = phases.index(w["fase"])
        strat = w.get("estrategica") or {}
        if stage >= 1:
            roll = log.get(str(strat.get("roll")))
            if not strat.get("comandante") or strat["comandante"] not in chars:
                rep.error("WAR_LAYERS", f"{where}: camada estratégica sem comandante (personagem) — INT dos comandantes define as condições (SM §34)", rel)
            elif roll is None or roll.get("actor") != strat["comandante"]:
                rep.error("WAR_ROLL", f"{where}: estratégica cita rolagem {strat.get('roll')} que não é do comandante {strat['comandante']} "
                                      f"no dice/log (o dado nunca sai da imaginação)", rel)
        if stage >= 2 and not w.get("batalhas"):
            rep.error("WAR_LAYERS", f"{where}: consequência sem batalha jogada — a camada tática são 1–2 batalhas em cena (SM §30)", rel)
        for b in w.get("batalhas", []):
            roll = log.get(str((b or {}).get("moral_roll")))
            if roll is None or not str(roll.get("expr", "")).startswith(rules.get("morale_expr_prefix", "2d6")):
                rep.error("WAR_ROLL", f"{where}: batalha {(b or {}).get('id')} sem moral rolada (2d6 + liderança, log_id do dado; SM §34)", rel)
        if w["fase"] == "encerrada":
            cons = w.get("consequencia") or {}
            dead = cons.get("mortos_com_nome") or []
            alive = [x for x in dead if (chars.get(x) or {}).get("status") != "dead"]
            if not dead or alive or not (cons.get("mapa") or cons.get("tratado")):
                rep.error("WAR_CONSEQUENCE", f"{where}: guerra encerrada exige mortos com nome (status dead{': ' + ', '.join(alive) if alive else ''}) "
                                             f"e mapa ou tratado — guerra deixa fatura narrativa SEMPRE (SM §34)", rel)


def _attraction(c: Campaign, d: dict, rep: Report, rel: str) -> None:
    camps = d.get("campanhas_atracao")
    if not camps:
        return
    if not isinstance(camps, dict):
        rep.error("SCHEMA", "campanhas_atracao é objeto {<id>: {alvo, mensagem, inicio_day}} (rules/domain.json#population_attraction)", rel)
        return
    powers = _powers(c)
    allies = {t.get("com") for t in d.get("tratados", []) or []}
    for cid, camp in camps.items():
        if not isinstance(camp, dict) or not isinstance(camp.get("inicio_day"), int) or not camp.get("mensagem"):
            rep.error("SCHEMA", f"campanhas_atracao.{cid}: alvo, mensagem e inicio_day (inteiro) (rules/domain.json#population_attraction)", rel)
            continue
        if camp.get("alvo") != "sem_reino" and camp.get("alvo") not in powers:
            rep.error("POLITICAL_DISCIPLINE", f"campanhas_atracao.{cid}: alvo {camp.get('alvo')} fora do mapa político (ou 'sem_reino')", rel)
        if camp.get("alvo") in allies:
            rep.error("ATTRACTION_ALLY", f"campanhas_atracao.{cid}: recrutar população de {camp['alvo']}, com quem há tratado, destrói o tratado — "
                                         f"rompa-o no mesmo turno (SM §30)", rel)


def bank_reserve_need(bank: dict) -> int:
    moeda = bank.get("moeda") or {}
    return round(float(bank.get("reserva_minima", 0) or 0) * (int(moeda.get("emitido_copper", 0) or 0) + int(bank.get("depositos_copper", 0) or 0)))


def _bank(c: Campaign, bank: dict, rep: Report, rel: str, chars: dict) -> None:
    """Banco do domínio (SM §30-A-2): campos de rules/domain.json#fazenda.bank_fields; só o PC reencarnado o cria."""
    moeda = bank.get("moeda") if isinstance(bank, dict) else None
    ints = ("reservas_copper", "depositos_copper", "emprestimos_copper")
    ok = isinstance(bank, dict) and bank.get("nome") and isinstance(moeda, dict) and moeda.get("nome") and moeda.get("lastro") \
        and isinstance(moeda.get("emitido_copper"), int) and moeda["emitido_copper"] >= 0 \
        and all(isinstance(bank.get(k), int) and bank[k] >= 0 for k in ints) \
        and all(isinstance(bank.get(k), (int, float)) and 0 <= bank[k] <= 1 for k in ("reserva_minima", "juros_estacao")) \
        and isinstance(bank.get("confianca"), int) and 0 <= bank["confianca"] <= 100
    if not ok:
        rep.error("BANK_SCHEMA", "banco exige nome, moeda {nome, emitido_copper ≥ 0, lastro}, reservas/depósitos/empréstimos inteiros ≥ 0, "
                                 "reserva_minima e juros_estacao 0–1, confianca 0–100 (rules/domain.json#fazenda)", rel)
        return
    pc = chars.get(c.meta.get("player_character")) or {}
    if (pc.get("profile") or {}).get("origin") != "reincarnated":
        rep.error("MONOPOLY_REPLICATED", "banco central e papel-moeda são conceito da Terra: só o PC reencarnado os cria (SM §5-A, §30-A-2)", rel)
    if bank["reservas_copper"] < bank_reserve_need(bank):
        rep.warn("BANK_UNDER_RESERVED", f"reservas {bank['reservas_copper']} < {bank_reserve_need(bank)} (reserva mínima × notas e depósitos): "
                                        f"má gestão é causa legítima de corrida (SM §30-A-2)", rel)


# ---------------------------------------------------------------- escopo de regra (SM §29)
def _table_rules(c: Campaign, rep: Report) -> None:
    seen: set = set()
    for r in c.load("world/table_rules.json", {"rules": []}).get("rules", []):
        rid = r.get("id")
        if not rid or rid in seen:  # o append do Dev gravou um 2º TR0002 e passou (achado don_asura T000103)
            nums = [int(x[2:]) for x in seen if str(x).startswith("TR") and str(x)[2:].isdigit()]
            rep.error("TABLE_RULE_ID", f"regra de mesa com id {'ausente' if not rid else 'repetido ' + rid}: "
                                       f"a nova leva o próximo livre (TR{max(nums, default=0) + 1:04d})", "world/table_rules.json")
        seen.add(rid)
        scope = str(r.get("scope", ""))
        head, _, target = scope.partition(":")
        if head == "mundo" and not target:
            continue
        if head == "reino" and target and c.entity_exists(target):
            continue
        if head == "dominio" and target and c.exists(f"world/domains/{target}.json"):
            continue
        rep.error("SCOPE_REQUIRED", f"regra de mesa {r.get('id')} sem escopo válido (mundo | reino:<id> | dominio:<id>) (SM §29)", "world/table_rules.json")


# ---------------------------------------------------------------- leis por região (rules/laws.json + world/table_rules.json)
def law_status(c: Campaign, theme: str, location: str | None) -> tuple[str | None, str]:
    """Situação do tema no local: 'crime' | 'legal' | None, e de onde veio. O escopo mais específico da cadeia vence."""
    chain = c.location_chain(location)
    best: tuple[int, int, str, str] | None = None  # (posição na cadeia, prioridade, status, fonte)

    def consider(lid: str, status: str, source: str, prio: int) -> None:
        nonlocal best
        if lid in chain:
            cand = (chain.index(lid), prio, status, source)
            if best is None or cand[:2] < best[:2]:
                best = cand

    rules = c.universe.rules("laws") if (c.universe.root / "rules" / "laws.json").exists() else {}
    t = (rules.get("themes") or {}).get(theme) or {}
    for lid in t.get("crime_in", []):
        consider(lid, "crime", f"rules/laws.json#{theme}", 1)
    for lid in t.get("legal_in", []):
        consider(lid, "legal", f"rules/laws.json#{theme}", 1)
    for r in c.load("world/table_rules.json", {"rules": []}).get("rules", []):
        lei = r.get("lei") or {}
        if lei.get("tema") != theme or lei.get("status") not in ("crime", "legal"):
            continue
        head, _, target = str(r.get("scope", "")).partition(":")
        if head == "reino":
            consider(target, lei["status"], f"world/table_rules.json#{r.get('id')}", 0)
        elif head == "dominio" and c.exists(f"world/domains/{target}.json"):  # o domínio inteiro, não só a capital (recado nº 37 B3)
            from .world import domain_places

            for lid in domain_places(c.load(f"world/domains/{target}.json")):
                consider(lid, lei["status"], f"world/table_rules.json#{r.get('id')}", 0)
        elif head == "mundo":
            consider(chain[-1] if chain else "", lei["status"], f"world/table_rules.json#{r.get('id')}", 0)
    return (best[2], best[3]) if best else (None, "")


# ---------------------------------------------------------------- jurisdição da facção soberana (DEV-20261123-01)
def jurisdiction(c: Campaign, fid: str | None) -> tuple[list[str], str, str] | None:
    """(lei_em, meios_fora, fonte) da facção soberana: o 'jurisdiction' da ficha, o canon_ref que é local (a coroa) ou o
    padrão do cânone (rules/laws.json#jurisdiction.canon). None: não é soberana ou ninguém disse onde ela tem lei."""
    fac = c.load(f"entities/factions/{fid}.json", None) if fid and c.exists(f"entities/factions/{fid}.json") else None
    if not fac or ((fac.get("sovereignty") or {}).get("kind") != "soberana" and not (fac.get("jurisdiction") or {}).get("lei_em")):
        return None  # o órgão subordinado que diz onde tem lei também conta
    rule = (c.universe.rules("laws") if (c.universe.root / "rules" / "laws.json").exists() else {}).get("jurisdiction") or {}
    own, ref = fac.get("jurisdiction") or {}, fac.get("canon_ref")
    canon = (rule.get("canon") or {}).get(ref) or {}
    if own.get("lei_em"):
        lei, src = own["lei_em"], f"entities/factions/{fid}.json#jurisdiction"
    elif ref and c.location(ref):
        lei, src = [ref], f"entities/factions/{fid}.json#canon_ref"
    elif canon.get("lei_em"):
        lei, src = canon["lei_em"], f"rules/laws.json#jurisdiction.canon.{ref}"
    else:
        return None
    return list(lei), own.get("meios_fora") or canon.get("meios_fora") or rule.get("meios_fora", ""), src


def jurisdiction_lines(c: Campaign, npcs: list[str], location: str | None) -> list[str]:
    """🏛️ A facção soberana de quem está na cena, onde ela não tem lei: proibir, fechar, prender ou confiscar ali é da lei do
    lugar; os meios dela são os de fora (a Igreja em Ars do giraud_ashton T000036, DEV-20261123-01)."""
    by_fac: dict[str, list[str]] = {}
    for n in npcs:
        ids = (c.character(n) or {}).get("faction_ids")
        for fid in ids if isinstance(ids, list) else []:
            by_fac.setdefault(fid, []).append(n)
    chain = c.location_chain(location) if by_fac else []  # o cânone só se lê quando há facção (turn add sem NPC não o toca)
    if not chain:
        return []
    out = []
    for fid, who in by_fac.items():
        j = jurisdiction(c, fid)
        if not j or set(j[0]) & set(chain):
            continue
        name = lambda lid: (c.location(lid) or {}).get("name") or lid  # noqa: E731
        fname = (c.load(f"entities/factions/{fid}.json", {}) or {}).get("name") or fid
        out.append(f"🏛️ {fname} ({', '.join(who)}) em {name(chain[0])}: sem lei aqui (lei em {', '.join(map(name, j[0]))}). "
                   f"Proibir, fechar, prender ou confiscar aqui é da lei do lugar; fora da lei dela, os meios são: {j[1]} ({j[2]})")
    return out


# ---------------------------------------------------------------- soberania de casa/facção nova (SM §29)
def _sovereignty(c: Campaign, rep: Report) -> None:
    for fid, fac in c.factions().items():
        where = f"entities/factions/{fid}.json"
        s = fac.get("sovereignty")
        if not isinstance(s, dict) or s.get("kind") not in SOVEREIGNTY:
            rep.error("FACTION_SOVEREIGNTY",
                      f"facção sem soberania: sovereignty.kind ∈ {SOVEREIGNTY} (SM §29 — respondida na primeira aparição)", where)
            continue
        if s["kind"] in ("vassala", "subordinada") and not (s.get("of") and c.entity_exists(s["of"])):
            rep.error("FACTION_SOVEREIGNTY", f"'{s['kind']}' exige 'of' com o reino/território/organização acima (SM §29)", where)
        if s["kind"] == "soberana" and not s.get("justification"):
            rep.error("FACTION_SOVEREIGNTY", "soberana exige 'justification': por que nenhum vizinho a anexou (SM §29)", where)
        if s["kind"] == "soberana" and jurisdiction(c, fid) is None:  # a Igreja com lei em Ars (DEV-20261123-01)
            rep.warn("FACTION_NO_JURISDICTION", "soberana sem dizer onde tem lei: 'jurisdiction': {\"lei_em\": [<local>], "
                                                "\"meios_fora\": \"o que ela pode fora dali\"}, ou canon_ref de local ou de "
                                                "organização com padrão em rules/laws.json#jurisdiction.canon", where)
        if "banco" in fac:
            rep.error("MONOPOLY_REPLICATED", "facção nativa com banco central/papel-moeda: o mundo vê o resultado, nunca replica o princípio "
                                             "(SM §5-A, §30-A-2 — roubar o segredo é gancho, copiar é impossível)", where)
        if "venerates" in fac and c.character(fac.get("venerates") or "") is None:
            rep.error("REF", f"culto venera quem não existe: {fac.get('venerates')} (personagem da campanha)", where)


# ---------------------------------------------------------------- recompensa de quest (SM §24)
def _name_fame(c: Campaign, named: str, q: dict) -> tuple[int, int]:
    """Renome e reputação do nome contratado na região do contratante (a cadeia de locais do giver; SM §28, fama é local)."""
    data = c.load("world/fame.json", {"regions": {}})
    regions = (data.get("regions") if named == c.meta.get("player_character")
               else ((data.get("names") or {}).get(named) or {}).get("regions")) or {}
    chain = c.location_chain((c.character(q.get("giver") or "") or {}).get("location") or q.get("location"))
    rec = next((regions[x] for x in chain if x in regions), {})
    return int(rec.get("renome", 0)), int(rec.get("reputacao", 50))


def _quest_rewards(c: Campaign, rep: Report) -> None:
    econ = c.universe.rules("economy")
    table, by_name = econ.get("quest_rewards", {}), econ.get("hired_by_name") or {}
    for qid, q in c.quests().items():
        named = q.get("hired_by_name")
        if named and q.get("rank") not in table:
            rep.error("QUEST_REWARD_NAME", f"contrato pelo nome de {named} sem 'rank' (F–S) pelo risco que o cartão mediria "
                                           f"(guild.json#quest_types; economy.json#hired_by_name)", f"quests/{qid}.json")
            continue
        if (q.get("type") != "guild" and not named) or q.get("rank") not in table:
            continue
        reward = q.get("reward") or {}
        if reward.get("pending"):  # a acertar em cena (reclassificação, negociação): o valor fecha com a quest
            if q.get("status") == "completed":
                rep.error("QUEST_REWARD_PENDING", "quest concluída com recompensa a acertar: grave reward.copper e "
                                                  "reward.pending false no mesmo turno", f"quests/{qid}.json")
            continue
        copper = reward.get("copper")
        if copper is None:
            continue
        paid = int(copper) + int(q.get("advance_paid_copper", 0) or 0)
        lo, hi = table[q["rank"]]
        days = q.get("escort_days")
        daily = (c.universe.rules("economy").get("escort", {}).get("daily") or {}).get(q["rank"])
        if days and daily:  # escolta: diária × dias (economy.json#escort)
            hi = max(hi, daily[1] * days)
        if named:  # o prêmio da fama tem teto e piso, e o reward_reason não abre (decisão do autor, 2026-11-05)
            renome, rp = _name_fame(c, named, q)
            good = rp >= int(by_name.get("reputation_min", 50))
            prem = max((p for r, p in by_name.get("premium") or [[0, 0]] if renome >= r), default=0) if good else 0
            top = int(hi * (1 + prem))
            floor = (lo + hi) // 2 if good and renome >= int(by_name.get("floor_from", 20)) else lo
            asked = str(q.get("reward_reason") or "").startswith(by_name.get("pc_discount_prefix") or "pedido do PC:")
            if paid > top or (paid < floor and not asked):
                rep.error("QUEST_REWARD_NAME", f"contrato pelo nome de {named}: {paid} {c.universe.money_label} fora de {floor}–{top} (faixa {lo}–{hi} "
                                               f"do rank {q['rank']}; renome {renome} e reputação {rp} na região do contratante: "
                                               f"prêmio {prem:.0%}{', piso no meio da faixa' if floor > lo else ''}). O reward_reason "
                                               f"não abre esse limite; abaixo do piso só quando o PC pede: reward_reason "
                                               f"'{by_name.get('pc_discount_prefix', 'pedido do PC:')} …' (economy.json#hired_by_name)",
                          f"quests/{qid}.json")
            continue
        if not lo <= paid <= hi and not q.get("reward_reason"):
            rep.error("QUEST_REWARD", f"recompensa {paid} {c.universe.money_label} fora da faixa {lo}–{hi} de uma quest {q['rank']} "
                                      f"(SM §24; justificar em 'reward_reason', ou 'reward.pending': true se o valor será acertado em cena)",
                      f"quests/{qid}.json")


# ---------------------------------------------------------------- vitória tem eco (SM §38-A)
def _ids(v) -> list:
    return v if isinstance(v, list) else [v] if v else []


def echoes_due(c: Campaign) -> list[dict]:
    """Feitos públicos do PC sem eco depois do prazo, ou só com eco negativo — rules/social.json#victory_echo."""
    rule = c.universe.rules("social").get("victory_echo", {})
    neg = set(rule.get("negative_kinds", []))
    events = [e for rel in c.listdir("events") for e in c.load(rel).get("events", [])]
    echoes: dict[str, list] = {}
    for e in events:
        for fid in _ids(e.get("echo_of")):
            echoes.setdefault(fid, []).append(e.get("echo_kind"))
    pc, today, out = c.meta.get("player_character"), c.today(), []
    for e in events:
        if not _is_feat(c, e) or not _world_saw(c, e):
            continue
        kinds = echoes.get(e.get("id"), [])
        if not kinds and today - int(e.get("day", today)) >= int(rule.get("days", 7)):
            out.append({"event": e["id"], "summary": e.get("summary"), "problem": "ECHO_MISSING"})
        elif kinds and all(k in neg for k in kinds):
            out.append({"event": e["id"], "summary": e.get("summary"), "problem": "ECHO_ONLY_NEGATIVE"})
    return out


def _world_saw(c: Campaign, e: dict) -> bool:
    """Alguém do mundo viu o feito: testemunha fora do PC, do patrono e de quem serve o PC (sombra, tropa). O feito secreto
    não cobra eco; a recompensa segue (DEV-20261217-SL-89, klein E000264 e E000276: só o Sistema e a legião viram)."""
    from .apply_narrative import _patron_id
    from .troops import serves

    pc = c.meta.get("player_character")
    mine = {pc, _patron_id(c)}
    return any(w not in mine and not serves(c.character(w), pc) for w in e.get("witnesses") or [] if isinstance(w, str))


def _echoes(c: Campaign, rep: Report) -> None:
    rule = c.universe.rules("social").get("victory_echo", {})
    kinds = set(rule.get("positive_kinds", [])) | set(rule.get("negative_kinds", []))
    ids = {e.get("id") for rel in c.listdir("events") for e in c.load(rel).get("events", [])}
    for rel in c.listdir("events"):
        for e in c.load(rel).get("events", []):
            if not e.get("echo_of"):
                continue
            for fid in _ids(e["echo_of"]):
                if fid not in ids:
                    rep.error("REF", f"{e.get('id')}: echo_of aponta para evento inexistente {fid}", rel)
            if e.get("echo_kind") not in kinds:
                rep.error("ECHO_KIND", f"{e.get('id')}: echo_kind '{e.get('echo_kind')}' fora de {sorted(kinds)} "
                                       f"(rules/social.json#victory_echo)", rel)
    for d in echoes_due(c):
        msg = ("feito público do PC sem eco do mundo no prazo: alguém precisa dar ou oferecer algo (SM §38-A — consequência "
               "do que o PC construiu não conta)" if d["problem"] == "ECHO_MISSING"
               else "feito só com eco negativo (medo/cobiça): falta um eco positivo, salvo motivo (rules/social.json#victory_echo)")
        rep.warn(d["problem"], f"{d['event']} — {msg}", "events")


# ---------------------------------------------------------------- recompensa com impacto (rules/rewards.json)
def house_of_pc(c: Campaign) -> set[str]:
    """Quem é da casa do PC: membros das facções com leader = PC (o PC fora)."""
    pc = c.meta.get("player_character")
    return {m for f in c.factions().values() if f.get("leader") == pc for m in f.get("members") or []} - {pc}


def _is_feat(c: Campaign, e: dict) -> bool:
    """Feito do PC: o PC em actors, ou (feito da casa, decisão do autor de 2026-11-05, recado nº 22) um membro da casa do
    PC em actors com o PC entre as testemunhas: o rei que delega também tem feito (dante T000128, Gerard × Rolf; j3)."""
    rule = c.universe.rules("social").get("victory_echo", {})
    pc, actors = c.meta.get("player_character"), e.get("actors") or []
    if not (e.get("feat") and e.get("witnesses") and int(e.get("importance", 0)) >= int(rule.get("min_importance", 6))):
        return False
    return pc in actors or (pc in (e.get("witnesses") or []) and bool(set(actors) & house_of_pc(c)))


def feat_undecided(c: Campaign, e: dict) -> bool:
    """Evento público do PC, de peso, com o feat em branco (achado dante_silbern E000259: a flecha que fez chover sobre o
    campo de Ars, importância 7, sem feat nem recompensa). 'feat: false' é a resposta de que não foi feito."""
    rule = c.universe.rules("social").get("victory_echo", {})
    return (e.get("feat") is None and not e.get("reward_of") and bool(e.get("public_summary")) and bool(e.get("witnesses"))
            and c.meta.get("player_character") in (e.get("actors") or [])
            and int(e.get("importance", 0) or 0) >= int(rule.get("unmarked_min_importance", 7)))


def system_witness(c: Campaign, participants) -> bool:
    """No SL o Sistema vê o feito sem plateia (rules/system.json#feat_payment.witness; DEV-20261208-SL-57, klein: a Dungeon
    Instantânea S limpa a sós, 1 feito em 291 eventos): o encontro com o Jogador ou com a sombra dele. Inerte fora do SL."""
    if not (c.universe.optional_rules("system").get("feat_payment") or {}).get("witness"):
        return False
    from .troops import serves

    pc = c.meta.get("player_character")
    ids = [p.get("id") if isinstance(p, dict) else p for p in participants or []]
    return any(i == pc or serves(c.character(i), pc) for i in ids if isinstance(i, str))


def skill_use_line(c: Campaign, e: dict) -> str:
    """O ledger do uso que o feito paga (rules/system.json#skills.by_use; DEV-20261208-SL-57: sete habilidades no Nv. 1 em 181
    turnos): as técnicas do Jogador na narração e nas rolagens do turno do feito e da luta ou raide antes dele."""
    from collections import Counter

    from .apply_base import turn_rel

    pc = c.meta.get("player_character")
    techs = [str(t["name"]) for t in (((c.character(pc or "") or {}).get("abilities") or {}).get("techniques") or [])
             if isinstance(t, dict) and t.get("name") and not str(t["name"]).startswith("(")]
    if not (c.universe.optional_rules("system").get("skills") or {}).get("by_use") or not techs             or not str(e.get("turn") or "").startswith("T"):
        return ""
    from .troops import serves

    used, n = Counter(), int(str(e["turn"])[1:])
    for i in range(n, max(0, n - 40), -1):
        rel = turn_rel(c, f"T{i:06d}")
        t = c.load(rel, {}) if c.exists(rel) else {}
        itype = str((t.get("intent") or {}).get("type") or "")
        if i != n and itype.startswith(("meta.", "system.")):
            continue  # o retcon e a janela no meio da luta não a encerram (DEV-20261208-SL-61, klein T000142–T000149)
        if i != n and not itype.startswith(("combat.", "explore.")):
            break
        text = R.fold(str(t.get("narrative") or "") + json.dumps(t.get("rolls") or [], ensure_ascii=False))
        seen = {x for x in techs if R.fold(x) in text}
        for r in t.get("rolls") or []:  # a prosa diz "a adaga", "a legião": o ataque rolado diz quem bateu
            a = r.get("actor") if r.get("attack") else None
            if a == pc:
                seen.add("os golpes do Jogador")
            elif isinstance(a, str) and serves(ch := c.character(a), pc):
                seen.add(str((ch.get("profile") or {}).get("name") or a))
        used.update(seen)
    if not used:
        return ""
    top = ", ".join(f"{k} em {v} turno(s)" for k, v in used.most_common(4))
    return (f" · o uso na luta (rules/system.json#skills.by_use): {top}; a mais usada sobe +1 nível (bencao_melhoria) "
            f"ou dá a habilidade nascida dela (bencao_nova)")


def system_feats_unanswered(c: Campaign) -> list[str]:
    """As lutas do Jogador que fecharam sem a resposta do feito (true ou false), para o retroativo (DEV-20261208-SL-57; o autor
    08/12: 'o Mestre teria que me dar um retroativo'). Só no SL; o turno desfeito por retcon e o ajuste de mesa ficam de fora."""
    if not (c.universe.optional_rules("system").get("feat_payment") or {}).get("witness"):
        return []
    from .apply_base import turn_rel

    pc, by_turn = c.meta.get("player_character"), {}
    for rel in c.listdir("events"):
        for e in c.load(rel).get("events", []):
            by_turn.setdefault(e.get("turn"), []).append(e)
    out = []
    for rel in sorted(c.listdir("turns")):
        t = c.load(rel, {})
        tid, evs = t.get("turn"), by_turn.get(t.get("turn"), [])
        if t.get("status") != "applied" or str((t.get("intent") or {}).get("type") or "").startswith("meta.") or not evs                 or all(str(e.get("summary") or "").startswith("[DESFEITO") for e in evs)                 or not any(pc in (e.get("actors") or []) + (e.get("witnesses") or []) for e in evs):
            continue
        closes = any(o.get("file") == "world/encounter.json" and ((o.get("path") == "active" and o.get("value") is False)
                     or (isinstance(o.get("value"), dict) and o["value"].get("active") is False)) for o in t.get("state_changes") or [])
        n = int(str(tid)[1:])
        near = [e for i in range(n, n + 4) for e in by_turn.get(f"T{i:06d}", [])]  # a resposta pode vir no turno seguinte
        if closes and not any(isinstance(e.get("feat"), bool) for e in near):
            out.append(f"{tid} ({', '.join(e['id'] for e in evs if e.get('id'))[:60]})")
    return out


def feat_rank(c: Campaign, e: dict) -> str | None:
    """Rank do feito: o declarado, ou (feito antigo) o da importância (rules/rewards.json#rank_by_importance)."""
    return e.get("feat_rank") or c.universe.rules("rewards").get("rank_by_importance", {}).get(str(e.get("importance")))


def _rank_pos(c: Campaign, rank) -> int:
    ranks = c.universe.guild_ranks
    return ranks.index(rank) if rank in ranks else -1


def rewards_paid(c: Campaign) -> dict[str, list]:
    """Feito → ranks das recompensas já entregues por ele."""
    paid: dict[str, list] = {}
    for rel in c.listdir("events"):
        for e in c.load(rel).get("events", []):
            if isinstance(e.get("reward"), dict):
                for fid in _ids(e.get("reward_of")):
                    paid.setdefault(fid, []).append(e["reward"].get("rank"))
    return paid


def play_turns(c: Campaign) -> list[dict]:
    """Turnos aplicados, em ordem: número, se é de cena (o meta e a criação não contam; recado nº 22: três turnos meta depois
    do duelo venciam o prazo), o dia do fim e os rumores que nasceram nele."""
    out = []
    for t in (c.load(rel) for rel in c.listdir("turns")):
        if t.get("status") != "applied" or not str(t.get("turn") or "")[1:].isdigit():
            continue
        out.append({"n": int(t["turn"][1:]), "play": not str((t.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.")),
                    "day": int((t.get("clock_after") or {}).get("absolute_day", 0) or 0),
                    "rumors": list((t.get("assigned") or {}).get("rumors") or [])})
    return sorted(out, key=lambda t: t["n"])


def rewards_due(c: Campaign, early: bool = False) -> list[dict]:
    """Feitos do PC sem recompensa do catálogo no rank do feito depois do prazo; eco não quita (rules/rewards.json). Cada
    dívida diz se já venceu o prazo duro (overdue: o apply recusa o turno de cena) e o adiamento que tiver. ``early``: também
    o feito ainda no prazo (o fim da sessão é onde o Mestre propõe; achado dante_silbern T000231–T000234)."""
    rule = c.universe.rules("rewards")
    hard = rule.get("overdue") or {}
    events = [e for rel in c.listdir("events") for e in c.load(rel).get("events", [])]
    paid = rewards_paid(c)
    today, out = c.today(), []
    ws = c.load("agent_state/world.json", {})
    promised = [s for s in ws.get("scheduled", []) if s.get("status") in ("pending", "due")]
    deferred = ws.get("reward_deferred") or {}
    played: list[int] | None = None
    for e in events:
        if not _is_feat(c, e):
            continue
        if played is None:
            played = [t["n"] for t in play_turns(c) if t["play"]]
        cap = int(e.get("day", today)) + int(rule.get("defer_max_days", 30))
        if any(e.get("id") in _ids(s.get("reward_of")) and int(s.get("day", 10**9)) <= cap for s in promised):
            continue  # entrega marcada numa data (cerimônia, pacote): o alarme volta quando a data chega sem a recompensa
        need = feat_rank(c, e)
        age = today - int(e.get("day", today))
        born = int(str(e.get("turn") or "T0")[1:] or 0)
        turns = sum(1 for n in played if n > born) if e.get("turn") else 0
        late = age >= int(rule.get("days", 7)) or turns >= int(rule.get("turns", 10))  # o que vencer primeiro: dia corrido ou cena
        if (late or early) and not any(_rank_pos(c, r) >= _rank_pos(c, need) for r in paid.get(e.get("id"), [])):
            d = {"event": e["id"], "summary": e.get("summary"), "rank": need, "days": age, "turns": turns, "arc": e.get("arc_milestone"),
                 "hard_turns": int(hard.get("turns", 10**9)), "hard_days": int(hard.get("days", 10**9))}
            dfr = deferred.get(e["id"])
            if isinstance(dfr, dict):  # adiada uma vez: a janela conta do turno do adiamento (rules/rewards.json#overdue.defer_turns)
                since = int(str(dfr.get("turn") or "T0")[1:] or 0)
                d["deferred"] = dict(dfr, turns=sum(1 for n in played if n > since), days=today - int(dfr.get("day", today)))
            out.append(d)
    return out


def reward_overdue(c: Campaign, d: dict, extra: int = 0) -> bool:
    """A dívida passou do prazo duro (``extra``: o turno de cena que está sendo aplicado) e não está na janela do adiamento
    (defer_turns turnos de cena e o prazo em dias, contados do turno em que foi adiada)."""
    rule = c.universe.rules("rewards")
    if d["turns"] + extra < d["hard_turns"] and d["days"] < d["hard_days"]:
        return False
    dfr = d.get("deferred")
    return not (dfr and dfr["turns"] + extra < int((rule.get("overdue") or {}).get("defer_turns", 10)) and dfr["days"] < int(rule.get("days", 7)))


def reward_due_label(c: Campaign, d: dict) -> str:
    """'(A, 23 turnos)' com o estado da trava: vencida (o apply recusa), adiada ou quanto falta."""
    if reward_overdue(c, d, 1):
        tail = "⛔ vencida: o apply recusa o turno de cena até entregar, marcar a data ou adiar uma vez, rules/rewards.json#overdue"
        if d.get("deferred"):
            tail = f"⛔ vencida e já adiada no {d['deferred'].get('turn')}: entregue ou marque a data"
    elif d.get("deferred"):
        why = str(d["deferred"].get("reason") or "")
        tail = f"adiada no {d['deferred'].get('turn')}: {why[:60] + '…' if len(why) > 60 else why}"
    else:
        tail = f"o apply recusa em {max(1, d['hard_turns'] - d['turns'])} turno(s) de cena ou {d['hard_days']} dias depois do feito, rules/rewards.json#overdue"
    return f"{d['event']} ({d['rank']}, {d['turns']} turnos; {tail})" + (
        " → marco de arco: a oferta de poder do patrono é a via (rules/progression.json#arc_milestone, rpg-patron)"
        if d.get("arc") and patron_free(c) else "")


def patron_free(c: Campaign) -> bool:
    """Patrono de graça livre (rules/origins.json#patron.unasked_offer.counterparts): oferece sem pedido."""
    patron = (c.meta.get("config") or {}).get("patron")
    offer = c.universe.rules("origins").get("patron", {}).get("unasked_offer", {})
    return isinstance(patron, dict) and patron.get("counterpart") in (offer.get("counterparts") or [])


def arc_milestone_issue(c: Campaign, e: dict) -> str | None:
    """O marco de arco é feito do PC ou da casa dele, de peso, de um kind do catálogo; nunca degrau de poder
    (rules/progression.json#arc_milestone; recado nº 31 do Designer, decisão do autor de 2026-11-07)."""
    rule = c.universe.rules("progression").get("arc_milestone") or {}
    kind, problems = e.get("arc_milestone"), []
    if kind not in (rule.get("kinds") or {}):
        problems.append(f"kind '{kind}' fora de {sorted(rule.get('kinds') or {})}")
    if e.get("feat") is not True:
        problems.append("falta feat: true (o eco e a recompensa correm pelo feito)")
    if int(e.get("importance", 0) or 0) < int(rule.get("min_importance", 8)):
        problems.append(f"importância {e.get('importance')} < {rule.get('min_importance', 8)}")
    pc, actors = c.meta.get("player_character"), set(e.get("actors") or [])
    if not (pc in actors or (pc in (e.get("witnesses") or []) and actors & house_of_pc(c))):
        problems.append("nem o PC nem a casa dele (com o PC presente) em actors")
    return "; ".join(problems) or None


def fame_due(c: Campaign) -> list[dict]:
    """Rumor sobre o PC entregue numa região sem mudança de fama ali, desse nome, desde que chegou, nem quitação (SM §28;
    rules/social.json#fame.due). Achado dante T000176–T000179: o R0006 chegou a Ars e o renome só entrou três turnos depois,
    à mão; o aviso antigo só olhava se a região tinha alguma linha. ``turns``: turnos de cena depois do da chegada."""
    from .apply_domain import rumor_payments

    pc = c.meta.get("player_character")
    data = c.load("world/fame.json", {"regions": {}})
    pays = rumor_payments(c)
    turns = play_turns(c)
    born = {rid: t["n"] for t in turns for rid in t["rumors"]}
    out = []
    for r in c.load("world/rumors.json", {"rumors": []}).get("rumors", []):
        if pc not in (r.get("about") or []) or r.get("retracted"):
            continue
        name = r.get("as")
        arrived = {x.get("to"): int(x.get("day", 0)) for x in r.get("reach") or []}
        arrived.setdefault(r.get("origin"), int(r.get("started_day", 0) or 0))
        settled = int((r.get("fame_settled") or {}).get("day", -1))
        delivered = list(r.get("delivered") or [])
        seen = set()
        for loc in delivered:
            if any(o != loc and o in c.location_chain(loc) for o in delivered):
                continue  # a guilda dentro de Ars: conta a região mais larga que o rumor alcançou
            day = arrived.get(loc, 0)
            regions = [R for n, R, _ in fame_records(data) if n == name and (R in c.location_chain(loc) or loc in c.location_chain(R))]
            here = [(n, d) for n, R, d in pays.get(r["id"], []) if d >= day and (R in c.location_chain(loc) or loc in c.location_chain(R))]
            if settled >= day or any(n == name for n, _ in here):  # só a operação que cita o rumor o paga, na conta dele
                continue
            elsewhere = sorted({n or "<nome verdadeiro>" for n, _ in here})
            key = tuple(regions) or (loc,)
            if key in seen:
                continue
            seen.add(key)
            start = next((t["n"] for t in turns if t["n"] >= born.get(r["id"], 0) and t["day"] >= day), born.get(r["id"], 0))
            out.append({"rumor": r["id"], "name": name, "loc": loc, "regions": regions, "day": day, "elsewhere": elsewhere,
                        "turns": sum(1 for t in turns if t["n"] > start and t["play"])})
    from .opt_in import PUBLIC, reach_anchor, story_owed, story_standing

    # o post com faixa (o viral, a notícia, a entrevista) paga a fama como o rumor, na região que a faixa cobre (leva 249)
    for item in c.load(f"knowledge/{PUBLIC}.json", {"items": []}).get("items", []):
        reach = item.get("reach") or {}
        loc = reach_anchor(c, reach)
        if item.get("retracted") or not loc or (pc not in [*(item.get("about") or []), reach.get("poster")] and not item.get("as")):
            continue
        name, day = item.get("as"), int((item.get("learned") or {}).get("day", 0) or 0)
        owed = story_owed(c, item)
        start = int(str((item.get("learned") or {}).get("turn") or "T0")[1:] or 0)
        late = sum(1 for t in turns if t["n"] > start and t["play"])
        paid = {R for n, R, _ in pays.get(item.get("id"), []) if n == name}
        out += [{"rumor": item.get("id"), "name": None, "loc": x, "day": day, "elsewhere": [], "regions": [x], "story": True, "turns": late,
                 "gain": f"a notícia chegou, a história decide: {story_standing(c, x)}; público:<poucos|dezenas|centenas|regiao|nenhum> "
                         f"<porquê> no reason, nenhum = o valor de hoje"} for x in owed if x not in paid]
        near = lambda R: R in c.location_chain(loc) or (loc in c.location_chain(R) and R not in owed)  # noqa: E731
        if any(n == name and d >= day and near(R) for n, R, d in pays.get(item.get("id"), [])):
            continue
        gain = c.universe.rules("social")["fame"].get("gain") or {}
        aud = (gain.get("by_band") or {}).get(reach.get("band"))
        lo, hi = ((gain.get("by_audience") or {}).get(aud) or {}).get("renome") or (None, None)
        out.append({"rumor": item.get("id"), "name": name, "loc": loc, "day": day, "elsewhere": [],
                    "gain": f"faixa {reach.get('band')} = {aud}, +{lo}–{hi}" if aud else None,
                    "regions": [R for n, R, _ in fame_records(data) if n == name and near(R)], "apart": owed, "turns": late})
    return out


def fame_due_label(d: dict) -> str:
    line = (f"names.{d['name']}.regions" if d["name"] else "regions") + (f".{d['regions'][0]}" if d["regions"] else "")
    who = f" (como {d['name']})" if d["name"] else ""
    other = (f" (pago só em {', '.join(d['elsewhere'])}: troque a conta do rumor, set rumors '{{\"rumor\": \"{d['rumor']}\", "
             f"\"as\": \"<nome>\", \"as_why\": \"<motivo>\"}}' --append)") if d.get("elsewhere") else ""
    gain = f" ({d['gain']}, o id no reason)" if d.get("gain") else ""
    return f"{d['rumor']}{who} → {d['loc']}, {d['turns']} turno(s): world/fame.json#{line}{gain}{other}"


def reward_catalog(rule: dict) -> dict:
    """O catálogo do universo mais a categoria de atributo da base (rules/rewards.json#attribute.category; P-08)."""
    own = (rule.get("attribute") or {}).get("category") or {}
    return {**({own["id"]: own} if own.get("id") else {}), **(rule.get("categories") or {})}


def _rewards(c: Campaign, rep: Report) -> None:
    rule = c.universe.rules("rewards")
    cats = reward_catalog(rule)
    step = int(rule.get("weight", {}).get("step", 0))
    by_id = {e.get("id"): e for rel in c.listdir("events") for e in c.load(rel).get("events", [])}
    patron = (c.meta.get("config") or {}).get("patron")
    for rel in c.listdir("events"):
        for e in c.load(rel).get("events", []):
            if not (e.get("reward") or e.get("reward_of")):
                continue
            r, eid = e.get("reward"), e.get("id")
            if not isinstance(r, dict) or not e.get("reward_of"):
                rep.error("REWARD_SCHEMA", f"{eid}: recompensa = evento com 'reward_of' e 'reward' {{category, rank, item, uso_hoje}} "
                                           f"(rules/rewards.json#record)", rel)
                continue
            cat = cats.get(r.get("category"))
            if cat is None:
                rep.error("REWARD_CATEGORY", f"{eid}: '{r.get('category')}' não está no catálogo {sorted(cats)}; eco, acompanhamento, "
                                             f"dinheiro e fama não são recompensa (rules/rewards.json)", rel)
                continue
            if _rank_pos(c, r.get("rank")) < 0:
                rep.error("REWARD_RANK", f"{eid}: rank '{r.get('rank')}' fora de {c.universe.guild_ranks}", rel)
                continue
            if not str(r.get("item") or "").strip() or not str(r.get("uso_hoje") or "").strip():
                rep.error("REWARD_USE", f"{eid}: recompensa precisa de 'item' e de 'uso_hoje' (o que o PC faz com ela na próxima cena: "
                                        f"teste 2 de rules/rewards.json)", rel)
            if cat.get("requires_patron") and not isinstance(patron, dict) and (c.meta.get("config") or {}).get("divine_soul") is not True:
                rep.error("REWARD_BLESSING", f"{eid}: {cat['name']} vem do patrono, e o PC não tem patrono (config.patron)", rel)
            if cat.get("min_rank") and _rank_pos(c, r["rank"]) < _rank_pos(c, cat["min_rank"]):
                rep.error("REWARD_BLESSING", f"{eid}: {cat['name']} é recompensa de rank {cat['min_rank']} ou maior, não {r['rank']}", rel)
            for fid in _ids(e["reward_of"]):
                feat = by_id.get(fid)
                if feat is None:
                    rep.error("REF", f"{eid}: reward_of aponta para evento inexistente {fid}", rel)
                elif _rank_pos(c, r["rank"]) < _rank_pos(c, feat_rank(c, feat)) + step:
                    rep.error("REWARD_UNDER", f"{eid}: recompensa {r['rank']} abaixo do feito {fid} ({feat_rank(c, feat)}): o peso é o "
                                              f"rank do feito (rules/rewards.json#weight)", rel)
    for d in rewards_due(c):
        rep.warn("REWARD_DUE", f"{d['event']} (feito {d['rank']}, há {d['days']} dias e {d['turns']} turnos) sem recompensa do catálogo no rank: o mundo paga "
                               f"com algo que muda a ficha, não com eco; {reward_due_label(c, d).split('; ', 1)[1][:-1]}"
                               f"{skill_use_line(c, by_id.get(d['event']) or {})}", "events")
    if open_fights := system_feats_unanswered(c):
        rep.warn("FEAT_UNMARKED", f"luta do Jogador fechada sem a resposta do feito (o Sistema é a testemunha, "
                                  f"rules/system.json#feat_payment.witness): {'; '.join(open_fights)}; num meta.retcon, event_amend "
                                  f"feat true + feat_rank (e a recompensa) ou feat false no evento da luta", "events")
    for rel in c.listdir("events"):
        for e in c.load(rel).get("events", []):
            if feat_undecided(c, e):
                rep.warn("FEAT_UNMARKED", f"{e.get('id')}: evento público do PC de importância {e.get('importance')} sem 'feat': se foi "
                                          f"feito, event_amend feat true + feat_rank num meta.retcon (liga eco, recompensa e fama); se "
                                          f"não foi, event_amend feat false (rules/social.json#victory_echo.unmarked)", rel)
    for fid, dfr in (c.load("agent_state/world.json", {}).get("reward_deferred") or {}).items():
        if fid not in by_id or not isinstance(dfr, dict) or not dfr.get("turn") or not str(dfr.get("reason") or "").strip():
            rep.error("SCHEMA", f"agent_state/world.json#reward_deferred.{fid}: adiamento = {{turn, day, reason}} de um feito que existe "
                                f"(rules/rewards.json#overdue)", "agent_state/world.json")


def _check_reward_attribute(c: Campaign, att: dict, r: dict, raised: list[dict], where: str, rep: Report) -> None:
    """Atributo por recompensa (rules/rewards.json#attribute): categoria comum, no tamanho do rank e com o porquê declarado
    (decisão do autor, 2026-11-29, Demiurgus P-08: saíram a trava 'raro' e o espaçamento entre recompensas)."""
    stats = (c.character(c.meta.get("player_character") or "") or {}).get("stats") or {}

    def now(path: str) -> int:  # stats.attributes.CAR ou stats.points.extra (com nível)
        head, _, leaf = path.rpartition(".")
        return int((stats.get(head.split(".")[-1]) or {}).get(leaf) or 0)
    points = sum(int(op.get("value") or 0) if op.get("op") == "inc" else int(op.get("value") or 0) - now(op["path"]) for op in raised)
    cap = int((att.get("max_points") or {}).get(r.get("rank"), (att.get("max_points") or {}).get("default", 1)))
    problems = []
    if r.get("category") not in (att.get("categories") or []):
        problems.append(f"'{r.get('category')}' não dá atributo ({', '.join(att.get('categories') or [])})")
    if not str(r.get("attribute") or "").strip():
        problems.append("declare em reward.attribute qual atributo e o que o gera (coerência)")
    if points > cap:
        problems.append(f"+{points} passa do teto +{cap} de uma recompensa {r.get('rank')}")
    if problems:
        rep.error("REWARD_ATTRIBUTE", f"{where}: atributo por recompensa (rules/rewards.json#attribute): " + "; ".join(problems))


def check_rewards(c: Campaign, turn: dict, rep: Report) -> None:
    """No turno: feito novo declara feat_rank; a recompensa entra na ficha no turno da entrega (teste 2 de rules/rewards.json)."""
    from fnmatch import fnmatch

    rule = c.universe.rules("rewards")
    pc = c.meta.get("player_character") or ""
    files = {op.get("file") for op in turn.get("state_changes") or []}
    # com nível (o Jogador do SL) o ponto de recompensa entra em points.extra e o do nível sai de points.unspent: só o extra é
    # da recompensa (rules/progression.json#levels; DEV-20261208-SL-53, klein T000172: os 10 pontos do nível liam como recompensa)
    leveled = "level" in ((c.character(pc) or {}).get("stats") or {})
    key = "stats.points.extra" if leveled else "stats.attributes"
    raised = [op for op in turn.get("state_changes") or []
              if op.get("file") == f"entities/characters/{pc}.json" and str(op.get("path") or "").startswith(key)]
    itype = str((turn.get("intent") or {}).get("type") or "")
    later = json.dumps([o.get("value") for o in turn.get("state_changes") or [] if o.get("file") == "agent_state/world.json"
                        and str(o.get("path") or "").startswith("scheduled")], ensure_ascii=False)
    for i, e in enumerate(turn.get("events") or []):
        if e.get("feat") and _rank_pos(c, e.get("feat_rank")) < 0:
            rep.error("FEAT_RANK", f"events[{i}]: feito do PC declara 'feat_rank' ({'/'.join(c.universe.guild_ranks)}): {rule.get('feat_rank')}")
        paid = any(f"@{i}" in _ids(x.get("reward_of")) for x in turn.get("events") or []) or f'"@{i}"' in later
        if e.get("feat") is True and not paid and not itype.startswith(("meta.", "creation.", "world.", "combat.")):
            rep.error("FEAT_REWARD_MISSING", f"events[{i}]: feito {e.get('feat_rank') or ''} sem recompensa no turno: entregue (event … "
                                             f"--extra '{{\"reward_of\": \"@{i}\", \"reward\": {{…}}}}' com a ficha mudada) ou marque a "
                                             f"data (scheduled com \"reward_of\": \"@{i}\") (policies/gm_conduct.md §9; recado nº 39 E)"
                                             f"{skill_use_line(c, {**e, 'turn': turn.get('turn')})}")
        r = e.get("reward")
        if not isinstance(r, dict):
            continue
        if raised:
            _check_reward_attribute(c, rule.get("attribute") or {}, r, raised, f"events[{i}]", rep)
        sheet = (reward_catalog(rule).get(r.get("category")) or {}).get("sheet") or ["entities/characters/{pc}.json"]
        if not any(fnmatch(f or "", p.replace("{pc}", pc)) for f in files for p in sheet):
            rep.error("REWARD_SHEET_UNCHANGED", f"events[{i}]: a recompensa '{r.get('item')}' não muda a ficha neste turno ({', '.join(sheet)}): "
                                                f"grave a técnica, o item, o tutor ou a bênção em state_changes (teste 2 de rules/rewards.json)")


def _arc_milestones(c: Campaign, rep: Report) -> None:
    for rel in c.listdir("events"):
        for e in c.load(rel).get("events", []):
            if "arc_milestone" in e and (issue := arc_milestone_issue(c, e)):
                rep.error("ARC_MILESTONE", f"{e.get('id') or 'evento novo'}: marco de arco recusado — {issue} "
                                           f"(rules/progression.json#arc_milestone)", rel)


def check_reward_overdue(c: Campaign, turn: dict, rep: Report) -> None:
    """Dívida vencida no prazo duro recusa o turno de cena até entregar (evento reward_of com a ficha), marcar a data
    (scheduled reward_of) ou adiar UMA vez com motivo (turno: reward_deferred), igual ao blessing_deferred. Medido em
    2026-11-07: das 11 recompensas das mesas, 8 saíram depois do prazo de 10 turnos (mediana ~33), e as duas mesas deviam uma
    havia 22–23 turnos só com o aviso. Chamado depois dos eventos e do agendado do turno: o que ele entrega ou marca já quita."""
    rule = c.universe.rules("rewards")
    hard = rule.get("overdue") or {}
    itype = str((turn.get("intent") or {}).get("type") or "")
    if not hard or itype.startswith(("meta.", "creation.", "world.")):
        return
    due = rewards_due(c)
    reason = str(turn.get("reward_deferred") or "").strip()
    if "reward_deferred" in turn and not reason:
        rep.error("REWARD_DEFER", "reward_deferred sem motivo: adiar é dizer por que a entrega não cabe agora (rules/rewards.json#overdue)")
        return
    if reason:  # só a dívida que trava agora gasta a válvula (simulação da leva 97: o E000338, ainda no prazo, perdia a dele)
        late = [d for d in due if reward_overdue(c, d, 1) or d.get("deferred")]
        if not late:
            rep.error("REWARD_DEFER", "reward_deferred sem recompensa vencida: o adiamento é da dívida que o apply recusaria "
                                      "(rules/rewards.json#overdue)")
            return
        ws = c.load_copy("agent_state/world.json", {})
        book = ws.setdefault("reward_deferred", {})
        fresh = [d for d in late if d["event"] not in book]
        if not fresh:
            rep.error("REWARD_DEFER", f"{', '.join(d['event'] for d in late)} já adiada(s) uma vez: entregue ou marque a data "
                                      f"(rules/rewards.json#overdue)")
            return
        for d in fresh:
            book[d["event"]] = {"turn": turn["turn"], "day": c.today(), "reason": reason}
        c.stage("agent_state/world.json", ws)
        return
    if itype.startswith(tuple(hard.get("exempt") or [])):
        return
    late = [d for d in due if reward_overdue(c, d, 1)]
    if late:
        rep.error("REWARD_OVERDUE", f"recompensa vencida: {' · '.join(reward_due_label(c, d).split(';')[0] + ')' for d in late)} — "
                                    f"{hard.get('how', '')} (rules/rewards.json#overdue)")


# ---------------------------------------------------------------- preços praticados (SM §24)
def price_bounds(u, item: str) -> tuple[float, float] | None:
    """Faixa da tabela alargada pelos modificadores regionais da categoria (variação legítima por região)."""
    from . import rules as R

    econ = u.rules("economy")
    try:
        entry = R.price_entry(u, item) or {}
    except EngineError:
        entry = {}
    if not isinstance(entry.get("range"), list):
        return None
    lo, hi = entry["range"]
    hi = hi if hi is not None else float("inf")
    cat = entry.get("category", item)
    mults = [1.0] + [float(t[cat]) for t in econ.get("regional_modifiers", {}).values() if isinstance(t, dict) and cat in t]
    return float(lo) * min(mults), float(hi) * max(mults)


def _prices(c: Campaign, rep: Report) -> None:
    """O GM registra preços praticados e os mantém coerentes; mudança só por causa legítima (SM §24)."""
    u = c.universe
    kinds = u.rules("economy").get("price_rules", {}).get("variation_kinds", {}).get("kinds", [])
    where = "world/prices.json"
    last: dict[tuple[str, str], int] = {}
    for i, p in enumerate(c.load(where, {"practiced": []}).get("practiced", [])):
        tag = f"practiced[{i}]"
        if not isinstance(p, dict) or any(not p.get(k) for k in ("item", "region", "basis")) or not isinstance(p.get("price_copper"), int) \
                or p["price_copper"] < 0:
            rep.error("SCHEMA", f"{tag}: preço praticado exige item, region, price_copper (inteiro ≥ 0) e basis", where)
            continue
        if c.location(p["region"]) is None:
            rep.error("REF", f"{tag}: local inexistente: {p['region']}", where)
        if p.get("subject") and c.character(p["subject"]) is None:
            rep.error("REF", f"{tag}: subject inexistente (a pessoa vendida): {p['subject']}", where)
        if p.get("subject") and not (p.get("buyer") and (c.character(p["buyer"]) or c.faction(p["buyer"]))):
            rep.error("REF", f"{tag}: venda de pessoa exige buyer existente (personagem ou facção): {p.get('buyer')}", where)
        var = p.get("variation")
        justified = isinstance(var, dict) and var.get("kind") in kinds and bool(var.get("note"))
        if var is not None and not justified:
            rep.error("SCHEMA", f"{tag}: variation exige kind ∈ {kinds} e note", where)
        bounds = price_bounds(u, p["item"])
        if bounds and not bounds[0] <= p["price_copper"] <= bounds[1] and not justified:
            rep.error("PRICE_RANGE", f"{tag}: {p['item']} a {p['price_copper']} {c.universe.money_label} fora da faixa {bounds[0]:g}–{bounds[1]:g} "
                                     f"(rules/economy.json; SM §24 — justificar em 'variation')", where)
        key = (p["item"], p["region"])
        if key in last and last[key] != p["price_copper"] and not justified:
            rep.error("PRICE_DRIFT", f"{tag}: {p['item']} em {p['region']} mudou de {last[key]} para {p['price_copper']} {c.universe.money_label} "
                                     f"sem causa (SM §24: preço registrado se mantém; região, evento ou raridade vão em 'variation')", where)
        last[key] = p["price_copper"]


def market(c: Campaign, region: str) -> tuple[list[str], list[dict]]:
    """Mercado de um local: modificadores regionais que casam com a cadeia de locais (id sem 'loc_' ou kind)
    e condições ativas do mundo cujo escopo está na cadeia (SM §24: região e evento, nunca o PC)."""
    mods = c.universe.rules("economy").get("regional_modifiers", {})
    chain = c.location_chain(region)
    kinds = []
    for lid in chain:
        for key in (lid[4:] if lid.startswith("loc_") else lid, (c.location(lid) or {}).get("kind")):
            if key in mods and key not in kinds and key != "source":
                kinds.append(key)
    today = c.today()
    conds = [x for x in c.load("world/state.json", {"conditions": []}).get("conditions", [])
             if isinstance(x, dict) and x.get("price_modifiers") and not x.get("expired")
             and (x.get("scope") in chain or x.get("scope") in ("mundo", None))
             and int(x.get("since_day", today)) <= today <= int(x.get("until_day", today))]
    return kinds, conds


def practiced_prices(c: Campaign, item: str, region: str | None = None) -> list[dict]:
    return [p for p in c.load("world/prices.json", {"practiced": []}).get("practiced", [])
            if isinstance(p, dict) and p.get("item") == item and (region is None or p.get("region") == region)]


# ---------------------------------------------------------------- piso de população (SM §24-A)
def _population(c: Campaign, rep: Report) -> None:
    floors = c.universe.rules("domain")["population_floor"]
    for rel in c.listdir("world/locations"):
        loc = c.load(rel)
        pop, size = loc.get("population"), loc.get("size")
        if pop is None or loc.get("kind") in ((c.universe.optional_rules("world").get("clocked_places") or {}).get("kinds") or []):
            continue  # a população do lugar com relógio conta monstro, não gente (rules/portals.json#place.fields)
        band = floors.get(size)
        if not isinstance(band, list):
            rep.error("SCHEMA", f"população declarada exige 'size' ∈ rules/domain.json#population_floor (SM §24-A)", rel)
            continue
        if int(pop) < int(band[0]):
            rep.error("POPULATION_FLOOR", f"{size} com {pop} habitantes < piso {band[0]} (SM §24-A: na dúvida, para cima)", rel)


# ---------------------------------------------------------------- rotação de elenco e patrono (SM §38, XI-3)
def _cast_rotation(c: Campaign, rep: Report, chars: dict) -> None:
    meta = c.meta
    now = int(meta["counters"].get("turn", 1)) - 1
    cfg = meta.get("config") or {}
    patron = cfg.get("patron") if isinstance(cfg.get("patron"), dict) else None
    limits = c.universe.rules("origins").get("patron", {}).get("silence_warning_turns", {})
    for rel in c.listdir("agent_state"):
        stem = PurePosixPath(rel).stem
        if stem == "world":
            continue
        last = c.load(rel).get("last_appearance_turn")
        if patron and stem == patron.get("id"):
            if patron.get("gift"):  # a dádiva viva fala pelo 🧠 (SAGE_SILENT), sem dial de presença nem bênção (achado don_asura, 13/11)
                continue
            limit = limits.get(patron.get("presence"))
            gap = c.play_gap(last, now)
            if limit and gap > int(limit):
                rep.warn("PATRON_SILENT", f"patrono '{patron.get('presence')}' sem aparecer há {gap} turnos: o dial de presença é vinculante (SM XI-3, M4)", rel)
            offer = c.universe.rules("origins").get("patron", {}).get("unasked_offer", {})
            if limit and patron.get("counterpart") in (offer.get("counterparts") or []):
                gap = c.play_gap(c.load(rel).get("last_blessing_turn"), now)
                if gap > int(limit):  # achado klein_caelwyn T000129: o patrono 'presente' e de graça só comentava
                    rep.warn("PATRON_STINGY", f"patrono '{patron.get('counterpart')}' sem oferecer bênção há {gap} turnos: a próxima cena "
                                              "em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa "
                                              f"(no montador: event … --actors {stem} --extra '{{\"blessing\": {{\"size\": \"pequena\", "
                                              f"\"what\": \"…\"}}}}'; adiar uma vez: set blessing_deferred \"<motivo>\"; "
                                              f"como: {offer.get('how', '')}; "
                                              "rules/origins.json#patron.unasked_offer)", rel)
