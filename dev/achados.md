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
- **[DEV] 2026-11-08 · dante_silbern T000240 · TASTE_WORD proíbe para sempre o que o autor queria só variado.** A leva 119 (recado nº 37 D) pôs `taste_words: ["extremamente grande"]` em Dante, e o apply recusa como erro qualquer ficha de outro (build, body, outfit) ou narração com a palavra (`engine/apply_narrative.py` `check_taste_word`; `rules/social.json#pc_desire.taste_words`, "nunca entram"). Palavra do autor, na mesa, depois de aplicado: "'extremamente grandes' você pode usar, mas você tava usando em todas [...] isso toda hora fica robotizado [...] pode usar, só não toda hora, toda vez." O defeito era a repetição (13 fichas com a mesma frase, e a mesma frase em toda cena íntima), não a palavra. Esperado, nas duas frentes que o autor separou:
  1. **Prosa:** a palavra pode ser usada; o engine pega a **repetição**, por exemplo quando ela aparece em turnos seguidos ou mais de uma vez na mesma cena. Isso fica no lugar da recusa de hoje.
  2. **Ficha:** "extremamente grandes" pode estar no build e no body, **mas nunca sozinha**. Palavra do autor: "tem que ter mais na ficha do que só 'extremamente grandes' robotizado como era". A ficha com o gosto precisa ter **descrição maior e algo único daquela pessoa no peito**. O autor deu exemplos: um sinal no peito, a NPC que gosta de exibir o decote, a exibicionista. Pode ser também uma marca, um jeito de vestir ou de se mexer, a forma (o volume contra a mão, o pano que estica, o peso no passo). O apply recusa a ficha **nova ou tocada** em que o peito do gosto é só o rótulo, sem forma e sem traço próprio. Sugestão de régua: o rótulo conta como zero, e precisa de pelo menos uma forma e um traço único ligado ao peito, em `profile.body`, `profile.marks` ou `profile.personality`. Também vale um aviso quando a mesma frase de forma se repete em várias fichas.
  O nome dos códigos, o grau (erro ou aviso) e a régua são decisão do Dev, medidos nas fichas da dante. Nota: no T000240, as fichas de Frida, Irma, Tália, Liesel e Elin foram reescritas sem a palavra para passar no apply. A forma de cada uma ficou e não precisa voltar; com a regra nova, cada uma ainda pode ganhar o traço único na próxima vez que aparecer.
- **[Design] 2026-11-08 · dante_silbern · o retrato do gosto ficou robotizado.** O Mestre descrevia toda mulher do gosto de Dante com a mesma frase ("seios extremamente grandes"), na ficha e principalmente nas cenas íntimas. O autor pede variedade, não proibição: a palavra pode aparecer às vezes; o normal é a forma de cada corpo (o volume contra a mão, o pano que estica, o peso no passo, o que muda na roupa e no movimento) e o que só aquela pessoa tem. Esperado do Designer: a condução da variedade no retrato e na cena íntima (por exemplo, a mesma imagem não se repete na mesma cena nem em duas fichas seguidas), junto com a regra do [DEV] acima. Suspeitos: `policies/narration.md` §5 (retrato), `rules/narration.json#portrait`.
