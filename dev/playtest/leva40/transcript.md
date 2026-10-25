# Simulação jogada da leva 40 (cópia da dante_silverhawk)

## 1. Errata dos turnos selados e 📌 da sucessão (turno meta.retcon)

> O jogador aprovou: o T000153 diz "meu herdeiro" para Hugo (Dante foi nomeado no dia 19, F0092); o T000157 diz "daqui a uma estação" (a rota é de 4 dias); o T000159 tem a decisão e o evento duplicados pelo lote reenviado, a primeira decisão com a cozinha inventada.

### validate antes (a cópia como o Grok a deixou)

```
✅ campanha válida
⚠️  [UNUSED_TRAIT] bênção/traço 'mestre_de_todas_as_artes' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'avaliacao' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'grimorio_da_alma' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coroa_de_letras' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'bolso_do_viajante' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'maos_abencoadas' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'blut_arterie' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coleta_mana_pura' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [PATRON_SILENT] patrono 'presente' sem aparecer há 14 turnos: o dial de presença é vinculante (SM XI-3, M4) (agent_state/npc_aden.json)
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 22 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

### antes: T000153

```
…em Dante. — A ti. Acima da casa? Acima do teu pai? Responde isso antes de abrir a pele do meu herdeiro, Dante. Porque, se a resposta for sim, eu quero ouvir com a tua boca.  Hugo não recolheu o braço…
```

### antes: T000157

```
…u com o queixo para Hugo. — A mãe dele vai chegar por carta daqui a dois dias, e em casa, daqui a uma estação, vai olhar para esse filho e saber que alguma coisa mudou. A Greta sempre sabe. O que eu …
```

### turn add do meta.retcon

```
✅ 6 pedaço(s) no T000160
   @k0 pc_dante «retira K1227»
   @k1 npc_hugo «retira K1228»
   @k2 npc_hugo «retira K1232»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Estalagem da Porta do Sul · 🕰️ Dia 19 da primavera de K450, noite · 📅 Chega a Edric, na Estalagem da Porta do Sul, a carta de Greta: que dê a Hugo lugar de honra diante do castelão, ao lado do pai, porque um filho humilhado em público é inimigo para sempre (dia 21 da primavera) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
```

### apply

```
✅ T000160 aplicado → revisão 156
   arquivos: agent_state/world.json, entities/characters/npc_edric.json, entities/characters/npc_hugo.json, events/S0005.json, knowledge/npc_hugo.json, knowledge/pc_dante.json, scene.json, turns/T000153.json, turns/T000157.json, turns/T000159.json, turns/T000160.json, memory/episodic/S0005.md, campaign.json
```

### depois: T000153

```
…em Dante. — A ti. Acima da casa? Acima do teu pai? Responde isso antes de abrir a pele do meu filho mais velho, Dante. Porque, se a resposta for sim, eu quero ouvir com a tua boca.  Hugo não recolheu o braço…
```

### depois: T000157

```
…u com o queixo para Hugo. — A mãe dele vai chegar por carta daqui a dois dias, e em casa, daqui a poucos dias, vai olhar para esse filho e saber que alguma coisa mudou. A Greta sempre sabe. O que eu …
```

### depois: T000159, amended

```
[
 {
  "turn": "T000160",
  "field": "npc_decisions[0].decision",
  "old": "quando a mãe o mandava comer na cozinha e Hugo fazia o que fazia",
  "new": "[decisão duplicada da seguinte pelo lote reenviado; a cozinha nunca foi fato]",
  "reason": "lote reenviado somou ao primeiro; a primeira versão inventou um fato",
  "seal_was": "907d8cf5664dff68236afdb1eb4fba779fa44daf03394ae7d861fe29dbbecee0"
 },
 {
  "turn": "T000160",
  "field": "events[0].summary",
  "old": "No quarto de Dante, a sós",
  "new": "[Duplicado do E000218 pelo lote reenviado: sem efeito.] No quarto de Dante, a sós",
  "reason": "lote reenviado somou ao primeiro",
  "seal_was": "b2161a74e27757d1dd2fc1f054e4edd1b31b40786737a83e9c8e4b0949498932"
 }
]
```

### validate depois (o selo novo confere: nenhum TURN_TAMPERED)

```
✅ campanha válida
⚠️  [UNUSED_TRAIT] bênção/traço 'mestre_de_todas_as_artes' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'avaliacao' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'grimorio_da_alma' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coroa_de_letras' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'bolso_do_viajante' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'maos_abencoadas' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'blut_arterie' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coleta_mana_pura' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [PATRON_SILENT] patrono 'presente' sem aparecer há 14 turnos: o dial de presença é vinculante (SM XI-3, M4) (agent_state/npc_aden.json)
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 22 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

## 2. O jogador responde ao Hugo (o menu em aberto do T000159)

> 1. — Sempre fui. E sempre soube. Não te quebrei porque você era meu irmão, mesmo quando esquecia disso.

### turn new: o 📌 e o 🫂 que o GM lê

```
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Estalagem da Porta do Sul · 🕰️ Dia 19 da primavera de K450, noite · 📅 Chega a Edric, na Estalagem da Porta do Sul, a carta de Greta: que dê a Hugo lugar de honra diante do castelão, ao lado do pai, porque um filho humilhado em público é inimigo para sempre (dia 21 da primavera) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
📌 Fixo de Hugo Silverhawk (npc_hugo), a narração nunca contradiz: não é o herdeiro: Dante foi nomeado no dia 19 (F0092)
📌 Fixo de Edric Silverhawk (npc_edric), a narração nunca contradiz: nomeou Dante herdeiro no dia 19, diante do castelão (F0092); Hugo é o filho mais velho, não o herdeiro
📌 Fixo de Aden, o Rei Sem Mãos (npc_aden), a narração nunca contradiz: sem mãos: mangas vazias; gesto só com mangas, cabeça, ombros e postura · olhos sempre fechados: segue a cena de olhos fechados
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Hugo Silverhawk (npc_hugo, 25 anos) · envergonhado, esperançoso · quer: Saber por que o irmão nunca revidou e agora lhe deu o sangue; Ficar ao lado do Rei · ⏳ sem prazo
   lembram juntos: Hugo interroga Bastien no marco e não arranca nada ('O senhor pode me matar aqui, senhor. Lá me matam devagar.'); Mila revista e, já de lant… — npc_hugo K0854 · npc_mila K0855 · npc_bastien K0856
```

### turn add, primeiro lote (o GM inventa o rio; passa só com aviso e fica gravado)

```
✅ 3 pedaço(s) no T000161
   @0 social «Dante responde que sempre foi e»
⏳ pendente (já estava no turno): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Estalagem da Porta do Sul · 🕰️ Dia 19 da primavera de K450, noite · 📅 Chega a Edric, na Estalagem da Porta do Sul, a carta de Greta: que dê a Hugo lugar de honra diante do castelão, ao lado do pai, porque um filho humilhado em público é inimigo para sempre (dia 21 da primavera) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
```

### turn add, o lote corrigido reenviado (o caso do T000159: a saída agora diz que somou)

```
✅ 3 pedaço(s) no T000161, somados ao que já estava (refazer: turn reset)
   @0 social «Dante responde que sempre foi e»
   @1 social «Dante responde que sempre foi e»
⏳ pendente (já estava no turno): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Estalagem da Porta do Sul · 🕰️ Dia 19 da primavera de K450, noite · 📅 Chega a Edric, na Estalagem da Porta do Sul, a carta de Greta: que dê a Hugo lugar de honra diante do castelão, ao lado do pai, porque um filho humilhado em público é inimigo para sempre (dia 21 da primavera) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
```

### turn reset

```
↩️  T000161 de volta ao começo (rolagens, feitiços e oráculo ficam)
```

### o turno depois do reset

```
{"turn": "T000161", "player_input": "1", "intent": {"type": "social.talk", "actor": "pc_dante", "targets": [], "summary": ""}, "events": [], "npc_decisions": [], "rolls": []}
```

### turn add depois do reset (lote inteiro, com a narração)

```
✅ 7 pedaço(s) no T000161
   @0 social «Dante responde que sempre foi e»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Estalagem da Porta do Sul · 🕰️ Dia 19 da primavera de K450, noite · 📅 Chega a Edric, na Estalagem da Porta do Sul, a carta de Greta: que dê a Hugo lugar de honra diante do castelão, ao lado do pai, porque um filho humilhado em público é inimigo para sempre (dia 21 da primavera) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### apply

```
✅ T000161 aplicado → revisão 157
   arquivos: agent_state/npc_hugo.json, agent_state/world.json, events/S0005.json, knowledge/npc_hugo.json, knowledge/pc_dante.json, scene.json, turns/T000161.json, memory/episodic/S0005.md, campaign.json
   eventos: E000219
   conhecimento: pc_dante K1233 · npc_hugo K1234
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

### o turno aplicado: um evento e uma decisão

```
{"events": 1, "npc_decisions": 1}
```

**Narração gravada:**

📍 Estalagem da Porta do Sul · 🕰️ Dia 19 da primavera de K450, noite · 📅 Chega a Edric, na Estalagem da Porta do Sul, a carta de Greta: que dê a Hugo lugar de honra diante do castelão, ao lado do pai, porque um filho humilhado em público é inimigo para sempre (dia 21 da primavera) · Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)

Dante não desviou os olhos.

— Sempre fui. E sempre soube. — A voz saiu baixa, sem peso nenhum, como quem diz que vai chover. — Não te quebrei porque você era meu irmão, mesmo quando esquecia disso.

Hugo ficou parado. A vela tremeu com o vento que entrava pela fresta da janela, e a sombra dele subiu e desceu na parede.

Pelo sangue não veio palavra. Veio primeiro um susto, depois uma coisa que afrouxou, como corda que alguém solta devagar.

Ele baixou a cabeça e riu sem som, um riso curto, de quem levou um golpe que esperava fazia anos e descobriu que não doía como pensava.

— Mesmo quando eu esquecia — repetiu. Passou o polegar pelo risco rosado do pulso. — Esqueci bastante.

Levantou-se, foi até a janela e ficou olhando a rua escura da Porta do Sul. Quando voltou a falar, foi de costas.

— O pai parte ao primeiro sino. — Uma pausa. — Antes disso, no pátio. Eu e você, de espada. Do jeito que eu queria te ver no chão. — Virou o rosto o bastante para Dante ver o canto da boca. — Só que dessa vez eu quero aprender.

1. — Amanhã, antes do sino, no pátio da estalagem. Traz a espada; o sangue a gente treina depois.
2. — Então começa agora: me conta o que a mãe sabe e o que ela só desconfia.
3. — Não me deve nada. Mas, se quer pagar, cuida do Otto e da Mila na estrada.
4. Ficar calado com ele mais um pouco e depois mandá-lo dormir: o pai parte ao primeiro sino.
5. — Me fala do primeiro dia em que você me viu treinar e achou que eu era fraco. Quero ouvir de você.
6. Outra ação (descreva)

### validate dante

```
✅ campanha válida
⚠️  [UNUSED_TRAIT] bênção/traço 'mestre_de_todas_as_artes' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'avaliacao' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'grimorio_da_alma' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coroa_de_letras' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'bolso_do_viajante' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'maos_abencoadas' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'blut_arterie' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coleta_mana_pura' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [PATRON_SILENT] patrono 'presente' sem aparecer há 15 turnos: o dial de presença é vinculante (SM XI-3, M4) (agent_state/npc_aden.json)
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 23 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```
