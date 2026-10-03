---
name: rpg-turn
description: Executa um turno do RPG persistente para uma ação do jogador — interpretar, consultar, resolver com dados do engine, aplicar mudanças ao estado, registrar memória e só então narrar. Use para toda ação de personagem em modo JOGO.
---

# Turno

Protocolo completo: `gm/turn.md`. Resumo operacional:

1. **Interpretar**: ator, alvo, método, objetivo; relevante? Comando de
   mesa ou fala fora do personagem não geram turno de ficção.
2. **Consultar**: `python3 -m engine status <c>`, fichas envolvidas,
   `knows <c> <npc>`, regras do assunto, `canon get <id>` se o cânone importa.
3. **Registro**: `python3 -m engine turn new <c> --input "<texto>" --type <categoria.sub>`.
4. **Resolver**:
   - teste: `python3 -m engine check <c> --actor <id> --attr <ATR> [--rank-of <disc>] --dc <spec> [--vs <alvo>] --turn T…`
   - dano/outros dados: `python3 -m engine roll <expr> --campaign <c> --turn T…`
   - lacuna factual: `python3 -m engine oracle <c> --likelihood <…> --question "…" --turn T…`
   - NPCs que perceberam: decisões com `uses_knowledge`/`perceived` (skill `rpg-npc-act`)
   - mundo vivo: se o `recap` acusar o contador, um NPC age (`"initiative": true`)
5. **Preencher** o registro: `intent`, `resolution`, `state_changes` (com
   `by`), `npc_decisions`, `knowledge_changes`, `facts`, `rumors`,
   `events` (com `witnesses`), `memory`, `time`, `scene`, `menu`,
   `mentions`, `narrative` (escrita a partir da resolução).
6. **Aplicar**: `python3 -m engine apply <c> T…`. Recusado → nada gravado;
   corrija e aplique de novo, ou `turn discard`. Sem Python: checklist de
   `gm/state_changes.md` e `applied: manual`.
7. **Narrar** (`agents/narrator.md`): só o aplicado; linhas 🎲 e ⚙️; parar
   antes da decisão do PC; menu 5 + "6. Outra ação (descreva)".
8. Trate as pendências `▶` do tick, se houver (skill `rpg-world-tick`).

Nunca: dado de cabeça; CD ou preço pelo poder/riqueza do PC; NPC usando o
que não sabe; narrar o que não foi aplicado.
