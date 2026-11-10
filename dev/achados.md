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

- **[DEV]** 2026-11-10 · campanha nova do Don (sessão zero, antes do `engine new`) · o
  jogador (o autor) pediu para a mesa: **fama instantânea** (o feito do PC vale para o
  mundo inteiro no mesmo turno, sem viagem de rumor) e **obra de domínio do PC em no
  máximo 2 turnos** (campo, vila inteira por magia; a logística vira narrativa; o que
  não existe no mundo, o Grande Sábio cria), **só para o PC**, não para NPC nem facção.
  O engine não tem chave de `config` para isso: `social.json#fame.travel`/`sourcing`
  (FAME_UNSOURCED pede evento ou rumor entregue na região) e o ciclo de projeto de
  `domain.json#season_cycle` seguram o tempo. Esperado: chave de campanha (por ex.
  `config.fame_instant` e `config.domain_build_turns: 2`, só `actor` = PC) que o
  `apply` e o `domain` respeitem; até lá, regra de mesa em `world/table_rules.json`.
  Arquivos suspeitos: `engine/apply_*` (fama), `engine/domain*.py`, `rules/social.json`, `rules/domain.json`.
- **[DEV]** 2026-11-10 · campanha nova do Don (sessão zero) · o jogador quer
  Deus-Norte com o soco **sem perder dano** para a espada. Hoje o desarmado do
  Deus-Norte ganha o extra do rank (`unarmed_as_weapon`), mas a base é `1` fixo
  contra `1d8` da espada (`engine/combat.py#_weapon_damage`). Esperado: mecânica de
  traço (por ex. `mechanics.unarmed_die: "espada"`) que dê ao punho o dado da espada.
  Arquivos: `engine/combat.py`, `rules/combat.json#weapon_damage`, `rules/origins.json#trait_mechanics`.
