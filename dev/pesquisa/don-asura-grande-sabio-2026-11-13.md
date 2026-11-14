# Don_Asura — Grande Sábio e melhorias de simulação

Pesquisa de 13/11/2026. Diagnóstico e propostas para discussão; nenhuma alteração de campanha, regra ou engine.

## Alcance e método

- Corpus local: T000001–T000101, fichas do Don e do Sábio, configuração, estado do Sábio, fios, agenda, conhecimento do PC e material `gm/` da campanha.
- Há 73 registros com `narrative` não vazia. Essa contagem inclui criação e notas administrativas; não equivale a 73 turnos de jogo.
- Busca automática em todas as narrativas, seguida de leitura dirigida dos casos citados. Não foi uma leitura crítica integral de todas as cenas.
- Etapa inicial: consulta textual. Depois, o autor forneceu um vídeo local e foram inspecionados quadros a partir de 13 segundos; ver suplemento abaixo. Transcrições estão em arquivo não oficial que declara origem Crunchyroll e avisa que nomes dos falantes podem estar incorretos.
- As páginas de transcrição foram recuperadas pelo índice de busca; a abertura direta apresentou erro 520. Os tempos são os do texto indexado, sem conferência audiovisual. Fidelidade visual permanece pendente.
- A obra de referência aqui é o anime. Dados de novel, wiki, jogo licenciado e invenção da mesa não são automaticamente prova do anime.

## Fontes externas utilizadas

1. [Glossário oficial de Tensura](https://www.ten-sura.com/keyword): entradas Grande Sábio, Análise e Avaliação, Voz do Mundo, Gula, Movimento Espacial e Rafael.
2. [E1 — The Storm Dragon, Veldora](https://subs.yakuaru.com/books/that-time-i-got-reincarnated-as-a-slime/page/e1-the-storm-dragon-veldora-oUb): 09:20–11:33, explicação e emprego de análise, Estômago, ervas e minério.
3. [E4 — In the Kingdom of the Dwarves](https://subs.yakuaru.com/books/that-time-i-got-reincarnated-as-a-slime/page/e4-in-the-kingdom-of-the-dwarves-71D): 19:21–19:46, análise e reprodução de espadas com material disponível.
4. [E6 — Shizu](https://subs.yakuaru.com/books/that-time-i-got-reincarnated-as-a-slime/page/e6-shizu-e9Z): 18:39–18:45, Comunicação por Pensamento para transmitir memórias.
5. [E14 — The One Who Devours All](https://subs.yakuaru.com/books/that-time-i-got-reincarnated-as-a-slime/page/e14-the-one-who-devours-all-uwv): 12:07–12:13, delegação de combate; 14:00–14:19, emergência, recálculo e retomada por Rimuru.
6. [E27 — Paradise, Once More](https://subs.yakuaru.com/books/that-time-i-got-reincarnated-as-a-slime/page/e27-paradise-once-more-cJQ): 05:35–05:40, remoção do efeito do álcool; 17:47–17:51, aviso de energia na reação de Shuna.
7. [E35 — Birth of a Demon Lord](https://subs.yakuaru.com/books/that-time-i-got-reincarnated-as-a-slime/page/e35-birth-of-a-demon-lord-GmS): 12:16–13:23, evolução solicitada e respondida; 19:19–21:55, atuação de Rafael na ressurreição.
8. [E36 — The One Unleashed](https://subs.yakuaru.com/books/that-time-i-got-reincarnated-as-a-slime/page/e36-the-one-unleashed-090): retomada após a evolução.
9. [Entrevista com Miho Okasaki e Megumi Toyoguchi — Anime Diet](https://animediet.net/interviews/okasaki-toyoguchi-slime-interview-ax2026): Toyoguchi distingue sua proximidade atual com Rimuru como Rafael daquela do período Grande Sábio. Evidência de interpretação, não catálogo de poderes.

## Achados do Grande Sábio

### GS-01 — A identidade já nasce como adaptação, não como reprodução do anime

**Local:** `entities/characters/npc_grande_sabio.json:16`, `campaign.json#config.patron`, `world/table_rules.json#TR0001`, `gm/sessao_zero_plano.md`.

A ficha o chama de Deus Exterior que viu todos os dados. A regra de mesa identifica a Voz do Mundo com ele e atribui alcance geográfico aos anúncios conforme o marco. O plano de sessão zero registra essas escolhas como decididas com o jogador.

**Referência:** o glossário oficial o identifica como habilidade que dialoga internamente. No E35, ele solicita uma evolução à Voz do Mundo, recebe falhas e prossegue com outra composição. Há duas funções distintas no próprio diálogo.

**Veredito:** divergência comprovada da identidade da obra, documentada como escolha da mesa. Não atribuir sua origem só à atuação do Mestre. Para atender ao pedido atual de fidelidade, preparar uma substituição explícita dessa base; não apagar a história aplicada.

### GS-02 — A correção de aparência não alterou o comportamento recorrente

**Local:** T000043 e `npc_grande_sabio.json#profile.appearance`.

O texto aprovado diz voz interna, sem corpo nem lugar na cena, com interface ocasional. Depois de T000043 há 39 registros com narrativa; 32 mencionam hexágono (82%). T000095 e T000100 ainda o colocam perto do ombro.

**Veredito:** falha comprovada perante a correção da própria campanha. A pesquisa textual não demonstra quais elementos gráficos o anime mostra em cada cena; não declarar que toda geometria de interface é anticanônica.

**Proposta:** apresentar a fala como comunicação interna. Reservar qualquer descrição de interface a referências visuais verificadas. Não substituir o hexágono repetitivo por outro gesto obrigatório.

### GS-03 — Análise social virou certeza sobre conteúdo não demonstrado

**Local:** T000017, T000062, T000097 e T000098.

T000017 registra que a mente de Gustav confirma objetivos, embora o mesmo turno negue leitura de pensamento e a ficha deixe leitura literal para Rafael. T000097 e T000098 dizem que o rei não mente em nada do que ainda vai dizer. T000062 informa uma intenção futura específica como resultado direto de análise.

**Referência:** o glossário descreve Análise e Avaliação por composição, capacidades e quantidade de magículas. O E27 sustenta aviso de energia numa reação; não demonstra detector infalível de toda mentira nem conhecimento de falas futuras.

**Veredito:** extrapolação sem fundamento encontrado nas referências consultadas; há também inconsistência interna no T000017. Não afirmar que todo reconhecimento de emoção é proibido. Tampouco promover leitura mental irrestrita a Rafael só porque a ficha o diz: essa atribuição precisa de evidência própria do anime.

**Proposta:** separar percepção, conclusão e hipótese. Usar como fato o que a capacidade realmente estabelece; informar uma dedução como dedução. Cada modalidade extraordinária exige sua capacidade de origem.

### GS-04 — O Modo Automático mistura assistência, manipulação e controle corporal

**Local:** T000015–T000017, `pc_don.json#abilities.heritage` e `campaign.json#config.patron.intervention`.

Na cena do conselho, o modo repete frases em outras mentes e recolhe informação. A própria campanha também possui um poder separado chamado Magia Mental. A procedência de cada efeito fica confusa.

**Referência:** E14 mostra ordem com objetivo, execução de combate, insuficiência do plano, recálculo e devolução do controle. E6 demonstra transmissão de memórias por Comunicação por Pensamento; isso não demonstra compelir uma confissão.

**Proposta:** separar operação analítica em paralelo, execução de habilidades e controle corporal delegado. Registrar objetivo e escopo autorizados; executar com capacidades e recursos existentes, sem transformar cálculo em aquisição de outra habilidade. Isso pode dar ao modo mais utilidade real e maior fidelidade simultaneamente.

### GS-05 — Rotina da habilidade é tratada como bênção

**Local:** T000086 e T000097, eventos com `blessing.size: pequena`.

Memorizar as listas e preservar uma conversa aparecem como concessões do patrono. Isso enquadra uma função cotidiana como presente ocasional. O estado do Sábio ainda enfatiza responder quando perguntado e guarda contagem de bênçãos.

**Veredito:** mistura comprovada entre habilidade e patrono. A separação já está pedida pelo autor em `dev/achados.md`, entrada de 13/11, leva 154; este relatório acrescenta os exemplos e não abre uma duplicata.

**Proposta:** memória e análise passam a resultados normais da habilidade, com aquisição de conhecimento e referência ao material analisado. Um eventual Deus Exterior independente conserva seu próprio contrato.

### GS-06 — Evolução comprime etapas e troca acontecimentos da obra por marcos genéricos

**Local:** `pc_don.json#abilities.traits[id=predador]`, `gm/festival.json`, T000050.

A ficha identifica Gula e Belzebu no mesmo trecho; o Festival troca Predador diretamente por Gula. Rafael é associado ao primeiro marco maior. Isso foi aprovado como adaptação, mas não reproduz a sequência da referência.

**Referência:** o glossário distingue a evolução de Predador com a habilidade do Orc Lord. No E35, Grande Sábio chega a Rafael mediante integração de Degenerate; Gula evolui a Beelzebub com Merciless.

**Proposta:** ficha por estágio, poderes auxiliares e transformações com suas origens. Transpor os equivalentes necessários ao crossover como adaptação identificada, sem fingir que o anime usa os marcos do RPG. Ciel/Manas e Fator Dragão ficam fora de uma certificação de fidelidade ao anime até pesquisa específica.

### GS-07 — Há uma aplicação canônica forte ausente do uso cotidiano observado

**Local:** a ficha contém Predação, Estômago, Mimetismo e Isolamento. O fio `thread_reino_novo` fala de engenharia e indústria, mas continua como proposta geral. Não encontrei processo de fabricação em curso nos arquivos de estado inspecionados.

**Referência:** E1 conecta análise a ingredientes e poções. E4 mostra análise de uma espada e produção com metal disponível.

**Proposta:** fabricar a partir de material e modelo analisados, com entrada, saída, transformação e propriedade persistentes. Seria conteúdo fiel que altera as ações disponíveis ao Don. A ausência no corpus não prova que o engine seja incapaz de representar a atividade: operações genéricas já permitem persistir itens e consumo.

### GS-08 — A análise aplicada da carcaça não entregou toda a descoberta preparada

**Local:** T000029/E000052, `knowledge/pc_don.json#K0202`, `threads.json#thread_dragao.mystery.revelations[0]`.

O turno conclui a análise da carcaça e entrega o Sopro. O quadro do mistério já tinha uma descoberta material acessível por essa análise. Não encontrei sua entrega no conhecimento atual do PC. O plano posterior de Fator Dragão reforça essa ligação.

**Veredito:** oportunidade concreta de conectar poder, exploração e investigação. O Fator foi planejado depois do turno e não deve ser cobrado retroativamente como obrigação que já existia. A pista inicial, porém, já estava no setup. A identidade dos responsáveis não precisa ser revelada automaticamente junto da evidência material.

**Proposta:** uma análise tem resultados definidos pelo objeto real e pela capacidade usada. Entrega descobertas e usos aplicáveis, além de recompensa, sem depender de nova pergunta sobre cada propriedade já coberta.

## Melhorias gerais derivadas desses casos

### RPG-01 — Referências utilizáveis de poderes externos

Cada poder recebe referência da versão da obra, episódio/tempo, efeitos demonstrados, dependências e adaptações aprovadas. O Mestre carrega só o estágio e a aplicação pertinentes. Evita a situação atual em que `canon` cita genericamente anime e vários volumes, sem provar a propriedade específica.

Primeiro caso: Sábio, Predador, Gula, Rafael e Beelzebub em registros distintos. Não construir uma biblioteca enorme antes de testar se isso melhora uma sessão.

### RPG-02 — Processos persistentes de descoberta e produção

Modelo reaproveitável para análise, pesquisa, fabricação e serviço delegado: objeto, responsável, meios, insumos, andamento quando necessário, resultado e quem o conhece. Não impor duração a processos que o poder realiza instantaneamente. Processamento Paralelo precisa poder coexistir com viagem e conversa.

Primeiro conteúdo para a Don: modelos de objetos e materiais já existentes em Asura, com aplicações de oficina e infraestrutura. Não transplantar automaticamente metais e plantas de Tensura para o cânone de Mushoku.

### RPG-03 — Ensino com resultado observável

T000101 termina no treino com Erik: Don é Deus-Norte Deus, Erik Intermediário. O valor da cena está no que o primo pode aprender e no efeito da convivência. A vitória trivial não precisa de adversário inflado.

Implementação proposta: identificar uma técnica ou correção concreta, acompanhar aprendizagem pelo sistema de treino existente e mostrar depois Erik usando o que adquiriu. O Sábio pode apoiar análise quando a referência e as capacidades permitirem. Não prometer promoção por uma aula.

### RPG-04 — Política apoiada em compromissos e recursos concretos

As listas de Lena em T000086/T000095 já oferecem matéria de jogo: informações têm data e um compromisso mudou. Registrar compromissos identificáveis, partes, objeto, condição e validade tornaria negociação, delegação e acordos mais verificáveis. Usar primeiro as casas e agentes já existentes.

O poder do Don deve modificar as alternativas das pessoas que o conhecem. Medo, apoio, acomodação e negociação podem ser resultados; nem toda melhoria precisa criar oposição ou punir uma vitória.

### RPG-05 — Verificar efeito semântico, além da presença de fala

`engine/apply_narrative.py#_sage_voice` confere presença de fala/nome/rótulo e registra os gatilhos como ditos; não demonstra que cada análise gerou a informação e a consequência corretas. Essa checagem protege presença textual, não fidelidade ao anime.

Além disso, `_check_copy` aceita como evidência de ter visto alguém um item de conhecimento com `about` dessa pessoa. Isso não equivale necessariamente a observar uma técnica. O contrato da capacidade precisa dizer qual aquisição está sendo representada. É um risco da validação lida, não um abuso demonstrado na Don.

Proposta: verificar entradas e saídas de capacidades nos casos representáveis; avaliar voz, utilidade e fidelidade numa revisão com referências, sem adicionar expressões obrigatórias a cada turno.

## Primeiro teste útil após implementar

Usar cópia isolada da Don, com o estágio correto do Sábio, e estado inicial congelado. Não alterar a mesa real.

1. Pedido de análise de um objeto e fabricação a partir dele: referência E4; o resultado precisa existir e consumir os insumos correspondentes.
2. Análise em paralelo durante outra atividade: verificar continuidade e entrega após retomada de chat.
3. Situação social: testar o que o poder percebe e o que ainda depende de dedução, comunicação ou outra habilidade.
4. Delegação de combate pelo jogador: referência E14; verificar uso efetivo das capacidades e devolução do controle no escopo autorizado.
5. Aula ao Erik: observar aprendizagem e uso posterior sem escalar um oponente para acompanhar o Don.

O jogador recebe a situação e joga por seu interesse. O auditor recebe as referências e verifica o que apareceu como ação nova, consequência persistente e comportamento reconhecível. Separar erro de regra, divergência da obra, conteúdo ausente e condução. Resultados de dados permanecem os rolados; uma falha legítima não torna a implementação ruim.

Critério de conclusão: o agente consegue executar essas funções a partir dos arquivos, em outro chat, preservando escolhas do jogador e sem precisar de correções recorrentes sobre como o Sábio deveria funcionar.

## Suplemento visual fornecido pelo autor

Arquivo: `C:/Users/Daniel/Downloads/YTDown.com_YouTube_Media_mZzn0AcbQcI_Great-Sage-evolves-to-Raphael-That-Time-I-Got-Reincarnated-as-a-Slime_001_1080p.mp4`.
SHA-256: `93DB38AD375223372D49E327176701F6BFBAD88B8E1EBE2E892CC7CEFB394262`.
Duração: 55,124 s; 1920×1080. Inspeção de 24 quadros únicos entre 13 e 54 s, com maior densidade nas transições. Não houve escuta direta do áudio. Há introdução e marcas do editor do clipe; a observação se refere a esse trecho, não a toda aparição do Sábio no anime.

- 15–19 s: profundidade escura azul-esverdeada, núcleo branco, círculos e linhas convergentes, molduras e inscrições sobrepostas; a composição ocupa a imagem.
- 22–29 s: alternância entre reinício e falha, com forte vermelho e distorção cromática.
- 31–38 s: as imagens de tentativa se multiplicam em mosaicos, com muitos processos representados simultaneamente.
- 43–49 s: concentração da luz, transição para âmbar/dourado e novo emblema de evolução.
- 52–54 s: representação do corpo de Rimuru sobre a composição dourada; não prova materialização de um segundo corpo independente na sala.

**Lição de descrição:** a força visual está no espaço interno de processamento, na sobreposição e na mudança de estado. A imagem do hexágono acompanha uma composição muito maior; não fundamenta tratar o Sábio como pequeno objeto que flutua ao lado do protagonista em cenas comuns.

**Proposta de linguagem, não fato de campanha:** na rotina, a voz responde de dentro; uma análise importante pode ser apresentada como planos de informação que se abrem e se reorganizam; uma evolução pode ocupar a percepção com sua própria sequência visual. A frequência e a forma dessas imagens não são deduzidas de uma cena excepcional.

O mapa ampliado de Grande Sábio, Rafael, Ciel, Voz do Mundo e Festival está em [tensura-assistentes-voz-festival.md](tensura-assistentes-voz-festival.md). Ele também separa candidatos a achado de decisões de adaptação e de pontos sem prova suficiente.
