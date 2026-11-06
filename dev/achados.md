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

- **[DEV]** 2026-11-06 · dante_silbern/T000154 · Gerard e Pernida trouxeram casas para alugar em Ars, e `economy.json` não tem aluguel: só valor de compra (`acquisitions_gold.casa_urbana_simples` 30–80, `casa_boa_capital` 100–250 ouros) e hospedagem por noite. O GM rolou o valor na faixa e fixou o aluguel mensal = 7% do valor ao ano / 12 (1552 e 922 cobres/mês), gravado em `world/prices.json` com essa base. Esperado: uma linha de aluguel na tabela (por mês, por tipo de casa e região, com o adiantamento costumeiro), pesquisada e medida contra a régua (`purchasing_power_anchor`). Suspeito: `universes/mushoku_tensei/rules/economy.json#items` / `#acquisitions_gold`.
