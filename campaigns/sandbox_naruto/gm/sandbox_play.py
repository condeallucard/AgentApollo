"""Turnos de jogo da sandbox (depois da criação). Uso: python sandbox_play.py <worktree> <raiz>."""
import json
import os
import sys
from pathlib import Path

WT, ROOT = Path(sys.argv[1]), Path(sys.argv[2])
os.environ["RPG_ROOT"] = str(ROOT)
sys.path.insert(0, str(WT))
from engine import checks, magic  # noqa: E402
from engine import turns as T  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

CID, PC = "sandbox_naruto", "pc_shin"


def play(player_input, intent_type, build, fields, label):
    c = Campaign.open(CID)
    tid, _ = T.new_turn(c, player_input, "")
    line = build(Campaign.open(CID), tid)
    c = Campaign.open(CID)
    parts = line.split("|")
    nar = fields["narrative"].replace("{LINE}", parts[0])
    if len(parts) == 3:
        nar = nar.replace("{BEFORE}", parts[1]).replace("{AFTER}", parts[2])
    if len(parts) == 2:
        nar = nar.replace("{OUT}", parts[1])
    fields = dict(fields, narrative=nar)
    rel = f"turns/{tid}.json"
    t = c.load_copy(rel)
    t["intent"] = {**t["intent"], "type": intent_type, "actor": PC, "summary": player_input}
    for k, v in fields.items():
        t[k] = v
    c.write_now(rel, t)
    try:
        res = apply_turn(Campaign.open(CID), tid)
        print(f"✅ {label} {tid}", [w["code"] for w in res.get("warnings", [])][:12])
        return True
    except ValidationFailed as e:
        print(f"❌ {label} {tid}")
        for x in e.report.errors[:12]:
            print("   ", x["code"], x["message"][:240])
        T.discard_turn(Campaign.open(CID), tid)
        return False


def train(c, tid):
    r = checks.run_check(c, PC, "CHAKRA", "mundo:C", rank_of="katon", turn=tid, purpose="treino do Katon no campo 3")
    print("   ", r["line"])
    won = r["roll"]["degree"] in ("success", "critical_success")
    return r["line"] + "|" + ("a chama sai reta e lambe o tronco do meio, do tamanho que ele pediu" if won else
                              "a chama sai torta, morde o ar ao lado do tronco e apaga num chiado")


ok = play("Shin treina o Katon no campo, mirando o tronco do meio", "explore.search", train, {
    "resolution": "o teste de controle do Katon no campo de treino",
    "narrative": "Shin firma os pés na terra batida e corre os selos devagar.\n\n{LINE}\n\n"
                 "O ar seca na boca antes do fogo; {OUT}.\n\n"
                 "— De novo — diz Kakashi, sem tirar os olhos do livro.",
    "menu": {"options": ["tentar de novo, mais devagar nos selos", "pedir a correção ao Kakashi", "parar e comer"],
             "free": "4. Outra ação (descreva)"},
    "mentions": [PC, "npc_kakashi"],
}, "treino (check)")


def jutsu(c, tid):
    r = magic.cast_on_turn(c, tid, PC, "katon", "C", forma="Gōkakyū no Jutsu", nome="Katon: Gōkakyū no Jutsu!")
    print("   ", r["line"])
    return r["line"] + "|" + str(r["cast"]["mana_before"]) + "|" + str(r["cast"]["mana_after"])


ok = ok and play("Shin solta o Gōkakyū no tronco, gritando o nome", "explore.search", jutsu, {
    "resolution": "Shin lança o Gōkakyū no Jutsu, rank C, no tronco",
    "narrative": "Tigre, Serpente, Carneiro, Macaco, Javali, Cavalo, Tigre. Shin enche o peito.\n\n{LINE}\n\n"
                 "— Katon: Gōkakyū no Jutsu! — e a bola de fogo do tamanho de uma casa engole o tronco do meio; a resina estala.\n\n"
                 "💧 chakra {BEFORE} → {AFTER}\n\nKakashi fecha o livro devagar. — Melhor.",
    "menu": {"options": ["descansar uma hora", "pedir uma missão na torre", "perguntar ao Kakashi sobre o Chidori"],
             "free": "4. Outra ação (descreva)"},
    "mentions": [PC, "npc_kakashi"],
}, "jutsu (cast)")
c = Campaign.open(CID)
print("chakra do Shin:", c.character(PC)["stats"]["mana"])
