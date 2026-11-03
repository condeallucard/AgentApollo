# Achados de engenharia — abertos

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito. Todo achado leva a etiqueta de quem o resolve (decisão do
> autor, 2026-10-31): **[DEV]** (engine, regra, teste: o Dev) ou **[Design]**
> (condução e narração do Mestre: o Designer responde).
>
> **Aqui só ficam achados abertos.** Achado novo entra no **fim** da lista.
> O Dev, ao resolver um, tira daqui e põe no topo de `dev/achados_feitos.md`
> com o commit; o jogo nunca escreve lá.

## Abertos

> **Piloto j3, parcial (T01–T12 de 30).** Atritos de gravidade 2 do jogador cego, agrupados. Fonte e
> evidência: `dev/playtest/rodada3/atritos.jsonl` e `relatorio.md`. **Sem trava desde 2026-11-02** (decisão do
> autor, `programa.md` §9): corrige-se já, com a auditoria conjunta do Dev e do Designer (`dev/recado-designer-1.md`).
> As levas A e B do plano (`dev/plano_motor_instituicao.md`) estão em `dev/achados_feitos.md`; falta o turno meta na cópia (plano §4.3).
- [DEV] 2026-11-03, jogo dante_silbern T000087: o GM pôs um curtidor "Otto" só na prosa, no `fact` e nas intenções de Pernida, sem ficha, e já existe `npc_otto` (carroceiro da taverna). O engine casou o nome em texto livre com `npc_otto`: `NPC_TIE_UNRECORDED` pede laço Pernida→npc_otto e o tick lista a iniciativa dele junto. O aviso só sai depois que o lote está montado, sem dizer que pode ser homônimo. Proposta: no `turn add`, nome próprio de NPC existente em `fact`/`know`/`--agent-state`/narração de turno que não cita aquele id em `mentions`/`present` → aviso `NAME_CLASH` ("Otto já é npc_otto: é ele? senão, outro nome ou ficha nova"). Contorno nesta mesa: dois Ottos (nome comum); o curtidor ainda não tem ficha.
