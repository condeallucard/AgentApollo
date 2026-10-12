"""Bench do Estilo de quem defende (2026-10-12): duelos entre espadachins com os números das regras.

Pergunta do autor: o Estilo vale para quem defende? Antes de copiar a regra do Naruto RPG (TESTES §32-5: o Estilo de
quem defende vira desvantagem de quem ataca, que é o Protection do 5e), medir contra o SM e contra outros RPGs.

Desenhos:
  D0  hoje: só a CA da escola (Deus-Água +2, Deus-Espada −1)
  D1  Naruto / 5e Protection: Deus-Água impõe desvantagem a quem ataca (teto: supõe a condição sempre valendo)
  D3  SM §34 'APARAR/CONTRA: reação, teste oposto; Deus-Água com vantagem' (GURPS e Mythras: defesa ativa):
      depois do acerto, quem tem espada rola d20 + mod + rank; total ≥ o do golpe = aparado. 20 natural não se apara
      (GURPS: crítico tira a defesa ativa). Uma reação por rodada. O Deus-Água contra-ataca quando apara (SM §19):
        D3a em toda aparada (SM ao pé da letra) · D3b com folga ≥ 5 · D3c com folga ≥ 10 (PF2: o Riposte só sai na
        falha crítica de quem ataca)

  Variantes "+": o Deus-Espada nega a vantagem de quem apara (Golpe da Luz) e o Deus-Norte finta como ação bônus (+2; vencida,
  o golpe não se apara). "+25%"/"+50%": o +dano do Deus-Espada soma essa fração dos dados do golpe.
  O que entrou no engine (decisões do autor, 2026-10-12): D3c+25% (rules/combat.json#defense; swordsmanship.json#schools).

Critérios (frase do SM → medida):
  S2  §19 Deus-Água 'DEFESA': entre iguais, é a escola mais difícil de acertar
  S3  §19 Deus-Espada 'OFENSA PURA … penalidade defensiva': entre iguais, é a que mais acerta dano por rodada e a mais fácil
      de acertar
  S4  §34 '1 RANK ACIMA: vantagem em tudo; inimigo só ameaça com números, terreno ou refém': o Rei vence o Santo Deus-Água
      sozinho em ≥ 90% (leitura: 'só ameaça com números' = no um contra um quase não ameaça)
  S5  §34 'MESMO RANK: combate pleno': nenhuma escola atropela outra entre iguais — mostrar a tabela; o critério de corte
      (nenhum duelo além de 70/30) é leitura minha, e vai ao autor como tal
"""

from __future__ import annotations

import json
import random
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RULES = Path(__file__).resolve().parents[2] / "universes" / "mushoku_tensei" / "rules"
R = {n: json.loads((RULES / f"{n}.json").read_text(encoding="utf-8")) for n in ("combat", "ranks", "swordsmanship", "attributes")}
SCHOOLS = {k: v["mechanics"] for k, v in R["swordsmanship"]["schools"].items()}
VERDICT: list[bool] = []


def crit(name: str, ok: bool, detail: str) -> None:
    VERDICT.append(ok)
    print(f"   {'✅' if ok else '🔴'} {name}: {detail}")


def fighter(school: str, rank: str = "santo") -> dict:
    """Espadachim AGI 18 (+4), armadura +1, com o PV, o bônus e o dano extra do rank (attributes, ranks, combat)."""
    m = SCHOOLS[school]
    return {"school": school, "rank": rank, "ri": R["ranks"]["order"].index(rank), "mod": 4,
            "atk": 4 + R["ranks"]["attack_bonus"][rank], "ac": 10 + 4 + 1 + m.get("ac", 0),
            "hp": R["attributes"]["derived"]["hp_max"]["rank_floor"][rank], "dmg_bonus": 4 + m.get("damage", 0),
            "dice": 1 + int(R["combat"]["sword_rank_extra_damage"][rank].split("d")[0]), "init": 4 + m.get("initiative", 0)}


def d20(rng, mode="n"):
    a, b = rng.randint(1, 20), rng.randint(1, 20)
    return max(a, b) if mode == "a" else min(a, b) if mode == "d" else a


def mode_of(adv: bool, dis: bool) -> str:
    return "n" if adv == dis else "a" if adv else "d"


def strike(rng, att, de, design, react, stats, counter=True, feinted=False):
    """Um golpe de att em de; devolve o dano. ``react[id]`` diz se a reação de quem apanha ainda está livre.
    ``feinted``: o alvo comprou a finta do Deus-Norte e não apara este golpe (variantes +)."""
    gap = att["ri"] - de["ri"]
    adv = gap >= 1
    dis = gap <= -1 or (design == "D1" and de["school"] == "deus_agua")
    roll = d20(rng, mode_of(adv, dis))
    total = roll + att["atk"]
    stats["attacks"] += 1
    if roll == 1 or (roll != 20 and total < de["ac"]):
        return 0
    if design.startswith("D3") and roll != 20 and react[id(de)] and not feinted:
        react[id(de)] = False
        fast = "+" in design and att["school"] == "deus_espada"  # Golpe da Luz: mais rápido que reação (SM §20)
        p = d20(rng, mode_of((SCHOOLS[de["school"]].get("parry_advantage", False) and not fast) or gap <= -1, gap >= 1)) + de["atk"]
        if p >= total:
            stats["parried"] += 1
            need = {"D3a": 0, "D3b": 5, "D3c": 10}[design[:3]]
            if counter and SCHOOLS[de["school"]].get("counter_on_parry") and p - total >= need:
                stats["counters"] += 1
                att["hp"] -= strike(rng, de, att, design, react, stats, counter=False)
            return 0
    stats["hits"] += 1
    margin = total - de["ac"]
    extra = 1.0 if roll == 20 else 1.0 if margin >= 20 else 0.5 if margin >= 10 else 0.0
    n = att["dice"] + int(att["dice"] * extra)
    if att["school"] == "deus_espada" and "%" in design:  # +dano do Deus-Espada como fração dos dados do rank
        n += round(att["dice"] * int(design.split("%")[0].split("+")[-1]) / 100)
    return sum(rng.randint(1, 8) for _ in range(n)) + att["dmg_bonus"]


def duel(rng, a, b, design):
    a, b = dict(a), dict(b)
    first, second = sorted((a, b), key=lambda f: -(rng.randint(1, 20) + f["init"]))
    stats = {"attacks": 0, "hits": 0, "parried": 0, "counters": 0}
    react = {id(a): True, id(b): True}
    for rnd in range(1, 200):
        for att, de in ((first, second), (second, first)):
            react[id(att)] = True  # a reação volta no começo do próprio turno (5e, PF2)
            feinted = False
            if "+" in design and att["school"] == "deus_norte":  # finta como ação bônus, +2 da escola (SM §19, §34)
                feinted = d20(rng) + att["atk"] + 2 > d20(rng) + de["atk"]
            de["hp"] -= strike(rng, att, de, design, react, stats, feinted=feinted)
            if de["hp"] <= 0 or att["hp"] <= 0:
                return (a if b["hp"] <= 0 else b)["school"], rnd, stats
    return None, 200, stats


def table(design, n=3000):
    rng = random.Random(7)
    names = list(SCHOOLS)
    out = {}
    for x in names:
        for y in names:
            wins, rounds, agg = 0, [], {"attacks": 0, "hits": 0, "parried": 0, "counters": 0}
            for i in range(n):
                w, r, s = duel(rng, fighter(x), fighter(y), design)
                wins += w == x
                rounds.append(r)
                for k in agg:
                    agg[k] += s[k]
            out[(x, y)] = {"win": wins / n, "rounds": statistics.median(rounds), **agg}
    return out


def hit_rate(design, school, attacker="deus_norte", n=60000):
    """Fração dos golpes de um igual que tiram PV de ``school`` (sem contar o contra-ataque)."""
    rng = random.Random(11)
    hits = 0
    for _ in range(n):
        de = fighter(school)
        st = {"attacks": 0, "hits": 0, "parried": 0, "counters": 0}
        hits += strike(rng, fighter(attacker), de, design, {id(de): True}, st, counter=False) > 0
    return hits / n


def dpr(design, school, n=60000):
    """Dano médio por rodada de ``school`` contra um Deus-Norte igual (a escola neutra)."""
    rng = random.Random(13)
    total = 0
    for _ in range(n):
        de = fighter("deus_norte")
        st = {"attacks": 0, "hits": 0, "parried": 0, "counters": 0}
        total += strike(rng, fighter(school), de, design, {id(de): True}, st, counter=False)
    return total / n


DESIGNS = sys.argv[1:] or ["D0", "D1", "D3a", "D3b", "D3c", "D3b+", "D3c+", "D3c+25%", "D3c+50%"]
SHORT = {"deus_espada": "Espada", "deus_agua": "Água", "deus_norte": "Norte"}
for design in DESIGNS:
    print(f"\n{design}")
    hr = {s: hit_rate(design, s) for s in SCHOOLS}
    dm = {s: dpr(design, s) for s in SCHOOLS}
    print("   acerto de um igual em: " + " · ".join(f"{SHORT[s]} {v:.0%}" for s, v in hr.items())
          + "   |   dano/rodada contra Norte: " + " · ".join(f"{SHORT[s]} {v:.1f}" for s, v in dm.items()))
    t = table(design)
    for x in SCHOOLS:
        print("   " + f"{SHORT[x]:>6} vence " + " · ".join(f"{SHORT[y]} {t[(x, y)]['win']:.0%}" for y in SCHOOLS if y != x)
              + f"   (rodadas, mediana contra Norte: {t[(x, 'deus_norte')]['rounds']})")
    agua = t[("deus_agua", "deus_espada")]
    if design.startswith("D3"):
        print(f"   Água × Espada: {agua['parried'] / max(agua['attacks'], 1):.0%} dos golpes aparados, "
              f"{agua['counters'] / max(agua['attacks'], 1):.0%} viram contra-ataque")
    worst = max(max(v["win"], 1 - v["win"]) for (x, y), v in t.items() if x != y)
    crit(f"{design} · S2 Deus-Água é a mais difícil de acertar", hr["deus_agua"] == min(hr.values()), f"{hr['deus_agua']:.0%}")
    crit(f"{design} · S3 Deus-Espada dá mais dano e é a mais fácil de acertar",
         dm["deus_espada"] == max(dm.values()) and hr["deus_espada"] == max(hr.values()),
         f"dano {dm['deus_espada']:.1f}, acerto nela {hr['deus_espada']:.0%}")
    rng = random.Random(5)
    rei = sum(duel(rng, fighter("deus_norte", "rei"), fighter("deus_agua"), design)[0] == "deus_norte" for _ in range(2000)) / 2000
    crit(f"{design} · S4 Rei vence Santo Deus-Água no um contra um", rei >= 0.9, f"{rei:.0%}")
    crit(f"{design} · S5 nenhum duelo entre iguais além de 70/30", worst <= 0.70, f"pior {worst:.0%}")

print(f"\n{sum(VERDICT)}/{len(VERDICT)} critérios")
