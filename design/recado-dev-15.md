# Recado nº 15 (rascunho, 2026-11-02; espera o OK do autor) — idade e corpo de Gerard e Pernida (OOC e um [DEV] do recap)

> Saiu da conferência do recado nº 13: sem idade na ficha, os dois escapam do `BUILD_MISSING`, porque
> o `romance_eligible` falha com "idade desconhecida". O pedido é um OOC para a mesa da dante e uma
> correção pequena no recap.

## Decisão do autor (02/11)

"Eles ficam fora do romance com Dante, mas tem que ter a idade correta, podem ter romance em algum
ponto com outro npc todavia. Como todo mundo."

## O cânone (pesquisado na Bleach Wiki, 02/11)

- **Nenhum dos dois tem idade em número.** A ficha da wiki dá raça Quincy, aniversário e altura:
  Gerard, 7 de janeiro, 222 cm, homem; Pernida, 19 de janeiro, 150 cm, sem gênero.
- **Os dois são partes do Rei das Almas:** Gerard é o coração e Pernida é o braço esquerdo. Foram os
  únicos Sternritter com poder próprio desde o começo.
- **O piso vem do Rei:** Adnyeus separou os Três Mundos "há cerca de um milhão de anos". Pernida está
  fora do Rei há mais de mil anos (o braço que Ichibe levou à trégua com o Lichtreich).
- **Idade = 1.000.000 anos**, o piso que o cânone sustenta. O engine aceita o número:
  `birth.year` = 450 − 1.000.000 = −999550 dá 1.000.000 no `age_of` da dante, conferido.

## A mesa: 0 caso para trancar

- 0 turno da dante com flag `romance`, `intimidade` ou `sexual`.
- As arestas de Gerard e Pernida para Dante (e de Dante para eles) já têm `romance: false`.
- **Aviso ou recusa no engine para o par: recusados.** Não há caso para medir. A regra de mesa sai no
  recap toda retomada (`📜`, `engine/memory.py`), e a narração nunca a contradiz. Mas veja o [DEV]
  abaixo: hoje a linha sai sem o texto.

## [DEV] achado no caminho: o recap mostra a regra de mesa sem o texto

- O `engine/memory.py#fixed_lines` monta a linha `📜` com `r.get("name")` ou `lei.tema`. O formato
  documentado (`docs/state_format.md`, `world/table_rules.json`) e as regras reais usam `text`.
- **Medido na cópia do j3:** a linha sai `📜 Regras de mesa (…): TR0001 · TR0002 · … · TR0007`. São 7 de
  7 regras só com o id. O Mestre que retoma vê que a regra existe, mas não o que ela diz.
- **Pedido:** ler também `text` (`r.get("name") or r.get("text") or …`), com um teste que reprova (regra
  com `text`, linha só com o id) e um que passa. Vale para toda mesa, e é pré-requisito da regra de mesa
  abaixo.

## OOC para a dante (texto pronto, o Dev repassa ao autor)

> OOC: decisão do autor sobre Gerard e Pernida, sem /retcon de narração. Num turno meta:
> 1. `profile.birth` dos dois: `{"year": -999550, "season": "primavera", "day": 1}` (1.000.000 de
>    anos: são o coração e o braço esquerdo do Rei das Almas, partes dele desde que Adnyeus separou
>    os Três Mundos; o cânone não dá número, este é o piso). `profile.physically_adult: true`.
> 2. `profile.build` (o corpo que se vê vestido, uma linha, pela ficha e pelo cânone):
>    - Gerard: "colossal, 2,22 m, ombros e peito de barril, braços grossos de quem ergue escudo";
>    - Pernida: "1,50 m, esguio e magro, corpo e proporções de adulto, andrógino sob a capa".
> 3. Regra de mesa em `world/table_rules.json`, com `"scope": "mundo"` e o `turn` do turno meta:
>    `"text": "Gerard e Pernida não têm romance com Dante (decisão do autor); com outros NPCs adultos,
>    o romance pode nascer em jogo, como para qualquer um."` As arestas com Dante seguem
>    `romance: false`.
> 4. `engine validate`: o `BUILD_MISSING` dos dois não aparece; o recap mostra a regra com o texto
>    (depois da correção do [DEV] acima).
