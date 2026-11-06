# Casas e aluguel contra o salário (2026-11-06)

> Pesquisa aberta pelo autor depois do T000154 da dante ("ficou pesado o valor das casas"). Sai da árvore quando o que
> se buscava virar regra (README, fluxo 7).

## O que o T000154 fez

- **Duas casas em Ars**, com o valor rolado do `economy.json#acquisitions_gold` (SM §25):
  - a do ferreiro Kurt: 5 quartos e poço, **79 ouros** (`casa_urbana_simples`, faixa 30–80);
  - a da viúva Berta: 8 quartos e pátio murado, **133 ouros** (`casa_boa_capital`, faixa 100–250).
- **Aluguel:** 7% do valor ao ano, dividido por 12, o que dá 922 e 1.552 cobres por mês. O próprio Mestre escreveu
  "criação do GM, a tabela não tem aluguel". O aluguel aparece em 3 turnos da dante e em 1 da klein.

## As fontes

- **Salário, Inglaterra, século XIV:**
  - trabalhador braçal: cerca de £2 por ano, 1 a 2 pence por dia ([History Hit][hh]; [Goucher, preços medievais][gm]);
  - carpinteiro: 3 a 4 pence por dia, chegando a 5–6 depois de 1400 ([Carpenters, 1200–1540][tf]);
  - pedreiro na década de 1390: £8 por ano ([Goucher][gm]).
- **Casas, começo do século XIV**, quase sempre custo de construção ([Goucher][gm]; [Ye Olde Tyme News][yo]):
  - choupana: cerca de £2;
  - casa de fileira sólida na cidade: £5;
  - casa de artesão com loja, oficina e lugar para os ajudantes: £10–15;
  - casa de mercador: £33–66.
- **Aluguel:**
  - casa de artesão: cerca de 240 pence (20 xelins) por ano, em Londres;
  - choupana: 60 pence por ano ([C14 Price List][c14]);
  - isso é 12–25% da renda de quem mora, e 12,5% no caso do braçal.
- **Retorno do capital:** caiu de cerca de 10% por volta de 1300 para cerca de 5% em 1400 ([Clark, Microbes and Markets][cl]).
- **Cânone de MT:**
  - o Rudeus estima 1 ouro Asura em cerca de 100.000 ienes, e se espanta de os pais terem comprado um livro de 7 ouros
    ([TV Tropes][tv]);
  - o preço da casa de Sharia não apareceu: o wiki recusou o acesso (HTTP 402), e as resenhas só dizem que ele baixou o
    preço pela fama e pelos fiadores ([Light Novel Volume 8][lv8]);
  - o autor diz (06/11, "pelo que dizem") que a casa saiu por menos de 1.500 ouros Asura. Não achei a fonte em duas
    buscas. Se o número estiver certo, ele cai na faixa da mansão urbana com terreno (400–900) até o solar (1.000–3.000)
    do SM §25. Era uma "mansão assombrada", vendida com desconto, em Sharia. Isso confirma a escala do SM, em que casa é
    dinheiro grande, e não a contradiz.

## As contas

Base: o braçal histórico (£2 por ano) corresponde à leva do projeto, 300 cobres por mês, ou 3.600 por ano (`economy.json#soldo`).

| Casa | Histórico, em anos de braçal | Em cobres no projeto | Em ouros |
|---|---|---|---|
| choupana | 1 | 3.600 | ~2 |
| casa de fileira | 2,5 | 9.000 | ~4–5 |
| casa de artesão (loja e oficina) | 5–7,5 | 18.000–27.000 | ~9–14 |
| casa de mercador | 16–33 | 59.000–119.000 | **~30–60** |

- **Aluguel bruto histórico:** 8% ao ano na casa de artesão (240 pence sobre cerca de 3.000) e 12,5% na choupana.

## A minha opinião

1. **O valor da casa não está errado: o nome da faixa é que engana.** Os 30–80 ouros da "casa urbana simples" do SM
   batem com a **casa de mercador** da história (30–60 ouros pela conta acima), e a do Kurt tem 5 quartos e poço, na
   capital. O que pesa é que **a tabela não tem os degraus de baixo**: não há choupana, casa de fileira nem casa de
   artesão, que é onde mora quase toda a cidade. Por isso o Mestre só consegue oferecer casa de mercador.
2. **Comprar pesa, e é certo que pese.** 158.000 cobres são 22 anos de soldo de um guarda. Na história, uma casa
   desse tamanho também custava décadas de trabalho braçal.
3. **Alugar não pesa para o grupo.** Os 922 cobres por mês são 1,9% de um único cartão A (49.560), e divididos por
   quatro dão uns 230 para cada um.
4. **Os 7% do Mestre foram um bom chute, mas deviam ser regra.** O histórico vai de 8% a 12,5%. Hoje cada Mestre
   inventaria um número diferente.

## Proposta (ao DEV, com o OK do autor)

- **`economy.json#acquisitions_gold`, os degraus que faltam**, marcados como fonte histórica (camada 3, abaixo do SM):
  - `casebre`: 1–3 ouros;
  - `casa_de_fileira`: 3–6;
  - `casa_de_artesao`: 8–15;
  - a `casa_urbana_simples` ganha uma nota: "casa de burguês ou mercador, vários cômodos" (o SM do autor fica como está).
- **`economy.json#rent`:**
  - aluguel por ano: 8% do valor, ou 12% para casebre e casa de fileira;
  - por mês: o valor por ano dividido por 12;
  - um mês adiantado é costume.
  - Na casa do Kurt, isso dá 1.053 por mês, e não 922. **O T000154 fica como está:** é fato já aplicado, o preço que a
    dona pediu, e o `prices.json` guarda o preço praticado.

[hh]: https://www.historyhit.com/money-in-medieval-england/
[gm]: http://faculty.goucher.edu/eng240/medieval_prices.html
[tf]: https://www.tandfonline.com/doi/full/10.1080/03055477.2025.2516416
[yo]: https://www.yeoldetymenews.com/p/how-affordable-was-life-in-the-middle
[c14]: http://faculty.goucher.edu/eng211/c14_price_list.htm
[cl]: https://www.medievalists.net/2010/09/microbes-and-markets-was-the-black-death-an-economic-revolution/
[tv]: https://tvtropes.org/pmwiki/pmwiki.php/Literature/MushokuTenseiJoblessReincarnation
[lv8]: https://mushokutensei.fandom.com/wiki/Light_Novel_Volume_8
