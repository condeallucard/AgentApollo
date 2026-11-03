# Leva 72: simulação (cópia da dante do commit 43aba4ee, 2026-11-03)

```
== 1. o T000087 de novo: Pernida apresenta o curtidor com o nome do carroceiro
   [NAME_CLASH] a prosa apresenta "um curtidor, Otto" como alguém novo, mas Otto já é npc_otto (Carroceiro responsável pela carroça de mantimentos deste contrato): se é ele, ponha npc_otto em mentions; se é outro, dê ficha a ele antes de narrar de novo, de preferência com outro nome (o mesmo nome em duas fichas confunde o jogador e o engine)
== 2. é o carroceiro mesmo (npc_otto em mentions)
   (sem NAME_CLASH nem NPC_TIE_UNRECORDED)
== 3. é outro: ficha nova 'Otto' no mesmo lote
   (sem NAME_CLASH nem NPC_TIE_UNRECORDED)
== 4. é outro, com outro nome: ficha nova 'Udo'
   (sem NAME_CLASH nem NPC_TIE_UNRECORDED)
== 5. o OOC da Vera: race_meio_daemon e CON 12
   (sem NAME_CLASH nem NPC_TIE_UNRECORDED)
   apply → True
== 6. validate depois do OOC: avisos de raça da Vera: nenhum | erros: 0
== 7. Pernida decide, ainda com o 'dormindo' da noite 9
   lote recusado: [ASLEEP_ACTS] npc_pernida dorme desde 'pouso na guilda noite9' e age, vê ou decide neste turno: acorde-o no lote (op remove npc_pernida conditions[id=dormindo] --reason "<o que o acordou>") ou tire-o de actors, witnesses e npc_decisions (rules/combat.json#conditions.dormindo)
== 8. a mesma decisão, acordando Pernida no lote
   [NPC_TIE_UNRECORDED] npc_pernida cita npc_otto na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op append relationships/npc_pernida edges '{"to": "npc_otto", "bond": 0-5, "attitude": "…", "wants": "…"}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem; se o nome é de outro, sem ficha, não grave laço falso: dê ficha a ele (o nome com dois donos deixa de casar)
== 9. o OOC do curtidor: ficha nova 'Otto' no lote, Pernida acordada decide 
   (sem NAME_CLASH nem NPC_TIE_UNRECORDED)
```
