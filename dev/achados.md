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

- **[DEV] 2026-11-09 · dante_silbern (autor, depois da leva 123) · o `PORTRAIT_FIRST_LOOK` obriga a prosa a copiar a ficha.** Na primeira aparição da adulta do gosto, o check exige na janela de 900 caracteres uma comparação do `portrait.comparison` («do tamanho de», «maior que», «como um», «N cm», a mão) **e** uma palavra de 5+ letras do `chest.size`/`chest.shape` (`engine/apply_narrative.py#check_first_look`). O caminho mais curto para passar é colar a frase da ficha, e é o vício que o autor cobra: «25 cm ou melões pequenos não é descrição, não gera visual», «fica o vício de sempre repetir a mesma coisa». Esperado (a decidir com o Designer): o check não pede comparação nem palavra da ficha; cobra a cópia (trecho longo igual ao `chest`/`build` na prosa) e a repetição (a mesma imagem para a mesma pessoa em aparições seguidas). Suspeitos: `check_first_look`, `portrait.comparison`, `TASTE_WORD_REPEAT` como molde.
- **[Design] 2026-11-09 · dante_silbern (autor) · a ficha do peito é uma frase pronta, e a prosa a repete em toda cena.** O autor (2026-11-09): quer escrita boa e concreta do corpo em si, não métrica («25 cm») nem objeto («melão», «laranja»), e a descrição muda com a cena (sol, escuro, roupa, gesto). Número na ficha só se ajudar o Mestre a escrever. Medido nesta leva: 5 de 8 `chest.size` da dante só têm objeto; os pesos por objeto («odre de vinho cheio», «cântaro cheio», «bilhas de água cheias») dão vários quilos por seio ao pé da letra. Esperado: a ficha guarda fatos (a proporção no corpo dela, onde ficam, o peso que se vê na postura e no pano, forma presa e solta, tom; o número só como régua do Mestre, nunca na prosa), e a prosa reescreve a cada cena pela luz, pela roupa, pelo gesto e por quem olha. Suspeitos: `rules/narration.json#portrait.chest` (`size` «com comparação variada»), `portrait.grade_to_form`, `policies/narration.md`.
