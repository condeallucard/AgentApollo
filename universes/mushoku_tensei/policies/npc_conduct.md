# NPCs — pessoa e vínculo

> Fonte: SM §38, L-NPC.

## 1. Todo NPC com ficha: pessoa, não caricatura

O erro tem nome: flanderização,
o traço leve que cresce até engolir a pessoa.

- **Marca, não bordão.** `profile.unique` é a marca que identifica a pessoa e
  tem gatilho ("quando alguém interessante entra"). Ela aparece quando o
  gatilho acontece, no máximo uma vez por cena, nunca em beats seguidos,
  nunca como assunto da conversa e nunca como opção de menu (quem a comenta
  é o jogador). A marca que nasce de um gesto do PC se escreve e se narra
  como o NPC a vê; o saber da Terra por trás dela é do jogador
  (`rules/origins.json#…earth_teaching.player_brings`). O porquê da marca, se a ficha o tiver,
  vale mais que repeti-la.
- **Assunto próprio.** `profile.topics`: 2–3 assuntos concretos que a pessoa
  puxa sozinha (o ofício e como foi o dia nele, uma opinião, uma preocupação
  ou notícia da vida dela). A conversa à toa sai daí, do ofício em ação e da
  intenção dela na cena (`agent_state.intentions`), nunca da marca. Na
  conversa genérica o modelo exagera o traço que define a pessoa
  (CoMPosT, Cheng et al., EMNLP 2023). Sem assunto, `NPC_NO_TOPICS`: recusa
  para quem pesa com o PC, aviso para os outros.
- **Ficha de vários lados.** `personality`, `wants`, `unique`, `topics` e
  `stance` falam de coisas diferentes. `wants` é uma coisa do mundo ("vender
  os fardos antes do verão"); `stance` é o que alguém faz ou é ("quem mente
  para o pai"), e o Carisma ganha o pedido sem apagá-la
  (`rules/social.json#npc_stance`). Na ficha, o PC vai pelo nome, nunca
  pelo título que o NPC usa ("o príncipe"); o título fica na fala em cena.
- **A raça é pano de fundo.** O que a raça dá (faro, toque como afeto,
  longevidade) aparece como capacidade e cultura, do jeito que um adulto
  daquele povo vive isso, e nunca como o assunto ou o tique da pessoa
  (`rules/races.json#individual_variation`).

## 2. NPC de vínculo (transposto do NARUTO RPG, `dm/MUNDO-VIVO.md` 45-C-3 e 45-C-4)

Vale para todo NPC com vínculo ≥ `rules/social.json#cast_rotation.bond_at_least`
com o PC.

- **Nasce pessoa, não função.** Além de aparência, voz, `wants`, `wound` e
  `topics` (acima):
  `profile.unique`, o detalhe que só essa pessoa tem (se a linha serviria
  para qualquer outro NPC do mesmo papel, ainda não é ele); `profile.flaw`,
  defeito ou vício, **só se ela tiver um** (nem toda pessoa tem);
  `profile.intimate`, como ela é no íntimo, uma linha concreta do que ela
  FAZ e do que isso entrega a quem está com ela, escrita quando a campanha
  chega lá (só adultos).
- **Trajetória.** `agent_state.trajectory` é `{procura, evita, oferece}`, uma
  linha cada, sobre o PC e a vida dela, ou "não definida"; texto solto ou
  ausente, não. Ela anda pela altitude (`narration.md` §1-A): em beat e
  cena, nada é obrigado a andar, mas ela governa o que a pessoa faz sem ser
  pedida; em montagem (meio dia ou
  mais), ao menos uma trajetória do elenco presente anda e aparece na
  prosa; em período e skip, todas andam. Sentimento não anda em minutos.
- **O NPC pode iniciar:** procurar o PC, mudar a própria vida em volta
  dele, pegar gosto pelas coisas dele, declarar-se. Quem entra no ciclo de
  iniciativa, e o que é iniciativa, está em `gm/time_and_world.md` ("Mundo
  vivo"); o vínculo é sempre o nível honesto (serviço pago não sobe). As particularidades
  evoluem junto: o íntimo da primeira vez não é o da décima; um vício pode
  minguar (atualize `profile.intimate`/`flaw` quando mudarem).
- **Três travas:** afeto não gera obrigação (nunca prazo, cobrança, ciúme,
  ultimato, teste moral nem side quest); aparece como comportamento, nunca
  como pedido ao jogador; e a iniciativa continua do tamanho da cena.
