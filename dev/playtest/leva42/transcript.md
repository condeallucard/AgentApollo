# Simulação jogada da leva 42 (dante_silverhawk, cópia do T000195)

## 0. A cópia como o Grok a deixou (T000195)

### recap: o DNA da mesa agora vem inteiro (achado 3; aqui, o começo)

```
🎬 DNA da narração (memory/narration_dna.md; estilo e correções desta mesa, leia antes de narrar):
# DNA da narração (SM §42-A)

> Cápsula de ESTILO desta campanha: o que garante que outro agente, numa
> conversa nova, narre do mesmo jeito. O recap mostra este arquivo.

## Decupagem típica
- Abre pelo lugar e pela hora, com um som ou uma luz do mundo (sino da capela, janelas acendendo, a estrada do Sul), e só então desce para a mesa e as pessoas.
- Corte de corte (jantar, conselho, audiência): plano geral do salão → o PC visto de fora em 1 parágrafo concreto (altura, cabelo, olhos, roupa, o efeito na sala) → quem fala, com gesto e marca → a camada de baixo (mana, intenção, o que só o Vislumbre e Aden mostram) → para no instante antes da escolha, com três ou quatro imagens curtas em suspenso.
   …
```

### validate antes (a ficha do Ivo em Wishiru, com ele no jantar do Solar)

```
✅ campanha válida
⚠️  [SCENE_LOCATION_MISMATCH] npc_ivo está em cena em loc_solar_silverhawk, e a ficha diz loc_wishiru_cidade: mova a ficha (set location) no turno que o leva (achado klein_caelwyn T000127) (scene.json)
```

### o lance 'avanço' da iniciativa de quem recebeu a ordem do Rei (achado 1)

```
npc_otto: objetivos (última decisão que o citou): G1 T000176, G2 T000192, G3 T000195
npc_otto: antes da leva: 'avança o próprio plano: Soltar o vento sem medo (motivo: i1)'
          agora: 'avança o próprio plano: Servir Dante e ser o primeiro da casa dele (motivo: G1)'
npc_mila: objetivos (última decisão que o citou): G1 T000184, G2 T000192, G3 T000195
npc_mila: antes da leva: 'avança o próprio plano: Guardar o Rei (motivo: i1)'
          agora: 'avança o próprio plano: Guardar Dante (motivo: G1)'
npc_hugo: objetivos (última decisão que o citou): G1 T000176, G2 T000192
npc_hugo: antes da leva: 'avança o próprio plano: Ficar ao lado do Rei (motivo: i1)'
          agora: 'avança o próprio plano: Ser nomeado herdeiro diante dos Eurus (motivo: G1)'
npc_clara: objetivos (última decisão que o citou): G1 T000195, G2 T000180
npc_clara: antes da leva: 'avança o próprio plano: Saber quem é o terceiro filho por trás do rosto bonito (motivo: i1)'
           agora: 'avança o próprio plano: Saber quem é o terceiro filho por trás do rosto bonito (motivo: G2)'
```

### achado 4: o contador como teria saído na dante (a sequência de 13 do T000174 ao T000192)

```
turn new depois do T000179: 2 turnos de jogo sem dado
turn new depois do T000180: 3 turnos de jogo sem dado
turn new depois do T000186: 7 turnos de jogo sem dado
turn new depois do T000192: 13 turnos de jogo sem dado
turn new depois do T000195: 0 turnos de jogo sem dado
```

## 1. O jogador escolhe a opção 2

> 2. Ler o Mestre Ivo de volta (Intuição): o que ele guardou do rosto do pai

### turn new: o que o GM lê (🧭, 🎬 do DNA; sem 🎲 de lembrete: o T000195 rolou)

```
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, anoitecer · 📅 O criado de Ansgar Rhein chega ao portão do Solar Silverhawk perguntando por Bastien (amanhã, manhã) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
🏠 Também aqui, fora da cena (Solar Silverhawk): gente com vida própria, não fila; quem entra traz o que quer
```

### check: Intuição do Dante contra Ivo

```
🎲 CON: sem rolagem — SUCESSO AUTOMÁTICO (escala) vs CD 13 · com sobra (2 faixas acima)
⚙️ Intuição → CON (rules/checks.json#skills) · CON 20 +4 todo_poderoso → mod +7 (ficha pc_dante) · ofício elite_mortal +4 (ficha pc_dante; rules/checks.json#forms.social_vs_sheet) · CD 13 = passiva de quem resiste: npc_ivo Enganação 13 (CAR 12, treino profissional +2) (rules/checks.json#forms) · escala: — vs santo → normal (rules/ranks.json#scale_resolution) · faixa: CON 24 (sobre-humano (herói de era)) vs tarefa 'profissional treinado' → 2 faixas acima: feito casual, sem dado (SM §6; rules/attributes.json#task_bands)
📐 com sobra: UMA coisa a mais, e a ficção escolhe: mais rápido · mais alvos · mais barato · sem ser visto · mais fundo
✨ feito casual da ficha: Sabe quem vai derrubar o copo antes de o cotovelo se mexer · Sente pelo fluxo de mana quantas pessoas há atrás de uma porta fechada e em que ponto do cômodo
📏 CON 24: sobre-humano (herói de era) — a escala de feitos assume; lenda ambulante (rules/attributes.json: narrar no piso)
```

### turn add, os pedaços

```
✅ 7 pedaço(s) no T000196
   @0 social «No fim do jantar, Dante lê»
   @k0 @leitura pc_dante «No fim do jantar do dia»
⏳ pendente (já estava no turno): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, anoitecer · 📅 O criado de Ansgar Rhein chega ao portão do Solar Silverhawk perguntando por Bastien (amanhã, manhã) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
⚠️  [SCENE_MOVED] npc_ivo estava na ficha em loc_wishiru_cidade: o apply o põe em loc_solar_silverhawk, onde está a cena (se ele não está lá, tire-o de scene.present)
```

### turn add, a narração

```
✅ 1 pedaço(s) no T000196, somados ao que já estava (refazer: turn reset)
⚠️  [SCENE_MOVED] npc_ivo estava na ficha em loc_wishiru_cidade: o apply o põe em loc_solar_silverhawk, onde está a cena (se ele não está lá, tire-o de scene.present)
```

### apply (a ficha do Ivo acompanha a cena: SCENE_MOVED)

```
ok=True
[SCENE_MOVED] npc_ivo estava na ficha em loc_wishiru_cidade: o apply o põe em loc_solar_silverhawk, onde está a cena (se ele não está lá, tire-o de scene.present)
```

**Narração gravada:**

📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, anoitecer · 📅 O criado de Ansgar Rhein chega ao portão do Solar Silverhawk perguntando por Bastien (amanhã, manhã) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)

Dante não procurou o mago. Deixou os olhos irem de Clara, que ainda enrolava a fita azul no dedo, para o prato de peras, e do prato para as costas da cadeira dela, onde Mestre Ivo estava de pé desde a sopa, as mãos cruzadas na frente da túnica cinza-azulada, o anel de safira parado.

🎲 CON: sem rolagem — SUCESSO AUTOMÁTICO (escala) vs CD 13 · com sobra (2 faixas acima)

Ivo cortou a pera em quatro. Devagar, a faca de prata entrando e saindo sem raspar o prato, e foi nessa lentidão que Dante leu o que o velho não deixava subir ao rosto. O mago não tinha engolido a "gente da estrada" do visconde. Tinha visto o pai e o filho saberem a mesma coisa sem combinar, e um homem que mede mana para os outros não deixa isso sem carta. Ivo ia escrever. Hoje. E a visita de amanhã estava na primeira linha.

O mago levantou os olhos, achou os de Dante esperando por ele e os baixou de novo para a pera. Não foi susto. Foi o gesto de quem fecha um livro quando alguém lê por cima do ombro.

Na ponta da mesa, Edric pediu mais vinho. Hugo contava a Leon, alto demais, o preço que Clara tinha arrancado do mercador de fitas, e Leon empurrava os óculos antes de discordar da conta. Greta não comia. Isolde comia devagar, olhando a enteada que não era enteada com o canto do olho.

Na lareira apagada, Aden inclinou a cabeça um dedo, como quem ouve uma conversa no quarto ao lado.

1. — Clara, uma palavra na galeria, antes de eu subir.
2. Erguer o cálice para Ivo, só para ele, e deixar que ele entenda que foi lido
3. Pelo sangue, a Otto: *O mago dos Goldhart escreve hoje à noite. Quero saber a quem.*
4. Levantar da mesa, dar boa-noite a todos e chamar Greta e Hugo ao quarto
5. — Mestre Ivo, amanhã o senhor fica perto da Clara. Gente da estrada não escolhe a quem pergunta.
6. Outra ação (descreva)

### depois

```
npc_ivo.location = loc_solar_silverhawk
✅ campanha válida
```

## 2. O jogador escolhe a opção 1 e diz o resto

> 1. — Clara, uma palavra na galeria, antes de eu subir. (Na galeria:) Amanhã, quando o criado do Ansgar bater no portão, fique na janela de cima. Quero os seus olhos de mercadora no rosto dele. Depois me conta.

### turn add com o erro do T000190: o padre Anselm (na capela, fora da cena) como testemunha do segredo

```
✅ 10 pedaço(s) no T000197
⚠️  [EVENT_OUTSIDE_SCENE] evento @0: npc_anselm não estava na cena antes nem depois do turno e sabe o evento inteiro: se estava lá, ponha em scene.present; se não, tire do evento (quem soube de longe vai num know com o que soube)
⚠️  [ARRIVAL_UNSCHEDULED] o saber do turno marca chegada ou compromisso («Clara disse na galeria que o mensageiro do pai dela chega de Wishiru em poucos dias com o preço da l») e nenhum agendado o carrega: o mundo só o traz com schedule <dia|+N> "…" --at <período> --actors … (o PC sabendo: --agenda)
```

### o GM corrige: o padre sai do evento (passou longe, na capela), o laço com Ansgar e a chegada vira agendado

```
✅ 3 pedaço(s) no T000197, somados ao que já estava (refazer: turn reset)
⏳ pendente (já estava no turno): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
```

### turn add, a narração

```
✅ 1 pedaço(s) no T000197, somados ao que já estava (refazer: turn reset)
```

### apply

```
ok=True

```

**Narração gravada:**

📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, anoitecer · 📅 O criado de Ansgar Rhein chega ao portão do Solar Silverhawk perguntando por Bastien (amanhã, manhã) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)

A galeria do Solar ficava fria depois do jantar. As tochas do salão chegavam ali só como uma faixa alaranjada no chão de pedra, e as janelas altas davam para o pátio escuro, onde o muro novo cortava as estrelas ao meio.

Clara veio meio passo atrás dele e parou quando ele parou, as mãos juntas na frente do vestido verde, a fita azul ainda enrolada num dedo.

— Amanhã — disse Dante —, quando o criado do Ansgar bater no portão, fique na janela de cima. Quero os seus olhos de mercadora no rosto dele. Depois me conta.

Ela não respondeu logo. Olhou o pátio pela janela, como quem já mede de onde se vê melhor o portão, e Dante viu os lábios dela se mexerem sem som: alguma conta, feita de cabeça.

— Um homem que pergunta por um escrivão desaparecido — disse Clara, por fim — olha primeiro para as mãos de quem abre, depois para o pátio, e só no fim para o rosto. Eu olho para os sapatos dele. Sapato diz de onde a pessoa saiu e quanto pagaram para ela vir. — Virou-se para ele. — Faço. E cobro. A resposta de hoje, a do Hugo, amanhã à noite. Não depois de amanhã.

Dante sorriu, sem mostrar os dentes.

— Amanhã à noite.

— Ótimo. — A fita azul deu mais uma volta no dedo. — E já que estamos trocando: o mensageiro do meu pai sai de Wishiru com a carta da lã. Chega em poucos dias. Eu queria que o senhor soubesse por mim, antes de saber pela cozinha.

Atrás dela, encostado no batente da porta do salão, Aden abriu os olhos fechados um instante, só para a galeria, e voltou a fechá-los.

1. — Combinado. E a resposta de hoje, amanhã à noite, no mesmo lugar.
2. Tomar a mão dela e beijar os dedos, sem pressa, antes de soltar
3. — O mensageiro do seu pai: quando chegar, quero ler a carta com você.
4. Deixá-la na galeria e subir ao quarto, onde Greta e Hugo esperam
5. Pelo sangue, a Mila: *A senhorita Goldhart fica na janela de cima amanhã. Ninguém a tira de lá.*
6. Outra ação (descreva)

### depois: a ordem é objetivo de Clara, e o mensageiro está agendado

```
[
 {
  "id": "G3",
  "text": "Ordem de Dante (dia 25): na manhã do dia 26, da janela de cima, ler o rosto do criado de Ansgar e contar só a Dante",
  "priority": 4,
  "status": "active"
 }
]
[
 {
  "id": "SCH0023",
  "day": 162027,
  "description": "O mensageiro dos Goldhart chega de Wishiru ao Solar Silverhawk com a carta do pai de Clara e o preço da lã",
  "status": "pending",
  "event": {
   "type": "world",
   "location": "loc_solar_silverhawk",
   "actors": [
    "npc_clara"
   ]
  },
  "at": "tarde",
  "agenda": true
 }
]
```

### o lance 'avanço' depois (Clara: a ordem andou neste turno, então vem o objetivo parado há mais tempo)

```
npc_otto: objetivos (última decisão que o citou): G1 T000176, G2 T000192, G3 T000195
npc_otto: antes da leva: 'avança o próprio plano: Soltar o vento sem medo (motivo: i1)'
          agora: 'avança o próprio plano: Servir Dante e ser o primeiro da casa dele (motivo: G1)'
npc_mila: objetivos (última decisão que o citou): G1 T000184, G2 T000192, G3 T000195
npc_mila: antes da leva: 'avança o próprio plano: Guardar o Rei (motivo: i1)'
          agora: 'avança o próprio plano: Guardar Dante (motivo: G1)'
npc_hugo: objetivos (última decisão que o citou): G1 T000176, G2 T000192
npc_hugo: antes da leva: 'avança o próprio plano: Ficar ao lado do Rei (motivo: i1)'
          agora: 'avança o próprio plano: Ser nomeado herdeiro diante dos Eurus (motivo: G1)'
npc_clara: objetivos (última decisão que o citou): G1 T000195, G2 T000180, G3 T000197
npc_clara: antes da leva: 'avança o próprio plano: Saber quem é o terceiro filho por trás do rosto bonito (motivo: i1)'
           agora: 'avança o próprio plano: Saber quem é o terceiro filho por trás do rosto bonito (motivo: G2)'
```

## 3. Turno de mesa: tirar Clara dos atores do E000264 (o K dela o Grok já retirou no T000194)

### turn add + apply

```
✅ 2 pedaço(s) no T000198
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 25 da primavera de K450, anoitecer · 📅 O criado de Ansgar Rhein chega ao portão do Solar Silverhawk perguntando por Bastien (amanhã, manhã) · O mensageiro dos Goldhart chega de Wishiru ao Solar Silverhawk com a carta do pai de Clara e o preço da lã (dia 28 da primavera, tarde) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
✅ T000198 aplicado → revisão 194
   arquivos: agent_state/world.json, events/S0005.json, scene.json, turns/T000198.json, campaign.json
```

### E000264 no ledger

```
{
 "actors": [
  "pc_dante",
  "npc_greta",
  "npc_hugo"
 ],
 "amended": [
  {
   "turn": "T000198",
   "field": "actors",
   "old": [
    "pc_dante",
    "npc_greta",
    "npc_hugo",
    "npc_clara"
   ],
   "reason": "retcon:T000194 — Clara estava no pátio, fora da sala de costura (achado do Grok Bot)"
  }
 ]
}
```

## 4. O erro do T000195: `--initiative false`

### turn add com --initiative false

```
❌ [BAD_PIECE] linha 1 (npc npc_mila 'Fica na porta' --initiative false): unrecognized arguments: false; nada gravado
```

### a ajuda do turn add

```
  npc <id> <decisão>               --uses K…|@k<n> (do 0, como o @n)|@<rótulo> --perceived --motive G…|i1|plano|E…|fac_…|npc_… --keeps "<por que não muda>" --agent-state JSON --fulfills SCH…
                                   --initiative --consent (sinais, sem valor: escrever 'true' recusa o lote)
```
