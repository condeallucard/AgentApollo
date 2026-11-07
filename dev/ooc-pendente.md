# OOC pendente do Dev (apagar quando o autor confirmar que colou)

## dante_silbern: levas 97 e 98 aplicadas (T000184, conferido em 2026-11-07)

A migração entrou inteira no T000184 (meta.retcon): R0006 e R0008 com `as: Quincy`, R0005 quitado, E000357 com
`arc_milestone: fundacao` (linha 🏛️ na crônica). Nada da klein entrou na dante. O que sobra é de jogo, e só um item
não tem aviso do engine. Colar depois da luta com as wyverns:

OOC: o que falta das levas 97 e 98, depois do ninho:
1. E000297 (mantícora, feito A) está vencido: no primeiro turno de cena depois da luta, entregue a recompensa, marque a
   data ou adie uma vez (o apply recusa o turno de cena até lá; o E000338, do golem, vence em 8 turnos de cena).
2. O Aden está na cena desde o T000183: a oferta de poder dele no rank A é a via do 🎁 do E000357 (gm/patron.md
   "De graça"). Faça a oferta no primeiro turno de cena com ele, depois da luta. Este é o único item sem aviso do engine.
3. R0007 (a cura do rei) chega a Ars no dia 162021: nesse dia, abra world/fame.json#regions.loc_ars, a primeira linha
   da fama do próprio Dante (o FAME_OVERDUE avisa).
4. Retrato: Frida e Hilda apareceram antes do OOC; na próxima aparição delas (e da Talia, Irma, Vera), profile.marks e o
   build em forma. Gerard, Pernida e Rolf também estão sem marks (o validate avisa): grave depois da luta, sem pressa.

## dante_silbern: leva 99 (colar já, no meio do ninho: nada trava a rodada em curso)

OOC: o engine mudou (leva 99), pelos dois achados do T000185:
1. Feitiço em alvo com CA: depois do cast … --turn, use attack --attacker <quem> --target <alvo> --cast c1 --turn <T>, um
   alvo por chamada (o mesmo c1 serve para as cinco wyverns; a mana já saiu no cast). O engine rola o acerto (o mesmo check
   de CON + rank vs CA, com a escala), o dano do cast com a folga, o ×1.1 do canto do nome para cima, e grava o PV com
   roll:<ids>*11/10. Não use mais roll + inc à mão para dano de feitiço. Quebra de Feitiço do alvo: --apara.
2. Rolagem já feita sem --why: turn add why r<n> "<fonte>" preenche a fonte sem rolar de novo (fica marcada why_late).
   Não edite o JSON do turno à mão para isso.
3. Encontro novo: depois que o ninho fechar (set active false), o próximo abre com create world/encounter.json com o
   objeto inteiro (id, active, round, order, participants, terms…); o create troca o fechado. Abrir campo a campo é
   recusado (ENCOUNTER_PIECEWISE). O ninho atual continua como está.
4. O Milagre do Gerard agora conta do T000183: 114 de dano no ninho = 1 degrau (o attack mostra). O dano do T000185 que
   você aplicou à mão está certo; não há migração.

## dante_silbern: leva 100, recado nº 32 (colar depois do ninho; o meta.config vale a qualquer hora)

OOC: o engine mudou (leva 100, recado nº 32 do Designer): o Grimório da Alma, a regeneração e as cópias da Pernida e o
Sankt Altar que rouba. Num turno meta, sem narração e com menu null:
turn new dante_silbern --input "OOC: leva 100 (recado nº 32)" --type meta.config
turn add, um lote:
op set pc_dante 'abilities.traits[id=grimorio_da_alma].effect' 'memoriza todo feitiço e técnica que vê; aprender ainda exige treino, mas nunca falta o manual. Com o Vislumbre, memoriza também o que é rápido, escondido ou ia sair; controle que ele já entendeu não o afeta mais'
op set pc_dante 'abilities.traits[id=grimorio_da_alma].mechanics' '{"memorize_on_sight": true, "memorize_unseen": true, "understood_control_immune": true}'
op remove pc_dante 'abilities.traits[id=grimorio_da_alma].narrative_only'
op set pc_dante abilities.grimoire '[]'
op set pc_dante 'abilities.heritage[name=Sankt Altar].effect' 'cinco orbes em pentagrama sobre o alvo (no cânone, o Altar da Usurpação): toma o poder do alvo de rank igual ou menor que o dele e o faz seu, e o alvo fica sem ele (o Ichibei perde o Preto e fica de cabelo branco); o feitiço ou a técnica no ar morre, e a mana vai para ele'
op set pc_dante 'abilities.heritage[name=Sankt Altar].mechanics' '{"steals_power": true}'
op set npc_pernida 'abilities.traits[id=o_progresso].mechanics' '{"adapts_to_sources": true, "copies_on_touch": true, "revives_at_zero": true, "clones_on_cut": true, "limits": [{"id": "corte_em_camadas", "condition": "contido", "means": "os nervos cortados em camadas cortam o controle (Mayuri)"}, {"id": "auswahlen", "kills": true, "only": "pc_dante", "means": "o Auswählen do Rei"}]}'
op set npc_rolf abilities.techniques '[{"name": "Roubo de Ritmo", "source": "marco:formação de Rei do Deus do Norte, antes da campanha"}, {"name": "Arsenal do Mundo", "source": "marco:formação de Rei do Deus do Norte, antes da campanha"}, {"name": "Xeque Sujo", "source": "marco:formação de Rei do Deus do Norte, antes da campanha"}]'
set menu null
Depois, no jogo:
1. Grimório: quando alguém usa técnica, feitiço ou forma de escola diante do Dante (o 📖 do turn new lembra), no mesmo
   turno: op append pc_dante abilities.grimoire '{"name": "<técnica>", "art": "<espada|disciplina>", "rank": "<rank>",
   "from": "<quem usou>", "event": "@<n do evento com o Dante em witnesses ou actors>"}'. Controle (prende, sela, muda
   corpo, mente, nome ou poder) leva "control": true: a primeira pega, depois o apply recusa a op com reason
   tecnica:<nome>, e você narra o efeito escorregando nele. Nada de entradas do passado, salvo se o jogador disser que o
   Dante viu algo nomeado antes.
2. Aprender o que memorizou: técnica com source "grimorio:<nome>" e um marco de treino da arte dela (engine train), sem
   tutor. O E000297 vencido recusa turno de cena quando os dias passam, então a mantícora sai antes do treino.
3. Pernida: o golpe que a zeraria a refaz (o attack já faz; à mão, inc +máx com reason renasce:o_progresso); só o
   Auswählen do Dante a mata. Dedo cortado em luta: turn add clone npc_pernida dedo (a cópia entra no encontro, do lado e
   na zona dela, e na cena); quando o encontro fecha pelo turn add, ela se desfaz sozinha. Fora de luta, a parte só volta.
4. Sankt Altar: no mesmo turno, op remove no alvo com reason sankt_altar:pc_dante e op append no Dante com
   "source": "sankt_altar:<alvo>" (o apply recusa se faltar um lado ou se o poder for de rank acima do dele); a marca da
   perda vai para o profile.appearance do alvo quando a cena a mostrar.
5. NPC com escola sem técnica agora avisa (SCHOOL_NO_TECHNIQUES): a ficha nasce com as técnicas da escola até o rank dela.

## klein_caelwyn: levas 97 e 98 (colar quando a mesa voltar; ainda não usado)

OOC: o engine mudou (leva 97, commit 1393798d). Recompensa vencida recusa o turno de cena (REWARD_OVERDUE; o E000301,
feito B, já venceu: entregue, marque a data ou adie uma vez com set reward_deferred "<motivo>"). Fama devida rumor a rumor
(FAME_OVERDUE no 2º turno de cena depois da chegada; quitação com fame_settled). Migração num turno meta:
set rumors '{"rumor": "R0014", "as": "Wyn"}' --append
set rumors '{"rumor": "R0015", "as": "Wyn"}' --append
Depois, decida o R0013 (a audiência; renome 60 do herdeiro em Ars: grave ou quite com motivo) e o R0015 (o bando da
estrada leste, na conta do Wyn: grave ou quite). O OOC da leva 92 (texto no topo de dev/achados_feitos.md) também espera.
Leva 98: NPC adulto novo nasce com profile.marks (2+) ou o apply recusa (PORTRAIT_MARKS); quem já tem ficha ganha as marcas
pelo aviso, quando aparece (sem migração em massa). Marco de arco: rules/progression.json#arc_milestone.
