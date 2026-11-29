# RULES — TESTES
## (seções 9, 32, 33-CD, 56 e 57 — o kernel da rolagem)

> Bloco extraído de `NARUTO_SISTEMA_MESTRE_v2_4.md`. Todo o texto
> herdado é recorte literal — nenhuma linha da v2.4 foi reescrita,
> resumida ou reordenada.
>
> ⚠️ **ESTE MÓDULO TEM EMENDAS `[v2.5]`**, aprovadas pelo jogador
> e marcadas em texto. Elas ACRESCENTAM; não alteram nem removem
> nada da v2.4. São elas:
> **9-2** social entra na escada de domínio · **9-3** a CD de
> tentar um rank acima escala com o rank alvo · **32** definição
> de crítico (20 natural) e falha crítica (1 natural) · **32-2**
> VONTADE como nono atributo · **33** o que a CD social resolve
> e o que não, e rolagem oposta de "elite mortal" para cima.
>
> ⚠️ **OS NÚMEROS DE SEÇÃO NÃO MUDARAM.** Índice em `SISTEMA.md` §5.
>
> **CARREGA QUANDO: ANTES DE ROLAR** `[27/09/2026 — saiu do núcleo quente; o roll.py executa as tabelas e o check_response cobra a forma]`. É o kernel mecânico: a escada de
> rank e domínio, o combate, a CD, o patamar do oponente e a
> FORMA da rolagem. Toda disciplina (NINJUTSU, TAIJUTSU,
> GENJUTSU, DISCIPLINAS, LINHAGEM) resolve os testes dela por
> aqui.
> ⚠️ **A PROGRESSÃO E O CORPO SAÍRAM em 12/09/2026** — 10, 34 e
> 35 moram em `rules/PROGRESSAO.md` e carregam sob demanda. Este
> arquivo é o que resolve o TURNO; aquele é o que muda o PC
> entre os turnos.
>
> **DEPENDE DE:** `core/INVARIANTES` (a Justiça Absoluta governa
> toda CD desta página) e 6 (Controle) para o custo.

---

## O DADO EM DETALHE — o AGENTS §4 inteiro `[28/09/2026]`

> Saiu do `AGENTS.md` por RECORTE LITERAL (sha256 `444f3dddd21a0bb8`) para o núcleo
> quente caber o `dm/NARRACAO` (REFERENCIAS §4-D). O AGENTS §4 guarda o
> resumo; aqui está tudo, e este arquivo abre ANTES DE ROLAR.

### (AGENTS §4) ⚠️ O DADO — VOCÊ NÃO ROLA, VOCÊ INVOCA

**Você não sabe rolar dados.** Se você escrever
`🎲 d20(14)+8+4 = 26` de cabeça, esse 14 não foi sorteado: foi
amostrado por você, **depois** de você já saber que cena queria
escrever. Isso torna a Justiça Absoluta (33) inexequível pela
porta dos fundos — a regra proíbe inflar CD, mas nada impediria
deflacionar o dado, e CD inflada se audita lendo o texto,
número escolhido não.

**PROIBIDO inventar rolagem. Toda rolagem sai de `engine/roll`.**

**A FORMA CERTA — com a ficha, para o número sair de arquivo:**

⚠️ **HAVENDO ALGUÉM DO OUTRO LADO, É `--acao` (57).** A FORMA da
rolagem e os DOIS eixos saem da tabela da 57-2, não da sua
escolha — e a 57-1 diz que, se há alguém resistindo, a tabela de
CD da 33 NÃO se usa. O script RECUSA `--dif` nesse caso:
```bash
python engine/roll.py --acao golpe --pc <slug> --vs-npc <slug>
```
```bash
python engine/roll.py --acao esconder --pc <slug> --vs-npc <slug>
```
`--defendendo` quando é o PC que está sendo atacado — e aí
⚠️ **QUEM ROLA É O NPC** [v3.2 · 19/09/2026]: ele rola o ataque
dele contra a DEFESA DO PC, que é a CD. O 20 natural do oponente
existe. Antes o PC rolava sempre, e emprestava o dado dele para
o golpe do inimigo. As ações
são as da tabela do 57-2, e a lista é FECHADA: `golpe · arma ·
jutsu-alcanca · jutsu-prende · inevitavel · perseguir ·
selo-em-alguem · killing-intent · genjutsu · invadir-mente ·
esconder · procurar · social · intimidar · curar · invocar`.

**CONTRA O MUNDO (ninguém do outro lado), é `--dif`:**
⚠️ **E SE A COISA TEM RANK, É `--cd-de` (33-C)** — a CD sai do
rank e você não escolhe:
```bash
python engine/roll.py Ninjutsu --pc <slug> --cd-de jutsu:A
```
```bash
python engine/roll.py Fuinjutsu --pc <slug> --cd-de missao:B --cd-eixo 15
```
O eixo fora da faixa da 56 REPROVA, com a faixa impressa.
⚠️ [23/09] TÉCNICA CANÔNICA VAI PELO NOME: `--cd-de jutsu:Suijinheki`
acha o rank em `world/JUTSU-DATABOOK.md` (databook, [DBn]). Não chute.
```bash
python engine/roll.py Ninjutsu --pc <slug> --dif muito-dificil
```
```bash
python engine/roll.py Genjutsu --pc <slug> --atr-de vontade --vs 24
```
Sem ficha (NPC, teste), ainda funciona — mas a saída marca que
os números foram digitados:
```bash
python engine/roll.py "Ninjutsu" --atr 8 --dom 4 --cd 20
```

- `--dif` usa a TABELA da 33 (trivial · facil · moderado ·
  dificil · muito-dificil · heroico · lendario). **Prefira-a a
  `--cd`**: CD que não é degrau da tabela sai marcada
  `⚠️ FORA DA TABELA DA 33` na linha que o jogador lê.
- `--pc` lê atributo e domínio da CABEÇA da ficha (48-12). O
  que você digitar à mão continua funcionando e **aparece
  marcado na saída** — porque rolagem digitada que sai idêntica
  a rolagem lida de arquivo é prova falsa.
- `--cd` para CD fixa (33) · `--vs` para teste oposto (genjutsu
  20, social de elite mortal pra cima 33).
- ⚠️ **A SAÍDA TEM TRÊS TIPOS DE LINHA. DUAS VÃO PARA A CENA:**
  → `🎲` a linha do cálculo (32). **Vai, como veio.**
  → `⚙️` a proveniência de cada número. **Vai também** — é ela
    que prova ao jogador que você não escolheu o número.
  → `▸` instrução para VOCÊ (crítico, falha crítica). **NÃO
    vai.** A própria linha diz isso.
  ⚠️ [23/09/2026] A SAÍDA JÁ VEM COMPACTA, de mesa (2-3 linhas);
  `--explicar` mostra o porquê de cada número, para VOCÊ ler.
- O script aplica sozinho o crítico (20 natural), a falha
  crítica (1 natural), o empate a favor do defensor e a escada
  de profundidade da 20.
- ⚠️ **NUNCA use `--seed`** em mesa. Ele existe só para teste e
  torna o resultado previsível.
- ⚠️ **NUNCA ajuste um resultado já impresso.** Nem para salvar
  a cena, nem para poupar o PC, nem para punir. Narre o que o
  número mandou.

Se a ferramenta estiver indisponível, **diga isso ao jogador** e
peça o número a ele. Não preencha o buraco você mesmo.

Um sistema cuja tensão vem de "chakra que acaba e corpo que
quebra" (33) morre no instante em que o DM escolhe os dados.

---

## 9. Ranks de Jutsu (E → SS) e a Escada de Domínio

```
RANK DE JUTSU (classificação canônica, mede DIFICULDADE da
técnica — não o poder de quem usa):
  ⚠️ [23/09 — JOGADOR · CAN-29] O POSTO AO LADO DE CADA RANK é o
  REPERTÓRIO QUE A VILA COSTUMA ESPERAR de quem tem o título — nunca
  o teto de quem o tem. Um genin pode ter S; um jōnin pode parar no B.
  E — Academia. Bunshin, Henge, Kawarimi.
  D — Genin. Utilidade, armadilha, elemental básico.
  C — Chunin. Elemental de combate real, invocação.
  B — Jonin. Técnica de assinatura, dano de esquadrão.
  A — Elite / ANBU. Decide uma batalha. Chidori, Rasengan,
      Palma Mística, Kage Bunshin em massa.
  S — Kage. Redesenha o campo. Susanoo, Mokuton de escala,
      Bijūdama, Edo Tensei.
 [SS] — [REGRA DE MESA — não é classificação canônica oficial]
      Escala mitológica: Ōtsutsuki, Juubi, Tsukuyomi Infinito,
      Rinne Tensei. Reservado ao topo absoluto da campanha.

ESCADA DE DOMÍNIO PESSOAL (por DISCIPLINA, nunca global):
  Aprendiz → Competente → Proficiente → Especialista →
  Mestre → Lendário → Transcendente
  BÔNUS: +0 / +1 / +2 / +4 / +6 / +8 / +10

  Você tem um nível de domínio SEPARADO em Ninjutsu, Genjutsu,
  Taijutsu, Fūinjutsu, Iryō, Kenjutsu etc. Kakashi é Mestre em
  Ninjutsu e Proficiente em Genjutsu. Lee é Mestre em Taijutsu
  e Aprendiz em tudo mais — e é jonin.

  REGRA DE TETO: você só executa com segurança jutsu de rank
  igual ou abaixo do seu domínio na disciplina.
    Aprendiz=E │ Competente=D │ Proficiente=C │
    Especialista=B │ Mestre=A │ Lendário=S │ Transcendente=SS
  Tentar UM rank acima é possível: teste CD 18, falha = jutsu
  aborta e custa o dobro. DOIS ranks acima é kinjutsu de fato
  — pode matar (Rasenshuriken pré-Modo Sábio mutilava o braço
  do próprio Naruto).
```

**9-3. A CD DO ESFORÇO ESCALA COM O RANK TENTADO** `[v2.5]`

```
A CD anda com o RANK ALVO e sai da tabela da 33, sem inventar
número novo. ⚠️ O defeito que ela consertou: `dev/DERIVACOES.md`.

  RANK TENTADO │  CD   │ equivalente na 33
  ═════════════╪═══════╪═══════════════════
  D            │  13   │ Moderado
  C            │  16   │ Difícil
  B            │  20   │ Muito Difícil
  A            │  25   │ Heroico
  S            │  30   │ Lendário
  SS           │  35   │ além da tabela (o degrau seguinte)

  ⚠️ A ESCADA FICA AUTOSSEMELHANTE: quem está no topo do próprio
  degrau acerta o seguinte em ~65%, em qualquer lugar dela. A
  conta dos três casos: `dev/DERIVACOES.md`.

  FALHA: inalterada — o jutsu aborta e custa o DOBRO (9).
  DOIS RANKS ACIMA: inalterado — é kinjutsu de fato e pode
  matar. A CD seria a do rank alvo +5, e o DM avisa ANTES
  (35): isso é escolha de mutilação, não de dado.
```

## 10, 34 e 35 — MUDARAM DE MÓDULO `[v2.9]`

```
⚠️ ESTAS TRÊS MORAM EM `rules/PROGRESSAO.md` DESDE 12/09/2026.

  10  Postos Shinobi — POSTO ≠ NÍVEL      carreira e promoção
  34  Progressão por Treino e Marcos      + 34-2 (o professor)
  35  Ferimento, Cicatriz e Mutilação     o corpo permanente

O NÚMERO NÃO MUDOU: `ver 34` continua válido em qualquer lugar
do corpus, e o índice §5 (`INDICE.md`) aponta para o módulo novo.

  ↳ o porquê saiu do kernel em 23/09/2026: `dev/DERIVACOES.md`, K-1.

⚠️ "POSTO ≠ NÍVEL" NÃO SAIU DO NÚCLEO: ele é eixo do SISTEMA §1,
é invariante do `world/CANONE.md` e é o erro N1 da 46, que roda
como validação sobre toda resposta. Saiu o DETALHE, não a trava.
```

---

## 32. Combate

```
FICHA — OS OITO ATRIBUTOS DO DATABOOK (canônicos, nostálgicos
e suficientes):
  NINJUTSU │ TAIJUTSU │ GENJUTSU │ INTELIGÊNCIA │
  FORÇA │ VELOCIDADE │ RESISTÊNCIA │ SELOS DE MÃO

  [v2.5] E O NONO: VONTADE. Ver 32-2, logo abaixo.

  ⚠️⚠️ [v3.0 — T-19 · 14/09/2026] A LISTA ACIMA É HISTÓRIA. A FICHA
  DESTA MESA TEM SEIS ATRIBUTOS, e são estes:
    CHAKRA │ INTELIGÊNCIA │ FORÇA │ VELOCIDADE │ VONTADE │ CARISMA

  ↳ o porquê saiu do kernel em 23/09/2026: `dev/DERIVACOES.md`, K-2 a K-5.
  ⚠️ SELOS DE MÃO CONTINUAM EXISTINDO: a 7 inteira (selos, nome,
  velocidade) e o domínio fuinjutsu não mudaram. Saiu o ATRIBUTO.


  O QUE ENTROU:
    → CHAKRA. Nenhum dos outros media QUANTO CHAKRA a pessoa
      empurra — era `ninjutsu` como atributo que fazia isso, de
      contrabando. ⚠️ CHAKRA NÃO É RESERVA E NÃO É CONTROLE, e a
      distinção é do jogador: a RESERVA é o tanque (6), o
      CONTROLE é o multiplicador (6), e CHAKRA é a POTÊNCIA que
      sai. É o eixo de `jutsu-alcanca`, `jutsu-prende` e
      `esconder` na 57-2.


  ESCALA 1–20 (o databook usa 1–5; converta MULTIPLICANDO por 4 —
  [23/09] dizia "dividindo", e a conta que o corpus sempre fez é ×4)
  ⚠️ O NÚMERO DO DATABOOK É PISO DE CANÔNICO (`world/PERSONAGENS-DATABOOK.md`):
  a ficha de Shippuden não fica abaixo da fotografia da Parte I.
   1–5   │ civil / estudante de academia
   6–10  │ treinado de campo (onde o genin e o chūnin COMUNS estão)
  11–15  │ veterano de elite (onde o jōnin comum está); 15 é o topo
         │ do treino comum
  16–20  │ elite absoluta; 20 é o TETO HUMANO ("nível Kage" — ver 10)
  ⚠️ O POSTO NÃO PÕE NINGUÉM NUMA FAIXA (CAN-29): ele diz onde o
  COMUM de cada título costuma estar, e a pessoa pode estar muito acima.
  21–25  │ sobre-humano (Hashirama, Madara, Guy 8º Portão)
  26–30  │ monstro vivo (Ōtsutsuki, Bijū)
  31+    │ divindade encarnada
  Cada ponto acima de 20 aparece em FEITO CASUAL, sempre.
  ⚠️ E "SEMPRE" PRECISOU DE ESTRUTURA. `[TM-15]`
    → FEITO CASUAL **NÃO SE ROLA E NÃO TEM CD.** É o que a pessoa
      faz sem esforço, no caminho da cena. Rolar o que o atributo
      já entrega é a dispensa da 32 pelo avesso.
    → AS IMAGENS moram no bloco `FEITO CASUAL POR ATRIBUTO` da
      ficha — 2 a 3 FIXAS por atributo acima de 20. Imagem é da
      pessoa, logo é SAVE; a obrigação de exibir é regra e é esta.
    → O `check_response` acusa cena que ROLA atributo acima de 20
      sem mostrar feito casual nenhum. Atributo que a cena nunca
      mostra é capacidade negada (44-2).
    ⚠️ O diagnóstico dele e a prova em mesa: `dev/DERIVACOES.md`.

  ROLAGEM PADRÃO: d20 + atributo relevante + bônus de domínio
  na disciplina, contra a CD da tabela (33).

  [v2.5] CRÍTICO — o dado, nunca o total:
    20 NATURAL │ CRÍTICO. Sucesso, e sucesso com algo a mais:
      o efeito sai um degrau acima, ou a cena entrega uma
      vantagem que o jogador não pediu. Vale mesmo que o total
      não alcançasse a CD.
    1 NATURAL  │ FALHA CRÍTICA. Falha, e falha que CUSTA:
      posição, tempo, chakra, exposição — nunca mutilação por
      surpresa (35 continua valendo: o DM avisa ANTES).
      Vale mesmo que o total alcançasse a CD.
    ⚠️ É o DADO que decide, não a soma. Um PC de +30 ainda tira
    1 em 20 rolagens — é a única variância que sobrevive no topo
    da escala, e é deliberado que sobreviva.
    ⚠️ Crítico NÃO burla regra dura: não devolve membro nem
    olho (35), não ressuscita (2), não abre portão sem treino
    (18) e não expõe segredo de PC (45-B).

  CÁLCULO SEMPRE VISÍVEL:
  `🎲 Ninjutsu: d20(14)+8+4 = 26 vs CD 20 (Muito Difícil) → Sucesso`
  ⚠️ [v3.0] O ATRIBUTO E O DOMÍNIO NUNCA TÊM O MESMO NOME. O exemplo
  `   ⚙️ atributo chakra 8 e domínio ninjutsu 4 — da ficha de <slug>`

  ⚠️ [v2.6.3] DUAS MUDANÇAS DE FORMATO, e as duas servem à 33.
  ① A CD SAI COM O NOME DO DEGRAU. A tabela da 33 é discreta e
    fechada; sem o nome, "CD 20" é um número solto e o jogador
    não tem como auditar se houve inflação — que é exatamente o
    que a 33 proíbe. CD que não é degrau da tabela sai marcada
    `(⚠️ FORA DA TABELA DA 33)`.
  ② A LINHA ⚙️ DE PROVENIÊNCIA É PARTE DA SAÍDA, sempre — e diz
    se cada número saiu da ficha (48-12) ou foi digitado à mão.
    Uma rolagem digitada saía IDÊNTICA a uma lida de arquivo:
    número inventado com formato de prova é pior que número
    nenhum.
  ⚠️ O DM NÃO DIGITA NADA DISSO: sai de `engine/roll.py`
  (AGENTS §4). Linha começada por `▸` é instrução ao DM e NÃO
  vai para a cena.

ESTRUTURA DE CENA DE COMBATE (nunca troca de golpes cega):
  1. LEITURA — o que o inimigo é, o que ele quer, o terreno.
     Sempre há uma opção de menu para isso.
  2. ABERTURA — armadilha, distração, clone, feint. Combate
     shinobi é ganho ANTES do golpe.
  3. ESCALADA — cada lado revela mais uma camada.
  4. DECISÃO — e a decisão VALE. Ninguém se levanta por
     conveniência dramática.

REGRAS ESTRUTURAIS:
  → EMBOSCADA É A NORMA. Shinobi não duela: shinobi mata pelas
    costas. Um confronto frontal significa que alguém errou ou
    alguém quer platéia.
  → SELOS SÃO JANELA. Interromper conjuração cancela o jutsu e
    queima o chakra. Por isso todo combate é uma disputa por
    tempo e visão.
  → SUPRESSÃO DE PRESENÇA: esconder o próprio chakra é teste
    oposto contra Percepção. Sensores mudam todo o cálculo —
    e é por isso que todo esquadrão de elite carrega um.
  → DIFERENÇA DE 2+ NÍVEIS DE DOMÍNIO = combate narrativo, sem
    dado. O jonin atravessa os bandidos. Não se rola.
    ⚠️ [v3.3 · 23/09/2026 — JOGADOR] O SE NÃO SE ROLA; O QUANTO SIM.
    O dado roda mesmo assim, e o lado com os 2+ níveis NÃO PERDE —
    nem com o 1 natural, que vira o mínimo (RASPANDO). A folga da
    32-6 escolhe a escala. Ninguém passa a falhar por isto; o dado
    volta a rodar onde a escala o calava. O `roll.py` mede os níveis
    pela 9 sozinho e imprime `DISPENSA 32`.
  → PRESSÃO DE INTENÇÃO DE MATAR (Killing Intent): chakra
    hostil concentrado. Alvo de rank muito inferior congela,
    vomita ou desmaia. Zabuza fez isso com o time 7 inteiro.
    Teste de Vontade CD escalonada.

FERIMENTO: não há pontos de vida. Há ESTADOS —
  intacto → machucado (−1) → ferido (−3, sangramento a tratar)
  → grave (−6, morre sem atendimento em minutos) → morto.
  Estado só volta com tratamento e TEMPO. Ninguém sai de
  "grave" no meio da luta.
```

**32-4. QUANDO O ESTADO MUDA — a escada de ferimento**
`[v3.0 — T-13 · 14/09/2026]`

```
  ↳ o porquê saiu do kernel em 23/09/2026: `dev/DERIVACOES.md`, K-8 a K-10.

═══ A ESCADA — o acerto DESCE DEGRAU, não tira pontos ═══
  acerto com margem 0–9 .... desce UM degrau
  acerto com margem 10+ .... desce DOIS
  20 natural ............... desce um degrau A MAIS
  trilha: intacto → machucado −1 → ferido −3 → grave −6 → morto
  A penalidade do estado entra na PRÓXIMA rolagem de quem a levou.

  ⚠️ O PC PODE FAZER MENOS QUE O DADO `[TM-20 · JOGADOR, 02/10/2026]`.
  Depois do resultado e antes da narração, o jogador declara o teto do
  próprio golpe — nocautear, segurar a potência, parar no hematoma — e
  vale o MENOR dos dois (D&D 5e, "Knocking a Creature Out"). O inverso
  não existe: o DM nunca rebaixa o resultado do PC (33).

  ⚠️ NÃO EXISTE ATRIBUTO DE DUREZA, e é de propósito: a resistência
  do alvo já está na DEFESA DERIVADA (`10 + eixo`, 57-3). Quem é
  difícil de acertar é acertado menos. Foi por isso que tirar
  RESISTÊNCIA da ficha em 14/09 não deixou buraco nenhum.


═══ O TETO POR DISTÂNCIA — e sem ele a escada acima é um BUG ═══

  GAP = eixo defensivo de quem apanha − eixo ofensivo de quem bate
    gap ≤ 4 ..... sem teto: todos os degraus, inclusive morte
    gap 5–9 ..... teto FERIDO −3
    gap 10–14 ... teto MACHUCADO −1
    gap 15+ ..... NENHUM estado de ferimento. O acerto custa
                  posição, tempo, chakra ou exposição — as quatro
                  moedas que a 32 [v2.5] já lista para falha
                  crítica, e nunca mutilação por surpresa (35).

  ⚠️ ISTO NÃO É NERF ESCONDIDO, é a mesma lógica que a 32 já usa:
  "diferença de 2+ níveis de domínio = combate narrativo, sem
  dado". O teto aplica ao DANO o que aquela linha aplica ao
  ACERTO — e nas duas direções, porque o gap também deixa de ter
  teto quando o oponente é do tamanho do PC.
  ⚠️ E ELE NÃO ROUBA O MOMENTO DO ADVERSÁRIO: o 1 natural continua
  acontecendo, continua custando, e continua sendo o golpe
  perfeito dele (57-3). O que o teto decide é a MOEDA, não o se.
```

**32-2. VONTADE — o nono atributo** `[v2.5]`

```
[DIVERGÊNCIA DECLARADA — o databook tem oito; esta mesa tem
nove, e a razão está escrita abaixo.]

  ↳ o porquê saiu do kernel em 23/09/2026: `dev/DERIVACOES.md`, K-11.

  ESCALA: 1–20 como todos os outros, mesma tabela da 32
  (20 = teto humano; acima disso, feito casual).

  VONTADE COBRE: resistir a genjutsu (20) · aguentar Killing
    Intent (32) · conjurar sob exaustão (8) · não quebrar sob
    tortura ou interrogatório (37) · segurar a linha quando o
    corpo já disse não (18) · sustentar o próprio propósito
    diante de uma Besta, de um patrono ou de uma ordem.

  INTELIGÊNCIA FICA COM: saber, análise, tática, memória,
    planejamento, leitura de terreno, fūinjutsu (23), anatomia
    médica (24), marionete (27), Kagemane (31).

  ⚠️ A MESA SOCIAL É A DA 57-2 [v3.0]: persuadir e intimidar são
    CARISMA × CARISMA (o domínio social saiu). A linha v2.5 que
    mandava INT/VONTADE + social: `dev/DERIVACOES.md`, K-12.
    invadir a mente (genjutsu, Yamanaka) → resiste com VONTADE
      + domínio em Genjutsu, nunca com social

  ⚠️ VONTADE NÃO É TEIMOSIA NARRADA. É ficha: sobe por marco
  (34), por trauma sobrevivido (5, energia espiritual) e por
  treino declarado — nunca porque a cena ficou emocionante. E o
  DM NUNCA a usa para negar ao jogador uma decisão do PC: ela
  resiste ao que vem de FORA, jamais governa o que o PC quer.
```

**32-3. A SUPRESSÃO GANHA É ESTADO, E SÓ CAI POR ROLAGEM**
`[v2.8 — do save da gojo, RM-04]`

```
  ↳ o porquê saiu do kernel em 23/09/2026: `dev/DERIVACOES.md`, K-13.

═══ A REGRA ═══
  SUPRESSÃO VENCIDA VALE ATÉ SER QUEBRADA. O que quebra é
  ROLADO, ou é EVIDÊNCIA FÍSICA que o jogador escolheu produzir.
  NUNCA é declaração do DM.

  ① USAR JUTSU SOB SUPRESSÃO = NOVO TESTE OPOSTO, mesma régua
     da 32 (Ninjutsu + domínio vs Percepção pela 9-4), com
     PENALIDADE PELO RANK do jutsu:
        E/D −0 · C −2 · B −4 · A −6 · S −8 · SS −10
     A penalidade é a única coisa nova: ela mede que jutsu
     grande mexe mais chakra e é mais difícil de esconder.

  ② A TRAVA DA 32 VALE AQUI INTEIRA. Diferença de 2+ níveis de
     domínio dispensa o dado — e dispensa A FAVOR de quem tem
     os dois níveis (33, 40). ⚠️ O DM NÃO USA A DISPENSA AO
     CONTRÁRIO: ela nunca serve para declarar que o PC foi
     descoberto sem rolar.

  ③ EVIDÊNCIA FÍSICA NÃO É SENSORIAMENTO, e as duas não se
     confundem nunca. Buraco na parede, barulho, porta aberta,
     bolsa que sumiu, testemunha ocular: são consequências do
     que o PC FEZ, existem sempre e não precisam de dado.
     ⚠️ MAS ELAS DIZEM QUE ALGO ACONTECEU. NÃO DIZEM QUEM, e não
     entregam assinatura de chakra nenhuma. Um sensor que perdeu
     a rolagem continua sem saber quem está lá — e para um sensor
     essa é a pior notícia possível, o que é conteúdo melhor que
     a revelação de graça.

  ④ QUEBRA POR EVIDÊNCIA SE REGISTRA como qualquer mudança de
     estado: quem passou a saber, o quê exatamente, e por qual
     evidência (45-B Regra 5). Se não dá para escrever a
     evidência, ela não existe.
```

**32-5. VANTAGEM E DESVANTAGEM** `[v3.2 — JOGADOR, 19/09/2026]`

```
Rola-se DOIS d20 e vale o MAIOR (vantagem) ou o MENOR
(desvantagem). NADA SE SOMA. É o 5E, e resolve terreno, surpresa,
altura, preparo e corpo ferido sem inventar tabela de
modificador. ⚠️ O PORQUÊ e a medição: `dev/DERIVACOES.md`.

  → NÃO ACUMULA. Duas fontes de vantagem continuam sendo UMA
    vantagem. Vantagem e desvantagem juntas se ANULAM e a
    rolagem sai limpa. É a regra do 5E e é a razão de a mecânica
    ser barata: ela não vira contabilidade.
  → O DADO CONTINUA MANDANDO: crítico (20) e falha crítica (1)
    saem da FACE QUE VALEU, nunca da descartada.
  → QUEM CONCEDE É A FICÇÃO, nunca o humor do DM. Posição,
    preparo declarado pelo jogador, ferramenta certa, estado de
    corpo do alvo. E SAI IMPRESSO na linha ⚙️ com o motivo:
    vantagem sem motivo escrito é o dial de 3,2× que a 57
    fechou, voltando por outra porta.
  → ESTILO `[JOGADOR, 02/10/2026]` é a vantagem que o TREINO grava na
    ficha (`mesa.py tecnica-efeito`): numa ação da 57-2, de um lado,
    SE a condição vale — e com o CONTRA-JOGO escrito (o que o inimigo
    faz para negar). Um por ação e lado. Declara-se com `roll.py
    --estilo`; defendendo contra quem rola (57-3), vira DESVANTAGEM
    do atacante. É o Fighting Style do 5E na moeda desta mesa: entre
    iguais vale +25 pontos, e a dispensa da 32 já o anula entre
    desiguais.
```

**32-6. A FOLGA MEDE A ESCALA** `[v3.2 — JOGADOR, 19/09/2026]`

```
*"Quanto mais alto for a folga, maior é o efeito."* Vale para
TUDO — treino, cura, selo, social, rastro, não só combate.
⚠️ O porquê: `dev/DERIVACOES.md`.

  FOLGA (total − alvo)  │ O QUE O SUCESSO ENTREGA
  ══════════════════════╪══════════════════════════════════════
  0 a 4  · RASPANDO     │ o mínimo, e APARECE: custou fôlego,
                        │ posição ou tempo.
  5 a 9  · LIMPO        │ o que foi pedido, inteiro, sem sobra.
  10 a 19 · COM SOBRA   │ UMA coisa a mais, e a ficção escolhe:
                        │ mais rápido · mais alvos · mais barato
                        │ · sem ser visto · mais fundo.
  20 ou mais · ESCALA   │ muda a CATEGORIA: o que era um vira
                        │ vários, o golpe vira o fim da troca,
                        │ a noite de treino vira a semana.

  ⚠️ A FOLGA NÃO INVENTA PODER: entrega mais DO QUE A FICHA JÁ
  FAZ (mais alvos, mais rápido, mais barato), nunca efeito novo.
  ⚠️ NA FALHA VALE IGUAL: faltar 2 e faltar 20 não são a mesma
  cena, e o `roll.py` imprime os dois lados.
  ⚠️ NÃO SE SOMA COM A 32-4: a 32-4 diz QUANTO DOEU, a 32-6 diz
  QUANTO ACONTECEU. Movem juntas, não se multiplicam.
```

## 33. TABELA DE CD

> Primeira metade da seção 33. A segunda — a REGRA DA JUSTIÇA
> ABSOLUTA, que governa como esta tabela pode e não pode ser
> usada — vive em `core/INVARIANTES.md` e carrega sempre.
> ⚠️ Usar esta tabela sem ela é o erro que a 33 existe para
> impedir: CD inflada contra o mérito do jogador.

```
CD POR DIFICULDADE — `CD = 10 + o eixo do que se opõe`
⚠️ [v3.2] O alvo sai do NÚMERO DO QUE SE OPÕE, nunca de tabela
congelada — mesma fórmula do 57-3. Nenhum degrau abaixo mudou.
FONTE E MEDIÇÃO: `dev/DERIVACOES.md`.
  Trivial 5 │ Fácil 10 │ Moderado 13 │ Difícil 16 │
  Muito Difícil 20 │ Heroico 25 │ Lendário 30
  ─── acima do TETO HUMANO da 32 ───
  Sobre-humano 35 │ Monstruoso 40 │ Divino 45

⚠️ AS TRÊS NOVAS saem do topo das faixas que a 32 já publica
(21–25 · 26–30 · 31+): 25→35 · 30→40 · 35→45.
⚠️ O PISO CONTINUA INTEIRO: obstáculo de gente comum NÃO sobe de
degrau porque o PC é forte — o eixo é do OBSTÁCULO, nunca de quem
rola. É a Justiça Absoluta (33), e a fórmula não a toca.

CD SOCIAL (pela NATUREZA do NPC, nunca pela importância da
cena — tabela FIXA):
  Civil comum                                    │ 8–10
  Profissional experiente (mercador, burocrata)  │ 12–14
  Elite mortal (conselheiro, chefe de clã,       │ 14–16 TETO
    mestre de guilda, jonin veterano)            │
  ⚠️ [v3.2] ACABA AQUI: acima de "elite mortal" a 57-2 manda
  DISPUTA (CARISMA × CARISMA), não CD. As linhas inalcançáveis
  foram para `dev/DERIVACOES.md`.

[v2.5] ═══ O QUE A CD SOCIAL RESOLVE — E O QUE ELA NÃO ═══
  Ela resolve um BEAT DE CONVERSA: fazer alguém te ouvir, ler a
  sala, arrancar uma informação, sustentar uma mentira, comprar
  mais barato, não ser expulso da audiência.

  ⚠️ ELA NÃO RESOLVE RESULTADO POLÍTICO. Sucessão, voto de
  conselho, tratado, verba do Daimyo, lealdade de clã e opinião
  pública NÃO são um d20 — correm pela máquina do MÓDULO XIII
  (Aprovação, Devoção, orçamento, conselhos, pastas) e pelos
  fios (45), ao longo de cenas e estações.
  Uma rolagem social ganha a SALA. Nunca ganha o TABULEIRO.
  → É isto que faz a 40 valer: "overpower militar não é
    overpower político" só é verdade se o teste de conversa
    não puder comprar o resultado institucional.

[v2.5] ═══ DE "ELITE MORTAL" PRA CIMA, A ROLAGEM É OPOSTA ═══
  A CD fixa acima descreve o NPC — ela É o atributo dele
  congelado em consulta. Do CIVIL ao PROFISSIONAL ela continua
  fixa e intocável (é a trava anti-inflação da 33, e não se
  mexe nela nunca).

  A partir de ELITE MORTAL, a consulta acaba e vira oposição
  real, no mesmo padrão que a 20 já usa para genjutsu:
      APLICAR:  d20 + CARISMA do PC     [v3.0]
      RESISTIR: d20 + CARISMA do NPC    [v3.0]
      EMPATE FAVORECE O NPC — "interesse de NPC é conquistado".
  ⚠️ E ISTO PAGA A DÍVIDA QUE A 56-1 DECLAROU CONTRA ESTA SEÇÃO. A
  régua abaixo rotula faixas por CARGO ("Kage / lenda viva ~+26"), e
  a 56-1 já dizia em letra que isso "comete este mesmo erro" de pôr
  POSTO no lugar de capacidade. Com CARISMA na ficha do NPC, o
  número sai de QUEM A PESSOA É: Gaara e Tsunade são os dois Kage e
  não têm o mesmo carisma. A régua abaixo vira REFERÊNCIA de ordem
  de grandeza para quem ainda não tem ficha — nunca o número final.

  ⚠️ ISSO NÃO DEVOLVE FUDGE AO DM. O atributo do NPC sai do
  PATAMAR já registrado (arquivo `world/lore-npcs.md`) ou da ficha
  dele no save — nunca da conveniência da cena. Inventar
  número na hora para o PC não passar é a mesma violação da
  CD inflada (33, e o erro N7 da 46).

  RÉGUA DE REFERÊNCIA DO LADO DO NPC (bate com a tabela fixa
  acima, de propósito):
    Elite mortal ....... INT 14 + Proficiente ..... ~+16
    Mente treinada ..... INT 16 + Mestre .......... ~+22
    Lenda viva ......... INT 18 + Lendário ........ ~+26
    Entidade ........... INT 20+ + Lendário+ ...... ~+28 a +30

  ↳ o porquê saiu do kernel em 23/09/2026: `dev/DERIVACOES.md`, K-14 e K-15.
```

---

**33-C. CD POR PATAMAR — quando a coisa TEM rank** `[v3.2 — JOGADOR]`

```
A 33 é para tarefa SEM nível. Quando o que se opõe TEM rank, A CD
SAI DELE — e NÃO há número novo: as duas fontes já existiam.

  · RANK DE JUTSU ..... a tabela da 9-3, fechada e já escrita.
  · OBRA DE ALGUÉM .... `10 + eixo`, com o eixo DENTRO da faixa
    (guarda, armadilha)  do rank D..S da 56. Fora dela, REPROVA.

⚠️ A TRAVA NÃO É TETO, É FONTE: não se proíbe CD alta — obriga-se
a dizer DE ONDE ELA VEIO. Mesma escolha da 56.
    roll.py … --cd-de jutsu:A
    roll.py … --cd-de missao:B --cd-eixo 15
`--cd` à mão continua existindo, e continua saindo MARCADO.
⚠️ BENCHMARK (PF2E) e o porquê: `dev/DERIVACOES.md`.
```

## 56. A ESCADA DE OPONENTE — o quarto número `[v2.7 — T-11]`


```
  ↳ o porquê saiu do kernel em 23/09/2026: `dev/DERIVACOES.md`, K-16 a K-18.

═══ A ESCADA — indexada pelo RANK DA MISSÃO, nunca por posto ═══
O rank de missão da 36 classifica TRABALHO, não gente. Esta
tabela diz o que uma missão daquele rank PODE CONTER.

 RANK │ O QUE A MISSÃO ENFRENTA          │ ATR   │ DOM    │ TOTAL
 ═════╪══════════════════════════════════╪═══════╪════════╪════════
  D   │ sem oposição treinada: civil,    │  3–6  │  +0    │ +3 a +6
      │ animal, clima, trabalho braçal   │       │        │
  C   │ oposição treinada SEM            │ 7–10  │ +0..+2 │ +7 a +12
      │ especialidade: bandido,          │       │        │
      │ mercenário, shinobi genérico     │       │        │
  B   │ shinobi com UMA especialidade    │ 11–14 │ +2..+4 │ +13 a +18
      │ real: sensor, veneno, espião,    │       │        │
      │ rastreador                       │       │        │
  A   │ shinobi COMPLETO, com assinatura │ 15–18 │ +4..+6 │ +19 a +24
      │ própria                          │       │        │
  S   │ oposição que REDESENHA O CAMPO   │ 19–22 │ +6..+8 │ +25 a +30

  MÍTICO — Bijū, Madara, Ōtsutsuki — NÃO ESTÁ NA ESCADA, e é de
  propósito: NÃO EXISTE MISSÃO DE RANK MÍTICO. Fica fora, com a
  redação que `world/lore-npcs.md` já usa — "fora de escala,
  aparição de campanha, nunca de arco". ATR 23+, DOM +8 a +10,
  total +31 e acima.

═══ AS TRÊS TRAVAS — e sem elas a tabela vira o oposto do que é ═══

56-1. POSTO NÃO ENTRA AQUI. NUNCA.
  A coluna do meio descreve FUNÇÃO e AMEAÇA, jamais cargo. Um
  genin veterano de trinta anos pode ser +20; um jonin recém-
  promovido pode ser +12. As duas coisas são canônicas e a 10
  as declara em letra.

56-2. ISTO NÃO É TETO DO PC. É TETO DO DM.
  A escada descreve OPOSIÇÃO e mais nada. A ficha do PC não
  tem teto, e a 33 já diz que capacidade demonstrada é PISO.
  Um PC com +30 não "está no rank S": ele tem +30, e a tabela
  não fala dele.
  ⚠️ A DIREÇÃO DA TRAVA IMPORTA: ela existe para limitar o que
  o DM pode pôr contra o jogador, não para limitar o jogador.
  Lida ao contrário, ela vira exatamente a inflação que veio
  proibir.

56-3. ELA GOVERNA TESTE, NÃO FICÇÃO.
  Negação categórica registrada em ficha — uma bênção que diz
  que algo NÃO CHEGA — não vira teste oposto em patamar nenhum,
  nem em +31. Não se rola contra o que a ficha declara que não
  acontece.
  ⚠️ Sem esta trava, a tabela recria o problema pela porta dos
  fundos: pôr uma entidade em +31 insinuaria a existência de
  uma rolagem em que ela alcança um PC cuja ficha já a nega. A
  40 fecha o resto — dúvida DENTRO do contorno de um poder
  resolve A FAVOR do jogador, e limite novo se negocia FORA da
  cena.

═══ COMO SE USA, NA PRÁTICA ═══
  ① O RANK DA MISSÃO É DECLARADO ANTES. Ele vem do quadro, da
     designação ou da 36 — nunca da cena que o DM quer escrever.
  ② O NÚMERO DO OPONENTE SAI DA FAIXA DAQUELE RANK, e sai de
     ARQUIVO: `world/lore-npcs.md` para os canônicos, a ficha
     dele no save para os originais da campanha (33).
  ③ ESTOURAR A FAIXA É VIOLAÇÃO — do mesmo tipo e da mesma
     gravidade que inflar CD, e cai sob a mesma proibição da 33.
  ④ Um oponente ACIMA da faixa só existe se o DM declarar, em
     texto e antes do dado, que a missão não é do rank que ela
     diz ser. Missão B com adversário de +31 não é missão B: é
     escala MÍTICA num pergaminho de rank B, e ninguém pode
     escrever isso sem ver que escreveu.
  ⑤ O oponente NÃO ganha camada nova porque o PC estava
     vencendo. A 33 já proíbe; esta escada é o que torna a
     proibição verificável, porque agora existe número de onde
     comparar.
```

---

## 57. A TROCA — contra o quê a rolagem entra `[v2.9 — T-12]`

```
57-1. A FORMA NÃO É ESCOLHA. ELA SE DERIVA.

  Existem TRÊS formas de resolver um teste, e o que seleciona é
  a NATUREZA da ação — nunca a cena que o DM quer escrever.

  ① CONTRA O MUNDO ......... CD da tabela da 33
     Não há ninguém do outro lado: escalar, decifrar, aguentar
     o veneno, forjar o selo, atravessar a nevasca, tentar um
     rank acima (9-3), curar, invocar. A tabela da 33 continua
     INTOCADA, e é aqui que ela vive.

  ② CONTRA ALGUÉM .......... DEFESA DERIVADA, uma rolagem
     Há alguém do outro lado e ele não está fazendo a mesma
     coisa que você: golpe, jutsu, arremesso, agarrar, correr
     atrás, aplicar um selo em alguém.
         DEFESA = 10 + (eixo defensivo do alvo)
     e QUEM ROLA É QUEM AGE (57-3 [v3.2]): o PC ataca, ele rola;
     o NPC ataca, ELE rola contra a defesa do PC. A linha antiga
     ("o PC, sempre") contradizia a 57-3: `dev/DERIVACOES.md`, K-19.

  ③ DISPUTA DECLARADA ...... teste oposto, d20 contra d20
     Os dois lados fazem A MESMA COISA, um contra o outro. É
     uma LISTA FECHADA, e ela é fechada porque cada item dela
     JÁ ESTAVA ESCRITO no corpus antes desta seção existir:
       · genjutsu, aplicar e resistir ............. 20 · 32-2
       · social, de "elite mortal" para cima ...... 33 [v2.5]
       · supressão de presença × sensoriamento .... 32 · 32-3
     ⚠️ NÃO SE ACRESCENTA CASO A ESTA LISTA EM CENA. Caso novo
     entra por promoção (`SISTEMA.md` §2), como qualquer regra.

  ═══ A TRAVA, e ela é a seção inteira em uma frase ═══
    SE HÁ ALGUÉM DO OUTRO LADO, A TABELA DE CD DA 33 NÃO SE USA.
    Escolher entre ① e ② deixa de existir como decisão do DM: a
    pergunta "tem alguém resistindo?" tem uma resposta só, e ela
    está na ficção, não na conveniência. Entre ② e ③ também não
    existe escolha: ③ é lista fechada de três.

  ⚠️ ISTO É EXECUTÁVEL, E É ASSIM QUE SE USA:
      python engine/roll.py --acao golpe --pc <slug> --vs-npc <slug>
    O `--acao` deriva a FORMA e OS DOIS EIXOS da tabela do 57-2.
    Pedir `--dif` numa ação de forma ② é ERRO e o script RECUSA,
    com a linha da 57-1 na mensagem. A trava não é de atenção.

57-2. A TABELA DE EIXOS — quem age com quê, quem resiste com quê

  ⚠️ A GRADE SAIU DAQUI EM 19/09/2026 (T-18), e o motivo é o do
  T-8: ela era uma SEGUNDA CÓPIA de `engine/ficha.py:ACOES`, e
  tabela que o código já tem executável é MAPA, não regra.
    · para ROLAR — o único uso que a mesa tem dela:
        python engine/roll.py --acao <ação> --pc <slug> --vs-npc <slug>
      o script deriva a FORMA e OS DOIS EIXOS sozinho, e RECUSA
      ação fora da lista fechada imprimindo a lista inteira.
    · a lista fechada de ações também está no `AGENTS.md` §4.
    · para LER a grade: `dev/DERIVACOES.md`, recorte literal.
  ⚠️ E A CÓPIA CONTINUA PROVADA: o `test_regras` lê a grade de lá
  e a compara com o `ficha.py:ACOES` — âncora classe C. O que
  saiu do kernel foram os bytes, não a trava.

  ⚠️ `social` E `intimidar` TÊM UM DEGRAU, e ele é da 33 [v2.5],
  não desta seção: de "elite mortal" PARA CIMA é ③, teste
  oposto; ABAIXO disso é ① contra a régua social da 33. A 57 não
  mexe no degrau — ela só o põe onde se lê antes de rolar.

  ⚠️ `killing-intent` — A 32 mandava "teste de Vontade CD
  escalonada" e nunca disse escalonada POR QUÊ. A 57 fecha isso
  sem contradizer nada: a CD é `10 + o patamar de quem emite`,
  pela 56. Era o único número desta tabela que não existia.

57-3. A DEFESA DERIVADA — `10 + eixo`, e o teto que ela não tem

  A fórmula é declarada na 57-1 ②. O que a mesa precisa saber
  cabe em três linhas:
    · [v3.2] a 33 e a defesa derivada estão na MESMA fórmula
      (`10 + eixo`). A diferença é de dono: a 33 é do MUNDO e tem
      degrau publicado; a defesa é de uma PESSOA e não tem.
    · nada é automático em lugar nenhum da escala: o 5% que sobra
      no pior caso é o 20 natural, a variância que a 32 manda
      preservar no topo.
    · QUEM ROLA É QUEM AGE `[v3.2]`. O PC ataca → ele rola contra
      `10 + eixo do alvo`. O NPC ataca (`--defendendo`) → ELE rola
      contra `10 + eixo do PC`, e o 20 natural dele passa a
      existir. ⚠️ Esta linha dizia "o PC, SEMPRE"; o porquê da
      troca está em `dev/DERIVACOES.md`.

57-4. O QUE A 57 NÃO GOVERNA — quatro travas

  57-4-A. NÃO TOCA A TABELA DA 33. Ela continua inteira, fechada
    e intocável, e passa a ter endereço claro: ação contra o
    MUNDO. A 57 não muda um único degrau dela.

  57-4-B. NÃO TOCA AS TRÊS DISPUTAS JÁ DECLARADAS. Genjutsu
    (20), social de elite para cima (33 [v2.5]) e supressão
    (32 · 32-3) continuam OPOSTAS, com o texto que têm hoje. A
    57 as reconhece como lista fechada; não as reescreve.

  57-4-C. A DISPENSA DA 32 VEM ANTES DE TUDO. Diferença de 2+
    níveis de domínio = combate narrativo, sem dado, a favor de
    quem tem os dois níveis. A 57 só governa o que sobra depois
    dela — e a 32-3 ② continua proibindo usar a dispensa ao
    contrário.
    [v3.3] Ela decide o SE e deixa o QUANTO para o dado (32).

  57-4-D. A 56-3 VALE IGUAL. Negação categórica registrada em
    ficha não vira rolagem em patamar nenhum. Uma defesa
    derivada de 40 não insinua que exista um ataque que alcance
    quem a ficha declara inalcançável.

```

---
