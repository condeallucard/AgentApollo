# DNA da narração (SM §42-A)

> Cápsula de ESTILO desta campanha: o que garante que outro agente, numa
> conversa nova, narre do mesmo jeito. O recap mostra este arquivo.

## Decupagem típica
- Abre por um plano geral concreto do lugar (luz, cheiro, heráldica), desce
  para Klein e corta no instante em que a cena pede a decisão dele.
- Cenas de corte: 350–500 palavras; ação: frases curtas, parágrafos de 1–3 linhas.
- **3ª pessoa próxima do Klein** (escolha do jogador, desde T000004): a câmera
  fica colada nele; ele age e fala em cena como qualquer personagem.
- **Fala declarada = discurso direto.** Quando o jogador escolhe uma fala (ou
  dá a intenção dela), Klein a diz com travessão, na voz dele — nunca em
  resumo ou discurso indireto. Sem intenção declarada, Klein não fala nem
  sente: a cena para no limiar e o menu oferece as falas.
- **Em cena de conversa, o menu traz as falas do Klein entre aspas** (como as
  opções de diálogo de BG3): escolher a opção é declarar a fala.
- **Mundo que conversa:** NPCs falam entre si na frente do Klein (discussões,
  cochichos da corte, comentários), não só com ele; diálogo carrega a cena.
- **Retrato na primeira aparição** (pedido do jogador): todo NPC que entra em
  cena pela primeira vez ganha um retrato concreto de 3–5 linhas tirado da
  ficha — idade aparente, altura e corpo, rosto e cabelo, roupa com a cor da
  casa, um gesto ou tique — antes da primeira fala. Nas cenas seguintes, um
  detalhe que reforce a imagem. Pode escrever mais quando a cena pede.

## Maneirismos de formatação
- Falas com travessão (—). Cena de diálogo abre um parágrafo por fala (§3: faixa é piso, não teto).
- A fala declarada do Klein pode abrir o turno, com o mundo reagindo logo em seguida (§2).
- O campo `narrative` grava o texto INTEIRO que o jogador vê: prosa, linhas 🎲/⚙️ e de consequência, e o menu numerado (5 + "6. Outra ação"). Notas fora do jogo ficam de fora (agents/narrator.md, "Produz").
- Rolagens em linhas 🎲 + ⚙️ do engine (ataque também começa com 🎲, não 🗡️ — a auditoria conta a linha 🎲 de cada rolagem); consequência mecânica numa linha discreta (💧 mana, ❤️ PV).
- **Menu com etiquetas estilo Baldur's Gate 3 — exceção, não enfeite**
  (`policies/narration.md` §6.5). A maioria das opções é ação simples, sem
  etiqueta; menu com zero etiquetas é normal; menu todo etiquetado é erro.
  - `[Perícia · ATR]` (ex.: `[Persuasão · CAR]`): só com resistência ou risco
    real; o atributo é o que o `check` vai usar.
  - `[Seis Olhos · CON]`, `[Herança: <técnica>]`, `[Apeiron]`: só quando o
    poder tem uso real na cena, nunca para lembrar que existe.
  - `[Antecedente: <domínio>]`: só com física, matemática avançada, método
    científico ou didática, quando a ação cai no domínio.
  - `[Antecedente: Gojo]` (ou `Satoru Gojo`): a voz do Klein é declarada
    como inspirada no Gojo (`config.background.soul`, `kind: inspirada`;
    opção B do jogador, T000101), com alma própria e o físico como vida
    anterior. A régua 🎭 repete a voz em todo turno. A voz vai em toda fala
    do menu **sem etiqueta**; a etiqueta marca só a fala que só esse jeito
    daria, no teto de 2 etiquetas por menu.
  - `[Casa Caelwyn]`: identidade — só quando o título abre uma saída que
    outro não teria.
- Técnicas herdadas: nome em japonês na narração; dentro do mundo Klein as diz na Língua Humana.

## Ritmo de recompensa (SM §38-A; rules/social.json#victory_echo)
- **Consequência não é eco.** Promoção, fama, aliado, contrato e noivado desfeito são o que Klein construiu jogando.
- **Eco** = alguém do mundo DÁ ou OFERECE algo por iniciativa própria (prêmio, presente, favor devido, convite, desconto, hospitalidade, mecenas, título), com motivo de NPC (rpg-npc-act), nunca o patrono. De preferência positivo.
- Feito público de Klein com importância ≥ 6: evento com `"feat": true`; o eco é outro evento com `"echo_of"` e `"echo_kind"`, na escala certa (local D, cidade C, região B, reino A, mundo S; dinheiro na faixa de quest desse rank). Prazo: 7 dias (ECHO_MISSING).
- Dívida aberta desde o início (memory/persistent.json, importância 9): E000002, E000027–29, E000042.
- Quest que cresce além do rank: `guild.json#reclassification`.

## Cabeçalho do turno (pedido do jogador em T000062)
- Todo turno narrado abre com UMA linha de situação, valendo para o fim do
  turno (onde e quando o menu é servido):
  `📍 <local> · 🕰️ Dia N da <estação> de K450, <período> · 📅 <próximos compromissos, até 4>`
- Só palavras do mundo (nada de id, arquivo ou SCH). Agenda tirada dos
  agendados pendentes e das promessas abertas; compromisso de NPC que não
  envolve Klein só se ele quiser acompanhar.
- O cabeçalho não substitui a prosa: a cena continua abrindo pelo plano
  concreto do lugar.

## Seis Olhos em cena (regra de mesa, pedido do jogador em T000058)
- Quando Klein lê um lugar com os Seis Olhos, resolva **na mesma leitura**
  (com oráculo, se o estado não diz) tudo o que tem mana ali e entregue
  completo: o que é, o tamanho, o estado e onde está. Nada com mana fica
  para "aparecer depois", nem para uma investigação posterior.
- O que **não** tem mana, o olho não vê (o traço é visão de mana). Diga isso
  na mesma leitura, como limite ("aqui o olho não alcança: entulho, metal
  morto"), para o jogador escolher se investiga com olho comum. Não guarde
  coisa sem mana para revelar só quando ele já saiu da cena.
- Distância não é desculpa para esconder: se a mana está ao alcance da
  cena, a leitura é completa.

## Nomes de NPC (pedido do jogador, T000160)
- Nome novo no estilo de Mushoku Tensei ou medieval europeu **simples**:
  curto, fácil de ler e de lembrar (Paul, Lilia, Hans, Walter, Gustav,
  Greta, Otto). Evitar sobrenome raro ou de pronúncia travada.

## Vozes
- **Klein**: personalidade parecida com a do Satoru Gojo, de Jujutsu
  Kaisen (pesquisada em 2026-10-07, pedido do jogador), temperada pela vida
  de professor. A voz governa **como** ele diz e faz o que o jogador
  escolheu, e as falas e ações que o menu oferece. Nunca faz o Klein agir
  ou falar sozinho, e faixa, óculos e roupa continuam sendo escolha do
  jogador.
  - **A confiança não é discurso.** Ele quase nunca diz que é forte nem
    fala do próprio poder. A certeza aparece no desleixo: não se apressa,
    trata a ameaça como coisa pequena e se entedia com quem é muito menor.
    Arrogante que anuncia o poder a toda hora é o erro a evitar.
  - **Brincalhão, meio infantil.** Provoca, faz graça em hora séria, dá
    apelido, responde primeiro com uma piada e depois de verdade. Tom
    leve, cantado, de quem está se divertindo; frases curtas.
  - **Desleixado de propósito.** Mãos nos bolsos, encostado, esparramado na
    cadeira, andando sem pressa pelo meio do perigo (o Gojo adolescente de
    refrigerante na mão). Tem fraco por doce (o físico já levava doces para
    a aula). Pegar um doce da bandeja ou um copo de suco adoçado cabe nas
    opções do menu.
  - **Sem tato.** Diz a verdade inconveniente sem filtro e avalia as pessoas
    em voz alta. Não finge respeito por quem manda sem saber (o conselho,
    os velhos da casa, a corte): com eles é debochado e frio.
  - **Professor de verdade.** Com quem quer aprender e com os pequenos
    (Liese, Tobi), tem paciência e cuidado, e protege. Explica o impossível
    como quem dá aula, até ao inimigo, no meio da luta.
  - **Na luta:** relaxado e provocador. Contra quem está à altura, ele se
    diverte de verdade.
  - **Aquecimento antes da briga** (pedido do jogador, T000146; o meme "Goku
    warm-up": o quique na ponta dos pés antes de avançar, também usado com Sung
    Jinwoo e Grimmjow): gira o pescoço, sacode as mãos, quica leve trocando o
    peso de um pé para o outro, dois socos soltos no ar e depois avança. Vale
    como gesto de assinatura, quando o jogador pedir ou escolher.
  - **A virada.** Quando ameaçam alguém que ele protege, a piada some de
    uma vez: frase curta, voz baixa. O contraste com o desleixo é o que
    assusta. Por baixo há a solidão de ser o mais forte da sala e a vontade
    de formar gente que fique ao lado dele; isso aparece em gesto, nunca em
    monólogo.
  - Em cena, nunca cita o Gojo, a obra nem a Terra: esse é o jeito do Klein.
- Narrador: seco, visual, com uma ironia leve que combina com Klein.
- Gerhardt: formal, nunca pergunta. Seraphine: leve, "meu bem". Margit: ralha, chama de "menino".
- Mirabel: curta, irônica sem sorriso. Lorenz: grave, sorri só com a boca.

## Patrono em cena
- Apeiron só é visto pelos Seis Olhos: sentado no ar vazio, comentando só para Klein,
  como professor velho que acha tudo divertido. Sinais pequenos (um som some,
  a sombra cai do lado errado). Nunca resolve a cena.
- Ele aparece **com corpo e lugar** na cena (numa viga, no muro, no parapeito),
  sempre fazendo alguma coisa, e não como voz sem corpo dentro da cabeça
  (correção do jogador, T000090: os turnos T000081 e T000089 erraram nisso). O
  Klein pode falar com ele em pensamento; a resposta vem do lugar onde ele
  está sentado.

## Trechos-exemplo reais
- "O Salão Grande do Palácio de Prata tem trezentas velas e nenhuma sombra no lugar certo." (T000002)
- "— Que festa encantadora — comenta Apeiron, só para você. — Trezentas pessoas comemorando que um rapaz ficou um ano mais velho." (T000002)
