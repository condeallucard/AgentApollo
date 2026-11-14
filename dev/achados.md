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
- 2026-11-13 · don_asura (autor, no Dev, leva 154) · O Grande Sábio como patrono e Dádiva Suprema está fraco: as regras do patrono (aparecer pelo dial de presença, contrapartida, PATRON_SILENT/PATRON_STINGY, o 🧠 que obriga a falar ou calar com motivo) moldam o Sábio como um deus que visita, e isso quebra o jeito do Sábio no cânone (Tensura: a habilidade que analisa, responde e calcula na hora em que o dono precisa, sem agenda própria nem cena de aparição) · esperado: a Dádiva viva segue o cânone dela, não a gramática do patrono; separar o que é regra de patrono (Deus Exterior) do que é dádiva viva, sem regra moldada num patrono só (ver o pedido de 10/11: sem dado, aprende tudo, negativa com base; escada Sábio → Rafael → Ciel) · arquivos: skill `rpg-patron`, `engine/apply_narrative.py` (SAGE_SILENT, sage_cues), `engine/cli.py` (🧠 Dádiva viva), `rules` do patrono **[DEV]** (autor) · medido pelo Dev (13/11, para a discussão): o `PATRON_STINGY` (apply) e o `PATRON_SILENT` (validate) ainda contam a dádiva, e daí as 8 «bênçãos pequenas» da mesa (T000086 e T000097: decorar listas virou bênção); o `agent_state` dele roda como NPC (iniciativa no tick, «responder ao que o mestre perguntar», contra o proativo da voz); o 🧠 tem 6 gatilhos e nenhum para analisar objeto e reproduzir, pista pela análise ou Modo Automático com escopo. A pesquisa do Codex está em `dev/pesquisa/don-asura-grande-sabio-2026-11-13.md`.

  **Decisões do autor (13/11, revisão do Dev sobre a pesquisa do Codex):**
  (1) **«aprende tudo» fica** (decisão de 10/11): do TNS-11 entram só a divisão percebe →
  conclui → executa e a proibição de a análise afirmar o futuro (T000097/98: «não mente em
  nada do que vai dizer»); a frase «reconhecer não é ganhar o repertório» **não** vira limite.
  (2) **Voz do Mundo separada também na Don**: o Sábio é só a habilidade; a Voz anuncia a quem
  ouve; o Deus Exterior à parte; revisar o TR0001 sem tocar evento aplicado.
  (3) **Ordem:** leva A (Dádiva fora das réguas de patrono: STINGY/SILENT, rotina não é bênção,
  agent_state fora da iniciativa de NPC) + leva B (🧠: reproduzir objeto, pista pela análise,
  delegação com escopo; percebe/conclui/executa; recusa do Sábio com corpo/lugar na cena —
  29 turnos com «ombro», contra `gift.voice.form`; o hexágono pode, só não sempre) agora;
  depois C (Voz do Mundo) e D (Festival por fases); E (C01–C12 em JSON) com o playtest.
  (4) **Ciel:** o autor pede ao Codex a pesquisa da LN 15; o perfil espera por ela.


  **Complemento de engenharia — pesquisa de 13/11/2026:** referências e cenas em
  `dev/pesquisa/tensura-assistentes-voz-festival.md` (A01/A09/A14/A35/A36) e
  `dev/pesquisa/don-asura-grande-sabio-2026-11-13.md`.

  - **Diferença confirmada, com origem na adaptação:** `campaign.json#config.patron`,
    a ficha do Sábio e TR0001 associam habilidade, Deus Exterior e Voz do Mundo.
    A35 mostra o Sábio solicitando a evolução e a Voz respondendo: entregar ambos
    como funções distintas. TR0001 foi escolha aprovada; não atribuir só ao Mestre
    a divergência. O pedido atual do autor abre sua revisão, preservando eventos aplicados.
  - **Impacto observado:** memorizar uma lista (T000086) e uma conversa (T000097) foi
    registrado como bênção. O contrato de presença/dádivas interfere em trabalho
    cotidiano da habilidade. Separar o assistente do contador de favores e permitir
    iniciativa útil em favor do dono; “sem agenda própria” não deve significar passividade.
  - **Voz e apresentação:** após a correção T000043, 32 de 39 registros com narrativa
    ainda mencionam hexágono. O vídeo fornecido sustenta uma montagem interna de
    processamento na evolução, não um acompanhante visual obrigatório. A09/A36 também
    sustentam variação de resposta e maior desenvoltura em Rafael. Revisar perfil e
    exemplos de condução por estágio, sem impor bordão ou visual em toda fala.
  - **Verificação jogável:** análise cotidiana com resultado útil sem bênção;
    anúncio distinto com destinatários e conhecimento persistidos; resposta de Rafael
    que demonstre a evolução; retomada por outro GM usando os arquivos. Preservar a
    diferença entre informação privada do assistente e informação anunciada ao público.
    A entrega à campanha exige o fluxo próprio do projeto, sem edição manual do estado no Dev.

### TNS-20261113-04 [DEV] Evoluções precisam identificar qual habilidade fornece cada efeito

**Escopo dos achados TNS e SIM — orientação do autor em 13/11:** pesquisa e propostas
para o RPG, agnósticas de campanha. Casos da Don são evidência e podem receber recomendações
locais, mas não definem a regra geral. O perfil canônico de Tensura é opcional e específico
da obra; o suporte genérico pode servir a outras capacidades. A implementação fica com
o autor/Claude. Conteúdo, fontes adicionais e exercícios **não executados** estão em
`dev/pesquisa/2026-11-13-assistentes-conteudo.md`.

**Tipo:** revisão de adaptação e conteúdo de progressão, não bug de execução demonstrado.
Na Don, a ficha de Predador e o pacote de `gm/festival.json`/`engine/festival.py`
comprimem capacidades e evoluções diferentes. A09 já mostra síntese por Degenerate antes
de Rafael; A35 distingue a evolução do Sábio daquela de Gula e os recursos usados em cada uma.

**Proposta:** mapear função, habilidade de origem, estágio, dependência e resultado;
distinguir análise, integração, consumo e controle delegado. Não corrigir a compressão
simplesmente adiando toda síntese para Rafael. Confrontar esse mapa com o pedido original
do autor e identificar expressamente o que continua sendo adaptação.

**Verificação:** uma transformação com dependência disponível, outra sem essa dependência
e uma aplicação da capacidade adquirida. O ganho precisa aparecer no estado e permitir
algo identificável depois. Fonte: pesquisa Tensura, A09/A35, seções 3.1–3.2 e TNS-04.
Ciel permanece com a pendência específica registrada abaixo.

### TNS-20261113-06 [DEV] Festival: fases e resultados específicos em lugar de um pacote indistinto

**Tipo:** revisão de adaptação; hipótese de simulação separada de diferenças confirmadas.
`engine/festival.py` aplica ao término do sono evolução, mana ×3, conversão de resistências
e regeneração em zero PV. A35 distingue transformação corporal, habilidades, Presentes e
ressurreição; ainda anuncia resistências específicas, além de anulações. A36 informa
energia ×10 para Rimuru. Esse exemplo não estabelece multiplicador universal para Don humano.

**Proposta geral:** documentar qualificação, corpo, resultados e vínculos por perfil de
transformação, sem pacote obrigatório de um personagem. Na Don, conferir a equivalência
escolhida para seu corpo humano. Separar regeneração de ressurreição e resolver resistência por
efeito. Reproduzir em sandbox o sono corporal com atividade interna autorizada do
assistente: a leitura do código sugere uma questão de representação, mas ainda não prova
que o engine impeça toda operação interna. Testar as operações existentes primeiro.

**Verificação:** comparar ficha antes/depois, mostrar cada fase e continuar a ação do
mundo durante o sono. O ganho deve funcionar numa cena posterior. Não migrar a campanha
real nesta investigação. Fontes: pesquisa Tensura A35/A36, `gm/festival_lorde.json`,
`engine/festival.py` e configuração `outside_powers.festival` das regras de combate.

### TNS-20261113-07 [DEV] Conteúdo funcional: análise, fabricação e investigação em qualquer campanha

**Tipo:** oportunidade de conteúdo + integração de descoberta; não classificado como
`SEM_SISTEMA`. A01/A04 mostram análise de materiais e produção com os recursos adequados.
Don é um exemplo observado, com engenharia e Predador/Estômago. O conteúdo proposto
atende qualquer personagem com meios pertinentes: ofício, magia, ferramenta ou habilidade
analítica. Nenhuma dessas origens é requisito universal.

**Proposta:** preparar situações com objeto/modelo, insumos, processo e produto utilizável:
analisar um material, reproduzir um objeto e melhorar uma solução a partir do conhecimento
real do personagem. Custos e resultados vêm das capacidades e regras existentes;
não criar um minijogo obrigatório nem exigir dificuldade artificial para uma função garantida.

**Descoberta já preparada:** T000029/K0202 conclui a análise da carcaça e entrega
Sopro do Ancião; o planejamento inicial do mistério também previa uma pista material
acessível por essa análise, ausente do conhecimento consultado. Conferir a cobertura do
resultado frente ao objeto real, sem revelar automaticamente o culpado. O plano posterior
do Fator Dragão não serve como cobrança retroativa de T000029.

**Verificação:** produto utilizável com consumo persistente; pista adquirida quando
coberta pela análise, com sua procedência, sem conhecimento indevido do restante do mistério.
Priorizar operações genéricas existentes e só propor suporte novo se o piloto demonstrar falta.
Fontes: pesquisa da Don; pesquisa Tensura A01/A04 e TNS-07.

**Conteúdo já preparado:** C01–C05 e C07, em
`dev/pesquisa/2026-11-13-assistentes-conteudo.md` §5: lotes de procedências distintas,
peça e desenho reproduzível, extensão de conhecimento, ensaio comparativo, vestígio
material e ensino por erro concreto. Cada semente traz escolhas, entrega, persistência
e continuidade. O ciclo de invenção já existe em `rules/economy.json#income_sources`;
a proposta o abastece de conteúdo. Fabricação/invenção de Blades foi consultada como
referência adicional, sem importar seus custos ou limitar capacidades garantidas.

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

### TNS-20261113-14 [DEV] Entregar positivamente a Voz do Mundo e o efeito público do anúncio

**Tipo:** conteúdo e conhecimento, desdobramento funcional do achado de separação.
Não basta retirar a identidade da Voz do Sábio: a campanha que adota essa manifestação
precisa recebê-la nos acontecimentos pertinentes. T01 e A35 sustentam a diferença.
O mod é referência de apresentação, sem certificar destinatários do anime.

**Proposta:** exemplos de anúncio de aquisição, transformação e conclusão, sempre
vinculados ao acontecimento resolvido e ao público correto. Depois, o assistente
explica aplicações ao dono quando couber. O anúncio reconhece o efeito; a fala não
cria habilidade ou fato por conta própria. Destinatário individual, grupo e outros
alcances precisam de fonte ou adaptação explícita, não tabela geográfica inventada.

**Conteúdo:** C09/C10 e tabela de manifestações (§4.2 do dossiê).
**Verificação futura:** dois ouvintes com conhecimentos prévios diferentes interpretam
a mesma mensagem sem descobrir o conteúdo privado. A notícia pode gerar ação ou rumor
pelos meios já disponíveis. Testar também personagem sem Sábio numa mesa que admite
o fenômeno: a Voz não depende da presença de um conselheiro interno.
**Locais:** conhecimento/eventos/rumores; perfil opcional da fonte importada. Não introduzir
a Voz em toda campanha nativa de Mushoku como alteração global da cosmologia.

### SIM-20261113-01 [DEV] Biblioteca de situações com resultado reutilizável além de combate

**Tipo:** conteúdo criado, inspirado por fontes identificadas, não falha demonstrada.
A variedade da obra inclui pesquisa, produção, contratação e vida pública (T06).
O projeto já oferece economia, progressão, mundo vivo e instituições; falta avaliada
aqui não é ausência automática desses sistemas, e sim oportunidade de abastecê-los.

**Entrega pronta para seleção:** doze sementes em
`dev/pesquisa/2026-11-13-assistentes-conteudo.md` §5:
C01 lotes; C02 desenho reproduzível; C03 nova aplicação; C04 ensaio;
C05 vestígio; C06 encomenda delegada; C07 ensino; C08 estudo paralelo;
C09 anúncio; C10 transformação; C11 feira de soluções; C12 objetivos simultâneos.

Cada uma contém circunstância, escolhas, resultado, persistência e continuidade,
sem nome fixo de personagem/local. Só inserir quando houver meios e contexto na mesa;
não criar complicação obrigatória, obrigação de governo ou patrono universal.
C01–C08/C11/C12 também funcionam sem poderes importados, com os meios adequados.

**Verificação futura:** ao menos uma atividade produz algo que volta a servir em
outra cena: item, procedimento, acordo, aprendiz, descoberta ou relação.
Uma cena agradável sem mudança relevante também pode existir; não exigir custo e
conflito em toda atividade. Material criado permanece identificado, sem promover a cânone.
**Locais de integração a avaliar pelo implementador:** referências de conteúdo, fios,
`rules/economy.json#income_sources`, aprendizado, planos e relações existentes.

### SIM-20261113-02 [DEV] Situações com objetivos distintos preservando a facilidade do personagem

**Tipo:** oportunidade de conteúdo e proposta de avaliação. Justiça Absoluta já impede
escalar desafios contra o mérito do PC. Fonte externa R03 ajuda a escrever situações
com componentes de interesse próprio, em vez de multiplicar inimigos/CDs ou rolagens.

**Conteúdo:** C12 propõe travessia, carga e pessoa num mesmo incidente; C11 permite
encontro profissional com vários interesses sem antagonista obrigatório.
A escolha é método, cooperação ou prioridade quando a situação realmente exige;
capacidade suficiente pode resolver tudo. A dificuldade vem do mundo, não do autor
querer uma cena difícil. Não introduzir escassez artificial para derrotar o poder.

**Verificação futura:** personagem comum e personagem acima da tarefa enfrentam a
mesma circunstância. O segundo tem a facilidade e os resultados que sua ficha garante.
Registrar diferenças de solução e consequências, sem forçar a mesma quantidade de turnos.
**Locais:** conteúdo de situações, `policies/gm_conduct.md#Justiça Absoluta`,
`gm/dice.md` e resolução por escala. Não propõe importar os dados de Fate.

### SIM-20261113-03 [DEV] Avaliar utilidade e continuidade no playtest, além de integridade e Mestre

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

- 2026-11-13 · don_asura (Dev, leva 158, T000103) · regra de mesa com id repetido passa no apply e no validate: o `op append world/table_rules.json rules` do Dev gravou um segundo TR0002 (o primeiro é a poligamia) e a campanha deu válida; corrigido no T000104 (vira TR0004) · esperado: o id da regra de mesa sai do engine, ou o apply recusa id repetido · arquivos: `engine/apply*.py` (table_rules), `engine/validate.py` **[DEV]**
