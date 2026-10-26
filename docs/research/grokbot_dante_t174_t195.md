# Achados do Grok Bot, dante_silverhawk T000174–T000195 (leva 42, 2026-10-26)

Fonte: `origin/mestre-grokbot` até `6561d89` (`git diff aa7d4b1 6561d89 -- dev/achados_grokbot.md`, 9 itens, cada um com a
recomendação do Grok). Decisões do autor pelo pop-up de 2026-10-26: **objetivo antes da intenção no lance 'avanço'**, sem
detector de ordem; **só o DNA** como estilo da mesa (o recap o imprime inteiro); **lembrete a cada 6** turnos sem dado; **o
apply move a ficha** do NPC presente. Os itens 2, 6, 7, 8 e 9 pela recomendação do Grok, "salvo se medir que não vale".
Simulação jogada: `dev/playtest/leva42_sim.py` → `dev/playtest/leva42/transcript.md`.

## Medição (klein 221 turnos aplicados, dante 191; cópia da dante no 6561d89)

| Achado | Medido | Decisão |
|---|---|---|
| 1. Ordem que vira só saber | o lance `avanco` citava a 1ª intenção sempre que havia intenção: com G2/G3 gravados pelo Grok no T000192/T000195, Otto, Mila e Hugo seguiam com "Soltar o vento sem medo", "Guardar o Rei", "Ficar ao lado do Rei". Detector de ordem por palavra: largo klein 5 e dante 21 (~35% certos), estreito 1 e 6 (~50%), e nenhum dos dois pega o T000176 ("trazemos a ele o nome…") | objetivo antes da intenção, o parado há mais tempo; sem detector |
| 3. Deriva depois do resumo | o `memory/narration_dna.md` já era a cápsula de estilo (SM §42-A) e o cabeçalho dele dizia "o recap mostra este arquivo"; o recap só conferia se estava preenchido. O `gm/estilo_mesa.md` do Grok repetia metade do DNA dele | o recap imprime o DNA; o turn new lembra de relê-lo |
| 4. Rolagens sumiram | turnos de jogo seguidos sem 🎲/🔮/⚖️/⚙️: klein [11, 7, 6, 6], dante [13, 6, 6]. A cada 6: 4 e 4 lembretes; a cada 8: 1 e 1 | lembrete a cada 6 no turn new |
| 5. Mesa esvaziada | o 🏠 do turn new já lista quem está no lugar e fora da cena (decisão de 2026-10-22). O Ivo faltava porque a ficha dele dizia Wishiru: `SCENE_LOCATION_MISMATCH` disparou enquanto ele estava em cena, e foi ignorado | o apply move a ficha do NPC presente (`SCENE_MOVED`) |
| 6. Actor fora da cena | ator ou testemunha fora da cena de antes e da de depois do turno, em evento com o PC: klein 63, dante 31, quase todos montagem (vários eventos) ou recado de longe. No turno de um evento só, no lugar da cena e sem o PC viajar: klein 5, dante 3, quase todos reais (Clara no T000189/T000190; presença esquecida) | aviso `EVENT_OUTSIDE_SCENE` com o filtro |
| 8. Chegada só no saber | padrão largo do Grok (chega, vem, amanhã, em dias) sem agendado no lote: klein 21, dante 39, um terço certos. Padrão estreito (verbo de chegada perto de amanhã/em dias, ou "depois de amanhã"/"em poucos dias"): klein 2, dante 5, 5 certos (o T000135 da carta de Greta e o T000181–T000182 do criado, além de 2 compromissos) | aviso `ARRIVAL_UNSCHEDULED` com o estreito |

## Pesquisa

- **Objetivo e intenção.** No modelo BDI (Rao e Georgeff, "BDI Agents: From Theory to Practice", ICMAS 1995,
  <https://apice.unibo.it/xwiki/bin/view/Publication/BdiIcmas95?language=>), o desejo durável e a intenção do momento são
  camadas diferentes, e a revisão de intenção trata de quando o agente larga o que estava fazendo
  (<https://home.ipipan.waw.pl/w.jamroga/papers/intrevision07kra.html>). No projeto, `goals` é o durável e `intentions` é
  o que a última decisão deixou: a ordem que o NPC aceita é compromisso, e por isso mora em `goals`. Kinny e Georgeff (1991)
  mostram que o agente que nunca reconsidera vai melhor em mundo parado e pior em mundo que muda; o rodízio pelo objetivo
  parado há mais tempo é o meio-termo: nada fica para sempre atrás do G1, e nada é largado sem decisão.
- **Quando rolar.** O "say yes or roll the dice" de *Dogs in the Vineyard* (Vincent Baker; resumo em
  <https://en.wikipedia.org/wiki/Dogs_in_the_Vineyard> e na discussão em
  <https://forums.penny-arcade.com/discussion/95522/ooc-dogs-in-the-vineyard-sanctuary-valley>): o dado é para quando há
  conflito e alguém se importa com o resultado. O lembrete não manda rolar: lembra que a cena com resistência pede check, e o
  que a ficha passa sem dado já mostra a ⚖️.
- **Deriva depois do resumo.** O estudo "Context Rot" da Chroma (2025; cobertura em
  <https://wandb.ai/byyoung3/ml-news/reports/Chroma-Research-Warns-of-Context-Rot-as-LLMs-Falter-with-Long-Inputs--VmlldzoxMzczMjQ4MQ>
  e <https://hamel.dev/notes/llm/rag/p6-context_rot.html>) mede que todos os 18 modelos testados pioram com a entrada
  longa, e o "lost in the middle" (Liu et al., 2024) que o que fica no meio se perde. Por isso o estilo volta por um arquivo
  que a retomada imprime inteiro, e não pela memória da conversa (AGENTS.md §3: o que não está nos arquivos não aconteceu).

## O que entrou

1. **Lance `avanco`** (decisão do autor): passo ativo do plano; sem plano, o objetivo ativo parado há mais tempo (a última
   decisão do NPC que o citou em `motive`, lida do registro dos turnos; desempate pela `priority`); só sem objetivo, a 1ª
   intenção. Linha em `agents/npc.md`: ordem do PC que ele aceita vira objetivo (`goals`, prazo em `schedule`).
2. **DNA no recap** (decisão do autor): o recap imprime `memory/narration_dna.md` inteiro, e o turn new lembra (🎬) de
   relê-lo se a conversa foi resumida. O modelo do DNA diz que correção do jogador sobre estilo ou condução entra nele.
   O `gm/save_and_resume.md` encurtou (pago o orçamento).
3. **🎲 a cada 6** turnos de jogo seguidos sem dado, oráculo, ⚖️ nem ⚙️ (`rules/checks.json#roll_streak`; decisão do autor).
4. **`SCENE_MOVED`** (decisão do autor): NPC em `scene.present` com a ficha em outro lugar vai para `scene.location`; o
   patrono fica. O 🏠 passa a acertar.
5. Sem decisão nova (pela recomendação do Grok, medida):
   - **`EVENT_OUTSIDE_SCENE`** com o filtro de um evento só, no lugar da cena, sem viagem do PC.
   - **`event_amend`** aceita `"field": "actors"|"witnesses"` com a lista que fica; o saber de quem sai se retira à parte.
   - **`ARRIVAL_UNSCHEDULED`** com o padrão estreito em `rules/narration.json#language_register.pt-BR.arrival`; cala com
     agendado no lote ou pendente que divida 2+ palavras com o K (minúsculas de 5+ letras, fora as da chegada). A simulação
     achou que casar por nome calava o aviso (o prazo do decreto cita "Wishiru" e "Goldhart").
   - **Ajuda do `turn add`**: `--initiative --consent` são sinais, sem valor.

## O que ficou de fora

- Detector `ORDER_NOT_GOAL` (decisão do autor): precisão baixa e não pega o caso que o motivou.
- `SOCIAL_NO_CHECK` como o Grok propôs: precisa saber se o motivo do NPC contraria o PC, e isso não se mede.
- `MEAL_ABSENT`: o 🏠 já faz; faltava a ficha no lugar certo.
- Recusa do ator fora da cena: com o filtro, 8 casos em ~400 turnos, e o GM decide se a pessoa estava lá.
- Linha nova em `rpg-world-tick` e `rpg-npc-act`: a mensagem do engine e o `agents/npc.md` carregam a regra (orçamento
  178 972/179 000).

## Para a campanha (recado ao Grok)

Item 2 (sangue não é rede): a topologia entra no texto da TR0001/TR0002 por turno `meta.config` (op em
`world/table_rules.json`); o 📜 já mostra a regra a cada turno. Juntar o `gm/estilo_mesa.md` no `memory/narration_dna.md` e
apagar o primeiro. E000264: `event_amend` com `actors` sem Clara. Ivo: o próximo apply com ele em cena move a ficha.
