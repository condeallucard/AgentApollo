# Simulação jogada da leva 38 (cópia da klein_caelwyn)

### recap: a iniciativa vencida com o teto de 3 fora de cena

```
🎬 Iniciativa vencida: npc_ariel, npc_gerhardt, npc_jost_ammer, npc_thomas
   npc_ariel — lance: nada visível: o plano anda sem rastro que chegue ao PC agora — se contraria o que ele quer, o próximo: avança o próprio plano: Guardar o disco de Milis na gaveta como trunfo para quando um bispo pedir algo (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés (depois: procura_pc)
   npc_gerhardt — lance: avança o próprio plano: Pagar a multa ao marquês (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Seraphine Caelwyn (npc_seraphine), ligado pela fac_casa_caelwyn: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_seraphine) (depois: descoberta, nada)
   npc_jost_ammer — lance: nada visível: o plano anda sem rastro que chegue ao PC agora
   npc_thomas — lance: procura o PC pelo que quer dele (motivo: pc_klein) — se contraria o que ele quer, o próximo: nada visível: o plano anda sem rastro que chegue ao PC agora (depois: avanco)
   +4 fora de cena esperam o próximo tick (rules/social.json#npc_initiative.offstage_per_tick)
```

## Turno 1 — o jogador escolhe a opção 3

> 3. Ao pajem, sem pressa, sentando na cama: "A mesma coisa da porta leste, é? Quantos guardas a porta norte tem?"

### turn new

```
📝 T000227 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva38\campaigns\klein_caelwyn\turns\T000227.json
```

### turn add (primeiro rascunho, com um id na prosa e sem o menu no texto)

```
✅ 6 pedaço(s) no T000227
   @0 social «Klein pergunta ao pajem pela porta»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [NARRATION] NO_IDS: expõe: npc_osric (corrija com set narrative antes do apply) (turns/T000227.json)
```

### turn add (o GM corrige a prosa antes do selo)

```
✅ 1 pedaço(s) no T000227
   @0 social «Klein pergunta ao pajem pela porta»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### apply

```
✅ T000227 aplicado → revisão 222
   arquivos: agent_state/world.json, events/S0009.json, knowledge/npc_osric.json, knowledge/pc_klein.json, scene.json, turns/T000227.json, world/clock.json, memory/episodic/S0009.md, campaign.json
   eventos: E000349
   conhecimento: npc_osric K1376 · pc_klein K1377
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

**Narração gravada (o apply pôs o menu no fim):**

Klein senta na beira da cama sem pressa nenhuma, um pé ainda descalço, e ergue a ponta do guardanapo para conferir que os doces continuam lá.

— A mesma coisa da porta leste, é? — Ele olha o pajem por cima do ombro. — Quantos guardas a porta norte tem?

O menino aperta a costura da libré. Osric pigarreia no corredor.

— Não sei contar os de lá, senhor. Eu fico na antecâmara. O conde só mandou dizer isso, e que fosse antes da troca.

1. Pegar dois doces de mel e descer com o pajem pela escada de serviço: "Um pra você, um pra mim. O meu é maior."
2. A Osric: "Se a casa perguntar, eu fui ver o nascer do sol. É verdade, eu vou ver no caminho."
3. Ao pajem: "O conde está na porta ou na torre? Me leva pelo caminho que ele usa."
4. Deixar um bilhete curto para Seraphine embaixo do guardanapo e ir.
5. Ao Apeiron, em pensamento: "Termômetro, é? Você sabia que ia esfriar."
6. Outra ação (descreva)

## Turno 2 — o jogador escolhe a opção 1

> 1. Pegar dois doces de mel e descer com o pajem pela escada de serviço: "Um pra você, um pra mim. O meu é maior."

### turn new

```
📝 T000228 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva38\campaigns\klein_caelwyn\turns\T000228.json
```

### turn add (o GM vê pelo @n que o evento @1 está errado e que o rumor o cita)

```
✅ 3 pedaço(s) no T000228
   @0 travel «Klein desce com o pajem pela»
   @1 social «Osric anuncia a visita do conde»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
```

### turn add: set com índice e drop (o rumor volta a citar o @0)

```
✅ 2 pedaço(s) no T000228
   @0 travel «Klein desce com o pajem pela»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
```

### turn add (narração limpa, sem o menu no texto)

```
✅ 5 pedaço(s) no T000228
   @0 travel «Klein desce com o pajem pela»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### apply

```
✅ T000228 aplicado → revisão 223
   arquivos: agent_state/world.json, events/S0009.json, knowledge/npc_osric.json, knowledge/pc_klein.json, scene.json, turns/T000228.json, world/clock.json, world/rumors.json, memory/episodic/S0009.md, campaign.json
   eventos: E000350
   conhecimento: npc_osric K1378 · pc_klein K1379
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

**Narração gravada:**

Klein levanta os dois doces pelo guardanapo, um em cada mão, e passa pelo menino na porta.

— Um pra você, um pra mim. — Ele examina os dois contra a luz cinza da janela e fica com o da esquerda. — O meu é maior.

O pajem hesita, pega o doce com as duas mãos como se fosse uma carta selada, e segue atrás dele pela escada de serviço. Osric fica no patamar, com a boca de quem tem uma objeção pronta e decidiu guardá-la para depois.

No pátio, o portão ainda está entreaberto do jeito que o menino deixou. A cidade alta acorda devagar lá em cima, e o Palácio de Prata é só um contorno claro contra o céu.

1. Ir pela rua dos curtumes, a mais curta, comendo o doce no caminho.
2. Perguntar ao pajem o nome dele e se o conde costuma acordar tão cedo.
3. Subir no telhado da casa vizinha e olhar a porta norte de longe com os Seis Olhos antes de chegar.
4. Dar a volta pelo mercado de peixe para chegar pelo lado que o conde não espera.
5. Andar devagar e deixar o pajem guiar, sem perguntar nada.
6. Outra ação (descreva)

### validate

```
✅ campanha válida
⚠️  [TIME_LABEL_CLOCK] a cena diz uma hora e o relógio outra ('dia 17' na cena, relógio no dia 18): avance o relógio com 'time' no turno que consumiu as horas (persistir antes de narrar) (scene.json)
⚠️  [REWARD_DUE] E000301 (feito B, há 3 dias e 34 turnos) sem recompensa do catálogo no rank: o mundo paga com algo que muda a ficha, não com eco (rules/rewards.json) (events)
```
