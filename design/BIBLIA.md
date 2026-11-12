# Bíblia do Designer

> O porquê e o como do storytelling deste RPG. Quem lê são o autor, o Designer e o DEV. O Mestre
> lê as regras que saíram daqui (`policies/`, `rules/`, a saída do engine), nunca esta bíblia.
> Só entra aqui o que vale hoje. O que foi superado sai e fica no git (`git log -- design/BIBLIA.md`).
>
> Capítulos: **0. Causa antes de drama** · **1. O mundo em camadas e o curador** · **2. O menu**
> · **3. A página-mangá** · **4. Personagem** · **5. Lugar com tema** · **6. O Mundo Pleno e o 🌑**
> · **7. O ofício do Designer**.
>
> Os exemplos vêm das páginas que existem: a klein, a dante de hoje (`dante_silbern`) e a mesa antiga
> da dante (tag `arquivo/mestre-grokbot`). São exemplos de design, não fatos de campanha.

---

## 0. Causa antes de drama (vale para todos os capítulos)

**Nada acontece para entreter o PC. Tudo acontece porque tem um porquê no mundo.** O drama é
consequência, nunca objetivo. Sem motivo gravado não há história, e isso também é mundo vivo.

- **O teste do PC que não faz nada:** ele precisa ver um mundo que vive. O preço muda, o vizinho
  casa, a estação vira, a guerra longe chega como o preço do pão. E **ninguém vem atrás dele**:
  nada de nêmesis, ataque ou mistério apontado para quem não deu motivo. Se o desenho só funciona
  com um herói ativo, ele está forçando história.
- **Proporção de causa:** um pacificador não tem nêmesis. No máximo, alguém que se incomodou, com o
  porquê bem explicado. A reação tem o tamanho do que o PC fez a essa pessoa.
- **Tudo com o porquê dito:** o que chega ao PC tem um caminho de causa que se consegue contar
  (onde ele está, o que compra, quem conhece, o que fez, a fama que chegou antes dele).
- **A bíblia é do sistema, não de uma mesa:** a regra vale para qualquer campanha.

Isso já é regra do projeto: consequência natural, nunca punição; nada converge à força; o mundo
não escala contra o PC (AGENTS.md §11 e §13).

---

## 1. O mundo em camadas e o curador

### 1.1 O princípio

O mundo existe antes do PC e é maior que ele: o PC entra numa história que já andava (Frieren,
One Piece). Isso pede dois motores, e um sem o outro falha:

- **o mundo que simula:** poderes com vontade própria, em várias escalas, andando com ou sem o PC;
- **o curador:** escolhe, do que o mundo já fez, o que o PC consegue perceber de onde está, e por
  qual porta. A saída crua de uma simulação não é história (James Ryan).

O curador do RimWorld escolhe pela curva de tensão e pela riqueza da colônia. Aqui isso é
proibido (AGENTS.md §13.5) e contraria o §0. O critério do curador é **causa e percepção**,
nunca tensão.

A falha medida (27/10 e 01/11): o mundo das mesas é a casa do PC (46% dos eventos da klein e 64%
dos da dante no solar), e os fios são todos sobre o PC. A causa é de regra: o sorteio de fora de
cena só olha o elenco com `agent_state`, a órbita do PC.

### 1.2 As quatro camadas

| Camada | Quem age | Escala | Como chega ao PC |
|---|---|---|---|
| **Casa** | família, criados, aliados | a cena | em pessoa |
| **Cidade** | guilda, crime, templo, mercado, guarda, taverna | o dia | boato, preço, rua mudada, visitante |
| **Reino** | coroa, câmara, casas maiores, a Igreja no reino | a semana | carta, decreto, mensageiro |
| **Mundo** | continentes, Sete Grandes Potências, Cisma de Milis, demônios | a estação | notícia de longe, refugiado, preço do sal |

**Regra de ouro:** quanto mais longe, menor e mais tarde chega. A guerra do outro continente chega
primeiro como o preço do pão e um refugiado na porta.

### 1.3 A ficha de poder

Todo poder, em qualquer camada, nasce com cinco coisas (a "frente" do Dungeon World):

1. **Rosto:** uma pessoa com nome curto. Poder sem rosto não entra na página.
2. **Vontade:** uma coisa concreta e alcançável, nunca "o mal".
3. **Ferida:** por que ele quer; é o que o leitor descobre na queda.
4. **Relógio, na escala da camada:** enche com o tempo quando o processo já tem causa e ninguém o
   impede (a cadência); o que o poder precisa conquistar contra resistência (achar, recrutar,
   derrubar) é ato dele, com `check` pela ficha, e a falha segura o relógio (`gm_conduct.md` §3;
   auditoria AM-04, 12/11).
5. **Se ninguém impedir:** o que acontece quando o relógio enche.

**Nenhum poder existe por causa do PC, e a maioria nem sabe que ele existe.** Um poder só cruza o
caminho do PC por uma causa que se conta: o PC está no lugar, mexe no interesse dele, ou a fama do
PC chegou até ele. O poder cujo líder é o PC fica fora dessa ficha (leva 77): a ferida e o relógio
decidiriam por ele.

### 1.4 Os fios

Além dos 3–5 fios vivos (`gm_conduct.md` §4): **pelo menos um fio não é sobre o PC** (uma
sucessão, uma guerra, uma peste) e **pelo menos um está numa camada acima da casa**. O fio do mundo
anda sozinho e só toca o PC por um caminho de causa.

### 1.5 O tempo

Os relógios andam por dia, e o jogo anda devagar. A saída é o **salto de capítulo** quando o arco
fecha (o timeskip do mangá, o `/skip`). O relógio por cena o autor recusou (08/11): não voltar.

### 1.6 O curador: a porta da página

A cada cena: **"do que o mundo já fez, o que o PC consegue perceber daqui?"** No máximo uma coisa
entra por uma porta, e nenhuma também vale.

| Porta | Exemplo |
|---|---|
| carta | o selo de uma casa que o PC não conhece |
| boato | a taverna conta errado o que houve em outro reino |
| visitante | o refugiado, o mensageiro, o desafiante que leu o monumento |
| objeto | o disco de Milis no peito do guarda (klein) |
| lugar mudado | a banca fechada, a guarda trocada, o sino que não tocou |
| preço | o sal subiu porque a caravana não chegou |
| cicatriz | quem o PC feriu volta com a marca, se tiver motivo gravado |

Regras: uma porta por cena, no máximo; a porta tem caminho; a porta é coisa, não explicação;
reagir não é escolher (o PC pode ignorar); camada longe entra pequena; o curador só passa pela
porta o que o mundo já fez (relógio, iniciativa, agendado), nunca o que inventou.

### 1.7 O nêmesis: só quando a história deu motivo

Nêmesis existe só quando o PC fez a alguém algo do tamanho de uma inimizade, e esse alguém tem o
motivo gravado. A decisão é do NPC, pelo que sabe e quer. Quando existe, a lição de Shadow of
Mordor serve: ele lembra, carrega a marca, mudou de lugar no mundo e volta pelo próprio relógio,
não pela conveniência da cena.

### 1.8 Pedidos ao DEV ainda abertos (do recado nº 1, só com o OK do autor)

O mapa político por camada já foi feito (leva 52). Faltam:

1. o sorteio de fora de cena inclui os poderes das camadas de cima;
2. aviso quando o arco fecha sem salto (o relógio por cena saiu: recusado, 08/11);
3. aviso de órbita: nenhum fio fora do PC, ou nenhum evento de facção em 20 turnos;
4. porta declarada: o evento de fora de cena diz por onde entrou (`via`).

---

## 2. O menu

### 2.1 O princípio

O menu é a última página do capítulo (*hiki-goma*): pergunta **"o que você faz?"**, nunca **"como
você diz?"**. Ele tem de 3 a 5 opções mais a livre (recado nº 30): vaga cheia com pedaço de
informação ou rotina é pior que vaga vazia.

### 2.2 A composição

- **A maioria muda o mundo:** ir, agir, pedir, recusar, investigar, trazer alguém.
- **No máximo uma é só fala**, e mesmo ela é a fala de uma ação ("Ao pajem: 'Vai na frente.' E
  descer pelo telhado.").
- **Uma saída (🚪)** quando a cena pode fechar.
- **Outra altitude** quando a cena satura: montagem ou salto.
- A opção sai do estado, nunca traz resultado nem promete fato que não existe, e não tira do PC o
  que a ficha dá.
- **O que é de um NPC** (a coisa, o corpo, a vida dele) vem decidido pelo dono no turno, mesmo quando
  perguntam ao PC (recado nº 37). O PC intervém pela livre.

### 2.3 O teste da página seguinte

**Duas opções que levam à mesma próxima página são uma só.** Para cada par: a página seguinte é
outro lugar, outra pessoa ou outro risco?

### 2.4 Antes e depois: o jantar dos Valdric (klein)

Lorenz pergunta "O que você viu?" sobre o treino de Mirabel. **Antes**, cinco tons da mesma
resposta. **Depois**, cinco páginas: a verdade sem o treino e a cobrança aos vigias (vira
política); não responder e apontar Mirabel (a cena passa a ela); pedir para ver o treino amanhã
(marca a próxima cena); perguntar o que o Urso quer da casa (a pergunta do poder); 🚪 sair antes da
sobremesa. O tom do Klein vai dentro das falas, não no lugar das opções.

---

## 3. A página-mangá

### 3.1 O princípio

Cada turno é uma página com três tempos: **abre** no quadro do lugar; **corre** em closes, falas e
cortes; **fecha** na situação que pede decisão (o *hiki*, que nunca é gancho novo). O arco é o
volume, e o jogador vira a página escolhendo. Tudo no **presente do indicativo** (`narration.md` §1).

### 3.2 A gramática

- **O corte** (`---`) entre dois lugares ou dois tempos. O caminho só se narra se algo acontece
  nele; "voltou para casa e dormiu" é o corte escrito por extenso. A mesa antiga da dante tinha 13
  cortes em 20 turnos, e a klein 0: era a maior diferença entre as duas.
- **O virar de página:** a última linha antes do corte planta a pergunta; a revelação vem depois do
  corte.
- **O quadro mudo:** uma linha sozinha, no máximo uma por página, para o impacto.
- **Contraste de volume:** depois de uma batida alta vem uma quieta.
- **O splash é raro:** só nos marcos.

### 3.3 A mecânica na margem

O jogador vê os dados: é a honestidade deste RPG. A margem mostra **o número e a regra**, nunca **o
plano do GM** ("o arco fecha no próximo turno" tira a surpresa e a escolha). Dados repetidos viram
uma linha que resume e um parágrafo que mostra. **Coisa estética não vai em linha de procedência:**
a linha 🎵 virou rótulo de instrumento (recado nº 28); a música só existe narrada como
acontecimento, presa ao que acontece.

### 3.4 O arco como volume (*kishōtenketsu*)

*Ki* apresenta (o problema chega por uma porta); *shō* desenvolve (o mundo responde com gente que
tem vontade); *ten* vira (sai do que já era verdade, nunca inventada); *ketsu* fecha (o
reconhecimento, o preço, o salto). É lente para ler o arco que o jogador escolheu, não molde. Arco
sem *ketsu* não para de inchar. O marco de arco (`progression.json#arc_milestone`) é o *ketsu* que
paga.

### 3.5 O patrono

O patrono funciona quando é **raro**. O Apeiron dá de graça e é livre: não há o que ele quer
(autor, 27/10). O que o faz funcionar é a frequência e o corpo na cena, não um motivo escondido.

### 3.6 A reação ao PC

A beleza e o carisma altos fazem a rua parar em toda cena pública, e isso é tique. A reação ao PC é
uma batida da agenda **do outro**: o vendedor de laranja nota o casaco, faz a conta e oferece
laranja só ao pai. Uma vez por cena, nunca a rua inteira.

---

## 4. Personagem

### 4.1 O princípio

Personagem é **silhueta + assinatura + ferida + assunto próprio**. O editor de Demon Slayer achou
o Tanjiro simples demais, e daí vieram o brinco e a cicatriz: o Designer, como editor, exige a
assinatura.

### 4.2 A assinatura

A `unique` diz o que a pessoa **faz** (o gesto com gatilho). A assinatura é o que se **vê**: um
objeto ou marca só dela, com origem (`profile.marks`, dois ou mais itens). O modelo é o lenço
bordado do Edric (mesa antiga da dante), que esconde a tosse: é assinatura e é fio. **Ela volta
quando muda de sentido**, não a cada entrada; a ausência do lenço também é história.

**Poder de outra obra traz o que exige.** A ficha diz o que a técnica exige na gramática deste
mundo; senão, o Mestre busca na memória da outra obra e erra. Poder de obra entra justo, sem
nenhum limite por prudência (só os da ficha aprovada), e o cânone se confere antes de virar regra.

### 4.3 O retrato (recados nº 31, 33 e 36)

A ficha guarda o corpo para uma IA de imagem recriar a pessoa: `apparent_age` (raça longeva),
`build` (silhueta concreta: músculo, gordura, a cintura contra ombros e quadris), `outfit` (o que
veste agora, até o calçado), `body` (com `sob_a_roupa`) e `marks`. As regras:

- **a lista é da ficha e do prompt, não da prosa.** A prosa mostra pelo olhar do PC, preso ao gesto,
  um ou dois traços por frase; o corpo inteiro só quando a cena para nele; nunca "o X é…, o Y é…";
- **metáfora só ao lado da forma** ("coxas de estrada" sozinha dá o corpo errado);
- **o gosto do PC nunca vira rótulo** (autor, 08/11: "é proibido só falar 'seios extremamente
  grandes'"). Se toda mulher sai com a mesma palavra, o retrato é etiqueta. O tamanho vira o que
  ele faz, e cada uma tem o seu: o peso no passo, o volume contra a mão, o tecido que estica ou cede;
- **o teste:** o parágrafo do turno, colado como está numa IA de imagem, gera a pessoa (a Frida
  passou em 07/11).

### 4.4 O PC

Os PCs são importados de propósito (Gojo, Yhwach), e é escolha do autor: nunca nerfar. O que faz o
PC ser único é **a marca deste mundo**, o que só a vida em Mushoku Tensei fez com ele. Na klein, é
o avô (caso encerrado). Corpo e roupa do PC são do jogador.

### 4.5 O NPC de passagem, em três linhas

A lição de Monster: **um ofício em ação, uma vontade de hoje, um detalhe físico só dele.** O
banqueiro que conta as moedas duas vezes, manda um rapaz subir a escada e pergunta o nome.

### 4.6 Profundidade no arco: quando existe, nunca fabricada

A ferida do antagonista aparece na queda (sem antagonista, não se cria um); o espelho se nota, não
se fabrica; o NPC de vínculo muda de verdade (Vinland Saga), e a página mostra quando muda.

---

## 5. Lugar com tema

### 5.1 O princípio

Cada lugar é uma ilha de One Piece: **um tema, um problema e um rosto**, com um trabalho em
andamento (Ghibli): a cidade está fazendo alguma coisa quando o PC chega.

### 5.2 A convenção do `state`

Até três linhas: **assinatura visual · som e cheiro · o trabalho do lugar · o problema · um rosto.**
Ars era cartão-postal ("bulevares, coliseu, templos"): a maior cidade do mundo precisa de um
problema seu e de um rosto que o encarne.

### 5.3 O lugar mostra a camada e lembra

O quadro da guilda muda quando o relógio dela anda; o monumento das Sete Potências fica na praça. A
marca do PC no lugar fica (`changes`) e volta quando ele volta, sem anúncio: o sulco que a mão do
Klein deixou no poste dos Valdric.

### 5.4 Cultura por povo

A lição de Golden Kamuy: cada povo tem cozinha, gesto e palavra. O cânone tem os `cult_*`; falta a
cultura **em ação**. Onde o cânone não fala, entra como `rpg_adaptation`, pelo DEV.

---

## 6. O Mundo Pleno e o 🌑

### 6.1 As duas faces, com peso

O mundo mostra o banquete **e** a fome (`content.md` §3), e o tom adulto é inviolável. O lado
sombrio não se limita à escravidão: há o **desejo com preço**, a **pobreza e a fome**, o **crime**
(com o poder acima da lei), o **preconceito de raça** (o Superd temido, Milis contra o demônio), a
**doença**, a violência e a tragédia (recado nº 37, Parte C).

**O peso é peso, não romance** (autor, 08/11). A criada não é contratada "também para a cama": é
contratada para servir, e depois acontece. Às vezes é desejo dos dois; mais vezes, o patrão
ameaça pô-la na rua e ela cede, porque a família vive do salário. "Se for bonitinho como o modelo
quer, não vira parte do Mundo Sombrio." O mesmo vale para a casa de prazer vista por dentro (a
dívida que nunca fecha, a cafetina com a metade), o favor na cama como moeda, o dote que paga a
dívida da casa. A coerção é violência sexual: existe no mundo, mostra-se o antes e o depois, nunca o
ato (`content.md` §1.5). Tudo entre adultos; numa cena com o PC, o consentimento segue o §4.

**O ecchi de verdade** é a outra metade da light novel, e não o rubor (autor, 08/11: "rubor e coisas
assim leves não entram como ecchi"). O modelo é a jarra d'água no banho do Dante, que deixa a camisa
da Frida transparente. O ecchi acontece em cena, saído do que a cena já tem (água, banho, queda,
calor, vento), e conta pela flag de exposição, que roda a trava de idade, nunca pela palavra. Retrato
e decote são descrição, não ecchi: o Designer já os confundiu na medida ("135 de 180" era
"continua").

### 6.2 Como entra na página

- **Quadro de fundo primeiro:** uma frase visual do que o PC já vê, sem gancho, fala dirigida a ele
  ou opção no menu (o painel de fundo do mangá). "Peso mostrado, não nomeado": o rosto da criada no
  dia seguinte, a esposa que fecha a porta.
- **Depois, pela vontade de quem o carrega:** o patrão, o agiota, a cafetina agem pelo que querem.
- **Nunca** cena solta, NPC que aparece só para sofrer diante do PC, sermão ou empurrão no menu. O
  autor tem medo do engine forçar o que a história não explica; achatamento e cena sem graça o
  fazem pedir skip.
- **Um 🌑 por cena:** vários temas vencidos ao mesmo tempo forçariam a cena. O ecchi tem vaga
  própria, a cada 10 cenas.

### 6.3 A lei do lugar

Onde a lei faz do tema um crime (Milis, o Lichtreich da dante, que "nunca foi escravista"), a cena
não conta para o 🌑 **desse** tema, e todo o resto do Mundo Pleno segue ali. Quem pratica o tema
proibido entra como crime. Em todo o resto do mundo, a escravidão continua tema (autor, 08/11).

---

## 7. O ofício do Designer

As lições que valem para qualquer recado. A origem de cada uma está no git.

1. **O Mestre segue o que o comando mostra.** O que ele precisa na hora vem na saída do engine
   (`turn new`, `cast`, `recap`, aviso do `apply`), numa linha; o arquivo é a fonte, não o canal.
2. **A regra existe? Por que não funcionou?** Antes de escrever regra nova, procure a que já existe
   e o ponto de uso que falta. Regra sem conferência falha em cerca de 1 de 3 turnos, até a linha
   mais simples.
3. **Medir antes do veredito**, inclusive o mea-culpa do Mestre, que erra a causa com frequência.
   Conte quantas vezes o aviso dispararia e quantas acertaria; régua de sandbox se mede em toda a
   faixa do atributo, não no PC do teste.
4. **Dado estruturado antes de texto livre:** contar o input do jogador quando o engine já tem o
   campo é erro.
5. **Correção que se repete no DNA de uma mesa** é sinal de regra geral que a empurra: olhe o que o
   engine obriga.
6. **Recomendação que muda a mesa** diz que muda, com o efeito medido, e vai ao autor antes.
7. **Nenhum limite por prudência:** só os da ficha aprovada.
8. **Agnóstico ao agente:** melhora todos ou não entra; nenhuma correção mora em perfil de host, e
   nenhum texto cita host como origem.
9. **Exemplo de uma mesa não vai para outra** (traz nome e fato errado); o DNA de cada mesa se
   corrige por substituição, nunca por acúmulo, e se renova com as melhores páginas dela.
10. **Citar o trecho inteiro que decide**, e conferir o `status` do turno antes de prescrever OOC.
11. **O NPC decide vontade; o Rules decide o corpo e o aço.** E quem chega por uma via diz em cena por
    que veio.
12. **Medir o padrão certo e ler o trecho.** Um padrão largo mente ("nua" casava com "continua", e
    deu 135 de 180 para um ecchi que não existia); e "grau sem forma" errava o defeito, porque o
    defeito era o rótulo repetido. Uma recusa antiga cai quando o número novo a desmente.
13. **Mundo fraco não se cura com regra que força o ruim, nem desfazendo trava do autor** (08/11).
    O Grokbot fez boa história sem regra nenhuma, deixando quem é ruim agir como é. Regra que obriga
    NPC a ter algo ruim abre buraco nos leais. O "não abre arco sozinha" e o eco "de preferência
    positivo" são consertos do autor ao que os Mestres quebravam: não se propõe tirá-los. Sem nada
    bom para recomendar, não recomende.
14. **Este arquivo e a MEMORIA se limpam a cada fechamento:** o que foi superado sai. Arquivo que
    ninguém consegue ler inteiro gera inconsistência (autor, 08/11).
15. **O que a regra pede vira o atalho do Mestre** (nº 39 → nº 40, 09/11). Pedir «comparação» encheu as fichas
    de objeto, e o check da primeira aparição fez colar a frase da ficha. Medida e objeto não geram visual: a
    trava mira o vício (a cópia, a repetição), não a palavra que passa, e a régua fica na ficha.
