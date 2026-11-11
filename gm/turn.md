# Protocolo de turno — montagem e turno sem Python

> O passo a passo do turno é a skill `rpg-turn`
> (`.agents/skills/rpg-turn/SKILL.md`), para todo agente. Aqui fica o que ela
> não tem: o exemplo da montagem, o turno sem Python e as categorias.

## Montagem do registro (persistir antes de narrar)

Um pedaço por linha (gramática: `python3 -m engine turn add --help`; o JSON à
mão segue valendo, `docs/state_format.md`):

```bash
python3 -m engine turn add <c> <<'FIM'
op inc pc_x money.copper -50 --reason compra
event social "Ana pede ajuda a Bruno" --witnesses npc_bruno --importance 3
npc npc_bruno "aceita" --uses K0012
menu "…" "…" "…" "…" "…"
set scene.situation "…"
set narrative --from narr.md
FIM
python3 -m engine apply <c> T…
```

O engine deduz arquivo, ator, local, `perceived`, PV e raça de ficha nova; `set`
cobre o resto (`intent.*`, `resolution`, `memory.*`, `time.*`, `mentions`).
Cada lote passa pelo `apply` sem gravar: recusado, não grava no turno; dado já
rolado fica no log e não se rerrola. A mensagem dá a linha. O `apply` grava ledger, conhecimento das
testemunhas, memória, cena com o menu, contadores do mundo vivo e, se o dia
mudou, o **tick do mundo** (as pendências `▶ pendente`).

## Sem Python

Aplique cada operação editando os JSON, siga a checklist de
`gm/state_changes.md`, marque `"status": "applied", "applied": "manual"` e
incremente `revision` e `counters` em `campaign.json` por último. Dados:
`tools/roll` ou o pool da campanha (`gm/dice.md`).

## Categorias de `intent.type` (convenção)

`social.*` (persuade, deceive, intimidate, talk) · `combat.*` (attack,
spell, defend, flee) · `explore.*` (search, travel, investigate) ·
`magic.*` (cast, ritual, craft) · `trade.*` (buy, sell, negotiate) ·
`train.*` · `rest.*` · `quest.*` · `time.*` (skip, travel, rest) ·
`world.*` (tick, npc) · `creation.*` · `meta.*` (retcon).
