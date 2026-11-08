"""Leva 112 (medida, nada ligado): a regra chegaria pelo --type do turno no `turn new`?

Gabarito = os erros reais das duas mesas (retcons + "Correções da mesa" do DNA): o turno que errou, o tipo que o
Mestre declarou nele e as situações de `rules/index.json` que teriam evitado o erro (rótulo do Dev, à mão).
Acerto = o mapa prefixo-do-tipo → até K situações mostra uma delas. Mede-se o teto (mapa ajustado no próprio
gabarito, otimista), o deixa-um-fora (honesto) e o ruído (turnos reais do prefixo que receberiam o 📇).

    python3 dev/playtest/leva112/medir_tipo.py
"""
import collections
import glob
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
# prefixo livre que o Mestre usou → prefixo da convenção (gm/turn.md "Categorias")
NORM = {"travel": "explore", "exploration": "explore", "investigation": "explore", "skip": "time", "economy": "trade"}

# (mesa, turno que errou, tipo declarado, situações do índice que cobrem a regra, o erro)
GOLD = [
    ("dante", "T000009", "explore.travel", {7}, "oráculo fechou a guilda sem fundamento"),
    ("dante", "T000022", "time.skip", {6, 18}, "rotina abaixo da escala em menu"),
    ("dante", "T000029", "time.skip", {18, 58}, "skip sem diálogo nem decisão real"),
    ("dante", "T000034", "social.talk", {33}, "personalidade de Pernida e Gerard"),
    ("dante", "T000035", "quest.accept", {21, 30}, "informação pedida picada em menus"),
    ("dante", "T000039", "combat.start", {13, 29}, "carcaça e partes para vender"),
    ("dante", "T000046", "social.patron", {30}, "transação aceita repetida em menu"),
    ("dante", "T000069", "social.talk", {54, 57}, "corpo vago"),
    ("dante", "T000072", "social.talk", {20, 40}, "dado e faixa do corpo não mostrados"),
    ("dante", "T000077", "social.talk", {46, 56, 57}, "cautela repetitiva no bordel"),
    ("dante", "T000089", "trade.share", {33}, "súditos caricatos"),
    ("dante", "T000096", "social.talk", {12, 51}, "regra de Walter virou regra da nobreza"),
    ("dante", "T000098", "social.affection", {57, 58}, "incidente solto para cumprir tema"),
    ("dante", "T000101", "social.talk", {22, 37}, "promoção A banalizada"),
    ("dante", "T000108", "social.talk", {0, 62}, "busca de candidatos sem ação concreta"),
    ("dante", "T000110", "social.talk", {0, 51}, "Schrift inventada"),
    ("dante", "T000037", "explore.search", {4, 6}, "CD herdada do contrato"),
    ("dante", "T000120", "social.politics", {40}, "corpo no extremo do gosto"),
    ("dante", "T000130", "magic.cast", {25, 31, 87}, "coro audível aos NPCs"),
    ("dante", "T000149", "social.treino", {22, 23, 69}, "duelo não contou como feito da casa"),
    ("dante", "T000150", "quest.dungeon", {6, 27, 66}, "chefe sem rodadas"),
    ("dante", "T000169", "social.order", {19, 21}, "menu e ritmo"),
    ("dante", "T000186", "combat.round", {33}, "Gerard recuou contra a natureza dele"),
    ("klein", "T000007", "social.talk", {34}, "relógio e conhecimento sem fonte"),
    ("klein", "T000023", "explore.travel", {11, 13, 16}, "valor do cartão de tutor"),
    ("klein", "T000033", "rest.sleep", {13}, "preço das casas de prazer"),
    ("klein", "T000038", "social.talk", {78}, "conhecimento da Terra replicado"),
    ("klein", "T000075", "meta.ledger", {35}, "vínculo subiu por pagamento"),
    ("klein", "T000089", "social.patron", {31}, "patrono visível/fala"),
    ("klein", "T000093", "social.court", {4, 6}, "Intimidação sem oposição"),
    ("klein", "T000116", "meta.ledger", {7, 8}, "oráculo repetiu o F0062 (rolado à parte, gravado como fato)"),
    ("klein", "T000143", "world.downtime", {7, 32}, "novidade inventada"),
    ("klein", "T000148", "social.intimidate", {52}, "hora da cena"),
    ("klein", "T000177", "travel.local", {41, 54}, "raças fora da região"),
    ("klein", "T000223", "explore.travel", {7}, "oráculo do que o estado já dizia"),
    ("klein", "T000224", "meta.retcon", {34, 50}, "texto do retcon virou coisa vista"),
]
# sem situação no índice (fica fora da conta, contado à parte): decidiu pelo PC (AGENTS §13.6)
UNINDEXED = [("klein", "T000134", "social.patron", "decidiu pelo PC: 'sem pedir pena'")]


def prefix(t: str) -> str:
    p = t.split(".")[0]
    return NORM.get(p, p)


def best_map(cases, k):
    """Por prefixo, as k situações que mais acertam (força bruta)."""
    by = collections.defaultdict(list)
    for c in cases:
        by[prefix(c[2])].append(c[3])
    out = {}
    for p, golds in by.items():
        pool = sorted(set().union(*golds))
        out[p] = max(itertools.combinations(pool, min(k, len(pool))), key=lambda s: (sum(bool(g & set(s)) for g in golds), [-x for x in s]))
    return out


def score(cases, m):
    return sum(bool(c[3] & set(m.get(prefix(c[2]), ()))) for c in cases)


def loo(cases, k):
    return sum(bool(c[3] & set(best_map(cases[:i] + cases[i + 1:], k).get(prefix(c[2]), ()))) for i, c in enumerate(cases))


def real_turns():
    n = collections.Counter()
    for mesa, c in (("dante", "dante_silbern"), ("klein", "klein_caelwyn")):
        for f in glob.glob(str(ROOT / f"campaigns/{c}/turns/T*.json")):
            n[(mesa, prefix(json.load(open(f, encoding="utf-8"))["intent"].get("type", "?")))] += 1
    return n


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    turns = real_turns()
    for nome, cases in (("as duas mesas", GOLD), ("só a dante", [c for c in GOLD if c[0] == "dante"])):
        print(f"== {nome}: {len(cases)} erros com regra no índice (+{sum(1 for u in UNINDEXED if nome != 'só a dante' or u[0] == 'dante')} sem)")
        for k in (1, 2, 3):
            m = best_map(GOLD, k)
            print(f"  K={k}: teto {score(cases, m)}/{len(cases)} · deixa-um-fora {loo(cases, k) if nome == 'as duas mesas' else '—'}")
    m = best_map(GOLD, 3)
    print("\n== ruído com K=3 (turnos reais do prefixo que receberiam o 📇; erros pegos)")
    for p, s in sorted(m.items(), key=lambda kv: -sum(v for (_, q), v in turns.items() if q == kv[0])):
        tot = {mesa: turns[(mesa, p)] for mesa in ("dante", "klein")}
        hit = sum(1 for c in GOLD if prefix(c[2]) == p and c[3] & set(s))
        print(f"  {p:8} {s} → dante {tot['dante']} turnos, klein {tot['klein']}; pega {hit}")
    print("\n== erros por prefixo (situações diferentes que o prefixo precisaria)")
    by = collections.defaultdict(list)
    for c in GOLD:
        by[prefix(c[2])].append(c)
    for p, cs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        print(f"  {p:8} {len(cs)} erros, {len(set().union(*(c[3] for c in cs)))} situações distintas")
