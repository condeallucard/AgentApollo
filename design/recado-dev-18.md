# Recado nº 18 (rascunho, 2026-11-02; espera o OK do autor) — o desejo do PC tem campo e fica vivo

> Pedido do autor (02/11), depois do engano do Designer com Gerard e Pernida: "para evitar mais
> constrangimentos, coloque que Dante só se relaciona com mulheres ou mulheres trans caso apareça na
> história, mas acho difícil. E a preferência dele eu pedi para o Mestre anotar e queria que fosse vivo na
> campanha."

## Medida (dante_silbern, T001–T058)

- **A preferência está gravada e morta.** O T055 (meta) gravou `profile.preference` no Dante, com o motivo
  "preferencia_declarada_pelo_jogador": mulheres adultas de seios muito grandes, que ele liga a fertilidade
  e carinho por uma referência cultural japonesa, sem tratar aparência como prova de caráter. O campo não
  está no `docs/state_format.md`, e o engine não o lê em lugar nenhum (0 referências em `engine/`). Nenhum
  recap, `turn new` ou aviso o mostra ao Mestre.
- **A orientação não está gravada.** Não existe campo para ela, em nenhuma mesa. O engano com Gerard e
  Pernida nasceu dessa falta: o Designer leu a regra do romance pelo par, e não pelo PC.
- **O mundo não tem o gosto.** Há 4 mulheres adultas com ficha em 58 turnos (Helga, Lina, Marta, Mira),
  3 humanas e 1 bestial. Nenhuma tem o corpo do gosto: o `build` da Mira, a mais próxima, diz "seios
  médios".
- 0 turno com flag `romance`, `intimidade` ou `sexual`. Ainda não houve nenhum constrangimento, mas também
  não há nada que o impeça.

## Pedido (engine)

1. **`profile.desire` na ficha do PC**, documentado no `state_format.md` e com SCHEMA no validate:
   `{"attracted_to": ["f"], "taste": "<as palavras do jogador>"}`. O `attracted_to` compara com o
   `profile.sex` do NPC. Mulher trans se grava com o `sex` dela ("f"), e por isso "mulheres ou mulheres
   trans" é `["f"]`. Vale para todo PC e toda mesa. Sem o campo, nada muda.
2. **`DESIRE_ORIENTATION` (erro, no ponto de uso):** um turno com flag `romance`, `intimidade` ou `sexual`
   em que o PC e um NPC fora do `attracted_to` são o par é recusado. O NPC continua com vontade própria e
   pode desejar quem quiser, mas a cena não vira romance com o PC.
3. **Vivo no ponto em que o mundo ganha gente:** quando o turno cria um NPC adulto de um sexo do
   `attracted_to` e o põe em cena (o mesmo ponto do `FIRST_LOOK`), sai uma linha: "o gosto do jogador
   (`profile.desire.taste`) é um corpo que existe nesta cidade como qualquer outro: a ficha nova o tem ou
   não pela gente do lugar, e a prosa o descreve pelo `build`; nunca como prêmio nem como preço". O gosto
   entra no mundo como as raças entram na taverna viva: pela gente que mora ali, não pelo PC.
4. **No recap**, a linha 🔞 ganha "desejo de <PC>: <attracted_to>; gosto: <taste>", uma vez por retomada.

## Recusados

- **Contador do gosto** (avisar após N cenas sem uma adulta do gosto): mede palavra no `build`, e medir por
  palavra induz a enfiar a palavra. Medir à mão depois de 20 turnos.
- **Narrar a atração do Dante**: o desejo dele é do jogador (narration.md §1). O mundo mostra o corpo, e o
  jogador decide o que o Dante sente.

## OOC para a dante (depois da leva)

> OOC: num turno meta, sem /retcon: `profile.desire` no Dante, com `attracted_to: ["f"]` (mulheres, cis ou
> trans, decisão do autor) e `taste` com o texto que está hoje em `profile.preference`; `profile.preference`
> sai. Daqui em diante, adulta nova que entra em cena tem o corpo pela gente da cidade, e o gosto do Dante é
> um dos corpos que existem nela.

## Teste

- Uma flag `romance` com o PC e um NPC fora do `attracted_to` reprova; com um NPC dentro, passa; sem
  `profile.desire`, passa.
- Um NPC adulto novo do sexo do `attracted_to` em cena traz a linha do gosto; um de outro sexo não traz.
