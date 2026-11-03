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


- [DEV] [Design respondido: recado nº 19, rascunho] 2026-11-03, jogo dante_silbern T000085: `race_povos_demonio` existe no cânone (rótulo político das dezenas de povos "demônio", SM §43), mas não em `rules/races.json`; ficha nova (npc_vera_casa) dá UNKNOWN_RACE e o `pc_desire.chance` cai no default sem saber se é a raça certa. Dev: ou mapear o rótulo em races.json, ou o engine recusar o rótulo político na criação e pedir um povo concreto (teste que reprova e que passa). Também em T000083/84: o `op append relationships/... edges` com `attitude` livre é recusado por SCHEMA sem listar os valores aceitos na mensagem.
