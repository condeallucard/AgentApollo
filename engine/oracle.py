"""Oráculo e mistério: pergunta factual com probabilidade fixada antes, o porquê gravado, e o quadro do fio
(gm/oracle.md, rules/checks.json#oracle). Saiu de checks.py (leva 53).
"""

from __future__ import annotations

import re
from typing import Callable

from . import dice as dice_mod
from . import rules as R
from .campaign import Campaign
from .errors import EngineError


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


def pc_minor(c: Campaign) -> str | None:
    """Por que o PC não entra em desejo, romance nem escada do gosto (idade abaixo da adulta, corpo, raça), ou None
    (policies/content.md; shaka_tenshinkage T000006: o PC de 17 anos teve a Hinata em --motive desejo e o 💗)."""
    pc = c.character(c.meta.get("player_character") or "")
    if not pc:
        return None
    ok, why = R.romance_eligible(c.universe, pc, c.age_of(pc))
    return None if ok else why


def pc_desire(c: Campaign) -> dict | None:
    """profile.desire do PC (rules/social.json#pc_desire), ou None; None também com o PC fora do romance (pc_minor)."""
    d = ((c.character(c.meta.get("player_character") or "") or {}).get("profile") or {}).get("desire")
    return d if isinstance(d, dict) and not pc_minor(c) else None


def taste_cues(c: Campaign) -> tuple:
    """(profile.desire.taste_words, palavras do nome do PC) para o ORACLE_IS_DESIRE (R.asks_pc_taste)."""
    pc = c.character(c.meta.get("player_character") or "") or {}
    return ((pc_desire(c) or {}).get("taste_words") or [], set(R.fold((pc.get("profile") or {}).get("name") or "").split()))


def sheet_rule(c: Campaign) -> dict:
    return c.universe.rules("social").get("npc_sheet") or {}


def new_sheet(ch: dict) -> bool:
    """A ficha nova da pessoa (rules/social.json#npc_sheet): profile.sheet curta ou inteira."""
    return isinstance(ch, dict) and (ch.get("profile") or {}).get("sheet") in ("curta", "inteira")


def intimate_allowed(c: Campaign, ch: dict) -> bool:
    """O íntimo da ficha só em adulta de corpo adulto, de raça sem aparência infantil, fora do parentesco próximo do PC."""
    return R.romance_eligible(c.universe, ch, c.age_of(ch))[0] and not R.kin_of_pc(c.universe, ch)


def _grade(z: float, share: list) -> int:
    from statistics import NormalDist

    p, acc = NormalDist().cdf(z) * 100, 0
    for i, n in enumerate(share):
        acc += n
        if p <= acc:
            return i
    return len(share) - 1


def body_scale_roll(c: Campaign, npc: str, ch: dict, rng: Callable[[int], int] | None = None, draw: bool = True) -> dict | None:
    """As marcas do corpo pelo povo (rules/social.json#npc_sheet.body_scale): 1d100 do corpo cheio e 1d100 por região, no
    dice/log; a segunda chamada devolve o mesmo registro. None: não rola (canônica, quem não é adulta, sexo sem regiões)."""
    from statistics import NormalDist

    rule = sheet_rule(c).get("body_scale") or {}
    regions = (rule.get("by_sex") or {}).get((ch.get("profile") or {}).get("sex"))
    if not rule or not regions or (c.universe.race((ch.get("profile") or {}).get("race", "")) or {}).get("body_scale", True) is False \
            or ch.get("kind") != "npc" or ch.get("canon_ref") or ch.get("stub") or ch.get("monster") is not None \
            or not R.romance_eligible(c.universe, ch, c.age_of(ch))[0]:
        return None
    done = next((r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "body_scale" and r.get("npc") == npc), None)
    if done or not draw:
        return done or {}
    z = lambda d: NormalDist().inv_cdf((d - 0.5) / 100)
    full = dice_mod.roll("1d100", rng=rng)["total"]
    load, waist = float(rule["load"]), rule["waist"]
    rolls, marks = {"corpo_cheio": full}, {}
    for region in regions:
        d = rolls[region] = dice_mod.roll("1d100", rng=rng)["total"]
        marks[region] = rule["grades"][_grade(load * z(full) + (1 - load ** 2) ** 0.5 * z(d), rule["share"])]
    d = rolls["cintura"] = dice_mod.roll("1d100", rng=rng)["total"]
    wl = float(waist["load"])
    marks["cintura"] = waist["grades"][_grade(wl * z(full) + (1 - wl ** 2) ** 0.5 * z(d), waist["share"])]
    return dice_mod.append_log(c.root, {"kind": "body_scale", "npc": npc, "expr": "1d100", "rolls": rolls, "marks": marks})


def skin_mark_roll(c: Campaign, npc: str, ch: dict, rng: Callable[[int], int] | None = None, draw: bool = True) -> dict | None:
    """A marca de pele à vista (rules/social.json#npc_sheet.skin_mark): 1d100 até share, e o tipo por um segundo dado; no
    dice/log, a segunda chamada devolve o mesmo registro. None: não rola (canônica, esboço, monstro, sem a regra)."""
    rule = sheet_rule(c).get("skin_mark") or {}
    if not rule or ch.get("kind") != "npc" or ch.get("canon_ref") or ch.get("stub") or ch.get("monster") is not None:
        return None
    done = next((r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "skin_mark" and r.get("npc") == npc), None)
    if done or not draw:
        return done or {}
    value, kinds = dice_mod.roll("1d100", rng=rng)["total"], rule["kinds"]
    kind = kinds[dice_mod.roll(f"1d{len(kinds)}", rng=rng)["total"] - 1] if value <= int(rule["share"]) else None
    return dice_mod.append_log(c.root, {"kind": "skin_mark", "npc": npc, "expr": "1d100", "total": value, "share": rule["share"],
                                        "mark": kind})


def ladder_start_roll(c: Campaign, npc: str, ch: dict, rng: Callable[[int], int] | None = None, draw: bool = True,
                      redo: bool = False) -> dict | None:
    """O degrau em que ela começa na escada pelo PC (rules/social.json#npc_sheet.ladder.start): a linha é quantos traços do PC
    o gosto dela pega (profile.with_pc.bate, 0, 1 ou 2+), a coluna é a faixa do CAR dele no universo. None: não rola.
    Sem os draws do PC não rola (DRAWS_MISSING; Naruto-05: o rework rolava todas com bate 0). redo: o dado velho, de antes
    dos draws, rola de novo, e vale o maior dos dois degraus (a escada só sobe)."""
    desire, pc = pc_desire(c), c.meta.get("player_character")
    if not desire or ch.get("kind") != "npc" or ch.get("stub") or ch.get("monster") is not None or ch.get("status") == "dead" \
            or (ch.get("profile") or {}).get("sex") not in (desire.get("attracted_to") or []) or not intimate_allowed(c, ch):
        return None
    done = ([r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "ladder" and r.get("npc") == npc] or [None])[-1]
    if not draw or (done and ("draws" in done or not redo)):
        return done or {}
    draws = [str(d) for d in desire.get("draws") or [] if str(d).strip()]
    if len(draws) < 2:
        raise EngineError("DRAWS_MISSING", f"o PC não tem profile.desire.draws (2–5 traços dele que atraem, nas palavras do "
                                           f"jogador): pergunte ao jogador e grave-os antes da ficha de {npc}, que rola o degrau "
                                           f"pelo gosto dela (rules/social.json#pc_desire.draws)")
    start = sheet_rule(c)["ladder"]["start"]
    bate = min(2, len(((ch.get("profile") or {}).get("with_pc") or {}).get("bate") or []))
    car = R.effective_attribute(c.universe, c.character(pc), "CAR")[0]
    band = min(R.band_index(c.universe, car), len(start["curiosa"]) - 1)
    top = int(start["quer_ou_mais"][str(bate)][band])
    muito = max(1, round(top * float(start["quer_muito_share"][band])))
    cur = top + int(start["curiosa"][band])
    nota = min(cur + int(start["nota"][band]), 100 - int(start["nem_nota_min"]))
    value = dice_mod.roll("1d100", rng=rng)["total"]
    step = "quer_muito" if value <= muito else "quer" if value <= top else "curiosa" if value <= cur else \
        "nota" if value <= nota else "nem_nota"
    steps = sheet_rule(c)["ladder"]["steps"]
    floor = (start.get("floor_by_car") or {}).get("step") if car >= int((start.get("floor_by_car") or {}).get("min") or 10 ** 9) else None
    rolled, step = step, max([step] + ([floor] if floor else []) + ([done["step"]] if done else []), key=steps.index)
    return dice_mod.append_log(c.root, {"kind": "ladder", "npc": npc, "expr": "1d100", "car": car, "band": band, "bate": bate,
                                        "draws": len(draws), "cuts": [muito, top, cur, nota], "total": value, "rolled": rolled,
                                        "step": step, **({"redo_of": done["step"]} if done else {})})


def obsessed(c: Campaign, npc: str) -> bool:
    """A obcecada é a do degrau quer_muito (rules/social.json#npc_sheet.ladder; leva 355: o dado velho do interesse saiu, e as 7
    obcecadas das mesas eram as 7 de quer_muito)."""
    return (((c.character(npc) or {}).get("profile") or {}).get("with_pc") or {}).get("degrau") == "quer_muito"


def intimate_history(c: Campaign, npc: str) -> bool:
    """Já teve cena íntima gravada: content_participants de turno aplicado com intimidade ou sexual (recado nº 38 D9)."""
    for rel in c.listdir("turns"):
        t = c.load(rel)
        if t.get("status") == "applied" and npc in (t.get("content_participants") or []) \
                and set(t.get("content_flags") or []) & {"intimidade", "sexual"}:
            return True
    return False


def grammatical_gender(prof: dict) -> str | None:
    """m ou f: o profile.sex, ou o profile.grammatical_gender de quem não é m nem f (Pernida); None sem nenhum dos dois."""
    sex, gram = prof.get("sex"), prof.get("grammatical_gender")
    return sex if sex in ("m", "f") else gram if gram in ("m", "f") else None


def demography_at(c: Campaign, lid: str | None) -> str | None:
    """O primeiro local da cadeia com pesos em rules/races.json#demography.weights, ou None."""
    weights = (c.universe.rules("races").get("demography") or {}).get("weights") or {}
    return next((x for x in c.location_chain(lid) if x in weights), None)


def common_race(c: Campaign, lid: str | None) -> str | None:
    """A raça de maior peso na demografia do lugar: a da rua, que a prosa pode não nomear (decisão do autor, 2026-11-03)."""
    where = demography_at(c, lid)
    weights = c.universe.rules("races")["demography"]["weights"][where] if where else {}
    return max(weights, key=lambda r: int(weights[r])) if weights else None


def race_table(c: Campaign, lid: str | None, filters: list[str]) -> tuple[str, list[tuple[str, int]]]:
    """Os pesos da demografia do primeiro local da cadeia que os tem, com os filtros (rules/races.json#demography; recado nº
    19 do Designer): os de `filters` tiram as raças listadas, e 'adulta' tira as de aparência infantil."""
    demo = c.universe.rules("races").get("demography") or {}
    weights = demo.get("weights") or {}
    where = demography_at(c, lid)
    if where is None:
        raise EngineError("RACE_NO_DEMOGRAPHY", f"{lid or 'sem local'}: nenhum local da cadeia tem pesos em rules/races.json#demography "
                                                f"({', '.join(weights)}): passe profile.race concreto")
    drop = {r for f in filters for r in (demo.get("filters") or {}).get(f, [])}
    return where, [(r, int(w)) for r, w in weights[where].items() if r not in drop and int(w) > 0
                   and not ("adulta" in filters and (c.universe.race(r) or {}).get("childlike_appearance"))]


def race_pick(rows: list[tuple[str, int]], value: int) -> str:
    """A raça da face `value` (1..soma dos pesos)."""
    for race, weight in rows:
        value -= weight
        if value <= 0:
            return race
    raise EngineError("RACE_NO_DEMOGRAPHY", "face do dado acima da soma dos pesos")


def race_roll(c: Campaign, npc: str, lid: str | None, filters: list[str], rng: Callable[[int], int] | None = None) -> dict:
    """A raça do NPC novo pelo dado do engine (rules/races.json#demography), no dice/log; o mesmo lote refeito devolve o
    mesmo registro, como o dado do desejo."""
    where, rows = race_table(c, lid, filters)
    done = next((r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "race" and r.get("npc") == npc
                 and r.get("where") == where and r.get("filters") == filters), None)
    if done:
        return done
    total = sum(w for _, w in rows)
    value = dice_mod.roll(f"1d{total}", rng=rng)["total"]
    return dice_mod.append_log(c.root, {"kind": "race", "npc": npc, "expr": f"1d{total}", "where": where, "filters": filters,
                                        "total": value, "answer": race_pick(rows, value)})


def _covered(c: Campaign, question: str, turn: str | None) -> tuple[str, str] | None:
    """Se a notícia já tem faixa rolada no turno, quem a faixa cobre já sabe (rules/checks.json#oracle.reach_covers;
    DEV-20261218-SL-93: a Globo fora do plantão com o alcance em global)."""
    rule = R.oracle_rules(c.universe).get("reach_covers")
    if not rule or not turn or not re.search(rule["words"], question or "", re.I) or re.search(rule["not_about"], question or "", re.I):
        return None
    from .apply import turn_rel

    band = next((r["reach"]["band"] for r in reversed(c.load(turn_rel(c, turn), {}).get("rolls") or [])
                 if r.get("reach") and r["reach"].get("band") in rule["bands"]), None)
    return ("ORACLE_COVERED", f"o alcance já saiu {band} neste turno: {rule['rule']} (rules/checks.json#oracle.reach_covers)") if band else None


def run_oracle(c: Campaign, likelihood: str, question: str, *, why: str | None = None, turn: str | None = None,
               rng: Callable[[int], int] | None = None, seen: bool = False, thread: str | None = None,
               serves: str | None = None, fame: str | None = None) -> dict:
    """Fato do mundo que o estado não responde (gm/oracle.md). Recusa ANTES de rolar: sem dado gasto nem log. Com ``fame``
    (a chave do FAME_DRAW), a chance é a da fama, calculada aqui: o GM não escolhe faixa (rules/social.json#fame.draw)."""
    u = c.universe
    if fame and likelihood:
        raise EngineError("ORACLE_FAME", "--fame já dá a chance: tire o --likelihood")
    if fame:
        from .world import fame_draw_lookup

        likelihood, chance = "fama", fame_draw_lookup(c, fame)[1]
    else:
        chance = R.oracle_chance(u, likelihood or "")
    misuse = R.oracle_misuse(u, question, why, R.oracle_names(u, c.characters()), taste_cues(c))
    if misuse is None:
        from .opt_in import interview_misuse

        misuse = interview_misuse(c, likelihood or "", why)
    if misuse is None:
        misuse = _covered(c, question, turn)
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
    if fame:
        record["fame"] = fame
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
