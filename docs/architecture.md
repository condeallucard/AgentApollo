# Arquitetura — RPG persistente jogado por um agente de terminal

> Fase 4 (revisão 2). Base: auditoria (`docs/system_audit.md`) e pesquisa
de arquiteturas de RPG (D&D, PF2e, GURPS, Blades, Ironsworn, Mythic).
>
> **Modelo:** o RPG é jogado **diretamente por um agente de IA no
> terminal** (Codex CLI, Claude Code ou equivalente). Esse agente é o Game
> Master, a interface do jogador, o orquestrador dos sistemas, o intérprete
> das ações e o narrador. **O workspace é o jogo**: arquivos JSON são o
> estado do mundo, a memória fica no workspace e o `AGENTS.md` define as
> regras.
>
> **Revisão 2** (pedidos do usuário durante o projeto): (1) o agente de
> terminal é o jogo, sem app obrigatório chamando API; (2) JSON é o formato
> do engine, e Python é o executor — o mesmo modelo do projeto irmão
> `condeallucard/narutorpg`; (3) adotadas lições de código real do RePoG,
> Claude-Code-Game-Master, tabletop-dm e Vellum.

---

## 0. Regras do Dev (o `AGENTS.md` §16 aponta para cá)

- Estrutura: este arquivo; estado: `docs/state_format.md`; engine:
  `engine/README.md`; auditoria: `docs/system_audit.md`.
- **Regras:** `universes/<u>/rules/*.json` é a fonte única dos números;
  todo bloco tem `source` (seção do SM ou `rpg_adaptation` com `note`).
  Não duplique tabela em Python.
- **Cânone:** só em desenvolvimento, com `source` e `confidence`; depois
  `python3 -m engine canon lint` e `canon index`.
- **Novo papel, universo ou skill:** §16 (a skill nova entra pelo nome no
  `AGENTS.md` §15).
- **O que o Mestre lê tem orçamento** (`tests/test_project.py#RULE_BUDGET`,
  `#HOT_PATH`): regra nova substitui ou muda de lugar; cada regra vive num
  arquivo só; diga o que fazer, e guarde o "nunca" para os limites do
  `AGENTS.md` §13 e dos papéis.
- **Testes:** `python3 tests/paralelo.py` (biblioteca padrão). Todo teste
  cita a regra ou invariante que protege, e toda checagem nova nasce com um
  caso que reprova e um que passa.
- Os arquivos do autor (`universes/mushoku_tensei/source/`) são
  **matéria-prima**: o conteúdo é transposto para os módulos e o jogo nunca
  os carrega. Não se editam; saem do projeto quando o mapa
  `docs/source_coverage.md` estiver completo e o autor aprovar. Commits de
  campanha e de desenvolvimento são separados; material de campanha (não
  estado) vai em `campaigns/<id>/gm/`.

---

## 1. Princípio fundamental

```
A NARRATIVA NÃO É A FONTE DA VERDADE.
O ESTADO PERSISTENTE DO WORKSPACE É A FONTE DA VERDADE.
```

1. **Persistir antes de narrar.** Todo fato estabelecido que precisaria
   sobreviver a um reinício (NPC novo, nome, preço, ferimento, segredo
   revelado) é gravado **antes** de aparecer na narrativa (o "teste da
   perda no reinício" do RePoG).
2. **Nenhuma mudança só narrada.** Se o texto diz que o PV caiu, existe uma
   operação aplicada que o derrubou e uma rolagem registrada que a justifica.
3. **A conversa é volátil, os arquivos são autoritativos.** Qualquer agente,
   em qualquer sessão nova, retoma só a partir dos arquivos.
4. **Consequências são permanentes.** Eventos aplicados não se apagam;
   correção só por `/retcon` aprovado, como evento compensatório.
5. **O código guarda a verdade; o agente dá significado.** O engine é
   determinístico: valida, aplica, rola, calcula, avança relógios. Ele
   **não** interpreta intenção, não inventa eventos, não decide motivo de
   NPC e não narra. O agente faz isso — e só grava pelo engine.

---

## 2. As cinco camadas

| Camada | Pergunta | Onde mora (por campanha) | Quem escreve |
|---|---|---|---|
| **WORLD STATE** | O que existe e é verdade agora? | `world/`, `entities/`, `relationships/`, `quests/`, `threads.json` | engine, aplicando operações validadas |
| **KNOWLEDGE STATE** | O que cada entidade sabe ou acredita? | `knowledge/<holder>.json` | engine, a partir de testemunho, conversa e rumor |
| **MEMORY** | O que aconteceu e deve ser lembrado? | `events/` (ledger imutável), `scene.json` (imediata), `memory/` | engine (append) + agente (prosa dos resumos) |
| **AGENT STATE** | O que cada NPC quer, planeja e decidiu? | `agent_state/<npc>.json`, `agent_state/world.json` | engine, a partir das decisões dos papéis NPC/World |
| **NARRATIVE** | Como isso é contado ao jogador? | campo `narrative` de `turns/T*.json` | Narrador — **saída**, nunca fonte |

Regras de fronteira:
- O conhecimento pode estar **errado** (rumor distorcido) sem mudar o
  mundo; o mundo guarda verdades que ninguém conhece.
- A memória registra o que aconteceu (objetivo); a percepção de cada NPC
  fica no conhecimento dele.
- Intenção (agent state) não é fato: um plano vira mundo só quando é
  executado e resolvido.
- A narrativa é gerada **do** registro do turno; ninguém lê a narrativa
  para descobrir o estado.

---

## 3. Mapa do workspace

```
AGENTS.md                      contrato (porta de entrada, magro)
CLAUDE.md                      @AGENTS.md (adaptador fino)
README.md                      visão humana + como jogar com qualquer agente
dev/RETOMAR.md                 cursor do Dev (cada campanha tem o seu: campaigns/<c>/RETOMAR.md)
dev/<persona>/                 persona do Dev (README.md = contrato; RETOMAR.md por subpasta de trabalho: retomar --persona)
design/                        mesa do Designer (condução do Mestre): só ele escreve; o jogo não lê; cursor design/RETOMAR.md
.agents/skills/<skill>/SKILL.md procedimentos (padrão aberto Agent Skills) — fonte única
.claude/skills → ../.agents/skills   link simbólico (descoberta no Claude Code)

engine/                        MOTOR em Python (só biblioteca padrão) — escritor padrão do estado
gm/                            protocolos que o agente executa (turno, dados, conhecimento, memória, tempo…)
agents/                        contratos dos papéis + permissions.json
universes/<universo>/          MÓDULO DE UNIVERSO
  universe.json                manifesto
  rules/*.json                 mecânica (fonte única dos números)
  policies/*.md                narração, conteúdo (limites fixos), condução do GM
  canon/**.json                cânone com fonte e confiança (IMUTÁVEL em jogo)
  adaptation/**.json           obra original ≠ este mundo, escolhas de mesa, presets
  templates/                   modelos de entidade
  source/*.md                  arquivos originais, intocados
campaigns/_template/           esqueleto de campanha nova
campaigns/<id>/                UMA CAMPANHA = UM SAVE VIVO (§4)
tools/roll                     dados em shell POSIX (fallback sem Python)
tests/                         unittest (biblioteca padrão)
dev/achados.md                 caixa de entrada: só os achados de engenharia abertos, feitos em jogo
dev/achados_feitos.md          histórico dos achados resolvidos no Dev (o mais novo no topo)
docs/                          auditoria, arquitetura, formato de estado, guia do jogador
```

Mapeamento para as pastas sugeridas no objetivo:

| Sugerido | Aqui | Motivo |
|---|---|---|
| `canon/` | `universes/<u>/canon/` | cânone é por universo; o engine é genérico |
| `campaign/` | `campaigns/<id>/` | várias campanhas convivem |
| `agents/` | `agents/` (contratos) + `.agents/skills/` | o "agente" é o agente de terminal executando papéis |
| `engine/` (world, combat, rules, quests, time, state) | `engine/` em Python: `state`, `ops`, `validate`, `rules`, `checks`, `combat`, `oracle`, `world`, `knowledge`, `memory`, `canon` | módulos, não pastas: cada um é uma unidade coesa |
| `narrative/` | `policies/narration.md` + campo `narrative` dos turnos | não justificava pasta |
| `terminal/` | o próprio agente + `docs/player_guide.md` + skills de início/retomada/fim | a interface É o agente |
| `logs/` | `campaigns/<id>/turns/` + `events/` + git | o log é parte do save |

---

## 4. Anatomia de uma campanha (tudo JSON, exceto prosa)

```
campaigns/<id>/
  campaign.json            índice: universo, preset, diais, revisão, ponteiros, contadores (escrito por último)
  scene.json               MEMÓRIA IMEDIATA: onde/quando, presentes, situação, últimas trocas,
                           menu servido e ainda não escolhido, pergunta pendente
  world/
    clock.json             data/hora do jogo
    state.json             condições globais (guerras, pragas, clima, modificadores de preço)
    political_map.json     potências relevantes: relação, agenda (SM §30)
    facts.json             verdades objetivas, inclusive segredos e respostas de oráculo
    rumors.json            rumores em propagação (alcance por data, distorção)
    prices.json            preços praticados (anti-inflação)
    locations/<id>.json    locais criados ou alterados pela campanha
    encounter.json         combate em andamento (só enquanto dura)
  entities/characters/<id>.json   PC e NPCs (canon_ref + profile + stats + abilities + inventory…)
  entities/factions/<id>.json     facções: agenda, relógios, membros
  relationships/<id>.json  arestas direcionais saindo de <id>
  knowledge/<holder>.json  o que <holder> sabe (entidade, _region_<loc>, _faction_<fac>)
  agent_state/<npc>.json   objetivos, plano, intenções, próxima iniciativa, reflexões
  agent_state/world.json   eventos agendados, contadores do mundo vivo
  quests/<id>.json         objetivos, trilha de progresso, prazo, consequências
  threads.json             3–5 fios vivos com relógios
  events/S<nnnn>.json      LEDGER imutável da sessão (on- e off-screen)
  turns/T<nnnnnn>.json     registro de cada turno relevante
  memory/episodic/S<n>.md  uma linha por turno (engine)
  memory/persistent.json   callbacks de longo prazo com importância 1–10
  memory/chronicle.md      crônica por data do jogo (importância ≥ 6, engine)
  memory/sessions/S<n>.md  resumo de fim de sessão (agente escreve; engine confere)
  dice/pool.txt + dice/cursor.json   dados pré-rolados (fallback)
  gm/                      material do Mestre que não é estado (pesquisa, rascunho, a narração do turno
                           para o jogador); o engine não lê. Material de campanha nunca vai para dev/
```

**Número em JSON, prosa em Markdown.** **Um arquivo por entidade**:
edições pequenas, carregamento sob demanda, diffs legíveis.
Formato de cada arquivo: `docs/state_format.md`.

---

## 5. O engine (`engine/`) — o escritor padrão

Python 3.10+, **somente biblioteca padrão** (JSON é nativo). Chamada única:
`python3 -m engine <comando> …` (saída humana; `--json` dá o envelope
`{"ok", "errors", "warnings", "data"}` para o agente ler).

| Comando | O que faz |
|---|---|
| `new <id> --preset P` | cria campanha a partir de `campaigns/_template/` + preset |
| `status <c>` / `recap <c>` | estado atual / bloco de retomada (cena, menu em aberto, fios, pendências) |
| `turn new <c>` | cria `turns/T*.json` com id, revisão-base e relógio já preenchidos |
| `turn add <c> [pedaço]` | monta o turno proposto por pedaços (`op`, `event`, `npc`, `know`, `fact`, `menu`, `set`); cada lote passa pelo `apply` sem gravar e, com erro novo, nada é gravado |
| `apply <c> <turno>` | **valida e aplica atomicamente** o turno (tudo ou nada); idempotente |
| `validate <c>` | audita a campanha inteira (invariantes, referências, conteúdo) |
| `roll <expr>` | dado do sistema (`secrets`), registrável no turno (`--turn`) |
| `check <c> --actor … --attr … --dc …` | teste com números **lidos da ficha** e CD **lida da tabela**; imprime 🎲 e ⚙️ (procedência); registra no turno |
| `oracle <c> --likelihood … --question … --why …` | fato do mundo com probabilidade fixada antes e o porquê; capacidade de quem age é `check`; registrável como fato |
| `time advance <c> --minutes/--days` | avança o relógio e roda o **tick determinístico** (relógios de facção, eventos agendados, rumores, estação) via o mesmo `apply` |
| `knows <c> <holder>` / `who-knows <c> <id>` | consultas de conhecimento |
| `session open/close <c>` | sessão só abre/fecha por declaração do jogador; `close` exige o resumo e escreve `campaigns/<c>/RETOMAR.md` |
| `canon get/search/index/lint` | consulta (por id ou por palavra), índice e lint do cânone |
| `dicepool <c>` | regenera o pool de dados |

**Integridade de escrita** (RePoG, tabletop-dm):
- `campaign.json#revision` sobe a cada turno aplicado; o turno declara
  `base_revision`; base velha é **rejeitada** (escrita obsoleta).
- Turno já aplicado é recusado (idempotência por id de operação = id do
  turno). O tempo nunca anda para trás.
- Escrita atômica: todos os arquivos são preparados em memória, validados
  em conjunto e gravados por `tmp + rename`; `campaign.json` por último.
  O conjunto vai antes a `campaigns/<c>/.commit.json`: o commit que para no
  meio (arquivo preso pelo sincronizador) termina na próxima abertura da
  campanha (`COMMIT_INTERRUPTED`), e o rename preso tenta de novo por ~1 s.
- Nenhuma tabela é duplicada em Python: o engine lê `rules/*.json`. Os
  testes conferem engine × regra (lição C do narutorpg).

**Sem Python** (fallback): o agente executa as mesmas operações à mão,
seguindo `gm/state_changes.md`, marca o turno `applied: manual` e rola
dados com `tools/roll` ou o pool. O estado continua o mesmo JSON; qualquer
máquina com Python audita depois com `validate`.

---

## 6. Os papéis (sistema de agentes)

**Garantias reais:** `by` declara o papel, não autentica quem escreve. O selo
detecta adulteração posterior do turno, não impede edição direta nem atesta
autoria. Impedir escrita de fato depende das permissões do host; esse controle
é opcional e externo às regras. Sem `RPG_ROOT`, numa campanha do checkout Git,
o apply avisa `WORKSPACE_DIRTY` se há mudanças sem commit em engine, agents,
gm, policies ou nas políticas, regras e cânone do universo; não bloqueia.
Sem Git não há aviso. Rascunho do Mestre na `gm/` da mesa com nome que o git guarda gera `GM_SCRATCH` (o nome certo
é `gm/.tmp-*`).

Contratos em `agents/`. O agente de terminal executa os papéis em
sequência; com subagentes, pode delegar entregando **só** os arquivos que o
contrato permite (obrigatório preferir isso para o papel NPC). Turnos
comuns são de um agente só, em série (RePoG): subagentes fazem propostas
somente leitura; quem grava é o agente principal, pelo engine.

| Papel | Responsabilidade | Lê | Produz |
|---|---|---|---|
| **GM / Orquestrador** | coordena o turno, interpreta a intenção, decide a relevância, aplica via engine, mantém a memória | tudo da campanha | registro do turno; chamada a `apply` |
| **Rules** | testes, CDs, dados, combate, recursos, custos | `rules/` + fichas envolvidas | `rolls`, `resolution`, `state_changes` propostas |
| **World** | tempo, relógios, eventos agendados, rumores, ações fora de cena | `world/`, facções, `agent_state/world.json`, `threads.json` | eventos e propostas |
| **NPC** | decisão de UM NPC com o conhecimento dele | ficha + `knows <npc>` + agent state dele + o que percebe na cena | `npc_decisions` (com `uses_knowledge`) e atualização do próprio agent state |
| **Narrator** | transforma resultados confirmados em narrativa | registro do turno + cena + políticas | campo `narrative` + menu |

Limites duros (o engine confere o que é mecanizável):
- **Narrator** não escreve estado nem introduz fatos.
- **NPC** só usa conhecimento que tem (`uses_knowledge` ⊆ o que ele sabe ∪
  eventos que testemunhou neste turno).
- **Rules** não usa poder nem riqueza do PC para fixar CD ou preço.
- **World** só move facções registradas no mapa político.
- Toda operação declara `by` (`gm`, `rules`, `world`, `npc:<id>`) e precisa
  de permissão em `agents/permissions.json`.

---

## 7. Protocolo de turno

```
1. INTERPRETAR   intenção, ator, alvo, método; é relevante?
2. CONSULTAR     estado, regras e conhecimento pertinentes (status, knows, canon get)
3. RESOLVER      Rules: check/roll pelo engine · NPC: decisões com o conhecimento deles
                 World: tempo gasto, gatilhos, iniciativa do mundo vivo
4. ATUALIZAR     turns/T*.json: turn new → turn add (pedaços) → apply (valida + grava)
5. REGISTRAR     o apply grava ledger, conhecimento das testemunhas, episódica,
                 persistente, crônica e a cena (scene.json, com o menu)
6. NARRAR        só o que foi aplicado; parar antes das decisões do PC; menu 3-5 + 1
```

**É relevante** se muda estado, exige rolagem ou oráculo, estabelece fato
referenciável, consome tempo além de alguns minutos, envolve decisão de NPC
com consequência ou muda local, relação ou conhecimento. Ação de cor só
atualiza `scene.json` (pelo engine: um turno com `relevant: false`, sem
operações) e narra.

Procedimento completo: `gm/turn.md` e skill `rpg-turn`.

---

## 8. Conhecimento (KNOWLEDGE STATE)

Cada item: `belief`, `fact` (id em `world/facts.json`, se houver),
`accurate`, `source` (`witnessed | told | rumor | canon | deduced |
document | magic`), `via`, `learned` (dia e turno), `confidence`, `about`,
`secret`, `domain` (`world | earth`).

- **Testemunho:** o `apply` dá a cada testemunha de um evento um item
  `witnessed`.
- **Conversa:** A conta a B → item `told` com `via: A` (mentira =
  `accurate: false`).
- **Rumor:** `world/rumors.json` com alcance por data; o tick do mundo
  entrega aos `knowledge/_region_<loc>.json` quando a data chega
  (tempos em `rules/social.json`).
- **Background:** o que um personagem canônico já sabe (`canon`).

**O que um NPC sabe** = próprio ∪ regiões onde está (cadeia de `parent`) ∪
facções de que é membro (`python3 -m engine knows <c> <npc>`). O "mapa do
segredo" (SM §42-A) é `who-knows`. Conhecimento de domínio `earth` só pode
estar com o PC reencarnado.

---

## 9. Memória em camadas

| Camada | Arquivo | Escrita |
|---|---|---|
| **Imediata** | `scene.json` | a cada turno (local, presentes, situação, últimas trocas, **menu em aberto**) |
| **Episódica** | `memory/episodic/S<n>.md` | engine, uma linha por turno com IDs de evento |
| **Ledger** | `events/S<n>.json` | engine, append-only, imutável |
| **Persistente** | `memory/persistent.json` | engine, via turno (promessas, dívidas, feridas, mistérios, decisões; importância 1–10) |
| **Histórica** | `memory/chronicle.md` | engine, eventos de importância ≥ 6, inclusive fora de cena |
| **Sessão** | `memory/sessions/S<n>.md` | agente escreve o resumo; `session close` confere e grava `campaigns/<c>/RETOMAR.md` |

Recuperação sem embeddings: por id, local, tag e importância (grep e
comandos do engine). Retomada: cursor da mesa (`engine retomar`) → `recap` → fichas dos
presentes; o resto sob demanda. **Menu em aberto atravessa o chat**
(narutorpg 48-11): se o último menu não foi escolhido, a retomada serve o
**mesmo** menu, precedido de um parágrafo de "anteriormente".

**Reflexão** (Generative Agents): ao fechar sessão ou time skip, NPCs com
vínculo ganham uma reflexão no próprio agent state, derivada dos itens de
conhecimento deles.

---

## 10. Tempo e mundo vivo

- O tempo só avança jogando (`time.advance_minutes` no turno ou `time
  advance`). Fechar a sessão não faz o tempo passar.
- **Tick determinístico** (engine): eventos agendados vencidos disparam;
  relógios de facção e de fios avançam pela cadência e, cheios, viram evento
  de consequência; rumores chegam às regiões; troca de estação sinaliza o
  ciclo de domínio; NPCs com iniciativa vencida são **listados**.
- **Decisão do mundo** (agente, papéis World/NPC): o que os NPCs listados
  fazem fora de cena, o que o relógio cheio significa na ficção. Gravado
  como turno (`intent.type: world.tick`).
- **Mundo vivo:** a cada `config.npc_initiative_every_turns` turnos de cena,
  o GM roda a iniciativa de NPC (o engine conta `turns_since_npc_initiative`).
- **Time skip** (`/skip`): `time advance` em passos, com interrupções e os
  fluxos do SM §13.

---

## 11. Aleatoriedade auditável

Os dados nunca saem da cabeça do modelo:
1. `python3 -m engine roll|check` (padrão; `secrets.SystemRandom`).
2. `tools/roll 1d20+3` (POSIX sh + `/dev/urandom`, sem Python).
3. Pool `dice/pool.txt` (sem shell): consome-se a linha de `dice/cursor.json`.

Formato: `🎲 CON 1d20+6 = [14]+6 = 20 vs CD 15 → SUCESSO (margem 5)` e a
linha `⚙️` com a procedência (atributo e rank lidos da ficha X, CD da
tabela Y). Override manual aparece marcado (`⚠️ À MÃO`), nunca escondido.

**Graus:** ≥ 0 sucesso; < 0 falha; ≤ −10 falha crítica; o natural 20/1
desloca um grau, e o 20 é o único caminho do crítico (padrão d20). **Resolução por escala:** 2+ ranks
acima = sucesso automático, sem dado.

**Oráculo:** quando o estado não responde a uma pergunta factual, a
probabilidade é fixada antes (90/70/50/30/10), o d100 decide e a resposta
vira fato em `world/facts.json`. Entre inventar e pular tempo, pula-se o
tempo; entre inventar e perguntar, pergunta-se.

---

## 12. O mundo: projeto, obra e campanha

```
source/       os arquivos do autor (Sistema Mestre + lores) ── a AUTORIDADE
   ↓ registrados como
canon/        o mundo do projeto (camada project) + aportes da obra (camada obra)
              + lacunas marcadas (rpg_interpretation) ─── IMUTÁVEL em jogo
adaptation/   obra_original.json (o que a obra diz e este mundo NÃO — não importar),
              escolhas de mesa previstas pelo projeto, presets de campanha
   ↓ canon_ref / preset
campaigns/<id>/  a realidade ATUAL do save — o jogo pode mudar tudo isso
```

Camadas (`confidence`): `project` > `obra` > `rpg_interpretation`;
`rpg_created` não entra no cânone. O `canon lint` exige fonte compatível com
a camada e recusa texto que reintroduza o que o projeto removeu
(`blocked_patterns`). `canon/invariants.json` (MT-CAN-NN) é a lista fechada
de leis do mundo. PV, mana e atributos de personagens do topo são números
**do RPG**. Se o jogador mata uma figura do topo, a entidade da campanha
fica `status: dead` e o cânone continua descrevendo o mundo inicial.

**Engine × Sistema Mestre.** O SM foi escrito como projeto de mesa; aqui é
código. Os números e procedimentos do SM entram em `rules/*.json` (fonte
única), e onde o engine precisa de uma régua mais precisa (graus de
sucesso, oráculo, relógios), ela é declarada como `rpg_interpretation` com
nota — integrando o SM, nunca o substituindo em silêncio.

---

## 13. Personagens

```
canon/characters/*.json#<id>                  canon profile (imutável)
campaigns/<c>/entities/characters/<id>.json
   canon_ref · profile · stats · abilities · inventory · money · location
   conditions · injuries · titles · guild · training · status
campaigns/<c>/relationships/<id>.json          relações (direcionais)
campaigns/<c>/knowledge/<id>.json              conhecimento
campaigns/<c>/agent_state/<id>.json            objetivos, planos, intenções
```

---

## 14. Interface (o terminal)

Texto livre = ação do personagem. Comandos de mesa: `/novo`,
`/continuar [id]`, `/ficha`, `/inventario`, `/relacoes`, `/quests`,
`/fios`, `/diario`, `/skip <período> foco <x>`, `/rolar <expr>`, `/salvar`,
`/sair`, `/ooc <texto>`, `/retcon <o quê>` (`docs/player_guide.md`). A
interface não contém lógica: aciona skills, protocolos e o engine.

**Dois modos** (lição do narutorpg): **JOGO** (o agente é GM; não edita
regra nem cânone) e **DESENVOLVIMENTO** (o agente é engenheiro; não edita
estado de campanha). "Vamos continuar" é ambíguo: o cursor da mesa diz o modo
(um por mesa, para duas mesas nunca se sobrescreverem); com vários ou
nenhum, pergunta-se.

---

## 15. Salvamento, integridade e retomada

- O estado está sempre em disco; `/salvar` = `validate` + checkpoint em
  `campaign.json` + (opcional) commit git de campanha, separado de commit de
  desenvolvimento.
- Ordem de escrita: turno → estado → ledger/memória → `campaign.json`.
- Turno `proposed` encontrado na retomada: o GM o aplica ou o descarta
  (`status: discarded`); nunca o deixa pela metade.
- `validate` vermelho bloqueia a narração até ser corrigido.
- `/sair`: `session close` exige o resumo da sessão e grava o cursor da
  campanha (`campaigns/<c>/RETOMAR.md`); o Dev grava o seu em `dev/RETOMAR.md`;
  a persona, na pasta dela (`retomar --mode dev --persona demiurgus/naruto`).

---

## 16. Extensibilidade

- **Outro universo:** `universes/<novo>/` com `universe.json`, `rules/`,
  `policies/`, `canon/`, `adaptation/`. `engine/`, `gm/`, `agents/` e skills
  não mudam. A regra do engine sem mundo mora em `universes/_base/rules/`
  (Demiurgus T-017): todo universo a herda e o `rules/` dele só traz física,
  números e nomes (fusão por chave; a expansão declara `extends` e herda o pai).
  Cada chave de topo vive numa camada só.
- **O que só um universo liga** (Demiurgus leva B): o engine lê e, sem a chave,
  não faz nada. `universe.json#resource.label` (o nome do recurso; o campo é
  `stats.mana`) e `#attribute_aliases` (o papel do engine FOR/AGI/VIT/INT/SAB/CAR,
  mais CON, o da conjuração → o atributo do universo; todo universo declara os seis
  com o nome do mundo e o do D&D em `rules/attributes.json#roles`, que o Mestre acha
  por `engine rules sabedoria`, e o teste `SixRolesTest` cobra; P-14, 2026-12-30);
  `rules/magic.json#control`, `#depletion_bands`,
  `#stock`, `#transfer`, `#nature_wheel`, `#summon_contract`;
  `rules/combat.json#body_price`; `rules/origins.json#patron.native_allowed` e
  `#native_ceiling`; no cânone, `eras` (`canon get --year`) e `named_from`
  (`TERM_NOT_YET_NAMED`); o que só o Solo Leveling liga, em `engine/opt_in.py`. O grep de palavra de mundo no engine é teste
  (`tests/test_project.py#EngineWorldWordsTest`): o nome vem do universo.
- **Consulta entre mundos** (Demiurgus T-004): `canon get|search --universe <outro>
  --campaign <mesa>` lê o cânone de outro universo, marcado 🌐 e só leitura; o
  ponteiro de regra resolve no universo da mesa, nunca no outro. Chaves de regra que o engine lê estão listadas em
  `engine/README.md`.
- **Novo papel:** `agents/_template.md` + `agents/permissions.json` + ponto
  no protocolo + teste de limite.
- **Nova skill:** `.agents/skills/<nome>/SKILL.md` (`name`, `description`) + nome no AGENTS.md §15.
- **Adaptador futuro** (MCP, web): lê e escreve os mesmos JSON pelo mesmo
  engine; nunca vira verdade paralela.

---

## 17. Decisões e trade-offs

| Decisão | Rejeitado | Razão |
|---|---|---|
| JSON por entidade | YAML; banco de dados; JSON único | biblioteca padrão; legível; validável; contexto sob demanda (pedido do usuário + narutorpg) |
| Engine Python como escritor padrão | agente editando JSON à mão | o agente erra soma e esquece campo; escritor único valida (CCGM, RePoG, narutorpg) |
| Fallback manual documentado | exigir Python | jogar não pode depender de Python (pedido do usuário) |
| Engine sem semântica | engine que decide eventos/NPCs | "guardrails, not a second game engine" (RePoG); significado é do agente |
| Revisão + id de operação + atomicidade | gravação ingênua | escrita obsoleta e retentativa duplicada corrompem saves (RePoG, tabletop-dm) |
| Papéis executados pelo mesmo agente | processos separados | agnóstico; subagentes opcionais |
| Dados pelo engine/shell/pool | modelo "rola" | rolagem do modelo não é aleatória nem auditável |
| Oráculo com probabilidade prévia | GM decide lacunas | evita viés dramático; Justiça Absoluta |
| Ledger imutável | editar o passado | consequências permanentes; auditoria |
| Mundo do projeto em camadas + campanha | wiki como árbitro; editar o cânone conforme o jogo | o autor é a autoridade; a obra só soma; o jogo muda a campanha, não o mundo-base |
| Busca por id/tag/importância | RAG com embeddings | sem API obrigatória |
| AGENTS.md magro, com teste de tamanho | instrução gigante | núcleo carregado em toda cena custa atenção (CCGM, RePoG, narutorpg) |
