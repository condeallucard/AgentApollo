from gm import *  # noqa: F403

PC, HI, KU, MA = "pc_benedikt", "npc_hilda", "npc_kurt", "npc_marthe"
caixa = {"id": "caixa_da_guarda", "nome": "Caixa da Guarda", "dono": "a guarda do reino (o rei não tira dela)", "desde_turn": "T000009",
         "saldo_copper": 0, "entrada_estacao_copper": 64800,
         "regra": "1/50 do soldo de cada guarda e soldado, e da leva enquanto recebe soldo; o tesouro não contribui: garante (paga a viúva "
                  "se a caixa faltar, antes de qualquer outra despesa do reino, até a do rei); viúva de morto em serviço recebe metade do "
                  "soldo até o filho mais novo fazer 14; aleijado em serviço, metade enquanto viver",
         "chaves": "dois guardas eleitos pelos homens; Hilda conta o livro da caixa uma vez por estação, na frente dos dois",
         "garantia": {"quem": "tesouro", "prioridade": "antes de qualquer outra despesa do reino",
                      "nota_da_fazenda": "sem teto: num ano de guerra com 100 mortos, 45 Ouros por estação contra 32 de entrada"},
         "pensionistas": [{"npc": MA, "copper_mes": 300, "pago_por": "caixa", "desde": "Primavera de K451",
                           "ate": "o filho mais novo fazer 14",
                           "a_parte": "no primeiro ano o soldo inteiro (600/mês) vem do tesouro, à parte da caixa: promessa do rei, a primeira viúva com a caixa vazia"}]}
ops = [
    {"by": "rules", "op": "inc", "file": "world/domains/dom_reino.json", "path": "despesa_estacao", "value": -162000,
     "reason": "Caixa da Guarda corrigida (T000011, TR0006): o tesouro deixa de pôr 1/20 do soldo (162000 cobres por estação); fica o soldo da Marthe à parte"},
    {"by": "rules", "op": "set", "file": "world/domains/dom_reino.json", "path": "fundos", "value": [caixa],
     "reason": "TR0006: 1/50 dos homens (1800 × 600 × 1/50 × 3 = 64800 por estação), tesouro garantidor, chaves com dois eleitos"},
    {"by": "world", "op": "append", "file": "world/table_rules.json", "path": "rules", "value": {
        "id": "TR0006", "scope": "dominio:dom_reino", "turn": "T000011", "corrige": "TR0005",
        "text": "Caixa da Guarda, corrigida no Livro das Petições: todo guarda e soldado põe 1/50 do soldo por mês, e a leva também enquanto "
                "recebe soldo; o tesouro não põe nada, mas garante: se a caixa faltar, paga a viúva antes de qualquer outra despesa do "
                "reino, até a do rei. Viúva de morto em serviço recebe metade do soldo até o filho mais novo fazer 14 anos; aleijado em "
                "serviço, metade enquanto viver. Dois guardas eleitos pelos homens guardam as chaves, e a Fazenda conta o livro da caixa "
                "por estação na frente deles. A viúva Marthe recebe pela caixa como as outras; o soldo inteiro do primeiro ano é promessa "
                "do rei e sai do tesouro, à parte, porque foi a primeira e a caixa estava vazia"}},
]
go("T000011", "T011",
   player_input=(SP_GM / "narr" / "P08.txt").read_text(encoding="utf-8").strip(),
   intent={"type": "social.talk", "actor": PC, "targets": [HI, KU, MA], "summary": "corrige a Caixa da Guarda: 1/50 dos homens, tesouro garantidor, chaves com dois eleitos"},
   relevant=True, consulted=["world/domains/dom_reino.json (militar, despesa, fundos)", "world/table_rules.json#TR0005", "world/facts.json (soldo 6 pratas/mês)"],
   resolution="Decreto do rei, sem resistência. Hilda confere a conta do rei pelo que está gravado (64.800 cobres por estação) e avisa que a garantia não tem teto (num ano de 100 mortos, 45 Ouros por estação contra 32 de entrada). Kurt faz a eleição das chaves no quartel, à noite. A parte do tesouro sai da despesa; o soldo da Marthe fica à parte.",
   npc_decisions=[{"npc": HI, "decision": "confirma a conta do rei e registra a garantia sem teto no livro do tesouro como dívida que ainda não existe", "uses_knowledge": [], "perceived": ["@0"], "checked": True},
                  {"npc": KU, "decision": "vai fazer os homens elegerem os dois das chaves hoje à noite no quartel, de mão levantada, para ninguém dizer que o dinheiro é dele", "uses_knowledge": [], "perceived": ["@0"], "checked": True},
                  {"npc": "npc_adelheid", "decision": "manda uma criada levar a viúva e os filhos para o banco com pão", "uses_knowledge": [], "perceived": ["@0"], "checked": True}],
   state_changes=ops,
   facts=[], rumors=[{"statement": "a caixa da guarda é dos guardas: eles mesmos escolhem quem guarda as chaves, e o tesouro do rei paga se a caixa faltar", "about": [PC], "accurate": True, "origin": "loc_brennvald"}],
   events=[{"type": "social", "summary": "O rei corrige a Caixa da Guarda no Livro: 1/50 do soldo dos homens (e da leva quando recebe), o tesouro só garante, dois guardas eleitos guardam as chaves e a Fazenda conta por estação na frente deles; Hilda confere 32 Ouros e meio por estação e avisa que a garantia não tem teto; Kurt marca a eleição das chaves para a noite no quartel",
            "actors": [PC, HI, KU, MA], "location": "loc_paco_brennvald", "witnesses": ["npc_adelheid", "npc_pax", "npc_theodric", "npc_ulrich"], "importance": 5}],
   memory={"episodic": "Caixa da Guarda corrigida (1/50 dos homens, tesouro garantidor sem teto, chaves com dois eleitos); sobra da primavera volta a 89 Ouros.", "persistent": [], "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 10},
   scene={"location": "loc_paco_brennvald", "time_label": "manhã", "present": [PC, HI, KU, MA, "npc_adelheid", "npc_pax", "npc_theodric", "npc_ulrich"],
          "situation": "audiência: a Caixa da Guarda corrigida no Livro; faltam o ferreiro (ferro da Muralha), a moenda da ponte caída e o pasto do Vau; o cônego espera com a carta de Milis",
          "last_image": "o cônego segurando a carta de Milis com as duas mãos"},
   mentions=[PC, HI, KU, MA, "npc_adelheid", "npc_pax", "npc_theodric", "npc_ulrich", "loc_paco_brennvald"],
   content_flags=[])
