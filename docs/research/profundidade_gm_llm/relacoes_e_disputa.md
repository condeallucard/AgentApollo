# Laço entre NPCs e disputa com prazo (2026-10-22)

Os dois itens que a leva 33 deixou esperando (`leva33.md`, "O que espera"): as relações NPC↔NPC e a disputa entre NPCs
com prazo (#8 do `relatorio.md`). Todas as decisões são do autor, tomadas pelo pop-up, e em todas ele escolheu a opção
recomendada. Protocolo de sempre: caso que reprova na `klein_caelwyn` (Claude) e comparação com a `dante_silverhawk` (Grok,
`origin/mestre-grokbot` `3fb2ddb`, numa cópia).

## Laço entre NPCs (`NPC_TIE_UNRECORDED`, linha "entre eles" no 🫂)

**Dado.** Contei os laços que a ficha de um NPC (fora o nome) ou o que ele quer (objetivos, plano, intenções) cita por id,
primeiro nome sem título ou apelido próprio, contra as arestas gravadas em `relationships/<ele>.json`:

| | NPCs | laço citado | com relação gravada | sem |
|---|---|---|---|---|
| klein | 42 | 18 | 0 | 18 |
| dante | 14 | 8 | 1 | 7 |

As duas mesas deixam o laço só no texto: a família Caelwyn inteira e os Silverhawk. O G1 do Lorenz é "Pôr Mirabel dentro
da Casa Caelwyn", mas não existe aresta Lorenz → Mirabel. O Ulrich quer "Manter Emil longe da capela", e também não existe
Ulrich → Emil. As 4 arestas NPC↔NPC da dante nasceram de cena, não da ficha. Sem a aresta, o lance "contato" só enxerga a
facção, e a "situação dramática" (relação hostil) quase nunca é elegível.

**Ruído medido e cortado.** Com todas as palavras do nome, "Asura" (o reino) casava com a Ariel Anemoi Asura, e títulos
como Sir, Mestre e Conde casavam com qualquer um. Por isso o casamento usa só o primeiro nome sem título
(`rules/narration.json#honorifics`) e os apelidos, e só a palavra que um único personagem tem.

**Decisões.** Aviso, não recusa: as duas mesas falham, e a recusa travaria também os turnos do Grok. O aviso cai sobre quem
decide no turno ou nasce nele. Nos últimos 40 turnos ele sairia em 16 da klein e em 24 da dante, e some de cada NPC quando
o laço é gravado. A relação gravada entre dois NPCs presentes aparece no 🫂 numa linha "entre eles", com atitude, vínculo e
o que um quer do outro, para que se cobrem e conversem em cena. Relação nova não passa pelo `BOND_JUMP`: pai e filha
entram já com o vínculo certo.

Código: `engine/world.py#unrecorded_ties`, `engine/apply.py#_check_ties`, `engine/memory.py#npc_lines`. Regra em
`rules/social.json#npc_in_scene.rule`. Teste em `tests/test_knowledge.py`
(`test_tie_cited_without_relationship_is_warned_and_shown_between_them`).

## Disputa entre NPCs com prazo (`schedule --contest`)

**Fonte.** O sistema Nemesis (Shadow of Mordor/War): eventos entre NPCs, como duelo, traição ou promoção, acontecem com ou
sem o jogador e mudam posição e poder. A descrição está em `narrativa_emergente_jogos.md` §5, com a patente US10926179B2.

**O que já existia e foi reaproveitado.** O `check --disputa` (d20 contra d20 com a ficha de cada lado, lista fechada de
casos, escala antes do dado) e o agendado que vira cena com o PC no lugar ou acontece sem ele. O molde da pendência é o do
relógio de facção cheio.

**Decisões.**
1. **Quem marca é o GM, com empurrão.** O GM marca quando dois NPCs querem a mesma coisa. O lance "situação dramática" da
   iniciativa passa a sugerir a disputa. O engine nunca inventa nem a disputa nem o prêmio, pela mesma regra da leva 33:
   NPC do engine sempre com motivo que a história explique.
2. **O engine rola e deixa pendência**, sem aplicar o prêmio. O vencedor e o 🎲 vão ao evento (`event.contest`), e a
   pendência pede ao GM o que muda, o que cada lado sabe e o vetor até o PC. O evento do tick não dá conhecimento aos
   atores, como todo agendado.
3. **Os casos são os da lista que já existe.** O debate (CAR diante de terceiro, com o ofício somando) cobre a corte e o
   posto. Nenhum caso "intriga" novo: pela regra do autor, importação de outro RPG só entra medida.

**Semente fixa.** O tick roda dentro do `apply`, que pode falhar ou ser refeito. Se o dado fosse aleatório e fosse ao
`dice/log.jsonl`, refazer o `apply` rerrolaria a disputa (escolher o dado, AGENTS.md §8). Com `seed` = id do agendado, o
`run_contest` sorteia por md5, igual ao lance da iniciativa, e não escreve no log. A fonte fica gravada como `semente:SCH…`,
e quem audita refaz o dado.

Código: `engine/world.py#contest_issue`, `#_contest`, `#_fire_scheduled`; `engine/checks.py#run_contest` (`seed`);
`engine/turns.py#_schedule` (`--contest`); `engine/apply.py#_check_file_invariants` (`CONTEST_SCHEDULE`, para o agendado
escrito à mão). Regra em `rules/social.json#npc_contest`. Teste em `tests/test_turn_builder.py`
(`test_npc_contest_with_deadline_is_rolled_by_the_engine_without_the_pc`).

## O que espera

- **Recomendação 6** (tensão por NPC): medir `engine narration <c> --depth --last 40` nas duas mesas depois de ~20 turnos
  novos na klein (ela segue no T000215). Medir junto: arestas NPC↔NPC gravadas e disputas marcadas.
- **Hierarquia com vagas** (`narrativa_emergente_jogos.md`, item ao lado do Nemesis): a morte ou queda abre o posto, e a
  vaga se preenche por disputa. Só faz sentido depois de ver se a disputa é usada.
