# Leva 44: simulação jogada (arco do GM, reagir não é escolher)

## 1. dante_silverhawk no T000164 (f002d30)

> O Daniel, no T000165: Ir até a arcada e abraçar a mãe ali, na sombra, longe dos degraus. Mãe como está? Demiurgus pode avançar até algo que me pare.

### turn new (o que o GM via antes de narrar)

```
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Solar Silverhawk · 🕰️ Dia 23 da primavera de K450, noite · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
🏠 Também aqui, fora da cena (Solar Silverhawk) (+1): gente com vida própria, não fila; quem entra traz o que quer
   Aden, o Rei Sem Mãos (npc_aden) · quer: Acompanhar o filho; Ver quem quer o filho medido
   O ancião mais velho (npc_anciao_velho) · quer: Que a casa sobreviva a Wishiru; Mandar a Edric o pacto antigo da estrada velha se servir
   Anselm (npc_anselm) · sem vida própria: grave o que quer (agent_state) antes de pôr em cena
   Bastien (npc_bastien) · quer: Sair de Wishiru vivo; Uma tranca por dentro
   Clara Goldhart (npc_clara) · quer: Saber os termos; Saber quem a casa esconde
   Edric Silverhawk (npc_edric) · quer: Gabinete à primeira hora com Dante, Hugo e a guia; Sustentar diante de Greta a meia-verdade
   Greta Silverhawk (npc_greta) · quer: Saber o que mudou em Hugo esta noite; Saber quem a casa esconde, no gabinete amanhã
   Hugo Silverhawk (npc_hugo) · quer: Agir normalmente diante da mãe; Vestir o branco
```

### A. turn add com o turno do Grok (50 min, para na Greta)

```
✅ 10 pedaço(s) no T000165
   @0 social «Na arcada do Solar, Dante abraça»
   @1 social «No quarto de Hugo, à noite,»
   @k0 pc_dante «Pelo sangue, senti a angústia de»
   o turno já passa no apply
⚠️  [NPC_NO_VECTOR] npc_decisions[0]: o que npc_greta fez fora de cena não tem caminho até o PC: testemunha além dele, alguém que fica sabendo (know), rumor ou agendado (Sylvester: só existe o que chega ao jogador)
⚠️  [SKIP_SHORT] o jogador pediu para avançar («pode avançar») e o turno andou 50 min: o pulo para só por decisão que só o PC toma e não espera, por perigo ou pelo que ele nomeou; iniciativa de NPC no meio vira evento da montagem (policies/narration.md §1-A)
```

### A. apply

```
✅ T000165 aplicado → revisão 161
   arquivos: agent_state/npc_greta.json, agent_state/npc_isolde.json, agent_state/world.json, events/S0005.json, knowledge/npc_greta.json, knowledge/npc_hugo.json, knowledge/npc_isolde.json, knowledge/pc_dante.json, scene.json, turns/T000165.json, world/clock.json, memory/episodic/S0005.md, campaign.json
   eventos: E000223, E000224
   conhecimento: pc_dante K1256, K1260 · npc_isolde K1257 · npc_greta K1258 · npc_hugo K1259
⚠️  [NPC_NO_VECTOR] npc_decisions[0]: o que npc_greta fez fora de cena não tem caminho até o PC: testemunha além dele, alguém que fica sabendo (know), rumor ou agendado (Sylvester: só existe o que chega ao jogador)
⚠️  [SKIP_SHORT] o jogador pediu para avançar («pode avançar») e o turno andou 50 min: o pulo para só por decisão que só o PC toma e não espera, por perigo ou pelo que ele nomeou; iniciativa de NPC no meio vira evento da montagem (policies/narration.md §1-A)
```

### B. check do Hugo contra a Intuição de Greta (no meio da montagem; quem age é o NPC)

```
🎲 CAR 1d20+5 = [13]+5 = 18 vs CD 16 → SUCESSO (margem +2) · limpo
⚙️ Enganação → CAR (rules/checks.json#skills) · CAR 12 → mod +1 (ficha npc_hugo) · ofício elite_mortal +4 (ficha npc_hugo; rules/checks.json#forms.social_vs_sheet) · CD 16 = passiva de quem resiste: npc_greta Intuição 16 (CON 14, treino elite_mortal +4) (rules/checks.json#forms)
📐 limpo: o que foi pedido, inteiro, sem sobra
📏 CAR 12: gente comum (rules/attributes.json: narrar a faixa, nunca abaixo)
```

### B. turn add (montagem até a alvorada, a iniciativa de Greta como evento)

```
✅ 13 pedaço(s) no T000165
   @0 social «Na arcada do Solar, Dante abraça»
   @1 social «No quarto de Hugo, à noite,»
   @k0 pc_dante «Pelo sangue, senti a angústia de»
   o turno já passa no apply
⚠️  [NPC_NO_VECTOR] npc_decisions[1]: o que npc_greta fez fora de cena não tem caminho até o PC: testemunha além dele, alguém que fica sabendo (know), rumor ou agendado (Sylvester: só existe o que chega ao jogador)
⚠️  [NPC_TIE_UNRECORDED] npc_hugo cita npc_edric, npc_greta na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op append relationships/npc_hugo edges '{"to": "npc_edric", "bond": 0-5, "attitude": "…", "wants": "…"}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem
```

### B. apply

```
✅ T000165 aplicado → revisão 161
   arquivos: agent_state/npc_greta.json, agent_state/npc_hugo.json, agent_state/npc_isolde.json, agent_state/world.json, events/S0005.json, knowledge/npc_greta.json, knowledge/npc_hugo.json, knowledge/npc_isolde.json, knowledge/pc_dante.json, scene.json, turns/T000165.json, world/clock.json, memory/episodic/S0005.md, campaign.json
   eventos: E000223, E000224
   conhecimento: pc_dante K1256, K1260 · npc_isolde K1257 · npc_greta K1258 · npc_hugo K1259
   ▶ pendente: Iniciativa vencida: npc_anciao_velho age fora de cena — lance: avança o próprio plano: Que a casa sobreviva a Wishiru (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Edric Silverhawk (npc_edric), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_edric) (depois: descoberta, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_clara age fora de cena — lance: mexe com Hugo Silverhawk (npc_hugo), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) — se contraria o que ele quer, o próximo: descobre o que não viu: E000167 «Hugo interroga Bastien no marco e não arranca nada ('O senhor pode me matar aqui, senhor. Lá me mata…» (motivo: E000167); grave como ele soube (depois: nada, avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_edric age fora de cena — lance: mexe com Hugo Silverhawk (npc_hugo), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) — se contraria o que ele quer, o próximo: descobre o que não viu: E000167 «Hugo interroga Bastien no marco e não arranca nada ('O senhor pode me matar aqui, senhor. Lá me mata…» (motivo: E000167); grave como ele soube (depois: procura_pc, nada, avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativas fora de cena que esperam o próximo tick (seguem vencidas, sem gravar nada): 9
⚠️  [NPC_NO_VECTOR] npc_decisions[1]: o que npc_greta fez fora de cena não tem caminho até o PC: testemunha além dele, alguém que fica sabendo (know), rumor ou agendado (Sylvester: só existe o que chega ao jogador)
⚠️  [NPC_TIE_UNRECORDED] npc_hugo cita npc_edric, npc_greta na ficha ou no que quer, sem relação gravada: grave o laço do ponto de vista dele (op append relationships/npc_hugo edges '{"to": "npc_edric", "bond": 0-5, "attitude": "…", "wants": "…"}'), para o contato e a situação dramática da iniciativa e o bloco 🫂 o enxergarem
```

### B. A narração que o jogador lê

📍 Solar Silverhawk · 🕰️ Dia 23 da primavera de K450, noite · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)

Dante atravessou o pátio sem pressa e entrou na sombra da arcada, onde a luz das tochas não chegava. Abraçou a mãe ali, longe dos degraus.

Isolde batia-lhe no peito. Ficou um instante com o rosto encostado nos botões de prata do casaco branco, as duas mãos nas costas dele, conferindo o filho osso por osso.

— Mãe, como está?

— Agora, bem. — O riso saiu meio choro. — Antes, mal dormi. — Olhou para a porta por onde Hugo tinha entrado, e a voz baixou. — Teu irmão desceu do cavalo de um jeito diferente. Não te pergunto nada. Só vi.

Beijou-lhe os dedos e foi para a ala de trás sem olhar para trás.

A casa se apagou janela por janela. Na ala de Hugo ficou uma luz debaixo da porta e duas vozes baixas: Greta perguntando coisas pequenas, a estrada, a comida, o casaco branco que ele mandou costurar, e olhando as mãos do filho, o pulso.

🎲 CAR 1d20+5 = [13]+5 = 18 vs CD 16 → SUCESSO (margem +2) · limpo
⚙️ Enganação → CAR (rules/checks.json#skills) · CAR 12 → mod +1 (ficha npc_hugo) · ofício elite_mortal +4 (ficha npc_hugo; rules/checks.json#forms.social_vs_sheet) · CD 16 = passiva de quem resiste: npc_greta Intuição 16 (CON 14, treino elite_mortal +4) (rules/checks.json#forms)

Hugo respondeu a tudo do jeito que um filho responde à mãe, sem pressa, e não deixou escapar nada. Greta foi embora com as perguntas que trouxe.

Pelo sangue, a angústia de Hugo chegou ao quarto de Dante já deitado: não era medo, era o aperto de quem guarda alguma coisa da mãe. Ficou um tempo e foi baixando. Perto da meia-noite a luz debaixo da porta se apagou, e o irmão dormiu.

A madrugada passou sem nada que pedisse o Rei. Antes do sol, a casa acordou pelo barulho de sempre: a lenha estalando na cozinha, a bomba do poço, os cavalos batendo casco na baia. Lá embaixo, o gabinete de Edric abre à primeira hora, como o pai marcou, com Hugo e a guia.

1. Pelo sangue, perguntar a Hugo como foi a noite, antes de descer
2. Descer direto ao gabinete do pai, à primeira hora, com a guia
3. Passar na cozinha e ver Bastien com Otto antes de qualquer conversa
4. Procurar Greta antes do gabinete e dizer a ela, de frente, o que pode ser dito
5. Sair a cavalo até a ponte de Vila Alva ao nascer do sol, deixando Bastien com Otto e o gabinete para a volta
6. Outra ação (descreva)

## 2. O turn new onde o replay acha 🏠 e 🚪

### turn new do T000193 (2c483f7, depois do T000192): o 🏠

```
🏠 Teto de iniciativa: 8 dos últimos 10 turnos de jogo com iniciativa de NPC (o piso é 1 a cada 3): a casa empurra mais que o mundo. Iniciativa nova em cena só de quem tem prazo que vence agora; o resto espera ou vira montagem, e o menu traz uma saída. Responder ao que um NPC trouxe não é escolher o arco (gm_conduct.md §3; rules/social.json#initiative_ceiling)
```

### turn new do T000200 (96362f3, depois do T000199): o 🚪

```
🚪 30 turnos de jogo seguidos em Solar Silverhawk: o menu traz uma saída (outro lugar, pular até o próximo compromisso, um fio parado), dizendo o que espera o PC e o que anda sem ele; ficar é escolha do jogador quando havia saída (rules/narration.json#long_stay)
```

## 3. dante_silverhawk hoje (b0ff936, T000208)

### validate: o THREAD_STALE do lacre verde, com o fio inferido (antes: cego)

```
✅ campanha válida
⚠️  [THREAD_STALE] fio thread_lacre_verde: 8 cenas do fio seguidas sem mudança no quadro; a próxima cena do fio entrega a próxima revelação por outro caminho, com custo (o mundo age), nunca a verdade inteira (checks.json#mystery.dead_scenes) (threads.json)
```

## 4. klein_caelwyn hoje (T000226, cópia do disco vivo)

### turn new: nem 🏠 nem 🚪

```
(nenhum)
```
