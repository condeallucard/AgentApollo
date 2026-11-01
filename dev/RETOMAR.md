# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Leva 52 feita (dev/achados_feitos.md): recado nº 1 §1 do Designer (mundo em camadas, WORLD_LAYERS) e recado nº 5 (patrono de graça livre sem custo), Designer avisado; apply.py em módulos apply_* (314a15a). PRÓXIMO, modularização pedida pelo autor (escolheu 'seção + quebras'): (1) checks.py → combat.py (ataque, defesa, iniciativa) e oracle.py (oráculo, mistério): divisor por AST em scratchpad, run_check importa _defend localmente, repontar 88 usos checks.X nos testes e no cli; (2) engine rules arq.md §N corta seção acima de 4000 caracteres em silêncio (gm_conduct §3): não cortar doc; (3) quebrar só .md com dois trabalhos: governance.md → governo + domínio, gm_conduct.md por tema (NPC à parte); narration.md fica inteiro; avisar o Designer dos ponteiros. OOC das levas 40–52 em dev/ooc-pendente.md. Não tocar campaigns/ (dante_silbern é do Designer). Testes: python3 tests/paralelo.py.
- **Escrito em:** 2026-11-01 14:22 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
