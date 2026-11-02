"""T000010 (meta, não conta nos 30): a cópia do j3 sobe para o engine de 2026-11-02 (61 levas depois do T07)."""
from gm import *  # noqa: F403

scales = {"fac_reino": "reino", "fac_markien": "reino", "fac_shirone": "reino", "fac_valdren": "reino",
          "fac_rei_dragao": "reino", "fac_igreja_milis": "mundo", "fac_casas_antigas": "regiao"}
topics = {
    "npc_hilda": ["a dívida de 3.000 Ouros com Shirone e os juros de 2% por estação", "o que sobra no tesouro no fim da primavera",
                  "gasto que não tem conta escrita"],
    "npc_kurt": ["Markien se armando do outro lado da fronteira", "o soldo e o resmungo dos homens", "os cinco mortos desde a coroação"],
    "npc_marthe": ["os dois filhos e quem cuida deles enquanto ela lava roupa", "o marido morto no inverno, no Vau"],
    "npc_adelheid": ["as medidas que enganam o povo do vale na moenda", "Pax e o medo que ela não quer que ele tenha",
                     "a corte das casas antigas, que ela despreza"],
    "npc_pax": ["a Muralha que o pai ergueu", "como as coisas funcionam por dentro (o parafuso, o ábaco da Hilda)"],
    "npc_theodric": ["a unção do rei pela Igreja de Milis", "templos, dízimo e a educação do príncipe na fé"],
    "npc_ulrich": ["o pedágio que o barco do Vau paga a mais que o de Shirone", "o frete do rio e os barqueiros"],
}
ops = [{"by": "gm", "op": "set", "file": "world/political_map.json", "path": f"powers[id={k}].scale", "value": v,
        "reason": "migração: scale da lista de rules/domain.json#political_discipline.scales (o setup de 2026-10-11 gravou texto livre)"}
       for k, v in scales.items()]
ops += [{"by": "gm", "op": "set", "file": f"entities/characters/{k}.json", "path": "profile.topics", "value": v,
         "reason": "migração: profile.topics (NPC_NO_TOPICS), tirados do que o NPC já mostrou no T01–T07"} for k, v in topics.items()]
ops.append({"by": "gm", "op": "append", "file": "entities/characters/npc_kurt.json", "path": "inventory.carried",
            "value": {"id": "espada_kurt", "name": "espada longa de marechal", "weapon": "espada"},
            "reason": "migração: o marechal de espada avançado anda armado no paço (NPC_UNARMED)"})

tid = E("turn", "new", C, "--type", "meta.config", "--input", "")["data"]["turn"]
fill(C, tid, intent={"type": "meta.config", "actor": None, "targets": [], "summary": "migração da cópia para o engine de 2026-11-02"},
     relevant=True, resolution="ajuste de dados sem efeito na ficção", state_changes=ops, menu=None, narrative="")
r = E("apply", C, tid, ok=False)
print(tid, "apply:", "✅" if r["ok"] else "❌")
for e in r["errors"]:
    print("  ERR", e["code"], e.get("message", "")[:300])
for w in r.get("warnings") or []:
    print("  warn", w["code"], w.get("message", "")[:200])
