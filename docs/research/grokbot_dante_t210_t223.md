# Leva 47: os achados do Grok Bot da dante T000210–T000223

Fonte: `origin/mestre-grokbot` até `b44d6c9`, `dev/achados_grokbot.md` (Abertos, 7 itens, 2026-10-27).
Simulação jogada: `dev/playtest/leva47_sim.py` (transcript em `dev/playtest/leva47/transcript.md`).
Decisões do autor pelo pop-up de 2026-10-27, todas as recomendadas.

## Medido antes de aceitar

| Proposta do Grok | Medição (klein + dante) | Saiu |
|---|---|---|
| `TRAINING_UNLOGGED` por palavra de treino na narração | Palavra larga: 49 + 43 turnos, ~4 em 5 falsos ("foi treino" como desculpa, "lâmina de treino", agenda no cabeçalho, menu). Verbo estreito em prosa sem fala: 8 + 7, 1 ou 2 reais. O levantamento do próprio Grok (T000215) achou só 2 turnos reais; a perda foi de outro tipo: 28 dias do arco sem treino (T000216). | Rotina na ficha, somada pelo apply |
| `ROLLS_AT_END` | 2+ linhas 🎲/🔮 todas depois da prosa: dante 1 em 20 turnos com dado (T000211), klein 2 em 61 (T000062, T000063); todos reais. Um dado só no fim: 1 + 3, alguns legítimos (oráculo que monta o menu, T000050). | Item da auditoria (aviso no `turn add`), só com 2+ |
| `NPC_SOCIAL_UNROLLED` por verbo da decisão | 18 + 10 disparos, quase todos negação ("não mente", "sem ler mentes"); o caso do T000210 (oferta da cabeça de Ansgar) não tem verbo de manobra. Saber `accurate: false` do PC: 0 nas duas mesas. | Regra no skill `rpg-npc-act` |

## O que entrou

- **Rotina de treino** (`progression.json#training_clock.routine`; `engine/apply.py#_routine_training`):
  `training.<arte>.routine` = h/dia (0 a 3). Cada dia que fecha num turno soma sozinho; o dia que já teve treino
  gravado daquela arte não soma de novo (`routine_day`); pausa com `routine 0` no próprio turno. Uma linha
  `TRAINING_ROUTINE` por turno; o `TRAINING_WEEK_DUE` também virou uma linha só (com a rotina, várias artes vencem
  juntas). Esquecer pesa a favor do PC.
- **Mesada da casa** (`domain.json#household`; `engine/domain.py#season_plan`): a casa paga o padrão de vida de quem é
  dela; dinheiro na mão é mesada que o chefe decide com motivo, em `mesadas: [{para, copper, decidido}]` da ficha do
  domínio, paga pelo fechamento da estação e contada como despesa. Casa com terra e sem ficha: cria-se a ficha antes
  de fixar valor.
- **Marco não vende o que a obra de origem já faz** (`progression.json#milestones.origin_work`). A TR0007 da dante
  fica regra de mesa: o engine já tem o `heranca` (maior rank da ficha); o Grok mudou as técnicas Quincy da ficha no
  T000224 (`4c5a55b`), no meio desta leva.
  Na klein, Ao, Aka, Hanten e Murasaki seguem nas disciplinas (decisão do autor). Os tiers de marco passaram a ser
  as chaves com lista, para o texto novo não virar tier.
- **Duelo entre figurantes** (`checks.json#contests.extras`): o rank é fato (estado ou oráculo), a escala vem antes, e
  cada lado rola d20 + `attack_bonus` do rank com `roll --turn`. O `ORACLE_IS_CHECK` e o `REF` do `--disputa` apontam
  para lá.
- **Manobra do NPC contra o PC** (`rpg-npc-act` passo 2): mentir ou manobrar o PC é `check --actor <npc> --skill
  enganacao --vs <pc>`; a regra dos dois lados já estava em `checks.json#forms.social_vs_sheet`.
- **`set location` recusado** no montador (o turno não tem lugar; o campo ficava gravado sem mover ninguém), e o
  `SCENE_LOCATION_MISMATCH` diz `op set <id> location <loc>` ou `travel`.
- **Dado no ponto** (`ROLLS_AT_END` na auditoria da narração).

## Referências (o que cada uma deu)

- Blades in the Dark, fortune roll: quando nenhum PC age e duas partes se opõem, rola-se um lado e o outro pelo
  traço (tier) e se compara; molde do `contests.extras`. [Roll20, Fortune Roll](https://roll20.net/compendium/BITD/Rules:Fortune%20Roll),
  [Roll20, The Faction Game](https://roll20.net/compendium/BITD/The%20Faction%20Game),
  [nota de fã sobre NPC contra NPC](https://in-the-dark.notion.site/Rolling-88c6015b4e384202b3c6b32c45f1de96).
  Fontes de fã ou de referência, não o livro.
- D&D 5e, padrão de vida (aristocrático 10 po/dia) e o nobre que começa com 25 po e "Position of Privilege": a vida
  é paga pelo padrão, o dinheiro na bolsa é pouco. [Roll20, Lifestyle Expenses](https://roll20.net/compendium/dnd5e/Rules:Lifestyle%20Expenses).
- Pendragon, manutenção do cavaleiro por graus (pobre, normal, rico, superlativo) tirada da renda do feudo; "rico"
  gasta mais em si, não tem mais na mão. [Fórum da Chaosium, t-403](https://greathall.chaosium.com/Pendragon%20Forum%20Archive/index.php/t-403.html),
  [t-2804](https://greathall.chaosium.com/Pendragon%20Forum%20Archive/index.php/t-2804.html). Fórum, não o livro.
- Burning Wheel, Resources: o gasto grande de um nobre é teste, não moeda contada; o que passa da vida se pede.
  [Fórum, Property and Resources](https://forums.burningwheel.com/t/property-and-resources/13166),
  [About Resources, Funds and Loans](https://forums.burningwheel.com/t/about-resources-funds-and-loans/3922).
- Mythic GME (o oráculo que responde "quem vence"): rejeitado, abriria o "o oráculo nunca diz se alguém consegue".

## Fora, com o porquê

- Fórmula de mesada por posto (fração da renda): o chefe decide como na klein (Gerhardt); fórmula fixa tiraria a
  decisão de NPC.
- `DOMAIN_SHEET_MISSING` automático: não há marca confiável de "família do PC com terra" nas facções; a regra manda
  criar a ficha antes de fixar valor.
- Item no `hosts/grokbot/DEMIURGUS.md`: mora no branch do Grok; vai no recado.
- Limite anterior visto na simulação: domínio criado no meio da estação fecha primeiro a estação corrente.
