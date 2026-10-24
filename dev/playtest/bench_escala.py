"""Bench (desenvolvimento): os conceitos do Naruto RPG servem ao Mushoku? ATUAL × PROPOSTO contra critérios do SM.

Uso (de qualquer pasta):  python3 dev/playtest/bench_escala.py
Só LÊ: regras de universes/, a ficha e as rolagens reais da klein_caelwyn. Não grava nada.

Cada critério cita a frase do SM que o ancora; a régua numérica de cada um é rpg_interpretation
(dita no próprio critério). Conceitos medidos:
  P1  folga mede a escala (Naruto 32-6)
  P2  2+ ranks acima: "o SE não se rola, o QUANTO sim" (Naruto 32 v3.3) × adaptação ao SM
  P4  relógio de treino com travas (feats) — varredura de parâmetros, como o bench_chakra do Naruto
  P5  deslocamento por faixa de AGI
"""

from __future__ import annotations

import glob
import json
import random
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
REPO = Path(__file__).resolve().parents[2]
RULES = REPO / "universes" / "mushoku_tensei" / "rules"
CAMP = REPO / "campaigns" / "klein_caelwyn"
rules = {n: json.loads((RULES / f"{n}.json").read_text(encoding="utf-8")) for n in ("checks", "ranks", "attributes")}
ORDER = rules["ranks"]["order"]
G2R = rules["ranks"]["scale_resolution"]["guild_rank_to_rank"]
BANDS = ("raspando", "limpo", "com sobra", "escala")
VERDICT: list[tuple[str, bool]] = []


def band(margin: int) -> str:
    """A faixa da tabela (rules/checks.json#margin_bands; raspando 0–4 até 2026-10-24, 0–1 desde então)."""
    return [b["name"] for b in rules["checks"]["margin_bands"]["bands"] if margin >= b["min"]][-1]


def crit(name: str, ok: bool, detail: str) -> None:
    VERDICT.append((name, ok))
    print(f"   {'✅' if ok else '🔴'} {name}: {detail}")


def pct(n: int, d: int) -> str:
    return f"{100 * n / d:.0f}%" if d else "—"


# ── P1: a folga nas rolagens reais da campanha ──────────────────────────────
print("\nP1 · folga mede a escala — re-leitura das rolagens reais da klein_caelwyn")
real = [r for f in sorted(glob.glob(str(CAMP / "turns" / "T*.json")))
        for r in (json.loads(Path(f).read_text(encoding="utf-8")).get("rolls") or []) if r.get("margin") is not None]
ok_ = [r for r in real if r["margin"] >= 0]
dist = {b: sum(band(r["margin"]) == b for r in ok_) for b in BANDS}
crit_now = sum(r.get("degree") == "critical_success" for r in ok_)
print(f"   {len(real)} rolagens com CD; {len(ok_)} sucessos → " + " · ".join(f"{b} {dist[b]}" for b in BANDS))
print(f"   hoje o engine separa só 'sucesso' e 'sucesso crítico' (margem 10+): {crit_now} críticos")
crit("P1 muda a leitura de algum sucesso real", dist["raspando"] + dist["limpo"] > 0 and dist["com sobra"] + dist["escala"] > 0,
     f"{dist['raspando']} sucessos hoje iguais aos outros viram 'raspando' (custou algo); {dist['com sobra'] + dist['escala']} ganham sobra")

# ── P2: 2+ ranks acima (Klein, rank santo) ──────────────────────────────────
print("\nP2 · 2+ ranks acima — Klein (santo, CON 18 +4, rank +6 → d20+10) contra ameaças de rank de guilda")
MOD = 10
klein_rank = ORDER.index("santo")


def outcomes(dc: int, gap: int, mode: str) -> dict[str, float]:
    """Distribuição exata (d20 uniforme) das faixas para cada leitura de 2+ ranks."""
    out = dict.fromkeys(BANDS + ("falha",), 0.0)
    for d in range(1, 21):
        m = d + MOD - dc
        if mode == "naruto":       # rola, não perde; o 1 natural vira o mínimo
            b = "raspando" if d == 1 else band(max(m, 0))
        elif mode == "adaptado":   # sem rolar o SE (SM erro 29); piso pela distância, o dado só sobe
            floor = 2 if gap == 2 else 3
            b = BANDS[max(floor, BANDS.index(band(max(m, 0))))]
        out[b] += 1 / 20
    return out


for g in ("D", "E", "F"):
    dc, gap = rules["checks"]["threat_dc"][g]["standard"], klein_rank - ORDER.index(G2R[g])
    nar, ada = outcomes(dc, gap, "naruto"), outcomes(dc, gap, "adaptado")
    print(f"   ameaça {g} (CD {dc}, {gap} ranks abaixo):")
    print("      hoje      → sem rolagem; o narrador escolhe o tamanho (onde o nerf entra)")
    print("      naruto    → " + " · ".join(f"{b} {nar[b]:.0%}" for b in BANDS))
    print("      adaptado  → " + " · ".join(f"{b} {ada[b]:.0%}" for b in BANDS))
    crit(f"P2-naruto ameaça {g}: nunca 'raspando' a 2+ ranks (SM §34 erro 29: rolar contra o que não ameaça; §35: a narração CELEBRA)",
         nar["raspando"] == 0, f"{nar['raspando']:.0%} das cenas sairiam 'custou fôlego, posição ou tempo'")
    crit(f"P2-adaptado ameaça {g}: nunca 'raspando' e o tamanho sai do número, não do narrador",
         ada["raspando"] == 0 and ada["limpo"] == 0, f"piso '{BANDS[2 if gap == 2 else 3]}'")

print("\n   mesmo rank (controle — SM §34: 'combate pleno, o sistema inteiro em jogo'):")
for label, dc in (("ameaça A", rules["checks"]["threat_dc"]["A"]["standard"]), ("chefe A", rules["checks"]["threat_dc"]["A"]["boss"])):
    succ = sum(d + MOD >= dc for d in range(1, 21)) / 20
    sb = {b: sum(d + MOD >= dc and band(d + MOD - dc) == b for d in range(1, 21)) / 20 for b in BANDS}
    print(f"      {label} CD {dc}: sucesso {succ:.0%} → " + " · ".join(f"{b} {sb[b]:.0%}" for b in BANDS))
    crit(f"P2 controle {label}: o dado ainda decide entre iguais (sucesso 25–75%, rpg_interpretation)", 0.25 <= succ <= 0.75, f"{succ:.0%}")

# ── P4: relógio de treino com travas ─────────────────────────────────────────
print("\nP4 · relógio de treino — 1 teste por semana, a folga acumula (falha desconta), marco ao fechar o limiar; o marco seguinte custa mais")
PROFILES = {"Klein espada (santo, AGI 18 → d20+10)": 10, "nativo espadachim (avançado, FOR 16 → d20+7)": 7}


def marcos(mod: int, weeks: int, base: int, step: int, thr: int, cap: bool, k: int, rng: random.Random) -> list[int]:
    """Semana em que cada marco fechou. O n-ésimo marco custa CD base + step·n e limiar thr·(n+1)^k.
    Cap = no máximo 1 marco por estação (13 semanas) na arte."""
    got, prog, last = [], 0, -13
    for w in range(weeks):
        n = len(got)
        prog = max(0, prog + rng.randint(1, 20) + mod - (base + step * n))
        if prog >= thr * (n + 1) ** k and (not cap or w - last >= 13):
            got.append(w)
            prog, last = 0, w
    return got


_cache: dict = {}


def runs(mod, weeks, *a, n=400):
    key = (mod, weeks, a, n)
    if key not in _cache:
        rng = random.Random(7)
        _cache[key] = [marcos(mod, weeks, *a, rng=rng) for _ in range(n)]
    return _cache[key]


CRIT = {
    "T1 o treino rende: 1º marco em ≤ 1 estação (mediana), nos dois perfis — 'senão o treino serve de nada'":
        lambda p: all(statistics.median([r[0] if r else 999 for r in runs(m, 13 * 4, *p)]) <= 13 for m in PROFILES.values()),
    "T2 skip de 1 mês (4 semanas) dá no máximo 1 marco (99% dos casos) — o adendo do autor":
        lambda p: all(sorted(len(r) for r in runs(m, 4, *p))[int(0.99 * 400) - 1] <= 1 for m in PROFILES.values()),
    "T3 SM §6 'décadas de espada → FOR/AGI 20+': nativo de 14 a 21 (7 marcos) leva ≥ 15 anos (mediana)":
        lambda p: statistics.median([r[6] / 52 if len(r) >= 7 else 99 for r in runs(7, 52 * 40, *p, n=150)]) >= 15,
    "T4 sem teto artificial (SM §6): o nativo ainda fecha marco em 40 anos depois do 7º":
        lambda p: sum(len(r) >= 8 for r in runs(7, 52 * 40, *p, n=150)) / 150 >= 0.5,
}
# step = a CD sobe por marco (a proposta anterior); k = o LIMIAR cresce por marco (o tempo encarece, a CD não)
grid = [(b, s, t, c, k) for b in (10, 12) for s in (0, 1, 2) for t in (20, 30, 40, 50, 60, 80) for c in (True, False) for k in (0, 1, 2)]
passing = []
for p in grid:
    res = [f(p) for f in CRIT.values()]
    if all(res):
        passing.append(p)
for label, prop in (("proposta anterior (CD 10 +2 por marco, limiar 20, 1 por estação)", (10, 2, 20, True, 0)),
                    ("escolhida (CD 10 fixa, limiar 50·(n+1)², sem teto de calendário)", (10, 0, 50, False, 2))):
    print(f"   {label}:")
    for name, f in CRIT.items():
        crit(f"{label.split(' (')[0]} · {name}", f(prop), "")
print(f"   varredura: {len(passing)}/{len(grid)} combinações passam nos 4 critérios")
for p in passing[:8]:
    k = runs(7, 52 * 40, *p, n=150)
    yrs = statistics.median([r[6] / 52 for r in k if len(r) >= 7] or [99])
    print(f"      CD base {p[0]} · CD +{p[1]} por marco · limiar {p[2]}·(n+1)^{p[4]} · {'1 por estação' if p[3] else 'sem teto de calendário'}"
          f" → nativo 14→21 em ~{yrs:.0f} anos")


def child(mod: int, factor: int, rng: random.Random, weeks: int = 52 * 7) -> int:
    """Marcos de 7 anos de infância (3 → 10) no relógio escolhido; só a folga positiva leva o fator (progression.json#multipliers)."""
    prog = got = 0
    for _ in range(weeks):
        gain = rng.randint(1, 20) + mod - 10
        prog = max(0, prog + (gain * factor if gain > 0 else gain))
        if prog >= 50 * (got + 1) ** 2:
            prog, got = 0, got + 1
    return got


print("   infância (2026-10-12): nativo ×1, reencarnado ×2 (SM §5-A item 1), reencarnado com Crescimento Acelerado ×4 (decisão do autor)")
for mod in (0, 3):
    rng = random.Random(7)
    med = [statistics.median([child(mod, f, rng) for _ in range(400)]) for f in (1, 2, 4)]
    crit(f"criança d20{mod:+d} · 'o reencarnado é deliberadamente mais forte' (SM §5-A): ×2 e ×4 fecham mais marcos que o nativo",
         med[0] < med[1] <= med[2], f"marcos ×1/×2/×4 = {med}")

# ── P5: deslocamento por faixa de AGI ────────────────────────────────────────
print("\nP5 · deslocamento por faixa de AGI (base: pessoa comum correndo ≈ 7 m/s — rpg_interpretation)")
ANCHORS = [  # (faixa, frase do SM §6, piso em m/s — rpg_interpretation)
    ("21-25", "corre mais que cavalo (galope ≈ 15 m/s)", 15),
    ("26-30", "velocidade que o olho comum NÃO ACOMPANHA (10 m num piscar ≈ 0,15 s)", 67),
    ("31-40", "som ficando para trás (≈ 343 m/s)", 343),
]
for name, mult in (("proposta 1/1,25/1,5/3/10/30", (3, 10, 30)), ("corrigida 1/1,25/1,5/3/10/50", (3, 10, 50))):
    print(f"   {name}:")
    for (faixa, frase, floor), m in zip(ANCHORS, mult):
        crit(f"{name} · AGI {faixa}: {frase}", 7 * m >= floor, f"{m}× → {7 * m} m/s")

# ── P3: tarefa de faixa inferior não rola (SM §6) — nas rolagens reais do Klein ──
print("\nP3 · 'teste contra tarefa de faixa inferior = narrativo' (SM §6) — rolagens reais do Klein")
SOCIAL_BAND = {"comum": 0, "profissional": 1, "elite_mortal": 2, "santo_mente_treinada": 3, "rei_entidade_menor": 4, "divino": 5}
THREAT_BAND = {"F": 0, "E": 0, "D": 1, "C": 2, "B": 2, "A": 3, "S": 4}  # rpg_interpretation: CD da ameaça ↔ faixa da social_dc


def attr_band(v: int) -> int:
    """Índice da faixa de rules/attributes.json#scale_bands (8–13 = 0 … 41+ = 6)."""
    return next(i for i, b in enumerate(rules["attributes"]["scale_bands"]) if b["max"] is None or v <= b["max"])


klein = json.loads((CAMP / "entities" / "characters" / "pc_klein.json").read_text(encoding="utf-8"))
eff = dict(klein["stats"]["attributes"])
for t in klein["abilities"]["traits"]:
    for a, v in (t.get("mechanics") or {}).items():
        if a in eff and isinstance(v, int):
            eff[a] += v
eff["AGI"] += 2
eff["FOR"] += 2  # Touki desperto (swordsmanship.json#touki)
mine = [r for r in real if r.get("actor") == "pc_klein" and r.get("attribute") in eff]
casual = 0
for r in mine:
    basis = r.get("dc_basis") or ""
    tgt = next((b for k, b in SOCIAL_BAND.items() if f"'{k}'" in basis), None)
    if tgt is None:
        tgt = next((b for k, b in THREAT_BAND.items() if f"ameaça {k} " in basis), None)
    if tgt is None:
        continue
    gap = attr_band(eff[r["attribute"]]) - tgt
    if gap >= 2:
        casual += 1
        print(f"      {r.get('purpose', '')[:58]:58} {r['attribute']} {eff[r['attribute']]} contra faixa {tgt} → {gap} faixas acima: feito casual")
crit("P3 a regra tira o dado de onde o SM manda narrar, e só de lá", 0 < casual < len(mine),
     f"{casual} de {len(mine)} testes do Klein seriam feito casual; os outros continuam rolando")

# ── P6: PV de pessoa contra o rank ───────────────────────────────────────────
print("\nP6 · PV de pessoa — elenco real da klein_caelwyn de rank Santo+")
rng = random.Random(1)


def hits_to_drop(hp: int, dice: int) -> float:
    total = 0
    for _ in range(4000):
        left, n = hp, 0
        while left > 0:
            left -= sum(rng.randint(1, 8) for _ in range(dice))
            n += 1
        total += n
    return total / 4000


FLOOR = {"santo": 160, "rei": 300}  # piso = PV mínimo da ameaça equivalente (A ↔ santo, S ↔ rei; checks.json#threat_dc)
for f in sorted(glob.glob(str(CAMP / "entities" / "characters" / "*.json"))):
    d = json.loads(Path(f).read_text(encoding="utf-8"))
    ab = d.get("abilities") or {}
    arts = dict(ab.get("disciplines") or {}, **({"espada": ab["sword"]["rank"]} if (ab.get("sword") or {}).get("rank") else {}))
    top = max((ORDER.index(x) for x in arts.values() if x in ORDER), default=-1)
    if top < ORDER.index("santo"):
        continue
    rk, hp = ORDER[top], d["stats"]["hp"]["max"]
    low, low2, same2 = hits_to_drop(hp, 2), hits_to_drop(FLOOR[rk], 2), hits_to_drop(FLOOR[rk], 8)
    crit(f"P6 {d['id']} ({rk}, PV {hp}) hoje: mago 2 ranks abaixo (2d8) não derruba em ≤ 3 golpes (SM §34: abaixo, vencer exige plano ou milagre)",
         low > 3, f"cai com {low:.1f} golpes")
    crit(f"P6 {d['id']} com piso {FLOOR[rk]}: idem, e duelo do mesmo rank (8d8) dura ≥ 3 trocas (SM §34: duelo em fases)",
         low2 > 3 and same2 >= 3, f"{low2:.1f} golpes de baixo · {same2:.1f} trocas entre iguais")

# ── P7: sobrecarga sem teto além do tanque ───────────────────────────────────
print("\nP7 · escala da sobrecarga — SM §16: Bola de Fogo iniciante com tanque de Calamidade = 'sol em miniatura', estouro em quarteirões (≈ rei)")
COST = rules["ranks"]["mana_cost"]
STEPS = (1, 2, 3, 5, 10, 20, 40, 50, 80, 100, 160, 200, 320, 400, 500, 800)


def extra_now(oc: int) -> int:
    """engine/magic.py#overcharge_effect depois do 3e37c97: o teto é +1 rank."""
    return 1 if oc >= 5 else 0


def extra_doubling(oc: int) -> int:
    """Proposta 1: ×5 = +1; cada dobra a partir de ×10 = +1 ('sem limite além do próprio tanque', SM §18)."""
    return 0 if oc < 5 else 1 if oc < 10 else 1 + (oc // 10).bit_length()


def extra_magnitude(oc: int) -> int:
    """Proposta 2: ×5 = +1 e cada ×10 a mais = +1 rank ('cada rank é ~uma ordem de grandeza', SM §35)."""
    return 0 if oc < 5 else 1 + len(str(oc // 5)) - 1


def with_method(fn):
    """Física Aplicada (Reencarnado, 1×/cena): +1 rank efetivo ao declarar o princípio, como o canto ritual (SM §17, §5-A)."""
    return lambda oc: fn(oc) + 1


VARIANTS = (("hoje", extra_now), ("dobra", extra_doubling), ("ordem de grandeza", extra_magnitude),
            ("ordem de grandeza + Física Aplicada", with_method(extra_magnitude)))
for label, fn in VARIANTS:
    best = max((oc for oc in STEPS if COST["iniciante"] * oc <= 4000), key=fn)
    top = fn(best)
    crit(f"P7 {label}: Bola de Fogo iniciante com o tanque do Klein fica entre santo e rei ('quarteirões', SM §16; §35 santo = fortaleza, rei = distrito)",
         ORDER.index("santo") <= top <= ORDER.index("rei"), f"×{best} → rank efetivo {ORDER[min(6, top)]}")
    if "Física" in label:
        continue  # o método é do Reencarnado: o nativo não o tem
    nat = max((oc for oc in STEPS if COST["iniciante"] * oc < 200), key=fn)
    crit(f"P7 {label}: nativo prodígio (tanque Grande, 200) não chega a rei sem zerar a mana (SM §5-A, §18)",
         fn(nat) < ORDER.index("rei"), f"×{nat} → rank efetivo {ORDER[min(6, fn(nat))]}")

print(f"\nPlacar: {sum(ok for _, ok in VERDICT)}/{len(VERDICT)} critérios")
