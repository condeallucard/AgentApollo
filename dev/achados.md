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

> **Série AM-20261111 (auditoria do Codex), decidida com o autor em 12/11.** Feitos: 02, 03, 04, 08, 09 e 10 (leva 144)
> e 05 (Designer), em `dev/achados_feitos.md`. Seguem abertos: 01 (medir antes, no próximo piloto com check de capacidade
> falho fora de combate), 06 (vai para `agents/author_profile.json`) e 07 (espera uma liquidação real). O texto original
> da série está no commit `e0868f5d`.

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

**Decisão do autor (12/11): medir antes.** Nas mesas reais, 93 checks e 22 falhas, todas respeitadas na amostra; o jogador
vê a linha 🎲. Fica aberto até um piloto com check de **capacidade** falho **fora de combate** (o laudo não cobriu esse
caso). Só se aparecer na prática se desenha a ligação (o Claude a desenha, não vai a recado).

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
