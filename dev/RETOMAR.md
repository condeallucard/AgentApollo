# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 208 (RPG cc65d9fc; DEV bbbf0ff e d73ac2d), com push: o PC mudo (DEV-20261123-03): verbo de fala na entrada é fala (PC_SPEECH_INDIRECT recusa a prosa sem fala ou com o recado contado; 2 de 138 no histórico), PC_SILENT_MENU avisa NPC falando com o PC calado sem fala no menu (62 de 501), linha 🗣️ no turn new; AGENTS.md §3: nunca pela memória própria do agente. Só no DEV: perfil do autor sem pares repetidos (fica cabecalho, pensamento_em_italico com 'um por NPC com ficha', autor_nyt com Sanderson/Sade/Abercrombie; sai cabecalho_data, pensamento_npc, sanderson_sade, sem_corpo_speak), corpo por comparação e número na ficha, minimo_500 por cena (luta fácil em montagem curta, também no narration.md do DEV); medir_perfil.py roda no Windows. Próximo: o autor joga a giraud no DEV e mede em ~20 turnos (cd campaigns; python3 ../dev/playtest/medir_perfil.py giraud_ashton): se o 🎯 só com ids afrouxar, pensar em texto parcial no turn new; furo atual: 14% dos turnos fecham em pergunta (fecha_na_acao). Em aberto: §1.5 (violência sexual fora de cena).
- **Escrito em:** 2026-11-24 22:09 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
