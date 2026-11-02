"""Bancada do controle (recado nº 10, combat.json#conditions.controlado): chance de o controlado sair, por teste e numa
luta de 3 rodadas (6 testes: 3 fins de turno + 3 danos), para três leituras do bônus de quem resiste. Conta exata, sem
sorteio. A CD de quem controla = 10 + mod do atributo do poder + bônus do rank da arte (passive:<id>:ATR:<arte>).

Rodar: python dev/playtest/controle_bench.py
"""
from __future__ import annotations

import json
from pathlib import Path

RULES = Path(__file__).resolve().parents[2] / "universes/mushoku_tensei/rules"
RANK = json.loads((RULES / "ranks.json").read_text(encoding="utf-8"))["attack_bonus"]
MON = json.loads((RULES / "combat.json").read_text(encoding="utf-8"))["monster_by_rank"]


def mod(v: int) -> int:
    return (v - 10) // 2


def p_pass(bonus: int, dc: int, mode: str) -> float:
    p = min(1.0, max(0.0, (21 - (dc - bonus)) / 20))  # o check não tem sucesso automático no 20 natural
    return {"normal": p, "dis": p * p, "adv": 1 - (1 - p) ** 2}[mode]


CASES = [  # (nome, CD de quem controla, atributo do alvo, rank de guilda do monstro, modo pela escala)
    ("aranha A vs Pernida (CON 30, Rei)", 10 + mod(30) + RANK["rei"], 20, "A", "dis"),
    ("aranha A vs controlador Santo (CON 22)", 10 + mod(22) + RANK["santo"], 20, "A", "normal"),
    ("lobo D vs controlador intermediário (CON 15)", 10 + mod(15) + RANK["intermediario"], 14, "D", "normal"),
    ("fera S vs Pernida (CON 30, Rei)", 10 + mod(30) + RANK["rei"], 24, "S", "adv"),
]


def main() -> None:
    print(f"{'caso':48} {'CD':>3} | {'atributo':>14} | {'tabela (escolhida)':>18} | {'atributo+tabela':>16}")
    for name, dc, attr, gr, m in CASES:
        cols = []
        for bonus in (mod(attr), MON[gr]["attack"], mod(attr) + MON[gr]["attack"]):
            p = p_pass(bonus, dc, m)
            cols.append(f"{bonus:+d} {p:4.0%}/{1 - (1 - p) ** 6:4.0%}")
        print(f"{name:48} {dc:>3} | {cols[0]:>14} | {cols[1]:>18} | {cols[2]:>16}")
    print("cada coluna: bônus, chance por teste / chance de sair em 6 testes (3 rodadas)")


if __name__ == "__main__":
    main()
