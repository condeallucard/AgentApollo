# Simulação jogada da leva 41 (cópia da dante_silverhawk)

## 0. A cópia como o Grok a deixou (T000188)

### scene.time_label (o T000179/T000187: o rótulo velho do dia 24)

```
Primavera 24, pôr do sol  ·  relógio: dia 25, 11:49
```

### validate antes

```
✅ campanha válida
⚠️  [TIME_LABEL_CLOCK] a cena diz uma hora e o relógio outra ('pôr do sol' pede 17h–19h, relógio às 11:49; cabe: manhã, meio-dia): avance o relógio com 'time' no turno que consumiu as horas (persistir antes de narrar); rótulo velho, o próximo apply o refaz pelo relógio (scene.json)
```

## 1. O jogador escolhe a opção 5

> 5. — A senhora quer saber mesmo? Só existe um jeito de saber de verdade, e é o mesmo que o Hugo atravessou.

### turn new: o 📌, o 📜 e o 🗣️ que o GM lê (T000181: a Fala do Rei esquecida; T000176: a deriva)

```
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
📌 Fixo de Dante Silverhawk (pc_dante), a narração nunca contradiz: herdeiro da Casa Silverhawk: Dante, nomeado por Edric diante do castelão dos Eurus no dia 19 da primavera de K450 (F0092)
📌 Fixo de Aden, o Rei Sem Mãos (npc_aden), a narração nunca contradiz: sem mãos: mangas vazias; gesto só com mangas, cabeça, ombros e postura · olhos sempre fechados: segue a cena de olhos fechados
📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): TR0001 Linhagem Quincy · TR0002 Fala do Rei · TR0003 Mãe fora do Auswählen · TR0004 Casa do Rei sem ciúme
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
```

### oráculo (onde está o NPC é fato do mundo)

```
🔮 Oráculo (improvavel, 30%): Hugo e Clara já voltaram da vila para o Solar? → d100 = 29 → SIM, mas
⚙️ faixa improvavel: saíram depois do desjejum para um passeio pago; é quase meio-dia
   (SIM, mas: sim, com um custo, um limite ou uma complicação que já cabe no estado)
🧵 Dois herdeiros e um terceiro filho
```

### turn add, os pedaços (o know com --label e o npc com @greta1, sem contar os know)

```
✅ 9 pedaço(s) no T000189, somados ao que já estava (refazer: turn reset)
   @0 social «Na sala de costura, Dante oferece»
   @k0 @greta1 npc_greta «Dante ofereceu a mim o mesmo»
   @f0 «Hugo e Clara já voltaram da»
⏳ pendente (já estava no turno): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Aden, o Rei Sem Mãos (npc_aden) · atento · quer: Acompanhar o filho; Dizer ao filho quando o criado de Ansgar estiver perto · ⏳ sem prazo
      lembra: K0150 A carta de Mestre Ivo vai a Wishiru, ao castelão dos Eurus, diz que o terceiro filho tem uma casca de mana que um Santo não atravessa e sai … · K1375 O filho agradeceu e pediu que eu voltasse a vigiar Ansgar; vou a Wishiru quando ele dormir e volto antes de acordar
```

### turn add, a narração sem a linha 🔮 (T000177): recusada

```
❌ lote recusado; nada gravado no T000189
❌ [ROLLS_UNSHOWN] rolagem sem a linha 🎲/🔮 com o total na narração: D000059 (o 🔮 leva o d100); ponha a linha no ponto da história com set narrative antes do apply
```

### turn add, com a 🔮 e ainda com 'a olhar' (T000176): passa com o aviso LANGUAGE

```
✅ 1 pedaço(s) no T000189, somados ao que já estava (refazer: turn reset)
⚠️  [NARRATION] LANGUAGE: fora do pt-BR: ficou a olhar — pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano (corrija com set narrative antes do apply) (turns/T000189.json)
```

### turn add, a narração corrigida

```
✅ 1 pedaço(s) no T000189, somados ao que já estava (refazer: turn reset)
```

### apply

```
✅ T000189 aplicado → revisão 185
   arquivos: agent_state/npc_aden.json, agent_state/npc_greta.json, agent_state/world.json, events/S0005.json, knowledge/npc_greta.json, knowledge/pc_dante.json, scene.json, turns/T000189.json, world/clock.json, world/facts.json, memory/episodic/S0005.md, campaign.json
   eventos: E000263
   conhecimento: pc_dante K1451 · npc_greta K1452, K1453
```

**Narração gravada:**

📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)

Dante não se mexeu do lugar. Deixou a pergunta dela assentar na sala inteira, entre os carretéis e o manequim de vime com meia manga alfinetada.

— A senhora quer saber mesmo? — disse, sem levantar a voz. — Só existe um jeito de saber de verdade. E é o mesmo que o Hugo atravessou.

Greta ficou olhando para ele como quem mede um poço antes de descer. O medo continuava ali, por baixo do queixo erguido; não foi embora. Só mudou de lugar.

🔮 Oráculo (improvável): Hugo e Clara já voltaram da vila? → d100 = 29 → SIM, mas

Lá embaixo, no pátio, ouviu-se o casco de um cavalo na pedra e a risada de Clara subindo pela torre. E logo os passos de Hugo na escada da torre, de dois em dois degraus, chamando pela mãe. Greta virou o rosto para a janela, só um instante, e voltou.

— Dói? — perguntou. E logo, antes que ele respondesse: — Ele escolheu? De olhos abertos?

A sombra de Dante, comprida no assoalho, ficou parada um batimento enquanto a dela tremia com a chama da lamparina. Greta viu. Não disse nada sobre isso.

— Então eu quero saber. — As mãos soltaram a saia. — Hoje. Não amanhã, não depois de pensar. Eu passei dezoito anos pensando e olha onde isso me deixou.

1. — Dói, mas passa. O Hugo aguentou acordado. A senhora quer agora, ou depois de falar com ele?
2. Estender a mão aberta para ela, sem dizer nada, e esperar.
3. — Antes, uma coisa: o Edric não sabe. Se a senhora entrar, guarda isso dele até eu contar.
4. Pelo sangue, a Hugo: *Tua mãe quer atravessar. Vem.* E esperar ele subir a torre.
5. — Pensa até a ceia. Sim dito com medo não vale nada para mim.
6. Outra ação (descreva)

### depois: rótulo de hora refeito pelo relógio, e a aparição de Aden (decidiu em cena)

```
scene.time_label = meio-dia do dia 25
npc_aden.last_appearance_turn = T000189
npc_greta.uses_knowledge = ['K1453', 'K1437', 'K1448']
```

### validate

```
✅ campanha válida
```

## 2. O jogador escolhe a opção 2

> 2. Estender a mão aberta para ela, sem dizer nada, e esperar.

### linhagem.py fragmento npc_greta (rascunho; nada gravado)

```
# Fragmento a Greta Silverhawk — rascunho para `engine turn add` no T000190 (TR0001; nada foi gravado)
op append npc_greta abilities.traits '{"id": "linhagem_quincy", "kind": "dom", "name": "Linhagem Quincy (Fragmento do Rei)", "source": "dom:pc_dante", "sangue": "Echt", "effect": "Fragmento da alma de Dante recebido pelo sangue no fim da manhã do dia 25 da primavera de K450, na sala de costura da torre velha: Quincy Echt (TR0001). Coleta de reishi (mana_absorb); técnicas Quincy de base pela disciplina que as hospeda (arco e flecha de reishi e Blut Arterie em Terra, Blut Vene em Barreira, Hirenkyaku e Ransōtengai em Vento), usadas com o rank do portador nela e subindo por treino; teto sem Letra = Avançado; Echt nasce com Blut Vene; percepção espiritual (sente uso de mana e criaturas por perto); Dante o vê pelo Olhar do Rei; usa os nomes alemães de Dante (TR0001 nomes_herdados). Não dá Touki, tanque de mana, atributos nem Vollständig. Na morte, o fragmento volta a Dante com o que aprendeu.", "mechanics": {"mana_absorb": true}, "granted_turn": "T000190", "blut_vene": "desperto pelo Fragmento (Echt): Blut Vene usável no nível Iniciante, só esta técnica, sem dar a disciplina Barreira; sobe com treino (decisão de mesa, Daniel t139u)", "fala_do_rei": "Dante fala na mente do portador pela ligação do Fragmento, sem voz, e as palavras chegam claras, com a intenção junto; o portador não responde em palavras, só devolve o que sente (oráculo T000121, incerto, d100=1)"}' --reason 'dom emprestado: Fragmento a npc_greta (TR0001, reserva 5)'
op append pc_dante stats.mana.reserved '{"to": "npc_greta", "trait": "linhagem_quincy", "amount": 5}' --reason 'dom emprestado: Fragmento a npc_greta (TR0001, reserva 5)'
op append relationships/npc_greta edges[0].history '{"turn": "T000190", "change": 0, "why": "aceitou o sangue do enteado para saber o que ele é e não perder Hugo"}' --reason registro
# falta a decisão dela/dele: npc npc_greta "…" --consent (TR0001: adulto que consente; a escolha é do NPC)
```

### turn add com a decisão antes do know que ela cita (erro do GM: o rótulo ainda não existe)

```
❌ [BAD_PIECE] linha 1 (npc npc_greta 'Pica o próprio dedo com a agulha de costura e põe a mão sobre …): @greta2: nenhum know --label greta2 neste turno (o know vem antes da decisão); nada gravado
```

### turn add (as três linhas do linhagem.py, a decisão com --consent e @greta2)

```
✅ 11 pedaço(s) no T000190
   @0 social «Na sala de costura, Greta aceita»
   @k0 @greta2 npc_greta «Recebi o sangue de Dante e»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
```

### apply

```
✅ T000190 aplicado → revisão 186
   arquivos: agent_state/npc_greta.json, agent_state/world.json, entities/characters/npc_greta.json, entities/characters/pc_dante.json, events/S0005.json, knowledge/npc_greta.json, knowledge/pc_dante.json, relationships/npc_greta.json, scene.json, turns/T000190.json, world/clock.json, memory/chronicle.md, memory/episodic/S0005.md, campaign.json
   eventos: E000264
   conhecimento: pc_dante K1454 · npc_greta K1455, K1456
```

### linhagem.py registro (Greta entra no registro dos portadores)

```
- Greta Silverhawk (npc_greta) · fragmento · Echt · maior rank — · idade 47 · reserva 5
- Hugo Silverhawk (npc_hugo) · fragmento · Echt · maior rank intermediario · idade 25 · reserva 5
- Isolde (npc_isolde) · fragmento · Echt · maior rank — · idade 37 · reserva 5
- Mila (npc_mila) · fragmento · Echt · maior rank avancado · idade 23 · reserva 5
- Otto (npc_otto) · fragmento · Echt · maior rank — · idade 19 · reserva 5
```

### linhagem.py check

```
✅ linhagem coerente
```

## 3. O jogador pede: "/skip 4 dias, foco: Otto e Mila treinam com Dante no pátio"

### time advance --days 4 --kind time.skip --training npc_otto:vento,npc_mila:barreira

```
⏭️  K450 Primavera 29, 12:04 (T000191, rev 187)
   (nada venceu)
   ▶ pendente: Iniciativa vencida: npc_aden age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_bastien age fora de cena — lance: nada visível: o plano anda sem rastro que chegue ao PC agora — se contraria o que ele quer, o próximo: avança o próprio plano: Sair de Wishiru vivo (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés; cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_clara age fora de cena — lance: avança o próprio plano: No passeio pela vila, perguntar a Hugo longe de Greta se ele se arrepende do processo (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Hugo Silverhawk (npc_hugo), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) (depois: descoberta, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_edric age fora de cena — lance: procura o PC pelo que quer dele (motivo: pc_dante) — se contraria o que ele quer, o próximo: nada visível: o plano anda sem rastro que chegue ao PC agora (depois: avanco, contato, descoberta); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_greta age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativas fora de cena que esperam o próximo tick (seguem vencidas, sem gravar nada): 9
   ▶ pendente: Recuperação em 4 dia(s): pc_dante mana 3802/4000 — aplicar pelo repouso do período (rules/combat.json#hp_recovery, magic.json#recovery; ferimento grave só com cura)
   ▶ pendente: Mundo vivo: 3 turnos de cena sem iniciativa de NPC (limite 3) — um NPC age por conta própria no próximo turno, na altitude da cena e pela trajectory dele: quem está presente conta (puxa o assunto, convida, pede, declara-se); quem está fora avança o próprio plano, longe do PC, e a notícia chega por um vetor (skill rpg-npc-act, 'initiative': true; policies/gm_conduct.md, 'NPC de vínculo'). Último NPC que decidiu sem a marca: npc_greta (T000190): se ele puxou o assunto ou pediu algo, era iniciativa
⚠️  [SCENE_STALE] o dia virou neste turno e a cena segue sem scene.situation novo: regrave com set (o recap e a retomada partem dela)
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
⚠️  [TRAINING_WEEK_DUE] npc_mila: 22 h de treino de barreira (cena ou --training) desde o último engine train = 1 semana(s): engine train --actor npc_mila --art barreira --weeks 1 (rules/progression.json#training_clock) (entities/characters/npc_mila.json)
⚠️  [TRAINING_WEEK_DUE] npc_otto: 22 h de treino de vento (cena ou --training) desde o último engine train = 1 semana(s): engine train --actor npc_otto --art vento --weeks 1 (rules/progression.json#training_clock) (entities/characters/npc_otto.json)
```

### horas de treino antes → depois (4 dias × 3 h)

```
npc_otto: 30 → 42
npc_mila: 30 → 42
```

### validate: a semana devida

```
⚠️  [TRAINING_WEEK_DUE] npc_mila: 22 h de treino de barreira (cena ou --training) desde o último engine train = 1 semana(s): engine train --actor npc_mila --art barreira --weeks 1 (rules/progression.json#training_clock) (entities/characters/npc_mila.json)
⚠️  [TRAINING_WEEK_DUE] npc_otto: 22 h de treino de vento (cena ou --training) desde o último engine train = 1 semana(s): engine train --actor npc_otto --art vento --weeks 1 (rules/progression.json#training_clock) (entities/characters/npc_otto.json)
```

## 4. O jogador: "Desço ao pátio ver o Otto e a Mila treinarem"

### turn add: o aviso de quem entra em cena com espada e sem arma

```
✅ 6 pedaço(s) no T000192
⚠️  [NPC_UNARMED] npc_mila está em cena com espada avancado e nenhuma arma no inventário: o attack recusaria (WEAPON_NOT_CARRIED); grave a que ele tem (item com "weapon" em inventory.carried; espada de treino = improvisada com --nonlethal) (scene.json)
```

### apply

```
✅ T000192 aplicado → revisão 188
⚠️  [NPC_UNARMED] npc_mila está em cena com espada avancado e nenhuma arma no inventário: o attack recusaria (WEAPON_NOT_CARRIED); grave a que ele tem (item com "weapon" em inventory.carried; espada de treino = improvisada com --nonlethal) (scene.json)
```

### meta.ledger: a espada curta que Mila tem no cânone

```
✅ 3 pedaço(s) no T000193
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 29 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
⚠️  [AC_UNSOURCED] CA 14 > 12 = 10 + mod(AGI efetiva 16) + escola -1 + armadura equipada (ac_bonus) +0 + traços +0 (SM §6; rules/attributes.json#derived.ac) (entities/characters/npc_mila.json)
```

### apply

```
✅ T000193 aplicado → revisão 189
   arquivos: agent_state/world.json, entities/characters/npc_mila.json, events/S0005.json, scene.json, turns/T000193.json, memory/episodic/S0005.md, campaign.json
⚠️  [AC_UNSOURCED] CA 14 > 12 = 10 + mod(AGI efetiva 16) + escola -1 + armadura equipada (ac_bonus) +0 + traços +0 (SM §6; rules/attributes.json#derived.ac) (entities/characters/npc_mila.json)
```

### validate depois

```
✅ campanha válida
```
