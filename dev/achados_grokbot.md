# Achados do Grok Bot (Demiurgo) — GM e auditor fora do Claude Code

> Diário de atritos do lado do GM quando o AgentApolo roda no Grok Bot.
> Constrói em cima de `dev/achados.md` (abertos), `dev/achados_feitos.md`
> (resolvidos) e `dev/playtest/rodada3/` (piloto j3, parado no T07 de 30):
> achado já registrado lá não se repete aqui, só se cita.
> Formato: data · campanha/turno · problema · sugestão (com arquivo).
> Branch: `mestre-grokbot`. Nada aqui é correção aplicada; o autor decide.
> **Convenção (Daniel, 2026-10-19):** arquivo preso a uma campanha mora em `campaigns/<id>/` (material do
> Mestre em `campaigns/<id>/gm/`: `turno_atual.md`, `research/`, `criacao/`). Em `dev/` fica só o que é do
> sistema e não depende de campanha; aqui, achado de campanha é só referência (turno, fato, caminho), sem lore.


## Abertos

### 2026-10-20 · dante_silverhawk T000104 — teste social contra um grupo sem ficha não tem caminho: `--vs _group_…` é REF e sem `--vs` é CHECK_UNASKED
- **Problema:** Persuasão do PC contra o conselho (três anciãos sem ficha, registrados como `_group_anciaos`). `--dc vs:elite_mortal` sozinho foi recusado (CHECK_UNASKED: "se alguém resiste, declare --vs <quem>"), e `--vs _group_anciaos` deu REF (alvo inexistente). A regra (checks.json#forms.rule) diz "grupo = a maior passiva" e permite `vs:<categoria>` para quem não tem ficha, mas o `--vs` exige uma entidade com ficha. Criei a ficha do ancião que fala pelo conselho (npc_anciao_velho, elite_mortal) só para destravar o teste.
- **Recomendação:** o `check` aceitar `--vs _group_<nome>` (o grupo de conhecimento existente) com `--dc vs:<categoria>`, ou aceitar a categoria no `--dc vs:` como oposição real quando o turno declara quem resiste (ex.: `--vs fora:<quem>`), sem obrigar a ficha.

### 2026-10-20 · dante_silverhawk T000102 (corrigido no T000103) — bênção no evento com o patrono só em witnesses passa calada e não conta
- **Problema:** gravei a bênção pequena sem pedido (`--extra '{"blessing": …}'`) num evento em que o patrono estava em `witnesses`, não em `actors`. O apply aceitou o evento, não avisou nada, e não atualizou `last_blessing_turn` (engine/apply.py `_check_mentions_and_content` só conta bênção de evento com o patrono em `actors`); o PATRON_STINGY seguiu acusando 9 turnos. Corrigi por meta.review (op em agent_state/npc_aden.json).
- **Recomendação:** evento com `blessing` sem o patrono em `actors` ser recusado (ou o montador pôr o patrono em `actors` sozinho), e a mensagem do PATRON_STINGY dizer que o patrono tem de ser ator do evento da bênção.

### 2026-10-20 · dante_silverhawk T000099/T000100 (corrigido no T000101) — GM inventou limites fora do cânone numa técnica herdada do cânone
- **Problema:** ao gastar o marco de espada numa técnica do Yhwach (Corte do Adeus: o corte em Yamamoto, Bleach cap. 510, TYBW ep. 6), o GM pôs travas que o cânone não tem ("um golpe por luta", "se não fecha a luta, o inimigo aprende o desenho") e uma vantagem com contra-jogo. O jogador recusou: não quer habilidade com ponto fraco inventado. Erro do GM, mas a regra também empurra: `advantage` exige `{when, counter}` (rules/swordsmanship.json#technique_mechanics.vocabulary.advantage; engine TECHNIQUE_MECHANICS), então toda técnica de vantagem nasce com contra-jogo; só os flags (`ignores_parry_below`, `ignores_school_ac`, `parries_spells`, `all_reactions`) e os números (`initiative`, `speed_band`, atributo) dispensam contra, e `limit` é opcional em tudo.
- **Recomendação:** técnica com fonte numa obra (herança, cânone) só leva limite tirado do cânone ou da regra, e o GM diz na ficha qual é qual (ex.: `limit_source: canon|regra`); limite que não vem de nenhum dos dois não entra. Pergunta para o Daniel: técnica do cânone deve ficar isenta do `counter` obrigatório da `advantage` (ex.: `counter: "canon:nenhum"`), ou a vantagem dela sempre traz contra-jogo e o cânone usa só os flags?

### 2026-10-20 · dante_silverhawk T000099 — `@f<n>` só se resolve em `truth.source`, não em `revelations[].found`
- **Problema:** criei um mistério novo no mesmo turno do fato que o abre: `truth.source "@f0"` virou F0066 no apply, mas `revelations[id=R1].found "@f1"` ficou gravado literalmente como "@f1" (o validate não acusou). Corrigi com um meta.review (T000100) apontando para F0067.
- **Recomendação:** o apply resolver `@f<n>`/`@<n>` em todo campo `found` do quadro (e recusar referência não resolvida em `found`), igual ao `truth.source`.

### 2026-10-20 · dante_silverhawk T000099 — QUEST_SCALE não vê o dado do PC dado em turnos anteriores da mesma quest
- **Problema:** a quest do bosque foi decidida pelo fogo santo de Dante com dado (T000092 mira, T000093 Intimidação); o fecho (captura do comprador) foi de Hugo e Mila com os dados deles. Ao marcar completed no turno da captura, o aviso pede dado do PC neste turno ou arte 2+ acima; gravei resolved_by "sem_resistencia", que não descreve bem o caso.
- **Recomendação:** o QUEST_SCALE contar as rolagens do PC em turnos que tocaram a quest (eventos/intent da quest), ou aceitar `resolved_by: "aliados"` quando quem fecha são NPCs com dado próprio no turno.

### 2026-10-20 · dante_silverhawk T000098 — quanto rastro um feitiço deixa depois de dias não tem regra
- **Problema:** Mestre Ivo (água santo) examinou a faixa queimada de um fogo santo dois dias depois. Nenhuma regra diz quanto resto de mana um feitiço deixa, quanto tempo dura, nem contra que CD se lê o rank de uma obra pelo tamanho. Decidi pela mesa: rastro se lê contra a ameaça do rank do feitiço que o deixou (santo → guilda A, CD 21, checks.json#threat_dc), Percepção para sentir o resto e Conhecimento (com o rank da disciplina do leitor) para ler o rank, sem desconto por dias; método coerente com o T000077 (Dante leu a lama de dias antes por escala). As duas falharam (19 e 17 vs 21).
- **Recomendação:** uma linha em magic.json (ex.: `trace`): o resto de mana de um feitiço dura N dias por rank (iniciante horas, santo dias, rei semanas…) e se lê com Percepção contra a ameaça do rank do feitiço, +2 na CD por dia passado; ler o rank pelo tamanho da obra é Conhecimento contra a mesma CD, e quem tem a disciplina do feitiço soma o rank.

### 2026-10-20 · dante_silverhawk T000098 — `engine train` não imprime linha 🎲 e o 🏋️ leva id
- **Problema:** o `train` grava a rolagem (r1: d20 = 20) mas só imprime 🏋️/⚙️/🎯; a auditoria (ROLLS) pede uma linha 🎲 com o total, e o 🏋️ traz o id do ator (`pc_dante`) fora das linhas isentas de NO_IDS. Escrevi a linha 🎲 à mão a partir do registro e tirei o id do 🏋️.
- **Recomendação:** o `train` imprimir uma linha 🎲 por semana no formato do `check` (`🎲 treino espada 1d20+15 = [20]+15 = 35 vs CD 10 → …`) e o 🏋️ com o nome, não o id (ou isentar 🏋️ como ⚖️).

### 2026-10-20 · dante_silverhawk T000097 — TURN_LARGE pede dividir o turno composto que a própria regra manda fazer
- **Problema:** o jogador pediu montagem (PC muito acima das tarefas → turno composto, rpg-turn §4; 3–5 ações até decisão real) cobrindo dia 8 tarde → dia 10 manhã. O registro honesto (8 eventos, 19 `know` com testemunhas, 3 fatos, treino, iniciativas) deu 31 KB e o validate avisa TURN_LARGE (teto 16 KB) com "divida o turno composto em dois (cada decisão do jogador, um turno)". Mas não houve segunda decisão do jogador: dividir criaria um turno sem menu ou forçaria um menu artificial no meio da montagem. O peso vem dos pedaços de estado, não da narração (~9 KB).
- **Recomendação:** o teto do TURN_LARGE contar só narrative + resolution (ou subir o teto para turno composto / com `time.advance_minutes` acima de um dia), e a mensagem sugerir enxugar resumos de evento em vez de dividir quando só há uma decisão do jogador.

(nenhum)

## Resolvidos

- 2026-10-20 · dante_silverhawk T000086–T000096 · **10 resolvidos no main** (`23e17d6`; registro em `docs/research/grokbot_dante_t86_t93.md`). Decisões do Daniel, todas pela recomendação:
  - Sobrecarga: rank efetivo × escala (T000090) → a escala usa o rank da ficha; o rank efetivo (sobrecarga, canto, liberação) vale em custo, dano e potência, e só no choque de potência pura (feitiço contra barreira, aura, muro, armadura) sobe um degrau, no máximo até vantagem: `engine scale … --potencia <rank efetivo>`. O ⚙️ do cast já diz isso.
  - `mundo:`/`threat:` sem oponente (T000092) → a letra só dá o piso narrativo (2+ ranks acima), sem vantagem nem desvantagem de 1 rank; com `--vs`/`--vs-rank` há oponente e a escala é a de sempre.
  - Elemento declarado × mapear por efeito (T000089–T000091) → no lance, o elemento ou a escola que o jogador declara (também em outra língua: "Feuer" = fogo) vence; mapear por efeito é regra da criação. Nome ambíguo vira pergunta numa linha antes de aplicar. A entrada do poder herdado leva o efeito canônico com a fonte; o ✨ do cast com liberação diz qual poder herdado.
  - Contida visível (T000089) → contida passa por magia comum (aparência da disciplina que hospeda o poder); efeito que só a obra-fonte tem é inicial, com fama.
  - Redutor de custo da Herança → vale na disciplina inteira que hospeda o poder herdado.
  - Extras sem ficha (T000092/T000093) → `know _group_<nome> "…" --source witnessed --group "<quem>" --size N --where <loc>` (dados do grupo só no primeiro saber).
  - Manter efeito contínuo (T000092/T000093) → `magic.json#sustain`: grátis enquanto dura; lançar um segundo com o primeiro de pé pede CON CD 10 (falha: o primeiro cai); dano em quem mantém pede CON 10 + dano (falha: cai, sem devolver mana); poder passivo sempre ligado fica de fora.
  - Linha ⚖️ na auditoria (T000088) → conta como mecânica e vai na narração.
  - THREAD_STALE com quadro cheio (T000086) → pede avanço numa pergunta aberta ou passo rumo à verdade.
  - Mesma CD social, margens diferentes (T000093/T000096) → o ofício (social_category) também sobe a faixa da tarefa social da ficha, como na categoria; os feitos casuais do T012, T013, T025, T052, T060 e T096 ficam como estão, mas daqui em diante alguns rolam.
  - Ficha criada no turno (T000094/T000095) → o `check` já lê a ficha criada no turno proposto com `--turn T…` (o T000094 não precisava ser descartado).

- 2026-10-19 · dante_silverhawk T000069/T000074 · **Horas do tutor ao ensinar** → resolvido no main (`6b99ee4`; registro em `docs/research/grokbot_dante_t69_t74.md`): `progression.json#tutor.teaching_hours` — a aula soma na arte de quem ensina a taxa 1 com a própria forma ao lado ou luta com o aluno, 0,5 só corrigindo; reason `ensino:<aluno>`; o aluno conta inteiro. T000069 e T000074 ficam como estão (taxa 1).
- 2026-10-19 · dante_silverhawk T000051–T000067 · **5 resolvidos no main** (Dev: `b045fc2`; registro em `docs/research/grokbot_dante_t51_t67.md`):
  - Convocação em cena sem registro (T000051–T000054) → sem gatilho relativo novo: compromisso dito em cena vai por `schedule +0|+1 … --at <período> --actors <id> --agenda` (vence no período, fica devido até `--fulfills`, montagem no salto); uma linha no `rpg-turn`.
  - AGENCY falso dentro de fala e de menu (T000057, T000067) → `engine/narration.py` varre só a prosa do narrador, linha a linha (fala entre travessões/aspas e linha de menu fora).
  - «Pai» ambíguo no menu (T000057) → regra geral em `policies/narration.md` §6 item 4: título que serve a dois na cena vai pelo nome; sem código.
  - Errata de menu de turno selado (T000059) → decisão do autor: sem comando; o disco vale e a escolha do jogador vale pelo número.
  - Bênção devida do graca_livre (T000060) → decisão do Daniel: ele dá quando quiser; passado o limiar (`silence_warning_turns`), a cena em que ele aparece (agindo ou só presente) traz uma pequena passageira (dura no máximo a cena ou o dia, não vira item nem bônus guardado) ou o `apply` recusa (`engine/apply.py#_patron_owes`); adiar UMA vez com `set blessing_deferred "<motivo>"` (não zera a contagem); sem teto (teto e regra de variedade da minha proposta recusados).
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

- 2026-10-18 · dante_silverhawk · **Perguntas ao jogador em aberto (a)–(c)** → fechadas pelo jogador no turno meta T000005 (`meta.config`; fatos F0008–F0010).
- 2026-10-18 · dante_silverhawk T000004–T000006 · **Dono do pedágio ambíguo entre fato e facção** → resolvido pelo jogador no turno meta T000007 (F0014 esclarece F0001; a leitura de F0001 era a errada).
- 2026-10-18 · dante_silverhawk T000005/T000007 · **Checagem de cânone Auswählen × Usurpação** (pedida pelo jogador) → corrigida na ficha no turno meta T000007 (fato F0013). Fontes e detalhe: `campaigns/dante_silverhawk/gm/research/quincy_visual.md`. Achado de sistema que saiu dali: "Memória sem emenda" (resolvido, ver abaixo).

- 2026-10-18 · dante_silverhawk T000003–T000009 · **19 abertos** → resolvidos no main (Dev: `28b2b2a`, `facc401`; decisões em
  `docs/research/grokbot_dante_t3_t9.md`, registro em `dev/achados_feitos.md`). Aplicado na campanha no turno meta T000011:
  - CD social contra ficha = 10 + mod CAR (CON contra Enganação) + treino do ofício (`social_category`); rank de arte não
    conta. Ivo ganhou `social_category: profissional` (CD social 13); Edric elite_mortal (16).
  - Tom grosseiro: fica (tom vai à reação do NPC; linha em `gm/dice_and_oracle.md`).
  - Fala do PC no menu: regra em `policies/narration.md` (fala escrita, ao pé da letra; só intenção = frase mínima).
  - Suprema travada: `traits[].locked_until` → Usurpação com `locked_until: marco:medio` (a nota da trava foi para `source`).
  - Montador: peças `rumor`, `schedule` (`--agenda`), `thread`; "estado editado à mão" não aconteceu (foi `op append`).
  - Nomes: `aliases` de facção (`fac_casa_goldhart: ["os Cervos"]`), `profile.aliases` (`pc_dante: ["Dan"]`), "Vossa".
  - `NO_IDS` na ⚙️ entre crases: passa. Cabeçalho: o engine monta a linha 🧭.
  - Memória sem emenda: `memory.amend` → M0003 esclarecida (nota do T000011).
  - `agent_state.plan` objeto `{goal, steps, current_step}`; prazo do decreto = SCH0004 (`agenda`).
  - Revisão de vínculo "fica": linha em `history` com `change: 0`. Iniciativa do T000008: só registro.
- 2026-10-18 · dante_silverhawk T000010 · **6 abertos** → resolvidos no main (Dev: `63764a6`, `46ac3aa`;
  `docs/research/grokbot_dante_t10.md`):
  1. Iniciativa com hora (`next_initiative.at`) → Leon `{"day": 162001, "at": "manhã"}` no T000011; e SCH0005 com `agenda`.
  2–3. Bênção oferecida sem estado e oferta × Olhos do Pai: fechados sem regra (decisão do autor): a pequena é passageira, se o
     jogador ignora, cai; só a grande e a de marco viram traço. E000014 fica.
  4. Rumor em duas camadas → `rumor --since`: R0002 (vago, sem `--about pc_dante`, `--since -1440`) chegou a Vila Alva,
     Wishiru, Asura e continente no mesmo apply; R0001 na origem agora diz "espalhou-se".
  5–6. Revelação por ação e Leon filho de Greta: registro, fechados.
- 2026-10-18 · dante_silverhawk T000014 · **Feitiço com nome do jogador sem entrada na ficha** ("Kirchenlied: Extra Healing"). Fechado sem regra (decisão do autor, 18/10): o mundo não tem banco de feitiços, como em Mushoku Tensei; o nome é livre, feito pela imaginação, e a resolução pelo poder registrado mais próximo está correta. Só vai para a ficha o feitiço que fica, independente da cena. Esclarecimento do autor: técnicas Quincy (forma fixa) ficam na ficha; magia comum é limitada pelo rank (Cura Santo = teto do que ele manipula), e o nome/canto dito em cena é estética com consequência: um Kirchenlied cantado em Millis pode fazer a Igreja vê-lo como santo (fio lento de Millis).
- 2026-10-18 · dante_silverhawk T000011–T000013 · **Itens resolvidos** (Dev: `85d2bc9`, `0cbf43f`; `docs/research/grokbot_dante_t11_t13.md`):
  - `memory.amend --append '{…}'` passa; `op remove <alvo> <caminho>` sem `--match` tira a chave de campo que não é lista.
  - Rumor antigo: `--since "-4 anos"` e `schedule "+2 estações"` (o calendário converte; ano de 360 dias).
  - CD social × faixa (T000012 e T000013): FICA (decisão do autor). O CAR 24 do Dante passar sem dado pela elite mortal é
    efeito colateral aceito; seguir o engine.
  - `TURN_LARGE` não conta o `player_input`.
  - Fala longa em batidas: regra geral em `policies/narration.md` §1.
  - Cabeçalho (T000012, T000013): abre todo turno e mostra o fim do turno (onde e quando o PC decide); o `narration_dna` muda
    formato e repetição; "repete só quando muda" vale; o 📅 entra no formato do DNA (decidido no DNA da mesa em S0003).
  - Improvisos gravados como fato e Persuasão × Intimidação: só registro.
- 2026-10-19 · dante_silverhawk T000018–T000020 · **9 resolvidos** (Dev: `70a4833`; registro `5b89b44`; `docs/research/grokbot_dante_t18_t20.md`):
  - Raio do som: regra geral em `origins.json#heritage.sound` (quem está na área ouve, volume pela escala, quem ouviu é testemunha).
  - Renome por público + trava: `social.json#fame.gain` (o +3 em Vila Alva cabe em "poucos").
  - `ORACLE_IS_CHECK` fica: perguntar sem o verbo ("há criados no pátio?").
  - Linha 🔮 na auditoria (T000014 e T000020 aparecem; só registro, sem retcon); `ROLL_UNATTACHED` sem `--turn`; aviso de
    canto fora do pleno; sintaxe do `--extra` blessing no `PATRON_STINGY`; valores válidos no `know`; nomes fora do
    `SUMMARY_MAY_LEAK`.
- 2026-10-19 · dante_silverhawk T000014–T000017 · **5 resolvidos** (Dev: `f516fa6`; registro `c4566e4`; `docs/research/grokbot_dante_t14_t17.md`):
  cura sem dano no `cast`; recuperação no turno do descanso (marca); turno grande avisa antes de rolar; reflexões por append;
  o review lista os ganchos dos fios tocados.
- 2026-10-19 · dante_silverhawk T000021–T000022 · **4 resolvidos** (Dev: `ce3afd1`; registro `66388d1`; `docs/research/grokbot_dante_t21_t22.md`):
  linha de dado no ponto em que acontece vira regra geral (`policies/narration.md` §6; a auditoria confere o menu fora de
  bloco de código, não a posição); `AC_DERIVED` recusa ficha nova acima do teto; pedaço entre aspas no `turn add`; `meta.*`
  e `creation.*` fora do contador do mundo vivo, e o aviso nomeia o NPC que decidiu sem a marca.
- 2026-10-19 · dante_silverhawk T000023–T000025 · **6 resolvidos** (Dev: `aac59d9`, `d568f02`; registro `48df97f`, `9b2269e`):
  - 🔮 leva o d100 (`policies/narration.md` §6 item 2; o DNA aponta para lá).
  - Turno que emenda no seguinte vai com `menu: null` (não gravar menu que o jogador não viu).
  - Salto pedido: o PC fica onde estava.
  - `SUMMARY_MAY_LEAK` do T000023: a dedução repetia o que Leon viu; o visto vem pelo evento, a dedução grava só a conclusão.
  - `check --vs <id>` sem `--dc` nem `--disputa` vale `--dc vs:<id>`.
  - Intimidação de corte: configuração de mesa; decidi como GM somar `intimidacao` a "governo e corte" (meta.config T000027).

- 2026-10-19 · dante_silverhawk T000027–T000043 · **Todos os abertos resolvidos no main** (Dev: `d568f02`, `2e92666`, `c9459ae`, `855a8ad`, `6d74b0f`; registro em `dev/achados_feitos.md`). Decisões do autor:
  - turno vazio aplicado (T000027, T000038) → `TURN_EMPTY` (relevante sem pedaço, resolução, narração, memória nem tempo; quase sempre lote recusado e código 1 perdido num pipe).
  - `set config` raso → mescla fundo (JSON Merge Patch; `null` apaga).
  - `--uses` com o `know` do próprio lote → `--uses @k<n>` (o n-ésimo `know` do lote); vale também para a fonte de quem só testemunhou.
  - som dos poderes sempre coro e sino → `origins.json#heritage.sound.variety` (o tipo e a escala mudam o som; a paleta concreta fica na DNA da mesa).
  - ofício social: quem age soma o próprio treino (`profile.social_category`), dos dois lados (`2e92666`); PC sem categoria = comum até o sim do jogador (Dante: `elite_mortal` desde T000030).
  - agendado lembrado antes da cena / marcado `done` cedo / SCH órfão → o agendado vencido chega à cena e fica aberto até o evento ou a decisão de NPC que o joga levar `--fulfills SCH…` (`done`, `fulfilled_by`).
  - Aden narrado com mãos e olhos abertos → `profile.fixed` (lista curta do que a narração nunca contradiz; o `turn new` e o recap mostram numa linha 📌 para quem está em cena e para o patrono).
  - barreira antes da esquiva / `attack` com a barreira antes de escala, dado e reação → ordem: escala → acerto → reação → barreira só no golpe que pousa (`855a8ad`).
  - limiar de escala → atacante exatamente 2 ranks abaixo rola com desvantagem; 3+ abaixo não chega, sem dado — **só no ataque**; testes e disputas seguem a desvantagem da escala (`6d74b0f`). Minha nota (a) respondida assim.
  - 20 natural → **sem reação** (regra atual mantida; minha nota (c) recusada). O T000043 fica como exceção da regra provisória (vão de 3 ranks; o autor manteve o resultado).
  - SUMMARY_MAY_LEAK com resumo só visível, lugar para material de campanha (`campaigns/<id>/gm/`), jargão de regra na prosa, Blut Vene visível em repouso, ORACLE_IS_CHOICE: registro/convenção, sem código novo além do já citado.
  - **Só registro (sem regra nova):** «bênção aceita» em turno posterior (evento + `schedule`/`--fulfills` bastam) e «Blut Vene dormindo × O Sono do Pai» (a ficha decide: a maldição desliga a barreira dormindo).
- 2026-10-19 · dante_silverhawk T000048–T000052 · **2 resolvidos no main** (Dev: `7eaaf79`; registro `4bde8f1`; `docs/research/grokbot_dante_t48_t52.md`): fala do PC que volta depois da reação de outro leva quem fala (`policies/narration.md`, checagem `SPEAKER` em `engine/narration.py`); SUMMARY_MAY_LEAK só quando o summary carrega pensamento narrado, não por dedução privada do turno (`engine/apply.py`).
