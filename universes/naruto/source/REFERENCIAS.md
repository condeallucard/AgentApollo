# REFERENCIAS — a régua do benchmark

> **POR QUE ESTE ARQUIVO EXISTE.** O benchmark de 0 a 10 (meta
> mínima 7) só significa alguma coisa se houver COM O QUE
> COMPARAR. Sem régua externa, a nota vira opinião do agente
> sobre o próprio trabalho — que é a "nota inflada" que o
> `HANDOFF.md` chama de pior falha possível, só que por falta
> de referência em vez de má-fé.
>
> ⚠️ **ESTAS REFERÊNCIAS QUASE SE PERDERAM.** Viveram dois
> chats só na conversa. Quando o contexto virou, sobraram três
> nomes soltos no `SISTEMA.md` §8 — sem URL, sem o que cada um
> faz — e uma quarta entrada sumiu inteira. É a 48-1 de novo:
> **a conversa é volátil, os arquivos são autoritativos.**
> Este arquivo é permanente. Não é rascunho de migração.
>
> **CARREGAMENTO: SOB DEMANDA.** Não entra na carga automática
> do `AGENTS.md`. Abre quando for medir uma mudança, discutir
> arquitetura, ou decidir o que roubar. Custo de contexto zero
> no resto do tempo.

---

## 0-C · PESQUISA É OBRIGATÓRIA — MEMÓRIA DO MODELO NÃO É REFERÊNCIA `[27/09/2026]`

⚠️ **ORDEM DO JOGADOR, 27/09/2026:** *"coloque nas referências que
é obrigatório pesquisar e ver o diretório, estrutura, e o que for
necessário"*. O motivo é fato, não impressão: as notas da §1.1–1.3
foram escritas em 08/09 lendo SÓ o README ("Não rodei o código de
nenhum deles"). Em 27/09 a primeira abertura real da árvore do
RePoG mostrou `mechanics_state.json` + `resolve_mechanic.py`
(`spend`, `gain`, `advance_clock`) — o mecanismo que resolveria o
buraco de comércio da S05, e que o README não mostrava.

```
TODA VEZ que se falar de referência, arquitetura ou nota da
régua B, ANTES de responder:

  1. BUSCAR. Busca na web por RPG COM IA EM GERAL — Codex,
     Claude, ChatGPT, app por API, produto comercial, artigo.
     ⚠️ NÃO SÓ CLAUDE CODE: a maioria roda no Codex, e olhar só
     um cliente amarra o projeto a ele (por isso o contrato é
     AGENTS.md, e CLAUDE.md só importa).
  2. ABRIR A ÁRVORE. Listar o diretório do repositório
     (api.github.com/repos/<r>/git/trees/<branch>?recursive=1).
  3. LER O CÓDIGO QUE IMPORTA: o arquivo de instrução (e o
     tamanho dele em linhas), o formato do estado, e o script
     que ESCREVE o estado. README não basta.
  4. REGISTRAR aqui: URL · data · o que foi aberto (caminho de
     arquivo) · pushed_at ou commit. Sem caminho aberto, a nota
     leva [INFERÊNCIA] e não entra na régua B.

⚠️ "Eu sei como o projeto X funciona" sem ter aberto o arquivo
nesta sessão é a mesma falha que rolar o dado de cabeça: a
autoridade fica dentro do modelo, onde não se audita.
```

---

## 0. "OPEN TABLETOP GM" É CATEGORIA, NÃO PROJETO

O briefing original listava quatro referências, e eu tratei as
quatro como repositórios. Errado. **`Open Tabletop GM` é a
CLASSE DE SISTEMA** — mesa de RPG conduzida por agente, com
memória em arquivo e o agente no papel de mestre. Não tem um;
tem vários, e os três abaixo são exemplares dela.

**Este projeto é um deles.** A comparação não é com um produto
concorrente: é com irmãos de arquitetura que resolveram os
mesmos problemas de jeitos diferentes.

### 0-B · E DENTRO DA CATEGORIA, O QUE ESTE PROJETO É `[12/09/2026]`

> **Definição do JOGADOR, e ela é mais precisa que "Open Tabletop
> GM":**
>
> *"Somos um tipo de Open Tabletop GM, mais especificamente um
> **Persistent AI RPG** no caso de **Naruto Canon-Driven**."*

```
CANON-DRIVEN PERSISTENT AI RPG — a definição inteira em três
linhas, e cada uma delas cobra uma coisa diferente do sistema:

  PERSISTENT ..... o estado autoritativo vive em ARQUIVO e
                   sobrevive ao /clear. Não é histórico de chat
                   nem memória de modelo.
  AI RPG ......... o mestre é um agente, e por isso tudo que
                   dependeria da disciplina dele tem de virar
                   ESTRUTURA: dado fora do modelo, validador
                   fora do prompt, estado fora da conversa.
  CANON-DRIVEN ... o cânone é BASE FIXA de física e instituições.
                   A campanha diverge nos EVENTOS, e só com a
                   divergência DECLARADA, delimitada e persistida
                   (`world/CANONE.md` + [DIVERGÊNCIA]).

⚠️ O QUE ISSO MUDA NA RÉGUA, e é o motivo de estar escrito aqui:
a categoria diz QUAIS CRITÉRIOS PESAM. Um Open Tabletop GM
genérico pode ser bom sem cânone nenhum — o Vellum é. Um
CANON-DRIVEN não: para ele, "o modelo lembra o cânone" é a mesma
falha que "o modelo rola o dado". As duas põem a autoridade
dentro do modelo, que é o único lugar de onde ela não se audita.
  → é por isso que o `world/CANONE.md` (E-11) não é enfeite: ele
    é a linha da régua que esta categoria cobra e as outras não.
  → e é por isso que a linha `Regra própria e adjudicada` é ✖
    NÃO COMPARÁVEL: os outros três escolheram não ser isto.

⚠️ O QUE A CATEGORIA **NÃO** AUTORIZA: virar enciclopédia de
Naruto. O cânone é FILTRO — diz o que uma regra nova não pode
contradizer. Fonte de cena continua sendo o estado da campanha.
```

---

## 1. AS TRÊS REFERÊNCIAS

⚠️ **PROCEDÊNCIA:** as notas abaixo saem da documentação
pública de cada projeto, lida em 08/09/2026. **Não rodei o
código de nenhum deles.** Onde a nota diz o que o projeto FAZ,
é o que ele DECLARA fazer. Tratar como afirmação de terceiro,
não como fato verificado por nós.

### 1.1 · RePoG — `github.com/tritonsan/RePoG`

Workspace local de mestre de RPG + companion, feito para rodar
dentro de ferramenta agêntica (Claude Code, Codex). Memória de
campanha em Markdown; o agente cuida de continuidade, NPC e
mecânica. Apache-2.0.

**É o parente mais próximo do que fazemos.** Mesma tese, mesma
arquitetura, e está bem à nossa frente em runtime.

MECANISMOS QUE ELE TEM:
```
tools/verify_workspace.py    smoke check sem dependência
tools/check_state.py --scope hot | full      ⬅ VALIDAÇÃO INCREMENTAL
tools/check_companion.py
tools/check_dashboard.py
tools/check_world_voices.py  audita documento in-world
tools/snapshot.py campaign --label before_scene   ⬅ SAVEPOINT ROTULADO
briefs/     lentes componíveis para a sessão zero
workflows/  procedimentos de mestre, destilação, auditorias
play_profile.yaml    ⬅ SAÍDA DA SESSÃO ZERO, LEGÍVEL POR MÁQUINA
```
- **317 testes de desenvolvimento passando.** Nós temos zero.
- Rejeição de escrita obsoleta (é o nosso E-7, já identificado).
- Identidade monotônica de operação com proteção de replay —
  retentativa é idempotente, tempo para trás é rejeitado.
  **Isto não está nem no nosso backlog.**
- Os checks emitem **JSON para o agente ler**. Os nossos só
  imprimem prosa para humano.
- `play_profile.yaml` guarda lentes aceitas, mecânica opcional,
  fronteira de autoria do jogador, e **turn speed**
  (Fast / Balanced / Maximum Continuity) — um DIAL EXPLÍCITO DE
  CUSTO DE CONTINUIDADE, que é exatamente o problema do E-10.
- Enquadramento que vale roubar como frase: os checks são
  *"guardrails, not a second game engine"*.

### 1.2 · Vellum — `github.com/bunkerlab-net/vellum`

RPG de texto em D&D 5e com Claude Code como mestre, CLI +
frontend web opcional. Lema declarado: *"the campaign is
markdown on disk"*.

**Foi daqui que veio `campaigns/<slug>/`** (nosso E-4), e é o
padrão citado no E-10 ③.

MECANISMOS QUE ELE TEM:
```
AGENTS.md            onboarding canônico do mestre
CLAUDE.md            symlink -> AGENTS.md   (nós usamos @import)
scripts/roll.ts      crypto.getRandomValues + rejection sampling
.agents/skills/<op>/SKILL.md     ⬅ OPERAÇÃO COMO PROCEDIMENTO
   campaign-creation · character-creation · session-start ·
   session-end · encounter-build · combat · quest · level-up ·
   long-rest · short-rest · inventory
server/character.ts  parser markdown -> JSON da ficha
campaigns/<slug>/
   campaign.md · state.md · characters/<slug>.md ·
   sessions/NNN.md · encounters/<slug>.md · quests/<slug>.md ·
   world/regions.md · world/factions.md          ⬅ SPLIT POR ARQUIVO
```
- `sessions/NNN.md` é **append-only** e carrega um bloco
  `## Live State` reescrito a cada evento — dá retomada no meio
  do combate. É o E-10 ② com nome e forma.
- `character.ts` **valida a ficha contra o estado reportado**.
  Nós não temos parser de ficha nenhum: o `check_save` só sabe
  contar linhas.
- ⚠️ **O QUE NÃO SE COPIA:** ele depende do modelo "saber 5e".
  A regra mora fora do repositório, na cabeça do modelo. É a
  fraqueza dele e a nossa maior força — ver §3.

### 1.3 · agentic-quest — `github.com/intelc/agentic-quest`

RPG de texto onde *"puzzles are real code"*: cada enigma tem um
validador Python de verdade, e o acerto é determinístico.

MECANISMOS QUE ELE TEM:
```
CLAUDE.md / AGENTS.md
world/<zona>/zone.yaml · narrative.md
world/<zona>/<puzzle>/validate.py · puzzle.yaml · solution_stub.py
player/state.yaml · profile.yaml       ⬅ ESTADO EM YAML
player/companions/   Scout · Scholar · Tinker · Cartographer
engine move <zona> · engine solve <id> --solution <arquivo>
```
- **O PADRÃO VALIDADOR** — foi daqui que veio a ideia central
  do nosso `engine/`. Aqui ele valida puzzle; nós aplicamos a
  REGRA. Essa transposição é nossa e está certa.
- Companions são **subagentes que fazem trabalho real**, não
  enfeite narrativo.
- `engine <comando>` é o nosso E-8 (superfície de operação) já
  implementado lá.
- ⚠️ **O QUE NÃO SE COPIA:** o formato puzzle-validador não
  cabe em RPG livre. Já decidido no §8.

---

### 1.4 · D&D 5E — a referência de MECÂNICA, não de arquitetura
`[ENTROU EM 14/09/2026, A PEDIDO DO JOGADOR]`

> Palavras dele: *"não somos iguais a eles, mas podemos pegar
> essas mecânicas do que já funciona e é legal."*

⚠️ **ELA NÃO É IRMÃ DE ARQUITETURA COMO AS TRÊS ACIMA.** As 1.1–1.3
são Open Tabletop GM — mesa conduzida por agente, estado em
arquivo. O D&D 5E não é agêntico, não tem save em Markdown e não
tem DM de IA. Ele entra por outro motivo, e o motivo é melhor:
**é o sistema de RPG mais jogado do mundo, e as mecânicas dele
foram testadas por milhões de mesas durante uma década.** Onde a
pergunta é "esta mecânica é divertida e legível na mesa?", ele é a
única referência aqui com resposta empírica.

**O QUE JÁ VEIO DELE, sem ninguém ter escrito que veio:**
```
d20 + modificador vs alvo ...... a 32 inteira
alvo = 10 + defesa ............. a 57-3 (é a CA/AC, literal)
crítico e falha no DADO ........ a 32 [v2.5] (20 e 1 naturais)
atributo × perícia ............. ATRIBUTO × DOMÍNIO (9)
finesse (STR ou DEX) ........... `golpe` = MAIOR(FORÇA,VELOCIDADE),
                                 T-19, 14/09/2026
```

**O QUE AINDA HÁ PARA PEGAR — e o que NÃO se pega:**
```
✅ PEGAR
  · vantagem/desvantagem (rolar 2d20) — resolve "terreno,
    surpresa, altura" sem tabela de modificador. Barato e legível.
  · condições NOMEADAS e curtas (agarrado, cego, caído, atordoado)
    — a 32 tem ESTADOS de ferimento e nada mais.
  · Stealth = DEX + perícia vs Percepção passiva — é exatamente o
    buraco de FURTIVIDADE FÍSICA que a 57-2 declara aberto.
  · descanso curto × longo — a 8-2 já faz isso; vale conferir a
    régua contra a deles.

❌ NÃO PEGAR, e o motivo é identidade, não preguiça
  · PONTOS DE VIDA. A 32 diz em letra "não há pontos de vida".
    Esta mesa é sobre corpo que quebra e não volta (2), não sobre
    barra que desce. Trocar estado por HP mataria o pilar.
  · NÍVEL. O eixo nº 1 do SISTEMA §1 é POSTO ≠ NÍVEL (10).
  · classes, magias por slot, d8 de dano, CD por nível de conjurador.
```

⚠️ **O TESTE PARA QUALQUER COISA VINDA DAQUI:** ela cabe no
vocabulário FECHADO (seis atributos, nove domínios) sem criar
palavra nova? Se precisa de palavra nova, não entra — é a regra
que o jogador fixou em 09/09/2026 e ela não abre exceção para
referência boa.

### 1.5 · Narutoversity — A FONTE DE DADO, não de arquitetura
`https://narutoversity.wordpress.com/` · lido em 19/09/2026
`[ACHADO PELO JOGADOR]`

⚠️ **ELA NÃO É "UMA DATABASE GIGANTE". É MELHOR E É PIOR, e a
distinção decide o que se pode usar.** O site é um blog de um fã
(*"Theories and worldbuilding for the Narutoverse"*) e mistura
TRÊS coisas que não têm a mesma autoridade:

```
✅ FONTE — `/databooks-and-fanbooks/`
   Os QUATRO DATABOOKS OFICIAIS traduzidos, página a página.
   O 1º e o 2º estão em TEXTO e trazem, por personagem:
     Village · Rank · Registro · Aniversário e IDADE · altura ·
     peso · tipo sanguíneo · Personality · comida/palavra
     favorita · interesses · academia e promoção · MISSÕES POR
     RANK (D/C/B/A/S) · e a STATISTICS de OITO parâmetros em
     escala 1–5: Ninjutsu, Taijutsu, Genjutsu, Inteligência,
     Força, Velocidade, Stamina, Selos de Mão.
   O 4º traz perfil, NATUREZAS DE CHAKRA e características
   especiais — mas NÃO traz a grade de parâmetros.
   ⚠️ O 3º (era Shippuden, o que esta campanha joga) existe SÓ
   COMO SCAN de imagem, em álbum externo. Não é texto.

⬜ ANÁLISE — `/explaining-chakra-and-jutsu/`
   Leitura do autor, mas com PAINEL DE MANGÁ citado em cada
   afirmação. Vale como PISTA para o `world/CANONE.md`: quem
   for promover um `CAN-NN` a partir daqui cita o painel, nunca
   o blog.

❌ FANFIC — `/rewriting-the-story/`
   "What if Kakashi invented the shadow clone training method
   earlier?" É reescrita declarada da obra. NÃO É CÂNONE e não
   entra em lugar nenhum deste corpus.
```

**A PROVA DE QUE A CONVERSÃO DESTA CASA JÁ ESTAVA CERTA**, e ela
saiu de graça na leitura: a 32 diz *"o databook usa 1–5; converta
dividindo por 4"*. O Neji do 2º databook tem **Speed 4**; a nossa
`npcs/neji.md`, escrita meses antes e sem esta fonte, tem
`velocidade=16`. 4 × 4 = 16. ⚠️ [23/09] A PALAVRA NA 32 ESTAVA ERRADA
— "dividindo" — e a conta certa, ×4, é a que se fez aqui e na ficha.
A 32 foi corrigida. Os outros eixos dele saem ACIMA do
databook, e também está certo: o databook 2 é Parte I com ele aos
14 anos, e esta campanha roda em Shippuden.

**O QUE ISTO PAGA, em ordem de valor:**
```
① FICHA DE NPC CANÔNICO deixa de ser estimativa. Oito eixos por
   pessoa, na escala que a 32 já sabe converter. É o que a 56-1
   pede em letra: número que sai de QUEM A PESSOA É.
② TM-13 (posto de canônico sem arquivo) — o campo `Rank` está
   lá, por personagem, com idade e data de promoção.
③ 45-C-4 para CANÔNICO: `Personality`, comida favorita, palavra
   favorita e interesses são exatamente as PARTICULARIDADES que
   a 45-C-4 ① passou a exigir. Para o elenco do anime elas param
   de ser inventadas.
④ MISSÕES POR RANK por personagem — calibragem direta da 36 e
   da faixa da 56.
```

⚠️ **O QUE NÃO SE FAZ:** copiar o site para dentro do repositório.
É obra de terceiro, e o que este corpus precisa é do NÚMERO por
personagem no formato da CABEÇA (48-12), não de prosa traduzida.
Entra por ficha, uma pessoa de cada vez, com a fonte citada na
linha — `[DB2]`, `[DB4]` — e o que for Shippuden e não estiver em
texto continua sendo decisão de mesa, marcada como tal.
### 1.6 · Pathfinder 2E — A REFERÊNCIA DE CD, e ela é publicada
`2e.aonprd.com` (Archives of Nethys) · lido em 19/09/2026
`[COBRADO PELO JOGADOR: "se não tiver referência está errado"]`

⚠️ **ELE PEDIU UMA TABELA DE CD QUE NÃO INFLE, E COM BENCHMARK.**
O PF2E é a melhor referência que existe para isso: é d20, é
moderno, e ele resolveu EXATAMENTE este problema em regra
publicada. Ele usa **DUAS tabelas**, e diz em letra quando usar
cada uma — que é a parte que faltava aqui.

```
① SIMPLE DCs — GM Core pg. 52. Indexada por PROFICIÊNCIA:
     Untrained 10 · Trained 15 · Expert 20 · Master 30 ·
     Legendary 40
   PARA QUÊ: "quando você precisa de uma DC na hora e NÃO HÁ
   NÍVEL associado à tarefa."
   ⚠️ E O AVISO DELES, que é o nosso problema em uma frase:
   *"como não há muita gradação entre as simple DCs, elas não
   funcionam bem para perigos ou combates onde a vida dos PCs
   está em jogo — para isso, use as level-based."*

② LEVEL-BASED DCs — GM Core pg. 52. Indexada pelo NÍVEL da
   coisa: 0→14 · 5→20 · 10→27 · 15→34 · 20→40 · 25→50.
   A regra por trás: `DC = 14 + nível + ⌊nível/3⌋` até 20, e
   +2 por nível acima disso.
   PARA QUÊ: obstáculo, criatura ou magia que TEM nível.
   ⚠️ E ELES ACEITAM O "PROBLEMA DO GOJO" EM LETRA: *"PCs que
   investem numa perícia ficam mais prováveis de passar numa DC
   do próprio nível conforme sobem, e as DCs listadas acabam
   representando muito pouco desafio para eles."* Não é bug —
   é desenho declarado.

③ DEGREE OF SUCCESS — Player Core pg. 401. Bater a DC por 10
   ou mais é SUCESSO CRÍTICO; falhar por 10 ou mais é FALHA
   CRÍTICA. 20 natural sobe um grau, 1 natural desce um.
   ⚠️ É A NOSSA 32-6, publicada e jogada por anos — e o
   limiar deles é 10, exatamente o degrau "COM SOBRA" que a
   32-6 escolheu antes de eu ter lido isto.
```

**O QUE ISTO DIZ SOBRE A NOSSA 33, e é o diagnóstico que faltava:**
a 33 é uma tabela do TIPO ①, usada para TUDO — inclusive para
coisas que TÊM nível nesta casa (rank de jutsu na 9, rank de
missão na 56, patamar de domínio). O PF2E diz explicitamente que
isso não funciona, e a medição de 19/09 mostrou por quê: os sete
degraus davam 95% para um PC de +34.

⚠️ **E A CALIBRAGEM BATE, o que é o melhor sinal possível:** a
nossa tabela estendida (10·13·16·20·25·30·35·40·45) e as simple
DCs do PF2E (10·15·20·30·40) terminam no mesmo lugar, e o topo
deles (Legendary 40) cai no nosso "Monstruoso 40". Os três
degraus que eu tinha extrapolado de cabeça e que o jogador
derrubou coincidem com uma tabela publicada — o que os
justificou de verdade foi a escala da 32, mas eles não estão
fora do que o mercado usa.

**A PROPOSTA QUE SAI DAQUI — ainda NÃO IMPLEMENTADA, é dele:**
adotar a divisão do PF2E. A 33 continua sendo a tabela ① (tarefa
sem nível). E nasce a ②: quando a coisa TEM rank nesta casa, a CD
DERIVA dele, e o `roll.py` passa a exigir a PROCEDÊNCIA —
`--cd-de jutsu:A`, `--cd-de missao:B` — imprimindo de onde veio,
igual já faz com o eixo do oponente desde a 56. A trava contra
inflar não é teto: **é fonte.** Foi assim que a 56 resolveu o
número do adversário, e é a mesma doença.
---

### 1.7 · Blades in the Dark — A REFERÊNCIA DE REPUTAÇÃO
`bladesinthedark.com/basics` (SRD aberto, Creative Commons) ·
lido em 21/09/2026
`[PROCEDÊNCIA: li o SRD público das regras de crew. NÃO joguei
 e não rodei mesa — leitura de regra, não experiência de jogo.]`
`[ENTROU PELO T-1, com o jogador autorizando em 21/09/2026]`

⚠️ **POR QUE ELA ENTRA:** o TM-29 acusou que a fama desta mesa
só tinha vetor negativo, e o Blades é o sistema publicado que
resolve exatamente isso — é o único das nossas referências em que
reputação é mecânica de primeira classe, e não cor.

```
O MECANISMO DELE, em uma frase: DUAS TRILHAS SEPARADAS.
  REP ..... sobe quando a crew faz um score notável. Destrava
            tier, contatos, trabalho melhor.
  HEAT .... sobe quando a ação chama atenção das autoridades.
            Alto demais vira WANTED, e aí a lei vem atrás.
As duas sobem do MESMO evento e não se cancelam: um golpe
espetacular dá Rep E Heat. É a distinção entre "ser conhecido"
e "ser procurado", e ela é estrutural, não narrativa.

⚠️ O DIAGNÓSTICO QUE ELA DEU A ESTA MESA, e vale mais que o
mecanismo: **nós tínhamos HEAT e não tínhamos REP.** O Livro
Bingo é Heat puro — lista de procurados com recompensa. Não
havia a outra trilha. O TM-29 e o TM-30 eram os dois sintomas
disso, e só dá para ver que são UM defeito com a trilha dupla
do Blades do lado.
```

⚠️ **E O QUE FOI RECUSADO DELE, com o motivo — porque roubar
tudo é tão ruim quanto não ler:** a FORMA de duas trilhas
numéricas NÃO entrou. Duas razões, e nenhuma é de gosto:
  ① **CAN-32 ⬛** diz que reputação aqui é *registro de
    testemunho* — QUALITATIVO. Dois escalares achatariam "parou
    o Akane-ya" e "não deixou sobreviventes" em dois números, e
    perderiam o que distingue os dois atos.
  ② Trilha separada tornaria um PC leal INELEGÍVEL para
    recrutamento de organização — e no cânone a Akatsuki
    recrutou por CAPACIDADE, nunca por alinhamento (Itachi era
    ANBU, Orochimaru era Sannin). O jogador levantou o caso e a
    decisão foi mantê-lo possível: *"pode acontecer, porém isso
    geraria conflitos"*.
O que entrou foi **o SEGUNDO LEITOR**: mesmo registro, critério
diferente de quem lê. Ver a 11-B em `world/ORDEM.md` e a conta
em `dev/DERIVACOES.md`.

⚠️ **NÃO REMEDE A RÉGUA B SOZINHA.** É referência de MECÂNICA
DE MESA, como o 5E e o PF2E — não de arquitetura de agente. A
tabela da §2 compara RePoG, Vellum e agentic-quest e continua
com três colunas. O T-1 diz que a régua se remede quando entrar
referência nova; esta não muda a régua, muda o repertoório.

#### 1.7-B · A PESQUISA DE 01/10/2026 — e por que a recusa de 21/09 caiu em parte
`[jogador, 01/10: "mexo e mexo e nada" — ninguém procura o clã, ninguém pede o produto]`
```
ABERTO NESTA DATA (leitura de regra pública; nada foi jogado):
  roll20.net/compendium/BITD/Rules:Entanglements — depois de CADA
    golpe o mestre ROLA as consequências; elas "se manifestam antes
    de os PCs poderem evitar". ✅ ROUBADO: a PROCURA OBRIGATÓRIA da
    11-C. Era esta a peça que faltava: a 11-B tinha portas e
    dependia de o DM lembrar.
  roll20.net/compendium/BITD/The Faction Game — status −3..+3 por
    facção, mudado pelo golpe. ❌ NÃO: só vetor positivo (36-4 ⑦).
  2e.aonprd.com/Rules.aspx?ID=1234 (PF2E, Reputation) — favor
    menor/moderado/maior = 1/2/5; patamares Ignored → Revered, cada
    um dizendo o que o grupo faz. ✅ ROUBADO: os patamares.
  chaosium.com/blogpendragon-design-journal-5-honor-and-glory —
    glória por feito, escala 10/100/1000. ✅ ROUBADO: o TAMANHO do
    feito (1/3/10/30).
  forums.burningwheel.com (reputação vale cheia no lugar dela e
    menos nas vizinhas) + Ars Magica (reputação com ESCOPO; o PDF da
    Atlas não abriu, nota [INFERÊNCIA]). ✅ ROUBADO: o alcance
    vila · país · continente, metade por degrau.
  github.com/Mnehmos/mnehmos.rpg.mcp (pushed 2026-09-27), aberto
    src/storage/repos/npc-memory.repo.ts: só `disposition` por NPC
    (hostile..helpful). Nenhum mestre de IA aberto tem fama de mundo.

POR QUE A RECUSA DE 21/09 CAIU EM PARTE: ela recusou o PLACAR para
proteger o testemunho (CAN-32). A 11-C guarda o testemunho — cada
feito é uma FRASE — e só DERIVA a conta dele, como a 36-4 deriva o
fechamento. Sem conta, o motor não tinha o que ler, e a 11-B virou
disciplina. A outra razão (PC leal elegível para recrutamento)
continua de pé e fica FORA da tabela: a 11-B ④ diz "raro, nunca
automático", e procura que rola toda semana é automática.
```

### 1.8 · ACKS e Birthright — A REFERÊNCIA DE MERCADO E DOMÍNIO
`[PROCEDÊNCIA: leitura prévia das regras publicadas; NÃO reabertas
 em 25/09/2026 e nunca jogadas. Leitura de regra, não de mesa.]`
`[ENTROU PELA 36-4, com o jogador aprovando em 25/09/2026]`

```
POR QUE ENTRAM: o negócio do PC (S05) não tinha número nenhum, e o
DM chutou teto. Comparados, pelo que resolvem:
  D&D 5E (DMG, "Running a Business") — d100 + dias, lucro FIXO na
    tabela. ❌ É o teto que o jogador recusou: negócio não cresce.
  PF2 ("Earn Income") — renda por nível e proficiência. ❌ É
    salário, não negócio.
  ACKS — a praça tem CLASSE DE MERCADO, que limita quanto se vende;
    luxo vende menos que consumo. ✅ ROUBADO: o PORTE da 36-4 ③.
  BIRTHRIGHT — a guilda cresce província a província, e a REGENCY
    (legitimidade) paga a expansão; há ação de rota comercial.
    ✅ ROUBADO: a fama abre mercado, praça a praça (36-4 ④).
  BLADES (§1.7) — o relógio de progresso. ✅ ROUBADO para a praça.
    ❌ O HEAT NÃO ENTROU: decisão do jogador, só vetor positivo
    (36-4 ⑦) — Heat deixava o DM criar arco sem ligação.
O QUE MUDA POR SER NARUTO: a Regency não vira placar (CAN-32 —
fama é testemunho, qualitativo); vira o relógio que ENCHE com
testemunho viajando, e cheio é ALGUÉM CHEGANDO (11-B).
```

### 1.9 · Mythic GME e Apocalypse World — A REFERÊNCIA DE MUNDO QUE AGE
`[PROCEDÊNCIA: leitura prévia das regras publicadas; NÃO reabertas
 em 25/09/2026 e nunca jogadas. Leitura de regra, não de mesa.]`
`[ENTROU PELA 50-3 e pela 44-C/44-D, com o jogador aprovando em 25/09/2026]`

```
POR QUE ENTRAM: o jogador, S05: "fico cansado de ser reativo ao
mundo; os personagens não falam; parece tudo morto". Contado nos
cinco módulos que carregam em cena: 430 palavras de freio contra
57 de motor. Toda trava nasceu de um excesso do DM; nenhuma
mandava o mundo vir.
  MYTHIC GME — feito para JOGO SOLO, que é o caso desta mesa. Duas
    listas (personagens, fios) e um EVENT FOCUS sorteado: NPC age,
    fio avança, FIO FECHA, algo acontece ao PC. ✅ ROUBADO: a
    tabela de foco e as duas listas, lidas do save (50-3).
    ❌ NÃO ENTROU: os focos negativos (decisão do jogador), o NEW
    NPC (a 45-C-4 governa quem nasce) e o Chaos Factor.
  APOCALYPSE WORLD — "sempre que todos olham para você, faça um
    movimento"; "dê nome a todos, torne todos humanos". O MC é
    proativo por OBRIGAÇÃO. ✅ ROUBADO: o princípio (50-3) e o
    narrador que dá voz pela intenção (44-C).
  O QUE MUDA POR SER NARUTO: a obra é movida por GENTE QUE CHEGA
  (o Jiraiya arrasta, o Kakashi na janela, o mensageiro de Suna) e
  os seus clímax são CONVERSAS (Haku, Gaara, Pain). O oráculo traz
  a gente; a 44-D faz ela falar.
```

### 1.10 · A PESQUISA DE 27/09/2026 — ÁRVORE E CÓDIGO ABERTOS

⚠️ **PROCEDÊNCIA:** diferente da §1.1–1.3, aqui a árvore de cada
repositório foi listada pela API do GitHub e os arquivos citados
foram LIDOS. Onde só li blog ou documentação, está dito.

```
PROJETO (onde roda)                     O QUE FOI ABERTO E O QUE ESTÁ LÁ
──────────────────────────────────────  ─────────────────────────────────
RePoG · github.com/tritonsan/RePoG      AGENTS.md = 196 linhas. Estado que
  (Codex-first; Claude via ponte de     muda em campaign/mechanics_state.json
  8 linhas)                             (actors.resources, clocks,
                                        elapsed_time, operation_registry).
                                        Só tools/resolve_mechanic.py o
                                        escreve (spend · gain · advance_clock
                                        · set_clock), com id de operação.
                                        tools/world_pulse.py: envelope
                                        determinístico (advance · setback ·
                                        opportunity · complication · stasis).
                                        Prosa em campaign/*.md.

Claude-Code-Game-Master (154★)          Estado 100% JSON por campanha:
  github.com/Sstobo/Claude-Code-        character.json · npcs.json ·
  Game-Master (AGENTS.md + Codex skill) locations.json · facts.json ·
                                        plots.json · consequences.json ·
                                        threat-clocks.json · ruleset.json
                                        (o "World Kit": como ESTE mundo joga).
                                        Escrita só por tools/gm-*.sh →
                                        lib/*.py (gm-player.sh gold X +50).
                                        gm-time.sh avança o relógio E roda o
                                        tick de consequências. ~90 testes.
                                        docs/conventions: PERSIST BEFORE
                                        NARRATE e LEAN CORE — o CLAUDE.md
                                        deles tinha 1.227 linhas, caiu para
                                        < 320 e tests/test_lean_core.py
                                        REPROVA se crescer.
                                        Loop: CONTEXT → DECIDE → EXECUTE →
                                        PERSIST → NARRATE.

tabletop-dm · github.com/216software/  Um pacote de skill (SKILL.md 184
  tabletop-dm (Claude, ChatGPT desktop  linhas + reference/*.md sob
  e Codex — plugin para os dois)        demanda + data/*.json) e UM CLI:
                                        scripts/dm.py → dmlib/. Estado em
                                        party.json ("party.json is the
                                        truth", o log é auditoria), escrita
                                        atômica, lock, id de encontro para
                                        retentativa não pagar XP 2×. Toda
                                        saída é JSON (success/error
                                        envelope). Testes com dado roteirizado.

World-Engine-LLM · github.com/hazlema/  Três papéis: Interpreter (entrada →
  World-Engine-LLM (app, qualquer LLM)  ação estruturada) · Narrator (lê o
                                        estado, escreve) · ARCHIVIST (extrai
                                        os fatos NOVOS da narração para
                                        world-stack.json: entries, threads,
                                        objectives, com teto por lista).

agentic-quest · github.com/intelc/      src/agentic_quest/state.py: estado
  agentic-quest                         em player/state.yaml e world/<zona>/
                                        zone.yaml; métodos move_player,
                                        add_to_inventory; validator.py.

Friends & Fables (comercial) — SÓ BLOG  Várias chamadas de LLM por turno:
  fables.gg/blog/how-franz-works        pesquisa → narração → pós-processo
                                        que atualiza o estado. "Working
                                        Context" visível e EDITÁVEL pelo
                                        jogador. Eles admitem que o estado é
                                        probabilístico ("the AI can make
                                        mistakes") — o contraexemplo.

AI Dungeon / SillyTavern — SÓ DOCS      Story Cards / World Info: entrada de
                                        lore que só entra no contexto quando
                                        a palavra-gatilho aparece.

Song, Zhu, Callison-Burch (ACL 2024,    Mestre com FUNÇÕES de jogo em vez de
  Wordplay) arXiv 2409.06949 — resumo   texto livre melhorou "state update
                                        consistency" e qualidade narrativa.
```

⚠️ **O QUE TODOS OS QUE FUNCIONAM TÊM EM COMUM** (e nós não):
```
  1. NÚMERO MORA EM JSON/YAML, PROSA MORA EM MARKDOWN. Nenhum
     deles guarda caixa, relógio ou dia em parágrafo.
  2. UM CLI É O ÚNICO QUE ESCREVE O ESTADO. O agente chama o
     comando; o comando valida, grava e devolve JSON. O agente
     nunca soma nem edita o JSON à mão.
  3. PERSISTE ANTES DE NARRAR.
  4. O TEMPO É UM COMANDO. Avançar o dia roda relógios e
     consequências — o skip não depende de lembrar.
  5. NÚCLEO MAGRO, COM TESTE QUE REPROVA SE ENGORDAR (196 ·
     184 · < 320 linhas). O resto abre sob demanda.
  6. TABELA É DADO (ruleset.json, data/*.json): preço, distância,
     item — o agente consulta, não inventa.
  7. FATO NOVO TEM PROCEDÊNCIA (archivist, facts.json).
```

⚠️ **E A FRASE DA §2 "É O NOSSO FOSSO" ESTAVA ERRADA.** Ela pôs
~4.000 linhas de regra acima de estado legível por máquina e
disse que nenhuma otimização de runtime podia custar essa nota.
As referências mostram o contrário: quem funciona tem regra
magra e estado em arquivo de máquina. Regra que o modelo tem de
lembrar é o que a S05 quebrou, item por item.

---

## 2. A RÉGUA B — O SISTEMA CONTRA AS REFERÊNCIAS

> **ESTA É A RÉGUA B.** Ela mede O PROJETO, não uma mudança.
> A **RÉGUA A** (consistência · modo de falar · história ·
> contexto de mundo · custo de contexto · risco de execução)
> mede UMA MUDANÇA e vive no `HANDOFF.md`. **Não se misturam** —
> foi a confusão J9, achada pelo teste de instância fria.
>
> **A PONTE:** toda mudança medida na régua A declara em uma
> linha qual critério da régua B ela move e quanto. Mudança que
> não move nada na B é melhoria local, e não se anuncia como
> avanço do sistema.

Notas de 0 a 10, meta mínima 7.

⚠️ **PROCEDÊNCIA:** as colunas dos outros saem da documentação
deles, não de código rodado. Servem de ORDEM DE GRANDEZA, não de
medida fina.

⚠️⚠️ **E NEM TUDO SE COMPARA.** A coluna `CMP` diz o que a
comparação significa em cada linha:

```
✅ COMPARÁVEL — os quatro tentam resolver o MESMO problema.
   Ficar atrás aqui é dívida técnica de verdade.
◐  PARCIAL — resolvem problema parecido por caminho diferente.
   A nota orienta, não condena.
✖  NÃO COMPARÁVEL — eles escolheram NÃO fazer isto. Ficar
   "à frente" não é mérito e ficar "atrás" não é dívida:
   é tese diferente. Comparar aqui mede escolha, não qualidade.
```

| Critério | CMP | NÓS | RePoG | Vellum | a-quest |
|---|---|---|---|---|---|
| Dado honesto, fora do modelo | ✅ | **9** | ? | 9 | n/a |
| Estado autoritativo em arquivo | ✅ | **8** | 9 | 9 | 9 |
| Estado legível por MÁQUINA | ✅ | **7** ⬆5 | 8 | 7 | 9 |
| Validadores fora do prompt | ✅ | **8** ⬆7 | 9 | 5 | 8 |
| Regressão semântica de regra | ✅ | **0** | 9 | ? | 8 |
| Custo de escrita por turno | ✅ | **5** ⬆4 | 8 | 8 | 8 |
| Regra própria e adjudicada | ✖ | **10** | 6 | 4 | 5 |
| **média** | | **6,7** ⬆6,3 | — | — | — |

⚠️ **[28/09/2026] REMEDIDAS DE NOVO, com a mudança ao lado:** legível por
máquina 5 → 7 — em campo com escritor/validador: caixa, negócio, tempo,
relógios, agendas, fios, segredo, ficha (números e técnicas), elenco, clã,
cena e menu, config e cota, corpo, bênçãos, ledger da 55, perfil da mesa.
EM PROSA ainda: vozes, listas de mesa, a prosa de cada NPC e a voz da
ficha. Não é 8: o RePoG e o CCGM têm as listas e os NPCs em campo.
Escrita 4 → 5: cena, menu e cota passaram a gravar por comando atômico.

⚠️ **[27/09/2026] REMEDIDAS TRÊS LINHAS — com a mudança no repositório ao lado
de cada uma (§5: nota sem mudança correspondente é fraude).** As outras
quatro NÃO foram tocadas; a de regressão continua com o aviso de baixo.
```
  Estado legível por MÁQUINA  2 → 5. Inventário das ~14 categorias de
      estado que mudam por sessão: 7 em JSON, escritor único, --json na
      saída (caixa · negócio · tempo · relógios · agendas · alcances ·
      fatos com quem-sabe — `save/estado/`, `engine/mesa.py`,
      `engine/mundo.py`). EM PROSA ainda: ficha, vínculos, mapa do
      segredo, fios, listas, corpo, bênçãos. Metade = 5, não 7: o
      RePoG e o Claude-Code-Game-Master têm quase tudo em campo.
  Validadores fora do prompt  7 → 8. Entraram no turno, cada um provado
      nos dois sentidos: ryō movido sem a linha 💰 · skip sem o bloco ⏭️ ·
      cena num DIA à frente do estado · dado como moeda; o roll.py
      recusa atr 0/dom 0 sem ficha; `peso --nucleo` bloqueia núcleo que
      engorda. Não é 9: eles têm centenas de testes, nós dezenas.
  Custo de escrita por turno  3 → 4. Dinheiro, dia, relógio e agenda são
      escrita atômica de UM campo; antes reemitiam bloco de prosa. O
      resto do save ainda reescreve em prosa (48-8).
  E O QUE ESTA TABELA NÃO TEM LINHA PARA, E MEDE O MESMO DEFEITO: o
      núcleo de REGRA que carrega em toda cena caiu de 30.344 para
      16.890 tokens (a cena da gojo, de 39.684 para 26.230). Referência:
      RePoG 196 linhas · Claude-Code-Game-Master < 320 · tabletop-dm 184.
```

⚠️ **[23/09/2026] O "9" DO DADO MEDE HONESTIDADE, NÃO EXPERIÊNCIA.**
Ele diz que o número não é escolhido pelo modelo — e só isso. Foi
lido como "nosso dado é tão bom quanto o deles", e o jogador disse
em mesa que não chega perto: *"os deles têm muita roda para rodar,
os meus mal rodam"*. Ele tem razão, e o número está aqui embaixo, na
§4: em **56%** dos confrontos o dado não decide nada (5E: 11%). Esta
tabela não tem linha para "o dado roda", e se tivesse, nós seríamos
os piores dos quatro. Não se inventa a nota: a linha nova entra pelo
T-1, quando a régua for remedida.

⚠️⚠️ **DUAS CÉLULAS DESTA TABELA ESTÃO SABIDAMENTE VELHAS, e
elas NÃO foram reescritas aqui de propósito** — remedir de
memória, sem abrir os arquivos critério a critério, é exatamente
a "nota inflada" que este arquivo existe para impedir, e a L-06
desta casa é "estimei em vez de medir". O que mudou desde a
medição de 08/09/2026, em fato:
```
  Regressão semântica de regra .. medida 0 · o T-3 entregou o
      `engine/test_regras.py` com 26 casos-âncora sobre 22
      seções, bloqueante no portão, e 8 de 8 mutações pegas.
      A célula NÃO É MAIS ZERO. Quanto ela vale contra os 317
      testes declarados do RePoG é o que o E-12 tem de medir.
  Validadores fora do prompt .... medida 7 · entraram depois
      `check_4b`, `check_canone`, `test_regras`, `check_response`
      (a parte mecanizável da 52) e `fila`.
  Custo de escrita por turno .... medida 3 · a LEITURA caiu
      (T-8, save em dois andares, corte do rules/TESTES). A
      ESCRITA não mudou: a 48-8 ainda reemite o save. É meia
      célula, e meia célula não vira nota nova.
```
⚠️ **O E-12 É A REMEDIÇÃO, e ele agora tem lista.** O jogador
mandou medir DEPOIS de o RPG estar robusto (08/09/2026); esta
caixa existe para que, quando a hora chegar, ninguém tenha de
lembrar o que mudou.

⚠️ **A ÚLTIMA LINHA É ✖ E ISSO MUDA COMO SE LÊ O 10.** O Vellum
não tem regra própria porque **escolheu** depender do modelo
"saber 5e"; o agentic-quest tem puzzle, não sistema adjudicado.
Nosso 10 ali não é vantagem competitiva conquistada — é a TESE
desta mesa, e o preço dela são as ~4.000 linhas que precisam ser
mantidas coerentes. **Não se comemora esse 10, e não se troca
ele por nenhum dos outros seis.**

### O QUE CADA REFERÊNCIA ENSINA — a metodologia, não a nota

```
RePoG ...... QUANTIFICA a própria garantia. "317 testes
             passando" é uma afirmação verificável; "temos
             testes" não é. E ESCOPA a validação em vez de
             limitar tamanho (--scope hot | full).
             ⬅ foi daqui que saiu o teto do CONJUNTO QUENTE
             que aposentou o teto global da 48-3.
Vellum ..... a UNIDADE resolve o problema antes da disciplina.
             O state.md é pequeno por CONSTRUÇÃO (a pasta), não
             porque alguém se esforça para mantê-lo pequeno.
             ⬅ regra: prefira mudar a unidade a criar um teto.
a-quest .... o VALIDADOR decide, não o narrador. Puzzle tem
             validate.py e o acerto é determinístico.
             ⬅ regra: entre um agente que confere e um script
             que prova, o script ganha sempre.
```

⚠️ **A LIÇÃO METODOLÓGICA COMUM AOS TRÊS, e é a mais útil:
nenhum deles resolve um problema de escala com DISCIPLINA.**
Todos mudam a ESTRUTURA — pasta, escopo, validador — e deixam a
escala virar consequência. Onde este projeto estiver pedindo
disciplina ("comprima", "não deixe crescer", "lembre de"), há
provavelmente uma mudança de estrutura não feita.

**5,6. Abaixo da meta de 7, e agora com número que não é
opinião.** As três notas que afundam a média:

- **Regressão semântica: 0.** O RePoG declara 317 testes. Nós
  temos nenhum. Hoje uma edição na 55 pode quebrar a 45-A em
  silêncio — o `SISTEMA.md` §8 já diz isso no E-9, mas sem
  referência a frase parecia zelo. Com o 317 do lado, parece o
  que é: um buraco.
- **Estado legível por máquina: 2.** Os três guardam estado em
  YAML/JSON ou markdown com parser. O nosso é prosa pura, e é
  por isso que o `check_save` só sabe contar LINHAS: ele não
  consegue ler SENTIDO. O `CONFIG` com 398 linhas é opaco para
  o portão — ele acusa o tamanho e não faz ideia do conteúdo.
- **Custo de escrita por turno: 3.** ~47k tokens por gravação
  contra split por arquivo nos outros dois. É o E-10.

**E a nota que a gente ganha, com folga: regra própria e
adjudicada — 10.** Nenhum dos três tem ~4.000 linhas de regra
own e arbitrada. O Vellum terceiriza para o modelo "saber 5e";
o agentic-quest tem puzzle, não sistema. **É o nosso fosso, e
nenhuma otimização de runtime pode custar essa nota.**

---

## 3. O QUE JÁ FOI ROUBADO

A DOUTRINA mora no `SISTEMA.md` §8, no bloco
`O QUE SE ROUBA — E O QUE NÃO`, e **não se duplica aqui** —
duas cópias divergem e uma passa a mentir. Este arquivo guarda
as FONTES e os MECANISMOS; o §8 guarda a decisão.

Resumo do que já entrou: dado criptográfico e
`campaigns/<slug>/` (Vellum) · `verify_*`/`check_*` fora do
prompt, suíte de testes e escrita com revisão (RePoG) · o
padrão VALIDADOR (agentic-quest).

---

## 4. O QUE AINDA ESTÁ NA MESA

Candidatos que passaram por aqui. Nenhum entra sem proposta e sem
benchmark. **ESTADO EM 01/10/2026:** a 4-D e a 4-C ENTRARAM (as
marcas ✅/❌ dentro de cada uma dizem o quê); da 4-B entrou o
caminho barato, e a conversão de escala segue sem decisão.

### 4-D · NARRAÇÃO SEM TRAVA — o que as referências fazem no lugar `[28/09/2026]`

> PROCEDÊNCIA (§0-C): ARQUIVOS ABERTOS — tabletop-dm
> `skills/tabletop-dm/reference/dm-style.md` (70 linhas) · Claude-Code-
> Game-Master `.claude/skills/gm-craft/SKILL.md` (73 linhas) e `.claude/
> workflows/cognitive-rendering.md` (250 linhas) · RePoG `workflows/gm/
> WORKFLOW.md` (299 linhas) e `campaign/storytelling.md` (406 linhas).

```
① O LAÇO É PROCEDIMENTO, não proibição (RePoG, "Causal Turn Spine"):
   intenção do jogador → há resistência de verdade? → a resposta
   lógica do mundo → SÓ REAGE QUEM PERCEBEU → o que mudou → devolve
   o controle no momento concreto. + "Player Authorship Gate", 5
   linhas: não fala pelo PC, não declara o que ele sente/acha/quer,
   não troca o método, não aceita risco que ele não aceitou.
② PREFERÊNCIA É DADO (RePoG `play_profile.yaml.narration`): ponto de
   vista, câmera, interioridade (player_owned | shared_when_invited |
   guided), menu (natural | gentle_choices | tactical_menu), humor,
   distância emocional, tamanho. O validador lê o perfil.
③ OFÍCIO EM ~70 LINHAS, "wisdom, not rules" (gm-craft; dm-style):
   turno curto (~100–150 palavras), UMA batida por vez, termina num
   momento que pede ação · NPC = VOZ + DESEJO + UM DETALHE concreto ·
   plantar e pagar · o mundo não espera · escolha que importa · falhar
   para a frente · "sim, e" · a prosa carrega o PESO, o número vai
   para o estado ("keep tracking out of narration").
④ COGNITIVE RENDERING (CCGM): detalhe do mundo em camadas — a cena
   imediata inteira, o vizinho esboçado, o distante em rumor. Não se
   inventa o que a câmera não alcança.

LEITURA PARA ESTA MESA: 18 REINCIDÊNCIAS (lidas antes de TODA resposta)
+ 35 itens V + 15 RM. Das 18 R: 8 já são script, 4 são o laço ①, 4 são
ofício ③, 2 são limite desta campanha (vão para o perfil ②).
ESTADO: ENTROU (29/09–01/10) — ③ é o `dm/NARRACAO`, ② o
`estado/perfil.json`, ① o menu das fontes do estado (`mesa.py menu`,
TM-06). Falta a mesa confirmar jogando (TM-33).
```

### 4-C · O CLÃ COMO DOMÍNIO — a governança de Naruto `[27/09/2026]`

> **PEDIDO DO JOGADOR:** *"em Naruto é difícil ter um governo, um
> território; meio que o território acaba virando o seu clã. Olhando
> governanças nos RPGs, talvez sua opinião mude."* Mudou. PROCEDÊNCIA:
> busca web (§0-C); regras lidas em resumo publicado, não o livro.

```
REIGN (Greg Stolze) · gregstolze.com/REIGNwiki.html — a "Company" tem
  CINCO QUALIDADES 1–6: MIGHT (gente armada) · TREASURE (dinheiro) ·
  INFLUENCE (informação, rede) · TERRITORY (terras e posses) ·
  SOVEREIGNTY (lealdade dos seus). Ações de companhia rolam pares delas.
  → leitura para Naruto: o CLÃ é a companhia. Might = shinobi do clã ·
    Treasure = o negócio · Influence = corvos, rede, dossiê · Territory =
    casa, 3 ha, oficina, Pub, praças · Sovereignty = a lealdade da FILA.
ACKS · domínio medido em FAMÍLIAS: renda, moral e manutenção por família
  (acksrd / tkurtbond.github.io/ACKS cap. 10). → a FILA DO CLÃ (31) é a
  unidade: família que entra muda renda, mão de obra e moral.
Birthright (Regency) e Blades (tier, hold) — já na §1.7–1.8.

OPINIÃO (do Diretor): a FAMA NÃO MULTIPLICA VENDA (nenhuma referência dá
isso). Ela FAZ O CLÃ CRESCER — família que pede para entrar (a 🎬 FILA DO
CLÃ já existe) — e o clã cresce nas cinco qualidades.
⚠️ CANON: clã em Naruto é SANGUE. Adotar famílias é DIVERGÊNCIA desta
campanha → entra como [REGRA DE MESA], nunca como lei do mundo (CANONE).
ESTADO [28/09]: IMPLEMENTADO, a pedido do jogador, como RÉGUA MEDIDA:
`world/dados/regua-organizacao.json` (pesos e limiares com âncora) +
`engine/organizacao.py` (a nota sai dos INSUMOS; nunca se escreve) +
`world/dados/organizacoes-referencia.json` (Uchiha, Hyūga, Nara, time
genin, vazia — o teste confere a ORDEM do cânone; a contagem é ⬜).
Achado na validação: "fissura" é só INTERNA (o golpe Uchiha é contra a
vila, não contra o clã). A proposta de cabeça errou 3 de 5 notas.
```

```
DELEGAÇÃO [30/09/2026] — achado de mesa: o PC passou a entrevista da fila à
  esposa e o save só tinha um nome solto (`fila.com`), que ainda apontava a
  porta-voz. PROCEDÊNCIA: busca web (§0-C), regras em resumo publicado.
PF2 KINGMAKER · 2e.aonprd.com/Rules.aspx?ID=1774 — o reino tem LEADERSHIP
  ROLES, cada uma com ocupante (PC ou NPC); todo evento nomeia o líder dele.
  ✅ ROUBADO: a agenda aponta o CARGO. ❌ A vacancy penalty NÃO entrou
  (só positivo).
BIRTHRIGHT · birthright.net/wiki/index.php/Lieutenant_domain_action — o
  tenente age pelo regente. ✅ ROUBADO: o titular resolve fora de cena.
ACKS — o tenente é leal ao DOMÍNIO, o cohort à PESSOA. ✅ a ORIGEM DA
  CONFIANÇA que a XIII-2-D já pedia vira campo.
CÂNONE: CAN-42 (o Kage decide ouvindo). Nenhum CAN fixa pasta de clã, então
  a lista de pastas não é regra — nasce na ficção de cada campanha.
IMPLEMENTADO: XIII-2-D (`world/governanca.md`) · `cargos` em cla.json ·
  `mesa.cargos_orfaos` (o check_save acusa) · `mundo.py` diz quem resolve.
```

```
① ESTADO LEGÍVEL POR MÁQUINA .......... alto impacto
   play_profile.yaml (RePoG) · state.yaml (a-quest) ·
   character.ts (Vellum). Ataca a nota 2 e destrava o
   check_save para ler SENTIDO, não linha.
   ⚠️ ARQUITETURAL. Mexe na 48. Propõe-se.

② VALIDAÇÃO INCREMENTAL ............... alto
   check_state.py --scope hot | full (RePoG).
   Casa com os tiers de vínculo da 48-9 (quente x frio) que
   esta mesa JÁ inventou por conta própria.

③ SAÍDA JSON DOS VALIDADORES .......... médio, barato
   Os checks do RePoG emitem JSON para o agente ler. O nosso
   check_all só fala com humano.

④ SNAPSHOT ROTULADO ................... médio
   tools/snapshot.py --label before_scene (RePoG). Temos git,
   não temos savepoint por cena.

⑤ IDEMPOTÊNCIA E REPLAY PROTECTION .... médio
   Retentativa idempotente, tempo para trás rejeitado (RePoG).
   Não está no backlog §8. Deveria.

⑥ DIAL DE CUSTO DE CONTINUIDADE ....... médio
   "turn speed" Fast/Balanced/Maximum (RePoG). Vira dial do
   jogador em vez de decisão escondida do DM. Toca o E-10.

⑦ OPERAÇÃO COMO PROCEDIMENTO .......... a avaliar
   .agents/skills/<op>/SKILL.md (Vellum) · engine <cmd>
   (a-quest). É o nosso E-8 com duas formas prontas.
   ⚠️ Nossos módulos dm/ já fazem parte disto em prosa. Pode
   ser que a forma deles não valha a troca — MEDIR ANTES.

⑧ BLOCO LIVE STATE APPEND-ONLY ........ a avaliar
   sessions/NNN.md com ## Live State reescrito por evento
   (Vellum). É o E-10 ② com forma testada.
```

### 4-B · BOUNDED ACCURACY — a medição que o jogador pediu `[19/09/2026]`

> Pergunta dele: *"proficiência, para mim já estamos jogando
> assim (...) compare também com D&D, se não acha que está
> parecido, e se tem como a gente usar isso como base. Porque a
> sensação é que estamos dando tiro no escuro e que esse
> desenvolvimento nunca vai acabar."*

**ELE ESTÁ CERTO NA PRIMEIRA METADE, E ISSO JÁ ESTAVA EM ARQUIVO.**
A §1.4 lista `atributo × perícia → ATRIBUTO × DOMÍNIO (9)`. Não é
parecido com proficiência: **É** proficiência. O que a 9 chama de
escada de domínio é a perícia do 5E com sete degraus em vez de
binário, e o `sensoriamento` que ele queria tratar como habilidade
treinável é o Perception do 5E, que lá também é perícia e não
atributo. A 9-4 já o deriva assim (`PERCEPÇÃO = INT + sensoriamento`).

**A DIFERENÇA NÃO É A FORMA, É A ESCALA — e ela tem número.**
O 5E CONVERTE o atributo em modificador (`(score−10)÷2`, teto +5) e
limita a proficiência (+2 a +6). Nós usamos o atributo CRU. Rodando
os mesmos seis patamares da 32 nas duas escalas, pela fórmula da
57-3 (`defesa = 10 + eixo`):

```
                            NOSSA        5E (bounded)
  amplitude do modificador  9 a 36       1 a 11
  (o d20 tem amplitude 19)  MAIOR        MENOR
  confrontos em que o dado
  NÃO decide (5% ou 95%)    20/36 = 56%  4/36 = 11%
```

  REPRODUZ: a grade das duas escalas está no `dev/DERIVACOES.md`.

**É ISSO QUE FAZ O DESENVOLVIMENTO PARECER INFINITO,** e a fila
prova: com o modificador maior que o dado, cada patamar novo
quebra a régua e exige regra nova. Todas estas são a MESMA parede,
batida de ângulos diferentes:
  · a 33 é fechada em 30 e "no topo da escala deixa de ser régua"
    — dito pela própria 57
  · a 56 precisou nascer porque não havia número para o oponente
  · a 57-3 precisou de uma defesa SEM TETO porque a 33 não segura
  · a 32 precisa DISPENSAR o dado a 2+ níveis de diferença
  · o T-19 precisou do FINESSE porque havia atributo que não rolava
  · o T-13 segue aberto porque o custo não cabe na mesma escala
O 5E não tem esses remendos porque tem um CONTRATO DE MATEMÁTICA
escrito: *bounded accuracy* — o modificador nunca cresce mais que o
dado. Contrato é o que dá CONDIÇÃO DE PARADA. Sem ele não existe
teste para "está pronto", e é por isso que a sensação dele é a
sensação certa.

⚠️ **O QUE NÃO SE FAZ COM ISTO.** Converter a escala agora é
MUDANÇA ARQUITETURAL (SISTEMA §3) e é decisão DE MESA, não de
engenharia — muda o que a ficção sente. O custo medido em
19/09/2026: os DADOS são baratos (38 linhas `ATR`/`DOM` em 15
fichas, e a cabeça legível por máquina da 48-12 torna isso
SCRIPT, com sha dos dois lados). O caro são as tabelas calibradas
contra a escala crua — 18 (portões, +2 a +16), 21 (+2 a +4), 33,
56, 9-3 — e cada uma tem de ser REDERIVADA pelo método do T-9
(banco com âncoras no cânone), nunca convertida no olho.

⚠️ **O CAMINHO BARATO, E ELE VEM ANTES.** Dos 20 confrontos mortos,
a maioria é exatamente onde a **32 JÁ MANDA NÃO ROLAR** (2+ níveis
de domínio = narrativo). O `roll.py` já DETECTA a zona morta —
imprime "só o 1 natural falha" e "só o 20 natural salva" — e não
liga uma coisa na outra. Ligar é mudança de script, não de regra:
o sistema pode estar certo e só não estar executando a própria
regra. MEDIR ISSO PRIMEIRO, jogar uma sessão, e só então decidir
a conversão — com o custo já conhecido.
✅ O CAMINHO BARATO ENTROU: 32 v3.3, a dispensa decide o SE
(`eff366d`), e a percepção na dispensa (TM-40). A conversão não.
---

## 5. COMO MANTER ESTE ARQUIVO

- Referência nova entra com **URL, data de leitura e
  procedência** ("li o README" ≠ "rodei o código"). Sem isso é
  boato. ⚠️ E a §0-C manda ABRIR A ÁRVORE e o código antes —
  README sozinho não é mais procedência aceita.
- Mecanismo roubado sai da §4 e a decisão vai para o
  `SISTEMA.md` §8. **Não se escreve a decisão nos dois.**
- A tabela da §2 se remede quando uma nota mudar de verdade.
  **Subir nota sem mudança correspondente no repositório é
  fraude de benchmark** e é a falha que o `HANDOFF.md` chama de
  pior possível.
- Nota que cai também se registra. Régua que só sobe não é
  régua.
