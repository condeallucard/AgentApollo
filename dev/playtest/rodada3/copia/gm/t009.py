from gm import *
PC, HI, KU, MA = "pc_benedikt", "npc_hilda", "npc_kurt", "npc_marthe"
ops = [
    {"by": "rules", "op": "inc", "file": "world/domains/dom_reino.json", "path": "despesa_estacao", "value": 163800,
     "reason": "decreto da Caixa da Guarda (T000009): parte do tesouro 162000 cobres por estação (1/20 do soldo de 1800 guardas a 600 cobres/mês) + soldo inteiro da viúva Marthe no primeiro ano (1800 cobres por estação)"},
    {"by": "rules", "op": "set", "file": "world/domains/dom_reino.json", "path": "fundos", "value": [
        {"id": "caixa_da_guarda", "nome": "Caixa da Guarda", "dono": "a guarda do reino (o rei não tira dela)", "desde_turn": "T000009", "saldo_copper": 0,
         "entrada_estacao_copper": 324000, "regra": "1/20 do soldo de cada guarda e soldado + o mesmo do tesouro; viúva de morto em serviço recebe metade do soldo até o filho mais novo fazer 14; aleijado em serviço, metade enquanto viver",
         "pensionistas": [{"npc": MA, "copper_mes": 600, "pago_por": "tesouro até a caixa encher", "ate": "Primavera de K451 (depois 300 por mês até o filho mais novo fazer 14)"}]}]},
    {"by": "world", "op": "append", "file": "world/table_rules.json", "path": "rules", "value": {"id": "TR0005", "scope": "dominio:dom_reino", "turn": "T000009",
        "text": "Caixa da Guarda (Livro das Petições, primeira linha): todo guarda e soldado põe 1/20 do soldo por mês e o tesouro põe outro tanto; a caixa é da guarda e ninguém tira dela para outra coisa, nem o rei; viúva de guarda morto em serviço recebe metade do soldo até o filho mais novo fazer 14 anos; guarda aleijado em serviço, metade enquanto viver. A viúva Marthe recebe do tesouro o soldo inteiro no primeiro ano e depois a metade"}},
]
go("T000009", "T009",
   intent={"type": "social.talk", "actor": PC, "targets": [MA, HI, KU], "summary": "decreto da Caixa da Guarda (pensão de viúva e de aleijado em serviço) e o soldo da viúva Marthe"},
   relevant=True, consulted=["world/facts.json (soldo 6 pratas/mês)", "world/domains/dom_reino.json (militar, despesa)", "rules/economy.json#coins"],
   resolution="Decreto do rei, sem resistência. O número de mortos em serviço desde a coroação não existia no estado: rolado (2d4 = 5) em vez de inventado. Hilda faz a conta com o soldo gravado: a caixa recebe 648 Ouros/ano e paga menos de 50 mesmo cheia; o vigésimo é demais, e a parte do tesouro (81 Ouros/estação) come a sobra da primavera (90 → 8). Aplicado como decretado; a correção é escolha do rei.",
   npc_decisions=[{"npc": KU, "decision": "aceita explicar a caixa aos homens hoje; prevê que vão resmungar do vigésimo até a primeira viúva receber", "uses_knowledge": [], "perceived": ["@0"]},
                  {"npc": HI, "decision": "conta cinco mortos em serviço desde a coroação e mostra ao rei que o vigésimo é demais e que a parte do tesouro come a sobra da estação", "uses_knowledge": [], "perceived": ["@0"]},
                  {"npc": MA, "decision": "aceita, muda, com um sim de cabeça", "uses_knowledge": [], "perceived": ["@0"]}],
   state_changes=ops,
   facts=[{"statement": "cinco guardas do reino morreram em serviço desde a coroação (K448–K450); Kurt sabe os nomes", "about": ["dom_reino", KU], "tags": ["guarda"], "domain": "world", "secret": False, "roll": "r1"}],
   rumors=[{"statement": "o rei criou uma caixa da guarda: viúva de guarda morto em serviço recebe metade do soldo até o filho crescer, e a primeira foi a viúva do Vau", "about": [PC, MA], "accurate": True, "origin": "loc_brennvald"}],
   events=[{"type": "social", "summary": "Na audiência, o rei decreta a Caixa da Guarda (1/20 do soldo de cada guarda e o mesmo do tesouro; metade do soldo à viúva de morto em serviço até o filho mais novo fazer 14, e ao aleijado enquanto viver) e dá à viúva Marthe o soldo inteiro no primeiro ano; Hilda conta cinco mortos desde a coroação e mostra que o vigésimo é demais e que a parte do tesouro come a sobra da primavera",
            "actors": [PC, MA, HI, KU], "location": "loc_paco_brennvald", "witnesses": ["npc_adelheid", "npc_pax", "npc_theodric", "npc_ulrich"], "importance": 6}],
   memory={"episodic": "Caixa da Guarda decretada; Marthe recebe o soldo inteiro no primeiro ano; Hilda: o vigésimo é demais e a sobra da primavera cai para 8 Ouros.", "persistent": [], "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 10},
   scene={"location": "loc_paco_brennvald", "time_label": "manhã", "present": [PC, HI, KU, MA, "npc_adelheid", "npc_pax", "npc_theodric", "npc_ulrich"],
          "situation": "audiência: a primeira linha do Livro das Petições é a Caixa da Guarda; Hilda acaba de dizer que o vigésimo é demais; faltam o ferreiro, a moenda e o pasto, e o cônego espera",
          "last_image": "o saquinho de couro no pescoço de Kurt parado"},
   mentions=[PC, HI, KU, MA, "npc_adelheid", "npc_pax", "npc_theodric", "npc_ulrich", "fac_casas_antigas", "loc_paco_brennvald"],
   content_flags=[])
