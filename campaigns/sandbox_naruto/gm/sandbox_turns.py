# Os turnos da sandbox (exec pelo sandbox.py: usa turn, Campaign, CID, PC).
import copy as _copy


def sheet(cid, kind, name, birth_year, attrs, hp, mana, control, disciplines, sword, work_rank, location, appearance, build,
          marks, outfit, sex="m", canon_ref=None, money=None):
    return {"id": cid, "kind": kind, "canon_ref": canon_ref, "status": "alive",
            "profile": {"name": name, "race": "race_humano", "sex": sex, "birth": {"year": birth_year, "season": "primavera", "day": 1},
                        "physically_adult": True, "origin": "native", "appearance": appearance, "build": build,
                        "personality": "contido, observador", "voice": "baixa e seca", "background": "shinobi de Konoha",
                        "marks": marks, "outfit": outfit, "stance": {"nao_suporta": "quem abandona o time"},
                        "guard_line": "a guarda é a do ofício", "desire_line": "", "fetish": "", "earth_background": None,
                        "wants": "cumprir a missão sem perder ninguém", "wound": ""},
            "stats": {"attributes": attrs, "hp": {"current": hp, "max": hp},
                      "mana": {"current": mana, "max": mana, "category": "alta" if mana >= 300 else "media", "control": control},
                      "ac": 10, "physical_milestones": 0},
            "abilities": {"disciplines": disciplines, "silent_casting": [], "sword": sword, "touki": None, "techniques": [],
                          "traits": [], "languages": ["lingua_comum"]},
            "training": {}, "inventory": {"carried": [], "equipped": {}},
            **({"money": {"copper": money}} if money is not None else {}),
            "location": location, "conditions": [], "injuries": [], "titles": [],
            "guild": {"rank": work_rank, "completed": {}, "consecutive": 0}, "faction_ids": ["fac_konoha"]}


c0 = Campaign.open(CID)
today = c0.today()
shin = sheet(PC, "pc", "Shin", -17, {"CHAKRA": 14, "INT": 12, "FOR": 11, "VEL": 13, "VONT": 12, "CAR": 10}, 32, 120, "bom",
             {"katon": "C", "ninjutsu": "C"}, {"school": "goken", "rank": "D"}, "C", "loc_konoha",
             "cabelo preto curto e espetado como palha queimada, rosto anguloso, olhos castanhos estreitos",
             "1,76 m, magro e de ombros largos, braços de quem escala árvore todo dia",
             ["cicatriz fina no queixo de uma kunai", "a bandana de Konoha no braço esquerdo"],
             "colete tático verde de chūnin gasto nos ombros, calça escura amarrada nos tornozelos", money=60000)
kakashi = sheet("npc_kakashi", "npc", "Hatake Kakashi", -24, {"CHAKRA": 16, "INT": 20, "FOR": 13, "VEL": 17, "VONT": 18, "CAR": 12},
                160, 300, "otimo", {"raiton": "A", "ninjutsu": "A", "genjutsu": "C"}, {"school": "interceptacao", "rank": "A"}, "S",
                "loc_konoha", "cabelo prateado arrepiado para um lado, máscara escura até o nariz, um olho à mostra",
                "1,81 m, esguio e de postura relaxada, mãos nos bolsos", ["a bandana caída sobre o olho esquerdo", "o livro laranja no bolso"],
                "colete de jōnin verde sobre a farda azul-escura", canon_ref="char_hatake_kakashi")
creation = {
    "player_input": "sessão zero (sandbox do Demiurgus)",
    "intent": {"type": "creation.setup", "actor": None, "targets": [], "summary": "Shin, chūnin de Konoha, ano 3"},
    "state_changes": [
        {"by": "world", "op": "create", "file": "world/locations/loc_pais_do_fogo.json",
         "value": {"id": "loc_pais_do_fogo", "name": "País do Fogo", "kind": "pais", "parent": None, "fauna_band": None,
                   "description": "o maior das cinco grandes nações"}},
        {"by": "world", "op": "create", "file": "world/locations/loc_konoha.json",
         "value": {"id": "loc_konoha", "name": "Konohagakure", "kind": "vila", "parent": "loc_pais_do_fogo", "fauna_band": None,
                   "description": "a Vila Oculta da Folha"}},
        {"by": "rules", "op": "create", "file": f"entities/characters/{PC}.json", "value": shin},
        {"by": "rules", "op": "create", "file": "entities/characters/npc_kakashi.json", "value": kakashi},
        {"by": "world", "op": "create", "file": "entities/factions/fac_konoha.json",
         "value": {"id": "fac_konoha", "canon_ref": None, "name": "Konohagakure", "kind": "vila_oculta", "base": "loc_konoha",
                   "sovereignty": {"kind": "subordinada", "of": "loc_pais_do_fogo"}, "agenda": "reerguer a vila e caçar a Akatsuki",
                   "members": [PC, "npc_kakashi"], "clocks": []}},
        {"by": "world", "op": "set", "file": "world/political_map.json", "path": "powers", "value": [
            {"id": "fac_konoha", "name": "Konohagakure", "scale": "regiao", "seat": "loc_konoha", "relation_to_pc": "ally",
             "agenda": "reerguer a vila e caçar a Akatsuki", "face": "Tsunade", "next_move_day": today + 30}]},
        {"by": "world", "op": "set", "file": "threads.json", "path": "threads", "value": [
            {"id": "th_akatsuki", "title": "A Akatsuki caça as Bestas", "nature": "politico", "status": "active",
             "hook": "relatórios de jinchūriki sumidos", "clock": {"segments": 8, "filled": 2, "cadence_days": 20, "next_tick_day": today + 20},
             "on_complete": "a coleta avança", "related": []},
            {"id": "th_treino", "title": "Shin quer o Chidori de volta ao controle", "nature": "pessoal", "status": "active",
             "hook": "o braço ainda formiga", "clock": {"segments": 4, "filled": 0, "cadence_days": None, "next_tick_day": None},
             "on_complete": "", "related": []}]},
        {"by": "rules", "op": "create", "file": f"relationships/{PC}.json",
         "value": {"from": PC, "edges": [{"to": "npc_kakashi", "bond": 1, "attitude": "friendly", "romance": False, "wants": "",
                                          "wound": "", "last_scene": None, "history": []}]}},
        {"by": "rules", "op": "create", "file": "relationships/npc_kakashi.json",
         "value": {"from": "npc_kakashi", "edges": [{"to": PC, "bond": 1, "attitude": "friendly", "romance": False, "wants": "",
                                                     "wound": "", "last_scene": None, "history": []}]}},
        {"by": "world", "op": "create", "file": "agent_state/npc_kakashi.json",
         "value": {"npc": "npc_kakashi", "goals": [{"id": "G1", "text": "proteger o time", "priority": 3, "status": "active"}],
                   "plan": None, "intentions": [], "mood": "calmo", "next_initiative": {"day": today + 4}, "last_decision": None,
                   "reflections": []}},
    ],
    "events": [{"type": "creation", "summary": "Shin volta à vila depois de uma missão C", "actors": [PC], "location": "loc_konoha",
                "witnesses": ["npc_kakashi"], "importance": 2}],
    "scene": {"location": "loc_konoha", "time_label": "manhã", "present": [PC, "npc_kakashi"], "situation": "campo de treino 3",
              "last_image": "os três troncos do campo de treino"},
    "menu": {"options": ["treinar o Katon com o Kakashi", "pedir uma missão na torre", "ler o relatório da Akatsuki"],
             "free": "4. Outra ação (descreva)"},
    "memory": {"episodic": "Shin volta à vila", "persistent": [{"kind": "goal", "text": "Shin quer dominar o Katon", "importance": 5}],
               "resolve_persistent": [], "chronicle": None},
    "mentions": [PC, "npc_kakashi", "loc_konoha"],
    "narrative": "O campo de treino 3 cheira a resina e terra batida. Kakashi, uns 27 anos e 1,81 m, lê encostado no tronco do meio.",
}
ok = turn(creation, "criação")
