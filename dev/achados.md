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

- 2026-11-11 · revisão Dev solicitada pelo autor · **P2 — cobertura de integração: a base de testes desliga travas por padrão.** `SandboxCase` usa `strict_rolls = False`, `review_wants = False`, `review_bonds = False` e `roll_temperament = False`, instalando mocks dessas verificações. Existem testes específicos que religam cada área; o cenário `CombatScenarioTest` também herda os padrões desligados. Isso é isolamento útil no teste unitário, mas não comprova a interação entre todas as travas no fluxo real. O esperado: preservar os testes unitários e acrescentar cenários curtos pelo montador e apply com todas essas verificações ligadas, cobrindo consulta, NPC novo, vínculo, combate e retomada. Não foi executada a suíte nesta revisão nem afirmado que ela falha. Arquivos: `tests/support.py#SandboxCase`, `tests/test_scenario.py`, `tests/test_turn_builder.py`. **[DEV]** Prioridade baixa após a revisão da leva 129; permanece aberto, fora desta leva.
