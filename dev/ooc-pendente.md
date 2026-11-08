# OOC pendente do Dev (apagar quando o autor confirmar que colou)

> 2026-11-07 (leva 106): a dante não tem OOC pendente. Os das levas 103 e 104 entraram no T000192 e o da 105 no
> T000194 (conferido no estado: gesto nas assinaturas, `barrier_over_others` na Blut Vene). Sobra só a klein.
> Leva 107: o OOC da dante (as tags das M0010–M0012) foi direto ao SESSÃO; o da klein está logo abaixo.

## dante_silbern e klein_caelwyn: leva 114 (recado nº 35; colar na próxima vez que a mesa abrir)

dante:
```
OOC: o engine mudou (leva 114). (1) Interesse da NPC pelo PC: NPC adulta, do sexo do attracted_to do Dante, rola pelo
CAR dele (efetivo 30: provável 70, o "quer" até 23). A nova rola no turn add que a cria; a antiga rola uma vez, no turn
new ou turn add em que está na cena com ele, se nada sobre ele está gravado (vínculo 0–1, aresta dela sem wants, sem
romance, nunca em content_participants). A linha 💞 diz: quer (no mesmo turno, agent_state.trajectory.procura diz o que
ela procura nele e como), segura (trajectory.evita diz o que a segura), nota (só cor na conversa) ou nem nota. Na ficha
antiga, o interesse é o que já existia e não se mostrou: revela daqui em diante, sem retcon. Interesse não é romance e
não sobe vínculo. (2) profile.stance {admira, nao_suporta, teme}: uma coisa que alguém faz ou é. NPC nova nasce com uma
linha; a decisão movida por ela leva --stance <chave>, e nao_suporta/teme contra o Dante pedem humor novo e abrem o lance
dramatica com ele. O Carisma ganha o pedido e a stance fica. (3) agent_state.trajectory é {procura, evita, oferece} ou
"não definida"; texto solto novo é recusado. (4) Quem pesa com o Dante (vínculo ≥ 2, desire_match SIM, quer ou segura)
precisa de 2–3 profile.topics para decidir em cena: Irma, Talia, Vera e Wanda ainda não têm. Grave a stance das NPCs
principais (Hilda, Frida, Berta, Pernida, Elsa) na próxima vez que entrarem em cena. Sem retcon do que passou. Sirva o
menu em aberto igual.
```

klein:
```
OOC: o engine mudou (leva 114). O interesse da NPC pelo PC rola só para NPC de um sexo do profile.desire.attracted_to
do PC, e o Klein não tem profile.desire: hoje nada rola na mesa (nem o corpo do gosto). Pergunte ao jogador, fora da
cena, por quem o Klein se atrai e o gosto dele, nas palavras dele, e grave num turno meta (op set pc_klein
profile.desire '{"attracted_to": [...], "taste": "..."}'). Depois disso, o CAR efetivo dele (22: provável 70, o "quer"
até 17) faz NPC nova e ficha antiga sem nada gravado sobre ele rolarem: 💞 quer (no mesmo turno, trajectory.procura),
segura (trajectory.evita), nota ou nem nota; na antiga, revela-se daqui em diante, sem retcon. Também: profile.stance
{admira, nao_suporta, teme} na NPC nova e nas principais quando entrarem em cena (o Gerhardt é o caso: o que ele não
suporta no neto); decisão por ela leva --stance <chave>, e nao_suporta/teme abrem o dramatica com o Klein. Trajetória é
{procura, evita, oferece} ou "não definida". Quem pesa com o Klein precisa de 2–3 topics para decidir em cena: Aurel,
Ithriel, Kira, Konrad, Liese, Margit, Odilia, Seraphine e Thomas ainda não têm. Sem retcon. Sirva o menu em aberto igual.
```

## klein_caelwyn: leva 107 (colar quando a mesa voltar)

```
OOC: o apply da memória persistente mudou (leva 107). Ele descartava calado a chave fora do formato: o "about" das
M0082–M0085 (T000187, T000188, T000193, T000195) sumiu. Agora o item leva só kind, text, importance, status, related
(ids), events e tags (palavras que o engine find acha); outra chave recusa (SCHEMA). Num turno meta (menu null),
devolva os ids pelo amend, que só acrescenta:
set memory.amend '{"id": "M0082", "note": "about do T000187, descartado pelo apply antes da leva 107", "related": ["npc_kira", "pc_klein"]}' --append
set memory.amend '{"id": "M0083", "note": "about do T000188, descartado pelo apply antes da leva 107", "related": ["npc_lorenz", "npc_mirabel", "pc_klein"]}' --append
set memory.amend '{"id": "M0084", "note": "about do T000193, descartado pelo apply antes da leva 107", "related": ["pc_klein"]}' --append
set memory.amend '{"id": "M0085", "note": "about do T000195, descartado pelo apply antes da leva 107", "related": ["loc_erlen", "quest_b_salteadores_leste"]}' --append
Sirva o menu em aberto igual.
```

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
Leva 104 (fama de rumor): só a operação de fama que cita o id do rumor no reason o paga. Pela regra nova ficam devidos
R0001–R0005, R0007, R0008 e R0013 (antigos, pagos sem citar ou nunca), e R0014 e R0015 pagos na conta do Wyn sem 'as' (os
dois "set rumors ... as Wyn" acima resolvem). No turno meta da volta, para cada antigo: pague com operação que o cite ou
quite com motivo (set rumors '{"rumor": "R0001", "fame_settled": "<motivo>"}' --append); o turno de cena recusa até lá.
