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
   limpo, sem dado. Se há, a CD pela forma de quem resiste (nunca pelo PC) e
   o teste (`gm/dice_and_oracle.md`):
   `python3 -m engine check <c> --actor <id> --skill <perícia> --dc <spec> --turn T…`
   (ou `--attr <ATR>` quando nenhuma perícia da tabela descreve a ação).
   Dano: `python3 -m engine roll <expr> --campaign <c> --turn T…`.
   **A escala sai do engine, não do narrador:** a linha 📐 diz quanto o
   sucesso entrega, e o feito casual (sem dado) vem com as imagens ✨ da ficha.
3. **NPC** (`agents/npc.md`): para cada NPC que **percebeu** o que
   aconteceu, decida a reação com o conhecimento dele (`knows`) e registre
   com o pedaço `npc` (`--uses`). Figurante sem ficha que decide com
   consequência (aceita, recusa, mente, cobra) ganha ficha no mesmo turno.
4. **World** (`agents/world.md`): quanto tempo passou? Algum gatilho? O
   `apply` ou o `recap` avisou o mundo vivo? Um NPC estabelecido age agora.
5. **Lacuna factual** que o estado não responde → oráculo
   (`gm/dice_and_oracle.md`), nunca o mais dramático. Antes, **quem age?**:
   se alguém tenta algo, é `check` com a ficha dele; o oráculo só diz se a
   coisa existe ou é verdade.

## 4. ATUALIZAR (persistir antes de narrar)

Monte o registro com `turn add`, um pedaço por linha (gramática em
`engine/README.md`; o JSON à mão segue valendo, `docs/state_format.md`):

```bash
python3 -m engine turn add <c> <<'FIM'
op inc pc_x money.copper -50 --reason compra
event social "Ana pede ajuda a Bruno" --witnesses npc_bruno
npc npc_bruno "aceita" --uses K0012
menu "…" "…" "…" "…" "…"
set scene.situation "…"
set narrative --from narr.md
FIM
python3 -m engine apply <c> T…
```

O engine deduz arquivo, ator, local, `perceived` e PV de ficha nova; `set`
cobre o resto (`intent.*`, `resolution`, `memory.*`, `time.*`, `mentions`).
Cada lote passa pelo `apply` sem gravar: com erro, nada é gravado e a
mensagem dá a linha e a correção. A `narrative` é o texto inteiro mostrado
ao jogador, escrita **a partir** da resolução, com 🎲/⚙️ e o menu.

- Recusado → nada foi gravado. Leia os erros (os não óbvios: tabela de
  `gm/save_and_resume.md`), corrija e aplique de novo, ou `turn discard
  <c> T…`. **Não narre um resultado recusado.**
- **Cargo, investigação ou delegação criados em cena** gravam o escopo no
  fato (`gm/governance.md`, "Cargos e mandatos").
- **Sem Python:** aplique cada operação editando os JSON, siga a
  checklist de `gm/state_changes.md`, marque `"status": "applied",
  "applied": "manual"` e incremente `revision` e `counters` em
  `campaign.json` por último.

## 5. REGISTRAR

O `apply` grava ledger, conhecimento das testemunhas, memória, cena com o
menu, contadores do mundo vivo e, se o dia mudou, o **tick do mundo**. Leia
as pendências (`▶ pendente`) e trate-as no turno seguinte ou num turno
`world.tick`.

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
