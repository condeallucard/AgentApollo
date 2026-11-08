
Cópia da dante com o CAR da ficha em 11: CAR efetivo 15 (o traço do Dante soma +4), a faixa 14–17.

```text
$ engine turn new <c> --input OOC: sandbox, CAR efetivo 15 --type meta.config
📝 T000213 criado: <scratchpad>\sb\depois\dante15\turns\T000213.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
🗂️ Turno de mesa (meta.*): sem régua, NPCs, lugar nem dívidas de cena; o próximo turno de jogo os traz
```

```text
$ engine turn add <c> <<lote
op set pc_dante stats.attributes.CAR 11 --reason 'sandbox da leva 114: CAR efetivo 15 (11 da ficha + 4 de traço)'
set resolution 'sandbox: CAR efetivo 15'
lote
✅ 2 pedaço(s) no T000213
   o turno já passa no apply
🧭 Cabeçalho: 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
⚠️  [POWER_BELOW_DIAL] pc_dante abaixo do piso do dial 'overpower': CAR 11 < 18 — a proposta erra para cima (rules/origins.json#mundo_pleno_dials.starting_power_floor; SM XI-2) (entities/characters/pc_dante.json)
```

```text
$ engine apply <c> T000213
✅ T000213 aplicado → revisão 210
   arquivos: agent_state/world.json, entities/characters/pc_dante.json, events/S0004.json, scene.json, turns/T000213.json, memory/episodic/S0004.md, campaign.json
⚠️  [POWER_BELOW_DIAL] pc_dante abaixo do piso do dial 'overpower': CAR 11 < 18 — a proposta erra para cima (rules/origins.json#mundo_pleno_dials.starting_power_floor; SM XI-2) (entities/characters/pc_dante.json)
```

```text
$ engine turn new <c> --input Vou sozinho à taverna do Remo Quebrado --type explore.travel
📝 T000214 criado: <scratchpad>\sb\depois\dante15\turns\T000214.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   FOR 30 (+6 Touki pleno) · AGI 30 (+6 Touki pleno) · VIT 30 (+6 Touki pleno) · INT 30 · CON 30 (+4 todo_poderoso) → monstro vivo (nível das Sete Potências): a escala de feitos assume; lenda ambulante
   deslocamento: além da escala: narrar como fenômeno (AGI 30, +2 faixa por Passo Hirenkyaku)
   a sério: imperial (barreira, terra, espada) → escala de região: exército nacional varrido, vale remodelado · rei (fogo, vento, agua, cura, golpe_divino, invocacao, desintoxicacao) → escala de cidade: decide um cerco, o distrito some
   estilo de luta (do jogador; o menu respeita): Não carrega arma. A Espada Larga de Reishi nasce na mão quando ele quer. A outra mão fica livre: apara com a palma em Blut Vene, prende, ou aponta o indicador e dispara. Blut Vene sempre ligado, Vislumbre sempre aberto. Some no Hirenkyaku e reaparece às costas. Não tem pressa: espera o inimigo chegar ao futuro onde o golpe já está
   barreira sempre ligada — Blut Vene (barreira imperial): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192); cobre o aliado que escolher no local: attack --target <aliado> --cupula pc_dante, sem reação
🌌 Régua do patrono Aden, o Rei das Almas (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Alma de Yhwach (Bleach): majestade calma; voz grave e baixa; frases curtas, solenes e de duplo sentido; nunca se apressa nem levanta a voz; fala do futuro como de algo já visto; generoso como rei que dá. Livre para divergir do Yhwach do cânone: a voz é dele, as escolhas são do jogador — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
📌 Fixo de Aden, o Rei das Almas (npc_aden), a narração nunca contradiz: só a mão direita: a manga esquerda vazia · olhos sempre fechados: segue a cena de olhos fechados
📌 Fixo de Pernida (npc_pernida), a narração nunca contradiz: andrógino e sem sexo: a mão esquerda do Rei das Almas; tratar no masculino gramatical, como a ficha (adulto, curioso)
📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): TR0001 Gerard e Pernida são companheiros de Dante, sem envolvimento romântico com ele. · TR0002 Adesão Quincy por concessão de Dante requer adulto,consentimento e lealdade extrema… · TR0003 Transposição Bleach da campanha
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Aden, o Rei das Almas (npc_aden) · satisfeito, em paz com o que deu · quer: Segurar as almas do Elo quando caírem · ⏳ sem prazo
      voz: Fala em três batidas, baixo e sem pressa; a voz chega a Dante vinda do lugar onde ele está
      lembra: K1560 Em pensamento, Dante pede ao pai, o Rei das Almas, um momento de privacidade; Aden responde que a noite é dele e sai pela porta fechada da s…
   Berta (npc_berta_viuva, 56 anos, aparenta ~57) · comovida e de volta à conta, sem querer mostrar · quer: Vender a casa do marido por 100 ouros à vista, com recibo no escriba; Cozinhar para a gente da casa, com salário · ⏳ sem prazo
      voz: Alta e direta, com o sotaque da cidade baixa; chama todo mundo de 'moço'
   Gerard (npc_gerard, 1000000 anos, aparenta ~38) · aceso, sem fogo achado mas com estrada pela frente · quer: Achar no Vale quem tem fogo para ser Quincy · ⏳ sem prazo
      voz: Trovejante; frases de proclamação, com "milagre" na boca
   Pernida (npc_pernida, 1000000 anos, aparenta ~27) · andrógino, tratar no masculino gramatical · curioso com o Vale · quer: Ver o Vale do Freixo · ⏳ sem prazo
      voz: Frases curtas, quase sempre perguntas
   lembram juntos: O rei Konrad cedeu o Vale do Freixo aos Quincy, da casa Silbern, por tratado selado no Palácio de Prata. — npc_aden K1397 · npc_gerard K1394 · npc_pernida K1395
   lembram juntos: No salão do Palácio de Prata, Dante libera Gerard, Pernida, Rolf e Frida pela noite; Gerard vai à cidade procurar quem tem fogo, Pernida vai… — npc_gerard K1514 · npc_pernida K1515
   entre eles: Aden, o Rei das Almas → Gerard (friendly, 4): quer Que o coração sirva ao filho
   entre eles: Aden, o Rei das Almas → Pernida (friendly, 4): quer Que a mão aprenda o mundo ao lado do filho
   entre eles: Gerard → Pernida (friendly, 3): quer Que a mão não roube a glória do coração
   entre eles: Pernida → Gerard (friendly, 3): quer Entender por que ele grita
🏠 Também aqui, fora da cena (Casa da viúva Berta, rua dos Tanoeiros): gente com vida própria, não fila; quem entra traz o que quer
   Frida (npc_frida) · quer: Levar a Albrecht a resposta: o Lichtreich dá tudo o que a filial precisar; Avisar Hilda no palácio da partida para o Vale
```

```text
$ engine turn add <c> <<lote
op set pc_dante location loc_remo_quebrado_ars
set scene.location loc_remo_quebrado_ars
set time.advance_minutes 30
set intent.summary 'Dante vai sozinho à Taverna do Remo Quebrado'
set resolution 'caminhada pela Ponte Velha, sem incidente'
set scene.present pc_dante
set scene.situation 'Dante chega sozinho à Taverna do Remo Quebrado no fim da manhã'
set scene.last_image 'a porta do Remo Quebrado, com o remo partido pregado em cima'
set narrative <<narração
Dante deixa a casa da viúva e atravessa a Ponte Velha. O Remo Quebrado tem o remo partido pregado sobre a porta e cheiro de peixe frito.

1. Entrar e olhar o salão
2. Pedir uma caneca no balcão
3. Sentar no canto da lareira
4. Outra ação (descreva)
narração
menu 'Entrar e olhar o salão' 'Pedir uma caneca no balcão' 'Sentar no canto da lareira' --free
lote
✅ 10 pedaço(s) no T000214
   o turno já passa no apply
🧭 Cabeçalho: 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
⚠️  [NARRATION] REGISTER: registro vida: 1 parágrafo(s), mínimo 2 (ritmo típico 2–4) (corrija com set narrative antes do apply) (turns/T000214.json)
```

```text
$ engine apply <c> T000214
✅ T000214 aplicado → revisão 211
   arquivos: agent_state/world.json, entities/characters/pc_dante.json, events/S0004.json, scene.json, turns/T000214.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   ▶ pendente: Mundo vivo: 3 turnos de cena sem iniciativa de NPC (limite 3) — um NPC age por conta própria no próximo turno, na altitude da cena e pela trajectory dele: quem está presente conta (puxa o assunto, convida, pede, declara-se); quem está fora avança o próprio plano, longe do PC, e a notícia chega por um vetor (skill rpg-npc-act, 'initiative': true; policies/npc_conduct.md, 'NPC de vínculo'). Último NPC que decidiu sem a marca: npc_pernida (T000211): se ele puxou o assunto ou pediu algo, era iniciativa
```

```text
$ engine turn new <c> --input Entro e olho o salão --type social.talk
📝 T000215 criado: <scratchpad>\sb\depois\dante15\turns\T000215.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   FOR 30 (+6 Touki pleno) · AGI 30 (+6 Touki pleno) · VIT 30 (+6 Touki pleno) · INT 30 · CON 30 (+4 todo_poderoso) → monstro vivo (nível das Sete Potências): a escala de feitos assume; lenda ambulante
   deslocamento: além da escala: narrar como fenômeno (AGI 30, +2 faixa por Passo Hirenkyaku)
   a sério: imperial (barreira, terra, espada) → escala de região: exército nacional varrido, vale remodelado · rei (fogo, vento, agua, cura, golpe_divino, invocacao, desintoxicacao) → escala de cidade: decide um cerco, o distrito some
   estilo de luta (do jogador; o menu respeita): Não carrega arma. A Espada Larga de Reishi nasce na mão quando ele quer. A outra mão fica livre: apara com a palma em Blut Vene, prende, ou aponta o indicador e dispara. Blut Vene sempre ligado, Vislumbre sempre aberto. Some no Hirenkyaku e reaparece às costas. Não tem pressa: espera o inimigo chegar ao futuro onde o golpe já está
   barreira sempre ligada — Blut Vene (barreira imperial): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192); cobre o aliado que escolher no local: attack --target <aliado> --cupula pc_dante, sem reação
🌌 Régua do patrono Aden, o Rei das Almas (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Alma de Yhwach (Bleach): majestade calma; voz grave e baixa; frases curtas, solenes e de duplo sentido; nunca se apressa nem levanta a voz; fala do futuro como de algo já visto; generoso como rei que dá. Livre para divergir do Yhwach do cânone: a voz é dele, as escolhas são do jogador — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
📌 Fixo de Aden, o Rei das Almas (npc_aden), a narração nunca contradiz: só a mão direita: a manga esquerda vazia · olhos sempre fechados: segue a cena de olhos fechados
📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): TR0001 Gerard e Pernida são companheiros de Dante, sem envolvimento romântico com ele. · TR0002 Adesão Quincy por concessão de Dante requer adulto,consentimento e lealdade extrema… · TR0003 Transposição Bleach da campanha
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🏠 Também aqui, fora da cena (Taverna do Remo Quebrado, na Ponte Velha de Ars): gente com vida própria, não fila; quem entra traz o que quer
   Lene (npc_lene_elfa) · sem vida própria: grave o que quer (agent_state) antes de pôr em cena
   Wanda (npc_wanda_ana) · quer: Esperar o do céu voltar para o barril
```

```text
$ engine turn add <c> <<lote
op create npc_ilka_taverna '{"id": "npc_ilka_taverna", "kind": "npc", "canon_ref": null, "status": "alive", "profile": {"name": "Ilka", "race": "race_humano", "sex": "f", "birth": {"year": 419, "season": "verao", "day": 4}, "physically_adult": true, "origin": "native", "appearance": "Humana de trinta e poucos, cabelo castanho preso num coque com um lápis atravessado, rosto largo e sardento, olhos escuros e rápidos", "build": "baixa e cheia, quadris largos sob o avental, braços fortes de carregar barril", "marks": ["sarda grande no lábio de cima", "queimadura antiga no dorso da mão esquerda"], "outfit": "vestido de lã marrom de mangas arregaçadas, avental de couro com manchas de cerveja, tamancos", "personality": "Rápida no troco, ri pelo nariz, conta tudo duas vezes", "voice": "Frases curtas, gritadas por cima do salão", "background": "Trabalha n Remo Quebrado", "earth_background": null, "wants": "Juntar o bastante para comprar a parte do irmão na taverna", "wound": "O marido sumiu num barco de sal há cinco anos", "unique": "Acerta o troco antes de o freguês tirar a mão do bolso", "topics": ["o preço do peixe que subiu", "o irmão que bebe o lucro", "os barqueiros que não pagam fiado"], "stance": {"nao_suporta": "homem que se gaba do que fez", "admira": "quem paga a conta sem contar as moedas"}}, "stats": {"attributes": {"FOR": 10, "AGI": 11, "VIT": 10, "INT": 11, "CON": 11, "CAR": 12}, "hp": {"current": 10, "max": 10}, "mana": {"current": 20, "max": 20, "category": "pequena"}, "ac": 10, "physical_milestones": 0}, "abilities": {"disciplines": {}, "silent_casting": [], "sword": {"school": null, "rank": null}, "touki": null, "techniques": [], "traits": [], "languages": ["lingua_humana"]}, "training": {}, "inventory": {"carried": [], "equipped": {}}, "location": "loc_remo_quebrado_ars", "conditions": [], "injuries": [], "titles": [], "guild": {"rank": null, "completed": {}, "consecutive": 0}, "faction_ids": []}'
op create npc_saphra_taverna '{"id": "npc_saphra_taverna", "kind": "npc", "canon_ref": null, "status": "alive", "profile": {"name": "Saphra", "race": "race_elfo", "sex": "f", "birth": {"year": 310, "season": "verao", "day": 4}, "physically_adult": true, "origin": "native", "appearance": "Elfa de cabelo prateado até a cintura, trançado de um lado, orelhas longas com três argolas de cobre, pele clara, olhos verdes", "build": "alta e esguia, ombros estreitos, mãos longas de quem toca corda", "marks": ["argolas de cobre na orelha esquerda", "pinta escura abaixo do olho direito"], "outfit": "túnica verde-musgo até o joelho, calça de couro, botas de viagem gastas, alaúde nas costas", "personality": "Observadora, irônica, demora a confiar", "voice": "Fala baixo e escolhe a palavra, com sotaque do norte", "background": "Trabalha n Remo Quebrado", "earth_background": null, "wants": "Juntar dinheiro para o caminho de volta ao povo dela", "wound": "Foi expulsa do grupo de menestréis por tocar o que não devia", "unique": "Afina o alaúde enquanto escuta a conversa da mesa ao lado", "topics": ["a corda que arrebentou ontem", "a canção de Ars que ninguém sabe o fim", "o frio do norte"], "stance": {"teme": "magia que ela não entende", "admira": "música bem tocada"}, "apparent_age": 28}, "stats": {"attributes": {"FOR": 10, "AGI": 11, "VIT": 10, "INT": 11, "CON": 11, "CAR": 12}, "hp": {"current": 10, "max": 10}, "mana": {"current": 20, "max": 20, "category": "pequena"}, "ac": 10, "physical_milestones": 0}, "abilities": {"disciplines": {}, "silent_casting": [], "sword": {"school": null, "rank": null}, "touki": null, "techniques": [], "traits": [], "languages": ["lingua_humana"]}, "training": {}, "inventory": {"carried": [], "equipped": {}}, "location": "loc_remo_quebrado_ars", "conditions": [], "injuries": [], "titles": [], "guild": {"rank": null, "completed": {}, "consecutive": 0}, "faction_ids": []}'
op create npc_bruna_taverna '{"id": "npc_bruna_taverna", "kind": "npc", "canon_ref": null, "status": "alive", "profile": {"name": "Bruna", "race": "race_bestial", "sex": "f", "birth": {"year": 424, "season": "verao", "day": 4}, "physically_adult": true, "origin": "native", "appearance": "Bestial de orelhas de lince pintadas de preto na ponta, cabelo ruivo curto e espetado, rosto anguloso, olhos âmbar", "build": "forte e compacta, ombros largos de remadora, cintura marcada no cinto", "marks": ["cicatriz em meia-lua no queixo", "ponta da orelha direita rasgada"], "outfit": "camisa de linho sem mangas, calça de lona amarrada no tornozelo, pés descalços, faca no cinto", "personality": "Barulhenta, desafiadora, perde no dado e ri", "voice": "Voz rouca, ri alto, chama todo mundo de '"'"'remador'"'"'", "background": "Trabalha n Remo Quebrado", "earth_background": null, "wants": "Ganhar a corrida de barcos da festa da ponte", "wound": "Um patrão a tratou como bicho de carga e ela quebrou o remo nele", "unique": "Gira a faca na mesa quando fica nervosa", "topics": ["a corrida de barcos", "o patrão novo do cais", "a cheia que vem"], "stance": {"admira": "quem não tem medo de água funda", "nao_suporta": "quem trata bestial como bicho"}}, "stats": {"attributes": {"FOR": 10, "AGI": 11, "VIT": 10, "INT": 11, "CON": 11, "CAR": 12}, "hp": {"current": 10, "max": 10}, "mana": {"current": 20, "max": 20, "category": "pequena"}, "ac": 10, "physical_milestones": 0}, "abilities": {"disciplines": {}, "silent_casting": [], "sword": {"school": null, "rank": null}, "touki": null, "techniques": [], "traits": [], "languages": ["lingua_humana"]}, "training": {}, "inventory": {"carried": [], "equipped": {}}, "location": "loc_remo_quebrado_ars", "conditions": [], "injuries": [], "titles": [], "guild": {"rank": null, "completed": {}, "consecutive": 0}, "faction_ids": []}'
set scene.present pc_dante,npc_ilka_taverna,npc_saphra_taverna,npc_bruna_taverna
set intent.summary 'o PC entra e olha o salão'
set resolution 'o salão tem três mulheres em ação própria: a taverneira, a menestrel e a barqueira'
event social 'o PC entra n Remo Quebrado e as três do salão o veem' --actors pc_dante --witnesses npc_ilka_taverna,npc_saphra_taverna,npc_bruna_taverna --importance 2
set scene.situation 'o PC acabou de entrar n Remo Quebrado; Ilka no balcão, Saphra afinando o alaúde, Bruna jogando dado'
set scene.last_image 'o dado de Bruna parado na mesa, com o seis para cima'
lote
✅ 9 pedaço(s) no T000215
   @0 social «o PC entra n Remo Quebrado»
⏳ pendente (já estava no turno, o retrato da ficha que o dado acabou de rolar, ou o menu que a narração traz): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
⚙️ npc_ilka_taverna: raça escolhida pelo Mestre, sem dado (race_humano); a prosa diz a raça (humano, humana, humanos, humanas)
⚙️ npc_saphra_taverna: raça escolhida pelo Mestre, sem dado (race_elfo); a prosa diz a raça (elfo, elfa, elfos, elfas)
⚙️ npc_bruna_taverna: raça escolhida pelo Mestre, sem dado (race_bestial); a prosa diz a raça (raça bestial, homens-fera, bestial, bestiais)
💗 npc_ilka_taverna: o corpo do gosto do PC, d100 23 contra 30% (improvavel) → SIM: tem o gosto. o build tem o gosto (profile.desire.taste) no grau da faixa, em forma (peso, movimento, roupa que cede), sem a palavra dele; gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
💗 npc_saphra_taverna: o corpo do gosto do PC, d100 61 contra 50% (incerto) → NÃO: sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto
💗 npc_bruna_taverna: o corpo do gosto do PC, d100 85 contra 50% (incerto) → NÃO: sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto
💞 npc_ilka_taverna: interesse pelo PC (CAR 15, incerto 50%), d100 61 → NÃO → nem_nota: nem nota: o resto se conquista por cena (bond_rules)
💞 npc_saphra_taverna: interesse pelo PC (CAR 15, incerto 50%), d100 66 → NÃO → nem_nota: nem nota: o resto se conquista por cena (bond_rules)
💞 npc_bruna_taverna: interesse pelo PC (CAR 15, incerto 50%), d100 21 → SIM → nota: nota o PC: colore a conversa, sem lance
```

```text
$ engine turn add <c> <<lote
npc npc_ilka_taverna 'Vê um freguês novo de branco e vai até ele com a caneca e o preço do dia' --agent-state '{"mood": "ocupada, de olho no troco", "intentions": ["vender o peixe do dia antes que estrague"]}'
npc npc_saphra_taverna 'Continua afinando o alaúde e escuta a conversa do balcão' --agent-state '{"mood": "irritada com a corda nova", "intentions": ["tocar antes do almoço para juntar moedas"]}'
npc npc_bruna_taverna 'Segue no dado com os barqueiros, mas o olho volta duas vezes para o de branco entre uma jogada e outra' --agent-state '{"mood": "ganhando, barulhenta, de olho na porta", "intentions": ["tirar mais uma rodada dos barqueiros"]}'
set narrative <<narração
📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã

O salão do Remo Quebrado é baixo e cheira a peixe frito e cerveja de cevada. No balcão, uma humana de coque atravessado por um lápis conta moedas duas vezes. Perto da lareira, uma elfa de cabelo prateado afina um alaúde e torce a boca a cada corda. Numa mesa do meio, uma bestial ruiva de orelhas de lince sacode o copo de dados contra três barqueiros; entre uma jogada e outra, o olho âmbar dela volta para o de branco, duas vezes, e ela erra a conta do que ganhou.

— Peixe do dia, moço, três cobres com a caneca — diz a do balcão, já empurrando a caneca para ele.

1. Pagar e sentar no balcão
2. Ir à mesa do dado
3. Pedir uma música à elfa
4. Perguntar pela cidade à taverneira
5. Outra ação (descreva)
narração
menu 'Pagar e sentar no balcão' 'Ir à mesa do dado' 'Pedir uma música à elfa' 'Perguntar pela cidade à taverneira' --free
lote
✅ 5 pedaço(s) no T000215, somados ao que já estava (refazer: turn reset)
   @0 social «o PC entra n Remo Quebrado»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
⚙️ npc_ilka_taverna: raça escolhida pelo Mestre, sem dado (race_humano); a prosa diz a raça (humano, humana, humanos, humanas)
⚙️ npc_saphra_taverna: raça escolhida pelo Mestre, sem dado (race_elfo); a prosa diz a raça (elfo, elfa, elfos, elfas)
⚙️ npc_bruna_taverna: raça escolhida pelo Mestre, sem dado (race_bestial); a prosa diz a raça (raça bestial, homens-fera, bestial, bestiais)
💗 npc_ilka_taverna: o corpo do gosto do PC, d100 23 contra 30% (improvavel) → SIM: tem o gosto. o build tem o gosto (profile.desire.taste) no grau da faixa, em forma (peso, movimento, roupa que cede), sem a palavra dele; gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
💗 npc_saphra_taverna: o corpo do gosto do PC, d100 61 contra 50% (incerto) → NÃO: sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto
💗 npc_bruna_taverna: o corpo do gosto do PC, d100 85 contra 50% (incerto) → NÃO: sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto
💞 npc_ilka_taverna: interesse pelo PC (CAR 15, incerto 50%), d100 61 → NÃO → nem_nota: nem nota: o resto se conquista por cena (bond_rules)
💞 npc_saphra_taverna: interesse pelo PC (CAR 15, incerto 50%), d100 66 → NÃO → nem_nota: nem nota: o resto se conquista por cena (bond_rules)
💞 npc_bruna_taverna: interesse pelo PC (CAR 15, incerto 50%), d100 21 → SIM → nota: nota o PC: colore a conversa, sem lance
```

```text
$ engine apply <c> T000215
✅ T000215 aplicado → revisão 212
   arquivos: agent_state/npc_bruna_taverna.json, agent_state/npc_ilka_taverna.json, agent_state/npc_saphra_taverna.json, agent_state/world.json, entities/characters/npc_bruna_taverna.json, entities/characters/npc_ilka_taverna.json, entities/characters/npc_saphra_taverna.json, events/S0004.json, knowledge/npc_bruna_taverna.json, knowledge/npc_ilka_taverna.json, knowledge/npc_saphra_taverna.json, knowledge/pc_dante.json, scene.json, turns/T000215.json, memory/episodic/S0004.md, campaign.json
   eventos: E000413
   conhecimento: npc_ilka_taverna K1632 · npc_saphra_taverna K1633 · npc_bruna_taverna K1634 · pc_dante K1635
```
