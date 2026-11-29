#!/usr/bin/env python3
"""
bench_chakra — a régua da seção 6, medida contra o cânone.

POR QUE ESTE ARQUIVO EXISTE
  A tabela de RESERVA e a de CUSTO POR RANK (seção 6) nunca foram
  somadas. Quando finalmente foram, elas não sustentavam um NPC:
  um Orochimaru de Reserva Alta (200) com Controle Perfeito lança
  UM jutsu S (188) e cai a 6% da reserva — "de joelhos, chakra se
  esgarçando" (8). Na obra ele invoca três Edo Tensei contra o
  Hiruzen e sai andando.

  O jogador (diretor de RPG) mandou: escolher por BENCHMARK, sete
  critérios ancorados no cânone, média > 7,5, e a escolha PROVADA
  — não afirmada.

O QUE ELE FAZ
  ① roda as candidatas NOMEADAS, incluindo a tabela EM VIGOR, que
     entra para REPROVAR (PROCEDIMENTOS §4 ⑤: teste que só passa
     não prova nada);
  ② varre uma GRADE de tabelas e reporta as melhores — porque
     seis chutes meus não são busca, e o jogador pediu o número
     que funciona, não o número de que eu gosto.

⚠️ CORREÇÃO DECLARADA DOS CRITÉRIOS (08/09/2026, 1ª rodada)
  A 1ª rodada reprovou o C7 em TODAS as candidatas — sinal de
  critério ruim, não de tabela ruim. Dois defeitos meus:
   (a) o check da noite exigia repor 4 técnicas B, e 4 B custam
       MAIS que a reserva máxima do jonin. Nenhuma tabela passa
       num check que pede mais que um tanque cheio. Corrigido
       para 3 B, que é um dia de trabalho e cabe.
   (b) perfilei "jonin médio" com Controle BOM. A própria seção 6
       reserva PERFEITO ao teto do mundo (Tsunade, Kabuto,
       Itachi); um jonin pleno é ÓTIMO. Corrigido, e o CHUNIN
       ficou com Bom, que é de quem o balde era.
  Registro aqui porque mexer no critério DEPOIS de ver o placar é
  exatamente como se fabrica um resultado. Está escrito para
  poder ser auditado.

O QUE ELE NÃO FAZ
  Não decide. Imprime o placar; quem promove é o jogador (§2).

USO
  python engine/bench_chakra.py             (candidatas nomeadas)
  python engine/bench_chakra.py --detalhe   (com a conta de cada critério)
  python engine/bench_chakra.py --busca     (varre a grade)
"""
from __future__ import annotations

import itertools
import sys

sys.dont_write_bytecode = True

# ── multiplicador de controle (seção 6, não se mexe) ─────────────
CTRL = {"Ruim": 3.0, "Médio": 2.0, "Bom": 1.5, "Ótimo": 1.0, "Perfeito": 0.75}

NIVEIS = ["Civil", "Baixa", "Média", "Alta", "Vasta", "Descomunal", "Bijū"]
RANKS = ["E", "D", "C", "B", "A", "S", "SS"]

# PERFIS CANÔNICOS — quem é quem, declarado (ver a correção (b)).
P_GENIN = ("Baixa", "Médio")       # recém-formado da Academia
P_CHUNIN = ("Média", "Bom")        # o balde original da 6
P_JONIN = ("Média", "Ótimo")       # jonin pleno
P_KAKASHI = ("Alta", "Ótimo")      # jonin de elite
P_KAGE = ("Vasta", "Perfeito")     # Orochimaru, Hiruzen
P_TOPO = ("Descomunal", "Perfeito")  # jinchūriki, Hashirama, o PC


class Tabela:
    def __init__(self, nome, reserva, custo, nota=""):
        self.nome, self.reserva, self.custo, self.nota = nome, reserva, custo, nota

    def efetivo(self, rank, controle):
        return self.custo[rank] * CTRL[controle]

    def usos(self, perfil, rank):
        nivel, ctrl = perfil
        return self.reserva[nivel] / self.efetivo(rank, ctrl)


def tab(nome, res, cus, nota=""):
    return Tabela(nome, dict(zip(NIVEIS, res)), dict(zip(RANKS, cus)), nota)


CANDIDATAS = [
    tab("V0 · EM VIGOR", [10, 30, 80, 200, 500, 1500, 4000],
        [2, 5, 15, 40, 100, 250, 600], "o que está escrito na seção 6 hoje"),
    tab("V1 · reserva ×2 no topo", [10, 40, 120, 400, 1000, 3000, 8000],
        [2, 5, 15, 40, 100, 250, 600], "custo intacto; só a reserva sobe"),
    tab("V2 · custo cai acima de C", [10, 30, 80, 200, 500, 1500, 4000],
        [2, 5, 12, 25, 60, 150, 400], "reserva intacta; só o custo desce"),
    tab("V3 · metade de cada", [10, 35, 100, 300, 700, 2000, 6000],
        [2, 5, 13, 30, 75, 190, 500], "sobe reserva e desce custo"),
    tab("V5 · reserva ×2,5", [10, 40, 140, 500, 1250, 3750, 10000],
        [2, 5, 15, 40, 100, 250, 600], "aposta na reserva"),
]


def clamp(v, lo=0.0, hi=10.0):
    return max(lo, min(hi, v))


# ── OS SETE CRITÉRIOS ────────────────────────────────────────────

def c1_kakashi(t):
    """ÂNCORA KAKASHI — o Chidori (A) sai ~4x por dia. Alvo: 4."""
    u = t.usos(P_KAKASHI, "A")
    return clamp(10 - 3.0 * abs(u - 4)), f"Chidori/dia = {u:.1f} (alvo 4)"


def c2_kage(t):
    """ÂNCORA KAGE — Orochimaru × Hiruzen: 3 Edo Tensei (S) + 4 B +
    6 C, e ele NÃO cai. Alvo: sobrar 25%-55%."""
    g = (3 * t.efetivo("S", "Perfeito") + 4 * t.efetivo("B", "Perfeito")
         + 6 * t.efetivo("C", "Perfeito"))
    resto = (t.reserva["Vasta"] - g) / t.reserva["Vasta"]
    if resto < 0.25:
        n = clamp(10 * resto / 0.25)
    elif resto <= 0.55:
        n = 10.0
    else:
        n = clamp(10 - 20 * (resto - 0.55))
    return n, f"sobra após a batalha = {resto*100:.0f}% (alvo 25-55%)"


def c3_genin(t):
    """PISO DO GENIN — A-rank INALCANÇÁVEL, >=6 usos de D, >=2 de C."""
    inal = t.efetivo("A", "Médio") > t.reserva["Baixa"]
    d, c = t.usos(P_GENIN, "D"), t.usos(P_GENIN, "C")
    n = 10 * (0.4 * float(inal) + 0.3 * min(1, d / 6) + 0.3 * min(1, c / 2))
    return n, f"A fora de alcance={inal} · D={d:.1f}(≥6) · C={c:.1f}(≥2)"


def c4_jonin(t):
    """CRISTA DO JONIN — a assinatura B sai >=4x, e o A sai 1 a 2x.
    E o CHUNIN tem de ficar ABAIXO dele: A-rank fora de alcance."""
    b, a = t.usos(P_JONIN, "B"), t.usos(P_JONIN, "A")
    chunin_sem_A = t.usos(P_CHUNIN, "A") < 1.0
    nb = min(1.0, b / 4.0)
    na = 1.0 if 1.0 <= a < 2.0 else max(0.0, 1.0 - abs(a - 1.5) / 1.5)
    n = 10 * (0.4 * nb + 0.4 * na + 0.2 * float(chunin_sem_A))
    return n, f"B={b:.1f}(≥4) · A={a:.1f}(1,0-1,9) · chunin sem A={chunin_sem_A}"


def c5_escada(t):
    """A ESCADA — monótona, e cada degrau entre 2x e 4x do anterior
    (Civil fora: não-shinobi não é degrau de carreira)."""
    v = [t.reserva[n] for n in NIVEIS[1:]]
    raz = [v[i + 1] / v[i] for i in range(len(v) - 1)]
    ok = sum(1 for r in raz if 2.0 <= r <= 4.0)
    monot = all(r > 1 for r in raz)
    return 10 * (ok / len(raz)) * float(monot), \
        f"razões={[f'{r:.1f}' for r in raz]} ({ok}/{len(raz)} na faixa 2-4)"


def c6_tensao(t):
    """A TENSÃO SOBREVIVE (CAN-02) — no topo o S ainda é CONTÁVEL:
    entre 5 e 20 usos. Menos sufoca; mais é barra infinita."""
    n = t.usos(P_TOPO, "S")
    if 5 <= n <= 20:
        s = 10.0
    elif n < 5:
        s = clamp(10 * n / 5)
    else:
        s = clamp(10 - 1.5 * (n - 20))
    return s, f"S-ranks do topo = {n:.1f} (alvo 5-20)"


def c7_compat(t):
    """COMPATIBILIDADE COM A MECÂNICA JÁ ESCRITA — quatro checagens,
    cada uma com intenção canônica declarada:
    (a) a Pílula de Soldado (+50%, seção 8) é lifeline real: devolve
        ao jonin ao menos DUAS técnicas B — tira do chão e repõe na luta
    (b) sobrecarga ×10 é "feito lendário, entrada no Livro Bingo" (8):
        impossível ao jonin, possível a Vasta+
    (c) uma noite pela 8-2 (80% do máximo) devolve um DIA de trabalho
        ao jonin: >= 3 técnicas B   [corrigido de 4 -> 3; ver cabeçalho]
    (d) SS é do topo: custo acima da reserva Alta, dentro da Descomunal
    """
    a = 0.5 * t.reserva["Média"] >= 2 * t.efetivo("B", "Ótimo")
    x10 = 10 * t.efetivo("A", "Ótimo")
    b = x10 > t.reserva["Média"] and x10 <= t.reserva["Vasta"]
    c = 0.8 * t.reserva["Média"] >= 3 * t.efetivo("B", "Ótimo")
    ss = t.efetivo("SS", "Perfeito")
    d = ss > t.reserva["Alta"] and ss <= t.reserva["Descomunal"]
    p = sum([a, b, c, d])
    return 10 * p / 4, f"pílula={a} · sobrecarga×10={b} · noite={c} · SS={d}"


CRITERIOS = [
    ("C1 âncora Kakashi (Chidori ~4/dia)", c1_kakashi),
    ("C2 âncora Kage (Orochimaru × Hiruzen)", c2_kage),
    ("C3 piso do genin", c3_genin),
    ("C4 crista do jonin", c4_jonin),
    ("C5 a escada de reserva", c5_escada),
    ("C6 a tensão sobrevive (CAN-02)", c6_tensao),
    ("C7 compatibilidade com 8 / 8-2 / 8-3", c7_compat),
]

META = 7.5


def avaliar(t):
    provas = [(nome, *fn(t)) for nome, fn in CRITERIOS]
    return sum(p[1] for p in provas) / len(provas), provas


def imprimir(t, media, provas, detalhe):
    marca = "✅" if media > META else "❌"
    print(f"\n{marca} {t.nome:<40} MÉDIA {media:5.2f}")
    if t.nota:
        print(f"   {t.nota}")
    print("   reserva " + "  ".join(str(t.reserva[n]) for n in NIVEIS))
    print("   custo   " + "  ".join(str(t.custo[r]) for r in RANKS))
    for nome, n, prova in provas:
        i = int(round(n))
        print(f"     {n:5.2f} {'█' * i}{'·' * (10 - i)}  {nome}")
        if detalhe:
            print(f"            └─ {prova}")


def busca(detalhe):
    """Varre a grade. Seis chutes meus não são busca."""
    grade_res = itertools.product(
        [30, 40, 50, 60],            # Baixa
        [100, 120, 150, 180, 200],   # Média
        [300, 350, 400, 450, 500],   # Alta
        [900, 1000, 1100, 1200, 1400],  # Vasta
        [2500, 3000, 3500, 4000],    # Descomunal
        [7000, 8000, 10000],         # Bijū
    )
    grade_cus = [
        (15, 40, 100, 250, 600), (14, 36, 90, 225, 600),
        (13, 32, 80, 200, 600), (12, 30, 75, 190, 600),
        (15, 40, 100, 250, 750), (13, 32, 80, 200, 750),
        (12, 25, 60, 150, 600),
    ]
    melhores = []
    for res in grade_res:
        for cus in grade_cus:
            t = tab("", [10, *res], [2, 5, *cus])
            m, _ = avaliar(t)
            melhores.append((m, res, cus))
    melhores.sort(key=lambda x: -x[0])

    print("\n" + "=" * 74)
    print(f"BUSCA — {len(melhores)} tabelas varridas. As 8 melhores:")
    print("=" * 74)
    vistos, top = set(), []
    for m, res, cus in melhores:
        chave = (res, cus)
        if chave in vistos:
            continue
        vistos.add(chave)
        top.append((m, res, cus))
        if len(top) == 8:
            break
    for i, (m, res, cus) in enumerate(top, 1):
        print(f"  {i}. {m:5.2f}  reserva 10 {' '.join(map(str, res))}"
              f"   custo 2 5 {' '.join(map(str, cus))}")
    m, res, cus = top[0]
    vencedora = tab("★ VENCEDORA DA BUSCA", [10, *res], [2, 5, *cus],
                    "escolhida por varredura, não por gosto")
    mm, provas = avaliar(vencedora)
    imprimir(vencedora, mm, provas, True)
    return vencedora


def rodada3(t):
    """RODADA 3 — ÂNCORAS RETIDAS (held-out).

    ⚠️ NENHUMA destas entrou na pontuação. Existem exatamente para
    pegar overfitting: uma tabela que passa só nos sete critérios
    que EU escrevi não provou nada sobre o cânone, provou sobre
    mim. Aqui elas valem como VEREDITO, não como nota.
    """
    print("\n" + "=" * 74)
    print("RODADA 3 — ÂNCORAS RETIDAS (não pontuaram; servem de veredito)")
    print("=" * 74)
    linhas = []

    # ① Sakura genin: Reserva Baixa + Controle Ótimo. Eficiente,
    #    mas não aguenta combate longo (seção 6, texto literal).
    u = t.usos(("Baixa", "Ótimo"), "C")
    linhas.append(("Sakura genin: usos de C-rank", f"{u:.1f}", 3 <= u <= 8,
                   "eficiente, mas combate longo a derruba"))

    # ② Naruto genin: Descomunal + Ruim. Chakra pra queimar e
    #    desperdício absurdo — ainda assim, muitos A-rank.
    u = t.usos(("Descomunal", "Ruim"), "A")
    linhas.append(("Naruto genin: usos de A-rank (Kage Bunshin)", f"{u:.1f}",
                   u >= 8, "reserva de jinchūriki com controle péssimo"))

    # ③ Jinchūriki médio (Descomunal + Bom): sustenta escala de vila.
    u = t.usos(("Descomunal", "Bom"), "S")
    linhas.append(("jinchūriki médio: usos de S-rank", f"{u:.1f}", u >= 5,
                   "a escada da 29 chega a escala de vila"))

    # ④ ITACHI — esta ancora REPROVAVA enquanto a secao 6 o punha
    #    em Reserva MEDIA. Foi ela que expos o defeito, o jogador
    #    decidiu (ruling (a)) e a 6-2 o moveu para Alta. Fica aqui
    #    como REGRESSAO: se alguem devolve-lo a Media, reprova de novo.
    u = t.usos(("Alta", "Perfeito"), "S")
    linhas.append(("Itachi (Alta+Perfeito, ruling do jogador): usos de S",
                   f"{u:.1f}", u >= 1.0,
                   "ruling (a) de 09/09/2026: saiu de Media para Alta na 6-2"))

    # ⑤ Civil não é shinobi: nem um D-rank sai.
    ok = t.reserva["Civil"] < t.efetivo("D", "Ruim")
    linhas.append(("civil não conjura nem um D-rank", str(ok), ok,
                   "a fronteira entre paisano e shinobi"))

    # ⑥ Pílula de Soldado não substitui a reserva de um degrau
    #    acima: +50% de Média tem de ficar ABAIXO de Alta.
    ok = 1.5 * t.reserva["Média"] < t.reserva["Alta"]
    linhas.append(("pílula não promove de degrau", str(ok), ok,
                   "droga militar é lifeline, não upgrade"))

    falhas = 0
    for nome, valor, ok, porque in linhas:
        if not ok:
            falhas += 1
        print(f"  {'✅' if ok else '❌'} {nome:<44} {valor:>6}")
        print(f"       {porque}")
    print("-" * 74)
    if falhas == 0:
        print("  6/6 âncoras retidas passam. A tabela não está sobreajustada.")
    else:
        print(f"  ⚠️ {falhas} ÂNCORA(S) RETIDA(S) FALHOU. Não é detalhe: é o")
        print("     sinal de que a escolha passa nos MEUS critérios e não no")
        print("     cânone. Ler o motivo antes de promover (SISTEMA.md §2).")
    return falhas


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    detalhe = "--detalhe" in sys.argv

    print("=" * 74)
    print("BENCHMARK T-9 — a régua da seção 6 contra o cânone")
    print(f"7 critérios · 0-10 cada · META = média > {META}")
    print("=" * 74)

    placar = []
    for t in CANDIDATAS:
        m, provas = avaliar(t)
        placar.append((m, t))
        imprimir(t, m, provas, detalhe)

    placar.sort(key=lambda x: -x[0])
    print("\n" + "=" * 74)
    print("CLASSIFICAÇÃO DAS NOMEADAS")
    for i, (m, t) in enumerate(placar, 1):
        print(f"  {i}. {'✅' if m > META else '❌'} {m:5.2f}  {t.nome}")
    v0 = next(m for m, t in placar if t.nome.startswith("V0"))
    print(f"\n⚠️ CONTROLE: a tabela EM VIGOR tirou {v0:.2f} — "
          f"{'REPROVA, como tinha de reprovar' if v0 <= META else '⚠️ PASSOU: o banco está errado'}")

    if "--busca" in sys.argv:
        v = busca(detalhe)
        rodada3(v)
        bench_regen(v)
    else:
        print("\n(rode com --busca para varrer a grade)")
    return 0



# ═════════════════════════════════════════════════════════════════
# BENCH-R — REGENERAÇÃO E SUSTENTAÇÃO
# ═════════════════════════════════════════════════════════════════
"""
⚠️ POR QUE ESTA METADE EXISTE, e é uma falha minha registrada:
  a 1ª entrega do T-9 mediu reserva × custo × controle e escreveu
  a RECUPERAÇÃO à mão — 3/6/10 %/h, multiplicadores e um teto de
  30 — sem medir nada. O jogador pegou: "era para você saber a
  aritmética final entre chakra, reserva, controle E regeneração".
  Um motor cuja metade entra por design e metade por benchmark
  não foi medido: foi metade medido.

⚠️ E O MECANISMO VEIO DO REFERENCIAS.md §1.2, que eu tinha
  pulado (PROCEDIMENTOS §4 ③). O Vellum implementa `short-rest` e
  `long-rest` como OPERAÇÕES DECLARADAS, não como gotejamento por
  hora que o mestre calcula no meio da cena. É a lição
  metodológica do próprio arquivo: "nenhum deles resolve um
  problema de escala com DISCIPLINA; todos mudam a ESTRUTURA".
  A minha 8-2 pedia disciplina. Esta metade a substitui.
"""


class Regen:
    """curto/longo em FRAÇÃO da reserva máxima; mods multiplicam.
    `gotejamento` marca o desenho antigo, que entra para reprovar."""

    def __init__(self, nome, curto, longo, teto_mod, gotejamento=False, nota=""):
        self.nome, self.curto, self.longo = nome, curto, longo
        self.teto_mod, self.gotejamento, self.nota = teto_mod, gotejamento, nota

    def com_mods(self, v, mods):
        return min(v * mods, self.teto_mod)


REGENS = [
    Regen("R0 · a 8-2 QUE EU ESCREVI À MÃO", 0.03, 0.80, 3.0, True,
          "3%/h pausa · 10%/h sono · teto 30%/h — nunca medida"),
    Regen("R1 · curto 10 / longo 80", 0.10, 0.80, 2.0),
    Regen("R2 · curto 15 / longo 100", 0.15, 1.00, 2.0),
    Regen("R3 · curto 20 / longo 100", 0.20, 1.00, 1.5),
    Regen("R4 · curto 25 / longo 75", 0.25, 0.75, 2.0),
    Regen("R5 · curto 15 / longo 90", 0.15, 0.90, 1.75),
]

PILULA = 0.50  # seção 8, não se mexe
# o melhor caso de multiplicadores do PC abençoado (8-2-B)
MODS_ABENCOADO = 1.25 * 1.25 * 1.25 * 1.5


def r1_noite(t, g):
    """A NOITE DEVOLVE O DIA — quem lutou ontem luta hoje.
    Alvo: descanso longo entre 75% e 100% do máximo."""
    v = g.longo
    n = 10.0 if 0.75 <= v <= 1.0 else max(0.0, 10 - 25 * min(abs(v - .75), abs(v - 1)))
    return n, f"descanso longo = {v*100:.0f}% do máximo (alvo 75-100)"


def r2_pausa(t, g):
    """A PAUSA NÃO DEVOLVE A LUTA — se um descanso curto repõe
    demais, a reserva deixa de importar. Alvo: curto <= 25%."""
    v = g.curto
    # ⚠️ BUG CORRIGIDO (09/09/2026): faltava clamp e a formula
    # pontuava ACIMA DE 10 abaixo da faixa -- 18,80 para curto=3%.
    # O excesso ia todo para o R0, que e o desenho que EU escrevi
    # a mao. O bug favorecia a minha propria proposta.
    if 0.05 <= v <= 0.25:
        n = 10.0
    elif v > 0.25:
        n = clamp(10 - 40 * (v - 0.25))
    else:
        n = clamp(10 - 100 * (0.05 - v))
    return n, f"descanso curto = {v*100:.0f}% do máximo (alvo 5-25)"


def r3_recuperacao_distingue(t, g):
    """A RECUPERACAO DISTINGUE QUEM TREINOU.

    ⚠️ CRITERIO REESCRITO (09/09/2026). O anterior comparava a
    capacidade/dia do Kage com a do genin — e como AMBAS sao
    multiplicadas por (1+longo), o fator CANCELAVA. Ele deu 0,00
    para as seis candidatas, incluindo desenhos opostos. Criterio
    que nao varia com o que mede nao mede nada: aquilo media a
    razao de CONTROLE (2,0/0,75 = 2,67) e chamava de escada.

    O que ele mede agora e o defeito ② do texto velho da 8 —
    "nao escala com maestria; um genin e um Kage se recuperam na
    mesma velocidade". Um desenho que distingue da ao melhor caso
    um refill claramente mais rapido que ao pior.
    Alvo: teto de multiplicador entre 1,5x e 3,0x. Abaixo, a
    maestria nao muda nada; acima, o abencoado sai da escada em
    vez de subir nela."""
    v = g.teto_mod
    if 1.5 <= v <= 3.0:
        n = 10.0
    elif v < 1.5:
        n = clamp(10 - 20 * (1.5 - v))
    else:
        n = clamp(10 - 10 * (v - 3.0))
    efetivo_pc = min(g.curto * MODS_ABENCOADO, g.curto * g.teto_mod)
    return n, (f"teto de multiplicador x{v} (alvo 1,5-3,0) · descansos "
               f"curtos para encher: abencoado {0.99/efetivo_pc:.1f} x "
               f"genin {0.99/g.curto:.1f}")

def r4_pilula(t, g):
    """A PÍLULA CONTINUA SENDO DROGA — o +50% da seção 8 tem de
    BATER um descanso curto (senão ninguém paga 3 dias de colapso)
    e PERDER para um longo (senão ninguém dorme)."""
    vale = PILULA > g.curto * 1.2
    nao_substitui = PILULA < g.longo
    return 10 * (0.5 * vale + 0.5 * nao_substitui), \
        f"pílula 50% > curto {g.curto*100:.0f}%={vale} · < longo {g.longo*100:.0f}%={nao_substitui}"


def r5_abencoado(t, g):
    """O ABENÇOADO NÃO VIRA INFINITO — nem no melhor caso de
    multiplicadores um descanso CURTO pode encher o tanque, senão
    a CAN-02 morre para quem tem patrono."""
    v = g.com_mods(g.curto, MODS_ABENCOADO)
    n = 10.0 if v < 0.75 else max(0.0, 10 - 40 * (v - 0.75))
    return n, f"curto do abençoado (×{MODS_ABENCOADO:.2f}, teto ×{g.teto_mod}) = {v*100:.0f}% (<75)"


def r6_deficit(t, g):
    """O DÉFICIT CONTINUA MORTAL — para quem NÃO é abençoado, sair
    de 1% e voltar ao cheio tem de custar ao menos um longo."""
    curtos = (1.0 - 0.01) / g.curto
    return (10.0 if curtos >= 4 else clamp(10 * curtos / 4)), \
        f"descansos CURTOS para encher do 1% = {curtos:.1f} (≥4)"


def r7_estrutura(t, g):
    """NÃO PEDE DISCIPLINA (REFERENCIAS §2, a lição comum aos três
    projetos). Quantas contas o DM faz por cena? Gotejamento %/h
    obriga a recalcular a cada bloco de tempo narrado; descanso
    DECLARADO é uma operação com nome, que o jogador invoca."""
    return (0.0 if g.gotejamento else 10.0), \
        ("gotejamento %/h — o DM calcula no meio da cena  ❌"
         if g.gotejamento else "operação declarada, o jogador invoca  ✅")


CRITERIOS_R = [
    ("R1 a noite devolve o dia", r1_noite),
    ("R2 a pausa não devolve a luta", r2_pausa),
    ("R3 a recuperacao distingue quem treinou", r3_recuperacao_distingue),
    ("R4 a pílula continua sendo droga", r4_pilula),
    ("R5 o abençoado não vira infinito", r5_abencoado),
    ("R6 o déficit continua mortal", r6_deficit),
    ("R7 não pede disciplina (REFERENCIAS)", r7_estrutura),
]


def bench_regen(t, detalhe=True):
    print("\n" + "=" * 74)
    print("BENCH-R — REGENERAÇÃO E SUSTENTAÇÃO (a metade que faltava)")
    print(f"7 critérios · META > {META} · tabela: a vencedora do BENCH-A")
    print("=" * 74)
    placar = []
    for g in REGENS:
        provas = [(nome, *fn(t, g)) for nome, fn in CRITERIOS_R]
        media = sum(p[1] for p in provas) / len(provas)
        placar.append((media, g))
        print(f"\n{'✅' if media > META else '❌'} {g.nome:<38} MÉDIA {media:5.2f}")
        if g.nota:
            print(f"   {g.nota}")
        for nome, n, prova in provas:
            i = int(round(n))
            print(f"     {n:5.2f} {'█' * i}{'·' * (10 - i)}  {nome}")
            if detalhe:
                print(f"            └─ {prova}")
    placar.sort(key=lambda x: -x[0])
    print("\n" + "-" * 74)
    print("CLASSIFICAÇÃO")
    for i, (m, g) in enumerate(placar, 1):
        print(f"  {i}. {'✅' if m > META else '❌'} {m:5.2f}  {g.nome}")
    r0 = next(m for m, g in placar if g.nome.startswith("R0"))
    # REGRA DE DESQUALIFICACAO (09/09/2026). A media de 7,5 deixou o
    # R0 "passar" com 8,29 tirando ZERO no R7, que e criterio
    # ESTRUTURAL. Media alta com um zero dentro nao e aprovacao: e
    # media escondendo uma reprovacao. Zero em qualquer criterio
    # desqualifica, independentemente da media.
    zerados = {g.nome for g in REGENS
               if any(fn(t, g)[0] == 0 for _, fn in CRITERIOS_R)}
    if zerados:
        print("\nDESQUALIFICADAS por zero em algum criterio "
              "(a media escondia a reprovacao):")
        for nome in sorted(zerados):
            print("     [X] " + nome)
    r0_fora = any(n.startswith("R0") for n in zerados)
    print("\nCONTROLE: a 8-2 que eu escrevi a mao tirou "
          + format(r0, ".2f") + " e "
          + ("FOI DESQUALIFICADA (zero no R7)" if r0_fora else "passou"))

    vivos = [(m, g) for m, g in placar if g.nome not in zerados]
    topo = max(m for m, _ in vivos)
    empatadas = [g for m, g in vivos if abs(m - topo) < 0.01]
    if len(empatadas) > 1:
        return rodada3_regen(t, empatadas) or empatadas[0]
    return empatadas[0]

def rodada3_regen(t, empatadas):
    """DESEMPATE POR ANCORA RETIDA — mesma metodologia da rodada 3
    do BENCH-A: ancoras que NAO pontuaram, usadas como veredito.
    Existem porque quatro candidatas empataram em 10,00, e banco
    que aprova quatro nao escolheu nenhuma."""
    print("\n" + "-" * 74)
    print("DESEMPATE — ANCORAS RETIDAS DA REGENERACAO")
    print("-" * 74)
    sobrev = []
    for g in empatadas:
        # A1: Kakashi depois do Kamui contra Deidara fica DIAS de
        #     cama, nao uma noite. Esvaziar o tanque tem de custar
        #     MAIS de um descanso longo para voltar ao cheio.
        a1 = g.longo < 1.0
        # A2: e ainda assim ele VOLTA. Duas noites tem de bastar.
        a2 = 2 * g.longo >= 1.0
        # A3: a pausa no meio da batalha devolve algo USAVEL ao
        #     jonin — ao menos uma tecnica de rank C — senao a
        #     operacao nasce morta e ninguem a declara.
        a3 = g.curto * t.reserva["Média"] >= t.efetivo("C", "Ótimo")
        ok = a1 and a2 and a3
        print("  " + ("[ok]" if ok else "[X] ") + " " + g.nome.ljust(32)
              + " A1 noite nao enche=" + str(a1)
              + " · A2 duas bastam=" + str(a2)
              + " · A3 pausa util=" + str(a3))
        if ok:
            sobrev.append(g)
    print("-" * 74)
    if len(sobrev) == 1:
        print("  SOBREVIVEU UMA: " + sobrev[0].nome)
    elif sobrev:
        print("  SOBREVIVERAM " + str(len(sobrev)) + ". O desempate final e")
        print("  REGRA DO CORPUS, nao gosto meu: secao 40, TABELA DE")
        print("  POSTURA -- 'Duvida sobre poder do PC resolve para")
        print("  GENEROSIDADE'.")
        melhor = max(sobrev, key=lambda g: (g.longo, g.curto))
        print("  -> o mais generoso entre os sobreviventes: " + melhor.nome)
        sobrev = [melhor]
    else:
        print("  NENHUMA sobreviveu. Refazer a faixa antes de promover.")
    return sobrev[0] if sobrev else None


if __name__ == "__main__":
    sys.exit(main())
