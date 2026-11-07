# Leva 95: o input do T000169 com o menu de 3 a 5

Recado nº 30. A cópia é o save `dante_silbern` no HEAD `85eda485` (até o T000166), com o T000167 reaplicado. O T000168
real foi descartado, então este é o estado em que o jogador escreveu o input do T000169. Na cópia, o turno é o
**T000168**. A cura saiu do `cast`. O lote passou por `turn add` e `apply` com o engine desta leva.

- Auditoria (`engine narration --turn T000168`): 100%, `MENU` ok com a livre no 4.
- `scene.json#pending_menu.free`: `4. Outra ação (descreva)`.
- `validate` da cópia: ok, sem `MENU_SHAPE`. Os 3 `POINTER_BROKEN` vêm da cópia, que não leva a pasta `gm/` do repo.
- Dia longo: depois do turno, a cópia tem 7 turnos de jogo no dia 19. O turno composto vale pelo T000169 e pelo
  T000170 reais. O 🚪 de `acelerado_total` vem no 8º, como os testes mostram.

Comparação com a mesa real: o T000169 parou na chegada com 5 opções. Duas eram rotina (curar Gerard, servir o
carneiro), uma era pedaço do que Rolf sabia ("Diga-me quanto"), uma era o Vislumbre e uma era fala. O jogador pediu
"essas informações de 1 a 4" no T000170. Aqui, a volta, a cura, o jantar e a resposta inteira de Rolf vêm no turno, e o
menu para na primeira decisão que só o PC toma: a taça.

## Input (palavra por palavra do T000169)

> Pernida. Guarde na memória o caminho até o ninho. Albrecht dirá quanto vale uma wyvern antes de nós sabermos. E faça um relatório porque a coroa pode querer saber que existem Wyvern embaixo de Ars e uma coisa desse tamanho, pode ser o que oferecemos para ter nosso território. Vamos usar de forma estratégica, se não, eles não tem mais ninguém para fazer isso. Voltem o carneiro espera vocês e o Ritual também.

## Resolução

Sem resistência: Pernida guarda o caminho (INT 22); a volta pelos andares limpos é montagem de duas horas; a cura de Gerard é rotina declarada fora de luta (cast c1); o jantar é rotina; Rolf diz o que um aventureiro S sabe (economy.json#quest_rewards, guild.json#reclassification) e a opinião dele sobre a Coroa. O Vislumbre, sempre aberto, só vê o núcleo pulsar igual. Para na decisão da taça.

## Narração

Dante não olha para a cabeceira da mesa. Tira a tampa da panela, e a cozinha se enche de cheiro de alho e gordura.

*Pernida,* diz pelo Elo. *Guarde na memória o caminho até o ninho. Albrecht dirá quanto vale uma wyvern antes de nós sabermos.* A tampa volta à panela. *E escreva um relatório. A Coroa vai querer saber que há wyverns a duas horas de Ars. Cinco, desse tamanho. Isso pode ser o que oferecemos pelo nosso território. Vamos usar com estratégia: eles não têm mais ninguém que faça isso.* E, mais baixo: *Voltem. O carneiro espera vocês. O ritual também.*

Na boca da escada, Pernida fecha os olhos uma vez, devagar, como quem vira uma página por dentro. Quando abre, já guardou os degraus, a saliência à esquerda, o ninho no meio e a fenda do outro lado.

— Papel — diz. — Vou precisar de papel.

Gerard repete a ordem do rei para Rolf e Frida em voz de praça, e a câmara devolve tudo duas vezes. Rolf escuta até o fim sem mexer o rosto e embainha a espada.

---

A volta é montagem. Os três andares de cima já estão limpos: a câmara da mantícora, os corredores mapeados, as teias velhas caindo em farrapos quando o elmo bate nelas. Frida faz o caminho calada, com a lanterna desembrulhada. Na estrada, o sol cai atrás deles e empurra as quatro sombras na direção de Ars.

🕰️ +2 horas, em montagem

A porta da frente se abre com um coice.

— Meu rei!

Gerard enche o corredor e depois a cozinha: sangue seco do nariz ao queixo, a armadura frouxa nas costuras e dois furos no peito ainda abertos. Põe o elmo do golem no chão de laje, e o ferro bate como um sino rachado. Pernida entra atrás com o núcleo nas mãos enluvadas, a brasa laranja pulsando na gaiola das correntes. Rolf para no batente e tira as luvas. Frida olha a panela, depois a garrafa de rolha encerada no meio da mesa, depois a panela outra vez.

Dante tira o avental, atravessa a cozinha e põe a mão espalmada no peito de Gerard, entre os dois furos.

— O que foi aberto por mim, por mim se fecha. Levanta inteiro, coração.

A luz sai da palma como água morna de uma bica e entra pelos furos. A carne fecha de dentro para fora; um estalo seco, a costela voltando ao lugar; o nariz endireita com um clique.

✨ Cura, avançado, canto pleno · 40 mana (4000 → 3960) · Gerard 146 → **300/300**

— Milagre! — Gerard abre os braços. — Eu tinha esquecido como é respirar sem assobiar!

---

Comem. O carneiro solta do osso só de encostar a colher; há pão de centeio, cebola assada na gordura, sal grosso numa tigela de barro. Gerard come três pratos e fala a cada um. Frida come rápido e de cabeça baixa. Pernida deixa o núcleo ao lado do prato.

O Vislumbre de Dante está aberto, como sempre, e passa pela brasa: nos próximos segundos ela pulsa, para, pulsa, e nada lá dentro acorda. O Vislumbre vê tempo, não o que a coisa é.

Rolf limpa o prato com o pão e apoia os antebraços na mesa.

— A Coroa paga para saber de uma coisa dessas a duas horas da capital. E paga mais para que ninguém mais saiba. — Um dedo. — Cartão S paga de cinquenta a trezentos ouros; é o papel da guilda em qualquer filial. O material costuma valer mais que o cartão. — Outro dedo. — O cartão de vocês era A. Quando o que se acha é maior que o rank, a guilda reclassifica pelo relatório e paga pela faixa nova. Aquele golem não era A. — Vira o copo vazio na mão. — E silêncio a Coroa não paga em ouro, que se conta e se espalha. Paga em terra, título, isenção. Se o senhor quer terra, cinco wyverns a duas horas da capital são coisa que se põe na mesa. É o senhor que escolhe quando.

— Relatório de guilda vai ao mestre da filial — completa, para Pernida. — Se ele achar que vale, ao palácio no mesmo dia.

Na cabeceira, Aden continua sentado, de olhos fechados, com a mão direita no joelho. A cadeira dele parece vazia para os quatro.

Os pratos estão limpos. A garrafa continua fechada no meio da mesa, e Frida olha para ela.

⚙️ Todos em casa, noite do dia 19. Gerard 300/300. Elmo no chão; núcleo com Pernida, para Albrecht. Pernida escreve o relatório das wyverns depois do jantar.

1. Abrir a garrafa e oferecer a taça a Rolf e a Frida: lealdade em troca de força, e a gota no copo de quem jurar.
2. Abrir a garrafa só para o brinde da vitória; a taça fica para quando Rolf responder, no fim da primavera.
3. Deixar a garrafa fechada esta noite e pedir a Pernida o relatório das wyverns antes de dormir.
4. Outra ação (descreva)
