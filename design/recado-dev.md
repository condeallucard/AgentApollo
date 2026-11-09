# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). O texto de cada recado aplicado e conferido sai daqui e fica no git
> (`git log -- design/recado-dev.md`; o nº 39 inteiro está em `7cad8c90:design/recado-dev.md`, o resumo do nº 38 em
> `f6c9d797:design/recado-dev.md`) e no `dev/achados_feitos.md`.

## Nº 40 — liberado pelo autor (2026-11-09): o peito copiado da ficha

Responde aos dois achados do commit `1402818b` (o [DEV] do `check_first_look` e o [Design] da ficha como frase pronta)
e à proposta do DEV. **Decisão do autor sobre o fluxo:** se o DEV discordar de algum ponto, manda mensagem ao Designer
antes de escrever; se concordar com tudo, segue e resolve.

**O autor (2026-11-09):** «25 cm» e «tamanho de melões pequenos» não são descrição, porque «não geram visual»; a fruta
«não fala do peito em si» e «é até evitativa»; o número na ficha só serve se ajudar o Mestre a escrever; a descrição
muda com a cena (sol, escuro), e o vício é «sempre repetir a mesma coisa».

**Medido na dante pelo Designer** (frases do corpo, aquelas com seio, peito, aréola, mamilo, quadril, cintura, coxa
ou ventre, até 1.500 caracteres depois do nome; trechos de 5 palavras iguais):
- **Cópia da ficha** (build, body e chest), em 442 janelas: de 0 a 3 trechos em 438, que é coincidência da língua;
  a cópia está em Frida T000176 (5) e T000217 (7), Greta T000249 (10) e Liesel T000259 (12). A errata da Magda no
  T000259 (Parte G1 do nº 39, do Designer) pôs a frase da ficha e «uns 25 cm de lado a lado» na prosa.
- **Repetição** contra as 3 últimas aparições da mesma pessoa: de 0 a 3 em 430 das 442; de verdade, só Frida T000217
  (9), Pernida T000132 (6) e Gunda T000132 (5). O T000132 e o T000230 repetem um bloco inteiro para 6 pessoas (de 24 a
  85 trechos: Berta, Gerard, Rolf, Udo, Vera, o Rei). Veja o que é esse bloco antes de calibrar.
- **Número da régua na prosa:** só no T000259.
- **A culpa é do Designer também:** a tabela da Parte G3 do nº 39 encheu o `size` de objetos (tigela, moringa, odre,
  cântaro, bilhas), e o `fields.size` de hoje pede isso: «palmo, cm, mãos, copo, fruta».

**O que o Designer aceita da proposta do DEV:** os três pontos (a ficha guarda fatos; a prosa reescreve a cada cena; a
trava passa a pegar a cópia e a repetição), com os ajustes abaixo. Os dois parágrafos da Magda do DEV são bons: o
primeiro pega o limite da roupa e o movimento, e o segundo pega a luz.

**Não entra em regra nenhuma um exemplo literal**, nem o do autor (as veias na pele branca) nem os do DEV. A lição do nº
38 é que o exemplo vira a resposta do Mestre: as marcas da Hilda saíram copiadas da recusa, e a cicatriz e a sarda
viraram padrão. Os parágrafos do DEV podem servir de fixture nos testes, que o Mestre não lê.

---

### Parte A — A ficha guarda fatos, e a régua fica na ficha

1. `chest.fields.size`: «tamanho com comparação variada (palmo, cm, mãos, copo, fruta), nunca pelo ofício» →
   «a régua do Mestre (cm ou mãos) e a proporção no corpo dela, nunca pelo ofício». **−2**
2. `chest.fields.areolae`: «aréolas: tamanho com comparação, cor com referência, forma e relevo» → «aréolas: largura pela
   régua, cor com referência, forma e relevo». A cor com referência fica: o autor já perguntou «É de que cor?». **−5**
3. `portrait.slots.sob_a_roupa`: «aréolas e mamilos: tamanho com comparação, cor com referência» → «aréolas e mamilos:
   tamanho pela régua, cor com referência». **−5**
4. `chest.rule`: «o campo vazio e o tamanho sem comparação são recusados» → «o campo vazio e o tamanho sem régua são
   recusados». **−6**
5. Sai a lista `chest.objects`, e com ela o `CHEST_COMPARISON_COMMON` e a dica do `BODY_MISSING` que sugere os objetos
   menos usados: os dois empurram para o objeto. O `chest.source` ganha «; nº 40 (2026-11-09: 'não gera visual')».
   **−114**

O `portrait.comparison` (as regexes) continua valendo na ficha: o cm e a proporção («mais largos que…») passam, e o
`TASTE_WORD_BARE` segue como está. Objeto não é proibido: nada de lista de palavras proibidas. Só deixa de ser pedido.

### Parte B — A prosa reescreve a cada cena (`PORTRAIT_COPY`)

1. **`PORTRAIT_COPY`, recusa no apply**, sobre as frases do corpo da pessoa na janela dela na prosa:
   - 5 ou mais trechos de 5 palavras iguais ao build, ao body ou ao chest dela (cópia da ficha);
   - 5 ou mais iguais às frases do corpo dela nas 3 últimas aparições (repetição), no molde do `TASTE_WORD_REPEAT`;
   - um número da régua (cm, mm) numa frase do corpo.

   O limite de 5 sai da medida (natural de 0 a 3; cópia de 5 a 12). O DEV pode ajustá-lo com o corpus das duas mesas,
   dizendo o número.
2. `check_first_look`: na adulta SIM, sai a exigência da comparação e da palavra do chest. Fica só que os seios sejam
   nomeados na janela da primeira aparição. A qualidade da escrita o engine não mede: fica com a regra e com o
   `PORTRAIT_COPY`.
3. `portrait.reappearance`: «na reaparição, o que mudou (luz, roupa do dia, gesto, cansaço, o que o corpo faz agora) e
   uma marca; nunca o build copiado de novo» → «a cada cena, o corpo pela luz, roupa, gesto e olhar, e uma marca; sem
   copiar a ficha nem a última cena, sem a régua (PORTRAIT_COPY)». **0**
4. `portrait.comparison_note`: «o tamanho com comparação (recado nº 38 B): 'do tamanho de', 'da largura de', 'maior
   que', 'como uma', a medida; sem acento (o engine dobra o texto)» → «a régua da ficha (recado nº 38 B), nunca na
   prosa; sem acento (o engine dobra o texto)». **−62**

Testes que reprovam e passam: a cópia da ficha (o T000259 da Liesel como está hoje), a repetição, o cm na prosa, e os
dois parágrafos do DEV passando.

### Parte C — As fichas da dante, pelo caminho de sempre (OOC ao Mestre da mesa)

Não há autorização nova para o DEV escrever na campanha. O DEV escreve o texto no OOC da leva, para o autor colar na
mesa: num turno `meta.config`, o Mestre da dante reescreve o `chest.size` e o `chest.areolae` das 8 fichas (Anke, Elin,
Frida, Greta, Gunda, Liesel, Lotte e Magda) pelo campo novo, com a régua e a proporção no corpo dela, sem objeto. Os
pesos que dão quilos por seio ao pé da letra saem: o odre, o cântaro e as bilhas. Os corpos e o dado do 💗 ficam. Já está
com o autor uma linha do Designer para Irma, Tália e Vera (o `chest` que falta e a palavra do gosto) e para o build da
Magda. Se o OOC da leva 123 ainda não foi colado, as duas linhas vão juntas.

**Saldo das trocas: −194 bytes** (A −132, B −62), cada troca ≤ 0.

---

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
