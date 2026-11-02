# Plano — motor de instituição (os 3 [DEV] do j3)

> Dev, 2026-11-02. Base: o desenho do Designer (`design/laudo-j3-T01-T07.md`, "A pergunta do Dev"), os três
> achados abertos do j3 em `dev/achados.md` e a cópia `dev/playtest/rodada3/copia/rei_que_delega`.
> Plano para o autor escolher; sai da árvore quando a leva fechar.
>
> **Decisões do autor (2026-11-02, pop-up):** as quatro recomendadas: o desenho do Designer sobre `projetos` e
> `ministros` (maturação fixa por tipo); a legitimidade medida dos insumos do SM §30; o sentimento com passo por
> alcance; as fontes com número e a tabela de soldo. A implementação vem depois dos itens do Designer.

## 1. O que já existe (e o que falta)

| Peça do desenho | Já existe no engine | Falta |
|---|---|---|
| maturação em estações, custo por estação | `projetos[]` (`custo_estacao_copper`, `estacoes_restantes`, `status`) no `domain --season` | a instituição não acaba quando matura: ela **passa a valer** |
| dono que responde e relatório por estação | `ministros[]` + `domain_reports` obrigatório (`DELEGATION_REPORT`) | o relatório é texto; não há "produziu, falhou ou nada" |
| gestor NPC, negócio sem dono definha | `economy.json#business.absent_owner` (SM §26) | não liga ao domínio |
| oposição com rosto | `domain.faceless_opposition` (D4, leva 63) | não liga ao "quem perde" de uma instituição |
| fundo próprio | **nada**: o `fundos` da Caixa da Guarda é um campo que ninguém lê | tudo |
| régua de legitimidade | `throne_axes` são só 4 nomes | o número |
| passo do sentimento por decisão | só o teto da devoção (10 por turno) | a tabela (o +2/+2 do T10 saiu de cabeça) |
| fontes da renda | `fontes` em texto | o número por fonte (o 300/400/200 do pedágio saiu de cabeça) |

O SM (§30) já pede metade disso: "projetos em andamento avançam (estrada, muralha, **academia** — cada um com custo
total e estações restantes)", "o conselho age com personalidade" e, na régua entre tronos, os quatro eixos "anotados
por potência relevante… nunca 'sensação de quem é mais forte' improvisada na hora". Ele **não** dá número para os
eixos nem para o passo do sentimento: esses números são `rpg_adaptation` (o SM é norte).

## 2. Bench com os números da cópia

**Caixa da Guarda em 8 estações** (a fase 3 do programa), com o fundo e a garantia do tesouro processados no
fechamento. Entrada 64.800 c/estação (1/50 do soldo de 1.800 guardas); viúva = metade do soldo = 900 c/estação;
sobra do tesouro = 89,1 Ouros/estação (renda − despesa − juros de Shirone, `season_charges`).

| Cenário | Fundo no fim | O tesouro pagou |
|---|---|---|
| paz (só a Marthe) | 255,6 Ouros | 0 |
| guerra no ano 2, 100 mortos no ano (a nota da Fazenda) | 143,1 Ouros | 0 |
| uma batalha no ano 2 com 300 mortos (5% da leva) | 0 a partir da E6 | 284,4 Ouros; **115% da sobra por estação** da E7 em diante: o tesouro fica negativo e o fechamento já cobra a dívida |

A "nota da Fazenda" ("sem teto: 45 contra 32") vira conta: o ano de guerra que ela temia não toca o tesouro em 2
anos, mas uma batalha grande quebra o reino em 3 estações. É o que a lei do custo da guerra (`TR0007`) manda a
Fazenda ler no conselho, e hoje ninguém consegue calcular.

**As 9 instituições pelas qualidades do REIGN** (Força, Tesouro, Influência, Território, Soberania; o Naruto do
autor mede as 5 em `engine/organizacao.py`). Contagem do Dev pelos textos das regras de mesa: nenhuma tem insumo em
3 ou mais qualidades; 6 têm em 1 (o arquivo, o pedágio, o Livro, o dízimo, a escola, a mesa da escola), 1 tem em 2 (a
Caixa) e 2 em nenhuma (a medida única, a lei do custo da guerra). A ficha de 5 notas sairia ~80% vazia: o j3 cria
**leis e procedimentos**, não companhias. O REIGN serve ao motor de Organização (banco, guilda, ordem, exército), que
fica para depois.

**Maturação por relógio** (Blades, o relógio do treino): 9 instituições × 8 estações = 72 `check` na fase 3, só para
amadurecer. Com a maturação fixa, são 0, e o dado fica para quando há risco.

## 3. Opções por achado

### Achado 1 — Instituição sem motor

- **A (recomendada): o desenho do Designer, montado sobre `projetos` e `ministros`.** `instituicoes[]` na ficha do
  domínio. Na fundação, o Mestre escreve 3 campos: `dono` (NPC com ficha), `custo_estacao_copper` (0 se não custa) e
  `ganha`/`perde` (ids com rosto), mais `eixos` e `regra` (o `TR`). O engine guarda `maturacao` (estações por tipo,
  tabela em `domain.json#institutions`: lei ou procedimento 1, ofício ou arquivo 2, escola, banco ou ordem 4) e
  `estado` (nova → funcionando → falhando). `fundo` opcional: `{saldo, entrada, saidas[], garantidor}`.
  O `domain --season` debita o custo, move o fundo (o garantidor cobre o rombo e entra na despesa), amadurece e
  **recusa o fechamento** sem um `domain_reports` por instituição com `resultado: produziu|falhou|nada` (a mesma
  recusa dos ministros; com risco, o `check` do dono). `INSTITUTION_FACELESS` quando o dono ou um perdedor não tem
  ficha e `agent_state` (reusa o `faceless_opposition`). Custo: 1 leva.
- **B: A com maturação por relógio** (enche com a folga do `check` do dono). Mais variância, 72 dados na fase 3.
- **C: as 5 qualidades do REIGN por instituição.** Reprovada pelo bench para leis; guardar para o motor de Organização.

### Achado 3 — Legitimidade e sentimento sem régua

- **Legitimidade, recomendada: medida, nunca escrita.** O engine soma os insumos que o SM §30 lista ("há quanto tempo
  governa, sangue/direito reconhecido, apoio da religião de Milis, tratados") com pesos de mesa:

  | Insumo | 0 | 1 | 2 | 3 |
  |---|---|---|---|---|
  | anos no trono | < 1 | 1–5 | 6–20 | > 20 ou dinastia |
  | direito | conquista | aclamação ou eleição | sangue | — |
  | Milis | hostil (−1) | neutra | — | unção (+2 sobre neutra) |
  | reconhecimento | — | 1 potência de reino ou mundo em tratado | 2+ | — |

  Thalmark hoje: 1 + 0 + 0 + 1 = **2 de 9**, o "parvenu" das casas antigas. A unção que o rei negociou no T11 levaria
  a 4: o número mostra o peso do que ele trocou por ela. Por potência do mapa (a régua entre tronos). A aceitação de
  cada facção continua sendo o `relation_to_pc` que já existe.
  *Alternativa:* status −3…+3 por facção (Blades), movido pelo GM com tabela. Mais simples, mas escrito à mão.
- **Sentimento, recomendado: passo por alcance da decisão pública** em `popular_sentiment.step`: local (uma vila) ±2,
  região ±5, reino ±10 (o teto que a devoção já tem); instituição que "produziu" na estação dá o passo da região onde
  opera, e "falhou" o tira. *Alternativa:* `check` de CAR do governante por decisão (mais um dado por turno; o PC
  com CAR alto passa sempre, o que é aceito, mas é burocracia).

### Achado 2 — Economia sem granularidade

- **Recomendada: `fontes[]` com número** (`{nome, renda_estacao_copper, regiao}`; a soma bate com `renda_estacao`,
  `DOMAIN_SOURCES`). A política sobre uma fonte (o pedágio) é uma instituição com `fonte`: "produziu" +5% da fonte,
  "falhou" −5%, dentro do teto anti-inflação que já existe (renda ≤ 1,5× a arrecadação esperada). Mais o soldo
  (guarda, cavaleiro, leva) em `economy.json`, como `rpg_adaptation` com nota.
- *Alternativa barata:* fontes em texto e a divisão por `roll --why` quando uma petição pedir (procedência sem campo
  novo; o número não persiste e o próximo GM refaz).

## 4. Ordem proposta

1. **Leva A**: instituição + fundo + relatório + `INSTITUTION_FACELESS` (`engine/domain.py#season_plan`, esquema, `domain.json#institutions`, `gm/domain.md`, skill `rpg-domain`; testes que reprovam e passam: relatório que falta, perdedor sem rosto, rombo do fundo pago pelo garantidor). `gm/domain.md` tem 6.407 de 6.500 bytes: o texto vai no JSON, a regra de mesa só aponta.
2. **Leva B**: legitimidade medida, passo do sentimento, fontes com número.
3. **Na cópia do j3**, um turno meta: as 9 instituições com os 3 campos, a Caixa com o fundo, e os rostos de Markien,
   Valdren e das casas antigas (o passo 2 da retomada do T13, que já estava marcado).
