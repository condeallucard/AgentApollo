# Achados de engenharia

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito.

## Abertos

- 2026-10-03 · desenvolvimento · O SM §4 lista as Sete Potências numa ordem
  que contradiz a wiki (auditoria C4). O cânone segue a wiki; vale conferir
  em fonte primária se surgir dúvida em jogo.
- 2026-10-03 · desenvolvimento · Datas canônicas dos ocupantes de postos
  em K440–470 não verificadas (auditoria C11): tratar ocupante como escolha
  de mesa (`adaptation/table_choices.json`).

## Resolvidos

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
