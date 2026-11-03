import copy, sys
sys.path.insert(0, sys.argv[1])
from engine.campaign import Campaign
from engine import turns as T, domain as D
from engine.apply import apply_turn, ValidationFailed

path = sys.argv[2]
def turn(c, **f):
    tid, _ = T.new_turn(c, "", "")
    rel = f"turns/{tid}.json"; t = c.load_copy(rel)
    t["intent"] = {**t["intent"], "type": "world.domain", "summary": "leva A, simulação"}
    t["resolution"] = "mesa"
    t.update(copy.deepcopy(f)); c.write_now(rel, t); return tid
DOM = "world/domains/dom_reino.json"
caixa = {"id": "inst_caixa_guarda", "nome": "Caixa da Guarda", "tipo": "oficio", "dono": "npc_hilda", "custo_estacao_copper": 0,
         "ganha": ["npc_kurt"], "perde": [], "eixos": ["militar", "sentimento popular"], "regra": "TR0003",
         "fundo": {"saldo_copper": 0, "entrada_estacao_copper": 64800, "saidas": [{"para": "npc_marthe", "copper_estacao": 900}], "garantidor": "tesouro"}}
arquivo = {"id": "inst_arquivo", "nome": "Arquivo da Inteligência", "tipo": "arquivo", "dono": "npc_isolde", "custo_estacao_copper": 6000,
           "ganha": [], "perde": ["fac_casas_antigas"], "eixos": ["legitimidade"], "regra": "TR0001"}
c = Campaign.open(path)
print("== 1. fundar com 'perde: casas antigas' (sem rosto)")
tid = turn(c, state_changes=[{"by": "rules", "op": "set", "file": DOM, "path": "instituicoes", "value": [caixa, arquivo]}])
try:
    apply_turn(Campaign.open(path), tid)
except ValidationFailed as e:
    print("   recusado:", [x["message"][:420] for x in e.report.errors ])
    T.discard_turn(Campaign.open(path), tid)
print("== 2. fundar com 'perde: Ulrich' (casas antigas, com ficha)")
arquivo["perde"] = ["npc_ulrich"]
tid = turn(Campaign.open(path), state_changes=[{"by": "rules", "op": "set", "file": DOM, "path": "instituicoes", "value": [caixa, arquivo]}])
print("   aplicado:", apply_turn(Campaign.open(path), tid)["ok"])
c = Campaign.open(path)
print(D.domain_text(D.domain_report(c, "dom_reino")))
print("== 3. fechar a estação")
tid = turn(c)
c = Campaign.open(path); plan = D.season_plan(c, "dom_reino"); D.attach_season(c, tid, plan); print(D.season_text(plan))
c = Campaign.open(path); t = c.load_copy(f"turns/{tid}.json")
t["events"] = [{"type": "domain", "summary": "Primeira viúva paga pela Caixa", "actors": ["npc_hilda"], "location": c.load(DOM)["capital"], "importance": 4, "domain": "dom_reino"}]
mins = [{"domain": "dom_reino", "pasta": m["pasta"], "ministro": m["npc"], "relatorio": "…"} for m in c.load(DOM)["ministros"]]
t["domain_reports"] = mins
c.write_now(f"turns/{tid}.json", t)
try:
    apply_turn(Campaign.open(path), tid)
except ValidationFailed as e:
    print("   sem os relatórios das instituições:", [x["message"][:160] for x in e.report.errors if x["code"] == "INSTITUTION_REPORT"])
c = Campaign.open(path); t = c.load_copy(f"turns/{tid}.json")
t["domain_reports"] = mins + [
    {"domain": "dom_reino", "instituicao": "inst_caixa_guarda", "dono": "npc_hilda", "resultado": "produziu", "relatorio": "A Marthe recebeu; o livro bate."},
    {"domain": "dom_reino", "instituicao": "inst_arquivo", "dono": "npc_isolde", "resultado": "falhou", "relatorio": "Uma das chaves sumiu."}]
c.write_now(f"turns/{tid}.json", t)
print("   aplicado:", apply_turn(Campaign.open(path), tid)["ok"])
for i in Campaign.open(path).load(DOM)["instituicoes"]:
    print("  ", i["id"], i["estado"], "maturacao", i["maturacao"], "fundo", (i.get("fundo") or {}).get("saldo_copper"))
