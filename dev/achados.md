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

- **[DEV]** 2026-11-07 · dante_silbern T000207 · o turno meta da leva 107 (só `memory.amend`, menu null, sem cena),
  aplicado como o recado pedia, zerou `scene.pending_menu` e gravou em `scene.last_image` o texto OOC da narrativa.
  O menu em aberto do T000206 sumiu do recap, e o `--option N` do turno seguinte não teria de onde ler. Esperado: turno
  `meta.*` sem `menu` e sem `scene.*` não toca na cena (o menu e a última imagem ficam). Contornado com outro meta,
  o T000208, que serve o mesmo menu e a mesma imagem. Suspeito: o `apply` (gravação da cena) não poupa o turno meta.
