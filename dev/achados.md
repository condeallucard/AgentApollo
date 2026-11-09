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

- **[Design] 2026-11-08 · dante_silbern T000231–T000234 · recompensa esquecida até o jogador cobrar (a parte do Mestre).** O Silbern (E000437, feito S) foi gravado com `feat: true` e nenhuma recompensa foi proposta até o jogador pedir ("coloque as recompensas não pagas, você se esqueceu"; T000234, a Sombra do Silbern). A parte [DEV] foi feita na leva 118 (o `session review` lista o 🎁 do feito da sessão ainda no prazo; `FEAT_UNMARKED` no evento público de peso com o `feat` em branco; `tratados[].obrigacoes`). Esperado do Designer: no turno do feito, o Mestre propõe ao jogador a recompensa no rank do feito, ou marca a data da entrega, em vez de esperar o alarme (hoje só o fim da sessão e o prazo de 10 turnos cobram). Suspeitos: `policies/gm_conduct.md`, `.agents/skills/rpg-turn/SKILL.md`.
- **[DEV] 2026-11-08 · dante_silbern T000236 · o `op set … --from` com o `--from` depois do valor.** O SESSÃO, ao aplicar o OOC da leva 118: o `turn add` aceitou `op set <arquivo> <caminho> --from <arquivo>` com o `--from` depois do valor e não testou se ele lê o `--from` antes do caminho. Esperado: a ordem dos argumentos não muda o que se grava, ou a recusa diz a ordem certa. Suspeito: `engine/turns.py` (`_op`, o `rest`).
