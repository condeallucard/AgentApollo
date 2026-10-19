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

## Abertos

> **Daniel fará as atualizações em 19/10; continuar anotando.**

- 2026-10-18 · dante_silverhawk T000014 · **`cast` de cura imprime dano.** As duas curas saíram com "dano 4d8 × 2.5" e o tamanho
  de devastação ("varre uma praça"), que não servem para cura; só a segunda linha 📐 trouxe a escala da `healing_table`. E o gasto
  da Coleta de Mana Pura (×0,5) entrou na cura silenciosa e não na encantada. Sugestão: `cast` de cura/desintoxicação sem a linha
  de dano e com a escala de cura; conferir se o ×0,5 da Herança vale com canto.
- 2026-10-18 · dante_silverhawk T000014 · **Sono no mesmo turno do gasto não recupera mana.** Cura (−60) e sono (`time.rest`, 6 h)
  no mesmo turno: o `recovery_due` olha o estado de ANTES do turno (cheio), então não listou a recuperação, e a narração dizia mana
  cheia. Corrigi num turno meta (T000015, +60, `magic.json#recovery.full_sleep`). Sugestão: o descanso declarado no fim do turno
  (`time.rest`) recuperar o gasto feito antes dele no mesmo turno, ou avisar "gasto antes do descanso, recupere".
- 2026-10-18 · dante_silverhawk T000014 · **`TURN_LARGE` com rolagem já anexada.** O jogador mandou quatro ações (pedido, feitiço,
  mão, sono). O aviso manda dividir, mas o oráculo (d100) e os dois `cast` já estavam no T000014: descartar para dividir seria
  rolar de novo. Apliquei com 19 KB. Sugestão: `turn split <T> --from-piece N` (move pedaços para um turno novo sem perder as
  rolagens), ou o aviso sair no `turn new` quando o `input` tem várias ações.
- 2026-10-18 · dante_silverhawk T000016 · **`npc --agent-state` substitui a lista `reflections`.** A reflexão de Edric do T000009 sumiu
  quando o T000016 gravou a nova (o merge troca a lista). Devolvi as duas no T000017 (`op set … reflections`). Sugestão: `reflections`
  (e talvez `intentions`) por append no `--agent-state`, ou uma flag `--append`.
- 2026-10-18 · dante_silverhawk T000017 · **Gancho de fio desatualizado.** O `hook` do fio da sucessão dizia "Edric esconde uma tosse
  com sangue" depois da cura; atualizei por `op set`. Sugestão: o `validate` (ou o fechar) lembrar de rever `hook` de fio cujo fato
  citado mudou (difícil de automatizar; talvez só listar os ganchos no `session review`).
- 2026-10-18 · dante_silverhawk T000018 · **Raio do som dos poderes sem regra.** Decisão do autor: coro e sino são ouvidos
  por todos na área do poder (retcon do T000014 no T000018; Edric ouviu). Gravei no `narration_dna` (área = área do poder,
  volume pelo tamanho). Sugestão: uma linha em `policies/narration.md` ou nas regras de herança/patrono (som de poder herdado =
  área do efeito; volume pela escala; ninguém fora da área ouve), para outras mesas com trilha sonora de poder.
- 2026-10-18 · dante_silverhawk T000020 · **Oráculo rolado sem `--turn`.** Rolei o oráculo da Clara antes de criar o
  T000020; o engine aceitou sem anexar e sem aviso (d100 39, sim; usei o resultado e o citei na `resolution`). Sugestão:
  com turno proposto aberto, `oracle`/`check`/`cast` sem `--turn` avisam (ou anexam ao proposto).
- 2026-10-18 · dante_silverhawk T000020 · **`ORACLE_IS_CHECK` em pergunta de fato.** "Há criados ou guardas no pátio que
  veem e ouvem o treino" caiu pelo verbo "veem"; reescrevi como "Há criados ou guardas no pátio durante o treino". Falso
  positivo leve: "há … que veem" é fato do mundo. Sugestão: não disparar quando a pergunta começa com "há/existe".
- 2026-10-18 · dante_silverhawk T000020 · **Bênção do patrono: sintaxe.** O `PATRON_STINGY` pede "evento com 'blessing'",
  mas `event … --blessing` não existe; o certo é `--extra '{"blessing": {…}}'`. Sugestão: o aviso mostrar a sintaxe, ou
  aceitar `--blessing pequena:"…"` no montador.
- 2026-10-18 · dante_silverhawk T000019–T000020 · **Erros do `know` sem os valores válidos.** `--confidence 0.8` →
  "confidence inválida" (vale high/medium/low); `--source read` → "source inválida" (vale witnessed, told, rumor, canon,
  deduced, document, magic). Sugestão: a mensagem listar os valores aceitos.
- 2026-10-18 · dante_silverhawk T000020 · **Auditoria da narração não cobra 🎲/⚙️.** Turno com dois oráculos e um `cast`
  anexados, `narrative` sem as linhas 🎲/⚙️ (erro meu: entraram só no `dev/grokbot_turno_atual.md`), e `narration` deu
  100%. Sugestão: com rolagem anexada, a auditoria exigir ao menos uma linha 🎲/⚙️.
- 2026-10-18 · dante_silverhawk T000020 · **Quanto renome vale uma liberação vista?** O `[MANA]` exige fama no mesmo
  turno, mas não há tabela de quanto: pus +3 em Vila Alva (15 → 18; três criados e uma hóspede, liberação pequena,
  rumor de cozinha). Sugestão: faixa por testemunhas × tamanho da liberação em `social.json#fame`.
- 2026-10-18 · dante_silverhawk T000019 · **`SUMMARY_MAY_LEAK` no que é visível.** Os eventos 0 e 2 só citam o que se viu
  e ouviu (Isolde diz "então ele escolheu" em voz alta; Greta olha para Dante), mas o aviso dispara porque a mesma turma
  deduziu algo no turno. Ficou como aviso. Sugestão: só avisar quando o `summary` repete o texto do conhecimento deduzido.
- 2026-10-18 · dante_silverhawk T000020 · **Erro meu: `--chant nome` sem fala do PC.** Rodei o `cast` da espada com
  `--chant nome`, mas o jogador não disse o nome e a narração não põe fala nova na boca de Dante. Efeito e custo não
  mudam (rank Iniciante, ×1, 5 mana), então ficou só o registro errado. Sugestão: o `cast` com `--chant` cobrar o texto
  do canto no `input` do turno (para o PC) ou avisar quando não houver.
