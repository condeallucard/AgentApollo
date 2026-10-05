# Conhecimento (KNOWLEDGE STATE)

## Princípio

O mundo reage ao que **viu**, nunca ao que é verdade (narutorpg 45-B).
Cada entidade só age com o que adquiriu por um canal modelado.

## Canais

| Canal | Como registrar |
|---|---|
| **Testemunho** | o evento lista `witnesses` (e `actors`); o engine dá a cada um um item `witnessed` com o resumo do evento |
| **Conversa** | `knowledge_changes`: `{"holder": B, "item": {"belief": "...", "source": "told", "via": A, "accurate": true|false}}` — mentira = `accurate: false` |
| **Rumor** | `rumors` no turno; o engine calcula o alcance (dias por tipo de local, `rules/social.json`) e entrega a `_region_<loc>` quando a data chega |
| **Documento / magia / dedução** | `source: document | magic | deduced` |
| **Background canônico** | `source: canon`, ao trazer um personagem do cânone para a campanha |

## O que um NPC sabe

```bash
python3 -m engine knows <c> <npc>
```

= arquivo próprio ∪ `_region_<cada local da cadeia onde ele está>` ∪
`_faction_<facções de que é membro>`.

## Montando o contexto do papel NPC

Entregue ao papel NPC (ou ao subagente) **apenas**:
1. a ficha dele (`entities/characters/<npc>.json`);
2. a saída de `knows <c> <npc>`;
3. o agent state dele (`agent_state/<npc>.json`);
4. o que ele **percebe** agora (os eventos deste turno em que ele é
   testemunha; quem está presente; o que é visível).

Nada mais: nem a ficha do PC, nem segredos de outros, nem o cânone que ele
não conheceria. Na decisão, cite os ids usados (`uses_knowledge`) e os
eventos percebidos (`perceived`, `@0` = primeiro evento deste turno). O
engine recusa conhecimento indevido (`NPC_UNKNOWN_KNOWLEDGE`).

## Mapa do segredo (SM §42-A)

```bash
python3 -m engine who-knows <c> pc_rudi     # quem sabe o quê sobre o PC
python3 -m engine who-knows <c> F0003       # quem conhece este fato
```

Segredo do PC exposto em público = evento com testemunhas + rumor.

## Conhecimento da Terra

Fatos sobre o mundo de origem do reencarnado têm `domain: earth` e só
podem estar com o PC reencarnado. NPC diante de um conceito de lá descreve
o **efeito** com vocabulário do próprio mundo, nunca o rótulo (SM §5-A).
NPC que viu pode **pedir** para aprender; só o PC decide ensinar, e então o
NPC aprende o gesto pela regra de treino, nunca o conceito
(`rules/origins.json#origins.reincarnated.earth_teaching`).
