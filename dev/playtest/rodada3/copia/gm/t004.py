from gm import *
from driver import character
PC, IS, TH = "pc_benedikt", "npc_isolde", "npc_theodric"
th = character(TH, name="Theodric", birth=(406, "inverno", 11), attrs={"INT": 15, "CAR": 15, "CON": 13}, money=4000,
               location="loc_paco_brennvald", faction_ids=["fac_igreja_milis"])
th["profile"].update(sex="m", appearance="quarenta e poucos anos, alto e magro, tonsura recente; batina de lã branca fina com o selo de Milis bordado em azul no peito; anel de prata de selo",
                     personality="paciente, cortês, certo de que a Igreja oferece o que o rei precisa", voice="de quem enche uma nave; diz 'Sua Majestade' e 'a Santa' com a mesma reverência",
                     background="cônego da Igreja de Milis, mandado a Thalmark por um arcebispo da Aceitação com carta selada", wants="a unção do rei em troca de templos, dízimo e o príncipe educado na fé",
                     unique="segura documentos com as duas mãos, como relíquia")
ops = [
    {"by": "rules", "op": "create", "file": f"entities/characters/{TH}.json", "value": th},
    {"by": "world", "op": "create", "file": f"agent_state/{TH}.json", "value": {"npc": TH, "goals": [{"id": "G1", "text": "a unção do rei de Thalmark em troca de templos, dízimo e o príncipe educado na fé", "priority": 4, "status": "active"}],
        "plan": None, "intentions": ["ser ouvido antes das petições, diante das casas antigas"], "mood": "confiante", "next_initiative": {"day": 162002}, "last_decision": None, "reflections": [],
        "trajectory": "a Aceitação corteja o rei novo antes que a Expulsão o investigue"}},
    {"by": "world", "op": "append", "file": "world/table_rules.json", "path": "rules", "value": {"id": "TR0001", "scope": "dominio:dom_reino", "turn": "T000004",
        "text": "Arquivo da Inteligência (ordem do rei, K450): cada informação registrada por escrito com data, fonte e confiança de 1 a 5, em cifra, numa sala do paço de duas chaves (Isolde e o rei), para que o sucessor leia o que se sabia e por quê"}},
    {"by": "world", "op": "append", "file": "agent_state/world.json", "path": "scheduled", "value": {"id": "SCH0001", "day": 162020, "status": "pending",
        "description": "a pessoa de Isolde entra a serviço na casa de campo dos Blackboar (ordem do rei no T000004: saber, sem agir sem aviso)",
        "event": {"type": "npc_offscreen", "summary": "Uma pessoa da rede de Isolde entra a serviço na casa de campo dos Blackboar", "location": "loc_thalmark", "importance": 4}},
     "reason": "ordem do rei a Isolde (T000004); Inteligência resolve sem rolagem, SM 30-A-1"},
]
go("T000004", "T004",
   intent={"type": "social.talk", "actor": PC, "targets": [IS], "summary": "ordem de vigiar os Blackboar sem agir, e o arquivo escrito da Inteligência"},
   relevant=True, consulted=["agent_state/npc_isolde.json", "rules/domain.json#ministers", "rules/origins.json#earth_teaching", "canon org_igreja_milis", "canon cult_nomes"],
   resolution="Sem resistência: Isolde aceita (é a pasta dela e cabe na ferida dela), discorda só no risco do papel e resolve com cifra e duas chaves. A pessoa dentro dos Blackboar entra sem rolagem (SM 30-A-1), agendada para 20 dias. Mundo vivo (3 turnos sem iniciativa): o cônego Theodric avança o plano da Igreja e pede a palavra antes do povo.",
   npc_decisions=[{"npc": IS, "decision": "aceita o arquivo escrito, em cifra e numa sala de duas chaves, dá ao homem de Markien a nota três e vai pôr alguém dentro da casa dos Blackboar sem agir sem aviso",
                   "uses_knowledge": ["K0014"], "perceived": ["@0"], "agent_state": {"intentions": ["pôr alguém dentro da casa de campo dos Blackboar", "montar o arquivo escrito em cifra"], "mood": "concentrada"}},
                  {"npc": TH, "decision": "adianta-se antes do arauto e pede, em voz alta, para ser ouvido antes das petições, com a carta lacrada para o rei", "initiative": True,
                   "uses_knowledge": [], "perceived": ["@1"]}],
   state_changes=ops,
   knowledge_changes=[{"holder": "_faction_fac_igreja_milis", "item": {"belief": "a Aceitação oferece a unção ao rei de Thalmark em troca de templos, dízimo e do príncipe educado na fé", "about": ["fac_reino", "npc_pax"], "source": "document", "confidence": "high", "secret": True}}],
   events=[{"type": "social", "summary": "A sós, o rei manda Isolde pôr alguém dentro da casa de campo dos Blackboar sem que ninguém aja sem avisá-lo, recusa a isca da cadeira vazia e ordena um arquivo escrito da Inteligência (data, fonte, confiança de 1 a 5); Isolde aceita, em cifra e com duas chaves",
            "actors": [PC, IS], "location": "loc_paco_brennvald", "witnesses": [], "importance": 5},
           {"type": "social", "summary": "O rei volta ao salão; o cônego Theodric, da Igreja de Milis, adianta-se e pede em voz alta para ser ouvido antes das petições, com carta lacrada para o rei",
            "actors": [TH, PC], "location": "loc_paco_brennvald", "witnesses": ["npc_hilda", "npc_kurt", "npc_adelheid", "npc_pax"], "importance": 4}],
   memory={"episodic": "O rei ordena a vigia dos Blackboar sem ação e o arquivo da Inteligência; o cônego Theodric pede a palavra antes do povo",
           "persistent": [{"kind": "decision", "text": "Ordem do rei: ninguém age contra os Blackboar sem avisá-lo antes, nem Isolde nem Kurt; a cadeira vazia não se responde com força", "importance": 6, "related": [PC, IS, "npc_kurt", "fac_casas_antigas"]}],
           "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 3},
   scene={"location": "loc_paco_brennvald", "time_label": "manhã", "present": [PC, TH, "npc_hilda", "npc_kurt", "npc_pax", "npc_adelheid"],
          "situation": "o rei de volta ao salão, ainda de pé; o cônego Theodric pediu a palavra antes das petições; o arauto espera a ordem",
          "last_image": "a carta lacrada nas duas mãos do cônego"},
   mentions=[PC, IS, TH, "npc_hilda", "npc_kurt", "npc_pax", "npc_adelheid", "fac_markien", "fac_casas_antigas", "fac_igreja_milis", "loc_paco_brennvald"],
   content_flags=[])
