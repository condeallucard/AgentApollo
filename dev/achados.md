# Achados de engenharia

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito.

## Abertos

(nenhum)

## Resolvidos

- 2026-10-04 · playtest da demo numa cópia isolada (T3–T8) · Preço
  praticado nunca era conferido (a mesma faca a 20 e depois a 5 cobres; item
  de tabela muito abaixo da faixa). Corrigido: `PRICE_RANGE` e
  `PRICE_DRIFT` em `engine/sm_rules.py` (mudança legítima declara
  `variation`, SM §24); `price --campaign --region` mostra o preço já
  praticado e, sem tabela nem registro, aponta a régua de moedas; bens
  miúdos (adaga, corda, óleo, ração…) entraram em `rules/economy.json` como
  `rpg_adaptation` (`test_inventory.py`).
- 2026-10-04 · playtest · Monstro sem lugar para a espécie (exigia raça) e
  com PV/CA/ataque/dano livres (lobo D com 100 PV). Corrigido: bloco
  `monster.{guild_rank, species}` dispensa raça; `MONSTER_STATS` (números de
  `threat_dc`/`monster_by_rank`) e `MONSTER_RANK` (espécie do bestiário
  mantém o rank), exceção só com `monster.stats_reason` (SM §35, §45;
  `test_world_state.py`).
- 2026-10-04 · playtest · Dano gravado diferente da rolagem citada.
  Corrigido: `reason: roll:<id>` (com `+` e `/N`) obriga o valor exato
  (`ROLL_REF`); dano sem rolagem em turno de combate avisa
  (`DAMAGE_UNSOURCED`) (`test_dice_integrity.py`).
- 2026-10-04 · playtest · Tick mandava NPC presente agir "fora de cena" e
  daria iniciativa a NPC morto. Corrigido: `world.initiative_due` (cena do
  próprio turno, aplicada antes do tick) e `recap` com
  `npc_initiative_in_scene` (`test_world_tick.py`).
- 2026-10-03 · desenvolvimento · A primeira versão deixou a wiki vencer o
  Sistema Mestre (ordem das Potências, nome do Deus Dragão, Hitogami como
  entidade) e tratou as decisões do autor como "divergências". Corrigido com
  o modelo de camadas projeto > obra > RPG (`dev/fidelidade_fonte.md`,
  `test_fidelity.py`).
- 2026-10-03 · desenvolvimento · Quest D da demo pagava 3000 cobres (SM §24:
  10–50). Demo refeita; o engine agora recusa (`QUEST_REWARD`).
- 2026-10-03 · testes · Itens de `rules/economy.json` sem `category`: os
  modificadores regionais de preço nunca se aplicavam. Corrigido (categoria
  em cada item; `test_rules.py` cobre).
- 2026-10-03 · testes · Rank inválido numa operação estourava exceção crua
  no checador de "tutor para Santo+" em vez de virar `BAD_RANK`. Corrigido
  em `engine/apply.py` (`test_world_state.py`).
- 2026-10-03 · testes · `who-knows <evento>` não achava quem testemunhou.
  Corrigido em `engine/knowledge.py` (`test_knowledge.py`).
- 2026-10-03 · testes · Falha no meio do `apply` podia deixar staging sujo
  na mesma instância; `check --turn` não atualizava o cache. Corrigido
  (`apply_turn` descarta em qualquer exceção; `Campaign.write_now`).
