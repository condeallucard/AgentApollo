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
> As levas A e B do plano (`dev/plano_motor_instituicao.md`) estão em `dev/achados_feitos.md`.

- [DEV] 2026-11-04 · j3 (`dev/playtest/rodada3/copia/rei_que_delega`) · **falta o passo 3 do `dev/plano_motor_instituicao.md` §4**: o turno meta na cópia que põe no estado o que as levas A e B criaram. As 9 instituições com dono, ganha/perde, regiões e fonte; a Caixa da Guarda migrada de `fundos` para `instituicoes[].fundo`; o trono de Thalmark; as fontes de renda com número; os rostos de Markien, Valdren e das casas antigas (o passo 2 da retomada do T13). Depois, o T13 do j3 (`dev/session-handoff.md` §3). O plano sai da árvore quando este item fechar.
