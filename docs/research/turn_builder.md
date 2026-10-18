# Montador de turno — pesquisa (2026-10-17)

> Pergunta: como dar ao GM comandos do engine que montam o registro do turno,
> para ele não digitar o JSON inteiro à mão? Crítica (b) do Grok Bot
> (`origin/mestre-grokbot:dev/achados_grokbot.md`). Plano: `b85dd9d:dev/plano_montador_turno.md`.

## 1. O que o GM escreve hoje (medição)

**Turnos** (`campaigns/klein_caelwyn/turns/`, 201 aplicados, só leitura): média
**10,9 KB** por turno. Por campo, em média por turno:

| Campo | B/turno | % | Quem escreve |
|---|---|---|---|
| `narrative` | 2728 | 25 | GM (prosa) |
| `state_changes` | 1852 | 17 | GM (3,8 op/turno: 53% `set`, 17% `append`, 15% `create`, 12% `inc`) |
| `npc_decisions` | 777 | 7 | GM (2,6/turno) |
| `events` | 642 | 6 | GM (1,5/turno) |
| `knowledge_changes`, `menu`, `resolution`, `memory`, `scene`, `facts` | 280–420 cada | 2,6–3,9 cada | GM |
| `assigned`, `world_tick`, `clock_*`, `applied_at`… | ~480 | 4 | engine |

Em JSON compacto, as partes estruturadas que o montador cobre (operações,
eventos, decisões, conhecimento, menu) somam 3,2 KB por turno; em linhas do
montador, 2,7 KB (**16% a menos**). O peso é conteúdo (resumo, decisão, ficha
nova), não chave: o montador **não** encolhe muito o turno.

**Recusas** (históricos locais do Claude Code, só leitura): **299 `apply`** na
`klein_caelwyn`, **68 recusados (23%)**. Códigos:

| Código | Vezes | Causa típica |
|---|---|---|
| `NPC_UNKNOWN_KNOWLEDGE` | 15 | id `K…` que o NPC não tem (o GM chuta o número) |
| `REF` | 15 | 6× `perceived` com descrição em vez de id de evento; 3× `told` sem `via`; ator `gm` |
| `SCHEMA` | 12 | 6× tipo de evento inventado (`magic`, `movement`, `study`, `explore`, `ledger`); ficha sem VIT ou raça |
| `HP_DERIVED` | 6 | PV de ficha nova digitado fora da VIT |
| `TITLE_UNGRANTED` | 6 | título sem `reason: concedido:<quem>` |
| `PERMISSION` | 4 | operação em arquivo gerenciado (`facts`, `rumors`, `campaign.json`) |
| `NPC_DID_NOT_PERCEIVE` | 4 | NPC fora de `witnesses`/`actors` do evento citado |
| outros (14 códigos) | 1–2 cada | `BAD_PATH`, `FAUNA_BAND`, `MENU_TAG_ANTECEDENT`, `BOND_JUMP`… |

As decisões de NPC respondem por ~25 das 68 recusas. Em 119 das 128
referências de `perceived`, o GM **adivinhou o id** (`E000…`) que o evento do
próprio turno ia receber; a forma local `@0` existe e quase não é usada. Em
517 das 526 decisões, "os eventos deste turno em que o NPC está" é exatamente
o `perceived` certo.

**Como o GM preenche hoje:** o GM do Claude Code (sessão de jogo) não digita
o JSON no editor: ~100 vezes ele rodou um heredoc Python que abre o turno,
põe os campos e grava; 11 vezes usou o `Write` no arquivo inteiro. Cada
chamada do engine custa **1,5–4 s** no PC do autor (partida do Python; o
`validate` em si leva 0,5 s), então 12 comandos separados por turno custariam
30–50 s.

Piloto j3 (`dev/playtest/rodada3/relatorio.md`): 2 recusas em 7 turnos, as
duas erro do GM (`HP_DERIVED`, `NPC_DID_NOT_PERCEIVE`).

## 2. Como outros resolvem

- **Anthropic, "Writing effective tools for agents"** ([link](https://www.anthropic.com/engineering/writing-tools-for-agents)):
  poucas ferramentas pensadas para o fluxo inteiro em vez de uma por
  endpoint (o exemplo `schedule_event` no lugar de `list_users` +
  `create_event`); resposta curta e com alto sinal; erro que diz **como
  corrigir**, com exemplo de entrada certa, em vez de código opaco. →
  Um comando só (`turn add`) com pedaços; erro com a linha do pedaço e a
  correção.
- **Ian Bicking, Intra** ([blog](https://ianbicking.org/blog/2025/07/intra-llm-text-adventure),
  [código](https://github.com/ianb/intra-game)): o modelo escreve texto com
  marcação curta e o engine aplica; referência ambígua se **resolve para o id
  certo** antes de entrar no histórico, sem repreender o modelo; o mesmo id no
  estado, no histórico e no texto. → `perceived` preenchido pelo engine com
  os eventos do turno; `@n` impresso na hora.
- **Sstobo/Claude-Code-Game-Master** ([repo](https://github.com/Sstobo/Claude-Code-Game-Master),
  [`gm-npc.sh`](https://raw.githubusercontent.com/Sstobo/Claude-Code-Game-Master/main/tools/gm-npc.sh)):
  21 scripts `gm-<entidade>.sh <comando> [args]` sobre gerenciadores Python,
  com `--json`; o NPC muda por subcomando posicional (`update <nome> <evento>`,
  `hp <nome> <±n>`), sem JSON. Lição já registrada aqui: a auditoria deles é
  só consultiva (`docs/research/rpg_architecture_research.md`). → Argumento
  posicional para o comum; o `apply` continua sendo o portão que bloqueia.
- **tritonsan/RePoG** (`docs/research/rpg_architecture_research.md`): uma
  transação durável com revisão esperada e id de operação; "nunca corrigir à
  mão um subconjunto". → O montador só edita o turno proposto; quem grava
  estado continua sendo o `apply`, tudo ou nada.
- **hledger add** ([tutorial](https://hledger.org/add.html),
  [manual](https://man.archlinux.org/man/hledger.1.en),
  [1.99.3](https://newreleases.io/project/github/simonmichael/hledger/release/1.99.3)):
  o lançamento se monta por partes e cada valor é conferido na hora contra as
  asserções do diário; desde a 1.99.3, a parte que falha é pedida de novo sem
  perder as anteriores. → Validar no pedaço; o turno proposto guarda o que já
  passou.
- **Kubernetes, `kubectl apply --dry-run=server`** ([referência](https://v1-32.docs.kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/),
  [blog do dry-run](https://discuss.kubernetes.io/t/kubernetes-io-blog-apiserver-dry-run-and-kubectl-diff/4200)):
  a requisição passa por toda a validação e admissão do servidor e não é
  gravada; o dry-run só do cliente não vê as regras do servidor. → A
  validação do pedaço é o próprio `apply` sem gravar, não uma cópia das
  regras que envelhece separada.
- **Tam et al., "Let Me Speak Freely?" (EMNLP 2024)** ([arXiv 2408.02442](https://arxiv.org/pdf/2408.02442)):
  formato estrito piora o raciocínio do modelo; responder em linguagem natural
  e converter depois perde menos. → O GM pensa em prosa curta por pedaço; a
  estrutura (chaves, caminhos, defaults) é do engine.
- **Góngora et al. (2026), transformações de estado neuro-simbólicas**
  ([alphaXiv 2605.24719](https://www.alphaxiv.org/abs/2605.24719); só o resumo):
  o modelo prevê a mudança e rotinas pré-programadas a aplicam, para manter o
  mundo coerente. → Mesmo princípio do engine ("o engine guarda a verdade").
- **dm20-protocol** (MCP, ~97 ferramentas de CRUD; [roadmap](https://glama.ai/mcp/servers/@Polloinfilzato/dm20-protocol/blob/82002663155a9e901d0aa4fa90163cc5177614a7/docs/ROADMAP.md),
  só resumo): o extremo "uma ferramenta por operação". A Anthropic adverte que
  mais ferramentas nem sempre rendem mais. → Não seguido.

## 3. Conclusões para o projeto

1. **Um comando, vários pedaços por chamada** (o custo de 1,5–4 s por
   processo manda), com o pedaço também aceito sozinho na linha de comando.
2. **A validação do pedaço é o `apply` sem gravar** (staging descartado),
   comparando os erros com os do turno antes do pedaço: zero regra duplicada,
   e todo código de recusa (os 21 da tabela) já sai no pedaço que o causou.
3. **O que se deriva, o engine preenche**: `perceived` pelos eventos do turno,
   local do evento pela cena, ator do evento pelo ator do turno, arquivo pelo id.
4. O montador não encolhe muito o turno (16%); o ganho é a recusa pegar o
   pedaço errado na hora, com a correção na mensagem, e o GM não precisar
   saber caminho de arquivo nem número que o engine ainda vai dar.
