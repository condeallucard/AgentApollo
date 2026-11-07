# Leva 103 (recado nº 34) — simulação numa cópia da dante (2026-11-07)

Engine do worktree `leva103`; cópia de `campaigns/dante_silbern` no T000191 (menu em aberto, cena na guilda de Ars).
Script: `RPG_ROOT=<worktree> python3 -X utf8 dev/playtest/leva103/sim103.py <cópia>`. Saída inteira:

```text
## 0. O gesto vai à assinatura (o item 3 do OOC, num turno meta)
✅ T000192 aplicado; avisos: []

## 1. O T000189 de novo, com o mesmo player_input
   cast sem --power:
   ❌ [HERITAGE_AMBIGUOUS] heranca tem 22 poderes herdados: diga qual com --power "<nome>" (magic.json#speaking.power; 'O Todo-Poderoso', 'Coleta de Mana Pura', 'Schrift', 'Fragmento', 'Auswählen', 'Schatten', 'Blut Vene', 'Blut Arterie', 'Blut Vene Anhaben', 'Kirchenlied: Sankt Zwinger', 'Sankt Altar', 'Heilig Pfeil', 'Sankt Bogen', 'Espada Larga de Reishi', 'Qual Kreis', 'Solidificação', 'Heizen', '
   cast com --power "Sankt Bogen":
   ✨ um arco de luz do tamanho de uma cidade acima das nuvens; dez flechas de cristal serrilhado descem (simulação) · heranca imperial · canto de amplificação (curto) → custo 300 mana (3345→3045) · rank efetivo imperial
   ⚙️ heranca=imperial (ficha pc_dante) · custo 600 (rules/ranks.json#mana_cost[imperial]) × sobrecarga 1 = 600 · coleta_mana_pura: custo herdado 600 × 0.5 → 300 (rules/origins.json#heritage.cost_reduction) · efeito: sobrecarga efetiva ×1 → rank efetivo imperial, potência ×1.5 (rules/magic.json)
   🎨 Sankt Bogen: arco do tamanho de uma cidade acima das nuvens · azul-ciano e branco; flecha de cristal serrilhado · zumbido agudo → estrondo, rugido de queda → corte mudo, sino · grita o nome; cai calmo ao lado da flecha
   ⚠️  [MANA] canto curto escolhido: o tipo é pedido do jogador (sem pedido, vale o pleno); o texto do canto é fala do PC, só o que ele escreveu (policies/narration.md §1)
   a prosa sem o grito (o nome só no 💧 e no menu "1. Sankt Bogen de novo" não conta):
❌ [POWER_NAME_UNSAID] casts[0]: o gesto diz o nome ('grita o nome; cai calmo ao lado da flecha'), e 'Sankt Bogen' não sai na boca de quem conjura: o nome só nas linhas de procedência ou no menu não conta ("— Sankt Bogen!"; rules/magic.json#speaking.name_said)
   com "— Sankt Bogen!" depois do verso:
✅ T000193 aplicado; avisos: ['REWARD_DUE']
   evento E000375: testemunhas ['npc_gerard', 'npc_pernida', 'npc_rolf', 'npc_aden', 'npc_albrecht_guilda', 'npc_helga_guilda']
   registro do cast: heritage_power='Sankt Bogen', canto curto

## 2. A Cura com o Kirchenlied: Extra Healing (magia comum): o coro continua só do Dante
   ✨ luz azul-branca na própria palma, o arranhão fecha · cura iniciante · canto de amplificação (pleno) — anuncia; interrompível: CON CD 10 + dano → custo 5 mana (3045→3040) · rank efetivo iniciante · cura: cortes, contusões, ferimentos superficiais
   ⚙️ cura=rei (ficha pc_dante) · custo 5 (rules/ranks.json#mana_cost[iniciante]) × sobrecarga 1 = 5 · efeito: sobrecarga efetiva ×3 → rank efetivo iniciante, potência ×2.5 (rules/magic.json); escala pelo rank da ficha (rei), o efetivo só no choque de potência pura: scale --potencia iniciante (rules/ranks.json#scale_resolution.potency) · cura iniciante: cortes, contusões, ferimentos superficiais (rul
✅ T000194 aplicado; avisos: []

## 3. O Schatten com o verso de sempre: sem recusa
   ✨ Schatten: da sombra do pátio à sombra da escada · heranca santo · canto de amplificação (pleno) — anuncia; interrompível: CON CD 10 + dano → custo 50 mana (3040→2990) · rank efetivo santo · dano 8d8
   ⚙️ heranca=imperial (ficha pc_dante) · custo 100 (rules/ranks.json#mana_cost[santo]) × sobrecarga 1 = 100 · coleta_mana_pura: custo herdado 100 × 0.5 → 50 (rules/origins.json#heritage.cost_reduction) · efeito: sobrecarga efetiva ×3 → rank efetivo santo, potência ×2.5 (rules/magic.json); escala pelo rank da ficha (imperial), o efetivo só no choque de potência pura: scale --potencia santo (rules/ran
✅ T000195 aplicado; avisos: []

## 4. O Qual Kreis em canto nome (o T000186): sem o nome na boca recusa; com ele passa
   ✨ pilares de mana pura estalam como relâmpago em círculo em volta do alvo de treino (simulação) · heranca rei · canto de amplificação (nome) → custo 125 mana (2990→2865) · rank efetivo rei · dano 12d8
   ⚙️ heranca=imperial (ficha pc_dante) · custo 250 (rules/ranks.json#mana_cost[rei]) × sobrecarga 1 = 250 · coleta_mana_pura: custo herdado 250 × 0.5 → 125 (rules/origins.json#heritage.cost_reduction) · efeito: sobrecarga efetiva ×1 → rank efetivo rei, potência ×1.1 (rules/magic.json); escala pelo rank da ficha (imperial), o efetivo só no choque de potência pura: scale --potencia rei (rules/ranks.js
   🎨 Qual Kreis: pilares em círculo no alvo; flechas de todos os lados · azul elétrico, como relâmpago · crepitar de raio → rajada em cascata → entulho caindo
   ⚠️  [MANA] canto nome escolhido: o tipo é pedido do jogador (sem pedido, vale o pleno); o texto do canto é fala do PC, só o que ele escreveu (policies/narration.md §1)
❌ [POWER_NAME_UNSAID] casts[0]: o canto é o nome, e 'Qual Kreis' não sai na boca de quem conjura: o nome só nas linhas de procedência ou no menu não conta ("— Qual Kreis!"; rules/magic.json#speaking.name_said)
✅ T000196 aplicado; avisos: ['REWARD_DUE']
```

## Replay do POWER_NAME_UNSAID na dante (medida do Passo 2)

O cast de antes não gravava o poder (0 de 18 casts de herança com `heritage_power`); o poder de cada um foi inferido
pela forma e o gesto do OOC aplicado à ficha em memória:

- 18 casts de herança: 14 Schatten (2 silenciosos, 12 em canto pleno com verso), 2 Qual Kreis em canto nome (T000185,
  T000186), 1 Sankt Bogen em canto curto (T000189), 1 Solidificação em canto nome (T000191);
- **2 recusas, 0 falso positivo:** T000186 (Qual Kreis só no 💧 e no menu) e T000189 (Sankt Bogen só no 💧);
- passam: T000185 ("— Qual Kreis."), T000191 ("— Solidificação.") e os 14 Schatten (sem gesto que diga o nome);
- klein: 0 (29 casts em terra, barreira, cura e vento, nenhum com --power, nenhum canto nome).

A conta do recado (3 de 4) contava o T000191, mas a prosa dele tem "— Solidificação." numa linha própria: são 2 de 4.
