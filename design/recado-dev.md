# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–33) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 34 — o Sankt Bogen do T000189 e o que a Silverhawk deu: o nome na boca, o som que a área ouve, a pesquisa dos clipes na hora do golpe e a roupa dos Quincy pelo cânone (2026-11-07)

> **Decidido pelo autor** (07/11, pop-up):
> - o som: "Poder grande: todos ouvem";
> - os três itens: "Sim, escreva".
>
> - a roupa pelo cânone: "Só com posto" (o manto) e o Dante "Assim, pelo Yhwach"; Gerard e Pernida com o visual do anime.
>
> **Liberado pelo autor** (07/11: "Liberado, envie", depois de conferida a roupa) e enviado ao DEV. Crítica é bem-vinda antes de
> aplicar, como no nº 33.
> Aplique o que está escrito, na ordem. Onde o recado diz "o Dev decide", o como é seu. No resto, não há escolha a fazer.

### Acordo com o DEV (07/11, depois da crítica dele; vence o texto abaixo onde divergir)

1. **O POWER_NAME_UNSAID cobra (i) o canto `nome`** (o `magic.py` já tem o `nome` em `CHANTS`, com ×1,10, e o Mestre ganhava
   o bônus sem dizer o nome) **ou (ii) a `assinatura.gesto` com a palavra "nome".** Saem o (a) e o (b) do Passo 2. O (b)
   lia texto livre e errava para os dois lados.
2. **Medida corrigida:** dos 4 usos de poder herdado com o nome em jogo na dante, faltou o nome em 3 (T000186 e T000191
   no canto `nome`; T000189). O T000134 era disfarce legítimo, e o T000110 era OOC. Klein: 0.
3. O `--power` é obrigatório só na disciplina `heranca`. Na klein, os poderes herdados vivem em disciplinas comuns, e 24
   de 29 casts reprovariam. Os casts antigos não se refazem.
4. A comparação deixa de fora as linhas de menu, além das de procedência, e é sem caixa e sem pontuação.
5. O OOC ganha a troca no `## Trilha` do `memory/narration_dna.md` da dante, que dizia "que só Dante ouve". A área do
   tamanho de uma cidade vira rumor e fama pelas regras de hoje (`social.json#fame.gain`, `HERITAGE_FAME`).
6. Detalhes do OOC conferidos: o "sem arco" vem da pesquisa; o outfit do Gerard fica; o Qual Kreis entra na simulação.

### Por quê (medido)

O autor, sobre o T000189 da dante: "Canto saiu mas o Dante falando o nome da Magia no turno não, o que é um erro." E
também: "Os efeitos fazem parte de magias maiores, Sankt Bogen deveria os outros ouvirem, o mestre aplicou diferente da
Dante Silverhawk." E ainda: a pesquisa em que o Mestre da Silverhawk viu os clipes e descreveu os poderes "deveria ser
obrigatório usar".

**A. O nome sumiu da boca, e a regra existia.**

- O `player_input` do T000189 diz: "PECADORES! Que eu mesmo de minha voz a minha Luz! (Daqui tem Badalada e coral)
  SANKT BOGEN - 10 Flechas…".
- O Mestre passou ao `cast` só o verso (`verso: "Pecadores! Que eu mesmo dê, de minha voz, a minha Luz!"`), sem o nome. A
  prosa tem o verso, mas não o grito. "Sankt Bogen" aparece só na linha `💧 Sankt Bogen (Herança…)`.
- **A regra existe e não pegou:**
  - a `narration.md` §1, "a Voz do Canto": "o narrador escreve o canto e o nome na boca do PC";
  - o `VERSE_NOT_NARRATED` confere o verso literal, mas não o nome;
  - o `cast` não grava qual poder herdado foi usado (sem `--power`, o registro não tem `heritage_power`). Na dante, 8
    casts de herança com verso, 0 com o poder no registro.
- O "nome dito ao pé da letra quando dispara ('SANKT BOGEN!')" estava no DNA da Silverhawk
  (`arquivo/mestre-grokbot:…/memory/narration_dna.md`, "Poder Quincy na cena"). Ele não veio para a regra geral.

**B. O som: o erro é do Designer.**

- O recado nº 28 fez coro e badaladas virarem "trilha privada" do Reencarnado sempre. Isso está no
  `narration.json#soundtrack` ("No Reencarnado, só ele ouve a trilha") e no `origins.json#origins.heritage.sound`
  ("Coro e badaladas são a trilha privada").
- O caso que motivou a regra era a Cura (Kirchenlied: Extra Healing), magia comum. Nela, o autor aprovou o coro só para o
  Dante (`campaigns/dante_silbern/gm/research/kirchenlied_healing.md`).
- O Mestre aplicou a regra ao Sankt Bogen, que é poder grande: "o coro é só dele". Ele fez certo pela regra; a regra estava
  errada.
- A Silverhawk fazia "som que todos na área ouvem… corte mudo e sino só no poder grande". O cânone concorda: no anime, o
  pilar do Vollständig e as colunas do Auswählen soam como sinos de igreja (`…/gm/research/quincy_visual.md`, com os
  episódios).
- A ficha do Dante já põe o sino no efeito: a `assinatura.som` do Sankt Bogen é "zumbido agudo → estrondo, rugido de
  queda → corte mudo, sino". Os do Auswählen e do Sankt Zwinger também terminam em sino.

**C. A pesquisa dos clipes não chega na hora do golpe.**

- `campaigns/dante_silbern/gm/quincy_assinaturas.json` é a pesquisa dos clipes, vista pelo Mestre da Silverhawk e
  idêntica à da tag. Ela tem, por poder, antecipação, impacto, resíduo, som, cor e **gesto**. O do Sankt Bogen é "grita o
  nome; cai calmo ao lado da flecha".
- **Ela não está no `gm/index.json` da mesa:** nenhum 📎 a aponta.
- A ficha a resumiu em `assinatura = {escala, cor, som}` (`origins.json#origins.heritage.signature`, até 60 caracteres por
  campo), e a 🎨 mostra só isso. O gesto, que é justamente o nome gritado, ficou fora do esquema.
- A prosa do T000189 seguiu a 🎨 à risca: o zumbido agudo, o rugido de queda, o corte mudo, o sino. **A ferramenta
  funciona; faltava o campo.**

**D. A roupa dos Quincy: nem a Silbern nem a Silverhawk batem com o anime** (o autor, 07/11: "Faltou a estrela de prata e
tudo mais"; depois: "a maioria não usa a estrela… Frida reprovaria. Apenas colocaram a roupa dela branca… O grokbot descreveu
o Yhwach").

- **Cânone** (Bleach Wiki, lido em 07/11):
  - **Uniforme padrão** (`/wiki/Wandenreich`, "Uniforms"): "a long, white, double-breasted trench coat with shoulder straps
    and a white, button-down bib"; "a black belt… adorned with a decorative buckle"; "white trousers and trench boots";
    muitos usam "white hats with black peaks" com o emblema de cinco pontas na frente. O emblema "is reflected by the
    buttons". **Não há broche nem estrela no peito.**
  - **Sternritter:** por cima, "a distinctive white, ankle-length cloak… the Wandenreich insignia emblazoned on its back
    and often a hood". A capa e o manto marcam o posto.
  - **Yhwach** (`/wiki/Yhwach`): "a white, double-breasted trench coat that has the Wandenreich symbol on the middle, with
    large buttoned cuffs and lapels, white trousers, and trench boots". Por cima, "a tattered, ankle-length, maroon-black
    cloak that has a red ribbon near the neck and is fastened to the left with a single large button".
  - **Haschwalth** (`/wiki/Jugram_Haschwalth`): o manto com capuz dos Sternritter, o casaco até a panturrilha com pele
    verde-escura da gola esquerda à frente, cinto verde de fivela dourada, calça e sapatos brancos.
- **A Silverhawk** descreveu o Dante pelo Yhwach ("casaco branco trespassado…, capa longa preto-bordô com fita vermelha"),
  mas trocou o símbolo do meio do casaco por um "broche de prata de cinco pontas no peito". E deu a mesma estrela aos
  companheiros, o que o cânone não faz. **O autor tem razão:** não há broche.
- **A Silbern:**
  - o `appearance` do Dante ainda diz "filho de taverneiro";
  - o branco é só "casaco branco" na prosa, desde o T000084;
  - o T000065 já dizia "nenhum dos três tem um uniforme Quincy completo registrado";
  - a Frida tem "casaco branco, de botões de osso" (T000172) e "túnica branca" (T000176); a simulação da leva 101 a vestiu
    de túnica até a coxa. É roupa branca, e não o uniforme.
- **Causa:** o mesmo buraco do nº 33. A roupa não tinha campo, e a prosa improvisou. O `profile.outfit` e a linha "veste:"
  da leva 101 já são a garantia no ponto de uso. Falta o dado, que vai pelo OOC (Passo 5, item 6), e falta o uniforme
  estar escrito num lugar que o Mestre lê. Não há engine novo.

### Passo 1 — `assinatura.gesto` (regra, engine e esquema)

**a) `rules/origins.json#origins.heritage.signature`.** O `rule` atual:

```json
"rule": "abilities.heritage[].assinatura = {escala, cor, som}, opcional e preenchido pela mesa: o turn add (narração que cita o nome exato do poder de quem está em scene.present) e o cast do poder conhecido (--power, ou o único da disciplina) mostram uma linha 🎨 <poder>: escala · cor · som",
```

O novo:

```json
"rule": "abilities.heritage[].assinatura = {escala, cor, som, gesto}, opcional e preenchido pela mesa (gesto opcional dentro dela: o que o corpo e a voz fazem ao soltar, 'grita o nome', 'diz só o nome', 'uma mão só'): o turn add (narração que cita o nome exato do poder de quem está em scene.present) e o cast do poder conhecido (--power, ou o único da disciplina) mostram uma linha 🎨 <poder>: escala · cor · som · gesto",
```

E `"optional_fields": ["gesto"]` ao lado do `fields`.

**b) Engine.**

- O `HERITAGE_SCHEMA` (`engine/sm_rules.py:115`) passa a aceitar os `fields` mais os `optional_fields`. A ficha de hoje,
  sem gesto, não pode reprovar.
- A `signature_line` (`engine/magic.py:88`) imprime o gesto quando ele existe.

**c) Teste:**

- uma assinatura com `gesto` passa no esquema, e a 🎨 o mostra;
- uma sem `gesto` continua passando;
- um campo desconhecido continua reprovando.

### Passo 2 — o nome do poder na boca do PC (engine)

**A garantia:** um poder herdado usado com canto (`--verso`), ou cujo nome o jogador escreveu no `player_input`, sai com
o nome dito na prosa. O nome que aparece só nas linhas de procedência (💧 🎲 ⚙️ 🎨 ✨) não conta.

**Como (o Dev decide o mecanismo, com estes limites):**

1. **O cast de herança grava qual poder foi usado.** Quando a disciplina tem mais de um poder, o `--power` fica
   obrigatório (hoje só é obrigatório com estágios diferentes, `HERITAGE_AMBIGUOUS`). A dante tem 22 poderes em
   `heranca`. Assim a 🎨 sai sempre no cast.
2. **No `apply`, recusa (`POWER_NAME_UNSAID`)** quando o cast de herança tem `heritage_power` e:
   - (a) tem `verso`, ou
   - (b) o nome exato do poder está no `player_input`, ou
   - (c) a `assinatura.gesto` diz o nome.

   E o nome não está na `narrative` fora das linhas de procedência. A comparação é exata e sem caixa, como a do verso
   (`VERSE_NOT_NARRATED`).
3. **Fica fora:** o cast `silent`, e o poder sem verso, sem nome no input e sem gesto. O Schatten da dante é o caso:
   7 casts com verso e sem o nome. No cânone o nome não se grita, e o (a) o pegaria. **Por isso o (a) vale só quando o
   poder tem `gesto`.** Sem gesto, só o (b) cobra.

**Medida para registrar antes de fechar:** quantas recusas o replay dá na dante e na klein. Meu número: das 8 vezes em que
o jogador escreveu o nome de um poder na dante, o nome não chegou à boca em 3: T000189 (só no 💧), T000134 e T000110 (as
duas sem o nome na prosa; confira se eram uso do poder ou pergunta). O replay dirá.

**Teste:**

- o cast do Sankt Bogen com `--verso` e o nome só no 💧 recusa;
- com "— Sankt Bogen!" na prosa, passa;
- o Schatten sem gesto, com verso e sem o nome no input, passa;
- o cast `silent` passa.

### Passo 3 — o som do poder grande (duas trocas de regra)

**Critério estrutural de "poder grande", sem leitura de prosa:** o poder herdado cuja `assinatura.som` traz sino, coro ou
badalada. Na dante, são três: o Auswählen, o Kirchenlied: Sankt Zwinger e o Sankt Bogen.

**a) `rules/narration.json#soundtrack.rule`.** O atual:

```json
"rule": "Sem linha de trilha. Na cena comum, narre o som da ação. No momento sagrado e grande, prenda coro e badaladas ao que acontece na prosa. No Reencarnado, só ele ouve a trilha. O `## Trilha` do DNA guarda a fonte para esse momento."
```

O novo:

```json
"rule": "Sem linha de trilha. Na cena comum, narre o som da ação. No momento sagrado e grande, prenda coro e badaladas ao que acontece na prosa. No poder herdado cuja assinatura traz sino, coro ou badalada, eles são som do efeito e a área ouve (origins.json#origins.heritage.sound); na magia comum, só o Reencarnado ouve a trilha. O `## Trilha` do DNA guarda a fonte para esse momento."
```

No `source`, acrescente: "; recado nº 34 (dante T000189: o coro do Sankt Bogen ficou só para o Dante; o autor: 'Poder
grande: todos ouvem')".

**b) `rules/origins.json#origins.heritage.sound.rule`.** O trecho atual:

```
Coro e badaladas são a trilha privada (narration.json#soundtrack). Magia comum (feitiço de disciplina, cura, canto) não usa esta regra: soa como o efeito, na prosa
```

O novo:

```
No poder cuja assinatura.som traz sino, coro ou badalada, eles fazem parte do efeito: a área ouve, e quem ouviu é testemunha. Na magia comum (feitiço de disciplina, cura, canto), coro e badaladas são a trilha privada (narration.json#soundtrack), e o som é o do efeito, na prosa
```

No `source`, o mesmo acréscimo.

**c) Teste:** um teste de chave, se o Dev já tiver um para essas regras. Senão, a simulação basta, porque a regra não
tem código.

### Passo 4 — simulação jogada

Numa cópia da dante, jogue e mostre o transcript:

1. **O T000189 de novo**, com o mesmo `player_input`:
   - o cast com `--power "Sankt Bogen" --verso` mostra a 🎨 com o gesto;
   - a prosa sem o grito recusa (`POWER_NAME_UNSAID`);
   - com "— Sankt Bogen!" depois do verso, passa;
   - o coro e as badaladas saem como som do efeito: Gerard, Pernida e Rolf ouvem, e os eventos os têm como testemunhas.
2. **Uma Cura com o Kirchenlied: Extra Healing:** o coro continua só do Dante, e o tilintar fica no toque.
3. **O Schatten com o verso de sempre:** sem recusa.

### Passo 5 — OOC para a dante (em `dev/ooc-pendente.md`, para o autor colar)

```
OOC: o retrato dos poderes mudou (leva <n>, recado nº 34 do Designer).
1. O nome do poder sai na boca do Dante. Quando o jogador escreve o nome, ou o poder tem gesto de dizer o nome, a prosa traz
   o grito ("— Sankt Bogen!"), e não só o 💧. O cast de herança passa a pedir --power "<nome>".
2. Som do poder grande: no Sankt Bogen, no Auswählen e no Kirchenlied: Sankt Zwinger, coro, badaladas e sino são som do
   efeito, e quem está na área ouve e reage. Na Cura (Kirchenlied: Extra Healing), o coro continua só do Dante.
3. Grave o gesto na assinatura dos poderes que a pesquisa dos clipes cobre (gm/quincy_assinaturas.json, campo gesto, até
   60 caracteres), num turno meta:
   - Sankt Bogen: "grita o nome; cai calmo ao lado da flecha"
   - Kirchenlied: Sankt Zwinger: "diz 'Kirchenlied…' e o nome; braços abertos"
   - Sankt Altar: "uma mão só; fecha os dedos como quem agarra"
   - Heilig Pfeil: "um dedo aponta; sem arco"
   - Auswählen: "diz só o nome"
   - Blut Vene Anhaben: "não recua; defende e agarra na mesma batida"
4. No gm/index.json da mesa, entrada nova:
   when: "Sankt Bogen, Sankt Altar, Auswählen, Blut Vene, Kirchenlied, Sankt Zwinger, Heilig Pfeil, Qual Kreis, poder
   Quincy, gesto, som do poder"
   see: ["gm/quincy_assinaturas.json"]
   note: "clipes vistos pelo Mestre da Silverhawk: antecipação, impacto, resíduo, som, cor e gesto; o que a campanha mudou
   vale sobre o clipe".
5. O T000189 fica como está, sem retcon. Vale do próximo uso.
6. A roupa dos Quincy pelo cânone (Bleach Wiki, Wandenreich, Yhwach), num turno meta, com fato e outfit. Nada de broche
   nem de estrela no peito:
   - fato da mesa, o uniforme do Lichtreich: "casaco branco longo, trespassado, com alças nos ombros e peitilho branco
     abotoado; cinto preto de fivela trabalhada; calça branca e botas de cano; os botões trazem a cruz de cinco pontas;
     muitos usam quepe branco de pala preta com a cruz na frente. O manto branco até o tornozelo, com a cruz nas costas e
     capuz, é de posto: chega quando o Dante dá um posto ou uma Letra (decisão do autor, 07/11)";
   - pc_dante, o do Yhwach: "casaco branco longo, trespassado, com a cruz de cinco pontas no meio, punhos e lapelas largos
     abotoados; calça branca e botas de cano; manto preto-bordô até o tornozelo, gasto na barra, com fita vermelha junto ao
     pescoço, preso à esquerda por um botão grande". Tire do appearance a roupa de filho de taverneiro;
   - Rolf e Frida: o uniforme do fato, ajustado ao corpo de cada um, sem o manto (ainda não têm posto). A túnica até a coxa da
     simulação da leva 101 não vale; os botões de osso do T000172 viram os da cruz no novo uniforme;
   - Gerard e Pernida ficam com o visual do anime (decisão do autor, 07/11).
   - no gm/index.json, uma entrada que leva o Mestre ao fato quando o assunto vier:
     when: "uniforme, branco dos Quincy, manto, quepe, roupa Quincy, vestir de branco, recruta";
     see: o fato;
     note: "pelo cânone; sem broche nem estrela no peito".
```

(O Dev confere os textos do item 3 contra o `max_chars` e o `quincy_assinaturas.json`.)

### O que não fazer

- Não criar detector de palavra na prosa para "coro" ou "sino". O critério do poder grande é a `assinatura.som`, que é
  estruturada.
- Não tornar o `gesto` obrigatório: as fichas sem ele não podem reprovar.
- Não retconar o T000189.
- Não trazer da Silverhawk nada além do que este recado diz (`kirchenlied_healing.md`, "O que não vem da referência").

### Passo 6 — fechar

Ao commitar a leva, registre no `dev/achados_feitos.md` "o nome do poder na boca, o som do poder grande e o gesto na
assinatura, recado nº 34 do Designer", com o commit, a medida do Passo 2 e as divergências. Commit sem `campaigns/`.
