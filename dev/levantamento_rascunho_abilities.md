# Levantamento: o abilities.* do rascunho no comando do mesmo turno (leva 381)

Achado do DEV shaka_tenshinkage T000064: `cast --caster npc_sasuke --discipline katon` recusou AFFINITY_MISSING; o Mestre pôs
`op set npc_sasuke abilities.affinity ["katon","raiton"]` no rascunho e o cast seguiu recusando. A regra que falhou: o cast lia a
ficha gravada e copiava do rascunho só as disciplinas (`magic.with_staged_disciplines`, leva 281); o check e o attack (`checks._who`)
não copiavam nada. Mesma família da leva 376 (a máscara do próprio turno).

Mudança: `rules.staged_abilities` aplica à ficha, pelo `ops.apply_op` do engine, os ops do turno aberto no abilities.* de quem age
(afinidade, disciplinas, técnicas, arte); o cast, o check, o attack e a tropa leem por ele. PV e mana ficam de fora (o cast e o attack
descontam o gasto do turno por conta própria). O op que não aplica fica para o apply recusar. Aviso novo AFFINITY_UNSET (validate,
uma linha): ficha com disciplina de natureza (rules/magic.json#affinity.paper) e sem abilities.affinity.

| caso (cópia da shaka e testes) | antes | depois | conta |
|---|---|---|---|
| Kakashi (raiton S), afinidade posta no turno, cast raiton C | AFFINITY_MISSING | roda, afinidade ×0,75 | a da regra |
| Shin com o rank da arte posto no turno (D → A), check agarrar | rank taijutsu=D | rank taijutsu=A | a da ficha do turno |
| o mesmo turno com inc de PV | — | o PV não muda no check (só abilities.*) | igual |
| fichas da shaka com natureza e sem afinidade | só no cast, no meio da luta | AFFINITY_UNSET: Danzō, Hiruzen, Kakashi, Kurama | — |

O databook do Naruto (canon/characters/databook.json) tem a natureza do chakra em 2 de 155 personagens: o Mestre grava pela obra,
avisado antes da luta. A mesa não foi tocada.

OK do autor: 2026-12-31, no pop-up, "Sim, os três (Recomendado)".
