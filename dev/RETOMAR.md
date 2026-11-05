# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Levas 75 e 76 feitas, conferidas pelo Designer e no GitHub. 75 (49352b33, ab5c7c1e, a0beb943): travel para destino criado no mesmo lote; agendado com NPC de event.actors noutro lugar espera (due) e, com o dia virando, não acontece; recado nº 20 (THEME_SKIP_LOOP, o NÃO do oráculo vale só enquanto a cena fica no lugar). 76 (fdc04fd7): economy.json#hired_by_name com número (prêmio 0/25/50/100/200% pelo renome na região do contratante, piso no meio com renome 20+, QUEST_REWARD_NAME; decisão do autor no pop-up). OOC da leva 75 entregue ao autor para a dante (no Codex), depois do OOC v2 do Designer; perguntar se colou. Próximo: o item [DEV] do j3 em dev/achados.md (turno meta na cópia: dev/plano_motor_instituicao.md §4.3 e dev/session-handoff.md §3), depois o T13 do j3. Não medido: agendado marcado num local que contém o PC (baronia com o PC na residência) ainda dispara fora de cena (_fire_scheduled, here sem a cadeia). A dante está no Codex: engine por worktree + ff-only, nunca campaigns/. Testes: python3 tests/paralelo.py (703).
- **Escrito em:** 2026-11-05 13:36 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
