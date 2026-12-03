# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da persona `demiurgus/solo_leveling` (dev/demiurgus/solo_leveling/, contrato no README.md da pasta).
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 278 fechada (RPG 03c16b05; DEV 7652f5c): DEV-20261203-SL-40 e SL-41 da klein, a massa invocada é tropa (combat.json#troops, engine tropa chamar|dispensar, engine attack --attacker <tropa> com um d20 por cabeça, capanga dos dois lados, frontage pelo porte, ação bônus e age depois do dono) e uma reação por rodada no engine (round e reaction no registro, REACTION_SPENT antes do dado). Abertos com o autor: o custo da sombra (5 por cabeça, provisório) e o OOC à klein (a legião do T000141 vira ficha pelo engine tropa chamar na próxima rodada: os 30 já pagos não se pagam de novo, então a ficha entra por turn add create com 30 × 300 de PV; SCH0021 e SCH0025 waits_pc false; K0707 por /retcon se o jogador quiser). Achado de outra mão no DEV: universes/solo_leveling/rules/system.json#shop.window editado sem commit (a Loja lista todos os ranks) — conferir de quem é. Próximo: o próximo achado SL da klein.
- **Escrito em:** 2026-12-03 18:09 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
