"""O que o GM foi buscar no estado da campanha, por turno jogado (play.json do transcripts.py)."""
import json, sys, re, collections

play = json.load(open(sys.argv[1], encoding="utf-8"))
game = [t for t in play if t["applied"]]
targets = collections.Counter()
keys = collections.Counter()
grep_ids = collections.Counter()
n = 0
for t in game:
    for c in t["calls"]:
        if "estado" in c["kind"] or c["kind"] == "shell":
            w = c["what"].replace("\\", "/")
            n += 1
            for f in set(re.findall(r"(agent_state/[\w_]+\.json|entities/characters/[\w_]+\.json|knowledge/[\w_]+\.json|relationships/[\w_]+\.json|events/S\d+\.json|events/|memory/[\w_/.]+|world/[\w_]+\.json|world/locations|quests/|threads\.json|scene\.json|campaign\.json|turns/T\d+\.json|turns/)", w)):
                f = re.sub(r"(npc|pc)_\w+", "<id>", f)
                f = re.sub(r"S\d+|T\d+", "<n>", f)
                targets[f] += 1
            for k in re.findall(r"\[['\"]([\w_]+)['\"]\]", w):
                keys[k] += 1
            if "grep" in w:
                grep_ids["grep com id (npc_/loc_/K/E)" if re.search(r"grep[^|]*(npc_|loc_|K\d{3}|E\d{4}|pc_)", w) else "grep por palavra"] += 1
print("chamadas de estado/shell em turnos jogados:", n)
for f, k in targets.most_common(30):
    print(f"  {k:4d} {f}")
print("chaves:", keys.most_common(30))
print(grep_ids)
