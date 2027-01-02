"""Testes com procedência: o número vem da ficha e da tabela, não do agente.

"Você não rola, você invoca" (narutorpg): atributo e rank são lidos do
arquivo do personagem; a CD sai de uma tabela nomeada; a saída tem a linha
🎲 (resultado) e a linha ⚙️ (de onde veio cada número). Override manual
aparece marcado, nunca escondido.
"""

from __future__ import annotations

import hashlib
import random
import re
from typing import Callable

from . import dice as dice_mod
from . import rules as R
from .campaign import Campaign
from .errors import EngineError


DEGREE_PT = {"critical_success": "SUCESSO CRÍTICO", "success": "SUCESSO", "failure": "FALHA",
             "critical_failure": "FALHA CRÍTICA", "auto_success": "SUCESSO AUTOMÁTICO (escala)"}


def actor_rank(ch: dict, rank_of: str | None, u=None) -> str | None:
    if not rank_of or rank_of == "none":
        return None
    ab = ch.get("abilities") or {}
    rank_of = R.art_key(u, rank_of)
    if rank_of in ("espada", "sword"):  # a arte do corpo sobe com o atributo onde o universo liga (ranks.json#rank_by_attribute)
        own = (ab.get("sword") or {}).get("rank")
        return R.real_rank(u, ch, own) if u is not None and own else own  # sem classe não apara; a escala vê o atributo no target_rank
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
    ranks = [r for r in [*(ab.get("disciplines") or {}).values(), actor_rank(target, "espada", u), R.attribute_rank(u, target)] if r]
    return max(ranks, key=u.rank_index) if ranks else None


def floor_rank(c: Campaign, target: dict | None, trank: str | None) -> str | None:
    """Pessoa com ficha e sem rank de arte é o piso da escala, nunca 'mesmo rank' (achado don_asura DON-20261119-02: a Consorte
    sem arte contra a espada deus saiu 'combate pleno'). Grupo sem ficha e monstro sem rank seguem sem rank."""
    if trank or not target or target.get("monster") is not None or target.get("kind") not in ("npc", "pc"):
        return trank
    return c.universe.ranks[0]


def _guard_social_check(c: Campaign, turn: str | None, skill: str | None, attr: str, vs: str | None, rolls: bool,
                        declares: bool = False, declared: str | None = None) -> None:
    """Teste social do PC (CD social): quem pede o dado é o jogador, pela etiqueta que escolheu no menu, ou alguém que
    resiste (--vs). Sem um nem outro não há teste: a régua decide (gm/dice.md, "Quando NÃO rolar"). Com
    etiqueta escolhida, a perícia é a da etiqueta (achado klein_caelwyn T000093: Intimidação contra um pedido respeitoso).
    ``rolls``: o feito casual não rola e passa, com o 📐 do tamanho (o CAR 24 contra um
    criado saía como erro, e o GM narrava abaixo de 'com sobra')."""
    from .apply import turn_rel

    said = R.fold((c.load(turn_rel(c, turn), {}) if turn else {}).get("player_input") or "")
    tags = re.findall(r"\[([^\]]+)\]", said)
    table = {k: v for k, v in (c.universe.rules("checks").get("skills") or {}).items() if isinstance(v, dict)}
    chosen = [sid for sid, e in table.items() if any(R.fold(e.get("name", sid)) in t for t in tags)]
    if chosen and skill not in chosen:
        raise EngineError("SKILL_NOT_CHOSEN", f"o jogador escolheu {', '.join(table[s]['name'] for s in chosen)}: role essa perícia "
                                              f"(--skill {chosen[0]}), não outra; a perícia segue a intenção de quem age")
    if declares and skill not in chosen:  # dante T000142: Intuição do PC sem o jogador desconfiar (Demiurgus T-022)
        quote = R.fold(declared or "").strip()
        if len(quote) < 8 or (turn and quote not in said):
            raise EngineError("INSIGHT_UNDECLARED", f"{table[skill]['name']} do PC é outra ação, que o jogador declara: a etiqueta "
                                                    f"escolhida ou --declarou \"<trecho da fala em que ele lê a pessoa>\"" +
                                                    (" (o trecho não está na fala do turno)" if declared else "") +
                                                    ". Se alguém mente para ele, quem mente rola: --actor <quem mente> --skill "
                                                    "enganacao --dc vs:<pc> (rules/checks.json#forms.social_vs_sheet)")
    if rolls and not chosen and not vs and not any(f"· {R.fold(attr)}" in t for t in tags):
        raise EngineError("CHECK_UNASKED", "teste social do PC que o jogador não escolheu e que ninguém resiste: sem oposição não há "
                                           "teste, a régua decide o impacto (narre a faixa dele, nunca abaixo). Se alguém resiste, declare --vs <quem>; "
                                           "se há risco real, ofereça a etiqueta no menu e deixe o jogador escolher "
                                           "(gm/dice.md, 'Quando NÃO rolar')")


SCALE_PT = {"auto_success": "2+ ranks acima: narrativo, sem combate estruturado nem dado",
            "advantage": "1 rank acima: combate estruturado, com vantagem",
            "normal": "mesmo rank: combate pleno",
            "disadvantage": "abaixo: desvantagem; vencer exige plano, terreno, sacrifício ou milagre",
            "auto_failure": "3+ ranks abaixo: o golpe não chega, narrado e sem dado; vencer pela abertura (--abertura, o alvo que não "
                            "sabe do truque: rules/checks.json#opening), terreno, sacrifício ou milagre; o PC rola (#scale_vs_pc)"}
BOSS_ROUNDS = ("2+ ranks acima, chefe ou nomeado: narrativo EM RODADAS, um turno por rodada com menu, sem dado; o alvo não fere "
               "quem está 2+ acima e age a cada rodada com tática própria: na primeira, ela o tira do golpe (nunca aguentá-lo); da "
               "segunda em diante o menu traz o golpe que fecha (rules/ranks.json#scale_resolution.boss_rounds)")
BOSS_HINT = "fauna e capanga caem de passagem; chefe, guardião ou nomeado vai em rodadas com menu (--chefe; #scale_resolution.boss_rounds)"


def is_boss(target: dict | None) -> bool:
    """Chefe ou nomeado (ranks.json#scale_resolution.boss_rounds): monstro com monster.boss ou pessoa com ficha (NPC sem monster)."""
    if not target:
        return False
    monster = target.get("monster")
    return bool(monster.get("boss")) if isinstance(monster, dict) else target.get("kind") == "npc"


def pc_always_rolls(c: Campaign, actor: str | None, target: str | None, scale: str) -> tuple[str, str]:
    """Contra o PC o dado sempre roda (NSM §32-3 ② e §56-2, a dispensa é teto do Mestre e não do jogador; autor, 2026-12-29,
    leva 366): a escala sem dado vale a favor do PC, nunca contra. O PC 3+ abaixo rola com desvantagem; o NPC 2+ acima do PC
    rola com vantagem (rules/checks.json#scale_vs_pc)."""
    pc = c.meta.get("player_character")
    if pc and actor == pc and scale == "auto_failure":
        return "disadvantage", "contra o PC o dado roda: 3+ abaixo vira desvantagem (rules/checks.json#scale_vs_pc)"
    if pc and actor != pc and target == pc and scale == "auto_success":
        return "advantage", "contra o PC o dado roda: 2+ acima vira vantagem (rules/checks.json#scale_vs_pc)"
    return scale, ""


def opening_unknown(c: Campaign, turn: str | None, target: str | None, trick: str | None) -> str:
    """A abertura (rules/checks.json#opening): o alvo não sabe do truque, e por isso defende só com o atributo. Conhecido = o
    conhecimento dele cita o truque, ou uma rolagem anterior já o usou contra ele (uma vez por truque e por alvo). Devolve a nota.
    shortcut: o truque se acha pelo texto no belief; descrito com outra palavra, escapa; troque por id de técnica se morder."""
    import json

    if not (trick or "").strip() or not target:
        raise EngineError("BAD_ARGS", "--abertura <o truque, como o jogador o fez> contra um alvo com ficha (--dc vs:<id>, passive:<id>:<ATR>, "
                                      "--disputa … --vs <id>; rules/checks.json#opening)")
    key = R.fold(trick)
    for it in c.load(f"knowledge/{target}.json", {}).get("items") or []:
        if key in R.fold(str(it.get("belief") or "")):
            raise EngineError("OPENING_KNOWN", f"{target} já sabe de «{trick}» ({it.get('id')}: {str(it.get('belief'))[:80]}): sem "
                                               f"abertura, a disputa é cheia, com o domínio dele (rules/checks.json#opening)")
    for f in sorted((c.root / "turns").glob("T*.json")):
        t = json.loads(f.read_text(encoding="utf-8"))
        if t.get("turn") != turn and not t.get("applied"):
            continue
        for r in t.get("rolls") or []:
            if isinstance(r, dict) and r.get("opening") and R.fold(str(r["opening"])) == key \
                    and target in (r.get("resisted_by"), r.get("vs"), r.get("target")):
                raise EngineError("OPENING_USED", f"«{trick}» já foi abertura contra {target} ({t.get('turn')}): uma vez por truque e "
                                                  f"por alvo; depois ele sabe, e a disputa é cheia (rules/checks.json#opening)")
    return (f"abertura: {target} não sabe de «{trick}»: defende sem o domínio e sem a dispensa, uma vez por truque e por alvo "
            f"(rules/checks.json#opening)")


def opening_ac_cut(c: Campaign, tgt: dict) -> tuple[int, str]:
    """Na abertura a CA perde o que é treino de defesa: o domínio que defende (attributes.json#derived.ac.rank_bonus_of; o
    taijutsu no Naruto) e a escola; ficam o atributo, a armadura e os traços."""
    u = c.universe
    art = u.rules("attributes")["derived"]["ac"].get("rank_bonus_of")
    rk = actor_rank(tgt, art, u) if art else None
    cut = R.attack_bonus(u, rk) if rk else 0
    cut = (0 if cut == "narrative" else int(cut)) + max(0, int(_school(u, tgt)[1].get("ac", 0) or 0))
    return cut, f"CA −{cut} (o domínio{' ' + art if art else ''} e a escola)"


def _favor_only(scale: str) -> str:
    """Na abertura a escala de quem defende não pesa: fica só o que favorece quem age."""
    return scale if scale in ("auto_success", "advantage") else "normal"


def run_scale(c: Campaign, actor: str, rank_of: str, vs: str | None = None, vs_rank: str | None = None,
              potency: str | None = None, boss: bool = False) -> dict:
    """Escala sem dado (SM §34; ranks.json#scale_resolution): só compara os ranks, não rola nem grava.
    Achado klein_caelwyn T000189: para saber se a luta era narrada, o GM rolou um check de atletismo contra mundo:B.
    ``potency``: rank efetivo do cast no choque de potência pura (decisão do autor, 2026-10-20; #scale_resolution.potency).
    ``boss`` (--chefe): o alvo sem ficha é chefe, guardião ou nomeado. Achado dante_silbern T000150: a mantícora guardiã A
    caiu num lance só porque o narrativo dizia 'sem combate estruturado'; com 2+ ranks, chefe vai em rodadas com menu."""
    if not vs and not vs_rank:
        raise EngineError("BAD_ARGS", "diga contra quem: --vs <id> ou --vs-rank <rank|letra da guilda>")
    ch, target = _who(c, actor), _who(c, vs) if vs else {}
    if ch is None or target is None:
        raise EngineError("REF", f"personagem inexistente: {actor if ch is None else vs}")
    guild = (ch.get("monster") or {}).get("guild_rank")  # monstro age pelo rank de guilda, como no attack
    rank_of = R.art_key(c.universe, rank_of)
    rank = R.guild_rank_as_rank(c.universe, guild) if guild else actor_rank(ch, rank_of, c.universe)
    raw = target_rank(c, target, rank_of, vs_rank)
    trank = floor_rank(c, target, raw)
    scale = R.attack_scale(c.universe, rank, trank)
    if potency is not None and potency not in c.universe.ranks:
        raise EngineError("BAD_ARGS", f"--potencia: um rank ({', '.join(c.universe.ranks)}), o rank efetivo da linha do cast")
    climb = ""
    if potency and rank and c.universe.rank_index(potency) > c.universe.rank_index(rank) and scale not in ("advantage", "auto_success"):
        steps = ["auto_failure", "disadvantage", "normal", "advantage"]
        scale, climb = steps[steps.index(scale) + 1], f"; potência {potency} sobe um degrau, no máximo até vantagem"
    scale, vs_pc = pc_always_rolls(c, actor, vs, scale)
    climb += f"; {vs_pc}" if vs_pc else ""
    boss = boss or is_boss(target)
    said = SCALE_PT[scale] if scale != "auto_success" else BOSS_ROUNDS if boss else f"{SCALE_PT[scale]}; {BOSS_HINT}"
    line = (f"⚖️ escala: {actor} ({R.art_name(c.universe, R.art_key(c.universe, rank_of), ch)} {rank or '—'}, rank da ficha{climb}) vs {vs or 'oponente'} ({trank or '—'}{'' if raw or not trank else ', sem arte na ficha: o piso'}) → "
            f"{said} (rules/ranks.json#scale_resolution; sem dado)")
    return {"line": line, "scale": scale, "actor_rank": rank, "target_rank": trank, "boss": boss and scale == "auto_success"}


# o teto que o jogador declara dito no teste (TM-20, "no nível de genin"): sem a condição gravada, o teste rolaria com a ficha
DECLARED_CEILING = re.compile(r"\b(?:teto|n[íi]vel)\s+d[eo]\s+(?:um\s+)?(?:genin|ch[ūu]nin|j[ōo]nin|civil|degrau)|"
                              r"\bcomo\s+(?:um\s+)?genin\b|\bcontid[oa]\b|\bse\s+segurando\b", re.IGNORECASE)


def mask_note(ch: dict) -> str:
    m = ch["_mask"]
    return (f"máscara {m['rank']} de {ch.get('id')}: atributo até {m['attribute']}, domínio até {m['domain']}; a falha é real, e tirá-la "
            f"é op remove conditions[id=mascara] no turno (rules/checks.json#mask)")


def _who(c: Campaign, cid: str, turn: str | None = None, probe: bool = False) -> dict | None:
    """Ficha aplicada ou, com --turn, a criada por aquele turno proposto (combat.start cria o monstro e rola na mesma hora).
    Esboço (``stub``: nome citado, nunca visto) não tem números: não rola nem é alvo até ser completado. Com a máscara
    (rules/checks.json#mask), a ficha que rola é a do degrau, salvo no turno que a tira e no ``probe`` (quem vê através dela
    enfrenta a ficha verdadeira)."""
    ch = c.character(cid)
    if ch is not None and ch.get("stub"):
        raise EngineError("STUB_SHEET", f"{cid} é esboço (nome citado, nunca visto em cena): complete aparência e atributos "
                                        f"antes de usá-lo em teste, ataque ou feitiço (docs/state_format.md)")
    if ch is not None and turn:  # o abilities.* e a máscara do rascunho já valem no comando do mesmo turno (shaka T000064, T000065)
        from .apply import turn_rel

        ch = R.staged_sheet(c.character_path(cid), ch, c.load(turn_rel(c, turn), {}).get("state_changes"))
    if ch is not None and R.mask_of(ch) and not probe:
        return R.masked_sheet(c.universe, ch)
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
        delta, note = R.state_ac(u, target)
        return value + delta, f"CD {value + delta} = CA de {parts[1]} (ficha)" + (f"; {note}" if note else ""), False
    if head == "passive":
        target = _who(c, parts[1], turn)
        if target is None:
            raise EngineError("REF", f"alvo inexistente: {parts[1]}")
        attr = u.attribute(parts[2])
        value = 10 + R.modifier(u, u.sheet_attribute(target, attr))
        if len(parts) > 3:  # passive:<id>:ATR:<arte>: a CD do poder de quem controla (combat.json#conditions.controlado)
            rank = actor_rank(target, parts[3], u)
            if not rank:
                raise EngineError("BAD_DC", f"{parts[1]} não tem rank em '{parts[3]}' (disciplina, espada ou heranca da ficha)")
            bonus = R.attack_bonus(u, rank)
            value += bonus if isinstance(bonus, int) else 0
            return value, f"CD {value} = 10 + mod {attr} + rank {R.art_name(u, R.art_key(u, parts[3]), target)}={rank} de {parts[1]} (ficha; rules/ranks.json#attack_bonus)", False
        return value, f"CD {value} = 10 + mod {attr} de {parts[1]} (ficha)", False
    raise EngineError("BAD_DC", f"especificação de CD desconhecida: {spec} (mundo:C · vs:<id|categoria>[,…] · social:profissional · "
                                f"ac:<id> · passive:<id>:ATR[:arte] · death · rule:<arquivo>#<caminho> · 15)")


def active_senses(u, ch: dict | None) -> list[tuple[str, dict]]:
    """Os sentidos da ficha (abilities.traits[] com ``sense``) que valem agora (rules/checks.json#senses): o dōjutsu só aberto."""
    table = ((u.rules("checks").get("senses") or {}).get("list") or {})
    conds = {x.get("id") for x in (ch or {}).get("conditions") or [] if isinstance(x, dict)}
    out = [(sid, s) for sid, s in table.items() if s.get("from_condition") in conds]  # o sentido de estado (o Modo Sábio)
    for t in ((ch or {}).get("abilities") or {}).get("traits") or []:
        sid = t.get("sense") if isinstance(t, dict) else None
        if sid is None:
            continue
        if sid not in table:
            raise EngineError("SENSE_UNKNOWN", f"{(ch or {}).get('id')}: sentido '{sid}' fora de rules/checks.json#senses.list ({', '.join(table)})")
        if not table[sid].get("needs") or table[sid]["needs"] in conds:
            out.append((sid, table[sid]))
    return out


def sense_bonus(u, ch: dict | None, skill: str | None, encoberto: bool = False, sem_faro: str | None = None) -> tuple[int, str | None]:
    """O melhor sentido de quem procura o corpo para esta ação (rules/checks.json#senses): a vista 0 (−5 encoberta), o sentido +5."""
    rule = u.rules("checks").get("senses") or {}
    if not rule or skill not in (rule.get("skills") or []):
        return 0, None
    best = (int(rule["obscured"]), "a vista encoberta") if encoberto else (0, None)
    for sid, s in active_senses(u, ch):
        if skill not in (s.get("for") or []) or (sid == "faro" and sem_faro) or (encoberto and not s.get("obscured_ok")):
            continue
        if int(s.get("bonus", 0)) > best[0]:
            best = (int(s["bonus"]), s["name"])
    if best[1] is None:
        return 0, None
    return best[0], f"{best[1]} {best[0]:+d}" + (f" (o faro não: {sem_faro})" if sem_faro else "") + " (rules/checks.json#senses)"


def sensing_bonus(u, ch: dict | None) -> tuple[int, str | None]:
    """O melhor sensing_bonus dos sentidos abertos (rules/checks.json#senses: o Modo Sábio +6 na percepção do chakra)."""
    best = max(((int(s.get("sensing_bonus", 0)), s["name"]) for _, s in active_senses(u, ch)), default=(0, None))
    return (best[0], f"{best[1]} {best[0]:+d} sentindo chakra (rules/checks.json#senses)") if best[0] else (0, None)


def ki_gap(u, target: dict, emitter: dict) -> tuple[str | None, str | None, int]:
    """O maior domínio de cada ficha e quantos níveis o alvo fica abaixo de quem emite (rules/checks.json#killing_intent)."""
    def top(ch):
        ab = ch.get("abilities") or {}
        rs = [r for r in [actor_rank(ch, d, u) for d in (ab.get("disciplines") or {})] + [actor_rank(ch, "espada", u)] if r]
        return max(rs, key=u.rank_index) if rs else None
    me, them = top(target), top(emitter)
    return me, them, (u.rank_index(them) if them else 0) - (u.rank_index(me) if me else 0)


KI_ROLL = re.compile(r"× (\S+) [^:]*: \d+ nível\(is\) abaixo[^·]*rules/checks\.json#killing_intent")


def check_killing_intent(c: Campaign, turn: dict, rep) -> None:
    """A intenção de matar cai sobre todos em cena: quem está 2+ níveis abaixo de quem emite e não rolou neste turno (nem nos
    últimos, contra o mesmo emissor) é lembrado (achado shaka T000098: o Zabuza A, a Sakura C ficou sem o teste). Aviso: o
    aliado de quem emite e quem está fora do alcance dela seguem sem dado."""
    u = c.universe
    ki = u.rules("checks").get("killing_intent") or {}
    emitters = {m.group(1): set() for r in turn.get("rolls") or [] if (m := KI_ROLL.search(str(r.get("provenance") or "")))}
    if not ki or not emitters:
        return
    for r in turn.get("rolls") or []:
        if (m := KI_ROLL.search(str(r.get("provenance") or ""))):
            emitters[m.group(1)].add(r.get("actor"))
    recent = sorted(c.listdir("turns"))[-12:]
    for rel in recent:
        for r in (c.load(rel, {}) or {}).get("rolls") or []:
            if (m := KI_ROLL.search(str(r.get("provenance") or ""))) and m.group(1) in emitters:
                emitters[m.group(1)].add(r.get("actor"))
    present = set(c.load("scene.json", {}).get("present") or []) | set((turn.get("scene") or {}).get("present") or [])
    for emitter_id, rolled in emitters.items():
        emitter = c.character(emitter_id)
        if not emitter:
            continue
        miss = []
        for who in sorted(present - rolled - {emitter_id}):
            ch = c.character(who)
            if not ch or ch.get("status") == "dead" or any(isinstance(x, dict) and x.get("id") == "selado" for x in ch.get("conditions") or []):
                continue
            me, them, gap = ki_gap(u, ch, emitter)
            if gap >= int(ki.get("gap", 2)):
                miss.append(f"{who} ({me or 'sem domínio'}, {gap} abaixo de {them})")
        if miss:
            rep.warn("KI_UNROLLED", f"a intenção de matar de {emitter_id} cai sobre a cena e {', '.join(miss)} não rolou: cada um rola "
                                    f"(check --actor <alvo> --skill vontade --intencao {emitter_id} --dc passive:{emitter_id}:…), "
                                    f"salvo aliado de quem emite ou fora do alcance (rules/checks.json#killing_intent)")


def killing_intent_gate(u, target: dict, emitter: dict, emitter_id: str, dc_spec) -> str:
    """Só rola quem está 2+ níveis de domínio abaixo de quem emite (rules/checks.json#killing_intent); devolve a nota."""
    ki = u.rules("checks").get("killing_intent") or {}
    if not str(dc_spec).startswith(f"passive:{emitter_id}:"):
        raise EngineError("BAD_ARGS", f"--intencao {emitter_id} pede --dc passive:{emitter_id}:<atributo>:<arte> do maior eixo dele "
                                      f"(rules/checks.json#killing_intent)")

    me, them, gap = ki_gap(u, target, emitter)
    line = f"{target.get('id')} {me or 'sem domínio'} × {emitter_id} {them or 'sem domínio'}: {gap} nível(is) abaixo"
    if gap < int(ki.get("gap", 2)):
        raise EngineError("KI_NO_FREEZE", f"{line}: sente a pressão e não congela; sem dado (rules/checks.json#killing_intent)")
    return line + (": a falha vomita ou desmaia" if gap >= int(ki.get("far_gap", 3)) else ": a falha congela") \
        + " (rules/checks.json#killing_intent)"


def senses_through(u, ch: dict | None, how: str) -> str | None:
    """O sentido aberto de quem procura que vê através do jeito de esconder (rules/checks.json#senses.list.*.sees_through)."""
    return next((s["name"] for _, s in active_senses(u, ch) if how in (s.get("sees_through") or [])), None)


def sensing_on(u, ch: dict | None) -> tuple[bool, str | None]:
    """O sensoriamento sente agora? (rules/checks.json#senses.sensing_gate): o dōjutsu de porta só aberto; o sensor, sempre."""
    rule = u.rules("checks").get("senses") or {}
    if not rule:
        return True, None
    table = rule.get("list") or {}
    own = [t.get("sense") for t in ((ch or {}).get("abilities") or {}).get("traits") or [] if isinstance(t, dict) and t.get("sense") in table]
    doors = [sid for sid in own if table[sid].get("sensing_door")]
    on = active_senses(u, ch)
    if not doors or any(table[sid].get("always_sensing") and not table[sid].get("from_condition") for sid in own) \
            or any(s.get("always_sensing") or sid in doors for sid, s in on):
        return True, None
    names = "/".join(table[d]["name"] for d in doors)
    return False, (f"o sensoriamento de {(ch or {}).get('id')} tem o {names} por porta, e ele está fechado: soma 0 "
                   f"(conditions[id=dojutsu_ativo] o abre; rules/checks.json#senses.sensing_gate)")


def _hiding_art(c: Campaign, u, ch: dict, entry: dict, hiding: str, dc_spec, turn: str | None, rank_of: str | None,
                encoberto: bool) -> tuple[str | None, str, bool]:
    """O jutsu de ocultação (--ocultacao <disciplina>:<como>; rules/checks.json#skills.furtividade.hiding_jutsu): soma o domínio
    do jutsu ou a furtividade, o maior; o sentido aberto de quem procura que vê através do 'como' tira o jutsu (senses.hiding)."""
    kinds = (u.rules("checks").get("senses") or {}).get("hiding") or {}
    disc, _, how = str(hiding).partition(":")
    if not entry.get("hiding_jutsu") or how not in kinds or rank_of:
        raise EngineError("BAD_ARGS", f"--ocultacao <disciplina>:<como> é da furtividade, sem --rank-of; o como: {', '.join(kinds)} "
                                      f"(rules/checks.json#senses.hiding)")
    jr, fr = actor_rank(ch, disc, u), actor_rank(ch, "furtividade", u)
    if not jr:
        raise EngineError("BAD_ARGS", f"{ch.get('id')} não tem {disc} na ficha: o jutsu de ocultação sai de um domínio dele")
    who = str(dc_spec)[3:] if str(dc_spec).startswith("vs:") and "," not in str(dc_spec) else None
    seen = senses_through(u, _who(c, who, turn), how) if who and c.character(who) else None
    encoberto = encoberto or how == "nevoa"
    if seen:
        return ("furtividade" if fr else None), (f"ocultação pelo {disc} ({how}): o {seen} de {who} vê através; fica a furtividade "
                                                 f"{fr or '—'} (rules/checks.json#senses)"), encoberto
    art = disc if not fr or u.rank_index(jr) > u.rank_index(fr) else "furtividade"
    return art, (f"ocultação pelo {disc} {jr} ({how}: {kinds[how]}); vale o maior com a furtividade {fr or '—'}: {art} "
                 f"(rules/checks.json#skills.furtividade.hiding_jutsu)"), encoberto


def _vs_dc(c: Campaign, spec: str, entry: dict | None, turn: str | None, resist: str | None = None,
           drop_rank: bool = False, probe: bool = False, scene: dict | None = None) -> tuple[int, str, int | None]:
    """Forma pessoa (rules/checks.json#forms): a passiva de quem resiste. Categoria = linha de social_dc no meio da faixa (a
    tabela de mortais do SM §35); ficha = 10 + mod do atributo da perícia de resistência + rank da arte que ela admite (no
    social, o treino do ofício no lugar do rank: forms.social_vs_sheet); grupo = a maior. Com resists_choice, cada um resiste
    pela maior das perícias, ou pela de ``resist`` (o alvo escolhe, 5e). Devolve (cd, procedência, faixa da tarefa) —
    achado klein_caelwyn T000146."""
    u = c.universe
    if entry and entry.get("vs_instead"):
        raise EngineError("SKILL_CHANNEL", f"{entry['name']}: {entry['vs_instead']}")
    if not entry or not entry.get("resists_with"):
        raise EngineError("BAD_DC", "vs:<quem> pede --skill com 'resists_with' (rules/checks.json#skills); atributo cru: passive:<id>:<ATR>")
    choices = [entry["resists_with"], *(entry.get("resists_choice") or [])]
    if resist:
        if resist not in choices:
            raise EngineError("BAD_ARGS", f"--resiste {resist}: {entry['name']} se resiste por {', '.join(choices)} "
                                          f"(rules/checks.json#skills.*.resists_choice)")
        choices = [resist]
    attrs = u.rules("attributes")["attributes"]
    rentries = [{"name": attrs[r]["name"], "attribute": r, "arts": []} if r in attrs else R.skill(u, r)[1] for r in choices]
    table = u.rules("checks")["social_dc"]
    cats = {k for k in table if k != "source"}
    bands = u.rules("attributes").get("task_bands", {}).get("social", {})
    patron = (c.meta.get("config") or {}).get("patron")
    gift = patron.get("id") if isinstance(patron, dict) and patron.get("gift") else None
    found = []
    for who in [w.strip() for w in spec.split(":", 1)[1].split(",") if w.strip()]:
        if who in cats:
            v = R.social_dc(u, who)
            found.append((v, f"{who} {v}", bands.get(who)))
            continue
        if entry.get("social") and who == gift:  # o Raphael é uma Skill, nem patrono de verdade (autor, 2026-11-26)
            raise EngineError("GIFT_NOT_PERSON", f"{patron.get('name') or who} é dádiva viva, não pessoa: {entry['name']} contra ele "
                                                 f"não existe, sem dado; o que ele faz segue rules/origins.json#patron.gift "
                                                 f"(rules/checks.json#forms.social_vs_sheet)")
        ch = _who(c, who, turn, probe=probe)
        if ch is None:
            raise EngineError("REF", f"quem resiste não tem ficha nem é categoria: {who} (categorias: {', '.join(sorted(cats))})" +
                              ("; grupo sem ficha resiste pela categoria: --dc vs:<categoria> --vs " + who if who.startswith("_group_")
                               else "" if turn else "; ficha criada no turno proposto vale com --turn T…"))
        ab = ch.get("abilities") or {}
        arts = dict(ab.get("disciplines") or {})
        if (ab.get("sword") or {}).get("rank"):
            arts["espada"] = ab["sword"]["rank"]
        best = None
        for rentry in rentries:
            val, _ = R.effective_attribute(u, ch, u.attribute(rentry["attribute"]))
            if entry.get("social"):  # o atributo dele + o treino do ofício; o rank da arte não conta (rules/checks.json#forms.social_vs_sheet)
                cat = (ch.get("profile") or {}).get("social_category") or "comum"
                if cat not in cats:
                    raise EngineError("SOCIAL_CATEGORY", f"{who}: profile.social_category '{cat}' não é categoria ({', '.join(sorted(cats))})")
                rk, rb, kind = cat, int(table[cat].get("training", 0)), "treino"
                floor = bands.get(cat)  # o ofício também sobe a faixa: ficha e categoria, mesma margem
            else:
                floor = None
                ranks = [r for a, r in arts.items() if R.skill_admits_art(rentry, a)]
                rk = max(ranks, key=u.rank_index) if ranks else None
                rb = R.attack_bonus(u, rk) if rk and not drop_rank else 0  # na abertura o alvo defende sem o domínio
                rb, kind = (0 if rb == "narrative" else int(rb)), "rank"
            v = 10 + R.modifier(u, val) + rb
            sb, snote = sense_bonus(u, ch, (scene or {}).get("skill"), (scene or {}).get("encoberto", False), (scene or {}).get("sem_faro"))
            v += sb  # o sentido de quem procura o corpo (rules/checks.json#senses)
            band = R.band_index(u, val)
            pick = (" (a maior; o alvo escolhe: --resiste)" if len(rentries) > 1 else "")
            cand = (v, f"{who} {rentry['name']} {v} ({rentry['attribute']} {val}" + (f", {kind} {rk} {rb:+d}" if rb else "")
                    + (f", {snote}" if snote else "") + ")" + pick,
                    max(band, floor) if band is not None and floor is not None else band)
            best = cand if best is None or cand[0] > best[0] else best
        found.append(best)
    if not found:
        raise EngineError("BAD_DC", "vs: sem ninguém: vs:<id> ou vs:<categoria>, grupo separado por vírgula")
    dc = max(f[0] for f in found)
    note = (f"CD {dc} = passiva de quem resiste: {' · '.join(f[1] for f in found)}" + (" → a maior" if len(found) > 1 else "")
            + " (rules/checks.json#forms)")
    return dc, note, max((f[2] for f in found if f[2] is not None), default=None)


PERSON_FORMS = ("vs", "social", "passive", "ac")  # há alguém do outro lado (NSM §57-1 ②)


def _dc_reading(dc: int | None, mod: int) -> str:
    """A CD se compara com o d20 somado, nunca com o atributo cru (achado do DEV shaka_tenshinkage T000026: 'VEL 33 contra CD 36')."""
    if dc is None:
        return "sem CD"
    need = int(dc) - int(mod)
    return (f"a CD {dc} se compara com d20{mod:+d}: " + ("passaria em qualquer dado" if need <= 1 else
            f"passaria no {need}+" if need <= 20 else "nem o 20 a alcança; é a escala que leva"))


FORMS = {"threat": "mundo", "mundo": "mundo", "vs": "pessoa", "social": "pessoa", "passive": "pessoa", "ac": "pessoa",
         "death": "regra", "rule": "regra"}


def run_check(c: Campaign, actor: str, attr: str | None, dc_spec: str, *, rank_of: str | None = None, mode: str = "normal",
              vs: str | None = None, vs_rank: str | None = None, bonus: int = 0, purpose: str = "",
              turn: str | None = None, rng: Callable[[int], int] | None = None, use_pool: bool = False,
              skill: str | None = None, domain: str | None = None, tecnica: str | None = None, apara: bool = False,
              tecnica_alvo: str | None = None, why: str | None = None, listener: str | None = None,
              declared: str | None = None, resist: str | None = None, opening: str | None = None, probe: bool = False,
              hiding: str | None = None, encoberto: bool = False, sem_faro: str | None = None, intent: str | None = None) -> dict:
    """``opening`` (--abertura): o truque que o alvo não sabe (rules/checks.json#opening). ``skill``: perícia de rules/checks.json#skills (dá o atributo e diz que arte soma rank). ``domain``: domínio do
    antecedente do PC que cobre a perícia (config.background.domain_skills) → vantagem (SM 5-A item 7). ``apara``: o alvo de
    --dc ac:<id> apara o feitiço com Quebra de Feitiço (rules/combat.json#defense.spells). ``listener``: o contexto de quem ouve a
    mentira (skills.*.listener); ``declared``: o trecho da fala em que o jogador lê a pessoa (skills.*.pc_declares);
    ``resist``: a perícia que o alvo escolhe (skills.*.resists_choice) — rules/checks.json#forms.social_vs_sheet."""
    from .combat import _defend, refuse_spent_reaction  # local: o combate importa checks no topo

    u = c.universe
    rank_of = R.art_key(u, rank_of)  # o nome do universo (--rank-of taijutsu) é a chave espada
    ch = _who(c, actor, turn)
    if ch is None:
        raise EngineError("REF", f"ator inexistente: {actor}")
    said = DECLARED_CEILING.search(purpose or "")
    if (said and actor == c.meta.get("player_character") and not ch.get("_mask") and not probe
            and (u.rules("checks").get("mask") or {}).get("ladder")):
        raise EngineError("MASK_UNRECORDED", f"o teste diz '{said.group(0)}', mas {actor} não está de máscara: a ficha rolaria com os "
                                             f"números verdadeiros. Grave o teto declarado no turno (turn add: op append {{file: "
                                             f"entities/characters/{actor}.json, path: conditions, value: {{id: mascara, rank: "
                                             f"<{'|'.join(u.rules('checks')['mask']['ladder'])}>, source: 'declarada pelo jogador'}}}}) "
                                             f"e rode o check com --turn; sem teto declarado, tire a frase do --purpose (rules/checks.json#mask)")
    if apara and str(dc_spec).startswith("ac:") and (de := _who(c, str(dc_spec)[3:], turn)) is not None:
        refuse_spent_reaction(c, turn, str(dc_spec)[3:], de, tecnica_alvo)  # antes do dado do feitiço
    skill_note, entry, hiding_note = None, None, None
    if skill:
        skill, entry = R.skill(u, skill)
        if attr and u.attribute(attr) != entry["attribute"]:
            raise EngineError("SKILL_ATTRIBUTE", f"{entry['name']} usa {entry['attribute']}, não {u.attribute(attr)} (rules/checks.json#skills)")
        attr = entry["attribute"]
        if rank_of and rank_of != "none" and not R.skill_admits_art(entry, rank_of):
            raise EngineError("SKILL_ART", f"{rank_of} não soma rank em {entry['name']} (arts: {entry.get('arts') or 'nenhuma'}; rules/checks.json#skills)")
        skill_note = f"{entry['name']} → {attr} (rules/checks.json#skills)"
        if hiding or encoberto or sem_faro:
            if skill not in ((u.rules("checks").get("senses") or {}).get("skills") or []):
                raise EngineError("BAD_ARGS", "--ocultacao, --encoberto e --sem-faro são de furtividade, mãos leves e percepção do corpo "
                                              "(rules/checks.json#senses)")
        if hiding:
            rank_of, hiding_note, encoberto = _hiding_art(c, u, ch, entry, hiding, dc_spec, turn, rank_of, encoberto)
        if not rank_of and entry.get("arts") and not entry.get("social"):  # o domínio de quem age entra como o de quem resiste
            own = {a: actor_rank(ch, a, u) for a in [*((ch.get("abilities") or {}).get("disciplines") or {}), "espada"]
                   if R.skill_admits_art(entry, a)}  # (_vs_dc); autor, 2026-12-29, leva 366: 'os dois, em todo mundo'
            own = {a: r for a, r in own.items() if r}
            rank_of = max(own, key=lambda a: u.rank_index(own[a])) if own else None
        if "sensoriamento" in (entry.get("arts") or []):  # o Modo Sábio na percepção do chakra (rules/checks.json#senses)
            sb, snote = sensing_bonus(u, ch)
            bonus, hiding_note = bonus + sb, snote
        if intent:
            if skill != "vontade" or c.character(intent) is None:
                raise EngineError("BAD_ARGS", "--intencao <emissor com ficha> é da vontade contra a Intenção de Matar "
                                              "(rules/checks.json#killing_intent)")
            hiding_note = killing_intent_gate(u, ch, _who(c, intent, turn), intent, dc_spec)
        if entry.get("senses"):  # quem procura o corpo ativamente: o melhor sentido é vantagem, a vista encoberta desvantagem
            sb, snote = sense_bonus(u, ch, skill, encoberto, sem_faro)
            mode = _with_adv(mode) if sb > 0 else _with_dis(mode) if sb < 0 else mode
            hiding_note = f"{snote} → {'vantagem' if sb > 0 else 'desvantagem'}" if snote else None
        contest = entry.get("contest")
        if contest and str(dc_spec).startswith("vs:") and "," not in str(dc_spec):  # a disputa da lista fechada (NSM §57-1 ③)
            return run_contest(c, actor, contest, str(dc_spec)[3:], attr=attr, rank_of=rank_of, mode=mode, purpose=purpose,
                               turn=turn, rng=rng, opening=opening)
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
    base_value = u.sheet_attribute(ch, attr)
    value, notes = R.effective_attribute(u, ch, attr)
    touki_bonus = value - base_value
    mod = R.modifier(u, value)
    monster = ch.get("monster") or {}
    if rank_of == "monstro":  # resistência de monstro: o bônus da tabela do rank, como no attack (combat.json#conditions.controlado)
        if not monster.get("guild_rank"):
            raise EngineError("BAD_ARGS", f"--rank-of monstro é só para ficha com monster.guild_rank; {actor} usa a arte da ficha")
        rank = R.guild_rank_as_rank(u, monster["guild_rank"])
        rank_bonus = int(monster.get("attack", u.rules("combat")["monster_by_rank"][monster["guild_rank"]]["attack"])) - mod
    else:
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
    drain = R.depletion_band(u, ch) if rank_of in R.energy_disciplines(u) else None  # T-044: só o universo com faixas
    drain_bonus = int((drain or {}).get("penalty", 0))
    spec = str(dc_spec).split(":")
    if entry and entry.get("against") == "pessoa" and (spec[0] in ("threat", "mundo", "fixed") or spec[0].isdigit()):
        cats = ", ".join(k for k in u.rules("checks")["social_dc"] if k != "source")
        raise EngineError("DC_WRONG_FORM", f"{entry['name']} sempre tem alguém do outro lado: a CD é a passiva de quem resiste, "
                                           f"--dc vs:<id> (ficha) ou vs:<categoria> ({cats}); grupo: vs:a,b,comum (a maior). A ameaça "
                                           f"mede monstro, não quem olha (SM §35; rules/checks.json#forms; achado klein_caelwyn T000146)")
    casual_gap = int((u.rules("attributes").get("task_bands") or {}).get("casual_if_gap_at_least", 2))
    if (spec[0].isdigit() or spec[0] == "fixed") and R.band_index(u, value) >= casual_gap:

        raise EngineError("DC_HAND_CASUAL", f"{attr} {value} pode fazer isto sem esforço (feito casual, SM §6), e a CD à mão não diz "
                                            f"a faixa da tarefa: --dc mundo:<rank> (ninguém resiste), social:<categoria>, vs:<quem> "
                                            f"ou passive:<quem>:<ATR> (rules/attributes.json#task_bands)")
    listen_note = None
    if (listener or resist) and spec[0] != "vs":
        raise EngineError("BAD_ARGS", "--ouvinte e --resiste são de quem resiste com ficha ou categoria: --dc vs:<quem>")
    table_l = (entry or {}).get("listener") or {}
    if listener and not table_l:
        raise EngineError("BAD_ARGS", f"--ouvinte é da mentira (perícia com 'listener' em rules/checks.json#skills), não de {skill or attr}")
    if table_l and spec[0] == "vs":
        opts = " · ".join(f"{k} ({MODE_RULE.get(v, v)})" for k, v in table_l.items())
        if listener not in table_l:
            raise EngineError("LIE_CONTEXT", f"toda mentira declara o ouvinte: --ouvinte {opts}; quem sabe a verdade confere com "
                                             f"`knows <ouvinte>` (rules/checks.json#forms.social_vs_sheet)")
        effect = table_l[listener]
        if effect == "falls":
            raise EngineError("LIE_KNOWN", f"o ouvinte sabe a verdade: a mentira cai sem dado; narre-o percebendo pelo que ele sabe "
                                           f"(rules/checks.json#skills.{skill}.listener)")
        mode = _with_adv(mode) if effect == "advantage" else _with_dis(mode) if effect == "disadvantage" else mode
        listen_note = f"ouvinte: {listener} → {MODE_RULE.get(effect, effect)} (rules/checks.json#skills.{skill}.listener)"
    task_band = None
    target_id = spec[1] if spec[0] in ("vs", "passive", "ac") and len(spec) > 1 and "," not in spec[1] else vs
    opening_note = opening_unknown(c, turn, target_id, opening) if opening is not None else None
    if spec[0] == "vs":
        (dc, dc_note, task_band), manual_dc = _vs_dc(c, str(dc_spec), entry, turn, resist, drop_rank=bool(opening), probe=probe,
                                                      scene={"skill": skill, "encoberto": encoberto, "sem_faro": sem_faro}), False
    else:
        dc, dc_note, manual_dc = resolve_dc(c, dc_spec, turn)
    if opening and spec[0] == "ac" and (de := _who(c, target_id, turn)) is not None:
        cut, cut_note = opening_ac_cut(c, de)
        dc, dc_note = dc - cut, f"{dc_note} · abertura: {cut_note}"
    if spec[0] in ("threat", "mundo"):
        dc_note += " · contra o mundo: ninguém resiste (se alguém resiste: --dc vs:<quem>)"
        top = int(u.rules("checks")["forms"].get("mundo_why_from_band", 99))
        if R.band_index(u, dc) >= top and not (why or "").strip():  # recado nº 9 (dante_silbern T000037)
            names = [b["category"] for b in u.rules("attributes")["scale_bands"]]
            raise EngineError("DC_WORLD_ABOVE_MORTAL", f"CD {dc} ({dc_spec}) é '{names[R.band_index(u, dc)]}', acima de '{names[top - 1]}' "
                                                       f"(rules/attributes.json#scale_bands): --why com o que faz ESTE obstáculo ser "
                                                       f"desse rank. O rank da quest ou da criatura não vale para toda tarefa no lugar; "
                                                       f"achar o que está escondido é mundo:<rank do esconderijo> (gm/oracle.md §2)")
        if why:
            dc_note += f" · porquê: {why.strip()}"
    if manual_dc and skill and entry.get("hidden_dc"):  # achado klein_caelwyn T000125: CD 18 à mão contra a passiva 13 da autora
        dc_note += f" · se alguém escondeu, a CD é a passiva dele: --dc {entry['hidden_dc']} (rules/checks.json#skills)"
    is_pc = actor == c.meta.get("player_character")

    prov = ([skill_note] if skill_note else []) + [f"{attr} {base_value}{(' ' + ' '.join(notes)) if notes else ''} → mod {mod:+d} (ficha {actor})"]
    if ch.get("_mask"):
        prov.append(mask_note(ch))
    if hiding_note:
        prov.append(hiding_note)
    if domain_note:
        prov.append(domain_note)
    if style_note:
        prov.append(style_note)
    if listen_note:
        prov.append(listen_note)
    if rank_of == "monstro":
        prov.append(f"monstro {monster['guild_rank']}: bônus {mod + int(rank_bonus):+d} no lugar de atributo e rank "
                    f"(rules/combat.json#monster_by_rank)")
    elif rank:
        prov.append(f"rank {R.art_name(u, rank_of, ch)}={rank} → {int(rank_bonus):+d} (ficha; rules/ranks.json#attack_bonus)")
    if trade_bonus:
        prov.append(f"ofício {trade} {trade_bonus:+d} (ficha {actor}; rules/checks.json#forms.social_vs_sheet)")
    if bonus:
        prov.append(f"bônus {bonus:+d} ⚠️ À MÃO")
    if drain_bonus:
        prov.append(f"esgotamento {drain['name']} {drain_bonus:+d} ({u.resource['label']}; rules/magic.json#depletion_bands)")
    prov.append(dc_note)

    scale = "normal"
    world = not vs and not vs_rank and rank and spec[0] in ("threat", "mundo") and len(spec) > 1
    if world:
        vs_rank = spec[1]  # a CD de ameaça já diz o rank da tarefa: faixa inferior é narrativa (gm_conduct §9, SM §34)
    if vs or vs_rank:  # sem alvo com ficha (rastro, fechadura, tarefa), --vs-rank sozinho também resolve por escala
        # grupo de extras sem ficha resiste pela categoria do --dc vs:
        target = {} if vs and _group_known(c, vs, turn) else _who(c, vs, turn, probe=probe) if vs else {}
        if target is None:
            raise EngineError("REF", f"alvo inexistente: {vs}" + ("" if not vs.startswith("_group_") else
                                                                 " (grupo sem saber gravado: know _group_<nome> … --group)"))
        trank = floor_rank(c, target, target_rank(c, target, rank_of, vs_rank))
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

    if opening:
        scale = _favor_only(scale)
        prov.append(opening_note)
    gap_hit = scale == "auto_failure" and spec[0] == "ac"  # o golpe de 3+ abaixo: rola, e o acerto não fere (combat.py)
    scale, vs_pc = pc_always_rolls(c, actor, target_id, scale)
    if vs_pc:
        prov.append(vs_pc)
    if is_pc and (spec[0] == "social" or (spec[0] == "vs" and entry.get("social"))):
        ids = [w for w in spec[-1].split(",") if spec[0] == "vs" and c.character(w.strip())]  # quem tem ficha resiste de fato
        _guard_social_check(c, turn, skill, attr, vs or (ids[0] if ids else None), rolls=scale != "auto_success",
                            declares=bool(entry and entry.get("pc_declares")), declared=declared)

    total_mod = mod + int(rank_bonus) + trade_bonus + int(bonus) + drain_bonus
    record = {"actor": actor, "purpose": purpose, "attribute": attr, "dc": dc, "dc_basis": dc_note, "manual": manual_dc or bool(bonus),
              # derivada = saiu de ficha ou tabela sem escolha; :N na faixa social é escolha (métrica do piloto, plano_cd §3)
              "form": FORMS.get(spec[0], "mao"), "derived": not manual_dc and not (spec[0] == "social" and len(spec) > 2)}
    if skill:
        record["skill"] = skill
    if gap_hit and vs_pc:
        record["gap"] = True
    if opening:
        record["opening"], record["target"] = opening.strip(), target_id
    if spec[0] == "vs":
        record["resisted_by"] = spec[1]  # uma rolagem por ação: o check confere o par no turno (CHECK_REPEAT)
    if vs:
        record["vs"] = vs
    if str(dc_spec).split(":")[0] == "death":
        record["death_save"] = True
    label = (u.rules("attributes")["attributes"].get(attr) or {}).get("label", attr)  # CON (Controle): a sigla não é a Constituição
    # contra alguém o dado decide, como no D&D: abaixo da CD é falha (rules/checks.json#person_rolls; o autor, 2026-12-30)
    if scale == "auto_success" and R.person_rolls(u) is not None and not world and (spec[0] in PERSON_FORMS or bool(vs)):
        scale = "normal"
        prov = [p.replace("feito casual, sem dado", "contra alguém não há feito casual: o dado decide") for p in prov]
        prov.append(f"contra alguém o dado decide: d20 + modificador contra a CD, abaixo é falha (rules/checks.json#person_rolls)")
    if scale == "auto_success" and why == "faixas acima":  # o tamanho de quem age, e a faixa da distância (task_bands.narrate)
        mband = R.gap_band(u, gap)  # 2 faixas = com sobra, 3+ = escala, como o dado (decisão do autor de 2026-11-29)
        record.update({"formula": None, "dice": [], "kept": None, "modifier": total_mod, "total": None, "margin": None,
                       "degree": "auto_success", "source": "scale", "band": mband["name"],
                       "casual": {"gap": gap, "actor_band": names[R.band_index(u, value)], "task_band": names[tb]}})
        line = (f"🎲 {label}: sem rolagem — {DEGREE_PT['auto_success']} · {attr} {value} '{names[R.band_index(u, value)]}' contra "
                f"'{names[tb]}' ({gap} {why}) · {mband['name']} · {_dc_reading(dc, total_mod)}")
    elif scale == "auto_success":
        mband = R.gap_band(u, gap)
        record.update({"formula": None, "dice": [], "kept": None, "modifier": total_mod, "total": None, "margin": None,
                       "degree": "auto_success", "source": "scale", "band": mband["name"]})
        line = f"🎲 {label}: sem rolagem — {DEGREE_PT['auto_success']} · {mband['name']} ({gap} {why}) · {_dc_reading(dc, total_mod)}"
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
        from .opt_in import crit_from  # a Sorte do PC alarga o crítico (rules/checks.json#critical_by_attribute; sem ela, 20)

        cf = crit_from(c, ch if is_pc else None)
        degree = R.degree(u, res["total"], dc, res["natural"], cf)
        margin = res["total"] - dc
        record.update({"formula": expr, "mode": mode, "dice": res["dice"], "kept": res["kept"], "modifier": total_mod,
                       "total": res["total"], "margin": margin, "degree": degree, "source": source})
        if cf != 20:
            record["crit_from"] = cf
        dice_txt = f"[{', '.join(map(str, res['dice']))}]" + (f"→{res['kept']}" if mode != "normal" else "")
        adv = MODE_PT.get(mode, "")
        line = f"🎲 {label} {expr}{adv} = {dice_txt}{total_mod:+d} = {res['total']} vs CD {dc} → {DEGREE_PT[degree]} (margem {margin:+d})"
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
    band, impact = R.attribute_band(u, value, attr)
    scale_line = f"📏 {attr} {value}: {band}" + (f" — {impact}" if impact else "") + " (rules/attributes.json: narrar a faixa, nunca abaixo)"
    if attr == u.role("AGI") and R.speed(u, ch):
        scale_line += f" · {R.speed(u, ch)}"
    out = {"line": line, "provenance": "⚙️ " + record["provenance"], "roll": record, "scale": scale_line}
    if mband:  # a folga mede a escala: o narrador entrega a faixa, nem mais nem menos (rules/checks.json#margin_bands)
        out["band"] = f"📐 {mband['name']}: {mband['means']}"
        medium = u.rules("checks")["margin_bands"].get("medium") or {}
        if mband["name"] in (medium.get("bands") or []):  # por onde sai a folga
            out["band"] += f" · por onde: {medium['rule']}"
        if scale == "auto_success" and rank and why == "ranks acima":
            out["band"] += f" · a sério: {(u.rules('ranks').get('impact_scale') or {}).get(rank, '')}"
    if record.get("casual"):
        tbr = u.rules("attributes")["task_bands"]
        from .apply import turn_rel
        rid = f"r{len((c.load(turn_rel(c, turn)).get('rolls') or [])) + 1}" if turn else "r<n>"  # o id que o attach_roll dá
        out["band"] = (f"📐 {mband['name']} (feito casual, {gap} faixas acima): {mband['means']} · {record['casual']['actor_band']} — "
                       f"{tbr['narrate']} · {tbr['feat_piece'].replace('r<n>', rid)}")
        medium = u.rules("checks")["margin_bands"].get("medium") or {}
        if medium.get("rule"):  # por onde sai o ato: a pessoa, o corpo ou o poder (achado T000205)
            out["band"] += f" · por onde: {medium['rule']}"
        stats = ch.get("stats") or {}
        casual, note = (stats.get("casual_feats") or {}).get(attr), ""
        keys = ((u.rules("attributes").get("casual_feats") or {}).get("by_skill") or {}).get(attr)
        if isinstance(casual, dict):  # imagens por perícia (casual_feats.by_skill); sem as da testada, as de presença
            own = casual.get(skill or "presenca")
            note = "" if own else f" · sem imagem de {skill}: grave stats.casual_feats.{attr}.{skill}"
            casual = own or casual.get("presenca")
        elif casual and keys:  # ficha antiga: uma lista para toda perícia
            note = (f" · imagens juntas para toda perícia: separe por perícia em stats.casual_feats.{attr} "
                    f"({', '.join(keys)}; CASUAL_FEATS_BY_SKILL)")
        if casual:
            written = (stats.get("casual_feats_band") or {}).get(attr)
            out["casual"] = "✨ feito casual da ficha" + (f" (escrito para '{written}')" if written else "") + ": " + " · ".join(casual)
            if written != record["casual"]["actor_band"]:
                out["casual"] += f" · hoje é '{record['casual']['actor_band']}': o ato sobe à faixa de hoje"
            out["casual"] += note
    pc = c.meta.get("player_character")
    if entry and entry.get("social") and spec[0] == "vs" and pc in spec[1].split(","):
        out["informs"] = ("🫵 contra o PC: o resultado diz o que ele percebe ou a pressão que sente, nunca o que acredita, sente "
                          "ou faz; quem decide é o jogador (AGENTS §13.6; rules/checks.json#forms.social_vs_sheet)")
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
                turn: str | None = None, rng: Callable[[int], int] | None = None, seed: str | None = None,
                opening: str | None = None, probe: str | None = None) -> dict:
    """``probe``: o id do lado que enfrenta a ficha verdadeira de quem está de máscara (run_mask_probe). ``sides`` no caso (NSM §57: esconder o chakra × sentir, aplicar × resistir o genjutsu): cada lado com o próprio atributo e a
    própria arte. ``opening`` (--abertura): quem resiste não sabe do truque e não soma a arte (rules/checks.json#opening).
    Forma disputa (rules/checks.json#forms, #contests): os dois fazem a mesma coisa, d20 contra d20, só nos casos da lista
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
    per_side = spec.get("sides") or {}
    opening_note = opening_unknown(c, turn, vs, opening) if opening is not None else None
    sides, gate_notes = [], []
    for who, a, r_of, role in ((actor, attr, rank_of, "actor"), (vs, vs_attr, vs_rank_of, "resister")):
        side = per_side.get(role) or {}
        allowed = [u.attribute(x) for x in side.get("attributes") or spec["attributes"]]
        r_of = R.art_key(u, r_of or side.get("art"))
        ch = _who(c, who, turn, probe=probe is not None and who != probe)
        if ch is None:
            raise EngineError("REF", f"inexistente: {who} (dois sem ficha e sem o PC agir: rules/checks.json#contests.extras)")
        if a and u.attribute(a) not in allowed:
            raise EngineError("CONTEST_ATTRIBUTE", f"'{case}' usa {'/'.join(allowed)}, não {u.attribute(a)} (rules/checks.json#contests)")
        a = u.attribute(a) if a else max(allowed, key=lambda x: R.effective_attribute(u, ch, x)[0])
        value = R.effective_attribute(u, ch, a)[0]
        art, rank = _contest_rank(u, ch, "disciplina" if side.get("art") else spec.get("rank"), r_of)
        if role == "resister" and opening:  # na abertura o alvo resiste só com o atributo
            art, rank = None, None
        gate = sensing_on(u, ch) if art == "sensoriamento" else (True, None)
        if not gate[0]:  # o sensoriamento pelo dōjutsu fechado (rules/checks.json#senses.sensing_gate)
            art, rank = None, None
            gate_notes.append(gate[1])
        rb = R.attack_bonus(u, rank) if rank else 0
        sgb, sgn = sensing_bonus(u, ch) if side.get("art") == "sensoriamento" else (0, None)
        if sgb:  # o Modo Sábio sentindo chakra (rules/checks.json#senses)
            rb, _ = (int(rb) if rb != "narrative" else 0) + sgb, gate_notes.append(sgn)
        school, smech = _school(u, ch)
        cb = int((smech.get("contest_bonus") or {}).get(case, 0))  # Deus-Norte: +fintas/desarmes (SM §19)
        cat = (ch.get("profile") or {}).get("social_category") or "comum"
        tb = int((social.get(cat) or {}).get("training", 0)) if spec.get("training") else 0  # debate: o ofício soma
        sides.append({"who": who, "attr": a, "value": value, "mod": R.modifier(u, value) + (0 if rb == "narrative" else int(rb)) + cb + tb,
                      "art": art, "rank": rank, "note": f"{who}: {a} {value} → {R.modifier(u, value):+d}"
                      + (f" · {R.art_name(u, art, ch)} {rank} → {int(rb):+d}" if rank and rb != "narrative" else "")
                      + (f" · escola {school} {cb:+d} (rules/swordsmanship.json#schools)" if cb else "")
                      + (f" · ofício {cat} {tb:+d}" if tb else "")})
    me, other = sides
    scale = R.scale_resolution(u, me["rank"], other["rank"]) if me["rank"] and other["rank"] else "normal"
    if spec.get("rank") is None and not per_side:  # caso sem arte: a faixa do atributo é a escala (rules/attributes.json#task_bands)
        gap = R.band_index(u, me["value"]) - R.band_index(u, other["value"])
        far = int(u.rules("attributes")["task_bands"].get("casual_if_gap_at_least", 2))
        scale = "auto_success" if gap >= far else "disadvantage" if gap <= -far else "normal"
    prov = [f"disputa '{case}' ({spec.get('source')})", me["note"], other["note"], *gate_notes]
    if opening:
        scale = _favor_only(scale)
        prov.append(opening_note)
    scale, vs_pc = pc_always_rolls(c, actor, vs, scale)
    if vs_pc:
        prov.append(vs_pc)
    if scale != "normal":
        prov.append(f"escala: {me['attr']} {me['value']} vs {other['value']} em faixas → {scale} (rules/attributes.json#task_bands)"
                    if spec.get("rank") is None and not per_side else f"escala: {me['rank']} vs {other['rank']} → {scale} (rules/ranks.json#scale_resolution)")
    base = {"purpose": purpose or f"disputa {case}", "form": "disputa", "derived": True, "contest": case,
            **({"opening": opening.strip()} if opening else {})}
    if scale == "auto_success" and R.person_rolls(u) is not None:  # contra alguém o dado decide (rules/checks.json#person_rolls)
        scale = "normal"
        prov.append("contra alguém o dado decide: d20 contra d20 (rules/checks.json#person_rolls)")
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
    from .opt_in import crit_from  # a Sorte do PC também na disputa (rules/checks.json#critical_by_attribute)

    cf = crit_from(c, _who(c, actor, turn) if actor == c.meta.get("player_character") else None)
    degree = R.degree(u, mine["total"], dc, mine.pop("natural"), cf)
    if cf != 20:
        mine["crit_from"] = cf
    theirs.pop("natural")
    margin = mine["total"] - theirs["total"]
    mine.update({"vs": vs, "dc": dc, "dc_basis": f"CD {dc} = total de {vs} ({theirs['total']}) + 1: precisa superar (disputa '{case}')",
                 "degree": degree, "margin": margin})
    line = (f"🎲 disputa {case}: {actor} {mine['formula']} = [{', '.join(map(str, mine['dice']))}] = {mine['total']} × {vs} "
            f"{theirs['formula']} = [{', '.join(map(str, theirs['dice']))}] = {theirs['total']} → {DEGREE_PT[degree]} (margem {margin:+d})")
    out = {"line": line, "provenance": "⚙️ " + " · ".join(prov), "roll": mine, "opponent_roll": theirs}
    if spec.get("effect") and degree in ("success", "critical_success", "auto_success"):
        out["effect"] = f"🎯 {spec['effect']}"
    if margin == 0:
        out["tie"] = f"⚖️ empate: {spec['tie']}"
    elif spec.get("through_margin") is not None:
        out["tie"] = (f"⚡ margem {abs(margin)} ≥ {spec['through_margin']}: a técnica vencedora atravessa" if abs(margin) >= int(spec["through_margin"])
                      else f"⚖️ margem {abs(margin)} < {spec['through_margin']}: {spec['tie']}")
    if turn:
        attach_roll(c, turn, theirs)
        attach_roll(c, turn, mine)
    if spec.get("stun_margin") is not None and degree in ("success", "critical_success") and margin >= int(spec["stun_margin"]):
        out["stun"] = _stun(c, turn, actor, case, vs, margin, int(spec["stun_margin"]))
    return out


def mask_suspicions(c: Campaign, observer: str, pc: str) -> list[dict]:
    """O que o observador já desconfia da máscara do PC (knowledge com mask: true, sem retcon), a mais forte por último."""
    order = {"low": 0, "medium": 1, "high": 2}
    items = [it for it in c.load(f"knowledge/{observer}.json", {}).get("items") or []
             if isinstance(it, dict) and it.get("mask") and pc in (it.get("about") or []) and not it.get("retracted")]
    return sorted(items, key=lambda it: order.get(it.get("confidence", "high"), 2))


def run_mask_probe(c: Campaign, observer: str, pc: str, skill: str, *, turn: str | None = None, motive: str | None = None,
                   rng: Callable[[int], int] | None = None) -> dict:
    """Ver através da máscara (rules/checks.json#mask.probe; o autor, 2026-12-29): o PC resiste com a ficha verdadeira.
    A Intuição contra a Enganação é atributo puro e dá só a SUSPEITA (confidence low; o crítico ou a segunda suspeita, medium);
    a CERTEZA vem só da Percepção ativa contra a Supressão, a disputa sensing com os domínios dos dois lados (NSM §57-1 ③).
    As duas pedem motivo: uma suspeita gravada desse observador ou ``motive`` (o que ele viu). Com ``turn``, o que o observador
    passa a saber entra no turno proposto (knowledge_changes), e o apply grava."""
    rule = c.universe.rules("checks").get("mask") or {}
    real = c.character(pc)
    if not rule or not R.mask_of(real):
        raise EngineError("MASK_NONE", f"{pc} não está de máscara (conditions[id=mascara]; rules/checks.json#mask): sem nada a ver através, "
                                       f"é teste comum")
    if skill not in ("intuicao", "percepcao"):
        raise EngineError("BAD_ARGS", "--ve-mascara com --skill intuicao (contra a Enganação: a suspeita) ou percepcao (contra a "
                                      "Supressão: a certeza) (rules/checks.json#mask.probe)")
    had = mask_suspicions(c, observer, pc)
    if any(it.get("confidence") == "high" for it in had):
        raise EngineError("MASK_KNOWN", f"{observer} já sabe ({had[-1].get('id')}): não há o que ver através; ele age com o que sabe")
    if not had and not (motive or "").strip():
        raise EngineError("MASK_NO_MOTIVE", f"{observer} precisa de motivo para olhar através da máscara de {pc}: uma suspeita gravada "
                                            f"dele (a Intuição que passou) ou --motivo \"<o que ele viu que não bate>\" (rules/checks.json#mask.probe)")
    why = (motive or "").strip() or f"desconfia ({had[-1].get('id')})"
    name = ((real.get("profile") or {}).get("name")) or pc
    if skill == "intuicao":
        res = run_check(c, observer, None, f"vs:{pc}", skill="intuicao", turn=turn, rng=rng, probe=True,
                        purpose=f"ver através da máscara de {pc}: {why}")
        won = res["roll"]["degree"] in ("success", "critical_success", "auto_success")
        level = "medium" if won and (res["roll"]["degree"] == "critical_success" or had) else "low"
        item = {"belief": f"{name} parece mais do que mostra: algo nele não bate" if level == "low" else
                f"{name} esconde o que é: o que ele mostra é pouco perto do que tem", "about": [pc], "source": "deduced",
                "confidence": level, "mask": True}
    else:
        res = run_contest(c, pc, "sensing", observer, turn=turn, rng=rng, probe=observer,
                          purpose=f"ver através da máscara de {pc}: {why}")
        won = res["roll"]["degree"] in ("failure", "critical_failure")  # quem esconde perdeu: o observador sentiu
        item = {"belief": f"{name} esconde um chakra muito acima do que mostra", "about": [pc], "source": "witnessed",
                "confidence": "high", "mask": True}
    res["mask"] = (f"🎭 {observer} {'vê' if won else 'não vê'} através da máscara de {pc}: " +
                   (f"{'a suspeita' if item['confidence'] != 'high' else 'a certeza'} ({item['confidence']}): «{item['belief']}»"
                    if won else "nada que ele saiba dizer; o motivo fica, a máscara também") + " (rules/checks.json#mask.probe)")
    if won and turn:
        from .apply import turn_rel

        rel = turn_rel(c, turn)
        data = c.load_copy(rel)
        rid = (data.get("rolls") or [{}])[-1 if skill == "intuicao" else -2].get("id")  # a do observador (na disputa, a de antes)
        crit = skill == "intuicao" and res["roll"].get("degree") == "critical_success"  # o crítico deixa isto (rules/checks.json#crit_effect)
        data.setdefault("knowledge_changes", []).append({"holder": observer, "item": item,
                                                         "reason": f"{'critico:' if crit else 'roll:'}{rid} (rules/checks.json#mask.probe)"})
        c.write_now(rel, data)
        res["mask"] += " · gravado no turno (knowledge_changes); o apply grava, e o NPC age com isso (agents/npc.md)"
    elif won:
        res["mask"] += f" · sem --turn: know {observer} \"{item['belief']}\" --about {pc} --source {item['source']} --confidence {item['confidence']}"
    res["mask_item"] = item if won else None
    return res


def prev_applied_turn(c: Campaign, turn: str) -> list[str]:
    """[o último turno aplicado antes de ``turn``] (a rodada anterior), ou []."""
    from pathlib import PurePosixPath

    from .apply import turn_rel

    stem = PurePosixPath(turn_rel(c, turn)).stem
    older = (r for r in reversed(c.listdir("turns")) if PurePosixPath(r).stem < stem)
    return next(([r] for r in older if c.load(r, {}).get("status") == "applied"), [])


def _stun(c: Campaign, turn: str | None, actor: str, case: str, vs: str, margin: int, stun: int) -> str:
    """Disputa vencida com folga ≥ stun_margin: o alvo fica atordoado e perde a próxima ação (rules/checks.json#contests.<caso>.
    stun_margin; SWADE Test com raise). Trava: quem perdeu a ação por esta disputa na rodada anterior não perde de novo."""
    from .apply import turn_rel

    where = f"rules/checks.json#contests.{case}.stun_margin"
    file = f"entities/characters/{vs}.json"
    if not turn:
        return f"🌀 margem {margin} ≥ {stun}: {vs} atordoado, perde a próxima ação ({where}); com --turn o engine grava a condição"
    source = f"{case}:{actor}"
    if any(o.get("op") == "append" and o.get("file") == file and str(o.get("path")) == "conditions"
           and isinstance(o.get("value"), dict) and o["value"].get("id") == "atordoado" and str(o["value"].get("source", "")).startswith(f"{case}:")
           for rel in prev_applied_turn(c, turn) for o in c.load(rel, {}).get("state_changes", []) or []):
        return f"🌀 margem {margin} ≥ {stun}, mas {vs} já perdeu a ação pela {case} na rodada anterior: não fica atordoado de novo ({where})"
    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    data.setdefault("state_changes", []).append({"by": "rules", "op": "append", "file": file, "path": "conditions",
                                                 "value": {"id": "atordoado", "source": source}, "reason": source})
    c.write_now(rel, data)
    return (f"🌀 margem {margin} ≥ {stun}: {vs} atordoado, perde a próxima ação; no turno dela, op remove conditions[id=atordoado] "
            f"({where}; rules/combat.json#conditions.atordoado)")


MODE_PT = {"adv": " (vantagem)", "adv3": " (vantagem dupla)", "dis": " (desvantagem)"}
MODE_RULE = {"advantage": "vantagem", "disadvantage": "desvantagem", "normal": "normal", "falls": "cai sem dado"}


def _with_adv(mode: str, mech: dict | None = None) -> str:
    """Soma uma vantagem: não acumula, anula a desvantagem; advantage.dice 3 = vantagem dupla (3d20, o maior)."""
    if mech is not None and not mech.get("advantage"):  # a técnica de golpe sem vantagem (_style) não muda o dado
        return mode
    if mode == "dis":
        return "normal"
    double = mode == "adv3" or int(((mech or {}).get("advantage") or {}).get("dice", 2)) == 3
    return "adv3" if double else "adv"


def _with_dis(mode: str) -> str:
    return "normal" if mode in ("adv", "adv3") else "dis"


def _style(u, ch: dict, actor: str, tecnica: str) -> tuple[str, dict]:
    """Estilo declarado (--tecnica, --tecnica-alvo): técnica da ficha com mechanics.advantage; devolve a linha de procedência
    e a mecânica inteira (catálogo + ficha)."""
    tech = next((t for t in R.techniques(ch) if R.fold(t.get("name") or "") == R.fold(tecnica)), None)
    mech = R.technique_mechanics(u, tech) if tech else {}
    if not tech:  # o título ativo com vantagem vale como Estilo (Matador de Lobos contra fera; rules/system.json#titles)
        tech = next((t for t in ch.get("titles") or [] if isinstance(t, dict) and t.get("active")
                     and R.fold(t.get("name") or "") == R.fold(tecnica)), None)
        mech = dict((tech or {}).get("mechanics") or {})
    adv = mech.get("advantage")
    forge = ((u.optional_rules("system").get("skills") or {}).get("forge"))  # só o universo da forja (SL); o MT segue igual
    blow = [k for k in ("extra_damage_rank", "ignores_parry_below", "ignores_school_ac") if forge and mech.get(k)]
    if not isinstance(adv, dict) and tech and blow:  # o golpe sem vantagem: o dano ou a guarda que ele fura (rules/system.json#skills.forge)
        return (f"técnica {tech['name']}: {', '.join(f'{k} {mech[k]}' for k in blow)}"
                + (f"; limite: {mech['limit']}" if mech.get("limit") else "") + " (rules/swordsmanship.json#technique_mechanics)"), mech
    if not isinstance(adv, dict):
        raise EngineError("TECHNIQUE", f"{actor}: '{tecnica}' não é técnica da ficha com mechanics.advantage "
                                       f"(Estilo; rules/swordsmanship.json#technique_mechanics)")
    return (f"estilo {tech['name']}: vantagem{' dupla' if int(adv.get('dice', 2)) == 3 else ''} quando {adv.get('when')} "
            f"(contra-jogo: {adv.get('counter')}; o GM atesta a condição"
            + (f"; limite: {mech['limit']}" if mech.get("limit") else "") + "; rules/swordsmanship.json#technique_mechanics)"), mech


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


def learn_need(u: Universe, rank: str, mode: str) -> int | None:
    """Sucessos para aprender um jutsu de outro (rules/progression.json#training_clock.daily.learn): None = não se aprende."""
    learn = ((u.rules("progression")["training_clock"].get("daily") or {}).get("learn")) or {}
    return (learn.get("with_tutor" if mode == "tutor" else "without_tutor") or {}).get(rank)


def learn_successes(dice: list[int], mod: int, dc: int, mode: str) -> int:
    """Cada teste são dois d20: o tutor dá vantagem (o maior), a fonte sem tutor dá desvantagem (o menor); o 20 natural passa."""
    kept = [(max if mode == "tutor" else min)(dice[i], dice[i + 1]) for i in range(0, len(dice) - 1, 2)]
    return sum(1 for d in kept if d == 20 or d + mod >= dc)


def run_learn(c: Campaign, actor: str, art: str, days: int, jutsu: str, *, turn: str, tutor: str | None = None,
              fonte: str | None = None, clones: int = 0, rng: Callable[[int], int] | None = None) -> dict:
    """Aprender o jutsu de outro (leva 331, N2b; NARUTO RPG TM-27 com a decisão do autor de 2026-12-26, tabela X): custa
    tempo e fonte (tutor que o sabe, pergaminho ou demonstração lida); cada dia é um teste da arte, com vantagem com tutor e
    desvantagem sem; os clones dão um teste a mais por clone (técnica, nunca corpo); sem rank não se aprende por treino."""
    from .apply import turn_rel

    u = c.universe
    learn = (u.rules("progression")["training_clock"].get("daily") or {}).get("learn")
    if not learn:
        raise EngineError("BAD_ARGS", "este universo não aprende jutsu por tabela (rules/progression.json#training_clock.daily.learn)")
    rec = u.canon_get(jutsu) or next((r for r in u.canon().values() if r.get("type") == "technique"
                                      and R.fold(jutsu) in {R.fold(x) for x in [r.get("name") or ""] + list(r.get("aliases") or [])}), None)
    if not rec or rec.get("type") != "technique":
        raise EngineError("REF", f"jutsu '{jutsu}' fora do cânone (canon search): o jutsu próprio é criação (rules/progression.json#technique_creation)")
    rank, mode = rec.get("rank"), "tutor" if tutor else "fonte"
    need = learn_need(u, rank, mode)
    if need is None:
        raise EngineError("NOT_TRAINABLE", f"{rec['name']} é rank {rank}: {learn['unranked']}")
    ch = _who(c, actor, turn, probe=True)  # o treino é da ficha verdadeira, sem a máscara (rules/checks.json#mask.not_capped)
    if ch is None:
        raise EngineError("REF", f"ator inexistente: {actor}")
    ab = ch.get("abilities") or {}
    mine = ((ab.get("disciplines") or {}).get(art))
    if u.rank_index(mine) < u.rank_index(rank) - 1:
        raise EngineError("JUTSU_CEILING", f"{actor} tem {art}={mine or '—'}: aprende até um rank acima do domínio, e {rec['name']} é {rank} "
                                           f"({learn['ceiling']})")
    known = lambda who: {R.fold(t.get("name") or "") for t in (who.get("abilities") or {}).get("techniques") or [] if isinstance(t, dict)} \
        | {str(t.get("canon_ref")) for t in (who.get("abilities") or {}).get("techniques") or [] if isinstance(t, dict)}
    if rec["id"] in known(ch) or R.fold(rec["name"]) in known(ch):
        raise EngineError("BAD_ARGS", f"{actor} já sabe {rec['name']}")
    if tutor:
        t = _who(c, tutor, turn)
        if t is None:
            raise EngineError("REF", f"tutor inexistente: {tutor}")
        if rec["id"] not in known(t) and R.fold(rec["name"]) not in known(t):
            raise EngineError("TUTOR_RANK", f"{tutor} não sabe {rec['name']} (abilities.techniques): o tutor ensina o que sabe")
    elif fonte not in learn["sources"] + [m.get("learn_source") for m in (R.trait_mechanics(u, t) for t in (ch.get("abilities") or {}).get("traits") or []
                                                                           if isinstance(t, dict)) if m.get("learn_source")]:
        raise EngineError("JUTSU_NO_SOURCE", f"sem tutor, diga a fonte: --fonte {' ou '.join(learn['sources'])}, ou a de um traço "
                                             f"(mechanics.learn_source; TM-27: sem fonte não se aprende)")
    if clones:
        if not known(ch) & set(learn["clones"]["techniques"]):
            raise EngineError("BAD_ARGS", f"--clones pede {' ou '.join(learn['clones']['techniques'])} na ficha de {actor}")
    if int(days) < 1 or int(clones) < 0:
        raise EngineError("BAD_ARGS", "--weeks (os dias) positivo e --clones ≥ 0")
    mod, prov = R.training_mod(u, ch, art)
    dc = int(u.rules("progression")["training_clock"]["dc"])
    per_day = 1 + int(clones)
    total, records, dice = int(days) * per_day * 2, [], []
    for left in range(total, 0, -100):
        r = _engine_roll(c, f"{min(left, 100)}d20", f"treino:{art}:{rec['id']}", turn, actor, rng)
        r.pop("_natural")
        r["training"] = {"art": art, "dc": dc, "weekly_mod": mod, "from_day": c.today(),
                         "jutsu": {"id": rec["id"], "rank": rank, "mode": mode, "tests_per_day": per_day, **({"tutor": tutor} if tutor else {"fonte": fonte})}}
        records.append(r)
        dice += r["dice"]
    path = f"training.{art}.learning.{rec['id']}"
    before = (((ch.get("training") or {}).get(art) or {}).get("learning") or {}).get(rec["id"]) or {}
    raw = learn_successes(dice, mod, dc, mode)
    factor = R.training_yield(u, ch, c.today(), 1)[0][0]  # o fator de #multipliers (Crescimento, infância e alma do reencarnado)
    got, carry = R.daily_credit(raw * factor, float(before.get("sobra", 0)))
    new = {"name": rec["name"], "rank": rank, "successes": int(before.get("successes", 0)) + got, "needed": need, "mode": mode,
           **({"sobra": carry} if carry else {})}
    for r in records:
        attach_roll(c, turn, r)
    data = c.load_copy(turn_rel(c, turn))
    data.setdefault("state_changes", []).append({"by": "rules", "op": "set", "file": f"entities/characters/{actor}.json", "path": path,
                                                 "value": new, "reason": f"treino_jutsu:{art}"})
    c.write_now(turn_rel(c, turn), data)
    name = (ch.get("profile") or {}).get("name") or actor
    line = (f"🎲 treino {art} ({rec['name']}, {mode}{', ' + str(clones) + ' clones' if clones else ''}): {total}d20 em pares, "
            f"{'o maior' if mode == 'tutor' else 'o menor'} de cada par {mod:+d} vs CD {dc} → {raw} sucesso(s)" + (f" × {factor:g} = {got}" if factor != 1 else "") + "\n"
            f"🏋️ {name} aprende {rec['name']} ({rank}): {new['successes']}/{need} sucessos"
            f"\n⚙️ {prov} · {rec['name']} rank {rank} (canon {rec['id']}) · {mode}: {need} sucessos "
            f"(rules/progression.json#training_clock.daily.learn)")
    if clones:
        line += f"\n🌀 {learn['clones']['rule']}"
    if new["successes"] >= need:
        line += (f"\n🎯 aprendido: append abilities.techniques {{name: '{rec['name']}', canon_ref: '{rec['id']}', rank: '{rank}', "
                 f"source: 'treino:{art}'}} no mesmo turno")
    return {"line": line, "learning": new, "rolls": records}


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
    art = R.art_key(u, art)
    known = {d for g in u.rules("magic")["disciplines"].values() if isinstance(g, list) for d in g}
    steps = (u.rules("magic").get("control") or {}).get("steps") or []
    if art != "espada" and art not in known and not (art == "controle" and steps):
        raise EngineError("BAD_ART", f"arte de treino: espada{', controle' if steps else ''} ou disciplina de rules/magic.json#disciplines, não '{art}'")
    ch = _who(c, actor, turn, probe=True)  # o treino é da ficha verdadeira, sem a máscara (rules/checks.json#mask.not_capped)
    if ch is None:
        raise EngineError("REF", f"ator inexistente: {actor}")
    if tutor:  # tutor ensina o rank que já tem (rules/progression.json#multipliers.tutor, #tutor.tutor_rank)
        t = _who(c, tutor, turn)
        if t is None:
            raise EngineError("REF", f"tutor inexistente: {tutor}")
        rank_in = [((x.get("abilities") or {}).get("sword") or {}).get("rank") if art == "espada"
                   else ((x.get("abilities") or {}).get("disciplines") or {}).get(art) for x in (t, ch)]
        if u.rank_index(rank_in[0]) <= u.rank_index(rank_in[1]):
            raise EngineError("TUTOR_RANK", f"{tutor} não tem {R.art_name(u, art, t)} acima de {rank_in[1] or 'nenhum rank'} de {actor} — "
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
    unit, per = R.training_unit(u)
    factors, ynotes = R.training_yield(u, ch, c.today() + unit * done, int(weeks), tutor=bool(tutor))
    records, dice = [], []
    for left in range(int(weeks), 0, -100):  # dice.roll aceita até 100 dados por expressão
        rec = _engine_roll(c, f"{min(left, 100)}d20", f"treino:{art}", turn, actor, rng)
        rec.pop("_natural")
        rec["training"] = {"art": art, "dc": dc, "weekly_mod": mod, "from_day": c.today() + unit * (done + len(dice))}
        if tutor:
            rec["training"]["tutor"] = tutor
        records.append(rec)
        dice += rec["dice"]
    new = R.training_advance(u, clock, dice, mod, factors)
    hours = int(((doc.get("training") or {}).get(art) or {}).get("hours") or 0)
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
    # a linha 🎲 leva o total do registro, como a auditoria pede; o 🏋️ é prosa e vai com o nome
    span = "dia" if unit == 1 else "semana"
    rolled = "\n".join(f"🎲 treino {R.art_name(u, art, ch)}: {r['formula']} = {r['total']} {r['dice']}, cada {span} {mod:+d} vs CD {dc} → "
                       + ", ".join(str(d + mod) for d in r["dice"]) for r in records)
    medios = f", médios {new['medios']}" if "medios" in new else ""
    line = (f"{rolled}\n🏋️ {(ch.get('profile') or {}).get('name') or actor} treina {R.art_name(u, art, ch)} por {weeks} {span}(s) → progresso {new['progress']}, "
            f"marcos {new['marcos']} ({gained:+d}), pendentes {new['pendentes']}{medios}\n⚙️ {prov} (ficha {actor}; rules/progression.json#training_clock)")
    daily = R.training_daily(u, c.meta.get("config") or {}, doc)
    if daily and new.get("medios") and art == "controle":
        order = list(u.rules("magic")["control"]["multipliers"])
        now = ((doc.get("stats") or {}).get("mana") or {}).get("control")
        nxt = next((st for st in steps if now in order and st["control"] in order and order.index(st["control"]) > order.index(now)), None)
        line += (f"\n🎯 médio pendente em controle: " + (f"o próximo degrau é {nxt['exercise']} → set stats.mana.control "
                 f"{nxt['control']} (reason 'treino_medio:controle')" if nxt else f"controle {now}: a escada acabou (acima, o estoque "
                 f"e o marco: rules/magic.json#control.beyond)") + f", e inc {path}.medios −1 no mesmo turno")
    elif daily and new.get("medios"):
        line += (f"\n🎯 médio pendente: o domínio em {art} sobe um degrau até {daily['medium_domain_max']} (reason "
                 f"'treino_medio:{art}'), ou +1 atributo de {daily['minor_attribute_max'] + 1} a {daily['medium_attribute_max']} com "
                 f"a fonte (reason 'treino_medio:{art}:<{'|'.join(daily['medium_sources'])}>:<qual>'), e inc {path}.medios −1 "
                 f"no mesmo turno")
    if new["pendentes"] and art != "controle":  # o sucesso em controle só conta para o degrau, nunca dá atributo
        cap = f" até {daily['minor_attribute_max']}" if daily else ""
        tech = "" if (daily or {}).get("learn") else f" ou técnica nova com source 'treino:{art}'"  # o jutsu de outro vai por --jutsu
        line += (f"\n🎯 marco pendente: +1 atributo{cap} (reason 'treino:{art}'){tech}, "
                 f"e inc {path}.pendentes −1 no mesmo turno")
    return {"line": line, "clock": new, "gained": gained, "rolls": records}


def attach_roll(c: Campaign, turn: str, record: dict) -> str:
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
    return record["id"]


def place_adults(c: Campaign, lid: str) -> tuple[int, int] | None:
    """(população, adultos) do local: population ou cadastro.populacao × adult_share (rules/social.json#recruitment_call)."""
    loc = c.location(lid) or {}
    pop = loc.get("population") or ((loc.get("cadastro") or {}).get("populacao") if isinstance(loc.get("cadastro"), dict) else None)
    if not isinstance(pop, (int, float)) or pop <= 0:
        return None
    return int(pop), int(pop * float(c.universe.rules("social")["recruitment_call"]["adult_share"]))


def crowd_floor(c: Campaign, expr: str, why: str) -> None:
    """O dado de multidão na escala da população (achado dante T000246, T000251: 1d6 numa praça de 2.100): o --why que cita
    um lugar com população pelo nome e o teto do dado abaixo de floor_pct% dos adultos dele é recusado (CROWD_SCALE)."""
    count, sides, mod = dice_mod.parse(expr)
    text = R.fold(why)
    best = None
    for rel in c.listdir("world/locations"):
        loc = c.load(rel) or {}
        name = R.fold(loc.get("name") or "")
        if len(name) >= 3 and re.search(rf"\b{re.escape(name)}\b", text) and (got := place_adults(c, loc.get("id"))):
            best = max(best or (0, 0, ""), (got[1], got[0], loc.get("name")))
    if best is None:
        return
    rule = c.universe.rules("social")["recruitment_call"]
    floor = best[0] * float(rule["floor_pct"]) / 100
    if count * sides + mod < floor:
        raise EngineError("CROWD_SCALE", f"{expr} tem teto {count * sides + mod}, e {best[2]} tem {best[1]} moradores (~{best[0]} adultos): "
                                         f"a resposta de multidão rola na escala dela, engine crowd --local … --pede … "
                                         f"(rules/social.json#recruitment_call)")


def run_crowd(c: Campaign, lid: str, ask: str, *, incentive: str | None = None, reach: str | None = None, who: str | None = None,
              turn: str | None = None, why: str = "", rng: Callable[[int], int] | None = None) -> dict:
    """Quantos respondem ao chamado (rules/social.json#recruitment_call; decisão do autor, 2026-11-09): os adultos do lugar,
    limitados pela faixa do alcance, × (o % do que se pede + 1d10% de incentivo + o mod de CAR de quem chama)."""
    rule = c.universe.rules("social")["recruitment_call"]
    if ask not in rule["response_pct"]:
        raise EngineError("BAD_ARGS", f"--pede: {', '.join(rule['response_pct'])}")
    got = place_adults(c, lid)
    cap = rule["reach"].get(reach) if reach else None
    if reach and not isinstance(cap, int):
        raise EngineError("BAD_ARGS", f"--alcance: {', '.join(k for k, v in rule['reach'].items() if isinstance(v, int))} (sem ele, os "
                                      f"adultos do lugar)")
    if got is None and cap is None:
        raise EngineError("CROWD_NO_POPULATION", f"{lid} sem population nem cadastro.populacao: grave a população do lugar ou passe "
                                                 f"--alcance (rules/social.json#recruitment_call.reach)")
    adults = got[1] if got else cap
    pool = min(adults, cap) if cap is not None else adults
    who = who or c.meta.get("player_character")
    car = R.effective_attribute(c.universe, c.character(who), "CAR")[0] if c.character(who) else 10
    car_mod = R.modifier(c.universe, car)
    pct = int(rule["response_pct"][ask]) + car_mod
    parts = [f"{ask} {rule['response_pct'][ask]}%", f"CAR {car} ({car_mod:+d}%)"]
    line = ""
    if incentive:
        res = run_roll(c, "1d10", purpose=f"incentivo do chamado em {lid}: {incentive}", turn=turn, rng=rng,
                       why=f"rules/social.json#recruitment_call.inducement_pct (1 a 10%): {incentive}", floor=False)
        pct += res["roll"]["total"]
        parts.append(f"incentivo {res['roll']['total']}%")
        line = res["line"] + "\n"
    pct = max(0, pct)
    n = pool * pct // 100
    whose = f"{got[1]} adultos de {got[0]}" if got else "o alcance"
    line += (f"👥 {lid}: {n} respondem ao chamado ({pct}% de {pool}: {' + '.join(parts)}; {whose}"
             + (f", alcance {reach} {cap}" if cap is not None else "") + ")"
             + f"\n⚙️ rules/social.json#recruitment_call{'; ' + why if why else ''}")
    return {"line": line, "count": n, "pct": pct, "pool": pool, "adults": got[1] if got else None, "population": got[0] if got else None}


def run_roll(c: Campaign | None, expr: str, *, mode: str = "normal", purpose: str = "", turn: str | None = None,
             rng: Callable[[int], int] | None = None, use_pool: bool = False, why: str = "", floor: bool = True) -> dict:
    if c is not None and why and floor:
        crowd_floor(c, expr, why)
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
    if why:  # a base da faixa: o que está gravado e por que esse tamanho de dado (ROLL_RANGE_UNSOURCED)
        record["why"] = why
    from . import opt_in

    mine = c is not None and opt_in.pc_roll_purpose(c, purpose)
    if mine:  # o drop do Sistema é dado do PC (rules/checks.json#luck.uses.drop): a Sorte o rerrola
        record["actor"] = c.meta.get("player_character")
    if c is not None and source == "engine":
        log = dice_mod.append_log(c.root, {**{k: record[k] for k in ("mode", "dice", "kept", "modifier", "total", "source", "purpose")},
                                           "expr": res["expr"], "turn": turn})
        record["log_id"] = log["id"]
    line = f"🎲 {res['expr']} = [{', '.join(map(str, res['dice']))}]{res['modifier']:+d} = {res['total']}" if res["modifier"] else \
        f"🎲 {res['expr']} = [{', '.join(map(str, res['dice']))}] = {res['total']}"
    if why:
        line += f"\n⚙️ faixa: {why}"
    out = {"line": line, "roll": record}
    rid = attach_roll(c, turn, record) if turn and c is not None else None
    if mine and (hint := opt_in.reroll_hint(c, turn, rid)):
        out["line"] += "\n" + hint
    return out
