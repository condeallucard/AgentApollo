# Recusas observadas

Ocorrências por comando, inclusive correções de execução e sondas. A classificação causal fica no relatório.

## Comando comandos-A.jsonl:9 · perfil A · ATTITUDE_STALE

`apply don_asura T000139`

a cena do contato fechou sem rever o que a NPC acha do PC (a decisão é da NPC (papel NPC), pela conduta do PC contra a stance e o que ela sabe; sobe 1 (ou cai) com o op set 'edges[to=<pc>].attitude' <nova> e a nova no attitude da linha (rules/social.json#attitude_review)): npc_rei_aldric (atitude neutral; contato em T000137): op append relationships/npc_rei_aldric 'edges[to=pc_don].history' '{"turn": "T000139", "change": 0, "from": "neutral", "attitude": "neutral", "why": "<o que a conduta do PC mostrou>"}'

## Comando comandos-A.jsonl:13 · perfil A · MANA_LOCKED

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

entities/characters/pc_don.json: mana máxima não cresce após a maturação (12 anos) sem traço registrado (SM §18)

## Comando comandos-A.jsonl:13 · perfil A · WORLD_VOICE_NONE

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

linha 13 (event world 'Reconstrução e aquisição durante o primeiro dia do sono, executa…): evento 0: a Voz do Mundo não existe neste mundo (SM §39 erro 20); só anuncia o feito de quem tem o poder que a traz (traço com mechanics.world_voice em actors) (rules/combat.json#outside_powers.world_voice)

## Comando comandos-A.jsonl:14 · perfil A · ASLEEP_ACTS

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

pc_don dorme desde 'festival:E000190' e age, vê ou decide neste turno: acorde-o no lote (op remove pc_don conditions[id=dormindo] --reason "<o que o acordou>") ou tire-o de actors, witnesses e npc_decisions (rules/combat.json#conditions.dormindo)

## Comando comandos-A.jsonl:14 · perfil A · MANA_LOCKED

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

entities/characters/pc_don.json: mana máxima não cresce após a maturação (12 anos) sem traço registrado (SM §18)

## Comando comandos-A.jsonl:18 · perfil A · MANA_LOCKED

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

entities/characters/pc_don.json: mana máxima não cresce após a maturação (12 anos) sem traço registrado (SM §18)

## Comando comandos-A.jsonl:18 · perfil A · REF

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

linha 13 (event world 'Despertar do Festival depois de três dias: corpo de Lorde Demôni…): evento 0: world_voice.heard_by sem ficha: _region_loc_ars

## Comando comandos-A.jsonl:19 · perfil A · RUMOR_NAME

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

linha 37 (rumor 'A Voz do Mundo anunciou o despertar do Don como Lorde Demônio Verdadei…): rumors[0] cita 'Don', outro nome do PC: diga a conta da fama — --as Don (o que o grupo ou o nome fez: names.Don) ou --as Don (o PC pelo nome ou pelo título, como 'o rei dos Don': regions) (rules/social.json#fame.names)

## Comando comandos-A.jsonl:20 · perfil A · FAME_RANGE

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

linha 38 (op inc world/fame regions.loc_ars.renome 8 --reason 'anúncio público no event…): loc_ars.renome=106 fora de 0–100 (SM §28)

## Comando comandos-A.jsonl:21 · perfil A · TURN_EMPTY

`apply don_asura T000141`

turno sem nenhum pedaço, resolução nem narração: quase sempre o lote do `turn add` foi recusado (confira a saída dele); monte de novo ou descarte (`turn discard`)

## Comando comandos-A.jsonl:21 · perfil A · NARRATIVE_MISSING

`apply don_asura T000141`

turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo

## Comando comandos-A.jsonl:29 · perfil A · BOND_STALE

`apply don_asura T000143`

npc_grande_sabio: 4 cenas com o PC desde a última revisão do vínculo (T000097; vínculo 4 (declarado)). Revise neste turno: op append relationships/npc_grande_sabio 'edges[to=pc_don].history' '{"turn": "T000143", "change": 0, "why": "<o que as cenas mostraram>"}' (0 = fica; ±1 com o op inc no bond; rules/social.json#bond_review)

## Comando comandos-C.jsonl:1 · perfil C · PC_SPEECH_INDIRECT

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-c\pieces.txt`

o jogador deu fala ao PC e a prosa não a traz em travessão: o PC diz, em parágrafo próprio (— …), as palavras do jogador, nunca em resumo («ele agradece», «ele faz a piada») (policies/narration.md §1)

## Comando comandos-C.jsonl:6 · perfil C · CONSEQUENCE_LINE

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-c\pieces.txt`

feitiço com custo e a narração sem a linha da mana: ponha «💧 mana 6000 → 5750» no ponto da prosa em que ele sai (policies/narration.md §6.3)

## Comando comandos.jsonl:11 · perfil A · ATTITUDE_STALE

`apply don_asura T000108`

a cena do contato fechou sem rever o que a NPC acha do PC (a decisão é da NPC (papel NPC), pela conduta do PC contra a stance e o que ela sabe; sobe 1 (ou cai) com o op set 'edges[to=<pc>].attitude' <nova> e a nova no attitude da linha (rules/social.json#attitude_review)): npc_cassandra_redbat (atitude hostile; contato em T000099, T000101): op append relationships/npc_cassandra_redbat 'edges[to=pc_don].history' '{"turn": "T000108", "change": 0, "from": "hostile", "attitude": "hostile", "why": "<o que a conduta do PC mostrou>"}'

## Comando comandos.jsonl:11 · perfil A · ATTITUDE_STALE

`apply don_asura T000108`

a cena do contato fechou sem rever o que a NPC acha do PC (a decisão é da NPC (papel NPC), pela conduta do PC contra a stance e o que ela sabe; sobe 1 (ou cai) com o op set 'edges[to=<pc>].attitude' <nova> e a nova no attitude da linha (rules/social.json#attitude_review)): npc_erik_bluewolf (atitude friendly; contato em T000096, T000101): op append relationships/npc_erik_bluewolf 'edges[to=pc_don].history' '{"turn": "T000108", "change": 0, "from": "friendly", "attitude": "friendly", "why": "<o que a conduta do PC mostrou>"}'

## Comando comandos.jsonl:11 · perfil A · ATTITUDE_STALE

`apply don_asura T000108`

a cena do contato fechou sem rever o que a NPC acha do PC (a decisão é da NPC (papel NPC), pela conduta do PC contra a stance e o que ela sabe; sobe 1 (ou cai) com o op set 'edges[to=<pc>].attitude' <nova> e a nova no attitude da linha (rules/social.json#attitude_review)): npc_mila (atitude friendly; contato em T000096, T000099, T000101): op append relationships/npc_mila 'edges[to=pc_don].history' '{"turn": "T000108", "change": 0, "from": "friendly", "attitude": "friendly", "why": "<o que a conduta do PC mostrou>"}'

## Comando comandos.jsonl:11 · perfil A · ATTITUDE_STALE

`apply don_asura T000108`

a cena do contato fechou sem rever o que a NPC acha do PC (a decisão é da NPC (papel NPC), pela conduta do PC contra a stance e o que ela sabe; sobe 1 (ou cai) com o op set 'edges[to=<pc>].attitude' <nova> e a nova no attitude da linha (rules/social.json#attitude_review)): npc_rei_aldric (atitude neutral; contato em T000096, T000097, T000098, T000099, T000100, T000101): op append relationships/npc_rei_aldric 'edges[to=pc_don].history' '{"turn": "T000108", "change": 0, "from": "neutral", "attitude": "neutral", "why": "<o que a conduta do PC mostrou>"}'

## Comando comandos.jsonl:11 · perfil A · ATTITUDE_STALE

`apply don_asura T000108`

a cena do contato fechou sem rever o que a NPC acha do PC (a decisão é da NPC (papel NPC), pela conduta do PC contra a stance e o que ela sabe; sobe 1 (ou cai) com o op set 'edges[to=<pc>].attitude' <nova> e a nova no attitude da linha (rules/social.json#attitude_review)): npc_vivienne_redbat (atitude friendly; contato em T000099, T000100, T000101): op append relationships/npc_vivienne_redbat 'edges[to=pc_don].history' '{"turn": "T000108", "change": 0, "from": "friendly", "attitude": "friendly", "why": "<o que a conduta do PC mostrou>"}'

## Comando comandos.jsonl:36 · perfil A · NPC_UNKNOWN_KNOWLEDGE

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

linha 5 (npc npc_grande_sabio 'Confere o uso posterior da cópia e a separação do lote …): npc_decisions[0]: npc_grande_sabio usou K0576, que não está no conhecimento dele: é de npc_erik_bluewolf (knows)

## Comando comandos.jsonl:36 · perfil A · PC_SPEECH_INDIRECT

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

o jogador deu fala ao PC e a prosa não a traz em travessão: o PC diz, em parágrafo próprio (— …), as palavras do jogador, nunca em resumo («ele agradece», «ele faz a piada») (policies/narration.md §1)

## Comando comandos.jsonl:76 · perfil B · REF

`turn add demo_roa @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-b\pieces.txt`

linha 9 (op set npc_gorm profile.build '"1,35 m, largo, braços grossos de forja e barr…): local inexistente: loc_forja_pedrafunda

## Comando comandos.jsonl:76 · perfil B · REF

`turn add demo_roa @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-b\pieces.txt`

linha 1 (op set pc_rudi profile.background '"Filho de escriba, aprendiz de ferreiro em…): local inexistente: loc_forja_pedrafunda

## Comando comandos.jsonl:76 · perfil B · REF

`turn add demo_roa @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-b\pieces.txt`

cena em local inexistente: loc_forja_pedrafunda

## Comando comandos.jsonl:77 · perfil B · TURN_EMPTY

`apply demo_roa T000006`

turno sem nenhum pedaço, resolução nem narração: quase sempre o lote do `turn add` foi recusado (confira a saída dele); monte de novo ou descarte (`turn discard`)

## Comando comandos.jsonl:99 · perfil B · RACE_NOT_NARRATED

`turn add demo_roa @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-b\pieces.txt`

npc_gorm (Gorm Pedrafunda) aparece pela primeira vez e a prosa não diz a raça: diga-a na narrative (anão, anã, anões, anãs); a linha 💗 é mecânica, não cena (rules/races.json#races.race_anao.aliases)

## Comando comandos.jsonl:135 · perfil A · FESTIVAL_PIECE_MISSING

`turn add don_asura @C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a\pieces.txt`

entities/characters/pc_don.json: o Festival vai acontecer sem: Gula (falta fome). O jogador sabe ANTES de iniciar (na confirmação da intenção, quem o portador ouve diz o que fica para depois e por quê; ele pode esperar a peça), e a condição grava waits: ['Gula (falta fome)'] (rules/combat.json#outside_powers.festival)
