# Leva 97 — simulação numa cópia da dante e da klein (2026-11-07)

Engine do worktree `dev-leva97`; cópias de `campaigns/dante_silbern` (até o T000183, aplicado ao vivo durante a leva) e
`campaigns/klein_caelwyn` (até o T000228). Script: `dev/playtest/leva97/sim97.py <cópia> plain|ooc|defer|text|klein_ooc`.

## Dante

> Errata (leva 98): o "avisos: []" abaixo é defeito do script (lia `r.warnings`, e o resultado do apply é um dict, `r["warnings"]`); os turnos aplicaram, mas a lista de avisos não foi mostrada.

## 1. Turno de cena comum, sem migração
❌ [REWARD_OVERDUE] recompensa vencida: E000297 (A, 26 turnos) — entregue agora (evento reward_of com a recompensa na ficha: entrega garantida vale mais que elegante), marque a data (agent_state/world.json#scheduled com reward_of, até defer_max_days do feito) ou adie UMA vez com motivo (set reward_deferred "<motivo>": dá defer_turns turnos de cena, sem segunda válvula) (rules/rewards.json#overdue)
❌ [FAME_OVERDUE] fama devida: R0005 → loc_ars, 21 turno(s): world/fame.json#regions · R0006 → loc_ars, 7 turno(s): world/fame.json#regions — grave a fama desse nome na região (social.json#fame.gain, pelo público que ouviu) ou quite o rumor com motivo (set rumors '{"rumor": "R…", "fame_settled": "<motivo>"}' --append: o público já tinha ouvido, a trava do ignored_from) (rules/social.json#fame.due)
🗑️  T000184 descartado
## 2. OOC da leva 97 (turno meta)
✅ T000185 aplicado; avisos: []
## 3. O turno de cena com o adiamento único
✅ T000186 aplicado; avisos: []
## 4. O turn new seguinte
🎁 Recompensa devida (rules/rewards.json; algo que muda a ficha, no rank do feito): E000297 (A, 27 turnos; adiada no T000186: a mantícora se paga no Palácio: a Coroa tem o que dar, e o v…) · E000338 (S, 12 turnos; o apply recusa em 8 turno(s) de cena ou no dia 14 do feito, rules/rewards.json#overdue)
## 5. validate
⚠️  [REWARD_DUE] E000297 (feito A, há 4 dias e 27 turnos) sem recompensa do catálogo no rank: o mundo paga com algo que muda a ficha, não com eco; adiada no T000186: a mantícora se paga no Palácio: a Coroa tem o que dar, e o v… (events)
⚠️  [REWARD_DUE] E000338 (feito S, há 1 dias e 12 turnos) sem recompensa do catálogo no rank: o mundo paga com algo que muda a ficha, não com eco; o apply recusa em 8 turno(s) de cena ou no dia 14 do feito, rules/rewards.json#overdue (events)

Leitura: o turno de cena comum cai nas duas travas, e cada recusa diz a saída. O OOC marca o R0006 e o R0008 como da casa
(`as: Quincy`; a mudança de fama do Quincy no T000179, dia 20, já cobre o R0006) e quita o R0005, que pagou no Quincy no
T000158, antes da divisão casa × rei. O R0007 ("o líder dos Quincy curou o rei") fica com o Dante: quando chegar a Ars
(dia 21), o Mestre abre `regions.loc_ars`, a primeira linha da fama do próprio Dante. A primeira versão do adiamento gastava
também a válvula do E000338 (golem, ainda no prazo); corrigido: só a dívida que trava gasta a válvula (teste
`test_deferral_spends_only_the_valve_of_the_debt_that_blocks`).

## Klein

Antes: FAME_NOT_RECORDED de R0013 (nome verdadeiro, 47 turnos), R0014 e R0015 ("o Wyn", sem `as`, nascidos antes da regra
do nome) e REWARD_DUE do E000301 (B, 22 turnos: vencida). OOC em turno meta: `rumors [{"rumor": "R0014", "as": "Wyn"},
{"rumor": "R0015", "as": "Wyn"}]` → aplicado; sobram o R0013 (a corte; renome 60 do herdeiro: o Mestre grava ou quita) e o
R0015 (o bando da estrada leste, no Wyn), decisões do Mestre, e a recompensa B.
