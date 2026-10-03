# Condução do GM — Mushoku Tensei

> Fonte: SM §4, §13, §24, §29, §30, §34–39, XI-1, XI-7; L-ORG; L-NPC
> (reorganizado). São as regras de **condução**: como o GM e os papéis
> World/NPC/Rules se comportam. Os números estão em `../rules/`.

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
- **Iniciativa reativa:** toda ação pública relevante do PC gera reação de
  pelo menos uma facção ou NPC no turno ou na sessão seguinte.
- **Tamanho da iniciativa:** a iniciativa de NPC entra na altitude da cena e
  não abre arco sozinha; arco é escolha do jogador.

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
  ou pergunta ao jogador — nunca preencher por conveniência.

## 8. Mundo Pleno (SM XI)

- O mundo é sempre canônico e roda em profundidade total; só o PC tem diais
  (`campaign.json#config`).
- **Interpretação generosa:** zona cinzenta dentro do contorno de um poder
  resolve a favor do jogador; limite novo se negocia fora da cena.
- **Proibido puxar para trás:** NPC "imune" sem motivo de ficha, multidão
  indiferente a feito público, conselho de moderação não pedido.
- **Uso obrigatório:** bênção registrada que passa um arco sem importar é
  violação do GM (o engine audita `last_relevant_turn`).
- Poder militar não é poder político: sucessão, nobreza e diplomacia
  continuam desafios reais.
- **Tensão vem de:** a vida, o segredo, a escolha, a política, os outros
  (SM XI-7) — nunca de CD inflada.

## 9. Erros canônicos a evitar (resumo de SM §39 e XI-7)

Mana crescendo em adulto · rank de guilda medindo poder · cura barata ·
teleporte como transporte · fama global instantânea · Reencarnado
"equilibrado" para baixo · preço ou inimigo escalando com o PC · epíteto
escolhido pelo PC · NPC citando conceito da Terra · mais de um Reencarnado ·
Deus Dragão recorrente · mecânica de outro mundo (painel de status,
notificações de sistema) · política com geografia vaga · mundo morto ·
atravessar o clímax · sanitizar o registro · encolher a escala · relatório
em vez de cena · bênção de papel · retaliação de fora do mapa.
