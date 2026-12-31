# Levantamento: a Enganação do Naruto sem a tabela do ouvinte (leva 378)

Achado do DEV shaka_tenshinkage T000054: `check --actor pc_shaka --skill enganacao --dc vs:npc_hiruzen` quebrava com
`AttributeError: 'bool' object has no attribute 'items'` (o mesmo contra elite_mortal e o Kakashi). Desde a P-11 (0bfe2b3, 27/12), o
`rules/checks.json#skills.enganacao` do Naruto tinha `"listener": true`; o engine (`engine/checks.py#run_check`) lê a tabela de quem ouve a
mentira, contexto → efeito. O Mestre rolou por `tools/roll` e pôs a rolagem à mão no rascunho do turno (ROLL_UNVERIFIABLE no apply).

A regra que falhou tem três pontas: (1) o dado do Naruto; (2) nenhum teste roda toda perícia de todo universo, então uma perícia quebrada
ficou 4 dias sem aparecer; (3) o erro de Python no check saía como BAD_INPUT genérico, sem o caminho verificável (`engine roll --turn`).

Perícias medidas (o teste novo `tests/test_project.py#EverySkillRunsTest`, ficha neutra, CD vs:comum ou mundo:C):

| universo | perícias | quebram antes | quebram depois | o listener |
|---|---|---|---|---|
| Mushoku Tensei | 10 rolam | 0 | 0 | confia vantagem · neutro normal · contradiz desvantagem · sabe cai |
| Solo Leveling | 11 rolam | 0 | 0 | a mesma |
| Naruto | 19 (14 rolam) | 1 (enganacao) | 0 | `true` → a mesma tabela |

O caso da mesa, numa cópia da shaka: Enganação do Shaka (máscara C: CAR 10, ofício elite_mortal +4) contra o Hiruzen com `--ouvinte neutro`
dá 1d20+14 contra CD 30, a mesma conta que o Mestre rolou à mão no T000054. Sem retcon.

OK do autor: 2026-12-31, no pop-up, "Sim, os três (Recomendado)".
