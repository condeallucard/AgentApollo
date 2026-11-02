from gm import *  # noqa: F403

PC, AD, PAX = "pc_benedikt", "npc_adelheid", "npc_pax"
ops = [{"by": "world", "op": "append", "file": "agent_state/world.json", "path": "scheduled", "value": {
            "id": "SCH0004", "day": 162001, "at": "manhã", "agenda": True, "status": "pending",
            "description": "audiência: ferro do ferreiro, moenda da ponte caída e pasto das duas aldeias do Vau, os primeiros do Livro (os peticionários dormem no paço por conta do rei)",
            "event": {"type": "social", "summary": "Ferro, moenda e pasto: os primeiros do Livro na manhã seguinte", "location": "loc_paco_brennvald", "importance": 4}},
        "reason": "o rei encerrou a audiência e pôs as três petições como as primeiras do dia seguinte (T000015)"}]
go("T000015", "T015",
   player_input=(SP_GM / "narr" / "P12.txt").read_text(encoding="utf-8").strip(),
   intent={"type": "social.talk", "actor": PC, "targets": [AD], "summary": "encerra a audiência (petições para amanhã cedo) e pergunta a Adelheid, a sós, o que pesou errado na decisão sobre Pax"},
   relevant=True, consulted=["agent_state/npc_adelheid.json (G1 manter o filho longe da corte; intenção de falar a sós)", "knowledge/npc_adelheid.json (K0068 o Livro)"],
   resolution="Sem dado: conversa de casal, sem resistência a vencer. Adelheid responde pelo que quer e sabe: o banco da escola ela aprova; o peso foi a Igreja e o rei sozinho; quer conhecer o padre antes da sala e ver a sala, e ser olhada antes da próxima decisão sobre o filho. As petições restantes viram o primeiro compromisso da manhã seguinte.",
   npc_decisions=[{"npc": AD, "decision": "aprova o banco da escola; diz que pesaram a Igreja e o rei sozinho; quer saber quem é o padre antes de Pax entrar na sala, ver a sala, e ser olhada antes da próxima decisão sobre o filho", "uses_knowledge": ["K0068"], "perceived": ["@0"], "checked": True, "motive": "G1",
                   "agent_state": {"mood": "firme", "intentions": ["conhecer o padre que vai ensinar Pax antes da primeira aula", "ver a sala da escola de Milis"]}}],
   state_changes=ops,
   facts=[],
   rumors=[],
   events=[{"type": "social", "summary": "No corredor do tear, a sós, o rei admite a Adelheid que decidiu Pax sem perguntar; ela aprova o banco da escola, diz que pesaram a Igreja e ele sozinho, e pede para conhecer o padre antes da sala, ver a sala e ser olhada antes da próxima decisão sobre o filho",
            "actors": [PC, AD], "location": "loc_paco_brennvald", "witnesses": [], "importance": 5}],
   memory={"episodic": "Audiência encerrada (ferro, moenda e pasto amanhã cedo); a sós com Adelheid: o banco sim, a Igreja e o rei sozinho não; ela quer conhecer o padre e ver a sala.", "persistent": [], "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 20},
   scene={"location": "loc_paco_brennvald", "time_label": "fim da manhã", "present": [PC, AD],
          "situation": "corredor do tear, a sós com Adelheid: ela quer conhecer o padre antes da sala e ver a sala, e ser olhada antes da próxima decisão sobre Pax; o conselho é à tarde",
          "last_image": "Adelheid soltando o fio solto da peça azul"},
   mentions=[PC, AD, PAX, "fac_igreja_milis", "loc_paco_brennvald"],
   content_flags=[])
