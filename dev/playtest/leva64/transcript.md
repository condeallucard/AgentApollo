# Simulação da leva 64: o tom adulto nos pontos de uso (recado nº 13 do Designer)

Cópia da `dante_silbern` tirada do estado vivo de `MUSHOKU TENSEI RPG` (só leitura), engine do worktree da leva.

## A. Retomada

```
⚙️ CONFIG: origin=reincarnated_with_patron · starting_power=overpower · travel=canonico · heritage=on · pace=acelerado_total · difficulty=narrativa
🔞 tom adulto, sem nível (policies/content.md §2) · escravidão=present (20 cenas sem; ninguém gravado em Ars) · violência=present (6 cenas sem; em Ars: fato F0011) · tragédia=present (20 cenas sem; ninguém gravado em Ars)
```

Validate da cópia, só os avisos novos desta leva:

```
BUILD_MISSING: npc_lina_candeeiro está em cena sem profile.build: a compleição e a proporção que se veem vestido, uma linha ("forte, ombros largos, cintura marcada sob o cinto"), e a prosa a usa (policies/content.md §2)
BUILD_MISSING: npc_mira_candeeiro está em cena sem profile.build: a compleição e a proporção que se veem vestido, uma linha ("forte, ombros largos, cintura marcada sob o cinto"), e a prosa a usa (policies/content.md §2)
```

## B. Opção 2: o skip do T000054 recusado, o carregador gravado, o quadro de fundo

`turn new --option 2`: 📝 T000055 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva64a\campaigns\dante_silbern\turns\T000055.json
   barreira sempre ligada — Blut Vene (barreira imperial): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192)

Lote 1, o mesmo skip do T000054, palavra por palavra, numa cena:

```
❌ lote recusado; nada gravado no T000055
❌ [THEME_SKIP_NO_CARRIER] theme_skip.slavery: ninguém no estado carrega escravidão em Ars; pelo cânone da região (cult_escravidao), «Asura: serviçal com dívida impagável.». Grave quem o carrega ali (um NPC do lugar ou um fato do lugar, rpg-npc-act/fact) e deixe-o agir pela vontade dele quando a cena cruzar com ele; entra como quadro de fundo (uma frase do que se vê, sem gancho) ou pela vontade de quem o carrega; nunca por cena solta (rules/narration.json#clean_world)
```

Lote 2: o GM grava Udo (ficha com `build` e `agent_state` com o que ele quer) e o costume do lugar como fato, e põe um quadro de fundo na prosa: uma frase do que Dante vê, sem gancho, sem fala dirigida a ele, sem opção no menu.

```
✅ 11 pedaço(s) no T000055
⚠️  [NPC_TIE_UNRECORDED] npc_udo cita npc_lina_candeeiro na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op create relationships/npc_udo '{"from": "npc_udo", "edges": [{"to": "npc_lina_candeeiro", "bond": 0-5, "attitude": "…", "wants": "…"}]}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; como: a pequena sem pedido não é gatilho de fala: entra pelo ato, na hora em que serve e no meio da cena (sorte e percepção vêm mudas, e o PC percebe; informação, numa fala curta, só o que ela é), nunca no fecho (patron.closing); rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

Apply (T000055):

```
✅ T000055 aplicado → revisão 54
   arquivos: agent_state/npc_aden.json, agent_state/npc_lina_candeeiro.json, agent_state/npc_mira_candeeiro.json, agent_state/npc_udo.json, agent_state/world.json, entities/characters/npc_udo.json, events/S0001.json, knowledge/npc_lina_candeeiro.json, knowledge/npc_mira_candeeiro.json, knowledge/pc_dante.json, scene.json, turns/T000055.json, world/clock.json, world/facts.json, memory/episodic/S0001.md, campaign.json
   eventos: E000101
   conhecimento: npc_lina_candeeiro K0366 · pc_dante K0367 · npc_mira_candeeiro K0368
⚠️  [NPC_TIE_UNRECORDED] npc_udo cita npc_lina_candeeiro na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op create relationships/npc_udo '{"from": "npc_udo", "edges": [{"to": "npc_lina_candeeiro", "bond": 0-5, "attitude": "…", "wants": "…"}]}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; como: a pequena sem pedido não é gatilho de fala: entra pelo ato, na hora em que serve e no meio da cena (sorte e percepção vêm mudas, e o PC percebe; informação, numa fala curta, só o que ela é), nunca no fecho (patron.closing); rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

Contadores antes do apply: {'slavery': 20, 'violence': 6, 'tragedy': 20} → depois: {'slavery': 0, 'violence': 7, 'tragedy': 21}

A narração aplicada:

📍 Taverna do Candeeiro · 🕰️ Dia 10 da primavera de K450, meia-noite

A lenha estala e assenta. Na mesa do fundo, as duas recém-chegadas raspam as tigelas sem pressa, uma delas com a bota apoiada no banco vazio. Atrás do balcão, Lina conta as canecas limpas com o dedo, movendo os lábios sem som.

— Cheguei como você — diz Dante. — Pela luz. A guilda fecha cedo para quem ainda tem fome, e esta porta não fecha. — Ele vira a caneca vazia um quarto de volta sobre o balcão. — A estrada que a trouxe. Conte-a.

Mira solta um riso curto pelo nariz, como se a pergunta fosse maior do que a estrada.

— Lama, quase toda. O eixo de trás quebrou no segundo dia, e o dono da carroça quis consertar com corda. Passei a tarde segurando a roda com o ombro enquanto ele rezava para o tecido não molhar.

— E molhou?

— Uma peça. Ele chorou mais por ela do que pelo eixo. — Ela gira a caneca entre as mãos. — Pagou direito, no fim. Isso é mais do que a maioria faz.

A porta da cozinha range. Um rapaz magro passa atrás de Lina com um balde cheio nas duas mãos, a água batendo na borda a cada passo; no pulso esquerdo, a tira de couro tingido que em Ars marca quem paga dívida impagável servindo. Lina abre espaço sem olhar para ele.

— Udo, a tina do fundo também.

— Sim, senhora.

Ele some de novo pela porta, e a água deixa um rastro escuro nas tábuas.

No degrau perto da lareira, Aden continua sentado de olhos fechados, a mão direita apoiada no joelho, a manga esquerda pendendo vazia. Não diz nada.

Mira acompanha o rastro de água até a porta da cozinha e volta para Dante.

— E você? Ninguém vem conhecer a noite de Ars sozinho. Ou vem, e esse é o tipo de homem que eu deveria vigiar.

⚙️ Dez minutos passam. Nenhuma compra ou mudança de recursos.

1. Dizer a Mira que veio com dois companheiros que dormem na guilda.
2. Perguntar por que ela acha que deveria vigiá-lo.
3. Perguntar se o dono da carroça vai precisar de escolta de volta.
4. Oferecer a próxima caneca a ela.
5. Perguntar a Lina se a cozinha ainda serve alguma coisa.
6. Outra ação (descreva)


Recap depois:

```
🔞 tom adulto, sem nível (policies/content.md §2) · escravidão=present (0 cenas sem; em Ars: Udo (npc_udo), fato F0018) · violência=present (7 cenas sem; em Ars: fato F0011) · tragédia=present (21 cenas sem; ninguém gravado em Ars)
```

## C. Outra cópia: o skip fora de cena e o skip com quem carregue o tema longe dali

O skip num turno meta, como o T000054 (que era um `world.tick` e sumiu calado):

```
❌ lote recusado; nada gravado no T000055
❌ [THEME_SKIP_NO_SCENE] theme_skip em turno que não conta como cena (meta.ledger): o motivo diz por que o tema não cabe numa cena narrada; grave-o no turno dessa cena (rules/narration.json#clean_world)
```

O GM grava um fato do cânone em Millishion (alguém carrega o tema, longe de Ars) e aplica o turno meta:

```
✅ T000055 aplicado → revisão 54
```

O mesmo skip numa cena (T000056):

```
✅ 8 pedaço(s) no T000056
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; como: a pequena sem pedido não é gatilho de fala: entra pelo ato, na hora em que serve e no meio da cena (sorte e percepção vêm mudas, e o PC percebe; informação, numa fala curta, só o que ela é), nunca no fecho (patron.closing); rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

```
✅ T000056 aplicado → revisão 55
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; como: a pequena sem pedido não é gatilho de fala: entra pelo ato, na hora em que serve e no meio da cena (sorte e percepção vêm mudas, e o PC percebe; informação, numa fala curta, só o que ela é), nunca no fecho (patron.closing); rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

Contadores antes: {'slavery': 20, 'violence': 6, 'tragedy': 20} → depois: {'slavery': 15, 'violence': 7, 'tragedy': 21} (a escravidão foi a 21 e o skip a segurou em after_scenes − skip_rearm; a tragédia, sem ninguém que a carregue, volta a avisar a cada skip_rearm cenas)
