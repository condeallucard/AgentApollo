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

## Abertos

> **Daniel fará as atualizações em 19/10; continuar anotando.**

- 2026-10-19 · dante_silverhawk T000021 · **Linhas de dado no meio da prosa (preferência nova do jogador).** O jogador pediu
  🎲/🔮/⚙️/✨/🤝 no ponto exato em que acontecem, na ordem da história, nunca agrupadas no fim: o 🔮 antes do trecho que ele
  decide, o ✨ onde o poder dispara, o 🤝/📣 onde o ganho acontece; e o menu em linhas numeradas simples, fora de bloco de
  código. Gravado no `narration_dna`. Sugestão: levar a `policies/narration.md` §6 (hoje "linhas do engine depois da prosa e
  antes do menu" é o que o DNA dizia) e a auditoria `narration` cobrar a posição (linha 🔮 antes do parágrafo que cita o
  resultado; nenhuma linha de dado colada ao menu quando há mais de uma) e o menu fora de bloco de código.
- 2026-10-19 · dante_silverhawk T000021 · **Ficha nova copiada de molde herda a CA.** Criei o padre Anselm (improviso da fala
  de Leon) a partir da ficha do Otto; a CA 12 veio junto e o `AC_UNSOURCED` só avisou (o `apply` passou); corrigi num meta
  (T000022). Sugestão: `op create` de ficha recalcular a CA derivada (ou recusar com o valor certo na mensagem).
- 2026-10-19 · dante_silverhawk T000021 · **`turn add` com pedaço solto na linha de comando.** `turn add <camp> 'op set …'`
  falhou ("invalid choice") porque o pedaço inteiro virou um argumento só; só o `@arquivo` funciona. Sugestão: aceitar um
  pedaço entre aspas, ou dizer na mensagem que se usa `@arquivo`/stdin.
- 2026-10-19 · dante_silverhawk T000020–T000022 · **Iniciativa de NPC não marcada.** O `apply` do T000022 avisa 6 turnos de
  cena sem iniciativa, mas Leon agiu por conta própria no T000020 (cumpriu a agenda e perguntou) e no T000021 (pediu "um
  pedaço só"); eu não pus `--initiative` no `npc`. Erro meu; o próximo turno marca. Sugestão: o aviso lembrar que um NPC
  que puxa o assunto ou pede algo é iniciativa e mostrar o último `npc` sem a marca.
- 2026-10-19 · dante_silverhawk T000023 · **Linha 🔮 sem o d100 reprova a auditoria.** Escrevi
  `🔮 Oráculo (improvável): há alguém no corredor da biblioteca? Não` no turno; o `narration` (ROLLS) procura o total (85)
  numa linha 🎲/🔮 e marcou D000006. No `dev/grokbot_turno_atual.md` a linha já leva `d100 85 → não`; no turno fica só o
  registro. Gravei o formato no `narration_dna`. Sugestão: dizer em `policies/narration.md` §6 que a linha 🔮 leva o d100
  (hoje só a auditoria sabe).
- 2026-10-19 · dante_silverhawk T000023–T000024 · **Turno encadeado sem menu.** O jogador pediu "ir para a próxima coisa":
  o T000023 (biblioteca) emenda no T000024 (tarde) na mesma narração, e o menu do T000023 nunca vai ao jogador. O engine
  exige menu no turno de cena e a auditoria marca MENU (80%). Gravei um menu plausível que não foi mostrado. Sugestão:
  `menu --chained T…` (ou `set menu.chained true`) para o turno que emenda no seguinte, e a auditoria aceitar.
- 2026-10-19 · dante_silverhawk T000023 · **`SUMMARY_MAY_LEAK` ainda dispara no visível.** O evento 0 só diz o que Dante fez
  e o que se ouviu na sala; o aviso dispara porque Leon deduziu no mesmo turno. Fica como aviso.
- 2026-10-19 · dante_silverhawk T000024 · **Onde fica o PC no salto pedido.** "Ir para a próxima coisa" não diz onde Dante
  passa as horas; pus nos aposentos (lugar neutro, sem ação nova) para a cena seguinte (Greta vem a ele). Sugestão: uma linha
  em `gm/turn.md` sobre salto pedido pelo jogador: o PC fica no último lugar ou nos aposentos, sem ação inventada, e o mundo
  vem a ele (agendados e iniciativas).
