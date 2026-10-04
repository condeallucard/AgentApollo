# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Diz ao próximo agente em que
> MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Desenvolvimento. Últimos commits: hierarquia de fontes (projeto > obra > RPG), engines cast/domain/fame, condução do SM transposta, demo refeita. Próximos passos possíveis: (1) o autor revisa docs/source_coverage.md e aprova a retirada de universes/mushoku_tensei/source/; (2) jogar a demo (/continuar demo_roa) e anotar achados em dev/achados.md; (3) abrir PR da branch claude/brave-einstein-yjjczk para main. Antes de mexer: AGENTS.md → docs/architecture.md → dev/achados.md; testes: python3 -m unittest discover -s tests -v
- **Escrito em:** 2026-10-04 00:00 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
