# OOC pendente do Dev (apagar quando o autor confirmar que colou)

> 2026-11-07 (leva 106): a dante não tem OOC pendente. Os das levas 103 e 104 entraram no T000192 e o da 105 no
> T000194 (conferido no estado: gesto nas assinaturas, `barrier_over_others` na Blut Vene). Sobra só a klein.
> Leva 107: o OOC da dante (as tags das M0010–M0012) foi direto ao SESSÃO; o da klein está logo abaixo.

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
