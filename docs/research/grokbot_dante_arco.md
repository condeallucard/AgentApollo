# Achado do Grok Bot: arco do GM inflado, dante_silverhawk T000001–T000208 (leva 44, 2026-10-27)

Fonte: `origin/mestre-grokbot` até `b0ff936` (`2b508c5` e `b0ff936`, aberto **GRANDE** de `dev/achados_grokbot.md`). O
Demiurgus relata: 208 turnos, 26 dias de jogo, o PC preso em casa reagindo; os fios da Clara e da ponte viraram Bastien,
castelão e Coroa, e nenhum fechou. O sistema já tinha a regra (`gm_conduct.md` §3 e §7) e o GM não cumpriu. Ele pede: (a)
`intent.thread` obrigatório ou inferido; (b) orçamento de turnos por fio com ponteiro de fim; (c) fio de iniciativa de NPC
preso à altitude da cena; (d) `PC_CAGED`; (e) recompensa de arco e uma faixa acima de S (S++). O autor pediu crítica e
referências antes de aplicar.

Decisões do autor (pop-up de 2026-10-27): entram o fio inferido para o `THREAD_STALE`, o 🏠 teto de iniciativa, o 🚪
saída no menu e o pedido de avanço honrado; **fechar o arco é um feito** (sem recompensa de arco nem S++); "reagir não é
escolher" fica em texto, com o 🏠 de trava. Simulação jogada: `dev/playtest/leva44_sim.py` →
`dev/playtest/leva44/transcript.md`.

## A correção do autor no meio da medição

A primeira leitura (minha) dizia que os fios nasceram na criação ou em turno de ação do jogador, e não por iniciativa do
GM. O autor corrigiu: "não tinha como sair; se eu saísse o mundo gira e eu poderia perder algo da história. Foi do GM, ele
criou o Bastien e depois ficou usando NPC, e eu tive que reagir"; e "se reação minha contar como iniciativa para criar
arcos, é complicado: o Mestre só jogou para isso". Os dados confirmam a correção:

- o registro do fio diz "turno de ação do jogador" (T000099, aceitar a troca do mago), mas aceitar o que o GM pôs na frente
  é reação, e no mesmo T000099 o jogador pediu "passe essa quest logo, não precisa ser composto". O fio novo
  (`thread_lacre_verde`) nasceu desse pedido de fechar;
- depois do T000099, **nenhuma** operação em `threads.json`: o arco cresceu (Bastien, Ansgar, Teo, a carta, a Coroa) nas
  cenas e nas decisões de NPC, fora da estrutura de fio. Nenhum orçamento ou escala gravada no fio teria visto;
- o motor real foi a iniciativa: nos últimos 30 turnos de jogo da dante, 18 tiveram decisão de NPC com `initiative`,
  contra o piso do config de 1 a cada 3.

## Medição (dante no `b0ff936`, 150 turnos de jogo; klein no disco, 169)

| Pergunta | dante | klein | Leitura |
|---|---|---|---|
| Turnos de jogo por dia de jogo | 6 | 10 | o ritmo em dias não é o defeito: a mesa de que o autor gosta é mais lenta |
| Maior corrida no mesmo lugar | 49 e 35 no solar | 15 a 20 no solar | a prisão em casa é real na dante |
| Menus nas corridas | quase só falas do mesmo instante | — | cinco falas para o mesmo instante não são cinco escolhas |
| Janelas de 10 com 8+ turnos de iniciativa (sem turnos de mundo) | 24 (T000116–T000205) | 0 | o teto separa as mesas |
| Pedidos de avanço cortados (< 1 h ou sem virar o dia pedido) | T000165 (50 min), T000184 ("próximo dia", 4h30) | T000195 (composto de 40 min, "para voltar ao skip") | |
| `intent.thread` | 26 de 150 | 3 de 169 | o `THREAD_STALE` é do mistério e só contava o que tinha o campo |
| Inferir o fio pelo `related` | 113 a 150 de 150 turnos | 167 de 169 | inútil: o `related` tem o PC, a casa do PC e o pai, que estão em toda cena |
| Inferir pelas pessoas dos fatos do fio | lacre verde: 12 cenas do Bastien, 1º aviso no T000127 | assassinos: 2 (Walter), nenhum aviso | preciso; o lugar de um fato (a estalagem) puxava 32 cenas e saiu |

Replay do `turn new` no histórico, com as regras finais: 🏠 dante 6 vezes (T000116, T000157, T000162, T000163, T000175,
T000192), klein 0; 🚪 dante 6 (T000038, T000054, T000067, T000068, T000185, T000199), klein 1 (T000136, a leitura dos
livros de K439); `SKIP_SHORT` dante 2, klein 1; `THREAD_STALE` do lacre verde hoje: 8 cenas mortas seguidas.

## O que entrou

1. **🏠 Teto de iniciativa** (`rules/social.json#initiative_ceiling`, `engine/turns.py#initiative_load`, `turn new`):
   nos últimos 10 turnos de jogo, turnos com iniciativa de NPC chegando ao dobro do piso do config (cadência 3 → 8 de 10).
   Aparece ao cruzar e a cada janela. Diz: iniciativa nova em cena só de quem tem prazo que vence agora, o resto espera ou
   vira montagem, o menu traz uma saída; responder ao que um NPC trouxe não é escolher o arco. Derivado do parâmetro da
   mesa (`npc_initiative_every_turns`), não de número da dante.
2. **🚪 Saída no menu** (`rules/narration.json#long_stay`, `engine/turns.py#stay_streak`): 20 turnos de jogo no lugar da
   cena (e a cada 10). O menu traz uma saída dizendo o que espera o PC e o que anda sem ele. É o remédio do "se eu sair
   perco a história": a saída com o custo dito, não a casa que prende.
3. **⏩ Pedido de avanço honrado** (`rules/narration.json#skip_request`, aviso `SKIP_SHORT` no apply): o padrão estreito
   ("pode avançar", "pula para", "até algo que me", "próximo dia", "skip", "passe … logo", "deixa a noite passar") no
   `player_input` ou em `skip_requested`, e o turno andou menos de 1 hora, ou não virou o dia pedido. O texto em
   `narration.md` §1-A: o pulo sobe para montagem e para só por decisão que só o PC toma e não espera, perigo ou o que ele
   nomeou; a iniciativa de NPC no meio vira evento da montagem. O padrão largo ("pula", "avança" soltos) pegava pulo de
   luta e fala. A simulação achou um defeito: o aviso saía "andou 0 min" num turno vazio (lote recusado); só olha turno
   com narração.
4. **Fio inferido para o `THREAD_STALE`** (`engine/validate.py#thread_anchors` e `turn_touches`; decisão do autor): turno
   de jogo sem `intent.thread` que põe em cena (presente, decide, age, é alvo, lugar) alguém só do fio conta como cena
   dele. Âncoras: o `related` e as **pessoas** do `about` dos fatos do fio (verdade, revelações achadas, fato com o id do
   fio em `about`/`tags`), menos o PC e o `related` de outro fio ativo. Sem campo novo: os fatos já gravam `about`.
5. **Texto**: `gm_conduct.md` §3 ("reagir não é escolher") e §7 (🚪, e fechar o arco é feito), `narration.md` §1-A e §6.4
   (cinco falas para o mesmo instante não são cinco escolhas), `agents/npc.md` (com 🏠, só quem tem prazo age em cena).

## O que ficou de fora, e por quê

- **(a) `intent.thread` obrigatório:** atrito em todo turno para servir a um alarme que é só de mistério; a inferência faz o
  mesmo trabalho sem o GM preencher nada. Pelo `related` puro, como proposto, marca quase todo turno (medido acima).
- **(b) orçamento de turnos por fio:** turno é a unidade errada (a klein faz 10 turnos por dia de jogo; o recrutamento
  Quincy, escolhido pelo jogador, durou dezenas de turnos) e o fio da dante nem foi tocado depois do T000099. O "ponteiro
  de fim" já existe: `on_complete` (relógio) e, no mistério, a verdade com as revelações. O que inflou foi a iniciativa,
  que o 🏠 mede.
- **(c) aviso de escala sem o sim do jogador:** a escala não é campo; o arco cresceu na prosa. Um campo `origin` não teria
  pego (o `threads.json` ficou parado). Fica a regra em texto com o 🏠 como trava, decisão do autor.
- **(e) recompensa de arco e S++:** decisão do autor: fechar o arco é um feito, com `feat_rank` pela escala de quem ele
  afeta (`rules/rewards.json#feat_rank`: local D, cidade C, região B, reino A, mundo S). A recompensa nasce por feito
  porque a história é ramificada (klein T000093). Uma faixa acima de "beira o divino" premiaria justamente o arco inflado
  pelo GM (SM §24, anti-inflação). O fechamento que o Demiurgus planeja "no teto, feito S" só é S se afetar o mundo; o
  castelão de Wishiru e a Coroa dão B ou A.
- **Treino dos Quincy "pelos dias do arco":** não é regra nova. O treino jogado em cena se registra com `engine train
  --weeks` quando a cena o mostra (T000167, T000175); o dos dias pulados, com `--training` no `time advance` e no `travel`
  (leva 41). Acerto retroativo sem cena que o mostre seria treino inventado.

## Referências

- The Alexandrian, "The Art of Pacing" (<https://thealexandrian.net/wordpress/31509/roleplaying-games/the-art-of-pacing>)
  e "Part 6: More Advanced Techniques"
  (<https://thealexandrian.net/wordpress/33796/roleplaying-games/the-art-of-pacing-part-6-more-advanced-techniques>): o
  ritmo da mesa vem de cortar o que não é escolha (o enquadramento duro pula a taverna irrelevante), mas o RPG não tem ação
  predeterminada; cortar demais decide pelo jogador. Base do `SKIP_SHORT`: o jogador pediu o corte, e o GM não cortou.
- Dungeon World, Fronts (<https://www.dungeonworldsrd.com/gamemastering/fronts/>, já em
  `docs/research/profundidade_gm_llm/tecnicas_de_mesa.md` §1): front de aventura tem 1–3 presságios e se resolve; os
  negligenciados avançam e geram problema novo, e as prioridades dos jogadores decidem quais avançam. O "ponteiro de fim"
  é o destino do relógio, que o `threads.json` já tem (`on_complete`).
- Blades in the Dark, Progress Clocks (<https://bladesinthedark.com/progress-clocks>): o relógio mostra o progresso, não
  dita o ritmo. Por isso o orçamento em turnos não entrou: ritmo é escolha do jogador.
- Gnome Stew, "Active vs Reactive" (<https://gnomestew.com/active-vs-reactive/>) e "Proactive and Reactive Gaming: the
  Dance" (<https://gnomestew.com/proactive-and-reactive-gaming-the-dance>); Kobold Press, "How can I get my players to be
  more proactive" (<https://koboldpress.com/pack-tactics-advice-how-can-i-get-my-players-to-be-more-proactive/>): a mesa
  só reativa é um contrato desencontrado; o GM que traz o problema à porta e devolve o jogador ao material preparado
  ensina a mesa a ficar no trilho. É o "reagir não é escolher".
- TV Tropes, "Kudzu Plot" (<https://tvtropes.org/pmwiki/pmwiki.php/Main/KudzuPlot>): fio que gera fio sem fechar; quanto
  mais fios, menos atenção a cada um.
- Mestre LLM: a tese "Large Language Models as RPG Game Masters" (UCLouvain,
  <https://thesis.dial.uclouvain.be/bitstreams/9230d30f-73ba-4144-9050-6af6a2568f4d/download>) aponta o controle da
  progressão da história em tempo real como o desafio central; "You Have Thirteen Hours in Which to Solve the Labyrinth"
  (<https://arxiv.org/html/2409.06949v1>) mostra que o mestre LLM sai dos trilhos das regras e do fluxo e que o remédio é
  controle fino por estado estruturado, não só prompt. É o caminho daqui: o aviso nasce do registro (iniciativas,
  lugar, tempo), não de pedir ao modelo que "evite inflar".
