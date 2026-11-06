---
name: rpg-combat
description: Conduz combate estruturado no RPG (iniciativa, ataques, feitiços, dano, condições, morte) com números das tabelas e dados do engine. Use quando uma luta começar e o oponente não estiver 2+ ranks abaixo do PC, ou for chefe, guardião ou nomeado.
---

# Combate

Protocolo completo: `gm/combat.md`.

1. **Escala primeiro**: `scale <c> --actor <id> --rank-of <arte> --vs <alvo>`
   (sem ficha: `--vs-rank avancado` ou a letra da guilda); não rola dado. 2+
   ranks acima → sucesso automático, sem dado: fauna e capanga de passagem;
   chefe, guardião ou nomeado (`monster.boss`, pessoa com ficha, `--chefe`) em
   rodadas, um turno por rodada com menu e tática própria dele
   (`ranks.json#scale_resolution.boss_rounds`).
2. **Abrir** (turno `combat.start`): `create world/encounter.json`
   (`by: world`), inimigos em `entities/characters/` (monstros com
   `monster.{guild_rank, species}` e números da tabela do rank), evento `encounter` com `creature_rank` e
   `location` (faixa de fauna conferida pelo engine).
3. **Iniciativa**: `initiative <c> --actors a,b,c --turn T…` (com bônus de
   escola); a ordem vai para `encounter.json#order`.
4. **Rodada** (um turno do engine por rodada ou por ação):
   - ataque físico ou de monstro: `attack <c> --attacker <id> --target <id> [--weapon espada|desarmado] [--discipline <d>] [--tecnica <técnica>] [--nonlethal] --turn T…`
     (`--discipline`: golpe carregado pela Herança, se a ficha tem `heritage_strike`; alvo com `always_on_barrier` barra o golpe que pousa; ela só para o que entra, e o portador ataca com ela ligada)
     (`--tecnica`: Estilo da ficha, vantagem quando a condição vale; o 📐 diz o tamanho do acerto e do dano)
     (crítico dobra os dados; `--nonlethal` derruba sem matar: PV 0 = `estabilizado`)
     (defesa depois do acerto: `--apara` com rank de espada ou `--esquiva`; `--tecnica-alvo`, `--defesa-total`, `--protetor <aliado>`; a reação do PC é do jogador; Deus-Água com folga ≥ 10 abre contra-ataque)
     (corpo a corpo exige o alvo em `engaged` no `encounter.json`; quem sai andando leva `--oportunidade`, quem recua não)
     (acerto + dano das tabelas; o `inc stats.hp.current` com `reason: roll:<ids>` já entra no turno)
   - feitiço: `cast … --turn T…` + `check --attr CON --rank-of <disciplina> --dc ac:<alvo> --vs <alvo> --turn T…`
     + `roll <dano do cast> --turn T…` e `inc stats.hp.current` com `reason: roll:<id>`
   - finta e desarme: `check --disputa finta|desarme --vs <id>` (Deus-Norte +2; finta vencida tira a defesa do próximo golpe)
   - condições, log no encontro
5. **Morte/ferimento**: PV 0 → `morrendo`; `check --attr VIT --dc death --turn T…`
   e `set conditions[id=morrendo].saves` no mesmo turno (3 falhas = morte);
   inimigo derrotado morre salvo escolha do PC; ferimento grave em `injuries`.
6. **Fechar** (turno `combat.end`): encontro inativo, loot como economia,
   rumor, reações.

Ritmo: uma rodada por turno, com menu; luta no patamar do PC ou de um
aliado nunca vira resumo (`policies/narration.md` §1-A).

Narração: registro de tensão; registro épico nos marcos
(`policies/narration.md`).
