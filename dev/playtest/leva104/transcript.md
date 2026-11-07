# Leva 104 (achado dante T000191: fama de rumor) — simulação numa cópia da dante (2026-11-07)

Engine do worktree `leva103` (branch `dev/leva104`); cópia de `campaigns/dante_silbern` no T000191.
Script: `RPG_ROOT=<worktree> python3 -X utf8 dev/playtest/leva104/sim104.py <cópia>`. Saída inteira:

```text
## 0. A fama devida pela regra nova
   📢 R0001 (como Quincy) → loc_ars, 134 turno(s): world/fame.json#names.Quincy.regions.loc_ars
   📢 R0002 (como Quincy) → loc_ars, 117 turno(s): world/fame.json#names.Quincy.regions.loc_ars
   📢 R0003 (como Quincy) → loc_ars, 32 turno(s): world/fame.json#names.Quincy.regions.loc_ars (pago só em <nome verdadeiro>: troque a conta do rumor, set rumors '{"rumor": "R0003", "as": "<nome>", "as_why": "<motivo>"}' --append)
❌ [FAME_OVERDUE] fama devida: R0001 (como Quincy) → loc_ars, 134 turno(s): world/fame.json#names.Quincy.regions.loc_ars · R0002 (como Quincy) → loc_ars, 117 turno(s): world/fame.json#names.Quincy.regions.loc_ars · R0003 (como Quincy) → loc_ars, 32 turno(s): world/fame.json#names.Quincy.regions.loc_ars (pago só em <nome verdadeiro>: troque a conta do rumor, set rumors '{"rumor": "R0003", "as": "<nome>", "as_why": "<motivo>"}' --append

## 1. O turno meta do OOC
✅ T000193 (meta.config) aplicado; avisos: []
   R0003: as=None, as_changed=[{'from': 'Quincy', 'to': None, 'day': 162020, 'turn': 'T000193', 'reason': "'o líder dos Quincy' é o Dante pelo título (social.json#fame.names); pago na conta dele no T000191"}]
✅ T000194 (explore.look) aplicado; avisos: ['REWARD_DUE']

## 2. Rumor novo com o título na conta dos Quincy
❌ [RUMOR_NAME] rumors[0] cita 'o líder dos Quincy', o PC pelo título, com --as Quincy: o título é da conta dele (--as com o nome verdadeiro) ou diga por que é do grupo (--as-why "o feito é do Gerard") (rules/social.json#fame.names.title)
✅ T000196 (social.talk) aplicado; avisos: []
```

## Medida (o pagamento só pela operação que cita o rumor)

- dante: devidos R0001 e R0002 (pagos pelo público direto no T000024 e no T000044, antes de o reason citar rumor) e o
  R0003 (pago na conta do Dante no T000191, marcado Quincy); o turno meta do OOC zera os três;
- klein: devidos R0001–R0005, R0007, R0008 e R0013 (antigos, sem citação), R0014 e R0015 (pagos na conta do Wyn, sem
  'as': o OOC da leva 97, ainda pendente, os marca); a klein está parada e cola o OOC quando voltar;
- demo_roa: 0.
- Título do grupo nos rumores ("o/a <palavra> dos <grupo>"): dante R0003 (errado, as: Quincy), R0004 (misto, duelo do
  Gerard e o líder curando: a conta Quincy fica, com o motivo, se o Mestre quiser marcá-lo de novo), R0005 e R0007 (sem
  'as', já na conta do Dante). Klein 0.
