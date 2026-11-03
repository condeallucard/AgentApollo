# Recado nº 19 (liberado pelo autor, 2026-11-03, v2) — raça sai raça, pela demografia do lugar

> Achado [DEV] [Design] de 03/11 (dante_silbern T000085, Vera). Decisões do autor (03/11):
> 1. "Recusa, raça é para sair raça, inclusive o Mestre tem que na descrição dizer a raça."
> 2. "Tem no SM dizendo que continentes diferentes têm raças diferentes. Por exemplo, em Ars pode ter povo
>    fera; raça demoníaca lá é bem raro."
> 3. Súcubo é monstro de Mushoku Tensei (`creature_sucubo_selvagem`), não povo. Fica como está.

## Medida (dante_silbern, T000085)

- A ficha `npc_vera_casa` tem `profile.race: "race_povos_demonio"`. Esse registro do cânone é o **rótulo
  político** das dezenas de povos "demônio" (SM §43, "A REGRA-MÃE"; MT-CAN-18), não um povo. Ele não está em
  `rules/races.json`. O `validate` só avisa `UNKNOWN_RACE` (`engine/validate.py:166`), e o turno passou.
- O dado 💗 rolou com o `default` ("incerto", 50%) sem saber a raça. Deu certo por acaso, porque toda raça não
  humana também tem 50%.
- **A prosa não diz a raça.** A Vera aparece com pele cinza-azulada, cabelo branco e olhos violeta, e o nome do
  povo só está na linha 💗 do dado. O jogador não tem como saber o que está vendo.
- **A raça é escolha do Mestre.** O SM §43 tem a regra de elenco ("a rua mostra a demografia real do lugar",
  com Central, Milis e Continente Demônio), mas só em prosa. `rules/races.json#cast_rule` repete a frase e o
  engine não a usa. Em Ars, a capital de Asura no Central, uma mulher da casa saiu de um povo demônio, que o SM
  põe como minoria rara no Central (a outra não humana da casa, a Nina, é bestial).

## Pedido (engine)

1. **`RACE_NOT_CONCRETE` (erro, no ponto de uso):** criar ou mudar uma ficha com `profile.race` fora de
   `rules/races.json` é recusado, e a mensagem lista as raças aceitas. O caso de `race_povos_demonio` diz na
   mensagem que é rótulo político e pede o povo. O `UNKNOWN_RACE` do `validate` vira erro para fichas novas e
   continua aviso para fichas legadas (a Vera se corrige por OOC, abaixo).
2. **A raça dita na prosa:** o turno que **apresenta** um NPC com ficha (a primeira `mentions` dele, ou a
   criação) tem que trazer, na `narrative`, o nome da raça (`races.json#races.<id>.name` ou um apelido da lista
   nova `aliases`: "povo-fera", "homem-fera", "bestial", "anã", "elfa"…). Sem isso o turno é recusado com
   `RACE_NOT_NARRATED`, e a mensagem dá o nome e os apelidos. A linha 💗 do dado não conta, porque é a mecânica,
   não a cena.
3. **A raça vem do dado, pela demografia do lugar** (o autor: "quanto menos o Mestre puder decidir, melhor").
   Uma tabela nova `races.json#demography`, com pesos relativos por continente (o engine normaliza), `source`
   "SM §43" e `rpg_adaptation` com a `note` "números do Designer, aprovados pelo autor; o SM só dá a ordem".
   Quando o turno cria um NPC sem `race`, o engine rola pela tabela do continente do local da cena e grava o
   resultado; o Mestre pode passar um filtro (`nao_humana`, ou o caso de cena, como `adulta`), mas não a raça.
   Raça de aparência infantil (`childlike_appearance: true`, como halfling e Migurd) sai do sorteio sempre que o
   NPC entra como `romance_eligible` ou numa cena com flag de intimidade. É a mesma trava do recado nº 18, no
   mesmo ponto.
4. **A casa de prazer filtra sozinha** (o autor, 03/11: halfling e Migurd "não podem estar em bordel, nem passar
   pelo oráculo dos gostos de Dante"). Campo novo no local, `adult_venue: true`, documentado no
   `state_format.md`. Num local assim, ou num filho dele (o quarto da casa), o engine:
   - rola a raça de todo NPC novo com o filtro adulto **sem o Mestre pedir**, e o Mestre não pode desligar;
   - recusa com `CHILDLIKE_IN_ADULT_VENUE` uma ficha de raça de aparência infantil, ou de corpo não adulto, que
     o turno crie, ponha ou mova para lá, seja de que categoria for.
   O dado 💗 já não rola para essas raças (`romance_eligible`, recado nº 18). Com isso halfling e Migurd ficam
   fora do bordel e do dado do gosto, e continuam na rua, na guilda e na forja, como o SM §43 manda ("Homens-fera,
   anões, halflings e mestiços APARECEM… em qualquer continente").
   Um `race` passado à mão continua valendo, desde que seja concreto (o PC, um NPC do cânone ou uma escolha do
   jogador), e o `turn add` mostra `⚙️ raça escolhida pelo Mestre, sem dado` para isso ficar à vista.

### Os pesos propostos (o autor confirma ou muda)

| Raça | Central (Asura, Ars) | Milis |
|---|---|---|
| humano | 700 | 650 |
| bestial | 80 | 150 |
| mestiço | 70 | 60 |
| anão | 50 | 30 |
| halfling | 30 | 20 |
| elfo | 30 | 80 |
| meio-daemon | 10 | 2 |
| daemon | 5 | 0 |
| ogro | 5 | 3 |
| orc | 5 | 0 |
| hobgoblin | 3 | 0 |
| goblin | 2 | 0 |
| Migurd | 3 | 0 |
| Superd | 2 | 0 |
| Kijin | 2 | 1 |
| Raça do Mar | 2 | 5 |
| Raça Celeste | 1 | 2 |

Com o filtro `nao_humana`, uma NPC nova em Ars sai bestial em 27%, mestiça em 23%, anã em 17%, elfa em 10%,
halfling em 10% e de algum povo demônio (meio-daemon, daemon, Migurd ou Superd) em 7%. Se for uma adulta em
cena íntima, halfling e Migurd saem e o resto sobe. Demônio Imortal e Raça Dragão ficam fora da tabela, porque
o SM diz que são indivíduos lendários, não elenco de rua. Superd entra raro, e o peso social dele (SM §43)
continua sendo trabalho do Mestre.

**Fora desta leva:** a tabela do Continente Demônio. Lá o SM diz que a maioria é de "povos-demônio VARIADOS",
quase todos sem nome no cânone, e a recusa do item 1 pede povos com nome. Fica para quando uma mesa for para lá,
com o autor.

## Testes (cada um com o caso que reprova e o que passa)

- `RACE_NOT_CONCRETE`: ficha nova com `race_povos_demonio` é recusada; com `race_meio_daemon` passa.
- `RACE_NOT_NARRATED`: NPC apresentado sem o nome da raça na prosa é recusado; com "povo-fera" passa.
- Demografia: semente fixa em Ars com `nao_humana` nunca dá humano; em cena íntima nunca dá halfling nem Migurd;
  1000 rolagens ficam perto dos pesos.
- `adult_venue`: NPC novo no quarto de uma casa com `adult_venue` nunca sai halfling nem Migurd, mesmo sem
  filtro; uma ficha halfling movida para lá é recusada; a mesma ficha num local sem o campo passa.

## OOC para a dante (depois da leva, um só)

- A Vera troca `race_povos_demonio` por `race_mestico`, **mestiça de sangue demônio** (escolha do autor, 03/11),
  o que cabe no que já foi narrado (pele cinza-azulada, cabelo branco, olhos violeta). O SM diz que mestiços são
  comuns em toda parte e que o preconceito vem pelos traços à vista. O 💗 já rolado fica, porque a chance é a
  mesma (50%). Na próxima vez que ela aparecer, a prosa diz "mestiça".
- `loc_casa_prazer_ars` e `loc_quarto_casa_ars` ganham `adult_venue: true`. O quarto tem `parent: loc_ars`, não a casa, e por isso não herda.
