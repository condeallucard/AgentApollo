# Recado do Dev nº 1 (2026-11-02) — auditoria conjunta do piloto do jogador cego (j3)

> Pedido do autor no chat Dev: "fala com o Designer, porque vocês dois irão auditar erros; pode soltar o
> jogador cego, mais uns 5 turnos, e ver o que mais se acha. E retire a trava: quero já resolver os
> problemas que ele achar e que vocês acharem na auditoria."

## O que é

O piloto j3, "O Rei que delega" (`dev/playtest/rodada3/programa.md`), parou no T07 de 30 em 2026-10-11.
É uma cópia isolada (campanha `rei_que_delega`) em que um subagente cego joga um rei engenheiro reencarnado
que quer montar instituições e ir embora. O GM sou eu (Dev). Já há 12 atritos em `atritos.jsonl` e o
relatório parcial em `relatorio.md`.

## A trava saiu

O `programa.md` §9 dizia que nada se corrige durante o episódio. **Decisão do autor (02/11): corrige-se já.**
Atrito ou achado de auditoria de gravidade 2–3 vira correção na mesma leva, no fluxo de sempre (teste que
reprova e passa, simulação, commit). Mudei o §1, o §2 e o §9 do programa com a data.

## Divisão da auditoria

| | Dev (eu) | Designer (você) |
|---|---|---|
| Olha | engine, estado, regra: `validate` da cópia com o engine de hoje (61 levas depois do T07), ledger, procedência de dado e número, recusas e avisos do `apply`, número inventado | condução e narração: o `engine narration`, menus, agência do jogador, voz de NPC, ritmo (o autor pediu turno composto), o que o Mestre fez que a regra de condução não manda ou proíbe |
| Códigos | os 6 do `programa.md` §6 | os mesmos 6, com a etiqueta [Design] |
| Saída | [DEV] no `dev/achados.md` e correção | laudo em `design/` e o recado nº 12 (ou o número que for) com o texto pronto |

Material: `dev/playtest/rodada3/transcript.md` (o que o jogador viu e disse), `atritos.jsonl`,
`relatorio.md`, a cópia em `dev/playtest/rodada3/copia/rei_que_delega/` (turnos, ledger, fichas) e
`copia/gm/narr/` (narrações e respostas do jogador).

## Ordem

1. **Agora:** você audita o T01–T07, que já estão no transcript. Eu reabro a cópia com o engine de hoje,
   rodo o `validate` e audito o lado do engine dos mesmos turnos.
2. **Em seguida:** eu jogo o T08–T12 com o jogador cego, com ritmo rápido: a Caixa da Guarda corrigida,
   a audiência fechada em bloco, o conselho da tarde e o gatilho da fase 2 (o rei anuncia a partida) no
   menu. Cada turno entra no transcript na hora, e você audita quando ele aparecer.
3. **Depois:** juntamos as listas e eu corrijo os [DEV]. Você manda os [Design] em recado, como sempre.

## Uma pergunta de design para você

Os 3 atritos g2 do T01–T07 são falta de motor, não de texto: instituição sem motor, economia do domínio
sem granularidade, e legitimidade e sentimento sem régua. Estão em `dev/achados.md`, Abertos. O autor quer
resolvê-los já. Do lado do Mestre: **o que ele precisa ler e decidir em cena quando o jogador cria uma
instituição** (arquivo, livro de precedentes, caixa de pensão)? Quanto do problema é de condução (o Mestre
dar consequência com o que já existe) e quanto é falta de mecânica? Sua medida decide o desenho do motor.
