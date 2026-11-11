# tests/ — o que cada teste protege

```bash
python3 tests/paralelo.py                  # a suíte inteira, um processo por arquivo e por núcleo
python3 tests/paralelo.py test_combat.py   # só o arquivo que a mudança toca, no dia a dia
```

Antes do commit, a suíte inteira tem que passar. Roda igual no Linux (nuvem).

Só biblioteca padrão. Cada teste roda numa cópia temporária do workspace
(`RPG_ROOT`, ver `support.py`): o jogo real nunca é tocado. O mundo de teste
é criado pelo mesmo caminho do jogo — um turno `creation.setup` aplicado
pelo engine —, uma vez por processo; cada teste copia o mundo pronto e mexe
só na própria cópia. Cada checagem tem o caso que reprova e o caso que passa.

Os sandboxes ficam em `<TEMP>/rpg-testes` (no Windows,
`%LOCALAPPDATA%\Temp\rpg-testes`). Fora da exceção do antivírus, cada
arquivo novo é examinado e a suíte fica várias vezes mais lenta; exclua só
essa pasta, nunca o `%TEMP%` inteiro.

| Requisito | Arquivo | O que é conferido |
|---|---|---|
| Persistência, save/load, reinício | `test_persistence.py` | estado sobrevive a fechar/reabrir; recap vem do disco; JSON canônico; sessão abre/fecha só com resumo; um `RETOMAR.md` por mesa |
| Atomicidade | `test_persistence.py` | turno recusado não grava nada; idempotência; `STALE_REVISION`; `TURN_ID`; descarte |
| Caminho do GM | `test_lookup.py` | todo ponteiro que o GM lê resolve (regras, mensagens do engine), o quebrado reprova; `engine rules` por bloco, seção, código e assunto (os casos sem rota da auditoria); ❌ com o 📚 do doc que explica, sem 📚 quando a mensagem já aponta ou nenhum doc explica; `engine find` pelo nome; `POINTER_BROKEN` no DNA da mesa |
| Montador de turno | `test_turn_builder.py` | `turn add`: lote bom passa no `apply`; lote com erro não grava nada e diz a linha; cada recusa medida na klein_caelwyn sai no pedaço; `perceived`, ator, local e PV de ficha nova preenchidos; a ordem das linhas não muda o turno; JSON à mão vira pendente, não bloqueio; CLI por argumento e por entrada |
| Consequências após reiniciar | `test_persistence.py`, `test_world_tick.py` | promessas, fatos, crônica, relógios e iniciativa continuam após reabrir |
| Retomada depois do resumo do chat | `test_retomada.py` | a cena guarda imagem, lembrança e hora sem o GM gravar; a `situation` com hora errada avisa; o recap diz de que turno é o menu e que a sessão passou do teto; `turn new --option`; `knows --about/--last`; skip de 1+ dia lista os fluxos não tocados (`SKIP_FLOWS`); agendado no passado recusa; a recusa não repete o aviso de pé |
| Regras × JSON | `test_rules.py` | modificador, bônus/custo por rank, CDs, graus, escala, rank de quest, preço sem o PC, romance, procedência do `check`, oráculo vira fato |
| Dados verificáveis | `test_dice_integrity.py` | `ROLL_UNVERIFIED`, `ROLL_MATH`, `ROLL_DEGREE`, pool conferido, `tools/roll` |
| Inventário e dinheiro | `test_inventory.py` | compra atômica, quantidade, equipar, remover, sobrecarga, dinheiro ≥ 0 |
| Só o grupo tem saldo | `test_npc_purse.py` | money só no PC e em quem divide a bolsa (`economy.json#npc_money`); crédito em NPC sem money recusado (`NPC_NO_PURSE`); entrar e sair da bolsa por `bolsa:` |
| Relações | `test_relationships.py` | vínculo 0–5, `BOND_IN_SKIP`, NPC só nas próprias relações, política de romance |
| Interesse, stance e trajetória | `test_npc_interest.py` | o dado do interesse pelo CAR do PC e a leitura (`social.json#npc_interest`), `INTEREST_ROLL_OVERRIDE`, `INTEREST_NO_TRAJECTORY`, `STANCE_*`, `dramatica` com o PC, `TRAJECTORY_SHAPE`, `TRAJECTORY_DUE`, `NPC_NO_TOPICS` no uso |
| Raça pela demografia | `test_races.py` | raça concreta (`RACE_NOT_CONCRETE`), dita na prosa da apresentação (`RACE_NOT_NARRATED`), o dado da demografia do lugar com filtros, `adult_venue` (`CHILDLIKE_IN_ADULT_VENUE`) |
| Conhecimento individual | `test_knowledge.py` | próprio ∪ região ∪ facção; segue o local; testemunhas aprendem; `NPC_UNKNOWN_KNOWLEDGE`, `NPC_DID_NOT_PERCEIVE`, `EARTH_KNOWLEDGE`, `RETRACT_RETCON_ONLY`, 1 reencarnado |
| Limites dos agentes | `test_agent_limits.py` | narrativa não muda estado; `NARRATOR_WRITE`; matriz de papéis; arquivos do engine fechados; `PATH_ESCAPE`; `MENTION_UNREGISTERED`; diais |
| Leva 130: pulo e edição técnica | `test_leva130.py` | `SKIP_REQUEST_TEXT` no apply e montador, paráfrase válida; `WORKSPACE_DIRTY` com mudança sem commit, sem bloquear, e silêncio com checkout limpo, sem Git ou com `RPG_ROOT` |
| Integridade do World State | `test_world_state.py` | PV/mana, ranks, locais, `MANA_LOCKED`, `TUTOR_REQUIRED`, `DEATH_PERMANENT`, `QUEST_RANK`, `POLITICAL_DISCIPLINE`, `FAUNA_BAND`, corrupção à mão |
| Mundo que evolui | `test_world_tick.py` | relógios por cadência, agendados, fios que amadurecem sem o PC, rumores que viajam pela distância, pendências listadas (não decididas), tick determinístico; o 🌑 (um por cena, a face sem portador, o ecchi pela flag, o tema que a lei do lugar proíbe) |
| Menu de 3 a 5 e o ritmo da mesa | `test_menu_pace.py` | menu de 3 a 5 opções com a livre no número seguinte (`narration.json#menu_size`, `MENU_SIZE`, `MENU_SHAPE`, auditoria `MENU`, recap, `--option`); o 🚪 do dia longo em 8/8 com `acelerado_total` e 15/10 com `acelerado` (`narration.json#pace`) |
| O mundo anda sem o PC empurrar | `test_world_moves.py` | dia longo pede corte com o próximo relógio (`narration.json#long_stay.same_day`); iniciativa em cena traz o objetivo e a busca (`goals[].seeks`); lugar privado (`private_to`, `SCENE_PRIVATE`); ausência em dias (`cast_rotation.absent_days`); a fama atrai gente com notícia nova (`fame.draw`, `FAME_DRAW`) |
| Cânone × campanha | `test_canon.py` | lint, fonte/confiança, índice atualizado, conteúdo do RPG fora do cânone, campanha diverge sem tocar o cânone |
| Contrato do workspace | `test_project.py` | `AGENTS.md` enxuto, `CLAUDE.md` → `AGENTS.md`, skills no padrão aberto, só stdlib, CLI com envelope JSON, demo válida, outro universo funciona |
| Fidelidade ao mundo do autor | `test_fidelity.py` | ordem das Potências = SM §4; Deus Dragão sem nome; nenhum Hitogami; camada e fonte em todo fato; obra que contradiz o projeto é recusada; âncoras de preço/recompensa; criação passo a passo; erros 1–43/M1–M18; patrono; soberania, escopo, fama, população, domínio; engine de magia; política de conteúdo; o jogo não depende de `source/` |
| Ponta a ponta | `test_scenario.py` | combate pelo protocolo completo, fechar e reabrir, continuar |
| Combate pelas tabelas | `test_combat.py` | Estilo na iniciativa; monstro criado no combate rola na hora; comando falho não rola e rerrolagem é recusada; dano da arma e do monstro pela tabela; PV para no zero; soco do Deus-Norte escala; crítico dobra os dados, não o modificador; não letal; dano de rank Deus é narrado; folga mede a escala; acerto sem dado pela distância de rank; "com sobra" +½ dos dados |
| Defesa ativa | `test_defense.py` | aparar é disputa depois do acerto; 20 natural não se apara; aparar exige espada, esquivar não; Deus-Água (vantagem, contra só com folga 10); Deus-Espada nega a vantagem; finta do Norte; arma improvisada; feitiço só com a Quebra de Feitiço; protetor no alcance |
| Falar a magia | `test_magic_speech.py` | `--forma` obrigatória; quem conjura em silêncio canta pleno por padrão; o efeito acha rank e sobrecarga; potência em mana; efeito do topo exige conjurador do rank; mista com os dois ranks e o teste de CON; cura mostra a escala de cura |
| Técnicas com mecânica | `test_techniques.py` | Estilo dá vantagem quando declarado; técnica do catálogo leva a mecânica ao ataque; deltas de atributo e iniciativa; técnica nova exige mecânica e origem; vocabulário fechado; técnica antiga sem origem é sinalizada |
| Grimório, cópia e roubo de poder | `test_grimoire.py` | o Grimório guarda só o que o portador viu (GRIMOIRE_NO_TRAIT, GRIMOIRE_UNSEEN), a técnica dele sai de um marco de treino (GRIMOIRE_UNKNOWN) e o controle entendido não pega mais (GRIMOIRE_CONTROL_IMMUNE); a Pernida se refaz no 0 e só o Auswählen a mata; o dedo cortado vira cópia que se desfaz no fim do encontro (CLONE_*); o Sankt Altar toma até o rank dele e muda as duas fichas no mesmo turno (STEAL_HALF, STEAL_ABOVE) (`origins.json#grimoire`, `combat.json#outside_powers`) |
| Poder de outra obra com número | `test_outside_powers.py` | o Milagre cresce pelo dano levado no encontro (+dados e +acerto, sem teto, zera no fim) e volta ao máximo no 0; Hoffnung fere quem a toca com ⌈1,5 × o próprio golpe⌉; o Progresso grava a fonte e fere à metade; o limite só por quem sabe aquele limite; traço novo exige mechanics ou narrative_only (`combat.json#outside_powers`, `origins.json#trait_mechanics`) |
| Treino | `test_training.py` | folga enche o relógio e fecha marco; falha desconta com piso zero; pulo longo rola em blocos; relógio só anda por dado; gasto de marco; reencarnado criança rende o dobro, com bênção até ×4; horas de cena viram semana; 10 anos no meio do treino encerram o dobro |
| Herança de outra obra | `test_heritage.py` | estágio só por marco do tier; retcon aprovado corrige o estágio; liberação com custo e teto, por poder; liberação total esgota; liberação vista vira fama de anomalia; intransferível; barreira (rank, o que atinge, custo acima do rank); a bênção que a narração nomeia grava `last_relevant_turn` |
| Build overpower | `test_build_overpower.py` | escola própria na ficha sob o teto do catálogo; arma carregada ou conjurada; traço que apara com rank de disciplina; ver o golpe não acumula; só o PC vê o patrono até o jogador mostrá-lo; estágio sobe só com a bênção que cresce |
| Dádiva viva | `test_dadiva_viva.py` | patrono que é Dádiva Suprema (`config.patron.gift`): régua 🧠, negativa com base, aprende pronto; e os achados da leva 128 |
| Criação de campanha | `test_creation.py` | quem contou sem ficha; verdade do mistério aponta fato do mesmo turno; feito anterior à campanha mantém a data narrada e semeia fama se teve testemunha; teto de tamanho do turno; turno de criação sem ator |
| Fio de mistério | `test_mystery.py` | nasce com a verdade; três caminhos por revelação; quadro com 1–3 perguntas; oráculo serve só o quadro; pescaria recusada antes do dado; cenas mortas (`THREAD_STALE`); cena do fio inferida por quem está nela; recap mostra o quadro |
| Auditoria da narração | `test_narration.py` | narração boa passa e ruim é pega; agência só do narrador; fala do PC nomeia quem fala; dados e consequência aparecem; menu em linhas simples; primeira aparição com corpo; CD sem fonte; nome sem ficha na prosa; persistir antes de narrar |
| Recompensa com impacto | `test_rewards.py` | feito novo declara o rank; eco não paga e a dívida chega ao recap e ao `turn new`; recompensa muda a ficha no mesmo turno, com o peso do feito; só catálogo com uso hoje; entrega agendada sem repetir; atributo raro e coerente; bênção para PC com patrono e rank alto |
| Fama e santidade | `test_sainthood.py` | fama viaja de boca em boca e com o rumor; rumor sobre o PC sem linha de fama avisa; fama sob outro nome à parte; feito exige eco positivo; devoção lenta e pública; título é concedido, nunca proclamado; culto a alguém real e a Igreja reage |
| Romance e família | `test_family.py` | vínculo cresce uma cena por vez, com um porquê, e se revisa a cada `bond_review.scenes` cenas (`BOND_STALE`, o nível no 🫂); erro de vínculo se corrige por retcon num turno; casamento mútuo, consentido e celebrado; a casa reage; romance novo de PC casado é sentido em casa; filhos têm pais adultos |
| Governo de território | `test_governance.py` | conta da estação e projetos; fechamento com evento e relatório, um por estação; tesouro à mão recusado; juros da dívida; orçamento, delegação e ministérios; militar proporcional; tratado, regente e suserano; imposto fora da faixa avisa; ministro morto deixa o posto vazio |
| Leis por região | `test_laws.py` | o mesmo ato é comércio no Norte e crime em Milis; escravo em Milis; a venda transfere o dono do selo, que existe e muda com causa; governante abole no próprio domínio |
| Banco do Reencarnado | `test_bank.py` | só o reencarnado funda banco; ouro não nasce de decreto; papel-moeda exige reserva; corrida bancária precisa de causa real; vizinhos notam o monopólio |
| Guerra e população | `test_war.py` | guerra em 3 camadas, na ordem; gente não aparece por decreto; atração leva semanas e meses |
| Resposta de multidão | `test_crowd.py` | `engine crowd`: os adultos do lugar × (o % do pedido + 1d10% de incentivo + o CAR de quem chama), o alcance limita, lugar sem população pede `--alcance`; o roll de multidão abaixo de 1% dos adultos do lugar citado é recusado (`CROWD_SCALE`) |
| Linha de consequência e rótulo do gosto | `test_consequence_lines.py` | vínculo que muda e cast do PC com custo pedem a linha 🤝/💧 na prosa (`CONSEQUENCE_LINE`, com a linha pronta); o "fica" não pede; o turno meta avisa `BOND_CHANGED`; o rótulo do gosto do PC (`taste_words`) na ficha de outro só com comparação (`TASTE_WORD_BARE`) e na prosa uma vez por pessoa em 3 aparições (`TASTE_WORD_REPEAT`, recado nº 38 A) |
| Traço por famílias e temperamento | `test_temperament_traits.py` | as marcas de famílias diferentes, a recusa sem exemplo literal e com as 2 famílias menos usadas (`PORTRAIT_MARKS`), a imagem que domina a mesa (`PORTRAIT_COMMON`); o temperamento e a guarda pelo dado (`TEMPERAMENT_ROLL_OVERRIDE`), os pares proibidos, a linha da guarda e o fetiche (`TEMPERAMENT_LINE`), a guarda que abre com o vínculo no 🫂 e a ficha antiga que rola uma vez (recado nº 38 C e D) |
