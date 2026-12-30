"""Validação da campanha inteira (estado em disco ou em staging).

Cada checagem cita a regra que protege (SM §N, invariante da auditoria, ou
política). Erros bloqueiam o ``apply``; avisos não.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import PurePosixPath

from . import calendar as cal_mod
from . import gifts
from . import rules as R
from .campaign import Campaign
from .errors import EngineError, Report
from . import company, opt_in
from .knowledge import CONFIDENCE, SOURCES, holder_kind, holder_valid
from .outside_powers import trait_issues
from .sm_rules import play_turns, validate_sm

CHAR_STATUS = ("alive", "dead", "missing", "captive", "dissolved")  # dissolved: cópia que se desfez (combat.json#outside_powers.clones_on_cut)
ATTITUDES = ("hostile", "cold", "neutral", "friendly", "devoted")
QUEST_STATUS = ("open", "accepted", "completed", "failed", "abandoned", "expired")
THREAD_NATURE = ("politico", "pessoal", "economico", "aventura", "cosmico")
THREAD_STATUS = ("active", "dormant", "resolved")
MEMORY_KINDS = ("promise", "debt", "wound", "mystery", "decision", "consequence", "secret", "goal")
EVENT_TYPES = ("social", "combat", "encounter", "travel", "trade", "discovery", "death", "faction", "world",
               "npc_offscreen", "training", "rest", "quest", "clock", "creation", "retcon", "domain", "crime")
TURN_STATUS = ("proposed", "applied", "discarded")


def slot_issues(u, ch: dict, carried: list, rep, where: str) -> None:
    """Os slots que o universo declara (rules/system.json#equipment.slots: slot → tipos que cabem); sem a chave, nada
    (o MT não declara). Recusa slot que não existe, item que não está no inventário, tipo errado e o mesmo item em dois."""
    slots = (u.optional_rules("system").get("equipment") or {}).get("slots") or {}
    if not slots:
        return
    by_id = {i.get("id"): i for i in carried if isinstance(i, dict)}
    seen: set = set()
    for slot, iid in ((ch.get("inventory") or {}).get("equipped") or {}).items():
        item = by_id.get(iid)
        kind = (item or {}).get("kind") or ("arma" if (item or {}).get("weapon") else None)
        if slot not in slots:
            rep.error("SLOT_UNKNOWN", f"inventory.equipped.{slot}: o slot não existe; slots: {', '.join(slots)} "
                                      f"(rules/system.json#equipment.slots)", where)
        elif item is None:
            rep.error("SLOT_ITEM_MISSING", f"inventory.equipped.{slot} = {iid}, que não está em inventory.carried", where)
        elif kind not in (slots[slot] or []):
            rep.error("SLOT_KIND", f"inventory.equipped.{slot} = {iid} (kind {kind!r}); cabe: {', '.join(slots[slot])} "
                                   f"(rules/system.json#equipment.slots)", where)
        if iid in seen:
            rep.error("SLOT_TWICE", f"{iid} equipado em dois slots: cada item ocupa um (o par de adagas são dois itens)", where)
        seen.add(iid)

def _rank_ok(c: Campaign, rank) -> bool:
    try:
        c.universe.rank_index(rank)
        return True
    except EngineError:
        return False


def portrait_applies(c: Campaign, ch: dict) -> bool:
    """O filtro do BUILD_MISSING: NPC adulto, sem stub nem monster, de qualquer sexo (rules/narration.json#portrait.applies_to)."""
    # a cópia (clone_of) é o retrato do portador, com a marca dela: fica de fora
    return ch.get("kind") == "npc" and ch.get("monster") is None and not ch.get("stub") and not ch.get("clone_of") \
        and R.romance_eligible(c.universe, ch, c.age_of(ch))[0]


def outfit_ok(ch: dict) -> bool:
    """A roupa de agora gravada à parte (recado nº 33: na dante, 0 de 25 fichas; a Frida de branco com a ficha de couro)."""
    return bool(str((ch.get("profile") or {}).get("outfit") or "").strip())


def apparent_age_missing(c: Campaign, ch: dict) -> bool:
    """Sem profile.apparent_age, a raça que não envelhece como a base do portrait (o humano) ou quem já passou do tempo de
    vida da própria raça: nenhuma conta tira a idade que o corpo mostra (a Ithriel, elfa de 120, tem corpo de uns 25; a conta
    linear dava 34; o Gerard e a Pernida da dante, 'humanos' de 1.000.000 de anos; recado nº 33)."""
    base_race = (c.universe.rules("narration").get("portrait") or {}).get("apparent_age_base_race")  # o humano do mundo: 80 no MT, 85 no SL
    base = (c.universe.race(base_race or "") or {}).get("lifespan_years")
    race = c.universe.race((ch.get("profile") or {}).get("race") or "") or {}
    if not base or not race or (ch.get("profile") or {}).get("apparent_age") is not None:
        return False
    life, age = race.get("lifespan_years"), c.age_of(ch)
    return life != base or (age is not None and age > life)


AGE_WRITTEN = re.compile(r"^\W*(\d{1,4}) anos\b")


def age_written(c: Campaign, ch: dict) -> str | None:
    """A idade que o profile.appearance abre ("18 anos, 1,86 m…") e a do profile.birth na data divergem, ou None. A conta é a
    do nascimento: com o aniversário ainda por vir no ano, o ano-menos-idade dá um a menos (shaka T000007: o PC de "18 anos"
    tinha 17 e o romance abriu; klein, 26 fichas um ano abaixo do escrito). A profile.apparent_age também vale."""
    prof = ch.get("profile") or {}
    m, birth = AGE_WRITTEN.match(str(prof.get("appearance") or "")), prof.get("birth")
    age = c.age_of(ch) if m and isinstance(birth, dict) else None
    said = int(m.group(1)) if m else None
    if age is None or said in (age, prof.get("apparent_age")):
        return None
    return (f"o profile.appearance diz {said} anos e o profile.birth ({birth.get('year')}, {birth.get('season')}, "
            f"{birth.get('day')}) dá {age} na data: corrija um dos dois (para {said}, profile.birth.year "
            f"{int(birth['year']) + age - said}; policies/content.md conta pelo nascimento)")


def _taste_words(c: Campaign) -> list[str]:
    """profile.desire.taste_words do PC, em minúsculas (recado nº 37 D)."""
    from .oracle import pc_desire

    words = (pc_desire(c) or {}).get("taste_words")
    return [w.lower() for w in words if isinstance(w, str) and w.strip()] if isinstance(words, list) else []


def body_missing(c: Campaign, ch: dict) -> str:
    """O que falta ao corpo sob a roupa (profile.body e profile.chest) da NPC adulta de um sexo do profile.desire.attracted_to
    do PC, ou '' (recado nº 36: na dante, 18 de 19 adultas sem body; recado nº 38 B: o peito pelas quatro perguntas, com o
    tamanho comparado, porque «aréolas largas e redondas» saía em 4 de 5 fichas do gosto). PC sem desire não cobra (a klein)."""
    from .oracle import pc_desire
    from .portrait import chest_missing

    desire, prof = pc_desire(c), ch.get("profile") or {}
    if not desire or prof.get("sex") not in (desire.get("attracted_to") or []) or not portrait_applies(c, ch):
        return ""
    if not str(prof.get("body") or "").strip():
        return "sem profile.body"
    if R.kin_of_pc(c.universe, ch):  # a mãe do PC: o peito fica no build, sem o retrato íntimo (rules/social.json#kinship)
        return ""
    return chest_missing(c, prof)


def marks_ok(ch: dict) -> bool:
    if ch.get("canon_ref"):
        return True  # a canônica leva só as marcas da obra, quantas forem (o autor, 2026-12-27)
    marks = (ch.get("profile") or {}).get("marks")
    return isinstance(marks, list) and len([m for m in marks if isinstance(m, str) and m.strip()]) >= 2


def pc_took(c: Campaign) -> list[str]:
    """As figuras do cânone cujo lugar o PC ocupa (config.pc_no_lugar_de: um id ou lista; o PC no lugar do Naruto)."""
    took = (c.meta.get("config") or {}).get("pc_no_lugar_de") or []
    return [took] if isinstance(took, str) else list(took)


def validate_campaign(c: Campaign) -> Report:
    rep = Report()
    try:
        meta = c.meta
    except EngineError as exc:
        rep.error(exc.code, exc.message, "campaign.json")
        return rep
    for key in ("schema_version", "id", "universe", "revision", "player_character", "config", "session", "counters"):
        if key not in meta:
            rep.error("SCHEMA", f"campaign.json sem '{key}'", "campaign.json")
    if not rep.ok:
        return rep
    try:
        u = c.universe
    except EngineError as exc:
        rep.error(exc.code, exc.message, "campaign.json")
        return rep
    cw = u.rules("narration").get("clean_world") or {}
    doses, known = cw.get("doses") or [], cw.get("themes") or {}
    for th, dose in ((((meta.get("config") or {}).get("content") or {}).get("themes")) or {}).items():
        if th not in known:  # leva 244: o preset do SL trazia a escravidão, que o mundo não tem (autor 30/11)
            rep.error("THEME_UNKNOWN", f"config.content.themes.{th}: o tema não existe em {u.id} (rules/narration.json#"
                                       f"clean_world.themes: {', '.join(known) or 'nenhum'}); tire a chave no turno "
                                       f"creation.* ou meta.config: set config '{{\"content\": {{\"themes\": {{\"{th}\": null}}}}}}'",
                     "campaign.json")
        elif doses and dose not in doses:  # o 'absent' tirava o tema do mundo: um dial no mundo (recado nº 13 do Designer)
            rep.error("SCHEMA", f"config.content.themes.{th} = {dose!r} fora de {doses}: Mundo Pleno: o tema pesado não sai do "
                                f"mundo; `background` o deixa na borda (policies/gm_conduct.md §8)", "campaign.json")

    _validate_clock(c, rep)
    chars = _validate_characters(c, rep)
    for cid in pc_took(c):  # a figura cujo lugar o PC ocupa não existe no mundo (leva 329)
        for ch in chars.values():
            if ch.get("id") != meta["player_character"] and cid in (ch.get("id"), ch.get("canon_ref")):
                rep.error("PC_TOOK_THE_PLACE", f"{ch.get('id')} é {cid}, cujo lugar o PC ocupa nesta mesa (config.pc_no_lugar_de): "
                                               f"a figura não existe no mundo; o que ela faria na obra é do PC ou de quem a "
                                               f"história puser", f"entities/characters/{ch.get('id')}.json")
    from .canon import table_age, work_age
    from .world import canon_year

    cy = math.floor(canon_year(c))
    for ch in chars.values():  # a idade avançada da mesa (config.canon_age) vale na ficha da canônica
        if not ch.get("canon_ref") or ch.get("id") == meta["player_character"]:
            continue
        where = f"entities/characters/{ch.get('id')}.json"
        if (age := table_age(u, meta.get("config"), ch["canon_ref"], cy)) and (have := c.age_of(ch)) is not None and have < age:
            rep.error("CANON_AGE", f"{ch.get('id')} ({ch['canon_ref']}) tem {have} anos na ficha; nesta mesa a canônica tem {age} "
                                   f"(config.canon_age={meta['config'].get('canon_age')}): o profile.birth segue a idade da mesa", where)
        elif not age and (obra := work_age(u, ch["canon_ref"], cy)) is not None:
            if obra <= 0:  # leva 356: antes do ano 0 a geração jovem ainda não existe
                rep.error("CANON_UNBORN", f"{ch.get('id')} ({ch['canon_ref']}) ainda não nasceu no ano {cy} (a idade da obra na data "
                                          f"dá {obra}): a figura não existe nesta era", where)
            elif obra < 18 and (have := c.age_of(ch)) is not None and have > obra + 1:
                rep.error("CANON_AGE", f"{ch.get('id')} ({ch['canon_ref']}) tem {have} anos na ficha; no ano {cy} a obra lhe dá {obra}: "
                                       f"menor de 18 só fica adulto pelo dial config.canon_age escolhido na sessão zero", where)
    if meta["player_character"] not in chars:
        if int(meta.get("revision", 0)) == 0:
            rep.warn("NO_PC_YET", "sessão zero: o PC ainda não foi criado (skill rpg-start-campaign)", "campaign.json")
        else:
            rep.error("REF", f"PC {meta['player_character']} não existe", "campaign.json")
    _validate_factions(c, rep, chars)
    _validate_political_map(c, rep)
    _validate_relationships(c, rep, chars)
    _validate_knowledge(c, rep, chars)
    _validate_agent_state(c, rep, chars)
    _validate_quests(c, rep, chars)
    _validate_threads(c, rep)
    _validate_locations(c, rep)
    _validate_events(c, rep)
    _validate_scene(c, rep)
    _validate_engagement(c, rep)
    _validate_memory(c, rep)
    _validate_facts_rumors(c, rep)
    _validate_turns(c, rep)
    validate_sm(c, rep, chars)
    _validate_pointers(c, rep)
    return rep


def _validate_pointers(c: Campaign, rep: Report) -> None:
    """Ponteiro de regra no DNA e no material do Mestre da mesa resolve (um DNA apontava a seção 8 do
    narration_review, que não existe, e nenhum teste lia arquivo de mesa)."""
    from .lookup import broken_pointers

    for p in [c.path("memory/narration_dna.md"), *sorted(c.path("gm").rglob("*.md")), c.path("gm") / "index.json"]:
        if p.is_file():
            try:
                bad = broken_pointers(p)
            except ValueError:
                bad = [("—", p.name, "JSON inválido")]
            for line, ptr, why in bad:
                rep.warn("POINTER_BROKEN", f"{ptr} → {why} (engine rules <assunto> acha onde está)",
                         f"{p.relative_to(c.root).as_posix()}:{line}")
    from .lookup import CARD_MAX, table_entries

    for i, e in enumerate(table_entries(c)):  # o cartão sai inteiro em todo turn new do assunto: curto e com a fonte
        card = e.get("card")
        if card is not None and (not isinstance(card, str) or len(card) > CARD_MAX or not e.get("see")):
            rep.warn("TABLE_CARD", f"situations[{i}].card: texto de até {CARD_MAX} caracteres, com a fonte no see (o detalhe "
                                   f"fica no arquivo; o cartão diz o que vale na mesa)", (c.path("gm") / "index.json").relative_to(c.root).as_posix())


# ---------------------------------------------------------------- pieces
def _validate_clock(c: Campaign, rep: Report) -> None:
    clock = c.load("world/clock.json", None)
    if clock is None:
        rep.error("SCHEMA", "world/clock.json ausente", "world/clock.json")
        return
    try:
        expected = cal_mod.clock_absolute(c.universe.calendar(), clock)
    except EngineError as exc:
        rep.error(exc.code, exc.message, "world/clock.json")
        return
    if expected != clock.get("absolute_day"):
        rep.error("CLOCK_MISMATCH", f"absolute_day {clock.get('absolute_day')} ≠ {expected} calculado", "world/clock.json")
    if not 0 <= int(clock.get("minute", 0)) < int(c.universe.calendar()["minutes_per_day"]):
        rep.error("CLOCK_MISMATCH", "minuto fora do dia", "world/clock.json")


def _attr_migration(u, attrs: dict) -> dict | None:
    """A ficha com os atributos de antes da troca (rules/attributes.json#migration: novo ← from, take max ou o primeiro):
    {"old": [chaves velhas], "new": {novo: valor}}; None quando a ficha já tem os do universo."""
    mig = {k: v for k, v in (u.rules("attributes").get("migration") or {}).items() if isinstance(v, dict)}
    old = sorted({f for m in mig.values() for f in m.get("from", []) if f in attrs and f not in u.attributes})
    if not old:
        return None
    new = {}
    for k, m in mig.items():
        vals = [attrs[f] for f in m.get("from", []) if isinstance(attrs.get(f), int)]
        if k not in attrs and vals:
            new[k] = max(vals) if m.get("take") == "max" else vals[0]
    return {"old": old, "new": new}


def _validate_characters(c: Campaign, rep: Report) -> dict[str, dict]:
    u = c.universe
    chars = {}
    reincarnated = []
    patron = c.meta.get("config", {}).get("patron")
    patron_id = patron.get("id") if isinstance(patron, dict) else None  # o Deus Exterior não tem raça (SM XI-3)
    played = any(t["play"] for t in play_turns(c))  # na sessão zero nenhuma bênção teve cena ainda: o UNUSED_TRAIT espera o jogo
    for rel in c.listdir("entities/characters"):
        where = rel
        ch = c.load(rel)
        stem = PurePosixPath(rel).stem
        chars[stem] = ch
        if ch.get("stub"):  # nome citado antes de ser visto: sem números nem aparência inventados (docs/state_format.md)
            for key in ("id", "kind", "status", "profile"):
                if key not in ch:
                    rep.error("SCHEMA", f"esboço sem '{key}'", where)
            if ch.get("id") != stem:
                rep.error("SCHEMA", f"id '{ch.get('id')}' ≠ nome do arquivo '{stem}'", where)
            if ch.get("kind") != "npc":
                rep.error("SCHEMA", "só NPC pode ser esboço", where)
            if ch.get("status") not in CHAR_STATUS:
                rep.error("SCHEMA", f"status inválido: {ch.get('status')}", where)
            if not (ch.get("profile") or {}).get("name"):
                rep.error("SCHEMA", "profile.name obrigatório mesmo no esboço", where)
            continue
        # money só no PC e em quem divide a bolsa com ele (economy.json#npc_money)
        for key in ("id", "kind", "status", "profile", "stats", "abilities", "inventory", "location") + (("money",) if ch.get("kind") == "pc" else ()):
            if key not in ch:
                rep.error("SCHEMA", f"personagem sem '{key}'", where)
        if ch.get("id") != stem:
            rep.error("SCHEMA", f"id '{ch.get('id')}' ≠ nome do arquivo '{stem}'", where)
        if ch.get("kind") not in ("pc", "npc"):
            rep.error("SCHEMA", "kind deve ser pc ou npc", where)
        if ch.get("status") not in CHAR_STATUS:
            rep.error("SCHEMA", f"status inválido: {ch.get('status')}", where)
        prof = ch.get("profile", {})
        monster = ch.get("monster")
        raceless = monster is not None or stem == patron_id
        for key in ("name", "appearance") if raceless else ("name", "race", "appearance"):
            if not prof.get(key):
                rep.error("SCHEMA", f"profile.{key} obrigatório (descrição física: SM §6)", where)
        if why := age_written(c, ch):
            rep.warn("AGE_WRITTEN", why, where)
        if monster is not None:
            _validate_monster(c, ch, rep, where)
        desire = prof.get("desire")
        if desire is not None and not (isinstance(desire, dict) and isinstance(desire.get("attracted_to"), list) and desire["attracted_to"]
                                       and all(isinstance(x, str) and x for x in desire["attracted_to"])
                                       and isinstance(desire.get("taste", ""), str)):
            rep.error("SCHEMA", "profile.desire é {attracted_to: [sexos do profile.sex, ex. \"f\"], taste: \"as palavras do jogador\"} "
                                "(rules/social.json#pc_desire)", where)
        elif isinstance(desire, dict) and str(desire.get("taste") or "").strip() and not desire.get("taste_words"):
            rep.warn("TASTE_WORDS_MISSING", "profile.desire.taste sem taste_words: as palavras do gosto, que na ficha de outro vêm só "
                                            "ao lado da forma e na prosa uma vez por pessoa no trecho (ex. [\"extremamente grande\"]; "
                                            "TASTE_WORD_BARE, TASTE_WORD_REPEAT)", where)
        elif isinstance(desire, dict) and desire.get("taste_words") is not None and not (
                isinstance(desire["taste_words"], list) and all(isinstance(w, str) and w.strip() for w in desire["taste_words"])):
            rep.error("SCHEMA", "profile.desire.taste_words é lista de palavras (rules/social.json#pc_desire)", where)
        draws = desire.get("draws") if isinstance(desire, dict) else None
        if draws is not None and not (isinstance(draws, list) and all(isinstance(d, str) and d.strip() for d in draws)):
            rep.error("SCHEMA", "profile.desire.draws é lista dos traços do PC que atraem, nas palavras do jogador "
                                "([\"estrangeiro\", \"mais novo\"]; rules/social.json#pc_desire.draws)", where)
        elif isinstance(desire, dict) and desire.get("attracted_to") and len(draws or []) < 2:
            rep.warn("DRAWS_MISSING", "profile.desire sem draws (2–5 traços do PC que atraem, nas palavras do jogador): a escada do "
                                      "gosto não rola, e a próxima ficha de NPC é recusada; pergunte ao jogador num OOC e grave-os "
                                      "(rules/social.json#pc_desire.draws)", where)
        if desire is None and (taste := _taste_words(c)):  # a ficha velha com o rótulo sozinho: o apply recusa só a que o lote toca
            from .portrait import bare_label

            said = sorted({k for k, _ in bare_label(c, prof, taste)})
            if said:
                rep.warn("TASTE_WORD_BARE", f"profile.{', '.join(said)} com o rótulo do gosto do PC ({', '.join(taste)}) sem a forma: "
                                            f"o tamanho pela régua ou pela proporção, o peso, como se move (rules/narration.json#portrait.grade_to_form)", where)
        chest = prof.get("chest")  # recado nº 38 B (rules/narration.json#portrait.chest)
        if chest is not None and not (isinstance(chest, dict) and set(chest) <= set(((u.rules("narration").get("portrait") or {})
                                                                                     .get("chest") or {}).get("fields") or {})
                                      and all(isinstance(v, str) for v in chest.values())):
            rep.error("SCHEMA", "profile.chest é {shape, size, areolae, nipples: \"texto\"} (rules/narration.json#portrait.chest)", where)
        stance = prof.get("stance")  # recado nº 35 do Designer (policies/npc_conduct.md, Ficha de vários lados)
        if stance is not None and not (isinstance(stance, dict) and stance and set(stance) <= {"admira", "nao_suporta", "teme"}
                                       and all(isinstance(t, str) and t.strip() for t in stance.values())):
            rep.error("SCHEMA", "profile.stance é {admira|nao_suporta|teme: \"uma coisa que alguém faz ou é\"}, até 3 linhas", where)
        if prof.get("spell_language") is not None and not str(prof["spell_language"]).strip():
            rep.error("SCHEMA", "profile.spell_language é a língua do nome das magias (inglês, japonês, alemão…)", where)
        if prof.get("home_country") is not None and opt_in.country_of(c, prof["home_country"]) != prof["home_country"]:
            rep.error("SCHEMA", f"profile.home_country {prof['home_country']!r} é o id do país no mapa (rules/social.json#fame.by_story)", where)
        bands = [b["id"] for b in (u.rules("social").get("public_reach") or {}).get("bands") or []]
        if prof.get("public_band") is not None and prof["public_band"] not in bands:
            rep.error("SCHEMA", f"profile.public_band é uma de {bands} (rules/social.json#public_reach.npc_own_band)", where)
        if prof.get("sheet") is not None and ch.get("kind") == "npc":  # a ficha nova da pessoa (rules/social.json#npc_sheet)
            from .npc_sheet import validate_sheet

            validate_sheet(c, ch, rep, where)
        if prof.get("race") and stem != patron_id and u.race(prof["race"]) is None:
            rep.warn("UNKNOWN_RACE", f"raça fora de rules/races.json: {prof['race']}", where)
        if prof.get("social_category") and prof["social_category"] not in u.rules("checks")["social_dc"]:
            rep.warn("SOCIAL_CATEGORY", f"profile.social_category '{prof['social_category']}' fora de rules/checks.json#social_dc "
                                        f"(o teste social contra a ficha recusa)", where)
        if prof.get("origin") == "reincarnated":
            reincarnated.append(stem)
        if ch.get("canon_ref") and u.canon_get(ch["canon_ref"]) is None:
            rep.error("CANON_REF", f"canon_ref inexistente: {ch['canon_ref']}", where)
        stats = ch.get("stats") or {}  # null (esboço completado pela metade) é ficha sem números: SCHEMA, não crash
        attrs = stats.get("attributes") or {}
        moved = _attr_migration(u, attrs) if isinstance(attrs, dict) else None
        if moved:
            rep.error("ATTR_RENAMED", f"ficha com os atributos de antes ({', '.join(moved['old'])}): o universo tem "
                                      f"{', '.join(u.attributes)} (rules/attributes.json#migration). Num turno meta.retcon: "
                                      + "; ".join(f"op set {stem} stats.attributes.{k} {v}" for k, v in moved["new"].items())
                                      + "; " + "; ".join(f"op remove {stem} stats.attributes.{k}" for k in moved["old"]), where)
        for a in u.attributes if not moved else ():
            if not isinstance(attrs.get(a), int):
                rep.error("SCHEMA", f"atributo {a} ausente ou não inteiro", where)
        for pool in ("hp", "mana"):
            p = stats.get(pool) or {}
            if not isinstance(p.get("current"), (int, float)) or not isinstance(p.get("max"), (int, float)):
                rep.error("SCHEMA", f"stats.{pool} precisa de current e max", where)
                continue
            if p["current"] > p["max"]:
                rep.error("POOL_OVER_MAX", f"{pool} atual {p['current']} > máximo {p['max']}", where)
            if pool == "mana" and p["current"] < 0:
                rep.error("POOL_NEGATIVE", "mana negativa", where)
            down = {x.get("id") for x in ch.get("conditions", []) if isinstance(x, dict)} & {"morrendo", "estabilizado"}
            if pool == "hp" and p["current"] <= 0 and ch.get("status") == "alive" and not down and "troop" not in ch:  # tropa: 0 = fora de campo
                rep.warn("HP_ZERO", "PV ≤ 0 sem condição 'morrendo' ou 'estabilizado' (SM §34; combat.json#hp_recovery)", where)
        ds = u.rules("checks").get("death_saves", {})
        for cond in ch.get("conditions", []) or []:
            saves = cond.get("saves") if isinstance(cond, dict) and cond.get("id") == "morrendo" else None
            if not isinstance(saves, dict) or ch.get("status") != "alive":
                continue
            if int(saves.get("failures", 0)) >= int(ds.get("failures_to_die", 3)):
                rep.error("DEATH_SAVES", f"{saves['failures']} falhas no teste de morte: status 'dead' e evento death (checks.json#death_saves)", where)
            elif int(saves.get("successes", 0)) >= int(ds.get("successes_to_stabilize", 3)):
                rep.warn("STABILIZED", "3 sucessos no teste de morte: troque 'morrendo' por 'estabilizado' (checks.json#death_saves)", where)
        for cond in ch.get("conditions", []) or []:
            owner = cond.get("owner") if isinstance(cond, dict) else None
            if isinstance(cond, dict) and "owner" in cond and not (owner and (c.character(owner) or c.faction(owner))):
                rep.error("REF", f"condição {cond.get('id')}: owner inexistente ({owner}) — quem detém o selo é personagem ou facção "
                                 f"(rules/laws.json#transfer)", where)
        for code, msg in gifts.gaps(c, ch.get("id")) if ch.get("kind") == "pc" else []:  # a legião dele, numa linha por assunto
            rep.warn(code, msg, where)
        money = (ch.get("money") or {}).get("copper") if "money" in ch or ch.get("kind") == "pc" else 0
        if not isinstance(money, int):
            rep.error("SCHEMA", f"money.copper deve ser inteiro ({c.universe.money_label})", where)
        elif money < 0:
            rep.error("MONEY_NEGATIVE", "dinheiro negativo", where)
        opt_in.check_money(c, ch, rep, where)  # a segunda carteira (rules/economy.json#extra_currencies)
        opt_in.check_levels(c, ch, rep, where)  # nível, pontos e teto (rules/progression.json#levels, rules/attributes.json#ceiling)
        ab = ch.get("abilities", {})
        for disc, rank in (ab.get("disciplines") or {}).items():
            if not _rank_ok(c, rank):
                rep.error("BAD_RANK", f"rank inválido em {disc}: {rank}", where)
        sword = ab.get("sword") or {}
        if sword.get("rank") is not None and not _rank_ok(c, sword["rank"]):
            rep.error("BAD_RANK", f"rank de espada inválido: {sword['rank']}", where)
        guild = ch.get("guild") or {}
        if guild.get("rank") is not None and guild["rank"] not in u.guild_ranks:
            rep.error("BAD_RANK", f"rank de guilda inválido: {guild['rank']}", where)
        reg = u.rules("social").get("threat_registry")  # T-015: o registro de ameaça (Livro Bingo); só o universo com a regra
        if reg and ch.get("bingo") is not None:
            b = ch["bingo"] if isinstance(ch["bingo"], dict) else {}
            if b.get("rank") not in u.work_ranks or not isinstance(b.get("recompensa_copper"), int) or not b.get("fonte"):
                rep.error("THREAT_REGISTRY", f"bingo = {{rank: {'|'.join(u.work_ranks)}, recompensa_copper: <int>, fonte: <o feito "
                                             f"testemunhado>}}, não {ch['bingo']!r} (rules/social.json#threat_registry)", where)
        if ch.get("location") and c.location(ch["location"]) is None:
            rep.error("REF", f"local inexistente: {ch['location']}", where)
        elif not ch.get("retracted") and ch.get("location") and (c.location(ch["location"]) or {}).get("retracted"):  # o /retcon anulou o lugar (ensaio da leva 281)
            rep.error("RETRACTED_IN_USE", f"{ch.get('id')} está em {ch['location']}, lugar que um /retcon anulou: no mesmo turno, "
                                          f"op set {ch.get('id')} location <onde está de fato> (ou retracted na ficha, se ela também não existiu)", where)
        if "faction_ids" in ch and not isinstance(ch["faction_ids"], list):  # aviso: a mesa segue (giraud_ashton, DEV-20261123-01)
            rep.warn("SCHEMA", f"faction_ids é {ch['faction_ids']!r}, não lista: o engine não o vê na facção; op set "
                               f"{where[:-5]} faction_ids '[\"fac_…\"]'", where)
        # contêiner dimensional = traço do dono com mechanics.dimensional_storage (origins.json#traits); dentro dele não pesa
        pockets = {t.get("id") for t in ab.get("traits", []) or [] if isinstance(t, dict) and R.trait_mechanics(u, t).get("dimensional_storage")}
        carried = ch.get("inventory", {}).get("carried", [])
        for i in carried:
            if i.get("container") and i["container"] not in pockets:
                rep.error("CONTAINER_UNKNOWN", f"{i.get('id')} está em '{i['container']}', que não é traço de armazenamento "
                                               f"dimensional do dono (mechanics.dimensional_storage)", where)
        if attrs.get(u.role("FOR")) is not None:
            weight = sum(float(i.get("weight_kg", 0)) * int(i.get("qty", 1)) for i in carried if not i.get("container"))
            cap = R.carry_capacity_kg(u, attrs[u.role("FOR")])
            if weight > cap:
                # a pilha mais pesada vai junto: weight_kg é por unidade (DEV-20261202-SL-23, klein T000073: 66 cristais × 6,6 kg)
                top = max((i for i in carried if not i.get("container")), key=lambda i: float(i.get("weight_kg", 0)) * int(i.get("qty", 1)))
                rep.warn("OVERLOADED", f"carga {weight:.1f} kg > capacidade {cap:.1f} kg (rules/attributes.json); a maior: {top.get('id')} "
                                       f"{int(top.get('qty', 1))} × {float(top.get('weight_kg', 0)):g} kg (weight_kg é por unidade)", where)
        slot_issues(u, ch, carried, rep, where)
        for tech in ab.get("techniques", []) or []:
            bad, missing = technique_issues(c, tech) if isinstance(tech, dict) else (["técnica é objeto com name"], [])
            if bad:
                rep.error("TECHNIQUE_MECHANICS", f"técnica '{tech.get('name') if isinstance(tech, dict) else tech}': {'; '.join(bad)} "
                                                 f"(rules/swordsmanship.json#technique_mechanics)", where)
            if missing:
                rep.warn("TECHNIQUE_INCOMPLETE", f"técnica '{tech.get('name')}': {'; '.join(missing)} "
                                                 f"(rules/swordsmanship.json#technique_mechanics)", where)
            for msg in promise_issues(u, tech) if isinstance(tech, dict) else []:
                rep.warn("SKILL_PROMISE", f"técnica '{tech.get('name')}': {msg}", where)
            for msg in mold_issues(u, tech) if isinstance(tech, dict) else []:  # a ficha nova ou mudada recusa no apply
                rep.warn("SKILL_MOLD", f"técnica '{tech.get('name')}': {msg} (rules/system.json#skills.forge)", where)
        school = (ab.get("sword") or {}).get("school")
        catalog = (u.rules("swordsmanship").get("techniques") or {}).get(school) if school else None
        srank = (ab.get("sword") or {}).get("rank")
        if isinstance(catalog, list) and srank in u.ranks and ch.get("kind") == "npc" and ch.get("status", "alive") == "alive":
            due = [t["name"] for t in catalog if t.get("rank") in u.ranks and u.rank_index(t["rank"]) <= u.rank_index(srank)]
            mine = {R.fold(t.get("name") or "") for t in ab.get("techniques") or [] if isinstance(t, dict)}
            if due and not mine & {R.fold(n) for n in due}:  # medido em 2026-11-07: 7 de 9 NPCs com escola nas duas mesas
                rep.warn("SCHOOL_NO_TECHNIQUES", f"escola {school} {srank} sem nenhuma técnica dela na ficha: {', '.join(due)} "
                                                 f"(rules/swordsmanship.json#techniques; o Grimório e a cópia só veem o que está na ficha)", where)
        for trait in ab.get("traits", []) or []:
            if not isinstance(trait, dict) or not trait.get("id") or not trait.get("name"):
                rep.error("SCHEMA", f"traço precisa de id e name (SM §7, XI-4): {trait!r}", where)
                continue
            tbad, tmissing = trait_issues(u, trait)  # traço novo já é recusado no apply; o antigo avisa e migra por OOC (recado nº 27)
            if tbad or tmissing:
                rep.warn("TRAIT_INCOMPLETE", f"traço '{trait['id']}': " + "; ".join(([f"{', '.join(tbad)} fora do vocabulário"] if tbad else [])
                                                                              + tmissing) + " (rules/origins.json#trait_mechanics)", where)
            off_when = R.trait_mechanics(u, trait).get("barrier_off_when")
            if off_when is not None and (not isinstance(off_when, list) or not all(isinstance(x, str) for x in off_when)
                                         or set(off_when) - set(u.rules("combat").get("conditions", {}))):
                rep.error("SCHEMA", f"traço '{trait['id']}': barrier_off_when é lista de condições de rules/combat.json#conditions "
                                    f"({off_when!r})", where)
            lock = trait.get("locked_until")  # travado até o marco: não se usa ainda (apply_sheet.py#_check_release_unlock)
            tiers = [k for k, v in u.rules("progression")["milestones"].items() if isinstance(v, list)]
            if lock is not None and lock not in [f"marco:{t}" for t in tiers]:
                rep.error("SCHEMA", f"traço '{trait['id']}': locked_until = 'marco:<{'|'.join(tiers)}>' ({lock!r})", where)
            passive = trait.get("passive") or (R.trait_catalog(u).get(trait["id"]) or {}).get("passive")  # origins.json#mandatory_use
            if trait.get("last_relevant_turn") is None and ch.get("kind") == "pc" and not passive and not lock and played:
                rep.warn("UNUSED_TRAIT", f"bênção/traço '{trait.get('id')}' nunca importou em cena (SM XI-4): a narração "
                                         f"com o nome dele, ou o reason trait:{trait.get('id')} na operação que ele causa", where)
        if not ch.get("monster") and isinstance(stats.get("hp"), dict) and all(isinstance(attrs.get(u.role(a)), int) for a in ("VIT", "AGI")):
            _validate_derived(c, ch, rep, where)
    limit = int(u.manifest.get("max_reincarnated_per_campaign", 1))
    if len(reincarnated) > limit:
        rep.error("TOO_MANY_REINCARNATED", f"{len(reincarnated)} reencarnados (máx. {limit}, SM §5): {reincarnated}", "entities/characters")
    return chars


TECHNIQUE_FLAGS = ("ignores_parry_below", "ignores_school_ac", "parries_spells", "all_reactions", "flies")  # swordsmanship.json#technique_mechanics
# o que o attack lê de técnica, título ativo e item equipado (leva 264; rules/system.json#starting_skills e #titles do SL)
NUMBER_MECHANICS = ("damage_halved_below_pct", "bonus_per_10pct_hp_lost", "gift_level", "shadow_senses", "reserve_pct", "carries")


def _validate_engagement(c: Campaign, rep: Report) -> None:
    """Zonas do encontro (rules/combat.json#engagement): engaged e far apontam para participantes e são simétricos."""
    enc = c.load("world/encounter.json", {}) or {}
    parts = {p.get("id"): p for p in enc.get("participants", []) or [] if isinstance(p, dict)}
    for pid, p in parts.items():
        for key in ("engaged", "far"):
            for other in p.get(key, []) or []:
                if other not in parts:
                    rep.error("ENGAGEMENT", f"{pid}.{key} aponta para {other}, fora do encontro", "world/encounter.json")
                elif pid not in (parts[other].get(key) or []):
                    rep.error("ENGAGEMENT", f"{pid}.{key} tem {other}, mas {other}.{key} não tem {pid}: a zona é dos dois "
                                            f"(rules/combat.json#engagement)", "world/encounter.json")
        if set(p.get("engaged") or []) & set(p.get("far") or []):
            rep.error("ENGAGEMENT", f"{pid}: engajado e longe do mesmo alvo", "world/encounter.json")


def technique_issues(c: Campaign, tech: dict) -> tuple[list[str], list[str]]:
    """(fora do vocabulário, incompleta) de uma técnica da ficha (rules/swordsmanship.json#technique_mechanics)."""
    u = c.universe
    tm = u.rules("swordsmanship")["technique_mechanics"]
    mech = R.technique_mechanics(u, tech)
    bad = []
    for k, v in mech.items():
        if k == "advantage":
            if not (isinstance(v, dict) and str(v.get("when") or "").strip() and str(v.get("counter") or "").strip()):
                bad.append("advantage = {when, counter}, os dois escritos (de obra sem contra-jogo: counter \"nenhum na obra "
                           "(<fonte>)\", #technique_mechanics.from_a_work)")
            elif v.get("dice", 2) not in (2, 3):
                bad.append("advantage.dice = 3 (vantagem dupla) ou ausente")
        elif k in TECHNIQUE_FLAGS:
            if v is not True:
                bad.append(f"{k} = true")
        elif k == "limit":
            if not str(v or "").strip():
                bad.append("limit = texto do limite de uso")
        elif k == "engine":  # a habilidade que é um comando do engine (a Extração: engine tropa extrair; ensaio da leva 281)
            if not str(v or "").strip().startswith("engine "):
                bad.append("engine = o comando que a executa ('engine tropa extrair', 'engine tropa chamar')")
        elif k == "extra_damage_rank" and k in tm["vocabulary"]:  # só o universo que a lista (SL, leva 292)
            if v not in u.rules("combat")["sword_rank_extra_damage"] or v not in u.ranks:
                bad.append("extra_damage_rank = um rank de rules/combat.json#sword_rank_extra_damage")
        elif k == "discipline_rank_bonus" and k in tm["vocabulary"]:
            if not (isinstance(v, dict) and any(v.get("discipline") in g for g in u.rules("magic")["disciplines"].values() if isinstance(g, list))
                    and all(type(x) is int and x >= 1 for x in (v.get("n"), v.get("damage_rank", 1)))):
                bad.append("discipline_rank_bonus = {discipline: <rules/magic.json#disciplines>, n: inteiro ≥ 1, damage_rank?: inteiro ≥ 1}")
        elif k not in ("initiative", "speed_band", *NUMBER_MECHANICS) and k not in u.attributes:
            bad.append(f"'{k}' fora do vocabulário ({', '.join(tm['vocabulary'])})")
        elif not isinstance(v, int) or isinstance(v, bool):
            bad.append(f"{k} = inteiro")
    # a passiva que o catálogo do universo traz sem mechanics é inerte por regra, não incompleta (DEV-20261201-SL-20)
    inert = any(isinstance(sk.get("technique"), dict) and not sk["technique"].get("mechanics")
                and R.fold(sk["technique"].get("name") or "") == R.fold(tech.get("name") or "")
                for sk in ((u.optional_rules("system") or {}).get("starting_skills") or {}).get("skills", []) or [])
    canon = (u.canon_get(str(tech.get("canon_ref") or "")) or {}).get("type") == "technique"  # o jutsu da obra: o cânone dá rank e efeito (leva 331 (N2b))
    missing = [] if mech or inert or canon else [f"sem mechanics que o engine leia ({', '.join(tm['vocabulary'])})"]
    kind, _, rest = str(tech.get("source") or "").partition(":")
    if kind not in tm["origins"] or not rest.strip():
        missing.append("sem source tutor:<id> | marco:<feito> | treino:<arte> | recompensa:R#### | criada:<projeto> | grimorio:<nome> | copia:<id> | sankt_altar:<id>")
    elif kind == "tutor" and c.character(rest.strip()) is None:
        missing.append(f"tutor inexistente: {rest.strip()}")
    return bad, missing


def mold_table(u, tech: dict) -> dict:
    """De onde sai a linha da habilidade: o dom (gift) da #shadows.gifts, a da obra (sem mold) da #skills.canon, o resto da forja;
    ``like`` = os degraus de um molde da forja (DEV-20261218-SL-94 e SL-97)."""
    sysr = u.optional_rules("system") or {}
    forge = ((sysr.get("skills") or {}).get("forge") or {}).get("molds") or {}
    if tech.get("gift"):
        own = ((sysr.get("shadows") or {}).get("gifts") or {}).get("molds") or {}
    elif tech.get("mold") is None:
        own = ((sysr.get("skills") or {}).get("canon") or {}).get("skills") or {}
    else:
        return forge
    return {k: {**v, "levels": forge[v["like"]]["levels"]} if v.get("like") else v for k, v in own.items()}


def mold_line(u, tech: dict) -> dict:
    """A mecânica da linha do molde no level e no rank da habilidade, cada número lido da tabela citada; "*" = o texto do feito e
    <ATR> = um atributo da ficha (rules/system.json#skills.forge). EngineError = molde, rank ou level fora da regra."""
    forge = u.optional_rules("system")["skills"]["forge"]
    molds, mold = mold_table(u, tech), tech.get("mold") or tech.get("name")
    names = mold if isinstance(mold, list) else [mold]  # a forma final: [o da max, o segundo no Nv.1]
    if not names or any(not isinstance(molds.get(m), dict) for m in names):
        raise EngineError("SKILL_MOLD", f"molde {mold!r} fora de #skills.forge.molds ({', '.join(molds)})")
    cap = forge.get("rank_cap", u.ranks[-1])
    rank = tech.get("rank") or (cap if not tech.get("mold") else None)
    if rank not in u.ranks or u.rank_index(rank) > u.rank_index(cap):
        raise EngineError("SKILL_MOLD", f"rank {rank!r}: de {u.ranks[0]} a {cap} (#skills.forge.rank_cap)")
    levels = [str(tech.get("level")).lower()] + ["1"] * (len(names) - 1)
    rows = [(molds[m].get("levels") or {}).get(lv) for m, lv in zip(names, levels)]
    if rows[0] is None:
        raise EngineError("SKILL_MOLD", f"level {tech.get('level')!r} ∈ {', '.join(molds[names[0]].get('levels') or {})}")
    want = {k: v for row in reversed(rows) for k, v in (row or {}).items()}  # a linha da max vale onde as duas têm a chave
    top, above = u.rank_index(cap), forge.get("above_cap") or {}

    def resolve(spec):  # {"$rank": k} = o rank + k; {"$table": "<arquivo>#<chave>", "$rank": k, "$text": "…{}…"} = a tabela nele
        if isinstance(spec, dict) and "$rank" in spec:
            at = u.rank_index(rank) + int(spec["$rank"])
            r = u.ranks[max(1, min(top, at)) - 1]  # rank_index é 1..n
            if "$table" not in spec:
                return above.get("$rank", r) if at > top else r
            if at > top and spec["$table"] in above:  # o degrau acima do teto tem número próprio (SL-80: o Nv.2 no S não mudava nada)
                return above[spec["$table"]]
            file, _, path = spec["$table"].partition("#")
            val = u.rules(file.removesuffix(".json"))
            for part in path.split("."):
                val = val[part]
            return spec["$text"].format(val[r]) if "$text" in spec else val[r]
        return {k: resolve(v) for k, v in spec.items()} if isinstance(spec, dict) else spec

    return resolve(want)


def mold_issues(u, tech: dict) -> list[str]:
    """A habilidade forjada (campo mold) tem a mecânica da linha do molde no level e no rank dela (rules/system.json#skills.forge;
    decisão do autor 2026-12-08, leva 292). Sem a forja no universo: nada."""
    if not ((u.optional_rules("system").get("skills") or {}).get("forge") or {}) \
            or tech.get("mold") is None and tech.get("name") not in mold_table(u, tech):
        return []
    try:
        exp, got = mold_line(u, tech), R.technique_mechanics(u, tech)
    except EngineError as e:
        return [e.message]

    def same(w, g) -> bool:  # "*" = o texto que nasce do feito (when, counter, a disciplina)
        if w == "*":
            return bool(str(g or "").strip())
        if isinstance(w, dict):
            return isinstance(g, dict) and set(w) == set(g) and all(same(w[k], g[k]) for k in w)
        return w == g

    slots = sorted(v for k, v in exp.items() if k.startswith("<"))  # <ATR>, <ATR2>: qualquer atributo da ficha
    plain_w = {k: v for k, v in exp.items() if not k.startswith("<")}
    plain_g = {k: v for k, v in got.items() if not (slots and k in u.attributes)}
    if same(plain_w, plain_g) and slots == sorted(v for k, v in got.items() if slots and k in u.attributes):
        return []
    names = "+".join(tech["mold"] if isinstance(tech.get("mold"), list) else [tech.get("mold") or "da obra"])
    return [f"mechanics {json.dumps(got, ensure_ascii=False)} ≠ molde {names} Nv.{tech.get('level')} {tech.get('rank') or ''}: "
            f"{json.dumps(exp, ensure_ascii=False)}"]


def promise_issues(u, tech: dict) -> list[str]:
    """O effect que promete um número que a mechanics não tem (rules/system.json#skills.promises; DEV-20261218-SL-97)."""
    words = ((u.optional_rules("system").get("skills") or {}).get("promises") or {}).get("words") or {}
    mech = R.technique_mechanics(u, tech)
    return [f"o effect promete '{m.group(0)}' e a mechanics não tem {k}: o engine não aplica (rules/system.json#skills.promises)"
            for k, pat in words.items() if k not in mech and (m := re.search(pat, str(tech.get("effect") or ""), re.I))]


def hp_max(c: Campaign, ch: dict) -> tuple[int, int, int, int]:
    """(fórmula, piso do rank, VIT efetiva, índice do maior rank) do PV máximo (SM §6; rules/attributes.json#derived.hp_max)."""
    u = c.universe
    stats, ab = ch["stats"], ch.get("abilities") or {}
    vit, _ = R.effective_attribute(u, ch, "VIT")
    calc = u.rules("attributes")["derived"]["hp_max"].get("calc") or {}  # sem calc: a do SM (10 + 2×mod + 2×marcos)
    reserve = (calc.get("reserve_bonus") or {}).get((stats.get("mana") or {}).get("category"), 0)
    expected = (int(calc.get("base", 10)) + int(calc.get("per_vit_mod", 2)) * R.modifier(u, vit)
                + int(calc.get("per_milestone", 2)) * int(stats.get("physical_milestones", 0) or 0) + int(reserve))
    sword = (ab.get("sword") or {}).get("rank")
    arts = list((ab.get("disciplines") or {}).values()) + [sword, R.attribute_rank(u, ch)]  # o rank do atributo também (ranks.json#rank_by_attribute)
    top = max((u.rank_index(r) for r in arts if r and _rank_ok(c, r)), default=0)
    floors = u.rules("attributes")["derived"]["hp_max"].get("rank_floor") or {}
    return expected, max((v for k, v in floors.items() if u.rank_index(k) <= top), default=0), vit, top


def ac_derived(u, ch: dict) -> tuple[int, str]:
    """A CA pela conta de rules/attributes.json#derived.ac (o teto da ficha; com enforced, também o piso) e a conta por extenso."""
    agi, _ = R.effective_attribute(u, ch, "AGI")
    school, smech = R.school_mechanics(u, ch)
    school_ac = int(smech.get("ac", 0) or 0)
    equipped = set((ch.get("inventory") or {}).get("equipped", {}).values())
    armor = sum(int(i.get("ac_bonus", 0) or 0) for i in (ch.get("inventory") or {}).get("carried", []) if i.get("id") in equipped)
    mechs = [R.trait_mechanics(u, t) for t in (ch.get("abilities") or {}).get("traits", []) or [] if isinstance(t, dict)]
    # ac soma; ac_max (ver o golpe vindo) não soma entre traços: vale o maior (rules/attributes.json#derived.ac.traits)
    traits_ac = sum(int(m.get("ac", 0) or 0) for m in mechs) + max((int(m.get("ac_max", 0) or 0) for m in mechs if "ac" not in m), default=0)
    art = u.rules("attributes")["derived"]["ac"].get("rank_bonus_of")  # o domínio que defende (Naruto: o taijutsu, NSM §57-3)
    if art:
        from .checks import actor_rank  # local: checks importa o validate
    rank_ac = R.attack_bonus(u, actor_rank(ch, art, u)) if art else 0
    rank_ac = 0 if rank_ac == "narrative" else int(rank_ac)
    ceiling = 10 + R.modifier(u, agi) + rank_ac + school_ac + armor + traits_ac
    how = (f"10 + mod(AGI efetiva {agi})" + (f" + domínio {art} {rank_ac:+d}" if art else "") + f" + escola {school_ac:+d} + armadura "
           f"equipada (ac_bonus) {armor:+d} + traços {traits_ac:+d} (SM §6; rules/attributes.json#derived.ac)")
    return ceiling, how


def _validate_derived(c: Campaign, ch: dict, rep: Report, where: str) -> None:
    """Números derivados da ficha (SM §6, rules/attributes.json#derived): PV pela fórmula, CA com fonte, disciplinas,
    Touki e categoria de mana coerentes. Personagem forte é forte pela ficha, não por número solto."""
    u = c.universe
    stats, ab = ch["stats"], ch.get("abilities") or {}
    known = {d for group in u.rules("magic")["disciplines"].values() if isinstance(group, list) for d in group}
    for disc in list((ab.get("disciplines") or {})) + [p.get("discipline") for p in ab.get("heritage") or [] if isinstance(p, dict)
                                                       and p.get("discipline") != R.ANCHOR_DISCIPLINE]:
        if disc and disc not in known:
            rep.error("BAD_DISCIPLINE", f"disciplina fora de rules/magic.json#disciplines: {disc} (Herança mapeia por EFEITO numa delas, SM XI-5)", where)
    touki = ab.get("touki")
    levels = u.rules("swordsmanship")["touki"]["levels"]
    if touki is not None and touki not in levels:
        rep.error("BAD_TOUKI", f"Touki '{touki}' fora de {list(levels)} (rules/swordsmanship.json#touki)", where)
    sword = (ab.get("sword") or {}).get("rank")
    natural = any(R.trait_mechanics(u, t).get("touki_nato") for t in ab.get("traits", []) or [] if isinstance(t, dict))
    if touki in levels and not natural and (sword is None or (_rank_ok(c, sword) and u.rank_index(sword) < u.rank_index("avancado"))):
        rep.error("TOUKI_RANK", "Touki desperta com espada Avançado+ e combate real (SM §20); traço de Touki nato declara mechanics.touki_nato", where)
    expected, floor, vit, top = hp_max(c, ch)
    if stats["hp"].get("max") not in (expected, max(expected, floor)):
        hp_rule = u.rules("attributes")["derived"]["hp_max"]
        reserve = (stats.get("mana") or {}).get("category")
        how = (f"{hp_rule['formula']} (VIT efetiva {vit}, reserva {reserve})" if hp_rule.get("calc")
               else f"10 + 2×mod(VIT efetiva {vit}) + 2×marcos físicos ({stats.get('physical_milestones', 0)})")
        rep.error("HP_DERIVED", f"PV máximo {stats['hp'].get('max')} ≠ {expected} = {how}"
                                + (f", nem o piso do rank {floor}" if floor > expected else "")
                                + " (SM §6; rules/attributes.json#derived.hp_max)", where)
    elif stats["hp"]["max"] < floor:
        rep.warn("PV_BELOW_RANK_FLOOR", f"PV máximo {stats['hp']['max']} < piso {floor} do rank {u.ranks[top - 1]}: Santo+ não cai com poucos golpes "
                                        f"de quem está abaixo (SM §34; rules/attributes.json#derived.hp_max.rank_floor)", where)
    for issue in R.own_school_issues(u, ch):
        rep.error("SCHOOL_MECHANICS", f"abilities.sword.mechanics: {issue} (rules/swordsmanship.json#own_school)", where)
    ceiling, how = ac_derived(u, ch)
    if isinstance(stats.get("ac"), int) and stats["ac"] > ceiling:
        rep.warn("AC_UNSOURCED", f"CA {stats['ac']} > {ceiling} = {how}", where)
    elif isinstance(stats.get("ac"), int) and stats["ac"] < ceiling and (enforced := u.rules("attributes")["derived"]["ac"].get("enforced")):
        if enforced == "new":  # só a ficha nova nasce na conta (o apply recusa); a antiga avisa (MT, leva 287)
            rep.warn("AC_BELOW", f"CA {stats['ac']} < {ceiling} = {how}: grave stats.ac {ceiling}", where)
        else:
            rep.error("AC_DERIVED", f"CA {stats['ac']} < {ceiling} = {how}: grave stats.ac {ceiling} (no turno que muda a AGI, a "
                                    f"armadura, a escola ou o traço)", where)
    cf = u.rules("attributes").get("casual_feats")
    if cf:  # sobre-humano narrado no piso da faixa: a ficha guarda as imagens que o check mostra (SM §6)
        lo, hi = cf["images"]
        for attr in [a for a in stats.get("attributes") or {} if a in u.attributes]:  # chave de fora já é SCHEMA
            value = R.effective_attribute(u, ch, attr)[0]
            raw = (stats.get("casual_feats") or {}).get(attr) or []
            keys = (cf.get("by_skill") or {}).get(attr)
            high = R.band_index(u, value) >= int(cf["from_band"])
            by_skill = isinstance(raw, dict)  # por perícia (casual_feats.by_skill): cada uma com as suas
            images = [i for v in raw.values() for i in v or []] if by_skill else raw
            short = ([f"{k} {len(raw.get(k) or [])}" for k in keys or raw if not lo <= len(raw.get(k) or []) <= hi] if by_skill
                     else [] if lo <= len(raw) <= hi else [str(len(raw))])
            if high and short:
                rep.warn("CASUAL_FEATS_MISSING", f"{attr} {value} efetivo é '{R.attribute_band(u, value)[0]}': grave {lo}–{hi} imagens de "
                                                 f"feito casual{' por perícia' if by_skill else ''} em stats.casual_feats.{attr} (tem "
                                                 f"{', '.join(short)}; rules/attributes.json#casual_feats)", where)
            elif high and keys and not by_skill:
                rep.warn("CASUAL_FEATS_BY_SKILL", f"stats.casual_feats.{attr} é uma lista para toda perícia: separe as imagens por perícia "
                                                  f"({', '.join(keys)}), {lo}–{hi} em cada, para a mentira não sair com a imagem de presença "
                                                  f"(rules/attributes.json#casual_feats.by_skill_rule)", where)
            if high and images and not short:
                names = [b["category"] for b in u.rules("attributes")["scale_bands"]]
                written = (stats.get("casual_feats_band") or {}).get(attr)
                if written not in names or names.index(written) < R.band_index(u, value):
                    now = names[R.band_index(u, value)]
                    rep.warn("CASUAL_FEATS_STALE", f"{attr} {value} efetivo é '{now}', e as imagens de stats.casual_feats.{attr} são de "
                                                   f"{repr(written) if written else 'faixa não gravada'}: reescreva-as no piso de '{now}' e grave "
                                                   f"stats.casual_feats_band.{attr} = '{now}' (rules/attributes.json#casual_feats.band_rule)", where)
    cats = u.rules("magic")["mana_categories"]
    mana = stats.get("mana") or {}
    # o Jogador do Sistema tem o recurso pelo atributo e a categoria fixa (rules/system.json#player_mana; DEV-20261202-SL-25)
    by_int = "level" in stats and ch.get("kind") == "pc" and bool(u.optional_rules("system").get("player_mana"))
    if isinstance(mana.get("max"), (int, float)) and mana.get("category") and not by_int:
        fit = [k for k, v in cats.items() if isinstance(v, (int, float)) and v <= mana["max"]]
        best = max(fit, key=lambda k: cats[k]) if fit else min((k for k, v in cats.items() if isinstance(v, (int, float))), key=lambda k: cats[k])
        if mana["category"] != best:
            rep.warn("MANA_CATEGORY", f"mana {mana['max']} é categoria '{best}', não '{mana['category']}' (rules/magic.json#mana_categories)", where)


def _validate_monster(c: Campaign, ch: dict, rep: Report, where: str) -> None:
    """Monstro: espécie no lugar de raça; números fixos pelo rank de guilda (SM §35 Justiça Absoluta, §45)."""
    u = c.universe
    m = ch["monster"]
    if not isinstance(m, dict) or not m.get("species") or m.get("guild_rank") not in u.guild_ranks:
        rep.error("SCHEMA", f"monster exige species e guild_rank ∈ {u.guild_ranks} (SM §45)", where)
        return
    rank = m["guild_rank"]
    if "boss" in m and not isinstance(m["boss"], bool):
        rep.error("SCHEMA", f"monster.boss é true ou false, não {m['boss']!r} (rules/ranks.json#scale_resolution.boss_rounds)", where)
    if str(m["species"]).startswith("creature_"):
        entry = u.canon_get(m["species"])
        if entry is None:
            rep.error("CANON_REF", f"espécie inexistente no bestiário: {m['species']}", where)
        elif entry.get("guild_rank") and entry["guild_rank"] != rank and not m.get("stats_reason"):
            rep.error("MONSTER_RANK", f"{m['species']} é rank {entry['guild_rank']} no bestiário, não {rank} "
                                      f"(SM §45; variação exige 'monster.stats_reason')", where)
    ar = m.get("area")
    per = (u.rules("combat").get("area") or {}).get("per_target_m") or {}
    if ar is not None and not (isinstance(ar, dict) and ar.get("shape") in per and isinstance(ar.get("size"), (int, float))
                               and ar["size"] > 0):
        rep.error("SCHEMA", f"monster.area exige shape ∈ {list(per)} e size em metros (rules/combat.json#area.monster_area)", where)
    tr = ch.get("troop")
    if tr is not None:  # a tropa (rules/combat.json#troops): dono que existe e PV de uma cabeça
        own = c.character(tr.get("owner")) if isinstance(tr, dict) and tr.get("owner") else None
        if not isinstance(tr, dict) or own is None or not isinstance(tr.get("head_hp"), int) or tr["head_hp"] < 1:
            rep.error("SCHEMA", "troop exige owner (ficha que existe) e head_hp inteiro ≥ 1 (rules/combat.json#troops)", where)
        elif int(own["stats"]["hp"]["current"]) <= 0 < int(ch["stats"]["hp"]["current"]):
            rep.warn("TROOP_OWNER_DOWN", f"{tr['owner']} caído e a tropa ainda em campo: ela some com o dono; engine tropa dispensar "
                                         f"(rules/combat.json#troops.owner_down)", where)
    sh = ch.get("shadow")
    bands = ((((u.optional_rules("system") or {}).get("shadows") or {}).get("ranks") or {}).get("bands") or {})
    if isinstance(sh, dict) and sh.get("patente") in bands and c.character(sh.get("owner") or "") is not None:
        from .troops import shadow_band  # a sombra nomeada acompanha o dono (rules/system.json#shadows.scale; leva 281)

        lo, hi, _ = shadow_band(u, c.character(sh["owner"]), sh["patente"])
        top = max((v for v in ((ch.get("stats") or {}).get("attributes") or {}).values() if isinstance(v, int)), default=0)
        if not lo <= top <= hi:
            rep.warn("SHADOW_BAND", f"sombra {sh['patente']} com o maior atributo {top}, fora da faixa {lo}–{hi} pelo dono de hoje: "
                                    f"{'suba ao piso' if top < lo else 'desça ao teto ou promova'} (reason patente:<patente>:<feito>; "
                                    f"rules/system.json#shadows.scale)", where)
    if m.get("stats_reason"):
        return
    hp_range = (u.rules("checks")["threat_dc"].get(rank) or {}).get("hp")
    hp_max = ((ch.get("stats") or {}).get("hp") or {}).get("max")
    if isinstance(tr, dict) and isinstance(tr.get("head_hp"), int):  # a tropa: o PV é cabeças × head_hp; a faixa vale por cabeça (DEV-20261204-SL-45 ensaio)
        hp_max, hp_what = tr["head_hp"], "PV de uma cabeça (troop.head_hp)"
    else:
        hp_what = "PV máximo"
    if isinstance(hp_range, list) and isinstance(hp_max, (int, float)) and not hp_range[0] <= hp_max <= hp_range[1]:
        rep.error("MONSTER_STATS", f"{hp_what} {hp_max} fora da faixa {hp_range[0]}–{hp_range[1]} de uma ameaça {rank} "
                                   f"(SM §35; chefe, guardião ou espécime fora do comum vão em 'monster.stats_reason')", where)
    table = u.rules("combat")["monster_by_rank"].get(rank) or {}
    checks = (("CA", (ch.get("stats") or {}).get("ac"), table.get("ac")), ("ataque", m.get("attack"), table.get("attack")),
              ("dano", m.get("damage"), table.get("damage")))
    for label, have, want in checks:
        if have is not None and want is not None and have != want:
            rep.error("MONSTER_STATS", f"{label} {have} ≠ {want} de uma ameaça {rank} (rules/combat.json#monster_by_rank; "
                                       f"exceção em 'monster.stats_reason')", where)


def _validate_factions(c: Campaign, rep: Report, chars: dict) -> None:
    for fid, fac in c.factions().items():
        where = f"entities/factions/{fid}.json"
        for key in ("id", "name", "agenda", "clocks", "members"):
            if key not in fac:
                rep.error("SCHEMA", f"facção sem '{key}'", where)
        if "clock" in fac:  # don_asura T000199: o 'set clock.filled' criou um relógio que o tick nunca lê
            rep.error("FACTION_CLOCK_KEY", "facção não tem 'clock': o relógio dela é 'clocks' (lista) nesta ficha ou "
                                           "'powers[id=…].clock' em world/political_map.json", where)
        for m in fac.get("members", []):
            if m not in chars:
                rep.error("REF", f"membro inexistente: {m}", where)
        for clk in fac.get("clocks", []):
            if int(clk.get("filled", 0)) > int(clk.get("segments", 0)):
                rep.error("CLOCK_OVERFLOW", f"relógio {clk.get('id')} além dos segmentos", where)
        for p in company.problems(c, fac):
            rep.error("COMPANY", p, where)
    from .canon import canon_named

    for kind, docs in (("factions", c.factions()), ("characters", chars)):  # DEV-20261203-SL-36: nome da obra sem canon_ref
        for eid, doc in docs.items():
            name = (doc.get("profile") or {}).get("name") or doc.get("name") if isinstance(doc, dict) else None
            cid = None if not name or doc.get("canon_ref") or doc.get("kind") == "pc" else canon_named(c.universe, name)
            if cid:
                rep.error("CANON_UNLINKED", f"\"{name}\" é {cid} da obra sem canon_ref: set canon_ref \"{cid}\" (e o líder ou os "
                                            f"membros pelo canon get {cid})", f"entities/{kind}/{eid}.json")


def world_layer_gaps(c: Campaign) -> list[str]:
    """O que falta ao mundo em camadas (rules/domain.json#political_discipline): a camada exigida sem poder e a ficha de
    poder incompleta (rosto, ferida, relógio com o 'se ninguém impedir' no on_complete). O poder que é facção usa o relógio
    dela (entities/factions), que o tick já anda: duas fichas do mesmo relógio andariam em dobro. A casa que o PC lidera
    (leader da facção) fica de fora: rosto, ferida e 'se ninguém impedir' dela decidiriam pelo PC (AGENTS.md §13.6)."""
    rule = c.universe.rules("domain").get("political_discipline", {})
    powers = c.load("world/political_map.json", {"powers": []}).get("powers", [])
    gaps = [f"nenhum poder de {s}" for s in rule.get("layers_required", []) if not any(p.get("scale") == s for p in powers)]
    pc = c.meta.get("player_character")
    for p in powers:
        if pc and (c.faction(p.get("id") or "") or {}).get("leader") == pc:
            continue
        own = p.get("clock") if (p.get("clock") or {}).get("status") != "complete" else None  # o cheio não é relógio (R1, leva 329)
        clk = own or next((k for k in (c.faction(p.get("id") or "") or {}).get("clocks", []) if k.get("status") != "complete"), None)
        miss = [k for k in ("face", "wound") if not p.get(k)] + (["clock"] if not clk else
               [f"clock.{k}" for k in ("name", "segments", "filled", "cadence_days", "next_tick_day", "on_complete") if clk.get(k) in (None, "")])
        if miss:
            gaps.append(f"{p.get('id')} sem {', '.join(miss)}")
    return gaps


def _validate_political_map(c: Campaign, rep: Report) -> None:
    pm = c.load("world/political_map.json", {"powers": []})
    scales = c.universe.rules("domain").get("political_discipline", {}).get("scales", [])
    for p in pm.get("powers", []):
        for key in ("id", "name", "relation_to_pc", "agenda"):
            if key not in p:
                rep.error("SCHEMA", f"potência sem '{key}' (SM §30)", "world/political_map.json")
        if p.get("scale") not in scales:
            rep.error("SCHEMA", f"potência {p.get('id')}: scale '{p.get('scale')}' fora de {'/'.join(scales)}", "world/political_map.json")
        clk = p.get("clock") or {}
        if clk and int(clk.get("filled", 0) or 0) > int(clk.get("segments", 0) or 0):
            rep.error("CLOCK_OVERFLOW", f"potência {p.get('id')}: relógio além dos segmentos", "world/political_map.json")
    gaps = world_layer_gaps(c) if c.character(c.meta.get("player_character") or "") else []  # sessão zero ainda monta o mundo
    if gaps:
        rep.warn("WORLD_LAYERS", f"mundo em camadas incompleto: {'; '.join(gaps)}. Semeie pelo cânone (creation.world; em jogo, turno world.*) "
                                 f"(gm/governance.md, mapa político)", "world/political_map.json")


def _validate_relationships(c: Campaign, rep: Report, chars: dict) -> None:
    u = c.universe
    fam = u.rules("social").get("marriage_and_family", {})
    customs = set(fam.get("customs", {}))
    spouses: dict[str, dict[str, dict]] = {}
    edges_of: dict[str, set] = {}
    pc = c.meta.get("player_character")
    bond_at = int((u.rules("social").get("cast_rotation") or {}).get("bond_at_least", 2))
    for rel in c.listdir("relationships"):
        data = c.load(rel)
        src = data.get("from")
        if src not in chars:
            rep.error("REF", f"relação de entidade inexistente: {src}", rel)
            continue
        seen: set = set()
        for e in data.get("edges", []):
            tgt = e.get("to")
            if tgt not in chars:
                rep.error("REF", f"relação para entidade inexistente: {tgt}", rel)
                continue
            if tgt in seen:  # duas arestas para o mesmo par davam duas atitudes no 🫂 (relacoes_sim T000230)
                rep.error("EDGE_DUPLICATE", f"segunda aresta de {src} para {tgt}: mude a que existe (op set edges[to={tgt}].…)", rel)
            seen.add(tgt)
            bond = e.get("bond")
            if not isinstance(bond, int) or not 0 <= bond <= 5:
                rep.error("BAD_BOND", f"bond fora de 0–5: {bond} (SM §32)", rel)
            if e.get("attitude") not in ATTITUDES:
                rep.error("SCHEMA", f"attitude inválida: {e.get('attitude')!r} (vale: {', '.join(ATTITUDES)}; o matiz vai em wants)", rel)
            if e.get("romance") or e.get("conjuge") is not None:
                for who in (src, tgt):
                    ok, why = R.romance_eligible(u, chars[who], c.age_of(chars[who]))
                    if not ok:
                        rep.error("CONTENT_POLICY", f"{'casamento' if e.get('conjuge') is not None else 'romance'} envolvendo {who}: {why} "
                                                    f"(policies/content.md)", rel)
            edges_of.setdefault(src, set()).add(tgt)
            if tgt == pc and chars[src].get("kind") == "npc" and isinstance(bond, int) and bond >= bond_at:
                # NPC de vínculo é pessoa e anda sozinho (policies/npc_conduct.md, "NPC de vínculo"; NARUTO RPG 45-C-3/45-C-4)
                traj = (c.load(f"agent_state/{src}.json", {}) or {}).get("trajectory")
                if not traj:
                    rep.warn("TRAJECTORY_MISSING", f"{src} tem vínculo {bond} com o PC e nenhuma trajetória em agent_state "
                                                   f"({{procura, evita, oferece}}; 'não definida' vale, ausente não; a próxima decisão dele recusa sem ela: TRAJECTORY_DUE)", rel)
                elif isinstance(traj, str) and not traj.strip().lower().startswith("não definida"):  # recado nº 35: o diário
                    rep.warn("TRAJECTORY_MISSING", f"{src}: a trajetória é texto solto; a próxima decisão dele a reescreve como "
                                                   f"{{procura, evita, oferece}} ou recusa (TRAJECTORY_DUE; policies/npc_conduct.md, Trajetória)", rel)
                if not (chars[src].get("profile") or {}).get("unique"):
                    rep.warn("PERSON_INCOMPLETE", f"{src} tem vínculo {bond} com o PC e nenhum profile.unique (o detalhe que só "
                                                  f"essa pessoa tem)", rel)
            if e.get("conjuge") is not None:
                cj = e["conjuge"]
                if not isinstance(cj, dict) or cj.get("costume") not in customs:
                    rep.error("MARRIAGE_CUSTOM", f"casamento {src}–{tgt}: conjuge.costume ∈ {sorted(customs)} (SM §32, L-CULT §3)", rel)
                    continue
                spouses.setdefault(src, {})[tgt] = cj
    _validate_family(c, rep, chars, spouses, edges_of, fam)


def _validate_family(c: Campaign, rep: Report, chars: dict, spouses: dict, edges_of: dict, fam: dict) -> None:
    """Casa com um ou mais cônjuges (SM §32): recíproca, costume que a aceita, relação própria entre os cônjuges; filhos de pais reais."""
    poly = set(fam.get("polygamy_customs", []))
    for a, sp in spouses.items():
        rel = f"relationships/{a}.json"
        for b in sp:
            if a not in spouses.get(b, {}):
                rep.error("MARRIAGE_MUTUAL", f"{a} casado com {b}, mas {b} não registra o casamento (edges[to={a}].conjuge) (SM §32)", rel)
        if len(sp) > 1:
            mono = sorted(b for b, cj in sp.items() if cj.get("costume") not in poly)
            if mono:
                rep.error("POLYGAMY_CUSTOM", f"{a} tem {len(sp)} cônjuges, mas o casamento com {', '.join(mono)} é de costume monogâmico "
                                             f"(polígamos: {sorted(poly)}; SM §32 — o voto de Milis é sério)", rel)
            names = sorted(sp)
            for i, x in enumerate(names):
                for y in names[i + 1:]:
                    if y not in edges_of.get(x, set()) or x not in edges_of.get(y, set()):
                        rep.error("SPOUSE_PAIR", f"casa de {a}: {x} e {y} sem relação própria registrada nos dois sentidos — "
                                                 f"cada par de cônjuges é aliada, rival, irmã de escolha ou tensão (SM §32)", rel)
    cal = c.universe.calendar()
    for cid, ch in chars.items():
        prof = ch.get("profile") or {}
        birth = prof.get("birth") or {}
        for parent in prof.get("parents") or []:
            p = chars.get(parent)
            where = c.character_path(cid)
            if p is None:
                rep.error("REF", f"{cid}: pai/mãe inexistente {parent} (rules/social.json#marriage_and_family.children)", where)
                continue
            pb = (p.get("profile") or {}).get("birth")
            if pb and birth.get("year") is not None:
                at = cal_mod.age_years(cal, pb, cal_mod.absolute_day(cal, int(birth["year"]), birth.get("season", "primavera"), int(birth.get("day", 1))))
                if at < c.universe.content_adult_age():
                    rep.error("CHILD_PARENTS", f"{cid}: {parent} tinha {at} anos no nascimento (< {c.universe.content_adult_age()}) — "
                                               f"policies/content.md", where)


def _validate_knowledge(c: Campaign, rep: Report, chars: dict) -> None:
    seen = set()
    for rel in c.listdir("knowledge"):
        data = c.load(rel)
        holder = data.get("holder")
        if PurePosixPath(rel).stem != holder:
            rep.error("SCHEMA", f"holder '{holder}' ≠ nome do arquivo", rel)
        if not holder or not holder_valid(c, holder):
            rep.error("REF", f"holder inexistente: {holder}", rel)
            continue
        for item in data.get("items", []):
            iid = item.get("id")
            if not iid or iid in seen:
                rep.error("SCHEMA", f"id de conhecimento ausente ou duplicado: {iid}", rel)
            seen.add(iid)
            if not item.get("belief"):
                rep.error("SCHEMA", f"{iid}: belief obrigatório", rel)
            if item.get("source") not in SOURCES:
                rep.error("SCHEMA", f"{iid}: source inválida {item.get('source')} (vale: {', '.join(SOURCES)})", rel)
            if item.get("confidence", "high") not in CONFIDENCE:
                rep.error("SCHEMA", f"{iid}: confidence inválida {item.get('confidence')} (vale: {', '.join(CONFIDENCE)})", rel)
            if item.get("domain") == "earth":
                ch = chars.get(holder)
                if holder_kind(holder) != "entity" or ch is None or ch.get("profile", {}).get("origin") != "reincarnated":
                    rep.error("EARTH_KNOWLEDGE", f"{iid}: conhecimento da Terra fora do PC reencarnado (SM §5-A)", rel)


def _validate_agent_state(c: Campaign, rep: Report, chars: dict) -> None:
    cal = c.universe.calendar()
    pc_id = c.meta.get("player_character")
    for rel in c.listdir("agent_state"):
        stem = PurePosixPath(rel).stem
        if stem == "world":  # evento agendado com tipo inválido só falharia no tick do dia marcado (achado klein_caelwyn T000097)
            for s in c.load(rel).get("scheduled", []):
                if s.get("status") != "pending":
                    continue
                if s.get("event") and s["event"].get("type", "world") not in EVENT_TYPES:
                    rep.error("SCHEMA", f"{s.get('id')}: evento agendado com tipo inválido {s['event'].get('type')} (vale: {', '.join(EVENT_TYPES)})", rel)
                if s.get("at") is not None and s["at"] not in cal.get("day_periods", {}):
                    rep.error("SCHEMA", f"{s.get('id')}: 'at' {s['at']!r} não é período de calendar.json#day_periods", rel)
                if pc_id in ((s.get("event") or {}).get("actors") or []) and not isinstance(s.get("waits_pc"), bool):
                    rep.warn("SCHEDULED_PC_ROLE", f"{s.get('id')}: o PC em event.actors sem waits_pc espera por ele e, o dia "
                                                  f"virando sem a cena, não acontece: grave waits_pc true (cena com ele) ou "
                                                  f"false (o mundo faz sem ele: anúncio, fechamento, prazo)", rel)
                said = cal_mod.period_in(cal, s.get("description"))
                if said and s.get("at") is None:  # sem hora, vence na virada do dia (achado klein_caelwyn T000125)
                    rep.warn("SCHEDULED_NO_TIME", f"{s.get('id')}: o texto diz '{said}' e o agendado não tem 'at': grave "
                                                  f"\"at\": \"{said}\" ou ele vence à meia-noite (docs/state_format.md)", rel)
            continue
        data = c.load(rel)
        if data.get("npc") != stem or stem not in chars:
            rep.error("REF", f"agent state de NPC inexistente: {stem}", rel)
        traj = data.get("trajectory")
        if isinstance(traj, dict) and not (set(traj) <= {"procura", "evita", "oferece"} and all(isinstance(t, str) for t in traj.values())
                                           and any(t.strip() for t in traj.values())):
            rep.error("SCHEMA", f"{stem}: trajectory é {{\"procura\": \"…\", \"evita\": \"…\", \"oferece\": \"…\"}} (uma linha cada) "
                                f"ou \"não definida\" (policies/npc_conduct.md, Trajetória)", rel)
        at = (data.get("next_initiative") or {}).get("at")
        if at is not None and at not in cal.get("day_periods", {}):
            rep.error("SCHEMA", f"{stem}: next_initiative.at {at!r} não é período de calendar.json#day_periods", rel)
        for g in data.get("goals") or []:  # rules/social.json#npc_initiative.seeks (recado nº 26)
            seeks = g.get("seeks") if isinstance(g, dict) else None
            if seeks is not None and not (isinstance(seeks, dict) and seeks.get("what") and (not seeks.get("where") or c.location(seeks["where"]))):
                rep.error("SCHEMA", f"{stem}: goals[{g.get('id')}].seeks é {{\"what\": \"…\", \"where\": \"<local existente>\"}}, não "
                                    f"{json.dumps(seeks, ensure_ascii=False)} (rules/social.json#npc_initiative.seeks)", rel)
        plan = data.get("plan")  # o plan em texto quebrava o tick (achado dante_silbern T000080)
        if plan is not None and not (isinstance(plan, dict) and isinstance(plan.get("steps", []), list)
                                     and all(isinstance(s, dict) and s.get("text") for s in plan.get("steps", []))):
            rep.error("SCHEMA", f"{stem}: plan é objeto ou null, não {plan!r}: {{\"goal\": \"G…\", \"steps\": [{{\"text\": \"…\", "
                                f"\"status\": \"pending\"}}], \"current_step\": 0}} (docs/state_format.md)", rel)


def _validate_quests(c: Campaign, rep: Report, chars: dict) -> None:
    u = c.universe
    for qid, q in c.quests().items():
        where = f"quests/{qid}.json"
        for key in ("id", "title", "type", "status", "objectives"):
            if key not in q:
                rep.error("SCHEMA", f"quest sem '{key}'", where)
        if q.get("status") not in QUEST_STATUS:
            rep.error("SCHEMA", f"status de quest inválido: {q.get('status')} (vale: {', '.join(sorted(QUEST_STATUS))})", where)
        if q.get("giver") and not c.entity_exists(q["giver"]):
            rep.error("REF", f"quest de NPC inexistente: {q['giver']}", where)
        holder = q.get("accepted_by")
        if holder:
            if holder not in chars:
                rep.error("REF", f"quest aceita por inexistente: {holder}", where)
            elif q.get("type") == "guild" and q.get("rank"):
                adv_rank = (chars[holder].get("guild") or {}).get("rank")
                by = q.get("designated_by")  # quem manda designa pelo que sabe da força, não pelo posto
                if not R.can_accept_quest(u, adv_rank, q["rank"], designated=by in chars and by != holder):
                    rep.error("QUEST_RANK", f"quest {q['rank']} acima de {adv_rank}+1 (SM §21); onde o universo deixa a designação "
                                            f"passar do posto, grave designated_by <quem designou> (docs/state_format.md)", where)


def _validate_threads(c: Campaign, rep: Report) -> None:
    data = c.load("threads.json", {"threads": []})
    active = 0
    for t in data.get("threads", []):
        if t.get("nature") not in THREAD_NATURE:
            rep.error("SCHEMA", f"fio {t.get('id')}: natureza inválida", "threads.json")
        if t.get("status") not in THREAD_STATUS:
            rep.error("SCHEMA", f"fio {t.get('id')}: status inválido", "threads.json")
        if t.get("status") == "active":
            active += 1
        for who in t.get("against_pc") if isinstance(t.get("against_pc"), list) else []:  # id errado calaria o MENU_EDGE
            if not c.entity_exists(who):
                rep.error("REF", f"fio {t.get('id')}: against_pc com entidade inexistente {who}", "threads.json")
        clk = t.get("clock") or {}
        if clk and int(clk.get("filled", 0)) > int(clk.get("segments", 0)):
            rep.error("CLOCK_OVERFLOW", f"fio {t.get('id')}: relógio além dos segmentos", "threads.json")
        if t.get("mystery") and t.get("status") == "active":
            _validate_mystery(c, t, rep)
    if active < 3:
        rep.warn("FEW_THREADS", f"{active} fios ativos; o mundo aberto pede 3–5 (SM §38)", "threads.json")


def thread_anchors(c: Campaign, t: dict) -> set[str]:
    """Quem e onde é só deste fio: o related e as pessoas do 'about' dos fatos do fio (a verdade, as revelações achadas e o
    fato que cita o fio em about ou tags), menos o PC e o que está no related de outro fio ativo (o pai que está em toda
    cena). Lugar só pelo related: o lugar de um fato (a estalagem onde se achou a pista) puxava toda cena dali. Infere o
    fio do turno sem intent.thread (decisão do autor, 2026-10-27
    intent.thread e o THREAD_STALE cego; com as pessoas dos fatos, 12 cenas do Bastien e o 1º aviso no T000127)."""
    tid, m = t.get("id"), t.get("mystery") or {}
    linked = {str((m.get("truth") or {}).get("source") or "")} | {str(r.get("found") or "") for r in m.get("revelations") or []}
    out = set(t.get("related") or [])
    for f in c.load("world/facts.json", {"facts": []}).get("facts", []):
        if f.get("id") in linked or tid in (f.get("about") or []) or tid in (f.get("tags") or []):
            out |= {x for x in f.get("about") or [] if c.character(x) or c.faction(x)}
    others = {x for o in c.load("threads.json", {"threads": []}).get("threads", [])
              if o.get("id") != tid and o.get("status") == "active" for x in o.get("related") or []}
    return out - others - {tid, c.meta.get("player_character")}


def turn_touches(turn: dict, anchors: set[str]) -> bool:
    """O turno de jogo põe em cena (presente, decide, age, é alvo) alguém ou algum lugar só do fio."""
    if not anchors or ((turn.get("intent") or {}).get("type") or "").startswith(("meta.", "creation.", "world.")):
        return False
    scene, evs = turn.get("scene") or {}, [e for e in turn.get("events") or [] if not e.get("offscreen")]
    seen = {*(scene.get("present") or []), scene.get("location"), *((turn.get("intent") or {}).get("targets") or []),
            *(d.get("npc") for d in turn.get("npc_decisions") or []), *(a for e in evs for a in e.get("actors") or []),
            *(e.get("location") for e in evs)}
    return bool(anchors & seen)


def _validate_mystery(c: Campaign, t: dict, rep: Report) -> None:
    """Fio de mistério (checks.json#mystery; 88334ff:dev/plano_fios_longos.md): verdade antes das pistas, quadro e caminhos."""
    rule = R.mystery_rules(c.universe)
    m, tid = t["mystery"], t.get("id")
    truth = m.get("truth") or {}
    if not m.get("question") or not truth.get("statement") or \
            not re.fullmatch(rule.get("truth_source_pattern", r"[DFEK]\d+"), str(truth.get("source", ""))):
        rep.warn("MYSTERY_NO_TRUTH", f"fio {tid}: mistério sem pergunta central ou sem verdade com fonte (truth.source = o dado "
                                     "ou o fato que a fixou, D/F/E/K); mistério sem verdade não se apresenta como mistério", "threads.json")
    revs, opens = m.get("revelations") or [], m.get("open") or []
    lo, hi = (rule.get("revelations") or {}).get("min", 3), (rule.get("revelations") or {}).get("max", 5)
    if not lo <= len(revs) <= hi:
        rep.warn("MYSTERY_BOARD", f"fio {tid}: {len(revs)} revelações; o quadro pede de {lo} a {hi}", "threads.json")
    pending = [r for r in revs if not r.get("found")]
    for r in revs:
        if str(r.get("found") or "").startswith("@"):  # '@f<n>' é do turno; gravado assim, não aponta nada
            rep.warn("MYSTERY_BOARD", f"fio {tid}: revelação {r.get('id')} com found '{r['found']}' sem resolver: aponte o id "
                                      "do fato ou evento (F…/E…)", "threads.json")
    if pending and not 1 <= len(opens) <= int(rule.get("open_max", 3)):
        rep.warn("MYSTERY_BOARD", f"fio {tid}: {len(opens)} perguntas abertas; com revelação por achar, o quadro mostra de 1 a "
                                  f"{rule.get('open_max', 3)}", "threads.json")
    for i, q in enumerate(opens, 1):
        if not q.get("q") or not q.get("link"):
            rep.warn("MYSTERY_BOARD", f"fio {tid}: pergunta aberta Q{i} sem 'q' ou sem 'link' (como ela responde à pergunta "
                                      "central)", "threads.json")
    for r in pending:
        if not r.get("anywhere") and len(r.get("paths") or []) < int(rule.get("min_paths", 3)):
            rep.warn("REVELATION_PATHS", f"fio {tid}: revelação {r.get('id')} com {len(r.get('paths') or [])} caminhos; "
                                         f"pede {rule.get('min_paths', 3)} ou 'anywhere' (um NÃO fecha um caminho, não o fio)",
                     "threads.json")
    # Cenas mortas seguidas (cena do fio sem mudança no quadro): a próxima entrega a revelação por outro caminho.
    anchors = thread_anchors(c, t)
    dead = 0
    for rel in c.listdir("turns"):
        turn = c.load(rel)
        if turn.get("status") != "applied":
            continue
        if any(op.get("file") == "threads.json" and f"id={tid}" in str(op.get("path", "")) and "mystery" in str(op.get("path", ""))
               for op in turn.get("state_changes") or []):
            dead = 0
        elif (turn.get("intent") or {}).get("thread") == tid or \
                any(o.get("thread") == tid or tid in (o.get("fishing") or []) for o in turn.get("oracle") or []) or \
                not (turn.get("intent") or {}).get("thread") and turn_touches(turn, anchors):
            dead += 1
    if dead >= int(rule.get("dead_scenes", 2)):
        # com todas achadas, não há 'próxima revelação'
        owed = ("a próxima revelação por outro caminho" if pending else
                "avanço numa pergunta aberta do quadro ou um passo concreto rumo à verdade" +
                (f" (ou uma revelação nova ligada a uma pergunta aberta: o quadro tem {len(revs)} de {hi})" if len(revs) < hi else ""))
        rep.warn("THREAD_STALE", f"fio {tid}: {dead} cenas do fio seguidas sem mudança no quadro; a próxima cena do fio entrega "
                                 f"{owed}, com custo (o mundo age), nunca a verdade inteira (checks.json#mystery.dead_scenes)",
                 "threads.json")


def _validate_events(c: Campaign, rep: Report) -> None:
    u = c.universe
    pm_ids = {p["id"] for p in c.load("world/political_map.json", {"powers": []}).get("powers", [])}
    today = c.today()
    seen = set()
    for rel in c.listdir("events"):
        for ev in c.load(rel).get("events", []):
            eid = ev.get("id")
            if not eid or eid in seen:
                rep.error("SCHEMA", f"evento sem id ou duplicado: {eid}", rel)
            seen.add(eid)
            if ev.get("type") not in EVENT_TYPES:
                rep.error("SCHEMA", f"{eid}: tipo inválido {ev.get('type')} (vale: {', '.join(EVENT_TYPES)})", rel)
            if int(ev.get("day", 0)) > today:
                rep.error("EVENT_FUTURE", f"{eid}: evento depois do relógio", rel)
            for who in (ev.get("actors") or []) + (ev.get("witnesses") or []):
                if not c.entity_exists(who):
                    rep.error("REF", f"{eid}: entidade inexistente {who}", rel)
            if ev.get("location") and c.location(ev["location"]) is None:
                rep.error("REF", f"{eid}: local inexistente {ev['location']}", rel)
            if ev.get("hostile_to") and ev.get("faction") and ev["faction"] not in pm_ids:
                rep.error("POLITICAL_DISCIPLINE", f"{eid}: ação hostil de {ev['faction']}, ausente do mapa político (SM §30)", rel)
            _fauna_check(c, u, ev, rep, rel)


def _validate_locations(c: Campaign, rep: Report) -> None:
    opt_in.check_locations(c, rep)  # tempo rápido e relógio de lugar só nos tipos do universo (rules/world.json)
    for rel in c.listdir("world/locations"):
        priv = (c.load(rel, {}) or {}).get("private_to", [])  # rules/social.json#scene_cast.private (recado nº 26)
        if not isinstance(priv, list) or any(not c.character(str(x)) for x in priv):
            rep.error("SCHEMA", f"private_to é lista de ids de personagem (vazia = só o PC), não {json.dumps(priv, ensure_ascii=False)} "
                                f"(rules/social.json#scene_cast.private)", rel)
        band = (c.load(rel, {}) or {}).get("fauna_band")
        if band is not None and R.band_pair(c.universe, band) is None:
            rep.error("FAUNA_BAND_FORMAT", f"fauna_band {json.dumps(band, ensure_ascii=False)} não é faixa: [\"D\", \"S\"] ou "
                                           f"{{\"min\": \"D\", \"max\": \"S\"}}, ranks de rules/fauna.json#rank_order, o menor "
                                           f"primeiro; null herda do pai", rel)


def _fauna_check(c: Campaign, u, ev: dict, rep: Report, where: str) -> None:
    rank = ev.get("creature_rank")
    if ev.get("type") != "encounter" or not rank or not ev.get("location"):
        return
    if rank not in u.rules("fauna")["rank_order"]:
        rep.error("SCHEMA", f"{ev.get('id')}: creature_rank {rank} fora de rules/fauna.json#rank_order", where)
        return
    local = {}
    for lid in c.location_chain(ev["location"]):
        loc = c.location(lid) or {}
        if loc.get("fauna_band"):
            local[lid] = loc["fauna_band"]
    lo, hi, src = R.fauna_band(u, c.location_chain(ev["location"]), local)
    if hi is None and lo is None:
        return
    idx = R.fauna_rank_index(u, rank)
    if hi is not None and idx > R.fauna_rank_index(u, hi) and not ev.get("cause"):
        rep.error("FAUNA_BAND", f"{ev.get('id')}: monstro {rank} acima da faixa {lo}–{hi} de {src} sem causa (SM §45)", where)
    if lo is not None and idx < R.fauna_rank_index(u, lo) and not ev.get("cause"):
        rep.warn("FAUNA_BAND_LOW", f"{ev.get('id')}: monstro {rank} abaixo da faixa {lo}–{hi} de {src}", where)


def _validate_scene(c: Campaign, rep: Report) -> None:
    scene = c.load("scene.json", None)
    if scene is None:
        rep.error("SCHEMA", "scene.json ausente", "scene.json")
        return
    if scene.get("location") and c.location(scene["location"]) is None:
        rep.error("REF", f"cena em local inexistente: {scene['location']}", "scene.json")
    elif scene.get("location") and (c.location(scene["location"]) or {}).get("retracted"):
        rep.error("RETRACTED_IN_USE", f"a cena está em {scene['location']}, lugar que um /retcon anulou: set scene.location <onde a cena está> "
                                      f"no mesmo turno", "scene.json")
    patron = ((c.meta.get("config") or {}).get("patron") or {})
    for who in scene.get("present", []):
        ch = c.character(who)
        if ch is None:
            rep.error("REF", f"presente inexistente: {who}", "scene.json")
            continue
        # o patrono aparece de fora do mundo, sem sair do lugar dele (rules/origins.json#patron.dials.presence_form)
        if scene.get("location") and ch.get("location") != scene["location"] and who != (patron.get("id") if isinstance(patron, dict) else None):
            rep.warn("SCENE_LOCATION_MISMATCH", f"{who} está em cena em {scene['location']}, e a ficha diz {ch.get('location')}: "
                                                f"mova a ficha no turno que o leva, op set {who} location {scene['location']} (o PC "
                                                f"que viaja: travel), ou tire-o de scene.present (achado klein_caelwyn T000127)", "scene.json")
        prof = ch.get("profile") or {}
        if prof.get("sex") not in (None, "", "m", "f") and prof.get("grammatical_gender") not in ("m", "f"):
            # sem o gênero da prosa, o GM chuta pelo nome (achado dante_silbern T000138/T000146: Pernida no feminino)
            rep.warn("SEX_TREATMENT_UNSET", f"{who} está em cena com sex \"{prof['sex']}\" e sem profile.grammatical_gender: "
                                            f"pergunte ao jogador e grave m ou f (como a prosa o trata)", "scene.json")
        topics = prof.get("topics")
        if (ch.get("kind") == "npc" and prof.get("unique") and who != (patron.get("id") if isinstance(patron, dict) else None)
                and not (isinstance(topics, list) and len([t for t in topics if isinstance(t, str) and t.strip()]) >= 2)):
            # a marca sem assunto vira bordão: o LLM caricatura a conversa genérica (achado klein_caelwyn T000181–T000198)
            rep.warn("NPC_NO_TOPICS", f"{who} está em cena com profile.unique e sem 2–3 profile.topics (assuntos que a pessoa "
                                      f"puxa sozinha: ofício, opinião, preocupação; policies/npc_conduct.md, 'Marca, não bordão')",
                     "scene.json")
        if (ch.get("kind") == "npc" and ch.get("monster") is None and not ch.get("stub") and not prof.get("stance")
                and c.meta.get("player_character") in scene.get("present", []) and who != (patron.get("id") if isinstance(patron, dict) else None)):
            rep.warn("STANCE_MISSING", f"{who} está em cena com o PC sem profile.stance: o que admira, não suporta e teme (uma "
                                       f"coisa que alguém faz ou é; policies/npc_conduct.md)", "scene.json")
        if (ch.get("kind") == "npc" and ch.get("monster") is None and not ch.get("stub") and not prof.get("build")
                and R.romance_eligible(c.universe, ch, c.age_of(ch))[0]):  # criança, corpo não adulto e raça infantil ficam fora
            # o corpo vestido chega com a pessoa (recado nº 13 do Designer: na dante, 3 de 6 NPCs adultos sem compleição)
            rep.warn("BUILD_MISSING", f"{who} está em cena sem profile.build: a compleição e a proporção que se veem vestido, uma "
                                      f"linha (\"forte, ombros largos, cintura marcada sob o cinto\"), e a prosa a usa "
                                      f"(policies/content.md §2)", "scene.json")
        if portrait_applies(c, ch) and not marks_ok(ch):  # recado nº 31: de 15 fichas de mulher da dante, só a Hilda desenhável
            from .portrait import least_used

            rep.warn("PORTRAIT_MARKS", f"{who} está em cena sem profile.marks: 2 detalhes que só essa pessoa tem, de famílias "
                                       f"diferentes, nenhuma obrigatória (as menos usadas na mesa: {least_used(c, skip=who)}), e o "
                                       f"build com o grau em forma (rules/narration.json#portrait.trait_families)", "scene.json")
        if portrait_applies(c, ch) and not outfit_ok(ch):  # recado nº 33: a roupa muda, o corpo não; misturadas, a velha volta
            rep.warn("OUTFIT_MISSING", f"{who} está em cena sem profile.outfit: grave o que veste agora (peças, material, cor, "
                                       f"comprimento, calçado) e tire a roupa do appearance e do build "
                                       f"(rules/narration.json#portrait)", "scene.json")
        if body_missing(c, ch):  # recado nº 36: o corpo sob a roupa do gosto do PC, com aréolas e mamilos
            rep.warn("BODY_MISSING", f"{who} está em cena {body_missing(c, ch)}: grave o corpo sob a roupa (profile.body; "
                                     f"profile.chest com as quatro perguntas: tamanho pela régua, cor com referência, forma e "
                                     f"relevo, o que fazem) (rules/narration.json#portrait.chest)",
                     "scene.json")
        if portrait_applies(c, ch) and apparent_age_missing(c, ch):
            rep.warn("APPARENT_AGE_MISSING", f"{who} está em cena sem profile.apparent_age, e a raça dele não envelhece como a "
                                             f"humana: grave a idade que o corpo mostra (número), e a linha do NPC a diz "
                                             f"(rules/narration.json#portrait)", "scene.json")
        sword = (ch.get("abilities") or {}).get("sword")
        inv = ch.get("inventory") if isinstance(ch.get("inventory"), dict) else {}
        if (ch.get("kind") == "npc" and isinstance(sword, dict) and sword.get("rank")
                and not any(isinstance(i, dict) and i.get("weapon") for i in inv.get("carried") or [])
                and not any(R.trait_mechanics(c.universe, t).get("conjured_weapon") for t in (ch.get("abilities") or {}).get("traits") or []
                            if isinstance(t, dict))):
            # a ficha nasceu sem a arma e o attack recusa (klein 5 espadachins)
            rep.warn("NPC_UNARMED", f"{who} está em cena com espada {sword['rank']} e nenhuma arma no inventário: o attack recusaria "
                                    f"(WEAPON_NOT_CARRIED); grave a que ele tem (item com \"weapon\" em inventory.carried; espada de "
                                    f"treino = improvisada com --nonlethal)", "scene.json")
        if ch.get("stub"):
            rep.error("STUB_IN_SCENE", f"{who} entra em cena ainda como esboço: complete a ficha (aparência, atributos, "
                                       f"'stub' fora) no mesmo turno da primeira aparição (SM §6)", "scene.json")
    off = cal_mod.label_mismatch(c.universe.calendar(), scene.get("time_label") or "", c.clock)
    if off:
        rep.warn("TIME_LABEL_CLOCK", f"a cena diz uma hora e o relógio outra ({off}): avance o relógio com 'time' no turno "
                                     f"que consumiu as horas (persistir antes de narrar); rótulo velho, o próximo apply o refaz pelo relógio", "scene.json")
    # a situação que abre com a hora ("Meia-noite do dia 56, no quarto"); o resto do texto cita planos e véspera (nas 5 primeiras
    # palavras, 3 acertos e 0 falsos em 346 turnos das duas mesas; no texto todo, 47)
    situation = scene.get("situation") if isinstance(scene.get("situation"), str) else ""
    off = cal_mod.label_mismatch(c.universe.calendar(), " ".join(situation.split()[:5]), c.clock)
    if off:
        rep.warn("TIME_LABEL_CLOCK", f"scene.situation abre com uma hora e o relógio diz outra ({off}): regrave com set "
                                     f"scene.situation (o recap e a retomada partem dela)", "scene.json")
    menu = scene.get("pending_menu")
    from .narration import menu_size

    lo, hi = menu_size(c)
    if menu and not lo <= len(menu.get("options", [])) <= hi:
        rep.warn("MENU_SHAPE", f"menu deveria ter de {lo} a {hi} opções + a livre (rules/narration.json#menu_size)", "scene.json")


def _validate_memory(c: Campaign, rep: Report) -> None:
    data = c.load("memory/persistent.json", {"items": []})
    seen = set()
    for item in data.get("items", []):
        if item.get("id") in seen or not item.get("id"):
            rep.error("SCHEMA", f"memória persistente com id inválido: {item.get('id')}", "memory/persistent.json")
        seen.add(item.get("id"))
        if item.get("kind") not in MEMORY_KINDS:
            rep.error("SCHEMA", f"{item.get('id')}: kind inválido", "memory/persistent.json")
        imp = item.get("importance")
        if not isinstance(imp, int) or not 1 <= imp <= 10:
            rep.error("SCHEMA", f"{item.get('id')}: importância fora de 1–10", "memory/persistent.json")


def _validate_facts_rumors(c: Campaign, rep: Report) -> None:
    facts = c.load("world/facts.json", {"facts": []})
    ids = [f.get("id") for f in facts.get("facts", [])]
    if len(ids) != len(set(ids)):
        rep.error("SCHEMA", "fatos com id duplicado", "world/facts.json")
    # a resposta do oráculo vale para sempre como fato (gm/oracle.md); achado klein_caelwyn T000112: 14 sumiram
    have = {f.get("statement") for f in facts.get("facts", [])}
    lost = sorted({t["turn"] for t in (c.load(rel) for rel in c.listdir("turns")) if t.get("status") == "applied"
                   for o in t.get("oracle") or [] if f"{o.get('question')} → {o.get('answer')}" not in have})
    if lost:
        rep.warn("ORACLE_FACT_MISSING", f"resposta de oráculo sem fato em {', '.join(lost)}: grave num turno meta.ledger com "
                                        f"facts: [{{\"oracle_of\": \"<turno>\"}}] (uma por turno)", "world/facts.json")
    for r in c.load("world/rumors.json", {"rumors": []}).get("rumors", []):
        for reach in r.get("reach", []):
            if c.location(reach.get("to")) is None:
                rep.error("REF", f"rumor {r.get('id')}: local inexistente {reach.get('to')}", "world/rumors.json")


STATE_SEAL = "state_seal.json"
SEALED_DIRS = ("entities/", "world/", "relationships/", "quests/", "knowledge/", "agent_state/", "events/", "memory/")


def body_hash(data) -> str:
    """O hash do conteúdo (a formatação do arquivo não conta), o mesmo do selo do turno."""
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def sealed_state(rel: str) -> bool:
    return rel.endswith(".json") and (rel.startswith(SEALED_DIRS) or rel in ("threads.json", "scene.json"))


def stage_state_seal(c, extra: tuple = ()) -> None:
    """O apply guarda o hash de cada arquivo de estado que grava (leva 133: em 24 de 57 sessões de jogo o Mestre editou o
    estado por fora do engine, e só o turno tinha selo). ``extra``: os arquivos que o fix --adopt aceita como estão."""
    seal = dict(c.load(STATE_SEAL, {}) or {})
    seal.update({rel: body_hash(c.load(rel)) for rel in [*c.staged_files(), *extra] if sealed_state(rel) and c.exists(rel)})
    c.stage(STATE_SEAL, seal)


def state_seal_issues(c) -> list[str]:
    """Os arquivos de estado que mudaram depois do último apply que os gravou: edição por fora do engine (AGENTS.md §4)."""
    return sorted(rel for rel, h in (c.load(STATE_SEAL, {}) or {}).items() if c.exists(rel) and body_hash(c.load(rel)) != h)


def turn_seal(turn: dict) -> str:
    """Hash do registro sem o próprio selo, pelo conteúdo (a formatação do arquivo não conta)."""
    body = json.loads(json.dumps({k: v for k, v in turn.items() if k != "seal"}, ensure_ascii=False))
    return hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def seal_issue(meta: dict, turn: dict) -> str | None:
    """Turno aplicado com selo (ou do `sealed_from` em diante) cujo conteúdo mudou depois do apply (AGENTS.md §4).
    Os turnos de antes do selo ficam como estão (decisão do autor, 2026-10-18), e o aplicado à mão (`applied: manual`,
    sem Python) não tem selo: o validate audita o conteúdo dele."""
    tid = str(turn.get("turn"))
    since = meta.get("sealed_from")
    if turn.get("seal") is None and (turn.get("applied") == "manual" or not (since and tid >= since)):
        return None
    if turn.get("status") != "applied":
        return None
    if turn.get("seal") == turn_seal(turn):
        return None
    return (f"turno {tid} aplicado foi alterado depois do apply (o selo não confere): restaure o arquivo do git; se o "
            f"original se perdeu, reconstrua o registro e rode `turn reseal <c> {tid} --reason \"…\"` com o /retcon aprovado")


def _validate_turns(c: Campaign, rep: Report) -> None:
    by_id = {}
    for rel in c.listdir("turns"):
        t = c.load(rel)
        by_id[PurePosixPath(rel).stem] = t
        if t.get("status") not in TURN_STATUS:
            rep.error("SCHEMA", f"status de turno inválido: {t.get('status')}", rel)
        if t.get("status") == "proposed":
            rep.warn("PENDING_TURN", f"turno {t.get('turn')} proposto e não aplicado: aplique ou descarte", rel)
        issue = seal_issue(c.meta, t)
        if issue:
            rep.error("TURN_TAMPERED", issue, rel)
    # abaixo do contador, todo turno foi aplicado ou descartado: registro sumido ou proposto é sobrescrita
    counter = int(c.meta["counters"]["turn"])
    for n in range(1, counter):
        tid = f"T{n:06d}"
        t = by_id.get(tid)
        if t is None or t.get("turn") != tid or t.get("status") not in ("applied", "discarded"):
            what = "sumiu" if t is None else f"é {t.get('turn')} {t.get('status')}"
            rep.error("TURN_TAMPERED", f"{tid} está abaixo do contador ({counter}), mas o registro {what}: um turno fechado foi "
                                       f"sobrescrito ou apagado; restaure o arquivo do git", f"turns/{tid}.json")
