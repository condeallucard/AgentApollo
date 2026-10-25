# Achados do Grok Bot, dante_silverhawk T000111–T000146 (leva 39, 2026-10-24)

Fonte: `origin/mestre-grokbot` até `0d963cc` (`dev/achados_grokbot.md`, Abertos e o fim do arquivo). Decisões do autor pelo
pop-up de 2026-10-24, todas pela recomendação: turno de jogo sem narração **recusa**; poder novo de dom por **regra de mesa
ou marco**; viagem pela **peça `travel`**. Simulação jogada: `dev/playtest/leva39_sim.py` → `dev/playtest/leva39/transcript.md`.

## 1. Turno vazio selado e rolagem fora da narração (T000115, T000120, T000132, T000145)

A causa comum: desde o T000113 o mestre do Grok **não grava a narração** no turno (34 turnos de jogo seguidos com
`narrative` vazia; antes, 58 com e 12 sem). Sem o texto, a auditoria (🎲/⚙️, menu, agência, ids) não tem o que ler, e o
turno de lote recusado passava com o que o `oracle --turn` já tinha escrito (o `TURN_EMPTY` contava o oráculo e o fato
dele como conteúdo). Na klein, 0 turnos de jogo aplicados sem narração (os 2 vazios, T000212 e T000218, foram descartados).

Entrou: `NARRATIVE_MISSING` no apply, para turno com `player_input`, fora de `meta.*`, `creation.*` e `world.*`. A
simulação e o teste acharam um defeito no caminho: no turno em branco só o `TURN_EMPTY` aparecia, e o primeiro lote sem
narração virava "erro novo" e era recusado. Os dois valem juntos no turno em branco, e a falta da narração fica pendente no
`turn add` até o lote que a traz. Com a narração no turno, a auditoria do `turn add` (leva 38) acusa a rolagem sem 🎲, que
foi o T000120. O bloco "linhas para a narração" no apply ficou de fora: a auditoria já cobre.

## 2. `schedule 14` como dia absoluto (T000116, T000140)

O número sem sinal era o dia absoluto: `schedule 14` caiu no ano 0 e venceu no mesmo apply; no T000140 o GM somou
`162000 + dia` (o certo é `161999 + dia`) e marcou a ceia um dia depois. Agora o número até o tamanho da estação é o dia da
estação corrente, acima é absoluto, e dia que já passou recusa. A saída do `turn add` diz cada agendado por extenso
(`SCH0020 → dia 20 da primavera, manhã`). Vale também para `rumor --since`.

## 3. `@k<n>` contado do 0 (T000132)

O `apply` sempre contou do 0 (`knowledge_changes[n]`); a ajuda dizia "o n-ésimo know". A ajuda diz "do 0, como o `@n`" e a
saída do `turn add` lista `@k<n> holder «crença»` e `@f<n> «fato»` junto dos eventos.

## 4. Bênção sem `mentions` não contava (T000113)

Quem é ator ou testemunha de evento em cena conta como aparição sem `set mentions` (o `_menu_only` já pensava assim). Evento
fora de cena não conta. Era a causa provável do "9 turnos sem aparecer" do Aden.

## 5. PATRON_STINGY contava turno meta (T000111–T000112)

`Campaign.play_gap` conta só turnos de jogo (meta e criação fora, a mesma regra do contador do mundo vivo). Vale no
`PATRON_SILENT`, no `PATRON_STINGY` (apply e validate) e na rotação de elenco do recap, que tinha o mesmo defeito. O
`REWARD_DUE` ("dia corrido ou cena") ficou como estava: não foi pedido e mudaria o alarme da klein.

## 6. Evento aplicado sem caminho de correção (T000112)

`set event_amend '[{"event", "field", "value", "reason"}]'` só em `meta.retcon`, campos `summary` e `public_summary`; o
valor antigo fica em `amended` no próprio evento (como a nota do `memory.amend`). Corrige o `public_summary: "true"` do
E000180.

## 7. Idade da aparência × `birth` (T000117)

O bloco 🫂 mostra a idade de hoje pelo `birth` (`Otto (npc_otto, 19 anos)`). O aviso no validate para "N anos" no texto
ficou de fora: a aparência de raça longeva diz a idade aparente ("parece ter 30"), e o aviso erraria nela.

## 8. Cena parada no `scene.json` (T000119–T000121)

`SCENE_STALE` (aviso) quando o dia vira no turno sem `scene.time_label` e `scene.situation` novos. Medido nos turnos que
viraram o dia: klein 1 de 17 (o T000226, cujo rótulo ainda diz "dia 17"), dante 4 de 16. Pouco ruído, todos acertos.

## 9. Poder novo de dom pelo oráculo e o falso positivo do ORACLE_IS_CHOICE (T000121)

A pergunta "o Fragmento deixa Dante falar na mente deles?" é sobre o que um poder **faz**, e o oráculo responde fato do
mundo (AGENTS.md §8). Decisão do autor: poder que a ficha não tem nasce por regra de mesa com o jogador
(`world/table_rules.json`) ou por marco, nunca por dado; linha nova na tabela "Quem age?" de `gm/dice_and_oracle.md`
(paga cortando a frase das listas do `#oracle`, que o `choice_note` já diz). A recusa do `ORACLE_IS_CHOICE` estava certa pelo
motivo errado; o detector não mudou. A `fala_do_rei` já jogada fica, gravada como regra de mesa (recado ao Grok).

## 10. Echt sem rank em Barreira (T000118)

Já decidido pelo autor com o Grok: `world/table_rules.json#…echt_desperto` (Daniel t139u, o Echt usa o Blut Vene no
Iniciante, só a técnica). Nada de sistema; o Grok move o item para Resolvidos.

## 11. Viagem de vários dias (T000123–T000129)

O caso: 4 dias de estrada em 5 turnos, 7 fichas movidas à mão, horas de treino somadas por dia e um `1d3+1` para a
distância, que não ficou gravada em lugar nenhum.

Pesquisa:
- **D&D 5e:** o grupo anda num passo só (normal, rápido, lento), em milhas por dia, e o passo mexe na percepção passiva
  ([D&D Beyond, Basic Rules: Adventuring, Travel Pace](https://www.dndbeyond.com/sources/basic-rules/adventuring);
  [Roll20, Movement](https://roll20.net/compendium/dnd5e/Movement)).
- **The One Ring 2e:** a jornada mede o tamanho em dias pelo terreno e rola poucos eventos por jornada, não um por dia;
  o descanso fecha cada dia ([fórum da Free League](https://forum.frialigan.se/viewtopic.php?p=62130)).
- **Ironsworn/Starforged:** a jornada é uma trilha de progresso por dificuldade, e a distância é da mesa, não do mapa
  ([r/Ironsworn sobre expedições](https://reddit.birdcat.cafe/r/Ironsworn/comments/1hql0r4/question_about_expeditions);
  [Lonelog, trilhas de jornada](https://everhaunted.substack.com/p/logging-your-ironsworn-campaign-a)).
- Panorama: [A Survey of Overland Travel](https://rancourt.substack.com/i/146342934/swords-and-wizardry-complete-revised).

Os três abstraem a estrada em poucos eventos, que é o `rules/travel.json#conduct` daqui (montagem com 2–4 eventos). O que
faltava era o trabalho de ficha. Entrou a peça `travel <destino> --party a,b --days N --hours H --mode --world-pace`: move o
PC e o grupo, avança o relógio, põe a cena no destino e grava a rota no local de partida (`routes`); sem `--days`, usa a
rota gravada (nos dois sentidos) ou a de `rules/travel.json#routes`. O relógio anda no passo do PC (`pc_travel_dial`).
Dois ajustes vieram do caso real e da simulação:
- **`--world-pace`:** a dante está com `travel: reduzido` (×0,25), e a coluna do visconde levou 4 dias. Está certo: quem
  anda com coluna, caravana ou exército vai no passo dela (o 5e também dá um passo ao grupo).
- **`--hours`:** a viagem chegava sempre na mesma hora em que saiu, e o `set time.advance_minutes` depois do `travel`
  trocaria os dias. As horas da chegada entram fora do dial.

Ficou de fora: o comando que anda dia a dia e para no primeiro pendente do PC (o autor escolheu a peça) e o treino dentro da
viagem (vai pelo `train` que já existe).

## 12. A leitura que só o NPC rolou (T000142)

Medido: 8 rolagens de leitura de NPC sem a do PC nas duas mesas; só 1 com o PC ao lado (as outras eram o Thomas sozinho com
os livros, o Hugo e o Ivo batendo a estrada). Um aviso no apply erraria 7 de 8. Entrou um lembrete no `check`: NPC em cena
que rola percepção ou intuição com o PC presente imprime `👁️ <pc> está na cena: pode ler o mesmo, se o jogador quiser`
(`rules/checks.json#shared_reading`). Base: a percepção passiva do 5e, que vale para todos os presentes (link acima). O
jogador decide; ninguém rola por ele. O "🎲 dentro da prosa" que ele pediu já é regra (`policies/narration.md` §6).
