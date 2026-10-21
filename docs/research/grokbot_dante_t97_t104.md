# Achados do Grok, dante_silverhawk T000097–T000104 (2026-10-21)

Origem: `origin/mestre-grokbot` `e9d8e9e` a `3fb2ddb` (`git diff 52042e2 3fb2ddb -- dev/achados_grokbot.md`). Decisões do
autor pelo pop-up de 2026-10-21 (as três pela recomendação). Medido no histórico real da `klein_caelwyn` (T000001–T000211)
e da `dante_silverhawk` (`git show origin/mestre-grokbot:…`; `validate` numa cópia com o engine novo: válida).

## 1. Teste social contra um grupo sem ficha (T000104)

Persuasão contra o conselho de três anciãos, gravados como `_group_anciaos`: `--dc vs:elite_mortal` sozinho dava
`CHECK_UNASKED` (ninguém resiste) e `--vs _group_anciaos` dava `REF` (sem ficha). O GM criou uma ficha só para destravar.

- **Engine:** o `check` aceita `--vs _group_<nome>` quando o grupo já guarda saber (ou nasce no turno proposto, com
  `--turn`); a CD é da categoria em `--dc vs:<categoria>` (`checks.json#forms`: grupo = a maior passiva). `--dc
  vs:_group_…` segue recusado, e a mensagem ensina a forma certa.
- **Fora:** aceitar a categoria do `--dc vs:` como oposição sem portador gravado: o guarda do `CHECK_UNASKED` existe
  para que "alguém resiste" seja alguém do estado.

## 2. Bênção com o patrono só em `witnesses` (T000102)

O evento passou calado e não zerou a contagem (`last_blessing_turn` só conta o patrono em `actors`).

- **Engine:** evento com `blessing` sem o patrono da campanha em `actors` é recusado (`BLESSING_ACTOR`); o aviso
  `PATRON_STINGY` do `validate` traz `--actors <patrono>` no comando do montador.
- **Medido:** 21 bênçãos nas duas mesas; só o E000172 da dante (o caso do achado) teria sido recusado.

## 3. Técnica tirada de uma obra (T000099–T000101)

O GM pôs no Corte do Adeus (Yhwach, Bleach cap. 510) "um golpe por luta" e "o inimigo aprende o desenho"; o jogador
recusou. A regra empurrava: `advantage` pede `{when, counter}`.

- **Decisão do autor:** a obra manda. Limite e contra-jogo só da obra ou da regra, nunca inventados; sem contra-jogo na
  obra, `counter: "nenhum na obra (<fonte>)"`, e a vantagem vale sempre que o `when` vale (segue sem acumular e anulada
  pela desvantagem). Técnica sem obra segue com contra-jogo real.
- **Onde:** `swordsmanship.json#technique_mechanics.from_a_work`; a recusa `TECHNIQUE_MECHANICS` ensina a forma.
- **Fora:** campo `limit_source` (o Grok propôs): o `effect` já leva a fonte pelo protocolo da Herança.

## 4. `@f<n>` em `revelations[].found` (T000099)

`@f<n>` só virava id em `truth.source`; em `found` ficou gravado `@f1` literal, e o GM precisou de um meta.review.

- **Engine:** o `apply` troca `@f<n>`/`@<n>` também em `revelations[].found` (referência que não é do turno é recusada);
  o `validate` avisa `found` com `@` sem trocar (`MYSTERY_BOARD`). Nenhum caso nas duas mesas hoje.

## 5. `QUEST_SCALE` e o dado dado antes (T000099)

A quest do bosque foi decidida pelos dados do PC no T000092 e no T000093; o fecho foi de aliados com os dados deles. O
aviso só olhava o turno que fecha, e o GM gravou `sem_resistencia`, que não descreve o caso.

- **Engine:** `resolved_by: "dado:T…[,T…]"` (o engine confere que cada turno está aplicado e tem rolagem ou conjuração do
  PC) e `"aliados"` (alguém além do PC rolou no turno que fecha). Sem novo caso de "sem dado".

## 6. Rastro de magia depois de dias (T000098)

Mestre Ivo (água santo) leu um fogo santo dois dias depois; a mesa leu contra a ameaça do rank (CD 21), o que deixa o
feitiço mais forte MAIS difícil de sentir.

- **Decisão do autor:** `magic.json#trace`. O resto dura pelo rank efetivo do lance (iniciante 6 h, intermediário 1 dia,
  avançado 3 dias, santo 1 semana, rei 1 mês, imperial 1 estação, deus 1 ano) e some sem dado; o efeito físico é fato do
  mundo e fica. Sentir: Percepção contra a CD do terço do prazo que passou (10, 15, 21); quem sente sabe o elemento. O
  rank se lê sem dado por quem tem rank de magia igual ou maior (SM §34, LEITURA); abaixo, só "acima de mim". Quem já
  sentiu a mana de quem lançou reconhece a assinatura sem dado. No caso do Ivo: 2 de 7 dias, primeiro terço, CD 10;
  santo lê santo. O T000098 fica como está.
- **Pesquisa:**
  - D&D 3.5 / PF1, *Detect Magic*: a aura fica depois que a magia acaba e dura conforme a força original (fraca 1d6
    rodadas, moderada 1d6 minutos, forte 1d6×10 minutos, avassaladora 1d6 dias)
    ([SRD do PF1](https://pathfinder.d20srd.org/coreRulebook/spells/detectMagic.html); espelho
    [Dungeons and Dragons Wiki](https://dungeons.fandom.com/wiki/Detect_magic)).
  - PF1, *Greater Detect Magic*: sente a aura que fica por até 1 dia por nível de conjurador, e lê o último feitiço de
    alguém com Spellcraft CD 20 + nível ([página](https://people.math.wisc.edu/~jheim/Pathfinder/detectmagicgreater.html)).
  - Ars Magica 5e: Intellego Vim sente o resto de magia usada há pouco, e o efeito especial do mago fica no resto e leva
    a quem lançou (fórum da Atlas Games:
    [1](https://forum.atlas-games.com/t/intelego-vim-x-supernatural-abilities/4189),
    [2](https://forum.atlas-games.com/t/questions-about-spell-creating/8038); a regra do livro não foi conferida).
  - Mage: the Awakening (assinatura do nimbo lida por Scrutiny): não achei o prazo do resto
    ([Mage Sight](https://whitewolf.fandom.com/wiki/Mage_Sight)).
  - Os prazos daqui são mais longos que os do D&D: o achado é de dias (o Ivo leu dois dias depois), e o PF1 já estende a
    leitura a dias. O cânone de Mushoku Tensei não tem regra de resto; o SM só fala da pressão liberada como assinatura
    (§34).
- **Fora:** a CD pela ameaça do rank (+2 por dia), do Grok, pelo efeito inverso.

## 7. Saída do `train` (T000098)

O `train` gravava o d20 e só imprimia 🏋️/⚙️; a auditoria pede a linha 🎲 com o total, e o 🏋️ levava o id.

- **Engine:** uma linha 🎲 por bloco de dados (`🎲 treino espada: 1d20 = 20 [20], cada semana +15 vs CD 10 → 35`), e o
  🏋️ com o nome da ficha.

## 8. `TURN_LARGE` no turno composto (T000097)

Montagem honesta de dois dias: 8 eventos e 19 saberes deram 31 KB, e o aviso mandava dividir um turno de uma decisão.

- **Medido:** de 308 turnos de cena (klein 208, dante 100), 12 passam de 16 KB, todos com 45–65% de registro de estado;
  a prosa (`narrative` + `resolution`) nunca passa de 10 KB. Sem o registro, nenhum passa.
- **Decisão do autor:** no turno de cena o registro de estado (`state_changes`, `knowledge_changes`, `events`, `facts`,
  `rumors`, `npc_decisions`, `memory`) sai da conta: integridade antes de tamanho (AGENTS §14). A criação segue contando
  tudo. A mensagem pede para enxugar a prosa; "duas decisões do jogador, dois turnos" segue valendo.
- **Fora:** teto de 32 KB por dia de turno (o T000099, de 34 KB num dia só, seguiria avisando) e só mudar a mensagem
  (12 avisos em 308 que não pedem nada certo).
