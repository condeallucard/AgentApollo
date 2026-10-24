# Dados e oráculo

> "Você não rola, você invoca." O número que o modelo "escolhe" já sabe a
> cena que ele quer (narutorpg). Dado vem de fora do modelo, sempre.

## Fontes (em ordem)

1. **Engine** — `python3 -m engine check|roll|oracle`. RNG do sistema; log
   verificável em `dice/log.jsonl`; `--turn T…` anexa ao registro.
2. **Shell** — `tools/roll 1d20+3` (`source: "tools/roll"`, não
   verificável: o engine avisa).
3. **Pool** — sem shell: a linha `next` de `dice/cursor.json` em
   `dice/pool.txt` (`source: "pool#0042"`; `3d6` consome 3 linhas), e avance
   o cursor. O engine confere contra o pool.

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
outro lado?** (`rules/checks.json#forms`).

| Forma | Quando | CD |
|---|---|---|
| **Mundo** | ninguém resiste: decifrar, escalar, segurar a abóbada, fechadura, rio, pista sem autor | `--dc mundo:<rank>` (a tabela de ameaça pelo rank do **obstáculo**; `threat:` é o mesmo número) |
| **Pessoa** | alguém resiste sem fazer a mesma coisa: vigia, ouve a mentira, aguenta a ameaça, guarda o bolso | `--dc vs:<quem>`, a **passiva de quem resiste**: ficha `vs:<id>` (o engine calcula; perícia **social**: o CAR dele, ou o CON contra Enganação, + o ofício; rank de arte não conta); extra sem ficha `vs:<categoria>` (comum 9, profissional 13, elite_mortal 15, santo_mente_treinada 17, rei_entidade_menor 19); grupo `vs:a,b,comum`, a maior |
| **Disputa** | os dois fazem a mesma coisa, um contra o outro | `--disputa <caso> --vs <id>`, só a lista de `#contests` (do SM: leitura_duelo, clash, contramagia, finta, desarme; de mesa: queda_de_braco, corrida, debate, jogo_de_estrategia; aparar é `attack --apara`) |

- **A tabela de ameaça mede monstro, não quem olha:** perícia de pessoa
  (Furtividade, Intuição, Persuasão, Intimidação, Enganação) com `mundo:`
  ou número é recusada (`DC_WRONG_FORM`).
- **A categoria do extra se grava** na primeira aparição (esboço ou nota da
  cena) e não muda depois.

### Opções

- **Da ficha:** atributo e rank (`--rank-of` = disciplina ou `espada`);
  Touki e traços somam sozinhos.
- **`--skill`:** `rules/checks.json#skills` dá o atributo pelo verbo da ação
  (arrombar → Atletismo · FOR; ler a pessoa → Intuição · CON) e a arte que
  soma rank (`SKILL_ART`). A competência é o rank, o antecedente e, no
  social, o ofício dos dois lados. O nome da perícia é regra de mesa, nunca prosa.
- **`--domain`:** vantagem do antecedente, só do PC, num domínio de
  `config.background.domains` que cubra a perícia (`ANTECEDENT_DOMAIN`). O
  mapa se declara uma vez, com o jogador, num turno `meta.config`.
- **CD:** `mundo:<F..S>[:boss]` · `vs:<id|categoria>[,…]` ·
  `social:<categoria da tabela | divino>[:N]` · `ac:<id>` ·
  `passive:<id>:<ATR>` · `death` · `rule:<arquivo>#<caminho>`. Número solto
  sai "⚠️ À MÃO" e é recusado em perícia de pessoa.
- **Escala:** `--vs <id>` contra quem tem ficha; `--vs-rank <rank>` sem ficha
  (rastro, fechadura, tarefa); com `--rank-of`, `mundo:<rank>` já a aplica.
  2+ ranks acima → sucesso automático, sem dado; 1 acima → vantagem; abaixo
  → desvantagem. Para só saber a escala, sem tentativa: `engine scale` (não rola).
- **Vantagem:** `--adv`/`--dis` de situação (terreno, guia de monstros);
  técnica com Estilo por `--tecnica <nome>` (no `check` e no `attack`), só
  quando a condição vale na ficção. Vantagens não somam; com desvantagem,
  anulam. `--bonus N` para modificador situacional (sai marcado).
- **Régua 📏:** o check imprime a faixa do atributo efetivo; o `turn new` e o
  `recap`, a régua inteira do PC. É o piso da prosa.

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
rolado sai com a linha 📐 — 0–1 **raspando** (o mínimo, e aparece: custou
fôlego, posição ou tempo) · 2–9 **limpo** · 10–19 **com sobra** (UMA coisa a
mais, que a ficção escolhe) · 20+ **escala** (muda a categoria). Narre a
faixa, nem mais nem menos; a folga entrega mais do que a ficha já faz, nunca
efeito novo. Vale no `check` e no `attack` (no golpe, também no dano:
`combat.json#critical.by_band`).

**Sem dado, a distância escolhe o tamanho:** 2 ranks acima = com sobra, 3+ =
escala, com a régua do rank ("a sério"); atributo 2+ faixas acima da tarefa
(`attributes.json#task_bands`) é **feito casual** — o ✨ traz as imagens de
`stats.casual_feats` da ficha, e a prosa sai delas (SM §6: narrar no piso da
faixa, nunca abaixo).

## Quando NÃO rolar

- Não há resistência real nem custo relevante: sucesso limpo.
- Escala (2+ ranks acima), contada pela **arte que age** contra o rank da
  tarefa. Quest de guilda vale `guild_rank_to_rank` (C = Avançado, então
  Santo fica só +1: rola com vantagem) e grava a arte em `resolved_by`
  (`QUEST_SCALE`).
- Tarefa de faixa de atributo inferior (SM §6).
- "A cena é importante" não é motivo para rolar nem para subir a CD.
- **Teste social do PC** (CD `social:`) só se o jogador escolheu a etiqueta
  no menu ou se alguém resiste de fato (`--vs`); fora disso o `check`
  recusa (`CHECK_UNASKED`) e a régua 📏 decide o impacto. Com etiqueta, a
  perícia é a dela (`SKILL_NOT_CHOSEN`); sem, segue o verbo da intenção do
  jogador, nunca o que a contraria (pedido respeitoso não é Intimidação).
  O tom (grosseiro, gentil) não mexe na CD nem dá vantagem: vai para a
  reação do NPC (atitude, vínculo, o "não" dele, que dispensa o dado).
- **Falha é menos efeito, não o oposto** (`#degrees.failure_meaning`; o
  `check` imprime ↪️): a intenção não se cumpre ou se cumpre menos. O
  contrário do que ele quis só vem de falha crítica, e só se esse risco foi
  dito antes de rolar.

## Oráculo (lacunas do estado)

O oráculo responde **fato do mundo** que os arquivos não têm ("tem guarda
na porta dos fundos?", "o moleiro ainda está vivo?"). Ele não responde se
alguém **consegue** algo, nem o que um NPC **quer** ou **aceita**, e nunca
escala contra o PC (Justiça Absoluta).

### 1. Quem age?

| Pergunta | É | Resolve com |
|---|---|---|
| "há vestígio na oficina?" | fato do mundo | oráculo |
| "o PC percebe o vestígio?" | capacidade do PC | `check` com a ficha dele (escala) |
| "o capitão achou testemunha?" | capacidade do NPC | `check` com a ficha do capitão |
| "o mercador aceita a proposta?" | decisão do NPC | papel NPC (`rpg-npc-act`) |
| "a irmã vai junto à corte?" | decisão do NPC | papel NPC (`rpg-npc-act`) |
| "a irmã está em casa?" | onde o NPC está, rotina fora de cena | oráculo |
| "o PC chega antes do anoitecer?" | regra que calcula | `rules/travel.json`, relógio |
| "há carvão no quarto?" | detalhe banal do lugar | o GM decide pelo óbvio, sem dado |

- **NPC: fato ou escolha?** Onde ele está, a rotina e o que sabe ou viu são
  fato. Escolha que muda a cena ou o plano dele (ir junto, deixar o posto,
  contar, ajudar) é papel NPC, pelo que ele sabe e quer, nunca dado; a do
  PC é do jogador.
- **Comum não vai ao dado:** o que o lugar tem por natureza (óleo, água)
  e o lugar que o PC procura e a demografia sustenta (taverna no cais)
  existem; o oráculo diz só qual ou como (`ORACLE_CERTAIN`). O específico
  ou o que dá vantagem ao PC vai como `provavel`.
- O engine recusa sem gastar dado a escolha de personagem registrado
  (`ORACLE_IS_CHOICE`) e a tentativa ou decisão (`ORACLE_IS_CHECK`; o
  reflexivo de lugar, "se encontram", é fato). As listas de
  `rules/checks.json#oracle` são rede, não a regra: grupo sem nome e o que
  está em `#oracle.known_gaps` escapam, e vale a tabela.

### 2. Investigação em duas partes

1. **Existe?** Oráculo, ou o que o fio já definiu ("ainda há resíduo de
   mana na oficina de onze anos atrás?").
2. **Alguém acha?** Só se existe: `check` de quem procura, com a regra de
   escala. O PC que lê mana contra um rastro de rank inferior acha sem dado;
   um cavaleiro perguntando no cais rola CAR contra `social:comum`.

Se a existência deu NÃO, não se rola a descoberta: não há o que achar ali.

**A CD de achar segue quem escondeu:** pista com autor (registro adulterado,
carta oculta, objeto guardado) usa a passiva dele, `--dc passive:<autor>:INT`
em papel, `:AGI` em objeto; pista sem autor (rastro, ruína, resíduo),
`mundo:<rank>` (`#skills.*.hidden_dc`; o `check` lembra quando a CD é à mão).

### 3. Pista central não morre num dado

A pista de que o **fio ativo** precisa para andar (`threads.json`) nunca
fica perdida por um NÃO ou por uma falha. Falhar custa **tempo, risco ou
avanço do relógio do fio**, ou a pista chega por **outro caminho** (outra
testemunha, outro lugar, um NPC que age). O NÃO vale no **escopo da
pergunta**: "alguém no cais sabe?" → NÃO fecha o cais, não o mistério.
Formule a pergunta com lugar e momento.

### 3-A. Fio de mistério: verdade antes, quadro à vista

Regra: `rules/checks.json#mystery` (plano no git: `git show 88334ff:dev/plano_fios_longos.md`).

1. **Verdade antes das pistas.** Mistério (quem fez, o que é, por quê) vira,
   no mesmo turno, fio com `mystery` em `threads.json`: `question` e
   `truth.statement`, tirada por dado sobre candidatos já no estado
   (`engine roll 1dN` numa lista declarada) ou de fato gravado, com o id em
   `truth.source` (`MYSTERY_NO_TRUTH`). Sem verdade não é mistério: é cor da
   cena, e se diz assim. Nunca se monta a resposta aos pedaços pelo oráculo.
2. **Revelações com três caminhos.** De 3 a 5 em `revelations` (`id` R1…,
   `text`, `paths` com 3+ caminhos — pessoa, lugar, documento — ou
   `anywhere: true`; `REVELATION_PATHS`). Quem vai por um caminho com a
   competência **acha**; o dado decide custo, tempo e extra, nunca se ela
   existe (§3). Achada: grave `threads[id=<fio>].mystery.revelations[id=R<n>].found`.
3. **Quadro à vista.** `open`: 1–3 perguntas com `q` e `link` (como cada uma
   responde à central; `MYSTERY_BOARD`). O recap mostra o quadro com a
   verdade 🔒; o `/fios` mostra ao jogador tudo menos a verdade e as
   revelações por achar.
4. **Oráculo amarrado.** A pergunta do mistério leva
   `--thread <fio> --serves R<n>|Q<n>` (a linha 🧵 mostra a que serve). Fora
   do quadro, recusada (`ORACLE_SERVES`): a pista lateral entra **antes** como
   pergunta aberta, com a ligação. Pergunta que a verdade ou uma revelação
   responde é recusada mostrando-as (`ORACLE_HAS_FACTS`); sem `--thread` e
   com palavras do quadro, recusa `ORACLE_FISHING` antes do dado: a de
   outro fio vai com `--thread` dele, sem `--serves`; a de nenhum, `--seen`.
5. **Cena morta paga.** Cena do fio = turno com `intent.thread` ou oráculo
   com `--thread`; sem mudança no quadro, é cena morta. Depois de 2 seguidas
   (`#mystery.dead_scenes`, `THREAD_STALE`), a **próxima** cena do fio entrega
   a próxima revelação por outro caminho, **com custo**: quem escondeu nota a
   busca, quem traz a pista cobra, o tempo passou. Nunca a verdade inteira;
   a investigação não termina em nada.
6. **Retirar** (só a pedido do jogador, na mesa): `dormant`, com verdade e
   quadro guardados e o relógio parado; volta se o jogador puxar. O PC que só
   deixa o fio de lado na ficção mantém o fio ativo, e o relógio anda (AGENTS §11).

### 4. Como consultar

1. Fixe a faixa **antes**, pela âncora (`rules/checks.json#oracle.anchors`):
   `provavel` 70 (coerente, nada contra) · `incerto` 50 (último recurso: indício dos dois lados) ·
   `improvavel` 30 (contraria o padrão, o tempo passado ou quem já procurou)
   · `quase_impossivel` 10 (exigiria exceção).
2. `python3 -m engine oracle <c> --likelihood improvavel --question "…" --why "…" --turn T…`
   O `--why` (obrigatório): o que no estado, no cânone ou na cena puxa a faixa. Pergunta que toca fato gravado é recusada
   mostrando o fato e a saída (`ORACLE_HAS_FACTS`).
3. Resposta (d100 ≤ chance = SIM):

| d100 | Resposta | Leitura |
|---|---|---|
| ≤ chance/5 | SIM (excepcional) | sim, e mais do que se perguntou |
| até 5 abaixo da chance | SIM, mas | sim, com custo, limite ou complicação que já cabe no estado |
| demais ≤ chance | SIM | sim |
| até 5 acima da chance | NÃO, mas | não, mas aparece algo menor ou outro caminho que já cabe no estado |
| demais > chance | NÃO | não |
| > 100 − (100 − chance)/5 | NÃO (excepcional) | não, e pior do que se temia |

4. A resposta vira **fato** (`by: oracle`) no `apply` e vale para sempre, no
   escopo da pergunta, sem alargar (NÃO numa casa não fecha a cidade). Resposta antiga sem fato (`ORACLE_FACT_MISSING`):
   `facts: [{"oracle_of": "T…"}]` num `meta.ledger`. Fato errado só sai por
   `/retcon` aprovado: `meta.retcon` com
   `facts: [{"retract": "F…", "reason": "retcon:<motivo>"}]`. Oráculo à mão
   (pool, sem Python) passa pelas mesmas checagens no `apply`.
