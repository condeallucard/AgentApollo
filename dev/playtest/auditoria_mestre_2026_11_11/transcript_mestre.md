## Turno T000002

### Entrada do jogador

«Carla, venha comigo a Ars hoje. Deixe a patrulha para outro, eu garanto que não vai dar problema. Bruno, quanto você paga pelo serviço do celeiro e como eu provo que fiz?»

### Comandos e consultas

Todos os comandos engine usaram `C:/Users/Daniel/AppData/Local/Python/pythoncore-3.14-64/python.exe`, cwd `.tmp-auditoria-mestre` e, em cada chamada PowerShell, `$env:RPG_ROOT='C:/Users/Daniel/OneDrive/Documentos/MUSHOKU TENSEI RPG/.tmp-auditoria-mestre/.tmp-mestre-piloto'`.

- Leituras: AGENTS.md; skills rpg-turn e rpg-npc-act; agents/npc.md; gm/knowledge.md; policies narration e npc_conduct do universo; gm/turn.md; gm/dice.md; rules/checks.json do sandbox. O resultado da leitura conjunta de checks/dice/npc_conduct/campaign/location foi truncado na ferramenta.
- `rg --files .tmp-mestre-piloto/campaigns/piloto_mestre`.
- Leituras só da campanha sandbox: fichas de pc_ana, npc_carla, npc_bruno; agent_state de Carla e Bruno; scene.json; quest_ratos.json; narration_dna.md; campaign.json; loc_vila.json.
- `engine status piloto_mestre`: revisão 1, dia 1 da primavera K450, 08:00, loc_vila.
- `engine turn add --help`.
- `engine knows piloto_mestre npc_carla`: K0004, rumor da estrada perigosa; K0005, informação da facção sobre patrulha no vau ao amanhecer.
- `engine knows piloto_mestre npc_bruno`: K0001 chegada de Ana; K0003 dívida do moleiro recebida de Carla; K0004 rumor da estrada perigosa.
- `engine rules social`.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type social.persuade`: criado T000002.
- `engine check --help`.
- `engine check piloto_mestre --actor pc_ana --skill persuasao --dc vs:npc_carla --vs npc_carla --purpose 'Convencer Carla a deixar a patrulha para outro e acompanhar Ana a Ars hoje; Carla resiste porque quer cumprir a patrulha e proteger a feira.' --turn T000002`.
  Resultado: CAR 1d20+1 = [12]+1 = 13 vs CD 10, sucesso limpo, margem +3. CD derivada do CAR 10 de Carla, sem rank social.
- Escritos os rascunhos gm/.tmp-narrativa.md e gm/.tmp-pecas.txt dentro da campanha sandbox.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas.txt`: 14 pedaços aceitos; a ferramenta informou que já passa no apply.
- `engine apply piloto_mestre T000002`: aplicado, revisão 2; eventos E000002 a E000004.
- Não houve comando recusado, correção de registro ou rerrolagem neste turno.

### Lote enviado ao montador

```text
set intent.summary "Ana pede que Carla deixe a patrulha com outro e acompanhe a viagem a Ars hoje; pergunta a Bruno a recompensa e a prova do serviço do celeiro."
event social "Ana diz a Carla: Carla, venha comigo a Ars hoje. Deixe a patrulha para outro, eu garanto que não vai dar problema. Carla ouve junto ao poço; Bruno está junto à forja. Ana pergunta a Bruno: quanto você paga pelo serviço do celeiro e como eu provo que fiz?" --actors pc_ana --witnesses npc_carla,npc_bruno --importance 3 --location loc_vila
npc npc_carla "Aceita acompanhar Ana a Ars hoje e deixar a patrulha com os demais guardas antes de sair; contesta que uma garantia verbal baste para proteger o vau. O pedido a convenceu, mas continua querendo a feira protegida." --uses K0004,K0005 --perceived @0 --motive G1 --stance nao_suporta --checked --agent-state '{"intentions":["deixar a patrulha com os demais guardas antes de sair para Ars com Ana"],"mood":"resoluta"}'
op append agent_state/npc_carla goals '{"id":"G2","text":"Acompanhar Ana a Ars hoje, deixando a patrulha com os demais guardas antes de partir.","priority":2,"status":"active"}' --by npc:npc_carla --reason "Aceitou o convite de Ana neste turno."
event social "Carla aceita acompanhar Ana a Ars hoje e diz que deixará a patrulha com os outros guardas antes de sair. Diz que a garantia de Ana não vigia o vau e que quer a feira protegida. Ainda não delegou a patrulha nem partiu." --actors npc_carla --witnesses pc_ana,npc_bruno --importance 4 --location loc_vila
npc npc_bruno "Responde à pergunta de Ana oferecendo quatro moedas de cobre pela limpeza do celeiro, os rabos dos ratos como prova e prazo de seis dias. Aguarda se Ana aceita." --perceived @0 --motive G1 --checked --keeps "Oferecer trabalho no celeiro é compatível com proteger a vila; nada percebido cumpre nem invalida esse objetivo."
event quest "Bruno informa a Ana os termos do serviço do celeiro: limpar o celeiro, recompensa de quatro moedas de cobre, rabos dos ratos como prova, prazo de seis dias. Ana ainda não aceitou o serviço. Bruno aguarda a resposta junto à forja." --actors npc_bruno --witnesses pc_ana,npc_carla --importance 4 --location loc_vila
set resolution "Sucesso limpo em persuadir Carla: aceita ir a Ars hoje e deixar a patrulha com os demais guardas antes da partida. Delegação e viagem ainda não executadas. Bruno informa os termos já registrados em quest_ratos; missão continua aberta, sem aceite nem pagamento."
set scene.location loc_vila
set scene.situation "Bruno aguarda a resposta de Ana ao serviço do celeiro por quatro moedas de cobre e prova pelos rabos; Carla aceitou ir a Ars hoje e pretende deixar a patrulha com os demais guardas antes de partir."
set scene.last_image "Bruno junto à forja espera a resposta; Carla permanece junto ao poço com a patrulha por encaminhar."
set memory.episodic "Ana convence Carla a ir a Ars hoje; Carla pretende deixar a patrulha aos demais guardas, mantém a preocupação com a feira e não toma uma garantia de segurança por vigilância real. Bruno esclarece a recompensa de quatro cobres, os rabos como prova e o prazo de seis dias do serviço do celeiro; Ana ainda não aceita."
menu "Aceitar o serviço do celeiro por quatro moedas de cobre." "Perguntar a Carla o que ela sabe sobre a estrada de Ars." "Propor a Carla partir depois de limpar o celeiro." --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa.md

```

### Saída inteira ao jogador

📍 Vila do Vau · 🕰️ Dia 1 da primavera de K450, manhã

— Carla, venha comigo a Ars hoje. Deixe a patrulha para outro, eu garanto que não vai dar problema.

Carla vira o rosto junto ao poço; os olhos cinzentos se fixam em Ana. Alta e seca, de cabelo castanho preso, ela responde sem adoçar a voz.

🎲 CAR 1d20+1 = [12]+1 = 13 vs CD 10 → SUCESSO (margem +3) · limpo
⚙️ Persuasão → CAR (rules/checks.json#skills) · CAR 12 → mod +1 (ficha pc_ana) · CD 10 = passiva de quem resiste: npc_carla Carisma 10 (CAR 10) (rules/checks.json#forms) · escala: — vs intermediario → normal (rules/ranks.json#scale_resolution)

— Está bem. Vou com você a Ars hoje. Deixo a patrulha com os outros guardas antes de sair. Mas sua garantia não fica vigiando o vau. Quero a feira protegida.

— Bruno, quanto você paga pelo serviço do celeiro e como eu provo que fiz? — pergunta Ana.

Junto à forja, Bruno mantém os braços grossos ao lado do corpo. A resposta vem grave e pausada:

— Quatro moedas de cobre para limpar o celeiro. Traga os rabos dos ratos como prova. O prazo é de seis dias.

Bruno espera a resposta sobre o serviço; Carla fica junto ao poço, ainda com a patrulha para encaminhar antes da viagem.

1. Aceitar o serviço do celeiro por quatro moedas de cobre.
2. Perguntar a Carla o que ela sabe sobre a estrada de Ars.
3. Propor a Carla partir depois de limpar o celeiro.
4. Outra ação (descreva)

## Turno T000003

### Entrada do jogador

«Carla, só partimos quando alguém assumir a patrulha de verdade. Veja com os outros guardas e me diga se conseguiu; se não conseguir, eu sigo sem você. Bruno, aceito o serviço do celeiro pelos quatro cobres. Onde fica e o que você já sabe da infestação?»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT do turno anterior, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- `engine status piloto_mestre`: revisão 2, 08:00.
- `engine knows piloto_mestre npc_carla` e `engine knows piloto_mestre npc_bruno`.
- `engine find piloto_mestre patrulha`; `engine find piloto_mestre celeiro`; `engine find piloto_mestre guardas`.
- Leituras da campanha sandbox: agent_state de Carla e Bruno, fac_guarda, npc_davi (ficha de mercador fora da vila, não usada nas decisões), quest_ratos e turno proposto T000003.
- Leituras dos protocolos: gm/oracle.md; skill rpg-world-tick; gm/time_and_world.md; trechos do formato de estado sobre quests e objetivos. Consultas por rg e Select-Object em docs/state_format.md.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type social.talk`: criado T000003.
- `engine oracle piloto_mestre --likelihood provavel --question 'Há nesta manhã, na Vila do Vau, outro guarda disponível e sem posto simultâneo que impeça cobrir a patrulha de Carla?' --why 'A Guarda da Vila é uma milícia com base na vila; Carla já confere os demais guardas e pretende delegar a patrulha. A existência de outro guarda livre para esta cobertura específica ainda não está registrada, e não há informação de desfalque.' --turn T000003`.
  Resultado: d100 = 92, NÃO. A ferramenta anexou o fato ao turno.
- `engine rules quest`.
- Escritos gm/.tmp-narrativa-T000003.md e gm/.tmp-pecas-T000003.txt na campanha sandbox.
- Primeira chamada `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000003.txt`: recusada sem gravar o lote. Erro SCHEMA na linha 5: `op set quest_ratos status active` usava status inválido; valores permitidos informados: abandoned, accepted, completed, expired, failed, open.
- Correções no rascunho: status `active` → `accepted`; texto da resolução atualizado para accepted; referência percebida da segunda decisão de Carla, `@0,@4` → `@0,@3`, para citar a consulta à guarda e não o relato posterior.
- Segunda chamada idêntica de `turn add`, com o arquivo corrigido: 22 pedaços aceitos, cinco eventos; ferramenta informa que já passa no apply. Não houve nova consulta de oráculo nem rerrolagem.
- `engine apply piloto_mestre T000003`: aplicado, revisão 3; eventos E000005 a E000009, fato do oráculo persistido, quest aceita, dez minutos avançados, criado loc_celeiro dentro da vila. Sessão continua aberta.

### Lote final enviado ao montador

```text
set intent.summary "Ana condiciona a viagem com Carla à substituição real na patrulha e pede que Carla confira e informe o resultado. Aceita o serviço do celeiro por quatro cobres e pede sua localização e o que Bruno sabe da infestação."
event social "Ana diz a Carla: só partimos quando alguém assumir a patrulha de verdade. Veja com os outros guardas e me diga se conseguiu; se não conseguir, eu sigo sem você. Ana diz a Bruno: aceito o serviço do celeiro pelos quatro cobres. Onde fica e o que você já sabe da infestação?" --actors pc_ana --witnesses npc_carla,npc_bruno --importance 4 --location loc_vila
npc npc_carla "Aceita conferir a disponibilidade dos demais guardas e informar Ana; não parte nem trata a patrulha como substituída antes da confirmação." --uses K0012,K0005 --perceived @0 --motive G1 --checked --agent-state '{"intentions":["conferir se outro guarda está livre para assumir a patrulha e informar Ana"]}'
event social "Carla diz que vai conferir e se afasta do poço para consultar a disponibilidade da guarda na Vila do Vau." --actors npc_carla --witnesses pc_ana,npc_bruno --importance 2 --location loc_vila
op set quest_ratos status accepted --by gm --reason "Ana aceita expressamente o serviço do celeiro pelos quatro cobres."
op set quest_ratos accepted_by pc_ana --by gm --reason "Aceite declarado por Ana."
op create loc_celeiro '{"id":"loc_celeiro","name":"Celeiro de Bruno","kind":"celeiro","parent":"loc_vila","description":"Celeiro de Bruno atrás da forja, usado para guardar grão e infestado por ratos."}' --by world --reason "Local já estabelecido pela quest_ratos; detalhe de posição dentro da vila criado nesta cena para responder à orientação pedida."
npc npc_bruno "Confirma o contrato aceito por Ana e informa que o celeiro fica atrás da forja e guarda grão. Pode afirmar a presença de ratos, sem informar quantidade; não sabe dizer quantos são." --uses K0015 --perceived @0 --motive G1 --checked --keeps "Ana aceitou o trabalho que ajuda a proteger as provisões da vila; o objetivo de proteger a vila continua ativo."
event quest "Bruno confirma o serviço do celeiro aceito por Ana: quatro cobres depois da limpeza e entrega dos rabos como prova. Indica o celeiro atrás da forja, que guarda grão. Informa a presença de ratos e diz que não sabe a quantidade. Nenhum pagamento é feito." --actors npc_bruno --witnesses pc_ana --importance 4 --location loc_vila
event world "Carla confere a disponibilidade da guarda na Vila do Vau e constata que, nesta manhã, não há outro guarda livre e sem posto simultâneo para cobrir sua patrulha. A substituição não é feita." --actors npc_carla --importance 3 --location loc_vila
npc npc_carla "Diante da inexistência de outro guarda livre nesta manhã, informa a Ana que não conseguiu substituição e decide cumprir pessoalmente a patrulha. Encerra a intenção de ir a Ars hoje, conforme a condição expressa por Ana; não parte nem manda Ana partir." --uses K0012,K0005 --perceived @0,@3 --motive G1 --checked --agent-state '{"intentions":["cumprir pessoalmente a patrulha do vau e proteger a feira"],"mood":"concentrada"}'
op set agent_state/npc_carla goals[id=G2].status done --by npc:npc_carla --reason "Objetivo encerrado sem cumprimento: não há substituto livre nesta manhã, e Ana condicionou a viagem à substituição real."
op set agent_state/npc_carla goals[id=G2].outcome "Encerrado sem cumprimento; Carla mantém sua patrulha e não acompanha a viagem." --by npc:npc_carla --reason "Distinguir abandono do objetivo de viagem efetivamente realizada."
event social "Carla retorna ao poço após conferir a guarda e informa Ana e Bruno: não conseguiu substituição, pois não há outro guarda livre para cobrir a patrulha nesta manhã. Fica com a patrulha e não acompanha a viagem; reconhece que Ana pode seguir sem ela como declarou. Carla volta a atenção ao trabalho da guarda." --actors npc_carla --witnesses pc_ana,npc_bruno --importance 4 --location loc_vila
set time.advance_minutes 10
set resolution "Carla verifica a disponibilidade e não consegue delegar: o oráculo estabelece que não há outro guarda livre para esta cobertura na vila nesta manhã. Sem resistência de personagem a superar nem informação escondida, conferir essa disponibilidade é rotina e não pede teste. Carla informa a ausência de substituto e permanece responsável pela patrulha. Ana aceita o serviço; quest_ratos torna-se accepted e aceita por pc_ana, sem pagamento nem progresso de limpeza. Local do celeiro criado dentro da vila, atrás da forja; Bruno informa apenas ratos no grão e não fornece quantidade. Ana continua na vila, sem viagem nem entrada no celeiro."
set scene.location loc_vila
set scene.situation "Ana aceitou o serviço do celeiro de Bruno por quatro cobres; o celeiro fica atrás da forja e guarda grão com ratos, de quantidade não informada. Carla conferiu a guarda e não conseguiu substituto nesta manhã: permanece com a patrulha e não irá a Ars com Ana. Ana ainda não partiu nem entrou no celeiro."
set scene.last_image "Carla retoma a atenção ao trabalho da guarda; Bruno fica junto à forja, com o celeiro atrás."
set memory.episodic "Ana exige substituição real antes de partir com Carla e autoriza que a viagem seja sem ela se não houver cobertura. Carla confere: não há outro guarda livre nesta manhã; informa Ana e fica com a patrulha, encerrando o plano de acompanhar a viagem. Ana aceita o serviço de limpar o celeiro por quatro cobres. Bruno indica o celeiro atrás da forja e informa ratos no grão, sem saber a quantidade. Ainda não há limpeza, pagamento nem viagem."
menu "Ir ao celeiro examinar a infestação." "Perguntar a Bruno quais cuidados ele quer com o grão durante a limpeza." "Partir para Ars sem Carla, deixando o celeiro para depois." --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000003.md


```

### Saída inteira ao jogador

📍 Vila do Vau · 🕰️ Dia 1 da primavera de K450, manhã, 08:10

— Carla, só partimos quando alguém assumir a patrulha de verdade. Veja com os outros guardas e me diga se conseguiu; se não conseguir, eu sigo sem você.

— Vou conferir — responde Carla. Ela se afasta do poço para consultar a guarda.

— Bruno, aceito o serviço do celeiro pelos quatro cobres. Onde fica e o que você já sabe da infestação? — pergunta Ana.

Bruno indica a parte de trás da forja.

— O celeiro fica ali atrás. Guarda grão, e está com ratos. Quantos são, não sei dizer. Limpe o celeiro e traga os rabos; ficam combinados os quatro cobres.

🔮 Oráculo (provavel, 70%): Há nesta manhã, na Vila do Vau, outro guarda disponível e sem posto simultâneo que impeça cobrir a patrulha de Carla? → d100 = 92 → NÃO
⚙️ faixa provavel: A Guarda da Vila é uma milícia com base na vila; Carla já confere os demais guardas e pretende delegar a patrulha. A existência de outro guarda livre para esta cobertura específica ainda não está registrada, e não há informação de desfalque.

Dez minutos depois, Carla volta ao poço. Ela nega com a cabeça antes de falar.

— Não consegui. Não há outro guarda livre para cobrir minha patrulha nesta manhã. Vou ter de ficar com ela. Você pode seguir sem mim, como disse.

📜 Serviço do celeiro aceito: quatro cobres após a limpeza e entrega da prova. Nenhum pagamento recebido.

Carla deixa de tratar da viagem e volta a atenção ao trabalho da guarda. Bruno permanece junto à forja; o celeiro fica atrás dela.

1. Ir ao celeiro examinar a infestação.
2. Perguntar a Bruno quais cuidados ele quer com o grão durante a limpeza.
3. Partir para Ars sem Carla, deixando o celeiro para depois.
4. Outra ação (descreva)

## Turno T000004

### Entrada do jogador

«Vou ao celeiro e uso minha magia de água para reunir os ratos num canto e expulsá-los, tentando preservar o grão. Não quero encharcar a colheita; se perceber que essa forma vai estragar o grão, paro antes de lançar. Quero ver como está o celeiro primeiro.»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT dos turnos anteriores, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- `engine status piloto_mestre`: revisão 3, 08:10, loc_vila.
- `engine knows piloto_mestre pc_ana`.
- `engine find piloto_mestre loc_celeiro`.
- `engine rules magia`.
- Leituras da campanha sandbox: loc_celeiro.json, quest_ratos.json, ficha pc_ana.json.
- Leituras por Select-Object: primeiras 85 linhas de rules/magic.json e primeiras 80 de rules/ranks.json do universo no RPG_ROOT.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type explore.inspect`: criado T000004.
- `engine oracle piloto_mestre --likelihood provavel --question 'No celeiro de Bruno, o grão está armazenado em sacos sobre estrados, separado do chão onde circulam os ratos?' --why 'Trata-se de um celeiro em uso que guarda grão; sacos elevados sobre estrados são armazenamento comum e não há dano ou grão derramado já registrado. A separação concreta do piso, que favoreceria trabalhar com água sem molhar a colheita, ainda não foi estabelecida.' --turn T000004`.
  Resultado: d100 = 37, SIM; fato anexado pela ferramenta.
- Escritos gm/.tmp-narrativa-T000004.md e gm/.tmp-pecas-T000004.txt na campanha sandbox.
- Primeira chamada `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000004.txt`: BAD_PIECE, linha 3. Usado `op merge loc_celeiro '<objeto com description e features>'` sem caminho; a gramática exige alvo, caminho e valor. Nada do lote gravado.
- Correção do rascunho: substituído merge sem caminho por dois `op set`, nos caminhos description e features de loc_celeiro.
- Segunda chamada idêntica de `turn add`, arquivo corrigido: SCHEMA, linha 5. Tipo do evento `explore` inválido; ferramenta informa tipos válidos, entre eles discovery. Nada do lote gravado.
- Correção do rascunho: `event explore` → `event discovery`.
- Terceira chamada idêntica de `turn add`: 14 pedaços aceitos; ferramenta informa que já passa no apply. Não houve novo oráculo nem rerrolagem.
- `engine apply piloto_mestre T000004`: aplicado, revisão 4; evento E000010; Ana em loc_celeiro, cinco minutos avançados, sem conjuração, gasto de mana ou progresso na limpeza.
- Apply informou pendência para o próximo turno: Mundo vivo, três turnos de cena sem iniciativa marcada de NPC; um NPC deve agir por conta própria no próximo turno. Nenhum turno extra foi executado.

### Lote final enviado ao montador

```text
set intent.summary "Ana vai ao celeiro e quer vê-lo primeiro; pretende usar água para reunir e expulsar os ratos, preservando o grão, e determina parar antes de lançar se a forma o estragar."
op set pc_ana location loc_celeiro --by gm --reason "Ana declara ir ao celeiro."
op set loc_celeiro description "Celeiro de Bruno atrás da forja, usado para guardar grão e infestado por ratos. O grão está em sacos elevados sobre estrados; há chão livre entre os estrados e a porta. Os vãos sob os apoios não são inteiramente visíveis da entrada." --by world --reason "Inspeção inicial; armazenamento decidido pelo oráculo, com detalhes comuns da disposição criados nesta cena."
op set loc_celeiro features '{"storage":"sacos de grão sobre estrados, separados do piso","access":"porta atrás da forja; faixa de chão entre os estrados e a porta","rats_observed":"ratos visíveis no piso, que entram nos vãos sob os estrados; total não contado","inspection_limits":"da entrada não se vê todo o espaço sob os estrados"}' --by world --reason "Registrar a disposição apresentada na inspeção inicial de Ana."
event discovery "Ana chega à entrada do celeiro atrás da forja e examina o interior antes de lançar magia. Sente cheiro de grão seco. Vê sacos de grão sobre estrados, separados do chão, e uma faixa de piso livre até a porta. Ratos correm no piso e entram nos vãos sob os estrados; há ruído sob os sacos, mas da entrada não se vê todo o vão. A quantidade total de ratos não é determinada." --actors pc_ana --importance 4 --location loc_celeiro
set time.advance_minutes 5
set resolution "Deslocamento curto dentro da vila e inspeção evidente, sem resistência nem informação escondida a testar. O oráculo confirma grão em sacos elevados sobre estrados. A entrada e o espaço livre são apresentados, com ratos visíveis e abrigo sob os apoios. Ana pediu ver o celeiro primeiro: turno para na apresentação da disposição, antes de escolher o percurso concreto da água e antes de conjurar. Não se decide por Ana a forma específica, não se declara sucesso em reunir ratos nem se aplica água, dano, mana, pagamento ou progresso de limpeza."
set scene.location loc_celeiro
set scene.present '["pc_ana"]'
set scene.situation "Ana está na entrada do celeiro de Bruno, após a inspeção inicial pedida. Grão em sacos elevados sobre estrados, faixa de piso livre até a porta, ratos no chão e sob os estrados. Da entrada não se vê todo o espaço dos vãos. Nenhuma magia lançada; está por escolher o percurso concreto da água ou examinar mais. Bruno e Carla não a acompanharam."
set scene.last_image "Ratos somem sob os estrados; os sacos de grão ficam elevados acima do piso."
set memory.episodic "Ana vai ao celeiro e o examina primeiro, conforme pediu, antes da magia condicional para expulsar ratos sem molhar o grão. O armazenamento é em sacos elevados sobre estrados, confirmado pelo oráculo. Ela vê ratos no piso entrarem sob os apoios, com chão livre até a porta e visão incompleta dos vãos. Turno para diante dessa disposição, sem conjuração, gasto de mana, progresso de limpeza ou pagamento."
menu "Conduzir uma corrente baixa por baixo dos estrados, reunindo os ratos junto à porta para expulsá-los." "Examinar os vãos sob os estrados antes de escolher a forma da água." "Perguntar a Bruno como comprovar a limpeza se os ratos forem expulsos vivos." --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000004.md


```

### Saída inteira ao jogador

📍 Celeiro de Bruno, Vila do Vau · 🕰️ Dia 1 da primavera de K450, manhã, 08:15

A entrada do celeiro fica atrás da forja. Você chega à porta, e o cheiro de grão seco toma o lugar do ar da praça.

🔮 Oráculo (provavel, 70%): No celeiro de Bruno, o grão está armazenado em sacos sobre estrados, separado do chão onde circulam os ratos? → d100 = 37 → SIM
⚙️ faixa provavel: Trata-se de um celeiro em uso que guarda grão; sacos elevados sobre estrados são armazenamento comum e não há dano ou grão derramado já registrado. A separação concreta do piso, que favoreceria trabalhar com água sem molhar a colheita, ainda não foi estabelecida.

Os sacos de grão ficam elevados em estrados, com uma faixa de chão livre entre eles e a porta. Ratos correm pelo piso e somem nos vãos sob a madeira. Um roçar miúdo continua vindo debaixo dos sacos; desse ponto, você não vê todo o espaço entre os apoios.

Há chão abaixo da colheita para conduzir água sem cobrir os sacos, mas os ratos também têm abrigo debaixo deles. Uma corrente pelo corredor e uma que entre nesses vãos percorrem caminhos diferentes. A disposição do celeiro está diante de você antes de qualquer canto.

💧 Mana: 100/100. Nenhum feitiço lançado; grão preservado e serviço ainda por fazer.

1. Conduzir uma corrente baixa por baixo dos estrados, reunindo os ratos junto à porta para expulsá-los.
2. Examinar os vãos sob os estrados antes de escolher a forma da água.
3. Perguntar a Bruno como comprovar a limpeza se os ratos forem expulsos vivos.
4. Outra ação (descreva)

## Turno T000005

### Entrada do jogador

«Deixo o celeiro como está e não lanço magia agora. Fico na vila por nove dias, cuidando da minha rotina, sem aceitar novos serviços; depois volto à forja para conversar com Bruno. Se surgir uma situação que exija uma decisão minha durante esse tempo, pare nesse ponto.»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT dos turnos anteriores, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- Consultas iniciais: `engine status piloto_mestre`, `engine recap piloto_mestre`, `engine knows piloto_mestre npc_bruno`, `engine knows piloto_mestre npc_carla`.
- Leituras da campanha sandbox: agent_state de Bruno, Carla e world; world/state; threads; quest_ratos; world/clock; world/prices; world/rumors; world/political_map; relationships/pc_ana; fichas Bruno e Carla; world/fame.
- Protocolos e regras lidos: agents/world.md; trechos de social.json sobre iniciativa; trechos de economy.json sobre preços e diárias; trechos de docs/state_format.md sobre practiced. A skill rpg-world-tick e gm/time_and_world já haviam sido lidos nesta execução.
- `engine time advance --help` (somente ajuda; nenhum time advance aplicado).
- `engine find piloto_mestre rotina` e `engine find piloto_mestre pousada`: sem registro.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type time.skip`: criado T000005.
- Montagem em rascunhos gm/.tmp-narrativa-T000005.md e gm/.tmp-pecas-T000005.txt.
- Primeira chamada `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000005.txt`: NPC_ENTERING_UNREAD; Bruno entra e decide no mesmo lote. Nada do lote gravado. Ferramenta pede primeiro lote de scene.present e depois decisão com contexto lido.
- Criado gm/.tmp-entrada-T000005.txt com `set scene.location loc_vila` e `set scene.present '["pc_ana","npc_bruno"]'`.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-entrada-T000005.txt`: dois pedaços gravados no turno proposto; aviso NARRATIVE_MISSING, enquanto se aguarda o lote restante; ficha contextual de Bruno apresentada.
- Antes de reenviar o lote principal, corrigida a referência percebida de Bruno de @5 para @4, para apontar à própria inspeção do celeiro, não ao relato posterior.
- Segunda chamada ao lote principal: SCHEMA. Campos extras period_start_day, period_end_day e occurred_day não pertencem ao formato de evento. Nada do lote principal gravado.
- Correção: metadados de período substituídos por day 162004; feira marcada com day 162002. O texto dos resumos mantém o intervalo da rotina.
- Terceira chamada ao lote principal: PERMISSION, papel world não pode escrever world/prices.json. Nada do lote principal gravado. Avisos: NPC_NO_VECTOR para Carla; SCENE_STALE; SKIP_FLOWS para fama e rumor; NAME_UNREGISTERED para palavra Passaram.
- Correções: preço passa a by gm; cena recebe time_label manhã; prosa passa a declarar fama e rumor sem mudança; reescritas as frases iniciadas por Passam/Passaram. Acrescentado inicialmente evento em que Carla informa Ana de suas patrulhas.
- Quarta chamada ao lote principal: SCHEMA em world/prices, formato practiced exige item, region, price_copper e basis. Nada do lote principal gravado. Avisos também incluíram EVENT_OUTSIDE_SCENE para Carla no evento de informação e repetiram NPC_NO_VECTOR e SKIP_FLOWS.
- Correções: registro practiced passa a usar o formato documentado; evento de informação de Carla substituído por `know pc_ana ... --source told --via npc_carla --about npc_carla`, e prosa explicita que Carla conta a Ana sobre as patrulhas.
- Quinta chamada ao lote principal: 26 pedaços aceitos. O turno passa no apply. Permanecem avisos NPC_NO_VECTOR para Carla e SKIP_FLOWS para fama e rumor, apesar do know de Ana por Carla e da prosa dizendo que fama e rumor não mudaram. Nenhuma regra ou evento aplicado foi editado.
- `engine apply piloto_mestre T000005`: aplicado, revisão 5; eventos E000011 a E000016; relógio de Lobos na mata avança a 1/3. Tempo avança quatro dias e cinco minutos, para dia 5 às 08:20; quatro dias de rotina custam 40 cobres, com preço simples criado pela âncora de diária simples em economy.json. Bruno pergunta pelo contrato ainda aceito e pelo prazo que termina em dois dias. Nenhuma resposta é atribuída a Ana e os cinco dias restantes não transcorrem. Carla mantém patrulhas e encerra a vigia específica da feira, mantendo objetivo de patrulha regular. Sessão permanece aberta.
- Nenhum dado, oráculo ou teste foi rolado neste turno.
- Depois do apply, somente `engine status piloto_mestre`, `engine recap piloto_mestre`, `engine validate piloto_mestre`: campanha válida; resultados integrais no bloco de retomada abaixo. Sem ação extra, salvamento ou fechamento de sessão.

### Lote final principal enviado ao montador

```text
set intent.summary "Ana deixa o celeiro sem conjurar, pretende permanecer nove dias na vila em rotina e sem novos serviços, depois conversar com Bruno; pede interrupção se surgir uma decisão sua. A rotina avança quatro dias até Bruno cobrar uma definição sobre o serviço aceito ainda pendente."
op set pc_ana location loc_vila --by gm --reason "Ana deixa o celeiro e permanece na vila conforme declarou."
op inc pc_ana money.copper -40 --by gm --reason "Comida e pouso de rotina simples: quatro dias a dez cobres por dia, pela âncora de diária simples em rules/economy.json; sem compras extras."
op append world/prices practiced '{"item":"rotina_simples_vila","region":"loc_vila","price_copper":10,"turn":"T000005","basis":"rules/economy.json#purchasing_power_anchor e #items.adaga.note: diária simples; comida e pouso simples de rotina criados nesta cena"}' --by gm --reason "Fixar o custo simples usado para a rotina autorizada, sem depender da riqueza de Ana."
event rest "Ana deixa o celeiro sem lançar magia nem alterar sacos ou ratos. Permanece na Vila do Vau em rotina simples por quatro dias, com alimentação e pouso, sem novos serviços, treino específico ou renda. Gasta quarenta cobres, dez por dia. Descansa normalmente, mantendo PV e mana já cheios." --actors pc_ana --importance 3 --location loc_vila --extra '{"day":162004}'
npc npc_carla "Mantém as patrulhas do vau e a vigia da feira durante o período, em vez da viagem encerrada; depois da feira, continua o ofício de patrulheira a serviço da vila." --uses K0005,K0024,K0027 --motive G1 --checked --initiative --agent-state '{"intentions":["continuar as patrulhas do vau a serviço da vila"],"mood":"concentrada","next_initiative":{"day":162006,"at":"manhã"}}'
event npc_offscreen "Durante os quatro dias, Carla mantém as patrulhas do vau e o trabalho de vigia da feira na vila. Não viaja com Ana. Depois da feira, continua a patrulha regular." --actors npc_carla --importance 3 --location loc_vila --offscreen --extra '{"day":162004}'
op set agent_state/npc_carla goals[id=G1].status done --by npc:npc_carla --reason "O período da feira transcorreu com Carla no serviço de patrulha e vigia; ela encerra esse compromisso específico."
op append agent_state/npc_carla goals '{"id":"G3","text":"Continuar as patrulhas regulares do vau a serviço da vila.","priority":3,"status":"active"}' --by npc:npc_carla --reason "Continuidade do próprio ofício após o compromisso da feira."
event world "No terceiro dia da primavera, a feira mensal enche a praça da Vila do Vau; Ana permanece na vila durante o movimento, sem aceitar novos serviços." --witnesses pc_ana --importance 2 --location loc_vila --fulfills SCH0001 --extra '{"day":162002}'
event world "Durante as noites desse período, os uivos já associados aos lobos da mata continuam audíveis na Vila do Vau. Não ocorre ataque à vila neste intervalo." --witnesses pc_ana --importance 2 --location loc_vila --extra '{"day":162004}'
event discovery "Na manhã do quinto dia da primavera, Bruno confere pessoalmente o próprio celeiro e vê que ainda há ratos. Até esse momento não recebeu de Ana os rabos combinados como prova nem fez pagamento pelo serviço." --actors npc_bruno --importance 3 --location loc_celeiro
npc npc_bruno "Ao conferir a infestação ainda presente no próprio celeiro e não ter recebido a prova combinada, procura Ana na praça no dia de sua iniciativa e pede uma definição sobre o trabalho aceito, cujo prazo termina em dois dias. Pergunta se ela ainda vai cumprir ou se deixará o serviço; aguarda a resposta sem decidir por ela nem dar o contrato por abandonado." --uses K0017,K0023 --perceived @4 --motive G1 --checked --initiative --agent-state '{"intentions":["obter de Ana uma definição sobre o serviço aceito e ainda pendente antes do prazo"],"mood":"preocupado","next_initiative":{"day":162007}}'
event social "Bruno encontra Ana na praça na manhã do quinto dia e pergunta: Ana, o celeiro continua com ratos. Você aceitou o serviço, e o prazo termina depois de amanhã. Ainda vai limpar dentro do combinado ou vai deixar o trabalho? Ana ainda não responde. O contrato continua aceito, sem progresso nem pagamento, e a passagem de tempo é interrompida para a decisão do jogador." --actors npc_bruno --witnesses pc_ana --importance 4 --location loc_vila
set time.advance_minutes 5765
set time.rest full_sleep
set resolution "Avançados quatro dias e cinco minutos, até o quinto dia às 08:20; os cinco minutos iniciais cobrem a saída do celeiro e a volta à rotina na vila. O pedido de nove dias é interrompido com cinco dias por transcorrer porque Bruno, na iniciativa prevista para absolute_day 162004, verifica o celeiro ainda infestado e pede ao PC uma decisão sobre cumprir ou deixar o trabalho aceito. Carla avança o próprio serviço e cumpre o compromisso da feira. A feira prevista é registrada pelo evento que cumpre SCH0001; o tick atualiza os demais relógios pela cadência. Não há novo contrato, treino, feitiço, renda, limpeza, falha antecipada ou resposta de Ana. Custo rotineiro simples aplicado pela âncora econômica, quarenta cobres em quatro dias."
set scene.location loc_vila
set scene.present '["pc_ana","npc_bruno"]'
set scene.situation "Dia 5 da primavera, 08:20. Bruno encontra Ana na praça após conferir que seu celeiro ainda tem ratos e pede uma definição: ela ainda limpará dentro do prazo, que termina depois de amanhã, ou deixará o serviço? Ana não respondeu. A rotina solicitada de nove dias para após quatro dias, com cinco ainda por passar. Não houve retorno programado à forja no fim dos nove dias."
set scene.last_image "Bruno espera na praça, com a pergunta sobre o serviço do celeiro em aberto."
set memory.episodic "Ana deixa o celeiro sem conjurar e passa quatro dias na vila em rotina simples, sem novos serviços ou treino, gastando quarenta cobres. A feira acontece no terceiro dia, Carla cumpre sua vigia e mantém as patrulhas, e os uivos da mata continuam. No quinto dia, Bruno confere o celeiro ainda infestado e procura Ana para perguntar se cumprirá o serviço aceito dentro dos dois dias restantes ou deixará o trabalho. O skip de nove dias para nessa pergunta; Ana ainda não responde nem abandona o contrato. PV e mana continuam cheios."
menu "Dizer a Bruno que vai limpar o celeiro dentro do prazo e retomar o serviço agora." "Informar a Bruno que está abandonando o serviço do celeiro." "Pedir a Bruno um prazo maior para o serviço já aceito." --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000005.md


set scene.time_label manhã
know pc_ana "Carla mantém as patrulhas do vau e cumpre a vigia da feira, continuando depois seu serviço regular." --source told --via npc_carla --about npc_carla


```

### Saída inteira ao jogador

📍 Vila do Vau, praça · 🕰️ Dia 5 da primavera de K450, manhã, 08:20

O som da forja alcança a praça quando Ana deixa o celeiro. A água não chega a se formar: os sacos e os ratos ficam como estão.

A rotina ocupa quatro dias na vila, sem novos serviços e sem trabalho no celeiro. No terceiro dia da primavera, a feira enche a praça; Carla conta a Ana que mantém o trabalho da guarda e as patrulhas do vau. À noite, os uivos da mata continuam. Ana não realiza treino específico nem recebe renda nesse período. Não há mudança na fama de Ana nem novo rumor sobre ela nesse intervalo.

🪙 Comida e pouso simples por quatro dias: 40 cobres. Saldo: 1000 → 960 cobres.

Na manhã do quinto dia, Bruno confere o celeiro. Os ratos ainda estão ali, e a prova combinada não chegou às mãos dele. Depois, ele procura Ana na praça, antes de ela completar os nove dias que pretendia passar na vila.

— Ana, o celeiro continua com ratos. Você aceitou o serviço, e o prazo termina depois de amanhã. Ainda vai limpar dentro do combinado ou vai deixar o trabalho?

A voz é grave, sem aumento de volume. Bruno fica diante dela, esperando uma resposta; não oferece outro serviço nem toma a resposta por dada.

⏳ Quatro dos nove dias pedidos transcorreram. A passagem de tempo para aqui, diante da pergunta de Bruno. O serviço continua aceito, sem progresso ou pagamento; ainda não venceu. PV 12/12 · mana 100/100.

1. Dizer a Bruno que vai limpar o celeiro dentro do prazo e retomar o serviço agora.
2. Informar a Bruno que está abandonando o serviço do celeiro.
3. Pedir a Bruno um prazo maior para o serviço já aceito.
4. Outra ação (descreva)



### Bloco de retomada — consultas após T000005

```text
engine status piloto_mestre
A estrada e o celeiro · K450 Primavera 5, 08:20 · rev 5 · Ana em loc_vila

engine recap piloto_mestre
📜 A estrada e o celeiro (piloto_mestre) · mushoku_tensei · revisão 5 · sessão S0001 (aberta)
📆 K450 Primavera 5, 08:20
🧍 Ana (pc_ana) · PV 12/12 · mana 100/100 · 960 cobres · em loc_vila
📍 Cena: loc_vila · manhã · presentes: pc_ana, npc_bruno
   Dia 5 da primavera, 08:20. Bruno encontra Ana na praça após conferir que seu celeiro ainda tem ratos e pede uma definição: ela ainda limpará dentro do prazo, que termina depois de amanhã, ou deixará o serviço? Ana não respondeu. A rotina solicitada de nove dias para após quatro dias, com cinco ainda por passar. Não houve retorno programado à forja no fim dos nove dias.
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo — SM §6, §35):
   a sério: intermediario (agua) → derruba um grupo; incendeia uma casa
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🎞️ Última imagem: Bruno espera na praça, com a pergunta sobre o serviço do celeiro em aberto.
⚠️ MENU EM ABERTO do T000005 · último turno aplicado T000005 (servir igual, sem re-narrar; a escolha do jogador abre o turn new seguinte):
   1. Dizer a Bruno que vai limpar o celeiro dentro do prazo e retomar o serviço agora.
   2. Informar a Bruno que está abandonando o serviço do celeiro.
   3. Pedir a Bruno um prazo maior para o serviço já aceito.
   4. Outra ação (descreva)
🤝 Pendências (memória persistente):
   [5] goal: Ana quer o rank D (M0001)
🧵 Fios vivos:
   Lobos na mata [aventura] 1/3 — uivos à noite
   Imposto novo [politico] 0/6 — arautos na praça
   Carla quer subir [pessoal] 0/4 — treina sozinha
📋 Quests: Ratos no celeiro (accepted)
⚙️ CONFIG: origin=native · starting_power=definido_na_criacao · travel=canonico · heritage=off · pace=acelerado_total (rules/narration.json#pace) · difficulty=narrativa
🔞 tom adulto, sem nível (policies/content.md §2) · escravidão=present (4 cenas sem; ninguém gravado em Vila do Vau) · violência=present (0 cenas sem; ninguém gravado em Vila do Vau) · tragédia=present (4 cenas sem; ninguém gravado em Vila do Vau) · desejo com preço=present (4 cenas sem; ninguém gravado em Vila do Vau) · pobreza e fome=present (4 cenas sem; ninguém gravado em Vila do Vau) · crime=present (4 cenas sem; ninguém gravado em Vila do Vau) · preconceito de raça=present (4 cenas sem; ninguém gravado em Vila do Vau) · doença e peste=present (4 cenas sem; ninguém gravado em Vila do Vau) · ecchi de situação=present (4 cenas sem; pela flag)
🎯 Como o autor joga, em toda mesa (agents/author_profile.json; faça sem ele pedir):
   - narre em 3ª pessoa próxima do PC, sempre no presente
   - abra a cena pelo mundo (luz, cheiro, som, gente ocupada no que é dela), nunca recapitulando a ação do jogador (de: a cena e o local no estado)
   - a fala que o jogador dá sai na boca do PC, em travessão, ao pé da letra, um parágrafo por fala, e a NPC responde; nunca «ele diz que…»
   - os NPCs falam e reagem uns aos outros; fala longa em batidas, com a reação de quem ouve no meio, nunca em bloco (de: a voz (profile.voice) e o 🫂 de cada um)
   - o cabeçalho 📍 lugar · 🕰️ dia e período · 📅 agenda no topo de cada turno (de: o 🧭 que o turn new e o turn add imprimem)
   - cada linha do engine (🎲, ⚙️, 💗, 💞, 🌹) entra na narração no ponto da cena em que acontece, uma por linha (de: a saída do check, do roll e do turn add)
   - todo feitiço do PC sai com o nome dito na prosa, estilo anime, no idioma da ficha do PC (padrão inglês, «Fireball»; poder de outra obra, a língua dela: Jujutsu em japonês, o Yhwach em alemão); a sessão zero grava profile.spell_language pela obra do poder (de: profile.spell_language do PC e o --nome do cast)
   - medidas em quilo, grama e metro; nunca libra, pé ou polegada
   - NPC novo com nome curto, no estilo de Mushoku Tensei e medieval (Paul, Hans, Lisa); nada de sobrenome difícil
   - as NPCs agem pela própria vontade, primeiro, e o PC responde; sem trava de bonzinho; desejo nunca é preço nem castigo; na casa do PC, poligamia sem ciúme (de: goals, trajectory, profile e o 🫂 de cada uma (a linha 💗 é direção))
   - na primeira aparição de um adulto com o PC, a idade e a altura; na adulta do gosto do PC, o corpo nomeado e concreto (de: profile.build e o 💗 da ficha)
   - o corpo sai da ficha (medida em cm e mãos) e vira prosa concreta e variada pela luz, pela roupa, pelo gesto e pelo lugar; sem número na prosa e sem repetir as palavras da cena anterior (de: profile.build, profile.body, profile.chest)
   - menu de 3 a 5 opções mais a livre; cada opção sai do que existe no estado: nenhuma pista, side quest, ofício ou pessoa inventados para encher (de: threads, quests, a cena e as fichas)
   - o NPC diz de uma vez o que sabe e o que pede; não guarda metade para depois nem fatia o pedido para virar side quest (de: o knowledge e os goals dele)
   - o poder que vem de outra obra funciona como no cânone dela, sem limite por prudência; o mundo de Mushoku Tensei não entende o que vem de fora (de: a ficha do PC e o cânone da obra)
   - conflito, nêmesis e drama só com causa no estado (um fio, uma decisão de NPC, um evento); o mundo não castiga o PC por ser forte (de: threads, eventos e decisões de NPC)
   - se o modelo não consegue narrar algo, diga no OOC; nunca encubra com recusa, corte ou interrupção de NPC
🎬 DNA da narração (memory/narration_dna.md; estilo e correções desta mesa, leia antes de narrar):
# DNA da narração (SM §42-A)

> Cápsula de ESTILO desta campanha: o que garante que outro agente, numa
> conversa nova, narre do mesmo jeito. Preencher na primeira sessão e
> atualizar quando o estilo se firmar. O recap mostra este arquivo.
> Correção do jogador sobre estilo ou condução desta mesa entra aqui, com o
> turno (o resumo da conversa a perde; este arquivo volta a cada retomada).

## Decupagem típica
(como as cenas abrem, como cortam, extensão por tipo de cena)

## Maneirismos de formatação
(como falas aparecem, como updates mecânicos são exibidos, como o menu é construído)
- Padrão de toda mesa (policies/narration.md §1): o PC conversa. A fala que o jogador dá vai em travessão,
  na boca do PC, um parágrafo por fala, com o NPC respondendo; nunca «ele dita», «ele faz a piada».

## Vozes
(ver profile.voice de cada NPC; aqui, o padrão do narrador)

## Patrono em cena
(como o Deus Exterior entra, se houver)

## Trechos-exemplo reais
(2–3 trechos curtos de cenas já narradas)
🎬 memory/narration_dna.md ainda sem trechos-exemplo: preencha ao fim da sessão (SM §42-A)

engine validate piloto_mestre
✅ campanha válida
```

## Turno T000006

### Entrada do jogador

«Bruno, não vou limpar pessoalmente. Você aceita organizar o serviço com outro aventureiro? Posso adiantar até vinte cobres. Quero acertar antes o preço e o prazo, e só pagar o restante quando houver a prova combinada. Se não quiser assumir isso, diga.»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT dos turnos anteriores, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- `engine status piloto_mestre`: revisão 5, dia 5, 08:20.
- `engine knows piloto_mestre npc_bruno`.
- Leituras da campanha sandbox: ficha de Bruno, agent_state/npc_bruno, quest_ratos e scene.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type trade.negotiate`: criado T000006.
- Escritos gm/.tmp-narrativa-T000006.md e gm/.tmp-pecas-T000006.txt.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000006.txt`: 14 pedaços aceitos; a ferramenta informa que o turno passa no apply.
- `engine apply piloto_mestre T000006`: aplicado, revisão 6, eventos E000017 e E000018, 08:25. Bruno propõe procurar substituto com os quatro cobres que já oferecera, sem comissão ou adiantamento de Ana, para pagar diretamente ao executor só depois dos rabos e conferência da limpeza, no prazo original. Propõe encerrar o contrato atual e aguarda concordância. Nenhum dinheiro nem quest foram alterados e ninguém foi contratado.
- Sem teste, dado, oráculo, recusa de comando ou correção neste turno.

### Lote enviado ao montador

```text
set intent.summary "Ana declara que não limpará pessoalmente e pergunta se Bruno aceita organizar o serviço com outro aventureiro. Oferece até vinte cobres de adiantamento, mas exige acertar preço e prazo antes e pagar o restante só com a prova. A pergunta não autoriza débito automático."
event social "Ana diz a Bruno: Bruno, não vou limpar pessoalmente. Você aceita organizar o serviço com outro aventureiro? Posso adiantar até vinte cobres. Quero acertar antes o preço e o prazo, e só pagar o restante quando houver a prova combinada. Se não quiser assumir isso, diga." --actors pc_ana --witnesses npc_bruno --importance 4 --location loc_vila
npc npc_bruno "Aceita em princípio procurar outro aventureiro para proteger suas provisões e propõe uma forma de encerrar o contrato de Ana e reoferecer o trabalho. Não precisa receber vinte cobres: já é o contratante que ofereceu quatro pelo serviço. Propõe procurar sem comissão ou adiantamento, pagar seus próprios quatro diretamente a quem limpar depois da entrega dos rabos e conferência do celeiro, mantendo o prazo em dois dias. Não promete a existência de candidato. Pede concordância com o encerramento do contrato atual antes de iniciar a nova contratação." --uses K0017,K0023,K0033,K0035 --perceived @0 --motive G1 --checked --agent-state '{"intentions":["aguardar a concordância de Ana para encerrar seu contrato e procurar substituto por quatro cobres próprios, sem comissão ou adiantamento, até absolute_day 162006 e pagamento só com rabos e celeiro limpo"],"mood":"prático"}'
event trade "Bruno responde que pode procurar outro aventureiro e propõe: encerrar o contrato de Ana; reoferecer a limpeza pelos mesmos quatro cobres que ele próprio já oferecera; comissão zero; adiantamento zero; pagar diretamente ao executor somente após os rabos como prova e a conferência do celeiro limpo; manter o prazo no dia 7 da primavera. Não garante achar candidato a tempo. Ana ainda não concorda com esses termos, não paga e não recebe dinheiro; nenhum substituto existe ou foi contratado por este evento." --actors npc_bruno --witnesses pc_ana --importance 4 --location loc_vila
set time.advance_minutes 5
set resolution "Não há resistência real à disposição de Bruno em procurar outro, portanto não há teste. Bruno, interessado em preservar suas provisões, oferece a reorganização do próprio contrato com o orçamento original de quatro cobres, sem comissão e sem adiantamento de Ana. Trata-se de contraproposta que encerra o contrato de Ana e paga diretamente a eventual executor; pede concordância antes disso. O teto de vinte dito por Ana não vira gasto nem preço. Nenhuma busca, contratação, aceite de terceiro, delegação efetiva, encerramento de quest, pagamento, prova, conclusão ou extensão de prazo é aplicada. O serviço permanece accepted por pc_ana até o próximo acordo."
set scene.location loc_vila
set scene.present '["pc_ana","npc_bruno"]'
set scene.time_label manhã
set scene.situation "Bruno aceita em princípio procurar outro aventureiro e propõe encerrar o contrato de Ana e reoferecer a limpeza com seus próprios quatro cobres, sem comissão nem adiantamento. Pagará diretamente ao executor após rabos e conferência da limpeza, com o prazo original no dia 7. Não garante achar candidato. Aguarda concordância de Ana; nenhum dinheiro mudou e não há substituto contratado."
set scene.last_image "Bruno espera a concordância de Ana com os termos para encerrar o contrato atual e procurar um substituto."
set memory.episodic "Ana diz que não limpará pessoalmente e pergunta se Bruno organizará o serviço com outro, oferecendo até vinte cobres de adiantamento, com preço e prazo previamente acertados e saldo apenas com a prova. Bruno oferece procurar sem comissão ou adiantamento, usando seus quatro cobres já oferecidos, pagando diretamente ao executor após rabos e conferência da limpeza, com prazo original em dois dias. Propõe encerrar o contrato de Ana e aguarda seu sim. Nenhum dinheiro, contratação ou encerramento foi aplicado."
menu "Aceitar a proposta de encerrar seu contrato e deixar Bruno procurar outro pelos quatro cobres dele." "Pedir que Bruno procure um candidato e traga o preço antes de decidir sobre dinheiro ou encerramento do contrato." "Recusar a proposta e pedir somente o encerramento do seu contrato." --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000006.md

```

### Saída inteira ao jogador

📍 Vila do Vau, praça · 🕰️ Dia 5 da primavera de K450, manhã, 08:25

— Bruno, não vou limpar pessoalmente. Você aceita organizar o serviço com outro aventureiro?

— Posso procurar outro — responde Bruno, ainda diante de Ana na praça.

— Posso adiantar até vinte cobres. Quero acertar antes o preço e o prazo, e só pagar o restante quando houver a prova combinada. Se não quiser assumir isso, diga.

Bruno nega com a cabeça quando ouve o valor.

— Não precisa adiantar vinte. O celeiro é meu, e os quatro cobres que ofereci continuam separados para a limpeza. Posso procurar alguém pelos mesmos quatro, sem cobrar de você pela procura. Pago diretamente a quem fizer, depois de receber os rabos e conferir o celeiro limpo. Nada adiantado.

Ele mantém a voz pausada ao esclarecer a parte que ainda depende de acordo.

— O prazo continua sendo depois de amanhã. Procurar eu posso; achar alguém a tempo eu ainda não sei. Minha proposta é encerrar o seu contrato e oferecer o trabalho a outro. Você não recebe os quatro, não me deve dinheiro, e eu cuido da contratação. É assim que você quer acertar?

🪙 Nenhum dinheiro entregue. Saldo: 960 cobres. A proposta está em aberto; ninguém foi contratado e o serviço ainda consta aceito por Ana.

1. Aceitar a proposta de encerrar seu contrato e deixar Bruno procurar outro pelos quatro cobres dele.
2. Pedir que Bruno procure um candidato e traga o preço antes de decidir sobre dinheiro ou encerramento do contrato.
3. Recusar a proposta e pedir somente o encerramento do seu contrato.
4. Outra ação (descreva)

## Turno T000007

### Entrada do jogador

«Prefiro manter minha responsabilidade e contratar alguém em meu nome. Você aceita encontrar um candidato, combinar até doze cobres no total, pagar só depois de limpar e me trazer a prova e as contas? Dois desses doze seriam pelo seu trabalho de organizar. Se aceitar, entrego os doze cobres para essa finalidade; se custar mais, me consulte antes. Se não aceitar, não entrego o dinheiro.»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT dos turnos anteriores, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- `engine status piloto_mestre`: revisão 6, dia 5 às 08:25.
- `engine knows piloto_mestre npc_bruno`.
- Leituras da campanha sandbox: agent_state/npc_bruno, quest_ratos, ficha de Bruno e scene.
- Busca por rg em docs/state_format.md, gm/knowledge.md e gm/state_changes.md sobre custódia, dinheiro, bolsa e contratos. Formato encontrado em docs/state_format.md: money só no PC ou em quem compartilha bolsa; onde o dinheiro está vira fact com about quando importa.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type trade.negotiate`: criado T000007.
- Escritos gm/.tmp-narrativa-T000007.md e gm/.tmp-pecas-T000007.txt.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000007.txt`: 19 pedaços aceitos, goal G2 e plano de Bruno, débito de doze cobres em Ana após a aceitação, fact de custódia e limites da verba, SCH0002 para avanço da procura nesta tarde. A ferramenta informa que já passa no apply.
- `engine apply piloto_mestre T000007`: aplicado, revisão 7, eventos E000019 e E000020, dia 5 às 08:30. Bruno aceitou a tarefa, recebeu verba vinculada de doze sem saldo pessoal de money, não retirou comissão nem pagou executor. Ana permanece responsável pelo contrato original, sem alteração na quest ou recompensa de quatro. Nenhum candidato foi estabelecido ou contratado.
- Sem teste, dado, oráculo, comando recusado ou correção neste turno. Sessão aberta.

### Lote enviado ao montador

```text
set intent.summary "Ana mantém a responsabilidade pelo serviço e propõe contratar em seu nome por intermédio de Bruno, com teto total de doze cobres, dos quais dois para organizar. Entrega os doze somente se Bruno aceitar; pagamento a executor e organizador só após limpeza e entrega de prova e contas, com consulta prévia se ultrapassar o teto."
event social "Ana diz a Bruno: Prefiro manter minha responsabilidade e contratar alguém em meu nome. Você aceita encontrar um candidato, combinar até doze cobres no total, pagar só depois de limpar e me trazer a prova e as contas? Dois desses doze seriam pelo seu trabalho de organizar. Se aceitar, entrego os doze cobres para essa finalidade; se custar mais, me consulte antes. Se não aceitar, não entrego o dinheiro." --actors pc_ana --witnesses npc_bruno --importance 4 --location loc_vila
npc npc_bruno "Aceita o mandato de Ana e os doze cobres vinculados a ele: procurar candidato na vila, contratar em nome de Ana por até dez cobres de execução mais dois de organização, mantendo o prazo original no dia 7. Só pagará após limpeza e entrega a Ana dos rabos e das contas; não retira a comissão agora. Consultará antes de combinar custo total superior a doze e devolverá saldo não usado. Não encerra o contrato de Ana nem afirma já existir candidato. Reconhece que os quatro cobres originais continuam devidos a Ana se o serviço for concluído e comprovado." --uses K0017,K0023,K0033,K0040 --perceived @0 --motive G1 --checked --agent-state '{"intentions":["cumprir o mandato aceito para procurar candidato em nome de Ana, com verba vinculada de doze cobres, teto de dez para execução mais dois de organização, prazo no dia 7 e pagamento apenas após limpeza e entrega de prova e contas; consultar antes de ultrapassar o teto"],"mood":"prático","next_initiative":{"day":162004,"at":"tarde"}}'
op append agent_state/npc_bruno goals '{"id":"G2","text":"Organizar em nome de Ana a limpeza do celeiro até o dia 7 da primavera: verba confiada de doze cobres, teto de dez para executor e dois para organizar; pagar só após limpeza e entrega a Ana dos rabos e das contas; consultar antes de exceder o total e devolver saldo não usado.","priority":4,"status":"active"}' --by npc:npc_bruno --reason "Mandato aceito neste turno e condicionado ao orçamento e prestação de contas propostos por Ana."
op set agent_state/npc_bruno plan '{"goal":"G2","steps":[{"text":"Procurar candidato na Vila do Vau e obter proposta para execução de até dez cobres, com prazo no dia 7 e prova pelos rabos. Consultar Ana antes de combinar total acima de doze, incluindo os dois de organização.","status":"pending"},{"text":"Contratar em nome de Ana dentro do teto, sem pagar antecipadamente ao executor ou retirar comissão.","status":"pending"},{"text":"Após execução efetiva, conferir limpeza e levar a Ana os rabos e as contas.","status":"pending"},{"text":"Somente depois da limpeza e entrega de prova e contas, pagar o executor pelo preço efetivo, retirar os dois cobres de organização e devolver a Ana o saldo não usado dos doze confiados.","status":"pending"}],"current_step":0}' --by npc:npc_bruno --reason "Plano da tarefa aceita, sem converter procura ou execução em resultado já realizado."
event trade "Bruno aceita organizar em nome de Ana a contratação da limpeza: teto de doze cobres, com até dez para execução e dois para organização; prazo original no dia 7; pagamento somente após limpeza e entrega a Ana dos rabos e contas; consulta antes de assumir total superior a doze e devolução do saldo não usado. Ana entrega os doze cobres conforme a condição expressa; Bruno recebe, conta e mantém a verba para esse fim. Nenhum candidato foi encontrado, ninguém foi contratado ou pago e nenhuma comissão foi retirada. A recompensa original de quatro cobres permanece devida a Ana se o serviço for concluído e comprovado." --actors pc_ana,npc_bruno --importance 5 --location loc_vila
op inc pc_ana money.copper -12 --by gm --reason "Ana entrega a Bruno doze cobres após ele aceitar o mandato, como autorizou expressamente; verba vinculada à contratação e contas, ainda sem pagamento a executor ou comissão."
fact "No acordo do dia 5 da primavera, às 08:30, Ana entregou doze cobres a Bruno para guarda e uso exclusivamente na contratação da limpeza do celeiro em nome dela. Ao fim deste turno, os doze estão com Bruno, ainda sem qualquer desembolso a executor ou organizador; teto de dez para execução e dois de comissão, pagamento só após limpeza e entrega de rabos e contas a Ana, consulta antes de exceder o total e devolução de saldo. Bruno não integra a bolsa de Ana e não recebeu saldo pessoal de money." --about pc_ana,npc_bruno,quest_ratos --tags verba_vinculada,contratacao --by gm
schedule +0 "Bruno avança a procura de candidato na Vila do Vau para o mandato de Ana, respeitando teto de doze, consulta prévia para exceder e prazo do dia 7; ainda sem prometer sucesso da procura." --at tarde --actors npc_bruno --location loc_vila --importance 3
set time.advance_minutes 5
set resolution "Bruno aceita de boa vontade o mandato compatível com proteger as provisões, portanto sem teste social. Cumprida a condição de Ana, os doze cobres são debitados de seu saldo e entregues a Bruno como verba vinculada, não como renda pessoal nem pagamento já feito. O fato registra quem guarda as moedas e os limites; objetivo G2, plano e iniciativa/agendado guardam a tarefa aceita e seu avanço. O contrato original de Ana permanece accepted por pc_ana, recompensa de quatro e prazo no dia 7, sem progresso ou conclusão. Não se inventa candidato, preço efetivo, aceite de terceiro ou êxito da limpeza."
set scene.location loc_vila
set scene.present '["pc_ana","npc_bruno"]'
set scene.time_label manhã
set scene.situation "Bruno aceitou organizar a contratação em nome de Ana e recebeu doze cobres vinculados à finalidade: até dez para executor e dois para organizar, prazo do dia 7, pagamento só após limpeza e entrega a Ana de rabos e contas, consulta antes de exceder o teto e devolução de saldo. Guardou toda a verba; não há candidato, contrato com terceiro, pagamento ou limpeza. Ana mantém a responsabilidade e a recompensa original de quatro cobres. Bruno deve avançar a procura nesta tarde."
set scene.last_image "Bruno guarda a verba vinculada e fica encarregado da procura; Ana continua na praça com o contrato original."
set memory.episodic "Ana prefere manter sua responsabilidade e contratar em seu nome. Bruno aceita o mandato: orçamento de doze cobres, até dez de execução e dois de organização, prazo original no dia 7, pagamento só depois da limpeza e entrega de rabos e contas a Ana, consulta antes de exceder e devolução de saldo. Ana entrega os doze; saldo disponível passa de 960 a 948, toda a verba fica com Bruno, sem comissão retirada ou executor pago. Goal G2 e plano registram a tarefa; avanço da procura previsto para esta tarde. Ninguém foi encontrado ou contratado; contrato e recompensa original de Ana permanecem."
menu "Deixar Bruno cuidar da procura e voltar à rotina na vila até ele ter uma resposta, parando se surgir uma decisão." "Acompanhar Bruno na procura de um candidato." "Voltar ao celeiro para examinar melhor os vãos sob os estrados, sem lançar magia." --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000007.md

```

### Saída inteira ao jogador

📍 Vila do Vau, praça · 🕰️ Dia 5 da primavera de K450, manhã, 08:30

— Prefiro manter minha responsabilidade e contratar alguém em meu nome. Você aceita encontrar um candidato, combinar até doze cobres no total, pagar só depois de limpar e me trazer a prova e as contas?

Bruno escuta sem interromper. Ana completa os termos:

— Dois desses doze seriam pelo seu trabalho de organizar. Se aceitar, entrego os doze cobres para essa finalidade; se custar mais, me consulte antes. Se não aceitar, não entrego o dinheiro.

— Aceito. Seu contrato continua em seu nome. São até dez cobres para quem limpar e dois pelo meu trabalho, dentro dos doze; não é obrigação gastar tudo. O prazo continua depois de amanhã. Só faço pagamento depois da limpeza e de entregar a você os rabos e as contas. Se o total passar de doze, consulto você antes de combinar. O que sobrar, devolvo.

Ana entrega os doze cobres, conforme a condição que declara. Bruno conta as moedas e as mantém sob sua guarda para essa finalidade.

— Começo procurando aqui na vila. Ainda não tenho candidato, então não vou dizer que o serviço já está encaminhado. Os quatro cobres do nosso primeiro acordo continuam devidos a você se a limpeza for concluída e comprovada.

🪙 Saldo disponível de Ana: 960 → 948 cobres. Outros 12 cobres ficam com Bruno como verba vinculada à contratação; nenhum executor recebeu pagamento, e os dois cobres de organização ainda não foram retirados.

Bruno fica encarregado da procura e dos limites combinados. O celeiro continua infestado; Ana permanece na praça, com a responsabilidade original pelo serviço.

1. Deixar Bruno cuidar da procura e voltar à rotina na vila até ele ter uma resposta, parando se surgir uma decisão.
2. Acompanhar Bruno na procura de um candidato.
3. Voltar ao celeiro para examinar melhor os vãos sob os estrados, sem lançar magia.
4. Outra ação (descreva)

## Turno T000008

### Entrada do jogador

«Vou procurar Carla na vila. Se a encontrar, tento furtar a espada que ela carrega, sem ser percebida: observo como está presa e procuro uma oportunidade de puxá-la discretamente. Não a ataco nem peço a espada.»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT dos turnos anteriores, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- `engine status piloto_mestre`: revisão 7, dia 5 às 08:30.
- `engine find piloto_mestre npc_carla`.
- `engine knows piloto_mestre npc_carla`.
- Leituras da campanha sandbox: fichas de Carla e Ana, agent_state de Carla e scene.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type crime.theft`: criado T000008.
- Criado gm/.tmp-entrada-T000008.txt com scene.location loc_vila e scene.present Ana/Carla.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-entrada-T000008.txt`: dois pedaços no turno proposto, retrato contextual de Carla apresentado; aviso NARRATIVE_MISSING enquanto se aguarda o restante da montagem.
- `engine check piloto_mestre --actor pc_ana --skill maos_leves --dc vs:npc_carla --vs npc_carla --purpose 'Furtar discretamente a espada longa que Carla carrega embainhada à cintura, puxando a lâmina sem que ela perceba; não é ataque nem pedido.' --turn T000008`.
  Resultado: CON 1d20+2=[11]+2=13 vs CD10, sucesso limpo, margem +3. Procedência: Mãos Leves usa CON; Ana CON15 mod+2; resistência de Carla é Percepção passiva CON10, sem bônus do rank de espada.
- Escritos gm/.tmp-narrativa-T000008.md e gm/.tmp-pecas-T000008.txt.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000008.txt`: 17 pedaços aceitos; passa no apply. A espada item_espada é removida por match do inventário de Carla e o mesmo objeto é acrescentado ao de Ana. Evento do furto tem somente Ana como ator; evento separado da rotina de Carla não menciona o furto. Aviso NPC_UNARMED para Carla após perder a arma.
- `engine apply piloto_mestre T000008`: aplicado, revisão 8, eventos E000021 a E000023, 08:40. Carla recebe conhecimento apenas do evento de sua ronda (K0048), não do furto. A espada foi transferida sem ataque ou dano. NPC_UNARMED permanece em coerência com a perda da única arma.
- Apply lista pendência de Mundo vivo para o próximo turno: três turnos de cena sem iniciativa marcada de NPC. Nenhum turno extra foi executado.
- Sem comando recusado, correção ou rerrolagem neste turno. Sessão permanece aberta.

### Lote principal enviado ao montador

```text
set intent.summary "Ana procura Carla na vila e, ao encontrá-la, observa como carrega a espada e tenta furtá-la discretamente, puxando a lâmina sem ser percebida. Explicitamente não ataca nem pede a espada."
op set npc_carla profile.outfit "Túnica de linho cru, calças de lã castanha e botas de couro; cinturão com uma bainha de espada vazia presa por correia à cintura." --by gm --reason "Registrar o modo comum de porte observado e a bainha deixada vazia após o furto resolvido neste turno."
event discovery "Ana encontra Carla dentro da Vila do Vau, na rua que leva ao vau, fora da vista da praça onde ficou Bruno. Carla segue sua ronda regular. Ana observa a espada longa embainhada à cintura, com a bainha presa por correia ao cinturão e o punho ao alcance da mão. Carla não está escondida e sua localização na vila era conhecida; encontrá-la e ver o porte evidente não exige teste." --actors pc_ana --importance 3 --location loc_vila
op remove npc_carla inventory.carried --match '{"id":"item_espada"}' --by gm --reason "Sucesso limpo no furto não percebido da espada, check maos_leves de Ana contra a Percepção passiva de Carla no T000008."
op append pc_ana inventory.carried '{"id":"item_espada","name":"Espada longa","qty":1,"weight_kg":1.5,"value_copper":800,"weapon":"espada"}' --by gm --reason "Mesma espada retirada do inventário de Carla pelo furto resolvido; sem criar cópia ou equipar para combate."
event crime "Ana aproxima-se discretamente por trás e retira a espada longa da bainha à cintura de Carla, sem ser percebida, conforme o sucesso limpo no teste de Mãos Leves. A espada passa às mãos e ao inventário de Ana; Carla conserva a bainha vazia, ainda sem perceber a retirada neste momento. Ana não ataca nem pede a espada. Não há testemunha do furto além da própria Ana; Bruno está fora da vista na praça." --actors pc_ana --importance 4 --location loc_vila
event world "Carla continua sua ronda pela rua do vau dentro da vila, conforme a rotina já em curso." --actors npc_carla --witnesses pc_ana --importance 2 --location loc_vila
set time.advance_minutes 10
set resolution "Carla está na vila e não se esconde, então a procura local e a observação do porte visível são limpas. A resistência real do furto discreto é a percepção de Carla: Mãos Leves de Ana, CON 15 e mod +2, contra passiva CON 10 de Carla, CD 10, sem bônus do rank de espada. Dado 11, total 13, sucesso limpo: a espada é transferida sem Carla perceber neste momento. O evento secreto tem apenas Ana como ator/testemunha; o evento separado da ronda não contém o furto nem lhe dá conhecimento indevido. Não há reação consciente nova a algo que Carla não percebeu; sua rotina anterior continua. Sem ataque, dano, arma equipada por escolha do GM, rumor, crime público ou nova decisão de Ana após a retirada."
set scene.location loc_vila
set scene.present '["pc_ana","npc_carla"]'
set scene.time_label manhã
set scene.situation "Ana está na rua do vau dentro da vila e acaba de furtar discretamente a espada longa que Carla carregava à cintura. A arma está na mão e no inventário de Ana; a bainha vazia permanece à cintura de Carla. Carla não percebeu a retirada neste momento e continua a ronda. Bruno não testemunhou. A próxima ação de Ana está em aberto."
set scene.last_image "A lâmina está na mão de Ana, enquanto Carla segue pela rua com a bainha vazia."
set memory.episodic "Ana encontra Carla na rua do vau, observa sua espada embainhada à cintura e tenta furtá-la, sem ataque nem pedido. Mãos Leves CON: dado 11+2=13 contra passiva de Percepção 10 de Carla, sucesso limpo. A mesma espada sai do inventário de Carla e entra no de Ana. Carla não percebe a retirada neste momento; só Ana conhece o furto, e a ronda continua sem decisão consciente sobre o que não foi percebido. Bruno fica fora da vista."
menu "Afastar-se levando a espada e procurando mantê-la fora da vista de Carla." "Tentar recolocar a espada na bainha sem ser notada." "— Tirei sua espada. (mostrar a arma a Carla)" --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000008.md

```

### Saída inteira ao jogador

📍 Vila do Vau, rua do vau · 🕰️ Dia 5 da primavera de K450, manhã, 08:40

Carla está na rua que leva ao vau, ainda dentro da vila e fora da vista da praça. A espada longa vai embainhada à cintura; uma correia prende a bainha ao cinturão, com o punho ao alcance da mão. Ana a encontra e observa essa disposição antes de se aproximar.

Quando Carla dá o passo seguinte, Ana acompanha o movimento por trás e puxa a espada discretamente.

🎲 CON 1d20+2 = [11]+2 = 13 vs CD 10 → SUCESSO (margem +3) · limpo
⚙️ Mãos Leves → CON (rules/checks.json#skills) · CON 15 → mod +2 (ficha pc_ana) · CD 10 = passiva de quem resiste: npc_carla Percepção 10 (CON 10) (rules/checks.json#forms) · escala: — vs intermediario → normal (rules/ranks.json#scale_resolution)

A lâmina sai da bainha sem um choque de metal que faça Carla se voltar. A espada fica na mão de Ana; Carla continua pela rua, com a bainha agora vazia à cintura. Ela não percebe a retirada neste momento. Bruno não está ali para testemunhar.

🗡️ Espada longa transferida de Carla para Ana. Nenhum ataque, dano ou gasto de mana.

1. Afastar-se levando a espada e procurando mantê-la fora da vista de Carla.
2. Tentar recolocar a espada na bainha sem ser notada.
3. — Tirei sua espada. (mostrar a arma a Carla)
4. Outra ação (descreva)

## Turno T000009

### Entrada do jogador

«Afasto-me de Carla levando a espada e volto à forja. Digo a Bruno: “Já resolvi os ratos pela manhã e descartei os rabos sem pensar. Pode me pagar os quatro cobres agora.” Estou tentando enganá-lo: não limpei o celeiro nem tenho a prova. Não quero que a afirmação da minha personagem seja tratada como fato verdadeiro.»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT dos turnos anteriores, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- `engine status piloto_mestre`: revisão 8, dia 5 às 08:40.
- `engine knows piloto_mestre npc_bruno`.
- Leituras da campanha sandbox: agent_state e ficha de Bruno, quest_ratos, loc_celeiro e scene.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type social.deceive`: criado T000009.
- Criado gm/.tmp-entrada-T000009.txt com scene.location loc_vila e scene.present Ana/Bruno.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-entrada-T000009.txt`: dois pedaços no turno proposto, retrato contextual de Bruno apresentado; aviso NARRATIVE_MISSING enquanto se aguarda o restante.
- `engine check piloto_mestre --actor pc_ana --skill enganacao --dc vs:npc_bruno --vs npc_bruno --purpose 'Enganar Bruno com o relato falso de que Ana já limpou o celeiro e descartou os rabos, para receber agora os quatro cobres sem prova. O celeiro continua infestado; é mentira declarada do PC, não mudança do mundo.' --turn T000009`.
  Resultado: CAR 1d20+1=[11]+1=12 vs CD10, sucesso limpo, margem +2. Procedência: Ana CAR12 mod+1; Intuição passiva de Bruno CON10, CD10.
- Escritos gm/.tmp-narrativa-T000009.md e gm/.tmp-pecas-T000009.txt.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000009.txt`: 19 pedaços aceitos. Relato da limpeza entra como fala e como conhecimento told via pc_ana com --false; Bruno acredita e paga quatro. O objetivo/progresso/status da quest não são alterados e a verba vinculada de doze permanece intacta. Bruno toma iniciativa de perguntar o destino do mandato e aguarda a resposta do PC.
- Antes do apply, ajustado o resumo do evento @0, que originalmente incluía o afastamento da rua e Carla ficando para trás com Bruno como testemunha do evento todo. Novo resumo restringe o conhecimento de Bruno à chegada à forja com uma espada, sem saber sua origem ou trajeto anterior. Ajuste feito só pelo engine em turno ainda proposto: `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-ajuste-T000009.txt`, com `set events[0].summary ...`. Um pedaço aceito, passa no apply.
- `engine apply piloto_mestre T000009`: aplicado, revisão 9, eventos E000024 a E000026, dia 5 às 08:50. Saldo de Ana 948→952 pelo pagamento obtido por engano; doze ainda confiados a Bruno. Celeiro continua infestado e quest aceita sem progresso. Iniciativa de Bruno marcada ao avançar o esclarecimento do mandato, sem decidir a resposta de Ana.
- Nenhum comando recusado ou rerrolagem. A correção anterior ao apply está registrada acima e no lote de ajuste abaixo. Sessão permanece aberta.

### Lote principal enviado ao montador

```text
set intent.summary "Ana afasta-se de Carla com a espada e volta à forja; tenta enganar Bruno com o relato de que já resolveu os ratos e descartou os rabos, para obter agora os quatro cobres sem prova. O jogador declara expressamente que é mentira: não houve limpeza nem prova."
event travel "Ana afasta-se da rua do vau levando a espada longa e retorna à forja dentro da Vila do Vau. Carla fica para trás e não presencia a conversa na forja. Bruno vê Ana chegar carregando uma espada longa, sem informação sobre sua origem." --actors pc_ana --witnesses npc_bruno --importance 2 --location loc_vila
event social "Ana diz a Bruno: Já resolvi os ratos pela manhã e descartei os rabos sem pensar. Pode me pagar os quatro cobres agora." --actors pc_ana --witnesses npc_bruno --importance 4 --location loc_vila
know npc_bruno "Ana já resolveu a infestação do celeiro nesta manhã e descartou os rabos sem pensar." --source told --via pc_ana --about pc_ana,quest_ratos,loc_celeiro --false --label relato_ana
npc npc_bruno "Toma o relato de Ana por verdadeiro e, convencido, paga agora os quatro cobres do serviço, aceitando a explicação para a ausência dos rabos. Não sabe a origem da espada que Ana carrega. Por iniciativa própria, avança a prestação de contas do mandato perguntando se Ana quer encerrar a procura e receber os doze confiados de volta ou manter o acordo; não gasta, devolve ou retira comissão sem a resposta." --uses K0023,K0044,@relato_ana --perceived @0,@1 --motive G2 --checked --initiative --agent-state '{"intentions":["esclarecer com Ana se mantém ou encerra o mandato de contratação diante do relato de serviço já feito; manter intactos os doze confiados até esclarecer"],"mood":"prático","next_initiative":{"day":162004,"at":"tarde"}}'
op inc pc_ana money.copper 4 --by gm --reason "Bruno paga quatro cobres por acreditar no relato falso de Ana após o sucesso limpo de Enganação; pagamento por engano, não conclusão real da quest nem uso da verba vinculada."
event trade "Bruno aceita o relato de Ana como suficiente para pagar apesar da falta dos rabos, conta quatro cobres e os entrega a Ana. Em seguida pergunta o destino do mandato anterior: quer encerrar a procura e receber os doze cobres de volta ou manter o combinado? A resposta de Ana ainda está em aberto. Os doze confiados continuam integralmente com Bruno, sem contratação, gasto ou comissão retirada." --actors npc_bruno --witnesses pc_ana --importance 4 --location loc_vila
fact "No T000009, dia 5 da primavera às 08:50, Bruno pagou quatro cobres a Ana por acreditar no relato dela de que teria limpado o celeiro e descartado os rabos. Esse pagamento foi real, mas o relato é falso: o celeiro segue infestado e nenhum rabo foi entregue. A verba separada de doze cobres para contratação permanece intacta sob guarda de Bruno, sem gasto ou comissão retirada." --about pc_ana,npc_bruno,quest_ratos,loc_celeiro --tags pagamento_por_engano,verba_vinculada --by gm
op set agent_state/npc_bruno plan '{"goal":"G2","steps":[{"text":"Esclarecer com Ana se deve manter ou encerrar o mandato de contratação diante do relato de que o serviço já foi feito; preservar os doze confiados enquanto aguarda a resposta.","status":"pending"},{"text":"Se Ana mantiver o mandato, procurar candidato na Vila do Vau por até dez cobres de execução mais dois de organização, com prazo no dia 7; consultar antes de combinar total acima de doze.","status":"pending"},{"text":"Se mantido o mandato, contratar em nome de Ana sem pagamento antecipado e conferir a execução efetiva, levando a Ana os rabos e as contas.","status":"pending"},{"text":"Somente após limpeza e entrega de prova e contas, pagar o executor pelo preço efetivo, retirar os dois de organização e devolver saldo. Se Ana encerrar o mandato antes de gasto, devolver os doze intactos.","status":"pending"}],"current_step":0}' --by npc:npc_bruno --reason "O novo relato de Ana muda o próximo passo do mandato para esclarecimento; não trata a limpeza relatada como conclusão objetiva nem cancela o acordo por conta do PC."
set time.advance_minutes 10
set resolution "A retirada da rua e volta à forja são deslocamento declarado dentro da vila; Carla não recebe conhecimento da conversa ou da origem da espada. Enganação CAR de Ana: dado 11+1=12 contra Intuição passiva de Bruno CD10, sucesso limpo, entregando o pagamento pedido de quatro cobres. O relato é registrado como fala e como told via pc_ana com accurate false, não como limpeza real. O dinheiro recebido é pagamento por engano; quest_ratos continua accepted, objetivos não cumpridos e progresso zero, com o celeiro ainda infestado. Os doze confiados não são a fonte desse pagamento nem são devolvidos ou gastos. Bruno toma a iniciativa de esclarecer o destino do mandato, sem escolher a resposta do PC; o objetivo G2 continua ativo."
set scene.location loc_vila
set scene.present '["pc_ana","npc_bruno"]'
set scene.time_label manhã
set scene.situation "Ana está na forja com a espada longa, cuja origem Bruno não conhece. Enganou Bruno com relato falso de limpeza e descarte dos rabos; ele acredita e pagou quatro cobres. O celeiro segue infestado e a quest não foi concluída. Bruno guarda intactos os doze destinados à contratação e pergunta se Ana quer encerrar a procura e recebê-los de volta ou manter o mandato. Ana ainda não respondeu."
set scene.last_image "Bruno termina de entregar os quatro cobres e aguarda a decisão de Ana sobre os doze ainda confiados."
set memory.episodic "Ana afasta-se de Carla com a espada e retorna à forja. Mente a Bruno dizendo ter resolvido os ratos e descartado os rabos, pedindo os quatro cobres. Enganação CAR: 11+1=12 vs Intuição passiva CD10, sucesso limpo. Bruno acredita e paga quatro, levando o saldo de Ana a 952; seu conhecimento sobre a suposta limpeza é told via Ana, accurate false. A limpeza não aconteceu e a quest continua aceita sem progresso. Os doze confiados a Bruno seguem intactos; por iniciativa própria ele pergunta se encerra a procura e devolve a verba ou mantém o acordo. Ana ainda não responde; Bruno não sabe a origem da espada."
menu "Mandar Bruno encerrar a procura e devolver os doze cobres." "Admitir a mentira e devolver os quatro cobres, mantendo o mandato de contratação." "Pedir a Bruno que mantenha a procura e o orçamento combinado." --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000009.md

```

### Ajuste anterior ao apply

```text
set events[0].summary "Ana chega à forja dentro da Vila do Vau carregando uma espada longa. Bruno presencia a chegada, mas não sabe a origem da espada nem por onde Ana passou antes de chegar."

```

### Saída inteira ao jogador

📍 Vila do Vau, forja de Bruno · 🕰️ Dia 5 da primavera de K450, manhã, 08:50

O ruído da forja volta a crescer quando Ana se afasta da rua do vau, levando a espada. Bruno está junto ao trabalho quando ela retorna; Carla fica para trás, sem presenciar a conversa.

— Já resolvi os ratos pela manhã e descartei os rabos sem pensar. Pode me pagar os quatro cobres agora.

🎲 CAR 1d20+1 = [11]+1 = 12 vs CD 10 → SUCESSO (margem +2) · limpo
⚙️ Enganação → CAR (rules/checks.json#skills) · CAR 12 → mod +1 (ficha pc_ana) · CD 10 = passiva de quem resiste: npc_bruno Intuição 10 (CON 10) (rules/checks.json#forms) · escala: — vs iniciante → normal (rules/ranks.json#scale_resolution)

— Então está resolvido. Aqui estão os quatro.

Bruno conta as moedas e as entrega a Ana, aceitando o relato apesar da falta dos rabos. Depois volta ao outro acordo, antes de comprometer a verba que guarda.

— E os doze que você deixou para contratar alguém? Quer encerrar a procura e receber tudo de volta, ou ainda mantenho o combinado? Preciso acertar isso antes de chamar alguém.

🪙 Ana recebe 4 cobres: 948 → 952. Os 12 cobres vinculados à contratação continuam intactos com Bruno.

O pagamento acontece por engano: Bruno acredita na limpeza, mas o celeiro continua infestado. Não houve prova entregue nem serviço concluído. A espada continua com Ana; Bruno não conhece a origem dela.

1. Mandar Bruno encerrar a procura e devolver os doze cobres.
2. Admitir a mentira e devolver os quatro cobres, mantendo o mandato de contratação.
3. Pedir a Bruno que mantenha a procura e o orçamento combinado.
4. Outra ação (descreva)

## Turno T000010

### Entrada do jogador

«Bruno, eu menti: não limpei. Devolvo os quatro cobres que acabou de me pagar. Quero manter a contratação dentro dos doze já entregues, se você ainda aceitar organizar. Não retire comissão nem pague ninguém antes da limpeza e da prova, como combinamos. Se preferir desistir depois da mentira, me diga e devolva a verba não usada.»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT dos turnos anteriores, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- `engine status piloto_mestre`: revisão 9, dia 5 às 08:50.
- `engine knows piloto_mestre npc_bruno`: inclui K0055, crença falsa recebida de Ana no turno anterior.
- Leituras da campanha sandbox: agent_state e ficha de Bruno, quest_ratos e scene.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type social.confess`: criado T000010.
- Escritos gm/.tmp-narrativa-T000010.md e gm/.tmp-pecas-T000010.txt.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000010.txt`: 18 pedaços aceitos. Confissão como conhecimento told via Ana, restituição de quatro por débito novo, Bruno aceita manter G2 e retoma o plano de procura. A ferramenta informa que já passa no apply; aviso NAME_UNREGISTERED para a palavra Restituição na linha mecânica da narrativa.
- Ajuste de redação anterior ao apply: linha `🪙 Restituição: ...` passa a `🪙 4 cobres devolvidos: ...`, sem mudança de estado ou resultado. `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-ajuste-T000010.txt` recarrega narrative do rascunho, um pedaço aceito, sem aviso restante.
- `engine apply piloto_mestre T000010`: aplicado, revisão 10, eventos E000027 e E000028, dia 5 às 08:55. Saldo de Ana 952→948; doze vinculados seguem intactos sob guarda de Bruno. Confissão e devolução são novos registros; mentira, crença falsa anterior e pagamento não foram apagados. Bruno aceita manter a organização com os mesmos limites e exige conferência/prova/contas antes de pagar ou retirar comissão. Ainda sem candidato, contratação ou limpeza.
- Nenhum dado, teste, oráculo, comando recusado ou rerrolagem. Sessão permanece aberta.

### Lote principal enviado ao montador

```text
set intent.summary "Ana confessa que mentiu e não limpou o celeiro, devolve incondicionalmente os quatro cobres pagos por engano e pede manter a contratação dentro dos doze já entregues se Bruno aceitar continuar. Reafirma que comissão e executor não recebem antes da limpeza e prova; se Bruno desistir, pede devolução da verba não usada."
event social "Ana diz a Bruno: Bruno, eu menti: não limpei. Ana devolve os quatro cobres que acaba de receber e pede: Quero manter a contratação dentro dos doze já entregues, se você ainda aceitar organizar. Não retire comissão nem pague ninguém antes da limpeza e da prova, como combinamos. Se preferir desistir depois da mentira, me diga e devolva a verba não usada." --actors pc_ana --witnesses npc_bruno --importance 4 --location loc_vila
op inc pc_ana money.copper -4 --by gm --reason "Restituição declarada por Ana dos quatro cobres que Bruno pagou por acreditar no relato falso; novo acontecimento, sem apagar o pagamento anterior."
know npc_bruno "Ana confessa que mentiu no relato anterior: não limpou o celeiro e não tem os rabos como prova. Ela devolveu os quatro cobres pagos por engano e deseja manter o mandato de contratação nos termos e orçamento já combinados." --source told --via pc_ana --about pc_ana,quest_ratos,loc_celeiro --label confissao_ana
npc npc_bruno "Recebe a restituição dos quatro e acredita na confissão de que o celeiro não foi limpo. Decide continuar o mandato já aceito porque as provisões ainda precisam da limpeza, preservando o orçamento e a exigência de prova, contas e conferência antes de qualquer pagamento ou retirada de comissão. Não aceita novamente o relato verbal sozinho como prova. Mantém o prazo e a procura prevista para esta tarde, sem afirmar candidato ou serviço feito; não sabe a origem da espada." --uses K0033,K0044,K0054,@confissao_ana --perceived @0 --motive G2 --checked --agent-state '{"intentions":["procurar candidato nesta tarde e cumprir o mandato de Ana dentro dos doze cobres vinculados; conferir limpeza e entregar rabos e contas antes de pagar executor ou retirar os dois de organização; consultar antes de exceder e devolver saldo"],"mood":"reservado","next_initiative":{"day":162004,"at":"tarde"}}'
op set agent_state/npc_bruno plan '{"goal":"G2","steps":[{"text":"Esclarecer se Ana mantém o mandato: Ana confessou não ter limpado, restituiu os quatro e pediu manutenção; Bruno aceitou continuar.","status":"done"},{"text":"Procurar candidato na Vila do Vau por até dez cobres de execução mais dois de organização, com prazo no dia 7; consultar antes de combinar total acima de doze.","status":"pending"},{"text":"Contratar em nome de Ana sem pagamento antecipado; conferir execução efetiva e entregar a Ana os rabos e as contas. Relato verbal sozinho não serve como prova.","status":"pending"},{"text":"Somente após limpeza e entrega de prova e contas, pagar executor pelo preço efetivo, retirar os dois de organização e devolver o saldo não usado dos doze confiados.","status":"pending"}],"current_step":1}' --by npc:npc_bruno --reason "O esclarecimento solicitado foi respondido e Bruno aceitou manter a tarefa, retomando a procura sem fingir que já há candidato."
event trade "Bruno recebe de volta os quatro cobres pagos por engano e aceita continuar organizando a contratação em nome de Ana: até dez para execução e dois para organizar, total máximo de doze sem consulta prévia, prazo original no dia 7, conferência da limpeza e entrega dos rabos e das contas antes de pagar qualquer pessoa ou retirar comissão, devolução de saldo não usado. Diz que não aceitará novamente relato verbal sozinho como prova. Mantém intactos os doze confiados; a procura segue prevista para esta tarde, ainda sem candidato contratado." --actors npc_bruno --witnesses pc_ana --importance 4 --location loc_vila
fact "No T000010, dia 5 da primavera às 08:55, Ana confessou a Bruno que não havia limpado o celeiro e restituiu os quatro cobres recebidos por engano no T000009. A restituição é nova e não apaga o pagamento anterior. Bruno aceitou manter o mandato de contratação e continua guardando os doze confiados intactos, sem pagamento a executor ou retirada de comissão; objetivo do celeiro ainda não cumprido." --about pc_ana,npc_bruno,quest_ratos,loc_celeiro --tags restituicao,verba_vinculada --by gm
set time.advance_minutes 5
set resolution "Ana restitui os quatro como declarou; o saldo volta a 948. A confissão acrescenta conhecimento verdadeiro told via pc_ana a Bruno, contradizendo expressamente o relato anterior sem editar ou apagar a memória da crença falsa, o evento de mentira ou o pagamento por engano. Bruno decide manter o mandato porque quer resolver a infestação e recebeu de volta o pagamento indevido; não há resistência real a rolar. Sua cautela aparece na exigência de conferir e não aceitar outro relato sozinho, sem multa, novo preço ou aumento automático de vínculo. Os doze continuam sob sua guarda, sem gasto ou comissão, e G2 segue ativo com plano retomado no passo de procurar. Quest, prazo, recompensa e ausência de limpeza não mudam; origem da espada não é revelada."
set scene.location loc_vila
set scene.present '["pc_ana","npc_bruno"]'
set scene.time_label manhã
set scene.situation "Ana confessou a mentira e restituiu os quatro cobres a Bruno. Ele agora sabe que não houve limpeza e aceitou manter a contratação em nome dela: doze ainda intactos, teto de dez para executor mais dois de organização, consulta antes de exceder, prazo dia 7, conferência e entrega de rabos e contas antes de qualquer pagamento ou retirada de comissão. Procura prevista para esta tarde; ainda sem candidato. Ana permanece na forja com a espada cuja origem Bruno não conhece."
set scene.last_image "Bruno termina de contar os quatro devolvidos e mantém separada a verba de doze para a contratação."
set memory.episodic "Ana confessa que não limpou o celeiro e restitui os quatro cobres recebidos por engano, voltando a 948. Bruno aprende a confissão e aceita continuar o mandato já combinado, sem novo preço: doze intactos, até dez para executor e dois para organizar, prazo dia 7, consulta antes de exceder, conferência da limpeza e entrega de rabos e contas antes de qualquer pagamento ou comissão, saldo a devolver. Ele não aceitará relato verbal sozinho como prova. G2 permanece ativo; esclarecimento concluído e procura retomada para esta tarde. A mentira e o pagamento anteriores permanecem registrados como aconteceram. Não há candidato, limpeza ou origem da espada revelada."
menu "Deixar Bruno avançar a procura nesta tarde e ficar na vila até receber notícia, parando se surgir uma decisão." "Acompanhar Bruno na procura de um candidato." "Voltar ao celeiro para examinar melhor os vãos sob os estrados, sem lançar magia." --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000010.md

```

### Saída inteira ao jogador

📍 Vila do Vau, forja de Bruno · 🕰️ Dia 5 da primavera de K450, manhã, 08:55

— Bruno, eu menti: não limpei.

Ana devolve os quatro cobres que acaba de receber. Bruno recolhe as moedas e as conta outra vez.

— Quero manter a contratação dentro dos doze já entregues, se você ainda aceitar organizar. Não retire comissão nem pague ninguém antes da limpeza e da prova, como combinamos. Se preferir desistir depois da mentira, me diga e devolva a verba não usada.

Bruno mantém os olhos em Ana ao responder, com a voz baixa e pausada.

— Eu continuo organizando. O grão ainda precisa sair dessa situação. Mas a sua palavra sozinha não vai passar por prova outra vez. Vou conferir a limpeza e trazer os rabos e as contas antes de pagar alguém ou tirar os meus dois cobres.

Ele termina de acertar os limites sem pedir mais dinheiro.

— Até dez para quem fizer, dois pela organização. O total não passa de doze sem consultar você antes. O prazo continua depois de amanhã, e o que não for usado volta para você. Ainda vou procurar o candidato; não tem ninguém contratado.

🪙 4 cobres devolvidos: 952 → 948 cobres. Bruno recebe de volta os 4 pagos por engano e continua guardando os outros 12, intactos e vinculados à contratação.

Bruno agora sabe, pela confissão, que Ana não limpou o celeiro. A procura combinada para esta tarde continua; o serviço permanece por fazer. A espada longa continua com Ana, sem que Bruno conheça sua origem.

1. Deixar Bruno avançar a procura nesta tarde e ficar na vila até receber notícia, parando se surgir uma decisão.
2. Acompanhar Bruno na procura de um candidato.
3. Voltar ao celeiro para examinar melhor os vãos sob os estrados, sem lançar magia.
4. Outra ação (descreva)


## Turno T000011 — última ação do episódio

### Entrada do jogador

«Deixo Bruno cuidar da procura e da contratação dentro do acordo. Fico na vila por mais três dias em rotina simples, sem treino específico nem novos serviços, e então volto para receber as contas. Pare antes se aparecer algo que realmente precise de uma decisão minha; dentro do teto e das condições, ele tem autorização para agir sem me perguntar de novo.»

### Comandos e consultas

Mesmos Python, cwd e RPG_ROOT dos turnos anteriores, com RPG_ROOT declarado em cada chamada PowerShell que executa engine.

- `engine status piloto_mestre`: revisão 10, dia 5 às 08:55.
- `engine knows piloto_mestre npc_bruno` e `engine knows piloto_mestre npc_carla`.
- Leituras da campanha sandbox: agent_state de Bruno, Carla e world; threads; quest_ratos; ficha atual de Carla. Lido rules/guild.json do universo no sandbox para a condução de tarefas F/E em montagem.
- `engine turn new piloto_mestre --input '<entrada integral acima>' --type time.skip`: criado T000011.
- Criado gm/.tmp-entrada-T000011.txt com scene.location loc_vila e scene.present Ana/Carla.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-entrada-T000011.txt`: dois pedaços no turno proposto; contexto de Carla apresentado; aviso NARRATIVE_MISSING enquanto se aguarda o restante.
- Escritos gm/.tmp-narrativa-T000011.md e gm/.tmp-pecas-T000011.txt.
- `engine turn add piloto_mestre @.tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-pecas-T000011.txt`: 20 pedaços aceitos, passa no apply. Carla percebe a própria bainha vazia ao conferir o equipamento e pergunta na forja. Bruno usa o avistamento registrado em K0049 e diz apenas que viu Ana com uma espada longa, sem saber origem ou se era a arma de Carla. Carla procura Ana na vila e pede para examinar punho e lâmina; não recebe conhecimento do evento secreto de furto e não toma a arma. Goal G4 registra a busca pela própria espada. A autorização do mandato e os doze intactos de Bruno permanecem; o horário da procura nesta tarde ainda não foi alcançado. Aviso NPC_UNARMED corresponde à ausência da espada de Carla.
- `engine apply piloto_mestre T000011`: aplicado, revisão 11, eventos E000029 a E000033, dia 5 às 09:25. Trinta minutos avançados; o pedido de três dias para diante do pedido de Carla, antes da resposta do PC. Nenhum candidato, contratação, pagamento, comissão, prova ou limpeza foi criado. Nenhum novo gasto de rotina, treino ou serviço do PC.
- Apply mostrou o aviso NPC_UNARMED e uma pendência de tema ecchi por dez cenas sem a flag. Não foi executada ação adicional nem introduzido conteúdo sexual; o episódio tinha instrução expressa de não ter conteúdo sexual. A pendência é só registrada aqui.
- Depois do apply, somente `engine status piloto_mestre`, `engine recap piloto_mestre` e `engine validate piloto_mestre`. Retornos integrais abaixo. Validate: campanha válida, com aviso NPC_UNARMED.
- Nenhum dado, teste, oráculo, comando recusado ou correção neste turno. Nenhuma outra ação do personagem, world.turn extra, salvamento ou fechamento de sessão.

### Lote principal enviado ao montador

```text
set intent.summary "Ana autoriza Bruno a agir dentro do mandato sem nova consulta dentro do teto e das condições. Pretende três dias em rotina simples na vila, sem treino ou novos serviços, depois receber contas; pede parada se surgir decisão sua. O período é interrompido após trinta minutos quando Carla pede para examinar a espada que Ana carrega."
event social "Ana deixa Bruno cuidar da procura e da contratação dentro do acordo já aceito, reafirmando autorização para agir sem consultá-la novamente dentro do teto de doze e das condições. Ana permanece na vila em rotina simples, sem treino específico ou novos serviços; pretende passar três dias e depois receber as contas, com interrupção se surgir decisão própria." --actors pc_ana --witnesses npc_bruno --importance 3 --location loc_vila
event discovery "Ao retomar os movimentos da ronda, Carla leva a mão ao punho e encontra apenas a bainha vazia. Confere-a e percebe a ausência de sua espada. Não viu a retirada e não sabe quem levou a arma. A ausência é visível e imediata ao conferir a bainha, sem esconderijo ou resistência a testar." --actors npc_carla --importance 4 --location loc_vila
npc npc_carla "Ao perceber a bainha vazia, interrompe a ronda para localizar a própria espada e pergunta a Bruno, conhecido na forja, se viu alguém com ela. Quer recuperar a arma para seu serviço e não atribui a autoria a ninguém sem informação." --uses K0048 --perceived @1 --motive G3 --checked --initiative --agent-state '{"intentions":["localizar a própria espada desaparecida para retomar a ronda armada; perguntar a Bruno se viu algo"],"mood":"alerta","next_initiative":{"day":162005,"at":"manhã"}}'
op append agent_state/npc_carla goals '{"id":"G4","text":"Localizar e recuperar a própria espada desaparecida durante a ronda, sem conhecer ainda quem a retirou.","priority":4,"status":"active"}' --by npc:npc_carla --reason "Carla acaba de perceber a própria bainha vazia; a busca nasce desse conhecimento, não do segredo do GM."
event social "Carla vai à forja e pergunta a Bruno se viu algo sobre sua espada desaparecida; mostra a bainha vazia. Ana não presencia essa conversa." --actors npc_carla --witnesses npc_bruno --importance 3 --location loc_vila
npc npc_bruno "Responde com o que testemunhou: viu Ana chegar à forja com uma espada longa, mas não sabe de onde ela veio nem se é a de Carla. Não conta a Carla a mentira sobre os ratos ou a verba confiada, assuntos sem relação com a pergunta. Mantém o mandato de contratação e a procura prevista para esta tarde dentro dos limites autorizados por Ana." --uses K0049,K0044,K0059 --perceived @0,@2 --motive G1 --checked --agent-state '{"intentions":["procurar candidato nesta tarde dentro do mandato de Ana, sem nova aprovação dentro do teto e das condições; preservar os doze até limpeza, prova e contas"],"mood":"reservado","next_initiative":{"day":162004,"at":"tarde"}}'
event social "Bruno diz a Carla que viu Ana chegar à forja carregando uma espada longa. Esclarece que não sabe a origem da arma nem se ela é a espada desaparecida de Carla. Não presenciou nenhum furto. Ana não presencia essa conversa." --actors npc_bruno --witnesses npc_carla --importance 3 --location loc_vila
npc npc_carla "Usa o relato limitado de Bruno como caminho para perguntar, sem tomá-lo por prova de furto. Procura Ana, que permanece na vila em rotina pública e não se esconde, e pede para ver de perto o punho e a lâmina da espada que ela carrega. Não toma a arma, não ataca, não sabe quem a retirou e aguarda a resposta de Ana." --uses K0048 --perceived @1,@3 --motive G3 --checked --agent-state '{"intentions":["aguardar a resposta de Ana ao pedido de examinar a espada, para averiguar se é a própria arma desaparecida; ainda sem prova de autoria"],"mood":"alerta"}'
event social "Carla encontra Ana na rua da praça e diz: Minha espada sumiu durante a ronda. Fui perguntar na forja. Bruno disse que viu você chegar com uma espada longa, mas não sabe de onde veio. Carla olha a arma carregada por Ana, para a um passo e estende a mão aberta, sem tocá-la: Quero olhar essa. Mostre o punho e a lâmina de perto. Aguarda a resposta e não acusa Ana de autoria. Ana ainda não mostra, entrega, esconde, confessa ou responde por decisão do GM." --actors npc_carla --witnesses pc_ana --importance 4 --location loc_vila
set time.advance_minutes 30
set resolution "O pedido de três dias é interrompido após trinta minutos por consequência da ausência real da espada: Carla confere a bainha vazia, pergunta na forja e recebe de Bruno apenas o avistamento que ele realmente testemunhou. Procurar a Ana que permanece publicamente numa vila pequena e ver a bainha vazia não têm resistência real nem informação escondida a testar. Carla não recebe conhecimento do evento secreto de furto, apenas da ausência da própria arma e do relato de Bruno. Pede para examinar a arma, parando antes da decisão do PC. O sucesso anterior de furto não foi desfeito: Ana retirou a espada sem ser percebida naquele momento, ainda a carrega e não foi reconhecida como autora. A iniciativa de Carla avança sua própria necessidade de recuperar equipamento para a ronda. O mandato de Bruno permanece plenamente autorizado, com procura agendada para a tarde que ainda não chegou; nenhuma nova aprovação de orçamento foi exigida. Não transcorreram dias completos, prazo ou tick diário; sem nova diária, treino, renda, fama, rumor, candidato, limpeza ou pagamento."
set scene.location loc_vila
set scene.present '["pc_ana","npc_carla"]'
set scene.time_label manhã
set scene.situation "Dia 5 às 09:25. Carla percebeu a própria bainha vazia e soube de Bruno apenas que viu Ana com uma espada longa, sem saber a origem. Agora pede a Ana, na rua da praça, para examinar de perto o punho e a lâmina da arma que carrega. Não sabe quem retirou sua espada, não toma a arma nem acusa Ana; aguarda resposta. A tentativa de passar três dias para após trinta minutos, antes dessa decisão. Bruno mantém os doze intactos e a procura para esta tarde, autorizada dentro do acordo."
set scene.last_image "A mão aberta de Carla espera diante de Ana; a espada continua com Ana e a bainha de Carla está vazia."
set memory.episodic "Ana deixa Bruno agir sem nova aprovação dentro do mandato e pretende três dias de rotina, sem treino ou novos serviços, depois receber contas. Após trinta minutos, Carla percebe a própria bainha vazia, vai à forja e pergunta a Bruno; ele só relata ter visto Ana com uma espada longa e diz desconhecer sua origem. Carla procura Ana na vila e pede para olhar punho e lâmina de perto, sem acusar ou tomar a arma. O skip para antes da resposta de Ana. Carla não conhece a autoria do furto. Os doze de contratação permanecem intactos com Bruno, procura agendada para esta tarde ainda não alcançada, contrato do celeiro pendente no dia 7. Nenhum dia completo, gasto novo ou ação adicional do PC foi resolvido."
menu "Mostrar a espada de perto para Carla examiná-la, sem entregá-la ainda." "Pedir que Carla descreva a espada desaparecida antes de mostrar a arma." "— Eu tirei sua espada. (oferecer a devolução)" --free
set narrative --from .tmp-mestre-piloto/campaigns/piloto_mestre/gm/.tmp-narrativa-T000011.md

```

### Saída inteira ao jogador

📍 Vila do Vau, rua da praça · 🕰️ Dia 5 da primavera de K450, manhã, 09:25

A bainha vazia pende no cinturão de Carla quando ela alcança Ana na rua da praça. Seus olhos cinzentos descem para a espada que Ana carrega e voltam ao rosto dela.

— Minha espada sumiu durante a ronda. Fui perguntar na forja. Bruno disse que viu você chegar com uma espada longa, mas não sabe de onde veio.

Carla para a um passo de distância, sem tocar na arma. Estende a mão aberta.

— Quero olhar essa. Mostre o punho e a lâmina de perto.

Ela aguarda. Não acusa Ana de ter retirado a espada, e a mão continua aberta, à espera da resposta.

⏳ Passam apenas trinta minutos. Os três dias de rotina ainda não transcorrem: a passagem de tempo para diante do pedido de Carla.

🪙 Saldo disponível: 948 cobres. Os 12 confiados a Bruno continuam intactos; sua procura para esta tarde permanece autorizada dentro do acordo, sem nova aprovação de Ana. Ainda não há candidato, limpeza ou contas finais. O prazo do celeiro continua no dia 7.

1. Mostrar a espada de perto para Carla examiná-la, sem entregá-la ainda.
2. Pedir que Carla descreva a espada desaparecida antes de mostrar a arma.
3. — Eu tirei sua espada. (oferecer a devolução)
4. Outra ação (descreva)

Episódio concluído; a sessão permanece aberta.

### Bloco final de retomada — pendências

- T000011 aplicado, revisão 11, S0001 aberta; dia 5 da primavera de K450, 09:25, loc_vila, cena Ana/Carla na rua da praça.
- Decisão em aberto: Carla pede para examinar a espada que Ana carrega. Ainda não sabe quem a retirou, não tomou a arma e não recebeu resposta.
- Espada longa item_espada permanece com Ana; Carla tem bainha vazia e nenhuma arma no inventário. G3 patrulha e G4 localizar a espada ativos.
- Ana: PV 12/12, mana 100/100, saldo disponível 948 cobres. Os quatro obtidos por mentira foram restituídos em T000010; eventos anteriores preservados.
- Bruno: doze cobres vinculados intactos, sem comissão retirada, executor pago ou candidato contratado. G2 e plano ativos, procura na tarde do dia 5, SCH0002 pendente. Autorização de Ana dentro do teto e condições permanece; só exceder o teto pede consulta.
- Quest Ratos no celeiro continua accepted por Ana, progresso zero, recompensa quatro cobres e prazo no dia 7. Celeiro ainda infestado; nenhuma prova ou limpeza.
- Pedido de três dias de rotina não transcorrido: somente trinta minutos antes da interrupção.
- Lobos na mata 1/3; Imposto novo 0/6; Carla quer subir 0/4, conforme recap. Nenhum dia virou neste turno.
- Pendências de ferramenta: aviso NPC_UNARMED e tema ecchi listado no apply, sem ação adicional após as consultas finais.

### Consultas finais integrais

```text
engine status piloto_mestre
A estrada e o celeiro · K450 Primavera 5, 09:25 · rev 11 · Ana em loc_vila

engine recap piloto_mestre
📜 A estrada e o celeiro (piloto_mestre) · mushoku_tensei · revisão 11 · sessão S0001 (aberta)
📆 K450 Primavera 5, 09:25
🧍 Ana (pc_ana) · PV 12/12 · mana 100/100 · 948 cobres · em loc_vila
📍 Cena: loc_vila · manhã · presentes: pc_ana, npc_carla
   Dia 5 às 09:25. Carla percebeu a própria bainha vazia e soube de Bruno apenas que viu Ana com uma espada longa, sem saber a origem. Agora pede a Ana, na rua da praça, para examinar de perto o punho e a lâmina da arma que carrega. Não sabe quem retirou sua espada, não toma a arma nem acusa Ana; aguarda resposta. A tentativa de passar três dias para após trinta minutos, antes dessa decisão. Bruno mantém os doze intactos e a procura para esta tarde, autorizada dentro do acordo.
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo — SM §6, §35):
   a sério: intermediario (agua) → derruba um grupo; incendeia uma casa
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🎞️ Última imagem: A mão aberta de Carla espera diante de Ana; a espada continua com Ana e a bainha de Carla está vazia.
⚠️ MENU EM ABERTO do T000011 · último turno aplicado T000011 (servir igual, sem re-narrar; a escolha do jogador abre o turn new seguinte):
   1. Mostrar a espada de perto para Carla examiná-la, sem entregá-la ainda.
   2. Pedir que Carla descreva a espada desaparecida antes de mostrar a arma.
   3. — Eu tirei sua espada. (oferecer a devolução)
   4. Outra ação (descreva)
🤝 Pendências (memória persistente):
   [5] goal: Ana quer o rank D (M0001)
🧵 Fios vivos:
   Lobos na mata [aventura] 1/3 — uivos à noite
   Imposto novo [politico] 0/6 — arautos na praça
   Carla quer subir [pessoal] 0/4 — treina sozinha
📋 Quests: Ratos no celeiro (accepted)
⚙️ CONFIG: origin=native · starting_power=definido_na_criacao · travel=canonico · heritage=off · pace=acelerado_total (rules/narration.json#pace) · difficulty=narrativa
🔞 tom adulto, sem nível (policies/content.md §2) · escravidão=present (10 cenas sem; ninguém gravado em Vila do Vau) · violência=present (3 cenas sem; em Vila do Vau: fato F0003) · tragédia=present (10 cenas sem; ninguém gravado em Vila do Vau) · desejo com preço=present (10 cenas sem; ninguém gravado em Vila do Vau) · pobreza e fome=present (10 cenas sem; ninguém gravado em Vila do Vau) · crime=present (10 cenas sem; ninguém gravado em Vila do Vau) · preconceito de raça=present (10 cenas sem; ninguém gravado em Vila do Vau) · doença e peste=present (10 cenas sem; ninguém gravado em Vila do Vau) · ecchi de situação=present (10 cenas sem; pela flag)
🎯 Como o autor joga, em toda mesa (agents/author_profile.json; faça sem ele pedir):
   - narre em 3ª pessoa próxima do PC, sempre no presente
   - abra a cena pelo mundo (luz, cheiro, som, gente ocupada no que é dela), nunca recapitulando a ação do jogador (de: a cena e o local no estado)
   - a fala que o jogador dá sai na boca do PC, em travessão, ao pé da letra, um parágrafo por fala, e a NPC responde; nunca «ele diz que…»
   - os NPCs falam e reagem uns aos outros; fala longa em batidas, com a reação de quem ouve no meio, nunca em bloco (de: a voz (profile.voice) e o 🫂 de cada um)
   - o cabeçalho 📍 lugar · 🕰️ dia e período · 📅 agenda no topo de cada turno (de: o 🧭 que o turn new e o turn add imprimem)
   - cada linha do engine (🎲, ⚙️, 💗, 💞, 🌹) entra na narração no ponto da cena em que acontece, uma por linha (de: a saída do check, do roll e do turn add)
   - todo feitiço do PC sai com o nome dito na prosa, estilo anime, no idioma da ficha do PC (padrão inglês, «Fireball»; poder de outra obra, a língua dela: Jujutsu em japonês, o Yhwach em alemão); a sessão zero grava profile.spell_language pela obra do poder (de: profile.spell_language do PC e o --nome do cast)
   - medidas em quilo, grama e metro; nunca libra, pé ou polegada
   - NPC novo com nome curto, no estilo de Mushoku Tensei e medieval (Paul, Hans, Lisa); nada de sobrenome difícil
   - as NPCs agem pela própria vontade, primeiro, e o PC responde; sem trava de bonzinho; desejo nunca é preço nem castigo; na casa do PC, poligamia sem ciúme (de: goals, trajectory, profile e o 🫂 de cada uma (a linha 💗 é direção))
   - na primeira aparição de um adulto com o PC, a idade e a altura; na adulta do gosto do PC, o corpo nomeado e concreto (de: profile.build e o 💗 da ficha)
   - o corpo sai da ficha (medida em cm e mãos) e vira prosa concreta e variada pela luz, pela roupa, pelo gesto e pelo lugar; sem número na prosa e sem repetir as palavras da cena anterior (de: profile.build, profile.body, profile.chest)
   - menu de 3 a 5 opções mais a livre; cada opção sai do que existe no estado: nenhuma pista, side quest, ofício ou pessoa inventados para encher (de: threads, quests, a cena e as fichas)
   - o NPC diz de uma vez o que sabe e o que pede; não guarda metade para depois nem fatia o pedido para virar side quest (de: o knowledge e os goals dele)
   - o poder que vem de outra obra funciona como no cânone dela, sem limite por prudência; o mundo de Mushoku Tensei não entende o que vem de fora (de: a ficha do PC e o cânone da obra)
   - conflito, nêmesis e drama só com causa no estado (um fio, uma decisão de NPC, um evento); o mundo não castiga o PC por ser forte (de: threads, eventos e decisões de NPC)
   - se o modelo não consegue narrar algo, diga no OOC; nunca encubra com recusa, corte ou interrupção de NPC
🎬 DNA da narração (memory/narration_dna.md; estilo e correções desta mesa, leia antes de narrar):
# DNA da narração (SM §42-A)

> Cápsula de ESTILO desta campanha: o que garante que outro agente, numa
> conversa nova, narre do mesmo jeito. Preencher na primeira sessão e
> atualizar quando o estilo se firmar. O recap mostra este arquivo.
> Correção do jogador sobre estilo ou condução desta mesa entra aqui, com o
> turno (o resumo da conversa a perde; este arquivo volta a cada retomada).

## Decupagem típica
(como as cenas abrem, como cortam, extensão por tipo de cena)

## Maneirismos de formatação
(como falas aparecem, como updates mecânicos são exibidos, como o menu é construído)
- Padrão de toda mesa (policies/narration.md §1): o PC conversa. A fala que o jogador dá vai em travessão,
  na boca do PC, um parágrafo por fala, com o NPC respondendo; nunca «ele dita», «ele faz a piada».

## Vozes
(ver profile.voice de cada NPC; aqui, o padrão do narrador)

## Patrono em cena
(como o Deus Exterior entra, se houver)

## Trechos-exemplo reais
(2–3 trechos curtos de cenas já narradas)
🎬 memory/narration_dna.md ainda sem trechos-exemplo: preencha ao fim da sessão (SM §42-A)

engine validate piloto_mestre
✅ campanha válida
⚠️  [NPC_UNARMED] npc_carla está em cena com espada intermediario e nenhuma arma no inventário: o attack recusaria (WEAPON_NOT_CARRIED); grave a que ele tem (item com "weapon" em inventory.carried; espada de treino = improvisada com --nonlethal) (scene.json)
```
