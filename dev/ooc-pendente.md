# OOC pendente do Dev (apagar quando o autor confirmar que colou)

## Leva 97 — dante_silbern (colar no chat de jogo da dante, depois da luta com as wyverns)

OOC: o engine mudou (leva 97, commit 1393798d). Três coisas novas travam o turno de cena, não o de combate:

1. Recompensa vencida recusa o apply (rules/rewards.json#overdue): com 20 turnos de cena ou 14 dias do feito, o turno de
   cena é recusado (REWARD_OVERDUE) até entregar (evento reward_of com a recompensa na ficha), marcar a data
   (agent_state/world.json#scheduled com reward_of) ou adiar UMA vez com motivo (set reward_deferred "<motivo>", +10 turnos).
   O E000297 (mantícora, A) já venceu; o E000338 (golem, S) vence em 8 turnos de cena. Resolva o E000297 no primeiro
   turno de cena depois da luta.
2. Fama devida rumor a rumor (rules/social.json#fame.due): rumor sobre o Dante que chega a uma região e não mexe na fama
   do nome que ele conhece avisa no turno seguinte e recusa a partir do 2º (FAME_OVERDUE), até gravar a fama ali ou
   quitar: set rumors '{"rumor": "R…", "fame_settled": "<motivo>"}' --append.
3. Casa × rei na fama (decisão do autor): os Quincy são a casa (names.Quincy guarda o que o grupo faz sob a marca); o que
   o Dante faz pelo nome ou pelo título ("o rei dos Quincy", "o líder dos Quincy") vai para a conta dele (regions). Rumor
   sobre o Dante que cita "Quincy" diz a conta: --as Quincy (a casa) ou --as Dante (ele). O engine fame mostra as duas.

Migração, num turno meta (turn new --type meta.ooc), um lote só:
set rumors '{"rumor": "R0006", "as": "Quincy"}' --append
set rumors '{"rumor": "R0008", "as": "Quincy"}' --append
set rumors '{"rumor": "R0005", "fame_settled": "pago em names.Quincy no T000158, antes da divisão entre a casa e o rei (leva 97)"}' --append
O R0007 (a cura do rei) fica com o Dante: quando chegar a Ars (dia 21), abra world/fame.json#regions.loc_ars, a primeira
linha da fama do próprio Dante, pelo público que ouviu (social.json#fame.gain). Rode o validate depois.

## Leva 98 (recado nº 31) — dante_silbern (colar junto com o da leva 97)

OOC: o engine mudou (leva 98). Marco de arco e retrato que se desenha:
1. O tratado do Vale é marco de arco (rules/progression.json#arc_milestone). Num turno meta.retcon:
   set event_amend '[{"event": "E000357", "field": "arc_milestone", "value": "fundacao", "reason": "o Vale do Freixo cedido em soberania é o primeiro chão do Lichtreich (recado nº 31)"}]'
   A crônica ganha a linha 🏛️. Não é degrau de poder (não libera Herança nem traço).
2. O Aden é de graça livre: quando o 🎁 do E000357 aparecer, a oferta de poder dele no rank A é a via da recompensa
   (gm/patron.md "De graça"). Faça a oferta no próximo turno com ele em cena.
3. Retrato (rules/narration.json#portrait): NPC adulto novo nasce com profile.marks (2+ detalhes só dele), ou o apply recusa
   (PORTRAIT_MARKS). Nas próximas aparições, Frida, Talia, Irma e Vera ganham profile.marks e o build reescrito em forma
   (peso, roupa que cede, como se move), sem a palavra do gosto ("extremamente grande" sai da ficha e da prosa). A Hilda só
   passa as marcas que já tem no appearance para o marks. Na reaparição, narre o que mudou e uma marca, não a ficha de
   novo. Nada de reescrever turno antigo.

## Leva 97 — klein_caelwyn (colar quando a mesa voltar)

OOC: o engine mudou (leva 97, commit 1393798d). Recompensa vencida recusa o turno de cena (REWARD_OVERDUE; o E000301,
feito B, já venceu: entregue, marque a data ou adie uma vez com set reward_deferred "<motivo>"). Fama devida rumor a rumor
(FAME_OVERDUE no 2º turno de cena depois da chegada; quitação com fame_settled). Migração num turno meta:
set rumors '{"rumor": "R0014", "as": "Wyn"}' --append
set rumors '{"rumor": "R0015", "as": "Wyn"}' --append
Depois, decida o R0013 (a audiência; renome 60 do herdeiro em Ars: grave ou quite com motivo) e o R0015 (o bando da
estrada leste, na conta do Wyn: grave ou quite). O OOC da leva 92 (texto no topo de dev/achados_feitos.md) também espera.
Leva 98: NPC adulto novo nasce com profile.marks (2+) ou o apply recusa (PORTRAIT_MARKS); quem já tem ficha ganha as marcas
pelo aviso, quando aparece (sem migração em massa). Marco de arco: rules/progression.json#arc_milestone.
