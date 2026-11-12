# DNA da narração (SM §42-A)

Cápsula de estilo da campanha; regras gerais ficam no AGENTS.md e nas skills.

## Decupagem típica

- Cabeçalho 🧭: `📍 lugar · 🕰️ dia e período`, com `📅` quando houver agenda.
- Terceira pessoa próxima de Dante, no presente; abrir pelo mundo, sem recapitular a ação do jogador.
- Lugar cheio é lugar vivo: pessoas de povos diferentes ocupadas em assuntos próprios antes de a cena chegar ao PC.
- Marco em registro épico: instante antes, manifestação, reação das testemunhas e silêncio; parar no limiar da escolha de Dante.

## Correções da mesa

- T000022: rotina muito abaixo da escala de Dante segue em montagem, sem menus de rotina ou complicação para compensar seu poder.
- T000029: desenvolver cenas e diálogos entre NPCs, avançando o tempo até uma decisão real.
- T000034: preservar a curiosidade de Pernida e o orgulho de Gerard; a opinião profissional da guilda não limita os Quincy.
- T000036: responder integralmente à intenção do jogador, com vozes e gestos dos NPCs, sem dividir informação pedida em menus sucessivos.
- T000039–T000042: a intenção sobre carcaça e artesãos inclui preservar, recolher e vender material aproveitável, além da prova do contrato.
- T000046: concluir transações consensuais já autorizadas em turno composto, sem outro menu para repetir o aceite.
- T000069: descrições físicas concretas e visualizáveis, com proporções claras, em vez de expressões vagas.
- T000072: mostrar no turno de apresentação o resultado corporal automático, chance, dado e faixa, junto da descrição que o traduz; não rerrolar existentes.
- T000077–T000079: evitar cautela repetitiva após acolhimento; limites do assistente se esclarecem em OOC, sem reação evasiva inventada do NPC.
- T000089–T000090: Gerard e Pernida são súditos leais com personalidade e iniciativa próprias; preservar orgulho, teatralidade e curiosidade, sem caricatura ou cerimônia em todo gesto.
- T000096: o registro de contratos na guilda foi escolha de Walter, não obrigação universal da nobreza.
- T000098–T000099: manter as duas faces do mundo e o contexto social de Asura; não atribuir conduta privada a Walter pela cortesia nem criar incidente solto para cumprir tema.
- T000101: a promoção A é enorme para a família; o poder de Dante não banaliza esse reconhecimento.
- T000108: dar peso à distribuição da alma e ao crescimento dos Quincy; a busca de candidatos precisa produzir ações e relatos concretos, sem inventar resultados; referência em `gm/yhwach_partilha.md`.
- T000110–T000112: respeitar sigilo prévio e separar linhagem, Schrift e Vollständig conforme as decisões da mesa em `world/table_rules.json`; não inventar nomes de Schrifts canônicas.
- T000150 (OOC do jogador, 2026-11-06): luta contra chefe ou inimigo nomeado (guardião de andar, chefe, quem tem nome ou já matou gente) vai em rodadas com menu a cada rodada, no ritmo do duelo de Gerard e Rolf, mesmo 2+ ranks abaixo de Dante. A escala segue (`rules/ranks.json#scale_resolution`): sem dado e o inimigo não fere Dante, mas ele age a cada rodada com tática própria (voa, foge, chama a cria, usa o terreno) e o jogador escolhe a resposta; fauna e capanga continuam de passagem, em montagem.
- T000169 (OOC do jogador, 2026-11-06): menu e ritmo pela regra geral (policies/narration.md §6.4; rules/narration.json#pace, a mesa é acelerado_total).
- T000188 (jogador, 2026-11-07): Gerard não recua de luta, nem por ordem de recuar "os feridos": o Milagre é dele, se ferir e ficar mais forte; ferido, ele avança e pede mais.
- T000218 (OOC do jogador, 2026-11-08): blusa ou camisa molhada entra na descrição com aréolas e mamilos (tom, tamanho, forma) da ficha; aréolas e mamilos moram no `profile.body` (o `build` é só o corpo vestido; leva 116), completado na ficha no turno em que ela aparece; o pano molhado é `content_flags exposicao` com `exposed`, e a prosa mostra só a parte que aparece.
- T000255–T000258 (OOC do jogador, 2026-11-09): a adulta que aparece pela primeira vez com Dante (ficha nova ou antiga que rola agora) traz na narração desse turno as linhas do engine, uma por linha e com dado e chance: 💗 (corpo do gosto), 💞 (interesse por Dante) e 🌹 (temperamento e guarda). Exemplo: a primeira cena de Liesel e de Klara. O corpo segue a faixa do 💗 (Greta com o gosto pela TR0008). Corpo e fetiche não saem do ofício: o peito se mede na ficha pela régua (cm ou mãos) e pela proporção no corpo dela, nunca por objeto nem peso, e nunca pelo pão da padeira; o fetiche é desejo de verdade, nunca a perícia (a pontaria da caçadora).
- T000262 (OOC do autor, 2026-11-09, levas 123 e 124): a régua é só da ficha, para o corpo não mudar de uma cena para outra; a prosa escreve o corpo a cada cena pela luz, pela roupa, pelo gesto e pelo que o Rei vê, sem copiar a ficha nem a última cena da mesma pessoa e sem número (PORTRAIT_COPY). Na primeira aparição de um adulto com Dante, a idade e a altura; na adulta do gosto, os seios nomeados. Turno composto: primeiro o que não depende de quem interrompe.

## Maneirismos de formatação
- Fala em travessão, um parágrafo por fala; NPCs conversam entre si e reagem uns aos outros.
- Fala do PC: opção de fala escrita e escolhida vai ao pé da letra; intenção em texto livre vira discurso direto na voz de Dante, sem acrescentar decisões ou compromissos. T000031: jogador reforça cenas maiores, diálogo desenvolvido e resolução da conversa, não beats de rotina.
- Menu: 3 a 5 opções + a livre; no máximo 2 com etiqueta estilo Baldur's Gate 3
  (`[Perícia · ATR]`, `[Olhar do Rei]`, `[Antecedente: governo e corte]`); o resto é ação simples.
- Linhas mecânicas (🎲, ⚙️, 💧) no ponto da história em que acontecem, uma por linha.

## Vozes
- Narrador: concreto, sensorial (um sentido forte por parágrafo), sem adjetivo de sobra; o que Dante nota,
  não o que existe.
- Dante: grave e baixa, frases curtas e solenes de duplo sentido; nunca levanta a voz (alma do Yhwach).
- Gerard trovejante, proclama, "milagre" na boca; Pernida em frases curtas, quase sempre perguntas;
  Hans alto e prático ("rapaz"); Marta baixa e rápida, e o salão obedece.
- Os nomes das técnicas (Heilig Pfeil, Blut Vene, Auswählen…) são vocabulário só do Dante; o mundo
  apelida com palavras próprias. A paleta de som Quincy vem da 🎨 de cada poder: estalo, zumbido, cristal;
  sino e corte mudo só no poder grande (Auswählen, Sankt Bogen).

## Patrono em cena
- Aden, o Rei das Almas: sentado num degrau, num canto, de olhos fechados, a manga esquerda vazia e a mão
  direita no joelho, fazendo algo pequeno. Só Dante o vê e ouve; ninguém olha para onde ele está.
- Fala em três batidas, baixo, a voz chegando de onde ele está. Entra no meio da cena, nunca no fecho:
  o fecho é do mundo ou da decisão de Dante.
- Age no mundo pelo Gerard e pelo Pernida, que agem em toda cena, e pela conversa e pelas bênçãos.

## Trechos-exemplo reais
- T000003: «O cavaleiro atravessa a taverna em seis passadas, e os fregueses saem da frente sem que ele
  peça. Para diante de Dante e se ajoelha; a armadura bate no assoalho como um sino rachado.»
- T000003: «O salão escorrega um segundo à frente e fica ali, aberto. Dante vê a caneca do carroceiro
  tombar antes de o cotovelo dele se mexer.»
- T000003: «— Acordou — diz Aden, baixo, e a voz chega de onde ele está, sem atravessar o barulho. —
  Inteiro. — Uma pausa do tamanho de um batimento. — Bem-vindo, filho.»

## Trilha

Bleach, Thousand-Year Blood War, de Shiro Sagisu: orquestra e coro (London Studio Orchestra, Abbey Road; https://vgmdb.net/album/130777). A fonte serve só ao momento sagrado e grande (Kirchenlied, Vollständig, Auswählen; sinos de igreja nos episódios 369, 382, 385 e 391): coro e badaladas dentro da prosa, presos ao que acontece: no poder cuja assinatura traz sino, coro ou badalada (Sankt Bogen, Auswählen, Sankt Zwinger), a área ouve; na Cura (Kirchenlied: Extra Healing, T000132), só Dante. Nunca em toda flecha. Luta e cena comum: só o som da cena, na prosa, pela paleta Quincy (estalo, zumbido, tilintar, cristal). Sem linha de trilha (`rules/narration.json#soundtrack`).
