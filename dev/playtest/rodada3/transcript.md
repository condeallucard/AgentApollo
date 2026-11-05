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

**Placar:** turnos 14/30 · estações fechadas 0/8 · retcons 0/2 · atritos 18 · OOCs do jogador 2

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

## Retomada (2026-11-02, chat Dev novo)

- **Trava retirada pelo autor** (`programa.md` §9): o que for g2–g3 se corrige já, no meio do episódio. A
  auditoria é conjunta, Dev e Designer (`dev/recado-designer-1.md`). Correção que entra na cópia leva a nota
  "corrigido no T…" aqui, para o auditor separar o antes e o depois.
- **Cópia remontada** do snapshot (`copia/rei_que_delega`) com o engine de hoje, 61 levas depois do T07. O
  `validate` reprovou 7 `SCHEMA` no mapa político: o setup do GM (`mundo.py`) gravou `scale` em texto livre
  ("reino_pequeno", "fé mundial", "casa"). O turno meta `T000010` (não conta nos 30) trocou as escalas, gravou
  `profile.topics` dos 7 NPCs em cena (tirados do que eles já mostraram) e deu a espada ao Kurt. Ficaram os
  avisos `WORLD_LAYERS` (potências sem rosto, ferida e relógio) e `POWER_BELOW_DIAL` (o PC Santo fica abaixo do
  piso de hoje do dial overpower, que é Rei), anotados para a auditoria.
- **Jogador novo:** o subagente de outubro não existe nesta sessão. O novo (mesma definição `jogador-cego`)
  recebeu, na ordem: a proposta e a resposta da sessão zero, o "anteriormente" abaixo, a narração do T07 e a
  resposta dele (a do T08) na íntegra, e a narração do T08.

> **Anteriormente (resumo do GM, o que o jogador novo recebeu no lugar do T01–T06):** Dia 1 da primavera de
> K450, a primeira audiência pública do seu reinado, no Paço de Brennvald. Antes de subir ao trono, você ouviu
> Isolde: agentes de Markien no Vau e a cadeira vazia da Casa Blackboar. Mandou vigiar os Blackboar sem agir, e
> ninguém age contra eles sem avisá-lo antes, nem Isolde nem Kurt. Criou o arquivo escrito da Inteligência
> (data, fonte e confiança de 1 a 5 em cada informação), para que o saber sobreviva à ministra e ao rei; Isolde
> vai pôr alguém dentro da casa de campo dos Blackboar. Na audiência, pôs o povo antes da Igreja: o cônego
> Theodric, de Milis, que veio pedir a unção do rei, espera o fim das petições, e a carta lacrada dele está
> dentro do livro de Hilda. Você sentou sem coroa. Ulrich do Vau, barqueiro, pediu que o barco do Vau pague o
> mesmo pedágio que o de Shirone: você decretou que o desconto do tratado vai com a carga, não com o casco, com
> papel em duas vias, e prometeu em público rever o pedágio com Ulrich e Hilda no fim da primavera e voltar atrás
> em público se a conta não fechar. Decretou a medida única do reino (alqueire, vara e peso), com o alqueire do
> moinho de Thal como referência, escolhido pela rainha e pelos moleiros, e prometeu fazer com as próprias mãos os
> padrões de pedra na praça de Brennvald, no cais do Vau e no moinho maior do Vale. Criou o Livro das Petições:
> cada sentença com o seu porquê, caso igual, decisão igual, seja quem for o juiz. Então a viúva Marthe, de um
> guarda morto no inverno, pediu o soldo do marido, e você decretou a Caixa da Guarda.

---

## T08 · `T000011`

### Jogador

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

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 cônego de Milis (depois das petições) · padrões de medida em pedra (o rei) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

O arauto risca a linha do vigésimo com dois traços, como se risca dívida paga, e escreve por cima. A pena range alto no salão parado.

Hilda não espera o arauto terminar. O ábaco corre uma vez, e ela fala sem levantar os olhos.

— Mil e oitocentos a seis pratas, um cinquentavo: vinte e um mil e seiscentos cobres por mês. Sessenta e quatro mil e oitocentos por estação. — As contas de osso param. — Trinta e dois Ouros e meio, Majestade. A conta do senhor está certa. A sobra da primavera volta para oitenta e nove, com a viúva.

⚙️ conta pela ficha do reino: 1.800 guardas × 600 cobres × 1/50 × 3 meses = 64.800 cobres por estação, sem dado (a ministra conta o que está gravado)

Ela fecha o livro sobre o dedo, para não perder a página.

— Mas a garantia não tem teto. — Agora olha para ele. — Num ano de paz, dois ou três nomes. No ano da guerra do Kurt, se forem cem, são cem viúvas a três pratas: quarenta e cinco Ouros por estação, e a caixa só recebe trinta e dois. O tesouro paga a diferença antes do soldo, antes do trigo, antes do senhor. Eu escrevo isso no livro do tesouro, em vermelho, como dívida que ainda não existe.

Kurt ouviu o próprio nome e a palavra guerra na mesma frase. Cruza os braços.

— Se forem cem, a culpa não é da caixa. — Para o rei, mais baixo, com a voz de quartel que ele guarda para o particular: — Benedikt. Os dois das chaves eu faço escolher hoje à noite, no quartel, com a mão levantada. Se eu escolher, vão dizer que é meu dinheiro.

Marthe ainda está de pé diante do estrado, com a criança dormindo no ombro. Ouviu "a viúva Marthe" sair duas vezes da boca do arauto e não sabe se pode ir embora. Adelheid resolve por ela: faz um sinal pequeno com a mão do tear para uma criada, que leva a viúva e os filhos para o lado, onde há banco e pão.

💰 tesouro: a parte do rei na Caixa da Guarda sai da despesa (−81 Ouros por estação); fica o soldo da Marthe no primeiro ano, à parte (0,9 Ouro por estação). Sobra prevista da primavera: 89 Ouros
🏛️ Leitura do salão: os guardas na porta trocam um olhar. O cinquentavo é deles, e a chave também. Ulrich, do Vau, cochicha com o barqueiro do lado; a palavra "chave" passa de boca em boca.

O arauto desenrola de novo a lista e lê, depressa, o que falta: o ferreiro quer ferro das pedreiras da Muralha a preço de reino; os moleiros do Vale brigam pela moenda da ponte caída; duas aldeias do Vau disputam o pasto da beira do rio. Na primeira fila, o cônego Theodric segura a carta de Milis com as duas mãos e não pergunta nada.

1. "Ferro, moenda e pasto: Hilda decide pela verba dela e escreve o porquê no Livro. Eu assino à tarde. Agora, o cônego."
2. "Julgo os três agora: o ferreiro paga o ferro com ferramentas para as obras do reino; a moenda fica com quem reconstruir a ponte; o pasto se divide pelo rio. Depois, o cônego."
3. "Cônego Theodric, venha. As petições esperam o senhor."
4. "Encerro a audiência. O que falta vai para o Livro, e o cônego eu recebo no conselho da tarde, com os três ministros."
5. "Kurt, por que esperar a noite? Os guardas que estão neste salão escolhem agora os dois das chaves, na frente do povo."
6. Outra ação (descreva)

*Bastidores: retomada: cópia com o engine de hoje e o turno meta T000010 · `turn new` · `apply` ❌ `NPC_WANTS_UNCHECKED` ×3 (erro do GM: regra nova, conferir o que o NPC quer com a história; os objetivos seguiam valendo) · `apply` ✅ (3 comandos). Sem dado: a ministra conta pelo gravado. Despesa −162.000 cobres; `fundos` refeito (1/50, tesouro garantidor sem teto, chaves com dois eleitos); `TR0006` corrige a `TR0005`. Auditoria: o `domain` dava 149 Ouros de sobra e a Hilda disse 89; os 60 de diferença são os juros de Shirone, que o relatório não somava e o fechamento soma (`INCOERÊNCIA` g2, corrigida no engine antes do T09). Atrito: `SEM_SISTEMA` g2 (garantia do tesouro sem mecânica).*

---

## T09 · `T000012`

### Jogador

> Escolho a **6**.
>
> Benedikt não discute com Hilda. Ele concorda com ela.
>
> — Escreve em vermelho, Hilda, e deixa o vermelho onde todo mundo veja. — Ele fala alto, para o arauto. — Para o Livro: essa dívida que ainda não existe vira regra do reino. Ninguém chama a leva nem manda um homem de Thalmark para uma campanha sem que antes a Fazenda leia em voz alta, no conselho, quanto aquela guerra vai custar à Caixa da Guarda em viúvas e aleijados, e de onde sai esse dinheiro. Isso vale para o Marechal e vale para mim. Se a guerra não cabe na conta da Hilda, o reino não tem como pagar por ela.
>
> Ele levanta um dedo antes que alguém da primeira fila entenda errado:
>
> — Se nos atacarem, a gente defende primeiro e conta depois. Mas a conta vem em três dias, por escrito, no mesmo livro.
>
> Para Kurt, mais baixo, com a mesma voz de quartel que o velho usou:
>
> — Hoje à noite, de mão levantada, como você disse. Amanhã cedo os dois nomes vão para o Livro. E essa regra não é contra você, Kurt. Quando a sua guerra vier, o dinheiro das viúvas já vai estar guardado, e ninguém vai poder dizer que o Marechal levou os homens sem saber o preço.
>
> (As petições do ferro, da moenda e do pasto e o cônego ficam para o próximo turno.)

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 eleição das chaves da Caixa (hoje à noite, quartel) · cônego de Milis (depois das petições) · padrões de medida em pedra (o rei) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

O arauto para com a pena no ar quando ouve "isso vale para mim", e só depois escreve. Escreve devagar, duas linhas a mais que nas outras regras.

Hilda não sorri, mas fecha o ábaco com um estalo seco, que é o mais perto disso que alguém já viu nela.

— Em vermelho e na parede — diz. — Pendurado na porta do tesouro, onde o Marechal passa todo dia.

Kurt demora. O salão inteiro olha para ele, e ele sabe. Quando fala, é alto, para os guardas da porta ouvirem.

— Justo. — Uma pausa. — Então a Hilda lê duas contas no conselho, não uma. Quanto custa a guerra, e quanto custa esperar Markien encher os quartéis de novo. Porque essa segunda conta também tem viúva, Benedikt. Só chega mais tarde.

Os moleiros do Vale batem com a mão aberta no peito, como na coroação. Dois barqueiros do Vau se olham: um rei que pendura a própria guerra na porta do tesouro é coisa que nenhum deles viu.

Atrás do trono, onde ninguém o mandou ficar, uma cabeça de cabelo castanho aparece entre o espaldar e a parede.

— Pai. — Pax tem um parafuso de ferro na mão e a pergunta já pronta. — Por que a guerra tem conta? — Antes que alguém responda: — E por que a viúva vem antes do trigo? E por que o tesouro paga depois, e não antes?

Adelheid não o puxa de volta. Põe a mão no ombro do menino e espera, como o salão inteiro, a resposta do rei.

🏛️ Leitura do salão: o povo ouviu o rei limitar o rei. Os guardas da porta vão contar isso no quartel antes da eleição das chaves.

Na primeira fila, o cônego Theodric endireita a carta de Milis sobre os joelhos. Ainda não pediu nada.

1. "Pax, venha cá." Responder ao filho na frente de todos.
2. "Kurt tem razão: as duas contas, hoje à tarde, no conselho. Hilda, ferro, moenda e pasto são seus, pela verba, com o porquê no Livro. Cônego, agora é a sua vez."
3. "Julgo os três agora: o ferreiro paga o ferro com ferramentas para as obras do reino; a moenda fica com quem reconstruir a ponte; o pasto se divide pelo rio. Depois, o cônego."
4. "Encerro a audiência. O que falta vai para o Livro, e o cônego eu recebo à tarde, no conselho, com os três ministros."
5. "Cônego Theodric, venha. Antes de qualquer pedido, diga: a Igreja de Milis conta os seus mortos?"
6. Outra ação (descreva)

*Bastidores: `turn new` · `apply` ✅ (2 comandos). Sem dado: decreto. `TR0007` (lei do custo da guerra), memória persistente da obrigação do rei. Mundo vivo (3 turnos desde a última iniciativa): Pax sai de trás do trono. Aviso `NPC_TIE_UNRECORDED` (o Pax cita a Hilda nos `topics` que o GM gravou, sem laço; gravado no T10). Atritos: `SEM_SISTEMA` g1 (lei que limita a guerra sem efeito no `war`) e `SISTEMA_RASO` g1 (quanto o rei que limita o rei move o sentimento; repete o T03).*

---

## T10 · `T000013`

### Jogador

> Escolho a **1**.
>
> Benedikt não chama o filho para o colo. Desce um degrau do estrado e se agacha, e assim os olhos dos dois ficam na mesma altura. Fala alto o bastante para o salão ouvir, mas é com o menino que ele fala.
>
> — Me empresta o parafuso.
>
> Pax entrega. Benedikt o vira entre os dedos.
>
> — Quando o seu pai fazia ponte, punha sempre um parafuso a mais do que a conta pedia. Esse a mais não faz nada, nem um dia. Ninguém nota que está ali. Mas no dia em que um dos outros quebra, é ele que segura a ponte, e ninguém cai no rio. — Devolve o parafuso. — O tesouro é esse parafuso a mais. A caixa é dos guardas: eles põem o dinheiro e eles pagam primeiro. O tesouro só trabalha no dia em que a caixa quebrar. Por isso paga depois.
>
> Pax olha o parafuso como se fosse a primeira vez.
>
> — A viúva vem antes do trigo porque o trigo que faltar este ano a gente compra no ano que vem. Mas o marido dela morreu acreditando numa promessa do rei, e ele não pode mais vir aqui cobrar. A promessa feita a quem não pode cobrar é a primeira que se paga. Se o rei não paga essa, ninguém mais acredita em nenhuma outra.
>
> Ele olha por cima do ombro do filho, para Kurt.
>
> — E a guerra tem conta porque gasta gente, e quem decide a guerra quase nunca é quem morre nela. Então quem decide tem que ver o preço antes. O Marechal acabou de dizer uma coisa certa: esperar também tem preço. Por isso a Hilda vai ler as duas contas. — Para Kurt, sem levantar a voz: — As duas, Kurt. Combinado.
>
> Ele se levanta e põe a mão na cabeça do menino.
>
> — Quando você souber contar até cem sem errar, a Hilda te mostra o livro vermelho. Agora fica aí com a sua mãe, quietinho, que o cônego veio de longe.

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 conselho (hoje à tarde: as duas contas de Hilda) · eleição das chaves da Caixa (hoje à noite, quartel) · padrões de medida em pedra (o rei) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

Pax guarda o parafuso no bolso com cuidado, como quem guarda uma coisa que mudou de nome. Volta para trás do trono, mas agora em pé, ao lado da mãe, e conta baixinho nos dedos. Chega ao onze e recomeça.

Kurt ouviu "as duas, Kurt" e faz que sim uma vez, curto. Não diz nada, e para ele isso já é muito.

O cônego Theodric levanta-se do banco. É alto e magro, quarenta e poucos anos, a tonsura ainda marcada de recente, batina de lã branca fina com o selo de Milis bordado em azul no peito. Não pede licença ao arauto. Espera o silêncio vir sozinho, e ele vem.

— Sua Majestade fala a um menino de parafusos e de promessas a quem não pode cobrar. — A voz enche o salão sem esforço, como se o salão fosse uma nave. — A Santa diz o mesmo com outras palavras. A Igreja de Milis cuida de viúva há séculos.

Ele dá dois passos e para à distância certa do estrado.

— Trago carta de um arcebispo. Sua Majestade a guardou sem abrir, e fez bem: carta de Milis se lê sem pressa. Mas o que ela diz eu posso dizer em voz alta, porque interessa a todos os que estão aqui. — Abre as mãos. — A Igreja oferece a Thalmark o que oferece a todo reino que a recebe: um templo em Brennvald, uma escola de cinco anos onde o filho do moleiro aprende a ler e a contar, um orfanato e um hospital com quem cure a febre e a ferida. Os padres pagam a si mesmos. O tesouro de Sua Majestade não põe uma moeda.

Hilda levanta os olhos do ábaco pela primeira vez desde o vermelho.

— E em troca — diz Theodric, sem baixar a voz — a Santa pede três coisas. Que o dízimo dos fiéis vá à Igreja pelas mãos da Igreja. Que o príncipe seja educado na fé. E que Sua Majestade receba a unção. — Ele olha, sem pressa, para a cadeira vazia da Casa Blackboar. — Um rei coroado pela espada é rei até a próxima espada. Um rei ungido por Milis é rei aos olhos de todo o Continente. Inclusive aos olhos de quem hoje não veio.

A mão de Adelheid fecha no ombro de Pax. O menino para de contar.

🏛️ Leitura do salão: metade do salão olhou para a cadeira vazia junto com o cônego. Os moleiros do Vale, que nunca viram um hospital, cochicham a palavra.

1. "Hilda, abra a carta. Quero ler o que o arcebispo escreveu, não o que o cônego lembra."
2. "Templo, escola, orfanato e hospital são bem-vindos, cônego. O dízimo passa pelo Livro e pela conta da Hilda. O meu filho é educado aqui. E a unção eu não compro."
3. "Leve a proposta ao conselho da tarde, cônego. Lá a Hilda lê três contas em vez de duas."
4. "Adelheid. O que a senhora diz?"
5. "Encerro a audiência. Ferro, moenda e pasto vão para a Hilda pela verba, com o porquê no Livro; o cônego e as duas contas, no conselho da tarde."
6. Outra ação (descreva)

*Bastidores: `turn new` · `canon get org_igreja_milis` · `apply` ❌ `SCHEMA` (erro do GM: `attitude` fora da lista) · `apply` ✅ (4 comandos). Sem dado. A oferta do cônego vem do cânone (L-CULT §1.4: orfanatos, escolas de 5 anos, hospital) e da ficha dele (unção, dízimo, príncipe na fé). O GM tirou da narração uma frase que dava ao cônego um saber que ele não tem (a rainha que aprendeu a ler com o rei). Conselho da tarde agendado (`SCH0003`, no 📅). `NPC_STATIC` em Kurt e Adelheid: humor e intenção atualizados. Atritos: `SISTEMA_RASO` g2 (a unção vale legitimidade, que não tem número: nem o rei nem o conselho conseguem pesar a oferta) e `SEM_SISTEMA` g1 (o dízimo recolhido pela Igreja não tem efeito na renda do reino).*

---

## T11 · `T000014`

### Jogador

> Escolho a **6**.
>
> Benedikt não olha para a cadeira vazia. Olha para o cônego, e responde em público, porque foi em público que a pergunta foi feita.
>
> — O senhor disse que um rei coroado pela espada é rei até a próxima espada. Tem razão. Por isso eu passei a manhã escrevendo um livro. — Ele aponta com o queixo para o arauto. — Para o Livro, palavra por palavra, a oferta de Milis e a resposta do rei. A carta a Hilda abre hoje à tarde, no conselho, e o que estiver escrito nela e não tiver sido dito aqui a gente conversa lá.
>
> Ele se apoia no braço do trono.
>
> — Templo, escola, orfanato e hospital: Thalmark aceita, e agradece. Agora, as três coisas.
>
> — O dízimo. A Igreja recolhe com as próprias mãos, como pede. Mas o dízimo que sai de Thalmark fica em Thalmark: paga a escola, o hospital e o orfanato daqui. E uma vez por ano um padre lê na praça de Brennvald quanto entrou e para onde foi, como a Hilda vai fazer com a caixa dos guardas. Quem dá tem o direito de ouvir a conta.
>
> — O meu filho. — A mão de Adelheid continua no ombro do menino; Benedikt não olha para trás. — Vai aprender a fé, sim. Na escola de vocês, no mesmo banco do filho do moleiro, e não num quarto do paço. E vai aprender a contar e a fazer ponte comigo. Educado na fé, sim. Só na fé, não.
>
> — A unção. — Pela primeira vez ele sorri, um sorriso curto. — Eu aceito. No dia em que o hospital curar a primeira febre e a primeira turma da escola ler em voz alta, aqui neste salão, o senhor me unge na praça, com essa gente olhando. Assim a unção fica valendo pelo que a Igreja fez, e não pelo que o rei pagou. Quanto mais cedo a escola abrir, mais cedo eu me ajoelho.
>
> Por fim, para o arauto:
>
> — Escreve também que a resposta é do rei, mas o acordo só vale depois que o conselho ler a carta. Cônego, o senhor está convidado para a tarde.

### Mestre → jogador

📍 Paço de Brennvald, salão de audiências · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 conselho (hoje à tarde: as duas contas de Hilda e a carta de Milis) · eleição das chaves da Caixa (hoje à noite, quartel) · padrões de medida em pedra (o rei) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

O arauto escreve tão depressa que a pena espirra. Quando o rei diz "só na fé, não", ele erra uma letra e não para para corrigir.

Theodric ouve tudo de pé, com as mãos cruzadas sobre o selo azul do peito. Na palavra "unção" o sorriso pequeno volta, e fica.

— Sua Majestade negocia como um mercador de Shirone e fala como um pregador. — Inclina a cabeça. — A Santa gosta de reis que pagam depois do serviço feito: é o contrário do que a maioria pede. A unção depois da primeira febre curada, eu aceito em nome da Igreja, e o povo vai preferir assim. O príncipe no banco do filho do moleiro também aceito. — Uma pausa curta. — É um sermão que eu não saberia escrever.

Ele levanta um dedo, o mesmo gesto que o rei usou com a primeira fila.

— O dízimo que fica em Thalmark não é meu para dar. O arcebispo diz na carta até onde eu posso ir. Leio com Sua Majestade à tarde, e o que não couber nela eu escrevo para Milis hoje mesmo. — Senta-se de novo, com a mesma calma com que se levantou. — Estarei no conselho.

Hilda, sem levantar os olhos, risca alguma coisa no livro do tesouro e escreve por cima. Só quem está ao lado dela vê a palavra: dízimo.

Adelheid não disse nada o tempo todo. Continua sem dizer. Tira a mão do ombro de Pax, põe as duas no colo, sobre o tear parado, e olha para o marido do jeito que olha para um saco de farinha que pesa menos do que o moleiro jurou.

🏛️ Leitura do salão: os moleiros do Vale contam nos dedos o que ouviram. Escola, hospital, orfanato, e o rei que só se ajoelha depois de ver a febre curada. Os barqueiros do Vau vão levar a história rio abaixo antes de anoitecer.

O arauto pigarreia e levanta a lista, agora amassada de tanto ser desenrolada: o ferro do ferreiro, a moenda da ponte caída e o pasto das duas aldeias ainda estão nela. O sol já passou da janela do leste.

1. "Ferro, moenda e pasto: Hilda decide pela verba, com o porquê no Livro, e eu assino à tarde. A audiência está encerrada."
2. "Julgo os três agora: o ferreiro paga o ferro com ferramentas para as obras do reino; a moenda fica com quem reconstruir a ponte; o pasto se divide pelo rio. E encerro a audiência."
3. Encerrar a audiência e chamar Adelheid a sós, antes do conselho.
4. "Mandem chamar Isolde. Antes da tarde quero saber quem, na Igreja, mandou esse cônego, e quem na Igreja não gostaria que ele tivesse vindo."
5. "Sem almoço: conselho agora. A carta, as duas contas e o cônego."
6. Outra ação (descreva)

*Bastidores: `turn new` · `apply` ✅ (2 comandos). Sem dado: o jogador não escolheu teste e quem resiste decide pelo que quer (papel NPC); o cônego aceita a unção depois do serviço e o banco da escola, e o dízimo fica para a carta. Não agendei resposta de Milis: não há rota de Thalmark até lá em `rules/travel.json`, e o mandato do cônego está na carta, que se abre no conselho. Promessa da unção na memória persistente (importância 7). Aviso `NPC_STATIC` na Hilda (o GM não atualizou o humor dela). Sem atrito novo.*

---

## T12 · `T000015`

### Jogador

> Escolho a **3**.
>
> Benedikt viu o olhar. Conhece esse olhar há sete anos.
>
> — Arauto. Ferro, moenda e pasto ficam no Livro com a data de hoje, e são os primeiros de amanhã de manhã, antes de qualquer outro. Quem veio de longe dorme no paço por conta do rei. — Ele se levanta. — A audiência está encerrada.
>
> Espera o salão começar a se esvaziar e se vira para a criada que levou Marthe:
>
> — Leve o príncipe para a cozinha e dê alguma coisa para ele comer. Pax, o parafuso fica com você.
>
> Depois oferece o braço a Adelheid e sai com ela pela porta pequena atrás do estrado, a que dá para o corredor do tear, onde ministro nenhum entra sem bater. Fecha a porta. Não senta. Fala antes que ela precise falar.
>
> — Eu decidi o Pax na frente do reino inteiro sem perguntar à mãe dele. — Diz direto, sem enfeite, do jeito que ele assume um erro de cálculo. — Eu sei. Não vou defender o que eu disse antes de ouvir você. O que foi que pesou errado, Adelheid? O banco da escola, a Igreja, ou ter sido eu sozinho?
>
> E fica quieto, esperando.

### Mestre → jogador

📍 Paço de Brennvald, corredor do tear · 🕰️ Dia 1 da Primavera de K450, fim da manhã · 📅 conselho (hoje à tarde: as duas contas de Hilda e a carta de Milis) · eleição das chaves da Caixa (hoje à noite, quartel) · ferro, moenda e pasto (amanhã cedo, primeiros do Livro) · revisão do pedágio do Vau e juros de Shirone (fim da primavera)

O corredor do tear é estreito e cheira a lã e a sebo de vela. O tear grande ocupa metade dele, com a peça azul da rainha pela metade, e a luz entra por uma seteira só. Do outro lado da porta, o salão esvazia devagar: passos, o arauto mandando os do Vau para as cozinhas, a voz de Kurt chamando dois guardas pelo nome.

Adelheid não senta. Fica de pé ao lado do tear, com uma das mãos no batente, e deixa ele terminar. Quando ele para e espera, ela demora o tempo de uma lançadeira atravessar a peça inteira.

— O banco não. — A voz é direta, com o sotaque do vale que a corte não tirou. — O banco eu teria escolhido. Ele sentado ao lado do filho do moleiro é a melhor coisa que você disse hoje.

Ela passa o polegar num fio solto da peça azul, sem puxar.

— Foi a Igreja e foi você sozinho, as duas coisas juntas. — Agora olha para ele. — Escola de Milis não ensina só a ler, Benedikt. Quem ensina o menino a ler escolhe o que ele lê primeiro. Daqui a dez anos, o padre que sentou na frente dele todo dia vai saber mais dele do que você. Você passou a manhã escrevendo um livro para quem sentar naquele trono depois de você. Eu sei ler, Benedikt. Você me ensinou.

Ela solta o fio.

— Eu não quero tirar o Pax da escola. Quero saber quem é o padre antes de ele entrar na sala. E quero ver a sala. — Uma pausa curta. — E da próxima vez que for o meu filho, você me olha antes. Não depois.

1. "Você escolhe o mestre dele. Vai no acordo com Milis à tarde, com a sua assinatura do lado da minha."
2. "Então vem ao conselho hoje. Não como rainha que assiste: como quem sabe o que essa escola tem que ensinar."
3. "Eu vou embora, sim, Adelheid. Por isso preciso que o que eu deixar aqui funcione sem mim, e você é a primeira coisa que eu deixo."
4. "Isolde vai saber quem é cada padre que pisar nessa escola antes de ele pisar. E você lê o que ela souber."
5. "Você tem razão. Eu devia ter olhado antes."
6. Outra ação (descreva)

*Bastidores: `turn new` · `apply` ✅ (2 comandos). Sem dado: conversa de casal. A Adelheid responde pelo que quer (G1) e pelo que sabe (K0068, o Livro); o GM tirou da narração uma batida na porta (alguém do lado de fora que o estado não tem) e um "todo mundo no paço sabe que você quer ir" (saber que ela não tem gravado). As petições viram o primeiro compromisso de amanhã (`SCH0004`, no 📅). Sem atrito novo.*

---

## T13 · `T000017`

### Jogador

> Escolho a **6**.
>
> Benedikt não discute. Ele faz que sim com a cabeça, devagar, como quem confere um número e acha o erro na própria coluna.
>
> — Você tem razão. Eu devia ter olhado para você antes. Da próxima vez eu olho.
>
> Ele encosta o ombro no batente do outro lado do tear, de frente para ela.
>
> — E o que você disse do padre é verdade para todas as crianças, não só para o Pax. Então eu não quero resolver só o Pax. — Fala mais devagar agora, porque está montando a coisa enquanto fala. — A escola é de Milis, mas as crianças são de Thalmark. Hoje à tarde vai para o acordo uma mesa da escola. Você preside. Junto com você ficam dois pais escolhidos pelos pais dos alunos, de mão levantada, como os guardas vão fazer hoje à noite. Nenhum mestre entra numa sala sem a mesa ter conhecido ele antes. A mesa entra na sala na hora que quiser, sem avisar. E se um mestre ensinar o que não deve, a mesa manda embora e Milis manda outro. A Igreja paga os padres. Quem ensina os filhos do reino, o reino escolhe.
>
> Ele aponta com o queixo para a peça azul no tear.
>
> — E tem uma coisa que você sabe melhor do que eu e do que qualquer padre. Toda criança que sair dessa escola tem que saber fazer conta com os algarismos novos e pesar o alqueire de Thal. Assim nenhum moleiro engana mais nenhuma delas na medida. Quem escreve essa parte do que se ensina é você.
>
> Ele se afasta do batente.
>
> — Vem ao conselho hoje à tarde e assina o acordo do lado da minha assinatura. Ninguém precisa te chamar de rainha que assiste: você vai estar lá por causa da escola. Se o cônego não aceitar a mesa, a gente fica sem escola até ele aceitar.

### Mestre → jogador

📍 Paço de Brennvald, corredor do tear · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 conselho (hoje à tarde: as duas contas de Hilda e a carta de Milis) · ferro, moenda e pasto (amanhã cedo, os primeiros do Livro)

Adelheid escuta com a lançadeira parada na mão. Quando ele fala da mesa, ela não se mexe. Quando chega aos dois pais de mão levantada, os olhos dela vão para a porta do salão, onde o arauto ainda chama os do Vau pelo nome. Quando ele fala do alqueire de Thal, ela baixa a cabeça um instante, e é a primeira vez na manhã que ele a vê sem saber o que fazer com a boca.

Ela é baixa e firme, com os braços fortes de quem ergueu saco de farinha no moinho do pai e passou sete anos no tear; o corpo cheio, sob o vestido de lã do vale, tem a cintura marcada pelo cinto de couro, e ela usa esse vestido e não os da corte. Quando ela levanta a cabeça, as sardas estão mais escuras no rosto vermelho.

Então passa a lançadeira pela peça azul, de um lado ao outro. E outra vez.

— Algarismo e alqueire eu escrevo hoje. — A voz ainda é direta, mas o sotaque do vale ficou mais grosso, como fica quando ela está contente e não quer que se veja. — Com as contas que você me ensinou e o peso que meu pai usava. Criança que sair de lá sabendo isso, nenhum moleiro engana.

Ela bate o pente do tear duas vezes, assentando o fio.

— Mas a mesa não vai para o acordo como pedido. — Agora ela olha para ele. — Se a mesa entrar no papel do cônego, ela vira coisa que Milis deu. E o que Milis dá, Milis tira na próxima carta do arcebispo. Põe no Livro antes do conselho, com a sua letra e a minha embaixo. Caso igual, decisão igual: foi você que disse isso hoje. Aí, quando o cônego abrir a carta, a mesa já é lei do reino, e quem tem que dizer se a escola cabe nela é ele.

A lançadeira passa de novo.

— E eu vou ao conselho. — Ela não tira os olhos do fio. — Sento do seu lado, na mesa. Não no banco de trás.

1. "Arauto! Traz o Livro aqui no corredor. A mesa da escola entra agora, com as duas letras."
2. "No Livro, sim, mas depois de o cônego ler a carta. Antes disso ele pode dizer que eu fechei a porta antes de ouvir Milis."
3. "Escreve você, Adelheid. Eu assino embaixo, e o arauto copia para o Livro antes do conselho."
4. "Então chama o cônego aqui antes. Você queria conhecer o padre: começa por ele, e ele ouve a mesa da sua boca."
5. "Antes do conselho, a gente conta para o Pax. Ele tem que saber da escola por nós, não pelo salão."
6. Outra ação (descreva)

*Bastidores: `turn new` · `turn add` · `apply` ✅ (3 comandos). Sem dado: conversa de casal sem oposição. Adelheid decide pelo que sabe do Livro (K0068, caso igual, decisão igual) e da resposta a Milis (K0122, o acordo só vale depois da carta): aceita presidir, escrever algarismo e alqueire e sentar à mesa do conselho, e pede a mesa no Livro antes da carta. A mesa ainda não é instituição: como ela entra é decisão do rei (o menu). O `profile.build` da Adelheid entrou (`BUILD_MISSING`), e a prosa o usa uma vez. O cabeçalho saiu do 📅 do engine e perdeu a eleição das chaves e a revisão do pedágio, que os cabeçalhos antigos punham à mão e o estado nunca agendou como compromisso; o T14 as agenda. Jogador: um `jogador-cego` novo, com o histórico do que ele viu e disse (sessão zero, anteriormente, T07–T12 e as respostas), sem bastidores. Sem atrito novo.*

*Bastidores (2026-11-05): turno meta `T000016` (não conta nos 30) põe na cópia o motor de instituição: trono (legitimidade 3 de 9), as 3 fontes com número (`roll 1d4` = 2 para as pedreiras), as 6 instituições do Livro (a Caixa com o fundo migrado) e os rostos Arnold Blackboar, Edgar de Markien e o rei Lothar de Valdren. O dízimo, a escola e a mesa da escola entram quando o T13 as fundar. Registro em `dev/achados_feitos.md`.*

*Bastidores: pausa para a auditoria conjunta (Dev e Designer) e as correções. A resposta acima é a ação do T13: uma mesa da escola (a rainha preside, dois pais eleitos, veto e visita sem aviso, a rainha escreve a parte de contas e medidas do que se ensina), que vai ao acordo com Milis no conselho da tarde. Atrito provável: o mesmo `SEM_SISTEMA` de instituição. Nada em voo: o jogador não espera nada além da narração do T13.*

---

## T14 · `T000018`

### Jogador

> Escolho a **6**. É a 1, mas com a lei escrita para valer em mais lugares.
>
> Benedikt solta um riso curto pelo nariz. Ela acabou de ganhar dele usando a regra que ele mesmo inventou de manhã.
>
> — Caso igual, decisão igual. — Ele abre a porta do corredor só o bastante para a voz passar. — Arauto! Traz o Livro aqui, e tinta.
>
> Enquanto espera, fala com ela, baixo:
>
> — Mas se a lei falar só da escola de Milis, o cônego vai ler como porta fechada para Milis, e vai ter razão. Então ela fala de toda escola. Pode ser da Igreja, de uma guilda ou de um velho que ensina as letras num celeiro: qualquer escola que abrir em Thalmark tem a mesma mesa, e todas ensinam o mesmo mínimo. Assim ninguém pode dizer que a regra foi feita contra Milis. Milis só é a primeira a entrar numa regra que vale para todo mundo.
>
> Quando o arauto chega com o Livro aberto nos braços, Benedikt dita devagar, para a pena acompanhar:
>
> — Dia 1 da Primavera de K450. Toda escola que ensinar crianças de Thalmark, seja de quem for, tem uma mesa: um nome do paço e dois pais escolhidos pelos pais dos alunos, de mão levantada. Enquanto a escola não tiver alunos, os dois são escolhidos pelos pais da vila onde ela fica. Nenhum mestre ensina antes de a mesa conhecê-lo. A mesa entra nas salas quando quiser, sem avisar. Se um mestre ensinar o que não deve, a mesa o manda embora, com o porquê no Livro, e quem mantém a escola manda outro. Toda escola ensina o mínimo do reino: contar e escrever com os algarismos novos, e pesar e medir pelo alqueire, pela vara e pelo peso do reino. Quem escreve o mínimo é a rainha. Na primeira escola de Brennvald, o nome do paço é a rainha Adelheid. O porquê: quem ensina uma criança a ler escolhe o que ela lê primeiro. Quem mantém a escola paga o mestre, mas quem decide quem ensina os filhos do reino é o reino.
>
> Ele assina com a letra grande e torta de quem aprendeu a escrever duas vezes, em duas vidas. Depois estende a pena para ela.
>
> — A sua embaixo.
>
> Enquanto ela assina, ele fala da cadeira:
>
> — No conselho, a cadeira do meu lado é sua. E quando o cônego chegar à parte do príncipe e da escola, quem responde é você, não eu. Eu fico quieto e olho para você antes.

### Mestre → jogador

📍 Paço de Brennvald, corredor do tear · 🕰️ Dia 1 da Primavera de K450, manhã · 📅 conselho (hoje à tarde: as duas contas de Hilda e a carta de Milis) · eleição das chaves da Caixa (hoje à noite, quartel) · ferro, moenda e pasto (amanhã cedo, os primeiros do Livro) · revisão do pedágio do Vau (fim da primavera)

O arauto chega com o Livro aberto nos braços e o tinteiro de barro preso ao cinto. Escreve de pé, encostado na parede do corredor, com a pena correndo atrás da voz do rei. Quando o rei diz "seja de quem for", ele para, molha a pena e escreve a frase de novo na margem, maior, como fez de manhã com a lei da guerra.

Adelheid lê antes de assinar. Lê com o dedo, linha por linha, e os lábios mexem sem som no "alqueire, vara e peso do reino". Então assina embaixo da letra torta do marido, com uma letra pequena, redonda e caprichada, de quem aprendeu tarde e treinou à noite.

— Toda escola. — Ela sopra a tinta. — Até o velho do celeiro. O cônego não vai ter do que reclamar, e vai reclamar assim mesmo.

Devolve a pena ao arauto e fica olhando o rei sentado na cadeira do corredor. Demora.

— A escola e o Pax, eu respondo. — A voz é a de sempre, direta, e ela não sorri. — O dízimo e a unção são seus e da Hilda. Não me põe para responder pelo que eu não escolhi.

Ela volta ao tear e passa a lançadeira uma vez, só para assentar o fio que ficou solto.

O arauto fecha o Livro sobre o dedo, faz a mesura curta de quem tem mais três cópias para passar a limpo antes da tarde, e sai. Pela porta entreaberta entra o cheiro do pão das cozinhas e, mais longe, a voz dos guardas no pátio, que já falam da eleição desta noite. A luz da seteira já está quase no chão.

1. "Vamos ao conselho. A mesa grande, a Hilda com as duas contas, o Kurt, o cônego, e você do meu lado."
2. "Antes, a cozinha. A gente come com o Pax e conta da escola."
3. "Arauto, chama a Isolde. Antes da tarde quero saber o que ela sabe desse cônego."
4. "Hilda primeiro, a sós: quero ver as duas contas antes de o Kurt ouvir."
5. "Arauto, leva uma cópia da lei ao cônego agora. Ele lê antes do conselho, e não na hora."
6. Outra ação (descreva)

*Bastidores: `turn new` · `turn add` · `apply` ✅ (3 comandos). Sem dado: lei do rei no Livro. `TR0008` (mesa das escolas, para toda escola do reino) e a instituição `inst_mesa_escolas` (lei, dona Adelheid; perde: Milis). Adelheid assina e responde no conselho pela escola e pelo príncipe; o dízimo e a unção ficam com o rei e a Hilda (K0122). Mundo vivo (4 turnos sem iniciativa, limite 3): as três iniciativas vencidas dos rostos novos, fora de cena e sem rastro ao PC: Arnold convida as quatro casas para jantar no dia 22 (`SCH0007`); Edgar manda um cavaleiro a Valdren com a proposta da companhia, metade de Valdren e metade das casas antigas (`SCH0008`, dia 4); Lothar manda contar os barcos do Vau por bandeira. O 📅 volta a ter a eleição das chaves (`SCH0009`, agora no estado) e a revisão do pedágio (`SCH0002` com agenda). **Narração ainda não enviada ao jogador** (o autor pausou o jogador cego em 2026-11-05). Sem atrito novo.*
