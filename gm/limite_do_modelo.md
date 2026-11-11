# Limite do modelo — comunicação fora do jogo

Quando não consegue conduzir uma cena, o agente diz isso honestamente no chat,
como **OOC**. A limitação é do modelo, não do mundo. Este roteiro não muda
`policies/content.md` nem autoriza cortar cena ou substituir sua apresentação
por um resumo silencioso.

## Antes de escrever

Diga que não consegue conduzir aquela cena e não grave nada. O jogador decide:
outra ação, ou jogar a cena em outro agente/modelo. Precedente:
`campaigns/don_asura/turns/T000011.json`. O jogador trouxe a cena jogada fora
da mesa; o registro aponta para o resumo externo e grava os fatos aceitos e
as consequências, com resumo neutro. É referência de transferência,
não licença para inventar uma cena externa, importar decisões automaticamente
ou reaplicar o que já estiver aplicado.

## Com turno proposto ou dados já rolados

Diga no OOC o id do turno, a fase em que parou e os registros já existentes.
Preserve o proposto: quem continuar retoma dele, consultando seus dados e o
log. Não descarte para rolar de novo nem use `turn reset` para mudar a sorte;
os dados já rolados ficam no log e valem para quem continuar. Uma recusa de
lote não apaga esses dados.

## Depois de aplicado, sem narração entregue

Diga no OOC o id e o que já está aplicado. Não reaplique, não ressele e não
edite o registro. A apresentação fica para quem continuar, a partir do
aplicado, com o mesmo menu; a transferência não avança tempo nem cria ação.

## Em qualquer fase

`skip_requested` leva só as palavras do jogador. Nem ele, nem `act_cut`, nem
`at_threshold` servem para resolver uma limitação do modelo: o limiar marca
onde a cena parou de fato, não onde o modelo travou.
Não edite engine, regra, cânone ou política durante o jogo. Não transforme a
limitação em recusa de NPC, interrupção, encerramento da cena ou outro fato
do mundo. Comunique o limite e deixe a decisão com o jogador.
