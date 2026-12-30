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

**Reaberto em 2026-11-29 (Demiurgus):** o autor o fechou no pop-up pela medida "0 caso em 569 turnos", que olhou só a don e a dante. A giraud_ashton (repositório DEV, ao vivo) achou o caso no mesmo dia, T000067: a bolsa de cobre do PC confiada à Nadia com troco prometido, gravada como item no inventário dela com `value_copper`, sem saldo nem liquidação (achado DEV-20261129-01 de lá). Esperado agora: medir as três mesas e levar a proposta ao autor.
**Medido em 2026-11-29 (três mesas, 625 turnos):** 1 caso real de custódia, a giraud T000067; don e dante 0 (os acertos do léxico eram 'trocou'). O Mestre gravou certo com o que existe: `inc money.copper -300` no PC, a bolsa como item no inventário da Nadia (`value_copper` 300) e a volta dela agendada. A liquidação (gasto, troco) ainda não aconteceu. Recomendação: esperar a volta da Nadia na giraud; se o troco voltar como `inc` no PC e a bolsa sair do inventário, o caminho de hoje basta e o achado fecha; se a bolsa ficar ou o troco se perder, é a lacuna, e a proposta vai ao autor.
**Conferido em 2026-11-30 (Dev):** a giraud está no T000072, dia 4, 8 h; a volta da Nadia é à noite e a bolsa (`item_bolsa_escrivao`, 300) segue no inventário dela. Segue aberto até a liquidação.
- 2026-12-28 · shaka_tenshinkage/T000006 · a Hinata (degrau quer_muito pela escada refeita no T000005, com os draws do PC) se declarou ao Shaka já na primeira cena de jogo, de uma vez e sem gaguejar, porque o 💗 do turn new manda "age primeiro… se declara de uma vez" e o por_degrau.quer_muito da ficha diz o mesmo; o jogador achou rápido demais e fora do caráter ("Hinata não era tímida?"; na obra ela só se declara ao Naruto na invasão do Pain, anos depois) · esperado: o degrau alto vindo da sessão zero não dispara o ato máximo do por_degrau na primeira cena; o profile.person.governa (o medo, a timidez) e a contradição da ficha pesam no ritmo, e o ato de quer_muito pede cena construída (tempo junto, gatilho) antes · suspeitos: o 💗 do turn new (engine), rules/social.json (escada do gosto, por_degrau), policies/narration.md **[Design]** SISTEMA_RASO · parte DEV feita na leva 361 (o gesto do quer na primeira cena de jogo, o ritmo pelo person.governa e teme no 💗; dev/achados_feitos.md); segue a condução
