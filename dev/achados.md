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

- [JOGO dante_silbern T000089] O aviso NPC_TIE_UNRECORDED confunde o curtidor Otto (sem ficha) mencionado por Pernida com npc_otto, o carroceiro. Não criar relação falsa para satisfazer a heurística. Fichas de Gerard/Pernida também mantêm condição dormindo da noite9 apesar do retorno ativo já aplicado em T000087; conferir em desenvolvimento sem reescrever eventos.
