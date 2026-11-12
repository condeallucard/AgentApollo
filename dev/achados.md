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

> **Revisão do Dev (Claude, 2026-11-12) da série AM-20261111, decidida com o autor (pop-up, 12/11).** Medido nas mesas
> reais (dante e don), além das sondas de `reproduzir.py`:
>
> | Achado | Medido | Decisão do autor |
> |---|---|---|
> | 10 · nome falso depois de emoji | 649 linhas de narração começam por emoji + maiúscula; o «🕰️ Dia» do cabeçalho cai no mesmo buraco | leva 144 (Codex) |
> | 08 · `NPC_NO_VECTOR` com relato já entregue ao PC | 2 de 148 iniciativas reais (dante T000087, Pernida e Gerard) | leva 144 (Codex) |
> | 03 · humor regravado igual | 8 de 500 «movimentos» na dante | leva 144 (Codex) |
> | 09 · furto em cena não zera o crime | o evento `crime` existe; 0 nas mesas reais (ganho pequeno, correto) | leva 144 (Codex) |
> | 02 · consequência de relógio cheio some na retomada | 1 real (dante T000176, Walter; materializado ao vivo no T000177) | leva 144 (Codex): o agendado vencido |
> | 04 · cadência × conquista | relógios reais dos dois tipos: processo («se ninguém impedir») e conquista («Derrubar o herdeiro») | leva 144 (Codex): o texto segue o engine |
> | 01 · dado falho, desfecho de sucesso | 93 checks reais, 22 falhas, todas respeitadas na amostra; só a sonda adversarial provoca | medir antes (no próximo piloto) |
> | 05 · método de avaliação | — | com o Designer |
> | 06 · diretriz de simulação | preferência fixa do autor | vai para `agents/author_profile.json` (fora da leva 144) |
> | 07 · custódia na delegação | sem liquidação real observada | espera |
>
> O texto original de cada achado está no commit `e0868f5d`; os da leva 144 foram reescritos abaixo como recado.

> **Leva 144 — recado ao Codex (escopo fechado; vale tudo o que está aqui, e só isso).** Aplique AM-10, AM-08, AM-03,
> AM-09, AM-02 e AM-04, **nessa ordem, um commit por achado**. Regras da leva, todas obrigatórias:
>
> 1. Worktree novo, branch `leva-144`, a partir do `main` atual. **Não** faça merge, rebase no main, push nem force: o
>    Claude revisa a branch e junta.
> 2. **Não** toque em `campaigns/`, `design/`, `canon/`, `universes/mushoku_tensei/source/` nem `dev/playtest/`. Nenhuma
>    campanha precisa de ajuste nesta leva.
> 3. Cada achado diz o arquivo de teste. **Não** crie arquivo de teste novo nem nomeie nada pela leva. Antes de cada commit,
>    confirme que cada teste novo **reprova no código antigo** (restaure a função antiga temporariamente) e passa no novo.
> 4. Durante a leva rode só o arquivo afetado (ex.: `python3 -m unittest tests.test_narration`). No fim, a suíte inteira
>    uma vez: `python3 tests/paralelo.py -j 4`. Se falhar, corrija e rode de novo.
> 5. Mensagem de commit em português, no padrão do projeto, **sem** prefixo `fix(...)`: `Leva 144: <o que muda> (AM-NN)`.
> 6. A cada achado feito: tire o bloco dele daqui. No fim, um commit só de docs põe no **topo** de `dev/achados_feitos.md`
>    um registro curto da leva (`Leva 144 (Codex, <data>) · auditoria AM-20261111:` e uma linha por achado: o que mudou, o
>    teste, o hash do commit). **Não** copie o texto do achado. **Não** mexa nos achados 01, 05, 06 e 07 nem neste quadro.
> 7. Arquivos LF: confira que nenhum arquivo tocado virou CRLF.
> 8. **Nenhum** aviso vira recusa. **Nenhuma** lista de palavras nova. **Nenhum** comando, flag ou campo de turno novo além
>    do que o achado pede. Não refatore o que o achado não cita.
> 9. Ao terminar, responda com a branch, os commits, os nomes dos testes novos e o resultado da suíte. Nada de relatório
>    em arquivo.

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

### AM-20261111-02 · [DEV] Consequência de relógio cheio some do recap na retomada (leva 144, Codex)

**Problema:** quando um relógio enche no tick, o engine grava o evento `type: clock` e põe a tarefa «decidir o que isso
muda» só no `pending` daquele tick. Na retomada o recap não a mostra mais (sonda `reproduzir.py`, campo `thread`; caso
real: dante T000176, o relógio do Walter). **Decisão do autor:** o relógio cheio cria um **agendado vencido que não
expira**, que o recap mostra até um evento ou decisão o quitar com `--fulfills` (mecanismo que já existe).

**Mudança (só isto):**
1. `engine/world.py#compute_tick`, nos três lugares onde um relógio enche (relógio de facção, `clocks` da ficha da
   facção; relógio de poder, `world/political_map.json`; relógio de fio, `threads.json`): além do evento e do `pending`
   que já existem, junte numa lista local um agendado
   `{"id": "CONSEQ_<ref>_<end_abs>", "day": end_abs, "status": "due", "reminder": True, "consequence_of": "<ref>",
   "description": "Consequência devida — <nome>: <on_complete>"}`, com `<ref>` = id do fio, `<id da facção>_<id do
   relógio>` ou id do poder, e `<nome>` = o título do fio, o nome da facção ou o do poder.
2. Depois de carregar o `ws` (`agent_state/world.json`) e de chamar `_fire_scheduled`, acrescente esses agendados em
   `ws["scheduled"]`, pulando id que já exista lá.
3. `engine/world.py#_fire_scheduled`: primeira linha do laço, `if s.get("consequence_of"): continue`. A consequência
   **nunca** vence, expira nem acontece sozinha pelo dia.
4. As três frases do `pending` ganham, no fim: `; fica no recap como <id> até o evento ou a decisão que a concretiza levar
   --fulfills <id> (sem efeito além do que já se vê: um evento world que diga por quê, com --fulfills)`.
5. `engine/memory.py`, onde o recap escreve `📅 Vencido, à espera da cena: …` para `scheduled_due`: o agendado com
   `consequence_of` sai como `⏳ Consequência devida: <description> (<id>) — o evento ou a decisão que a concretiza leva
   --fulfills <id>`; os outros ficam iguais.
6. Docs, uma frase cada: `docs/state_format.md`, na seção do `scheduled`, o campo `consequence_of` (criado pelo tick, não
   expira, fecha com `fulfills`); `gm/time_and_world.md`, no item «⏰ relógios… cheios viram evento», acrescente que a
   consequência fica no recap (⏳) até o `--fulfills`.

**Testes** (em `tests/test_world_tick.py`, perto de `test_thread_completes_without_the_pc`):
- fio que completa cria o agendado `due` com `consequence_of` = id do fio, e o texto do recap tem `Consequência devida`
  e o id;
- avançar mais 1 dia e depois mais 10: o agendado continua `due` (não vira `done` nem `missed`) e continua no recap;
- um turno com evento `fulfills: <id>` fecha o agendado (`status: done`) e o recap deixa de mostrá-lo;
- relógio de poder do mapa político que enche cria o seu agendado;
- `validate` da campanha de teste continua sem erro depois do tick.

**Não fazer:** não reabrir nem editar o evento `clock`; não mudar como o relógio enche; não bloquear a próxima ação nem
criar recusa; não criar comando, side quest ou exigência de o PC testemunhar; não mexer nos agendados comuns.

### AM-20261111-03 · [DEV] Regravar o mesmo humor conta como movimento de NPC (leva 144, Codex)

**Problema:** `engine/apply_npc.py#npc_moved` conta como movimento qualquer chave de `NPC_WANT` (`mood`, `intentions`,
`plan`, `goals`, `trajectory`) presente no `agent_state` da decisão, mesmo com o valor igual ao atual. Bruno com
`mood: atento` e `static_decisions: 5` regrava `atento` e o contador vai a 0 sem aviso (sonda, campo `npc`). Na dante,
8 de 500 movimentos eram regravação igual.

**Mudança (só isto):**
1. `npc_moved(turn, d, before=None)`: com `before` (um dict com o estado do NPC antes desta decisão), uma chave de
   `NPC_WANT` no `d["agent_state"]` só conta se o valor for **diferente** de `before.get(chave)`. Sem `before`, o
   comportamento de hoje. A parte das ops (`state_changes` no `agent_state/<npc>.json`) **não muda**: op continua
   contando como movimento.
2. No apply (o bloco das decisões em `apply_npc.py`, onde se faz `state = c.load_copy(rel, …)` e depois
   `state.update(upd)`): guarde `prior = copy.deepcopy({k: state.get(k) for k in NPC_WANT})` **antes** do
   `state.update(upd)` e chame `npc_moved(turn, d, prior)` no cálculo de `still`. Duas decisões do mesmo NPC no mesmo
   turno: a segunda compara com o estado depois da primeira (é o que o `load_copy`/stage já dá; confira).
3. `engine/narration.py#depth`: mantenha, por NPC, os últimos valores de `NPC_WANT` vistos nas decisões anteriores da
   janela (do `agent_state` de cada decisão) e passe como `before`; NPC sem valor anterior na janela usa `before=None`.

**Testes** (em `tests/test_knowledge.py`, perto de `test_npc_static_warns_until_mood_intention_or_plan_moves`):
- repetir o mesmo `mood` não zera `static_decisions` e, no limite, dá `NPC_STATIC`;
- mudar o `mood` zera;
- op `set` no `agent_state/<npc>.json` (`mood`) no mesmo turno zera, como hoje;
- `keeps` continua zerando como hoje;
- `depth` não conta como `moved` a segunda decisão com o mesmo `mood`.

**Não fazer:** não transformar o aviso em recusa; não exigir mudança a cada conversa; não comparar texto «parecido»
(só igualdade exata); não mexer no `keeps`.

### AM-20261111-04 · [DEV] Cadência de relógio × «segmento é conquista concreta» (leva 144, Codex: só texto)

**Problema:** `universes/mushoku_tensei/policies/gm_conduct.md` §3 diz que o segmento enche só por conquista concreta,
mas `engine/world.py#_advance` enche pela cadência (`cadence_days`), como documentam `gm/time_and_world.md` e
`tests/test_world_tick.py`. **Decisão do autor:** o texto segue o engine (regra da casa: o SM é norte, vale o engine).

**Mudança (só isto):** em `universes/mushoku_tensei/policies/gm_conduct.md` §3, troque o item inteiro
«**Segmento é progresso concreto:** … até darem fruto.» por este texto, literal:

```
- **Cadência é o ritmo de um processo com causa:** o relógio de facção, de
  poder ou de fio enche pelo calendário (`cadence_days`) porque o processo já
  tem causa gravada e só falta o tempo (a sucessão, o prazo, a preparação que
  ninguém impede). O que a facção precisa conquistar contra resistência (achar
  a prova, recrutar quem não quer, derrubar alguém) é ação dela: entra pela
  iniciativa, com `check` pela ficha de quem age; se falha, o Mestre segura o
  relógio (op que adia o `next_tick_day`, com o porquê) em vez de deixá-lo
  encher. Relógio que só teria por base suspeita, pergunta sem resposta ou
  intenção não nasce com cadência: vira iniciativa de NPC até dar fruto.
```

Depois, `grep -rn "progresso concreto" gm/ agents/ .agents/skills/ universes/mushoku_tensei/policies/ docs/` e diga na
resposta final se algum outro texto ainda contradiz o novo (**não** edite `design/`: o `design/BIBLIA.md` §4 «enche quando
o poder faz algo» é do Designer, e o Claude leva a ele).

**Testes:** nenhum (só texto). **Não fazer:** não mudar `world.py`, a cadência nem os testes do tick; não criar tipo de
relógio.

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

### AM-20261111-08 · [DEV] NPC_NO_VECTOR ignora o que o NPC contou direto ao PC (leva 144, Codex)

**Problema:** em `engine/apply_npc.py#_check_offstage_initiative`, o predicado `told` só aceita `knowledge_changes` cujo
`holder` não é nem o NPC nem o PC. Quando o próprio NPC conta ao PC (`holder` = PC, `item.source: told`, `item.via` = o
NPC), o turno já entregou a notícia, mas o aviso sai mesmo assim (piloto T000005, Carla; real: dante T000087, Pernida e
Gerard; 2 de 148 iniciativas).

**Mudança (só isto):** no `told`, conte também o item com `holder == pc` **e** `(k.get("item") or {}).get("via") == npc`.
O resto do predicado fica como está.

**Testes** (em `tests/test_world_tick.py`, junto dos de `NPC_NO_VECTOR`, perto da linha 613):
- iniciativa fora de cena + `know` do PC com `via` = o NPC: **sem** `NPC_NO_VECTOR`;
- a mesma iniciativa + `know` do PC com `via` = outro NPC: **com** o aviso (contar ao PC algo por outra boca não é o
  vetor desta ação);
- sem `know` nenhum: **com** o aviso, como hoje.

**Não fazer:** não calar o aviso por qualquer `know` do PC; não transformar em recusa; não mexer em `seen`, `scheduled`
nem `rumors`.

### AM-20261111-09 · [DEV] Contador de crime não reconhece furto mostrado em cena (leva 144, Codex)

**Problema:** `engine/apply.py#_clean_world_lines` só zera o contador de um tema pela regex da prosa (ou pelas
`content_flags`, no ecchi). O furto do piloto (T000008, evento `type: crime` com o PC, sem «furto/roubo» na prosa) deixou
`turns_since_theme.crime` subindo. **Decisão:** evidência estruturada também zera, sem pedir palavra na prosa.

**Mudança (só isto):**
1. `universes/mushoku_tensei/rules/narration.json#clean_world.themes.crime`: acrescente `"zero_by_events": ["crime"]`.
2. `_clean_world_lines`: o tema também zera quando algum evento do turno tem `type` em `spec.get("zero_by_events")`,
   **não** é `offscreen` e tem o PC em `actors` ou `witnesses`. Junte essa condição com `or` à que já existe (prosa ou
   flags); o resto do bloco (zerar `counts`/`streak`, tirar de `due`, `continue`) é o mesmo.
3. Na `note` do `clean_world`, depois de «Narrar o tema é a única coisa que zera», acrescente: «(ou, no tema com
   zero_by_events, o evento desse tipo com o PC presente: o furto mostrado sem a palavra)».

**Testes** (em `tests/test_world_tick.py`, perto de `test_clean_world_points_to_who_carries_the_theme`):
- cena com evento `crime` com o PC em `actors` e prosa sem palavra da regex: `turns_since_theme.crime` vai a 0;
- evento `crime` `offscreen` ou sem o PC: o contador sobe;
- prosa com «roubo» e nenhum evento: vai a 0, como hoje.

**Não fazer:** não acrescentar `zero_by_events` a outros temas; não mudar diais, `after_scenes` nem a regex; não contar
crime de NPC que o PC não viu.

### AM-20261111-10 · [DEV] NAME_UNREGISTERED toma a palavra depois de emoji por nome próprio (leva 144, Codex)

**Problema:** `engine/narration.py#unregistered_names` pula a palavra maiúscula que abre frase pelo caractere antes dela
(`pre[-1] in ".!?—“\"«:…(*"`, ou linha que só tem `> -*+#|` antes). Emoji não está nessa lista: «🪙 Restituição: …»
(piloto T000010) e o «· 🕰️ Dia 3» do cabeçalho do turno saem como nome sem ficha numa campanha nova (sem a palavra
minúscula no vocabulário). Há 649 linhas de narração nas mesas que começam por emoji e maiúscula.

**Mudança (só isto):** na condição que pula, trate também como começo de frase o `pre[-1]` que é símbolo ou marca
combinante (`unicodedata.category(pre[-1])[0] in "SM"`: o emoji é `So`, o seletor de variação do 🕰️ é `Mn`) e o `·`.
`pre` continua sendo `ln[:m.start()].rstrip()`.

**Testes** (em `tests/test_narration.py`, junto dos de `unregistered_names`, perto da linha 783), numa campanha de teste
cujo vocabulário não tenha «restituição» nem «dia»:
- `"🪙 Restituição: 4 cobres a Bruno."` com Bruno registrado: `[]`;
- `"📍 Praça · 🕰️ Dia 3, manhã"`: sem «Dia»;
- `"🪙 Restituição de Zorvath."`: `["Zorvath"]` (o nome no meio da frase continua pego);
- `"Ela fala com Zorvath."`: `["Zorvath"]`, como hoje.

**Não fazer:** não acrescentar palavras ao vocabulário nem lista de exceções; não desligar a checagem; não mudar `NAME`
nem `name_vocab`; não transformar em recusa.
