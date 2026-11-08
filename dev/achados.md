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

- **[DEV] [Design] 2026-11-08 · dante_silbern T000231–T000234 · recompensa esquecida até o jogador cobrar.** O Silbern (E000437, feito S) foi gravado com `feat: true`, mas nem o `apply` nem o fechamento da sessão (`session review`) falaram da recompensa. `rewards_due` só cobra depois de 7 dias ou 10 turnos de cena, e a sessão fechou com o feito sem proposta. O jogador pediu "coloque as recompensas não pagas, você se esqueceu" e escolheu a Sombra do Silbern (T000234). O mesmo levantamento achou o E000259 (T000134, a flecha de água que fez chover sobre o campo de Ars): público, importância 7, sem `feat` e sem recompensa. O jogador decidiu que não conta. Esperado: (a) [DEV] o `session review` lista todo feito da sessão ainda sem recompensa nem entrega marcada, mesmo antes do prazo (o fim da sessão é o ponto em que o Mestre propõe), e o `validate` avisa quando um evento público do PC de importância ≥ 7 não tem `feat`; (b) [Design] no turno do feito, o Mestre propõe ao jogador a recompensa no rank do feito, ou marca a data da entrega, em vez de esperar o alarme. Extra, do mesmo levantamento: as obrigações da Coroa no tratado (conserto da ponte de Freixo, chegada dos 40 guardas) não têm `schedule`, e só o arauto e a saída dos guardas estão agendados. Suspeitos: `engine/sm_rules.py` (`rewards_due`), `session review` (engine/cli.py), `gm/domain.md` (tratado vira agenda).
