# Levantamento: o nome da arte do corpo ao jogador (leva 377)

Achado do DEV shaka_tenshinkage T000047: `check --actor npc_sasuke --skill agarrar` mostrou "rank espada=A → +6". No Naruto o campo
`abilities.sword` guarda o taijutsu e o kenjutsu (NSM §17, `rules/swordsmanship.json#source`). A chave interna é genérica ("espada",
do molde do Mushoku Tensei) e vazava crua para cerca de dez linhas que o jogador lê. A conta estava certa.

A regra que falhou: não havia nome de exibição por universo para a arte do corpo. O mesmo buraco fazia o Hachimon
(`rules/combat.json#body_price.powers.hachimon`, `discipline: taijutsu`) procurar o desconto em `abilities.disciplines.taijutsu`,
que nenhuma ficha do Naruto tem: o desconto "bônus de taijutsu − 4" (NSM §18) nunca valia. Nenhuma mesa usou os Portões (0 turno).

Mudança: `rules/ranks.json#art_names` (do universo; sem ele, a chave) dá o nome, pela escola da ficha (`by_school`) ou pelo padrão;
`R.art_name` escreve o nome nas linhas ⚙️, ⚖️, disputa, treino, CD passiva, dano e arma improvisada do attack e régua de combate;
`R.art_key` aceita o nome na entrada (`--rank-of taijutsu`, `train --art kenjutsu`, o `discipline` do body_price) e volta à chave.

| universo | ficha | antes | depois | conta |
|---|---|---|---|---|
| Naruto | Sasuke canônico (taijutsu A, sem escola), agarrar | rank espada=A → +6 | rank taijutsu=A → +6 | igual (d20+20) |
| Naruto | escola kenjutsu, rank A | rank espada=A | rank kenjutsu=A | igual |
| Naruto | Gai/Lee com taijutsu A, Hachimon degrau 3 | paga o degrau 3 (desconto 0) | paga o degrau 1 (−2, NSM §18) | o desconto escrito passa a valer |
| Mushoku Tensei | qualquer | rank espada= | rank espada= | igual (sem art_names) |
| Solo Leveling | klein, caçador | rank espada= | rank espada= | igual (sem art_names; o autor: 'Isso no Solo Leveling deveria nem entrar na conta') |

Medida nas mesas (DEV): shaka 1 linha em 43 turnos (T000047); klein 73 linhas em 70 de 289 turnos, que não mudam.

OK do autor: 2026-12-31, no pop-up, "Pela escola (Recomendado)".
