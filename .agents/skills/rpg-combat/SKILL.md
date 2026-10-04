---
name: rpg-combat
description: Conduz combate estruturado no RPG (iniciativa, ataques, feitiços, dano, condições, morte) com números das tabelas e dados do engine. Use quando uma luta começar e o oponente não estiver 2+ ranks abaixo do PC.
---

# Combate

Protocolo completo: `gm/combat.md`.

1. **Escala primeiro**: `check … --vs <alvo>`; 2+ ranks acima →
   sucesso automático, narrativo, sem combate estruturado.
2. **Abrir** (turno `combat.start`): `create world/encounter.json`
   (`by: world`), inimigos em `entities/characters/` (monstros com
   `monster.{guild_rank, species}` e números da tabela do rank), evento `encounter` com `creature_rank` e
   `location` (faixa de fauna conferida pelo engine).
3. **Iniciativa**: `check --attr AGI --dc 0 --purpose iniciativa` para cada
   lado; ordem decrescente em `encounter.json#order`.
4. **Rodada** (um turno do engine por rodada ou por ação):
   - ataque: `check --attr FOR|AGI --rank-of espada --dc ac:<alvo> --vs <alvo> --turn T…`
   - feitiço: `check --attr CON --rank-of <disciplina> --dc ac:<alvo> --turn T…` + `inc stats.mana.current`
   - dano: `roll <dado> --campaign <c> --turn T…` (tabelas em `rules/ranks.json` e `rules/combat.json`)
   - `inc stats.hp.current` com `reason: roll:<id>` (valor exato do dado), condições, log no encontro
5. **Morte/ferimento**: PV 0 → `morrendo` e testes de morte (VIT CD 10);
   inimigo derrotado morre salvo escolha do PC; ferimento grave em `injuries`.
6. **Fechar** (turno `combat.end`): encontro inativo, loot como economia,
   rumor, reações.

Narração: registro de tensão; registro épico nos marcos
(`policies/narration.md`).
