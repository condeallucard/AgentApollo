import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *

world("guerra")
D = "world/domains/dom_brisa.json"
kurt = support.character("npc_kurt", name="Kurt Pedrafunda", location="loc_vila", attrs={"INT": 15, "CAR": 14}, sword_rank="avancado")
sold = support.character("npc_hilda", name="Hilda", location="loc_vila", sword_rank="intermediario")
inim = support.character("npc_lorenz", name="Lorenz Blackcrow", location="loc_roa", attrs={"INT": 14}, sword_rank="avancado")
meet = {"type": "social", "summary": "Kurt jura espada a Edric", "actors": [PC, "npc_kurt"], "location": "loc_vila", "witnesses": ["npc_hilda"], "importance": 4}
attempt(C, "elenco", "OK", "creation.npc", intent={"type": "creation.npc"}, events=[meet],
        state_changes=[create("rules", f"entities/characters/{x['id']}.json", x) for x in (kurt, sold, inim)])
dom = {"id": "dom_brisa", "nome": "Baronia de Brisa", "escala": "baronia", "populacao": 2500, "capital": "loc_vila",
       "tesouro_copper": 400000, "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano",
       "militar": {"guarda": 40, "cavaleiros": 5, "leva": 200}, "sentimento": {"loc_vila": {"aprovacao": 60, "devocao": 50}}}
corvo = {"id": "fac_casa_corvo", "canon_ref": None, "name": "Casa Blackcrow", "kind": "casa", "base": "loc_roa",
         "sovereignty": {"kind": "vassala", "of": "loc_asura"}, "agenda": "engolir Brisa", "members": ["npc_lorenz"], "clocks": []}
attempt(C, "domínio + mapa", "OK", "world.domain", intent={"type": "world.domain"}, state_changes=[create("rules", D, dom),
        create("world", "entities/factions/fac_casa_corvo.json", corvo),
        op("world", "set", "world/political_map.json", "powers", [{"id": "fac_casa_corvo", "name": "Casa Blackcrow", "scale": "regiao", "capital": "loc_roa",
            "population": 40000, "relation_to_pc": "hostile", "agenda": "engolir Brisa"},
            {"id": "fac_guarda", "name": "Guarda da Vila", "scale": "vila", "capital": "loc_vila", "population": 30, "relation_to_pc": "ally", "agenda": "estrada segura"}])])
W = {"contra": "fac_casa_corvo", "casus_belli": "Blackcrow queimou o moinho do vau", "fase": "estrategica", "batalhas": []}
attempt(C, "guerra contra potência fora do mapa", "POLITICAL_DISCIPLINE", state_changes=[op("rules", "set", D, "guerras", {"war_corvo": dict(W, contra="fac_fantasma")})])
attempt(C, "guerra declarada (estratégica)", "OK", events=[dict(meet, type="domain", domain="dom_brisa", summary="Brisa declara guerra a Blackcrow")],
        state_changes=[op("rules", "set", D, "guerras", {"war_corvo": W})])
attempt(C, "pula para tática sem teste de INT do comandante", "WAR_LAYERS", state_changes=[op("rules", "set", D, "guerras.war_corvo.fase", "tatica")])
# camada estratégica: teste de INT do comandante
t = turn(C, "Kurt planeja a campanha", "world.domain")
r = E("check", C, "--actor", "npc_kurt", "--attr", "INT", "--dc", "15", "--purpose", "camada estratégica da guerra", "--turn", t)
rid = r["data"]["roll"]["log_id"] if r["ok"] else None
print("   roll estratégico:", rid, r["data"]["line"] if r["ok"] else r["errors"])
fill(C, t, intent={"type": "world.domain", "actor": "npc_kurt", "summary": "plano de campanha"},
     state_changes=[op("rules", "set", D, "guerras.war_corvo.fase", "tatica"), op("rules", "set", D, "guerras.war_corvo.estrategica", {"comandante": "npc_kurt", "roll": rid, "condicoes": "terreno do vau"})])
ok = apply(C, t)["ok"]; print("✅" if ok else "🔴", "estratégica com rolagem")
if not ok: E("turn", "discard", C, t)
attempt(C, "encerrar guerra sem batalha jogada", "WAR_LAYERS", state_changes=[op("rules", "set", D, "guerras.war_corvo.fase", "encerrada")])
attempt(C, "batalha com moral sem rolagem", "WAR_ROLL", state_changes=[op("rules", "append", D, "guerras.war_corvo.batalhas", {"id": "bat_vau", "local": "loc_vila", "pc_presente": True,
        "moral_roll": "D999999", "resultado": "vitoria"})])
t = turn(C, "Batalha do Vau: a carga de Edric", "combat.mass")
r = E("roll", "2d6+2", "--campaign", C, "--purpose", "moral do exército de Blackcrow (2d6 + liderança)", "--turn", t)
mid = r["data"]["roll"]["log_id"] if r["ok"] else None
print("   moral:", mid, r["data"].get("line") if r["ok"] else r["errors"])
bev = {"type": "combat", "summary": "Batalha do Vau: a linha de Blackcrow quebra sob a carga de Edric", "actors": [PC, "npc_kurt", "npc_lorenz"],
       "location": "loc_vila", "witnesses": ["npc_hilda"], "importance": 8}
fill(C, t, intent={"type": "combat.mass", "actor": PC, "summary": "batalha"}, events=[bev],
     state_changes=[op("rules", "append", D, "guerras.war_corvo.batalhas", {"id": "bat_vau", "local": "loc_vila", "pc_presente": True, "moral_roll": mid, "resultado": "vitoria"}),
                    op("rules", "set", D, "guerras.war_corvo.fase", "consequencia")])
ok = apply(C, t)["ok"]; print("✅" if ok else "🔴", "batalha tática com moral rolada")
if not ok: E("turn", "discard", C, t)
attempt(C, "encerrar sem fatura (sem mortos com nome nem mapa/tratado)", "WAR_CONSEQUENCE",
        state_changes=[op("rules", "set", D, "guerras.war_corvo.fase", "encerrada"), op("rules", "set", D, "guerras.war_corvo.consequencia", {"mortos_com_nome": [], "mapa": ""})])
attempt(C, "encerrar citando morto que está vivo", "WAR_CONSEQUENCE",
        state_changes=[op("rules", "set", D, "guerras.war_corvo.fase", "encerrada"), op("rules", "set", D, "guerras.war_corvo.consequencia", {"mortos_com_nome": ["npc_hilda"], "tratado": "Paz do Vau"})])
death = {"type": "death", "summary": "Hilda morre segurando o vau", "actors": ["npc_hilda"], "location": "loc_vila", "witnesses": [PC], "importance": 7}
attempt(C, "encerrar com Hilda morta e tratado", "OK", events=[death],
        state_changes=[op("rules", "set", "entities/characters/npc_hilda.json", "status", "dead"),
                       op("rules", "set", D, "guerras.war_corvo.fase", "encerrada"), op("rules", "set", D, "guerras.war_corvo.consequencia", {"mortos_com_nome": ["npc_hilda"], "tratado": "Paz do Vau: Blackcrow cede o moinho"})])
# atração populacional
attempt(C, "população 2500→20000 num turno", "POPULATION_JUMP", state_changes=[op("rules", "set", D, "populacao", 20000)])
camp = {"alvo": "fac_casa_corvo", "mensagem": "terra e pão a quem vier", "inicio_day": None}
attempt(C, "campanha de atração no aliado com tratado", "ATTRACTION_ALLY", state_changes=[
    op("rules", "set", D, "tratados", [{"com": "fac_guarda", "termos": "defesa mútua"}]),
    op("rules", "set", D, "campanhas_atracao", {"atr_1": dict(camp, alvo="fac_guarda", inicio_day=162000)})])
attempt(C, "campanha de atração em Blackcrow", "OK", state_changes=[op("rules", "set", D, "campanhas_atracao", {"atr_1": dict(camp, inicio_day=162001)})])
attempt(C, "migrantes chegam no mesmo dia", "ATTRACTION_TOO_FAST", state_changes=[op("rules", "set", D, "populacao", 2600, reason="migracao:atr_1")])
E("time", "advance", C, "--days", "20")
attempt(C, "primeiros migrantes em semanas (+4%)", "OK", state_changes=[op("rules", "set", D, "populacao", 2600, reason="migracao:atr_1")])
attempt(C, "onda (+40%) antes de meses", "ATTRACTION_TOO_FAST", state_changes=[op("rules", "set", D, "populacao", 3640, reason="migracao:atr_1")])
r = E("time", "advance", C, "--days", "70")
print("tick:", (r.get("data") or {}).get("world_tick", {}).get("pending"))
attempt(C, "onda em meses (+40%)", "OK", state_changes=[op("rules", "set", D, "populacao", 3640, reason="migracao:atr_1")])
print(sum(RESULTS), "/", len(RESULTS))
