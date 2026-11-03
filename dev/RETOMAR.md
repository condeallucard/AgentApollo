# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Levas 70–71 feitas: 70 (cec5f05e) plan do NPC em texto recusado e o tick protegido; 71 (4d8de4b4) recado nº 19 do Designer: RACE_NOT_CONCRETE, RACE_NOT_NARRATED (a raça mais comum do lugar fica sem nome, decisão do autor), races.json#demography com o dado no turn add, adult_venue e CHILDLIKE_IN_ADULT_VENUE. 'Pronto' enviado ao Designer: se ele devolver ajuste do diff ou da medida, passa na frente. OOC único da dante (levas 70 e 71) entregue ao autor: perguntar se foi aplicado. Próximo: o turno meta na cópia do j3 (dev/plano_motor_instituicao.md §4.3): as 9 instituições com dono, ganha/perde, regiões e fonte; a Caixa migrada de fundos para instituicoes[].fundo; o trono de Thalmark; as fontes com número; os rostos de Markien, Valdren e das casas antigas. Depois, o T13 do j3. O autor/Codex joga a dante no main: engine por worktree + ff-only, nunca campaigns/. Testes: python3 tests/paralelo.py (695).
- **Escrito em:** 2026-11-03 17:09 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
