# Leva 98 (recado nº 31) — simulação numa cópia da dante (2026-11-07)

Engine do worktree `dev-leva98`; cópia de `campaigns/dante_silbern` até o T000183 (aplicado ao vivo durante a leva).
Script: `RPG_ROOT=<worktree> python3 dev/playtest/leva98/sim98.py <cópia>`. Saída inteira:

```text
## 1. OOC da leva 97 (turno meta)
✅ T000184 aplicado; avisos: []

## 2. O retcon que marca o tratado do Vale (E000357) como marco de arco
✅ T000185 aplicado; avisos: []
   crônica, linha nova: - K450 Primavera 21: 🏛️ Marco de arco (fundacao): Konrad assina e sela com o anel o tratado; Dante assina: o Vale do Freixo é cedido à casa Silbern em soberania, como vizinho; a Coroa conserta a ponte e perdoa os atrasados dos moradores; 40 guardas da Coroa ficam no máximo uma estação; o núcleo do g

## 3. A Frida na prosa, com a ficha antiga (e a mantícora adiada)
✅ T000186 aplicado; avisos: ['PORTRAIT_MARKS', 'REWARD_DUE']
   ⚠️ [PORTRAIT_MARKS] npc_frida aparece sem profile.marks: grave 2 detalhes que só essa pessoa tem e narre a reaparição pelo que mudou (rules/narration.json#portrait)

## 4. A ficha da Frida cresce e o retrato sai pela regra nova
   build antes: Adulta de 1,72 m, ombros e braços firmes, pernas musculosas; seios extremamente grandes sob a camisa esticada no peito, casaco aberto e cinto de duas facas.
✅ T000187 aplicado; avisos: ['PATRON_STINGY']
   retrato narrado:

> Frida chega pela borda do pátio com o casaco de couro aberto, porque fechado ele não fecha mais: o peito pesado empurra a camisa de linho para a frente e repuxa o tecido entre os botões, e a cada passo largo o volume acompanha meio tempo atrasado, firme contra o pano. O cinto das duas facas aperta a cintura estreita logo abaixo, e é ali que se vê o tamanho do resto. Tem 1,72 m de ombros de quem carrega fardo e coxas de estrada, que esticam a calça quando ela para de pernas abertas, peso nos calcanhares. A pele é morena-clara, curtida de sol nos antebraços, com o pó do caminho na dobra do pulso. O rosto é largo nas maçãs, o queixo curto, as sobrancelhas grossas e retas sobre olhos castanhos, a boca larga que não sorri à toa. As orelhas de cão caem castanhas sobre o cabelo cortado na altura do queixo, e a esquerda cai mais, pelo talho antigo em V na ponta. Debaixo do olho direito, três sardas escuras em fila. Ela coça a sarda do meio com o polegar, como faz quando vai pedir alguma coisa.

   'extremamente' na ficha nova: False

## 5. Turnos de cena até o 🎁 do tratado aparecer
✅ T000188 aplicado; avisos: []
✅ T000189 aplicado; avisos: ['REWARD_DUE']
✅ T000190 aplicado; avisos: ['REWARD_DUE']
   🎁 Recompensa devida (rules/rewards.json): E000297 (A, 31 turnos; adiada no T000186: a mantícora se paga no Palácio: a Coroa tem o que dar, e o v…) — Na câmara da descida para o terceiro andar, uma mantícora de rank A do topo da faixa guarda a passagem, entre restos de um grupo de aventureiros que desceu antes e morreu ali. Dante entra sozinho; o Vislumbre vê o ferrão antes de ele sair; a palma em Blut Vene apara, a m
   🎁 Recompensa devida (rules/rewards.json): E000338 (S, 16 turnos; o apply recusa em 4 turno(s) de cena ou 14 dias depois do feito, rules/rewards.json#overdue) — Ao amanhecer do dia 20, na guilda de Ars, os Quincy entregam a Albrecht o mapa do terceiro andar, o elmo e o núcleo do golem de ferro antigo e o relatório de Pernida. Albrecht reclassifica o cartão do terceiro andar para S pelo guardião e paga 231570 cobres, q
   🎁 Recompensa devida (rules/rewards.json): E000352 (A, 11 turnos; o apply recusa em 9 turno(s) de cena ou 14 dias depois do feito, rules/rewards.json#overdue) — Dante põe a mão no peito do rei Konrad e canta a cura em voz plena; a luz entra pelo manto e refaz o coração cansado (doença natural, não mágica): o coração para de falhar, a cor volta, o rei respira fundo sem tosse e as mãos param de tremer. Gerard diz baixo 
   🎁 Recompensa devida (rules/rewards.json): E000357 (A, 10 turnos; o apply recusa em 10 turno(s) de cena ou 14 dias depois do feito, rules/rewards.json#overdue) → marco de arco: a oferta de poder do patrono é a via (rules/progression.json#arc_milestone, rpg-patron) — Konrad assina e sela com o anel o tratado; Dante assina: o Vale do Freixo é cedido à casa Silbern em soberania, como vizinho; a Coroa conserta a ponte e p
```

Leitura:
- O E000357 (o tratado do Vale) ganha `arc_milestone: "fundacao"` por `event_amend` num `meta.retcon`, sem reescrever o
  evento; a crônica ganha a linha 🏛️ e a antiga fica.
- A Frida na prosa, com a ficha antiga, avisa `PORTRAIT_MARKS`. No turno seguinte a ficha ganha duas marcas, pele e rosto
  no `appearance`, e o build em forma, sem "extremamente".
- Quando o 🎁 do E000357 vence (10 turnos de cena depois do T000178), a linha diz que a oferta de poder do Aden (graça
  livre) é a via.
- O `PATRON_STINGY` do T000187 é o aviso de sempre do Aden, sem relação com a leva.

## O retrato da Frida (critério de aceite do jogador: passar numa IA de imagem)

Ficha nova:
- `profile.marks`: talho antigo em V na ponta da orelha esquerda, que a faz cair mais que a direita · três sardas escuras
  em fila sob o olho direito.
- `profile.appearance`: mulher bestial adulta de orelhas de cão caídas, castanhas; cabelo castanho liso cortado na altura
  do queixo, solto; pele morena-clara curtida de sol nos antebraços; rosto largo nas maçãs, queixo curto, sobrancelhas
  grossas e retas, olhos castanhos, boca larga; mãos de dedos curtos e calejados no lugar do cabo; casaco de couro curtido
  pela chuva e duas facas curtas no cinto.
- `profile.build`: adulta de 1,72 m, ombros e braços firmes de quem carrega fardo, coxas de estrada; o peito pesado repuxa
  a camisa de linho entre os botões e não deixa o casaco de couro fechar, e acompanha o passo largo meio tempo atrasado; o
  cinto das duas facas aperta uma cintura estreita para tanto peso em cima.

Parágrafo narrado:

> Frida chega pela borda do pátio com o casaco de couro aberto, porque fechado ele não fecha mais: o peito pesado empurra a camisa de linho para a frente e repuxa o tecido entre os botões, e a cada passo largo o volume acompanha meio tempo atrasado, firme contra o pano. O cinto das duas facas aperta a cintura estreita logo abaixo, e é ali que se vê o tamanho do resto. Tem 1,72 m de ombros de quem carrega fardo e coxas de estrada, que esticam a calça quando ela para de pernas abertas, peso nos calcanhares. A pele é morena-clara, curtida de sol nos antebraços, com o pó do caminho na dobra do pulso. O rosto é largo nas maçãs, o queixo curto, as sobrancelhas grossas e retas sobre olhos castanhos, a boca larga que não sorri à toa. As orelhas de cão caem castanhas sobre o cabelo cortado na altura do queixo, e a esquerda cai mais, pelo talho antigo em V na ponta. Debaixo do olho direito, três sardas escuras em fila. Ela coça a sarda do meio com o polegar, como faz quando vai pedir alguma coisa.

O tom de pele e o rosto da Frida são escolha do Dev na simulação: a ficha não os dizia. Na mesa, o Mestre os grava pelo
que a cena mostrar, ou pergunta ao jogador.
