# Bíblia do Designer

> F3, em construção. O "porquê" e o "como" do storytelling deste RPG, para o GM em jogo
> (o GM de cada mesa, em qualquer host) e para o DEV. Não é regra ainda: na F5 o Designer entrega
> o texto pronto por troca, e o DEV aplica nas `policies/`, com simulação jogada antes.
> Base: o diagnóstico F2 (no git: `git show 486a7876:design/DIAGNOSTICO.md`).
>
> Capítulos: **1. O mundo em camadas e o curador** · **2. O menu de ação** · **3. A
> página-mangá** · **4. Personagem com assinatura** · **5. Lugar com tema**.
>
> **Decisão do autor (2026-10-27): as duas mesas narram no presente do indicativo.** O
> pretérito da mesa da dante era evasão, não estilo.

---

## 0. Causa antes de drama (o princípio que vale para todos os capítulos)

**Nada acontece para entreter o PC. Tudo acontece porque tem um porquê no mundo.** O drama
é consequência, nunca objetivo. Se não há motivo gravado, não há história; e isso também é
mundo vivo.

- **O teste do PC preguiçoso** (o autor já fez numa campanha de outro projeto): um PC que
  não faz nada precisa ver um mundo que vive. O preço muda, o vizinho casa, a estação vira,
  a guerra longe chega como o preço do pão. E **ninguém vem atrás dele**: nada de nêmesis,
  ataque ou mistério apontado para quem não deu motivo. Se o desenho só funciona com um herói
  ativo, ele está forçando história.
- **Proporção de causa:** um pacificador não tem nêmesis pessoal. No máximo, alguém que se
  incomodou, e com um porquê muito bem explicado. O tamanho da reação é o tamanho do que o
  PC fez a essa pessoa.
- **Tudo com o porquê dito:** cada coisa do mundo que chega ao PC tem um caminho de causa
  que se consegue contar (onde ele está, o que ele compra, quem ele conhece, o que ele fez,
  a fama que chegou antes dele).
- **A bíblia é do sistema, não de uma mesa.** Os exemplos vêm da klein e do dante porque são
  as páginas que existem; a regra tem que valer para qualquer campanha, inclusive a do PC
  que não faz nada.

Este princípio vence qualquer técnica dos capítulos abaixo. Isso já é regra do projeto:
consequência natural, nunca punição; nada converge à força; o mundo não escala contra o PC
(AGENTS.md §11 e §13; `agents/world.md`).

---

## 1. O mundo em camadas e o curador

### 1.1 O princípio

O mundo existe antes do PC e é maior que ele. O PC entra numa história que já estava
andando (Frieren, One Piece). Isso pede **dois motores**, e um sem o outro falha:

- **o mundo que simula:** poderes com vontade própria, em várias escalas, andando com ou sem
  o PC olhando;
- **o curador:** escolhe, do que o mundo já fez, o que o PC consegue perceber de onde está,
  e por qual porta. A saída crua de uma simulação não é história (James Ryan): alguém tem
  que escolher o que contar.

**O que não se copia do RimWorld:** o contador de histórias dele escolhe o próximo evento
pela curva de tensão e gera ameaça na medida da riqueza da colônia. Aqui isso é proibido
(AGENTS.md §13.5: nada escala pelo poder ou pela riqueza do PC) e contraria o §0. O critério
do curador é **causa e percepção**, nunca tensão.

O diagnóstico mediu a falha do primeiro motor: o mundo das duas mesas é a casa do PC (76% e
46% dos eventos no solar; os 13 fios são todos sobre o PC). **A causa está na regra, não no
GM:** o `gm/governance.md` manda registrar o mapa político "quando a campanha vira
política", e o papel World não move poder que não esteja no mapa (AGENTS.md §9). Mapa
vazio, mundo parado. O cânone tem o mundo pronto (Cisma de Milis, MT-CAN-19; Sete Grandes
Potências, MT-CAN-08; as guildas, a Universidade de Magia, o Triunvirato, o Rei Dragão, os
continentes), e as campanhas não usam nada disso como poder que age.

### 1.2 As quatro camadas

| Camada | Quem age | Escala de tempo | Como chega ao PC | Semente no cânone |
|---|---|---|---|---|
| **Casa** | família, criados, aliados, a cama do PC | a cena | em pessoa, na mesa, no corredor | o que a campanha já tem |
| **Cidade** | guilda, crime, templo local, mercado, a guarda, a taverna | o dia | boato, preço, rua mudada, visitante | `org_guilda_aventureiros`, `org_guilda_mercenaria` |
| **Reino** | coroa, câmara, casas maiores, a Igreja no reino | a semana | carta, decreto, convocação, mensageiro | `loc_asura`, `loc_reino_sagrado_milis` |
| **Mundo** | continentes, Sete Grandes Potências, o Cisma de Milis, o Rei Dragão, os demônios | a estação | notícia de longe, refugiado, monumento, preço do sal | `org_sete_potencias`, MT-CAN-19, `loc_continente_demonio` |

**Regra de ouro das camadas:** quanto mais longe, menor e mais tarde chega. A guerra do
outro continente chega primeiro como o preço do pão e um refugiado na porta; o decreto da
coroa chega como a guarda trocada (a Klein já tem esse padrão: Ulrich troca a guarda das
portas por ordem da rainha).

### 1.3 A ficha de poder

Todo poder, em qualquer camada, nasce com cinco coisas. É a "frente" do Dungeon World com
rosto de mangá:

1. **Rosto:** uma pessoa com nome (curto, `cult_nomes`) que encarna o poder. Poder sem
   rosto não entra na página.
2. **Vontade:** uma coisa concreta do mundo, alcançável ("a cadeira do Papa antes do
   inverno"), nunca "o mal".
3. **Ferida:** por que ele quer. É o que o leitor descobre na queda (Demon Slayer).
4. **Relógio, na escala da camada:** segmentos que enchem quando o poder **faz** algo
   (`gm_conduct.md` §3: suspeita não enche segmento).
5. **Se ninguém impedir:** o que acontece quando o relógio enche. O mundo muda, com ou sem o PC.

**Nenhum poder existe por causa do PC, e a maioria nem sabe que ele existe.** É isso que faz
o mundo ser universo e não plateia. Um poder só cruza o caminho do PC por uma causa que se
consegue contar: o PC está no lugar, mexe no interesse dele, ou a fama do PC chegou até ele
(`world/fame.json`). Sem causa, o poder segue a vida dele longe.

### 1.4 Os fios

A regra já pede "3–5 fios vivos de naturezas diferentes" (`gm_conduct.md` §4). Na prática,
"naturezas diferentes" virou "assuntos diferentes do PC". Acréscimo:

- **pelo menos um fio não é sobre o PC** (o fio do mundo): uma sucessão, uma guerra, uma
  peste, uma descoberta, o desafio de posto nas Sete Potências entre dois estranhos;
- **pelo menos um fio está numa camada acima da casa.**

O fio do mundo anda sozinho. Ele só toca o PC por um caminho de causa: o preço do que ele
compra sobe, um conhecido parte para a guerra. Sem caminho, fica longe, como notícia ou nem
isso, e isso também é mundo vivo.

### 1.5 O tempo

O jogo anda a uns 10 turnos por dia de jogo; os relógios andam por dia (7 a 45). Duas
saídas, e as duas valem:

- **Capítulo com salto:** quando um arco fecha, o menu oferece um **salto de tempo de
  capítulo** ("as semanas seguintes", com o foco que o jogador escolher). É o *timeskip* do
  mangá e o `/skip` que já existe. Melhor exemplo das duas mesas: a viagem de 12 dias do
  Dante, contada em quatro cenas, com o treino e o Ansgar mudando no caminho.
- **Relógio de camada alta também por cena** (pedido ao DEV, §1.10): sem isso, o mundo
  só anda quando o PC viaja.

### 1.6 O curador: a porta da página

A cada cena, o GM pergunta: **"do que o mundo já fez, o que o PC consegue perceber daqui?"**.
Quando há resposta, escolhe **no máximo uma** coisa para entrar por uma porta. Muitas cenas
não têm nenhuma, e está certo:

| Porta | Exemplo |
|---|---|
| **carta** | o selo de uma casa que o PC não conhece |
| **boato** | a taverna conta errado o que aconteceu em outro reino |
| **visitante** | o refugiado, o mensageiro, o desafiante que leu o monumento |
| **objeto** | o disco de Milis no peito do guarda (a Klein já fez isso, e foi ótimo) |
| **lugar mudado** | a banca fechada, a guarda trocada, o sino que não tocou |
| **preço** | o sal subiu porque a caravana não chegou |
| **cicatriz** | quem o PC feriu de verdade volta com a marca, se tiver motivo gravado (§1.7) |

Regras do curador:
1. **Uma porta por cena, no máximo, e nenhuma é válido.** O resto vira rumor no tick.
2. **A porta tem caminho:** dá para contar como aquilo chegou até ali (§0).
3. **A porta é coisa, não explicação.** Mostra o efeito; a causa o PC descobre se quiser.
4. **Reagir não é escolher** (leva 44): a porta não abre arco sozinha; o PC pode ignorar, e
   o mundo segue.
5. **Camada longe entra pequena.** Ninguém da casa sabe da guerra; sabe do preço.
6. **O curador não inventa nem escolhe por drama:** só passa pela porta o que o mundo já fez
   (relógio, iniciativa, evento agendado). Sem nada gravado, não há porta (`narration.md` §6,
   opção sem fato inventado).

O engine já tem metade disso: o "Mundo fora de cena" a cada 8 turnos de cena, com sorteio
de lance e `--motive` (`rules/social.json#npc_initiative`), os rumores com distorção, a fama
por região e os eventos agendados. **O que falta:** o sorteio só olha o elenco já
estabelecido, ou seja, a órbita do PC. Os poderes das camadas de cima precisam entrar nele
(§1.10).

### 1.7 O nêmesis: só quando a história deu motivo

Nêmesis não é peça que o mundo precisa ter. Ele existe só quando o PC fez a alguém algo do
tamanho de uma inimizade, e esse alguém tem o motivo gravado (o que sabe do PC, o que perdeu,
o que quer agora). A decisão de virar inimigo é do NPC, pelo que ele sabe e quer (papel
NPC), nunca do GM nem do Designer querendo história.

- **Proporção** (§0): o PC que não fez nada não tem nêmesis; o pacificador, no máximo alguém
  incomodado, com o porquê bem explicado.
- **Quando existe**, a lição de Shadow of Mordor serve: ele lembra (K), carrega a marca no
  corpo ou no posto (`profile.fixed`), mudou de lugar no mundo, e volta pelo próprio relógio,
  não pela conveniência da cena.
- **Klein:** o avô já foi o nêmesis da campanha, e o caso está encerrado.
- **Dante:** Lorde Oswin perdeu o assento de Wishiru por causa do Dante e saiu com um "Nos
  vemos nesta sala". O motivo existe. **Se** ele volta, e como, é decisão dele, pelo que sabe
  e quer, quando o relógio dele andar; não é um fio que o GM deva puxar.

### 1.8 Exemplo: o PC que só espera

> Exemplo de design, não fato de campanha. Nada aqui foi gravado.

O teste do PC preguiçoso (§0) em pequeno já aconteceu na klein, no T000226: "Klein vai
dormir. E espera o mundo chegar até ele." Chegaram duas coisas, e **as duas com causa**:
- Seraphine e os doces de mel, porque é a mãe, e deixa a porta encostada desde o berço;
- o pajem de Ulrich ao amanhecer, porque o Klein é o Guardião, e a rainha mandou trocar a
  guarda depois do disco de Milis.

Nada veio apontado para ele sem motivo. Passou.

**O que as camadas acrescentam não são mais portas, é o mundo existindo além delas.** Se o
relógio das Sete Grandes Potências tivesse andado, o pregoeiro leria na praça o nome novo
que o monumento de Ars mostra (o monumento se atualiza sozinho, `org_sete_potencias`). Isso
chega ao PC só porque ele mora em Ars e passa pela praça, e não muda nada para ele: quem
nunca reivindicou posto é invisível para a pedra. É uma linha de um mundo que não gira em
torno dele.

Vale para qualquer mesa: sem nada gravado sobre o PC, o mundo continua vivendo nas camadas,
e o PC percebe só o que passa pela porta dele.

### 1.9 Como medir (`python3 design/medir.py`)

| Medida | Hoje (Klein / Dante) | Alvo |
|---|---|---|
| eventos no lugar mais usado | 46% / 76% | abaixo de 50% |
| eventos de facção | 8 / 4 em todo o ledger | ao menos 1 a cada 20 turnos |
| poderes no mapa político, por camada | só casa / só casa | ao menos 1 em cada camada |
| fios que não são sobre o PC | 0 / 0 | ao menos 1 |

### 1.10 Pedidos ao DEV (só com o OK do autor)

1. **Mapa político semeado por camada** na criação da campanha e na retomada de campanhas
   antigas, tirando o "quando a campanha vira política" do `gm/governance.md`. Os poderes
   saem do cânone (camada `project` ou `obra`), nunca inventados.
2. **O sorteio do "Mundo fora de cena" inclui os poderes** das camadas de cima, e não só o
   elenco estabelecido.
3. **Relógio de camada alta também por turnos de cena**, ou um aviso quando o arco fecha sem
   salto de tempo.
4. **Aviso de órbita:** nenhum fio fora do PC, ou nenhum evento de facção em 20 turnos.
5. **Porta declarada:** o evento de fora de cena diz por onde entrou na página (`via`:
   carta, boato, visitante, objeto, lugar, preço, cicatriz).

---

## 2. O menu de ação

### 2.1 O princípio

O menu é a última página do capítulo (*hiki-goma*): a pergunta que faz virar a página. Ele
pergunta **"o que você faz?"**, nunca **"como você diz?"**. No mangá, a última página
termina numa situação, não numa escolha de tom.

O diagnóstico mediu a diferença: no Dante, as opções são ações com aposta (ir à Coroa,
pedir o feudo, mais a 🚪 da leva 44, que tirou o Dante de casa); no jantar dos Valdric, as
cinco opções da Klein são cinco tons para a mesma resposta.

### 2.2 A composição das 5 opções

- **Pelo menos 3 mudam o mundo:** ir, agir, pedir, recusar, investigar, ou trazer alguém.
- **No máximo 1 é só fala**, e mesmo ela é a fala de uma ação. A voz do PC vai **dentro** da
  ação ("Ao pajem: 'Vai na frente.' E descer pelo telhado."), como no menu do T000226, que
  já está certo.
- **Uma saída (🚪)** quando a cena pode fechar, dizendo o que fica e o que anda (já é regra).
- **Uma opção em outra altitude** quando a cena satura: montagem ou salto (§1.5), para o
  ritmo rápido que o autor pediu.
- O resto continua valendo: a opção sai do estado, nunca traz resultado, e não tira do PC o
  que a ficha dá (`narration.md` §6 item 4).

### 2.3 O teste da página seguinte

**Duas opções que levam à mesma próxima página são uma opção só.** Antes de fechar o menu,
pergunte, para cada par: "se o jogador escolher esta ou aquela, a página seguinte é
diferente?". Tem que ser outro lugar, outra pessoa ou outro risco. Cinco tons da mesma
resposta levam à mesma página.

### 2.4 Antes e depois: o jantar dos Valdric (Klein)

> Exemplo de design sobre o estado gravado; não mexe na campanha.

Lorenz pergunta: "O que você viu?" (sobre o treino de Mirabel).

**Antes** (cinco tons, uma página só): a fala leve pedida por Mirabel · a verdade sem o
treino · devolver a pergunta a ela · puxar o assunto dos vigias · comer antes do
"interrogatório".

**Depois** (cinco páginas diferentes):
1. Responder a verdade sem o treino ("Vi a técnica certa. O resto é com ela.") e cobrar dos
   vigias da Rua dos Cordoeiros o que viram na porta do solar. *(a conversa vira política)*
2. Não responder: comer, e apontar Mirabel com o garfo. O pátio é dela, ela que conte.
   *(a cena passa para Mirabel)*
3. Pedir, na frente do pai, para ver o treino de novo amanhã cedo: "Se ela deixar."
   *(marca a próxima cena)*
4. Perguntar a Lorenz o que o Urso quer da casa Caelwyn, com homens vigiando a porta dela.
   *(a pergunta de verdade, a do poder)*
5. 🚪 Comer, agradecer e sair antes da sobremesa. A pergunta fica sem resposta, e a casa
   Valdric fica com ela. *(fecha a cena)*

O tom brincalhão do Klein continua: vai dentro das falas, não ocupa o lugar das opções.

### 2.5 Como medir

Por menu: quantas opções mudam o mundo, quantas são só fala, se há 🚪. Ainda não está no
`design/medir.py` (precisa classificar a opção; fica para a F5, junto com a simulação).

### 2.6 O que sai na troca (orçamento por troca, F5)

O §2.2 entra em `narration.md` §6 item 4 no lugar das linhas que ele cobre. A lista do que
sai fica para a F5, com o texto atual aberto.

---

## 3. A página-mangá

### 3.1 O princípio

Cada turno é uma página, e cada página tem três tempos:
- **abre** no quadro do lugar: o painel que estabelece onde e quando;
- **corre** em closes, falas e cortes;
- **fecha** na situação que pede decisão: o *hiki-goma*, o quadro que faz virar a página.
  A situação já está na mesa: o *hiki* nunca é gancho novo (autor, t284 na mesa da dante).

O arco é o volume. O jogador vira a página escolhendo.

### 3.2 O que já existe e o que falta

A gramática da página já está em pedaços na `narration.md`: altitude (§1-A), registros e a
decupagem do épico "episódio de anime" (§3), o painel de reação antes do menu (§5),
"rumor antes de rosto" (§5). Falta o que o diagnóstico mediu:

- **O corte como gramática** (a Klein teve 0 cortes em 20 turnos; o Dante, 13). Entre dois
  lugares ou dois tempos, **corte** (`---`). O caminho só se narra se algo acontece nele;
  "voltou para casa e dormiu" é o corte escrito por extenso.
- **O virar de página** (*mekuri-goma*): a última linha antes do corte planta a pergunta; a
  revelação vem depois dele, na abertura do quadro seguinte, nunca no meio de uma frase de
  resumo. O criado de Ansgar "tinha chegado, como avisado. E esperava." (Dante) é um
  *hiki* perfeito.
- **O quadro mudo:** uma linha sozinha, no máximo uma por página, guardada para o impacto.
- **Contraste de volume:** o sussurro corta mais que o grito; depois de uma batida alta vem
  uma quieta (já está no DNA do Dante, e vale para todas as mesas).
- **O splash é raro:** a página inteira de um golpe é o registro épico, só nos marcos.
- **Presente do indicativo** em todas as mesas (decisão do autor). A `narration.md` §1 diz
  que a pessoa narrativa é escolha da mesa; o tempo verbal passa a ser do projeto.

### 3.3 A mecânica na margem

O jogador vê os dados: é a honestidade deste RPG (`narration.md` §6 item 2). Mas a margem
mostra **o número e a regra**, nunca **o plano do GM**:

- **Antes** (Dante, T000210): "⚙️ … O relógio do lacre verde foi de 3 para 4 de 6. O arco
  fecha no próximo turno, com a escolha de como a casa cobra."
- **Depois:** "⚙️ Viagem de 10 horas, sem teste: o castelão escolheu receber."

O relógio de um fio que o PC conhece pode aparecer como número. **A previsão de quando o
arco acaba, nunca:** ela tira do jogador a surpresa e a escolha. Dados repetidos (os quatro
duelos do coliseu, T000213, com 9 linhas de mecânica) viram uma linha que resume e um
parágrafo que mostra.

### 3.4 Antes e depois: o corte (Klein, T000211)

**Antes:**
> Mirabel não fala mais até a sobremesa. Na porta, […] ela passa por ele no corredor e diz,
> sem parar: — Fim da tarde. Klein volta ao solar Caelwyn pela cidade alta já escura e dorme
> a noite inteira. A manhã do dia 17 passa sem chamado nenhum. No começo da tarde, a porta
> leste o espera como na semana passada…

**Depois:**
> Mirabel não fala mais até a sobremesa. Na porta, ela passa por ele no corredor e diz, sem
> parar:
>
> — Fim da tarde.
>
> ---
>
> A porta leste do Palácio de Prata espera como na semana passada: o arco de pedra clara,
> dois guardas de alabarda e o conde Ulrich com a pena já molhada.

O "Fim da tarde" de Mirabel vira o *hiki*, e o salto de meio dia some no corte.

### 3.5 O arco como volume (*kishōtenketsu*)

Os quatro movimentos do arco japonês são a lente para saber em que ponto do volume cada fio está:

1. ***Ki*, apresenta:** o problema chega por uma porta (cap. 1).
2. ***Shō*, desenvolve:** o PC puxa, e o mundo responde com gente que tem vontade.
3. ***Ten*, a virada:** algo muda o sentido. Uma revelação, uma traição, ou o mundo
   contradizendo o PC sem diminuí-lo (a areia molhada do coliseu). A virada sai do que já
   era verdade no mundo (o mistério nasce com a verdade, AGENTS.md §8), nunca inventada para
   dar efeito.
4. ***Ketsu*, o fecho:** o reconhecimento, o preço e o salto de tempo.

**Por que o lacre verde do Dante pagou:** ele teve os quatro. *Ki*: as carroças e a estrada
roubada. *Shō*: Bastien e a carta de meio sol. *Ten*: Ansgar quebra no gabinete ("o senhor
sabe"), e o castelão sabia. *Ketsu*: a Câmara, o riso de Edric, os doze dias de estrada.
É uma lente para ler o arco que o jogador escolheu, não um molde para fabricar um. Arco sem
virada verdadeira fecha mais leve, e tudo bem; arco sem *ketsu* não para de inchar (o "arco
do GM inflado" da leva 44).

### 3.6 O patrono na página

O patrono é o mascote e o sábio do mangá. Funciona quando é **raro**. As levas 45–46 do DEV
já cuidam da frequência (fala por gatilho, nome na prosa).

**O patrono não precisa de vontade** (decisão do autor, 2026-10-27): o Apeiron dá de graça
e é livre; não há o que ele quer. O que o faz funcionar na página é a frequência e o corpo
na cena, não um motivo escondido. (Ryuk, em *Death Note*, assiste por um motivo dele; o
Apeiron não, e a diferença é de propósito.)

### 3.7 Tiques

Os tiques de LLM existem e são raros nesta amostra (diagnóstico F2, F-e).
`design/medir.py` conta; não há lista de proibição (a leva 43 recusou).

Um deles nasce da regra: a "Presença pública" (`narration.md` §5: beleza ou CAR acima de 20
é notada em qualquer lugar) e o casual do CAR 21+ fazem a rua parar em toda cena pública
("a gente abria caminho sem saber por quê"). **Síntese:** a reação ao PC é uma batida da
agenda **do outro**. O vendedor de laranja que olha o casaco, faz a conta de quem tem bolsa
e oferece laranja só ao pai (Dante, T000213) é o modelo: notou, calculou, seguiu com a vida
dele. Uma vez por cena, nunca a rua inteira.

---

## 4. Personagem com assinatura

### 4.1 O princípio

Personagem é **silhueta + assinatura + ferida + assunto próprio**. O editor de Demon Slayer
achou os primeiros desenhos simples demais, e daí vieram o brinco e a cicatriz do Tanjiro: é
o trabalho do Designer como editor, exigir a assinatura.

### 4.2 O que já existe

Os ossos são bons. A ficha tem `appearance`, `unique` (a marca com gatilho), `topics`,
`wants`, `wound`, `flaw`, `intimate`, `body` e `fixed`; o engine avisa `PERSON_INCOMPLETE` e
`NPC_NO_TOPICS`; o `npc_conduct.md` §1 tem "Marca, não bordão", contra a flanderização.

**O que falta (medido):** `topics` em 8 de 45 fichas na Klein; nenhum PC com `unique`; a
aparência entra como inventário e depois volta como etiqueta.

### 4.3 A assinatura

A `unique` diz o que a pessoa **faz** (o gesto com gatilho). A assinatura é o que se **vê**:
um objeto ou uma marca que só ela tem, **com origem**, e que carrega história. O melhor
exemplo das duas mesas já está gravado:

- **Edric** (Dante): "esconde a tosse no lenço bordado com o falcão e o dobra antes que alguém
  veja a mancha". O lenço é assinatura e é fio: a doença dele.

**Regra da assinatura na página:** ela volta **quando muda de sentido**, não a cada entrada
do personagem. Na Câmara, Edric ri, abraça o filho e não tosse; a ausência do lenço também
é história. O contrário é o "casaco branco, alto, cabelo que pega a luz", repetido a cada
cena pública do Dante: etiqueta, não motivo.

**Poder de outra obra traz o que exige** (mesa da dante, T000286–T000288, 2026-11-01). O Heilig Pfeil
foi narrado do dedo de quatro companheiros. Na obra de origem só três figuras disparam sem
catalisador. Corrigindo, o Mestre errou duas vezes mais: aceitou um "arco de verdade" sem checar
e trouxe a Cruz Quincy, um item de Bleach que não existe neste mundo. A causa estava na ficha:
a técnica dizia o que faz e não o que exige. Na criação de personagem, o poder de fora nasce com
a exigência dita na gramática do mundo (aqui, uma arma comum que o reishi transforma). Assim o
Mestre lê a exigência na ficha e não a busca na memória da outra obra (AGENTS.md §10).

### 4.4 A ficha visual (para o retrato sob pedido)

O retrato só sai quando o autor pede. Por isso a ficha precisa bastar
sozinha para um rosto único. Por enquanto é uma **convenção dentro de `appearance`**, sem
mudar o esquema, nesta ordem:

1. **Silhueta:** o que se reconhece de longe, numa frase (o teste da silhueta dos estúdios).
2. **Assinatura:** o item ou a marca, e de onde veio.
3. **Paleta:** três cores.
4. **Rosto em close:** forma, olhos, boca e uma marca.
5. **Corpo e postura:** como fica de pé, senta e anda.
6. **Roupa por contexto:** casa, rua, corte, combate.
7. **Expressão de repouso.**
8. **O que a vida marcou:** cicatriz, desgaste, o que mudou desde a última vez.

**Edric hoje, contra a convenção:** tem rosto (barba grisalha rente, olhos azul-acinzentados),
roupa (gibão azul-escuro com o falcão de prata no ombro), assinatura (o lenço) e marca da
vida (a mão da taça que treme). Faltam silhueta, paleta, postura e expressão de repouso.
Quem completa é a mesa, no jogo, nunca o Designer.

Para manter a consistência entre imagens, a prática é: travar o rosto, depois a folha de
modelo (frente, três-quartos, perfil, costas), e usar o retrato aprovado como referência nas
imagens seguintes (diagnóstico F2, §5). O retrato salvo pode voltar à narração, no host que lê
imagem.

### 4.5 O PC

Os PCs são importados de propósito (a alma de Gojo, a de Yhwach), e isso é escolha do autor
e do jogador (Klein luta como Gojo; nunca nerfar). O que faz o PC importado ser único é
**a marca deste mundo**: o que só a vida em Mushoku Tensei fez com ele. A marca não precisa
ser cicatriz: é o que o mundo fez com ele.

- **Klein: resolvida** (autor, 2026-10-27). A marca é o avô: Gerhardt mandou matá-lo duas
  vezes, no berço e aos sete anos, e foi julgado pela casa. Caso encerrado; não se reabre.
- **Outras mesas:** corpo e roupa do PC são ação do jogador (`narration.md` §1), então o
  Designer propõe e o jogador decide.

### 4.6 O NPC de passagem, em três linhas

A lição de Monster (Urasawa), em que o coadjuvante ganha uma vida inteira num capítulo:
**um ofício em ação, uma vontade de hoje, um detalhe físico só dele.** O vendedor de laranja
do coliseu é isso. O banqueiro da tabuinha de cera também: conta as moedas duas vezes,
manda um rapaz subir a escada e pergunta o nome do Dante.

### 4.7 Profundidade no arco: quando existe, nunca fabricada (§0)

- **Se há antagonista, a ferida dele aparece na queda** (Demon Slayer): o leitor entende por
  que ele quis, tarde demais para perdoar ou a tempo de poupar. Sem antagonista, não se cria um.
- **O espelho se nota, não se fabrica** (Naruto): quando alguém do elenco já tem a mesma
  ferida do PC e deu outra resposta, a página deixa isso aparecer. Ninguém entra em cena para
  ser espelho.
- **Antes e depois** (Vinland Saga): o NPC de vínculo muda de verdade. A `trajectory` já
  existe; a página mostra a mudança quando ela acontece.

### 4.8 Candidatos a pedido ao DEV (medir antes, não estão no recado nº 1)

Um bloco `profile.visual` com os oito itens, se a convenção não pegar; e um aviso de assunto
(`topics`) para NPC de vínculo, mesmo sem `unique`.

---

## 5. Lugar com tema

### 5.1 O princípio

Cada lugar é uma ilha de One Piece: **um tema, um problema e um rosto**. E tem um trabalho
em andamento (Ghibli): a cidade está fazendo alguma coisa quando o PC chega.

### 5.2 O que já existe

O lugar tem `state` (texto livre), `fauna_band`, `size` e `population`, e `changes`, que é
a memória do lugar. A Klein tem 22 lugares e o Dante 7, nenhum com tema, problema ou rosto.

### 5.3 A convenção do `state` (sem mudar o esquema)

Até três linhas, nesta ordem: **assinatura visual · som e cheiro · o trabalho do lugar · o
problema · um rosto.**

- **Casa de Banhos do Cisne** (Klein), contra a convenção: tem assinatura (o cisne de mármore,
  três chaminés de vapor a noite toda) e trabalho (banho noturno para adultos de dinheiro).
  Faltam o problema e o rosto.
- **Ars** (Dante): "bulevares, coliseu, templos de Milis, aquedutos" é um cartão-postal.
  Tem assinatura e nada mais. A maior cidade do mundo precisa de um problema seu (o preço,
  a guarda, o cisma de Milis nas torres) e de um rosto que o encarne.

### 5.4 O lugar mostra a camada

Lugar é onde a camada aparece (cap. 1): o quadro da guilda muda quando o relógio da guilda
anda; a torre de Milis toca o sino de uma facção e não da outra; o monumento das Sete
Potências fica na praça. A porta do curador quase sempre é um lugar mudado.

### 5.5 O lugar lembra

A marca do PC no lugar fica e volta quando ele volta: o sulco limpo que a mão do Klein
deixou no poste de carvalho dos Valdric é exatamente isso. Grava em `changes` e aparece na
próxima visita, sem anúncio. É o nêmesis dos lugares.

### 5.6 Cultura por povo

A lição de Golden Kamuy: cada povo tem cozinha, gesto e palavra próprios. O cânone tem os
registros `cult_*`, e o "Elenco real" da `narration.md` §5 já pede os povos na proporção do
lugar. O que falta é a cultura **em ação**: o que a mulher-gato da janela come, como o anão
cumprimenta. Onde o cânone não fala, entra como `rpg_adaptation`, pelo DEV, nunca inventado
em jogo.

### 5.7 Como medir

Lugares com os cinco elementos da convenção (hoje: 0 de 29), e o lugar mais usado abaixo de
50% dos eventos (cap. 1).
