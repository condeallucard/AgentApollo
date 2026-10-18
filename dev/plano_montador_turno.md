# Plano: montador de turno (`turn add`)

> Sessão própria, worktree `claude/montador-de-turno-f1518e`, 2026-10-17.
> Origem: crítica (b) do Grok Bot. Medição e fontes: `docs/research/turn_builder.md`.

## 1. O problema, medido

- 23% dos `apply` da `klein_caelwyn` foram recusados (68 de 299). As decisões
  de NPC causam ~25 deles: id `K…` chutado, `perceived` com descrição ou com o
  id `E…` adivinhado. Depois: tipo de evento inventado (6), PV de ficha nova
  fora da VIT (6), título sem `concedido:` (6), operação em arquivo gerenciado (4).
- O GM do Claude Code monta o turno num heredoc Python; cada chamada do engine
  custa 1,5–4 s no PC do autor.
- O montador corta só 16% dos bytes estruturados: o ganho é o erro aparecer
  no pedaço, com a correção, e o GM não precisar saber caminho nem id futuro.

## 2. A proposta

Um subcomando, **`turn add`**, que edita o turno proposto (o próximo id da
campanha, criado por `turn new`) e nunca o estado. Um pedaço na linha de
comando, ou vários pela entrada padrão (um por linha, `#` comenta):

```bash
python3 -m engine turn add <c> event social "Klein pede o livro" --witnesses npc_thomas
python3 -m engine turn add <c> <<'FIM'
op set pc_klein location loc_solar
event social "Klein pede o livro a Thomas" --witnesses npc_thomas
npc npc_thomas "entrega, mas quer de volta amanhã" --uses K0804
know npc_thomas "Klein lê rápido demais" --about pc_klein --source deduced
fact "o livro de ouro está na arca do solar" --about npc_thomas
menu "[Persuasão] Pedir mais um dia" "Ler ali" "Copiar" "Devolver" "Sair"
set resolution "Thomas cede; ninguém resiste"
set time.advance_minutes 20
set narrative --from narr.md
FIM
```

| Pedaço | Grava em | O engine preenche |
|---|---|---|
| `op <set\|inc\|append\|merge\|remove\|create> <alvo> [caminho] [valor]` (`--reason`, `--by`, `--match`, `--from`) | `state_changes` | arquivo pelo id (`pc_`/`npc_` → ficha, `fac_`, `quest_`, `loc_`; ou caminho `agent_state/npc_x`); `by: gm`; valor JSON ou texto |
| `event <tipo> <resumo>` (`--actors`, `--witnesses`, `--location`, `--importance`, `--public`, `--offscreen`, `--extra JSON`) | `events` | ator = ator do turno; local = o da cena; imprime o `@n` |
| `npc <id> <decisão>` (`--uses`, `--perceived`, `--initiative`, `--consent`, `--agent-state JSON`) | `npc_decisions` | `perceived` = eventos deste turno em que ele está (certo em 517/526) |
| `know <holder> <crença> --source …` (`--about`, `--via`, `--confidence`, `--secret`, `--false`) | `knowledge_changes` | confiança `high` |
| `fact <afirmação>` (`--about`, `--tags`, `--secret`) | `facts` | — |
| `menu <1> <2> <3> <4> <5>` (`--free`) | `menu` | "6. Outra ação (descreva)"; exige 5 |
| `set <campo> [valor]` (`--from arquivo`, `--append`) | o resto (`resolution`, `scene.*`, `time.*`, `memory.*`, `narrative`, `mentions`…) | listas por vírgula em `mentions`, `scene.present`, `intent.targets`… |

**Validação de cada lote = o próprio `apply` sem gravar.** O lote entra no
turno em memória, o `apply` roda com o staging descartado no fim, e os erros
que não existiam antes do lote o recusam inteiro (nada gravado; a mensagem
diz a linha do pedaço). Nenhuma regra é copiada: os 21 códigos de recusa da
medição já saem no pedaço que os causou. Erro que já estava no turno sai como
"pendente"; sem pendente, a saída diz que o turno já passa no `apply`.
Avisos novos aparecem na hora.

Fica como está: `apply` (único que grava estado), `turn new`, `check`/`cast`/
`attack --turn` (já anexam rolagens), o JSON à mão e o heredoc (o formato do
turno não muda).

## 3. Decisões do autor (pop-up, 2026-10-18)

1. Pedaço com erro: **recusa o lote inteiro** (nada gravado; reenviar não duplica).
2. O montador vira o **caminho principal** nas instruções do GM; o JSON à mão segue valendo.
3. O engine preenche sozinho: **`perceived`**, **local e ator do evento** e o
   **PV de ficha nova** pela VIT (SM §6), quando o GM não informa.

## 4. Implementação

- `engine/apply.py`: `apply_turn(..., dry_run=True)` descarta o staging no fim
  em vez de gravar (3 linhas).
- `engine/turns.py`: `add_pieces(c, linhas)` — interpreta cada linha com o
  mesmo parser da CLI, edita o turno em memória, roda o dry-run, compara com o
  dry-run do turno anterior só quando há erro, grava o turno com `write_now`.
- `engine/cli.py`: `turn add` (argv = um pedaço; sem argv = linhas do stdin).
- Testes (`tests/test_turn_builder.py`), cada um citando a regra: o pedaço
  recusado não grava nada e diz a linha (a recusa medida de cada tipo: NPC sem
  o K, `perceived` com texto, tipo de evento inventado, `told` sem `via`,
  arquivo gerenciado, PV fora da VIT); o lote bom passa e o `apply` aplica;
  `perceived` e local preenchidos; o JSON à mão continua passando.
- Instruções: `gm/turn.md` §4, skill `rpg-turn` passo 5, AGENTS.md §7 — texto
  novo no lugar do velho, dentro do `RULE_BUDGET`.
- Replay: driver em `dev/playtest/montador_replay.py`, sobre uma cópia isolada
  da `klein_caelwyn`: 3–5 turnos reais refeitos pelo montador, comparados com
  o original (mesmo estado resultante, bytes digitados, recusas pegas).

## 5. Fora do escopo (citado, não feito)

- `turn rm`/`turn show` (corrigir pedaço já aceito): o JSON e o `turn discard` resolvem.
- Retirada por retcon e rumor por pedaço próprio: `set rumors --append` e o JSON.
- `mentions` automático: mencionar na prosa ≠ estar no evento; segue com o GM.
