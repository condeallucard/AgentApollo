"""O que a margem +10 faz no golpe: opções medidas com os números do elenco real (simulação, não lê a campanha).

Rodar: python dev/playtest/margem_bench.py   (2026-10-10; o autor escolheu a D: rules/combat.json#critical.by_band)
Contexto: com o crítico na margem 10+, o Santo critava 35–58% (o bônus cresce com o rank, a CA não); com o crítico só
no 20 natural, a margem deixava de mexer no dano. A: só o 20 · B: margem 10 dobra (antigo) · C: com sobra +1 dado ·
D: com sobra +½ dos dados, escala dobra.
"""
import math
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
rng = random.Random(3)

# (nome, bônus de acerto, CA, dados de dano (n d8), fixo, PV, vantagem)
SCEN = [
    ("Klein → Lorenz (+9 vs CA 13, Estilo: vantagem, 8d8+3, PV 160)", 9, 13, 8, 3, 160, True),
    ("Klein → Lorenz sem Estilo", 9, 13, 8, 3, 160, False),
    ("Santo × Santo iguais (Lorenz +11 vs CA 15, 8d8+7, PV 160)", 11, 15, 8, 7, 160, False),
    ("intermediário → lobo D (Lilia +4 vs CA 13, 2d8+4, PV 30)", 4, 13, 2, 4, 30, False),
]


def mult_dice(opt, margin, nat):
    """Quantos dados (fator sobre n) o golpe rola, por opção."""
    if opt == "A só 20":
        return 2 if nat == 20 else 1
    if opt == "B margem 10 = dobro (antigo)":
        return 2 if nat == 20 or margin >= 10 else 1
    if opt == "C com sobra +1 dado; escala dobro":
        return 2 if nat == 20 or margin >= 20 else (1, 1) if margin >= 10 else 1
    if opt == "D com sobra +½ dados; escala dobro":
        return 2 if nat == 20 or margin >= 20 else 1.5 if margin >= 10 else 1
    raise KeyError(opt)


OPTS = ["A só 20", "B margem 10 = dobro (antigo)", "C com sobra +1 dado; escala dobro", "D com sobra +½ dados; escala dobro"]


def attack(bonus, ac, n, flat, adv, opt):
    d = [rng.randint(1, 20) for _ in range(2 if adv else 1)]
    nat = max(d)
    total = nat + bonus
    margin = total - ac
    if nat == 1 or (margin < 0 and nat != 20):
        return 0, margin, nat
    m = mult_dice(opt, margin, nat)
    dice = n + 1 if m == (1, 1) else math.ceil(n * m)
    return sum(rng.randint(1, 8) for _ in range(dice)) + flat, margin, nat


for name, bonus, ac, n, flat, hp, adv in SCEN:
    print(f"\n{name}")
    for opt in OPTS:
        dmg, drops, big = [], [], 0
        for _ in range(4000):
            left, k = hp, 0
            while left > 0 and k < 60:
                x, margin, nat = attack(bonus, ac, n, flat, adv, opt)
                k += 1
                left -= x
                dmg.append(x)
                big += x and (nat == 20 or margin >= 10 if "B" in opt else nat == 20 or margin >= 20 if opt != "A só 20" else nat == 20)
            drops.append(k)
        drops.sort()
        hits = [x for x in dmg if x]
        print(f"   {opt:38} dano/ataque {statistics.mean(dmg):5.1f} · golpes até cair: mediana {drops[len(drops)//2]:2d}, "
              f"p10 {drops[len(drops)//10]:2d}, p90 {drops[9*len(drops)//10]:2d} · cai em ≤2: {sum(x <= 2 for x in drops)/len(drops):4.0%} "
              f"· dobro {big/len(dmg):4.0%}")
