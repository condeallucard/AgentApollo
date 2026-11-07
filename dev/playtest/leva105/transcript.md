# Leva 105 — a cúpula Anhaben (achado dante T000193)

Réplica numa cópia da `dante_silbern` (rev 190, depois do T000193), apagada no fim.

## Antes: o validate da mesa

```
⚠️  [TRAIT_INCOMPLETE] traço 'blut_vene': anhaben_over_others fora do vocabulário (rules/origins.json#trait_mechanics)
```

## O turno meta do OOC

```
turn new … --type meta.config
op set pc_dante abilities.traits[id=blut_vene].mechanics '{"always_on_barrier": "barreira", "barrier_over_others": true}' --reason "OOC leva 105: …" --by rules
✅ T000194 aplicado → revisão 191
```

Depois: `validate` sem nenhuma linha do `blut_vene`.

## O golpe num aliado coberto (Rolf, espada Rei, contra Frida)

```
engine attack … --attacker npc_rolf --target npc_frida --weapon desarmado --cupula pc_dante
🗡️ npc_rolf → npc_frida: SUCESSO AUTOMÁTICO (escala)
⚙️ … escala: rei vs intermediario → auto_success
🛡️ o golpe pousa e para em Blut Vene (a cúpula de pc_dante sobre npc_frida; a mana é de pc_dante, sem reação (rules/origins.json#heritage.body_and_barrier.always_on_barrier.over_others))
⚙️ Blut Vene de pc_dante (barreira=imperial, traço blut_vene): golpe rei → 0 mana (rules/origins.json#heritage.body_and_barrier)
```

## Quem não tem a palavra

```
engine attack … --cupula npc_gerard
❌ [DOME] npc_gerard sem traço com mechanics.always_on_barrier e barrier_over_others: true (rules/origins.json#heritage.body_and_barrier.always_on_barrier.over_others)
```
