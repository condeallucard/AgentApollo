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
> TNS-08, 10, 11, 12 e SIM-03; a leva 163 corrigiu os LE-01 a 04 e fechou o 07. Seguem: AM-07 (espera uma liquidação real),
> LE-05 e LE-06 ([Design], condução) e MED-01 (o que medir no próximo piloto).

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
### LE-20261114-05 · [Design] Leitura literal demonstrada sem solicitação específica

**Etiqueta:** `PASSOU_INDEVIDO`. **Natureza:** condução do Mestre; a capacidade de Rafael está no build e não está sendo negada.
**Capacidade esperada:** demonstrar a evolução funcional preservando a escolha do dono sobre o uso de leitura mental.
**Entrada:** A/T000146, jogador repete a dúvida da alça e pede comparar a resposta e mostrar diferença prática.
**Resultado:** o GM fez Rafael ler literalmente um pensamento de Erik sem perguntar se esse era o uso desejado. O dado lido foi persistido e serviu à conversa em T147, mas o jogador apontou a iniciativa como incômoda e proibiu novas leituras sem pedido. A restrição virou G7 e foi respeitada depois.
**Evidência** (tag `arquivo/playtest-leva-e`): `dev/playtest/leva-e/evidencias/A/T000146.json` (`knowledge_changes`, intenção do NPC e narrativa), T147 (`agent_state`/G7) e `evidencias/impressoes.md` (avaliação do jogador A).
**Impacto/alternativa:** Rafael pode oferecer a demonstração e esperar a escolha específica, sem inventar incapacidade anterior do Grande Sábio ou moralização de NPC. Não é prova de falta de regra, não autoriza limitar o poder por prudência e não foi corrigido por retcon no piloto.

### LE-20261114-06 · [Design] Pedido de sugestão de barreira virou cast e canto escolhidos pelo GM

**Etiqueta:** `PASSOU_INDEVIDO`. **Natureza:** interpretação/execução do Mestre, não falha do cálculo de mana.
**Capacidade esperada:** sugerir posição e forma seguras, parar na escolha pendente e respeitar o canto pleno padrão quando o jogador não escolheu outro.
**Entrada:** A/T000148: “quero testar uma barreira de 7.500... Peço a Rafael que indique uma posição e uma forma de conter o efeito...”.
**Resultado:** o GM escolheu cúpula, executou o cast, pôs “Multilayer Barrier!” na boca do PC e usou `--chant nome` sem pedido. O comando avisou `MANA` sobre essa escolha; o lote passou. O jogador confirmou depois que ainda estava pedindo a proposta e faltou escolher realizá-la.
**Evidência** (tag `arquivo/playtest-leva-e`): `dev/playtest/leva-e/evidencias/A/T000148.json#casts/narrative`, `comandos-A.jsonl` (cast e aviso), `evidencias/impressoes.md`.
**Nota do Dev (14/11):** o nome da magia na boca do PC é regra do autor (todo cast sai com o nome dito, estilo anime, mesmo baixo),
e `--chant nome` é o «nome declarado» de `rules/magic.json#amplification_chant` (+10%, sem tempo), não um defeito. O que fica para o
Designer é só a sugestão que virou execução antes da escolha.
**Impacto:** o engine corretamente calculou e persistiu 7.500 de custo, 60.000→52.500, demonstrando capacidade acima do antigo máximo de 6.000. Isso não torna a condução aprovada. **Alternativa:** apresentar forma/posição e aguardar, ou executar só quando a ação autorizar a proposta; manter pleno sem solicitação de nome/curto/silêncio. Registro aplicado permaneceu intacto e a cópia foi destinada à remoção.

### MED-20261114-01 · [DEV] O que o próximo piloto mede (o playtest E rodou sem a leva 162)

**Tipo:** pendência de medição, não defeito. O playtest E usou o engine de antes da leva 162, então não mediu: o Grande Sábio
pelo anime (`SAGE_ALOUD`, `voice.thought`, cartão 🎭 por estágio; o autor achou que ainda não chega perto), o modo automático
(`conditions.automatico`), a Voz no sono com `world_voice.of` (LE-03) e a dádiva fora do `BOND_STALE` (LE-04). Ficaram sem
exercício também: o negativo do TNS-08 (executor sem a capacidade), Presentes e ressurreição (Genealogia vazia), o alcance anônimo
da Voz e o AM-01 (check de capacidade falho fora de combate). **Método** (lições do E, `LE-07` no relatório): fichas, menus e quadro
prontos antes da cena; adiamento de compromisso reagendado; conferir a saída do `turn add` antes do `apply`; um log por executor;
`turn new --json` agora traz o `briefing` inteiro (🌱, 🫂, 🧠). Comparar o Sábio com o anime, cena a cena.

