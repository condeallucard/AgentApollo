# Achados do Grok Bot (Demiurgo) — GM e auditor fora do Claude Code

> Diário de atritos do lado do GM quando o AgentApolo roda no Grok Bot.
> Constrói em cima de `dev/achados.md` (abertos), `dev/achados_feitos.md`
> (resolvidos) e `dev/playtest/rodada3/` (piloto j3, parado no T07 de 30):
> achado já registrado lá não se repete aqui, só se cita.
> Formato: data · campanha/turno · problema · sugestão (com arquivo).
> Branch: `mestre-grokbot`. Nada aqui é correção aplicada; o autor decide.

## Abertos

- 2026-10-17 · sessão zero · **`RETOMAR.md` é global, não por campanha.** O cursor aponta para
  `klein_caelwyn` (jogo local do autor). Uma segunda mesa (Grok Bot) que rode `/fechar` sobrescreve
  o cursor da outra. Sugestão: `RETOMAR.md` por campanha (`campaigns/<id>/RETOMAR.md`) ou um bloco
  por mesa, e o `fechar` escrevendo só no seu. Suspeitos: `.agents/skills/fechar/`, `RETOMAR.md`.
- 2026-10-17 · sessão zero · **Jogador pediu criação passo a passo; a regra só proíbe.** A Criação Express
  (`gm/character_creation.md` §2, SM XI-2) proíbe o formato pergunta-a-pergunta, mas não diz o que fazer
  quando o jogador pede esse formato. O GM teve de decidir entre a regra e a agência do jogador
  (AGENTS.md §14 põe agência acima de regras). Sugestão: uma linha em §2 dizendo se o pedido explícito
  do jogador libera o passo a passo (ex.: proposta em blocos de 2–3 decisões) ou se o GM explica e mantém.
