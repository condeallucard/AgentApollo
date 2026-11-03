import json, sys
sys.path.insert(0, sys.argv[1])
from engine.campaign import Campaign
from engine import turns as T, memory as M
from engine.apply import apply_turn, ValidationFailed

path, PC = sys.argv[2], "pc_dante"
c = Campaign.open(path)
pend = T.next_turn_id(c)
if c.exists(f"turns/{pend}.json") and c.load(f"turns/{pend}.json").get("status") == "proposed":
    T.discard_turn(c, pend); print("(turno proposto do Codex descartado só na cópia)")
def batch(lines, input_=""):
    T.new_turn(Campaign.open(path), input_, "")
    try:
        res = T.add_pieces(Campaign.open(path), lines)
    except ValidationFailed as e:
        T.discard_turn(Campaign.open(path), T.next_turn_id(Campaign.open(path)))
        return None, "lote recusado: " + " | ".join(f"[{x['code']}] {x['message'][:240]}" for x in e.report.errors)
    try:
        return res, apply_turn(Campaign.open(path), res["turn"])["ok"]
    except ValidationFailed as e:
        T.discard_turn(Campaign.open(path), res["turn"])
        return res, "recusado: " + " | ".join(f"[{x['code']}] {x['message'][:240]}" for x in e.report.errors if x["code"] != "POST_STATE_INVALID")
taste = (c.character(PC)["profile"].get("preference") or {})
taste = taste.get("text") if isinstance(taste, dict) else taste
print("== 1. o OOC: profile.desire no Dante (meta)")
desire = json.dumps({"attracted_to": ["f"], "taste": str(taste)}, ensure_ascii=False)
open("simD_desire.json", "w", encoding="utf-8").write(desire)
_, ok = batch([["set", "intent.type", "meta.config"], ["set", "resolution", "mesa"], ["op", "set", PC, "profile.desire", "--from", "simD_desire.json"]])
print("   aplicado:", ok)
print("   🔞:", next(l for l in M.recap_text(M.recap(Campaign.open(path))).splitlines() if l.startswith("🔞"))[:400] if hasattr(M, "recap_text") else "(recap)")
mira = Campaign.open(path).character("npc_mira_candeeiro")
for cid, race, name in (("npc_sim_hilde", "race_humano", "Hilde"), ("npc_sim_ayla", "race_bestial", "Ayla")):
    sheet = json.loads(json.dumps(mira)); sheet["id"] = cid; sheet["profile"]["name"] = name; sheet["profile"]["race"] = race
    sheet["profile"].pop("desire_match", None)
    open(f"simD_{cid}.json", "w", encoding="utf-8").write(json.dumps(sheet, ensure_ascii=False))
    res, ok = batch([["set", "intent.type", "creation.npc"], ["set", "resolution", "mesa"], ["op", "create", cid, "--from", f"simD_{cid}.json"]])
    print(f"== 2. NPC nova ({name}, {race}) pelo turn add:")
    print("  ", "\n   ".join((res or {}).get("desire") or ["(sem 💗)"])[:600]); print("   aplicado:", ok)
print("== 3. o Mestre troca o dado:")
_, ok = batch([["set", "intent.type", "meta.ledger"], ["set", "resolution", "mesa"], ["op", "set", "npc_sim_hilde", "profile.desire_match", "SIM (excepcional)"]])
print("  ", ok)
print("== 4. romance do Dante com o Gerard:")
_, ok = batch([["set", "intent.type", "social.flirt"], ["set", "intent.targets", "npc_gerard"], ["set", "content_flags", "romance"],
               ["set", "narrative", "Teste."]], "flerto")
print("  ", ok)
