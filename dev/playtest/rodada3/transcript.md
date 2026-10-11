# Piloto da rodada 3 — "O Rei que delega" · transcript do jogador cego

> Para o autor acompanhar pelo painel. Cada turno traz o que o jogador cego respondeu e o que ele viu em
> seguida (cabeçalho, narração, linhas 🎲/⚙️, menu), igual a um jogador real. Os bastidores (comandos do
> engine, atritos anotados) ficam numa linha em itálico no fim do turno.
>
> - **Programa:** [programa.md](programa.md) (revisado pelo autor em 2026-10-11)
> - **Jogador:** subagente `jogador-cego` ([definição](../../../.claude/agents/jogador-cego.md)): o corpo do arquivo
>   é a persona do §4, palavra por palavra; ele não recebe o `AGENTS.md` (`omitClaudeMd`) e só tem uma
>   ferramenta inerte (com zero ferramentas o Claude Code nem abre o agente). Ele vê só o que o GM manda.
> - **Mundo:** cópia isolada `rpg-playtest-rodada3_rei` no scratchpad do chat Dev, campanha `rei_que_delega`,
>   montada por [mundo.py](mundo.py) a partir de [escolhas.json](escolhas.json) (a ficha da sessão zero).
> - **Atritos:** [atritos.jsonl](atritos.jsonl)
> - **Run de 2026-10-11 (chat Dev, sessão `d4800d1f`):** cópia em `C:\Users\Daniel\AppData\Local\Temp\claude\C--Users-Daniel-OneDrive-Documentos-MUSHOKU-TENSEI-RPG\d4800d1f-2b0d-456c-8335-c50ee214b4d5\scratchpad\rpg-playtest-rodada3_rei` · campanha `rei_que_delega` ·
>   agente jogador `ac42ef518e92ae292` (Opus 5.5), continuado por SendMessage.

**Placar:** turnos 7/30 · estações fechadas 0/8 · retcons 0/2 · atritos 12 · OOCs do jogador 2

---

## Sessão zero (não conta nos 30 turnos)

A moldura do programa fica fixa: rei, reino fundado pela força, três ministros leais, herdeiro de 6 anos.
Dentro dela o jogador escolhe como numa mesa real (Criação Express: o GM propõe a ficha inteira numa
mensagem e faz no máximo quatro perguntas).

### Mestre → jogador · proposta (enviada em 2026-10-11)

Bem-vindo à mesa. Você é o único reencarnado deste mundo: nasceu aqui com a memória inteira da vida
anterior. Antes da primeira cena, aqui está o rei que eu proponho. Mude por cima o que quiser; o que você
não comentar fica valendo.

**Vida anterior.** Engenheiro civil e economista de São Paulo. Projetou pontes e redes de saneamento, fez
doutorado em economia do desenvolvimento e assessorou um banco de fomento. Morreu aos 41 anos no
desabamento de uma obra que ele tinha mandado parar. Especialista em dois domínios: **engenharia civil e
saneamento** e **economia e finanças**.

**Quem você é agora.** Benedikt, 28 anos, filho de ferreiro de uma vila do vale que hoje é o seu reino. A
guerra sem fim da Zona de Conflito (o cinturão de reinos pequenos no sul do Continente Central) queimou a
sua vila quando você tinha 15 anos. Você virou mercenário, depois espadachim e mago por conta própria.
Tem 1,93 m, ombros de quem carregou pedra, mãos calejadas, barba castanha aparada rente, olhos
cinza-claros e uma cicatriz no queixo. É pragmático, direto e impaciente com cerimônia.

**O feito.** Em K447, na Noite da Muralha, você ergueu sozinho uma muralha de pedra de nove quilômetros
entre três exércitos que disputavam o vale sem rei. Ao amanhecer, venceu em duelo o capitão de Markien
que tentou passá-la. As vilas o aclamaram, e em K448 você foi coroado. Hoje é o primeiro dia da primavera
de K450.

**Poder (já overpower).**
- **Santo em duas artes:** a espada do estilo Deus-Espada (o golpe mais rápido, ataque total) e a magia
  de terra.
- **Mestre de Todas as Artes** (dádiva suprema): Avançado em todas as outras magias (fogo, água, vento,
  cura, desintoxicação, golpe divino, barreira, invocação), tudo conjurado em silêncio. Você treina sem
  mestre.
- **Corpo Abençoado** (resistência sobre-humana, não adoece, envelhece devagar), **Avaliação** (o olhar lê
  a natureza, a qualidade e a condição de coisas e criaturas), **Mãos Abençoadas** (todo ofício um degrau
  acima do treino) e **Bolso do Viajante** (um inventário dimensional só seu).
- Atributos: FOR 18 · AGI 16 · VIT 18 (22 com o Corpo) · INT 20 · CON 18 · CAR 16. Touki desperto (+2 no
  corpo). PV 160, mana 1.500.

**O reino: Thalmark.** Cerca de 160 mil almas, capital Brennvald. Ninguém discute a sua força; a
legitimidade é outra conversa. As cinco casas antigas o chamam de arrivista e não se ajoelharam na
coroação. O tesouro mal fecha, e há uma dívida com Shirone, o reino aliado ao norte. Markien, o Estado que
vive de vender mercenários, perdeu o mercado com a sua paz.

**A casa.** A rainha Adelheid, filha do moleiro do vale, com quem você se casou em K443, quando ainda era
mercenário. O filho de vocês, Pax, tem 6 anos.

**O conselho:** três pessoas que lhe devem muito e são leais, o que não quer dizer que concordem com tudo.
- **Hilda da Casa da Moeda**, Fazenda: contadora avarenta. Você a tirou de uma escravidão por dívida.
- **Isolde Silverfox**, Inteligência: a primeira a jurar lealdade, antes da coroa. Diz a verdade mesmo
  quando irrita.
- **Kurt Pedrafunda**, Marechal: veterano que desertou de Markien para lutar ao seu lado. Quer guerra cedo.

**Mesa.** Sem deus patrono: você renasceu sem que ninguém explicasse por quê (se quiser um deus que o
escolheu, diga). A narração é em 3ª pessoa, colada no rei. Você vê as rolagens (linhas 🎲 e ⚙️). Para
perguntar como algo funciona, use "OOC:".

**Quatro perguntas** (responda só o que quiser mudar):
1. O nome do rei e do reino: Benedikt, de Thalmark?
2. As duas artes de Santo: espada Deus-Espada e magia de terra? (Outros estilos: Deus-Água, o
   contra-ataque; Deus-Norte, o estilo livre. Outras magias: fogo, água, vento, cura, barreira…)
3. Os domínios da vida anterior: engenharia civil e saneamento, e economia e finanças? Pode trocar ou somar
   um.
4. A mãe do Pax: a rainha Adelheid viva, no paço, ou você é viúvo?

### Jogador

> Gostei do rei. Vou responder às quatro perguntas:
>
> 1. **Nome:** fica Benedikt, de Thalmark.
> 2. **Artes de Santo:** ficam a espada Deus-Espada e a magia de terra. Para quem projetava pontes e redes de
>    esgoto, a magia de terra é a ferramenta mais útil que existe.
> 3. **Domínios:** ficam engenharia civil e saneamento, e economia e finanças. Se a mesa deixar, quero somar um
>    terceiro: **estatística e administração pública**. Penso em censo, cadastro de terras, tabelas de
>    mortalidade para seguros e desenho de burocracias que funcionem sem o rei olhando. No banco de fomento ele
>    vivia mergulhado em planilha de governo, então faz sentido.
>    OOC: o que um domínio faz nas regras? Somar um terceiro custa alguma coisa ou enfraquece os outros dois? Se
>    custar caro, fico só com os dois.
> 4. **Adelheid:** viva, no paço. Um detalhe que eu gostaria de ter: nesses sete anos de casamento ela aprendeu
>    com o Benedikt a ler, escrever e fazer contas com algarismos arábicos. Filha de moleiro, ela entende de
>    grão, de moenda, de pesagem e de como o povo do vale é enganado na medida. Não quero que ela vire ministra
>    por decreto, só que seja alguém com quem ele pode conversar sobre essas coisas.
>
> **Deus patrono:** nenhum. Ele renasceu sem explicação e prefere assim.
>
> O resto fica como você propôs. Pode abrir a primeira cena.

### Contexto que o jogador recebeu (conferido no JSONL do subagente, `agent-ac42ef518e92ae292.jsonl`)

- **Não recebeu** `CLAUDE.md` nem `AGENTS.md` (o `omitClaudeMd` funcionou) nem a memória do projeto.
- **Recebeu** (sem opção de desligar): o **status do git** com as 5 últimas mensagens de commit (citam "jogador
  cego como subagente", "sessão zero de jogador real", "Yhwach"); o **diretório de trabalho**
  (`…\MUSHOKU TENSEI RPG`, que entrega o universo) e o do scratchpad; o **e-mail do autor**; e o texto do
  **hook `SubagentStart` do plugin Ponytail** ("You are a lazy senior developer…"), que é contaminação de
  persona.
- Ferramentas: só a `ToolSearch` inerte; **não a chamou** (a única chamada foi a entrega da resposta).
- Para o auditor: o vazamento é de moldura (sabe que é um teste e o nome do universo), não de regra.

### Mestre · bastidores da sessão zero

*Escolhas gravadas em `escolhas.json` (3º domínio `estatística e administração pública` → investigação e
conhecimento; Adelheid letrada na `origem`); `mundo.py` montou a cópia: `validate` ✅, só `UNUSED_TRAIT`.
`abertura.md` ganhou duas linhas pela ficha (o rei conta cabeças; a tabuinha de algarismos da rainha).
Atrito: `SISTEMA_RASO` g1 (quantos domínios cabem no especialista).*

---

## Abertura (`T000002` da cópia, servida junto com a resposta ao OOC)

### Mestre → jogador

OOC: Um domínio é um saber da vida anterior: dá vantagem (dois dados, fica o melhor) nos testes em que ele é o
que decide, e aparece na narração sem você pedir. Especialista é domínio fundo em poucas áreas; o terceiro sai
da mesma carreira, então entra sem custo e não enfraquece os outros dois.

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 audiência pública (agora) · juros de Shirone e fechamento do tesouro (fim da primavera)

O salão do barão morto ainda cheira a fumaça velha nas vigas negras, mas hoje as portas estão abertas de par em par e o frio da primavera entra junto com o povo: moleiros do Vale de Thal com farinha nas dobras da roupa, barqueiros do Vau de Kessel de botas molhadas, viúvas, um ferreiro com o avental ainda posto. Quando Benedikt entra pela porta lateral, o barulho morre de uma vez. Os do Vale se levantam primeiro, alguns batem com a mão aberta no peito, como se faz para quem ergueu a Muralha; os do Vau levantam um instante depois, olhando para os vizinhos antes.

Ele é a coisa mais alta do salão sem precisar do estrado: um metro e noventa e três de ombros de quem carregou pedra, mãos grandes e calejadas, barba castanha aparada rente, a cicatriz fina no queixo. Veste a lã cinza de sempre e a espada no quadril. A coroa está sobre uma almofada ao lado do trono, onde Hilda a deixou de propósito. Os olhos cinza-claros fazem o que sempre fazem ao entrar num lugar: medem as vigas, a distância até as portas, quem está perto de quem. E contam: umas cento e quarenta cabeças, um terço do Vale, quase nenhuma mulher do Vau.

Ao pé do estrado, Hilda da Casa da Moeda espera com o livro do tesouro aberto contra o peito. É miúda e magra, o cabelo grisalho num coque que não perdoa um fio, os dedos manchados de tinta, o ábaco de osso pendurado no cinto. No pulso esquerdo, meio escondida pela manga, a marca apagada de um selo de escrava.

— Primavera — diz ela, sem bom-dia. — Sete mil e duzentos Ouros de imposto, se o Vale colher o que promete. Sete mil e cinquenta de despesa. Sessenta de juros a Shirone no fim da estação. Sobram noventa, Majestade. Noventa. Um temporal no Vale e não sobra nada.

Kurt Pedrafunda bufa ao lado dela. O marechal é largo como uma porta, a barba ruiva riscada de branco, o nariz quebrado duas vezes, a cota de malha aparecendo por baixo do gibão até no paço. Falta-lhe o dedo mínimo da mão direita; um saquinho de couro balança no pescoço dele quando se mexe.

— Noventa Ouros e Valdren reforçando a margem leste do Vau — resmunga. — Quem paga a guerra que a gente vai ter de qualquer jeito, Hilda?

— Ninguém, porque não vai ter guerra com noventa Ouros.

Mais atrás, encostada numa coluna, Isolde Silverfox não entra na discussão. Alta, o cabelo prateado cortado na altura do queixo, roupa escura de casa pequena, nenhuma joia. Os olhos verdes encontram os do rei por cima da cabeça dos peticionários, e ela inclina a cabeça uma vez, na direção da porta lateral. Quer um momento a sós antes de tudo começar.

À esquerda do trono, num banco baixo, a rainha Adelheid tece. É baixa e firme, o cabelo ruivo-escuro numa trança grossa, sardas no nariz, mãos de tecelã que não param. No banco, ao lado do cesto de lã, uma tabuinha de cera riscada de algarismos, as contas do moinho do pai na letra que ela aprendeu com ele. Não olha para a corte; olha para o encosto do trono, onde aparece um par de joelhos ralados. Pax, seis anos, cabelo ruivo e olhos cinza, está escondido atrás do trono, girando um parafuso de ferro entre os dedos e espiando o salão.

No lado das casas antigas há cinco cadeiras de espaldar alto. Quatro estão ocupadas por senhores de veludo que não se levantaram quando o rei entrou, só endireitaram as costas. A quinta, a da Casa Blackboar, a do javali negro bordado, está vazia.

O arauto bate o cajado no chão e espera.

🏛️ Leitura do salão: o Vale ama o rei da Muralha; o Vau espera para ver o que ganha com ele; as casas antigas vieram, mas não se curvam, e os Blackboar mandaram uma cadeira vazia.

1. Sentar no trono e abrir a audiência: ouvir os peticionários, um por um.
2. "Hilda, antes da porta abrir: me mostre onde estão esses sete mil e cinquenta. Linha por linha."
3. Ir até a porta lateral e dar a Isolde o momento a sós que ela pediu.
4. "Kurt, a guerra fica para depois do almoço. Agora me diga exatamente o que Valdren fez no Vau."
5. Olhar para a cadeira vazia e perguntar ao salão, em voz alta, onde estão os Blackboar.
6. Outra ação (descreva)

---

## T01 · `T000003`

### Jogador

> Escolho a **3**.
>
> Benedikt ergue a mão aberta para o arauto, como quem diz "espera", sem dizer nada. Ao passar por Hilda, bate de leve com dois dedos no livro do tesouro, o que entre os dois quer dizer "guarda, já volto, vamos ver isso linha por linha". Passa ao lado do trono e, sem parar, bagunça o cabelo do Pax atrás do encosto. Depois vai até a porta lateral, onde está Isolde.
>
> Já fora da vista do salão, fala baixo e direto:
>
> — Fala. O que eu preciso saber antes de sentar naquela cadeira?

### Mestre → jogador

📍 Paço de Brennvald, corredor da porta lateral · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 audiência pública (o arauto espera) · juros de Shirone e fechamento do tesouro (fim da primavera)

Atrás do encosto, o riso de Pax escapa antes que ele consiga tapar a boca, e o parafuso de ferro cai e rola pelo estrado com um tinido que o salão inteiro ouve. Adelheid para a agulha no meio do ponto, olha o filho, olha as costas largas do marido, e volta a tecer. Hilda fecha o livro devagar, com o dedo marcando a página, e não tira os olhos da porta lateral.

O corredor é de pedra fria e cheira a cera de vela. Isolde espera de costas para a luz, encostada no batente, e não gasta tempo com reverência.

— Três coisas — diz ela, baixo, em frases inteiras. — A primeira: um homem de Markien foi visto duas vezes na casa de campo dos Blackboar, no fim do inverno. Duas, não três. Não é prova. É o bastante para eu não dormir.

Ela deixa a frase assentar antes da seguinte.

— A segunda: a cadeira vazia não é desfeita, é isca. Se Vossa Majestade mandar a guarda buscar o chefe da casa hoje, na frente do Vale e do Vau, as outras quatro saem daqui dizendo que o rei da Muralha prende nobre por faltar a audiência. É essa história que eles querem levar para fora do reino.

— A terceira: tem um cônego de Milis no salão. Chegou ontem pelo portão do rio, com carta selada e dois criados, e pediu lugar na audiência. Eu mesma o vi entrar. A Igreja não manda cônego para assistir.

Os olhos verdes sobem para os dele e ficam.

— Posso pôr alguém dentro da casa de campo dos Blackboar antes do verão, com a verba que já tenho. Só preciso saber se Vossa Majestade quer saber, ou quer agir. São coisas diferentes, e eu não quero descobrir qual era depois.

Do salão, o cajado do arauto bate no chão uma segunda vez.

1. "Quero saber. Ponha alguém dentro dos Blackboar, e nada de agir sem me avisar."
2. "Quero as duas coisas: saber, e que eles saibam que eu sei."
3. "E o cônego? Na sua leitura, o que Milis quer de mim?"
4. "Kurt sabe do homem de Markien? Não quero que ele ouça isso pelos outros."
5. Voltar ao salão e abrir a audiência sem responder ainda.
6. Outra ação (descreva)

*Bastidores: `turn new` · `knows npc_isolde` · `apply` ✅ (3 comandos). Sem dado: Inteligência resolve sem rolagem (SM 30-A-1). O cônego de Milis entra como gatilho do fio da Igreja (fato novo, Isolde viu). Avisos: `SUMMARY_MAY_LEAK` (esperado: ela contou a dedução) e `NAME_UNREGISTERED` em "Vossa" (falso positivo do "Vossa Majestade"). Atrito: `RECUSA_INDEVIDA` g1 (aviso falso).*

---

## T02 · `T000004`

### Jogador

> Escolho a **1**, com um acréscimo.
>
> Benedikt responde no mesmo tom baixo, sem pressa, mesmo com o cajado batendo do outro lado:
>
> — Quero saber. Ponha alguém dentro dos Blackboar. Ninguém age sem me avisar antes, nem você, nem o Kurt. Rei que age com meia prova vira tirano, e é exatamente essa história que eles querem contar.
>
> Ele olha de relance para a porta, na direção do salão.
>
> — A isca da cadeira eu não mordo. Hoje a cadeira vazia vai ser só uma cadeira vazia: nenhuma palavra, nenhuma guarda.
>
> Depois volta a olhar para ela.
>
> — Mais uma coisa, Isolde, e essa é para durar. Não quero que você me traga só o que escuta. Escreva. Cada informação com a data, a fonte e o quanto você confia nela, de um a cinco. Quero um arquivo, não um ouvido. No dia em que eu não estiver aqui, quem vier depois tem que conseguir ler o que você sabia e por que sabia.
>
> E se vira para voltar ao salão.

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 audiência pública (agora) · juros de Shirone e fechamento do tesouro (fim da primavera)

Isolde não responde de pronto. Olha para ele mais tempo do que costuma, a cabeça um pouco inclinada, como quem pesa uma moeda que não conhece.

— Papel escrito é papel que se rouba — diz por fim. — Faço. Em cifra, numa sala do paço com duas chaves: uma minha, outra sua. — Uma pausa curta. — O homem de Markien, nessa conta, é um três. Visto por gente minha, duas vezes, sem um rosto que eu possa jurar.

Quando ele chega à porta, ela já atravessou o corredor e sumiu, sem barulho, na escada dos criados.

No salão, as cabeças se viram para o rei de uma vez. Os do Vale se ajeitam nos bancos como quem volta a respirar; um barqueiro do Vau cochicha alguma coisa ao vizinho, e os dois olham para a cadeira vazia dos Blackboar, depois para o rei, depois para a cadeira de novo. Hilda abre o livro outra vez no dedo que marcava a página. Kurt cruza os braços.

Perto da segunda coluna, um homem de branco se adianta um passo antes que o arauto abra a boca. Tem quarenta e poucos anos, é alto e magro, de tonsura recente; a batina de lã branca fina leva o selo de Milis bordado em azul no peito, e um anel de prata pesa no dedo de quem segura a carta lacrada com as duas mãos, como se fosse uma relíquia.

— Cônego Theodric, da Igreja de Milis — diz ele ao arauto, alto o bastante para o salão inteiro ouvir, com a voz de quem está acostumado a encher uma nave. — Trago carta para Sua Majestade e peço para ser ouvido antes das petições. O que a Igreja tem a dizer interessa a todos os que estão aqui.

O arauto olha para o rei e espera. Nas cadeiras de espaldar alto, os quatro senhores de veludo se inclinam um pouco para a frente.

🏛️ Leitura do salão: o Vale quer ver o rei sentar; o Vau olha a cadeira vazia e espera o rei olhar também; as casas antigas querem ouvir a Igreja antes do povo.

1. Sentar e conceder: o cônego primeiro, as petições depois.
2. "O povo chegou antes, cônego. O senhor fala depois do último peticionário."
3. Receber a carta lacrada em mãos e lê-la ali mesmo, antes de decidir a ordem.
4. Pegar a coroa da almofada e pô-la na cabeça antes de sentar.
5. "Pax, vem cá. Senta no degrau e assiste."
6. Outra ação (descreva)

*Bastidores: `turn new` · `canon get cult_nomes` · `canon get org_igreja_milis` · `apply` ✅ (4 comandos). Sem dado. O arquivo virou regra de mesa (`TR0001`, escopo do domínio); a pessoa dentro dos Blackboar ficou agendada para o dia 20 (`SCH0001`, sem rolagem, SM 30-A-1). Mundo vivo: 3 turnos sem iniciativa, então o cônego Theodric (NPC novo, com ficha) pede a palavra antes do povo. Atrito: `SEM_SISTEMA` g2 (instituição que guarda saber além da pessoa).*

---

## T03 · `T000005`

### Jogador

> Escolho a **6**, que mistura a 2 e a 3 sem ler a carta agora.
>
> Benedikt vai até o cônego, estende a mão e recebe a carta lacrada com cortesia, sem pressa e sem abrir. Dá uma olhada rápida no selo e entrega a carta a Hilda.
>
> — Seja bem-vindo a Thalmark, cônego Theodric. A Igreja vai ser ouvida, e com atenção. — Ele fala alto, para o salão inteiro. — Mas esta gente chegou primeiro, e tem barqueiro aqui que perde a maré se esperar. A Igreja sabe esperar; Milis espera há séculos. O senhor fala depois do último peticionário. Arranjem um lugar sentado para o cônego, na frente.
>
> Depois sobe ao estrado e senta no trono. A coroa continua na almofada.
>
> — Arauto. O primeiro.

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 audiência pública (agora) · juros de Shirone e fechamento do tesouro (fim da primavera)

Theodric inclina a cabeça, um sorriso pequeno e paciente, e aceita o banco que dois criados arrastam para a frente da primeira fila. Senta com as mãos cruzadas no colo e os olhos na coroa esquecida sobre a almofada. Hilda enfia a carta lacrada entre as páginas do livro do tesouro e fecha o livro em cima dela.

O salão respira de outro jeito. Os do Vale batem a mão aberta no peito, dois, cinco, uma fileira inteira; um barqueiro do Vau solta uma risada curta e leva uma cotovelada do vizinho. Nas cadeiras de espaldar alto, um dos senhores de veludo se inclina para o outro.

— Sem coroa — diz, sem baixar a voz o bastante.

— E sem unção — responde o outro.

O arauto bate o cajado.

— Ulrich, mestre dos barqueiros do Vau de Kessel!

Quem se adianta tem uns cinquenta anos, é baixo e troncudo, o rosto queimado de sol e de vento de rio, a barba grisalha cortada em ponta. As botas ainda pingam no chão de pedra. Torce o gorro de lã nas mãos de dedos grossos, calejados de vara de barca, e para a três passos do estrado, que é onde o povo do Vau acha que se para.

— Majestade. — A voz é rouca, de quem grita de uma margem para a outra. — Quarenta e duas famílias vivem de frete no Vau. Desde o tratado, a barca de Shirone paga meio pedágio, e a nossa paga inteiro. Os mercadores de Shirone deixaram de fretar barco do Vau: trazem os deles, que saem mais baratos. Neste inverno, três famílias venderam o barco. — Aperta o gorro. — Não pedimos esmola. Pedimos pagar o mesmo que paga o estrangeiro.

Hilda se inclina para o trono e fala sem tirar os olhos do livro, baixo, só para o rei:

— O pedágio do Vau dá novecentos Ouros por estação. Trezentos das barcas de Shirone, quatrocentos dos barcos do Vau, o resto de Valdren e de quem passa. Meio pedágio para o Vau custa duzentos por estação. Hoje sobram noventa.

Atrás dela, Kurt resmunga alguma coisa sobre Valdren a cavalo do outro lado do rio. Ulrich espera, o gorro torcido nas mãos.

🏛️ Leitura do salão: o Vale aplaudiu o povo antes da Igreja; o Vau quer ver se o rei paga a conta do próprio tratado; as casas antigas contaram a coroa na almofada.

1. "Hilda, então de onde saem esses duzentos?"
2. "O tratado fica. Mas barco do Vau que levar carga do reino paga meio pedágio, como Shirone."
3. "Mestre Ulrich, quero os números antes: quantos barcos, de quem, quanto cada um levou no inverno. Em dez dias, aqui."
4. [Antecedente: economia e finanças] "E se os barqueiros do Vau se juntarem numa companhia só, com cotas, e disputarem o frete de Shirone no preço?"
5. "Arauto, anote o pedido. Resposta até o fim da estação. O próximo."
6. Outra ação (descreva)

*Bastidores: `turn new` · `domain dom_reino` · `apply` ❌ `HP_DERIVED` (erro do GM: PV do NPC novo fora da VIT) · `apply` ✅ (4 comandos). Sem dado: o rei manda na ordem da própria audiência. Brennvald +2 aprovação e +2 devoção (passo de cabeça); rumor novo nasce em Brennvald. Ulrich do Vau sai do tratado já gravado; o pedágio por origem (900 = 300/400/200) virou fato. Atritos: `SISTEMA_RASO` g2 (quanto uma decisão pública move o sentimento) e `SISTEMA_RASO` g2 (renda sem valor por fonte).*

---

## T04 · `T000006`

### Jogador

> Escolho a **6**. É uma variação da 2, pensada com o domínio de economia e finanças.
>
> Benedikt escuta até o fim. Faz a conta de cabeça antes de abrir a boca e responde para o salão inteiro, não só para Ulrich:
>
> — Mestre Ulrich, o senhor tem razão. O tratado está fazendo o meu próprio povo perder o frete. Mas o problema não é o barco do Vau pagar caro, é o desconto andar no casco e não na carga.
>
> Ele se vira um pouco para Hilda, ainda alto o bastante para todos ouvirem:
>
> — A partir de hoje, o desconto acompanha a carga. Mercadoria de mercador de Shirone paga meio pedágio no Vau em qualquer barco, seja de Shirone, seja do Vau. Se o mercador de Shirone frete um barco do Vau, o pedágio é o mesmo que ele pagaria com o barco dele. Assim o barqueiro do Vau disputa esse frete de igual para igual, no preço e no serviço. Quem conhece o rio são vocês.
>
> Depois volta para Ulrich:
>
> — Para isso valer tem uma condição. Cada carga que passar com desconto leva um papel: o nome do mercador de Shirone, o selo dele, o que vai no barco, quanto e para onde. Uma cópia fica com o coletor do pedágio e outra com o barqueiro. Barqueiro que pegar o desconto com papel falso perde o direito ao desconto, ele e o barco. Carga do reino continua pagando como paga hoje, por enquanto.
>
> E, mais baixo, para Hilda:
>
> — Isso não tira os duzentos do tesouro. Hoje o Vau quase não leva carga de Shirone, então quase não há desconto a dar sobre ela; a carga só troca de casco pelo mesmo preço. Quero esses papéis contados no fim da estação: quantos barcos, quanta carga, de quem. Se a conta não fechar, eu volto atrás em público.
>
> Para encerrar, ainda olhando para Ulrich:
>
> — Vale até o fim da primavera. Depois a gente olha os números juntos, o senhor e a Hilda, e decide se fica.

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 cônego de Milis (depois das petições) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

Ulrich fica um instante parado, o gorro esquecido nas mãos, fazendo a mesma conta com os lábios. Depois solta o ar pelo nariz, meio riso, meio bufo.

— Disputar o frete eu disputo, Majestade. Ninguém conhece aquela água como a gente. — Coça a barba em ponta. — Mas papel… Metade dos meus não escreve o próprio nome.

Hilda já riscou alguma coisa no livro. Não levanta os olhos.

— Não custa os duzentos — admite, seca, como quem entrega uma moeda. — Custa o coletor. O do Vau é um só e escreve devagar.

Do banco baixo, Adelheid fala sem parar a agulha:

— E quem mede o "quanto"? — A voz tem o sotaque do Vale. — O alqueire de Shirone é maior que o nosso, e o do Vau é menor que o do moinho do meu pai. No papel, a mesma carga vira três cargas.

Ninguém responde de pronto. Um moleiro do Vale, na terceira fila, ri alto e cala a boca quando percebe que riu sozinho; dois barqueiros do Vau trocam um olhar de quem já levou desconto na medida a vida inteira.

O arauto aproveita a pausa e lê a lista que tem nas mãos: a viúva de um guarda morto no inverno pede o soldo do marido; o ferreiro do avental quer ferro das pedreiras da Muralha a preço de reino; os moleiros do Vale brigam pela moenda de uma ponte caída; duas aldeias do Vau disputam um pasto de beira de rio. Atrás do último nome, o cônego Theodric endireita as costas.

🏛️ Leitura do salão: o Vau saiu daqui com uma chance, não com uma esmola, e sabe a diferença; o Vale riu da medida porque conhece o golpe; as casas antigas assistem ao rei fazer conta em público.

1. "Adelheid tem razão. O reino vai ter uma medida só: um alqueire e um peso de pedra no Vau e em Brennvald, e todo papel conta por eles."
2. "O coletor escreve as duas vias e cobra um cobre por papel, que fica com ele. Quem quiser, que aprenda a ler com ele."
3. "Arauto: soldo, ferro e moenda vão para Hilda decidir pela verba dela; o pasto, eu julgo depois do almoço. Agora, o cônego."
4. "Hilda, uma terceira via vai para o tesouro. Quero o Vau no seu livro, barco por barco."
5. Encerrar a manhã depois do cônego e chamar o conselho para a tarde: o tesouro inteiro na mesa.
6. Outra ação (descreva)

*Bastidores: `turn new` · `apply` ✅ (2 comandos). Sem dado: decreto do rei. Regra de mesa `TR0002` (pedágio pela carga), revisão agendada para o fim da primavera (`SCH0002`), promessa pública na memória. Fatos novos: as medidas que não batem (saber da Adelheid) e a lista de petições. Ritmo acelerado a pedido do autor: as petições restantes chegam em lista para decisão em bloco. Atrito: `SISTEMA_RASO` g2 (sem regra para o efeito de uma política de pedágio).*

---

## T05 · `T000007`

### Jogador

> Escolho a **1** e acrescento como fazer.
>
> Benedikt olha para a esposa um instante mais do que o necessário. É o olhar de quem acabou de ouvir a melhor pergunta da manhã.
>
> — A rainha tem razão. — Ele diz para o salão. — Uma conta com três alqueires não é conta, é briga. O reino vai ter uma medida só: um alqueire, uma vara e um peso, iguais no Vau, no Vale e em Brennvald. Todo papel, todo imposto e toda venda no mercado contam por eles.
>
> Ele se levanta do trono e desce um degrau.
>
> — E ninguém vai precisar confiar na palavra de ninguém. Eu mesmo faço os padrões em pedra: um alqueire escavado num bloco, uma vara gravada na pedra e um peso de pedra marcado com o selo do reino. Um na praça de Brennvald, um no cais do Vau e um no Vale, ao lado do moinho maior. Quem desconfiar da medida do vizinho leva o saco até a pedra e enche. A pedra não mente, e não se compra a pedra.
>
> Volta-se para Adelheid, já em tom de pedido, não de decreto:
>
> — Você e os moleiros do Vale escolhem o tamanho do alqueire. Vocês conhecem a medida honesta melhor que eu. Eu faço a pedra.
>
> Por fim, para Ulrich:
>
> — E sobre o papel, mestre: quem escreve é o mercador de Shirone, que sabe escrever, e o coletor confere. Ao barqueiro só cabe pôr a marca dele, a que ele quiser. Isso até um barqueiro que não sabe o nome faz.

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 cônego de Milis (depois das petições) · padrões de medida em pedra (o rei) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

As mãos de Adelheid seguem tecendo, mas mais devagar, e um vermelho sobe pelo pescoço sardento até as orelhas. Ela não olha para o marido; olha para a terceira fila.

— O alqueire do meu pai é de carvalho, cintado de ferro, com a marca do meu avô queimada no fundo. Nunca roubou um grão de ninguém. — Ergue um pouco a voz. — Não é?

O moleiro que tinha rido sozinho se levanta, branco de farinha até os cotovelos.

— É o honesto, senhora. O único do Vale. Até o do Vau a gente conferia por ele, quando deixavam.

Uns quantos moleiros batem a mão no peito. No lado do Vau, Ulrich ri de verdade pela primeira vez, uma risada curta e rouca.

— Marca eu faço, Majestade. Uma âncora. Meu avô assinava assim.

Hilda risca uma linha no livro e outra embaixo, como quem fecha uma soma.

— Pedra feita pelo rei não sai do tesouro — diz, para ninguém em especial. — Que fique dito.

Nas cadeiras de espaldar alto, um dos senhores de veludo comenta com o vizinho, alto o bastante:

— Rei pedreiro.

— Rei que conta saco de farinha — devolve o outro, e os dois sorriem.

O arauto pigarreia. Tem a lista das petições ainda na mão, a viúva, o ferreiro, a moenda e o pasto, e olha do rei para o cônego, que espera sentado na primeira fila com a carta de Milis, agora dentro do livro de Hilda.

🏛️ Leitura do salão: o Vale bateu no peito pela rainha tanto quanto pelo rei; o Vau ganhou uma marca de âncora e um lugar no papel; as casas antigas riem do rei que mede farinha, e o riso delas é de quem não entendeu ou não quer entender.

1. "Soldo à viúva, pago pelo tesouro; ferro ao ferreiro a preço de reino; a moenda fica com quem reconstruir a ponte. O pasto eu julgo agora: as duas aldeias que falem."
2. "Arauto: soldo, ferro e moenda vão para Hilda decidir pela verba dela; o pasto, eu julgo depois do almoço. Agora, o cônego."
3. [Antecedente: estatística e administração pública] "Arauto, de hoje em diante cada petição vai num livro: quem, de onde, o que pediu e o que o rei decidiu."
4. "Adelheid, amanhã cedo vamos ao moinho do seu pai. Eu levo a pedra, você leva o alqueire."
5. Encerrar a audiência depois do cônego e chamar o conselho para a tarde: o tesouro inteiro na mesa.
6. Outra ação (descreva)

*Bastidores: `turn new` · `apply` ✅ (2 comandos). Sem dado: decreto. Regra de mesa `TR0003` (medida única), fato do alqueire de Thal, rumor novo, promessa das pedras na memória (a magia entra quando ele fizer as pedras). Atrito: `SEM_SISTEMA` g1 (padronizar pesos e medidas não tem efeito mecânico).*

---

## T06 · `T000008`

### Jogador

> Escolho a **3**, com o domínio de estatística e administração pública, e com um acréscimo que para mim é o ponto principal.
>
> Benedikt ignora o "rei pedreiro" como quem ignora vento e se vira para o arauto:
>
> — Arauto. De hoje em diante, cada petição vai para um livro: quem pediu, de onde veio, o que pediu, o que o rei decidiu e por quê. O porquê é o mais importante. Comece por estas quatro.
>
> Depois fala para o salão:
>
> — Hoje sou eu que julgo. Mas não vou ser eu para sempre, nem quero. Quando vier outra viúva de guarda, outra briga de pasto, outra moenda de ponte caída, quem estiver sentado aqui abre o livro, vê o que foi decidido da última vez e por quê, e decide igual. Caso igual, decisão igual, seja quem for o rei ou o juiz. Assim ninguém precisa ter sorte de pegar o rei de bom humor.
>
> Em voz mais baixa, para Hilda:
>
> — Que o livro tenha cópia. Uma fica com o arauto, a outra com você.
>
> E de volta ao arauto:
>
> — Agora pode chamar. A viúva primeiro.

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 cônego de Milis (depois das petições) · padrões de medida em pedra (o rei) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

O salão demora a entender e entende de uma vez. Um murmúrio corre pelos bancos do Vale e do Vau, de boca em boca, e volta mais alto: caso igual, decisão igual. Nas cadeiras de espaldar alto, o mais velho dos quatro senhores de veludo apoia as mãos nos joelhos.

— Igual para o nobre e para o barqueiro, Majestade? — pergunta, cortês, sem levantar.

Ninguém responde por ele. Hilda escreve "duas cópias" na margem do livro e resmunga que tinta também é dinheiro.

Na primeira fila, o cônego Theodric descruza as mãos.

— Sua Majestade descreve o que a Igreja faz há séculos com o livro da Santa — diz, gentil, para que todos ouçam. — Caso igual, sentença igual. E um livro assim precisa de mãos que escrevam. Milis tem escribas, Majestade. Ensinamos a ler em cinco anos qualquer criança que nos confiem. Ofereço dois, a partir de amanhã, sem custo para o tesouro.

O arauto espera o fim da frase e bate o cajado.

— Marthe, viúva do guarda do Vau!

Ela vem do fundo com uma criança no colo e outra pela mão. Tem uns trinta anos, é magra e de ombros caídos, o lenço preto amarrado sob o queixo, as mãos vermelhas de lavar roupa em água fria. Para onde Ulrich parou, a três passos do estrado, e não sabe o que fazer com os olhos.

— Majestade. Meu marido era da guarda do Vau. Morreu no inverno, de serviço. Pagavam seis pratas por mês a ele. Desde que ele morreu, não pagam nada a ninguém. — A criança no colo puxa o lenço dela. — Eu lavo roupa. Não dá.

Kurt dá um passo à frente antes que alguém pergunte.

— Era dos meus — diz, e a voz grossa de quartel sai mais baixa que de costume. — Patrulha da noite. O gelo cedeu no meio do Vau e levou ele e o cavalo. Não tem viúva de guarda com soldo neste reino, Benedikt. Nunca teve. Ninguém pensou nisso.

Hilda não diz nada. Faz a conta no ábaco de osso, uma conta só, e espera.

🏛️ Leitura do salão: o povo está esperando a primeira decisão do livro, porque sabe que ela vale para a próxima viúva; as casas antigas querem saber se "igual" vai chegar até elas; a Igreja ofereceu as mãos que escrevem, e com elas um pé dentro do paço.

1. "O soldo do seu marido segue para você até o menor dos seus filhos fazer catorze anos. E vai para o livro: vale para toda viúva de guarda morto em serviço."
2. "Um ano de soldo, de uma vez, e lugar na guarda para o seu filho quando ele tiver idade."
3. [Antecedente: economia e finanças] "Hilda: um cobre de cada soldo vai para uma caixa da guarda. Guarda morto em serviço, a caixa paga a viúva. Esta primeira, o tesouro paga até a caixa encher."
4. "Cônego, aceito os escribas, mas eles escrevem e ensinam a ler o que eu mandar, e respondem a Hilda."
5. "Senhor, igual para todos. Quando um nobre vier pedir, o livro decide por ele do mesmo jeito." (ao senhor de veludo)
6. Outra ação (descreva)

*Bastidores: `turn new` · `canon` (escolas de Milis) · `apply` ❌ `NPC_DID_NOT_PERCEIVE` (erro do GM: a viúva não estava entre as testemunhas do primeiro evento) · `apply` ✅ (4 comandos). Sem dado. Regra de mesa `TR0004` (Livro das Petições). Mundo vivo: Theodric toma a iniciativa e oferece escribas de Milis. A viúva Marthe é NPC novo, com ficha. Soldo de guarda fixado pelo GM em 6 pratas por mês. Atritos: `SEM_SISTEMA` g2 (justiça por precedente sem efeito na legitimidade) e `SISTEMA_RASO` g1 (soldo de guarda fora das tabelas).*

---

## T07 · `T000009`

### Jogador

> Escolho a **3**, com o domínio de economia e finanças, e já deixo a regra pronta para o livro.
>
> Benedikt desce do estrado até ficar à altura de Marthe, para ela não ter de olhar para cima. Fala com ela primeiro:
>
> — Seu marido morreu guardando o Vau de todos nós. A senhora não vai lavar roupa para pagar essa conta.
>
> Depois se endireita e fala para o salão. Quem escreve é o arauto.
>
> — Para o livro. A partir de hoje existe a Caixa da Guarda. Todo guarda e todo soldado do reino põe nela um vigésimo do soldo, todo mês, e o tesouro põe outro tanto ao lado. A caixa é deles, não do rei: ninguém tira dela para pagar outra coisa, nem eu. Guarda que morrer em serviço deixa à viúva metade do soldo, todo mês, até o filho mais novo fazer catorze anos. Guarda que ficar aleijado em serviço recebe a mesma metade enquanto viver.
>
> Ele se volta para Marthe:
>
> — A senhora é a primeira, e a caixa ainda está vazia. Então o tesouro paga, a partir deste mês, até a caixa encher. E no primeiro ano o soldo inteiro, as seis pratas, para a senhora se aprumar. Depois fica a metade, como para todas as outras.
>
> Para Kurt, mais baixo:
>
> — Explique isso aos seus homens você mesmo, hoje. Diga que o vigésimo não é imposto: é o que vai cuidar da mulher deles.
>
> Para Hilda, ainda mais baixo:
>
> — Quantos guardas morreram em serviço nos últimos cinco anos? Quero o número, mesmo que seja estimado. É com ele que a gente vê se um vigésimo basta ou se precisa de mais. Conta de caixa de viúva se faz com mortos contados, não com fé.
>
> (OOC: quanto vale uma prata em Ouros e cobres, e quantos guardas e soldados o reino paga? Pergunto para saber se o vigésimo é de verdade um número sensato.)

### Mestre → jogador

OOC: 1 Ouro = 20 pratas = 2.000 cobres, então uma prata vale 100 cobres. O reino paga 1.800 guardas e 120 cavaleiros fixos; a leva de 6.000 só recebe quando é chamada.

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 cônego de Milis (depois das petições) · padrões de medida em pedra (o rei) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

Marthe não chora. Aperta a criança do colo contra o ombro, abre a boca, fecha, e faz com a cabeça um sim curto, duas vezes, como quem confirma uma conta. A outra criança, a da mão, olha para o rei de baixo para cima, de boca aberta.

Kurt passa a mão pela barba ruiva.

— Explico hoje — diz. — Vão resmungar do vigésimo até a primeira viúva receber. Depois param.

Hilda já está com o ábaco. As contas de osso correm duas vezes, e ela fala baixo, só para o rei, sem levantar os olhos.

🎲 2d4 = [1, 4] = 5 — guardas mortos em serviço desde a coroação
⚙️ número que o reino não tinha contado: dado do engine (2d4), em vez de inventado

— Cinco, desde a coroação. Dois anos, não cinco: o reino não tem cinco. Kurt sabe os nomes. — Uma conta, outra. — Mil e oitocentos guardas a seis pratas: o vigésimo deles dá oitenta e um Ouros por estação, e o tesouro põe outros oitenta e um. Seiscentos e quarenta e oito por ano na caixa. Uma viúva a três pratas por mês custa menos de dois Ouros por ano. Mesmo com a caixa cheia de viúvas daqui a dez anos, ela não paga cinquenta. — Agora ela levanta os olhos. — Um vigésimo é demais, Majestade. E a parte do tesouro come oitenta e um dos noventa que sobravam nesta estação. Sobram nove, e o soldo da viúva leva quase um deles.

Kurt ouve o número cinco e não diz nada; o saquinho de couro no pescoço dele para de balançar.

💰 tesouro: a parte do rei na Caixa da Guarda soma 81 Ouros por estação à despesa; o soldo da Marthe, mais 0,9 Ouro (sobra prevista da primavera: de 90 para 8 Ouros)

🏛️ Leitura do salão: a primeira linha do livro é uma viúva de guarda que recebe, e todo guarda do reino vai saber disso antes da noite; as casas antigas fazem as contas do soldo que não é delas.

1. "Então um centésimo. Corrija o livro: um centésimo dos homens e um centésimo do tesouro."
2. "Fica o vigésimo. O que sobrar na caixa vira empréstimo a juro baixo para os próprios guardas."
3. [Antecedente: economia e finanças] "Fica o vigésimo, mas só deles. O tesouro não põe nada; põe a garantia: se um dia a caixa faltar, o tesouro cobre."
4. "Arauto: ferro, moenda e pasto vão para Hilda decidir pela verba dela, com o porquê no livro. Agora, o cônego."
5. Encerrar a audiência depois do cônego e chamar o conselho para a tarde: o tesouro inteiro na mesa.
6. Outra ação (descreva)

*Bastidores: `turn new` · `roll 2d4` (mortos em serviço, número que o estado não tinha) · `apply` ✅ (3 comandos). Despesa da estação +163.800 cobres (parte do tesouro + soldo da viúva); a Caixa da Guarda virou o campo novo `fundos` na ficha do domínio, que o fechamento da estação não processa (o GM vai ter de lembrar). Regra de mesa `TR0005`. OOC do jogador respondido em 2 frases (moeda e tamanho da tropa). Atrito: `SEM_SISTEMA` g2 (caixa de pensão/seguro sem mecânica de fundo).*

---

## T08 · pausado aqui (2026-10-11, pedido do autor)

### Jogador (resposta ao T07, **ainda não processada pelo GM**)

> Escolho a **6**, que é a 3 com o número corrigido pela conta da Hilda.
>
> Benedikt faz a conta junto com ela, de cabeça. Cinco mortos em dois anos dão uns dois ou três por ano. Cada viúva fica uns dez anos na caixa e os aleijados ficam a vida inteira, então em tempo de paz a conta se firma em pouco mais de cem Ouros por ano. O perigo verdadeiro é um ano de guerra.
>
> — A Hilda tem razão, um vigésimo é demais. — Ele fala alto, e o arauto corrige o livro. — Fica assim: os homens põem na Caixa da Guarda um cinquentavo do soldo. O tesouro não põe nada todo mês. O que o tesouro dá é a garantia: se um dia a caixa não tiver com que pagar uma viúva, o tesouro paga, e isso vem antes de qualquer outra despesa do reino, até da minha.
>
> Ele se vira para Kurt:
>
> — Em tempo de paz o cinquentavo sobra. É de propósito. Essa sobra é para o ano em que você tiver a sua guerra, Kurt, porque aí não vão ser cinco nomes. E a leva também entra: quem for chamado põe o cinquentavo enquanto receber soldo, e a viúva dele recebe igual à de um guarda.
>
> Para Hilda, mais baixo:
>
> — A caixa não fica nem com você nem comigo. Os guardas escolhem dois dos deles para guardar as chaves, e você conta o livro dela uma vez por estação, na frente dos dois. O dinheiro é deles; o que é seu é a conta.
>
> E, de volta ao livro:
>
> — A viúva Marthe recebe pela caixa como as outras, a metade, até o filho mais novo fazer catorze anos. O soldo inteiro deste primeiro ano é promessa minha, então quem paga é o tesouro, à parte da caixa. E vai para o livro com o porquê: foi a primeira, e a caixa ainda estava vazia.
>
> (Pela minha conta: 1.800 guardas a um cinquentavo dão uns 32 Ouros por estação, uns 130 por ano, só do bolso deles. A sobra prevista do tesouro volta para perto de 90, menos o Ouro por estação da Marthe. Hilda, confira.)

*Bastidores: piloto pausado para o `/clear` do chat Dev. A resposta acima é a ação do T08; o GM a processa ao
retomar (`dev/session-handoff.md` §3). Nada ficou em voo: o jogador não espera nada além da narração do T08.*
