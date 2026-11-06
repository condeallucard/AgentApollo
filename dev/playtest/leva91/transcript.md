# Leva 91: o mundo anda sem o PC empurrar (simulação numa cópia da dante_silbern)

## M1. O OOC: três quartos na casa da Berta e o seeks do G3

```
$ engine turn add dante_silbern
op create loc_quarto_dante '{"id": "loc_quarto_dante", "name": "Quarto do Dante, casa da Berta", "kind": "edificio", "parent": "loc_casa_berta_ars", "private_to": ["pc_dante"]}' --reason 'recado nº 26 do Designer (autor 2026-11-06): quarto privado e busca dos companheiros' --by world
op create loc_quarto_gerard '{"id": "loc_quarto_gerard", "name": "Quarto do Gerard, casa da Berta", "kind": "edificio", "parent": "loc_casa_berta_ars", "private_to": ["npc_gerard"]}' --reason 'recado nº 26 do Designer (autor 2026-11-06): quarto privado e busca dos companheiros' --by world
op create loc_quarto_pernida '{"id": "loc_quarto_pernida", "name": "Quarto da Pernida, casa da Berta", "kind": "edificio", "parent": "loc_casa_berta_ars", "private_to": ["npc_pernida"]}' --reason 'recado nº 26 do Designer (autor 2026-11-06): quarto privado e busca dos companheiros' --by world
op set agent_state/npc_gerard goals[id=G3].seeks '{"what": "adultos voluntários com potencial para crescer, ajudar e melhorar (combate)", "where": "loc_ars"}' --reason 'recado nº 26 do Designer (autor 2026-11-06): quarto privado e busca dos companheiros' --by world
op set agent_state/npc_pernida goals[id=G3].seeks '{"what": "adultos voluntários com potencial, incluindo ofícios e habilidades além do combate", "where": "loc_ars"}' --reason 'recado nº 26 do Designer (autor 2026-11-06): quarto privado e busca dos companheiros' --by world
set intent.summary 'Migração do recado nº 26: quartos na casa da Berta e a busca dos companheiros'
---
✅ 6 pedaço(s) no T000160
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
```

## M2. apply

```
$ engine apply dante_silbern T000160
✅ T000160 aplicado → revisão 158
   arquivos: agent_state/npc_gerard.json, agent_state/npc_pernida.json, agent_state/world.json, events/S0004.json, scene.json, turns/T000160.json, world/locations/loc_quarto_dante.json, world/locations/loc_quarto_gerard.json, world/locations/loc_quarto_pernida.json, memory/episodic/S0004.md, campaign.json
```

Turnos de jogo já no dia 19 antes da corrida: 1

## A. O 16º turno do dia 19: o 🚪 pede o corte e diz o que vence

```
$ engine turn new dante_silbern --input Dante prova o caldo
📝 T000176 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva91\campaigns\dante_silbern\turns\T000176.json
🚪 15 turnos de jogo no mesmo dia: o menu traz uma saída que caiba no lugar (outro lugar, dormir, a semana de treino, pular até o próximo compromisso, um fio parado; na masmorra, voltar à superfície), dizendo o que espera o PC e o que anda sem ele; o que vence enquanto isso: relógio: Escolher o lado (Baronia de Walter), A Sucessão (Coroa de Asura), O Conclave (Igreja de Milis), Consolidar apoios de fora do círculo antigo (Partido de Hilda), Fechar compromissos das grandes casas (Partido de Erich), Reunir garantias das casas de comércio (Partido de Rudolf) (K450 Primavera 21); compromisso: O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (K450 Primavera 20); ficar é escolha do jogador quando havia saída (rules/narration.json#long_stay)
```

## B1. Os dois voltam e entram na cena (dois lotes: a entrada, depois a decisão)

```
op set npc_gerard location loc_casa_berta_ars --reason 'volta do labirinto para o jantar' --by world
op set npc_pernida location loc_casa_berta_ars --reason 'volta do labirinto para o jantar' --by world
set scene.present pc_dante,npc_aden,npc_gerard,npc_pernida
event travel 'Gerard e Pernida voltam do labirinto à casa da Berta para o jantar' --importance 2 --actors npc_gerard,npc_pernida --witnesses pc_dante --location loc_casa_berta_ars
npc npc_gerard 'Entra com Hoffnung ao ombro e anuncia o golem vencido' --motive G1 --checked
npc npc_pernida 'Entra atrás e pergunta o que cheira tão bem' --motive G1 --checked
set time.advance_minutes 20
set intent.summary 'Gerard e Pernida voltam do labirinto para o jantar'
set narrative --from n.txt
menu 'Mexer a panela' 'Provar o caldo' 'Pôr a mesa' 'Abrir o vinho' 'Esperar o grupo na porta'
---
✅ 3 pedaço(s) no T000177
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Gerard (npc_gerard, 1000000 anos) · em combate de rei contra rei, feliz · quer: Vencer o guardião do terceiro andar diante do rei; Levar a parte do Rei para casa · ⏳ sem prazo
      voz: Trovejante; frases de proclamação, com "milagre" na boca
   Pernida (npc_pernida, 1000000 anos) · andrógino, tratar no masculino gramatical · atento, frio, esperando a palavra do rei · quer: Vencer o guardião com Gerard sem perder Frida; Guardar os 5 ouros para a compra da casa · ⏳ sem prazo
      voz: Frases curtas, quase sempre perguntas
   lembram juntos: Diante do coração e da mão esquerda do Aden, a alma do Yhwach desperta inteira em Dante: o total da Herança destrava (marco maior) — npc_gerard K0012 · npc_pernida K0013
   lembram juntos: Na guilda, ao fim da tarde, Gerard e Pernida contam a Dante: a casa da Berta está alugada e paga, com chave; a casa à venda da rua alta cust… — npc_aden K1185 · npc_gerard K1188 · npc_pernida K1189
   entre eles: Aden, o Rei das Almas → Gerard (friendly, 4): quer Que o coração sirva ao filho
   entre eles: Aden, o Rei das Almas → Pernida (friendly, 4): quer Que a mão aprenda o mundo ao lado do filho
   entre eles: Gerard → Pernida (friendly, 3): quer Que a mão não roube a glória do coração
   entre eles: Pernida → Gerard (friendly, 3): quer Entender por que ele grita
✅ 7 pedaço(s) no T000177, somados ao que já estava (refazer: turn reset)
   @0 travel «Gerard e Pernida voltam do labirinto»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 19 da primavera de K450, tarde · 📅 O cartão A do terceiro andar do labirinto oeste sai da reserva dos Quincy e fica aberto a outros grupos A (amanhã, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Gerard (npc_gerard, 1000000 anos) · em combate de rei contra rei, feliz · quer: Vencer o guardião do terceiro andar diante do rei; Levar a parte do Rei para casa · ⏳ sem prazo
      voz: Trovejante; frases de proclamação, com "milagre" na boca
   Pernida (npc_pernida, 1000000 anos) · andrógino, tratar no masculino gramatical · atento, frio, esperando a palavra do rei · quer: Vencer o guardião com Gerard sem perder Frida; Guardar os 5 ouros para a compra da casa · ⏳ sem prazo
      voz: Frases curtas, quase sempre perguntas
   lembram juntos: Diante do coração e da mão esquerda do Aden, a alma do Yhwach desperta inteira em Dante: o total da Herança destrava (marco maior) — npc_gerard K0012 · npc_pernida K0013
   lembram juntos: Na guilda, ao fim da tarde, Gerard e Pernida contam a Dante: a casa da Berta está alugada e paga, com chave; a casa à venda da rua alta cust… — npc_aden K1185 · npc_gerard K1188 · npc_pernida K1189
   entre eles: Aden, o Rei das Almas → Gerard (friendly, 4): quer Que o coração sirva ao filho
   entre eles: Aden, o Rei das Almas → Pernida (friendly, 4): quer Que a mão aprenda o mundo ao lado do filho
   entre eles: Gerard → Pernida (friendly, 3): quer Que a mão não roube a glória do coração
   entre eles: Pernida → Gerard (friendly, 3): quer Entender por que ele grita
⚠️  [NPC_TIE_UNRECORDED] npc_pernida cita npc_frida na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op append relationships/npc_pernida edges '{"to": "npc_frida", "bond": 0-5, "attitude": "…", "wants": "…"}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem; se o nome é de outro, sem ficha, não grave laço falso: dê ficha a ele (o nome com dois donos deixa de casar)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [NARRATION] REGISTER: registro vida: 1 parágrafo(s), mínimo 2 (ritmo típico 2–4) (corrija com set narrative antes do apply) (turns/T000177.json)
⚠️  [NARRATION] NO_RECAP: o primeiro parágrafo repete o que o jogador escreveu (corrija com set narrative antes do apply) (turns/T000177.json)
---
✅ T000177 aplicado → revisão 173
   arquivos: agent_state/npc_gerard.json, agent_state/npc_pernida.json, agent_state/world.json, entities/characters/npc_gerard.json, entities/characters/npc_pernida.json, events/S0004.json, knowledge/npc_gerard.json, knowledge/npc_pernida.json, knowledge/pc_dante.json, scene.json, turns/T000177.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   eventos: E000325
   conhecimento: pc_dante K1220 · npc_gerard K1221 · npc_pernida K1222
⚠️  [NPC_TIE_UNRECORDED] npc_pernida cita npc_frida na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op append relationships/npc_pernida edges '{"to": "npc_frida", "bond": 0-5, "attitude": "…", "wants": "…"}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem; se o nome é de outro, sem ficha, não grave laço falso: dê ficha a ele (o nome com dois donos deixa de casar)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

## B2. O recap: a iniciativa em cena traz o objetivo (e a busca do G3 da Pernida)

```
$ engine recap dante_silbern
🎬 Iniciativa vencida: npc_aden (em cena), npc_barao_walter, npc_elsa_casa, npc_gerard (em cena), npc_otto_curtidor, npc_pernida (em cena)
   npc_aden — lance: em cena — pelo que quer: Agir no mundo pelo Gerard e pelo Pernida, sem resolver o problema do filho por ele (motivo: G2); se a cena não comporta o objetivo, ele reage e o avanço roda fora de cena quando a cena acabar
   npc_barao_walter — lance: avança o próprio plano: Conhecer os Quincys após notícia do feito na região (motivo: G2); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Princesa Hilda (npc_hilda), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hilda) (depois: descoberta, nada)
   npc_elsa_casa — lance: avança o próprio plano: Conversar no salão e escolher os próprios atendimentos (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: nada visível: o plano anda sem rastro que chegue ao PC agora
   npc_gerard — lance: em cena — pelo que quer: Continuar formando Frida e ouvir seu relato de missão após retornar da conversa com Walter (motivo: G4); se a cena não comporta o objetivo, ele reage e o avanço roda fora de cena quando a cena acabar
   npc_otto_curtidor — lance: descobre o que não viu: E000324 «Na câmara quadrada da descida do terceiro andar, feita por mão antiga, um golem de ferro antigo do t…» (motivo: E000324); grave como ele soube — se contraria o que ele quer, o próximo: nada visível: o plano anda sem rastro que chegue ao PC agora (depois: avanco, contato)
   npc_pernida — lance: em cena — pelo que quer: Recomendar a Dante adultos voluntários com potencial para crescer, ajudar e melhorar, incluindo ofícios e habilidades além do combate, sem exigir arteAvançada (motivo: G3); procura adultos voluntários com potencial, incluindo ofícios e habilidades além do combate em Ars: o oráculo diz se existe (faixa pelo tamanho do lugar, rules/domain.json#population_floor, e pelo que se procura), o check de quem procura diz se acha; o achado vem com nome, ofício, rank observado e o que a pessoa quer, e o consentimento é dela, em cena; se a cena não comporta o objetivo, ele reage e o avanço roda fora de cena quando a cena acabar
```

## C1. Gerard entra no quarto do Dante sem decisão com motivo: SCENE_PRIVATE

```
op set pc_dante location loc_quarto_dante --reason 'sobe ao quarto' --by world
set scene.location loc_quarto_dante
set scene.present pc_dante,npc_gerard
set time.advance_minutes 5
set intent.summary 'Dante sobe ao quarto e o Gerard vai atrás'
set narrative --from n.txt
menu 'Mexer a panela' 'Provar o caldo' 'Pôr a mesa' 'Abrir o vinho' 'Esperar o grupo na porta'
---
⚠️  [SCENE_PRIVATE] npc_gerard na cena de Quarto do Dante, casa da Berta, lugar privado (private_to: pc_dante), sem decisão com motivo neste turno: quem entra precisa de motivo gravado (chamado, agenda ou decisão com --motive ou --uses) e bate na porta, e quem abre é o jogador; se não entrou, tire do scene.present (rules/social.json#scene_cast.private)
---
✅ T000178 aplicado → revisão 174
   arquivos: agent_state/world.json, entities/characters/npc_gerard.json, entities/characters/pc_dante.json, events/S0004.json, scene.json, turns/T000178.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   ▶ pendente: Mundo fora de cena: 16 turnos de cena sem evento longe do PC (limite 8) — Otto, o curtidor (npc_otto_curtidor), o ausente que decidiu há mais tempo, age longe do PC com 'initiative' — lance: descobre o que não viu: E000324 «Na câmara quadrada da descida do terceiro andar, feita por mão antiga, um golem de ferro antigo do t…» (motivo: E000324); grave como ele soube — se contraria o que ele quer, o próximo: avança o próprio plano: Oferecer o lote seco aos compradores habituais sem misturar peças úmidas (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés (depois: contato); grave o evento sem o PC (turn add event … --offscreen, sem o PC em actors e witnesses) e o vetor que leva a notícia até ele depois: rumor, testemunha, objeto ou agendado (rules/social.json#npc_initiative)
   ▶ pendente: Mundo vivo: 17 turnos de cena sem iniciativa de NPC (limite 3) — um NPC age por conta própria no próximo turno, na altitude da cena e pela trajectory dele: quem está presente conta (puxa o assunto, convida, pede, declara-se); quem está fora avança o próprio plano, longe do PC, e a notícia chega por um vetor (skill rpg-npc-act, 'initiative': true; policies/npc_conduct.md, 'NPC de vínculo'). Último NPC que decidiu sem a marca: npc_pernida (T000177): se ele puxou o assunto ou pediu algo, era iniciativa
⚠️  [SCENE_PRIVATE] npc_gerard na cena de Quarto do Dante, casa da Berta, lugar privado (private_to: pc_dante), sem decisão com motivo neste turno: quem entra precisa de motivo gravado (chamado, agenda ou decisão com --motive ou --uses) e bate na porta, e quem abre é o jogador; se não entrou, tire do scene.present (rules/social.json#scene_cast.private)
⚠️  [SCENE_MOVED] npc_gerard estava na ficha em loc_casa_berta_ars: o apply o põe em loc_quarto_dante, onde está a cena (se ele não está lá, tire-o de scene.present)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

## C2. Gerard bate, pelo G1 (o 1º lote avisa antes da decisão; o apply, depois dela, sai limpo)

```
set scene.present pc_dante,npc_gerard
npc npc_gerard 'Bate na porta do quarto do rei e espera: quer contar o golem antes do jantar' --motive G1 --checked
set time.advance_minutes 5
set intent.summary 'Gerard bate na porta do quarto'
set narrative --from n.txt
menu 'Mexer a panela' 'Provar o caldo' 'Pôr a mesa' 'Abrir o vinho' 'Esperar o grupo na porta'
---
⚠️  [SCENE_PRIVATE] npc_gerard na cena de Quarto do Dante, casa da Berta, lugar privado (private_to: pc_dante), sem decisão com motivo neste turno: quem entra precisa de motivo gravado (chamado, agenda ou decisão com --motive ou --uses) e bate na porta, e quem abre é o jogador; se não entrou, tire do scene.present (rules/social.json#scene_cast.private)
---
✅ T000180 aplicado → revisão 176
   arquivos: agent_state/npc_gerard.json, agent_state/world.json, events/S0004.json, scene.json, turns/T000180.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   ▶ pendente: 🌑 Mundo limpo: escravidão ('present' no config) não aparece há 50 cenas narradas — quem a carrega: fato F0018 «… abastada, uma serviçal adulta está presa por uma dívida impagável; a separação da família e o trabalho co…»; fato F0038 «… ao menos um serviçal adulto preso ao serviço por dívida impagável? → SIM…»; fato F0039 «…Na residência deWalter há servidão por dívida impagável,confirmada emD000060. Um serv…». O tema entra como quadro de fundo (uma frase do que se vê, sem gancho) ou pela vontade de quem o carrega; nunca por cena solta; se não cabe aqui, diga por quê (set theme_skip.slavery "<motivo>"): adia 5 cenas (policies/content.md §2; rules/narration.json#clean_world)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

## C3. Quarto de casal: quem está em private_to entra sem aviso

```
op set pc_dante location loc_quarto_hospedes --reason 'leva Vera ao quarto de hóspedes' --by world
set scene.location loc_quarto_hospedes
set scene.present pc_dante,npc_vera_casa
set time.advance_minutes 5
set intent.summary 'Dante leva Vera ao quarto de hóspedes'
set narrative --from n.txt
menu 'Mexer a panela' 'Provar o caldo' 'Pôr a mesa' 'Abrir o vinho' 'Esperar o grupo na porta'
---

---
✅ T000182 aplicado → revisão 178
   arquivos: agent_state/world.json, entities/characters/npc_vera_casa.json, entities/characters/pc_dante.json, events/S0004.json, scene.json, turns/T000182.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   ▶ pendente: Mundo vivo: 20 turnos de cena sem iniciativa de NPC (limite 3) — um NPC age por conta própria no próximo turno, na altitude da cena e pela trajectory dele: quem está presente conta (puxa o assunto, convida, pede, declara-se); quem está fora avança o próprio plano, longe do PC, e a notícia chega por um vetor (skill rpg-npc-act, 'initiative': true; policies/npc_conduct.md, 'NPC de vínculo'). Último NPC que decidiu sem a marca: npc_gerard (T000180): se ele puxou o assunto ou pediu algo, era iniciativa
⚠️  [SCENE_MOVED] npc_vera_casa estava na ficha em loc_casa_prazer_ars: o apply o põe em loc_quarto_hospedes, onde está a cena (se ele não está lá, tire-o de scene.present)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

## D1a. Mais 7 dias: o tick

```
$ engine time advance dante_silbern --days 7
   ⏰ Baronia de Walter: 'Escolher o lado' 4/4
   ⏰ Coroa de Asura: 'A Sucessão' 4/6
   ⏰ Coroa de Asura: 'A Sucessão' 5/6
   ⏰ Igreja de Milis: 'O Conclave' 4/6
   ⏰ Igreja de Milis: 'O Conclave' 5/6
   ⏰ Partido de Hilda: 'Consolidar apoios de fora do círculo antigo' 3/6
   ⏰ Partido de Hilda: 'Consolidar apoios de fora do círculo antigo' 4/6
   ⏰ Partido de Erich: 'Fechar compromissos das grandes casas' 3/6
   ⏰ Partido de Erich: 'Fechar compromissos das grandes casas' 4/6
   ⏰ Partido de Rudolf: 'Reunir garantias das casas de comércio' 3/6
   ⏰ Partido de Rudolf: 'Reunir garantias das casas de comércio' 4/6
   ▶ pendente: FAME_DRAW loc_ars (como Quincy): 1 semana(s) com notícia nova (R0001, R0002, R0003, R0004). Por semana: oracle --likelihood incerto --question "alguém em Ars procura Quincy pelo que ouviu?" --why "fame.draw: renome 21 × 2 = 42%, faixa incerto"; com SIM, roll 1d6 em rules/social.json#fame.draw.who. A linha cabe num rumor citado, senão a próxima; a pessoa nasce com ficha mínima, cita o R… que ouviu e decide por si; o renome não sobe com a visita
```

## D1b. O GM rola o oráculo na faixa que o engine deu

```
$ engine oracle dante_silbern --likelihood incerto --question alguém em Ars procura Quincy pelo que ouviu? --why fame.draw: renome 21 × 2 = 42%, faixa incerto
🔮 Oráculo (incerto, 50%): alguém em Ars procura Quincy pelo que ouviu? → d100 = 42 → SIM
⚙️ faixa incerto: fame.draw: renome 21 × 2 = 42%, faixa incerto
⚠️  [ROLL_UNATTACHED] sem --turn o dado fica só no dice/log; se é da cena, `turn new` antes na próxima rolagem, e esta vale como saiu (rolar de novo é escolher dado): cite o id do dice/log na resolution
```

## D1c. SIM: o 1d6 de quem vem (rules/social.json#fame.draw.who)

```
$ engine roll --campaign dante_silbern --why fame.draw.who 1d6
🎲 1d6 = [4] = 4
⚙️ faixa: fame.draw.who
```

## E1. Lena nasce com ficha mínima e sabe o R0004; chega à porta (rival curioso ou desafiante)

```
$ engine turn add dante_silbern
op create npc_lena --from lena.json --reason 'fame.draw: rival curioso ou desafiante (1d6 = 4), ouviu R0004' --by world
op create agent_state/npc_lena --from lena_state.json --reason 'fame.draw: rival curioso ou desafiante (1d6 = 4), ouviu R0004' --by world
know npc_lena 'No campo ao norte de Ars, Gerard, dos Quincy, fez Rolf, o Rei do Norte, se render em duas trocas, sem corte mortal, diante da princesa Hilda e do barão Walter; depois o líder dos Quincy fechou com luz e canto as feridas do vencido' --source rumor --via R0004 --about pc_dante
op set pc_dante location loc_casa_berta_ars --reason 'desce para atender a porta' --by world
set scene.location loc_casa_berta_ars
set scene.present pc_dante,npc_lena
---
✅ 6 pedaço(s) no T000184
   @k0 npc_lena «No campo ao norte de Ars,»
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 26 da primavera de K450, entardecer · 📅 Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
⚙️ npc_lena: raça escolhida pelo Mestre, sem dado (race_humano); a prosa diz a raça (humano, humana, humanos, humanas)
💗 npc_lena: o corpo do gosto do PC, d100 78 contra 30% (improvavel) → NÃO: sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto
```

## E2. Ela decide por si, pelo que ouviu

```
$ engine turn add dante_silbern
npc npc_lena 'Quer medir a própria espada contra quem dobrou o Rei do Norte; pergunta pelo rei dos Quincy e espera a resposta' --uses @k0 --motive G1 --checked
event social 'Lena bate à porta da casa da Berta e pergunta pelo rei dos Quincy (rival curioso ou desafiante)' --importance 3 --actors npc_lena --witnesses pc_dante --location loc_casa_berta_ars
set intent.summary 'Alguém bate à porta da casa da Berta'
set time.advance_minutes 5
set narrative --from n.txt
menu 'Abrir e ouvir' 'Perguntar o nome' 'Chamar Gerard' 'Mandar voltar amanhã' 'Perguntar quem contou'
---
✅ 6 pedaço(s) no T000184, somados ao que já estava (refazer: turn reset)
   @0 social «Lena bate à porta da casa»
   @k0 npc_lena «No campo ao norte de Ars,»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 26 da primavera de K450, entardecer · 📅 Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã)
⚙️ npc_lena: raça escolhida pelo Mestre, sem dado (race_humano); a prosa diz a raça (humano, humana, humanos, humanas)
💗 npc_lena: o corpo do gosto do PC, d100 78 contra 30% (improvavel) → NÃO: sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [NPC_NO_TOPICS] npc_lena está em cena com profile.unique e sem 2–3 profile.topics (assuntos que a pessoa puxa sozinha: ofício, opinião, preocupação; policies/npc_conduct.md, 'Marca, não bordão') (scene.json)
⚠️  [NARRATION] NO_RECAP: o primeiro parágrafo repete o que o jogador escreveu (corrija com set narrative antes do apply) (turns/T000184.json)
```

## E3. apply

```
$ engine apply dante_silbern T000184
✅ T000184 aplicado → revisão 180
   arquivos: agent_state/npc_lena.json, agent_state/world.json, entities/characters/npc_lena.json, entities/characters/pc_dante.json, events/S0004.json, knowledge/npc_lena.json, knowledge/pc_dante.json, scene.json, turns/T000184.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   eventos: E000329
   conhecimento: pc_dante K1223 · npc_lena K1224, K1225
   ▶ pendente: 🌑 Mundo limpo: violência ('present' no config) não aparece há 20 cenas narradas — quem a carrega: Princesa Hilda (npc_hilda) «…a deErich restringe seu acesso à sucessão · elite_mortal · NÃO · Redigir na noite do dia 16 o r…»; fato F0011 «…om crescimento. Gravar linhagem_quincy com source sangue:pc_dante; no filho do PC é eco de desce…»; Entrada do labirinto a oeste de Ars (loc_labirinto_oeste) «…Entrada do labirinto a oeste de Ars: Aranha morta no covil do primeiro andar. Segundo and…». O tema entra como quadro de fundo (uma frase do que se vê, sem gancho) ou pela vontade de quem o carrega; nunca por cena solta; se não cabe aqui, diga por quê (set theme_skip.violence "<motivo>"): adia 5 cenas (policies/content.md §2; rules/narration.json#clean_world)
   ▶ pendente: 🌑 Mundo limpo: tragédia ('present' no config) não aparece há 20 cenas narradas — quem a carrega: Casa da viúva Berta, rua dos Tanoeiros (loc_casa_berta_ars) «…Casa da viúva Berta, rua dos Tanoeiros: Casa de pedra…»; fato F0056 «…Em Ars, a viúva Berta, de um mercador de lã, aluga (não…». O tema entra como quadro de fundo (uma frase do que se vê, sem gancho) ou pela vontade de quem o carrega; nunca por cena solta; se não cabe aqui, diga por quê (set theme_skip.tragedy "<motivo>"): adia 5 cenas (policies/content.md §2; rules/narration.json#clean_world)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [NPC_NO_TOPICS] npc_lena está em cena com profile.unique e sem 2–3 profile.topics (assuntos que a pessoa puxa sozinha: ofício, opinião, preocupação; policies/npc_conduct.md, 'Marca, não bordão') (scene.json)
```

## V. validate depois

```
$ engine validate dante_silbern
✅ campanha válida
```
