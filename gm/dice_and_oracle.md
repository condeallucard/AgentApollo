# Dados e oráculo

> "Você não rola, você invoca." O número que o modelo "escolhe" já sabe a
> cena que ele quer (narutorpg). Dado vem de fora do modelo, sempre.

## Fontes (em ordem)

1. **Engine** — `python3 -m engine check|roll|oracle`. RNG do sistema; log
   verificável em `dice/log.jsonl`; `--turn T…` anexa ao registro.
2. **Shell** — `tools/roll 1d20+3` (`source: "tools/roll"`, não
   verificável: o engine avisa).
3. **Pool** — sem shell: leia a linha `next` de `dice/cursor.json` em
   `dice/pool.txt`, use o valor do dado pedido, avance o cursor
   (`source: "pool#0042"`; para `3d6` consomem-se 3 linhas a partir da
   indicada). O engine confere os valores contra o pool.

Nunca "role de cabeça", nunca re-role porque não gostou, nunca ajuste um
resultado impresso. Ferramenta fora do ar e sem pool → peça o número ao
jogador (`source: "player"`).

## Teste (check)

```bash
python3 -m engine check <c> --actor pc_rudi --attr CON --rank-of agua --dc mundo:C --turn T000012
python3 -m engine check <c> --actor pc_rudi --skill furtividade --dc vs:npc_maga,comum --turn T000012
python3 -m engine check <c> --actor pc_rudi --disputa contramagia --vs npc_maga --rank-of agua --turn T000012
```

### Quem resiste? (a forma não é escolha, ela se deriva)

Antes do dado, uma pergunta com uma resposta só, na ficção: **tem alguém do
outro lado?** (`rules/checks.json#forms`; achado klein_caelwyn T000146).

| Forma | Quando | CD |
|---|---|---|
| **Mundo** | ninguém resiste: decifrar, escalar, segurar a abóbada, fechadura, rio, pista sem autor | `--dc mundo:<rank>` (a tabela de ameaça pelo rank do **obstáculo**; `threat:` é o mesmo número) |
| **Pessoa** | alguém resiste sem fazer a mesma coisa: vigia, ouve a mentira, aguenta a ameaça, guarda o bolso | `--dc vs:<quem>`: a **passiva de quem resiste**. Ficha: `vs:<id>` (10 + mod do atributo da perícia de resistência + rank da arte que ela admite; perícia **social** usa a natureza, `profile.social_category` ou o rank do Santo para cima, nunca o atributo, como manda o SM §35). Extra sem ficha: `vs:<categoria>`, a linha da tabela de mortais do SM §35 no meio da faixa (comum 9, profissional 13, elite_mortal 15, santo_mente_treinada 17, rei_entidade_menor 19). Grupo: `vs:a,b,comum`, a maior passiva |
| **Disputa** | os dois fazem a mesma coisa, um contra o outro | `--disputa <caso> --vs <id>`, só a lista fechada do SM (`#contests`: leitura_duelo, clash, contramagia, finta, desarme; aparar é reação do `attack --apara`). Quem age precisa superar o total do outro; o empate segue o caso |

- **A tabela de ameaça mede monstro, não quem olha.** Perícia que sempre
  tem alguém do outro lado (`against: pessoa`: Furtividade, Intuição,
  Persuasão, Intimidação, Enganação) com `mundo:`/`threat:` ou número à mão
  é recusada (`DC_WRONG_FORM`).
- **A categoria do extra se grava** na primeira aparição (esboço ou nota da
  cena) e não muda depois: a maga desertora é "profissional" hoje e amanhã.
- O ⚙️ diz a forma (`contra o mundo: ninguém resiste`, `passiva de quem
  resiste: …`). O jogador confere com a cena; se há alguém olhando e o ⚙️
  diz "mundo", o erro está à vista.
- Todo registro de rolagem grava `form` e `derived`: número à mão e `:N`
  escolhido na faixa social saem `derived: false`.

- **Atributo e rank vêm da ficha.** `--rank-of` = disciplina (`agua`,
  `fogo`…) ou `espada`. Touki e traços somam automaticamente.
- **Perícia (`--skill`):** a tabela `rules/checks.json#skills` dá o
  atributo pelo verbo da ação (arrombar → Atletismo · FOR; ler a pessoa →
  Intuição · CON…) e diz que arte pode somar rank (`--rank-of` fora dela é
  recusado: `SKILL_ART`). Não há bônus de proficiência: a competência é o
  rank da arte e o antecedente. O nome da perícia é regra de mesa, nunca
  prosa.
- **Antecedente (`--domain`):** vantagem só para o PC, só num domínio de
  `config.background.domains` que cubra a perícia em
  `config.background.domain_skills` (`ANTECEDENT_DOMAIN`). O mapa é
  declarado uma vez, com o jogador, num turno `meta.config`.
- **Régua (📏):** o check imprime a faixa do atributo efetivo; o `turn new`
  e o `recap` imprimem a régua inteira do PC. É o piso da prosa.
- **CD de tabela:** `mundo:<F..S>[:boss]` (= `threat:`) · `vs:<id|categoria>[,…]`
  · `social:<comum|profissional|elite_mortal|santo_mente_treinada|rei_entidade_menor|divino>[:N]`
  · `ac:<id>` · `passive:<id>:<ATR>`. Número solto (`--dc 15`) aparece
  marcado "⚠️ À MÃO" e é recusado em perícia de pessoa.
- **Resolução por escala:** `--vs <id>` contra quem tem ficha; `--vs-rank
  <rank>` sozinho quando o alvo não tem ficha (rastro, fechadura, tarefa).
  Com `--rank-of`, a CD `mundo:<rank>` já aplica a escala sozinha: a
  tarefa tem o rank da ameaça. 2+ ranks acima → sucesso automático, sem
  dado; 1 acima → vantagem; abaixo → desvantagem.
- `--adv` / `--dis` para vantagem/desvantagem de situação (guia de
  monstros, terreno). O antecedente vai por `--domain`, não por `--adv`.
  A técnica com Estilo vai por `--tecnica <nome>` (no `check` e no
  `attack`), só quando a condição dela vale na ficção; o ⚙️ mostra a
  condição e o contra-jogo. Vantagens não somam; com desvantagem, anulam.
- `--bonus N` para modificador situacional (aparece marcado).

**Mostre ao jogador as duas linhas:**
```
🎲 CON 1d20+6 = [14]+6 = 20 vs CD 15 → SUCESSO (margem +5)
⚙️ CON 15 → mod +2 (ficha pc_rudi) · rank agua=avancado → +4 · CD 15 = ameaça C padrão (rules/checks.json#threat_dc)
```

## Graus de sucesso (`rules/checks.json#degrees`)

≥ 0 → **sucesso** · < 0 → **falha**; 20 natural sobe um grau (é o único
caminho do **crítico**: padrão d20), 1 natural desce um (é o único caminho
da **falha crítica**). Margem 10+ sem o 20 é sucesso "com sobra", e −10
sem o 1 é falha comum.

**A folga mede a escala** (`rules/checks.json#margin_bands`): o sucesso
rolado sai com a linha 📐 — 0–4 **raspando** (o mínimo, e aparece: custou
fôlego, posição ou tempo) · 5–9 **limpo** · 10–19 **com sobra** (UMA coisa a
mais, que a ficção escolhe) · 20+ **escala** (muda a categoria). Narre a
faixa, nem mais nem menos; a folga entrega mais do que a ficha já faz, nunca
efeito novo. Vale no `check` e no `attack`; no golpe, a faixa também mexe
no dano: com sobra = +½ dos dados, escala = dados em dobro (`combat.json#critical.by_band`).

**Sem dado, a distância escolhe o tamanho:** 2 ranks acima = com sobra, 3+ =
escala, com a régua do rank ("a sério"); atributo 2+ faixas acima da tarefa
(`attributes.json#task_bands`) é **feito casual** — o ✨ traz as imagens de
`stats.casual_feats` da ficha, e a prosa sai delas (SM §6: narrar no piso da
faixa, nunca abaixo).

## Quando NÃO rolar

- Não há resistência real nem custo relevante: sucesso limpo.
- Resolução por escala (2+ ranks acima), contados pela **arte que age**
  contra o rank da tarefa; quest de guilda vale `guild_rank_to_rank` (C = Avançado,
  então Santo fica só +1: rola com vantagem). Quest fechada assim grava a
  arte em `resolved_by` (`QUEST_SCALE`).
- Tarefa de faixa de atributo inferior (SM §6).
- "A cena é importante" não é motivo para rolar nem para subir a CD.
- **Teste social do PC** (CD `social:`) só existe se o jogador escolheu a
  etiqueta no menu, ou se alguém resiste de fato (`--vs <quem>`). Fora
  disso o `check` recusa (`CHECK_UNASKED`): exibição, gesto ou fala sem
  ninguém contra é a régua 📏 que decide o impacto. Com etiqueta escolhida,
  a perícia é a da etiqueta (`SKILL_NOT_CHOSEN`). Sem etiqueta, a perícia
  segue o verbo da intenção do jogador, nunca o que a contraria (pedido
  respeitoso não é Intimidação).
- **Falha é menos efeito, não o oposto** (`rules/checks.json#degrees.failure_meaning`;
  o `check` imprime ↪️ quando o PC falha): a intenção não se cumpre ou se
  cumpre menos. O contrário do que ele quis só vem de falha crítica, e só se
  esse risco foi dito antes de rolar.

## Oráculo (lacunas do estado)

O oráculo responde **fato do mundo** que os arquivos não têm ("tem guarda
na porta dos fundos?", "o moleiro ainda está vivo?"). Ele não responde se
alguém **consegue** algo, nem o que um NPC **quer** ou **aceita**.

### 1. Quem age?

Antes de perguntar, veja se a pergunta tem um sujeito tentando algo:

| Pergunta | É | Resolve com |
|---|---|---|
| "há vestígio na oficina?" | fato do mundo | oráculo |
| "Klein percebe o vestígio?" | capacidade do PC | `check` com a ficha dele (escala) |
| "Thomas achou testemunha?" | capacidade do NPC | `check` com a ficha do Thomas |
| "Lorenz aceita a proposta?" | decisão do NPC | papel NPC (`rpg-npc-act`) |
| "Aurel vai junto à corte?" | decisão do NPC | papel NPC (`rpg-npc-act`) |
| "Aurel está em casa?" | onde o NPC está, rotina fora de cena | oráculo |
| "Klein chega antes do anoitecer?" | regra que calcula | `rules/travel.json`, relógio |
| "há carvão no quarto do Klein?" | detalhe banal do lugar | o GM decide pelo óbvio, sem dado |

**NPC: fato ou escolha?** Onde o NPC está, a rotina dele fora de cena e o
que ele sabe ou viu são fatos (oráculo, se o estado não diz). Escolha dele
que muda a cena ou o plano dele (ir junto, deixar o posto, contar, ajudar)
é papel NPC, decidida pelo que ele sabe e quer, nunca pelo dado
(achado klein_caelwyn T000063/T000090). O engine recusa, sem gastar dado,
a pergunta com nome de personagem registrado e verbo de escolha ("Aurel vai
junto?"; `ORACLE_IS_CHOICE`, `rules/checks.json#oracle.choice_verbs`),
inclusive a do PC, cuja escolha é do jogador. Grupo sem nome e verbo fora
da lista escapam (`#oracle.choice_note`): vale a linha acima.

**Detalhe banal não vai ao oráculo.** O que o lugar tem por natureza (carvão
no quarto de uma casa nobre, óleo na lamparina, água no poço da vila) o GM
decide pelo óbvio. Se não estiver à mão, alguém busca, e chega na hora numa
casa com criados. O oráculo é para o que pode mudar a história; na dúvida
sobre algo comum, a faixa é `certo` (achado klein_caelwyn T000074: carvão e
óleo foram ao dado como `provavel`).

O engine recusa (`ORACLE_IS_CHECK`, sem gastar dado) a pergunta com palavra
de tentativa ou de decisão (`rules/checks.json#oracle.ability_words`; a
forma reflexiva de reunião ou lugar — "se encontram", "acha-se" — conta
como fato, `#oracle.reflexive_not_ability`). A
lista é uma rede de segurança, não a regra: o que escapa dela está em
`#oracle.known_gaps`, e a regra continua sendo esta pergunta.

### 2. Investigação em duas partes

1. **Existe?** Oráculo, ou o que o fio já definiu ("ainda há resíduo de
   mana na oficina de onze anos atrás?").
2. **Alguém acha?** Só se existe: `check` de quem procura, com a regra de
   escala. O Klein lendo mana com os Seis Olhos contra um rastro de rank D
   é automático. Um cavaleiro perguntando no cais rola CAR contra
   `social:comum`.

Se a existência deu NÃO, não se rola a descoberta: não há o que achar ali.

**A CD de achar segue quem escondeu.** Pista que alguém escondeu (registro
adulterado, carta oculta, objeto guardado) tem a CD da passiva de quem
escondeu, no atributo do jeito que escondeu: `--dc passive:<autor>:INT` em
papel e registro, `:AGI` em objeto. Pista sem autor (rastro, ruína, resíduo)
vai pela ameaça do rank (`mundo:<rank>`). A faixa de ameaça não mede quem
escondeu: CD crua aqui supõe um autor que a ficha não tem
(`rules/checks.json#skills.*.hidden_dc`; achado klein_caelwyn T000125).

### 3. Pista central não morre num dado

A pista de que o **fio ativo** precisa para andar (`threads.json`) nunca
fica perdida por um NÃO ou por uma falha. Falhar custa **tempo, risco ou
avanço do relógio do fio**, ou a pista chega por **outro caminho** (outra
testemunha, outro lugar, um NPC que age). O NÃO vale no **escopo da
pergunta**: "alguém no cais sabe?" → NÃO fecha o cais, não o mistério.
Formule a pergunta com lugar e momento.

### 3-A. Fio de mistério: verdade antes, quadro à vista

Regra: `rules/checks.json#mystery`. Ela nasceu do achado klein_caelwyn T000165:
o disco de Ithriel nunca teve verdade, e 9 de 10 oráculos deram NÃO; o fio da
flecha vagou 40 turnos por uma pista pescada, sem o jogador ver a ligação.
O plano (diagnóstico, referências, decisões) ficou no git: `git show 88334ff:dev/plano_fios_longos.md`.

1. **Verdade antes das pistas.** Quando aparece um mistério (quem fez, o que é,
   por quê), no mesmo turno ele vira fio com `mystery` em `threads.json`. O fio
   leva a pergunta central (`question`) e a verdade (`truth.statement`). A
   verdade sai de um **dado sobre candidatos que já estão no estado**
   (`engine roll 1dN` numa lista declarada) ou de fato gravado, e
   `truth.source` guarda o id (D/F/E/K). Sem isso, o engine avisa
   `MYSTERY_NO_TRUTH`. O que não tem verdade não se apresenta como mistério: é
   cor da cena, e se diz assim. Nunca se constrói a resposta aos pedaços pelo
   oráculo ("o disco é um selo?").
2. **Revelações com três caminhos.** Entre a pergunta e a verdade ficam de 3 a 5
   revelações (`revelations`: `id` R1…, `text`, `paths`). Cada revelação tem 3
   caminhos ou mais (pessoa, lugar, documento) ou `anywhere: true`; senão, o
   aviso é `REVELATION_PATHS`. Quem vai por um caminho com a competência
   **acha** a revelação. O dado decide o custo, o tempo e o extra, nunca se
   ela existe (§3). Quando for achada, grave
   `threads[id=<fio>].mystery.revelations[id=R<n>].found` com o fato.
3. **Quadro à vista.** `open` traz de 1 a 3 perguntas abertas (`q` e `link`,
   isto é, como cada uma responde à pergunta central). O recap mostra o quadro
   com a verdade marcada 🔒 só GM. No `/fios`, o jogador vê tudo menos a
   verdade e as revelações por achar. Quadro torto dá `MYSTERY_BOARD`.
4. **Oráculo amarrado.** A pergunta sobre o mistério leva
   `--thread <fio> --serves R<n>|Q<n>`. A linha 🧵 mostra ao jogador a que ela
   serve. Fora do quadro, a pergunta é recusada sem dado (`ORACLE_SERVES`): a
   pista lateral entra **primeiro** como pergunta aberta, com a ligação
   escrita, e só depois vai ao oráculo. Pergunta do fio que toca a verdade ou
   uma revelação é recusada mostrando-as (`ORACLE_HAS_FACTS`), porque a verdade
   responde. Pergunta sem `--thread` que divide palavras com o quadro avisa
   `ORACLE_FISHING`.
5. **Cena morta paga.** Cena do fio é o turno que investiga o mistério: ele grava
   `intent.thread` com o id do fio ou tem oráculo com `--thread`. Cena do fio sem
   mudança no quadro é **cena morta**. Depois de 2 seguidas
   (`checks.json#mystery.dead_scenes`), o engine avisa `THREAD_STALE`, e a
   **próxima** cena do fio entrega a próxima revelação por outro caminho,
   **com custo**: quem escondeu nota a busca, o NPC que traz a pista cobra, e o
   tempo já passou. Nunca entrega a verdade inteira. A investigação não termina
   em nada (achado T000081/T000083: o disco deu duas cenas em nada, e o
   jogador perdeu o dia).
6. **Retirar um mistério.** Quando o jogador pede, na mesa, para retirar o fio,
   ele vai para `dormant`. A verdade e o quadro ficam guardados, o relógio para
   (o tick só anda fio ativo) e o fio só volta se o jogador puxar. Já o PC que
   apenas deixa o fio de lado na ficção mantém o fio ativo, e o relógio anda
   (AGENTS §11).

### 4. Como consultar

1. Fixe a faixa **antes**, pela âncora (`rules/checks.json#oracle.anchors`):
   `certo` 90 (o estado quase garante) · `provavel` 70 (coerente, nada
   contra) · `incerto` 50 (último recurso: há indício para os dois lados) ·
   `improvavel` 30 (contraria o padrão, o tempo passado ou quem já procurou)
   · `quase_impossivel` 10 (exigiria exceção).
2. `python3 -m engine oracle <c> --likelihood improvavel --question "…" --why "…" --turn T…`
   O `--why` é obrigatório (`ORACLE_WHY`): o que no estado, no cânone ou na
   cena puxa a faixa para cima ou para baixo. Ele aparece ao jogador na
   linha ⚙️. Se a pergunta toca fato já gravado (ou resposta de oráculo
   anterior), o engine recusa sem dado e mostra o fato (`ORACLE_HAS_FACTS`).
   Se o fato responde, ele vence e não se pergunta. Se contradiz o que a
   cena quer, é `/retcon` com o jogador. Se não responde, repita com
   `--seen` (achado klein_caelwyn T000112: o "homem de fora" do F0062 virou
   "gente da casa" sem ninguém ver o fato).
3. Resposta (d100 ≤ chance = SIM):

| d100 | Resposta | Leitura |
|---|---|---|
| ≤ chance/5 | SIM (excepcional) | sim, e mais do que se perguntou |
| até 5 abaixo da chance | SIM, mas | sim, com custo, limite ou complicação que já cabe no estado |
| demais ≤ chance | SIM | sim |
| até 5 acima da chance | NÃO, mas | não, mas aparece algo menor ou outro caminho que já cabe no estado |
| demais > chance | NÃO | não |
| > 100 − (100 − chance)/5 | NÃO (excepcional) | não, e pior do que se temia |

4. A resposta vira **fato** (`facts`, `by: oracle`) e vale para sempre,
   no escopo da pergunta. O engine faz isso sozinho no `apply`, pelo
   registro `oracle` do turno (trocar o campo `facts` não a apaga). Resposta
   antiga que não virou fato (`ORACLE_FACT_MISSING`) se grava com
   `facts: [{"oracle_of": "T…"}]` num `meta.ledger`, com o turno de origem. Fato
   errado só sai por `/retcon` aprovado: turno `meta.retcon` com
   `facts: [{"retract": "F0062", "reason": "retcon:<motivo>"}]`.
   Oráculo à mão (pool, sem Python) passa pelas mesmas checagens no `apply`.

Nunca use o oráculo para decidir o que um NPC **quer** (isso é o papel NPC,
com o conhecimento e os objetivos dele), nem para escalar contra o PC
(Justiça Absoluta).
