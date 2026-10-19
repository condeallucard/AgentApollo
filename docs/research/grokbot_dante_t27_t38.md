# Achados do Grok Bot, `dante_silverhawk` T000027–T000038 (2026-10-19)

Origem: `origin/mestre-grokbot:dev/achados_grokbot.md` (`a6aa8c4`), 15 itens. Decisões do autor pelo pop-up de
2026-10-19. Registro de cada um em `dev/achados_feitos.md`.

## O que mudou o desenho

**Agendado vencido até a cena (T000033–T000034).** O lembrete marcava `done` na hora: o "depois do jantar" (`--at
noite`) venceu às 18:35, no meio do jantar, e nada ligava a cena jogada a ele; o pedido do Ivo, cumprido pela
iniciativa dele no jantar, ficou órfão (fechado à mão). Decisão do autor: o lembrete fica `due` e no recap até um
pedaço com `--fulfills SCH…` (evento ou decisão de NPC) fechar (`done`, `fulfilled_by`); pendente cumprido antes do
dia também fecha; o dia virando sem a cena, acontece sem o PC (`missed: true`, evento fora de cena; AGENTS §11, o
fio ignorado avança). Recusada: âncora relativa (`--after E…`), mais código e sem resolver o órfão.

- O mundo que anda sem o grupo: no Blades in the Dark, no downtime o GM avança os relógios de facção
  ([Blades SRD, Progress Clocks](https://bladesinthedark.com/progress-clocks)); no Dungeon World, o "grim portent"
  acontece se o perigo não é contido ([Fronts](https://www.dungeonworldsrd.com/gamemastering/fronts/)).

**Traço fixo (T000029/T000033).** O GM narrou o Aden ("Rei Sem Mãos", olhos sempre fechados) com gesto de mão e olhos
que viram o rosto; a aparência estava em `profile.appearance`, longa, e não chegava ao turno. Decisão do autor:
`profile.fixed`, lista curta do que a narração nunca contradiz, numa linha 📌 do `turn new` e do recap para quem está
em cena e para o patrono (o mesmo caminho da régua do PC, que chega a cada turno).

- Continuidade em narrativa longa com LLM: o que fica fora do contexto do turno deriva; fixar os invariantes no
  prompt de cada passo é o remédio comum (a régua 📏 do PC nasceu da mesma medida, `docs/research/npc_design.md`).

## Engine sem decisão (correção de defeito)

- **Turno vazio (T000027, T000038):** `TURN_EMPTY` recusa turno relevante sem pedaço, resolução, narração, memória
  nem tempo (fora de `world.*`). Medido: só esses 2 de 242 turnos aplicados nas duas campanhas; nenhum do klein.
  O `turn add` já saía com código 1; o `| grep` no meio da linha é que escondia.
- **`set config` raso (T000028):** JSON Merge Patch ([RFC 7396](https://www.rfc-editor.org/rfc/rfc7396)): objeto
  mescla fundo, `null` apaga, lista e valor trocam.
- **`--uses @k<n>` (T000029):** o n-ésimo `know` do lote, como `@n` (eventos) e `@f<n>` (fatos); o conhecimento do
  turno entra antes da checagem da decisão.
- **K de outro dono (T000033):** a recusa sugere o K do próprio NPC para o mesmo evento.
- **`SUMMARY_MAY_LEAK` no visível (T000031):** o `event … --public "…"` já existia; a mensagem agora o ensina.
- **Som do poder (T000030–T000031):** `origins.json#heritage.sound.variety`: o som segue o tipo e a escala; o mesmo
  som em todo uso vira bordão; a paleta é da mesa.
- **Material de campanha (sistema):** `campaigns/<id>/gm/` (o engine não lê), em `docs/architecture.md` e no AGENTS
  §16; convenção do autor.
- **Ofício do PC (T000030):** `docs/state_format.md`: o DM propõe, grava em `meta.config` com o sim do jogador; sem
  ele, comum.

## Só registro

- Bênção aceita em outro turno (T000031): a pequena não tem estado (decisão do autor de 2026-10-18,
  `dev/achados_feitos.md`).
- Blut Vene dormindo × Sono do Pai (T000035): a ficha decidiu (`barrier_off_when`) e o GM aplicou; o engine não
  enxerga a intenção do jogador de contornar a maldição.
- `ORACLE_IS_CHOICE` (T000035): o aviso acertou.
- Blut Vene visível em repouso (T000035/T000037): erro de narração; o `profile.fixed` cobre esse tipo de invariante
  se a mesa quiser gravá-lo.

## Orçamento

Regras em 178 989 de 179 000: o texto novo (AGENTS §16, `gm/time_and_world.md`) se pagou tirando o comando inteiro
repetido de duas skills (`rpg-world-tick`, `rpg-turn`; ele está no AGENTS §7 e no `gm/turn.md`).

## Depois: T000038–T000043 (`2003eb7`, `5a8dca8`)

**Barreira sempre ligada na ordem certa (T000040–T000041, bug).** O `attack` barrava antes da escala, do dado e da
reação: a barreira se mostrava num golpe que erraria ou que o PC esquivaria. Ordem do autor: escala → acerto → reação
→ barreira só no que pousa. O golpe que pousa até o rank dela para sem custo, como antes (o Infinito do Klein não
perde nada); errou ou foi esquivado, nada encosta nela e nada se gasta. O `--prefer-dodge` pedido não precisa existir:
o `--esquiva` já vem antes da barreira.

**Quem ataca muito abaixo (decisão do autor, pop-up de 2026-10-19).** O Grok mostrou os dois lados: o d20 sempre
deixa a surpresa (o 20 natural, como no D&D), mas a escala existe para acabar com o "qualquer um acerta o Santo com
5%", e dez soldados fracos revelariam o segredo do PC quase sempre. Decidido: 2 ranks abaixo rola com desvantagem (a
surpresa existe); 3+ não chega, narrado e sem dado (`ranks.json#scale_resolution.narrative_miss_if_rank_below_at_least`,
`auto_failure` no `attack` e no `scale`). O check e as disputas seguem a desvantagem (confirmado pelo autor depois das
notas do Grok em `783507e`: é no teste que mora o "plano, terreno, sacrifício ou milagre" do SM §34). Vale nos dois
sentidos (PC ou NPC que ataca). O 20 natural continua sem
reação (`combat.json#defense.no_defense`, fica). **Regra provisória:** o T000043 do Grok (Hugo, Intermediário, 3
abaixo do Dante, Rei, com 1d20 = 20) fica como exceção, sem retcon.

- 5e: com desvantagem, vale o menor de dois d20, então o 20 natural precisa sair nos dois
  ([D&D Beyond, Basic Rules 2014, Advantage and Disadvantage](https://www.dndbeyond.com/sources/dnd/basic-rules-2014/using-ability-scores#AdvantageandDisadvantage)).

De passagem: o `engine scale` ignorava o rank de guilda do monstro que age (dava "mesmo rank" para um F contra um
Santo); agora age pelo rank de guilda, como o `attack`.

Só registro: jargão de regra na prosa (T000039, erro de narração; `policies/narration.md` já manda a mecânica para as
linhas ⚙️), o segundo turno vazio (T000038, já coberto pelo `TURN_EMPTY`).
