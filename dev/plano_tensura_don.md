# Plano: o pacote Tensura do Don (don_asura)

> Dev, 2026-11-11. Decisão do autor: o Tensura entra **só pelo Don**. Tudo é poder dele e do Grande Sábio,
> intransferível; o mundo de MT não ganha Sementes, Ovos de Herói nem Dragões Verdadeiros. O mundo muda
> pelo que o Don causa (AGENTS.md §10: divergência causada pelo jogo é legítima). O cânone de MT fica intacto.
> Para cada peça: **onde entra na história**, **onde entra no engine**, **os furos e como fecham**.
> Estado: **§0 no engine feito na leva 138** (`patron.gift.voice`, 🧠 no `turn new`, `SAGE_SILENT`/`sage_quiet`,
> sem `presence_form` e `closing` para a dádiva) e na 139 (`SAGE_META`: palavra de mesa na fala dele; `SAGE_MENU`: opção
> que pede a ele a análise que ele faz sozinho); a ficha do Sábio no T000043. Do §0 falta só o cue «devorável» (com o §4).
> **§1 feito na leva 140**: `learns_resistance` (`RESIST_TYPE`, `RESIST_UNSEEN`, `RESIST_STAGE`), `copies_on_sight`
> (`COPY_UNSEEN`) e o 📖 da dádiva pelo heritage com anchor; as chaves entram no traço do Don pelo `fix`.
> **§2 feito na leva 141**: `engine/genealogy.py` (`names` em `combat.json#outside_powers`, custo 5 × `ranks.json#mana_cost`;
> `NAME_UNWANTED`, `NAME_COST`, `NAME_NO_TRAIT`, `GENEALOGY_FORMAT/ORPHAN/MISMATCH/UNSEEN/BETRAYAL`; 🌳 no `turn new` e no recap);
> o traço `nomear` do Don pelo `fix`. A evolução que desce pela árvore fica com o Festival (§3), e herdar e repassar
> habilidade, com a Gula (§4).
> **§5 estágio 1 feito na leva 142**: `mechanics.form` com a condição `forma` (`FORM_NO_TRAIT`) e o traço que nasce da
> análise (`source analise:<x>`, `FACTOR_UNSEEN`); o Fator do Don entra em jogo, no turno em que o Sábio conclui a análise da
> carcaça (cartão no índice da mesa, `campaigns/don_asura/gm/index.json`). Os estágios 2 e 3 sobem com o Festival e o marco
> supremo. A fazer: §3+§4.

## 0. O Grande Sábio como no anime (o ponto principal)

### O que a mesa mostrou (turnos T000006–T000040, lidos em 11/11)

- **Tem corpo na cena**: «o hexágono azul-pálido perto do ombro esquerdo» que gira, pulsa e solta linhas de luz.
  No cânone o Grande Sábio **não tem corpo**. É uma voz dentro da cabeça, que fala pela Língua do Mundo (wiki
  "Great Sage", trivia). Só a Ciel, já Manas, ganha forma, e com a cara do Rimuru.
- **Quase sempre calado**: ele fala em 14 dos 35 turnos narrados, e em **1 dos 18** do T000023 ao T000040 (o T000029,
  para entregar o Sopro). Na audiência com o rei e na corte inteira ele não leu ninguém sem ser pedido.
- **Espera pedido**: o menu oferece «Pedir ao Sábio que cruze as vozes…» (T000014). No anime ele já cruzou e informa.
- **Fala de regra de mesa**: «Rafael está escrito para o primeiro marco maior… Esta manhã não é esse marco»,
  «não está ancorada», «Sopro do Ancião: na ficha. Recusável, sem pena» (T000017, T000029). O do anime fala do mundo,
  não da ficha.
- **Nunca pergunta, nunca coleciona**: não houve nenhum «Deseja adquirir…? Sim / Não», nenhuma sugestão de integrar ou
  otimizar habilidade, nenhuma simulação de luta.

### A causa (macro, no projeto)

O Sábio é a dádiva viva (`patron.gift`), mas o Mestre o conduz pelas réguas do **Deus Exterior com presença
"presente"** (`origins.json#patron.presence_form` e `#patron.closing`):
- a régua manda ter "corpo e lugar na cena, fazendo uma coisa pequena e muda", e diz "nunca só voz dentro da cabeça".
  **É dali que veio o hexágono**;
- manda falar "por gatilho, não por turno", e "fora disso fica calado". **É dali que veio o silêncio**;
- o `PATRON_CLOSING` ainda corta quando ele fala no fim de 3 dos últimos 5 turnos.

O cartão da dádiva tirou só `intervention`, `knows` e `asked_blessings`. A forma, o silêncio e o fecho ficaram.
Isso vale para qualquer patrono que seja dádiva, não só para o Don.

### Como o do cânone age (wiki "Great Sage", "Ciel", LN vol. 1–5)

- **Voz interna**: o PC fala com ele em pensamento, e ele responde dentro da cabeça. Ninguém mais vê nem ouve.
- **Proativo**, sem esperar pedido:
  - «Informe:» do perigo, da mentira, da intenção hostil;
  - analisa quem aparece ao primeiro olhar;
  - mede o tempo exato e faz o mapa mental do lugar (Auto Mapping);
  - lembra tudo e lê e entende qualquer língua ou escrita.
- **Pergunta Sim/Não** quando há algo a ganhar: «Deseja adquirir a habilidade X? Sim / Não». O PC só aceita.
- **Prevê e simula**: luta e conversa analisadas viram previsão. Ele otimiza o feitiço, o gasto de mana e o uso de
  habilidade, e dá a opção mais eficiente, inclusive a fria.
- **Colecionador de habilidades**: a Ciel "coleciona e altera habilidades sempre que pode, desde quando era Grande
  Sábio". Propõe devorar, analisar, integrar.
- **Cauteloso e preparado até a paranoia**; a segurança do mestre vem antes de tudo.
- **Personalidade no anime**: seco, às vezes **nada impressionado** com o que o Rimuru diz (ep. 9) e **convencido** do
  próprio feito (ep. 23). A Ciel tem ciúme quando o Rimuru se interessa por outras mulheres.

### O conserto

1. **Regra (macro)**: a dádiva viva sai de `presence_form`, `closing` e `visibility`-com-corpo. Ela fala **de
   dentro** do PC, e a cena nunca a mostra com corpo (até o estágio Manas). Fala **por proatividade**, com uma
   lista do que sempre pede fala:
   - **gente nova** na cena, ainda não analisada → «Análise concluída:» com mana, emoção e intenção;
   - **mentira ou intenção hostil** de quem fala com o PC;
   - **técnica ou magia vista** → «Informe: adquirida»;
   - **dano levado** → resistência (§1.1);
   - **algo a devorar, analisar ou integrar** → «Deseja…? Sim / Não»;
   - **luta começando** → previsão e o melhor caminho.

   Na cena íntima, cala (até a Ciel: o ciúme seco).
2. **Voz**: os rótulos ficam, e entram dois: **«Pergunta: … Sim / Não»** e **«Sugestão:»**. Ele nunca diz marco,
   ficha, estágio nem ancorada. Quando nega, diz o motivo no mundo: «Energia insuficiente para a evolução», nunca
   «não é o marco».
3. **Engine, garantia no ponto de uso**:
   - o `turn new` mostra **🧠 o que o Sábio diz agora**, tirado do estado: quem entrou e ele ainda não analisou, o
     📖 de técnica vista, o dano no PC, a intenção hostil gravada de quem está em cena, o devorável;
   - se há linha no 🧠 e a narração não tem a fala dele, o `apply` recusa (`SAGE_SILENT`). A válvula é
     `set sage_quiet "<porquê>"`, como o `blessing_deferred`;
   - o que ele analisou entra no conhecimento dele (a mana, a intenção), para não repetir a mesma análise.
4. **Menu**: sai a opção «Pedir ao Sábio que…» quando é algo que ele já faria sozinho. Entra a **Pergunta Sim/Não**
   dele como opção quando há o que adquirir.
5. **Na campanha (micro, só com a mesa parada)**: decisão do autor (11/11): **majoritariamente só voz**. A forma
   aparece de vez em quando, **como um pop-up do anime** (a janela da análise, o hexágono): na análise grande, na
   evolução, na Pergunta Sim/Não importante. Nunca como um personagem parado na cena, e nunca em todo turno (a
   regra do patrono roubava linha de quase todos). O `profile.appearance` passa a dizer isso. E um OOC ao Mestre
   com o 🧠.
6. **Garantia**: decisão do autor: **recusa com válvula** (`SAGE_SILENT` e `set sage_quiet "<porquê>"`).

## 1. Aprender tudo (o Grande Sábio "como deveria fazer")

**Já está no engine.** O cartão da dádiva (`origins.json#patron.gift.card`) faz o PC aprender na hora o que o Sábio
analisa: o poder entra em `abilities.heritage` com `anchor: grande_sabio`, sem treino. Vale para magia e técnica que
o Don vê (`memorize_on_sight`, `memorize_unseen`) e para o controle que ele já entendeu (`understood_control_immune`).

**Falta: três buracos.**

| Furo | Como fecha |
|---|---|
| O 📖 do `turn new` aponta para o grimório, que manda treinar (`grimoire.learn`); o Mestre do Don pode seguir o treino e negar o "na hora" | Com a dádiva viva no portador, o 📖 mostra o caminho da dádiva (heritage com anchor). O grimório com treino fica para quem não tem dádiva |
| Dano não ensina nada: o Rimuru ganhou as resistências apanhando (o Sábio analisa o dano) | **Resistência aprendida**, ver o §1.1 |
| Arte de outra pessoa (espada, ofício, perícia) não passa; a dádiva só cobre o que é "da obra" | **Lição pelo que vê**: o rank de uma arte de quem o Sábio analisou entra na ficha do Don até o rank do visto, com `reason copia:<id>`. É o `copies_on_touch` de hoje, só que pela análise e não pelo toque (o engine já recusa acima: `COPY_ABOVE`) |

### 1.1 Resistência e Anulação

- **História**: o tipo de dano que fere o Don, o Sábio analisa. «Informe: resistência a fogo adquirida.»
- **Engine**: mesmo modelo do `adapts_to_sources` (a Pernida, já testado). A chave nova é `learns_resistance: true`.
  Na primeira vez que um tipo o fere, grava `traits[grande_sabio].resisted[] = {type, stage: "resistencia", event}`;
  dali em diante esse tipo fere pela **metade** (`reason resistencia:<type>`). No Festival (§3), toda resistência vira
  **Anulação**: o tipo não o fere mais.
- **Furos**:
  - **"Tipo" solto, que vira qualquer coisa** → lista fechada: as disciplinas (fogo, água, vento, terra…),
    corte, impacto, perfuração, veneno, doença, dor, controle. Tipo fora da lista: `RESIST_TYPE`.
  - **Resistência sem ter levado o golpe** → só com um evento em que o Don levou dano daquele tipo (`RESIST_UNSEEN`,
    como o `GRIMOIRE_UNSEEN`).
  - **Anulação antes da hora** → só no turno do Festival.

## 2. Nomear e a Genealogia da Alma

**Cânone** (wiki "Name", LN vol. 2 e 11): o nome **de mestre para subordinado** gasta mana na medida da força de quem
recebe. Nomear alguém forte demais, ou muitos sem descanso, pode tirar mana que **não volta mais**. Em troca:
- o nomeado ganha força e um **laço de alma** com quem nomeou, e pode herdar habilidades dele;
- monstro (e semi-humano regredido) **evolui**;
- o Rimuru também nomeou com a magícula do ambiente: sem risco, mas com laço fraco. O Don tem **Absorção de Magículas**.

**Quem já tem nome** só aceita outro se o primeiro nomeador morreu, se o nome veio da multidão ou se **deseja de
verdade** ser renomeado. Também pode ser "renomeado com o mesmo nome" e ganhar o mesmo poder.

**Também no cânone**:
- **A matilha conta como um indivíduo**: o Rimuru nomeou o Ranga e a matilha inteira virou Lobo Tempestade
  (wiki "Tempest wolf").
- **O Gabiru renomeado virou dragonewt junto com os seguidores** (wiki "Lizardman").
- **Os 150 mil orcs** foram nomeados de uma vez com a magícula que o Starved deixou no ar.
- **Quando o Rimuru evoluiu, a árvore inteira evoluiu**: os Presentes do Festival, e os líderes nomeados depois já
  tinham subido pelo laço.

São duas coisas juntas: **o nome desce pelo líder** e **a evolução desce pela árvore**.

### 2.1 A Genealogia da Alma: uma árvore com grupos, não 300 fichas

O erro da dante foi a escala. Os 299 do vinho viraram uma frase em `world/facts.json` (F0118), sem número que o
engine leia, e cada um pediria o mesmo cuidado de uma ficha. Aqui, a árvore guarda **gente com ficha** e **grupos em
número**:

```
world/genealogy.json
  head: pc_don
  named:  [{id: <npc com ficha>, name: <o nome dado>, by: pc_don | <nomeado>, event, bond: pleno | ar}]
  groups: [{id, leader: <npc da árvore>, count, kind: <o que são: lobos, aldeões>, form: <a forma de agora>,
            bond: pleno | ar, event}]
```

- **Leal sem conta por pessoa**: o laço de alma **é** a lealdade, decisão sua. Quem está na árvore não age contra o
  Don. Tem vontade própria, opinião e pode discordar dele. O papel NPC lê a árvore no `turn new` (🌳).
  - Não usa o vínculo (💞): o laço é outra coisa. A intimidade continua subindo por cena.
  - Antes, só uma porta: **o aceite**. É uma `npc_decision` do líder (ou do próprio nomeado), com o que ele sabe:
    a lei do mais forte (o Ranga), o desejo (o Gabiru), a fome saciada (os orcs). Sem o aceite: `NAME_UNWANTED`.
  - Quem já tem nome precisa **querer** o nome novo (cânone).
- **Três jeitos de nomear, todos na mesma árvore**:
  1. **Nomear um** (com ficha): custo de mana pelo rank dele. O ganho é individual (abaixo).
  2. **Nomear o líder leva o povo**: o grupo que o segue entra em `groups` com o `count` e sobe junto, pelo custo do
     líder só (a matilha é um indivíduo). É o Ranga e o Gabiru.
  3. **Em massa**, como o vinho do Dante: muitos de uma vez pelas magículas do ar (Absorção). Não tem risco e o laço
     fica `ar` (fraco: sem o pensamento à distância). Vira um grupo com `count`, sem ficha.
- **Gente do grupo ganha ficha** quando fala com o Don ou age por motivo próprio, pela regra dos anéis
  (`social.json`: em volta → em cena). **Nomear depois** um do grupo dá o ganho individual por cima do que o grupo
  já subiu.
- **A evolução desce pela árvore**: quando o Don sobe (o Festival), cada nomeado com ficha recebe o Presente dele
  e **cada grupo sobe uma forma inteira**. Quando um nomeado sobe, o grupo que ele lidera sobe junto.

### 2.2 Onde entra no engine e os furos

- **Custo**: mana pelo rank do alvo (tabela em `ranks.json`).
  - Mana acima da atual: o Don cai em **baixa atividade** (`dormindo`, um dia).
  - Nomear forte demais: a parte que passou da máxima sai para sempre (cânone).
  - `reason absorcao:` tira o custo do ar e grava o laço `ar`.
- **No nomeado com ficha**: o traço `nome_do_don` com `source "nome:pc_don"` e `mechanics` do ganho (atributo, mana,
  a forma nova). A **raça da ficha não muda**: a forma nova (hobgoblin, lobo tempestade) é o nome do traço. Assim
  nada entra no cânone de raças de MT.
- **No Don**: o traço `nomear` com `blood_link` (membros: a árvore, menos o laço `ar`).
- **Furos**:
  - **Nomear sem aceite** → `NAME_UNWANTED`.
  - **Grupo sem líder na árvore** → `GENEALOGY_ORPHAN`.
  - **Nomeado com o traço e fora da árvore** (ou o contrário) → `GENEALOGY_MISMATCH`.
  - **Exército de graça** → o grupo só cresce por evento: gente que se junta ao líder num turno, com o número
    (`GENEALOGY_UNSEEN`). Em massa, só pelo ar, e o laço fica fraco.
  - **Prosa de evolução sem número** → o ganho entra por op no mesmo turno, com `reason nome:pc_don`.
  - **Contra a vontade do NPC** → depois do aceite, a lealdade é do laço. Fora dela, o NPC age pelo que sabe e quer,
    como hoje. Quem está na árvore e tem um plano contra o Don: `GENEALOGY_BETRAYAL`.
  - **Recap pesado com 300 nomes** → o recap mostra a árvore resumida: o Don, os nomeados com ficha e os grupos
    com o número.

## 3. Festival da Colheita (o despertar do Don)

**Cânone** (wiki "Harvest Festival" e "Awakening", LN vol. 5, 6 e 14):
- A Semente germina com a energia de umas 10 mil almas humanas. Conta a energia, não o número, e serve a alma de
  qualquer criatura que se reconhece no espelho. Os subordinados colhem por ele se a vontade é a mesma.
- A Voz confirma a intenção, anuncia em volta e começa a Iniciação: **3 dias de sono irresistível**, indefeso, e
  **nem as habilidades de defesa valem**.
- O corpo se refaz (super-evolução), as Únicas sobem a Supremas (o Sábio virou Rafael aqui) e o equipamento sobe de
  grau.
- No fim, **cada um da Genealogia recebe um Presente**: o desejo dele se realiza (habilidade, evolução).
- Despertar também vem por **cultivo** (os santos): o treino e a luta forte quebram a barreira.

**Sua decisão**: duas portas e 3 dias.

- **Portas** (`FESTIVAL_DOOR` recusa sem uma delas):
  - (a) **marco maior** (`progression.json#milestones.maior`). É o caminho do cultivo e o que já estava aprovado;
  - (b) **almas**: `stats.souls` ≥ 10000, que o Festival consome.
- **Almas**:
  - O contador sobe só num turno cujo evento tem mortes, com o Don ou um nomeado de vontade alinhada em `actors`.
  - O número é o do evento: os mortos com ficha, mais a contagem do `crowd` quando é multidão.
  - Peso por rank (decisão sua): pessoa comum 1, cada rank acima ×10. Um rei ou um dragão pesa como uma cidade.
  - Sem o evento: `SOULS_UNSEEN`. Assim nada se inventa: o massacre tem de ter acontecido na mesa.
- **Os 3 dias**:
  - Condição `dormindo` com `source festival:<E…>`. Quem dorme não age (`ASLEEP_ACTS`, já existe).
  - `time advance` de 3 dias, com o tick do mundo: os NPCs e as facções agem pelo que **sabem**. Quem ouviu a Voz
    sabe que algo nasceu ali, e quem vem atrás do Don é decisão do papel World, com causa (sem emboscada forçada e
    sem paz forçada).
  - As defesas da ficha desligam (barreira sempre ligada e o resto). A Proteção do Patrono **vale** (decisão sua: é graça do patrono, não defesa do corpo).
- **O despertar**, num turno só, tudo ou nada (`FESTIVAL_INCOMPLETE` se faltar uma parte):
  1. **Grande Sábio → Rafael** (`stage` +1; os `gift_limits` pensamento_literal e separar_sintetizar saem);
  2. **Predador → Gula** (§4);
  3. traço **Lorde Demônio Verdadeiro** (supremo): forma de vida espiritual (`revives_at_zero` enquanto a alma
     está inteira) e mana máxima ×3 (o número do mod; o cânone não dá número);
  4. toda resistência vira Anulação (§1.1);
  5. o que ele leva equipado sobe um grau;
  6. **um Presente para cada nomeado com ficha**: o que ele deseja, tirado de `profile.wants` e da decisão do papel NPC,
     gravado como traço com `source presente:<E…>` (`FESTIVAL_GIFT_MISSING` se faltar um). **Cada grupo da árvore sobe
     uma forma** (§2.1);
  7. a Voz do Mundo: o marco maior chega a reino ou continente (TR0001), e a fama sai no mesmo turno.
- **Furo**: o `BLESSING_STAGE` só deixa subir estágio com recompensa. O evento do Festival conta como a recompensa de
  cada estágio que ele sobe. Sem isso, o engine recusaria o Rafael.

## 4. Gula (Belzebu)

**Cânone** (wiki "Beelzebuth", LN vol. 5 e 10): nasce da Gula no Festival. Absorve "como um buraco negro" e isola
energia **muito maior que a do próprio usuário**. Tem Predação, Espaço Imaginário (o Estômago e o Isolamento
juntos), Mimetismo, Corrosão, Devorar Almas e Cadeia Alimentar. Pelo Corredor da Alma, dá e retoma habilidade.

- **Onde entra**: no despertar (§3), como o traço já diz ("Evolui em Gula").
- **Engine**: no estágio 2 do `predador`, `steals_power` sem teto de rank (a chave `steals_above: true` desliga o
  `STEAL_ABOVE`). Também:
  - **Receber e Fornecer**: dá um poder dele a um nomeado e retoma quando quer, como o Auswählen do Dante, só dentro
    da Genealogia;
  - **Devorar Almas**: o que ele devora conta em `stats.souls`.
- **Furos**:
  - **"Absorve qualquer coisa" contra quem está de pé** → o justo do cânone: vivo que resiste só depois de vencido
    (0 PV, preso ou inconsciente) ou consentindo (o Veldora consentiu). O que já morreu, magia lançada e energia
    soltam na hora. Vivo inteiro e resistindo: `PREDATION_RESISTED`.
  - **Quando**: no Festival (decisão sua). Até lá, o Predador rouba até o rank dele.

## 5. Fator Dragão

**Cânone** (wiki "True Dragon"): os dragões nascem do Fator Dragão. O Rimuru o tirou do Veldora, que estava no
Estômago, e no fim virou ser na escala do Dragão Verdadeiro. A habilidade que "impõe regra" não afeta um Dragão
Verdadeiro.

- **Onde entra na história**: a carcaça do dragão ancião já está no Estômago (E000003), e o Sábio pode analisá-la
  (pista R1 do plano da sessão zero). A análise dá o Fator. **É de um dragão de MT, não de um Dragão Verdadeiro**: o
  Don não vira parente de ninguém nem toca no Deus Dragão do projeto.
- **Engine**: o traço `fator_dragao`, supremo, com estágios:
  1. **na análise** (o turno em que o Sábio conclui): corpo dracônico quando ele quer (escamas: `ac` +6, que sobe a +8 no 2 e
     +10 no 3, decisão do autor 2026-11-12; asas: `speed_band`
     +1) e o fogo do dragão no rank da disciplina;
  2. **no Festival**: a **Forma de Dragão** inteira e a Percepção Universal;
  3. **num marco supremo**: a escala do Dragão Verdadeiro (Transformação Universal; regra imposta não o afeta, pelo
     `understood_control_immune` estendido a todo controle).
- **Furos**:
  - **O Sopro do Ancião já saiu dessa carcaça** → o Sopro foi a recompensa do feito; o Fator é a análise. Os dois
    vêm da mesma fonte, mas são coisas diferentes.
  - **Os estágios sobem por recompensa** (`BLESSING_STAGE`) → o 1 pela análise (feito do Sábio), o 2 pelo Festival
    (§3), o 3 pelo marco supremo.

## O que ficou de fora e por quê

- **O EP, as almas a 1 por 1.000 EP e a perda de 5% ao morrer, do mod**: é inflação de número. O impacto vem da
  escala, não de número grande.
- **A Análise que acerta 25 ou 50%, do mod**: é nerf. O Sábio aprovado não rola dado.
- **Ovo de Herói e Herói Verdadeiro**: pede elemental de luz ou trevas e a Rainha dos Elementais, que MT não tem. Com
  o Tensura só pelo Don, não há herói.
- **"Ser nomeado destrói a Semente", do mod**: só existe um Don, então não se aplica.

## Custo e ordem

É uma leva grande, feita num worktree, com teste que reprova e passa em cada peça. Ordem pelo que destrava:
0. §0 (o Sábio fala como o do anime: é a primeira peça);
1. §1 (o 📖 pela dádiva, a resistência e a lição pelo que vê);
2. §2 (nomear);
3. §5 estágio 1;
4. §3 e §4 juntos (o Festival e a Gula).

Depois vêm a migração da ficha do Don (só com a mesa parada) e um OOC único para o Mestre.

## Fontes

- Mod: [Tensura: Reincarnated wiki](https://www.minecraft-guides.com/mod/tensura-reincarnated/wiki/),
  [Great Sage do mod](https://www.minecraft-guides.com/mod/tensura-reincarnated/wiki/great-sage/),
  [Demon Lord e Hero](https://www.minecraft-guides.com/mod/tensura-reincarnated/wiki/demon-lord-hero-paths/),
  [EP e almas](https://www.minecraft-guides.com/mod/tensura-reincarnated/wiki/existence-points-ep/)
- Cânone (wiki da LN): [Harvest Festival](https://tensura.fandom.com/wiki/Harvest_Festival),
  [Awakening](https://tensura.fandom.com/wiki/Awakening), [Name](https://tensura.fandom.com/wiki/Name),
  [Chosen hero](https://tensura.fandom.com/wiki/Chosen_hero),
  [Tempest wolf](https://tensura.fandom.com/wiki/Tempest_wolf), [Lizardman](https://tensura.fandom.com/wiki/Lizardman), [True Hero](https://tensura.fandom.com/wiki/True_Hero),
  [Great Sage](https://tensura.fandom.com/wiki/Great_Sage), [Ciel](https://tensura.fandom.com/wiki/Ciel),
  [Manas](https://tensura.fandom.com/wiki/Manas), [Raphael](https://tensura.fandom.com/wiki/Raphael),
  [Beelzebuth](https://tensura.fandom.com/wiki/Beelzebuth), [Ultimate skill](https://tensura.fandom.com/wiki/Ultimate_skill),
  [True Dragon](https://tensura.fandom.com/wiki/True_Dragon)
