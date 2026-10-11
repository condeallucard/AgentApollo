from gm import *
PC, IS = "pc_benedikt", "npc_isolde"
go("T000003", "T003",
   intent={"type": "social.talk", "actor": PC, "targets": [IS], "summary": "o rei ouve Isolde a sós antes da audiência"},
   relevant=True, consulted=["knowledge/npc_isolde.json", "agent_state/npc_isolde.json", "threads.json#th_igreja"],
   resolution="Sem resistência: Isolde é leal e quer ser ouvida antes da decisão. Conta o homem de Markien (K0014), lê a cadeira vazia como isca e aponta o cônego de Milis no salão (gatilho do fio da Igreja). Inteligência resolve sem rolagem (SM 30-A-1).",
   npc_decisions=[{"npc": IS, "decision": "conta ao rei o homem de Markien na casa dos Blackboar, avisa que a cadeira vazia é isca e oferece pôr alguém dentro da casa com a verba dela, se o rei quiser saber e não agir",
                   "uses_knowledge": ["K0014"], "perceived": ["@0"],
                   "agent_state": {"mood": "atenta", "intentions": ["pôr alguém dentro da casa de campo dos Blackboar, se o rei disser que quer saber"]}}],
   facts=[{"statement": "um cônego da Igreja de Milis chegou a Brennvald na véspera da primeira audiência da primavera de K450, pelo portão do rio, com carta selada e dois criados, e pediu lugar na audiência",
           "about": ["fac_igreja_milis"], "tags": ["igreja", "audiencia"], "domain": "world", "secret": False}],
   knowledge_changes=[
       {"holder": IS, "item": {"belief": "um cônego de Milis chegou ontem pelo portão do rio, com carta selada, e pediu lugar na audiência", "about": ["fac_igreja_milis"], "source": "witnessed", "confidence": "high"}},
       {"holder": IS, "item": {"belief": "a cadeira vazia dos Blackboar é isca: querem que o rei responda com força em público para as outras casas o chamarem de tirano", "about": ["fac_casas_antigas", PC], "source": "deduced", "confidence": "medium"}}],
   events=[{"type": "social", "summary": "A sós no corredor, Isolde conta ao rei que um homem de Markien foi visto duas vezes na casa de campo dos Blackboar, lê a cadeira vazia como isca para o rei usar a força em público e aponta um cônego de Milis no salão",
            "actors": [PC, IS], "location": "loc_paco_brennvald", "witnesses": [], "importance": 5}],
   memory={"episodic": "Isolde conta ao rei o homem de Markien nos Blackboar, a isca da cadeira vazia e o cônego de Milis no salão", "persistent": [], "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 6},
   scene={"location": "loc_paco_brennvald", "time_label": "manhã", "present": [PC, IS, "npc_hilda", "npc_kurt", "npc_pax", "npc_adelheid"],
          "situation": "o rei a sós com Isolde no corredor da porta lateral; o salão cheio espera a audiência; um cônego de Milis entre os peticionários",
          "last_image": "o cajado do arauto batendo no chão pela segunda vez"},
   mentions=[PC, IS, "npc_pax", "npc_adelheid", "npc_hilda", "fac_markien", "fac_casas_antigas", "fac_igreja_milis", "loc_paco_brennvald"],
   content_flags=[])
