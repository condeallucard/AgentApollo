# Diagnóstico F2 — a página e o mundo vivo (2026-10-27)

> Dados: `klein_caelwyn` até T000226 (disco) e `dante_silverhawk` até T000223
> (`origin/mestre-grokbot` `b44d6c9`). Números de `python3 design/medir.py`; leitura
> integral de 10 turnos de cada mesa e medida de 20. Medidas grosseiras: servem para
> comparar antes e depois.
>
> **Cuidado de leitura:** os turnos da Klein (até 10:11 de 27/10) são **anteriores** às
> levas 44–46 do DEV (menu com 🚪, patrono por gatilho, patrono calado). Os do Dante a
> partir do T000210 já são posteriores. Parte do que falta no Klein pode já estar coberta.

## 0. Em cinco linhas

1. **O mundo é uma casa.** 76% de tudo o que aconteceu com o Dante e 46% com o Klein foi no
   solar do PC. São 8 e 16 lugares no ledger, e 3 e 2 facções no mapa político, todas casas
   em volta do PC. Os 13 fios das duas mesas são todos sobre o PC.
2. **O tempo não anda.** Mais de 200 turnos cobriram 25 e 18 dias de jogo. Os relógios dos
   fios têm cadência de 7 a 45 dias: o mundo é calibrado em dias e o jogo anda em horas.
3. **O Dante é melhor porque o arco paga.** A melhor página das duas mesas é o riso do Edric
   na Câmara: o fruto de 200 turnos de "meu terceiro". E o menu do Dante pergunta **o que
   fazer**; o do Klein pergunta **como responder**.
4. **A estrutura pesa mais que a frase.** Os tiques de LLM existem nas duas mesas, mas são
   raros nesta amostra (1 a 4 ocorrências em 20 turnos). O que separa as mesas é estrutural:
   cortes de cena, menu, patrono, arco.
5. **A mecânica vaza para a página**, e no Dante vaza pior: o ⚙️ conta o plano do GM ("o
   arco fecha no próximo turno").

## 1. Mundo vivo (medido)

| Medida | Klein | Dante |
|---|---|---|
| eventos no ledger (sem retcon) | 335 | 287 |
| sem o PC entre os atores | 68 (20%) | 76 (26%) |
| NPC↔NPC sem o PC | 17 (5%) | 27 (9%) |
| eventos de facção | 8 | 4 |
| lugares distintos | 16 | 8 |
| no lugar mais usado | 46% (solar Caelwyn) | 76% (solar Silverhawk) |
| dias de jogo com evento | 18 | 25 |
| facções no mapa político | 2 (as duas casas) | 3 (as três casas) |
| fios ativos, todos sobre o PC | 5 de 6 | 5 de 7 |
| cadência dos relógios dos fios | 15–45 dias | 7–20 dias |
| eventos sem o PC cujo ator aparece na prosa em até 5 turnos | 34/60 | 53/74 |

**O que isso diz:** o mundo se mexe, mas só **dentro da órbita do PC** (família, criados,
aliados). Fora dela, quase nada: nenhuma coroa, igreja, guilda, crime ou outro continente tem
vontade própria registrada. Com cerca de 10 turnos por dia de jogo, um relógio de 45 dias
anda uma vez a cada uns 450 turnos.

**Tese (autor):** o mundo vivo é um universo que existe sem o PC.

**Antítese (pesquisa):**
- James Ryan (*Curating Simulated Storyworlds*): a saída crua de uma simulação **não é
  história**. Ela precisa de curadoria, de alguém que escolha o que vale contar.
- RimWorld: o "contador de histórias" não simula mais; ele **escolhe** o próximo evento pela
  curva de tensão. Foi modelado no AI Director de Left 4 Dead. **Ressalva:** ele gera ameaça
  na medida da riqueza da colônia, o que aqui é proibido (AGENTS.md §13.5; `BIBLIA.md` §0,
  causa antes de drama).
- Tynan Sylvester, criador do RimWorld, num post de 2013 sobre o "Simulation Dream" (citado
  nas fontes sobre o RimWorld): a simulação precisa ser simples o bastante para o jogador
  **perceber**.

Simulação que não chega à página não existe para quem joga. E tick a mais, sem curadoria, é ruído.

**Síntese — dois motores:**
1. **O mundo que simula, em camadas:** casa → cidade → reino → mundo. Cada camada tem pelo
   menos um poder com rosto, vontade, ferida e relógio **na escala de tempo dela**. A casa
   anda por cena; o reino, por semana; o mundo, por estação.
2. **O curador:** escolhe, do que já aconteceu, o que o PC consegue perceber de onde está, e
   por qual porta (carta, boato, visita, objeto, mudança no lugar, cicatriz). O critério é
   causa e percepção, nunca drama. É este o "motor da próxima página" que o autor pediu: não
   um gerador de eventos, um editor de eventos.

O Dante já tem a semente: as notícias da Câmara "correm mais rápido que carroça", e dois
pajens de casas diferentes já perguntam pela hospedaria.

**Propostas para a F3** (são especificações; o que precisar de engine vai ao DEV como pedido):
- **P1 · Mundo em camadas:** toda campanha com pelo menos um poder por camada no mapa
  político (Coroa, Igreja de Milis, guilda, crime, um poder de fora do continente), cada um
  com rosto, vontade, ferida e relógio.
- **P2 · Relógio na escala do jogo:** o relógio de facção também anda por turnos de cena,
  ou o arco fecha com **salto de tempo de capítulo** (o *timeskip* do mangá). A melhor
  estrutura das duas mesas é a viagem de 12 dias do Dante contada em quatro cenas.
- **P3 · Um fio que não é do PC:** pelo menos um fio ativo sobre o mundo (sucessão, guerra,
  peste, o Deus Dragão, uma descoberta) que anda sozinho e só toca o PC por um caminho de
  causa (onde ele está, o que compra, quem conhece).
- **P4 · Nêmesis, só com motivo:** existe só quando o PC fez a alguém algo do tamanho de uma
  inimizade, com o porquê gravado; a decisão é do NPC. Um PC que não faz nada não tem nêmesis,
  e o pacificador, no máximo, tem alguém incomodado (autor, 2026-10-27; `BIBLIA.md` §1.7).
  Quando existe, ele lembra e volta marcado (Shadow of Mordor).
- **P5 · A porta da página:** todo evento de fora de cena declara por onde entra na página.
  O curador escolhe no máximo um por cena, só o que o PC consegue perceber, e nenhum também
  vale; o resto vira rumor.

## 2. A página (lido)

| Forma (20 turnos) | Klein | Dante |
|---|---|---|
| palavras por turno (mediana) | 447 | 617 |
| % de fala (mediana) | 27 | 26 |
| turnos com corte de cena `---` | 0 | 13 |
| turnos que fecham no patrono | 5 | 1 |
| tempo verbal | presente | pretérito (o DNA manda presente) |

### Páginas fortes, e por quê

- **Dante, a Câmara da Coroa (dia 39).** Edric rasga o próprio pedido ("Era o pedido de um
  vassalo bem-comportado") e chama o filho de "meu herdeiro, meu filho" depois de uma vida de
  "meu terceiro". É a lição de Demon Slayer e Naruto: **o reconhecimento que demorou**. Paga
  porque foi plantado 200 turnos antes.
- **Dante, Ansgar decide falar** porque "o castelão não olhou para ele". O NPC decide por um
  estímulo que percebeu, como pede a regra nova do DEV.
- **Dante, o coliseu.** O mundo contradiz a leitura perfeita do PC sem diminuí-lo: o melhor
  espadachim perde porque a areia junto ao portão ainda estava molhada. O banqueiro faz a conta
  dele; o desafiante quer saber por que apostaram contra ele. **O mundo é maior que o poder do PC.**
- **Klein, Mirabel no pátio.** A falha crítica vira o momento humano ("Você mostrou e me
  deixou errar. Ninguém tinha feito isso."), e ela guarda a própria agência ("Não para
  ensinar. Para ver."). É o laço mestre-rival dos shonen.
- **Klein, Ariel** joga a política do jeito dela ("Gaveta vira coleira"): uma NPC com cálculo próprio.
- **Klein, a Rua das Lanternas.** Cidade com cheiro, várias raças, cada NPC em ação própria;
  o traço único da Lene (guarda o boné de quem deve) entra em cena sem anúncio.

### Fraquezas, e o conserto

- **F-a · O patrono como coro (Klein).** Apeiron aparece nos 20 turnos, fecha 5 e solta tirada
  na maioria ("Essa joga xadrez. Gostei."). Em 10 turnos, deu bênção com um estalar de dedos
  duas vezes. O mascote cômico funciona no mangá quando é raro e tem ferida própria. As levas
  45–46 do DEV atacaram isso: **medir de novo depois de 20 turnos novos**, antes de mexer.
- **F-b · Menu de tons (Klein).** No jantar com os Valdric, as cinco opções são cinco jeitos
  de responder a mesma pergunta. No Dante, as opções são ações com aposta (ir à Coroa, pedir o
  feudo), mais a 🚪. A 🚪 da leva 44 funcionou: foi por ela que o Dante saiu de casa para
  Wishiru e Ars. **Conserto:** pelo menos três das cinco opções mudam o mundo (ir, agir,
  perguntar, recusar); o tom vira o sabor de uma ação, não a opção em si.
- **F-c · A mecânica conta o plano do GM (Dante).** "O arco fecha no próximo turno", "Doze
  dias de estrada, montada em quatro cenas", e o coliseu com 9 linhas de mecânica num só
  turno (4 oráculos e 4 duelos em sequência). Mangá nenhum avisa "este arco acaba no próximo
  capítulo". **Conserto:** o ⚙️ diz o número e a regra, nunca a estrutura nem o plano; a
  sequência de dados repetidos vira uma linha e um parágrafo.
- **F-d · Sem corte (Klein).** Zero cortes em 20 turnos: o caminho entre lugares vira frase de
  resumo ("Klein volta ao solar… dorme a noite inteira"). O virar de página do mangá (*mekuri*)
  precisa do corte: a revelação mora do outro lado dele.
- **F-e · Tiques de LLM.** Nas duas mesas: "sem saber por quê", o gesto congelado ("a colher
  de Mirabel para a meio caminho da boca"), "um instante a mais no rosto, como todo mundo", e a
  rua que para para olhar a beleza do PC em toda cena pública. O estudo Antislop (ICLR 2026)
  mostra que padrões assim chegam a ser 1 000 vezes mais frequentes em texto de LLM do que em
  texto humano. **Mas nesta amostra são raros** (1 a 4 por mesa em 20 turnos). A leva 43 já
  recusou uma lista de "evitar" e mandou corrigir na fonte, em forma positiva. **Conserto:**
  `design/medir.py` conta os tiques (contagem, não proibição), e a F3 reescreve os
  trechos-exemplo do DNA para o gesto padrão dar lugar a um gesto específico daquela pessoa.
- **F-f · O tempo verbal.** A narração de que o autor mais gosta está no pretérito, contra o
  DNA do Dante, que manda presente. Hipótese: o pretérito lê como livro e o presente como
  roteiro. **Decidido pelo autor (2026-10-27): presente nas duas mesas; o pretérito do Grok
  é evasão, e o autor fala com ele.**
- **F-g · Aparência como inventário.** O Dante em público é sempre "casaco branco, alto,
  cabelo que pega a luz". O traço volta igual, como etiqueta, e não como motivo que conta
  história (o brinco do Tanjiro). Ver §3.

## 3. Personagens, cenário e mecânica

- **Personagens** (detalhe em `PLANO.md` §3): `topics` em 8 de 45 fichas na Klein; nenhum PC
  com `unique`; os PCs são "no molde de" Gojo e Haschwalth. Há um precedente bom: o editor de
  Demon Slayer achou os desenhos do Gotouge simples demais, e daí vieram o brinco e a cicatriz
  do Tanjiro (Popverse, sobre as notas do editor da Shueisha). É o papel do Designer como
  *tantō*: exigir a assinatura.
- **Cenário:** os lugares guardam só `state`, um texto livre (22 na Klein, 7 no Dante). Nenhum
  tem assinatura, som, cheiro, trabalho, problema ou rosto. Ars, "a maior cidade do mundo",
  cabe num parágrafo de cartão-postal. **Proposta, sem mudar o esquema:** uma convenção para o
  `state` (assinatura · som e cheiro · o trabalho do lugar · o problema · um rosto); vira
  campo só se a convenção não pegar.
- **Ficha visual e imagem** (para a F4): a prática de consistência em IA de imagem é travar o
  rosto, depois uma folha de modelo (frente, três-quartos, perfil, costas, closes), e usar
  imagem como referência, não só texto, porque o gerador não lembra entre uma imagem e outra.
  O teste de silhueta dos estúdios de animação diz se o desenho funciona.
- **Mecânica:** o piloto j3 já apontou "instituição sem motor"; isso é do DEV. A alavanca do
  Designer é o que a mecânica **mostra** na página (F-c).

## 4. Prioridade para a F3 (bíblia)

1. **Mundo em camadas + curador** (P1–P5): a fraqueza nº 1 do autor, e a que os números mais
   confirmam.
2. **Menu de ação** (F-b) e **a mecânica sem o plano do GM** (F-c): baratos e com efeito imediato.
3. **Página-mangá:** corte, *hiki* (o gancho da última página), *mekuri* (F-d).
4. **Personagem com assinatura, nêmesis e ficha visual** (F-g, P4, F4).
5. **Tiques:** só se a contagem subir com mais turnos (F-e).

## 5. Fontes

- James Ryan, *Curating Simulated Storyworlds*, resumo de Emily Short: https://emshort.blog/2019/05/21/curating-simulated-storyworlds-james-ryan/
- RimWorld e o contador de histórias: https://en.wikipedia.org/wiki/RimWorld · https://blog.habrador.com/2019/06/why-rimworld-sold-more-than-1-million.html · https://gamedeveloper.com/design/how-i-rimworld-i-fleshes-out-the-i-dwarf-fortress-i-formula
- Dwarf Fortress, geração de mundo e modo lendas: https://en.wikipedia.org/wiki/Dwarf_Fortress · https://www.killscreen.com/road-two5six-tarn-and-zach-adams/ · *Procedural Storytelling in Game Design* (Short e Adams): https://www.routledge.com/Procedural-Storytelling-in-Game-Design-1st-Edition/Short-Adams/p/book/9781138595309
- Generative Agents (Park et al. 2023, arXiv 2304.03442), memória, reflexão e plano: https://www.theregister.com/2023/04/11/sims_ai_generation/ · https://ar5iv.labs.arxiv.org/html/2305.01253
- Sistema Nêmesis: https://www.gdcvault.com/play/1025150/contactUs · https://gamesbeat.com/shadow-of-mordors-nemesis-system-draws-from-burnout-football-and-an-architecture-book/ · https://www.pcgamer.com/au/middle-earth-shadow-of-mordor-trailer-reveals-nemesis-system
- Antislop (Paech et al., ICLR 2026): https://iclr.cc/virtual/2026/poster/10008156 · EQ-Bench Creative Writing: https://eqbench.com/creative_writing.html
- *Hiki-goma* e *mekuri-goma*, o virar de página: https://globalcomix.com/news/details/270/creator-tips-and-tricks-11-the-art-of-the-page
- Demon Slayer, as notas do editor sobre o brinco e a cicatriz: https://thepopverse.com/demon-slayer-kimetsu-no-yaiba-tanjiro-earrings-scar-origins-editor-notes
- Silhueta: https://www.waltdisney.org/sites/default/files/2020-05/T%26T_Silhouette-final2.pdf
- Consistência de personagem em IA de imagem: https://fal.ai/learn/tools/ai-character-consistency · https://invideo.io/blogs/ai-character-consistency/ · https://www.gearbrain.com/amp/ai-character-creator-consistency-guide-2677661405

**Limites:** a maior parte das fontes de jogos é secundária (imprensa, blogs); a palestra do
GDC sobre o Nêmesis e o livro *Designing Games*, do Sylvester, não foram lidos no original.
