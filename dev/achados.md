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

> **Estado dos abertos (14/11, leva 163).** O playtest P01–P12 do Codex (leva E, tag `arquivo/playtest-leva-e`) fechou
> TNS-08, 10, 11, 12 e SIM-03; a leva 163 corrigiu os LE-01 a 04 e fechou o 07; a 164, os LE-05 e 06. Segue o AM-07 (espera uma liquidação real); MED-01, TNS-20261114-01 e 02
> fecharam na leva 171.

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
- 2026-11-20 · don_asura/T000270 · O agendado SCH0030 ("Prazo que o herdeiro deu à rainha para voltar do sul", dia 19) ficou pending e no 📅 do cabeçalho por seis dias, depois que o Don voltou do sul pelo Movimento Espacial e esteve com a rainha em Ars; o jogador cobrou ("eu já voltei do Sul... e ela já sabe"), e o Mestre o cancelou por fix · esperado: agendado de prazo de volta ("voltar de X") com o PC entre os atores se fecha, ou o engine avisa, quando o PC chega ao lugar do agendado ou entra em cena com o outro ator antes do prazo **[DEV]**
- 2026-11-20 · don_asura/T000286 · O `apply` acusou `NAME_UNREGISTERED` para "Degenerado" na prosa da fase do sono do Festival, no turno em que o traço foi sacrificado e removido (`op remove pc_don abilities.traits[id=degenerado]`); o nome existia na ficha até o próprio lote · esperado: nome de traço que o lote remove (sacrificado no Festival, ou removido por qualquer motivo) conta como registrado na prosa do mesmo turno, ou o aviso aponta o traço removido em vez de pedir ficha **[DEV]**
- 2026-11-20 · don_asura/T000285, T000287 · O anúncio da Voz do Mundo no começo do Festival da Colheita saiu com `heard_by` só do quarto (o Don e as cinco criadas), e o engine aceitou; o autor cobrou: "pelo nível do marco a voz deveria ser no mundo literalmente; quando o Rimuru virou Lorde Demônio todo mundo ficou sabendo" (TR0001 já manda o alcance pelo tamanho do marco: supremo, o mundo inteiro). Corrigido por retcon com 32 linhas `know` à mão (T000287) e, no despertar, 38 ids em `heard_by` (T000291) · esperado: (a) o `world_voice` do Festival (Iniciação e despertar) e de marco maior/supremo recusa ou avisa quando o alcance fica abaixo do da TR0001; (b) um `heard_by` de escopo (`"mundo"`, `"reino:<id>"`, `"regiao:<loc>"`) que dá o saber a todo vivo com ficha no alcance e paga a fama das regiões, sem listar id por id; (c) um `meta.retcon` que amplia o alcance de um anúncio já aplicado sem o `ASLEEP_ACTS` do PC dormindo (foi preciso `set intent.actor ""`) **[DEV]**
- 2026-11-20 · don_asura/T000286–T000292 · O Grande Sábio virou Raphael (traço `grande_sabio` com o nome, o stage 2 e o effect novos), mas o resto do poder continuou preso ao Grande Sábio: a ficha `npc_grande_sabio` (nome, voz "só rótulos", personalidade "exato e mecânico"; o Mestre corrigiu por `fix` no T000292), o `config.patron.name` e o domínio ("Patrono: Grande Sábio" no recap), o 📌 fixo ("Fixo de Grande Sábio"), os rótulos da voz no bloco 🧠 e o `PATRON_GIFT_REFUSAL`, que conta "Negativo" como negativa da dádiva mesmo quando é a piada do Raphael no E36 ("é impressão sua"; o Mestre trocou a fala para passar) · esperado: o stage da evolução declarada (`mechanics.evolves` com `into`) leva junto o nome do NPC da dádiva, o `config.patron`, o fixo e um perfil de voz por estágio (Raphael pelo E36: fala fluente e nega que mudou, sugere caminhos com "Recomendado" e pergunta se o dono está pronto, humor seco, trata por senhor às vezes, coordena as habilidades: o Beelzebuth executa, o Raphael ordena), em vez de o Mestre remendar a ficha por fora; e a regra do Modo Automático no sono do Festival diz quando o Raphael toma o corpo (no E35 ele usa o corpo para terminar o que o Festival pede: o Beelzebuth devora e a ressurreição; no E36 não há uso do corpo nos três dias) **[DEV]**
- 2026-11-20 · don_asura/T000291 · `NAME_UNREGISTERED` acusou "Reforçada" (de "Réplica Reforçada", habilidade escrita no effect do traço novo `lorde_demonio_verdadeiro` do mesmo lote) e "Degenerado" (traço removido no T000286) · esperado: nome de habilidade que está no effect de um traço do portador, ou num traço que o lote remove, conta como registrado **[DEV]**
- 2026-11-20 · don_asura/T000291 · O cartão do Festival (`gm/festival.json#despertar`) põe o Fator Dragão no estágio 2 no despertar, mas o effect do traço `fator_dragao` diz "no estágio 2 (no Festival, quando o Veldora sai do selo…)"; o engine não cobrou nenhum dos dois e o Mestre deixou o estágio 2 para o turno da libertação do Veldora, que no E36 é decisão do dono depois de acordar · esperado: uma fonte só para o gatilho do estágio 2 (o despertar ou a libertação) e o `FESTIVAL_INCOMPLETE` conferindo a que for escolhida **[DEV]**
