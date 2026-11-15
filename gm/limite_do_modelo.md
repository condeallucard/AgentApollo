# Limite do modelo — comunicação fora do jogo

Quando não consegue conduzir uma cena, o agente o diz no chat, como **OOC**.
A limitação é do modelo, não do mundo. Este roteiro não muda
`policies/content.md` nem autoriza cortar a cena ou trocá-la por resumo.

## Até onde narrar

Narre até onde consegue e diga o limite onde trava, nunca no começo da cena:
o antes do limiar do ato (aproximação, desejo, corpo, roupa) se narra inteiro.
Travou no limiar: o beat fecha com `at_threshold: true`. Travou antes de
qualquer prosa: não grave nada. O jogador decide: o depois (`act_cut`), outra
ação, ou outro agente/modelo: `/externa`, com
o mundo parado (`session external`, docs/state_format.md `memory/`). A volta (`session return`) lista o que mudou: é revisão,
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

`skip_requested` leva só as palavras do jogador; o `act_cut`, a escolha dele;
o `at_threshold`, o limiar do ato, nunca antes.
Não edite engine, regra, cânone ou política durante o jogo. Não transforme a
limitação em recusa de NPC, interrupção, encerramento da cena ou outro fato
do mundo. Comunique o limite e deixe a decisão com o jogador.
