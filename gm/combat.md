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

Iniciativa: `python3 -m engine initiative <c> --actors pc_x,npc_y,npc_lobo_1 --turn T…`
(d20 + mod AGI com Touki + bônus de escola; devolve a ordem para
`encounter.json#order`).

## 2. Cada rodada

Para cada ação:
1. **Ataque físico ou de monstro:** `attack <c> --attacker <id> --target <id> [--weapon espada] [--nonlethal] --turn T…`
   rola o acerto (mod + rank, escala por rank) e, se acertar, o dano (arma
   + mod + escola + extra do rank; monstro pela tabela do rank) e já põe no
   turno o `inc stats.hp.current` com `reason: roll:<ids>`, parando em 0.
   - **Desarmado** é 1 + mod; escola que trata o corpo como arma (Deus-Norte,
     `unarmed_as_weapon`) soma o extra do rank de espada.
   - **Folga do golpe** (`combat.json#critical.by_band`): margem 10–19 ("com
     sobra") rola metade dos dados de dano a mais; margem 20+ ("escala") e o
     20 natural dobram os dados; não somam. Sem dado por 2+ ranks, a
     distância dá a faixa (2 = com sobra, 3+ = escala).
   - **Crítico** (só o 20 natural que acerta): dados de dano em dobro, sem
     dobrar o modificador (`combat.json#critical`). Efeito extra (atordoar,
     derrubar) não vem do crítico: é manobra declarada, com teste próprio.
   - **Herança no golpe** (`--discipline <d>`, só com traço
     `heritage_strike`): o soco ou a arma carregados pela técnica herdada
     usam o rank da disciplina no acerto, no dano e na escala, e custam a
     mana do rank (com o redutor da Herança).
   - **Barreira sempre ligada** do alvo (traço `always_on_barrier`): o
     `attack` barra antes do dado; feitiço contra ele, o GM aplica a mesma
     régua à mão (`rules/origins.json#heritage.body_and_barrier`).
   - **Não letal** (`--nonlethal`, quando o jogador quer derrubar sem
     matar): no PV 0 o engine põe `estabilizado` (inconsciente, acorda com
     1 PV em 1d4 horas), não `morrendo`; com lâmina, ataque de chapa com
     desvantagem (`combat.json#nonlethal`).
2. **Feitiço:** `check --attr CON --rank-of <disciplina> --dc ac:<alvo>|mundo:<rank>`; contramagia: `check --disputa contramagia --vs <id>`.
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

- PV 0 → condição `morrendo`; teste de morte a cada rodada:
  `check <c> --actor <id> --attr VIT --dc death --turn T…` (CD da tabela).
  O resultado entra na ficha no mesmo turno:
  `set conditions[id=morrendo].saves {"successes": n, "failures": n}` — o
  engine recusa teste rolado e não registrado (`DEATH_SAVE`) e personagem
  vivo com 3 falhas (`DEATH_SAVES`: `status dead` + evento `death`). 20
  natural devolve 1 PV; dano enquanto morrendo conta 1 falha; 3 sucessos →
  `estabilizado` (`checks.json#death_saves`).
- Primeiros socorros: `check --attr INT --dc rule:combat#hp_recovery.first_aid.dc`;
  sucesso troca `morrendo` por `estabilizado` no mesmo turno.
- Recuperação natural de PV (sono, repouso):
  `combat.json#hp_recovery` (adaptação marcada); ferimento grave só fecha com
  cura do rank da tabela. Vale pelo descanso, não pela data
  (`gm/time_and_world.md`, `time.rest`).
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
