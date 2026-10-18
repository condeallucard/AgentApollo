"""Replay de turnos reais da klein_caelwyn com as regras da escala, numa CÓPIA ISOLADA (o workspace real não é tocado).

Rodar: python dev/playtest/escala_replay.py   (2026-10-10, passo g do dev/session-handoff.md)
Antes, aplica na cópia o ajuste de ficha que o OOC vai propor (piso de PV, imagens de CAR/CON, origem da Corte Celeste,
speed_band do Ao; os textos e números aqui são de exemplo: na campanha, o DM propõe e o jogador aprova). Depois refaz
T000043 (ritual), T000063/T000113/T000115 (testes), T000084 (treino) e um duelo contra o Lorenz, e confere contra o SM:
sem dado onde o SM manda narrar (§6, erro 29), faixa da folga onde rola, Santo+ que aguenta troca (§34), treino que rende
sem pular etapa (§6, §36), técnica que pesa no dado (§20).
"""
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import E, REPO, RESULTS, apply, attempt, fill, load, sandbox, turn  # noqa: E402

root = sandbox("escala")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
C = "klein_caelwyn"
K, L, G = (f"entities/characters/{x}.json" for x in ("pc_klein", "npc_lorenz", "npc_gerhardt"))
NEW = {"PV_BELOW_RANK_FLOOR", "CASUAL_FEATS_MISSING", "TECHNIQUE_INCOMPLETE"}


def check(label, ok, detail=""):
    RESULTS.append(bool(ok))
    print(f"{'✅' if ok else '🔴'} {label}" + (f" — {detail}" if detail else ""))


def warned():
    return sorted({w["code"] for w in E("validate", C)["warnings"]} & NEW)


def op(file, path, value, kind="set"):
    return {"by": "rules", "op": kind, "file": file, "path": path, "value": value, "reason": "ajuste da escala (OOC)"}


# 0 · o ajuste de ficha que o OOC vai propor
print("\n0 · ajuste de ficha (OOC geral)")
check("os avisos novos disparam na campanha real", warned() == sorted(NEW), ", ".join(warned()))
attempt(C, "ajuste da escala", "OK", "meta.ledger", menu=None, narrative="", state_changes=[
    op(K, "stats.hp.max", 300), op(K, "stats.hp.current", 300), op(L, "stats.hp.max", 160), op(L, "stats.hp.current", 160),
    op(G, "stats.hp.max", 160), op(G, "stats.hp.current", 160),
    # o duelo do bench é de espada: na cópia, os dois a carregam (rules/combat.json#weapon_carried, 2026-10-17)
    op(K, "inventory.carried", {"id": "item_espada_bench", "name": "Espada de treino", "qty": 1, "weight_kg": 1.5,
                                "value_copper": 800, "weapon": "espada"}, "append"),
    op(L, "inventory.carried", {"id": "item_espada_bench", "name": "Espada de treino", "qty": 1, "weight_kg": 1.5,
                                "value_copper": 800, "weapon": "espada"}, "append"),
    op(K, "stats.casual_feats", {"CAR": ["a sala se cala quando ele tira a faixa", "o guarda abre o portão sem perguntar"],
                                 "CON": ["lê o salão inteiro pela mana sem parar de andar", "sente o feitiço antes do primeiro gesto"]}),
    op(K, "abilities.techniques[name=Corte Celeste].source", "tutor:npc_lorenz"),
    op(K, "abilities.heritage[name=Jutsushiki Junten: Ao].mechanics", {"speed_band": 1})],
    intent={"type": "meta.ledger", "actor": None, "targets": [], "summary": "ajuste de ficha da escala"})
check("depois do ajuste, nenhum aviso novo sobra", warned() == [], ", ".join(warned()))
status = E("status", C)["data"]["pc"]["speed"]
check("status mostra o deslocamento: AGI 20 (1,5×) + Ao (+1 faixa) = 3× (SM §6: corre mais que cavalo)", "3×" in (status or ""), status)

# 1 · T000043 — o ritual da ala leste: três barreiras rei silenciosas, 50 de mana cada
print("\n1 · T000043 (ritual)")
cast = E("cast", C, "--caster", "pc_klein", "--discipline", "barreira", "--rank", "rei", "--silent", "--forma", "trama de barreira da ala leste")["data"]["cast"]
check("o feitiço comum não muda com a sobrecarga nova (custo 50, rank rei)", (cast["cost"], cast["effective_rank"]) == (50, "rei"),
      f"custo {cast['cost']}, rank {cast['effective_rank']}")

# 2 · os testes reais: T000063 rola; T000113 e T000115 viram feito casual
print("\n2 · testes reais")
r = E("check", C, "--actor", "pc_klein", "--attr", "AGI", "--dc", "threat:D")["data"]
check("T000063 (AGI 20 vs ameaça D, 1 faixa acima): o dado decide", bool(r["roll"]["dice"]), r["line"])
check("T000063: sucesso traz a faixa da folga; o 📏 traz o deslocamento",
      (r["roll"]["degree"] not in ("success", "critical_success") or "band" in r) and "deslocamento 3×" in r["scale"], r.get("band", "falhou"))
r = E("check", C, "--actor", "pc_klein", "--skill", "percepcao", "--dc", "threat:D")["data"]
check("T000113 (Seis Olhos, CON 22 vs ameaça D, 2 faixas acima): sem dado, 'com sobra', imagem da ficha",
      r["roll"]["degree"] == "auto_success" and r["roll"]["band"] == "com sobra" and "lê o salão" in r.get("casual", ""), r["line"])
t = turn(C, "[Intimidação · CAR] Para o valete, sem sorriso: fala.", "social.intimidate")
r = E("check", C, "--actor", "pc_klein", "--skill", "intimidacao", "--dc", "social:comum", "--turn", t)["data"]
check("T000115 (CAR 22 vs valete comum, 3 faixas acima): sem dado, 'escala'",
      r["roll"]["degree"] == "auto_success" and r["roll"]["band"] == "escala", r["line"])
E("turn", "discard", C, t)

# 3 · T000084 — treino do corpo; agora o skip de treino roda o relógio
print("\n3 · T000084 (treino)")
t = turn(C, "um mês treinando a espada do Deus-Norte no pátio do solar", "train.physical")
r = E("train", C, "--actor", "pc_klein", "--art", "espada", "--weeks", "4", "--turn", t)["data"]
check("skip de 1 mês dá no máximo 1 marco (bench P4, T2)", r["gained"] <= 1, r["line"].splitlines()[0])
fill(C, t, intent={"type": "train.physical", "actor": "pc_klein", "targets": [], "summary": "um mês de espada"}, menu=None, narrative="")
check("o apply aceita o relógio do engine", apply(C, t)["ok"])
t = turn(C, "o resto do ano treinando", "train.physical")
r = E("train", C, "--actor", "pc_klein", "--art", "espada", "--weeks", "48", "--turn", t)["data"]
check("Klein fecha 2 marcos no 1º ano (bench P4)", r["clock"]["marcos"] == 2, r["line"].splitlines()[0])
fill(C, t, intent={"type": "train.physical", "actor": "pc_klein", "targets": [], "summary": "um ano de espada"}, menu=None, narrative="")
apply(C, t)
pend = load(C, K)["training"]["espada"]["clock"]["pendentes"]
spend = [{"by": "rules", "op": "inc", "file": K, "path": "stats.attributes.AGI", "value": 1, "reason": "treino:espada"},
         {"by": "rules", "op": "inc", "file": K, "path": "training.espada.clock.pendentes", "value": -1, "reason": "treino:espada"}]
for _ in range(pend):
    attempt(C, "marco de treino: +1 AGI", "OK", "train.physical", menu=None, narrative="", state_changes=spend)
attempt(C, "marco sem pendente", "TRAINING_SPEND", "train.physical", menu=None, narrative="", state_changes=spend)
attempt(C, "relógio mexido à mão", "TRAINING_CLOCK", "train.physical", menu=None, narrative="",
        state_changes=[op(K, "training.espada.clock.marcos", 9)])

# 4 · duelo contra o Lorenz (Santo de espada, Deus-Espada)
print("\n4 · duelo contra o Lorenz")
def duel():
    """Klein golpeia até o Lorenz cair (PV 160), num turno descartado no fim; devolve os resultados dos ataques."""
    t = turn(C, "duelo de treino com Sir Lorenz no pátio", "combat.attack")
    res = []
    for _ in range(30):
        res.append(E("attack", C, "--attacker", "pc_klein", "--target", "npc_lorenz", "--weapon", "espada", "--tecnica", "Corte Celeste",
                     "--turn", t)["data"])
        if res[-1].get("hp_after") == 0:
            break
    E("turn", "discard", C, t)
    return res


duels = [duel() for _ in range(10)]
res = duels[0]
check("a Corte Celeste pesa no dado (vantagem, com a condição e o contra-jogo na procedência)",
      res[0]["rolls"][0]["mode"] == "adv" and "contra-jogo" in res[0]["line"])
check("Santo contra Santo é duelo de elite (fases)", "elite_duel" in res[0]["line"])
check("o golpe que acerta traz a faixa da folga", any("📐" in x["line"] for d in duels for x in d if x["damage"]))
hits = sorted(sum(1 for x in d if x["damage"]) for d in duels)
dmg = [x["damage"] for d in duels for x in d if x["damage"]]
check("com o piso 160, o duelo dura ≥ 3 golpes na mediana e nunca cai no 1º (SM §34; bench P6)", hits[len(hits) // 2] >= 3 and hits[0] >= 2,
      f"golpes até cair em 10 duelos: {hits}; dano médio {sum(dmg) / len(dmg):.0f} (com o PV antigo, 24, "
      f"{sum(x >= 24 for x in dmg)}/{len(dmg)} golpes derrubariam o Lorenz sozinhos)")
t = turn(C, "o Lorenz devolve", "combat.attack")
r = E("attack", C, "--attacker", "npc_lorenz", "--target", "pc_klein", "--weapon", "espada", "--turn", t)["data"]
check("o Lorenz não atravessa o Infinito (barreira rei ≥ espada santo, sem custo)", r.get("blocked") is True, r["line"].splitlines()[0])
E("turn", "discard", C, t)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} passaram")
sys.exit(0 if all(RESULTS) else 1)
