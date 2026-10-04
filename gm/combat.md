# Combate

> Números: `universes/<u>/rules/combat.json`, `ranks.json`, `checks.json`.
> Condução: `policies/gm_conduct.md` (Justiça Absoluta).

## 0. Precisa de combate estruturado?

- **2+ ranks acima** do oponente: **narrativo**, sem dados (resolução por
  escala). Registre o resultado como um turno comum, com eventos e
  consequências.
- **Duelo de elite** (Santo+ vs Santo+): fases leitura → abertura →
  escalada → decisão (`combat.json#elite_duel`); a decisão vale.
- **Batalha em massa:** camadas estratégica/tática/consequência; moral
  `2d6 + liderança`.
- Caso contrário: o loop abaixo.

## 1. Abrir o encontro

Turno `combat.start` com:
- `create` de `world/encounter.json` (`by: world`): participantes, lados,
  ordem;
- NPCs inimigos registrados (`entities/characters/*.json`, `kind: npc`).
  Para monstros, `"monster": {"guild_rank": "D", "species": "creature_pax_coyote", "attack": 4, "damage": "1d8+2"}`
  (sem raça: `profile.race` pode ser `null`), CA/ataque/dano de
  `combat.json#monster_by_rank` e PV máximo na faixa de
  `checks.json#threat_dc` — o engine confere (`MONSTER_STATS`; espécie do
  bestiário mantém o rank dela, `MONSTER_RANK`). Chefe ou guardião:
  `monster.stats_reason`;
- evento `encounter` com `creature_rank` e `location` (o engine confere a
  **faixa de fauna**; acima dela exige `cause`).

Iniciativa: `python3 -m engine check <c> --actor <id> --attr AGI --dc 0 --purpose iniciativa`
(use o total; ordem decrescente) — ou `roll 1d20+N` para monstros.

## 2. Cada rodada

Para cada ação:
1. **Ataque físico:** `check --attr FOR|AGI --rank-of espada --dc ac:<alvo> --vs <alvo>`.
2. **Feitiço:** `check --attr CON --rank-of <disciplina> --dc ac:<alvo>|threat:<rank>`.
   Custo de mana: `ranks.json#mana_cost` × sobrecarga (`inc` em
   `stats.mana.current`, `by: rules`).
3. **Dano:** `roll <dado> --campaign <c> --turn T…` — feitiço
   (`ranks.json#spell_damage`), arma (`combat.json#weapon_damage` +
   `sword_rank_extra_damage`), monstro (`monster_by_rank.damage`).
   Touki Pleno: metade do dano de magia de rank inferior.
4. **Interromper conjurador:** dano durante encantamento → CON CD 10 + dano.
5. **Aplicar:** `inc stats.hp.current` (negativo) com `reason: roll:<id>`
   da rolagem de dano (o engine confere o valor; `roll:r2+r3` soma,
   `roll:r2/2` divide), condições (`append` em `conditions`), log em
   `world/encounter.json`.

Um turno do engine pode cobrir uma rodada inteira (várias rolagens e
operações) — o que importa é persistir antes de narrar.

## 3. Morte e ferimento

- PV 0 → condição `morrendo`; testes de morte VIT CD 10, 3 falhas = morte
  (`checks.json#death_saves`).
- Inimigo derrotado em combate letal **morre**, salvo escolha do PC
  (`status: dead` + evento `death`).
- Ferimento grave deixa marca (`injuries`); o que a cura remove depende do
  rank (`magic.json#healing_table`).
- Morte do PC é permanente (salvo Cura rank Deus em morte recente, como
  arco de campanha).

## 4. Fechar

Turno `combat.end`: `set world/encounter.json active false` (ou removê-lo
do turno seguinte), loot como economia (partes têm comprador), fama
(rumor), consequências e reações (iniciativa reativa).
