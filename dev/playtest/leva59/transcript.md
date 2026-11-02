# Leva 59 — replay dos 2 [DEV] da dante (T000039 e T000043)

Cópia isolada da `dante_silbern` viva (depois do T000043), engine da leva 59, em `%TEMP%/rpg-playtest-leva59`.
Antes: o `set events[0].witnesses npc_marta` caía em `TypeError`, e a faixa `{min, max}` derrubava o encontro com `ValueError`.
Na faixa invertida, os FAUNA_BAND seguintes são o efeito dela (o lugar cai na faixa do pai); o lote inteiro é recusado.

```
$ turn add: event + set events[0].witnesses npc_marta
✅ 2 pedaço(s) no T000044
   @0 social «Marta e Hans conversam na cozinha»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 9 da primavera de K450, noite
events[0].witnesses = ['npc_marta']

$ loc_labirinto_oeste.fauna_band: ['D', 'S'] → trocada para {min: D, max: S} e um encontro A no lugar
✅ 4 pedaço(s) no T000045
   @0 encounter «Uma segunda aranha desce no corredor»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 9 da primavera de K450, noite

$ o mesmo com fauna_band ['S', 'D'] (invertida)
❌ lote recusado; nada gravado no T000045
❌ [FAUNA_BAND_FORMAT] linha 1 (op set world/locations/loc_labirinto_oeste.json fauna_band '["S", "D"]' --by …): fauna_band ["S", "D"] não é faixa: ["D", "S"] ou {"min": "D", "max": "S"}, ranks de rules/fauna.json#rank_order, o menor primeiro; null herda do pai (world/locations/loc_labirinto_oeste.json)
❌ [FAUNA_BAND] E000071: monstro A acima da faixa E–D de loc_asura sem causa (SM §45) (events/S0001.json)
❌ [FAUNA_BAND] E000080: monstro A acima da faixa E–D de loc_asura sem causa (SM §45) (events/S0001.json)
```
