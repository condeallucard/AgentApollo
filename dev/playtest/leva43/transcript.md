# Leva 43: simulação jogada

## 1. klein_caelwyn no T000226 (cópia do disco vivo)

### retomar: o cursor da klein é de 22/10 e diz 'abrir a S0009'; a S0009 já tem quatro turnos

```
cursores de retomada (o mais recente primeiro):
- JOGO · klein_caelwyn · 2026-10-22 20:39 UTC · campaigns/klein_caelwyn/RETOMAR.md
  próximo passo: Abrir a sessão S0009 (python3 -m engine session open klein_caelwyn) e continuar em JOGO: dia 17 da primavera de K450, entardecer, pátio da casa Valdric; Klein sozinho depois da aula com Mirabel, de faixa; servir o menu em aberto de scene.json igual, com o cabeçalho e um parágrafo de 'anteriormente' (memory/sessions/S0008.md). Narrar com densidade plena pelo policies/narration.md (o jogador pediu: nada de prosa no piso). Klein luta como Gojo. Ativos esta noite: o passo de vazio de Apeiron (vantagem no próximo teste de furtividade). Pendências: revista da guarda das portas no dia 18 de manhã (SCH, Ulrich); caravana de sal (B, até o dia 21); recompensa devida do feito E000301; bilhete de Ithriel na guilda; pedido de Bertram por Thomas; doces de Seraphine na ceia; treino solitário de Mirabel no dia 22. Nunca citar ID na prosa.
  ⚠️ o T000226 foi aplicado depois deste cursor: a cena e o menu vêm do recap, não do próximo passo (o /salvar regrava o cursor)
```

Menu em aberto:

1. Pegar um doce de mel do prato e ir com o pajem agora: "Vamos. Você come no caminho? Não? Então eu como os dois."
2. Ao pajem: "Diz ao conde que eu chego antes da troca. Vai na frente, eu te alcanço." E descer pelo telhado, sem ser visto pela casa.
3. Ao pajem, sem pressa, sentando na cama: "A mesma coisa da porta leste, é? Quantos guardas a porta norte tem?"
4. Antes de sair, deixar um bilhete para Seraphine ao lado do prato e só então ir ao palácio.
5. Mandar dizer a Ulrich que vai depois do desjejum com a família, e descer para a mesa.

> O jogador escolhe **5**.

### turn new: o 📇 traz o conde, que está no palácio (o 🫂 é de quem está no quarto; o 🏠, de quem está no solar)

```
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Apeiron, o Ilimitado (npc_apeiron) · divertido · quer: Ver o que Klein faz com a noite livre; Ver o que Milis faz quando o termômetro não voltar · ⏳ sem prazo
      lembra: K1044 No escritório de Gerhardt, com Thomas, Walter e Hans: Hans conta o saco de 7 ouros no feno levado à forja de Ossian; Walter, com a licença d… · K1350 No pátio Valdric, o herdeiro encerra a aula dizendo que não é professor, só intrometido; Mirabel diz que ninguém tinha mostrado e deixado el…
   Osric (npc_osric, 63 anos) · humor não gravado · quer: nada gravado
      lembra: K0719 No jantar, Aurel convoca o conselho da Casa Caelwyn para o dia 9 de manhã, pelo pedido do herdeiro com testemunha; Gerhardt aceita · K0087 Klein espera esparramado com pão doce; Seraphine manda Mirabel entrar, ouve o pedido de falar a sós e leva Liese e Margit
🏠 Também aqui, fora da cena (Solar Caelwyn em Ars) (+1): gente com vida própria, não fila; quem entra traz o que quer
   Aurel Caelwyn (npc_aurel) · quer: Presidir o conselho do dia 9; Ser testemunha do filho
   Bertram Caelwyn (npc_bertram) · quer: Votar com Gerhardt; Ver o herdeiro tecer de perto
   Jost Ammer (npc_jost_ammer) · sem vida própria: grave o que quer (agent_state) antes de pôr em cena
   Liese Caelwyn (npc_liese) · quer: Aprender a seguir o passo do irmão; Cobrar a promessa quando o lugar for para ela
   Margit (npc_margit) · quer: Ver o menino de botas engraxadas na corte, já que a gola perdeu
   Odília Caelwyn (npc_odilia) · quer: Equilibrar o tesouro; Uma pena que feche no livro
   Seraphine Caelwyn (npc_seraphine) · quer: Que o filho coma os doces de manhã; Deixar o filho dormir
   Sir Thomas Ellerin (npc_thomas) · quer: Devolver o livro-caixa de K439 antes de Odília acordar; Levar o pedido do herdeiro ao conselho do dia 9
📇 Citados pelo jogador, fora da cena (onde estão, o que querem e lembram do PC; o resto no knows <id>):
   Conde Ulrich Varn (npc_ulrich) · em Palácio de Prata · quer: Revistar a porta norte com o Guardião antes da troca, começando por Karl; Trocar a guarda das outras portas em silêncio
      lembra do PC: K1332 No gabinete, o Guardião devolve a escolha à rainha: 'sou só um guardião, e eu guardei'; Ariel guarda o disco de Milis na gaveta como trunfo,…
```

### turn add (o lote do GM)

```
✅ 9 pedaço(s) no T000227
   @0 social «Klein manda o pajem dizer ao»
   SCH0020 → hoje, manhã «O pajem chega ao Palácio de»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Seraphine Caelwyn (npc_seraphine, 39 anos) · terna · quer: Que o filho coma os doces de manhã; Deixar o filho dormir · ⏳ sem prazo
      lembra: K1062 Na sala pequena, antes do conselho, Thomas conta a Aurel e Seraphine as duas tentativas e a confissão; Seraphine entende que o homem do berç… · K1236 No café, Aurel dá ao filho três pratas pelo conselho que condenou Gerhardt
⚠️  [NPC_NO_TOPICS] npc_seraphine está em cena com profile.unique e sem 2–3 profile.topics (assuntos que a pessoa puxa sozinha: ofício, opinião, preocupação; policies/gm_conduct.md, 'Marca, não bordão') (scene.json)
```

### apply

```
✅ T000227 aplicado → revisão 222
   arquivos: agent_state/world.json, events/S0009.json, knowledge/npc_osric.json, knowledge/pc_klein.json, scene.json, turns/T000227.json, world/clock.json, memory/episodic/S0009.md, campaign.json
   eventos: E000349, E000350
   conhecimento: npc_osric K1376 · pc_klein K1377
   📅 agendado: O pajem chega ao Palácio de Prata com o recado do Guardião: ele vai à porta norte depois do desjejum
⚠️  [NPC_NO_TOPICS] npc_seraphine está em cena com profile.unique e sem 2–3 profile.topics (assuntos que a pessoa puxa sozinha: ofício, opinião, preocupação; policies/gm_conduct.md, 'Marca, não bordão') (scene.json)
```

### A narração que o jogador lê

📍 Solar Caelwyn em Ars · 🕰️ Dia 18 da primavera de K450, alvorada

O pajem ainda tinha orvalho no cabelo quando Klein sentou na beira da cama e esticou os braços até as costas estalarem.

— Diz ao conde que eu vou depois do desjejum — falou, e bocejou no meio da frase. — Com a família. Ele entende.

O menino abriu a boca, fechou, e olhou para Osric como quem pede socorro a um adulto de verdade. Osric não deu socorro nenhum: segurou a porta aberta e esperou. O pajem fez a reverência curta de quem tem cavalo amarrado lá embaixo e desceu a escada de dois em dois degraus, com o recado na boca e a cara de quem já sabe que o conde não vai gostar.

Klein tirou o guardanapo de linho de cima do prato. Pegou um doce de mel, olhou para o outro, pegou o outro também. A faixa preta ficou onde estava, sobre os olhos; para achar a escada ele não precisava dela, e o Infinito, ligado como sempre, deixou um palmo de nada entre o ombro dele e o batente quando passou.

No salão de baixo havia cheiro de pão quente e do sebo das velas da madrugada. Seraphine estava à mesa, de xale, com as duas mãos em volta de uma caneca. Ergueu os olhos para os dois doces na mão dele antes de erguê-los para o rosto.

Apeiron, em algum lugar atrás do pensamento dele, não disse nada. O silêncio tinha o peso de uma sobrancelha erguida.

1. Sentar ao lado de Seraphine e estender o segundo doce: "Você fez dois. Achei que um era seu."
2. Comer de pé, depressa, e perguntar a Osric quanto o pajem leva até o palácio
3. Perguntar baixo a Seraphine se o conde costuma mandar buscar alguém antes do sol
4. Esperar o resto da casa descer e só então contar, leve, que o conde chamou
5. Terminar o doce e sair pelos fundos rumo à porta norte antes do fim do desjejum
6. Outra ação (descreva)

### retomar depois do apply (o cursor segue velho até o /salvar regravá-lo)

```
- JOGO · klein_caelwyn · 2026-10-22 20:39 UTC · campaigns/klein_caelwyn/RETOMAR.md
  próximo passo: Abrir a sessão S0009 (python3 -m engine session open klein_caelwyn) e continuar em JOGO: dia 17 da primavera de K450, entardecer, pátio da casa Valdric; Klein sozinho depois da aula com Mirabel, de faixa; servir o menu em aberto de scene.json igual, com o cabeçalho e um parágrafo de 'anteriormente' (memory/sessions/S0008.md). Narrar com densidade plena pelo policies/narration.md (o jogador pediu: nada de prosa no piso). Klein luta como Gojo. Ativos esta noite: o passo de vazio de Apeiron (vantagem no próximo teste de furtividade). Pendências: revista da guarda das portas no dia 18 de manhã (SCH, Ulrich); caravana de sal (B, até o dia 21); recompensa devida do feito E000301; bilhete de Ithriel na guilda; pedido de Bertram por Thomas; doces de Seraphine na ceia; treino solitário de Mirabel no dia 22. Nunca citar ID na prosa.
  ⚠️ o T000227 foi aplicado depois deste cursor: a cena e o menu vêm do recap, não do próximo passo (o /salvar regrava o cursor)
```

### /salvar regrava o cursor: o aviso some

```
- JOGO · klein_caelwyn · 2026-10-27 04:42 UTC · campaigns/klein_caelwyn/RETOMAR.md
  próximo passo: Desjejum no salão, dia 18; servir o menu em aberto
```

## 2. dante_silverhawk no T000200 (5be88d1): o retcon do T000201 refeito como o Grok o gravou

### turn add do retcon (só a errata do T000156 e do T000200, como no T000201)

```
✅ 3 pedaço(s) no T000201
   o turno já passa no apply
⚠️  [AMEND_KNOWLEDGE] event_amend[1]: o saber nascido em T000200 ainda diz o que a errata tirou: K1539 npc_greta «frio»; se é o mesmo erro, retire (set knowledge_changes '{"holder": "…", "retract": "K…", "reason": "retcon:<motivo>"}' --append) e grave o certo com know
⚠️  [AMEND_KNOWLEDGE] event_amend[2]: o saber nascido em T000156 ainda diz o que a errata tirou: K1214 npc_hugo «frio»; se é o mesmo erro, retire (set knowledge_changes '{"holder": "…", "retract": "K…", "reason": "retcon:<motivo>"}' --append) e grave o certo com know
```

### apply: o AMEND_KNOWLEDGE aponta os saberes que seguiram 'frio'

```
✅ T000201 aplicado → revisão 197
   arquivos: agent_state/world.json, events/S0005.json, scene.json, turns/T000156.json, turns/T000200.json, turns/T000201.json, memory/episodic/S0005.md, campaign.json
⚠️  [AMEND_KNOWLEDGE] event_amend[1]: o saber nascido em T000200 ainda diz o que a errata tirou: K1539 npc_greta «frio»; se é o mesmo erro, retire (set knowledge_changes '{"holder": "…", "retract": "K…", "reason": "retcon:<motivo>"}' --append) e grave o certo com know
⚠️  [AMEND_KNOWLEDGE] event_amend[2]: o saber nascido em T000156 ainda diz o que a errata tirou: K1214 npc_hugo «frio»; se é o mesmo erro, retire (set knowledge_changes '{"holder": "…", "retract": "K…", "reason": "retcon:<motivo>"}' --append) e grave o certo com know
```

## 3. dante_silverhawk no T000204 (85bac91): o T000205 de novo, e o retcon do recado da leva 43

> O Daniel, no T000205: Ouvir sem responder e perguntar o que mestre Ansgar quer com esse escrivão. Usar o CAR para fazê-lo contar por que Ansgar tem medo

### check do CAR 24 contra o criado sem ficha (antes: CHECK_UNASKED, sem 📐 nem ✨)

```
🎲 CAR: sem rolagem — SUCESSO AUTOMÁTICO (escala) vs CD 9 · escala (3 faixas acima)
⚙️ Persuasão → CAR (rules/checks.json#skills) · CAR 20 +4 distribuicao_da_alma → mod +7 (ficha pc_dante) · ofício elite_mortal +4 (ficha pc_dante; rules/checks.json#forms.social_vs_sheet) · CD 9 = passiva de quem resiste: comum 9 (rules/checks.json#forms) · faixa: CAR 24 (sobre-humano (herói de era)) vs tarefa 'gente comum' → 3 faixas acima: feito casual, sem dado (SM §6; rules/attributes.json#task_bands)
📐 escala: muda a CATEGORIA: o que era um vira vários, o golpe vira o fim da troca, a noite de treino vira a semana
✨ feito casual da ficha: Quando entra no salão, a conversa abaixa meio tom e ninguém sabe dizer por quê · As criadas erram o passo ao servi-lo, e os cavaleiros endireitam as costas sem perceber · Uma palavra baixa dele acalma um cavalo em pânico ou uma multidão assustada
📏 CAR 24: sobre-humano (herói de era) — a escala de feitos assume; lenda ambulante (rules/attributes.json: narrar a faixa, nunca abaixo)
```

### o T000204 de novo: Percepção do CON 24 com CD 12 à mão (antes rolou 26)

```
❌ [DC_HAND_CASUAL] CON 24 pode fazer isto sem esforço (feito casual, SM §6), e a CD à mão não diz a faixa da tarefa: --dc mundo:<rank> (ninguém resiste), social:<categoria>, vs:<quem> ou passive:<quem>:<ATR> (rules/attributes.json#task_bands)
```

### turn add do retcon do recado

```
✅ 7 pedaço(s) no T000206
   @k0 npc_greta «retira K1539»
   @k1 npc_hugo «retira K1214»
   @k2 pc_dante «retira K1227»
   @k3 npc_hugo «retira K1228»
   @k4 npc_hugo «Recebi o sangue do Rei: sinto»
   o turno já passa no apply
```

### apply

```
✅ T000206 aplicado → revisão 201
   arquivos: agent_state/world.json, events/S0005.json, knowledge/npc_greta.json, knowledge/npc_hugo.json, knowledge/pc_dante.json, scene.json, turns/T000206.json, memory/episodic/S0005.md, campaign.json
   conhecimento: npc_hugo K1570
```

### validate

```
✅ campanha válida
```

### knows npc_hugo: o K1214 e o K1228 saíram

```
K0693 [witnessed · npc_hugo] Ao amanhecer do dia 8 a coluna sai do solar: Hugo à frente no comando, Dante ao lado, Mila atrás de Dante, quatro guardas da estrada em dupla, Otto com a mula; ninguém de Wishiru. Na estrada Hugo mostra a bifurcação por onde o mercador vinha; no Bosque Cinzento, no ponto da lama seca onde o rastro sumia a oeste, Hugo para a coluna, os guardas se espalham em dupla, desce do cavalo e espera o irmão
K1230 [witnessed · npc_hugo] No quarto de Dante, a sós, Dante convida Hugo a perguntar em voz alta; Hugo pergunta se Dante sempre foi isso no Solar, quando Hugo o provocava e queria humilhá-lo, e por que nunca o quebrou e agora lhe deu o sangue
K1570 [witnessed · npc_hugo] Recebi o sangue do Rei: sinto o ar cheio de partículas que me respondem e sinto o Rei dentro de mim como um astro, uma estrela imensa e contida; a lealdade não se revoga; sou do Império da Luz
```
