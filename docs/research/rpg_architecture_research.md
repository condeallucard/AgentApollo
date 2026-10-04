# Pesquisa — Arquitetura de RPGs persistentes e de RPGs com IA/agentes

> Fases 2–3. Referência de **design e engenharia**, não fonte de código nem de
> conteúdo. Nenhum código, texto de regra ou conteúdo protegido foi copiado:
> as mecânicas citadas aparecem descritas em termos gerais (mecânica de jogo
> não é objeto de direito autoral; texto e expressão são).
>
> **Restrição que guiou a leitura** (pedido do usuário durante a pesquisa): o
> jogo deve ser jogado **diretamente por um agente de IA no terminal**
> (Codex CLI, Claude Code ou equivalente), com o **workspace como jogo
> persistente**, sem um app obrigatório chamando uma API de LLM e sem
> dependência de um produto específico. Python é opcional.

---

## 1. Método e limites

- Buscas na web sobre sistemas de mesa (D&D 5e/SRD, Pathfinder 2e, GURPS,
  Blades in the Dark, Ironsworn, Mythic GME) e sobre projetos de RPG com
  LLM/agentes.
- Leitura direta dos READMEs de 4 repositórios no GitHub. Vários domínios
  ficaram bloqueados pelo proxy desta sessão (arxiv.org,
  developers.openai.com, glama.ai, fandom.com). Nesses casos usei apenas o
  resumo do buscador e marquei a informação como **não lida na fonte**.
- **RePoG**: as buscas na web não o encontraram. O endereço
  (`github.com/tritonsan/RePoG`) veio do `REFERENCIAS.md` do projeto irmão
  do usuário, `condeallucard/narutorpg`. Clonei e li o código (§3.9).
- **CodexGame**: continua **não encontrado** com esse nome. Analiso os
  equivalentes mais próximos: *codex-questforge* (Codex como GM) e *Codex
  Game Studio* / *Codex-Game-Studios* (Codex + AGENTS.md + skills).
- **Revisão 2** (depois de o usuário pedir JSON e indicar o narutorpg):
  clonados e lidos, em profundidade rasa (`--depth 1`), os repositórios
  `condeallucard/narutorpg`, `tritonsan/RePoG` (commit 2ed6077,
  2026-09-17), `Sstobo/Claude-Code-Game-Master` (dea9931, 2026-08-16),
  `216software/tabletop-dm` (57135ba, 2026-09-28) e `bunkerlab-net/vellum`
  (fc2f0c5, 2026-08-11). Os arquivos abertos estão citados em §3.9.

---

## 2. Sistemas de RPG de referência

### 2.1 D&D 5e (SRD 5.2.1, CC-BY-4.0)
- **Núcleo:** d20 + modificador de atributo (+ proficiência) contra uma
  Classe de Dificuldade. Escala de CD em degraus de 5 (5 muito fácil … 30
  quase impossível). Vantagem/desvantagem como 2d20.
- **Relevância:** o Sistema Mestre já é d20 (mod = (v−10)/2, CA, testes
  de morte, iniciativa). A escala de CD do SM §35 (8–30 por rank de ameaça)
  é compatível. Vantagem/desvantagem resolvem bem os "bônus" vagos do SM
  (antecedente, olhos mágicos, guias de monstro).
- **Não adotar:** XP, níveis de classe e *spell slots* — conflitam com o
  SM §36 (sem XP; progressão por treino e marcos) e com o SM §18 (pool de
  mana com sobrecarga).

### 2.2 Pathfinder 2e (Remaster, licença ORC)
- **Graus de sucesso:** passar a CD por 10 ou mais = sucesso crítico;
  errar por 10 ou mais = falha crítica; o natural 20/1 desloca um grau.
- **Relevância:** dá ao agente-GM uma régua objetiva de "quão bem" sem
  depender de julgamento narrativo, e casa com o "clash margem 5+" do SM §34.
  **Adotar** os 4 graus (com margem 10) na resolução de testes.

### 2.3 GURPS
- **Núcleo:** 3d6 com rolagem abaixo do alvo; *margem de sucesso*;
  criação por pontos; sistema **genérico** com "worldbooks" por cenário.
- **Relevância:** a lição principal é arquitetural — **núcleo universal +
  módulo de cenário**. É o que permite outro universo além de Mushoku
  Tensei. A margem de sucesso reforça a decisão de registrar a margem em
  toda rolagem.
- **Não adotar:** 3d6 roll-under trocaria toda a matemática d20 do SM.

### 2.4 Blades in the Dark — relógios de progresso e de facção
- Círculo dividido em 4/6/8 segmentos para obstáculos e projetos; cada
  facção tem um objetivo de longo prazo cujo relógio o GM avança no
  *downtime*, com ou sem os PCs envolvidos; ações dos PCs também mexem nos
  relógios.
- **Relevância direta:** o SM §38 pede "relógios de facção que avançam um
  passo por sessão/skip, com ou sem o PC olhando". **Adotar** relógios
  segmentados como a estrutura de dados de agendas de facção, fios
  narrativos e ameaças.

### 2.5 Ironsworn (CC BY-NC-SA 4.0)
- Votos (*vows*) com trilhas de progresso; oráculos para jogo solo.
- **Relevância:** jogo **solo com o próprio jogador como "mesa"**, que é o
  nosso caso. Trilhas de progresso servem para quests longas e viagens;
  oráculos tiram decisões do arbítrio do GM.
- **Cuidado:** a licença NC-SA impede reaproveitar o texto. Só a ideia
  geral é usada.

### 2.6 Mythic Game Master Emulator
- Perguntas de sim/não resolvidas por dado ponderado pela probabilidade;
  eventos aleatórios; listas de personagens e fios sorteadas; *chaos
  factor* que muda o ritmo.
- **Relevância:** é a peça que faltava para um **agente** ser GM honesto.
  Quando o estado não responde a uma pergunta ("o guarda está acordado?"),
  o agente não deve decidir pelo que for mais dramático: deve fazer uma
  **pergunta de oráculo** com probabilidade explícita e rolar.
  **Adotar** o oráculo de probabilidade e o sorteio de fios/NPCs para a
  iniciativa do mundo vivo.
- **Não adotar** o *chaos factor* como escalada automática: colide com a
  Justiça Absoluta (SM §35 — o mundo não escala contra o PC).

---

## 3. Projetos de RPG com IA / agentes

### 3.1 codex-questforge (Codex como GM) — o mais próximo do novo modelo
- O Codex atua como GM, árbitro de regras, memória da campanha e "mesa".
- Estado mecânico durável num `game-state.json` (PV, CA, inventário,
  condições, testes de morte, checkpoints); memória da campanha (pistas,
  NPCs, facções, locais, log de sessão, diário do jogador) em arquivos;
  uma **"espinha" só do GM** guarda segredos da campanha.
- `skills/` com orquestração do runtime; há `AGENTS.md`. Scripts existem
  (setup, criação, save), mas **não são necessários no jogo normal**.
- Save com integridade: compara linhagem, verifica a escrita relendo,
  **manifesto escrito por último** (atomicidade). Desde a 1.3.1, um
  `game-state.json` malformado **bloqueia** carregamento e persistência.
- Rolagens transparentes: atributo, modificador, CD, vantagem, dado
  natural, total e resultado.
- **Adotar:** agente como GM; skills no repositório; scripts opcionais;
  segredos do GM separados do que o jogador vê; save atômico com
  verificação; validação que bloqueia estado corrompido; formato
  transparente de rolagem.
- **Diferente aqui:** um JSON único por campanha não escala para mundo
  vivo com dezenas de NPCs (contexto grande e edições arriscadas). Usamos
  **um arquivo por entidade**.

### 3.2 open-tabletop-gm (agnóstico de LLM)
- Estado em **Markdown puro** (`state.md`, `world.md`, `npcs.md`,
  `session-log.md`, `characters/`), legível e editável por humanos.
- Separação clara entre `SKILL.md` (**ofício do GM, universal**) e
  `systems/<sistema>/system.md` (**regras do jogo**). O GM lê os dois no
  início da sessão.
- Grafo de relações com **âncoras de fonte literais em cada aresta**;
  consulta de "contexto da cena" traz só o relevante (bom para modelos
  pequenos e contexto curto).
- Toolchain Python para dados, iniciativa, PV, condições, calendário.
- Roteamento enxuto (~2.300 tokens) e carregamento sob demanda das partes
  do prompt.
- **Adotar:** ofício universal separado do módulo de universo; carregar
  sob demanda; âncora de fonte em cada fato de conhecimento/relação.
- **Diferente aqui:** Markdown solto é difícil de validar
  automaticamente. Usamos **JSON para estado** (estruturado e ainda
  legível) e Markdown para memória e narrativa.

### 3.3 Quest Forge (KurtVogel) — "o LLM nunca rola dados"
- Princípio: *o LLM nunca rola dados nem altera o estado autoritativo; o
  cliente faz isso*.
- Fluxo: prompt montado a partir do estado → narrativa + **bloco JSON de
  eventos** no fim → parser normaliza e valida evento a evento → dados
  rolados pelo cliente → *reducer* aplica as mudanças validadas.
- Memória em camadas: premissa (nunca podada), fatos do mundo e resumos,
  **"story memory" em cartões de callback (promessas, feridas,
  mistérios)**, RAG, ledger de transições de local, e um "escriba" que
  reflete por turno sobre NPCs e frentes.
- **Adotar:** o **registro de turno estruturado** (eventos e mudanças
  separados da prosa) e os cartões de callback na memória persistente.
- **Diferente aqui:** não há cliente separado. O próprio agente faz o
  papel de *reducer*, sob protocolo e com validador opcional; os dados vêm
  de uma ferramenta de shell ou de um pool pré-rolado, nunca da "cabeça"
  do modelo.

### 3.4 RPG_Agent (Sonael, PT-BR)
- Estado do jogo **fora da conversa**, como dado estruturado persistente
  (personagens, locais, combate, flags, relógio, quests, lojas).
- "A IA altera o ambiente exclusivamente via ferramentas; não pode mudar
  um número só narrando."
- **Laço de verificação:** detecta narrativa que contradiz a mecânica
  ("o goblin morreu" sem rolagem de ataque; PV mudado sem chamada) e força
  correção, com no máximo uma correção por turno para não duplicar dano.
- **Adotar:** a regra "nenhuma mudança narrada sem operação de estado" e
  uma checagem de consistência pós-turno (no validador e no protocolo).
- **Diferente aqui:** usa Supabase/Postgres e chamadas de API. Banco de
  dados não é legível nem editável pelo agente sem ferramentas extras;
  descartado.

### 3.5 Generative Agents (Park et al., 2023)
- Arquitetura em três partes: **fluxo de memória** (registro em linguagem
  natural das experiências do agente, recuperado por recência,
  importância e relevância), **reflexão** (síntese periódica em
  inferências de mais alto nível) e **planejamento** (planos que se
  decompõem em ações). Resultado emergente famoso: a festa de Dia dos
  Namorados que se espalhou entre 25 agentes a partir de uma única
  intenção. *(Paper no arXiv; li apenas resumos, o arXiv estava
  bloqueado.)*
- **Adotar:** memória por NPC com **importância 1–10**; reflexões
  gravadas no fim de sessão/skip; planos no AGENT STATE; propagação de
  informação entre NPCs **apenas por canais modelados** (testemunha,
  conversa, rumor) — exatamente o KNOWLEDGE STATE pedido.
- **Diferente aqui:** recuperação por embeddings exige API. Usamos
  recuperação por **tags, entidade, local e importância**, que um agente
  faz com busca em arquivos (grep).

### 3.6 Motores de mundo via MCP (Alethea World History Engine, Game World Sandbox MCP, RPG-MCP)
- Grafos de entidades (facções, personagens, locais) e relações mantidos
  por um servidor; RPG-MCP se apresenta como "backend com regras impostas
  em que o GM não consegue trapacear". *(Só resumos do buscador; o domínio
  estava bloqueado.)*
- **Útil como ideia:** grafo de entidades e relações com regras impostas.
- **Inadequado como base:** um servidor MCP obrigatório cria dependência
  de ferramenta e processo extra. Aqui os arquivos são a verdade; um MCP
  pode existir no futuro como **adaptador opcional** sobre os mesmos
  arquivos.

### 3.7 Codex Game Studio / Codex-Game-Studios / Claude Code Game Studios
- Estúdios de desenvolvimento de jogos com agentes: `AGENTS.md` como
  porta de entrada, dezenas de papéis e ações reutilizáveis em
  `.agents/skills/*/SKILL.md`; o fork Codex mantém os ativos `.claude/`
  como fonte e acrescenta uma **camada adaptadora** para o Codex.
- **Adotar:** um único conjunto de skills servindo a mais de um agente
  por meio de adaptadores finos.

### 3.8 Padrões abertos que garantem o agnosticismo
- **AGENTS.md:** lançado pela OpenAI em 2025 e transferido para a Agentic
  AI Foundation (Linux Foundation) no fim de 2025. É o "README para
  agentes", lido por Codex, Cursor e outros. O Claude Code lê `CLAUDE.md`,
  e por isso o `CLAUDE.md` daqui é só um redirecionamento.
- **Agent Skills (SKILL.md):** formato aberto de skill (pasta com
  `SKILL.md` contendo `name` e `description` no frontmatter), com
  *progressive disclosure* (o agente vê nome e descrição e só carrega o
  corpo quando precisa). O Codex descobre skills em `.agents/skills/` (no
  diretório de trabalho e na raiz do repo); o Claude Code, em
  `.claude/skills/`.
- **Decisão:** as skills ficam em `.agents/skills/` (fonte única);
  `.claude/skills` é um link simbólico para ela; `AGENTS.md` lista todas,
  para que agentes sem descoberta automática as encontrem pelo índice.

### 3.9 Lidos no código (revisão 2)

**`condeallucard/narutorpg`** — projeto do usuário, mesma tese em outro
universo, "ainda com muita coisa errada" segundo ele, mas o melhor norte
disponível. Abertos: `AGENTS.md` (187 linhas), `CLAUDE.md` (`@AGENTS.md`),
`dev/ARQUITETURA.md`, `REFERENCIAS.md`, `state/SAVE-SCHEMA.md`,
`skills/jogar/SKILL.md`, `dev/LICOES.md`, `_TEMPLATE/save/estado/*.json`,
lista de funções de `engine/mesa.py`.
- O que adotei: **modo JOGO × modo DESENVOLVIMENTO** descoberto antes de
  agir; `RETOMAR.md` como cursor do `/fechar`; **estado em JSON escrito
  só por comandos Python** ("o JSON nunca se edita à mão"); "você não rola,
  você invoca" (o dado lê a ficha e a CD sai de tabela nomeada, com linha
  de procedência ⚙️); **menu em aberto que atravessa o chat** (48-11);
  sessão só por declaração do jogador; **invariantes de cânone com id**
  (`CAN-NN` → aqui `MT-CAN-NN`); achados de engenharia em jogo descem para
  arquivo na mesma resposta (L-17); toda checagem nasce provada nos dois
  sentidos (L-08); teste que escreve isola a raiz lida **na chamada**
  (L-18); tabelas não se duplicam em Python (lição C do E-9).
- O que evitei: corpus de regra em prosa muito acima do estado de máquina
  (o próprio `REFERENCIAS.md` reconhece que "regra que o modelo tem de
  lembrar é o que quebrou"); números de seção como chave primária
  espalhada (aqui as chaves são ids de dado).

**`tritonsan/RePoG`** (Apache-2.0; Codex-first, Claude por ponte de 8
linhas). Abertos: `AGENTS.md` (196 linhas), `campaign/mechanics_state.json`,
assinaturas de `tools/rpg_state.py`, `tools/world_pulse.py`, árvore de
`tools/`, `workflows/` e `tests/`.
- "O modelo interpreta intenção, interpreta personagens, resolve sentido e
  narra. Helpers determinísticos validam e aplicam mudanças **limitadas**;
  helpers não viram um segundo motor narrativo" (sem extrair intenção,
  inventar eventos, decidir motivo de NPC ou narrar).
- Mudança durável = **uma transação** (`commit-durable`) com
  `expected_revision`, `operation_id` estável, mutações exatas e
  checkpoint; "nunca corrigir à mão um subconjunto"; esperar a persistência
  antes de narrar; em falha, não narrar o resultado.
- "Teste da perda no reinício": se um fato novo se perderia num reinício,
  persistir antes de apresentá-lo.
- "Nada roda com o workspace fechado"; só reage quem pôde perceber; NPCs
  com motivos, rotinas e conhecimento próprios; turnos comuns em série,
  com um agente só; subagentes só fazem propostas somente leitura.
- `world_pulse.py`: envelope determinístico de incerteza (advance,
  setback, opportunity, complication, stasis) para atualizar o mundo sob
  demanda.
- **Adotado:** revisão + id de operação + atomicidade; engine sem
  semântica; persistir antes de narrar; percepção limita reação.

**`Sstobo/Claude-Code-Game-Master`.** Abertos:
`docs/conventions/persist-before-narrate.md`,
`docs/conventions/tool-wrapper-contract.md`, árvore de `lib/` e `.claude/`.
- Estado 100% JSON por campanha, escrito só por `tools/gm-*.sh → lib/*.py`;
  envelope `--json`; "persist before narrate"; a própria documentação
  admite que o hook de auditoria é **consultivo** (nada bloqueia um persist
  esquecido).
- Lição de isolamento: um gerenciador que lia o caminho padrão cru escreveu
  campanhas inteiras no estado vivo durante testes. A raiz precisa ser
  resolvida na chamada e sobreposta por variável de ambiente.
- **Adotado:** envelope JSON, variável de isolamento (`RPG_ROOT`), escritor
  único. **Melhorado:** aqui o `apply` bloqueia de fato (o estado só muda se
  a validação passar).

**`216software/tabletop-dm`** (Claude, ChatGPT e Codex como plugin). Árvore:
`skills/tabletop-dm/SKILL.md`, `reference/*.md` sob demanda,
`data/*.json`, um CLI `scripts/dm.py → dmlib/` (incluindo
`io_campaign.py` e `party_ops.py`), testes com dado roteirizado.
- `party.json` é a verdade; escrita atômica com lock; id de encontro para
  que uma retentativa não pague XP duas vezes.
- **Adotado:** dados de regra em JSON separados do código; escrita atômica;
  testes com dado controlado.

**`bunkerlab-net/vellum`.** Árvore: `AGENTS.md`, `.agents/skills/<op>/
SKILL.md` (campaign-creation, session-start, session-end, combat, quest…),
`scripts/roll.ts`, `server/agents/{claude,codex,opencode}.ts`.
- Operação como skill no padrão aberto; um adaptador por agente;
  `campaigns/<slug>/` com split por arquivo.
- **Adotado:** `.agents/skills/` como fonte única. **Não adotado:**
  depender de o modelo "saber 5e" — aqui a regra é própria e mora em
  arquivo.

---

## 4. Matriz comparativa por tema

| Tema | O que os projetos fazem | Decisão para este projeto |
|---|---|---|
| **Estado persistente** | JSON único (Questforge), Markdown (open-tabletop-gm), banco de dados (RPG_Agent, Quest Forge/Firebase), JSON por campanha escrito por CLI (CCGM, tabletop-dm, narutorpg, RePoG) | **JSON, um arquivo por entidade**, em `campaigns/<id>/`, escrito pelo engine Python (biblioteca padrão), com fallback manual documentado. *A revisão 1 usava YAML; mudou para JSON a pedido do usuário e alinhado ao narutorpg* |
| **Memória** | Logs de sessão; cartões de callback; RAG; fluxo de memória com importância | **Camadas:** imediata (cena), episódica (por sessão), persistente (fatos e callbacks com importância), crônica histórica e resumos de sessão. Sem embeddings |
| **NPCs** | Turnos de NPC sem LLM (RPG_Agent); agentes com plano e reflexão (Park) | Ficha canônica + estado de runtime + **AGENT STATE** separado (objetivos, plano, intenção); iniciativa a cada 2–3 turnos (SM §38) |
| **Conhecimento individual** | Grafo com âncoras de fonte (open-tabletop-gm); propagação por conversa (Park) | `knowledge/<entidade>.json`: cada fato com fonte (testemunhou/ouviu/canon/rumor), data e confiança. NPC só age com o que sabe |
| **Relações** | Grafo tipado | Arestas direcionais (A→B ≠ B→A) com vínculo 0–5 (SM §32), atitude e histórico |
| **Facções** | Relógios de facção (Blades); "faction pressure" (Questforge) | Facção = entidade com agenda e **relógios segmentados**; só age se estiver no mapa político (SM §30) |
| **Quests** | Votos com trilha (Ironsworn); flags (RPG_Agent) | `quests/<id>.json` com objetivos, trilha de progresso, prazo, consequências de falha/abandono; quests da guilda com rank |
| **Combate** | Toolchain para iniciativa, PV e condições; d20 | d20 do SM §34 + adaptações da auditoria; estado de combate em `world/encounter.json` enquanto dura |
| **Progressão** | XP (D&D) vs marcos | **Sem XP** (SM §36): horas de treino + marcos + tutor |
| **Regras** | Módulo de sistema separado do ofício do GM | `engine/` universal + `universes/<u>/rules/` em JSON |
| **Aleatoriedade** | Dados transparentes; cripto no cliente; oráculos (Mythic) | Dados **fora do modelo**: `tools/roll` (shell) → `tools/rpg.py roll` → pool pré-rolado. Toda rolagem é registrada. Oráculo para perguntas sem resposta no estado |
| **Consequências** | "Consequências permanentes" (SM §1); flags | Eventos imutáveis num ledger; estado derivado; correção só por evento compensatório (*retcon* explícito) |
| **Salvamento** | Manifesto por último; readback; bloqueio se malformado | Estado sempre em disco (salvar = consistência + checkpoint); `campaign.json` atualizado por último; validador bloqueia estado inválido |
| **Recuperação** | Load lê tudo e repassa ao LLM | Protocolo de retomada lê **um índice** (`RETOMAR.md` + `campaign.json` + `scene.json` + resumo da última sessão) e carrega o resto sob demanda |
| **Narrativa vs estado** | Bloco JSON separado da prosa (Quest Forge); ferramenta obrigatória para mudar números (RPG_Agent) | **Registro de turno** (`turns/T*.json`): intenção, consultas, rolagens, resolução, mudanças, conhecimento, memória e só então a narrativa |
| **Uso de agentes** | Um LLM com ferramentas; papéis de estúdio | Um agente de terminal executa **papéis** (GM/Orquestrador, Mundo, NPC, Regras, Narrador) em sequência; ferramentas com subagentes podem delegar |
| **Codex / terminal** | Questforge roda no Codex; skills + AGENTS.md | Workspace jogável por **qualquer** agente de terminal; nada específico de produto |

---

## 5. Ideias úteis e inadequadas

### Úteis (adotadas)
1. **O workspace é o jogo** (Questforge, open-tabletop-gm): estado e memória
   em arquivos versionáveis.
2. **Registro de turno estruturado** separado da prosa (Quest Forge).
3. **Nenhuma mudança narrada sem operação de estado** + checagem de
   consistência (RPG_Agent).
4. **Dados fora do modelo** e transparentes (Questforge, Quest Forge).
5. **Oráculo de probabilidade** para lacunas do estado (Mythic): o agente
   não decide pelo mais dramático.
6. **Relógios segmentados** para facções, ameaças e fios (Blades).
7. **Trilhas de progresso** para quests e viagens longas (Ironsworn).
8. **Graus de sucesso** com margem 10 (PF2e) e margem registrada (GURPS).
9. **Memória com importância, reflexão e planos** (Park et al.).
10. **Âncora de fonte em cada fato** de conhecimento e relação
    (open-tabletop-gm).
11. **Ofício universal separado do módulo de universo** (open-tabletop-gm,
    GURPS).
12. **Segredos só do GM** separados da visão do jogador (Questforge).
13. **Integridade do save:** escrita final do índice e validação que
    bloqueia estado corrompido (Questforge).
14. **Skills em formato aberto + AGENTS.md + adaptadores finos**
    (Codex/Claude Game Studios, padrão Agent Skills).
15. **Carregamento sob demanda** para caber em contextos pequenos
    (open-tabletop-gm).

### Inadequadas (descartadas) e por quê
| Ideia | Por que não |
|---|---|
| App próprio que chama API de LLM | Proibido pelo requisito: o agente de terminal é o jogo |
| Banco de dados (SQLite, Postgres, Supabase, Firebase) como verdade | O agente não lê nem edita sem ferramenta extra; perde o agnosticismo e a legibilidade |
| RAG com embeddings obrigatório | Exige API ou modelo externo; troca-se por busca em arquivos com tags e importância |
| Servidor MCP obrigatório | Dependência de processo e de ferramenta; no máximo, adaptador futuro opcional |
| XP, níveis de classe, *spell slots* (D&D) | Contradizem o SM §36 e o SM §18 |
| 3d6 roll-under (GURPS) | Reescreveria toda a matemática d20 do SM |
| *Chaos factor* como escalada (Mythic) | Viola a Justiça Absoluta (SM §35) |
| JSON único com o mundo inteiro | Contexto grande, edições arriscadas, conflitos; um arquivo por entidade é melhor |
| Imagens, 360° e áudio (Questforge) | Fora do escopo do terminal; podem ser extensão futura |
| Texto de regra de terceiros (SRD, Ironsworn) | Desnecessário e, no caso NC-SA, incompatível; usamos só ideias gerais |

---

## 6. Conclusões que alimentam a arquitetura

1. **Fonte da verdade = arquivos do workspace.** A conversa é descartável.
   Qualquer agente compatível retoma a campanha a partir dos arquivos.
2. **O agente de terminal é o GM.** Ele executa um **protocolo de turno**
   fixo: interpretar → consultar → resolver → atualizar estado → registrar
   memória → narrar.
3. **Papéis, não processos.** Orquestrador, Mundo, NPC, Regras e Narrador
   são contratos em `agents/`; o mesmo agente os executa em sequência, ou
   delega a subagentes quando a ferramenta suportar. Os contratos limitam
   o que cada papel pode ler e escrever.
4. **Cinco camadas em pastas diferentes:** `world/` + `entities/` (WORLD),
   `knowledge/` (KNOWLEDGE), `memory/` + `events/` (MEMORY),
   `agent_state/` (AGENT STATE) e `turns/*.narrative` (NARRATIVE, saída e
   nunca entrada de verdade).
5. **Aleatoriedade auditável fora do modelo**, com três níveis de
   ferramenta e registro obrigatório da fonte de cada rolagem.
6. **JSON + Python como engine:** o engine (`engine/`, biblioteca padrão)
   é o escritor padrão do estado: valida invariantes, aplica turnos
   atomicamente com revisão e id de operação, rola dados lendo a ficha e
   avança o tempo. Jogar sem Python continua possível pelo fallback
   manual; testar o projeto exige Python.
7. **Núcleo universal + módulo de universo:** `engine/` não sabe o que é
   Mushoku Tensei; `universes/mushoku_tensei/` traz regras, cânone,
   adaptação e política de narração.
8. **Cânone imutável, campanha divergente:** `canon/` nunca é editado
   durante o jogo; a campanha referencia o cânone e registra divergências.

---

## 7. Fontes

Sistemas de mesa
- [SRD5 — Using Ability Scores / Checks (dnd-wiki)](https://dnd-wiki.org/wiki/SRD5:Check)
- [5thsrd.org — Ability checks](https://5thsrd.org/rules/abilities/ability_checks/)
- [Paizo — Critical Hits and Critical Failures](https://paizo.com/blog/critical-hits-and-critical-failures)
- [Roll20 Compendium — PF2 Checks](https://roll20.net/compendium/pf2/Rules:Checks)
- [GURPS Wiki — Success Roll](https://gurps.fandom.com/wiki/Success_Roll)
- [Roll20 Compendium — Blades in the Dark: Progress clocks](https://roll20.net/compendium/BITD/Rules:Progress%20clocks)
- [Ironsworn — Wikipedia](https://en.wikipedia.org/wiki/Ironsworn)
- [Mythic Game Master Emulator 2e — Word Mill Games](https://www.wordmillgames.com/page/mythic-gme.html)

RPG com IA / agentes
- [adrianmelic/codex-questforge](https://github.com/adrianmelic/codex-questforge)
- [Bobby-Gray/open-tabletop-gm](https://github.com/Bobby-Gray/open-tabletop-gm)
- [KurtVogel/Quest-Forge](https://github.com/KurtVogel/Quest-Forge)
- [Sonael/RPG_Agent](https://github.com/Sonael/RPG_Agent)
- [Generative Agents (Park et al., 2023) — arXiv 2304.03442](https://arxiv.org/pdf/2304.03442v1) *(acesso bloqueado; só resumos)*
- [Codified Finite-state Machines for Role-playing — arXiv 2602.05905](https://arxiv.org/pdf/2602.05905) *(acesso bloqueado; não analisado)*
- [A Text-to-Game Engine for UGC-Based Role-Playing Games — arXiv 2407.08195](https://arxiv.org/pdf/2407.08195) *(acesso bloqueado; não analisado)*
- [Alethea World History Engine (MCP)](https://glama.ai/mcp/servers/@Watashicuvu/world-history-engine) *(só resumo)*
- [Game World Sandbox MCP](https://glama.ai/mcp/servers/@ECNU3D/game-sandbox-mcp) *(só resumo)*
- [RPG-MCP](https://glama.ai/mcp/servers/@Mnehmos/rpg-mcp/blob/ea933ed6a4b58565dd0d6f34b777961f0509410e/README.md) *(só resumo)*
- [tibs245/mygamemaster](https://awesome.ecosyste.ms/projects/github.com%2Ftibs245%2Fmygamemaster) *(só resumo)*
- [merlinhu1/codex-game-studio](https://github.com/merlinhu1/codex-game-studio)
- [pa4uslf/Codex-Game-Studios](https://github.com/pa4uslf/Codex-Game-Studios/blob/main/README.md)

Lidos no código (revisão 2)
- [condeallucard/narutorpg](https://github.com/condeallucard/narutorpg)
- [tritonsan/RePoG](https://github.com/tritonsan/RePoG)
- [Sstobo/Claude-Code-Game-Master](https://github.com/Sstobo/Claude-Code-Game-Master)
- [216software/tabletop-dm](https://github.com/216software/tabletop-dm)
- [bunkerlab-net/vellum](https://github.com/bunkerlab-net/vellum)

Padrões de agentes
- [Agent instruction files: AGENTS.md, CLAUDE.md and cross-tool portability](https://codex.danielvaughan.com/2026/05/27/agent-instruction-files-agents-md-claude-md-cross-tool-portability-codex-cli/)
- [The Agent Skills open standard: portable SKILL.md files](https://codex.danielvaughan.com/2026/05/05/agent-skills-open-standard-portable-skills-codex-cli-cross-agent/)
- [Codex — Agent Skills](https://developers.openai.com/codex/skills) *(só resumo)*

Cânone (verificação pontual)
- [Mushoku Tensei Wiki — Seven Great Powers](https://mushokutensei.fandom.com/wiki/Seven_Great_Powers) *(só resumo; usado para a ordem das Sete Potências, confiança `secondary`)*
