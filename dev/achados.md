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
- [DEV] 2026-11-05 · dante_silbern, ensaio do recado nº 22 numa cópia (T000135 da cópia) · **a fama sobe em Ars por rumor entregue há dias, e o rumor do campo nunca chega a Ars.** (1) `engine/apply_domain.py#_place_sourced` aceita qualquer rumor já entregue na cadeia da região com o mesmo nome: R0001 e R0002 (entregues em `loc_ars` no dia 8 e 9, como Quincy) liberam qualquer subida futura do renome Quincy em Ars; o +2 do duelo passou sem a notícia ter chegado. Esperado: conta o rumor nascido no lote na cadeia ou entregue *neste* turno (o tick), não o de antes. (2) O rumor nascido em `loc_campo_duelos_ars` (pai `loc_regiao_do_rei`) não tem `loc_ars` no `reach`: o primeiro alcance é a região do rei em 30 dias, embora o campo seja "ao norte de Ars" (social.json#fame.travel: dentro dos muros, horas; cidade vizinha, dias). Suspeito: o campo devia ser filho de `loc_ars`, ou a propagação não vê o vizinho. Medir antes nas três mesas.
