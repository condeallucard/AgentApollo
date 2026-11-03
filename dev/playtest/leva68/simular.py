import copy, sys
sys.path.insert(0, sys.argv[1])
from engine.campaign import Campaign
from engine import turns as T, domain as D
from engine.apply import apply_turn, ValidationFailed

path, DOM = sys.argv[2], "world/domains/dom_reino.json"
def turn(c, **f):
    tid, _ = T.new_turn(c, "", "")
    rel = f"turns/{tid}.json"; t = c.load_copy(rel)
    t["intent"] = {**t["intent"], "type": "world.domain", "summary": "leva B, simulação"}; t["resolution"] = "mesa"
    t.update(copy.deepcopy(f)); c.write_now(rel, t); return tid
def play(**f):
    tid = turn(Campaign.open(path), **f)
    try:
        return apply_turn(Campaign.open(path), tid)["ok"]
    except ValidationFailed as e:
        T.discard_turn(Campaign.open(path), tid)
        return "recusado: " + " | ".join(x["message"][:260] for x in e.report.errors if x["code"] != "POST_STATE_INVALID")
def setop(p, v, **k): return {"by": "rules", "op": "set", "file": DOM, "path": p, "value": v, **k}
fontes = [{"nome": "trigo e moinhos do Vale de Thal", "renda_estacao_copper": 9000000, "regiao": "loc_vale_thal"},
          {"nome": "pedágio do Vau de Kessel", "renda_estacao_copper": 1800000, "regiao": "loc_vau_kessel"},
          {"nome": "pedreiras da Muralha", "renda_estacao_copper": 3600000, "regiao": "loc_brennvald"}]
pedagio = {"id": "inst_pedagio", "nome": "Pedágio do Vau em prova", "tipo": "procedimento", "dono": "npc_hilda", "custo_estacao_copper": 0,
           "ganha": [], "perde": ["npc_ulrich"], "eixos": ["economia", "sentimento popular"], "regra": "TR0002",
           "regioes": ["loc_vau_kessel"], "fonte": "pedágio do Vau de Kessel"}
print("== 1. fontes que não somam a renda:", play(state_changes=[setop("fontes", fontes[:2])]))
print("== 2. trono, fontes e o pedágio como instituição:", play(state_changes=[
    setop("trono", {"desde_ano": 449, "direito": "conquista", "milis": "neutra"}), setop("fontes", fontes), setop("instituicoes", [pedagio])]))
print(D.domain_text(D.domain_report(Campaign.open(path), "dom_reino")))
print("== 3. decisão no Vau, +5 com alcance local:", play(state_changes=[setop("sentimento.loc_vau_kessel.aprovacao", 50, reason="alcance:local")]))
print("== 4. a mesma, com alcance local e o passo certo:", play(state_changes=[setop("sentimento.loc_vau_kessel.aprovacao", 47, reason="alcance:local")]))
print("== 5. fechar a estação: o pedágio produziu")
c = Campaign.open(path); tid = turn(c); c = Campaign.open(path); D.attach_season(c, tid, D.season_plan(c, "dom_reino"))
c = Campaign.open(path); t = c.load_copy(f"turns/{tid}.json")
t["events"] = [{"type": "domain", "summary": "Barcos de Shirone pagam meio pedágio com o papel em duas vias", "actors": ["npc_hilda"],
                "location": c.load(DOM)["capital"], "importance": 4, "domain": "dom_reino"}]
t["domain_reports"] = [{"domain": "dom_reino", "pasta": m["pasta"], "ministro": m["npc"], "relatorio": "…"} for m in c.load(DOM)["ministros"]] + [
    {"domain": "dom_reino", "instituicao": "inst_pedagio", "dono": "npc_hilda", "resultado": "produziu", "relatorio": "Mais barcos no Vau; o papel bate."}]
c.write_now(f"turns/{tid}.json", t)
print("   aplicado:", apply_turn(Campaign.open(path), tid)["ok"])
d = Campaign.open(path).load(DOM)
print("   Vau: aprovação", d["sentimento"]["loc_vau_kessel"]["aprovacao"], "· pedágio", d["fontes"][1]["renda_estacao_copper"], "· renda", d["renda_estacao"],
      "· estado", d["instituicoes"][0]["estado"])
