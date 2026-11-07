# Leva 102 — [DEV] do scene.present: o EVENT_OUTSIDE_SCENE nos turnos de vários eventos (2026-11-07)

Decisão do autor (07/11, pelo Designer): "Avisar só nos casos mais claros. Concordo com o Dev." Engine do worktree
`leva102`. Script: `RPG_ROOT=<worktree> python3 -X utf8 dev/playtest/leva102/sim102.py campaigns <cópia da dante>`.
O replay roda a regra nova sobre os turnos aplicados das duas mesas, com a cena de antes de cada turno reconstruída. A
jogada usa uma cópia da dante no ninho. Saída inteira:

```text
## 1. Replay nos turnos aplicados

dante_silbern: 145 turnos de cena; o aviso sai em 9 turnos (13 avisos em turnos de vários eventos, os novos)
   quem: [('npc_frida', 9), ('npc_rei_konrad', 7), ('npc_albrecht_guilda', 4)]
   T000091 (3 eventos): evento @1: npc_frida
   T000104 (4 eventos): evento @1: npc_albrecht_guilda
   T000106 (4 eventos): evento @0: npc_albrecht_guilda
   T000152 (3 eventos): evento @1: npc_albrecht_guilda
   T000152 (3 eventos): evento @2: npc_albrecht_guilda
   T000176 (4 eventos): evento @2: npc_frida, npc_rei_konrad
   T000177 (5 eventos): evento @0: npc_frida, npc_rei_konrad
   T000177 (5 eventos): evento @1: npc_frida, npc_rei_konrad
   T000177 (5 eventos): evento @2: npc_frida, npc_rei_konrad
   T000178 (2 eventos): evento @0: npc_frida, npc_rei_konrad
   T000178 (2 eventos): evento @1: npc_frida, npc_rei_konrad
   T000179 (3 eventos): evento @0: npc_frida, npc_rei_konrad
   T000180 (2 eventos): evento @1: npc_frida

klein_caelwyn: 161 turnos de cena; o aviso sai em 24 turnos (24 avisos em turnos de vários eventos, os novos)
   quem: [('npc_seraphine', 6), ('npc_liese', 5), ('npc_gerhardt', 3), ('npc_margit', 3), ('npc_thomas', 3), ('npc_osric', 2), ('npc_aurel', 2), ('npc_lorenz', 2)]
   T000007 (3 eventos): evento @1: npc_liese
   T000012 (2 eventos): evento @0: npc_osric
   T000014 (2 eventos): evento @1: npc_aurel, npc_gerhardt, npc_lorenz
   T000035 (2 eventos): evento @0: npc_margit
   T000035 (2 eventos): evento @1: npc_gerhardt, npc_tobi
   T000036 (5 eventos): evento @1: npc_hilda
   T000038 (2 eventos): evento @0: npc_margit
   T000043 (2 eventos): evento @1: npc_hilde_orsen
   T000049 (5 eventos): evento @1: npc_odilia
   T000050 (3 eventos): evento @1: npc_seraphine
   T000063 (2 eventos): evento @0: npc_thomas
   T000086 (2 eventos): evento @1: npc_lorenz
   T000110 (2 eventos): evento @1: npc_mirabel
   T000114 (2 eventos): evento @0: npc_seraphine
   T000119 (3 eventos): evento @1: npc_liese, npc_osric, npc_seraphine
   T000123 (5 eventos): evento @3: npc_thomas
   T000127 (3 eventos): evento @2: npc_margit
   T000161 (2 eventos): evento @1: npc_odilia
   T000171 (2 eventos): evento @0: npc_seraphine
   T000174 (2 eventos): evento @1: npc_gerhardt, npc_thomas, npc_walter
   T000197 (3 eventos): evento @2: npc_liese
   T000200 (4 eventos): evento @0: npc_aurel, npc_seraphine
   T000200 (4 eventos): evento @3: npc_liese
   T000226 (3 eventos): evento @2: npc_ulrich

## 2. Jogada numa cópia da dante
   cena: loc_labirinto_oeste · present: ['pc_dante', 'npc_gerard', 'npc_pernida', 'npc_rolf', 'npc_aden', 'npc_wyvern_crista', 'npc_wyvern_ferrao', 'npc_wyvern_cinza', 'npc_wyvern_ardosia', 'npc_wyvern_menor']
   ✅ T000190 Elo da guilda + Hilda no ninho, fora do present: ⚠️ [EVENT_OUTSIDE_SCENE] evento @1: npc_hilda não estava na cena antes nem depois do turno e sabe o evento inteiro: se estava lá, ponha em scene.present; se não, tire do evento (quem soube de longe vai num know com o que soube)
   ✅ T000191 só o Elo da guilda: sem EVENT_OUTSIDE_SCENE
   ✅ T000192 Elo + Hilda com o present: sem EVENT_OUTSIDE_SCENE
```

Leitura:
- **Já existia** o `EVENT_OUTSIDE_SCENE`, mas só no turno de um evento só (decisão do autor, 26/10: sem filtro, 63 e 31
  disparos de montagem e de recado de longe). O T000176 tem 4 eventos, e a Frida e o Konrad passavam.
- **A regra nova:** no turno de vários eventos, só conta o evento do lugar da cena depois do turno. O que acontece em outro
  lugar fica fora: a montagem, a estrada, e o Elo do T000181 (a Frida e o Albrecht falam da guilda; a cena é o
  labirinto). Quem é ator ou testemunha do evento do lugar e não está no `present` (nem antes nem depois) avisa, com o @n
  do evento. O PC e o patrono ficam fora, como antes.
- **Por que a testemunha entra,** apesar de a proposta dizer "só ator e decisão": a Frida do T000177 ao T000180 é só
  testemunha no palácio. Só com o ator, ela não saía, e era o caso exigido. A decisão (npc_decisions) não tem lugar: o
  T000181 dispararia pela Frida e pelo Albrecht na guilda, que são o Elo. O que separa o Elo do corpo é o lugar do evento,
  e não o papel.
- **A viagem** só descarta o turno de evento único, como antes. O T000176 chega ao palácio viajando, e o evento da
  estrada já fica fora pelo lugar.
- **Medida:** dante, 9 de 144 turnos de cena: a Frida e o Konrad do T000176 ao T000180 e o Albrecht na guilda (T000104,
  T000106, T000152). Os 9 conferidos na prosa estão todos em corpo ("Albrecht confere as marcas das caixas"). Klein, 24 de
  161; numa amostra de 6, todos em corpo (Margit "da porta", Seraphine bordando, Bertram mancando atrás, Lorenz).
- **Jogada:** o turno com o Elo da guilda e a Hilda no ninho fora do `present` avisa só o @1 (a Hilda). Só o Elo, nada.
  Com a Hilda no `present`, nada.
