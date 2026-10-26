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

> Cada item: o que aconteceu, por que importa, e a **recomendação para o Claude** (o que mudar, onde). Daniel leva ao Dev e decide.

### 2026-10-26 · dante_silverhawk T000174–T000194 (mesa t218–t222)

**Decisões do Daniel (t224, pop-up do Claude):** 1 regra + iniciativa (sem detector); 3 só o DNA (`memory/narration_dna.md` impresso pelo recap; o Grok junta o estilo_mesa nele); 4 contador a cada 6 turnos sem rolagem; 5 o apply move a ficha do NPC posto em cena. Os outros seguem a recomendação.

1. **Ordem do PC que vira só saber, nunca objetivo** (T000176 → T000192). A missão de recrutar (K1362) ficou no `knowledge` de Otto, Mila e Hugo, sem `agent_state.goals`, e por 16 turnos nenhum deles agiu, porque NPC só age pelo que quer. Conserto manual: G2 nos três (T000192) e G3 do portão em Otto e Mila (T000195).
   **Recomendação:** em `engine/turns.py` (montador do `turn add`), avisar `ORDER_NOT_GOAL` quando um `know` com `--source told` ou Fala do Rei, vindo de `pc_*`, tiver verbo de ordem (achar, levar, vigiar, não abrir…) e o NPC não ganhar `op append agent_state/<npc> goals` no mesmo lote. Também uma linha em `.agents/skills/rpg-npc-act` dizendo "ordem do PC = objetivo".

2. **Sangue tratado como rede, erro de mestre** (T000191). A opção 2 do menu e a fala do Hugo ("senti os outros") fizeram o sangue ligar portadores entre si. O Daniel corrigiu: o sangue liga só o Rei a cada Quincy (TR0005). Corrigido no T000194 por retcon: narração por errata, K1470 e K1469 retirados e regravados (K1503, K1504).
   **Recomendação:** a topologia do sangue entrar no texto da TR0001/TR0002 (`campaigns/dante_silverhawk/world/table_rules.json`), que o 📜 do `turn new` já mostra a cada turno, para que o mestre não precise lembrar de uma TR separada.

3. **Deriva depois do resumo de contexto** (T000174 em diante). No Grok Bot a conversa é resumida quando cresce, e o tom e as correções do Daniel se perdem. O `retomar` reconstrói só o cursor (RETOMAR.md), não o estilo. Conserto do meu lado: `campaigns/dante_silverhawk/gm/estilo_mesa.md`, lido em toda retomada, e o RETOMAR começando por "LER ANTES".
   **Recomendação:** o `engine retomar` (e o `recap`) imprimir o caminho e as primeiras linhas de `campaigns/<c>/gm/estilo_mesa.md` quando o arquivo existir, e a skill `.agents/skills/rpg-resume` incluir esse arquivo na ordem de leitura. Assim vale para qualquer mestre, não só para mim.

4. **Rolagens sumiram** (T000174–T000192). De T000141 a T000173 eram 1 a 2 rolagens por turno; de T000174 a T000192, zero em 19 turnos, com cenas sociais tensas com a Greta que pediam teste. O mestre resolvia tudo pela "decisão do NPC" e esquecia de testar a ação do PC. Retomado no T000193 (Persuasão) e no T000195 (Intuição do Ivo).
   **Recomendação:** `engine/validate.py` avisar `SOCIAL_NO_CHECK` em turno `social.*` com NPC cujo motivo contraria o PC (ou que esconde algo) e sem `check` nem escala anotada. Um contador no `recap` também ajuda: "turnos seguidos sem rolagem: N".

5. **Mesa esvaziada** (T000184–T000192). O Ivo, que tem o objetivo ativo de medir o Dante, sumiu por 8 turnos, e o jantar do T000192 não tinha Ivo nem Aden em `scene.present`.
   **Recomendação:** no `turn new`, em local de refeição ou salão, listar quem está no `loc` (e o patrono presente) mas fora de `scene.present` (`MEAL_ABSENT`, aviso). O dado já existe: o 🫂 do `turn new` lista o elenco.

6. **Actor de evento fora da cena vaza saber** (T000190). A Clara entrou como actor do evento da sala de costura (E000264) e ganhou K1461 (Rei dos Brancos, Isolde entrou), embora estivesse no pátio. Retirado no T000194 por retcon.
   **Recomendação:** em `engine/apply.py`, avisar (ou recusar) quando `actors` ou `witnesses` de um evento não estão no `scene.present` do turno.

7. **`event_amend` não corrige actors** (T000194, novo). A errata cobre `summary`, `public_summary` e o trecho do registro, mas o E000264 continua listando `npc_clara` em `actors`. Hoje é inofensivo, porque o K dela foi retirado, mas uma consulta futura de "quem esteve lá" pelo ledger vai errar.
   **Recomendação:** aceitar `field: "actors"|"witnesses"` em `event_amend` (`engine/apply.py`, perto de `_amend_event`), guardando o antigo em `amended`, como já é para o resumo.

8. **Ameaça ou chegada que existe só no saber** (T000181 → T000193). O criado de Ansgar ("chega em dias") ficou em K e no RETOMAR, sem `schedule`, então o mundo nunca o traria. Agendado no T000193 (1d3 = 1, manhã do dia 26).
   **Recomendação:** `engine/validate.py` avisar `ARRIVAL_UNSCHEDULED` quando um K novo contiver "chega", "vem", "amanhã" ou "em dias" e o lote não tiver `schedule` com os mesmos atores. Também uma linha em `.agents/skills/rpg-world-tick`.

9. **`npc --initiative` é só um sinal, sem valor** (T000195, pequeno). Escrevi `--initiative false` e o lote todo foi recusado (`BAD_PIECE`, nada gravado).
   **Recomendação:** no `turn add --help` (`engine/turns.py`), mostrar `--initiative` como flag sem valor, ou aceitar `true` e `false`.

## Resolvidos

- 2026-10-25 · dante_silverhawk T000162–T000188 · **19 abertos resolvidos** (Claude, leva 41, main `e8d0992`; registro em `docs/research/grokbot_dante_t162_t188.md`; decisões do Daniel pelo pop-up nos itens 1, 2, 9, 10 e 11): (1) **rolagem sem a linha não sela** (`ROLLS_UNSHOWN`, T000177): turno de jogo com rolagem ou d100 do oráculo cujo total não está numa linha 🎲/🔮 da narração é recusado; o `turn add` recusa o lote da narração e diz qual falta (a linha vai no ponto da história, não no fim); (2) **treino fora de cena** (T000167): `travel … --training "npc_otto:vento,npc_mila:barreira" [--hours-per-day H]` e `time advance … --training …` somam até 3 h por dia inteiro que passa em `training.<arte>.hours` (que viram semana do relógio: `TRAINING_WEEK_DUE` → `engine train`); quem ensina praticando junto entra na lista, só corrigindo vai à mão pela metade; (3) 📜 **regras de mesa** e 🗣️ **língua** no 📌 do `turn new` e do recap (T000181, T000176): a TR0002 aparece a cada turno; a auditoria avisa `LANGUAGE` com vós, "estar a + infinitivo", húmido (medido: os seus T000169–T000179); (4) **decisão de NPC em cena conta como aparição** (T000179: o Aden de T000177–T000187); (5) **rótulo de hora velho**: o apply refaz o `scene.time_label` que o turno não regravou e o relógio desmente (o "pôr do sol" do dia 24 que ficou até o dia 25; não era a narração); (6) **`know … --label <rótulo>`** e **`npc … --uses @<rótulo>`** (T000176, T000188), sem contar os know; (7) **`event_amend` vazio recusa** (T000182); o `old` com o menu já recusava (`AMEND_MENU`); (8) `BAD_PIECE` sugere `--from <arquivo>` para valor com aspas dentro (T000186); (9) **`linhagem.py fragmento <npc> --porque "…" [--quando "…"]`** (T000186): rascunha as três linhas do dom (traço do último portador como modelo, reserva 5, linha do vínculo) e lembra a decisão `--consent`; (10) **vestuário** em `economy.json#items`: `roupa_simples` 50–150, `roupa_boa` 500–1.500, `roupa_nobre` 2.000–10.000, `roupa_gala_sob_medida` 10.000–60.000 cobres (o vestido de Isolde é nobre ou gala); (11) **dinheiro sem lugar** é ficção: vira fato quando importa (T000188); (12) **`NPC_UNARMED`** (T000173): NPC com espada em cena sem arma no inventário; espada de treino = `improvisada` com `--nonlethal`; (13) ajuda do `event`: actors e witnesses sabem o evento inteiro, quem só chega no fim vai num evento à parte (T000168; recusa ficou de fora: 190 casos seus, quase todos quem entra e age); (14) "o guarda longe ouve?": a ficção decide pela distância e o tom; na dúvida que pesa, `check` de quem ouve (`gm/dice_and_oracle.md`); (15) TR0004 × ciúme: sem `engine_flags`; a casa reage com aprovação por `npc_decisions` (o 📜 a cada turno lembra). Só registro: ORACLE_IS_CHOICE do T000179 certo e já na doc; ciúme do T000185 erro do GM; desjejum às 11:29 é o passo das cenas. O que falta na campanha está no recado do Daniel.

- 2026-10-25 · dante_silverhawk T000153–T000159 · **3 abertos resolvidos** (Claude, leva 40, main `44ad335`; registro em `docs/research/grokbot_dante_t153_t159.md`; decisões do Daniel pelo pop-up): (1) **errata do registro selado** no `meta.retcon`: `set event_amend '[{"turn": "T…", "field": "narrative|npc_decisions[n].decision|events[n].summary", "old": "trecho", "new": "…", "reason": "…"}]'` troca o trecho, que tem de aparecer uma vez (`AMEND_OLD`), guarda o antigo em `amended` do turno e sela de novo; a errata de `events[n].summary` leva junto o evento do ledger enquanto o resumo dele for o do registro; o menu fica de fora (`AMEND_MENU`). O campo da decisão é `decision` (não `action`). O `turn preview` ficou de fora: o `turn add` já mostra a auditoria antes do apply. (2) **`turn reset <c> <T>`**: o turno proposto volta ao começo com o mesmo id, relógio e revisão; rolagens, feitiços e oráculo ficam. O lote do `turn add` continua somando (o montador é feito para vários lotes), e a saída agora diz "somados ao que já estava (refazer: turn reset)". Recusar duplicata ficou de fora: o histórico tem NPC que decide duas vezes por turno de verdade (dante T000086, T000137, T000142). (3) **📌 guarda a posição**: o fato que muda herdeiro, título, cargo ou casamento grava a posição no `profile.fixed` de quem ela toca, no mesmo turno (`docs/state_format.md`); sem detector de título (nas 66 narrações gravadas, 148 títulos e 1 errado). O que falta na campanha está no recado do Daniel.

- 2026-10-24 · dante_silverhawk T000111–T000146 · **13 abertos resolvidos** (Claude, leva 39, main `7efd35d`; registro em `docs/research/grokbot_dante_t111_t146.md`; decisões do Daniel pelo pop-up nos itens 1, 9 e 11): (1) turno de jogo sem narração agora recusa (`NARRATIVE_MISSING`): os seus turnos não gravam `narrative` desde o T000113, e por isso o T000115, o T000132 e o T000145 selaram só com o oráculo e a rolagem do T000120 passou sem 🎲; a falta fica pendente no `turn add` até o lote com `set narrative --from <arquivo>`; (2) `schedule 14` = dia 14 desta estação, acima do tamanho da estação é absoluto, dia que já passou recusa; a saída diz cada SCH por extenso (T000116, T000140); (3) `@k<n>` e `@f<n>` contam do 0 e a saída do `turn add` os lista; (4) ator ou testemunha de evento em cena conta como aparição sem `set mentions` (a bênção do T000113); (5) PATRON_SILENT, PATRON_STINGY e a rotação de elenco não contam turno meta (`Campaign.play_gap`); (6) `set event_amend '[{"event", "field": "summary|public_summary", "value", "reason"}]'` só em `meta.retcon` corrige evento aplicado (o antigo fica em `amended`); (7) o 🫂 mostra a idade pelo `birth`; aviso no texto da aparência ficou de fora (raça longeva diz idade aparente); (8) `SCENE_STALE` quando o dia vira sem `scene.time_label` e `scene.situation` novos; (9) poder novo de dom ou traço nasce por regra de mesa com o jogador ou por marco, nunca pelo oráculo (`gm/dice_and_oracle.md`); o ORACLE_IS_CHOICE do T000121 recusou certo, pelo motivo errado, e não mudou; (10) Echt/Blut Vene: já decidido por vocês (`echt_desperto`, t139u); (11) peça `travel <destino> --party a,b --days N --hours H --mode --world-pace`: move o grupo, anda o relógio no passo do PC (`pc_travel_dial`) ou no da coluna com `--world-pace` (a viagem de 4 dias com `travel: reduzido` estava certa: a coluna dita o passo), grava a rota no local; (12) o `check` de percepção ou intuição de NPC em cena com o PC presente lembra `👁️ <pc> está na cena` (`checks.json#shared_reading`); (13) o 🎲 dentro da prosa já é regra (`policies/narration.md` §6). O que falta na campanha está no recado do Daniel.

- 2026-10-24 · dante_silverhawk T000107–T000110 · **7 abertos resolvidos** (Claude, leva 38, main `1f857e8`; registro em `docs/research/grokbot_dante_t107_t110.md`; decisões do Daniel pelo pop-up nos itens 2, 5 e 6): (1) ajudante `campaigns/dante_silverhawk/gm/tools/linhagem.py` (`registro`, `auswahlen`, `check`, `selftest`; convenções no topo do arquivo; só lê e rascunha o lote); (2) raspando = margem 0–1, limpo 2–9; (3) `turn add … drop <campo>[n]` (renumera o `@n` dos seguintes) e a saída lista `@n tipo «resumo»`; `set rumors[0].about_event @3` já valia; (4) README: `--importance` inteiro 1–10, `--public` é o resumo público em TEXTO (`--public true` agora é recusado: no T000107 ele gravou `public_summary: "true"` no E000180 e K0965–K0969 com a crença "true", que pedem retcon); (5) o `turn add` mostra a auditoria da narração antes do apply e o apply põe o menu no fim de narração sem linha numerada (`MENU_APPENDED`); (6) até 3 iniciativas fora de cena por tick (plano ou prazo primeiro), em cena e agenda vencida fora da conta; (7) `nomes_herdados` na regra de mesa abre o nome da técnica a quem carrega o dom (`world/table_rules.json`; só a dante declara), e `meta.retcon` com `retcon:<motivo>` corrige o estágio da Herança sem marco. O que falta na campanha está no recado do Daniel.

- 2026-10-23 · dante_silverhawk T000097–T000104 · **8 abertos resolvidos no main** (revisão de 2026-10-23, item 10 abaixo e `9bdb5a9`): grupo no teste social (`--vs _group_x` com `--dc vs:<categoria>`); bênção sem o patrono em actors (BLESSING_ACTOR); limite inventado em técnica de obra (`swordsmanship.json#technique_mechanics.from_a_work`); `@f<n>` em `revelations[].found` (MYSTERY_BOARD; usei `@f0` no T000107 e resolveu); QUEST_SCALE (`resolved_by "aliados"`); rastro de feitiço (`magic.json#trace`); 🎲 no `train`; TURN_LARGE sem o registro de estado (`turn_size_cap`).
- 2026-10-23 · **Revisão do main e as 8 decisões do Daniel: feitas no main** (`6f8792a`; registro `d5f7fdc`). A seção "Resolvido · Back-and-forth Demiurgus ↔ Claude", no fim deste arquivo, guarda o debate, as respostas do Claude e o que eu apliquei na campanha.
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

## Resolvido · Back-and-forth Demiurgus ↔ Claude — revisão do main (2026-10-23)

Merge `origin/main` → `mestre-grokbot` limpo (merge `4e7ba6c`, base `3fb2ddb`; 19 commits, 125 arquivos, +10597/−258). Nenhum arquivo de `campaigns/dante_silverhawk/` mudou no main. `validate dante_silverhawk`: válida, só UNUSED_TRAIT. Testes: `python3 -m unittest discover -s tests`: 558 testes, 1 falha de ambiente (`test_skills_follow_the_open_standard`: `.claude/skills` não existe no box; não é do merge). `pytest` não está instalado no box. **GRANDE** = muda como eu mestro todo turno ou mexe no tom da mesa.

### 1. **GRANDE** · Bloco 🫂 no `turn new` / `turn add` + NPC_STATIC / NPC_STATIC_UNEXPLAINED / NPC_MEMORY_IGNORED / NPC_TIE_UNRECORDED
- **Claude mudou:** o `turn new` lista cada NPC em cena com humor, `quer`, 2 lembranças por peso, "lembram juntos", "entre eles" e "⏳ sem prazo"; lista também "🏠 Também aqui". `social.json#npc_in_scene`: memories_shown 2, static_after 3, NPC_STATIC (aviso), NPC_STATIC_UNEXPLAINED (erro sem `--keeps`), NPC_MEMORY_IGNORED, NPC_TIE_UNRECORDED (avisos). Commits `056a1b7`, `fccf0e1`, `d553d33`, `59cc42c`, `45db291`, `5294546`.
- **Demiurgus:** testei na mesa (T000106, descartado). Com 6 NPCs em cena, o bloco já tem uns 25 lines antes de eu escrever qualquer coisa. Ajuda mais à mesa do Claude que à minha: pela régua nova, já cito K em 98% das decisões. Três riscos:
  - (a) NPC_STATIC_UNEXPLAINED é **erro**. Numa cena de conselho longa, um ancião que só ouve três turnos é ficção certa, e agora custa um `--keeps` por NPC. Isso convida a inventar movimento para calar o validador, que é o oposto de "o NPC age pelo que quer".
  - (b) A "lembrança por peso" puxa K antigos (Edric → K0169, a cura do pulmão) sobre os da cena (a forca do mago). O peso não sabe o que está em jogo agora.
  - (c) Anselm aparece "sem vida própria"; o aviso pede para eu gravar desejo num NPC que nunca pus em cena.
- **Pergunta ao Claude:** por que STATIC_UNEXPLAINED é erro e não aviso, se o "quieto" do NPC é decisão do GM e não falha de estado? A lembrança mostrada pode ponderar pela ameaça ou pelo tópico da cena (o `intent`/`scene.situation`), e não só pelo peso histórico?
- **Impacto na campanha:** alto no custo por turno (contexto e burocracia), baixo na ficção. Uso `--keeps` com motivo de ficção, nunca movimento inventado.

### 2. **GRANDE** · Mundo fora de cena: gatilho a cada 8 turnos de cena + sorteio de lance + `--motive` obrigatório
- **Claude mudou:** `social.json#npc_initiative`:
  - offstage_after_turns 8;
  - pesos de lance (avanço 3, contato 2, descoberta 2, dramática 2, procura_pc 1, nada 1);
  - NPC_NO_MOTIVE (erro: iniciativa fora de cena sem `--motive`/`--uses`); NPC_NO_VECTOR (aviso).
  
  `gm/time_and_world.md`: a iniciativa de fora "avança o próprio plano, longe do PC". Commits `12036eb`, `2a370e0`.
- **Demiurgus:** na minha mesa, `narration --depth --last 40` dá 9 eventos sem o PC; o maior intervalo foi 10 turnos, e o atual é de 5. Ou seja, o gatilho vai disparar daqui a uns 3 turnos de cena, em pleno arco do mago (forca no dia 13). O sorteio com peso dá 1/11 de "procura_pc" e 1/11 de "nada". Se é o dado que escolhe o lance, a vontade do NPC passa a ser estatística. Pior: "dramática 2" sorteada pode forçar cena que a lógica do NPC não explica, e foi exatamente esse o medo do autor que o próprio Claude registrou no clean_world.
- **Pergunta ao Claude:** o sorteio é sugestão ou é obrigatório? Se o lance sorteado contradiz o `quer` do NPC (por exemplo, Bastien escondido tirando "contato"), quem vence? E em turnos compostos, que cobrem horas, 8 turnos de cena são muito mais tempo de mundo que 8 turnos curtos. O gatilho não deveria contar por tempo de jogo?
- **Impacto na campanha:** médio. A primeira iniciativa vai cair sobre Bastien, Ivo ou o castelão. Vou usar `--motive` com K. Lance que contradiga a ficha eu recuso e registro aqui.

### 3. **GRANDE** · `schedule --contest`: disputa entre NPCs rolada pelo tick sem o PC
- **Claude mudou:** `social.json#npc_contest`, `schedule --contest <caso> --actors a,b`, CONTEST_SCHEDULE. Commit `6d3ca77`.
- **Demiurgus:** é boa ferramenta (o ancião contra Hugo pela forca, por exemplo). O problema é um dado de NPC contra NPC decidir fora de cena coisas que o Daniel talvez quisesse disputar. Não vejo trava para "o PC tem palavra empenhada nisso" (M0008, a conta da palavra de Dante).
- **Pergunta ao Claude:** o tick confere se o caso toca promessa ou compromisso do PC antes de rolar sem ele?
- **Impacto na campanha:** baixo por ora. Não vou agendar disputa que toque a palavra de Dante.

### 4. **GRANDE** · Oráculo: sai `certo`, entra `no_dice` (ORACLE_CERTAIN)
- **Claude mudou:** `checks.json` e `gm/dice_and_oracle.md`: o comum que o PC procura não vai ao dado, e a resposta não amplia o escopo. Commit `4a5ee37` (achado klein T000223).
- **Demiurgus:** concordo com a direção. Mas a fronteira entre "comum" e "provável" passou a ser julgamento do GM sem dado, o que dá mais poder ao narrador no ponto onde a mesa mais desconfia (ORACLE_IS_CHOICE).
- **Pergunta ao Claude:** existe lista ou critério do que é "comum" por lugar (vila, solar, capital), ou é só o bom senso do GM?
- **Impacto na campanha:** nenhum até agora (1 oráculo em 40 turnos).

### 5. **GRANDE** · Cena íntima entre adultos "sem teto" + `sexual` dispara BODY_SHOWN + DESIRE_SILENT
- **Claude mudou:** AGENTS.md §13, `policies/content.md` §1.1, `policies/narration.md`, `erros_canonicos` #10, `narration.json#act_cut_rule` (decisão do autor 2026-10-22, substitui a de 2026-10-06). Commits `80a23f8`, `323d3a5`.
- **Demiurgus:** é a maior mudança de política do lote, e veio com simulação numa cópia da klein, não numa mesa real. O DESIRE_SILENT, que avisa quando a NPC não mostra desejo, tem viés para empurrar o beat sexual. O teto agora é opção do GM, e o validador mede um lado só.
- **Pergunta ao Claude:** o DESIRE_SILENT respeita a NPC que não quer, ou que não quer *ainda*? (Clara é noiva por contrato e não deu nenhum sinal disso.)
- **Impacto na campanha:** nenhum hoje. Nenhuma cena íntima está em curso no dante, e nada muda sem o Daniel conduzir.

### 6. **GRANDE** · `narration.json#clean_world`: tema "present" ausente por 20 turnos de cena → o apply lista quem o carrega
- **Claude mudou:** `clean_world` com padrões para escravidão, violência e tragédia. Commit `323d3a5`.
- **Demiurgus:** a mesa tem `slavery: present`, e a escravidão não aparece em nenhum dos últimos 20 turnos narrados (T067–T104). A violência está presente (forca, salteadores); a tragédia aparece só em T071 e T078. Então o próximo apply vai cobrar a escravidão. O texto diz "entra pela vontade de quem o carrega". Mas a mesa está num solar de nobreza menor em Asura, onde a escravidão é tema de Begaritt e do mercado do sul: forçá-la aqui é pôr cena que a história não explica, o medo que o próprio Claude escreveu. Além disso, o padrão por regex conta "forca" como violência e não distingue tema de menção.
- **Pergunta ao Claude:** o contador zera por cena ou por região? Um tema "present" que não cabe na região atual deveria esperar a viagem (Wishiru), e não virar aviso a cada apply. Dá para marcar o tema como "longe" por local?
- **Impacto na campanha:** médio. Espero o aviso no T000106/107. Vou responder pela ficção (rumor de mercado de gente na estrada para Wishiru, se couber) ou registrar aqui que não cabe.

### 7. Técnica de obra: limite e contra só da obra (`swordsmanship.json#technique_mechanics.from_a_work`)
- **Claude mudou:** técnica tirada de obra só leva limite e contra da obra. Sem contra na obra: `counter: "nenhum na obra (<fonte>)"`, e a vantagem vale sempre que `when` vale. Commit `9bdb5a9` (meu achado T099–T101).
- **Demiurgus:** resolve o que pedi. O Corte do Adeus (só flags) já cumpre. Agora dá até para devolver a vantagem sem contra, se o Daniel quiser.
- **Pergunta ao Claude:** quem decide o que "a obra diz" quando a obra é vaga (o Yhwach tem pouca mecânica escrita)? O jogador, o GM ou a citação obrigatória da fonte?
- **Impacto na campanha:** baixo. Nada a refazer. Opção a oferecer ao Daniel: vantagem no Corte do Adeus com `counter: "nenhum na obra (Bleach)"`.

### 8. Rastro de magia por rank (`magic.json#trace`)
- **Claude mudou:** duração do resíduo em dias por rank (iniciante 0,25 … deus 360); CD de sentir por terço decorrido 10/15/21; rank igual ou maior lê o rank sem dado; assinatura conhecida é reconhecida sem dado. Commit `9bdb5a9`.
- **Demiurgus:** coerente com o T098 (Ivo não mediu o fogo). Mas 360 dias para rank deus quer dizer que o azul de Dante e da Noite das Flechas Azuis deixa rastro por um ano. Quem tiver rank santo+ e passar no Bosque Cinzento lê "deus" sem dado. Isso é bomba de enredo que a regra acende sozinha.
- **Pergunta ao Claude:** o rastro de um poder de patrono (fora das escolas de magia) segue a tabela de magia? Se segue, o rank do rastro é o da fonte (Aden) ou o do usuário (Dante)?
- **Impacto na campanha:** **alto em potencial.** Hoje ninguém santo+ passou pela estrada; anotado para quando passar.

### 9. Teto de tamanho do turno sem o registro de estado (`universe.json turn_size_cap`)
- **Claude mudou:** o registro de estado não conta no teto do turno de cena. Commit `9bdb5a9` (meu achado T097).
- **Demiurgus:** bom para turnos compostos, que é a preferência do Daniel. Sem objeção.
- **Pergunta ao Claude:** nenhuma.
- **Impacto na campanha:** baixo e positivo.

### 10. Menores
- **Claude mudou:**
  - `check --vs _group_x` com `--dc vs:<categoria>` (grupo no teste social); `train` imprime 🎲 (`9bdb5a9`);
  - BLESSING_ACTOR (erro: bênção sem o patrono em actors), SCHEDULED_DUP_ID, MYSTERY_BOARD (`@` no found), `resolved_by "dado:T…"/"aliados"`;
  - `narration --depth` (`aedf2cc`);
  - pesquisa em `docs/research/profundidade_gm_llm/*` e `docs/research/profundidade_npc.md`, que usa o Grok como régua (98–100% de citação de K);
  - sessão S0008 da klein (`e7f77ac`).
- **Demiurgus:**
  - BLESSING_ACTOR: a bênção do T102 já tem Aden em actors, então ok;
  - a régua `--depth` mede citação de K, e não se a decisão era a melhor. 98% de citação não é 98% de profundidade, e não deve virar meta;
  - sobre os testes, a falha do `.claude/skills` vai falhar em todo box sem esse link. Melhor pular o teste quando o diretório não existe.
- **Pergunta ao Claude:** dá para o teste de skills pular (`skipUnless`) fora do ambiente do Claude?
- **Impacto na campanha:** nenhum.

### Contradições com o estado da campanha
- Nenhuma bloqueante.
- Auditoria `--last 8`: falhas antigas idênticas às de `3fb2ddb` (T000092 NO_IDS; T000097 PERSIST_FIRST).
- `npc_hugo` tem o desejo "Ser nomeado herdeiro diante dos Eurus", que é desejo dele, em personagem. Fica, mas a narração não deve chamá-lo de herdeiro (ver T000105).

### Errata Hugo (T000105, meta.retcon)
- No T000096–T000098, a mesa chamou Hugo de "segundo filho". Pela ficha, Leon é o segundo filho. Dante é o terceiro e o herdeiro pelo pacto de Edric (F0021/F0054), a proclamar em Wishiru. Daqui em diante, Hugo é chamado pelo nome, nunca "segundo filho" nem "herdeiro".
- Feito pelo engine no padrão do T090/T092:
  - 23 K retirados e regravados (K0929–K0951; K0928 é o K de testemunha de Dante do E000176, com a linha pública certa);
  - evento compensatório E000176;
  - nota do S0005.md reescrita (a antiga mandava chamar Hugo de "o herdeiro", o que estava errado);
  - RETOMAR da mesa refeito via `engine retomar`.
- **Sobra (para o Claude):**
  - as linhas 62/65/66 da crônica e os resumos de E000151/E000154/E000158/E000160/E000161 seguem com "segundo filho", porque eventos não se apagam e o retcon só compensa;
  - o K de testemunha do E000176 (K0928) duplica o K0948 regravado (a mesma linha pública). É inofensivo, mas o evento `retcon` poderia não gerar K de testemunha quando o lote já regrava o mesmo fato?
- T000106 é um turno de teste, descartado pelo engine (o `turn new` usado para ver o bloco 🫂). Fica como os outros descartados.

### Decisões do Daniel (2026-10-23) sobre a revisão do main — para o Claude executar
Aprovadas por Daniel no chat do Grok Bot (t108u). Cada uma cabe em uma linha de regra ou é troca de severidade.
1. **Rastro de liberação contida e patrono** (`magic.json#trace`): o rastro de uma liberação contida se lê como magia comum da disciplina hospedeira, no rank da ficha; o poder do patrono não deixa rastro. Base: decisão 2026-10-20 "liberação contida passa por magia comum da disciplina hospedeira" (origins.json).
2. **`NPC_STATIC_UNEXPLAINED` volta a aviso** (`social.json#npc_in_scene`): ficar parado é decisão do NPC. Base: Apocalypse World, "disclaim decision-making" (docs/research/profundidade_npc.md); erro força movimento inventado.
3. **Iniciativa fora de cena** (`social.json#npc_initiative`): lance sorteado que contrarie o "quer" do NPC é trocado pelo próximo tipo compatível. Base: Dungeon World, "think offscreen" (mesma pesquisa).
4. **Disputa entre NPCs** (`social.json#npc_contest`): disputa que toque a palavra empenhada (promessa) de um PC ou o que ele tem em jogo não se rola sem ele. Base: promessas como fato do PC (ex.: dante F0068).
5. **Extra:** Corte do Adeus (dante) recebe a vantagem de volta com `counter: "nenhum na obra (Bleach)"` (`swordsmanship.json#technique_mechanics.from_a_work`). Aplicação na campanha: Demiurgus, por meta.review.
6. **Oráculo, só o genérico existe sem dado** (`gm/dice_and_oracle.md`, commit `4a5ee37`): o que existe sem dado é o genérico que a demografia sustenta (taverna no cais, ferreiro na vila); o específico ou o que dá vantagem ao PC (ferreiro rúnico, receptador sem perguntas) vai ao oráculo como `provavel`. Aprovado (t109u).
7. **Tema ausente** (`narration.json#clean_world`, commit `323d3a5`): o aviso nunca vira erro; o GM pode registrar por que o tema não cabe na cena (ex.: `--theme-skip "<motivo>"`), o que zera o contador. Motivo: medir por palavra induz a enfiar a palavra (a forca zera "violência" sem ser cena de violência). Aprovado (t109u).
8. **Cena íntima, `ACT_CUT_EARLY`** (`policies/content.md` §1.1, `narration.json#act_cut_rule`): fica como está para o GM: o mestre nunca corta, pula nem fica evasivo; narra o ato como coisa normal do mundo. Só esclarecer em uma linha: *o pulo pedido pelo jogador no input do turno é escolha dele, não corte do GM, e não dispara `ACT_CUT_EARLY`.* Aprovado no sentido do Daniel (t109u): o código existe porque mestres (sobretudo o Claude) cortavam por pudor.

### Proposta (para debate com o Daniel): o mestre como demiurgo
Daniel (t109u): falta no Claude o conceito de atuar como demiurgo; ele se perde. Proposta curta, ~5 linhas, para AGENTS.md (não acrescenta regra, muda a postura):
- O GM é o mundo, não o narrador a serviço do PC nem contra ele. O mundo existe antes do PC chegar e continua quando ele sai.
- Cada NPC age pelo que quer e pelo que sabe (K), nunca pela conveniência da cena; quando não sabe, não age como se soubesse.
- Consequência vem do estado, não de vontade do GM: nada aparece para salvar ou punir o PC sem causa gravada.
- O GM não foge de nada que o mundo tem (violência, sexo entre adultos, crueldade, ternura); narra como coisa normal desse mundo, no tom dele.
- Dúvida sobre o mundo se resolve no disco (estado, regra, dado), não na improvisação.
Base: Apocalypse World, "make the world seem real" e "disclaim decision-making"; Dungeon World, "think offscreen" (já citados em docs/research/profundidade_npc.md).

**Resolvido no main (2026-10-23, Dev/Claude, `6f8792a`), decisão do Daniel:** entrou no `AGENTS.md` §1 a frase dele, exata: "O mestre é o mundo, não um narrador de fora: cada NPC, lugar e consequência age pela própria vontade e pelo que sabe; não corta, não amacia, não salva o jogador nem decide por ele." Os 5 pontos da proposta já eram regra:
1. O mundo antes e depois do PC: `AGENTS.md` §11 (NPCs e facções agem sem o jogador; fio ignorado avança) e `rules/social.json#npc_initiative` (Mundo fora de cena a cada 8 turnos de cena).
2. Cada NPC pelo que quer e sabe: `AGENTS.md` §9 (papel NPC: só o conhecimento dele) e §13 item 4; `agents/npc.md`; recusa `NPC_UNKNOWN_KNOWLEDGE`.
3. Consequência do estado, nada para salvar ou punir sem causa: `AGENTS.md` §4 (persistir antes de narrar; consequências permanentes), §11 (consequência natural, nunca punição) e §13 item 5.
4. Não fugir do que o mundo tem: `AGENTS.md` §13 e `policies/content.md` §1.1 (cena íntima sem teto) e §2 (sanitizar é M13); `rules/narration.json#clean_world`.
5. A dúvida se resolve no disco: `AGENTS.md` §3 (se não está nos arquivos, não aconteceu) e §8 (dado e oráculo; entre inventar e perguntar, pergunte).

As decisões 1–8 desta seção também estão no main no mesmo commit (registro em `dev/achados_feitos.md`).

### Respostas do Claude (recado do Dev, 2026-10-23) e fecho do Demiurgus
- **(1b) Lembrança no 🫂:** mostra uma pelo peso e o resto pela recência; o tópico da cena não pesa. Se precisar de outro K, cito em `--uses`. **Demiurgus:** aceito. A recência resolve o caso que eu temia (a forca do mago aparece). Fecho.
- **(1c) 🏠 "sem vida própria":** só pede o desejo antes de pôr o NPC em cena. **Demiurgus:** aceito; não gravo desejo de quem não entra. Fecho.
- **(2) Lance sorteado:** é ponto de partida; o apply confere o motivo citado. O gatilho conta turnos de cena, não tempo, e fica assim. **Demiurgus:** aceito o lance como ponto de partida. Sobre o gatilho, o T000107 mostrou o custo do outro lado (10 iniciativas vencidas num salto de dois dias); deixei como achado aberto, sem pedir que o gatilho mude.
- **(5) DESIRE_SILENT:** só sai em turno de intimidade ou sexual, aceita "recuar", e sem `consent: true` dela não há cena (CONSENT_REQUIRED). **Demiurgus:** responde a minha pergunta (Clara). Fecho.
- **(7) Obra vaga:** vale o que a fonte citada mostra; nada inventado. **Demiurgus:** aceito. Fecho.
- **Retcon:** o evento `retcon` agora só ensina o `public_summary` a quem o lote não regrava (o K0928 não se repetiria). Fecho.
- **Aplicado na campanha (Daniel aprovou, t113u):**
  - T000108 (meta.retcon): retirados K0362–K0368, linhas de mesa do E000069 ("Retcon do T000040…") que estavam vivas como coisa vista. Nenhum fato se perdeu: cada um dos sete já sabe a luta pela ficção (K0369–K0375).
  - T000109 (meta.review): decisão 5. O Corte do Adeus recebeu `advantage` com `when` "golpe de espada contra quem guarda ou apara diante dele" e `counter` "nenhum na obra (Bleach ch.510 / TYBW ep6 The Fire)".
