# Recado nº 9 (liberado pelo autor, 2026-11-02) — o pedido que nasce inteiro e a CD acima do teto mortal

> Responde aos dois [Design] da `dante_silbern` no `dev/achados.md`: T000031–T000032 ("Personalidade
> e escala diluídas em conversa burocrática") e T000037 ("CD de busca herdada indevidamente do rank
> do contrato"). A mesa já se corrigiu nos dois (linha do DNA no T000034; retcon do T000037 aprovado
> pelo autor). Este recado tira a causa do sistema, para nenhuma mesa repetir.

## Medida

**T000031–T000035, o pedido A em gotas.**

- Do "mostre os contratos A" (T31) até a partida (T35): **4 turnos e 7 oráculos sobre o mesmo
  papel**, um campo por vez (existe; labirinto e 10.000 cobres; único; prova; um quadrúpede que deu
  NÃO; a aranha; a entrada). Dos 13 oráculos da campanha inteira, **6 são desse pedido**.
- Menus de T31, T32 e T34: **12 de 15 opções** só pedem o campo seguinte.
- O Albrecht tinha o papel na mão desde o T31. A quest só foi gravada na aceitação (T35, `quest.accept`
  com o `briefing` montado das gotas). `briefing` existe no formato, mas **0 de 16** quests de guilda
  da klein e **2 de 29** da dante o têm.
- As perguntas iam ao oráculo com a hipótese pronta ("é expedição em labirinto, com recompensa de
  10000 cobres?"): é o GM escrevendo com uma moeda de 70%. As tabelas já davam o papel:
  `guild.json#quest_types.A` (feras nomeadas, camadas fundas), a `fauna_band` do lugar,
  `economy.json#quest_rewards.A` (10.000 a 60.000; o oráculo cravou o piso).
- **A personalidade não é a causa.** A ficha está certa (Gerard "fanfarrão… gosto pela luta";
  Pernida "curioso, pergunta muito"). Fora do personagem: 1 turno de 4 (T32), e ali as duas falas
  ("só precisamos saber qual é o inimigo", "não posso dizer onde devemos bater") anunciam a opção 1
  do menu seguinte. O NPC virou porta-voz da gota. T31, T34, T35 e T37 estão no tom. O Albrecht
  dizer que não conhece o limite dos Quincy é conhecimento dele (nunca os viu lutar).

**T000037, CD 21 para achar uma bolsa nas teias.**

- `gm/oracle.md` §2 manda `mundo:<rank>` para pista sem autor e não diz rank **de quê**. O GM pôs
  o do contrato (A, CD 21). Dante tem CON 30 (+10), tirou 5, deu 15: falhou numa bolsa.
- O autor: "CD 21 é tipo CA 21, a pessoa fica intocável". Nas tabelas deste projeto é isso:
  `attributes.json#scale_bands` põe 18–20 como **teto mortal**, e 21+ é sobre-humano; um mortal
  sem bônus não chega a 21 nem com 20 natural. (No D&D 5e oficial 20 é "difícil", 25 "muito
  difícil" e 30 "quase impossível"; a conclusão vale aqui pela régua daqui, não pela de lá.)
- O log de dados não grava a CD (fica no turno), e o retcon reescreveu o T37: não dá para contar
  quantas vezes isso ocorreu antes. Caso conhecido: 1.

## O que mudar (três textos e três travas)

### Texto 1 — `universes/mushoku_tensei/rules/guild.json`, chave nova `quest_card`

```json
"quest_card": {
  "source": "rpg_adaptation (achado dante_silbern T000031–T000035: 7 oráculos e 4 turnos para um papel só)",
  "rule": "O pedido é um papel e nasce inteiro no turno em que aparece: tipo por quest_types[rank], alvo da fauna_band do lugar, recompensa rolada na faixa de economy.json#quest_rewards[rank], local, prova (parte identificável + relato) e prazo. Ao oráculo vai só 'há pedido deste rank hoje?' (certo se o rank cabe na faixa do lugar). Grava quests/<id>.json com status open e briefing no mesmo turno; quem entrega dá o papel todo de uma vez."
}
```

### Texto 2 — `universes/mushoku_tensei/policies/narration.md` §6.4 (menu), saldo −26 B

- **atual:** `Antes de escrever, pergunte "isso está no estado?";` / `se não está, a opção vira a ação de buscar ("ir perguntar",` / `"procurar no arquivo").`
- **novo:** `O que não está no estado vira a ação de buscar ("ir` / `perguntar"); o que está vem inteiro, sem opção para o resto.`
- **sai:** a pergunta retórica "isso está no estado?" (a regra continua dizendo o mesmo).

### Texto 3 — `gm/oracle.md` §2, saldo −11 B

- **atual:** `` `mundo:<rank>` (`#skills.*.hidden_dc`; o `check` lembra quando a CD é à mão). ``
- **novo:** `` `mundo:<rank do esconderijo>` (não o da quest; `#skills.*.hidden_dc`). ``
- **sai:** "o `check` lembra quando a CD é à mão" (o lembrete continua no engine, `checks.py:321`).

### Trava A — `QUEST_NO_BRIEFING` (recusa no `apply`)

Quest `type: guild` criada sem `briefing` é recusada, com o texto apontando para
`guild.json#quest_card`. Só na criação: as 43 quests antigas sem `briefing` não mudam.

- reprova: a quest do T35 sem `briefing`; passa: a mesma com `briefing`.

### Trava B — `ORACLE_IS_PRICE` (recusa no `oracle`, ao lado do `ORACLE_IS_CHECK`)

Pergunta com número seguido de moeda (`\d[\d.]*\s*(cobres?|pratas?|ouros?)`) é recusada: valor sai
da tabela (`economy.json`) ou do NPC que cobra, nunca de um SIM. A lista de moedas vai em
`checks.json#oracle` (rede, como `ability_words`).

- Medido nos 108 oráculos das duas mesas: **2 disparos, os 2 certos** (T000031 "recompensa de 10000
  cobres"; T000027 "tributo regular mensal é de 10 cobres?", que é decisão do Walter ou tabela).
  Zero falso positivo: as 4 perguntas da klein com "ouro" (livro-caixa, T000123/T000125) não têm
  número e passam.
- reprova: T000031; passa: T000123.

### Trava C — `DC_WORLD_ABOVE_MORTAL` (recusa no `check`)

`check --dc mundo:<rank>` cuja CD passa de 20 (A, S e chefe B: acima do teto mortal de
`scale_bands`) exige `--why` com o que torna aquele obstáculo daquele rank; o porquê vai no
`dc_basis` do registro. Sem `--why`, recusa citando `gm/oracle.md` §2 e `attributes.json#scale_bands`.
Resistir ao veneno da própria aranha A segue valendo (`--why "veneno da aranha A do pedido"`);
achar uma bolsa nas teias, não.

- reprova: o check do T000037 original (`percepcao --dc mundo:A` sem `--why`); passa: o mesmo
  com `--why`, e `mundo:B` padrão (18) sem `--why`.

## Recomendação do Designer

Aplicar tudo. As três travas são recusa no ponto de uso, com o porquê na mensagem (o autor pediu
garantia, não etiqueta). Nenhuma aumenta a leitura por turno: o Texto 1 é JSON lido sob demanda, e
os Textos 2 e 3 têm saldo negativo. Agnóstico: tudo está em `rules/`, `policies/`, `gm/` e no engine.

**OOC à dante_silbern**, depois da leva: "pedido de guilda nasce inteiro pelas tabelas e entra
gravado (`status open` com `briefing`) no turno em que aparece; CD do mundo acima de 20 pede o
porquê". Sem retcon: os turnos aplicados ficam.

Fora deste recado, só para registro: o `loc_labirinto_oeste` nasceu no T35 com `fauna_band` D–S ao
lado de Ars (Asura é E–D). Labirinto tem faixa própria, então passa; não pede nada agora.
