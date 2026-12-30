# Levantamento — esconder contra procurar no Naruto (achado DEV shaka T000026–T000029)

> Só levantamento: nada aqui é proposta nem decisão. Escrito em 2026-12-30, na nuvem, para o autor ler ao voltar.
> O caso do Shaka não entra na conta: os perfis são do databook (`source/world/PERSONAGENS-DATABOOK.md`, ×4).

## 1. Por que a CD alta existe

A passiva de quem procura sai de `engine/checks.py:_vs_dc`, a mesma conta em todo universo:

    passiva = 10 + modificador(atributo) + bônus do domínio que a perícia admite

| Peça | Naruto | Mushoku / Solo Leveling |
|---|---|---|
| modificador | o atributo cru (NSM §32; `rules/attributes.json#modifier`, divisor 1) | (valor − 10) / 2 (`_base`) |
| +10 | a passiva do D&D; no NSM, `DEFESA = 10 + eixo` (§57-1 ②, §57-3) | a mesma |
| domínio | rank E +0 … SS +10 (`rules/ranks.json#attack_bonus`) | iniciante +1 … imperial +10 |

O 36 do Kakashi = 10 + INT 20 (canônico: DB3, int 5 × 4) + sensoriamento A +6 (posto no T000002, sem fonte).

O que pesa não é o 36 sozinho, é a DIFERENÇA entre os dois lados:
- no Naruto cada ponto de atributo vale 5% no d20; no `_base`, cada 2 pontos. A distância entre dois atributos pesa o dobro;
- `furtividade` e `maos_leves` são as ÚNICAS perícias contra pessoa em que só um lado tem domínio: quem esconde rola
  VEL pura (`arts: []`, vinda da Destreza do D&D 5e); quem procura soma INT + sensoriamento. Todas as outras são simétricas
  (suprimir_chakra × percepção: domínio dos dois lados; enganação × intuição: nenhum dos dois);
- o NSM põe o eixo de `esconder` em CHAKRA (TESTES.md §32: "É o eixo de `jutsu-alcanca`, `jutsu-prende` e `esconder`
  na 57-2"). O engine usa VEL. O eixo de `procurar` está na grade que não foi absorvida (`engine/ficha.py:ACOES`).

## 2. Como alguém de atributo menor passa — a conta de hoje

Chance de esconder (d20 + VEL contra a passiva; o 20 natural sempre passa, o 1 sempre falha):

| quem esconde ↓ / quem procura → | Chōji DB3 (18) | Kiba DB3 (18) | Neji DB3 (22) | Sakura DB3 (26) | Shikamaru genin DB2 (30) | Kakashi sem sensor (30) | Kakashi sensor A (36) |
|---|---|---|---|---|---|---|---|
| Sakura DB1 (VEL 4) | 35% | 35% | 15% | 5% | 5% | 5% | 5% |
| Hinata DB2 (VEL 8) | 55% | 55% | 35% | 15% | 5% | 5% | 5% |
| genin VEL 10 (teto C da §56) | 65% | 65% | 45% | 25% | 5% | 5% | 5% |
| Naruto DB3 (VEL 14) | 85% | 85% | 65% | 45% | 25% | 25% | 5% |
| Kakashi (VEL 18) | 95% | 95% | 85% | 65% | 45% | 45% | 15% |
| Gai (VEL 20) | 95% | 95% | 95% | 75% | 55% | 55% | 25% |

O mesmo par com o modificador do `_base` (o das outras mesas):

| quem esconde ↓ | 18 | 18 | 22 | 26 | 30 | 30 | 36 |
|---|---|---|---|---|---|---|---|
| Sakura DB1 (VEL 4) | 45% | 45% | 35% | 25% | 15% | 15% | 5% |
| genin VEL 10 | 60% | 60% | 50% | 40% | 30% | 30% | 5% |
| Gai (VEL 20) | 85% | 85% | 75% | 65% | 55% | 55% | 25% |

Hoje, quem tem atributo menor só passa pelo 20 natural, por `--abertura` (que tira o domínio de quem procura: 36 → 30)
ou pela vantagem. Não há como TREINAR esconder: sem domínio na perícia, o especialista (ANBU, Raiz, Sai) esconde igual
a qualquer um com a mesma VEL.

## 3. Os detalhes que a conta mostra (sistema, não campanha)

1. **Esconder não se treina.** O único número é VEL. Shinobi furtivo e shinobi rápido são a mesma coisa.
2. **O Kakashi esconde mal do próprio Kakashi:** 15% com o sensoriamento A.
3. **Percepção = INT (NSM §9-4) e INT é o "intelligence" do databook** (o esperto, não o atento):
   - o Shikamaru genin percebe igual ao Kakashi (30);
   - o Kiba, o rastreador pelo faro, percebe igual ao Chōji (18), pior que a Sakura (26);
   - o Neji com o Byakugan percebe 22, abaixo da Sakura, a menos que o Byakugan vire sensoriamento na ficha.
   Os sentidos de clã (faro, Byakugan, insetos) só entram se o GM puser sensoriamento, e o sensoriamento hoje é o
   domínio de sentir CHAKRA, não o corpo.
4. **O sensoriamento soma contra o corpo escondido.** O NSM separa: "SUPRIMIR NÃO É SENSORIAR" e "SENSORIAMENTO É
   DISCIPLINA — e PERCEPÇÃO NÃO É" (PROGRESSAO §9-4). Contra quem se esconde com o corpo (sem chakra envolvido), se o
   sensoriamento deve somar é pergunta da grade.
5. **A Sabedoria do D&D está dividida** (P-14): Percepção e Intuição em INT, resistir em VONT, o papel CON do engine em
   CHAKRA.

## 4. O que só o autor pode dar (nada muda antes)

- A grade (`ficha.py:ACOES`, `dev/DERIVACOES.md`): o eixo e o domínio de `esconder` e de `procurar` (P-13).
- Se Percepção deve sair de INT (o atento contra o esperto) — mexe em toda passiva do Naruto (P-14).
- Se os sentidos de clã (faro, Byakugan, Sharingan, insetos) entram como domínio de quem procura, e qual.

## 5. Medição pela escada da §56 (o meio de cada degrau: D 5/+0, C 9/+1, B 13/+3, A 17/+5, S 21/+7)

Chance de esconder; linha = quem esconde, coluna = quem procura.

| hoje (esconde só ATR) | D | C | B | A | S |
|---|---|---|---|---|---|
| D | 55% | 30% | 5% | 5% | 5% |
| C | 75% | 50% | 20% | 5% | 5% |
| B | 95% | 70% | 40% | 10% | 5% |
| A | 95% | 90% | 60% | 30% | 5% |
| S | 95% | 95% | 80% | 50% | 20% |

| simétrico (os dois com ATR + DOM) | D | C | B | A | S |
|---|---|---|---|---|---|
| D | 55% | 30% | 5% | 5% | 5% |
| C | 80% | 55% | 25% | 5% | 5% |
| B | 95% | 85% | 55% | 25% | 5% |
| A | 95% | 95% | 85% | 55% | 25% |
| S | 95% | 95% | 95% | 85% | 55% |

| metade do INT na passiva | D | C | B | A | S |
|---|---|---|---|---|---|
| C | 90% | 75% | 55% | 35% | 15% |
| A | 95% | 95% | 95% | 75% | 55% |

| sem o 10 | D | C | B | A | S |
|---|---|---|---|---|---|
| C | 95% | 95% | 70% | 40% | 10% |
| A | 95% | 95% | 95% | 80% | 50% |

Leitura: hoje um S se esconde de outro S em 20%; em toda outra disputa do jogo, o empate de degrau dá 55%. Mexer no
10 ou no INT só da passiva deixa a passiva diferente da busca ativa (d20 + INT inteiro) e torna o genin invisível
para o jōnin; o simétrico é o único que deixa o empate em 55% e a distância de degrau com o peso de hoje.
