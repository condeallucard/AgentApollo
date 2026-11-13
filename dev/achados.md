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

**Evidência reproduzível:** `arquivo/playtest:dev/playtest/auditoria_mestre_2026_11_11/reproduzir.py`, campo `outcome`
da saída `evidencias.json` na mesma pasta da tag. Fixtures temporárias com `strict_rolls`,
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

### 2026-11-12 · [DEV] SISTEMA_RASO · o grau do equipamento não tem escala

2026-11-12 · revisão do Dev (plano Tensura §3+§4 e auditoria AM-06) · **sem decisão do autor ainda.**
**Observado:** `rules/combat.json#festival` diz que o equipamento que sobe um grau no despertar «vai na prosa e no effect do
item (não há escala de grau de item)». O item muda de força só pelo texto que o Mestre escreve no `effect`: o quanto a arma
melhora, e o que isso faz em dano, CA ou durabilidade, sai da cabeça dele.
**Esperado:** subir um grau tem efeito medido, como o rank faz na ficha.
**Para decidir com o autor:** se vale uma escala de grau de item (quantos graus, o que cada um dá, de onde vem no cânone de
Tensura e de MT) ou se o `effect` em texto basta. Medir antes quantos itens das mesas teriam grau. Não inventar a escala
sem pesquisar o cânone antes (Tensura gradua os itens; buscar a escala na fonte, não de memória).

### PC2-20261112-01 · [DEV] SISTEMA_RASO · duração do repouso leve depende de adjudicação

2026-11-12 · piloto_cego_2, mensagens 6–7, T000010/TR0001 e T000012 · base congelada `2d55c179`.
**Observado:** o jogador perguntou quantas horas recuperariam os 25% de mana. O Mestre declarou que a regra só fixa
o percentual e gravou uma regra de mesa de 60 minutos contínuos; depois aplicou 100 minutos de exame, refeição e
repouso, creditando 375 de mana apenas pela hora de repouso. O auditor confirmou a distinção: percentual da base,
duração da TR0001. A aplicação foi coerente; não houve recuperação concedida pelo teste falho anterior.
**Esperado:** a duração ou sua fonte deve ser consultável antes de comprometer mana e prazos. É lacuna temporal
estreita, não ausência de sistema de recuperação nem evidência de que 60 minutos seja o valor ideal.
**Menor recomendação:** fixar ou apontar a duração na regra de recuperação já existente, com decisão do autor e fonte;
não criar comando ou subsistema novo. A adjudicação legítima deste episódio fica preservada; nenhuma regra foi corrigida.
**Deduplicação:** buscados descanso leve, repouso, recuperação, mana e hora nos abertos e resolvidos; o teto de absorção
de um poder externo é assunto distinto. Arquivos: `universes/mushoku_tensei/rules/magic.json#recovery`, condução do repouso.

### PC2-20261112-02 · [Design] INCOERÊNCIA · resumo testemunhado mistura percepções de locais diferentes

2026-11-12 · piloto_cego_2, mensagens 5 e 12, T000009/E000029 e T000019/E000073 · auditoria independente.
**Observado:** Marta recebeu K0099 como testemunho certo, incluindo conversa anterior com Greta/Kurt e a finalidade
privada de examinar a folha, embora presenciasse apenas o pedido da taverna. Bram recebeu K0231 com a referência à
folha privada porque o evento do esboço juntou o que só Hugo sabia à parte mostrada ao artesão. Foram duas ocorrências;
não houve uso narrativo observado desse saber nem revelação da verdade central do mistério.
**Esperado:** testemunho registra só o que aquela testemunha percebe ou recebe por relato; conhecer o esboço não dá
acesso ao material privado guardado junto dele.
**Menor recomendação:** separar eventos por conjunto de percepções, ou usar o `public_summary` existente para a parte
visível. Não criar outro sistema de conhecimento. **Não reabre o conserto de 06/10:** a cópia automática e a opção de
resumo público já foram tratadas no Dev; estes são novos casos de condução que não usaram essa separação, inclusive
entre locais, fora da situação original de dedução/segredo explícito. Nenhum conhecimento foi retificado nesta leva.
**Deduplicação:** buscados testemunha, resumo, conhecimento e public_summary nos dois arquivos de achados, também no
main corrente. Arquivos: `gm/turn.md`, `gm/knowledge.md`, `docs/state_format.md` (eventos e testemunho).

### PC2-20261112-03 · [Design] BUROCRACIA · criação excedeu o limiar medido do piloto

2026-11-12 · piloto_cego_2, sessão zero, T000001–T000003 · 13 mensagens de jogo, parada solicitada pelo autor.
**Observado:** a criação válida consumiu 40 comandos executados e 259,353 KiB de texto retornado por ferramentas.
O jogo consumiu 186 comandos e 547,229 KiB: médias de 14,308 comandos e 42,095 KiB por mensagem. Razões da criação:
2,796× e 6,161×, acima do limiar de 2× definido para esta leva. Houve 32 diagnósticos de recusa na criação, que não
equivalem a 32 comandos recusados. Três comandos condicionais não executados foram retirados da contagem geral.
**Esperado:** medir criação separadamente e reduzir as tentativas evitáveis sem retirar os dados necessários da mesa.
KB é proxy uniforme do texto registrado, incluindo envelopes e truncamentos visíveis; não mede atenção ou raciocínio.
**Menor recomendação:** conferir os exemplos/moldes vigentes antes do primeiro lote e só aplicar após aceite do lote;
medir a economia dessa condução antes de mudar o contrato. Não se propõe afrouxar retratos, bolsa de NPC ou outras
guardas já decididas, nem se promete eliminar todo o custo inerente de criar PC, mundo e elenco.
**Deduplicação:** conferidas criação/sessão zero/BUROCRACIA nos abertos e resolvidos. O antigo limite de tamanho do
turno e sua divisão em três etapas permanecem resolvidos; o achado é esta medição de custo, sem mudança de estrutura.
Arquivos: `.agents/skills/rpg-start-campaign/SKILL.md`, `gm/character_creation.md` (sequência e referências existentes).
