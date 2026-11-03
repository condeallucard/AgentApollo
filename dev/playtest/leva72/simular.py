"""Leva 72: NAME_CLASH, ASLEEP_ACTS e o OOC da Vera numa cópia da dante (simular.py <repo> <cópia de campaigns/dante_silbern>)."""
import json
import sys

sys.path.insert(0, sys.argv[1])
from engine import turns as T  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402
from engine.validate import validate_campaign  # noqa: E402

path = sys.argv[2]


def add(lines, input_="", keep=False):
    T.new_turn(Campaign.open(path), input_, "")
    try:
        res = T.add_pieces(Campaign.open(path), lines)
    except ValidationFailed as e:
        T.discard_turn(Campaign.open(path), T.next_turn_id(Campaign.open(path)))
        return "lote recusado: " + " | ".join(f"[{x['code']}] {x['message'][:300]}" for x in e.report.errors)
    out = [f"[{w['code']}] {w['message']}" for w in res["warnings"] if w["code"] in ("NAME_CLASH", "NPC_TIE_UNRECORDED")]         or ["(sem NAME_CLASH nem NPC_TIE_UNRECORDED)"]
    if keep:
        out.append(f"apply → {apply_turn(Campaign.open(path), res['turn'])['ok']}")
    else:
        T.discard_turn(Campaign.open(path), res["turn"])
    return "\n   ".join(out)


def sheet(cid, name, **profile):
    doc = json.loads(json.dumps(Campaign.open(path).character("npc_otto")))
    doc["id"], doc["profile"]["name"], doc["location"] = cid, name, "loc_ars"
    doc["profile"].update(profile)
    f = f"sim72_{cid}.json"
    open(f, "w", encoding="utf-8").write(json.dumps(doc, ensure_ascii=False))
    return f


def talk(text, *extra):
    return [["set", "intent.type", "social.talk"], ["set", "mentions", ",".join(["pc_dante", "npc_pernida", *extra])],
            ["set", "resolution", "Pernida relata o que achou"], ["set", "narrative", text]]


SAY = ("Pernida apoia a carapaça no banco. — Armeiro de quitina não tem. Mas junto ao rio há um curtidor, {n}, que "
       "limpa e vende placa de monstro. Ele quer ver a nossa.")
print("== 1. o T000087 de novo: Pernida apresenta o curtidor com o nome do carroceiro\n  ", add(talk(SAY.format(n="Otto"))))
print("== 2. é o carroceiro mesmo (npc_otto em mentions)\n  ", add(talk(SAY.format(n="Otto"), "npc_otto")))
make = lambda cid, f: [["set", "intent.type", "creation.npc"], ["op", "create", cid, "--from", f]]  # noqa: E731
print("== 3. é outro: ficha nova 'Otto' no mesmo lote\n  ",
      add(make("npc_otto_curtidor", sheet("npc_otto_curtidor", "Otto", background="Curtidor junto ao rio de Ars")) +
          talk(SAY.format(n="Otto"), "npc_otto_curtidor")[1:]))
print("== 4. é outro, com outro nome: ficha nova 'Udo'\n  ",
      add(make("npc_udo_curtidor", sheet("npc_udo_curtidor", "Udo", background="Curtidor junto ao rio de Ars")) +
          talk(SAY.format(n="Udo"), "npc_udo_curtidor")[1:]))
meta = [["set", "intent.type", "meta.retcon"], ["set", "resolution", "mesa"]]
print("== 5. o OOC da Vera: race_meio_daemon e CON 12\n  ", add(meta + [
    ["op", "set", "npc_vera_casa", "profile.race", "race_meio_daemon", "--reason", "rótulo político vira povo (leva 72)"],
    ["op", "set", "npc_vera_casa", "stats.attributes.CON", "12", "--reason", "+1 CON do Meio-Daemon (SM XI-6)"]], keep=True))
rep = validate_campaign(Campaign.open(path))
print("== 6. validate depois do OOC: avisos de raça da Vera:",
      [w["code"] for w in rep.warnings if "npc_vera_casa" in w["message"] and "RACE" in w["code"]] or "nenhum",
      "| erros:", len(rep.errors))

dec = ["npc", "npc_pernida", "Leva a carapaça ao curtidor Otto junto ao rio", "--uses", "K0391",
       "--agent-state", '{"intentions": ["mostrar a carapaça ao curtidor Otto junto ao rio"]}', "--checked"]
print("== 7. Pernida decide, ainda com o 'dormindo' da noite 9\n  ", add(talk("Pernida pega a carapaça e vai para a porta.") + [dec]))
wake = ["op", "remove", "npc_pernida", "conditions[id=dormindo]", "--reason", "acordou de manhã no dormitório da guilda"]
print("== 8. a mesma decisão, acordando Pernida no lote\n  ", add(talk("Pernida pega a carapaça e vai para a porta.") + [dec, wake]))
print("== 9. o OOC do curtidor: ficha nova 'Otto' no lote, Pernida acordada decide",
      "\n  ", add(make("npc_otto_curtidor", sheet("npc_otto_curtidor", "Otto", background="Curtidor junto ao rio de Ars")) +
                  talk("Pernida pega a carapaça e vai para a porta.", "npc_otto_curtidor")[1:] + [dec, wake]))
