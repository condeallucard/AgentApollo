# Oráculo (lacunas do estado)

O oráculo responde **fato do mundo** que os arquivos não têm ("tem guarda
na porta dos fundos?", "o moleiro ainda está vivo?"). Ele não responde se
alguém **consegue** algo, nem o que um NPC **quer** ou **aceita**, e nunca
escala contra o PC (Justiça Absoluta).

## 1. Quem age?

| Pergunta | É | Resolve com |
|---|---|---|
| "há vestígio na oficina?" | fato do mundo | oráculo |
| "o PC percebe o vestígio?" | capacidade do PC | `check` com a ficha dele (escala) |
| "o capitão achou testemunha?" | capacidade do NPC | `check` com a ficha do capitão |
| "o mercador aceita a proposta?" | decisão do NPC | papel NPC (`rpg-npc-act`) |
| "a irmã vai junto à corte?" | decisão do NPC | papel NPC (`rpg-npc-act`) |
| "a irmã está em casa?" | onde o NPC está, rotina fora de cena | oráculo |
| "alguém puxa conversa com ele?" | reação ao PC | 💞 da ficha ou papel NPC; o oráculo só diz quem está ali |
| "o dom deixa o PC falar na mente deles?" | poder que a ficha não tem | regra de mesa com o jogador ou marco, nunca dado |
| "o PC chega antes do anoitecer?" | regra que calcula | `rules/travel.json`, relógio |
| "há carvão no quarto?", "o guarda longe ouve?" | banal, ou a ficção já diz (distância, tom) | o GM decide pelo óbvio; na dúvida que pesa, `check` de quem ouve |

- **NPC: fato ou escolha?** Onde ele está, a rotina e o que sabe ou viu são
  fato. Escolha que muda a cena ou o plano dele (ir junto, deixar o posto,
  contar, ajudar) é papel NPC, pelo que ele sabe e quer, nunca dado; a do
  PC é do jogador.
- **Comum não vai ao dado:** o que o lugar tem por natureza (óleo, água)
  e o lugar que o PC procura e a demografia sustenta (taverna no cais)
  existem; o oráculo diz só qual ou como (`ORACLE_CERTAIN`). O específico
  ou o que dá vantagem ao PC vai como `provavel`.
- O engine recusa sem gastar dado a escolha de personagem registrado
  (`ORACLE_IS_CHOICE`), a tentativa ou decisão (`ORACLE_IS_CHECK`) e o gosto
  do PC, o desejo por ele e como alguém goza: a ficha (`ORACLE_IS_DESIRE`,
  `_REACTION`, `_INTIMATE`); as listas de `rules/checks.json#oracle` são
  rede: vale a tabela.

## 2. Investigação em duas partes

1. **Existe?** Oráculo, ou o que o fio já definiu ("ainda há resíduo de
   mana na oficina de onze anos atrás?").
2. **Alguém acha?** Só se existe: `check` de quem procura, com a regra de
   escala. O PC que lê mana contra um rastro de rank inferior acha sem dado;
   um cavaleiro perguntando no cais rola CAR contra `social:comum`.

Se a existência deu NÃO, não se rola a descoberta: não há o que achar ali.

**A CD de achar segue quem escondeu:** pista com autor (registro adulterado,
carta oculta, objeto guardado) usa a passiva dele, `--dc passive:<autor>:INT`
em papel, `:AGI` em objeto; pista sem autor (rastro, ruína, resíduo),
`mundo:<rank do esconderijo>` (não o da quest; `#skills.*.hidden_dc`).

## 3. Pista central não morre num dado

A pista de que o **fio ativo** precisa para andar (`threads.json`) nunca
fica perdida por um NÃO ou por uma falha. O NÃO do oráculo só diz onde ela
não está: chega por **outro caminho** (outra testemunha, outro lugar, um NPC
que age), sem custo de castigo. O teste falho de quem age custa **tempo,
risco ou avanço do relógio do fio**. O NÃO vale no **escopo da
pergunta**: "alguém no cais sabe?" → NÃO fecha o cais, não o mistério.
Formule a pergunta com lugar e momento.

## 3-A. Fio de mistério: verdade antes, quadro à vista

Regra: `rules/checks.json#mystery`.

1. **Verdade antes das pistas.** Mistério (quem fez, o que é, por quê) vira,
   no mesmo turno, fio com `mystery` em `threads.json`: `question` e
   `truth.statement`, tirada por dado sobre candidatos já no estado
   (`engine roll 1dN` numa lista declarada) ou de fato gravado, com o id em
   `truth.source` (`MYSTERY_NO_TRUTH`), e o meio em `truth.means`: id do
   cânone ou do estado, ou o criado com rank e quem o tem (`MYSTERY_MEANS`). Sem verdade não é mistério: é cor da
   cena, e se diz assim. A resposta sai da verdade gravada, não de pedaços de oráculo.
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
   busca, quem traz a pista cobra, o tempo passou. Uma revelação de cada vez
   (a verdade inteira, não), e a investigação sempre anda.
6. **Retirar** (só a pedido do jogador, na mesa): `dormant`, com verdade e
   quadro guardados e o relógio parado; volta se o jogador puxar. O PC que só
   deixa o fio de lado na ficção mantém o fio ativo, e o relógio anda (AGENTS §11).

## 4. Como consultar

1. Fixe a faixa **antes**, pela âncora (`rules/checks.json#oracle.anchors`):
   `provavel` 70 (coerente, nada contra) · `incerto` 50 (último recurso: indício dos dois lados) ·
   `improvavel` 30 (contraria o padrão, o tempo passado ou quem já procurou)
   · `quase_impossivel` 10 (exigiria exceção).
2. `python3 -m engine oracle <c> --likelihood improvavel --question "…" --why "…" --turn T…`
   O `--why` (obrigatório): o que no estado, no cânone ou na cena puxa a faixa,
   citando o fato gravado que já arma a cena (o que alguém em cena sabe, `knows`). Pergunta que toca fato gravado é recusada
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
