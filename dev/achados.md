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
> O motor de instituição (levas 66 e 68) e o turno meta da cópia (`T000016`) estão em `dev/achados_feitos.md`.

- 2026-11-10 · don_asura T000007 · **[DEV] o ⏳ checkpoint pede chat novo no primeiro turno de um chat novo** · O
  `turn new` do T000007 acusou «169 KB de turno (teto 120) desde o último cursor» e mandou sugerir chat novo, mas a
  conversa tinha acabado de começar: o peso era dos turnos da sessão zero (T000001–T000006, criação, feitos em outro
  chat). O jogador estranhou. Esperado: o cursor gravado no fim da sessão zero zera a conta, ou turno `creation.*`
  não pesa. Suspeito: `engine/memory.py` (a conta de KB perto de `checkpoint_kb`, ~l. 283–302).
