# OOC pendente do Dev (apagar quando o autor confirmar que colou)

> 2026-11-08 (leva 116, recado nº 36): a dante tem o OOC abaixo (o autor cola no SESSÃO). A klein segue com os dela.

## dante_silbern: leva 116 (recado nº 36; colar no SESSÃO)

```
OOC: o engine mudou (leva 116, recado nº 36). O corpo sob a roupa mora no profile.body (pele, peito com aréolas: tom,
largura e forma; mamilos: tom e tamanho; ventre, pelos, marcas escondidas); o profile.build é só o corpo vestido.
A NPC adulta nova de um sexo do attracted_to do Dante nasce com o body (BODY_MISSING recusa, na mesma volta das marcas e
do outfit); a ficha antiga avisa quando aparece, sem body ou com body sem aréola ou mamilo, e você grava no turno em
que ela aparece (hoje são 18: Hilda e mais 17 sem body). A exposição em parte (pano molhado ou transparente, roupa
rasgada, decote que escapa) é content_flags exposicao, com exposed [quem fica exposto]: confere a idade e o body de
cada um e pede na prosa só a parte que aparece, tirada da ficha, sem catálogo. Prosa com aréola, mamilo ou seios nus
sem nudez, exposicao, sexual ou intimidade recusa (EXPOSURE_UNFLAGGED).
Migração, num turno meta (menu null):
1. Frida: o T000219 já gravou o body com as aréolas e os mamilos; tire-os do build, que volta ao corpo vestido:
op set npc_frida profile.build "Adulta de 26 anos, 1,72 m: ombros e braços firmes de quem carregou carga, cintura marcada, quadris largos e pernas musculosas de corredora; seios extremamente grandes, pesados e altos, que a fazem andar com os ombros um pouco para trás"
2. Hilda: o body tem os mamilos escuros e não tem aréolas; acrescente as aréolas (tom, largura e forma, coerentes com
os mamilos escuros e a pele clara) no body dela, com op set npc_hilda profile.body "<o body inteiro, com as aréolas>".
O T000218 fica como está: a cena não muda, só a ficha. Sem retcon. Sirva o menu em aberto igual.
```

## klein_caelwyn: leva 115 (colar na próxima vez que a mesa abrir)

```
OOC: o engine mudou (leva 115). Chave fora do formato num pedaço do turno (evento, fato, rumor, know, decisão, op)
agora recusa (SCHEMA) dizendo o nome certo; antes ia solta ao ledger ou sumia calada. Nesta mesa, o "source" dos fatos
(T000183–T000200: quem fixou o fato) sumia: é fact … --by <quem>. Chave errada no turno sai com drop <campo>[n].<chave>.
Sem retcon. Sirva o menu em aberto igual.
```

## klein_caelwyn: leva 114 (recado nº 35; colar na próxima vez que a mesa abrir)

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
