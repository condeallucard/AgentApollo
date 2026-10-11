import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *

H = [{"name": "Chama Negra do Fim", "effect": "fogo que não se apaga por meios de rank abaixo (fogo absoluto)", "discipline": "fogo",
      "cost": "custo do rank", "rank": "imperial", "stage": "contida"}]
world("heranca", heritage=H)
witness = support.character("npc_sigrun", name="Sigrun", location="loc_vila")
attempt(C, "Sigrun aparece", "OK", "creation.npc", intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_sigrun.json", witness)])
hp = "abilities.heritage"
H1 = copy.deepcopy(H); H1[0]["stage"] = "inicial"
H2 = copy.deepcopy(H); H2[0]["stage"] = "total"
attempt(C, "inicial sem marco", "RELEASE_UNLOCK", state_changes=[op("rules", "set", PCF, hp, H1)])
attempt(C, "total com marco médio", "RELEASE_UNLOCK", state_changes=[op("rules", "set", PCF, hp, H2, reason="marco:medio:sobreviveu ao cerco")])
attempt(C, "inicial com reason marco:<feito> sem nível", "RELEASE_UNLOCK", state_changes=[op("rules", "set", PCF, hp, H1, reason="marco:sobreviveu")])

def cast_try(label, expect, args, extra=None, events=None, itype="combat.cast"):
    t = turn(C, label, itype)
    r = E("cast", C, "--caster", PC, "--forma", "a maré do fim", *args, "--turn", t, ok=False)
    if not r["ok"]:
        codes = [e["code"] for e in r["errors"]]
        good = expect in codes
        print(f"{'✅' if good else '🔴'} {label}: esperado {expect} · veio (cast) {codes}")
        RESULTS.append(good); E("turn", "discard", C, t); return r
    print("   ", r["data"]["line"]); print("   ", r["data"]["provenance"])
    fill(C, t, extra_ops=extra or [], events=events or [], intent={"type": itype, "actor": PC, "summary": label})
    r2 = E("apply", C, t, ok=False)
    codes = [e["code"] for e in r2["errors"]]
    good = (expect == "OK" and r2["ok"]) or expect in codes
    print(f"{'✅' if good else '🔴'} {label}: esperado {expect} · veio {'OK' if r2['ok'] else codes}")
    RESULTS.append(good)
    if not r2["ok"]:
        E("turn", "discard", C, t)
    return r2

cast_try("liberação inicial ainda trancada", "RELEASE_LOCKED", ["--discipline", "fogo", "--rank", "santo", "--release", "inicial"])
cast_try("liberação em disciplina sem herança", "RELEASE_LOCKED", ["--discipline", "agua", "--rank", "santo", "--release", "contida"])
attempt(C, "inicial com marco médio", "OK", state_changes=[op("rules", "set", PCF, hp, H1, reason="marco:medio:sobreviveu ao cerco de Rikarisu")])
ev = [{"type": "combat", "summary": "Edric libera a Chama Negra diante de Sigrun", "actors": [PC], "location": "loc_vila",
       "witnesses": ["npc_sigrun", "npc_bruno"], "importance": 7}]
cast_try("inicial vista sem fama", "HERITAGE_FAME", ["--discipline", "fogo", "--rank", "santo", "--release", "inicial"], events=ev)
fame = [op("world", "set", "world/fame.json", "regions", {"loc_vila": {"renome": 30, "reputacao": 40, "epithets": ["o da chama que não morre"]}})]
cast_try("inicial vista com fama", "OK", ["--discipline", "fogo", "--rank", "santo", "--release", "inicial"], extra=fame, events=ev)
attempt(C, "total com marco maior", "OK", state_changes=[op("rules", "set", PCF, hp, H2, reason="marco:maior:derrotou o Wyrm Vermelho")])
cast_try("total sem esgotamento", "RELEASE_EXHAUSTION", ["--discipline", "fogo", "--rank", "imperial", "--release", "total"])
cast_try("total ×20 acima do teto", "BAD_OVERCHARGE", ["--discipline", "fogo", "--rank", "rei", "--release", "total", "--overcharge", "20"])
exh = [op("rules", "append", PCF, "conditions", {"id": "esgotamento_severo", "since_turn": "T", "until": "horas"})]
cast_try("total imperial + esgotamento (sem testemunha)", "OK", ["--discipline", "fogo", "--rank", "imperial", "--release", "total"], extra=exh)
print(json.dumps(load(C, PCF)["stats"]["mana"]))
# teto de cena: total + canto pleno + ×10 (precisa de mana)
cast_try("esgotado tenta liberar de novo", "EXHAUSTED", ["--discipline", "fogo", "--rank", "santo", "--release", "inicial"])
cast_try("esgotado conjura comum (permitido)", "OK", ["--discipline", "agua", "--rank", "avancado"])
cast_try("teto (esgotado): total + pleno + ×10", "EXHAUSTED", ["--discipline", "fogo", "--rank", "avancado", "--release", "total", "--chant", "pleno", "--overcharge", "10"],
         extra=[], events=[])
# intransferível
w2 = copy.deepcopy(witness); w2["id"] = "npc_varek"; w2["profile"]["name"] = "Varek"; w2["abilities"]["heritage"] = copy.deepcopy(H)
attempt(C, "NPC com Herança", "HERITAGE_NOT_PC", "creation.npc", intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_varek.json", w2)])
w3 = copy.deepcopy(witness); w3["id"] = "npc_varek"; w3["profile"]["name"] = "Varek"; w3["abilities"]["techniques"] = ["chama negra do fim"]
attempt(C, "NPC aprende a técnica", "HERITAGE_NOT_PC", "creation.npc", intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_varek.json", w3)])
H6 = copy.deepcopy(H2); H6[0]["discipline"] = "terra"
attempt(C, "Herança em disciplina ausente", "HERITAGE_SCHEMA", state_changes=[op("rules", "set", PCF, hp, H6)])
attempt(C, "epíteto = nome verdadeiro", "~HERITAGE_NAME_LEAK", state_changes=[op("world", "set", "world/fame.json", "regions.loc_vila.epithets", ["Chama Negra do Fim"])])
print(sum(RESULTS), "/", len(RESULTS))
