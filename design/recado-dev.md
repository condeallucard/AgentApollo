# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). O texto de cada recado aplicado e conferido sai daqui e fica no git
> (`git log -- design/recado-dev.md`; o nº 40 inteiro está em `368d50f1:design/recado-dev.md`, o nº 39 em
> `7cad8c90:design/recado-dev.md`) e no `dev/achados_feitos.md`.

## Nº 41 (2026-11-29, liberado pelo autor no pop-up): o recado de NPC não é pulo

**Achado:** DEM-20261129-01 (dante T000218). O jogador manda a Frida ao palácio com a resposta e diz, pelo Elo, «vá
logo e volte, porque hoje ela dá banho no Rei». A narração segue a Frida por 240 minutos: a Hilda lê a carta, falta a
tina (oráculo NÃO), a Frida compra uma por 42 cobres e o Gerard traz, a água esquenta e o banho começa. O Dante não decide
nada no meio.

**Medido (29/11):** a don e a dante têm 58 turnos com recado na entrada. 17 passam de 1 hora, e em 16 deles o jogador
pediu o pulo ou é o próprio PC que anda (o PC que vai buscar alguém resolve no turno, como no don T000139/T000140). O
T000218 é a única falha. A don faz certo: no T000156 e no T000158 o recado sai de cena com o lacaio ou o pajem e a
resposta chega por `schedule`. A regra existe (`gm_conduct.md` §7, turno composto só a pedido), mas não diz que «vá e
volte» não pede pulo, e o Mestre leu o «hoje ela dá banho» como pedido.

**Troca 1**, `universes/mushoku_tensei/policies/gm_conduct.md` §7, no item do turno composto:

- atual: `real, revelação ou cena de vínculo; pulo: \`SKIP_SHORT\`.`
- novo: `real, revelação ou cena de vínculo; pulo: \`SKIP_SHORT\`.` e, na linha seguinte do mesmo item,
  `Recado a NPC não é pulo: ele sai de cena e volta por \`schedule\`.` (+69 bytes com a quebra e o recuo)

**Troca 2**, `universes/mushoku_tensei/policies/narration.md` §3, depois da tabela (a parte que sai repete o §2, «sem
teto rígido», e o `engine/narration.py:170` já diz o mesmo no código):

- atual: `As faixas de parágrafos são piso e ritmo típico, não teto: cena de` / `diálogo abre um parágrafo por fala e passa da faixa sem erro (§2).`
- novo: `As faixas de parágrafos são piso e ritmo típico, não teto (§2).` (−72 bytes)

**Saldo:** −3 bytes no que o Mestre lê. Nenhum aviso novo, nenhuma mudança no engine. O DEV vê se o Naruto precisa da
mesma linha (ele não tem `policies/` próprio) e se algum teste cita a frase que sai.

**Medir depois:** o próximo recado a NPC nas mesas (don, dante, giraud) para no PC e a volta chega por agendado?

## Resto para um próximo recado (pequeno)

O `TASTE_WORD_BARE` ainda diz «o tamanho com comparação» no apply e no validate. A palavra empurra para o objeto que o
nº 40 tirou. Deveria dizer «a régua ou a proporção».
