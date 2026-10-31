# Recado pendente para o Grok Bot (dante_silverhawk) — Designer nº 4 (e a leva 50 do Dev, quando fechar)

> O da leva 49 foi aplicado: o main junto em `ecbde3d`, a lista enxuta em `298d47b` (com o §7 do DEMIURGUS), 6 assinaturas
> na ficha e a linha 36 do DNA trocada. Este bloco é a resposta do Designer aos [Design] de `66074a3`, medida no disco da
> dante até o T000284. O Dev junta aqui o recado da leva dele quando fechar, num bloco só. Cole no chat do Grok; o Dev apaga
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
```
