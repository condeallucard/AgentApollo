# Caminho do GM até a regra — auditoria medida (2026-10-28)

> Pedido do autor: "melhorar o caminho do GM para acessar as regras e evitar que o Demiurgus e o GM do Claude se
> percam; um caminho melhor, facilitado e modulado para as regras e os arquivos da campanha; serve também para a
> demo_roa". A prosa fica fora (é da sessão Designer). Scripts da medição: `dev/playtest/caminho_do_gm/`.

## 1. Fontes e método

- **Chat SESSÃO (klein_caelwyn, Claude Code):** os 13 transcripts com título SESSÃO
  (`~/.claude/projects/<projeto>/*.jsonl`, 2026-10-04 → 10-22), sem repetir a chamada que um chat retomado herda
  (dedup por `tool_use_id`). Unidade: mensagem do jogador que terminou com um `apply` aceito (**186 turnos jogados**).
  Cada chamada de ferramenta foi classificada: leitura ou busca de regra (`universes/*/rules|policies`, `gm/`,
  `agents/`, skills, `docs/`, `engine/`), leitura ou busca de estado (`campaigns/`), `--help`, comando do engine.
- **Grok Bot (dante_silverhawk):** `origin/mestre-grokbot` até `149d267`: `dev/achados_grokbot.md`,
  `hosts/grokbot/DEMIURGUS.md`, `campaigns/dante_silverhawk/memory/narration_dna.md` e os registros
  `docs/research/grokbot_*.md`. Não há transcript do Grok; contam os achados com turno.
- **Dev:** `dev/achados_feitos.md` (os resolvidos com "a regra já existia").
- **Ponteiros:** todo `arquivo §N`, `arquivo.json#chave` e `arquivo.py#nome` em `AGENTS.md`, `gm/`, `agents/`,
  skills, `universes/*/policies`, `universes/*/rules/*.json`, mensagens do `engine/`, `engine/README.md`,
  `docs/state_format.md`, `docs/player_guide.md`, o DEMIURGUS e os DNA das mesas.
- **Busca por assunto:** protótipo de busca por palavras (BM25 sobre 1 001 blocos de regra e seções de doc), medido
  em 15 perguntas tiradas dos casos reais.

## 2. Onde os GMs se perdem (números)

### 2.1 Claude (SESSÃO, 186 turnos jogados)

| Medida | Total | Por turno |
|---|---|---|
| turnos que leram um arquivo de regra | 112 (60%) | — |
| turnos que buscaram regra (`grep`/`Grep`) | 91 (49%) | — |
| leitura de regra JSON por `python3 -c "json.load(...)"` (não há comando que mostre um bloco) | **156** | 0,84 |
| leitura de `engine/*.py` ou `docs/state_format.md` em jogo | **88** | 0,47 |
| … logo depois de um código do engine (`❌/⚠️ [CÓDIGO]`) | 30 | — |
| `--help` de comando do engine | 62 | 0,33 |
| erro de uso do CLI (sem `--help`) | 16 | — |
| `apply` recusado | 57 de 290 (20%) | — |
| leitura ou busca no estado da campanha | 703 chamadas | 3,8 |
| … `grep` por palavra × por id (`npc_`, `loc_`, `K`, `E`) | 320 × 49 | — |
| … `turns/T*.json` lidos (a narração antiga como fonte) | 192 | 1,0 |

Saltos de regra por turno (leituras + buscas): 0 → 68 turnos · 1 → 47 · 2 → 23 · 3 → 18 · 4 → 8 · 5 → 9 · 6+ → 13.
Depois do montador (`turn add`, 18/10; só 16 turnos jogados): 1,12 leituras de regra, 0,44 `json.load`, 0,31
`--help`, 0,19 leituras de código-fonte por turno e nenhum `apply` recusado. Melhorou; não zerou.

Códigos que mandaram o GM ao código-fonte ou ao `docs/state_format.md`: `SCHEMA` 13, `UNKNOWN_ITEM` 7,
`ORACLE_HAS_FACTS` 5, `AC_UNSOURCED` 4, `BOND_JUMP` 4, `PERMISSION` 4, `POST_STATE_INVALID` 3, `ECHO_MISSING` 3,
`REWARD_DUE` 3, `GUILD_PROMOTION` 2, `TURN_NOT_PROPOSED` 2. Blocos mais puxados à mão: `checks` (forms, skills,
degrees, social_dc), `progression`, `combat`, `magic`, `attributes`, `origins` (patron, heritage), `social#victory_echo`,
`guild#promotion`, `economy#income_sources`.

### 2.2 Casos com turno: "a regra existia, o GM não achou ou não usou"

| Mesa · turno | O que existia | Por que não achou | Causa |
|---|---|---|---|
| dante T000218–T000224 | `origins.json#origins.heritage.anchor` (poder herdado no maior rank) | nenhum arquivo de entrada cita `heranca`; achado aberto e fechado como "erro do GM, não procurei" | rota |
| dante T000210 | `checks.json#forms.social_vs_sheet` (NPC engana o PC: Enganação × Intuição) | só no JSON; a leva 47 pôs uma linha no `rpg-npc-act` | rota |
| dante T000214 | (não existia) duelo de figurantes; hoje `checks.json#contests.extras` | nenhum arquivo de entrada cita `contests.extras` | rota (para o próximo) |
| dante T000210 | o verbo `travel` | a mensagem do `SCENE_LOCATION_MISMATCH` mandava `set location` | mensagem |
| dante T000211 | rolagem no ponto (`policies/narration.md` §6) | a ordem de retomada do perfil apontava `gm/estilo_mesa.md`, fundido no DNA na leva 42 | ponteiro quebrado |
| dante (DNA, t284) | menu sai do estado: `policies/narration.md` §6 item 4 | o DNA aponta `gm/narration_review.md` §8, que não existe | ponteiro quebrado |
| dante T000201 | `retract` (já usado no T000170 e T000194) | nada lembrava na hora; hoje `AMEND_KNOWLEDGE` | rota |
| dante T000031 | `event … --public` | a mensagem do `SUMMARY_MAY_LEAK` não ensinava | mensagem |
| dante leva 43 | 🧭/📍 no topo e a ordem do `rpg-resume` | o Grok propôs o que já existia | rota |
| dante sessão 0, T000010, T000014–17, T000153–59 | CAR com aparência, `BLESSING_STAGE`, reflexão por append, os dois caminhos de correção | regra existia; o GM não chegou nela | rota |
| dante t269 | — | o próprio Demiurgus gravou "procurar com `rg` em rules/, policies/, engine/ antes de afirmar" | sem ferramenta |
| klein T000190–T000192 | ficha e SM §39 erro 32 (Infinito ligado) | nada punha na frente do GM ao montar o menu; virou a régua 📏 | rota |
| klein T000093 | "sem resistência, sem dado" (`gm/dice_and_oracle.md`) | nada no `check` obrigava; virou `CHECK_UNASKED` | cumprimento |
| klein T000051 | `schedule +0|+1 --at` | não estava no `rpg-turn`; virou linha lá | rota |
| klein T000004 | `profile.aliases` | — | rota |
| klein T000029 | dano na escala certa, prosa pelo FOR | virou a régua 📏 | cumprimento |
| dante arco T000099–T000208 | `gm_conduct.md` §3 e §7 | o GM leu e não cumpriu | cumprimento |

Contagem: **17 casos**; causa **rota** (a regra existe e nenhum caminho leva a ela no momento) em 10, **mensagem**
do engine em 2, **ponteiro quebrado** em 2, **cumprimento** (achou e não cumpriu) em 3. Rota, mensagem e ponteiro
(14 de 17) são problema de caminho; cumprimento é outro remédio (trava no engine), fora deste pedido.

### 2.3 Ponteiros

- **619 ponteiros** (101 `§`, 518 `#`, 26 para arquivo de estado). **4 quebrados:**
  - `rules/origins.json#patron.visibility` em 3 mensagens do engine (`engine/apply.py` ×2 no `PATRON_REVEAL`,
    `engine/sm_rules.py` na 🌌 do `turn new`): a chave é `patron.dials.visibility`;
  - `gm/narration_review.md` §8 no DNA da dante (o arquivo tem §1–§3; a regra está em `policies/narration.md` §6 item 4).
- Nenhum teste confere ponteiro; o `test_cited_engine_codes_exist` só confere códigos.

### 2.4 Mensagens do engine

- ~307 códigos distintos emitidos; **~175 (57%)** têm, em alguma mensagem, um ponteiro (`.json#`, `.md`, `§`) ou o
  comando certo; ~132 não.
- ~319 códigos no código; **195 (61%)** são explicados em algum doc de regra (o próprio doc cita o código entre
  crases). Dos 34 que apareceram em recusa no SESSÃO, 26 estão citados num doc: a explicação existia e não chegou junto.

### 2.5 Rotas do turno (o que o GM lê toda vez)

| Peça | Bytes | Leva à regra do assunto? |
|---|---|---|
| `AGENTS.md` (sempre carregado) | 15 350 | comandos; não as regras |
| skill `rpg-turn` | 5 415 | check, CD, cast, train, eco, recompensa |
| `gm/turn.md` | 5 580 | "Regras: `universes/<u>/rules/*.json` do assunto" (o GM procura) |
| `turn new` (klein / demo) | 6 134 / 1 470 | régua, NPCs, patrono, 🎁; nenhuma regra do tipo da ação |
| `recap` (klein / demo) | 22 238 / 3 313 | inclui o DNA (9 578 / 1 127) |
| Grok: `DEMIURGUS.md` + DNA | 8 288 + 7 253 | aponta o projeto; "regra só sob demanda" |

Saltos até a regra, medidos à mão: rolagem no ponto = 2 (`rpg-turn` §7 → `narration.md` §6); NPC engana o PC = 3
(`AGENTS` → `rpg-npc-act` → `checks.json#forms`), antes da leva 47 nenhum; poder herdado, duelo de figurantes,
mesada e rotina de treino = **nenhuma rota** (só `grep` no JSON de 211 KB, 20 arquivos, 237 blocos).

### 2.6 Busca por palavras não basta

Protótipo BM25 (sem índice escrito): **7 de 15** perguntas reais com o bloco certo no top 5 (herança, mesada,
viagem, eco, recompensa, crítico, preço sim; "NPC engana o PC", "duelo de figurantes", "rotina de treino",
"rolagem no ponto", "menu sem gancho", "cura", "patrono visível", "NPC age sozinho" não). Busca exata (por código ou
por `arquivo#chave`) acerta sempre. Literatura: a Anthropic recomenda contexto sob demanda (caminho e busca) em vez
de carregar tudo; o IFScale e o context rot (`revisao_projeto.md` §3) dizem que somar instrução derruba o cumprimento.

## 3. Diagnóstico

1. **Falta comando para ler a regra.** 156 `json.load` à mão e 88 leituras de código-fonte em 186 turnos: o GM
   escreve Python para ler a própria regra, e quando o engine recusa, vai ao código para saber o porquê.
2. **A explicação existe e não chega com a recusa.** 26 de 34 códigos de recusa estão explicados num doc, mas a
   mensagem não diz qual.
3. **Regra nova entra no JSON sem rota.** Herança, figurantes, mesada, rotina: o GM só acha se já souber o nome.
4. **Ponteiro apodrece sem teste**, inclusive em arquivo de mesa e de host (DNA, perfil do Grok).
5. **Memória pela narração:** o GM relê `turns/` por palavra (320 buscas) mais que o ledger por id (49).

## 4. Desenhos comparados (proposta ao autor)

Ver §5 (decisão). Resumo dos quatro:

| Desenho | Ataca | Custo | Risco |
|---|---|---|---|
| **A. O engine leva à regra:** `engine rules <arquivo#chave \| CÓDIGO \| assunto>`; todo ❌ ganha "📚" com o doc que explica o código (achado sozinho, sem tabela); teste de ponteiro; aviso de ponteiro quebrado no `validate` (DNA, `gm/` da mesa) | 1, 2, 4 (e 3 pelo índice abaixo) | 1 módulo novo, `cli.py`, `validate.py`; ~0 B de regra | quase nenhum; nada da leva 48 |
| **A + índice de situações como dado** (`universes/<u>/rules/index.json`: "situação em palavras do GM → ponteiro"), lido só pelo `engine rules`, nunca carregado | 3 | ~2 KB de dado fora do orçamento; cada achado "regra existia" vira uma linha do índice, não um parágrafo | o índice também apodrece (o teste de ponteiro cobre) |
| B. Índice por situação em Markdown (`gm/indice.md`) que o GM lê | 3 | ~4 KB de regra lida: sobe o teto (179 898 / 179 900) ou corta regra | mais um arquivo para lembrar de abrir (IFScale) |
| C. 📚 por tipo no `turn new` (2–4 ponteiros pelo `intent.type`) | 3 | +150–300 B por turno, todo turno | o tipo é escolhido antes de saber o que o turno pede; a saída já é longa (6 KB na klein) |
| D. Módulos por situação (reorganizar as regras em pastas) | — | refazer 390 KB de regra | quebra a fonte única e o orçamento, conflita com a leva 48; a medição não aponta pasta, aponta falta de comando e de rota |

**Rejeitados:** D (não ataca causa medida) e o `engine rules` só com busca livre (7/15).

## 5. Decisão do autor (pop-up, 2026-10-28)

As três recomendadas:

1. **Desenho:** o engine leva até a regra + índice de situações como dado do universo (A + índice).
2. **Arquivos da campanha:** `engine find <c> <nome|id>` (busca no estado pelo nome, nunca na narração).
3. **Ponteiros:** teste do projeto (regras, mensagens do engine, `hosts/*/*.md`) e aviso `POINTER_BROKEN` no
   `validate` da mesa (DNA e `campaigns/<c>/gm/*.md`).

## 6. O que mudou

| Peça | Onde | O que faz |
|---|---|---|
| `engine rules <alvo>` | `engine/lookup.py#show`, `engine/cli.py#cmd_rules` | `arquivo#chave` (curto: `checks#forms`) mostra o bloco; `arquivo.md §N` ou `"Título"` mostra a seção; `arquivo.md` sozinho, o sumário; `CÓDIGO` diz o doc que o explica (protocolo e política primeiro, depois a tabela, por último o formato); palavras buscam no índice e depois nos blocos; sem alvo, o índice inteiro (7 KB, só quando pedido) |
| 📚 na recusa | `engine/cli.py#_out` | todo ❌ ganha `📚 <doc> (engine rules <CÓDIGO>)` quando um doc explica o código e a mensagem não aponta regra; no `--json`, o campo `see`. 107 dos 246 códigos de erro ganham o 📚; nenhuma tabela para manter (o doc já cita o código) |
| `engine find <c> <termo>` | `engine/lookup.py#find` | resolve nome ou apelido (ficha, facção, local) para o id e lista eventos (mais novos primeiro), fatos, quem sabe (com o último K de cada um, para o `--uses`) e a memória persistente |
| índice de situações | `universes/mushoku_tensei/rules/index.json` | 43 situações nas palavras do GM → ponteiros; nenhuma regra (cada uma vive no arquivo dela); achado "a regra existia" vira uma linha aqui |
| ponteiros | `engine/lookup.py#broken_pointers`, `tests/test_lookup.py`, `engine/validate.py#_validate_pointers` | um resolvedor só para o teste, o `validate` e o `engine rules`; `<árvore>:arquivo` e pasta que não existe no projeto são de fora; na mesa, o arquivo de estado vale se existe nela |
| consertos | `engine/apply.py` ×2, `engine/sm_rules.py` | `rules/origins.json#patron.visibility` → `#patron.dials.visibility` |
| formato | `docs/state_format.md` | `memory/narration_dna.md` entrou no formato do estado (o teste o achou fora) |
| rotas nas regras (saldo −97 B) | `AGENTS.md` §7, `gm/turn.md` §2 e §4, `gm/memory.md`, `gm/canon_and_sources.md`, skill `rpg-turn` passo 2 | "Regras: `universes/<u>/rules/*.json` do assunto" e os `grep` viraram `engine rules` e `engine find`; "os não óbvios: tabela de `save_and_resume`" virou "o 📚 diz onde está a regra"; o ponteiro de cargo e mandato do `gm/turn.md` virou linha do índice (o engine já cobra o escopo); o `grep` do cânone (caminho preso a um universo dentro de `gm/`) saiu: o `canon search` faz o mesmo |

## 7. Medição depois (réplica `dev/playtest/caminho_do_gm/replay.py`, numa cópia)

- **Exatos, sempre:** bloco por ponteiro (o que o GM fazia com 156 `json.load`), seção por ponteiro, código → doc.
- **Busca por assunto** (o índice e os 5 primeiros blocos): perguntas da auditoria 15/15 (o índice nasceu delas);
  paráfrases 6/15 antes de ajustar e 15/15 depois (viés: foram usadas no ajuste); **conjunto novo, escrito antes do
  ajuste e nunca usado nele: 4/15 → 6/15**. A busca por palavra generaliza mal; por isso o `engine rules` sem alvo
  lista o índice inteiro e o modelo escolhe pelo sentido, e cada achado de rota acrescenta uma linha.
- **Casos da auditoria:** dante T000210 (`checks#forms.social_vs_sheet`) e T000224 (herança) saem na 1ª linha; o
  `ORACLE_HAS_FACTS` que mandou o GM 5 vezes ao código-fonte diz `gm/dice_and_oracle.md` §3-A e §4; o DNA da dante
  com o §8 sai no `validate` (`POINTER_BROKEN … memory/narration_dna.md:47`, numa cópia do `origin/mestre-grokbot`),
  sem falso positivo na klein, na demo nem no resto da dante.
- **Varredura:** 0 ponteiros quebrados no que o GM lê (eram 4, mais o `narration_dna.md` fora do formato).

Limites vistos e deixados: a busca por assunto é lexical (sem sinônimo, sem embedding: biblioteca padrão); o 📚 aponta
o primeiro doc que cita o código, que às vezes é só a menção (`SCHEMA`, `REF`, `PERMISSION` são palavras genéricas);
o `find` não lê os rumores nem as quests; o `validate` não lê as subpastas de `campaigns/<c>/gm/` (notas de pesquisa
citam arquivos de outros branches).

## 8. Recados

**OOC para colar no chat SESSÃO (klein_caelwyn):**

```
OOC: o Dev mudou o caminho até a regra (branch claude/caminho-do-gm-0f2286). Nada muda na prosa, no menu nem no
estado da klein. Para você, daqui em diante:
1. Regra: `python3 -m engine rules <assunto | CÓDIGO | arquivo#chave | arquivo.md §N>`, no lugar de
   `python3 -c "json.load(...)"`, de `grep` nas regras e de ler `engine/*.py`. Sem nada, ele lista o índice de
   situações inteiro. Rode `python3 -m engine rules` uma vez agora para conhecer o índice.
2. Recusa: todo ❌ que um doc explica vem com `📚 <doc §>`. Leia o 📚 antes de abrir código.
3. Memória: `python3 -m engine find klein_caelwyn <nome ou id>` no lugar de `grep` em turns/ e events/: eventos,
   fatos, quem sabe (o K para o --uses) e a memória persistente. A narração dos turnos nunca é fonte.
4. O `validate` avisa `POINTER_BROKEN` se o DNA da mesa aponta regra que não existe: corrija a linha do DNA para o
   ponteiro que o `engine rules` mostrar.
```

**Recado para o Grok (Demiurgus), para aplicar no `mestre-grokbot` depois do merge do `main`:**

```
Recado do Dev (caminho do GM; registro docs/research/caminho_do_gm.md):
1. git merge origin/main.
2. hosts/grokbot/DEMIURGUS.md §6: some `python3 -m engine rules <assunto | CÓDIGO | arquivo#chave>` (a regra; sem
   nada, o índice de situações) e `python3 -m engine find <c> <nome|id>` (o estado sobre alguém; troca o grep em
   events/ e memory/). §8: o "antes de dizer que falta regra… rg em rules/, policies/, engine/" (t269) vira
   "`engine rules <assunto>`, e `engine rules` (o índice), antes de dizer que falta regra". §7: recusa com 📚 →
   leia o doc do 📚, não o código.
3. campaigns/dante_silverhawk/memory/narration_dna.md linha 47: `gm/narration_review.md` §8 não existe; a regra
   do menu é `policies/narration.md` §6 (item 4). O validate agora acusa POINTER_BROKEN nessa linha.
4. Achado "a regra existia e eu não achei": anote o assunto nas suas palavras; o Dev põe uma linha no
   rules/index.json, não um parágrafo.
```
