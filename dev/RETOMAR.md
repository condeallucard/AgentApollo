# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leia dev/session-handoff.md item 48 (leva 48 feita: turno composto só a pedido, o GM pode oferecer no menu; objetivo cumprido fecha e leva o plano; RECUSA NOVA NPC_WANTS_UNCHECKED a cada 3 dias de jogo com --checked). PRIMEIRO pergunte ao autor se colou no Grok o recado da leva 48 (dev/recado-grok-pendente.md); quando o Demiurgus aplicar (conferir em origin/mestre-grokbot; Grok lido até 149d267), apague o arquivo. O OOC das levas 40–48 para o SESSÃO está em dev/ooc-pendente.md (klein parada no T000226). Sessão paralela 'Caminho do GM até regras e arquivos' (worktree caminho-do-gm, local_62216c5b-624c-4cce-8ac6-b5b1f6a93aa4): conferir o que ela deixou; junta no main só com o OK do autor. Depois: git fetch e ler origin/mestre-grokbot:dev/achados_grokbot.md INTEIRO (o aberto pode vir no fim) e os diffs do narration_dna.md da dante. design/ é do Designer: não commitar. Testes: python3 tests/paralelo.py. Espera: recomendação 6, j3 (T07), F6. Não tocar no cursor da campanha nem em campaigns/.
- **Escrito em:** 2026-10-28 22:03 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
