# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 57 feita (5c0150c, recado nº 9 do Designer): guild.json#quest_card + QUEST_NO_BRIEFING (só na criação), ORACLE_IS_PRICE (checks.json#oracle.price_words; 2 de 108 oráculos), DC_WORLD_ABOVE_MORTAL (check --why acima da faixa forms.mundo_why_from_band; 1 de 18 checks mundo:), narration.md §6.4 −26 B e gm/oracle.md §2 −9 B (o commit diz −23/−11 por engano). Simulação jogada: dev/playtest/leva57/transcript.md. 664 testes ok. 'Pronto' mandado ao Designer, que confere e tira os dois [Design] (T000031–32, T000037) do dev/achados.md. OOC da leva 57 entregue ao autor para colar no Codex (dante_silbern), perguntar se colou. Para o autor: desativar o plugin ponytail no Codex enquanto joga; os 3 atritos do piloto j3 esperam a ordem dele. OOC das levas 40–52 da klein em dev/ooc-pendente.md. Não tocar campaigns/. Testes: python3 tests/paralelo.py.
- **Escrito em:** 2026-11-02 16:22 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
