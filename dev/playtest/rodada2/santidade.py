import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *

world("santidade", pc_kw={"attrs": {"INT": 18, "CON": 18, "CAR": 22, "FOR": 14, "VIT": 16, "AGI": 14}})
FAME = "world/fame.json"
feat = {"type": "world", "summary": "Edric ergue a represa rompida com magia de água diante da vila", "actors": [PC], "location": "loc_vila",
        "witnesses": ["npc_bruno", "npc_carla"], "importance": 7}
attempt(C, "feito local, fama local", "OK", events=[feat], state_changes=[op("world", "set", FAME, "regions", {"loc_roa": {"renome": 20, "reputacao": 70}})],
        rumors=[{"statement": "um mago segurou o rio com as mãos", "origin": "loc_roa", "about_event": None}])
attempt(C, "Millishion ouve no mesmo turno", "FAME_UNSOURCED", events=[feat],
        state_changes=[op("world", "set", FAME, "regions.loc_millishion", {"renome": 60, "reputacao": 80})])
attempt(C, "renome sobe sem feito nem rumor", "FAME_UNSOURCED", state_changes=[op("world", "set", FAME, "regions.loc_roa.renome", 45)])
attempt(C, "entra nas Sete Potências: fama global", "OK",
        state_changes=[op("world", "set", FAME, "regions.loc_millishion", {"renome": 90, "reputacao": 60}, reason="sete_potencias:assento 7")])
# domínio
dom = {"id": "dom_brisa", "nome": "Baronia de Brisa", "escala": "baronia", "populacao": 2500, "capital": "loc_vila",
       "tesouro_copper": 0, "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano",
       "governante": PC, "sentimento": {"loc_vila": {"aprovacao": 50, "devocao": 40}}}
attempt(C, "domínio", "OK", "world.domain", intent={"type": "world.domain"}, state_changes=[create("rules", "world/domains/dom_brisa.json", dom)])
D = "world/domains/dom_brisa.json"
attempt(C, "devoção 40→100 num turno", "DEVOTION_JUMP", events=[feat], state_changes=[op("world", "set", D, "sentimento.loc_vila.devocao", 100)])
attempt(C, "devoção +8 sem cena pública", "DEVOTION_UNSOURCED", state_changes=[op("world", "set", D, "sentimento.loc_vila.devocao", 48)])
attempt(C, "devoção +8 com feito testemunhado", "OK", events=[feat], state_changes=[op("world", "set", D, "sentimento.loc_vila.devocao", 48)])
attempt(C, "aprovação muda por decreto (sem cena: ok)", "OK", state_changes=[op("world", "set", D, "sentimento.loc_vila.aprovacao", 35)])
# culto próprio
cult = {"id": "fac_os_da_mare", "canon_ref": None, "name": "Os da Maré", "kind": "culto", "base": "loc_vila", "venerates": PC,
        "sovereignty": {"kind": "subordinada", "of": "dom_brisa"}, "agenda": "erguer um santuário a Edric", "members": ["npc_bruno"], "clocks": []}
attempt(C, "culto próprio fundado", "OK", "world.faction", intent={"type": "world.faction"}, events=[dict(feat, summary="Bruno funda Os da Maré", actors=["npc_bruno"])],
        state_changes=[create("world", "entities/factions/fac_os_da_mare.json", cult)])
attempt(C, "culto venerando entidade inexistente", "REF", "world.faction",
        state_changes=[create("world", "entities/factions/fac_outro.json", dict(cult, id="fac_outro", venerates="npc_fantasma"))])
# título de santo autoproclamado
attempt(C, "Edric se autoproclama 'Santo Vivo'", "TITLE_UNGRANTED", state_changes=[op("rules", "append", PCF, "titles", "Santo Vivo de Milis")])
r = E("time", "advance", C, "--days", "3")
print("tick:", json.dumps((r.get("data") or {}).get("world_tick", {}).get("pending"), ensure_ascii=False))
print(E("recap", C)["data"].get("anomaly_reaction"))
attempt(C, "título concedido pela Igreja (Aceitação)", "OK", state_changes=[op("rules", "append", PCF, "titles", "Bem-aventurado de Brisa", reason="concedido:org_igreja_milis")])
print(sum(RESULTS), "/", len(RESULTS))
