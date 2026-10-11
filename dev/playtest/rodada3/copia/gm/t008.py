from gm import *
from driver import character
PC, TH, HI, KU, MA = "pc_benedikt", "npc_theodric", "npc_hilda", "npc_kurt", "npc_marthe"
ma = character(MA, name="Marthe", birth=(420, "outono", 7), attrs={"VIT": 11, "CON": 12}, hp=10, money=40, location="loc_paco_brennvald")
ma["profile"].update(sex="f", appearance="uns trinta anos, magra, ombros caídos; lenço preto amarrado sob o queixo; mãos vermelhas de lavar roupa em água fria",
                     personality="envergonhada de pedir, firme no que precisa", voice="curta, sem enfeite", background="viúva de um guarda do Vau afogado em serviço no inverno de K449; dois filhos pequenos; lava roupa",
                     wants="o soldo do marido para criar os filhos", wound="o gelo levou o marido e o reino esqueceu dele", unique="não sabe o que fazer com os olhos diante do trono")
ops = [
    {"by": "rules", "op": "create", "file": f"entities/characters/{MA}.json", "value": ma},
    {"by": "world", "op": "append", "file": "world/table_rules.json", "path": "rules", "value": {"id": "TR0004", "scope": "dominio:dom_reino", "turn": "T000008",
        "text": "Livro das Petições (ordem do rei, K450): cada petição é escrita com quem pediu, de onde, o que pediu, o que se decidiu e por quê, em duas cópias (arauto e Fazenda). Caso igual, decisão igual, seja quem for o rei ou o juiz"}},
]
go("T000008", "T008",
   intent={"type": "social.talk", "actor": PC, "targets": [], "summary": "cria o Livro das Petições com o porquê de cada decisão (caso igual, decisão igual) e chama a viúva"},
   relevant=True, consulted=["agent_state/npc_theodric.json", "canon org_igreja_milis (escolas de 5 anos)", "world/domains/dom_reino.json#ministros (verba do marechal)", "rules/economy.json (sem tabela de soldo)"],
   resolution="Ordem do rei, sem resistência. As casas antigas perguntam se o 'igual' chega a elas. Mundo vivo (3 turnos sem iniciativa): Theodric avança o plano da Igreja oferecendo dois escribas grátis (o pé dentro do paço). A viúva Marthe pede o soldo do marido morto em serviço; Kurt confirma e diz que o reino nunca teve soldo de viúva. O soldo de guarda (6 pratas/mês) é número do GM, coerente com a verba do marechal (~1,5 Ouro por homem por estação).",
   npc_decisions=[{"npc": TH, "decision": "aproveita o livro para oferecer em público dois escribas de Milis grátis, a partir de amanhã", "initiative": True, "uses_knowledge": [], "perceived": ["@0"],
                   "agent_state": {"intentions": ["pôr escribas de Milis dentro do paço", "falar depois do último peticionário"], "mood": "satisfeito"}},
                  {"npc": KU, "decision": "confirma a morte do guarda em serviço e diz ao rei que o reino nunca teve soldo de viúva", "uses_knowledge": [], "perceived": ["@1"]},
                  {"npc": MA, "decision": "pede o soldo do marido morto em serviço", "uses_knowledge": [], "perceived": ["@1"]}],
   state_changes=ops,
   facts=[{"statement": "o soldo de um guarda do reino de Thalmark é 6 pratas por mês; não existe soldo para viúva de guarda morto em serviço", "about": ["dom_reino"], "tags": ["guarda", "soldo"], "domain": "world", "secret": False},
          {"statement": "no inverno de K449 um guarda do Vau morreu em serviço, na patrulha da noite: o gelo cedeu no meio do Vau e levou ele e o cavalo; deixou a viúva Marthe e dois filhos pequenos", "about": [MA, "loc_vau_kessel"], "tags": ["guarda"], "domain": "world", "secret": False},
          {"statement": "o cônego Theodric ofereceu em público ao rei dois escribas de Milis, sem custo, para o Livro das Petições", "about": [TH, "fac_igreja_milis"], "tags": ["igreja"], "domain": "world", "secret": False}],
   rumors=[{"statement": "o rei mandou escrever cada sentença num livro, com o porquê, para que caso igual tenha decisão igual, seja quem for o juiz", "about": [PC], "accurate": True, "origin": "loc_brennvald"}],
   events=[{"type": "social", "summary": "Na audiência, o rei cria o Livro das Petições (quem, de onde, o quê, a decisão e o porquê, em duas cópias) e declara caso igual, decisão igual; um senhor das casas antigas pergunta se vale para o nobre; o cônego Theodric oferece dois escribas de Milis sem custo",
            "actors": [PC, TH], "location": "loc_paco_brennvald", "witnesses": [HI, KU, "npc_adelheid", "npc_pax", "npc_ulrich"], "importance": 5},
           {"type": "social", "summary": "A viúva Marthe pede o soldo do marido, guarda do Vau morto em serviço no inverno; Kurt confirma e diz que o reino nunca teve soldo de viúva",
            "actors": [MA, KU, PC], "location": "loc_paco_brennvald", "witnesses": [HI, "npc_adelheid", TH, "npc_ulrich"], "importance": 4}],
   memory={"episodic": "Livro das Petições criado (caso igual, decisão igual); Theodric oferece escribas; a viúva Marthe pede o soldo do marido.", "persistent": [], "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 10},
   scene={"location": "loc_paco_brennvald", "time_label": "manhã", "present": [PC, TH, HI, KU, MA, "npc_adelheid", "npc_pax", "npc_ulrich"],
          "situation": "audiência: primeira petição do livro, a viúva Marthe diante do trono; Theodric ofereceu escribas; ainda faltam o ferreiro, a moenda e o pasto",
          "last_image": "Hilda esperando com o ábaco parado"},
   mentions=[PC, TH, HI, KU, MA, "npc_adelheid", "npc_pax", "npc_ulrich", "fac_casas_antigas", "fac_igreja_milis", "loc_vau_kessel", "loc_paco_brennvald"],
   content_flags=[])
