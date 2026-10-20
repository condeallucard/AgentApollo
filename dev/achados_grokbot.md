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

### 2026-10-20 · dante_silverhawk T000093/T000096 — mesma CD social 13, margens diferentes: a faixa da tarefa sai do atributo e ignora o treino
- **O que houve:** Intimidação de Dante contra o mesmo mago, duas vezes. No T000093, sem ficha: `vs:profissional`, CD 13, faixa 'profissional treinado', 2 faixas acima, margem "com sobra". No T000096, com ficha (CAR 13 + treino profissional 2): CD 13 de novo, mas a faixa saiu do CAR cru, 'gente comum', 3 faixas acima, margem "escala" (muda a categoria). A CD é a mesma, a margem não: ganhar ficha deixou o NPC MAIS fácil de quebrar.
- **Regras afetadas:** engine/checks.py (task_band de vs:<id> pelo atributo efetivo); rules/checks.json#forms.social_vs_sheet; rules/attributes.json#task_bands.
- **Recomendação:** a faixa da tarefa deve sair do valor da passiva (o mesmo número da CD, com o treino), ou o treino deve subir a faixa, para que ficha e categoria deem a mesma margem com a mesma CD.

### 2026-10-20 · dante_silverhawk T000094/T000095 — ficha criada no turno não vale para teste no mesmo turno
- **O que houve:** o mago ganhou ficha (`op create` no turno proposto) para resistir com `--dc vs:npc_homem_lama --vs npc_homem_lama`; o `check` recusou (REF: "quem resiste não tem ficha"), porque só lê o disco. Saída: descartei o turno (T000094 ficou descartado no ledger) e abri um meta.review (T000095) só para criar a ficha, depois o turno de cena (T000096).
- **Recomendação:** o `check`/`scale` ler as fichas criadas no turno proposto (como já lê os pedaços do turno), ou um comando de registro de NPC fora de turno de cena, para não queimar número de turno.

### 2026-10-20 · dante_silverhawk T000092 — CD de ameaça "mundo:C" vira um oponente Avançado e dá vantagem numa tarefa sem oponente
- **O que houve:** a mira do muro de fogo (CON, alcance santo "com CON para mirar", combat.json#range_by_rank) foi rolada com `--dc mundo:C` (CD 15; ninguém resiste à colocação do muro). O engine (checks.py l.305: "a CD de ameaça já diz o rank da tarefa") converteu a letra C em rank Avançado e aplicou a escala: fogo santo vs Avançado, 1 rank acima, VANTAGEM. A vantagem de escala é para combate contra um oponente (ranks.json#scale_resolution); aqui não há oponente, só a dificuldade da tarefa.
- **Por que importa:** toda tarefa "contra o mundo" de um PC com rank alto passa a ganhar vantagem ou auto-sucesso pela letra da CD, e a escolha da letra decide o dado duas vezes (pela CD e pela escala).
- **Recomendação:** em `mundo:`, a letra só deve dar a faixa inferior narrativa (2+ ranks, como hoje), sem a vantagem de 1 rank; ou ter uma régua própria para mira e alcance (ex.: CD por distância e visibilidade em combat.json#range_by_rank). A régua de alcance hoje só diz "com CON para mirar", sem CD.

### 2026-10-20 · dante_silverhawk T000092/T000093 — extras sem ficha não guardam conhecimento; feitiço contínuo não tem regra de manter
- **Extras sem ficha:** os cinco da carroça e o mago da lama viram o fogo de Dante (testemunhas que levam o segredo), mas `know` exige portador com ficha; ficou num fato do mundo. O boato e o relógio do segredo não sabem que mais seis pessoas viram. Recomendação: um portador de grupo leve (`group:<nome>`, sem ficha completa) para conhecimento e testemunho, ou criar ficha mínima de extra ao virar testemunha.
- **Manter feitiço contínuo:** o muro da estrada (work_scale santo contínuo, "minutos") ficou de pé enquanto Dante cantou e lançou o anel, e segue de pé no fim do T000093. Não há regra de concentração (custo por minuto, teste ao lançar outro, ao sofrer dano) nem de quantos efeitos contínuos se mantêm de uma vez; narrei como atenção presa, sem mecânica. Recomendação: uma linha em magic.json (ex.: manter é grátis até o tempo da faixa, um segundo efeito ao mesmo tempo pede CON CD 10, dano no conjurador pede CON como o canto).

### 2026-10-20 · dante_silverhawk T000090 — o mesmo feitiço sobrecarregado é "rei" no custo e no dano e "santo" na escala
- **O que houve:** no retcon do T000089, o fogo de Dante (fogo santo na ficha) com sobrecarga ×2 e canto pleno deu, no `engine cast`, "sobrecarga efetiva ×6 → rank efetivo rei" (rules/magic.json#overcharge, SM §18: ×5 = +1 rank), com custo e dano de rei. O `engine scale --rank-of fogo`, na mesma cena, comparou o rank da FICHA (santo) com o mago Avançado: "1 rank acima, combate com vantagem" (rules/ranks.json#scale_resolution, SM §34). O mesmo lance é rei para uma coisa e santo para a outra, e nenhuma das duas regras diz qual vale quando se encontram.
- **Regras afetadas:** rules/magic.json#overcharge e #amplification_chant (rank efetivo); rules/ranks.json#scale_resolution (narrativo com 2+ ranks); engine/checks.py run_scale (só lê o rank da ficha).
- **O cânone (Mushoku Tensei):**
  - Os ranks de magia são sete, Iniciante, Intermediário, Avançado, Santo, Rei, Imperador e Deus. O rank do feitiço costuma acompanhar a mana que ele pede, com exceções: o wiki diz que a magia de Rudeus é tida como de rank mais alto apesar de usar feitiço de rank baixo como base (Badigadi e Orsted como exemplos). O título do mago vem do feitiço mais alto que ele consegue lançar. Fonte: https://mushokutensei.fandom.com/wiki/Magic (seção "Magic Rank Title").
  - No lançamento silencioso existe uma janela, depois de dar a forma ao feitiço, para pôr mais mana e mudar o tamanho, antes de acertar a velocidade e soltar. Mesma fonte, seção "Silent Spell-casting".
  - O Canhão de Pedra (Stone Cannon) é Terra de rank Intermediário; com dureza, giro e velocidade no máximo, o de Rudeus fura o Touki (Battle Aura) de Orsted e de Badigadi. Fonte: https://mushokutensei.fandom.com/wiki/Magic_Spells (tabela "Earth").
  - Leitura de fãs, não verificada no texto da novel (só como pista): um tópico cita uma explicação do autor de que a força do feitiço vem da mana posta nele, e o rank alto dá mais tempo para pôr mana. O mesmo tópico diz que Badigadi chamou o Canhão de Pedra de Rudeus de força de feitiço Imperial, e que o feitiço de rank baixo, por mais mana que leve, não reproduz o efeito próprio de um rank alto (chuva, tempestade). Fonte: https://www.reddit.com/r/sixfacedworld/comments/1cuh2ya/rudeus_question/
  - O cânone separa POTÊNCIA (a mana posta: o Canhão de Pedra Intermediário fura defesa de nível muito acima) de ALCANCE DE EFEITO e DOMÍNIO (o rank do feitiço e do mago: o que se consegue fazer, e o título).
- **Recomendação (agnóstica de campanha, para o Claude; regra do Daniel aprovar):** escolher UMA regra e escrevê-la nos dois lugares (magic.json#overcharge e ranks.json#scale_resolution), e o `scale` passar a dizer qual rank usou. As opções, com o custo de cada uma:
  1. **A escala usa o rank efetivo.** É fiel ao Canhão de Pedra (potência vence defesa), mas vira botão de vitória: quem tem mana sobra (calamidade, 4000) sobrecarrega ×5 e passa de "combate com vantagem" para "narrativo, sem dado" contra tudo um rank abaixo. A perícia deixa de pesar.
  2. **A escala usa o rank da ficha (o que o engine faz hoje).** Mantém o domínio do mago como o que decide a cena e a sobrecarga como potência, mas precisa estar escrito, porque o cast imprime "rank efetivo rei" e o jogador lê que é rei.
  3. **Meio-termo, o que eu recomendo:** a escala usa o rank da ficha; a sobrecarga que leva o rank efetivo acima da ficha só conta no choque de POTÊNCIA PURA (romper barreira, aura, muro, armadura; dano), como vantagem ou +1 faixa de folga, e nunca dá o salto para "2+ ranks, narrativo". Efeito que é próprio de rank mais alto (área de cidade, clima) continua exigindo o rank na ficha. Fica fiel ao cânone (potência ≠ domínio), sem botão de vitória.
  - Nos três casos, a linha ⚙️ do `cast` deve dizer "rank efetivo X para potência; rank Y da ficha para escala", e a do `scale`, "rank da ficha".
- **Não mudei rules/ nem engine/.**

### 2026-10-20 · dante_silverhawk T000089 (retcon T000090/T000091) — poder nomeado pelo jogador virou Herança por efeito; o elemento dito no nome não contou
- **O que houve:** Daniel lançou "Feuer Bogen" (alemão para "Arco de Fogo") com canto, para erguer uma barricada. A mesa mapeou por EFEITO (origins.json#heritage.protocol, "mapear por efeito, não por nome") no Qual Kreis da Herança (terra), e o "Feuer" foi lido como estética. Daniel queria a magia de **fogo** que a ficha tem (abilities.disciplines.fogo = santo, conjuração silenciosa). Erro da mesa, corrigido por /retcon aprovado.
- **Causas:**
  1. A regra de mapear por efeito é para TRADUZIR a obra-fonte na criação, e foi usada na hora do lance, para ler a intenção do jogador.
  2. Na ficha, o arco Quincy fica na disciplina terra (Heilig Pfeil, Sankt Bogen, Qual Kreis): "arco" puxou para terra e Herança.
  3. Não há regra dizendo que a escola ou o elemento que o jogador declara vence o casamento por efeito com um poder herdado.
  4. A palavra estrangeira "Feuer" foi tratada como nome bonito, não como o elemento declarado.
  5. A entrada da ficha ("anel de arcos que fecha o alvo por todos os lados") não tinha o efeito canônico, e foi lida como muro. No cânone, o Qual Kreis é ataque (Bleach TYBW, anime ep. 373: arcos de Reishi em volta do alvo disparam flechas grandes de todos os lados e soterram em entulho), não barricada. Também não leva canto no cânone (gm/criacao/sessao0_notas.md já dizia: não é Kirchenlied).
- **Recomendação (agnóstica de campanha; para o Claude, regra do Daniel aprovar):**
  1. **Precedência na leitura do lance:** quando o jogador nomeia o poder, o elemento ou a escola (também em língua estrangeira: "Feuer" = fogo, "Hielo" = gelo), a disciplina declarada que existe na ficha vence o casamento por efeito com um poder herdado. Mapear por efeito vale para traduzir a obra-fonte na criação, não para reinterpretar o jogador.
  2. **Intenção ambígua:** se o nome não bate com a ficha, ou cabe em duas disciplinas, o GM pergunta numa linha OOC antes de aplicar ("Feuer Bogen: fogo da ficha, ou um poder da Herança?"). O jogador não paga pelo palpite da mesa.
  3. **Mapeamento visível:** o `cast` de poder herdado deve mostrar no ✨/⚙️ o poder e a disciplina que o hospeda (ex.: "Qual Kreis (Herança) → disciplina terra"), para o jogador ver na hora que o arco Quincy virou terra. Hoje mostra "terra rei · liberação contida", e isso não diz que o lance saiu de fogo para Herança.
  4. **Efeito canônico na entrada:** poder herdado inspirado em obra leva, na entrada da ficha, uma descrição canônica curta (campo `canon`, com a fonte), e a narração segue essa descrição em vez de inventar outra aparência. Variação só se o jogador pedir.
- **Observação menor:** a Coleta de Mana Pura diz "os feitiços da Herança custam metade", mas o engine dividiu também o fogo comum, porque a disciplina fogo hospeda as Chamas Azuis (rule cost_reduction: "feitiços na disciplina de um poder herdado"; e sessao0_notas.md: "o estágio é por disciplina, não por poder"). Vale dizer na regra se a redução é do PODER herdado ou da DISCIPLINA inteira.
- **Correções feitas (mesa):** ver T000090 e T000091 e a errata em gm/turno_atual.md.

### dante_silverhawk T000089 — Herança em liberação contida, vista por testemunhas, não tem regra de fama
- **O que houve:** Daniel pediu "Feuer Bogen" (nome dele, fora do cânone) para erguer uma barricada. Mapeei por efeito (origins.json#heritage.protocol) no Qual Kreis da ficha (terra, destravado em contida) e lancei em liberação contida com canto pleno: muros de luz azul em anel, de escala rei, vistos por Hugo, Mila, dois guardas, o vigia e o mago do bando. O engine não pede nada de fama: `witnesses_fame` só existe em inicial e total (HERITAGE_FAME), e a contida diz "uso cotidiano, custo normal, discreto".
- **Regra afetada:** origins.json#heritage.release_stages.contida (e o HERITAGE_FAME do validate).
- **Recomendação:** dizer o que "discreto" quer dizer quando o efeito da contida é grande e visível (um anel de luz de escala rei não é discreto): ou (a) contida acima de certo rank de obra ou em área vista por testemunha também pede fama/boato no mesmo turno, ou (b) a contida só vale para efeitos que passam por magia comum, e o efeito que "declara a natureza" exige inicial. Gravei um boato verdadeiro (R0004) e +1 no relógio do thread_segredo, sem mexer em world/fame.json. **Nota (2026-10-20):** o caso do T000089 foi desfeito por retcon (era fogo, não Herança; ver achado acima); a pergunta de regra sobre a contida visível continua de pé.

### dante_silverhawk T000088 — a auditoria de narração reprova a linha ⚖️ do `engine scale`
- **O que houve:** a captura do vigia saiu por escala (Mila espada Avançado vs iniciante, 2+ ranks, sem dado; ranks.json#scale_resolution). Mostrei na narração a linha do engine como as de dado: `⚖️ escala: npc_mila (espada avancado) vs oponente (iniciante) → … (rules/ranks.json#scale_resolution; sem dado)`. O `engine narration` deu 90%: NO_IDS "expõe: .json, npc_mila".
- **Regra afetada:** engine/narration.py l.80 só tira 🎲 e ⚙️ da prosa antes do NO_IDS (a l.26 também não lista ⚖️); a linha ⚖️ que o próprio engine imprime para a escala fica como prosa.
- **Recomendação:** pôr ⚖️ na lista de linhas mecânicas da l.80 (e da l.26), ou fazer o `scale` imprimir a procedência numa linha ⚙️, como o `check` faz quando a escala decide (“🎲 … sem rolagem — SUCESSO AUTOMÁTICO (escala)” + ⚙️). E dizer em gm/dice_and_oracle.md se a linha da escala vai ou não na narração.

### dante_silverhawk T000086 — THREAD_STALE pede "a próxima revelação" num quadro já cheio
- **O que houve:** thread_bosque tem as 3 revelações achadas (R1 F0055, R2 F0056, R3 F0057); só restam a verdade (F0007) e a pergunta aberta Q1 ("Quem compra a carga roubada?"). Duas cenas do fio sem mudança (T000082, T000086) e o validate avisa THREAD_STALE: "a próxima cena entrega a próxima revelação por outro caminho, com custo, nunca a verdade inteira". Não há próxima revelação, e a única coisa que falta É a verdade.
- **Regra afetada:** checks.json#mystery.dead_scenes (engine/validate.py ~l.629).
- **Recomendação:** com todas as revelações achadas, o THREAD_STALE deve pedir avanço numa pergunta aberta do quadro (Q<n>) ou um passo concreto rumo à verdade (o mundo age: o bando se mexe, o comprador aparece), não "a próxima revelação"; ou o GM pode acrescentar R4 ligada à Q1 se o quadro ainda está abaixo do máximo (5). Uma linha no dead_scenes_note e o texto do aviso bastam.

## Resolvidos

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
