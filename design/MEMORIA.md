# Memória do Designer

> O cursor do chat DESIGNER: estado, decisões e próximo passo. Leia `design/README.md`
> antes (o contrato e o fluxo). Vence a memória da conversa.

## Estado (2026-11-01)

- **Campanha nova "O Império Invisível"** (`dante_silbern`): a sessão zero foi decidida aqui com
  o autor, passo a passo, gravada num chat de jogo próprio (T000001–T000003, `f0f05a2`) e
  conferida pelo Designer contra o rascunho, que agora mora só em
  `campaigns/dante_silbern/gm/criacao/sessao0.md`. A abertura está narrada, com o menu em aberto.
  O chat de jogo da sessão zero foi arquivado; o Mestre da mesa passa a ser o Codex CLI (autor,
  01/11). A klein fica de lado por enquanto.
- **A mesa da dante saiu do projeto** (autor, 2026-11-01). O corpus dela (T000001–T000290)
  fica na tag `arquivo/mestre-grokbot`, que o `medir.py` lê. A regra nova do autor: nenhuma
  correção mora em perfil de host, e nenhum texto cita host como origem; `design/` foi limpo
  disso (o APRENDIZADO agora fala de mesas).
- **Aplicados pelo DEV:** nº 2 (`ace8240`, a assinatura do poder), nº 3 (leva 50: ☠️, ⏳ de
  sessão longa, `EVENT_IMPORTANCE`), nº 0 (leva 51: o modo DESIGN e o cursor
  `design/RETOMAR.md`), nº 4 (leva 51: `cast --verso` e a linha do que é do GM no
  `gm_conduct.md` §7), §1 do nº 1 (leva 52: o mapa político por camada, `WORLD_LAYERS`) e nº 5
  (leva 52: o patrono de graça livre não paga pelo milagre). Os §2–§5 do nº 1 seguem rascunho.
- **Os últimos [Design] da mesa da dante** foram medidos e respondidos (canto sem verso, o que é
  do GM, catalisador Quincy, Heilig Bogen); a lição do catalisador está na BIBLIA §4.3.
- **Fases:** F0, F2 e F3 feitas (`PLANO.md`, `DIAGNOSTICO.md`, `BIBLIA.md` caps. 1–5). A F1
  parte do git: o DEV tirou `docs/research/` da árvore na leva 51 (leitura: `git show
  cec4c92:docs/research/<arquivo>`). Ainda não lido pelo Designer: `caminho_do_gm.md` (28/10,
  leva 48: 14 de 17 casos de "a regra existia" eram de caminho; virou o `engine rules`).
- **Lições do autor:** "achei você aceitando muito fácil tudo" (31/10: medir antes do
  veredito); e na sessão zero (01/11): nada inventado, toda escolha nova vira pergunta, sempre
  com a recomendação do Designer; a campanha é overpower ao máximo.
- **Aprendizado** (`APRENDIZADO.md`): por que a mesa da dante narrava melhor (o host da klein
  puxa para engenharia; as correções de estilo ficavam só no DNA da dante; o DNA dela era
  denso, com correções por substituição). O texto pronto da postura (§2.1) espera na fila.

## Decisões do autor (2026-10-27, salvo indicação)

- **O Designer responde pelo design do Mestre** (2026-10-28): a condução do GM e o que a
  move, perto de cada GM; os Mestres "falham muito no design e têm tudo". Economia máxima de
  uso; passo a passo até o autor confiar no fluxo (`README.md`). Quem escreve o que o jogo lê
  segue sendo o DEV; o Designer pode abrir uma sessão DEV numa segunda aba para isso, depois
  do OK do autor ao passo (`README.md`, "A aba do DEV").
- **Igual ao DEV** (2026-10-31 e 2026-11-01): fecha com commit só de `design/` e push, tira o
  [Design] respondido da lista e retoma por cursor próprio (recado nº 0).
- **Máquina lê melhor** (2026-10-28, regra do DEV e do Designer): no que o Mestre lê, JSON,
  campo, índice e caminho no lugar de `.md` sempre que der (`README.md`).
- **Agnóstico ao agente** (já no AGENTS.md, topo e §1; o autor lembrou em 2026-10-28, ao
  recusar um estilo de saída só de um host): "tem que melhorar todos ou não implementamos". O
  que é de host só aponta para o projeto.
- Estúdio aprovado; referências "quanto mais, melhor" (Mushoku Tensei com o ecchi só
  adulto); desejo nunca é consequência (mundos poligâmicos).
- Orçamento por troca; retrato só quando o autor pede.
- Fraqueza nº 1: **mundo vivo, um universo**; depois cenário, personagens e mecânica.
- **Presente do indicativo** em toda mesa.
- **Apeiron é de graça e livre:** não tem o que ele quer (BIBLIA §3.6).
- **A marca deste mundo no Klein é o avô** (Gerhardt mandou matá-lo duas vezes; BIBLIA §4.5).
  O caso do nêmesis da klein (o avô) está encerrado.
- **Causa antes de drama** (BIBLIA §0): nada acontece para entreter o PC; nêmesis só com
  motivo gravado e decisão do NPC; o pacificador tem, no máximo, alguém incomodado com o
  porquê explicado; o teste é o PC que não faz nada (o autor já o fez num projeto parecido);
  o curador escolhe por causa e percepção, nunca por tensão; a bíblia é do sistema, não de
  uma mesa. O autor recusou o "nêmesis pronto" e o "espelho por arco": era drama forçado.

## Achados que guiam o trabalho

- **O mundo é uma casa:** 46% dos eventos da klein e 64% dos da dante no solar do PC
  (`medir.py`, 01/11), e os fios são todos sobre o PC. A causa é de regra: o mapa político só
  nasce "quando a campanha vira política", e o sorteio de fora de cena (`engine/world.py`,
  `forgotten_offstage`) só olha o elenco com `agent_state`.
- **O tempo não anda:** mais de 200 turnos = 18 a 25 dias (medido em 27/10), com relógios de 7 a 45 dias.
- **O Dante vencia pela estrutura:** arco que paga (o riso do Edric na Câmara), menu de ação,
  cortes de cena (11 de 20 turnos com corte, contra 0 na klein).
- Os turnos da klein são anteriores às levas 44–50: medir de novo depois de 20 turnos novos.
- Consigo ler o chat da SESSÃO e do DEV (list_events, busca); a dante, pela tag.
- `medir.py` no Windows: rodar com `PYTHONIOENCODING=utf-8` (o console cp1252 quebra no ↔).

## Próximo passo (ao retomar depois do /clear)

000000000000. **Recado nº 19** (`design/recado-dev-19.md`, v2, 03/11, liberado pelo autor e enviado ao Dev): **aplicado na leva 71 (`4d8de4b4`) e conferido** (pesos iguais aos do recado; simulação na cópia: os três erros recusam e passam; aceito: "adulta" entra por filtro, flag íntima ou adult_venue, não pelo sexo do gosto; a raça mais comum do lugar fica sem nome na prosa, decisão do autor). Ao retomar: medir o OOC da Vera na dante. Raça sai raça; `adult_venue` tira halfling e Migurd do bordel. `RACE_NOT_CONCRETE` (o rótulo político `race_povos_demonio` recusado), `RACE_NOT_NARRATED` (a prosa diz a raça) e o dado da demografia por continente (`races.json#demography`, pesos do Designer para Central e Milis; Continente Demônio fora). Vera: mestiça (autor), pesos aceitos. **Raça da Vera escolhida pelo Designer (03/11, o autor pediu): `race_meio_daemon`**, a mestiça concreta da lista (SM XI-6); o `race_mestico` pedia duas origens e o "sangue demônio" voltava ao rótulo. Casa com a prosa do T000085 sem retcon (pele cinza-azulada, cabelo branco, olhos violeta; 31 anos de 300) e o 💗 de 50% segue valendo. OOC ao autor: `profile.race` e CON 11 → 12 (o +1 da raça; o engine não aplica bônus); o `adult_venue` do OOC da leva 71 ainda não foi colado (0 locais na dante). Ao retomar: conferir a ficha e o `validate`. Desde 03/11 o autor joga a dante **no Claude**, não no Codex.
00000000000. **Recado nº 18** (`design/recado-dev-18.md`, v4, 02/11, liberado pelo autor e enviado ao Dev; o autor pediu o OOC primeiro): o desejo do PC. **Aplicado na leva 69 (`8addf9b1`) e conferido:** `profile.desire`, `DESIRE_ORIENTATION` (o flerte com o Gerard foi recusado na cópia), o dado no `turn add` com 💗 e a resposta inteira, 688 OK. Aceito: o dado sai no `turn add`, não no `apply` (o apply é tudo ou nada; refazer o lote reusa o registro). **Brecha pequena:** a ficha criada sem `sex` ou `birth` não é elegível e não rola, e um `set` depois não cobra o dado (fichas sem birth: 2 de 12 na dante, 5 de 44 na klein). OOC aplicado na dante no T000061 e conferido: `profile.desire` no Dante, `preference` fora, TR0001 com o texto novo, `validate` válido, a linha 🔞 com o desejo. Ao retomar: medir na dante as primeiras adultas novas e, se a brecha aparecer, recado ao Dev.
   O autor: Dante só se relaciona com mulheres (cis ou trans), e a preferência que pediu ao Mestre deve ficar viva.
   Medido: `profile.preference` gravada no T055 e lida por ninguém (0 no engine); orientação sem campo em mesa
   nenhuma; 4 adultas com ficha, nenhuma com o gosto. Pede `profile.desire` (`attracted_to`, `taste`),
   `DESIRE_ORIENTATION` no ponto de uso, o dado do engine para cada adulta nova do sexo certo (v4: humana 30%, as outras raças 50%, aparência infantil fora; o afeto à vista nos bestiais já é cânone, SM XI-6; o traço bom junto do corpo recusado, porque a ficha nega a crença) (o autor: "quanto menos o Mestre puder decidir… melhor") e o desejo na
   linha 🔞. Lição: o engano com Gerard e Pernida veio de ler a regra pelo par, não pelo PC.
0000000000. **Recados nº 16 e nº 17** (02/11). Medida da dante T055–T058: o OOC da
   leva 64 chegou em parte (`build` de 9 NPCs; o carregador F0018 para a escravidão; a tragédia sem ninguém); o
   OOC de Gerard e Pernida foi aplicado no T058; `validate` limpo. Escravidão e tragédia em 22 cenas sem, e nenhum
   🌑 nas duas cenas: com carregador, o aviso só volta na cena 40 → **nº 17** (o aviso volta a cada 5 com ou
   sem carregador; custo de 21 avisos contra 7 na klein, medido pelo Dev). O **nº 16** (a linha 📜 só com
   a cabeça da regra) leva o OOC da TR0001. Correção do autor: "eles são companheiros, não há envolvimento
   romântico"; romance com outros é o padrão e não pede regra. Liberados ("Pode mandar brasa") e **aplicados na leva 67 (`3c625e9`) e conferidos**: a linha 📜 do j3 com 333 caracteres (os 238 medidos não contavam o cabeçalho), o rearme sem `not theme_holders`, 682 OK; o OOC da TR0001 foi ao autor. Ao retomar: medir na dante se o 🌑 da escravidão volta na cena 25 e se o tema entra. O Dev fechou a leva A do motor de instituição (`646bee0`, simulação em `dev/playtest/leva66/transcript.md`), aberta para auditoria.
000000000. **Recado nº 15** (`design/recado-dev-15.md`, 02/11, liberado pelo autor e enviado ao Dev): idade e corpo de
   Gerard e Pernida. O autor decidiu: fora do romance com Dante, idade correta, romance possível com outros NPCs.
   O cânone (Bleach Wiki) não dá número; o piso é 1.000.000 de anos (são partes do Rei das Almas, e Adnyeus
   separou os Três Mundos há ~1 milhão de anos). O `age_of` aceita o número. Pede o OOC (`birth`,
   `physically_adult`, `build`, regra de mesa com `scope: mundo`) e um [DEV]: o recap mostra a regra de mesa
   sem o texto (lê `name`, e o formato usa `text`; 7 de 7 só com o id no j3). **Aplicado na leva 65 (`0f460e8`) e conferido:** o recap lê `name` → `text` → `lei.tema`; o teste reprova e passa; 679 OK. O OOC foi ao autor com o Pernida em 1,70 m (pedido do autor) e o `build` do Codex substituído. Custo: a linha 📜 do j3 foi a 3.068 caracteres → **recado nº 16** (`design/recado-dev-16.md`, rascunho, espera o OK do autor: só a cabeça de cada regra, 238 caracteres). Ao retomar: depois do OOC, rodar `validate` na dante.
00000000. **Recado nº 14** (`design/recado-dev-14.md`, 02/11, liberado pelo autor e enviado ao Dev): o D2 do j3.
   Medido: 11 blocos `🏛️ Leitura do salão` em 15 turnos, 0 opção de leitura nos 15 menus, 3 de 11 com
   veredito (T06, T07, T12). A causa é que a `narration.md` §6.4 perdeu o "opções" do SM ("incluir leitura
   de facções"), e a `abertura.md` do j3 nasceu com o bloco. A troca tem saldo 0 ("uma opção lê as
   facções"). Recusados: "sem veredito" (+14 B; medir antes) e o aviso no engine. **Aplicado (`7886c26`) e
   conferido:** frase exata, 14.788 B. A nota ao GM do j3 foi para o `dev/session-handoff.md` §3, não para o
   `retomada.md`, que é o "anteriormente" do jogador cego; aceito. O Dev agora faz as levas A e B do motor de
   instituição, depois o turno meta e o T13 do j3. Ao retomar: medir cada "pronto" do T13 em diante (blocos
   🏛️ = 0, opção de leitura em corte, veredito = 0).
0000000. **Recado nº 13** (`design/recado-dev-13.md`, v5, 02/11, liberado pelo autor e enviado ao Dev novo, depois do
   /clear dele): o tom adulto nas duas faces do Mundo Pleno. Medido na dante: o Mestre não abriu o `content.md`;
   0 escravidão, 0 bordel e 0 fome em 42 turnos; o 🌑 virou skip genérico 2 de 2 vezes (T028 e T054), porque o
   próprio aviso empurrava ("ninguém no estado" + "nunca por cena solta", o cânone cortado em 220 caracteres sem
   Asura, o skip zerando); 3 de 6 NPCs sem compleição. Pede: o AGENTS §13 positivo (+178 B, teto 15.650), o
   `absent` fora, o 🌑 com o trecho da região, o rosto pedido, `THEME_SKIP_NO_CARRIER`, o skip que adia 5 cenas,
   **o quadro de fundo como mangá** (uma frase visual sem gancho, que zera o contador; o autor: "não quero
   forçado, mas tem que ter o tema"), `profile.build`/`BUILD_MISSING`, a linha 🔞 no recap e o índice.
   **Aplicado na leva 64 (`f7be7a8`) e conferido:** AGENTS §13 ao pé da letra (15.616 B); a simulação
   (`dev/playtest/leva64/transcript.md`) cobre os 6 pontos (o skip recusado com a linha de Asura; o Udo como
   quadro de fundo, uma frase sem gancho, e o contador zera; o skip com carregador longe segura em 15; o
   `BUILD_MISSING` de Lina e Mira; a linha 🔞); suíte 678 OK. Aceitos os três ajustes do Dev:
   `BUILD_MISSING` no validate para `scene.present`; `THEME_SKIP_NO_SCENE`; sem ninguém no estado, o aviso
   volta a cada 5 cenas. **Erro do Designer:** o recado dizia "o skip zerando", mas o skip do T054 estava num
   `world.tick` e o engine o ignorou (o contador ficou em 20). Lição: conferir o contador no estado, não só
   o texto do skip. **Buraco:** Gerard e Pernida não têm idade na ficha, então ficam fora do `BUILD_MISSING`
   (`romance_eligible` falha); a idade é escolha da sessão zero e fica com o autor. Ao retomar: depois do OOC
   da leva 64 na dante, ver se o tema aparece como quadro de fundo e se os NPCs ganham `build`.
000000. **Auditoria conjunta do j3** (recado do Dev nº 1, `dev/recado-designer-1.md`, 02/11; trava retirada
   pelo autor). Laudo do T01–T07 em `design/laudo-j3-T01-T07.md`: narração 100% na máquina; D1 (g2), o menu
   `[Antecedente]` entrega a invenção da Terra pronta (3 de 6 jogadas institucionais) → **recado nº 12**
   (liberado pelo autor e enviado ao Dev, saldo 0); D2 (g1), a leitura do salão vira veredito (fila); D3, o
   ritmo (64 min em 7 turnos), não pede texto. A pergunta do Dev: é motor, não condução (5 de 5 com reação
   em cena, 1 de 5 lida depois); o Mestre decide 3 campos (dono, custo/estação, quem ganha e quem perde) e o
   `domain --season` faz o resto. Ao retomar: auditar o T08–T12 quando o Dev mandar o "pronto" de cada turno.
   **j3, decisões do autor (leva 63, `76ad507`):** recado nº 12 aplicado (`68972f0`) e conferido (texto exato,
   narration.md 14.788 B antes e depois); D6 → a persona aceita "várias quando forem passos de uma mesma
   decisão" (programa §4, decisão 11); D4 → lembrete `🎭 Oposição sem rosto` a cada 10 turnos (o autor não
   quis recusa); 2d4 → `roll --why` e `ROLL_RANGE_UNSOURCED` (sem linha no dice.md: o aviso basta); D5 aceito
   pelo Dev. Ficam comigo: D2 (a leitura do salão como veredito, g1, fila) e D3 (sem texto). O motor de
   instituição usa o desenho do laudo (`dev/session-handoff.md` §3, item 5). Ao retomar: auditar o T13 em
   diante quando o Dev mandar.
00000. **Recado nº 11** (`design/recado-dev-11.md`, 02/11, liberado pelo autor e enviado ao DEV): o [Design] da dante no T000046.
   Medido: 23 e 20 turnos por chat sem cursor; o `save_and_resume.md` proíbe oferecer salvar; o `⏳`
   de sessão (teto 50) nunca dispara porque a sessão atravessa chats. A venda: consenso no T000045, a
   narração "sem fechar a venda", e o menu perdeu a venda. Pede o `⏳ checkpoint` (turnos desde o
   cursor) e 3 trocas (−16 B): a consulta pedida acaba em
   decisão. Recusados: `CONSULT_UNRESOLVED`, medir por bytes e o "executar autorizadas" largo da mesa.
   **Aplicado na leva 61 (`14fe456`) e conferido:** 3 trocas fiéis, `test_retomada` 15 de 15,
   `test_project` 25 de 25. **Erro do Designer:** o teto 15 do recado contava os turnos meta; sem eles,
   só avisaria no T000046, na hora da reclamação. O DEV mediu, e o autor fixou o teto em 12 (a recontagem
   do Designer dá T000017 e T000043). Lição: medir com a mesma regra que o recado pede. O [Design]
   saiu do `dev/achados.md`. Ao retomar: conferir na dante se o ⏳ aparece e se o Codex salva no
   menu fora de luta; medir a próxima consulta ao grupo. OOC da leva 58 conferido na dante (`## Trilha`,
   `gm/quincy_assinaturas.json`, `validate` sem erro); a próxima luta real ainda não aconteceu.
0000. **Recado nº 10** aplicado na leva 58 (`10bfde8`) e conferido: diff fiel, `RoundAndControlTest` 3 de 3,
   simulação com ⚔️, 🎵, a aranha resistindo (9% por teste, +13 da tabela A) e as recusas na rodada pulada.
   `CONTROL_VS_AC` virou `CONTROL_NO_SAVE` (gatilho estrutural; aceito). Os 2 [Design] da luta saíram
   (`c3a4319`). Ao retomar: conferir na dante o OOC (`## Trilha` no DNA, `quincy_assinaturas.json` em
   `gm/`) e a próxima luta real. Registro do recado:
   (`design/recado-dev-10.md`, 02/11, liberado pelo autor e enviado ao DEV): o
   combate da aranha na dante (T039–T042). Medido: a aranha perdeu 3 de 3 vezes por um controle sem
   regra (Nervos rolados contra a CA, sem teste de saída), 2 rodadas viraram resumo (`menu: null`), e a
   brecha é a §1-A da narration.md, que mede o patamar pelo PC (Dante Imperial) e não por quem luta
   (Gerard e Pernida, Rei). Dante fora da luta é legítimo (autor). Pede: `conditions.controlado` (saída
   por VIT ou CON, a Constituição e a Sabedoria do D&D, correção do autor), `round_narration` com
   ⚔️ e 🎵, `narration.json#soundtrack`, 4 trocas com saldo negativo, `ROUND_WITHOUT_MENU`,
   `TURN_SKIPPED` e o aviso `CONTROL_VS_AC` (medir antes). OOC: `## Trilha` no DNA da dante pela
   pesquisa Quincy da tag (`quincy_visual.md`, `quincy_assinaturas.json`). Ao retomar: conferir o diff
   da leva e jogar uma luta na cópia.
000. **Recado nº 9** aplicado na leva 57 (`5c0150c`) e conferido: textos fiéis (oráculo −9 B, não −11),
   os 3 testes novos passam, a simulação recusa o `mundo:A` e o "anel de 200 cobres", `validate` da dante
   sem erro. Os dois [Design] saíram para o `achados_feitos.md` (`035985e`). Ao retomar: conferir na
   dante_silbern se o OOC da leva 57 chegou (próximo pedido de guilda nasce com `briefing`). Depois, o item 3
   e a fila. Registro do recado:
   (`design/recado-dev-9.md`, 02/11, liberado pelo autor e enviado ao DEV): os
   [Design] T000031–32 e T000037 da dante. Medido: o pedido A nasceu em 7 oráculos e 4 turnos (6 dos
   13 oráculos da campanha), 12 de 15 opções pediam o campo seguinte; a personalidade estava certa
   na ficha (1 turno de 4 fora, e ali os NPCs anunciavam o menu). CD 21 = acima do teto mortal
   (`scale_bands`), o GM usou o rank da quest. Três textos (`guild.json#quest_card`, menu −26 B,
   `oracle.md` §2 −11 B) e três recusas (`QUEST_NO_BRIEFING`, `ORACLE_IS_PRICE` 2/2 sem falso
   positivo em 108, `DC_WORLD_ABOVE_MORTAL`). Ao retomar: conferir o diff da leva, tirar os dois
   [Design] do `dev/achados.md` para o `achados_feitos.md` e conferir o OOC na mesa.
   Fichas da dante conferidas em 02/11: recados nº 7 e nº 8 aplicados, `validate` sem erro.
00. **Recado nº 8** (`design/recado-dev-8.md`, 02/11): aplicado na leva 56 (`71456aa`) e
   conferido: `origins.json#existing_character_paths.canon_in_sheet`, com as três travas; a remissão
   vai em `abilities.traits[].canon` (o DEV mudou do `source`, que guarda a procedência no mundo;
   aceito, é o campo da Herança); `engine rules` acha. O [Design] saiu do `dev/achados.md`. O OOC
   (os 4 traços e a imortalidade do Gerard: só o Auswählen do Rei o mata) está com o autor para
   o Codex. Ao retomar: conferir na dante_silbern as fichas do Gerard e do Pernida (`canon` nos
   traços, Hoffnung como traço) e `engine validate`; depois responder o [Design] T000031–32
   (Gerard avaliador cauteloso; mesma causa: "personalidade do cânone" sem dizer qual).
0. **Recado nº 7** (rascunho, `design/recado-dev-7.md`, 02/11): o [Design] da dante_silbern
   sobre reserva de mana, sombra e filhos Quincy. Medido: o Mestre do Codex respondeu certo ao
   que está gravado; o erro foi da sessão zero (o Fragmento herdou "reserva 5" da mesa antiga
   sem pergunta; a Letra perdeu a reserva e a bênção juntas). O autor decidiu, tudo na
   recomendação: os dons do Dante não reservam (`mechanics.lend_free`, regra do universo
   intacta); a sombra é dom autorizado e revogável; filho de Quincy nasce Quincy pelo sangue
   (`sangue:pc_dante`), e **todo Quincy é ligado ao Rei**: o Auswählen toma ou reparte (cap.
   607–608: revive o Schutzstaffel com o que toma dos Sternritter); mana fica 4000.
   Parte A aplicada (leva 55, `2fb10dc`) e conferida: diff fiel, `test_heritage` 27 de 27. O
   [Design] saiu do `dev/achados.md`, e o registro já está no topo do `achados_feitos.md`. A parte
   B (o OOC) está com o autor, para colar no Codex; conferir na mesa depois.
   §C (o filho do próprio PC no `blood`, como o eco de `descendants`) aplicado (`3959ced`) e
   conferido. A linhagem do cânone (Echt + Echt = Echt; qualquer mistura = Gemischt) vai no OOC
   da parte B, que o DEV reescreveu e o autor colou no Codex (02/11). O recado nº 7 está
   fechado do lado do engine. Ao retomar: conferir na dante_silbern se a mesa aplicou o OOC
   (`lend_free` na ficha do Dante, sem o "reserva 5", sombra autorizada com `dom:pc_dante` no
   Gerard e no Pernida, tabela Echt/Gemischt na `sessao0.md`) e rodar `engine validate`.
1. **A campanha nova:** conferida em 01/11 e fiel ao rascunho (ficha com 30 efetivos, Imperial
   e Rei, mana 4000, as bênçãos e as Dádivas; o total destrancado no reencontro da taverna;
   Aden, Gerard, Pernida, Hans e Marta; Walter 4×5 dias, Konrad e Edmund 6×5; quatro fios,
   o Conclave como `politico` porque o engine não tem natureza "fé"). Medir depois de 20
   turnos. Se o Mestre for o Codex CLI, as conversas dele ficam em `~/.codex/sessions/` e dá
   para lê-las para medir.
2. **Recado nº 6** (rascunho, `design/recado-dev-6.md`): o que o Mestre sabe só na memória
   do Claude (6 lacunas) e os ponteiros de narração no `rules/index.json` (6 de 8 perguntas de
   forma erram). O autor decidiu A5 e A6 (01/11: toda mesa); texto pronto feito (21 trocas, −252
   bytes; a A6 tira a "Criação Express" de todo lugar) e 6 linhas do índice (8 de 8 na
   cópia). Aplicado na leva 54 (`339bb55`) e conferido: 21 de 21 trocas, 8 de 8 ponteiros no
   projeto real. A parte B (§F: os 3 buracos da simulação, 3 trocas, −72 B, e o
   `cosmologia.json`) aplicada (`73e2cc0`) e conferida. A parte C (§G, o ponto de partida no passo 1, saldo
   0) aplicada (`f32e954`) e conferida. O recado nº 6 está fechado; medir a próxima sessão
   zero e 20 turnos do Codex.
3. `dev/achados.md` tem [Design] novo? Medir e responder (`README.md`, "[Design] respondido").
4. **Fila**, um passo por vez e com o OK do autor (a triagem antiga está no git, `cec4c92:design/pesquisa/dores-demiurgus.md`):
   1. Regras do Mestre (o DEV aplica):
      - o que para a cena (D6), em JSON no `rules/narration.json`, ao lado do
        `combat.json#composite_turn.stops_when`;
      - montagem e extras (D4, D9);
      - a postura do Mestre e as correções gerais (`APRENDIZADO.md` §2), por troca, saldo ≤ 0.
   2. Economia e medida: recap menor e em ordem (D12; 22 KB na klein) e `retcon.kind` (D11).
   3. Objetivos de NPC que fecham com o arco (D3).
   4. Menu "até 5" em vez de "5 sempre" (D5, decisão do autor).
   5. Depois: os §2–§5 do recado nº 1 (o sorteio fora de cena inclui os poderes, relógio de
      camada alta por cena, aviso de órbita, porta declarada), o motivo de NPC fora do ⚙️ (D7)
      e duas falas reais por NPC na ficha (D4).
   Já feito: D1 (assinatura, leva 49) e o §1 do nº 1 (leva 52). Recusados: D2 e o
   `validate --recado`; D10 era do DNA da dante e saiu com a mesa.
5. Depois: F4 (ficha visual), F5 (as policies por troca, com simulação) e F1 (o que vale da
   pesquisa, pelo git, vai para `CONHECIMENTO.md`; começar pelo `caminho_do_gm.md`).
6. Sempre: causa antes de drama (BIBLIA §0); o design é do sistema e de todo agente; o que
   não melhora todos não entra; nada que aumente o uso por turno.
