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

- 2026-10-19 · T000030–T000031 · O som dos poderes vinha sempre como coro com sino (a regra de `origins.json#heritage.sound` só fala do coro e da escala), e o jogador pediu variedade. · Sugestão: pôr em `heritage.sound` uma cláusula de 'variedade': o som muda com o tipo do poder e com a escala, e o sino fica para o sagrado e o grande. A paleta concreta fica na DNA da mesa (`campaigns/dante_silverhawk/memory/narration_dna.md`; fontes em `campaigns/dante_silverhawk/gm/research/quincy_visual.md`). Não mexi no universo.
- 2026-10-19 · T000031 · SUMMARY_MAY_LEAK no evento @2: o resumo só tinha o que foi dito em voz alta na sala (a dedução foi falada em cena), mas o aviso dispara mesmo assim. · Sugestão: o aviso podia aceitar `--public-summary` igual ao summary, ou um sinal de "visível", para não virar ruído.
- 2026-10-19 · T000031 · Uma bênção oferecida num turno (T000029) e aceita em outro não tem um pedaço próprio: gravei o aceite como evento mais `schedule`. · Sugestão: um campo `blessing.accepted` (ou `event --extra '{"blessing":{"accepted_from":"E…"}}'`) para fechar a oferta.
- 2026-10-19 · T000030 · `op set pc_dante profile.social_category` passou e o validate ficou limpo, mas o motor não diz se o ofício do PC, sem antecedente, é decisão do jogador ou do GM. · Sugestão: anotar em `docs/state_format.md` que, sem o sim do jogador, ele vale comum, e que a escolha se registra em meta.config.

- 2026-10-19 · (sistema) · **Sem lugar documentado para material de campanha que não é estado:** pesquisa de referência, rascunho e a narração do turno para o jogador. Eu punha tudo em `dev/grokbot_*`, o que prende `dev/` a uma campanha. Movi para `campaigns/dante_silverhawk/gm/` (`turno_atual.md`, `research/`, `criacao/`; `git mv`, com histórico). O registro aplicado do T000001 ainda cita `dev/grokbot_sessao0_proposta.md` (turno selado; o arquivo está em `gm/criacao/`), e `docs/research/grokbot_sessao0.md` e `dev/achados_feitos.md` citam os caminhos velhos (são do Daniel, não mexi). · Sugestão: em `docs/state_format.md` (e na skill de turno), declarar `campaigns/<id>/gm/` como pasta livre do Mestre, ignorada pelo engine, com `turno_atual.md` (narração) e `research/`; e uma linha em AGENTS.md §16: "material preso a uma campanha não vai para `dev/`".

- 2026-10-19 · dante_silverhawk T000033 · **Lembrete de agendado dispara no meio da cena que vem antes dele.** As duas agendas marcadas para "depois do jantar" (`--at noite`) viraram "📅 agora, com o PC no lugar … jogue-a" no apply que abriu o jantar (18:35), com o jantar ainda em curso e o PC numa decisão. · Sugestão: aceitar no `schedule` uma âncora relativa (`--after E…` ou `--after "jantar"`), ou um período "depois do jantar"; ou o lembrete dizer "vence nesta noite" até a cena âncora terminar.
- 2026-10-19 · dante_silverhawk T000033 · **`npc --uses` não acha a fonte quando o conhecimento do NPC veio de um evento que ele só testemunhou.** Citei K0245 (que era de pc_dante) para Clara; o erro foi meu, e a mensagem disse de quem era, o que ajudou. · Sugestão: o `turn add` podia sugerir o K equivalente do próprio NPC (mesmo evento) em vez de só recusar.

- 2026-10-19 · dante_silverhawk T000034 · **SCH marcado `done`+`reminder` antes da cena jogada.** SCH0008/SCH0009 já estavam `done` desde o apply do T000033 (o jantar entrou em `noite` às 18:35); joguei as cenas neste turno sem pedaço que “cumpra” o lembrete. · Sugestão: o lembrete não deveria marcar `done` até o turno que narra gravar o evento (ou um `schedule --fulfill SCH…`).
- 2026-10-19 · dante_silverhawk T000034 · **SCH0001 (Ivo pede treino) ficou órfão.** Ivo pediu no jantar (T000033); marquei `done` à mão com `op set`. · Sugestão: ao cumprir uma intenção de NPC que replica um `schedule`, o `npc --initiative` (ou um `--fulfills SCH…`) fecharia o agendado.

- 2026-10-19 · dante_silverhawk T000029/T000033 · **Erro meu (GM): Aden com gestos de mão e olhos abertos.** Aden é «o Rei Sem Mãos» (mangas vazias, olhos sempre fechados); eu narrei «mãos atrás das costas», «tira as mãos das costas» e olhos que viram o rosto. Sem retcon (o jogador não pediu). · Correção local: restrição explícita em `memory/narration_dna.md` §Patrono. · Sugestão de sistema: cada NPC (e o patrono) ter `profile.physical_constraints` / «descrição fixa» (ex.: sem mãos, olhos fechados) e o `rpg-npc-act` / `rpg-patron` / o recap superficiá-la no contexto, para o GM não derivar.

- 2026-10-19 · dante_silverhawk T000035 · **Blut Vene «levemente ativo» dormindo × O Sono do Pai.** O jogador pediu manter a barreira ao dormir pouco; a maldição da ficha (`barrier_off_when: dormindo`) e o Sono do Justo (sono fundo) vencem: barreira cai até acordar. Apliquei a ficha, sem improviso de custo/mana. · Sugestão: na criação/recap, avisar com uma linha quando o PC tentar contornar a própria maldição («a ficha já decide»).
- 2026-10-19 · dante_silverhawk T000035 · **ORACLE_IS_CHOICE em «Hugo sai esta noite?»** — certo: é decisão de NPC. · (só registro: o aviso ajudou.)

- 2026-10-19 · dante_silverhawk T000035/T000037 · **Erro meu (GM): Blut Vene narrado visível em repouso.** A paleta (confirmada pelo jogador) diz: invisível salvo onde o golpe bate. Eu escrevi «rede azulada sob a pele» quieta/sempre ligada à vista. Sem retcon. · Correção: daqui em diante só aparece no ponto de impacto.

- 2026-10-19 · dante_silverhawk T000038 · **Erro meu: turno aplicado vazio.** (segundo caso depois do T000027.) `turn add` recusou o lote (K0300 errado no `--uses` do Ivo) e mesmo assim rodei `apply` no T000038 sem pedaços. Sem retcon; a cena do treino vai no T000039. · Sugestão: o `apply` recusar turno sem `resolution`/`narrative` em tipo scene (ou o encadeamento `add && apply` não mascarar recusa com exit 0).

- 2026-10-19 · dante_silverhawk T000039 · **Jargão de regra vazou na prosa e no menu** («forma Iniciante», «Água Santo», nomes de rank). O jogador pediu prosa limpa; mecânica só nas linhas ⚙️/⚖️/✨. · Corrigido no `gm/turno_atual.md` e no narrative do T000039 (reseal).
- 2026-10-19 · dante_silverhawk T000040 · **Blut Vene barra antes da esquiva.** O jogador preparou aparar/esquivar para esconder a barreira; o engine (`attack`) barra pelo always-on e as veias aparecem no impacto — Ivo e a galeria viram. · Sugestão: opção de «esquiva prioritária» / `--prefer-dodge` quando o PC quer evitar o contato da barreira (ou aviso no recap: always-on mostra veias se o golpe chega).
- 2026-10-19 · dante_silverhawk T000040–T000043 · **BUG DE ENGINE (alta) + DECISÃO do jogador (t40u/t41u).** `attack` resolve `always_on_barrier` antes de escala, rolagem e reação (`engine/checks.py` ~L897–917). · **Ordem aprovada:** escala → rolagem de acerto → reação (aparar/esquiva) → barreira só no que pousa. · **Limiar de escala (Daniel):** atacante **exatamente 2 ranks abaixo** → ainda rola d20 **com desvantagem**; **20 natural acerta**; a barreira do alvo para o golpe e **as veias aparecem** onde bateu. Atacante **3+ ranks abaixo** → narrado, **sem dado**. Daniel vai varrer os consumidores de `scale_resolution` (`rules/ranks.json`, `engine/checks.py` scale/check/attack) para encaixar o limiar sem quebrar outros usos. · **Notas do GM:** (a) a escala também governa testes contra CD fixa (ex.: desarme/derrubar), não só ataques — esclarecer se a desvantagem de 2 ranks vale aí também; (b) simetria: deve valer nos dois sentidos (PC abaixo do NPC também); (c) **ainda em aberto:** a reação preparada (esquiva/aparar) ainda rola contra esse 20 natural? Recomendação do GM: **sim** — o crítico garante que o golpe *chega*, não que *pousa* (a reação ainda tenta; se falhar, a barreira para e mostra veias). · **T000040:** o `1d20 = 20` (D000010) caiu num vão de **3 ranks** (Intermediário vs Rei), sob a regra provisória; Daniel **manteve** o resultado (sem retcon). · **Não alterei o engine.**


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

## Abertos

> **Daniel fará as atualizações em 19/10; continuar anotando.**

- 2026-10-19 · dante_silverhawk T000027–T000028 · **Erro meu: turno meta aplicado vazio.** Rodei `turn add … && apply` com
  `| grep -v` no meio; o `turn add` recusou o lote (`campaign.json` é do engine; o certo é o campo `config`), o `grep` deu
  sucesso e o `apply` gravou o T000027 sem nenhuma mudança. Refiz no T000028 (`set config`). Sugestão: o `apply` recusar
  (ou pedir `--empty`) turno sem pedaço nenhum, que é quase sempre lote recusado.
- 2026-10-19 · dante_silverhawk T000028 · **`set config` mescla raso.** Para somar uma perícia a
  `config.background.domain_skills`, `set config '{"background": {"domain_skills": …}}'` caiu em BACKGROUND_REQUIRED: o
  merge troca o objeto `background` inteiro. Mandei o `background` completo. Sugestão: merge profundo nos dicts do
  `config` (ou dizer na mensagem que é raso e pedir o objeto inteiro).
- 2026-10-19 · dante_silverhawk T000029 · **`--uses` não aceita o conhecimento que o próprio turno grava.** Quis citar no
  `npc npc_aden` o `know` que o mesmo lote cria (o que ele viu de Greta); o id ainda não existe e um id chutado caiu em
  outro dono. Tirei o `--uses`. Sugestão: `--uses @k0` (o n-ésimo `know` do lote), como `@0` nos eventos.
