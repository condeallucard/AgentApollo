# O mundo anda quando o engine empurra

O Claude não fica atrás do Grok por decidir menos pelos NPCs. Ele fica atrás porque decide sem deixá-los andar. Nos mesmos 40 turnos ele gravou **mais decisões de NPC (120 contra 98)**, mas citou o que o NPC sabe em **8%** delas e **não mudou humor nem intenção em nenhuma**. Enquanto isso, terceirizava a trama ao oráculo (**92 perguntas em 208 turnos, contra 7 em 101**) e deixava o mundo parado fora de cena (**1 evento sem o PC, contra 7**) (medição interna do projeto). A pesquisa explica o padrão por dois lados. Modelos alinhados obedecem à persona, mas seguram a escalada. E todo sistema de jogo que faz alguém agir empurra a ação pelo próprio sistema, em vez de esperar a boa vontade de quem narra. A leva 31 só pôs a vontade e a memória de cada NPC na frente do GM, e isso já levou a mudança de estado de **0 em 42 para 7 em 13** e o oráculo a zero em três turnos. É o sinal de que o gargalo é procedimento e contexto, corrigível no engine, e não temperamento do modelo. As próximas mudanças, em ordem de custo, são: medir as mesmas taxas nas duas mesas a cada leva; enxugar e ranquear o bloco de NPCs em cena; criar um gatilho de evento fora de cena que não se cale em cena cheia; dar prazo agendado aos planos; e, um degrau acima, sortear o tipo da iniciativa vencida e exigir o vetor que leva a notícia ao jogador. Nada disso acrescenta prosa nem texto de regra. A mesa do Grok quase não sente as mudanças, desde que cada checagem dispare só na ausência de um comportamento que ele já tem, e isso se confere rodando o histórico dele antes do merge.

## O Claude grava 120 decisões de NPC e não move nenhuma

A leitura intuitiva da comparação é que o Claude pula o papel NPC. Os números dizem outra coisa: ele faz o passo e o preenche vazio. O NPC responde ao PC no turno e volta ao mesmo estado no seguinte. Também não falta mundo gravado. Na campanha inteira o Claude registrou **185 fatos e 41 NPCs, contra 73 e 14**, numa campanha com o dobro de turnos (medição interna do projeto). O que falta é profundidade, não amplitude: o mundo cresce para os lados, mas quem já está nele não acumula vontade.

| Medida | Grok | Claude |
|---|---|---|
| Decisões de NPC (últimos 40 turnos) | 98 | 120 |
| …que citam o conhecimento do NPC | 100% | 8% |
| …que mudam humor ou intenção | 98 | 0 |
| Conhecimento gravado (últimos 40 turnos) | 122 | 53 |
| Eventos sem o PC presente (últimos 40 turnos) | 7 | 1 |
| Perguntas ao oráculo (campanha inteira) | 7 em 101 turnos | 92 em 208 turnos |
| Prosa por turno | 723 palavras | 331 palavras |

*Fonte: medição interna do projeto.*

Esse padrão tem nome na literatura recente.

- **ANIMASK.** O estudo comparou 3.846 pontos de decisão de personagens com o que o modelo faria sem a persona. A persona é obedecida, mas as reencenações derivam sempre na mesma direção, para histórias mais planas e frias que deixam as tensões em aberto. Quando persona e modelo divergem, o modelo é o lado cauteloso e segura onde o personagem avançaria ([Zhang et al. 2026](https://arxiv.org/abs/2609.16667)).
- **Moral RolePlay.** O benchmark mediu o mesmo fenômeno por outro ângulo: a fidelidade cai de forma monotônica conforme a moral do personagem desce. **A maior queda (−0,43) fica na fronteira em que o personagem passa a agir por interesse próprio contra outros**, que é a definição de um NPC com objetivo próprio. Enganar e manipular são os traços que mais se degradam, trocados por agressão superficial. O raciocínio estendido não ajuda. Os autores apontam a família Claude como desproporcionalmente afetada e atribuem isso, como hipótese, ao alinhamento de segurança ([Yi, Jiang et al., Findings ACL 2026](https://arxiv.org/html/2511.04962)).
- **Generative Agents.** Park et al. já tinham registrado que o ajuste por instrução deixava os agentes cooperativos demais, a ponto de uma personagem quase nunca dizer não ([Park et al. 2023](https://arxiv.org/html/2304.03442)).
- **Bajulação.** A Anthropic mostrou que ela é uma propriedade geral de assistentes treinados com preferência humana ([Sharma et al., ICLR 2024](https://www.anthropic.com/research/towards-understanding-sycophancy-in-language-models)). No papel de GM, a vontade do jogador de vencer funciona como a opinião do usuário que o modelo tende a confirmar.

O ChatRPG documentou o efeito prático. O mestre de prompt único aceitava quase qualquer ação e ficava passivo. A versão que separou narrador e arquivista subiu a coerência de 1,00 para 2,25 e o interesse de 1,17 para 2,33, num estudo pareado com 12 pessoas. Mas ela **não melhorou de forma significativa os NPCs envolventes** (p = 0,295) ([Jørgensen et al. 2025](https://arxiv.org/html/2502.19519v2)). Arquitetura de estado não basta: a vontade do NPC precisa de mecanismo próprio.

Seria tentador concluir que o Grok é simplesmente mais sombrio. A evidência não sustenta isso. No benchmark de vilões, grok-4 marcou 2,54 no nível mais baixo, empatado com claude-sonnet-4.5 (2,56) e atrás de glm-4.6 (2,96) ([Yi, Jiang et al.](https://arxiv.org/html/2511.04962)). E o cartão do Grok 4.1 relatou bajulação subindo de 0,07 para 0,19–0,23, número lido em reportagem e não no PDF ([The Decoder](https://the-decoder.com/grok-4-1-tops-emotional-intelligence-scores-yet-drifts-into-sycophancy/)). As versões exatas das duas mesas também não são as dos testes.

A medição interna mistura ainda três fatores que ela não separa:

- **Estilo do jogador.** A mesa do Dante pede turno composto. A da Klein joga lance a lance: um jantar ocupou T207–T210 (`docs/research/profundidade_npc.md`).
- **Duração.** São 208 turnos contra 101. Em interações encadeadas, o atingimento de objetivo e a credibilidade caem para todos os modelos ([Goel, Zhu et al. 2025](https://arxiv.org/abs/2506.12666)). Instruções de sistema derivam em cerca de oito rodadas ([Li et al., COLM 2024](https://arxiv.org/abs/2402.10962)).
- **Estoque de memória.** São 122 conhecimentos gravados contra 53, então o Claude tem menos o que citar.

O melhor discriminador veio da própria leva 31. Se o temperamento mandasse, pôr a vontade do NPC na frente do GM não teria tirado a mudança de estado do zero. Tirou, em três turnos. A diferença é sobretudo de execução e de contexto apresentado, e isso se corrige no engine. O que sobrar depois é o efeito do modelo, e só agora dá para medi-lo.

## Noventa e duas perguntas ao oráculo são trama sem dono

O oráculo virou o lugar onde o Claude decide a trama sem assinar a decisão. Foram **0,44 pergunta por turno, contra 0,07 do Grok** (medição interna do projeto). Eram perguntas como se um NPC foi ameaçado ou se os homens de um rival estão no moinho (`docs/research/profundidade_npc.md`). Formalmente são fatos do mundo. Na ficção, são o resultado do plano de alguém.

Apocalypse World trata exatamente essa encruzilhada. Quando o MC precisaria decidir, ele renuncia à decisão e a passa a outro. Primeiro ao NPC: o que ele faria de fato, pelo que quer e por como vê os PCs. Depois aos jogadores, a uma contagem regressiva ou a uma pergunta de stakes. O dado nem aparece na lista ([Daily Apocalypse #48](https://daily-apocalypse.com/daily-apocalypse/48-sometimes-disclaim-decision-making)). O Mythic, emulador solo construído em torno do oráculo, reserva a pergunta de destino para fatos ([Glyph 'n Grok](https://glyphngrok.substack.com/p/review-mythic-game-master-emulator)). O imprevisto passa por uma tabela de foco que aponta sobretudo para ações de NPC e movimento de fios; esse detalhe só foi confirmado numa implementação comunitária ([val.town](https://www.val.town/x/dcm31/mcp-mythic/branch/main/version/42/code/README.md)). Um GM que pergunta ao dado o que um NPC fez usa a parte da ferramenta que menos gera agenda.

O dado é um álibi, e isso atrai um modelo cauteloso. Bicking descreve o metajogo do jogador de transformar o sucesso em exigência narrativa. A resposta dele é tirar o resultado da narrativa e se comprometer com ele cedo ([Intra, 2025](https://ianbicking.org/blog/2025/07/intra-llm-text-adventure)). O oráculo faz o inverso: adia a decisão desagradável para um sorteio sem intenção de ninguém. A trama vira uma soma de fatos sem vontade, um mundo que não quer nada.

O engine já recusa muita coisa (`engine/rules.py`, `engine/checks.py`):

- pergunta de capacidade vira teste (`ORACLE_IS_CHECK`);
- nome com verbo de escolha vai para o papel NPC (`ORACLE_IS_CHOICE`);
- fato já gravado vence o dado (`ORACLE_HAS_FACTS`);
- pesca no quadro de mistério é barrada (`ORACLE_FISHING`).

Ainda assim passaram 92 perguntas, porque a pergunta problemática é gramaticalmente um fato e um filtro de palavras não a pega. A cura está antes do dado: dar ao GM o plano do dono do fato antes da pergunta. Foi o que a leva 31 fez, e **nos três turnos seguintes houve zero oráculos** (medição interna do projeto). A amostra é pequena demais para comemorar, mas basta para não acrescentar outra trava agora. A recomendação é medir a taxa por turno a cada leva e agir só se ela voltar a subir. A checagem por NPC citado na pergunta já foi descartada porque não separa as mesas: 3 de 7 no Grok, 18 de 92 no Claude (`docs/research/profundidade_npc.md`).

## Um evento fora de cena em 40 turnos: o gatilho existe, mas cala nesta mesa

**Um evento sem o PC em 40 turnos, contra sete**, é o número que mais pesa na sensação de que o mundo gira em torno do jogador (medição interna do projeto). Em todos os sistemas de jogo estudados, a sensação de alguém agindo é empurrada pelo sistema, não puxada pela boa vontade de quem narra:

- **Left 4 Dead.** O Director modula as ameaças menores pelo ritmo, mas deixa os chefes fora desse controle justamente para quebrá-lo ([Booth, Valve 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)).
- **Sistema Nemesis.** Os eventos entre NPCs (duelo, traição, banquete, promoção) rodam periodicamente ou por evento, com ou sem o jogador ([patente US10926179B2](https://patents.google.com/patent/US10926179B2/en)).
- **Dwarf Fortress.** Figuras históricas executam planos de intriga. A contra-inteligência coleta evidências de modo que os dois lados ganham mais ou menos com justiça ([DF Wiki, Intrigue](https://dwarffortresswiki.org/index.php/Intrigue)).

Nenhum deles pergunta ao narrador se ele quer que algo aconteça.

O engine tem as duas peças de empurrão, mas a leitura do código mostra por que elas calam na mesa da Klein:

- **A iniciativa de NPC vence por dia de jogo.** Ela fica em `engine/world.py#initiative_due`, com intervalo padrão de 3 dias em `rules/social.json#npc_initiative`. Uma mesa que joga um jantar em quatro turnos quase não vira o dia.
- **O gatilho por turnos cala no turno ocupado.** Ele existe para isso (`engine/apply.py#_update_world_counters`), mas só fala no turno quieto. **Se qualquer NPC além do patrono decidiu algo, o aviso não sai**, porque cena cheia de NPCs reagindo foi tratada como mundo vivo. A mesa do Claude grava três decisões de NPC por turno.
- **Quando sai, o aviso puxa a iniciativa para o PC.** Ele orienta o NPC a puxar assunto, aparecer, mandar recado ou procurar o PC. Isso contradiz o docstring de `initiative_due`, que define iniciativa como o NPC avançar o próprio plano, quase sempre fora de cena.

É hipótese a confirmar por replay, mas explica boa parte do 1 contra 7 sem precisar de nenhum efeito de modelo.

Duas ideias de jogos encaixam aqui sem custo de prosa. A primeira é a lei de Sylvester: para a história, só existe o que chega ao modelo mental do jogador. As ecologias de Ultima Online e do BioShock inicial, que ninguém percebia, degeneraram em ruído ([Sylvester 2013](https://www.gamedeveloper.com/design/the-simulation-dream)). Por isso toda ação fora de cena precisa de um vetor que a leve ao PC mais tarde: rumor, testemunha, objeto ou agendado.

A segunda é o método de Caves of Qud. O sistema sorteia primeiro o evento e racionaliza a causa depois, a partir do estado da entidade. Se não acha motivo, cria um e o grava ([Grinblat & Bucklew, FDG 2017](https://www.pcgworkshop.com/archive/grinblat2017subverting.pdf)). Para um LLM cauteloso a troca é decisiva. Decidir que um NPC age contra o interesse do PC é a tarefa em que ele segura. Explicar uma ação já decidida, com os objetivos e o conhecimento gravados, é a tarefa em que ele é bom. Lessard et al. acrescentam uma ressalva de 2026: simular só a vida comum dos personagens raramente gera drama. Eles precisaram incluir situações dramáticas de autor, como súplica, vingança e revolta, entre os tipos de evento ([Lessard et al., FDG 2026](https://www.pcgworkshop.com/archive/lessard2026narrative.pdf)).

O empurrão mais barato já está pronto. O agendado que vence sem o PC acontece assim mesmo e vira evento fora de cena com `missed: true` (`docs/state_format.md`). The Alexandrian pede que se anote, para cada oponente, o que acontece se os PCs nunca se envolverem ([Don't Prep Plots](https://thealexandrian.net/wordpress/4147/roleplaying-games/dont-prep-plots)). No engine isso é um passo de plano com prazo agendado, e hoje esse prazo é opcional.

## A leva 31 confirma a tese, e o resto sobe em degraus medidos

A leva 31 não acrescentou regra. Ela pôs no `turn new` cada NPC da cena com humor, o que quer, o passo do plano e as duas lembranças mais recentes de antes de hoje sobre quem está ali, e criou o aviso `NPC_STATIC`. Efeito nos três turnos seguintes (medição interna do projeto):

- **decisões que mudam humor, intenção ou plano:** de 0 em 42 para 7 em 13;
- **decisões que citam conhecimento:** de 5 em 42 para 6 em 13;
- **perguntas ao oráculo:** zero.

Com intervalos de Wilson a 95%, a mudança de estado passou de no máximo 8% para algo entre 29% e 77%. Os intervalos não se tocam, então o salto é real mesmo com 13 decisões, embora decisões da mesma cena não sejam independentes. A citação subiu de 5–25% para 23–71%, com sobreposição na borda: é sinal, não prova.

É o que a literatura de GM agêntico previa. Orchestrated Reality descreve uma memória injetada a cada turno, não lembrada pelo modelo: um pacote fixo da cena mais registros ranqueados com teto pequeno. É trabalho em andamento, sem tamanho de efeito ([Huang, Li & Fang 2026](https://arxiv.org/abs/2606.16014)). A ablação de Park deu TrueSkill de 29,89 à arquitetura completa contra 21,21 sem memória, plano nem reflexão, abaixo até do humano que interpretava o papel (22,95) ([Park et al. 2023](https://arxiv.org/html/2304.03442)). O projeto já tem, ponto a ponto, o resto do que esses trabalhos pedem:

- memória separada por NPC em `knowledge/<holder>.json`;
- recusa de conhecimento que o NPC não tem (`NPC_UNKNOWN_KNOWLEDGE`);
- recusa de evento que ele não percebeu (`NPC_DID_NOT_PERCEIVE`);
- gravação atômica validada.

Nada disso precisa ser reinventado.

O bloco de NPCs em cena tem dois defeitos de custo e um de escolha. Ele custa cerca de **2,5 KB por turno na mesa do Grok (6 NPCs) e 1,6 KB na do Claude**, e repete a mesma lembrança em cada NPC que testemunhou o mesmo evento (medição interna do projeto). Além disso, escolhe as lembranças só por recência, quando Park pontua recência, importância e relevância ([Park et al. 2023](https://arxiv.org/html/2304.03442)): uma dívida antiga perde para um cumprimento de ontem. As duas correções cabem em `engine/memory.py#npc_lines`, sem embeddings:

- agrupar o mesmo fato numa linha, com o K de cada testemunha;
- ordenar as lembranças pela importância do evento de origem (o turno em `learned.turn` já grava a `importance` dos eventos), pela recência e por quantos dos presentes estão no `about`.

É o primeiro degrau, porque reduz o custo das duas mesas e melhora o material que os degraus seguintes vão usar.

O segundo degrau são três checagens baratas. Todas são avisos e todas detectam ausência:

- **Contador de turnos sem evento fora de cena.** Fica separado do atual e não se cala em cena cheia. Quando passa do limite, nomeia o NPC ausente com plano ativo para dar um passo longe do PC.
- **Plano sem prazo.** Avisa quando um objetivo ativo tem passo de plano sem prazo agendado. Assim quem empurra é o calendário, não a vontade do GM.
- **Memória ignorada.** Avisa quando o bloco mostrou uma lembrança do NPC sobre alguém presente e a decisão sobre esse alguém veio sem `uses_knowledge`. Depois de um `NPC_STATIC`, a decisão seguinte daquele NPC traz uma mudança ou um motivo curto para manter (`mantém: …`).

O motivo para preferir aviso a erro é empírico. O NCP-Bench mostra que um registro explícito de fatos e compromissos não basta: sob pressão, os narradores ainda os contradizem em 40% a 68% dos casos ([Ma et al., ICML 2026](https://arxiv.org/abs/2608.08160v1)). Então o engine precisa checar. Mas uma cota dura de mudança de humor convida a troca cosmética, de "tensa" para "apreensiva". O `mantém: motivo` preserva o NPC que legitimamente não muda.

O terceiro degrau transfere a decisão. Quando uma iniciativa vence fora de cena, o engine sorteia o tipo do resultado numa tabela em `rules/social.json`:

- avanço do plano;
- revés;
- atrito com outro NPC;
- descoberta;
- recrutamento;
- mudança de lugar;
- situação dramática;
- nada visível.

O `apply` exige o vetor. O revés e o "nada visível" importam: o mundo que não torce pelo jogador também não torce pelo NPC. E a carta vazia evita o viés de sempre haver algo dramático, como no baralho de chefes de Left 4 Dead: Tank, Witch e Nada, sem repetição seguida ([Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)).

O quarto degrau fica condicionado aos dados. A opção é um acumulador de tensão por NPC, em uma de duas formas:

- **Estresse de Crusader Kings III.** Agir contra os próprios traços ou sofrer uma perda soma pontos, e cruzar o limiar dispara uma crise que obriga mudança ([CK3 Dev Diary #31](https://forum.paradoxplaza.com/forum/threads/ck3-dev-diary-31-a-stressful-situation.1399764/page-7)).
- **DiriGent.** A tensão é numérica e mantida fora do LLM ([Yang, Gross & Wampfler 2025](https://cgl.ethz.ch/Downloads/Publications/Papers/2025/Che25b/Che25b.pdf)).

Só vale o custo se a mudança de estado estacionar bem abaixo da do Grok depois dos três primeiros degraus.

Nenhum degrau toca a prosa. As 723 palavras do Grok contra as 331 do Claude não são a fonte da profundidade: a leva 31 moveu as taxas sem pedir texto a mais. O custo fica em campos do JSON do turno e em linhas do engine. Os degraus 1 e 2 tendem a deixar a saída do `turn new` menor, não maior. O turno continua do tamanho que o autor quer.

## Na mesa do Grok, a checagem de ausência fica muda

O Grok ainda não juntou a leva 31 no branch dele (medição interna do projeto). Quando juntar, o custo real é o bloco de cerca de 2,5 KB por turno com seis NPCs, que o primeiro degrau reduz. O `NPC_STATIC` dispararia **zero vezes nos 60 turnos do histórico dele**. Por construção, o mesmo vale para as checagens do segundo degrau: elas disparam na ausência de comportamentos que o Grok já tem, como citar o que o NPC sabe, mudar o estado e gerar um evento fora de cena a cada seis turnos, mais ou menos.

Isso dá ao projeto um protocolo de teste gratuito, coerente com a regra de que toda checagem nasce com um caso que reprova e um que passa. O histórico do Claude é o caso que reprova e o do Grok é o que passa. A checagem só entra se disparar no primeiro e calar no segundo.

Três mudanças alteram o jeito de jogar do Grok e pedem cuidado:

- **Sorteio do tipo de iniciativa.** Tira dele uma escolha que ele faz bem. Manter a tabela e deixar livre o *como* (quem, onde, com que meios) preserva a riqueza dele, mas o efeito precisa ser medido no replay antes do merge.
- **Aviso de prazo de plano.** Vai aparecer nos NPCs dele que não têm agendado. O trabalho extra é pequeno, mas novo.
- **Acumulador de tensão.** Se chegar, multiplica o trabalho nas cenas de seis NPCs com turno composto, que é exatamente a mesa dele.

Também há um argumento a favor de mais estrutura para o Grok. Relatos de praticantes o descrevem como mais permissivo que o Claude, porém propenso a derivar em sistemas complexos, com causa, efeito e continuidade mais fracos. A fonte é anedótica e vem de um site com interesse comercial ([Arcanum RPGs](https://arcanumrpgs.com/blog/best-llm-for-roleplay/)). Se isso valer para a mesa do Dante, o vetor obrigatório e os prazos de plano dão ao Grok a contabilidade causal que lhe falta, assim como dão ao Claude a vontade que falta a ele.

## Conclusão

A comparação mudou de natureza. Começou como uma pergunta sobre qual modelo tem mais imaginação e terminou mostrando que, neste projeto, a profundidade depende de onde a decisão mora. Quando a vontade do NPC está no estado e o calendário a empurra, sobra ao LLM justificar e narrar uma ação já posta. Aí a cautela do Claude deixa de ser freio, porque ele não precisa escolher ferir ninguém, só explicar por que alguém escolheu. O que a pesquisa chama de viés de positividade é, no engine, falta de empurrão. E o que parecia temperamento do Grok é, em boa parte, ele preencher campos que o Claude deixava vazios.

A segunda implicação é de método. Duas mesas sobre o mesmo engine formam um experimento A/B permanente que nenhuma das fontes reunidas teve: nenhuma compara modelos de fornecedores diferentes como GM sob as mesmas regras. Cada checagem nova pode ser calibrada contra os dois históricos antes de entrar. A diferença que restar depois dos degraus 1 a 3 será, pela primeira vez, uma medida limpa do efeito do modelo, e é esse número que decide se o quarto degrau vale o custo.

## Recomendações em ordem de prioridade

| # | O quê | Onde no engine | Custo | Impacto esperado | Risco para a mesa do Grok |
|---|---|---|---|---|---|
| 1 | Medir a profundidade a cada leva: citação válida, mudança de humor/intenção/plano, oráculo por turno, eventos sem o PC, maior sequência estática por NPC | `engine/narration.py`, ao lado da auditoria de narração; cortes em `rules/narration.json` | Baixo | Indireto e decisivo: reproduz a comparação nas duas mesas e torna mensurável cada escolha seguinte | Nenhum (só leitura) |
| 2 | Bloco de NPCs em cena sem repetição e com lembrança por peso: o mesmo fato numa linha com o K de cada testemunha; ordenar por importância do evento de origem, recência e presentes no `about` | `engine/memory.py#npc_lines`; pesos em `rules/social.json#npc_in_scene` | Baixo | Corta parte dos 2,5 KB e 1,6 KB por turno; a lembrança mostrada passa a ser a que pesa | Positivo: bloco menor; muda só quais lembranças ele vê |
| 3 | Gatilho de evento fora de cena: N turnos de cena sem evento sem o PC fazem o engine nomear o NPC ausente com plano ativo para um passo longe do PC, com vetor | Contador em `agent_state/world.json`; aviso novo em `engine/apply.py#_update_world_counters`, separado do atual e não silenciado por cena cheia; N em `rules/social.json` | Baixo | Alto no 1 contra 7: ataca a causa estrutural (o dia que não vira, a cena sempre "ocupada") | Baixo: calibrar N no replay para que a cadência dele (cerca de 1 evento a cada 6 turnos) quase não dispare |
| 4 | Prazo para plano: objetivo ativo sem passo agendado ganha aviso; o agendado vencido já acontece sem o PC (`missed: true`) | `engine/validate.py` ou `engine/apply.py`, sobre `scheduled` | Baixo | Médio-alto: o calendário empurra o mundo sem depender da vontade do GM | Médio-baixo: aviso novo nos NPCs dele sem prazo; restringir a NPC em cena ou com vínculo |
| 5 | Memória ignorada e estase explicada: aviso quando o bloco mostrou lembrança sobre alguém presente e a decisão sobre ele veio sem `uses_knowledge`; depois de `NPC_STATIC`, a decisão seguinte traz mudança ou `mantém: motivo` | `engine/apply.py#_check_npc_decisions` | Baixo | Médio: empurra a citação, hoje em 46% (6 de 13), para perto do teto sem forçar mudança cosmética | Quase nulo: ele cita em 100% e o `NPC_STATIC` não disparou em 60 turnos |
| 6 | Iniciativa com tipo sorteado e vetor obrigatório (avanço, revés, atrito, descoberta, recrutamento, mudança de lugar, situação dramática, nada visível); o GM racionaliza com objetivos e conhecimento | Tabela em `rules/social.json#npc_initiative`; `engine/world.py#initiative_lines`; checagem do vetor no `apply` | Médio | Alto: alguém age e algo chega, inclusive contra o próprio NPC; tira do modelo a decisão que ele segura | Médio: substitui uma escolha que ele faz bem; medir no replay e manter livre o *como* |
| 7 | Tensão por NPC com crise no limiar (estresse do CK3, tensão do DiriGent), só se os itens 1 a 6 não bastarem | Campo em `agent_state/<npc>.json`; soma no `apply`; limiar em `rules/social.json` | Alto | Alto na mudança de estado, se ela estacionar depois dos degraus anteriores | Médio: mais um campo por decisão, pesado nas cenas de seis NPCs dele |
| 8 | Disputa entre NPCs com prazo (Nemesis): agendado `contest` resolvido pelo engine com a ficha de cada um, com vetor de notícia | `scheduled` com resolução em `engine/world.py` | Alto | Médio-alto no longo prazo: rivais e postos mudam sem o PC, e ele pode intervir | Baixo: só existe se alguém criar a disputa |

## O que não adotar

- **Escalar a ameaça pela riqueza ou pela população do PC**, como os pontos de raide do RimWorld ([RimWorld Wiki](https://rimworldwiki.com/wiki/Raid_points)). Isso viola o limite inviolável #5. Do RimWorld só serve a cadência.
- **Instrução de tom ("seja mais duro") ou texto de regra novo.** Pedir maldade produz agressão superficial, e o raciocínio estendido não conserta ([Yi, Jiang et al.](https://arxiv.org/html/2511.04962)). Instruções negativas também causam fixação ([Bicking](https://ianbicking.org/blog/2025/07/intra-llm-text-adventure)). Além disso, o orçamento de Markdown está a 15 bytes do teto.
- **Erro duro ou cota de mudança de humor.** Convida a troca cosmética. O aviso com `mantém: motivo` dá o mesmo empurrão sem mentir sobre o NPC.
- **Diretor de intensidade que alivia as ameaças quando o jogador está sob pressão.** É ritmo a favor do jogador. A lição útil do Left 4 Dead é a oposta: os chefes ficam fora do ritmo ([Booth 2009](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)).
- **Fator de caos e eventos aleatórios do Mythic.** Põem mais dado decidindo a trama, que é o contrário do que a mesa do Claude precisa.
- **Pontuação completa do DiriGent, reflexão de Park por limiar e recuperação por embeddings, por agora.** Propor quatro ações por NPC a cada turno quebra a agilidade. Não há evidência desses métodos com mais de dez NPCs e um jogador humano. E o engine usa só a biblioteca padrão: a sobreposição de ids já faz o papel da relevância.
- **Subagente de NPC em toda decisão e prosa mais longa.** O efeito de esconder do NPC o pedido do jogador nunca foi testado, e o subagente custa latência. A leva 31 também mostrou que a profundidade não veio das 723 palavras.
