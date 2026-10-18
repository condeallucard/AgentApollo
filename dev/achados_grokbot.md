# Achados do Grok Bot (Demiurgo) — GM e auditor fora do Claude Code

> Diário de atritos do lado do GM quando o AgentApolo roda no Grok Bot.
> Constrói em cima de `dev/achados.md` (abertos), `dev/achados_feitos.md`
> (resolvidos) e `dev/playtest/rodada3/` (piloto j3, parado no T07 de 30):
> achado já registrado lá não se repete aqui, só se cita.
> Formato: data · campanha/turno · problema · sugestão (com arquivo).
> Branch: `mestre-grokbot`. Nada aqui é correção aplicada; o autor decide.

## Resolvidos

- 2026-10-17 · `RETOMAR.md` global → resolvido no main (eb29a0a): um cursor por mesa em `campaigns/<id>/RETOMAR.md`.
- 2026-10-17 · sessão zero → resolvidos no main (e45b6e1); decisões e o que ficou de fora em
  `docs/research/grokbot_sessao0.md`:
  - lacunas 1–21 (âncora `heranca` num traço, `mana_absorb` com teto de um descanso leve por dia, dom
    emprestado com `stats.mana.reserved`, piso por dial, `bonus_touki_pv` removido, filhos sem Herança,
    teleporte com contorno, maldição escolhida pode desligar a barreira, vínculo declarado até 4, `canon search`);
  - criação passo a passo (o pedido do jogador libera, em blocos de 2–3 decisões);
  - nome repetido entre campanhas (fechado sem código: as campanhas são mundos separados);
  - críticas a–e: (a) fica para medir (caminho quente real ≈ 41 KB; 176 KB é o total), (b) montador de turno
    na branch `montador-de-turno`, (c) fechado sem código (§16 tem 1,3 KB), (d) pool fica como último recurso,
    (e) teste `test_each_rule_has_one_source`.
- 2026-10-17 · sessão zero (revisão do build) · **13 lacunas novas (22–34)** → resolvido no main (`d13262e`): escola
  própria com teto do catálogo (`SCHOOL_MECHANICS`), arma no inventário ou conjurada (`WEAPON_NOT_CARRIED`), `parry_with`,
  `ac_max` que não soma, patrono visto só pelo PC (`PATRON_HIDDEN`, `PATRON_REVEAL`), `traits[].stage` (`BLESSING_STAGE`),
  PV da barreira pela tabela; o dano da Blut Arterie fica (paridade golpe Rei = feitiço Rei). Mantidas as decisões:
  **33** (decisão do autor, 2026-10-18): visão não soma; `ac_max` vale o maior entre traços, o `ac` comum continua somando.
  **29** (decisão do jogador, 2026-10-18): o Aden é visível só para o PC e aparece a outra pessoa só quando o jogador pedir
  (virou `revealed_to`). Detalhe em `dev/achados_feitos.md`.
- 2026-10-18 · dante_silverhawk T000001 · **Turno aplicado pode ser sobrescrito** → resolvido no main (`5151395`): selo
  sha256 no registro + `TURN_TAMPERED` no `validate` e no `apply` idempotente; sem trava por campanha (uma mesa tem um GM
  por vez); registro reconstruído se regulariza com `turn reseal <c> <T> --reason`. Detalhe em `dev/achados_feitos.md`.
- 2026-10-18 · dante_silverhawk T000001 · **Turno de criação com 106 KB** e lacunas **C1–C4 e 1–12** da criação → resolvido
  no main (`46a4921`): `TURN_LARGE` (16 KB), criação em três etapas pelo montador, `via: "fora:<quem>"`, honoríficos e
  `aliases` de traço, `truth.source: "@f<n>"`, `happened` no feito de antes, `HERITAGE_FAME`, `barrier_off_when` + condição
  `dormindo`, `cast --power`; sem código: 2, 9, 10, C4. Detalhe em `dev/achados_feitos.md`.

- 2026-10-18 · dante_silverhawk · **Perguntas ao jogador em aberto (a)–(c)** → fechadas no turno meta T000005 (`meta.config`):
  (a) Água/Desintoxicação Santo aceitas (fato F0008); (b) fama pelo rumor R0001 (fonte, F0010) (fofoca de cozinha das três testemunhas):
  Vila Alva renome 15 / reputação 60, epíteto do mundo "o da estrela azul"; Wishiru renome 5; (c) Usurpação como 4ª Suprema,
  travada até marco médio (F0009; ver Abertos, "Suprema travada sem campo").

- 2026-10-18 · dante_silverhawk T000004–T000006 · **De quem é o pedágio?** → resolvido pelo jogador no turno meta T000007:
  a ponte da estrada do Sul e o pedágio são dos Goldhart (fato F0014, esclarece F0001); pelo acordo, as carroças de Vila
  Alva passam sem pagar e os Goldhart pagam as dívidas Silverhawk em prata pelo nome velho. A fala de Clara no T000004 e
  `fac_casa_goldhart.resources` estavam certas; a leitura de F0001 ("pedágio dos Silverhawk") era a errada.
- 2026-10-18 · dante_silverhawk T000005/T000007 · **Checagem de cânone Auswählen × Usurpação** (pedida pelo jogador) →
  corrigido no turno meta T000007. Fontes: https://bleach.fandom.com/wiki/Auswählen e https://bleach.fandom.com/wiki/Yhwach
  (Soul Distribution Power, Sankt Altar "Altar da Usurpação", Medallion, Consumption). Resultado: o Sankt Altar é o nome
  certo do roubo de poder de inimigos (Ichibē, Bankai de Yamamoto pelo medalhão); o Auswählen retoma o poder dos próprios
  Quincy que carregam o sangue/fragmento dele, com ou sem Schrift (Masaki, Kanae, depois os Sternritter), e mata os fracos.
  Nuance: no cânone o Auswählen também atingiu quem não recebeu nada dele (Gerard, Mimihagi), e a absorção do Rei das
  Almas é "Consumption", não Sankt Altar. Ficha: `Auswählen.effect` = retomar dos seus; `Sankt Altar.effect` com nota de
  cânone; traço `usurpacao` só contra inimigos e nunca sobre quem carrega Letra ou fragmento dele. A ferida M0003 vale
  para o Auswählen; o ciclo dar/receber de volta (consentimento ou morte do portador)/tomar só de inimigos foi para o fato
  F0013, porque o texto de uma memória não pode ser emendado (ver Abertos, "Memória sem emenda").

## Abertos

> **Daniel fará as atualizações em 19/10; continuar anotando.**

- 2026-10-18 · dante_silverhawk T000004 (auditoria pedida pelo jogador) · **CD 17 de Intimidação contra Ivo: correta pela
  regra atual, não inflada.** Ivo é mago de Água Santo (ficha `npc_ivo`, `abilities.disciplines.agua: santo`, sem
  `social_category`). Perícia social contra ficha usa a NATUREZA, nunca o atributo (`rules/checks.json:72`
  `forms.social_from_nature`; SM §35, `source/MUSHOKU_TENSEI_SISTEMA_MESTRE_v7.md:2599-2600`); rank de arte Santo →
  `santo_mente_treinada` (`checks.json:73` `forms.rank_category`); a linha é "Praticante Santo+ / mente treinada contra
  manipulação" 16–18 (`checks.json:90`; SM `:2609`) e a categoria vale o meio da faixa (`checks.json:70` `forms.rule`;
  tabela pronta em `gm/dice_and_oracle.md:36`: santo_mente_treinada 17). Decisão do autor que fixa o caso:
  `88334ff:dev/plano_cd_quem_resiste.md` §6 item 5 ("Gerhardt e Lorenz (Santo) no social: 17, sem compensação"). Pela
  passiva de atributo (Vontade = 10 + mod CAR 12 = 11) daria 11, mas essa leitura é justamente a recusada pelo
  `social_from_nature` (`engine/checks.py:183-192`). Escala por atributo: CAR 24 (faixa 3) vs tarefa santo (faixa 3) = gap
  0 → rola (`rules/attributes.json:55,57`). O que dá para discutir: (1) a linha do SM fala em "mente treinada contra
  manipulação"; o engine põe ali QUALQUER Santo de qualquer arte, então um mago de Água Santo resiste a uma frase como um
  inquisidor; (2) a fala foi um pedido firme sem etiqueta ("pedido respeitoso não é Intimidação", `gm/dice_and_oracle.md:111`):
  o teste coube porque havia resistência real (`--vs`), mas a perícia poderia ter sido Persuasão (mesma CD). Resultado não
  muda (22 vs 17 e vs 11: sucesso nos dois). Sugestão: se o autor quiser, `rank_category` só para artes de mente/alma ou com
  `social_category` explícita no NPC mago (ex.: Ivo = profissional/elite), e uma linha em `gm/dice_and_oracle.md` explicando
  que Santo de qualquer arte resiste a 17 no social. Daqui em diante uso `--dc vs:<id>` (T000006: Clara, elite_mortal 15).
- 2026-10-18 · dante_silverhawk T000004/T000006 · **Regra nova do jogador: opção de menu que implica fala do PC traz a fala
  escrita** (ex.: "3. Responder a Hugo: — Obrigado, irmão."), para nada ficar vago e o mestre nunca pôr palavras na boca do PC.
  Incidente: no T000004 a opção era "responder com a calma de quem já reinou", sem texto; o mestre escreveu "— Obrigado,
  irmão." (ver o achado "Fala do PC sem palavras declaradas" abaixo). Aplicado no menu do T000006. Sugestão: escrever em
  `universes/mushoku_tensei/policies/narration.md` §6 item 4 (menu, ~l.175) e repetir em §1 (agência): "opção com fala do
  PC traz a fala exata em travessão; escolhida, ela vai ao pé da letra"; espelhar no `narration_dna` e, se quiser checagem,
  um aviso no `engine narration` para opção com verbo de fala (responder, dizer, perguntar) sem "—".
- 2026-10-18 · dante_silverhawk T000005 · **Suprema travada sem campo no esquema.** Usurpação (4ª Suprema, pelo Sankt Altar)
  foi aprovada com destrave a critério do mestre; escolhi a regra padrão da Herança (marco médio,
  `origins.json#origins.heritage.release_stages.inicial.unlock_milestones`). Não há estágio "travado" (`RELEASE_STAGES` =
  contida/inicial/total, `engine/sm_rules.py:19`) e pôr o poder em `abilities.heritage` como `contida` o deixaria usável no
  `cast`. Gravei só o traço (`kind: supreme`, `stage: null`, campo livre `locked: {until: "marco:medio", note}`) e
  `config.supreme_gifts` com 4; o poder entra em `abilities.heritage` no destrave, com reason `marco:medio:<feito>`. O engine
  ignora `locked` (e acusa `UNUSED_TRAIT`). Sugestão: campo oficial `traits[].locked_until: "marco:<tier>"`, lido pelo
  `cast`/`check --tecnica` (recusa enquanto travado) e pulado no `UNUSED_TRAIT`. Nota de ficção (tensão com M0003) resolvida no
  T000007 (ver Resolvidos, "Checagem de cânone"). Continua aberto só o campo `locked`, que segue fora do esquema.
- 2026-10-18 · dante_silverhawk T000005 · **Rumor sem peça no montador.** A fama foi recusada (`FAME_UNSOURCED`) até eu pôr o
  rumor com `set rumors --from arquivo.json` (funciona, mas não está no `--help` nem na tabela de `engine/README.md`). O apelido
  do mundo foi para `world/fame.json#regions.<loc>.epithets` (o `as` do rumor é só para nome do PC na ficha). Sugestão: peça
  `rumor <statement> --origin <loc> --about … --event E… [--accurate]` no `turn add`.
- 2026-10-18 · dante_silverhawk T000006 · **`NAME_UNREGISTERED` em "Cervos"**: o apelido de corte está na facção
  (`fac_casa_goldhart.heraldry.court_nickname: "os Cervos"`), mas `engine/narration.py:name_vocab` só lê `name` da facção.
  Troquei por "nós". Sugestão: ler `heraldry.court_nickname` e um `aliases` de facção no vocabulário.
- 2026-10-18 · dante_silverhawk T000006 · **`engine narration` acusa `NO_IDS` na linha ⚙️ em code span.** O formato pedido pelo
  jogador põe 🎲/⚙️ entre crases; o T000004 (sem crases) deu 100%, o T000006 (com crases) 90% pela procedência do engine
  (`npc_clara`, `.json`). Sugestão: o auditor reconhecer a linha ⚙️ também dentro de `` ` ``.
- 2026-10-18 · dante_silverhawk T000006 · **Tom grosseiro e o teste social.** Nenhuma regra diz o que a grosseria faz num
  teste social. Decidi: a perícia segue o verbo da intenção (devolver a pergunta, exigir o que ele ganha = Persuasão), a CD
  segue a natureza (Clara elite_mortal 15) e o tom não mexe em CD nem em vantagem; o custo vai para o papel NPC (a frase
  tocou a ferida dela, "ser parte de um acordo": atitude neutral → cold, vínculo fica 0, `rules/social.json#bond_rules`,
  regressão narrada com aviso). Sugestão: uma linha em `gm/dice_and_oracle.md` ("Quem resiste?") dizendo isso.
- 2026-10-18 · dante_silverhawk T000006 · **Cabeçalho repetido.** O `narration_dna` manda repetir o cabeçalho só quando o lugar
  ou o período mudam; o pedido desta sessão foi abrir com ele. Repeti a mesma linha. Sugestão: dizer no `narration_dna` (ou em
  `policies/narration.md`) se o cabeçalho é por mensagem ou por cena.

- 2026-10-18 · dante_silverhawk T000007 · **Memória sem emenda.** M0003 ("nunca mais toma sem consentimento") ficou ambígua
  depois da correção de cânone, e não há operação para emendar ou anotar o texto de uma memória do PC. Esclareci com um fato
  (F0013) que aponta para ela. Sugestão: peça `memory amend M… --note` (histórico preservado), ou um campo `clarified_by: F…`.
- 2026-10-18 · dante_silverhawk T000008 · **`NAME_UNREGISTERED` em "Dan".** O `narration_dna` dá à voz de Isolde o apelido
  "Dan", mas o vocabulário de nomes não lê apelidos de família e o aviso disparou; troquei por "filho". Sugestão: um campo
  `aliases` (ou `nicknames` com quem usa) na ficha do personagem, lido por `name_vocab`.
- 2026-10-18 · dante_silverhawk T000008 · **`agent_state.plan` livre.** O plano escondido de Edric (levar Dante a Wishiru e
  decidir lá entre genro e herdeiro, F0002) foi gravado como texto solto; nada liga o plano à data do decreto nem a avisa.
  O prazo do decreto ("antes do fim da primavera", F0015) também não virou agendamento (SCH não usado: não achei peça no
  montador). Sugestão: peça `schedule <dia> <o quê> --npc` no `turn add`, e `plan` com `{goal, steps, due}`.
- 2026-10-18 · dante_silverhawk T000008 · **Iniciativa do mundo vivo e testes.** Cena sem rolagem (nem 🎲 nem ⚙️): o
  reconhecimento sincero a Clara não é tentativa de persuadir, e o pedido de desculpas com alfinetada não tem objetivo
  resistido; as reações foram decisões de NPC. A iniciativa de Edric (a cada 3 turnos de cena) caiu aqui e virou o decreto
  e a convocação ao gabinete; o plano ficou escondido. Clara fria → neutra por decisão dela (resposta sincera diante da
  mesa), com histórico. Sugestão: nenhuma; só registro de que a regra "sem pedido resistido, sem teste" fechou bem.
- 2026-10-18 · dante_silverhawk T000009 (fechar) · **Revisão de vínculo só lista.** O `session review` pediu revisão de 10 NPCs;
  decidi que nenhum se move (uma noite só) e registrei isso no `resolution` do turno de reflexões, mas o review continua a
  listar os mesmos NPCs, porque só conta mudança de `bond`. Sugestão: aceitar uma decisão "fica" (ex.: `npc … --bond-review
  stay --why`) para o review dar a sessão por revista. Também: `PATRON_STINGY` (Aden 9 turnos sem bênção) anotado no
  RETOMAR da campanha para a próxima cena 6+. Auditoria da sessão: 98 % (falha única: NO_IDS do T000006).

- 2026-10-18 · dante_silverhawk S0002 abertura · **`main` sem mudança de regra/engine.** O merge de `origin/main` (`e4cfac9`)
  trouxe só `dev/RETOMAR.md` e `dev/session-handoff.md` (item 19, leitura destes achados). Nada a adaptar; nenhuma quebra.
- 2026-10-18 · dante_silverhawk T000010 · **Iniciativa por dia inteiro.** Leon marcou a conversa "depois do desjejum"; gravei
  `next_initiative.day` 162001, e o salto até a meia-noite (00:15 do dia 162001) já a fez vencer (`▶ pendente: Iniciativa
  vencida: npc_leon`), horas antes do encontro. Deixei pendente para a cena da biblioteca. Sugestão: `next_initiative` aceitar
  `minute` (ou `at: "manha"`), ou o tick só acusar vencida a partir do período do dia marcado.
- 2026-10-18 · dante_silverhawk T000010 · **Bênção oferecida sem estado de "oferta pendente".** O `PATRON_STINGY` pedia oferta
  sem pedido; gravei o evento com `blessing: {size: pequena, what: …}` e Aden em `actors` (zera o aviso, `last_blessing_turn`).
  Mas não há campo para "oferecida, aguardando resposta" nem para recusa: se o jogador ignorar a opção do menu, nada registra
  que a oferta caiu. Sugestão: `blessing.status: oferecida|aceita|recusada` e o `recap` mostrar a oferta em aberto.
- 2026-10-18 · dante_silverhawk T000010 · **Olhos do Pai I × bênção pequena de informação.** A bênção I já dá "uma verdade da
  mana por cena"; a oferta sem pedido também tinha de ser pequena e quase sempre é informação. Separei: a verdade da cena (o
  peito de Edric vaza) saiu pelo Olhos do Pai; a oferta foi outra informação, que pede ação dele (seguir a mensagem com mana de
  Ivo). Sugestão: dizer em `gm/patron.md` que a oferta sem pedido não pode ser o mesmo uso de uma bênção já concedida.
- 2026-10-18 · dante_silverhawk T000010 · **Rumor em duas camadas.** O fio "A estrela azul na estrada" e K0025 dizem que em
  Wishiru já se fala de uma luz azul (rumor vago, antigo); R0001 (com o nome de Dante) só chega a Wishiru no dia 162030, e o
  apply avisou `rumor R0001 chegou a loc_vila_alva` (origem = destino, um dia depois). Edric falou na versão vaga. Sugestão: o
  rumor de origem nascer já entregue na região de origem, e o vago antigo ganhar registro próprio em `world/rumors.json`.
- 2026-10-18 · dante_silverhawk T000010 · **Revelação por ação em vez de teste.** Edric "esconde a tosse de todos" (F0003). No
  gabinete, decidi pelo papel NPC (`wants`: escolher herdeiro antes que o corpo escolha) que ele não esconde do filho que chamou;
  sem teste de percepção (se houvesse, AGI 25 com Vislumbre contra tarefa de gente comum = 2+ faixas, casual,
  `attributes.json#task_bands`). Guardou o plano (genro ou herdeiro, F0002), só disse "o papel diz genro, o resto é comigo".
  Improviso menor sem fato: os motivos da dívida (três invernos ruins, telhado da capela, homens da estrada). Sugestão:
  nenhuma; registro.
- 2026-10-18 · dante_silverhawk T000010 · **Leon filho de Greta: conferido.** `npc_greta.background`: "mãe de Hugo e Leon";
  `npc_leon.background`: "segundo filho legítimo". Consistente com o que Daniel disse.

- 2026-10-18 · dante_silverhawk T000003–T000004 · **Montador (`turn add`) em uso real**: T000003 (meta.config) saiu em
  1 chamada, 2,5 KB; T000004 (cena) em 2 chamadas (27 + 2 pedaços), 12,3 KB de conteúdo do mestre (15,5 KB no arquivo
  aplicado), abaixo do `TURN_LARGE`. A sessão toda usou ~17 comandos do engine. O dry-run a cada lote achou dois avisos
  antes do apply. Sugestão: nenhuma no fluxo; só documentar `set events[N].public_summary` (funciona, mas não aparece
  no `--help` de `turn add`).
- 2026-10-18 · dante_silverhawk T000004 · **`NAME_UNREGISTERED` em "Vossa" (Vossa Senhoria)**: o honorífico de corte
  não está na lista de honoríficos, e o aviso só some trocando por "meu senhor". Sugestão: incluir "Vossa
  Senhoria/Excelência/Majestade/Alteza" (e "Vossa" sozinho no começo de frase) em `honorifics`.
- 2026-10-18 · dante_silverhawk T000004 · **Fala do PC sem palavras declaradas ("responder com a calma de quem já
  reinou")**: a política §1 manda a fala declarada ir em discurso direto, mas não diz o que fazer quando há intenção
  de fala sem texto. Improvisei o mínimo, "— Obrigado, irmão.", sem compromisso novo e no tom pedido. Sugestão: escrever
  na §1 que, com intenção sem palavras, o mestre põe UMA frase mínima que não acrescenta compromisso, fato ou emoção não
  declarada (ou narra o gesto sem fala) e marca isso no `resolution`.
- 2026-10-18 · dante_silverhawk T000004 · **Regra de cabeçalho ausente**: nenhuma política define o cabeçalho de cena
  (Klein usa emoji). Usei uma linha em itálico sem emoji (lugar · data · hora), registrada no `narration_dna`. Sugestão:
  pôr o formato padrão em `policies/narration.md` e aceitar a variante por campanha via `narration_dna`.
- 2026-10-18 · dante_silverhawk T000004 · **Fio de fundo "Um milagre que não é de Milis"**: criado por `op append
  threads.json` (relógio de 10 segmentos, 90 dias) porque não há peça `thread` no montador. Sugestão: uma peça `thread`
  no `turn add` com `--clock N --cadence D`.
- 2026-10-18 · dante_silverhawk T000004 · **Estado editado à mão por falta de peça no montador.** Sem peça
  `thread` no `turn add`, o fio lento da Igreja de Millis foi acrescentado direto em `threads.json`, contra o
  AGENTS §7 ("nunca edite JSON de estado à mão"). O `validate` passou, mas o fio não tem evento no ledger.
  Sugestão: peça `thread` (criar/avançar) no `turn add`, e o `validate` acusar fio sem evento de origem.
