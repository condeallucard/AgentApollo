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

### AC-20261112-02 · [DEV] O corpo copiado da ficha com uma palavra trocada escapa do PORTRAIT_COPY (Mila)

2026-11-12 · don_asura T000069 · achado do autor («canela clara e canela torrada… era para estar diferente?»).

**Observado:** a prosa diz «O mamilo, cor de canela torrada, mais escuro que a aréola», e a ficha diz «cor de canela
torrada, mais escuros que as aréolas de canela clara». É a oração da ficha com o número mudado. O `copy_hits`
(`engine/portrait.py`) compara trechos de 5 palavras iguais, e o plural já quebra a igualdade, então nenhum trecho bate.
A cor em si está certa e fica: a ficha fixa o corpo, e uma cena não muda a cor dele.

**Esperado:** a cor sai pela cena (a luz, o contraste com a pele, o que o Don vê), não pela oração da ficha. O
`PORTRAIT_COPY` pega a quase cópia.

**Para medir antes:** normalizar os trechos (plural, artigo) aumenta os acertos sem acusar a língua? O laudo da leva do
recado nº 40 media de 0 a 4 trechos na língua comum, e de 6 a 15 na cópia.

### AC-20261112-03 · [Design] Comitiva da rainha marcada para esta noite e ainda a quatro dias da estrada

2026-11-12 · don_asura, SCH0007 vencido no T000078 e ainda due no T000081 · achado durante o jogo.

**Observado:** o fato e o SCH0007 dizem que Isolde, Erik, Lena, Ingrid, Berta e Anna entram no Palácio de Prata ao anoitecer do dia 8. O humor dela é «a estrada acabando». A ficha continua em `loc_terras_bluewolf`, e a rota até `loc_ars` está em 4 dias. O apply não cumpriu o prazo: o dia virou com ela longe, e o evento espera quem a traga.

**Esperado:** ou a viagem já tinha consumido os dias (ela perto de Ars quando a noite cai), ou o prazo é o dia da chegada real. As duas coisas juntas não fecham.

**Etiqueta:** SISTEMA_RASO no sentido de que o prazo existe e a rota existe, e a condução teria de escolher um dos dois sem um procedimento que reconcilie «chega esta noite» com «4 dias». Não é falha de dado.
