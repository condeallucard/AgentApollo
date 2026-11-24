# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 207 (RPG b68d074b; DEV 2eafea0 e 24c5bd4), com push: o perfil do autor no Modo Mestre. AGENTS.md §3 cita que agents/author_profile.json vence a DNA; rpg-turn narra pelo 🎯 e depois pelo 🎬; linha 🎯 no turn new; DNA do _template só com o que é da mesa. Só no DEV: o bloco do autor e 8 diretivas das DNAs no perfil, as DNAs da giraud, dante e don limpas, o narration.md sem o teto de um parágrafo para capanga. O autor testa no DEV e mede (dev/playtest/medir_perfil.py); se piorar, git revert. Em aberto com o autor: (1) a regra do teto mortal (NPC comum, sem arte, bênção nem poder, não passa de 20 sem um porquê forte), mecanismo a decidir; (2) a dante T000046 («concluir transações autorizadas em turno composto») ficou fora do perfil e da DNA, porque cita turno composto como a don T000140; (3) §1.5.
- **Escrito em:** 2026-11-24 00:47 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
