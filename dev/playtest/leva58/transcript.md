# Leva 58 — simulação jogada (recado nº 10: rodada com menu, a vez de cada um, a saída do controle, a trilha)

Cópia isolada da `dante_silbern` no ponto antes da luta (a cópia da leva 57, depois do T000039 simulado), com o engine
da leva 58, em `%TEMP%/rpg-playtest-leva58`; o workspace real não foi tocado. A cópia ganhou a `## Trilha` que o OOC pede
à mesa. O jogador escolhe a opção 3 do T000039 ("Deixar Pernida agir e observar como seus nervos controlam a criatura")
e, na rodada 2, "Seguir olhando do acesso". Dante fica fora da luta (decisão do autor: é legítimo).

## Bancada do controle (`dev/playtest/controle_bench.py`)

```
caso                                              CD |       atributo | tabela (escolhida) |  atributo+tabela
aranha A vs Pernida (CON 30, Rei)                 28 |   +5   0%/  0% |      +13   9%/ 43% |    +18  30%/ 88%
aranha A vs controlador Santo (CON 22)            22 |   +5  20%/ 74% |      +13  60%/100% |    +18  85%/100%
lobo D vs controlador intermediário (CON 15)      14 |   +2  45%/ 97% |       +4  55%/ 99% |     +6  65%/100%
fera S vs Pernida (CON 30, Rei)                   28 |   +7   0%/  0% |      +17  75%/100% |    +24  98%/100%
cada coluna: bônus, chance por teste / chance de sair em 6 testes (3 rodadas)
```

Escolhido: quem resiste soma o bônus de ataque dele (pessoa: mod + rank; monstro: o da tabela, `--rank-of monstro`).
Só o atributo, a aranha nunca sai; atributo + tabela, sai em 88% e o controle não segura.

## Rodada 1 (T000041)

```
$ engine initiative dante_silbern --actors npc_pernida,npc_gerard,npc_aranha_labirinto --turn T000041
➡️ ordem: npc_pernida → npc_gerard → npc_aranha_labirinto

$ engine check dante_silbern --actor npc_aranha_labirinto --attr VIT --rank-of monstro     --dc passive:npc_pernida:CON:terra --vs npc_pernida --purpose "resistir aos nervos de Pernida (entrada)" --turn T000041
🎲 VIT 1d20+13 (desvantagem) = [6, 14]→6+13 = 19 vs CD 28 → FALHA (margem -9)
⚙️ VIT 20 → mod +5 (ficha npc_aranha_labirinto) · monstro A: bônus +13 no lugar de atributo e rank
   (rules/combat.json#monster_by_rank) · CD 28 = 10 + mod CON + rank terra=rei de npc_pernida (ficha;
   rules/ranks.json#attack_bonus) · escala: santo vs rei → disadvantage

$ engine attack dante_silbern --attacker npc_gerard --target npc_aranha_labirinto --weapon espada --turn T000041
🗡️ 33 vs CA 19 → SUCESSO (com sobra) · 💥 PV 160 → 70
$ engine check … --purpose "sair dos nervos: o corte de Gerard"   → 16 vs 28, FALHA   (a cada dano)
$ engine check … --purpose "sair dos nervos: fim da vez dela"     → 16 vs 28, FALHA   (fim da vez)
```

O primeiro `turn add` foi recusado por `ROLLS_UNSHOWN` (faltavam as 🎲 da iniciativa e do golpe) e pediu a aranha em
`scene.present`; o segundo passou e o apply gravou E000072, sem `CONTROL_NO_SAVE` (ela testou três vezes).

### Narração aplicada (T000041)

Dante fica no acesso e deixa Pernida ir na frente.

⚔️ Rodada 1 · Pernida → Gerard → aranha
🎲 iniciativa: Pernida 25 · Gerard 8 · aranha 6
🎵 cordas graves num pulso lento, percussão baixa por baixo; nenhum coro

Pernida dá dois passos para dentro do covil e abre a mão enluvada na direção da teia. Não há gesto de ataque. Os fios que saem dos dedos dele são finos demais para a luz das tochas; Dante só os vê pelo zumbido que fazem ao correr pela seda, um som de vidro sendo esfregado, e pelo ponto onde param: as juntas da perna dianteira esquerda, depois a base do abdômen.

A aranha sente. As oito pernas se fecham ao mesmo tempo, o corpo puxa para trás, para o fundo da câmara, e a teia inteira estala com o peso.

🎲 a aranha resiste (VIT): 19 contra CD 28, com desvantagem → falha

O puxão para no meio. As pernas param onde estavam, abertas, tremendo na ponta, e o abdômen desce dois palmos até ficar à altura do peito de Gerard, como se uma mão o tivesse ajeitado ali.

— Ela pensa com as pernas? — pergunta Pernida, olhando a junta que segura.

— Ela pensa em morrer! — Gerard já está correndo. — E eu vou ensinar a ela como!

A espada sai da bainha no terceiro passo. Gerard não procura abertura: a aranha não pode se mexer, e ele sabe. O corte entra atrás da cabeça, de cima para baixo, onde a carapaça encontra o pescoço, e passa por ela com um estalo seco de casca grossa.

🎲 Gerard: ataque 33 contra CA 19, com sobra · dano 15 + 52 + 23 = 90 · PV 160 → 70

O líquido escuro escorre pela seda. A aranha arqueia o corpo inteiro contra os nervos, um tremor que vai das pernas até a teia do teto.

🎲 a aranha tenta sair (VIT, pelo corte): 16 contra 28 → falha

Pernida inclina a cabeça. Os fios nem vibram.

Na vez dela, a aranha tenta o que um bicho tenta. As patas de trás se cravam na seda e puxam, uma de cada vez, sem coordenação, testando qual delas ainda obedece. Nenhuma obedece. As presas abrem e fecham no ar, a um braço de distância de Gerard, sem alcançar nada.

🎲 a aranha tenta sair (VIT, fim da vez): 16 contra 28 → falha

— Está viva ainda — diz Pernida, para ninguém. — Por que ela não larga a perna?

Gerard sacode a lâmina e olha por cima do ombro, para Dante, com o sorriso de quem já sabe o fim e quer plateia para ele.

⚙️ Nervos: a aranha resiste com o bônus da tabela A (+13) contra 10 + CON 30 (+10) + Rei (+8) de Pernida, com desvantagem pela escala (Rei sobre Santo). Controlada, ela não reage; testa de novo no fim de cada vez dela e a cada dano.

1. Seguir olhando do acesso.
2. Mandar Gerard terminar com um corte limpo, preservando a placa bucal.
3. Pedir a Pernida que solte a aranha, para ver como ela luta livre.
4. Entrar na luta ao lado de Gerard.
5. Perguntar a Pernida o que os nervos dele sentem dentro dela.
6. Outra ação (descreva)

`round` gravado: `{"n": 1, "turns": [{"actor": "npc_pernida", "did": "nervos na perna dianteira e no abdômen; a aranha resiste e falha", "rolls": ["r4"]}, {"actor": "npc_gerard", "did": "corte atrás da cabeça, com sobra; a aranha não reage, controlada; o dano dá teste e ela falha", "rolls": ["r5", "r6", "r7", "r8", "r9"]}, {"actor": "npc_aranha_labirinto", "did": "controlada: puxa as patas de trás contra os nervos, falha no fim da vez", "rolls": ["r10"], "condition": "controlado"}]}`

## Rodada 2 (T000042) — as recusas novas antes de fechar

Gerard mata a aranha na vez dele (37 contra CA 19, 80 de dano, PV 70 → 0), antes da vez dela. Antes de gravar o
`round` e o menu:

```
$ engine apply dante_silbern T000042
❌ [ROUND_WITHOUT_MENU] rodada sem menu: uma rodada por turno, narrada, e a vez volta ao jogador, mesmo com o PC
   fora da luta (entrar, ordenar, seguir olhando); nunca resumo de várias (rules/combat.json#round_narration)
❌ [TURN_SKIPPED] sem a vez de npc_pernida, npc_gerard na rodada: set round '{"n": N, "turns": [...]}', um por vivo
   da ordem do encounter.json, o inimigo também; … (rules/combat.json#round_narration)
❌ turno recusado; nada foi gravado
```

A aranha morta não é cobrada. Com `round` e menu, o apply passa (E000073) e o `validate` da cópia dá 0 erros.

### Narração aplicada (T000042)

Dante não se mexe do acesso.

⚔️ Rodada 2 · Pernida → Gerard → aranha
🎵 a percussão some; fica uma corda só, aguda, sustentada, e o silêncio antes do golpe

Pernida não aperta nem solta. Os nervos continuam onde estavam, e ele usa a vez para outra coisa: dobra a perna dianteira da aranha devagar, junta por junta, até o fim do que ela dobra, e depois um pouco além. A quitina range. Ele olha o ponto onde a dobra para.

— Aqui ela quebra — diz, como quem anota.

— Aqui ela morre! — responde Gerard.

Ele não espera a perna voltar ao lugar. Entra pelo mesmo caminho do primeiro corte e põe o peso inteiro na lâmina, de cima para baixo, atrás da cabeça. O estalo agora é mais fundo, de coisa que cede de vez.

🎲 Gerard: ataque 37 contra CA 19, com sobra · dano 12 + 39 + 29 = 80 · PV 70 → 0

A aranha não chega à vez dela. As oito pernas perdem a tensão de uma só vez e o corpo pende nos nervos de Pernida, que o seguram mais um instante, por curiosidade, antes de soltar. A carcaça desce até o chão da câmara puxando seda e fica ali, de lado. A cabeça continua presa ao corpo por um palmo de carapaça; a placa bucal, as duas presas e o resto da casca estão inteiros.

Gerard sacode a espada uma vez, e o líquido escuro desenha um arco no chão.

— Um milagre — diz, satisfeito. — Pequeno, mas um milagre.

Pernida ainda está olhando a perna dianteira, agora solta.

— Ela sabia que ia morrer?

⚙️ Os nervos seguravam a aranha (controlada desde a rodada 1); a morte encerra o controle. Fim da luta: 2 rodadas, Dante fora dela.

1. Conferir a cabeça, as presas e a placa bucal para a prova.
2. Perguntar a Pernida o que aprendeu segurando a aranha.
3. Mandar Gerard separar a cabeça para levar à guilda.
4. Revistar o resto da câmara antes de sair.
5. Partir de volta para Ars com a prova.
6. Outra ação (descreva)

`round` gravado: `{"n": 2, "turns": [{"actor": "npc_pernida", "did": "mantém os nervos e dobra a perna dianteira até o limite, para ver onde quebra (sem dado)"}, {"actor": "npc_gerard", "did": "segundo corte atrás da cabeça, com sobra; mata a aranha antes da vez dela", "rolls": ["r1", "r2", "r3", "r4"]}]}`

## O que a simulação mostrou

- Cada rodada saiu num turno, com a ordem à vista (⚔️), a 🎵 só na abertura e na virada para a decisão, uma batida
  por participante e o menu devolvendo a vez ao jogador fora da luta.
- A aranha teve vez: resistiu na entrada, testou a cada dano e no fim da vez dela. Falhou as três (9% por teste, com
  desvantagem); o controle segurou pela regra, não pelo "efeito do traço".
- `ROUND_WITHOUT_MENU` e `TURN_SKIPPED` recusam antes de gravar e dizem o formato; quem morreu antes da vez não é cobrado.
- Na rodada 1 o GM (eu) escreveu uma fala do Dante que a opção 3 não tinha; tirei antes do apply. O engine não pega
  isso: é a regra de agência de sempre.
