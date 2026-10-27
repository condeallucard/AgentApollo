# Leva 45: simulação jogada (mestrar com motivo)

## 1. Antes: os últimos turnos reais da klein (o fecho de cada um)

**T000206**

> — Ela disse "ainda". — Sorri para a porta vazia. — Repara que ela disse "ainda".
> Um criado de libré carmesim aparece no batente e se inclina: a mesa sai ao sino, e o herdeiro pode esperar na sala, se quiser, longe do sereno.

**T000207** · ✅ patrono fecha (dentro do limite)

> Do outro lado da mesa, a colher de Mirabel para a meio caminho da boca.
> No parapeito da janela, Apeiron se acomoda de pernas cruzadas e apoia o queixo na mão, como quem pegou o melhor lugar do teatro.

**T000209** · ✅ patrono fecha (dentro do limite)

> Mirabel para de mastigar e olha para o pai. Ela não sabia.
> No parapeito da janela, Apeiron assobia baixinho, um assobio que nenhum dos dois ouve.

**T000210** · ⚠️ PATRON_CLOSING

> No parapeito, Apeiron para de fazer careta para o cervo e inclina a cabeça para Klein. Fala baixo, como se mais alguém pudesse ouvir:
> — Pergunta de urso tem fundo. — Ele estala os dedos. Por um instante, todo o som da sala some: as velas, o garfo no prato, a respiração de Mirabel. Depois volta. — Pronto. Hoje à noite, se alguém mentir na sua cara, você vai ouvir a costura. Só hoje. De graça, que eu estou de bom humor.

**T000211** · ⚠️ PATRON_CLOSING

> No alto do arco, Apeiron se debruça para olhar o peito do guarda e assobia.
> — Olha só. Alguém mandou um termômetro pra você.

**T000214** · ⚠️ PATRON_CLOSING

> No alto do arco, Apeiron cruza as pernas e olha para o lado da cidade alta, onde fica a capela.
> — Agora o termômetro não volta pra casa — comenta. — Quero ver o que quem mandou faz quando perceber.

**T000215** · ⚠️ PATRON_CLOSING

> Na janela, Apeiron está sentado no parapeito, de costas para o rio, olhando a rainha com interesse genuíno.
> — Essa joga xadrez — comenta. — Gostei.

**T000216** · ⚠️ PATRON_CLOSING

> Apeiron desce os degraus ao lado dele, de mãos na nuca.
> — "Eu guardei." — Ri pelo nariz. — Ela vai repetir isso no jantar, aposto. Gente de coroa adora quem não pede nada. Desconfia, mas adora.

**T000217** · ⚠️ PATRON_CLOSING

> Apeiron se acomoda no alto do muro, no mesmo lugar onde Klein sentou ontem, e cruza as pernas.
> — Primeira aula — anuncia. — Pena que ninguém trouxe bolinho.

**T000220** · ⚠️ PATRON_CLOSING

> Mirabel fica de mãos vazias no meio do pátio, com o braço formigando até o ombro. O silêncio dura o tempo de uma respiração.
> No muro, Apeiron faz uma careta solidária e não diz nada, o que, para ele, é muito.

**T000221**

> — Pra quem não quer ser professor, você ensina bem demais. É irritante. — Ele estala os dedos. O som do pátio inteiro some por um instante: as lamparinas, a criada, o vento no telhado. Depois volta. — Toma. Hoje à noite, o próximo passo que você der pra não ser visto, ninguém escuta. Só hoje.
> A porta da casa se fecha atrás de Mirabel. O pátio fica só com Klein, um poste riscado e a noite chegando.

**T000223**

> — Rua cheia de gente querendo coisa — comenta, olhando para baixo. — Só não gasta o meu passo à toa, hein. Ele é pra hoje, não pra fugir de cobrança de boné.
> Duas portas abaixo, numa casa de porta fechada, um homem de porrete no cinto acende a lanterna dele sem olhar para ninguém.

**T000226** · ⚠️ PATRON_CLOSING

> Apeiron, ainda no parapeito, estica os braços para cima até as costas estalarem.
> — Ah. O termômetro não voltou e eles foram procurar o resto. — Ele sorri para o céu cinza. — Bom dia, Guardião.

## 2. Depois: o T000227 jogado pela regra nova

> O jogador (opção 1 do T000226): Pegar um doce de mel do prato e ir com o pajem agora: "Vamos. Você come no caminho? Não? Então eu como os dois."

### turn new (o que o GM via antes de narrar)

```
🌌 Régua do patrono Apeiron, o Ilimitado (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Apeiron, o Ilimitado (npc_apeiron) · divertido · quer: Ver o que Klein faz com a noite livre; Ver o que Milis faz quando o termômetro não voltar · ⏳ sem prazo
      voz: Corrige a gramática de Klein no meio da luta; fala como um professor velho que acha tudo divertido
      lembra: K1044 No escritório de Gerhardt, com Thomas, Walter e Hans: Hans conta o saco de 7 ouros no feno levado à forja de Ossian; Walter, com a licença d… · K1350 No pátio Valdric, o herdeiro encerra a aula dizendo que não é professor, só intrometido; Mirabel diz que ninguém tinha mostrado e deixado el…
   Osric (npc_osric, 63 anos) · humor não gravado · quer: nada gravado
      voz: Pigarreia antes de toda notícia
      lembra: K0719 No jantar, Aurel convoca o conselho da Casa Caelwyn para o dia 9 de manhã, pelo pedido do herdeiro com testemunha; Gerhardt aceita · K0087 Klein espera esparramado com pão doce; Seraphine manda Mirabel entrar, ouve o pedido de falar a sós e leva Liese e Margit
```

### turn add, apply e auditoria

```
✅ 19 pedaço(s) no T000227
   @0 social «No quarto do herdeiro, ao amanhecer,»
   @1 social «Na porta norte do Palácio de»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Palácio de Prata · 🕰️ Dia 18 da primavera de K450, alvorada
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Conde Ulrich Varn (npc_ulrich, 53 anos) · grave · quer: Revistar a porta norte com o Guardião antes da troca, começando por Karl; Trocar a guarda das outras portas em silêncio · ⏳ sem prazo
      voz: Bate a bengala no chão para fechar uma frase
      lembra: K0979 Diante da corte, o Guardião Klein recusa pedir recompensa ('já sofri muito com os meus olhos e com os boatos; nada, paguem os dezesseis ouro… · K1332 No gabinete, o Guardião devolve a escolha à rainha: 'sou só um guardião, e eu guardei'; Ariel guarda o disco de Milis na gaveta como trunfo,…
✅ 1 pedaço(s) no T000227, somados ao que já estava (refazer: turn reset)
   @0 social «No quarto do herdeiro, ao amanhecer,»
   @1 social «Na porta norte do Palácio de»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Palácio de Prata · 🕰️ Dia 18 da primavera de K450, alvorada
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Conde Ulrich Varn (npc_ulrich, 53 anos) · grave · quer: Revistar a porta norte com o Guardião antes da troca, começando por Karl; Trocar a guarda das outras portas em silêncio · ⏳ sem prazo
      voz: Bate a bengala no chão para fechar uma frase
      lembra: K0979 Diante da corte, o Guardião Klein recusa pedir recompensa ('já sofri muito com os meus olhos e com os boatos; nada, paguem os dezesseis ouro… · K1332 No gabinete, o Guardião devolve a escolha à rainha: 'sou só um guardião, e eu guardei'; Ariel guarda o disco de Milis na gaveta como trunfo,…
✅ T000227 aplicado → revisão 222
   arquivos: agent_state/npc_apeiron.json, agent_state/npc_osric.json, agent_state/npc_ulrich.json, agent_state/world.json, entities/characters/npc_karl.json, entities/characters/pc_klein.json, events/S0009.json, knowledge/npc_osric.json, knowledge/npc_ulrich.json, knowledge/pc_klein.json, relationships/npc_ulrich.json, scene.json, turns/T000227.json, world/clock.json, memory/episodic/S0009.md, campaign.json
   eventos: E000349, E000350
   conhecimento: pc_klein K1376, K1379 · npc_osric K1377 · npc_ulrich K1378
🟢 T000227: 100%
📏 média 100% em 1 turno(s)
   (o que a máquina não mede — densidade, voz, escala sentida, as duas faces — vai na rubrica: gm/narration_review.md)
```

### A narração

📍 Porta norte do Palácio de Prata, Ars · 🕰️ Dia 18 da primavera de K450, alvorada · 📅 até o dia 21: caravana de sal · dia 22: treino solitário de Mirabel

Klein tira o guardanapo de linho de cima do prato. Os doces de mel ainda guardam um resto de calor por baixo, onde a louça segurou a noite, e o cheiro sobe antes de ele pegar o primeiro.

— Vamos. — Ele estende o prato para o batente. — Você come no caminho?

O pajem olha o doce. Depois olha Osric, dois degraus abaixo na escada, de capote por cima da camisola, e volta a olhar o chão do quarto. Faz que não com a cabeça, um movimento só, curto.

— Não? — Klein empilha o segundo doce em cima do primeiro. — Então eu como os dois.

Osric pigarreia. Não sai do degrau nem pergunta aonde o herdeiro vai.

— A senhora vai perguntar dos doces, senhor. — Ele desce um degrau para dar passagem. — Dos doces eu sei responder.

A escada de serviço, o pátio de baixo ainda azul, o portão dos fundos que Osric fecha atrás deles com a mão em cima do trinco para não bater. A cidade alta acorda pelos fundos: um padeiro escorando a portinhola do forno com uma acha, duas criadas enchendo baldes no chafariz das tílias. Uma delas para de falar no meio da frase quando o cabelo branco passa, e a outra lhe dá uma cotovelada para que termine a história do irmão. Klein come o primeiro doce na primeira rua e o segundo na segunda. O pajem vai meio passo à frente e, a cada esquina, olha para trás para conferir se o Guardião ainda vem, como quem carrega uma coisa que não é dele e tem medo de perder.

Apeiron vai por cima, pela crista dos muros dos jardins, de braços abertos como numa trave, e pula de um muro para o outro onde a rua alarga, sem barulho nenhum ao cair.

Deste lado, o Palácio de Prata não tem escadaria nem fonte. A porta norte é um arco baixo de pedra cinzenta na muralha, com um portão de carvalho chapeado de ferro aberto pela metade e uma guarita colada à pedra, de onde sai a fumaça de um braseiro. O pajem some pela porta lateral da guarita sem esperar ordem.

Ulrich está encostado no arco, do lado de fora, de gibão cinza-chumbo e sem capa, a barba fina aparada a régua, a bengala de prata fechada na mão e a ponta longe do chão. Os olhos pequenos acham Klein, descem até o resto de mel nos dedos dele e voltam para dentro do arco.

Lá dentro, quatro guardas da noite esperam a troca, de alabarda apoiada no ombro e cara de quem passou a noite em pé. Um velho de bigode ruivo boceja sem cobrir a boca. Dois rapazes discutem baixo quem deve a quem um turno de dia de feira. O terceiro da fila, um homem de uns trinta anos, atarracado, de barba castanha curta, come um pedaço de pão duro e olha a escada por onde a guarda da manhã vai descer.

Ulrich não aponta com o dedo. Vira a bengala na mão, e a ponta de prata fica parada um instante na direção do terceiro da fila.

— Aquele — diz, baixo, sem virar o rosto para Klein. — O rapaz da porta leste me procurou ontem, depois da ceia, com medo de ter falado tarde. Foi esse que ficou a sós com o templário de capa branca depois do culto, há três dias. — A ponta da bengala desce e bate uma vez na pedra. — Quero que o senhor o leia quando ele passar por nós. Antes de qualquer pergunta minha. Pergunta minha ele já espera.

Do pátio de dentro vem a guarda da manhã descendo a escada, botas na pedra e a voz de um sargento contando nomes. Os quatro da noite tiram a alabarda do ombro. O terceiro engole o último pedaço de pão e limpa a mão na cota.

1. [Seis Olhos · CON] Ler o terceiro da fila por trás da faixa quando ele passar, e os outros três junto.
2. Ir até a fila antes da troca, de mãos nos bolsos: "Bom dia, rapazes. Noite comprida?"
3. Ficar encostado no arco ao lado de Ulrich e olhar só com olhos de gente, como um curioso da corte que acordou cedo.
4. A Ulrich, baixo: "E se eu achar alguma coisa nele? Prende agora, ou deixa ele ir à capela contar que ninguém achou nada?"
5. "Três dias, conde. Ele já teve tempo de levar recado. O que mais o rapaz da porta leste contou?"
6. Outra ação (descreva)


## 3. Replay do PATRON_CLOSING (últimos 60 turnos auditados)

- klein (Claude): o patrono fecha 30 turnos; aviso em 24 (T000178, T000181, T000182, T000183, T000184, T000185, T000189, T000190…)
- dante (Grok): o patrono fecha 15 turnos; aviso em 6 (T000089, T000097, T000104, T000107, T000186, T000202)

## 4. O que a simulação pegou (na primeira versão do T000227, jogada à mão)

- O montador recusou a lembrança errada do Osric (K1374 é do Ulrich; a dele é K1373) e o `perceived` em texto.
- **Incoerência do GM:** a primeira versão fazia o Ulrich esconder qual guarda falou com o templário. O 🫂 de quem entra mostrou a intenção gravada dele, "revistar a porta norte com o Guardião, começando por Karl": refeito, ele aponta com a bengala, sem dizer o nome alto (a outra intenção: trocar a guarda em silêncio).
- O terceiro guarda ganhou ficha (`npc_karl`) antes de ser descrito (persistir antes de narrar), e o laço do Ulrich com ele foi gravado (`NPC_TIE_UNRECORDED`).
- Limite conhecido: a fala do patrono num parágrafo sem o nome dele não conta como fecho (T000221).
