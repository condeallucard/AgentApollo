from gm import *  # noqa: F403

PC, HI, KU, PAX, AD = "pc_benedikt", "npc_hilda", "npc_kurt", "npc_pax", "npc_adelheid"
ops = [
    {"by": "world", "op": "append", "file": "world/table_rules.json", "path": "rules", "value": {
        "id": "TR0007", "scope": "dominio:dom_reino", "turn": "T000012",
        "text": "Lei do custo da guerra (Livro das Petições): ninguém chama a leva nem manda um homem de Thalmark para uma campanha sem "
                "que antes a Fazenda leia em voz alta, no conselho, quanto aquela guerra vai custar à Caixa da Guarda em viúvas e "
                "aleijados e de onde sai o dinheiro; vale para o Marechal e para o rei. Se a guerra não cabe na conta, o reino não a "
                "paga. Atacado, o reino defende primeiro, e a conta vem em três dias, por escrito, no mesmo livro"}},
]
go("T000012", "T012",
   player_input=(SP_GM / "narr" / "P09.txt").read_text(encoding="utf-8").strip(),
   intent={"type": "social.talk", "actor": PC, "targets": [HI, KU], "summary": "lei do custo da guerra: a Fazenda lê em voz alta o custo em viúvas antes de qualquer campanha"},
   relevant=True, consulted=["world/table_rules.json#TR0006", "agent_state/npc_kurt.json (G1 atacar Markien antes do verão)", "agent_state/npc_pax.json"],
   resolution="Decreto do rei, sem resistência: o rei limita a si mesmo e ao Marechal. Kurt engole a regra em público e devolve o que serve ao objetivo dele: a Fazenda lê também o custo de esperar Markien. Mundo vivo (3 turnos de cena desde a última iniciativa): Pax sai de trás do trono e pergunta o porquê três vezes.",
   npc_decisions=[{"npc": KU, "decision": "aceita a lei em público e pede que a Fazenda leia também quanto custa esperar Markien se rearmar", "uses_knowledge": [], "perceived": ["@0"], "checked": True, "motive": "G1"},
                  {"npc": HI, "decision": "vai pendurar a conta em vermelho na porta do tesouro, onde o Marechal passa", "uses_knowledge": [], "perceived": ["@0"], "checked": True},
                  {"npc": PAX, "decision": "sai de trás do trono e pergunta ao pai por que a guerra tem conta, três vezes seguidas", "initiative": True, "uses_knowledge": [], "perceived": ["@0"], "checked": True,
                   "agent_state": {"mood": "curioso", "intentions": ["saber por que a guerra tem conta"]}},
                  {"npc": AD, "decision": "não puxa o filho de volta; põe a mão no ombro dele e espera a resposta do rei", "uses_knowledge": [], "perceived": ["@0"], "checked": True}],
   state_changes=ops,
   facts=[],
   rumors=[{"statement": "o rei de Thalmark pendurou a própria guerra na porta do tesouro: nenhuma campanha sai sem a Fazenda ler em voz alta quantas viúvas ela custa", "about": [PC, HI], "accurate": True, "origin": "loc_brennvald"}],
   events=[{"type": "social", "summary": "O rei decreta no Livro a lei do custo da guerra (TR0007: a Fazenda lê no conselho o custo em viúvas e aleijados antes de qualquer campanha, para o Marechal e para o rei; atacado, defende e conta em três dias); Kurt aceita em público e pede a conta de esperar Markien; Pax sai de trás do trono e pergunta por que a guerra tem conta",
            "actors": [PC, HI, KU, PAX, AD], "location": "loc_paco_brennvald", "witnesses": ["npc_marthe", "npc_theodric", "npc_ulrich"], "importance": 6}],
   memory={"episodic": "Lei do custo da guerra no Livro (TR0007); Kurt pede também a conta de esperar Markien; Pax pergunta ao pai por que a guerra tem conta.",
           "persistent": [{"kind": "decision", "text": "O rei se obrigou em público: nenhuma campanha nem chamada da leva sem a Fazenda ler antes, no conselho, o custo em viúvas e aleijados (TR0007); atacado, defende e conta em três dias",
                           "importance": 6, "related": [PC, HI, KU]}],
           "resolve_persistent": [], "chronicle": None},
   time={"advance_minutes": 10},
   scene={"location": "loc_paco_brennvald", "time_label": "manhã", "present": [PC, HI, KU, "npc_marthe", AD, PAX, "npc_theodric", "npc_ulrich"],
          "situation": "audiência: lei do custo da guerra no Livro; Pax pergunta ao pai por que a guerra tem conta; faltam o ferreiro, a moenda e o pasto; o cônego espera",
          "last_image": "Pax entre o espaldar do trono e a parede, com o parafuso de ferro na mão"},
   mentions=[PC, HI, KU, PAX, AD, "npc_marthe", "npc_theodric", "npc_ulrich", "fac_markien", "loc_paco_brennvald"],
   content_flags=[])
