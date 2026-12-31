# Levantamento da leva 379: a primeira hora de treino e o nome da classe no SL

## 1. Achado do DEV shaka_tenshinkage T000055 (sem regra nem conta: apply.py e ops.py)

O PC não tinha `training` (`{}`). `op inc pc_shaka training.espada.hours 5` recusou PATH_NOT_FOUND; o Mestre gravou
`op set pc_shaka training {"espada": {"hours": 5}}` (o caminho da don_asura T000061) e o TRAINING_SCENE_UNRECORDED seguiu avisando.
A regra que falhou: "o op grava treino" era `path.startswith("training.")` em dois lugares (`_check_scene_training` e o fechamento da
rotina, `engine/apply.py`), e o set no campo inteiro não casava; o inc que não acha o caminho não dizia que o set o cria. Agora
`writes_training` decide nos dois, e o PATH_NOT_FOUND do inc diz o set no mesmo caminho (e avisa que o set no campo pai troca o que
já estava nele: o set de `training` inteiro apagaria o relógio das outras artes).

## 2. O nome da classe de combate no Solo Leveling (rules/ranks.json#art_names; leva 377)

O autor, 2026-12-31: "classe de combate muda de acordo com a classe do caçador". O SL guarda a classe de corpo em `abilities.sword.school`
(`rules/swordsmanship.json#source`: lutador, tanque, assassino, atirador).

| ficha (klein, DEV) | classe | antes | depois | conta |
|---|---|---|---|---|
| pc_klein | assassino | rank espada=NAC → +10 | rank assassino=NAC → +10 | igual |
| npc_kang_daesik | tanque | rank espada=D → +2 | rank tanque=D → +2 | igual |
| npc_lee_taeksu, bae_jun, park_mingyu | lutador | rank espada= | rank lutador= | igual |
| sem classe | — | rank espada= | rank classe de combate= | igual |

Nenhum nome de classe colide com disciplina de mana do SL (mago: fogo…agua; cura; suporte; sombras), então o sinônimo na entrada
(`--rank-of assassino`) não rouba disciplina. A klein: 73 linhas em 70 de 289 turnos mudam só o nome daqui em diante.

OK do autor: 2026-12-31, na conversa: "Sobre o SL é porque classe de combate muda de acordo com a classe do caçador".
