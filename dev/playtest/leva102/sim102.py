"""Leva 102 ([DEV] do scene.present, decisão do autor 2026-11-07): o EVENT_OUTSIDE_SCENE nos turnos de vários eventos.
Uso: RPG_ROOT=<worktree> python3 -X utf8 sim102.py <raiz das campanhas> <cópia da dante>.

1. Replay: a regra nova sobre todos os turnos de cena aplicados da dante e da klein, com a cena de antes de cada turno
   reconstruída dos turnos anteriores (o ledger não muda);
2. jogada numa cópia da dante: um turno de dois eventos, a Frida falando pelo Elo da guilda (não avisa) e a Hilda no
   labirinto fora do present (avisa); depois, com a Hilda no present, nada.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.environ["RPG_ROOT"])
from engine import apply_npc  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402
from engine.validate import Report  # noqa: E402

ROOT, COPY = Path(sys.argv[1]), sys.argv[2]


def out(*a):
    print(*a, flush=True)


class Past:
    """A campanha vista no começo de um turno antigo: só o que o _check_event_scene lê."""

    def __init__(self, c, scene):
        self.c, self.scene, self.meta = c, scene, c.meta

    def load(self, rel, default=None):
        return self.scene if rel == "scene.json" else self.c.load(rel, default)

    def character_path(self, cid):
        return self.c.character_path(cid)


out("## 1. Replay nos turnos aplicados")
for cid in ("dante_silbern", "klein_caelwyn"):
    c = Campaign.open(str(ROOT / cid))
    scene, hits, total = {}, [], 0
    for rel in sorted((c.root / "turns").glob("T*.json")):
        t = json.loads(rel.read_text(encoding="utf-8"))
        if t.get("status") != "applied":
            continue
        kind = (t.get("intent") or {}).get("type") or ""
        if not kind.startswith(("meta.", "world.", "creation.")) and scene.get("present"):
            total += 1
            rep = Report()
            apply_npc._check_event_scene(Past(c, dict(scene)), t, rep)
            for w in rep.warnings:
                hits.append((t["turn"], len(t.get("events") or []), w["message"].split(" não estava")[0]))
        new = t.get("scene") or {}
        scene = {**scene, **{k: v for k, v in new.items() if k in ("present", "location") and v is not None}}
    out(f"\n{cid}: {total} turnos de cena; o aviso sai em {len({h[0] for h in hits})} turnos "
        f"({len([h for h in hits if h[1] > 1])} avisos em turnos de vários eventos, os novos)")
    out("   quem: " + str(Counter(n.strip() for h in hits for n in h[2].split(": ", 1)[1].split(",")).most_common(8)))
    for h in hits:
        if cid == "dante_silbern" or h[1] > 1:
            out(f"   {h[0]} ({h[1]} eventos): {h[2]}")

out("\n## 2. Jogada numa cópia da dante")
c = Campaign.open(COPY)
scene = c.load("scene.json")
out(f"   cena: {scene.get('location')} · present: {scene.get('present')}")
pc = c.meta["player_character"]
elo = {"type": "social", "summary": "Pelo Elo, Frida diz a Dante que Albrecht pagou o adiantamento", "location": "loc_guilda_ars",
       "actors": ["npc_frida", "npc_albrecht_guilda"], "witnesses": [pc], "importance": 2}
here = {"type": "social", "summary": "Hilda desce a escada e fala com Dante", "location": scene["location"],
        "actors": [pc, "npc_hilda"], "witnesses": ["npc_gerard"], "importance": 2}
menu = {"options": ["Seguir", "Olhar em volta", "Falar com o grupo"], "free": "4. Outra ação (descreva)"}
text = "Dante ouve Frida pelo Elo; Hilda desce a escada.\n\n1. Seguir\n2. Olhar em volta\n3. Falar com o grupo\n4. Outra ação (descreva)"


def play(label, **fields):
    from engine import turns as turns_mod

    tid, _ = turns_mod.new_turn(Campaign.open(COPY), label, "social.conversa")
    cc = Campaign.open(COPY)
    t = cc.load_copy(f"turns/{tid}.json")
    t.update(narrative=text, menu=menu, mentions=[pc, "npc_frida", "npc_hilda"], resolution="simulação", **fields)
    cc.write_now(f"turns/{tid}.json", t)
    try:
        r = apply_turn(Campaign.open(COPY), tid)
    except ValidationFailed as e:
        out(f"   ❌ {[x['code'] for x in e.report.errors]}")
        turns_mod.discard_turn(Campaign.open(COPY), tid)
        return
    ws = [w for w in r["warnings"] if w["code"] == "EVENT_OUTSIDE_SCENE"]
    out(f"   ✅ {tid} {label}: " + ("; ".join(f"⚠️ [EVENT_OUTSIDE_SCENE] {w['message']}" for w in ws) or "sem EVENT_OUTSIDE_SCENE"))


for rel in sorted((Path(COPY) / "turns").glob("T*.json")):  # o turno ao vivo ainda proposto sai da cópia
    if json.loads(rel.read_text(encoding="utf-8")).get("status") == "proposed":
        from engine import turns as turns_mod
        turns_mod.discard_turn(Campaign.open(COPY), rel.stem)
play("Elo da guilda + Hilda no ninho, fora do present", events=[elo, here],
     reward_deferred="a mantícora se paga no Palácio, com as cabeças (simulação)")
play("só o Elo da guilda", events=[elo])
play("Elo + Hilda com o present", events=[elo, here], scene={"present": list(scene.get("present") or []) + ["npc_hilda"]})
