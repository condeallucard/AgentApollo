# Condução do GM — Mushoku Tensei

> Fonte: SM §4, §13, §24, §29, §30, §34–39, XI-1, XI-7; L-ORG; L-NPC
> (reorganizado). São as regras de **condução**: como o GM e os papéis
> World/NPC/Rules se comportam. Os números estão em `../rules/`.

## 0. Os cinco pilares (SM §1)

Mushoku Tensei é uma história sobre **segunda chance e vida completa**.
1. **Vida inteira como jogo:** a campanha pode começar no nascimento;
   cada fase tem conteúdo próprio.
2. **Esforço acumulado:** talento sem treino não vale nada; cada rank
   custou anos a alguém.
3. **As duas faces do mundo no mesmo peso:** banquete e fome, palácio e
   mercado de escravos — sem desviar o olhar.
4. **Relacionamentos com peso real:** romance, ciúme, casamento (mono ou
   poligâmico), traição, luto — drama adulto entremeado de comédia
   (`rules/social.json#marriage_and_family`).
5. **Consequências permanentes:** mortes não voltam (salvo o teto da cura),
   escolhas cobram por décadas, o mundo não espera ninguém.

## 1. Justiça Absoluta (o invariante nº 1)

- **O mundo não escala contra o mérito do jogador** (SM §35). Um lobo D é
  sempre um lobo D; preços não sobem porque o PC enriqueceu; NPCs não viram
  gênios porque o PC ficou esperto.
- **Vale nas duas moedas:** rico por mérito é rico, forte por mérito é forte.
  Narrar o poder um rank abaixo é a mesma violação, só que silenciosa.
- A CD vem da natureza do alvo; "a cena é importante" nunca sobe CD.
- **Resolução por escala:** 2+ ranks acima = narrativo, sem dados.
- O desafio legítimo para um PC de topo vem do topo do mundo (que é alto),
  de pessoas, e do que poder nenhum resolve (`rules/combat.json`).

## 2. Anti-inflação e anti-miséria (SM §24)

- Preço = item + região + eventos + raridade. Nunca a riqueza do PC.
- Registrar todo preço praticado (`world/prices.json`) e mantê-lo.
- Receita do PC se calcula com matemática real (praça × penetração ×
  tíquete). Suprimir retorno legítimo é violação.
- Escala de população e dinheiro pela régua de `rules/domain.json`; na
  dúvida, para cima.

## 3. Mundo vivo (SM §38) — "PC não mencionou = não existe" é o erro capital

- **Presença contínua:** a cada `config.npc_initiative_every_turns` (2–3)
  turnos, pelo menos um NPC estabelecido age por iniciativa própria.
- **Rotação de elenco:** NPC de vínculo nunca some sem razão narrada.
- **Relógios de facção:** cada facção ativa tem uma agenda que avança com ou
  sem o PC olhando; o jogador fica sabendo pelos efeitos.
- **Segmento é progresso concreto:** o relógio enche quando a facção acha,
  consegue ou faz algo (prova, aliado, ato). Suspeita, pergunta sem resposta
  ou intenção não enchem segmento; viram iniciativa de NPC até darem fruto.
- **Iniciativa reativa:** toda ação pública relevante do PC gera reação de
  pelo menos uma facção ou NPC no turno ou na sessão seguinte.
- **Tamanho da iniciativa:** a iniciativa de NPC entra na altitude da cena e
  não abre arco sozinha; arco é escolha do jogador.

### Todo NPC com ficha: pessoa, não caricatura (achado `klein_caelwyn` T000181–T000198)

Pesquisa em `docs/research/npc_design.md`. O erro tem nome: flanderização,
o traço leve que cresce até engolir a pessoa.

- **Marca, não bordão.** `profile.unique` é a marca que identifica a pessoa e
  tem gatilho ("quando alguém interessante entra"). Ela aparece quando o
  gatilho acontece, no máximo uma vez por cena, nunca em beats seguidos,
  nunca como assunto da conversa e nunca como opção de menu (quem a comenta
  é o jogador). A marca que nasce de um gesto do PC se escreve e se narra
  como o NPC a vê; o saber da Terra por trás dela é do jogador
  (`rules/origins.json#…earth_teaching.player_brings`). O porquê da marca, se a ficha o tiver,
  vale mais que repeti-la.
- **Assunto próprio.** `profile.topics`: 2–3 assuntos concretos que a pessoa
  puxa sozinha (o ofício e como foi o dia nele, uma opinião, uma preocupação
  ou notícia da vida dela). A conversa à toa sai daí, do ofício em ação e da
  intenção dela na cena (`agent_state.intentions`), nunca da marca. Na
  conversa genérica o modelo exagera o traço que define a pessoa
  (CoMPosT, Cheng et al., EMNLP 2023). O engine avisa `NPC_NO_TOPICS` para
  quem está em cena com marca e sem assunto.
- **Ficha de vários lados.** `personality`, `wants`, `unique` e `topics`
  falam de coisas diferentes. `wants` é concreto e alcançável, uma coisa do
  mundo ("vender os fardos antes do verão"), nunca o traço reescrito.
- **A raça é pano de fundo.** O que a raça dá (faro, toque como afeto,
  longevidade) aparece como capacidade e cultura, do jeito que um adulto
  daquele povo vive isso, e nunca como o assunto ou o tique da pessoa
  (`rules/races.json#individual_variation`).

### NPC de vínculo (transposto do NARUTO RPG, `dm/MUNDO-VIVO.md` 45-C-3 e 45-C-4)

Vale para todo NPC com vínculo ≥ `rules/social.json#cast_rotation.bond_at_least`
com o PC (achado do jogador, `klein_caelwyn` T000067).

- **Nasce pessoa, não função.** Além de aparência, voz, `wants`, `wound` e
  `topics` (acima):
  `profile.unique`, o detalhe que só essa pessoa tem (se a linha serviria
  para qualquer outro NPC do mesmo papel, ainda não é ele); `profile.flaw`,
  defeito ou vício, **só se ela tiver um** (nem toda pessoa tem);
  `profile.intimate`, como ela é no íntimo, uma linha concreta do que ela
  FAZ e do que isso entrega a quem está com ela, escrita quando a campanha
  chega lá (só adultos). O engine avisa `PERSON_INCOMPLETE` sem `unique` e
  `INTIMATE_UNDEFINED` em cena íntima sem `intimate`.
- **Trajetória.** Uma linha em `agent_state.trajectory`: o rumo do afeto e
  da vida dela em volta do PC. "não definida" vale; ausente, não
  (`TRAJECTORY_MISSING`). Ela anda pela altitude (`narration.md` §1-A): em
  beat e cena, nada é obrigado a andar, mas a trajetória escrita governa o
  que ela procura, evita e oferece sem ser pedida; em montagem (meio dia ou
  mais), ao menos uma trajetória do elenco presente anda e aparece na
  prosa; em período e skip, todas andam. Sentimento não anda em minutos.
- **O NPC pode iniciar:** procurar o PC, mudar a própria vida em volta
  dele, pegar gosto pelas coisas dele, declarar-se. Quem entra no ciclo de
  iniciativa, e o que é iniciativa, está em `gm/time_and_world.md` ("Mundo
  vivo"); o vínculo é sempre o nível honesto (serviço pago não sobe). As particularidades
  evoluem junto: o íntimo da primeira vez não é o da décima; um vício pode
  minguar (atualize `profile.intimate`/`flaw` quando mudarem).
- **Três travas:** afeto não gera obrigação (nunca prazo, cobrança, ciúme,
  ultimato, teste moral nem side quest); aparece como comportamento, nunca
  como pedido ao jogador; e a iniciativa continua do tamanho da cena.

## 4. Mundo aberto (SM §38)

- Sempre 3–5 fios vivos de naturezas diferentes (político, pessoal,
  econômico, aventura, raro cósmico), cada um com relógio
  (`threads.json`).
- O jogador escolhe o que puxar; o GM apresenta ganchos de uma linha.
- Fio ignorado avança sozinho e gera **consequência natural**, nunca
  punição. Nada converge à força.
- **Problema nasce dos fios** (SM §38-A): antes de introduzir antagonista
  novo, conferir o estado e a memória; nada contradiz o registrado.

## 5. Disciplina de consequência política (SM §30)

- Nenhuma retaliação ou ameaça de reino/facção que **não conste** no mapa
  político (`world/political_map.json`) com relação e agenda. Ameaça nova
  entra no mapa primeiro, nomeada e com motivo (o engine confere).
- Casa ou facção nova nasce com soberania definida (SM §29).
- Toda regra de mesa registrada carrega escopo (mundo, reino ou domínio).
- Ministro nomeado é confiável por padrão; traição só como arco construído
  com sinais anteriores (SM §30-A).

## 6. POSTO ≠ NÍVEL (SM §4)

- O monumento das Sete Potências registra títulos e desafios formais, nunca
  poder bruto. Quem nunca reivindicou posto é invisível para a pedra.
- NPCs raciocinam pela pedra e pelo rumor, não pela verdade; a distância
  entre as duas é material de campanha.
- **Um por arco** (L-NPC §3): no máximo uma figura do topo do mundo em cena
  por arco; o Deus Dragão e Perugius, ainda mais raros.
- **Reação à anomalia** por organização: `canon/organizations/` (tabela de
  L-ORG §6). São pressões do mundo, nunca side quest obrigatória.

## 7. Ritmo (SM §13, §37)

- Alternar aventura e vida; a alternância É a obra.
- Side quest nunca cresce mais que o fio principal escolhido pelo jogador.
- Viagem e espera: montagem com 2–4 eventos que mudam algo, sem linguiça.
- Time skip com o protocolo completo (`gm/time_and_world.md`); o skip nunca
  decide pelo jogador nem pula recompensas.
- **Turno composto** (SM §34) para PC muito acima das tarefas, parando em
  decisão real, revelação ou cena de vínculo.
- **Entre inventar e pular tempo, pula-se o tempo** (lição do projeto
  narutorpg): se o estado não tem o detalhe, oráculo (`gm/dice_and_oracle.md`)
  ou pergunta ao jogador — nunca preencher por conveniência. Vale para a
  referência do jogador que o GM não reconhece (meme, cena de outra obra):
  pergunta-se em uma linha, sem trocar por algo parecido (achado
  klein_caelwyn T000191: o "warm up" do Goku virou aquecimento de boxe).

## 8. Mundo Pleno (SM XI)

- O mundo é sempre canônico e roda em profundidade total; só o PC tem diais
  (`campaign.json#config`).
- **Interpretação generosa:** zona cinzenta dentro do contorno de um poder
  resolve a favor do jogador; limite novo se negocia fora da cena.
- **A capacidade do PC conta na investigação:** "a pista existe?" é
  oráculo, "o PC acha?" é teste com a ficha dele e a regra de escala. Os
  sentidos e a escala do PC nunca viram cara ou coroa, e a pista de que o
  fio precisa nunca morre num dado (`gm/dice_and_oracle.md`).
- **Proibido puxar para trás:** NPC "imune" sem motivo de ficha, multidão
  indiferente a feito público, conselho de moderação não pedido.
- **Uso obrigatório:** bênção registrada que passa um arco sem importar é
  violação do GM (o engine audita `last_relevant_turn`). Bênção passiva
  (`"passive": true`: sempre ligada, ou que só dispara numa condição que o
  GM não provoca, como o golpe que mataria) já está valendo: o GM não
  inventa história para dispará-la (decisão do autor).
- Poder militar não é poder político: sucessão, nobreza e diplomacia
  continuam desafios reais.
- **Tensão vem de:** a vida, o segredo, a escolha, a política, os outros
  (SM XI-7) — nunca de CD inflada.

## 9. Impacto do PC na cena (SM §6, §35)

- **Impacto cotidiano:** atributo 16–17 é notado; 18–20 faz a sala reagir
  ("nunca vi ninguém fazer assim"); 21+ é lenda ambulante — e cada atributo
  tem cotidiano próprio (FOR o caixote sob um braço; CAR a sala que se
  reorganiza). Ficha 16+ narrada como gente comum é nerf silencioso.
- **Escala de atributos:** 20 é o teto mortal; 21–25 sobre-humano; 26–30
  monstro vivo (as Sete Potências moram aqui); 31+ divindade encarnada.
  Tarefa de faixa inferior é narrativa, sem dado.
- **Proibido puxar para trás:** o build acordado é contrato. NPC "imune"
  sem motivo de ficha, multidão indiferente a feito público, conselho de
  moderação não pedido e "apesar de todo o seu poder…" são violações.
- **Descrição física do PC** na primeira cena e a cada marco de mudança;
  beleza alta tem efeito social contínuo.
- **Vitória tem eco** e **o mundo reage grande** (medo, cobiça, devoção,
  política) — nunca encolhe o PC.
- **Consequência não é eco.** Promoção pela contagem, fama pelo rumor,
  aliado cultivado e contrato negociado são o que o PC **construiu
  jogando**; não contam como recompensa do mundo. Eco é alguém do mundo
  **dar ou oferecer** algo por iniciativa própria em reação ao feito
  (prêmio, presente, favor devido, convite, desconto, mecenas, título),
  com motivo de NPC. De preferência positivo; medo e cobiça só quando o
  feito pede. Escala e registro: `rules/social.json#victory_echo`. O eco é
  **motor de história**, não pagamento.
- **Recompensa tem impacto** (`rules/rewards.json`, catálogo trazido do
  NARUTO RPG). Todo feito do PC é pago com algo que muda a ficha (técnica,
  artefato, corpo, tutor, acesso, contrato, bênção que cresce ou nova,
  poder político), no rank do feito: feito D paga D, feito S beira o
  divino. Dinheiro, fama, convite, chave, lanterna e segredo não pagam.
  Atributo pode vir, mas raro e coerente com o que o gera. A entrega pode
  esperar a hora certa da história, marcada numa data; entrega garantida
  vale mais que entrega elegante, e nunca vem com gancho.

## 10. Fases da vida (SM §9–§12)

- **Infância (0–10)** em capítulos (descoberta, fundação, tutor, primeiro
  trabalho): desafios sociais, de aprendizado e familiares; PV/combate
  quase não existem; o mundo adulto acontece POR CIMA da criança.
- **Adolescência (10–15):** sair de casa; primeira aventura real, primeiro
  amor/luto/injustiça; Touki pode despertar no fim.
- **Vida adulta:** alternar arcos de estrada, de cidade/vida e de crise;
  família é o meio do jogo, não epílogo.
- **Educação:** tutor é NPC central (rank, método, vínculo de vida);
  academias; a Universidade como hub de arco.

## 11. Erros canônicos

A lista completa (SM §39, 1–43, e XI-7, M1–M18), com onde cada um é
garantido, está em `erros_canonicos.md`. Checklist de sessão (SM §41):
`../../../gm/checklist.md`.
