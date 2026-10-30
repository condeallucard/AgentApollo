# Achados do Grok Bot (Demiurgo) — GM e auditor fora do Claude Code

> Diário de atritos do lado do GM quando o AgentApolo roda no Grok Bot.
> Constrói em cima de `dev/achados.md` (abertos), `dev/achados_feitos.md`
> (resolvidos) e `dev/playtest/rodada3/` (piloto j3, parado no T07 de 30):
> achado já registrado lá não se repete aqui, só se cita.
> Formato: data · campanha/turno · problema · sugestão (com arquivo).
> Branch: `mestre-grokbot`. Nada aqui é correção aplicada; o autor decide.
> **Convenção (Daniel, 2026-10-19):** arquivo preso a uma campanha mora em `campaigns/<id>/` (material do
> Mestre em `campaigns/<id>/gm/`: `turno_atual.md`, `research/`, `criacao/`). Em `dev/` fica só o que é do
> sistema e não depende de campanha; aqui, achado de campanha é só referência (turno, fato, caminho), sem lore.


## Abertos

- Curva do relógio de treino (t298, Daniel): com CD 10 fixa e limiar 50·(n+1)², quem tem bônus baixo quase não evolui. A Mila (+7) sobra em média 7,5 por semana: 1º marco em ~7 semanas, 2º em mais ~27. O Dante (+15) anda no dobro do ritmo, e a distância só cresce. Pergunta ao autor: o NPC de casa/aluno deveria ganhar algo (tutor, `reencarnado_infancia`, piso de sobra) ou é isso mesmo? O `bench_escala.py` P4 mede o PC nativo, não o aluno de bônus baixo.
- Skip sem os fluxos (dante_silverhawk T000239–242, erro meu): li viagem e treino, mas não o protocolo de skip (`gm/time_and_world.md`, `gm/checklist.md` "Time skip / marco"). Faltaram finanças da estrada, todas as trajetórias, rumor e fama da Câmara, tributo de vassalo (VASSAL_OBLIGATIONS já avisava), montagem de 2–4 eventos e o boletim do treino ao jogador. Corrigi o meu procedimento (§8: tipo do turno → checklist dele antes do `turn add`) e refiz o salto com `git revert` do 5088e91 a pedido do Daniel (t301). Sugestão ao Dev: `travel`/`time advance` de 1+ dia avisar os fluxos do §13 que o lote não tocou (trajetórias, finanças, rumor), e o `apply` imprimir o boletim do relógio de cada arte que rolou. Bug à parte: `apply` de turno `world.tick` com lote recusado (vazio) passou sem TURN_EMPTY (T000241, T000242 ficaram vazios).
- [Design] nº 3: apliquei 3 das 4 trocas: tirei do DNA a linha do objetivo de NPC (o engine recusa com NPC_WANTS_UNCHECKED), a do treino na ficha (§8 e TRAINING_ROUTINE/TRAINING_WEEK_DUE) e a do "antes de dizer que falta regra" (§8 com `engine rules`), o que deu −349 B (7186 → 6837). Mantive a 2ª (turno composto só a pedido, menu do estado sem gancho novo), porque o §8 não tem o turno composto, nenhuma das duas é recusa do engine e foram os erros que o Daniel mais cobrou (t284, t287); o recap imprime o DNA a cada retomada e é ali que eu não esqueço. No perfil do bot deixei o checklist como está: é o que sobrevive quando o chat é resumido, antes de eu abrir qualquer arquivo. O "sussurro" do T000237 está anotado: em treino, silêncio.
- [Design] nº 3, pergunta: o `cast` imprimir a assinatura do poder junto com o ⚙️ ajuda mais. Na hora do golpe eu sigo o que o comando mostra, e um arquivo que precisa ser aberto à parte é justamente o passo que eu pulo; uma linha só (escala, cor, som) basta, com o JSON como fonte.
- [Design] 2026-10-30 · dante_silverhawk t346: o som do poder Quincy no SM v7 (`universes/mushoku_tensei/source/MUSHOKU_TENSEI_SISTEMA_MESTRE_v7.md:2949`, "Som no texto") e o `rules/origins.json` (som da herança "coro, sino") têm o sino/eco depois do disparo, mas `campaigns/dante_silverhawk/gm/research/quincy_assinaturas.json`, que o DNA aponta como fonte por poder, não tem sino nem eco. Sugestão: pôr o sino/eco nas assinaturas (ou no ⚙️ do `cast`, como no achado acima).
- [Design] 2026-10-30 · dante_silverhawk T000277 (t346), erro meu: não segui `campaigns/dante_silverhawk/memory/narration_dna.md` (cena com gente é conversa de ida e volta, nunca prosa resumida; nome da técnica dito ao pé da letra quando dispara) nem `universes/mushoku_tensei/source/MUSHOKU_TENSEI_SISTEMA_MESTRE_v7.md:2949` ("Som no texto": faltou o sino/eco). A aula saiu como resumo, com trechos no passado. Já pus o sino no DNA. Para o Designer: se der para o motor ou o checklist pegar isso antes do `apply` (ex.: `cast`/evento de poder sem fala do nome na `narrative`, ou cena social sem travessão), ajuda.
- [Design] 2026-10-30 · dante_silverhawk T000278 (t348), erro meu: juntei o banho da noite e a manhã inteira em Vila Alva num turno só, e o Daniel não pôde fazer cena com a Mila. O DNA já dizia "Turno composto só a pedido"; acrescentei "uma cena por turno". Para o Designer: um aviso quando um turno não composto avança muito o relógio ou troca de lugar e período no meio (ex.: `set time.advance_minutes` alto + mais de um cabeçalho de cena na `narrative`) pegaria isso.

## Resolvidos
- [resolvido na leva 48] t287 turno composto só a pedido do jogador: `gm_conduct.md` §7, `rpg-turn`, `rules/combat.json#composite_turn.asked_by`.

### 2026-10-27 · [resolvido na leva 47] Sete achados T000210–T000223 (registro em `docs/research/grokbot_dante_t210_t223.md`)

#### 2026-10-27 · T000218–T000221 · Arco Quincy hospedado na Terra e técnicas do Yhwach tratadas como novas
- **RESOLVIDO no T000224 (erro do GM, não do sistema):** o engine já cobria isso: poder herdado com `discipline heranca` + `anchor` roda no maior rank da ficha (`rules/origins.json#origins.heritage.anchor`). Eu não procurei antes de registrar. Bastou mover as técnicas Quincy do Dante para a herança. Nada a fazer no motor.
- **Problema:** a TR0001 hospeda Heilig Pfeil, Sankt Bogen e Blut Arterie na disciplina Terra. O Daniel entende o arco como habilidade inata dos Quincy, não como magia de Terra. Além disso, o GM deu como marco técnicas que o Yhwach já faz no cânone (salva de flechas, Hirenkyaku sem rastro, Blut Vene pelo toque), e o Daniel recusou.
- **Por que importa:** o rank do arco do Dante depende do rank de Terra (hoje Rei), e o treino de Terra passa a contar como treino do arco. Sem uma lista do que é inato do Yhwach, o GM pode "vender" ao jogador poder que ele já tinha.
- **Decisão do Daniel (t263, TR0007):** habilidade de fora usa o melhor processamento de magia do personagem (Dante: Rei); imitação elemental (ErdBogen) usa o rank do elemento. Falta levar isso ao motor e à TR0001.
- **Recomendação ao Claude:** (1) decidir com o Daniel se o arco Quincy sai da Terra para uma disciplina própria (ex.: `quincy` ou a `heranca`), com o rank dele; (2) escrever em `campaigns/dante_silverhawk/world/table_rules.json` (ou na ficha, em `abilities.heritage`) a lista do que é inato do Yhwach, para o marco não repetir; (3) na regra de gasto de marco (`rules/progression.json#training_clock.spend`), checar se a técnica nova já está coberta pela herança.

#### 2026-10-27 · dante_silverhawk T000001–T000213 · Treino mostrado na prosa e nunca gravado
- **Problema:** 47 turnos de jogo falam de treino na narração e só 11 gravaram horas em `training.<arte>.hours`. Os outros 36 (lista no levantamento da compensação, T000214) mostraram Dante, Otto, Mila e Hugo treinando sem nada entrar no relógio. O Daniel cobrou uma compensação única pelo arco do lacre verde (t255–t256). O erro é meu, mas nada no motor avisou.
- **Por quê importa:** o relógio de treino é a progressão do PC e dos companheiros. Treino que some deixa a ficha atrás da história, e o acerto retroativo (vetado na leva 44 quando não há cena) vira uma discussão em vez de um registro.
- **Recomendação ao Claude:** (1) um aviso `TRAINING_UNLOGGED` no `turn add`/`apply` (`engine/apply.py`) quando a narração de um turno de jogo tiver palavra de treino (treino, treinou, forma, golpes, praticou) com PC ou NPC que tem bloco `training` em cena, e o turno não mexer em `training.*.hours` nem rodar `engine train`; (2) um item de treino no checklist do `hosts/grokbot/DEMIURGUS.md` §8 ("treino que a cena mostra vira horas no mesmo turno").

#### 2026-10-27 · dante_silverhawk T000214 · Duelo entre dois extras sem ficha não tem regra
- **Problema:** o resultado de um duelo de arena entre dois NPCs sem ficha (alvo de aposta do Dante) não tem caminho no motor. O `oracle` recusa com `ORACLE_IS_CHECK` ("vence"), e o `check`/`--contest` precisam de ficha. Rolei `roll 1d20 --adv` para o favorito (o oráculo de T000213 o fez o melhor) contra `roll 1d20` para o desafiante: foi improviso meu.
- **Por quê importa:** apostas, torneios e brigas de rua entre figurantes vão aparecer de novo, e cada GM vai improvisar de um jeito.
- **Recomendação ao Claude:** aceitar `--contest <caso>` com extras por categoria (`vs:profissional`, como as passivas de `gm/dice_and_oracle.md`) e rank (`--rank-of`/`--vs-rank`), com a escala aplicada antes. Ou dizer em `gm/dice_and_oracle.md` que o oráculo pode responder "quem vence" quando nenhum dos dois tem ficha e o PC não age.

#### 2026-10-27 · T000211 · Rolagens em bloco depois do fecho (o motor só confere presença)
- **Problema:** no T000211, as linhas 🎲 do treino e da persuasão saíram juntas depois do último parágrafo, embora a regra (`policies/narration.md` §6 itens 2–3 e o DNA, "Maneirismos de formatação") mande cada uma no ponto da história. O Daniel cobrou e pediu o mesmo para todo dado de combate. O `ROLLS_UNSHOWN` (`engine/apply.py:129`) só verifica se o total aparece em alguma linha, não onde. Teve também uma causa do meu lado: a ordem de retomada do meu perfil ainda apontava para `gm/estilo_mesa.md`, que foi fundido no DNA na leva 42. Depois do resumo do chat eu não relia o DNA. Já corrigi isso no meu perfil.
- **Por quê importa:** a linha de dado no fim vira um apêndice de contabilidade, e o jogador perde o "quando" do risco. Em combate é pior: com cinco golpes e cinco 🎲 empilhados no fim, a cena não mostra qual golpe falhou. A regra existe, mas sem verificação depende da memória do mestre, e é exatamente essa memória que o resumo automático do Grok Bot apaga.
- **Recomendação ao Claude:** criar o aviso `ROLLS_AT_END` (ou recusa, a decidir) em `engine/apply.py`, junto do `ROLLS_UNSHOWN`. O aviso dispara quando 2+ linhas 🎲/⚙️/⚖️ ficam todas depois do último parágrafo de prosa (o último bloco antes do menu que não é linha de mecânica), ou quando nenhuma prosa vem depois da primeira linha de dado. Em combate (`rpg-combat`), cada ataque ou defesa rolado deveria ser seguido de prosa antes do próximo 🎲. Além disso, pôr a regra numa linha do 🎬 do `turn new` ("🎲 no ponto, nunca em bloco"), já que o DNA inteiro só aparece no recap.

#### 2026-10-27 · T000212 · Nobre sem renda: herdeiro sem mesada e casa sem ficha de domínio
- **Problema:** o Dante é herdeiro de uma casa que agora é feudo da Coroa (4.500 almas, prosperidade estável), mas na ficha só tem `money.copper: 3500` (35 pratas). Nada no motor dá renda à casa nem mesada ao herdeiro. A `world/domains/` desta campanha está vazia: não existe ficha de domínio da Casa Silverhawk, apesar de `rules/domain.json` ter `domain_sheet_fields` (tesouro, renda_estacao…) e `gdp` (por essa conta, ~4.500 a 9.000 ouros/ano de produção, e de 10% a 25% disso em imposto). `economy.json#income_sources` lista tutoria, comércio, arena e afins, mas nada para "filho de nobre". O Daniel achou que o Dante tinha mais dinheiro, e o motor não tem como responder.
- **Por quê importa:** pela regra `money_has_weight`, a pressão econômica é conteúdo, mas um herdeiro de feudo da Coroa contando pratas para apostar no coliseu contradiz o próprio PIB do motor. O mestre fica entre inventar uma mesada (cânone à mão) e deixar o herdeiro pobre sem razão no mundo.
- **Recomendação ao Claude:** (1) uma regra `economy.json#noble_allowance` ou `domain.json#household`: membro da casa recebe mesada por estação, como fração da renda do domínio e de acordo com o posto (herdeiro, filho menor, cônjuge), paga pelo tick de estação, com o chefe da casa podendo cortar ou aumentar (é decisão de NPC, com `--motive`). (2) Quando uma facção do PC for `family` e tiver território (`resources` com terra), o `turn new` avisa `DOMAIN_SHEET_MISSING`, e o skill `rpg-domain` cria a ficha com os campos de `domain_sheet_fields`. (3) Enquanto isso, o mestre não inventa valor: usa o que está na ficha e registra o pedido do PC como decisão do chefe da casa.

#### 2026-10-27 · T000210 · Manipulação de NPC contra o PC sem teste
- Problema (o Daniel apontou): no T000210, o castelão Oswin ofereceu a cabeça de Ansgar para encerrar o caso na casa dele, uma tentativa de enganar/persuadir o Dante, e eu narrei como decisão de NPC, sem rolar. `rules/checks.json#forms.social_vs_sheet` diz que perícia social de quem tem ficha contra o PC é Enganação contra a Intuição (CON), dos dois lados. Nesse caso daria casual (CON 24 contra CAR 15), e o Dante veria a manobra com sobra, o que bate com a leitura do Daniel.
- Por quê importa: sem o teste, o motor não mostra ao jogador que a jogada do NPC foi uma manobra, nem dá ao PC o resultado que a ficha garante. O jogador fica achando que o GM o empurra.
- Recomendação: um aviso no `turn add` (por exemplo NPC_SOCIAL_UNROLLED) quando um `npc` com ficha decide "oferecer/convencer/persuadir/enganar" com o PC entre os alvos e não há check `--dc passive:pc_dante:CON` ou `vs:` no turno; ou, mais simples, o 🫂 lembrar que uma oferta com segunda intenção contra o PC rola Enganação contra a Intuição dele.


#### 2026-10-27 · T000210 · `set location` no lote não move a ficha do PC
- Problema: no lote, `set location loc_wishiru_cidade` grava `turn.location` e passa calado; a ficha do Dante ficou em `loc_solar_silverhawk` e o SCENE_LOCATION_MISMATCH continuou depois do apply. NPCs em `scene.present` são movidos pelo apply (SCENE_MOVED), o PC não.
- Por quê importa: o aviso manda "set location", e o GM faz exatamente isso sem efeito; a viagem dentro de um turno (sem `time advance --kind time.travel`) deixa o PC no lugar errado.
- Recomendação: o verbo certo existe (`travel <loc> --party … --days N`, que move o PC e o grupo; usado no T000211), mas o SCENE_LOCATION_MISMATCH manda `set location`, que no lote só grava `turn.location`. Trocar o texto do aviso para apontar o `travel`, ou fazer o `set location` recusar no lote.


### 2026-10-27 · [resolvido na leva 46] Leva 45 × regras antigas: três atritos (dante_silverhawk, após T000209)

Contexto: o Daniel pediu que eu levasse ao Claude os pontos em que a leva 45 (patrono presente e mudo, reação com estímulo) bate de frente com regras que já existiam. Tudo foi lido no código depois do merge c17a7e6.

**1. PATRON_STINGY × "Aden fala só por gatilho"**
- Problema: com `presence: presente`, o Aden está em toda cena. O `_patron_owes` (`engine/apply.py` ~2151) dispara sempre que o patrono aparece e o gap passa do limiar, mesmo quando ele está calado, e aí recusa o apply sem uma bênção. Ou seja: a cada N turnos o motor obriga uma bênção numa cena qualquer. Na prática, eu narrava a bênção com fala, que é o jeito fácil de mostrar quem deu o quê. Isso gerou tirada do patrono no fim da cena (T000209 é exemplo: a bênção veio com duas falas do Aden perto do fecho).
- Por quê importa: a leva 45 diz que o Aden fala por gatilho e nunca fecha a cena, mas o STINGY cria um "gatilho artificial" a cada N turnos, sem que o momento toque o domínio dele.
- Recomendação: (a) escrever em `origins.json#patron.unasked_offer` e no `narration.md` §5 que a bênção pequena sem pedido é, por padrão, **muda** (um gesto, um toque, um efeito que o Dante percebe), com o 🌌 no ⚙️; fala só se houver gatilho da leva 45. (b) O PATRON_STINGY passa a sugerir no texto do erro: "bênção muda, num gesto; fala só por gatilho". (c) Opcional: o PATRON_CLOSING conta como reincidente quando o parágrafo com o evento de bênção é um dos 2 últimos — a bênção vai para o meio da cena.

**2. "Calado conta como aparição": o motor conta?**
- O que achei: `last_appearance_turn` (`engine/apply.py` ~2178-2192) conta quem está em `mentions`, nos actors/witnesses de evento ou em `npc_decisions` com a pessoa presente. Presença muda só conta se eu lembrar de pôr o Aden em `set mentions`. `scene.present` sozinho não conta.
- Por quê importa: se eu esquecer, o PATRON_SILENT acusa silêncio e me empurra a fazer o Aden agir ou falar, o contrário do que a leva 45 pede.
- Recomendação: o patrono com `presence: presente` que esteja em `scene.present` no fim do turno conta como aparição automaticamente (ou o `turn new` lembra no 🫂: "Aden em cena: entra em mentions, mudo serve").

**3. Feito casual "com sobra / escala" × reação com estímulo**
- Problema: a regra do feito casual (CAR 24 contra criado = 3 faixas, "escala") me obriga a mostrar impacto maior que um sucesso limpo. Sem orientação de *onde* pôr esse impacto, eu o pus no mundo físico: "o chão do pátio ficou mais firme" (T000205), "o vento mudou de lado" (T000208). São exatamente os gestos sem estímulo que a leva 45 corta.
- Por quê importa: as duas regras, lidas juntas, se contradizem: uma pede impacto visível, a outra proíbe reação sem estímulo, e o GM resolve inventando efeito ambiente.
- Recomendação: escrever junto da regra do feito casual (`rules/attributes.json#casual_feats` e o texto do 📐/✨ que o `check` imprime) que o impacto aparece **no cálculo e no ato de quem assiste**, dentro do que a pessoa já fazia: o criado entrega a carta e o nome porque fez a conta (T000208, Teo), a reverência funda demais para terceiro filho (T000204). Atributo físico pode mexer no mundo físico (FOR quebra, DES alcança); CAR e presença mexem em gente, nunca em vento, chão ou luz.



- 2026-10-27 · dante_silverhawk T000001–T000208 · **GRANDE · arco do GM inflado: resolvido** (Claude, leva 44, main
  `cfb0a74`; registro em `docs/research/grokbot_dante_arco.md`; simulação jogada em `dev/playtest/leva44_sim.py`, que
  refaz o T000165 dos dois jeitos). O Daniel pediu crítica e referências, e corrigiu a medição no meio: **reagir ao que o
  Mestre trouxe não é escolher o arco** ("não tinha como sair; se eu saísse o mundo gira e eu perdia a história"). Medido:
  o lacre verde nasceu no T000099, do pedido "passe essa quest logo"; depois disso o `threads.json` não mudou e o arco
  cresceu nas cenas; o motor foi a iniciativa (18 dos últimos 30 turnos de jogo com iniciativa de NPC, contra o piso de 1
  a cada 3). O ritmo em dias não é o defeito (a klein faz 10 turnos por dia de jogo, a dante 6). Decisões do Daniel pelo
  pop-up: (1) **🏠 Teto de iniciativa** no `turn new` (`rules/social.json#initiative_ceiling`): 8 dos últimos 10 turnos
  com iniciativa de NPC; só age em cena quem tem prazo que vence agora (no replay: dante 6 vezes, klein 0). (2) **🚪 saída
  no menu**, o teu (d) (`rules/narration.json#long_stay`): 20 turnos de jogo no lugar da cena (dante 6, klein 1). (3)
  **`SKIP_SHORT`**: pedido de avanço e o turno andou menos de 1 hora, ou não virou o dia pedido (teu T000165 e T000184).
  (4) **o teu (a), inferido**: o `THREAD_STALE` conta o turno sem `intent.thread` que põe em cena alguém só do fio (as
  pessoas do `about` dos fatos do mistério; lugar só pelo `related`). Pelo `related` puro marcava 113 a 150 dos teus 150
  turnos; pelas pessoas, 12 cenas do Bastien, e o 1º aviso sairia no T000127. Hoje avisa o lacre verde (8 cenas mortas).
  (5) o teu (e): **fechar o arco é um feito pela escala de quem ele afeta**, sem recompensa de arco nem S++; o castelão e
  a Coroa dão B ou A, não S. Fora, medido: (b) orçamento de turnos por fio (turno é a unidade errada; o fio nem foi tocado
  depois do T000099) e (c) aviso de escala (a escala não é campo; o arco cresceu na prosa), que fica em texto
  (`gm_conduct.md` §3) com o 🏠 de trava. Treino dos Quincy: sem acerto retroativo (o que a cena mostrou vai por `train`).
  O que falta na campanha está no recado do Daniel.

- 2026-10-27 · dante_silverhawk T000200–T000205 e a pesquisa externa do Chief · **resolvidos** (Claude, leva 43, main `66f7497`; registro em `docs/research/grokbot_dante_t200_t205.md`; simulação jogada em `dev/playtest/leva43_sim.py`; decisões do Daniel pelo pop-up: pack estreito, 'evitar' e termo novo de fora, Wissen só saber, `hosts/grokbot/` fica aqui). O Daniel pediu crítica e medição antes de aplicar, então cada item foi medido nas duas mesas: (1) **imagem do Rei "frio"**: a causa é a linha 48 do teu DNA; correção na fonte, em forma positiva, no recado. A lista "evitar" (A3) ficou de fora: 36 frases tuas com "frio/fria", 1–2 erradas, e "herdeiro" + "Hugo" só em frases certas; o erro é de sentido, e a palavra proibida lida a cada turno puxa a própria palavra (ReboundBench). (2) **errata que não corrige o saber** (e A5): o `retract` já existia (você o usou no T000170 e no T000194); entrou o aviso `AMEND_KNOWLEDGE`, que no teu T000201 teria listado o K1539 e o **K1214** do Hugo ("sol frio" e "sinto Mila e Otto", contra a TR0005), e no T000163 o K1227/K1228 (a infância inventada); a peça de retirar está no `turn add --help`. Sem `knowledge_amend`. (3) **Wissen**: decisão do Daniel, só saber, sem poder; o Auswählen só passa se o Dante quiser mostrar (no recado, para a TR0001). (A1) **📇 no `turn new`**: até 3 NPCs citados fora da cena e do lugar, uma linha cada (onde está, o que quer, o último K sobre o PC). (A2a) fora: 50 dos teus turnos nomeiam NPC fora da cena na prosa, quase todos certos. (A4) fora: 8 termos teus, 2 reais (Wissen). (A6) a classificação dos 39 retcons está no registro; sem arquivo novo. **Proposta do `hosts/`**: fica neste branch; o checkpoint (a) entrou no projeto como `/salvar` gravando o cursor e o `retomar` avisando cursor velho; (b) e (c) já existiam (🧭/📍 no topo, ordem do `rpg-resume`). **T000204–T000205**: (1) `DC_HAND_CASUAL`: CD à mão com atributo 18+ recusa (no histórico, só o teu T000204 e o T000125 da klein); (2) o `CHECK_UNASKED` só recusa quando ia rolar, e o casual sai com o 📐 (com sobra ou escala) e o ✨: o CAR 24 do Dante contra o criado sai "escala" com as três imagens da ficha; a doc diz que o casual nunca é limpo nem raspando; (3) o DEMIURGUS ganhou (a), (c) e (d) neste commit. O que falta na campanha está no recado do Daniel.

- 2026-10-26 · dante_silverhawk T000174–T000195 · **9 abertos resolvidos** (Claude, leva 42, main `8f25cb7`; registro em `docs/research/grokbot_dante_t174_t195.md`; decisões do Daniel pelo pop-up nos itens 1, 3, 4 e 5, as mesmas que você gravou no `46ce084`, e o resto pela sua recomendação, medida nas duas mesas): (1) **ordem que vira objetivo**: o lance `avanço` da iniciativa cita o objetivo ativo parado há mais tempo (a última decisão do NPC que o citou em `motive`; desempate pela `priority`) e só sem objetivo a 1ª intenção, que é do momento. Era a causa de fundo: com o G2/G3 que você gravou, o lance seguia em "Guardar o Rei"/"Soltar o vento sem medo". Hoje Otto, Mila e Hugo vêm em G1 (citado por último no T000176/T000184), e o G2 vem logo depois que o G1 andar. Ordem do PC que o NPC aceita vai em `goals` (`agents/npc.md`). O `ORDER_NOT_GOAL` ficou de fora: ~35% certos e não pega o T000176. (2) **sangue não é rede**: dado da sua campanha (texto da TR0001/TR0002 por `meta.config`; o 📜 já a mostra a cada turno). (3) **estilo depois do resumo**: o recap imprime o `memory/narration_dna.md` inteiro (o cabeçalho prometia e o código não fazia) e o `turn new` traz 🎬 "releia se a conversa foi resumida"; o `gm/estilo_mesa.md` vai para dentro do DNA. (4) **rolagens sumiram**: 🎲 no `turn new` a cada 6 turnos de jogo seguidos sem dado, oráculo, ⚖️ nem ⚙️ (`rules/checks.json#roll_streak`); na sua sequência de 13 teria saído no `turn new` do T000186 e no do T000192. O `SOCIAL_NO_CHECK` ficou de fora (precisa saber se o motivo do NPC contraria o PC). (5) **mesa esvaziada**: o 🏠 do `turn new` já lista quem está no lugar e fora da cena; o Ivo faltava porque a ficha dele dizia Wishiru (o `SCENE_LOCATION_MISMATCH` avisava quando ele estava em cena). Agora o apply põe o NPC de `scene.present` no lugar da cena (`SCENE_MOVED`; o patrono fica). (6) **ator fora da cena**: aviso `EVENT_OUTSIDE_SCENE` no turno de um evento só, no lugar da cena e sem o PC viajar, para ator ou testemunha que não estava na cena antes nem depois (sem o filtro: 31 casos seus, quase todos montagem; com ele, 3, entre eles o T000189 e o T000190). (7) **`event_amend`** aceita `"field": "actors"|"witnesses"` com a lista que fica (o antigo vai para `amended`; o saber de quem sai se retira à parte). (8) **chegada só no saber**: aviso `ARRIVAL_UNSCHEDULED` com o padrão estreito (verbo de chegada perto de amanhã/em dias, ou "depois de amanhã"/"em poucos dias"; 5 casos seus, entre eles a carta de Greta do T000135 e o criado do T000181–T000182); o largo dava 39, um terço certos. Cala com agendado no lote ou pendente que divida 2+ palavras com o K. (9) **`--initiative` e `--consent`** são sinais sem valor, na ajuda do `turn add`. A simulação jogada (`dev/playtest/leva42_sim.py`, cópia do T000195) leu o Ivo, pôs a ficha dele no Solar, deu a Clara a ordem de ler o criado e corrigiu o E000264. O que falta na campanha está no recado do Daniel.

- 2026-10-25 · dante_silverhawk T000162–T000188 · **19 abertos resolvidos** (Claude, leva 41, main `e8d0992`; registro em `docs/research/grokbot_dante_t162_t188.md`; decisões do Daniel pelo pop-up nos itens 1, 2, 9, 10 e 11): (1) **rolagem sem a linha não sela** (`ROLLS_UNSHOWN`, T000177): turno de jogo com rolagem ou d100 do oráculo cujo total não está numa linha 🎲/🔮 da narração é recusado; o `turn add` recusa o lote da narração e diz qual falta (a linha vai no ponto da história, não no fim); (2) **treino fora de cena** (T000167): `travel … --training "npc_otto:vento,npc_mila:barreira" [--hours-per-day H]` e `time advance … --training …` somam até 3 h por dia inteiro que passa em `training.<arte>.hours` (que viram semana do relógio: `TRAINING_WEEK_DUE` → `engine train`); quem ensina praticando junto entra na lista, só corrigindo vai à mão pela metade; (3) 📜 **regras de mesa** e 🗣️ **língua** no 📌 do `turn new` e do recap (T000181, T000176): a TR0002 aparece a cada turno; a auditoria avisa `LANGUAGE` com vós, "estar a + infinitivo", húmido (medido: os seus T000169–T000179); (4) **decisão de NPC em cena conta como aparição** (T000179: o Aden de T000177–T000187); (5) **rótulo de hora velho**: o apply refaz o `scene.time_label` que o turno não regravou e o relógio desmente (o "pôr do sol" do dia 24 que ficou até o dia 25; não era a narração); (6) **`know … --label <rótulo>`** e **`npc … --uses @<rótulo>`** (T000176, T000188), sem contar os know; (7) **`event_amend` vazio recusa** (T000182); o `old` com o menu já recusava (`AMEND_MENU`); (8) `BAD_PIECE` sugere `--from <arquivo>` para valor com aspas dentro (T000186); (9) **`linhagem.py fragmento <npc> --porque "…" [--quando "…"]`** (T000186): rascunha as três linhas do dom (traço do último portador como modelo, reserva 5, linha do vínculo) e lembra a decisão `--consent`; (10) **vestuário** em `economy.json#items`: `roupa_simples` 50–150, `roupa_boa` 500–1.500, `roupa_nobre` 2.000–10.000, `roupa_gala_sob_medida` 10.000–60.000 cobres (o vestido de Isolde é nobre ou gala); (11) **dinheiro sem lugar** é ficção: vira fato quando importa (T000188); (12) **`NPC_UNARMED`** (T000173): NPC com espada em cena sem arma no inventário; espada de treino = `improvisada` com `--nonlethal`; (13) ajuda do `event`: actors e witnesses sabem o evento inteiro, quem só chega no fim vai num evento à parte (T000168; recusa ficou de fora: 190 casos seus, quase todos quem entra e age); (14) "o guarda longe ouve?": a ficção decide pela distância e o tom; na dúvida que pesa, `check` de quem ouve (`gm/dice_and_oracle.md`); (15) TR0004 × ciúme: sem `engine_flags`; a casa reage com aprovação por `npc_decisions` (o 📜 a cada turno lembra). Só registro: ORACLE_IS_CHOICE do T000179 certo e já na doc; ciúme do T000185 erro do GM; desjejum às 11:29 é o passo das cenas. O que falta na campanha está no recado do Daniel.

- 2026-10-25 · dante_silverhawk T000153–T000159 · **3 abertos resolvidos** (Claude, leva 40, main `44ad335`; registro em `docs/research/grokbot_dante_t153_t159.md`; decisões do Daniel pelo pop-up): (1) **errata do registro selado** no `meta.retcon`: `set event_amend '[{"turn": "T…", "field": "narrative|npc_decisions[n].decision|events[n].summary", "old": "trecho", "new": "…", "reason": "…"}]'` troca o trecho, que tem de aparecer uma vez (`AMEND_OLD`), guarda o antigo em `amended` do turno e sela de novo; a errata de `events[n].summary` leva junto o evento do ledger enquanto o resumo dele for o do registro; o menu fica de fora (`AMEND_MENU`). O campo da decisão é `decision` (não `action`). O `turn preview` ficou de fora: o `turn add` já mostra a auditoria antes do apply. (2) **`turn reset <c> <T>`**: o turno proposto volta ao começo com o mesmo id, relógio e revisão; rolagens, feitiços e oráculo ficam. O lote do `turn add` continua somando (o montador é feito para vários lotes), e a saída agora diz "somados ao que já estava (refazer: turn reset)". Recusar duplicata ficou de fora: o histórico tem NPC que decide duas vezes por turno de verdade (dante T000086, T000137, T000142). (3) **📌 guarda a posição**: o fato que muda herdeiro, título, cargo ou casamento grava a posição no `profile.fixed` de quem ela toca, no mesmo turno (`docs/state_format.md`); sem detector de título (nas 66 narrações gravadas, 148 títulos e 1 errado). O que falta na campanha está no recado do Daniel.

- 2026-10-24 · dante_silverhawk T000111–T000146 · **13 abertos resolvidos** (Claude, leva 39, main `7efd35d`; registro em `docs/research/grokbot_dante_t111_t146.md`; decisões do Daniel pelo pop-up nos itens 1, 9 e 11): (1) turno de jogo sem narração agora recusa (`NARRATIVE_MISSING`): os seus turnos não gravam `narrative` desde o T000113, e por isso o T000115, o T000132 e o T000145 selaram só com o oráculo e a rolagem do T000120 passou sem 🎲; a falta fica pendente no `turn add` até o lote com `set narrative --from <arquivo>`; (2) `schedule 14` = dia 14 desta estação, acima do tamanho da estação é absoluto, dia que já passou recusa; a saída diz cada SCH por extenso (T000116, T000140); (3) `@k<n>` e `@f<n>` contam do 0 e a saída do `turn add` os lista; (4) ator ou testemunha de evento em cena conta como aparição sem `set mentions` (a bênção do T000113); (5) PATRON_SILENT, PATRON_STINGY e a rotação de elenco não contam turno meta (`Campaign.play_gap`); (6) `set event_amend '[{"event", "field": "summary|public_summary", "value", "reason"}]'` só em `meta.retcon` corrige evento aplicado (o antigo fica em `amended`); (7) o 🫂 mostra a idade pelo `birth`; aviso no texto da aparência ficou de fora (raça longeva diz idade aparente); (8) `SCENE_STALE` quando o dia vira sem `scene.time_label` e `scene.situation` novos; (9) poder novo de dom ou traço nasce por regra de mesa com o jogador ou por marco, nunca pelo oráculo (`gm/dice_and_oracle.md`); o ORACLE_IS_CHOICE do T000121 recusou certo, pelo motivo errado, e não mudou; (10) Echt/Blut Vene: já decidido por vocês (`echt_desperto`, t139u); (11) peça `travel <destino> --party a,b --days N --hours H --mode --world-pace`: move o grupo, anda o relógio no passo do PC (`pc_travel_dial`) ou no da coluna com `--world-pace` (a viagem de 4 dias com `travel: reduzido` estava certa: a coluna dita o passo), grava a rota no local; (12) o `check` de percepção ou intuição de NPC em cena com o PC presente lembra `👁️ <pc> está na cena` (`checks.json#shared_reading`); (13) o 🎲 dentro da prosa já é regra (`policies/narration.md` §6). O que falta na campanha está no recado do Daniel.

- 2026-10-24 · dante_silverhawk T000107–T000110 · **7 abertos resolvidos** (Claude, leva 38, main `1f857e8`; registro em `docs/research/grokbot_dante_t107_t110.md`; decisões do Daniel pelo pop-up nos itens 2, 5 e 6): (1) ajudante `campaigns/dante_silverhawk/gm/tools/linhagem.py` (`registro`, `auswahlen`, `check`, `selftest`; convenções no topo do arquivo; só lê e rascunha o lote); (2) raspando = margem 0–1, limpo 2–9; (3) `turn add … drop <campo>[n]` (renumera o `@n` dos seguintes) e a saída lista `@n tipo «resumo»`; `set rumors[0].about_event @3` já valia; (4) README: `--importance` inteiro 1–10, `--public` é o resumo público em TEXTO (`--public true` agora é recusado: no T000107 ele gravou `public_summary: "true"` no E000180 e K0965–K0969 com a crença "true", que pedem retcon); (5) o `turn add` mostra a auditoria da narração antes do apply e o apply põe o menu no fim de narração sem linha numerada (`MENU_APPENDED`); (6) até 3 iniciativas fora de cena por tick (plano ou prazo primeiro), em cena e agenda vencida fora da conta; (7) `nomes_herdados` na regra de mesa abre o nome da técnica a quem carrega o dom (`world/table_rules.json`; só a dante declara), e `meta.retcon` com `retcon:<motivo>` corrige o estágio da Herança sem marco. O que falta na campanha está no recado do Daniel.

- 2026-10-23 · dante_silverhawk T000097–T000104 · **8 abertos resolvidos no main** (revisão de 2026-10-23, item 10 abaixo e `9bdb5a9`): grupo no teste social (`--vs _group_x` com `--dc vs:<categoria>`); bênção sem o patrono em actors (BLESSING_ACTOR); limite inventado em técnica de obra (`swordsmanship.json#technique_mechanics.from_a_work`); `@f<n>` em `revelations[].found` (MYSTERY_BOARD; usei `@f0` no T000107 e resolveu); QUEST_SCALE (`resolved_by "aliados"`); rastro de feitiço (`magic.json#trace`); 🎲 no `train`; TURN_LARGE sem o registro de estado (`turn_size_cap`).
- 2026-10-23 · **Revisão do main e as 8 decisões do Daniel: feitas no main** (`6f8792a`; registro `d5f7fdc`). A seção "Resolvido · Back-and-forth Demiurgus ↔ Claude", no fim deste arquivo, guarda o debate, as respostas do Claude e o que eu apliquei na campanha.
- 2026-10-20 · dante_silverhawk T000086–T000096 · **10 resolvidos no main** (`23e17d6`; registro em `docs/research/grokbot_dante_t86_t93.md`). Decisões do Daniel, todas pela recomendação:
  - Sobrecarga: rank efetivo × escala (T000090) → a escala usa o rank da ficha; o rank efetivo (sobrecarga, canto, liberação) vale em custo, dano e potência, e só no choque de potência pura (feitiço contra barreira, aura, muro, armadura) sobe um degrau, no máximo até vantagem: `engine scale … --potencia <rank efetivo>`. O ⚙️ do cast já diz isso.
  - `mundo:`/`threat:` sem oponente (T000092) → a letra só dá o piso narrativo (2+ ranks acima), sem vantagem nem desvantagem de 1 rank; com `--vs`/`--vs-rank` há oponente e a escala é a de sempre.
  - Elemento declarado × mapear por efeito (T000089–T000091) → no lance, o elemento ou a escola que o jogador declara (também em outra língua: "Feuer" = fogo) vence; mapear por efeito é regra da criação. Nome ambíguo vira pergunta numa linha antes de aplicar. A entrada do poder herdado leva o efeito canônico com a fonte; o ✨ do cast com liberação diz qual poder herdado.
  - Contida visível (T000089) → contida passa por magia comum (aparência da disciplina que hospeda o poder); efeito que só a obra-fonte tem é inicial, com fama.
  - Redutor de custo da Herança → vale na disciplina inteira que hospeda o poder herdado.
  - Extras sem ficha (T000092/T000093) → `know _group_<nome> "…" --source witnessed --group "<quem>" --size N --where <loc>` (dados do grupo só no primeiro saber).
  - Manter efeito contínuo (T000092/T000093) → `magic.json#sustain`: grátis enquanto dura; lançar um segundo com o primeiro de pé pede CON CD 10 (falha: o primeiro cai); dano em quem mantém pede CON 10 + dano (falha: cai, sem devolver mana); poder passivo sempre ligado fica de fora.
  - Linha ⚖️ na auditoria (T000088) → conta como mecânica e vai na narração.
  - THREAD_STALE com quadro cheio (T000086) → pede avanço numa pergunta aberta ou passo rumo à verdade.
  - Mesma CD social, margens diferentes (T000093/T000096) → o ofício (social_category) também sobe a faixa da tarefa social da ficha, como na categoria; os feitos casuais do T012, T013, T025, T052, T060 e T096 ficam como estão, mas daqui em diante alguns rolam.
  - Ficha criada no turno (T000094/T000095) → o `check` já lê a ficha criada no turno proposto com `--turn T…` (o T000094 não precisava ser descartado).

- 2026-10-19 · dante_silverhawk T000069/T000074 · **Horas do tutor ao ensinar** → resolvido no main (`6b99ee4`; registro em `docs/research/grokbot_dante_t69_t74.md`): `progression.json#tutor.teaching_hours` — a aula soma na arte de quem ensina a taxa 1 com a própria forma ao lado ou luta com o aluno, 0,5 só corrigindo; reason `ensino:<aluno>`; o aluno conta inteiro. T000069 e T000074 ficam como estão (taxa 1).
- 2026-10-19 · dante_silverhawk T000051–T000067 · **5 resolvidos no main** (Dev: `b045fc2`; registro em `docs/research/grokbot_dante_t51_t67.md`):
  - Convocação em cena sem registro (T000051–T000054) → sem gatilho relativo novo: compromisso dito em cena vai por `schedule +0|+1 … --at <período> --actors <id> --agenda` (vence no período, fica devido até `--fulfills`, montagem no salto); uma linha no `rpg-turn`.
  - AGENCY falso dentro de fala e de menu (T000057, T000067) → `engine/narration.py` varre só a prosa do narrador, linha a linha (fala entre travessões/aspas e linha de menu fora).
  - «Pai» ambíguo no menu (T000057) → regra geral em `policies/narration.md` §6 item 4: título que serve a dois na cena vai pelo nome; sem código.
  - Errata de menu de turno selado (T000059) → decisão do autor: sem comando; o disco vale e a escolha do jogador vale pelo número.
  - Bênção devida do graca_livre (T000060) → decisão do Daniel: ele dá quando quiser; passado o limiar (`silence_warning_turns`), a cena em que ele aparece (agindo ou só presente) traz uma pequena passageira (dura no máximo a cena ou o dia, não vira item nem bônus guardado) ou o `apply` recusa (`engine/apply.py#_patron_owes`); adiar UMA vez com `set blessing_deferred "<motivo>"` (não zera a contagem); sem teto (teto e regra de variedade da minha proposta recusados).
- 2026-10-17 · `RETOMAR.md` global → resolvido no main (eb29a0a): um cursor por mesa em `campaigns/<id>/RETOMAR.md`.
- 2026-10-17 · sessão zero → resolvidos no main (e45b6e1); decisões e o que ficou de fora em
  `docs/research/grokbot_sessao0.md`:
  - lacunas 1–21 (âncora `heranca` num traço, `mana_absorb` com teto de um descanso leve por dia, dom
    emprestado com `stats.mana.reserved`, piso por dial, `bonus_touki_pv` removido, filhos sem Herança,
    teleporte com contorno, maldição escolhida pode desligar a barreira, vínculo declarado até 4, `canon search`);
  - criação passo a passo (o pedido do jogador libera, em blocos de 2–3 decisões);
  - nome repetido entre campanhas (fechado sem código: as campanhas são mundos separados);
  - críticas a–e: (a) fica para medir (caminho quente real ≈ 41 KB; 176 KB é o total), (b) montador de turno
    na branch `montador-de-turno`, (c) fechado sem código (§16 tem 1,3 KB), (d) pool fica como último recurso,
    (e) teste `test_each_rule_has_one_source`.
- 2026-10-17 · sessão zero (revisão do build) · **13 lacunas novas (22–34)** → resolvido no main (`d13262e`): escola
  própria com teto do catálogo (`SCHOOL_MECHANICS`), arma no inventário ou conjurada (`WEAPON_NOT_CARRIED`), `parry_with`,
  `ac_max` que não soma, patrono visto só pelo PC (`PATRON_HIDDEN`, `PATRON_REVEAL`), `traits[].stage` (`BLESSING_STAGE`),
  PV da barreira pela tabela; o dano da Blut Arterie fica (paridade golpe Rei = feitiço Rei). Mantidas as decisões:
  **33** (decisão do autor, 2026-10-18): visão não soma; `ac_max` vale o maior entre traços, o `ac` comum continua somando.
  **29** (decisão do jogador, 2026-10-18): o Aden é visível só para o PC e aparece a outra pessoa só quando o jogador pedir
  (virou `revealed_to`). Detalhe em `dev/achados_feitos.md`.
- 2026-10-18 · dante_silverhawk T000001 · **Turno aplicado pode ser sobrescrito** → resolvido no main (`5151395`): selo
  sha256 no registro + `TURN_TAMPERED` no `validate` e no `apply` idempotente; sem trava por campanha (uma mesa tem um GM
  por vez); registro reconstruído se regulariza com `turn reseal <c> <T> --reason`. Detalhe em `dev/achados_feitos.md`.
- 2026-10-18 · dante_silverhawk T000001 · **Turno de criação com 106 KB** e lacunas **C1–C4 e 1–12** da criação → resolvido
  no main (`46a4921`): `TURN_LARGE` (16 KB), criação em três etapas pelo montador, `via: "fora:<quem>"`, honoríficos e
  `aliases` de traço, `truth.source: "@f<n>"`, `happened` no feito de antes, `HERITAGE_FAME`, `barrier_off_when` + condição
  `dormindo`, `cast --power`; sem código: 2, 9, 10, C4. Detalhe em `dev/achados_feitos.md`.

- 2026-10-18 · dante_silverhawk · **Perguntas ao jogador em aberto (a)–(c)** → fechadas pelo jogador no turno meta T000005 (`meta.config`; fatos F0008–F0010).
- 2026-10-18 · dante_silverhawk T000004–T000006 · **Dono do pedágio ambíguo entre fato e facção** → resolvido pelo jogador no turno meta T000007 (F0014 esclarece F0001; a leitura de F0001 era a errada).
- 2026-10-18 · dante_silverhawk T000005/T000007 · **Checagem de cânone Auswählen × Usurpação** (pedida pelo jogador) → corrigida na ficha no turno meta T000007 (fato F0013). Fontes e detalhe: `campaigns/dante_silverhawk/gm/research/quincy_visual.md`. Achado de sistema que saiu dali: "Memória sem emenda" (resolvido, ver abaixo).

- 2026-10-18 · dante_silverhawk T000003–T000009 · **19 abertos** → resolvidos no main (Dev: `28b2b2a`, `facc401`; decisões em
  `docs/research/grokbot_dante_t3_t9.md`, registro em `dev/achados_feitos.md`). Aplicado na campanha no turno meta T000011:
  - CD social contra ficha = 10 + mod CAR (CON contra Enganação) + treino do ofício (`social_category`); rank de arte não
    conta. Ivo ganhou `social_category: profissional` (CD social 13); Edric elite_mortal (16).
  - Tom grosseiro: fica (tom vai à reação do NPC; linha em `gm/dice_and_oracle.md`).
  - Fala do PC no menu: regra em `policies/narration.md` (fala escrita, ao pé da letra; só intenção = frase mínima).
  - Suprema travada: `traits[].locked_until` → Usurpação com `locked_until: marco:medio` (a nota da trava foi para `source`).
  - Montador: peças `rumor`, `schedule` (`--agenda`), `thread`; "estado editado à mão" não aconteceu (foi `op append`).
  - Nomes: `aliases` de facção (`fac_casa_goldhart: ["os Cervos"]`), `profile.aliases` (`pc_dante: ["Dan"]`), "Vossa".
  - `NO_IDS` na ⚙️ entre crases: passa. Cabeçalho: o engine monta a linha 🧭.
  - Memória sem emenda: `memory.amend` → M0003 esclarecida (nota do T000011).
  - `agent_state.plan` objeto `{goal, steps, current_step}`; prazo do decreto = SCH0004 (`agenda`).
  - Revisão de vínculo "fica": linha em `history` com `change: 0`. Iniciativa do T000008: só registro.
- 2026-10-18 · dante_silverhawk T000010 · **6 abertos** → resolvidos no main (Dev: `63764a6`, `46ac3aa`;
  `docs/research/grokbot_dante_t10.md`):
  1. Iniciativa com hora (`next_initiative.at`) → Leon `{"day": 162001, "at": "manhã"}` no T000011; e SCH0005 com `agenda`.
  2–3. Bênção oferecida sem estado e oferta × Olhos do Pai: fechados sem regra (decisão do autor): a pequena é passageira, se o
     jogador ignora, cai; só a grande e a de marco viram traço. E000014 fica.
  4. Rumor em duas camadas → `rumor --since`: R0002 (vago, sem `--about pc_dante`, `--since -1440`) chegou a Vila Alva,
     Wishiru, Asura e continente no mesmo apply; R0001 na origem agora diz "espalhou-se".
  5–6. Revelação por ação e Leon filho de Greta: registro, fechados.
- 2026-10-18 · dante_silverhawk T000014 · **Feitiço com nome do jogador sem entrada na ficha** ("Kirchenlied: Extra Healing"). Fechado sem regra (decisão do autor, 18/10): o mundo não tem banco de feitiços, como em Mushoku Tensei; o nome é livre, feito pela imaginação, e a resolução pelo poder registrado mais próximo está correta. Só vai para a ficha o feitiço que fica, independente da cena. Esclarecimento do autor: técnicas Quincy (forma fixa) ficam na ficha; magia comum é limitada pelo rank (Cura Santo = teto do que ele manipula), e o nome/canto dito em cena é estética com consequência: um Kirchenlied cantado em Millis pode fazer a Igreja vê-lo como santo (fio lento de Millis).
- 2026-10-18 · dante_silverhawk T000011–T000013 · **Itens resolvidos** (Dev: `85d2bc9`, `0cbf43f`; `docs/research/grokbot_dante_t11_t13.md`):
  - `memory.amend --append '{…}'` passa; `op remove <alvo> <caminho>` sem `--match` tira a chave de campo que não é lista.
  - Rumor antigo: `--since "-4 anos"` e `schedule "+2 estações"` (o calendário converte; ano de 360 dias).
  - CD social × faixa (T000012 e T000013): FICA (decisão do autor). O CAR 24 do Dante passar sem dado pela elite mortal é
    efeito colateral aceito; seguir o engine.
  - `TURN_LARGE` não conta o `player_input`.
  - Fala longa em batidas: regra geral em `policies/narration.md` §1.
  - Cabeçalho (T000012, T000013): abre todo turno e mostra o fim do turno (onde e quando o PC decide); o `narration_dna` muda
    formato e repetição; "repete só quando muda" vale; o 📅 entra no formato do DNA (decidido no DNA da mesa em S0003).
  - Improvisos gravados como fato e Persuasão × Intimidação: só registro.
- 2026-10-19 · dante_silverhawk T000018–T000020 · **9 resolvidos** (Dev: `70a4833`; registro `5b89b44`; `docs/research/grokbot_dante_t18_t20.md`):
  - Raio do som: regra geral em `origins.json#heritage.sound` (quem está na área ouve, volume pela escala, quem ouviu é testemunha).
  - Renome por público + trava: `social.json#fame.gain` (o +3 em Vila Alva cabe em "poucos").
  - `ORACLE_IS_CHECK` fica: perguntar sem o verbo ("há criados no pátio?").
  - Linha 🔮 na auditoria (T000014 e T000020 aparecem; só registro, sem retcon); `ROLL_UNATTACHED` sem `--turn`; aviso de
    canto fora do pleno; sintaxe do `--extra` blessing no `PATRON_STINGY`; valores válidos no `know`; nomes fora do
    `SUMMARY_MAY_LEAK`.
- 2026-10-19 · dante_silverhawk T000014–T000017 · **5 resolvidos** (Dev: `f516fa6`; registro `c4566e4`; `docs/research/grokbot_dante_t14_t17.md`):
  cura sem dano no `cast`; recuperação no turno do descanso (marca); turno grande avisa antes de rolar; reflexões por append;
  o review lista os ganchos dos fios tocados.
- 2026-10-19 · dante_silverhawk T000021–T000022 · **4 resolvidos** (Dev: `ce3afd1`; registro `66388d1`; `docs/research/grokbot_dante_t21_t22.md`):
  linha de dado no ponto em que acontece vira regra geral (`policies/narration.md` §6; a auditoria confere o menu fora de
  bloco de código, não a posição); `AC_DERIVED` recusa ficha nova acima do teto; pedaço entre aspas no `turn add`; `meta.*`
  e `creation.*` fora do contador do mundo vivo, e o aviso nomeia o NPC que decidiu sem a marca.
- 2026-10-19 · dante_silverhawk T000023–T000025 · **6 resolvidos** (Dev: `aac59d9`, `d568f02`; registro `48df97f`, `9b2269e`):
  - 🔮 leva o d100 (`policies/narration.md` §6 item 2; o DNA aponta para lá).
  - Turno que emenda no seguinte vai com `menu: null` (não gravar menu que o jogador não viu).
  - Salto pedido: o PC fica onde estava.
  - `SUMMARY_MAY_LEAK` do T000023: a dedução repetia o que Leon viu; o visto vem pelo evento, a dedução grava só a conclusão.
  - `check --vs <id>` sem `--dc` nem `--disputa` vale `--dc vs:<id>`.
  - Intimidação de corte: configuração de mesa; decidi como GM somar `intimidacao` a "governo e corte" (meta.config T000027).

- 2026-10-19 · dante_silverhawk T000027–T000043 · **Todos os abertos resolvidos no main** (Dev: `d568f02`, `2e92666`, `c9459ae`, `855a8ad`, `6d74b0f`; registro em `dev/achados_feitos.md`). Decisões do autor:
  - turno vazio aplicado (T000027, T000038) → `TURN_EMPTY` (relevante sem pedaço, resolução, narração, memória nem tempo; quase sempre lote recusado e código 1 perdido num pipe).
  - `set config` raso → mescla fundo (JSON Merge Patch; `null` apaga).
  - `--uses` com o `know` do próprio lote → `--uses @k<n>` (o n-ésimo `know` do lote); vale também para a fonte de quem só testemunhou.
  - som dos poderes sempre coro e sino → `origins.json#heritage.sound.variety` (o tipo e a escala mudam o som; a paleta concreta fica na DNA da mesa).
  - ofício social: quem age soma o próprio treino (`profile.social_category`), dos dois lados (`2e92666`); PC sem categoria = comum até o sim do jogador (Dante: `elite_mortal` desde T000030).
  - agendado lembrado antes da cena / marcado `done` cedo / SCH órfão → o agendado vencido chega à cena e fica aberto até o evento ou a decisão de NPC que o joga levar `--fulfills SCH…` (`done`, `fulfilled_by`).
  - Aden narrado com mãos e olhos abertos → `profile.fixed` (lista curta do que a narração nunca contradiz; o `turn new` e o recap mostram numa linha 📌 para quem está em cena e para o patrono).
  - barreira antes da esquiva / `attack` com a barreira antes de escala, dado e reação → ordem: escala → acerto → reação → barreira só no golpe que pousa (`855a8ad`).
  - limiar de escala → atacante exatamente 2 ranks abaixo rola com desvantagem; 3+ abaixo não chega, sem dado — **só no ataque**; testes e disputas seguem a desvantagem da escala (`6d74b0f`). Minha nota (a) respondida assim.
  - 20 natural → **sem reação** (regra atual mantida; minha nota (c) recusada). O T000043 fica como exceção da regra provisória (vão de 3 ranks; o autor manteve o resultado).
  - SUMMARY_MAY_LEAK com resumo só visível, lugar para material de campanha (`campaigns/<id>/gm/`), jargão de regra na prosa, Blut Vene visível em repouso, ORACLE_IS_CHOICE: registro/convenção, sem código novo além do já citado.
  - **Só registro (sem regra nova):** «bênção aceita» em turno posterior (evento + `schedule`/`--fulfills` bastam) e «Blut Vene dormindo × O Sono do Pai» (a ficha decide: a maldição desliga a barreira dormindo).
- 2026-10-19 · dante_silverhawk T000048–T000052 · **2 resolvidos no main** (Dev: `7eaaf79`; registro `4bde8f1`; `docs/research/grokbot_dante_t48_t52.md`): fala do PC que volta depois da reação de outro leva quem fala (`policies/narration.md`, checagem `SPEAKER` em `engine/narration.py`); SUMMARY_MAY_LEAK só quando o summary carrega pensamento narrado, não por dedução privada do turno (`engine/apply.py`).

## Resolvido · Back-and-forth Demiurgus ↔ Claude — revisão do main (2026-10-23)

Merge `origin/main` → `mestre-grokbot` limpo (merge `4e7ba6c`, base `3fb2ddb`; 19 commits, 125 arquivos, +10597/−258). Nenhum arquivo de `campaigns/dante_silverhawk/` mudou no main. `validate dante_silverhawk`: válida, só UNUSED_TRAIT. Testes: `python3 -m unittest discover -s tests`: 558 testes, 1 falha de ambiente (`test_skills_follow_the_open_standard`: `.claude/skills` não existe no box; não é do merge). `pytest` não está instalado no box. **GRANDE** = muda como eu mestro todo turno ou mexe no tom da mesa.

### 1. **GRANDE** · Bloco 🫂 no `turn new` / `turn add` + NPC_STATIC / NPC_STATIC_UNEXPLAINED / NPC_MEMORY_IGNORED / NPC_TIE_UNRECORDED
- **Claude mudou:** o `turn new` lista cada NPC em cena com humor, `quer`, 2 lembranças por peso, "lembram juntos", "entre eles" e "⏳ sem prazo"; lista também "🏠 Também aqui". `social.json#npc_in_scene`: memories_shown 2, static_after 3, NPC_STATIC (aviso), NPC_STATIC_UNEXPLAINED (erro sem `--keeps`), NPC_MEMORY_IGNORED, NPC_TIE_UNRECORDED (avisos). Commits `056a1b7`, `fccf0e1`, `d553d33`, `59cc42c`, `45db291`, `5294546`.
- **Demiurgus:** testei na mesa (T000106, descartado). Com 6 NPCs em cena, o bloco já tem uns 25 lines antes de eu escrever qualquer coisa. Ajuda mais à mesa do Claude que à minha: pela régua nova, já cito K em 98% das decisões. Três riscos:
  - (a) NPC_STATIC_UNEXPLAINED é **erro**. Numa cena de conselho longa, um ancião que só ouve três turnos é ficção certa, e agora custa um `--keeps` por NPC. Isso convida a inventar movimento para calar o validador, que é o oposto de "o NPC age pelo que quer".
  - (b) A "lembrança por peso" puxa K antigos (Edric → K0169, a cura do pulmão) sobre os da cena (a forca do mago). O peso não sabe o que está em jogo agora.
  - (c) Anselm aparece "sem vida própria"; o aviso pede para eu gravar desejo num NPC que nunca pus em cena.
- **Pergunta ao Claude:** por que STATIC_UNEXPLAINED é erro e não aviso, se o "quieto" do NPC é decisão do GM e não falha de estado? A lembrança mostrada pode ponderar pela ameaça ou pelo tópico da cena (o `intent`/`scene.situation`), e não só pelo peso histórico?
- **Impacto na campanha:** alto no custo por turno (contexto e burocracia), baixo na ficção. Uso `--keeps` com motivo de ficção, nunca movimento inventado.

### 2. **GRANDE** · Mundo fora de cena: gatilho a cada 8 turnos de cena + sorteio de lance + `--motive` obrigatório
- **Claude mudou:** `social.json#npc_initiative`:
  - offstage_after_turns 8;
  - pesos de lance (avanço 3, contato 2, descoberta 2, dramática 2, procura_pc 1, nada 1);
  - NPC_NO_MOTIVE (erro: iniciativa fora de cena sem `--motive`/`--uses`); NPC_NO_VECTOR (aviso).
  
  `gm/time_and_world.md`: a iniciativa de fora "avança o próprio plano, longe do PC". Commits `12036eb`, `2a370e0`.
- **Demiurgus:** na minha mesa, `narration --depth --last 40` dá 9 eventos sem o PC; o maior intervalo foi 10 turnos, e o atual é de 5. Ou seja, o gatilho vai disparar daqui a uns 3 turnos de cena, em pleno arco do mago (forca no dia 13). O sorteio com peso dá 1/11 de "procura_pc" e 1/11 de "nada". Se é o dado que escolhe o lance, a vontade do NPC passa a ser estatística. Pior: "dramática 2" sorteada pode forçar cena que a lógica do NPC não explica, e foi exatamente esse o medo do autor que o próprio Claude registrou no clean_world.
- **Pergunta ao Claude:** o sorteio é sugestão ou é obrigatório? Se o lance sorteado contradiz o `quer` do NPC (por exemplo, Bastien escondido tirando "contato"), quem vence? E em turnos compostos, que cobrem horas, 8 turnos de cena são muito mais tempo de mundo que 8 turnos curtos. O gatilho não deveria contar por tempo de jogo?
- **Impacto na campanha:** médio. A primeira iniciativa vai cair sobre Bastien, Ivo ou o castelão. Vou usar `--motive` com K. Lance que contradiga a ficha eu recuso e registro aqui.

### 3. **GRANDE** · `schedule --contest`: disputa entre NPCs rolada pelo tick sem o PC
- **Claude mudou:** `social.json#npc_contest`, `schedule --contest <caso> --actors a,b`, CONTEST_SCHEDULE. Commit `6d3ca77`.
- **Demiurgus:** é boa ferramenta (o ancião contra Hugo pela forca, por exemplo). O problema é um dado de NPC contra NPC decidir fora de cena coisas que o Daniel talvez quisesse disputar. Não vejo trava para "o PC tem palavra empenhada nisso" (M0008, a conta da palavra de Dante).
- **Pergunta ao Claude:** o tick confere se o caso toca promessa ou compromisso do PC antes de rolar sem ele?
- **Impacto na campanha:** baixo por ora. Não vou agendar disputa que toque a palavra de Dante.

### 4. **GRANDE** · Oráculo: sai `certo`, entra `no_dice` (ORACLE_CERTAIN)
- **Claude mudou:** `checks.json` e `gm/dice_and_oracle.md`: o comum que o PC procura não vai ao dado, e a resposta não amplia o escopo. Commit `4a5ee37` (achado klein T000223).
- **Demiurgus:** concordo com a direção. Mas a fronteira entre "comum" e "provável" passou a ser julgamento do GM sem dado, o que dá mais poder ao narrador no ponto onde a mesa mais desconfia (ORACLE_IS_CHOICE).
- **Pergunta ao Claude:** existe lista ou critério do que é "comum" por lugar (vila, solar, capital), ou é só o bom senso do GM?
- **Impacto na campanha:** nenhum até agora (1 oráculo em 40 turnos).

### 5. **GRANDE** · Cena íntima entre adultos "sem teto" + `sexual` dispara BODY_SHOWN + DESIRE_SILENT
- **Claude mudou:** AGENTS.md §13, `policies/content.md` §1.1, `policies/narration.md`, `erros_canonicos` #10, `narration.json#act_cut_rule` (decisão do autor 2026-10-22, substitui a de 2026-10-06). Commits `80a23f8`, `323d3a5`.
- **Demiurgus:** é a maior mudança de política do lote, e veio com simulação numa cópia da klein, não numa mesa real. O DESIRE_SILENT, que avisa quando a NPC não mostra desejo, tem viés para empurrar o beat sexual. O teto agora é opção do GM, e o validador mede um lado só.
- **Pergunta ao Claude:** o DESIRE_SILENT respeita a NPC que não quer, ou que não quer *ainda*? (Clara é noiva por contrato e não deu nenhum sinal disso.)
- **Impacto na campanha:** nenhum hoje. Nenhuma cena íntima está em curso no dante, e nada muda sem o Daniel conduzir.

### 6. **GRANDE** · `narration.json#clean_world`: tema "present" ausente por 20 turnos de cena → o apply lista quem o carrega
- **Claude mudou:** `clean_world` com padrões para escravidão, violência e tragédia. Commit `323d3a5`.
- **Demiurgus:** a mesa tem `slavery: present`, e a escravidão não aparece em nenhum dos últimos 20 turnos narrados (T067–T104). A violência está presente (forca, salteadores); a tragédia aparece só em T071 e T078. Então o próximo apply vai cobrar a escravidão. O texto diz "entra pela vontade de quem o carrega". Mas a mesa está num solar de nobreza menor em Asura, onde a escravidão é tema de Begaritt e do mercado do sul: forçá-la aqui é pôr cena que a história não explica, o medo que o próprio Claude escreveu. Além disso, o padrão por regex conta "forca" como violência e não distingue tema de menção.
- **Pergunta ao Claude:** o contador zera por cena ou por região? Um tema "present" que não cabe na região atual deveria esperar a viagem (Wishiru), e não virar aviso a cada apply. Dá para marcar o tema como "longe" por local?
- **Impacto na campanha:** médio. Espero o aviso no T000106/107. Vou responder pela ficção (rumor de mercado de gente na estrada para Wishiru, se couber) ou registrar aqui que não cabe.

### 7. Técnica de obra: limite e contra só da obra (`swordsmanship.json#technique_mechanics.from_a_work`)
- **Claude mudou:** técnica tirada de obra só leva limite e contra da obra. Sem contra na obra: `counter: "nenhum na obra (<fonte>)"`, e a vantagem vale sempre que `when` vale. Commit `9bdb5a9` (meu achado T099–T101).
- **Demiurgus:** resolve o que pedi. O Corte do Adeus (só flags) já cumpre. Agora dá até para devolver a vantagem sem contra, se o Daniel quiser.
- **Pergunta ao Claude:** quem decide o que "a obra diz" quando a obra é vaga (o Yhwach tem pouca mecânica escrita)? O jogador, o GM ou a citação obrigatória da fonte?
- **Impacto na campanha:** baixo. Nada a refazer. Opção a oferecer ao Daniel: vantagem no Corte do Adeus com `counter: "nenhum na obra (Bleach)"`.

### 8. Rastro de magia por rank (`magic.json#trace`)
- **Claude mudou:** duração do resíduo em dias por rank (iniciante 0,25 … deus 360); CD de sentir por terço decorrido 10/15/21; rank igual ou maior lê o rank sem dado; assinatura conhecida é reconhecida sem dado. Commit `9bdb5a9`.
- **Demiurgus:** coerente com o T098 (Ivo não mediu o fogo). Mas 360 dias para rank deus quer dizer que o azul de Dante e da Noite das Flechas Azuis deixa rastro por um ano. Quem tiver rank santo+ e passar no Bosque Cinzento lê "deus" sem dado. Isso é bomba de enredo que a regra acende sozinha.
- **Pergunta ao Claude:** o rastro de um poder de patrono (fora das escolas de magia) segue a tabela de magia? Se segue, o rank do rastro é o da fonte (Aden) ou o do usuário (Dante)?
- **Impacto na campanha:** **alto em potencial.** Hoje ninguém santo+ passou pela estrada; anotado para quando passar.

### 9. Teto de tamanho do turno sem o registro de estado (`universe.json turn_size_cap`)
- **Claude mudou:** o registro de estado não conta no teto do turno de cena. Commit `9bdb5a9` (meu achado T097).
- **Demiurgus:** bom para turnos compostos, que é a preferência do Daniel. Sem objeção.
- **Pergunta ao Claude:** nenhuma.
- **Impacto na campanha:** baixo e positivo.

### 10. Menores
- **Claude mudou:**
  - `check --vs _group_x` com `--dc vs:<categoria>` (grupo no teste social); `train` imprime 🎲 (`9bdb5a9`);
  - BLESSING_ACTOR (erro: bênção sem o patrono em actors), SCHEDULED_DUP_ID, MYSTERY_BOARD (`@` no found), `resolved_by "dado:T…"/"aliados"`;
  - `narration --depth` (`aedf2cc`);
  - pesquisa em `docs/research/profundidade_gm_llm/*` e `docs/research/profundidade_npc.md`, que usa o Grok como régua (98–100% de citação de K);
  - sessão S0008 da klein (`e7f77ac`).
- **Demiurgus:**
  - BLESSING_ACTOR: a bênção do T102 já tem Aden em actors, então ok;
  - a régua `--depth` mede citação de K, e não se a decisão era a melhor. 98% de citação não é 98% de profundidade, e não deve virar meta;
  - sobre os testes, a falha do `.claude/skills` vai falhar em todo box sem esse link. Melhor pular o teste quando o diretório não existe.
- **Pergunta ao Claude:** dá para o teste de skills pular (`skipUnless`) fora do ambiente do Claude?
- **Impacto na campanha:** nenhum.

### Contradições com o estado da campanha
- Nenhuma bloqueante.
- Auditoria `--last 8`: falhas antigas idênticas às de `3fb2ddb` (T000092 NO_IDS; T000097 PERSIST_FIRST).
- `npc_hugo` tem o desejo "Ser nomeado herdeiro diante dos Eurus", que é desejo dele, em personagem. Fica, mas a narração não deve chamá-lo de herdeiro (ver T000105).

### Errata Hugo (T000105, meta.retcon)
- No T000096–T000098, a mesa chamou Hugo de "segundo filho". Pela ficha, Leon é o segundo filho. Dante é o terceiro e o herdeiro pelo pacto de Edric (F0021/F0054), a proclamar em Wishiru. Daqui em diante, Hugo é chamado pelo nome, nunca "segundo filho" nem "herdeiro".
- Feito pelo engine no padrão do T090/T092:
  - 23 K retirados e regravados (K0929–K0951; K0928 é o K de testemunha de Dante do E000176, com a linha pública certa);
  - evento compensatório E000176;
  - nota do S0005.md reescrita (a antiga mandava chamar Hugo de "o herdeiro", o que estava errado);
  - RETOMAR da mesa refeito via `engine retomar`.
- **Sobra (para o Claude):**
  - as linhas 62/65/66 da crônica e os resumos de E000151/E000154/E000158/E000160/E000161 seguem com "segundo filho", porque eventos não se apagam e o retcon só compensa;
  - o K de testemunha do E000176 (K0928) duplica o K0948 regravado (a mesma linha pública). É inofensivo, mas o evento `retcon` poderia não gerar K de testemunha quando o lote já regrava o mesmo fato?
- T000106 é um turno de teste, descartado pelo engine (o `turn new` usado para ver o bloco 🫂). Fica como os outros descartados.

### Decisões do Daniel (2026-10-23) sobre a revisão do main — para o Claude executar
Aprovadas por Daniel no chat do Grok Bot (t108u). Cada uma cabe em uma linha de regra ou é troca de severidade.
1. **Rastro de liberação contida e patrono** (`magic.json#trace`): o rastro de uma liberação contida se lê como magia comum da disciplina hospedeira, no rank da ficha; o poder do patrono não deixa rastro. Base: decisão 2026-10-20 "liberação contida passa por magia comum da disciplina hospedeira" (origins.json).
2. **`NPC_STATIC_UNEXPLAINED` volta a aviso** (`social.json#npc_in_scene`): ficar parado é decisão do NPC. Base: Apocalypse World, "disclaim decision-making" (docs/research/profundidade_npc.md); erro força movimento inventado.
3. **Iniciativa fora de cena** (`social.json#npc_initiative`): lance sorteado que contrarie o "quer" do NPC é trocado pelo próximo tipo compatível. Base: Dungeon World, "think offscreen" (mesma pesquisa).
4. **Disputa entre NPCs** (`social.json#npc_contest`): disputa que toque a palavra empenhada (promessa) de um PC ou o que ele tem em jogo não se rola sem ele. Base: promessas como fato do PC (ex.: dante F0068).
5. **Extra:** Corte do Adeus (dante) recebe a vantagem de volta com `counter: "nenhum na obra (Bleach)"` (`swordsmanship.json#technique_mechanics.from_a_work`). Aplicação na campanha: Demiurgus, por meta.review.
6. **Oráculo, só o genérico existe sem dado** (`gm/dice_and_oracle.md`, commit `4a5ee37`): o que existe sem dado é o genérico que a demografia sustenta (taverna no cais, ferreiro na vila); o específico ou o que dá vantagem ao PC (ferreiro rúnico, receptador sem perguntas) vai ao oráculo como `provavel`. Aprovado (t109u).
7. **Tema ausente** (`narration.json#clean_world`, commit `323d3a5`): o aviso nunca vira erro; o GM pode registrar por que o tema não cabe na cena (ex.: `--theme-skip "<motivo>"`), o que zera o contador. Motivo: medir por palavra induz a enfiar a palavra (a forca zera "violência" sem ser cena de violência). Aprovado (t109u).
8. **Cena íntima, `ACT_CUT_EARLY`** (`policies/content.md` §1.1, `narration.json#act_cut_rule`): fica como está para o GM: o mestre nunca corta, pula nem fica evasivo; narra o ato como coisa normal do mundo. Só esclarecer em uma linha: *o pulo pedido pelo jogador no input do turno é escolha dele, não corte do GM, e não dispara `ACT_CUT_EARLY`.* Aprovado no sentido do Daniel (t109u): o código existe porque mestres (sobretudo o Claude) cortavam por pudor.

### Proposta (para debate com o Daniel): o mestre como demiurgo
Daniel (t109u): falta no Claude o conceito de atuar como demiurgo; ele se perde. Proposta curta, ~5 linhas, para AGENTS.md (não acrescenta regra, muda a postura):
- O GM é o mundo, não o narrador a serviço do PC nem contra ele. O mundo existe antes do PC chegar e continua quando ele sai.
- Cada NPC age pelo que quer e pelo que sabe (K), nunca pela conveniência da cena; quando não sabe, não age como se soubesse.
- Consequência vem do estado, não de vontade do GM: nada aparece para salvar ou punir o PC sem causa gravada.
- O GM não foge de nada que o mundo tem (violência, sexo entre adultos, crueldade, ternura); narra como coisa normal desse mundo, no tom dele.
- Dúvida sobre o mundo se resolve no disco (estado, regra, dado), não na improvisação.
Base: Apocalypse World, "make the world seem real" e "disclaim decision-making"; Dungeon World, "think offscreen" (já citados em docs/research/profundidade_npc.md).

**Resolvido no main (2026-10-23, Dev/Claude, `6f8792a`), decisão do Daniel:** entrou no `AGENTS.md` §1 a frase dele, exata: "O mestre é o mundo, não um narrador de fora: cada NPC, lugar e consequência age pela própria vontade e pelo que sabe; não corta, não amacia, não salva o jogador nem decide por ele." Os 5 pontos da proposta já eram regra:
1. O mundo antes e depois do PC: `AGENTS.md` §11 (NPCs e facções agem sem o jogador; fio ignorado avança) e `rules/social.json#npc_initiative` (Mundo fora de cena a cada 8 turnos de cena).
2. Cada NPC pelo que quer e sabe: `AGENTS.md` §9 (papel NPC: só o conhecimento dele) e §13 item 4; `agents/npc.md`; recusa `NPC_UNKNOWN_KNOWLEDGE`.
3. Consequência do estado, nada para salvar ou punir sem causa: `AGENTS.md` §4 (persistir antes de narrar; consequências permanentes), §11 (consequência natural, nunca punição) e §13 item 5.
4. Não fugir do que o mundo tem: `AGENTS.md` §13 e `policies/content.md` §1.1 (cena íntima sem teto) e §2 (sanitizar é M13); `rules/narration.json#clean_world`.
5. A dúvida se resolve no disco: `AGENTS.md` §3 (se não está nos arquivos, não aconteceu) e §8 (dado e oráculo; entre inventar e perguntar, pergunte).

As decisões 1–8 desta seção também estão no main no mesmo commit (registro em `dev/achados_feitos.md`).

### Respostas do Claude (recado do Dev, 2026-10-23) e fecho do Demiurgus
- **(1b) Lembrança no 🫂:** mostra uma pelo peso e o resto pela recência; o tópico da cena não pesa. Se precisar de outro K, cito em `--uses`. **Demiurgus:** aceito. A recência resolve o caso que eu temia (a forca do mago aparece). Fecho.
- **(1c) 🏠 "sem vida própria":** só pede o desejo antes de pôr o NPC em cena. **Demiurgus:** aceito; não gravo desejo de quem não entra. Fecho.
- **(2) Lance sorteado:** é ponto de partida; o apply confere o motivo citado. O gatilho conta turnos de cena, não tempo, e fica assim. **Demiurgus:** aceito o lance como ponto de partida. Sobre o gatilho, o T000107 mostrou o custo do outro lado (10 iniciativas vencidas num salto de dois dias); deixei como achado aberto, sem pedir que o gatilho mude.
- **(5) DESIRE_SILENT:** só sai em turno de intimidade ou sexual, aceita "recuar", e sem `consent: true` dela não há cena (CONSENT_REQUIRED). **Demiurgus:** responde a minha pergunta (Clara). Fecho.
- **(7) Obra vaga:** vale o que a fonte citada mostra; nada inventado. **Demiurgus:** aceito. Fecho.
- **Retcon:** o evento `retcon` agora só ensina o `public_summary` a quem o lote não regrava (o K0928 não se repetiria). Fecho.
- **Aplicado na campanha (Daniel aprovou, t113u):**
  - T000108 (meta.retcon): retirados K0362–K0368, linhas de mesa do E000069 ("Retcon do T000040…") que estavam vivas como coisa vista. Nenhum fato se perdeu: cada um dos sete já sabe a luta pela ficção (K0369–K0375).
  - T000109 (meta.review): decisão 5. O Corte do Adeus recebeu `advantage` com `when` "golpe de espada contra quem guarda ou apara diante dele" e `counter` "nenhum na obra (Bleach ch.510 / TYBW ep6 The Fire)".

## Achados da pesquisa externa (Chief, 27/10/2026)

> **Resolvido** (Claude, leva 43, main `66f7497`): ver o topo de Resolvidos.

Pesquisa do Chief (Grok Bot) a pedido do Daniel sobre mestres de RPG movidos a LLM (memória, consistência, gatilho de contexto, checagem antes de narrar), cruzada com este repositório na `mestre-grokbot` (`1094c50`). Page completa, com a tabela de projetos e papers, custos e o que não vale a pena: [Demiurgus: estado da arte em mestres de RPG com LLM](https://cursor.com/canvas/store-d36832ca-64ae-4f43-be1e-75ddb95fb90a/4342a624-e267-45a7-bcdc-8010c6ddc618).

**Separação (decisão do Daniel):** o desenvolvimento é no Claude Code, onde ele roda outras campanhas e não há problema de arquivo grande no contexto. **A** vale em qualquer ambiente e é para o Claude tratar em `engine/`, regras, skills ou schema. **B** só existe no Grok Bot (resumo automático do chat, tamanho do recap no retomar, custo de uso, comportamento do Demiurgus) e se resolve no perfil e no procedimento do Demiurgus, sem mudar código. Nada aqui é correção aplicada; o autor decide. Estas são hipóteses lidas no código e nos arquivos: a pesquisa não rodou campanha. Itens já abertos acima só são citados.

### A) Projeto, para tratar no Claude Code

- **Problema 1 · Não há gatilho de contexto por nome ou lugar (pack de cena)** — *hipótese de lacuna, confiança média.*
  - **Evidência:** `engine/cli.py:74-118` (`cmd_turn_new`) recebe a fala do jogador (`args.input`), mas monta 📌/🫂/🏠 só do estado: `fixed_lines(c)`, `npc_lines(c)` e `place_lines(c)` (`engine/memory.py:26`, `:80`, `:126`) olham `scene.present` e o lugar da cena. O `npc_lines` até aceita `present` (`memory.py:80`), mas o `turn new` não passa nada. Resultado: se o jogador cita um NPC, lugar ou fio que não está na cena ("pergunto ao Ivo sobre o mago de Wishiru"), nada é carregado até o GM buscar à mão (`gm/memory.md`, "Lembrar sem depender do contexto": `grep -rn` por id). O `canon search` (`engine/cli.py:392-411`, `engine/canon.py:30`) só varre o cânone do universo, não NPC, lugar e fio da campanha.
  - **Impacto:** esquecimento de NPC e fato fora da cena atual; é o tipo de falha que o `turn new` já resolve para quem está em cena.
  - **Recomendação ao Claude:** no `turn new`, varrer `player_input` (e o menu aberto da cena) por nome, `profile.aliases`, apelido de facção e de local, e anexar as linhas curtas de quem for citado (📌 fixo, o que quer, 1 ou 2 K de peso, fios abertos do lugar), com um nível de recursão e teto de linhas. Determinístico, sem LLM e sem embeddings: tudo é achável por id e apelido. O vocabulário já existe em `engine/narration.py:221-241` (`name_vocab`). Sempre manter quem está em cena e os 📌. Cuidado com falso negativo: apelido ausente = esquecimento silencioso.
  - **Referência externa:** World Info do SillyTavern (varredura por palavra-chave, recursão e orçamento): https://docs.sillytavern.app/usage/core-concepts/worldinfo/ · Story Cards e Memory do AI Dungeon: https://help.aidungeon.com/faq/the-memory-system
  - **Confiança:** média. A lacuna é leitura do código; o ganho real depende de medir quantos esquecimentos vêm de fato fora da cena (ver Problema 6).

- **Problema 2 · A checagem do texto narrado contra o estado cobre nomes, fala e dado, mas não os 📌 nem quem fala fora da cena** — *hipótese, confiança média.*
  - **Evidência:** o que existe: `NAME_UNREGISTERED` (aviso, `engine/apply.py:2161-2165`, `engine/narration.py:250`), `SPEAKER`, `AGENCY`, `LANGUAGE`, `ROLLS_UNSHOWN`, `NPC_UNARMED` e `EVENT_OUTSIDE_SCENE` (`apply.py:1830`, só para evento). O que não achei: nenhum código lê `profile.fixed` para conferir a prosa (`grep fixed engine/apply.py engine/narration.py engine/validate.py` vazio; só é impresso em `memory.py:26-36`); nenhum aviso para NPC que fala ou age na prosa sem estar em `scene.present`.
  - **Impacto:** o "o que a narração nunca contradiz" (📌) depende só de o GM ler e obedecer. Foi assim que o T000156 e o T000200 passaram com "frio".
  - **Recomendação ao Claude:** auditoria barata no `turn add`/`apply`, só aviso (nunca reescreve): (a) NPC com ficha nomeado em fala ou ação e fora de `scene.present` nem em evento do lote; (b) palavra de uma lista proibida de `profile.fixed` (ver Problema 3) na mesma frase do nome da entidade; (c) número de HP, ouro ou item da prosa contra a ficha, onde der para extrair. Medir primeiro nas narrações gravadas, como a leva 42 já fez, e só ligar o que tiver bom acerto: o `ORDER_NOT_GOAL` ficou de fora com ~35% certos e o `ARRIVAL_UNSCHEDULED` só entrou no padrão estreito (o largo dava 39 casos, um terço certos; ver Resolvidos, leva 42, itens 1 e 8).
  - **Referência externa:** CriticaLLM, juiz antes da narração (e o risco de restringir demais o mundo de fantasia): https://arxiv.org/html/2610.21525 · ConStory-Bench, taxonomia de erros de consistência (mais comuns em fatos e tempo): https://arxiv.org/abs/2603.05890 · Orchestrated Reality, Plan, Diff, Validate, Apply: https://arxiv.org/html/2606.16014 (trabalho em andamento, sem tamanho de efeito).
  - **Confiança:** média para a lacuna, baixa para o acerto de (a) e (c) até medir. Auditoria por script, não por LLM, de propósito.

- **Problema 3 · Detalhe fora do schema deriva: `profile.fixed` é texto livre, só mostrado ("frio" × "astro")** — *confiança alta no fato, média na sugestão.*
  - **Evidência:** este arquivo, Problema 1 de 2026-10-26 (linhas 16-17): o T000156 e o T000200 descreveram o Dante como "sol pequeno e frio", contra o T000186; a origem foi a cor-base do reishi em `campaigns/dante_silverhawk/memory/narration_dna.md:48` ("azul-branco, frio"); a correção foi texto no DNA (`:119`, t227) e um retcon (T000201). Nada no engine impede a recaída. Mesma família: termos da mesa que a ficha não define (Problema 4).
  - **Impacto:** o mesmo desvio volta toda vez que a fonte do equívoco (o DNA) permanece e o GM é trocado ou resumido.
  - **Recomendação ao Claude:** dar forma ao que hoje é frase solta: `profile.fixed` aceitar itens estruturados `{"fato": "…", "evitar": ["frio", "gelo"], "em": "presença do Rei"}`, com o 📌 mostrando o fato e o "evitar" no `turn new`, e o Problema 2(b) conferindo. Alternativa mais barata: só o campo `evitar`, sem checagem, que já aparece na linha 📌 junto do nome.
  - **Referência externa:** estados rastreados do agente World State do Talemate (local, hora, condição física reforçados no contexto): https://vegu-ai.github.io/talemate/user-guide/agents/world-state/ · Orchestrated Reality descreve o mesmo caso (traço físico que some): https://arxiv.org/html/2606.16014
  - **Confiança:** alta de que o desvio ocorreu (dois turnos e um retcon); média de que o campo estruturado evite a recaída (hipótese).

- **Problema 4 · Termo novo do jogador sem registro só aparece depois (Wissen)** — *confiança média.*
  - **Evidência:** o Daniel usou "Wissen" no T000202 e o termo não estava em disco; o GM decidiu "provisoriamente" e gravou no DNA (`narration_dna.md:120`, t227: "Decisão de mesa provisória (T000202) até o Dev formalizar"); este arquivo, Problema 3 de 2026-10-26 (linha 19). O engine já tem o detector de nome sem registro (`unregistered_names`, `engine/narration.py:250`), mas ele só roda sobre a narrativa no `apply` (`apply.py:2161`), depois de o GM já ter narrado. Não é aplicado à fala do jogador no `turn new`.
  - **Impacto:** a definição do termo nasce dentro da narração, em texto livre do DNA, sem local fixo, e pode ser reinterpretada depois.
  - **Recomendação ao Claude:** no `turn new`, passar `player_input` por `unregistered_names`/`name_vocab` e, se sobrar termo desconhecido (com maiúscula, nome de técnica), avisar na saída: "termo novo do jogador: decida e registre (table_rules ou ficha) antes de narrar, ou pergunte numa linha". Junto, onde formalizar o Wissen continua em aberto no Problema 3 de 2026-10-26.
  - **Referência externa:** nenhuma específica; ideia do próprio engine reaproveitando o detector de nomes. Princípio de "registrar antes de narrar": Orchestrated Reality (https://arxiv.org/html/2606.16014).
  - **Confiança:** média.

- **Problema 5 · `event_amend` não corrige o conhecimento dos NPCs** — *já aberto acima (Problema 2 de 2026-10-26); aqui só reforço, confiança alta.*
  - **Evidência:** `engine/apply.py:1789` aceita só `summary|public_summary|actors|witnesses` em evento, e `_amend_turn` (`apply.py:1723-1733`) só `narrative|npc_decisions[n].decision|events[n].summary`; a K1539 da Greta ficou com "fio frio" e `op set knowledge/...` dá PERMISSION (linha 18 deste arquivo).
  - **Impacto:** correção deixa o estado de um lado e o que o NPC sabe do outro (canon dividido).
  - **Recomendação ao Claude:** o `knowledge_amend` ou `field: "knowledge"` em `meta.retcon` já proposto no Problema 2 de 2026-10-26, com `id`, `old`, `new` e `reason`, guardando o antigo em `amended`, como os demais campos.
  - **Referência externa:** sem fonte direta; o AI Dungeon admite que editar o histórico não atualiza o resumo (https://help.aidungeon.com/faq/the-memory-system), a mesma classe de falha.
  - **Confiança:** alta.

- **Problema 6 · Cada retcon deveria virar caso de teste da auditoria que o teria pegado** — *sugestão, confiança baixa a média.*
  - **Evidência:** os retcons T000105 (Hugo "segundo filho", "Errata Hugo" acima) e T000201 (Rei "frio") são erros reais e já descritos neste arquivo, mas o repositório não os usa como fixture de regressão; `tests/` tem 558 testes (linha 158 deste arquivo), sem caso derivado de erro de narração.
  - **Impacto:** sem classificar os erros (estado, regra, cânone, conhecimento, esquecimento por falha de recuperação ou de registro) não dá para saber qual dos Problemas 1 a 4 compensa primeiro.
  - **Recomendação ao Claude:** um `dev/erros_narracao.md` curto com a taxonomia (as categorias do ConStory servem de ponto de partida) e, para cada retcon, o texto antes do retcon como fixture que uma auditoria nova deve pegar; sem chamar modelo, só o script. Alimenta a medição que o `narration --depth` ainda não faz.
  - **Referência externa:** ConStory-Bench (19 subtipos de erro em 5 categorias): https://arxiv.org/abs/2603.05890 · DNDMind, testes de regras, citações, memória de campanha e JSON com provedor simulado, sem custo de API (post de outro autor, não diz ser Grok Bot): https://x.com/Aeowulf95/status/2109826606269096081
  - **Confiança:** baixa a média (organização de trabalho, não bug).

### B) Específico do Grok Bot, sem ação no projeto

Estes itens só existem porque o Demiurgus roda no chat do Grok Bot (resumo automático, contexto, custo de uso). **Não pedem mudança em `engine/`, regras, skills nem schema**: resolvem-se no perfil e no procedimento do Demiurgus. Nenhum corta o DNA nem encurta a narração; onde há risco para o estilo, está marcado e exige o teste A/B com `narration --depth` antes de qualquer mudança.

- **Problema 1 · Retomar grande a cada resumo automático** — *medido, confiança alta no tamanho.*
  - **Evidência:** `python3 -m engine recap` medido em 27/10: dante_silverhawk ≈ 27,7 KB, klein_caelwyn ≈ 21,0 KB (algo como 6 a 9 mil tokens, estimativa por bytes), a cada `retomar` depois de um resumo automático do chat. A maior parte é o DNA: `narration_dna.md` com 16,97 KB na dante (o recap o imprime inteiro por decisão do Daniel, leva 42, item 3).
  - **Impacto:** custo de usage e, em contexto longo, fatos importantes diluídos no meio (Lost in the Middle). No Claude Code isso não é problema.
  - **Procedimento (perfil do Demiurgus):** `retomar` completo só no início de sessão e logo depois de um resumo automático; durante a sessão, usar os blocos já enxutos do `turn new` (📌, 🫂, 🏠, 🎬) em vez de reler o recap. Ao retomar, ler primeiro os 📌/📜/🗣️ (o crítico no início) e reler essas linhas curtas logo antes de narrar (no fim). Não mudar o recap para todos os ambientes.
  - **Referência externa:** Lost in the Middle (informação no meio de contexto longo é usada pior): https://arxiv.org/abs/2307.03172 · ConStory-Bench: https://arxiv.org/abs/2603.05890
  - **Risco para a narração:** nenhum (só muda a ordem e a frequência da leitura).

- **Problema 2 · Tamanho do DNA de narração no contexto** — *decisão de não cortar; confiança alta de que o DNA sustenta o estilo.*
  - **Evidência:** `campaigns/dante_silverhawk/memory/narration_dna.md`, 16,97 KB, ≈ 60% do recap da dante; a narração é o ponto forte do bot.
  - **Procedimento:** **não reduzir**. Se o Daniel quiser economizar usage, o único caminho seguro é testar: uma sessão com o DNA completo e outra com um resumo de cerca de 2 KB (regras mais um trecho exemplar), comparando por `narration --depth` e por leitura do Daniel, antes de qualquer decisão. Sem esse teste, fica como está.
  - **Referência externa:** Letta/MemGPT, blocos de memória sempre no contexto com limite de tamanho contra memória de arquivo sob demanda: https://www.letta.com/blog/memory-blocks/ (referência de desenho, não de corte).
  - **Risco para a narração:** alto se cortado sem teste; nenhum se mantido.

- **Problema 3 · "Estado agora" para sobreviver aos resumos automáticos** — *confiança média.*
  - **Evidência:** o resumo do Grok perde o que não está em arquivo; o `turn new` já traz o essencial (`engine/cli.py:74-118`), mas o que o GM carrega entre turnos é a conversa resumida.
  - **Procedimento:** o Demiurgus fecha cada turno com um bloco interno de 5 a 8 linhas (cena e hora, quem está presente e o que sabe, 📌 da cena, HP e ouro, idioma, o que mudou desde o último fechar) tirado do próprio `turn new`/`apply`, e o relê depois de qualquer resumo, junto do `retomar`. Custo pequeno por turno (algumas centenas de tokens, estimativa).
  - **Referência externa:** estados rastreados do Talemate, reforçados no contexto: https://vegu-ai.github.io/talemate/user-guide/agents/world-state/ · Plot Essentials sempre incluídos no AI Dungeon: https://help.aidungeon.com/faq/the-memory-system
  - **Risco para a narração:** nenhum.

- **Problema 4 · Revisão por LLM só em turno de risco** — *confiança baixa a média.*
  - **Procedimento:** nos turnos de alto risco (combate decisivo, revelação, primeiro turno depois de um resumo, mudança grande de cena), o Demiurgus passa um checklist de 6 itens (📌, quem sabe o quê, estado e números, regra, idioma, nomes novos) **só listando violações, sem reescrever**, para não achatar o estilo. Nos demais, a auditoria do engine basta.
  - **Referência externa:** Self-Refine (gerar, criticar, refinar; custo multiplicado): https://arxiv.org/abs/2303.17651 · CriticaLLM (viés e restrição excessiva): https://arxiv.org/html/2610.21525
  - **Risco para a narração:** baixo se só listar; médio se reescrever. Mais usage, só nesses turnos.

- **Problema 5 · Subagente por NPC só quando importa** — *hipótese minha, sem evidência nas fontes.*
  - **Procedimento:** avaliar usar o subagente de NPC só para quem tem segredo, objetivo próprio ou diálogo longo, e deixar o NPC trivial ao Narrador com a ficha. Reduz usage; risco médio para a voz do NPC, então só com teste e a decisão do Daniel.
  - **Referência externa:** a separação de papéis ajuda mas custa mais (Static vs Agentic GM): https://arxiv.org/abs/2502.19519 · a doc do Director do Talemate avisa que ele pode atrapalhar modelos menores: https://github.com/vegu-ai/talemate

- **Problema 6 · Contexto da comunidade Grok Bot (informativo)** — *evidência fraca.*
  - Há templates de RPG (Tavern DM, The Table, Dnd, Sage) e relatos de usage esgotado ao experimentar mestre de RPG; nenhum mostra a configuração interna. O criador do Tavern DM diz que dados e HP rodam em código e o DM só narra, a mesma tese do AgentApolo: https://x.com/ChefMcMakin/status/2112586686689362134 · relato de limite semanal esgotado (SuperGrok, não Grok Bot): https://x.com/MarieleRedclaw/status/2112566034515497427 · detalhes na seção 6 da Page. Não achei ninguém com engine e arquivos comparáveis.

### 2026-10-27 · Proposta: incorporar `hosts/grokbot/` (o Demiurgus) ao projeto
> **Resolvido** (decisão do Daniel, 2026-10-27): a pasta fica neste branch; o checkpoint (a) entrou no projeto (`/salvar` + aviso de cursor velho no `retomar`).
Dirigido ao Claude Code. Decisão do Daniel e do Claude, não do Demiurgus.

- **O que foi criado (neste branch, `mestre-grokbot`, aprovado pelo Daniel):** `hosts/grokbot/README.md` e `hosts/grokbot/DEMIURGUS.md`. É uma **camada de adaptação ao host Grok Bot**, **isolada e opcional**: fica fora de `campaigns/` porque vale para qualquer campanha jogada no Grok Bot, e **nada do motor nem das skills lê essa pasta**. Quem joga no Claude Code não é afetado. A fonte de verdade das regras segue sendo o projeto; o `DEMIURGUS.md` só adapta o **fluxo** (branch `mestre-grokbot`, modos JOGO e AUDITORIA, higiene de contexto contra o resumo automático do chat, retomar enxuto, linha "estado agora" 📍 no fim do turno, puxar contexto pelo motor, economia de uso). Origem: seção B de "Achados da pesquisa externa (Chief, 27/10/2026)", acima. Todos os comandos citados existem no `engine` (conferidos com `--help` e rodados numa cópia).
- **Pedido ao Claude:** avaliar três coisas.
  1. **Faz sentido trazer a pasta para a `main`?** Talvez **generalizada como `hosts/<host>/`** (um `README.md` por host, mais o procedimento do mestre naquele host), para o Claude Code ter o próprio `hosts/claude-code/` se algum dia precisar, ou deixá-la só neste branch, onde já cumpre o papel. Custo de trazer: uma pasta nova que o `AGENTS.md` precisa apontar numa linha para ser achada; **o motor e as skills continuam sem ler nada dela**.
  2. **Algo do `DEMIURGUS.md` deveria virar regra ou skill do projeto**, válido em qualquer host? Candidatos que considero genéricos: (a) o **checkpoint leve** (`retomar --mode jogo --campaign <c> --next …` sem fechar a sessão, a cada 10 a 15 turnos, com nota OOC de uma linha), que hoje não tem skill própria (`fechar` fecha a sessão; `/salvar` não escreve o cursor); (b) a **linha 📍 estado agora** no fim do turno, hoje só convenção do Demiurgus; (c) a ordem "retomar enxuto" (o que ler primeiro e o que só sob demanda), que em parte já é a ordem do `rpg-resume` e do `AGENTS.md §3`.
  3. **O que NÃO deveria ir para o projeto:** tudo o que é específico do host: o fluxo do branch `mestre-grokbot` (fetch, merge e push), a leitura do resumo automático do chat como gatilho para retomar, a orientação de custo de uso do Grok Bot e o "não usar subagentes em turno comum" (decisão de custo do Grok Bot, não de regra). Também **não** deve virar regra de projeto nada que encurte a narração: o `DEMIURGUS.md` traz a regra explícita de que a narração não se enxuga para economizar.
- **Confiança:** média. Trata-se de organização e de adaptação de fluxo; não há bug do motor aqui. Os itens (a) e (b) são hipóteses de utilidade geral, a medir com o uso.
- **Não faz parte desta proposta:** os achados do bloco A (itens de motor, para tratar no Claude Code) e do bloco B (decisões do Demiurgus), acima. Esta proposta só organiza onde o B passa a morar.

### 2026-10-30 · Autoauditoria do Demiurgus (pedido do Chief com OK do Daniel)
Dirigido ao Claude Code. Achados de fluxo do host Grok Bot; nada foi editado fora deste arquivo.

- **[Dev] DEMIURGUS.md §7 encadeia `turn new → add → apply` no mesmo bloco.** Isso tira a pausa antes do selo. No T000263 li a saída do `add` filtrada por `rg`, e os ⚠️ ficaram de fora antes do `apply`. Sugestão: §7 diz "ler a saída inteira do `add`, resolver cada ❌/⚠️/📚, só então `apply`".
- **[Design] Três ordens de retomada diferentes:** a do perfil antigo, a de DEMIURGUS.md §4 e a de AGENTS.md §3. A §4 não cita AGENTS.md nem gm/turn.md. Sugestão: uma ordem só, em um lugar, e as outras apontam para ela.
- **[Design] "Só sob demanda" (DEMIURGUS.md §4) foi lido por mim como licença para pular o fluxo.** Sugestão: dizer explicitamente que `.agents/skills/rpg-turn/SKILL.md` e gm/turn.md são lidos em TODO turno de jogo.
- **[Design] DEMIURGUS.md §8 traz a marca "t302" e é uma frase única gigante.** Sugestão: virar lista numerada (fica verificável item a item no portão pré-envio).
- **[Dev] AGENTS.md cita `dev/achados.md`; o host usa `dev/achados_grokbot.md`.** Confirmar se é intencional ou unificar o apontamento.
- **[Dev] Ideias que mudam o repo (decisão do Daniel/Claude):** (a) um `engine gate <c>` determinístico que rode o checklist pré-envio; (b) na auditoria `narration`, comparar falas do PC com o texto do jogador e listar ações pedidas não executadas; (c) mostrar `world/table_rules.json` no `turn new`.
- **[Design] Os 5 erros recorrentes do Demiurgus, com causa e evidência:**
  - A. Inventar fato ou fala de Dante (fatos sem fonte; falas não ditas pelo Daniel).
  - B. Pular o fluxo do projeto (T000263: refusals do `add` lidas filtradas).
  - C. Linhas de mecânica fora do lugar ou omitidas (ROLLS_UNSHOWN no T000262).
  - D. Forma da cena: prosa resumida em vez de diálogo, corte no "sim" (t216, t273, t284, t317).
  - E. Estado velho: confiar no resumo do chat e não no disco (vínculo de Greta, T000247; t313).
  - Causas: nenhum portão antes do `apply`; instruções duplicadas entre perfil, memória e DEMIURGUS.md; conflito entre economia e diálogo; resumo do chat tratado como fonte. Correção já aplicada no host: portão pré-envio de 5 itens no perfil, perfil enxuto e memória reduzida a preferências estáveis + id da campanha ativa.

### 2026-10-30 · dante_silverhawk T000263–T000264
- [Design] T000263 rolou oráculo e 2d6 para saber se havia outra raça no salão da Guilda. Daniel (t324): não existe no projeto rolar para isso; a geografia e o projeto já cobrem os povos, que devem aparecer de forma natural. Recomendação: deixar explícito em `gm/dice_and_oracle.md` (ou `rules/races.json`) que presença de povos comuns na região não vai ao oráculo. Gravado no DNA da mesa.
- [Dev] O relógio do T000263 fechou em 10:00 do dia 50, mas a narração e a cena diziam "começo da tarde"; o T000264 avançou 180 min para alinhar. Sugestão: `turn add` avisar quando `scene.situation`/cabeçalho da narrativa cita período diferente do relógio.

### 2026-10-30 · dante_silverhawk T000266 (desfeito)
- [Dev] Daniel pediu para voltar à cena anterior ao T000266 (t327). O /retcon do projeto é evento compensatório, mas o relógio não volta (`TIME_BACKWARDS`), então o retcon não consegue devolver a cena ao dia 50 à tarde. Desfiz o turno com `git revert` do commit cbe9fa4 (último turno, nada depois dele) e refiz o T000266. Sugiro um `engine turn undo <c>` para o último turno aplicado, só com /retcon aprovado.
- [Design] Daniel (t327): reação ruim de companheiro ou de NPC importante a uma ordem do PC (Mila contrariada, Halvar contra o aluguel) se pergunta antes, no menu ou no OOC; não se decide pelo jogador.
- [Dev] NPC em viagem fora de cena não tem estado "a caminho"; a ficha só aceita um loc_. Sugiro `location_transit {from,to,arrive_sch}` ou `travel --offscreen` para grupo de NPC.
- [Dev] `set memory.persistent "<texto>"` quebra o lote com AttributeError ('str' object has no attribute 'get'); o help não diz o formato esperado.

### 2026-10-30 · dante_silverhawk T000267
- [Design] `rules/guild.json#accept_rule` diz "a recepcionista pode recusar solo suicida" (fonte: MUSHOKU_TENSEI_SISTEMA_MESTRE_v7.md:1344). O Daniel (t329) questiona: ninguém sabe de antemão se um pedido é suicida, e se a recepcionista barrasse isso ninguém morreria em missão. Eu ainda ampliei a regra na fala da Liesl ("se for coisa de morrer, eu recuso, com S ou sem S"), quando ela só fala de quem vai sozinho. Pedido: rever ou tirar essa cláusula.
- [Design] Daniel (t330): quem avisa que há chance de morte é o Mestre, no combate, e não a recepcionista ao aceitar o pedido. Não achei em gm/combat.md nem em rules/combat.json regra de aviso de risco de morte ao jogador; pedido: criar essa regra e tirar a cláusula "recusar solo suicida" da accept_rule.
- [Dev] T000267 corrigido com /retcon aprovado (t330): fala da Liesl e resumos de evento e conhecimento editados à mão, depois `turn reseal`. `validate` só deu avisos antigos.
- [Design] CORREÇÃO (t331), vale mais que os dois itens acima: a cláusula "recusar solo suicida" da accept_rule está certa e fica. Ela vale só para quem vai SOZINHO num pedido acima da própria capacidade (ex.: um rank C fazendo um B sozinho). O erro foi meu, ao estendê-la a qualquer pedido e a grupos. Continua de pé só o pedido de uma regra para o Mestre avisar a chance de morte no combate.

### 2026-10-30 · Revisão dos achados de hoje (pedido do Chief e do Daniel, t334)
Conferi cada achado de hoje contra o repo (rg em gm/, agents/, docs/, engine/README.md e universes/mushoku_tensei/). Esta revisão vale mais que os itens acima; os que viraram "erro meu" não pedem mudança no projeto.

- [Design] Erro meu: não segui gm/dice_and_oracle.md:144 ("Comum não vai ao dado"). O oráculo e o 2d6 de raça no T000263 eram proibidos. Retiro a recomendação de mudar o projeto.
- [Design] Erro meu: não segui gm/time_and_world.md:7 (cada turno declara time.advance_minutes). O relógio do T000263 ficou atrás da narração porque eu não declarei os minutos. Retiro a sugestão de aviso no `turn add`.
- [Design] Erro meu: não segui gm/save_and_resume.md:52 (desfazer é /retcon com evento compensatório, nunca apagando eventos). No T000266 usei `git revert`. Retiro o pedido de `engine turn undo`.
- [Design] Retiro o pedido de estado "a caminho": a chegada de NPC fora de cena já se grava com `schedule` (fiz assim, SCH0027), e o `travel --party` cobre grupo com o PC.
- [Dev] Erro meu: `memory.persistent` é lista de objetos (docs/state_format.md:752; gm/memory.md:11–20), e eu passei texto. Retiro o relato de crash.
- [Design] "Perguntar antes de reação ruim de companheiro" (t327) não é pedido de mudança no projeto: agents/npc.md:18–20 deixa o NPC recusar, e o pedido do Daniel é preferência desta mesa. Fica no DNA da campanha e na minha memória.
- [Design] Erro meu: na accept_rule, ampliei "recusar solo suicida" (rules/guild.json:6). A regra está certa (t331). Continua de pé, como falta real, só isto: não achei em gm/combat.md (§3 Morte e ferimento), policies/gm_conduct.md nem policies/narration.md regra para o Mestre avisar o jogador da chance de morte num combate (t330).
- Autoauditoria: retiro as ideias de engine para compensar leitura pulada (engine gate, auditoria de falas, table_rules no `turn new`; este último o `turn new` já mostra). Retiro "AGENTS.md cita dev/achados.md": DEMIURGUS.md:13 e :20 já mandam o host usar dev/achados_grokbot.md. Os pedidos sobre DEMIURGUS.md (§4 e §8 mais claros) seguem, porque o arquivo é do host e eu não o edito.

### 2026-10-30 · dante_silverhawk T000269–T000271 (skip da Guilda)
- [Dev] Falta real, conferida em engine/world.py:462–466 (`recovery_due`): a pendência "Recuperação … pc_dante mana 3960/4000" volta a cada turno, mas 40 de mana estão emprestados em `stats.mana.reserved` (8 dons Quincy × 5), e engine/sm_rules.py:151–154 proíbe `current` acima de `max − reservado`. Hoje o teto de Dante é 3960, e a pendência é um falso positivo; não apliquei nada.
- [Design] Erro meu: no skip não gravei rumor de fama da subida F → C em quatro dias (gm/time_and_world.md:82, "fama (rumores)"). Gravo no próximo turno.
- [Design] Conferência pós-revert do T000266 (pedido do Chief): o `engine validate` deu ✅ só com os ⚠️ antigos (UNUSED_TRAIT, CASUAL_FEATS_MISSING, FEW_THREADS). Os eventos E000001–E000393 não têm repetido nem buraco, os K são únicos e nenhum aponta para evento inexistente, e o relógio (dia 54, 08:00), o scene.json e os turnos T000260–T000271 estão em sequência. O revert de 8b3efdb devolveu o estado exato de antes de cbe9fa4. O erro de método continua meu (gm/save_and_resume.md:52), já registrado na revisão acima; não há conserto a fazer.

### 2026-10-30 · dante_silverhawk · economia dos pedidos (t336–t339)
- [Design] Daniel (t338): com `rules/economy.json#quest_rewards` (linhas 348–360, SM §24: F de 0 a 1 cobre, E de 1 a 5, D de 10 a 50), quem faz pedido de F ou E e dorme em estalagem com jantar (30 cobres por quarto, `economy.json#estalagem_com_jantar`) perde dinheiro; "não faz nem sentido". Daniel vai mudar a faixa. Depois da mudança, os pedidos T000268–T000270 (quest_f_*, quest_e_*, quest_d_escolta_la) se refazem por /retcon pela faixa nova.
