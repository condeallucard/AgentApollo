# Achados do Grok Bot, dante_silverhawk T000153–T000159 (leva 40, 2026-10-25)

Fonte: `origin/mestre-grokbot` até `430bb27` (`dev/achados_grokbot.md`, as duas entradas de 2026-10-25, e o T000159, que o
autor trouxe no pop-up). Decisões do autor pelo pop-up de 2026-10-25: **errata no meta.retcon**, que alcança também a
decisão de NPC e o resumo de evento do registro; **`turn reset`** para refazer o lote; **📌 guarda a posição**, sem
detector. Simulação jogada: `dev/playtest/leva40_sim.py` → `dev/playtest/leva40/transcript.md`.

## Os três casos

- **T000153:** Edric chama Hugo de "meu herdeiro", mas Dante foi nomeado herdeiro no dia 19 (F0092). O GM escreveu de
  memória de prosa. Ele corrigiu na ficção no T000155 ("meu filho mais velho"), mas a narração selada continuou errada.
- **T000157:** "em casa, daqui a uma estação"; a rota Solar–Wishiru é de 4 dias e a partida é no dia 20. O jogador leu o
  texto corrigido, e o disco ficou com o errado.
- **T000159:** o primeiro `turn add` só deu aviso e foi gravado; o GM reenviou o lote corrigido, que somou ao primeiro. O
  turno saiu com 2 eventos (E000217, E000218), 2 decisões do Hugo (a primeira com um fato inventado, "a mãe o mandava comer
  na cozinha") e o saber duplicado (K1227, K1228, K1232).

## Medição

- "herdeiro" nas 66 narrações gravadas da dante: 22 vezes, 1 errada (T000153). Títulos ("herdeiro", "visconde",
  "castelão", "primogênito"): 148. Até o T000102, "herdeiro" era mesmo o Hugo. Um detector de título acertaria 1 em 148,
  com os fatos em texto livre: ruído alto.
- Chave repetida (mesmo NPC decide duas vezes, ou dois eventos com o mesmo tipo, atores e lugar) no histórico aplicado:
  dante 4 turnos com NPC repetido e 6 com evento repetido em 155; klein 1 e 4 em 221. Quase todos legítimos (T000086,
  T000137, T000142, klein T000049). Uma recusa por duplicata travaria turno certo, por isso ficou de fora.
- A narração antiga é lida pela retomada (`gm/save_and_resume.md`: "as últimas linhas de turns/ (campo narrative)" para o
  estilo) e pela memória de prosa do GM. O erro selado volta.

## Pesquisa

- **Erros de consistência em história longa de LLM.** O ConStory-Bench (ACL 2026 Findings, "Lost in Stories: Consistency
  Bugs in Long Story Generation by LLMs", arXiv 2603.05890) acha os erros concentrados nas dimensões **factual e temporal**,
  no meio da narrativa. São exatamente os dois casos: o herdeiro (fato) e o prazo (tempo).
  <https://arxiv.org/abs/2603.05890>
- **Lorebook / World Info** (SillyTavern): a entrada só entra no contexto quando a palavra-chave aparece, e a própria
  documentação diz que isso não garante que o texto gerado a respeite. Fato estável fica mais seguro em entrada constante.
  O 📌 do `turn new` é a entrada constante de quem está em cena. <https://docs.sillytavern.app/usage/core-concepts/worldinfo/>
- **Errata em ficção publicada e TV:** a lista de errata vem desde o século XV, e a TV corrige no episódio seguinte ou por
  retcon. Os dois caminhos já existem aqui: a correção na ficção (T000155) e o `/retcon`. Faltava a errata do registro.
  <https://www.smithsonianmag.com/smart-news/typos-have-plagued-us-for-centuries-just-ask-the-publishers-who-printed-the-seventh-commandment-as-thou-shalt-commit-adultery-in-1631-180988353/>

## O que entrou

1. **Errata do registro selado** (decisão do autor): no `meta.retcon`, `event_amend` aceita
   `{"turn": "T…", "field": "narrative|npc_decisions[n].decision|events[n].summary", "old": "trecho", "new": "…", "reason"}`.
   Troca o trecho, que tem de aparecer uma vez (`AMEND_OLD`), guarda o antigo em `amended` do turno (com `seal_was`) e sela
   de novo. A errata de `events[n].summary` leva junto o mesmo evento no ledger enquanto o resumo dele for o do registro.
   O menu fica de fora (`AMEND_MENU`; decisão de 2026-10-19: a escolha vale pelo número). `amended` é campo do engine (o
   `turn add` recusa). Pedido do autor: a chave do trecho novo é `new` (no evento do ledger continua `value`, o campo inteiro).
   O autor escreveu `npc_decisions[].action`; o campo é `decision`.
2. **`turn reset <c> <T>`** (decisão do autor, entre "o turn add substitui o lote" e "turn reset"): o turno proposto volta
   ao começo com o mesmo id, relógio e revisão; rolagens, feitiços e oráculo ficam (o dado não rola de novo). A
   substituição automática ficou de fora porque o montador é feito para somar em vários lotes (os dados, depois a
   narração). A saída do `turn add` diz "somados ao que já estava (refazer: turn reset)" quando o turno já tinha pedaços.
3. **📌 guarda a posição** (decisão do autor): o fato que muda herdeiro, título, cargo ou casamento grava, no mesmo turno, a
   posição no `profile.fixed` de quem ela toca (`docs/state_format.md`, fora do orçamento das regras). O `turn new` já mostra
   o 📌 a cada turno para quem está em cena.
4. A saída do `turn add` mostra `@k<n> holder «retira K…»` para a retirada de saber (antes, `«»`; achado da simulação).

## O que ficou de fora

- Detector de título no `turn add`: 1 acerto em 148 (medição acima).
- `turn preview`: o `turn add` já mostra a auditoria antes do apply e o GM já tem o arquivo da narração; o erro foi de
  leitura.
- Recusa de pedaço duplicado: o histórico tem duplicatas legítimas (medição acima).

## Para a campanha (recado ao Grok)

O meta.retcon da simulação (T000160 na cópia) é o modelo: as 4 erratas, a retirada de K1227, K1228 e K1232, e o 📌 de Edric
e Hugo. Também ficaram velhos na ficha de Edric o `wants` ("escolher o herdeiro antes que o corpo escolha por ele") e a voz
("chama Dante de 'meu terceiro'"), que o Grok revê. O `scene.present` do T000159 lista Edric, Otto, Mila e Bastien numa cena
"a sós com Hugo".
