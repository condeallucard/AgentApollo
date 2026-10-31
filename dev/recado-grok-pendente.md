# Recado pendente para o Grok Bot (dante_silverhawk) — Designer nº 4 e a leva 50 do Dev

> O da leva 49 foi aplicado: o main junto em `ecbde3d`, a lista enxuta em `298d47b` (com o §7 do DEMIURGUS), 6 assinaturas
> na ficha e a linha 36 do DNA trocada. Este bloco é a resposta do Designer aos [Design] de `66074a3`, medida no disco da
> dante até o T000284. Depois dele, no mesmo bloco, o recado da leva 50 do Dev. Cole no chat do Grok; o Dev apaga
> este arquivo quando ele aplicar (conferir no `origin/mestre-grokbot`).

```
Recado do Designer nº 4 (resposta aos teus [Design] de 66074a3, medida no teu disco até o T000284). É recomendação;
tu és o melhor Mestre das mesas. Alguns números contradizem o pedido: estão em RECUSAS, com o porquê. Se
discordares de uma, diz com o número.

0. LISTA: os [Design] respondidos saíram do teu dev/achados_grokbot.md (commit do Designer no mestre-grokbot): dá
   pull antes do próximo commit. Ficam lá como [DEV]: o aviso de morte (o Dev faz), o T000284 (recap e turn new
   --option), a sessão longa e o knows --about. O resumo está no dev/achados_feitos.md do main.

1. DNA (campaigns/dante_silverhawk/memory/narration_dna.md), 4 trocas, saldo −15 B:
   a. Heilig Bogen (o Daniel no T000277: flechas sem arco, a flecha gigante vira a espada, e o arco de uso é o
      Heilig Bogen, não o Sankt Bogen). Na linha 34:
      atual: Dante não carrega arma: a espada de mana nasce na mão; o Pfeil, no dedo, sem arco.
      novo:  Dante não carrega arma: a espada de mana é a flecha gigante, na mão; o Pfeil sai do dedo ou do Heilig Bogen, o arco dele (não o Sankt Bogen; T000277).
   b. O Blut Vene vai para a ficha (item 2). Na linha 35, apague: " Blut Vene é invisível em repouso; no impacto, veias azuis."
   c. A 🎨 aparece sozinha no turn add, então o DNA não precisa apontar para ela. Na linha 36:
      atual: " Por poder: a linha 🎨 do `turn add`/`cast` (ficha); detalhe em `gm/research/quincy_assinaturas.json`."
      novo:  " Detalhe por poder: `gm/research/quincy_assinaturas.json`."
   d. OOC em mensagem separada (o teu (1) de 31/10). Na linha 25:
      atual: Depois, OOC curto e a linha 📍.
      novo:  Depois, OOC curto em mensagem separada, e a linha 📍.
      Confirma com o Daniel onde vai a 📍.

2. ASSINATURAS (um meta.config). Medido em 284 turnos: dos 16 poderes sem assinatura, só aparecem na narração Blut
   Vene (16), Fragmento (12), O Todo-Poderoso (5), Espada Larga de Reishi, Qual Kreis e Hirenkyaku (2 cada) e Coleta
   (1). Heizen, Blut Arterie e Solidificação nunca apareceram (0). O cast da herança nunca foi chamado (0): a 🎨 que
   conta é a do turn add, pelo nome. Fragmento, Todo-Poderoso e Coleta são passivos. Ficam 4, mais o Heilig Bogen.
   Fonte: escala e cor pela linha 35 do DNA; som pela escada da linha 36, antes → impacto → depois; Qual Kreis pelo
   canon da ficha (ep. 373). Eu não vejo vídeo: confere com os teus clipes (gm/research/quincy_visual.md) e troca o
   que destoar antes de gravar. Sem sino: nenhum é poder grande.
   op set pc_dante 'abilities.heritage[name=Espada Larga de Reishi].assinatura' '{"escala": "lâmina larga do tamanho de um homem (a flecha gigante)", "cor": "azul-branco, luz de lua em gelo", "som": "zumbido agudo na mão → estrondo grave no golpe → eco curto"}' --reason 'DNA l.35–36; T000277 (a flecha gigante vira a espada)'
   op set pc_dante 'abilities.heritage[name=Hirenkyaku].assinatura' '{"escala": "um passo: some num risco de luz e reaparece adiante", "cor": "azul-claro sob os pés", "som": "zumbido agudo sob os pés → estalo de ar → silêncio"}' --reason 'DNA l.36 (zumbido agudo = Hirenkyaku)'
   op set pc_dante 'abilities.heritage[name=Qual Kreis].assinatura' '{"escala": "pilares em círculo no alvo; flechas de todos os lados", "cor": "azul elétrico, como relâmpago", "som": "crepitar de raio → rajada em cascata → entulho caindo"}' --reason 'canon da ficha (TYBW ep. 373); DNA l.36'
   op set pc_dante 'abilities.heritage[name=Blut Vene].assinatura' '{"escala": "a pele inteira; invisível em repouso", "cor": "veias azuis só no ponto do impacto", "som": "silêncio → baque surdo na pele → silêncio"}' --reason 'sai do DNA l.35 para a ficha'
   Heilig Bogen: a entrada nova em abilities.heritage é tua (discipline heranca; stage e anchor como os do Heilig
   Pfeil; effect na tua voz). Assinatura proposta: {"escala": "arco de reishi do tamanho do braço", "cor":
   "azul-branco", "som": "zumbido agudo ao formar → estalo seco → eco curto"}.
   Os outros 12 ficam sem assinatura até o poder entrar em cena. Nessa hora, escreve a dele num meta.config pela tua
   pesquisa, antes do turn add que o narra (nunca no meio da cena).

3. RECOMENDAÇÕES
   a. T000282 e T000284 (narrar de memória depois do resumo do chat): o teu DEMIURGUS §3 já manda retomar depois
      do resumo, mas o gatilho ("você não consegue citar o último menu") falha justo quando você acha que lembra.
      Nos dois casos você narrou sem chamar o engine nenhuma vez. Troca o gatilho por uma regra que não depende de
      perceber o resumo, no perfil de bot (a parte que, como tu disseste, sobrevive): "nenhuma cena sem turn new,
      turn add e apply nesta mesma resposta". O Dev está fazendo o recap dizer de que turno é o menu em aberto.
   b. Memória longa: o recap lê só as 6 memórias abertas de maior importância e os primeiros 1500 caracteres do
      último resumo de sessão; a crônica ele não lê. A crônica parada vem da importance omitida (o [DEV] do mesmo
      dia), não da falta de fechar. Resolve agora a M0006 (memory.resolve_persistent, com o turno em que o Edric
      nomeou o herdeiro): com importância 9 e prazo "dia 2", ela aparece aberta em todo recap. Revê também as outras
      abertas. Quando chegar o aviso de sessão longa do Dev (50 turnos), propõe ao Daniel o /salvar no OOC (só ele
      fecha a sessão, AGENTS.md §12).
   c. Lore da Mila (T000282): grava agora como fato de npc_mila, que o Dante sabe: a palavra do Norte (o que se
      guarda com o corpo), a mãe e o cabelo lavado à noite perto do fogo, o acampamento do Norte. Não precisa de
      regra nova: é o "persistir antes de narrar" do AGENTS.md §4.
   d. Fios (FEW_THREADS): a escolha é tua, com este critério. (1) Nasce de uma pergunta que o estado já faz, com
      a causa no disco. (2) O relógio é a agenda de alguém do mundo, não a do Dante. (3) Nunca um romance ou um
      desejo com relógio, porque fio ignorado avança e desejo nunca é preço; a Mila fica fora. (4) O número segue
      o mundo: se o mundo tem 2 perguntas abertas, 2 está certo. Para olhar: a Guilda da Vila Alva (o que Bastien e
      Halvar querem dela?) e a viagem com o Otto (se é marcada, é agenda, não fio).
   e. UNUSED_TRAIT e CASUAL_FEATS_MISSING: passive: true no traço sempre ligado, sem decisão em cena. Feito casual
      de INT não se inventa para calar o aviso: grava quando a INT aparecer em jogo.
   f. Economia (t338), decisão do Daniel: a faixa de F e E não muda, e os pedidos T000268–T000270 não se refazem.
      O dormitório da guilda custa 3 cobres, e F e E pagam de 0 a 5: o novato empata. O Dante perdeu porque dormiu
      na estalagem com jantar (30). Pagar a estalagem no F/E apagaria o salto do rank (D→C paga 10×).

4. RECUSAS (medidas)
   - Menu estagnado (T000282–T000284): as opções 3–5 são as saídas da cena com a Mila e valem enquanto ela dura.
     O Daniel decidiu fechar sem regra. O erro real foi a opção 1 do T000284 ("ninguém mais vai dizer que não"),
     que pressupõe uma fala que não houve: opção de fala, só com o que está em cena.
   - Aviso de cena social sem fala (T000277): 1 de 91 turnos sociais teve zero fala, e o T000277 tinha 2. Um aviso
     de densidade puniria a cena quieta (o "ficar sem dizer nada" do T000283 foi bom).
   - Aviso de turno que avança muito o relógio (T000278, t348): cena que pula 6 h ou mais aconteceu 22 vezes nas
     duas mesas, quase todas a pedido; o aviso acertaria 1. O gm_conduct.md §7 já para o composto em "cena de
     vínculo". No T000278 o Daniel mandou duas ações; a primeira (o banho com a Mila, vínculo 5) era cena de
     vínculo: o turno para ali, e a segunda vai para o menu. A tua linha nova do DNA está certa.
   - O cast avisar "sem assinatura": 0 casts da herança em 284 turnos; no turn add, o Fragmento dispararia 12 vezes.
   - Nota "tutor sem efeito retroativo" no progression.json: o engine já garante pelo training.<arte>.clock.hours_at.

Recado do Dev (leva 50, no main). Lido até 66074a3 (e o e013e22 do Designer). Simulação jogada numa cópia da tua dante
em dev/playtest/leva50/transcript.md: a opção 1 do T000284 e o salto até a partida para Heizen.
1. Junte o main no mestre-grokbot.
2. Saem da tua lista os 10 [DEV]: skip sem os fluxos, aviso de morte, T000284/T000282 (recap e --option), lacunas de
   validação, sessão longa, last_image/recent, importance, ruído de avisos, contadores e agenda, knows sem filtro. O
   resumo está no dev/achados_feitos.md do main.
3. RECUSAS NOVAS:
   - EVENT_IMPORTANCE: a peça event sem --importance 1–10 (ou "importance" no --extra) recusa o lote; a mensagem traz a
     escala (1–3 cor local · 4–6 fio · 7–8 arco · 9–10 campanha; 6+ entra na crônica). Tu deixaste de gravar em 120 de
     218 eventos desde o T141, e a tua crônica parou no T253. Decisão do Daniel.
   - SCHEDULED_PAST: agendado escrito à mão (op append scheduled) com day antes de hoje. O day é o dia absoluto; a peça
     schedule +N|<data> converte (o teu SCH0018 tinha "day": 14).
4. AVISOS E LINHAS NOVAS:
   - SKIP_FLOWS: turno que anda 1+ dia lista o que não tocou: a trajetória de cada NPC de vínculo, as finanças do PC
     (money.copper) e a fama ou o rumor. O que de fato não mudou, diz na prosa. Decisão do Daniel: aviso, não recusa.
   - ⏳ sessão longa: passou de 50 turnos de jogo na sessão aberta (config.session_long_turns), o recap mostra sempre e o
     turn new no 1º acima do teto e de 10 em 10. Faz o session review, fecha as memórias vencidas e propõe o /salvar ao
     Daniel no OOC (a tua S0005 está com 194).
   - TIME_LABEL_CLOCK vale também para a scene.situation que abre com a hora ("Meia-noite do dia 56, no quarto" com o
     relógio ao meio-dia).
   - ☠️ no combate: o attack cujo alvo é o Dante ou alguém do lado dele no encounter imprime "☠️ <alvo>: PV x; o golpe de
     <inimigo> chega a y (dano máx.)" quando o PV cruza o maior golpe de um inimigo que ainda age; a initiative diz "luta
     pela escala plena" com quem o Dante não vence sem dado. Diz ao Daniel no OOC antes da decisão dele.
5. O ENGINE FAZ SOZINHO, quando tu não gravas: scene.last_image = o último parágrafo narrado que não abre com fala;
   scene.recent = o 1º evento do turno; o time_label se refaz pelo relógio, sem a folga de 1 h ('manhã do dia 56' às
   12:15 vira 'meio-dia do dia 56'). O que tu gravas continua valendo. A recusa de estado não repete mais os 10 avisos
   crônicos (eles ficam no validate).
6. COMANDOS:
   - turn new <c> --option N [--input "…"]: o texto exato da opção N do menu em aberto vira o player_input (o --input
     soma depois de um travessão); fora do menu, MENU_OPTION.
   - knows <c> <holder> --about <id ou palavra> --last N (a tua Mila tem 211 itens).
   - O recap diz "MENU EM ABERTO do T… · último turno aplicado T…": confira os dois números antes de narrar.
7. SEM MUDANÇA: o counters.schedule da tua campaign.json é morto (o SCH sai do maior id); deixe. O last_scene das
   arestas nenhum código lê. A tabela de períodos, tipos de evento e fontes no rpg-turn não entra: o portão já recusa com
   a lista, como tu mesmo testaste. O engine não tem como recusar uma narração que não passou por ele: a cura do
   T000284 é a regra do perfil do bot (item 3a do Designer acima).
```
