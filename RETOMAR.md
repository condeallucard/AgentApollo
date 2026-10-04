# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Diz ao próximo agente em que
> MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Desenvolvimento. Rodada 2 de estresse do Mundo Pleno concluída (dev/achados.md, Resolvidos de 2026-10-04 rodada 2; roteiros em dev/playtest/rodada2/; PR condeallucard/AgentApolo#2): owner do selo na venda (SEAL_OWNER), Herança em liberação (cast --release, RELEASE_*, HERITAGE_*), santidade (FAME_UNSOURCED, DEVOTION_*, TITLE_UNGRANTED, reação da Igreja), banco do Reencarnado (BANK_*, MONOPOLY_REPLICATED, TREASURY_UNSOURCED), guerra em 3 camadas e atração populacional (WAR_*, POPULATION_JUMP, ATTRACTION_*), família (BOND_*, MARRIAGE_*, HOUSE_REACTION, SPOUSE_PAIR, POLYGAMY_CUSTOM, CHILD_PARENTS) e narração medida (PERSIST_FIRST; dev/medicao_narracao.md). Próximo: o /goal da rodada 3 em dev/proximo_goal.md, sempre em cópia isolada. Fica com o autor: revisar as réguas rpg_adaptation listadas em dev/proximo_goal.md. Antes de mexer: AGENTS.md → docs/architecture.md → dev/achados.md; testes: python3 -m unittest discover -s tests -v
- **Escrito em:** 2026-10-04 02:09 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
