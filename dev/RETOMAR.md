# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 90 feita (727 testes): recados nº 24 (só o grupo tem saldo, economy.json#npc_money, NPC_NO_PURSE, reason 'bolsa:') e nº 25 (casas pequenas, economy.json#rent, engine price mostra o aluguel, item aluguel_<imóvel>), conferidos pelo Designer. Migração feita nas três mesas (demo_roa T000004, klein T000227-228, dante T000155 pelo SESSÃO); OOCs das levas 89 e 90 colados, dev/ooc-pendente.md apagado. dev/achados.md sem abertos da dante. Depois: raridade por rank (só com pesquisa); j3 quando o autor liberar. A dante roda no SESSÃO deste app: engine por worktree + ff-only, campanha só com OK do autor. Ler dev/session-handoff.md §0 item 0. Testes: python3 tests/paralelo.py (727).
- **Escrito em:** 2026-11-06 14:28 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
