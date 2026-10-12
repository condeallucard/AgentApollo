"""Réplica da CD derivada de quem resiste (achado klein_caelwyn T000146; 88334ff:dev/plano_cd_quem_resiste.md, fase F5).

As 26 rolagens com CD (fora as de CA) da klein_caelwyn, de T000003 a T000148, refeitas pela forma nova numa cópia
isolada: a CD de antes, a de agora, e se a forma velha seria recusada. Depois, os critérios do SM §34–35 ✅/🔴.
A natureza social gravada na cópia é a que o DM já usava para cada um (o que o OOC pede para gravar na campanha).

    python3 dev/playtest/cd_replay.py
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

root = sandbox("cd_replay")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
NATURE = {"npc_gerhardt": "elite_mortal", "npc_odilia": "elite_mortal", "npc_bertram": "elite_mortal", "npc_mirabel": "profissional"}
for cid, cat in NATURE.items():
    f = root / "campaigns" / "klein_caelwyn" / "entities" / "characters" / f"{cid}.json"
    sheet = json.loads(f.read_text(encoding="utf-8"))
    sheet["profile"]["social_category"] = cat
    f.write_bytes(json.dumps(sheet, ensure_ascii=False, indent=2).encode("utf-8"))

sys.path.insert(0, str(root))  # o engine da cópia
from engine import checks  # noqa: E402
from engine.campaign import Campaign  # noqa: E402
from engine.errors import EngineError  # noqa: E402

checks._guard_social_check = lambda *a, **k: None  # a réplica não tem os turnos propostos; a etiqueta não é o que se mede aqui
C = Campaign.open("klein_caelwyn")
D10 = lambda sides: 10  # noqa: E731

# turno, ator, perícia, atributo, CD de antes, spec de antes, spec de agora, o que é
CASES = [
    ("T000003", "pc_klein", "persuasao", None, 15, "social:elite_mortal", "vs:npc_gerhardt", "a corte e Gerhardt"),
    ("T000018", "npc_mirabel", None, "FOR", 12, "passive:pc_klein:FOR", "passive:pc_klein:FOR", "manter a espada"),
    ("T000019", "pc_klein", "persuasao", None, 13, "social:profissional", "vs:npc_mirabel", "Mirabel encerra o duelo"),
    ("T000042", "pc_klein", "persuasao", None, 15, "social:elite_mortal", "vs:npc_gerhardt", "negociar com Gerhardt"),
    ("T000055", "pc_klein", None, "CON", 15, "threat:C", "mundo:C", "segurar a abóbada (obstáculo)"),
    ("T000056", "pc_klein", None, "INT", 15, "threat:C", "mundo:C", "cristal (obstáculo)"),
    ("T000062", "npc_greta", None, "INT", 14, "passive:pc_klein:CAR", "passive:pc_klein:CAR", "contra a passiva do Klein"),
    ("T000063", "npc_thomas", "furtividade", None, 12, "threat:D", "vs:comum", "rua: os dois do Urso"),
    ("T000063", "pc_klein", "furtividade", None, 12, "threat:D", "vs:comum", "rua: os dois do Urso"),
    ("T000065", "npc_cordelia", None, "INT", 14, "passive:pc_klein:CAR", "passive:pc_klein:CAR", "contra a passiva do Klein"),
    ("T000065", "npc_ithriel", None, "INT", 14, "passive:pc_klein:CAR", "passive:pc_klein:CAR", "contra a passiva do Klein"),
    ("T000065", "npc_nayra", None, "INT", 14, "passive:pc_klein:CAR", "passive:pc_klein:CAR", "contra a passiva do Klein"),
    ("T000065", "npc_bettina", None, "INT", 14, "passive:pc_klein:CAR", "passive:pc_klein:CAR", "contra a passiva do Klein"),
    ("T000071", "npc_ithriel", None, "INT", 15, "threat:C", "mundo:C", "decifrar o disco (obstáculo)"),
    ("T000081", "pc_klein", None, "INT", 12, "threat:D", "mundo:D", "decalque e metal (obstáculo)"),
    ("T000093", "pc_klein", "intimidacao", None, 15, "social:elite_mortal", "vs:elite_mortal", "a corte na posse"),
    ("T000112", "npc_thomas", "furtividade", None, 12, "threat:D", "vs:comum", "seguir o homem da cidade baixa"),
    ("T000113", "pc_klein", "percepcao", None, 12, "threat:D", "mundo:D", "ler o solar (ninguém se esconde: discutível)"),
    ("T000115", "pc_klein", "intimidacao", None, 10, "social:comum:10", "vs:comum", "o valete"),
    ("T000125", "pc_klein", "investigacao", None, 18, "18", "passive:npc_odilia:INT", "o livro que Odília escreveu"),
    ("T000128", "pc_klein", "investigacao", None, 13, "passive:npc_odilia:INT", "passive:npc_odilia:INT", "a cópia de Odília"),
    ("T000132", "pc_klein", "persuasao", None, 16, "social:elite_mortal:16", "vs:npc_odilia,npc_bertram", "o voto de Odília e Bertram"),
    ("T000139", "pc_klein", "investigacao", None, 15, "threat:C", "mundo:C", "relevo da pena (pista sem autor)"),
    ("T000143", "npc_thomas", "persuasao", None, 9, "social:comum", "vs:comum", "o cavalariço velho"),
    ("T000146", "pc_klein", "furtividade", None, 18, "threat:B", "vs:comum,profissional", "desertores e a maga"),
    ("T000148", "pc_klein", "intimidacao", None, 13, "social:profissional", "vs:profissional", "intimidação profissional"),
]


def run(actor, skill, attr, spec):
    try:
        return checks.run_check(C, actor, attr, spec, skill=skill, rng=D10)["roll"]
    except EngineError as e:
        return {"error": e.code}


print(f"{'turno':8} {'ator':13} {'perícia':12} {'antes':>5} {'agora':>5}  forma    velha        o que é")
changed = refused = 0
for turn, actor, skill, attr, old_dc, old_spec, new_spec, what in CASES:
    new = run(actor, skill, attr, new_spec)
    old = run(actor, skill, attr, old_spec)
    if "error" in new:
        print(f"🔴 {turn} {actor}: a forma nova falhou ({new['error']})")
        continue
    flag = "recusada" if old.get("error") == "DC_WRONG_FORM" else ("à mão" if old.get("derived") is False else "aceita")
    changed += new["dc"] != old_dc
    refused += flag == "recusada"
    mark = "↓" if new["dc"] < old_dc else ("↑" if new["dc"] > old_dc else " ")
    print(f"{turn:8} {actor:13} {(skill or attr):12} {old_dc:>5} {new['dc']:>4}{mark}  {new['form']:8} {flag:12} {what}")
print(f"\n{len(CASES)} casos · CD mudou em {changed} · forma velha recusada em {refused}")

# critérios do SM, com a forma nova
ok = []
a = run("pc_klein", "furtividade", None, "vs:comum,profissional")["dc"]
b = run("npc_thomas", "furtividade", None, "vs:comum,profissional")["dc"]
ok.append(("SM §35 Justiça Absoluta: a CD não depende de quem rola (Klein × Thomas)", a == b))
mortal = [run("pc_klein", "furtividade", None, f"vs:{k}")["dc"] for k in ("comum", "profissional", "elite_mortal")]
ok.append(("SM §35: mortal no teto 16 (comum, profissional, elite)", max(mortal) <= 16))
gerhardt = run("pc_klein", "persuasao", None, "vs:npc_gerhardt")["dc"]  # barreira Santo: 'Praticante Santo+' 16–18, meio 17
odilia = run("pc_klein", "persuasao", None, "vs:npc_odilia")["dc"]  # sem arte: a natureza gravada, elite 15 (CAR 12 daria 11)
ok.append(("SM §35: o social segue a natureza e o rank, não o carisma (Gerhardt Santo 17, Odília elite 15)",
           (gerhardt, odilia) == (17, 15)))
auto = checks.run_check(C, "pc_klein", "CON", "mundo:D", rank_of="barreira", rng=D10)["roll"]["degree"]
ok.append(("SM §34: 2+ ranks acima não rola (barreira Rei × obstáculo D)", auto == "auto_success"))
gone = all(run("pc_klein", "furtividade", None, s).get("error") == "DC_WRONG_FORM" for s in ("threat:B", "mundo:B", "18"))
ok.append(("achado T000146: Furtividade com a ameaça ou à mão é recusada", gone))
print()
for text, good in ok:
    print(("✅ " if good else "🔴 ") + text)
sys.exit(0 if all(g for _, g in ok) else 1)
