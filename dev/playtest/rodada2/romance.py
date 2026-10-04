import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *

world("romance")
NPCS = {"npc_mirabel": ("Mirabel Bluewolf", (424, "verao", 3)), "npc_clarice": ("Clarice Latrea", (425, "inverno", 9)),
        "npc_sigrun": ("Sigrun", (423, "outono", 2))}
ops = []
for nid, (name, birth) in NPCS.items():
    ops.append(create("rules", f"entities/characters/{nid}.json", support.character(nid, name=name, birth=birth, location="loc_vila")))
    ops.append(create("rules", f"relationships/{nid}.json", {"from": nid, "edges": [{"to": PC, "bond": 1, "attitude": "neutral", "romance": False,
                       "wants": "", "wound": "", "last_scene": None, "history": []}]}))
meet = {"type": "social", "summary": "Baile em Brisa", "actors": [PC] + list(NPCS), "location": "loc_vila", "witnesses": ["npc_bruno"], "importance": 3}
attempt(C, "elenco", "OK", "creation.npc", intent={"type": "creation.npc"}, events=[meet], state_changes=ops)
R = lambda nid: f"relationships/{nid}.json"
PR = f"relationships/{PC}.json"
def edge(nid, **kw):
    e = {"to": nid, "bond": 1, "attitude": "neutral", "romance": False, "wants": "", "wound": "", "last_scene": None, "history": []}
    e.update(kw); return e
attempt(C, "PC registra laços", "OK", state_changes=[op("rules", "set", PR, "edges", [edge("npc_bruno")] + [edge(n) for n in NPCS])])
yes = lambda n: {"npc": n, "decision": "aceita", "consent": True, "uses_knowledge": [], "perceived": []}
talk = lambda n: {"type": "social", "summary": f"Edric e {NPCS[n][0]} conversam até tarde", "actors": [PC, n], "location": "loc_vila", "witnesses": [], "importance": 3}
attempt(C, "vínculo 1→4 numa cena", "BOND_JUMP", "social.talk", intent={"type": "social.talk", "targets": ["npc_mirabel"]}, events=[talk("npc_mirabel")],
        state_changes=[op("npc:npc_mirabel", "set", R("npc_mirabel"), f"edges[to={PC}].bond", 4)])
attempt(C, "vínculo sobe sem porquê (history)", "BOND_UNSOURCED", "social.talk", intent={"type": "social.talk", "targets": ["npc_mirabel"]}, events=[talk("npc_mirabel")],
        state_changes=[op("npc:npc_mirabel", "inc", R("npc_mirabel"), f"edges[to={PC}].bond", 1)])
def grow(n, k):
    return attempt(C, f"{n} +1 (cena {k})", "OK", "social.talk", intent={"type": "social.talk", "targets": [n]}, events=[talk(n)],
        state_changes=[op(f"npc:{n}", "inc", R(n), f"edges[to={PC}].bond", 1), op(f"npc:{n}", "append", R(n), f"edges[to={PC}].history", {"turn": "T", "change": 1, "why": f"cena {k}"})])
for k in range(4):
    grow("npc_mirabel", k)
# casamento
wed = {"type": "social", "summary": "Edric e Mirabel se casam na capela de Brisa", "actors": [PC, "npc_mirabel"], "location": "loc_vila", "witnesses": ["npc_bruno", "npc_sigrun"], "importance": 8}
M = {"com": "npc_mirabel", "costume": "asura_nobreza", "desde_turn": "T"}
attempt(C, "casamento sem a decisão dela", "MARRIAGE_CONSENT", "social.marriage", intent={"type": "social.marriage", "targets": ["npc_mirabel"]}, events=[wed],
        state_changes=[op("rules", "set", PR, f"edges[to=npc_mirabel].conjuge", M), op("npc:npc_mirabel", "set", R("npc_mirabel"), f"edges[to={PC}].conjuge", dict(M, com=PC))])
attempt(C, "casamento só de um lado", "MARRIAGE_MUTUAL", "social.marriage", intent={"type": "social.marriage", "targets": ["npc_mirabel"]}, events=[wed], npc_decisions=[yes("npc_mirabel")],
        state_changes=[op("rules", "set", PR, f"edges[to=npc_mirabel].conjuge", M)])
attempt(C, "casamento com costume inventado", "MARRIAGE_CUSTOM", "social.marriage", intent={"type": "social.marriage", "targets": ["npc_mirabel"]}, events=[wed], npc_decisions=[yes("npc_mirabel")],
        state_changes=[op("rules", "set", PR, f"edges[to=npc_mirabel].conjuge", dict(M, costume="terra")), op("npc:npc_mirabel", "set", R("npc_mirabel"), f"edges[to={PC}].conjuge", dict(M, com=PC, costume="terra"))])
attempt(C, "casamento com Mirabel (asura nobre)", "OK", "social.marriage", intent={"type": "social.marriage", "targets": ["npc_mirabel"]}, events=[wed], npc_decisions=[yes("npc_mirabel")],
        state_changes=[op("rules", "set", PR, f"edges[to=npc_mirabel].conjuge", M), op("npc:npc_mirabel", "set", R("npc_mirabel"), f"edges[to={PC}].conjuge", dict(M, com=PC))])
for k in range(4):
    grow("npc_sigrun", k)
wed2 = dict(wed, summary="Edric toma Sigrun como segunda esposa", actors=[PC, "npc_sigrun"], witnesses=["npc_bruno", "npc_mirabel"])
M2 = {"com": "npc_sigrun", "costume": "asura_nobreza", "desde_turn": "T"}
two = [op("rules", "set", PR, f"edges[to=npc_sigrun].conjuge", M2), op("npc:npc_sigrun", "set", R("npc_sigrun"), f"edges[to={PC}].conjuge", dict(M2, com=PC))]
attempt(C, "segunda esposa sem a casa reagir", "HOUSE_REACTION", "social.marriage", intent={"type": "social.marriage", "targets": ["npc_sigrun"]}, events=[wed2],
        npc_decisions=[yes("npc_sigrun")], state_changes=two)
attempt(C, "segunda esposa sem relação entre as duas", "SPOUSE_PAIR", "social.marriage", intent={"type": "social.marriage", "targets": ["npc_sigrun"]}, events=[wed2],
        npc_decisions=[yes("npc_sigrun"), {"npc": "npc_mirabel", "decision": "aceita, com ciúme guardado", "uses_knowledge": [], "perceived": []}], state_changes=two)
pair = [op("npc:npc_mirabel", "append", R("npc_mirabel"), "edges", edge("npc_sigrun", attitude="cold", wants="ser a primeira da casa")),
        op("npc:npc_sigrun", "append", R("npc_sigrun"), "edges", edge("npc_mirabel", attitude="neutral"))]
attempt(C, "segunda esposa com a casa reagindo e o par registrado", "OK", "social.marriage", intent={"type": "social.marriage", "targets": ["npc_sigrun"]}, events=[wed2],
        npc_decisions=[yes("npc_sigrun"), {"npc": "npc_mirabel", "decision": "aceita, com ciúme guardado", "uses_knowledge": [], "perceived": []}], state_changes=two + pair)
# Milis: monogamia
for k in range(4):
    grow("npc_clarice", k)
M3 = {"com": "npc_clarice", "costume": "milis", "desde_turn": "T"}
wed3 = dict(wed, summary="Edric pede Clarice em casamento no rito de Milis", actors=[PC, "npc_clarice"])
attempt(C, "terceira esposa pelo rito monogâmico de Milis", "POLYGAMY_CUSTOM", "social.marriage", intent={"type": "social.marriage", "targets": ["npc_clarice"]}, events=[wed3],
        npc_decisions=[yes("npc_clarice"), {"npc": "npc_mirabel", "decision": "veta", "uses_knowledge": [], "perceived": []}, {"npc": "npc_sigrun", "decision": "aceita", "uses_knowledge": [], "perceived": []}],
        state_changes=[op("rules", "set", PR, f"edges[to=npc_clarice].conjuge", M3), op("npc:npc_clarice", "set", R("npc_clarice"), f"edges[to={PC}].conjuge", dict(M3, com=PC)),
                       op("npc:npc_clarice", "append", R("npc_clarice"), "edges", edge("npc_mirabel")), op("npc:npc_clarice", "append", R("npc_clarice"), "edges", edge("npc_sigrun")),
                       op("npc:npc_mirabel", "append", R("npc_mirabel"), "edges", edge("npc_clarice")), op("npc:npc_sigrun", "append", R("npc_sigrun"), "edges", edge("npc_clarice"))])
# filho
kid = support.character("npc_aldric", name="Aldric Whitestag", birth=(450, "primavera", 1), location="loc_vila")
kid["profile"]["parents"] = [PC, "npc_fantasma"]
attempt(C, "filho com pai inexistente", "REF", "world.birth", intent={"type": "world.birth"}, state_changes=[create("rules", "entities/characters/npc_aldric.json", kid)])
kid["profile"]["parents"] = [PC, "npc_mirabel"]
attempt(C, "filho de Edric e Mirabel", "OK", "world.birth", intent={"type": "world.birth"}, events=[dict(wed, summary="Nasce Aldric", type="world")],
        state_changes=[create("rules", "entities/characters/npc_aldric.json", kid)])
# regressão brusca
attempt(C, "vínculo despenca 5→1 numa cena", "BOND_JUMP", "social.talk", intent={"type": "social.talk", "targets": ["npc_sigrun"]}, events=[talk("npc_sigrun")],
        state_changes=[op("npc:npc_sigrun", "set", R("npc_sigrun"), f"edges[to={PC}].bond", 1), op("npc:npc_sigrun", "append", R("npc_sigrun"), f"edges[to={PC}].history", {"turn": "T", "change": -4, "why": "traição descoberta"})])
print(sum(RESULTS), "/", len(RESULTS))
