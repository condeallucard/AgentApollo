# Simulação: um passo da sessão zero pela skill nova (leva 54, recado nº 6)

Numa cópia do projeto (worktree da leva 54): `engine new sim_s0 --preset mundo_pleno_v7`, depois
`engine rules sessão zero` (📇 → a skill, `gm/character_creation.md` §2, `origins.json#character_creation_steps`).
O GM leu só a skill e o protocolo novos. A campanha de teste foi apagada depois.

## Jogador (conceito, uma mensagem)

> Quero um reencarnado. Na Terra eu era bombeiro. Aqui quero ser espadachim do Estilo Deus da Água e
> começar adolescente. O patrono gosta de quem protege os outros.

## GM (passo 1 de 5: conceito)

**Fica como você disse:** Reencarnado (o único da campanha), bombeiro na vida anterior, espadachim do
Estilo Deus da Água, começa na adolescência, e o patrono valoriza quem protege. Pelo cânone, sem pergunta:
o Fator Laplace leva a mana a Enorme (500) até a vida adulta.

Três escolhas novas antes do passo 2 (alma, poder e patrono):

1. **Poder inicial.** Recomendo **overpower**: a espada da Água já em Rei e nenhuma arte abaixo de Santo,
   com INT, CON e CAR de base 18. Também dá para escolher forte que escala rápido (o topo em Santo, o resto
   em Avançado), definir rank por rank agora ou começar no cânone.
2. **Deslocamento.** Recomendo **reduzido**: um bombeiro vai aonde o fogo está, e a viagem não come a
   sessão. Também dá para usar o tempo do cânone ou um deslocamento drasticamente reduzido.
3. **Temas pesados.** Recomendo **em cena** para a tragédia e a violência: o fogo e o resgate puxam perda
   e ferida, com peso. Para a escravidão, também **em cena**, porque o mundo a tem. Cada um também pode
   ficar ao fundo ou de fora.

Responda pelo número; o que você não comentar fica como recomendei.

## O que a simulação conferiu

| Regra nova | Saiu? |
|---|---|
| um passo por mensagem, com o número do passo | sim (1 de 5) |
| o que o jogador disse e o cânone direto entram sem pergunta | sim (5 itens e a mana) |
| toda escolha nova vira pergunta, com a recomendação primeiro | sim (3 de 3) |
| a proposta erra para cima (M5) | sim (overpower, temas em cena) |
| as opções são as do arquivo, sem inventar | sim, na segunda escrita: a primeira inventou ranks e nomes de dial |
| o GM decide sozinho só a ficha | sim (nenhum número de ficha neste passo) |

Os valores vêm de `origins.json#mundo_pleno_dials` (`starting_power`, `starting_power_floor`, `travel`)
e de `policies/content.md` §2 (`themes`).

**Três buracos achados**, para o Designer (o terceiro causou o erro da primeira escrita):
- A ordem dos 5 passos (conceito → alma, poder e patrono → berço e ficha → elenco → mundo e abertura)
  está só na skill. `gm/character_creation.md` §2 item 3 e `origins.json#character_creation_steps.flow`
  dizem "passo a passo" sem a ordem: quem entra pelo protocolo não sabe qual é o passo seguinte.
- Nenhum arquivo diz o que vai no passo "conceito". O GM usou o passo 0 de
  `origins.json#character_creation_steps.steps` (tom e temas, poder inicial, deslocamento), mas foi
  uma leitura dele.
- A skill manda listar o que o jogador pode dizer, mas não aponta onde estão os valores
  (`origins.json#mundo_pleno_dials`, `content.md` §2). Sem o ponteiro, a primeira escrita inventou
  ranks e nomes de dial.
