from gm import *
from driver import character
PC, TH, UL, HI = "pc_benedikt", "npc_theodric", "npc_ulrich", "npc_hilda"
ul = character(UL, name="Ulrich do Vau", birth=(400, "verao", 3), attrs={"FOR": 14, "VIT": 14, "CAR": 12}, hp=14, money=600, location="loc_paco_brennvald")
ul["profile"].update(sex="m", appearance="uns cinquenta anos, baixo e troncudo, rosto queimado de sol e de vento de rio, barba grisalha cortada em ponta; botas de couro molhadas, gorro de lã torcido nas mãos de dedos grossos, calejados de vara de barca",
                     personality="orgulhoso, direto, não pede esmola", voice="rouca, de quem grita de uma margem para a outra",
                     background="mestre dos barqueiros do Vau de Kessel; fala por quarenta e duas famílias que vivem de frete", wants="que o barco do Vau pague o mesmo pedágio que o estrangeiro",
                     unique="para a três passos do estrado, onde o povo do Vau acha que se para")
ops = [
    {"by": "rules", "op": "create", "file": f"entities/characters/{UL}.json", "value": ul},
    {"by": "world", "op": "inc", "file": "world/domains/dom_reino.json", "path": "sentimento.loc_brennvald.aprovacao", "value": 2, "reason": "audiência pública: o rei põe o povo antes da Igreja (@0)"},
    {"by": "world", "op": "inc", "file": "world/domains/dom_reino.json", "path": "sentimento.loc_brennvald.devocao", "value": 2, "reason": "audiência pública: o rei põe o povo antes da Igreja (@0)"},
]
go("T000005", "T005",
   intent={"type": "social.talk", "actor": PC, "targets": [TH], "summary": "recebe a carta da Igreja sem abrir, põe o povo antes da Igreja e abre a audiência sem coroa"},
   relevant=True, consulted=["world/domains/dom_reino.json (tratados, fontes)", "rules/domain.json#popular_sentiment", "gm/governance.md (Governo vivo)"],
   resolution="Decisão pública sem resistência (o rei manda na ordem da própria audiência). Brennvald vê o povo antes da Igreja: aprovação e devoção +2 (passo decidido pelo GM; a regra só dá o teto de 10 da devoção). O primeiro peticionário sai do tratado já gravado (pedágio reduzido para Shirone): Ulrich do Vau. Hilda abre o pedágio por origem (fato novo).",
   npc_decisions=[{"npc": TH, "decision": "aceita esperar com um sorriso paciente e senta na frente; nota que o rei não pôs a coroa", "uses_knowledge": [], "perceived": ["@0"],
                   "agent_state": {"mood": "paciente", "intentions": ["falar depois do último peticionário, diante das casas antigas"]}},
                  {"npc": HI, "decision": "guarda a carta fechada dentro do livro e sussurra ao rei quanto rende o pedágio do Vau e quanto custa o pedido", "uses_knowledge": [], "perceived": ["@0", "@1"]},
                  {"npc": UL, "decision": "pede que o barco do Vau pague o mesmo pedágio que o de Shirone", "uses_knowledge": [], "perceived": ["@0"]}],
   state_changes=ops,
   facts=[{"statement": "o pedágio do Vau de Kessel rende cerca de 900 Ouros por estação: 300 das barcas de Shirone (que pagam meio pedágio pelo tratado), 400 dos barcos do Vau e 200 de Valdren e de quem passa", "about": ["dom_reino", "loc_vau_kessel", "fac_shirone"], "tags": ["tesouro", "pedagio"], "domain": "world", "secret": False},
          {"statement": "desde o tratado com Shirone, os mercadores de Shirone fretam as próprias barcas em vez das do Vau; no inverno de K449, três famílias de barqueiros do Vau venderam o barco", "about": ["loc_vau_kessel", "fac_shirone"], "tags": ["pedagio", "vau"], "domain": "world", "secret": False}],
   knowledge_changes=[{"holder": HI, "item": {"belief": "o pedágio do Vau rende 900 Ouros por estação (300 Shirone, 400 Vau, 200 outros); meio pedágio para o Vau custa 200 por estação", "about": ["dom_reino", "loc_vau_kessel"], "source": "document", "confidence": "high"}},
                      {"holder": UL, "item": {"belief": "a barca de Shirone paga meio pedágio e tira o frete dos barcos do Vau; três famílias venderam o barco no inverno", "about": ["loc_vau_kessel", "fac_shirone"], "source": "witnessed", "confidence": "high"}}],
   rumors=[{"statement": "na primeira audiência da primavera o rei mandou o cônego de Milis esperar depois do último barqueiro, e sentou sem coroa", "about": [PC, "fac_igreja_milis"], "accurate": True, "origin": "loc_brennvald"}],
   events=[{"type": "social", "summary": "Na audiência, o rei recebe sem abrir a carta lacrada do cônego Theodric, entrega-a a Hilda e manda a Igreja falar depois do último peticionário, porque o povo chegou antes; senta no trono sem pôr a coroa",
            "actors": [PC, TH], "location": "loc_paco_brennvald", "witnesses": [HI, "npc_kurt", "npc_adelheid", "npc_pax", UL], "importance": 5},
           {"type": "social", "summary": "Ulrich, mestre dos barqueiros do Vau de Kessel, pede ao rei que o barco do Vau pague o mesmo meio pedágio das barcas de Shirone, que tomam o frete do Vau desde o tratado",
            "actors": [UL, PC], "location": "loc_paco_brennvald", "witnesses": [HI, "npc_kurt", "npc_adelheid", TH], "importance": 4}],
   memory={"episodic": "O rei põe a Igreja depois do povo e senta sem coroa; Ulrich do Vau pede o meio pedágio de Shirone para os barcos do Vau", "persistent": [], "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 12},
   scene={"location": "loc_paco_brennvald", "time_label": "manhã", "present": [PC, TH, UL, HI, "npc_kurt", "npc_pax", "npc_adelheid"],
          "situation": "audiência aberta; Ulrich do Vau fez o primeiro pedido (meio pedágio para os barcos do Vau); o cônego espera na primeira fila; a carta lacrada dentro do livro de Hilda",
          "last_image": "o gorro torcido nas mãos de Ulrich"},
   mentions=[PC, TH, UL, HI, "npc_kurt", "npc_pax", "npc_adelheid", "fac_shirone", "fac_valdren", "fac_casas_antigas", "fac_igreja_milis", "loc_vau_kessel", "loc_paco_brennvald"],
   content_flags=[])
