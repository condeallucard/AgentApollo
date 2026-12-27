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


def pc_desire(c: Campaign) -> dict | None:
    """profile.desire do PC (rules/social.json#pc_desire), ou None."""
    d = ((c.character(c.meta.get("player_character") or "") or {}).get("profile") or {}).get("desire")
    return d if isinstance(d, dict) else None


def taste_cues(c: Campaign) -> tuple:
    """(profile.desire.taste_words, palavras do nome do PC) para o ORACLE_IS_DESIRE (R.asks_pc_taste)."""
    pc = c.character(c.meta.get("player_character") or "") or {}
    return ((pc_desire(c) or {}).get("taste_words") or [], set(R.fold((pc.get("profile") or {}).get("name") or "").split()))


def desire_roll(c: Campaign, npc: str, ch: dict, rng: Callable[[int], int] | None = None, draw: bool = True) -> dict | None:
    """O corpo do gosto do PC numa NPC nova (rules/social.json#pc_desire; recado nº 18 do Designer): o dado é do engine e
    fica no dice/log; a segunda chamada devolve o mesmo registro, então refazer o lote não rola de novo. None: não rola;
    {}: rolaria e ainda não rolou (draw=False, o apply só confere: tudo ou nada)."""
    desire = pc_desire(c)
    if not desire or new_sheet(ch) or ch.get("kind") != "npc" or (ch.get("profile") or {}).get("sex") not in (desire.get("attracted_to") or []) \
            or not R.romance_eligible(c.universe, ch, c.age_of(ch))[0] or R.kin_of_pc(c.universe, ch):
        return None
    done = next((r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "desire" and r.get("npc") == npc), None)
    if done or not draw:
        return done or {}
    chances = c.universe.rules("social")["pc_desire"]["chance"]
    likelihood = chances.get(ch["profile"].get("race"), chances["default"])
    chance = R.oracle_chance(c.universe, likelihood)
    value = dice_mod.roll("1d100", rng=rng)["total"]
    return dice_mod.append_log(c.root, {"kind": "desire", "npc": npc, "expr": "1d100", "likelihood": likelihood, "chance": chance,
                                        "total": value, "answer": R.oracle_answer(c.universe, chance, value)})


def interest_unmarked(c: Campaign, npc: str) -> bool:
    """A ficha antiga rola sem o desejo pelo PC já mostrado (rules/social.json#npc_interest): nenhuma aresta com romance,
    nunca em content_participants de turno aplicado. O vínculo e o wants não barram mais (decisão do autor, 2026-11-11: na
    dante, 11 adultas de vínculo antigo nunca rolavam)."""
    pc = c.meta.get("player_character")
    mine = [e for e in (c.load(f"relationships/{npc}.json", {}) or {}).get("edges", []) or [] if e.get("to") == pc]
    back = [e for e in (c.load(f"relationships/{pc}.json", {}) or {}).get("edges", []) or [] if e.get("to") == npc]
    if any(e.get("romance") for e in mine + back):
        return False
    return not any(npc in (c.load(rel).get("content_participants") or []) for rel in c.listdir("turns")
                   if c.load(rel).get("status") == "applied")


def interest_roll(c: Campaign, npc: str, ch: dict, rng: Callable[[int], int] | None = None, draw: bool = True,
                  new: bool = False) -> dict | None:
    """O interesse da NPC pelo PC pelo CAR efetivo dele (rules/social.json#npc_interest; recado nº 35 do Designer). Como o
    desire_roll: o dado é do engine, no dice/log. None: não rola; {}: rolaria e não rolou (draw=False). ``new``: a ficha
    nasce no turno. Rola de novo quando o vínculo com o PC passa do que tinha no último dado, até o 'quer'; a leitura nunca
    desce (decisão do autor, 2026-11-11: «não descer sem motivo»); a atitude que sobe numa revisão também rola (leva 149). O
    registro guarda o vínculo e o turno do dado (rolled_in: o campo turn é o do ROLL_HIDDEN)."""
    from .turns import next_turn_id
    from .world import attitude_rose_since, bond_with_pc

    desire, pc = pc_desire(c), c.meta.get("player_character")
    if not desire or new_sheet(ch) or ch.get("kind") != "npc" or ch.get("stub") or ch.get("monster") is not None or ch.get("status") == "dead" \
            or (ch.get("profile") or {}).get("sex") not in (desire.get("attracted_to") or []) \
            or not R.romance_eligible(c.universe, ch, c.age_of(ch))[0] or R.kin_of_pc(c.universe, ch):
        return None
    rule = c.universe.rules("social")["npc_interest"]
    order = list(rule["meaning"])[::-1]  # do nem_nota ao quer: a ordem da regra
    done = [r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "interest" and r.get("npc") == npc]
    last, bond = (done[-1] if done else None), bond_with_pc(c, npc) or 0
    sheet = (ch.get("profile") or {}).get("pc_interest")
    if last:  # o piso é o maior entre o dado e a ficha: a troca do autor também não desce (a Nora da don_asura)
        floor = max(last["reading"], sheet, key=lambda r: order.index(r) if r in order else -1)
        last = {**last, "reading": floor} if floor != last["reading"] else last
        # shortcut: o dado de antes da leva 135 não guardou o vínculo; conta como 1 (a primeira subida, para 2, rola de novo)
        # a atitude que subiu numa revisão depois do dado também rola (rules/social.json#attitude_review, leva 149)
        if floor == order[-1] or (bond <= int(last.get("bond", 1)) and not attitude_rose_since(c, npc, last.get("rolled_in"))):
            return last
    elif not new and ((ch.get("profile") or {}).get("pc_interest") or not interest_unmarked(c, npc)):
        return None
    if not draw:
        return {}
    car = R.effective_attribute(c.universe, c.character(pc), "CAR")[0]
    band = [b for b in rule["chance"] if car >= int(b["min"])][-1]
    chance, frac = R.oracle_chance(c.universe, band["likelihood"]), band.get("exceptional_fraction")
    value = dice_mod.roll("1d100", rng=rng)["total"]
    answer = R.oracle_answer(c.universe, chance, value, frac)
    rolled = rule["reading"][answer]
    reading = max(rolled, last["reading"], key=order.index) if last else rolled
    why, draws = {}, [str(d) for d in desire.get("draws") or [] if str(d).strip()]  # o porquê (#npc_interest.draws, leva 246)
    if reading in ("quer", "segura") and not obsession_roll(c, {"answer": answer, "total": value, "chance": chance}):
        if last and last.get("draw"):  # o traço sorteado fica nos dados seguintes
            why = {"draw": last["draw"]}
        elif draws:
            i = (dice_mod.roll(f"1d{len(draws)}", rng=rng)["total"] - 1) % len(draws)
            why = {"draw": draws[i], "draw_expr": f"1d{len(draws)} → {i + 1}"}
    return dice_mod.append_log(c.root, {"kind": "interest", "npc": npc, "expr": "1d100", "car": car, "likelihood": band["likelihood"],
                                        "chance": chance, "exceptional_fraction": frac, "total": value, "answer": answer,
                                        "rolled": rolled, "reading": reading, "bond": bond, "rolled_in": next_turn_id(c), **why,
                                        **({"before": last["reading"], "by": "vínculo" if bond > int(last.get("bond", 1)) else "atitude"}
                                           if last else {})})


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


def ladder_start_roll(c: Campaign, npc: str, ch: dict, rng: Callable[[int], int] | None = None, draw: bool = True) -> dict | None:
    """O degrau em que ela começa na escada pelo PC (rules/social.json#npc_sheet.ladder.start): a linha é quantos traços do PC
    o gosto dela pega (profile.with_pc.bate, 0, 1 ou 2+), a coluna é a faixa do CAR dele no universo. None: não rola."""
    desire, pc = pc_desire(c), c.meta.get("player_character")
    if not desire or ch.get("kind") != "npc" or ch.get("stub") or ch.get("monster") is not None or ch.get("status") == "dead" \
            or (ch.get("profile") or {}).get("sex") not in (desire.get("attracted_to") or []) or not intimate_allowed(c, ch):
        return None
    done = next((r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "ladder" and r.get("npc") == npc), None)
    if done or not draw:
        return done or {}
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
    return dice_mod.append_log(c.root, {"kind": "ladder", "npc": npc, "expr": "1d100", "car": car, "band": band, "bate": bate,
                                        "cuts": [muito, top, cur, nota], "total": value, "step": step})


def obsession_roll(c: Campaign, r: dict | None) -> bool:
    """O dado do interesse na fatia do excepcional comum do oráculo (rules/social.json#npc_interest.obsession)."""
    frac = int(R.oracle_rules(c.universe).get("exceptional_fraction", 5))
    return bool(r) and r.get("answer") == "SIM (excepcional)" and int(r["total"]) <= max(1, int(r["chance"]) // frac)


def obsessed(c: Campaign, npc: str) -> bool:
    """A obcecada: o último dado do interesse dela na fatia, e só enquanto a ficha diz 'quer' (a troca do autor vence o dado)."""
    if ((c.character(npc) or {}).get("profile") or {}).get("pc_interest") != "quer":
        return False
    return obsession_roll(c, next((x for x in reversed(list(dice_mod.read_log(c.root).values()))
                                   if x.get("kind") == "interest" and x.get("npc") == npc), None))


def intimate_history(c: Campaign, npc: str) -> bool:
    """Já teve cena íntima gravada: content_participants de turno aplicado com intimidade ou sexual (recado nº 38 D9)."""
    for rel in c.listdir("turns"):
        t = c.load(rel)
        if t.get("status") == "applied" and npc in (t.get("content_participants") or []) \
                and set(t.get("content_flags") or []) & {"intimidade", "sexual"}:
            return True
    return False


def fetish_shown(c: Campaign, npc: str) -> bool:
    """O fetiche que a mesa já mostrou: profile.fetish já escrito na ficha ou cena íntima gravada. Não rola o tipo: o Mestre o
    grava pelo que está lá (achado don_asura T000056: a Clara «ser vista pelo príncipe» virou obediência pelo dado)."""
    return bool(str(((c.character(npc) or {}).get("profile") or {}).get("fetish") or "").strip()) or intimate_history(c, npc)


def temperament_applies(c: Campaign, ch: dict) -> bool:
    """A NPC adulta e romance_eligible de um sexo do profile.desire.attracted_to do PC, com ou sem o gosto dele
    (rules/social.json#npc_temperament). Decisão do autor, 2026-11-09 (achado dante_silbern T000241: Gerard, Rolf e Pernida
    rolaram, e o Dante só tem romance com mulheres): quem não pode ter romance com o PC não rola; sem desire, ninguém."""
    desire = pc_desire(c) or {}
    return ch.get("kind") == "npc" and not ch.get("stub") and ch.get("monster") is None and not ch.get("clone_of") \
            and ch.get("status") != "dead" and (ch.get("profile") or {}).get("sex") in (desire.get("attracted_to") or []) \
            and R.romance_eligible(c.universe, ch, c.age_of(ch))[0] and not R.kin_of_pc(c.universe, ch)


def grammatical_gender(prof: dict) -> str | None:
    """m ou f: o profile.sex, ou o profile.grammatical_gender de quem não é m nem f (Pernida); None sem nenhum dos dois."""
    sex, gram = prof.get("sex"), prof.get("grammatical_gender")
    return sex if sex in ("m", "f") else gram if gram in ("m", "f") else None


def temperament_form(c: Campaign, prof: dict, key: str | None) -> str:
    """O rótulo do temperamento ou da guarda no gênero gramatical da ficha (rules/social.json#npc_temperament.forms; decisão
    do autor, 2026-11-09: 'para homens não deveria sair tímida, e sim tímido'). Sem gênero gravado, o id sem sublinhado."""
    forms = (c.universe.rules("social").get("npc_temperament") or {}).get("forms") or {}
    return (forms.get(grammatical_gender(prof) or "") or {}).get(key or "") or str(key or "").replace("_", " ")


def temper_list(value) -> list[str]:
    """O temperamento ou o tipo de fetiche como lista: o texto da ficha velha (um só) ou a lista do dado 1d3 (leva 242)."""
    return [v for v in (value if isinstance(value, list) else [value]) if v]


def temper_label(c: Campaign, prof: dict, value) -> str:
    """Os rótulos no gênero gramatical da ficha, separados por vírgula."""
    return ", ".join(temperament_form(c, prof, k) for k in temper_list(value))


def _distinct(table: list[str], rng: Callable[[int], int] | None, seed: str | None = None) -> tuple[list[str], list[list]]:
    """1d3 itens distintos da tabela (decisão do autor, 2026-11-30: 'limitar em um é quase capar o NPC'): (quais, [[dado, valor]]).
    ``seed``: o item que o gosto do PC já deu (leva 243), que conta como um dos 1d3."""
    n = (dice_mod.roll("1d3", rng=rng)["total"] - 1) % 3 + 1
    pool, got, dice = [x for x in table if x != seed], [seed] if seed else [], [["1d3", n]]
    while len(got) < n and pool:
        t = (dice_mod.roll(f"1d{len(pool)}", rng=rng)["total"] - 1) % len(pool) + 1  # o rng fixo de teste pode passar do lado
        dice.append([f"1d{len(pool)}", t])
        got.append(pool.pop(t - 1))
    return got, dice


def likes_roll(c: Campaign, ch: dict, rng: Callable[[int], int] | None) -> dict | None:
    """Leva 243 (decisão do autor, 2026-11-30): a NPC partilha um gosto do PC? d100 na chance do 💗 pela raça
    (rules/social.json#pc_desire.chance); no SIM, um item das listas dele (profile.desire.likes), sorteado. None: sem listas."""
    likes = (pc_desire(c) or {}).get("likes") or {}
    options = list(likes.get("temperaments") or []) + [f"fetiche:{k}" for k in likes.get("fetishes") or []]
    if not options:
        return None
    chances = c.universe.rules("social")["pc_desire"]["chance"]
    likelihood = chances.get((ch.get("profile") or {}).get("race"), chances["default"])
    chance = R.oracle_chance(c.universe, likelihood)
    value = dice_mod.roll("1d100", rng=rng)["total"]
    out = {"likelihood": likelihood, "chance": chance, "total": value, "answer": R.oracle_answer(c.universe, chance, value)}
    if out["answer"].startswith("SIM"):
        i = (dice_mod.roll(f"1d{len(options)}", rng=rng)["total"] - 1) % len(options)
        out.update(pick=options[i], pick_expr=f"1d{len(options)} → {i + 1}")
    return out


def roll_text(r: dict) -> str:
    """'1d3 → 2; 1d7 → 4; 1d6 → 1' do dado de 1d3 (leva 242), ou o 'expr → total' do log velho."""
    return "; ".join(f"{e} → {t}" for e, t in r["dice"]) if r.get("dice") else f"{r.get('expr')} → {r.get('total')}"


def guard_table(c: Campaign, temperament, race: str) -> dict[str, int]:
    """Os pesos da guarda sem os pares proibidos para essa NPC (qualquer dos temperamentos dela): as outras chances se redistribuem."""
    rule = c.universe.rules("social")["npc_temperament"]
    temps = temper_list(temperament)
    banned = {f["guard"] for f in rule.get("forbidden") or []
              if ("temperament" not in f or f["temperament"] in temps) and f.get("race", race) == race}
    return {k: int(v["weight"]) for k, v in rule["guards"].items() if k not in banned}


def temperament_roll(c: Campaign, npc: str, ch: dict, rng: Callable[[int], int] | None = None, draw: bool = True,
                     new: bool = False) -> dict | None:
    """O temperamento (fixo) e a guarda da NPC pelo dado do engine (rules/social.json#npc_temperament; recado nº 38 D). Como o
    interest_roll: uma vez por NPC, no dice/log. None: não rola; {}: rolaria e não rolou (draw=False). ``new``: a ficha nasce no
    turno; a antiga rola se ainda não tem temperamento e nunca teve cena íntima gravada (essa vem do que a mesa mostrou)."""
    if new_sheet(ch) or not temperament_applies(c, ch):
        return None
    done = next((r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "temperament" and r.get("npc") == npc), None)
    if done:
        return done
    if not new and ((ch.get("profile") or {}).get("temperament") or intimate_history(c, npc)):
        return None
    if not draw:
        return {}
    rule = c.universe.rules("social")["npc_temperament"]
    temps = list(rule["temperaments"])
    likes = likes_roll(c, ch, rng)
    pick = (likes or {}).get("pick")
    picked, dice = _distinct(temps, rng, "fetiche" if str(pick or "").startswith("fetiche:") else pick)
    table = guard_table(c, picked, (ch.get("profile") or {}).get("race") or "")
    g = (dice_mod.roll(f"1d{sum(table.values())}", rng=rng)["total"] - 1) % sum(table.values()) + 1
    acc, guard = 0, None
    for k, w in table.items():
        acc += w
        if g <= acc:
            guard = k
            break
    return dice_mod.append_log(c.root, {"kind": "temperament", "npc": npc, "expr": "+".join(e for e, _ in dice),
                                        "total": [t for _, t in dice], "dice": dice, "temperament": picked,
                                        **({"likes": likes} if likes else {}), "guard_expr": f"1d{sum(table.values())}", "guard_total": g,
                                        "guard": guard, "guard_table": table})


def fetish_roll(c: Campaign, npc: str, rng: Callable[[int], int] | None = None, draw: bool = True) -> dict | None:
    """O tipo do fetiche pelo dado do engine (rules/social.json#npc_temperament.fetishes; leva 133), uma vez por NPC, no
    dice/log (kind fetish). None: sem lista; {}: rolaria e não rolou (draw=False)."""
    done = next((r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "fetish" and r.get("npc") == npc), None)
    kinds = list((c.universe.rules("social").get("npc_temperament") or {}).get("fetishes") or {})
    if done or not kinds:
        return done
    if not draw:
        return {}
    temper = next((r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "temperament" and r.get("npc") == npc), {})
    pick = str(((temper.get("likes") or {}).get("pick")) or "")  # o gosto do PC que saiu no 🌹 é um dos tipos (leva 243)
    picked, dice = _distinct(kinds, rng, pick.removeprefix("fetiche:") if pick.startswith("fetiche:") else None)
    return dice_mod.append_log(c.root, {"kind": "fetish", "npc": npc, "expr": "+".join(e for e, _ in dice),
                                        "total": [t for _, t in dice], "dice": dice, "fetish_kind": picked})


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
