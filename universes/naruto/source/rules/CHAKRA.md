# RULES — CHAKRA
## (seções 5 a 8 do Sistema Mestre — recorte literal)

> Bloco extraído de `NARUTO_SISTEMA_MESTRE_v2_4.md` (PARTE II) SEM
> ALTERAÇÃO DE CONTEÚDO. Nenhuma linha foi reescrita ou reordenada.
>
> ⚠️ **OS NÚMEROS DE SEÇÃO NÃO MUDARAM.** Índice em `SISTEMA.md` §5.
>
> **CARREGA QUANDO:** custo de jutsu, exaustão, sobrecarga,
> velocidade de conjuração, treino de controle.
> **DEPENDE DE:** 9 (rank do jutsu, que define o custo base),
> 32 e 33 (rolagem e CD). Nada disso se duplica aqui.

---

# PARTE II — CHAKRA (O MOTOR)

## 5. O que é Chakra — as duas energias

```
CHAKRA = ENERGIA FÍSICA (do corpo, das células) + ENERGIA
ESPIRITUAL (da mente, da experiência, do treino) amassadas
juntas. Todo ser vivo tem. Shinobi treina para moldar.

  → ENERGIA FÍSICA cresce com condicionamento, alimentação,
    sono, idade. Corpo destruído = chakra menor.
  → ENERGIA ESPIRITUAL cresce com treino mental, estudo,
    experiência de vida, trauma sobrevivido.
  → Desequilíbrio entre as duas = jutsu falho. É por isso que
    o mesmo jutsu sai perfeito na mão de um e explode na mão
    de outro.

SISTEMA DE CIRCULAÇÃO DE CHAKRA: rede de 361 pontos (tenketsu)
percorrendo o corpo — a "anatomia" que Byakugan enxerga, que
o Juuken do clã Hyūga ataca, e onde ficam os Oito Portões.
```

## 6. RESERVA × CONTROLE (o eixo duplo canônico)

```
ESTA É A MECÂNICA MAIS IMPORTANTE DO SISTEMA. Chakra não é uma
barra só — são DUAS estatísticas independentes, e o cânone
inteiro depende dessa separação.

  RESERVA — quanto chakra você tem. Sobe com idade, treino
    físico, linhagem (Uzumaki: absurda), jinchūriki (obscena).
  CONTROLE — quão pouco você desperdiça. Sobe SÓ com exercício
    de precisão. Não tem atalho, não tem linhagem.

  RESERVA ALTA + CONTROLE BAIXO = Naruto genin. Chakra pra
    queimar, gasta 10× o necessário, não faz Bunshin simples.
  RESERVA BAIXA + CONTROLE ALTO = Sakura genin. Não aguenta
    combate longo, mas nenhuma gota se perde — e é por isso
    que ninjutsu médico só aceita esse perfil.
  RESERVA MÉDIA + CONTROLE PERFEITO = o teto de EFICIÊNCIA do
    mundo: nada se perde, e o pouco rende como muito.
    ⚠️ ESTA LINHA CITAVA "Tsunade, Kabuto, Itachi" E OS TRÊS
    SAÍRAM em 09/09/2026, por ruling do jogador. Ela ilustra o
    EIXO DE CONTROLE e estava carimbando RESERVA de brinde —
    classificava em reserva de chunin três pessoas que usam
    jutsu S, e era por isso que a âncora retida do Itachi
    reprovava no benchmark. Os três estão em 6-2, em Alta.

TABELA DE RESERVA `[v2.7 — T-9, escolhida por benchmark]`
  NÍVEL         │ PONTOS │ QUEM
  ══════════════╪════════╪══════════════════════════════════
  Civil         │ 10     │ não-shinobi
  Baixa         │ 60     │ genin recém-formado, iryō-nin puro
  Média         │ 120    │ chunin, jonin médio
  Alta          │ 300    │ jonin de elite, ANBU, Kage-tier
  Vasta         │ 900    │ Uzumaki puro, Kage de reserva
  Descomunal    │ 2500   │ jinchūriki, Hashirama
  Bijū          │ 7000+  │ Bestas com Cauda, Juubi-tier

CUSTO POR RANK DE JUTSU `[v2.7 — T-9]`
  E=2 │ D=5 │ C=12 │ B=30 │ A=75 │ S=190 │ SS=600+

⚠️ OS NÚMEROS ANTERIORES (v2.6) FICAM AQUI À VISTA. Trocar
  número e apagar o antigo impede auditar a troca:
    reserva  10 · 30 · 80 · 200 · 500 · 1500 · 4000
    custo     2 ·  5 · 15 ·  40 · 100 ·  250 ·  600
  ELES REPROVARAM, e a conta que os matou é esta: um
  Orochimaru de Reserva Alta com Controle Perfeito lançava
  UM jutsu S (188) e caía a 6% da reserva — "de joelhos,
  chakra se esgarçando" (8). Na obra ele invoca três Edo
  Tensei contra o Hiruzen e sai andando.
  O `engine/bench_chakra.py` mede sete critérios ancorados no
  cânone contra a meta 7,5: a tabela antiga tirou **5,66**;
  esta tirou **9,71**, escolhida por varredura de 42.000
  tabelas, e passa 5 das 6 âncoras retidas da rodada 3.
  REPRODUZ:  python engine/bench_chakra.py --busca

⚠️ A ÂNCORA RETIDA QUE AINDA FALHA, e ela é ANTERIOR a esta
  tabela: a linha "MÉDIA + PERFEITO = Tsunade, Kabuto, Itachi"
  logo acima classifica em reserva de chunin três pessoas que
  usam jutsu S. Com os números novos o Itachi paga 0,80 de um
  S (com os velhos, 0,43) — melhorou e não fechou. É ruling do
  jogador, não do DM, e está registrado como achado aberto no
  T-9 do `dev/TODO.md`. Enquanto não for decidido, aquela linha
  vale como ilustração do EIXO DE CONTROLE, não como
  classificação de reserva dessas três pessoas.

  MULTIPLICADOR DE CONTROLE — o custo acima é o custo IDEAL.
  Controle Ruim ×3 │ Médio ×2 │ Bom ×1,5 │ Ótimo ×1 │
  Perfeito ×0,75
  (é literalmente por isso que Naruto precisava de reserva
  de jinchūriki pra fazer o que Sakura fazia com 30 pontos)

EXERCÍCIOS DE CONTROLE (escada canônica de treino):
  1. Grudar folha na testa
  2. Escalar árvore sem as mãos (pés)
  3. Andar sobre a água (ajuste contínuo, o mais difícil)
  4. Cascata / cachoeira (fluxo hostil)
  5. Palma Mística sobre peixe vivo (padrão médico)
  6. Concentração de força (Byakugō, Tsunade — anos)
```

---

**6-2. A TABELA VALE PARA TODOS — e cada um é cada um** `[v2.7]`

```
[ESCOPO: MUNDO] A economia de chakra da 6 e da 8 NÃO é regra de
PC. Chakra é física deste mundo (CAN-01, CAN-02): o NPC paga o
mesmo custo, tem o mesmo teto e descansa pelas mesmas duas
operações da 8-2. Um NPC que luta sem nunca acabar não é forte:
é um NPC fora da regra, e a Justiça Absoluta (33) morre aí.

⚠️ E POR ISSO A RESERVA DELES SOBE JUNTO. A recalibração do T-9
não foi um presente ao PC — foi o conserto de uma tabela que não
sustentava NINGUÉM. Quem mais ganhou com ela foi o antagonista.

═══ O MÉTODO, quando o nome não estiver na lista ═══
  ① POSTO NÃO DECIDE (10: POSTO ≠ NÍVEL). Naruto era genin de
     registro com reserva de jinchūriki.
  ② DECIDE O QUE A OBRA AFIRMA SOBRE O VOLUME: linhagem de vida
     (Uzumaki), Besta selada (29), ou declaração explícita de
     que o volume é anormal.
  ③ NA AUSÊNCIA DE AFIRMAÇÃO, decide a função: genin=Baixa ·
     chunin e jonin comum=Média · jonin de elite e ANBU=Alta ·
     Kage e Sannin=Vasta.
  ④ CONTROLE é o outro eixo e se decide SEPARADO (6). Reserva
     modesta com Controle Perfeito é um perfil canônico inteiro,
     não um erro.

═══ A LISTA — ⬛ sai de regra do corpus · ⬜ é INFERÊNCIA MINHA ═══
⚠️ Leia a marca antes de confiar. O `world/CANONE.md` diz que
copiar a cabeça do modelo para um arquivo não é ter fonte; o que
muda é que agora existe UMA linha, citável, E O JOGADOR PODE
RISCÁ-LA. Quase tudo abaixo é ⬜.

  BIJŪ — 7000+ pontos
    ⬛ as nove Bestas e o Juubi (29) · ⬜ Kaguya · ⬜ Madara
      revivido com o Juubi
  DESCOMUNAL — 2500 pontos
    ⬛ TODO jinchūriki, por regra da 29 — Naruto, Gaara,
      Killer B, Yugito, Han, Rōshi, Utakata, Fū, Yagura
    ⬜ Hashirama · ⬜ Kisame (a obra o trata como volume fora de
      escala para quem não tem Besta) · ⬜ Obito e Madara em
      Rikudō
  VASTA — 900 pontos
    ⬜ Orochimaru · ⬜ Jiraiya · ⬜ Hiruzen (em declínio pela
      idade, e isso é fato de cena, não outro degrau) ·
    ⬜ Nagato · ⬜ Kushina e ⬜ Karin (linhagem Uzumaki de vida) ·
    ⬜ os Kage em exercício
  ALTA — 300 pontos
    ⬜ Kakashi (a obra trata a reserva dele como modesta PARA A
      técnica que ele tem — é o perfil, não um rebaixamento) ·
    ⬜ Minato · ⬜ Sasuke em Shippuden · ⬜ Yamato · ⬜ Asuma ·
    ⬜ ANBU e jonin de elite em geral
    ⬜ ITACHI · ⬜ KABUTO · ⬜ TSUNADE
      ⬅ RULING DO JOGADOR, 09/09/2026, opção (a). Estavam em
      Média pela linha ilustrativa da 6, e a âncora retida do
      benchmark reprovava: em Média, o Itachi não pagava UM
      jutsu S, e a obra o mostra usando Amaterasu, Tsukuyomi e
      Susanoo. ⚠️ E A TSUNADE tem uma segunda fonte que agora
      TEM REGRA: o Byakugō é ESTOQUE (8-3), não reserva — anos
      de depósito num selo. Ela é Alta + um estoque grande, e
      é assim que a conta dela fecha sem inflar a reserva.
  MÉDIA — 120 pontos
    ⬜ jonin comum · ⬜ chunin · ⬜ Sakura em Shippuden (Média +
      Controle Perfeito, e mais tarde o próprio estoque) ·
    ⬜ Guy e ⬜ Lee (o corpo deles é a arma; o chakra não é)
  BAIXA — 60 pontos
    ⬜ genin recém-formado · ⬜ iryō-nin puro em formação
  CIVIL — 10 pontos
    ⬛ não-shinobi (6)

⚠️ NENHUMA DESTAS É INVENÇÃO DE PODER. É classificação de
RESERVA, um dos dois eixos. Nada aqui diz quem vence quem: isso
é a 33, o dado, e a cena.
```

## 7. Selos de Mão, Nome do Jutsu e a Velocidade de Conjuração

```
OS DOZE SELOS (zodíaco): Rato, Boi, Tigre, Lebre, Dragão,
Serpente, Cavalo, Carneiro, Macaco, Galo, Cão, Javali.

Os selos são o "canto" deste sistema — ELES SÃO CENA. Um jutsu
A-rank tem sequência longa, e a sequência é NARRADA: as mãos,
o som, o ar mudando antes do efeito. Nunca "ele conjura".

ESCADA DE VELOCIDADE (é assim que maestria aparece sem ficha):
  SEQUÊNCIA COMPLETA — o normal. Interrompível: acertar o
    conjurador durante os selos CANCELA o jutsu e queima o
    chakra investido. É por isso que shinobi luta em silêncio
    e pelas costas.
  SEQUÊNCIA REDUZIDA — maestria real (Kakashi fazendo em 4
    selos o que o manual pede em 12). Destrave: marco MÉDIO.
  UMA MÃO SÓ — elite absoluta (Itachi, Minato, Haku com
    espelhos). Permite jutsu enquanto segura arma/pessoa.
    Destrave: marco MAIOR.
  SEM SELO — reservado a: jutsu treinado à exaustão até virar
    reflexo (Rasengan do Naruto), dōjutsu, e Kage-tier em
    técnica pessoal. Destrave: marco MAIOR + treino declarado.

DECLARAR O NOME DO JUTSU: canônico e opcional. Custo: anuncia
  a técnica (inimigo que reconhece ganha reação). Ganho: +10%
  de efeito por foco, E a cena ganha o corte épico. Shinobi
  veterano em missão de infiltração NÃO declara. Shinobi em
  duelo de orgulho declara sempre.

[REGRA DE MESA] SELO INVERSO / SELO FALSO: começar uma
sequência conhecida e trocar no último selo. Teste de
Inteligência vs Percepção do alvo — sucesso engana a reação
dele. Escopo: mundo.
```

**7-4. A TÉCNICA SE ANUNCIA EM VOZ ALTA**

```
Técnica nomeada é GRITADA na execução, no nome original. Vale
para técnica canônica e para técnica criada em mesa (16).

  → ⚠️ Técnica executada sem o nome dito é VIOLAÇÃO DO DM, não
    escolha de estilo do personagem.
  → A tradução é o que a coisa SIGNIFICA e serve ao leitor. O
    que o personagem GRITA é o nome original.
  → Prefixo empilhado é TEATRO: não altera efeito, custo nem
    CD. É justamente por não mudar nada que se grita.

  ⚠️ EXCEÇÃO ÚNICA — FURTIVIDADE DECLARADA (45-B): sob
  furtividade declarada, o anúncio é DISPENSADO. O silêncio não
  custa nada e não penaliza — quem escolheu a camada oculta já
  está pagando o preço dela.
    → A dispensa APARECE NO MENU quando a condição está
      satisfeita (44-2). O jogador não tem que adivinhar que a
      exceção existe.
  Escopo: mundo.
```

**7-4-B. O NOME SE GRITA COMO SE FALA — ROMAJI, NUNCA KANJI**
`[v2.8 — do save da gojo, RM-03]`

```
Correção do JOGADOR em 09/09/2026. A 7-4 manda gritar "o nome
original" e NUNCA disse em que ESCRITA. O DM escreveu 光遁「蒼」
dentro da fala de uma cena.

⚠️ NOME GRITADO EM KANJI NÃO É NOME GRITADO: É LEGENDA. O
personagem não emite glifos, emite som. E um jogador que não lê
japonês recebe um retângulo onde devia estar o grito — a 7-4
existe para dar CORTE ÉPICO à cena, e ela entrega o oposto.

  → O QUE VAI NA CENA É A TRANSLITERAÇÃO FALADA, em romaji, com
    a ênfase e o alongamento do anime:
        "Hachimon Tonkō: Dai-San: Seimon — KAAAI!"
        "Kōton: Aoi"
        "Katon: Gōkakyū no Jutsu!"
    O alongamento (KAAAI) e a caixa alta são PARTE DO NOME
    falado, não decoração: é onde a 7-4 põe o corte épico.
  → O KANJI PODE VIVER NA FICHA do save e nas DATABASES (15, 19,
    22), que são arquivo de consulta e ninguém grita. NUNCA na
    fala de uma cena.
  → A TRADUÇÃO ("Azul", "Portão da Vida — ABRIR") segue servindo
    ao leitor, entre travessões ou parênteses, e segue NÃO sendo
    o que o personagem grita — a 7-4 já dizia isso e continua
    valendo sem uma vírgula de mudança.
  → A EXCEÇÃO DA 7-4 CONTINUA INTEIRA: sob FURTIVIDADE
    DECLARADA o anúncio é dispensado, e aí não se grita nada,
    em escrita nenhuma.

  ⚠️ **O GRITO É PROPORCIONAL AO ESFORÇO** `[JOGADOR, 19/09/2026]`
    Pedido dele, e vale para TODA cena, não só para jutsu: quando
    o DM SABE que o personagem está se esforçando — portão
    aberto, jutsu no teto do domínio, sobrecarga, corpo já ferido,
    o golpe que decide — o esforço aparece no som e na prosa.
      → o grito ALONGA e sobe de caixa: `Kai!` · `KAAAI!`
      → o corpo aparece na mesma frase: o que travou, o que
        rasgou, o ar que não entrou. É a 8 e a 32 já escritas —
        aqui elas viram NARRAÇÃO, não relatório.
      → e a cena continua VÍVIDA: gente falando, em primeira
        pessoa, nunca um bloco de mecânica aplicada.
    ⚠️ O CONTRÁRIO TAMBÉM É REGRA: esforço que não custa nada não
    ganha grito. Alongar tudo é o mesmo que não alongar nada — o
    corte épico da 7-4 vale porque é RARO.
  Escopo: mundo.
```

## 8. Custo, Exaustão e Sobrecarga de Chakra

```
ESTADOS DE EXAUSTÃO (o "medidor" real — nunca mostrado como
barra, sempre narrado no corpo):
  ACIMA DE 50% — nada aparece
  50–25% — respiração pesada, selos mais lentos (−1 em testes
    de conjuração)
  25–10% — visão embaça, mãos tremem (−3, jutsu A-rank exige
    teste de Vontade CD 13 pra não falhar)
  10–1% — de joelhos, chakra visível se esgarçando (−6, só
    jutsu D ou inferior)
  ZERO — INCONSCIÊNCIA. Chakra abaixo de zero = MORTE, porque
    chakra é energia vital. É assim que shinobi morre sem
    levar um golpe.

RECUPERAÇÃO: ver 8-2 abaixo `[v2.7]`. Pílula de Soldado
  (hyōrōgan) restaura ~50% na hora e cobra 3 dias de colapso
  depois — é droga militar, vicia, e Chōji quase morreu
  usando três.
  ⚠️ O texto anterior era UMA LINHA — "descanso completo
  restaura ~25%/dia" — e ela não existia dentro da cena, não
  escalava com nada, e não tinha caminho ativo. A 8-2 a
  substitui inteira.

SOBRECARGA (empurrar chakra além do custo):
  ×2 chakra = +75% de efeito
  ×3 chakra = +150% de efeito
  ×5 chakra = efeito de um rank acima
  ×10 chakra = feito lendário — vira entrada no Livro Bingo
  Empilha com os Oito Portões e com Modo Sábio.

  PREÇO: sobrecarga acima de ×3 causa dano ao próprio sistema
  de circulação (tenketsu queimados: −2 em Controle até
  tratamento médico). Sobrecarga ×10 pode ser fatal por si só.
```

---

**8-2. RECUPERAÇÃO DE CHAKRA — duas operações declaradas** `[v2.7]`

```
⚠️ ESTA SEÇÃO FOI REESCRITA NO MESMO DIA EM QUE NASCEU, e o
motivo fica escrito: a primeira versão era um GOTEJAMENTO por
hora (3%/h · 6%/h · 10%/h, com teto de 30%/h) que eu escrevi à
MÃO e não medi. O jogador pegou — "era para você saber a
aritmética final entre chakra, reserva, controle E regeneração".
Posta na régua depois (BENCH-R, `engine/bench_chakra.py`), ela
tirou ZERO no critério estrutural e foi DESQUALIFICADA.
O mecanismo que a substitui veio do `REFERENCIAS.md` §1.2 — o
Vellum trata `short-rest` e `long-rest` como OPERAÇÕES, e a lição
metodológica do arquivo é "não peça disciplina, mude a estrutura".
Gotejamento por hora pede que o DM calcule no meio da cena.
Descanso declarado é uma operação com nome, que o JOGADOR invoca.

═══ AS DUAS OPERAÇÕES, E SÃO SÓ DUAS ═══
  DESCANSO CURTO — cerca de uma hora fora de combate, DECLARADA
    pelo jogador. Devolve 15% da RESERVA MÁXIMA.
  DESCANSO LONGO — uma noite: 8h de sono ou repouso pleno,
    DECLARADA. Devolve 90% da RESERVA MÁXIMA.
  → EM COMBATE: 0. Chakra só desce enquanto a luta corre.
  → O DM NÃO CALCULA NADA por conta própria. Sem descanso
    declarado, não há recuperação.

MODIFICADORES (multiplicam a QUANTIA devolvida):
  Controle Perfeito ......... ×1,25   Uzumaki / linhagem de
  Reserva Descomunal+ ....... ×1,25     vida ............ ×1,5
  ferido grave ou com sequela ×0,5    fome, frio, sem
                                        dormir .......... ×0,5
  ⚠️ TETO ×1,75. E a trava que fecha o buraco: NENHUM DESCANSO
  CURTO VALE MAIS QUE UM DESCANSO LONGO. O curto é a operação
  pequena por definição, e nenhuma pilha de bênção o transforma
  na grande.
  ⚠️ A metade que falta quando se está ferido ou faminto é a
  FÍSICA, e sem ela não há chakra (CAN-01).

ESCOLHIDO POR BENCHMARK, não por gosto — sete critérios, meta
7,5 (`python engine/bench_chakra.py --busca`):
  · o gotejamento que eu escrevi ...... DESQUALIFICADO (zero
    no critério estrutural; a média de 8,29 escondia)
  · quatro candidatas empataram em 10,00, e o desempate foi
    ÂNCORA RETIDA: "Kakashi depois do Kamui fica DIAS de cama,
    não uma noite" — logo UMA NOITE NÃO PODE ENCHER O TANQUE.
    Isso eliminou os desenhos de longo=100%.
  · entre os dois sobreviventes decidiu a seção 40: "dúvida
    sobre poder do PC resolve para GENEROSIDADE".

RECUPERAÇÃO ATIVA — o que se FAZ em vez de esperar:
  → PÍLULA DE SOLDADO (8): +50% na hora, 3 dias de colapso.
    Vale mais que um curto e menos que um longo, de propósito:
    é lifeline, não substituto de dormir.
  → ESTOQUE selado (8-3) · TRANSFERÊNCIA (8-4)
  → SENJUTSU (25), com a imobilidade (CAN-20) e a petrificação
    (CAN-19).

⚠️ O ZERO NÃO MUDA. Zero é INCONSCIÊNCIA e o déficit continua
matando (8 e CAN-02). Do 1% ao cheio são DOIS descansos longos
para quem não é abençoado — uma noite não conserta o que
esvaziou o tanque.
```

**8-2-B. A FONTE EMPRESTADA — reencarnado e abençoado** `[v2.7]`

```
Quem carrega uma alma mais velha que o corpo, ou vínculo com uma
entidade de fora, recupera mais — e recupera ACORDADO, que é o
caso que importa: personagem em modo de força quase nunca é
posto para dormir, e regra que só premia sono nunca é usada.

  REENCARNADO / PERSONAGEM ADAPTADO (42) ..... ×1,25
    A metade ESPIRITUAL do CAN-01 já veio pronta: a alma não
    aprende a se recompor, ela lembra como.
  PATRONO dial ATIVO ......................... ×1,25
  PATRONO dial PRESENTE (43) ................. ×1,5
  Empilham com os da 8-2, e o TETO ×1,75 vale sobre tudo.

  ⚠️ E ISSO É CENA, NÃO PLANILHA: a recuperação do abençoado
  APARECE — calor, luz, o cansaço saindo do corpo como quem
  tira um casaco. Recuperar depressa em silêncio é bênção de
  papel, e a 43-2 proíbe.

BÊNÇÃO QUE MUDA A OPERAÇÃO, não só a quantia:
  → CORPO QUE NÃO CEDE AO CANSAÇO (43-2) — "qualquer descanso
    conta como pleno": um DESCANSO CURTO passa a render o valor
    de um DESCANSO LONGO. E "recupera em metade do tempo": as
    duas operações levam metade da duração (curto ~30 min,
    longo 4h).
    ⚠️ Continua valendo a trava da 8-2: o curto rende o VALOR
    do longo e nunca mais que ele. Do 1% ao cheio continuam
    sendo DOIS descansos, mesmo para o abençoado. É o que
    impede a CAN-02 de morrer para quem tem patrono.
```

**8-3. ESTOQUE — chakra guardado fora da reserva** `[v2.7]`

```
Canônico e sem regra até a v2.7: o Byakugō da Tsunade é chakra
acumulado durante ANOS num selo, e a seção 6 só o citava como
EXERCÍCIO DE CONTROLE. O reservatório não existia em lugar
nenhum do sistema.

SELO DE ACÚMULO — é fūinjutsu, disciplina própria (CAN-34):
  → guarda chakra FORA da reserva: não se gasta sozinho, não
    conta para os estados de exaustão da 8, e não decai
  → TETO = Reserva máxima × o domínio em Fūinjutsu (9):
      Proficiente ×0,5 · Especialista ×1 · Mestre ×2 ·
      Lendário ×4
  → ENCHER É LENTO E É CENA: no máximo 5% da reserva por DIA
    depositado, e no dia do depósito NÃO se recupera nada pela
    8-2. Encher um selo cheio leva meses. É exatamente por isso
    que o da Tsunade levou anos e é o feito que é.
  → SACAR é instantâneo e não custa nada.
  → O selo é VISÍVEL e QUEBRÁVEL. Quem sabe que ele existe
    ataca ele primeiro, e isso é gancho, não punição.

⚠️ NÃO É ATALHO, É POUPANÇA: você paga adiantado, devagar, e
  recebe de volta exatamente o que pôs. Nenhum ponto nasce aqui.
```

**8-5. FONTE — o refil DURANTE a luta** `[v3.0 — T-21 · 14/09/2026]`

```
⚠️ ESTA SEÇÃO CORRIGE UMA LINHA DA 8 QUE ERA CANONICAMENTE FALSA
NO TOPO DA ESCALA: *"EM COMBATE: 0. Enquanto a luta corre, chakra
só desce."*

O ACHADO É DO JOGADOR, em 14/09/2026: *"Madara usa uma cacetada
de chakra e quando chega na Quarta Guerra a exaustão nunca
chega."* Ele estava certo, e a PESQUISA (não a memória do modelo)
mostrou por quê — e mostrou que a resposta não era tanque maior:

  → MADARA .... células do Hashirama. Elas "aumentam
    exponencialmente a força vital"; ele esteve literalmente em
    suporte de vida por elas. É REFIL, não reserva.
  → OBITO ..... MESMA COISA. Madara mandou o Zetsu Branco pôr DNA
    do Hashirama nele, e depois cultivou um corpo protético
    inteiro de células do Hashirama. Não é contraexemplo.
  → NARUTO .... três fontes, e nenhuma é reserva própria: KURAMA
    (segundo tanque), MODO SÁBIO (energia do AMBIENTE) e o truque
    dele — clones parados no Myōboku juntando energia natural,
    estourados para repor.
  → ITACHI e SASUKE ... NÃO têm fonte, e o cânone mostra isso: os
    dois soltam coisa absurda em rajada curta e PAGAM. A doença do
    Itachi é a personagem inteira. Para eles a regra velha está
    CERTA, e é por isso que FONTE é um campo, não um aumento geral.

═══ A REGRA ═══
  FONTE é quanto da RESERVA MÁXIMA volta POR TROCA, em combate.
  Não é tanque maior: é torneira. Um número na ficha, e só —
  nenhum atributo novo, nenhum domínio novo, nenhuma ação nova.

  FONTE                      refil/troca  QUEM
  ═══════════════════════════╪═══════════╪══════════════════════
  nenhuma                    │   0%      │ quase todo mundo
  regenerativa               │   2%      │ células do Hashirama,
                             │           │ Uzumaki puro
  bijū · senjutsu            │   5%      │ jinchūriki em modo,
                             │           │ Modo Sábio ATIVO (e a
                             │           │ imobilidade da 25 vale)
  seis caminhos              │  10%      │ Hagoromo-tier
  dádiva de patrono          │  15%      │ ⚠️ ESCOPO PERSONAGEM —
                             │           │ ver abaixo

  ⚠️ O TETO É A RESERVA. A fonte repõe até o cheio e para; ela
  NUNCA cria ponto acima do máximo. "Nenhum ponto nasce aqui" é a
  mesma trava que a 8-3 já usa.
  ⚠️ FORA DE COMBATE NÃO MUDA NADA: a 8-2 continua inteira, com as
  duas operações e a trava de que nenhum curto vale mais que um
  longo.

  MEDIDO ANTES DE ESCREVER — ritmo de guerra (SS e S alternados),
  Controle Perfeito, reserva 7000:
      fonte 0% ... cai na troca 25
      fonte 2% ... cai na troca 49
      fonte 5% ... NÃO CAI em 300 trocas
  E com fonte 5%, SPAM DE SS AINDA DERRUBA: custo 450 contra refil
  350 é saldo −100 por troca, e ele cai na troca 70. A fonte tira
  a parede, não a conta.

⚠️ A LINHA DE ESCOPO PERSONAGEM — `dádiva de patrono`, 15%
  Ela existe porque o JOGADOR a pediu em letra: *"patrono é para
  ser acima de jinchūriki, é uma bênção de um Deus."* A 43 já
  autoriza o patrono a somar ao cosmos sem remover nada (D-01).
  ⚠️ E O QUE ELA CUSTA, DITO EM VOZ ALTA: 15% de 7000 é 1050 por
  troca contra 450 do jutsu mais caro da ficha. Para esse PC,
  CHAKRA DEIXA DE SER RESTRIÇÃO, em qualquer ritmo, para sempre.
  O pilar "chakra que acaba" (33) não vale mais para ele — e a
  própria 33 diz o que sobra: o desafio muda de NATUREZA
  (política, distância, coração, segredo), não de número.
  ⚠️ NÃO É LEI DO MUNDO. Escopo PERSONAGEM, como D-02 e D-03. Não
  passa a ser verdade que patrono dá 15% a quem quer que seja.
```

**8-4. TRANSFERÊNCIA E ABSORÇÃO ENTRE PESSOAS** `[v2.7]`

```
Canônico e ausente até a v2.7: o Chakra Transfer no Jutsu é
técnica NOMEADA da obra · a Karin é mordida e cura por chakra
Uzumaki · o corpo médico da Aliança transfere em massa na
Guerra · a Chiyo devolve uma vida inteira. O corpus só tinha
senjutsu (do ambiente, com imobilidade) e a Preta do Rinnegan.

DOAR — Chakra Transfer no Jutsu, C-rank, exige CONTATO:
  → o doador entrega até 25% da própria reserva por cena
  → o receptor aproveita 100% se as duas energias casarem;
    50% se não casarem, e o excesso QUEIMA tenketsu (−2 em
    Controle até tratamento médico). É o CAN-01 cobrando: são
    duas energias, e as duas têm de encaixar.
  → quem sabe MOLDAR o chakra doado (Minato, Naruto) entrega
    100% sempre, para qualquer um
  → a via UZUMAKI (Karin) dispensa treino e é mordida: não
    exige moldagem, e marca o corpo do doador de verdade

ABSORVER DE UM INIMIGO — NÃO é regra geral, e não vira uma.
  Exige uma via declarada na ficha: Preta do Rinnegan (30) ·
  técnica de absorção própria · artefato · bênção de patrono.
  ⚠️ Se absorver virasse padrão, a economia inteira da 8 morria
  no mesmo dia: bastaria lutar para nunca acabar.

DAR A PRÓPRIA VIDA (Chiyo, Kishō Tensei) — é KINJUTSU e
  obedece à CAN-35: proibido por CUSTO, não por dificuldade.
  Devolve a vida de OUTRO e cobra a sua, inteira. Não é
  recuperação: é o preço máximo que este sistema tem.
```
