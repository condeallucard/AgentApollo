# Achados do Grok Bot (Demiurgo) — GM e auditor fora do Claude Code

> Diário de atritos do lado do GM quando o AgentApolo roda no Grok Bot.
> Constrói em cima de `dev/achados.md` (abertos), `dev/achados_feitos.md`
> (resolvidos) e `dev/playtest/rodada3/` (piloto j3, parado no T07 de 30):
> achado já registrado lá não se repete aqui, só se cita.
> Formato: data · campanha/turno · problema · sugestão (com arquivo).
> Branch: `mestre-grokbot`. Nada aqui é correção aplicada; o autor decide.

## Resolvidos

- 2026-10-17 · `RETOMAR.md` global → resolvido no main (eb29a0a): um cursor por mesa em `campaigns/<id>/RETOMAR.md`.

## Abertos

- 2026-10-17 · sessão zero · **Jogador pediu criação passo a passo; a regra só proíbe.** A Criação Express
  (`gm/character_creation.md` §2, SM XI-2) proíbe o formato pergunta-a-pergunta, mas não diz o que fazer
  quando o jogador pede esse formato. O GM teve de decidir entre a regra e a agência do jogador
  (AGENTS.md §14 põe agência acima de regras). Sugestão: uma linha em §2 dizendo se o pedido explícito
  do jogador libera o passo a passo (ex.: proposta em blocos de 2–3 decisões) ou se o GM explica e mantém.
- 2026-10-17 · sessão zero (proposta do build Yhwach overpower) · **21 lacunas de regra** ao montar um build
  overpower com Herança conceitual. Detalhe e arquivos em `dev/grokbot_sessao0_notas.md`. As mais pesadas:
  (1) não há disciplina de mana pura/sem elemento, e o engine recusa poder de Herança fora da lista;
  (2) não há mecânica de absorver mana ambiente ou inimiga (só descanso recupera);
  (3) PC concedendo poder a NPC (Schrift) bate em intransferibilidade e `HERITAGE_NOT_PC`, sem campo de mana reservada;
  (4) o dial overpower não tem números (calibrado pela ficha do Klein);
  (5) `bonus_touki_pv` na fórmula de PV é ignorado pelo engine, e o piso 300 do rank Rei engole a fórmula;
  (11) as regras de conhecimento da vida anterior supõem a Terra, não outro mundo ficcional;
  (16) "orsted" é padrão bloqueado e as técnicas do Deus Dragão não estão registradas, então uma
  comparação pedida pelo jogador só pôde sair como *obra*. Custo: ~185 KB de regras lidos só para a proposta.
- 2026-10-17 · sessão zero · **Nome de NPC repetido entre campanhas.** O rascunho da proposta deu à mãe do PC
  o nome "Mirabel", que já é NPC da `klein_caelwyn`. Não é erro de regra, mas o guia `cult_nomes` não tem
  sorteio nem checagem de colisão. Sugestão: `engine canon get cult_nomes` sortear nomes, ou `validate`
  avisar nome igual ao de outra campanha.
- 2026-10-17 · revisão inicial (Chief) · **Críticas estruturais, ainda abertas.**
  (a) **Regras pesadas:** o caminho de leitura do turno tem ~176 KB depois da poda (1f9db2e: 189 → 175,8 KB),
  e só a proposta da sessão zero exigiu ~185 KB. Sugestão: um `gm/turno_rapido.md` de até 15 KB com o
  essencial e o resto sob demanda por índice.
  (b) **JSON do turno escrito à mão (~11 KB):** caro e propenso a erro (ver `HP_DERIVED` e
  `NPC_DID_NOT_PERCEIVE` no relatório do j3). Sugestão: subcomandos do engine que montam o turno
  (`turn add-op`, `turn add-npc`) para o GM não digitar o esqueleto inteiro.
  (c) **Modo dev misturado com o jogo:** AGENTS.md, skills e `dev/` convivem no caminho do GM. Sugestão:
  separar `AGENTS.md` em contrato de jogo e de desenvolvimento.
  (d) **Pool de dados sem uso:** `dice/pool.txt` é o terceiro fallback e nunca é usado. Sugestão: tirar do
  contrato ou documentar quando entra.
  (e) **Orientação espalhada** entre AGENTS.md, `gm/`, `policies/` e skills, com a mesma regra repetida
  em vários lugares. Sugestão: uma fonte única por regra e os outros arquivos só apontando para ela.
- 2026-10-17 · sessão zero (revisão do build) · **13 lacunas novas** (22–34 em `dev/grokbot_sessao0_notas.md`).
  As principais: escola criada fora do catálogo não tem mecânica nenhuma (CA, iniciativa, dano, aparar), e
  nenhum documento diz como criar uma; técnica não pode ter bônus de dano, só escola; `attack` não confere
  inventário (qualquer arma declarada funciona); aparar exige rank de espada; o dial `presente` proíbe
  "só voz na cabeça", mas o jogador quer telepatia; bênção não tem campo de estágio; bônus de CA de
  vários traços somam sem teto. **Suspeita de número:** o golpe pela Blut Arterie sai como 1d8 + 11d8 + 7
  (rank Rei de Terra somado ao dano da arma), um patamar que pode quebrar o combate. Conferir em
  `engine attack` com `heritage_strike` antes do primeiro combate.
