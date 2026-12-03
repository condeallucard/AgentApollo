# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da persona `demiurgus/solo_leveling` (dev/demiurgus/solo_leveling/, contrato no README.md da pasta).
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 279 fechada (RPG b032dfa6; DEV 4a1b2e7): feitiço e golpe em área dos dois lados (engine area --attacker --alvos [--cast --forma --tamanho]; quantos pelo tamanho, _base combat.json#area; um dano, cada alvo resiste com AGI e leva metade; capanga que falha cai; tropa um d20 por cabeça; monster.area na ficha do monstro); a janela da Loja do Mestre da klein (system.json#shop.catalog.window, T000111–T000112) adotada nos dois repos e o turn new avisa RULES_EDITED_OUTSIDE com regra ou engine sem commit na árvore da mesa. O custo da semente fica 5 por cabeça em toda faixa (autor: a INT já sobe a mana). Abertos com o autor: o custo da sombra (5, provisório) e o OOC à klein (a legião do T000141 por turn add create com 30 × 300 de PV; SCH0021 e SCH0025 waits_pc false; K0707 por /retcon se o jogador quiser; a área agora pelo engine area). Próximo: o próximo achado SL da klein.
- **Escrito em:** 2026-12-03 18:09 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
