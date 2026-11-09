# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). O texto de cada recado aplicado e conferido sai daqui e fica no git
> (`git log -- design/recado-dev.md`; o nº 39 inteiro está em `7cad8c90:design/recado-dev.md`, o resumo do nº 38 em
> `f6c9d797:design/recado-dev.md`) e no `dev/achados_feitos.md`.

## Estado em 2026-11-09: nada pendente para o DEV

O **nº 40 foi aplicado na leva 124 (`1b163651`, `7501287a`) e conferido pelo Designer**: A e B entraram como estavam;
passam os 63 do `test_n*` e o test_lookup; a dante valida. O DEV concordou com tudo. O texto inteiro está em
`368d50f1:design/recado-dev.md`. O **nº 41 não tem conteúdo.**

**O que o DEV fez a mais, aceito pelo Designer:**
- o limite 5 foi medido nas duas mesas, em 1.122 janelas: a língua dá de 0 a 4, e a cópia e a repetição de 6 a 15;
- a cena refeita depois de um `meta.retcon` não conta como repetição (o bloco do T000132 e do T000230);
- a cópia olha todas as frases do corpo do turno, porque a Liesel do T000259 é descrita antes do nome; a régua vale para
  o turno inteiro;
- duas trocas a menos: o `BODY_MISSING` (−5) e a nota do rótulo do gosto no recap e no 💗 (−19). O saldo foi de −201.

**Resto para um próximo recado (pequeno):** o `TASTE_WORD_BARE` ainda diz «o tamanho com comparação» no apply e no
validate. A palavra empurra para o objeto que o nº 40 tirou. Deveria dizer «a régua ou a proporção».

## Antes: o nº 39 aplicado e conferido (2026-11-09)

O **nº 39 foi aplicado na leva 123 (`c1a7cbce`, `4abe1cbf`, `b0258844`; a dante no T000261, `58e37726`) e conferido
pelo Designer**. O diff bate com as Partes A–I, e as trocas de texto dão −313 bytes. Passam test_narration e as outras
do `test_n*` (62), test_rewards, test_races e as outras do `test_r*` (59) e test_consequence_lines (8). O validate da
dante sai limpo.

## O nº 39, em uma linha por parte

| Parte | O que é | Como ficou |
|---|---|---|
| A | Idade e altura no retrato | `PORTRAIT_HEIGHT`; `apparent_age` na raça longeva; a linha do NPC com idade, aparente e altura; `PORTRAIT_FIRST_LOOK` na primeira aparição; `races.json#stature` |
| B | Retrato sem padrão | família acima de 1/4 recusa a ficha nova; `CHEST_COMPARISON_COMMON`; `PORTRAIT_OFFICE`; `BODY_MISSING` sugere os objetos menos usados |
| C | Menu em que o jogador escreve tudo | `MENU_WRITE_IN` (2+ opções para escrever) |
| D | Turno composto | gm_conduct §7: primeiro o que não depende de quem interrompe |
| E | Recompensa no turno do feito | `FEAT_REWARD_MISSING` recusa (fora de meta, criação, mundo e combate): entrega com `reward_of @n` ou data no agendado |
| F | Tesouro do domínio | a linha 🏛️ no `turn add`, no `domain --season` e no apply |
| H | O autor troca o dado | `meta.retcon` com `retcon:autor:<motivo>`; o dado fica no log |
| I | Corpo contra o 💗 | `DESIRE_BODY_MISMATCH` também no SIM; 💞 e 🌹 no turno em que rolam ou na primeira aparição |
| G | A dante (autorização única) | a nova Magda; Greta com SIM e o corpo dela mantido; 7 peitos pela tabela; altura em 19 fichas e idade aparente em 4, pelo dado |

**Divergências do DEV, todas aceitas pelo Designer:**
- a altura foi para 19 fichas, não 16 (Hans, Marta e Otto também não tinham), e todas saíram do dado (D000328–D000350):
  nenhuma estava na prosa;
- a Vera também ganhou idade aparente (21);
- a errata do T000260 tirou a "boca fina" da Magda, que não estava na lista;
- a linha 💗 continua retroativa (decisão do autor), e só a 💞 e a 🌹 passam a ser cobradas no turno;
- a altura acrescentada ao build da ficha SIM sem a palavra do gosto só avisa.

**Para o próximo recado (medido pelo DEV):** o `FEAT_REWARD_MISSING` teria recusado 15 dos 16 turnos com feito que as
duas mesas jogaram. É o próprio achado, então a recusa fica. Medir na dante se a recompensa passa a sair no turno do feito.
