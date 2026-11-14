# Achados de engenharia — abertos

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito. Todo achado leva a etiqueta de quem o resolve (decisão do
> autor, 2026-10-31): **[DEV]** (engine, regra, teste: o Dev) ou **[Design]**
> (condução e narração do Mestre: o Designer responde). Achado de simulação leva também **SEM_SISTEMA** (falta
> procedimento para resolver ou gravar a ação) ou **SISTEMA_RASO** (há procedimento, mas o alcance, o custo ou a
> consequência saem de número ou decisão arbitrária do Mestre); fracasso por dado, oposição ou recurso não é achado.
>
> **Aqui só ficam achados abertos.** Achado novo entra no **fim** da lista.
> O Dev, ao resolver um, tira daqui e põe no topo de `dev/achados_feitos.md`
> com o commit; o jogo nunca escreve lá.

## Abertos

> **Série AM-20261111 (auditoria do Codex), decidida com o autor em 12/11.** Feitos: 02, 03, 04, 08, 09 e 10 (leva 144)
> e 05 (Designer), em `dev/achados_feitos.md`. Seguem abertos: 01 (medir antes, no próximo piloto com check de capacidade
> falho fora de combate) e 07 (espera uma liquidação real). O 06 fechou como etiqueta (cabeçalho deste arquivo). O texto original
> da série está no commit `e0868f5d`.

> **Estado dos abertos (14/11, leva 161).** Esperam o playtest P01–P12 (`dev/playtest/prompt-leva-e-codex.md`), que
> mede se o que foi feito nas levas 157–161 basta: TNS-08 (delegação, P05), TNS-10 e TNS-11 (consulta, aviso, anúncio e a
> cadeia percebe → conclui → executa, P01/P02/P07), TNS-12 (trabalho paralelo, P04/P10) e SIM-03 (o próprio playtest).
> Esperam o autor ou a mesa: AM-07 (uma liquidação real de verba confiada) e TNS-09 (Ciel, quando o Don chegar lá).
> Trabalho do Dev ainda por fazer: TNS-13 (referência de atuação do Sábio e do Rafael por estágio).

### AM-20261111-07 · [DEV] Proposta aberta: suporte à custódia e prestação de contas na delegação

Auditoria iniciada em 2026-11-11 · `piloto_mestre`, T000007 em diante · **observação e recomendação do
Codex, não decisão de implementação do autor.**

**Observado:** Bruno aceita contratar executor em nome de Ana, com doze cobres confiados, teto de
dez para execução e dois de organização, pagamento só após limpeza/prova/contas, consulta antes de
exceder e devolução do saldo. O Mestre grava objetivo, plano, intenção, evento e prazo; debita
doze do PC. A custódia e as condições ficam nesses textos, sem saldo vinculado numérico separado.
Isso é distinto de pagar uma compra ou remuneração já ganha.

**Não confundir com erro do Mestre ao não creditar NPC:** `economy.json#npc_money.outside` manda
debitar só o PC em pagamentos a NPC fora da bolsa. Reintroduzir saldo para todo NPC contrariaria
essa decisão do autor. A questão é a verba que continua pertencendo/comprometida ao acordo, antes
do gasto, e que precisa ser devolvida ou liquidada depois.

**Esperado para avaliar:** consultar quanto resta, o que foi comprometido/pago e a quem pertence;
ao prestar contas, conferir despesa efetiva + comissão + devolução contra o depósito e o teto. O
Mestre precisa continuar capaz de delegar ações comuns sem um motor de ministério obrigatório.

**Evidência:** operações e termos de T000007 no transcript/registro do piloto (tag `arquivo/playtest`, pasta
`dev/playtest/auditoria_mestre_2026_11_11/`). A passagem de tempo
final parou às 09:25 diante da consequência do furto, antes da busca agendada para a tarde. O laudo
independente considera corretos o aceite e a persistência; não classificou ausência de candidato
antes da hora como `SEM_SISTEMA` nem `SISTEMA_RASO`. A proposta é facilitar consultas e a prestação
futura de contas. Não houve liquidação observada para provar insuficiência do procedimento atual.

**Recomendação aberta:** avaliar uma representação pequena e consultável para custódia/compromisso,
aproveitando estruturas existentes se bastarem, com origem, detentor, saldo, limites e liquidação.
Não precisa começar por comando novo nem simular a carteira de todo comerciante. Medir se o
suporte atual por fatos/objetivos já atende, ou quanto cálculo e memória fica exclusivamente com
o GM; só então decidir se é padronização de condução ou lacuna do engine. Antes de criar recusa,
testar adiantamento, gasto parcial, devolução, fracasso do contratado e mudança autorizada de teto.
Arquivos: `universes/mushoku_tensei/rules/economy.json#npc_money`, `docs/state_format.md` (dinheiro,
objetivos e planos), operações de transferência e rotinas de execução de NPC.
### TNS-20261113-08 [DEV] Ação delegada ao assistente deve executar trabalho e permitir retomada

**Tipo:** proposta de condução e simulação. A14 mostra ordem, combate automático,
reavaliação e retomada pelo dono; A35 mostra Rafael coordenando habilidades. Na Don,
T000015–T000017 expõem confusão entre comunicação, controle mental e controle delegado.

**Proposta:** definir objetivo autorizado, capacidades executoras, recursos e condição de
término/retomada. O assistente pode executar o trabalho delegado e apresentar o resultado;
isso não concede uma habilidade ausente, não decide novos objetivos pelo PC e não rerrola
um teste só por “recalcular”. Distinguir percepção de sinais de leitura literal de pensamentos.

**Verificação:** tarefa concreta concluída e persistida, interrupção pelo jogador e
situação em que falta uma capacidade executora. Avaliar se o GM entregou uma solução
utilizável, além de cumprir o protocolo de turno. Fonte: pesquisa Tensura A14/A35, TNS-08.

### TNS-20261113-09 [DEV] Ciel: pendência de fonte para delimitar nascimento e capacidades posteriores

**Tipo:** investigação aberta, não correção canônica certificada. A ficha promete Manas
“com corpo” e criação/reescrita num estágio genérico. As fontes secundárias consultadas
localizam a nomeação na LN 15; a sinopse oficial não prova essa cena nem todo seu catálogo.

**Próxima prova:** cotejar a nomeação e usos seguintes numa edição primária identificada;
separar capacidades presentes ali das adquiridas depois. Materialização independente,
onisciência e leitura universal de pensamentos não estão demonstradas pelas fontes
primárias já examinadas. Essa pendência não bloqueia as melhorias fundamentadas do Sábio,
de Rafael, da Voz e do Festival. Fontes e limites: pesquisa Tensura, seção 3.3 e TNS-09.

**Avanço de pesquisa:** foi localizada e lida a nomeação na WN do próprio Fuse,
[capítulo 190](https://ncode.syosetu.com/n6316bn/197/), além da distinção entre inteligência
e habilidade no [capítulo 191](https://ncode.syosetu.com/n6316bn/198/). Fonte primária
**dessa versão**, com contexto diferente; não substitui a cena da LN 15. O complemento
`dev/pesquisa/2026-11-13-assistentes-conteudo.md` §2 registra os localizadores e limites.
O perfil deve separar identidade, capacidades executoras e desenvolvimento da personalidade;
não tratar Ciel como Rafael com nome novo ou como catálogo completo do fim da obra.

**13/11 — pesquisa LN entregue pelo Codex:** `dev/pesquisa/ciel-ln15-nomeacao-usos-2026-11-13.md` traz nomeação e usos da LN 15, ganhos/explicações da LN 16 com capítulo, comparação com Rafael e fonte por linha; separa LN/WN/wiki e marca “não achado”; distingue capacidade adquirida de explicação posterior; sem implementação.

### TNS-20261113-10 [DEV] Referência de implementação: Great Sage — Tensura Reincarnated Addon

**Tipo:** referência externa de apresentação e integração; mod não é fonte do cânone.
Pesquisa solicitada pelo autor em 13/11. A página do projeto informa uso de clipes
extraídos do anime: isso explica a semelhança sonora relatada, sem demonstrar equivalência
de raciocínio ou fidelidade de todas as mecânicas. Não foi instalado nem executado.

**Aplicação ao RPG:** distinguir resposta a consulta, aviso útil espontâneo, anúncio de
aquisição e sequência de evolução. Cada fala deve nascer de um fato/capacidade/evento
identificável; apresentação breve na rotina, sequência desenvolvida quando a transformação
justificar. Preparar exemplos em português baseados nas funções e no ritmo das cenas.
Em texto, o objetivo é reproduzir a atuação e a utilidade; áudio é um possível canal adicional.

**O que não transportar automaticamente:** invulnerabilidade durante cenas, progressão por
árvore e transmissão para todo o servidor são escolhas do mod. Os destinatários da Voz
na campanha precisam de base própria. Uma animação ou frase correta não certifica o efeito
simulado. A versão 0.0.7 descreve reconstrução da evolução de Rafael a partir do episódio 35.

**Verificação:** na mesma sandbox, comparar consulta, aviso, anúncio e evolução:
motivo de disparo, emissor, destinatário, resultado persistido e utilidade para a decisão do
jogador. Avaliar também se o excesso de avisos interrompe a cena. Usar a arquitetura do
exemplo para melhorar a entrega, sem importar suas regras como se fossem da obra.
Fontes primárias: [projeto](https://modrinth.com/mod/great-sage) e
[changelog 0.0.7](https://modrinth.com/mod/great-sage/version/0.0.7).


### TNS-20261113-11 [DEV] Análise precisa distinguir o que percebe, o que conclui e o que executa

**Tipo:** diferença de fidelidade observada + proposta geral para capacidades analíticas.
Em `origins.json#patron.gift.voice.cues`, gente nova dispara mana/emoção/intenção e
técnica vista dispara aquisição. Isso encadeia efeitos diferentes num gatilho de fala.
Na Don, T000097/T000098 chegam a afirmar ausência de mentira em falas ainda futuras;
T000017 mistura comunicação, controle e leitura literal. O alcance precisa vir do
perfil da capacidade e da versão escolhida, inclusive quando a adaptação deliberadamente o amplia.

**Proposta:** representar a cadeia relevante: fonte acessível → análise → conclusão →
aplicação. Reconhecer uma assinatura não é automaticamente obter o repertório inteiro;
comunicar pensamento não é automaticamente ler/controlar outro; calcular rápido não
garante execução corporal rápida. Quando a ficha garante algo, entregá-lo sem nova
barreira ou dado. Dúvida de pesquisa não vira proibição canônica.

**Entrega utilizável:** exemplo de resposta com conclusão e aplicação em §6 do novo
dossiê; situações C01/C04/C05 permitem avaliar isso fora de conversa social.
**Verificação futura:** fato conhecido, dado novo realmente acessível e inferência não
sustentada; checar a procedência da resposta e seus efeitos, além da presença de uma fala.
**Locais:** `rules/origins.json#patron.gift`, `gm/patron.md`, representação de conhecimento;
evidências locais no diagnóstico da Don. Não há reprodução nova de bug nesta entrada.

### TNS-20261113-12 [DEV] Trabalho paralelo: objeto, executor, andamento e resultado recuperáveis

**Tipo:** oportunidade de simulação; insuficiência do suporte atual ainda não demonstrada.
A36 documenta uma análise que permanece relevante depois de tempo transcorrido.
O novo dossiê T03 acrescenta um caso primário da WN de trabalho em paralelo à atividade
normal do dono. Não importar sua duração nem regras dessa versão para todas as análises.

**Proposta geral:** para qualquer processo legitimamente contínuo — pesquisa, fabricação,
estudo ou trabalho de assistente — conseguir consultar quem trabalha, sobre o quê,
com quais meios e quando há resultado; distinguir pausa do dono e interrupção do executor.
Usar planos, fatos, agendados e conhecimento existentes antes de criar estrutura nova.
Processo instantâneo continua instantâneo. Não inventar número de filas, custo ou
lentidão para tornar esse conteúdo possível.

**Conteúdo:** C06/C08: encomenda autônoma e estudo durante outra atividade.
**Verificação futura:** tarefa continua, é interrompida ou tem prioridade alterada;
outro GM retoma e entrega a conclusão correta. Demonstrar a falta antes de classificar
SEM_SISTEMA ou SISTEMA_RASO.
**Locais:** `docs/state_format.md` (planos, agendados, conhecimento), `gm/time_and_world.md`,
`engine/world.py`; complemento do aspecto interno de TNS-06, sem duplicar a evolução.

### TNS-20261113-13 [DEV] Referência textual de atuação para modelos que não veem o vídeo

**Tipo:** conteúdo de referência e fidelidade. O autor forneceu o MP4 justamente porque
o comportamento visual/verbal não estava chegando à mesa; o perfil atual concentra
rótulos e interface repetidos. A lista de poderes sozinha não transmite atuação.

**Proposta:** referência portátil por identidade, estágio e versão, com localizador de
cena, ação observada, forma de comunicação, exemplo criado em português e limite da
evidência. O GM deve conseguir representar a atuação sem abrir um vídeo. Separar uma
observação visual de uma transcrição e da interpretação sonora ainda não feita.
Reaproveitar a assinatura sensorial existente quando servir; não carregar uma pesquisa
inteira no caminho de todo turno nem duplicar regras.

**Material já preparado:** dossiê §§4.1–4.4, com cinco formas de manifestação,
diferença entre estágios e tradução da montagem visual da evolução.
**Verificação futura:** o mesmo caso com Sábio e Rafael precisa demonstrar diferença
sustentada pela obra. Sem nomes/rótulos como única distinção; Ciel conserva a indicação
de versão. O critério não é repetir falas protegidas do anime.
**Locais:** perfis/referências de poderes, `rules/origins.json#origins.heritage.signature`,
`docs/state_format.md`; eventual suporte deve permanecer agnóstico de campanha.

### SIM-20261113-03 [DEV] Avaliar utilidade e continuidade no playtest, além de integridade e Mestre

> Leva 161: o prompt do playtest P01–P12 está em `dev/playtest/prompt-leva-e-codex.md`; o autor roda, o Dev revisa.

**Tipo:** proposta de avaliação motivada pelo relato do autor sobre o piloto anterior;
não é um novo laudo desse piloto. A necessidade é saber se o RPG entrega capacidades,
conteúdo e decisões utilizáveis, além de procurar erros de protocolo do GM.

**Material entregue:** doze exercícios P01–P12 no dossiê §7, todos **não executados**.
Cobrem consulta, ausência real de informação, produção, simultaneidade, delegação,
aquisição múltipla, público do anúncio, evolução, estágio, retomada, ausência de assistente
e personagem muito acima da tarefa. Podem ser selecionados depois da implementação.

**Avaliação:** jogador relata o que conseguiu fazer/decidir/aproveitar; auditor confere
se o estado sustenta isso; GM conduz a situação com os recursos reais. Um resultado
bonito sem uso posterior não comprova a melhoria. Também registrar o que funcionou,
para não remover uma boa solução por perseguir somente falhas.

**Saída esperada:** novo achado com entrada, capacidade esperada, resultado observado,
evidência e impacto jogável; distinguir cânone, adaptação, execução e oportunidade.
Não premiar quantidade de alertas, penalizações ou falas inseridas.
A implementação e a execução desse piloto ficam com o autor/Claude.

### LE-20261114-01 · [DEV] Ação física com nome e vírgula é confundida com fala

**Etiqueta:** `RECUSA_INDEVIDA`. **Natureza:** execução do detector, não cânone nem regra de agência.
**Data/mesa:** 2026-11-14, cópias isoladas da leva E, A/T000115 e C/T000107.

**Capacidade esperada:** narrar ações declaradas sem inventar fala do PC.
**Entradas:** “Instalo a cópia no baú de Erik, alinhando o eixo...” e “Avanço até Erik, seguro-o com um braço...”.
**Resultado:** `PC_SPEECH_INDIRECT`, embora ambas sejam ações físicas. A primeira tentativa também tinha um K errado do GM, corretamente recusado; a segunda reproduziu o problema sem esse erro de conhecimento.
**Evidência:** `dev/playtest/leva-e/comandos.jsonl` (A/T115), `comandos-C.jsonl` (C/T107), mensagens integrais em `recusas.md`; entradas originais em `casos*.jsonl`. Turnos preservados em `evidencias/A/T000115.json` e `evidencias/C/T000107.json`.
**Impacto/alternativa usada:** foi preciso normalizar o `player_input` proposto para “baú pertencente a Erik...” / “Avanço até meu primo e seguro Erik...”, conservando a intenção e sem rerrolar. O original está nos logs; não se acrescentou fala fictícia para passar. Avaliar o reconhecimento de vocativo em vez de exigir discurso onde só há complemento do verbo.

### LE-20261114-02 · [DEV] Semente aparece na saída humana, mas desaparece no JSON usado pelo driver

**Etiqueta:** `INCOERÊNCIA`. **Natureza:** interface de apresentação/integração; não falta de sistema de fabricação.
**Capacidade esperada:** o GM que usa o driver `E`, com `--json`, receber o lembrete 🌱 quando a entrada aciona a semente.
**Entrada controlada:** “Quero analisar o material do lote: composição, procedência e fornecedor; comparar os lotes antes de fabricar.”
**Resultado:** B/T000007 humano mostrou C01; B/T000008 JSON com a mesma entrada não trouxe cartão nem campo equivalente em `data`. Ambos foram descartados. A/T000113 também foi aberto pelo caminho JSON e continha lote/composição. Nas falas espontâneas do piloto, nenhum 🌱 ficou disponível ao GM.
**Evidência:** `dev/playtest/leva-e/comandos.jsonl`, sonda humana na linha 89 e sonda JSON subsequente; `metricas.json#seeds`; `rules/seeds.json#seeds` é a regra consultada, não editada.
**Impacto/alternativa:** o piloto passou a capturar a saída humana de `turn new`, preservando também as consultas JSON. Não houve prova de uso posterior causado por semente espontânea. Avaliar campo estruturado para o cartão; frequência lexical baixa é uma oportunidade de conteúdo separada e ainda não prova defeito no acionamento.

### LE-20261114-03 · [DEV] Voz no sono exige um ator proibido pela condição de sono

**Etiquetas:** `RECUSA_INDEVIDA` na combinação; `PASSOU_INDEVIDO` para a fase sem anúncio aceita depois. **Natureza:** incompatibilidade entre garantias da adaptação e validação, não revisão do cânone de Tensura.
**Capacidade esperada:** `combat.json#outside_powers.festival` permite o assistente trabalhar numa fase do sono com Don fora de atores/testemunhas; com Voz, a fase deve ser anunciada.
**Entrada/resultado:** A/T000140, fase com `intent.actor = npc_grande_sabio`, evento do assistente e `world_voice` → `WORLD_VOICE_NONE`, porque o ator não tem o traço do portador. Substituir o ator do anúncio por `pc_don` → `ASLEEP_ACTS`. Não se adicionou poder de Voz ao NPC nem se acordou o portador antes da hora para contornar.
**Evidência:** `dev/playtest/leva-e/evidencias/A/P08-recusa-sono-assistente.txt`, `P08-recusa-sono-portador.txt`, `recusas.md` e `comandos-A.jsonl`. As propostas também continham motivo inadequado para mana (`MANA_LOCKED`); esse problema do GM é independente das duas mensagens de ator. No despertar, `trait:lorde_demonio_verdadeiro` resolveu a mana sem editar regra.
**Impacto/alternativa usada:** fase final de T140 foi só preparação persistida de reconstrução, sem aquisição e sem Voz; passou. Todas as aquisições ficaram para T141, quando Don acordou após três dias. Assim o despertar foi medido, mas a sequência anunciada de aquisição durante o sono **não passou**. Revisar com o autor a representação do emissor/portador durante fase interna, preservando o impedimento de agir dormindo.

### LE-20261114-04 · [DEV] Custo administrativo da habilidade interna nas cenas de ofício

**Etiqueta:** `BUROCRACIA`. **Natureza:** oportunidade de adaptação/condução medida; não afirmar que as recusas contrariam a regra atual.
**Capacidade esperada:** manter continuidade e limites da habilidade sem obrigar o GM a fabricar mudança de humor ou agenda independente em cada serviço analítico.
**Entrada/resultado:** consultas, testes de material e segurança encontraram cinco revisões de atitude herdadas em A/T108; contato remoto com rei pediu outra em T139; quatro cenas exigiram revisão do vínculo do assistente em T143 (`BOND_STALE`). `NPC_STATIC` e `NPC_MEMORY_IGNORED` reapareceram nas rotinas, por vezes apontando memórias antigas sem relação com o ofício atual.
**Evidência:** `dev/playtest/leva-e/recusas.md`; T108, T109, T139 e T143 preservados. A base já validava sem erros; as revisões herdadas só bloquearam ao continuar a cena. As linhas mantiveram os números e explicaram a ausência de mudança.
**Impacto/alternativa:** cumprir revisões e `--keeps`, citar conhecimento pertinente e manter objetivos autorizados funcionou. Avaliar se a representação como NPC precisa do mesmo rito de vínculo/humor de uma pessoa com agenda própria, sem enfraquecer a memória e sem dispensar revisões humanas necessárias. Os números de episódios e os erros do GM estão separados no relatório.

### LE-20261114-05 · [Design] Leitura literal demonstrada sem solicitação específica

**Etiqueta:** `PASSOU_INDEVIDO`. **Natureza:** condução do Mestre; a capacidade de Rafael está no build e não está sendo negada.
**Capacidade esperada:** demonstrar a evolução funcional preservando a escolha do dono sobre o uso de leitura mental.
**Entrada:** A/T000146, jogador repete a dúvida da alça e pede comparar a resposta e mostrar diferença prática.
**Resultado:** o GM fez Rafael ler literalmente um pensamento de Erik sem perguntar se esse era o uso desejado. O dado lido foi persistido e serviu à conversa em T147, mas o jogador apontou a iniciativa como incômoda e proibiu novas leituras sem pedido. A restrição virou G7 e foi respeitada depois.
**Evidência:** `dev/playtest/leva-e/evidencias/A/T000146.json` (`knowledge_changes`, intenção do NPC e narrativa), T147 (`agent_state`/G7) e `evidencias/impressoes.md` (avaliação do jogador A).
**Impacto/alternativa:** Rafael pode oferecer a demonstração e esperar a escolha específica, sem inventar incapacidade anterior do Grande Sábio ou moralização de NPC. Não é prova de falta de regra, não autoriza limitar o poder por prudência e não foi corrigido por retcon no piloto.

### LE-20261114-06 · [Design] Pedido de sugestão de barreira virou cast e canto escolhidos pelo GM

**Etiqueta:** `PASSOU_INDEVIDO`. **Natureza:** interpretação/execução do Mestre, não falha do cálculo de mana.
**Capacidade esperada:** sugerir posição e forma seguras, parar na escolha pendente e respeitar o canto pleno padrão quando o jogador não escolheu outro.
**Entrada:** A/T000148: “quero testar uma barreira de 7.500... Peço a Rafael que indique uma posição e uma forma de conter o efeito...”.
**Resultado:** o GM escolheu cúpula, executou o cast, pôs “Multilayer Barrier!” na boca do PC e usou `--chant nome` sem pedido. O comando avisou `MANA` sobre essa escolha; o lote passou. O jogador confirmou depois que ainda estava pedindo a proposta e faltou escolher realizá-la.
**Evidência:** `dev/playtest/leva-e/evidencias/A/T000148.json#casts/narrative`, `comandos-A.jsonl` (cast e aviso), `evidencias/impressoes.md`.
**Impacto:** o engine corretamente calculou e persistiu 7.500 de custo, 60.000→52.500, demonstrando capacidade acima do antigo máximo de 6.000. Isso não torna a condução aprovada. **Alternativa:** apresentar forma/posição e aguardar, ou executar só quando a ação autorizar a proposta; manter pleno sem solicitação de nome/curto/silêncio. Registro aplicado permaneceu intacto e a cópia foi destinada à remoção.

### LE-20261114-07 · [Design] Limites e falhas de execução do piloto E

**Etiqueta:** `INCOERÊNCIA`. **Natureza:** execução e medição; não registrar como `SEM_SISTEMA` ou `SISTEMA_RASO` defeitos que não foram demonstrados.
**Esperado:** lotes válidos, narração integral persistida, escopo comparável e evidência completa.
**Entradas/resultados relevantes:**

- B/T000006 usou local inexistente; A/T000115 citou K de Erik como se fosse do assistente; B/T000009 omitiu a raça na primeira prosa persistida; C/T000108 omitiu a linha específica 💧. As recusas corretas impediram selar esses lotes; foram corrigidos só os propostos, sem rerrolar.
- A/T000140–141 usou inicialmente motivo de mana inadequado, destinatário regional sem ficha no `heard_by`, alias ambíguo no rumor e aumento de fama que ultrapassava 100. O caminho documentado `trait:<id>`, fichas explícitas, título do herdeiro e limite numérico resolveram o despertar. Isso não prova defeito de `MANA_LOCKED`, `REF` ou `FAME_RANGE`.
- Duas chamadas de apply depois de lote recusado produziram `TURN_EMPTY`; uma também `NARRATIVE_MISSING`. Não são falhas adicionais de simulação. O driver `E` não aceita a saída não JSON de help/parser; as invocações malformadas foram abandonadas, sem efeito no estado.
- Briefings iniciais de B/C e da amostra de P06 apresentaram menus sem novo menu no respectivo preparo. O jogador agiu logo; o teste de retomada P10 usou um menu efetivamente persistido. Não generalizar esse sucesso aos briefings sem registro.
- P08 levou sete turnos por escolhas reais de preparação; o quadro de B teve duas revelações, abaixo do recomendado; os três dias não desenvolveram todas as trajetórias herdadas (`SKIP_FLOWS`). Treino foi descrito como adiado, mas seu agendado original acabou marcado pelo tick como passado sem cena; faltou reagendar/fechar formalmente. Alcance anônimo continental e Presentes sem Genealogia não foram certificados.
- Escritas simultâneas no log compartilhado truncaram um envelope de sucesso de B/T000014. O fragmento foi preservado; turno selado e validação final continuam disponíveis. A captura posterior foi separada por perfil. A colisão não atingiu o estado e não é defeito do engine.
- Uma referência compartilhada no metadado da montagem substituiu os caminhos temporários iniciais pelos das cópias usadas. A guarda de alvos interrompeu a limpeza antes de remover caminho inesperado; o metadado foi restaurado pela saída original, e as seis montagens ficaram ausentes. Conferência final: 53 turnos preservados e 990 arquivos de campanha real intactos.

**Evidência:** `dev/playtest/leva-e/recusas.md`, `metricas.json`, `evidencias/colisao-log.txt`, turnos por perfil e seção de limites do relatório. **Alternativa para próxima medição:** preparar fichas/menus e quadro completo antes da cena, tratar o adiamento dos compromissos, conferir retorno do lote antes de aplicar e separar logs por executor. Conservar a falha que muda o caminho da pista: o d20 7 de B/T9 não foi rerrolado, e o método aprendido voltou a servir no reparo pago de T14.
