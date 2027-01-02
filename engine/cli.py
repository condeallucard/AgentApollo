"""Interface de linha de comando do engine.

Saída humana por padrão; ``--json`` devolve o envelope
``{"ok": bool, "errors": [...], "warnings": [...], "data": {...}}``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from . import __version__
from . import calendar as cal_mod
from . import canon as canon_mod
from . import checks
from . import combat
from . import dice as dice_mod
from . import lookup
from . import memory
from . import oracle
from . import rules as R
from . import sm_rules
from . import turns
from .apply import ValidationFailed, apply_turn
from .campaign import Campaign
from .errors import EngineError
from .knowledge import knowledge_of, who_knows
from .newcamp import new_campaign
from .universe import get_universe
from .validate import validate_campaign


def _safe(fn, *a):
    try:
        return fn(*a)
    except Exception:  # a ajuda nunca derruba a mensagem de erro
        return ""


def _out(args, ok: bool, data=None, text: str = "", errors=None, warnings=None) -> int:
    errors = errors or []
    warnings = warnings or []
    uid = _safe(lambda: Campaign.open(args.campaign).universe.id) if errors and getattr(args, "campaign", None) else None
    for e in errors:  # 📚 o doc que explica a recusa, se a mensagem não aponta
        try:
            see = lookup.see_for(e, uid or None)
        except Exception:  # a ajuda nunca derruba a mensagem de erro
            see = ""
        if see:
            e["see"] = see
        elif (gist := _safe(lookup.rule_gist, e)):
            e["rule_gist"] = gist
    if getattr(args, "json", False):
        # sem indentação: o mesmo dado com ~27% menos bytes no contexto do Mestre (knows --json: 40 -> 29 KB, leva 132)
        print(json.dumps({"ok": ok, "errors": errors, "warnings": warnings, "data": data}, ensure_ascii=False))
    else:
        if text:
            print(text)
        for w in warnings:
            print(f"⚠️  [{w.get('code')}] {w.get('message')}" + (f" ({w['where']})" if w.get("where") else ""))
        for e in errors:
            print(f"❌ [{e.get('code')}] {e.get('message')}" + (f" ({e['where']})" if e.get("where") else "")
                  + (f"\n   📚 {e['see']} (engine rules {e['code']})" if e.get("see") else "")
                  + (f"\n   📚 {e['rule_gist']} (inteiro: engine rules {e['rule_gist'].split(': ')[0]})" if e.get("rule_gist") else ""),
                  file=sys.stderr)
    return 0 if ok else 1


# ---------------------------------------------------------------- comandos
def cmd_new(args) -> int:
    path = new_campaign(args.id, universe=args.universe, preset=args.preset, title=args.title, pc=args.pc)
    return _out(args, True, {"path": path}, f"✅ campanha criada em {path}. Próximo: skill rpg-start-campaign (criar o PC no 1º turno).")


def cmd_status(args) -> int:
    c = Campaign.open(args.campaign)
    data = memory.recap(c)
    pc = data["pc"]
    text = (f"{data['campaign']['title']} · {data['date']} · rev {data['campaign']['revision']} · {pc['name']} em {pc['location']}"
            + (f" · {pc['speed']}" if pc.get("speed") else ""))
    return _out(args, True, data, text)


def cmd_recap(args) -> int:
    c = Campaign.open(args.campaign)
    data = memory.recap(c)
    return _out(args, True, data, memory.recap_text(data))


def cmd_validate(args) -> int:
    c = Campaign.open(args.campaign)
    rep = validate_campaign(c)
    text = "✅ campanha válida" if rep.ok else f"❌ {len(rep.errors)} erro(s)"
    return _out(args, rep.ok, {"errors": len(rep.errors), "warnings": len(rep.warnings)}, text, rep.errors, rep.warnings)


MEDIA_WORDS = re.compile(r"\b(tv|televis|telejornal|jornal|not[íi]cia|canal|entrevist|celular|feed|story|rede social|hashtag|em alta|post(ar|ei|o|a)?\b)", re.I)


def cmd_turn_new(args) -> int:
    c = Campaign.open(args.campaign)
    turns.refuse_outside_edits(c)
    if args.option is not None:
        args.input = turns.option_input(c, args.option, args.input or "")
    nxt = f"turns/{turns.next_turn_id(c)}.json"
    review = None  # o pente fino avisa e não trava (autor 21/11: a revisão obrigatória gastava muito uso); o proposto de antes passa
    if not (args.type or "").startswith(("meta.", "creation.", "world.")) and not c.exists(nxt):
        review = memory.world_review_gate(c)
    tid, existed = turns.new_turn(c, args.input or "", args.type or "")
    path = c.path(f"turns/{tid}.json")
    if existed:
        return _out(args, True, {"turn": tid, "file": str(path), "existing": True}, f"↩️  {tid} já existe (proposto): {path}")
    from . import rules as R

    offstage = (args.type or "").startswith("meta.")  # ajuste de mesa não é cena: régua, NPCs e lugar eram ~7 KB num config (leva 110)
    cfg = c.meta.get("config") or {}
    pc = c.character(c.meta.get("player_character") or "") or {}
    ruler = R.scale_ruler(c.universe, pc) if pc.get("stats") and not offstage else []
    header = turns.header_line(c, c.load(f"turns/{tid}.json"))
    text = (f"📝 {tid} criado: {path}\n🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): {header} · "
            f"{turns.clock_span(c, {})} (a hora que a prosa diz sai daqui, não do turno anterior: NARRATED_HOUR)")
    if review:
        text += f"\n🔎 {review}"
    if dirty := turns.rules_edited_outside():
        text += (f"\n⛔ RULES_EDITED_OUTSIDE: {', '.join(dirty[:5])}{' …' if len(dirty) > 5 else ''} mudou sem commit na árvore da mesa. "
                 f"O Mestre não edita regra nem engine (AGENTS.md §2): volte o arquivo (git checkout -- <arquivo>) e anote o pedido "
                 f"em dev/achados.md; se a mudança é do Dev ou do autor, ela vai num commit")
    if (args.type or "").startswith("creation.npc"):  # o 1º lote do elenco caía inteiro nisto (piloto cego 2, PC2-20261112-03)
        text += ("\n👥 NPC adulto nasce com profile.marks (2+, de famílias diferentes), profile.outfit, altura e o corpo "
                 "(rules/narration.json#portrait); money só em quem divide a bolsa do PC (rules/economy.json#npc_money)")
    n = 0 if offstage else turns.actions_in(args.input or "")
    if n > 1:
        text += (f"\n✂️ {n} ações na fala do jogador: a rolagem fica presa ao turno, então dividir (um turno por decisão) é "
                 f"agora, antes de rolar; junto, é um turno composto enxuto")
    from .apply_narrative import speech_intent

    if not offstage and (said := speech_intent(args.input or "")):  # a intenção de fala saía em resumo (DEV-20261123-03)
        text += (f"\n🗣️ Fala do PC na entrada («{said.group(0).strip()[:60]}»): ele a diz em travessão, na voz dele, numa frase "
                 f"mínima; o recado contado na prosa recusa (PC_SPEECH_INDIRECT)")
    if ruler:  # a régua chega ao narrador a cada turno, não só no recap (impacto cotidiano, SM §6; narrar no rank, SM §35)
        text += "\n📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo; o teto que o jogador declara vale, TM-20):\n" + "\n".join(f"   {r}" for r in ruler)
        where = c.load("scene.json", {}).get("location")
        if crowd := R.crowd_line(c.universe, pc, c.location(where) if where else None):
            text += "\n" + crowd
    patron = None if offstage else R.patron_ruler(c.universe, cfg.get("patron"))
    if patron:  # a forma do patrono também a cada turno: o DNA só é lido no início da sessão (achado klein_caelwyn T000089)
        text += f"\n🌌 Régua do {patron}"
    gift = None if offstage else R.gift_ruler(c.universe, cfg.get("patron"), pc)
    if gift:
        text += f"\n🧠 Dádiva viva: {gift}"
    if cues := c.load(f"turns/{tid}.json").get("sage_cues"):  # o que ela diz agora; o apply cobra (SAGE_SILENT)
        from .grimoire import sage_line
        text += "\n" + sage_line(c, cues)
    from .festival import door_line
    if door := (None if offstage else door_line(c.universe, pc)):
        text += f"\n{door}"
    soul = None if offstage else R.soul_ruler(c.universe, cfg.get("background"))
    if soul:  # a voz da alma também (achado klein_caelwyn T000101)
        text += f"\n🎭 {soul}"
    if not offstage and c.load_text("memory/narration_dna.md", "").strip():  # o resumo da conversa perde o estilo
        text += "\n🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)"
    if not offstage:  # o perfil só saía no recap e se perdia na sessão longa (medido em 2026-11-23: itálico 19%, cheiro 44% na don)
        from .paths import agents_dir

        prof = agents_dir() / "author_profile.json"
        dirs = json.loads(prof.read_text(encoding="utf-8")).get("directives") or [] if prof.exists() else []
        if ids := [str(d.get("id") or "").split(";")[0].strip() for d in dirs if d.get("id")]:  # o id antigo leva a fonte depois do ';'
            text += f"\n🎯 Como o autor joga (agents/author_profile.json; o recap o mostra inteiro; vence a DNA): {' · '.join(ids)}"
    from . import grimoire

    prev_id = f"T{int(tid[1:]) - 1:06d}"
    prev = c.load(f"turns/{prev_id}.json", {}) if c.exists(f"turns/{prev_id}.json") else None
    shown = lookup.table_hits(c, (prev or {}).get("player_input") or "")
    material = lookup.table_hits(c, args.input or "")
    for e in material:  # o material da mesa chega na hora do assunto, não por "leia X" (dante T000110)
        see = ", ".join(f"campaigns/{c.root.name}/{s}" for s in e.get("see", []))
        if e.get("card") and e not in shown:  # o conteúdo na saída: 1 em 4 arquivos apontados era aberto (dante, leva 109)
            text += f"\n📎 Da mesa (vence a obra; campaigns/<c>/gm/index.json): {e['card']}\n   fonte, para o detalhe: {see}"
        elif e.get("card"):
            text += f"\n📎 O mesmo material do {prev_id} (o cartão de lá vale): {see}"
        else:
            text += (f"\n📎 Material desta mesa sobre o assunto (o índice da mesa, campaigns/<c>/gm/index.json): " + see
                     + (f" · {e['note']}" if e.get("note") else "") + " — leia antes de resolver e narrar")
    if not offstage and (c.universe.rules("social").get("press") or {}).get("channels") and MEDIA_WORDS.search(args.input or ""):
        from .opt_in import media_text  # a grade chega quando o jogador liga a TV ou abre o celular (autor, 01/12)

        text += "\n" + media_text(c)
    if not offstage:  # os da obra que o assunto chama (DEV-20261203-SL-36): a entrada e o lugar; o turno anterior não se repete
        where = c.load("scene.json", {}).get("location")
        here = " · ".join((c.location(x) or {}).get("name") or "" for x in c.location_chain(where))
        before = ((prev or {}).get("player_input") or "") + " " + str((prev or {}).get("narrative") or "").split("\n", 1)[0]
        if cast := lookup.canon_cast_line(c, f"{args.input or ''} · {here}", before):
            text += "\n" + cast
    if not offstage:
        from . import civic, coalition, company, fame, night, shop
        from .opt_in import daily_post_line, homeland_line, interview_due, interview_line

        text += "".join("\n" + interview_line(d) for d in interview_due(c))
        for line in filter(None, (daily_post_line(c), homeland_line(c), fame.turn_line(c), company.turn_line(c), civic.turn_line(c), coalition.turn_line(c), night.turn_line(c), shop.turn_line(c),
                                  shop.sale_line(c, args.input or ""))):
            text += "\n" + line
    if offstage:  # o 📎 fica: o ajuste pode tocar o material da mesa
        text += "\n🗂️ Turno de mesa (meta.*): sem régua, NPCs, lugar nem dívidas de cena; o próximo turno de jogo os traz"
        return _out(args, True, {"turn": tid, "file": str(path), "header": header, "table_material": material, "offstage": True}, text)
    seed = lookup.seed_hit(c, args.input or "", pc)  # a atividade com resultado que volta a servir (leva E)
    if seed and (lookup.seed_hit(c, (prev or {}).get("player_input") or "", pc) or {}).get("id") != seed["id"]:
        text += "\n" + lookup.seed_card(seed)
    for line in grimoire.hint(c, prev, c.load("scene.json", {}).get("present") or []):  # o que se viu entra no mesmo turno
        text += "\n" + line
    from .genealogy import tree_line

    if tree := tree_line(c, c.load("scene.json", {}).get("present") or []):  # o papel NPC decide com o laço (plano Tensura §2)
        text += "\n" + tree
    from .sm_rules import jurisdiction_lines

    scn = c.load("scene.json", {})
    for line in jurisdiction_lines(c, scn.get("present") or [], scn.get("location")):  # a Igreja em Ars (DEV-20261123-01)
        text += "\n" + line
    from .apply_sheet import ATTITUDE_HOW, attitude_hint
    from .world import attitude_due, domain_first_scene

    if due := attitude_due(c, skip=tid):  # a cena do contato fechou: o apply recusa sem a revisão (rules/social.json#attitude_review)
        text += (f"\n🫂 A cena do contato fechou: reveja neste turno o que cada NPC acha do PC; {ATTITUDE_HOW} (ATTITUDE_STALE):"
                 + "".join(f"\n   {attitude_hint(c, n, d, tid)}" for n, d in sorted(due.items())))
    from .apply_sheet import INTIMATE_HOW, intimate_hint
    from .world import intimate_due

    if due := intimate_due(c, skip=tid):  # a cena íntima com o PC fechou: o apply recusa sem a revisão (rules/social.json#intimate_review)
        text += (f"\n🫂 A cena íntima com o PC fechou: grave neste turno o que cada NPC descobriu com ele e o vínculo; {INTIMATE_HOW} (INTIMATE_STALE):"
                 + "".join(f"\n   {intimate_hint(c, n, d, tid)}" for n, d in sorted(due.items())))
    elif due := intimate_due(c, skip=tid, now=("?", None)):  # aberta: o turno que sai do dia ou do lugar já a revê (don T000093)
        text += ("\n🫂 A cena íntima com o PC está aberta: se este turno sai do dia ou do lugar, a revisão vai nele (INTIMATE_STALE):"
                 + "".join(f"\n   {intimate_hint(c, n, d, tid)}" for n, d in sorted(due.items())))

    if first := domain_first_scene(c, c.load("scene.json", {}).get("location")):  # recado nº 37 B4
        text += "\n" + first
    every = int((c.universe.rules("checks").get("roll_streak") or {}).get("every") or 0)
    streak = turns.rollless_streak(c) if every else 0
    if streak and streak % every == 0:  # decisão do autor, 2026-10-26: a cada 6 (klein 4 vezes em 161 turnos de jogo, dante 4 em 92)
        text += (f"\n🎲 {streak} turnos de jogo seguidos sem dado, oráculo nem ⚖️: cena com resistência ou incerteza pede check "
                 f"(--vs quem resiste); o que a ficha passa sem dado mostra a ⚖️ do scale (rules/checks.json#roll_streak)")
    # reagir não é escolher (decisão do autor, 2026-10-27)
    from .world import ceiling_over
    window = int((c.universe.rules("social").get("initiative_ceiling") or {}).get("window") or 0)
    every_n = int((c.meta.get("config") or {}).get("npc_initiative_every_turns", 3) or 0)
    loads, top, over = ceiling_over(c)  # over: janelas seguidas no teto, até o último turno
    if over and (over - 1) % window == 0:
        text += (f"\n🏠 Teto de iniciativa: {loads[0]} dos últimos {window} turnos de jogo com iniciativa de NPC (o piso é 1 a cada "
                 f"{every_n}): a casa empurra mais que o mundo. Iniciativa nova em cena só de quem tem prazo que vence agora; o resto "
                 f"espera ou vira montagem, e o menu traz uma saída. Responder ao que um NPC trouxe não é escolher o arco "
                 f"(gm_conduct.md §3; rules/social.json#initiative_ceiling)")
    stay = c.universe.rules("narration").get("long_stay") or {}
    same = stay.get("same_day") or {}
    pace = (c.universe.rules("narration").get("pace") or {}).get(str((c.meta.get("config") or {}).get("pace") or ""))
    if isinstance(pace, dict) and pace.get("same_day_turns"):  # o ritmo da mesa troca a contagem do dia (recado nº 30)
        same = {"turns": pace["same_day_turns"], "every": pace.get("every") or same.get("every")}
    stayed, here = turns.stay_streak(c) if stay.get("turns") else (0, "")
    sameday = turns.day_streak(c) if same.get("turns") else 0
    hit = lambda n, r: bool(r.get("turns")) and n >= int(r["turns"]) and (n - int(r["turns"])) % int(r.get("every") or 1) == 0  # noqa: E731
    why = ([f"{stayed} turnos de jogo seguidos em {(c.location(here) or {}).get('name') or here}"] if hit(stayed, stay) else []) + (
        [f"{sameday} turnos de jogo no mesmo dia"] if hit(sameday, same) else [])
    if why and not (c.load("world/encounter.json", {}) or {}).get("active"):  # uma linha só, fora de combate (recado nº 26)
        nxt = turns.next_clock(c)
        text += (f"\n🚪 {' e '.join(why)}: o menu traz uma saída que caiba no lugar (outro lugar, dormir, a semana de treino, "
                 f"pular até o próximo compromisso, um fio parado; na masmorra, voltar à superfície), dizendo o que espera o PC e "
                 f"o que anda sem ele" + (f"; o que vence enquanto isso: {nxt}" if nxt else "")
                 + "; ficar é escolha do jogador quando havia saída (rules/narration.json#long_stay)")
    from .apply_narrative import long_day_turn
    if long := long_day_turn(c):  # o apply cobra no menu (MENU_DAY); o 🚪 sozinho dava 2 saídas em 19 (P-09)
        text += (f"\n🕰️ Dia longo: {long}º turno de jogo neste dia. O menu traz uma opção que vira o dia e a marca com "
                 f"menu --day <n>, ou --day-skip \"<porquê>\" quando a cena pede ficar; luta e cena íntima não pedem (MENU_DAY)")
    from .domain import faceless_opposition
    faceless = faceless_opposition(c) if int(tid[1:]) % 10 == 0 else []
    if faceless:
        text += (f"\n🎭 Oposição sem rosto: {', '.join(faceless)}. Sem NPC com ficha e agent_state, o mundo vivo e o 🫂 não a "
                 f"alcançam, e o ato público que a atinge passa sem reação: dê um rosto num turno world.* (face = id do NPC, "
                 f"ou membro em entities/factions/<id>.json; gm/governance.md, mapa político)")
    from .memory import checkpoint_line, cited_lines, fixed_lines, npc_lines, place_lines, session_long_line
    for line in (session_long_line(c, every=10), checkpoint_line(c)):
        if line:
            text += f"\n{line}"
    fixed = fixed_lines(c)
    text += "".join(f"\n{line}" for line in fixed)
    npcs = npc_lines(c)  # o que cada NPC quer e lembra, como o PC já vai (rules/social.json#npc_in_scene)
    text += "".join(f"\n{line}" for line in npcs)
    from .npc_sheet import sheet_lines

    text += "".join(f"\n{line}" for line in sheet_lines(c))  # a ficha viva (rules/social.json#npc_sheet)
    place = place_lines(c)  # quem vive no lugar e não está na cena (lugar vivo)
    text += "".join(f"\n{line}" for line in place)
    cited = cited_lines(c, args.input or "")  # quem a fala do jogador traz de fora da cena
    text += "".join(f"\n{line}" for line in cited)
    from .sm_rules import fame_due, fame_due_label, reward_due_label, rewards_due

    due = rewards_due(c)
    if due:  # a dívida chega ao turno, não só ao recap: em 93 turnos os feitos foram pagos só com eco (achado klein_caelwyn T000093)
        text += ("\n🎁 Recompensa devida (rules/rewards.json; algo que muda a ficha, no rank do feito): "
                 + " · ".join(reward_due_label(c, d) for d in due))
    fame = fame_due(c)
    if fame:  # o rumor que chegou e não mexeu na fama (achado dante T000176–T000179): o 2º turno de cena recusa
        text += ("\n📢 Fama devida (rules/social.json#fame.due; grave a fama ali ou quite o rumor, o 2º turno recusa): "
                 + " · ".join(fame_due_label(d) for d in fame))
    return _out(args, True, {"turn": tid, "file": str(path), "header": header, "table_material": material, "pc_ruler": ruler, "patron_ruler": patron, "soul_ruler": soul, "fixed": fixed,
                             "npcs": npcs, "place": place, "cited": cited, "rewards_due": due, "fame_due": fame, "roll_streak": streak,
                             "initiative_load": loads[0] if loads else 0, "stay": stayed, "same_day": sameday,
                             "briefing": text}, text)  # o 🌱, o 🫂 e o 🧠 só existem no texto: o driver --json os perdia (leva E LE-02)


def cmd_turn_add(args) -> int:
    pieces = list(args.piece)
    if pieces[-1:] == ["--json"]:  # o REMAINDER engole o --json do fim da linha
        pieces.pop()
        args.json = True
    c = Campaign.open(args.campaign)
    if len(pieces) == 1 and pieces[0].startswith("@"):  # arquivo UTF-8: o pipe do PowerShell 5.1 troca acento por '?'
        try:
            with open(pieces[0][1:], encoding="utf-8") as fh:
                lines = fh.read().splitlines()
        except OSError as exc:
            raise EngineError("BAD_PIECE", f"{pieces[0]}: {exc}") from None
    else:
        # um argumento só é o pedaço inteiro entre aspas
        lines = [pieces[0] if len(pieces) == 1 else pieces] if pieces else sys.stdin.read().splitlines()
    try:
        res = turns.add_pieces(c, lines)
    except ValidationFailed as exc:
        return _out(args, False, None, f"❌ lote recusado; nada gravado no {turns.next_turn_id(c)}", exc.report.errors, exc.report.warnings)
    text = [f"✅ {res['added']} pedaço(s) no {res['turn']}" + (", somados ao que já estava (refazer: turn reset)" if res["summed"] else "")]
    text += [f"   {r}" for r in res["refs"]]  # todos os eventos do turno com o @n, para citar o certo
    text += [f"⏳ pendente (já estava no turno, o retrato da ficha que o dado acabou de rolar, ou o menu que a narração traz): [{e['code']}] {e['message']}"
             for e in res["pending"]] or ["   o turno já passa no apply"]
    text.append(f"🧭 Cabeçalho: {res['header']} · {res['clock']}")
    text += res["tick"]  # o mundo que o apply grava (o skip que paga o PC), antes da prosa
    text += res["signatures"]
    text += res["look"]  # o retrato do card da obra (canon_ref) que a ficha copia
    text += res["race"]  # a raça do NPC novo: o dado da demografia ou a escolha do Mestre (rules/races.json#demography)
    text += res["sheet"]  # os dados da ficha nova, antes da prosa: 💗 as marcas do corpo, 💞 o degrau (rules/social.json#npc_sheet)
    text += res["domain"]  # a primeira cena num domínio do PC: a pauta e os tratados com a data (recado nº 37 B4)
    if res["npcs_entering"]:  # quem entra na cena neste turno: o 🫂 do turn new não o mostrou
        text.append("🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):")
        text += res["npcs_entering"]
    return _out(args, True, res, "\n".join(text), warnings=res["warnings"])


def cmd_fix(args) -> int:
    import shlex

    c = Campaign.open(args.campaign)
    rest, op = list(args.op), []
    while rest:  # o REMAINDER engole as opções que vêm depois da campanha: --ooc, --adopt e --json saem daqui
        x = rest.pop(0)
        if x in ("--ooc", "--adopt") and rest:
            value = rest.pop(0)
            if x == "--ooc":
                args.ooc = value
            else:
                args.adopt = (args.adopt or []) + [value]
        elif x == "--json":
            args.json = True
        else:
            op.append(x)
    if not args.ooc:
        raise EngineError("BAD_PIECE", "fix pede --ooc \"<o pedido do jogador, nas palavras dele>\"")
    lines = [op] if op else [] if args.adopt else [shlex.split(line) for line in sys.stdin.read().splitlines()
                                                    if line.strip() and not line.lstrip().startswith("#")]
    try:
        res = turns.fix_now(c, args.ooc, [x[1:] if x[:1] == ["op"] else x for x in lines], adopt=args.adopt)
    except ValidationFailed as exc:
        return _out(args, False, None, "❌ correção recusada; nada gravado (o turno meta foi descartado)", exc.report.errors, exc.report.warnings)
    return _out(args, True, dict(res), f"✅ {res['turn']} (meta.config, OOC) aplicado → revisão {res['revision']}\n"
                                       f"   arquivos: {', '.join(res['written'])}", warnings=res.get("warnings"))


def cmd_ooc(args) -> int:
    """O que o engine não sabe fazer: o achado [DEV] no fim de dev/achados.md e a linha de OOC para o jogador (leva 133: o
    caminho curto no lugar do JSON à mão)."""
    from datetime import date

    from .paths import repo_root

    c = Campaign.open(args.campaign)
    rel = "dev/achados.md"
    path = repo_root() / rel
    if not path.exists():
        raise EngineError("NO_FINDINGS_FILE", f"{rel} não existe: diga ao jogador em OOC e guarde o achado no fim da sessão")
    turn = c.meta.get("current", {}).get("turn") or "—"
    line = (f"- {date.today().isoformat()} · {c.root.name}/{turn} · {args.what.strip()}"
            + (f" · esperado: {args.expected.strip()}" if args.expected else "") + " **[DEV]** (engine ooc)\n")
    text = path.read_text(encoding="utf-8")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + ("" if text.endswith("\n") else "\n") + line)
    ooc = f"OOC: o engine ainda não faz isto: {args.what.strip()}. Anotei para o Dev ({rel}); seguimos sem isso."
    return _out(args, True, {"finding": line.strip(), "ooc": ooc}, f"📝 {rel}: achado anotado\n💬 diga ao jogador: {ooc}")


def cmd_turn_discard(args) -> int:
    c = Campaign.open(args.campaign)
    tid = turns.discard_turn(c, args.turn)
    return _out(args, True, {"turn": tid}, f"🗑️  {tid} descartado")


def cmd_turn_reset(args) -> int:
    c = Campaign.open(args.campaign)
    tid = turns.reset_turn(c, args.turn)
    return _out(args, True, {"turn": tid}, f"↩️  {tid} de volta ao começo (rolagens, feitiços e oráculo ficam)")


def cmd_turn_reseal(args) -> int:
    c = Campaign.open(args.campaign)
    tid = turns.reseal_turn(c, args.turn, args.reason or "")
    return _out(args, True, {"turn": tid}, f"🔏 {tid} selado de novo (motivo gravado em resealed)")


def cmd_apply(args) -> int:
    c = Campaign.open(args.campaign)
    try:
        res = apply_turn(c, args.turn)
    except ValidationFailed as exc:
        return _out(args, False, None, "❌ turno recusado; nada foi gravado", exc.report.errors, exc.report.warnings)
    if res.get("already_applied"):
        return _out(args, True, dict(res), f"↩️  {res['turn']} já estava aplicado (idempotente)")
    lines = [f"✅ {res['turn']} aplicado → revisão {res['revision']}", f"   arquivos: {', '.join(res['written'])}"]
    a = res["assigned"]
    if a["events"]:
        lines.append(f"   eventos: {', '.join(a['events'])}")
    if a["knowledge"]:
        lines.append(f"   conhecimento: {knowledge_by_holder(c, a['knowledge'])}")
    tick = res.get("world_tick")
    if tick:
        lines += [f"   {r}" for r in tick["report"]]
        lines += [f"   ▶ pendente: {p}" for p in tick["pending"]]
    if st := res.get("skip_stop"):
        lines.append(f"⏸️  o skip parou no dia {st['day']} ({st['asked_until'] - st['day']} dia(s) antes do pedido): {st['why']}; "
                     f"jogue o que é do PC e, se o jogador quiser, siga com time advance --kind time.skip")
    return _out(args, True, dict(res), "\n".join(lines), warnings=res.get("warnings"))


def knowledge_by_holder(c: Campaign, ids: list[str]) -> str:
    """Os K… do turno com o dono: o DM punha na decisão da NPC um K do PC (achado do replay da poda, T000206)."""
    owner = {i.get("id"): c.load(rel).get("holder") for rel in c.listdir("knowledge") for i in c.load(rel).get("items", [])}
    groups: dict[str, list[str]] = {}
    for kid in ids:
        groups.setdefault(owner.get(kid) or "?", []).append(kid)
    return " · ".join(f"{h} {', '.join(ks)}" for h, ks in groups.items())


def cmd_scale(args) -> int:
    res = checks.run_scale(Campaign.open(args.campaign), args.actor, args.rank_of, vs=args.vs, vs_rank=args.vs_rank,
                           potency=args.potencia, boss=args.chefe)
    return _out(args, True, res, res["line"])


def _loose(c: Campaign, args) -> list[dict]:
    """Rolagem sem --turn fica só no dice/log, fora de turno."""
    if args.turn:
        return []
    tid = turns.next_turn_id(c)
    rel = f"turns/{tid}.json"
    hint = f"o {tid} está proposto: --turn {tid}" if c.exists(rel) and c.load(rel).get("status") == "proposed" else "`turn new` antes"
    return [{"code": "ROLL_UNATTACHED", "message": f"sem --turn o dado fica só no dice/log; se é da cena, {hint} na próxima "
                                                   f"rolagem, e esta vale como saiu (rolar de novo é escolher dado): cite o "
                                                   f"id do dice/log na resolution"}]


def cmd_check(args) -> int:
    c = Campaign.open(args.campaign)
    mode = "adv" if args.adv else "dis" if args.dis else "normal"
    if args.ve_mascara:  # ver através da máscara do PC (rules/checks.json#mask.probe)
        if not args.skill or args.disputa or args.dc and not str(args.dc).startswith("vs:"):
            raise EngineError("BAD_ARGS", "--ve-mascara <id do PC> --skill intuicao|percepcao [--motivo \"<o que viu>\"], sem --dc nem --disputa")
        res = checks.run_mask_probe(c, args.actor, args.ve_mascara, args.skill, turn=args.turn, motive=args.motivo)
        return _out(args, True, res, "\n".join(x for x in (res["line"], res["provenance"], res.get("tie"), res["mask"]) if x),
                    warnings=_loose(c, args))
    if args.vs and not args.dc and not args.disputa:
        args.dc = f"vs:{args.vs}"  # --vs sozinho já diz quem resiste
    if args.disputa or not args.dc:
        if not (args.disputa and args.vs) or args.dc:
            raise EngineError("BAD_ARGS", "diga quem resiste: --vs <id> (= --dc vs:<id>), --dc <forma> (mundo:C, vs:<quem>…) "
                                          "ou --disputa <caso> --vs <id>")
        res = checks.run_contest(c, args.actor, args.disputa, args.vs, attr=args.attr, vs_attr=args.vs_attr, rank_of=args.rank_of,
                                 vs_rank_of=args.vs_rank_of, mode=mode, purpose=args.purpose or "", turn=args.turn,
                                 opening=args.abertura)
        return _out(args, True, res, "\n".join(x for x in (res["line"], res["provenance"], res.get("tie"), res.get("effect"), res.get("stun")) if x),
                    warnings=_loose(c, args))
    repeat = _repeat(c, args)
    res = checks.run_check(c, args.actor, args.attr, args.dc, rank_of=args.rank_of, mode=mode, vs=args.vs, vs_rank=args.vs_rank,
                           bonus=args.bonus, purpose=args.purpose or "", turn=args.turn, use_pool=args.pool,
                           skill=args.skill, domain=args.domain, tecnica=args.tecnica, apara=args.apara, tecnica_alvo=args.tecnica_alvo,
                           why=args.why, listener=args.ouvinte, declared=args.declarou, resist=args.resiste, opening=args.abertura,
                           hiding=args.ocultacao, encoberto=args.encoberto, sem_faro=args.sem_faro,
                           intent=args.intencao)
    if res["roll"].get("form") == "disputa":  # a perícia da disputa (skills.*.contest) rolou d20 contra d20
        return _out(args, True, res, "\n".join(x for x in (res["line"], res["provenance"], res.get("tie"), res.get("effect"), res.get("stun"))
                                               if x), warnings=_loose(c, args) + repeat)
    pc, present = c.meta.get("player_character"), set(c.load("scene.json", {}).get("present") or [])
    share = (args.skill in (c.universe.rules("checks").get("shared_reading") or {}).get("skills", []) and args.actor != pc
             and {args.actor, pc} <= present)
    res["shared"] = f"👁️ {pc} está na cena: pode ler o mesmo, se o jogador quiser (pergunte ou ponha no menu; rules/checks.json#shared_reading)" \
        if share else None
    crit = c.universe.rules("checks").get("crit_effect")
    rid = res["roll"].get("id") or "r<n>"
    res["crit"] = "⭐ " + crit["how"].replace("<r>", rid) if crit and args.skill and res["roll"].get("degree") == "critical_success" else None
    from .grimoire import analysis_note  # o exame do dono sai pela dádiva viva (SAGE_ANALYSIS; leva 189)
    res["sage"] = analysis_note(c, args.actor, args.skill, args.attr)
    return _out(args, True, res, "\n".join(x for x in (res["line"], res["provenance"], res.get("defense"), res.get("casual"), res.get("band"),
                                                       res["scale"], res["crit"], res.get("informs"), res.get("failure"), res["shared"], res["sage"]) if x),
                warnings=_loose(c, args) + repeat)


def _repeat(c: Campaign, args) -> list[dict]:
    """Uma rolagem por ação (rules/checks.json#forms.social_vs_sheet): a mesma perícia de quem age contra quem resiste já
    rolada no turno. Aviso, não recusa: duas ações iguais no mesmo turno podem existir (o Demiurgus mede antes)."""
    spec = str(args.dc or "").split(":", 1)
    if not (args.turn and args.skill and spec[0] == "vs" and len(spec) > 1):
        return []
    from .apply import turn_rel
    rolls = (c.load(turn_rel(c, args.turn), {}) or {}).get("rolls") or []
    same = [r.get("id") for r in rolls if r.get("actor") == args.actor and r.get("skill") == args.skill
            and r.get("resisted_by") == spec[1]]
    return [{"code": "CHECK_REPEAT", "message": f"{args.actor} já rolou {args.skill} contra {spec[1]} neste turno ({', '.join(map(str, same))}): "
                                                f"uma rolagem por ação; a de antes vale como saiu, e esta só se é outra ação"}] if same else []


def cmd_cast(args) -> int:
    from . import magic

    c = Campaign.open(args.campaign)
    kw = dict(chant=args.chant, silent=args.silent, release=args.release, metodo=args.metodo, power=args.power, ambiente=args.ambiente)
    if args.escala or args.mana is not None:  # falar a magia: o engine escolhe rank e sobrecarga (rules/magic.json#speaking)
        if args.overcharge is not None:
            raise EngineError("BAD_ARGS", "com --escala ou --mana o engine escolhe a sobrecarga: tire --overcharge")
        staged = c.load(f"turns/{args.turn}.json", {}).get("state_changes") or [] if args.turn else None
        rank, oc = magic.route_cast(c, args.caster, args.discipline, rank=args.rank, escala=args.escala, mana=args.mana, staged=staged, **kw)
    elif args.rank:
        rank, oc = args.rank, args.overcharge or 1
    else:
        raise EngineError("BAD_ARGS", "diga o efeito pedido (--escala) ou o rank do feitiço (--rank)")
    kw.update(overcharge=oc, forma=args.forma, velocidade=args.velocidade, verso=args.verso, nome=args.nome, sem_nome=args.sem_nome,
              invocado=args.invocado)
    if args.turn:
        res = magic.cast_on_turn(c, args.turn, args.caster, args.discipline, rank, **kw)
    else:
        res = magic.plan_cast(c, args.caster, args.discipline, rank, **kw)
    lines = [res["check"]["line"], res["check"]["provenance"]] if res.get("check") else []
    lines += [res["line"], res["provenance"]]
    if args.escala:
        u = c.universe
        heal = u.rules("magic").get("healing_table") or {}
        heals = args.discipline in heal.get("applies_to", [])  # cura não é devastação
        what = [f"{t}: {d}" for t, d in (("dano/área", None if heals else (u.rules("ranks").get("impact_scale") or {}).get(args.escala)),
                                         ("obra", None if heals else ((u.rules("ranks").get("work_scale") or {}).get(args.escala) or {}).get("instant")),
                                         ("cura", heal.get(args.escala) if heals else None)) if d]
        lines.append(f"📐 efeito pedido {args.escala}: " + " · ".join(what) + " (narrar nesse tamanho)")
    power = (res.get("cast") or {}).get("heritage_power") or args.power  # o que o cast gravou (magic.json#speaking.power)
    used = [p for p in ((c.character(args.caster) or {}).get("abilities") or {}).get("heritage") or []
            if isinstance(p, dict) and p.get("discipline") == args.discipline and power in (None, p.get("name"))]
    res["signature"] = magic.signature_line(c, used[0]) if len(used) == 1 else None  # só a do poder conhecido
    lines += [res["signature"]] if res["signature"] else []
    warns = [{"code": "MANA", "message": w} for w in res["warnings"]]
    return _out(args, True, res, "\n".join(lines), warnings=warns)


def cmd_resource(args) -> int:
    """Operações do recurso que só um universo liga (engine/resource.py; Demiurgus T-047, T-048, T-066)."""
    from . import resource

    c = Campaign.open(args.campaign)
    if args.op == "estoque":
        res = resource.stock(c, args.who, args.action or "", int(args.amount or 0), turn=args.turn)
    elif args.op == "transferir":
        res = resource.transfer(c, args.who, args.to, int(args.amount or 0), fit=args.encaixe, absorb=args.absorver, turn=args.turn)
    else:
        res = resource.body_price(c, args.who, args.power, int(args.stage or 0), turn=args.turn)
    return _out(args, True, res, res["line"], warnings=[{"code": "RESOURCE", "message": w} for w in res.get("warnings", [])])


def cmd_clash(args) -> int:
    from . import resource

    res = resource.clash(Campaign.open(args.campaign), args.a, args.b, energy_a=args.energia_a, energy_b=args.energia_b)
    return _out(args, True, res, res["line"])


def cmd_org(args) -> int:
    """As cinco qualidades de uma organização a partir dos insumos (Demiurgus T-033; rules/domain.json#organization_qualities)."""
    from .domain import org_qualities

    c = Campaign.open(args.campaign)
    rule = c.universe.rules("domain").get("organization_qualities")
    if not rule:
        raise EngineError("RESOURCE_RULE_ABSENT", "este universo não tem rules/domain.json#organization_qualities")
    fac = c.factions().get(args.faction)
    if fac is None:
        raise EngineError("REF", f"facção inexistente: {args.faction}")
    res = org_qualities(rule, fac.get("insumos") or {})
    notes = " · ".join(f"{q} {v['note']}" for q, v in res.items())
    line = f"🏯 {fac.get('name', args.faction)}: {notes} (a nota sai dos insumos: rules/domain.json#organization_qualities)"
    return _out(args, True, res, line)


def cmd_initiative(args) -> int:
    c = Campaign.open(args.campaign)
    res = combat.run_initiative(c, [a.strip() for a in args.actors.split(",") if a.strip()], turn=args.turn)
    return _out(args, True, res, res["line"], warnings=_loose(c, args))


def _damage_head(res: dict) -> str:
    """O total do dano e o PV que fica na primeira linha: a sobra vem numa linha 🎲 à parte e o 💥 no fim, e a saída cortada
    (head) escondia a soma (achado shaka T000094: 6d8 = 21 na primeira linha, 3d8 = 21 da sobra abaixo, gravado 114 → 72)."""
    boom = [ln[2:].strip() for ln in str(res.get("line") or "").splitlines() if ln.startswith("💥 ")]
    if not boom or not res.get("damage"):
        return res["line"]
    taken = res.get("taken")
    return (f"🧮 dano {res['damage']}" + (f", leva {taken}" if taken is not None and taken != res["damage"] else "")
            + f" (a soma dos 🎲 de dano, a sobra junto) · {boom[-1]}\n" + res["line"])


def cmd_attack(args) -> int:
    c = Campaign.open(args.campaign)
    mode = "adv" if args.adv else "dis" if args.dis else "normal"
    if args.cast:  # o feitiço que ataca a CA: o acerto é o check e o dano sai do cast do turno (achado dante T000185)
        bad = [f for f in ("weapon", "attr", "discipline", "tecnica", "esquiva", "protetor", "defesa_total", "oportunidade", "sem_ferir",
                           "adv", "dis") if getattr(args, f)]
        if bad or not args.turn:
            raise EngineError("BAD_ARGS", "--cast precisa de --turn e não leva " + ", ".join("--" + b.replace("_", "-") for b in bad) +
                              " (a escala dá vantagem pelo rank; ninguém esquiva feitiço, só a Quebra de Feitiço apara: --apara)"
                              if bad else "--cast precisa de --turn (o cast é do turno proposto)")
        res = combat.run_spell_attack(c, args.attacker, args.target, args.cast, turn=args.turn, nonlethal=args.nonlethal,
                                      apara=args.apara, tecnica_alvo=args.tecnica_alvo, cupula=args.cupula, opening=args.abertura)
        return _out(args, True, res, _damage_head(res), warnings=_loose(c, args))
    res = combat.run_attack(c, args.attacker, args.target, weapon=args.weapon, attr=args.attr, mode=mode, turn=args.turn,
                           nonlethal=args.nonlethal, discipline=args.discipline, tecnica=args.tecnica, apara=args.apara,
                           esquiva=args.esquiva, tecnica_alvo=args.tecnica_alvo, protetor=args.protetor,
                           defesa_total=args.defesa_total, oportunidade=args.oportunidade, sem_ferir=args.sem_ferir,
                           cupula=args.cupula, cabecas=args.cabecas, porte=args.porte, opening=args.abertura)
    return _out(args, True, res, _damage_head(res), warnings=_loose(c, args))


def cmd_area(args) -> int:
    from . import area

    c = Campaign.open(args.campaign)
    res = area.run_area(c, args.attacker, [x.strip() for x in args.alvos.split(",") if x.strip()], turn=args.turn, cast=args.cast,
                        shape=args.forma, size=args.tamanho)
    return _out(args, True, res, res["line"])


GIFT_LINE = ('{"id": "<chefe ou sombra>", "dons": [{"mold": "<#shadows.gifts.molds>", "name": "…", "effect": "…", "when": "…", "counter": "…"}], '
             '"personality": "…", "voice": "…", "wants": "…", "bond": {"to": "<sombra>", "kind": "amiga|rival", "why": "…"}}')


def cmd_troop(args) -> int:
    from . import troops

    c = Campaign.open(args.campaign)
    if args.acao == "extrair":
        if not args.dono or not args.alvos:
            raise EngineError("BAD_ARGS", "extrair pede --dono e --alvos <id morto>,<tropa morta>:<cabeças>")
        names = dict(x.split("=", 1) for x in args.nomear or [] if "=" in x)
        if len(names) != len(args.nomear or []):
            raise EngineError("BAD_ARGS", "--nomear <id do morto>=<Nome>")
        res = troops.extract(c, args.dono, [x.strip() for x in args.alvos.split(",") if x.strip()], turn=args.turn, names=names,
                             into=args.tropa)
        return _out(args, True, res, res["line"])
    if args.acao == "dom":
        from . import gifts

        if args.nivelar:
            if not args.dono:
                raise EngineError("BAD_ARGS", "dom --nivelar pede --dono")
            res = gifts.raise_all(c, args.dono, turn=args.turn)
            return _out(args, True, res, res["line"])
        text = Path(args.arquivo).read_text(encoding="utf-8") if args.arquivo else sys.stdin.read()
        try:
            records = [json.loads(x) for x in text.splitlines() if x.strip()]
        except json.JSONDecodeError as exc:
            raise EngineError("BAD_ARGS", f"dom: um JSON por linha ({exc}); {GIFT_LINE}") from None
        if not records:
            raise EngineError("BAD_ARGS", f"dom: nada na entrada; {GIFT_LINE}")
        res = gifts.give(c, records, turn=args.turn)
        return _out(args, True, res, res["line"])
    if not args.tropa:
        raise EngineError("BAD_ARGS", f"{args.acao} pede --tropa")
    if args.acao == "trocar":
        if not args.dono:
            raise EngineError("BAD_ARGS", "trocar pede --dono e --tropa (a sombra nomeada ou a tropa de sombra)")
        res = troops.exchange(c, args.dono, args.tropa, turn=args.turn)
        return _out(args, True, res, res["line"])
    if args.acao == "refazer":
        if not args.dono:
            raise EngineError("BAD_ARGS", "refazer pede --dono e --tropa (a tropa de sombra ou a sombra nomeada)")
        res = troops.remake(c, args.dono, args.tropa, args.n, turn=args.turn)
        return _out(args, True, res, res["line"])
    if args.acao == "chamar":
        if not args.dono or not args.n:
            raise EngineError("BAD_ARGS", "chamar pede --dono e --n")
        res = troops.call(c, args.dono, args.tropa, args.n, turn=args.turn, trait=args.traco, species=args.especie,
                          patente=args.patente, name=args.nome)
    else:
        res = troops.dismiss(c, args.tropa, args.n, turn=args.turn)
    return _out(args, True, res, res["line"])


def cmd_train(args) -> int:
    c = Campaign.open(args.campaign)
    if args.jutsu:
        res = checks.run_learn(c, args.actor, args.art, args.weeks, args.jutsu, turn=args.turn, tutor=args.tutor, fonte=args.fonte,
                               clones=args.clones or 0)
    else:
        res = checks.run_train(c, args.actor, args.art, args.weeks, turn=args.turn, tutor=args.tutor)
    return _out(args, True, res, res["line"])


def cmd_narration(args) -> int:
    from . import narration

    c = Campaign.open(args.campaign)
    if args.depth:
        rep = narration.depth(c, args.last)
        return _out(args, True, rep, narration.depth_text(rep))
    rep = narration.audit(c, [args.turn] if args.turn else None, args.last)
    return _out(args, True, rep, narration.audit_text(rep))


def cmd_domain(args) -> int:
    from . import domain

    c = Campaign.open(args.campaign)
    if args.season:
        plan = domain.season_plan(c, args.domain)
        if args.turn:
            domain.attach_season(c, args.turn, plan)
        line = domain.treasury_line(c.load(f"world/domains/{args.domain}.json"), plan["record"]["tesouro_depois"])
        return _out(args, True, plan, domain.season_text(plan, c.universe.money_label) + f"\n   na prosa: {line}")
    r = domain.domain_report(c, args.domain)
    return _out(args, True, r, domain.domain_text(r, c.universe.money_label))


def cmd_company(args) -> int:
    from . import company, house

    c = Campaign.open(args.campaign)
    moves = [m for m in ("depositar", "sacar", "programa", "parar", "aceitar", "recusar", "trunfo") if getattr(args, m)]
    if moves:
        if len(moves) > 1 or not args.faction or not args.turn:
            raise EngineError("BAD_ARGS", "uma decisão por vez: company <c> <fac> --<decisão> … --turn T")
        got = house.run_move(c, {"fid": args.faction, "move": moves[0], "value": getattr(args, moves[0]), "type": args.vira or args.tipo, "text": args.texto, "people": args.gente,
                                 "country": args.pais}, args.turn)
        return _out(args, True, got, "\n".join(got["lines"]))
    if not args.cycle:
        return _out(args, True, {"companies": {k: f["company"] for k, f in company.mine(c).items()}, "leverage": company.open_leverage(c)},
                    company.text(c, args.faction))
    if not args.faction or not args.turn:
        raise EngineError("BAD_ARGS", "company --cycle pede a facção e --turn T")
    got = company.run_cycle(c, args.faction, args.turn)
    return _out(args, True, got, "\n".join(got["lines"]))


def cmd_civic(args) -> int:
    from . import civic

    c = Campaign.open(args.campaign)
    moves = [m for m in ("apoiar", "contra", "aceitar", "recusar") if getattr(args, m)]
    if not moves:
        return _out(args, True, civic.state(c), civic.text(c))
    if len(moves) > 1 or not args.turn:
        raise EngineError("BAD_ARGS", "uma decisão por vez, com --turn T")
    got = civic.run_move(c, {"move": moves[0], "value": getattr(args, moves[0]), "text": args.texto, "test": args.teste, "trump": args.trunfo}, args.turn)
    return _out(args, True, got, "\n".join(got["lines"]))


def cmd_coalition(args) -> int:
    from . import coalition

    c = Campaign.open(args.campaign)
    if args.pagar:
        args.raide = args.pagar
    moves = [m for m in ("entrar", "mandar", "convencer", "pagar") if getattr(args, m)]
    if not moves:
        return _out(args, True, coalition.state(c), coalition.text(c))
    if len(moves) > 1 or not args.turn or not args.raide:
        raise EngineError("BAD_ARGS", "uma decisão por vez, com --raide <id> e --turn T")
    who = getattr(args, moves[0])
    got = coalition.run_move(c, {"raid": args.raide, "move": moves[0], "who": who if isinstance(who, str) and moves[0] != "pagar" else None, "text": args.texto,
                                 "test": args.teste, "entre": args.entre}, args.turn)
    return _out(args, True, got, "\n".join(got["lines"]))


def cmd_group(args) -> int:
    from . import group

    c = Campaign.open(args.campaign)
    given = {"abrir": args.abrir, "comprar": args.comprar, "vender": args.vender, "ipo": args.ipo, "investidor": args.investidor,
             "frente": args.frente, "economia": args.economia, "passe": args.passe}
    moves = [k for k, v in given.items() if v]
    if not moves:
        return _out(args, True, {fid: f["capital"] for fid, f in group.groups(c).items()}, group.text(c))
    if len(moves) > 1 or not args.turn:
        raise EngineError("BAD_ARGS", "um negócio por vez, com --turn T")
    move = moves[0]
    fid = given[move] if move in ("abrir", "comprar", "vender", "economia") else group.house(c)
    got = group.run(c, move, {"fid": fid, "pct": args.pct, "size": args.porte, "country": args.pais, "seller": args.de, "buyer": args.para,
                              "investor": args.investidor, "demand": args.exige, "kind": args.frente, "hunter": args.passe,
                              "amount": args.luvas if args.passe else args.capital,
                              "mood": args.momento, "cause": args.causa}, args.turn)
    return _out(args, True, got, "\n".join(got["lines"]))


def cmd_fame(args) -> int:
    from . import domain, fame

    c = Campaign.open(args.campaign)
    if args.marco:
        if not args.turn:
            raise EngineError("BAD_ARGS", "fame --marco pede --onde, --porque e --turn T")
        got = fame.run_mark(c, args.marco, args.onde, args.porque, args.fatos, args.turn)
        return _out(args, True, got, "\n".join(got["lines"]))
    return _out(args, True, c.load("world/fame.json", {"regions": {}}), domain.fame_text(c))


def cmd_roll(args) -> int:
    c = Campaign.open(args.campaign) if args.campaign else None
    mode = "adv" if args.adv else "dis" if args.dis else "normal"
    res = checks.run_roll(c, args.expr, mode=mode, purpose=args.purpose or "", turn=args.turn, use_pool=args.pool,
                          why=args.why or "")
    return _out(args, True, res, res["line"])


def cmd_reach(args) -> int:
    from . import opt_in

    c = Campaign.open(args.campaign)
    res = opt_in.reach_band(c, args.poster, args.rank or "", args.origin, turn=args.turn, channel=args.channel)
    return _out(args, True, res, res["line"])


def cmd_reroll(args) -> int:
    from . import opt_in

    c = Campaign.open(args.campaign)
    res = opt_in.run_reroll(c, args.turn, args.roll, de=args.de)
    return _out(args, True, res, res["line"])


def cmd_bet(args) -> int:
    from . import opt_in

    c = Campaign.open(args.campaign)
    res = opt_in.run_bet(c, args.actor, args.game, args.stake, turn=args.turn)
    return _out(args, True, res, res["line"])


def cmd_board(args) -> int:
    from . import opt_in

    c = Campaign.open(args.campaign)
    if args.pais:
        from .portals import abroad
        text = abroad(c, args.pais)
        return _out(args, True, {"country": args.pais, "text": text}, text)
    text = opt_in.board_text(c, args.table)
    return _out(args, True, c.load("world/board.json", {}), text)


def cmd_shop(args) -> int:
    from . import shop

    c = Campaign.open(args.campaign)
    if not (args.reforco or args.melhoria or args.unica or args.vender):
        return _out(args, True, {}, shop.text(c))
    if not args.turn:
        raise EngineError("TURN_REQUIRED", "a compra grava no turno aberto: --turn T")
    got = shop.sell(c, [p.strip() for p in args.vender.split(",") if p.strip()], args.turn) if args.vender \
        else shop.reinforce(c, args.reforco, [p.strip() for p in (args.pecas or "").split(",") if p.strip()], args.turn) if args.reforco \
        else shop.upgrade(c, args.melhoria, args.turn, args.atributo) if args.melhoria else shop.buy_unique(c, args.unica, args.turn)
    return _out(args, True, got, "\n".join(got["lines"]))


def cmd_haul(args) -> int:
    from .portals import haul

    got = haul(Campaign.open(args.campaign), args.places, args.turn)
    return _out(args, True, got, "\n".join(got["lines"]))


def cmd_night(args) -> int:
    from . import night

    c = Campaign.open(args.campaign)
    given = [(args.ranks or "").upper().split(",") if args.ranks else None, args.onde.split(",") if args.onde else None, args.max]
    got = night.run(c, args.turn, *given) if args.turn else night.preview(c, *given)
    return _out(args, True, got, "\n".join(got["lines"]))


def cmd_media(args) -> int:
    from . import opt_in

    c = Campaign.open(args.campaign)
    if not (c.universe.rules("social").get("press") or {}).get("channels"):
        return _out(args, False, {}, "este universo não tem imprensa (rules/social.json#press.channels)")
    m = opt_in.media(c)
    data = {"where": m["where"], "channels": {k: [i.get("id") for i in v] for k, v in m["channels"].items()},
            "phone": [i.get("id") for i in m["phone"]], "trending": [i.get("id") for i in m["trending"]]}
    return _out(args, True, data, opt_in.media_text(c))


def cmd_crowd(args) -> int:
    c = Campaign.open(args.campaign)
    res = checks.run_crowd(c, args.local, args.pede, incentive=args.incentivo, reach=args.alcance, who=args.quem, turn=args.turn,
                           why=args.why)
    return _out(args, True, res, res["line"])


def cmd_oracle(args) -> int:
    c = Campaign.open(args.campaign)
    res = oracle.run_oracle(c, args.likelihood, args.question, why=args.why, turn=args.turn, seen=args.seen,
                            thread=args.thread, serves=args.serves, fame=args.fame)
    from .grimoire import analysis_note  # o fio investigado com a dádiva viva: ela lê o que o oráculo pôs no mundo (leva 189)
    note = analysis_note(c, thread=args.thread)
    return _out(args, True, res, res["line"] + (f"\n{note}" if note else ""), warnings=res["warnings"] + _loose(c, args))


def cmd_time_advance(args) -> int:
    c = Campaign.open(args.campaign)
    from .external import current
    if ext := current(c):
        raise EngineError("EXTERNAL_SCOPE", f"a cena externa com {', '.join(ext['with'])} está aberta: o mundo para até "
                                            f"session return {c.root.name}")
    minutes = int(args.minutes or 0) + int(args.hours or 0) * 60 + int(args.days or 0) * int(c.universe.calendar()["minutes_per_day"])
    try:
        res = turns.advance_time(c, minutes, kind=args.kind, note=args.note, training=args.training, hours_per_day=args.hours_per_day)
    except ValidationFailed as exc:
        return _out(args, False, None, "❌ tick recusado; nada foi gravado", exc.report.errors, exc.report.warnings)
    tick = res.get("world_tick") or {"report": [], "pending": []}
    lines = [f"⏭️  {cal_mod.label(c.universe.calendar(), c.clock)} ({res['turn']}, rev {res['revision']})"]
    lines += [f"   {r}" for r in tick["report"]] or ["   (nada venceu)"]
    lines += [f"   ▶ pendente: {p}" for p in tick["pending"]]
    if st := res.get("skip_stop"):
        lines.append(f"⏸️  o skip parou no dia {st['day']} ({st['asked_until'] - st['day']} dia(s) antes do pedido): {st['why']}; "
                     f"jogue o que é do PC e, se o jogador quiser, siga com time advance --kind time.skip")
    return _out(args, True, dict(res), "\n".join(lines), warnings=res.get("warnings"))


def cmd_knows(args) -> int:
    c = Campaign.open(args.campaign)
    items = knowledge_of(c, args.holder)
    if args.about:  # o saber de um NPC antigo passa de 200 itens
        word = args.about.lower()
        items = [i for i in items if word in [str(a).lower() for a in i.get("about") or []] or word in str(i.get("belief") or "").lower()]
    if args.last:  # o K cresce com o tempo; o do grupo vem depois do próprio na lista
        items = sorted(items, key=lambda i: int(re.sub(r"\D", "", str(i.get("id"))) or 0))[-args.last:]
    text = "\n".join(f"{i.get('id')} [{i.get('source')}{'·via ' + i['via'] if i.get('via') else ''} · {i['_holder']}] {i.get('belief')}"
                     + ("" if i.get("accurate", True) else "  (crença falsa)") + ("  (segredo)" if i.get("secret") else "")
                     for i in items) or "(nada)"
    return _out(args, True, {"holder": args.holder, "items": items}, text)


def cmd_who_knows(args) -> int:
    c = Campaign.open(args.campaign)
    found = who_knows(c, args.ref)
    text = "\n".join(f"{f['holder']}: {f['item'].get('id')} {f['item'].get('belief')}" for f in found) or "(ninguém)"
    return _out(args, True, {"ref": args.ref, "holders": found}, text)


def cmd_rules(args) -> int:
    from .paths import campaigns_dir

    target, camp, note = list(args.target), args.campaign, ""
    # 'rules klein_orleans sombra' buscava a palavra 'klein_orleans' no MT: o 1º alvo que é mesa vale como --campaign (ensaio da leva 281)
    if not camp and not args.universe and target and (campaigns_dir() / target[0] / "campaign.json").exists():
        camp, target = target[0], target[1:]
    uid = Campaign.open(camp).meta.get("universe") if camp else args.universe
    if uid is None and target:  # sem mesa nem universo: diz qual leu e as outras, que o Mestre do SL achava 'não existe' no MT
        others = sorted({Campaign.open(d.name).meta.get("universe") for d in campaigns_dir().iterdir()
                         if (d / "campaign.json").exists() and not d.name.startswith("_")} - {None})
        note = (f"📚 sem --campaign: busca no universo padrão; as mesas daqui usam {', '.join(others)} "
                f"(engine rules --campaign <mesa> <assunto>)" + chr(10)) if len(others) > 1 else ""
    data, text = lookup.show(" ".join(target), uid or "mushoku_tensei")
    return _out(args, True, data, note + text)


def cmd_find(args) -> int:
    res = lookup.find(Campaign.open(args.campaign), " ".join(args.term), limit=args.limit)
    return _out(args, True, res, lookup.find_text(res))


def cmd_session(args) -> int:
    c = Campaign.open(args.campaign)
    if args.action == "review":
        rev = memory.session_review(c)
        return _out(args, True, rev, memory.session_review_text(rev))
    if args.action == "external":
        from . import external
        res = external.open_scene(c, [w for w in (args.with_ or "").split(",") if w])
        return _out(args, True, res, external.brief(c))
    if args.action == "return":
        from . import external
        res = external.return_scene(c)
        return _out(args, True, res, external.return_text(res))
    if args.action == "open":
        res = memory.session_open(c)
        return _out(args, True, res, f"▶️  sessão {res['session']} aberta")
    res = memory.session_close(c, next_step=args.next)
    return _out(args, True, res, f"⏹️  sessão {res['session']} fechada; campaigns/{c.root.name}/RETOMAR.md atualizado")


def cmd_retomar(args) -> int:
    if not args.mode:
        if args.next or args.campaign:
            raise EngineError("BAD_ARGS", "para escrever o cursor, passe --mode jogo|dev|design")
        cursors = memory.list_cursors(persona=args.persona)
        return _out(args, True, {"cursors": cursors}, memory.cursors_text(cursors, persona=args.persona))
    text = memory.write_retomar(args.mode, campaign=args.campaign, next_step=args.next or "", persona=args.persona)
    data: dict = {"text": text}
    if args.mode == "jogo" and args.campaign:
        # a revisão de vínculo, fama e ganchos também no /salvar (recado nº 22: a S0003 da dante ficou 45 turnos sem nenhuma,
        # porque ela só rodava no /sair)
        c = Campaign.open(args.campaign)
        if (c.meta.get("session") or {}).get("open"):
            data["review"] = memory.session_review(c)
            text += "\n\n" + memory.session_review_text(data["review"])
    return _out(args, True, data, text)


def cmd_canon(args) -> int:
    host = Campaign.open(args.campaign).universe.id if args.campaign else None
    u = get_universe(args.universe or host or "mushoku_tensei")
    # T-004, consulta entre mundos: da mesa de um universo, o cânone de outro é só leitura e nunca lei do anfitrião
    other = {"universe": u.id, "host": host, "rule": f"cânone de outro mundo ({u.id}), lido da mesa de {host}: só leitura; "
             f"nada daqui é lei, rank, física ou número de {host} (o mundo de {host} não entende o que vem de fora)"} \
        if host and u.id != host else None
    mark = f"🌐 OUTRO MUNDO ({u.id}) — só leitura, nunca lei de {host}\n" if other else ""
    from .validate import pc_took
    took = [] if other or not args.campaign else pc_took(Campaign.open(args.campaign))
    gone = lambda rid: (f" · 👤 o PC ocupa o lugar dele nesta mesa (config.pc_no_lugar_de): não existe no mundo, e o que ele "
                        f"faria na obra é do PC") if rid in took else ""
    if args.action == "get":
        rec = u.canon_get(args.id)
        if rec is None:
            raise EngineError("CANON_NOT_FOUND", f"id não está no cânone: {args.id}")
        rec = canon_mod.era_of(rec, args.year)  # T-109: o canônico muda com a história; sem eras, o de sempre
        drop = {"eras"} if args.year is not None else set()  # com o ano, só a era vigente
        clean = {k: v for k, v in rec.items() if not k.startswith("_") and k not in drop}
        clean["file"] = rec["_file"]
        clean.setdefault("confidence", rec["_defaults"].get("confidence"))
        notes = u.obra_notes()
        clean["obra_original"] = [notes[d] for d in rec.get("obra_notes", []) if d in notes]
        if other:
            clean["other_world"] = other
        return _out(args, True, clean, mark + (gone(args.id).lstrip(" ·") + "\n" if gone(args.id) else "")
                    + json.dumps(clean, ensure_ascii=False, indent=2))
    if args.action == "search":
        if not args.id:
            raise EngineError("BAD_ARGS", "canon search <palavra>")
        hits = canon_mod.search(u, args.id)
        text = "\n".join([f"🔎 {len(hits)} registro(s) com '{args.id}' (depois: canon get <id>):"]
                         + [f"- {h['id']} · {h['type']} · {h['name']}{gone(h['id'])}" for h in hits])
        return _out(args, True, {"hits": hits, **({"other_world": other} if other else {})}, mark + text)
    if other:
        raise EngineError("CANON_OTHER_WORLD_READ_ONLY", f"da mesa de {host}, o cânone de {u.id} só se lê (get, search)")
    if args.action == "index":
        data = canon_mod.build_index(u)
        return _out(args, True, {"count": data["count"]}, f"📚 índice com {data['count']} registros")
    rep = canon_mod.lint(u)
    return _out(args, rep.ok, {"errors": len(rep.errors)}, "✅ cânone íntegro" if rep.ok else "❌ cânone com problemas", rep.errors, rep.warnings)


def cmd_dicepool(args) -> int:
    c = Campaign.open(args.campaign)
    dice_mod.generate_pool(c.root, args.lines)
    return _out(args, True, {"lines": args.lines}, f"🎲 pool regenerado ({args.lines} linhas)")


def _home_lines(u, item: str, table: int) -> list[str]:
    """Imóvel: a faixa e o aluguel por mês pela regra (economy.json#rent), para o GM não inventar a taxa (achado T000154)."""
    entry = R.price_entry(u, item) or {}
    if entry.get("category") != "imoveis":
        return []
    lo, hi = entry["range"]
    if entry.get("per_month"):
        return [f"🏠 por mês ({entry['rate']:.0%} ao ano do imóvel; faixa {lo}–{hi}), {entry['advance_months']} mês adiantado; "
                f"o que o dono pede vai em world/prices.json como {item} (economy.json#rent)"]
    rate = R.rent_rate(u, item)
    out = [f"   faixa {lo}–{hi} {u.money_label} ({entry['table']})"]
    if rate is not None:
        rent = R.price_entry(u, f"aluguel_{item}")
        out.append(f"🏠 aluguel: {round(table * rate / 12)} {u.money_label}/mês ({rate:.0%} ao ano; faixa {rent['range'][0]}–{rent['range'][1]}), "
                   f"{rent['advance_months']} mês adiantado; registre como aluguel_{item} (economy.json#rent)")
    return out


def cmd_price(args) -> int:
    """Tabela (item, região, condições) e, com --campaign, o preço já praticado (SM §24: registrado se mantém)."""
    c = Campaign.open(args.campaign) if args.campaign else None
    u = c.universe if c else get_universe(args.universe)
    kinds, conds = list(args.region_kind or []), []
    if c and args.region:
        auto_kinds, conds = sm_rules.market(c, args.region)
        kinds += [k for k in auto_kinds if k not in kinds]
    try:
        table = R.price(u, args.item, kinds, conds)
    except EngineError as exc:
        if exc.code != "UNKNOWN_ITEM":
            raise
        table = None
    practiced = sm_rules.practiced_prices(c, args.item, args.region) if c else []
    if table is None and not practiced:
        coins = u.rules("economy").get("coins", {})
        anchor = " · ".join(f"{v['copper']:g} {u.money_label} ≈ {v['feel']}" for v in coins.values() if v.get("copper", 0) >= 1)
        key = R.fold(args.item).replace(" ", "_")
        near = [k for k in (u.rules("economy").get("items") or {}) if key in R.fold(k) or R.fold(k) in key][:5]
        raise EngineError("UNKNOWN_ITEM", f"{args.item} sem preço de tabela nem praticado{' nesta campanha' if c else ''}: "
                                          + (f"na tabela há {', '.join(near)}; senão, " if near else "")
                                          + f"ancore pela régua ({anchor}) e registre em world/prices.json (SM §24)")
    lines = []
    if table is not None:
        why = ([f"região {k}" for k in kinds] + [f"condição {x.get('id')}" for x in conds])
        lines.append(f"💰 {args.item}: {table} {u.money_label} (rules/economy.json" + (f"; {', '.join(why)}" if why else "") + ")")
        if eff := ((u.rules("economy").get("items") or {}).get(args.item) or {}).get("effect"):
            lines.append(f"🧰 o efeito: {eff}")  # a ferramenta de uso único diz o que faz (rules/economy.json#items.<item>.effect)
        lines += _home_lines(u, args.item, table)
    for p in practiced:
        lines.append(f"📒 praticado em {p['region']}: {p['price_copper']} {u.money_label} ({p.get('turn')}; {p.get('basis')})"
                     + (f" · variação {p['variation'].get('kind')}" if isinstance(p.get("variation"), dict) else ""))
    current = practiced[-1]["price_copper"] if practiced and (args.region or table is None) else table
    if practiced and args.region:
        lines.append(f"➡️ preço vigente em {args.region}: {current} {u.money_label} (o registrado se mantém; mudar exige 'variation')")
    data = {"item": args.item, "price_copper": current, "table_copper": table, "practiced": practiced,
            "region_kinds": kinds, "conditions": [x.get("id") for x in conds]}
    return _out(args, True, data, "\n".join(lines))


# ---------------------------------------------------------------- parser
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python3 -m engine", description="Engine do RPG persistente (agnóstico ao agente).")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, func, help_):
        sp = sub.add_parser(name, help=help_)
        if func is not None:
            sp.add_argument("--json", action="store_true", help="saída em envelope JSON")
            sp.set_defaults(func=func)
        return sp

    sp = add("new", cmd_new, "criar campanha")
    sp.add_argument("id")
    sp.add_argument("--universe", default="mushoku_tensei")
    sp.add_argument("--preset", default="", help="o ponto de entrada (preset do universo); sem ele, o 1º do universo")
    sp.add_argument("--title")
    sp.add_argument("--pc", default="pc_jogador", help="id do personagem do jogador (criado no 1º turno)")

    for name, func, help_ in (("status", cmd_status, "estado atual"), ("recap", cmd_recap, "bloco de retomada"),
                              ("validate", cmd_validate, "auditar a campanha")):
        add(name, func, help_).add_argument("campaign")

    sp = add("turn", None, "turnos: new | add | reset | discard | reseal")
    tsub = sp.add_subparsers(dest="turn_cmd", required=True)
    tn = tsub.add_parser("new", help="criar o próximo registro de turno")
    tn.add_argument("campaign")
    tn.add_argument("--input", help="texto do jogador")
    tn.add_argument("--option", type=int, help="a opção N do menu em aberto: o texto exato vira o player_input (o --input soma)")
    tn.add_argument("--type", help="intent.type (ex.: social.persuade)")
    tn.add_argument("--json", action="store_true")
    tn.set_defaults(func=cmd_turn_new)
    tadd = tsub.add_parser("add", help="pedaços no turno proposto, validados pelo apply sem gravar; sem pedaço lê um por linha da "
                                       "entrada; @arquivo lê do arquivo", epilog=turns.PIECE_HELP,
                           # o Grok leu o turns.py atrás disto: o help= só aparece no `turn --help` (leva 132)
                           description="pedaços: como argumentos, um por linha na entrada, ou de um arquivo UTF-8 com "
                                       "@campaigns/<c>/gm/.tmp-pecas.txt (no PowerShell, sem heredoc; o git ignora .tmp-*)",
                           formatter_class=argparse.RawDescriptionHelpFormatter)
    tadd.add_argument("campaign")
    tadd.add_argument("piece", nargs=argparse.REMAINDER)
    tadd.add_argument("--json", action="store_true")
    tadd.set_defaults(func=cmd_turn_add)
    trt = tsub.add_parser("reset", help="refazer o turno proposto do começo (mesmo id; rolagens, feitiços e oráculo ficam)")
    trt.add_argument("campaign")
    trt.add_argument("turn")
    trt.add_argument("--json", action="store_true")
    trt.set_defaults(func=cmd_turn_reset)
    td = tsub.add_parser("discard", help="descartar turno proposto")
    td.add_argument("campaign")
    td.add_argument("turn")
    td.add_argument("--json", action="store_true")
    td.set_defaults(func=cmd_turn_discard)
    trs = tsub.add_parser("reseal", help="selar de novo um turno aplicado reconstruído (TURN_TAMPERED), só com /retcon aprovado")
    trs.add_argument("campaign")
    trs.add_argument("turn")
    trs.add_argument("--reason", required=True)
    trs.add_argument("--json", action="store_true")
    trs.set_defaults(func=cmd_turn_reseal)

    sp = add("fix", cmd_fix, "correção pedida no OOC num comando só: abre, aplica e sela um meta.config (nunca o JSON à mão)")
    sp.add_argument("campaign")
    sp.add_argument("--ooc", help="o pedido do jogador, nas palavras dele (obrigatório)")
    sp.add_argument("--adopt", action="append", help="arquivo de estado editado por fora pelo autor: o selo o aceita como está "
                                                     "(STATE_EDITED_OUTSIDE), e o porquê fica no turno")
    sp.add_argument("op", nargs=argparse.REMAINDER, help="<set|inc|append|merge|remove|create> <alvo> [caminho] [valor], a gramática "
                                                         "do op do turn add; sem ele, uma op por linha da entrada")

    sp = add("ooc", cmd_ooc, "o que o engine não sabe fazer: anota o achado [DEV] e dá a linha de OOC ao jogador (nunca o JSON à mão)")
    sp.add_argument("campaign")
    sp.add_argument("what", help="o que faltou, numa frase")
    sp.add_argument("--expected", help="o que se esperava")

    sp = add("apply", cmd_apply, "validar e aplicar um turno")
    sp.add_argument("campaign")
    sp.add_argument("turn", help="T000004 ou caminho do arquivo")

    sp = add("scale", cmd_scale, "escala sem dado: narrado, vantagem, pleno ou desvantagem (SM §34)")
    sp.add_argument("campaign")
    sp.add_argument("--actor", required=True)
    sp.add_argument("--rank-of", required=True, help="arte que age: espada ou a disciplina")
    sp.add_argument("--vs", help="oponente com ficha")
    sp.add_argument("--vs-rank", help="rank do oponente sem ficha (avancado) ou letra da guilda (B)")
    sp.add_argument("--potencia", help="rank efetivo do cast, só no choque de potência pura (barreira, aura, muro, armadura)")
    sp.add_argument("--chefe", action="store_true", help="alvo sem ficha é chefe, guardião ou nomeado: 2+ acima vai em rodadas")

    sp = add("check", cmd_check, "teste com números da ficha e CD da tabela")
    sp.add_argument("campaign")
    sp.add_argument("--actor", required=True)
    sp.add_argument("--attr", help="atributo (ou --skill, que o dá pela tabela)")
    sp.add_argument("--skill", help="perícia de rules/checks.json#skills (atletismo, persuasao…): dá o atributo")
    sp.add_argument("--domain", help="domínio do antecedente do PC que cobre a perícia → vantagem (config.background.domain_skills)")
    sp.add_argument("--tecnica", help="Estilo: técnica da ficha com mechanics.advantage → vantagem quando a condição vale "
                                      "(rules/swordsmanship.json#technique_mechanics)")
    sp.add_argument("--apara", action="store_true", help="feitiço contra a CA (--dc ac:<alvo>): o alvo apara com Quebra de Feitiço")
    sp.add_argument("--tecnica-alvo", help="Estilo de quem apara o feitiço → vantagem no aparar")
    sp.add_argument("--ouvinte", choices=["confia", "neutro", "contradiz", "sabe"],
                    help="mentira (Enganação): plausível e confia = vantagem · contradiz o que ele sabe = desvantagem · sabe a "
                         "verdade = cai sem dado (rules/checks.json#skills.enganacao.listener)")
    sp.add_argument("--declarou", help="Intuição do PC sem etiqueta: o trecho da fala em que o jogador lê a pessoa")
    sp.add_argument("--resiste", help="a perícia que o alvo escolhe para resistir (Atletismo: atletismo ou acrobacia; "
                                      "sem ela, a maior)")
    sp.add_argument("--dc", help="quem resiste? ninguém: mundo:C[:boss] · alguém: vs:<id|categoria>[,…] (a maior passiva) · "
                                 "social:<categoria>[:N] · ac:<id> · passive:<id>:ATR[:arte] · rule:<arq>#<caminho> · 15 (à mão)")
    sp.add_argument("--why", help="mundo:<rank> acima do teto mortal (CD 21+): o que faz este obstáculo ser daquele rank "
                                  "(rules/checks.json#forms.mundo_why_from_band)")
    sp.add_argument("--disputa", help="teste oposto da lista fechada (rules/checks.json#contests; a lista sai na recusa), "
                                      "com --vs <id>; no lugar de --dc")
    sp.add_argument("--abertura", metavar="<truque>", help="o alvo não sabe do truque: defende sem o domínio e sem a dispensa, "
                                                           "uma vez por truque e por alvo (rules/checks.json#opening)")
    sp.add_argument("--ve-mascara", dest="ve_mascara", metavar="<pc>", help="quem age tenta ver através da máscara do PC, com --skill "
                    "intuicao (a suspeita) ou percepcao (a certeza, contra a Supressão); o PC resiste com a ficha verdadeira "
                    "(rules/checks.json#mask.probe)")
    sp.add_argument("--motivo", help="--ve-mascara: o que o observador viu que não bate (sem suspeita gravada, é obrigatório)")
    sp.add_argument("--ocultacao", metavar="<disciplina>:<como>", help="furtividade por jutsu de ocultação: o domínio do jutsu ou a "
                    "furtividade, o maior; como = camuflagem|cobertura|nevoa; o dōjutsu aberto que vê através tira o jutsu (rules/checks.json#senses)")
    sp.add_argument("--encoberto", action="store_true", help="névoa, escuridão, fumaça: quem procura pela vista tem −5 na passiva "
                    "(desvantagem na ativa); o faro e o Byakugan não (rules/checks.json#senses)")
    sp.add_argument("--intencao", metavar="<emissor>", help="vontade contra a Intenção de Matar: o engine compara o maior domínio; "
                    "menos de 2 níveis abaixo não rola (rules/checks.json#killing_intent)")
    sp.add_argument("--sem-faro", dest="sem_faro", metavar="<porquê>", help="o faro de quem procura não alcança: cheiro forte, perfume, "
                    "vento contra, debaixo d'água (rules/checks.json#senses.list.faro)")
    sp.add_argument("--vs-attr", dest="vs_attr", help="disputa: atributo de quem resiste (dentro do caso; padrão: o maior)")
    sp.add_argument("--vs-rank-of", dest="vs_rank_of", help="disputa: arte de quem resiste (padrão: a maior do caso)")
    sp.add_argument("--rank-of", dest="rank_of", help="disciplina (agua, fogo…), 'espada' ou 'monstro' (bônus da tabela do rank)")
    sp.add_argument("--vs", help="alvo (resolução por escala); sem --dc nem --disputa, vale --dc vs:<id>")
    sp.add_argument("--vs-rank", dest="vs_rank", help="rank do alvo (rank ou rank de guilda)")
    sp.add_argument("--adv", action="store_true")
    sp.add_argument("--dis", action="store_true")
    sp.add_argument("--bonus", type=int, default=0, help="bônus manual (aparece marcado)")
    sp.add_argument("--purpose")
    sp.add_argument("--turn", help="anexar a rolagem a este turno proposto")
    sp.add_argument("--pool", action="store_true", help="usar o pool de dados da campanha")

    sp = add("cast", cmd_cast, "conjurar: custo de mana, sobrecarga, canto, rank efetivo e dano pela ficha e tabelas")
    sp.add_argument("campaign")
    sp.add_argument("--caster", required=True)
    sp.add_argument("--discipline", required=True, help="agua, fogo, terra, vento, cura…; mista: agua+vento (Avançado nos dois + CON CD 15)")
    sp.add_argument("--invocado", help="a ficha de quem atende à invocação (rules/magic.json#summon_contract, onde o universo a tem)")
    sp.add_argument("--forma", required=True, help="a imagem do efeito (SM §14): vai ao registro")
    sp.add_argument("--escala", help="o efeito pedido, como rank (ranks.json#impact_scale, #work_scale; magic.json#healing_table): "
                                     "o engine escolhe o feitiço e a sobrecarga")
    sp.add_argument("--mana", type=int, help="potência: quanta mana o conjurador põe (o maior degrau de sobrecarga que cabe)")
    sp.add_argument("--velocidade", help="quão rápido dispara ou viaja (SM §14); só registro")
    sp.add_argument("--rank", help="rank do feitiço (≤ rank da disciplina na ficha), quando não se usa --escala")
    sp.add_argument("--overcharge", type=int, help="sobrecarga explícita: ×2 = +75%%, ×3 = +150%%, ×5 = +1 rank, cada ×10 = +1 (SM §18)")
    sp.add_argument("--chant", choices=["nome", "curto", "pleno", "ritual"], help="Canto de Amplificação (SM §17)")
    sp.add_argument("--verso", help="o verso que se ouve: obrigatório no canto pleno e no ritual (CAST_NO_VERSE); vai ao "
                                    "registro e, literal, à narração (VERSE_NOT_NARRATED)")
    sp.add_argument("--silent", action="store_true", help="conjuração silenciosa (exige abilities.silent_casting)")
    sp.add_argument("--release", choices=["contida", "inicial", "total"], help="poder herdado no estágio de liberação (SM XI-5)")
    sp.add_argument("--ambiente", choices=["favoravel", "hostil"], help="o lugar ajuda ou atrapalha o jutsu de natureza (rules/magic.json#environment)")
    sp.add_argument("--power", help="qual poder herdado se usa: obrigatório na heranca com mais de um poder (HERITAGE_AMBIGUOUS); "
                                    "vai ao registro (heritage_power), dá a 🎨 e cobra o nome na boca no canto nome ou no gesto "
                                    "que diz o nome (POWER_NAME_UNSAID)")
    sp.add_argument("--nome", help="o nome da magia que o PC diz (o que o jogador escreveu, ou o do feitiço): cast do PC com voz "
                                   "pede --nome, --power ou --sem-nome (CAST_NO_NAME), e o nome vai à boca (POWER_NAME_UNSAID)")
    sp.add_argument("--sem-nome", dest="sem_nome", help="o motivo de o PC conjurar com voz sem dizer nome nenhum")
    sp.add_argument("--metodo", help="Física Aplicada do Reencarnado: o princípio físico declarado (+1 rank efetivo, 1×/cena; SM 5-A)")
    sp.add_argument("--turn", help="anexar ao turno proposto (registro + gasto de mana)")

    sp = add("narration", cmd_narration, "auditoria da narração (menu, rolagens, ids, agência, registro, Terra, consequência, 1ª aparição)")
    sp.add_argument("campaign")
    sp.add_argument("--turn", help="só este turno")
    sp.add_argument("--last", type=int, help="só os N últimos turnos aplicados")
    sp.add_argument("--depth", action="store_true", help="profundidade dos NPCs e do mundo (citação de K, mudança do que "
                                                          "querem, oráculo, eventos sem o PC, sequência parada)")

    sp = add("resource", cmd_resource, "recurso do universo: estoque (depositar|sacar), transferir, corpo (preço do poder); "
                                         "só onde o universo tem a regra (rules/magic.json#stock|transfer, rules/combat.json#body_price)")
    sp.add_argument("campaign")
    sp.add_argument("op", choices=["estoque", "transferir", "corpo"])
    sp.add_argument("who")
    sp.add_argument("action", nargs="?", help="estoque: depositar | sacar")
    sp.add_argument("--amount", type=int)
    sp.add_argument("--to", help="transferir: quem recebe")
    sp.add_argument("--encaixe", default="casa", help="transferir: o encaixe das energias (rules/magic.json#transfer.fit)")
    sp.add_argument("--absorver", action="store_true", help="transferir: tomar de quem não doa (pede a via na ficha)")
    sp.add_argument("--power", help="corpo: o poder (rules/combat.json#body_price.powers)")
    sp.add_argument("--stage", type=int, help="corpo: o degrau")
    sp.add_argument("--turn")
    sp = add("org", cmd_org, "as cinco qualidades de uma organização pelos insumos (rules/domain.json#organization_qualities)")
    sp.add_argument("campaign")
    sp.add_argument("faction")
    sp = add("clash", cmd_clash, "choque de naturezas sem dado: natureza:rank × natureza:rank (rules/magic.json#nature_wheel)")
    sp.add_argument("campaign")
    sp.add_argument("--a", required=True)
    sp.add_argument("--b", required=True)
    sp.add_argument("--energia-a", type=int, dest="energia_a")
    sp.add_argument("--energia-b", type=int, dest="energia_b")
    sp = add("initiative", cmd_initiative, "iniciativa: d20 + mod AGI (com Touki) + bônus de escola, ordem decrescente")
    sp.add_argument("campaign")
    sp.add_argument("--actors", required=True, help="ids separados por vírgula")
    sp.add_argument("--turn", help="anexar as rolagens ao turno proposto")

    sp = add("attack", cmd_attack, "ataque físico, de monstro ou de feitiço (--cast): acerto vs CA e dano pelas tabelas (opera o PV no turno)")
    sp.add_argument("campaign")
    sp.add_argument("--attacker", required=True)
    sp.add_argument("--target", required=True)
    sp.add_argument("--weapon", help="chave de rules/combat.json#weapon_damage (monstro usa a tabela do rank)")
    sp.add_argument("--attr", help="FOR ou AGI (padrão: FOR; AGI em arma leve/à distância)")
    sp.add_argument("--adv", action="store_true")
    sp.add_argument("--dis", action="store_true")
    sp.add_argument("--discipline", help="golpe carregado por técnica herdada (traço com mechanics.heritage_strike): rank e custo dela")
    sp.add_argument("--nonlethal", action="store_true", help="golpe para derrubar: PV 0 = 'estabilizado' (inconsciente); lâmina com desvantagem")
    sp.add_argument("--tecnica", help="Estilo: técnica da ficha com mechanics.advantage → vantagem quando a condição vale")
    sp.add_argument("--apara", action="store_true", help="o alvo apara depois do acerto (reação; rank de espada; rules/combat.json#defense)")
    sp.add_argument("--esquiva", action="store_true", help="o alvo esquiva depois do acerto (reação; AGI, sem rank; só golpe físico)")
    sp.add_argument("--tecnica-alvo", help="Estilo de quem defende: técnica dele → vantagem no aparar ou na esquiva")
    sp.add_argument("--protetor", help="aliado no mesmo local que apara pelo alvo (com --apara)")
    sp.add_argument("--abertura", metavar="<truque>", help="o alvo não sabe do truque: defende sem o domínio nem a escola na CA, "
                                                           "uma vez por truque e por alvo (rules/checks.json#opening)")
    sp.add_argument("--cupula", metavar="<portador>", help="a barreira do portador (traço com barrier_over_others) cobre o "
                    "alvo no mesmo local: rank e mana dele, sem reação (rules/origins.json#heritage.body_and_barrier.always_on_barrier.over_others)")
    sp.add_argument("--defesa-total", action="store_true", help="quem defende gastou a ação principal em defesa: vantagem")
    sp.add_argument("--oportunidade", action="store_true", help="ataque de oportunidade: o alvo sai do corpo a corpo (reação)")
    sp.add_argument("--sem-ferir", metavar="K####", help="quem toca a lâmina de wounds_on_touch a para sem feri-la, sabendo o "
                    "limite (o fato no knowledge dele; rules/combat.json#outside_powers.limits)")
    sp.add_argument("--cast", metavar="c<n>", help="feitiço que ataca a CA: o cast c<n> do turno; o acerto é CON + rank da "
                    "disciplina vs CA (escala, Quebra de Feitiço com --apara) e o dano é o do cast com a folga e a potência; um alvo "
                    "por chamada, o mesmo cast para vários alvos")
    sp.add_argument("--cabecas", type=int, metavar="N", help="tropa: quantas cabeças golpeiam este alvo (padrão: as livres na "
                    "rodada até o que cabe em volta dele; rules/combat.json#troops.attack)")
    sp.add_argument("--porte", choices=["homem", "grande", "enorme", "colossal"], help="tropa: o tamanho do alvo diz quantas cabem "
                    "em volta (padrão homem; rules/combat.json#troops.frontage)")
    sp.add_argument("--turn", help="anexar rolagens e a operação de PV (reason roll:<ids>) ao turno proposto")

    sp = add("area", cmd_area, "golpe em área (rules/combat.json#area): quantos cabem pelo tamanho, um dano para todos, cada alvo "
                               "resiste com AGI (metade no sucesso; o capanga que falha cai); a tropa resiste um d20 por cabeça")
    sp.add_argument("campaign")
    sp.add_argument("--attacker", required=True)
    sp.add_argument("--alvos", required=True, help="ids separados por vírgula (aliado também, se está na área)")
    sp.add_argument("--cast", metavar="c<n>", help="o feitiço do turno; sem ele, o monster.area da ficha do monstro")
    sp.add_argument("--forma", choices=["esfera", "cilindro", "cubo", "cone", "linha"], help="a forma da área (feitiço; o monstro tem a dele)")
    sp.add_argument("--tamanho", type=float, help="raio, lado ou comprimento em metros")
    sp.add_argument("--turn", required=True)

    sp = add("tropa", cmd_troop, "tropa invocada numa ficha só (rules/combat.json#troops): chamar paga o custo (a semente; a sombra não paga) e põe as cabeças no "
                                 "encontro logo depois do dono; dispensar tira (ação bônus); o golpe é o engine attack --attacker <tropa>; "
                                 "extrair levanta sombras dos mortos (3 tentativas, prazo, patente; rules/system.json#shadows.extraction); refazer paga "
                                 "a sombra destruída (--tropa <tropa> [--n] ou a nomeada; rules/system.json#shadows.cost); trocar põe o dono no lugar da "
                                 "sombra e ela no dele (rules/system.json#shadows.exchange); dom grava o que o chefe ou a sombra sabe fazer "
                                 "(rules/system.json#shadows.gifts)")
    sp.add_argument("campaign")
    sp.add_argument("acao", choices=["chamar", "dispensar", "extrair", "refazer", "trocar", "dom"],
                    help="dom: o que o chefe sabe fazer, e o dom, a voz, a vontade e a amiga ou rival da sombra nomeada, um JSON por linha na "
                         "entrada ou em --arquivo: " + GIFT_LINE + "; a sombra leva só os campos que mudam")
    sp.add_argument("--tropa", help="id da ficha da tropa (criada no primeiro chamar); no extrair, a tropa de sombra que recebe a "
                                    "massa (padrão: tropa_sombra_<dono>_<espécie>_<patente>)")
    sp.add_argument("--alvos", help="extrair: mortos, por vírgula; tropa ou horda morta com :<cabeças> (rules/system.json#shadows.extraction)")
    sp.add_argument("--nomear", action="append", metavar="ID=NOME", help="extrair: o morto que o jogador nomeia vira sombra com ficha "
                                                                         "(repete; rules/system.json#shadows.named_vs_mass)")
    sp.add_argument("--dono", help="quem invoca (chamar, extrair, refazer, trocar)")
    sp.add_argument("--n", type=int, help="quantas cabeças chegam (chamar) ou saem (dispensar; sem --n, todas)")
    sp.add_argument("--traco", help="semente: o traço de invocação na ficha do dono (guardado na tropa depois do primeiro chamar)")
    sp.add_argument("--patente", help="sombra: a patente da tropa (rules/system.json#shadows.ranks); a ficha nasce na extração")
    sp.add_argument("--especie", help="a espécie das cabeças (ficha nova)")
    sp.add_argument("--nome", help="o nome da tropa (ficha nova)")
    sp.add_argument("--arquivo", help="dom: o arquivo com um JSON por linha, para a legião inteira")
    sp.add_argument("--nivelar", action="store_true", help="dom: a legião do --dono sobe ao nível da Extração dele")
    sp.add_argument("--turn", required=True, help="turno proposto: o custo, a ficha e o encontro vão nele")

    sp = add("train", cmd_train, "relógio de treino: 1 teste por semana contra CD fixa, a folga enche o relógio e fecha marcos "
                                 "(rules/progression.json#training_clock)")
    sp.add_argument("campaign")
    sp.add_argument("--actor", required=True)
    sp.add_argument("--art", required=True, help="espada ou disciplina de rules/magic.json#disciplines")
    sp.add_argument("--weeks", "--days", dest="weeks", type=int, required=True,
                    help="semanas, ou dias no universo de treino por dia (rules/progression.json#training_clock.unit_days)")
    sp.add_argument("--turn", required=True, help="turno proposto: anexa as rolagens e o set de training.<arte>.clock")
    sp.add_argument("--tutor", help="quem ensina nessas semanas (rank maior na arte): folga ×2 (rules/progression.json#multipliers.tutor)")
    sp.add_argument("--jutsu", help="aprender o jutsu de outro (id ou nome do cânone): sucessos pela tabela (rules/progression.json#training_clock.daily.learn)")
    sp.add_argument("--fonte", help="com --jutsu e sem tutor: pergaminho ou demonstracao (TM-27)")
    sp.add_argument("--clones", type=int, help="com --jutsu: clones da Kage Bunshin treinando junto (um teste a mais por clone)")

    sp = add("domain", cmd_domain, "ficha de domínio: saldo da estação, PIB, sentimento (SM §30); --season fecha a estação")
    sp.add_argument("campaign")
    sp.add_argument("domain")
    sp.add_argument("--season", action="store_true", help="fechamento da estação: renda − despesa (+juros, tributo, projetos)")
    sp.add_argument("--turn", help="com --season: anexar a conta e as operações ao turno proposto")
    sp = add("company", cmd_company, "a empresa do PC: equipe, projetos, trunfos; --cycle fecha o ciclo (rules/company.json)")
    sp.add_argument("campaign")
    sp.add_argument("faction", nargs="?")
    sp.add_argument("--cycle", action="store_true", help="rola a equipe, paga a folha e grava o que cada um entregou")
    sp.add_argument("--depositar", type=int, metavar="WON", help="da bolsa para o caixa da casa")
    sp.add_argument("--sacar", type=int, metavar="WON", help="do caixa para a bolsa")
    sp.add_argument("--programa", metavar="NOME", help="abre caridade contínua (--tipo, --gente, --pais; rules/company.json#programs)")
    sp.add_argument("--parar", metavar="ID", help="encerra um programa")
    sp.add_argument("--aceitar", metavar="ID", help="aceita um convite ou patrocínio do relatório")
    sp.add_argument("--recusar", metavar="ID")
    sp.add_argument("--trunfo", metavar="ID", help="cobra um trunfo, que vira coisa gravada (--vira, --texto; rules/company.json#leverage.becomes)")
    sp.add_argument("--vira", metavar="O QUÊ", help="lei, licenca, cargo, contrato ou favor")
    sp.add_argument("--texto", help="o que passou a existir, numa frase")
    sp.add_argument("--tipo")
    sp.add_argument("--gente", type=int)
    sp.add_argument("--pais")
    sp.add_argument("--turn", help="com --cycle ou uma decisão: o turno proposto que leva o registro e as operações")
    sp = add("civic", cmd_civic, "o governo de cada país: caixa, aprovação, lei em votação e contrato (rules/civic.json)")
    sp.add_argument("campaign")
    sp.add_argument("--apoiar", metavar="PAÍS", help="o PC apoia a lei em votação (--texto; --teste ou --trunfo)")
    sp.add_argument("--contra", metavar="PAÍS", help="o PC é contra a lei em votação")
    sp.add_argument("--aceitar", metavar="ID", help="aceita o contrato do governo")
    sp.add_argument("--recusar", metavar="ID")
    sp.add_argument("--texto", help="o que o PC fez, numa frase")
    sp.add_argument("--teste", metavar="rN", help="o teste do turno com quem vota")
    sp.add_argument("--trunfo", metavar="ID", help="gasta um trunfo na votação")
    sp.add_argument("--turn")
    sp = add("coalition", cmd_coalition, "a raide contra portal S e Jeju: quem vai, quem recusou, a chance, e o título (rules/coalition.json)")
    sp.add_argument("campaign")
    sp.add_argument("--raide", metavar="ID", help="o id que o engine coalition <c> mostra")
    sp.add_argument("--entrar", action="store_true", help="o PC vai junto: a raide se joga na mesa no dia da partida")
    sp.add_argument("--mandar", metavar="FICHA", help="manda uma tropa do PC ou alguém da casa dele")
    sp.add_argument("--convencer", metavar="QUEM", help="o PC fala com quem ainda não vai (--texto e --teste)")
    sp.add_argument("--pagar", metavar="LUGAR", help="o pagamento do portal S fechado antes de romper, e de novo quando a segunda parte vencer "
                                                    "(rules/coalition.json#bounty)")
    sp.add_argument("--entre", type=int, metavar="N", help="com --pagar: quantos entraram, o PC incluído (padrão 1)")
    sp.add_argument("--texto", help="o que o PC disse, numa frase")
    sp.add_argument("--teste", metavar="rN", help="o teste de perícia do turno")
    sp.add_argument("--turn")
    sp = add("group", cmd_group, "donos, frentes e a economia dos países; cada opção grava um negócio (rules/company.json#group)")
    sp.add_argument("campaign")
    sp.add_argument("--abrir", metavar="FAC", help="cria a ficha de capital (--porte, --pais)")
    sp.add_argument("--porte", choices=["grande", "media", "pequena"])
    sp.add_argument("--comprar", metavar="FAC", help="compra --pct da empresa (--de o dono; padrão: a bolsa ou os sócios)")
    sp.add_argument("--vender", metavar="FAC", help="vende --pct (--para npc_x; padrão: a bolsa)")
    sp.add_argument("--ipo", action="store_true", help="a casa do PC vai à bolsa com --pct")
    sp.add_argument("--investidor", metavar="NPC", help="quem entra com dinheiro por --pct, e o que --exige")
    sp.add_argument("--frente", help="abre ou aumenta uma frente com --capital")
    sp.add_argument("--passe", metavar="NPC", help="o caçador troca de casa e vem para a do PC: passe à casa dele mais --luvas (decisão dele)")
    sp.add_argument("--luvas", type=int, default=0, metavar="WON")
    sp.add_argument("--economia", metavar="LOC", help="o momento de um país: --momento e --causa")
    for opt in ("--de", "--para", "--exige", "--pais", "--momento", "--causa", "--turn"):
        sp.add_argument(opt)
    sp.add_argument("--pct", type=float)
    sp.add_argument("--capital", type=int)
    sp = add("fame", cmd_fame, "fama por região (SM §28); --marco grava o feito que ninguém tinha feito (rules/social.json#fame.marks)")
    sp.add_argument("campaign")
    sp.add_argument("--marco", metavar="ID", help="o tipo do marco (sem um válido, a recusa lista)")
    sp.add_argument("--onde", metavar="LOC", help="o lugar do feito")
    sp.add_argument("--porque", help="o que o mundo viu, e por que ninguém tinha feito")
    sp.add_argument("--fatos", help="os K#### da notícia que o marco paga junto")
    sp.add_argument("--turn")

    sp = add("roll", cmd_roll, "rolar dados")
    sp.add_argument("expr")
    sp.add_argument("--campaign")
    sp.add_argument("--adv", action="store_true")
    sp.add_argument("--dis", action="store_true")
    sp.add_argument("--purpose")
    sp.add_argument("--why", help="fato do mundo que o estado não tem: a base da faixa (o que está gravado, por que esse dado)")
    sp.add_argument("--turn")
    sp.add_argument("--pool", action="store_true")

    sp = add("reach", cmd_reach, "alcance do post público: faixa pela fama, rank do fato e dado (rules/social.json#public_reach)")
    sp.add_argument("campaign")
    sp.add_argument("--poster", required=True, help="quem posta (o PC pela fama; o NPC pela profile.public_band)")
    sp.add_argument("--rank", help="o rank do fato postado (sem ele, só com --channel)")
    sp.add_argument("--origin", required=True, help="o local de onde sai o post")
    sp.add_argument("--channel", help="a entrevista: a faixa base é a do canal (rules/social.json#press.channels)")
    sp.add_argument("--turn")
    sp = add("reroll", cmd_reroll, "o PC rola de novo um dado dele no turno (rules/checks.json#rerolls_by_attribute)")
    sp.add_argument("campaign")
    sp.add_argument("--turn", required=True)
    sp.add_argument("--roll", required=True, help="o id da rolagem (r<n>)")
    sp.add_argument("--de", help="o turno aplicado do dado, por /retcon do autor (--turn é o meta.retcon aberto; cota do dia do dado)")
    sp = add("bet", cmd_bet, "aposta contra a casa (rules/economy.json#house_games)")
    sp.add_argument("campaign")
    sp.add_argument("--actor", required=True)
    sp.add_argument("--game", required=True)
    sp.add_argument("--stake", required=True, type=int)
    sp.add_argument("--turn")
    sp = add("shop", cmd_shop, "a Loja do Jogador: a janela com os preços; --reforco, --melhoria, --unica e --vender gravam no turno")
    sp.add_argument("campaign")
    sp.add_argument("--reforco", help="item_… a subir um + por peça gasta")
    sp.add_argument("--pecas", help="as peças do mesmo rank, separadas por vírgula")
    sp.add_argument("--melhoria", help="a habilidade com molde que sobe um nível")
    sp.add_argument("--atributo", help="o segundo atributo, na max do reforço de corpo")
    sp.add_argument("--vender", metavar="IDS", help="itens do Sistema fora do corpo, separados por vírgula, vendidos por ouro")
    sp.add_argument("--unica", metavar="ARMA", help="a peça única da campanha, na arma que ele usa")
    sp.add_argument("--turn")
    sp = add("haul", cmd_haul, "o saque do portal limpo: rola o veio e vende pedras, cristais e material (rules/portals.json#kinds)")
    sp.add_argument("campaign")
    sp.add_argument("places", nargs="+", help="loc_portal_… de cada portal limpo")
    sp.add_argument("--turn", required=True)
    sp = add("night", cmd_night, "a ordem da noite: compra os lotes do dia, a tropa do PC limpa e o saque é vendido (rules/portals.json#night)")
    sp.add_argument("campaign")
    sp.add_argument("--ranks", help="A,B,C; sem isso, a ordem gravada em company.order.night")
    sp.add_argument("--onde", help="as tabelas do engine board (portais_seul,portais_coreia) e países (loc_<país>)")
    sp.add_argument("--max", type=int, help="quantos lotes no máximo")
    sp.add_argument("--turn", help="o turno proposto que passa a noite; sem ele, só mostra")
    sp = add("board", cmd_board, "o fundo do dia gerado por tabela (rules/world.json#daily_tables)")
    sp.add_argument("campaign")
    sp.add_argument("--table")
    sp.add_argument("--pais", help="loc_<país>: os lotes livres de lá, hoje e ontem (rules/portals.json#abroad)")
    sp = add("midia", cmd_media, "a TV, o celular e o em alta do PC agora (rules/social.json#press)")
    sp.add_argument("campaign")

    sp = add("crowd", cmd_crowd, "quantos respondem a um chamado público, na escala da população (rules/social.json#recruitment_call)")
    sp.add_argument("campaign")
    sp.add_argument("--local", required=True, help="o lugar do chamado (population ou cadastro.populacao)")
    sp.add_argument("--pede", required=True, choices=["comum", "incomum", "especialista"], help="o que se pede de quem responde")
    sp.add_argument("--incentivo", help="o que o chamado oferece (pagamento, status, o feito visto): rola 1d10%%")
    sp.add_argument("--alcance", choices=["poucos", "dezenas", "centenas"], help="quando o chamado só chega a parte do lugar")
    sp.add_argument("--quem", help="quem chama (padrão: o PC); o mod de CAR dele soma em %%")
    sp.add_argument("--why", default="")
    sp.add_argument("--turn")

    sp = add("oracle", cmd_oracle, "pergunta de oráculo")
    sp.add_argument("campaign")
    sp.add_argument("--likelihood", help="provavel | incerto | improvavel | quase_impossivel (o quase garantido não vai ao dado: o GM decide); obrigatório sem --fame")
    sp.add_argument("--fame", help="tirada de fama: a chave que o FAME_DRAW imprime (<região> ou <nome>@<região>); a chance exata sai da fama, sem faixa")
    sp.add_argument("--question", required=True, help="fato do mundo ('há…?', 'existe…?'); capacidade de quem age é check")
    sp.add_argument("--why", help="o que puxa a faixa para cima ou para baixo (obrigatório; checks.json#oracle)")
    sp.add_argument("--turn")
    sp.add_argument("--seen", action="store_true", help="li o que o oráculo mostrou (fatos gravados, quadro de mistério), e não responde nem é dele")
    sp.add_argument("--thread", help="fio ativo que a pergunta serve (mistério: com --serves; threads.json)")
    sp.add_argument("--serves", help="R<n> (revelação) ou Q<n> (pergunta aberta) do quadro do fio")

    sp = add("time", None, "tempo: advance")
    tsub2 = sp.add_subparsers(dest="time_cmd", required=True)
    ta = tsub2.add_parser("advance", help="avançar o relógio e rodar o tick do mundo")
    ta.add_argument("campaign")
    ta.add_argument("--minutes", type=int)
    ta.add_argument("--hours", type=int)
    ta.add_argument("--days", type=int)
    ta.add_argument("--note")
    ta.add_argument("--kind", default="world.tick", help="world.tick | time.skip | time.travel | time.rest")
    ta.add_argument("--training", help="'quem:arte,…' treina nos dias que passam (training.<arte>.hours)")
    ta.add_argument("--hours-per-day", type=int, help="horas de treino por dia, até o teto da regra (padrão: o teto)")
    ta.add_argument("--json", action="store_true")
    ta.set_defaults(func=cmd_time_advance)

    sp = add("knows", cmd_knows, "o que alguém sabe")
    sp.add_argument("campaign")
    sp.add_argument("holder")
    sp.add_argument("--about", help="só o que é sobre este id ou cita esta palavra")
    sp.add_argument("--last", type=int, help="só os N mais novos")
    sp = add("who-knows", cmd_who_knows, "quem sabe de um fato/entidade")
    sp.add_argument("campaign")
    sp.add_argument("ref")
    sp = add("find", cmd_find, "estado por nome, id ou palavra: eventos, fatos, quem sabe, memória (nunca a narração)")
    sp.add_argument("campaign")
    sp.add_argument("term", nargs="+")
    sp.add_argument("--limit", type=int, default=8, help="linhas por grupo")
    sp = add("rules", cmd_rules, "achar a regra: arquivo#chave | arquivo.md §N | CÓDIGO | assunto em palavras")
    sp.add_argument("target", nargs="*", help="sem alvo: o índice de situações inteiro")
    sp.add_argument("--universe", help="universo (sem ele nem --campaign: o padrão, e o engine avisa as outras mesas)")
    sp.add_argument("--campaign", help="usa o universo da campanha")

    sp = add("session", cmd_session, "sessão: open | review | close | external (cena íntima em outro agente, o mundo para) | return (fecha e lista o que mudou)")
    sp.add_argument("action", choices=["open", "review", "close", "external", "return"])
    sp.add_argument("campaign")
    sp.add_argument("--with", dest="with_", help="external: quem está na cena (npc_a,npc_b)")
    sp.add_argument("--next", help="próximo passo (vai para campaigns/<c>/RETOMAR.md)")

    sp = add("retomar", cmd_retomar, "cursor da mesa: sem --mode lista todos; com --mode escreve (jogo: da campanha; dev: dev/RETOMAR.md; design: design/RETOMAR.md; --persona: a pasta dela)")
    sp.add_argument("--mode", choices=["jogo", "dev", "design"])
    sp.add_argument("--campaign")
    sp.add_argument("--next")
    sp.add_argument("--persona", help="persona do Dev ou do Designer, a pasta dela (demiurgus, demiurgus/naruto): com --mode "
                                      "grava <modo>/<persona>/RETOMAR.md; sem --mode lista só os dela e das subpastas")

    sp = add("canon", cmd_canon, "cânone: get | search | index | lint")
    sp.add_argument("action", choices=["get", "search", "index", "lint"])
    sp.add_argument("id", nargs="?")
    sp.add_argument("--universe", help="o universo (padrão: o da --campaign, senão o MT)")
    sp.add_argument("--campaign", help="a mesa que consulta: outro universo sai marcado como outro mundo (Demiurgus T-004)")
    sp.add_argument("--year", type=int, help="get: a era do personagem nesse ano (canon eras; Demiurgus T-109)")

    sp = add("dicepool", cmd_dicepool, "regenerar o pool de dados")
    sp.add_argument("campaign")
    sp.add_argument("--lines", type=int, default=500)

    sp = add("price", cmd_price, "preço de tabela (nunca depende do PC)")
    sp.add_argument("item")
    sp.add_argument("--region-kind", action="append", dest="region_kind")
    sp.add_argument("--campaign", help="mostra também os preços praticados (world/prices.json)")
    sp.add_argument("--region", help="local do preço praticado (ex.: loc_roa)")
    sp.add_argument("--universe", default="mushoku_tensei")
    return p


ROLLING_COMMANDS = {"check", "attack", "cast", "area", "clash", "initiative", "train", "tropa"}  # os que rolam o dado da cena


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):  # console do Windows (cp1252) quebrava nos emojis 🎲 ⚙️ e no acento do turn add
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "func", None) is None:
        parser.print_help()
        return 2
    try:
        return args.func(args)
    except ValidationFailed as exc:
        return _out(args, False, None, "❌ validação falhou", exc.report.errors, exc.report.warnings)
    except EngineError as exc:
        return _out(args, False, None, "", [{"code": exc.code, "message": exc.message, "where": None}])
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        # registro de turno escrito à mão com tipo errado: erro legível, nada gravado
        msg = f"{type(exc).__name__}: {exc}"
        if args.cmd in ROLLING_COMMANDS:  # o dado não espera o conserto (achado shaka T000054: o Mestre foi ao tools/roll e editou o rascunho)
            c = getattr(args, "campaign", None) or "<c>"
            msg += (f" · com a entrada certa é defeito do engine, não da ação: anote em dev/achados.md (comando, erro) e, para a mesa "
                    f"não parar, role a mesma conta por `python3 -m engine roll <expressão> --campaign {c} --turn "
                    f"{getattr(args, 'turn', None) or '<T>'} --purpose \"<o teste>\"` (verificável; gm/dice.md). tools/roll é só sem Python")
        return _out(args, False, None, "", [{"code": "BAD_INPUT", "message": msg, "where": None}])
