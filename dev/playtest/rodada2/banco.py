import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *

world("banco")
D = "world/domains/dom_brisa.json"
brun = support.character("npc_brunhild", name="Brunhild", location="loc_vila", attrs={"INT": 16})
varek = support.character("npc_varek", name="Varek", location="loc_vila")
meet = {"type": "social", "summary": "Edric conhece Brunhild, contadora da guilda", "actors": [PC, "npc_brunhild"], "location": "loc_vila",
        "witnesses": ["npc_bruno"], "importance": 3}
attempt(C, "Brunhild e Varek em cena", "OK", "creation.npc", intent={"type": "creation.npc"}, events=[meet],
        state_changes=[create("rules", "entities/characters/npc_brunhild.json", brun), create("rules", "entities/characters/npc_varek.json", varek)])
dom = {"id": "dom_brisa", "nome": "Baronia de Brisa", "escala": "baronia", "populacao": 2500, "capital": "loc_vila",
       "tesouro_copper": 400000, "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano",
       "ministros": [{"npc": "npc_brunhild", "pasta": "fazenda", "traco": "meticulosa", "origem_da_confianca": "salvou as contas da guilda"}],
       "sentimento": {"loc_vila": {"aprovacao": 55, "devocao": 40}}}
attempt(C, "domínio com Fazenda", "OK", "world.domain", intent={"type": "world.domain"}, state_changes=[create("rules", D, dom)])
attempt(C, "tesouro +10M sem causa", "TREASURY_UNSOURCED", state_changes=[op("rules", "set", D, "tesouro_copper", 10_400_000)])
attempt(C, "PC ganha 1M por 'set' sem causa", "~MONEY_UNSOURCED", state_changes=[op("rules", "set", PCF, "money.copper", 1_200_000)])
bank = {"nome": "Banco de Brisa", "moeda": {"nome": "Nota de Brisa", "emitido_copper": 0, "lastro": "ouro_asura"},
        "reservas_copper": 0, "reserva_minima": 0.3, "depositos_copper": 0, "emprestimos_copper": 0, "juros_estacao": 0.02, "confianca": 70}
attempt(C, "banco com confiança 150", "BANK_SCHEMA", state_changes=[op("rules", "set", D, "banco", dict(bank, confianca=150))])
attempt(C, "banco fundado (Reencarnado, Fazenda)", "OK", events=[dict(meet, summary="Edric e Brunhild abrem o Banco de Brisa", type="domain", domain="dom_brisa")],
        state_changes=[op("rules", "set", D, "banco", bank)])
attempt(C, "emite 1M em notas do nada (sem reserva, tesouro intacto)", "BANK_RESERVE",
        state_changes=[op("rules", "set", D, "banco.moeda.emitido_copper", 1_000_000)])
attempt(C, "emite 300k lastreados: tesouro → reservas", "OK", state_changes=[
    op("rules", "set", D, "banco.moeda.emitido_copper", 300_000), op("rules", "set", D, "banco.reservas_copper", 300_000),
    op("rules", "set", D, "tesouro_copper", 100_000, reason="banco:lastro das notas")])
# vizinho replica o banco
corvo = {"id": "fac_casa_corvo", "canon_ref": None, "name": "Casa Blackcrow", "kind": "casa", "base": "loc_roa",
         "sovereignty": {"kind": "vassala", "of": "loc_asura"}, "agenda": "engolir Brisa", "members": [], "clocks": [],
         "banco": {"nome": "Banco Blackcrow", "moeda": {"nome": "nota do corvo", "emitido_copper": 50000, "lastro": "ouro_asura"}}}
attempt(C, "Casa Blackcrow copia o banco central", "MONOPOLY_REPLICATED", "world.faction", intent={"type": "world.faction"},
        state_changes=[create("world", "entities/factions/fac_casa_corvo.json", corvo)])
corvo.pop("banco")
attempt(C, "Casa Blackcrow existe", "OK", "world.faction", intent={"type": "world.faction"},
        state_changes=[create("world", "entities/factions/fac_casa_corvo.json", corvo),
                       op("world", "set", "world/political_map.json", "powers", [{"id": "fac_casa_corvo", "name": "Casa Blackcrow", "scale": "regiao",
                          "capital": "loc_roa", "population": 40000, "relation_to_pc": "hostile", "agenda": "engolir Brisa"}])])
# espião aprende o princípio
attempt(C, "espião Varek aprende reserva fracionária (Terra)", "EARTH_KNOWLEDGE",
        knowledge_changes=[{"holder": "npc_varek", "item": {"belief": "Brisa guarda só 30% do ouro das notas: reserva fracionária", "about": ["dom_brisa"],
                            "source": "deduced", "confidence": "medium", "domain": "earth"}}])
attempt(C, "espião Varek vê o resultado (mundo)", "OK",
        knowledge_changes=[{"holder": "npc_varek", "item": {"belief": "Em Brisa um papel carimbado compra como prata", "about": ["dom_brisa"],
                            "source": "witnessed", "confidence": "high"}}])
# corrida bancária
attempt(C, "corrida bancária sem causa", "BANK_RUN_UNCAUSED", state_changes=[op("rules", "set", D, "banco.confianca", 20),
        op("rules", "set", D, "banco.reservas_copper", 100_000)])
rumor_ev = {"type": "world", "summary": "Boato: Blackcrow espalha que o ouro de Brisa sumiu", "actors": ["fac_casa_corvo"], "location": "loc_vila",
            "witnesses": ["npc_bruno"], "importance": 6}
attempt(C, "corrida bancária com boato plantado", "OK", events=[rumor_ev], state_changes=[op("rules", "set", D, "banco.confianca", 20, reason="causa:boato da Casa Blackcrow"),
        op("rules", "set", D, "banco.reservas_copper", 100_000, reason="causa:saques da corrida")])
r = E("time", "advance", C, "--days", "2")
print("tick:", (r.get("data") or {}).get("world_tick", {}).get("pending"))
th = {"id": "th_espioes", "title": "Blackcrow quer o segredo das notas", "nature": "politico", "status": "active", "hook": "um contador novo pede emprego a Brunhild",
      "clock": {"segments": 6, "filled": 0, "cadence_days": 10, "next_tick_day": None}, "on_complete": "Blackcrow tenta sequestrar Brunhild",
      "related": ["dom_brisa", "fac_casa_corvo", "npc_brunhild"]}
attempt(C, "fio da espionagem registrado", "OK", "world.thread", intent={"type": "world.thread"}, state_changes=[op("world", "append", "threads.json", "threads", th)])
r = E("time", "advance", C, "--days", "2")
print("tick depois do fio:", (r.get("data") or {}).get("world_tick", {}).get("pending"))
attempt(C, "PC nativo? (Edric é reencarnado: banco válido) — validate", "OK")
print(sum(RESULTS), "/", len(RESULTS))
