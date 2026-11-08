
Cópia da klein. Só no sandbox: profile.desire do Klein ({attracted_to: [f]}; na mesa real ele não tem, e nada rola) e CAR de ficha 14, efetivo 18 (o traço soma +4). A recompensa e a fama vencidas da mesa, que travam o apply, são adiadas e quitadas com motivo 'sandbox' no turno da ida.

```text
$ engine turn new <c> --input OOC: sandbox --type meta.config
📝 T000229 criado: <scratchpad>\sb\depois\klein18\turns\T000229.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
🗂️ Turno de mesa (meta.*): sem régua, NPCs, lugar nem dívidas de cena; o próximo turno de jogo os traz
```

```text
$ engine turn add <c> <<lote
op set pc_klein profile.desire '{"attracted_to": ["f"], "taste": "mulheres adultas (sandbox: o jogador não declarou)"}' --reason 'sandbox da leva 114'
op set pc_klein stats.attributes.CAR 14 --reason 'sandbox da leva 114: CAR efetivo 18 (14 da ficha + 4 de traço)'
set resolution 'sandbox: desire e CAR efetivo 18'
lote
✅ 3 pedaço(s) no T000229
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
⚠️  [POWER_BELOW_DIAL] pc_klein abaixo do piso do dial 'overpower': CAR 14 < 18 — a proposta erra para cima (rules/origins.json#mundo_pleno_dials.starting_power_floor; SM XI-2) (entities/characters/pc_klein.json)
```

```text
$ engine apply <c> T000229
✅ T000229 aplicado → revisão 224
   arquivos: agent_state/world.json, entities/characters/pc_klein.json, events/S0009.json, scene.json, turns/T000229.json, memory/episodic/S0009.md, campaign.json
⚠️  [POWER_BELOW_DIAL] pc_klein abaixo do piso do dial 'overpower': CAR 14 < 18 — a proposta erra para cima (rules/origins.json#mundo_pleno_dials.starting_power_floor; SM XI-2) (entities/characters/pc_klein.json)
```

```text
$ engine turn new <c> --input Vou sozinho à taverna da Lanterna Velha --type explore.travel
📝 T000230 criado: <scratchpad>\sb\depois\klein18\turns\T000230.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   CON 23 (+4 seis_olhos) → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   AGI 20 (+2 Touki desperto) · INT 20 → teto mortal (lendário humano): assombro — a sala reage e comenta
   CAR 18 (+4 poder_conceitual_heranca) → teto mortal (lendário humano): assombro — a sala reage e comenta
   FOR 16 (+2 Touki desperto) · VIT 16 (+2 Touki desperto) → profissional treinado: elite visível — quem observa nota
   deslocamento 10× (≈ 70 m/s) (AGI 20, +2 faixa por Jutsushiki Junten: Ao)
   a sério: rei (barreira) → escala de cidade: decide um cerco, o distrito some · santo (terra, vento, cura, fogo, agua, desintoxicacao, golpe_divino, invocacao, espada) → campo de batalha: centenas atingidas, fortaleza rachada, clima local alterado
   o corpo é arma (escola deus_norte): golpe desarmado a sério na escala da espada santo, não na do atributo
   estilo de luta (do jogador; o menu respeita): Mãos nuas, nunca arma (Deus-Norte, gingado de boxe). O Infinito fica ligado a luta inteira e é o aparar dele: o golpe para ou escorrega num nada a um dedo da mão. Ele bate, agarra e apara com o Infinito ligado; abrir ou desligar nunca é custo nem opção.
   barreira sempre ligada — Fragmento do Vazio (barreira rei): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192)
🌌 Régua do patrono Apeiron, o Ilimitado (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Voz inspirada em Satoru Gojo (Jujutsu Kaisen), alma própria: brincalhão e meio infantil; desleixado de propósito (mãos nos bolsos, encostado, sem pressa no meio do perigo); fraco por doce; sem tato, debochado e frio com quem manda sem saber; quase nunca fala do próprio poder, a confiança está no jeito; professor paciente e protetor com quem quer aprender e com os pequenos; a piada some quando ameaçam quem ele protege; por baixo, a solidão de ser o mais forte — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Apeiron, o Ilimitado (npc_apeiron) · divertido · quer: Ver o que Klein faz com a noite livre; Ver o que Milis faz quando o termômetro não voltar · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Ver o que o infinito faz dentro de um mundo finito (moveu decisão: nunca); intenções da última decisão (hoje)
      voz: Corrige a gramática de Klein no meio da luta; fala como um professor velho que acha tudo divertido
      lembra: K1044 No escritório de Gerhardt, com Thomas, Walter e Hans: Hans conta o saco de 7 ouros no feno levado à forja de Ossian; Walter, com a licença d… · K1350 No pátio Valdric, o herdeiro encerra a aula dizendo que não é professor, só intrometido; Mirabel diz que ninguém tinha mostrado e deixado el…
   Osric (npc_osric, 63 anos) · humor não gravado · quer: nada gravado
      voz: Pigarreia antes de toda notícia
      lembra: K0719 No jantar, Aurel convoca o conselho da Casa Caelwyn para o dia 9 de manhã, pelo pedido do herdeiro com testemunha; Gerhardt aceita · K0087 Klein espera esparramado com pão doce; Seraphine manda Mirabel entrar, ouve o pedido de falar a sós e leva Liese e Margit
🏠 Também aqui, fora da cena (Solar Caelwyn em Ars) (+1): gente com vida própria, não fila; quem entra traz o que quer
   Aurel Caelwyn (npc_aurel) · quer: Presidir o conselho do dia 9; Ser testemunha do filho
   Bertram Caelwyn (npc_bertram) · quer: Votar com Gerhardt; Ver o herdeiro tecer de perto
   Jost Ammer (npc_jost_ammer) · sem vida própria: grave o que quer (agent_state) antes de pôr em cena
   Liese Caelwyn (npc_liese) · quer: Aprender a seguir o passo do irmão; Cobrar a promessa quando o lugar for para ela
   Margit (npc_margit) · quer: Ver o menino de botas engraxadas na corte, já que a gola perdeu
   Odília Caelwyn (npc_odilia) · quer: Equilibrar o tesouro; Uma pena que feche no livro
   Seraphine Caelwyn (npc_seraphine) · quer: Que o filho coma os doces de manhã; Deixar o filho dormir
   Sir Thomas Ellerin (npc_thomas) · quer: Devolver o livro-caixa de K439 antes de Odília acordar; Levar o pedido do herdeiro ao conselho do dia 9
🎁 Recompensa devida (rules/rewards.json; algo que muda a ficha, no rank do feito): E000301 (B, 22 turnos; ⛔ vencida: o apply recusa o turno de cena até entregar, marcar a data ou adiar uma vez, rules/rewards.json#overdue)
📢 Fama devida (rules/social.json#fame.due; grave a fama ali ou quite o rumor, o 2º turno recusa): R0001 → loc_ars, 162 turno(s): world/fame.json#regions.loc_ars · R0002 → loc_ars, 140 turno(s): world/fame.json#regions.loc_ars · R0003 → loc_ars, 140 turno(s): world/fame.json#regions.loc_ars · R0004 (como Wyn) → loc_ars, 140 turno(s): world/fame.json#names.Wyn.regions.loc_ars · R0005 (como Wyn) → loc_ars, 140 turno(s): world/fame.json#names.Wyn.regions.loc_ars · R0007 (como Wyn) → loc_ars, 115 turno(s): world/fame.json#names.Wyn.regions.loc_ars · R0008 (como Wyn) → loc_ars, 115 turno(s): world/fame.json#names.Wyn.regions.loc_ars · R0013 → loc_ars, 47 turno(s): world/fame.json#regions.loc_ars · R0014 → loc_ars, 29 turno(s): world/fame.json#regions.loc_ars (pago só em Wyn: troque a conta do rumor, set rumors '{"rumor": "R0014", "as": "<nome>", "as_why": "<motivo>"}' --append) · R0015 → loc_ars, 9 turno(s): world/fame.json#regions.loc_ars
```

```text
$ engine turn add <c> <<lote
op set pc_klein location loc_taverna_lanterna_velha
set scene.location loc_taverna_lanterna_velha
set time.advance_minutes 30
set intent.summary 'Klein vai sozinho à Taverna da Lanterna Velha'
set resolution 'caminhada pela cidade, sem incidente'
set scene.present pc_klein
set scene.situation 'Klein chega sozinho à Taverna da Lanterna Velha no fim da manhã'
set scene.last_image 'a lanterna de ferro apagada sobre a porta'
set narrative <<narração
Klein deixa o solar e desce a rua. A Lanterna Velha tem uma lanterna de ferro apagada pendurada sobre a porta e cheiro de cebola na brasa.

1. Entrar e olhar o salão
2. Pedir uma caneca no balcão
3. Sentar no canto da lareira
4. Outra ação (descreva)
narração
menu 'Entrar e olhar o salão' 'Pedir uma caneca no balcão' 'Sentar no canto da lareira' --free
set reward_deferred 'sandbox da leva 114: a dívida é da mesa, fora do assunto do sandbox'
set rumors '{"rumor": "R0001", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0002", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0003", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0004", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0005", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0007", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0008", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0013", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0014", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
set rumors '{"rumor": "R0015", "fame_settled": "sandbox da leva 114: fora do assunto"}' --append
lote
✅ 21 pedaço(s) no T000230
   o turno já passa no apply
🧭 Cabeçalho: 📍 A Lanterna Velha · 🕰️ Dia 18 da primavera de K450, alvorada
⚠️  [REWARD_DUE] E000301 (feito B, há 3 dias e 23 turnos) sem recompensa do catálogo no rank: o mundo paga com algo que muda a ficha, não com eco; adiada no T000230: sandbox da leva 114: a dívida é da mesa, fora do assunto do … (events)
⚠️  [NARRATION] REGISTER: registro vida: 1 parágrafo(s), mínimo 2 (ritmo típico 2–4) (corrija com set narrative antes do apply) (turns/T000230.json)
```

```text
$ engine apply <c> T000230
✅ T000230 aplicado → revisão 225
   arquivos: agent_state/world.json, entities/characters/pc_klein.json, events/S0009.json, scene.json, turns/T000230.json, world/clock.json, world/rumors.json, memory/episodic/S0009.md, campaign.json
⚠️  [REWARD_DUE] E000301 (feito B, há 3 dias e 23 turnos) sem recompensa do catálogo no rank: o mundo paga com algo que muda a ficha, não com eco; adiada no T000230: sandbox da leva 114: a dívida é da mesa, fora do assunto do … (events)
```

```text
$ engine turn new <c> --input Entro e olho o salão --type social.talk
📝 T000231 criado: <scratchpad>\sb\depois\klein18\turns\T000231.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 A Lanterna Velha · 🕰️ Dia 18 da primavera de K450, alvorada
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   CON 23 (+4 seis_olhos) → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   AGI 20 (+2 Touki desperto) · INT 20 → teto mortal (lendário humano): assombro — a sala reage e comenta
   CAR 18 (+4 poder_conceitual_heranca) → teto mortal (lendário humano): assombro — a sala reage e comenta
   FOR 16 (+2 Touki desperto) · VIT 16 (+2 Touki desperto) → profissional treinado: elite visível — quem observa nota
   deslocamento 10× (≈ 70 m/s) (AGI 20, +2 faixa por Jutsushiki Junten: Ao)
   a sério: rei (barreira) → escala de cidade: decide um cerco, o distrito some · santo (terra, vento, cura, fogo, agua, desintoxicacao, golpe_divino, invocacao, espada) → campo de batalha: centenas atingidas, fortaleza rachada, clima local alterado
   o corpo é arma (escola deus_norte): golpe desarmado a sério na escala da espada santo, não na do atributo
   estilo de luta (do jogador; o menu respeita): Mãos nuas, nunca arma (Deus-Norte, gingado de boxe). O Infinito fica ligado a luta inteira e é o aparar dele: o golpe para ou escorrega num nada a um dedo da mão. Ele bate, agarra e apara com o Infinito ligado; abrir ou desligar nunca é custo nem opção.
   barreira sempre ligada — Fragmento do Vazio (barreira rei): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192)
🌌 Régua do patrono Apeiron, o Ilimitado (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Voz inspirada em Satoru Gojo (Jujutsu Kaisen), alma própria: brincalhão e meio infantil; desleixado de propósito (mãos nos bolsos, encostado, sem pressa no meio do perigo); fraco por doce; sem tato, debochado e frio com quem manda sem saber; quase nunca fala do próprio poder, a confiança está no jeito; professor paciente e protetor com quem quer aprender e com os pequenos; a piada some quando ameaçam quem ele protege; por baixo, a solidão de ser o mais forte — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🏠 Também aqui, fora da cena (A Lanterna Velha): gente com vida própria, não fila; quem entra traz o que quer
   Gerda (npc_gerda) · sem vida própria: grave o que quer (agent_state) antes de pôr em cena
🎁 Recompensa devida (rules/rewards.json; algo que muda a ficha, no rank do feito): E000301 (B, 23 turnos; adiada no T000230: sandbox da leva 114: a dívida é da mesa, fora do assunto do …)
```

```text
$ engine turn add <c> <<lote
op create npc_ilka_taverna '{"id": "npc_ilka_taverna", "kind": "npc", "canon_ref": null, "status": "alive", "profile": {"name": "Ilka", "race": "race_humano", "sex": "f", "birth": {"year": 419, "season": "verao", "day": 4}, "physically_adult": true, "origin": "native", "appearance": "Humana de trinta e poucos, cabelo castanho preso num coque com um lápis atravessado, rosto largo e sardento, olhos escuros e rápidos", "build": "baixa e cheia, quadris largos sob o avental, braços fortes de carregar barril", "marks": ["sarda grande no lábio de cima", "queimadura antiga no dorso da mão esquerda"], "outfit": "vestido de lã marrom de mangas arregaçadas, avental de couro com manchas de cerveja, tamancos", "personality": "Rápida no troco, ri pelo nariz, conta tudo duas vezes", "voice": "Frases curtas, gritadas por cima do salão", "background": "Trabalha n Lanterna Velha", "earth_background": null, "wants": "Juntar o bastante para comprar a parte do irmão na taverna", "wound": "O marido sumiu num barco de sal há cinco anos", "unique": "Acerta o troco antes de o freguês tirar a mão do bolso", "topics": ["o preço do peixe que subiu", "o irmão que bebe o lucro", "os barqueiros que não pagam fiado"], "stance": {"nao_suporta": "homem que se gaba do que fez", "admira": "quem paga a conta sem contar as moedas"}}, "stats": {"attributes": {"FOR": 10, "AGI": 11, "VIT": 10, "INT": 11, "CON": 11, "CAR": 12}, "hp": {"current": 10, "max": 10}, "mana": {"current": 20, "max": 20, "category": "pequena"}, "ac": 10, "physical_milestones": 0}, "abilities": {"disciplines": {}, "silent_casting": [], "sword": {"school": null, "rank": null}, "touki": null, "techniques": [], "traits": [], "languages": ["lingua_humana"]}, "training": {}, "inventory": {"carried": [], "equipped": {}}, "location": "loc_taverna_lanterna_velha", "conditions": [], "injuries": [], "titles": [], "guild": {"rank": null, "completed": {}, "consecutive": 0}, "faction_ids": []}'
op create npc_saphra_taverna '{"id": "npc_saphra_taverna", "kind": "npc", "canon_ref": null, "status": "alive", "profile": {"name": "Saphra", "race": "race_elfo", "sex": "f", "birth": {"year": 310, "season": "verao", "day": 4}, "physically_adult": true, "origin": "native", "appearance": "Elfa de cabelo prateado até a cintura, trançado de um lado, orelhas longas com três argolas de cobre, pele clara, olhos verdes", "build": "alta e esguia, ombros estreitos, mãos longas de quem toca corda", "marks": ["argolas de cobre na orelha esquerda", "pinta escura abaixo do olho direito"], "outfit": "túnica verde-musgo até o joelho, calça de couro, botas de viagem gastas, alaúde nas costas", "personality": "Observadora, irônica, demora a confiar", "voice": "Fala baixo e escolhe a palavra, com sotaque do norte", "background": "Trabalha n Lanterna Velha", "earth_background": null, "wants": "Juntar dinheiro para o caminho de volta ao povo dela", "wound": "Foi expulsa do grupo de menestréis por tocar o que não devia", "unique": "Afina o alaúde enquanto escuta a conversa da mesa ao lado", "topics": ["a corda que arrebentou ontem", "a canção de Ars que ninguém sabe o fim", "o frio do norte"], "stance": {"teme": "magia que ela não entende", "admira": "música bem tocada"}, "apparent_age": 28}, "stats": {"attributes": {"FOR": 10, "AGI": 11, "VIT": 10, "INT": 11, "CON": 11, "CAR": 12}, "hp": {"current": 10, "max": 10}, "mana": {"current": 20, "max": 20, "category": "pequena"}, "ac": 10, "physical_milestones": 0}, "abilities": {"disciplines": {}, "silent_casting": [], "sword": {"school": null, "rank": null}, "touki": null, "techniques": [], "traits": [], "languages": ["lingua_humana"]}, "training": {}, "inventory": {"carried": [], "equipped": {}}, "location": "loc_taverna_lanterna_velha", "conditions": [], "injuries": [], "titles": [], "guild": {"rank": null, "completed": {}, "consecutive": 0}, "faction_ids": []}'
op create npc_bruna_taverna '{"id": "npc_bruna_taverna", "kind": "npc", "canon_ref": null, "status": "alive", "profile": {"name": "Bruna", "race": "race_bestial", "sex": "f", "birth": {"year": 424, "season": "verao", "day": 4}, "physically_adult": true, "origin": "native", "appearance": "Bestial de orelhas de lince pintadas de preto na ponta, cabelo ruivo curto e espetado, rosto anguloso, olhos âmbar", "build": "forte e compacta, ombros largos de remadora, cintura marcada no cinto", "marks": ["cicatriz em meia-lua no queixo", "ponta da orelha direita rasgada"], "outfit": "camisa de linho sem mangas, calça de lona amarrada no tornozelo, pés descalços, faca no cinto", "personality": "Barulhenta, desafiadora, perde no dado e ri", "voice": "Voz rouca, ri alto, chama todo mundo de '"'"'remador'"'"'", "background": "Trabalha n Lanterna Velha", "earth_background": null, "wants": "Ganhar a corrida de barcos da festa da ponte", "wound": "Um patrão a tratou como bicho de carga e ela quebrou o remo nele", "unique": "Gira a faca na mesa quando fica nervosa", "topics": ["a corrida de barcos", "o patrão novo do cais", "a cheia que vem"], "stance": {"admira": "quem não tem medo de água funda", "nao_suporta": "quem trata bestial como bicho"}}, "stats": {"attributes": {"FOR": 10, "AGI": 11, "VIT": 10, "INT": 11, "CON": 11, "CAR": 12}, "hp": {"current": 10, "max": 10}, "mana": {"current": 20, "max": 20, "category": "pequena"}, "ac": 10, "physical_milestones": 0}, "abilities": {"disciplines": {}, "silent_casting": [], "sword": {"school": null, "rank": null}, "touki": null, "techniques": [], "traits": [], "languages": ["lingua_humana"]}, "training": {}, "inventory": {"carried": [], "equipped": {}}, "location": "loc_taverna_lanterna_velha", "conditions": [], "injuries": [], "titles": [], "guild": {"rank": null, "completed": {}, "consecutive": 0}, "faction_ids": []}'
set scene.present pc_klein,npc_ilka_taverna,npc_saphra_taverna,npc_bruna_taverna
set intent.summary 'o PC entra e olha o salão'
set resolution 'o salão tem três mulheres em ação própria: a taverneira, a menestrel e a barqueira'
event social 'o PC entra n Lanterna Velha e as três do salão o veem' --actors pc_klein --witnesses npc_ilka_taverna,npc_saphra_taverna,npc_bruna_taverna --importance 2
set scene.situation 'o PC acabou de entrar n Lanterna Velha; Ilka no balcão, Saphra afinando o alaúde, Bruna jogando dado'
set scene.last_image 'o dado de Bruna parado na mesa, com o seis para cima'
lote
✅ 9 pedaço(s) no T000231
   @0 social «o PC entra n Lanterna Velha»
⏳ pendente (já estava no turno, o retrato da ficha que o dado acabou de rolar, ou o menu que a narração traz): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 A Lanterna Velha · 🕰️ Dia 18 da primavera de K450, alvorada
⚙️ npc_ilka_taverna: raça escolhida pelo Mestre, sem dado (race_humano); a prosa diz a raça (humano, humana, humanos, humanas)
⚙️ npc_saphra_taverna: raça escolhida pelo Mestre, sem dado (race_elfo); a prosa diz a raça (elfo, elfa, elfos, elfas)
⚙️ npc_bruna_taverna: raça escolhida pelo Mestre, sem dado (race_bestial); a prosa diz a raça (raça bestial, homens-fera, bestial, bestiais)
💗 npc_ilka_taverna: o corpo do gosto do PC, d100 46 contra 30% (improvavel) → NÃO: sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto
💗 npc_saphra_taverna: o corpo do gosto do PC, d100 50 contra 50% (incerto) → SIM, mas: tem, mas algo o encobre na hora (armadura, roupa de trabalho, capa, escuro). o build tem o gosto (profile.desire.taste) no grau da faixa, em forma (peso, movimento, roupa que cede), sem a palavra dele; gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
💗 npc_bruna_taverna: o corpo do gosto do PC, d100 33 contra 50% (incerto) → SIM: tem o gosto. o build tem o gosto (profile.desire.taste) no grau da faixa, em forma (peso, movimento, roupa que cede), sem a palavra dele; gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
💞 npc_ilka_taverna: interesse pelo PC (CAR 18, provavel 70%), d100 46 → SIM → nota: nota o PC: colore a conversa, sem lance
💞 npc_saphra_taverna: interesse pelo PC (CAR 18, provavel 70%), d100 75 → NÃO, mas → nem_nota: nem nota: o resto se conquista por cena (bond_rules)
💞 npc_bruna_taverna: interesse pelo PC (CAR 18, provavel 70%), d100 80 → NÃO → nem_nota: nem nota: o resto se conquista por cena (bond_rules)
```

```text
$ engine turn add <c> <<lote
npc npc_ilka_taverna 'Vai até o freguês novo com a caneca e, enquanto cobra, puxa conversa sobre de onde ele vem, mais do que puxa com os barqueiros' --agent-state '{"mood": "curiosa com o freguês novo", "intentions": ["vender o peixe do dia antes que estrague", "saber quem é o rapaz do solar"]}'
npc npc_saphra_taverna 'Continua afinando o alaúde e escuta a conversa do balcão' --agent-state '{"mood": "irritada com a corda nova", "intentions": ["tocar antes do almoço para juntar moedas"]}'
npc npc_bruna_taverna 'Segue no dado com os barqueiros e grita o seis' --agent-state '{"mood": "ganhando, barulhenta", "intentions": ["tirar mais uma rodada dos barqueiros"]}'
set narrative <<narração
📍 Taverna da Lanterna Velha · 🕰️ manhã

No balcão, uma humana de coque atravessado por um lápis conta moedas duas vezes, para no meio e o olha de cima a baixo antes de recomeçar. O salão da Lanterna Velha é baixo e cheira a cebola na brasa. Perto da lareira, uma elfa de cabelo prateado afina um alaúde e torce a boca a cada corda. Numa mesa do meio, uma bestial ruiva de orelhas de lince sacode o copo de dados contra três barqueiros e solta o seis com um grito.

— Peixe do dia, três cobres com a caneca. — Ela empurra a caneca e não tira a mão. — Você não é do cais. É do solar lá de cima?

1. Pagar e sentar no balcão
2. Ir à mesa do dado
3. Pedir uma música à elfa
4. Perguntar pela cidade à taverneira
5. Outra ação (descreva)
narração
menu 'Pagar e sentar no balcão' 'Ir à mesa do dado' 'Pedir uma música à elfa' 'Perguntar pela cidade à taverneira' --free
lote
✅ 5 pedaço(s) no T000231, somados ao que já estava (refazer: turn reset)
   @0 social «o PC entra n Lanterna Velha»
   o turno já passa no apply
🧭 Cabeçalho: 📍 A Lanterna Velha · 🕰️ Dia 18 da primavera de K450, alvorada
⚙️ npc_ilka_taverna: raça escolhida pelo Mestre, sem dado (race_humano); a prosa diz a raça (humano, humana, humanos, humanas)
⚙️ npc_saphra_taverna: raça escolhida pelo Mestre, sem dado (race_elfo); a prosa diz a raça (elfo, elfa, elfos, elfas)
⚙️ npc_bruna_taverna: raça escolhida pelo Mestre, sem dado (race_bestial); a prosa diz a raça (raça bestial, homens-fera, bestial, bestiais)
💗 npc_ilka_taverna: o corpo do gosto do PC, d100 46 contra 30% (improvavel) → NÃO: sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto
💗 npc_saphra_taverna: o corpo do gosto do PC, d100 50 contra 50% (incerto) → SIM, mas: tem, mas algo o encobre na hora (armadura, roupa de trabalho, capa, escuro). o build tem o gosto (profile.desire.taste) no grau da faixa, em forma (peso, movimento, roupa que cede), sem a palavra dele; gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
💗 npc_bruna_taverna: o corpo do gosto do PC, d100 33 contra 50% (incerto) → SIM: tem o gosto. o build tem o gosto (profile.desire.taste) no grau da faixa, em forma (peso, movimento, roupa que cede), sem a palavra dele; gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
💞 npc_ilka_taverna: interesse pelo PC (CAR 18, provavel 70%), d100 46 → SIM → nota: nota o PC: colore a conversa, sem lance
💞 npc_saphra_taverna: interesse pelo PC (CAR 18, provavel 70%), d100 75 → NÃO, mas → nem_nota: nem nota: o resto se conquista por cena (bond_rules)
💞 npc_bruna_taverna: interesse pelo PC (CAR 18, provavel 70%), d100 80 → NÃO → nem_nota: nem nota: o resto se conquista por cena (bond_rules)
```

```text
$ engine apply <c> T000231
✅ T000231 aplicado → revisão 226
   arquivos: agent_state/npc_bruna_taverna.json, agent_state/npc_ilka_taverna.json, agent_state/npc_saphra_taverna.json, agent_state/world.json, entities/characters/npc_bruna_taverna.json, entities/characters/npc_ilka_taverna.json, entities/characters/npc_saphra_taverna.json, events/S0009.json, knowledge/npc_bruna_taverna.json, knowledge/npc_ilka_taverna.json, knowledge/npc_saphra_taverna.json, knowledge/pc_klein.json, scene.json, turns/T000231.json, memory/episodic/S0009.md, campaign.json
   eventos: E000349
   conhecimento: npc_ilka_taverna K1376 · npc_saphra_taverna K1377 · npc_bruna_taverna K1378 · pc_klein K1379
```
