# Leva 89: chefe em rodadas (simulação numa cópia da dante_silbern)

## A1. Escala contra um A sem ficha (fauna ou chefe?)

```
$ engine scale dante_silbern --actor pc_dante --rank-of espada --vs-rank A
⚖️ escala: pc_dante (espada imperial, rank da ficha) vs oponente (santo) → 2+ ranks acima: narrativo, sem combate estruturado nem dado; fauna e capanga caem de passagem; chefe, guardião ou nomeado vai em rodadas com menu (--chefe; #scale_resolution.boss_rounds) (rules/ranks.json#scale_resolution; sem dado)
```

## A2. Mesmo alvo, guardião: --chefe

```
$ engine scale dante_silbern --actor pc_dante --rank-of espada --vs-rank A --chefe
⚖️ escala: pc_dante (espada imperial, rank da ficha) vs oponente (santo) → 2+ ranks acima, chefe ou nomeado: narrativo EM RODADAS, um turno por rodada com menu, sem dado; o alvo não fere quem está 2+ acima e age a cada rodada com tática própria: na primeira, ela o tira do golpe (nunca aguentá-lo); da segunda em diante o menu traz o golpe que fecha (rules/ranks.json#scale_resolution.boss_rounds) (rules/ranks.json#scale_resolution; sem dado)
```

## B1. Rodada 1: criar a guardiã

```
$ engine turn add dante_silbern
op create npc_manticora_sim --from boss.json --by world
set scene.present pc_dante,npc_aden,npc_frida,npc_helga_guilda,npc_rolf,npc_manticora_sim
---
✅ 2 pedaço(s) no T000153
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, tarde · 📅 Gerard e Pernida voltam à guilda de Ars com as casas para alugar que acharem na cidade, preço e condições, para contar a Dante; nada assinado sem o que eles decidirem (hoje, noite)
```

## B2. Rodada 1: o golpe (attack; a ficha do Dante não tem espada no inventário, então desarmado)

```
$ engine attack dante_silbern --attacker pc_dante --target npc_manticora_sim --weapon desarmado --turn T000153
🗡️ pc_dante → npc_manticora_sim: SUCESSO AUTOMÁTICO (escala)
⚙️ FOR 24 +6 efetivo → mod +10 (ficha pc_dante) · espada=imperial → +10 (rules/ranks.json#attack_bonus) · dano 1 + mod +10 (rules/combat.json) · CA 19 de npc_manticora_sim (ficha) · escala: imperial vs santo → auto_success
📐 com sobra: UMA coisa a mais, e a ficção escolhe: mais rápido · mais alvos · mais barato · sem ser visto · mais fundo · a sério: escala de região: exército nacional varrido, vale remodelado
🔁 2+ ranks acima, chefe ou nomeado: narrativo EM RODADAS, um turno por rodada com menu, sem dado; o alvo não fere quem está 2+ acima e age a cada rodada com tática própria: na primeira, ela o tira do golpe (nunca aguentá-lo); da segunda em diante o menu traz o golpe que fecha (rules/ranks.json#scale_resolution.boss_rounds)
🎲 dano fixo desarmado: 12 (com sobra: base +0.5) (rules/combat.json#weapon_damage)
💥 npc_manticora_sim: PV 280 → 268
```

## B3. Rodada 1: lote e narração

```
$ engine turn add dante_silbern
op inc npc_manticora_sim stats.hp.current -60 --reason 'escala: golpe imperial que chega e deixa marca; o voo a tira do resto' --by rules
event combat 'Dante corta o flanco da mantícora guardiã; ela foge para a abóbada e crava espinhos perto dele' --importance 4 --actors pc_dante,npc_manticora_sim
set time.advance_minutes 1
set intent.summary 'Rodada 1 contra a guardiã do segundo andar'
set resolution 'Escala: espada imperial contra A, chefe (monster.boss) = rodadas, sem dado (ranks.json#scale_resolution.boss_rounds). O golpe chega e abre o flanco; a tática dela (voo à abóbada, espinhos) a tira do resto.'
set scene.situation 'A mantícora ferida está na abóbada, entre as estalactites, junto a um ninho com uma cria'
set narrative --from r1.txt
menu 'Saltar atrás dela até a abóbada e cortar a asa' 'Derrubar as estalactites com Terra e trazê-la ao chão' 'Esperar o próximo mergulho e cortar na descida' 'Mirar o ninho para forçá-la a descer' 'Chamar a atenção dela e afastá-la da saída'
---
✅ 8 pedaço(s) no T000153, somados ao que já estava (refazer: turn reset)
   @0 combat «Dante corta o flanco da mantícora»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, tarde · 📅 Gerard e Pernida voltam à guilda de Ars com as casas para alugar que acharem na cidade, preço e condições, para contar a Dante; nada assinado sem o que eles decidirem (hoje, noite)
```

## B4. Rodada 1: apply

```
$ engine apply dante_silbern T000153
✅ T000153 aplicado → revisão 151
   arquivos: agent_state/world.json, entities/characters/npc_manticora_sim.json, events/S0004.json, knowledge/npc_manticora_sim.json, knowledge/pc_dante.json, scene.json, turns/T000153.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   eventos: E000306
   conhecimento: pc_dante K1131 · npc_manticora_sim K1132
```

## C1. Rodada 2: o golpe que fecha

```
$ engine attack dante_silbern --attacker pc_dante --target npc_manticora_sim --weapon desarmado --turn T000154
🗡️ pc_dante → npc_manticora_sim: SUCESSO AUTOMÁTICO (escala)
⚙️ FOR 24 +6 efetivo → mod +10 (ficha pc_dante) · espada=imperial → +10 (rules/ranks.json#attack_bonus) · dano 1 + mod +10 (rules/combat.json) · CA 19 de npc_manticora_sim (ficha) · escala: imperial vs santo → auto_success
📐 com sobra: UMA coisa a mais, e a ficção escolhe: mais rápido · mais alvos · mais barato · sem ser visto · mais fundo · a sério: escala de região: exército nacional varrido, vale remodelado
🔁 2+ ranks acima, chefe ou nomeado: narrativo EM RODADAS, um turno por rodada com menu, sem dado; o alvo não fere quem está 2+ acima e age a cada rodada com tática própria: na primeira, ela o tira do golpe (nunca aguentá-lo); da segunda em diante o menu traz o golpe que fecha (rules/ranks.json#scale_resolution.boss_rounds)
🎲 dano fixo desarmado: 12 (com sobra: base +0.5) (rules/combat.json#weapon_damage)
💥 npc_manticora_sim: PV 208 → 196
```

## C2. Rodada 2: lote, narração e apply

```
$ engine turn add dante_silbern
op set npc_manticora_sim stats.hp.current 0 --reason 'escala: o golpe que fecha, escolhido pelo jogador' --by rules
op set npc_manticora_sim status dead --reason 'morta por Dante na rodada 2' --by rules
event combat 'Dante derruba as estalactites com Terra e mata a mantícora guardiã na queda' --importance 6 --actors pc_dante,npc_manticora_sim
set time.advance_minutes 1
set intent.summary 'Rodada 2: a escolha do jogador fecha a luta'
set resolution 'Escala: chefe em rodadas; o jogador escolheu o golpe que fecha (opção 2).'
set scene.situation 'A guardiã está morta no chão da câmara; a cria guincha no ninho da abóbada'
set narrative --from r2.txt
menu 'Subir até o ninho e ver a cria' 'Revistar os restos do grupo que desceu antes' 'Cortar os espinhos e a cauda como prova para a guilda' 'Descansar um instante e checar a câmara' 'Voltar à escada e avisar Rolf e Frida'
---
✅ 9 pedaço(s) no T000154, somados ao que já estava (refazer: turn reset)
   @0 combat «Dante derruba as estalactites com Terra»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, tarde · 📅 Gerard e Pernida voltam à guilda de Ars com as casas para alugar que acharem na cidade, preço e condições, para contar a Dante; nada assinado sem o que eles decidirem (hoje, noite)
```

## C3. Rodada 2: apply

```
$ engine apply dante_silbern T000154
✅ T000154 aplicado → revisão 152
   arquivos: agent_state/world.json, entities/characters/npc_manticora_sim.json, events/S0004.json, knowledge/npc_manticora_sim.json, knowledge/pc_dante.json, scene.json, turns/T000154.json, world/clock.json, memory/chronicle.md, memory/episodic/S0004.md, campaign.json
   eventos: E000307
   conhecimento: pc_dante K1133 · npc_manticora_sim K1134
```

## D1. Local novo só com tipo + cidade (LOC_GENERIC_NAME)

```
$ engine turn add dante_silbern
op create loc_taverna_sim --from loc.json --by world
set intent.summary 'Rolf mostra uma taverna perto da guilda'
set time.advance_minutes 10
set narrative --from r3.txt
menu 'Entrar' 'Seguir para a guilda' 'Perguntar o nome da casa' 'Pagar uma rodada a Rolf' 'Olhar a rua'
---
✅ 5 pedaço(s) no T000155
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, tarde · 📅 Gerard e Pernida voltam à guilda de Ars com as casas para alugar que acharem na cidade, preço e condições, para contar a Dante; nada assinado sem o que eles decidirem (hoje, noite)
⚠️  [LOC_GENERIC_NAME] loc_taverna_sim: "Taverna de Ars" é só taverna + o lugar: soa como o único da cidade. Dê um nome próprio, como o do dono ou uma marca da fachada (Lanterna Vermelha, Taverna do Candeeiro): set name (rules/narration.json#place_names) (world/locations/loc_taverna_sim.json)
```

## D2. O Mestre dá o nome próprio no mesmo lote: o aviso some

```
$ engine turn add dante_silbern
op set loc_taverna_sim name 'Taverna do Javali' --by world
---
✅ 1 pedaço(s) no T000155, somados ao que já estava (refazer: turn reset)
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, tarde · 📅 Gerard e Pernida voltam à guilda de Ars com as casas para alugar que acharem na cidade, preço e condições, para contar a Dante; nada assinado sem o que eles decidirem (hoje, noite)
```

## D3. apply

```
$ engine apply dante_silbern T000155
✅ T000155 aplicado → revisão 153
   arquivos: agent_state/world.json, events/S0004.json, scene.json, turns/T000155.json, world/clock.json, world/locations/loc_taverna_sim.json, memory/episodic/S0004.md, campaign.json
   ▶ pendente: Mundo vivo: 3 turnos de cena sem iniciativa de NPC (limite 3) — um NPC age por conta própria no próximo turno, na altitude da cena e pela trajectory dele: quem está presente conta (puxa o assunto, convida, pede, declara-se); quem está fora avança o próprio plano, longe do PC, e a notícia chega por um vetor (skill rpg-npc-act, 'initiative': true; policies/npc_conduct.md, 'NPC de vínculo'). Último NPC que decidiu sem a marca: npc_albrecht_guilda (T000152): se ele puxou o assunto ou pediu algo, era iniciativa
```
