# OOC pendente para o SESSÃO (klein_caelwyn) — levas 40 a 52 e a assinatura do poder

> A klein parou no T000226. Cole o bloco abaixo no SESSÃO quando voltar a ela.
> O Dev apaga este arquivo quando o SESSÃO aplicar.

```
OOC: o Dev mudou o engine em treze levas (40 a 52) e acrescentou a assinatura do poder. Leia antes do próximo turno:

RECUSAS NOVAS (travam o apply):
- EVENT_IMPORTANCE (leva 50): a peça event sem --importance 1–10 recusa o lote. A klein sempre grava (341 de 341), então
  nada muda no seu ritmo; a mensagem traz a escala se faltar.
- SCHEDULED_PAST (leva 50): agendado escrito à mão com day antes de hoje recusa; use turn add schedule +N|<data>.
- NPC_WANTS_UNCHECKED (leva 48, a que mais vai aparecer): NPC com objetivo ou intenção só decide se o que ele quer foi
  conferido com a história nos últimos 3 dias de jogo (rules/social.json#npc_in_scene.review_days). Ninguém da klein foi
  conferido ainda, então a primeira decisão de cada um pede a conferência. O 🫂 do turn new marca 🔎 quem precisa, com
  cada objetivo e há quantos dias ele moveu uma decisão. Para cada um que vai decidir: leia o knows dele, feche no mesmo
  turno o que a história já cumpriu ou tornou impossível (op set agent_state/<npc> goals[id=G…].status done; intenção
  nova em --agent-state) e ponha --checked na decisão (npc <id> "…" --checked). Exemplos medidos na klein: Thomas e Aurel
  ainda têm "o conselho do dia 9" como intenção no dia 18. Quem só está na cena e não decide não custa nada.
- ROLLS_UNSHOWN: turno de jogo com rolagem ou oráculo cuja linha 🎲/🔮 com o total não está na narração não sela. O
  turn add recusa o lote da narração e diz qual rolagem falta; ponha a linha no ponto da história.
- event_amend vazio recusa (set event_amend '' não passa mais).
- EDGE_DUPLICATE: uma aresta por par em relationships/; para mudar a que existe, op set edges[to=<id>].…
- NPC_ENTERING_UNREAD (turn add): quem entra na cena com plano gravado não decide no lote que o põe nela; mande
  antes o set scene.present, leia o 🫂 dele e depois a decisão.

O QUE ENTROU (leva 40):
- Errata do registro selado, só em meta.retcon aprovado: set event_amend '[{"turn": "T…", "field":
  "narrative|npc_decisions[n].decision|events[n].summary", "old": "trecho", "new": "…", "reason": "…"}]'. O menu fica de fora.
- turn reset klein_caelwyn <T>: o turno proposto volta ao começo (rolagens, feitiços e oráculo ficam). O turn add SOMA os
  lotes; para refazer, reset.
- 📌 guarda a posição: herdeiro, título, cargo e casamento vão para o profile.fixed de quem a posição toca, no mesmo turno.

O QUE ENTROU (leva 41):
- travel e time advance aceitam --training "quem:arte,…" (até 3 h por dia inteiro que passa): o treino na estrada e nos
  dias sem cena soma em training.<arte>.hours e vira semana do relógio (TRAINING_WEEK_DUE → engine train).
- know --label <rótulo> e npc --uses @<rótulo>: sem contar o @k<n>.
- O turn new e o recap mostram 📜 (as regras de mesa, se houver) e 🗣️ (a língua: pt-BR, sem vós nem "estar a +
  infinitivo"); a auditoria avisa LANGUAGE.
- Decisão de NPC em cena conta como aparição (rotação e patrono). O scene.time_label velho que o relógio desmente o apply
  refaz como "<período> do dia N".
- NPC_UNARMED: NPC com espada na ficha e sem arma no inventário avisa quando entra em cena. Na klein: Lorenz, Konrad,
  Thomas, Rolf e Hagen Brask.
- economy.json tem vestuário: roupa_simples 50–150 cobres, roupa_boa 500–1.500, roupa_nobre 2.000–10.000,
  roupa_gala_sob_medida 10.000–60.000. Dinheiro não tem lugar: onde está é ficção, e vira fato quando importa.

O QUE ENTROU (leva 42; só avisos, nada trava):
- O recap imprime o memory/narration_dna.md inteiro, e o turn new lembra (🎬) de relê-lo se a conversa foi resumida.
  Correção do jogador sobre estilo ou condução desta mesa entra no DNA, com o turno.
- 🎲 no turn new a cada 6 turnos de jogo seguidos sem dado, oráculo, ⚖️ nem ⚙️: cena com resistência pede check; o que
  a ficha do Klein passa sem dado mostra a ⚖️ do scale.
- NPC em scene.present com a ficha em outro lugar: o apply o põe no lugar da cena (SCENE_MOVED). O patrono fica.
- EVENT_OUTSIDE_SCENE: no turno de um evento só, ator ou testemunha que não estava na cena antes nem depois sabe o evento
  inteiro; ponha a pessoa em scene.present ou tire-a do evento.
- ARRIVAL_UNSCHEDULED: K com chegada ou compromisso no futuro ("chega amanhã", "em poucos dias") sem schedule; o mundo
  só traz o que está agendado (o PC sabendo: --agenda).
- O lance "avanço" da iniciativa cita o objetivo parado há mais tempo (não mais a 1ª intenção). Ordem ou pedido do Klein
  que um NPC aceita vira objetivo (op append agent_state/<npc> goals), não intenção.
- event_amend aceita "field": "actors"|"witnesses" (a lista que fica). --initiative e --consent são sinais sem valor.

O QUE ENTROU (leva 43):
- DC_HAND_CASUAL (trava o check): CD à mão para quem tem o atributo 18+ esconde o feito casual; a CD vem da tabela
  (--dc mundo:<rank>, social:<categoria>, vs:<quem> ou passive:<quem>:<ATR>).
- Feito casual = no mínimo "com sobra" (2 faixas) ou "escala" (3+), nunca limpo nem raspando. O check social do Klein
  sem etiqueta contra quem está 2+ faixas abaixo não dá mais CHECK_UNASKED: sai sem dado, com o 📐 e o ✨.
- 📇 no turn new: quem o jogador cita (na fala ou na opção do menu) e não está na cena nem no lugar dela, com onde está,
  o que quer e o último K sobre o Klein.
- AMEND_KNOWLEDGE: a errata de um turno avisa o K que ainda diz o que ela tirou; retire com
  set knowledge_changes '{"holder": "…", "retract": "K…", "reason": "retcon:<motivo>"}' --append.
- /salvar agora grava o cursor (python3 -m engine retomar --mode jogo --campaign klein_caelwyn --next "…"), e o retomar
  avisa quando o cursor é mais velho que o último turno.

O QUE ENTROU (leva 44; só avisos, nada trava; o Mestre trazia NPC atrás de NPC e o jogador só reagia):
- Reagir ao que um NPC trouxe não é o jogador escolher o arco. 🏠 Teto de iniciativa no turn new: 8 dos últimos 10 turnos
  de jogo com iniciativa de NPC; aí só age em cena quem tem prazo que vence agora, o resto espera ou vira montagem.
- 🚪 no turn new: 20 turnos de jogo no mesmo lugar (e a cada 10): uma opção do menu é saída (outro lugar, pular até o
  próximo compromisso, um fio parado), dizendo o que fica e o que anda sem o Klein.
- SKIP_SHORT: o jogador pediu para avançar ("pula", "até algo que me exija", "próximo dia", "skip") e o turno andou menos
  de 1 hora, ou não virou o dia pedido. O pulo só para no que não espera; iniciativa de NPC vira evento da montagem.
- THREAD_STALE enxerga o mistério sem intent.thread: quem os fatos do fio citam (about) em cena conta como cena do fio.
- Fechar um arco é um feito pela escala de quem ele afeta (feat_rank), sem nada acima de S.

O QUE ENTROU (leva 45, mestrar com motivo; pedido do jogador: reações sem sentido, prosa rasa, o Apeiron em toda cena):
- Modo de resposta curta do agente (ponytail) não vale em jogo (AGENTS.md §2): a narração segue policies/narration.md.
- Apeiron "presente": corpo sempre na cena, numa coisa pequena e muda, do jeito dele; FALA por gatilho (o momento toca o
  domínio, a agenda ou a personalidade dele; o Klein fala com ele; algo sério em jogo). Calado ainda é presente e conta
  como aparição. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do Klein. PATRON_CLOSING (auditoria)
  avisa quando ele está nos 2 últimos parágrafos em 3 dos 5 turnos; nos últimos 28 turnos ele fechou 25.
- Reação com estímulo (policies/narration.md §5): toda reação de NPC nasce de algo que ele percebeu e diz algo dele (o
  que quer, sabe ou teme; a voz da ficha), na ordem sentir → gesto → fala. Gesto à toa se corta ("a colher de Mirabel
  para a meio caminho", "um barqueiro recua sem saber por quê"). A reação ao Klein (CAR, fama) entra no que a pessoa já
  fazia; o mundo não para. Nem todo mundo é espirituoso: gente comum hesita, erra e fala do próprio assunto.
- O 🫂 mostra a voz da ficha de cada NPC (Ulrich bate a bengala para fechar a frase; Osric pigarreia antes de toda
  notícia): a fala sai nela, não na do narrador.
- Antes de escrever a decisão de quem ENTRA na cena, leia o que ele quer (o 🫂 de quem entra, knows, agent_state): a
  decisão segue o plano gravado, salvo motivo. Na simulação, o Ulrich quase escondeu o guarda que o plano dele mandava
  apontar ("começando por Karl").

O QUE ENTROU (leva 46): o 📐 do "com sobra" e da "escala" diz por onde sai a folga (social e presença mexem em gente;
  o corpo no mundo físico; vento, chão e luz só por poder), e o PATRON_STINGY diz como a bênção pequena sem pedido entra:
  pelo ato, no meio da cena, nunca no fecho.

O QUE ENTROU (leva 47):
- RECUSA NOVA: set location no turn add (o turno não tem lugar e nada se movia). A ficha anda com
  op set <id> location <loc>; o Klein e o grupo que viajam, com travel.
- Rotina de treino: quando o jogador declarar uma (quem, arte, h/dia, até 3), grave training.<arte>.routine na ficha;
  cada dia que fecha soma sozinho (aviso TRAINING_ROUTINE, uma linha), e o TRAINING_WEEK_DUE agora vem numa linha só.
  Pergunte ao jogador se o Klein (ou a Mirabel, pelo plano dela) tem rotina; só grave com o sim dele.
- Mesada: a casa paga a vida de quem é dela; dinheiro na mão é mesada que o chefe decide, gravada na ficha de domínio
  (mesadas) e paga no fechamento da estação (rules/domain.json#household). A do Klein (ordem do Gerhardt, 2 ouros por
  estação) só vai para uma ficha de domínio da casa Caelwyn com o OK do jogador; até lá, segue como está.
- NPC que mente ou manobra contra o Klein (oferta com segunda intenção) rola: check --actor <npc> --skill enganacao
  --vs pc_klein. Com a CON do Klein, quase sempre sai sem dado, com sobra, e ele vê a manobra.
- ROLLS_AT_END (auditoria do turn add): duas ou mais linhas 🎲/🔮 todas depois da prosa. O dado vai no ponto da história,
  e o desfecho vem depois dele.
- Duelo entre dois figurantes sem ficha em que o Klein não age (aposta, arena): rules/checks.json#contests.extras (o
  rank de cada um é fato; escala antes; d20 + bônus do rank com roll --turn).
- Marco nunca dá como técnica nova o que a obra de origem já faz (o que o Gojo faz no cânone é da herança e sobe por
  estágio): progression.json#milestones.origin_work.

O QUE ENTROU (leva 48):
- Turno composto só a pedido: o jogador manda 3–5 ações ou escolhe uma opção do menu que as junta (você pode oferecer
  uma assim). Nunca componha por conta própria só porque o Klein está acima das tarefas.
- Objetivo de NPC que a história cumpriu ou tornou impossível fecha no mesmo turno (status done) e leva o plano junto;
  o 🫂 e o lance de iniciativa param de citá-lo. O passo pending do plano agora aparece no 🫂 (o do Gerhardt, por
  exemplo: "Apresentá-lo ao camareiro-mor nesta estação"); confira se ainda vale.

CAMINHO ATÉ A REGRA (leva 48; nada muda na prosa nem no estado):
- Regra: python3 -m engine rules <assunto | CÓDIGO | arquivo#chave | arquivo.md §N>, no lugar de python3 -c json.load,
  grep nas regras e leitura de engine/*.py. Sem nada, ele lista o índice de situações; rode uma vez agora.
- Recusa: todo ❌ que um doc explica vem com 📚 <doc>. Leia o 📚 antes de abrir código.
- Memória: python3 -m engine find klein_caelwyn <nome ou id> no lugar de grep em turns/ e events/.
- O validate avisa POINTER_BROKEN se o DNA da mesa aponta regra que não existe.

TREINO (leva 49, decisão do autor): treinar com tutor de rank maior na arte dobra a folga do relógio: engine train
klein_caelwyn --actor <id> --art <arte> --weeks N --turn T… --tutor <quem ensina> (sem rank acima, TUTOR_RANK). O
autodidata rende assim sem tutor, e o reencarnado ganhou ×1,5 dos 10 anos em diante: o Klein treina ×3 sozinho, e o
⚙️ do train mostra cada fator. Quando o Klein ensinar alguém, a semana do aluno vai com --tutor pc_klein. Turno world.*
sem nenhum pedaço agora recusa (TURN_EMPTY); tick sem nada a gravar é time advance.

O QUE ENTROU (assinatura do poder; nada muda na campanha até você querer):
- Campo opcional abilities.heritage[].assinatura = {escala, cor, som}, cada um até 60 caracteres
  (rules/origins.json#origins.heritage.signature). Com ele preenchido, a narração do turn add que cita o nome exato do
  poder (ex.: "Jutsushiki Hanten: Aka") ganha a linha 🎨 <poder>: escala · cor · som, e o cast do poder também (com
  --power quando a disciplina tem mais de um, como a barreira). É lembrete para conferir antes do apply, não aviso.
  Preencha quando quiser, num turno meta.config: op set pc_klein 'abilities.heritage[name=<nome>].assinatura' '{…}'.
- O som da assinatura vai na ordem da cena, antes → impacto → depois (ex.: "zumbido cresce → estalo seco → eco curto");
  corte mudo e sino só no poder grande, senão viram bordão (rules/origins.json#origins.heritage.signature.som).

O QUE ENTROU (leva 50; recado do Designer; só avisos e linhas, nada trava além das duas recusas):
- ☠️ no combate: o attack cujo alvo é o Klein ou alguém do lado dele no encounter imprime a linha quando o PV cruza o
  maior golpe de um inimigo que ainda age, e a initiative diz "luta pela escala plena" com quem o Klein não vence sem
  dado. Diga ao jogador no OOC antes da decisão dele (pedido do autor: quem avisa a chance de morte é o Mestre).
- SKIP_FLOWS: turno que anda 1+ dia lista o que não tocou (trajetória de cada NPC de vínculo, finanças do PC, fama ou
  rumor); o que não mudou, diga na prosa.
- ⏳ sessão longa: passou de 50 turnos de jogo na sessão aberta, o recap avisa (session review, memórias vencidas,
  propor /salvar). A S0009 está no começo.
- O recap diz "MENU EM ABERTO do T… · último turno aplicado T…". turn new --option N copia o texto exato da opção N
  do menu (o --input soma). knows <c> <holder> --about <id ou palavra> --last N filtra o que alguém sabe.
- Sem você gravar, o engine põe na cena a última imagem (o último parágrafo narrado sem fala), a lembrança (o 1º
  evento) e o rótulo de hora pelo relógio, sem folga. O que você grava continua valendo. TIME_LABEL_CLOCK olha também
  a scene.situation que abre com a hora.

O QUE ENTROU (leva 51; recado nº 4 do Designer):
- Canto pleno e ritual pedem o verso: engine cast … --verso "…" (sem ele, CAST_NO_VERSE, antes de rolar). O verso vai
  ao registro e tem de estar literal na narração (VERSE_NOT_NARRATED; caixa e pontuação em volta não contam). Quem
  domina em silêncio encanta no pleno por padrão, então vale para quase todo feitiço do Klein sem --silent.
- gm_conduct.md §7: você faz o que é seu (mundo, NPC, regra, poder de fora adaptado, erro ainda não aplicado) e diz no
  OOC; fato que falta vai ao oráculo. Ao jogador, numa linha, só o que é do PC, a referência que você não reconhece e o
  que é dele (/retcon, sessão).
- O protocolo de dados e oráculo virou dois arquivos: gm/dice.md (fontes, teste, graus, quando não rolar) e
  gm/oracle.md (quem age, investigação, mistério, consulta). Turnos antigos que citam gm/dice_and_oracle.md ficam como
  estão.

O QUE ENTROU (leva 52; recado nº 1 do Designer, §1; e o nº 5):
- Mundo em camadas: o mapa político tem scale fixo (feudo, cidade, regiao, reino, mundo) e cada poder a ficha de
  poder: face (rosto com nome), wound (por que quer) e clock (o da facção, se o poder é facção; senão um clock próprio
  no mapa, que o tick anda; on_complete é o "se ninguém impedir"). A criação de campanha nova exige um poder de reino e
  um de mundo (WORLD_LAYERS recusa o creation.world). Na klein, o validate avisa WORLD_LAYERS: falta reino e mundo, e
  face e wound das duas casas. Regra em gm/governance.md (mapa político).
- Patrono de graça livre não paga pelo milagre nem pela Proteção do Patrono; o investidor segue pagando (gm/patron.md).
  O milagre continua raríssimo e a Proteção 1x por arco.
- Leva 64: o tom adulto está no AGENTS.md §13 e numa linha 🔞 do recap (cenas sem cada tema e quem o carrega em Ars).
  O theme_skip só vale num turno de cena e com alguém no estado que carregue o tema (THEME_SKIP_NO_SCENE,
  THEME_SKIP_NO_CARRIER), e adia 5 cenas em vez de zerar. NPC adulto em cena sem profile.build (o corpo vestido: uma
  linha de compleição e proporção) gera BUILD_MISSING; na klein, só o Osric.

NA CAMPANHA:
1. um turno meta.ledger, sem narrativa e com menu null, gravando em inventory.carried a arma que cada um dos cinco
   leva (item com "weapon"; espada, pelo que a ficha e o cânone dizem).
2. um turno world.seed, sem narrativa e com menu null, que semeia as camadas pelo cânone e pelo que a klein já gravou
   (nada inventado; o que faltar, oráculo): face e wound de fac_casa_caelwyn e fac_casa_valdric (o clock é o da
   facção); um poder de reino (a Coroa de Asura, com a rainha Ariel, que a klein já tem) e um de mundo do cânone
   (org_igreja_milis e o Cisma, MT-CAN-19, que a klein já tocou na audiência; ou org_sete_potencias), cada um com
   relation_to_pc, agenda, face, wound e clock {name, segments, filled 0, cadence_days, next_tick_day, on_complete}
   na escala da camada (reino em semanas, mundo em meses). Nenhum poder vem em direção ao Klein sem motivo gravado.
   O validate fica sem WORLD_LAYERS. Nada mais muda.
3. no mesmo turno meta.ledger do item 1, o profile.build do Osric (e de quem mais o validate listar), tirado da ficha e do
   que a prosa já mostrou.

Depois, sirva o menu em aberto igual.
```
