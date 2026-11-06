# Leva 92: poder de outra obra com número (simulação numa cópia da dante_silbern)

## M1. O OOC: os números e o narrative_only

```
$ engine turn add dante_silbern
op set npc_gerard abilities.traits[id=o_milagre].mechanics '{"grows_when_hurt": true, "revives_at_zero": true, "limits": [{"id": "congelar", "condition": "contido", "means": "congelado por inteiro (Hitsugaya, cap. 671)"}, {"id": "prender", "condition": "contido", "means": "preso por algo que ele não rompe"}, {"id": "auswahlen", "kills": true, "only": "pc_dante", "means": "o Auswählen do Rei (cap. 680)"}]}' --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set npc_gerard abilities.traits[id=hoffnung].mechanics '{"wounds_on_touch": "item_espada_gerard", "limits": [{"id": "parar_sem_ferir", "touch": true, "means": "parar a lâmina sem feri-la"}, {"id": "congelar_lamina", "condition": "contido", "means": "a lâmina congelada por inteiro (cap. 671)"}]}' --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set npc_pernida abilities.traits[id=o_progresso].mechanics '{"adapts_to_sources": true, "copies_on_touch": true, "limits": [{"id": "corte_em_camadas", "condition": "contido", "means": "os nervos cortados em camadas cortam o controle (Mayuri)"}]}' --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set npc_gerard abilities.traits[id=luz_quincy].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set npc_gerard abilities.traits[id=a_sombra_do_rei].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set npc_pernida abilities.traits[id=os_nervos].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set npc_pernida abilities.traits[id=luz_quincy].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set npc_pernida abilities.traits[id=a_sombra_do_rei].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set pc_dante abilities.traits[id=mestre_de_todas_as_artes].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set pc_dante abilities.traits[id=avaliacao].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set pc_dante abilities.traits[id=crescimento_acelerado].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set pc_dante abilities.traits[id=grimorio_da_alma].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set pc_dante abilities.traits[id=protecao_do_patrono].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set pc_dante abilities.traits[id=auge_eterno].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
op set pc_dante abilities.traits[id=linguas_desatadas].narrative_only true --reason 'recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número' --by rules
set intent.summary 'Migração do recado nº 27: poder de outra obra com número'
---
✅ 16 pedaço(s) no T000162
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
```

## M2. apply

```
$ engine apply dante_silbern T000162
✅ T000162 aplicado → revisão 160
   arquivos: agent_state/world.json, entities/characters/npc_gerard.json, entities/characters/npc_pernida.json, entities/characters/pc_dante.json, events/S0004.json, scene.json, turns/T000162.json, memory/episodic/S0004.md, campaign.json
```

## M3. validate: os TRAIT_INCOMPLETE da dante somem

```
$ engine validate dante_silbern
✅ campanha válida
⚠️  [UNKNOWN_RACE] raça fora de rules/races.json: race_povos_demonio (entities/characters/npc_vera_casa.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'todo_poderoso' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'mestre_de_todas_as_artes' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'grimorio_da_alma' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'blut_arterie' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coleta_mana_pura' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [FAME_NOT_RECORDED] R0005 sobre o PC chegou a loc_guilda_ars, que não tem linha em world/fame.json#regions: registrar renome/reputação ali (SM §28) (world/fame.json)
⚠️  [FAME_NOT_RECORDED] R0005 sobre o PC chegou a loc_ars, que não tem linha em world/fame.json#regions: registrar renome/reputação ali (SM §28) (world/fame.json)
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; como: a pequena sem pedido não é gatilho de fala: entra pelo ato, na hora em que serve e no meio da cena (sorte e percepção vêm mudas, e o PC percebe; informação, numa fala curta, só o que ela é), nunca no fecho (patron.closing); rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
⚠️  [POINTER_BROKEN] gm/README.md → arquivo não existe (engine rules <assunto> acha onde está) (gm/caderno.md:31)
⚠️  [POINTER_BROKEN] gm/save_and_resume.md → arquivo não existe (engine rules <assunto> acha onde está) (gm/caderno.md:31)
```

## R2a. O golem golpeia Gerard, que apara com Hoffnung

```
$ engine attack dante_silbern --attacker npc_golem_labirinto --target npc_gerard --apara --turn T000163
🗡️ npc_golem_labirinto → npc_gerard: 1d20+17 = 26 vs CA 15 → SUCESSO
⚙️ monstro S: ataque +17, dano 8d10+8 (rules/combat.json#monster_by_rank) · CA 15 de npc_gerard (ficha) · escala: rei vs rei → normal
📐 com sobra: UMA coisa a mais, e a ficção escolhe: mais rápido · mais alvos · mais barato · sem ser visto · mais fundo
🛡️ npc_gerard apara: 1d20+18 = [18] = 36 vs golpe 26 → aparado (margem +10)
⚙️ FOR 30 → +10 · espada rei → +8 (ficha npc_gerard)
⏳ reação de npc_gerard gasta nesta rodada (rules/combat.json#defense.reaction)
🎲 Hoffnung: o golpe de npc_golem_labirinto na lâmina (dano do monstro): 8d10+8 = [10, 1, 2, 7, 9, 2, 9, 8]+8 = 56
🗡️ Hoffnung de npc_gerard: npc_golem_labirinto tocou a lâmina e leva ⌈3/2 × 56⌉ = 84 no próprio corpo (rules/combat.json#outside_powers.wounds_on_touch)
💥 npc_golem_labirinto: PV 454 → 370
```

## R2b. Gerard golpeia o golem: os 75 do T000161 contam (1 degrau) e o que levou agora soma

```
$ engine attack dante_silbern --attacker npc_gerard --target npc_golem_labirinto --weapon espada --turn T000163
🗡️ npc_gerard → npc_golem_labirinto: 1d20+19 = 29 vs CA 22 → SUCESSO
⚙️ FOR 30 → mod +10 (ficha npc_gerard) · espada=rei → +8 (rules/ranks.json#attack_bonus) · dano 1d8 + mod +10 + 11d8 (rei) (rules/combat.json) · O Milagre (M): 1 degrau(s) pelo dano levado no encontro → acerto +1, +3d8 de dano (rules/combat.json#outside_powers.grows_when_hurt) · CA 22 de npc_golem_labirinto (ficha) · escala: rei vs rei → normal
📐 limpo: o que foi pedido, inteiro, sem sobra
⚔️ Santo+ contra Santo+: duelo de elite — fases leitura → abertura → escalada → decisão (rules/combat.json#elite_duel)
🎲 dano espada: 1d8+10 = [4]+10 = 14
🎲 extra espada rei: 11d8 = [4, 3, 2, 3, 7, 1, 1, 3, 1, 7, 3]+0 = 35
🎲 O Milagre (M): 1 degrau(s): 3d8 = [6, 4, 6]+0 = 16
💥 npc_golem_labirinto: PV 370 → 305
```

## T000163: o fecho da rodada

```
$ engine turn add dante_silbern
op set world/encounter.json participants[id=npc_pernida].engaged '["npc_golem_labirinto"]' --reason 'Pernida avança' --by world
op set world/encounter.json participants[id=npc_golem_labirinto].engaged '["npc_gerard", "npc_pernida"]' --reason 'Pernida avança' --by world
set round '{"n": 2, "turns": [{"actor": "npc_golem_labirinto", "did": "golpeia Gerard; Hoffnung devolve o golpe"}, {"actor": "npc_pernida", "did": "avança até o corpo a corpo"}, {"actor": "npc_rolf", "did": "segura a posição"}, {"actor": "npc_frida", "did": "segura a posição"}, {"actor": "npc_gerard", "did": "golpeia o golem com o Milagre"}]}'
set intent.summary 'Rodada 2 contra o golem'
set narrative --from n.txt
menu 'Seguir pelo Elo' 'Ir pela sombra' 'Mandar Gerard recuar' 'Mandar Pernida prender' 'Voltar à panela'
---
✅ 6 pedaço(s) no T000163, somados ao que já estava (refazer: turn reset)
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [NARRATION] ROLLS_AT_END: as 8 linhas 🎲/🔮 ficam todas depois da prosa: cada uma vai no ponto da história em que o dado cai, e a prosa do desfecho vem depois dela (corrija com set narrative antes do apply) (turns/T000163.json)
⚠️  [NARRATION] NO_IDS: expõe: .json, npc_gerard, npc_golem_labirinto (corrija com set narrative antes do apply) (turns/T000163.json)
```

## T000163: apply

```
$ engine apply dante_silbern T000163
✅ T000163 aplicado → revisão 161
   arquivos: agent_state/world.json, entities/characters/npc_golem_labirinto.json, events/S0004.json, scene.json, turns/T000163.json, world/encounter.json, memory/episodic/S0004.md, campaign.json
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

## R3. O golem golpeia Pernida: a fonte fica gravada

```
$ engine attack dante_silbern --attacker npc_golem_labirinto --target npc_pernida --turn T000164
🗡️ npc_golem_labirinto → npc_pernida: 1d20+17 = 18 vs CA 18 → FALHA
⚙️ monstro S: ataque +17, dano 8d10+8 (rules/combat.json#monster_by_rank) · CA 18 de npc_pernida (ficha) · escala: rei vs rei → normal
📐 raspando: o mínimo, e aparece: custou fôlego, posição ou tempo
⚔️ Santo+ contra Santo+: duelo de elite — fases leitura → abertura → escalada → decisão (rules/combat.json#elite_duel)
```

## T000164: o fecho da rodada

```
$ engine turn add dante_silbern
set round '{"n": 3, "turns": [{"actor": "npc_golem_labirinto", "did": "golpeia Pernida"}, {"actor": "npc_pernida", "did": "segura a posição"}, {"actor": "npc_rolf", "did": "segura a posição"}, {"actor": "npc_frida", "did": "segura a posição"}, {"actor": "npc_gerard", "did": "segura a posição"}]}'
set intent.summary 'Rodada 3 contra o golem'
set narrative --from n.txt
menu 'Seguir pelo Elo' 'Ir pela sombra' 'Mandar Gerard recuar' 'Mandar Pernida prender' 'Voltar à panela'
---
✅ 4 pedaço(s) no T000164
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [REWARD_DUE] E000297 (feito A, há 2 dias e 10 turnos) sem recompensa do catálogo no rank: o mundo paga com algo que muda a ficha, não com eco (rules/rewards.json) (events)
⚠️  [NARRATION] NO_IDS: expõe: .json (corrija com set narrative antes do apply) (turns/T000164.json)
⚠️  [NARRATION] REGISTER: registro tensao: 2 parágrafo(s), mínimo 3 (ritmo típico 3–5) (corrija com set narrative antes do apply) (turns/T000164.json)
```

## T000164: apply

```
$ engine apply dante_silbern T000164
✅ T000164 aplicado → revisão 162
   arquivos: agent_state/world.json, events/S0004.json, scene.json, turns/T000164.json, memory/episodic/S0004.md, campaign.json
   ▶ pendente: 🌑 Mundo limpo: escravidão ('present' no config) não aparece há 35 cenas narradas — quem a carrega: fato F0018 «… abastada, uma serviçal adulta está presa por uma dívida impagável; a separação da família e o trabalho co…»; fato F0038 «… ao menos um serviçal adulto preso ao serviço por dívida impagável? → SIM…»; fato F0039 «…Na residência deWalter há servidão por dívida impagável,confirmada emD000060. Um serv…». O tema entra como quadro de fundo (uma frase do que se vê, sem gancho) ou pela vontade de quem o carrega; nunca por cena solta; se não cabe aqui, diga por quê (set theme_skip.slavery "<motivo>"): adia 5 cenas (policies/content.md §2; rules/narration.json#clean_world)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [REWARD_DUE] E000297 (feito A, há 2 dias e 10 turnos) sem recompensa do catálogo no rank: o mundo paga com algo que muda a ficha, não com eco (rules/rewards.json) (events)
```

## R4. O golem golpeia Pernida: a fonte já gravada fere à metade

```
$ engine attack dante_silbern --attacker npc_golem_labirinto --target npc_pernida --turn T000165
🗡️ npc_golem_labirinto → npc_pernida: 1d20+17 = 21 vs CA 18 → SUCESSO
⚙️ monstro S: ataque +17, dano 8d10+8 (rules/combat.json#monster_by_rank) · CA 18 de npc_pernida (ficha) · escala: rei vs rei → normal
📐 limpo: o que foi pedido, inteiro, sem sobra
⚔️ Santo+ contra Santo+: duelo de elite — fases leitura → abertura → escalada → decisão (rules/combat.json#elite_duel)
🎲 dano do monstro: 8d10+8 = [9, 8, 1, 9, 6, 5, 4, 6]+8 = 56
💥 npc_pernida: PV 300 → 244
🧬 O Progresso: npc_golem_labirinto:monstro gravada em npc_pernida; da próxima vez fere à metade
```

## T000165: o fecho da rodada

```
$ engine turn add dante_silbern
set round '{"n": 4, "turns": [{"actor": "npc_golem_labirinto", "did": "golpeia Pernida"}, {"actor": "npc_pernida", "did": "segura a posição"}, {"actor": "npc_rolf", "did": "segura a posição"}, {"actor": "npc_frida", "did": "segura a posição"}, {"actor": "npc_gerard", "did": "segura a posição"}]}'
set intent.summary 'Rodada 4 contra o golem'
set narrative --from n.txt
menu 'Seguir pelo Elo' 'Ir pela sombra' 'Mandar Gerard recuar' 'Mandar Pernida prender' 'Voltar à panela'
---
✅ 4 pedaço(s) no T000165, somados ao que já estava (refazer: turn reset)
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [NARRATION] ROLLS_AT_END: as 2 linhas 🎲/🔮 ficam todas depois da prosa: cada uma vai no ponto da história em que o dado cai, e a prosa do desfecho vem depois dela (corrija com set narrative antes do apply) (turns/T000165.json)
⚠️  [NARRATION] NO_IDS: expõe: .json, npc_golem_labirinto, npc_pernida (corrija com set narrative antes do apply) (turns/T000165.json)
⚠️  [NARRATION] REGISTER: registro tensao: 2 parágrafo(s), mínimo 3 (ritmo típico 3–5) (corrija com set narrative antes do apply) (turns/T000165.json)
```

## T000165: apply

```
$ engine apply dante_silbern T000165
✅ T000165 aplicado → revisão 163
   arquivos: agent_state/world.json, entities/characters/npc_pernida.json, events/S0004.json, scene.json, turns/T000165.json, memory/episodic/S0004.md, campaign.json
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

## L1. Rolf conteria Gerard sem saber o limite

```
$ engine turn add dante_silbern
op append npc_gerard conditions '{"id": "contido", "limit": "npc_gerard:o_milagre:prender"}' --reason 'limite:npc_rolf:o_milagre:prender' --by rules
---
❌ lote recusado; nada gravado no T000166
❌ [LIMIT_UNKNOWN] entities/characters/npc_gerard.json: npc_rolf não sabe o limite npc_gerard:o_milagre:prender. Poder de outra obra não se deduz aqui: o fato vem de ver AQUELE limite funcionar ou de ouvir de quem sabe (knowledge com limit; rules/combat.json#outside_powers.limits)
```

## L2. Gerard conta (told, via o portador): o fato do limite entra

```
$ engine turn add dante_silbern
know npc_rolf 'Preso por algo que ele não rompe, o Milagre para' --source told --via npc_gerard --about npc_gerard --limit npc_gerard:o_milagre:prender
---
✅ 1 pedaço(s) no T000167
   @k0 npc_rolf «Preso por algo que ele não»
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [ROUND_WITHOUT_MENU] rodada sem menu: uma rodada por turno, narrada, e a vez volta ao jogador, mesmo com o PC fora da luta (entrar, ordenar, seguir olhando); nunca resumo de várias (rules/combat.json#round_narration)
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [TURN_SKIPPED] sem a vez de npc_golem_labirinto, npc_pernida, npc_rolf, npc_frida, npc_gerard na rodada: set round '{"n": N, "turns": [{"actor": "<id>", "did": "o que tentou, a reação de quem recebeu"}, …]}', um por vivo da ordem do encounter.json, o inimigo também; 'did' pode ser sem dado ('preso: tenta sair, falha, r4') (rules/combat.json#round_narration)
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
```

## T000167: o fecho da rodada

```
$ engine turn add dante_silbern
set round '{"n": 5, "turns": [{"actor": "npc_golem_labirinto", "did": "segura a posição"}, {"actor": "npc_pernida", "did": "segura a posição"}, {"actor": "npc_rolf", "did": "segura a posição"}, {"actor": "npc_frida", "did": "segura a posição"}, {"actor": "npc_gerard", "did": "ri e conta a Rolf o que o prende"}]}'
set intent.summary 'Rodada 5 contra o golem'
set narrative --from n.txt
menu 'Seguir pelo Elo' 'Ir pela sombra' 'Mandar Gerard recuar' 'Mandar Pernida prender' 'Voltar à panela'
---
✅ 4 pedaço(s) no T000167, somados ao que já estava (refazer: turn reset)
   @k0 npc_rolf «Preso por algo que ele não»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [NARRATION] REGISTER: registro tensao: 1 parágrafo(s), mínimo 3 (ritmo típico 3–5) (corrija com set narrative antes do apply) (turns/T000167.json)
```

## T000167: apply

```
$ engine apply dante_silbern T000167
✅ T000167 aplicado → revisão 164
   arquivos: agent_state/world.json, events/S0004.json, knowledge/npc_rolf.json, scene.json, turns/T000167.json, memory/episodic/S0004.md, campaign.json
   conhecimento: npc_rolf K1227
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

## L3. Com o fato, o limite passa

```
$ engine turn add dante_silbern
op append npc_gerard conditions '{"id": "contido", "limit": "npc_gerard:o_milagre:prender"}' --reason 'limite:npc_rolf:o_milagre:prender' --by rules
---
✅ 1 pedaço(s) no T000168
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [ROUND_WITHOUT_MENU] rodada sem menu: uma rodada por turno, narrada, e a vez volta ao jogador, mesmo com o PC fora da luta (entrar, ordenar, seguir olhando); nunca resumo de várias (rules/combat.json#round_narration)
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [TURN_SKIPPED] sem a vez de npc_golem_labirinto, npc_pernida, npc_rolf, npc_frida, npc_gerard na rodada: set round '{"n": N, "turns": [{"actor": "<id>", "did": "o que tentou, a reação de quem recebeu"}, …]}', um por vivo da ordem do encounter.json, o inimigo também; 'did' pode ser sem dado ('preso: tenta sair, falha, r4') (rules/combat.json#round_narration)
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
```

## Z0. (só na cópia) Gerard a 20 PV

```
$ engine turn add dante_silbern
op set npc_gerard stats.hp.current 20 --reason 'teste da cópia' --by rules
set intent.summary 'teste da cópia'
---
✅ 2 pedaço(s) no T000169
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
```

## Z0. apply

```
$ engine apply dante_silbern T000169
✅ T000169 aplicado → revisão 165
   arquivos: agent_state/world.json, entities/characters/npc_gerard.json, events/S0004.json, scene.json, turns/T000169.json, memory/episodic/S0004.md, campaign.json
```

## Z1. O golem golpeia Gerard: o PV volta ao máximo

```
$ engine attack dante_silbern --attacker npc_golem_labirinto --target npc_gerard --turn T000170
🗡️ npc_golem_labirinto → npc_gerard: 1d20+17 = 31 vs CA 15 → SUCESSO
⚙️ monstro S: ataque +17, dano 8d10+8 (rules/combat.json#monster_by_rank) · CA 15 de npc_gerard (ficha) · escala: rei vs rei → normal
📐 com sobra: UMA coisa a mais, e a ficção escolhe: mais rápido · mais alvos · mais barato · sem ser visto · mais fundo
⚔️ Santo+ contra Santo+: duelo de elite — fases leitura → abertura → escalada → decisão (rules/combat.json#elite_duel)
🎲 dano do monstro: 8d10+8 = [4, 8, 9, 6, 2, 6, 8, 10]+8 = 61
🎲 com sobra: +0.5 dos dados: 4d10 = [5, 9, 9, 5]+0 = 28
💥 npc_gerard: PV 20 → 0
✨ O Milagre (M): PV 0 → 300 — o dano não derruba; o que perdeu se refaz e os degraus ficam (rules/combat.json#outside_powers.revives_at_zero)
```

## T000170: o fecho da rodada

```
$ engine turn add dante_silbern
set round '{"n": 6, "turns": [{"actor": "npc_golem_labirinto", "did": "golpeia Gerard"}, {"actor": "npc_pernida", "did": "segura a posição"}, {"actor": "npc_rolf", "did": "segura a posição"}, {"actor": "npc_frida", "did": "segura a posição"}, {"actor": "npc_gerard", "did": "segura a posição"}]}'
set intent.summary 'Rodada 6 contra o golem'
set narrative --from n.txt
menu 'Seguir pelo Elo' 'Ir pela sombra' 'Mandar Gerard recuar' 'Mandar Pernida prender' 'Voltar à panela'
---
✅ 4 pedaço(s) no T000170, somados ao que já estava (refazer: turn reset)
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [NARRATION] ROLLS_AT_END: as 3 linhas 🎲/🔮 ficam todas depois da prosa: cada uma vai no ponto da história em que o dado cai, e a prosa do desfecho vem depois dela (corrija com set narrative antes do apply) (turns/T000170.json)
⚠️  [NARRATION] NO_IDS: expõe: .json, npc_gerard (corrija com set narrative antes do apply) (turns/T000170.json)
⚠️  [NARRATION] REGISTER: registro tensao: 2 parágrafo(s), mínimo 3 (ritmo típico 3–5) (corrija com set narrative antes do apply) (turns/T000170.json)
```

## T000170: apply

```
$ engine apply dante_silbern T000170
✅ T000170 aplicado → revisão 166
   arquivos: agent_state/world.json, entities/characters/npc_gerard.json, events/S0004.json, scene.json, turns/T000170.json, memory/episodic/S0004.md, campaign.json
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

## Z2. Gerard golpeia: os degraus ficaram

```
$ engine attack dante_silbern --attacker npc_gerard --target npc_golem_labirinto --weapon espada --turn T000171
🗡️ npc_gerard → npc_golem_labirinto: 1d20+20 = 30 vs CA 22 → SUCESSO
⚙️ FOR 30 → mod +10 (ficha npc_gerard) · espada=rei → +8 (rules/ranks.json#attack_bonus) · dano 1d8 + mod +10 + 11d8 (rei) (rules/combat.json) · O Milagre (M): 2 degrau(s) pelo dano levado no encontro → acerto +2, +6d8 de dano (rules/combat.json#outside_powers.grows_when_hurt) · CA 22 de npc_golem_labirinto (ficha) · escala: rei vs rei → normal
📐 limpo: o que foi pedido, inteiro, sem sobra
⚔️ Santo+ contra Santo+: duelo de elite — fases leitura → abertura → escalada → decisão (rules/combat.json#elite_duel)
🎲 dano espada: 1d8+10 = [5]+10 = 15
🎲 extra espada rei: 11d8 = [5, 5, 6, 6, 1, 6, 8, 5, 5, 6, 1]+0 = 54
🎲 O Milagre (M): 2 degrau(s): 6d8 = [3, 5, 2, 2, 6, 2]+0 = 20
💥 npc_golem_labirinto: PV 305 → 216
```
