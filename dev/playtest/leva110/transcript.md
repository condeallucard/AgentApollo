# Leva 110 — simulação numa cópia da dante_silbern (2026-11-08)

Cópia isolada (`RPG_ROOT` no scratchpad, campanha copiada do main com o T000211 proposto da mesa ao vivo).

## 1. `turn new --type meta.config` (antes: 7084 caracteres; depois: 882)

```
📝 T000212 criado: …/campaigns/dante_silbern/turns/T000212.json
🧭 Cabeçalho (…): 📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 22 da primavera de K450, manhã · 📅 …
🗂️ Turno de mesa (meta.*): sem régua, NPCs, lugar nem dívidas de cena; o próximo turno de jogo os traz
```

Na klein: 7369 → 422 caracteres.

## 2. O meta da migração (`turn add @batidas.txt` e `apply`)

```
✅ 8 pedaço(s) no T000212
   o turno já passa no apply
✅ T000212 aplicado → revisão 209
   arquivos: agent_state/world.json, entities/characters/pc_dante.json, events/S0004.json, scene.json, turns/T000212.json, …
```

Primeira tentativa: o resíduo da Blut Vene Anhaben tinha 61 caracteres e o lote voltou com `HERITAGE_SCHEMA`
(o teto de 60 vale para os campos novos); resumido, passou. No engine antigo o mesmo lote recusa todos os campos novos.

## 3. Turno de jogo que cita o poder

Narração `Dante ergue a mão e grita: — Sankt Bogen!` no `turn add`:

```
🎨 Sankt Bogen: arco do tamanho de uma cidade acima das nuvens · azul-ciano e branco; flecha de cristal serrilhado ·
zumbido agudo → estrondo, rugido de queda → corte mudo, sino · grita o nome; cai calmo ao lado da flecha · antes: uma
flecha sobe; acima das nuvens nasce um arco de cidade · impacto: flechas do tamanho de torres rasgam o céu; clarão no alvo
```

Turno descartado depois (só a 🎨 interessava).
