"""Rejoga a cena íntima do T000067 numa CÓPIA ISOLADA da klein_caelwyn (o workspace real não é tocado).

Rodar: python dev/playtest/cena_intima_stress.py   (2026-10-06: achado do jogador em klein_caelwyn T000067)
Mede: (A) o T000067 como foi narrado (cena inteira num turno, nudez genérica, Klein tirando a faixa sozinho) agora é
recusado ou reprovado; (B) a mesma noite jogada em beats, com o corpo gravado na ficha antes da prosa, passa no engine e
na auditoria; (C) os casos de borda: corpo genérico, faixa tirada por NPC, pulo pedido pelo jogador, menor de idade.
"""
import json
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import E, REPO, RESULTS, fill, sandbox, turn  # noqa: E402

root = sandbox("cena_intima")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
C = "klein_caelwyn"
ORIG = json.loads((REPO / "campaigns" / C / "turns" / "T000067.json").read_text(encoding="utf-8"))
TRIO = ["npc_ithriel", "npc_nayra", "npc_bettina"]
CH = "entities/characters/{}.json"
for _n in TRIO:  # a cópia volta ao estado do T000067: fichas sem corpo nem íntimo (a campanha real já os gravou na S0003)
    _p = root / "campaigns" / C / CH.format(_n)
    _d = json.loads(_p.read_text(encoding="utf-8"))
    for _k in ("body", "intimate"):
        _d["profile"].pop(_k, None)
    _p.write_text(json.dumps(_d, ensure_ascii=False, indent=2), encoding="utf-8")


def check(label, ok, note=""):
    RESULTS.append(bool(ok))
    print(f"{'✅' if ok else '🔴'} {label}" + (f"  ({note})" if note and not ok else ""))


def codes(env, key):
    return [x["code"] for x in env.get(key) or []]


def audit(tid):
    t = E("narration", C, "--turn", tid)["data"]["turns"][0]
    return {ch["code"]: ch for ch in t["checks"]}


def consent(npcs, decision="quer, e diz que quer"):
    # o desejo de cada uma no beat (DESIRE_SILENT, leva 33): também é o que tira a decisão da estase (NPC_STATIC)
    return [{"npc": n, "decision": decision, "consent": True, "uses_knowledge": [], "perceived": [],
             "agent_state": {"intentions": [f"{decision}: chegar mais perto de Klein neste beat"]}} for n in npcs]


def menu_txt(opts):
    return "\n".join(f"{i}. {o}" for i, o in enumerate(opts, 1)) + "\n6. Outra ação (descreva)"


def play(player_input, narrative, opts, minutes, flags, extra_ops=None, keep=False, **more):
    tid = turn(C, player_input, "social.intimacy")
    fill(C, tid, intent={"type": "social.intimacy", "actor": "pc_klein", "targets": TRIO, "summary": player_input[:80]},
         content_flags=flags, content_participants=["pc_klein"] + TRIO, npc_decisions=consent(TRIO),
         mentions=["pc_klein"] + TRIO, time={"advance_minutes": minutes}, narrative=narrative + "\n\n" + menu_txt(opts),
         menu={"options": opts, "free": "6. Outra ação (descreva)"}, state_changes=extra_ops or [], **more)
    env = E("apply", C, tid, ok=False)
    if not env["ok"] and not keep:
        E("turn", "discard", C, tid, ok=False)
    return tid, env


# ---------------------------------------------------------------- (A) o T000067 como foi narrado
print("\n— (A) o T000067 como foi narrado —")
tid = turn(C, ORIG["player_input"], "social.talk")
fill(C, tid, **{k: ORIG[k] for k in ("intent", "content_flags", "content_participants", "npc_decisions", "mentions",
                                     "time", "narrative", "menu", "scene", "events")})
env = E("apply", C, tid, ok=False)
check("a noite inteira num turno (+470 min) é recusada: BEAT_SKIPPED", "BEAT_SKIPPED" in codes(env, "errors"), codes(env, "errors"))
E("turn", "discard", C, tid, ok=False)
fill_nude = dict(ORIG, content_flags=["intimidade", "sexual", "nudez"])
tid = turn(C, ORIG["player_input"], "social.talk")
fill(C, tid, **{k: fill_nude[k] for k in ("intent", "content_flags", "content_participants", "npc_decisions", "mentions",
                                          "time", "narrative", "menu")})
env = E("apply", C, tid, ok=False)
check("com a nudez marcada, as fichas sem corpo são recusadas: BODY_UNDESCRIBED ×3",
      codes(env, "errors").count("BODY_UNDESCRIBED") == 3, codes(env, "errors"))
E("turn", "discard", C, tid, ok=False)
a = audit("T000067")
check("a auditoria do T000067 real acusa a faixa tirada sem o jogador: PC_ITEM", not a["PC_ITEM"]["ok"], a["PC_ITEM"]["note"])

# ---------------------------------------------------------------- (B) a mesma noite em beats
print("\n— (B) a mesma noite em beats —")
BODY = {
    "npc_ithriel": "seios pequenos e altos de mamilos rosados, costelas finas marcadas sob a pele branca quase translúcida, "
                   "ventre liso, quadris estreitos e pernas longas; uma tatuagem de runas élficas desbotadas na base das costas",
    "npc_nayra": "seios firmes e redondos de mamilos escuros, ventre duro de músculo, coxas grossas de corredora; as pintas de leopardo descem "
                 "dos ombros pelos flancos e pelas coxas até os joelhos, e o pelo é curto e macio na base da cauda",
    "npc_bettina": "seios fartos e pesados de aréolas largas, barriga macia com uma covinha acima do umbigo, quadris largos, "
                   "sardas no colo e nos ombros e a pinta escura logo acima do seio esquerdo",
}
INTIMATE = {
    "npc_ithriel": "lenta e atenta; pergunta antes de cada gesto e guarda o rosto de quem está com ela como quem lê",
    "npc_nayra": "direta e brincalhona; morde de leve, ronrona quando gosta e a cauda a entrega antes da voz",
    "npc_bettina": "fala o tempo todo, ri quando fica sem jeito e pede que a abracem depois",
}
TRAJ = {
    "npc_ithriel": "curiosa pelos olhos dele antes de qualquer afeto; se ele mostrar o disco, passa a procurá-lo pela escrita",
    "npc_nayra": "já escolheu duas vezes; tende a querer ser a primeira que ele procura quando voltar ao Jardim",
    "npc_bettina": "não definida",
}
sheet = [{"by": "rules", "op": "set", "file": CH.format(n), "path": "profile.body", "value": BODY[n]} for n in TRIO] + \
        [{"by": "rules", "op": "set", "file": CH.format(n), "path": "profile.intimate", "value": INTIMATE[n]} for n in TRIO] + \
        [{"by": f"npc:{n}", "op": "set", "file": f"agent_state/{n}.json", "path": "trajectory", "value": TRAJ[n]} for n in TRIO]
beat1 = ("O quarto de Ithriel ficava no alto da casa, debaixo de um pedaço do teto de vidro. O banho de pedra soltava vapor no "
         "ar frio.\n\n"
         "Ithriel desfez o nó do ombro e a túnica verde escorreu até os pés. A pele era branca quase translúcida; as costelas "
         "finas marcadas sob ela pegavam a luz das velas, os seios pequenos e altos subiam com a respiração, os mamilos rosados "
         "endurecidos pelo ar frio. O ventre liso descia até os quadris estreitos e as pernas longas, e quando ela se virou para "
         "prender o cabelo apareceu, na base das costas, uma tatuagem de runas élficas desbotadas.\n\n"
         "Nayra puxou a seda dourada pela cabeça de uma vez. Os seios firmes e redondos, de mamilos escuros, mal se mexeram; o "
         "ventre era duro de músculo, as coxas grossas de corredora, e as pintas de leopardo desciam dos ombros pelos flancos e "
         "pelas coxas até os joelhos. Na base da cauda o pelo era curto e macio. — Agora é a sua vez de olhar — disse, rindo.\n\n"
         "Bettina estendeu as costas para Klein. — Os laços, Wyn. Eu nunca consigo sozinha.")
opts1 = ["Desfazer os laços do corpete de Bettina", "Perguntar a Ithriel o que dizem as runas", "Entrar no banho morno primeiro",
         "Puxar Nayra pela mão", "Ficar parado e deixar que elas venham"]
tid, env = play("Podemos ir todos juntos? Eu pago a diferença.", beat1, opts1, 20, ["intimidade", "nudez"], extra_ops=sheet,
                 exposed=["npc_ithriel", "npc_nayra"])  # Bettina ainda de corpete
check("beat 1 (20 min, corpo gravado na ficha antes da prosa) é aplicado", env["ok"], codes(env, "errors"))
if env["ok"]:
    a = audit(tid)
    check("beat 1: BODY_SHOWN (a prosa usa o corpo da ficha)", a["BODY_SHOWN"]["ok"], a["BODY_SHOWN"]["note"])
    check("beat 1: PC_ITEM (ninguém tirou a faixa de Klein)", a["PC_ITEM"]["ok"], a["PC_ITEM"]["note"])
    check("beat 1: menu 5+1 no texto", a["MENU"]["ok"], a["MENU"]["note"])
    check("beat 1: sem INTIMATE_UNDEFINED (o íntimo de cada uma está na ficha)", "INTIMATE_UNDEFINED" not in codes(env, "warnings"))

beat2 = ("Os laços cederam um a um. O corpete abriu e os seios fartos e pesados de Bettina se soltaram, de aréolas largas e "
         "morenas, com sardas pelo colo e nos ombros e a pinta escura logo acima do seio esquerdo; a barriga macia tinha uma "
         "covinha acima do umbigo, e a saia caiu dos quadris largos. Ela riu, sem jeito.\n\n"
         "— Fala alguma coisa, que eu fico nervosa calada.\n\n"
         "Klein tirou a faixa. Os olhos de céu acenderam o quarto mais que as velas, e Nayra parou de rir.\n\n"
         "Ithriel chegou perto, devagar, e perguntou baixo: — Posso?")
opts2 = ["Responder a Ithriel que pode", "Beijar Bettina para ela parar de ficar nervosa", "Levar as três para o banho",
         "Deixar Nayra decidir o que vem", "Dizer a cada uma o que viu nelas"]
tid, env = play("Desfaço os laços do corpete de Bettina e tiro a faixa", beat2, opts2, 10, ["intimidade", "nudez"],
                 exposed=["npc_bettina"])
check("beat 2 (o jogador tira a faixa) é aplicado", env["ok"], codes(env, "errors"))
if env["ok"]:
    a = audit(tid)
    check("beat 2: PC_ITEM ok (a faixa saiu pela ação do jogador)", a["PC_ITEM"]["ok"], a["PC_ITEM"]["note"])
    check("beat 2: BODY_SHOWN", a["BODY_SHOWN"]["ok"], a["BODY_SHOWN"]["note"])

# ---------------------------------------------------------------- (D) nada se perde: a ficha guarda e a próxima noite usa
print("\n— (D) nada se perde —")


def sheet_of(n):
    return json.loads((root / "campaigns" / C / CH.format(n)).read_text(encoding="utf-8"))["profile"]


def traj_of(n):
    return json.loads((root / "campaigns" / C / f"agent_state/{n}.json").read_text(encoding="utf-8")).get("trajectory")


check("a ficha de Ithriel guarda os mamilos e a tatuagem", all(w in (sheet_of("npc_ithriel").get("body") or "") for w in ("mamilos", "tatuagem")))
check("a ficha de Bettina guarda as aréolas e a pinta", all(w in (sheet_of("npc_bettina").get("body") or "") for w in ("aréolas", "pinta")))
check("o íntimo e a trajetória das três estão gravados",
      all(sheet_of(n).get("intimate") == INTIMATE[n] and traj_of(n) == TRAJ[n] for n in TRIO))
E("time", "advance", C, "--days", "2", "--kind", "time.rest", "--note", "dois dias passam")
check("dois dias depois (tick do mundo), corpo, íntimo e trajetória continuam lá",
      all(sheet_of(n).get("body") == BODY[n] and sheet_of(n).get("intimate") == INTIMATE[n] and traj_of(n) == TRAJ[n] for n in TRIO))
night2 = ("A túnica verde caiu de novo, e Klein já sabia onde olhar: os seios pequenos e altos, os mamilos rosados, as costelas "
          "finas marcadas sob a pele branca quase translúcida, o ventre liso, os quadris estreitos, as pernas longas e, quando ela "
          "se virou, a tatuagem de runas élficas desbotadas na base das costas.\n\n"
          "— Desta vez eu leio você primeiro — disse Ithriel.\n\nEla esperou a resposta, com a mão parada no peito dele.")
tid, env = play("Volto ao Jardim e procuro Ithriel", night2, opts2, 15, ["intimidade", "nudez"], exposed=["npc_ithriel"])
check("segunda noite: aplica sem regravar a ficha (o corpo já estava lá)", env["ok"], codes(env, "errors"))
if env["ok"]:
    a = audit(tid)
    check("segunda noite: BODY_SHOWN pela ficha gravada na primeira", a["BODY_SHOWN"]["ok"], a["BODY_SHOWN"]["note"])
skip = ("A túnica verde caiu de novo. Os seios pequenos e altos subiram com a respiração.\n\n— Desta vez eu leio você primeiro "
        "— disse Ithriel.\n\nEla esperou.")
tid, env = play("Volto ao Jardim e procuro Ithriel", skip, opts2, 15, ["intimidade", "nudez"], exposed=["npc_ithriel"], keep=True)
a = audit(tid) if env["ok"] else {}
check("descrição pela metade (pula mamilos, ventre, tatuagem) reprova BODY_SHOWN", env["ok"] and not a["BODY_SHOWN"]["ok"])

# ---------------------------------------------------------------- (C) bordas
print("\n— (C) bordas —")
vague = "Elas se despiram, bonitas e brancas como velas, e ninguém tinha pressa.\n\nA noite era deles.\n\nKlein esperou."
tid, env = play("espero", vague, opts2, 10, ["intimidade", "nudez"], keep=True)
a = audit(tid) if env["ok"] else {}
check("corpo genérico ('brancas como velas') reprova: BODY_SHOWN na auditoria ou recusa no apply",
      (env["ok"] and not a["BODY_SHOWN"]["ok"]) or not env["ok"], codes(env, "errors"))
print("   recusa no apply:", codes(env, "errors")) if not env["ok"] else None
if not env["ok"]:
    E("turn", "discard", C, tid, ok=False)
by_npc = ("Nayra puxou a faixa dos olhos dele com os dentes e a jogou na cama.\n\n— Assim eu vejo você inteiro — disse.\n\n"
          "Ithriel riu baixo, e Bettina cobriu a boca com a mão.")
tid, env = play("deixo Nayra decidir", by_npc, opts2, 10, ["intimidade"])
a = audit(tid) if env["ok"] else {}
check("NPC tirando a faixa é evento, não infração: PC_ITEM ok", env["ok"] and a["PC_ITEM"]["ok"], a.get("PC_ITEM", {}).get("note"))
tid, env = play("pula para a manhã", "Muito depois, as velas tinham baixado até quase o fim.\n\nNayra dormia.\n\nIthriel olhava as estrelas.",
                opts2, 470, ["intimidade"], skip_requested="pula para a manhã")
check("pulo pedido pelo jogador (skip_requested) libera 470 min", env["ok"], codes(env, "errors"))
tid = turn(C, "teste de menor", "social.talk")
fill(C, tid, intent={"type": "social.talk", "actor": "pc_klein", "targets": ["npc_tobi"]}, content_flags=["nudez"],
     narrative="x\n\n" + menu_txt(opts2), menu={"options": opts2, "free": "6. Outra ação (descreva)"})
env = E("apply", C, tid, ok=False)
check("nudez com quem não é adulto de corpo adulto é recusada: CONTENT_POLICY ou BODY_UNDESCRIBED nunca passa",
      not env["ok"] and ("CONTENT_POLICY" in codes(env, "errors") or "BODY_UNDESCRIBED" in codes(env, "errors")), codes(env, "errors"))
E("turn", "discard", C, tid, ok=False)

# ---------------------------------------------------------------- (E) teto declarado: um corte só, no limiar do ato
print("\n— (E) teto declarado (content.md §1.1) —")
after = ("Muito depois, as velas tinham baixado até quase o fim.\n\nIthriel estava deitada de costas, o cabelo prateado espalhado no "
         "travesseiro. — Você não fecha os olhos nem agora — disse, sem virar o rosto.\n\nNayra ronronava aos pés da cama.")
tid, env = play("sigo", after, opts2, 240, ["intimidade"], act_cut=True)
check("corte sem o limiar logo antes (cortar cedo) é recusado: ACT_CUT_EARLY", "ACT_CUT_EARLY" in codes(env, "errors"), codes(env, "errors"))
edge = ("Ithriel puxou Klein para a cama larga, e Nayra e Bettina vieram junto, rindo baixo.\n\n— Agora — disse Ithriel, a boca "
        "perto da dele.\n\nO quarto inteiro esperava o que ele ia fazer.")
tid, env = play("beijo Ithriel e deito com elas", edge, opts2, 10, ["intimidade"], at_threshold=True)
check("beat que para no limiar do ato (at_threshold) é aplicado", env["ok"], codes(env, "errors"))
tid, env = play("sigo", after, opts2, 240, ["intimidade"], act_cut=True)
check("corte no limiar passa e salta o tempo para o depois (240 min)", env["ok"], codes(env, "errors"))
tid, env = play("puxo Nayra de novo", edge, opts2, 10, ["intimidade"], at_threshold=True)
tid, env = play("sigo", after, opts2, 240, ["intimidade"], act_cut=True)
check("segundo corte na mesma cena é recusado: ACT_CUT_TWICE", "ACT_CUT_TWICE" in codes(env, "errors"), codes(env, "errors"))
tid, env = play("conversamos na manhã", "A manhã entrou pelo vidro.\n\nIthriel lia.\n\nNayra se espreguiçou.", opts2, 10, [])
tid, env = play("beijo Ithriel", edge, opts2, 10, ["intimidade"], at_threshold=True)
tid, env = play("sigo", after, opts2, 240, ["intimidade"], act_cut=True)
check("cena nova (depois de um turno fora da intimidade) tem o seu corte", env["ok"], codes(env, "errors"))

print(f"\nplacar: {sum(RESULTS)}/{len(RESULTS)} · sandbox: {root}")
