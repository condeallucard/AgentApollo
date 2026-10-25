# Simulação jogada da leva 39 (cópias da klein_caelwyn e da dante_silverhawk)

## klein_caelwyn — o jogador escolhe a opção 1

> 1. Pegar um doce de mel do prato e ir com o pajem agora: "Vamos. Você come no caminho? Não? Então eu como os dois."

### turn new (só a primeira linha)

```
📝 T000227 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva39\campaigns\klein_caelwyn\turns\T000227.json
```

### check de Osric lendo o pajem, com Klein no quarto (o 👁️ é o achado do T000142)

```
🎲 CON 1d20+1 = [3]+1 = 4 vs CD 9 → FALHA (margem -5)
⚙️ Intuição → CON (rules/checks.json#skills) · CON 12 → mod +1 (ficha npc_osric) · CD 9 = passiva de quem resiste: comum 9 (rules/checks.json#forms)
📏 CON 12: gente comum (rules/attributes.json: narrar no piso)
👁️ pc_klein está na cena: pode ler o mesmo, se o jogador quiser (pergunte ou ponha no menu; rules/checks.json#shared_reading)
```

### turn add, primeiro lote sem a narração (pendente, não recusado; o SCH sai por extenso)

```
✅ 7 pedaço(s) no T000227
   @0 social «Klein aceita o chamado do conde»
   SCH0020 → dia 20 da primavera, manhã «Ulrich espera de Klein o relato»
⏳ pendente (já estava no turno): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
```

### apply antes da narração (o caso do T000145: agora não sela)

```
❌ turno recusado; nada foi gravado
❌ [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
```

### turn add com a narração (a auditoria roda antes do selo)

```
✅ 1 pedaço(s) no T000227
   @0 social «Klein aceita o chamado do conde»
   SCH0020 → dia 20 da primavera, manhã «Ulrich espera de Klein o relato»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### apply

```
✅ T000227 aplicado → revisão 222
   arquivos: agent_state/world.json, events/S0009.json, knowledge/npc_osric.json, knowledge/pc_klein.json, scene.json, turns/T000227.json, world/clock.json, memory/episodic/S0009.md, campaign.json
   eventos: E000349
   conhecimento: npc_osric K1376 · pc_klein K1377
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

**Narração gravada:**

📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada

Klein pega dois doces de mel pelo guardanapo, um em cada mão, e passa pelo pajem na porta.

— Vamos. — Ele ergue um dos doces na direção do menino. — Você come no caminho?

O pajem faz que não com a cabeça, as mãos coladas na costura da libré.

— Não? — Klein morde o primeiro. — Então eu como os dois.

No patamar, Osric não sai do lugar. Os olhos dele vão do rosto do menino às mãos, e das mãos à porta.
🎲 CON 1d20+1 = [3]+1 = 4 vs CD 9 → FALHA (margem -5)
⚙️ Intuição → CON (rules/checks.json#skills) · CON 12 → mod +1 (ficha npc_osric) · CD 9 = passiva de quem resiste: comum 9 (rules/checks.json#forms)
Osric deixa passar. O que viu, guarda para si: o menino tem pressa demais para quem só leva um recado.

Na escada de serviço o pajem fala baixo, olhando os degraus: o conde também quer ouvir, no dia 20 de manhã, o que a revista da porta norte mostrou. Lá embaixo, o pátio ainda está cinza, e o portão, entreaberto do jeito que o menino deixou.

1. Descer comendo os dois doces, e no portão perguntar ao pajem se o conde dormiu esta noite.
2. Ler o pajem com os Seis Olhos antes de sair, como Osric está fazendo.
3. A Osric, da porta: "Se perguntarem, fui ver o nascer do sol. É verdade: vou ver no caminho."
4. Ir pelo telhado até a porta norte, deixando o pajem seguir pela rua.
5. Pedir ao pajem que repita o recado palavra por palavra, devagar.
6. Outra ação (descreva)

### validate klein

```
✅ campanha válida
⚠️  [REWARD_DUE] E000301 (feito B, há 3 dias e 33 turnos) sem recompensa do catálogo no rank: o mundo paga com algo que muda a ficha, não com eco (rules/rewards.json) (events)
```

## dante_silverhawk — viagem de volta ao Solar com a coluna (o caso do T000123–T000129)

> 6. Voltar ao Solar com a coluna do pai, Otto, Mila e Bastien junto; nas paradas, Otto treina vento e Mila barreira.

### turn new (só a primeira linha)

```
📝 T000149 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva39\campaigns\dante_silverhawk\turns\T000149.json
```

### turn add (o GM esqueceu o rótulo e a situação da cena: SCENE_STALE antes do apply)

```
✅ 5 pedaço(s) no T000149
   @0 travel «A coluna Silverhawk volta de Wishiru»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 23 da primavera de K450, entardecer · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Mestre Ivo (npc_ivo, 45 anos) · cumprido · quer: Escrever ao castelão só o que viu; Servir a Clara · ⏳ sem prazo
      lembra: K0859 Volta de noite ao solar com os dois presos encapuzados; Greta no portão com a lanterna, sem palavra; Isolde na escada com a vela; Hugo manda… · K1094 Ao anoitecer do dia 18 a Casa Silverhawk chega ao castelo dos Eurus em Wishiru e ceia à mesa do castelão; Edric fala só de negócio, Hugo de …
   entre eles: Mila → Mestre Ivo (neutral, 1): quer Que ele não veja o treino nem o que o branco esconde
⚠️  [SCENE_STALE] o dia virou neste turno e a cena segue sem scene.time_label nem scene.situation novo: regrave com set (o recap e a retomada partem dela)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [TIME_LABEL_CLOCK] a cena diz uma hora e o relógio outra ('meio-dia' pede 11h–13h, relógio às 17:50; cabe: tarde, entardecer, pôr do sol): avance o relógio com 'time' no turno que consumiu as horas (persistir antes de narrar) (scene.json)
```

### turn add (o GM regrava a cena)

```
✅ 2 pedaço(s) no T000149
   @0 travel «A coluna Silverhawk volta de Wishiru»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 23 da primavera de K450, entardecer · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Mestre Ivo (npc_ivo, 45 anos) · cumprido · quer: Escrever ao castelão só o que viu; Servir a Clara · ⏳ sem prazo
      lembra: K0859 Volta de noite ao solar com os dois presos encapuzados; Greta no portão com a lanterna, sem palavra; Isolde na escada com a vela; Hugo manda… · K1094 Ao anoitecer do dia 18 a Casa Silverhawk chega ao castelo dos Eurus em Wishiru e ceia à mesa do castelão; Edric fala só de negócio, Hugo de …
   entre eles: Mila → Mestre Ivo (neutral, 1): quer Que ele não veja o treino nem o que o branco esconde
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### apply (um tick só para os quatro dias)

```
✅ T000149 aplicado → revisão 145
   arquivos: agent_state/npc_bastien.json, agent_state/npc_edric.json, agent_state/npc_hugo.json, agent_state/npc_ivo.json, agent_state/npc_mila.json, agent_state/npc_otto.json, agent_state/world.json, entities/characters/npc_bastien.json, entities/characters/npc_edric.json, entities/characters/npc_hugo.json, entities/characters/npc_ivo.json, entities/characters/npc_mila.json, entities/characters/npc_otto.json, entities/characters/pc_dante.json, entities/factions/fac_casa_silverhawk.json, events/S0005.json, knowledge/npc_bastien.json, knowledge/npc_edric.json, knowledge/npc_hugo.json, knowledge/npc_ivo.json, knowledge/npc_mila.json, knowledge/npc_otto.json, knowledge/pc_dante.json, scene.json, threads.json, turns/T000149.json, world/clock.json, world/locations/loc_estalagem_porta_sul.json, memory/episodic/S0005.md, campaign.json
   eventos: E000209, E000210
   conhecimento: npc_edric K1175 · npc_hugo K1176 · npc_otto K1177 · npc_mila K1178 · npc_bastien K1179 · npc_ivo K1180 · pc_dante K1181
   ⏰ Casa Silverhawk: 'Edric nomeia herdeiro diante do suserano' 2/6
   🧵 fio 'Dois herdeiros e um terceiro filho' 3/6
   🧵 fio 'A estrela azul na estrada' 4/6
   🧵 fio 'O lacre verde de Wishiru' 1/6
   📅 agendado: Chega a Edric, na Estalagem da Porta do Sul, a carta de Greta: que dê a Hugo lugar de honra diante do castelão, ao lado do pai, porque um filho humilhado em público é inimigo para sempre
   ▶ pendente: Iniciativa vencida: npc_anciao_velho age fora de cena — lance: avança o próprio plano: Que a casa sobreviva a Wishiru (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Edric Silverhawk (npc_edric), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_edric) (depois: descoberta, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_bastien age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_clara age fora de cena — lance: mexe com Hugo Silverhawk (npc_hugo), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) — se contraria o que ele quer, o próximo: descobre o que não viu: E000167 «Hugo interroga Bastien no marco e não arranca nada ('O senhor pode me matar aqui, senhor. Lá me mata…» (motivo: E000167); grave como ele soube (depois: nada, avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_edric age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_greta age fora de cena — lance: mexe com Otto (npc_otto), ligado pela fac_casa_silverhawk: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_otto) — se contraria o que ele quer, o próximo: descobre o que não viu: E000167 «Hugo interroga Bastien no marco e não arranca nada ('O senhor pode me matar aqui, senhor. Lá me mata…» (motivo: E000167); grave como ele soube (depois: nada, avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_hugo age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_isolde age fora de cena — lance: avança o próprio plano: Que Dante volte inteiro (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Otto (npc_otto), ligado pela fac_casa_silverhawk: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_otto) (depois: descoberta, procura_pc, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_ivo age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_mila age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_otto age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativas fora de cena que esperam o próximo tick (seguem vencidas, sem gravar nada): 4
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### a rota que ficou gravada no local de partida

```
[{"to": "loc_solar_silverhawk", "days": 4, "mode": "estrada"}]
```

### status depois da viagem

```
O Rei que Reparte a Alma · K450 Primavera 23, 17:50 · rev 145 · Dante Silverhawk em loc_solar_silverhawk · deslocamento 50× (≈ 350 m/s) (AGI 25, +2 faixa por Passo Hirenkyaku)
```

## dante_silverhawk — Dante volta sozinho a Wishiru (rota gravada, ritmo do PC)

> 6. Pegar o melhor cavalo e voltar sozinho a Wishiru para encontrar o Ansgar antes dele.

### turn add (sem --days: a rota de volta; travel 'reduzido' = 4 × 0,25 = 1 dia)

```
✅ 6 pedaço(s) no T000150
   o turno já passa no apply
🧭 Cabeçalho: 📍 Estalagem da Porta do Sul · 🕰️ Dia 24 da primavera de K450, noite · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### apply

```
✅ T000150 aplicado → revisão 146
   arquivos: agent_state/world.json, entities/characters/pc_dante.json, events/S0005.json, scene.json, turns/T000150.json, world/clock.json, memory/episodic/S0005.md, campaign.json
   ▶ pendente: Iniciativa vencida: npc_clara age fora de cena — lance: mexe com Hugo Silverhawk (npc_hugo), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) — se contraria o que ele quer, o próximo: descobre o que não viu: E000167 «Hugo interroga Bastien no marco e não arranca nada ('O senhor pode me matar aqui, senhor. Lá me mata…» (motivo: E000167); grave como ele soube (depois: nada, avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_edric age fora de cena — lance: mexe com Greta Silverhawk (npc_greta), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_greta) — se contraria o que ele quer, o próximo: descobre o que não viu: E000167 «Hugo interroga Bastien no marco e não arranca nada ('O senhor pode me matar aqui, senhor. Lá me mata…» (motivo: E000167); grave como ele soube (depois: procura_pc, nada, avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_isolde age fora de cena — lance: avança o próprio plano: Que Dante volte inteiro (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Greta Silverhawk (npc_greta), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_greta) (depois: descoberta, procura_pc, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativas fora de cena que esperam o próximo tick (seguem vencidas, sem gravar nada): 11
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### validate dante

```
✅ campanha válida
⚠️  [UNUSED_TRAIT] bênção/traço 'mestre_de_todas_as_artes' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'avaliacao' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'grimorio_da_alma' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coroa_de_letras' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'bolso_do_viajante' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'maos_abencoadas' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'blut_arterie' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coleta_mana_pura' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 15 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```
