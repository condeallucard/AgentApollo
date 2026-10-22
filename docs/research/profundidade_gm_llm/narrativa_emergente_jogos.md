# Narrativa emergente e mundo que não gira em torno do jogador: mecânicas de jogos e tradução para um GM com LLM sobre engine de estado JSON

> Notas de pesquisa, fontes acessadas em 21/10/2026. Toda afirmação tem link. Onde a fonte é secundária ou fraca, isso está dito.
> Problema que estas notas servem: com as mesmas regras, o GM Claude faz os NPCs só reagirem ao jogador (1 evento fora de cena em 40 turnos, contra 7 do GM Grok), e humor e intenção dos NPCs quase nunca mudam. O autor quer "alguém age, algo chega", com o mundo andando por conta própria, sem tomar o lado do jogador e com turnos curtos.
> Campos citados do projeto (`agent_state.plan`, `next_initiative`, `NPC_STATIC`, `scheduled`, `npc_initiative_every_turns`) vêm de `docs/state_format.md` §agent_state e de `engine/world.py` (`initiative_due`).

## 1. AI Director de Left 4 Dead (Michael Booth) e ritmo adaptativo

### Takeaway
O Director de L4D combina duas peças. A primeira é a **população procedural com "Structured Unpredictability"**: várias fontes de ameaça e recurso, cada uma com sua frequência e janela aleatória, sobrepostas. A segunda é o **ritmo dramático adaptativo**: uma "intensidade emocional" por jogador sobe com o perigo e decai com o tempo, e uma máquina de 4 estados (Build Up, Sustain Peak, Peak Fade, Relax) decide quando gerar ameaças novas. O detalhe que mais importa para o projeto: **os chefes ficam fora do controle de ritmo**. Parte do mundo segue o próprio cronograma, haja calma ou não.

### Cited Findings
- Os slides "The AI Systems of Left 4 Dead" (Michael Booth, Valve, 2009) dão dois objetivos ao Director: promover a rejogabilidade e gerar um ritmo dramático. — [Booth, Valve 2009 (PDF)](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- A população é a sobreposição de várias funções de povoamento em que espaço e tempo variam. Wanderers são de alta frequência. Mobs (20 a 30 infectados) e Special Infected são de frequência média. Bosses e caches de arma são de baixa frequência. Itens de consumo são de frequência média. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- Mobs surgem em intervalos aleatórios de 90 a 180 s (no Normal), num ponto "atrás" do grupo. Um evento do jogo (o vômito do Boomer) força um mob e zera o intervalo. O tamanho do mob cresce do mínimo ao máximo conforme o tempo passa desde o último. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- Os bosses são posicionados a cada N unidades da rota de fuga, com um desvio aleatório. Três cartas são embaralhadas e distribuídas: Tank, Witch e "Nada". Repetições seguidas não são permitidas. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- Os wanderers ficam guardados como simples contagem (N) por área e só viram entidades quando a área entra no conjunto ativo. O N zera quando a área fica visível ao jogador ou quando o Director está em Relax. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- O "ritmo dramático" é ajustar o ritmo em tempo real para maximizar o drama. A inspiração é o ritmo "pontiagudo" de Counter-Strike: combate constante cansa, e inatividade longa entedia. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- O algoritmo estima a intensidade de cada sobrevivente e acompanha o máximo dos quatro. Se ela está alta demais, ele remove as ameaças maiores por um tempo; senão, cria uma população interessante. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- A intensidade sobe com o dano sofrido (proporcional), ao ser incapacitado, ao ser puxado de uma borda e quando um infectado morre perto (inversamente proporcional à distância). Ela decai para zero com o tempo, **mas não decai enquanto houver infectados engajando**. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- Os estados funcionam assim:
  - **Build Up**: população completa até a intensidade cruzar o limiar de pico.
  - **Sustain Peak**: mantém a população por mais 3 a 5 s, o que garante um build-up mínimo.
  - **Peak Fade**: passa à população mínima e espera a intensidade sair do pico, deixando o combate em curso terminar sem gastar o Relax.
  - **Relax**: população mínima por 30 a 45 s, ou até o grupo avançar o bastante; depois volta ao Build Up.

  — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- A população mínima do Relax não tem wanderers até o time ficar "calmo", nem mobs, nem Specials novos (os que já existem podem atacar). **Os chefes não são afetados pelo ritmo adaptativo**: sem eles o ritmo sofre demais, e servem justamente para quebrar o ritmo. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- Em entrevista de 2007, Booth descreve o sistema como algo que reage tanto ao jogo calmo demais quanto ao combate longo demais (fonte em japonês, resumida pela busca). — [Game*Spark, 10/04/2007](https://www.gamespark.jp/article/2007/04/10/11866.html)
- Ressalva: blogs citam números como "limiar de estresse 0,75" ou "−60% de specials", mas nada disso aparece nos slides primários e não deve ser usado. — [Ofzen and Computing, 2026 (fonte fraca)](https://www.ofzenandcomputing.com/ultimate-left-dead-legacy-guide/)

### Inferences
- **Tradução direta ("diretor de chegadas")**: um campo em `agent_state/world.json`, por exemplo `director: {intensity, phase, phase_turns, last_arrival_turn}`.
  - O `apply` sobe a `intensity` por regra fixa: dano sofrido pelo PC, condição nova, ameaça presente na cena, conflito social aberto, perda de recurso.
  - Ela decai 1 por turno de cena **só se não houver ameaça ativa**.
  - Em `build_up`, se nenhuma "chegada" aconteceu em K turnos, o engine **sorteia** uma carta de um baralho de chegadas: mensageiro, NPC com plano em curso, rumor, consequência de fio ignorado, fauna da faixa, ou "nada".
  - Em `relax`, nada novo entra, mas o que já está em cena continua.
  - Custo: zero contexto do LLM, que só recebe uma linha "⚡ chegada: …".
- **A lição dos "bosses fora do ritmo"** pesa contra o "DM bonzinho" (régua anti-DM-bonzinho do SM, na memória do projeto). O Relax só pode segurar **chegadas novas de ameaça menor**. Relógios de facção, agendados e iniciativa de NPC vencem em qualquer fase, porque o mundo não espera o jogador respirar.
- **O baralho com "Nada" e sem repetição seguida** é um mecanismo barato de imprevisibilidade estruturada que o LLM não consegue enviesar. Ele também resolve o viés de "sempre algo dramático", porque o "nada" é uma carta legítima.
- O `NPC_STATIC` já existe e equivale a medir a "intensidade" do lado dos NPCs. Falta o par dele: um gatilho que **obrigue** uma mudança quando o contador passa do limite (ver CK3, estresse, na seção 4).

### Gaps
- Não consegui abrir o PDF no domínio valvesoftware.com (deu erro 502). Usei o espelho steamcdn, que é idêntico pelo caminho `/2009/`. O evento exato da palestra (costuma-se citar o keynote do AIIDE 2009) não está escrito nos slides.
- Não achei fonte primária sobre o Director de L4D2 (clima, rotas alternativas) nem sobre outros diretores adaptativos (por exemplo, a "AI Director" de Alien: Isolation) dentro do limite de buscas.

## 2. Narradores de RimWorld (Cassandra, Phoebe, Randy) e as ideias de Tynan Sylvester

### Takeaway
O narrador de RimWorld é um escalonador de incidentes. Ele tem um ciclo liga/desliga de ameaças com espaçamento mínimo, "pontos de ameaça" derivados da riqueza e da população da colônia, um fator de "adaptação" que sobe com o tempo e cai quando se perdem colonos, e uma "intenção de população" que regula a chegada e a saída de gente. Tynan Sylvester enquadra o jogo como "gerador de histórias". O artigo dele "The Simulation Dream" traz duas leis úteis aqui: **o que não entra no modelo mental do jogador é inútil**, e **a apofenia preenche o que o sistema não simula**.

### Cited Findings
- Segundo a RimWorld Wiki (via resumo de busca), a riqueza da colônia vira "Storyteller Wealth", dividida em pontos de riqueza e pontos por colono. Construções contam pela metade. Os pontos de riqueza vão de 0 (com 14 mil) a 2.400 (com 400 mil). Cada colono vale de 15 a 140 pontos, conforme a riqueza. Há teto de riqueza (1 milhão) e de pontos (10 mil), e os pontos são multiplicados pela escala de dificuldade e pelo fator de adaptação. A página é marcada como possivelmente desatualizada. — [RimWorld Wiki, Raid points (acesso 10/2026, só via snippet)](https://rimworldwiki.com/wiki/Raid_points); [RimWorld Wiki, Wealth management](https://rimworldwiki.com/wiki/Wealth_management)
- O fator de adaptação sobe com o tempo, cai quando se perdem colonos e tem teto. A fonte é um post de usuário na Steam, mais fraco que a wiki. — [Steam Community, discussão RimWorld](https://steamcommunity.com/app/294100/discussions/0/3416559828445292909)
- Cassandra começa o ciclo no dia 11 com uma fase "On" de 4,6 dias, alterna fases e garante pelo menos 1,9 dia entre ameaças maiores (via snippet da wiki). — [RimWorld Wiki, Cassandra Classic](https://rimworldwiki.com/wiki/Cassandra)
- Cada narrador tem população desejada mínima, máxima e crítica. Um usuário lista 4 e 13 para todos, com crítica de 18 (Cassandra e Phoebe) e 50 (Randy). Acima disso, o narrador manda eventos que reduzem a colônia. Os números divergem entre fontes. — [Steam Community, população](https://steamcommunity.com/app/294100/discussions/0/3040481812832702908)
- Cassandra aumenta o desafio em escalada constante. Phoebe espera mais entre ameaças. Randy dispara eventos bons e ruins sem padrão. — [Giant Bomb, RimWorld](https://giantbomb.com/rimworld/3030-44272/)
- Na GDC 2017 ("RimWorld: Contrarian, Ridiculous, and Impossible Design Methods"), Sylvester descreveu o enquadramento do jogo como **gerador de histórias**, não como jogo. Também falou em deixar recursos de fora de propósito para o jogador preencher a história. — [GDC Vault 1024232 (2017)](https://gdcvault.com/play/1024232/-RimWorld-Contrarian-Ridiculous-and); [GDC news (2017)](https://gdconf.com/news/gdc-youll-see-rimworld-devs-succeeded-everything-wrong)
- No artigo "The Simulation Dream" (02/06/2013), Sylvester distingue o **Game Model** (o código) do **Player Model** (o modelo na cabeça do jogador). As histórias acontecem só no segundo. Tudo que fica no Game Model sem passar para o Player Model é inútil: as ecologias de Ultima Online e do BioShock inicial degeneraram em ruído porque o jogador não as percebia. — [Sylvester, Game Developer, 02/06/2013](https://www.gamedeveloper.com/design/the-simulation-dream)
- No mesmo texto, ele propõe aproveitar a apofenia, isto é, pôr no Player Model significado que não foi implementado no Game Model. A definição dele: "Apophenia is seeing meaningful patterns in random or meaningless data." — [Sylvester 2013](https://www.gamedeveloper.com/design/the-simulation-dream)

### Inferences
- **A lei do Player Model explica o sintoma do projeto.** Um evento fora de cena que não chega ao jogador por um vetor (rumor, carta, NPC que aparece, lugar mudado, preço que subiu) é peso morto. O tick precisa produzir **chegadas**, não só registros. Proposta: toda iniciativa de NPC resolvida fora de cena gera um item `vector` obrigatório (rumor regional, testemunha, objeto, agendado com `agenda: true`), que o `apply` valida.
- **Conflito com uma regra do projeto.** A escala de ameaça de RimWorld, que cresce com a riqueza e a população do jogador, viola o limite inviolável #5 do AGENTS.md ("escalam CD, preço ou inimigos pelo poder ou riqueza do PC"). Só a **cadência** se traduz: ciclo liga/desliga, espaçamento mínimo e a carta "nada" de Randy. A fama por região pode decidir **quem** nota o PC (quais atores se aproximam), nunca **quão forte** ele é. Isso é coerente com a regra de "fauna fora da faixa sem causa".
- **A "intenção de população" se traduz como "intenção do mundo".** O engine pode ter um alvo de "fios ativos" (por exemplo, de 2 a 4). Abaixo do mínimo, o tick abre um fio a partir de um plano de NPC já existente. Acima do máximo, ele fecha o fio mais ignorado com uma consequência natural, nunca uma punição (AGENTS.md §11).
- Os três narradores mostram que **perfis de cadência** podem ser uma configuração da campanha (`config.storyteller: escalada | espaçado | aleatório`) sem tocar nas regras de dano.

### Gaps
- A RimWorld Wiki fica atrás de um desafio Cloudflare. Os valores (dia 11, 4,6 dias, 1,9 dia, curvas de pontos) vêm de snippets de busca e não foram conferidos no XML do jogo (`Storytellers.xml`) nem na página completa. Não verifiquei a versão do jogo.
- Não confirmei com fonte primária como funciona o MTB por categoria de incidente (ThreatBig, ThreatSmall, Misc) nem o "cooldown" por incidente.
- Não encontrei o trecho do livro *Designing Games* (2013) sobre apofenia. A citação veio do artigo "The Simulation Dream", que é do mesmo autor e ano.

## 3. Dwarf Fortress e Caves of Qud: história procedural e agentes com objetivos que geram história

### Takeaway
São dois polos. **Dwarf Fortress** simula o processo: figuras históricas com planos ("intrigue") recrutam agentes por suborno, chantagem e lisonja, e a contra-inteligência coleta evidências de forma "justa". **Caves of Qud** simula o artefato: sorteia o evento primeiro e **racionaliza a causa depois**, a partir do estado da entidade ("o efeito causa a causa"). Para um GM com LLM, o método do Qud é o mais barato e o que melhor combate a passividade. O engine decide **que** algo acontece, e o LLM só explica **por quê**, usando objetivos e conhecimento já gravados.

### Cited Findings
- O artigo "Subverting Historical Cause & Effect: Generation of Mythic Biographies in Caves of Qud", de Grinblat e Bucklew (FDG 2017, 14 a 17/08/2017), usa uma máquina de estados e uma gramática de substituição. O sistema gera primeiro os eventos históricos e depois os racionaliza ex post facto. — [Grinblat & Bucklew, FDG 2017](https://www.pcgworkshop.com/archive/grinblat2017subverting.pdf)
- O modelo de geração funciona assim:
  - Cada sultão nasce com algumas propriedades: nome, pronomes, ano e região de nascimento e um **domínio** (gelo, vidro, estrelas, força, acaso…).
  - O sistema escolhe ao acaso um evento de um conjunto (por exemplo, "sitia uma cidade"), resolve o resultado em parte pelo estado e em parte por ramificação aleatória, e atualiza o sultão, as outras entidades e o estado global.
  - Repete isso cerca de 12 vezes e fecha com a morte.
  - Cada evento vira um texto curto, que eles chamam de "gospel".

  — [Grinblat & Bucklew 2017](https://www.pcgworkshop.com/archive/grinblat2017subverting.pdf)
- A causalidade não é intrínseca: os eventos são escolhidos ao acaso, mas o texto professa causas. Para preencher "agindo contra #injustiça#", o evento procura no estado do sultão uma propriedade com valor (facções aliadas, profissão, domínio). Se não acha, **cria uma**, por exemplo acrescentando sapos às facções aliadas. Nesse caso, nas palavras dos autores, o efeito causa a causa. — [Grinblat & Bucklew 2017](https://www.pcgworkshop.com/archive/grinblat2017subverting.pdf)
- O estado compartilhado funciona como "cola". Como poucas propriedades são reaproveitadas por muitos eventos, surgem micro-narrativas: um pacto com gatos num evento vira o motivo de uma batalha "para libertar gatos" no seguinte. O domínio atravessa a vida inteira como fio temático. Na época havia 10 domínios e 19 eventos. — [Grinblat & Bucklew 2017](https://www.pcgworkshop.com/archive/grinblat2017subverting.pdf)
- Os autores evitaram de propósito um arco narrativo prescrito e contam com a **apofenia** do jogador. O jogador recebe a história aos pedaços, em santuários, pinturas e NPCs (pelo "ritual da água", que troca segredos por reputação). Um diário ordena os pedaços cronologicamente. Lugares e itens da história viram lugares e itens reais do mundo (o martelo perdido numa batalha está no local histórico). — [Grinblat & Bucklew 2017](https://www.pcgworkshop.com/archive/grinblat2017subverting.pdf)
- Como trabalho futuro, os autores propõem eventos que gerem **versões conflitantes** do mesmo fato, conforme o ponto de vista (sitiado contra sitiante). — [Grinblat & Bucklew 2017](https://www.pcgworkshop.com/archive/grinblat2017subverting.pdf)
- Há uma palestra na GDC, "Procedurally Generating History in Caves of Qud" (Grinblat), sobre o mesmo método de gerar o evento e racionalizar depois. — [GDC Vault 1024990](https://gdcvault.com/play/1024990/Procedurally-Generating-History-in-Caves)
- O artigo Winnow classifica o Qud como um "sifter" retrospectivo: as figuras agem ao acaso, e padrões sobre as ações identificam motivações plausíveis. — [Kreminski, Dickinson & Mateas, AIIDE 2021](https://mkremins.github.io/publications/Winnow_AIIDE2021.pdf)
- A versão 0.47.01 de Dwarf Fortress (29/01/2020), o "villains release", trouxe intriga: figuras históricas executam planos. — [Bay 12, Patreon 0.47.01 (2020)](https://www.patreon.com/posts/33545993); [DF Wiki, Intrigue](https://dwarffortresswiki.org/index.php/Intrigue)
- Na geração do mundo e no mundo ativo, as figuras históricas fecham **acordos** entre si (financiamento, assassinato, roubo) por persuasão, chantagem e suborno. Cada uma mantém uma lista de planos e sabe como lidar com outras figuras. As civilizações têm contra-inteligência que **coleta evidências** de testemunhas, interrogatórios e vigilância, e isso gera pistas sobre quem vigiar em seguida. A wiki diz que os dois lados "ganham de forma mais ou menos justa". — [DF Wiki, Intrigue](https://dwarffortresswiki.org/index.php/Intrigue)
- As técnicas de corrupção são intimidação, invocar a patente, chantagem, lisonja, simpatia religiosa, prometer vingança e suborno direto. O vilão ou o agente escolhe a técnica que julga melhor, **mas o julgamento pode errar de propósito** se ele julga mal o caráter do alvo ou se a organização não foi infiltrada. Vilões usam intermediários e mandam mensagens de forma abstrata quando viajar seria inadequado. — [DF Wiki, Villain](https://dwarffortresswiki.org/index.php/Villain)
- Os planos incluem roubo, sabotagem, sequestro, assassinato, golpe, desvio de verbas, iniciar guerras e incriminar inimigos. — [ModDB, DF 0.47.04](https://www.moddb.com/games/dwarf-fortress/news/newest-dwarf-fortress-release-version-04704)
- No modo fortaleza, membros de organizações visitam a fortaleza para corromper residentes, às vezes com pseudônimo. Só o interrogatório revela a intenção. — [DF Wiki, Intrigue](https://dwarffortresswiki.org/index.php/Intrigue)
- Tarn Adams diz que quer um "gerador de mundos de fantasia" em que eventos anteriores moldem os posteriores. O modo Legends permite ler a história gerada. — [PC Gamer (entrevista)](https://www.pcgamer.com/au/the-creator-of-dwarf-fortress-doesnt-really-like-to-play-games-like-dwarf-fortress/); [USC Game Changers 2016](https://scalar.usc.edu/works/game-changers-2016-exhibit/dwarf-fortress)

### Inferences
- **"Iniciativa à Qud" é a correção mais barata para o NPC passivo.** Quando um `next_initiative` vence, o engine **sorteia o tipo de resultado** numa tabela: avança um passo do plano, sofre um revés, entra em atrito com outro NPC, descobre algo, recruta um aliado, muda de lugar, ou "nada visível". O LLM só **racionaliza** o resultado com os `goals`, os `knowledge` e as `relationships` do NPC. Se não houver motivo no estado, ele cria um motivo plausível e o grava (é o "efeito causa a causa"). Assim o GM não precisa *decidir* agir. Ele precisa *explicar* uma ação que já foi decidida, e essa é a tarefa em que LLMs são bons.
- **O domínio do Qud vira o "tema" do NPC.** Um campo curto (`motif`: "dívida", "orgulho de clã", "fome de magia") reaproveitado em toda racionalização dá coerência sem histórico longo no contexto.
- **O plano de vilão de DF vira uma escada de passos com dependências.** Por exemplo, `plan.steps[].needs: ["agente em loc_ars", "ouro 50", "saber K0012"]`. O engine só deixa o passo vencer quando a dependência existe, e o passo "recrutar" é uma ação com teste e técnica (suborno, chantagem…), com julgamento que pode falhar. Isso é justo e, ao mesmo tempo, indiferente ao PC.
- **A contra-inteligência "justa" de DF é o espelho do lado do PC.** As facções coletam evidências do que o PC faz, pelo `knowledge` das testemunhas que o `apply` já grava, e agem com base nelas. O mundo não sabe o que não viu.
- Versões conflitantes do mesmo fato encaixam no `knowledge` por portador: cada testemunha guarda a sua versão, e os rumores circulam com o viés de quem conta.

### Gaps
- Não obtive fonte primária (Tarn Adams) sobre o algoritmo da geração de mundo de DF: a frequência com que as figuras avaliam os planos e os pesos usados. A wiki é de comunidade, embora a qualidade seja marcada como "Superior".
- Não verifiquei o ano da palestra do Qud na GDC (o ID do Vault sugere 2018, mas não confirmei) nem o conteúdo além do resumo.

## 4. Crusader Kings II/III: traços, pesos da IA, estresse, esquemas, opiniões e memórias

### Takeaway
No CK3, a personalidade (traços) define **valores de IA**, como ambição, ganância, honra, racionalidade e zelo, que pesam as escolhas. O **estresse** pune o personagem que age contra os próprios traços e, num limiar, provoca uma "crise mental" que força uma mudança de comportamento. As **memórias** (desde 1.7, em 2022) registram "o quê, quando e com quem", algumas desbotam e são usadas por eventos (por exemplo, um assassino que cita a ofensa). A IA compete ativamente pelos mesmos recursos que o jogador.

### Cited Findings
- O Dev Diary #105 (atualização 1.7 "Bastion", 2022, PDX-Trinexx) apresenta as memórias:
  - Personagens lembram eventos grandes (nascimento de filhos, batalhas, mortes de próximos, sucessão) e pequenos (interações na infância).
  - O sistema guarda o quê, quando e com quem.
  - Algumas memórias desbotam e outras permanecem. Personagens do jogador, e os que provavelmente virão a ser, guardam memórias por mais tempo.
  - Memórias disparam conteúdo e são citadas em eventos.
  - Existem memórias privadas.

  — [CK3 Dev Diary #105 (2022)](https://devtrackers.gg/crusader-kings/p/2a45f27a-dev-diary-105-1-7-bastion-update)
- A 1.7 saiu com o DLC Friends & Foes em setembro de 2022. Memórias costumam se perder com a morte, mas governantes de topo e os que o jogador controlou as guardam mais tempo ou para sempre. — [GamingOnLinux, 09/2022](https://gamingonlinux.com/2022/09/crusader-kings-iii-friends-a-foes-out-with-free-update-and-free-weekend)
- O Dev Diary #105 também criou os traços Loyal e Disloyal, que afetam a chance de trair o cônjuge, entrar em facções e conspirar contra o suserano. — [CK3 DD #105 (2022)](https://devtrackers.gg/crusader-kings/p/2a45f27a-dev-diary-105-1-7-bastion-update)
- O Dev Diary #104 ("AI AI AI!", 2022) descreve arquétipos econômicos derivados de traços:
  - Warlike guarda dinheiro para guerra.
  - Cautious guarda reserva proporcional ao porte e investe quando se sente "seguro".
  - Builder gasta tudo em construções.
  - Unpredictable escolhe de forma semi-aleatória, ponderada por traços e pela ousadia.

  A IA também usa "Find Secrets" e chantagem com mais frequência, e a tirania entra escalada pela personalidade e pela racionalidade. — [CK3 DD #104 (2022)](https://devtrackers.gg/crusader-kings/p/059cf6b8-dev-diary-104-ai-ai-ai)
- No mesmo diário, a IA passa a oferecer vassalagem aos pequenos vizinhos com mais frequência. O objetivo é tirar do jogador o monopólio de vassalizar: quem demora vê a IA chegar antes. — [CK3 DD #104 (2022)](https://devtrackers.gg/crusader-kings/p/059cf6b8-dev-diary-104-ai-ai-ai)
- Os valores de IA vêm dos traços e incluem `ai_ambition`, `ai_greed`, `ai_honor`, `ai_rationality` e `ai_zeal`. Modders podem alterá-los no arquivo de traços (fonte: fórum, discussão de modding). — [Paradox Forum (modding)](https://admin-forum.paradoxplaza.com/forum/threads/how-do-i-make-ai-more-aggressive.1256004)
- O Dev Diary #31 ("A Stressful Situation") define o estresse:
  - Ele mede o bem-estar mental e cresce quando os deveres obrigam o personagem a agir contra a personalidade, além de prisão longa, excesso de trabalho e luto.
  - Os níveis pioram saúde e fertilidade, e o nível 3 pode matar.
  - Cruzar um limiar dispara uma **crise mental**, um evento em que o personagem precisa agir para aliviar a pressão, com opções que dependem dos traços.

  — [CK3 Dev Diary #31 (Paradox Forum)](https://forum.paradoxplaza.com/forum/threads/ck3-dev-diary-31-a-stressful-situation.1399764/page-7)
- O Dev Diary #58 (patch Azure, 2021) amarra mais o estresse aos traços. O tímido não ganha estresse ao começar um esquema pessoal (mas demora mais). O clemente pode abrir mão de um "hook" para aliviar estresse. O diligente pode gastar estresse em desenvolvimento. — [CK3 Dev Diary #58 (2021)](https://forum.paradoxplaza.com/forum/threads/ck3-dev-diary-58-stre-ss-tching-the-traits.1472092)
- Um comentarista do fórum diz que a IA lida mal com o estresse: herdeiros chegam ao jogador com 2 ou 3 traços de estresse. É opinião de usuário. — [Paradox Forum, DD #58](https://forum.paradoxplaza.com/forum/threads/ck3-dev-diary-58-stre-ss-tching-the-traits.1472092)

### Inferences
- **O estresse é o mecanismo que falta para o humor parado.** Proposta: `agent_state.stress` (de 0 a N) sobe no `apply` quando a decisão gravada do NPC contraria um traço ou valor da ficha dele (o papel NPC marca `against_trait: "honrado"`), quando um objetivo dele falha, ou quando ele sofre perda ou humilhação. Ao cruzar o limiar, o engine cria uma **crise** pendente, que obriga mudança de `mood`, de `intentions` ou de `plan` (com opções por traço). Isso transforma o aviso `NPC_STATIC` em causa e consequência.
- **Memória à CK3**: um registro `{o quê, quando, com quem, peso, privada}` com decaimento por peso, e as memórias de peso alto ficam para sempre. O projeto já tem `reflections` e o ledger. Falta só a regra de **esquecimento** e a de **citar a memória** quando o NPC encontra o "com quem" (barato: um campo `grudge`/`debt` no relacionamento).
- **A IA que compete pelos mesmos alvos que o PC** é a forma mais direta de "o mundo não está do lado do jogador". O tick deveria preferir iniciativas de NPC que mirem **os mesmos objetos, lugares ou pessoas dos fios ativos do PC**, como um rival que aceita a mesma missão ou um nobre que corteja o mesmo aliado. É uma regra de seleção, não de dificuldade, e por isso não viola o limite #5.
- **Arquétipos de personalidade** (Warlike, Cautious, Builder, Unpredictable) são um jeito barato de dar a cada NPC um **padrão de iniciativa** sem LLM: o arquétipo pondera a tabela de resultados da seção 3.

### Gaps
- Não obtive o texto completo do DD #31 (tipos de crise, opções de alívio, números) nem a data exata dele. A página do fórum caiu num desafio do navegador.
- Não achei documentação primária sobre a **frequência** com que a IA do CK3 avalia ações por personagem (pulsos mensais e anuais), nem os pesos `ai_will_do` de esquemas.
- Não pesquisei as "ambitions" e "plots" do CK2 (o pedido citava CK II). Ficou fora por limite de buscas.

## 5. Sistema Nemesis (Middle-earth: Shadow of Mordor / Shadow of War)

### Takeaway
O Nemesis é uma **hierarquia de facção com vagas**: soldado, capitão, chefe de guerra. Missões entre NPCs (duelo, traição, banquete, recrutamento, execução, emboscada, prova contra fera) acontecem **com ou sem o jogador** e mudam o nível de poder e a posição de cada um. Os NPCs lembram o último encontro com o jogador e falam disso. A morte é condicional (pode voltar com cicatriz, salvo morte decisiva). É o modelo mais próximo do "alguém age" com consequência visível.

### Cited Findings
- A patente US 10.926.179 B2 ("Nemesis characters, nemesis forts, social vendettas and followers in computer games", Warner Bros.) tem prioridade em 26/03/2015 e foi concedida em 23/02/2021. Ela cobre a gestão de NPCs e de "centros de poder" a partir de hierarquias e de correspondências individuais entre traços ou patente e eventos. — [Google Patents US10926179B2](https://patents.google.com/patent/US10926179B2/en); [PatentArcade](https://www.patentarcade.com/?p=5803)
- Pela patente, um módulo de facção decide quais NPCs são afetados por um evento: se um superior morre, um inferior pode ser promovido. Um processo de eventos de facção pode ser disparado **periodicamente** ou por eventos, e ele cria registros de membro de facção a partir de regras de promoção. — [Google Patents US10926179B2](https://patents.google.com/patent/US10926179B2/en)
- A patente lista exemplos de mudança:
  1. **Promoção**: ocupar uma vaga vazia ou matar um capitão.
  2. **Duelo**: o vencedor ganha nível. Se o jogador matar um dos dois, o sobrevivente ganha mesmo assim. O covarde foge e sobrevive.
  3. **Traição** do guarda-costas.
  4. **Recrutamento**: três vitórias seguidas dão um nível.
  5. **Execução**.
  6. **Banquete**: se não for interrompido, o anfitrião ganha nível.
  7. **Prova pela provação** contra uma fera.
  8. **Emboscada**.
  9. **Morte**: se a cabeça ficou, pode voltar com cicatrizes, várias vezes; se foi decapitado, não volta mais.
  10. **Matar monstros**, que também dá nível.

  — [Google Patents US10926179B2](https://patents.google.com/patent/US10926179B2/en)
- Um módulo de diálogo escolhe falas a partir de eventos passados e de parâmetros que mudaram, "acumulando história". A fala pode indicar **memória do evento** na próxima vez que o NPC encontrar o avatar. — [Google Patents US10926179B2](https://patents.google.com/patent/US10926179B2/en)
- A patente também cobre "centros de poder" (fortes) cujas características dependem dos traços do NPC dono, e a "vendetta social" entre jogadores. — [Google Patents US10926179B2](https://patents.google.com/patent/US10926179B2/en)
- Na GDC 2018 houve a palestra "Helping Players Hate (or Love) Their Nemesis" (Chris Hoge, Monolith). — [GDC news (2018)](https://gdconf.com/news/attend-gdc-2018-behind-scenes-look-shadow-wars-nemesis-system)

### Inferences
- **"Disputa entre NPCs com prazo" como objeto do engine.** Quando dois NPCs (ou facções) têm objetivos em conflito, o tick cria um agendado do tipo `contest`, com os participantes, o prazo, o lugar e o prêmio (posto, território, favor). O jogador pode saber pela via normal (rumor ou agenda) e intervir. No prazo, o engine **resolve por si** (teste ou disputa com a ficha de cada um), aplica a mudança de posto ou poder e gera o vetor de notícia. Essa é a estrutura "acontece sem você, mas você pode mexer", e ela também resolve o problema de sete contra um.
- **Hierarquia com vagas**: facções no projeto já têm relógio. Somar uma lista ordenada de postos com ocupante faz qualquer morte ou queda abrir uma vaga, e o tick preenche a vaga por regra (ou por disputa). Daí nascem rivais novos sem o GM precisar inventá-los.
- **Memória do encontro com o PC**: um campo `last_encounter: {turn, outcome, scar}` no `relationships` do NPC com o PC, que o papel NPC é obrigado a citar no primeiro beat do reencontro. É barato e muito perceptível (lei do Player Model, seção 2).
- **Morte condicional ("volta se não foi decisiva")** é uma regra de mundo que gera recorrência sem trapaça. Precisa ser regra registrada (de `rules/`), nunca decisão narrativa ad hoc.

### Gaps
- Não acessei a palestra da GDC 2018 nem o material da Monolith sobre a frequência das missões e a seleção de quem sobe. Os detalhes vêm só da patente, que descreve modalidades possíveis ("may"), não necessariamente o jogo lançado.
- Os sites que explicam "como o Nemesis funciona" são de baixa qualidade e não foram usados.

## 6. Gerência de drama e drama interativo: Façade, Versu, Horswill, Talk of the Town, a tese de Ryan e o sifting (Felt, Winnow)

### Takeaway
Há duas famílias. Os **gerentes de drama** (Façade) escolhem a próxima "batida" pela pré-condição e pelo ajuste a uma curva de tensão alvo. O Versu é **simulacionista**: os NPCs decidem por utilidade, e o gerente de drama só cria situações (práticas sociais) ou ajusta desejos, **sem controlar ninguém**. A linha "curacionista" (Ryan 2018, Kreminski) diz: deixe a simulação gerar demais e **peneire** o log de eventos com padrões (story sifting). O Winnow (2021) faz isso **de forma incremental**, reconhecendo histórias pela metade e permitindo anunciá-las antes do fim. Em 2026, o trabalho de Lessard mostra que simular só "o sustento" raramente gera drama, então é preciso inserir **situações dramáticas** de autor, e a qualidade da narração pesa muito.

### Cited Findings
- **Façade** (Mateas & Stern, AIIDE 2005):
  - O gerente de drama sequencia batidas ("beats") anotadas com pré-condições, pesos, prioridades e **efeito sobre a tensão da história**.
  - Entre as batidas não usadas cujas pré-condições valem, ele escolhe a que melhor acompanha a trajetória próxima de uma curva de tensão alvo (aristotélica).
  - Ele fica **dormente** a maior parte do tempo e só age quando a batida atual termina ou aborta.

  — [Mateas & Stern, AIIDE 2005](https://cdn.aaai.org/AIIDE/2005/AIIDE05-016.pdf)
- No Façade, cada batida tem de 10 a 100 "joint dialog behaviors" e uma sequência canônica: transição de entrada, corpo, espera pelo jogador e transição de saída. "Handlers" reordenam a sequência conforme a ação do jogador. Havia 27 batidas, das quais umas 15 aparecem por partida, e cerca de 2.500 trechos. Os autores trocaram agência global por agência local. — [Mateas & Stern 2005](https://cdn.aaai.org/AIIDE/2005/AIIDE05-016.pdf)
- No Façade, a narrativa é dividida em várias **frentes de progressão** quase independentes, sequenciadas em paralelo, o que evita a explosão combinatória. Como o tom das peças combina, o jogador percebe causalidade entre partes que não são causais. — [Mateas & Stern 2005](https://cdn.aaai.org/AIIDE/2005/AIIDE05-016.pdf)
- **Versu** (Evans & Short, IEEE TCIAIG, jun. 2014):
  - Os agentes são autônomos e coordenados por **práticas sociais**, sucessoras dos scripts de Schank, implementadas como planos conjuntos reativos que **oferecem affordances**.
  - Cada agente decide sozinho, por seleção reativa baseada em utilidade.
  - Ponto central do artigo: as práticas nunca controlam os agentes diretamente, só sugerem ações.

  — [Evans & Short 2014](https://www.cs.uky.edu/~sgware/reading/papers/evans2014versu.pdf)
- No Versu, o gerente de drama **raramente** sobrepõe a autonomia. Ele atua num nível acima: cria práticas sociais novas, ajusta os desejos dos participantes e, em casos extremos, tira um personagem de cena. O próprio gerente é modelado como agente. — [Evans & Short 2014](https://www.cs.uky.edu/~sgware/reading/papers/evans2014versu.pdf)
- Outros pontos do Versu:
  - O agente olha as consequências de cada ação e escolhe a que melhor satisfaz seus desejos (encadeamento para a frente).
  - A maioria dos agentes tem desejo forte de respeitar as normas sociais, e o gerente de drama às vezes **reduz** esse desejo num personagem (o poeta Brown) para ele agir de forma escandalosa.
  - Cada personagem começa com objetivos de relação ou de autoimagem que afetam o desfecho.

  — [Evans & Short 2014](https://www.cs.uky.edu/~sgware/reading/papers/evans2014versu.pdf)
- **Ian Horswill, MKULTRA** (AIIDE 2015, demo): o jogador manipula NPCs **injetando crenças falsas** na base de conhecimento deles. Os puzzles exigem modelar crenças e motivações. O postmortem (AIIDE 2018) relata frustração de quem não entendia o funcionamento interno. — [Horswill, AIIDE 2015](https://ojs.aaai.org/index.php/AIIDE/article/view/12776); [Postmortem, AIIDE 2018](https://ojs.aaai.org/index.php/AIIDE/article/view/13027)
- **James Ryan, *Curating Simulated Storyworlds*** (tese, UC Santa Cruz, dez. 2018):
  - Mundos simulados não carecem de intriga. O material com potencial narrativo fica **enterrado** numa massa de material banal, e quem conta histórias de Dwarf Fortress ou The Sims está, na prática, fazendo **curadoria**.
  - A proposta é automatizar essa curadoria ("curationist emergent narrative").

  — [Ryan 2018, eScholarship](https://escholarship.org/uc/item/1340j5h2)
- Ryan propõe três técnicas:
  - **Contingent unlocking**: ações emergentes desbloqueiam ações posteriores. No exemplo dele, um registro de flerte habilita um registro de motivo, que habilita o assassinato.
  - **Causal bookkeeping**: cada entrada guarda um ponteiro para o evento que a habilitou, para permitir encadear para trás na hora de peneirar.
  - **Heurísticas de sifting**: identificam sequências interessantes e as entregam a um módulo narrador.

  — [Ryan 2018](https://escholarship.org/uc/item/1340j5h2)
- **Talk of the Town** (na tese de Ryan):
  - O conhecimento é feito de **facetas de crença** com fonte, "pais" (as facetas de outros personagens das quais derivou), força e evidências.
  - São 12 tipos de evidência, entre eles observação, exame de artefato, afirmação, escuta escondida, mentira, declaração (contar reforça a própria crença), mutação e esquecimento.
  - A **saliência** do personagem e do atributo define a probabilidade de algo ser observado, propagado, mal lembrado ou esquecido.
  - A mentira é recebida como afirmação, mas o sistema registra que foi mentira.

  — [Ryan 2018](https://escholarship.org/uc/item/1340j5h2)
- Ainda no Talk of the Town, as interações sociais disparam por probabilidade (extroversão, saliência e afinidade), com laços de realimentação: quem gosta conversa mais e passa a gostar mais. A mutação segue um grafo de probabilidades de autor (por exemplo, cabelo preto vira castanho com 75% e branco com 3%). — [Ryan 2018](https://escholarship.org/uc/item/1340j5h2)
- **Felt** (Kreminski, Dickinson & Wardrip-Fruin, ICIDS 2019) é um motor simples de sifting e simulação. Os padrões de sifting (em Datalog) casam sequências de eventos, e os personagens **usam o sifting para raciocinar sobre o mundo**: os padrões servem de pré-condição de ações. — [Felt, GitHub](https://github.com/mkremins/felt)
- **Winnow** (Kreminski, Dickinson & Mateas, AIIDE 2021):
  - É uma linguagem para sifting **incremental**: detecta sequências "com cara de história" enquanto ainda acontecem.
  - Cada padrão é um "kernel" de eventos ordenados mais restrições "unless-event" que invalidam a sequência.
  - A cada evento novo, só se verifica se ele inicia, avança ou mata um casamento parcial, o que custa pouco por evento.

  — [Winnow, AIIDE 2021](https://mkremins.github.io/publications/Winnow_AIIDE2021.pdf); [GitHub](https://github.com/mkremins/winnow)
- Os exemplos do Winnow são três padrões:
  - *breakHospitality*: o hóspede chega, o anfitrião que valoriza a comunidade o acolhe e depois o fere antes de ele partir.
  - *arsonRevenge*: dano, depois um plano de vingança, depois o incêndio.
  - *fatalError*: um erro que custa a vitória.

  Um casamento parcial (dano mais plano de vingança) já permite **prenunciar**, sugerir ações que avancem o plano ou deixar o jogador escolher se a vingança acontece. — [Winnow 2021](https://mkremins.github.io/publications/Winnow_AIIDE2021.pdf)
- Precedente comercial citado no Winnow: The Sims 2 compara eventos passados com uma biblioteca de "story trees" e **aumenta a probabilidade** dos eventos futuros que avançam árvores parcialmente casadas. Os detalhes são escassos. — [Winnow 2021](https://mkremins.github.io/publications/Winnow_AIIDE2021.pdf)
- O Centrifuge (Johnson-Bey & Mateas, 2021) é um editor visual de padrões de sifting para mundos simulados com centenas de personagens. — [Centrifuge (PDF)](https://eis.ucsc.edu/papers/Johnson-Bey_Centrifuge_PLIE2021.pdf)
- **2026 (o mais recente)**: Lessard et al. ("Narrative Gold Digging", FDG 2026, Copenhague, 10 a 13/08/2026) testaram as heurísticas "imprevisto" e "situações dramáticas de Polti" no simulador Chroniqueur.
  - A simulação de "meios de vida" raramente gerou eventos ricos, por isso incluíram situações dramáticas de autor (súplica, crime punido por vingança, revolta…).
  - Os resultados das heurísticas foram **inconclusivos**. Os autores apontam um "efeito de narração" (boa narração compensa material fraco) e um "efeito de história" (bom material resiste a narração medíocre).
  - Os avaliadores gostaram menos das histórias que os autores, que conheciam o mundo.
  - Usaram versões em GPT-4 e versões humanas de cada história.

  — [Lessard et al., FDG 2026](https://www.pcgworkshop.com/archive/lessard2026narrative.pdf)

### Inferences
- **O GM com LLM deve ser um gerente de drama no estilo Versu, não Façade.** As alavancas legítimas dele são: criar situação (um agendado, uma prática social, uma chegada), ajustar o desejo ou a prioridade de um objetivo de NPC (gravado com `by` e motivo) e escolher a próxima batida pela curva de tensão. **Ele nunca deve escrever a ação do NPC diretamente.** A ação sai do papel NPC (seção 9 do AGENTS.md) entre affordances. Isso combate o viés de "NPC orbita o PC", porque as affordances incluem ações que não envolvem o PC.
- **"Dormente entre batidas"** (Façade) mostra quando o gerente de drama roda: na virada de cena ou batida, não a cada turno. É barato.
- **"Causal bookkeeping" no ledger**: acrescentar `caused_by: [E…]` a cada evento aplicado (o `apply` já sabe que turno ou evento motivou o quê) permite peneirar "dívida não paga → cobrança → violência" sem o LLM reler o histórico. É coerente com "nunca dependa do histórico da conversa".
- **Sifting incremental como sensor de chegadas.** Padrões de autor em `universes/mushoku_tensei/rules/` (dados, não código), por exemplo "promessa feita → prazo vencido → credor sabe" ou "humilhação pública → NPC vingativo → plano". O engine os verifica a cada `apply` (custo por evento pequeno, como no Winnow) e devolve um aviso "padrão X em 2/3 com NPC Y". O GM usa isso como **prenúncio** e como semente de iniciativa (prospectivo, como nas story trees do Sims 2). É o mecanismo mais barato para "alguém age" com motivo rastreável.
- **O Talk of the Town já está meio implementado** no `knowledge/` por portador, com `source`. Faltam a `strength`, os `parents` (de quem veio), a saliência para decidir o que se espalha e as regras de mutação e esquecimento no tick. Mentiras gravadas como tal permitem ao GM saber a verdade sem que o NPC saiba.
- **A lição de 2026 vale para o projeto inteiro.** Simular só a vida normal dos NPCs não gera drama, e os eventos de "situação dramática" têm de existir **como tipos** na tabela de iniciativa: súplica, rivalidade, vingança de parente, revolta, dívida… E a qualidade da narração (o forte do LLM) compensa parte do material fraco, desde que o material **exista** no estado.
- O MKULTRA indica uma affordance de jogo: o PC pode **plantar crenças** (mentira, boato) no `knowledge` de NPCs, e eles agem com base nelas fora de cena. É mais um caminho para o mundo andar por conta própria.

### Gaps
- Não encontrei nada sobre **Hennepin** (Ryan e Mateas) nas buscas, e a tese só o menciona de passagem. Ficou sem descrição.
- Não li o artigo do Felt (ICIDS 2019) na íntegra, só o README. Também não li o artigo de Kreminski et al. 2022 sobre "selecionar o inesperado" (citado por Lessard 2026).
- Os números de tensão do Façade (como ela é calculada e atualizada) não estão no artigo de 2005, que remete a Mateas & Stern 2003.

## 7. Wildermyth, Kenshi e afins: o que faz o mundo parecer indiferente, mas justo

### Takeaway
As fontes primárias aqui são poucas. O Wildermyth mostra a técnica de **elenco** (eventos de autor com papéis preenchidos pelos heróis presentes, conforme a personalidade) e consequências permanentes (mutilação, envelhecimento, legado). O Kenshi aparece em entrevistas e resenhas como um mundo duro em que o designer se vê como "inimigo do jogador". Somando DF, Nemesis e RimWorld, o padrão da "indiferença justa" é este: **regras fixas e visíveis, que valem para todos, e o que atinge o jogador tem causa rastreável no mundo**.

### Cited Findings
- Wildermyth (entrevista com Nate, da Worldwalker Games, 22/06/2019):
  - Cada evento tem "alvos" que funcionam como papéis num elenco (o líder, o esquentado, o palhaço).
  - Ao chegar a um lugar, o jogo percorre a biblioteca para ver quais "peças" podem ser encenadas.
  - Elenco apertado demais faz o evento ser raro, e elenco frouxo demais apaga as diferenças de personalidade.
  - Uma marcação varia as falas conforme a personalidade e o relacionamento.

  — [Turn Based Lovers, 22/06/2019](https://turnbasedlovers.com/10-turns-interview/with-wildermyth-developer)
- Ainda no Wildermyth: não há cura mágica, então mutilações e mortes pesam. Os heróis envelhecem e se transformam. A equipe evitou estruturas de capítulo aleatórias e vilões procedurais, porque enredo procedural é muito difícil, e o foco declarado é o desenvolvimento do personagem, não o enredo. — [Turn Based Lovers, 2019](https://turnbasedlovers.com/10-turns-interview/with-wildermyth-developer); [Wikipedia, Wildermyth](https://en.wikipedia.org/wiki/Wildermyth)
- Kenshi: Chris Hunt disse se considerar o inimigo do jogador. — [Wikipedia, Kenshi](https://en.wikipedia.org/wiki/Kenshi_(video_game))
- Em entrevista, Hunt diz que jogos demais facilitam o sucesso, e que o jogador deve ser testado e falhar. — [ITC.ua (entrevista)](https://itc.ua/en/news/written-by-kenshi-too-many-games-make-a-player-successful-it-s-incredibly-boring)
- Uma resenha descreve o Kenshi como um sistema que já rodava antes do jogador chegar, sem fingir que gira em torno dele. É fonte fraca, de resenha. — [GameGeeker](https://gamegeeker.com/games/kenshi-233860/review?market=FR)
- Ligação com a seção 3: em DF, os vilões e a contra-inteligência "ganham de forma mais ou menos justa", e o julgamento dos agentes pode errar. — [DF Wiki, Intrigue](https://dwarffortresswiki.org/index.php/Intrigue); [DF Wiki, Villain](https://dwarffortresswiki.org/index.php/Villain)

### Inferences
- **Elenco à Wildermyth para as chegadas.** Cada carta do baralho de chegadas (seção 1) declara papéis (`credor`, `rival`, `necessitado`), e o engine os preenche com NPCs **já existentes** que caibam (local, objetivo, relação), o que privilegia quem tem plano em curso. Assim a chegada nunca é um NPC genérico inventado na hora. É também a regra de "nome simples" e de "encontros reais" da memória do projeto.
- A "justiça" que o jogador percebe vem de três propriedades que o projeto já tem em parte:
  1. **Simetria**: NPCs testam com a própria ficha, os dados vêm do engine e não há CD escalada.
  2. **Rastreabilidade**: a ameaça chegou porque alguém soube, e isso está no `knowledge` com `source`.
  3. **Aviso prévio**: rumor ou agenda antes do golpe (o casamento parcial do Winnow, seção 6).

  Indiferença sem rastreabilidade parece arbitrariedade. Rastreabilidade sem indiferença é o "DM bonzinho".
- A frase "o designer é inimigo do jogador" não serve como postura do GM (o limite #5 proíbe escalar pelo PC). O que serve é **não frear** o que as regras produzem, o que bate com a memória "PC overpower é efeito colateral".

### Gaps
- Não encontrei palestra GDC nem postmortem primário do Wildermyth sobre a seleção de eventos (frequência, pesos), nem entrevista primária de Chris Hunt sobre a IA de facções e o "mundo vivo" do Kenshi (patrulhas, facções em guerra). O que há sobre Kenshi é secundário.
- Não pesquisei outros "DF-likes" (Ultima Ratio Regum, Songs of Syx, Caves of Qud em modo de facções, Spore).

## 8. O que é barato o bastante para rodar a cada turno e o que fica só no tick do dia ou do mundo

### Takeaway
Nas fontes, o que roda "o tempo todo" é **contabilidade numérica simples**: a intensidade de L4D, a verificação incremental de padrões do Winnow, os contadores de população e o ciclo liga/desliga de RimWorld. O que é caro ou de longo prazo roda **em pulsos ou na virada de batida**: o gerente de drama do Façade fica dormente entre batidas, os eventos de facção do Nemesis rodam periodicamente e a história do Qud ou de DF é gerada na criação do mundo. Para um LLM com contexto curto, a divisão natural é esta: **o engine conta e sorteia a cada `apply`, e o LLM só racionaliza e narra uma ou duas linhas que o engine entrega**.

### Cited Findings
- No L4D, a intensidade é um valor por sobrevivente, atualizado por eventos de dano e proximidade e decaindo com o tempo. O Director só alterna entre população completa e mínima. É contabilidade contínua e barata. — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- No L4D, os wanderers fora da área ativa são guardados só como contagem e materializados quando a área fica ativa. É a mesma ideia de "abstrato fora de cena, concreto em cena". — [Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- O Winnow reduz o trabalho por evento porque, a cada evento, só verifica se ele inicia, avança ou invalida casamentos parciais. As consultas são rápidas porque a maior parte das variáveis já está ligada. — [Winnow 2021](https://mkremins.github.io/publications/Winnow_AIIDE2021.pdf)
- O gerente de drama do Façade fica dormente e só age quando a batida acaba ou aborta. — [Mateas & Stern 2005](https://cdn.aaai.org/AIIDE/2005/AIIDE05-016.pdf)
- No Nemesis, o processo de eventos de facção pode ser disparado periodicamente ou por eventos, e as mudanças ficam numa fila processada pelo gestor de facção. — [Google Patents US10926179B2](https://patents.google.com/patent/US10926179B2/en)
- No Qud, a história inteira (cinco sultões, cerca de 12 eventos cada) é gerada na criação do mundo e só **revelada** aos pedaços durante o jogo. — [Grinblat & Bucklew 2017](https://www.pcgworkshop.com/archive/grinblat2017subverting.pdf)
- Em DF, os vilões que não podem viajar mandam mensagens de forma "abstrata" no mesmo intervalo de tempo. A simulação fora de cena é abstraída. — [DF Wiki, Villain](https://dwarffortresswiki.org/index.php/Villain)
- Em 2026, um LLM (GPT-4) foi usado só como **narrador** de cadeias de eventos já peneiradas, não como gerador delas. — [Lessard et al., FDG 2026](https://www.pcgworkshop.com/archive/lessard2026narrative.pdf)

### Inferences
- **A cada turno (no `apply`, só engine, sem custo de contexto):**
  1. Atualizar a intensidade e a fase do diretor (seção 1).
  2. Avançar e expirar os casamentos parciais de padrões de sifting sobre os eventos novos (seção 6).
  3. Incrementar o estresse do NPC cuja decisão contrariou um traço, mais o `NPC_STATIC` (seção 4).
  4. Gravar `caused_by` no ledger (seção 6).
  5. Se a fase for `build_up` e o cooldown tiver expirado, sortear **uma** carta de chegada, com elenco de NPCs existentes (seções 1 e 7).

  A saída para o LLM é, no máximo, duas linhas ("⚡ chegada: …", "🎭 padrão X 2/3 com Y").
- **Na virada de cena ou batida (barato, um passo do papel GM):** escolher a próxima batida pela curva de tensão da sessão (Façade) e ajustar desejos e prioridades em vez de mover NPCs (Versu).
- **No tick (dia, ou a cada `npc_initiative_every_turns`):**
  1. Resolver as iniciativas vencidas pela tabela de resultados à Qud, com o tipo sorteado pelo engine e a racionalização pelo LLM.
  2. Resolver as disputas `contest` vencidas (Nemesis).
  3. Preencher vagas de hierarquia.
  4. Espalhar rumores por saliência e mutar ou esquecer crenças (Talk of the Town).
  5. Desbotar memórias de peso baixo (CK3).
  6. Aplicar o ciclo liga/desliga de ameaças e o alvo de fios ativos ("intenção de população" à RimWorld).

  **Toda resolução fora de cena precisa gerar um vetor** (lei do Player Model).
- **Só na criação da campanha ou em `/skip` longo:** gerar história de fundo à Qud (eventos sorteados e racionalizados) para NPCs e facções importantes, para dar a eles um `motif` e um passado citável.
- **Inferência central sobre o sintoma Claude contra Grok:** todos os sistemas estudados que produzem "alguém age" são **empurrados pelo sistema**, não **puxados pela boa vontade do autor ou GM**. O Director, o narrador de RimWorld, o processo de facção do Nemesis e o tick de DF disparam sem pedir licença. Hoje o engine só **lista** as pendências de iniciativa (`initiative_due` produz linhas "pending"), e a decisão de agir fica com o LLM, que tende a centrar no jogador. Fazer o engine **sortear o resultado** e **exigir no `apply`** um registro da iniciativa vencida (com vetor) transfere a responsabilidade ao sistema, e o LLM fica com a tarefa em que é forte: racionalizar e narrar.

### Gaps
- Nenhuma fonte mede o custo de contexto de LLM desses mecanismos. A divisão entre turno e tick é inferência minha, a partir de como cada sistema original agenda o próprio trabalho.
- Não achei estudos (até 10/2026) que comparem GMs com LLM e diretores push contra pull. A comparação 1 contra 7 eventos é do próprio projeto e não foi verificada aqui.
