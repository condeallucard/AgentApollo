
```text
$ engine turn new <c> --input Acendo a lareira apagada com uma chama na palma, sem dizer nada --type magic.cast
📝 T000217 criado: <scratchpad>\sb\depois\dante\turns\T000217.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   FOR 30 (+6 Touki pleno) · AGI 30 (+6 Touki pleno) · VIT 30 (+6 Touki pleno) · INT 30 · CON 30 (+4 todo_poderoso) · CAR 30 (+4 distribuicao_da_alma) → monstro vivo (nível das Sete Potências): a escala de feitos assume; lenda ambulante
   deslocamento: além da escala: narrar como fenômeno (AGI 30, +2 faixa por Passo Hirenkyaku)
   a sério: imperial (barreira, terra, espada) → escala de região: exército nacional varrido, vale remodelado · rei (fogo, vento, agua, cura, golpe_divino, invocacao, desintoxicacao) → escala de cidade: decide um cerco, o distrito some
   estilo de luta (do jogador; o menu respeita): Não carrega arma. A Espada Larga de Reishi nasce na mão quando ele quer. A outra mão fica livre: apara com a palma em Blut Vene, prende, ou aponta o indicador e dispara. Blut Vene sempre ligado, Vislumbre sempre aberto. Some no Hirenkyaku e reaparece às costas. Não tem pressa: espera o inimigo chegar ao futuro onde o golpe já está
   barreira sempre ligada — Blut Vene (barreira imperial): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192); cobre o aliado que escolher no local: attack --target <aliado> --cupula pc_dante, sem reação
🌌 Régua do patrono Aden, o Rei das Almas (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Alma de Yhwach (Bleach): majestade calma; voz grave e baixa; frases curtas, solenes e de duplo sentido; nunca se apressa nem levanta a voz; fala do futuro como de algo já visto; generoso como rei que dá. Livre para divergir do Yhwach do cânone: a voz é dele, as escolhas são do jogador — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
📌 Fixo de Aden, o Rei das Almas (npc_aden), a narração nunca contradiz: só a mão direita: a manga esquerda vazia · olhos sempre fechados: segue a cena de olhos fechados
📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): TR0001 Gerard e Pernida são companheiros de Dante, sem envolvimento romântico com ele. · TR0002 Adesão Quincy por concessão de Dante requer adulto,consentimento e lealdade extrema… · TR0003 Transposição Bleach da campanha
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; a decisão movida por uma linha da stance leva --stance <chave>; agents/npc.md):
   Ilka (npc_ilka_taverna, 30 anos) · agitada, fingindo que não · quer: fazer o moço de branco voltar amanhã · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: intenções da última decisão (hoje)
      com o PC: quer o PC · admira quem paga a conta sem contar as moedas · não suporta homem que se gaba do que fez · procura servir a mesa dele ela mesma e cobrar menos do que deve, para ele voltar · evita dizer qualquer coisa com o salão olhando · oferece o quarto de cima de graça, se ele pernoitar
      voz: Frases curtas, gritadas por cima do salão
   Saphra (npc_saphra_taverna, 139 anos, aparenta ~28) · curiosa, desconfiada · quer: descobrir de onde ele vem antes de tocar para ele · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: intenções da última decisão (hoje)
      com o PC: nota o PC · admira música bem tocada · teme magia que ela não entende
      voz: Fala baixo e escolhe a palavra, com sotaque do norte
   Bruna (npc_bruna_taverna, 25 anos) · ganhando, barulhenta · quer: tirar mais uma rodada dos barqueiros · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: intenções da última decisão (hoje)
      com o PC: nota o PC · admira quem não tem medo de água funda · não suporta quem trata bestial como bicho
      voz: Voz rouca, ri alto, chama todo mundo de 'remador'
🏠 Também aqui, fora da cena (Taverna do Remo Quebrado, na Ponte Velha de Ars): gente com vida própria, não fila; quem entra traz o que quer
   Lene (npc_lene_elfa) · sem vida própria: grave o que quer (agent_state) antes de pôr em cena
   Wanda (npc_wanda_ana) · quer: Esperar o do céu voltar para o barril
```

```text
$ engine cast <c> --caster pc_dante --discipline fogo --forma uma chama do tamanho de uma noz na palma, que ele encosta na lenha --escala F --silent --turn T000217
❌ [BAD_RANK] rank desconhecido: F
```

```text
$ engine cast <c> --caster pc_dante --discipline fogo --forma uma chama do tamanho de uma noz na palma, que ele encosta na lenha --escala iniciante --silent --turn T000217
✨ uma chama do tamanho de uma noz na palma, que ele encosta na lenha · fogo iniciante · silenciosa → custo 5 mana (4000→3995) · rank efetivo iniciante · dano 1d8
⚙️ fogo=rei (ficha pc_dante) · custo 5 (rules/ranks.json#mana_cost[iniciante]) × sobrecarga 1 = 5 · efeito: sobrecarga efetiva ×1 → rank efetivo iniciante, potência ×1.0 (rules/magic.json); escala pelo rank da ficha (rei), o efetivo só no choque de potência pura: scale --potencia iniciante (rules/ranks.json#scale_resolution.potency) · dano 1d8 (rules/ranks.json#spell_damage[iniciante]) — no alvo que tem CA: attack --cast <id> --target <alvo> --turn (acerto, folga, potência e PV)
📐 efeito pedido iniciante: dano/área: fere uma pessoa; utilidade doméstica (narrar nesse tamanho)
```

```text
$ engine turn add <c> <<lote
event magic 'Dante acende a lareira apagada do Remo Quebrado com uma chama na palma, sem palavra' --actors pc_dante --witnesses npc_ilka_taverna,npc_saphra_taverna,npc_bruna_taverna --importance 3 --public 'o moço de branco acendeu a lareira com a mão'
set intent.summary 'Dante acende a lareira com magia silenciosa'
set resolution 'a lenha pega na hora; o salão vê a chama sair da palma sem encantamento'
set scene.last_image 'a lareira acesa e o alaúde de Saphra parado no colo'
set time.advance_minutes 5
npc npc_saphra_taverna 'Recua do banco junto da lareira, aperta o alaúde contra o peito e vai sentar do outro lado do salão, sem tirar os olhos da mão dele' --stance teme --agent-state '{"mood": "com medo, de longe, sem querer mostrar", "intentions": ["ficar longe da mão dele até saber o que ele é"]}'
npc npc_bruna_taverna 'Assobia alto e bate na mesa' --agent-state '{"mood": "animada", "intentions": ["tirar mais uma rodada dos barqueiros"]}'
npc npc_ilka_taverna 'Esquece o troco na mão e fica olhando a lareira acesa, depois o olha e desvia rápido' --agent-state '{"mood": "agitada, fingindo que não", "intentions": ["fazer o moço de branco voltar amanhã"]}'
set narrative <<narração
📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã

✨ fogo iniciante, silenciosa: 5 de mana.

A lareira do Remo Quebrado está apagada desde a noite. Dante se agacha, abre a mão, e uma chama do tamanho de uma noz nasce na palma sem palavra nenhuma. Ele a encosta na lenha, e a lenha pega como se estivesse esperando.

No banco junto da lareira, a elfa de cabelo prateado recua de uma vez. Aperta o alaúde contra o peito, levanta sem ruído e vai sentar do outro lado do salão, perto da porta. Não tira os olhos da mão dele. No balcão, a taverneira esquece o troco na mão aberta, olha a lareira, olha para ele e desvia rápido. Na mesa do dado, a bestial assobia alto e bate na madeira.

— Isso aí é truque de feira ou de verdade, remador?

1. Perguntar à elfa por que ela recuou
2. Pagar e sentar no balcão
3. Aceitar o dado da bestial
4. Seguir calado e comer o peixe
5. Outra ação (descreva)
narração
menu 'Perguntar à elfa por que ela recuou' 'Pagar e sentar no balcão' 'Aceitar o dado da bestial' 'Seguir calado e comer o peixe' --free
lote
❌ lote recusado; nada gravado no T000217
❌ [SCHEMA] linha 1 (event magic 'Dante acende a lareira apagada do Remo Quebrado com uma chama na…): evento 0: tipo inválido magic (válidos: social, combat, encounter, travel, trade, discovery, death, faction, world, npc_offscreen, training, rest, quest, clock, creation, retcon, domain, crime)
   📚 docs/state_format.md "`world/`" (engine rules SCHEMA)
❌ [NPC_WANTS_UNCHECKED] linha 6 (npc npc_saphra_taverna 'Recua do banco junto da lareira, aperta o alaúde cont…): npc_decisions[0]: o que npc_saphra_taverna quer não foi conferido com a história (conferido nunca: intenções da última decisão (hoje)). Antes de usar, confira com o que ele viveu (knows npc_saphra_taverna): feche o que a história cumpriu ou tornou impossível (op set agent_state/npc_saphra_taverna goals[id=G…].status done; intenção nova em --agent-state) e marque --checked na decisão (rules/social.json#npc_in_scene.review_days)
❌ [NPC_WANTS_UNCHECKED] linha 7 (npc npc_bruna_taverna 'Assobia alto e bate na mesa' --agent-state '{"mood": "…): npc_decisions[1]: o que npc_bruna_taverna quer não foi conferido com a história (conferido nunca: intenções da última decisão (hoje)). Antes de usar, confira com o que ele viveu (knows npc_bruna_taverna): feche o que a história cumpriu ou tornou impossível (op set agent_state/npc_bruna_taverna goals[id=G…].status done; intenção nova em --agent-state) e marque --checked na decisão (rules/social.json#npc_in_scene.review_days)
❌ [NPC_WANTS_UNCHECKED] linha 8 (npc npc_ilka_taverna 'Esquece o troco na mão e fica olhando a lareira acesa, …): npc_decisions[2]: o que npc_ilka_taverna quer não foi conferido com a história (conferido nunca: intenções da última decisão (hoje)). Antes de usar, confira com o que ele viveu (knows npc_ilka_taverna): feche o que a história cumpriu ou tornou impossível (op set agent_state/npc_ilka_taverna goals[id=G…].status done; intenção nova em --agent-state) e marque --checked na decisão (rules/social.json#npc_in_scene.review_days)
```

```text
$ engine apply <c> T000217
❌ turno recusado; nada foi gravado
❌ [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
   📚 engine/README.md "Montador de turno (`turn add`)" (engine rules NARRATIVE_MISSING)
```

```text
$ engine turn add <c> <<lote
event social 'Dante acende a lareira apagada do Remo Quebrado com uma chama na palma, sem palavra' --actors pc_dante --witnesses npc_ilka_taverna,npc_saphra_taverna,npc_bruna_taverna --importance 3 --public 'o moço de branco acendeu a lareira com a mão'
set intent.summary 'Dante acende a lareira com magia silenciosa'
set resolution 'a lenha pega na hora; o salão vê a chama sair da palma sem encantamento'
set scene.last_image 'a lareira acesa e o alaúde de Saphra parado no colo'
set time.advance_minutes 5
npc npc_saphra_taverna 'Recua do banco junto da lareira, aperta o alaúde contra o peito e vai sentar do outro lado do salão, sem tirar os olhos da mão dele' --stance teme --agent-state '{"mood": "com medo, de longe, sem querer mostrar", "intentions": ["ficar longe da mão dele até saber o que ele é"]}' --checked
npc npc_bruna_taverna 'Assobia alto e bate na mesa' --agent-state '{"mood": "animada", "intentions": ["tirar mais uma rodada dos barqueiros"]}' --checked
npc npc_ilka_taverna 'Esquece o troco na mão e fica olhando a lareira acesa, depois o olha e desvia rápido' --agent-state '{"mood": "agitada, fingindo que não", "intentions": ["fazer o moço de branco voltar amanhã"]}' --checked
set narrative <<narração
📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã

✨ fogo iniciante, silenciosa: 5 de mana.

A lareira do Remo Quebrado está apagada desde a noite. Dante se agacha, abre a mão, e uma chama do tamanho de uma noz nasce na palma sem palavra nenhuma. Ele a encosta na lenha, e a lenha pega como se estivesse esperando.

No banco junto da lareira, a elfa de cabelo prateado recua de uma vez. Aperta o alaúde contra o peito, levanta sem ruído e vai sentar do outro lado do salão, perto da porta. Não tira os olhos da mão dele. No balcão, a taverneira esquece o troco na mão aberta, olha a lareira, olha para ele e desvia rápido. Na mesa do dado, a bestial assobia alto e bate na madeira.

— Isso aí é truque de feira ou de verdade, remador?

1. Perguntar à elfa por que ela recuou
2. Pagar e sentar no balcão
3. Aceitar o dado da bestial
4. Seguir calado e comer o peixe
5. Outra ação (descreva)
narração
menu 'Perguntar à elfa por que ela recuou' 'Pagar e sentar no balcão' 'Aceitar o dado da bestial' 'Seguir calado e comer o peixe' --free
lote
✅ 10 pedaço(s) no T000217, somados ao que já estava (refazer: turn reset)
   @0 social «Dante acende a lareira apagada do»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; como: a pequena sem pedido não é gatilho de fala: entra pelo ato, na hora em que serve e no meio da cena (sorte e percepção vêm mudas, e o PC percebe; informação, numa fala curta, só o que ela é), nunca no fecho (patron.closing); rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

```text
$ engine apply <c> T000217
✅ T000217 aplicado → revisão 212
   arquivos: agent_state/npc_bruna_taverna.json, agent_state/npc_ilka_taverna.json, agent_state/npc_saphra_taverna.json, agent_state/world.json, entities/characters/pc_dante.json, events/S0004.json, knowledge/npc_bruna_taverna.json, knowledge/npc_ilka_taverna.json, knowledge/npc_saphra_taverna.json, knowledge/pc_dante.json, scene.json, turns/T000217.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   eventos: E000414
   conhecimento: npc_ilka_taverna K1636 · npc_saphra_taverna K1637 · npc_bruna_taverna K1638 · pc_dante K1639
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; como: a pequena sem pedido não é gatilho de fala: entra pelo ato, na hora em que serve e no meio da cena (sorte e percepção vêm mudas, e o PC percebe; informação, numa fala curta, só o que ela é), nunca no fecho (patron.closing); rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

```text
$ python3 dev/playtest/leva114/lances.py <c> npc_saphra_taverna
lances de npc_saphra_taverna: avanco · dramatica · nada
  dramatica: situação dramática com o PC (pc_dante) por a stance dele (teme: magia que ela não entende, T000217): confronto, súplica, rivalidade ou recusa aberta, pelo que ele quer (motivo: pc_dante)
em 100 dias de iniciativa, o dramatica com o PC sai 36 vezes
```

## Ajuste da leva 114 (pedido do Designer): a reação expira em npc_initiative.discovery_days (30) sem reação nova, cai se a linha sai da stance ou com --stance admira depois. A reação acima foi gravada antes do ajuste (sem o dia); grava-se de novo:

```text
$ engine turn add <c> <<lote
set scene.present pc_dante,npc_ilka_taverna,npc_saphra_taverna,npc_bruna_taverna
set intent.summary 'Dante olha a elfa, que ainda o vigia de longe'
set resolution 'Saphra segue longe, com o alaúde no peito'
npc npc_saphra_taverna 'Sustenta o olhar dele de longe, a mão no braço do alaúde, sem voltar para perto da lareira' --stance teme --checked --agent-state '{"mood": "com medo, firme no lugar", "intentions": ["ficar longe da mão dele até saber o que ele é"]}'
set narrative <<narração
📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã

Do outro lado do salão, a elfa sustenta o olhar dele, a mão fechada no braço do alaúde. Não volta para perto da lareira.

1. Ir até ela
2. Deixar a elfa em paz e comer
3. Perguntar à taverneira quem é a elfa
4. Outra ação (descreva)
narração
menu 'Ir até ela' 'Deixar a elfa em paz e comer' 'Perguntar à taverneira quem é a elfa' --free
lote
✅ 6 pedaço(s) no T000218, somados ao que já estava (refazer: turn reset)
   o turno já passa no apply
🧭 Cabeçalho: 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
💞 npc_wanda_ana: interesse pelo PC (CAR 30, provavel 70%, fração 3), d100 99 → NÃO (excepcional) → nem_nota: nem nota: o resto se conquista por cena (bond_rules); na ficha antiga, é o que já existia e não se mostrou: revela-se daqui em diante, sem retcon
```

```text
$ engine apply <c> T000218
✅ T000218 aplicado → revisão 213
   arquivos: agent_state/npc_saphra_taverna.json, agent_state/world.json, entities/characters/npc_wanda_ana.json, events/S0004.json, scene.json, turns/T000218.json, memory/episodic/S0004.md, campaign.json
```

```text
$ python3 dev/playtest/leva114/lances.py <c> npc_saphra_taverna 
lances de npc_saphra_taverna: avanco · dramatica · nada
  dramatica: situação dramática com o PC (pc_dante) por a stance (teme: magia que ela não entende, T000218): confronto, súplica, rivalidade ou recusa aberta, pelo que ele quer (motivo: pc_dante)
em 100 dias de iniciativa, o dramatica com o PC sai 36 vezes
```

```text
$ python3 dev/playtest/leva114/lances.py <c> npc_saphra_taverna 30
(relógio +30 dias, só em memória)
lances de npc_saphra_taverna: avanco · dramatica · nada
  dramatica: situação dramática com o PC (pc_dante) por a stance (teme: magia que ela não entende, T000218): confronto, súplica, rivalidade ou recusa aberta, pelo que ele quer (motivo: pc_dante)
em 100 dias de iniciativa, o dramatica com o PC sai 36 vezes
```

```text
$ python3 dev/playtest/leva114/lances.py <c> npc_saphra_taverna 31
(relógio +31 dias, só em memória)
lances de npc_saphra_taverna: avanco · nada
em 100 dias de iniciativa, o dramatica com o PC sai 0 vezes
```
