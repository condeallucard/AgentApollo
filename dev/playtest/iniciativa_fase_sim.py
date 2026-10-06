"""Simulação da fila de iniciativa de NPC (rules/social.json#npc_initiative · spread_note). 2026-10-05.

Rodar: python dev/playtest/iniciativa_fase_sim.py   (sem campanha; só aritmética)
Pior caso de partida (o elenco inteiro vence no mesmo dia); o GM resolve todos os vencidos a cada tick.
Colunas por elenco N: pico e p90 de NPCs vencidos por tick de 1 dia (salto longo junta todos e é inevitável).
ritmo = período médio ÷ P (1.00 = o mundo vivo no ritmo do SM §38); jus = mais ativo ÷ menos ativo; min = menor espera.
Desvios fixos 0..2 / 0..4 somados ao intervalo cortam o ritmo (ritmo 1.33 / 1.66 com P=3): ver a 1ª rodada no commit.
"""
import hashlib, math, random, statistics, sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")


def h(*p):
    return int(hashlib.md5(":".join(map(str, p)).encode()).hexdigest(), 16)


def schemes(P):
    lo, hi = P - P // 2, P + P // 2
    def fase(n, d, due):
        return next(x for x in range(d + lo, d + lo + P) if x % P == h(n) % P) - d
    def carga(n, d, due):
        load = Counter(due.values())
        # o dia menos carregado da janela [d+lo, d+hi]; empate: mais perto de P, depois hash
        return min(range(lo, hi + 1), key=lambda k: (load[d + k], abs(k - P), h(n, k)))
    return {"nenhum": lambda n, d, due: P,
            "id+dia 0..2": lambda n, d, due: P + h(n, d) % 3,
            "id+dia 0..4": lambda n, d, due: P + h(n, d) % 5,
            "centrado ±P//2": lambda n, d, due: lo + h(n, d) % (hi - lo + 1),
            "fase": fase, "menos carregado": carga}


def run(N, P, gap, seed=7, steps=365):
    rng = random.Random(seed)
    days, gaps = [0], [1]
    while days[-1] < steps:
        g = gap(rng); days.append(days[-1] + g); gaps.append(g)
    res = {}
    for name, nxt in schemes(P).items():
        npcs = [f"npc_{i:03d}" for i in range(N)]
        due = {n: 0 for n in npcs}; acts = Counter(); last = {}; waits = []
        loads, common = [], []
        for d, g in zip(days, gaps):
            now = [n for n in npcs if due[n] <= d]
            for n in now:
                acts[n] += 1
                if n in last: waits.append(d - last[n])
                last[n] = d
                due[n] = d + max(1, nxt(n, d, due))
            if d >= 4 * P:
                loads.append(len(now))
                if g == 1: common.append(len(now))
        common.sort()
        res[name] = dict(pico=max(common), p90=common[int(.9 * (len(common) - 1))],
                         ritmo=statistics.mean(waits) / P, jus=max(acts.values()) / min(acts.values()),
                         minw=min(waits))
    return res


daily = lambda r: 1
mixed = lambda r: 1 if r.random() < .8 else r.randint(2, 10)
Ns = (5, 13, 30, 60, 150)
for label, gap in (("dia a dia", daily), ("misto", mixed)):
    for P in (2, 3, 5, 7):
        print(f"\n=== {label} · P={P} · ideal ceil(N/P): " + " ".join(str(math.ceil(N / P)) for N in Ns))
        R = {N: run(N, P, gap) for N in Ns}
        for name in R[5]:
            print(f"{name:16}" + "".join(f" | {R[N][name]['pico']:>3} {R[N][name]['p90']:>3}" for N in Ns)
                  + f" | ritmo {statistics.mean(R[N][name]['ritmo'] for N in Ns):.2f} jus {max(R[N][name]['jus'] for N in Ns):.2f} min {min(R[N][name]['minw'] for N in Ns)}")
