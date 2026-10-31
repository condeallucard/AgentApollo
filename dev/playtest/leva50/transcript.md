# Leva 50: simulação jogada (os [DEV] do Grok, dante T000239–T000284)

Cópia da dante do `origin/mestre-grokbot` em `e013e22` (T000284, meio-dia do dia 56, macieiras do rio).

## 1. Retomada (as linhas novas do recap)

```
⚠️ MENU EM ABERTO do T000284 · último turno aplicado T000284 (servir igual, sem re-narrar; a escolha do jogador abre o turn new seguinte):
⏳ sessão S0005 aberta há 190 turnos de jogo (teto 50, config.session_long_turns): session review, feche as memórias vencidas (memory.resolve_persistent) e proponha /salvar ao jogador no OOC; fechar é decisão dele
```

## 2. T000285: a opção 1

`turn new --option 1` (linhas do topo e a da sessão):

```
📝 T000285 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva50\campaigns\dante_silverhawk\turns\T000285.json
```

`player_input` gravado: «Opção 1: Dizer: "— Você é bonita, Mila. Agora ninguém mais vai dizer que não."»

Lote sem `--importance`:

```
❌ [EVENT_IMPORTANCE] linha 1 (event social 'Debaixo das macieiras, Dante diz a Mila que ela é bonita e que …): event sem --importance 1–10 (None): 1–3 cor local · 4–6 relevante para um fio · 7–8 define arcos · 9–10 muda a campanha; 6+ entra na crônica (gm/memory.md); nada gravado
```

Lote que estoura o dinheiro (recusa de estado; antes vinham junto os 10 avisos crônicos da dante):

```
❌ lote recusado; nada gravado no T000285
❌ [MONEY_NEGATIVE] linha 2 (op inc pc_dante money.copper -9999999 --reason teste): dinheiro negativo (entities/characters/pc_dante.json)
```

Lote certo e apply:

```
✅ 5 pedaço(s) no T000285
🧭 Cabeçalho: 📍 Vila Alva · 🕰️ Dia 56 da primavera de K450, meio-dia · 📅 Mila encomenda às costureiras do Solar casaco de lã fina e corta o cabelo na vila, com o ouro de Dante; couro novo na bainha da espada (amanhã, manhã)
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
✅ T000285 aplicado → revisão 281
   arquivos: agent_state/npc_aden.json, agent_state/npc_mila.json, agent_state/world.json, events/S0005.json, knowledge/npc_mila.json, knowledge/pc_dante.json, scene.json, turns/T000285.json, world/clock.json, memory/chronicle.md, memory/episodic/S0005.md, campaign.json
   eventos: E000423
   conhecimento: npc_mila K2218 · pc_dante K2219
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
```

A cena depois do apply (o GM não gravou `last_image` nem `time_label`):

- `time_label`: "meio-dia do dia 56"
- `situation`: "Meio-dia do dia 56, debaixo das macieiras do rio em Vila Alva: Dante apagou com a cura a cicatriz da sobrancelha de Mila; ela agradeceu e encostou a testa no ombro dele, a espada no colo"
- `last_image`: "Mila pega a espada do colo, deita a lâmina na grama entre os dois e fica. Não diz que precisa voltar. A sombra das macieiras anda mais um palmo na direção da água."
- `recent` (a última): "Dante diz a Mila que ela é bonita"

### A narração

*Macieiras do rio, Vila Alva · primavera de K450, dia 56 · meio-dia*

O rio leva uma pétala branca até a pedra e a deixa ali, girando.

Dante não tira o ombro de onde ela encostou a testa. Fala baixo, perto do cabelo dela.

— Você é bonita, Mila. Agora ninguém mais vai dizer que não.

Ela levanta a cabeça devagar. O vermelho, que tinha voltado ao rosto, sobe até as orelhas. Abre a boca para responder, fecha, e ri pelo nariz, sem graça nenhuma.

— Ninguém dizia — resmunga. — Diziam pelas costas. É diferente.

Passa o polegar outra vez na sobrancelha, como quem confere uma moeda nova, e não acha a marca.

— Pelas costas também acabou — ela diz, mais para o rio do que para ele. — Se a costureira de Vila Alva perguntar, eu digo que foi o senhor. E ela vai contar para a vila inteira antes do jantar.

Debaixo da macieira mais velha, Aden está sentado numa raiz alta, de olhos fechados, o manto branco espalhado na grama. A voz vem dali, em três batidas.

*Ela acredita. Ainda não em si. Em você.*

Mila pega a espada do colo, deita a lâmina na grama entre os dois e fica. Não diz que precisa voltar. A sombra das macieiras anda mais um palmo na direção da água.

— Fica mais um pouco, meu senhor — ela pede, sem olhar. — Só até a sombra chegar na pedra.

## 3. T000286: o salto até a partida (opção 5)

```
📝 T000286 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva50\campaigns\dante_silverhawk\turns\T000286.json
✅ 7 pedaço(s) no T000286
⚠️  [TRAINING_ROUTINE] a rotina de treino somou: npc_bastien barreira +6 h; npc_bram terra +6 h; npc_hugo espada +6 h, barreira +6 h; npc_ilse barreira +6 h; npc_mila barreira +6 h, espada +6 h; npc_otto vento +6 h; pc_dante espada +6 h, terra +6 h, vento +6 h, barreira +6 h; quem não treinou pausa no mesmo turno (op set <id> training.<arte>.routine 0) — rules/progression.json#training_clock.routine
⚠️  [SKIP_FLOWS] o turno andou 2 dia(s) e não tocou: trajetória de npc_aden, npc_edric, npc_hugo, npc_isolde, npc_leon, npc_mila, npc_otto; finanças do PC (renda − custo de vida, money.copper); fama e rumor — o skip processa todos os fluxos (gm/time_and_world.md, Time skip); o que de fato não mudou, diga na prosa
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [SCENE_LOCATION_MISMATCH] pc_dante está em cena em loc_solar_silverhawk, e a ficha diz loc_vila_alva: mova a ficha no turno que o leva, op set pc_dante location loc_solar_silverhawk (o PC que viaja: travel), ou tire-o de scene.present (achado klein_caelwyn T000127) (scene.json)
⚠️  [TRAINING_WEEK_DUE] treino (cena, --training ou rotina) que já soma semana desde o último engine train: npc_bastien barreira 24 h → engine train --actor npc_bastien --art barreira --weeks 1; npc_bram terra 23 h → engine train --actor npc_bram --art terra --weeks 1; npc_hugo espada 25 h → engine train --actor npc_hugo --art espada --weeks 1; npc_ilse barreira 24 h → engine train --actor npc_ilse --art barreira --weeks 1; npc_mila espada 25 h → engine train --actor npc_mila --art espada --weeks 1; pc_dante espada 25 h → engine train --actor pc_dante --art espada --weeks 1; pc_dante vento 25 h → engine train --actor pc_dante --art vento --weeks 1; pc_dante barreira 25 h → engine train --actor pc_dante --art barreira --weeks 1 (rules/progression.json#training_clock)
```

## 4. O saber da Mila filtrado

Sem filtro: 212 linhas. Com `--about cicatriz --last 3`:

```
K2204 [witnessed · npc_mila] Dante dá a Mila uma moeda de ouro de Asura (2000 cobres) para que ela se arrume, seja a Quincy mais bela de todas e ande arrumada sempre; Mila resiste rindo (guarda não se enfeita), aceita, diz que vai às costureiras do Solar por casaco de lã fina, cortar o cabelo na vila, e põe couro novo na bainha da espada; toca a cicatriz da sobrancelha e diz que essa o dinheiro não tira
K2214 [witnessed · npc_mila] Debaixo das macieiras do rio, Dante passa o dedo na cicatriz da sobrancelha esquerda de Mila e oferece apagá-la com a luz, se ela quiser; Mila reconhece a luz da Noite das Flechas, diz que achava que a noite iria junto com a marca, que guarda a noite no peito e não precisa dela na cara, e pede que ele tire
K2217 [witnessed · npc_mila] Dante canta a cura em voz baixa e corre uma luz azul-branca na ponta do dedo pela cicatriz de Mila: a pele se refaz lisa e a sobrancelha esquerda volta inteira; a marca da fera some; Mila confere, diz que não repuxa mais, ri que agora não tem desculpa para não se arrumar e agradece
```

## 5. O que a simulação pegou

- **Defeito meu, corrigido antes de entregar:** a primeira `last_image` automática pegou a última fala da Mila («— Fica mais um pouco, meu senhor…»): o filtro de fala deixava passar o parágrafo com fala e narração. Agora é o último parágrafo que não abre com travessão nem aspas; nos 16 últimos turnos da dante, todos dão uma imagem do lugar.
- **O rótulo de hora** saiu de «manhã do dia 56» (às 12:15, passava pela folga) para «meio-dia do dia 56» assim que o relógio andou; a `situation` que o Grok tinha gravado já abria com «Meio-dia» e ficou.
- **A recusa de estado** mostra só o erro do lote: os 10 avisos crônicos da dante (UNUSED_TRAIT ×8, CASUAL_FEATS_MISSING, FEW_THREADS) ficam no `validate`.
- **O ⏳ da sessão** sai sempre no recap e, no `turn new`, no 1º turno acima do teto e de 10 em 10 (a dante está no 190º: este `turn new` não o mostrou, o recap sim).
- **SKIP_FLOWS** nomeia as 7 trajetórias da dante; o skip da simulação também deixou o PC com a ficha em Vila Alva (SCENE_LOCATION_MISMATCH, aviso que já existia: no jogo, o salto com mudança de lugar vai pela peça `travel`).
