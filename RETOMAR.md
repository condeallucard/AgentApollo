# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Diz ao próximo agente em que
> MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** klein_caelwyn
- **Próximo passo:** Campanha em jogo. T000002 aplicado (abertura: Gerhardt anuncia o noivado de Klein com Mirabel Valdric no Palácio de Prata). Menu em aberto em scene.json — servir igual. Antes: o modo Dev mudou regras em 2026-10-04 (ver 'Resolvidos' em dev/achados.md): etiquetas estilo BG3 só quando a cena pede (policies/narration.md §6.5) — ajustar memory/narration_dna.md da campanha, que ainda manda etiquetar toda opção. Próximo: rpg-resume e esperar a escolha do jogador. (Achados de engenharia → dev/achados.md; há um chat separado de Dev.)
- **Escrito em:** 2026-10-04 19:07 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap klein_caelwyn`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
