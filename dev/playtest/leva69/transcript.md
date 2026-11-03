# Leva 69: simulação do recado nº 18 numa cópia da dante

> Roteiro: `simular.py <worktree> <cópia de campaigns/dante_silbern>` (a mesa do Codex não é tocada; as duas NPCs são de teste, copiadas da ficha da Mira).

```
== 1. o OOC: profile.desire no Dante (meta)
   aplicado: True
   🔞: 🔞 tom adulto, sem nível (policies/content.md §2) · escravidão=present (24 cenas sem; em Ars: fato F0018) · violência=present (2 cenas sem; em Ars: fato F0011) · tragédia=present (24 cenas sem; ninguém gravado em Ars) · desejo de Dante Silbern: f; gosto: Dante sente preferência por mulheres adultas com seios extremamente grandes; associa essa preferência, como crença pessoal oriunda de uma referênc
== 2. NPC nova (Hilde, race_humano) pelo turn add:
   💗 npc_sim_hilde: o corpo do gosto do PC, d100 35 contra 30% (improvavel) → NÃO, mas: perto, sem chegar
   aplicado: True
== 2. NPC nova (Ayla, race_bestial) pelo turn add:
   💗 npc_sim_ayla: o corpo do gosto do PC, d100 72 contra 50% (incerto) → NÃO: o corpo da gente do lugar
   aplicado: True
== 3. o Mestre troca o dado:
   lote recusado: [DESIRE_ROLL_OVERRIDE] npc_sim_hilde: profile.desire_match é do dado do engine na criação da ficha; o Mestre não o troca nem o grava depois (rules/social.json#pc_desire)
== 4. romance do Dante com o Gerard:
   lote recusado: [DESIRE_ORIENTATION] cena romântica, íntima ou sexual do PC com npc_gerard, fora do profile.desire.attracted_to (f): o NPC pode desejar quem quiser, mas a cena não vira romance com o PC (rules/social.json#pc_desire)
```
