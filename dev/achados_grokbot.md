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

## Abertos

> **Daniel fará as atualizações em 19/10; continuar anotando.**

- 2026-10-18 · dante_silverhawk T000011 · **Sintaxe do `memory.amend` no README falha.** `set memory.amend --append '{"id": …}'`
  (engine/README.md) deu `BAD_OP: memory.amend: append exige lista`; passou com `set memory.amend '[{"id": "M0003", "note": …}]'`.
  Sugestão: o `--append` aceitar objeto (como em `memory.persistent`) ou o README trazer a forma de lista.
- 2026-10-18 · dante_silverhawk T000011 · **`op remove` não tira chave de objeto.** Para trocar `locked` por `locked_until`,
  `op remove pc_dante "abilities.traits[id=usurpacao].locked"` deu `remove exige lista e 'match'`. Troquei o traço inteiro com
  `op set … "abilities.traits[id=usurpacao]" --from arq` (nota da trava foi para `source`). Sugestão: `op unset <alvo> <caminho>`.
- 2026-10-18 · dante_silverhawk T000011 · **Rumor antigo: -1440 e não -1460.** O calendário tem 360 dias por ano
  (`calendar.json#days_per_season` 90): quatro anos = 1440. A Noite das Flechas Azuis não tem dia gravado (E000001 é o
  registro da criação, dia 162000). Sugestão: o feito de antes (`happened`) levar o dia, para `--since` usar.
- 2026-10-18 · dante_silverhawk T000012 · **A CD social nova cai uma faixa e a escala dispensa o dado contra a elite.** Persuasão
  contra Edric: CD 16 = 10 + CAR 14 (+2) + elite_mortal (+4). O `check` mede a faixa da tarefa pelo NÚMERO da CD: 16 cai em
  "profissional treinado" (14–17), e o CAR 24 do Dante fica 2 faixas acima → sucesso automático, com sobra. No T000006, Clara
  (elite_mortal pela natureza, CD 15) contava como faixa 2 e rolou. Com a regra nova, nenhum mortal de elite com CAR até 15
  (CD ≤ 17) resiste ao Dante no social; só ofício "mente treinada" (+6) ou CAR alto fazem rolar. Segui o engine. Sugestão: a
  faixa da tarefa social vir do ofício (`social_category` → `task_bands.social`), não do número, ou o autor confirmar que o
  CAR 24 deve mesmo atropelar a elite mortal (é "herói de era").
- 2026-10-18 · dante_silverhawk T000012 · **`TURN_LARGE` por fala longa do jogador.** A fala do Dante (≈ 900 caracteres) entra
  três vezes: `input`, `events[].summary` e `narrative`; o turno ficou em ~16 KB mesmo enxugando `resolution`. Apliquei com o
  aviso. Sugestão: `TURN_LARGE` não contar o `input`, ou o resumo do evento citar a fala por referência.
- 2026-10-18 · dante_silverhawk T000012 · **Cabeçalho: política × DNA × pedido do jogador.** `policies/narration.md` §6 item 1
  (novo) manda abrir com o 🧭 cabeçalho "no formato do `narration_dna`"; o DNA diz repetir só quando lugar ou período mudam, e o
  pedido desta rodada foi "só se mudar". Mesmo lugar e período (meia-noite, gabinete): sem cabeçalho. O DNA também não diz se
  o 📅 da agenda entra na linha em itálico. Sugestão: dizer se o 🧭 abre todo turno e como o 📅 aparece no formato itálico.
- 2026-10-18 · dante_silverhawk T000013 · **Fala longa do jogador em batidas (preferência nova do jogador).** O jogador pediu que a
  fala longa do PC não saia de uma vez: as quatro partes foram intercaladas com as reações de Edric (silêncio, porta, janela,
  tosse engolida), sem fala nova do Dante (a pergunta "como você sabe?" ficou sem resposta e Edric leu o silêncio). Gravado em
  `memory/narration_dna.md` ("Fala longa do jogador"). Guardei a fala uma vez só (no `input`) e o evento a resume: o turno ficou
  sem `TURN_LARGE`. Sugestão: levar à `policies/narration.md` (§1 agência ou §6) como regra geral, "fala longa do PC em batidas
  intercaladas, na ordem e nas palavras do jogador", e documentar no `gm/turn.md` que a fala inteira mora no `input` e o
  `events[].summary` a resume (resolve o achado de `TURN_LARGE` do T000012).
- 2026-10-18 · dante_silverhawk T000013 · **A CD social × faixa de novo: segundo automático seguido contra Edric.** Persuasão para
  Edric se comprometer (herdeiro em Wishiru e contar a Greta): CD 16, faixa "profissional treinado", CAR 24 → sem dado, com sobra
  ("mais rápido": conta a Greta amanhã, não depois de Wishiru). Edric aceitou o núcleo e pôs os termos dele pelo papel NPC
  (reino só na sala, exército pelo suserano, Hugo sem humilhação, mensageiro intocado). Segue aberto o achado do T000012.
- 2026-10-18 · dante_silverhawk T000013 · **Cabeçalho: hora do fim do turno.** O 🧭 do engine dá o período no FIM do turno (00:35 +
  25 min = 01:00, "tarde da noite"); a cena começa à meia-noite. Usei o período do engine na linha em itálico e deixei o 📅 fora
  (o DNA não diz como ele entra no formato itálico). Sugestão: dizer no DNA/política se a linha mostra o começo ou o fim do
  turno e se leva o 📅.
- 2026-10-18 · dante_silverhawk T000014 · **Feitiço com nome do jogador sem entrada na ficha.** "Kirchenlied: Extra Healing" (o
  jogador escreveu "Kierchenlied"; normalizei para "Kirchenlied", a grafia do `narration_dna`) não existe como técnica nem alias:
  a ficha tem Cura e Desintoxicação Santo, silenciosas, e o canto Quincy só como estética (`magic.json#amplification_chant.inherited`).
  Resolvi pelo poder registrado mais próximo: doença natural (F0003; Aden viu "doença antiga no pulmão", não maldição nem veneno)
  = Desintoxicação ("veneno/doença", `magic.json#other_healing`), órgão danificado = degrau Avançado; Desintoxicação em canto pleno
  (×3 sem mana extra, 40) + Cura silenciosa (20). Não criei técnica. Sugestão: um `aliases` em `abilities.disciplines` (ou uma
  lista `abilities.named_spells: [{name, discipline, escala, chant}]`) para o nome que o jogador dá ao feitiço, lido pelo `cast
  --power` e pelo vocabulário da narração; ou dizer que o nome é só estética e não precisa de registro.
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
- 2026-10-18 · dante_silverhawk T000012 · **Improvisos gravados como fato.** Narrados e então gravados no mesmo turno: F0017
  (motivos da dívida, do T000010, no meta T000011), F0018 (os Goldhart pediram um Silverhawk; Edric escolheu Dante), F0019
  (Isolde consorte com papel e selo; "concubina" proibida sob o teto), F0020 (a carta de Ivo sai ao amanhecer com o
  mensageiro dos Goldhart; SCH0006 com `agenda`). Sugestão: nenhuma; registro.
- 2026-10-18 · dante_silverhawk T000012 · **Persuasão, não Intimidação.** A fala tinha alavanca (exército em meses, casa
  independente), mas o jogador disse "não estou falando aqui para ser afrontoso": segui o verbo (pedir a resposta guardada =
  Persuasão), e o resto (orgulho ferido, riso em "realeza", grito pela consorte) foi reação de NPC, como o autor fechou para o
  tom. Sugestão: nenhuma.

