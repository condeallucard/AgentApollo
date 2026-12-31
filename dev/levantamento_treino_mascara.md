# Levantamento: o treino de quem está de máscara (leva 380)

Achado do DEV shaka_tenshinkage T000060 (descartado e refeito no T000061). Com a máscara C, o `engine train --art espada --tutor
npc_kakashi` rolou d20+12 (FOR 10 + taijutsu C), e o apply recusou com TRAINING_CLOCK, porque o validador do relógio
(`engine/apply_sheet.py`, `R.training_mod` da ficha de antes) conferia +43 (AGI 33 + SS). A regra que falhou: o `train` e o
aprendizado de jutsu liam a ficha por `_who`, que põe a máscara, e o validador lia a ficha crua.

Decisão do autor (2026-12-31, pop-up): "Ficha verdadeira". O treino é do PC com ele mesmo (rules/checks.json#mask.not_capped: "a
máscara esconde o quanto o PC mostra, não o quanto ele aguenta"); o que o tutor vê segue pela máscara (conhecimento, --ve-mascara).

| perfil (cópia da shaka) | antes (train) | antes (validador) | depois (os dois) |
|---|---|---|---|
| Shaka, máscara C, taijutsu, 1 dia | d20+12 vs CD 20 (65%) | +43: TRAINING_CLOCK, turno recusado | d20+43 vs CD 20 (100%): 3 marcos, 4 médios (crescimento ×2, alma ×1,5) |
| Shaka com o Kakashi (A) de tutor | passava (a máscara dava C) | recusado | TUTOR_RANK: o A não ensina quem é SS (o tutor ensina o rank que tem) |
| PC sem máscara | igual | igual | igual |

Os marcos do Shaka não sobem atributo (os tetos do treino, minor 15 e medium 20, ficam abaixo dos 32+ da ficha): ficam pendentes ou
viram técnica (source treino:<arte>). Também na leva: o TRAINING_WEEK_DUE e o TRAINING_SCENE_UNRECORDED dizem a unidade do universo
(no Naruto, 6 h de cena = 1 dia; o texto dizia a semana de 20 h do MT). As 9 h do Shaka já davam 1 dia: o aviso estava certo.

OK do autor: 2026-12-31, no pop-up, "Ficha verdadeira (Recomendado)".
