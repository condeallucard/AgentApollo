# Leva 99 — simulação numa cópia da dante (2026-11-07)

Engine do worktree `leva99`; cópia de `campaigns/dante_silbern` no T000185 (o ninho aberto, rodada 2).
Script: `RPG_ROOT=<worktree> python3 -X utf8 dev/playtest/leva99/sim99.py <cópia>`. Saída inteira:

```text
## 1. O Milagre do Gerard no ninho
dano levado no encontro: 114 (PV máx 300) → 1 degrau(s)
(no engine antigo: 268 = 75 + 79 do golem no T000161/T000163 + 114 da menor no T000185 → 3 degraus)

## 2. O Qual Kreis em duas wyverns, por attack --cast
$ engine cast --caster pc_dante --discipline heranca --rank rei --chant nome --forma 'pilares de mana pura viram arcos em volta da crista e do ferrão e disparam de todos os lados' --turn T000186
✨ pilares de mana pura viram arcos em volta da crista e do ferrão e disparam de todos os lados · heranca rei · canto de amplificação (nome) → custo 125 mana (3835→3710) · rank efetivo rei · dano 12d8
⚙️ heranca=imperial (ficha pc_dante) · custo 250 (rules/ranks.json#mana_cost[rei]) × sobrecarga 1 = 250 · coleta_mana_pura: custo herdado 250 × 0.5 → 125 (rules/origins.json#heritage.cost_reduction) · efeito: sobrecarga efetiva ×1 → rank efetivo rei, potência ×1.1 (rules/magic.json); escala pelo rank da ficha (imperial), o efetivo só no choque de potência pura: scale --potencia rei (rules/ranks.json#scale_resolution.potency) · dano 12d8 (rules/ranks.json#spell_damage[rei]) × 1.1 — no alvo que tem CA: attack --cast <id> --target <alvo> --turn (acerto, folga, potência e PV)
⚠️  [MANA] canto nome escolhido: o tipo é pedido do jogador (sem pedido, vale o pleno); o texto do canto é fala do PC, só o que ele escreveu (policies/narration.md §1)
$ engine attack --attacker pc_dante --target npc_wyvern_crista --cast c1 --turn T000186
🎲 CON 1d20+20 (vantagem) = [5, 19]→19+20 = 39 vs CD 22 → SUCESSO (margem +17) · com sobra
⚙️ CON 26 +4 todo_poderoso → mod +10 (ficha pc_dante) · rank heranca=imperial → +10 (ficha; rules/ranks.json#attack_bonus) · CD 22 = CA de npc_wyvern_crista (ficha) · escala: imperial vs rei → advantage (rules/ranks.json#scale_resolution)
📐 com sobra: UMA coisa a mais, e a ficção escolhe: mais rápido · mais alvos · mais barato · sem ser visto · mais fundo · por onde: a folga sai pelo que se testou: perícia social e presença mexem em gente, no cálculo e no ato de quem reage, dentro do que já fazia (entrega o que não foi pedido, abre a porta, diz o nome); o corpo mexe no mundo físico; vento, chão e luz só mudam por poder (magia, herança, técnica)
🎲 dano de c1 (pilares de mana pura viram arcos em volta da crista e do ferrão e disparam de todos os lados): 12d8 = [5, 4, 4, 5, 1, 2, 7, 6, 5, 6, 7, 5]+0 = 57
🎲 com sobra: +0.5 dos dados: 6d8 = [2, 1, 2, 8, 6, 8]+0 = 27
✨ potência ×11/10: 84 → 93 (para cima; rules/magic.json#speaking)
💥 npc_wyvern_crista: PV 462 → 369
$ engine attack --attacker pc_dante --target npc_wyvern_ferrao --cast c1 --turn T000186
🎲 CON 1d20+20 (vantagem) = [2, 15]→15+20 = 35 vs CD 22 → SUCESSO (margem +13) · com sobra
⚙️ CON 26 +4 todo_poderoso → mod +10 (ficha pc_dante) · rank heranca=imperial → +10 (ficha; rules/ranks.json#attack_bonus) · CD 22 = CA de npc_wyvern_ferrao (ficha) · escala: imperial vs rei → advantage (rules/ranks.json#scale_resolution)
📐 com sobra: UMA coisa a mais, e a ficção escolhe: mais rápido · mais alvos · mais barato · sem ser visto · mais fundo · por onde: a folga sai pelo que se testou: perícia social e presença mexem em gente, no cálculo e no ato de quem reage, dentro do que já fazia (entrega o que não foi pedido, abre a porta, diz o nome); o corpo mexe no mundo físico; vento, chão e luz só mudam por poder (magia, herança, técnica)
🎲 dano de c1 (pilares de mana pura viram arcos em volta da crista e do ferrão e disparam de todos os lados): 12d8 = [3, 1, 2, 7, 8, 5, 8, 8, 2, 8, 7, 7]+0 = 66
🎲 com sobra: +0.5 dos dados: 6d8 = [4, 1, 5, 7, 5, 7]+0 = 29
✨ potência ×11/10: 95 → 105 (para cima; rules/magic.json#speaking)
💥 npc_wyvern_ferrao: PV 314 → 209
$ engine attack --attacker pc_dante --target npc_wyvern_crista --cast c1 --turn T000186
❌ [CAST_TARGET_REPEAT] c1 já atacou npc_wyvern_crista neste turno: cada alvo uma vez por conjuração
   op: inc pc_dante stats.mana.current -125 (reason cast:c1)
   op: inc npc_wyvern_crista stats.hp.current -93 (reason roll:r2+r3*11/10)
   op: inc npc_wyvern_ferrao stats.hp.current -105 (reason roll:r5+r6*11/10)
✅ T000186: recusas além da rodada narrada: nenhuma (faltam só: ['NARRATIVE_MISSING', 'ROUND_WITHOUT_MENU', 'TURN_SKIPPED'])

## 3. Dano rolado à mão sem --why, e o conserto
roll 6d8 sem --why → r1 = 26
❌ T000187: recusas além da rodada narrada: ['ROLL_DAMAGE_UNSOURCED'] (faltam só: ['NARRATIVE_MISSING', 'ROUND_WITHOUT_MENU', 'TURN_SKIPPED'])
   [ROLL_DAMAGE_UNSOURCED] state_changes[0]: dano de PV por r1, dado sem ficha, regra nem --why: a fórmula do dano sai da ficha ou da tabela (attack; feitiço: attack --cast c<n>), ou o roll leva --why com a fonte; rolagem já feita: turn add why <id> "<fonte>" (dante T000128: 12d8+10 inv
turn add why r1 … → why_late=True, why='disciplina terra de Pernida, rank rei: 6d8 (exemplo da simulação)'
✅ T000187: recusas além da rodada narrada: nenhuma (faltam só: ['NARRATIVE_MISSING', 'ROUND_WITHOUT_MENU', 'TURN_SKIPPED'])

## 4. O ninho fecha e o encontro seguinte abre
✅ T000188: o ninho fecha
abrir campo a campo:
❌ T000189: recusas além da rodada narrada: ['ENCOUNTER_PIECEWISE'] (faltam só: ['NARRATIVE_MISSING'])
   [ENCOUNTER_PIECEWISE] world/encounter.json: o encontro fechado reabre campo a campo; o novo abre inteiro, create world/encounter.json com id, active, participants, order… (troca o fechado; skill rpg-combat)
abrir inteiro (create):
✅ T000190: recusas além da rodada narrada: nenhuma (faltam só: ['NARRATIVE_MISSING'])
```

Leitura:
- O Milagre do Gerard conta do T000183 (o ninho, aberto campo a campo antes da leva): 114 de dano, 1 degrau. O engine antigo
  andava até o golem do T000161 e dava 3 degraus (na mesa saíram 2, só com o T000161/T000163).
- O Qual Kreis por `attack --cast c1`: o acerto é o mesmo `check` que o Mestre fez à mão (CON +10, herança imperial +10,
  vantagem pela escala), o dano é o 12d8 do cast com a folga (+6d8 com sobra) e o ×1.1 do canto do nome para cima, e o PV
  entra com `roll:<ids>*11/10`. A mana sai uma vez; o mesmo alvo duas vezes é recusado.
- O dano rolado sem `--why` segue recusado (`ROLL_DAMAGE_UNSOURCED`), agora com o caminho na mensagem; `turn add why r1 …`
  preenche a fonte (marca `why_late`) e o turno passa sem rolar de novo.
- Fechado o ninho, abrir o encontro seguinte campo a campo é recusado (`ENCOUNTER_PIECEWISE`); o `create` troca o fechado
  inteiro, sem o `result` velho de duelo que o arquivo da dante ainda carrega.
