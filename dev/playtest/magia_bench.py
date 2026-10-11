"""Bench (desenvolvimento): falar a magia — o jogador declara as 3 decisões do SM §14 e o engine acha o rank.

Uso (de qualquer pasta):  python3 dev/playtest/magia_bench.py
Só LÊ: regras de universes/, a ficha e os turnos reais da klein_caelwyn. Não grava nada (plan_cast não grava).

  M1  as 20 conjurações reais: rank que o DM escolheu × rank que a tabela de efeito dá (ranks.json#impact_scale,
      #work_scale; magic.json#healing_table); a classificação de cada efeito é minha, com a frase do turno
  M2  potência: quanto do tanque cada conjuração usou
  M3  rota pelo efeito (PROPOSTA --escala): o engine escolhe rank do feitiço e sobrecarga para chegar ao efeito
      pedido; critérios do SM com personas do piloto do jogador cego
  M4  canto por padrão (decisão do autor "encantado e anunciado"): o que cada leitura faz com as 20 conjurações

Resultado (2026-10-11): antes da mudança 5/9; o autor aprovou 1–7 com o canto pleno, e depois dela 8/9. O M2 segue
🔴 porque mede o histórico (a potência nunca foi declarada); o --mana vale daqui para a frente.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from engine.campaign import Campaign  # noqa: E402
from engine.errors import EngineError  # noqa: E402
from engine.magic import plan_cast  # noqa: E402

CAMP = REPO / "campaigns" / "klein_caelwyn"
VERDICT: list[tuple[str, bool]] = []


class Bench(Campaign):
    """A campanha real, só leitura, com fichas de persona injetadas (nunca gravadas)."""

    extra: dict[str, dict] = {}

    def character(self, cid):
        return self.extra.get(cid) or super().character(cid)


c = Bench(CAMP)
U = c.universe
ORDER = U.ranks
IMPACT = U.rules("ranks")["impact_scale"]
WORK = U.rules("ranks")["work_scale"]
COST = U.rules("ranks")["mana_cost"]
TIERS = (1, 2, 3, 5, 10, 50, 500, 5000)  # degraus em que o efeito muda (magic.py#overcharge_effect) + o ×10 do evento


def crit(name: str, ok: bool, detail: str) -> None:
    VERDICT.append((name, ok))
    print(f"  {'✅' if ok else '🔴'} {name}: {detail}")


def idx(r: str) -> int:
    return ORDER.index(r)


def route(caster: str, disc: str, target: str, **kw) -> dict:
    """PROPOSTA: menor custo que chega ao efeito `target` — feitiço no maior rank ≤ min(ficha, alvo), sobrecarga mínima."""
    ch = c.character(caster)
    disc_rank = ch["abilities"]["disciplines"][disc]
    spell = ORDER[min(idx(disc_rank), idx(target))]
    mana = ch["stats"]["mana"]["current"]
    c.extra[caster] = {**ch, "stats": {**ch["stats"], "mana": {"current": 10 ** 9, "max": 10 ** 9}}}  # tanque sem fundo: acha o degrau
    try:
        for oc in TIERS:
            p = plan_cast(c, caster, disc, spell, overcharge=oc, **kw)["cast"]
            if idx(p["effective_rank"]) >= idx(target):
                return {"ok": p["cost"] <= mana, "spell": spell, "oc": oc, "cost": p["cost"], "eff": p["effective_rank"], "tank": mana}
        return {"ok": False, "spell": spell, "oc": TIERS[-1], "cost": None, "eff": None, "tank": mana}
    finally:
        c.extra.pop(caster)
        if ch is not None and caster.startswith("p_"):
            c.extra[caster] = ch


def show(r: dict) -> str:
    if r["ok"]:
        return f"{r['spell']} ×{r['oc']} → {r['eff']} por {r['cost']} de {r['tank']} mana"
    if r["cost"] is None:
        return f"não alcança: nenhuma sobrecarga de {r['spell']} chega lá (teto de efeito)"
    return f"não alcança: {r['spell']} ×{r['oc']} pediria {r['cost']} de {r['tank']}"


# ---------------------------------------------------------------- M1
print("M1 · as 20 conjurações reais da klein_caelwyn: rank do DM × rank da tabela de efeito")
REAL = [  # (turno, nº, rank do DM, o que o turno narra, rank pela tabela, linha da tabela)
    ("T000025", 10, "iniciante", "gato desce flutuando, entregas F", "iniciante", f"impact: {IMPACT['iniciante']}"),
    ("T000027", 1, "iniciante", "Ao de deslocamento", "iniciante", f"impact: {IMPACT['iniciante']}"),
    ("T000028", 1, "avancado", "30 ratos puxados a um ponto e esmagados num porão", "intermediario", f"impact: {IMPACT['intermediario']}"),
    ("T000043", 3, "rei", "refazer a trama de barreira Rei da ala leste", "rei", "barreira: rank do que a trama barra (combat.json#barrier)"),
    ("T000055", 1, "santo", "capa de barro sob o rio segurando a abóbada", "santo", f"work: {WORK['santo']['instant']}"),
    ("T000056", 2, "iniciante", "abrir a pedra com dois dedos; Ao no disco", "iniciante", f"impact: {IMPACT['iniciante']}"),
    ("T000112", 2, "avancado", "Ao e Aka do tamanho de uma pedra: seixos rolam morro acima", "iniciante", f"impact: {IMPACT['iniciante']}"),
]
same = sum(n for _, n, dm, _, tab, _ in REAL if dm == tab)
total = sum(n for _, n, *_ in REAL)
for t, n, dm, what, tab, line in REAL:
    mark = "=" if dm == tab else "≠"
    print(f"  {t} ×{n}: DM {dm} {mark} tabela {tab} · {what} · {line}")
crit("o DM acerta o rank de cabeça na maioria", same / total >= 0.8, f"{same}/{total}; os {total - same} erros são para CIMA "
     "(pedrinha registrada como avançado = 'varre uma praça' no registro)")

# ---------------------------------------------------------------- M2
print("\nM2 · potência (SM §14: 'a mesma Bola de Fogo é vela ou artilharia conforme a mana')")
casts = []
for f in sorted((CAMP / "turns").glob("T*.json")):
    casts += json.loads(f.read_text(encoding="utf-8")).get("casts", []) or []
ocs = sorted({x["overcharge"] for x in casts})
modes = sorted({x["mode"] for x in casts})
top = max(x["cost"] for x in casts)
print(f"  {len(casts)} conjurações · sobrecarga usada: {ocs} · modo: {modes} · maior custo {top} de 4000")
crit("o tanque de Calamidade pesa em alguma conjuração", top >= 400, f"maior gasto {top} = {top / 40:.1f}% do tanque; "
     "a potência nunca é declarada, então o DM nunca a pergunta")

# ---------------------------------------------------------------- M3
print("\nM3 · rota pelo efeito (PROPOSTA): o jogador diz o efeito, o engine acha rank + sobrecarga")
base = {"stub": False, "conditions": [], "profile": {"origin": "native"}}
c.extra = {
    # nativo prodígio de fogo, tanque Calamidade (o 'munchkin' da Bola de Fogo nuclear)
    "p_fogo_calamidade": {**base, "abilities": {"disciplines": {"fogo": "intermediario"}},
                          "stats": {"mana": {"current": 4000, "max": 4000}}},
    # o mesmo mago com tanque Médio
    "p_fogo_media": {**base, "abilities": {"disciplines": {"fogo": "intermediario"}}, "stats": {"mana": {"current": 80, "max": 80}}},
    # engenheiro reencarnado: Avançado em água e vento, tanque Grande
    "p_engenheiro": {**base, "profile": {"origin": "reincarnated"},
                     "abilities": {"disciplines": {"agua": "avancado", "vento": "avancado"}, "silent_casting": ["agua", "vento"]},
                     "stats": {"mana": {"current": 200, "max": 200}}},
}
r = route("p_fogo_calamidade", "fogo", "santo")
crit("SM §16: Bola de Fogo com mana de Calamidade = 'estouro medido em quarteirões'", r["ok"], show(r) +
     f" · santo = '{IMPACT['santo']}'")
r2 = route("p_fogo_calamidade", "fogo", "rei")
crit("…e não passa do teto do tanque", not r2["ok"], show(r2))
rm = route("p_fogo_media", "fogo", "santo")
ra = route("p_fogo_media", "fogo", "avancado")
crit("SM §18: 'qualquer um conjura Bola de Fogo; UM tanque de Calamidade a torna arma estratégica'",
     ra["ok"] and not rm["ok"], f"tanque Médio: avançado sim ({show(ra)}), santo não ({show(rm)})")
rk = route("pc_klein", "terra", "santo", silent=True)
crit("SM §18: 'adulto ganha eficiência e rank': no próprio rank, ×1 é o mais barato", rk["oc"] == 1, show(rk))
rk_deus = route("pc_klein", "terra", "deus", silent=True)
rk_imp = route("pc_klein", "terra", "imperial", silent=True)
print(f"  · Klein, terra Santo com redutor ×0,2 dos Seis Olhos, silencioso: imperial {show(rk_imp)}; deus {show(rk_deus)}")
rk_rit = route("pc_klein", "terra", "deus", chant="ritual", metodo="rotação e pressão: o ar implode no ponto")
crit("SM §17: 'só escala CONTINENTAL toma dias reais a um conjurador de rank Deus'", not rk_rit["ok"] or rk_rit["cost"] >= 1000,
     f"Klein com canto ritual (minutos) + Física Aplicada: {show(rk_rit)} (antes do teto: santo ×5 → deus por 100) · "
     f"deus = '{IMPACT['deus']}'")
try:
    plan_cast(c, "p_engenheiro", "agua+vento", "avancado")
    mixed = True
except EngineError as exc:
    mixed, why = False, exc.code
crit("SM §14: magia mista (água+vento = tempestade elétrica; Avançado nos dois + CON CD 15)", mixed,
     "o cast não aceita duas disciplinas" if not mixed else "ok")

# ---------------------------------------------------------------- M4
print("\nM4 · canto por padrão: o Klein conjura tudo em silêncio; o que muda se o padrão for encantar")
for label, kw in (("hoje: sem --silent nem --chant", {}), ("leitura A: nome declarado", {"chant": "nome"}),
                  ("leitura B: o encantamento do rank = canto pleno", {"chant": "pleno"})):
    p = plan_cast(c, "pc_klein", "terra", "santo", **kw)["cast"]
    print(f"  {label}: {p['mode']} · rank efetivo {p['effective_rank']} · potência ×{p['potency_multiplier']}")
p = plan_cast(c, "pc_klein", "terra", "santo", overcharge=2, chant="pleno")["cast"]
print(f"  leitura B + ×2 pago (40 mana): rank efetivo {p['effective_rank']} (canto e mana se multiplicam, SM §17)")
dflt = plan_cast(c, "pc_klein", "terra", "santo")["cast"]
crit("SM §17: 'encantar algo que você domina em silêncio SEMPRE amplifica'", dflt["amplifies"],
     f"sem --silent nem --chant, o cast registra: {dflt['mode']} (antes: 'encantamento' sem amplificar)")

print(f"\n{sum(ok for _, ok in VERDICT)}/{len(VERDICT)} critérios")
