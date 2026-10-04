# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Diz ao próximo agente em que
> MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Desenvolvimento. Último commit: playtest da demo numa cópia isolada (RPG_ROOT) corrigiu preço praticado (PRICE_RANGE/PRICE_DRIFT, SM §24), monstro com espécie e números do rank (MONSTER_STATS/MONSTER_RANK, SM §35/§45), dano preso ao dado (ROLL_REF) e iniciativa em cena/morto no tick. Próximos passos possíveis: (1) o autor revisa docs/source_coverage.md e aprova a retirada de universes/mushoku_tensei/source/; (2) continuar o playtest em cópia isolada (combate até o fim, quest concluída com recompensa, time skip, domínio) e anotar achados em dev/achados.md; (3) abrir PR da branch claude/brave-einstein-yjjczk para main. Antes de mexer: AGENTS.md → docs/architecture.md → dev/achados.md; testes: python3 -m unittest discover -s tests -v
- **Escrito em:** 2026-10-04 00:16 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
