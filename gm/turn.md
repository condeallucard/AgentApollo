# Protocolo de turno

> O loop do jogo. Vale para todo agente, com ou sem Python. Papéis:
> `agents/gm_orchestrator.md` coordena; `rules`, `npc`, `world` e
> `narrator` executam as partes deles.

## 0. Antes do primeiro turno da conversa

Se a campanha ainda não foi carregada nesta conversa: skill `rpg-resume`
(`python3 -m engine recap <c>`). Se há **menu em aberto**, sirva-o igual,
precedido de um parágrafo de "anteriormente". Não re-narre a cena.

## 1. INTERPRETAR

- Quem age (normalmente o PC), sobre quem/o quê, como, com que objetivo.
- **Comando de mesa?** (`/ficha`, `/skip`…, com ou sem barra) →
  `docs/player_guide.md`; consultas não geram turno.
- **Fala fora do personagem** (`/ooc`, `OOC:` ou inequívoca) → responda sem agir.
- **Ambiguidade que muda consequência** → pergunte uma coisa só; senão,
  adote a leitura menos presunçosa da intenção declarada.
- **Relevante?** Sim, se: muda estado; exige rolagem ou oráculo;
  estabelece fato referenciável (NPC novo, nome, preço, segredo); consome
  tempo além de alguns minutos; envolve decisão de NPC com consequência;
  muda local, relação ou conhecimento. **Não** (ação de cor) → turno
  mínimo: `relevant: false`, só cena/menu.

## 2. CONSULTAR (só o necessário)

```bash
python3 -m engine status <c>                 # onde, quando, quem
cat campaigns/<c>/entities/characters/<id>.json   # fichas envolvidas
python3 -m engine knows <c> <npc>            # o que o NPC sabe
python3 -m engine canon get <id>             # fato do mundo + notas 'obra ≠ este mundo'
```

Regras: `universes/<u>/rules/*.json` do assunto. Memória: `grep` em
`memory/` e `events/` pelo id da entidade ou do local.

## 3. RESOLVER

1. `python3 -m engine turn new <c> --input "<texto do jogador>" --type <categoria.sub>`
   cria `turns/T*.json` com id, revisão-base, sessão e relógio.
2. **Rules** (`agents/rules.md`): há resistência de verdade? Se não, sucesso
   limpo, sem dado. Se há: CD pela natureza do alvo (nunca pelo PC),
   resolução por escala, e o teste:
   `python3 -m engine check <c> --actor <id> --skill <perícia> [--domain <antecedente>] [--tecnica <técnica>] [--rank-of <disc>] --dc <spec> --turn T…`
   (ou `--attr <ATR>` quando nenhuma perícia da tabela descreve a ação)
   Dano: `python3 -m engine roll <expr> --campaign <c> --turn T…`.
   **A escala sai do engine, não do narrador** (`gm/dice_and_oracle.md`): a
   linha 📐 diz quanto o sucesso entrega (raspando, limpo, com sobra,
   escala), e o feito casual (sem dado) vem com as imagens da ficha.
   `--tecnica` só com a técnica da ficha que tem Estilo e quando a condição
   dela vale na ficção. Treino de semanas (`/skip foco treino`):
   `python3 -m engine train <c> --actor <id> --art <espada|disciplina> --weeks N --turn T…`.
3. **NPC** (`agents/npc.md`): para cada NPC que **percebeu** o que
   aconteceu, decida a reação com o conhecimento dele (`knows`). Registre
   `npc_decisions` com `uses_knowledge` e `perceived`.
4. **World** (`agents/world.md`): quanto tempo passou? Algum gatilho? Já
   passaram `config.npc_initiative_every_turns` turnos sem iniciativa de
   NPC (o `recap` avisa)? Se sim, um NPC estabelecido age agora.
5. **Lacuna factual** que o estado não responde → oráculo
   (`gm/dice_and_oracle.md`), nunca o mais dramático. Antes, **quem age?**:
   se alguém tenta algo, é `check` com a ficha dele; o oráculo só diz se a
   coisa existe ou é verdade.

## 4. ATUALIZAR (persistir antes de narrar)

Preencha o registro do turno (formato em `docs/state_format.md`):
`intent`, `resolution`, `state_changes` (com `by`), `npc_decisions`,
`knowledge_changes`, `facts`, `rumors`, `events` (com `witnesses`),
`memory`, `time.advance_minutes`, `scene`, `menu`, `mentions`,
`content_flags` e a `narrative` (escrita **a partir** da resolução; é o
texto inteiro mostrado ao jogador, com 🎲/⚙️ e o menu — `agents/narrator.md`).

```bash
python3 -m engine apply <c> T…
```

- Recusado → nada foi gravado. Leia os erros, corrija o registro e
  aplique de novo. **Não narre um resultado recusado.**
- Turno descartado: `python3 -m engine turn discard <c> T…`.
- **Mandato e cargo gravam o escopo.** Quando um órgão (conselho, guilda,
  coroa, casa) cria um cargo, uma investigação ou uma delegação, o fato diz
  o que ele **pode ver, pedir ou ordenar, de quem, e com a ordem de quem**
  ("a investigação de Thomas abre qualquer livro e quarto da Casa sem
  pedir licença"). O que o fato não limita **não está limitado**: o GM não
  inventa limite que o estado não tem. Um NPC pode contestar o escopo (é a
  opinião e o interesse dele, papel NPC), mas a contestação é fala dele,
  nunca regra do mundo; mudar o escopo pede o mesmo órgão, em cena
  (achado klein_caelwyn T000130).
- **Sem Python:** aplique cada operação editando os JSON, siga a
  checklist de `gm/state_changes.md`, marque `"status": "applied",
  "applied": "manual"` e incremente `revision` e `counters` em
  `campaign.json` por último.

## 5. REGISTRAR

O `apply` já grava: eventos no ledger, conhecimento automático das
testemunhas, linha episódica, memória persistente, crônica (importância
≥ 6), cena e menu em `scene.json`, contadores do mundo vivo e, se o dia
mudou, o **tick do mundo**. Leia as pendências (`▶ pendente`) e trate-as
no turno seguinte ou num turno `world.tick`.

## 6. NARRAR

**Narrator** (`agents/narrator.md`) + `policies/narration.md`:
- só o que está no registro aplicado;
- rolagens visíveis (linhas 🎲 e ⚙️ do engine);
- consequência mecânica numa linha discreta, se houver;
- parar antes de qualquer decisão, fala ou sentimento do PC;
- menu: 5 opções + `6. Outra ação (descreva)`.

## Categorias de `intent.type` (convenção)

`social.*` (persuade, deceive, intimidate, talk) · `combat.*` (attack,
spell, defend, flee) · `explore.*` (search, travel, investigate) ·
`magic.*` (cast, ritual, craft) · `trade.*` (buy, sell, negotiate) ·
`train.*` · `rest.*` · `quest.*` · `time.*` (skip, travel, rest) ·
`world.*` (tick, npc) · `creation.*` · `meta.*` (retcon).

## Erros frequentes

| Erro do engine | Causa | Correção |
|---|---|---|
| `STALE_REVISION` | o turno foi escrito antes de outro ser aplicado | `turn discard` e `turn new` |
| `PERMISSION` | papel escrevendo fora do contrato | troque o `by` ou o canal (ex.: conhecimento vai em `knowledge_changes`) |
| `NPC_UNKNOWN_KNOWLEDGE` | NPC usou algo que não sabe | refaça a decisão com `knows` |
| `RETRACT_RETCON_ONLY` | `retract` de conhecimento fora de `meta.retcon` | esquecer na ficção é item novo; anular só por `/retcon` aprovado |
| `MENTION_UNREGISTERED` | a narrativa cita entidade não registrada | crie a entidade (`create`) no mesmo turno |
| `ROLL_UNVERIFIED` | rolagem "engine" sem log | role pelo engine com `--turn` |
| `ROLL_REF` | a operação grava número diferente da rolagem que cita | grave o total rolado (`reason: roll:<id>`) |
| `PRICE_DRIFT` / `PRICE_RANGE` | preço praticado muda sem causa ou sai da tabela | mantenha o registrado ou declare `variation` (SM §24) |
| `MONSTER_STATS` | PV/CA/ataque/dano do monstro fora do rank | números de `monster_by_rank`/`threat_dc`, ou `monster.stats_reason` |
| `POST_STATE_INVALID` | o estado resultante quebraria uma invariante | leia o erro seguinte e ajuste |
