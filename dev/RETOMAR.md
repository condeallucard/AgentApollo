# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 149 no origin (0f1be695; don T000070): a atitude da aresta (hostile → devoted), separada do vínculo, é revista quando a cena do contato fecha (decisão pela stance, check social do PC contra ela, ou reação de fora ao recado): ATTITUDE_STALE no turno de jogo seguinte, a linha {turn, change, from, attitude, why}; persuasão vencida sobe um, intimidação move um; sobe um por vez, cai sem limite; a que sobe rola o interesse de novo (rules/social.json#attitude_review). Na don, a Vivienne foi a amigável e largou o G2; a Cassandra fica hostil com o plano refeito. Próximo: medir o ATTITUDE_STALE na próxima sessão das mesas (quantas revisões por cena, quantas mudam); AC-20261112-02 (PORTRAIT_COPY deixa a quase cópia, a Mila do T000069) a medir; revisar o piloto cego do Codex (codex/piloto-cego-2). Abertos: AM-01, AM-07.
- **Escrito em:** 2026-11-13 00:37 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
