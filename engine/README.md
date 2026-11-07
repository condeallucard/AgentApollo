# engine/ — o motor do RPG (Python, biblioteca padrão)

O engine **guarda a verdade do jogo**: valida, aplica, rola, calcula e avança
relógios. Ele **não** interpreta intenção, não decide motivo de NPC e não
narra; isso é do agente de terminal ("guardrails, not a second game
engine", como diz o RePoG). É o escritor padrão do estado: com Python
disponível, o agente nunca edita JSON de estado à mão.

```bash
python3 -m engine --help
python3 -m engine <comando> --json     # envelope {"ok","errors","warnings","data"}
```

Requisitos: Python 3.10+. Nenhuma dependência externa.

## Módulos

| Módulo | Responsabilidade |
|---|---|
| `cli.py` | comandos e envelope JSON |
| `paths.py` | raiz do workspace, lida **na chamada** (`RPG_ROOT` isola testes) |
| `jsonio.py` | leitura e escrita atômica (tmp + rename) |
| `universe.py` | manifesto, regras (`rules/*.json`) e cânone do universo |
| `campaign.py` | campanha com camada de staging (tudo ou nada; `campaign.json` por último) |
| `ops.py` | operações `set`, `inc`, `merge`, `append`, `remove`, `create` com caminhos `a.b[id=x].c` |
| `permissions.py` | permissão por papel (`agents/permissions.json`) |
| `apply.py` | núcleo da aplicação atômica de um turno: identidade, ordem dos passos, operações, invariantes por arquivo, tempo e tick, cena, selo e commit; as checagens moram em `apply_*` por área |
| `apply_base.py` | ajudantes comuns da aplicação (cena padrão, `reason`, valor em staging, `turn_rel`) |
| `apply_rolls.py` | rolagens do turno: auditáveis, referidas e mostradas |
| `apply_domain.py` | leis, selo, fama e devoção, tesouro, população, pedido de guilda nasce com `briefing` (`QUEST_NO_BRIEFING`, só na criação; `guild.json#quest_card`), escala de quest, mundo em camadas (`WORLD_LAYERS`) |
| `apply_sheet.py` | ficha: morte, treino, liberação, patrono escondido, bênção, absorção, Herança, vínculo, casamento, promoção |
| `apply_npc.py` | decisões de NPC só com o que ele sabe, laços, iniciativa fora de cena, chegadas e presença na cena |
| `apply_memory.py` | eventos, conhecimento, fatos, rumores, memória e a emenda de turno aplicado |
| `apply_narrative.py` | narração e menu: violência fora de cena, consentimento, beat, skip, etiquetas, menções e conteúdo; rodada de combate com menu e a vez de cada vivo da ordem (`ROUND_WITHOUT_MENU`, `TURN_SKIPPED`, `round` do turno) e controlado sem teste para sair (`CONTROL_NO_SAVE`, aviso; `combat.json#round_narration`, `#conditions.controlado`) |
| `turns.py` | criar, montar por pedaços (`turn add`, abaixo), refazer do começo (`turn reset`), descartar e selar de novo (`turn reseal`) registros de turno; passagem de tempo (`time advance`, com `--training "quem:arte,…"` `--hours-per-day H` para quem treina nos dias que passam, como no `travel`) |
| `magic.py` | `cast`: custo de mana × sobrecarga (acima de ×5, cada ×10 = +1 rank: ×50 = +2, ×500 = +3), Canto de Amplificação, silenciosa, rank efetivo e dano pela ficha e tabelas (SM §15–§18, §34); `--metodo "<princípio físico>"` = Física Aplicada do Reencarnado (+1 rank efetivo, 1×/cena; SM 5-A); `--release contida|inicial|total` usa um poder herdado até o estágio destravado dele (SM XI-5: `RELEASE_LOCKED`, `EXHAUSTED`, teto ×10; com poderes em estágios diferentes na disciplina, `--power "<nome>"` diz qual, `HERITAGE_AMBIGUOUS`); na `heranca` o `--power` é obrigatório com mais de um poder e vai ao registro (`heritage_power`, `HERITAGE_UNKNOWN` para nome fora da ficha; magic.json#speaking.power); o apply cobra o nome na boca no canto `nome` ou no gesto que diz o nome (`POWER_NAME_UNSAID`, fora das linhas de procedência e do menu; magic.json#speaking.name_said); traço com `mechanics.heritage_cost_multiplier` barateia o custo herdado (`BAD_COST_MULTIPLIER` fora de (0, 1]); o apply confere (`CAST_MISMATCH`, `RELEASE_EXHAUSTION`, `HERITAGE_FAME`). Falar a magia (`rules/magic.json#speaking`): `--forma` obrigatória (`CAST_NO_FORM`), `--verso` no canto pleno e no ritual (`CAST_NO_VERSE`, literal na narração: `VERSE_NOT_NARRATED`), `--velocidade` só registro, `--escala <rank>` escolhe o feitiço no maior rank ≤ min(ficha, escala) e a menor sobrecarga que chega lá (`route_cast`, `SCALE_OUT_OF_REACH`), `--mana N` usa o maior degrau que cabe (`MANA_DECLARED_SHORT`); quem conjura em silêncio encanta por padrão com o canto pleno; o último rank só de conjurador desse rank (`effect_ceiling`); mista `agua+vento` (`BAD_MIXED`, `MIXED_RANK_TOO_LOW`) rola o CON pelo `cast --turn` (`cast_on_turn`) e o apply o lê do turno (`CAST_MIXED_CHECK`) |
| `sm_rules.py` | leis por região (`law_status`: `rules/laws.json` + `world/table_rules.json`, escopo mais específico vence; `CRIME_UNRECORDED` no apply); estruturas do Sistema Mestre no estado: antecedente, patrono, Herança, fama, domínio, escopo de regra, soberania de facção, recompensa de quest, preços praticados (`PRICE_RANGE`, `PRICE_DRIFT`), piso de população, patrono silencioso |
| `domain.py` | `domain` (PIB, sentimento, alertas — SM §30), fechamento da estação (`--season`: renda − despesa + juros + tributo + projetos, estação mais antiga em aberto; o apply recalcula e exige evento e relatórios das pastas — `DOMAIN_SEASON_MISMATCH`, `DOMAIN_EVENT_REQUIRED`, `DELEGATION_REPORT`) e `fame` (SM §28) |
| `validate.py` | validação da campanha inteira (invariantes do mundo; ficha derivada — `HP_DERIVED`, `PV_BELOW_RANK_FLOOR`, `AC_UNSOURCED`, `BAD_DISCIPLINE`, `BAD_TOUKI`, `MANA_CATEGORY`, `CASUAL_FEATS_MISSING`; técnica — `TECHNIQUE_MECHANICS`, `TECHNIQUE_INCOMPLETE`; monstro com números do rank — `MONSTER_STATS`, `MONSTER_RANK`) |
| `world.py` | tick determinístico: relógios, agendados, rumores; lista pendências para o agente (iniciativa diz se o NPC está em cena; morto não age) |
| `checks.py` | `scale` (escala sem dado: compara o rank da arte com o do oponente, `ranks.json#scale_resolution`; monstro pelo rank de guilda; `--potencia <rank efetivo>` sobe um degrau no choque de potência pura, até vantagem; não rola nem grava), `check` (números da ficha + CD da tabela + procedência; `--dc death`; `--skill` dá o atributo por `rules/checks.json#skills`, `--domain` dá a vantagem do antecedente por `config.background.domain_skills`; `--tecnica` = Estilo da ficha, vantagem com condição e contra-jogo; imprime a faixa 📏 do atributo, com o deslocamento na AGI; sucesso rolado ganha a faixa 📐 da folga — `checks.json#margin_bands` —, e 2+ ranks ou 2+ faixas de atributo acima da tarefa não rolam: a distância escolhe a faixa e o feito casual mostra `stats.casual_feats`, também no social do PC sem etiqueta, que só recusa `CHECK_UNASKED` quando ia rolar; CD à mão de quem tem atributo 2+ faixas acima da gente comum recusa, `DC_HAND_CASUAL`), `train` (relógio de treino: um d20 por semana contra CD fixa, a folga enche `training.<arte>.clock` e fecha marcos; exige `--turn`; `--tutor <id>` com rank maior na arte dobra a folga, `progression.json#multipliers.tutor`, e o autodidata rende assim sozinho, sem somar — `TUTOR_RANK`; o apply refaz a conta — `TRAINING_CLOCK`, `TRAINING_SPEND`), `roll` (número do mundo que o estado não tem: `--why` grava a base da faixa e a mostra no ⚙️; sem ele, rolagem sem ator nem CD avisa `ROLL_RANGE_UNSOURCED`). Escala: `--vs`, `--vs-rank` sozinho, ou `mundo:<rank>` (= `threat:`) com `--rank-of`. Resistência a controle: `--dc passive:<quem controla>:<ATR>:<arte>` (10 + mod + bônus do rank da arte) e, no monstro, `--rank-of monstro` (o bônus da tabela do rank no lugar de atributo e rank, `combat.json#monster_by_rank`). Forma da CD (`checks.json#forms`): `mundo:` sem ninguém do outro lado (CD na faixa `mundo_why_from_band` de `scale_bands` ou acima pede `--why`, que vai ao `dc_basis` — `DC_WORLD_ABOVE_MORTAL`); `vs:<id|categoria>[,…]` = a passiva de quem resiste (a maior do grupo; `--vs <id>` sem `--dc` nem `--disputa` vale `vs:<id>`); na perícia social, quem age soma o próprio ofício (`profile.social_category`), como quem resiste; perícia de pessoa com ameaça ou número à mão → `DC_WRONG_FORM`; registro com `form` e `derived`. `run_contest` (`check --disputa <caso> --vs <id>`): teste oposto da lista `checks.json#contests` (os casos do SM e os de mesa com fonte; sem arte, a faixa do atributo é a escala; `training` soma o ofício), com o `contest_bonus` da escola (Deus-Norte +2 em finta e desarme); `check --dc ac:<alvo> --apara` = Quebra de Feitiço |
| `combat.py` | `initiative` (com escola e técnica), `attack` (acerto e dano de arma ou monstro pelas tabelas, faixa 📐 da folga, `--tecnica`, com sobra = +½ dos dados, escala ou 20 natural = dados em dobro, `--nonlethal` = PV 0 estabilizado; defesa ativa depois do acerto, `combat.json#defense`: `--apara` (rank de espada, escola e `--tecnica-alvo` dão vantagem, Deus-Água abre contra-ataque com folga ≥ 10) ou `--esquiva` (AGI, só golpe físico), `--defesa-total`, `--protetor`; 20 natural, finta vencida e Golpe da Luz tiram a defesa; corpo a corpo exige `engaged` no encontro, `--oportunidade` — `combat.json#engagement`; a barreira `always_on_barrier` do alvo só age no golpe que pousa, depois da reação; quem ataca 3+ ranks abaixo não chega, sem dado (`auto_failure`), e 2 abaixo rola com desvantagem — `ranks.json#scale_resolution.narrative_miss_if_rank_below_at_least`; opera o PV no turno); `--cast c<n>`: feitiço, acerto do `check`); usa o rank, a CD e a vantagem de `checks.py` |
| `oracle.py` | `oracle` (fato do mundo com `--why`; recusa capacidade de quem age — `ORACLE_IS_CHECK` — e valor com moeda — `ORACLE_IS_PRICE`, `checks.json#oracle.price_words` — antes de rolar; `--thread <fio> --serves R<n>|Q<n>` amarra a pergunta ao quadro do mistério, `checks.json#mystery` — `ORACLE_SERVES`; a que toca o quadro sem `--thread` é recusada antes do dado, `ORACLE_FISHING`, e `--thread` de fio sem mistério vai sem `--serves`) |
| `knowledge.py` | conhecimento efetivo (próprio ∪ região ∪ facção) e "quem sabe" |
| `narration.py` | `narration`: auditoria não bloqueante da narrativa (menu, rolagens, ids, agência, registro, recapitulação, Terra, consequência, 1ª aparição) — rubrica humana em `gm/narration_review.md`; `--depth`: a régua das duas mesas a cada leva de Dev (NPC que cita K e muda o que quer, oráculo por turno, eventos sem o PC e o maior intervalo sem eles, sequência parada) |
| `memory.py` | recap, sessões, cursores de retomada (um `RETOMAR.md` por mesa; o `retomar` avisa ⚠️ quando o último turno da mesa foi aplicado depois do cursor) |
| `canon.py` | índice e lint do cânone (fonte e confiança obrigatórias) |
| `lookup.py` | o caminho do GM: `rules` mostra o bloco por `arquivo#chave` ou `arquivo §N`, diz onde um CÓDIGO é explicado e busca por assunto (índice `rules/index.json` primeiro; sem alvo, o índice inteiro); `find` acha no estado, pelo nome ou id, eventos, fatos, quem sabe e a memória; todo ❌ da CLI ganha `📚 <doc>` quando um doc explica o código e a mensagem não aponta regra; `POINTER_BROKEN` no `validate` (DNA e `gm/*.md` da mesa) e o teste de ponteiros usam o mesmo resolvedor |
| `newcamp.py` | campanha nova a partir de `campaigns/_template` + preset |
| `rules.py` | regras genéricas lidas das tabelas (modificador, graus, escala, preço, fauna, conteúdo) |
| `calendar.py` | calendário de estações fixas e dia absoluto |
| `dice.py` | RNG do sistema, log verificável (`dice/log.jsonl`), pool pré-rolado |

## Montador de turno (`turn add`)

Edita só o turno **proposto** (o próximo id, criado por `turn new`); quem grava estado continua sendo o `apply`.
Um pedaço na linha de comando, ou vários pela entrada padrão, um por linha (`#` no começo comenta), ou
`@arquivo` (UTF-8; o pipe do PowerShell 5.1 troca acento por `?`). Linha com aspas como no shell.
O lote **soma** ao turno, nunca troca: reenviar o lote corrigido duplica eventos e decisões,
e a saída diz "somados ao que já estava". Para tirar um pedaço, `drop`; para refazer
tudo, `turn reset <c> <T>`: o turno proposto volta ao começo com o mesmo id, relógio e revisão, e as rolagens, os
feitiços e o oráculo ficam (o dado não rola de novo).

| Pedaço | Vai para | O engine preenche |
|---|---|---|
| `op <set\|inc\|append\|merge\|remove\|create> <alvo> [caminho] [valor]` · `--reason` `--by` (padrão `gm`) `--match JSON` `--from arq` | `state_changes` | arquivo: `pc_`/`npc_` → ficha, `fac_`, `quest_`, `loc_` (local da campanha), ou caminho (`agent_state/npc_x`, `threads.json`); ficha nova sem PV ganha o da regra (SM §6) |
| `event <tipo> <resumo>` · `--actors` `--witnesses` `--location` `--importance N` (obrigatória, inteiro 1–10, ou no `--extra`; 6+ entra na crônica, 7+ = épico; sem ela, `EVENT_IMPORTANCE`) `--public "<o que os de fora viram>"` (texto, vira `public_summary`) `--offscreen` `--extra JSON` `--fulfills SCH…` | `events` | ator = o do turno; local = o da cena do turno (fora de cena, nenhum); a saída lista todo evento do turno como `@n tipo «começo do resumo»`; actors e witnesses sabem o evento inteiro: quem só chega no fim vai num evento à parte |
| `npc <id> <decisão>` · `--uses K…\|@k<n>\|@<rótulo>` `--perceived` `--initiative` `--motive G…\|i1\|plano\|E…\|fac_…\|npc_…` `--keeps "<motivo>"` `--consent` `--agent-state JSON` `--fulfills SCH…` `--checked` | `npc_decisions` | `perceived` = os eventos deste turno em que ele é ator ou testemunha; `@k<n>` vira o id do `know` n do lote, contado do 0 como o `@n`, e `@<rótulo>` vira o do `know --label <rótulo>` (a saída do `turn add` lista `@n`, `@k<n>`, `@f<n>` e o dia de cada `SCH`); iniciativa fora de cena cita o motivo do estado dele (`--uses` ou `--motive`, senão `NPC_NO_MOTIVE`) e deixa vetor até o PC (`NPC_NO_VECTOR`); depois do `NPC_STATIC`, a decisão parada volta sem `--keeps` (`NPC_STATIC_UNEXPLAINED`); em cena sem `--uses`, o aviso `NPC_MEMORY_IGNORED` lista o que o bloco 🫂 mostrou dele; o que ele quer sem conferência com a história há `rules/social.json#npc_in_scene.review_days` dias (ou nunca) recusa a decisão até `--checked`, depois de fechar o que a história cumpriu (`NPC_WANTS_UNCHECKED`; o 🫂 marca 🔎); quem decide (ou nasce no turno) citando outro NPC na ficha ou no que quer sem relação gravada ganha `NPC_TIE_UNRECORDED` |
| `know <quem> <crença> --source …` · `--about` `--via` `--confidence` (padrão `high`) `--secret` `--false` `--fact` `--label <rótulo>` `--event` `--limit <portador>:<traço>:<limite>` | `knowledge_changes` | o rótulo (único no turno, nunca número) é citado pelo `npc --uses @<rótulo>` sem contar os know |
| `fact <afirmação>` · `--about` `--tags` `--by` `--domain` `--secret` | `facts` | — |
| `rumor <afirmação> --origin <loc>` · `--about` `--event @n\|E…` `--accurate` `--as <nome do PC>` `--since <dia\|-N\|"-4 anos">` | `rumors` | o alcance (`rumor_reach`); `@n` vira o evento deste turno; `--since` (rumor antigo) entrega na hora o que o tempo já cobriu |
| `schedule <dia\|+N\|"+2 estações"> <descrição>` · `--at <período>` `--agenda` `--type` `--location` `--actors` `--importance` `--contest <caso>` `--stake "<o que o PC tem em jogo>"` | op `append` em `agent_state/world.json#scheduled` | o id `SCH…`; número até o tamanho da estação = dia da estação corrente (`schedule 18`), acima = dia absoluto, e dia que já passou recusa; `--agenda` = o PC sabe, vai ao 📅 do cabeçalho; `--contest` = disputa entre os dois de `--actors` (caso de `rules/checks.json#contests`) que o tick rola no prazo sem o PC; com `--stake` (palavra ou interesse do PC) não rola: fica vencida até a cena com ele; sem ele, promessa aberta do PC com um dos lados avisa `CONTEST_PC_WORD` |
| `travel <loc destino>` · `--party a,b` `--days N` `--hours H` `--mode` `--world-pace` `--training "quem:arte,…"` `--hours-per-day H` | ops `set location` do PC e do grupo; `time.advance_minutes`; `scene.location`/`present` se o lote não os deu | `--days` = a distância no ritmo do mundo (sem ele, a rota de `world/locations/*.json#routes` ou de `rules/travel.json#routes`); o relógio anda no ritmo do PC (`pc_travel_dial` do `config.travel`), ou no do mundo com `--world-pace` (coluna, caravana, exército: o passo é dela); `--hours` = a hora da chegada além dos dias, fora do dial (no mesmo turno, nunca `set time.advance_minutes`: trocaria os dias); rota nova fica gravada no local; a cena é montagem (`travel.json#conduct`) e o tick roda uma vez; `--training` soma H h (padrão e teto: `progression.json#training_clock.offscreen_hours_per_day`, 3) por dia inteiro que passa em `training.<arte>.hours` de cada um, que viram semana do relógio (`TRAINING_WEEK_DUE` → `train`); quem ensina praticando junto entra na lista, só corrigindo vai à mão pela metade; sem `--training`, quem tem `training.<arte>.routine` na ficha soma a rotina pelo apply (`TRAINING_ROUTINE`) |
| `thread <id> <título> --nature <n> --hook <…>` · `--clock N` `--cadence D` `--on-complete` `--related` | op `append` em `threads.json` | `status: active`, `filled: 0`, o próximo tique |
| `menu <1> <2> <3> [<4> <5>]` · `--free` | `menu` | a livre no número seguinte (`4.`–`6. Outra ação (descreva)`); fora de 3–5 recusa (`MENU_SIZE`) |
| `set <campo> <valor>` · `--from arq` `--append` | qualquer outro campo do registro (`intent.summary`, `resolution`, `scene.location`, `memory.episodic`, `time.advance_minutes`, `narrative`…) | lista por vírgula em `mentions`, `scene.present`, `intent.targets`, `consulted`, `content_flags` e em todo campo que já é lista (`events[n].witnesses`); evento com `actors` ou `witnesses` fora de lista recusa (`SCHEMA`); quem é ator ou testemunha de evento em cena conta como aparição sem `mentions`; em `meta.retcon`, `set event_amend '[{"event": "E…", "field": "summary\|public_summary", "value": "…", "reason": "…"}]'` corrige evento aplicado (o antigo fica em `amended`; `"field": "actors|witnesses"` com a lista que fica, e o saber de quem sai se retira à parte); com `{"turn": "T…", "field": "narrative\|npc_decisions[n].decision\|events[n].summary", "old": "trecho", "new": "…", "reason"}` é a errata do registro selado: troca o trecho, que aparece uma vez (`AMEND_OLD`), guarda o antigo em `amended` do turno e sela de novo; o evento do registro leva junto o do ledger; o menu fica de fora (`AMEND_MENU`); o saber vivo nascido no turno corrigido que ainda tem a palavra tirada é avisado (`AMEND_KNOWLEDGE`) e sai com `set knowledge_changes '{"holder", "retract": "K…", "reason": "retcon:…"}' --append` |
| `why r<n> "<fonte>"` | `rolls[…].why` | dado rolado sem fonte |
| `drop <campo>[n]` | tira o pedaço n do turno (`events[2]`, `rumors[0]`) | o `@n`/`@f<n>`/`@k<n>` dos seguintes desce um; quem cita o tirado recusa (troque com `set rumors[0].about_event @3`, caminho com índice) |

Valor: JSON quando é JSON (`10`, `true`, `null`, `[...]`, `{...}`), senão texto; `"10"` entre aspas simples
(`'"10"'`) força texto. Ids em lista: `a,b,c`. `rolls`, `casts` e `oracle` são do `check`/`roll`/`attack`/`cast`/
`oracle --turn`. Ator, local e `perceived` saem no fim do lote, então a ordem das linhas não muda o turno.

Com `narrative` no turno, o lote sai com a auditoria da narração (`NARRATION`: menu, 🎲, ids, agência, língua…), que depois do apply não se corrige (o turno é selado); narração sem nenhuma linha numerada ganha o menu no fim pelo apply (`MENU_APPENDED`), e menu diferente do gravado fica só no aviso. Turno de jogo com rolagem ou d100 do oráculo cujo total não está numa linha 🎲/🔮 não sela (`ROLLS_UNSHOWN`; decisão do autor, 2026-10-25): o lote da narração é recusado e diz qual.

`turn add --help` imprime esta tabela. Cada `turn new` e `turn add` imprime o **🧭 cabeçalho** do turno (📍 lugar ·
🕰️ dia e período no fim do turno · 📅 até 4 agendados com `agenda`), que abre a narração (`policies/narration.md` §6).
Narração que cita pelo nome exato um poder herdado com `assinatura` de quem está na cena ganha a 🎨 dele (escala · cor ·
som na ordem da cena, `origins.json#origins.heritage.signature`), também no `cast` do poder conhecido: o GM confere antes do apply.
Com 2+ ações numeradas na fala do jogador, o `turn new` lembra (✂️) que a rolagem fica presa ao turno: dividir é
antes de rolar. Depois das réguas do PC, o 🫂 dá cada NPC da cena: humor, o que quer, a voz da ficha e o que lembra de antes de hoje
sobre quem está ali, com o K (`rules/social.json#npc_in_scene`). O 📌 do `turn new` e do recap leva também as regras de mesa
(📜, `world/table_rules.json`, pelo nome) e a língua da campanha (🗣️, `config.language` em `rules/narration.json#language_register`, cuja
`drift` é o aviso `LANGUAGE` da auditoria). O `turn new` lembra o DNA da mesa (🎬, `memory/narration_dna.md`, que o recap
mostra inteiro) e, a cada `rules/checks.json#roll_streak.every` turnos de jogo seguidos sem 🎲/🔮/⚖️/⚙️, que cena com
resistência pede check (🎲). O 📇 traz até 3 NPCs que a fala do jogador (ou a opção do menu pelo número) cita pelo nome
ou apelido e que não estão na cena nem no lugar dela: onde estão, o que querem e o último K sobre o PC (nome que serve a
dois fica de fora). O 🏠 Teto de iniciativa sai quando, nos últimos `rules/social.json#initiative_ceiling.window` turnos
de jogo, os turnos com iniciativa de NPC chegam a `factor` vezes o piso do config (ao cruzar e a cada janela); o 🚪, com
`rules/narration.json#long_stay.turns` turnos de jogo seguidos no lugar da cena (e a cada `every`): o menu traz uma
saída. O apply avisa `SKIP_SHORT` quando o jogador pediu para avançar (`#skip_request.pattern`, no `player_input` ou
em `skip_requested`) e o turno andou menos de `min_minutes`, ou não virou o dia que ele pediu.
`memory.amend` (`set memory.amend --append '{"id": "M…", "note": "…"}'`) esclarece uma memória sem reescrevê-la.
Tempo no `--since` e no `schedule`: dias (`-40`, `+3`) ou `semanas`/`estações`/`anos` pelo calendário do universo
(`"-4 anos"`, `"+2 estações"`; semana = 7 dias); número sem sinal é o dia absoluto.

**Validação:** o lote entra no turno em memória e roda o `apply` com `dry_run` (staging descartado). Erro que não
existia antes do lote recusa o lote inteiro (nada gravado; a mensagem diz a linha); erro que já estava no turno
(JSON à mão) sai como pendente; sem pendente, "o turno já passa no apply". Nenhuma regra é copiada: o pedaço
passa pelas mesmas checagens do `apply`. A ficha que o dado da raça acabou de rolar pode chegar sem
`profile.appearance` (pendente: o retrato vem no lote seguinte, com a raça do 🎲); o local que o lote cria vale na
cadeia do dado da raça (demografia, `adult_venue`) e no 🧭.

**Vazio:** turno relevante sem nenhum pedaço, resolução, narração, memória nem tempo (fora de `world.*`) → `TURN_EMPTY`: quase sempre o lote foi recusado e a saída do `turn add` (código 1) se perdeu num pipe. Turno de jogo (com `player_input`, fora de `meta.*`, `creation.*` e `world.*`) sem `narrative` → `NARRATIVE_MISSING`: a auditoria (🎲, menu, agência) lê o texto do turno. Narração com menu numerado sem o pedaço `menu` → `MENU_UNRECORDED` (lote recusado; no `turn add`, pendente). O dia que vira sem `scene.time_label` e `scene.situation` novos avisa `SCENE_STALE`; rótulo que o turno não regravou e que o relógio desmente (`TIME_LABEL_CLOCK`) o apply refaz como "<período> do dia N". `event_amend` vazio recusa (`SCHEMA`). NPC em `scene.present` com a ficha em outro lugar vai para `scene.location` (`SCENE_MOVED`; o patrono fica). No turno de um evento só, no lugar da cena e sem o PC viajar, ator ou testemunha que não estava na cena antes nem depois avisa `EVENT_OUTSIDE_SCENE`; K com chegada ou compromisso no futuro (`language_register.<língua>.arrival`) sem agendado no lote nem pendente que divida 2+ palavras com ele avisa `ARRIVAL_UNSCHEDULED`. O lance `avanco` da iniciativa cita o passo do plano, senão o objetivo ativo parado há mais tempo (a última decisão que o citou em `motive`), senão a 1ª intenção. `--fulfills SCH…` fecha o agendado que a cena jogou (`done`, `fulfilled_by`). `set config` mescla fundo (JSON Merge Patch: `null` apaga).

**Teto:** o que o DM escreve num turno (JSON compacto, sem os campos do engine; na cena, também sem o registro de estado, `engine/apply.py#TURN_RECORD`) passa de `universe.json#turn_size_cap` (16 KB; 32 KB por etapa da criação, contando tudo) → `TURN_LARGE` (aviso, no `turn add` e no `apply`): enxugue a prosa ou divida a criação em etapas. Medição e decisão do autor no próprio `universe.json`.

## Integridade

- **Revisão + id de operação:** o turno declara `base_revision`; base velha
  é recusada (`STALE_REVISION`). O id do turno é o id da operação: aplicar
  de novo é no-op (idempotente).
- **Selo do registro:** o `apply` grava `seal` (sha256 do conteúdo do turno, sem a formatação) e, no primeiro
  turno selado, `campaign.json#sealed_from`. O `validate` e o `apply` idempotente acusam `TURN_TAMPERED` quando um
  turno aplicado muda depois, e quando um id abaixo do contador some ou volta a ser proposto. Turnos de antes do selo
  e os aplicados à mão (`applied: manual`) ficam fora. Registro perdido e reconstruído: `turn reseal <c> <T> --reason
  "…"` (só com /retcon aprovado; grava `resealed` com o motivo e o selo antigo). Sem trava por campanha: a revisão já
  recusa o segundo `apply`, e uma mesa tem um GM por vez (decisão do autor, 2026-10-18).
- **Tudo ou nada:** as mudanças vão para o staging, a campanha inteira é
  revalidada sobre o estado resultante e só então tudo é gravado.
- **Dado verificável:** rolagem `source: "engine"` precisa existir em
  `dice/log.jsonl` com os mesmos valores; `pool#NNNN` é conferida contra o
  pool; `tools/roll`/`manual` gera aviso (não verificável). Operação com
  `reason: roll:<id>` grava exatamente o total rolado (`ROLL_REF`).
- **Narrador não escreve; NPC só sabe o que sabe:** ver `apply.py`.

## Chaves de regra que o engine lê (contrato com o módulo de universo)

Um universo novo precisa fornecer, em `universes/<u>/`:

- `universe.json`: `attributes`, `attribute_aliases`, `ranks`,
  `guild_ranks`, `max_reincarnated_per_campaign`, `presets`; opcional `turn_size_cap.{default, creation}`.
- opcional `rules/index.json`: `situations[].{when, see}` (palavras do GM → ponteiros; só o `engine rules` lê).
- `rules/attributes.json`: `modifier.base`, `modifier.divisor`,
  `derived.carry_capacity_kg.kg_per_point`, `derived.hp_max.rank_floor`,
  `scale_bands`, `task_bands.{casual_if_gap_at_least, social, threat}`,
  `casual_feats.{from_band, images}`, `speed_by_band.{base_run_m_s, multipliers, beyond}`.
- `rules/checks.json`: `margin_bands.{bands, by_gap}` (faixa da folga no check e no attack).
- `rules/progression.json`: `training_clock.{dc, threshold_base, threshold_power, attributes}` (engine train);
  `multipliers.<id>.{clock_factor, origin, phase, trait}` (fator da folga positiva no relógio).
- `rules/swordsmanship.json`: `techniques.<escola>[].mechanics` (catálogo pelo nome),
  `technique_mechanics.{vocabulary, origins}`.
- `rules/ranks.json`: `order`, `attack_bonus`, `spell_damage`, `mana_cost`,
  `scale_resolution.{narrative_if_rank_diff_at_least, advantage_if_rank_diff, guild_rank_to_rank}`.
- `rules/checks.json`: `skills.<id>.{name, attribute, arts}` (check --skill; etiqueta do menu),
- `rules/checks.json`: `degrees.{critical_success_margin (null = só o 20 natural), critical_failure_margin (null = só o 1 natural), natural_20, natural_1, names}`,
  `threat_dc.<rank>.{standard, boss}`, `social_dc.<categoria>.range`,
  `oracle.{likelihoods, why_min_chars, exceptional_fraction, margin_band, ability_words, ability_words_if_verb, articles, price_words}`.
- `rules/magic.json`: `maturation_age`.
- `rules/races.json`: `content_adult_age`, `races.<id>.childlike_appearance`.
- `rules/guild.json`: `ranks`, `accept_above`.
- `rules/fauna.json`: `rank_order`, `bands.<loc>.{min, max}`.
- `rules/economy.json`: `items.<id>.base`, `items.<id>.category` (casa com
  `regional_modifiers.<região>.<categoria>`).
- `rules/social.json`: `rumor_propagation.*_days`, `fame.metrics`, `cast_rotation`,
  `victory_echo.{min_importance, days, positive_kinds, negative_kinds}`,
  `seven_powers.seats`.
- `rules/origins.json`: `mundo_pleno_dials`, `patron.dials`, `patron.silence_warning_turns`.
- `rules/domain.json`: `population_floor`, `gdp.per_capita_gold_per_year`, `gdp.tax_share`,
  `season_cycle`.
- `rules/economy.json`: `quest_rewards.<rank>` (faixa em cobres), `escort.daily.<rank>`
  (teto × `escort_days` da quest);
  `items.<id>.range` e `price_rules.variation_kinds.kinds` (preço praticado);
  `coins.<id>.{copper, feel}` (âncora de item sem tabela).
- `rules/checks.json`: `threat_dc.<rank>.hp`; `rules/combat.json`:
  `monster_by_rank.<rank>.{ac, attack, damage}` (números de monstro).
- `rules/calendar.json`: `id`, `seasons`, `season_labels`, `days_per_season`,
  `days_per_year`, `minutes_per_day`.
- `rules/swordsmanship.json`: `touki.levels.<nível>.effective_bonus`.
- `canon/**/*.json`: `entries[]` com `id`, `type`, `name`, `summary`,
  `source`, `confidence` = camada (`project` | `obra` | `rpg_interpretation`;
  ou `defaults.confidence`).
- `universe.json#source_siglas` (siglas aceitas por camada), `adaptation/obra_original.json`
  (`blocked_patterns`), `adaptation/presets/*.json`.

## Testes

`python3 tests/paralelo.py`. Os testes conferem engine ×
regra (nenhuma tabela duplicada em Python) e cada checagem tem um caso que
reprova e um que passa. Mapa dos testes por requisito: `tests/README.md`.

Uso como biblioteca (o que os testes fazem):

```python
from engine.campaign import Campaign
from engine import turns, checks
from engine.apply import apply_turn

c = Campaign.open("demo_roa")
tid, _ = turns.new_turn(c, "Peço à Hanna detalhes do moleiro", "social.talk")
checks.run_check(c, "pc_rudi", "CAR", "social:profissional", turn=tid)
turns.add_pieces(c, ['npc npc_hanna "conta do moleiro"', "set resolution 'Hanna fala'"])  # ValidationFailed → nada gravado
# … o resto do registro (pedaços ou docs/state_format.md) e então:
apply_turn(c, tid)          # ValidationFailed → nada foi gravado
```
