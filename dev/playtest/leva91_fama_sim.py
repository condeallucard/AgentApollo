"""Leva 91 (recado nº 26, 7b e 8-ii): quantas visitas por ano a fama traz, nas duas versões que o autor escolhe.

Uso: python3 dev/playtest/leva91_fama_sim.py

Curva baixa: toda semana, em região com renome >= 20, oráculo com renome x k (teto).
Janela: a mesma tirada semanal, mas só enquanto houver rumor entregue na região nos últimos 30 dias (discovery_days);
cada rumor novo reabre a janela. Taxa de rumor medida no histórico (rumors.json): dante 5 rumores em Ars nos dias
7-16 (17 dias de jogo), klein 15 nos dias 0-15 (18 dias). Cenários do ano: o PC sempre na cidade (o ritmo do
histórico) e metade do ano longe dela (viagem, semanas de treino, outra região: nenhum rumor novo ali).
"""
import random

WEEKS, RUNS = 52, 4000
MESAS = {"dante": (21, 5 / 17), "klein": (60, 15 / 18)}  # renome em Ars, rumores por dia em Ars


def year(renome: int, rate: float, k: float, cap: int, window: bool, away: float, rng: random.Random) -> int:
    p = min(cap, renome * k) / 100 if renome >= 20 else 0
    last, visits = -10**9, 0
    away_from = int(WEEKS * (1 - away)) * 7  # a parte do ano longe da cidade fica no fim (pior caso para a janela)
    for day in range(WEEKS * 7):
        if day < away_from and rng.random() < rate:
            last = day
        if day % 7 == 6 and (not window or day - last <= 30) and rng.random() < p:
            visits += 1
    return visits


def main() -> None:
    rng = random.Random(91)
    versions = {"curva do recado (x2, teto 90)": (2, 90, False), "curva baixa (x1.5, teto 75)": (1.5, 75, False),
                "janela de 30 dias (x2, teto 90)": (2, 90, True), "janela + curva baixa": (1.5, 75, True)}
    for away in (0.0, 0.5):
        print(f"\n== PC longe de Ars {int(away * 100)}% do ano ==")
        for name, (k, cap, win) in versions.items():
            row = []
            for mesa, (ren, rate) in MESAS.items():
                runs = sorted(year(ren, rate, k, cap, win, away, rng) for _ in range(RUNS))
                row.append(f"{mesa} {sum(runs) / RUNS:5.1f}/ano (voluntário {sum(runs) / RUNS / 6:4.1f})")
            print(f"  {name:34s} " + " · ".join(row))
    # 8-ii: o chamado (AD&D 2e DMG, "Finding the Right People": comum ~10%, incomum ~5%, especialista <=1% da população
    # da área; incentivo +1 a +10%). Em Ars ('casa de milhão') o literal dá 100 mil: o alcance do chamado é que limita.
    print("\n== chamado (8-ii): respostas = fração x alcance ==")
    for reach, pop in (("dezenas (uma rua, um salão)", 50), ("centenas (a guilda, uma praça)", 1000),
                       ("cidade (pregoeiro, decreto)", 20000)):
        print(f"  {reach:32s} geral {pop * 10 // 100:6d} · incomum {pop * 5 // 100:5d} · especialista {max(pop // 100, 0):4d}")


if __name__ == "__main__":
    main()
