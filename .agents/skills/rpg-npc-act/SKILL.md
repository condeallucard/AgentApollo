---
name: rpg-npc-act
description: Decide a reação ou a ação autônoma de um NPC usando apenas o conhecimento, os objetivos e a percepção dele. Use quando um NPC reage a algo em cena, quando a iniciativa dele venceu (pendência do tick) ou quando o mundo vivo pede que um NPC aja.
---

# Ação de NPC

Contrato: `agents/npc.md`. Isolamento de conhecimento: `gm/knowledge.md`.

1. **Montar o contexto (só isto):**
   ```bash
   cat campaigns/<c>/entities/characters/<npc>.json
   python3 -m engine knows <c> <npc>
   cat campaigns/<c>/agent_state/<npc>.json
   ```
   + o que ele percebe agora (eventos deste turno em que é testemunha;
   quem está presente); ao subagente, só isso (`AGENTS.md` §9).
2. **Decidir** como ele, pelos objetivos, pela personalidade e, se for NPC de
   vínculo, pela `trajectory` dele (o que procura, evita, oferece sem ser
   pedido; pode iniciar e declarar-se; afeto nunca vira cobrança —
   `policies/npc_conduct.md`, "NPC de vínculo"): reagir,
   avançar o plano, recusar, mentir, tomar iniciativa. Mentir ou manobrar o PC
   (oferta com outro fim) é `check --actor <npc> --skill enganacao
   --vs <pc>`. Em cena, a conversa
   sai dos assuntos dele (`profile.topics`), do ofício e da intenção na cena;
   a marca (`profile.unique`) só no gatilho, uma vez por cena. Fora de cena: o
   próximo passo do plano; incerteza → regras (desfecho do que ele tenta é `check`
   com a ficha dele) ou oráculo (só fato do mundo).
3. **Registrar** no turno:
   ```json
   {"npc": "<npc>", "decision": "…", "uses_knowledge": ["K…"], "perceived": ["@0"],
    "initiative": true, "agent_state": {"mood": "…", "next_initiative": {"day": <dia>}}}
   ```
   + eventos com testemunhas reais; `knowledge_changes` para quem ouviu o
   que ele disse (`told`, `via: <npc>`, `accurate: false` se mentiu);
   operações `by: npc:<npc>` no agent state/relações dele. Sem
   `next_initiative`, quem agiu com `initiative: true` volta a vencer em
   `rules/social.json#npc_initiative.default_interval_days`; grave a data
   quando o plano dele pedir outro ritmo.
4. **Aplicar** com `python3 -m engine apply`. `NPC_UNKNOWN_KNOWLEDGE` →
   refaça a decisão sem o que ele não sabe.

Nunca: conhecimento indevido; conceitos da Terra; imunidade a atributo do
PC sem motivo de ficha; traição por capricho.
