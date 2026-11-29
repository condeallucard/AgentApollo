# RULES — ECONOMIA E MAPA
## (seções 36 e 38 — recorte literal)

> Bloco extraído de `NARUTO_SISTEMA_MESTRE_v2_4.md` SEM ALTERAÇÃO
> DE CONTEÚDO. Nenhuma linha foi reescrita ou reordenada.
>
> ⚠️ **OS NÚMEROS DE SEÇÃO NÃO MUDARAM.** Índice em `SISTEMA.md` §5.
>
> **CARREGA QUANDO:** missão, pagamento, preço, compra, renda, negócio, venda; viagem, distância e velocidade.
> **DEPENDE DE:** 9 (rank), 32 (Velocidade), `world/ORDEM` (quem contrata e quem paga), `world/lore-geografia.md` (os KM).

---

## 36. Missões, Ranks de Missão e Economia

```
Substitui a Guilda de Aventureiros. A diferença é política: o
PC não escolhe missão num balcão — ele RECEBE designação. Toda
recusa é registrada.

  RANK │ NATUREZA                        │ PAGAMENTO
  ═════╪═════════════════════════════════╪══════════════
  D    │ serviço civil: capinar, achar   │ 5k–50k ryō
       │ gato, carregar carga. Genin.    │
  C    │ escolta, entrega, monstro,      │ 30k–100k
       │ bandido comum. Genin+ com jonin.│
  B    │ inimigo shinobi provável;       │ 80k–200k
       │ espionagem. Chunin+.            │
  A    │ shinobi de elite, guerra,       │ 150k–1M
       │ assassinato político. Jonin.    │
  S    │ risco de morte estrutural;      │ 1M+
       │ segredo de estado. Kage designa.│

  ⚠️ [23/09/2026] OS CINCO VALORES SÃO OS DO FIRST FANBOOK [FB1],
  degrau por degrau. Nuance da fonte, dita e NÃO aplicada: o FB1
  chama-os de "fees" — o que o CLIENTE paga à vila. A leitura da
  TM-28 (a coluna é o líquido do PC) é decisão do jogador sobre um
  ponto em que a obra se cala: ela não publica a divisão.
  ⚠️ A COLUNA PAGAMENTO É O QUE O PC RECEBE. NÃO se aplica
  fração nenhuma sobre ela. `[TM-28 · 20/09/2026 — JOGADOR]`
    ESTA LINHA DIZIA, ATÉ 21/09/2026: *"A VILA FICA COM A MAIOR
    PARTE. O shinobi recebe uma fração — historicamente ~1/3."*
    Ela e a tabela eram DUAS CAMADAS INCOMPATÍVEIS, e aplicar as
    duas contava o pagamento duas vezes. A prova é aritmética e
    o jogador a fez jogando: **rank D pagaria 1.600 ryō** —
    menos que quatro refeições de barraca, para uma missão.
    ⚠️ E O "historicamente" ERA INVENÇÃO DESTA MESA VESTIDA DE
    FATO. A obra nunca publica split vila/shinobi. Palavras dele:
    *"se a Vila fica com 1/3, essa regra não existe, porque o
    Autor não disse quanto cada vila fica — ou seja você criou."*
    É o AGENTS §3.9: invenção geral que soa canônica é o caso
    exato da L-02, e devia ter nascido marcada.
  ⚠️ O QUE CONTINUA CANÔNICO, E NÃO MUDA: **CAN-33 ⬛** — missão
  tem rank e o pagamento PASSA PELA VILA; o cliente contrata a
  vila, não o shinobi. O que a vila cobra do cliente é BRUTO, é
  cor do DM e NÃO SAI DESTA TABELA. Só o líquido do PC sai daqui.
  ⚠️ **O RANK S É ABERTO DE PROPÓSITO, E A TRAVA É FONTE.**
  `[TM-21 · 20/09/2026 — JOGADOR]`
    O S é o único rank sem topo na tabela, e ficava "1M+" sem
    nada dizendo o que move o número para cima — na mesa o DM
    publicou 3.000.000 escolhendo no olho, que é o defeito que a
    56 e a 33-C existem para matar em outros lugares.
    ⚠️ NÃO SE FECHA O TOPO, e isso é escolha declarada: um S é
    "risco de morte estrutural; segredo de estado" (a tabela
    acima), e não há limite ao que um estado paga para
    sobreviver. Fechar o topo seria inventar um número onde a
    obra não tem nenhum — a L-02 outra vez.
    → **PISO: 1.000.000, e ele é o topo da faixa A.** Um S nunca
      paga menos que o melhor A, e essa âncora já estava na
      tabela; ninguém a tinha lido como âncora.
    → **ACIMA DO PISO, O MULTIPLICADOR DECLARA A FONTE**, antes
      de o PC aceitar (a 38-2 já exige que o preço seja publicado
      antes do aceite). Fonte é fato da ficção, nunca ajuste: o
      que a captura entrega de INTELIGÊNCIA, o que a falha custa
      à vila, quantos morreram tentando antes.
    → EXEMPLO TRABALHADO, da própria mesa: DIA 81, TAKIGAWA MUEN
      capturado VIVO. Vivo vale mais que morto porque fala — a
      fonte é inteligência, não generosidade do DM.
    ⚠️ É A MESMA TRAVA DA 33-C, palavra por palavra: **não se
    proíbe número alto; obriga-se a dizer DE ONDE ELE VEIO.**
    → [01/10/2026 · TM-38 · jogador] A FONTE VIROU RÉGUA:
      `world/dados/regua-missao-s.json` — piso × ALVO (o maior
      eixo na 56; fora da escada ×10) × VIVO ×2 × CARGA ×1,5
      (kekkei genkai com CAN-NN, ou segredo de estado), e nunca
      menos que 1/10 da recompensa do Bingo do alvo (Chiriku: 30M).
      [REGRA DO SISTEMA — não canônica]. "Ficar no piso por
      preguiça" é o defeito; o DM se esforça por número que saia
      do ALVO.
    → TRAZER UM S VIVO É QUASE IMPOSSÍVEL: vale ×2 e o feito é
      extraordinário. A Torre NUNCA pede vivo como se fosse o
      normal; pede quando a ficção dá a razão (o que ele sabe).
    → FECHAR É UM COMANDO: `mesa.py <slug> missao-fecha <fio>
      "resultado" --frase "o que o mundo diz" --alvo <npc> [--vivo]`
      paga, escreve o feito (11-C), cobra alcunha e Livro Bingo
      (11), anda a facção e fecha o fio. A missão paga E o mundo
      fica sabendo.

  ⚠️ MISSING-NIN MERCENÁRIOS (Kakuzu, Zabuza) continuam ganhando
  mais e morrendo cedo — mas pelo motivo que sempre foi o
  verdadeiro, e não por uma fração inventada: eles pegam o
  contrato que vila nenhuma aceita, sem designação, sem time e
  sem ninguém para vir buscá-los.

MOEDA: RYŌ. Preços ESTÁVEIS por região (anti-inflação E
anti-miséria — renda legítima nunca é suprimida pelo DM).
  refeição em barraca 70 │ noite em pousada 3k │
  kunai 300 │ katana boa 60k │ pergaminho de selo em branco 2k │
  papel-bomba 1k │ pílula de soldado 5k │ casa modesta 2M │
  propriedade de clã 20M+
  ⚠️ [25/09/2026 · JOGADOR] A REFEIÇÃO DIZIA 500 e era o único
  preço fora da régua 1 ryō ≈ 10 ienes (36-4 ①), que os outros
  seis seguem. Consumo e luxo: ver a tabela da 36-4.

⚠️ DINHEIRO NÃO É RECOMPENSA DE MUNDO, EM NENHUM VALOR.
TODA missão já paga por definição, e ryō se ganha caçando,
vendendo, ensinando, negociando e herdando. Dinheiro é o PISO
da economia, não prêmio de quem quase morreu num rank S ou A.
Nunca entra no ledger da 55, nem somado, nem "em quantia
excepcional". Pagamento generoso é bom e é bem-vindo — só não
quita dívida nenhuma.

RENDA ALTERNATIVA CANÔNICA: caçar recompensas do Livro Bingo,
negócio civil (loja de armas, restaurante), ensino, escrever
(Jiraiya vivia de Icha Icha e financiava a própria rede de
espionagem com isso), contrabando, jogo.

36-3. INSTRUÇÃO TEM VENCIMENTO — o ensino é trabalho, e trabalho
      se paga `[promovida do save em 21/09/2026 · era RM-09]`

  ⚠️ O BURACO, e quem o achou foi o JOGADOR em 14/09/2026:
  *"não me faz muito sentido ter uma atribuição e não ser pago,
  ensinando e não receber... Kakashi teria morrido de fome."*
  A linha acima JÁ LISTAVA "ensino" como renda canônica — e
  nenhum número descia dela, então na prática ninguém recebia.

  → TURNO DE INSTRUÇÃO CUMPRIDO PAGA **40.000 ryō**, inteiro.
  → ÂNCORA DO NÚMERO, e ela é o ponto: é um turno de trabalho de
    **rank C sem risco** (a tabela acima dá C = 30k–100k). Não é
    número novo — sai da mesma faixa que já existia, como a 33-C
    manda (a trava não é teto, é FONTE).
  → É DESPESA INTERNA DA VILA, como instrutor de Academia. Não há
    cliente, e por isso não há bruto a declarar.

  ⚠️ NÃO CRIA SALÁRIO DE POSTO. Konoha continua sem vencimento por
  alguém ser jōnin; isto paga TRABALHO ENTREGUE, que é o que a 36
  já dizia em letra.
  ⚠️ VALE PARA QUALQUER MESA, e foi por isso que subiu: ensinar
  é renda canônica no mundo shinobi, não um arranjo desta campanha.
  ⚠️ ELA NASCEU COMO EXCEÇÃO E A EXCEÇÃO SE DISSOLVEU. Enquanto a
  36 mandava o shinobi receber "~1/3", esta regra precisava dizer
  "INTEIRO, sem a fração". O TM-28 removeu a fração (ela contava o
  pagamento duas vezes e era homebrew), e agora "inteiro" é o
  caso normal. **A exceção estava certa desde 14/09 e a regra é
  que estava errada** — ninguém somou as duas na época.
```

**36-2. O TEMPO FORA ENTRA NO RANK E NO PAGAMENTO**
`[v2.8 — do save da gojo, RM-02]`

```
Levantada pelo JOGADOR em 09/09/2026. A tabela da 36 classifica
missão só por NATUREZA — escolta, entrega, bandido, espionagem —
e é OMISSA sobre DURAÇÃO. A omissão produz um absurdo econômico
que qualquer jogador acha em uma semana de jogo:

  uma escolta que prende o shinobi OITO DIAS fora paga o mesmo
  que uma de meio dia, e portanto NUNCA compensa contra um
  trabalho local de rank igual ou menor.

Sob essa regra, ninguém racional aceita missão longa — e o mapa,
que a 38 declara "obstáculo REAL", deixa de ter preço.

  → DIAS FORA SÃO CUSTO DA MISSÃO. Sobem a faixa de pagamento
    DENTRO do rank; missão longa o bastante sobe DE rank.
  → O QUADRO PUBLICA A ESTIMATIVA, e ela é do ESCOLTADO ou do
    trajeto padrão — faixa 6–9 da 38-2, que é onde vive quem lê
    o quadro. NUNCA é a estimativa do PC.
  → ⚠️ TRAVA DO DM (N16 da 46): o DM NÃO anuncia dias de estrada
    como se fossem do PC sem passar pela 38-2 antes. PC de
    Velocidade alta chega em horas onde o quadro previu dias, e
    ISSO É GANHO DELE — o pagamento não encolhe por ele ser
    rápido, porque o preço foi publicado antes de ele aceitar.
    Já aconteceu nesta mesa e foi o jogador que pegou.
  → NÃO MUDA A 36 EM NADA MAIS: o pagamento continua passando
    pela vila (CAN-33 ⬛) e dinheiro continua NÃO sendo
    recompensa de mundo (55), em valor nenhum.
    ⚠️ ESTA LINHA TAMBÉM DIZIA "~1/3 para o shinobi" até
    21/09/2026. Era a segunda cópia da fração — e duas cópias
    divergem: consertar só a de cima teria deixado esta mentindo
    sozinha (L-12). Ver a trava no topo da 36.
```

**36-4. O NEGÓCIO — MERCADO, ROTA E FAMA**
`[25/09/2026 — JOGADOR, da S05: o Fumo do Hakujitsu e o Pub Gojo]`

```
O BURACO: renda civil era "canônica" (a 36 lista negócio, e o Gatō
é mais rico que muito Daimyō) e nenhum número descia dela. O DM
chutou teto, inventou imposto, e o mundo nunca veio comprar.

① A RÉGUA E O PREÇO  [REGRA DE MESA — a obra não publica câmbio]
  1 ryō ≈ 10 ienes. Âncora: seis dos sete preços da 36 já seguem.
    lámen de barraca 70 │ refeição em restaurante 150–300 │
    cerveja ou copo de saquê no bar 30–60 │ garrafa de saquê
    comum 150–250 │ saquê fino 500–1k+ │ maço de tabaco comum 30 │
    fumo de cachimbo fino 100–200 │ chá bom (100 g) 100
  LUXO é o que custa 10× ou mais o consumo equivalente. Preço do
  produto do PC é DO JOGADOR; a tabela diz onde ele se situa.

② SEM TETO DO DM — O TETO É ESTRUTURA, E ESTRUTURA TEM FONTE
  renda/semana = Σ mercados abertos × volume × margem.
  O que limita é declarado, nunca estimado no olho (a trava da
  33-C): o PORTE da praça, a CAPACIDADE de produção (decisão e
  investimento do jogador) e a ROTA até lá (38).

③ O PORTE DA PRAÇA — volume por semana de UM produto de consumo
  [mecanismo: classe de mercado do ACKS · âncora: o único número
   MEDIDO em mesa, Konoha ≈ 1.000/semana, S05 DIA 161-170]
    aldeia / posto de estrada ......... 50
    cidade de posto / porto pequeno ... 250
    cidade-castelo (Tanzaku-gai) ...... 1.000
    vila oculta grande (Konoha) ....... 1.000   ← medido
    capital do Daimyō ................. 2.000
  LUXO vende 1/50 disso (Konoha ≈ 20/semana). Cada produto tem o
  seu (fumo e saquê não disputam o mesmo volume).

④ A FAMA ABRE O MERCADO — o mundo vem sozinho
  [mecanismo: a guilda que cresce província a província com a
   Regency do Birthright + o relógio do Blades · CAN-32: fama é
   registro de TESTEMUNHO]
  Cada praça que ainda não compra é um relógio no save:
    ⏰ MERCADO TANZAKU-GAI · 0/4 · ÚLTIMO DIA N · PRÓXIMO: …
  SEGMENTOS: 4 no mesmo país · 6 capital do Daimyō · 8 outro país.
  AVANÇA +1, fora de cena, por testemunho que VIAJA:
    → caravana que leva o produto passa por lá;
    → cada SEMANA de vitrine aberta (o Pub): +1 na praça com rota
      até a vila — a CAN-30 (vitrine) aplicada ao produto. QUAL
      praça é da engine, não do DM: a mais adiantada, empate a mais
      perto (`mundo.py <slug> --vitrine --dia N`, no fechamento);
    → forasteiro de lá que provou e voltou; festival.
  AVANÇA +2: presente do PC a um notável de lá (ação do jogador).
  CHEIO → nasce 🎬 COMPRADOR · QUANDO: hoje + dias de estrada (38)
  · QUER: comprar. Ele VEM, e a negociação é CENA — preço, volume
  e prazo são do jogador (a 44: pergunta-se, não se decide).
  FECHADO → a praça entra no fechamento semanal com o volume do ③.

⑤ ATACADO ≈ 2/3 DO VAREJO — quem compra leva a carga
  Âncora medida: o Oyamada pagou 100 no pacote de 150 (DIA 152).
  O frete e o risco da estrada são do comprador; o clã não paga.

⑥ O TERCEIRO LEITOR — A CORTE DO DAIMYŌ (a 11-B, porta ⑤)
  A 11-B diz que o mesmo registro é lido por gente diferente. Quem
  procura INSTRUMENTO lê o produto também: quando a capital do
  Daimyō abrir (ou o produto chegar à mesa de um senhor), a corte
  pode ENCOMENDAR — para o próprio consumo, para presente
  diplomático, para banquete. É 🎬 como qualquer comprador, e
  paga BEM. O preço é o da porta ⑤: AUTONOMIA — a corte quer
  exclusividade, prazo, a marca num tratado. Recusar é conteúdo.
  É vetor POSITIVO: ninguém vem tomar nada, alguém vem pedir.
  CAN-27 ⬛ (o Daimyō sustenta a vila com dinheiro) e CAN-48 ⬛ (as
  grandes são grandes pelo dinheiro do país) dizem que a corte
  tem de onde pagar.

⑦ ⚠️ SÓ VETOR POSITIVO — decisão do jogador, 25/09/2026
  O comércio NÃO gera arco negativo por iniciativa do DM: nada de
  concorrente, cópia, extorsão, bandido na rota ou sequestro
  "porque o negócio cresceu". Palavras dele: Heat deixa o DM
  criar muito arco nada a ver. A contrapartida do Blades (Heat) e
  o Gatō do cânone (rota tem dono que reage) ficam DECLARADOS E
  NÃO APLICADOS; só o jogador os liga.
  ⚠️ NÃO EXISTE imposto sobre comércio: nenhum CAN nem lore o
  cobre (o DM o inventou em 25/09 e retirou). Custo institucional
  sem fonte não se cita.
```

---

## 38. Viagem, Distância e o Mapa

```
O mundo é grande e não há teletransporte comum.
  A pé, ritmo shinobi (correndo por copas de árvore):
  ~100 km/dia sustentável, ~200 km em marcha forçada (custa
  chakra e um dia de recuperação).
  Konoha → Suna: ~3 dias forçados │ Konoha → Kiri: ~1 semana
  + travessia marítima │ Konoha → Kumo/Iwa: ~1 semana+

  ATALHOS EXISTENTES: invocação de montaria, Hiraishin (só
  para marcas já plantadas), Kamui (só o portador), planador
  de Deidara, aves-mensageiras e sapos-correio para
  INFORMAÇÃO (que viaja mais rápido que gente).

  REGRA: a distância é obstáculo REAL e narrativo. Não se
  encurta por conveniência. Se o PC precisa estar em dois
  lugares, isso é um problema de campanha a ser resolvido com
  rede, clones ou aliados — não com o DM encolhendo o mapa.

  ⚠️ DISTÂNCIA É OBSTÁCULO, NÃO É CENA. A viagem inteira roda
  em UM bloco narrativo (altitude BLOCO, 49-1). O evento de
  estrada acontece DENTRO do bloco, em 1–2 parágrafos, e só
  vira cena com menu se trouxer ESCOLHA REAL ou risco
  corporal. Caso contrário resolve na prosa e o bloco segue
  até o destino. Uma semana de marcha é uma semana no
  calendário, não uma semana de turnos.
```

**38-2. VELOCIDADE E O ENCOLHIMENTO DO MAPA**

```
A distância continua sendo obstáculo REAL — mas o que ela
cobra depende de quem está andando. O número da 38
(~100 km/dia) é o de um shinobi MÉDIO; ele não é o teto do
mundo, é o MEIO DA TABELA. Ignorar o atributo Velocidade no
mapa é injustiça mecânica e viola a 40.

  ESCALA DE DESLOCAMENTO (ritmo shinobi sustentável):
    1–5   civil ............. 25 km/dia · a pé, estrada
    6–9   genin/chunin ...... 60–100 km/dia ← base da 38
    10–13 jonin ............. 150 km/dia · 250 forçado
    14–16 elite/ANBU ........ 250 km/dia · 400 forçado
          → Konoha→Suna em 1,5 dia
    17–19 topo humano ....... 500–700 km/dia
          (A do Raio, Minato sem Hiraishin, Gai em portões)
          → Suna em 1 dia · Kumo em 2
    20    TETO HUMANO ....... 1.000+ km/dia
          → o continente inteiro em 2 dias. Konoha→Suna em
            meia manhã. AQUI O MAPA JÁ QUEBROU.
    21–22 acima do humano ... qualquer das Cinco Grandes em
          UM dia, quase sempre em horas. Viagem deixa de
          consumir dia de calendário.
    23–26 faixa Bijū ........ minutos a poucas horas.
          Distância vira anotação, não custo.
    27–29 ................... minutos, qualquer lugar.
    30    faixa Ōtsutsuki ... INSTANTÂNEO. Acima deste ponto
          velocidade deixa de ser deslocamento e vira
          PRESENÇA: o personagem não viaja, ele ESTÁ.

  ⚠️ A REGRA QUE SOBREVIVE AO ENCOLHIMENTO — o custo TROCA
  DE MOEDA, não desaparece. Mesmo em 30, três coisas não
  encolhem nunca:
    1. SABER PARA ONDE IR. Viagem vira custo de INFORMAÇÃO.
       Chegar em cinco minutos não serve de nada se o alvo
       está no endereço errado.
    2. PERMISSÃO. Aparecer dentro de Kumo é incidente
       diplomático, não é logística. Fronteira é política.
    3. O QUE ACONTECE ENQUANTO VOCÊ NÃO ESTÁ. Velocidade
       não faz o PC estar em dois lugares — isso continua
       sendo problema de rede, clone e aliado (38).

  CARGA: viajar carregando alguém desce UMA FAIXA da tabela.
  De 25 para cima, carregar é grátis.

  EVENTO DE ESTRADA: obrigatório até a faixa 16. De 17 a 22
  vira OPCIONAL — só se o PC parar por vontade própria. De
  23 para cima está SUSPENSO: não existe estrada onde não
  existe trajeto. O DM não inventa encontro para reintroduzir
  um custo que a ficha já pagou (violação da 40).

  ALTITUDE: a viagem continua rodando em BLOCO (49-1) até a
  faixa 19. De 20 para cima ela some da narração como custo
  e vira UMA LINHA — o PC chega. O bloco passa a ser sobre o
  DESTINO, nunca sobre o caminho.

  ⚠️ NOTA DE COMPANION: os tempos do arquivo de GEOGRAFIA
  são da faixa 6–9. Lê-los como verdade absoluta para um PC
  rápido é erro de execução.
```
