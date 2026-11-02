# Laudo do Designer — piloto j3 "O Rei que delega", T01–T07 (condução e narração)

> Pedido: recado do Dev nº 1 (`dev/recado-designer-1.md`, 02/11). A trava saiu por decisão do autor.
> Material: `dev/playtest/rodada3/transcript.md`, `atritos.jsonl`, `relatorio.md` e uma cópia da
> campanha `rei_que_delega` no scratchpad do Designer, para não cruzar com o Dev. O lado do engine é
> do Dev.

## Medida

- `engine narration` com o engine de hoje (61 levas depois): **100% em 8 turnos**. O "Vossa" já
  não acusa. A máquina não vê nada; o que vem abaixo é leitura de página.
- **Relógio:** os 7 turnos somam **64 minutos de jogo** (08:00 → 09:04 do dia 1), todos na mesma
  audiência, com uma petição por turno.
- **Origem das 5 instituições** (as do relatório):

| Turno | Instituição | De onde veio o núcleo |
|---|---|---|
| T02 | arquivo da Inteligência | do jogador (o menu não o tinha) |
| T04 | pedágio pela carga | do jogador (a opção 2 era a versão simples) |
| T05 | medida única | da pergunta da Adelheid e da opção 1 do T04; as pedras são do jogador |
| T06 | Livro das Petições | **da opção 3 do T05** (`[Antecedente: estatística…]`); o "caso igual" é do jogador |
| T07 | Caixa da Guarda | **da opção 3 do T06** (`[Antecedente: economia…]`: "um cobre de cada soldo vai para uma caixa da guarda") |
| T08 | garantia do tesouro | **da opção 3 do T07**, quase igual |

  Somando: em 3 das 6 jogadas institucionais, o menu do GM trouxe a invenção pronta, e o jogador
  só a montou. Outra opção do mesmo tipo, que o jogador não escolheu: T03 nº 4, "companhia com
  cotas".
- **Consequência em cena:** 5 de 5 instituições tiveram reação de quem está na cena, com as
  ferramentas que já existem:
  - Isolde: "papel escrito é papel que se rouba", e propõe cifra e duas chaves;
  - Ulrich, Hilda e Adelheid: a escrita, o coletor e a medida;
  - os moleiros aprovam e os nobres zombam;
  - "igual para o nobre?", e o Theodric oferece escribas;
  - a Hilda faz a conta da caixa.
- **Depois da cena:** só 1 de 5 tem um efeito que o mundo lê depois (o pedágio, revisão agendada
  no `SCH0002`). O que existe das outras quatro são o texto na regra de mesa, um rumor e o campo
  `fundos`, que o fechamento da estação não move.

## Achados [Design] (códigos do programa §6)

| # | Turno | Código | Grav. | Achado |
|---|---|---|---|---|
| D1 | T03, T05, T06, T07 | `INCOERÊNCIA` | **2** | **O menu entrega a invenção da Terra pronta.** A `narration.md` §4 autoriza `[Antecedente]` como "a porta que só esse PC tem", e o exemplo é uma porta ("olhar o ferimento como quem já operou"). O `origins.json#…earth_teaching.player_brings` diz que "o saber da Terra é do jogador: o GM não o põe em foco nem o usa como gancho". A regra não marca onde fica a linha entre as duas, e o GM, sob a etiqueta, escreveu a solução: companhia com cotas, caixa por contribuição, garantia do tesouro. No piloto isso pesa duas vezes: o jogador cego deveria ser o inventor, e 2 dos 3 atritos g2 de "instituição" nasceram de opção do GM. |
| D2 | T04, T05 | `PASSOU_INDEVIDO` | 1 | **A leitura do salão vira veredito do GM.** Em 2 de 7 turnos, o 🏛️ julga a decisão do PC em vez de dizer o que cada facção quer: "saiu com uma chance, não com uma esmola, e sabe a diferença"; "o riso delas é de quem não entendeu". No T02 e no T06 a forma está certa ("o Vale quer…; as casas querem…"). Uma linha na regra resolveria, mas fica na fila: é g1 e é aplauso, não erro de fato. |
| D3 | T01–T07 | `BUROCRACIA` | 1 | **Ritmo:** 64 minutos em 7 turnos. A saída esteve no menu em 3 turnos ("encerrar a audiência, conselho à tarde"), e o jogador escolheu ficar, o que é agência dele. O peso vem do orçamento do programa (30 turnos), não de regra quebrada. O Dev já vai fechar a audiência em bloco no T08. Não pede texto. |
| — | T07 | (Dev) | — | Os mortos em serviço saíram de um `roll 2d4`. Número de fato do mundo, sem `oracle --why`, é procedência: fica com o Dev. |

**Sem achado** (conferido): as vozes dos NPCs são distintas e saem da ficha (Hilda seca e
numérica, Kurt de quartel, Isolde em frases inteiras, Theodric de púlpito); o mundo vivo funcionou
(o Theodric entra pela iniciativa e oferece escribas); o menu tem saída e não decide pelo PC; o
OOC foi respondido em 1–2 frases sem arquivo; o "Vossa" já não acusa.

## A pergunta do Dev: condução ou motor?

**A medida responde que é motor.** A condução em cena já funciona: 5 de 5 instituições ganharam
reação, custo dito e alguém que desconfia, só com o que existe (a reação de facção, a voz da ficha,
a conta da Hilda). O que falta é o depois. Nenhuma instituição vira algo que o tick, o fechamento da
estação ou o próximo GM leiam: a regra de mesa é texto, o `fundos` fica parado, e "o sucessor lê o
arquivo" não tem onde morar.

**O que o Mestre precisa decidir em cena** quando o jogador cria uma instituição: só três coisas, e
todas já estão na fala dos NPCs:

1. **Quem opera e responde** (um NPC: o arauto, a Isolde, dois guardas com as chaves). Sem dono,
   não há quem falhe nem quem traia.
2. **Quanto custa por estação**, com o número da tabela; se a tabela não tiver, é atrito
   `SISTEMA_RASO` do Dev, não decisão do GM.
3. **Quem ganha e quem perde.** As facções e o eixo do trono que ela toca. O efeito sai na
   estação, não no turno.

**O que o motor faz** (o Dev desenha; esta é a recomendação do Designer):

- A instituição mora na ficha do domínio com esses 3 campos e mais 2 do engine: a maturação (em
  quantas estações ela passa a valer; um livro de precedentes sem casos não vale nada no 1º dia) e
  o estado (nova, funcionando, falhando).
- O `domain --season` debita o custo, move o saldo de fundo, amadurece e lista cada instituição ao
  GM com uma pergunta: "produziu, falhou ou nada?". A resposta vai pelo dono, com o `check` dele
  quando houver risco. Assim o relatório de pasta da fase 3 do programa nasce sozinho.
- A legitimidade com número (os `throne_axes` com valor) e o efeito de política de pedágio são
  outros dois atritos do Dev. O motor de instituição só precisa saber em que eixo cada uma mexe.
- **Economia de uso:** o Mestre escreve 3 campos uma vez, na fundação, e mais nada por turno.

**Ligação com o D1:** com o menu sem a invenção pronta, o jogador cria menos instituições por
turno (2 de 5 eram dele de verdade), e o motor recebe menos casos de mentira.

## Saída

- D1 vai no recado nº 12 (`design/recado-dev-12.md`), com o texto pronto e saldo 0. Precisa do OK do
  autor.
- D2 entra na fila da `MEMORIA.md` (g1). D3 não pede nada.
- Os turnos T08–T12 eu audito quando o Dev mandar o "pronto" de cada um.
