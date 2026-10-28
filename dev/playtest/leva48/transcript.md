# Leva 48: simulação jogada (achados do Grok, dante t272 e t287)

Cópia da dante do `origin/mestre-grokbot` em `149d267` (T000235, meio-dia do dia 43, gabinete do visconde).

## 1. T000236: ficar no Solar (conferência antes de decidir)

> O jogador: 2. Ficar no Solar com a casa enquanto Edric vai ao Monte

O 🫂 do `turn new` (sem os laços):

```
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Edric Silverhawk (npc_edric, 53 anos) · decidido · quer: Ir ao Monte Goldhart no dia 44 cedo falar com o Barão sobre a ponte; Saber se Dante vai junto
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Fechar o casamento com os Goldhart (moveu decisão: hoje); intenções da última decisão (hoje)
      voz: Voz que enche o salão; fala em decretos curtos; chama Dante de 'meu terceiro'
      lembra: K1607 A Câmara da Coroa em Ars destituiu o castelão dos Eurus do assento de Wishiru, a pedido da Casa Silverhawk, por roubar a estrada de Vila Alv…
   Bastien (npc_bastien, 29 anos) · cansado, exato · quer: Fechar o livro da portagem sem furo; Uma tranca por dentro · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Fazer o livro do feudo de Vila Alva fechar sem furo (moveu decisão: hoje); intenções da última decisão (hoje)
      voz: Fala de dentro da muralha de Wishiru, polida, rápida quando tem medo; chama todo homem de armas de 'senhor'
      lembra: K1619 Em Ars, a Coroa tirou a Casa Silverhawk da suserania dos Eurus: Vila Alva, o Bosque Cinzento e a Estrada do Sul agora são feudo da Coroa, e …
   Greta Silverhawk (npc_greta, 47 anos) · comovida, decidida · quer: Receber o sangue de Dante hoje à noite, depois do jantar; Olhar Edric à mesa guardando um segredo dele
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: intenções da última decisão (há 1 dia)
      voz: Fala pouco e corta as frases dos outros com um 'naturalmente'
      lembra: K0222 Edric vai nomear Dante herdeiro em Wishiru diante do castelão dos Eurus, e Dante casa com Clara Goldhart
   Hugo Silverhawk (npc_hugo, 25 anos) · aliviado, comovido · quer: Ficar ao lado do Rei; Estar com a mãe quando ela entrar
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G2 Achar e levar ao Rei o nome de gente com habilidade única, de preferên… (moveu decisão: há 18 dias); intenções da última decisão (há 18 dias)
      voz: Provoca em voz alta, para a mesa ouvir; ri da própria piada
      lembra: K1467 Na sala de costura Dante explica que Edric prefere não saber e que só pede lealdade inabalável; Hugo conta à mãe o sangue, a cicatriz e o so…
   Mila (npc_mila, 24 anos) · atenta · quer: Guardar o Rei; Ver o vestido de Isolde pronto · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Guardar Dante (moveu decisão: hoje); G2 Achar e levar ao Rei o nome de gente com habilidade única, de preferên… (moveu decisão: há 18 dias); G3 Ordem do Rei (dia 25): na manhã do dia 26 chega o criado de Ansgar; ni… (moveu decisão: há 18 dias); intenções da última decisão (hoje)
      voz: Fala curto, como relatório; xinga em dialeto do Norte quando se esquece
   Leon Silverhawk (npc_leon, 22 anos) · curioso · quer: Contar as carroças da ponte e o pedágio dos Eurus até o fim da semana · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Paz na casa (moveu decisão: há 19 dias); intenções da última decisão (há 19 dias)
      voz: Fala depressa quando gosta do assunto e baixa os olhos quando há briga
      lembra: K0893 Conselho da Casa Silverhawk no dia 11, porta trancada: Hugo conta o bosque e o marco; Edric abre a guia; Leon confirma que é papel da Casa d…
   Clara Goldhart (npc_clara, 19 anos) · decidida, tocada · quer: Mandar ao pai a carta escrita com a própria letra; Saber o que Dante faz como herdeiro de feudo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Um casamento que seja sociedade e não compra (moveu decisão: há 18 dias); G2 Saber quem é o terceiro filho por trás do rosto bonito (moveu decisão: hoje); intenções da última decisão (hoje)
      voz: Firme e educada, de quem ensaiou e decidiu não parecer ensaiada; seca quando a subestimam
      lembra: K0223 O terceiro filho não veio ao jardim; esperei até o sino do meio-dia · K1692 Dante diz a Clara que quem conta ao Barão Goldhart é ela mesma, não carta da casa nem Ivo
   Mestre Ivo (npc_ivo, 46 anos) · atento · quer: Servir a Clara; Contar a Clara o que ouviu na cozinha se ela perguntar · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Medir a mana de Dante e levar a resposta a quem pediu (moveu decisão: há 18 dias); intenções da última decisão (há 18 dias)
      voz: Fala macio e preciso, com termos de academia; nunca diz 'não sei'
   Otto (npc_otto, 19 anos) · atento · quer: Achar onde se pergunta por gente de rank alto; Guardar a chave da arca do Rei · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Servir Dante e ser o primeiro da casa dele (moveu decisão: hoje); G2 Achar e levar ao Rei o nome de gente com habilidade única, de preferên… (moveu decisão: hoje); G3 Ordem do Rei (dia 25): na manhã do dia 26 chega o criado de Ansgar; ni… (moveu decisão: há 17 dias); intenções da última decisão (hoje)
      voz: Fala baixo e rápido, com um 'meu senhor' que às vezes soa a piada entre os dois
      lembra: K0233 A viscondessa veio sozinha aos aposentos de Dante, recuou e prometeu um conselho curto; vai contar a Hugo esta noite
   Isolde (npc_isolde, 37 anos) · comovida · quer: Que Dante fale com Greta antes do jantar; Guardar o segredo dos brancos · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Proteger Dante da corte da casa (moveu decisão: há 17 dias); intenções da última decisão (há 17 dias)
      voz: Fala baixo e com ironia leve; chama o filho de 'Dan' quando estão a sós
   Aden, o Rei Sem Mãos (npc_aden) · atento · quer: Acompanhar o filho; Dizer ao filho quando o criado de Ansgar estiver perto · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Ver o fim desta vida do filho sem saber qual será (moveu decisão: há 17 dias); intenções da última decisão (há 17 dias)
      voz: Fala em três batidas, baixo e sem pressa; a voz chega à mente de Dante vinda do lugar onde ele está
      lembra: K1680 Aden, no muro do poço, visto só por Dante, faz Dante ver o defeito da espada de Mila
```

O GM decide pelo Edric sem conferir o que ele quer:

```
❌ lote recusado; nada gravado no T000236
❌ [NPC_WANTS_UNCHECKED] linha 6 (npc npc_edric 'Aceita que Dante fique, deixa a casa a cargo dele até voltar, …): npc_decisions[0]: o que npc_edric quer não foi conferido com a história (conferido nunca: G1 Fechar o casamento com os Goldhart (moveu decisão: hoje); intenções da última decisão (hoje)). Antes de usar, confira com o que ele viveu (knows npc_edric): feche o que a história cumpriu ou tornou impossível (op set agent_state/npc_edric goals[id=G…].status done; intenção nova em --agent-state) e marque --checked na decisão (rules/social.json#npc_in_scene.review_days)
```

O GM confere: o G1 (casamento) segue aberto, é ele que leva o Edric ao Monte; o plano era do G2, que a história cumpriu no dia 19, e sai; a intenção 'saber se Dante vai junto' foi respondida agora e troca. Lote de novo, com `--checked`:

```
✅ 13 pedaço(s) no T000236
   @0 social «No gabinete, Dante diz a Edric»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 43 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
✅ T000236 aplicado → revisão 232
   arquivos: agent_state/npc_aden.json, agent_state/npc_bastien.json, agent_state/npc_edric.json, agent_state/npc_hugo.json, agent_state/npc_mila.json, agent_state/world.json, events/S0005.json, knowledge/npc_aden.json, knowledge/npc_edric.json, knowledge/pc_dante.json, scene.json, turns/T000236.json, world/clock.json, memory/episodic/S0005.md, campaign.json
   eventos: E000310
   conhecimento: npc_aden K1727 · pc_dante K1728 · npc_edric K1729
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

- npc_edric: G1 active, G2 done · plano: nenhum · conferido no dia absoluto 162042

### A narração

*Solar Silverhawk, gabinete do visconde · primavera de K450, dia 43 · meio-dia*

Edric espera a resposta com a mão espalmada sobre a folha limpa.

— Fico.

O visconde olha o filho um instante mais do que precisa. Depois assente uma vez, do jeito de quem marca uma coisa feita.

— Bom. O Barão gosta de ver o visconde sozinho. Se eu levo o herdeiro, ele acha que fui mostrar o que ganhei. — Puxa a folha para perto e, desta vez, escreve: duas linhas, a letra grande dele, a pena rangendo. — Parto com o sino da alvorada. Bastien fica com o livro do feudo e responde a você. A casa é sua até eu voltar.

Sopra a tinta. Dobra a folha em três.

— Não mude nada que não se desfaça num dia.

Junto à janela, Aden continua de olhos fechados, a manga vazia pousada no parapeito, o rosto voltado para a estrada do sul como se ela fizesse barulho.

Lá embaixo, no pátio, o treino da tarde recomeça: o estalo seco da madeira, a voz de Hugo contando alto, um palavrão do Norte que só pode ser de Mila. Edric levanta o queixo na direção do som.

— Seu pessoal não para nem para comer. — Quase sorri. — O jantar é na hora de sempre. Quero a casa inteira à mesa na véspera de eu sair.

Ele aperta o anel na cera, entrega a ordem dobrada ao filho, para Bastien, e volta para a janela. Fica ali, ao lado do lugar onde só Dante vê o velho de branco, olhando a mesma estrada.

1. Passar a tarde de uma vez: ver o treino de Otto, Mila e Hugo no pátio, sentar com Bastien no livro do feudo e descer para o jantar da casa
2. Descer ao pátio e entrar no treino ao lado de Hugo, com a espada de Reishi na mão
3. Procurar Clara e contar que Edric parte amanhã cedo para o Monte Goldhart
4. Ficar no gabinete e perguntar a Edric o que ele vai dizer ao Barão sobre a ponte
5. Subir ao quarto e treinar sozinho até o jantar
6. Outra ação (descreva)

## 2. T000237: o turno composto que o menu ofereceu

> O jogador: 1. Passar a tarde de uma vez: ver o treino de Otto, Mila e Hugo no pátio, sentar com Bastien no livro do feudo e descer para o jantar da casa

O 🫂 do `turn new` (o Edric, conferido hoje, já não tem 🔎):

```
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Edric Silverhawk (npc_edric, 53 anos) · satisfeito · quer: Partir ao Monte Goldhart na alvorada do dia 44 e falar com o Barão sobre a ponte e o casamento; A casa inteira à mesa no jantar da véspera
      voz: Voz que enche o salão; fala em decretos curtos; chama Dante de 'meu terceiro'
      lembra: K1607 A Câmara da Coroa em Ars destituiu o castelão dos Eurus do assento de Wishiru, a pedido da Casa Silverhawk, por roubar a estrada de Vila Alv…
   Bastien (npc_bastien, 29 anos) · cansado, exato · quer: Fechar o livro da portagem sem furo; Uma tranca por dentro · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Fazer o livro do feudo de Vila Alva fechar sem furo (moveu decisão: hoje); intenções da última decisão (hoje)
      voz: Fala de dentro da muralha de Wishiru, polida, rápida quando tem medo; chama todo homem de armas de 'senhor'
      lembra: K1619 Em Ars, a Coroa tirou a Casa Silverhawk da suserania dos Eurus: Vila Alva, o Bosque Cinzento e a Estrada do Sul agora são feudo da Coroa, e …
   Greta Silverhawk (npc_greta, 47 anos) · comovida, decidida · quer: Receber o sangue de Dante hoje à noite, depois do jantar; Olhar Edric à mesa guardando um segredo dele
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: intenções da última decisão (há 1 dia)
      voz: Fala pouco e corta as frases dos outros com um 'naturalmente'
      lembra: K0222 Edric vai nomear Dante herdeiro em Wishiru diante do castelão dos Eurus, e Dante casa com Clara Goldhart
   Hugo Silverhawk (npc_hugo, 25 anos) · aliviado, comovido · quer: Ficar ao lado do Rei; Estar com a mãe quando ela entrar
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G2 Achar e levar ao Rei o nome de gente com habilidade única, de preferên… (moveu decisão: há 18 dias); intenções da última decisão (há 18 dias)
      voz: Provoca em voz alta, para a mesa ouvir; ri da própria piada
      lembra: K1467 Na sala de costura Dante explica que Edric prefere não saber e que só pede lealdade inabalável; Hugo conta à mãe o sangue, a cicatriz e o so…
   Mila (npc_mila, 24 anos) · atenta · quer: Guardar o Rei; Ver o vestido de Isolde pronto · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Guardar Dante (moveu decisão: hoje); G2 Achar e levar ao Rei o nome de gente com habilidade única, de preferên… (moveu decisão: há 18 dias); G3 Ordem do Rei (dia 25): na manhã do dia 26 chega o criado de Ansgar; ni… (moveu decisão: há 18 dias); intenções da última decisão (hoje)
      voz: Fala curto, como relatório; xinga em dialeto do Norte quando se esquece
   Leon Silverhawk (npc_leon, 22 anos) · curioso · quer: Contar as carroças da ponte e o pedágio dos Eurus até o fim da semana · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Paz na casa (moveu decisão: há 19 dias); intenções da última decisão (há 19 dias)
      voz: Fala depressa quando gosta do assunto e baixa os olhos quando há briga
      lembra: K0893 Conselho da Casa Silverhawk no dia 11, porta trancada: Hugo conta o bosque e o marco; Edric abre a guia; Leon confirma que é papel da Casa d…
   Clara Goldhart (npc_clara, 19 anos) · decidida, tocada · quer: Mandar ao pai a carta escrita com a própria letra; Saber o que Dante faz como herdeiro de feudo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Um casamento que seja sociedade e não compra (moveu decisão: há 18 dias); G2 Saber quem é o terceiro filho por trás do rosto bonito (moveu decisão: hoje); intenções da última decisão (hoje)
      voz: Firme e educada, de quem ensaiou e decidiu não parecer ensaiada; seca quando a subestimam
      lembra: K0223 O terceiro filho não veio ao jardim; esperei até o sino do meio-dia · K1692 Dante diz a Clara que quem conta ao Barão Goldhart é ela mesma, não carta da casa nem Ivo
   Mestre Ivo (npc_ivo, 46 anos) · atento · quer: Servir a Clara; Contar a Clara o que ouviu na cozinha se ela perguntar · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Medir a mana de Dante e levar a resposta a quem pediu (moveu decisão: há 18 dias); intenções da última decisão (há 18 dias)
      voz: Fala macio e preciso, com termos de academia; nunca diz 'não sei'
   Otto (npc_otto, 19 anos) · atento · quer: Achar onde se pergunta por gente de rank alto; Guardar a chave da arca do Rei · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Servir Dante e ser o primeiro da casa dele (moveu decisão: hoje); G2 Achar e levar ao Rei o nome de gente com habilidade única, de preferên… (moveu decisão: hoje); G3 Ordem do Rei (dia 25): na manhã do dia 26 chega o criado de Ansgar; ni… (moveu decisão: há 17 dias); intenções da última decisão (hoje)
      voz: Fala baixo e rápido, com um 'meu senhor' que às vezes soa a piada entre os dois
      lembra: K0233 A viscondessa veio sozinha aos aposentos de Dante, recuou e prometeu um conselho curto; vai contar a Hugo esta noite
   Isolde (npc_isolde, 37 anos) · comovida · quer: Que Dante fale com Greta antes do jantar; Guardar o segredo dos brancos · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Proteger Dante da corte da casa (moveu decisão: há 17 dias); intenções da última decisão (há 17 dias)
      voz: Fala baixo e com ironia leve; chama o filho de 'Dan' quando estão a sós
   Aden, o Rei Sem Mãos (npc_aden) · atento · quer: Acompanhar o filho; Dizer ao filho quando o criado de Ansgar estiver perto · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: G1 Ver o fim desta vida do filho sem saber qual será (moveu decisão: há 17 dias); intenções da última decisão (há 17 dias)
      voz: Fala em três batidas, baixo e sem pressa; a voz chega à mente de Dante vinda do lugar onde ele está
      lembra: K1680 Aden, no muro do poço, visto só por Dante, faz Dante ver o defeito da espada de Mila
```

```
✅ 21 pedaço(s) no T000237
   @0 social «No pátio, Dante vê o treino»
   @1 social «No gabinete, Dante entrega a Bastien»
   @2 social «No salão, a casa inteira janta»
   @k0 npc_bastien «Edric deixou a casa a cargo»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 43 da primavera de K450, anoitecer · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
⚠️  [NPC_TIE_UNRECORDED] npc_hugo cita npc_otto na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op append relationships/npc_hugo edges '{"to": "npc_otto", "bond": 0-5, "attitude": "…", "wants": "…"}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
✅ T000237 aplicado → revisão 233
   arquivos: agent_state/npc_aden.json, agent_state/npc_bastien.json, agent_state/npc_clara.json, agent_state/npc_edric.json, agent_state/npc_greta.json, agent_state/npc_hugo.json, agent_state/npc_isolde.json, agent_state/npc_ivo.json, agent_state/npc_leon.json, agent_state/npc_mila.json, agent_state/npc_otto.json, agent_state/world.json, events/S0005.json, knowledge/npc_aden.json, knowledge/npc_bastien.json, knowledge/npc_clara.json, knowledge/npc_edric.json, knowledge/npc_greta.json, knowledge/npc_hugo.json, knowledge/npc_isolde.json, knowledge/npc_ivo.json, knowledge/npc_leon.json, knowledge/npc_mila.json, knowledge/npc_otto.json, knowledge/pc_dante.json, scene.json, turns/T000237.json, world/clock.json, memory/episodic/S0005.md, campaign.json
   eventos: E000311, E000312, E000313
   conhecimento: pc_dante K1730, K1734, K1747 · npc_otto K1731, K1742 · npc_mila K1732, K1743 · npc_hugo K1733, K1737 · npc_bastien K1735, K1744, K1748 · npc_greta K1736 · npc_leon K1738 · npc_isolde K1739 · npc_clara K1740 · npc_ivo K1741 · npc_aden K1745 · npc_edric K1746
   ▶ pendente: Mundo fora de cena: 8 turnos de cena sem evento longe do PC (limite 8) — O ancião mais velho (npc_anciao_velho), o ausente que decidiu há mais tempo, age longe do PC com 'initiative' — lance: descobre o que não viu: E000287 «Na primeira hora do dia 39 da primavera, na Câmara da Coroa em Ars, o juiz pergunta ao herdeiro o qu…» (motivo: E000287); grave como ele soube — se contraria o que ele quer, o próximo: avança o próprio plano: Que a casa sobreviva a Wishiru (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés (depois: contato); grave o evento sem o PC (turn add event … --offscreen, sem o PC em actors e witnesses) e o vetor que leva a notícia até ele depois: rumor, testemunha, objeto ou agendado (rules/social.json#npc_initiative)
⚠️  [NPC_TIE_UNRECORDED] npc_hugo cita npc_otto na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op append relationships/npc_hugo edges '{"to": "npc_otto", "bond": 0-5, "attitude": "…", "wants": "…"}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

- npc_otto: G1 active, G2 active, G3 done · plano: nenhum · conferido no dia absoluto 162042
- npc_mila: G1 active, G2 active, G3 done · plano: nenhum · conferido no dia absoluto 162042
- npc_hugo: G1 done, G2 active · plano: nenhum · conferido no dia absoluto 162042
- npc_bastien: G1 active · plano: nenhum · conferido no dia absoluto 162042

### A narração

*Solar Silverhawk, pátio de treino · primavera de K450, dia 43 · tarde*

O pátio está quente de sol e de poeira. Otto e Mila trabalham em fila junto ao muro; Hugo, mais à frente, conta os golpes em voz alta e erra a conta de propósito para ver quem corrige.

Mila é a primeira a ver Dante no alto da escada. Não para o golpe. Termina, recolhe a espada, e só então fala.

— Dois cavalariços no estábulo. O ferreiro na forja. Ninguém de fora desde o meio-dia.

— Ninguém de fora desde *sempre* — diz Hugo, alto, para o pátio ouvir. — Otto! O pé esquerdo. Outra vez o pé esquerdo. Irmão, olha a guarda dele e me diz que eu não tenho razão.

Otto não responde a Hugo. Baixa a espada, limpa a testa com o antebraço e vem até a escada.

— Meu senhor. — O "meu senhor" sai quase rindo, como sempre entre os dois. — A rua de Vila Alva já fala do senhor. Se o senhor deixar, amanhã eu desço e escuto quem fala. E quem tem mão boa.

Atrás dele, Hugo bate a espada de madeira no próprio ombro, esperando a vez dele de ser olhado.

---

*Solar Silverhawk, sala do livro · fim da tarde*

Bastien lê a ordem de Edric duas vezes, a segunda com o dedo correndo debaixo da letra grande do visconde. Depois a guarda dentro do livro, como quem guarda dinheiro.

— Então eu respondo ao senhor herdeiro. — Abre o livro do feudo na folha da semana. — Quatro cobres de portagem. Dez de diária para o menino. O feudo começa a semana devendo seis cobres a si mesmo, e isso é bom, senhor: quem paga o primeiro dia de um ajudante está comprando a ponte, não perdendo dinheiro.

Fecha o livro. Olha para a porta, que não tem nada por dentro além da maçaneta.

— Senhor. A sala do livro não tem tranca por dentro. — Fala rápido, como sempre que pede alguma coisa. — Não peço por mim.

---

*Solar Silverhawk, salão · primavera de K450, dia 43 · anoitecer*

As velas já estão acesas quando Dante desce. A casa inteira está à mesa, como Edric quis: Greta à direita do visconde, Hugo ao lado da mãe, Leon com os olhos no prato até alguém falar de números, Isolde mais adiante, Clara com Ivo de pé atrás da cadeira, Otto e Mila na ponta, sem armas e contando quem entra. Bastien chegou por último e ainda tem tinta no dedo.

No canto, entre a lareira apagada e a janela, Aden está sentado num banco que ninguém trouxe, de olhos fechados, a cabeça levemente inclinada para o barulho dos talheres.

Edric se levanta. Não bate no copo; não precisa. O salão abaixa a voz sozinho.

— Amanhã, na alvorada, eu vou ao Monte. — O copo sobe meio palmo. — Até eu voltar, a casa tem um Silverhawk de pé no pátio. Comam.

Ele bebe e se senta. Os talheres voltam. Do outro lado da mesa, Bastien olha para Dante por cima do pão, e Otto, na ponta, espera a resposta da tarde.

1. Erguer o copo com Edric e dizer à mesa: "Boa estrada, pai."
2. Dizer a Bastien, ali à mesa, que a sala do livro ganha a tranca amanhã
3. Deixar Otto ir a Vila Alva amanhã ouvir quem tem mão boa
4. Sentar ao lado de Clara durante o jantar
5. Comer calado, ouvir a mesa e subir cedo para estar no portão na alvorada
6. Outra ação (descreva)

## 3. O que a simulação pegou

- **Defeito meu, corrigido antes de entregar:** a primeira linha 🔎 repetia as intenções que o 'quer:' já mostra e listava os eventos mais importantes desde a última conferência; para quem nunca foi conferido, isso trazia coisa do dia 2 (Otto, Greta) e pesava o bloco com 11 NPCs. Agora ela mostra cada objetivo com há quanto tempo ele moveu uma decisão: a ordem do dia 25 de Otto e Mila aparece com 17 e 18 dias.
- **Primeira vez é rajada:** sem conferência gravada, todo NPC da cena sai marcado 🔎 (11 aqui). Depois da primeira, só volta a cada 3 dias de jogo, e só recusa quem decide no turno (Leon, Clara, Ivo, Isolde, Greta e Aden ficaram marcados sem custo nenhum, porque não decidiram).
- **O que a conferência achou de verdade na dante:** o plano do Edric ainda era o do G2 cumprido no dia 19; Otto e Mila ainda guardavam o portão para a manhã do dia 26; Hugo ainda queria 'estar com a mãe quando ela entrar'. Fora da simulação, o GM da dante vê no 🫂 a Greta ('receber o sangue de Dante hoje à noite', de 1 dia atrás) e o Aden ('dizer quando o criado de Ansgar estiver perto', de 17 dias), e o 📅 ainda traz o prazo do contrato em Wishiru (SCH0004), que a história parece ter cumprido no dia 19.
- **Turno composto:** o GM ofereceu no menu e só compôs quando o jogador escolheu; as três ações saíram em mini-cenas com fala de cada NPC e o turno parou no jantar, com o pedido da tranca e o de Otto no menu.
- **Avisos que ficaram:** NPC_TIE_UNRECORDED de Hugo para Otto (laço que a dante nunca gravou, anterior a esta leva) e MENU_APPENDED (a narração da simulação vem sem o menu de propósito).
