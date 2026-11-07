# OOC pendente do Dev (apagar quando o autor confirmar que colou)

> 2026-11-07: o autor colou os OOCs da dante na mesa, ainda no ninho. A leva 99 já está em uso (T000186:
> `attack --cast c1`, reason `roll:…*11/10`) e saiu daqui. Os blocos das levas 97/98 e 100 são para depois do
> ninho: ficam até o turno meta da leva 100 e o primeiro turno de cena pós-luta aparecerem na mesa (conferir aí e apagar).
> 2026-11-07, fim do dia: a leva 100 entrou inteira no T000187 (conferido) e o ninho fechou no T000189. Os blocos da
> dante (97/98, 101 e as regras de jogo da 100) foram mandados à SESSÃO a pedido do autor: um meta agora para Gerard,
> Pernida e Rolf (marks, outfit, silhueta, apparent_age) e o resto no cursor da mesa. Conferir o meta e apagar as seções
> da dante; a da klein espera a mesa voltar.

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

## dante_silbern: leva 101, recado nº 33 (colar depois do ninho; junto do item 4 das levas 97/98)

OOC: o retrato mudou (leva 101, recado nº 33 do Designer): idade, silhueta e roupa.
1. Ficha nova de NPC adulto nasce com profile.outfit (o que veste agora: peças, material, cor, comprimento, calçado);
   sem ele, o turn add recusa (OUTFIT_MISSING), na mesma volta das marcas. Ficha antiga avisa na próxima aparição:
   grave o outfit no mesmo turno e tire a roupa do appearance e do build. A roupa da prosa vem só do outfit.
2. Quem entra em cena, e todos os presentes quando o local muda, saem na linha do turn add com "veste:": é essa roupa
   que a prosa usa.
3. Idade: a linha do NPC diz a idade (a Frida, 26). Raça que não envelhece como o humano, e quem passou do tempo de vida
   da raça, tem profile.apparent_age (número), e a linha mostra "aparenta ~N". Falta em Ilse, Sena, Talia, Gerard e
   Pernida (estes dois saem como "1000000 anos"): grave o número na próxima aparição de cada um
   (APPARENT_AGE_MISSING avisa).
   A Vera tem race_povos_demonio, que é rótulo político e não povo (o validate avisa UNKNOWN_RACE): na próxima aparição,
   escolha o povo dela (race_meio_daemon, race_daemon, race_migurd, race_superd ou race_mestico) e grave.
4. A Frida veste o branco dos Quincy desde o T000176. Na próxima aparição dela, grave no outfit a túnica branca dos
   Quincy, ajustada, com o cinto fechado logo abaixo do peito e as duas facas curtas. A calça e o calçado, o Mestre
   decide pela cena e grava. Tire o casaco de couro do appearance e do build. O sobretudo só entra se o jogador ou a
   cena o disserem.
5. Na prosa, a idade, a silhueta (músculo e gordura, a cintura contra os ombros e os quadris) e a roupa entram presas
   ao gesto, um ou dois traços por frase; nunca "A pele é… O rosto é…".
Junte ao item 4 do OOC das levas 97–98 (o retrato da Frida, da Hilda e dos outros): é uma aparição só para gravar as
marcas, o outfit, a silhueta e, onde falta, a idade aparente.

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
Leva 101 (recado nº 33): NPC adulto novo nasce com profile.outfit (OUTFIT_MISSING recusa, junto das marcas); ficha antiga
avisa quando aparece: grave o outfit e tire a roupa do appearance e do build. A linha de quem entra (e de todos quando o
local muda) traz "veste:". A Ithriel e a Nadia pedem profile.apparent_age (a Ithriel: 25, a ficha já diz "corpo de uns
vinte e cinco anos"); grave na próxima aparição de cada uma.
