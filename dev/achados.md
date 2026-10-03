# Achados de engenharia

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito.

## Abertos

(nenhum)

## Resolvidos

- 2026-10-03 · desenvolvimento · A primeira versão deixou a wiki vencer o
  Sistema Mestre (ordem das Potências, nome do Deus Dragão, Hitogami como
  entidade) e tratou as decisões do autor como "divergências". Corrigido com
  o modelo de camadas projeto > obra > RPG (`dev/fidelidade_fonte.md`,
  `test_fidelity.py`).
- 2026-10-03 · desenvolvimento · Quest D da demo pagava 3000 cobres (SM §24:
  10–50). Demo refeita; o engine agora recusa (`QUEST_REWARD`).
- 2026-10-03 · testes · Itens de `rules/economy.json` sem `category`: os
  modificadores regionais de preço nunca se aplicavam. Corrigido (categoria
  em cada item; `test_rules.py` cobre).
- 2026-10-03 · testes · Rank inválido numa operação estourava exceção crua
  no checador de "tutor para Santo+" em vez de virar `BAD_RANK`. Corrigido
  em `engine/apply.py` (`test_world_state.py`).
- 2026-10-03 · testes · `who-knows <evento>` não achava quem testemunhou.
  Corrigido em `engine/knowledge.py` (`test_knowledge.py`).
- 2026-10-03 · testes · Falha no meio do `apply` podia deixar staging sujo
  na mesma instância; `check --turn` não atualizava o cache. Corrigido
  (`apply_turn` descarta em qualquer exceção; `Campaign.write_now`).
