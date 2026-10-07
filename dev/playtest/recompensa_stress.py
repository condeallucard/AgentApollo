"""Estresse do teste não pedido e da recompensa com impacto numa CÓPIA ISOLADA da klein_caelwyn (o workspace real não é tocado).

Rodar: python dev/playtest/recompensa_stress.py   (2026-10-07: achados klein_caelwyn T000093)
Mede, com os dados reais: o T093 de novo (Intimidação sem ninguém resistindo é recusada; a etiqueta escolhida manda);
as dívidas reais (E000066 palácio, E000093 cobra) aparecem; eco e convite não pagam; recompensa abaixo do rank, sem
mudar a ficha ou sem USO HOJE é recusada; entrega marcada cala o alarme até a data; atributo raro e coerente.
"""
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import E, REPO, RESULTS, attempt, sandbox, turn  # noqa: E402

root = sandbox("recompensa")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
C = "klein_caelwyn"
PCF = "entities/characters/pc_klein.json"
NARR = "O salão respira.\n\n1. a\n2. b\n3. c\n4. d\n5. e\n6. Outra ação (descreva)"


def check(label, ok):
    RESULTS.append(bool(ok))
    print(f"{'✅' if ok else '🔴'} {label}")


def due():
    return sorted(w["message"].split(" ")[0] for w in E("validate", C)["warnings"] if w["code"] == "REWARD_DUE")


def roll(tid, skill, *extra):
    r = E("check", C, "--actor", "pc_klein", "--skill", skill, "--dc", "social:elite_mortal", "--turn", tid, *extra, ok=False)
    return "OK" if r["ok"] else r["errors"][0]["code"]


def reward(fid, rank="C", category="artefato", **kw):
    r = {"category": category, "rank": rank, "item": kw.pop("item", "Selo de prata do Guardião, que abre e fecha qualquer trama do palácio"),
         "uso_hoje": "na inspeção da porta leste, abre a trama sem desfazer", **kw}
    return {"type": "social", "summary": "O camareiro-mor entrega a Klein o que a coroa decidiu", "actors": ["npc_ulrich", "pc_klein"],
            "location": "loc_palacio_de_prata", "witnesses": ["npc_gerhardt"], "importance": 4, "reward_of": fid, "reward": r}


SEAL = [{"by": "gm", "op": "append", "file": PCF, "path": "inventory.carried",
         "value": {"id": "item_selo_guardiao", "name": "Selo de prata do Guardião", "qty": 1, "weight_kg": 0.3,
                   "value_copper": 0, "tags": ["magico"]}}]

# 1. o T093 de novo: o teste social que ninguém pediu
t = turn(C, "Tirar a faixa para assinar e deixar o poder aparecer, com respeito, para a corte sentir o poder", "social.court")
check("T093: Intimidação sem etiqueta e sem quem resista é recusada", roll(t, "intimidacao") == "CHECK_UNASKED")
check("T093: com quem resiste declarado (--vs npc_lorenz) o DM pode rolar", roll(t, "persuasao", "--vs", "npc_lorenz") == "OK")
E("turn", "discard", C, t)
t = turn(C, "[Persuasão · CAR] Pegar o selo e dizer, leve, para a sala: 'Desculpem. Isso escapa quando eu tiro a faixa.'", "social.court")
check("etiqueta escolhida: outra perícia é recusada", roll(t, "intimidacao") == "SKILL_NOT_CHOSEN")
r = E("check", C, "--actor", "pc_klein", "--skill", "persuasao", "--dc", "social:elite_mortal", "--turn", t)
check("etiqueta escolhida: a perícia dela rola", r["ok"])
check("falha do PC lembra 'menos efeito, não o oposto'", ("failure" in r["data"]) == (r["data"]["roll"]["degree"] in ("failure", "critical_failure")))
E("turn", "discard", C, t)

# 2. a dívida real
d = due()
check(f"dívidas reais aparecem: {d}", d == ["E000066", "E000093"])
tn = E("turn", "new", C, "--input", "olhar o salão", "--type", "explore.look")
check("🎁 chega ao turn new", [x["event"] for x in tn["data"].get("rewards_due") or []] == ["E000066", "E000093"])
E("turn", "discard", C, tn["data"]["turn"])

# 3. o que não paga
attempt(C, "feito novo sem rank", "FEAT_RANK", events=[dict(reward("E000066"), reward_of=None, reward=None, feat=True,
                                                           importance=7, actors=["pc_klein"])], narrative=NARR)
attempt(C, "convite não é recompensa", "REWARD_CATEGORY", events=[reward("E000066", category="convite")], state_changes=SEAL, narrative=NARR)
attempt(C, "recompensa D para feito C", "REWARD_UNDER", events=[reward("E000066", rank="D")], state_changes=SEAL, narrative=NARR)
attempt(C, "recompensa que não entra na ficha", "REWARD_SHEET_UNCHANGED", events=[reward("E000066")], narrative=NARR)
attempt(C, "recompensa sem USO HOJE", "REWARD_USE", events=[reward("E000066", uso_hoje="")], state_changes=SEAL, narrative=NARR)
attempt(C, "bênção que cresce em rank C", "REWARD_BLESSING", events=[reward("E000066", category="bencao_melhoria")],
        state_changes=SEAL, narrative=NARR)

# 4. o que paga
attempt(C, "artefato C pelo palácio (E000066)", "OK", events=[reward("E000066")], state_changes=SEAL, narrative=NARR)
check(f"dívida do palácio quitada: {due()}", "E000066" not in due() and "E000093" in due())  # a posse (E000137) vence com os turnos do roteiro

# 5. a entrega pode esperar a hora da história
promise = {"id": "SCH0900", "day": 162010, "description": "Konrad entrega ao Wyn, no balcão, o que a guilda tirou da cobra", "status": "pending",
           "reward_of": "E000093"}
attempt(C, "entrega da cobra marcada para o dia 10", "OK",
        state_changes=[{"by": "world", "op": "append", "file": "agent_state/world.json", "path": "scheduled", "value": promise}], narrative=NARR)
check(f"data marcada cala o alarme: {due()}", "E000093" not in due())
E("time", "advance", C, "--days", "6")
check(f"passada a data sem entrega, volta: {due()}", "E000093" in due())

# 6. atributo: pode, raro e coerente
why = "+1 CAR: o selo do Guardião se liga à mana dele e a corte passa a ouvir a voz como ordem"
car = [{"by": "gm", "op": "inc", "file": PCF, "path": "stats.attributes.CAR", "value": 1}]
attempt(C, "atributo de um artefato", "REWARD_ATTRIBUTE", events=[reward("E000137", attribute=why)], state_changes=car, narrative=NARR)
attempt(C, "atributo do corpo, coerente, +1", "OK", events=[reward("E000137", category="corpo", attribute=why)], state_changes=car,
        narrative=NARR)
attempt(C, "segundo atributo logo em seguida", "REWARD_ATTRIBUTE", events=[reward("E000093", category="corpo", attribute=why)],
        state_changes=car, narrative=NARR)

# 7. o rumor do T093 refeito (achado T000094): só o retcon retira, e ele para de se espalhar
def r0010():
    import json
    return next(r for r in json.loads((root / "campaigns" / C / "world" / "rumors.json").read_text(encoding="utf-8"))["rumors"]
                if r["id"] == "R0010")


attempt(C, "retirar rumor fora de retcon", "RETRACT_RETCON_ONLY", rumors=[{"retract": "R0010", "reason": "retcon:posse_t093"}],
        narrative=NARR)
before = list(r0010().get("delivered") or [])
attempt(C, "retcon retira o R0010 ('Calamidade')", "OK", itype="meta.retcon", relevant=False, menu=None, narrative="",
        rumors=[{"retract": "R0010", "reason": "retcon:posse_t093"}])
E("time", "advance", C, "--days", "40")
check(f"R0010 retirado não se espalha (entregue antes: {before}, depois: {r0010().get('delivered')})",
      r0010().get("retracted") and r0010().get("delivered") == before)

ok = sum(RESULTS)
print(f"\nplacar: {ok}/{len(RESULTS)} · sandbox: {root}")
