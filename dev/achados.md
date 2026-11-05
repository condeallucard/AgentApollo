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

- **[DEV] [Design]** 2026-11-05 · dante_silbern/T000139 · O jogador estranhou o nome do local `loc_casa_prazer_ars`, "Salão da casa de prazer em Ars": parece que a casa é *a* casa de Ars, a única da cidade, embora o `state` dissesse que é "a mais próxima da guilda". O GM deu nome próprio no turno (Lanterna Vermelha, F de T000139). Esperado: um lugar que é instância de um tipo comum numa cidade (casa de prazer, taverna, ferraria, templo) nasce com nome próprio. Um nome que é só tipo + cidade passa a impressão de lugar único. Suspeito: criação de `world/locations/*.json` (op create loc_, `gm/turn.md`). Proposta: aviso `LOC_GENERIC_NAME` quando `name` é só tipo + nome do pai. O Designer decide se isso entra na condução.
- **[DEV]** 2026-11-05 · dante_silbern/T000138–T000139 · O `PATRON_CLOSING` acusou "Aden fecha a cena" em turnos em que o parágrafo dele era o penúltimo, e o último parágrafo antes do menu era do mundo (lavadeiras e rua no T138; Elsa, Ilse e carregador no T139). Pode ser falso positivo da janela do fim. Esperado: acusar só quando a última imagem ou fala antes do menu é do patrono. Suspeito: o detector de `rules/origins.json#patron.closing` na narração.
