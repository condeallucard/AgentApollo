# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 173 no main e no origin (1055 testes OK): o achado do Sábio espera a próxima fala dele, não só o turno seguinte (DEV-20261114-02, engine/grimoire.py#sage_cues, janela desde agent_state/<patrono>.json#last_appearance_turn); fecha o limite da leva 172 (o achado do sono volta ao acordar). Limite anotado: o assistente que volta a agir num turno de sono depois do achado o tira da janela. Na don_asura, o T000139 trouxe a fala do Veldora à mão; o 🧠 do próximo turno sai vazio (conferido). Próximo: a mesa joga e o Dev mede o PROSE_TIC; pequeno: o cartão do Festival no gm/index passa de 700 caracteres (TABLE_CARD). Aberto antigo: AM-07. Ler: dev/achados.md, dev/achados_feitos.md (leva 173).
- **Escrito em:** 2026-11-15 02:14 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
