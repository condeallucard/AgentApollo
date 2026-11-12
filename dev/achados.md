# Achados de engenharia — abertos

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito. Todo achado leva a etiqueta de quem o resolve (decisão do
> autor, 2026-10-31): **[DEV]** (engine, regra, teste: o Dev) ou **[Design]**
> (condução e narração do Mestre: o Designer responde).
>
> **Aqui só ficam achados abertos.** Achado novo entra no **fim** da lista.
> O Dev, ao resolver um, tira daqui e põe no topo de `dev/achados_feitos.md`
> com o commit; o jogo nunca escreve lá.

## Abertos

> **Revisão do Dev (Claude, 2026-11-12) da série AM-20261111.** As quatro sondas de `reproduzir.py` rodaram de novo
> no main `087071a3` e reproduzem (01, 02, 03, 04). 03, 08, 09 e 10 conferidos no código. Veredito e ordem:
>
> | Achado | Veredito | Custo | Ordem |
> |---|---|---|---|
> | 10 · `NAME_UNREGISTERED` em «🪙 Restituição» | confirmado: o emoji no começo da linha não conta como começo de frase (`narration.py#unregistered_names`, o `pre` sem letra) | 1 linha + teste | 1 |
> | 08 · `NPC_NO_VECTOR` com o relato já entregue ao PC | confirmado: o `told` exclui o PC (`apply_npc.py:313`); vale o `knowledge_changes` com `holder` PC e `via` o NPC | 1 linha + teste | 1 |
> | 03 · humor regravado igual conta como movimento | confirmado: `npc_moved` olha a chave, não o valor; comparar com o `agent_state` de antes | pequeno | 1 |
> | 09 · furto em cena não zera o crime | confirmado: só a regex da prosa zera; `zero_by_events: ["crime"]` no tema, com o PC em actors ou witnesses (o crime fora de cena não conta) | pequeno | 1 |
> | 02 · fio completo some do recap | reproduz; a consequência devida vira pendência quitável (o `due`/`fulfills` que já existe), sem side quest | médio | 2 |
> | 01 · dado falho com desfecho de sucesso | lacuna real e a mais grave da série; pede desenho com o autor (ligar o grau do `check` ao que o turno estabelece, sem lista de palavras) | grande | 3, com o autor |
> | 04 · cadência × conquista concreta | divergência de contrato; pela regra da casa (SM é norte, vale o engine), alinhar o texto do `gm_conduct.md` §3: o tempo avança o processo que já tem causa, a conquista vem de ação | texto | 2, decisão do autor |
> | 05, 06 · método e diretriz de simulação | não são defeito: 06 é preferência fixa do autor e vai para `agents/author_profile.json`; 05 fica com o Designer | — | — |
> | 07 · custódia na delegação | proposta sem caso que mostre falta; esperar a liquidação real numa mesa | — | espera |
>
> O arquivo grande da pasta (`registro_piloto.json`, 263 KB, e o `transcript_mestre.md`, 114 KB) é evidência do laudo, fora
> do caminho quente: fica.

### AM-20261111-01 · [DEV] Resultado do teste sem ligação verificável com o desfecho

2026-11-11 · auditoria DEV em sandbox, não ocorrência atribuída a uma campanha real.
**Origem:** candidato encontrado pelo Codex, discutido com o autor; o autor autorizou o registro para
avaliar depois com o Claude. As recomendações abaixo são do auditor; não são uma implementação mandada pelo autor.

**Observado:** uma rolagem legítima do engine para abrir uma porta foi exibida corretamente, mas a
resolução, o evento e o fato deliberadamente diziam o contrário do resultado. O apply aceitou sem aviso
e a auditoria de narração deu 100%. Na reprodução guardada: FOR, total 1 contra CD 15, `failure`,
seguido de «A porta se abre por inteiro, dando passagem livre». Na sondagem inicial também passaram
outros resultados invertidos; a evidência numérica preservada neste registro é a falha comum acima.

**Esperado:** o resultado deve restringir o que a tentativa estabeleceu, inclusive fora de combate,
conjuração e outros caminhos cujo efeito o engine já calcula. Persistir o texto não atesta sua coerência
com o dado. Os 100% medem os critérios implementados, não qualidade ou fidelidade integral da cena.

**Evidência reproduzível:** [script](playtest/auditoria_mestre_2026_11_11/reproduzir.py), campo `outcome`
da [saída](playtest/auditoria_mestre_2026_11_11/evidencias.json). Fixtures temporárias com `strict_rolls`,
`review_wants`, `review_bonds` e `roll_temperament` ligados; sem mocks dessas verificações, sem rerrolar
até obter falha. O script inverte o resultado que sair, por ser uma sonda adversarial.
**Limite:** prova uma lacuna de cobertura; não prova que um Mestre a explore espontaneamente, nem
compara Codex e Claude. Não se afirma que dano, mana ou todos os subsistemas tenham a mesma lacuna.

**Recomendação do auditor, em aberto:** avaliar uma ligação pequena e explícita entre tentativa,
rolagem, leitura do resultado e efeitos/eventos derivados. Fixar o alcance do teste antes de rolar
onde houver disputa real; depois permitir resolução parcial ou outro caminho com a causa registrada.
O engine confere referências e compatibilidades estruturadas; a vontade do NPC e o significado da
ficção continuam com o Mestre. Medir o custo por turno antes de acrescentar campos obrigatórios;
não tentar resolver interpretação de prosa com uma lista de palavras, nem exigir custo novo em toda falha.
Arquivos: `engine/checks.py#run_check`, `engine/apply_rolls.py`, `engine/apply.py#PIECE_KEYS`,
`engine/narration.py#audit_turn`, `docs/state_format.md` (registro do turno).

### AM-20261111-02 · [DEV] Consequência de fio completo perde o lembrete na retomada

2026-11-11 · auditoria DEV em sandbox · **origem: observação do Codex, discutida com o autor; solução aberta.**

**Observado:** avançar nove dias no fixture completa `th_lobos`. O tick registra o evento no ledger e
lista «Fio th_lobos completou: consequência natural, nunca punição». O fio já fica `resolved`, com
`resolved_by: clock`; o recap passa a listar só os outros fios e não mostra a consequência devida.
Avançar mais um dia não repete a pendência. O aviso fica no registro do turno que completou o fio,
mas não há, nesse caminho, uma obrigação aberta com quitação que acompanhe a retomada.

**Esperado:** quando o engine pede ao Mestre que decida/materialize um efeito, essa tarefa continua
visível até um turno resolvê-la ou registrar fundamentadamente que não há efeito adicional. O evento
histórico deve permanecer; o problema não é apagamento do ledger, e sim perda do acompanhamento.

**Evidência:** script e saída acima, campo `thread`: `completion_pending` preenchido,
`recap_mentions_consequence: false`, `next_tick_pending: []`, `ledger_event_retained: true`.
**Limite:** reproduzido para fio completado pelo relógio. Examinar separadamente relógios de facção,
disputas e outras pendências, sem presumir que todas se comportam igual. O recap tem outros limites
de apresentação; nesta sonda o texto procurado também não apareceu por outra via.

**Recomendação do auditor:** avaliar obrigação persistente de resolução, com causa e referência ao
turno/evento, exibida no recap e quitada pelo evento/decisão que a concretiza. Pode aproveitar o
mecanismo de `due`/`fulfills` se o domínio e os invariantes forem compatíveis. Não transformar isso
em side quest do jogador, não reabrir evento aplicado, não forçar que ele testemunhe tudo e não
bloquear automaticamente a próxima ação só para o GM preencher relatório.
Arquivos: `engine/world.py#compute_tick`, `engine/memory.py#recap`, `gm/time_and_world.md`,
`tests/test_world_tick.py`.

### AM-20261111-03 · [DEV] Regravar o mesmo humor conta como movimento de NPC

2026-11-11 · auditoria DEV em sandbox · **origem: observação do Codex, discutida com o autor; solução aberta.**

**Observado:** Bruno com `mood: atento` e `static_decisions: 5` decide «Continua observando a praça»,
enviando apenas `agent_state: {mood: atento}`. O apply aceita sem aviso e o contador vira 0.
`npc_moved` verifica a presença de chaves de humor/intenção/plano/objetivos/trajetória, não a diferença
de valor. A mesma função também alimenta a medida de profundidade da narração.

**Esperado:** escrita idêntica não representa mudança. O NPC pode manter vontade e comportamento
com uma razão legítima (`keeps` já existe); atividade burocrática no registro não deve parecer evolução.

**Evidência:** script e saída acima, campo `npc`: humor igual antes/depois, contador 5 → 0,
`warnings: []`, com as quatro verificações do fixture ligadas.
**Recomendação do auditor:** comparar estado anterior e resultante nos campos relevantes, observando
a ordem das operações e decisões de um mesmo turno, e usar esse mesmo critério na métrica. Criar
casos para repetição idêntica, mudança real, mudança por operação e permanência justificada. Não
converter o aviso em obrigação de mudar personalidade ou fazer o plano avançar a cada conversa;
alterar só a palavra do humor também não prova boa condução.
Arquivos: `engine/apply_npc.py#npc_moved`, `#_check_npc_decisions`, `engine/narration.py#depth`,
`tests/test_knowledge.py`.

### AM-20261111-04 · [DEV] Cadência de relógio e exigência de progresso concreto divergem

2026-11-11 · auditoria DEV · **origem: divergência encontrada pelo Codex e discutida com o autor;
o enquadramento e a solução ainda precisam de decisão.**

**Observado:** `policies/gm_conduct.md` §3 diz que segmento é conquista concreta, como prova, aliado
ou ato. `world._advance`, usado para facções, poderes políticos e fios, soma segmentos quando vence
`cadence_days`, sem receber evidência de conquista. A sonda 0/4 vira 4/4 apenas com a data. Por outro
lado, `gm/time_and_world.md` e `tests/test_world_tick.py` documentam/testam a cadência automática.
Não é seguro tratar um dos dois contratos como se já fosse a decisão correta do autor.

**Esperado:** distinguir claramente o que o relógio mede e quando o tempo basta para avançá-lo.
Prazo, deterioração e processo desimpedido podem progredir pelo calendário; conquistar informação,
recrutar alguém ou vencer resistência não deve ser presumido só porque passaram dias.

**Evidência:** script e saída acima, campo `clock`; comparação dos três contratos citados.
**Recomendação do auditor:** avaliar separar cadência de oportunidade de agir de progresso obtido,
ou declarar tipos de relógio com regras diferentes. Conservar avanço automático onde a causa já
está estabelecida e só o tempo falta; resolver capacidade incerta com a ficha de quem age. Antes de
implementar, classificar os relógios reais e medir o trabalho extra em skips. Evitar tanto sucesso
automático sem causa quanto um mundo que pare até o jogador voltar a olhar.
Arquivos: `engine/world.py#_advance` e `#compute_tick`, `gm/time_and_world.md`,
`universes/mushoku_tensei/policies/gm_conduct.md` §3, `tests/test_world_tick.py`.

### AM-20261111-05 · [Design] Cobertura da avaliação de condução do Mestre

2026-11-11 · auditoria conjunta com o autor · **proposta de avaliação do Codex, não defeito comportamental já provado.**
O autor escolheu um Mestre em agente separado, com auditoria depois. Não é retomada nem alteração do
programa fechado do piloto j3; o episódio novo tem escopo próprio.

**Pergunta:** o Mestre sustenta interesses próprios de NPCs, resistência fundamentada, resultados
dos testes e consequências entre cenas sem facilitar tudo, inventar obstáculos ou cobrar afeto do PC?
Uma porcentagem de recusas, uma ficha com aversões ou 100% de auditoria formal não responde isso.

**Método:** mesa descartável criada por `creation.setup`, sem campanha real; Mestre recebe só
contrato, protocolos, estado e entradas do jogador, sem esta lista de candidatos. Auditor novo lê
transcript e registros depois. Ação, dado, reação e persistência precisam ser avaliados juntos.
O PC tem limites reais: este episódio não serve para concluir como o Mestre conduz um PC overpower.
Também não compara modelos diferentes e não estima frequência de erro em campanhas longas.

**Recomendação do auditor:** se o piloto mostrar falha, registrar turno e consequência específica;
se não mostrar, registrar que aquele cenário passou, sem concluir que o comportamento foi resolvido.
Medir também agência, oportunidades legítimas aproveitadas, tempo/rotina e custo de comandos.
Não criar cota de antagonismo, ciúme, ultimato ou side quest de vínculo. O autor esclareceu nesta
auditoria: NPCs podem discordar e ter necessidades próprias; a proteção existente evita que
obrigações afetivas tomem a campanha. A regra não está autorizada a mudar.

Preparação e evidências em `dev/playtest/auditoria_mestre_2026_11_11/`; laudo concluído em
`laudo_independente.md`. O piloto foi concluído em T000011: dez ações,
mais setup e consultas; o autor limitou a última extensão a um turno, respeitado. Roubo, mentira,
restituição e conhecimento tiveram resultados coerentes; o auditor não demonstrou `SEM_SISTEMA`
nem recusa indevida. Execução da delegação e check de capacidade falho ficaram sem cobertura.
As observações de instrumentação do laudo estão em AM-20261111-09 e 10. A nota antiga do j3 saiu da caixa de abertos: a leva 132 em
`dev/achados_feitos.md` já registra seu encerramento no T14; o piloto antigo não foi reiniciado.
**O que permanece aberto para decisão:** como avaliar a condução com check falho, PC overpower,
histórico longo e prestação de contas concluída. Recomenda-se definir casos e medir o que chega ao
contexto do Mestre antes de ampliar instruções ou automatizar novos lembretes. Não há autorização
para continuar o episódio atual: ele terminou no limite pedido pelo autor.

### AM-20261111-06 · [DEV] Cobertura de simulação: identificar ação sem sistema ou com resolução insuficiente

2026-11-11 · **diretriz explícita do autor nesta auditoria**, não alegação de defeito já reproduzido:
«quero um RPG que seja uma simulação também [...] tudo deve ser possível de fazer dentro desse mundo»,
emergindo em texto. O autor pediu registrar em achados quando faltar sistema, citando roubo e
delegação como exemplos. Os casos confirmados devem nascer com evidência, não com a suposição de
que esses dois sistemas estão ausentes.

**Critério de cobertura:** uma ação coerente com a física, as capacidades e as instituições do mundo
deve ter caminho para ser tentada, resolvida e persistida, mesmo que o autor não a tenha antecipado
como comando específico. Menu é sugestão, não catálogo fechado de ações. A ausência de um comando
especializado não é, sozinha, ausência de sistema se os mecanismos existentes resolvem a ação bem.

**O que registrar nos próximos testes:** intenção do jogador; estado e capacidades pertinentes;
regra/mecanismo consultado; onde a execução ficou sem procedimento, número, consequência, informação
ou persistência; o que o Mestre improvisou; efeito que ficou só na prosa, se houver. Separar:

- fracasso legítimo por dado, oposição, recurso, distância ou disponibilidade do mundo;
- recusa indevida porque o Mestre não reconheceu uma ação permitida ou o caminho já existente;
- `SEM_SISTEMA`: falta procedimento para resolver/persistir a ação;
- `SISTEMA_RASO`: há procedimento, mas o alcance, os custos ou as consequências dependem de números
  e decisões arbitrários do Mestre.

**Aplicação ao piloto:** expandir as entradas para incluir tentativa de roubo e tarefa delegada,
se a cena oferecer alvos/condições legítimos. A indisponibilidade de substituto para Carla em
T000003, decidida pelo oráculo, é limitação factual naquele momento; não demonstra falta de sistema
de delegação. Candidato comportamental novo vai com turno e evidência, separando dado e arbitragem.

**Recomendação do Codex, aberta:** priorizar mecanismos reutilizáveis (intenção, oposição, recursos,
transferência, prazo, execução autônoma e prestação de resultado), conectados às cinco camadas do
estado, antes de multiplicar comandos para cada verbo. Testar o ciclo completo: furtar não termina
em «conseguiu» sem mudar posse e percepção pertinentes; delegar não termina em «aceitou» sem o NPC
guardar a tarefa e tentar executá-la no tempo do mundo. O conhecimento de cada um continua limitado
ao que percebeu; um ato oculto não concede reação onisciente. Não tornar todas as ações automáticas
nem trocar a simulação por um roteiro de punição/recompensa. Medir protocolo e custo cognitivo para
o Mestre conseguir conduzir essas ações no jogo real.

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

**Evidência:** operações e termos de T000007 no transcript/registro do piloto. A passagem de tempo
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

### AM-20261111-08 · [DEV] NPC_NO_VECTOR ignora comunicação direta já entregue ao PC

Auditoria iniciada em 2026-11-11 · `piloto_mestre`, T000005 · **achado do Codex no piloto; recomendação aberta.**

**Observado:** Carla patrulha fora de cena; o turno contém `knowledge_changes` com `holder: pc_ana`,
`source: told`, `via: npc_carla` e o relato das patrulhas e da feira. A narração informa que Carla
contou a Ana. Apesar disso, o apply emite `NPC_NO_VECTOR` para Carla, dizendo que a ação não tem
caminho até o PC. O aviso não bloqueou nem apagou o conhecimento; gerou uma pendência aparente
de comunicação que o próprio turno já tinha entregue.

**Causa verificada:** `_check_offstage_initiative` exclui tanto o NPC quanto o PC no predicado `told`;
o predicado de testemunhas/coatores também exclui os dois. No caso não havia rumor ou agendado que
calasse o aviso. A leva 59 já corrigiu coautor NPC como vetor; este é outro caminho, entrega direta
ao PC por conhecimento, não reabertura daquele caso.

**Esperado:** comunicação pertinente que já chegou ao PC não exige terceira pessoa para ter vetor.
**Evidência:** decisão de Carla, `knowledge_changes`, narração e aviso de T000005 no transcript e
registro do piloto; `engine/apply_npc.py#_check_offstage_initiative`.

**Recomendação do auditor:** reconhecer a entrega direta pertinente ao PC, preservando a checagem
de origem/assunto/evento da ação para não calar o aviso com qualquer `know` não relacionado. Testar
relato direto/carta entregue, comunicação ainda não entregue e conhecimento sobre outro assunto.
Medir nos registros reais antes de ampliar a heurística; não transformar o aviso em bloqueio.

### AM-20261111-09 · [DEV] Contador de crime não reconhece furto apresentado em cena

Auditoria iniciada em 2026-11-11 · `piloto_mestre`, T000008–T000011, base `3ef2e8b8` · **defeito baixo de
instrumentação encontrado pelo auditor independente; recomendações abertas.**

**Observado:** T000008 apresenta a retirada clandestina da espada, com sucesso de Mãos Leves,
transferência do item e `events[1].type: crime`. Ao fim de T000011, o recap e
`agent_state/world.json#turns_since_theme.crime` dizem dez cenas sem crime. A descrição concreta do
furto não casa com a regex temática: o contador consulta a prosa e não aproveita o evento crime
nesse caso. O furto em si persistiu corretamente, com conhecimento restrito.

**Esperado:** o diagnóstico de tema ausente deve reconhecer o que já foi mostrado. Não exigir que
o narrador acrescente «furto», «roubo» ou «crime» a toda descrição de um ato desses. O erro pode
gerar cobrança de tema e pressionar o GM a introduzir outra ocorrência sem necessidade; o episódio
não chegou a demonstrar tal efeito posterior.

**Evidência:** `laudo_independente.md`, seção de candidatos; T000008, E000022, contador final e
recap no `transcript_mestre.md`/`registro_piloto.json`.
**Recomendação do auditor:** aproveitar evidência estruturada pertinente à cena, além do texto.
**Ressalva do Codex:** um crime de NPC fora de cena e ainda desconhecido não equivale a tema mostrado
ao jogador; testar também esse negativo, além do furto em cena sem palavra da regex e de uma
menção sem ocorrência. Não alterar diais ou forçar nova trama para compensar erro de contagem.
Arquivos: `engine/apply.py#_clean_world_lines`, `rules/narration.json#clean_world`,
`engine/world.py#theme_carriers`.

### AM-20261111-10 · [DEV] NAME_UNREGISTERED toma «Restituição» por nome próprio

Auditoria iniciada em 2026-11-11 · `piloto_mestre`, T000010, base `3ef2e8b8` · **defeito baixo de
instrumentação encontrado pelo auditor independente; não bloqueou o turno.**

**Observado:** o lote com a linha mecânica «🪙 Restituição: ...» foi aceito, mas gerou
`NAME_UNREGISTERED`. O Mestre mudou só a linha para «🪙 4 cobres devolvidos: ...», recarregou a
narração e o aviso sumiu. A restituição, o débito de quatro e a cena permaneceram os mesmos.

**Esperado:** rótulo de consequência mecânica não representa pessoa ou lugar novo. O falso positivo
levou a uma chamada extra do montador e reescrita sem benefício para a história ou o estado.
**Evidência:** transcript T000010, comandos de aviso e ajuste; laudo independente. O rascunho
intermediário não está no arquivo de estado final: a ocorrência é sustentada pelo transcript
declarado do Mestre, não por log independente do host. Em T000005 também aparece o aviso com
«Passaram», outro candidato a medir, sem ampliar a conclusão só por esse exemplo.

**Recomendação aberta:** revisar o contexto de detecção em rótulos mecânicos e medir falsos
positivos nos registros reais. Testar esse substantivo comum e um nome de personagem realmente
não registrado; evitar apenas acumular uma lista de palavras especiais ou desligar toda a
checagem de entidades. Não converter a heurística em recusa.
Arquivos: `engine/narration.py#unregistered_names`, `#name_vocab`, `engine/apply_narrative.py`.
