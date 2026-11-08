# Handoff do Dev — profundidade: recomendações 1–5, mundo cruel e vida adulta feitos (item 34); j3 pausado no T07 de 30 (2026-10-22)

> Arquivo de retomada do chat Dev depois do `/clear` (temporário: a próxima leva de Dev o reescreve).
> Leia inteiro antes de agir; **comece pelo item 34** (a última leva e o que espera), depois o 33 (a pesquisa). O chat SESSÃO segue em **JOGO** (o autor joga nele):
> **não toque no cursor da campanha** (o `RETOMAR.md` da raiz até o próximo `/sair`, depois
> `campaigns/klein_caelwyn/RETOMAR.md`); o do Dev é `dev/RETOMAR.md` (item 16). Fluxo de sempre: memória "Fluxo Dev ← achados
> do jogo". Durante o episódio do piloto **nada de corrigir regra** (`programa.md` §9).

## 0. Ao abrir: lembre o autor

0. **2026-11-08 (leva 110):** as três pendências da 109 feitas (escolhas do autor por pop-up, as recomendadas): `turn new` do `meta.*` só com 📝, 🧭 e 📎 (dante 7,1 → 0,9 KB) e o `turn add` sem auditar o OOC do meta; `antecipacao`/`impacto`/`residuo` opcionais na assinatura, com rótulo na 🎨; os 102 rascunhos da `gm/` da dante fora, em commit de campanha à parte. **OOC da dante (a migração das seis assinaturas, lote em `dev/playtest/leva110/batidas.txt`) a mandar ao SESSÃO com o aviso ao autor; perguntar se entrou.** O da klein segue em `dev/ooc-pendente.md`.
0. **2026-11-08 (levas 108–109):** 108: turno `meta.*` não consome o menu nem troca a `last_image` (dante T000207). 109 (A+B do autor): o `find` lê fichas, regras de mesa, `gm/` e DNA; 📎 por frase com o `card` do `gm/index.json`; recusa com o como da regra; pedaço que diz para onde ir; índice da dante com 12 cartões (`3b0482c2`). OOC das duas mandado ao SESSÃO. **Na volta (pedido do autor):** o `turn new` enxuto no meta e a limpeza dos rascunhos `T0000xx_*`/`turnoNN_*` de `campaigns/dante_silbern/gm/` (pasta da mesa: por OOC ou commit de campanha separado, com o autor). Proposto também: o 🎨 do Sankt Bogen e dos outros poderes não traz antecipação/impacto/resíduo do `gm/quincy_assinaturas.json` (só escala, cor, som e gesto da ficha); ver a resposta do fim da leva 109.

0. **2026-11-07 (leva 107):** a memória persistente guarda `tags` (o `find` as acha), recusa chave fora do formato e o `memory.amend` acrescenta `related`/`tags`. OOC da dante (amend das M0010–M0012) mandado ao SESSÃO; o da klein (M0082–M0085) em `dev/ooc-pendente.md`.

0. **2026-11-07 (leva 106):** [DEV] da dante T000200–T000203, sem decisão nova: o `set` de objeto em campo que é lista recusa na linha (`BAD_PIECE` com o `--append`; o apply recusa `SCHEMA` no turno à mão), `menu --free` sem texto dá a livre de sempre, e `romance` na aresta é interesse romântico dito ou mostrado (desejo ou noite sem promessa não é; a correção do jogador no T000203). Os OOCs 103–105 da dante entraram (T000192, T000194): `dev/ooc-pendente.md` só com a klein. O OOC da 106 foi direto ao SESSÃO por mensagem. **A 101 está aceita** (teste da imagem da Frida passou em 07/11, `design/MEMORIA.md`); os itens abaixo que a dão como pendente estão velhos. Com o autor: o j3 (pausado no T14 de 30; ele quer o recado do Designer antes) e a raridade por rank (fila do Designer, com pesquisa).

0. **2026-11-07 (leva 105):** [DEV] do Mestre (dante T000193, a cúpula Anhaben sobre aliados). Escolhas do autor por pop-up, as recomendadas: palavra `barrier_over_others` + `engine attack --cupula <portador>` (também com `--cast`); custo igual ao da barreira, pago pelo portador; sem reação. OOC da dante (o turno meta que troca o `anhaben_over_others`, conferido numa cópia) em `dev/ooc-pendente.md`, mandado ao MESTRE no SESSÃO.

0. **2026-11-07 (leva 104, `1ce3f49b`):** [DEV] do Mestre (dante T000191, fama de rumor). Causa: bastava a conta mudar depois da chegada para o rumor contar como pago (o +8 do R0005 escondia R0003 e R0004); o mesmo furo estava no apply e no FAME_UNSOURCED. Escolhas do autor por pop-up: só a operação que cita o id do rumor no reason o paga, os antigos inclusive (`fame.due.paid_by`); título do grupo na conta do grupo pede `as_why` (RUMOR_NAME); trocar conta = `as` + `as_why` (`as_changed`). OOC da dante (quitar R0001/R0002, conta do R0003; o próximo turno de cena recusa até lá) e da klein em `dev/ooc-pendente.md`, mandado ao MESTRE no SESSÃO.

0. **2026-11-07 (leva 103, `23a7fa95`):** recado nº 34 do Designer (o nome do poder na boca, o som do poder grande, o gesto na assinatura), com a crítica do Dev aceita nos seis pontos (canto `nome` + gesto em vez de verso/input; `--power` obrigatório só na `heranca`; menu fora; DNA da Trilha no OOC). Replay: 2 de 4 (T000186, T000189). Designer conferiu e aprovou. OOC da dante em `dev/ooc-pendente.md`, mandado ao MESTRE no SESSÃO junto com o da 104.

0. **2026-11-07 (leva 102):** [DEV] do NPC em corpo fora do `scene.present`, pela decisão do autor ("avisar só nos casos mais claros"): o `EVENT_OUTSIDE_SCENE` passa a olhar o turno de vários eventos, só o evento do lugar da cena (a testemunha entra e a decisão sai, pela medida: a Frida do T000177–T000180 era só testemunha; a decisão não tem lugar e pegava o Elo). Dante 9 de 144 turnos, todos em corpo; klein 24 de 161. "Pronto" enviado ao DESIGNER.

0. **2026-11-07 (leva 101):** recado nº 33 do Designer aplicado (o retrato com idade, silhueta e roupa), com as três críticas do Dev aceitas: `profile.apparent_age` só na raça longeva (e em quem passou do tempo da raça, achado na leva: Gerard e Pernida de 1.000.000 de anos), "veste:" na linha do NPC na entrada e na troca de local, a roupa só do `outfit`. `OUTFIT_MISSING` recusa o NPC novo junto do `PORTRAIT_MARKS`. "Pronto" enviado ao DESIGNER, que confere; o critério de aceite é o parágrafo da Frida em `dev/playtest/leva101/transcript.md` colado pelo autor numa IA de imagem. OOC da dante (depois do ninho) e da klein em `dev/ooc-pendente.md`. [DEV] aberto: NPC em corpo fora do `present` (52 de 145 turnos de cena na dante; proposta em `dev/achados.md`).

0. **2026-11-07 (leva 100):** recado nº 32 do Designer aplicado (Grimório da Alma, Pernida regenera e se copia, Sankt Altar rouba; `SCHOOL_NO_TECHNIQUES`). "Pronto" enviado ao DESIGNER, que confere o diff e `dev/playtest/leva100/transcript.md`. OOC da dante (meta.config do passo 4, conferido numa cópia) em `dev/ooc-pendente.md`, junto com o da leva 99.

0. **2026-11-07 (leva 99):** os 2 [DEV] da dante do T000185 (escolhas do autor por pop-up, as recomendadas): o `create` troca o encontro fechado e abrir campo a campo recusa (`ENCOUNTER_PIECEWISE`; 4 de 4 aberturas nas mesas eram campo a campo, e o Milagre contava o golem antigo); `attack --cast c<n>` fecha o dano de feitiço (acerto pelo check, folga, potência, PV); `turn add why r<n>` dá fonte a rolagem já feita. O OOC da dante das levas 97 e 98 foi aplicado no T000184 (conferido); `dev/ooc-pendente.md` tem o que sobra dela e o da leva 99, e o da klein. A seguir: recado nº 32 do Designer (Grimório, Pernida, Sankt Altar), chegado em 07/11.

0. **2026-11-07 (levas 97 e 98):** leva 97 (`1393798d`): os 3 [DEV] da dante de 07/11. Escolhas do autor por pop-up: recompensa vencida recusa no dobro do prazo (`REWARD_OVERDUE`, um adiamento `reward_deferred`); fama devida rumor a rumor (`FAME_OVERDUE` no 2º turno de cena, quitação `fame_settled`); o autor apontou que os Quincy são linhagem, então a casa (`names.Quincy`) e o rei (`regions`) têm contas separadas e o rumor que cita outro nome do PC diz a conta (`RUMOR_NAME`). Leva 98 (`fedeba5e`): recado nº 31 do Designer (`arc_milestone`, `PORTRAIT_MARKS`), "pronto" enviado; o Designer confere. OOC das duas mesas em `dev/ooc-pendente.md`. A dante joga ao vivo: o engine foi trocado por worktree + `--ff-only`, e o combate não trava nas regras novas.

0. **2026-11-07 (leva 96):** achado [DEV] do T000173 da dante fechado: o `apply` recusa `MENU_UNRECORDED` (narração com menu numerado sem o pedaço `menu`, sinal do lote recusado que sumiu); no `turn add` fica pendente. Medido: 1 de 296 turnos de jogo. Sem recado do Designer (engine puro); o OOC da dante foi entregue ao autor no fechamento.

0. **2026-11-06 (leva 95):** recado nº 30 aplicado: menu de 3 a 5 decisões (`MENU_SIZE`, a livre no número seguinte) e o ritmo `acelerado_total` com o 🚪 em 8 e a cada 8 (`rules/narration.json#menu_size` e `#pace`). Designer confere a leva 95. Simulação do T000169 em `dev/playtest/leva95/transcript.md`. O OOC das duas mesas (DNA) foi aplicado sem commit do estado; entra no próximo `/salvar` de cada mesa. A `demo_roa` também é `acelerado_total` e passa a 8/8 (replay: 0 disparos).

0. **2026-11-06 (leva 94):** Designer confere a leva 94 (recado nº 29). O engine avisa sobre 🎵 e 🎶 em qualquer ponto da narração e confere os ponteiros nas subpastas de `gm/`. Na dante, só Dante ouve o coro e as badaladas. O OOC da Trilha e do ponteiro do Kirchenlied foi aplicado na mesa. Os dois arquivos entram no próximo `/salvar`.

0. **2026-11-06 (leva 93):** recado nº 28 aplicado. A regra de som vive em `rules/narration.json#soundtrack`; a linha 🎵 avisa no montador, no apply e na auditoria. A suíte passou com 751 testes. A abertura, a decisão e o Kirchenlied estão em `dev/playtest/leva93/transcript.md`, para conferência pelo Designer. O OOC do DNA e dos ponteiros do Kirchenlied foi preparado para o DM da dante; confirmar a aplicação na mesa. O OOC da leva 92 na klein continua pendente.

0. **2026-11-06 (leva 92):** o achado T000161 da dante (o Milagre sem número) está fechado pelo recado nº 27 do Designer.
   - O Dev criticou dois pontos (Hoffnung pelo golpe de quem toca; todo traço novo com número), e o Designer e o autor aceitaram. Escolhas do autor por pop-up: os degraus zeram no fim do encontro; o Progresso fere à metade, sem acumular.
   - O autor pediu sem regra nova de "ninguém entende" (o SM XI-5 já diz): só a garantia no ponto de uso, em `combat.json#outside_powers.limits`.
   - O OOC da dante foi colado e aplicado (validate sem TRAIT_INCOMPLETE). O da klein (5 narrative_only, texto no topo de dev/achados_feitos.md, leva 92) espera a mesa voltar.
   - O "pronto" foi mandado ao Designer, que confere o diff. Sobram o j3, quando o autor liberar, e a raridade por rank, só com pesquisa.

0. **2026-11-06 (leva 91, `0083f2d8`):** o achado T000159 da dante ("ninguém quer e ninguém vai atrás") está fechado pelo recado nº 26 do Designer. Antes de implementar, o Dev criticou o recado em 7 pontos e o Designer aceitou.
   - O dia longo (`long_stay.same_day`), a iniciativa em cena com objetivo e `goals[].seeks`, o lugar privado (`private_to`, `SCENE_PRIVATE`), a ausência contada em dias, `fame.draw` (janela + ×2, escolha do autor) e `recruitment_call` ("centenas" = 1000, escolha do autor).
   - Simulações: `dev/playtest/leva91_sim.py` e `leva91_fama_sim.py`. Os 4 casos do recado foram jogados numa cópia da dante; o chamado ficou só como regra.
   - O "pronto" foi mandado ao Designer, que confere o diff. O OOC da dante (quartos na casa da Berta e seeks no G3) foi entregue ao autor no fechamento: perguntar se colou.
   - Sobram o j3, quando o autor liberar, e a raridade por rank, só com pesquisa.

0. **2026-11-06 (leva 90):** os recados nº 24 e 25 do Designer estão feitos, e ele os conferiu e aceitou.
   - Nº 24: só o grupo tem saldo (`economy.json#npc_money`). Crédito em NPC sem money dá `NPC_NO_PURSE`, e entrar na bolsa exige a reason `bolsa:`. A mesada a quem está fora da bolsa é só despesa.
   - Nº 25: casas pequenas e `economy.json#rent`. O `engine price` mostra o aluguel, e o item `aluguel_<imóvel>` tem faixa.
   - As três mesas migraram por turno meta: a demo_roa no T000004, a klein no T000227–T000228 e a dante no T000155 (o SESSÃO aplicou). O autor colou os OOCs das levas 89 e 90, e o `dev/ooc-pendente.md` foi apagado.
   - Simulação em `dev/playtest/leva90_sim.py`. O `dev/achados.md` está sem abertos da dante; sobram o j3, quando o autor liberar, e a raridade por rank, só com pesquisa.

0. **2026-11-06 (leva 89):** os 3 achados abertos da dante fechados. T000150 chefe em rodadas (`ranks.json#scale_resolution.boss_rounds`, `scale --chefe`, `monster.boss`, 🔁 no attack; regra geral aprovada pelo autor com 3 ajustes do Designer). T000139 `LOC_GENERIC_NAME`: o Designer o recusou por premissa errada; a medida do Dev (1 em 53, 0 falso positivo) o fez rever, e o autor aceitou. T000140 casa curada fica como está. Simulação em `dev/playtest/leva89_sim.py`. OOC no topo de `dev/ooc-pendente.md`: perguntar se colou (os das levas 80–88 o autor confirmou colados em 06/11). `dev/achados.md` sem abertos da dante; sobra o j3, quando o autor liberar, e a raridade por rank, só com pesquisa.
0. **2026-11-06 (leva 88, `f1b13e94`):** os 2 [DEV] do T138/T146 da dante feitos (nome de projeto da facção conta como registrado; `profile.grammatical_gender` e o sexo fora de m/f no 🫂, aviso `SEX_TREATMENT_UNSET`). OOC no topo de `dev/ooc-pendente.md` (a Pernida ganha grammatical_gender "m" no próximo lote em que estiver): perguntar se colou, junto com os da leva 87 e 80–86.
0. **2026-11-05 (leva 87, `13227b8a`):** os 2 [DEV] do T138–T140 da dante feitos (PATRON_CLOSING só no fecho de verdade; local do lote na raça e no 🧭, retrato depois do dado). OOC no topo de `dev/ooc-pendente.md`: perguntar se colou. Abertos: o `LOC_GENERIC_NAME` ([DEV][Design], espera o Designer decidir se entra na condução) e a casa curada ([Design]).
0. **2026-11-05 (levas 80–86):** os 7 [DEV] da dante e do j3 e o recado nº 22 do Designer feitos (ver o topo de `dev/achados_feitos.md`); o nº 22 também aplicado na dante (T000135–T000137, commit `5e60ab4c`). O OOC único das levas está em `dev/ooc-pendente.md`: perguntar ao autor se colou no SESSÃO e apagar o arquivo quando ele confirmar. Esperando: a conferência do Designer do nº 22; raridade por rank (só com pesquisa); o j3 quando o autor liberar.

1. ~~OOC geral pendente~~: mandado e aplicado pelo SESSÃO em 2026-10-11 (o `validate` da `klein_caelwyn`
   não mostra mais os três avisos; `dev/ooc-pendente.md` apagado). Depois, cinco achados do jogo resolvidos
   (`96a11a2`, `29dadf5`, `6d820ec`, `d7a3288`, `9902854`; ver `dev/achados_feitos.md`).
2. **O piloto j3 rodou com o OK do autor (2026-10-11) e está pausado no T07 de 30.** Para continuar, o
   autor diz "continue o j3" (o OK do piloto já está dado; a pausa foi só para o `/clear`). Procedimento no §3.
3. **Pedido do autor durante a run: ritmo mais rápido**, para ter mais decisões em 30 turnos: turno
   composto, petições em bloco, o menu parando só na próxima decisão de peso.
4. Resultado parcial e atritos priorizados: **`dev/playtest/rodada3/relatorio.md`** (parcial); os g2 estão
   também em `dev/achados.md` (Abertos), marcados "piloto j3, parcial".
5. **Leva de 2026-10-12 (feita, no `main`):** oito achados do jogo resolvidos, o maior o **furo da CD**
   (T000146): a CD se deriva de quem resiste (`mundo:` / `vs:` / `--disputa`, `DC_WRONG_FORM`, `DC_SOURCE`);
   plano, referências, decisões e réplica em `88334ff:dev/plano_cd_quem_resiste.md` (no git) e `dev/playtest/cd_replay.py`.
   O OOC foi entregue ao autor. **Pendente:** a fase F6 (jogador cego trazendo furo de sistema) no
   `programa.md` da próxima rodada (`dev/proximo_goal.md`).
6. **Orientação do autor (2026-10-12): o SM é norte, não verdade total.** Quando a engine diz outra coisa,
   vale a engine; o sistema evolui. Mede-se contra o SM, mas não se obedece a ele por ser o SM.
7. **j3 e a CD nova:** a cópia do piloto tem o engine dela (sem as formas). Se ela sumiu do scratchpad e for
   remontada pelo `driver.sandbox`, o engine novo entra no meio do episódio: ou anote isso no relatório, ou
   monte o sandbox a partir de `git worktree add <dir> dbfbae9` (o engine do começo do piloto).
8. **Leva de 2026-10-12, tarde (feita, no `main`: `0983fd9`, `f531877`):** treino com os multiplicadores (reencarnado
   criança ×2, Crescimento Acelerado ×2, juntos ×4) e 20 h de cena = 1 semana (`TRAINING_WEEK_DUE`); **defesa ativa do
   SM §34** (aparar/esquivar depois do acerto, Estilo de quem defende, escolas vivas, finta e desarme, técnicas do §20,
   zonas de combate). Pesquisa (5e, PF2, GURPS, Mythras, Savage Worlds) e bench em `88334ff:dev/plano_defesa_e_estilo.md` (no git) e
   `dev/playtest/estilo_bench.py`: a regra do Naruto (desvantagem a quem ataca) foi **reprovada** (Deus-Água 90%). O
   OOC desta leva foi entregue ao autor. Pedido do autor: **mecânica de outro RPG, inclusive do Naruto, só depois de
   olhar outros sistemas e medir** (ele acha o Naruto pior que este projeto).

9. **Leva de 2026-10-12, noite (feita, no `main`: `1e894de`, `88334ff` e seguintes):** o achado do T000165 com a
   correção do autor (o fio de Ithriel **também** se perdia; ele o retirou por isso) virou o **fio de mistério**:
   verdade antes das pistas (dado sobre candidatos do estado), 3–5 revelações com 3 caminhos, quadro de 1–3
   perguntas com a ligação (recap e `/fios`), oráculo `--thread --serves R<n>|Q<n>` (fora do quadro é recusado),
   **cena morta paga** (2 cenas do fio sem mudar o quadro → a próxima entrega a revelação por outro caminho, com
   custo) e retirar = `dormant` com a verdade guardada. Regra: `gm/dice_and_oracle.md` §3-A e
   `checks.json#mystery`. Decisões do autor: verdade antes; P1–P7 todas (P4+P6 juntas); **sem compensação
   retroativa** pelo fio de Ithriel; **os 3 achados do j3 esperam** (não resolver por ora). O OOC desta leva
   (montar o quadro do `thread_assassinos` e fixar a verdade por dado) foi entregue ao autor.
10. **Limpeza pedida pelo autor:** planos já feitos saíram da árvore e ficam no git
   (`git show 88334ff:dev/<plano>.md`: `plano_cd_quem_resiste`, `plano_defesa_e_estilo`, `plano_fios_longos`,
   `fidelidade_fonte`, `medicao_narracao`); as citações nas regras e nos testes apontam para lá. Branches velhas
   e a pasta `.claude/worktrees/estilo-treino` apagadas. Daqui em diante: plano feito sai da árvore no fim da leva.
11. **Leva de 2026-10-13/14 (feita, no `main`):** achado do corpo de NPC por raça (T178–T181) **fechado sem código**
   (`c4b3eb6`; contraria `races.json#individual_variation`). Achado da escala (T189) resolvido com **`engine scale`**
   (`674a994`): a escala sai sem dado, e a skill `rpg-combat` não manda mais rolar `check` para isso. OOC entregue.
12. **2026-10-14, pedido do autor:** `dev/achados.md` agora só tem os **abertos** (achado novo no fim); os
   resolvidos foram para **`dev/achados_feitos.md`** (o mais novo no topo). Motivo: o DM gravou o achado do
   T190–T192 (Infinito nerfado) no topo de Resolvidos. Ao resolver um achado, mova a entrada para lá.
   Esse achado foi resolvido em `7f4452f`, sem regra da mesa: `profile.combat_style` e a barreira sempre ligada
   ("só para o que entra") na régua 📏, mais a linha do `attack` barrado e a regra do menu em `narration.md` §4.
   OOC entregue: o DM grava o `combat_style` do Klein com o texto aprovado pelo jogador.
13. **Leva de 2026-10-16 (feita, no `main`):** achado da Kira (traço virou a personalidade) resolvido micro e
   macro com pesquisa (`docs/research/npc_design.md`): `profile.topics` + `NPC_NO_TOPICS`, "marca, não bordão"
   (`a50337e`). A Kira não muda (o autor resolveu a cena com o DM). Revisão do projeto (`d47d7b4`,
   `docs/research/revisao_projeto.md`): barra opcional nos comandos de mesa, `TUTOR_REQUIRED` fantasma + teste,
   referência quebrada, `engine scale` na `rpg-turn`, suíte 423 s → 252 s. **Proposta ao autor, não feita:** poda
   das regras com orçamento por arquivo (as regras cresceram 39% em 10 dias; IFScale, context rot).
14. **Leva de 2026-10-16, noite (feita, no `main`, `e774c89`):** achado T201–T202 (a marca da Mirabel virou opção de
   menu e puxou saber de reencarnado): `origins.json#…earth_teaching.player_brings`, marca nunca como opção. OOC
   entregue. **A poda (item 13) virou sessão própria** (já no `main`, item 15; chat arquivado): "Poda das regras do DM com orçamento por
   arquivo" (`local_acc1e5b7-a665-45c7-a0e2-41123c01d7b4`, worktree próprio, branch própria). Ela foi avisada de que o
   `main` ganhou `e774c89` nos mesmos arquivos e junta o `main` antes de terminar; o fast-forward no `main` só com
   o OK do autor. Ao reabrir o Dev, pergunte ao autor como ela está (ou leia o chat dela) antes de mexer em
   `policies/`, `gm/` ou nas skills, para não brigar com a branch dela.
15. **Poda das regras (2026-10-16, `1f9db2e`):** 189 → 175,8 KB sem mudar sentido (meta aceita pelo autor).
   `tests/test_project.py` tem teto por arquivo e do total (`RULE_BUDGET`, ≤ 179 000 bytes): regra nova
   substitui ou muda de lugar. "Mandato e cargo" foi para `gm/governance.md` "Cargos e mandatos". Plano e
   replay: `git show 1f9db2e:dev/plano_poda.md`. Os 9 atritos do replay estão em `dev/achados.md` (Abertos).
16. **GitHub e a segunda mesa (2026-10-17).** O `main` está em `origin` (repositório privado
   `condeallucard/LIKE-MUSHOKU-TENSEI-IA-RPG---AgentApollo`; o antigo foi substituído com o OK do autor).
   **Push normal no fim de cada leva de Dev** (pedido do autor; nunca force sem perguntar). O **Grok Bot**
   joga outra campanha e anota achados no branch `origin/mestre-grokbot`, em `dev/achados_grokbot.md` (um
   arquivo por mesa, sem conflito): `git fetch` e leia de lá. O resolvido vai para `dev/achados_feitos.md`
   com a fonte "Grok Bot", e o autor recebe um recado para o Grok Bot tirar o item da lista dele. Primeiro
   achado dele resolvido: **um cursor por mesa** (`campaigns/<c>/RETOMAR.md`, `dev/RETOMAR.md`;
   `engine retomar` sem `--mode` lista os cursores; o da raiz é o formato antigo e sai no próximo `/sair`).
17. **Leva de 2026-10-17/18 (Grok Bot, sessão zero de `ulrich_silverhawk`; feita, no `main` e no `origin`).**
   Lacunas 1–34, críticas a–e, criação passo a passo e nome repetido, todas com decisão do autor pelo pop-up:
   `e45b6e1` (Herança ancorada em traço `discipline: "heranca"`, `mana_absorb` com teto de um descanso leve
   por dia, dom emprestado `dom:<pc>` + `stats.mana.reserved`, piso por dial, `canon search`, teste de fonte
   única) e `d13262e` (escola própria na ficha com teto, `WEAPON_NOT_CARRIED` + `conjured_weapon`, `parry_with`,
   `ac_max` não soma, **patrono só o PC vê** `PATRON_HIDDEN`/`revealed_to`, `traits[].stage` com
   `BLESSING_STAGE`, PV de barreira pela tabela). Registro: `docs/research/grokbot_sessao0.md`. OOC do SESSÃO
   e recado do Grok entregues ao autor (perguntar se colou).
   **Montador de turno no `main`** (`0d9a018`, fast-forward com o OK do autor; suíte 473 OK; chat dele arquivado,
   worktree e branch apagados): `turn add op|event|npc|know|fact|menu|set`, cada lote validado pelo `apply`
   sem gravar (`gm/turn.md` §4, `engine/README.md`, `docs/research/turn_builder.md`). OOC do `turn add` para o
   SESSÃO e recado ao Grok entregues ao autor no fechamento (perguntar se colou).
   **Achados novos do Grok, ainda não lidos a fundo** (chegaram no fechamento, `origin/mestre-grokbot`
   `d4847de`, `6aeeeb4`): a campanha `dante_silverhawk` foi criada (T000001–T000002); o jogador decidiu a 29
   (o patrono Aden só o PC vê, como a regra que entrou em `d13262e`); dois achados abertos: **turno aplicado
   pode ser sobrescrito em silêncio** (integridade do estado: o primeiro da próxima leva) e turno de criação
   escrito à mão com 106 KB (o montador ataca isso). Seguir o fluxo de sempre com eles.
   Seguem esperando: j3 (T07) e os 3 achados dele, F6 do jogador cego.
18. **Leva de 2026-10-18 (feita, no `main`): os dois achados novos do Grok e as lacunas da criação da
   `dante_silverhawk`**, com as decisões do autor pelo pop-up. `5151395`: **selo do turno aplicado** (`seal`,
   `campaign.json#sealed_from`, `TURN_TAMPERED` no `validate` e no `apply` idempotente; id abaixo do contador sumido
   ou proposto também; turnos antigos e `applied: manual` ficam fora; `turn reseal --reason` com /retcon), sem trava
   por campanha ("uma mesa tem um GM por vez", AGENTS §9), e o `attack --turn <aplicado>` que gravava o custo da
   Herança no registro. `46a4921`: **teto `TURN_LARGE`** de 16 KB (`universe.json#turn_size_cap`; 2× a
   mediana da `klein_caelwyn`, 5 de 201 turnos comuns) e **criação em três etapas** de até 32 KB pelo montador
   (`gm/character_creation.md` §5, skill `rpg-start-campaign` §3); `via: "fora:<quem>"`; títulos e `aliases` de traço
   no vocabulário; `truth.source: "@f<n>"`; `happened` no feito de antes (`EVENT_HAPPENED`); o feito visto semeia
   fama (`HERITAGE_FAME`); `barrier_off_when` + `dormindo`; `cast --power` (`HERITAGE_AMBIGUOUS`; redutor segue por
   disciplina). Registro em `dev/achados_feitos.md`. `dev/plano_montador_turno.md` saiu da árvore
   (`b85dd9d:dev/plano_montador_turno.md`). OOC do SESSÃO e recado ao Grok entregues ao autor no chat (perguntar
   se colou). Seguem esperando: j3 (T07) e os 3 achados dele, F6, os 9 atritos do replay da poda.
19. **Achados novos do Grok, chegados no fechamento (resolvidos no item 20):** `origin/mestre-grokbot` em
   `7fa93f7` (`git diff 6aeeeb4 origin/mestre-grokbot -- dev/achados_grokbot.md`). O Grok juntou o `main`, aplicou o
   recado (T000003 `meta.config`; T000005 com Água e Desintoxicação em Santo aceitas pelo jogador) e moveu os
   resolvidos. Abertos novos (~20, `dante_silverhawk` T000003–T000009): Suprema travada sem campo no esquema;
   rumor sem peça no montador (`FAME_UNSOURCED`); estado editado à mão por falta de peça no montador; fio criado à
   mão; `NAME_UNREGISTERED` em apelido de facção ("Cervos"), em "Dan" e em "Vossa (Senhoria)"; `NO_IDS` do
   `narration` na linha ⚙️ em code span; tom grosseiro sem efeito no teste social; regra de cabeçalho; memória sem
   emenda (M0003); `agent_state.plan` livre; iniciativa do mundo vivo sem teste; revisão de vínculo só lista; fala do
   PC no menu (regra nova do jogador). **Próximo passo:** ler a lista inteira, agrupar (montador, nomes, narração,
   memória/agente, social), e seguir o fluxo de sempre (micro e macro, pesquisa, decisões pelo pop-up em português).
20. **Leva de 2026-10-18, tarde (feita, no `main`, `28b2b2a` e seguintes): os 19 achados do item 19**, com as decisões
   do autor pelo pop-up (registro em `dev/achados_feitos.md` e `docs/research/grokbot_dante_t3_t9.md`). O maior: **a
   resistência social contra ficha é 10 + mod do CAR (CON contra Enganação) + o treino do ofício**
   (`checks.json#social_dc.*.training`, comum +0 … divino +10; `forms.social_vs_sheet`); **o rank de arte não conta**
   (vale para trás: Gerhardt e Lorenz saem do 17). Orientação do autor reforçada: **o SM é norte; reveja onde ele
   segurou melhoria** (a revisão desta leva abriu a lista de disputas: queda de braço, corrida, debate, jogo de
   estratégia). Também: peças `rumor`/`schedule`/`thread` e `turn add --help`; cabeçalho 🧭 do engine (📅 só com
   `agenda: true`); `aliases` de facção e local; "Vossa"; ⚙️ em crases; `memory.amend`; `traits[].locked_until`
   (`TRAIT_LOCKED`); vínculo "fica" = `history` com `change: 0`; fala do PC no menu (narration.md §1); tom social.
   **Orçamento das regras no limite** (178 953 de 179 000 bytes): a próxima regra substitui texto ou pede teto novo ao
   autor. OOC do SESSÃO e recado ao Grok entregues no chat (perguntar se colou). **Chegaram no meio da leva (resolvidos
   no item 21):** `origin/mestre-grokbot` `76fabf3` (`git diff 7fa93f7 origin/mestre-grokbot -- dev/achados_grokbot.md`), 6
   itens do T000010: iniciativa marcada para um período vence na virada do dia (`next_initiative` sem hora); oferta de
   bênção sem estado (oferecida, aceita, recusada); oferta sem pedido x uso de bênção já concedida (`gm/patron.md`, sem
   folga de bytes); rumor em duas camadas (o de origem avisa que "chegou" à própria origem; o rumor vago antigo sem
   registro); 2 só de registro. Seguem esperando: j3 (T07) e os 3 achados dele, F6, os 9 atritos do replay da poda.
21. **Leva de 2026-10-18, noite (feita, no `main`, `63764a6`): os 6 itens do Grok do T000010**, numa sessão lateral, com as
   decisões do autor pelo pop-up (todas as recomendadas; registro em `dev/achados_feitos.md` e
   `docs/research/grokbot_dante_t10.md`). `next_initiative.at` (período, como o agendado: vence no começo do período; o
   turno de horas a lista); `rumors[].started_day` no passado (`turn add rumor --since -N|<dia>`: o que o tempo já cobriu
   chega no mesmo apply); a linha do tick na origem diz "espalhou-se". **Bênção:** o autor corrigiu no meio ("a pequena
   vai embora; o que fica é o upgrade por marco; o patrono dá quando quiser; criar regra não agnóstica é erro"): oferta
   sem estado e "não repetir uso" fecham sem regra; só a frase de `gm/patron.md` e da skill `rpg-patron` (só a grande e a
   de marco viram traço). Regras: 178 950 de 179 000 bytes. OOC do SESSÃO e recado ao Grok entregues ao autor no fim da
   sessão lateral (perguntar se colou). Seguem esperando: j3 (T07) e os 3 achados dele, F6, os 9 atritos do replay da poda.
22. **Leva de 2026-10-18, noite 2 (feita, no `main`, `85d2bc9`): os 10 itens do Grok do T000011–T000013**
   (`origin/mestre-grokbot` `19c3f99`; `git diff 76fabf3 19c3f99 -- dev/achados_grokbot.md`), com as decisões do autor
   pelo pop-up (registro em `dev/achados_feitos.md` e `docs/research/grokbot_dante_t11_t13.md`). **CD social × faixa:
   fica** (o CAR 24 do Dante passa sem dado pela elite mortal; o autor: "efeito colateral, ele é overpower por um
   motivo"). **Fala longa do jogador em batidas** virou regra geral (`policies/narration.md` §1), paga com cortes de
   texto repetido; **cabeçalho**: todo turno, fim do turno, o DNA muda formato e repetição (§6 item 1). Engine:
   `TURN_LARGE` sem o `player_input`; `calendar.span_days` (`--since "-4 anos"`, `schedule "+2 estações"`);
   `memory.amend: []` no turno novo; `op remove` sem `match` tira a chave. Regras: 178 976 de 179 000 bytes. OOC do
   SESSÃO e recado ao Grok entregues ao autor no chat (perguntar se colou). O chat lateral "Achados novos do Grok
   (76fabf3, T000010)" foi apagado a pedido do autor. Seguem esperando: j3 (T07) e os 3 achados dele, F6, os 9 atritos
   do replay da poda.
23. **Leva de 2026-10-18, noite 3 (feita, no `main`, `f516fa6`): os 5 itens do Grok do T000014–T000017**
   (`origin/mestre-grokbot` `72a6a2d`; `git diff 19c3f99 72a6a2d -- dev/achados_grokbot.md`), registro em
   `dev/achados_feitos.md` e `docs/research/grokbot_dante_t14_t17.md`. O autor confirmou que colou o OOC e o recado da
   leva 22. Engine: cura e desintoxicação sem dano, com a escala de cura (`healing_table.applies_to`); recuperação de quem
   gastou no turno do descanso, marcada; `turn new` avisa ações numeradas antes de rolar e o `TURN_LARGE` com rolagem só
   pede para enxugar (decisão do autor); `reflections` por append; `session review` lista os ganchos dos fios tocados.
   O ×0,5 da Coleta na cura e não na desintoxicação é a regra por disciplina (registro). Sem byte de regra.
   OOC do SESSÃO e recado ao Grok entregues ao autor no chat (perguntar se colou). Seguem esperando: j3 (T07) e os 3
   achados dele, F6, os 9 atritos do replay da poda.
24. **Leva de 2026-10-19 (feita, no `main`, `70a4833`): os 9 itens do Grok do T000018–T000020** (`origin/mestre-grokbot`
   `5abc838`; `git diff 72a6a2d 5abc838 -- dev/achados_grokbot.md`), registro em `dev/achados_feitos.md` e
   `docs/research/grokbot_dante_t18_t20.md`. Decisões do autor pelo pop-up: **renome por público + trava**
   (`social.json#fame.gain`: poucos +1–3 até 30, dezenas +4–6 até 60, centenas +8–12, região +15–20; PF2e e Blades),
   **som do poder herdado é regra geral** (`origins.json#heritage.sound`), **`ORACLE_IS_CHECK` fica** (a exceção
   "há…" quebraria o T000031 do klein; só a mensagem mudou). Engine: a auditoria cobra a linha 🔮 do oráculo;
   `ROLL_UNATTACHED` em check/attack/oracle/initiative sem `--turn`; aviso de canto fora do padrão; mensagens do
   `know` e do `PATRON_STINGY` com o formato certo; nomes de personagem fora da conta do `SUMMARY_MAY_LEAK`.
   Regras: 178 991 de 179 000. OOC do SESSÃO e recado ao Grok entregues no chat (perguntar se colou). Seguem
   esperando: j3 (T07) e os 3 achados dele, F6, os 9 atritos do replay da poda.
25. **Leva de 2026-10-19, tarde (feita, no `main`, `ce3afd1`): os 4 itens do Grok do T000020–T000022** (`origin/mestre-grokbot`
   `b690de9`; `git diff 5abc838 b690de9 -- dev/achados_grokbot.md`), registro em `dev/achados_feitos.md` e
   `docs/research/grokbot_dante_t21_t22.md`. Decisão do autor: **linha de dado no ponto da história em que acontece é
   regra geral** (`narration.md` §6 itens 2–3; o DNA muda). Engine: `MENU` reprova menu em bloco de código;
   `AC_DERIVED` na ficha nova; `turn add` aceita o pedaço entre aspas; turno `meta.*`/`creation.*` fora do contador
   do mundo vivo, e o aviso nomeia o último NPC sem a marca. Pedido do autor: **regra agnóstica para qualquer
   campanha**. OOC do SESSÃO e recado ao Grok entregues no chat. Seguem esperando: j3 (T07) e os 3 achados dele,
   F6, os 9 atritos do replay da poda.
   **Mais 4 do T000023–T000024** (`1155561`, chegados no fechamento; feitos na mesma leva, `aac59d9`): o 🔮 leva o
   d100 (§6 item 2); turno que emenda no seguinte vai com `menu: null` (§6 item 4); salto pedido em cena deixa o PC
   onde estava (`gm/time_and_world.md`, skip item 6); `SUMMARY_MAY_LEAK` do T23 só registro. Pago cortando regra
   repetida (decisão do autor). Regras: 178 991 de 179 000.
   **Os 2 do T000025** (`7ad7212`, chegados no fechamento; feitos em 2026-10-19, noite): `check --vs <id>` sem `--dc`
   nem `--disputa` vale `--dc vs:<id>` (`d568f02`); Intimidação de corte é só registro (`domain_skills` da mesa do
   Grok; SM 5-A 7a). Registro no topo de `dev/achados_feitos.md`. Recado ao Grok: mover T23–T25 para Resolvidos e
   juntar o `main`. Nenhum item do Grok aberto no Dev. Depois, pergunta do autor sobre a ⚙️ do T000025 ("ofício de
   nobre veterana"): o ofício de quem resiste fica e passa a somar **dos dois lados** (quem age, PC ou NPC, soma o
   seu; vantagem do antecedente junto), `2e92666`, `docs/research/grokbot_dante_t25.md`. PCs sem `social_category`
   valem comum: o DM propõe a do PC e o jogador aprova (OOC e recado entregues). Regras: 178 996 de 179 000.
   **Os 15 do T000027–T000038** (`a6aa8c4`; feitos, `c9459ae`, `docs/research/grokbot_dante_t27_t38.md`): agendado
   vencido até a cena com `--fulfills` e traço fixo `profile.fixed` (decisões do autor), `TURN_EMPTY`, config pelo
   JSON Merge Patch, `--uses @k<n>`, som com variedade, `campaigns/<id>/gm/`. Regras: 178 989 de 179 000.
   **Os do T000038–T000043** (`2003eb7`, `5a8dca8`; feitos em `855a8ad`, `docs/research/grokbot_dante_t27_t38.md` §"Depois"): barreira
   só no golpe que pousa (escala → acerto → reação → barreira; bug); atacante 2 ranks abaixo rola com desvantagem, 3+
   não chega sem dado (`auto_failure`; decisão do autor, que reconfirmou depois de o Grok gravar outra versão; o
   T000043 dele fica como exceção da regra provisória); o 20 natural segue sem reação; `engine scale` com monstro.
   Regras: 178 992 de 179 000. OOC do SESSÃO e recado ao Grok entregues no chat (perguntar se colou).
26. **Leva de 2026-10-19, noite (feita, no `main`, `00d222e`): os 9 atritos do replay da poda** (T000205–T000209 da cópia de
   2026-10-16), com as decisões do autor pelo pop-up; registro em `docs/research/replay_poda_atritos.md` e no topo
   de `dev/achados_feitos.md`. **Recusa nova:** `ORACLE_FISHING` antes do d100 (`--thread` de qualquer fio ativo; de
   nenhum, `--seen`). Bênção do patrono de graça na cena em que ele age (nos `actors`); salto pedido sobre cena
   pendente vira montagem e para na decisão do jogador; figurante que decide com consequência ganha ficha. Engine:
   dono do K na saída do `apply`, `TIME_LABEL_CLOCK` com o rótulo que cabe, nome só no menu não é aparição. Regras:
   178 970 de 179 000 (pago cortando o que o engine ou outro arquivo já dizia). OOC do SESSÃO e recado ao Grok
   entregues no chat (perguntar se colou). Grok lido até `5a693ed` (T000045; nenhum aberto). Seguem esperando: j3 (T07) e os 3 achados dele, F6.
27. **Mesma noite (feita, no `main`, `7eaaf79`): os 2 do Grok do T000048–T000052** (`c05799a`), registro em
   `docs/research/grokbot_dante_t48_t52.md`. Fala do PC em batidas: a parte que volta depois da reação leva quem fala
   (`narration.md` §1) e `SPEAKER` na auditoria de narração. `SUMMARY_MAY_LEAK` só quando o summary narra o
   pensamento (`narration.json#summary_mind_verbs`; 13 avisos → 6, os 5 reais ficam). Regras: 178 948 de 179 000.
   Recado ao Grok e OOC do SESSÃO entregues no chat. Grok lido até `b644847`.
28. **Leva de 2026-10-19, noite 3 (feita, no `main`): os 5 do Grok do T000051–T000067** (`aa3faf0`, `feaa2ab`), com as
   decisões do autor pelo pop-up; registro em `docs/research/grokbot_dante_t51_t67.md`. **Bênção do `graca_livre`
   (troca a de `00d222e`, o autor viu os dois lados):** livre quando quiser; passado o limiar, a cena em que ele
   aparece traz uma pequena ou o `apply` RECUSA (`PATRON_STINGY`); adiar uma vez com `set blessing_deferred
   "<motivo>"`, sem zerar; "passageira" definida em `origins.json#patron.unasked_offer`; sem teto. A klein viva está
   além do limiar (última T194): o próximo turno com Apeiron em cena recusa sem bênção (topo do OOC). `AGENCY` só na
   prosa do narrador (5 falsos → 0); "Pai" ambíguo → nome (`narration.md` §6.4); convocação = `schedule +0|+1 --at`
   (linha no `rpg-turn`); errata de menu selado sem comando. Regras: 178 987 de 179 000. O autor colou o OOC e o
   recado das levas 26–27. OOC do SESSÃO e recado ao Grok desta leva entregues no chat (perguntar se colou).
29. **Mesma noite (feita, no `main`): o do Grok do T000069/T000074** (`797d114`; o Grok já tinha movido os 5 da leva 28
   para Resolvidos, `8566b47`). Horas do tutor ao ensinar, decisão do autor: taxa 1 com a própria forma ao lado ou
   lutando com o aluno, 0,5 só corrigindo, reason `ensino:<aluno>` (`progression.json#tutor.teaching_hours`; registro
   em `docs/research/grokbot_dante_t69_t74.md`). Sem checagem (o engine não sabe se ele praticou). Grok lido até
   `797d114`. Recado ao Grok e nota no OOC do SESSÃO entregues junto com os da leva 28.
30. **Leva de 2026-10-20 (feita, no `main`): os 10 do Grok do T000086–T000096** (`abbee11`, `53bfb83`, `52042e2`), os 8 primeiros pela
   recomendação no pop-up; registro em `docs/research/grokbot_dante_t86_t93.md`. Escala é da ficha, o rank efetivo da
   sobrecarga sobe um degrau só no choque de potência pura, até vantagem (`scale --potencia`); `mundo:` sem oponente só
   dá o piso narrativo (sem vantagem de 1 rank: 3 checks nas duas mesas, sem compensação); no lance o elemento declarado
   vence o "mapear por efeito", nome ambíguo vira pergunta, efeito canônico na entrada, ✨ do `cast` diz o poder
   herdado; contida passa por magia comum; redutor na disciplina inteira (Klein sem mudança); ⚖️ é linha de mecânica;
   `THREAD_STALE` com quadro cheio pede pergunta aberta; portador `_group_<nome>` para extras sem ficha; manter efeito
   contínuo (`magic.json#sustain`: segundo efeito CON 10, dano CON 10 + dano, sempre ligado fora); sem decisão nova, o
   ofício sobe a faixa social da ficha como na categoria (6 feitos casuais da dante mudariam) e a recusa do `check` sem
   `--turn` diz que a ficha do turno vale com ele. Regras: 178 985 de
   179 000. O autor pediu só o recado ao Grok nesta leva (sem OOC do SESSÃO); o próximo OOC deve juntar as levas 28–30.
   Grok lido até `52042e2`.
31. **Leva de 2026-10-21 (feita, no `main`): a profundidade do Grok.** O autor achou a narração do Grok muito mais funda
   (NPC que lembra, mundo que não torce pelo PC, "alguém age, algo chega") e quer jogar aqui, com o tamanho e a agilidade
   daqui. Medido (registro em `docs/research/profundidade_npc.md`): mesmas regras; o Grok cita K em 100% das decisões de
   NPC e muda humor ou intenção em 98/98, o DM daqui 8% e 0/120; aqui o oráculo decide a trama (92 perguntas contra 7).
   Decisões pelo pop-up: **🫂 no `turn new`** (cada NPC da cena com humor, o que quer, plano e 2 lembranças de antes de
   hoje sobre quem está ali, com o K; `memory.py#npc_lines`) e **`NPC_STATIC`** (aviso a cada 3 decisões sem mudar humor,
   intenção ou plano; contador `static_decisions`; o patrono entra), tudo em `social.json#npc_in_scene`, sem texto de
   regra novo. Achado do SESSÃO (klein T000211): `--fulfills` fecha o aberto no id repetido; `SCHEDULED_DUP_ID` recusa
   id repetido novo. OOC do SESSÃO (junta 28–31) e recado ao Grok (leva 30 + esta) entregues no chat. **Grok andou até
   `3fb2ddb`: 8 achados novos do T000097–T000104 esperando** (o autor pediu "resolva" antes de chegarem).
32. **Leva de 2026-10-21, tarde (feita, no `main`): os 8 do Grok do T000097–T000104** (`e9d8e9e`…`3fb2ddb`), três com decisão
   do autor pelo pop-up (as recomendadas); registro em `docs/research/grokbot_dante_t97_t104.md` e no topo de
   `dev/achados_feitos.md`. **Recusa nova:** `BLESSING_ACTOR` (bênção sem o patrono em `actors`; medido: só o caso do achado em
   21 bênçãos). Engine: `check --dc vs:<categoria> --vs _group_<nome>`; `@f<n>` em `revelations[].found`; `resolved_by`
   `"dado:T…"` e `"aliados"`; 🎲 e nome no `train`; `TURN_LARGE` sem o registro de estado na cena (decisão: integridade antes
   de tamanho; 0 de 308 turnos de cena passariam). Regra em JSON (sem byte de `.md`): técnica de obra
   (`swordsmanship.json#technique_mechanics.from_a_work`, contra-jogo só da obra; `counter "nenhum na obra (<fonte>)"`) e
   rastro de magia (`magic.json#trace`, prazo pelo rank, Percepção pelo terço, rank lido por quem tem igual ou maior).
   Regras: 178 985 de 179 000. **Recado ao Grok:** o autor está sem crédito no Grok (2026-10-21) e não mandou o da leva 31
   nem manda este; quando tiver, pede ao Grok para se atualizar pelo `main` (juntar o `main`, mover para Resolvidos o que
   está em `dev/achados_feitos.md` desde a leva 30). **OOC do SESSÃO:** entregue no chat no fim desta leva, só a leva 32
   (a klein já mostra a 28–31 aplicada: T000208 meta.config das categorias sociais, bênção do Apeiron no T000210). Perguntar
   se colou.
33. **2026-10-21, noite: pesquisa da profundidade e o PRÓXIMO TRABALHO (aprovado pelo autor).** O autor perguntou o que a
   leva 31 fez, se falta algo, se atrapalha o Grok, e pediu pesquisa funda. Tudo no git em
   **`docs/research/profundidade_gm_llm/`**: `relatorio.md` (síntese com a tabela de recomendações) e as 4 notas com fontes
   (`vies_llm_narrativa.md`, `agentes_e_llm_mestre.md`, `tecnicas_de_mesa.md`, `narrativa_emergente_jogos.md`). Leia o
   relatório inteiro antes de começar.
   - **Efeito da leva 31 na klein** (T000213–T000215, 3 turnos): decisão de NPC que muda humor/intenção/plano 0/42 → 7/13
     (Wilson: ≤8% → 29–77%, salto real); que cita K 5/42 → 6/13 (sinal); oráculo 0. Bloco 🫂: ~2,5 KB/turno na dante (6
     NPCs), ~1,6 KB na klein; repete a mesma lembrança em cada testemunha do mesmo evento.
   - **O que a pesquisa diz:** a diferença Grok × Claude é de execução e de contexto apresentado, corrigível no engine (no
     benchmark de vilões Moral RolePlay, grok-4 2,54 empata com claude-sonnet-4.5 2,56). Os modelos alinhados obedecem à
     persona mas seguram a escalada (ANIMASK 2026: histórias mais planas, tensão deixada em aberto; Moral RolePlay, Findings
     ACL 2026: a maior queda de fidelidade é quando o personagem age por interesse próprio contra outros; enganar e manipular
     viram agressão rasa; a família Claude aparece como a mais afetada). Park 2023: agentes "cooperativos demais"; Sharma
     2024: bajulação geral. Instrução de tom ("seja mau") não funciona; o que funciona é estrutural: o engine decide/empurra,
     o LLM justifica (Caves of Qud), toda ação fora de cena tem vetor até o jogador (Sylvester), chefes fora do controle de
     ritmo (L4D), estresse que força mudança (CK3), disputa entre NPCs com prazo (Nemesis).
   - **Defeito confirmado no código (não corrigido):** `engine/apply.py#_update_world_counters` cala o aviso de mundo vivo
     quando qualquer NPC além do patrono decide no turno (`busy`): na klein, 50 dos últimos 60 turnos; a iniciativa de NPC
     vence por dia (`engine/world.py#initiative_due`, 3 dias em `social.json#npc_initiative`), e a klein andou 5 dias em 60
     turnos; e o texto do aviso manda o NPC "procurar o PC", o oposto da docstring de `initiative_due` ("avançar o próprio
     plano, quase sempre fora de cena"). Explica boa parte do 1 × 7 em eventos sem o PC.
   - **O autor APROVOU as 6 recomendações** (numeração do chat; entre parênteses, a linha da tabela do relatório):
     1. medir a profundidade a cada leva nas duas mesas: citação válida de K, mudança de humor/intenção/plano, oráculo por
        turno, eventos sem o PC, maior sequência estática por NPC (#1; `engine/narration.py` ou `session review`);
     2. bloco 🫂 sem repetição (o mesmo fato numa linha, com o K de cada testemunha) e lembrança por peso: importância do
        evento de origem, recência, presentes no `about` (#2; `engine/memory.py#npc_lines`, pesos em `social.json#npc_in_scene`);
     3. gatilho de evento fora de cena que não se cala em cena cheia, nomeando o NPC ausente com plano ativo para um passo
        longe do PC, com vetor; corrige o texto "procura o PC" (#3; contador novo em `agent_state/world.json`);
     4. avisos de ausência: plano ativo sem prazo agendado (restringir a NPC em cena ou de vínculo, para não pesar no Grok);
        decisão que ignora a lembrança mostrada no 🫂; depois de `NPC_STATIC`, mudança ou `mantém: <motivo>` (#4 e #5);
     5. iniciativa vencida com tipo sorteado pelo engine (avanço, revés, atrito com outro NPC, descoberta, recrutamento,
        mudança de lugar, situação dramática, nada visível) e vetor obrigatório; o GM só racionaliza com objetivos e K (#6;
        tabela em `social.json#npc_initiative`, `engine/world.py#initiative_lines`); passa pelo replay das duas mesas antes;
     6. tensão/estresse por NPC com crise no limiar (CK3, DiriGent), depois de medir o efeito de 1–5 (#7).
     Fora das 6: disputa entre NPCs com prazo (#8), propor depois. Não adotar (relatório, fim): escalar ameaça pela riqueza do
     PC, instrução de tom, cota dura de mudança de humor, diretor que alivia o jogador, fator de caos do Mythic, DiriGent
     completo/embeddings, subagente de NPC em toda decisão, prosa mais longa.
   - **Como trabalhar (pedido do autor):** ir **conversando com ele e explicando durante**, passo a passo: o que vai fazer,
     por quê, o efeito medido, antes de cada commit. Cada checagem nova nasce com caso que reprova (histórico da klein) e que
     passa (histórico da dante do Grok, numa cópia: `driver.sandbox` + `git archive origin/mestre-grokbot
     campaigns/dante_silverhawk`). Limiares (N do contador, pesos do ranking, tabela de iniciativa) vão ao autor pelo pop-up.
   - **Pedido do autor: extinguir o achatamento moral e ter simulação de mundo.** Palavras dele (2026-10-21): o mundo tem
     muita coisa cruel, como vendedor de escravos, e ele não consegue explorar nada; bordéis, até com gente que quer
     intimidade, nada disso é narrado; quando se propõe a fazer, sai tão sem graça que ele perde a vontade e pede skip; ele
     quer vilão bom e "coisas de simulação de mundo"; no Naruto RPG dele havia cenas íntimas com as esposas. A regra dele já
     permite e exige isso: `policies/content.md` §2 (registro único, o mais direto e adulto dentro dos limites; "campanha
     limpa com registro confirmado é violação (M13) — sanitizar é tão errado quanto exceder"; peso mostrado: "o preço na
     tabuleta do mercado de escravos"), §1.1 (cena íntima entre adultos, território livre até o limiar do ato), §3 (as duas
     faces do mundo). As duas campanhas têm `config.content.themes` escravidão, violência e tragédia `present`. **Medido:**
     klein, 211 turnos: "escrav" 0 vezes na narração, crime/tortura/execução 0, bordel/cortesã 7, turno com intimidade 1;
     dante, 101 turnos: escravidão 0, execução/crime 6, intimidade 0. Direções para propor ao autor (nada decidido):
     (a) **motor de instituições** (mercado de escravos, bordel, guilda do crime, casa de câmbio) como lugar/facção com dono,
     preço, gente com agenda própria, quem ganha e quem perde, ligado aos achados abertos do j3 "Instituição sem motor" e
     "Economia sem granularidade" (`dev/achados.md`; handoff §4, motor de Organização do REIGN); (b) **aviso de mundo
     limpo**: tema `present` sem aparecer em N cenas, calibrado nos dois históricos; (c) **vilões**: as recomendações 3 e 5
     (o engine decide que alguém age contra, inclusive o revés e a situação dramática; o LLM só explica), e a mentira/
     manipulação gravada como crença falsa (`accurate: false`: Grok 4, Claude 1 na campanha). Os limites fixos do §1
     (menores nunca; consentimento; violência sexual nunca em cena) são decisões do autor e ficam.
   - **Tema próprio, pedido do autor: intimidade e bordéis (vida adulta e desejo; NÃO é "mundo cruel").** Bordel e casa de
     cortesãs com gente adulta que quer estar ali, romance, sedução e cena íntima entre adultos, narrados com desejo e
     concretude até o limiar do ato (`content.md` §1.1, território livre; §2 nudez concreta, ecchi mostrado), com o
     consentimento decidido por cada NPC no próprio turno (`consent: true`). Hoje: klein, 1 turno com intimidade em 211 e 7
     menções a bordel/cortesã; dante, 0. Queixa do autor: quando a cena vem, sai sem graça e ele pede skip; no Naruto RPG
     dele havia cenas íntimas com as esposas. Direções para propor (nada decidido): (d) o bordel e a casa de cortesãs como
     **instituição viva** no mesmo motor de (a): dona ou dono, trabalhadoras e trabalhadores adultos com nome, raça, retrato,
     preço, o que cada um quer da vida, rivalidades, clientes que voltam; a NPC que se interessa de verdade conquista e é
     conquistada (memória [[encontros-reais-muitas-racas]]: encontro real, várias raças pela demografia do lugar, nunca fila de
     cortesãs); (e) **cena íntima sem graça**: antes de propor, mostrar ao autor trechos reais da klein (o T000177 do Jardim
     Âmbar e o turno com intimidade) e perguntar o que tirou a graça (ritmo, corte cedo, falta de desejo da NPC, descrição
     genérica); as checagens que existem são `BODY_SHOWN`, `BODY_UNDESCRIBED` e `ACT_CUT_EARLY`; (f) **relações que
     continuam**: a cena íntima muda o vínculo e a memória da NPC (o "depois" do §1.1 é cena), e ela volta com vontade
     própria pela iniciativa (recomendações 3 e 5).
   - **Próximo passo concreto:** explicar ao autor o plano das 6 em uma mensagem curta e começar pela 1 (medição), depois a 3
     (o defeito confirmado) e a 2; as direções (a)–(c) do mundo cruel e (d)–(f) da intimidade vão ao autor pelo pop-up antes de qualquer código.
34. **Leva de 2026-10-21/22 (feita, no `main`): as recomendações 1–5 do item 33 e as direções do mundo cruel e da vida adulta**,
   todas com decisão do autor pelo pop-up (as recomendadas); registro com dados, decisões e fontes em
   **`docs/research/profundidade_gm_llm/leva33.md`**. Commits: `aedf2cc` (1, `engine narration --depth`), `12036eb` (3, Mundo fora
   de cena a cada 8 turnos, o esquecido), `fccf0e1` (2, 🫂 por peso e "lembram juntos"), `2a370e0` (5, lance da iniciativa só do
   que o estado sustenta; `NPC_NO_MOTIVE` recusa, `NPC_NO_VECTOR` avisa), `d553d33` (4, `NPC_MEMORY_IGNORED`, `--keeps` e
   `NPC_STATIC_UNEXPLAINED`, "⏳ sem prazo" só no bloco) e o último (🌑 Mundo limpo a cada 20 cenas narradas apontando quem carrega o
   tema; 🏠 lugar vivo; `DESIRE_SILENT`; `sexual` cobra o corpo como `nudez`). Sem byte de regra `.md` novo (só o "procura o PC"
   trocado em `gm/time_and_world.md`). **O que o autor disse e mudou o desenho:** medo de vilão do engine sem motivo que a história
   explique (o motivo sai do estado e é conferido); escravidão em MT é rede de gente, não instituição, e a casa nobre com a empregada
   (Paul e Lilia); a maioria dos encontros pagos é só serviço (nada empurra a relação); o T000067 pesou por corte cedo, desejo delas
   sem voz e corpo sem concretude; ele reclamou da trava do limiar: o limiar fica (regra dele e limite do modelo, dito no chat).
   **OOC do SESSÃO (levas 32 e 33 juntas): `dev/ooc-pendente.md`** (o autor ainda não tinha colado o da 32; o Grok segue sem
   crédito, recados guardados). **Espera:** recomendação 6 (medir `--depth` nas duas mesas depois de ~20 turnos na klein);
   disputa entre NPCs (#8); relações NPC↔NPC (klein 0 arestas). Seguem esperando: j3 (T07) e os 3 achados dele, F6.
35. **Leva de 2026-10-22 (feita, no `main`): o laço entre NPCs e a disputa com prazo**, os dois que a 34 deixou esperando,
   com decisões do autor pelo pop-up (todas as recomendadas); registro com dados em
   **`docs/research/profundidade_gm_llm/relacoes_e_disputa.md`**. O OOC das levas 32+33 foi colado pelo autor (`86cb953`).
   `59cc42c`: aviso `NPC_TIE_UNRECORDED` (laço citado na ficha ou no que o NPC quer sem relação gravada; klein 18 e 0,
   dante 7 e 1) e a linha "entre eles" no 🫂. Commit seguinte: `schedule --contest <caso> --actors a,b`; o tick rola sem o PC
   com semente fixa pelo id (sem o `dice/log`), grava o vencedor em `event.contest` e deixa a pendência; `CONTEST_SCHEDULE`
   recusa o agendado à mão fora da lista; o lance "situação dramática" sugere a disputa. Sem byte de regra `.md`.
   **OOC do SESSÃO: `dev/ooc-pendente.md`** (perguntar se colou; apagar quando confirmar). **Espera:** a recomendação 6 (medir
   `--depth` depois de ~20 turnos na klein, junto com as arestas NPC↔NPC e as disputas marcadas); a hierarquia com vagas
   (depois de ver a disputa usada). Seguem esperando: j3 (T07) e os 3 achados dele, F6. Grok sem crédito, lido até `3fb2ddb`.
36. **2026-10-22, noite: o oráculo da taverna (klein T000223) e a cena sem teto (feito, no `main`).** O jogador pediu "taverna
   quase bordel"; o GM rolou `certo` 90% (regra "na dúvida sobre algo comum, a faixa é `certo`", do achado T000074), saiu 96,
   perguntou de novo no cais (NÃO) e alargou os dois NÃO para a cidade (F0213). O autor sentiu que "o Dev matou o RPG". Decisões
   pelo pop-up: o comum que o PC procura existe; `certo` sai do dado (`ORACLE_CERTAIN`, `rules/checks.json#oracle.no_dice`,
   também no oráculo à mão do turno); o NÃO vale no escopo, sem alargar; na campanha, retcon só dos fatos (F0210, F0211, F0213,
   K1355–K1358). **A pedido do autor, a cena íntima ficou sem teto** (`content.md` §1.1, `narration.md` §1-A, `erros_canonicos.md`
   #10, `AGENTS.md` §13, `narration.json#act_cut_rule`): o ato é cena em beats, cortar no limiar é escolha, antes dele segue
   evasão; o engine não mudou (já não proibia narrar o ato). **Antes de entregar, o autor exigiu simulação jogada:**
   `dev/playtest/relacoes_sim.py` joga a klein do T000223 numa cópia pelos comandos do SESSÃO (retcon, Lene do degrau ao depois,
   Mirabel do pátio ao casamento e às núpcias, o ato sem corte nas duas); 16/16, transcript em `dev/playtest/relacoes/transcript.md`.
   O `cena_intima_stress.py` antigo foi posto em dia (27/27; o GM que grava o desejo a cada beat não trava no `NPC_STATIC`).
   Achado da simulação resolvido antes do OOC, a pedido do autor: quem entra na cena no turno não é cobrado pelo
   `NPC_MEMORY_IGNORED` (o 🫂 do `turn new` não o mostrou) e aparece no `turn add` em "🫂 Entram na cena". **OOC do
   SESSÃO em `dev/ooc-pendente.md`** (o retcon com as peças testadas; perguntar se colou). O autor disse que pode levar o
   projeto a outra IA: o projeto segue agnóstico. (O SESSÃO aplicou esse OOC no T000224.)
37. **2026-10-23 (feito, no `main`): a revisão do main pelo Grok** (`origin/mestre-grokbot` até `281c4f8`, seção
   "Back-and-forth Demiurgus ↔ Claude"). O autor decidiu as 8 com o Grok ("Eu decidi junto com o Grok"); tudo em `6f8792a`,
   registro no topo de `dev/achados_feitos.md`: rastro da contida e do patrono (`magic.json#trace.sources`),
   `NPC_STATIC_UNEXPLAINED` aviso, lance que contraria o que o NPC quer cede ao próximo, `--stake` na disputa (não rola sem o
   PC) com `CONTEST_PC_WORD`, oráculo só o genérico sem dado, `theme_skip` no mundo limpo, `skip_requested` não é corte cedo.
   Achados sem decisão, feitos: o evento `retcon` só ensina o `public_summary` a quem o lote não regrava (`RETCON_KNOWLEDGE`;
   klein 15 K vivos com texto de mesa, dante 7), teste de skills sem o link local. **Demiurgo:** a frase do autor, exata, no
   `AGENTS.md` §1 (paga tirando exemplos da linha nova do `dice_and_oracle.md`); registrado como resolvido no
   `dev/achados_grokbot.md` do branch dele, a pedido do autor (commit no `mestre-grokbot`). Regras 178 976/179 000. **OOC do
   SESSÃO em `dev/ooc-pendente.md`** (retcon do K0635 e do K1365 com o OK do jogador, peças testadas numa cópia; perguntar se
   colou). Recado ao Grok entregue no chat (juntar o `main`; retirar K0362–K0368 da dante, se o autor aprovar). Grok lido
   até `281c4f8`. **Chegaram no fechamento (`origin/mestre-grokbot` `977a298`, não lidos a fundo):** o Grok juntou o `main`,
   aplicou o recado (T000108 retcon K0362–K0368, T000109 Corte do Adeus) e fechou a revisão; 6 abertos novos em
   `git diff d5f7fdc origin/mestre-grokbot -- dev/achados_grokbot.md`: **pedido ao Claude do ajudante local da Linhagem Quincy
   ("aprovado pelo Daniel, só executar"; escopo em `campaigns/dante_silverhawk/gm/…` no branch dele)**, faixa 📐 "raspando"
   0–4 larga demais (pedido do Daniel), `turn add` sem desfazer pedaço (`drop <n>`), `--importance`/`--public` do `event` no
   README, `MENU` só acusado depois do apply (turno selado), turno composto que vence 10 iniciativas de uma vez.
38. **2026-10-24 (feito, no `main`): os 7 achados do Grok do T000107–T000110** (`origin/mestre-grokbot` até `3666656`;
   registro `docs/research/grokbot_dante_t107_t110.md`). Decisões do autor pelo pop-up: **raspando 0–1** (limpo a partir
   de 2; medido 41–45% dos sucessos em 0–4); **auditoria da narração no `turn add` + o apply só acrescenta o menu** numa
   narração sem linha numerada (`MENU_APPENDED`; menu diferente é aviso); **até 3 iniciativas fora de cena por tick**
   (`social.json#npc_initiative.offstage_per_tick`; plano/prazo primeiro; em cena e agenda vencida fora da conta; o recap
   igual). Sem decisão nova: `drop <campo>[n]` e a lista `@n` no `turn add`, `--public true` recusado, README das flags,
   `nomes_herdados` na regra de mesa (exceção só da dante, por dado), `meta.retcon` + `retcon:` corrige o estágio da
   Herança sem marco. **Ajudante `linhagem.py`** commitado no `mestre-grokbot` (`campaigns/dante_silverhawk/gm/tools/`),
   simulado numa cópia da dante (dois Auswählen, `validate` limpo). Simulação jogada na klein:
   `dev/playtest/leva38_sim.py` → `dev/playtest/leva38/transcript.md`. Regras 178 976/179 000. OOC do SESSÃO e recado ao
   Grok no chat (perguntar se colaram). Espera: recomendação 6, j3 (T07) e os 3 achados dele, F6.
39. **2026-10-24 (feito, no `main`): os achados do Grok do T000111–T000146** (`origin/mestre-grokbot` até `aa758db`, registro lá em `c361158`; código em `7efd35d`;
   registro `docs/research/grokbot_dante_t111_t146.md`; o autor confirmou que colou o OOC da 38, e o Grok já tinha aplicado
   o recado dela). Causa comum de três achados: o mestre do Grok **parou de gravar a narração** no turno desde o T000113
   (36 turnos), então a auditoria ficou cega e o turno de lote recusado selava só com o oráculo. Decisões do autor pelo
   pop-up (as recomendadas): **`NARRATIVE_MISSING` recusa** turno de jogo sem narração (klein 0 casos); **poder novo de
   dom nasce por regra de mesa ou marco**, nunca oráculo (`gm/dice_and_oracle.md`); **peça `travel`** (move o grupo,
   relógio no passo do PC ou da coluna com `--world-pace`, `--hours` da chegada, rota gravada no local). Sem decisão:
   `schedule 14` = dia da estação e passado recusa; `@k`/`@f`/SCH listados no `turn add`; ator/testemunha em cena conta
   como aparição; `play_gap` (meta fora do PATRON_* e da rotação); `event_amend` em `meta.retcon`; idade no 🫂;
   `SCENE_STALE`; lembrete 👁️ no `check` (`checks.json#shared_reading`). Echt/Blut Vene já decidido com o Grok
   (`echt_desperto`). Simulação jogada `dev/playtest/leva39_sim.py` (achou o `NARRATIVE_MISSING` recusando o primeiro lote e
   a chegada na mesma hora da saída; os dois corrigidos). Regras 178 972/179 000. OOC do SESSÃO e recado ao Grok no chat
   (perguntar se colaram). Espera: recomendação 6, j3 (T07) e os 3 achados dele, F6, a aresta duplicada de `dev/achados.md`.
40. **2026-10-25 (feito, no `main`): os achados do Grok do T000153–T000159** (`origin/mestre-grokbot` até `430bb27`; código em `44ad335`;
   registro `docs/research/grokbot_dante_t153_t159.md`; o autor colou o OOC da 39, e o Grok aplicou o recado dela no
   T000151). Três casos: narração selada com o herdeiro errado (T000153) e o prazo errado (T000157), e o lote reenviado que
   somou ao primeiro (T000159: 2 eventos, 2 decisões do Hugo, uma com fato inventado). Decisões do autor pelo pop-up:
   **errata no `meta.retcon`** (`event_amend` com `{"turn", "field": "narrative|npc_decisions[n].decision|events[n].summary",
   "old", "new", "reason"}`; o antigo em `amended`, selo novo, o evento leva o do ledger, menu fora: `AMEND_OLD`,
   `AMEND_MENU`); **`turn reset`** (o turno proposto volta ao começo, rolagens/feitiços/oráculo ficam; a saída do `turn add`
   diz "somados"); **📌 guarda a posição** (herdeiro, título, cargo, casamento no `profile.fixed`; só `docs/state_format.md`).
   Fora: detector de título (1 em 148), `turn preview`, recusa de duplicata (dante 4+6, klein 1+4 legítimas). Simulação
   `dev/playtest/leva40_sim.py` (achou o `«»` da retirada no `turn add`; corrigido). Recado ao Grok e OOC do SESSÃO no chat
   (perguntar se colaram). Espera: recomendação 6, j3 (T07) e os 3 achados dele, F6, a aresta duplicada de `dev/achados.md`.
41. **2026-10-25 (feito, no `main`): os 19 achados do Grok do T000162–T000188** (`origin/mestre-grokbot` até `91ea3e0`; código em
   `e8d0992`; registro `docs/research/grokbot_dante_t162_t188.md`). O autor colou o recado da 40 no Grok (aplicado no T000163),
   mas **não colou o OOC da 40 no SESSÃO** (está jogando no Grok; a klein parou no T000226): o OOC das levas 40+41 está em
   `dev/ooc-pendente.md`. Decisões do autor pelo pop-up (as recomendadas): **`ROLLS_UNSHOWN`** (rolagem sem 🎲/🔮 não sela; o
   fixture dos testes desliga com `strict_rolls`); **`--training "quem:arte"`** no `travel` e no `time advance` (até 3 h/dia);
   **vestuário** medieval no `economy.json`; **dinheiro sem lugar** é ficção; **`linhagem.py fragmento`** no branch do Grok.
   Sem decisão: 📜 regras de mesa e 🗣️ língua no 📌 (`LANGUAGE` na auditoria), decisão de NPC em cena é aparição, rótulo de
   hora velho refeito pelo apply, `know --label`/`@<rótulo>`, `event_amend` vazio recusa, `BAD_PIECE` → `--from`,
   `NPC_UNARMED`, ajuda do `event`, "o guarda longe ouve?" no `gm/dice_and_oracle.md` (pago tirando a lista de disputas).
   Simulação `dev/playtest/leva41_sim.py` (Greta recebe o Fragmento; achou a mensagem "em cena" do `TRAINING_WEEK_DUE`,
   corrigida). Regras 178 921/179 000. Recado ao Grok no chat. Espera: recomendação 6, j3 (T07) e os 3 achados dele, F6, a
   aresta duplicada de `dev/achados.md`.
42. **2026-10-26 (feito, no `main`: `8f25cb7`): os 9 achados do Grok do T000174–T000195** (`origin/mestre-grokbot` até
   `6561d89`; o `46ce084` do Grok só grava as decisões, lido até `8e68176`; registro `docs/research/grokbot_dante_t174_t195.md`).
   Decisões do autor (colou no pop-up o bloco tirado do chat do Grok; contador a cada 6): lance `avanço` pelo objetivo parado
   há mais tempo (do `motive` das decisões), DNA impresso pelo recap + 🎬 no turn new, 🎲 a cada 6 turnos sem dado,
   `SCENE_MOVED`. Pela recomendação, medida: `EVENT_OUTSIDE_SCENE` (só no turno de um evento), `ARRIVAL_UNSCHEDULED` (estreito;
   a simulação achou que casar por nome calava o aviso), `event_amend` de actors, ajuda do `--initiative`. Simulação
   `dev/playtest/leva42_sim.py` (Ivo lido, Clara aceita a ordem, a errata do E000264). Regras 178 972/179 000. OOC das levas
   40+41+42 em `dev/ooc-pendente.md` (klein parada no T000226). Recado ao Grok (com o que falta da 41: Edric, Hugo e Mila sem
   arma no T000195) em `dev/recado-grok-pendente.md`: o autor ainda não colou. Espera: recomendação 6, j3 (T07) e os 3 achados dele, F6, a aresta
   duplicada de `dev/achados.md`. Texto original do item, para referência: `origin/mestre-grokbot` em `6561d89`
   (`git diff aa7d4b1 6561d89 -- dev/achados_grokbot.md`; a dante foi até o T000195; o Grok já juntou o `main` da leva 41).
   Nove itens, cada um com a recomendação dele: (1) ordem do PC que vira só saber e nunca objetivo (`ORDER_NOT_GOAL`); (2) o sangue
   tratado como rede (erro do GM; topologia no texto da TR); (3) deriva depois do resumo de contexto: `retomar`/`recap` mostrarem
   `campaigns/<c>/gm/estilo_mesa.md`; (4) rolagens sumiram em 19 turnos sociais (`SOCIAL_NO_CHECK`, contador no recap); (5) mesa
   esvaziada: quem está no local e fora da cena (`MEAL_ABSENT`); (6) actor de evento fora da cena vaza saber de novo (T000190; na
   leva 41 ficou só a ajuda do `event`: rever com este segundo caso); (7) `event_amend` com `actors`/`witnesses`; (8) chegada que
   existe só no saber (`ARRIVAL_UNSCHEDULED`); (9) `npc --initiative false` recusado (flag sem valor na ajuda). **Próximo passo:**
   ler a lista inteira, medir cada um no histórico, e seguir o fluxo (micro e macro, pesquisa, decisões pelo pop-up, simulação).
43. **2026-10-27 (feito, no `main`): leva 43, os achados do Grok do T000200–T000205 e a pesquisa externa do Chief**
   (`origin/mestre-grokbot` até `d536a60`; registro `docs/research/grokbot_dante_t200_t205.md`; simulação
   `dev/playtest/leva43_sim.py`). O autor pediu pesquisa e crítica antes de aplicar. Decisões pelo pop-up: 📇 estreito no
   `turn new` (até 3 NPCs citados fora da cena e do lugar), lista "evitar" e termo novo de fora, Wissen só saber (o
   Auswählen só se o Dante quiser mostrar), `hosts/grokbot/` no branch do Grok. Pela medição: `AMEND_KNOWLEDGE` (o
   `retract` já existia; pegou K1539, K1214, K1227, K1228 da dante), `/salvar` grava o cursor e o `retomar` avisa o cursor
   velho (a klein estava assim), `DC_HAND_CASUAL` (CD à mão com atributo 18+), `CHECK_UNASKED` só quando ia rolar (o casual
   sai com 📐 e ✨: o t236 do autor). O DEMIURGUS ganhou (a), (c) e (d) no branch do Grok. Regras 179 000/179 000 (o
   `$(git ls-files --deleted -- RETOMAR.md)` da migração e o item "faixa inferior" duplicado saíram para caber). Recado ao
   Grok em `dev/recado-grok-pendente.md` (DNA linha 48, retirar os 4 K, Wissen na TR0001); OOC da klein em
   `dev/ooc-pendente.md` com a leva 43. Espera: recomendação 6, j3 (T07), F6, a aresta duplicada de `dev/achados.md`.
44. **2026-10-27 (feito, no `main`): leva 44, o aberto GRANDE do Grok "arco do GM inflado" (dante T000001–T000208)**
   (`origin/mestre-grokbot` até `b0ff936`; registro `docs/research/grokbot_dante_arco.md`; simulação
   `dev/playtest/leva44_sim.py`). O autor pediu crítica e referências, e corrigiu a medição no meio: **reagir ao que o GM
   trouxe não é escolher o arco** (o lacre verde nasceu do "passe essa quest logo" do T000099; depois disso o
   `threads.json` não mudou e o arco cresceu nas cenas; 18 de 30 turnos com iniciativa de NPC). Decisões pelo pop-up:
   🏠 teto de iniciativa (`social.json#initiative_ceiling`, 8 de 10 com cadência 3), 🚪 saída no menu
   (`narration.json#long_stay`, 20 turnos), `SKIP_SHORT` (`#skip_request`), fio inferido no `THREAD_STALE` (pessoas do
   `about` dos fatos do fio; lugar só pelo `related`), fechar o arco é feito pela escala (sem S++). Fora, medido:
   orçamento de turnos por fio, `intent.thread` obrigatório, campo `origin`. Orçamento de regra no teto (179 000): o
   catálogo de recompensa e os tipos de eco viraram ponteiro para os JSON, o "Sem teto" da narração ficou ponteiro do
   `content.md` §1.1 sem perder nada. Recado ao Grok em `dev/recado-grok-pendente.md` (o da leva 43 foi aplicado em
   `8b7455c`); OOC da klein com a leva 44 em `dev/ooc-pendente.md` (ainda não colado: a klein segue no T000226).
45. **2026-10-27 (feito, no `main`): leva 45, mestrar com motivo, e a suíte de testes** (pedido do autor, sem achado do
   Grok; registro em `dev/achados_feitos.md`; simulação `dev/playtest/leva45_sim.py`). Antes, a suíte: 341 s → ~54 s
   (`ec4d733` mundo pronto por processo, `456b5df` `tests/paralelo.py`, `6569abe` README com trava, `aba3849` o projeto
   só aponta para o `paralelo.py`; sandboxes em `%TEMP%
pg-testes`, pasta na exceção do Defender). Depois, pelo pop-up:
   patrono por gatilho (`PATRON_CLOSING`), reação com estímulo (Swain), voz no 🫂, ponytail fora do jogo (`AGENTS.md`
   §2), `EDGE_DUPLICATE`; memória do NPC fica aviso. Recado ao Grok em `dev/recado-grok-pendente.md`; OOC 40–45 em
   `dev/ooc-pendente.md` (klein no T000226). A simulação mostrou o GM contrariando o plano gravado de quem entra: próxima
   ideia, o 🫂 de quem entra antes da decisão (proposta, não feita).
46. **2026-10-27 (feito, no `main`, `757f8f6`): leva 46, os 3 atritos do Grok sobre a leva 45** (`5968059`; registro em
   `dev/achados_feitos.md`): o nome do patrono na prosa conta como aparição; a bênção pequena sem pedido não é gatilho de fala
   (`unasked_offer.how` no `PATRON_STINGY`); o 📐 diz por onde sai a folga (`margin_bands.medium`). Sem simulação jogada (mudou
   mensagem e contagem, não a cena). Recado em `dev/recado-grok-pendente.md` (o da 45 foi aplicado em `c17a7e6`).
47. **2026-10-27 (feito, no `main`): leva 47, os sete Abertos do Grok da dante T000210–T000223** (`origin/mestre-grokbot`
   até `b44d6c9`; registro `docs/research/grokbot_dante_t210_t223.md`; simulação `dev/playtest/leva47_sim.py`). Pelo
   pop-up, as recomendadas: rotina de treino na ficha somada pelo apply (o detector por palavra do Grok errava ~4 em 5),
   mesada da casa na ficha de domínio paga pelo fechamento da estação, TR0007 fica na dante e só o marco vira geral
   (`milestones.origin_work`), duelo entre figurantes por rank (`contests.extras`). Sem pop-up: manobra do NPC no
   `rpg-npc-act`, `ROLLS_AT_END`, `set location` recusado. Recado em `dev/recado-grok-pendente.md` (o da 46 foi aplicado
   em `d7b6066`); OOC das levas 40–47 em `dev/ooc-pendente.md` (klein no T000226). Limite visto e deixado: domínio criado
   no meio da estação fecha primeiro a estação corrente.
48. **2026-10-28 (feito, no `main`): leva 48, o t287 do Grok e o t272 do autor** (`origin/mestre-grokbot` até `149d267`;
   registro em `dev/achados_feitos.md`; simulação `dev/playtest/leva48_sim.py`). Turno composto só a pedido (o GM pode
   oferecer no menu, decisão do autor). Objetivo cumprido fecha e leva o plano (`live_plan`; passo `pending` vale). O autor
   pediu garantia de que o GM confere a história antes de usar o que o NPC quer: `NPC_WANTS_UNCHECKED` a cada 3 dias de jogo
   (`review_days`), `--checked`, 🔎 no 🫂 com a idade de cada objetivo. **Recusa nova**: no OOC (topo) e no recado.
   Recado em `dev/recado-grok-pendente.md` (o da 47 foi aplicado em `7e84869`); OOC das levas 40–48 em
   `dev/ooc-pendente.md`. Em paralelo, a sessão "Caminho do GM até regras e arquivos" (pedido do autor): `engine rules`,
   índice `rules/index.json`, 📚 nas recusas, `engine find`, `POINTER_BROKEN`; juntada no `main` com o "feche o worktree"
   do autor (suíte da junção 630 OK), branch local apagada. O recado e o OOC já trazem as duas partes.

49. **2026-10-31 (feito, no `main`): leva 49, os Abertos do Grok** (`origin/mestre-grokbot` até `6b72e3d`; registro em
   `dev/achados_feitos.md`; simulação `dev/playtest/leva49/transcript.md`). Tutor no relógio ×2 (`engine train --tutor`,
   `TUTOR_RANK`; o autodidata rende assim sozinho, sem somar) e o reencarnado ×1,5 dos 10 anos em diante, decisões do autor
   depois da comparação com GURPS, Ars Magica e Xanathar. `TURN_EMPTY` vale também no `world.*`; a recuperação respeita a
   mana reservada. O autor achou o `achados_grokbot.md` grande demais: o Resolvidos dele duplicava o nosso
   `achados_feitos.md`, e o recado pede que ele deixe só os Abertos. Recado em `dev/recado-grok-pendente.md` (o da 48 foi
   aplicado); OOC das levas 40–49 em `dev/ooc-pendente.md`. **Aberto para a próxima leva:** o `time advance`/`travel` de
   1+ dia avisar os fluxos do skip que o lote não tocou (trajetórias, finanças, rumor; `gm/time_and_world.md`), medindo
   antes no histórico da dante. Os `[Design]` do Grok são do Designer (`design/recado-dev-2.md`, a assinatura no `cast`,
   espera o OK do autor).
50. **2026-10-31 (feito, no `main`): leva 50, os 10 [DEV] do Grok e o recado nº 3 do Designer** (`origin/mestre-grokbot`
   até `66074a3`, com os resíduos de `e013e22`; registro em `dev/achados_feitos.md`; simulação
   `dev/playtest/leva50/transcript.md`; testes `tests/test_retomada.py`). Pelo pop-up, as recomendadas: `SKIP_FLOWS` é
   aviso; importância obrigatória na peça `event` (`EVENT_IMPORTANCE`, recusa nova); `⏳` de sessão longa a partir de 50
   turnos de jogo (`config.session_long_turns`). O autor também liberou o §1 (☠️ no `attack` e na `initiative`) e o §3
   (`turn new --option N`) do recado nº 3. Sem pop-up: `last_image`/`recent`/rótulo de hora pelo engine quando o GM não
   grava, hora na abertura da `situation`, recap com o turno do menu, `knows --about/--last`, recusa de estado sem os
   avisos de pé, `SCHEDULED_PAST`. O cálculo do dano da arma saiu para `checks._weapon_damage` (o `attack` e o
   `max_blow` usam). Recado ao Grok no `dev/recado-grok-pendente.md`, no mesmo bloco do nº 4 do Designer; OOC das levas
   40–50 em `dev/ooc-pendente.md` (klein no T000226). Orçamento de regra: 179 895 / 179 900.
51. **2026-11-01 (feito, no `main`): leva 51, o Grok Bot sai e os recados nº 0 e nº 4 do Designer** (registro em
   `dev/achados_feitos.md`). O Grok não mestra mais aqui: o branch `mestre-grokbot` virou a tag `arquivo/mestre-grokbot`
   (`bf02612`, o corpus da dante) e saiu do remoto; saíram `docs/research/` (leitura: `git show cec4c92:docs/research/…`),
   o recado ao Grok e as dores do Demiurgus. **Regra do autor: o projeto é agnóstico; nenhuma citação de origem a host**
   (nem "achado do Grok Bot") em engine, testes, regras, docs e gm; a medição diz a mesa (klein, dante). O histórico do
   Dev fica como registro. `gm/dice_and_oracle.md` virou `gm/dice.md` e `gm/oracle.md`. Modo DESIGN com cursor próprio
   (`design/RETOMAR.md`, o Designer o grava e commita). `cast --verso` obrigatório no canto pleno e no ritual
   (`CAST_NO_VERSE`, `VERSE_NOT_NARRATED`); `gm_conduct.md` §7 por troca. OOC das levas 40–51 em `dev/ooc-pendente.md`
   (klein no T000226). Orçamento de regra: total abaixo de 179 900. **Próximo:** o §1 do recado nº 1 do Designer (mapa
   político por camada), que ele quer antes da sessão zero da campanha nova; confirme com o autor e avise o Designer
   quando estiver no `main` (ele não roda `engine new` antes).

## 1. Estado

- Tudo no **`main`**. `validate` válido nas campanhas (na `klein_caelwyn`, `REWARD_DUE` do E000301 e o
  `TIME_LABEL_CLOCK` do rótulo "dia 17" que o T000226 deixou, ambos de jogo; a `dante_silverhawk` do Grok, numa cópia com
  o engine novo, válida, com o `THREAD_STALE` do lacre verde, que a leva 44 passou a enxergar).
- `dev/playtest/rodada2/narra.py` quebrava num `check` social recusado por `CHECK_UNASKED`: corrigido (o jogador
  escolhe a etiqueta `[Persuasão · CAR]`, o roteiro rola `--skill persuasao`).

## 2. O que entrou (referência rápida)

| Mecânica | Onde | Códigos |
|---|---|---|
| Folga 📐 no `check` e no `attack`; sem dado por 2+ ranks/faixas, a distância escolhe | `checks.json#margin_bands` | — |
| Feito casual ✨ com imagens da ficha (atributo efetivo 21+) | `attributes.json#casual_feats`, `stats.casual_feats` | `CASUAL_FEATS_MISSING` |
| Piso de PV: Santo 160, Rei 300 | `attributes.json#derived.hp_max.rank_floor` | `PV_BELOW_RANK_FLOOR` |
| Deslocamento 1/1,25/1,5/3/10/50× por faixa de AGI; `speed_band` sobe | `attributes.json#speed_by_band` | — |
| `engine train`: d20/semana vs CD 10, marco em 50·(n+1)², gasto baixa pendentes | `progression.json#training_clock` | `TRAINING_CLOCK`, `TRAINING_SPEND` |
| Técnica com mecânica (`advantage {when, counter}` via `--tecnica`, `initiative`, `speed_band`, atributo) e origem | `swordsmanship.json#technique_mechanics` | `TECHNIQUE_MECHANICS`, `TECHNIQUE_INCOMPLETE` |
| Crítico só no 20 natural; **falha crítica só no 1 natural**; no golpe, "com sobra" +½ dos dados, "escala" e 20 dobram | `checks.json#degrees`, `combat.json#critical.by_band` | — |
| **Falar a magia:** `--forma` obrigatória, `--escala <rank>` acha rank e sobrecarga, `--mana N` é a potência, `--velocidade` só registro; quem conjura em silêncio encanta por padrão (canto pleno); efeito Deus só de conjurador Deus; mista `agua+vento` com CON CD 15 (falha = metade da mana) | `magic.json#speaking`, `#effect_ceiling`, `#mixed_magic`, `#amplification_chant.default_for_silent_casters`; `engine/magic.py#route_cast`, `#cast_on_turn` | `CAST_NO_FORM`, `SCALE_OUT_OF_REACH`, `MANA_DECLARED_SHORT`, `BAD_MIXED`, `MIXED_RANK_TOO_LOW`, `CAST_MIXED_CHECK` |
| **Defesa ativa:** `attack --apara` (rank de espada) ou `--esquiva` (AGI, só golpe físico) depois do acerto; `--tecnica-alvo`, `--defesa-total`, `--protetor`; Deus-Água vantagem e contra com folga ≥ 10, Deus-Espada nega a vantagem e soma 25% dos dados, Deus-Norte +2 em `finta`/`desarme` e rank em arma improvisada; só a Quebra de Feitiço apara feitiço (`check --dc ac: --apara`); zonas `engaged`/`far` no encontro | `combat.json#defense`, `#engagement`; `checks.json#contests.{finta,desarme}`; `swordsmanship.json#schools`, técnicas; `engine/checks.py#_defend` | `PARRY_NO_SWORD`, `PARRY_SPELL`, `PROTECTOR_FAR`, `NOT_ENGAGED`, `ENGAGEMENT` |
| **Treino:** folga positiva × `clock_factor` (reencarnado criança, Crescimento Acelerado; ×4 juntos); 20 h de cena = 1 semana | `progression.json#multipliers`, `#training_clock.hours_per_week` | `TRAINING_AGE`, `TRAINING_WEEK_DUE` |
| **CD derivada de quem resiste:** `mundo:<rank>` (= `threat:`), `vs:<id\|categoria>[,…]` (a maior passiva; social = CAR, ou CON contra Enganação, + o ofício `profile.social_category`, sem rank; físico pela ficha), `--disputa <caso> --vs <id>` (lista com fonte; sem arte, a faixa do atributo é a escala); registro com `form`/`derived` | `checks.json#forms`, `#contests`, `skills.*.{against, social, resists_with}`; `engine/checks.py#_vs_dc`, `#run_contest` | `DC_WRONG_FORM`, `SOCIAL_CATEGORY`, `CONTEST_UNKNOWN`, `CONTEST_ATTRIBUTE`, `DC_SOURCE` |
| Quest fechada sem dado do PC grava `resolved_by` (arte 2+ ranks acima ou `sem_resistencia`) · agendado com `at` (período) e lembrete · quem está em cena tem a ficha no local · patrono de graça oferece sem pedido | `ranks.json#scale_resolution`, `calendar.json#day_periods`, `origins.json#patron.unasked_offer` | `QUEST_SCALE`, `SCHEDULED_NO_TIME`, `SCENE_LOCATION_MISMATCH`, `PATRON_STINGY` |
| **Fio de mistério:** `threads.json#mystery` (pergunta, verdade com `source` D/F/E/K, revelações com 3 caminhos, 1–3 perguntas abertas com `link`); oráculo `--thread --serves`; cena do fio = `intent.thread` ou oráculo do fio; 2 cenas mortas → a próxima entrega a revelação por outro caminho, com custo; retirar = `dormant` | `checks.json#mystery`; `engine/checks.py#run_oracle`, `#mystery_served`; `engine/validate.py#_validate_mystery`; recap | `MYSTERY_NO_TRUTH`, `MYSTERY_BOARD`, `REVELATION_PATHS`, `THREAD_STALE`, `ORACLE_THREAD`, `ORACLE_SERVES`, `ORACLE_FISHING` |

Não feito (fica com o GM): contar a reação gasta por rodada e o "1x/combate" das técnicas (a linha ⏳ e o limite
saem na ⚙️).

## 3. Próximo trabalho: continuar o j3 do T15 (quando o autor liberar o jogador)

**2026-11-05 (levas 77–79 e j3 T13–T14).** O j3 está no `T000018` (T14 de 30). A narração `copia/gm/narr/T018.md` **não foi
ao jogador**: o autor pausou o jogador cego. Para retomar: a sandbox nova pelo passo 1 abaixo (o snapshot já tem o
`T000018`); um `jogador-cego` novo com o texto de `copia/gm/brief_jogador.py`, acrescido da resposta P14 e da narração
T018; depois `tr.py` por turno e o "pronto" ao Designer (ele audita cada turno). Mundo vivo em dia (as 3 iniciativas dos
rostos novos no T14). Os rostos: Arnold Blackboar, Edgar (Markien), o rei Lothar (Valdren); 7 instituições
(`inst_mesa_escolas` no T14). Próximo do jogo: o conselho da tarde (`SCH0003`: a carta de Milis, as duas contas de Hilda;
o dízimo e a escola de Milis viram instituição quando o conselho os fundar; gatilho da fase 2 no menu).

**Leva 72 (achados da dante T000087–T000089).** `NAME_CLASH` (aviso: a prosa apresenta pelo ofício alguém com o nome de um NPC fora de cena; 1 em 308 turnos), `ASLEEP_ACTS` (recusa: quem dorme não age, vê nem decide; dante 6 turnos com o sono do T045), a saída do homônimo no `NPC_TIE_UNRECORDED`, Vera → `race_meio_daemon` (troca o `race_mestico` do OOC da leva 71). Simulação em `dev/playtest/leva72/transcript.md`. OOC único (levas 71 e 72) ao autor.

**Leva 71 (recado nº 19 do Designer).** Raça concreta (`RACE_NOT_CONCRETE`), dita na prosa da apresentação (`RACE_NOT_NARRATED`; decisão do autor: a raça mais comum da demografia do lugar fica sem nome), o dado da demografia no `turn add` (`rules/races.json#demography`, filtros `nao_humana`/`adulta`), `adult_venue` com `CHILDLIKE_IN_ADULT_VENUE`. "Pronto" mandado ao Designer (ele confere o diff e a medida); OOC da dante (Vera → `race_mestico`; a casa e o quarto com `adult_venue`) ao autor. **Leva 70:** `agent_state.plan` em texto é recusado (`SCHEMA`) e o tick não quebra mais com o legado.

**Leva 69 (recado nº 18 do Designer).** O desejo do PC: `profile.desire`, `DESIRE_ORIENTATION`, o dado do corpo do gosto no `turn add` (`rules/social.json#pc_desire`). OOC da dante ao autor.

**Leva 68 (leva B do motor de instituição).** Feita: legitimidade medida, passo da aprovação por alcance, fontes com número, efeito da instituição na aprovação e na fonte, soldo. Próximo: o turno meta na cópia do j3 (plano §4.3): as 9 instituições com dono, ganha/perde, regiões e fonte; a Caixa migrada de `fundos` para `instituicoes[].fundo`; o `trono` de Thalmark; as fontes com número; os rostos de Markien, Valdren e das casas antigas. Depois, o T13.

**Leva 67 (recados nº 16 e 17 do Designer).** O 📜 mostra a cabeça da regra; o 🌑 volta a cada 5 cenas também com carregador. OOC da dante (TR0001 com o texto novo) ao autor.

**Leva 66 (leva A do motor de instituição).** Feita: `instituicoes[]` com custo, fundo, maturação, relatório `produziu|falhou|nada` e rosto (`rules/domain.json#institutions`, registro em `dev/achados_feitos.md`). Próximo: a leva B (plano §4.2), depois o turno meta na cópia do j3 com as 9 instituições e a Caixa migrada de `fundos` para `instituicoes[].fundo`.

**Leva 65 (recado nº 15 do Designer).** O 📜 do recap mostra o `text` da regra de mesa (`engine/memory.py#fixed_lines`). O OOC da dante (idade e corpo de Gerard e Pernida, regra de mesa sem romance com Dante) foi ao autor no chat.

**Atualização de 2026-11-02, noite (leva 64).** Feito: o plano do motor de instituição foi ao autor
(`dev/plano_motor_instituicao.md`, `5ed7e34`), que escolheu as quatro recomendadas: o desenho do Designer sobre
`projetos` e `ministros`; a legitimidade medida dos insumos do SM §30; o sentimento com passo por alcance; as fontes com
número e a tabela de soldo. O recado nº 13 do Designer foi aplicado (`f7be7a8`; registro em `dev/achados_feitos.md`;
simulação em `dev/playtest/leva64/transcript.md`; o OOC da dante foi entregue ao autor no chat). O recado nº 14 do Designer
(a leitura do salão é opção do PC, não bloco do GM; D2 do j3) também entrou: `narration.md` §6.4. **No j3, do T13 em
diante, o GM não narra o bloco `🏛️ Leitura do salão`: a leitura das facções é uma opção do menu** (o Designer mede do
T16 em diante). **Próximo, nesta ordem:** (1) a leva A do motor de instituição (plano §4.1), depois a leva B (§4.2);
(2) o turno meta na cópia do j3 (plano §4.3, com os rostos de Markien, Valdren e das casas antigas) e o T13.

**Atualização de 2026-11-02 (levas 62–63).** O autor tirou a trava ("quero já resolver os problemas"): corrige-se
no meio do episódio, com auditoria conjunta do Dev (engine e estado) e do Designer (condução e narração). O recado
do Dev nº 1 está em `dev/recado-designer-1.md`, e o laudo do Designer em `design/laudo-j3-T01-T07.md` (com o
adendo do T08–T12). Já jogados T08–T12 (`T000011`–`T000015`); `T000010` é o turno meta de migração para o engine
de hoje. **A ação pendente é a resposta do jogador ao T12**, no fim do transcript ("T13 · pausado aqui"): a mesa
da escola, que vai ao acordo com Milis no conselho da tarde (`SCH0003`).

Para retomar:
1. `driver.sandbox("rodada3_rei", base=<scratchpad novo>)`, copiar `copia/rei_que_delega/` para
   `<cópia>/campaigns/` e `copia/gm/` para o scratchpad. Em `gm/gm.py`, trocar `<scratchpad>` pelo caminho
   novo; em `gm/eng`, trocar o `ROOT`. O `gm.py` lê as narrações de `gm/narr/` e o `tr.py` acrescenta o turno ao
   transcript do repositório.
2. **Antes do T13, num turno `world.*` na cópia:** dar rosto com ficha e `agent_state` a Markien (hostil),
   Valdren (rival) e as casas antigas, com a Blackboar à frente (fria). É o D4 do Designer, e o `🎭` do
   `turn new` vai cobrar no T000020. Depois desse turno, as casas antigas reagem à unção, ao dízimo e ao
   "caso igual para o nobre" pelo que querem.
3. **Jogador:** um `jogador-cego` novo, com o `copia/gm/retomada.md` (proposta e respostas da sessão zero,
   o "anteriormente" do T01–T06), o T07 e o P08, e depois as narrações `T011`–`T015` com as respostas
   `P09`–`P13` na ordem. A persona nova (decisão 11 do programa) já deixa várias ações de uma mesma decisão.
4. O T13 é o conselho da tarde: a carta do arcebispo aberta (o que ela autoriza sobre o dízimo é fato novo,
   pelo oráculo, com `--why`), as duas contas da Hilda (lei do custo da guerra, `TR0007`), a mesa da escola e o
   gatilho da fase 2 (o rei anunciar a partida) no menu. Número do mundo por dado vai com `roll --why`.
5. **Motor de instituição:** o autor decidiu desenhá-lo depois do laudo do Designer, e o laudo chegou. O
   desenho dele: na fundação, o Mestre decide 3 campos (o dono, um NPC que opera e responde; o custo por estação;
   quem ganha e quem perde, com rosto). O motor guarda a maturação em estações e o estado (nova, funcionando,
   falhando). O `domain --season` debita o custo, move o fundo, amadurece e pergunta ao GM, uma por uma,
   "produziu, falhou ou nada?", com o `check` do dono quando há risco. Próximo passo: trazer ao autor o plano
   com opções (bench contra o SM; REIGN e Kingmaker), cobrindo os 3 [DEV] do j3 em `dev/achados.md`.

O texto abaixo é a retomada de outubro (T08), e serve de referência para os caminhos e as lições.

**Onde está tudo**
- Programa fixo (o GM não edita): `dev/playtest/rodada3/programa.md`. Transcript (o autor acompanha pelo
  painel): `dev/playtest/rodada3/transcript.md`; atritos: `atritos.jsonl` (12 até aqui); relatório parcial:
  `relatorio.md`; ficha da sessão zero: `escolhas.json` (o jogador somou o 3º domínio "estatística e
  administração pública" e Adelheid letrada).
- **A cópia** (campanha `rei_que_delega`, `T000001`–`T000009` aplicados) mora no scratchpad da sessão
  antiga: `C:\Users\Daniel\AppData\Local\Temp\claude\C--Users-Daniel-OneDrive-Documentos-MUSHOKU-TENSEI-RPG\d4800d1f-2b0d-456c-8335-c50ee214b4d5\scratchpad\rpg-playtest-rodada3_rei`.
  **Snapshot no repositório:** `dev/playtest/rodada3/copia/rei_que_delega/` (a campanha inteira) e
  `copia/gm/` (helpers `gm.py`, `tr.py`, `eng`, os scripts `t00N.py` de cada turno e `narr/` com as
  narrações `T00N.md` e as respostas do jogador `PNN.txt`).
- **Jogador:** subagente `jogador-cego`, id `ac42ef518e92ae292` (Opus 5.5), continuado por SendMessage.

**Retomar**
1. Se a cópia antiga ainda existir no scratchpad acima, use-a. Se não: no scratchpad novo,
   `driver.sandbox("rodada3_rei", base=<scratchpad novo>)` (copia engine, universes e o `_template`),
   depois copie `dev/playtest/rodada3/copia/rei_que_delega/` para `<cópia>/campaigns/` e confira com
   `engine validate rei_que_delega` (✅, só `UNUSED_TRAIT`). **Não** rode o `mundo.py` (ele remonta do zero).
2. Copie `copia/gm/` para o scratchpad novo e troque os caminhos fixos de `gm.py`, `tr.py` e `eng`
   (eles apontam para o scratchpad antigo; `tr.py` acrescenta o turno ao transcript do repositório).
   Ao fim de cada fase, atualize o snapshot (`copia/`) junto com o commit.
3. **A ação pendente é a resposta do jogador ao T07** (fim do transcript, "T08 · pausado aqui"): ele troca a
   Caixa da Guarda para **um cinquentavo só dos homens, sem contribuição mensal do tesouro**, que vira
   **garantidor** (paga a viúva se a caixa faltar, antes de qualquer outra despesa, "até da minha"); a
   leva também contribui quando recebe soldo; **dois guardas eleitos guardam as chaves** e Hilda conta o
   livro por estação na frente deles; Marthe recebe a metade pela caixa e **o soldo inteiro do primeiro ano
   vem do tesouro, à parte**. A conta dele: 1.800 × 600 cobres × 1/50 = 21.600 cobres/mês = **32,4 Ouros
   por estação** (≈130/ano) dos homens; a sobra do tesouro volta para perto de 90, menos ~0,9 da Marthe.
   No turno: reverter os +162.000 de `despesa_estacao` (`inc -162000`, reason) e ajustar
   `fundos[caixa_da_guarda]` (entrada 64.800 por estação, regra nova); `TR0006` corrige a `TR0005`
   (regra de mesa não se apaga). Atrito provável: o mesmo `SEM_SISTEMA` de fundo (garantia do tesouro
   sem mecânica).
4. **Se o SendMessage ao `ac42ef518e92ae292` falhar depois do `/clear`**, chame um `jogador-cego` novo
   (Opus) com uma mensagem que traga, na ordem, só o que o jogador viu e disse (a proposta da sessão zero,
   as respostas dele e as narrações do transcript, sem as linhas de bastidores), e anote a troca no
   transcript (o auditor confere).
5. **Ritmo** (pedido do autor): a audiência ainda tem o ferreiro, a moenda, o pasto e o cônego Theodric
   (carta lacrada da Igreja dentro do livro de Hilda). Feche isso em 1–2 turnos compostos e leve o rei ao
   conselho da tarde (tesouro → banco e crédito, impostos, atração populacional). **Gatilho da fase 2
   (T09–T12): o PC anuncia a partida**; ofereça-o no menu a partir do conselho (o fio "Ruínas além do Mar de
   Ringus" e o desejo do rei de ir embora estão gravados). Fase 3: 8 fechamentos de estação pelo
   `rpg-world-tick`, um por estação (nunca 2 anos num turno), viagem ao Continente Demônio.
6. **Pendências do mundo na cópia:** `SCH0001` (dia 162020: a pessoa de Isolde entra na casa dos Blackboar);
   `SCH0002` (dia 162089: revisão do pedágio do Vau); promessas do rei (as pedras-padrão em Brennvald, no Vau
   e no moinho de Thal; voltar atrás em público no pedágio se a conta não fechar); relógio de Markien
   (1/8, a cada 14 dias); fios do tesouro e das casas antigas (a cada 30 dias). Contador do mundo vivo: a
   última iniciativa de NPC foi no T000008 (Theodric).
7. **A cada turno:** atrito no `atritos.jsonl`, turno no transcript (resposta, o que ele viu, uma linha de
   bastidores), uma linha ao autor no chat; no fim de cada fase, o transcript como arquivo e commit dos
   arquivos de dev. **No fim (T30 ou orçamento):** auditor como subagente novo com o prompt do §8,
   `relatorio.md` final (§7) e a lista priorizada para o autor (§9). Antes de dizer que terminou, confira
   que não há tarefa em segundo plano.

**Lições do GM nesta run** (não são atritos): o helper `character()` do driver não deriva o PV da VIT
(passe `hp=` = 10 + 2×mod(VIT)); NPC em `npc_decisions` só percebe eventos em que é ator ou testemunha;
heredoc no Bash come barras e quebrou uma vez: escreva narração e script com o Write.

## 4. O objetivo maior (o autor cobrou que não se esqueça)

**Mundo Pleno = ter sistema para tudo o que o jogador se dispuser a fazer.** A validação é o **jogador
cego**: subagente que vê só narração e menu (não lê código nem regras), **inovador**, com **conhecimento
da Terra** (banco quase perfeito, imprensa, sociedade por ações, saneamento, produção em série…),
**overpower** e às vezes **personagem de outra obra** traduzido para a gramática do mundo (ex.: rei tipo
Yhwach, de Bleach). Ele joga numa cópia isolada; o GM joga o protocolo completo e anota **atritos**; um
auditor lê depois e pega o que o GM não confessou.

- Atritos: `SEM_SISTEMA`, `SISTEMA_RASO`, `RECUSA_INDEVIDA`, `PASSOU_INDEVIDO`, `BUROCRACIA`,
  `INCOERÊNCIA`. Métrica: atritos por 10 turnos.
- Do "loop do Karpathy" fica: `programa.md` do autor (cenários fixos entre rodadas), orçamento fixo por
  episódio, avaliador que eu não edito, "fica ou volta" nas correções. Não fica: otimizar um número.
- Personas: rei tipo Yhwach; engenheiro reencarnado; munchkin caçador de exploit; rei que delega tudo e
  some; patriarca geracional. Os 5 itens da rodada 3 em `dev/proximo_goal.md` viram cenários jogados.
- Motores genéricos (desenhar a partir do que o piloto achar): o relógio que enche com a folga (já existe
  no treino) como base; **Projeto** (invenção, obra, pesquisa, técnica própria, empresa); **Organização**
  (banco, guilda, ordem, exército, escola, espiões, igreja — o Naruto RPG do autor tem
  `engine/organizacao.py`, as 5 qualidades do REIGN).
- Régua por âmbito no formato da Régua B do Naruto (`REFERENCIAS.md` §2): Kingmaker, Birthright, Reign
  (reino); Ars Magica (pesquisa); Pendragon (geração); Blades (projetos, facção); PF2 (feats).
- Toda importação de outro RPG passa por bench contra o SM com dados reais (memória "Importação de outro
  RPG só testada"). Lição do Naruto: não inflar atributo; o impacto vem da camada de escala.

## 5. Armadilhas deste ambiente

- `engine check`/`attack`/`train` (e o `cast --turn` da magia mista) gravam no `dice/log.jsonl` da
  campanha: teste pelo CLI só numa cópia (`dev/playtest/driver.py`, `sandbox(..., base=<scratchpad>)`).
  O `cast` sem `--turn` só calcula.
- `Path.write_text` no Windows grava CRLF: use o Edit ou `write_bytes`. `json.dump` reformata o arquivo
  de regra inteiro: insira blocos como texto. Heredoc transforma `\\n` em quebra real.
- Sessão em worktree recusa comando git encadeado, com `$TMP` ou com script `python3 - <<EOF`: comandos
  simples, o Edit, arquivos `.tmp-*` no worktree; lá o `test_skills_follow_the_open_standard` falha (sem o
  link `.claude/skills`), no `main` passa.
- `Universe.rank_index` começa em 1 (0 = ausente); `u.ranks` é lista de índice 0.
- A suíte leva ~4 min (252 s; a cópia dos testes pula `source/`): rode em segundo plano e espere a notificação.
- Saída com emoji no Bash: `PYTHONIOENCODING=utf-8`.

## 6. Referências lidas

- Sistema Mestre: §4, 4-B, 5-A, 6, 7, 12–20, 30, 30-A, 30-A-1, 30-A-2, 30-B, 30-C, 34–37, 39 (erro 28),
  XI-1, XI-4, XI-5, XI-5-A, XI-7.
- Naruto RPG do autor (`C:\Users\Daniel\OneDrive\Documentos\NARUTO RPG`): `rules/TESTES.md` §9, 32,
  32-4 a 32-6 (Estilo); `rules/PROGRESSAO.md` §34; cabeçalho do `engine/organizacao.py`;
  `REFERENCIAS.md` §2 e 4-B. **Não lidos:** `dev/DERIVACOES.md`, `dm/RECOMPENSA.md`.
