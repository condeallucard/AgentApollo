"""Os lances de iniciativa que o estado de um NPC sustenta, e se o dramatica com o PC sai em algum dia do sorteio (md5).

    python3 dev/playtest/leva114/lances.py <cópia> <npc>     (rodar com o cwd no engine de antes ou de depois)
"""

import sys
from pathlib import Path

sys.path.insert(0, ".")
from engine.campaign import Campaign  # noqa: E402
from engine.world import initiative_move, initiative_moves  # noqa: E402

c = Campaign(Path(sys.argv[1]))
npc, pc = sys.argv[2], c.meta["player_character"]
print(f"lances de {npc}: " + " · ".join(m for m, _ in initiative_moves(c, npc)))
for m, line in initiative_moves(c, npc):
    if m == "dramatica":
        print(f"  dramatica: {line}")
st = c.load(f"agent_state/{npc}.json", {})
hits = 0
for day in range(1, 101):  # o dia da iniciativa é a semente do sorteio
    st["next_initiative"] = {"day": day}
    c.stage(f"agent_state/{npc}.json", st)
    move, line = initiative_move(c, npc)
    hits += move == "dramatica" and pc in line
print(f"em 100 dias de iniciativa, o dramatica com o PC sai {hits} vezes")
