# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Demiurgus, CURADORIA (autor, 28/11: planejar o que trazer do NARUTO RPG, em Documentos/NARUTO RPG; NÃO implementar). Contrato: dev/demiurgus/README.md (seção 'Curadoria antes de implementar'); peças: dev/demiurgus/triagem.json. Feito: 4 arquivos triados (world/governanca, rules/ECONOMIA-E-MAPA, world/ORDEM, dm/MUNDO-VIVO) → T-001 a T-024; T-022, T-023 e T-024 já implementados na leva 212 (adiantada, sem o autor pedir); T-020 decidido, esperando. Próximo: triar a fila_de_triagem (41 arquivos: dm/TEMPO, dm/RECOMPENSA, rules/TESTES, rules/PROGRESSAO, física do Naruto em bloco, core/INVARIANTES, dm/*, world/lore e databooks, world/dados, engine/*.py sem par aqui, e os 14 que não estavam na fila: SISTEMA, INDICE, REFERENCIAS, HANDOFF, dev/LICOES, DERIVACOES, PROCEDIMENTOS, TESTE-DE-MESA, ARQUITETURA, TODO, rules/REFERENCIA-RAPIDA, state/SAVE-SCHEMA só o formato, skills fila e medir, agentes cto e revisor), cada peça com destino, risco, contra e medição; levar as propostas abertas (T-001 a T-005, T-008, T-011 a T-017, T-019, T-021) à decisão do autor; montar o plano por ordem (T-007/8/9 → T-017 camada base → transposição do Naruto → T-003 e T-011). Implementar só quando o autor pedir, e aí nos DOIS repositórios: este e MUSHOKU TENSEI - DEV (giraud_ashton), cada um em worktree. Regra do autor: medir antes e decidir sempre.
- **Escrito em:** 2026-11-28 17:35 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
