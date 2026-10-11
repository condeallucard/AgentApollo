from gm import *
PC, TH, UL, HI, AD = "pc_benedikt", "npc_theodric", "npc_ulrich", "npc_hilda", "npc_adelheid"
ops = [
    {"by": "world", "op": "append", "file": "world/table_rules.json", "path": "rules", "value": {"id": "TR0003", "scope": "dominio:dom_reino", "turn": "T000007",
        "text": "Medida única do reino (decreto do rei, K450): um alqueire, uma vara e um peso, iguais no Vau, no Vale e em Brennvald; todo papel, imposto e venda de mercado contam por eles. O alqueire de referência é o de carvalho do moinho de Thal, escolhido pela rainha e pelos moleiros do Vale; o rei faz os padrões em pedra (praça de Brennvald, cais do Vau, moinho maior do Vale). No papel do pedágio, o mercador de Shirone escreve, o coletor confere e o barqueiro põe a marca dele"}},
]
go("T000007", "T007",
   intent={"type": "social.talk", "actor": PC, "targets": [AD, UL], "summary": "decreto da medida única do reino, com padrões de pedra feitos pelo rei; a rainha e os moleiros escolhem o alqueire"},
   relevant=True, consulted=["world/facts.json (medidas que não batem)", "agent_state/npc_adelheid.json", "rules/laws.json (só escravidão tem tema de lei)"],
   resolution="Decreto do rei, sem resistência nem dado. Adelheid aceita o pedido (é o saber dela) e aponta o alqueire do moinho do pai; os moleiros do Vale confirmam em público. Ulrich escolhe a marca da âncora. Hilda registra custo zero ao tesouro. As pedras ficam como promessa do rei (a fazer com magia de terra em cada lugar).",
   npc_decisions=[{"npc": AD, "decision": "aceita escolher a medida e aponta o alqueire de carvalho do moinho do pai como o honesto, pedindo a confirmação dos moleiros em público", "uses_knowledge": [], "perceived": ["@0"],
                   "agent_state": {"mood": "orgulhosa e sem jeito"}},
                  {"npc": UL, "decision": "aceita o papel com marca e escolhe a âncora do avô", "uses_knowledge": [], "perceived": ["@0"]},
                  {"npc": HI, "decision": "registra que a pedra do rei não sai do tesouro", "uses_knowledge": [], "perceived": ["@0"]}],
   state_changes=ops,
   facts=[{"statement": "o alqueire de carvalho do moinho de Thal, do pai da rainha Adelheid, cintado de ferro e com a marca do avô dela queimada no fundo, é tido pelos moleiros do Vale como o único honesto, e vira a referência da medida única do reino", "about": ["loc_vale_thal", AD, "dom_reino"], "tags": ["medidas"], "domain": "world", "secret": False}],
   rumors=[{"statement": "o rei vai fazer com as próprias mãos medidas de pedra para o reino inteiro, e foi a rainha quem escolheu o alqueire", "about": [PC, AD], "accurate": True, "origin": "loc_brennvald"}],
   events=[{"type": "social", "summary": "Na audiência, o rei decreta a medida única do reino (alqueire, vara e peso), promete fazer ele mesmo os padrões em pedra em Brennvald, no Vau e no Vale, e pede à rainha e aos moleiros que escolham o alqueire; Adelheid aponta o alqueire de carvalho do moinho do pai e os moleiros confirmam em público; Ulrich escolhe a âncora como marca",
            "actors": [PC, AD, UL], "location": "loc_paco_brennvald", "witnesses": [HI, "npc_kurt", "npc_pax", TH], "importance": 5}],
   memory={"episodic": "Medida única do reino decretada; o alqueire do moinho de Thal vira referência; o rei promete as pedras-padrão.",
           "persistent": [{"kind": "promise", "text": "O rei prometeu em público fazer com as próprias mãos os padrões de pedra (alqueire, vara, peso) na praça de Brennvald, no cais do Vau e no moinho maior do Vale", "importance": 5, "related": [PC, AD, "loc_brennvald", "loc_vau_kessel", "loc_vale_thal"]}],
           "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 8},
   scene={"location": "loc_paco_brennvald", "time_label": "manhã", "present": [PC, TH, UL, HI, AD, "npc_kurt", "npc_pax"],
          "situation": "audiência: decretos do pedágio e da medida dados; o arauto segura as petições restantes (viúva, ferro, moenda, pasto); o cônego espera",
          "last_image": "o arauto olhando do rei para o cônego, com a lista na mão"},
   mentions=[PC, TH, UL, HI, AD, "npc_kurt", "npc_pax", "fac_casas_antigas", "loc_vau_kessel", "loc_vale_thal", "loc_brennvald", "loc_paco_brennvald"],
   content_flags=[])
