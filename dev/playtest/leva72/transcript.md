# Leva 72: simulação (cópia da dante em 2026-11-03, commit 6f64bf92)

```
== 1. o T000087 de novo: Pernida apresenta o curtidor com o nome do carroceiro
   [NAME_CLASH] a prosa apresenta "um curtidor, Otto" como alguém novo, mas Otto já é npc_otto (Carroceiro responsável pela carroça de mantimentos deste contrato): se é ele, ponha npc_otto em mentions; se é outro, dê ficha a ele antes de narrar de novo, de preferência com outro nome (o mesmo nome em duas fichas confunde o jogador e o engine)
== 2. é o carroceiro mesmo (npc_otto em mentions)
   (sem NAME_CLASH)
== 3. é outro: ficha nova 'Otto' no mesmo lote
   (sem NAME_CLASH)
== 4. é outro, com outro nome: ficha nova 'Udo'
   (sem NAME_CLASH)
== 5. o OOC da Vera: race_meio_daemon e CON 12
   (sem NAME_CLASH)
   apply → True
== 6. validate depois do OOC: avisos de raça da Vera: nenhum | erros: 0
```
