# Levantamento: a máscara posta pelo próprio turno (leva 376)

Achado do DEV shaka_tenshinkage T000046. O jogador declarou "a passo de genin"; o Mestre gravou, antes do teste,
`op append pc_shaka conditions {id: mascara, rank: C}` e rodou o `check --turn T000046`. O check saiu com a ficha inteira
(ESP 36 + furtividade SS = d20+46). A leva 373 só lia `op add`, que não existe no engine (`engine/ops.py#OPS`: set, inc, merge,
append, remove, create). O teste da 373 passou porque o turno dele usava o `add` inexistente. A recusa MASK_UNRECORDED e
`rules/checks.json#mask.record` mandavam o Mestre usar o `op add`, e o `turn add` recusa esse op.

Mudança: o check lê o `op append conditions {id: mascara}` do turno proposto (`engine/checks.py#masked_in`); o cast do mesmo
turno acima do degrau recusa MASK_ABOVE (`engine/magic.py#plan_cast`, antes só via a máscara da ficha aplicada); a recusa e o
`#mask.record` dizem `op append`. A física da 373 não muda.

Perfis medidos (a escada `rules/checks.json#mask.ladder`, mãos leves AGI 33, furtividade E, contra o Kakashi canônico, CD 34):

| degrau declarado no turno | atributo/domínio | antes (append ignorado) | depois |
|---|---|---|---|
| D | 6 / E | d20+33, 95% | d20+6, 5% |
| C | 10 / C | d20+33, 95% | d20+10, 5% |
| B | 14 / B | d20+33, 95% | d20+14, 5% |
| A | 18 / A | d20+33, 95% | d20+18, 25% |
| S | 22 / S | d20+33, 95% | d20+22, 45% |

O caso da mesa, numa cópia da shaka (máscara tirada na cópia e posta por `op append` num turno proposto): Percepção do corpo
contra comum (CD 9), antes d20+46 (ESP 36 + SS +10), depois d20+12 (ESP 10 + C +2). O T000046 foi sucesso nos dois: sem retcon.

Nas mesas (repositório DEV): o único turno com `append conditions mascara` e um check do PC no mesmo turno é o shaka T000046.

OK do autor: 2026-12-31, no pop-up, "Sim, os quatro (Recomendado)".
