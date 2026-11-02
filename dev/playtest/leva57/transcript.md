# Leva 57 — simulação jogada (recado nº 9: pedido inteiro, valor fora do oráculo, CD do mundo acima do teto mortal)

Cópia isolada da `dante_silbern` no estado vivo de 2026-11-02 (depois do T000038), em
`%TEMP%/rpg-playtest-leva57`; o workspace real não foi tocado. O jogador escolhe a opção 5 do menu em aberto
("Examinar a câmara em busca de outros objetos de valor antes de avançar"), o mesmo ponto em que o T000037 usou
`mundo:A` para achar a bolsa. Depois, o `create` da quest do T000035 é refeito num turno novo, sem e com `briefing`.

## T000039 — os hábitos velhos, recusados sem gastar dado

```
$ engine check dante_silbern --actor pc_dante --skill percepcao --dc mundo:A --turn T000039
❌ [DC_WORLD_ABOVE_MORTAL] CD 21 (mundo:A) é 'sobre-humano (herói de era)', acima de 'teto mortal (lendário humano)'
   (rules/attributes.json#scale_bands): --why com o que faz ESTE obstáculo ser desse rank. O rank da quest ou da
   criatura não vale para toda tarefa no lugar; achar o que está escondido é mundo:<rank do esconderijo> (gm/oracle.md §2)

$ engine oracle dante_silbern --likelihood provavel --question "Há entre as teias da câmara um anel de prata que vale 200 cobres?" …
❌ [ORACLE_IS_PRICE] '200 cobres': valor não é fato que o oráculo crava. Sai da tabela (rules/economy.json: quest_rewards,
   items, price_rules), rolado na faixa, ou de quem cobra (rpg-npc-act). Ao oráculo vai só se existe ('há pedido deste
   rank hoje?'; rules/guild.json#quest_card)
```

`dice/log.jsonl`: 15 linhas antes e depois das duas recusas.

## T000039 — o caminho certo

```
$ engine oracle dante_silbern --likelihood improvavel --question "Há outro objeto de valor preso nas teias da câmara, além da bolsa já recolhida?" \
    --why "a bolsa do corredor era o saque à vista; a câmara é o ninho, e nenhuma outra vítima foi relatada no pedido" --turn T000039
🔮 Oráculo (improvavel, 30%): … → d100 = 23 → SIM

$ engine check dante_silbern --actor pc_dante --skill percepcao --dc mundo:C --purpose "achar o objeto preso nas teias da câmara" --turn T000039
🎲 CON: sem rolagem — SUCESSO AUTOMÁTICO (escala) vs CD 15 · com sobra (2 faixas acima)
⚙️ … CON 30 (monstro vivo) vs tarefa 'teto mortal (lendário humano)' → 2 faixas acima: feito casual, sem dado

$ engine roll 1d3 --purpose "o que é: 1 adaga, 2 equipamento de aventureiro usado, 3 espada boa (economy.json#items)"   → 1 (adaga)
$ engine roll 1d41+19 --purpose "valor da adaga na faixa 20–60 cobres (economy.json#items.adaga)"                      → 50
```

O primeiro `turn add` foi recusado por `ROLLS_UNSHOWN` (faltavam as linhas 🔮/🎲 na prosa) e pelo tipo de evento
(`discovery`, não `explore`); o segundo passou, o `apply` gravou E000071 e K0277–K0279, e o `validate` da cópia deu 0 erros.

### Narração aplicada

Dante não avança. Do acesso, deixa os olhos correrem pela malha antes de correrem pela aranha: os fios grossos que descem das paredes, os nós onde a seda engrossa, os pontos em que a teia segura o que a caçadora arrastou para cima e esqueceu.

🔮 Há outro objeto de valor preso nas teias da câmara? (improvável, 30%) → d100 = 23 → SIM
🎲 Percepção: sem rolagem — feito casual (CON 30 contra a teia de um ninho, CD 15)

Não leva tempo. Num nó a meia altura da parede da esquerda, a seda envolve alguma coisa estreita e mais pesada que ela, e puxa o fio para baixo num ângulo que nenhum vento faria. Dante corta o casulo com dois dedos.

🎲 O que é: 1d3 = 1 → adaga · valor: 1d41+19 = 50 cobres (faixa 20–60)

O que cai na palma é uma adaga: lâmina curta, cabo de couro escurecido, a bainha roída pela seda. Alguém a trouxe até aqui no cinto e não voltou para buscá-la.

Gerard olha a adaga por cima do ombro, depois a aranha, depois Dante.

— Uma faca de cozinha. — Ele abre a mão livre para a câmara, como se a apresentasse a uma plateia. — O milagre está ali, Majestade, de oito pernas, e nós catando talheres.

Pernida estende a mão para a lâmina sem pedir, e para no meio do gesto.

— O dono morreu aqui?

— O dono foi lento — diz Gerard. — Nós não somos.

A aranha continua onde estava, na sombra da câmara, as pernas assentadas na seda. A adaga pesa pouco na mão de Dante, ao lado da bolsa do corredor; Gerard já voltou o rosto para o covil e espera.

⚙️ Dez minutos de busca. Saque coletivo: adaga (50 cobres pela faixa da tabela), junto com a bolsa de 109 cobres, ainda não repartidos.

1. Mandar Gerard abater a aranha, preservando a cabeça para a prova.
2. Avançar e abater a aranha com um corte atrás da cabeça.
3. Deixar Pernida agir e observar como seus nervos controlam a criatura.
4. Entregar a adaga a Pernida e deixá-lo examiná-la.
5. Observar a reação da aranha à presença de Gerard antes de atacar.
6. Outra ação (descreva)

## T000040 — o `create` da quest do T000035, refeito

```
$ engine turn add dante_silbern   (op create quests/quest_aranha_replay.json, o JSON do T000035 sem "briefing")
❌ [QUEST_NO_BRIEFING] … quest_aranha_replay: pedido de guilda nasce com o papel inteiro em 'briefing' (tipo, alvo, local,
   prova, prazo; recompensa rolada na faixa do rank) no turno em que aparece (rules/guild.json#quest_card)
❌ lote recusado; nada gravado no T000040

$ engine turn add dante_silbern   (o mesmo, com o "briefing" do T000035)
✅ 1 pedaço(s) no T000040 · o turno já passa no apply
```

## O que a simulação mostrou

- As três recusas saem antes do dado, dizem o que fazer e apontam o arquivo; nenhuma travou a cena.
- Com a CD do esconderijo (C, teia de ninho), o PC de CON 30 acha sem dado: o feito casual que o T000037 deveria ter dado.
- O valor do achado saiu da tabela (`economy.json#items`), rolado na faixa, sem SIM do oráculo.
