# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 150 no origin (21bbeecf): a aresta da NPC para o PC ganha intimate ({turn, line} ou {turn, fica: true}); a cena íntima com o PC que fecha recusa o turno de jogo seguinte sem a entrada (INTIMATE_STALE, INTIMATE_LINE; o turn new traz a op), e o 🫂 mostra o profile.intimate e as 3 últimas descobertas (rules/social.json#intimate_review). Na don, a Dora (T000052–53) dispara no próximo turno de jogo; a Beatriz e a Mila quando a cena da ala fechar. Próximo: medir o INTIMATE_STALE e o ATTITUDE_STALE na próxima sessão das mesas (as linhas saem concretas? quantas são fica?); gosto fora da cena íntima só com caso de mesa; AC-20261112-02 (PORTRAIT_COPY) a medir; revisar o piloto cego do Codex (codex/piloto-cego-2). Abertos: AM-01, AM-07.
- **Escrito em:** 2026-11-13 02:10 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
