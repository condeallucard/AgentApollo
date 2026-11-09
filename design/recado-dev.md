# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). O texto de cada recado aplicado e conferido sai daqui e fica no git
> (`git log -- design/recado-dev.md`; o nº 37 inteiro está em `a53ed722:design/recado-dev.md`, e o resumo do que virou,
> em `94136fbc:design/recado-dev.md`) e no `dev/achados_feitos.md`.

## Recado nº 38 — o retrato que cabe só nela, e o desejo de cada NPC

> **RASCUNHO.** Ainda não liberado pelo autor; não enviar.
> **Origem:** os dois achados de 08/11 sobre o TASTE_WORD (dante T000240) e a conversa do autor com o Designer no mesmo
> dia. O achado [DEV] do TASTE_WORD fica respondido por este recado (Partes A a C); o [Design] do retrato robotizado,
> pelas Partes B e C.
> **A causa comum:** o Mestre escreve o que cabe em qualquer mulher. A palavra do gosto, a aréola "larga e redonda", o
> "corpete que mal segura", a cicatriz "fina e branca" e a sarda saem iguais em toda ficha. E a ficha sai igual porque a
> regra e o engine dão exemplos literais que o Mestre copia.

### A lição que vale para o recado inteiro

**Exemplo literal no que o Mestre lê vira a resposta dele.** Medido na dante:
- a recusa do `PORTRAIT_MARKS` (`engine/apply_narrative.py`, ~l. 325) dá como exemplo "sardas miúdas no dorso do nariz" e
  "pinta junto ao canto esquerdo da boca", e a Hilda tem as duas, quase palavra por palavra;
- o aviso do `validate` (~l. 951) e o `narration.json#portrait.slots.marcas` abrem a lista com "sarda, pinta, cicatriz";
- resultado: **cicatriz em 10 das 19 fichas com marcas** (5 delas "fina e branca"), **sarda em 6**, e 26 das 57 marcas
  na mão ou no braço.

Por isso este recado não põe exemplo literal no que o Mestre lê. Põe a família (a categoria), a pergunta, e deixa o
engine sugerir o que a mesa ainda não usou.

---

### Parte A — a palavra do gosto volta; o que se pega é a repetição

**Por quê.** O nº 37 D leu "é proibido **só** falar 'seios extremamente grandes'" como "é proibido falar". O erro foi
do Designer. Na mesa, o autor disse: "pode usar, só não toda hora, toda vez". Medido antes do OOC do T000240:
- **Prosa:** 13 vezes em 11 de 240 turnos, quase tudo em dois trechos: a Tália (T140, T141, T143 e T144, a mesma noite)
  e a Frida (T217 a T219, seguidos). Em todos, a prosa **cola a frase da ficha**: "seios extremamente grandes, pesados e
  altos" são 6 palavras do build da Frida.
- **Ficha:** as 5 do gosto (Frida, Irma, Tália, Liesel e Elin) saíram de um molde só: "extremamente grandes, pesados e
  altos" em todas, "corpete que mal segura" em 3, "aréolas largas e redondas" em 4. **Todas tinham forma**, e por isso
  uma régua de "pelo menos uma forma" não pegaria nenhuma.

**O que muda.**
1. **A palavra volta a ser permitida** na ficha, ao lado da forma (é o fato do tamanho), e na prosa. Sai a recusa de
   hoje do `check_taste_word`.
2. **Prosa:** o rótulo sai no máximo **uma vez por pessoa no mesmo trecho** (a cena, ou os últimos N turnos em que ela
   aparece). Na dante, isso deixaria o T140 e o T217 e pegaria o T141, T143, T144, T218 e T219. Nome, grau e janela:
   decisão do Dev, medidos na dante.
3. **Ficha:** o rótulo sozinho, sem forma, é recusado na ficha nova ou tocada (a régua do nº 37 que fica).

**Texto pronto** (`rules/narration.json#portrait.grade_to_form`, +1 byte). Atual:
```
todo grau (grande, enorme, extremamente) e o gosto do PC (profile.desire.taste) se escrevem em forma: o peso, o volume contra a mão, o tecido ou o cinto, a roupa que cede ou repuxa por causa dele, como se move com o passo e a respiração; o rótulo do gosto nunca entra na ficha nem na prosa
```
novo (sai "a roupa que cede ou repuxa", que é o caminho do "corpete que mal segura"):
```
todo grau (grande, enorme, extremamente) e o gosto do PC (profile.desire.taste) vêm com forma: o peso, o volume contra a mão, como se move com o passo e a respiração, o que se vê dele; o rótulo do gosto pode estar na ficha ao lado da forma e na prosa de vez em quando, nunca no lugar dela
```

**Texto pronto** (`rules/social.json#pc_desire.line`, −6). Atual:
```
o build tem o gosto (profile.desire.taste) no grau da faixa, em forma (peso, movimento, roupa que cede), sem a palavra dele; gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
```
novo:
```
o build tem o gosto (profile.desire.taste) no grau da faixa, com forma e um traço só dela (portrait.trait_families); gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
```

**Texto pronto** (`rules/social.json#pc_desire.taste_words`, −85). Atual: o texto inteiro do campo (de "profile.desire.taste_words:
as palavras do gosto" até "usavam a palavra do gosto"). Novo:
```
profile.desire.taste_words: as palavras do gosto (dante: ["extremamente grande"]); na ficha de outro, só ao lado da forma; na prosa, uma vez por pessoa no mesmo trecho; o validate as pede quando há taste (TASTE_WORDS_MISSING). Recado nº 38: o nº 37 D as proibia, e o autor queria variedade, não proibição
```
O código que o Dev der à repetição entra no lugar do "uma vez por pessoa no mesmo trecho", se couber no saldo.

---

### Parte B — descrição concreta, não evitativa

**Por quê.** O autor: "Aréola é como? É de que cor?"; "'corpete que mal segura' são descrições abertas, evitativas".
"Larga e redonda" ninguém consegue desenhar. "Mal segura" diz o que o pano não faz, não o que o corpo é. A ficha já
pede "tom, largura, forma", e o Mestre responde com uma palavra para cada item.

**A regra: as quatro perguntas.** Toda descrição do corpo responde a:
1. **tamanho com comparação** (do tamanho de quê);
2. **cor com referência** (a cor de quê);
3. **forma, relevo e textura;**
4. **o que ele faz** (como reage, como se move).

**O que muda.**
1. **Campos próprios para o peito** no `profile.body` da NPC adulta de um sexo do `attracted_to` do PC (o filtro do
   `BODY_MISSING`): forma, tamanho, aréolas, mamilos. O engine recusa o campo vazio e o tamanho **sem comparação**
   ("da largura de", "do tamanho de", ou medida). O formato (objeto ou subcampos) é do Dev. Prosa livre continua ao
   lado.
2. **Nada de lista de palavras proibidas** ("mal segura", "não consegue esconder"): seria o TASTE_WORD de novo, e o
   Mestre só trocaria a palavra.

**Texto pronto** (`rules/narration.json#portrait.slots.sob_a_roupa`, +65). Atual:
```
profile.body: pele, peito (seios ou peitoral; aréolas: tom, largura, forma; mamilos: tom, tamanho), ventre, pelos e as marcas que a roupa esconde; o grau em forma
```
novo (sai "as marcas que a roupa esconde", que empurra o Mestre a inventar marca sob a roupa; entra que pele sem marca
também é resposta):
```
profile.body: pele, peito (seios ou peitoral; aréolas e mamilos: tamanho com comparação, cor com referência, forma e relevo, o que fazem), ventre e pelos; pele sem marca também é resposta; nada que caiba em qualquer pessoa
```
O único vem da própria descrição (cada corpo tem forma, aréola e pele próprias), não de marca acrescentada.

**Texto pronto** (`rules/narration.json#portrait.prose`, −30). Sai o trecho entre parênteses, que tem dois exemplos que
o Mestre copia (a roupa que não fecha e a sarda). Atual:
```
presos ao gesto ou ao que a pessoa faz (o casaco que não fecha porque ela respira, a sarda que ela coça);
```
novo:
```
presos ao gesto ou ao que a pessoa faz (o traço preso ao que ela faz agora);
```

---

### Parte C — o traço único, sem virar a nova sarda

**Por quê.** O autor: a ficha do gosto precisa de "algo único daquela pessoa", **e** "nem toda NPC tem um sinal ou pinta
nos peitos [...] com isso o Mestre poderia ser obrigado a colocar pintas, sinais, obrigatoriamente. Como acontece com as
sardas". A medida da lição do topo confirma o segundo ponto: a marca obrigatória já virou cicatriz e sarda.

**O que muda.**
1. **`rules/narration.json#portrait.trait_families`** (entrada nova, lida pelo engine): as famílias de onde sai um traço
   único, cada uma com a pergunta e os padrões para o engine contar. Sem exemplo literal.

   | Família | A pergunta |
   |---|---|
   | forma | o desenho do corpo, que só ela tem |
   | aréola e mamilo | as quatro perguntas da Parte B |
   | pele | cor, textura, o que o sol ou a vida deixaram |
   | marca da vida | o que um acidente, um ofício ou uma história deixou no corpo |
   | adorno | o que ela põe no corpo e por quê |
   | cabelo e rosto | o que só o rosto e o cabelo dela têm |
   | raça | o que a raça dela dá ao corpo |
   | voz e cheiro | como ela soa, ri, fala; o que se sente perto dela |
   | gesto e postura | o que o corpo dela faz sem ela perceber |
   | roupa | como ela resolve o corpo na roupa |
   | atitude | o que ela sente pelo próprio corpo e como mostra |
   | intimidade | o que só se vê na cena íntima (não vai para a ficha antes da cena) |

2. **A ficha do gosto** (a NPC com `desire_match` SIM ou SIM excepcional): as quatro perguntas da Parte B, mais **um**
   traço de qualquer família. Muitas vezes o traço vem do temperamento (Parte D).
3. **`profile.marks`** segue com 2 ou mais, **de famílias diferentes e nenhuma obrigatória.**
4. **Nenhuma marca na pele é obrigatória, no corpo nem no peito** (autor: "também é normal uma NPC não ter nenhum sinal,
   pinta, cicatriz ou sarda"). As duas marcas podem sair da voz, do cheiro, do gesto, do adorno, do cabelo, da roupa. Na
   NPC sem marca na pele, a ficha diz a pele lisa, e isso já é descrição. Nem toda NPC tem sinal no peito: o traço do
   peito pode ser a forma, a aréola, a roupa, o gesto ou a atitude.
5. **A sugestão sai do engine, não do texto:** a recusa do `PORTRAIT_MARKS` e o aviso do `validate` param de dar
   exemplo fixo e mostram as **duas famílias menos usadas na mesa** (o engine conta nas fichas). Sai também o exemplo
   literal do `turn add`.
6. **Variar, não proibir:** aviso (não recusa) quando uma família ou imagem já está em **mais de um quarto** das fichas
   da mesa. Na dante, hoje: cicatriz (53%) e sarda (32%). É esse aviso que mantém a pinta e o sinal raros: quando eles
   começam a aparecer em muitas, o engine avisa. O padrão de família é do Dev, medido na dante.

**Texto pronto** (`rules/narration.json#portrait.slots.marcas`, +36). Atual:
```
profile.marks: 2 ou mais detalhes que só essa pessoa tem (sarda, pinta, cicatriz, dente, tatuagem, jeito de prender o cabelo, cor rara)
```
novo:
```
profile.marks: 2 ou mais detalhes que só essa pessoa tem, de famílias diferentes, nenhuma obrigatória (portrait.trait_families); a família que domina a mesa ganha aviso
```

**Saldo das seis trocas (Partes A a C): −19 bytes.** As entradas novas (`trait_families` e a Parte D) são JSON que o
Mestre recebe pela saída do engine (o 🫂, a recusa), não pela leitura do turno.

---

### Parte D — o desejo de cada NPC: temperamento e guarda

**Por quê.** O autor: "deveria existir pessoas carinhosas, pessoas com fetiche, pessoas com desejos, pessoas com vontade
alta de sexo (inclusive é cânone de Mushoku Tensei), e pessoas que sejam exibicionistas". Hoje há dois dados: o
`desire_match` (o corpo) e o `pc_interest` (o que ela sente pelo PC). Nenhum diz como ela é com o desejo dela. Isso
fica com a personalidade, que o Mestre escolhe, e ele puxa para "carinhosa" ou "tímida".
**Cânone (obra):** a maldição da Elinalise exige relações frequentes; a raça bestial tem estação de acasalamento.
**Régua de outro RPG:** o Monsterhearts dá a cada tipo de personagem o próprio movimento de sexo.

**O que muda.**
1. **Quem rola:** toda NPC adulta e `romance_eligible`, de qualquer sexo, com ou sem o gosto do PC. A nova, no
   `turn add` que a cria, pelo dado do engine e sem o Mestre chamar, como o `desire_match`. Gravado no `dice/log` e na
   ficha; valor do Mestre diferente do dado é recusado.
2. **Dois dados:**
   - **Temperamento** (fixo, nunca muda; um por NPC, chances iguais, ~14% cada): carinhosa, libido alta, com fetiche
     (qual, a ficha diz), exibicionista, quem conduz, quem se entrega, curiosa.
   - **Guarda** (uma ou nenhuma): nenhuma 64%; tímida 12%; reservada 12%; pouco interesse 12%.
3. **Pares proibidos:** a guarda que não combina sai da tabela daquela NPC, e as outras chances se redistribuem:
   - pouco interesse com libido alta;
   - pouco interesse com exibicionista;
   - pouco interesse na raça bestial (o desejo é normal para eles).
4. **A linha "como os dois convivem":** quando há guarda, a ficha ganha uma linha que diz como o temperamento aparece
   com a guarda (a tímida exibicionista, a tímida que conduz). O engine recusa a ficha com guarda e sem a linha. Essa
   linha costuma ser o traço único da Parte C.
5. **A guarda abre com o vínculo** (com quem ela tem o vínculo; o engine mostra o vínculo com o PC):

   | Vínculo | A guarda |
   |---|---|
   | 0–2 | inteira: o temperamento aparece só em sinais, nunca em ato |
   | 3 (íntimo) | abrindo: com ele, a sós, ela mostra; ainda não toma a iniciativa |
   | 4 (declarado) | à vontade: às vezes toma a iniciativa |
   | 5 (casa) | com ele, o temperamento aparece inteiro; a guarda fica só com os outros |

   O vínculo caiu, a guarda fecha de novo. "Pouco interesse" é desejo **responsivo** (Basson; Nagoski, *Come As You
   Are*): ela não começa, mas responde quando o vínculo é alto. O autor: "se eu casar com uma pessoa com pouco interesse
   e tímida nunca vou tocar na mulher". Com a escada, toca.
6. **No ponto de uso:** o 🫂 mostra o temperamento e a guarda **no estado de agora** ("guarda: tímida; aberta com ele,
   vínculo 5"). Hoje o engine só exige que exista um vínculo para a cena íntima, e nada lê o nível para mudar o desejo
   dela; a escada de vínculo funciona (medido na dante: NPCs em 5, uma em 4, várias em 2, revisão a cada 4 cenas).
7. **O que não muda:** o consentimento é a decisão dela em cada cena (`consent`); a guarda aberta muda **como** ela
   decide, não o resultado. "Não" é "não"; desejo nunca é preço nem castigo; só adultos.
8. **Inexperiência** não é temperamento: é fato da ficha e acaba com as primeiras experiências. Não entra no dado.
9. **Ficha antiga:** rola uma vez, na primeira cena dela depois da leva, e se revela daqui em diante, sem retcon (como
   o `pc_interest`). Se ela já teve cena íntima gravada, o temperamento e a guarda vêm do que a mesa já mostrou, sem
   dado, para não contradizer o passado.

---

### OOC da dante (pelo fluxo do Dev)

- As 5 fichas do gosto (Frida, Irma, Tália, Liesel e Elin) ganham as quatro perguntas no peito e o traço único quando
  cada uma reaparecer; o rótulo pode voltar ao lado da forma.
- Nenhuma ficha é reescrita só pelas marcas: o aviso de família comum vale para as marcas novas e para quem aparece.
- A klein: nenhuma ficha tem marcas nem `profile.desire`; só as Partes B, C e D valem lá, quando ela voltar.

### Como o Designer confere

- Testes que reprovam antes e passam depois: a prosa com o rótulo duas vezes para a mesma pessoa no trecho; a ficha com o
  rótulo sem forma; o peito sem comparação no tamanho; a recusa do `PORTRAIT_MARKS` sem exemplo fixo; o par proibido nunca
  sai do dado; a guarda abre no 🫂 com o vínculo.
- Na dante, depois do OOC e de uma sessão: o rótulo no máximo uma vez por pessoa por trecho; nenhuma família em mais de
  um quarto das fichas novas; as NPCs novas com temperamento e guarda na proporção do dado.
