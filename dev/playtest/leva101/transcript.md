# Leva 101 (recado nº 33) — simulação numa cópia da dante (2026-11-07)

Engine do worktree `leva101`; cópia de `campaigns/dante_silbern` no T000187 (o ninho ainda aberto ao vivo). Script:
`RPG_ROOT=<worktree> python3 -X utf8 dev/playtest/leva101/sim101.py <cópia>`. Saída inteira:

```text
## 0. O ninho fecha na cópia
✅ T000188 (combat.end) aplicado; avisos: ['CONTROL_NO_SAVE']

## 1. A volta à guilda: o local muda, todos saem na linha; a Frida entra com a ficha antiga
   outfit da Frida antes: None
   appearance antes: Mulher bestial adulta de orelhas de cão caídas, cabelo castanho cortado na altura do queixo, olhos castanhos, casaco de couro curtido pela chuva e duas facas curtas no cinto.
   build antes: Adulta de 1,72 m, ombros e braços firmes, pernas musculosas; seios extremamente grandes sob a camisa esticada no peito, casaco aberto e cinto de duas facas.
   ⏳ pendente: [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
   ⏳ pendente: [REWARD_OVERDUE] recompensa vencida: E000297 (A, 29 turnos) — entregue agora (evento reward_of com a recompensa na ficha: entrega garantida vale mais que elegante), marque a data (agent_state/world.json#scheduled com 
   linha do turn add (quem entra ou muda de lugar):
      Gerard (npc_gerard, 1000000 anos) · contrariado e exultante · quer: Voltar para a menor quando o rei deixar · ⏳ sem prazo
      veste: sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)
      voz: Trovejante; frases de proclamação, com "milagre" na boca
      Pernida (npc_pernida, 1000000 anos) · andrógino, tratar no masculino gramatical · atento, sozinho diante da menor · quer: Segurar as presas enquanto o rei luta · ⏳ sem prazo
      veste: sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)
      voz: Frases curtas, quase sempre perguntas
      Rolf (npc_rolf, 43 anos) · ferido, obediente na luta · quer: Guardar as costas de Pernida · ⏳ sem prazo
      veste: sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)
      voz: Poucas palavras,tom rouco e preciso.
      Frida (npc_frida, 26 anos) · orgulhosa do posto novo · quer: Saber onde o rei está e o que ele mandou, e dizer aos outros antes que perguntem · ⏳ sem prazo
      veste: sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)
      voz: Direta, fala com cuidado quando o assunto é a própria formação.
      lembra: K1320 O rei pediu que ela gastasse um pouco do próprio dinheiro em roupa branca dos Quincy, botas e beleza, porque acredita que a beleza traz fert…
      lembram juntos: Diante do coração e da mão esquerda do Aden, a alma do Yhwach desperta inteira em Dante: o total da Herança destrava (marco maior) — npc_gerard K0012 · npc_pernida K0013
      lembram juntos: Na sala de Hilda, Dante diz que segura o núcleo até a audiência; se a Coroa quiser, troca o núcleo pelo Vale do Freixo ou pelo apoio dos Qui… — npc_gerard K1328 · npc_pernida K1329 · npc_rolf K1330
      lembram juntos: À mesa da casa da Berta, Dante abre a garrafa e oferece a Rolf e a Frida o compromisso: lealdade, e quem se junta a ele é família e fica mai… — npc_rolf K1282 · npc_frida K1281
      entre eles: Gerard → Pernida (friendly, 3): quer Que a mão não roube a glória do coração
      entre eles: Gerard → Frida (friendly, 1): quer Continuar sua formação,com exigência e orgulho,e avaliar o aprendizado pelos acertos e erros do trabalho
      entre eles: Gerard → Rolf (neutral, 0): quer Vencê-lo em demonstração nãoletal e mostrar a força dos Quincy diante do rei
      entre eles: Pernida → Gerard (friendly, 3): quer Entender por que ele grita
      entre eles: Pernida → Frida (friendly, 2): quer entender por que ela tem medo e vai mesmo assim; não perdê-la no labirinto
      entre eles: Rolf → Gerard (neutral, 0): quer Medir o adversário na demonstração aceita e manter a própria viagem
      entre eles: Rolf → Frida (friendly, 2): quer que ela saia viva de cada andar e aprenda a olhar o teto sozinha; protetor seco, treina com pedra
      entre eles: Rolf → Pernida (neutral, 1): quer Guardar as costas de quem segura as feras pelas asas
      entre eles: Frida → Gerard (neutral, 0): quer Que avalie seu trabalho sem lhe atribuir graduação que não tem
✅ T000189 (explore.travel) aplicado; avisos: ['OUTFIT_MISSING', 'PORTRAIT_MARKS', 'REWARD_DUE', 'SCENE_LOCATION_MISMATCH', 'SCENE_MOVED']
   ⚠️ [OUTFIT_MISSING] npc_frida está em cena sem profile.outfit: grave o que veste agora (peças, material, cor, comprimento, calçado) e tire a roupa do appearance e do build (rules/narration.json#portrait)

## 2. A ficha da Frida cresce no turno em que ela aparece, e o retrato sai pela regra nova
✅ T000190 (social.conversa) aplicado; avisos: ['REWARD_DUE']
   casaco no appearance ou no build: False
   'extremamente' na ficha: False

## 3. Uma elfa nova de 120 anos que aparenta uns 25 nasce pelo create
   sem outfit:
❌ turn add: [OUTFIT_MISSING] npc_elna: NPC adulto nasce com profile.outfit, o que veste agora (peças, material, cor, comprimento e calçado: "outfit": "avental de couro sobre vestido de lã parda até a canela; tamancos"); o appearance e o build ficam só com o corpo (rules/narration.json#portrait)
   com outfit e sem apparent_age:
✅ T000192 (creation.npc) aplicado; avisos: ['APPARENT_AGE_MISSING']
   ⚠️ [APPARENT_AGE_MISSING] npc_elna não tem profile.apparent_age, e a raça dele não envelhece como a humana: grave a idade que o corpo mostra (número; a elfa de 120 com corpo de uns 25), e a linha do NPC a diz (rules/narration.json#portrait)
✅ T000193 (meta.config) aplicado; avisos: []
   a Elna entra na cena do balcão:
   ⏳ pendente: [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
   linha do turn add (quem entra ou muda de lugar):
      Elna (npc_elna, 120 anos, aparenta ~25) · humor não gravado · quer: nada gravado
      veste: colete de couro marrom abotoado até o pescoço sobre camisa de linho cru; saia escura até o tornozelo; sapatos baixos de couro
      voz: frases curtas, conta em voz alta
✅ T000194 (social.conversa) aplicado; avisos: []
   turn new seguinte, sem ninguém entrar nem o local mudar (sem 'veste:'):
      Frida (npc_frida, 26 anos) · orgulhosa do posto novo · quer: Saber onde o rei está e o que ele mandou, e dizer aos outros antes que perguntem · ⏳ sem prazo
      voz: Direta, fala com cuidado quando o assunto é a própria formação.
      lembra: K1320 O rei pediu que ela gastasse um pouco do próprio dinheiro em roupa branca dos Quincy, botas e beleza, porque acredita que a beleza traz fert…
      Elna (npc_elna, 120 anos, aparenta ~25) · humor não gravado · quer: nada gravado
      voz: frases curtas, conta em voz alta
   'veste:' no turn new: False

```

Leitura:
- **Passo 1, a troca de local:** a volta à guilda (`set scene.location`) traz todos os presentes na linha do `turn add`.
  Gerard, Pernida e Rolf não "entram" e saem mesmo assim, cada um com `veste:`, ou com o aviso de que falta o outfit.
  A Frida entra com a ficha antiga, e o apply avisa `OUTFIT_MISSING` (e `PORTRAIT_MARKS`, que já era pendência do OOC 97/98).
- **Passo 2, a ficha da Frida:** no turno em que ela aparece, a ficha ganha o outfit (o branco dos Quincy), as duas marcas
  e a silhueta no build. O casaco sai do appearance e do build, e o "extremamente" sai da ficha. O aviso some.
- **Passo 3, a Elna** (elfa de 120 anos que aparenta uns 25): sem outfit, o `turn add` recusa (`OUTFIT_MISSING`); com o
  outfit, nasce e avisa `APPARENT_AGE_MISSING`. Depois do `set profile.apparent_age 25`, a linha de entrada diz "120 anos,
  aparenta ~25" e a roupa. No `turn new` seguinte, sem entrada e sem troca de local, a linha não traz `veste:`.
- **Gerard e Pernida** saem como "1000000 anos": são humanos nascidos há um milhão de anos. A regra da idade aparente vale
  também para quem passou do tempo de vida da raça (o `APPARENT_AGE_MISSING` os cobra no validate), e o OOC pede o número.
- `REWARD_DUE`, `CONTROL_NO_SAVE`, `SCENE_LOCATION_MISMATCH` e `SCENE_MOVED` são avisos de sempre da cópia, sem relação
  com a leva (a mantícora foi adiada uma vez no turno da volta, só na cópia).

## O parágrafo da Frida, sozinho (o critério de aceite: colar como está numa IA de imagem)

```text
Frida desce a escada da guilda dois degraus de cada vez, e o branco dos Quincy ainda parece emprestado nela. A túnica vai justa até o meio da coxa, e o cinto que ela fechou logo abaixo do peito puxa o pano para trás e o deixa esticado na frente, pesado, acompanhando cada degrau meio tempo atrasado. Tem uns vinte e seis anos e o corpo de quem carrega fardo na estrada, não de quem treina para se mostrar: ombros largos e braços secos, a cintura fina entre eles e o quadril firme. As duas facas curtas batem na coxa quando ela pula o último degrau e cai nas botas de couro cru, de cano alto por cima da calça branca de montaria. As orelhas de cão, castanhas como o cabelo cortado no queixo, levantam quando ela vê Dante, e a esquerda fica mais baixa, pelo talho antigo em V na ponta. Ela para a um passo dele, a pele morena-clara ainda vermelha do sol do pátio, e coça com o polegar as três sardas em fila debaixo do olho direito, como faz quando vai pedir alguma coisa.
```

Ficha nova da Frida (a lista é da ficha e do prompt, não da prosa):
- `profile.outfit`: túnica branca dos Quincy, justa até o meio da coxa, com o cinto fechado logo abaixo do peito e as
  duas facas curtas nele; calça branca de montaria; botas de couro cru de cano alto.
- `profile.build`: 1,72 m, forte de trabalho e não de academia: ombros largos, braços secos, pouca gordura; cintura fina
  entre os ombros e o quadril firme; o peito pesado estica o pano por cima do cinto e acompanha o passo meio tempo atrasado.
- `profile.appearance`: bestial adulta de orelhas de cão caídas, castanhas; cabelo castanho liso cortado no queixo, solto;
  pele morena-clara curtida de sol; rosto largo nas maçãs, queixo curto, sobrancelhas grossas e retas, olhos castanhos,
  boca larga; mãos de dedos curtos e calejados.
- `profile.marks`: talho antigo em V na ponta da orelha esquerda · três sardas escuras em fila sob o olho direito.
- Idade: 26, pelo birth (a linha do NPC já a mostrava).

## O parágrafo da Elna, sozinho

```text
No balcão, quem recebe as cabeças hoje é uma elfa que Dante nunca viu ali, de cabelo cor de palha preso num nó baixo que deixa as orelhas longas de fora. Parece ter uns vinte e cinco anos, até levantar os olhos verde-escuros do livro de contas e medir as cinco cabeças sem pressa nenhuma, como quem já viu muitas. É alta e estreita, de ombros finos e pouca carne, e o colete de couro marrom sobre a camisa de linho cru, abotoado até o pescoço, cai reto, sem curva que o segure. Ela molha a pena, e a mão esquerda, que segura o livro aberto, tem o dedo mínimo torto de uma fratura mal colada. — Cinco — diz, e escreve.
```

## Ajuste da conferência do Designer: a troca de local sai curta

Na volta à guilda, a linha do `turn add` trazia o bloco inteiro de todos os presentes: 3.065 bytes, dos quais 296 eram
`veste:`, quando esses NPCs já tinham saído no `turn new` do turno. Agora o bloco inteiro sai só para quem entra (a
Frida). Quem já estava (Gerard, Pernida, Rolf) sai com o nome, a idade e a roupa. A mesma volta, de novo: 1594 bytes,
e a parte dos três que só mudaram de lugar ficou em uns 360.

```text
      Frida (npc_frida, 26 anos) · orgulhosa do posto novo · quer: Saber onde o rei está e o que ele mandou, e dizer aos outros antes que perguntem · ⏳ sem prazo
      veste: sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)
      voz: Direta, fala com cuidado quando o assunto é a própria formação.
      lembra: K1320 O rei pediu que ela gastasse um pouco do próprio dinheiro em roupa branca dos Quincy, botas e beleza, porque acredita que a beleza traz fert…
      lembram juntos: À mesa da casa da Berta, Dante abre a garrafa e oferece a Rolf e a Frida o compromisso: lealdade, e quem se junta a ele é família e fica mai… — npc_rolf K1282 · npc_frida K1281
      entre eles: Gerard → Frida (friendly, 1): quer Continuar sua formação,com exigência e orgulho,e avaliar o aprendizado pelos acertos e erros do trabalho
      entre eles: Pernida → Frida (friendly, 2): quer entender por que ela tem medo e vai mesmo assim; não perdê-la no labirinto
      entre eles: Rolf → Frida (friendly, 2): quer que ela saia viva de cada andar e aprenda a olhar o teto sozinha; protetor seco, treina com pedra
      entre eles: Frida → Gerard (neutral, 0): quer Que avalie seu trabalho sem lhe atribuir graduação que não tem
      Gerard (npc_gerard, 1000000 anos)
      veste: sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)
      Pernida (npc_pernida, 1000000 anos)
      veste: sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)
      Rolf (npc_rolf, 43 anos)
      veste: sem profile.outfit (grave o que veste agora: OUTFIT_MISSING)
```
