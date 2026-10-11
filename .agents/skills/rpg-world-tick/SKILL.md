---
name: rpg-world-tick
description: Faz o tempo passar no RPG e o mundo evoluir sem o jogador — relógios de facção, eventos agendados, rumores, iniciativa de NPCs fora de cena, time skip. Use em "/skip", em viagens e descansos longos, quando o tick listar pendências ou a cada poucos turnos de cena para manter o mundo vivo.
---

# Tick do mundo / time skip

Protocolo completo: `gm/time_and_world.md`. Contrato: `agents/world.md`.

1. **Passar o tempo**
   ```bash
   python3 -m engine time advance <c> --days N --kind time.travel|time.rest|time.skip|world.tick --note "…"
   ```
   (todo `apply` que muda o dia também roda o tick.)
2. **Ler o relatório**: ⏰ relógios, 🧵 fios, 📅 agendados, 🗣️ rumores e
   cada `▶ pendente`.
3. **Resolver as pendências** num turno `world.*`:
   - relógio cheio → o que muda na ficção (eventos `offscreen`, condições,
     preços, posições de facção);
   - iniciativa vencida → skill `rpg-npc-act` para cada NPC;
   - prazo de quest → consequência natural (`on_ignore`/`on_fail`), nunca punição;
   - condição terminada → `set expired: true`;
   - troca de estação → ciclo de domínio/economia (`rules/domain.json`).
4. **Trajetórias de vínculo**: passou meio dia ou mais, ao menos uma
   `agent_state.trajectory` do elenco presente anda (no skip, todas), com
   `set` no agent state e a mudança na prosa (`policies/gm_conduct.md`).
5. **Time skip**: avance em passos (semana/mês), processe todos os fluxos
   (treino, atributos, finanças, vínculos sem subir nível, família,
   mundo, fama) e **interrompa** se surgir decisão do jogador.
   `/skip <período> foco treino` roda o relógio da arte:
   `python3 -m engine train <c> --actor <id> --art <espada|disciplina> --weeks N --turn T…`
   (um d20 por semana; o marco que fechar fica pendente até o jogador escolher
   o que ele vira: +1 atributo ou técnica nova, `rules/progression.json#training_clock`).
6. **Voltar à cena** mostrando o tempo que passou.

Facção ou ameaça nova entra primeiro no mapa político. Mantenha 3–5 fios vivos.
