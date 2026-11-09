# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). O texto de cada recado aplicado e conferido sai daqui e fica no git
> (`git log -- design/recado-dev.md`; o resumo do nº 38 está em `f6c9d797:design/recado-dev.md`, o texto inteiro em
> `e2628cae:design/recado-dev.md`) e no `dev/achados_feitos.md`.

## Nº 39 — liberado pelo autor (2026-11-09)

Os sete [Design] abertos do `dev/achados.md`, o [DEV] do corpo contra o 💗 (o DEV o passou ao Designer), duas anotações do autor (idade e altura; a nova Magda) e o pedido do
autor de reescrever o peito das 8 fichas da dante.

**Autorização única do autor (2026-11-09):** neste recado, e só nele, o DEV escreve no estado da `dante_silbern`
(Parte G). O autor não está jogando a mesa, então ninguém escreve ao mesmo tempo. A escrita é pelo engine, num turno
`meta.retcon` aprovado pelo autor, nunca em JSON editado à mão. O ledger fica como está, e a leva fecha com o OOC à
mesa (G6). O próximo recado volta à regra de sempre: campanha só pelo GM da mesa.

**Ordem:** H → A–F e I → G. A Parte G troca valores que vieram do dado e depende da H.

---

### Parte A — Idade e altura no retrato (anotação do autor)

O autor: falta muitas vezes a altura e, principalmente, a idade: a idade na humana; a idade e a aparente em quem não é
humano.

**Medido na dante:**
- Na primeira aparição das 30 adultas e adultos com nome na prosa, a idade sai em 9 e a altura em 8 (heurística: "anos"
  ou "aparenta" e metro, palmo ou "mais alto/baixo", até 900 caracteres depois do nome). As que saem estão quase todas
  no T000249.
- 16 de 43 fichas adultas não têm altura no `build`: Albrecht, Walter, Celine, Elsa, Helga, Ilse, Irma, Lina, Mara,
  Mira, Nina, Rolf, Sena, Silas, Tália e Vera.
- 3 das raças que vivem mais não têm `apparent_age`: Ilse (elfa, 59 anos), Sena (elfa, 120) e Tália (superd, 140). A
  regra já pede o campo (`portrait.slots.idade`), mas nada o cobra.

**Esperado:**
1. **Ficha:** o `build` abre com a altura em metro. A ficha nova ou tocada sem ela é recusada (`PORTRAIT_HEIGHT`, nome a
   critério do DEV). A raça de `lifespan_years` acima do humano, sem `apparent_age`, também é recusada.
2. **Linha do NPC** no `turn new` e no `turn add`: na humana, "28 anos · 1,68 m"; na raça que vive mais,
   "120 anos · aparenta ~27 · 1,75 m".
3. **Prosa:** no turno em que a pessoa adulta aparece pela primeira vez com o PC (homem também), a narração traz a idade
   (número ou faixa; na raça que vive mais, a real e a aparente) e a altura (metro, ou comparação com o PC). Na adulta
   do gosto (`desire_match` SIM em qualquer grau), traz também o tamanho com comparação e a forma, tirados do
   `profile.chest`: é a parte "peito evasivo na primeira aparição" do achado de 2026-11-09 (T000246). Sem isso, o apply
   recusa (`PORTRAIT_FIRST_LOOK`).

**Troca A** (`rules/narration.json#portrait.slots`, saldo −7 bytes):
- `idade` atual: `a aparente, em número ou faixa ('uns 26', 'beirando os 40'): a da linha do NPC no turn new e no turn add (a idade pelo birth; a raça que vive mais que o humano tem profile.apparent_age, 'aparenta ~25', porque nenhuma conta a tira do lifespan_years)`
- `idade` novo: `humana: a idade, em número ou faixa ('uns 26', 'beirando os 40'); raça que vive mais: a idade e a aparente ('120 anos, aparenta uns 27'; profile.apparent_age, que conta nenhuma tira do lifespan_years); as duas da linha do NPC no turn new`
- `corpo` atual: `profile.build: a silhueta (músculo e gordura; a cintura contra os ombros e os quadris; 'forte de trabalho' não é 'de academia') e o grau escrito em forma; metáfora só ao lado da forma, nunca no lugar dela`
- `corpo` novo: `profile.build: a altura em metro e a silhueta (músculo e gordura; cintura contra ombros e quadris; 'forte de trabalho' não é 'de academia'), sem deformar por ofício; o grau em forma, metáfora só ao lado dela`

O "sem deformar por ofício" responde ao achado da Elin ("braço esquerdo e ombro direito mais grossos").

---

### Parte B — Retrato sem padrão: marcas, ofício e a mão de um homem (achados de 2026-11-09: T000246, T000257, T000259)

**Medido na dante:**
- Cicatriz em 10 de 19 fichas com marcas, e sarda em 6 (dado do achado).
- A mão de um homem aparece em 7 das 8 fichas com `profile.chest` (no `size` ou no `build`). A única que escapa é a
  Gunda, e mesmo ela tem "mais que a mão aberta de um homem" no `size`.
- **A comparação pelo ofício vai além dos 2 casos do achado.** Achei mais 2: a aréola da Anke, curtidora, é "como casca
  de carvalho molhada", e a da Lotte, que vende cebola, é "como casca de cebola roxa". Com a Greta (pão), são 3 de 8
  peitos. Nos três, a palavra da comparação também está nas `marks` dela ("casca de carvalho", "cebola", "pão quente").
  Esse cruzamento é o aviso barato.
- **Causa na própria regra:** o `portrait.grade_to_form` pede "o volume contra a mão", e o `comparison_note` sugere "a
  mão que enche". O recado nº 38 já previa: "se a comparação virar molde, ela entra nas `images`". Ela virou.

**Esperado (engine):**
1. O `PORTRAIT_COMMON` passa de aviso a recusa na ficha nova, quando a família passa de 1/4 da mesa (pela regra do nº 38,
   a partir de 8 fichas).
2. O objeto da comparação do `chest.size` e do `chest.areolae` (mão, copo, caneca, moeda, palmo…) entra no contador da
   mesa. Quando passa de 1/4 das fichas com `chest`, o `turn add` avisa, sem proibir a palavra (o autor: "pode usar
   isso, mas tá começando a usar em todas"). A sugestão do `BODY_MISSING` deixa de dar «do tamanho de» fixo e passa a
   dar os 2 objetos menos usados na mesa, como faz com as famílias de traço.
3. Aviso de comparação pelo ofício: um substantivo da comparação do `chest` ou do `body` que também está nas `marks`, no
   `outfit` ou no `background` da mesma ficha. Na dante, pegaria os 3 casos e nenhum outro.

**Troca B** (`rules/narration.json#portrait`, saldo −150 bytes):
- `slots.marcas` atual: `profile.marks: 2 ou mais detalhes que só essa pessoa tem, de famílias diferentes, nenhuma obrigatória (portrait.trait_families); a família que domina a mesa ganha aviso`
- `slots.marcas` novo: `profile.marks: 2+ detalhes só dela, de famílias diferentes (trait_families), nenhum obrigatório; cicatriz e sarda com motivo, adorno pela cultura; família acima de 1/4 da mesa: recusa`
- `grade_to_form`, trecho atual: `o peso, o volume contra a mão, como se move` → novo: `o peso, o volume, como se move`
- `chest.fields.size` atual: `tamanho com comparação (do tamanho de quê)` → novo: `tamanho com comparação variada (palmo, cm, mãos, copo, fruta), nunca pelo ofício`
- `comparison_note` atual: `o tamanho com comparação (recado nº 38 B): 'do tamanho de', 'da largura de', 'maior que', 'como uma', a medida ou a mão que enche; sem acento (o engine dobra o texto). Medido na dante: das 8 frases do rótulo nas 5 fichas do gosto antes do T000240, 0 com comparação; das 8 do peito nas fichas de hoje, 1 ('transbordam da mão aberta')`
- `comparison_note` novo: `o tamanho com comparação (recado nº 38 B): 'do tamanho de', 'da largura de', 'maior que', 'como uma', a medida; sem acento (o engine dobra o texto)`

A medida de 08/11 sai do `comparison_note` porque já está no git e no `source`, e era ela que ensinava a mão.

**Troca B2** (`rules/social.json#npc_temperament`, saldo −85 bytes). Responde ao "fetiche em pontaria":
- `temperaments.fetiche` atual: `tem um fetiche, que profile.fetish diz` → novo: `tem um fetiche (profile.fetish)`
- `rule`, trecho atual: `com fetiche, profile.fetish diz qual` → novo: `com fetiche, profile.fetish diz o desejo, nunca o ofício`
- `rule`, trecho atual: `(decisão do autor, 2026-11-09: quem não pode ter romance com o PC não rola; sem profile.desire, ninguém rola, como o npc_interest)` → novo: `(sem profile.desire, ninguém rola)`. O filtro já está na frase anterior ("romance_eligible de um sexo do attracted_to").

**Medir antes de propor:** o "juiz de fora" sem explicação (achado do menu) é 1 caso; não vira regra.

---

### Parte C — Menu em que o jogador escreve tudo (achado de 2026-11-09, T000259)

**Medido:** nos últimos 80 turnos da dante, 6 de 47 menus têm 2 ou mais opções que terminam em "(escreva/diga/descreva
…)": T000231–T000234, T000253 e T000259. Outros 6 têm uma. A regra já pede a fala escrita (§1), mas nada a cobra.

**Esperado:** o apply recusa (`MENU_WRITE_IN`) o menu com 2 ou mais opções que pedem ao jogador que escreva. O texto
pede também que a opção diga o quê e a quem: "oferecer a ela a casa do Silbern" não dizia o quê.

**Troca C** (`policies/narration.md`, saldo −6 bytes):
- §1, atual: `Opção de fala no menu traz a fala` / `escrita e, escolhida, vai ao pé da letra.`
- §1, novo: `Opção de fala traz a fala e` / `vai ao pé da letra.`
- §6.4, atual: `**Opção é decisão sobre o que já está gravado, nunca resultado nem` / `pedaço.**`
- §6.4, novo: `**Opção é decisão (o quê, a quem) sobre o que já está gravado, nunca` / `resultado nem pedaço;** só uma pede que o jogador escreva` / `` (`MENU_WRITE_IN`).``
- §7, atual: `que é do jogador (resumo como "você lança o feitiço e o inimigo morre", não).`
- §7, novo: `que é do jogador, sem resumo.` (o §2 já proíbe resumir).

---

### Parte D — O turno composto para antes da metade que o jogador queria (achado de 2026-11-09, T000259)

**Troca D** (`policies/gm_conduct.md` §7, saldo −24 bytes):
- sai a linha `- Viagem e espera: montagem com 2–4 eventos que mudam algo, sem linguiça.`, que repete o `narration.md`
  §1-A ("montagem (dias, 2–4 eventos que mudam algo)");
- atual: `- **Turno composto** (SM §34) só a pedido do jogador (ou opção do menu),` / `parando em decisão real, revelação ou cena de vínculo; pulo: `SKIP_SHORT`.`
- novo: `- **Turno composto** (SM §34) só a pedido do jogador (ou opção do menu):` / `primeiro o que não depende de quem pode interromper; para em decisão` / `real, revelação ou cena de vínculo; pulo: `SKIP_SHORT`.`

Sem engine: ordem de partes não se mede por regex.

---

### Parte E — A recompensa no turno do feito (achado de 2026-11-08, T000231–T000234)

A leva 118 cobra no fim da sessão e no prazo de 10 turnos. Falta a cobrança no ponto de uso.

**Esperado:** o apply do turno com evento `feat: true` recusa (`FEAT_REWARD_MISSING`) se o turno não tem `reward_of` +
`reward` nem uma entrega agendada (`schedule … --agenda` que aponta o feito). Recompensa com data marcada passa.

**Troca E** (`policies/gm_conduct.md` §9, saldo −2 bytes):
- atual: `A entrega pode` / `esperar a hora certa da história, marcada numa data; entrega garantida` / `vale mais que entrega elegante, e nunca vem com gancho.`
- novo: `No turno do feito,` / `a recompensa vem ou ganha data (`FEAT_REWARD_MISSING`); entrega` / `garantida vale mais que elegante, e nunca vem com gancho.`

---

### Parte F — O tesouro do domínio na mesa (achado de 2026-11-09, T000178–T000254)

O Vale (`dom_vale_freixo`) nasceu com renda de 506.250 por estação, despesa de 350.000 e tesouro 0, e a mesa nunca
mostrou a conta.

**Esperado:** uma linha de consequência 🏛️, como a 💧 e a 🤝 (`🏛️ Vale de Freixo: tesouro 0 · renda 506.250 · despesa
350.000 · saldo +156.250/estação`). O `turn add` a imprime no turno que cria o domínio e no `domain --season`, e o
apply a cobra na narração, como as outras linhas de consequência.

**Troca F** (`.agents/skills/rpg-domain/SKILL.md`, passo 3, saldo −2 bytes):
- atual: `` `python3 -m engine domain <c> <id>` mostra PIB e`` / `alertas. A cada estação, um turno `world.domain`:` / `` `domain <c> <id> --season --turn T…` (conta e operações),``
- novo: `` `domain <c> <id>` mostra PIB e alertas; a 🏛️ vai à prosa ao nascer`` / `e a cada estação, com o turno `world.domain`:` / `` `domain <c> <id> --season --turn T…`,``

---

### Parte I — O corpo contra o 💗, e a linha do dado que não chega ao jogador (achado [DEV] de 2026-11-09, T000249 e T000252; o DEV passou ao Designer)

**Medido na dante (23 fichas com `desire_match`):**
- Pela palavra do gosto (`taste_words`: "extremamente grande") no `build` ou no `chest`, 6 fichas destoam da faixa. A
  Greta tem NÃO (excepcional) e a palavra; o corpo dela fica, por decisão do autor, e a Parte G2 troca só o campo. Frida, Irma, Tália e Vera têm SIM e Wanda tem SIM
  (excepcional), todas sem a palavra. Vera ("muito grandes") e Wanda ("enorme") estão no grau, só com outra palavra;
  Irma, Tália e Frida ficam no meio. Os dois casos do achado (Anke "pequenos", Liesel "médios") já foram corrigidos no
  T000255.
- **A linha 💗 na prosa do turno em que a NPC rolou: 4 de 23** (Vera, Lene, Wanda e Magda). Desde a regra de mesa do
  T000255 no DNA da dante, 1 de 1 (a Magda). A regra funciona onde existe, mas só a dante a tem.

**Causa:** o `pc_desire.rule` diz "o engine não lê o build". O dado fixa o fato, e nada confere a prosa da ficha com o
dado. A linha 💗 é dado, e o AGENTS.md §8 já manda mostrar ao jogador toda linha 🎲; ela só não está na lista que o
apply cobra.

**Esperado:**
1. **O apply confere a faixa** (`DESIRE_BODY_MISMATCH`): nas três faixas SIM, a palavra do gosto está no `build` ou no
   `chest`, ao lado da forma (o `TASTE_WORD_BARE` já cobra a comparação); nas três faixas NÃO, nenhuma palavra do gosto.
   É recusa na ficha nova ou tocada e aviso na que aparece, como o `chest`. Na dante de hoje, pegaria a Greta (G2) e as
   5 SIM sem a palavra: a Frida entra na G3, e Irma, Tália, Vera e Wanda ganham o `chest` com a palavra quando
   aparecerem (o `BODY_MISSING` já as cobra). A régua é a palavra, não um léxico de graus: "enorme" e "muito grandes"
   não passam, porque o rótulo do gosto voltou à ficha no nº 38 A. A distância entre SIM e SIM (excepcional) não se
   mede por palavra e fica com a prosa.
2. **A linha do dado chega ao jogador** (`DESIRE_LINE_UNSHOWN`, nome a critério do DEV): no turno em que a NPC aparece
   pela primeira vez com o PC, as linhas 💗, 💞 e 🌹 que o `turn add` imprimiu para ela estão na narração, uma por
   linha, como as 🎲. Sem elas, o apply recusa. Vale para toda mesa, e a regra de mesa da dante (DNA, T000255–T000258)
   passa a ser do engine. A ficha antiga que rola agora entra no mesmo turno em que rola.

**Troca I** (`rules/social.json#pc_desire`, saldo −37 bytes):
- `rule`, trecho atual: `O engine não lê o build: o dado fixa o fato, a prosa é do Mestre`
- `rule`, trecho novo: `O apply confere a faixa no build e no chest (DESIRE_BODY_MISMATCH): palavra do gosto em todo SIM, nenhuma no NÃO`
- `taste_words`, sai o fim: ` Recado nº 38: o nº 37 D as proibia, e o autor queria variedade, não proibição` (o porquê já está no git e no
  `source`).

A linha 💗 não ganha texto: quem ensina é a recusa no ponto de uso.

---

### Parte G — A campanha `dante_silbern` (autorização única)

Tudo num turno `meta.retcon` com reason `retcon:autor:<motivo>` (Parte H). O dice/log guarda o dado e a troca. O ledger
não se edita. Conhecimento e memória que repetem o fato velho entram no mesmo retcon.

**G1. A nova Magda (`npc_magda`).** O autor quer uma governanta obcecada pelo Rei, no molde da Albedo de *Overlord*:
louca por ele, sedutora, faz tudo para ficar perto, fica triste quando não fica, tem fetiche por ele e é exibicionista
só para ele. **Sem ciúme** (autor, 2026-11-09): a casa do Rei é poligâmica, e ela quer estar perto dele, não que as
outras saiam. O resto "fica na história".

| Campo | Novo |
|---|---|
| `birth` | ano 421, outono, dia 11 (28 anos no dia 24 da primavera de 450). O dado de idade do T000259 (1d20+24 = 40) fica no log, com a troca |
| `apparent_age` | 28 |
| `appearance` | `Humana de vinte e oito anos, de cabelo castanho-escuro, liso e grosso, preso num coque baixo e apertado na nuca, sem um fio fora; pele morena-clara, de quem passou anos dentro de casa; rosto oval de maçãs altas e queixo fino; sobrancelhas escuras e retas; olhos cinzentos, claros, que medem a sala inteira e, quando o Rei está nela, não saem dele; boca cheia, que ela aperta para parecer séria` |
| `build` | `1,68 m, de costas retas como cabo de vassoura e ombros estreitos; seios extremamente grandes, altos e pesados, que o vestido de lã abotoado até o pescoço não consegue tornar modestos: os botões do peito repuxam, e a praça inteira nota; cintura fina; quadris largos sob o avental; mãos compridas e limpas, de unhas aparadas rente` |
| `body` | `Pele morena-clara, mais clara onde o vestido cobre; ventre liso e firme; costas retas; quadris largos e coxas cheias sob a saia comprida; pelos castanho-escuros, aparados curtos entre as pernas, como manda a casa grande` |
| `chest.shape` | `altos, cheios e pesados, de base larga, juntos e erguidos pelo corpete sob o vestido; soltos, descem pesados, se abrem para os lados e balançam ainda um instante depois que ela para` |
| `chest.size` | `cada um com uns 25 cm de lado a lado e pesado como um odre de vinho cheio; os botões do peito do vestido repuxam, e ela já alargou a costura duas vezes` |
| `chest.areolae` | `largas, uns 8 cm, cor de canela, lisas e de borda nítida` |
| `chest.nipples` | `grossos e escuros, cor de canela torrada; endurecem quando o Rei olha, e o vestido abotoado não esconde` |
| `personality` | `Exata, orgulhosa do serviço e seca de elogio com todos, menos com o Rei; manda baixo e é obedecida. Com Dante, a secura vira devoção que ela mal segura: fica perto, adivinha o que ele quer antes do pedido, e murcha quando ele não a chama. Sem ciúme das outras mulheres dele: a casa do Rei é grande, e o que ela quer é estar nela, perto dele` |
| `voice` | `Baixa e clara, de quem fala de dentro de um corredor comprido; nunca repete uma ordem; com o Rei, desce meio tom e se demora nas palavras` |
| `background` | `Nasceu em Freixo; aos quatorze foi servir em Ars, numa casa de conde da rua alta, e aos vinte subiu de copeira a governanta, a mais nova que a casa teve: por seis anos teve as chaves da casa inteira, trinta criados, a adega, a rouparia e as contas da cozinha. Quando a velha condessa morreu, o herdeiro trouxe governanta própria e a mandou embora com um mês de salário e as chaves velhas da ala que ele derrubou; voltou há dois invernos à casa do irmão, em Freixo, e costura para fora` |
| `wants` | `As chaves da casa do Rei e ficar perto dele, sempre; e que desta vez a casa não a mande embora` |
| `wound` | `Doze anos de serviço acabaram num mês de salário e num molho de chaves que não abre nada` |
| `desire_match` | `SIM (excepcional)` (autor; o dado D da ficha fica no log) |
| `temperament` | `fetiche` (é o que o dado deu; fica) |
| `guard` | `nenhuma` (autor; o dado deu `pouco_interesse`, que contradiz a obsessão). O `guard_line` sai |
| `fetish` | `o Rei Dante: o cheiro dele nas roupas que ela recolhe, a cama que ela arruma, a voz dele dando ordem; e ser vista por ele: um botão do vestido que fica aberto, o corpo que se curva devagar quando ele olha, a porta mal fechada quando ela troca de roupa; só para ele, nunca para outro` |
| `pc_interest` | `quer` (fica) |
| `marks`, `outfit`, `stance`, `stats`, `loyalty` | ficam |

O exibicionismo entra no `fetish`, e não como segundo temperamento, porque o `temperament` tem um valor só. Abrir a
lista para uma NPC seria regra moldada nela. O que o autor quer ("exibicionista só para o Ainz") é um fetiche pelo
olhar dele, e o campo já diz isso.

`agent_state/npc_magda.json`:
- `goals.G1`: `Ter as chaves da casa do Rei e ficar perto dele, sempre` (prioridade 5);
- `trajectory.procura`: `o Rei, sempre: ficar perto dele a qualquer pretexto (entra no quarto para trocar a roupa de cama já trocada, levar água que ninguém pediu, conferir a lareira acesa), servir antes do pedido e se mostrar só para ele; quer a noite com ele e já não esconde isso dele`;
- `trajectory.evita`: `que outro homem a veja como ela se mostra ao Rei, e servir de novo uma casa que a mande embora`;
- `mood`: `acesa quando o Rei está perto, murcha quando ele não a chama`.

**Conhecimento:** o "humana de quarenta anos, quatorze anos governanta" está nos K de Aden, Anke, Frida, Gerard, Greta,
Gunda, Kurt e da própria Magda (T000259). Vira "vinte e oito anos, seis anos governanta" no mesmo retcon. A prosa do
T000259 ganha errata pelo caminho de sempre.

**G2. Greta (`npc_greta`):** `desire_match` → `SIM` (autor, TR0008, T000255). **O corpo dela não muda.** O dado deu
NÃO (excepcional) e o Mestre a narrou com o gosto no T000249. Foi erro do Mestre, mas o autor decidiu que fica assim
porque já está na história (autor, 2026-11-09). Só o campo passa a seguir a narração, e a TR0008 fica cumprida. Fica no
log o dado D000304 e a troca.

**G3. O peito das outras 7 fichas** (pedido do autor no achado da mão de um homem). Cada uma tem medida diferente e
descrição além dela. A mão de um homem fica numa só, a Greta. O dado do 💗 de cada uma não muda. Campos que não estão
na tabela ficam como estão.

| Ficha | Campo | Novo |
|---|---|---|
| Anke | `build`, trecho | `cada um maior que a mão aberta de um homem` → `cada um do tamanho de uma tigela funda de sopa emborcada` |
| Anke | `chest.shape` | `altos e pesados, de base larga para o tronco estreito, juntos sob o avental; soltos, descem um pouco, se abrem para os lados e balançam devagar quando ela se curva` |
| Anke | `chest.size` | `cada um do tamanho de uma tigela funda de sopa emborcada; no peito fino dela parecem de outra mulher, e o vestido de lã repuxa nas costuras dos lados quando ela ergue os braços` |
| Anke | `chest.areolae` | `largas como a boca de um copo, marrom-escuras como café forte, franzidas e em relevo` |
| Anke | `chest.nipples` | `escuros, grossos e compridos, sempre um pouco salientes sob o pano do vestido; ela cruza os braços quando percebe que se veem` |
| Elin | `build`, trecho | `cada um maior que a mão aberta de um homem` → `cada um mais largo que um palmo aberto` |
| Elin | `chest.size` | `cada um mais largo que um palmo aberto e pesado como um cântaro cheio; com a faixa, ocupam o gibão inteiro de couro até os cordões; soltos, sobem e descem com a respiração lenta dela` |
| Elin | `chest.areolae` | `uns 7 cm de largura, cor de pêssego maduro do lado que não pega sol, lisas, de borda macia, sem linha marcada` |
| Frida | `build`, trecho | `cada um maior que a mão aberta de um homem` → `extremamente grandes, pesados como uma moringa cheia` (a palavra do gosto, Parte I) |
| Frida | `body`, trecho | `que transbordam da mão aberta, de aréolas largas e redondas, castanho-rosadas, e mamilos grossos e salientes` → `que balançam pesados no passo de corredora` (o peito fica no `chest`) |
| Frida | `chest.size` | `extremamente grandes: cada um com mão e meia de largura e pesado como uma moringa cheia d'água; no casaco cortado largo, enchem o peitilho até os botões repuxarem, e balançam no trote dela` |
| Greta | `chest.shape` | `fartos, baixos e macios, encostando um no outro; descansam sobre o ventre quando ela se curva sobre a masseira, e no passo sobem e descem atrasados, como água num balde` |
| Greta | `chest.size` | `extremamente grandes: cada um mais largo que as duas mãos abertas de um homem juntas, e mais pesado do que parece; o avental os junta, e eles sobram pelos lados do peitilho` |
| Gunda | `chest.shape` | `redondos, firmes e pesados para o corpo baixo, juntos sob o avental; quase não se mexem no passo curto dela, e balançam de uma vez quando ela desce o martelo` |
| Gunda | `chest.size` | `cada um do tamanho de um melão pequeno, grandes para o corpo baixo; o avental de couro os aperta e achata quando ela se debruça` |
| Gunda | `chest.areolae` | `do tamanho de uma moeda grande de prata, castanho-avermelhadas como o cabelo dela, crespas de grãozinhos` |
| Liesel | `chest.size` | `extremamente grandes para o corpo magro de lavradora: redondos e pesados como duas bilhas de água cheias, mais do que o corpete de couro foi feito para segurar` |
| Liesel | `chest.areolae` | `largas como o fundo de uma tigela pequena, rosa-claras como o lado de dentro de uma concha de rio, lisas e redondas` |
| Lotte | `build`, trecho | `cada um do tamanho de encher a mão de um homem` → `cada um do tamanho de uma laranja grande` |
| Lotte | `chest.shape` | `redondos e cheios, de peso macio, juntos e empurrados para cima pelo corpete; soltos, descem um pouco e se abrem para os lados; tremem de leve quando ela ri` |
| Lotte | `chest.size` | `médios para cheios: cada um do tamanho de uma laranja grande, firmes, que o corpete junta e empurra para cima` |
| Lotte | `chest.areolae` | `uns 5 cm, rosa-escuras como framboesa madura, lisas` |

Com a Magda, o tamanho fica medido por: tigela, palmo, moringa, as mãos (Greta), melão, bilhas, laranja e centímetros.
As aréolas: copo, 7 cm, caneca, pires, moeda, tigela pequena, 5 cm e 8 cm. Nenhuma pelo ofício; as de Anke e Lotte
saem do ofício. Todo `size` e `areolae` passa no `portrait.comparison` (conferido pelos padrões; o DEV roda o check).

**G4. Altura e idade aparente (Parte A na mesa):** as 16 fichas sem altura e as 3 longevas sem `apparent_age`. Valor que
a prosa já deu vale. Sem ele, o dado na faixa da raça (`rules/races.json`), gravado no dice/log. O Designer não inventa
número.

**G5.** Depois do retcon, `validate` limpo, e o `turn add` com os avisos novos da Parte B rodado sobre as 8 fichas (o
número vai ao registro da leva).

**G6. OOC à dante:** o que mudou na Magda (idade, corpo, fetiche e devoção pelo Rei, sem guarda, sem ciúme), na Greta e
nos 7 peitos; as regras novas (idade e altura na primeira aparição, menu, turno composto, recompensa no turno do feito,
🏛️). O GM da mesa lê a ficha nova da Magda antes da próxima cena dela.

---

### Parte H — Pré-requisito: o autor troca o dado (achado [DEV] de 2026-11-09, T000255)

É o achado [DEV] aberto: um `meta.retcon` com reason `retcon:autor:<motivo>` grava o valor do autor em `desire_match`,
`pc_interest`, `temperament` e `guard`, e o dice/log guarda o dado e a troca. A Parte G usa isso para a Magda
(`desire_match`, `guard`) e a Greta (`desire_match`).

---

**Saldo do texto que o Mestre lê:** A −7, B −150, B2 −85, C −6, D −24, E −2, F −2, I −37. Total: −313 bytes.

**Fica para medir (de antes, ainda abertos):** a proporção do dado de temperamento e guarda nas NPCs novas; o rótulo do
gosto a cada 3 aparições; as duas miudezas do contador de imagens ("canelas" contando como "anel"; "pele sem sinal"),
que entram nesta leva só se a Parte B tocar o `engine/portrait.py#table_counts`.
