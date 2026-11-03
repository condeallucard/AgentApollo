"""Leva 71: simulação do recado nº 19 numa cópia da dante (simular.py <worktree> <cópia de campaigns/dante_silbern>)."""
import json
import sys

sys.path.insert(0, sys.argv[1])
from engine import turns as T  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

path = sys.argv[2]
c = Campaign.open(path)
pend = T.next_turn_id(c)
if c.exists(f"turns/{pend}.json") and c.load(f"turns/{pend}.json").get("status") == "proposed":
    T.discard_turn(c, pend)
    print("(turno proposto descartado só na cópia)")


def batch(lines, input_=""):
    T.new_turn(Campaign.open(path), input_, "")
    try:
        res = T.add_pieces(Campaign.open(path), lines)
    except ValidationFailed as e:
        T.discard_turn(Campaign.open(path), T.next_turn_id(Campaign.open(path)))
        return None, "lote recusado: " + " | ".join(f"[{x['code']}] {x['message'][:300]}" for x in e.report.errors)
    try:
        return res, apply_turn(Campaign.open(path), res["turn"])["ok"]
    except ValidationFailed as e:
        T.discard_turn(Campaign.open(path), res["turn"])
        return res, "recusado: " + " | ".join(f"[{x['code']}] {x['message'][:300]}" for x in e.report.errors if x["code"] != "POST_STATE_INVALID")


def sheet(cid, name, loc="loc_casa_prazer_ars", **profile):
    doc = json.loads(json.dumps(Campaign.open(path).character("npc_vera_casa")))
    doc["id"], doc["profile"]["name"] = cid, name
    for k in ("race", "desire_match"):
        doc["profile"].pop(k, None)
    doc["profile"].update(profile)
    doc["location"] = loc
    open(f"sim71_{cid}.json", "w", encoding="utf-8").write(json.dumps(doc, ensure_ascii=False))
    return f"sim71_{cid}.json"


def show(title, res, ok):
    print(f"== {title}")
    for line in (res or {}).get("race", []) + (res or {}).get("desire", []):
        print("  ", line[:300])
    print("   →", ok)


meta = [["set", "intent.type", "meta.retcon"], ["set", "resolution", "mesa"]]
show("1. o OOC: Vera mestiça; a casa e o quarto adult_venue", *batch(meta + [
    ["op", "set", "npc_vera_casa", "profile.race", "race_mestico", "--reason", "rótulo político vira povo (recado nº 19)"],
    ["op", "set", "world/locations/loc_casa_prazer_ars.json", "adult_venue", "true", "--reason", "casa de adultos (recado nº 19)"],
    ["op", "set", "world/locations/loc_quarto_casa_ars.json", "adult_venue", "true", "--reason", "o quarto não herda: parent loc_ars"]]))
make = lambda cid, f: [["set", "intent.type", "creation.npc"], ["set", "resolution", "mesa"], ["op", "create", cid, "--from", f]]  # noqa: E731
show("2. NPC nova no salão, sem raça e sem filtro (o local filtra 'adulta')", *batch(make("npc_sim_lena", sheet("npc_sim_lena", "Lena"))))
show("3. NPC nova no salão com o filtro nao_humana", *batch(make("npc_sim_irma", sheet("npc_sim_irma", "Irma", race="nao_humana"))))
irma = Campaign.open(path).character("npc_sim_irma")["profile"]["race"]
talk = lambda text: [["set", "intent.type", "social.talk"], ["set", "mentions", "npc_sim_irma"],  # noqa: E731
                     ["set", "resolution", "Irma entra no quarto"], ["set", "narrative", text]]
show("4. Irma apresentada sem a raça na prosa", *batch(talk("Irma entra no quarto com uma bandeja e sorri para Dante."), "olho quem entra"))
word = __import__("engine.rules", fromlist=["race_words"]).race_words(Campaign.open(path).universe, irma)[-1]
show(f"5. Irma apresentada com '{word}'", *batch(talk(f"Irma, uma {word} alta, entra no quarto com uma bandeja e sorri para Dante."), "olho quem entra"))
show("6. halfling à mão no quarto", *batch(make("npc_sim_pip", sheet("npc_sim_pip", "Pip", loc="loc_quarto_casa_ars", race="race_halfling"))))
show("7. ficha nova com o rótulo político", *batch(make("npc_sim_rota", sheet("npc_sim_rota", "Rota", race="race_povos_demonio"))))
