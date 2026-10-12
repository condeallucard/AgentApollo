# Plano: fio longo sem linha (mistério, investigação)

> Achado de 2026-10-12 em `dev/achados.md` ("Investigação sem linha"), com a correção do autor: o fio de
> Ithriel também se perdeu, e o autor o retirou por isso. A leitura dele é esta: o GM se perde em fio longo,
> e não existe sistema para isso. Este plano reúne o diagnóstico medido na `klein_caelwyn`, o que já existe,
> o que outros RPGs fazem e as propostas. **O autor escolhe** antes de qualquer código.

## 1. Diagnóstico (medido nos turnos)

**Fio do disco (Ithriel), T000071–T000144.** O disco da câmara do veio trazia escrita antiga e um texto
sinistro ("algo que dorme e não é nosso"). Foram 10 perguntas ao oráculo sobre ele:

| Turno | Perguntas | Respostas |
|---|---|---|
| T071 | ela lê a escrita? é dos construtores de Ars? é mais velha que Asura? | SIM · NÃO · NÃO, mas |
| T081 | a luz do dia mostra algo? ela já viu um anel assim? | NÃO, mas · NÃO |
| T083 | ainda há entalhe na câmara? há algo que bata com a falha do anel? | NÃO · NÃO |
| T123 | Ithriel achou um anel parecido nos livros? | NÃO (excepcional) |
| T143 | o anel é um selo de barreira? há um nó assim na trama do palácio? | NÃO · NÃO |

Só a primeira resposta foi um SIM. As outras nove foram NÃO ou "NÃO, mas". O disco **nunca teve verdade
gravada** (o que ele é, de quem é, o que "dorme"), e o GM tentou descobrir isso pelo oráculo, uma hipótese
de cada vez. Esse jogo de vinte perguntas não tem orçamento: cada NÃO tira uma hipótese e não põe nenhuma no
lugar. O mistério também nunca entrou no `threads.json`, então a regra "pista central não morre num dado"
(`gm/dice_and_oracle.md` §3) não o protegia. A ida à câmara com Ithriel (T079–T084, um dia de jogo) terminou
em dois NÃO. No T000142, o menu ofereceu "obrigado e novidade" sem que houvesse novidade. O autor retirou o
fio no T000144: "você mesmo tá se perdendo na história".

**Fio da flecha, T000123–T000165.** A pista central (o livro do tesouro no outono de K439) foi ao oráculo no
T123 e morreu num NÃO. O fio estava ativo, então a regra §3 foi violada. Para compensar, veio a pescaria do
T125 ("e fora do outono?" → SIM), e cada SIM seguinte abriu um nó novo: estrebaria → folha cortada →
cavalariço → Jost → intermediário → Hans → letra → nome. São 15 perguntas sobre o fio em 40 turnos. A
resposta (Walter) **saiu do dado** no T164 ("o nome é o do valete de Gerhardt?" → SIM), e não de uma verdade
preparada. Nesses 40 turnos, o `hook` do fio em `threads.json` não mudou: ainda diz "Klein pediu processo no
conselho (dia 9)". O relógio do fio ficou em 0/8.

**Causa comum.** O mistério não tem verdade antes das pistas, e o oráculo de sim/não serve de motor para
construir a resposta. Quando a resposta é NÃO, o fio morre (disco). Quando a pescaria dá SIM, o fio vaga
(flecha). Nada mostra ao jogador onde ele está, nada mede o progresso, nada limita o número de cenas sem
avanço, e uma cena que dá em nada não devolve coisa alguma.

## 2. O que já existe

- `gm/dice_and_oracle.md` §2: "existe?" pelo oráculo e "acha?" pelo `check`. §3: a pista central não
  morre num dado, mas só vale para fio do `threads.json` e não diz qual pista é a central.
- `threads.json`: `hook` em texto livre e `clock`, que é a pressão do **mundo** (como as frentes do
  Apocalypse World). Não há pergunta, verdade, progresso do jogador nem quadro. Status: `active | dormant |
  resolved`.
- O `recap` mostra título, relógio e `hook`.
- No oráculo: `--why` obrigatório, `ORACLE_HAS_FACTS`, `ORACLE_IS_CHECK`.
- A correção que o GM fez em jogo (T000165): um quadro da investigação na memória persistente, com
  importância 10. Funciona, mas é texto solto e depende de o GM lembrar.

## 3. Como outros RPGs resolvem

| Sistema | Ideia | O que serve aqui |
|---|---|---|
| **Three Clue Rule** (Justin Alexander, *The Alexandrian*) | toda conclusão de que o mistério precisa tem pelo menos 3 pistas; a pista é um caminho, não um prêmio | revelação com vários caminhos: um NÃO fecha um caminho, não o fio |
| **GUMSHOE** (Robin D. Laws) | a pista central é automática para quem tem a competência e vai ao lugar; o dado decide o extra | a pista central nunca vai ao dado; o oráculo e o `check` decidem o custo e o bônus |
| **Secrets and Clues** (Mike Shea, *Lazy DM*) | lista curta de segredos sem lugar fixo; qualquer cena boa pode revelar qualquer um | a cena que daria em nada entrega um segredo da lista |
| **Ironsworn / Starforged** (Shawn Tomkin) | trilha de progresso por promessa; *Gather Information*: no acerto, marca progresso; no erro, uma verdade indesejada, **nunca nada** | trilha do jogador, separada do relógio do mundo; o tempo gasto vira progresso |
| **Mythic GME 2e** (Tana Pigeon) | lista de fios com trilha de progresso, pontos de virada e checagem de descoberta | é o RPG solo mais parecido com o nosso uso do oráculo; a descoberta sempre move o marcador |
| **Brindlewood Bay** (Jason Cordova) | a verdade não existe antes; a teoria dos jogadores vira verdade se a rolagem passar | contraexemplo: é o que o GM fez sem regra. Se o autor quiser mistério sem verdade fixa, este é o jeito organizado |
| **Blades in the Dark / Apocalypse World** | relógios e frentes do mundo | já temos (o `clock` do fio) |

## 4. Propostas (o autor escolhe)

| # | Proposta | Resolve | Custo |
|---|---|---|---|
| **P1** | **Verdade do fio, selada.** Um fio de mistério tem `question` (a pergunta central) e `truth` (quem, o quê, por quê), fixada **ao abrir**: por um dado sobre candidatos que já estão no estado (`roll 1dN` numa lista declarada) ou por uma pergunta ao oráculo. O Narrador não lê `truth`, e o PC só sabe o que for revelado. O que não tem verdade não se apresenta como mistério; vira cor da cena, dita assim. Aviso `MYSTERY_NO_TRUTH`. | disco sem resposta; resposta saindo do dado no fim | médio |
| **P2** | **Revelações com três caminhos.** Entre a pergunta e a verdade ficam 3 a 5 revelações, cada uma uma frase que aproxima da verdade, com 3 ou mais caminhos (pessoa, lugar, documento) ou sem lugar fixo. Uma pista é qualquer cena que entrega uma revelação; a central chega sem dado (GUMSHOE). | livro do outono morto num NÃO; pista lateral sem ligação | médio-baixo |
| **P3** | **Quadro no recap.** Para cada fio de mistério, o recap mostra a pergunta, as revelações achadas (com o F-id), de 1 a 3 perguntas que faltam e o progresso. O turno que toca o fio atualiza o quadro. Aviso `THREAD_STALE` quando há N turnos com o fio em cena sem mudança no quadro. É a recomendação 2 do GM, agora com estrutura. | `hook` parado 40 turnos; o jogador sem ver a linha | baixo |
| **P4** | **Trilha do jogador** (Ironsworn, Mythic). `progress` por fio, separado do relógio do mundo. Uma cena de investigação que paga marca +1 ou +2 pela folga. NÃO ou falha **nunca dá nada**: custa tempo ou risco **e** marca +1, ou traz uma verdade indesejada. Em cada limiar, uma revelação chega garantida. Esta é a **compensação**: o tempo gasto vira progresso. | a cena da câmara sem retorno | médio-alto, precisa de bench |
| **P5** | **Oráculo amarrado ao fio.** Pergunta sobre fio de mistério leva `--thread` e a pergunta que falta a que ela serve. Sem ligação, aviso `ORACLE_FISHING` (a recomendação 3 do GM). Pergunta que tenta definir a verdade aos pedaços ("o disco é um selo?") é recusada quando o fio tem verdade, porque a verdade responde. Pergunta sobre a pista central é recusada (`ORACLE_CORE_CLUE`): ela chega por regra, e o oráculo só decide onde e a que custo. | as 9 perguntas do disco; o T123 e o T125 da flecha | médio |
| **P6** | **Orçamento de cenas.** Cada revelação tem um teto de cenas de investigação sem avanço (por exemplo, 3). Passou do teto, a revelação chega na próxima cena por outro caminho: um NPC age, uma testemunha procura o PC. Aviso `THREAD_STALLED`. | fio que roda em volta | baixo (sai de graça com a P4) |
| **P7** | **Largar um fio com a verdade guardada.** Status `dropped`: a verdade fica selada, o relógio do mundo segue (consequência natural, AGENTS §11) e, se o fio voltar, volta com o quadro. | o fio de Ithriel retirado sem rastro | baixo |

**Recomendação:** P1 + P2 + P3 + P5 como núcleo, porque impedem o GM de se perder: verdade antes, caminhos
múltiplos, quadro visível e oráculo amarrado. P4 + P6 respondem à queixa do tempo perdido sem compensação. P7
é barata e fecha o caso do Ithriel.

## 5. Como medir antes de entrar

- **Réplica nos dois fios reais:** rodar a P5 nas 25 perguntas (10 do disco e 15 da flecha) e contar quantas
  o aviso pega e quantas pega sem razão (ruído), com o mesmo critério do `ORACLE_HAS_FACTS`.
- **Bench da P4:** número de cenas até a verdade com o d20 do Klein (Santo/Rei) e com um PC comum, para
  calibrar segmentos e limiares. A régua é que nenhum fio passe de cerca de 12 cenas de investigação sem
  revelação e que nenhum feche em 1 ou 2 cenas sem decisão do PC.
- **Agnóstico:** nada pelo tamanho desta campanha. Os segmentos e o teto vêm de `rules/*.json`, por natureza
  do fio.

## 6. Decisão do autor e o que entrou (2026-10-12)

**Decisão:** entra o núcleo P1 + P2 + P3 + P5, com a verdade fixada antes das pistas. P4, P6 e P7 ficam de
fora por ora.

**Réplica** (`dev/playtest/fios_replay.py`; o quadro foi montado à mão com o que o estado sabia na abertura):
o aviso por palavras pega 8 de 10 perguntas do disco, com ruído 0 de 44. Na flecha, pega só 3 de 16, com
ruído 0 de 24 a partir de 3 palavras. As perguntas da estrebaria (cavalos, Jost, Hans) não dividem palavra
nenhuma com "quem pagou a flecha", e era justamente esse o problema. **Conclusão:** a palavra não pega a
deriva. Quem pega é o `--serves` fechado: a pista lateral só vai ao oráculo depois de virar pergunta do
quadro, com a ligação escrita e visível ao jogador. O `THREAD_STALE` também ajuda. O aviso por palavras
fica como rede para a pergunta sem `--thread`.

**O que entrou:** `rules/checks.json#mystery`; `threads.json#mystery` (`question`, `truth {statement,
source}`, `revelations [{id, text, paths | anywhere, found}]`, `open [{q, link}]`); o `engine oracle
--thread --serves` (`ORACLE_THREAD`, `ORACLE_SERVES`, `ORACLE_FISHING`, a verdade e as revelações somadas
ao `ORACLE_HAS_FACTS`, a linha 🧵 ao jogador); o validate (`MYSTERY_NO_TRUTH`, `MYSTERY_BOARD`,
`REVELATION_PATHS`, `THREAD_STALE` depois de 4 perguntas do fio sem mudança no quadro); o quadro no recap,
com a verdade 🔒 só GM; e `gm/dice_and_oracle.md` §3-A, o Narrador, `docs/state_format.md`, o
`/fios` e a skill `rpg-turn`. Testes: `tests/test_mystery.py` (8, todos reprovam no código antigo).

**Na campanha:** inerte até o DM montar um quadro (o `validate` da `klein_caelwyn` não mudou). O fio
da flecha ganha o quadro por OOC, com a verdade da P1 fixada em jogo por dado sobre os candidatos do
estado.

## 7. O que sobrou: P4, P6 e P7 (2026-10-12, à noite)

O autor pediu para resolver o que sobrou, se servisse ao RPG. Sem compensação retroativa pelo fio de Ithriel:
só a regra daqui para frente.

- **P4 e P6 entraram juntas, como "cena morta paga".** A trilha separada da P4 repetiria a garantia da P2
  (o caminho listado entrega a revelação). O que faltava era a cena que termina em nada. Cena do fio
  (`intent.thread` ou oráculo `--thread`) sem mudança no quadro é cena morta. Depois de 2 seguidas
  (`#mystery.dead_scenes`), a próxima cena entrega a próxima revelação por outro caminho, com custo, e nunca
  a verdade inteira. O `THREAD_STALE` passou a contar cenas, não perguntas. No disco, as cenas mortas T081 e
  T083 teriam feito o T123 entregar uma revelação.
- **P7 entrou como regra, sem código:** o mistério retirado a pedido do jogador vai para `dormant`, que já
  não anda no tick. A verdade e o quadro ficam guardados. O PC que só deixa o fio de lado na ficção mantém
  o fio ativo (AGENTS §11).
