# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 144 com o Codex: o recado está em dev/achados.md (bloco 'Leva 144 — recado ao Codex' no topo dos Abertos; AM-10, 08, 03, 09, 02, 04, nessa ordem, branch leva-144, sem merge nem push). Decidido com o autor em 12/11: AM-01 medir antes (próximo piloto com check de capacidade falho fora de combate); 05 com o Designer; 06 vai para agents/author_profile.json (fora da leva, o Claude faz); 07 espera. QUANDO O CODEX ENTREGAR: o Claude revisa a branch leva-144 inteira (escopo exato, teste que reprova no antigo, OOC nenhum, LF, nomes, nada sumido de dev/achados.md além dos seis, registro curto no achados_feitos), diz ao autor o que ficou bom e ruim, ajusta, rebase no main e ff-only, suíte e push. Levar ao Designer: design/BIBLIA.md §4 'o relógio enche quando o poder faz algo' diverge do gm_conduct §3 novo (cadência = processo com causa). Ponto aberto: grau de equipamento sem escala (candidato a SISTEMA_RASO do AM-06). Pendências: pente fino do Mestre e 'NPC fala direto' com o autor; próximo recado do Designer nº 41.
- **Escrito em:** 2026-11-12 16:30 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
