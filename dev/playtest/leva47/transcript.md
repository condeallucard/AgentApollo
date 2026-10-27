# Leva 47: simulação jogada (achados do Grok, dante T000210–T000223)

Cópia da dante do `origin/mestre-grokbot` em `b44d6c9` (T000223, fim da manhã do dia 39, mureta do coliseu de Ars).

## 1. Rotina declarada e a volta ao Solar

Horas antes:

- pc_dante: espada 104.75, terra 96.75, vento 85.0, barreira 85.0
- npc_otto: vento 89
- npc_mila: barreira 89
- npc_hugo: espada 84.0

Dinheiro do Dante antes: 5062 cobres.

```
📝 T000224 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva47\campaigns\dante_silverhawk\turns\T000224.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Ars · 🕰️ Dia 39 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   AGI 25 (+4 Touki refinado) · VIT 25 (+4 Touki refinado) → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   FOR 24 (+4 Touki refinado) · CON 24 (+4 todo_poderoso) · CAR 24 (+4 distribuicao_da_alma) → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   INT 21 → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   deslocamento 50× (≈ 350 m/s) (AGI 25, +2 faixa por Passo Hirenkyaku)
   a sério: rei (barreira, terra, espada) → escala de cidade: decide um cerco, o distrito some · santo (fogo, vento, cura, golpe_divino, invocacao, agua, desintoxicacao) → campo de batalha: centenas atingidas, fortaleza rachada, clima local alterado
   estilo de luta (do jogador; o menu respeita): Não carrega arma. A Espada Larga de Reishi nasce na mão quando ele quer. A outra mão fica livre: apara com a palma em Blut Vene, prende, ou aponta o indicador e dispara. Blut Vene sempre ligado, Vislumbre sempre aberto. Some no Hirenkyaku e reaparece às costas. Não tem pressa: espera o inimigo chegar ao futuro onde o golpe já está.
   barreira sempre ligada — Blut Vene (barreira rei): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192)
🌌 Régua do patrono Aden, o Rei Sem Mãos (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Alma de Yhwach (Bleach): majestade calma; voz grave e baixa; frases curtas, solenes e de duplo sentido; nunca se apressa nem levanta a voz; fala do futuro como de algo já visto; generoso como rei que dá. Livre para divergir do Yhwach do cânone: a voz é dele, as escolhas são do jogador — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
📌 Fixo de Dante Silverhawk (pc_dante), a narração nunca contradiz: herdeiro da Casa Silverhawk: Dante, nomeado por Edric diante do castelão dos Eurus no dia 19 da primavera de K450 (F0092)
📌 Fixo de Edric Silverhawk (npc_edric), a narração nunca contradiz: Visconde Silverhawk; nomeou Dante herdeiro diante do castelão dos Eurus no dia 19 da primavera de K450 (F0092); Hugo é o filho mais velho
📌 Fixo de Aden, o Rei Sem Mãos (npc_aden), a narração nunca contradiz: sem mãos: mangas vazias; gesto só com mangas, cabeça, ombros e postura · olhos sempre fechados: segue a cena de olhos fechados
📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): TR0001 Linhagem Quincy · TR0002 Fala do Rei · TR0003 Mãe fora do Auswählen · TR0004 Casa do Rei sem ciúme · TR0005 Isolde, Oráculo do Aden · TR0006 Marco do Dante · TR0007 Rank das habilidades de fora e dos arcos elementais
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Edric Silverhawk (npc_edric, 53 anos) · satisfeito · quer: Saber o nome do criado de Ansgar quando ele chegar; Usar o pacto da estrada velha em Wishiru
      voz: Voz que enche o salão; fala em decretos curtos; chama Dante de 'meu terceiro'
      lembra: K1612 Meu terceiro recusou a cabeça de Ansgar e me levou a Ars; na Câmara da Coroa, Ansgar disse que a ordem era do castelão, Oswin perdeu o assen…
   Bastien (npc_bastien, 29 anos) · apavorado, obediente · quer: Sair de Wishiru vivo; Uma tranca por dentro · ⏳ sem prazo
      voz: Fala de dentro da muralha de Wishiru, polida, rápida quando tem medo; chama todo homem de armas de 'senhor'
      lembra: K1615 Fui a Ars com os Silverhawk; vi o herdeiro treinar toda manhã na estrada; na Câmara da Coroa confirmei a guia e o marco; Ansgar disse que a …
   lembram juntos: A Câmara da Coroa em Ars destituiu o castelão dos Eurus do assento de Wishiru, a pedido da Casa Silverhawk, por roubar a estrada de Vila Alv… — npc_edric K1607 · npc_bastien K1610
🏠 Também aqui, fora da cena (Ars): gente com vida própria, não fila; quem entra traz o que quer
   Mestre Ansgar Rhein (npc_ansgar_rhein) · quer: Saber onde está Bastien; Que a conta da estrada de Vila Alva nunca chegue ao nome dele
   Lorde Oswin Eurus Greyrat (npc_castelao_eurus) · quer: Medir o herdeiro Silverhawk; Manter as casas menores divididas
✅ 11 pedaço(s) no T000224
   o turno já passa no apply
🧭 Cabeçalho: 📍 Ars · 🕰️ Dia 39 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
✅ T000224 aplicado → revisão 220
   arquivos: agent_state/world.json, entities/characters/npc_hugo.json, entities/characters/npc_mila.json, entities/characters/npc_otto.json, entities/characters/pc_dante.json, events/S0005.json, scene.json, turns/T000224.json, memory/episodic/S0005.md, campaign.json
```

> O jogador (opção 5 do T000223): 🚪 Encerrar a conversa e partir com Edric e Bastien de volta ao Solar. Na estrada, perguntar ao pai como fica o dinheiro da casa agora que somos feudo da Coroa, e quanto é meu.

```
📝 T000225 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva47\campaigns\dante_silverhawk\turns\T000225.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Ars · 🕰️ Dia 39 da primavera de K450, meio-dia · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   AGI 25 (+4 Touki refinado) · VIT 25 (+4 Touki refinado) → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   FOR 24 (+4 Touki refinado) · CON 24 (+4 todo_poderoso) · CAR 24 (+4 distribuicao_da_alma) → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   INT 21 → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   deslocamento 50× (≈ 350 m/s) (AGI 25, +2 faixa por Passo Hirenkyaku)
   a sério: rei (barreira, terra, espada) → escala de cidade: decide um cerco, o distrito some · santo (fogo, vento, cura, golpe_divino, invocacao, agua, desintoxicacao) → campo de batalha: centenas atingidas, fortaleza rachada, clima local alterado
   estilo de luta (do jogador; o menu respeita): Não carrega arma. A Espada Larga de Reishi nasce na mão quando ele quer. A outra mão fica livre: apara com a palma em Blut Vene, prende, ou aponta o indicador e dispara. Blut Vene sempre ligado, Vislumbre sempre aberto. Some no Hirenkyaku e reaparece às costas. Não tem pressa: espera o inimigo chegar ao futuro onde o golpe já está.
   barreira sempre ligada — Blut Vene (barreira rei): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192)
🌌 Régua do patrono Aden, o Rei Sem Mãos (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Alma de Yhwach (Bleach): majestade calma; voz grave e baixa; frases curtas, solenes e de duplo sentido; nunca se apressa nem levanta a voz; fala do futuro como de algo já visto; generoso como rei que dá. Livre para divergir do Yhwach do cânone: a voz é dele, as escolhas são do jogador — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
📌 Fixo de Dante Silverhawk (pc_dante), a narração nunca contradiz: herdeiro da Casa Silverhawk: Dante, nomeado por Edric diante do castelão dos Eurus no dia 19 da primavera de K450 (F0092)
📌 Fixo de Edric Silverhawk (npc_edric), a narração nunca contradiz: Visconde Silverhawk; nomeou Dante herdeiro diante do castelão dos Eurus no dia 19 da primavera de K450 (F0092); Hugo é o filho mais velho
📌 Fixo de Aden, o Rei Sem Mãos (npc_aden), a narração nunca contradiz: sem mãos: mangas vazias; gesto só com mangas, cabeça, ombros e postura · olhos sempre fechados: segue a cena de olhos fechados
📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): TR0001 Linhagem Quincy · TR0002 Fala do Rei · TR0003 Mãe fora do Auswählen · TR0004 Casa do Rei sem ciúme · TR0005 Isolde, Oráculo do Aden · TR0006 Marco do Dante · TR0007 Rank das habilidades de fora e dos arcos elementais
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Edric Silverhawk (npc_edric, 53 anos) · satisfeito · quer: Saber o nome do criado de Ansgar quando ele chegar; Usar o pacto da estrada velha em Wishiru
      voz: Voz que enche o salão; fala em decretos curtos; chama Dante de 'meu terceiro'
      lembra: K1612 Meu terceiro recusou a cabeça de Ansgar e me levou a Ars; na Câmara da Coroa, Ansgar disse que a ordem era do castelão, Oswin perdeu o assen…
   Bastien (npc_bastien, 29 anos) · apavorado, obediente · quer: Sair de Wishiru vivo; Uma tranca por dentro · ⏳ sem prazo
      voz: Fala de dentro da muralha de Wishiru, polida, rápida quando tem medo; chama todo homem de armas de 'senhor'
      lembra: K1615 Fui a Ars com os Silverhawk; vi o herdeiro treinar toda manhã na estrada; na Câmara da Coroa confirmei a guia e o marco; Ansgar disse que a …
   lembram juntos: A Câmara da Coroa em Ars destituiu o castelão dos Eurus do assento de Wishiru, a pedido da Casa Silverhawk, por roubar a estrada de Vila Alv… — npc_edric K1607 · npc_bastien K1610
🏠 Também aqui, fora da cena (Ars): gente com vida própria, não fila; quem entra traz o que quer
   Mestre Ansgar Rhein (npc_ansgar_rhein) · quer: Saber onde está Bastien; Que a conta da estrada de Vila Alva nunca chegue ao nome dele
   Lorde Oswin Eurus Greyrat (npc_castelao_eurus) · quer: Medir o herdeiro Silverhawk; Manter as casas menores divididas
$ turn add (o GM tenta mover o grupo pelo campo do turno)
❌ [BAD_PIECE] linha 1 (set location loc_solar_silverhawk): o turno não tem lugar: a ficha anda com op set <id> location <loc> (o PC e o grupo que viajam: travel <loc>); o lugar da cena é set scene.location; nada gravado
$ turn add (o lote da viagem)
✅ 13 pedaço(s) no T000225
   @0 social «Na estrada de Ars ao Solar,»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 51 da primavera de K450, entardecer · 📅 Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera (dia 90 da primavera)
⚠️  [TRAINING_ROUTINE] a rotina de treino somou: npc_hugo espada +36 h; npc_mila barreira +36 h; npc_otto vento +36 h; pc_dante espada +36 h, terra +36 h, vento +36 h, barreira +36 h; quem não treinou pausa no mesmo turno (op set <id> training.<arte>.routine 0) — rules/progression.json#training_clock.routine
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [TRAINING_WEEK_DUE] treino (cena, --training ou rotina) que já soma semana desde o último engine train: npc_hugo espada 40 h → engine train --actor npc_hugo --art espada --weeks 2; npc_mila barreira 45 h → engine train --actor npc_mila --art barreira --weeks 2; npc_otto vento 45 h → engine train --actor npc_otto --art vento --weeks 2; pc_dante espada 40 h → engine train --actor pc_dante --art espada --weeks 2; pc_dante terra 52 h → engine train --actor pc_dante --art terra --weeks 2; pc_dante vento 41 h → engine train --actor pc_dante --art vento --weeks 2; pc_dante barreira 41 h → engine train --actor pc_dante --art barreira --weeks 2 (rules/progression.json#training_clock)
✅ T000225 aplicado → revisão 221
   arquivos: agent_state/npc_bastien.json, agent_state/npc_edric.json, agent_state/npc_hugo.json, agent_state/npc_mila.json, agent_state/npc_otto.json, agent_state/world.json, entities/characters/npc_bastien.json, entities/characters/npc_edric.json, entities/characters/npc_hugo.json, entities/characters/npc_mila.json, entities/characters/npc_otto.json, entities/characters/pc_dante.json, entities/factions/fac_casa_goldhart.json, entities/factions/fac_casa_silverhawk.json, events/S0005.json, knowledge/_region_loc_wishiru.json, knowledge/npc_bastien.json, knowledge/npc_edric.json, knowledge/pc_dante.json, scene.json, threads.json, turns/T000225.json, world/clock.json, world/domains/dom_silverhawk.json, world/rumors.json, memory/chronicle.md, memory/episodic/S0005.md, campaign.json
   eventos: E000293, E000294, E000295, E000296, E000297
   conhecimento: npc_bastien K1645 · pc_dante K1646 · npc_edric K1647 · _region_loc_wishiru K1648
   ⏰ Casa Goldhart: 'Termos do casamento Silverhawk–Goldhart' 4/4
   ⏰ Casa Silverhawk: 'Edric nomeia herdeiro diante do suserano' 3/6
   🧵 fio 'Dois herdeiros e um terceiro filho' 4/6
   🧵 fio 'A noiva da prata' 4/4
   🧵 fio 'A estrela azul na estrada' 6/6
   📅 agendado: As cartas de Edric chegam pelo correio da Coroa: ao Solar Silverhawk (Greta e Hugo) e aos Goldhart (Clara): a Casa Silverhawk é feudo da Coroa, com assento na Câmara
   🗣️ rumor R0007 chegou a loc_wishiru
   ▶ pendente: Relógio cheio (fac_casa_goldhart/clk_contrato): decidir o que isso muda na ficção (papel World)
   ▶ pendente: Fio thread_pretendente completou: consequência natural, nunca punição (SM §38)
   ▶ pendente: Fio thread_segredo completou: consequência natural, nunca punição (SM §38)
   ▶ pendente: Iniciativa vencida: npc_anciao_velho age fora de cena — lance: avança o próprio plano: Que a casa sobreviva a Wishiru (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Edric Silverhawk (npc_edric), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_edric) (depois: descoberta, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_bastien age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_clara age fora de cena — lance: avança o próprio plano: Saber quem é o terceiro filho por trás do rosto bonito (motivo: G2); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Hugo Silverhawk (npc_hugo), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) (depois: descoberta, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_edric age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_greta age fora de cena — lance: descobre o que não viu: E000287 «Na primeira hora do dia 39 da primavera, na Câmara da Coroa em Ars, o juiz pergunta ao herdeiro o qu…» (motivo: E000287); grave como ele soube — se contraria o que ele quer, o próximo: nada visível: o plano anda sem rastro que chegue ao PC agora (depois: avanco, contato); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_hugo age fora de cena — lance: avança o próprio plano: Achar e levar ao Rei o nome de gente com habilidade única, de preferência Avançado ou mais, que valha a pena e queira entrar; a decisão é dele (motivo: G2); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Edric Silverhawk (npc_edric), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_edric) (depois: descoberta, procura_pc, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_ivo age fora de cena — lance: avança o próprio plano: Medir a mana de Dante e levar a resposta a quem pediu (motivo: G1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Clara Goldhart (npc_clara), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_clara) (depois: descoberta, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_leon age fora de cena — lance: nada visível: o plano anda sem rastro que chegue ao PC agora — se contraria o que ele quer, o próximo: avança o próprio plano: Paz na casa (motivo: G1); desfecho incerto = check com a ficha dele, e a falha é revés (depois: contato, descoberta, procura_pc); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativas fora de cena que esperam o próximo tick (seguem vencidas, sem gravar nada): 6
⚠️  [TRAINING_ROUTINE] a rotina de treino somou: npc_hugo espada +36 h; npc_mila barreira +36 h; npc_otto vento +36 h; pc_dante espada +36 h, terra +36 h, vento +36 h, barreira +36 h; quem não treinou pausa no mesmo turno (op set <id> training.<arte>.routine 0) — rules/progression.json#training_clock.routine
⚠️  [MENU_APPENDED] a narração não traz o menu: o apply o põe no fim, igual ao campo menu
⚠️  [TRAINING_WEEK_DUE] treino (cena, --training ou rotina) que já soma semana desde o último engine train: npc_hugo espada 40 h → engine train --actor npc_hugo --art espada --weeks 2; npc_mila barreira 45 h → engine train --actor npc_mila --art barreira --weeks 2; npc_otto vento 45 h → engine train --actor npc_otto --art vento --weeks 2; pc_dante espada 40 h → engine train --actor pc_dante --art espada --weeks 2; pc_dante terra 52 h → engine train --actor pc_dante --art terra --weeks 2; pc_dante vento 41 h → engine train --actor pc_dante --art vento --weeks 2; pc_dante barreira 41 h → engine train --actor pc_dante --art barreira --weeks 2 (rules/progression.json#training_clock)
```

### A narração

📍 Solar Silverhawk · 🕰️ Dia 51 da primavera de K450, fim da tarde

Dante não respondeu ao rapaz pequeno da areia. Olhou-o um instante, como quem guarda um rosto para depois, e virou as costas à mureta. Edric entendeu antes de Bastien: já estava descendo a escada do norte quando o filho o alcançou.

A coluna saiu de Ars no dia seguinte, com a escolta da Coroa à frente e o passo dos carros de bagagem atrás. Doze dias de estrada. De manhã, antes de a coluna se mexer, Dante se afastava do acampamento até onde a fumaça das fogueiras não chegava, e a espada larga de mana subia e descia no frio, do ombro ao quadril, até o corte sair sem som.

No sétimo dia, com a chuva fina batendo nos capuzes, ele emparelhou o cavalo com o do pai.

— Somos feudo da Coroa — disse. — O que isso muda na bolsa da casa? E na minha?

Edric riu baixo, sem tirar os olhos da estrada.

— Na da casa, muda o senhor a quem se paga. Na tua… — Coçou a barba molhada. — A casa paga a tua vida, como sempre pagou: o cavalo, a roupa, a mesa, os homens que andam contigo. Dinheiro na mão, a partir desta estação, são dois ouros. Por estação, pagos na virada, pelo intendente. — Olhou para o filho de lado. — O que passar disso, pedes a mim. Com o motivo.

Bastien, dois cavalos atrás, escreveu alguma coisa no caderno com a tinta borrando na chuva.

No fim da tarde do dia 51, o Solar apareceu no alto do morro, com o falcão de prata molhado no estandarte da torre. No pátio, à sombra do muro, Otto e Mila treinavam em fila, e Hugo, mais à frente, contava os golpes em voz alta. Os três pararam ao mesmo tempo quando os cavalos entraram pelo portão.


Horas depois dos doze dias de estrada:

- pc_dante: espada 140.75, terra 132.75, vento 121.0, barreira 121.0
- npc_otto: vento 125
- npc_mila: barreira 125
- npc_hugo: espada 120.0

## 2. Quarenta dias no Solar (time advance)

```
⏭️  K450 Verão 1, 17:45 (T000226, rev 222)
   ⏰ Casa Silverhawk: 'Edric nomeia herdeiro diante do suserano' 4/6
   ⏰ Casa Silverhawk: 'Edric nomeia herdeiro diante do suserano' 5/6
   🧵 fio 'Dois herdeiros e um terceiro filho' 5/6
   🧵 fio 'Dois herdeiros e um terceiro filho' 6/6
   🧵 fio 'Uma alma grande demais' 1/8
   🧵 fio 'Um milagre que não é de Milis' 1/10
   📅 agendado: Prazo do decreto: o contrato Silverhawk–Goldhart lido em Wishiru diante do castelão dos Eurus, até o fim da primavera
   🗣️ rumor R0001 chegou a loc_asura
   ▶ pendente: Fio thread_sucessao completou: consequência natural, nunca punição (SM §38)
   ▶ pendente: Iniciativa vencida: npc_anciao_velho age fora de cena — lance: mexe com Edric Silverhawk (npc_edric), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_edric) — se contraria o que ele quer, o próximo: nada visível: o plano anda sem rastro que chegue ao PC agora (depois: avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_bastien age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_clara age fora de cena — lance: avança o próprio plano: Saber quem é o terceiro filho por trás do rosto bonito (motivo: G2); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Hugo Silverhawk (npc_hugo), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) (depois: nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_edric age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_ivo age fora de cena — lance: mexe com Clara Goldhart (npc_clara), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_clara) — se contraria o que ele quer, o próximo: nada visível: o plano anda sem rastro que chegue ao PC agora (depois: avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_leon age fora de cena — lance: mexe com Hugo Silverhawk (npc_hugo), ligado pela fac_casa_silverhawk: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) — se contraria o que ele quer, o próximo: procura o PC pelo que quer dele (motivo: pc_dante) (depois: nada, avanco); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativas fora de cena que esperam o próximo tick (seguem vencidas, sem gravar nada): 8
   ▶ pendente: Troca de estação: ciclo de domínio/economia (rules/domain.json#season_cycle)
   ▶ pendente: Estação nova em dom_silverhawk: fechar a estação que terminou (`domain <c> dom_silverhawk --season --turn T…` + evento de domínio + relatórios das pastas)
   ▶ pendente: Recuperação em 40 dia(s): pc_dante mana 3975/4000 — aplicar pelo repouso do período (rules/combat.json#hp_recovery, magic.json#recovery; ferimento grave só com cura)
⚠️  [TRAINING_ROUTINE] a rotina de treino somou: npc_hugo espada +120 h; npc_mila barreira +120 h; npc_otto vento +120 h; pc_dante espada +120 h, terra +120 h, vento +120 h, barreira +120 h; quem não treinou pausa no mesmo turno (op set <id> training.<arte>.routine 0) — rules/progression.json#training_clock.routine
⚠️  [SCENE_STALE] o dia virou neste turno e a cena segue sem scene.situation novo: regrave com set (o recap e a retomada partem dela)
⚠️  [FEW_THREADS] 2 fios ativos; o mundo aberto pede 3–5 (SM §38) (threads.json)
⚠️  [FAME_NOT_RECORDED] R0001 sobre o PC chegou a loc_asura, que não tem linha em world/fame.json#regions: registrar renome/reputação ali (SM §28) (world/fame.json)
⚠️  [PATRON_STINGY] patrono 'graca_livre' sem oferecer bênção há 9 turnos: a próxima cena em que ele aparece, mesmo sem agir, traz uma pequena sem pedido, ou o apply recusa (no montador: event … --actors npc_aden --extra '{"blessing": {"size": "pequena", "what": "…"}}'; adiar uma vez: set blessing_deferred "<motivo>"; como: a pequena sem pedido não é gatilho de fala: entra pelo ato, na hora em que serve e no meio da cena (sorte e percepção vêm mudas, e o PC percebe; informação, numa fala curta, só o que ela é), nunca no fecho (patron.closing); rules/origins.json#patron.unasked_offer) (agent_state/npc_aden.json)
```

Horas depois:

- pc_dante: espada 260.75, terra 252.75, vento 241.0, barreira 241.0
- npc_otto: vento 245
- npc_mila: barreira 245
- npc_hugo: espada 240.0

## 3. O fechamento da primavera paga a mesada

```
📝 T000227 criado: C:\Users\Daniel\AppData\Local\Temp\rpg-playtest-leva47\campaigns\dante_silverhawk\turns\T000227.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Solar Silverhawk · 🕰️ Dia 1 da verão de K450, entardecer
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   AGI 25 (+4 Touki refinado) · VIT 25 (+4 Touki refinado) → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   FOR 24 (+4 Touki refinado) · CON 24 (+4 todo_poderoso) · CAR 24 (+4 distribuicao_da_alma) → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   INT 21 → sobre-humano (herói de era): a escala de feitos assume; lenda ambulante
   deslocamento 50× (≈ 350 m/s) (AGI 25, +2 faixa por Passo Hirenkyaku)
   a sério: rei (barreira, terra, espada) → escala de cidade: decide um cerco, o distrito some · santo (fogo, vento, cura, golpe_divino, invocacao, agua, desintoxicacao) → campo de batalha: centenas atingidas, fortaleza rachada, clima local alterado
   estilo de luta (do jogador; o menu respeita): Não carrega arma. A Espada Larga de Reishi nasce na mão quando ele quer. A outra mão fica livre: apara com a palma em Blut Vene, prende, ou aponta o indicador e dispara. Blut Vene sempre ligado, Vislumbre sempre aberto. Some no Hirenkyaku e reaparece às costas. Não tem pressa: espera o inimigo chegar ao futuro onde o golpe já está.
   barreira sempre ligada — Blut Vene (barreira rei): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192)
🌌 Régua do patrono Aden, o Rei Sem Mãos (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Alma de Yhwach (Bleach): majestade calma; voz grave e baixa; frases curtas, solenes e de duplo sentido; nunca se apressa nem levanta a voz; fala do futuro como de algo já visto; generoso como rei que dá. Livre para divergir do Yhwach do cânone: a voz é dele, as escolhas são do jogador — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
📌 Fixo de Dante Silverhawk (pc_dante), a narração nunca contradiz: herdeiro da Casa Silverhawk: Dante, nomeado por Edric diante do castelão dos Eurus no dia 19 da primavera de K450 (F0092)
📌 Fixo de Edric Silverhawk (npc_edric), a narração nunca contradiz: Visconde Silverhawk; nomeou Dante herdeiro diante do castelão dos Eurus no dia 19 da primavera de K450 (F0092); Hugo é o filho mais velho
📌 Fixo de Aden, o Rei Sem Mãos (npc_aden), a narração nunca contradiz: sem mãos: mangas vazias; gesto só com mangas, cabeça, ombros e postura · olhos sempre fechados: segue a cena de olhos fechados
📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): TR0001 Linhagem Quincy · TR0002 Fala do Rei · TR0003 Mãe fora do Auswählen · TR0004 Casa do Rei sem ciúme · TR0005 Isolde, Oráculo do Aden · TR0006 Marco do Dante · TR0007 Rank das habilidades de fora e dos arcos elementais
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; agents/npc.md):
   Edric Silverhawk (npc_edric, 53 anos) · satisfeito · quer: Saber o nome do criado de Ansgar quando ele chegar; Usar o pacto da estrada velha em Wishiru · ⏳ sem prazo
      voz: Voz que enche o salão; fala em decretos curtos; chama Dante de 'meu terceiro'
      lembra: K1607 A Câmara da Coroa em Ars destituiu o castelão dos Eurus do assento de Wishiru, a pedido da Casa Silverhawk, por roubar a estrada de Vila Alv…
   Bastien (npc_bastien, 29 anos) · apavorado, obediente · quer: Sair de Wishiru vivo; Uma tranca por dentro · ⏳ sem prazo
      voz: Fala de dentro da muralha de Wishiru, polida, rápida quando tem medo; chama todo homem de armas de 'senhor'
      lembra: K1619 Em Ars, a Coroa tirou a Casa Silverhawk da suserania dos Eurus: Vila Alva, o Bosque Cinzento e a Estrada do Sul agora são feudo da Coroa, e …
   lembram juntos: Na estrada de Ars ao Solar, Dante pergunta a Edric como fica o dinheiro da casa agora que é feudo da Coroa; Edric responde que a casa paga a… — npc_edric K1647 · npc_bastien K1645
🏠 Também aqui, fora da cena (Solar Silverhawk) (+4): gente com vida própria, não fila; quem entra traz o que quer
   Aden, o Rei Sem Mãos (npc_aden) · quer: Acompanhar o filho; Dizer ao filho quando o criado de Ansgar estiver perto
   O ancião mais velho (npc_anciao_velho) · quer: Que a casa sobreviva a Wishiru
   Anselm (npc_anselm) · sem vida própria: grave o que quer (agent_state) antes de pôr em cena
   Clara Goldhart (npc_clara) · quer: Saber quem é o terceiro filho por trás do rosto bonito; Saber o que Hugo fez e não se arrepende
   Greta Silverhawk (npc_greta) · quer: Receber o sangue de Dante hoje à noite, depois do jantar; Olhar Edric à mesa guardando um segredo dele
   Hugo Silverhawk (npc_hugo) · quer: Ficar ao lado do Rei; Estar com a mãe quando ela entrar
   Isolde (npc_isolde) · quer: Que Dante fale com Greta antes do jantar; Guardar o segredo dos brancos
   Mestre Ivo (npc_ivo) · quer: Servir a Clara; Contar a Clara o que ouviu na cozinha se ela perguntar
🏛️ Fechamento da estação — dom_silverhawk · Verão de 450
   renda 337500 − despesa 304000 (declarada 300000 + juros 0 + tributo 0 + projetos 0 + mesadas 4000) = saldo +33500 · tesouro 200000 → 233500 cobres
   ▶ ≥ 1 evento de domínio com "domain": "dom_silverhawk" (colheita, disputa, vizinho, bandidos, oportunidade — SM §30)
   ▶ 1 audiência memorável por estação (SM §30-C)
   ▶ atualizar sentimento popular por região
   ▶ o conselho age com personalidade
✅ 4 pedaço(s) no T000227, somados ao que já estava (refazer: turn reset)
   @0 domain «Na virada para o verão, o»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Solar Silverhawk · 🕰️ Dia 1 da verão de K450, entardecer
✅ T000227 aplicado → revisão 223
   arquivos: agent_state/npc_edric.json, agent_state/world.json, entities/characters/pc_dante.json, events/S0005.json, knowledge/npc_edric.json, knowledge/pc_dante.json, scene.json, turns/T000227.json, world/domains/dom_silverhawk.json, memory/episodic/S0005.md, campaign.json
   eventos: E000300
   conhecimento: npc_edric K1650 · pc_dante K1651
   ▶ pendente: Iniciativa vencida: npc_anciao_velho age fora de cena — lance: avança o próprio plano: Que a casa sobreviva a Wishiru (motivo: i1); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Edric Silverhawk (npc_edric), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_edric) (depois: descoberta, nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_bastien age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_clara age fora de cena — lance: avança o próprio plano: Saber quem é o terceiro filho por trás do rosto bonito (motivo: G2); desfecho incerto = check com a ficha dele, e a falha é revés — se contraria o que ele quer, o próximo: mexe com Hugo Silverhawk (npc_hugo), ligado por relação: aliança, pedido, atrito ou recrutamento, pelo que ele quer (motivo: npc_hugo) (depois: nada); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_edric age em cena (está presente) (skill rpg-npc-act)
   ▶ pendente: Iniciativa vencida: npc_leon age fora de cena — lance: nada visível: o plano anda sem rastro que chegue ao PC agora — se contraria o que ele quer, o próximo: avança o próprio plano: Paz na casa (motivo: G1); desfecho incerto = check com a ficha dele, e a falha é revés (depois: contato, descoberta, procura_pc); cite o motivo (--motive ou --uses) e deixe o vetor que leva a notícia ao PC (skill rpg-npc-act)
   ▶ pendente: Iniciativas fora de cena que esperam o próximo tick (seguem vencidas, sem gravar nada): 9
```

Dinheiro do Dante depois: 9062 cobres.

## 4. Os outros dois achados no histórico real

Auditoria do T000211 (o 🎲 da persuasão e o do treino no fim):

```
🟢 T000211: 92%
   ✗ ROLLS_AT_END: as 2 linhas 🎲/🔮 ficam todas depois da prosa: cada uma vai no ponto da história em que o dado cai, e a prosa do desfecho vem depois dela
📏 média 92% em 1 turno(s) · falhas: {'ROLLS_AT_END': 1}
   (o que a máquina não mede — densidade, voz, escala sentida, as duas faces — vai na rubrica: gm/narration_review.md)
```

O oráculo de quem vence o duelo entre dois figurantes (T000214):

```
❌ [ORACLE_IS_CHECK] 'vence' pergunta se alguém CONSEGUE ou DECIDE algo: é teste com a ficha de quem age (check, com a regra de escala; dois sem ficha e sem o PC agir: rules/checks.json#contests.extras) — ou, se é o que um NPC pensa, quer ou aceita, decisão do NPC (rpg-npc-act). Pergunte ao oráculo só o fato do mundo, sem o verbo de perceber ou conseguir ('há criados no pátio?', não 'há criados que veem o treino?') e role a descoberta à parte (gm/dice_and_oracle.md)
```

## 5. O que a simulação pegou

- **Ruído do engine:** a primeira versão dava um TRAINING_ROUTINE por pessoa e arte (7 linhas num dia de estrada) e um TRAINING_WEEK_DUE por arte a cada apply; os dois viraram uma linha só antes de entregar.
- **Erros do GM de teste, pegos pelo engine:** a chegada ao meio-dia com o rótulo 'fim da tarde' (TIME_LABEL_CLOCK; refeito com travel --hours 5) e o Edric decidindo sem o que lembra (NPC_MEMORY_IGNORED; refeito com --uses).
- **Erro do GM de teste, pego na revisão:** a opção 1 punha espada de treino na mão do Dante, que luta sem arma (régua 📏); refeita com a espada de Reishi.
- **Custo esperado:** 40 dias de rotina são 120 h por arte, 6 semanas devidas em 7 artes: sete engine train antes de seguir. É o relógio de treino trabalhando, não regra nova.
- **Limite anterior, fora desta leva:** domínio criado no meio da estação fecha primeiro a estação corrente (aqui o Verão); a primavera parcial fica fora da conta.
