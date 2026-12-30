# Levantamento: o teto declarado sem a máscara gravada (leva 373)

Achado do DEV shaka_tenshinkage T000029 e T000033 (o "d20 vira ruído"). O turno dizia "no teto de genin que o jogador declara",
mas a condição `mascara` nunca entrou na ficha do Shaka. O mãos leves rolou com AGI 33 contra a CD 34 do Kakashi.
A queixa do autor (2026-12-30): a CD do Kakashi soma atributo e domínio, e o PC rolava só com o atributo. A regra já estava
simétrica desde o caminho 2 (furtividade e mãos leves somam o domínio furtividade, `rules/checks.json#skills`). A ficha do Shaka não tem
esse domínio, então somou E (+0). O que faltava é o engine: com o teto só dito, ele rolava com a ficha verdadeira.

Mudança (`engine/checks.py`): o check do PC cujo --purpose diz o teto ("teto/nível de genin|chūnin|jōnin|civil|degrau",
"como genin", "contido", "se segurando") recusa sem a máscara (MASK_UNRECORDED). A máscara posta pelo próprio turno proposto
(op add conditions {id: mascara}) já vale no teste desse turno (antes só valia a tirada).

Perfis medidos (a escada da máscara, `rules/checks.json#mask.ladder`, contra o Kakashi canônico, P com 1 natural falha e 20 natural passa):

| degrau declarado | atributo/domínio do degrau | mãos leves (AGI 33, furtividade E) | contra CD 34 (Kakashi: 10 + ESP 18 + A +6) | antes (só no texto) |
|---|---|---|---|---|
| D (civil, sem oposição treinada) | 6 / E | d20+6 | 5% | d20+33, 95% |
| C (shinobi genérico: o genin e o chūnin comuns) | 10 / C | d20+10 | 5% | d20+33, 95% |
| B (shinobi com UMA especialidade real (o chūnin bom, o especialista)) | 14 / B | d20+14 | 5% | d20+33, 95% |
| A (shinobi completo, com assinatura (o jōnin)) | 18 / A | d20+18 | 25% | d20+33, 95% |
| S (quem redesenha o campo) | 22 / S | d20+22 | 45% | d20+33, 95% |

Fora do teto declarado, nada muda: a ficha verdadeira rola igual (o teste `test_the_declared_ceiling_needs_the_mask_recorded`).

OK do autor: 2026-12-30, no pop-up, "Recusar sem a máscara (Recomendado)".
