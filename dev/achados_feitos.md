# Achados de engenharia — resolvidos

> Histórico dos achados de `dev/achados.md` já resolvidos (ou fechados sem
> código) no Dev, o mais novo no topo, cada um com o commit. Só o Dev
> escreve aqui, e o Designer para os [Design]; achado novo vai para `dev/achados.md`.

Leva 389 (Demiurgus, 2027-01-02; o autor: 'Pôr o DB1 nos cards') · Achado [DESIGN] shaka_tenshinkage T000097–T000098, o Zabuza sem card, e o rank do Mestre decidia se o Sasuke congela como na obra. Subir o Zabuza para S foi recusado pelo autor ('ficar mais forte do que o Kakashi coisa que ele não é?'). Medido pelo DB1 da Narutopedia (o Stats da página, lido pela API do naruto.fandom.com): Kakashi nin 5 / tai 4 / gen 4 (33), Zabuza 4,5 / 4,5 / 2,5 (30,5), Haku 3,5 / 1 / 1 (21), Sasuke 2,5 / 2,5 / 1,5 (18,5), Sakura 1,5 / 1 / 3 (15,5). O Kakashi fica acima do Zabuza, como na obra. A regra que falhou: o ano 0 da mesa não tinha a fotografia do DB1 do Sasuke e do Kakashi (o card começava no DB2, ano 1) e o Zabuza não tinha card, então o Sasuke nasceu com o poder do DB2 (nin 3,5, katon B), uma era à frente. A Sakura e o Haku já tinham o DB1. Agora universes/naruto/canon/characters/databook.json tem a era DB1 (ano 0) do char_uchiha_sasuke (piso INT 8 · FOR 8 · AGI 12 · VIT 8 · ESP 6) e do char_hatake_kakashi (INT 18 · FOR 14 · AGI 16 · VIT 12 · ESP 16), e o card char_momochi_zabuza (DB1, 26 anos, 183 cm, 72 kg, Anbu na Parte I, missing-nin, suiton; piso INT 12 · FOR 16 · AGI 16 · VIT 16 · ESP 10), marcados obra. Os números de ninjutsu, taijutsu e genjutsu informam o domínio sem conversão (source/world/PERSONAGENS-DATABOOK.md ①): com o Sasuke do DB1 em katon C e o Zabuza A, a distância vira 2, e ele rola contra a intenção de matar como na obra. Na mesa: o validate acusa CANON_UNLINKED no npc_zabuza (set canon_ref char_momochi_zabuza) e CANON_ERA_AHEAD no Sasuke e no Kakashi; o /retcon para o DB1 é do jogador. Teste: tests/test_naruto.py#test_the_advanced_age_does_not_bring_the_power_of_another_era (o piso do ano 0 agora é o DB1).

Leva 388 (Demiurgus, 2027-01-02; o autor: 'Recusa, pede o elo' e 'Aviso') · Quatro achados [DEV] da shaka_tenshinkage (dev/achados.md da mesa). (1) T000090: a prosa do skip fechou o dinheiro em «💰 ryō 70772 → 100772» e o turno gravou 322.440, porque o skip_block pagou 221.668. A regra que falhou: o POOL_NARRATED da leva 386 só conferia PV e chakra. Agora engine/apply_narrative.py#check_narrated_money confere o «💰 a → b» por arquivo, como o PV, com o pagamento do tick contado como inc do PC, e recusa a prosa do dinheiro do PC que não chega ao valor do fim do turno. Roda depois do tick, no apply e no ensaio do turn add. (2) T000098: o Zabuza (A) soltou a intenção de matar e a Sakura (C, 2 abaixo) ficou sem o teste. Aviso novo KI_UNROLLED (engine/checks.py#check_killing_intent): quem está em cena 2+ níveis abaixo do emissor e não rolou neste turno nem nos 12 anteriores contra ele. A régua da leva 370 não muda (ki_gap sai do killing_intent_gate). (3) T000091: o Kiba, fora da Torre, contou à Hinata o rank C, e passava porque o evento tinha outras testemunhas. Agora o told por fora: que conta do PC aponta o evento público (public_summary), ou o evento com o elo (know … --elo <id>, item.link: ator ou testemunha do evento além do PC), ou um fato público; docs/state_format.md diz. (4) T000098: a iniciativa fora de cena sorteou à Kurama, selada no Shaka, 'situação dramática com o Sasuke'. Agora engine/world.py#initiative_moves dá ao selado só o lance por_dentro (falar com o portador, pressionar o selo) ou nada, e o portador vale como motivo. Medido: 12 turnos com 💰, 2 divergentes, os dois erros; 1 turno com intenção de matar; 10 told por fora: com evento, 2 recusados agora (shaka K0441, giraud K0162; os aplicados não mudam); 2 selados, os dois no PC. Testes: tests/test_naruto.py#test_the_narrated_money_counts_what_the_skip_pays e #test_killing_intent_names_who_in_the_scene_did_not_roll, tests/test_knowledge.py#test_told_about_the_pc_by_someone_without_a_sheet_needs_its_source, tests/test_heritage.py#test_the_sealed_initiative_only_acts_inside_the_seal. Levantamento: 8f4b996:dev/levantamento_leva388.md (RPG), f2a29a7 (DEV). Fica aberto, para o autor: o [DESIGN] do Zabuza sem card (o autor recusou subir o rank: ele passaria do Kakashi).

Leva 387 (Demiurgus, 2027-01-02) · Achado [DEV] shaka_tenshinkage T000095 (no dev/achados.md da mesa, ainda sem push), o PC_SPEECH_INDIRECT recusou o turno pelo pedido de ritmo do jogador («O Mestre pode seguir e me parar se Sakura, Sasuke e Kakashi falarem algo de importância. Ou Sakura vim falar com o Shaka»). As duas regras que falharam, em engine/apply_narrative.py: o vocativo pela vírgula (#_vocative) lia o primeiro nome da lista «X, Y e Z» como chamado; agora o nome seguido de «, Nome (, Nome)* e|ou» é sujeito. E o verbo de fala (#check_said_by_verb) tomava «falar com o Shaka» como fala do PC; agora o verbo com o próprio PC logo como alvo é a fala de outro ao PC (o PC mais adiante no recado, «avisar a Hinata que o Shaka volta», segue fala dele). Medido nas mesas das duas árvores: as mesmas 3 recusas antes e depois (dante T000039 e T000203, giraud T000039), nenhuma muda. Testes: tests/test_narration.py#test_declared_pc_speech_is_direct_speech e #test_speech_verb_is_declared_speech_and_silent_pc_gets_a_line.

Leva 386 (Demiurgus, 2027-01-02) · Achado [DEV] shaka_tenshinkage T000094, a narração disse PV 114 → 93 e o turno gravou 114 → 72 (6d8 = 21 + a sobra 3d8 = 21), e o apply passou. A regra que falhou: o número da prosa não se conferia com o op, só o 🎲 com a rolagem; e a saída do attack deixava a sobra numa linha à parte e o 💥 no fim, que o head -6 cortou. Agora engine/apply_narrative.py#check_narrated_pools recusa (POOL_NARRATED) o «PV a → b» (e o do recurso do universo, universe.json#resource.label) com um valor que nenhum arquivo que o turno muda naquele recurso toma (os inc em qualquer ordem, a da cena; o set guarda o de antes; o turno sem op no recurso não se confere, nem op sem número ou ficha nova), no apply e no ensaio do turn add; e engine/cli.py#_damage_head abre o attack (e o --cast) com 🧮 dano total · PV a → b. Medido nos dois repositórios: 55 turnos com o par e um op no recurso, 2 divergentes, os dois erros (dante T000042, shaka T000094). Fora da trava (nem rules/*.json nem combat.py; a saída sai no cli.py). Medido e não feito: contar o 🎲 por ocorrência (o 3d8 = 21 passou no ROLLS_UNSHOWN pelo 21 do 6d8) dispararia em 7 de 409 turnos, 3 deles rolagens em massa da klein narradas em agregado. Teste: tests/test_combat.py#test_narrated_hp_is_the_one_the_turn_writes.

Leva 385 (Demiurgus, 2027-01-02; o autor: 'deixar finalizado no main de ambos') · Três achados [DEV] shaka_tenshinkage. (1) T000082 e T000090, o skip resolvia as designações e pagava o PC só no apply, com a narração já escrita (9 missões D, 221.668 ryō fora da prosa). A regra que falhou: o turn add já roda o apply em ensaio, com o tick inteiro, e jogava o tick fora. Agora o ensaio devolve o world_tick (engine/apply.py, também no 'só a narração faltava') e o turn add o mostra como 🌍 antes da prosa (engine/turns.py#tick_preview: o relatório, o 🗂️ do skip_block com o total e as pendências dele); o dado do skip_block já fica no dice/log pela chave da janela, e o apply grava o mesmo número (provado na cópia da mesa: 66.229 no ensaio, no 2º lote e no apply). Vale para todo tick de todo universo (344 turnos com tick nas seis mesas do DEV). (2) T000003 (visto no T000090), o fio da Raiz fechava num convite contra o card do Danzō e o da Raiz (ameaça para o PC com vínculos), e nada mostrava o card: nem o turn add da criação, nem os ticks. Agora engine/canon.py#canon_reaction lê o lore.reage_ao_pc ou o fato 'REAÇÃO A UM PC…' do card; o turn add que escreve um on_complete (fio pelo related, relógio de facção) mostra o 📚 de quem ele liga (engine/turns.py#clock_canon_lines), e a pendência do fio ou do relógio de facção que enche o repete (engine/world.py#canon_react). Só o Naruto tem reação nos cards; nos outros universos não sai nada. Medido: o on_complete escrito em 101 ops nas seis mesas, o 📚 só no shaka T000003. A janela da obra (o fio do topo que não anda antes do marco da fila) ficou de fora: pede regra de física, vai ao autor. (3) T000090, a pendência da fila_01 (jogada no dia 9) não tinha como sair: o agendado passado era recusado (SCHEDULED_PAST). Agora o que já foi jogado entra como registro: status done com fulfilled_by de um evento do ledger passa (o id inventado segue recusado), e a recusa e o 📜 da fila com o dia já passado dizem esse caminho (engine/world.py#_queue_when); na cópia da mesa, o fix com fulfilled_by E000001 fecha a fila_01 e a fila anda ao Exame. Testes (reprovam no antigo): test_naruto.NarutoSkipTest.test_turn_add_shows_what_the_skip_block_pays_before_the_prose, test_naruto.NarutoClockCanonTest, test_naruto.NarutoSkipTest.test_the_queue_event_already_played_says_how_to_close_it, test_retomada.ScheduledPastTest.test_what_was_already_played_enters_done_with_its_event. Nos dois repositórios; ao juntar a mesa na main, as quatro linhas (T000082, T000003, os dois do T000090) saem de dev/achados.md.

Leva 384 (Demiurgus, 2027-01-01; o jogador: 'recorrente', a palavra é do sensei) · Achado [DEV] shaka_tenshinkage T000085, o PC_SILENT_MENU empurrava o PC a responder pelo time quando a pergunta era ao grupo («Time 7. Aceitam a missão?», do Hokage, com o Kakashi em cena). A regra que falhou: o aviso tratava toda fala de NPC no fim do turno como fala ao PC e não sabia de quem é a palavra do grupo. Agora (engine/apply_narrative.py#check_pc_silent_menu, GROUP_ADDRESS): fala final dirigida ao grupo (vocês, time, equipe, grupo, senhores…) é do PC só se ele lidera uma facção (leader = PC, o dado que já existe: a casa do dante, a tripulação do klein); senão, pergunta ao grupo vira o aviso GROUP_QUESTION (quem fala pelo grupo responde e a cena segue; o menu não põe o PC respondendo por ele) e o PC_SILENT_MENU não dispara. policies/narration.md §1 ganhou a frase (pergunta ao grupo tem dono). Medido nas seis mesas do DEV (631 turnos de jogo): o PC_SILENT_MENU dispara em 71; 9 são falas ao grupo, as 9 no dante (o PC lidera fac_casa_silbern: seguem PC_SILENT_MENU); o GROUP_QUESTION dispara só no shaka T000085. Vale em todo universo (a política é a do MT, herdada pelo Naruto e pelo SL). Teste: test_narration.test_group_question_is_answered_by_who_leads_the_group (reprova no antigo). Nos dois repositórios; ao juntar a mesa na main, a linha sai de dev/achados.md.

Leva 383 (Demiurgus, 2026-12-31; o autor: 'Não: poder da era'; a mesa: 'Fica para o /retcon') · Achado shaka_tenshinkage T000070 (etiquetado [DESIGN], é do Demiurgus: física do universo), a idade avançada levou junto o poder do DB3: com config.canon_age=avancada, o Sasuke, a Sakura e a Hinata do ano 0 nasceram com o piso e as disciplinas do Shippuden (o Sasuke AGI 18 e katon A contra AGI 14 do DB2 recuado; a Sakura com iryō B). A regra que falhou: o dial falava de idade e corpo e não dizia de onde sai o poder, e a ficha canônica criada não mostrava o piso da era. O projeto já respondia (source/world/PERSONAGENS-DATABOOK.md ①: a ficha segue a última fotografia da era; ②: o que passa do piso é do jogador), como o era_rise de 26/12. Resolvido no sistema, todo universo com eras[].piso_atributos: rules/origins.json#mundo_pleno_dials.canon_age_rule.power e o label do dial dizem que a idade avançada muda a idade e o corpo, não o poder; o turn new mostra 📊 com o piso da data na ficha canônica criada (engine/world.py#date_floor, o era_floor ou a era recuada do era_of) e o 🎂 aponta para ele; aviso novo CANON_ERA_AHEAD no validate (world.era_ahead): atributo que chega ao piso de uma era futura acima do piso da data, fora o PC e o canon_era false; sem fotografia na data, cala (o Iruka só tem o DB3). Medido na shaka: 3 disparos (Sasuke, Sakura, Hinata), os 3 certos, nenhum no Kakashi, Hiruzen, Iruka, Danzō, Teuchi e Kurama; 0 nas mesas do RPG. A mesa não foi tocada: as três fichas ficam para o /retcon do jogador. Teste: tests/test_naruto.py#CanonAgeDialTest.test_the_advanced_age_does_not_bring_the_power_of_another_era (reprova no código antigo). Levantamento: d478531:dev/levantamento_idade_avancada_poder.md (RPG), f87e443 (DEV).

Leva 382 (Demiurgus, 2026-12-31; o autor: 'Sim, os dois') · Achados [DEV] shaka_tenshinkage T000065-67 (a troca de degrau da máscara no rascunho não valia no attack do mesmo turno) e T000068 (o resumo com o nome da Kurama selada virou saber do Sasuke), resolvidos no sistema: engine/rules.py#staged_sheet (antes staged_abilities) aplica em ordem os ops do turno no abilities.* e na máscara (set do degrau, remove, append), e o check, o attack, o cast e a tropa leem o degrau do turno (checks.masked_in e unmasked_in saem); recusa nova SEALED_NAME_LEAK (apply_memory._sealed_named): o summary que cita pelo nome um selado, com presente que não sabe dele (nem portador, nem saber com ele no about ou o nome no texto), pede public_summary. Medido: 11 eventos citam um selado; 2 teriam sido recusados (shaka E000072 e E000033; o K0112 da Hinata fica para a mesa). Testes: tests/test_naruto.py#NarutoMaskTest.test_the_step_changed_in_the_turn_counts_in_the_same_turn, tests/test_heritage.py#SealedBeingTest.test_the_sealed_name_does_not_ride_the_summary. Levantamento: b47eafa:dev/levantamento_mascara_e_selado.md (RPG), cc3c1ca (DEV).

Leva 381 (Demiurgus, 2026-12-31; o autor: 'Sim, os três') · Achado [DEV] shaka_tenshinkage T000064, o cast não via a afinidade posta no mesmo turno, resolvido no sistema: engine/rules.py#staged_abilities aplica à ficha, pelo apply_op, os ops do turno aberto no abilities.* de quem age, e o cast (magic.with_staged_abilities, antes só as disciplinas), o check e o attack (checks._who) e a tropa leem por ele; PV e mana ficam de fora. Aviso novo AFFINITY_UNSET (validate): ficha com jutsu de natureza e sem abilities.affinity (na shaka: Danzō, Hiruzen, Kakashi, Kurama; o databook tem a natureza em 2 de 155). Teste: tests/test_naruto.py#NarutoStagedAbilitiesTest. Levantamento: e79bb46:dev/levantamento_rascunho_abilities.md (RPG), e965719 (DEV).

Leva 380 (Demiurgus, 2026-12-31; o autor: 'Ficha verdadeira') · Achado [DEV] shaka_tenshinkage T000060, o engine train rolava com a máscara e o validador do relógio conferia pela ficha (TRAINING_CLOCK, turno descartado), resolvido no sistema: o train e o aprendizado de jutsu (engine/checks.py#run_train, #run_learn) rolam pela ficha verdadeira, como o validador; o rules/checks.json#mask.not_capped do Naruto diz o treino (o que o tutor vê segue pela máscara). Consequência: o tutor abaixo do rank verdadeiro recusa (TUTOR_RANK; o Kakashi A não ensina o Shaka SS). O TRAINING_WEEK_DUE e o TRAINING_SCENE_UNRECORDED dizem a unidade do universo (Naruto: 6 h = 1 dia; o texto dizia a semana de 20 h do MT). Teste: tests/test_naruto.py#test_training_is_the_true_sheet_under_the_mask e #test_the_week_due_speaks_the_day_of_the_universe. Levantamento: 51be11f:dev/levantamento_treino_mascara.md (RPG), 08c1f16 (DEV).

Leva 379 (Demiurgus, 2026-12-31) · Achado [DEV] shaka_tenshinkage T000055, o TRAINING_SCENE_UNRECORDED avisava com as horas gravadas, resolvido no sistema: engine/apply.py#writes_training (o caminho training.<arte> ou o campo training inteiro) decide o aviso e o fechamento da rotina, que liam só o prefixo 'training.'; o PATH_NOT_FOUND do inc diz o set no mesmo caminho, que cria o que falta, e avisa que o set no campo pai troca o que já estava nele (engine/ops.py#INC_FIRST). Teste: tests/test_training.py (test_scene_training_without_hours_warns, test_the_first_hours_of_an_art_say_the_set). E a parte do SL da leva 377 (o autor: 'classe de combate muda de acordo com a classe do caçador'): o rules/ranks.json#art_names do SL lê a classe de corpo (lutador, tanque, assassino, atirador; sem classe, 'classe de combate'); teste tests/test_solo_leveling.py#test_the_combat_class_is_named_by_the_hunter_class. Levantamento: 0ab1b30:dev/levantamento_treino_e_classe_sl.md (RPG), 7409400 (DEV).

Leva 378 (Demiurgus, 2026-12-31; o autor: 'Sim, os três') · Achado [DEV] shaka_tenshinkage T000054, o check de Enganação quebrava no Naruto (AttributeError) desde a P-11, resolvido no sistema: o rules/checks.json#skills.enganacao do Naruto tinha "listener": true e ganhou a tabela de quem ouve a mentira, a do MT e do SL (confia vantagem, neutro normal, contradiz desvantagem, sabe cai sem dado); tests/test_project.py#EverySkillRunsTest roda toda perícia de todo universo numa ficha neutra e reprova o erro de Python e o listener que não é tabela; o BAD_INPUT dos comandos que rolam (check, attack, cast, area, clash, initiative, train, tropa) diz que é defeito do engine, manda anotar o achado e dá o engine roll --campaign --turn. O T000054 rolou a conta certa à mão (1d20+14 contra CD 30): sem retcon. Levantamento: 2307745:dev/levantamento_ouvinte_naruto.md (RPG), 051be9e (DEV).

Leva 377 (Demiurgus, 2026-12-31; o autor: 'Pela escola') · Achado [DEV] shaka_tenshinkage T000047, o ⚙️ do Naruto dizia 'rank espada' para o taijutsu, resolvido no sistema: rules/ranks.json#art_names (por universo; sem ele, a chave) dá o nome da arte do corpo, pela escola da ficha (by_school) ou pelo padrão, e R.art_name o escreve em toda linha que o jogador lê (⚙️, ⚖️, disputa, treino, CD passiva, dano do attack, régua de combate); R.art_key aceita o nome na entrada (--rank-of taijutsu, train --art kenjutsu). O Naruto: taijutsu, kenjutsu na escola kenjutsu. O mesmo buraco fazia o desconto do Hachimon (rules/combat.json#body_price, NSM §18) ler uma disciplina que não existe: agora lê o taijutsu da ficha. O Mushoku Tensei e o Solo Leveling não mudam. Teste: tests/test_naruto.py#NarutoArtNameTest (reprova sem a correção). Levantamento: 57de224:dev/levantamento_nome_da_arte.md (RPG), 5ccf778 (DEV).

Leva 376 (Demiurgus, 2026-12-31; o autor: 'Sim, os quatro') · Achado [DEV] shaka_tenshinkage T000046, a máscara posta no próprio turno não capou o check, resolvido no sistema: a leva 373 lia só o `op add`, que não existe no engine (engine/ops.py#OPS), e o teste dela usava esse op; agora o check lê o `op append conditions {id: mascara}` do turno proposto (engine/checks.py#masked_in), o cast do mesmo turno acima do degrau recusa MASK_ABOVE (engine/magic.py#plan_cast), e a recusa MASK_UNRECORDED e rules/checks.json#mask.record do Naruto dizem `op append`. A física da 373 não muda; o T000046 foi sucesso com as duas fichas, sem retcon. Teste: tests/test_naruto.py#test_the_declared_ceiling_needs_the_mask_recorded (reprova sem a correção). Levantamento: 03ebf5f:dev/levantamento_mascara_append.md (RPG), c36f82c (DEV).

Achado [Design] shaka_tenshinkage T000006, a Hinata rápida demais (a parte de condução; a parte DEV foi a leva 361) · Fechado sem regra nova (Demiurgus, 2026-12-31; o autor: 'Fechar e corrigir a ficha'). Medido em 4 mesas: das 24 NPCs em quer ou quer_muito, 14 têm o primeiro gesto de desejo já na primeira cena com o PC e só a Hinata gerou queixa; a espera geral do quer_muito quebraria o gosto das outras mesas (o Don pediu as obcecadas, leva 148). O que segura a tímida é a ficha dela: a leva 361 (o ato espera a primeira cena de jogo e o 💗 dá o ritmo pelo person.governa e teme) bastou, e do T000011 ao T000041 ela não se declarou fora de hora. O que sobrou é dado da mesa: o por_degrau.quer_muito da Hinata ('se declara de uma vez, sem gaguejar') contradiz o person dela e a obra; o Mestre o reescreve por /retcon.

Leva 375 (Demiurgus, 2026-12-31; o autor: 'Sim, os três') · Achado [DEV] shaka_tenshinkage T000025–T000043, o chakra do Kage Bunshin que não voltava ao desfazer e o clone desfeito que ficava na ficha, resolvido no sistema: a condição com rules/combat.json#conditions.<id>.share devolve a sobra (o campo × os desfeitos, até o teto) quando o turno baixa o count ou a remove, pelo apply (op by rules, aviso SHARE_RETURNED com a 💧), em todo universo; a condição com ends_on que a ação ou a prosa (fora do menu) desfaz e fica na ficha ganha CONDITION_NARRATED_END. O Naruto declara os dois em conditions.clones (cânone cap. 433: a sobra volta) e o gasto do clone sai do chakra_each dele. Medido: o detector bate só no T000035 em todas as mesas, 0 falso. Teste: tests/test_naruto.py#test_the_dispelled_clone_gives_back_its_chakra_and_the_narrated_dispel_is_warned. Levantamento: e5ba2d9:dev/levantamento_clone_chakra.md.

Leva 374 (Demiurgus, 2026-12-31; o autor: 'Sim, como aviso') · Achado [Design] shaka_tenshinkage T000041 (desfeito no T000042), a vida íntima do PC como munição de vilão sem causa, resolvido no sistema para toda mesa: rules/social.json#private_life (base, todo universo herda); o apply avisa PC_PRIVATE_LIFE_UNCAUSED na decisão fora de cena de NPC hostil ou frio ao PC que cita alguém da vida íntima do PC (romance, o quer da escada, vínculo ≥ bond_at_least) sem causa de antes do turno (laço, facção, fio ou evento com os dois), e o NPC_TIE_UNRECORDED não pede o laço de alavanca desse par; o lance 'dramatica' da iniciativa com o PC diz o wants da aresta e a regra e docs/state_format.md. Medido em 94 decisões de hostil em 7 mesas: 1 acerto, 0 falso (a casa Redbat da don_asura é causa). Teste: tests/test_knowledge.py#test_hostile_offstage_citing_pc_private_life_without_cause_is_warned. Levantamento: a96c542:dev/levantamento_vida_privada.md.

Leva 373 (Demiurgus, 2026-12-30; o autor: 'Recusar sem a máscara') · Achado do DEV shaka_tenshinkage T000029/T000033, "o d20 vira ruído", na branch da mesa. O que o autor queria: a CD do Kakashi soma atributo e domínio (10 + ESP 18 + sensoriamento A +6), e o mãos leves do Shaka só o atributo (AGI 33). Fechado sem mexer na régua: o caminho 2 (30/12) já faz furtividade e mãos leves somarem o domínio furtividade, e a ficha do Shaka não tem esse domínio, então somou E (+0); dar o domínio ao Shaka é da mesa (/retcon), não do engine. O que faltava no engine: o turno dizia "no teto de genin que o jogador declara" e a máscara nunca foi gravada, então rolou a ficha verdadeira. Agora o check do PC com o teto dito no --purpose recusa sem a condição mascara (MASK_UNRECORDED), e a máscara posta pelo próprio turno já vale no teste dele. Teste reprova no código antigo. Levantamento 77f11de:dev/demiurgus/naruto/levantamento_mascara_declarada.md. Feito também no AgentApollo-Dev.

Leva 372 (Demiurgus, 2026-12-30, P-15, o Modo Sábio inteiro; o autor: 'Pode resolver isso da CA' e 'Pode fazer o Vit e o rank') · Achado ao migrar a shaka: entrar no Modo Sábio recusava o turno (AC_DERIVED, o +4 da AGI na CA gravada). Sistêmico: todo estado com mechanics vale na hora do dado e não regrava a ficha; a CA, o PV e os feitos casuais gravados medem a ficha sem ele (effective_attribute states=False) e a CA sobe no golpe (R.state_ac, no attack e no --dc ac:). Naruto (NSM §25): +4 nos três físicos (o VIT entra, P-14) e o +1 rank efetivo nos jutsu sai do Mestre para o engine (mechanics.rank_bonus; o cast soma como o estágio da herança). Testes reprovam no código antigo. Levantamento 9030350:dev/demiurgus/naruto/levantamento_modo_sabio_estado.md. · commits 61a62b2 e a9808bc. Feito também no AgentApollo-Dev.

Leva 371, a cauda (Demiurgus, 2026-12-30; RPG e07e30b) · Ao migrar a shaka_tenshinkage no Dev (o autor: 'Ela resolva'), o pc_shaka tinha stats.casual_feats e casual_feats_band nas chaves velhas (CHAKRA, VEL, VONT): o ATTR_RENAMED agora leva os feitos casuais junto (Universe.attr_migration diz as imagens de cada atributo novo, a do que deu o valor e ao menos uma de cada outro, até o máximo da regra, e a faixa). A mesa foi migrada no Dev por um meta.retcon (T000031; as 10 fichas, PV e CA iguais; os feitos casuais que faltavam; o Kakashi com furtividade A, faro e Sharingan coberto, o pendente da leva 369; a trajetória do Hiruzen) e valida sem erro. Achado na mesma migração: o Modo Sábio da leva 370 recusava o turno de quem entra (AC_DERIVED); feito na leva 372 (P-15). Feito também no AgentApollo-Dev.

Leva 371 (Demiurgus, 2026-12-30, os seis atributos base (P-14; o autor: 'geralmente são 6 atributos: Força, agilidade, vitalidade, inteligência, sabedoria e carisma'; pop-up: 'Aprovo', 'Espírito (ESP)', 'Do atributo espiritual', 'Vão para o espiritual')) · Sistêmico: o papel CON do engine que era a Sabedoria vira SAB (CON fica o da conjuração); todo universo declara os seis com o nome do mundo e o do D&D em rules/attributes.json#roles (MT: SAB = CON Controle; SL: SAB = PER, conjuração INT, SOR extra; Naruto: SAB = ESP), o Mestre acha por engine rules sabedoria em toda mesa, e o SixRolesTest cobra que cada papel tenha atributo próprio e que a tabela bata com o engine. Naruto: CHAKRA INT FOR VEL VONT CAR → FOR AGI VIT INT ESP CAR; VEL vira AGI; nasce a VIT (a energia física, NSM §5: PV e Resistência; piso sta×4 do databook); CHAKRA e VONT viram o ESP, o Espírito (a energia espiritual, NT-CAN-49: lançar e resistir jutsu, percepção, intuição, vontade); o chakra fica só recurso. A ficha v3.0 recusa com ATTR_RENAMED e as ops (AGI = VEL, VIT = FOR, o PV não muda; ESP = máx(CHAKRA, VONT)). Depois, a pedido do autor ('faça recusar a ficha velha'): o check, a passiva e o ataque recusam a ficha v3.0 com ATTR_RENAMED e as ops (Universe.sheet_attribute), nunca KeyError. Levantamento 2069e64:dev/demiurgus/naruto/levantamento_seis_atributos.md. · commits 0b9c733 e o da recusa

Leva 370 (Demiurgus, 2026-12-30, Modo Sábio, Intenção de Matar e agarrar (varredura de lacunas da 369; pop-up do autor: as quatro recomendadas)) · O Modo Sábio vira a condição modo_sabio (o engine soma os +4 em FOR e VEL; +6 no corpo, o maior com o faro, sem os olhos; +6 sentindo chakra, sempre; entrar tem o preço da §25, salvo o traço sage_entry). A Intenção de Matar só faz rolar quem está 2+ níveis de domínio abaixo (--intencao, KI_NO_FREEZE; 3+ abaixo a falha vomita ou desmaia). Agarrar e escapar somam a arte do corpo dos dois lados. Teste: NarutoSageKillingIntentGrappleTest, reprova no código antigo. Levantamento 23f4af3 (RPG) / 59de0be (DEV). · commit 71ea550

Leva 369 (Demiurgus, 2026-12-30, furtividade como domínio, os dois canais e os sentidos (achado shaka_tenshinkage T000026–T000029; o autor: 'Aprovo o caminho 2', 'Sim aos três')) · Quem se esconde soma a furtividade (mãos leves é dela); quem procura o corpo é percepcao_corpo, 10 + INT + furtividade + o melhor sentido (faro, Byakugan, Sharingan aberto +5; névoa −5 na vista); o chakra segue a disputa sensing, e o sensoriamento pelo dōjutsu só com dojutsu_ativo; --ocultacao para o jutsu de ocultação. Teste: NarutoStealthChannelsTest, reprova no código antigo. Levantamento 664ee00 (RPG) / 59de0be (DEV). · commit 026cea7

Leva 368 (Demiurgus, 2026-12-30, contra alguém o dado decide (o autor: 'd20+33, 1 no dado, 34 contra 36: raspando? nem sentido faz')) · Sai o 'raspando' da 367; checks.json#person_rolls; o golpe volta a ranks.json#scale_resolution; a tabela D&D→Naruto em attributes.json#dnd_crossing. Depois, a trava das regras (6b1d824): tests/test_project.py#RuleGateTest e dev/trava_regras.json. · commit 048a92e

Leva 367 (Demiurgus, 2026-12-30, a máscara do PC e a suspeita (achado shaka_tenshinkage T000026)) · A condição mascara capa atributo e domínio pela escada §56 (checks.json#mask); Intuição × Enganação grava suspeita, Percepção × Supressão dá a certeza (--ve-mascara, --motivo). · commit 1249287

Leva 366 (Demiurgus, 2026-12-29, achado do DEV shaka_tenshinkage T000013–T000028, reescrito pelo Mestre como erro do sistema: 'o mais fraco nunca vence pelo plano'; o autor: 'Você tá me dando resolução merda. Só quer fechar o achado invés de ver como um erro sistemático do rpg', 'faça Kabuto do nosso sistema vs Kakashi'; pop-ups: 'Contra o PC sempre rola, todo mundo', 'Alvo que não sabe, sem domínio', 'Os dois, em todo mundo'; conduta 'Você faz, sem designer'; 'Todo achado é erro sistemático do RPG') · Medido no engine com o cânone: o Kabuto (CHAKRA 18, ninjutsu A) suprimindo contra o Kakashi (INT 20, sensoriamento A) rolava +18 contra a passiva 36 (o próprio domínio não somava sem --rank-of), e o genin (+14) só passava no 20 natural; a disputa sensing do Naruto (NSM §57-1 ③) quebrava com KeyError, e a escala resolvia sem dado contra o PC (o Kakashi 2+ acima acertava sem rolar; o PC 3+ abaixo 'não chegava'), contra o NSM §32-3 ② e §56-2 (a dispensa nunca declara o PC descoberto sem rolar; é teto do Mestre). Feito em todo universo: (1) `checks.json#scale_vs_pc` (engine/checks.py#pc_always_rolls) no check, na disputa, no attack, no cast que ataca a CA e na tropa: contra o PC o dado roda (NPC 2+ acima → vantagem; PC 3+ abaixo → desvantagem, e o acerto não fere: ganha posição, tempo ou o objetivo, combat.json#gap_ceiling); (2) `checks.json#opening` (--abertura "<truque>" no check, na disputa e no attack, também --cast): o alvo que não sabe do truque defende só com o atributo (sem o domínio na passiva e na disputa; na CA, sem o domínio que defende e a escola), sem a dispensa a favor dele, uma vez por truque e por alvo (OPENING_KNOWN pelo conhecimento dele, OPENING_USED pela rolagem anterior); os casos da obra ficam no Naruto (opening.canon: Zabuza, Neji, Icha Icha, Kabuto); (3) as disputas do Naruto com `sides` e `tie` (sensing: CHAKRA + ninjutsu × INT + sensoriamento; genjutsu: CHAKRA + genjutsu × VONT + genjutsu), e a perícia com `contest` (suprimir_chakra) roda d20 contra d20 pelo `check --skill`; (4) quem age soma o próprio domínio da perícia por padrão, como quem resiste já somava. Conduta: agents/narrator.md (pista que entrega o PC sem vir do que ele fez; o bentô do T000015) e agents/npc.md (o NPC não conclui do PC além do feito como ele apareceu; o 'nem jōnin' do T000026). O piso da régua ganhou a exceção do TM-20 do autor (NSM §32-4: o teto que o jogador declara vale; o piso é contra o Mestre): attributes.json#task_bands.narrate, scale_rules, o 📏 do turn new e do recap. Depois da simulação: o Kabuto contra o Kakashi vai a +24 × +26 (38%; com abertura, 66%), o genin a +18 × +26 com desvantagem. Playtest de genin pedido pelo autor ('veja se eu consigo simplesmente brincar de ser um genin normal'): três turnos na cópia da mesa (os guizos no teto de genin, o tapa do Kakashi, o almoço no Ichiraku) e mais três consertos que saíram dele: o travel dentro da mesma vila anda em horas (--hours, sem rota nem --days; duas vilas seguem pedindo --days), o 📚 de uma recusa aponta só o universo da mesa (o UNKNOWN_ITEM do Naruto citava o solo_leveling) e o price sem item diz o vizinho da tabela (lamen → lamen_barraca); o duelo de elite diz o rank do universo (A+, não Santo+). A mesa terminou com 0 erros e os mesmos 32 avisos de antes (dívida das fichas). O Demiurgus ganhou a regra: todo achado é erro do sistema e se segue pelas ramificações (dev/demiurgus/README.md). Testes: tests/test_naruto.py NarutoWeakerWinsByPlanTest (5) e NarutoTravelTest (2 novos), test_rules (a disputa contra o PC rola com vantagem).

Leva 365 (Demiurgus, 2026-12-29, achado do DEV shaka_tenshinkage T000022, RECUSA_FALSA; o autor: 'Novo achado') · A entrada «Dar cobertura pro Sasuke e jogar umas shurikens escondido. Tudo isso em nivel genin ou seja, Kakashi pode me achar.» recusou com PC_SPEECH_INDIRECT: o _vocative contava todo «, Nome» como chamado, e o «ou seja, Kakashi pode» é sujeito. Agora o nome depois da vírgula seguido de palavra minúscula é sujeito ou lista, não vocativo; seguido de pontuação, fim ou outro nome («, Rei Konrad.») segue vocativo (`engine/apply_narrative.py#_vocative`). Medido nas entradas de todas as mesas do DEV (73 com vocativo pela regra velha): mudam 12, a do Shaka e 11 que não são fala (listas como «com Gerard, Frida e Pernida», «Rolf contra Gerard», linhas de OOC); o «É uma boa oferta, Rei Konrad.» da dante T000178 segue vocativo. Teste: `test_narration…test_declared_pc_speech_is_direct_speech` (o sujeito, a lista e o nome composto).

Leva 364 (Demiurgus, 2026-12-29, achado do DEV shaka_tenshinkage T000018, AVISO_FALSO; o autor: 'Tem um novo achado') · O turn add recusou com CONSEQUENCE_LINE e pediu «💧 chakra 14000 → 13997»; com a linha posta, o apply seguiu avisando CONSEQUENCE ('mudança de PV/mana/dinheiro do PC sem linha visível'). A causa: o audit da narração (`engine/narration.py`) procurava a lista do MT escrita à mão (PV, mana, cobre, prata, ouro). Agora a palavra vem do universo (`consequence_words`): PV, 💧, 💰, o rótulo do recurso (universe.json#resource) e o dinheiro (rules/economy.json#unit_label, unit e o novo unit_symbol); o MT, sem unit_label, segue com cobre, prata e ouro. A varredura achou o mesmo furo no Solo Leveling: a klein escreve o dinheiro com ₩ e passava só por acaso ('dente de ouro', 'Touro', 'tesouras'); o SL ganhou unit_symbol ₩. Medido no DEV, falhas de CONSEQUENCE nos últimos 400 turnos, antes → depois: shaka 1 → 0, klein 7 → 3 (T000195, T000198 e T000285 mudam dinheiro ou mana sem linha nenhuma: falha de verdade), don 0 → 0, giraud 0 → 0. Teste novo, reprova no código antigo: `test_narration…test_consequence_line_speaks_the_universe`; o `test_project.EngineWorldWordsTest` baixou o narration.py de 4 para 3.

Leva 363 (Demiurgus, 2026-12-29, achado do DEV shaka_tenshinkage T000012, AVISO_FALSO; o autor: 'Demiurgus Naruto tem um novo achado') · O AGENDA_MET avisou sobre o SCH0003 (o teste dos guizos de amanhã) no mesmo turno que o criou: o Kakashi marcou o teste com o Time 7 em cena, e o _check_agenda_met lê o world.json já com o append do lote, então o agendado recém-nascido 'encontrava' os atores e era carimbado met. Agora o agendado que o próprio turno acrescenta (op append em agent_state/world.json#scheduled) fica fora do aviso e do carimbo; o encontro de um turno seguinte, antes do prazo, avisa como antes (`engine/apply_npc.py#_check_agenda_met`, `docs/state_format.md`). Teste novo, reprova no código antigo: `test_world_tick.ScheduledHourTest.test_agenda_born_in_the_turn_does_not_warn`. Na mesa do Shaka o SCH0003 ficou com `met` do T000012: ele não se cumpriu e segue pending, e o carimbo só cala o aviso de um encontro com o time antes do amanhecer, quando o agendado vence; nada a fazer na mesa.

Leva 362 (Demiurgus, 2026-12-28, achado do DEV shaka_tenshinkage T000011, AVISO_FALSO; o autor: 'Teve um achado novo… entra no modo demiurgus de naruto para resolver') · O SKIP_PAST_DESIRE avisou no pulo de 260 min com a Hinata no scene.present, mas ela tinha saído às 14h com o Time 8. A causa: o scene.present é a cena do fim do turno, e o Mestre a deixou ali; reaplicado numa cópia sem ela, o turno passa limpo. O que travava o caminho certo: a NPC que estava na cena do turn new, decide com initiative e sai no meio caía no _check_offstage_initiative, e o --motive desejo de quem não está na escada era recusado (NPC_NO_MOTIVE). Agora quem estava na cena antes e saiu decidiu em cena (apply_npc: present | seen); o aviso diz para tirá-la do present, e docs/state_format.md e rules/narration.json#skip_request dizem que o present é o fim do turno. Teste: GmArcTest.test_npc_who_leaves_mid_skip_is_out_of_the_closing_scene (reprova no engine velho). A mesa: o scene.json do Shaka ainda põe a Hinata no telhado (OOC ao autor). · commit da leva 362

Leva 361 (Dev, 2026-12-28, achados da sessão zero no DEV: shaka_tenshinkage T000006–T000007 e klein_orleans T000280; o autor: 'resolva os achados que estão em AgentApollo-DEV'; 'romance pode ser aberto, só não intimidade') · **O PC de 17 anos com o desejo aberto:** o appearance do Shaka dizia '18 anos' e o birth (ano −18, outono) dava 17 na primavera do ano 0; o Mestre faz ano menos idade e esquece o aniversário por vir (medido: klein 26 fichas, giraud 1, dante 2, demo 2, todas um ano abaixo do escrito). Agora a ficha que o lote cria ou cuja idade muda é recusada com as duas divergentes (AGE_WRITTEN, a recusa dá o ano que acerta) e o validate avisa nas velhas; e com o PC fora do romance (oracle.pc_minor: idade, corpo, raça) não há desejo por ele: pc_desire é None (sem escada do gosto), o 💗 vira a linha ⛔, o --motive desejo é recusado (CONTENT_POLICY) e o DESIRE_UNSHOWN cala. A trava do romance com menor (AGENTS §13) ficou como estava. **A Hinata que se declarou na primeira cena (parte DEV):** o 💗 dá o ritmo da ficha (person.governa e teme) e, na primeira cena de jogo da NPC com o PC (memory.met_in_play), o quer_muito mostra o gesto do degrau quer; o ato máximo espera cena construída. A condução segue com o Designer. **A missão de dois times:** universes/naruto/rules/guild.json#quest_card.joint (uma quest, o PC em accepted_by e os outros em party; quem designa junta; o pagamento é o líquido do PC, TM-28), no índice do rules e em docs/state_format.md. **A guarda da klein (T000280):** já era o SL-101 da leva 330 (05cc6907): fechado sem código. Testes: test_the_written_age_matches_the_birth, test_a_pc_under_age_has_no_desire_from_anyone, test_the_card_shows_the_step_and_what_the_desire_does, test_a_universe_without_policies_inherits_the_project_conduct; reprovam no código antigo.

Leva 360 (Demiurgus, 2026-12-28, Naruto-05 da sessão zero no DEV, shaka_tenshinkage T000001–T000002; o autor: 'agora nenhuma NPC tem gosto pelo PC. Erro no Rework feito'; pop-ups: 'Jogador diz', 'Eu rodo novamente com o Mestre, você deixa via OOC para ele', 'Ninguém deixa de notar') · A leva 246 fez os draws opcionais porque a cadeia velha (o gosto pela raça, o 💞 pelo CAR) dava o gosto sem eles; a leva 355 apagou a cadeia e o degrau inicial passou a depender só do with_pc.bate, que só aceita traços dos draws (SHEET_DRAW_UNKNOWN). Nenhum PC das mesas tinha draws (dante, don, giraud, shaka), então as 6 rolagens que saíram (4 na dante, 2 no Shaka) foram todas com bate 0, sem aviso. Agora: oracle.ladder_start_roll recusa a ficha nova com o PC sem 2+ draws (DRAWS_MISSING, a recusa diz para perguntar ao jogador) e o validate avisa; o registro grava draws, e o dado velho, sem a chave, rola de novo quando o turno grava o with_pc.bate da NPC (turns.stub_roll_ops; vale o maior degrau, redo_of no log, o 💞 diz) e o _validate_ladder lê o último dado; com o CAR do PC em 31+ o pior degrau é nota (social.json#npc_sheet.ladder.start.floor_by_car, pelo valor porque a faixa 31+ tem outro índice em cada universo). Teste: SheetTest.test_the_ladder_needs_the_pc_draws_rolls_again_once_they_exist_and_the_divine_band_always_notices (reprova no engine velho); o fixture do esboço em test_narration ganhou draws. · commit da leva 360

Leva 359 (Demiurgus, 2026-12-28, Naruto-04 da sessão zero no DEV, shaka_tenshinkage T000002; o autor: 'a Biju ficou limitada a 9,99m e tem jutsus como Susenju do Hashirama que é bem maior do que 10 metros', o Shinsūsenju) · A regex de altura (engine/portrait.py HEIGHT, a ficha, e apply_narrative.py HEIGHT_SAID, a prosa da primeira aparição) só casava um dígito antes da vírgula ('1,68 m'), então a Kurama de 70 m, o Shinsūsenju, o Susanoo, a invocação gigante e todo corpo de 10 m para cima eram recusados por PORTRAIT_HEIGHT; a mesa contornava citando a cabeça de 9,5 m. Agora as duas aceitam qualquer número de metros, com ou sem decimal ('70 m', '12,5 m'); '10 mil' segue fora. Geral, sem dado de universo. Teste: NarrationAuditTest.test_giant_height_counts_on_the_sheet_and_in_the_prose (reprova no engine velho). · commit da leva 359

Leva 358 (Demiurgus, 2026-12-27, Naruto-02 e Naruto-03 da sessão zero no DEV; pop-ups: 'Marca da alma', 'Só com patrono', 'Indra+Ashura somados') · Naruto-02: só o reencarnado com patrono passava de 30, e três bênçãos presumiam a entidade. Agora config.divine_soul (rules/origins.json#mundo_pleno_dials.divine_soul, attributes.json#ceiling.divine_soul) é a marca da alma divina com qualquer origem: abre o teto divino no check_levels; O Olho Concedido, Chakra sem Fundo (refil source_refill.per_exchange.alma_divina, o mesmo 0,15 do patrono) e O Nome que Não se Copia ganham without_patron; Proteção do Patrono e A Intervenção ficam requires_patron (BLESSING_NEEDS_PATRON recusa a ficha sem patrono); a Bênção que cresce vale para a alma divina sem patrono (REWARD_BLESSING). Naruto-03: rules/origins.json#cells, a escada das células pela obra (o Sábio dividiu o chakra entre Indra, o espiritual, e Ashura, o físico; Hashirama é a reencarnação de Ashura): hashirama 2500 e até 25, ashura e indra 7000 e até 30, sabio 14000 (as duas metades) e até 30; O Chakra do Sábio declara cells: sabio, o engine recusa a reserva abaixo (CELLS_BELOW) e a bênção é o porquê do teto sem stats.ceiling (rules.cells_tier); who_reads diz que NPC cobiça pelo degrau que conhece; regeneração na prosa. De carona: o import local do R no check_levels escondia o do módulo. Teste: NarutoEntryPointsTest.test_the_divine_soul_needs_no_patron_and_the_sage_cells_sit_above_hashirama (reprova no engine velho). · commit da leva 358

Leva 357 (Demiurgus, 2026-12-27, o forte_escala_rapido do Naruto; o autor: 'sem piso, de propósito, mas deve chegar ao SS'; pop-up: 'Treino sem teto') · O dial não tinha piso nem caminho: o treino diário parava em C no domínio e 20 no atributo, e S/SS pedia o marco de feito (PROMOTION_FEAT). Agora `progression.json#training_clock.daily.dial_ceiling` troca o teto só do PC com o dial (atributo até 30, domínio até SS, o dial é a fonte), pelo `rules.training_daily` que o apply, o `train` e o feito leem; acima de 20 a ficha ainda leva o `stats.ceiling` com o porquê. Teste `test_the_fast_dial_trains_without_ceiling_up_to_ss` (reprova no antigo, passa no novo).

Leva 356 (Demiurgus, 2026-12-27, os pontos de entrada do Naruto e o Naruto-01; o autor: 'as coisas do Naruto RPG não foram trazidas ... Só tem 1'; pop-ups: 'As cinco', 'overpower é isso, disciplinas e atributos SS', 'acima de 30 seria para reencarnação divina') · A T-111 estava 'feita' com a tabela das seis eras colada num registro e um preset só (o ano 0); o teste dela só pedia que o registro existisse. Agora: canon/history/entry_points.json com um registro por era (ano, preset, o que abre) e a regra de divergência; cinco presets novos (naruto_alvorada_terceira_guerra −13, naruto_vespera_noite_da_kyuubi −12, naruto_sombra_golpe_uchiha −5, naruto_retorno_shippuden 3, naruto_guerra_quarta_guerra 4), com o Kage de cada vila na era, agenda, relógios, lugares e fios; o Iwagakure, que faltava em todos, entrou no ano 0 também; a fila do cânone ganhou nove eventos antes do ano 0 (Kannabi a Oto), comprimidos pela régua do canon_time, provisional. Engine: o preset diz canon_queue_from {id, dias} e a fila começa ali (world.canon_queue; o que vem antes é passado; a Alvorada punha a Terceira Guerra na mesa do ano 0); canon.work_age (a idade da obra na data, com born_year nos cards de flashback: o databook dá ao Obito 13, a idade da 'morte') e validate CANON_UNBORN e CANON_AGE (menor na obra não vira adulto sem o dial); o 🎂 diz a idade e o menor; config.canon_age sem padrão em preset nenhum (o DB3 + 2 é da mesa do autor) e CANON_AGE_UNASKED na sessão zero. Naruto-01 (agentapollo-dev): o Poder Inicial era a escada de posto; agora starting_power = overpower · forte_escala_rapido · definido_na_criacao · canonico, com o piso do overpower SS em toda disciplina e atributo ≥ 26 (attr_base, genérico no _power_floor), e starting_post à parte (academia … Kage, sem vila); o teto de atributo passa de 30 só na origem de divine_origins (reincarnated_with_patron). De carona: o ano no rótulo do universo (calendar.year_label; o Naruto e o SL saíam 'K0' em seis lugares). Teste: NarutoEntryPointsTest (3, reprovam no engine e nos dados velhos); quatro testes que dependiam do canon_age escondido escolhem o dial. Só no Forte_escala_rapido o piso ficou sem número (o autor não decidiu). · commit da leva 356

Leva 355 (Demiurgus, 2026-12-27, a cadeia velha apagada; o autor: 'Pode apagar o código velho da cadeia de NPCs'; pop-up: 'Apagar e migrar as 4') · Medido antes: a cadeia velha ainda valia para 4 adultas da dante que nunca a rolaram (Helga, Lina, Marta, Mira); foram à ficha curta pelo dado novo (dante T000277: nota, nem_nota, curiosa, nem_nota), e o conjunto das obcecadas era igual ao do quer_muito (don 3, dante 4). Saíram o 💗 do gosto pela raça (desire_match, as faixas, o author_override), o 💞 pelo CAR (pc_interest, chance, leitura), o 🌹 (npc_temperament: temperamento, guarda, fetiche, a evolução) e a obsessão por dado, com o código em oracle, turns, cli, apply, apply_narrative e validate, e 46 testes. O que ainda servia passou para o degrau: o 🫂 diz o degrau e o pensa (e o texto da ficha velha, sem dado), a linha 💗 'o desejo aparece' sai no quer e no quer_muito (o quer_muito age primeiro), DESIRE_UNSHOWN (na 3ª decisão; no quer_muito, na 1ª), INTEREST_NO_TRAJECTORY ao chegar ao quer, NPC_NO_TOPICS, a procura e o motivo desejo; antes, a NPC nascida na ficha nova (toda NPC do Naruto) nunca os ganhava. O PORTRAIT_FIRST_LOOK pede os seios na adulta do attracted_to com body_scale e chest (era só o SIM do 💗 velho). O author_profile é do autor: as 3 linhas que citavam o 🌹 e o 💗 velho ficaram para ele trocar. Teste: DesireShownTest refeito pelo degrau (falha no engine velho, passa no novo); test_temperament_traits vira test_trait_families. · commit da leva 355
Leva 354 (Demiurgus, 2026-12-27, a varredura refeita; o autor: 'Recusa acima de 20 sem fonte. NPC acima de 20 sem dizer o porque é inflar contra o PC. 20 é o teto humano. Existem poucos sobre-humanos no Naruto.'; pop-up: 'Capangas (minions), Tropas na guerra, Jogo de azar, Efeito do crítico') · A varredura das chaves que o engine lê e um universo não tem achou no Naruto mecânicas prontas do SL desligadas. Agora `naruto/rules/attributes.json#ceiling` cobra 20 de toda ficha (ATTRIBUTE_CEILING); acima, até 30, só com `stats.ceiling {max, why}` (os Portões, o Senjutsu, o corpo da Besta: o `jinchuriki.record` o pede na Bijū). Também entram `combat.json#minions` (o bandido, o capanga do Gatō, o Zetsu branco caem num golpe limpo), `#troops` só como horda e exército (o PC não chama pela semente: TROOP_SUMMON_OFF, guarda nova em `troops.strength`), `economy.json#house_games` (chō-han 50 a 0,95, três dados 49 a 1:1) e `checks.json#crit_effect`. Teste: `test_naruto.NarutoSweepTest` (2; o Kurama dos testes de criação ganha VEL 30 pelas caudas e o porquê). Fica fora: MT e SL ainda diferem em ~40 chaves cada, quase todas do Sistema do SL ou da economia de portal, que não cabem lá.
Leva 353 (Demiurgus, 2026-12-27, os furos da varredura; pop-up: 'Mensal pela régua', 'Pelo rank do jutsu', 'Pelos países da obra', 'A do MT, em ryō') · O Naruto não tinha aluguel, escala de obra, preço por país nem investimento: `price aluguel_*` dava UNKNOWN_ITEM e o `cast --escala` vinha sem obra. Agora `economy.json#rent` faz 6% ao ano, por mês (o quarto de um cômodo 5 mil ryō, a casa modesta 10 mil; o órfão genin mora com a pensão da vila). `ranks.json#work_scale` vai pelo rank do jutsu, de C (a muralha) a SS (a vila do Hashirama). `economy.json#regional_modifiers` traz Vento (água ×3, comida ×1,3), Água, Terra e Raio, e o preset semeia o bloqueio das Ondas como condição do mundo (×1,5 até a ponte). `domain.json#investment` é a regra do MT sem moeda, com exemplos do mundo ninja. O índice os acha. Teste: `test_naruto.NarutoEconomyGapsTest`.
Leva 352 (Demiurgus, 2026-12-27, N3; pop-up: 'Grupo com teto', 'Efeito, uso único', 'Exame da obra e datas provisórias' e, na Kyūbi, 'a maioria dos Jinchuriki uma hora conseguia usar a Biju igual Killer B') · O Kage Bunshin é `combat.json#conditions.clones`: o chakra se divide por N+1 e o ataque tem teto pelo rank (E1 a SS8). Desfazer 10+ de uma vez pede VONT. As ferramentas ninja ganham `effect` (o `price` mostra 🧰). O Exame Chūnin está em `guild.json#chunin_exam`, em quatro fases, e a promoção é por julgamento. A escada da Bijū vale para todo jinchūriki (`origins.json#sealed_power.steps`): vazamento, manto, trégua e parceria pelos dois caminhos (o modo de chakra do Naruto ou a transformação do Killer B), e por fim a fusão. Bench: Vale do Fim, Gai 20. A condição com `mechanics` soma no atributo (`rules.powers`). Testes: `NarutoToolsClonesExamTest`, `NarutoBijuLadderTest`.
Leva 351 (Demiurgus, 2026-12-27, o skip; o autor: 'em Naruto há muito mais skips do que nos outros universos. E temos que fazer o nosso Skip melhorar'; pop-up: 'O skip para sozinho' e 'Em bloco, por foco') · Medido numa mesa de Konoha descartável, o skip de 900 dias passava pelo Exame, pela invasão e pela deserção sem parar. A fila ficava parada no 1º evento, saíam 360 pendências iguais da designação do time e oito linhas ⏰ do mesmo relógio. Agora, no `time.skip` (engine geral): (1) o engine agenda a fila do cânone que o skip atravessa, pelo interval, com o dado no dice/log, e para no que o World decide (evento que caiu, interval ilegível, regime aberto); o evento do PC leva `actors` e `waits_pc: true`. (2) O skip para no primeiro dia do PC: agendado com ele ou na agenda, evento da fila cujo protagonista ele substitui, prazo de quest. Sai ⏸️ com o dia e o porquê, e o de hoje ainda pendente recusa (SKIP_TODAY). (3) O recorrente com `skip_block` sai em bloco: a designação genin paga cada missão na faixa do rank, soma no dinheiro do PC (o SKIP_FLOWS conta), rola 1d6 a cada 30 dias para complicação (o 1 fica pendente para o World) e deixa a fama pendente. (4) Toda linha repetida do tick vira uma (×N), e o relógio que andou vários segmentos, uma linha de/até. Testes: `test_naruto.NarutoSkipTest` (3) e `test_world_state` na linha de/até.
Leva 350 (Demiurgus, 2026-12-27, N3, o tempo do Naruto; o autor: 'Também não precisa pular anos. Esse tempo que você deu, aqui no RPG seria máximo de 1 mês e meio a 2 meses e meio' e 'A régua é menor') · A mesa comprime o tempo da obra: `naruto/rules/world.json#canon_time.by: fila` faz o ano do cânone andar pela fila, do ano de um evento agendado ao do seguinte em reta pelo dia (`world.canon_year`), e não pelo calendário. Leem esse ano a era do card (🪞 e 🎭), a idade da mesa (🎂 e CANON_AGE), o piso da era das canônicas e o TERM_NOT_YET_NAMED. A fila só barra pelo ano o evento sem interval do anterior já agendado. Antes, o evento do ano 3 nunca vinha numa mesa de meses. Os 2,5 anos do salto (fila_07) agora são 45–75 dias, e os eventos 10–16 ganharam intervalos provisórios (15–30, 5–15, 10–20, 0–3, 20–30, 3–7 e 30–60 dias). O PC envelhece pelo calendário; as canônicas, pela era. Sem a regra (MT e SL), o ano é o do calendário, igual a antes. Testes: `test_naruto.KonohaEntryTest` (a compressão) e o da era, que passou a andar pela fila.
Leva 349 (Demiurgus, 2026-12-27, P-11 leva D, a migração; o autor: 'continue com a leva D, nenhuma mesa está ativa') · As 62 NPCs da cadeia velha nas quatro mesas (don 19, dante 23, Klein 13, giraud 7) vão à ficha curta por um turno meta.config cada (don T000298, dante T000276, klein T000287, giraud T000074), com `config.npc_sheet: nova` e o texto velho mantido. O degrau sai do 🌹 velho (nem nota, nota, segura → curiosa, quer, quer com obsessão no dado → quer muito); o corpo sai do texto pela palavra e pela régua em cm do peito (o maior dos dois), e o que o texto não dizia, do dado das marcas; a pinta, o sinal ou a sarda já escrita vira o `skin_mark`; `with_pc.bate` fica vazio (o 💗 velho media o corpo dela pelo gosto do PC, a direção oposta) e o `pensa` é a linha do desejo dela. A ficha migrada (`migrated_from`) guarda a verruga já escrita (uma, a Berta da dante). O menu em aberto e a cena ficam iguais; validate 0 erros (don 17 avisos, dante 25, klein 1, giraud 2, antes 6). Teste: `test_npc_sheet.py`.
Leva 348 (Demiurgus, 2026-12-27, a sessão zero; o autor: 'coloque a opção na sessão zero… a sessão zero oferece todos os mundos, cuidado para não quebrar') · O Naruto ganha dois diais na sessão zero, no config e no ⚙️: `canon_age` (avançada: quem está abaixo de 18 na data vai ao DB3 + 2, nunca abaixo de 18, corpo adulto; obra: a idade da data) e `canon_regime` (sincronizado ou aberto, que o engine já lia sem a sessão zero oferecer). A idade é da campanha, nunca do card: o turno mostra 🎂 a idade da mesa na criação da canônica, e o validate recusa a ficha mais nova (`CANON_AGE`). O menu visível do Naruto ganha a idade, o PC no lugar de um canônico (`pc_no_lugar_de`), o regime e o desejo do PC (a escada das NPCs o lê); o build pede o desejo, o jeito de lutar e a descrição física. O preset de Konoha nasce com a idade avançada. A recusa de `--universe` lista os mundos e os pontos de entrada, e a skill de começar põe o mundo como a 1ª pergunta. MT e SL não têm os diais e seguem iguais. Teste: `test_naruto.py`.
Leva 347 (Demiurgus, 2026-12-27, P-11, o corpo das jovens; o autor: 'quem coloca é o Mestre. E colocar uma idade prende a uma campanha') · As 7 da geração jovem (Hinata, Sakura, Ino, Tenten, Karin, Karui, Fū) ganham `pessoa.corpo_adulto` no card, sem idade de mesa: a idade é a que o Mestre dá na campanha, e a ficha só recebe o corpo com 18+ (o teste cria a Hinata com 18 e com 16). Teste: `test_naruto.py`.
Leva 346 (Demiurgus, 2026-12-27, P-11 leva E e as marcas de pele; o autor: 'todo mundo tem uma pinta… no Canon vamos deixar somente as marcas canônicas') · As 19 canônicas do Naruto ganham no card o bloco `pessoa`: a voz pesquisada (bordão, jeito, como trata cada um, quer, teme, gosto, quem ama na obra, sem peso na escada), as `marcas_da_obra` lidas na seção Appearance da Narutopedia, e o `corpo_adulto` nas 11 adultas da obra. Mei, Karui e Mabui ganham card. O 🎭 do turno mostra tudo ao Mestre, e a ficha nova da canônica adulta copia o corpo sem dado. A canônica fica fora das 2 marcas e do teto (só as da obra). Na genérica, a marca de pele à vista sai do dado (15%, `profile.skin_mark`, 🔸; `SKIN_MARK_NO_DIE`), verruga nunca (`SKIN_MARK_WART`), e o teto da família cai de 0,25 a 0,15. Medida: pinta, sinal ou sarda em 33% da don, 43% da giraud, 25% da dante e 9% da Klein. Teste: `test_npc_sheet.py`, `test_naruto.py`.
Leva 345 (Demiurgus, 2026-12-27, P-11 leva C, a ficha da pessoa como padrão da mesa nova; o autor: 'antes de eu começar a campanha quero deixar tudo certo') · O `new_campaign` grava `config.npc_sheet: "nova"`: nessa mesa a NPC que nasce (create ou o esboço que se completa) vem na ficha da pessoa (`SHEET_REQUIRED`), salvo o patrono, e o `turn add` mostra o 💗 das marcas do corpo e o 💞 do degrau em que ela começa, com o d100 e os cortes. A raça com `body_scale: false` não tem marcas (a Bijū do Naruto). As mesas antigas seguem na cadeia velha até a migração (leva D); a mesa de teste também. O teste do 'disparou?' da leva B dependia do dado de um NPC antigo em cena (falhava às vezes) e ficou fixo. Teste: `test_npc_sheet.py`, `test_naruto.py`.
Leva 344 (Demiurgus, 2026-12-27, P-11 leva B, a ficha viva; o autor: 'pode continuar, antes de eu começar a campanha quero deixar tudo certo') · A ficha nova anda sozinha. O 🌱 do `turn new` mostra os gatilhos pendentes de quem está em cena, a promoção da curta (escada em quer, vínculo, fio, outro dia em cena) e a ficha parada há 5 dias. O apply pede a resposta do gatilho cuja âncora o turno mexe (`triggers_checked`, `TRIGGER_UNCHECKED`), e o que disparou pede a mudança em `profile.changed` e um gatilho novo (`TRIGGER_FIRED_NO_CHANGE`); a cena íntima com a ficha curta espera a inteira (`SHEET_SHORT_INTIMATE`). O tick do dia lista, longe do PC, o gatilho do dia, a que pensa nele sozinha (a reflexão sobe a escada) e a revisão. A iniciativa ganha o lance `evoluir` (motivo `gatilho:G1`), e o degrau quer da ficha nova vale como o 💞 quer para procurar o PC. O validate das mesas é o mesmo. Teste: `test_npc_sheet.py`.
Leva 343 (Demiurgus, 2026-12-27, P-11 leva A, a ficha nova da pessoa; o autor: 'Recomendado, não vai ter piloto cego, eu mesmo vou testar') · A ficha com `profile.sheet` (curta ou inteira, `social.json#npc_sheet`) não rola o 💗, o 💞 nem o 🌹: rola as marcas do corpo pelo povo (20/35/30/15 por região, com o corpo cheio comum) e o degrau inicial da escada (o gosto dela pelos `draws` do PC contra a faixa do CAR no universo; o 💞 velho lia os números do MT em todo universo). O validate confere os campos de cada ficha (`SHEET_FIELD`), o íntimo só em adulta fora do parentesco próximo (`SHEET_INTIMATE_NOT_ADULT`), a escada que só sobe (`LADDER_DOWN`, `LADDER_NO_WHY`) e os gatilhos (4 a 6, metade ancorada, nunca menos de 3 pendentes: `SHEET_TRIGGERS`). As fichas velhas seguem como estão até a leva C; o validate das mesas é o mesmo. Teste: `test_npc_sheet.py`.
Leva 342 (Demiurgus, 2026-12-27, o que fizemos chega ao Mestre; o autor: 'tem que chegar ao Mestre ... é o Mestre que roda a história' e 'Reexpressão mais as mecânicas gerais') · O card do canônico chegava à cena só pelo 🪞 (appearance), e o Naruto não tem appearance: o Kakashi entrava sem nada do card. Agora a ficha nova com canon_ref ganha a linha 🎭 (`canon.canon_mind`: patamar, retrato, quer, reage ao PC, fraqueza e a idade, altura e posto da era da data) para o profile e o agent_state copiarem, porque o papel NPC só lê a ficha; o 🪞 segue só com a aparência, e o CANON_NO_LOOK segue pedindo a pesquisa. Os poderes de fora (`combat.outside_powers`) e as chaves do vocabulário que os declaram sobem do MT ao `_base` (a mana_factor fica no MT): o Naruto recusava o traço de outra obra (TRAIT_MECHANICS). O Naruto escreve a reexpressão da CRIACAO §42 (jutsu com rank, custo e selos) mais as mecânicas gerais para o que o jutsu por uso não expressa. O índice do Naruto acha casamento, virar Kage ou Daimyō (com o ponteiro do governo da fac_konoha) e poder de outra obra; a invocação aponta os clãs do cânone.
Leva 341 (Demiurgus, 2026-12-27, o elenco do ano 0; o autor: 'pode seguir com a 341') · O retrato da lore-npcs (alcunha, patamar, aparência, o que QUER, como REAGE AO PC, a fraqueza) vivia em blocos de grupo, e o `canon get` do Kakashi dava só a linha do databook: agora vai ao card de cada um (`lore`, camada project), em 39 personagens; Ōnoki, Killer B e Mifune, que o databook não trazia, ganham registro. `canon.era_of` cobre até 2 anos antes da primeira era com a idade recuada (o Kakashi e o Gai sem DB1 sumiam no ano 0, e a idade desconhecida calava a regra de menores). A fauna era só a Bijū: `canon/creatures/invocacoes.json` traz os clãs de invocação da NSM §26-9 com território, chefe, dom, elenco e signatário (sapos, lesmas, serpentes, macacos, ninken e os outros vistos). A P-11 ganha o visual Shippuden com corpo adulto e o material da mesa gojo.
Leva 340 (Demiurgus, 2026-12-27, o PC que vira Hokage ou Daimyō; o autor: 'veja se o PC pode virar um Daimyō, Hokage', 'Rotas da XIII-2' e 'O aval de quem está acima') · No Naruto a régua de legitimidade só tinha texto: todo `trono` era recusado (SCHEMA) e o `domain` quebraria (KeyError). Os anos, a dinastia e o reconhecimento sobem ao `_base`; o direito e o eixo de aval são do universo (`legitimacy.endorsement.field`), e o engine perde o nome de Milis (5 e 14 palavras de mundo, de 8 e 18). O Naruto pesa as rotas da XIII-2 (nomeação 2, sangue 2, emergência 1, fundação 0, ruptura −1) e o aval de quem está acima (o Daimyō para o Kage, a vila oculta para o Daimyō: contra −1, neutro 0, confirma +2), conferido no cânone (Danzō candidato do Daimyō à espera do conselho; o Raikage pede o aval do Daimyō do Raio e os cinco Daimyō aprovam a Aliança, Shippuden 217–218). O MT soma igual.
Leva 339 (Demiurgus, 2026-12-27, Konoha viva; o autor: 'pode seguir com a 339') · Konoha era um ponto só: o preset semeia os 15 lugares da vila que a lore-geografia descreve (portão, Monumento e Torre Hokage, Academia, Campo 3, Floresta da Morte, bairro Uchiha, complexo Hyūga, hospital, Tortura e Interrogatório, ANBU, Memorial, Ichiraku, banhos, distrito comercial) e três do País do Fogo (Vale do Fim, Templo do Fogo, capital do Daimyō), com quem está neles pelo cânone. A fac_konoha ganha o governo da XIII-2-A: Hokage, Daimyō acima, anciãos (Homura, Koharu, Danzō), o conselho dos seis clãs, as pastas e a economia da XIII-2-B, só com ids do cânone (os números da vila ficam para a mesa). Relógio próprio de Konoha não entra: a fonte não o dá, e a pressão de dentro é a Raiz. A P-11 da triagem ganha a faixa etária da campanha (o autor: 'é um ajuste de faixa etária').
Leva 338 (Demiurgus, 2026-12-27, as regras de condução que só o MT tinha; o autor: 'Cânone + poligamia') · O engine lê com `or {}` o dia longo (`long_stay`), o menu na beira (`menu_edge`), a altitude da cena (`scene_altitude`), o pulo pedido (`skip_request`), as muletas (`prose_tics`), casamento e família e a jurisdição; viviam só no MT, e o Naruto e o Solo Leveling rodavam sem elas, calados. Sobem ao `_base` sem mudar o sentido (o MT fundido é igual ao de antes); os costumes e a poligamia ficam em cada universo. O Naruto recusava todo casamento (MARRIAGE_CUSTOM com customs vazio) e ganha os três costumes da lore-cultura §4 (clã grande, shinobi comum, civil), polígamos por regra de mesa criada. O Solo Leveling segue sem costumes: casamento lá pede os dele.
Leva 337 (Demiurgus, 2026-12-27, o que a estreia de Konoha deixava ao Mestre inventar; o autor: 'Recomendado e também o que foi apontado ... O Furo achado também, pode colocar como Biju') · A Bijū é raça do Naruto (`races.json#race_biju`, nunca de PC, só as nove do cânone) e o `jinchuriki.record` a usa no lugar do bloco monster. O preset ganha `append` (mecanismo geral em `newcamp`: itens somados às listas do `_template`), e o de Konoha já traz o mapa político (Akatsuki de mundo; Suna, Kumo e Kiri de reino; Oto de região, com rosto, ferida e o relógio da facção) e cinco fios do cânone (a ponte das Ondas, o Exame Chūnin, o Som e a Areia, a Raiz, as capas de nuvem vermelha): o WORLD_LAYERS e o FEW_THREADS deixam de cair na criação. O UNUSED_TRAIT espera o primeiro turno de jogo (na sessão zero nenhuma bênção teve cena), e o build do §41 pede os feitos casuais dos atributos de elite.
Leva 336 (Demiurgus, 2026-12-27, a criação do Naruto, §40–42; o autor: 'Pode seguir com a criação 41 e os caminhos 42. Me diga quando estivermos preparados para eu começar a campanha') · O Naruto herdava só o `_base`: sem `character_creation_steps`, `mundo_pleno_dials`, `existing_character_paths`, o pacote do reencarnado nem a herança de outra obra (o `cast --release` dava HERITAGE_ABSENT), e sem o modelo de ficha que o `gm/character_creation.md` manda copiar. Agora `naruto/rules/origins.json` traz o §41 (Express e passo a passo, o menu visível de 12 itens, o build completo, errar para cima, a reabertura nas 3 primeiras sessões), os diais do §40 (poder inicial academia–lenda, origem, a escada de linhagem, deslocamento, herança, dificuldade, a postura e o que não muda), o §42 (o reencarnado com o metaconhecimento que diverge, a Herança de Alma com os estágios contida/inicial/total, os três caminhos), `patron.native_origin` (o nativo com patrono do cânone, Opção B), `jinchuriki.record` (a Besta é ficha com bloco monster e a condição selado dentro do portador, com os sentidos dele) e `universes/naruto/templates/character.json`; o preset passa a nascer genin. O teste da estreia (NarutoCreationSmokeTest) cria pelo caminho do jogo a campanha planejada, a criança jinchūriki da Kyūbi no lugar do Naruto, reencarnada com patrono e com a Kurama como patrona na Opção B, e o validate fecha sem erro.
Leva 335 (Demiurgus, 2026-12-27, o fator do reencarnado no treino por dia e a Opção B; o autor: 'Sim, vale no diário também, pode seguir com o Ōtsutsuki') · O treino por dia ignorava os fatores de `progression.json#multipliers`: agora o sucesso do dia vale o produto dos `clock_factor` (Crescimento ×2, infância ×2, alma ×1,5), no atributo, no domínio e no aprendizado de jutsu, e a fração passa ao dia seguinte (`sobra`); o `success_traits` da 334 saiu (a regra é uma só). No Naruto o tutor não dobra o dia (já está na tabela do aprendizado), e a alma pedia fases que o Naruto não tem (KeyError no train de um reencarnado). Opção B: a lista de patronos do cânone apontava para ids inexistentes (char_kurama, char_otsutsuki_*); entra o registro de Hagoromo, Ashura, Kaguya e do Shinigami (canon/characters/mythic.json, da N-CRON e da N-NPC), as nove Bestas, a roupa do pacote (`patron.option_b`: chakra emprestado, memória de linhagem, técnica ancestral; a voz é a Besta ou o antepassado) e o antepassado patrono do mesmo clã, do cânone ou criado (`patron.ancestors`, `profile.clan`, `config.patron.ancestor`, PATRON_ANCESTOR; decisão do autor 'Canônico ou criado').
Leva 334 (Demiurgus, 2026-12-26, N2c: as bênçãos do Naruto; o autor: 'veja no Naruto RPG as bençãos que tem lá para a gente pode trazer para cá e também me dê mais bençãos no mínimo 5') · O Naruto não tinha catálogo nem `trait_mechanics`: toda bênção com número saía TRAIT_MECHANICS, papel. Agora `naruto/rules/origins.json#traits.origin_blessings` traz a 43-2 inteira na versão revista da mesa gojo (8 Menores, 17 Maiores, 8 Supremas, cada uma com modo ativa/gatilho/passiva), a doutrina RM-05 (a bênção entrega, nunca vira bônus num dado), a régua acima do jinchūriki, sem slots, o que nem a Suprema toca, e as Supremas sem freio (o autor: 'Suprema com contorno não é suprema'). Cinco novas, criadas e aprovadas: Leitura do Rastro, Tenketsu Imortais, Fala com a Besta (Maiores), O Chakra do Sábio (a ideia do autor: as células são do PC, com as cinco naturezas, Yin-Yang e um dōjutsu próprio, nunca 'do Hashirama') e O Passo que Não Existe (Supremas); o Espelho Perfeito saiu por conflitar com a Memória de Mil Selos. Engine geral: `training_clock.daily.success_traits` faz o sucesso do treino por dia valer o fator do traço (Crescimento Acelerado ×2 no atributo, no domínio e no aprendizado de jutsu; decisão do autor 'Cada sucesso vale dois'), e `mechanics.learn_source` torna um traço fonte do `train --jutsu --fonte`.
Leva 333 (Demiurgus, 2026-12-26, a supressão treinada; o autor, no pop-up da N2c: 'Supressão é uma coisa treinada no universo de naruto. Se tiver uma falha nisso, temos que consertar. Afinal, é um mundo ninja') · Conferido: esconder já sobe com o domínio em ninjutsu e o CHAKRA, e achar com sensoriamento e a INT (NSM §9-4); o furo era a 32-3, que não veio: a supressão vencida não era estado e o jutsu sob ela saía sem teste. Agora `combat.json#conditions.suprimido` (Naruto) guarda a supressão até cair por rolagem ou por evidência física registrada, nunca por declaração do Mestre, e a condição com `on_cast` (mecanismo geral em `magic.plan_cast`) avisa em todo cast o novo teste oposto com a penalidade do rank (E/D 0, C −2, B −4, A −6, S −8, SS −10). Junto: a nota do Killing Intent cita a aprovação do autor, e o teste de caminho das regras (test_lookup) volta ao verde: a leva 332 passou a ler `accept_above` por variável e o mapa ENGINE do teste não sabia.
Leva 332 (Demiurgus, 2026-12-26, o posto não é a força; o autor, no pop-up da 331: 'Cuidado com o vínculo de Rank, com posto e com o personagem. Posso ter um personagem extremamente forte que se disfarça de fraco, ou então não tem interesse em rank. Isso deve estar quebrado aqui') · Varrido o engine: a escala, o teto de aprender jutsu, o Killing Intent, a recompensa (o rank do feito) e a quest sem dado leem o domínio e o atributo da ficha, nunca o posto; o disfarce é o teste de suprimir o chakra (checks.json, contra a percepção). O quebrado era um só: o QUEST_RANK recusava a missão acima do posto + 1 até quando a vila a designava (o Time 7 genin na Onda, rank A; o resgate do Kazekage). Agora, onde o universo traz `rules/guild.json#designated_above` (o Naruto), a quest com `designated_by` (quem designou, nunca o PC) não tem o teto, que fica só para o que o PC pede; a vila designa pelo que sabe da força (o que viu, a fama, o relatório do sensei), e o que ela não viu ela não usa. A designação do genin (world.json#recurring) e a medida do aprendizado deixam de citar posto; docs/state_format.md documenta o campo. O MT e o SL não mudam (sem a chave). Teste: o genin forte aceita a A designada pelo Hokage e não a que pede.
Leva 331 (Demiurgus, 2026-12-26, N2a: o que não veio do NARUTO RPG, auditado por dois agentes de leitura; o autor: 'Veja o que não foi importado, porque pelo visto muita coisa não foi importada'; pop-up: 'Seguir nessa ordem') · **O cânone cortado:** o construtor da leva C (arquivo, 422351ce, `naruto_canon.py#lore`) cortava o resumo em 700 e cada parágrafo em 500 caracteres; 30 registros paravam no meio da frase (os jōnin e clãs de Konoha em 'INOICHI YAM', os relógios de Kiri, Kumo e do mercado negro, a cronologia). Restaurado da fonte só o texto cortado, o resto do registro intacto; teste: todo parágrafo de lore da fonte chega inteiro ao cânone. **As tabelas da fonte que ficaram no texto:** os preços da §36 e da 36-4 ① viram `economy.json#items` (`price kunai` dava UNKNOWN_ITEM); `guild.json#quest_types` (a coluna NATUREZA), `#quest_card` (designação, não balcão, TM-28), `#team` (ORDEM §37) e o resto da régua do S (`regua-missao-s.json`: alvo, vivo ×2, carga ×1,5, Bingo × 0,1, feito); `social.json#threat_registry.bounty_by_rank` (ORDEM §11-B); `travel.json#pc_speed.by_vel` e a marcha forçada (§38, 38-2); `magic.json#npc_reserve` (CHAKRA §6-2, o método e a lista ⬛/⬜); o índice de situações aponta tudo. **Os relógios de fundo:** o preset de Konoha ganha Kiri (a purga), Kumo (linhagens por sequestro) e a Companhia Gatō, que enche no dia do País das Ondas (marco + 30, fila_02), com os países e vilas; Iwa e Konoha ficam sem relógio porque a fonte não dá um. **N2b, no engine geral (o universo dá só o dado; 'consertasse em geral'):** *Políticas:* o Naruto e o SL não tinham `policies/` e o `rules` não achava narração nem conduta; `universe.json#policies` aponta as do projeto e `lookup._policies` as lê (a própria do universo vence). *Afinidade:* `magic.nature_cost` (×0,75 dentro da natureza de nascença, ×1,25 fora; `cast --ambiente favoravel|hostil`; sem `abilities.affinity`, AFFINITY_MISSING), CHAKRA §12. *Controle por degrau* (pop-up 'Degrau por treino diário'): `train --art controle` onde há `magic.json#control.steps` (folha, árvore, água, cascata, Palma; o Byakugō é estoque); cada médio sobe um degrau, o sucesso não dá atributo, e o apply recusa pular ou mudar por fora (CONTROL_BY_TRAINING). *Aprender jutsu de outro* (TM-27 com a tabela X do autor): `train --jutsu <cânone> --days N --tutor <quem sabe> | --fonte pergaminho|demonstracao [--clones K]`; pares de d20 (vantagem com tutor, desvantagem sem), sucessos com tutor E1 D1 C2 B3 A4 S8 e sem E2 D4 C6 B10 A12 S24; teto de um rank acima do domínio; sem rank (kekkei genkai, hiden, senjutsu) NOT_TRAINABLE; o kinjutsu pela letra; o jutsu entra só com o aprendizado completo (JUTSU_UNLEARNED) e com canon_ref basta (o cânone dá rank e efeito); o menor deixa de dar 'jutsu de rank baixo'. Medido: genin aprende C em 2,4 dias com tutor e 16,7 sem; jōnin aprende S em 8 com tutor e 24 sem. *Era do NPC canônico* (pop-up 'sobem aos poucos até a era'): `world.era_rise` leva a ficha com canon_ref pela reta do `piso_atributos` entre eras, com PV e CA; só sobe; morta ou `canon_era: false` (o PC desviou) fica; numa campanha de 30 dias quase não mexe, vale no salto de tempo. *Rotina do NPC* no treino por dia: `world.routine_close` rola o dia com dado semeado e gasta o marco sozinho até o teto (o apply deixa de somar horas que nada lia). *Ritmo de missão:* `world.json#recurring` ganha `while_pc` {path, in}; no Naruto, a designação do genin a cada 2–3 dias (folga do superior; o PC pode pedir), e do chūnin para cima o esquadrão sai pela necessidade da vila (`guild.json#quest_card.rhythm`). *Dados da fonte:* `checks.json#killing_intent` (§32/57-2: vontade contra 10 + o patamar de quem emite; a falha congela; o rank muito inferior vomita ou desmaia, interpretação marcada), `guild.json#quest_card.duration` (36-2) e `narration.json#canon_figures` (53-4), tudo no índice. Pendem do autor os graus do Killing Intent e o A e S sem tutor; ficam para a N2c o catálogo 43-2, a criação 41 e os caminhos 42.
Leva 331 (Demiurgus, 2026-12-26, DEV-20261226-SL-102 e SL-103, klein_orleans T000282-T000284; o autor: 'Novo achado'; pop-up: 'Aplicar os três') · **SL-102, dois portais S no mesmo turno:** o `run_mark` recusava o segundo `s_de_novo` pelo id e o `mark_ops` lia o estado de antes do turno (o segundo apagaria o renome e a lista do primeiro); agora os marcos do turno se encadeiam (`mark_ops(..., earlier)`, também no `check` e no humor do país) e a chave é `s_de_novo@<portal>`. **SL-103, o haul depois do turn reset:** reaproveita no turno o veio e a população já rolados para o portal e só rola o que falta; o portal já vendido no turno recusa HAUL_TWICE. **O FEAT_UNMARKED do E000570 fechou sem código:** era o aviso de luta, que já aceita a resposta até 3 turnos depois e sumiu quando o T000282 aplicou o E000572 (medido: 0 aviso na klein); a janela no aviso por evento foi desfeita, sem erro visto. Testes: `test_solo_leveling` (coalizão: dois s_de_novo no turno; portais: o haul depois do reset), reprovam no código antigo.

Leva 330 (Demiurgus, 2026-12-26, DEV-20261226-SL-99 a SL-101, klein_orleans T000276-T000281; o autor: 'Tem um achado para resolver', 'Teve outro achado também'; pop-ups: 'Atravessa', 'Serve para sair também', 'Caso a caso por OOC', 'Na sombra do dono', 'A guarda fica') · **SL-99, a Troca no Vermelho:** o selo e a Troca se contradiziam; agora `rules/portals.json#red.exchange` diz que a Troca atravessa nos dois sentidos, e `engine tropa trocar --tropa <portal>` leva o dono ao portal da noite com a tropa esperando (`night_wait`, o mesmo dono; outro recusa EXCHANGE_NOT_SHADOW). **SL-100, a nota por OOC:** `test: "ooc:<turno>"` aceita o grade dito pelo jogador, se o turno citado é OOC (`rules/company.json#staff.by_player`). **SL-101, a nomeada parada:** sem ordem ela anda na sombra do dono (o apply a leva junto); o `set location` do turno grava `shadow.post`; SHADOW_NO_POST e SHADOW_POST_CLOSED avisam; a guarda da tropa na boca é o `night_wait` (`#night.guard`), e chamar a legião não a tira. Testes: `test_solo_leveling` (troca no portal da noite, nota por OOC, nomeada que segue o dono), reprovam no código antigo.

Leva 329 (Demiurgus, 2026-12-26, auditoria de sistema raso por quatro agentes de leitura antes da campanha de Konoha; o autor: 'Konoha, Durante, no lugar de Naruto, ou seja tem que ver como ficaria o relógio canônico'; pop-up: 'Outra criança, com a Kyūbi', 'Formação dos times', 'pode ser o recomendado, mas isso é coisa do mestre', 'Recomendado, mas queria que você consertasse em geral') · **N1, a campanha que nasce certa, em geral:** o `engine new` usava o preset do MT em todo universo (`PRESET_NOT_FOUND` no Naruto) ou, sem preset, o ano 450 do `_template`, com a fila do Naruto inteira vencida. Agora o padrão é o 1º preset do universo, a recusa lista os que há, e o preset pode trazer `seed` (facções e lugares do ponto de entrada; `BAD_SEED`); `campaign.json#start_day` é o marco. O Naruto ganhou `adaptation/presets/konoha_formacao_dos_times.json` (ano 0, primavera, dia 10; Konoha, Suna, Oto, Raiz e Akatsuki com relógio, e os lugares delas). **A fila:** o `interval` do cânone (`{from: <anterior>|marco, dias}`) dá o dia no tick (a faixa vira `roll --why`; o SL já o tinha só em texto), `requires` aponta o evento cuja causa caiu, e `protagonist` com `config.pc_no_lugar_de` faz o evento ser do PC: chega como cena, missão ou convocação, pode ir ao menu, e sem a parte do PC o Mestre dá o plausível (`world._queue_when`, `_queue_how`). A figura cujo lugar o PC ocupa não existe no mundo (`PC_TOOK_THE_PLACE`; 👤 no `canon get|search` da mesa). Fila do Naruto: os dias de 01 a 09 (fandom e cronologias de fãs, provisional; o Exame em 1º de julho e o mês até a final são da obra). **R1, relógio cheio sem sucessor:** a facção ou o poder cujo relógio encheu parava (as Companhias do don, a baronia do dante); o tick cobra o próximo passo até um relógio novo ou o `successor` com o porquê (`world._no_successor`), e o `WORLD_LAYERS` não conta mais o relógio cheio. Nas mesas: só esses dois avisos novos. Testes: `test_naruto.KonohaEntryTest` (2) e quatro em `test_universe_mechanics.WorldInstitutionsTest`. Ficam para a N2 e a N3 o resto da auditoria (mesa de missões, time e sensei, jutsu e controle, preços, governo da vila, Exame, Kyūbi) e, no MT, R2 a R4.

Leva 328 (Demiurgus, 2026-12-24, DEV-20261224-SL-98, klein_orleans; o autor: 'SL-98') · **SL-98, a ordem que cobrava a tabela:** o lugar de entrega criado no mesmo turno (a sede nova, `loc_sede_orleans_gangnam`) não estava em disco, então `turns._order` não subia ao bairro, não achava o praticado de Gangnam (40 bi) e cobrava a base da tabela (28 bi × 2). Agora a cadeia lê o `create` do turno e a feira é a do primeiro lugar já gravado. O `--price` que o achado pedia não entrou: o praticado em `world/prices.json` já é o caminho (`economy.json#acquisitions`). O `travel` já lia o lugar novo; nenhum outro pedaço tinha o buraco. A klein já se corrigiu no T000268 (+24 bi e o `value_copper`): nada a refazer. Teste `test_turn_builder.OrderTest.test_order_to_a_place_born_in_the_turn_reads_the_practiced_of_its_parent`.

Leva 327 (Demiurgus, 2026-12-18, DEV-20261218-SL-93 a SL-97, klein_orleans; o autor: 'SL-93 a SL-97 abriu mais um na leva'; pop-ups: 'O que ele fazia em vida', 'A próxima chave S é a do Castelo', 'General fala, o resto sente', '300 bi, com o mundo pagando', 'Veja como as sombras do Jinwoo melhoram, elas mudam até de cor', 'Dano cheio, evolui contra S') · **SL-94, o dom:** medido, 27 nomeadas e 32 chefes sem uma técnica. `universes/solo_leveling/rules/system.json#shadows.gifts`: o chefe nasce com 1 a 3 dons (`BOSS_GIFT` no apply), com os números do molde; a sombra guarda os primeiros pela patente (`engine/gifts.py`, `engine tropa dom`); a montaria voa e leva gente (`portals.travel_time`), e quem está `voando` foge do golpe de perto de quem é lento (`OUT_OF_REACH`). A próxima chave S é o Castelo do Demônio (`#instant_dungeon.demon_castle`, `CASTLE_FIRST`, `CASTLE_FLOORS`): 100 andares, Cérbero, Vulcan, Metus, Baran e o Kaisellin. **SL-96, a vida:** `#shadows.speech`: general e acima falam, as outras sentem, o dono as ouve em pensamento; voz, vontade e amiga ou rival entram no mesmo `tropa dom`, o 🌑 do turno diz como fala, e o tick dá um gancho entre duas por noite. **SL-97, o degrau vazio:** `#skills.canon` dá Nv.1, Nv.2 e max a oito habilidades da obra; a Extração leva a legião inteira de nível e muda a cor da chama, o Armazenamento partilha sentidos e cabe 1,5x, a Troca dá iniciativa e três dados; o Golpe Fatal max soma 15d8 e evolui contra o rank S; `SKILL_STEP_EMPTY` (apply) e `SKILL_PROMISE` (validate). **SL-95, quem paga a calamidade:** `rules/coalition.json#bounty`: portal S fechado antes de romper paga 300 bi, um terço do país na hora e o resto dos outros países em 3 dias, pelo tamanho deles, e sai do caixa deles (`engine coalition --pagar`, `BOUNTY_DUE`). **SL-93, o que o alcance já disse:** `rules/checks.json#oracle.reach_covers` recusa a pergunta 'a mídia cobre?' com a faixa nacional ou global já rolada (`ORACLE_COVERED`; medido nos oráculos das mesas: 1 disparo, o certo), e `narration.json#real_places` conhece as cidades reais. Testes: cinco em `test_solo_leveling`. Ensaiado numa cópia da klein: as 27 com dom, voz e vontade, e a campanha valida.

Leva 326 (Demiurgus, 2026-12-18, DEV-20261217-SL-89 a SL-92, klein_orleans; o autor: 'veja esses achados se não foram resolvidos se não foram faça também') · **SL-92, o teste de morte de quem cai no turno:** `apply_sheet._check_death_saves` contava o `morrendo` só na ficha de antes; o `append conditions {id: morrendo}` do próprio turno agora vale como 0/0 (o T000260 da klein aplica numa cópia: Tharga a 0 PV, 1 falha). Teste `test_combat.DeathSaveTest.test_save_in_the_turn_of_the_fall`. **SL-89, feito secreto:** `sm_rules._world_saw`: feito cujas testemunhas são só o PC, o patrono e quem o serve (sombra, tropa) não cobra eco; a recompensa segue (`_base/rules/social.json#victory_echo.feat`; a cópia da klein valida sem o ECHO_MISSING do E000264 e do E000276). Teste `test_sainthood.VictoryEchoTest.test_secret_feat_asks_no_echo`. **SL-90, errata na crônica:** a errata de `summary` troca o texto na linha da crônica que termina no id e marca `[corrigido no T…]` (`apply_memory._amend_events`). Teste `test_turn_builder…test_event_summary_amend_fixes_the_chronicle`. **SL-91, a Troca de Sombras:** `universes/solo_leveling/rules/system.json#shadows.exchange`: a pedra de runa cai do senhor do último andar do Castelo do Demônio (a obra: recompensa do Baran, sem mana, Nv.1 com recarga de 3 h, beebom.com), sem recarga pela decisão do autor de 17/12, vantagem como estilo de ataque; `engine tropa trocar --dono --tropa` grava o lugar dos dois e a cena (`EXCHANGE_NOT_LEARNED`, `EXCHANGE_NOT_SHADOW`). Teste `test_solo_leveling…test_shadow_exchange_swaps_the_places`.

Leva 325 (Demiurgus, 2026-12-17, o autor: 'Jeju é tudo ele que faz, a articulação com as guildas, as guildas chamando outros S'; 'o Kamish foram 5 de nível nacional não? […] esse é o nível real de um portal S'; 'responde mas o Go Gunhee tem autonomia também'; pop-ups: 'Vontade própria, e um puxa o outro', 'Pode, quando a força é apertada', 'A data fica, e a equipe se monta até lá', '10 a 20 dias', '1 a cada 5 a 9 dias', 'Feito de nação, e os países reconhecem') · **Portal S é calamidade internacional, e quem junta a raide é o Go Gunhee.** Medido: a regra lia os 5 sobreviventes do Kamish (mais de cem S entraram) como o tamanho da raide, e o Go Gunhee disse isso ao Klein (T000243, F0171); a lista e a raide eram um oráculo só; a conta do mundo dava 26 S por dia; Nível Nacional aparecia como rank acima do S. `engine/coalition.py` e `rules/coalition.json` rodam dia a dia no tick: um S pede 16, cada um dos seis S livres decide pela vontade e puxa outro, o que falta vem de fora com cachê do caixa da Associação ou do Estado, a raide parte com aviso na véspera, e o resultado e as baixas saem do dado do engine (morte só no aperto ou na derrota). Jeju pede 24 e se monta nos 30 dias antes do dia 73. O S de outro país fecha, pede ajuda ou rompe sozinho. O PC entra, manda tropa ou convence (`engine coalition`); sozinho lá dentro, ninguém parte. S na Coreia a cada 10–20 dias, no mundo a cada 5–9. Nível Nacional segue o nome do topo do S, e o título é reconhecimento de três países depois de um feito. Todo portal S que o PC fecha é marco (`s_de_novo`, `s_com_outros` pagam por portal). A Associação é autônoma, ligada ao Ministério da Defesa, com a divisão do que cada um manda, e diz não ao ministro onde tem autonomia. Simulado em 100 campanhas de 23, 56 e 75 dias na cópia da klein, sem o PC: 56% dos S da Coreia fecham em 23 dias e 41% em 56, Jeju cai em 73%, cada S coreano morre em 6–15% das campanhas de 23 dias, e a aprovação da Associação vai a 52 e a 26. Pesos e chances são provisórios.

Leva 324 (Demiurgus, 2026-12-17, o autor: 'Sim, mas eles respondem ao Estado, Governo Local. Veja isso também'; pop-up: 'Estado, Associação e prefeitura', 'Lei geral sim, perseguição não', 'Mesmo lado, brigam por dinheiro', 'Os que a campanha tocou') · **O Estado, a Associação e a prefeitura têm vida própria.** Medido na klein: a Associação estava gravada como soberana, sem líder, e nunca mudou em 229 turnos; o governo que 'declarou emergência' não existia no estado; os lotes e o imposto que o PC paga sumiam (132 bi somados pelas razões dos turnos). `engine/civic.py` e `rules/civic.json` rodam no tick do mundo a cada 3 dias, em cada país tocado, do jeito de cada um: verba, aprovação movida por ruptura, portal S e marco, uma decisão por órgão, projeto de lei com causa votado no ciclo seguinte (imposto, bônus de ruptura, indenização, obra, recrutamento, lidos pelo haul e pelo ciclo da casa), contrato e convite ao PC, e a manchete. O PC pesa na votação com a palavra, um teste ou um trunfo (`engine civic`). A faixa da raide S da Associação sai do estado dela. Nada mira o PC, e preço de pedra, cristal e lote não muda. Simulado em 60 campanhas de 7 ciclos na cópia da klein.

Leva 323 (Demiurgus, 2026-12-17, o autor: 'a fama da empresa e do klein é a mesma? Viu onde que o sistema é raso?') · **Cada empresa tem vida própria, e um motor só roda todo mundo.** Medido: a campanha da casa subia o renome do PC; em 244 turnos a Associação, a Lâmina Negra e os Monarcas nunca mudaram, e os seguidores só existiam na prosa. `engine/firm.py` roda no ciclo da casa: nome, seguidores e caixa para ela e para as seis da obra (contratam, perdem gente, viralizam, trocam caçador), um quarto do nome passa entre a casa e o dono, o post do marketing rende anúncio, candidato e patrocínio, a maior história vira manchete em `_public`, e o placar fecha. O marco e o projeto grande levantam a economia do país; o trunfo gasto vira lei, licença, cargo, contrato ou favor com efeito (`engine company --trunfo`). O lote que a ordem da noite deixou fecha pela Associação no 6º dia. Sem post ruim por enquanto. `dev/raso.py` ganhou o sinal 9, coisa sem vida própria; das ilhas do mapa resta a língua.

Leva 322 (Demiurgus, 2026-12-17, o autor: 'veja nesse mapa o que no engine não conversa com o que mas deveria… o maior problema do RPG são os sistemas rasos') · **O mapa de quem conversa com quem.** `dev/mapa.json` lista os sistemas do engine, as ligações que faltam com o porquê e as que o autor recusou; o sinal 8 do `dev/raso.py` as mostra em toda leva, e `tests/test_raso.py` reprova sistema novo que nasce ilha. Medido hoje: quatro ilhas (economia do país, lei e crime, língua, mídia) e treze ligações abertas, à espera da escolha do autor.

Leva 321 (Demiurgus, 2026-12-17, DEV-20261216-SL-87, klein_orleans T000241 e T000242; pop-up do autor: 'Compra, limpa e vende') · **A rotina da noite é uma ordem só.** Lance, limpeza, saque e venda de toda noite pediam dois turnos e ~50 rolagens ao jogador. Agora `engine night` (`rules/portals.json#night`, ordem gravada em `company.order.night`): compra os lotes do dia pelo preço do quadro, a tropa dele limpa os que estão abaixo dela, vende o saque, soma xp e espólio, e devolve uma tabela curta. Vermelho, forte demais e chefe que vale sombra com nome param a lista e esperam o PC. Ensaiado numa cópia da klein: 8 lotes, 27 operações, apply limpo. As equipes da casa (leva 319) ficam com os lotes dos dias anteriores; os de hoje são do PC.

Leva 320 (Demiurgus, 2026-12-17, DEV-20261216-SL-81, klein_orleans; pop-ups do autor: valor 'O Recomendado', transferência 'As três portas') · **A guilda vale a gente que tem, e a gente muda de casa.** O valor era um número por porte (as seis grandes da Coreia sem conta que fechasse). Agora `rules/company.json#group.people` (valor por rank, quadro das guildas da obra, ~10 tri as seis) e `#group.transfers`: fama, convite e passe (`engine group --passe npc_x --luvas N`, decisão do caçador). O rival troca gente com rival no ciclo, nunca com a casa do PC; a ficha de capital antiga se acerta sozinha na primeira leitura.

Leva 319 (Demiurgus, 2026-12-17, DEV-20261216-SL-82 a SL-87, klein_orleans T000237 a T000242; o jogador: 'se eu tiver que ficar falando toda hora em cena com eles isso não é delegar'; pop-ups do autor: 'O caixa é o limite', 'A Lim filtra, e os bons chegam') · **A casa anda sozinha.** Uma raiz só: ninguém fazia nada sem tarefa, e tudo saía da bolsa do PC. Agora `engine/house.py` e `rules/company.json`: caixa próprio (#cash), ofício por pessoa que rende todo ciclo (#jobs), equipes que tiram portais do quadro e indenizam a família (#tasks.raide), caridade contínua por pessoa atendida (#programs), convite e patrocínio pelo degrau da fama (#offers), e o relatório num parágrafo com uma linha 🎲 só. Medido na cópia da klein, 60 mesas de 7 ciclos: a casa completa, com dois programas, gasta ~4 bi por ciclo e junta ~24 caçadores.

Leva 318 (Demiurgus, 2026-12-17, DEV-20261216-SL-88, klein_orleans T000244; pop-up do autor: 'Marco mundial, +40') · **O feito que ninguém tinha feito muda o mundo.** Fechar sozinho um portal S pagava a mesma fama de um vídeo viral (a faixa global vale 'regiao', +15 a +20). Agora `rules/social.json#fame.marks`: engine fame --marco sobe o mundo 40 e o país a 100, grava o marco e deixa três reações devidas, cada uma de um país, sempre oferta; o portal S fechado sem marco (MARK_MISSING) e a reação esquecida (MARK_ECHO) são recusados. A fama ganhou degraus (#fame.steps: conhecido, famoso, estrela, lenda), e o turn new diz quem o PC é onde está (🌟), sem cota de abordagem nem bônus no teste social, recusados pelo autor.

Leva 317 (Demiurgus, 2026-12-16, klein_orleans T000238 e T000240; o jogador: 'que porra é essa de estar leiloando ou dando meus equipamentos pros outros? Coisa do Sistema que é segredo do personagem?'; o autor: 'Vender é sempre na Loja do Sistema, leilão só quando eu pedir') · **Vender item do Sistema é na Loja, em segredo.** Causa: a regra tinha as duas vendas (a Loja por ouro e o item materializado por won) e não dizia qual vale quando o jogador só diz 'vender'; o Mestre levou 32 peças ao Leilão dos Caçadores. Agora o turn new mostra 🏷️ quando ele fala em vender, engine shop --vender faz a conta e grava, e tirar item do Sistema da ficha por venda a gente é recusado (SHOP_SALE) sem o turno em que ele pediu o leilão. Limite: o agendamento de um leilão em prosa não é recusado, só a saída do item.

Leva 316 (Demiurgus, 2026-12-16, pop-up do autor: 'Dano um rank acima') · **A max da arte de mana bate um rank acima pela mesma mana** (S: 16d8), e a cura fecha a linha seguinte até o S; a max era igual ao Nv.2. Corrigida a conferência da ficha, que recusava a arte de mana de elemento.

Dev, 2026-12-16 (levas 310 a 314 do RPG) (Demiurgus, DEV-20261216-SL-78, SL-79 e SL-80 da klein_orleans, T000233 a T000238; sete pop-ups do autor) · **A empresa trabalha, os portais diferem, o ouro se gasta e o PC vira dono de outras empresas.** SL-78: o portal E/D da Associação fecha no prazo, e o lugar fechado não deve consequência (531a0864). SL-79 (c51da4dc e esta): `rules/company.json` e `engine company`: a nota do teste vale para sempre (o crítico dá vantagem), todos rolam a cada 3 dias, o projeto devolve dinheiro, fama, gente ou poder, e a fama atrai gente sem oráculo; o crítico fora da luta deixa algo gravado (CRIT_NO_EFFECT); `engine group`: dono por fatia, IPO, investidor com exigência, cinco frentes com alavanca, a economia de cada país por acontecimento gravado (nunca mexe em pedra, cristal nem portal) e uma jogada por rival a cada ciclo, nenhuma que tire do PC. Portais (chat): o tipo dito antes do lance, `engine haul` com pedra, cristal e material separados, preço do lote pela semente, mais C, B e A em Seul, a Coreia e o mundo no `board`, a viagem pela AGI com número acima de 40. SL-80: `engine shop` vende melhoria e habilidade nova (revê a leva 291), o reforço de +1 a +10 gasta o drop e o ouro, a peça única de 10 bilhões, e o Nv.2 no S deixa de ser vazio (forge.above_cap). O detector é `dev/raso.py`, agora no fluxo da leva. De passagem: a população do portal era recusada como se fosse de gente. Testes em test_solo_leveling e test_raso.

Leva 280 (Demiurgus, 2026-12-04, DEV-20261203-SL-43 e DEV-20261204-SL-44 [DEV] da klein_orleans T000144–T000146; pop-up de quatro perguntas: as duas fases da obra, os pontos viram opções de classe e só a chave de portal guarda o progresso, no recomendado; na força dos inimigos o autor: 'E se eu criar outra campanha e o meu personagem não estiver forte? Não pode criar baseado em minha campanha não. Regras todas elas são agnósticas'; e 'no ooc manda com retcon pra eu voltar para dentro da instantânea') · **A missão do Job Change tem a forma da obra e força fixa pela regra; a horda inimiga é tropa; o lugar da missão cala a cura do nível; a iniciativa repetida recusa antes do dado; a instantânea comum fecha ao sair.** Causa: `#class.job_change` só dizia 'sob medida', e o Mestre inventou 60 minutos de ondas com chefe no fim e criou cada estivador afogado como ficha inteira (T000145, T000146); fechar a instantânea por fora saiu de um oráculo; dentro da missão o LEVEL_UP_HEAL avisava sem saída (o nível não cura lá); a segunda `initiative` no mesmo turno só travava no apply (ROLL_DUPLICATE), e o turno inteiro foi descartado. Pesquisa: o novel pela fanmtl, 74–88 (aceitar abre o portal; sem poção nem Loja; o nível não cura; não se sai até o fim; o calabouço e o chefe, o líder dos cavaleiros; a sala de teste com portais em volta, o relógio que conta para cima, 'o tempo é o número de pontos', a Pedra de Retorno; cavaleiros sem fim de cinco magos, quase cem em seis minutos; acaba com todos mortos, em 4 h 30; a classe oculta) e 117, 125 e 133 (a chave do castelo, o passe de andar, na volta 'do 1º ao 74º andar abertos'); a wiki do fandom recusou (402). SL: `system.json#class.trial` (as duas fases; o lugar kind portal com instant e level_heals false; chefe S, 5 invocadores A, a horda A reposta até 8 cabeças por rodada enquanto o invocador vive; a força fixa medida contra o Jogador do nível 40 pelas regras, 10 em cada e 195 pontos nos sete, média 38, rank real NAC, sem mesa nenhuma; quem chega fraco aceita depois ou sai pela Pedra; as travas; a Pedra de Retorno; limpar dá 4 opções com a oculta, a Pedra dá 2 + 1 a cada 2 h, no máximo 3); `#level_up.except` aponta o level_heals; `#instant_dungeon.exit` (a comum fecha ao sair, o item gasto; a chave de portal fica e volta com os andares abertos); `combat.json#troops.horde` (a horda do inimigo é tropa kind 'horda' com o invocador de dono, criada pelo turn add create sem custo, reposta com reason reforco:<invocador>; nunca uma ficha por cavaleiro); o índice. Engine, todo universo: o lugar (ou um pai) com `level_heals: false` cala o LEVEL_UP_HEAL; `initiative` recusa ROLL_DUPLICATE antes do dado para quem já tem iniciativa no turno (o apply segue recusando a posta à mão). docs/state_format.md. Testes test_solo_leveling e test_combat (reprovam no engine antigo). Suíte 1283 OK.
Leva 279 (Demiurgus, 2026-12-03, pedido do autor depois da leva 278: 'Não vi essa edição, temos que ver', 'Temos que ver feitiço em área tanto meu quanto do inimigo', '5 por cabeça meu personagem talvez fique sem mana invocando só uma vez'; um pop-up de quatro perguntas, todas no recomendado: Loja adotar e travar, quantos pela área, um dano e cada um resiste, o custo cai nas faixas de cima; depois o autor: 'se INT fizer eu ganhar mana máxima então não tem porque reduzir', e o custo fica 5 por cabeça) · **A área pega todos de uma vez, dos dois lados; a janela da Loja do Mestre da klein é adotada; regra mexida fora de commit avisa.** Causa: (1) o Mestre da klein reescreveu `system.json#shop.catalog.window` no DEV a pedido do jogador (T000111 'A Loja tem que mostrar os itens de rank S', T000112), sem achado nem commit; o texto ficou só no disco da mesa e o RPG não o tinha; (2) o feitiço em área ia alvo por alvo (`attack --cast` um por um, um dado de dano por alvo) e o monstro não tinha golpe em área nenhum; contra a tropa, um golpe tirava uma cabeça; (3) o custo da semente: 5 por cabeça em toda faixa; a mana do SL sobe 16 por ponto de INT, então a faixa de cima já paga o próprio custo (o Klein, INT 54 e 654 de mana, chama 130 de uma vez; 300 perto de INT 107), e o custo fica. Referências: a tabela de alvos em área do D&D (DMG: um alvo a cada 1,5 m de esfera, cubo ou cilindro, 3 m de cone, 9 m de linha), o teste de resistência com metade no sucesso e o mob do 5e. Engine, todo universo: `engine/area.py` e `engine area <c> --attacker <id> --alvos a,b,… [--cast c<n> --forma --tamanho] --turn T…`; quantos cabem sai do tamanho (`_base/combat.json#area.per_target_m`), a tropa cerrada em `troop_density` (2); o dano rola uma vez; cada alvo resiste com AGI contra a CD de quem lança (feitiço: a passiva de CON pela disciplina; monstro: `monster.area.dc` ou a CD de ameaça do rank, a de chefe no chefe), com a escala do rank; o sucesso leva metade; o capanga (onde `#minions` vale) que falha cai e o que resiste sai ileso; a barreira pesa como no golpe; a tropa resiste num registro, um d20 por cabeça (falha leva o dano, sucesso metade, nenhuma mais que o PV dela; capanga, a que falha cai). Recusas: AREA_TOO_MANY, AREA_SOURCE, CAST_NO_DAMAGE; `monster.area` {name, shape, size, damage?, dc?} conferido no validate. O `_land` aceita o id do dano já rolado (um dado para vários alvos). Loja: o texto do DEV entra no RPG; o `turn new` avisa RULES_EDITED_OUTSIDE quando `universes/` ou `engine/` mudam sem commit na árvore da mesa (o Mestre volta o arquivo e anota o pedido em `dev/achados.md`). Conserto: duas continuações de linha da leva 278 (troops.py e combat.py) tinham virado uma linha só. O índice dos três universos (área); a skill rpg-combat (uma linha, no orçamento). docs/state_format.md. Testes test_solo_leveling (reprovam no engine antigo). Suíte 1282 OK.
Leva 278 (Demiurgus, 2026-12-03, DEV-20261203-SL-40 e SL-41 [DEV] da klein_orleans T000141; o autor: 'Sistema tá raso, imagine quando eu tiver as sombras. O meu personagem deveria invocar e atacar também. Já resolva amplamente possíveis falhas'; decisões em um pop-up de três perguntas, todas no recomendado: capanga dos dois lados, quantos cabem pelo tamanho do alvo, chamar é ação bônus e a tropa age com o dono) · **A legião luta: a massa invocada é uma tropa; uma reação por rodada vale no engine.** Causa: a semente de invocação (leva 272) dizia quantos e de que força, mas nada as punha na luta: no T000141 os 30 chamados só deixaram os demônios distraídos, e o Mestre não tinha como rolar 30 golpes; e o `_defend` só escrevia 'reação gasta', sem estado, e a r5 (segunda aparada do Klein na rodada 1) passou. Referências: a tropa do Pathfinder 2e (uma ficha, o PV tira gente), o mob do D&D 5e (o ataque em massa conta acertos), a grade do D&D (8/12/16/20 em volta pelo tamanho) e a obra (o exército luta junto e o abate sobe o nível do Jogador). Engine, todo universo, opt-in por `combat.json#troops`: `engine/troops.py` e `engine tropa <c> chamar|dispensar` (ação bônus; paga o custo, cria ou enche a ficha da tropa com os atributos da força e a forma da faixa, e a põe no encontro logo depois do dono; TROOP_TRAIT, TROOP_LIMIT, NO_MANA, TROOP_RESERVE); a ficha é de monstro com `troop` {owner, kind, head_hp, species, trait|patente, reserve} e as cabeças são ⌈PV/head_hp⌉; `engine attack --attacker <tropa> [--cabecas N] [--porte]` rola um d20 por cabeça num registro (par na vantagem/desvantagem), a escala pelo rank da tropa, a reação do alvo para um acerto, a barreira, capanga cai com um acerto e o resto leva o dano do rank por acerto (TROOP_FRONTAGE, TROOP_HEADS_SPENT por rodada); golpe na tropa tira PV e, capanga, uma cabeça por golpe; sem engajamento nem duelo de elite com a massa; PV 0 fora de campo (sem HP_ZERO); TROOP_OWNER_DOWN no validate; o XP do abate já sai pelo xp_unpaid. Reação: a defesa e a oportunidade gravam `round` e `reaction`; a segunda na mesma rodada do encontro, no turno ou num seguinte, recusa antes de qualquer dado (REACTION_SPENT; golpe, tropa e feitiço com --apara), salvo defesa total ou all_reactions. Dado (SL): `combat.json#troops` (seed: per_band igual ao by_band do autor, 5 por cabeça, a forma; shadow: 5 provisório, reserva da extração; frontage, timing, attack, damage, xp, owner_down); `system.json#summon_seed.troop`; o índice. `_base/combat.json#defense.reaction`. O teste do engine genérico passa a tratar `monster.guild_rank` como vocabulário do estado (a lista baixou). Replay na cópia da klein depois do T000141: INT 54 → 300 de uma vez, força S (a faixa 31–40 no teto S), 30 por 150 de mana, cada cabeça PV 300, CA 22, +17, 8d10+8; contra os demônios S (capangas pelo NAC do Klein) cada acerto (80% contra CA 22) derruba um; o golpe do demônio na tropa (capanga pelo S dele) tira uma cabeça. docs/state_format.md. Testes test_solo_leveling (reprovam no engine antigo). Suíte 1280 OK.

Leva 277 (Demiurgus, 2026-12-03, DEV-20261203-SL-39 [DEV] da klein_orleans T000136, T000139; o jogador: 'sem mais trama do Mestre', 'pare de fazer os outros me dar scouting'; o autor: 'Pode resolver', e no pop-up: 'Como ele sabia que eu era o S Novo? Isso é um furo', 'está tendo muito segredo vazado... Resolva'; decisões em dois pop-ups, todas no recomendado, a primeira com 'deve ficar aberto: guildas e guildmaster podem fazer o que ele fez se tiverem a informação') · **O leilão é anônimo e fecha à meia-noite; quem conta do PC aponta a origem; o agendado diz se espera o PC.** Causa: `portals.json#auction` não dizia quando o lote fecha; o Mestre perguntou ao oráculo 'alguma guilda cobre o lance?' (30%, SIM) e o Baek cobriu sabendo, por um `told` via 'fora:Ahn Sangmin', que o lance era do Klein, coisa que só o Klein e o app viram (K0707). O 'fora:' deixava qualquer NPC saber qualquer coisa do PC; o Sistema vazado na Sun-hee já estava travado (leva 269, GIFT_VOICE_LEAK). E o fechamento que a mesa agendou (SCH0025), como o anúncio do rank (SCH0021), tinha o PC em event.actors: esperava o PC e, o dia virando sem cena, não acontecia. Pesquisa: a obra não diz como o leilão de direitos fecha (rpg_adaptation); o Choi e o Baek na Associação durante a reavaliação, antes do anúncio, são da obra (ANIME S2 ep. 7; sportskeeda), então os K0693 e K0694 ficam. Medido: 315 oráculos nas mesas, 1 com 'lance' (o T000136); 16 `told` sobre o PC por 'fora:' nas quatro mesas, pela leitura 15 de atos com gente vendo e 1 sem (K0707); agendados em aberto com o PC em actors: klein SCH0020, SCH0021, SCH0025, giraud SCH0005, dante SCH0033, nenhum perdido ainda. Dado (SL): `auction.who_wins` (papel NPC aberto: guilda ou mestre com ficha cobre o lance de outro, o do PC também, quando quer e sabe), `auction.bidders` (anônimo: o app mostra o maior lance e a hora de fechar, nunca quem deu), `auction.close` (fecha à meia-noite do dia do primeiro lance, schedule +1 --at madrugada sem esperar o PC; paga no fechamento, quando o portal vira lugar e rola a verdade escondida); `checks.json#oracle.ruled_by` 'lance' (ORACLE_IS_RULE); o índice. Engine, todo universo: KNOWLEDGE_NO_SOURCE (o `told` via 'fora:' com o PC no about aponta o evento com alguém além do PC ou um fato que não é segredo; a criação fica de fora); `waits_pc` no agendado (`turn add schedule --waits-pc sim|nao`; SCHEDULED_PC_ROLE recusa o novo sem ele e avisa o pendente; false sai fora de cena com o PC fora dos atores do evento). O CANON_CALLED só dispara no turno da promoção: não volta depois do 'sem scouting'. docs/state_format.md. Testes test_knowledge, test_world_tick, test_solo_leveling (reprovam no engine antigo). Suíte 1278 OK.

Leva 276 (Demiurgus, 2026-12-03, DEV-20261203-SL-38 [DEV] da klein_orleans T000135, T000138; o jogador: 'Choi Jong-In tem 44 anos? Você nem criou o cara canon'; o autor: 'Achado DEV-20261203-SL-38'; decisões em um pop-up de duas perguntas, as duas no recomendado) · **O personagem da obra nasce com o retrato da obra.** Causa: o CANON_CALLED (leva 274) pedia a ficha pelo canon_ref, mas o card do Choi não tinha `appearance`, e o do Baek dava o olho da fera como o de sempre; nada levava o retrato do card à ficha. Medido: 3 fichas por canon_ref nas mesas, todas na klein; o Choi nasceu de card sem retrato, o Baek do olho errado (o Mestre corrigiu as duas pelo fix do T000138). Dado: os 20 do SL pesquisados (fontes de fã, porque a wiki recusa o acesso automático; o grau 'fonte de fã, a conferir no anime' no texto, as fontes em `source`); 16 com `appearance`, e `age` e `height` onde a fonte os dá (Choi 22–27 e 1,88 m, Cha Hae-in 23 e 1,65 m, Jinwoo 24 e 1,90 m, Go Gunhee 1,82 m); o Baek corrigido (cabelo e olhos laranja; o amarelo de pupila em fenda e o branco só na fera). Sem retrato, por falta de fonte: Lee Eunseok, Park Jong-soo, Ahn Sangmin, Siddharth Bachchan. MT (23) e Naruto (152) ficam com o aviso no uso. Engine, para todo universo: `canon.canon_look`; o `turn add` mostra o retrato do card para cada ficha criada com canon_ref (🪞, `turns.canon_look_lines`); a ficha de card sem retrato avisa no apply (CANON_NO_LOOK: pesquisar antes de inventar, com a fonte num fato). docs/state_format.md. Teste test_solo_leveling (reprova no engine antigo). Suíte 1275 OK.

Leva 275 (Demiurgus, 2026-12-03, DEV-20261203-SL-37 [DEV] da klein_orleans T000134, achado em jogo no T000135; o autor: 'DEV-20261203-SL-37 resolver'; decisões em um pop-up de duas perguntas, as duas no recomendado) · **A hora que a prosa diz sai do relógio.** Causa: o 🧭 do `turn new` mostrava só o período ('entardecer'), nunca a hora; o Mestre tirava a hora da própria prosa, e o T000131 avançou 2 h 40 para uma cena que a narração fez em 2 h 15. Daí em diante a página ficou ~20 min atrás do relógio (T000132–T000134) e o agendado das 17h30 venceu no estado quando, na página, faltavam 18 min. Medido em seis mesas (~1.200 turnos): a hora afirmada ('São 17h12.', 'Agora são', 'Às 18h30,' abrindo a frase) fora do relógio do turno só na klein, 4 turnos (T000007, T000132–T000134); 'às 17h' de compromisso, mensagem citada (>) e menu ficam de fora (seriam 13 alarmes falsos). `calendar.narrated_hour_off` e `hhmm`; o apply recusa (`NARRATED_HOUR`) a hora fora de [relógio do início − 10 min, do fim + 10 min] e diz a faixa; `turns.clock_span`: o 🧭 do `turn new` e do `turn add` traz 'relógio 17:28→17:36', só para o Mestre (o cabeçalho que o jogador lê segue com o período, em todo universo). docs/state_format.md. Replay: os 4, nenhum outro. Teste test_world_tick.SceneClockTest (reprova no engine antigo). Suíte 1274 OK.

Leva 274 (Demiurgus, 2026-12-03, DEV-20261203-SL-36 [DEV] da klein_orleans T000123–T000134; o autor: 'se você está criando personagens diferentes do canon e as guildas canon também isso é um achado'; decisões em um pop-up de quatro perguntas, todas no recomendado) · **Quem faz o papel é o da obra.** Medido nas quatro mesas: os nomeados criados da klein estão em papéis que a obra não tem (atendentes, vizinhos, autônomos), mas a Guilda Tigre Branco nasceu no T000090 sem canon_ref e sem líder, o S novo (T000126) não chamou ninguém da obra e o 'melhor da casa é um A' do Go Gunhee era o Woo Jinchul sem nome. Pesquisa: na obra, o Choi Jong-in vai em pessoa à Associação logo depois da medida do Jinwoo e o Baek Yoonho chega em seguida (ANIME S2 ep. 7, MANHWA cap. 76–81). (1) CANON_UNLINKED: ficha ou facção criada com o nome de um registro da obra (o nome sem parêntese, o de dentro e os aliases; o mais longo vence, então a Associação do Japão não é a da Coreia; nome de uma palavra só casa inteiro; o PC fica de fora) recusa no apply e acusa no validate; canon.canon_in_text e canon_named. Replay: 1 disparo nas quatro mesas, a Tigre Branco. (2) CANON_CALLED: rules/guild.json#reevaluation.calls.S (Choi e Baek): o PC que ganha o rank da chave sem a ficha pelo canon_ref e o npc_decisions de cada chamado recusa. Replay na klein: o T000126, só ele. (3) 📎 no turn new (lookup.canon_cast_line): a organização da obra citada na entrada ou no lugar traz os personagens dela ainda sem ficha; o que o turno anterior mostrou não repete. Replay na klein: 2 em 134 turnos (T000124, escritório de Gwanak; T000131, a sede), os dois com o Woo Jinchul. (4) rules/portals.json#entry_routes: leilão, contratado, convite, guilda e convocação, com a escassez de S (NOVEL cap. 57); o índice aponta. Aliases nas organizações do SL (Associação de Caçadores da Coreia, Guilda Fama, Fiend, Reapers). gm/canon_and_sources.md. Testes test_solo_leveling (reprovam no engine antigo). Suíte 1273 OK. Pendente na klein (ao vivo): o Mestre põe canon_ref org_guilda_tigre_branco e o líder na facção, e cria o Choi Jong-in e o Baek Yoonho pelo canon_ref com a decisão deles para o anúncio do dia 7.

Leva 273 (Demiurgus, 2026-12-02, DEV-20261202-SL-35 [Design] da klein_orleans T000043, T000095, T000101–T000102; o autor: 'agora resolve o SL-35 também') · **A palavra que o jogador proibiu na fala do PC não volta.** Causa: a correção 'tio soa paulista' (T000043) foi gravada na DNA presa ao Kang ('coroa, nunca tio'), e nada no apply a conferia; o menu pôs 'tio' no Gu Man-sik e no Min-gyu e 'tia' na Sun-hee (4 opções em 3 turnos). Seção nova da DNA, `## Nunca na boca do PC` (- palavra — o porquê, o turno), e `apply_narrative.check_pc_never`: o menu que põe a palavra na fala sugerida do PC (depois do travessão) é recusado, PC_WORD_NEVER, para qualquer pessoa. `dna_list` serve às duas seções (as Muletas também). O modelo da DNA (`campaigns/_template`) diz que a correção se grava pelo porquê, com o alcance dele; `docs/state_format.md`. Replay na klein: as 4 opções erradas recusadas, nenhuma outra. Teste test_narration (reprova no engine antigo). Suíte 1271 OK. Na klein falta o Mestre pôr 'tio' e 'tia' na seção nova da DNA.

Leva 272 (Demiurgus, 2026-12-02, DEV-20261202-SL-31 a SL-34 da klein_orleans T000043–T000100; o autor: 'todos vamos resolver aqui'; decisões em um pop-up de quatro perguntas, todas no recomendado; o resto pela decisão do OOC do T000097 e pelo esperado dos achados) · **O portal que fica aberto, a semente que cresce, o Carisma em todos, o cristal com comprador e a Loja pelo rank.** SL-31: a regra de fechar 1 hora depois do chefe existia (`portals.json#place.close`) e o Mestre a cumpriu nos três portais comuns; o Duplo não tinha (`#double.close`: 1 hora depois da condição do templo e da câmara vazia) e nada avisava o portal deixado aberto. `engine/opt_in.check_left_open` (ligado por `rules/world.json#clocked_places.left_open`): o PC que sai de um lugar com relógio aberto, sem closed nem agendado dele no turno, ganha PLACE_LEFT_OPEN. Replay nos 101 turnos da klein: 1 disparo, o T000054, o certo. SL-32: `system.json#summon_seed` com a curva ×3 até o além (S 30, divindade 100, além 300), a mana paga 5 por cabeça ao chamar e mantido não custa (`#summon_seed.cost`; INT 54 e mana 654: 130 de uma vez), força da faixa abaixo com teto no S até o Job Change (`strength_cap`), forma pela faixa (`form_by_band`) e a prosa na faixa de hoje (`prose`, o [Design]). SL-33: a Oculta dá +3 nos sete atributos (o CAR entra) e o pedido 'em todos' vai aos sete (`#status_window.rule`). SL-34: `economy.json#crystals.buyers` (licenciado 24 h em todo distrito com portal, a tabela com o imposto retido na hora, B para cima por transferência, cristal acima do rank público vende e a Associação sabe); `checks.json#oracle.ruled_by` com 'cristal' (296 oráculos medidos: 1 disparo, o certo); `system.json#shop.catalog.window` (o catálogo pelo rank real e a fonte de ouro do inventário). Índice (vender de madrugada, dividir em todos, sair do portal, tropa, Loja). Testes test_solo_leveling (reprovam no engine antigo). A klein já fez os retcons de mesa (T000093, T000097–T000100); falta o Mestre reescrever o effect do traço invocacao_de_exercito pela regra nova.

Leva 271 (Demiurgus, 2026-12-02, pergunta do autor: 'gente que dentro do Portal coloca os cara de isca e mata, como aconteceu com Jinwoo duas vezes; até agora não aconteceu uma vez'; decisão em um pop-up: 1 em 8, o grupo do Bae da klein rola antes do portal) · **O grupo que contrata tem verdade escondida.** Causa: o universo tinha o depois (laws.json#hunter_crime) e a reação do Sistema (system.json#daily_quest.emergency_quest), mas nada no mundo decidia se um grupo que contrata caçador fraco é predador; o grupo do Bae (klein T000089) nasceu de oráculo sem essa pergunta. portals.json#hired_party: 1d8 ao virar estado (1 = predador), 1d4 (1 contrato, o Taeshik; 2–4 saque, o Dongsuk), 1d3 do sinal da obra (sem curandeiro, diária alta, boato), gravado no líder antes de narrar; o Sistema reage pelo aviso e pela emergência que já existem; nunca pelo poder do PC. Índice (📇 raide contratada, carregador, isca) e ponteiro em economy.json#raid_split. ~1,5–2 por campanha de 23 dias. Teste test_solo_leveling.test_the_hiring_party_rolls_its_hidden_truth (reprova sem a regra). Fontes: anime S1 ep. 5–6 e 9; fanmtl 36–39 e 54–55.

Leva 270 (Demiurgus, 2026-12-02, DEV-20261202-SL-30 da klein_orleans T000084–T000085 e a queixa do autor: 'sistema continua raso', 'ano é literalmente mais de 10 campanhas', 'um apartamento que o Mestre me oferece é bilhões', 'foi decidido com o oráculo; é para ser decidido pela regra', 'cadê o IPO'; decisões em três pop-ups: escala moderada, a financeira com a perda só em número, os três imóveis, grande paga e nova cresce, grande aberta e média faz IPO, a guilda do PC por porte; o resto é varredura do Demiurgus sem o autor achar o buraco) · **O dinheiro do PC na escala da campanha.** `universes/solo_leveling/rules/economy.json#investments` refeito: o `principle` (o PC rende por semana, nunca por ano; o mundo segue anual como cor), `pc_scale` (medido em 23 dias), o `procedure` (posição no inventário com tag `investimento`, 1d20 por semana, reason `renda:<peça>:<id>`), a `class_rule` e o `porte` (grande 500 bi, média 50, pequena 5, provisional: a grande tem capital aberto e paga dividendo, a média e a pequena são fechadas até o IPO; nunca do oráculo), o `ipo` (o tick do mundo lança ~1 a cada 10 dias pela tabela diária `world.json#daily_tables.ipo_seul` 1d10-9; a 1ª semana da cota na `first_week_table`, média +14,25%; a guilda do PC abre capital no porte médio e vende até 30%), as peças `acao_crescimento`, `acao_pagadora` (1% de dividendo por semana), `fundo_indice`, `fii` (1% por semana), `imovel` (aluguel da tabela, vacância, a quadra de portal com 30–50% de desconto) e `negocio` (bar, loja, transportadora: lucro de ~1,8% do capital por semana, gerente pago ou o PC presente, +2 com fama no bairro), `world_moves` (não só raide), a `financeira` (20% a cada 3 dias, 5% de perda só em número; ~12 mi em 23 dias), o `financiamento` (entrada 30%, parcela semanal, limite de 40% da renda comprovada pelo rank PÚBLICO, a retomada na 3ª parcela sem trama) e `closed_shares` (ação de guilda fechada só do dono, papel NPC). `#items.officetel_seul` 308 mi (KB, junho de 2026) e `one_room_predio_velho` 150 mi (provisional). `checks.json#oracle.ruled_by` e o `ORACLE_IS_RULE` em `rules.oracle_misuse` (genérico pelo dado do universo): dividendo, rendimento, juros e valorização saem da tabela; medido nos 292 oráculos: 1 disparo, o certo (o T000085). `opt_in.daily_tables`: a contagem negativa vira 0 e o dia sem nada não lança linha nem relatório. Klein (DEV): o T000088 (meta.retcon) retira F0031, F0033, K0463 e K0464, grava pela regra que a Caçadores e a Tigre Branco têm capital aberto e pagam ~1% por semana e refaz a opção 1 do menu. Testes `test_solo_leveling` (`test_the_money_runs_on_the_pcs_clock`: a média de cada tabela e a do IPO; `test_the_rare_table_skips_the_empty_day`; o board de Seul filtra a linha dele); reprovam no engine antigo.

Leva 269 (Demiurgus, 2026-12-02, DEV-20261202-SL-24, SL-25, SL-27, SL-28 e SL-29 da klein_orleans T000076–T000081 e duas queixas do autor: 'o Mestre distribuiu meus pontos por ele mesmo na missão oculta' e 'o glow-up está muito fraco, nem teve impacto, e é duas vias'; decisões em dois pop-ups) · **A Missão Oculta, o glow-up de duas vias, o teto no S, o limite do PC, o segredo do Sistema e a renda.** Pontos: os 15 livres do jogador entraram como ele disse; o +3 fixo é o da novel ('todos os atributos +3', Sistema), e agora sobe a SOR também (autor), vem no lugar da diária (`system.json#daily_quest.hidden_quest.replaces_daily`, SL-25) e a janela diz que é o Sistema. SL-25: o `MANA_CATEGORY` cala no Jogador com a mana pela INT (`validate._validate_derived`). Glow-up: `#glow_up.tracks` (corpo FOR/VIT/AGI → `profile.appearance_band`; rosto CAR → `profile.face_band`), `#glow_up.by_band` com o tamanho de cada faixa (altura acumulada até +10 cm no S, físico, rosto e o `em_volta`, provisional) no `APPEARANCE_STALE`, e o 👀 da multidão do Jogador traz o `em_volta` da faixa do CAR (`rules.crowd_line`); o C–B → S do Klein tinha mudado 3 cm, e o CAR 17 → 20 nunca chegou ao rosto. SL-27: `#daily_quest.reward.rank_cap` S e `rank_overflow` (cada degrau acima vira mais um item S). SL-28: `_base social.json#npc_interest.pc_terms` (`casual`, `nao`) no laço da NPC com o PC (`memory.pc_terms`): o 💗 segue no limite que o jogador disse e o `DESIRE_UNSHOWN` não cobra; o `romance: false` não serve (14 NPCs da don com 💗). SL-29: `#secret` e o `SYSTEM_SECRET_OPEN` (o Sistema sem `visible_to` do Jogador e as aliases da janela); fechado, o `GIFT_VOICE_LEAK` de sempre recusa o summary com a janela e outra testemunha (agora sem caixa: 'missão diária'); medido: 2 de 2 eventos com gente e o Sistema eram os vazamentos. SL-24: `economy.json#investments` (senhorio, ações em d20 por semana, empréstimo sem calote nem cobrança, nada que vire trama; provisional). Testes `test_solo_leveling` (face, segredo, Oculta e caixa) e `test_npc_interest` (`test_the_players_terms_lower_the_desire_line`); reprovam no engine antigo. Replay na klein (cópia): 0 erro; o turno de correção aplica.

Leva 268 (Demiurgus, 2026-12-02, DEV-20261202-SL-23 da klein_orleans T000073 e o pedido do autor: 'o equipamento que não aparece é do próprio SL' (a linha da DNA da klein no T000072), 'faltam os conjuntos' e 'nem os slots de equipamento bem feitos: sistema raso'; decisões em dois pop-ups) · **O equipamento do Sistema como o do cânone.** Pesquisa na novel (fanmtl 1–270, todas as janelas [Item]): o equipado some do corpo (131, 210) e o inventário guarda qualquer objeto, sem peso, e o põe na mão quando ele pensa (19, 21, 27, 33); a armadura reduz dano físico em % (Peitoral B +7%, Capacete S +15%, a janela de status mostra o total, 76, 80, 81); o acessório A e o S dão +20 em DOIS atributos (Colar do Guardião, 48; Brinco e Colar do Rei Demônio, 131, 135), e o nosso A dava +10 em um; o Orbe da Ganância (A) dobra o dano mágico (131); dois conjuntos na obra: a Coroa do Monarca dos Demônios (2 peças todos +5, 135; 3 peças todos +10 pelas wikis, provisional) e o par das Adagas do Rei Demônio (237). `universes/solo_leveling/rules/system.json#equipment`: `visibility`, `inventory` (o traço `jogador_do_sistema` no catálogo `origins.json#traits.sistema` com `dimensional_storage`: o container que o engine já tinha), `slots` (arma, segunda_mao, cabeca, armadura, maos, pes, colar, brincos, anel), `accessory_by_rank` (E2 D3 C5 B10 A20 S20, dois atributos), `physical_damage_reduction` (E2 D3 C5 B7 A10 S15), `magic`, `sets` e `set_bonus_by_rank` (2 peças 1/4, 3 peças 1/2 do acessório; conjunto novo só em chave de portal ou dungeon do Sistema, na própria peça). Engine: `rules.set_bonuses` (o maior degrau com N peças, no `powers`), `validate.slot_issues` (SLOT_UNKNOWN, SLOT_KIND, SLOT_ITEM_MISSING, SLOT_TWICE, só onde o universo declara slots), `combat._land` (`physical_damage_reduction_pct` no golpe, nunca no feitiço, no reason roll:*M/N), `magic_damage_mult` no `attack --cast`, `damage_mod_of` no golpe da arma (o par de adagas soma o mod de FOR por cima da AGI da finesse). SL-23: (1) o lote sem narração parava na falta dela e o aviso do estado novo só saía depois do apply: a recusa do dry run leva os avisos novos (`engine/apply.py`), e o `turn add` mostra o OVERLOADED, que agora diz a pilha mais pesada e que `weight_kg` é por unidade; (2) o nome dentro de item que uma ficha carrega é registrado (NAME_UNREGISTERED). Medido: a klein (cópia) valida com 0 erro; o lote que guarda os 66 cristais no inventário passa sem OVERLOADED. Testes `test_solo_leveling` (`test_the_slots_take_only_their_kind`, `test_the_set_pays_its_top_tier_and_the_dagger_pair_adds_strength`, `test_the_system_inventory_weighs_nothing`), `test_outside_powers.test_the_magic_prop_multiplies_the_spell_and_the_armor_cuts_only_the_blow`, `test_inventory.test_overload_is_a_warning_not_an_error`, `test_turn_builder.test_the_batch_shows_the_new_state_warning_before_the_prose`, `test_narration.test_name_inside_a_carried_item_is_not_unregistered`; suíte 1261 OK

Leva 266 (Demiurgus, 2026-12-01, queixas do autor na klein_orleans T000055–T000065: 'luta de turno em turno gasta muito uso', 'um rank E desequilibrado por 10 de xp' e 'meu personagem tem atributo alto e sofre'; decisões em quatro pop-ups; revisão por um subagente) · **O rank real, o capanga e a luta simulada.** Medido em 20 mil lutas com os números da klein: o Klein vencia 3 goblins E em 7% e 5 em 0%. A causa: o rank da arte (a espada E) decidia escala, acerto e dano, e não sobe quando o Sistema sobe o atributo. `engine/rules.py#attribute_rank` e `#real_rank` (opt-in `universes/solo_leveling/rules/ranks.json#rank_by_attribute`: o maior entre a arte e o maior de FOR, VIT, AGI, INT e PER, faixa 14–15 E, 16–17 D, 18–19 C, 20 B, 21–25 A, 26–27 S, 28–30 NAC) na classe de corpo (`checks.actor_rank` espada), na escala (`target_rank`) e no piso de PV; o guild.rank nunca entra. `rules/combat.json#minions` (SL): o monstro comum de rank até o maior rank real do lado de quem golpeia é capanga, sem defesa (MINION_NO_DEFENSE) e cai com o golpe que pousa (reason capanga:<quem>). `_base/rules/combat.json#round_narration.simulated`: a pedido do jogador, várias rodadas num turno (`rounds`; ROUNDS_UNASKED, SIMULATED_BOSS: o chefe só com 'chefe' no pedido). Textos do SL (ranks, guild, system: caixa, evolução, sombras) pelo rank real. Testes `test_solo_leveling.test_the_real_rank_is_the_attribute_and_common_monsters_are_minions`, `test_combat.test_the_simulated_fight_runs_many_rounds_only_when_asked`; suíte 1253 OK

Leva 265 (Demiurgus, 2026-12-01, DEV-20261201-SL-19 da klein_orleans depois do T000060, decisão do autor no pop-up: inerte, todo Jogador) · **A passiva (Desconhecida) Nv. MAX da primeira janela.** Conferida na fonte: a primeira janela de status (fanmtl 20) traz 'Unknown Lv.MAX' ao lado da Tenacidade, sem descrição; na obra ela só dispara com o Coração Negro e a morte do Jinwoo e leva ao Monarca das Sombras (cbr.com, secundária), trama que o projeto não tem para o PC (SL-CAN-09). `universes/solo_leveling/rules/system.json#starting_skills`: a (Desconhecida) nível MAX, sem mecânica, para todo Jogador (PLAYER_SKILL_MISSING a pede), e `#starting_skills.unknown`: o Mestre nunca lhe dá efeito, nome ou gatilho; o Sistema responde que a informação é insuficiente; o disparo é decisão do autor quando a trama dos Monarcas chegar ao PC. Replay na klein: só o PLAYER_SKILL_MISSING dela. Teste `test_solo_leveling.SlTableTest.test_the_unknown_passive_is_inert_like_the_canon`; suíte 1251 OK

Leva 264 (Demiurgus, 2026-12-01, DEV-20261201-SL-18 da klein_orleans T000056 e a queixa do autor 'o Sistema está raso', decisões do autor em dois pop-ups) · **O Sistema paga, fala e cresce como o do cânone.** Medido na klein: 30 janelas em 14 turnos, mas nenhuma dava coisa; o Klein ficou com mana 30 e um soldadinho com INT a subir. Pesquisa do cânone com três pesquisadores (novel pela tradução fanmtl, gamerant, screenrant, beebom; o fandom recusa leitura automática): a Sede de Sangue da emergência do Hwang, as Artes de Adaga pelo uso, a Mutilação que o Golpe Fatal virou no meio da luta com o Rei Formiga, os títulos Matador de Lobos e Quem Superou a Adversidade, o chefe que sempre larga, a mana pela INT, o nível que cura, a Missão Oculta e a Tenacidade do nível 1. `universes/solo_leveling/rules/system.json`: `#windows` (quando o Sistema fala sozinho), `#player_mana` (+10 por INT acima da base, provisional; MANA_INT_STALE), `#level_up` (cura; LEVEL_UP_HEAL no apply), `#starting_skills` (Tenacidade; PLAYER_SKILL_MISSING; o dano que pousa cai à metade abaixo de 30% no `engine/combat.py#_land`), `#feat_payment` (o feito do Jogador sai em janela: habilidade, nível, evolução, título, item), `#skills` (pelo uso, julgado no feito; evolução no meio da luta), `#titles` (um ativo, TITLES_ACTIVE; vantagem por `--tecnica`; `bonus_per_10pct_hp_lost` no attack), `#equipment` (a arma soma o dado do rank dela, `_item_extra`; o item equipado soma atributo, `rules.powers`; atributo por rank provisional), `#shop.system_drop` (o chefe sempre larga), `#daily_quest.emergency_quest` (habilidade + 10) e `#hidden_quest` (diária em dobro), `#class.unlock_level` 40 e `#summon_seed` (SL-18: quantos pela faixa do INT). Teste `test_solo_leveling.SlTableTest.test_the_system_pays_skill_title_gear_and_mana`; suíte 1250 OK

Leva 263 (Demiurgus, 2026-12-01, DEV-20261201-SL-17 da klein_orleans T000050, decisão do autor no pop-up) · **Como alguém goza é da ficha, não do oráculo.** 'A Sun-hee tem orgasmos múltiplos?' a 70% saiu NÃO excepcional e o pior virou ficha, contra o profile.intimate do T000048 ('pede de novo antes de recuperar o fôlego') e a libido alta do dado (D000013; o porquê do oráculo e o achado citaram D000010, que é o da Nam Bora); o Mestre já fez o retcon no T000051. O autor escolheu (b): o profile.intimate é do Mestre, pela libido, pelo temperamento e pela vida dela (`social.json#npc_temperament.own_line`), sem campo nem dado novo; a (a), o dado na criação, desmentiria fichas já escritas e um dado ruim limitaria a cena. `universes/_base/rules/checks.json#oracle.intimate_words` (com `intimate_not_before`: 'goza de prestígio' passa) + ORACLE_IS_INTIMATE em `engine/rules.py#oracle_misuse`; linha no `gm/oracle.md` §1. Medido nos 285 oráculos das quatro mesas: 2 perguntas (klein T000050; don T000037, a Beatriz e o amante), as 2 certas, nenhum falso. Pesquisa: 14% (Kinsey, 1953) a 43% (Darling, Davidson e Jennings, 1991, Arch Sex Behav 20:527) das mulheres relatam orgasmos múltiplos. Teste `test_rules.test_how_someone_comes_is_the_sheet_not_the_oracle`; suíte 1249 OK

Leva 262 (Demiurgus, 2026-12-01, DEV-20261201-SL-16 da klein_orleans T000047 e a parte [Design] do SL-15, decisões do autor no pop-up) · **A caixa aleatória tem tabela; a poção diz quanto; o Sistema vê o poder real.** SL-16: a caixa dizia 'um item do catálogo' sem tabela e a poção 'PV ou mana' sem quanto; o Mestre montou um d6. `universes/solo_leveling/rules/system.json#daily_quest.reward.box_table` (d20: 1–4 poção de vida, 5–8 de mana, 9–12 equipamento, 13–14 melhoria, 15–16 habilidade nova, 17–19 dungeon instantânea, 20 chave de portal; provisional), medida em 23 dias (~3,5 dungeons, ~35 mil de ouro no E; ~1 chave, rara como na obra); `#shop.catalog.items.pocao.effect`: vida pela `healing_table` do rank, mana pela reserva do rank (`mana_categories`), nenhum número novo. O 'rank do Jogador' nunca foi definido: é o maior rank da ficha (o do piso de PV), nunca o `guild.rank` da Associação. A venda do item materializado (`#shop.materialized_bridge`) fica igual. SL-15 [Design]: a recusa ORACLE_IS_REACTION e a âncora `improvavel` dizem que a gente que a demografia sustenta existe sem dado (a hora muda o quanto, não o se) e o porquê não desmente a cena narrada; linha nova no `gm/oracle.md` §1 (o ponteiro de plano antigo saiu para caber no orçamento). Teste `test_solo_leveling.test_the_random_box_has_a_table_and_the_potion_an_effect`; suíte 1248 OK

Leva 261 (Demiurgus, 2026-12-01, DEV-20261201-SL-15 da klein_orleans T000045 e as pendências P-SL-15 e P-10, autor) · **A reação de alguém ao PC não vai ao oráculo; Medicina do SL fica INT; Resistência do Naruto é FOR.** SL-15: 'alguma mulher puxa conversa com ele?' a 30% juntou o fato (há alguém ali) com a reação dela, que é do 💞 da ficha ou do papel NPC; o ORACLE_IS_CHOICE pedia nome registrado. `universes/_base/rules/checks.json#oracle.reaction_words` + ORACLE_IS_REACTION em `engine/rules.py#oracle_misuse` (no `oracle` e no `apply`), com o caminho certo na recusa. Medido nos 284 oráculos das quatro mesas: 1 disparo, o certo. A faixa errada ('rua quase vazia' em Sillim de madrugada) é condução: [Design], fica com o Designer. P-SL-15: Medicina INT (autor). P-10 (delegada ao Demiurgus): pela fonte do Naruto, Resistência FOR (`ficha.py#ACOES.inevitavel`: o corpo que aguenta é a Força), dor e tortura na Vontade (NSM §32-2), o alias VIT → FOR deixa de ser provisório (o PV já calibrado em FOR, P-01/P-03; a recomendação de VIT → VONT mudaria o PV e saiu), Intuição INT (segue a Percepção, NSM §9-4); a Persuasão contra a Vontade fica pela T-022 (autor 26/11, engine geral), embora o NSM diga Carisma contra Carisma. Nenhuma mesa do Naruto existe. Testes `test_rules.test_someone_reacting_to_the_pc_is_not_an_oracle_fact` e `test_naruto.test_body_endures_with_strength_and_will_takes_the_torture`; suíte 1247 OK

Leva 260 (Demiurgus, 2026-12-01, DEV-20261201-SL-14 da klein_orleans T000039, OK do autor no pop-up) · **A Vontade do SL é PER; o CON do MT não vai inteiro para o INT.** A Vontade rolou INT: o `attribute_aliases` do SL mandava o papel CON do MT (mana fina + percepção + vontade) inteiro para o INT, e a tabela de perícias citava só a fonte do bloco. Medido: com INT, os lobos (INT 3–4) resistiam com −4 a qualquer Intimidação. Decisão do autor: PER, o papel da Sabedoria do D&D 5e (Percepção, Intuição, Vontade). `universes/solo_leveling/rules/checks.json#skills.vontade` PER; a finta do SL lê com AGI/PER (`#contests.finta.attributes`); `_base/rules/combat.json#conditions.controlado` e o aviso CONTROL_NO_SAVE mandam resistir à mente por `--skill vontade` (MT igual: CON; o Naruto passa a VONT, como o `source/rules/GENJUTSU.md` dele); a leitura do duelo de elite e o `forms.social_vs_sheet` sem a sigla CON. Trava: cada perícia e disputa de todo universo cita a própria fonte ou é `provisional` (`test_project.test_every_attribute_mapping_cites_its_source`); a Medicina do SL (P-SL-15) e a Resistência e a Intuição do Naruto (P-10) ficaram provisional, com pendência. Regra no `dev/demiurgus/README.md` (atributo por uso, entrada por entrada). Testes `test_solo_leveling.test_the_wisdom_role_is_per_not_int` e `test_the_will_check_rolls_perception` (reprovam sem a correção); suíte 1245 OK

Leva 254 (Dev, 2026-12-01, DEV-20261201-SL-08 e SL-09 da klein_orleans, OK do autor) · **A cura diz quantos PV; o reason do traço marca o uso.** SL-08 (T000013): a cura E da Seo-ah fechou a mordida de 9 do Min-gyu e o `cast` não dizia quanto PV volta; o Mestre seguiu o costume da dante (T000191). `universes/_base/rules/combat.json#hp_recovery.magic_heal` escreve o costume, sem número novo: a cura devolve o PV da ferida que o rank fecha (o dano daquele golpe, `reason cura:<id>`); ferida acima do rank fica. O `cast` e a recusa CAST_NO_HEAL apontam a regra. SL-09 (T000010, T000013): o traço `invocacao_de_exercito` manda gravar a mana com `reason invocacao:<turno>`, e o UNUSED_TRAIT seguia acusando. `engine/apply_sheet.py#_mark_traits` conta o reason que começa pelo id do traço ou pela 1ª palavra dele (5+ letras, de um traço só); o aviso diz como citar (`trait:<id>`). Testes `test_magic_speech.test_healing_cast_shows_the_healing_scale_not_damage` e `test_heritage.test_trait_named_in_the_scene_marks_its_last_turn`; suíte 1232 OK.

Leva 253 (Dev, 2026-12-01, DEV-20261201-SL-07 da klein_orleans T000010, OK do autor) · **Anda e golpeia na mesma rodada.** Dois lobos a 12 m correram para o grupo e não morderam: o `attack` conferia o `engaged` só no `world/encounter.json` gravado, e a zona que o próprio turno grava antes (`op set world/encounter.json participants`) não contava, então a recusa NOT_ENGAGED tirava a ação principal de quem começava a rodada fora do corpo a corpo, PC ou NPC. A regra já dava movimento e ação principal por rodada (`universes/_base/rules/combat.json#actions`). `engine/combat.py#_check_engagement` soma as operações de `world/encounter.json` do turno (`ops.apply_op`) antes de conferir; `#engagement.move` diz que andar e golpear cabem na rodada (13th Age); a recusa diz "grave no turno a zona andada antes do attack". Teste `test_defense.test_move_and_strike_fit_in_one_round`; suíte 1232 OK.

Leva 252 (Dev, 2026-12-01, correção do autor: "veja o sistema, não o que falei literalmente") · **Todo país tem o noticiário dele.** As levas 250–251 fizeram do exemplo do autor um dado: o Brasil entrou no cânone como a origem do caçador brasileiro (laço com o PC da klein) e a Globo Internacional era o único canal estrangeiro, então a entrevista no Japão ou nos EUA não tinha canal. Agora `rules/social.json#press.national` é o modelo de todo país (`kinds: territorio`): o noticiário nacional (visto de dentro, convida) e a versão para fora (vista por quem está fora, só retransmite); o id é `<modelo>:<país>` (`engine/opt_in.py#press_channels`, `country_of`), o nome é apresentação (`names`; a Coreia guarda o telejornal da TV aberta). O país de origem do PC e se ele o apoia ficam com o Mestre. Replay na cópia da klein: o Min-gyu entrevistado no Japão (`reach --channel nacional:loc_japao`) passa no "Japão internacional" visto de Seul. Testes `test_the_deed_on_air_brings_the_interview` e `test_the_tv_shows_the_world_by_channel` reescritos sem o Brasil.

Leva 251 (Dev, 2026-12-01, pedido do autor: a entrevista pelo feito relevante, inclusive delegada a um membro da guilda em outro país; 3ª de 3 levas) · **A entrevista.** O feito do PC (about, quem posta, ou o `as` de um nome dele, a guilda) que chega à faixa de um canal com `interview` deixa a pendência 🎙️ no `turn new` (`engine/opt_in.py#interview_due`, `interview_line`) até o oráculo com `--why 'entrevista:<canal>:<K…>'` responder se o convite chega: fato do mundo, como a tirada de fama (a pergunta 'o canal quer?' o oráculo recusa, ORACLE_IS_CHOICE), com a faixa do oráculo pela faixa do fato (`rules/social.json#interview.likelihood_by_band`: cidade improvável, nacional incerto, global provável; sem número novo). A entrevista grava pelo `engine reach --channel` (a base é a faixa do canal, o dado ainda viraliza) e paga a fama pelo fame.due da 249; o item aceita `as` (nome do PC, `PUBLIC_AS`), e a fama vai à conta da guilda. Replay na cópia da klein: vídeo viral nacional → 🎙️ do telejornal e do canal dos caçadores → oráculo (NÃO, SIM) → entrevista ao vivo na faixa cidade → fama devida em Seul; o FAME_OVERDUE pegou a fama nacional paga com o id errado. Teste `test_solo_leveling.test_the_deed_on_air_brings_the_interview`.

Leva 250 (Dev, 2026-12-01, pedido do autor: TV, celular e rede numa interface só; 2ª de 3 levas) · **A grade da mídia.** `engine midia <c>` (`engine/opt_in.py#media`, `media_text`) monta, pelo lugar do PC, o que passa em cada canal (`universes/solo_leveling/rules/social.json#press.channels` com país e escopo: local, abroad, world; canal a cabo dos caçadores e Globo Internacional novos), o que chega só pelo celular (vínculo) e o em alta (`#press.trending`: faixa cidade+ dos últimos 2 dias, os números de `narration.json#feed.numbers`). O `turn new` traz a grade quando o jogador fala em TV, celular, notícia, feed ou post (`cli.MEDIA_WORDS`). Telas `#trending.screen` e `#interview_screen`; o `SCREEN` pega a TV narrada em itálico (1 acerto em 1104, o T000005 da klein, nenhum falso). O Brasil entra no cânone (`loc_brasil`, project). Replay na cópia da klein: Jeju gravado como notícia da Associação (S, nacional) aparece nos três canais coreanos e em alta. Teste `test_solo_leveling.test_the_tv_shows_the_world_by_channel`.

Leva 249 (Dev, 2026-12-01, pedido do autor depois da 248: mídia do SL coesa com a fama; 1ª de 3 levas aprovadas no pop-up) · **O post paga a fama, e o mundo vira notícia.** O fato público com faixa (`knowledge/_public.json`, `public_reach`) não movia a fama, e a TV da klein só falava de Jeju. Agora o post sobre o PC (about ou quem posta) é fonte de fama na região que a faixa cobre (`engine/opt_in.py#reach_anchor`; `apply_domain._public_sourced`) e fica devido como o rumor (`sm_rules.fame_due`, `FAME_NOT_RECORDED` → `FAME_OVERDUE`) até a operação que cita o id K… no reason; a faixa vira o público da regra da base (`universes/solo_leveling/rules/social.json#fame.gain.by_band`: bairro dezenas, cidade centenas, nacional e global região; a global paga no mundo). O portal S e a ruptura de Seul gravam a notícia pelo `reach` (`#press.world_news`, o `on_fire` de `rules/world.json`). Replay numa cópia da klein: o post viralizou (6) para cidade, o aviso deu +8–12 em Seul, a operação com K0030 pagou e o validate ficou limpo. Teste `test_solo_leveling.test_the_public_post_pays_fame_like_a_rumor`.

Leva 248 (Dev, 2026-12-01, DEV-20261130-SL-05 da klein_orleans no repositório DEV; pedido do autor) · **O celular é tela.** Nos T000005 e T000006 a mensagem e a chamada perdida saíram como `**Nome (hh:mm):**` na prosa, e o Mestre remendou na DNA da mesa. A tela vira regra do SL: `universes/solo_leveling/rules/narration.json#feed.phone_screen` (📱 no topo da conversa, `> **Remetente** · hh:mm ✓✓`, `> 📞 … · chamada perdida · hh:mm`) e o `#tv.screen` em citação com a tarja. O universo declara o padrão errado em `#screen_check`, e o `engine/narration.py` avisa `NARRATION` `SCREEN` no `turn add` (linha em citação não conta; o MT e o Naruto não declaram). Medido em 1104 turnos aplicados dos dois repositórios: 12 linhas, todas da klein, nenhum falso. Sem lembrete novo no `turn new` (o aviso chega antes do selo). Teste `test_solo_leveling.test_the_phone_is_a_screen_not_bold_dialogue`.

Leva 247 (Dev, 2026-11-30, DEV-20261130-SL-04 da klein_orleans no repositório DEV) · **O retrato é de todo mundo.** O `portrait` (peito, régua, marcas, famílias de traço, cópia) só existia no `narration.json` do MT; o SL e o Naruto herdam do `_base`, então o `profile.chest` certo de toda NPC adulta do SL recusava (SCHEMA, sem campos), o TASTE_WORD_BARE não achava comparação, e o resto do retrato (MARK_VAGUE, PORTRAIT_COMMON, PORTRAIT_COPY) estava desligado sem aviso. O bloco desce inteiro para `universes/_base/rules/narration.json#portrait` (como o 🌑 na leva 244; nada nele é do MT). Junto, o `apparent_age_base_lifespan: 80` (o humano do MT escrito como número) vira `apparent_age_base_race: "race_humano"`, lido no `races.json` da mesa: o humano do SL vive 85 e pedia idade aparente a todo coreano. Replay das fichas da klein_orleans (T000004, numa cópia): sai o SCHEMA e o APPARENT_AGE_MISSING; ficam 5 MARK_VAGUE legítimos (cicatriz, pinta e tatuagem sem tamanho e cor com nome), que o Mestre corrige na ficha. Teste `test_solo_leveling.SlTableTest.test_the_portrait_is_every_worlds` (reprova no antigo); suíte 1227 OK; don e dante válidas.

Leva 246 (Dev, 2026-11-30, DEV-20261130-SL-03 da klein_orleans no repositório DEV; decisão do autor no pop-up de 30/11) · **O porquê de a NPC querer o PC, e o fetiche nele.** Na sessão zero o jogador pediu que a NPC goste do PC, tenha fetiche e obsessão por ele por motivos dele (estrangeiro, mais novo, a pele que em Seul se lê como morena). O 💞 dizia só se ela quer; o porquê era livre do Mestre, e o `profile.fetish` dizia "nunca o ofício nem o PC" (só texto, sem recusa). Decisão: lista + dado; o fetiche pode ser um traço, e o PC inteiro também, mais raro e com entrega maior. Feito: `profile.desire.draws` (os traços do PC nas palavras do jogador; validate: lista de strings, SCHEMA); `engine/oracle.py#interest_roll` sorteia 1dN no quer e no segura e grava `draw` no dice/log (fica nos dados seguintes); o 💞 (`turns.interest_lines`) diz o porquê e o 🫂 (`memory.npc_lines`) "quer o PC, pelo traço: …". A obcecada (`npc_interest.obsession`, o excepcional comum, ~6–14% das NPCs) não sorteia: a fixação é nele inteiro, a entrega é maior e o `profile.fetish` pode ser ele (número que já existia, sem novo). Regra em `universes/_base/rules/social.json#npc_interest.draws`; `#npc_temperament.rule`, `fetishes_note`, `#pc_desire.rule` e a mensagem do `apply_narrative` trocam o "nem o PC"; `gm/character_creation.md` e `docs/state_format.md` citam o draws. Teste `test_npc_interest.test_the_draw_says_which_trait_of_the_pc_she_wants` (reprova no código velho com KeyError 'draw').

Leva 245 (Dev e Designer, 2026-11-30, DEV-20261130-SL-02 da klein_orleans no repositório DEV; decisão do autor no pop-up de 30/11) · **O glow up do Jogador.** Na sessão zero o jogador perguntou se o corpo muda como o do Jinwoo, e nada ligava a ficha à aparência. Cânone (anime S1, ep. 4–5): o corpo muda pelo Sistema e pelos pontos de status, sobretudo a Força, não pelo treino; a irmã nota que ele cresceu. A regra é só do SL (`universes/solo_leveling/rules/system.json#glow_up`, com situação no `index.json`): quando o maior efetivo entre FOR, VIT, AGI e CAR do PC com nível entra numa faixa de `scale_bands` acima de `profile.appearance_band`, o validate avisa `APPEARANCE_STALE` (aviso, como o `CASUAL_FEATS_STALE`): o Mestre reescreve `profile.appearance` e grava a faixa com reason `glow:<faixa>:<ATR>`, e quem o conhecia antes estranha na primeira cena; o redespertar pela porta do Portal Duplo é o primeiro degrau e renova o corpo. Junto, a recusa `THEME_UNKNOWN` passa a dizer como tirar a chave (`set config '{"content": {"themes": {"<tema>": null}}}'` num turno creation.* ou meta.config): a klein_orleans nasceu antes da leva 244 com `slavery` e ainda não tem PC, então nenhum turno meta aplica antes do `creation.setup`. Testes `test_solo_leveling.SlTableTest.test_the_body_climbs_with_the_band` e o `test_a_theme_the_world_lacks_is_refused` com a mensagem.

Leva 244 (Dev, 2026-11-30, achado do autor; decisão no pop-up de 30/11) · **Os temas sombrios por mundo.** O 🌑 (`clean_world`) só existia no `narration.json` do MT, e o Naruto e o SL não estendem o MT: lá nenhum tema disparava, nem a prostituição que cabe; e os três presets do SL gravavam `slavery: present`, um tema que o mundo não tem. A mecânica (as 20 cenas, o skip, as doses, o eco do fato) desceu para `universes/_base/rules/narration.json#clean_world`, e cada universo traz só `clean_world.themes`, com padrão e faces do mundo dele. MT igual (nove temas). Naruto: violência, tragédia, desejo com preço, pobreza e fome, crime de estrada (bandido, renegado, livro de bingo, tirano do comércio) e ecchi. SL: violência, tragédia, desejo com preço (room salon, anfitriã), crime urbano (agiota, mercado negro, caçador que mata na dungeon), pobreza e dívida, doença (o Sono Eterno), preconceito de rank e ecchi. O `validate` recusa a chave de um tema que o mundo não tem (`THEME_UNKNOWN`), e os presets do SL perderam a escravidão. O `content.md` §2 diz que a lista é de cada mundo. Testes: `test_solo_leveling.WorldsDoNotCrossTest.test_each_world_has_its_own_dark_themes`, `SlTableTest.test_a_theme_the_world_lacks_is_refused`.

Leva 233 (Dev, 2026-11-30, DEM-20261130-01, achado na leva 231 do Demiurgus) · **O travel e o rumor numa mesa do Naruto.** O `rules/travel.json` do Naruto guarda as rotas como lista solta com km (sem dias) e o `pc_speed` como texto para o Mestre; o `travel` quebrava (AttributeError no `.get` da lista; KeyError no `from_multiplier`), e o rumor nascido numa vila também (`engine/world.py#rumor_reach`). Agora a tabela de rotas sai de `engine/rules.py#travel_routes` (lista solta ou `{list}`); rota sem dias não é rota do engine (o travel pede `--days`, e a distância em km fica para o Mestre); o `pc_speed` sem os números é texto. Nenhum número do Naruto mudou; o MT segue igual (linha de base). Teste: `test_naruto.NarutoTravelTest` (reprova no velho).

Leva 229 (Dev, 2026-11-30, DEM-20261129-01, recado nº 41 do Designer liberado pelo autor; o orçamento no pop-up de 30/11) · **O recado de NPC não é pulo.** As duas trocas de texto do recado, sem engine: `universes/mushoku_tensei/policies/gm_conduct.md` §7 ganha, no item do turno composto, "Recado a NPC não é pulo: ele sai de cena e volta por `schedule`." (+69 bytes); `policies/narration.md` §3 corta a repetição do §2 ("…não teto (§2).", −72). Saldo −3. O teto é por arquivo: o `gm_conduct.md` passava de 9200, e o autor moveu 60 bytes de teto do `narration.md` (15100→15040) para ele (9200→9260), com a soma igual (`tests/test_project.py#RULE_BUDGET`). O Naruto não ganha a linha: não tem `policies/` e não tem mesa onde o erro apareceu. Nenhum teste citava a frase que saiu. Teste novo não há (texto de conduta); suíte 1188 OK. Medir depois: o próximo recado a NPC nas mesas volta por agendado.

Leva 228 (Dev, 2026-11-29, DEV-20261129-01 da giraud; decisão do autor no pop-up depois da medida) · **O nome do agendado não é nome sem registro.** Na giraud T000067 o `NAME_UNREGISTERED` acusou "Lene", a mentira do Aldric no texto do agendado SCH0010, que o 📅 do cabeçalho repete a cada turno. Medido: 16 turnos da giraud (T000042–T000069) com o aviso só pelo cabeçalho, todos "Lene"; don e dante 0. Fora a Lene, o único nome sem registro nos 106 agendados das três mesas é "Transplante" (dante SCH0037), que não é gente: 0 aviso legítimo perdido. Agora o texto de todo schedule gravado entra no vocabulário conhecido, como já entravam fatos e rumores (`engine/narration.py#name_vocab`), o que cala também a mentira contada no corpo da cena (giraud T000043). Depois: giraud 0 aviso pelo cabeçalho; don 4 e dante 3 no corpo, iguais. Teste: `test_narration.test_name_in_a_recorded_schedule_is_not_unregistered` (reprova no velho). Suíte 1188 OK; validate das três mesas igual.

Leva 227 (Dev, 2026-11-29, DEV-20261127-01 da giraud; decisão do autor no pop-up depois da medida) · **O amend do resumo por evento leva o turno junto.** O `event_amend` com `{"event": "E…", "field": "summary"}` trocava o resumo só no ledger; o `turns/T….json#events[n].summary` ficava com o texto velho, e o `validate` passava (giraud T000062 sobre o E000084 do T000061). O caminho inverso (`{"turn", "field": "events[n].summary"}`) já levava o ledger junto. Medido nas três mesas: 5 registros divergentes (dante T000037, T000110, T000228; giraud T000052, T000061; don 0), todos por esse caminho; o único leitor do texto do turno é a narração externa (`engine/external.py`, só a cena externa aberta). Agora `_amend_events` (`engine/apply_memory.py`) troca o resumo do registro quando ele ainda é o texto velho, anota em `amended` do turno (com `seal_was`) e sela de novo. Os 5 velhos ficam como estão (decisão do autor: o ledger está certo e a janela da narração externa já passou deles); nada no estado das mesas. Teste: `test_turn_builder.test_event_summary_amend_carries_the_turn_record` (reprova no velho). Suíte 1187 OK; validate das três mesas igual.

Designer (2026-11-29, Demiurgus DEM-20261129-01 e DEM-20261129-03; decisões do autor no pop-up depois da medida) · **O recado de NPC e o floreio do jogador.** (1) DEM-01: na don e na dante, 58 turnos com recado na entrada; 17 passam de 1 h, e em 16 o jogador pediu o pulo ou é o próprio PC que anda. A única falha é a dante T000218: a narração seguiu a Frida por 240 minutos (a carta da Hilda, a tina que faltava, a compra de 42 cobres, o banho), sem o Dante decidir nada; a don faz certo (T000156, T000158: o recado sai de cena e a volta chega por `schedule`). Decisão: recado nº 41 ao DEV (`design/recado-dev.md`), uma linha no `gm_conduct.md` §7 («Recado a NPC não é pulo: ele sai de cena e volta por `schedule`.») e um corte repetido no `narration.md` §3, saldo −3; segue na lista como [DEV] até a leva. (2) DEM-03 fechado sem texto: em 8 turnos com floreio (don, dante, giraud), 7 voltam mais fortes (o Sankt Bogen, dante T000189; o Gustav no chão, don T000018; o urso no shadow boxing, T000239; a pose do Giraud, giraud T000013); o morno, o flerte de CAR 30 (dante T000123), é anterior à leva 216 do Carisma, que já o cobre. Volta se o erro aparecer.

Leva 226 (Dev, 2026-11-29, Demiurgus DEM-20261129-04 e AM-20261111-07; decisões do autor no pop-up depois da medida) · **O dinheiro fala a moeda do mundo.** O engine escrevia "cobres" fixo em 16 mensagens e no fato da ordem delegada; no Naruto, que conta em ryō, o fato da ordem ficaria gravado errado. Agora o rótulo vem de `rules/economy.json#unit_label` (`Universe.money_label`; sem ele, cobres, o do MT): ordem delegada, `engine price`, `QUEST_REWARD`, `PRICE_RANGE`/`PRICE_DRIFT`, `MONEY_UNSOURCED`, o recap, o domínio e o fechamento; o Naruto põe `unit_label: ryō`; o MT segue igual. Docstrings e o `COPPER_PER_GOLD` (SM §24, do MT) ficam. Teste: `test_naruto.NarutoMoneyLabelTest` (reprova no engine velho). O AM-07 foi fechado aqui e reaberto no mesmo dia: a giraud T000067 achou o caso de custódia que a medida da don e da dante não via.

Leva 225 (Dev, 2026-11-29, Demiurgus T-020; aprovada pelo autor em 26/11, o escopo no pop-up de 29/11 depois da medida) · **O mistério diz o meio.** Queixa de 26/11: a Cassandra mandar um dragão ficou sem 'como conseguiriam?'. Medido: 1 mistério criado nas mesas (don thread_dragao), com o meio inventado (o cristal-isca, sem registro no cânone do MT); as tramas fora de mistério já tinham o meio no estado. Agora a verdade nova ou mudada leva `truth.means` (id do cânone ou do estado, item da tabela, ou `{created, rank, who}`), senão `MYSTERY_MEANS` no apply (`engine/apply_memory.py#_check_mystery_means`, `_base/rules/checks.json#mystery.means`, `gm/oracle.md` §3-A); o fio gravado antes não muda (numa cópia da don, o fio do dragão segue andando). Plano de NPC fora de mistério fica de fora (sem erro visto). Teste: `test_mystery.MysteryTest.test_truth_names_its_means` (reprova sem a recusa); o fixture do `test_creation` ganhou o meio. Suíte 1185 OK.

Leva 224 (Dev, 2026-11-29, Demiurgus; decisão do autor no pop-up depois da medida) · **A ordem delegada em ryō no Naruto.** As faixas de prazo da ordem delegada (`_base/rules/economy.json#orders.lead_by_price`) são em cobre do MT; o Naruto conta 1 ryō = 1 unidade, com preços de ×9 (lámen 70) a ×37 (restaurante 150–300, NARUTO RPG 36-4 ①) da refeição de taberna do MT (8 cobres): toda compra chegava uma faixa mais devagar. `universes/naruto/rules/economy.json#orders.lead_by_price` com os limites ×20 (provisional); a pressa e a regra seguem da base; inerte no MT. A triagem fecha o que estava velho: T-042 e T-002 feitas (levas 217–218 e 213), T-021 absorvida pela T-127, T-092 descarta, T-122 e T-126 ficam lá (assinadas pelo autor), T-020 com o plano da leva 225. Achado novo: DEM-20261129-04 ("cobres" no Naruto). Teste: `test_naruto.PhysicsTest.test_order_lead_tiers_are_in_ryo` (reprova com as faixas da base).

Leva 223 (Dev, 2026-11-29, Demiurgus DEM-20261129-02; decisão do autor no pop-up: "tem que ter as recompensas do mundo") · **O Naruto paga com o catálogo do mundo.** O universo Naruto não tinha `rules/rewards.json`: o catálogo morava só no MT e, depois da leva 220, só a categoria `atributo` (da base) passava; toda outra recompensa numa mesa do Naruto recusaria com `REWARD_CATEGORY`. Agora `universes/naruto/rules/rewards.json` traz as 8 formas do NARUTO RPG §55-2 (técnica, artefato, contrato, o corpo, tutor, acesso, bênção que cresce, poder político; sem a 'bênção nova' do MT: a fonte diz que não existe nona) e o peso da §55-5 com step 0 ('feito D paga D', a preferência do autor; B, A e S literais, D e C provisórios); o 📇 do Naruto aponta para ele. Inerte no MT: nenhuma linha no MT nem na base. Teste: `test_naruto.PhysicsTest.test_the_reward_catalog_is_the_eight_of_the_source` (reprova sem o arquivo: só `atributo`). Suíte 1183 OK.

Leva 222 (Dev, 2026-11-29, Demiurgus; revisão pedida pelo autor, 'muita coisa no engine geral') · **A MENU_DAY vira opção de mesa.** A leva 219 pôs a recusa do dia longo em todo universo; ritmo mexe com gosto (teste 4 do contrato do Demiurgus). Agora ela só liga nas mesas com `config.pace` em `_base/rules/narration.json#menu_day.paces` (`acelerado_total`: a don e a dante, onde o erro foi medido); a linha 🕰️ segue a mesma chave (`apply_narrative.long_day_turn`). A P-08 ganhou a revisão na triagem: o treino por dia do Naruto fica (decisão do autor), sem erro visto, com os números provisórios até a primeira mesa do Naruto. Teste `test_menu_pace.MenuDayTest.test_it_is_a_table_option_by_pace` (reprova no velho).

Leva 221 (Dev, 2026-11-29, Demiurgus P-05/P-06; decisões do autor nos pop-ups depois da leitura chave a chave) · **A fama e o patrono genéricos sobem à base.** A fama do Naruto era cópia da do MT: as 11 chaves idênticas e `anomaly_reaction.renome_threshold` vão a `_base/rules/social.json#fame`; 8 chaves do patrono (design, dials, asked_blessings, unasked_offer, living_world, no_patron, silence_warning_turns, closing) vão a `_base/rules/origins.json#patron`, e o Naruto as lê. Ficam no MT: `state` (loc_mundo_seis_faces), `knows_dragon_god`, `knows` (mana), `gift` (a Dádiva) e a herança inteira (subir uma chave ligaria a máquina no Naruto, `rules.heritage_rules`). A trava de camada passa a olhar a folha (`test_project.test_each_block_lives_in_one_layer`). Prova: MT fundido igual chave a chave; validate da don e da dante idêntico. Teste `test_project.test_clean_fame_and_patron_keys_live_in_the_base` (reprova no velho).

Leva 220 (Dev, 2026-11-29, Demiurgus P-08; decisões do autor nos pop-ups de 29/11) · **O atributo cresce: recompensa comum e o dia de treino do Naruto.** Nas mesas, 0 mudança de atributo em 569 turnos. (1) Base: o atributo é recompensa comum (`rewards.json#attribute.category`, ou junto do corpo e da bênção), +1 e +2 no S (a `max_points` que já existia), com o porquê; saíram a trava 'raro' e o espaçamento de 3 recompensas (`engine/sm_rules.py`). (2) Naruto: o relógio de semanas copiado do MT vira o dia de treino (`naruto/rules/progression.json#training_clock.daily`, `unit_days` 1): cada dia rola d20 + atributo + domínio contra a CD; sucesso = menor; margem 10+ ou 20 natural = médio na hora; 3 sucessos = médio. O menor sobe o atributo até 15; o médio (`treino_medio:<arte>`) sobe o domínio até C ou o atributo até 20 com a fonte (`treino_medio:<arte>:<tutor|lugar|gatilho|preco>:<qual>`); acima, `TRAINING_CEILING`. O engine ganhou `training_unit` e o modo por dia (`train --days`); o MT segue igual. Testes `test_rewards.test_attribute_reward_is_common_and_coherent` e `test_naruto.NarutoDailyTrainingTest` (reprovam no velho).

Leva 219 (Dev, 2026-11-29, Demiurgus P-09; decisão do autor no pop-up depois da medida) · **O dia longo pede a opção que vira o dia, no menu.** O 🚪 do dia longo já existia no turn new e saiu 19 vezes na don e 16 na dante; o menu daquele turno trouxe a saída 2 e 2 vezes. A garantia vai ao ponto de uso: do 10º turno de jogo no mesmo dia em diante, fora de luta e cena íntima, o turno que termina no dia e traz menu marca a opção que vira o dia (`menu --day <n>`) ou diz por que a cena fica (`--day-skip "<porquê>"`); sem isso, `MENU_DAY` (recusa no apply; o turn add a deixa pendente). O turn new mostra a linha 🕰️ no turno em branco. Regra na base (`_base/rules/narration.json#menu_day`), MT e Naruto. Medido: dispararia em 49 turnos na don, 50 na dante e 5 na giraud (~25% dos menus). Testes `test_menu_pace.MenuDayTest` (reprova no velho).

Leva 218 (Dev, 2026-11-29, Demiurgus: T-042, decisão do autor no pop-up) · **A ficha acompanha a tabela de mana revista.** O `fix` das 3 fichas Grande (200→300) recusou com `MANA_LOCKED`: a trava da maturação (SM §18) só aceitava traço, e a mudança era da regra, não da ficha. O `MANA_LOCKED` (`engine/apply.py`) aceita a mana máxima que sobe ao valor exato da tabela (`magic.json#mana_categories`) da categoria que a ficha já tinha; subir a outro valor ou trocar a categoria no mesmo turno segue recusado. Teste `test_world_state.ManaMaturationTest.test_sheet_follows_a_revised_category_table` (reprova no velho). dante npc_elin e npc_rolf a 300/300 pelo `fix` (T000274); giraud npc_ingrid no repositório DEV com a 217.

Leva 217 (Dev, 2026-11-29, Demiurgus: leva E, T-042 e T-003; decisões do autor nos pop-ups de 29/11) · **A Grande da mana do MT e duas medidas revistas.** T-042: o SM §5-A diz que o nativo prodígio raramente passa de Grande (200) e o §18 cobra 250 pelo feitiço Rei: o mago Rei nativo nunca lançava o próprio rank (na obra, a Rei de água nativa lança um por dia e quase cai). A Grande vai a 300 (`universes/mushoku_tensei/rules/magic.json#mana_categories`): um Rei e 17% de sobra, a sobrecarga ×10 do Avançado (400) fora dela; o resto da tabela e os custos ficam. A Média 80→120, aprovada antes, saiu na revisão: o canto pleno (×3 sem pagar, SM §17) já sustenta o duelo do nativo. As 3 fichas com Grande nas mesas (dante npc_elin e npc_rolf, giraud npc_ingrid) esbarraram no `MANA_LOCKED` e foram na leva 218. Teste `test_rules.TablesTest.test_native_prodigy_tank_casts_its_own_rank_once` (reprova no velho). T-003: o pro rata do domínio saiu antes de ser feito: o fechamento semanal já existe (`calendar.json#world_pace`, 'instantaneo', nas duas mesas desde 12/11) e a medida da dante correu antes dele; volta a medir depois de uma semana de jogo. P-09 revista com a medida (o lembrete no dia longo; a trava TIME_SWALLOWED saiu e o recado de NPC foi ao [Design], DEM-20261129-01).

Leva 216 (Dev, 2026-11-29, Demiurgus; as quatro peças aprovadas pelo autor no pop-up de 29/11) · **A leva do Carisma.** Numa cópia da don_asura (CAR 32 + aura = 34), os cinco checks sociais saíam como sucesso automático com as mesmas 2 imagens de presença (a mentira também), o 📐 dizia «escala, não margem … não é folga» (o casual entregava menos que um 19 no dado), a régua mostrava o CAR com o texto físico («lenda ambulante») e a multidão não reagia (admiração em ~15% dos turnos do Don, ~7% do Dante). (1) O casual vale a faixa da distância, a mesma do dado: 2 faixas acima = com sobra, 3+ = escala (`checks.json#margin_bands.by_gap`), gravada em `band` e no 🎲; o `task_bands.narrate` e o `feat_piece` pedem o ato com a sobra; vale para todo atributo (revê a decisão de 22/11). (2) CAR efetivo 18+ em lugar público (sem `private_to`, fora de quarto e aposento) dá no `turn new` a linha 👀 pedindo a reação da gente em volta, sem ficha nem NPC novo (`social.json#scene_cast.crowd`). (3) O CAR ganha régua social por faixa (`attributes.json#everyday_impact.CAR`, fusão por chave), no `turn new`, no recap e no 📏 do check. (4) `stats.casual_feats.CAR` pode ser por perícia (persuasao, intimidacao, enganacao, presenca; `casual_feats.by_skill`), 2–3 em cada; o check mostra só as da perícia testada; a lista antiga funciona, com `CASUAL_FEATS_BY_SKILL` (aviso: pc_don, pc_dante e um NPC da dante; giraud no DEV). O aviso de imagem velha já disparava sem a faixa gravada (validate e check): ficou igual, com teste no formato novo. Testes: `test_rules` (`test_attribute_two_bands_above_is_a_casual_feat`, `test_casual_social_feat_is_not_an_unasked_roll`, `test_casual_feat_images_follow_the_skill`, `test_charisma_has_its_own_social_ruler`, `test_crowd_reacts_to_high_charisma_in_public`) e `test_world_state.test_superhuman_attribute_asks_for_casual_feat_images`, todos reprovando no código velho. Simulação jogada na cópia da don_asura (mesma cena do mercado, antes e depois). Feito também no AgentApollo-Dev.

Leva 215 (Dev, 2026-11-29, Demiurgus: P-01 e P-03 da absorção do Naruto; a fórmula aprovada pelo autor no pop-up de 29/11) · **A escala do Naruto calibrada.** Os números do combate do Naruto eram provisórios e copiados da escala do modificador do MT: o genin caía em 2 golpes, o PC canônico perdia da ameaça padrão do próprio rank, o cast somava o INT cru (até +20) ao dano e o golpe de taijutsu quebrava (`KeyError: 'weapon_damage'`). O bench da escala (scratchpad; 27 âncoras do databook ×4, 7 critérios, a régua do autor de ~6 golpes limpos no mesmo rank) reprovou os provisórios (2/7) e aprovou a fórmula (7/7), que entra assim: no engine, sem mudar o MT, o PV sai de `derived.hp_max.calc` quando o universo o dá (base, peso do mod, peso do marco, bônus por categoria da reserva), a CA soma o domínio de `derived.ac.rank_bonus_of`, e `combat.json#attribute_in_damage` (falso no Naruto) tira o atributo do dano do golpe e do cast, enquanto `body_as_weapon` faz o desarmado usar o rank; no Naruto, a escada E 1d4 · D 1d6 · C 2d6 · B 4d6 · A 6d8 · S 11d8 em `ranks.json#spell_damage` e `combat.json#sword_rank_extra_damage`, o PV = máx(FOR + reserva, piso D 25 · C 60 · B 120 · A 215 · S 400), a CA = 10 + VEL + taijutsu e a ameaça simétrica (ataque = eixo piso, CA = 10 + eixo, `combat.json#monster_by_rank`). O teto por distância segue texto: os números já o produzem. Testes `test_naruto.NarutoScaleTest` (5, reprovando no código velho); validate da don e da dante igual antes e depois. A decisão e a medida em `dev/demiurgus/naruto/triagem.json` (P-01, P-03). Feito também no AgentApollo-Dev.
Leva 214 (Dev, 2026-11-29, Demiurgus: princípio de ritmo do rascunho do Solo Leveling; decisões do autor no pop-up de 29/11) · **A ordem delegada.** O dia dura 19 turnos na mediana do don_asura (máximo 35; dante 41), e o dante gravava débito, agendado e contrato à mão (7 de 29 débitos, nenhum com o item entregue); o agendado comum ainda virava cena quando vencia com o PC no lugar. Agora o pedaço `turn add ordem <item> "<o que chega>"` (`--qty`, `--pressa`, `--to`, `--payer`, `--location`) faz tudo num turno: preço do praticado no lugar ou da tabela com o mercado (nunca do PC), × o fator da pressa; débito; agendado com `order` e `agenda` (📦 no 📅); e o contrato como fato. A entrega chega no fluxo, sem cena, sem skip e sem tick extra (`world._fire_scheduled`), com o item no `inventory.carried` de quem recebe e `📦 entregue` no tick. Os números ficam em `universes/_base/rules/economy.json#orders` (provisional): o prazo pela faixa de custo (Shadowrun 5e encurtado, com o teto de 10 dias do autor: 4 h, 1, 3, 7 e 10 dias), `normal` e `urgente` (÷2 no prazo, ×1,5 no preço; o autor: vale no MT). O nível `instant` só existe no universo que o liga (o SL, pela fusão por chave); no MT ele recusa e não tem nenhuma linha. Testes: `test_turn_builder.OrderTest` e `test_universe_mechanics.InstantOrderTest`, reprovando no código velho. Feito também no AgentApollo-Dev.
Leva 213 (Dev, 2026-11-29, Demiurgus: simulação da T-002 pedida pelo autor, "se acontecer pode fechar o buraco") · **A fila do cânone sem saída e duas quebras do universo sem as chaves do MT.** Simulada numa worktree descartável com a sandbox_naruto: (1) o tick lembra só o 1º evento da fila fora da agenda, então o evento que o PC tornou impossível travava a fila inteira, e a saída não tinha nome; agora o lembrete diz: o agendado vai sem dia, `status: cancelled` (o status que as mesas já usam), o porquê na description, e a fila anda (`engine/world.py#canon_queue_due`; `docs/state_format.md`); (2) o resumo do `turn add` chamava `_when` em agendado sem dia e respondia `❌ KeyError: 'day'` depois de gravar (`engine/turns.py`); (3) `engine/narration.py` lia `rules["earth_terms"]`, que só o MT tem: no Naruto, todo turno com narração quebrava no `turn add` (a sandbox gravou por script e não pegou). Nada muda no MT. Testes `test_impossible_queue_event_has_a_named_exit` e `test_universe_without_earth_terms_narrates` (`test_universe_mechanics`), reprovando no código velho; suíte 1162 OK.

Leva 212 (Dev, 2026-11-27, Demiurgus: peças T-022, T-023 e T-024 da absorção do Naruto RPG; decisões do autor no pop-up de 26 e 27/11) · **Perícias sociais, elenco ativo e a NPC que muda na ficha.** T-022: Persuasão e Intimidação resistem pela Vontade (CON); toda mentira declara `--ouvinte` (confia = vantagem, contradiz = desvantagem, sabe = cai sem dado: `LIE_CONTEXT`, `LIE_KNOWN`); a Intuição do PC sem etiqueta pede `--declarou` com o trecho da fala (`INSIGHT_UNDECLARED`, caso dante T000142); a dádiva viva não é alvo social (`GIFT_NOT_PERSON`); Atletismo resiste pela maior entre Atletismo e Acrobacia, ou `--resiste`; contra o PC o dado fica visível e a saída diz que só informa; a mesma perícia contra o mesmo alvo no turno avisa `CHECK_REPEAT`. T-023: `engine/world.py#out_of_cast` tira do elenco ativo quem o PC não puxa há `cast_rotation.drop_after_days` (7) dias: sem iniciativa fora de cena, fora do esquecido do `offstage_after_turns`, linha 🗂️ no recap; exceções: patrono, companheiro, vínculo 2+, cena íntima, plano vivo, agenda, `against_pc`, a cena; o relógio começa na ficha. Replay: don 14 fora (o de 26/11 tinha o Rolf, que morreu), dante 16 (o de 26/11 contava monstros mortos). T-024: a linha íntima nova vai à ficha dela no mesmo turno, ou `INTIMATE_NOT_ON_SHEET` (don: 0 de 19 chegavam); o campo do caráter que muda (jeito, o que quer, desejo, fetiche, íntimo) pede a linha 🌱 na prosa (`CONSEQUENCE_LINE`; `social.json#sheet_change_line`); o skip lembra a ficha de quem é próximo no `SKIP_FLOWS`. Testes em `test_rules`, `test_world_moves` e `test_relationships`, cada um reprovando no código velho. Validate das duas mesas igual antes e depois. Proposta: `1b366b67:dev/demiurgus/leva_T022_T023.md`.

Leva 211 (Dev, 2026-11-25, achado da giraud_ashton visto no DEV) · **A flag repetida que sumia calada (achado DEV-20261125-02).** No T000061 o pedaço `npc npc_runa … --uses K0247 --uses K0248 --motive desejo --motive G2` gravou só `K0248` e `G2`: o argparse guarda o último valor de flag simples, e o desejo sumiu (o apply avisou `DESIRE_UNSHOWN` numa decisão movida por desejo). Agora, em todo pedaço do `turn add`, a flag de lista (`--uses`, `--perceived`, `--motive`, `--witnesses`, `--actors`, `--about`, `--tags`, `--party`, `--related`) repetida soma os valores, como o `--refused`; a de valor único repetida (`--keeps`, `--location`, `--importance`…) recusa o lote com `BAD_PIECE` dizendo qual. O `turn add --help` diz isso no topo. Teste: `test_repeated_flag_sums_list_and_refuses_single` (reprovava com `[plano]`); suíte 1109 OK.

Leva 210 (Dev, 2026-11-25, achado da giraud_ashton visto no DEV) · **O cabeçalho que contava o recado (achado DEV-20261125-01).** No T000057 a entrada «dizer que volta amanhã antes da noite, e estar de volta às três» dava ao `check_said_by_verb` o recado {volta, amanhã, antes, noite, estar, três}; a fala estava certa em travessão, mas o cabeçalho `📍 … 🕰️ … 📅` contava como parágrafo de prosa e tinha quatro dessas palavras («meia-noite às três», «amanhã, tarde», «A Nadia volta», «hoje, noite»), e a recusa dizia «a conta em resumo» sem mostrar onde: nove tentativas. A suspeita do Mestre (a ação depois da fala entrar no recado) não era a causa: o recado só recusa quando 60% dele está num parágrafo de prosa. Agora o `PROCEDURE` de `engine/apply_narrative.py` também pula 📍 e 📅, e a recusa traz o recado inteiro, o começo do parágrafo que o contou e as palavras em comum. Teste: `test_speech_verb_is_declared_speech_and_silent_pc_gets_a_line` (cabeçalho com as palavras do recado passa; reprovava antes); a narração do T000057 passa no engine novo e recusava no antigo; suíte 1108 OK.

Leva 209 (Dev, 2026-11-25, achados da giraud_ashton vistos no DEV; decisões do autor no pop-up) · **O NÃO do oráculo sem castigo, o gosto do PC fora do oráculo e a NPC que sai da vida dela (achados DEV-20261124-01 a 03 e adendo).** (01, giraud T000048) O AGENTS.md §8, o `gm/oracle.md` §3 e o `intencao_inteira` do perfil juntavam o NÃO do oráculo e o teste falho em «muda o caminho e o custo»; agora o NÃO só põe a pista em outro caminho, sem custo de castigo, o custo é do teste falho de quem age, e a `--why` cita o fato gravado que arma a cena (o K0141 da Nadia faltou). (02, giraud T000049–T000050) O oráculo deu SIM ao gosto do PC numa figurante e a ficha rolou o 💗 de novo (NÃO), desmentindo o evento: a recusa `ORACLE_IS_DESIRE`, antes do dado e também no oráculo à mão, barra a pergunta com «gosto dele»/«gosto do <PC>» ou com as palavras do `taste_words` (todas, até duas; singular ou plural) e manda criar a ficha, que rola o 💗 e o 💞. Medido: 3 disparos em 128 oráculos das três mesas (giraud T010, T039, T049), os 3 certos. (03 e adendo, giraud T000050–T000053) O 🌹 da ficha nova lembra `rules/social.json#npc_temperament.own_line`: temperamento e guarda são o piso; `desire_line`, `intimate` e `fetish` saem da vida dela (ferida, ofício, história) e puxam um fio ou objetivo; traço de povo só com fonte, nunca costume inventado (`docs/state_format.md`). A giraud já estava certa pelos retcons T000051 e T000053. Testes: `test_rules.test_pc_taste_is_the_sheet_roll_not_an_oracle`, `test_temperament_traits.test_the_dice_sets_temperament_and_guard_and_the_gm_cannot_change_them` (reprovam no antigo). Suíte 1108 OK. Feito aqui e no MUSHOKU TENSEI - DEV; aqui o AGENTS.md §16 encurtou para caber no orçamento.

Leva 208 (Dev, 2026-11-23, achado da giraud_ashton visto no DEV; decisões do autor no pop-up) · **O PC mudo (achado DEV-20261123-03).** No T000039 a entrada era só intenção de fala («avisar o Lukas que o volume 5 saiu») e a prosa a contou («O recado sai curto: …»); o `PC_SPEECH_INDIRECT` só olhava aspas, travessão e vocativo. Agora o verbo de fala (avisar, agradecer, perguntar, dizer, falar com, explicar, convidar…; fora o OOC e o «sem dizer») também é fala: o apply recusa a prosa sem fala nenhuma (travessão, bilhete ou o Elo com o nome do PC) ou com o recado contado num parágrafo de prosa, e o `turn new` mostra a linha 🗣️. Medido nas mesas: 138 entradas com verbo, 2 recusas (giraud T000039, dante T000039), as duas certas. No T000040 a Elsa e a Isolde falaram com o Giraud calado: o `PC_SILENT_MENU` avisa quando um NPC fala nos 3 últimos parágrafos, o jogador não deu fala e o menu não traz fala do PC (62 de 501 turnos, aviso). O `AGENTS.md` §3: lembre pelos arquivos, nunca pela memória própria do agente (o Mestre da giraud gravou a regra na memória do host); as fixtures «pergunto ao Bruno» com o PC calado viraram ação. Teste: `test_narration.test_speech_verb_is_declared_speech_and_silent_pc_gets_a_line` (reprova no antigo). Suíte 1107 OK. Feito aqui e no MUSHOKU TENSEI - DEV.

Leva 207 (Dev, 2026-11-23, pedido e decisões do autor no chat) · **O perfil do autor no Modo Mestre.** O `agents/author_profile.json` só saía no recap e nenhum contrato o citava; medido, o que o engine lembra a cada turno sai (cabeçalho ~100%) e o que só está no recap some (itálico 19% e cheiro 44% na don). O `AGENTS.md` §3 cita que o perfil vence a DNA da mesa, o passo de narrar da `rpg-turn` lê o 🎯 e depois o 🎬, e o `turn new` de cena mostra a linha 🎯 com os ids do perfil (o id antigo corta a fonte depois do «;», sem mexer no perfil). O recap mostra o `about` do perfil, se houver. A DNA do `_template` vira só o que é da mesa: Vozes, Patrono, Trilha, Muletas, Da mesa e Trechos; o `narration_review.md` manda ao autor o que vale para toda mesa. Teste: `test_turn_builder.test_turns_without_dice_remind_every_six` (reprova no antigo). Suíte 1106 OK. Feito aqui e no MUSHOKU TENSEI - DEV, onde o conteúdo do perfil e as DNAs mudaram também.

Leva 206 (Dev, 2026-11-23, achados da giraud_ashton vistos no DEV; decisões do autor no pop-up) · **A Igreja sem lei em Ars (achado DEV-20261123-01, etiquetado [Design]; o miolo era do engine).** A sessão zero gravou a Igreja de Milis com poder de lei em Ars (o fio e o relógio fechando casas de cópia), e o T000036 narrou «proibido em Ars pela Santa Igreja»; o engine aceitou porque a facção não tinha onde dizer onde tem lei. A facção soberana ganha jurisdição: o `jurisdiction` da ficha, o `canon_ref` que é local (a coroa) ou o padrão do cânone (`rules/laws.json#jurisdiction.canon`: a Igreja só tem lei no Reino Sagrado; fora, a fé, o sacramento e a denúncia aos fiéis, nunca pedir à coroa). O `turn new` e o `turn add` mostram a linha 🏛️ do membro na cena fora da lei da facção dele (`engine/sm_rules.py#jurisdiction_lines`); soberana sem jurisdição avisa `FACTION_NO_JURISDICTION` (nas mesas, só a Casa Silbern da dante). Achado no caminho: na giraud, quatro `faction_ids` gravados como o texto «[fac_x]», sem aspas (a Ingrid estava fora da Igreja para o engine); o `turn add` recusa valor que parece JSON e não é (4 de 4 no histórico, todos errados) e o `validate` avisa a lista que é texto. A cota branca da Ordem do Templo (é azul, `org_ordem_templo`) e a jurisdição entram como P1 e P2 em `policies/erros_canonicos.md`. Testes: `test_laws.test_sovereign_faction_has_law_only_where_it_rules`, `test_turn_builder.test_bare_list_value_refuses` (reprovam no antigo).

Leva 206 (Dev, 2026-11-23, achado da giraud_ashton visto no DEV) · **Quem passa pela cena não é vazamento (achado DEV-20261123-02).** No T000038 a Frida segura o PC na escada por iniciativa e sobe; o Otto sai com o lote. O `NPC_NO_VECTOR` não contava o PC como testemunha (agora conta, fora do evento offscreen) e o `EVENT_OUTSIDE_SCENE` acusava quem entra por iniciativa percebendo o evento ou tem a saída gravada (agora fica fora; a recusa diz como gravar a saída). Medido no histórico do DEV: EVENT_OUTSIDE_SCENE dante 15→12, don 22→20, giraud 3→1, com a Frida e o Konrad da dante T000176 seguindo; NPC_NO_VECTOR perde 3, todos vistos pelo PC. Testes: `test_turn_builder.test_who_enters_and_leaves_mid_turn_is_not_outside_the_scene`, `test_world_tick.test_pc_witness_is_a_vector` (reprovam no antigo). Suíte 1106 OK. Feito aqui e no MUSHOKU TENSEI - DEV.

Leva 205 (Dev, 2026-11-22, achado da giraud_ashton visto no DEV) · **O nome do próprio PC não é vocativo (achado DEV-20261122-07).** Na giraud_ashton T000027 o `PC_SPEECH_INDIRECT` recusou uma entrada sem fala. O achado suspeitava da junção do `--option` (« — ») e do «SIM» em caixa alta; medido, nenhum dos dois dispara: o gatilho era «No meio do caminho, Giraud compra», lido como vocativo porque a lista de nomes incluía a ficha do PC, e daí o teste dependia de palavras da entrada coincidirem com as falas da prosa (por isso a entrada final, com o mesmo trecho, passou). Nas mesas, 15 entradas do RPG e 14 do DEV caíam nesse vocativo falso (don T000041 «No fim, Don termina», T000053 «Já que Dora quer, Don faz»), todas o jogador falando do PC em terceira pessoa. O nome do PC sai dos vocativos e segue fora das palavras contadas como fala (`engine/apply_narrative.py#check_pc_speech`). Teste: `test_narration.test_declared_pc_speech_is_direct_speech` (reprova no antigo). Suíte 1102 OK. Feito aqui e no MUSHOKU TENSEI - DEV.

Leva 204 (Dev, 2026-11-22, achado da giraud_ashton visto no DEV) · **«Está a mulher» não é lusitanismo (achado DEV-20261122-06).** O `LANGUAGE` acusava «está a mulher» na giraud_ashton T000026 («Sentada na beira do catre (...) está a mulher que a cidade inteira chama de Fogueira»): o padrão de «estar a + infinitivo» (`rules/narration.json#language_register.pt-BR.drift`) pegava todo -ar/-er/-ir depois do «a», e «mulher» termina em -er. Medido nas narrações das cinco mesas dos dois projetos: esse padrão disparou uma vez só, esta, falsa. O padrão deixa de fora os substantivos femininos em -er e o «a par» (mulher, colher, par); «estava a esperar» segue acusado. Teste: `test_turn_builder.test_language_and_table_rules_reach_every_turn` (reprova no antigo). Suíte 1102 OK. Feito aqui e no MUSHOKU TENSEI - DEV.

Leva 203 (Dev, 2026-11-22, pedido e decisões do autor no pop-up) · **Escala é escala, não margem.** O autor viu o sucesso sem dado por faixas narrado como vitória por folga, o feito ajustado à história. A causa era do engine: o `check` convertia a distância em degrau da escada de margem (2 faixas = com sobra, 3+ = escala, `margin_bands.by_gap`), e a 📐 dizia «muda a categoria: o que era um vira vários», a mesma tarefa de mortal, só maior; 3, 4 e 5 faixas davam a mesma linha. Na don_asura T000231 (AGI 34, divindade encarnada, contra a Percepção 10 do Ulf, 5 faixas) saiu «anda pela casa como o vento, por onde há fresta», e nem o T000231 nem o T000141 usaram as imagens ✨ da ficha. Agora o sucesso por faixas não tem degrau de margem: a linha 🎲 diz a faixa de quem age contra a da tarefa, a 📐 diz «escala, não margem» com `rules/attributes.json#task_bands.narrate`, as ✨ vêm antes dela, e a rolagem grava `casual` (`gap`, `actor_band`, `task_band`). O feito vai ao turno com `turn add feito r<n> "<o ato>"`, e o apply recusa sem ele (`CASUAL_FEAT_MISSING`) ou com ele fora da narração (`CASUAL_FEAT_UNNARRATED`), como o verso do canto. As imagens gravam a faixa em que foram escritas (`stats.casual_feats_band`), e o `validate` avisa quando o atributo efetivo passa dela (`CASUAL_FEATS_STALE`; na don, a AGI do Don foi escrita para monstro vivo e hoje é divindade encarnada: 8 avisos). O 2+ ranks segue na escada (`by_gap`), com a régua `impact_scale`; o «por onde» (achado T000205) fica. Testes: `test_rules.WhoResistsTest.test_casual_feat_is_the_actor_size_and_goes_to_the_narration`, `test_world_state.test_superhuman_attribute_asks_for_casual_feat_images` (a faixa), e os dois do feito casual que mediam a margem, reescritos. Corrigido também o porquê da leva 201 (era o `check_casts` do apply, não o `validate`). Suíte 1102 OK. Feito aqui e no MUSHOKU TENSEI - DEV.

Leva 202 (Dev, 2026-11-22, pedido do autor) · **O Controle por extenso na linha do dado.** A sigla CON bate com a Constituição do D&D (o próprio autor as cruzou). A linha 🎲 do `check` diz «CON (Controle)» (`rules/attributes.json#attributes.CON.label`; as outras siglas seguem curtas) e CTL entra como atalho (`checks.json#check.attribute_aliases`, `universe.json`). A chave da ficha segue CON: renomear para CTL mexeria no estado de todas as campanhas. Teste: `test_rules.test_control_reads_in_full_on_the_dice_line` (reprova no antigo). Suíte 1101 OK; as três mesas validam. Feito aqui e no MUSHOKU TENSEI - DEV.

Leva 201 (Dev, 2026-11-22, pedido e decisões do autor no pop-up) · **O INT é o dano mágico e a Vontade é do Controle.** O autor viu o Controle sem o papel da Sabedoria do D&D e o INT sem peso no combate. O diagnóstico: o CON já era o acerto do feitiço (`engine/combat.py#run_spell_attack`), a concentração (canto, efeito mantido, magia mista), Percepção e Intuição; o furo era o dano do feitiço só no dado do rank (o físico soma o mod de FOR/AGI) e a Vontade no CAR (o SM §6 dá ao CAR presença, negociação e liderança; o §34 escreve «VONT/CAR» na pressão de mana, e a decisão do autor vence). Correção do D&D registrada: no 5e a concentração é resistência de Constituição, não de Sabedoria. Agora: o `attack --cast` soma o mod(INT) do conjurador uma vez por feitiço, como o mod(FOR) da arma (o crítico dobra os dados, não o mod), na hora do ataque e não no cast: o cast guarda só o dado da tabela, que o `check_casts` do apply compara (`rules/ranks.json#spell_damage.plus`; o texto original dizia que o `validate` recalculava os casts antigos, e não recalcula: corrigido na leva 203); a perícia Vontade e o alias VONT vão para o CON (`rules/checks.json`, `universe.json`, `combat.json#mana_pressure`, `attributes.json`); a resistência social do NPC segue no CAR. Testes: `test_outside_powers.test_spell_damage_adds_the_caster_int_once`, `test_rules.test_will_is_control` (reprovam no antigo). Suíte 1100 OK; as três mesas validam. Feito aqui e no MUSHOKU TENSEI - DEV.

Leva 200 (Dev, 2026-11-22, pedido do autor; decisão do 05 no pop-up) · **Os achados DEV-20261122-04, 05 e a cor do mamilo, da
giraud_ashton, resolvidos no MUSHOKU TENSEI - DEV e portados.** (04) `DESIRE_SILENT` aceita a intenção gravada por
`op set agent_state/<npc> intentions` no mesmo turno (o aviso seguia com ela gravada). (Mamilo) `NIPPLE_UNDESCRIBED`: mamilo e
aréola nomeados, cada um com a sua cor; a cor é da parte nomeada antes dela, e da seguinte quando a liga «da/das/como as»;
`auréola` conta; radicais «caramel», «da cor», «mesma cor» (`rules/narration.json#scene_altitude.nipple`). Nos 135 turnos de
corpo nu das quatro mesas, 13 recusariam: 11 com a cor numa parte só (dante T000219–220, don T000051, 125, 127, 190, giraud
T000014, 016), 1 limite (don T000245, mamilo sob a lã). (05) `COPY_THREAT`, aviso: com PC reencarnado, `copy_words` de
`domain.json#investment.inovacao` (cópia, edição ou livro pirata, pirateado, cópias baratas ou mal feitas, contrafação) no menu,
rumor, evento ou valor de op (fio, `on_complete`, sessão zero) avisa; o `reason` não conta; a regra cita obra escrita e arte.
Nas quatro mesas: giraud T000003 e T000018, os dois reais, nenhum falso.

Leva 199 (Dev, 2026-11-22, pedido e decisão do autor) · **A voz que só o dono ouve não vira saber de quem estava perto.** O autor viu na don_asura o Veldora, já liberto (T000296), reclamar que o Raphael não fala mais com ele e o Raphael responder com a piada que esconde a evolução (o «é impressão sua» do E36, a semente do Manas). Pesquisado o cânone (wiki de Tensura, Veldora Tempest e Ciel/Chronology), o autor escolheu segui-lo: no Estômago o Raphael e o Veldora trabalham juntos (o T000289 vale); liberto, só pelo Corredor da Alma; a Ciel nasce do nome e só então o Veldora sabe dela. A causa no engine: `profile.visible_to` não era conferido, e toda testemunha aprendia o summary inteiro, com a fala do Raphael (16 de 483 eventos da don; 4 vazamentos reais fora do Veldora selado: Erik T000197, Konrad T000229, Berta T000245, as cinco do quarto T000285; dante 0). Agora o summary que cita quem só alguns ouvem, com testemunha fora do `visible_to` e fora do selado dentro de quem ouve, o apply recusa sem `public_summary` (`GIFT_VOICE_LEAK`, `engine/apply_memory.py#_voice_overheard`; regra em `rules/origins.json#patron.gift.voice.heard`; `docs/state_format.md`; `test_heritage.SealedBeingTest.test_voice_only_the_host_hears_does_not_ride_the_summary`). As crenças velhas da campanha e a fala do T000296 ficam com o Mestre (OOC).

Leva 198 (Dev, 2026-11-22, pedido e decisões do autor) · **Sai o consentimento como regra, dentro e fora da cama; a flag romance só com romance.** O autor viu a regra virar trava que o Mestre usava para outras coisas e que travava até os NPCs (na DEV, dante T000280–T000281: «sem resistência», «por escolha própria» nas decisões da Magda). Saem `CONSENT_REQUIRED`, `CONSENT_IMPOSSIBLE` (cena e casamento), `MARRIAGE_CONSENT`, o aceite do nomeado no `NAME_UNWANTED` (o do líder do grupo fica como decisão), o bloco `rules/social.json#consent` e o «'não' é 'não'» (AGENTS §13, `content.md` item 3, que vira «NPC com vontade própria», `agents/npc.md`, `social.json`, `combat.json`, `system_audit.md`). O `consent: true` fica só como o «se entrega» do Predador (abre caminho, não trava). A trava de menores (`CONTENT_POLICY`) e a violência sexual fora de cena (`content.md` §1.5) ficam. A flag `romance` entrava na cena íntima sem romance porque nada a definia: `ROMANCE_UNBACKED` recusa `romance` com `intimidade`/`sexual` sem aresta `romance: true` entre os participantes (gravada antes ou no turno); sozinha, segue o flerte e o beijo (`content.md` §4, `state_format.md`). Testes: `test_the_engine_asks_no_acceptance_for_the_scene`, `test_seal_or_captivity_no_longer_blocks_the_scene`, `test_romance_flag_in_the_intimate_scene_needs_the_romance_edge`, `test_marriage_is_mutual_and_celebrated`, `test_name_needs_cost_and_the_trait` (reprovam no antigo); o teste do esboço da leva 197 tira o Bruno e a Carla da cena (rolavam 💞 com dado real e falhava às vezes). Suíte 1096 OK; as três mesas validam.

Leva 197 (Dev, 2026-11-22, pedido do autor) · **Os três achados da giraud_ashton (DEV-20261122-01, 02 e 03), portados do MUSHOKU TENSEI - DEV.** (01) `NAME_UNREGISTERED` não acusa o título de obra ou objeto que o estado já nomeia: o `name_vocab` (`engine/narration.py`) conhece as palavras com maiúscula do 📌 Fixo do PC, dos fatos e dos rumores não retirados (`test_work_title_fixed_in_the_state_is_not_an_unregistered_name`). (02) O esboço completado no turno (`op set <npc> stub false`) rola 💗, 💞 e 🌹 como ficha nova (`turns.stub_completed`, `turns.stub_roll_ops` no `turn add`); o 💗 sai na linha da op e o `apply` aceita o `desire_match` e o temperamento só com o valor do dado (`test_stub_completed_in_the_turn_rolls_like_a_new_sheet`). (03) `turn add set <campo>` recusa chave fora do turno (`TURN_SKELETON`/`TURN_OPTIONAL`, dizendo o nome parecido; conferido contra as 573 tentativas das mesas e os campos que o engine lê) e `drop <campo>` tira o campo opcional do topo (`test_set_refuses_a_field_outside_the_turn_and_drop_takes_an_optional_one_out`). Os três testes reprovam no engine antigo; suíte 1095 OK; as três mesas validam. Não portado: o orçamento de regra do bloco do autor no AGENTS.md (o bloco só existe lá).

Leva 196 (Dev, 2026-11-21, OK do autor no chat) · **Os seis achados da don_asura de 20/11 (T000270, T000285–T000292) e o pente fino como aviso.** (1) `NAME_UNREGISTERED`: a ficha de antes do lote (o traço que o turno remove, o Degenerado sacrificado) e o nome com maiúscula no effect de um traço (Réplica Reforçada) são vocabulário (`engine/narration.py#name_vocab`). (2) Voz do Mundo: o `heard_by` aceita `"mundo"` e `"local:<loc>"`, que o engine expande para todo vivo com ficha no alcance; a mesa que declara `config.world_voice.reach` (a TR0001 como dado) tem o alcance mínimo conferido pelo marco (`reason marco:<tamanho>`) ou pelo Festival (`WORLD_VOICE_REACH`; `engine/apply_memory.py`, `rules/combat.json#outside_powers.world_voice.reach`, com os levels e os kinds de local). O retcon (`meta.retcon`) não dá mais `ASLEEP_ACTS`: corrige o passado. (3) Raphael, pesquisado nas legendas do anime (E35, E36, E37 em subs.yakuaru.com) depois que o autor cobrou: **ele brinca**. Nega três vezes a própria fluência (E36 03:54, 04:22, 18:46), arma a resposta antes de entregar (05:02–05:32), devolve a palavra do dono (18:27), faz birra quando cortado (E37 17:42–18:39); e ainda abre muito por Notice. O estágio Raphael (`origins.json#patron.gift.acting.stages.Raphael`) ganhou esse repertório e a cena do E37; os avisos de rótulo e de «senhor» que eu tinha proposto ficaram de fora (iam contra o cânone). A negativa de piada tem base própria (`refused basis: brincadeira`). O `config.patron.name` segue o nome do traço quando ele evolui (`engine/apply.py#_sync_patron_name`), e a ficha da dádiva com o nome de outro estágio recusa (`PATRON_NAME_STALE`; `engine/rules.py#gift_name_stale`; nome próprio da mesa, sem estágio, passa). (4) Manas: `mechanics.evolves {at: nome}`, no turno em que o dono dá nome ao traço (`reason nome:<dono>`), o nome dado é o name e o into vai em aliases; fora disso ou incompleta, `EVOLVE_ON_NAME` (`engine/festival.py#_on_name`); o estágio declarado não pede bênção (`BLESSING_STAGE`); o cartão 🧠 mostra «evolui em Manas (quando o dono lhe der um nome)» (LN 15, cap. 2). (5) Modo Automático no sono do Festival: só para a fase que pede o corpo (devorar, ressuscitar; E35 19:19–22:01) ou para proteger (`rules/combat.json#outside_powers.auto_mode`). (6) O Fator Dragão sobe no turno da libertação do Veldora, que vem depois do despertar quando o Don decide (E36; a mesa já fez no T000294): o cartão `campaigns/don_asura/gm/festival.json` foi alinhado ao effect do traço (commit de campanha à parte). (7) `AGENDA_MET`: o agendado da 📅 com o PC e outro ator avisa uma vez quando o turno os põe juntos em cena antes do prazo (`engine/apply_npc.py#_check_agenda_met`; o engine carimba `met`); fechar é do GM. (8) O pente fino avisa e não trava: a linha 🔎 no `turn new` de jogo na retomada e na virada de dia (o `WORLD_REVIEW_DUE` saiu; autor: a revisão obrigatória gastava muito uso). Testes novos, todos reprovam no código antigo: `test_narration…test_removed_trait_and_effect_names_are_registered`, `test_combat.AsleepTest.test_retcon_of_the_past_does_not_wake_the_sleeper`, `test_festival.FestivalPhasesTest.test_the_voice_reaches_what_the_table_declares`, `test_dadiva_viva.GiftTest.test_joke_no_passes`, `test_dadiva_viva.SageStageTest.test_the_evolution_carries_the_name`, `…test_manas_comes_when_the_owner_names_it`, `test_world_tick…test_agenda_met_before_the_deadline_warns_once`; o do pente fino virou `test_persistence…test_turn_new_warns_of_the_world_review_without_refusing`. Campanha don_asura (ao vivo, a parte dela vai por OOC ao Mestre): `config.world_voice.reach`, o `evolves` do Manas no traço `grande_sabio` e o «nunca mente» do `config.patron` e da ficha do Raphael; o `config.patron.name` vira Raphael sozinho no próximo turno. Testado numa cópia da mesa. Os design/MEMORIA.md e RETOMAR.md ainda dizem que o pente fino trava: são do Designer.

Leva 195 (Dev, 2026-11-21, OK do autor no chat) · **Prazo de quest cobra a consequência da escolha.** Achado num playtest sintético do Codex (goal de condução do Mestre) na cópia de testes `MUSHOKU TENSEI - DEV`, trazido para cá e ampliado. O tick dizia `on_ignore or on_fail`: a quest aceita vencia com "outra party aceita". Agora `engine/world.py#quest_deadline` dá o `on_fail` quando a quest foi aceita e o `on_ignore` quando não foi. Aceita é o `status: accepted` **ou** o `accepted_by` preenchido: os Mestres daqui gravam quem aceitou e deixam `open` (o `quest_vale_guarda` da dante está assim), e a versão da cópia, só pelo status, errava esse caso. Sem o campo da escolha, a linha diz "decidir a consequência pelo estado da quest". O recap mostra «— prazo vencido: …» na linha 📋 enquanto a quest estiver aberta, porque a pendência do tick some depois do avanço (`engine/memory.py`). O teste `test_world_tick.TickTest.test_quest_deadline_follows_the_choice_after_resume` reprova no código antigo. Campanhas: nenhuma com prazo vencido hoje. O `quest_armazem_la` da don vence em 162022, está `open` e sem `accepted_by`, então vai cobrar o `on_ignore`. Se o Don já resolveu o armazém, o Mestre fecha a quest antes de avançar o dia.

Leva 194 (Dev, 2026-11-20, OK do autor no pop-up) · **DON-20261119-01, DON-20261119-02 e os três achados de 19/11 (T000263, T000267, T000268).** (1) O `world.revisao` é turno de mesa, como o `meta.*`: não consome o menu nem vira imagem e lembrança da cena (`engine/apply.py#_apply_scene`; `docs/state_format.md`); as 7 revisões sem menu da don_asura zeravam o menu do turno anterior e punham "Pente fino do mundo…" no 🎞️ do recap. (2) Pessoa com ficha e sem rank de arte conta como o piso (iniciante) no `scale`, no `check --vs` e no `attack` (`engine/checks.py#floor_rank`; a linha diz "sem arte na ficha: o piso"); grupo sem ficha e monstro sem rank seguem como antes. A Consorte contra a espada deus sai 2+ acima (nomeada: em rodadas). No histórico, só o T000141 tinha saído "vs —". NPC morta não leva o `TEMPERAMENT_OFF_RULE` (a ficha é história; `engine/validate.py`). (3) `BEAT_SKIP_STALE`: na cena íntima acima do beat, trecho do `skip_requested` (4+ palavras) que já estava no pedido ou no input de um dos 6 turnos anteriores, e não está no `player_input` deste, é recusado (`engine/apply_narrative.py#_stale_skip`). A regra "as palavras dentro do player_input" ficou de fora: recusaria 14 dos 26 pedidos legítimos das duas mesas, porque o input é paráfrase. Medido: das 13 cenas íntimas com pulo, só o T000267 recusa. (4) O `BODY_SHOWN` diz quantas palavras da ficha saíram, quantas precisa e quais faltam, e lembra que a parte coberta pela roupa não precisa sair (`engine/narration.py`); a régua (50% na nudez) é a mesma. No T000268 seriam 6 de 7, faltando dentro, palácio, castanho, pelos…: o Mestre vê que é o pelo coberto e a "castanho-escura" que virou "escura". (5) O engine não lê o sentido da opção de menu: o portador de traço que desperta vê a porta a cada `turn new` e no recap, enquanto falta a evolução do Festival: «🌾 Festival de …: N/10000 almas (só gente…; monstro e fauna 0) ou um marco maior ou supremo no turno. Caça de monstro não abre a porta» (`engine/festival.py#door_line`). Testes (os 6 reprovam no código antigo): `test_persistence.SaveLoadTest.test_world_review_keeps_the_menu`, `test_rules.CheckProvenanceTest.test_target_without_rank_is_the_floor`, `test_temperament_traits.TemperamentTest.test_dead_npc_keeps_the_sheet_without_warning`, `test_fidelity.ContentPolicyTest.test_skip_request_is_from_this_turn`, `test_narration.NarrationAuditTest.test_body_shown_says_what_is_missing`, `test_festival.FestivalDoorLineTest.test_the_door_shows_until_the_festival`; o alvo do `test_techniques` ganhou rank (sem ele, o piso tornava o golpe narrativo). Campanha: nada a refazer; o retcon do T000267 já está no cursor da mesa, com o jogador. Achados originais:

> ### DON-20261119-01 · [DEV] O turno world.revisao do pente fino apaga o menu em aberto
>
> 2026-11-19 · `don_asura`, T000250–T000252 · **Observado:** o `turn new` do jogo foi recusado por WORLD_REVIEW_DUE (virada de dia);
> o Mestre fez o T000251 (`world.revisao`, só ops de review.why, intenção e gancho, sem menu); depois o `turn new --option 1` do
> jogador recusou com MENU_OPTION ("o menu em aberto tem 0 opções"): a revisão zerou o `scene.pending_menu` do T000250. O Mestre
> abriu por `--input` citando a opção. **Esperado:** como o `meta.*` (docs/state_format.md:108), o `world.revisao` sem narrativa
> de cena preserva o menu, para o `--option N` do jogador valer depois do pente fino. **Suspeito:** a regra de preservação do menu
> no apply (lista de tipos que consomem o menu).
>
> ### DON-20261119-02 · [DEV] O `scale` contra alvo sem rank diz "mesmo rank: combate pleno" e "sem dado" juntos
>
> Mesa `don_asura`, T000254. `scale --actor pc_don --rank-of espada --vs npc_cassandra_redbat` (a Consorte, sem rank de arma
> nem de disciplina) respondeu "mesmo rank: combate pleno". **Esperado:** alvo sem rank conta como o piso. De passagem: o
> `TEMPERAMENT_OFF_RULE` avisou na ficha da Consorte na cena da morte dela.
>
> - T000263: no T000261 o menu ofereceu caçar um Dragão Vermelho S como caminho do Festival; monstro pesa 0 · esperado: a
>   opção que aponte caminho para o Festival confere a porta **[DEV]**
> - T000267: o Mestre pôs em skip_requested as palavras do jogador do T000266, e o BEAT_SKIPPED deixou passar 60 min de cena
>   íntima; o jogador: não pedi esse corte · esperado: skip_requested só com as palavras do próprio turno **[DEV]**
> - T000268: o BODY_SHOWN avisou o corpo da Mila com a prosa já trazendo a pele, a pinta e o ventre; só faltavam os pelos, que o
>   uniforme não mostra · esperado: o aviso confere a parte exposta ou diz qual traço falta **[DEV]**

Leva 193 (Dev, 2026-11-18, OK do autor no pop-up) · **DON-20261118-06: memória aberta e superada virou opção falsa de menu; e os dois riscos da leva 192.** A M0020 (aberta) dizia o livro original no cofre do Palacete Redbat. A M0021, mais nova e resolvida no T000236, já o punha na gaveta do rei, mas nada ligava as duas, e o menu do T000244–T000245 ofereceu o cofre. Correção: memória aberta com uma resolvida mais nova do mesmo assunto (5+ palavras de 5+ letras em comum; `engine/memory.py#superseded`) sai no recap com a nova embaixo (⚠️), e o turno que resolve a nova avisa da velha (`MEMORY_SUPERSEDED`; `engine/apply_memory.py`). Medido na ordem do tempo: don_asura 4 avisos (M0013 ×2, M0016, M0020), todos memórias velhas de verdade; dante_silbern 0. O par "aberta com aberta" ficou de fora (22 na dante, só pelo nome do PC e pela estação). A conferência da opção de menu contra o F0118 também ficou de fora, porque depende de ler o sentido; a linha do recap cobre o caso. Riscos da 192 (`rules/narration.json#menu_edge.skip_in_row`): o 2º `--edge-skip` seguido avisa (`MENU_EDGE_REPEAT`) e o 3º é recusado (`MENU_EDGE_LOOP`), e um `--edge` no meio zera a conta, como no `theme_skip`. Fio `against_pc: true` cuja revelação é achada no turno avisa para gravar quem atentou (`AGAINST_PC_WHO`), e o recap mostra ⚔️ com quem ou "ainda sem quem". Sandbox (cópia da don_asura): a M0021 sai embaixo da M0020 e a M0017 embaixo da M0016, e o ⚔️ mostra a Consorte (a mesa já a marcou). Testes: `tests/test_persistence.py#ConsequencesPersistTest.test_open_memory_superseded_by_newer_resolved` e `tests/test_narration.py#MenuTagTest.test_edge_skip_loop_and_who` (os dois reprovam no código antigo). Campanha: a M0020 já foi amendada na mesa (T000247); a M0013 e a M0016 seguem abertas, e o recap as mostra ao Mestre. Achado original:

> ### DON-20261118-06 · [DEV] Memória persistente aberta com fato que outro turno já superou entra no recap e vira opção falsa de menu
>
> Mesa `don_asura`, T000245–T000247. A M0020 aberta diz o livro original "no cofre do Palacete Redbat"; desde o T000235 ele está
> na gaveta do sinete do rei (F0118, M0021 resolvida). O menu ofereceu tirá-lo do cofre. **Esperado:** aviso no recap ou no
> `turn add` do menu, ou a memória resolvida mais nova ao lado da aberta.

Leva 192 (Dev, 2026-11-18, OK do autor no pop-up: texto + recusa no uso) · **DON-20261118-05: o rei manteve o "viva" com o porquê cumprido, e o menu ficou sem dente diante de quem mandou o dragão.** O "viva" do rei tem motivo próprio no estado (G2/G3: sem mártir nem guerra de casas), e isso é vontade dele. O erro foi apresentá-lo como o cumprimento do K1416 ("morto não diz quem pagou") e fazer do menu a fronteira dele. O DNA T000098 já pedia "duas opções com dente" e falhou: era etiqueta passiva. Correção: o fio ganha `against_pc` (`true` ou a lista de quem atentou; `thread --against-pc [quem]`). Turno de jogo com menu que toca o fio (`intent.thread`, op no fio, ou quem atentou em cena, decidindo, agindo ou como alvo) declara a opção mais dura com `menu --edge <n>` ou diz por que nenhuma cabe com `--edge-skip "<porquê>"`; sem isso, `MENU_EDGE` (`engine/apply_narrative.py`, `rules/narration.json#menu_edge`). Meta, criação, mundo e combate passam. Texto: `narration.md` §6.4 (a palavra de NPC não trava o PC) e `gm_conduct.md` §3 (limite com porquê caduca quando o porquê se cumpre). A detecção sugerida pelo Mestre ("até…/porque…" cumprido) ficou de fora porque depende de ler o sentido. Replay na don_asura (159 menus de jogo): com as âncoras do fio seriam 61 avisos (o rei está em toda cena da corte), por isso elas não contam; com o fio e a Consorte, 16 em toda a história, 5 depois de o atentado ficar conhecido (T000226–T000237), todos da caçada ou com ela em cena. Sandbox (cópia da don_asura): o menu sem `--edge` com a Consorte como alvo é recusado; com `--edge 2` ou `--edge-skip` passa. Teste: `tests/test_narration.py#MenuTagTest.test_menu_edge_in_thread_against_pc` (reprova sem a recusa). Campanha: a mesa já resolveu o T000235 (o conselho e a execução pela mão do herdeiro estão agendados); falta marcar o fio, e isso vai no OOC. Achado original:

> ### DON-20261118-05 · [Design] [DEV] O rei mantém "viva" depois de cumprido o porquê, e o menu fica sem dente diante de quem tentou matar o PC
>
> Mesa `don_asura`, T000235. O rei diz "tenho uma linha só: viva" pelo K1416, já cumprido; o menu traz só exílio e esperar na
> cela, contra DNA T000098/T000100. **[DEV] sugestão:** aviso de intenção de NPC com condição cumprida; aviso de menu sem dente
> no fio de atentado.

Leva 191 (Dev, 2026-11-18) · **DON-20261118-04: o SAGE_ADDRESS acusava título de terceiro citado.** Na don_asura T000231 o Sábio leu uma linha do livro de contas («por ordem de Sua Alteza a Consorte») e levou o aviso de tratamento ao dono. Correção só de dado: o `address_words` (`origins.json`) ignora a palavra depois de «Sua» e antes de um nome próprio, com ou sem artigo («Alteza a Consorte», «o mestre Dorn»); o vocativo segue acusado. Medido nas falas 🧠 da don e da dante: os 9 avisos certos (T000095–T000110) ficam, só o T000231 sai. Teste: `test_dadiva_viva.SageStageTest.test_long_speech_and_early_address_warn` (reprova no dado antigo).

> ### DON-20261118-04 · [DEV] SAGE_ADDRESS acusa título de terceiro citado pelo Sábio
>
> Mesa `don_asura`, T000231 (revisão 225). O Sábio cita uma linha de livro de contas, "por ordem de Sua Alteza a Consorte", e o
> `apply` avisa SAGE_ADDRESS. **Proposta:** ignorar «Alteza» precedido de «Sua» ou seguido do nome ou título de outra entidade.

Leva 190 (Dev, 2026-11-18, pedido do autor) · **DON-20261118-03: a linha 💧 com dois feitiços no turno.** Na don_asura T000229 dois casts de 40 do Don saíram 5710→5670 os dois, a recusa pediu «💧 mana 5710 → 5670» e a ficha ficou em 5630 (o certo). Causa: o `plan_cast` partia sempre da ficha de antes do turno. Correção: o `cast_on_turn` passa ao `plan_cast` a mana dos feitiços já anexados ao turno por quem lança (`spent`; `engine/magic.py`), e o antes e o depois saem em cadeia, com a falta de mana do segundo recusada na hora; a linha cobrada é o antes do primeiro menos a soma dos custos (`engine/apply_narrative.py`). Teste: `tests/test_consequence_lines.py#test_two_casts_chain_the_mana` (reprova no código antigo). Campanha: o T000229 fica (a ficha está certa; só a linha que o jogador leu saiu 5670). Achado original:

> ### DON-20261118-03 · [DEV] A linha 💧 cobrada soma só um feitiço quando o turno tem dois
>
> Mesa `don_asura`, T000229 (revisão 223). Dois `cast` do Don, de 40 cada (Corpo Duplicado e Movimento Espacial). O `apply`
> pediu `💧 mana 5710 → 5670`; a ficha foi gravada em 5630. **Proposta:** a linha cobrada (e a do `cast`, quando já há outro
> feitiço no turno) usa a soma dos custos do turno.

Leva 189 (Dev, 2026-11-18, OK do autor no pop-up, depois de conferir o anime) · **DON-20261118-02 e o pedido do autor: o Grande Sábio sem gancho e fora do anime.** Medido na don_asura T000001–T000228: só 11 turnos tiveram gancho no 🧠; ele falava em ~70% dos turnos de jogo pela mão do Mestre, e 43 das 94 falas eram «sem mentira / batimento» (2 eram Resposta:). Causas: (1) o gancho `novo` nunca disparou (27 NPCs em cena, 0 ganchos): o apply do turno em que a pessoa entra já a grava como testemunhada no K do Sábio; (2) o exame do dono (teste de INT/CON, oráculo de fio) não chamava o Sábio: no T000226–T000227 o Don leu os livros de carga pelo INT 32 e o Sábio não falou; (3) o `pista` dependia do nome dele no caminho; (4) a leitura de mentira de rotina, que a própria atuação proibia, não era conferida. Conferido nas transcrições do anime (E1, E4, E9, E14, E27, E36; `origins.json#patron.gift.voice.cues_source`): ele fala quando o dono pergunta ou se pergunta, quando manda, e sem pedido só no que muda; não analisa cada um que chega, não mede mentira e não deduz culpado (o dono deduz; a solução sem pedido é do Raphael, E36). Correção (`engine/grimoire.py`, `engine/apply_narrative.py`, `engine/cli.py`, `rules/origins.json#patron.gift.voice`): `novo` conta o que ele sabia antes do turno anterior e só para mana fora do comum (`novo_from_mana`); ganchos novos `mana` (morte, mana ou rank de quem está em cena, E14) e `emocao` (quem passou a temer ou não suportar o dono, uma vez por linha, E27); o exame do PC (`voice.analysis.skills`/`attributes`, ou oráculo `--thread`) pede a linha 🧠 (`SAGE_ANALYSIS`), e o `check` e o `oracle` já avisam na hora; o sem mentira de rotina sem o jogador perguntar é recusado (`SAGE_NO_LIE`; a leitura de mentira fica só quando há mentira, decisão do autor). O dado continua do dono; falha sai como o limite e outro caminho (E1 04:27–04:38), sem rolar de novo: a parte (b) do achado (repetir até conseguir) ficaria contra o AGENTS.md §13.2. Atuação do estágio Grande Sábio (`iniciativa`, `resumo`, `fala`) reescrita pelo anime, com as subfunções do traço que o Mestre listou (Pensamento Acelerado na luta, Processamento Paralelo no exame grande). Raphael revisto pelo E36 (pedido do autor): abre curto e emenda, diz quando a resposta não existe, explica sem pedido o que mudou, dá o caminho político com o motivo, pergunta se o dono está pronto antes da jogada, a análise grande sai quando termina; ler o pensamento palavra por palavra fica marcado como adaptação da mesa (o anime não mostra; a ficha do Don o promete no Raphael, decisão antiga do autor, sem mudança). Medido no histórico com as regras novas: `SAGE_ANALYSIS` 2 turnos (T000227 e o T000229 ainda proposto), `SAGE_NO_LIE` 19. Sandbox (cópia da don_asura com o T000229 proposto): sem a linha 🧠 o apply recusa, com ela passa, com «sem mentira» recusa; o `check` de percepção do Don traz a linha 🧠; o 🧠 de agora lista `emocao` da Marta. Testes: `tests/test_dadiva_viva.py#SageCanonTest` (5 reprovam no código antigo). Achado original:

> ### DON-20261118-02 · [DEV] O Grande Sábio não entra nos testes de cálculo e investigação do dono, e não tenta de novo
>
> Mesa `don_asura`, T000226 e T000227. O Don leu os livros de carga com `check --skill investigacao` (INT 32) e achou o R2
> do fio do dragão; o 🧠 listou só `tecnica` (o Mestre calou com `sage_quiet`) e no T000227 não houve gatilho. **Micro:** os
> gatilhos não cobrem o teste de INT/CON do dono. **Macro:** falta a persistência (o Sábio falha, tenta de novo e segue em
> paralelo). **Proposta:** (a) gatilho `calculo` no teste de INT/CON do dono; (b) `retry` do teste falho com custo em tempo.

Leva 188 (Dev, 2026-11-18) · **DON-20261118-01: a linha 🤝 aceitou nível inventado.** Na don_asura T000226 o vínculo do Anselm subiu de 1 para 2 e a narração trouxe «🤝 Anselm: afinidade → próximo» (o 2 é `confiança`). Causa: o `check_consequence_lines` só procurava o 🤝 com o primeiro nome. Correção (`engine/apply_narrative.py`): `bond_changes` devolve o nome e os dois níveis de `rules/social.json#bond_levels`, e a linha precisa dos três; a recusa traz a linha certa. Medido em todas as mesas: 26 linhas 🤝 com seta, 2 fora dos níveis (T000226 e T000126, «amistosa → devotada»), nenhuma linha certa recusada. Teste: `tests/test_consequence_lines.py#test_bond_change_needs_the_line_with_the_level_names` (reprova no código antigo). Campanha: o `narrative` do T000226 fica (saída, não fonte); o vínculo gravado (2) está certo. Achado original:

> ### DON-20261118-01 · [DEV] A linha 🤝 aceita nome de nível errado
>
> Mesa `don_asura`, T000226 (revisão 220). O turno subiu o vínculo do bispo Anselm de 1 para 2, e a narração trazia
> `🤝 Anselm: afinidade → próximo`. O nível 2 é `confiança` (`bond_levels` nas regras do universo). O `apply` cobra que a
> linha 🤝 exista (CONSEQUENCE_LINE), mas não conferiu o nome do nível de destino, e o turno foi gravado com o rótulo
> inventado. **Proposta:** a conferência compara os dois nomes com `bond_levels[de]` e `bond_levels[para]` e recusa quando
> algum não bate, mostrando a linha certa.

Leva 187 (Dev, 2026-11-18, OK do autor nos dois pontos) · **DON-20261117-03: o agendado com o PC saiu fora de cena.** Na don_asura T000217 o SCH0034 (o juramento do Erik no conselho, `at: manhã`, com o Don em `event.actors`) virou o E000358 `offscreen` às 06:20. O horário estava certo (a `manhã` do calendário começa às 6). A causa foi o lugar: o `_fire_scheduled` só via o PC no lugar com o local exato (o Don na `loc_ala_herdeiro`, o evento no `loc_palacio_de_prata`, que a contém), e nada olhava o PC como ator. Correção (`engine/world.py`): o PC dentro do local do evento, abaixo da povoação ou da terra aberta (`_inside`, `OPEN_KINDS`), está no lugar, e o agendado vira lembrete; o PC em `event.actors` nunca sai fora de cena: longe fica `due` e, o dia virando ou pulando sem a cena, não aconteceu (`missed`, sem evento). Docs: `docs/state_format.md` (agendado) e `gm/time_and_world.md`. Teste: `tests/test_world_tick.py#test_pc_inside_the_place_and_pc_as_actor_wait_for_the_pc` (reprova no código antigo). Nenhuma mesa tinha agendado em aberto com o PC como ator. Campanha: o E000358 fica (ledger imutável), e o Mestre narra o juramento quando o Don chegar ao conselho. Achado original:

> ### DON-20261117-03 · [DEV] O tick da virada do dia disparou na alvorada o agendado da manhã que espera o PC
>
> 2026-11-17 · `don_asura`, T000217 · **o que aconteceu:** o turno que cortou para a alvorada do dia 14 rodou o tick, e o
> SCH0034 (`--agenda`, `at: manhã`: "no conselho da manhã, diante das casas, o Erik jura ser o cavaleiro do primo") virou o
> E000358 `offscreen`, antes da manhã e sem o Don, que é parte do juramento. O SCH0035 (a Edda com o linho, manhã) também
> saiu na alvorada. **O que se esperava:** o agendado do dia espera o período do `at`; o de agenda com o PC espera o PC
> chegar (vira cena, não evento de fora). **Suspeitos:** o tick do `apply` que muda o dia (agendados do dia novo sem olhar
> `at` nem `agenda`). **Campanha:** o fato do E000358 está certo, só adiantado; o Mestre narra o juramento quando o Don
> chegar ao conselho, sem retcon.

Leva 186 (Dev, 2026-11-17, decisão do autor no pop-up) · **DON-20261117-02: a fala de NPC inventou fato do mundo.** Na don_asura T000213 a Vivienne pediu para não dormir no quarto das criadas porque «lá a porta não tranca», o que é falso no palácio da coroa mais rica; o medo dela (o escândalo) saiu de uma intenção da Cassandra que ela não sabe (K1278 gravado no próprio turno). Causa: a linha 💗 manda a NPC sem guarda «agir primeiro» e não diz de onde vem o pretexto. Correção no ponto de uso: a linha 💗 (`engine/memory.py#npc_lines`) diz agora «o pretexto e o medo saem do que existe (o lugar, a ficha, o que ela sabe), sem fato novo»; `agents/narrator.md` estende o «fato novo» à fala de NPC. Detector de fato físico na fala ficou de fora (sem padrão confiável). Teste: `tests/test_npc_interest.py#test_the_card_says_what_the_desire_does_not_only_the_label` (reprova sem a linha). Campanha já corrigida no T000214. Achado original:

> ### DON-20261117-02 · [DEV] Fala de NPC inventou fato do mundo que contradiz a escala do lugar
>
> 2026-11-17 · `don_asura`, T000213 · **o que aconteceu:** a Vivienne fechou a fala com "lá a porta não tranca" (o quarto das
> criadas da Ala do Herdeiro). Nada no estado diz isso, e no palácio da coroa mais rica do mundo é falso; o jogador cobrou
> (T000214). A mesma fala apoiou um medo dela (morrer na ala como escândalo) deduzido de uma intenção da Cassandra que a
> Vivienne não sabe; o jogador o achou forçado. **O que se esperava:** fala de NPC afirma só fato gravado ou o que o NPC
> sabe; o resto é opinião dita como opinião, coerente com a riqueza e a lei do lugar. **Suspeitos:** o 💗 "age primeiro"
> empurra a NPC a criar um gancho de cama; nenhuma checagem lê fato físico novo na fala (`apply_narrative`), como o
> `NAME_UNREGISTERED` faz com nomes. **Campanha:** fato corrigido no T000214 (as portas da ala trancam).

Leva 185 (Dev, 2026-11-17, decisões do autor no pop-up) · **O pente fino com trava (DA-20261117-04).** A leva 184 só listava (o 🔎 era etiqueta passiva), e o autor cobrou: «como eu vou saber que o Mestre vai revisar tudo… se não o mundo para de rodar». Decidido com ele: recusa até revisar, com «fica» e o porquê; entra todo NPC com ficha e cena, mais o relógio tocado; trava na retomada e na virada de dia. `memory.world_due` substitui o `_stale_minds` e o `world_rot` da 184. Conta desde o carimbo `review` (`{day, turn, why}`), que o apply grava no turno `world.revisao` em todo `agent_state/npc_*` e `powers[…].clock` que ele toca; o «fica» é o `review.why`. A ordem é a do turno, não o dia (a notícia do mesmo dia da revisão se perdia). Sem carimbo, contam o `world.revisao` de antes (T000199, T000205–T000207 à mão) e a criação (sem isso, a campanha nova travava no 1º turno nos relógios que acabou de criar; a suíte pegou), e depois o início da sessão. `memory.world_review_gate` + `turn new`: o turno de jogo recusa (`WORLD_REVIEW_DUE`, com a lista e o como) na retomada (nenhum turno de jogo depois do cursor) e na virada de dia (hoje passou do último `world.revisao`). Passam meta, creation, world, o turno já proposto, o combate ativo e a cena íntima aberta, para o Mestre nunca ficar preso. Medido nas cópias ao vivo: a don tem 2 relógios pendentes e não trava agora; a dante trava no próximo turno de jogo com 36 itens (17 sem objetivo, 15 com notícia grande, 5 sem aresta, incluindo Magda e Liesel, e 1 relógio), que é o custo da primeira vez. O «fica» honesto não se garante: o Designer mede a proporção de «fica» nas revisões.

Leva 184, parte 3 (Dev, 2026-11-17, pedido do autor; o lugar é decisão do Dev) · **DA-20261117-04: o pente fino do mundo inteiro.** O autor pediu a revisão periódica de tudo, não só da cena, e sugeriu o `/fechar`. Decisão do Dev: a lista é o `session review`, o mesmo comando do 🧵, do 🌍 e do `/sair`, e a cobrança vem no **recap da retomada** (🔎 com a contagem e «revisão num turno world.revisao antes da primeira cena»). Rodar no `/fechar` custaria tempo justo quando o autor quer sair, e a lista sai do estado, então não precisa ser guardada. `engine/memory.py#world_rot` olha todo NPC vivo que já decidiu em cena: sem objetivo ativo; `mood` ou `intentions` presos a «amanhã», «esta noite» e parecidos, de uma decisão de outro dia; sem aresta para o PC; `devoted` com vínculo ≤ 1. Linhas iguais se juntam. Medido nas cópias ao vivo: na don, depois da revisão à mão do T000199–T000203, sobram 4 linhas, todas reais (Nora presa a «amanhã» desde o T000191; Mira sem aresta; Gerd e Greta sem objetivo). Na dante, 2 linhas: 17 NPCs sem objetivo e Magda, Liesel, Bram, Dorn e Klara sem aresta para o Dante. A regra pedida para o PC chamado pelo título ficou numa linha em `npc_conduct.md` §1: na ficha o PC vai pelo nome, e o título fica na fala. **Fica com o GM** (lê, não se mede por campo): a premissa vencida do `on_complete` e do gancho, desejo e fetiche, a bolsa do PC contra a vida dele, a teia da casa (arestas entre as NPCs) e o que o Mestre fez contra a ficha (autoridade calada, fala que atravessou a vez, medo repetido: DA-01 e 02). Isso vai no turno `world.revisao`, e mudança de desejo, fetiche ou vínculo passa antes pelo jogador. O PC pelo título não virou detector: o título que o NPC usa não está em campo nenhum, e um detector só pegaria a palavra «príncipe» desta mesa.

Leva 184, parte 2 (Dev, 2026-11-17) · **DA-20261117-03: o `session review` lista o mundo velho.** No T000199 da don_asura o autor pediu a revisão do mundo: no dia 13 o rei, o Gustav e o bispo pensavam o do dia 1, e o relógio da Redbat apostava num escândalo que já não cabia. O engine revia vínculo, fama e gancho, mas nada de reflexão, plano ou relógio, e a S0003 tem 50 turnos sem `/sair` (as reflexões só vinham no fim da sessão). `engine/memory.py#_stale_minds` acrescenta ao review, no mesmo molde dos 🧵 ganchos, a seção 🌍 com: quem teve cena e soube de evento ≥7 da sessão sem reflexão dela (por `day` ou `session`); o plano com todo passo `done`; e o relógio de poder que o turno mudou ou decidiu (`state_changes`, `events` e `npc_decisions`, nunca o cabeçalho, que cita todo poder). Quem soube das mesmas notícias sai numa linha. A cadência já existia: o ⏳ da sessão longa manda rodar o review a cada 10 turnos depois do teto, e o `/sair` também. Medido nas cópias das mesas ao vivo: na don, depois da revisão à mão do T000199, sobram 7 NPCs em 5 linhas e o relógio da Redbat; o rei e o Gustav, revisados, já não aparecem. Na dante S0007 sai 1 linha com 15 NPCs e os mesmos 3 eventos. O que não se mecaniza fica com o GM: se a premissa do `on_complete` caiu e a notícia pública que um NPC da corte não tem. A parte de engine do achado (o `clock` fantasma) é o `FACTION_CLOCK_KEY` desta mesma leva.

Leva 184 (Designer e Dev, 2026-11-17, pedido do autor) · **DA-20261117-02: a provocação de NPC para na vez do PC; o temor do NPC não é trava.** (1) No T000197 da don_asura o Gustav ameaça o herdeiro na porta («Cuidado para não perdê-lo») e a prosa segue seis beats (guardas, porta, chave, bispo, a tarde, o Erik): o menu ofereceu ir atrás dele, mas o momento já tinha passado. A regra de parar só nomeava «confrontos» (`narration.md` §1) e o Mestre não leu a ameaça como um. Agora ameaça, insulto ou provocação de NPC ao PC é limiar: quem falou não sai e a cena não pula antes da resposta. O `agents/narrator.md` repetia a §1 e virou ponteiro (−134 B no caminho quente). (2) O «sangue ou castigo = presente à Redbat» medido em T000086–T000198: três falas (a rainha no T000086 e o rei nos T000098 e T000198), cada uma com causa e em resposta a uma intenção declarada do Don. A soma, mais o `on_complete` do relógio («um escândalo… tira o herdeiro»), virou trava. O lado de campanha o próprio Mestre já resolveu no T000199–T000200 (o relógio da Redbat muda de método). A regra geral: `narration.md` §7 põe o conselho de moderação «na boca de NPC cena após cena» na mesma proibição, e `gm_conduct.md` §3 («Causa, não drama») diz que a reação pesa a provocação de antes e quem a viu, e que o temor do NPC é dele e pode errar. O relógio já não enchia pelo revide (calendário ou `check` de iniciativa, §3), então não houve mudança de engine para isso. (3) De passagem: o T000199 gravou `clock.filled` na ficha da facção, e o `set` criou um relógio que o tick nunca lê; o Mestre corrigiu no T000200. Agora o `validate` recusa `clock` em `entities/factions/*` (`FACTION_CLOCK_KEY`, com o caminho certo), e o teste reprova no código antigo. Saldo: +124 B nas regras, dentro da folga que a leva 183 deixou para regra nova.

DON-20261117-01 (Dev, 2026-11-17, fechado sem código por decisão do autor) · **A fome do King Dragon não nasceu no T000180.** O caderno da mesa (`campaigns/don_asura/gm/festival.json#pecas`) pedia a devoração de «alguém ou algo do rank dele ou acima (um chefe, como um King Dragon)», mas o King Dragon é S de guilda (`rank rei`, `ranks.json#scale_resolution.guild_rank_to_rank`) e o Don é deus: a régua excluía o próprio exemplo. E a devoração não deixou marca para o engine (o King Dragon é criatura do cânone, sem ficha; o sopro entrou como herança sem `source`). A mesa aplicou o retcon pelo exemplo (T000212: a fome e a Gula). Sem trava: o Don é o único Predador do projeto e já tem a peça, e a Beelzebuth já espera a impiedade com `PIECE_BEFORE_SOULS` (leva 181). O caderno passa a dizer que a fome já nasceu (commit de campanha `fb163fe2`). Se outra campanha tiver um Predador, a trava fica para essa hora: a devoração gravada com `source predacao:<alvo>` e a régua «chefe» (monster.boss, --chefe ou nomeado), não o rank.

Leva 183 (Dev, 2026-11-17, pedido e decisões do autor) · **Sem saída pronta para o Mestre na cena íntima.** O autor viu os modelos travarem antes do sexo e empurrarem a cena para o `/externa` dizendo que é limite; antes do roteiro, iam até o fim. Causa: o projeto entregava ao Mestre três portas com nome e caminho: o roteiro `gm/limite_do_modelo.md` (com a linha `limite_no_ooc` do perfil em todo recap), o `/externa` no menu e o limiar do ato (`at_threshold` + `act_cut`), que o próprio Mestre marcava e cortava. Replay nas duas mesas: don_asura T000191 (o jogador seguia o ato; o Mestre gravou `act_cut` e pulou 70 min, legal pela regra porque o T000190 tinha `at_threshold`) e T000171 (menu: corte, corte e «outro modelo (/externa)»); os 13 pulos com `skip_requested` e o T000172 (o jogador escolheu o corte no menu) seguem iguais. Feito: o roteiro sai (AGENTS §13, `architecture.md`, índice, mensagens do engine); o perfil troca `limite_no_ooc` por `cena_ate_o_fim`; `MENU_EXTERNAL` recusa o menu que oferece o `/externa` ou outro modelo (comando do jogador); saem `at_threshold`, `act_cut`, `ACT_CUT_EARLY`/`TWICE` e o `act_cut_rule`: a cena roda em beats até o fim e só pula com as palavras do jogador (`skip_requested`, também a opção de corte que ele escolhe; o autor quer o corte ainda no menu). Comparado com manter o limiar e exigir a palavra do jogador no corte: os mesmos casos pegos, com dois campos e um texto a mais. Testes: `test_menu_never_offers_another_model` e `test_the_cut_is_the_players` (reprovam no engine antigo); suíte 1062 OK; as duas mesas validam. A folga do roteiro (2,3 KB) fica no RULE_TOTAL para regra nova.

DA-20261117-01 (Designer, 2026-11-17, fechado sem regra pelo autor) · **O rei calado diante da farpa do Gustav (don_asura T000197) foi turno composto que passou da parada.** Medido nas 4 mesas (don, dante, klein e o Grokbot, 988 turnos): 4 ofensas de NPC diante de quem manda, 3 com a reação decidida (don T000017; Grokbot T000019, e o T000001 no T000004); ofensa do PC, reação em todas. A única falha é o T000197: o jogador pediu só para esperar, e o turno composto «até a audiência» jogou a audiência inteira (7 decisões de NPC, o maior composto das mesas), contra o `gm_conduct.md` §7 (para em decisão real; primeiro o que ninguém presente interrompe). A regra «ofensa de NPC ante quem manda pede decisão dele» foi recusada: «quem manda» é vago, empurra autoridade a reagir a toda farpa e trata o sintoma. Se repetir: a cena marcada como parada do §7. Na mesa, o rei sabe da fala; reagir depois é do Mestre da don.

Leva 182 (Dev, 2026-11-16, pedido do autor) · **Combate com corpo, sem rótulo de vilão.** O autor achou o combate «muito bonzinho»: sem o golpe, a reação e o estado. Duas regras empurravam o Mestre a cortar: «sem espetáculo» em `content.md` §1.4 e «Fauna e capanga: um parágrafo» em `narration.md` §1-A, com o PC 2+ ranks acima de quase todos. Agora o golpe que acerta, em toda luta, tem corpo (onde pegou, o que quebrou), reação e depois (a decupagem do §3); `content.md` §1.4 fica «com detalhe concreto e sem sermão»; `gm/narration_review.md` §7, «o golpe com corpo». O autor não quer rótulo de vilão (a mesa é simulação: o castelo do Don tem serviçal com dívida infinita), e o «PC vilão» do §1.5 virou «PC». No teto do `RULE_BUDGET` (total +3). Commit `801f8dfe`.

Leva 181 (Dev, 2026-11-15, pedido e decisões do autor) · **A impiedade nasce quando as almas fecham.** O autor perguntou como o Don ganha o Impiedoso: a anotação da mesa dizia só «na matança sem hesitar que dá as almas», sem critério, e o engine não conferia nada (o mesmo furo da fome, DEV-20261115-06). Na obra, o Rimuru o ganha no meio da colheita de Falmuth. `rules/combat.json#outside_powers.festival.souls_pieces` (pieces: impiedade): a peça entra só no turno em que as almas do portador chegam ao total do Festival pelas mortes do turno, com ele em actors; a colheita só dos nomeados não conta; fora disso `PIECE_BEFORE_SOULS` (`engine/festival.py#_souls_piece`). A anotação `campaigns/don_asura/gm/festival.json#pecas` diz o caminho. Teste: `test_mercy_piece_only_when_the_souls_close` (reprova no antigo). Commit `446a0f0c`.

Leva 180 (Dev, 2026-11-15, decisões do autor no pop-up) · **O travel corre no deslocamento da ficha; só gente pesa nas almas; a fome nasce no Don** (DEV-20261115-04, 05 e 06, don_asura T000176–T000182). (04) O `travel` dava ao Don (AGI 34, 50×) ~4,5 dias pelo dial onde a ficha dá ~2 h: `rules/travel.json#pc_speed` (de 3× em diante, AGI 21+, o «corre mais que cavalo» do SM §6) faz o relógio do PC o menor entre o dial e a corrida (a rota em dias do mundo vira km a 30 por dia; 7 m/s × o multiplicador, até 10 h por dia; o grupo no passo do mais lento); `engine/rules.py#speed_mult` sai do `speed`. (05) Monstro (ficha com bloco `monster`) pesa 0 nas almas, como na obra (`combat.json#outside_powers.souls`, `engine/festival.py#_souls`): o King Dragon segue 0, e uma pessoa de rank santo já pesa 10.000. (06) A fome (o Faminto do Orc Lord, que MT não tem) nasce no próprio Don, como a impiedade, no turno em que o Predador devora inteiro alguém ou algo do rank dele ou acima; o Beelzebuth segue pedindo Gula + impiedade (`campaigns/don_asura/gm/festival.json#pecas`, commit de campanha à parte). Testes: `test_travel_runs_at_the_sheet_speed`, `test_monster_weighs_nothing` (reprovam no antigo). Commit `2024cc29`.

Leva 179 (Dev, 2026-11-15, pedido do autor) · **O limite do modelo se diz onde trava, não na porta da cena.** O autor viu o Mestre fugir do sensual pelo limite do modelo (don_asura T000161, a Ingrid; no 14/11 o mesmo Mestre narrou T000123–T000130). O roteiro abria com «Antes de escrever: diga que não consegue… e não grave nada» e proibia o `at_threshold` para o limite: a saída honesta virou a barata, e o antes do limiar (que a content.md manda narrar) saía junto. `gm/limite_do_modelo.md`: narre até onde consegue; travou no limiar, o beat fecha com `at_threshold` e o jogador escolhe o depois, outra ação ou o `/externa`; sem prosa, nada gravado. A linha `limite_no_ooc` do `agents/author_profile.json` (no recap) diz o mesmo. Dentro do RULE_BUDGET. Fica para depois, se o autor quiser: recusa no ponto de uso para o `social.intimacy` que fecha antes do limiar sem pedido do jogador.

Leva 178 (Dev, 2026-11-15) · **O retrato antes do nome conta no PORTRAIT_FIRST_LOOK** (DEV-20261115-03, don_asura T000158). O achado culpava a idade por extenso, mas «cinquenta e seis anos» já passava (o detector lê a palavra «anos»); a recusa veio da janela, que começava no nome: a prosa descreveu o Gerd antes de nomeá-lo («— Gerd» só no diálogo), e o turno passou quando o nome subiu para o parágrafo da idade. `engine/apply_narrative.py#check_first_look`: a janela vai de 900 caracteres antes a 900 depois da primeira menção, e a recusa diz onde ela fica. Teste: `tests/test_narration.py#test_height_on_the_sheet_and_age_and_height_on_the_first_look` (retrato com idade por extenso antes do nome; reprova na janela antiga).

Leva 177 (Dev, 2026-11-15) · **O 🌑 lê o sentido literal** (DEV-20261115-02, don_asura T000154: a Ingrid «não esconde a fome» e o Veldora «faminto de conversa» saíam como portadores de pobreza e fome). `rules/narration.json#clean_world.themes`: a pobreza casa só a fome de pão («passa fome», «morre de fome», «crianças com fome», «faminto» sem «de»); o macro: a violência casava `morta` dentro de `elite_mortal` (quase todo NPC da don e da dante era portador) e o sangue da linhagem, da cor do cabelo e o «sem sangue»; o «criada … cama» do desejo com preço atravessava o «;» (a Ala do Herdeiro). Medido nas duas mesas: portadores na don: pobreza 3 → 0, violência 17 → 6, desejo com preço 6 → 4; na dante, violência 14 → 11 e a Greta («passe fome») fica. Teste: `tests/test_world_tick.py#test_theme_pattern_takes_the_literal_sense_not_the_figurative` (8 casos reprovam na regra antiga). Fica: «a mata» (floresta) e «o sangue dele» (linhagem) ainda casam violência.

Leva 176 (Dev, 2026-11-15) · **Achados do T000151 da don_asura** (DEV-20261115-01). (1) **Nome trocado entre iguais não é Genealogia:** o Tempest do Don e do Veldora caía no `GENEALOGY_MISMATCH` com `source: nome:npc_veldora`; a regra (`rules/combat.json#outside_powers.names`) e a recusa agora dizem o caminho: traço com `source: protecao:<quem dá o nome>`, sem árvore, custo nem aceite (o que o Mestre já tinha gravado). Teste `test_genealogia#test_name_shared_between_equals_is_not_the_tree`. (2) **`NPC_TIE_UNRECORDED` falso:** o apelido casava palavra por palavra, e «o Bispo de Ars» fazia todo «Ars» citar o bispo (13 avisos na don_asura, todos falsos); «o criado do Gustav» dava a palavra Gustav a dois donos e calava quem cita o Gustav. O apelido casa inteiro, sem o artigo (`engine/world.py#unrecorded_ties`); medido nas duas mesas: 13 → 0 na don, 0 → 0 na dante; cortar só a preposição abria «Velho» de «o Lobo Velho» contra o Portão Velho. Teste `test_dadiva_viva#test_alias_ties_whole_not_by_its_words`. Os dois reprovam no engine antigo. (3) **DNA contra o `SAGE_BODY`:** fechado na mesa com o OK do autor (pop-up): `memory/narration_dna.md` da don_asura sem o hexágono no ombro, a seção vira «O Grande Sábio», a Voz do Mundo como canal separado, e o trecho-exemplo do T000006 saiu. (4) `NAME_UNREGISTERED` «Hald»: aviso certo, fechado sem código (o Mestre cria o lugar).

Leva 175 (Dev, 2026-11-14) · **O selado que vê pelo portador não é presença fora da cena** (DEV-20261114-04, don_asura T000145: com `shares_senses_with` ligado, o Veldora em `witnesses` dos eventos do Don disparava EVENT_OUTSIDE_SCENE em cada um, por não estar em `scene.present`). `engine/apply_npc.py#_check_event_scene` não conta quem tem o portador no evento (`_senses_host`, usado também no `SEALED_ACTS`). Teste: `test_heritage.SealedBeingTest#test_sealed_watches_through_open_host_senses` (reprova no engine antigo). Na mesa: o cartão do Festival no `gm/index.json` da don_asura foi de 882 para 675 caracteres (TABLE_CARD); o que saiu (cada grupo uma forma acima, a ressurreição) está em `gm/festival.json`.

Leva 174 (Dev, 2026-11-14) · **O selado assiste pelos sentidos do portador** (DEV-20261114-03, don_asura T000141: o Don manda o Veldora assistir de dentro, como o Veldora que vê o mundo pelo Rimuru, e o `SEALED_ACTS` o tirava de `witnesses`; o Mestre gravava cada cena como `know --source told`). A condição `selado` aceita `shares_senses_with: <portador>` (op set `conditions[id=selado].shares_senses_with`, por ordem do portador; fechar: op remove do campo): o selado entra em `witnesses` dos eventos em que o portador está, e só ali; em `actors` ou em evento sem o portador segue `SEALED_ACTS` (`engine/apply_sheet.py#_check_sealed`, `rules/combat.json#conditions.selado`). Teste `test_heritage.SealedBeingTest#test_sealed_watches_through_open_host_senses` (reprova no engine antigo). 1056 testes.

Leva 173 (Dev, 2026-11-14) · **O achado do Sábio espera a próxima fala dele** (DEV-20261114-02): o cue achado só olhava o turno anterior, e o Veldora deduzido no T000132 sumiu do 🧠 com os turnos do Dev (T000133–T000136) no meio; no T000137 e no T000138 o Mestre não viu a fala e o jogador cobrou. `engine/grimoire.py#sage_cues`: a janela é o que a análise achou no dono desde a última aparição do patrono (`agent_state/<patrono>.json#last_appearance_turn`) e ele ainda não disse (`sage_told.achado`); o achado do sono agora volta ao acordar (fecha o limite da leva 172). Limite anotado: o assistente que volta a agir num turno de sono depois do achado o tira da janela. Testes `test_dadiva_viva` e `test_sono_assistente`. 1055 testes.

Leva 172 (Dev, 2026-11-14) · **O 🧠 não fala com o dono que dorme** (DEV-20261114-01): o cue achado da leva 171 cobrava a fala do Sábio no turno seguinte à análise, e no automático do Festival o dono dorme (`test_sono_assistente` falhava com `SAGE_SILENT`). `engine/grimoire.py#sage_cues`: sem achado com o PC dormindo; ele sabe ao acordar, pelo relato (rules/combat.json#outside_powers.auto_mode). Limite anotado no código: o achado do sono não volta como cue ao acordar. Na mesa, leva 172 também: a Mira (Raça Dragão) e as irmãs do Veldora na don_asura, T000133–T000136. 1051 testes.

Leva 171 (Dev, 2026-11-14, «MEGA DEV») · **Condução da auditoria T000106–T000130, TNS-20261114-01 e 02, MED-01.** O PC anda com a cena dentro do mesmo povoado (`SCENE_MOVED`; T000111 subiu à Ala do Herdeiro e a ficha mudou no T000112), fora dele `PC_LEFT_BEHIND`. `TRAINING_SCENE_UNRECORDED` (`progression.json#training_clock.scene_unrecorded`: resumo com treino e duração sem hora gravada; 3 de 3 acertos nas mesas, o treino do Erik no T000111). `PROSE_TIC` (`narration.json#prose_tics` e `## Muletas` do DNA da mesa: «devagar» saía em 20 das últimas 20 narrações da don e 18 de 20 da dante; variar, não proibir). Menu: o rpg-turn diz «sem desmentir o gravado» (T000130: «sem o pai mandar» contra «por ordem do pai»; filtro de texto não separa, como na leva 168). TNS-01: `TABLE_DUE` (`gm/index.json` `delivers`: o turno que toca o assunto na resolução confere a entrega; T000108 sem o Fator), `evolved` confere `stage`, `drops_limits` e `consumes` declarados no `mechanics.evolves`, o corpo no automático dormindo age sem testemunhar (o saber vem do relato) e em witnesses recusa, `WORLD_VOICE_AS_GIFT` (o anúncio numa linha 🧠 ou com o nome do assistente) e o anúncio do estágio ou do limite que cai sem nome novo; o ensino em cena vai pelo aviso de treino; Manas e o MED-01 o autor fechou (o Codex mediu). TNS-02, decisões do autor no pop-up: o **Veldora**, Dragão Verdadeiro, selado no Estômago do Don pelo Deus Exterior na reencarnação (retcon), o Fator Dragão vem da aura dele, o Festival o liberta e o Don segue o Lorde. Engine: condição `selado` (`combat.json#conditions.selado`, `SEALED_ACTS`), `origins.json#origins.heritage.sealed_being` e `awakening_profiles` (True Dragon, True Demon Lord, True Hero, opt-in, sem a cosmologia). Testes em `test_turn_builder`, `test_training`, `test_narration.ProseTicTest`, `test_lookup.TableDueTest`, `test_festival`, `test_sono_assistente`, `test_dadiva_viva`, `test_heritage.SealedBeingTest` (os 9 reprovam no engine antigo). O 🧠 ganhou o cue `achado` (o que a análise deduziu sobre o próprio dono no turno anterior e ainda não disse; medido: 1 no histórico, o T000019), para o Sábio contar o Veldora sem pedido. Na don_asura, pelo turno de ajuste: o Veldora, o Fator estágio 1 devido no T000108, as horas do Erik e o menu do T000130.

Leva 170 (Dev, 2026-11-14) · **Auditoria do Grande Sábio na don_asura T000106–T000130** (Claude e Codex, revisão cruzada; decisões do autor no chat). O 🎭 só saía com gatilho (1 turno em 21), e o Sábio virou detector de mentira: falas de 3 a 5 frases, motivo dito como fato, «Sem mentira» a cada fala, «senhor», nenhuma Sugestão, o Mestre escolhendo a magia pedida a ele, o Don «não ouve a porta» com a Percepção Mágica. Agora: o `resumo` e o `tratamento` do estágio vão em todo turno na 🧠 Dádiva viva (+364 B; `rules.gift_stage`, `gift_address`); o tratamento chega aos poucos perto da evolução (`mechanics.evolves.near` ou almas na metade do Festival, decisão do autor); gatilho `agenda` (compromisso do PC hoje, importância ≥ 5 → Sugestão:); `GIFT_SUGGESTION_MISSING` (pediu sugestão a ela, a prosa traz a dela; casa só o T000108 no histórico); `SAGE_CLUE_UNFOUND` (pista dita grava o `found`); o nome sozinho não conta como fala no estágio com `rotulo`; `SAGE_MENU` pega «com o Sábio lendo» (T000108, 109, 119); avisos `SAGE_LONG` (5 de 25 linhas do corpus), `SAGE_ADDRESS` e `SAGE_SURPRISE` (só o T000122). Na regra do estágio: dedução como dedução (GS-03), leitura por exceção, e a reação do dono é do jogador (antes mandava o Mestre escrevê-la, §13.6); rótulos `Entendido.` e `Relatório:`. Fechado sem código: a `refusal_words` «espera o marco» (o `SAGE_META` já recusa na fala). Testes: `test_dadiva_viva.SageStageTest` e mais dois (reprovam no engine antigo).

Leva 169 (Dev, 2026-11-14) · **Quadro de fundo que parafraseia o fato portador conta no 🌑** (MESA-20261114-03, don_asura T000122): a prosa citou o F0023 («o nome de uma serviçal da cozinha e uma dívida que ninguém apaga») sem a palavra do pattern («dívida impagável»), e o contador seguiu até 21. Agora zera também quando a prosa repete `fact_echo_words` (4) palavras seguidas, de `fact_echo_letters` (4) letras ou mais, do trecho do fato que o 🌑 mostra (`engine/world.py#theme_fact_echo`, `rules/narration.json#clean_world.note_echo`). Medido em todas as mesas: só o T000122 casa; o fato inteiro ou 5 palavras quaisquer casavam lugar e data (dante «casa da rua dos Tanoeiros», «22 da primavera de K450»; don «Ala do Herdeiro»). Só fato: a ficha de NPC casaria com qualquer retrato. Teste: `test_world_tick#test_background_that_paraphrases_the_carrier_fact_counts` (reprova no código antigo). O contador da don_asura vai pelo OOC (mesa ao vivo).

Leva 168 (Dev, 2026-11-14) · **Erro pendente não esconde o lote** (MESA-20261114-02, don_asura T000120): o `schedule --type politico` entrou no `turn add` porque o `ATTITUDE_STALE` já pendente no turno parava o dry run do apply antes do `validate_campaign`; todo lote dali em diante entrava sem o estado final conferido, e o SCHEMA só caiu quando o Mestre resolveu o pendente, culpando o lote errado. No dry run o apply agora segue até o validate e junta os erros (`engine/apply.py`; o apply de verdade segue parando cedo). Teste: `test_relationships#test_pending_stale_does_not_hide_the_batch_state` (reprova no código antigo). **Menu com fato inventado** (MESA-20261114-01, T000117, vendedor de cristal-isca em Ars): fechado sem código, decisão do autor no pop-up. A regra já está em `policies/narration.md` §6.4 e no `menu_do_estado`; em 1221 opções de todas as mesas o formato «atrás de quem vende…» casa 3 vezes, 2 deste caso (T000108 inventou, T000117 copiou) e 1 falso positivo, e um filtro de texto não separa «ir perguntar se alguém vende» de «atrás de quem vende».

Leva 167 (Dev, 2026-11-14) · **Cena externa e a gangue no palácio**, pedido do autor (a don_asura joga no Claude e a cena
íntima no Grok, que mexe no main sem branch: rodou o tick, criou eventos do mundo, mexeu em NPC de fora e no desejo das NPCs, e
o Mestre daqui, de volta, não sabia de tudo). `session external <c> --with <ids>` abre (`memory/external_scene.json`); enquanto
aberta, o apply recusa `EXTERNAL_SCOPE` (tick e virada de dia, turno `world.`/`time.`/`creation.`, op, decisão, conhecimento e
evento de quem está fora, NPC nova, rumor, fato fora da cena; `time advance` também), o agendado do dia e os contadores do
mundo vivo e do 🌑 param, e o 🔞 sai no `turn new` e no recap. `session return <c>` fecha e lista os turnos e o que cada um
mudou, com o `STATE_EDITED_OUTSIDE`, para revisar e corrigir. O jogador abre pelo comando de mesa `/externa <quem>` (AGENTS §12,
`docs/player_guide.md`, `rules/index.json`) e, de volta, «continuar» fecha: o 🔞 manda rodar o `return` antes do menu. **A gangue** (T000077): o 🌑 pedia ao oráculo «há aqui a gangue…?»,
o «aqui» virou o quarto da Ala do Herdeiro, e o NÃO gravado (F0024) passou a contar como portador do crime em todo 🌑. Agora a
pergunta é da cidade e o fato «→ NÃO» do oráculo não carrega tema (`world.ORACLE_NO`). Testes `test_persistence.ExternalSceneTest`
e dois em `test_world_tick` (reprovam no engine antigo); `docs/state_format.md` (`memory/`), `gm/limite_do_modelo.md`.

Leva 166 (Dev, 2026-11-14) · **DA-20261114-01, parte [Design]: a Vivienne tratada como da casa sem o jogador decidir**
(K0537: «onde ela fica, o Don decide»). Causa: a decisão entregue ao PC só existia como crença no conhecimento dela; nada no
estado a mostrava ao Mestre, e o Erik, a casa e o menu a deram por tomada. Opção B do autor, feita pelo Dev a pedido dele:
`profile.pc_decides` (lista do que o PC ainda não decidiu sobre ela), numa linha ⏳ do `turn new` e do recap com ela em cena,
até `op remove` no turno da decisão; diretriz `decisao_do_pc_em_aberto` no `agents/author_profile.json`; `docs/state_format.md`.
Medido: «o <PC> decide» aparece 1 vez na don_asura (T000099, este) e 1 na dante (T000090, decisão já tomada), então não há
aviso que detecte a entrega pela prosa. Teste `test_turn_builder.BatchGapsTest.test_decision_handed_to_the_pc_shows_while_she_is_in_scene`
(reprova no engine antigo). Na don_asura (ao vivo), o Mestre grava o da Vivienne pelo OOC.

Leva 165 (Dev, 2026-11-14) · **DA-20261114-01, parte [DEV]: o pulo de horas passava por cima de quem quer o PC** (don_asura
T000101: a Vivienne pediu a cama e o turno andou 4h30 até o treino). Causa: a regra geral (`narration.json#skip_request`,
`SKIP_SHORT`) mandava a iniciativa de NPC no meio do pulo virar evento da montagem; só a DNA da don_asura (T000060) dizia o
contrário. Decisão do autor pelo pop-up: pulo de horas é turno composto ou skip e para em quem procura o PC e importa, o íntimo
primeiro, em toda mesa. Feito: o texto do `skip_request` e do `SKIP_SHORT`, a diretriz
`pulo_para_em_quem_procura` no `agents/author_profile.json` e o aviso `SKIP_PAST_DESIRE` (turno de 60+ min com NPC em cena
decidindo com `--motive desejo`, fora da cena íntima; medido: 4 na don_asura, 1 à toa). Teste
`test_turn_builder.GmArcTest.test_hour_skip_past_npc_who_wants_the_pc_warns` (reprova no engine antigo). A parte [Design]
segue aberta.

Leva 162, parte 3 (Dev, 2026-11-14) · **O Grande Sábio do anime, revisto na cópia do playtest do Codex** (o autor: «não chega perto»). O que estava errado: o Don falava com o Sábio em voz alta diante do Erik, porque o `PC_SPEECH_INDIRECT` lia «Grande Sábio,» como vocativo de personagem e obrigava o travessão; e o Sábio ressalvava o que ninguém perguntou, confirmava ordem como contrato e contava minutos. Feito: o nome da dádiva viva sai do vocativo; `SAGE_ALOUD` (com gente em cena, a fala aberta a ela recusa, salvo «em voz alta»; sozinho vale, como o Rimuru no começo); `voice.thought` (pensamento em itálico, resposta na 🧠, também no 🧠 de todo turno); o cartão do Grande Sábio pelo anime (rótulo e conclusão na primeira frase, uma ou duas frases, Sim / Não antes do que é grande, sem ressalva) e `personalidade` por estágio (a Skill que ganha personalidade: lampejos, conversa, pessoa). `ANGLE_QUOTES`: aspas angulares fora da prosa (hábito do Grok; procedência e menu ficam de fora); as do `patron.gift` e dos exemplos saíram. O automático também por conta própria quando o dono fica vulnerável (E35: o Benimaru vê o corpo andar sob o Raphael). Na don_asura, T000107: a voz e a personalidade do Sábio sem aspas e pelo anime. Testes em `test_dadiva_viva` (reprovam no engine antigo).

Leva 162 (Dev, 2026-11-14) · **Ciel/Manas e o modo automático (TNS-20261113-09)**, decisões do autor pelo pop-up. A pesquisa da LN 15 (`dev/pesquisa/ciel-ln15-nomeacao-usos-2026-11-13.md`) entra no cartão do estágio Manas (versão LN 15/16, a WN separada, `nao_achado` sem virar proibição). O autor: a Manas aparece num corpo que ela controla, um clone da Existência Paralela, e controla o corpo do dono; o assistente toma o corpo também no Sábio (E14, o Geld) e no Raphael (E35 19:19–22:01, o dono dormindo). Engine: condição `automatico {source: automatico:<traço>, goal}` (`rules/combat.json#conditions.automatico` e `#outside_powers.auto_mode`): o portador age em actors mesmo dormindo (o ASLEEP_ACTS deixa), a decisão é do assistente e só pelo goal; `AUTO_NO_TRAIT` (a dádiva viva ou `mechanics.auto_mode`), `AUTO_GOAL`. Nomes da obra a pedido do autor: Raphael, o Senhor da Sabedoria; Beelzebuth, o Senhor da Gula; Azathoth, o Deus do Vazio (o cartão acha o estágio por `names`). Na don_asura, T000106 (meta.config): os effects do Grande Sábio, do Predador e do Degenerado e o `evolves.into`; `gm/festival.json` e `gm/index.json` com os nomes e o automático no sono. Testes `AutoModeTest` (2, reprovam no engine antigo) e o do cartão.

Leva 162 (Dev, 2026-11-14) · **Atuação por estágio para o Mestre que não vê o vídeo (TNS-20261113-13):** `rules/origins.json#patron.gift.acting.stages` traz o cartão de Grande Sábio, Rafael e Manas (versão da obra, como fala, o que faz sem pedido, o que não faz, exemplos criados em português, visual e as cenas localizadas com o que se viu; o Manas com o `nao_achado` da pesquisa da LN 15, que não é proibição). O estágio é o `name` do traço da dádiva ou um alias, então a evolução do Festival troca o cartão sozinha; a linha 🎭 sai junto do 🧠, só quando ela fala (nada no caminho de todo turno). O rótulo abre a fala, não toda frase; o Rafael usa menos e mostra o que agora resolve. A ficha vence o cartão: é atuação, não poder. `test_dadiva_viva.test_acting_follows_the_stage` (o mesmo caso com Sábio e Rafael sai diferente; dom sem estágio não ganha o de outro; Manas pelo alias); `docs/state_format.md`.

Leva 164 (Dev, 2026-11-14) · **LE-05 e LE-06 do playtest E (condução da dádiva), a pedido do autor.** LE-06: «peço a Rafael
que indique uma posição e uma forma» virou cúpula e cast antes da escolha (don_asura T000148 na cópia). `GIFT_SUGGESTION_RUN`:
com a dádiva viva, fala que pede sugestão (indique, sugira, proponha, o que acha, qual a melhor) sem mandar executar (lanço,
conjure, pode fazer…) e feitiço do PC no turno recusa; as frases ficam em `origins.json#patron.gift.voice.suggestion`. O nome da
magia dito segue a regra do autor. LE-05: Rafael leu o pensamento de Erik para provar a evolução sem o dono pedir; não há como
detectar pelo estado, então a regra vai onde o Mestre a lê em todo turno: o `voice.how` do 🧠 (sugestão é proposta, forma e plano
são do dono; poder que entra em outra pessoa a dádiva oferece e espera o Sim, salvo ordem permanente nos objetivos) e o
`diferenca` do cartão do Raphael. `GiftSuggestionIsNotAnOrderTest`.

Leva 163 (Dev, 2026-11-14) · **Revisão do playtest P01–P12 do Codex (leva E; relatório, evidências e recusas na tag
`arquivo/playtest-leva-e`).** 45 turnos em três cópias (don_asura ×2, demo_roa), saves reais intactos. **Fechados pelo playtest:**
TNS-08 (P05: série de três peças, interrupção com uma peça, `retomar` cancela duas antes do consumo), TNS-10 e TNS-11 (P01/P02/P07:
consulta sem bênção, sem afirmar o futuro, anúncio ouvido só pelos `heard_by`), TNS-12 (P04/P10: outro Mestre, sem histórico,
retoma 12/15 e conclui) e SIM-03 (o próprio playtest). **Corrigidos:** LE-01 (`PC_SPEECH_INDIRECT`: nome depois de preposição é
complemento, não vocativo — «o baú de Erik, alinhando», «avanço até Erik, seguro-o»; `_vocative` em `apply_narrative.py`), LE-02
(`turn new --json` traz `briefing`, o texto inteiro: o 🌱, o 🫂 e o 🧠 só existiam na saída humana), LE-03 (`world_voice.of`: a Voz
anuncia a fase do Festival do portador que dorme fora de actors; antes era `WORLD_VOICE_NONE` com o assistente e `ASLEEP_ACTS` com
o portador) e LE-04 (decisão do autor pelo pop-up: a dádiva viva é habilidade, fora do `BOND_STALE`, do aviso de revisão no 🫂 e de
`NPC_STATIC`/`NPC_MEMORY_IGNORED`; `rules/social.json#bond_review`). As revisões de atitude herdadas do LE-04 ficam: é a regra, e o
🫂 que as mostrava faltava no `--json` (LE-02). LE-07 (falhas de execução do piloto) fechou como método do próximo, no MED-01.
Testes: `test_declared_pc_speech_is_direct_speech`, `test_activity_seeds`, `test_the_voice_says_the_phase_of_the_sleeper`,
`GiftIsNotACompanionTest` (reprovam no engine antigo). Abertos: LE-05/06 ([Design]) e MED-01.

Fechados na revisão de 14/11 (resolvidos pelas levas 157, 158 e 161, que não os tinham tirado de `dev/achados.md`):
**don_asura leva 154, o Sábio como patrono fraco** → leva 157 (a dádiva viva sai das réguas de patrono:
sem PATRON_STINGY/SILENT nem iniciativa no tick; GIFT_BLESSING; cues objeto e pista; SAGE_BODY, SAGE_FUTURE) e leva 158 (a
Voz do Mundo canal próprio, TR0001 revisto, TR0004). **TNS-07** (análise, fabricação e investigação) → leva 157 (o cue
objeto reproduz, o cue pista entrega a revelação que a análise cobre, T000029/R1) e leva 161 (sementes C01–C05). **TNS-14**
(entregar a Voz do Mundo) → leva 158 (`world_voice {says, heard_by}`, WORLD_VOICE_NONE/UNSAID/MISSING; quem ouve sabe o
anúncio, não o cálculo) e leva 159 (a Voz em cada fase do Festival). **SIM-02** (objetivos distintos, facilidade
preservada) → leva 161 (sementes C11 e C12). A verificação jogável de todos vai no playtest P03, P07 e P12.

Leva 161 (Dev, 2026-11-14) · **Sementes de atividade (SIM-20261113-01, leva E):** as doze situações C01–C12 da pesquisa
(§5) viraram `rules/seeds.json` (situação, escolhas, entrega, persistir, abre; o §6 na `rule`), e o `turn new` mostra uma
(🌱, até 700 caracteres) quando a fala do jogador toca o assunto (2+ frases do `when`, a régua do índice da mesa), só com
os meios do PC (`needs_mechanic`: C09 a Voz, C10 o Festival) e sem repetir a do turno anterior. Medido nas mesas: 0 de 270
falas reais acendem (o assunto quase não apareceu nelas, a lacuna que a pesquisa apontou), e as frases de teste acendem a
semente certa. No índice do `engine rules` e no README das regras (`test_activity_seeds`). O playtest P01–P12 ficou
escrito para o autor rodar (`dev/playtest/prompt-leva-e-codex.md`).

Leva 160 (Dev, 2026-11-14) · **Evolução pela peça da obra (TNS-20261113-04)**, decisões do autor pelo pop-up. Na obra
(wiki Raphael/Gluttony): Rafael = Grande Sábio + Degenerate (da Shizu, sacrificado no Festival, dá Fundir e Separar); Gula =
Predador + Faminto (do Orc Lord, antes do Festival); Belzebu = Gula + Impiedoso. O engine deixou o pacote fixo do Rimuru
(todo `steals_power` virava Gula; a dádiva subia por força): cada traço declara `mechanics.evolves {into, at:
festival|peca, needs?, mechanics?}` e a peça é outro traço com `mechanics.piece`. No Festival vale só o declarado e com a
peça; a da peça vem no turno em que ela chega (`EVOLVE_ON_PIECE`); o que vai esperar o jogador sabe antes de iniciar, e a
condição grava `waits` (`FESTIVAL_PIECE_MISSING`, pedido do autor: «avisa para evitar frustração»). Na don_asura: o
Degenerado entra na ficha (o autor pediu as peças do estágio dele), o Sábio declara Rafael com ele e o Predador declara Gula
pela fome (cartões `gm/festival.json#pecas`). **TNS-05** (sono do corpo e o assistente): sem mudança de engine; o assistente
de ficha própria já age, grava e faz a fase com o dono dormindo, e o dono não age nem vê (`test_sono_assistente.py`, na
regra e no cartão). Testes `FestivalEvolvesTest` (5), que reprovam no engine antigo.

Leva 159 (Dev, 2026-11-14) · **Festival por fases (TNS-20261113-06, leva D)**, decisões do autor pelo pop-up: (1) a
Iniciação carimba o retrato da ficha (`conditions[id=dormindo].before`: estágios, mana máxima, resistências, formas dos
grupos) e as fases (anúncio, reconstrução, aquisição, conclusão) vêm em turnos do sono com `reason festival:<E…>`; o
despertar confere contra o retrato, e o Presente é `source presente:<o E da Iniciação>`; o Festival paga um estágio de cada
traço numa fase ou no despertar (`BLESSING_STAGE`). (2) Resistência por efeito: ao menos uma sobe a anulação ou um tipo novo
entra sem golpe (só no sono do Festival), as outras ficam; com a Voz, cada tipo pelo nome no `says` (`RESIST_UNSAID`), e a
Voz anuncia a conclusão no despertar. (3) Mana por perfil: `mechanics.mana_factor` no traço do despertar (sem ele, ×3 da
regra); o Don ×10 (`gm/festival_lorde.json`, 6.000 → 60.000). (4) `revives_at_zero` é a regeneração, não ressurreição
(texto da regra e do traço; a chave ficou, a Pernida também usa); a ressurreição é fase opcional: `soul_kept_by` do morto,
`reason ressurreicao:festival:<E…>` e as almas pagas pelo peso dele (`FESTIVAL_REVIVE`). Testes `FestivalPhasesTest` (7),
que reprovam no engine antigo. Também: **id de regra de mesa repetido** (don_asura T000103) — o `validate` recusa id
ausente ou repetido em `world/table_rules.json` e diz o próximo livre (`TABLE_RULE_ID`, `test_table_rule_id_unique`); o
`apply` recusa pelo estado resultante.

Leva 156 (Dev, 2026-11-13) · a cópia do que o reencarnado trouxe (pedido do autor): `economy.json#business.copies` e o
ciclo de invenção diziam «cópia é evento garantido», e o Mestre deixava o nativo copiar invenção do PC, contra o
`earth_teaching`. Agora vale só no que o mundo já sabe fazer; o que o reencarnado trouxe ninguém replica nem abre
concorrência, nem quem viu, roubou ou trabalhou com ele: no máximo uma imitação pior, que não divide a procura
(`domain.json#investment.inovacao.copy`, `INNOVATION_COPIED`; o campo `concorrentes` da leva 155 saiu). A taxa do
negócio do SM §26 (2–5%/mês) e a da melhoria comum (10%/ano) ficam as duas, decisão do autor
(`test_innovation_is_never_copied`).

Leva 155 (Dev, 2026-11-13) · Fama e Domínio instantâneos (pedido do autor, decidido pelo pop-up). Medido: as mesas vivem
~1 dia de jogo a cada 10 turnos (dante 267 turnos em 24 dias), o rumor levava 45–180 dias entre regiões e continentes e o
domínio fechava a cada 90 dias (a dante nunca fechou um). (1) **Ritmo do mundo** por mesa, `config.world_pace`
(`rules/calendar.json#world_pace`): realista, rápido ou instantâneo (o padrão do preset; as três mesas ligadas). No
instantâneo, rumor e migração ÷12 e o domínio fecha toda semana, o fluxo na fração do período, projeto e maturação contando
fechamentos (`engine/domain.py#close_period`, `world.py#rumor_reach`). (2) **Investimento numa linha**
(`rules/domain.json#investment`, `investimentos[]` da ficha): comum rende ~10%/ano até o teto anti-inflação; inovação do
reencarnado rende mín(capital × giro, procura das praças) × margem do jogador, sem faixa (o primeiro banco enriquece); a
procura pela cesta de Phelps Brown–Hopkins e o crédito a 1/4 do PIB. Recusas: `INVESTMENT_UNPAID`, `INNOVATION_NATIVE`,
`INVESTMENT_REACH`. (3) **Posição no mundo** na sessão zero (`origins.json#starting_position`): a fama de criação nasce de
feito ou rumor (`FAME_UNSOURCED` vale na criação) e a mesa já começada liga pelo `creation.posicao` (`POSITION_SCOPE`)
(`WorldPaceTest`, `InvestmentTest` em `test_governance.py`; `test_starting_fame_is_born_of_a_feat`,
`test_position_mid_campaign_touches_only_fame_and_domain`).

Leva 154 (Dev, 2026-11-13) · dois achados da don_asura, decididos com o autor pelo pop-up. **T000093/T000094:** (1) o GM
rolou INT para o Roland contar os próprios homens e decidir se mandava as espadas; a linha `avanco` da iniciativa
(`engine/world.py`, `social.json#npc_initiative.moves_note`) agora diz que só o incerto no mundo (estrada, gente de fora,
prazo) é check, e o que o NPC decide e sabe de si é do papel NPC, sem dado. (2) A cena íntima com a Ingrid fechou com o
vínculo em 1, e o turno que saiu da cena (T000093) não foi cobrado. O `INTIMATE_STALE` agora pede a linha íntima **e** a do
vínculo (history, change 0 ou ±1), e recusa já o turno que leva o PC a outro dia ou lugar (`intimate_due(now=...)`); o
`turn new` avisa enquanto a cena está aberta. Nas duas mesas, nada fica pendente. (3) O 🧠 entrou na `dado_no_ponto` do
`agents/author_profile.json`. **T000101:** o `PC_ITEM` só reconhecia NPC pelos `mentions` (vazios ali); agora soma
`scene.present` e `intent.targets`, e o substantivo do item pula artigo e número (o falso positivo «Três conjuntos» da
dante T000159). Medido nos 366 turnos das duas mesas: de 2 disparos para 0, os 2 falsos
(`IntimateReviewTest` em `test_relationships.py`, `test_pc_worn_item_is_the_players_to_remove`,
`test_accepted_order_becomes_the_initiative_move`).

Leva 153 (Dev, 2026-11-13) · AC-20261112-02, don_asura T000069: a prosa da Mila («O mamilo, cor de canela torrada, mais
escuro que a aréola») era a oração da ficha com o número trocado, e o `PORTRAIT_COPY` achava 1 trecho de 5 palavras, porque
o plural quebrava a igualdade. O `_grams` (`engine/portrait.py`) agora dobra o plural (o «s» final) dos dois lados antes de
comparar. Medido nos 240 turnos de jogo das duas mesas: a Mila do T000069, com a ficha da época, dá 5 e é recusada; surge 1
recusa nova, a Anke do dante T000249 («alto e pesado, extremamente grandes para o corpo fino», «repuxa na costura do lado»),
cópia de verdade, num turno já recusado pela Elin e pela Greta; nenhuma na língua comum. Artigo não precisou: com o plural
dobrado, «as aréolas» e «a aréola» já batem (teste em `test_portrait_copy_refuses_the_sheet_the_last_scene_and_the_ruler`).

Leva 152 (Dev, 2026-11-13) · AC-20261112-03, don_asura: o autor mandou a comitiva da rainha chegar a Ars na noite do dia 8,
e o mesmo turno (T000064, Mestre Grok) agendou a chegada (SCH0007) e deixou a ficha da Isolde nas Terras Bluewolf, a 4 dias
de estrada. O apply aceitou as duas coisas, e na virada do dia o `_fire_scheduled` daria a chegada por «não aconteceu».
O Mestre ao vivo pôs a comitiva na ala no T000083 (E000123 cumpre o SCH0007). Agora o turno que grava um agendado ou muda
de lugar a ficha de um ator dele é recusado quando a rota (`routes` dos locais da cadeia ou `rules/travel.json#routes`)
leva mais dias inteiros do que faltam (`SCHEDULE_UNREACHABLE`, `_check_schedule_reach` em `engine/apply_npc.py`). A
recusa diz as duas saídas: a ficha vai para onde a pessoa está, ou o agendado vai para o dia em que a rota a traz. Fração
de dia no mesmo dia vale (a Beatriz está a 0,02 dia da ala). Medido nas mesas: nenhum agendado pendente cai na regra
(`test_the_scheduled_that_the_road_cannot_bring_in_time_is_refused`).

Leva 151 (Dev, 2026-11-13) · revisão do Claude do piloto cego 2 do Codex (base `2d55c179`, 13 mensagens, Mestre trocado
depois da 10, auditor independente; evidência na tag `arquivo/piloto-cego-2`). Dos três registros PC2-20261112, decididos
com o autor pelo pop-up: **01** (o repouso leve sem duração) ganha `light_rest_minutes: 60` em `magic.json#recovery`
(rpg_adaptation, o descanso curto de 1 hora do D&D 5e, o mesmo ritmo que a absorção de `origins.json` já usava). **02** (a
testemunha aprende o antes e a intenção: Marta K0099, Bram K0231): é condução, e a frase vai para o ponto de uso, a gramática
do `event` no `turn add --help` (o summary é só o que as testemunhas viram e ouviram ali). O `SUMMARY_MAY_LEAK` não cobre o
caso porque só compara com dedução e segredo gravados, e um detector da intenção daria falso positivo. **03** (o custo da
criação): o limiar de 2× é do piloto, e 40 comandos para o PC, 4 NPCs e o mundo não é defeito. A parte evitável era o 1º lote
do elenco cair inteiro em `PORTRAIT_MARKS`, `OUTFIT_MISSING` e `NPC_NO_PURSE`, e o `turn new --type creation.npc` agora diz
com o que o NPC adulto nasce (👥, `test_the_cast_turn_lists_what_an_adult_npc_is_born_with` em `tests/test_lookup.py`). As
duas frases foram para o engine porque o orçamento das regras estava cheio (o rpg-turn tinha 1 byte livre). As etiquetas
[Design] do 02 e do 03 eram do Dev: são `gm/` e engine. **AM-20261111-01** fecha pela condição do autor (12/11): o piloto
teve o check de capacidade falho fora de combate (Hugo, INT 14 contra 15, T000010) e a falha foi respeitada, então não se
desenha a ligação. AM-07 segue aberto: os 10 cobres de custódia passaram pela retomada, mas a conferência não foi jogada.

Leva 150 (Dev, 2026-11-12) · pedido do autor, don_asura T000075–T000077: a Beatriz disse que foi a primeira vez assim com
o Don, e só o K0421 e o vínculo guardaram. O `profile.intimate` ficou o de antes, e nenhum código o mostrava (só o
`INTIMATE_UNDEFINED` via se estava vazio). Medido: 11 cenas íntimas com o PC fechadas nas duas mesas e 42 escritas de
intimate/fetish/desire_line; só 4 mudam uma linha que já existia, quase todas retcon, e evolução de verdade só a Beatriz no
T000039–40. Decisão do autor (pop-up): a aresta da NPC para o PC ganha `intimate` (`{turn, line}` ou `{turn, fica: true}`).
A cena íntima com o PC que fecha recusa o turno de jogo seguinte sem a entrada (`INTIMATE_STALE`; sem linha nem fica,
`INTIMATE_LINE`; o `turn new` traz a op pronta), e o 🫂 mostra o `profile.intimate` e as 3 últimas descobertas de quem já
teve cena íntima com o PC (`rules/social.json#intimate_review`, `IntimateReviewTest` em `tests/test_relationships.py`). Só
cena íntima: o gosto fora dela fica para quando uma mesa mostrar o caso. Depois, pedido do autor: a lista só cresce (`INTIMATE_REWRITE`;
o turno `meta.` do fix e do retcon corrige), e a cena que segue íntima depois da revisão pede só os beats novos
(`test_the_line_is_kept_and_only_new_beats_are_asked`). As linhas da Dora, da Mila e da Beatriz, o Dev gravou pelo fix (T000079–80).

Leva 149 (Dev, 2026-11-12) · AC-20261112-01, achado do autor na don_asura (T000062–T000068): a Vivienne admitiu a
espionagem e a Cassandra recebeu as perguntas do herdeiro, e as duas arestas ficaram onde estavam, porque o `BOND_STALE` pede
4 cenas de dia e lugar e nada revia a atitude. Decisão do autor (pop-up): a atitude da aresta (hostile → devoted), separada do
vínculo, é revista quando a cena do contato fecha. Contato é a decisão pela stance, o check social do PC contra ela ou a
reação de fora ao que ele fez. A revisão vem no turno de jogo seguinte (`ATTITUDE_STALE`, e o `turn new` traz a linha
pronta): `{turn, change, from, attitude, why}` em history, com o set, subindo um degrau por vez e caindo sem limite (`ATTITUDE_MISMATCH`, `ATTITUDE_JUMP`). Persuasão
vencida sobe um degrau, intimidação move um (`ATTITUDE_CHECK`). A linha vale também como revisão do vínculo, e a atitude
que sobe rola o interesse de novo, também de quem está fora da cena (`rules/social.json#attitude_review`, `AttitudeReviewTest`
em `tests/test_relationships.py`, `test_the_attitude_that_rises_rolls_again_even_off_scene`). Medido cumprindo a regra: dante
80 revisões em 166 turnos de jogo, don 28 em 40. Contar toda decisão em cena dava 207 na dante, 16 numa assembleia.

Leva 148 (Dev, 2026-11-12) · três achados do fim da leva 147, decididos com o autor pelo pop-up.
(1) don_asura T000065, o SIM excepcional do interesse como obsessão: a premissa «a chance é pequena» só vale no CAR baixo;
no CAR 30+ o 'quer' sai em 35% (10 de 24 NPCs das duas mesas). O autor escolheu a fatia do excepcional comum do oráculo
(d100 ≤ chance/5, 14% no topo): obcecada, lida do dado enquanto a ficha diz 'quer', procura o PC em toda iniciativa (o lance
é sempre `procura_pc`), e o 💞 e o cartão da cena dizem «obcecada» (`rules/social.json#npc_interest.obsession`,
`test_the_exceptional_of_the_common_oracle_is_obsession`, `tests/test_npc_interest.py`). Nas mesas, sem retcon: 7 de 10
(dante: Liesel, Klara, Gunda, Magda; don: Vivienne, Mila, Ingrid); Greta, Flora e Anna ficam 'quer' (o texto da ficha fica).
(2) dante_silbern, a Espada de Reishi: o cânone (Bleach cap. 511, contra o Yamamoto) é o corte rumo ao céu, o Sankt Bogen
acima, a flecha que crava no chão e vira a espada larga. Retcon do autor no T000270 (`f35894aa`: effect, assinatura e
combat_style). A regra geral não precisou de nada: `gesto` e `antecipacao` da assinatura já dão a arma que nasce de outra técnica.
(3) SISTEMA_RASO do grau de equipamento: fechado sem escala, decisão do autor. Medido: 25 itens nas mesas, 4 armas comuns,
nenhum mágico; o cânone de Tensura gradua por EP (Normal → Deus), que o engine não tem. Volta quando uma mesa tiver item
que suba de grau de verdade, com o caso real para medir.

Leva 147 (Dev, 2026-11-12) · a Rainha Isolde da don_asura nunca saiu do esboço da sessão zero, e o engine rolaria gosto e
interesse da mãe pelo filho como de qualquer adulta (a sessão zero só mandava perguntar). Decisão do autor, regra geral:
`profile.kin_of_pc` na ficha; o parente próximo de sangue (`rules/social.json#kinship.close`, prima de 1º grau inclusa) não
rola gosto, interesse nem temperamento, e desejo dele com o PC recusa `CONTENT_KIN`; prima de 2º grau e parente por
casamento rolam; `profile.kin_romance` é a liberação do autor (`test_close_kin_of_the_pc_never_rolls_and_desire_with_him_is_refused`,
`tests/test_temperament_traits.py`). Na mesa, a Isolde e a casa Bluewolf ganham ficha completa e a Valeria, o parentesco.

Leva 146 (Dev, 2026-11-12) · revisão das mesas que o Grok mestrou na don_asura (T000058–T000062), pedida pelo autor.
(1) A tirada de fama calculava 90% (renome 98 × 2, teto 90) e mandava rolar na faixa mais próxima do oráculo, cuja mais alta
é 70: do renome 35 para cima tudo dava 70%, e o d100 72 do T000062 saiu NÃO em vez de SIM. Agora `oracle --fame <chave do
FAME_DRAW>` rola contra a chance exata, que o engine calcula da fama (o GM não passa número nem faixa), e o apply recusa
`ORACLE_FAME` quando a chance gravada não é a da fama (`test_fame_draw_rolls_the_exact_chance_not_a_band`,
`tests/test_world_moves.py`). (2) O autor escolheu, entre as correções que o Mestre só gravava na DNA da mesa, duas que valem
para toda mesa: `iniciativa_de_verdade` (T000041: executar o verbo do jogador não é iniciativa; ela passa por cima em qualquer
cena, com consequência para ela e sem estragar a história) e `npc_faz_o_oficio` (T000029: quem está em cena trabalha e fala
sem o PC pedir), em `agents/author_profile.json`. As outras da DNA (interromper com história, adiantar a cena, passar dias,
menu sem NSFW, desenvolver) ficam na mesa: vício do Grok, não regra. Na mesa, retcon do T000062 (fama SIM e a Beatriz).

Leva 145 (Dev, 2026-11-12) · don_asura T000056, achado do autor («o motor fica querendo mudar» Dora, Nora, Flora; a Clara
«ser vista» virou obediência). Duas fugas do dado velho por cima da ficha: (1) a recusa `DESIRE_LINE_UNSHOWN` montava o 💗,
o 💞 e o 🌹 do `dice/log` e pedia o «NÃO» que o autor tinha trocado por retcon (7 NPCs da don, 2 da dante); agora a linha
diz a ficha e o dado que saiu (`test_the_line_shows_the_sheet_after_the_author_change`, `tests/test_relationships.py`).
(2) A de fetiche sem `fetish_kind` rolava o tipo mesmo com `profile.fetish` já escrito; agora não rola (`oracle.fetish_shown`)
e o Mestre grava o tipo pelo que a ficha diz (`test_the_fetish_already_written_is_not_rolled`, `tests/test_temperament_traits.py`).
Tipo novo `ser_vista` na lista (decisão do autor). Na mesa, a Clara volta a `ser_vista` por retcon do autor.

Limpeza (Dev, 2026-11-12) · AM-20261111-06 fechado sem código: a diretriz de simulação já está no AGENTS (§3, §4, §8,
§12) e medida nas mesas (0 de 73 checks com número à mão); ficou só a etiqueta SEM_SISTEMA/SISTEMA_RASO no cabeçalho
de `dev/achados.md`, e o grau de equipamento entrou como o primeiro SISTEMA_RASO. O autor: «projeto tem que ser
enxuto»: `dev/playtest/` (3,1 MB de rodadas, simulações e medições de levas antigas, a auditoria inclusa) e
`dev/recado-designer-1.md` (j3, encerrado) saíram da árvore; ficaram o `driver.py` e o README. Tudo na tag
`arquivo/playtest`; as citações no engine, nos testes e nas regras apontam para ela.

Leva 144 (Codex, 2026-11-12) · auditoria AM-20261111:
- AM-10: emoji, marca combinante e ponto médio abrem frase sem ocultar nomes; `test_emoji_and_middle_dot_open_sentence_without_hiding_names` (`tests/test_narration.py`); `df12583a`.
- AM-08: relato do próprio NPC ao PC conta como vetor; `test_offstage_report_to_pc_is_a_vector_only_via_the_acting_npc` (`tests/test_world_tick.py`); `a3b34e6f`.
- AM-03: humor idêntico não conta como movimento no apply nem no depth; `test_repeated_mood_stays_static_but_changes_ops_and_keeps_reset`, `test_depth_counts_repeated_mood_once_within_the_window` (`tests/test_knowledge.py`); `4f38c043`.
- AM-09: evento crime com o PC presente em cena zera o tema; `test_crime_event_resets_theme_only_with_pc_present_onscreen` (`tests/test_world_tick.py`); `56e86b97`.
- AM-02: consequência de relógio cheio permanece devida no recap até fulfills; `test_thread_clock_consequence_survives_until_fulfilled`, `test_faction_clock_completion_leaves_due_consequence`, `test_political_clock_completion_leaves_due_consequence` (`tests/test_world_tick.py`); `8e7e0dc9`.
- AM-04: condução alinhada à cadência do engine, com texto literal; sem teste novo (só texto); busca por «progresso concreto» sem outras ocorrências nos diretórios indicados; `951a56c0`.

AM-20261111-05 · [Design] (Claude como Designer, 2026-11-12, autorização do autor só para a auditoria) · cobertura da
avaliação da condução do Mestre. Fechado sem código e sem piloto novo (custo; o autor, 08/11): o piloto descartável não tem
PC overpower nem histórico longo, e as duas mesas reais têm. Os casos sem cobertura viram medida no `design/MEMORIA.md`
(«Medir»); o check de capacidade falho fora de combate fica com o AM-01, a prestação de contas com o AM-07. Junto, o
`design/BIBLIA.md` §1.3 alinhado ao `gm_conduct.md` §3 novo (AM-04) e o «relógio por cena», recusado pelo autor em 08/11,
tirado da BIBLIA §1.5 e §1.8 e da fila do Designer. O texto inteiro do achado está em `e0868f5d`.

Leva 137 (Dev, 2026-11-11) · o autor: «toda vez que crio uma campanha tenho de configurar o Mestre de novo; já falei umas
500 vezes da terceira pessoa e da conversa». Medido: a DNA da campanha nova nascia quase vazia (`_template` só com «o PC
conversa»); o resto do jeito dele estava espalhado nas DNAs da dante e da don_asura e na memória do agente Dev, fora do
que o Mestre lê. Decisões do autor (pop-up):
- `agents/author_profile.json`: 17 diretrizes fixas, cada uma com de onde sai o dado (`from`) e onde a regra mora (`rule`),
  sem duplicar regra; o recap de toda mesa as mostra (🎯). A DNA fica com o que é só da mesa.
- O nome da magia na língua da obra do poder (padrão inglês): `profile.spell_language` na ficha do PC, que o pedido do
  `cast` (`CAST_NO_NAME`) repete. «Lugar vivo» ficou fora: a demografia e a política de narração §5 já o fazem.
- Para perguntar de novo, melhor explicado: «NPC fala direto» (don T30). «Escala do PC» o autor dispensou.
- Testes: `test_persistence.py#test_the_author_profile_comes_with_every_table`, `test_heritage.py#test_every_voiced_pc_cast_says_its_name`.

Leva 136 (Dev, 2026-11-11) · o autor: «a Mila nunca fez nada por iniciativa própria, e ela é fetiche, exibicionista e
obcecada pelo PC». Medido: a ficha dela está forte (guarda nenhuma, quer, procura escrita), mas 10 de 11 decisões eram
reação («recebe», «obedece», «mostra a casa»), 1 por iniciativa (T6), nenhuma com o desejo; sem `desire_line`; o tipo do
fetiche ia sair do dado na próxima cena (1 de 16, podia ser pés); e o «só para ele» das fichas (Mila, Clara, Magda) era só
prosa, o Mestre não o lia. Decisões do autor (pop-up):
- `DESIRE_UNSHOWN` pela guarda (`npc_interest.desire_unshown_by_guard`): a sem guarda avisa já na 1ª decisão em cena com o
  PC sem o desejo; as outras guardas na 3ª. Aviso, não recusa.
- `profile.desire_only_pc` (`npc_temperament.only_pc`): o temperamento, o fetiche e o desejo dela são só com o PC; o 🫂 o diz
  («só com ele, o PC: com os outros, a postura de sempre»). O «o PC não é fetiche» da 133 segue: o fetiche é a prática; a
  obsessão mora no interesse, nos goals, na trajetória e na `desire_line`, e nada disso enfraquece.
- `profile.fetish_kind` do autor (retcon:autor) ou da que já teve cena íntima pode ser lista (a Mila: cheiro e obediência).
- O autor: «ficando na ficha o Mestre não aplica». O 💗 do 🫂 sai do meio do «com o PC:» (lia-se como descrição) para uma
  linha própria, de direção: a que quer o PC sem guarda «age primeiro, sem esperar o PC pedir nem convidar».
- Testes: `test_npc_interest.py#test_without_guard_the_first_decision_without_desire_warns`,
  `#test_only_with_the_pc_and_two_fetish_kinds_from_the_author` (reprovam no código antigo).

Leva 135 (Dev, 2026-11-11) · pergunta do autor: «tirando as NPCs criadas, ninguém fica com desejo ou quer o PC, mesmo com
30+ de carisma; o vínculo se constrói e isso não». Medido: o 💞 rolava uma vez, à primeira vista, e o «nota»/«nem nota»
ficava para sempre (o vínculo subir não mudava nada); na dante, 11 adultas de vínculo antigo nunca rolaram (Marta com 5,
Berta, Frida, Hilda com 2); o CAR 34 da don_asura valia o 26 (teto de 23% de quer). Decisões do autor (pop-up):
- O vínculo que passa do que tinha no último dado rola de novo, até o quer, e **a leitura nunca desce** (o dado menor deixa a
  de antes; o piso é o maior entre o dado e a ficha, então a troca do autor também fica: a Nora). O 💞 diz «o vínculo subiu a
  N, rola de novo (era X)» e «o dado deu Y; o interesse não desce». O registro guarda `bond` e `rolled_in`.
- A ficha antiga rola mesmo com vínculo ou wants; só não rola quem já tem romance com o PC ou cena íntima gravada (na dante,
  16 rolam na próxima cena com o PC; na don_asura, nenhuma de cara, e as de «nota» rolam quando o vínculo chegar a 2).
- Faixa CAR 30 (provável, fração 2: 35% de quer), no 30 que o autor escolheu e não no 31 da escala.
- `engine/oracle.py#interest_roll`, `interest_unmarked`; `turns.interest_ops` (o dado do turno sai na op mesmo se a leitura
  fica) e `interest_lines`; `apply_narrative.check_interest` (pula a troca do autor). Teste:
  `test_npc_interest.py#test_the_bond_that_rises_rolls_again_and_the_reading_never_drops` e a faixa 30 no teste das faixas
  (reprovam no código antigo).

Leva 134 (Dev, 2026-11-11) · dois achados.
- don_asura T000033 · **[DEV] «cabeça de alfinete» na pinta dava BODY_MISSING.** A frase do `profile.body` com «seio»
  entrava na checagem do peito, e o «do tamanho de uma cabeça» da pinta contava como peito comparado a objeto. Resolvido em
  `engine/portrait.py#chest_objects`: a comparação vale para o substantivo mais perto antes dela; se é marca de pele
  (`portrait.mark_detail.image`), é régua da marca e não do peito. «seios do tamanho de melões, com uma pinta» ainda recusa.
  Medido nas fichas das mesas: nenhum objeto de peito deixou de ser pego (as 4 fichas da dante com objeto seguem iguais).
  Teste: `test_narration.py#test_npc_of_the_pc_desire_is_born_with_the_body_under_the_clothes` (reprova no código antigo).
  A Beatriz ficou com «2 mm»: a frase pedida pelo jogador já pode voltar pelo `fix`.
- Revisão da leva 129 · **[DEV] P2, a base de testes desliga quatro travas.** Novo em `tests/test_scenario.py`:
  `CombatAllChecksTest` (o combate e a retomada com `strict_rolls`, `review_wants`, `review_bonds` e `roll_temperament`
  ligados) e `BuilderAllChecksTest` (pelo `turn new` → `turn add` → `apply`: a consulta com dado, a decisão de NPC que pede
  `--checked`, a NPC nova com o 🌹 do dado, as cenas até o `BOND_STALE` e a revisão pelo montador, e a retomada do disco). O
  cenário pegou de saída o caminho real: com o PC que deseja, o `turn new` rola o 💞/🌹 de quem está na cena e o lote só passa
  com as linhas na narração. Os testes unitários ficaram como estavam.

Leva 133 (Dev, 2026-11-11) · melhoria do Mestre: sem roubo, desejo que aparece. Medida antes (registros do Claude Code, do
Codex e do Cursor; 806 turnos das quatro mesas): o Mestre gravou estado por fora do engine em 24 de 57 sessões de jogo do
Claude e 19 de 46 do Codex (quase sempre a correção do OOC); NPC contra o PC em 12% das decisões do Claude, 18% do Grok Bot
e 36% do Codex; na dante, 5 de 46 decisões das NPCs com temperamento traziam o desejo (fetiche 0 de 12, exibicionista 0 de 3).
- `engine fix <c> --ooc "<pedido>" <op>`: a correção do OOC num comando (um `meta.config` aberto, aplicado e selado; recusado,
  descartado). `engine ooc <c> "<o que falta>"`: o achado [DEV] no fim de `dev/achados.md` e a linha de OOC para o jogador.
- Selo do estado: o apply guarda o sha256 de cada JSON de estado que grava (`state_seal.json`); o `turn new` recusa o que
  mudou por fora (`STATE_EDITED_OUTSIDE`), e o `fix` também (não lava); a edição do autor entra com `fix --adopt <arquivo>`.
- Desejo (decisões do autor, pop-up): `npc_temperament.shows` (o que cada temperamento faz em cena: a exibicionista mostra o
  corpo, não a roupa fina; a libido alta propõe e toca primeiro); `profile.desire_line` em toda NPC com temperamento
  (`TEMPERAMENT_LINE`); o tipo do fetiche sai do dado (`npc_temperament.fetishes`, 16 práticas, `profile.fetish_kind`,
  `FETISH_ROLL_OVERRIDE`; a que já teve cena íntima grava pelo que a mesa mostrou); o 🫂 diz o que o desejo faz na cena;
  `--motive desejo` vale (também fora de cena); `DESIRE_UNSHOWN` (aviso) depois de 3 decisões seguidas em cena com o PC sem
  ele, de quem quer ou segura; `npc_initiative.moves_if_wants_pc` (procura o PC com peso 3).
- A recusa de sintaxe do `turn add` traz a gramática do pedaço; `SCHEMA` de tipo de evento e status de quest lista o que vale.
- Fora: a ideia 6 (coerência com a stance) não entrou: 0 NPCs frias ou hostis nas duas mesas, o aviso não dispararia; o
  esqueleto no `turn new` (ideia 4) fica para medir com os registros novos.
- Testes (reprovam no código antigo, 7 de 7): `test_npc_interest.py#DesireShownTest`, `test_persistence.py#StateSealTest`,
  `test_temperament_traits.py#test_the_guard_needs_the_line_and_the_fetish_says_which`. Suíte: 900 testes OK. Simulado numa
  cópia da don_asura: o 🫂 da Beatriz, a decisão com `--motive desejo`, a edição à mão recusada, o `fix` e o `--adopt`.

Achado avulso (Dev, 2026-11-11, depois da leva 132) · don_asura, a Beatriz na IA de imagem · **[DEV] marca de pele
sem tamanho nem cor** · o autor gerou a Beatriz no Grok: «uma pinta escura no alto do seio esquerdo» virou um borrão no
decote; com «do tamanho de uma cabeça de alfinete, castanha» leu como sinal. Não era só ela: em don_asura, dante_silbern e
klein_caelwyn, 41 de 98 fichas adultas têm marca vaga (pinta, sarda, cicatriz, queimadura, tatuagem, estria sem tamanho, ou
com «escura»/«clara» no lugar da cor). Resolvido: `portrait.mark_detail` (rules/narration.json) e `MARK_VAGUE`
(engine/portrait.py): a marca nova ou reescrita na ficha sem o tamanho pela régua (mm, cm ou «do tamanho de») ou sem a cor
com nome é recusada; a antiga avisa quando a pessoa aparece, com o `op set` para consertar. A prosa continua livre para dizer
só «uma pinta». A pergunta `pele` das famílias pede o mesmo. Teste: `test_narration.py#test_skin_mark_needs_size_and_named_color`
(reprova sem a regra); 9 fichas de teste ganharam tamanho e cor. OOC das mesas em `dev/ooc-pendente.md`.

Leva 132 (Dev) · contexto do Mestre medido num registro real do Grok, rascunhos da gm/ e suíte.
- Medida: a sessão do Grok no Cursor (don_asura, 10/11; retomada, T14, T15) pôs ~416 KB nos dois turnos; ~38% era
  código do engine lido atrás da gramática e do sentido das recusas, ~20% regra lida aos pedaços, 40 KB um
  `knows --json`. Feito: AGENTS §2 "nem lê `engine/` e `tests/`" (teto total das regras +50 bytes, com o OK do
  autor); `turn add --help` mostra o `@arquivo` (só aparecia no `turn --help`); `MENTION_UNREGISTERED` diz a
  correção; `--json` sem indentação (o mesmo dado, −27%); `knows` em texto marca `(segredo)`.
- `GM_SCRATCH`: o apply avisa rascunho na `gm/` com nome que o git guarda (`_*`, `T000123_*`, `*.py`); o nome
  certo é `gm/.tmp-*`, e o `find` deixou de ler os rascunhos (`engine/lookup.py#SCRATCH`). Medido nas mesas: 0
  falsos positivos; teria pego os 54 da don_asura, apagados num commit de campanha com o OK do autor.
- Suíte 349 → 291 s em série: cache das palavras do universo no `name_vocab` (`_universe_words`) e `scandir`
  no `Campaign.listdir`. Para o Mestre (um processo por comando) só o `scandir` conta; o cache é da suíte.
- Fechados com o autor: j3 encerrado no T14, `dev/proximo_goal.md` fora da árvore, recados da klein apagados.

Leva 131 (Dev) · arrumação do que as levas 129 e 130 deixaram fora da convenção.
- Testes por assunto, nunca pela leva: `test_leva130.py` foi para `test_fidelity.py#SkipRequestTest` e
  `test_agent_limits.py#WorkspaceWarningTest`. O relatório `dev/medicao-contexto.md` saiu da árvore
  (`git show cba57d33:dev/medicao-contexto.md`), e o lote `dev/ooc-leva128-don_asura.txt` também
  (`git show cba57d33:dev/ooc-leva128-don_asura.txt`): o OOC da 128 foi aplicado na don_asura no T000019.
- O aberto dos testes de integração tinha vindo para cá por engano na leva 130; voltou a `dev/achados.md`.
- `dev/fluxo-da-leva.md` ganhou as duas regras (teste no arquivo do assunto; relatório sai da árvore) e o
  registro curto aqui. O `dev/ooc-pendente.md` ficou só com o que falta colar (saíram 6 seções já entregues).
- Desempenho: o `safe_rel` da leva 129 dobrou de custo (~10 mil chamadas por validate) e ganhou cache
  (`_safe_rel`, a recusa fora dele); o `trait_catalog` (~450 reconstruções por validate) fica guardado no
  universo, como as regras. validate da dante: mediana de 5, 0,478 → 0,409 s, erros e avisos idênticos.

Leva 130 (Codex, revisada e juntada pelo Dev) · implementação `f972a88a`, revisão `cba57d33` · os AP-01 a AP-06
da auditoria do Codex, registrados em `ec08650b` (texto integral: `git show ec08650b:dev/achados.md`).
- **AP-01 [DEV]**: `skip_requested: true` destravava `BEAT_SKIPPED` e `ACT_CUT_EARLY`. Resolvido:
  `SKIP_REQUEST_TEXT` recusa valor não textual ou vazio, no apply e no montador. Não se exige o texto literal
  do jogador: 10 de 14 pedidos legítimos do histórico são paráfrase.
- **AP-02 [Design, feito no Dev] e AP-04 [DEV]**: `gm/limite_do_modelo.md` (roteiro por fase; AGENTS §13
  continua "só no chat" e aponta para ele). `gm/turn.md` e a skill `rpg-turn` dizem que o lote recusado não grava
  o turno e que o dado fica no log.
- **AP-03 [DEV]**: aviso `WORKSPACE_DIRTY` (`engine/workspace.py`) para mudança sem commit em engine, agents,
  gm, policies, regras ou cânone no checkout de jogo; ~68 ms por apply; quieto sem git e no sandbox. As
  garantias reais estão em `docs/architecture.md` §6.
- **AP-05 [DEV]**: medida uma sessão real da dante (24 interações, 121 chamadas). Entrada de 25 mil a 224 mil
  tokens, 96,6% em cache, 100 mil já na 7ª interação: o peso é o histórico da conversa. Antes de cortar leitura,
  checkpoint e retomada. Relatório em `git show cba57d33:dev/medicao-contexto.md`.
- **AP-06 [DEV]**: avaliado, não se faz; o DNA inteiro no recap é decisão do autor de 2026-10-26.
- Suíte 891 OK; validate dante 0 erros/7 avisos, don 0/5.

Leva 129 · implementação `ce038a2f`, branch `dev/leva129`, aguardando revisão; sem merge nem push.
Suíte completa executada uma vez: 881 testes em 626,345 s, OK (1 ignorado: rolador POSIX, sem `sh`).
Os três arquivos afetados passaram (109 testes); os arquivos antigos foram restaurados temporariamente para
confirmar a regressão. `validate` das campanhas reais, com escrita bloqueada durante a consulta: dante e don
sem erros, respectivamente 7 e 11 avisos existentes. Nenhum estado de campanha alterado.

- 2026-11-11 · revisão Dev · **[DEV] P2, validação global repetida por lote — avaliado, não se faz agora (leva 129).**
  A resolução repetida da raiz, parte barata, foi corrigida em `ce038a2f`. Compartilhar trabalho dentro da
  transação é refatoração maior, perto da detecção de adulteração; fica fora do escopo autorizado.
- 2026-11-11 · revisão Dev · **[DEV] P2, log de dados — avaliado, não se faz agora (leva 129).**
  Cerca de 95 KiB na dante, milissegundos por leitura e sem evidência de gargalo dominante. Não se mudou
  o formato, a leitura nem a gravação do log. Decisão de escopo do autor, fechamento da leva de `ce038a2f`.
- 2026-11-11 · revisão Dev · **[DEV] P3, leitura estrita para auditoria — avaliado, não se faz agora (leva 129).**
  Terminar o commit interrompido ao abrir a campanha é o comportamento correto por design. Nenhum modo
  ou opção novos; recuperação preservada. Decisão de escopo do autor, fechamento da leva de `ce038a2f`.
- 2026-11-11 · revisão Dev · **[DEV] P1, drive Windows escapava da campanha — resolvido na leva 129, `ce038a2f`.**
  `safe_rel` recusa drive ou âncora Windows com `PATH_ESCAPE`, inclusive em host Unix. UNC segue recusado,
  relativos com as duas barras seguem aceitos; links simbólicos ficaram fora. O teste
  `PathSafetyTest.test_windows_drives_and_anchors_cannot_escape_the_campaign` falhou no código antigo
  para os três drives do recado e passou no novo; o caso de relativos passou antes e depois.
- 2026-11-11 · revisão Dev · **[DEV] P2, raiz resolvida em cada acesso — resolvido na leva 129, `ce038a2f`.**
  Cache limitado por `RPG_ROOT` atual e, se relativo, pelo cwd. O teste
  `WorkspaceIsolationTest.test_repo_root_resolves_once_for_the_same_environment` falhou antes
  (3 resoluções em vez de 1) e passou depois. Os casos de troca/remoção de RPG_ROOT e troca de cwd
  passaram nos dois códigos. Medição exploratória em cópias congeladas das campanhas (revisões 264 e 29),
  Python 3.14/Windows: mediana de 3 validações após aquecimento, dante **1,0156 → 0,6233 s**;
  don **0,2217 → 0,1292 s**. Erros e avisos foram comparados integralmente e são idênticos nas duas.
  É medição da validação, não do turno inteiro; sem índices ou refatoração da transação.
- 2026-11-11 · don_asura/T000026 · **[DEV] citação no oráculo virava aparição — resolvido na leva 129, `ce038a2f`.**
  `_said` separa prosa de menu e linhas 🔮/⚙️/🎲, inclusive com marcação Markdown; `_menu_only` usa essa
  separação e preserva o precedente dos eventos. A detecção implícita do patrono usa o mesmo filtro.
  `BondPersonTest.test_roll_line_mention_is_not_an_appearance` e
  `CreationStateTest.test_quiet_patron_named_in_prose_appears` falharam com os arquivos antigos restaurados
  e passaram no novo. Os casos positivos de prosa e evento continuam registrando aparição. Uma frase
  atualizou `docs/state_format.md`, no trecho de `mentions`. Sem retcon dos registros anteriores; OOC proposto guardado.
- 2026-11-11 · revisão Dev · **[DEV] P3, fluxo em memória externa — resolvido na leva 129, `ce038a2f`.**
  `dev/fluxo-da-leva.md` é a referência autoritativa, agnóstica, com os 14 passos do recado; o handoff aponta
  para ela. Conferência documental: referência ausente no texto antigo, arquivo e ponteiro resolvidos no
  novo; conteúdo revisado passo a passo. Não se criou teste unitário que só repetisse o texto.

- 2026-11-10 · don_asura T000014–T000016 · **[DEV] o Grande Sábio mais negava do que fazia** · **leva 128**. Medido: 5 «Negativo»
  em 3 pedidos e nenhum dado rolado em 16 turnos, então não era sorte nem prosa. Três causas: o `turn new` entregava a voz dele
  e não os poderes (a ficha do PC ficava fora da saída); valiam as réguas de deus de fora (`intervention`, `knows`, «poder novo
  espera o marco»), feitas para quem não é parte do PC; e, conduzido como NPC, ele só sabia o que testemunhou desde o T000001,
  por isso não reconheceu o irmão com quem o Don cresceu. Agora, agnóstico: `config.patron.gift`, régua 🧠 no `turn new` e no
  `recap`, o K do PC vale para ele, o que ele ensina entra em `abilities.heritage` sem `RELEASE_UNLOCK`, e negativa exige
  `npc --refused` (`PATRON_GIFT_REFUSAL`). Decisões do autor: escada Sábio (analisa, aprende, soma) → Rafael (pensamento, separa e
  sintetiza) → Ciel (cria e reescreve), sem retcon. Fontes: Great Sage e Raphael na wiki de Tensura, Rimuru na VS Battles (Power
  Mimicry, Charm), core clues do GUMSHOE. Testes em `test_dadiva_viva.py`. Simulado numa cópia da don_asura. Suíte: 874.
- 2026-11-10 · don_asura T000007 · **[DEV] o ⏳ pedia chat novo no primeiro turno** · **leva 128**. A sessão zero (a sequência inicial
  de `creation.*` e `meta.*`) não pesa mais em `checkpoint_line`.
- 2026-11-10 · don_asura T000014 · **[DEV] `unrecorded_ties` casava «Clara e cortante» com a NPC Clara** · **leva 128**. `profile.voice`
  saiu do texto lido. Medido nas 3 mesas: de 14 laços citados para 13, e o único perdido é esse falso.
- 2026-11-10 · don_asura T000013 · **[DEV] `scene.situation` ficava do lugar anterior** · **leva 128**. Troca de local sem `situation`
  novo grava a última imagem do turno como situação, e o `recap` não apresenta mais o lugar velho como presente.
- 2026-11-10 · don_asura T000011 · **[DEV] `retomar` quebrava com `op set relationships/<npc> edges <lista>`** · **leva
  127**. O `session_review` supunha que o `set` de `edges` trazia uma aresta só (dict); o T000011 gravou a lista inteira
  (Flora e Nora), o apply aceitou e o `retomar` caía em `AttributeError` depois de escrever o cursor. Agora a lista com a
  aresta para o PC conta como revisão, igual ao `append` (`memory._edge_targets`). Na cópia da don_asura, o
  `session review` sai inteiro (o 🎁 do E000003 e os 4 ganchos). Nada a refazer na mesa. Teste em `test_persistence.py`
  (reprova no código antigo). Suíte: 862.

- 2026-11-10 · don_asura T000003–T000004 (corrigido pela mesa no T000005; o branch da mesa,
  `claude/affectionate-cannon-ff90px`, entrou no do Dev por merge, e a linha saiu do `dev/achados.md`) · **[DEV] o tamanho do peito com objeto passou depois da leva 124** · **leva 126**.
  O `comparison` aceitava «do tamanho de» e «como um» como régua, e nada olhava o que vinha depois. Agora o
  `portrait.chest_objects` lê o alvo da comparação no `chest` e na frase do peito do `build` e do `body`, e o
  `BODY_MISSING` recusa o alvo que não é régua nem o corpo dela (`narration.json#portrait.chest.her_body`: lista do que
  vale, nunca do que é proibido) na ficha nova, no chest ou build tocado e, para não depender de aviso (o da leva 124
  ficou duas levas sem conserto na dante), na ficha antiga que aparece num turno fora de meta: conserta-se no mesmo
  turno; o turno de mesa não cobra e o validate avisa. O
  `TASTE_WORD_BARE` pede «a régua ou a proporção» no apply e no validate (o resto do recado nº 40 que o Designer anotou).
  Medido: as 10 fichas do Don antes do T000005 caem todas (melão, odre, ovo, maçã, pêssego, pão, pera, figo, laranja,
  cabeça) e nenhuma depois; na dante, 8 fichas (Anke, Elin, Frida, Greta, Gunda, Liesel, Lotte, Magda); klein e demo,
  nada. Na cópia da dante, a Magda num `social.talk` trava; o turno de mesa do OOC conserta e aplica. Os fixtures `CHEST` (`tests/support.py`) e o rótulo do `test_relationships` usavam maçã, moeda e melão: foram
  para a régua. Teste em `test_narration.py` (reprova no código antigo). Suíte: 859.

- 2026-11-10 · don_asura T000009 · **[DEV] o mamilo saía como «ponta grossa»** (Nora e Flora, duas vezes), sem cor,
  tipo nem o que faz ao endurecer · Agora o apply recusa com `NIPPLE_AS_TIP` a «ponta» junto do seio ou da aréola sem
  mamilo nem bico nomeado, e com `NIPPLE_UNDESCRIBED` o corpo nu que mostra o mamilo sem a cor
  (`apply_narrative.check_nipple_prose`, `rules/narration.json#scene_altitude.nipple`). O campo `chest.nipples` da ficha
  pede também o tipo e a sensibilidade. O autor pediu a regra inteira, sem enxugar: `content.md` ganhou «Mamilo, de verdade» (o tipo,
  o endurecer, a sensibilidade; «grosso» vale; nunca a mesma fórmula para duas mulheres) e os tetos subiram com o OK
  dele (`content.md` 8400, `narration.md` 15100, `test_project.py`). Teste em `test_narration.py`.

- 2026-11-10 · don_asura T000007–T000008 · **[DEV] a fala que o jogador deu saía em resumo** («Ele dita», «ele faz a
  piada da comida de graça», «ele diz que ela está bonita») · A regra já estava no `policies/narration.md` §1, e o autor
  conta que a corrige em toda campanha nova; nada a cobrava. Agora o apply recusa com `PC_SPEECH_INDIRECT`
  (`apply_narrative.check_pc_speech`): entrada com aspas, travessão ou vocativo («Bom dia, Mila.», «né Mila?») pede um
  parágrafo de travessão com 2+ palavras dela. O molde `_template/memory/narration_dna.md` já nasce com a linha. Teste em
  `test_narration.py` (reprova no código antigo).

- 2026-11-09 · dante_silbern T000262 (meta.config) · **[DEV] a troca do autor na guarda da Magda voltava ao dado do log
  na cena seguinte** · **leva 125**. O `temperament_ops` (e o `interest_ops`, com o mesmo defeito no `pc_interest`)
  comparava a ficha com o registro do `dice/log` e regravava o dado. Agora pula o NPC cujo caminho já teve troca do autor
  num `meta.retcon` aplicado (`apply_narrative.author_overrides`: op set com `reason retcon:autor:`). Na cópia da dante, a
  Magda em cena com o Dante sai sem op do dado; o contorno (`op set npc_magda profile.temperament fetiche`) não é mais
  preciso. Testes em `test_temperament_traits.py` e `test_npc_interest.py` (reprovam no código antigo).

- 2026-11-09 · dante_silbern T000262 · **[DEV] `PORTRAIT_OFFICE` falso para Gunda («cobre», verbo da marca)** ·
  **leva 125**. As palavras das marcas contam só depois de artigo ou preposição (`portrait.MARK_NOUN`): o nome, não o
  verbo. Medido nas duas mesas: o único disparo era o falso da Gunda; o novo não perde acerto (a curtidora «de casca de
  carvalho» segue avisando). Teste em `test_narration.py`.

- 2026-11-09 · dante_silbern T000263 · **[DEV] o rumor de Ars não chegava a Freixo (rota gravada só em Freixo)** ·
  **leva 125**. O `rumor_reach` também lê a rota gravada no outro povoado (`to` igual ao povoado da cadeia), como o
  `_route` do `travel`; `social.json#rumor_propagation.routes` diz "de qualquer das duas pontas". Na cópia da dante, o
  R0011 alcança Freixo no dia +23 (Ars +1, a rota +22). O R0011 gravado não muda sozinho: o alcance se calcula ao
  gravar. Teste em `test_world_tick.py`.

- 2026-11-09 · recado nº 40 do Designer (autor) · **[Design] a ficha do peito era uma frase pronta, e a prosa a repetia
  em toda cena** · **leva 124** (1b163651). A ficha guarda a régua do Mestre e a proporção no corpo dela, sem objeto
  pedido; a prosa reescreve a cada cena (`portrait.reappearance`), e o `PORTRAIT_COPY` recusa a cópia, a repetição e a
  régua na prosa. As 8 fichas da dante e Irma, Tália e Vera vão pelo OOC único das levas 123 e 124. Conferido pelo
  Designer em 2026-11-09 (`design/recado-dev.md`).

- 2026-11-09 · recado nº 40 do Designer (autor, depois da leva 123) · **[DEV] o `PORTRAIT_FIRST_LOOK` obrigava a prosa a
  copiar a ficha** · **leva 124** (1b163651). A: o `chest.size`, o `areolae`, o `sob_a_roupa` e o `chest.rule` pela régua
  e a proporção no corpo dela; saem o `chest.objects`, o `CHEST_COMPARISON_COMMON` e a dica de objeto do `BODY_MISSING`.
  B: `PORTRAIT_COPY` no apply (`narration.json#portrait.copy`): 5+ trechos de 5 palavras das frases do corpo iguais à
  ficha (todas as frases do turno, porque a apresentação vem antes do nome: a Liesel do T000259) ou às frases do corpo
  dela nas 3 últimas aparições (a frase é de quem foi nomeado por último antes dela; a cena desfeita por um `meta.retcon`
  logo depois não conta: o bloco do T000132 e do T000230, e o T000095 da klein, é a cena refeita), e a régua (cm, mm)
  numa frase do corpo, no turno inteiro. O `check_first_look` pede só os seios nomeados na adulta SIM. Medido nas duas
  mesas, 1.122 janelas: a língua dá de 0 a 4; a cópia e a repetição, de 6 a 15 (limite 5, como o Designer). A réplica
  recusaria, na dante, Frida T000176, T000217, T000219; Hilda T000205; Elin T000246, T000249; Greta T000249; Lotte
  T000252; Liesel e Magda T000259 (esta, da errata do Dev); Tália T000144 (repete o T000141); e a régua do T000259. Na
  klein, nada. Saldo das trocas: −201 bytes (o Designer contou −194; os 7 a mais são o recuo da linha do `objects`), e
  −24 em duas mensagens que o recado não listava e ainda pediam comparação (o `BODY_MISSING` da ficha nova e a nota do
  rótulo do gosto no recap e no 💗). Teste novo em `tests/test_narration.py` (reprova no código antigo), com os dois
  parágrafos do Dev de fixture. De carona, um resto da leva 123: o `races.json#stature` não tinha entrada no índice
  (`test_lookup` reprovava); entrou na linha de raça e idade adulta do `rules/index.json`. Suíte: 858 testes.

- 2026-11-09 · recado nº 39 do Designer (dante T000231–T000259) · **[Design] os 7 achados de condução e retrato:
  recompensa esquecida até o jogador cobrar (T000231–T000234), retrato com deformação, cicatriz e sarda de padrão e peito
  evasivo (T000246–T000248), tesouro e renda do domínio nunca mostrados (T000178–T000254), traço do corpo e do desejo
  tirado do ofício (T000238, T000249, T000257), o peito de toda NPC medido pela mão de um homem (T000238–T000259), menu
  em que o jogador escreve tudo (T000259) e o turno composto parado antes da metade (T000259)** · **leva 123**
  (c1a7cbce, 58e37726). Partes E, B, F, B2, B, C e D do nº 39; os peitos das 8 fichas pela Parte G3 (a Greta é a única
  que guarda a mão). Conferido pelo Designer em 2026-11-09 (`design/recado-dev.md`).

- 2026-11-09 · recado nº 39 do Designer (dante T000246–T000259; autor) · **[DEV] idade e altura, retrato sem padrão,
  menu, turno composto, recompensa no turno do feito, 🏛️, o corpo contra o 💗 e a Parte G na dante** · **leva 123**
  (c1a7cbce, 4abe1cbf, b0258844, 58e37726). A–F, H e I no commit c1a7cbce (trocas de texto: −313 bytes, como o Designer
  mediu). `races.json#stature` (decisão do autor: faixa por raça e sexo, terço pela palavra do build, aparente adulta
  20–35). G pelo turno `meta.retcon` T000261 da dante (autorização única): G1 Magda pela tabela, K2113–K2118 retirados e
  refeitos (K2205–K2210), errata do T000259 (idade, cabelo, boca, peito, "quatorze anos" duas vezes, o evento E000480; as
  linhas 🎲 💗 🌹 ficam, com a troca anotada) e do T000260 ("boca fina"); G2 Greta SIM; G3 os 7 peitos pela tabela; G4
  altura em 19 fichas (não 16: Hans, Marta e Otto também; o 20º da conta antiga era Dante, sem `build`) e `apparent_age`
  em Ilse 30, Sena 24, Tália 21 e Vera 21, pelo dado (D000328–D000350); nenhuma altura estava na prosa. G5: `validate`
  limpo; avisos da Parte B sobre as 8 fichas: 6 (`CHEST_COMPARISON_COMMON` «cm» em Elin, Lotte e Magda;
  `PORTRAIT_OFFICE` Gunda «cobre» e Liesel «palha», de campos fora da tabela; `TASTE_WORD_BARE` no build novo da Magda,
  sem comparação), e 3 `DESIRE_BODY_MISMATCH` de fichas SIM fora do recado (Irma, Tália, Vera, sem a palavra do gosto).
  Medido: a recompensa no turno do feito (`FEAT_REWARD_MISSING`) recusaria 15 dos 16 turnos com feito das duas mesas.

- 2026-11-09 · dante_silbern T000246 (autor) · **[DEV] a magia nomeada pelo jogador saiu sem o nome na boca de Dante** ·
  **leva 123**. Causa medida: 31 de 32 casts do PC com voz na dante não gravavam poder herdado, e o `POWER_NAME_UNSAID` só
  olhava o `heritage_power`. Agora o cast do PC com voz leva `--nome "<nome>"`, `--power` ou `--sem-nome "<motivo>"`
  (`CAST_NO_NAME`, no `cast --turn` e no apply), e o nome vai à boca fora das linhas de procedência
  (`magic.json#speaking.name_said`). O poder herdado do PC também cobra o nome sem gesto que o diga (o Schatten), com o
  `--sem-nome` de válvula; o de NPC segue a regra do recado nº 34. Teste novo em `tests/test_heritage.py` (reprova no
  código antigo); os antigos que conjuravam sem nome ganharam o nome na prosa ou o `--sem-nome`.

- 2026-11-09 · dante_silbern T000255 (autor) · **[DEV] o autor não conseguia trocar o `desire_match`** · **leva 123**.
  `apply_narrative.author_override`: num `meta.retcon`, `op set` no caminho exato (`profile.desire_match`,
  `profile.pc_interest`, `profile.temperament`, `profile.guard`) com reason `retcon:autor:<motivo>` e valor da tabela da
  regra grava a troca; o dado fica no dice/log e a troca no ledger (`social.json#pc_desire.author_override`). Valor fora da
  tabela: `AUTHOR_OVERRIDE_VALUE`. Sem o reason do autor ou fora do retcon, os três `*_ROLL_OVERRIDE` seguem recusando.
  Testes em `test_relationships`, `test_npc_interest` e `test_temperament_traits`.

- 2026-11-09 · dante_silbern T000249, T000252 (autor) · **[DEV] o corpo contradiz o 💗, e a linha não chega ao jogador**
  · **leva 123**. (1) `DESIRE_BODY_MISMATCH`: a ficha nova ou tocada com `desire_match` NÃO ou NÃO (excepcional) não leva
  o rótulo do gosto (`profile.desire.taste_words`) no corpo; recusa já no `turn add`. Medido: das 23 fichas com o dado, só
  a Greta cai. O lado SIM ficou ao Designer (decisão do autor, 2026-11-09: 5 de 8 fichas SIM da dante dizem o gosto sem o
  rótulo literal, e exigi-lo robotizaria). (2) `DESIRE_LINE_UNSHOWN`: no primeiro turno narrado de jogo em que a NPC com
  o dado está em cena, a narração traz a linha 💗 dela (pelo id ou por uma palavra do nome), uma vez por NPC. Medido: 17
  de 23 nunca a mostraram; na cena viva da dante, Anke, Frida, Greta, Gunda e Lotte a pedem no próximo turno narrado.
  Teste novo em `tests/test_relationships.py`.

- 2026-11-09 · dante_silbern T000246, T000251, T000254 (autor) · **[DEV] adesão de multidão sem regra (1d6 numa praça de
  2.100)** · **leva 123**. A regra já existia (`social.json#recruitment_call`, AD&D 2e DMG), sem comando e com teto de
  1.000. Decisão do autor (2026-11-09, pop-up): `engine crowd <c> --local --pede [--incentivo] [--alcance] [--quem]`
  dá os adultos do lugar (`population` ou `cadastro.populacao` × `adult_share` 0,6; Russell, poll tax de 1377) × (o % do
  pedido + 1d10% de incentivo + o mod de CAR de quem chama). O `roll` cujo `--why` cita um lugar com população e cujo
  teto fica abaixo de 1% dos adultos é recusado (`CROWD_SCALE`). Replay nas duas mesas: recusa as 2 rolagens do achado e
  nenhuma das outras 416. Freixo, Dante com CAR efetivo 30: 252 sem incentivo, 265–378 com (o T000254 deu ~300). Teste
  novo em `tests/test_crowd.py`.

- 2026-11-09 · dante_silbern T000259 (autor) · **[DEV] rumor levava 90 dias para o reino e o mesmo para o próprio Vale**
  · **leva 123**. Causa: o `territorio` contava como reino (90 dias) qualquer que fosse o tamanho, os povoados irmãos não
  entravam no alcance e as rotas não contavam. Decisão do autor (2026-11-09, pop-up, "peso + vizinhança"): o feudo e o
  território até 2.000 km² ouvem em 2 dias, e os povoados dele também; a rota gravada (do local ou de
  `travel.json#routes`) leva o rumor de cada povoado da cadeia pelos dias dela; região 20, reino 45, continente 180; o
  peso (`turn add rumor --peso notavel|extraordinario`) divide o prazo por 2 ou 4, mínimo 1 dia, e fica no rumor
  (`weight`; refazer com outro peso num `meta.retcon`). Freixo extraordinário: Vale e os cinco povoados em 1 dia, Asura
  em 12. Fontes: mensageiros reais ingleses 50–55 km/dia no circuito e ~120 no urgente (a morte de Eduardo I em 1307
  chegou a Londres a ~75 milhas/dia), correio da Ordem Teutônica 70–80 km/dia, Ragusa–Constantinopla ~1.200 km em até 30
  dias ([florilegium.org](https://florilegium.org/files/COMMERCE/Messengers-art.html),
  [Jiazhu Hu, St Andrews 2017](https://www.medievalists.net/2017/11/messengers-later-medieval-england/),
  [Cambridge, Historical Journal](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/084ECC49975A2AE8E47EA1D92EEA7954/S0018246X2400058Xa.pdf/venetian-control-of-information-flows-with-constantinople-and-the-soft-power-of-a-renaissance-state.pdf),
  [historyrise.com](https://historyrise.com/article/the-development-of-medieval-german-postal-systems-and-communication/)).
  O eco do feito ficou em 7 dias (`victory_echo.days`, que citava o prazo antigo). Ars só entra no alcance de Freixo com a
  rota gravada. Testes em `tests/test_world_tick.py` (o antigo dos 90 dias atualizado).

- 2026-11-09 · dante_silbern T000243 (Mestre) · **[DEV] TIME_LABEL_CLOCK em falso: "manhã do dia 23, … com a grande mesa
  anunciada para o entardecer" às 10:21** · **leva 122**. Causa: `calendar.period_in` escolhia o nome de período mais
  longo do texto ("entardecer" vence "manhã"), não o que abre o rótulo. Agora vale o primeiro que aparece (no mesmo ponto,
  o mais longo: "tarde da noite" segue antes de "tarde"), e no rótulo da cena (`label_mismatch`, `outside_period`) o
  período depois de "para o/a" (compromisso) não conta; "antes do amanhecer" continua contando (é a hora da cena na
  klein T000128, e o "antes/até" foi medido e deixado de fora por isso). O agendado (`SCHEDULED_NO_TIME`) segue lendo o
  "para o entardecer" da descrição. Medido nas duas mesas: de 240 rótulos, 339 começos de situação e 54 agendados, só o
  T000243 muda de leitura. Teste novo em `tests/test_world_tick.py` (reprova no código antigo).

- 2026-11-09 · dante_silbern T000241 (autor) · **[DEV] o 🌹 da leva 120 rolou temperamento e guarda para Gerard, Rolf e
  Pernida (homens; Pernida andrógino e sem sexo) e pediu `profile.fetish` à Pernida** · **leva 121**. Decisões do autor:
  «como meu personagem não tem romance com homens, os homens não deveriam rolar» e «para homens não deveria sair tímida, e
  sim tímido». Responde à pergunta do achado (só com quem pode ter romance com o PC) e desfaz a divergência da leva 120
  («rola para todo sexo»). `oracle.temperament_applies` exige o sexo no `profile.desire.attracted_to` do PC (sem desire,
  ninguém rola, como o `npc_interest` da leva 114); o filtro vale no turn add, no turn new, no 🫂 e no `TEMPERAMENT_LINE`.
  `social.json#npc_temperament.forms` (rótulo por gênero gramatical, `profile.sex` ou `profile.grammatical_gender`; os ids
  gravados não mudam) e `opens[].state_m`; o 🌹 e o 🫂 dizem «curioso», «tímido», «inteiro», e o 🫂 diz «com ela» para PC
  mulher. `TEMPERAMENT_OFF_RULE` (aviso do validate) na ficha fora da regra que tem os campos; o apply aceita `op remove`
  deles só nessa ficha e recusa gravá-los de novo (`TEMPERAMENT_ROLL_OVERRIDE`). Medido na cópia da dante de agora: 3
  avisos (Gerard, Pernida, Rolf), a Frida fica; o OOC de 7 `op remove` (meta.config) passa e zera os avisos. Klein: sem
  `profile.desire`, nada rola (o item 2 do OOC 120 da klein foi reescrito). Testes: 3 novos em
  `tests/test_temperament_traits.py` (reprovam no código antigo) e os antigos com o PC homem que deseja mulheres.

- 2026-11-08 · dante_silbern (autor) · **[Design] o retrato do gosto ficou robotizado** · **recado nº 38, leva 120**. Respondido pelas Partes B e C: as quatro perguntas no `profile.chest` (tamanho e aréolas com comparação), o `TASTE_WORD_REPEAT` na prosa, as famílias de traço sem exemplo literal (a recusa sugere as duas menos usadas), o `PORTRAIT_COMMON` e as trocas de texto do retrato (sai "a roupa que cede ou repuxa" e os exemplos da prosa). Conferido pelo Designer: diff contra o recado e test_temperament_traits 10, test_narration 44 e test_consequence_lines 6 passando. A medir numa sessão da dante.
- 2026-11-08 · recado nº 38 do Designer (dante T000240; autor) · **[DEV] a palavra do gosto volta, o peito pelas quatro
  perguntas, o traço único por famílias, o temperamento e a guarda de cada NPC** · **leva 120**. Responde ao [DEV] do
  TASTE_WORD (T000240). A: `TASTE_WORD` sai; `TASTE_WORD_BARE` recusa na ficha nova ou tocada a frase com o rótulo sem
  comparação (o detector do tamanho, `portrait.comparison`: «do tamanho de», «maior que», a medida, a mão que enche), e
  `TASTE_WORD_REPEAT` recusa na prosa o rótulo duas vezes para a mesma pessoa no turno ou nas últimas 3 aparições dela
  (`social.json#taste_repeat`). A pessoa é a do sexo do `attracted_to` cuja ficha mais casa com o parágrafo do rótulo (o
  nome no parágrafo vale 5 palavras): pelo nome mais próximo, os dois do T140 caíam no Aden (a Tália entra sem nome) e o
  do T176 no Gerard; pela ficha, 13 de 13. Medido: a janela de 3 deixa o T140 e o T217 e pega o T141 (Tália e Irma), T143, T144, T218
  e T219, como o recado, e também o T176 (Frida, 3 aparições depois do T171); a de 2 deixava o T144; a de 6 pegava o T193 e
  o T217. Na ficha: as 8 frases do rótulo nas 5 fichas do gosto antes do T000240 tinham adjetivo e nenhuma comparação (a
  régua «pelo menos uma forma» não pegaria nenhuma; esta pega as 8). B: `profile.chest {shape, size, areolae, nipples}` ao
  lado do `profile.body` (que segue prosa livre); `BODY_MISSING` cobra o campo vazio e o tamanho sem comparação no `size`
  **e nas `areolae`** (divergência: o recado pedia o tamanho; o autor perguntou da aréola, e «largas e redondas» saía em 4 de
  5 fichas); recusa na ficha nova e na tocada, aviso na que aparece; o `body_says` (aréol, mamil no body) sai, o chest o
  cobre. Nada de lista de palavras proibidas. C: `portrait.trait_families` (12 famílias com a pergunta e o padrão; sem
  exemplo literal) e `portrait.trait_families.images`; a recusa do `PORTRAIT_MARKS`, o aviso do apply e o do validate
  mostram as 2 famílias menos usadas na mesa (a aréola e a intimidade ficam fora da sugestão das marcas: o chest cobre uma,
  a outra não vai à ficha antes da cena); as 2 marcas da mesma família são recusadas na ficha nova (na dante, 1 de 19: a
  Grete, calo e queimadura). `PORTRAIT_COMMON` (aviso, ficha nova ou com as marcas tocadas): a imagem em mais de 1/4 das
  fichas com marcas (marks e body: cicatriz 10 de 19, sarda 6, como o recado mediu) e a ficha cujas marcas saem **todas**
  de famílias acima de 1/4 (divergência: «qualquer marca em família acima de 1/4» avisaria 18 de 19 fichas da dante,
  marca da vida 89%, cabelo e rosto 73%, adorno 52%, pele 42%); mesa com menos de 8 fichas com marcas não conta (a klein
  tem 0). C2 sem código próprio: o traço da ficha do gosto sai das 2 marcas de famílias diferentes e do chest. D:
  `social.json#npc_temperament` (7 temperamentos, a guarda 64/12/12/12, os 3 pares proibidos com a tabela redistribuída:
  1d88, a escada de vínculo); o dado no turn add que cria e, na ficha antiga, no turn new ou turn add que a põe na cena com
  o PC (como o `pc_interest`), no dice/log (`kind temperament`) e em `profile.temperament`/`profile.guard`;
  `TEMPERAMENT_ROLL_OVERRIDE`; `TEMPERAMENT_LINE` (guarda sem `profile.guard_line`, fetiche sem `profile.fetish`) pendente no
  turn add e recusa no apply; o 🌹 no turn new e no turn add; o 🫂 mostra «guarda tímida: abrindo com ele, vínculo 3 (…)».
  Divergências: a ficha criada sem o turn add (sem dado) não é recusada, rola na primeira cena com o PC; o turno meta (o
  OOC de mesa) não cobra a linha, que fica cobrada no ponto de uso, a cena com desejo de quem não a tem; «já teve cena
  íntima» = `content_participants` de turno aplicado com intimidade ou sexual, e o 🫂 pede o temperamento pela história;
  rola para todo sexo (o texto não supõe «ela»). As seis trocas de texto do recado entraram como estão (taste_words com os
  dois códigos no lugar de «uma vez por pessoa no mesmo trecho»). Simulado numa cópia da dante: a Frida pede o temperamento
  pela história; Gerard libido alta com 1d88 (sem o pouco interesse); o rótulo duas vezes para a Frida no mesmo turno
  recusa, uma vez passa. Fica para medir numa sessão: a proporção do dado nas NPCs novas e as famílias das fichas novas.

- 2026-11-08 · recado nº 37 do Designer (dante T000222, T000225, T000228, T000230–T000231; autor) · **[DEV] a linha de
  consequência, o tema que a lei do lugar proíbe, a outra face do 🌑 e o ecchi, o rótulo do gosto, a página seguinte** ·
  **leva 119**. A: `CONSEQUENCE_LINE` no apply (vínculo de NPC para o PC que muda sem a linha 🤝 com o primeiro nome, a
  recusa traz a linha pronta com os nomes de `bond_levels`; cast do PC com custo sem 💧, com a mana do primeiro antes ao
  último depois). O cast de NPC não pede linha (0 turnos com cast só de NPC nas duas mesas). O turno `meta.*` avisa
  `BOND_CHANGED` com o 🤝, e a skill `rpg-end-session` (passo 6) o mostra. B: `theme_holders` pula o fato retratado;
  `clean_world.themes.<t>.law` liga o tema ao `laws.json` e, onde o `law_status` do lugar diz crime, a cena não conta para
  esse tema; a lei `dominio:` vale na capital e nos povoados do `sentimento` (`domain_places`); a 📎 da primeira cena num
  domínio do PC sai no `turn new` e no `turn add` que põe a cena lá (`domain_first_scene`); o `tail` do 🌑 diz "nem o que
  tratado ou decisão aplicada já resolveu". C: cinco temas com `faces` e o `ecchi` (`after_scenes` 10, `zero_by_flags`);
  o tema fora do config vale `present`; um 🌑 por cena (vence o mais atrasado, empate pela ordem das regras, o resto em
  `theme_due` para a cena seguinte); a face sai em rodízio (`theme_face`) só sem portador no estado. Padrões medidos nas
  duas mesas e corrigidos: `dote\b` casava com "sacerdote" e o dote nobre, `\bfurt` com a perícia Furtividade das linhas
  🎲, "tosse" com a tosse de riso, e os nomes de raça (superd, meio-elfa, mestiço) contavam como preconceito. D:
  `profile.desire.taste_words`; `TASTE_WORD` recusa a ficha de outro que o lote toca (build, body, outfit) e a prosa, e o
  validate avisa a ficha velha; `TASTE_WORDS_MISSING` quando há taste; o recap e o 💗 dizem "nunca a palavra". E e as
  trocas de texto: narration.md −23 bytes, content.md −15, a skill −3, como o recado. OOC da dante (B6, D4) e da klein em
  `dev/ooc-pendente.md`. Visto e não mudado: "mata" (a floresta) casa com a violência, 3 turnos por mesa.

- 2026-11-08 · dante_silbern/T000231–T000234 · **[DEV] recompensa esquecida até o jogador cobrar; o feito público sem
  `feat`; o tratado sem agenda** · **leva 118**. Causa: `rewards_due` só cobra depois de 7 dias ou 10 turnos de cena, e o
  `session review` não olhava recompensa; a sessão S0005 fechou com o feito S sem proposta. Feito: `rewards_due(early=True)`
  e a linha 🎁 do `session review` (todo feito nascido na sessão sem recompensa no rank nem entrega marcada, mesmo no
  prazo); `feat_undecided` (`rules/social.json#victory_echo.unmarked`: `public_summary`, testemunhas, o PC em actors,
  importância ≥ 7, `feat` em branco, sem `reward_of`) dá `FEAT_UNMARKED` no apply e no validate até `feat` true ou false.
  Medido: dante 3 (E000259, a chuva de Ars que o jogador disse que não conta; E000374 e E000378, a entrega das wyverns do
  feito E000370), klein 0 (os eventos antigos não têm `public_summary`; só com importância ≥ 7 seriam 27 de ruído).
  Escolha do autor (pop-up, a recomendada): `tratados[].obrigacoes` [{quem, o_que, schedule | sem_prazo}]
  (`rules/domain.json#treaty_obligations`): tratado novo sem a lista recusa (`TREATY_OBLIGATIONS`), o antigo avisa, e o
  `schedule` tem de existir (`REF`). OOC da dante conferido numa cópia (os 3 avisos e o do tratado zeram). A parte
  [Design] (propor a recompensa no turno do feito) fica em `dev/achados.md`. Também: `dev/session-handoff.md` de 97 para
  6 KB (o diário das levas 1–110 fica no git, `d01afbed`).
- 2026-11-08 · dante_silbern/T000228 (desfeito no T000229, refeito no T000230) · **[Design] quadro de fundo que contradiz o
  estado e vira gancho (a servidão de Freixo depois do perdão do tratado)** · **respondido pelo Designer: recado nº 37,
  Parte B** (`design/recado-dev.md`, ainda não enviado ao DEV). Medido: o tratado estava na ficha do domínio, mas o
  `consulted` do T000228 está vazio; o SCH0018 e o F0083 ligavam a soltura ao arauto do dia 43, e o cursor copiou isso; o
  `theme_holders` não filtra `retracted` (hoje F0105 e F0106 são os dois primeiros portadores em Freixo); a lei de domínio
  só cobre a capital. Decidido pelo autor: o Lichtreich nunca foi escravista (lei do domínio, gravada por OOC); onde a lei
  do lugar faz do tema um crime (Milis, confirmado pelo autor, ou lei da mesa), a cena não conta para o 🌑; a 📎 da
  primeira cena no domínio (problemas abertos e tratados com data); o contador não se devolve no retcon. Recusado: op para
  encerrar fato resolvido (o F0083 não estava entre os 3 portadores do 🌑).
- 2026-11-08 · dante_silbern/T000225 e T000222 · **[Design] a mudança de vínculo sem linha na prosa, e o menu que pôs no PC a
  decisão do Gerard (a ombreira)** · **respondidos pelo Designer: recado nº 37** (`design/recado-dev.md`, ainda não enviado
  ao DEV). Medido: a §6.3 já manda a linha de consequência e nada a confere (klein 6 subidas no turno, 0 linhas; o 💧 falta
  em 10 de 28 turnos com cast); as outras subidas estão em turnos `meta.session`, sem prosa. Decidido pelo autor: uma
  conferência só no apply (🤝 de `inc` no `bond`, 💧 de cast, a linha pronta na mensagem; o "fica" não pede), as 🤝 da
  revisão no fechamento, e o menu só por regra de texto (102 opções de aceitar/deixar/mandar em 341 menus, 1 errada:
  um aviso erraria ~100 para acertar 1).
- 2026-11-08 · dante_silbern/T000225 · **[DEV] o vínculo não anda no turno (só o /salvar lembrava) e o 🫂 não mostrava
  o nível com o PC** · **leva 117**. Medido nas duas mesas (cena = dia e lugar de um turno de jogo com o NPC e o PC na
  cena): sem revisão, dante até 11 cenas (Aden), Gerard e Pernida 9, Rolf 7, Frida e Hilda 6; klein até 10 (Apeiron).
  Recusas que o limiar daria no histórico (~228 turnos cada): 3 cenas = dante 40, klein 25; 4 = 25 e 10; 5 = 15 e 6.
  Feito: `rules/social.json#bond_review` (`scenes` 4, com a medida e a régua: Persona, Monsterhearts e Masks revisam
  por cena; a fase de inverno do Pendragon é o modelo do session review, que falha em sessão longa);
  `engine/world.py#bond_scenes` (deriva dos turnos as cenas desde a última revisão: op na aresta para o PC que toca
  `bond` ou `history`, ou o `turn` da última linha) e `bond_reviewed`; o 🫂 do `turn new` abre a linha "com o PC" com
  `vínculo N (nome) · revisto T… · N cena(s) desde` e, no limiar, "revise neste turno"; `BOND_STALE` no apply (depois
  da cena: quem está nela no fim do turno) até a linha em `history` no mesmo turno (change 0 = fica, ±1 com o inc).
  **Crítica:** o `last_scene` que o achado pedia para o apply preencher não entrou: nenhum código o lê (já fechado sem
  código antes) e gravar em toda aresta a cada turno é estado duplicado; a última cena sai dos turnos e o
  `state_format.md` o marca como legado. O `wants` da aresta não ganhou trava: a revisão pede o porquê, e o
  `NPC_WANTS_UNCHECKED` cobre o que o NPC quer. Testes: `BondReviewTest` em `test_family.py` (reprovam no código
  antigo e passam); o fixture ganhou `review_bonds` (o Bruno anda com a Ana sem revisão).
- 2026-11-08 · dante_silbern/T000225 · **[DEV] avisos do Mestre que só saíam no `validate` (`TRAJECTORY_MISSING`,
  `UNUSED_TRAIT`, sequência parada)** · **leva 117**. (1) `TRAJECTORY_DUE`: o NPC com vínculo ≥
  `cast_rotation.bond_at_least` na aresta dele para o PC decide com a trajetória `{procura, evita, oferece}` ou "não
  definida", ou a decisão recusa (o aviso dizia "na próxima decisão dele" e nada cobrava; hoje dante Hans e Marta,
  klein 12 NPCs, uma recusa por NPC). (2) `UNUSED_TRAIT` era quase sempre falso: o `last_relevant_turn` só se marcava
  à mão (dante 4 vezes em 227 turnos, klein 9) e o Vislumbre que a prosa nomeou 7 vezes seguia "nunca usado". O apply
  agora grava `last_relevant_turn` do traço do PC que a narração ou a resolução nomeia (nome, nome antes de "(" ou ":",
  o dos parênteses, aliases; o nome que serve a dois traços fica de fora, e o que vem depois do ":" também, porque
  descreve e marcaria qualquer cena) ou que o turno cita como `trait:<id>`. Medido no histórico: dante de 5 avisos
  para 3, e os 3 são sinal real (Grimório da Alma, Blut Arterie e Mestre de Todas as Artes nunca aparecem na prosa);
  klein, Seis Olhos de 5 marcações à mão para 70. **Crítica:** o 📏 "quando a cena toca o domínio do traço" não entrou:
  casar assunto com a fala é o mesmo detector do 📇, medido em 32% de acerto (o autor pediu ≥ 80%); com o campo
  agora verdadeiro, o `validate` do começo e do fim da sessão basta para o uso por arco (SM XI-4). (3) A sequência
  parada não precisava de nada: o `NPC_STATIC` já avisa no apply depois de `static_after` decisões (decisão do autor de
  2026-10-23 de manter aviso). Testes: `test_bond_npc_decision_writes_the_trajectory` e
  `test_trait_named_in_the_scene_marks_its_last_turn` (reprovam no código antigo e passam).

- 2026-11-08 · dante_silbern/T000218 · **[DEV] recado nº 36 do Designer: o corpo sob a roupa (aréolas e mamilos) e a
  exposição em parte com flag** · **leva 116**. Medido antes (disco ao vivo, dante no T000220): o detector estreito
  (`aréol`, `mamil`, `seios nus`) acha 3 turnos de 439 aplicados (dante 216, klein 223), e só o T000218 sem flag do
  corpo; o `BODY_MISSING` cobraria na dante 18 de 19 adultas (17 sem `body`; a Hilda sem aréola; a Frida já passa,
  porque o T000219 gravou um `body` completo) e na klein 0 de 21 (o Klein não tem `profile.desire`). Feito:
  `rules/narration.json#portrait` com o slot `sob_a_roupa`, `body_says` (`aréol`, `mamil`) e a troca J
  (`source` enxuto, `rule` com `BODY_MISSING`; o `applies_to` sem o ponteiro de código: portrait −14 bytes);
  `engine/validate.py#body_missing`, a recusa na NPC nova do `attracted_to` sem `body` (no `_check_build`, na mesma
  volta do `PORTRAIT_MARKS`/`OUTFIT_MISSING`) e o aviso no apply e no validate para a ficha antiga em cena ou na prosa
  sem `body` ou sem os radicais; a flag `exposicao`, que entra na trava de idade e corpo (`CONTENT_POLICY`) e no
  `BODY_UNDESCRIBED` de quem se expõe, sem consentimento, vínculo nem `DESIRE_SILENT` (a chuva não é cena de desejo),
  e no `BODY_SHOWN` só com o piso de 3 palavras; `EXPOSURE_UNFLAGGED` (`scene_altitude.exposure_words`, fora do turno
  meta). **Crítica com medida, aplicada:** o T000218 tinha `targets []` e `mentions []`; com `exposicao` e sem dizer
  quem, a trava conferiria só o PC, e quem estivesse só em `exposed` nunca passava pela idade. Por isso quem está em
  `exposed` agora passa pela trava (também na `nudez`; o consentimento segue com os de antes), e `exposicao` sem
  `exposed`, `targets` nem `content_participants` recusa (`EXPOSURE_UNFLAGGED`). Trocas N (−9 bytes), S1 (−3) e S2 (−3)
  como no recado; `scene_altitude` +148 bytes (a lista e o código no `body_shown_note`, que o `engine rules
  EXPOSURE_UNFLAGGED` acha). Testes: `test_npc_of_the_pc_desire_is_born_with_the_body_under_the_clothes`,
  `test_partial_exposure_in_the_prose_needs_its_flag`, `test_partial_exposure_shows_the_part_from_the_sheet_without_the_catalog`
  e `test_partial_exposure_runs_the_age_lock_and_needs_the_body` (reprovam no 19b1f3f3 e passam); o fixture ganhou
  `BODY` para as mesas de teste com `desire`. Replay do T000218 e simulação jogada numa cópia da dante em
  `arquivo/playtest:dev/playtest/leva116/` (feitos antes de o autor tirá-los do recado por custo; o replay achou a brecha acima). A
  suíte: 818 testes, só o link `.claude/skills` do worktree falha (ambiente). OOC da dante em `dev/ooc-pendente.md` (Frida: tirar as aréolas e os mamilos do `build`;
  Hilda: as aréolas no `body`).
- 2026-11-08 · dante_silbern/T000218 (OOC do jogador) · **[Design] nenhuma ficha de adulta tem aréolas nem mamilos** ·
  **respondido pelo Designer (recado nº 36)**. Medido: o Mestre gravou o corpo da Frida no `build`, que é o corpo
  vestido; a `narration.md` §5 manda o corpo sob a roupa para o `appearance`, e o schema, para o `body`; na dante, 18 de
  19 adultas não têm `body`, e os 4 `body` das duas mesas não têm aréola ou mamilo; o T000218 tinha `content_flags: []`,
  então a trava de idade não rodou; o detector estreito (`aréola`, `mamilo`, `seios nus`) acha 1 de 431 turnos, sem
  falso positivo. Decisões do autor: o `profile.body` com o slot do peito; nasce na NPC do `attracted_to` do PC; e a
  flag `exposicao`. O que é do engine segue como [DEV] em `dev/achados.md`.

- 2026-11-08 · dante_silbern/T000215 · **[DEV] `set events[0].public "<texto>"` gravou a chave solta `public` no evento
  (a do formato é `public_summary`); o `apply` passou calado e o `drop` não a tirava** · **leva 115**. Causa: o `set`
  do montador escreve qualquer caminho, o `--extra` do `event` também, e o `apply` copia o evento inteiro ao ledger (o
  fato, o rumor e a decisão descartam calados o que não conhecem). Medido nas duas mesas (448 turnos): fora do formato
  só esse `public` e o `source` de 7 fatos da klein (T000183–T000200, quem fixou o fato; o `apply` o descartava).
  Feito (micro + macro): `engine/apply.py#PIECE_KEYS` lista as chaves de `events`, `facts`, `rumors`,
  `knowledge_changes` (e o `item`), `npc_decisions` e `state_changes` (do `docs/state_format.md`, do montador e do que
  o engine lê); a de fora recusa no `apply` (`SCHEMA`, com o nome certo: parecido pelo difflib, ou o medido, `source`
  do fato → `by`) e na linha do `set <pedaço>[n].<chave>` (`BAD_PIECE`); `drop <campo>[n].<chave>` tira a chave (sem
  renumerar o `@n`); o `WHERE` do montador acha `rumors[n]`. Teste
  `test_unknown_piece_key_refuses_and_drop_takes_a_key_out` (reprova no bdc7d9b3, passa). O E000413 (T000215) já tem
  também o `public_summary` certo, com o mesmo texto: o `public` fica no ledger como cópia inerte, sem retcon.
- 2026-11-08 · recado nº 35 do Designer (queixa do autor: nenhuma NPC quer o PC nem toma atitude) · **[Design]
  interesse da NPC pelo PC, `stance`, trajetória com forma e `topics` no uso** · **leva 114**. Medido antes (cópias do
  disco): rolam dante 10 fichas antigas, klein 0 (o Klein não tem `profile.desire`); `dramatica` com o PC 0 (o
  `linked_npcs` exclui o PC no código); `topics` recusaria dante 7 de 209 turnos (4 fichas), klein 78 de 223 (9 fichas);
  trajetória em forma 0 nas duas. Feito: `rules/social.json#npc_interest` (faixas do CAR efetivo; abaixo de 8,
  quase_impossivel; fração 4 e 3 no topo; leitura 2) e `#npc_stance`; o dado em `engine/oracle.py#interest_roll`, no
  create do `turn add` e, na ficha antiga em cena com o PC, no `turn new`/`turn add` (`turns.interest_ops`), com a linha
  💞; `INTEREST_ROLL_OVERRIDE`; quer/segura pedem `trajectory.procura`/`evita` no turno do dado
  (`INTEREST_NO_TRAJECTORY`, pendente no lote); a que quer entra no ciclo de iniciativa e tem `procura_pc` sem vínculo;
  `npc --stance` (`STANCE_UNKNOWN`, `STANCE_NO_REACTION`, `agent_state.stance_vs_pc`) abre o `dramatica` com o PC, que
  também abre com aresta dela cold/hostile; `STANCE_MISSING` recusa na NPC nova e avisa na antiga em cena; o 🫂 traz
  "com o PC" (interesse, stance, trajetória); `TRAJECTORY_SHAPE` recusa o texto solto novo e o `TRAJECTORY_MISSING`
  avisa o antigo; `NPC_NO_TOPICS` recusa quem pesa com o PC. `npc_conduct.md` −31 bytes. Testes:
  `tests/test_npc_interest.py` (9, reprovam no 689c46eb e passam); suíte 812, só o link `.claude/skills` do worktree
  falha. Sandbox antes e depois: `arquivo/playtest:dev/playtest/leva114/` (Ilka quer com CAR 30; Saphra teme e o `dramatica` com o PC
  sai 36 em 100 dias; Wanda rola na ficha antiga, nem nota). OOC das duas mesas em `dev/ooc-pendente.md`. Divergências
  aceitas pelo Designer: o "quer" se prova pela trajetória (não por "intenção sobre o PC", que pediria ler prosa); a
  klein precisa que o jogador declare o desire. O d100 = 94 sete vezes no sandbox do Designer: no log inteiro (184
  d100), o 94 sai 7 e o 51 sai 6, o esperado do acaso; o engine usa `secrets.SystemRandom` sem semente; sem causa.
  **Ajuste da conferência do Designer** (a reação não tinha fim: a Saphra ficava no sorteio do `dramatica` com o PC para
  sempre): `stance_vs_pc` grava o dia e expira em `npc_initiative.discovery_days` (30) sem reação nova pela mesma linha;
  cai se a linha sai da `profile.stance` ou com `--stance admira` voltada ao PC depois. Teste `test_the_reaction_ends`
  (reprova no 2e2e252f, passa); replay em `arquivo/playtest:dev/playtest/leva114/poder_dante_depois.md`: 36 em 100 no dia +30, 0 no +31.
- 2026-11-08 · proposta do Dev ao fechar a leva 112, medição pedida pelo autor · **[DEV] o `oracle` e o `check` pegariam,
  no ponto de uso, o erro que a regra tinha de evitar?** · **leva 113, só medida, nada ligado**. **Oráculo**
  (`arquivo/playtest:dev/playtest/leva113/medir_oraculo.py`): detector candidato rodado em 169 chamadas das duas mesas (155 do campo
  `oracle` + 14 roladas à parte e gravadas só como fato "… → SIM"), com o estado de antes do turno (fatos e eventos
  pelo `assigned`): (a) fato ou evento anterior com N+ palavras de conteúdo em comum ("o estado já diz"); (b) o 📇 do
  índice para a pergunta. Dos 4 erros de oráculo, o estado respondia **1** (klein T000116: o F0071 repetiu o F0062 do
  T000104, 9 palavras em comum, pego de N=5 a N=9); os outros 3 não têm resposta em arquivo nenhum (conferido: nenhuma
  regra diz o horário da guilda, dante T000009, nem se há taverna-bordel numa rua, klein T000223, onde o `adult_venue`
  é marca de local; klein T000143 foi pescaria de novidade). Ruído de (a): N=5 acende em 41, N=7 em 6 (2 úteis, ambos
  T000116; 4 de palavra parecida, como o livro-caixa da guilda contra o da Casa Caelwyn), N=9 em 2 (1 útil). (b) acende
  em 100 de 169 e não pega nenhum. Teto: 1 de 4 (25%) contra a meta de 80%. **Check:** 2 erros de CD em 82 rolagens
  (dante T000037, percepção contra o mundo com a CD A do contrato; klein T000093, Intimidação sem ninguém resistindo):
  no dado gravado os dois são iguais às rolagens certas (forma, CD e procedência normais); o único sinal é o
  `purpose` do T000093 ("não como ameaça"), um caso só, e regra de um caso é sob medida. **Leitura:** os erros de
  oráculo e de CD são de escolha do Mestre (perguntar o que devia só estabelecer, rolar o que não tem oposição), do
  mesmo tipo dos de condução: o engine não tem o dado que os separa. Não ligado, sem código e sem teste novo. A leva
  112 corrigida no mesmo commit: o erro do oráculo da klein é do T000116 (`meta.ledger`), não do T000114.

- 2026-11-08 · escolha do autor no fim da leva 111 · **[DEV] a regra chegaria pelo `--type` do turno no `turn new`?**
  · **leva 112, só medida, nada ligado**. Gabarito: os 36 erros reais das duas mesas com regra no índice (retcons e
  "Correções da mesa" do DNA; 23 da dante, a mesa que roda), cada um com o tipo que o Mestre declarou no turno que
  errou e as situações de `rules/index.json` que o teriam evitado (`arquivo/playtest:dev/playtest/leva112/medir_tipo.py`). Mapa
  prefixo do tipo → até K situações: **teto** (ajustado no próprio gabarito) K=1 14/36, K=2 20/36, K=3 24/36 (67%;
  dante 17/23, 74%); **deixa-um-fora** (honesto) 1, 4 e 4 de 36 (11%). Meta ≥ 80%: não chega nem no teto. Causa:
  `social.*` tem 18 dos 36 erros e precisaria de 25 situações diferentes (corpo, voz do NPC, eco, cânone, menu…); o
  tipo diz "conversa", não o assunto. E o ruído: o 📇 de `social` sairia em 198 turnos (101 da dante) para pegar 7.
  O tipo também é livre (55 diferentes nas duas mesas: `social.talk`/`social.conversa`, `travel.*`/`explore.travel`).
  A regra mais repetida no gabarito é o oráculo (4: dante T000009, klein T000116, T000143, T000223): leva 113.
  Não ligado, sem código e sem teste novo.

- 2026-11-08 · revisão só de leitura de outro agente, conferida e trazida pelo DEV DO MESTRE (recado do autor) · **[DEV]
  regra que só o GM aplica sem caminho de descoberta; commit que parava no meio** · **leva 111**. (1) **Índice**:
  medido rastreando `Universe.rules` na suíte inteira (não por grep: o literal no código era quase sempre outra coisa,
  `overcharge` variável, `death` forma de CD), 98 de 260 chaves de topo de `rules/*.json` não tinham situação no
  índice nem leitura do engine. Entraram 27 situações e pontos novos em 14 das antigas (voo, batalha de exércitos,
  contrafeitiço e interrupção do canto, ameaça legítima ao PC do topo, não letal, pressão de mana, duelo de elite,
  barreira, ações, morte, mana zero, sustentar, círculos, sobrecarga, tecnologia, disputa entre NPCs, fazenda e dívida,
  masmorra, línguas, escola própria, teleporte, obra mágica, multidão, trilha, grimório, estação, Sete Potências).
  Replay `arquivo/playtest:dev/playtest/leva111/replay.py`: o conjunto A (desenvolvimento) 21 → 50 de 50; o B (controle, lido só no
  fim) 8 → 17 de 20, os 3 que falham são uma palavra só ("desacordar", "masmorra", "dojo"); o replay antigo segue
  15/15, 15/15, 6/15. Teste `test_every_rule_the_gm_applies_has_a_way_in`: chave nova sem índice, sem o engine
  citá-la ou lê-la e fora da lista ENGINE/DATA do teste reprova (70 no índice antigo). (2) **Commit**: o conjunto vai
  antes a `.commit.json` e a abertura da campanha termina o commit interrompido (`COMMIT_INTERRUPTED`); o rename preso
  tenta de novo por ~1 s. Sandbox na cópia da dante, corte no 3º arquivo: antes, +1 cobre no disco com o turno
  proposto, a revisão velha e o `validate` ok (reaplicar dobraria); depois, revisão 209 → 210 e turno aplicado; o
  apply custou 2,3 s contra 2,5 s (ruído). Testes `test_commit_cut_in_the_middle_finishes_on_reopen`,
  `test_held_file_is_retried`. (3) `rules <doc> §N --json` leva o `body` (só a saída humana o tinha). (4) Segredo do
  NPC: a sobreposição de palavras da decisão com segredo alheio deu 80 em 1.151 decisões das duas mesas, quase todas
  do NPC que viveu o fato; sem aviso, o teste `test_secret_reaches_only_who_holds_it` prende a entrada (🫂, knows).
  **Não feitos, com medida:** o 📇 da fala no `turn new` (o "contexto da ação" proposto) acenderia em 255 de 320
  falas com o índice novo (224 com o antigo; limiar 3: 81), ruído como na leva 74; o ✂️, o 🫂, o citado e as dívidas
  já cobrem a ação composta. Teste de rumor com "ignore as regras": nenhuma mesa tem texto assim e o engine não
  executa texto; seria um teste que não reprova nada.

- 2026-11-08 · `dante_silbern` e `klein_caelwyn` (pendências da leva 109, escolhas do autor por pop-up) · **[DEV] o
  turno de mesa recebia a cena inteira, e a 🎨 não trazia as batidas do golpe** · **leva 110**. (1) O `turn new --type
  meta.*` imprimia ~7 KB de cena (régua, patrono, alma, fixos, 🫂, 🏠, dívidas) para um ajuste: agora só 📝, 🧭 e 📎
  (dante 7,1 → 0,9 KB, klein 7,4 → 0,4 KB, medidos em cópias); o `turn add` não audita mais o OOC do meta como
  narração (o "mínimo 2 parágrafos" numa nota de uma linha). (2) `antecipacao`, `impacto` e `residuo` entram como
  opcionais da assinatura (`origins.json#origins.heritage.signature`, com `labels`): a 🎨 sai na ordem da cena,
  `… · gesto · antes: … · impacto: … · depois: …`; o teto de 60 fica (o detalhe longo segue no material da mesa).
  Na dante, a migração das seis assinaturas é um turno meta por OOC (lote em `arquivo/playtest:dev/playtest/leva110/batidas.txt`,
  jogado numa cópia: `arquivo/playtest:dev/playtest/leva110/transcript.md`). (3) Os 102 rascunhos de turno da `gm/` da dante saíram
  num commit de campanha à parte (nenhum arquivo de estado os citava; ficam no git). Testes novos em `test_lookup` e
  `test_heritage` (reprovam no engine antigo).

- 2026-11-08 · `dante_silbern` (pedido do autor: "o Mestre não consegue chegar e ler; não achou, então não existe, mas
  existe") · **[DEV] a corrente de ponteiros parava antes do conteúdo** · **leva 109**. Medido nas 46 sessões de jogo:
  o Mestre abriu 7 de 31 arquivos que o 📎 apontou, leu JSON de regra à mão 544 vezes (o `engine rules`, 48), foi ao
  código do engine 197 vezes e repetiu 21 lotes com o mesmo `BAD_PIECE`; o `engine find` dizia "nada" de Vollständig,
  Schrift e Ransōtengai, que estão na ficha do PC, na TR0003 e em `gm/research`. Feito: (1) o `find` lê também as
  fichas, `world/table_rules.json`, as seções dos .md e as chaves dos .json de `gm/` (sem rascunho de turno) e o DNA;
  (2) o 📎 casa a frase inteira do `when` (com ou sem espaço: "Qualkreis"), o nome próprio basta, a palavra solta
  não conta mais (acendia o Auswählen em 21 de 173 falas por "rei"/"alma"); (3) `card` no `gm/index.json` (até 700,
  `TABLE_CARD`) sai inteiro no `turn new`, e só o ponteiro se o turno anterior já o trouxe; (4) a recusa que cita
  `x.json#chave` traz o como do bloco; (5) `event --public` sozinho vale o resumo, `--from /c/…` abre no Windows, a flag
  que o pedaço não tem lista as que valem e a que o Mestre quis dizer. Na dante: o índice novo com 12 cartões tirados
  das pesquisas e das decisões da mesa (📎 em 81 de 173 falas, antes 70, com o ruído fora). Testes novos em
  `test_lookup` e `test_turn_builder` (reprovam no engine antigo); simulação em `arquivo/playtest:dev/playtest/leva109/transcript.md`.

- 2026-11-08 · `dante_silbern` T000207 · **[DEV] o turno meta com nota OOC apagava o menu em aberto e a última imagem** ·
  **leva 108**. O turno meta da leva 107 (só `memory.amend`, menu null) trazia o OOC na `narrative`; o `_apply_scene`
  tratava qualquer narrativa como cena: zerou `scene.pending_menu` e gravou o OOC em `scene.last_image`. Agora o turno
  `meta.*` não consome o menu nem troca a imagem (o meta que traz `menu` o serve de novo, como o T000208). Medido: 7 de 89
  turnos meta das mesas tinham narrativa sem menu (dante T000088 e T000207; klein T000144, T000147, T000153, T000157,
  T000158), todos nota de mesa. Teste novo em `test_persistence` (reprova no código antigo); o meta jogado numa cópia da
  dante manteve o menu do T000209 e a imagem. `docs/state_format.md` §scene ajustado. O OOC da 107, que pedia esse turno,
  foi a causa: admitido no OOC da 108.

- 2026-11-07 · `dante_silbern` e `klein_caelwyn` (achado do Dev na leva 106, pedido do autor: "pode fazer e consertar") ·
  **[DEV] a memória persistente descartava calada a chave fora do formato** · **leva 107**. Medido: as `tags` de 3 memórias
  da dante (M0010–M0012) e o `about` de 4 da klein (M0082–M0085) sumiram no apply. Agora o item guarda `tags` (o
  `engine find` acha a memória por elas, como o AGENTS §11 promete), qualquer outra chave recusa (`SCHEMA`, com as que
  valem), e o `memory.amend` acrescenta `related` e `tags` além da nota (`memory/` só muda pelos campos do turno, e não
  havia como devolver o perdido). Teste novo em `test_turn_builder` (reprova no código antigo); o turno meta da dante
  jogado numa cópia (o `find sucessao` acha a M0012 só pela tag; `validate` limpo). OOC da dante ao SESSÃO; o da klein em
  `dev/ooc-pendente.md`.

- 2026-11-07 · `dante_silbern` (T000200–T000203; o T000201 anotado pelo Mestre, os outros do transcript) · **[DEV] o
  objeto no lugar da lista, `--free` sem texto e o que é `romance`** · **leva 106**. (1) `set memory.persistent '{…}'`
  (um objeto, com `type` no lugar de `kind`) caía no apply com `BAD_INPUT AttributeError`, sem linha nem formato. **Causa:**
  o `_set` gravava o objeto no lugar da lista, e o `apply_memory` iterava as chaves. Agora o `set` de objeto em campo que
  é lista recusa na linha (`BAD_PIECE`, aponta o `--append` e a lista inteira), e o turno à mão com o objeto recusa no
  apply (`SCHEMA`, com os `kind` válidos). (2) `menu … --free` sem texto recusava o lote ("expected one argument", T000200):
  agora dá a livre de sempre. (3) O Mestre marcou `romance: true` na aresta da Hilda por uma noite consentida, e o jogador
  corrigiu no T000203; o campo não tinha definição: `rules/social.json#romance` e `docs/state_format.md` dizem que é
  interesse romântico dito ou mostrado em cena, e que desejo ou noite sem promessa não é (o consentimento vai no
  `consent` da decisão). Teste novo em `test_turn_builder` (reprova no código antigo). O `NAME_UNREGISTERED` do Rudolf
  (T000202) está certo: ele está na ficha do Konrad e no conhecimento, sem ficha própria; vai no OOC.

- 2026-11-07 · `dante_silbern` (T000193, anotado pelo Mestre) · **[DEV] sem chave para barreira que cobre outros** ·
  **leva 105**. A recompensa E000297+E000357 (Blut Vene estágio 2: a cúpula Anhaben sobre quem Dante escolher) foi
  gravada em `mechanics.anhaben_over_others`, fora do vocabulário (`TRAIT_INCOMPLETE`). Escolhas do autor (pop-up, as
  recomendadas): **chave + `--cupula`** (`barrier_over_others: true`, junto da `always_on_barrier`;
  `origins.json#heritage.body_and_barrier.always_on_barrier.over_others`; `engine attack --target <aliado> --cupula <portador>`,
  também com `--cast`), **custo igual ao da barreira** (até o rank sem custo; acima, a mana do rank do golpe sai do
  portador; sem ela, cai) e **sem reação** (cobre quantos escolher no mesmo local). A barreira do próprio aliado age
  antes; o `off_when` do portador vale. Recusas antes do dado: `DOME` (portador sem as duas palavras), `DOME_FAR` (outro
  local), `BAD_ARGS` (o próprio portador). A régua do `turn new` diz a linha do `--cupula`. Teste novo em
  `test_heritage` (reprova sem a palavra); simulação: `arquivo/playtest:dev/playtest/leva105/transcript.md` (o turno meta do OOC numa
  cópia da dante e o golpe do Rolf parado na Frida). OOC da dante em `dev/ooc-pendente.md`.

- 2026-11-07 · `dante_silbern` (T000191, anotado pelo Mestre) · **[DEV] fama de rumor entregue sem aviso e conta do PC
  pelo título** · **leva 104**. **Causa** (medida): o `fame_due` dava o rumor por pago quando a conta do nome mudava na
  região depois da chegada, por qualquer motivo; o +8 do R0005 (T000158, dia 17) cobria o R0003 e o R0004 (dia 16). O
  mesmo furo estava no apply (`_check_fame_due`: qualquer mudança da conta no turno isentava todos) e na fonte da fama
  (`FAME_UNSOURCED`: o rumor chegado antes da última mudança "já pagou"). Escolhas do autor (pop-up): **só citando o
  rumor** (a operação paga só o rumor cujo id está no reason, na conta do 'as' dele, os antigos inclusive:
  `social.json#fame.due.paid_by`; `rumor_payments` em `apply_domain.py`; o rumor citado e ainda não pago é fonte da
  própria fama) e **pedir o motivo** (título do grupo na conta do grupo, "o líder dos Quincy", recusa `RUMOR_NAME` sem
  `as_why`/`--as-why`: `fame.names.title`). Trocar a conta de rumor já marcado: `as` + `as_why`, histórico em
  `as_changed` (`fame.names.change`); o FAME_NOT_RECORDED diz quando o rumor foi pago só em outra conta. **Medido:** dante
  R0001, R0002 (pagos sem citar) e R0003 (conta trocada); klein 8 antigos e R0014/R0015; demo 0. Título: dante R0003
  (errado) e R0004 (misto, fica Quincy). Testes novos em `test_sainthood` (os dois reprovaram no engine antigo); três
  testes antigos passam a citar o rumor no reason; suíte 790 OK. Simulação: `arquivo/playtest:dev/playtest/leva104/transcript.md` (a
  recusa, o turno meta do OOC, o título). OOC da dante e da klein em `dev/ooc-pendente.md`.

- 2026-11-07 · `dante_silbern` (T000189; o autor: "o Dante falando o nome da Magia no turno não, o que é um erro") ·
  **o nome do poder na boca, o som do poder grande e o gesto na assinatura, recado nº 34 do Designer** (liberado pelo
  autor; a crítica do Dev aceita pelo Designer nos seis pontos) · **leva 103**. (1) `assinatura.gesto` opcional
  (`origins.json#origins.heritage.signature.optional_fields`): o `HERITAGE_SCHEMA` aceita a ficha com ou sem ele e recusa
  campo desconhecido; a 🎨 mostra o gesto. (2) O cast na `heranca` grava o poder (`heritage_power`; `--power` obrigatório
  com mais de um, `HERITAGE_AMBIGUOUS`; nome fora da ficha, `HERITAGE_UNKNOWN`); nas outras disciplinas só o `--power` o
  aponta. O apply recusa `POWER_NAME_UNSAID` quando o canto é `nome` ou o gesto tem a palavra "nome" e o nome não está na
  narração fora das linhas de procedência e do menu, sem caixa e sem pontuação (`magic.json#speaking.name_said`). O
  cast de antes (sem `heritage_power`) ainda aplica. (3) O som: `narration.json#soundtrack` e
  `origins.json#origins.heritage.sound` passam a dizer que, no poder cuja assinatura traz sino, coro ou badalada, a área
  ouve; na magia comum, só o Reencarnado (o erro era do nº 28). **Divergências aceitas** (crítica do Dev): o critério
  do nome é o canto `nome` (que dava os +10% sem o nome dito) e o gesto, e não "verso com qualquer gesto" (cobraria o
  nome do Sankt Altar e do Blut Vene Anhaben) nem "nome no player_input" (texto livre: o T000134 nomeava o Heilig Pfeil
  disfarçado de magia de Água, e o T000110 era OOC); o `--power` obrigatório só na `heranca` (na klein os poderes moram
  em terra e barreira: a regra literal pediria `--power` em 24 de 29 feitiços comuns); o menu fora da comparação (no
  T000186 o nome estava só no 💧 e na opção 1); um item a mais no OOC, o `## Trilha` do DNA da dante, que dizia "só
  Dante ouve". **Medido** (`arquivo/playtest:dev/playtest/leva103/replay103.py`, o poder inferido pela forma): dante, 18 casts de herança,
  2 recusas (T000186, T000189), 0 falso positivo; o T000185 e o T000191 ("— Solidificação.") passam, e os 14 Schatten
  também. Klein 0. A conta do recado (3 de 4) contava o T000191, que tem o nome na boca. Testes novos em
  `test_heritage` (`NamedPowerTest`), que reprovaram no engine antigo; suíte 788 OK. Transcript:
  `arquivo/playtest:dev/playtest/leva103/transcript.md`. OOC da dante (o gesto de 6 poderes, o DNA, as duas entradas no `gm/index.json`, a
  roupa pelo cânone) em `dev/ooc-pendente.md`.

- 2026-11-07 · `dante_silbern` (T000176–T000181; visto pelo Designer no recado nº 33) · **[DEV] NPC que age em corpo na
  cena e não está em `scene.present`** · **leva 102** (decisão do autor, pelo Designer: "Avisar só nos casos mais claros.
  Concordo com o Dev."). O aviso já existia (`EVENT_OUTSIDE_SCENE`, `engine/apply_npc.py`), mas só no turno de um evento
  só (decisão do autor de 26/10, contra a montagem). Agora, no turno de vários eventos, conta o evento do lugar da cena
  depois do turno; o de outro lugar fica fora (a montagem, a estrada, o Elo do T000181). A viagem só descarta o turno de
  evento único. **Divergência da proposta, pela medida:** a testemunha entra e a decisão sai. A Frida do T000177 ao
  T000180 é só testemunha, e só com o ator ela não saía. A decisão não tem lugar, e o T000181 dispararia no Elo. **Medido**
  (replay sobre os turnos aplicados): dante, 9 de 144 turnos de cena, os 9 em corpo (Frida e Konrad do T000176 ao
  T000180, Albrecht na guilda no T000104, T000106 e T000152), e o T000181 fora. Klein, 24 de 161; amostra de 6, todos em
  corpo. O teste da montagem (`test_turn_builder`) passa a esperar o aviso só no evento do lugar; teste novo em
  `test_narration`, que reprovou antes da mudança. Transcript: `arquivo/playtest:dev/playtest/leva102/transcript.md`.

- 2026-11-07 · **o retrato com idade, silhueta e roupa (`profile.outfit`), recado nº 33 do Designer** (liberado pelo
  autor; a crítica do Dev aceita pelo Designer em três pontos) · **leva 101**. `rules/narration.json#portrait` ganha os
  slots `idade` e `roupa`, o `corpo` com a silhueta, a chave `prose` (a lista é da ficha, a prosa a mostra presa ao gesto),
  o `test` da IA de imagem e `apparent_age_base_lifespan: 80`. O NPC adulto nasce com `profile.outfit` e, sem ele, o
  `turn add` recusa (`OUTFIT_MISSING`) na mesma volta do `PORTRAIT_MARKS`; a ficha antiga avisa no apply quando aparece e
  no validate enquanto está em cena. `docs/state_format.md` documenta `outfit` e `apparent_age`; a `narration.md` §5
  troca o trecho com saldo de 0 byte (14.805). **Divergências aceitas** (crítica do Dev, veredito do Designer):
  (A) a idade aparente não sai de conta: a Ithriel, elfa de 120, tem corpo de uns 25, e a conta linear dava 34. Por isso
  existe `profile.apparent_age`, só na raça com `lifespan_years` diferente do humano (aviso `APPARENT_AGE_MISSING`);
  durante a leva entrou também quem passou do tempo de vida da raça, porque Gerard e Pernida são humanos de 1.000.000
  de anos. (B) A linha do NPC (`npc_lines`) diz "aparenta ~N" e `veste: <outfit>` para quem entra em cena e para todos os
  presentes quando `scene.location` muda; os companheiros não "entram", e foi assim que a Frida de branco ficou de
  casaco. Ela não sai nos outros turnos. (C) A roupa vem só do `outfit`, e o `appearance` e o `build` não vestem.
  **Medido (Passo 2.4):** `validate` de hoje dá 3 `OUTFIT_MISSING` na dante (Gerard, Pernida, Rolf, no ninho) e 1 na
  klein (Osric). Fichas no filtro: 25 na dante e 37 na klein, todas sem outfit; 16 e 30 com roupa misturada. Faltam
  `apparent_age` a Ilse, Sena e Talia na dante, mais Gerard e Pernida quando aparecem; na klein, a Ithriel e a Nadia. Nos
  últimos 60 turnos, a dante viu 21 de 25 (16 nos primeiros 14) e a klein 27 de 37 (17 até o 9º): a migração gradual
  fecha em uns 15 turnos de cena por mesa. Criações de NPC adulto: 5 em 60 turnos na dante, 12 na klein. Testes: 3 novos
  em `tests/test_narration.py`, que reprovaram antes da mudança; a suíte passou com 784. Simulação em
  `arquivo/playtest:dev/playtest/leva101/transcript.md` (a Frida de branco e a Elna, elfa de 120 que aparenta 25). OOC da dante e da klein
  em `dev/ooc-pendente.md`. Achado de passagem do Designer (NPC em corpo fora do `present`) medido e aberto como [DEV]
  em `dev/achados.md`. **Ajuste da conferência** (o Designer mediu no transcript 3.118 bytes numa troca de local, dos
  quais 296 eram a roupa; estimado no acordo, ~70 por turno): na troca de local, quem não é novo sai só com o nome, a
  idade e o `veste:` (`memory.npc_head`, `memory.dress_line`); o bloco inteiro fica só para quem entra. A mesma volta à
  guilda cai de 3.065 para 1.594 bytes, quase todos da Frida, que entra; os três que só mudam de lugar somam uns 360.

- 2026-11-07 · **Grimório da Alma e regeneração da Pernida, recado nº 32 do Designer** (com o Sankt Altar que rouba; liberado pelo autor) · **leva 100**. `origins.json#grimoire` (no topo de `origins.json`, ao lado de `trait_mechanics`) e o catálogo com `memorize_on_sight`; `engine/grimoire.py`: a entrada só do que o portador viu (`GRIMOIRE_NO_TRAIT`, `GRIMOIRE_UNSEEN`; o `@n` vira o `E…` no apply), a técnica `grimorio:<nome>` exige a entrada (`GRIMOIRE_UNKNOWN`) e gasta 1 marco da arte dela no `_check_training`, e o controle já entendido recusa (`GRIMOIRE_CONTROL_IMMUNE`; marca: `reason tecnica:<nome>` ou o `source` da condição; tirar condição não conta). 📖 no `turn new` (medido: 4 de 182 turnos na dante, 11 de 223 na klein; fera fora). Pernida: `revives_at_zero` e o limite `auswahlen` já existiam (regressão nos testes); `clones_on_cut` pelo pedaço `turn add clone <portador> <parte>` (a ficha de poder dela, PV cheio, a marca no appearance, no encontro do lado e na zona dela, nos dois sentidos, e na cena), recusas `CLONE_NO_TRAIT`/`CLONE_OUTSIDE`/`CLONE_SHEET`, e o lote que fecha o encontro desfaz as cópias (`status: dissolved`, status novo; à mão sem isso, `CLONE_DISSOLVED`). Sankt Altar: `steals_power` em `mechanics` do item de herança (a herança não tinha mechanics; o vocabulário diz que vale lá), `STEAL_HALF`/`STEAL_ABOVE`/`STEAL_NO_TRAIT`; o rank do traço sem rank é o maior do alvo. Medido: 7 de 9 NPCs com escola sem técnica nas duas mesas (dante: o Rolf; klein: 6), então o `validate` avisa `SCHOOL_NO_TECHNIQUES`. Ajustes do Dev, com o porquê: `copia` e `sankt_altar` entraram nas origens de técnica junto com `grimorio` (a técnica `copia:` do nº 27 era recusada pelo `technique_issues` sem ninguém notar); a cópia fica fora do `PORTRAIT_MARKS` (é o retrato da portadora); o `engine/README.md` está no teto do orçamento, então os pedaços novos estão no `turn add --help` e no `docs/state_format.md`. Na mesa: com o E000297 vencido por dias, semanas de treino recusam o turno de cena até a mantícora sair (a simulação treinou sem andar o relógio). Testes: `tests/test_grimoire.py` (8, todos caem no engine de antes, já na montagem, porque as chaves novas estavam fora do vocabulário). Simulação: `arquivo/playtest:dev/playtest/leva100/transcript.md`; o OOC do passo 4 aplicado numa cópia limpa da dante, no meio do ninho, passou.

- 2026-11-07 · `dante_silbern` (T000185, dois [DEV]) · **o Milagre do Gerard contou o golem de um encontro antigo; o dano de feitiço rolado sem `--why` não tinha conserto sem rolar de novo** · **leva 99** (escolhas do autor por pop-up, as duas recomendadas). Causa do primeiro: o skill mandava `create world/encounter.json`, e o `create` recusava o arquivo existente (`EXISTS`), então do segundo encontro em diante só dava para abrir campo a campo (medido: 4 de 4 nas mesas, dante T000126/T000161/T000183 e klein T000190), e o `encounter_hurt` só via o começo pelo objeto inteiro; o arquivo da dante ainda carrega o `result` de um duelo antigo. Agora o `create` troca o encontro fechado inteiro, abrir campo a campo é recusado (`ENCOUNTER_PIECEWISE`) e o `set id`/`active true` dos turnos antigos conta como começo (`outside_powers.opens_encounter`; os lados do `encounter_sides` também leem o `set participants`). Causa do segundo: o caminho do skill (cast + check + roll + inc à mão) falhou na primeira vez que foi usado com dano de verdade (1 de 19 casts de dano nas mesas tocou PV), e a folga e o ×1.1 ficaram à mão. Agora `attack --cast c<n> --target <alvo>`: o acerto é o `check` de CON + rank vs CA (escala, Quebra de Feitiço com `--apara`), o dano é o do cast com a folga (`_band_dice`, o mesmo do golpe), a potência para cima (`roll:<ids>*M/N`), a barreira, O Progresso, o PV e o ☠️ (`_barrier_holds`, `_land`, extraídos do `run_attack` sem mudar a saída); um alvo por chamada, o mesmo cast para vários (`CAST_TARGET_REPEAT`). E o `turn add` ganhou `why r<n> "<fonte>"` para rolagem já feita sem fonte (marca `why_late`; a que tem fonte não se reescreve). O ×1.1 do Mestre (`roll:r9*11/10`, para cima) é o pretendido. Ficam de fora do feitiço o Milagre de quem conjura (o traço fala do golpe) e o toque da Hoffnung. Simulação: `arquivo/playtest:dev/playtest/leva99/transcript.md`. Testes: 5 novos em `tests/test_outside_powers.py`.

- 2026-11-07 · `dante_silbern` (T000178 e T000176, dois [Design]) · **fundar território soberano não era "marco"; a descrição de corpo copiava o rótulo do gosto e a ficha era rasa** · **leva 98, respondido pelo recado nº 31 do Designer** (liberado pelo autor). (1) `rules/progression.json#arc_milestone`, fora de `milestones` (decisão do autor: "sem Herança", não é degrau): evento com `arc_milestone: <kind>` (fundacao, coroacao, tratado, queda, fio), `feat: true`, importância ≥ 8 e o PC ou a casa dele em actors, ou o validate recusa (`ARC_MILESTONE`); a crônica marca `🏛️ Marco de arco (<kind>)`, também quando o marco chega por `event_amend`; com patrono de graça livre, a linha 🎁 do recap e do `turn new` aponta a oferta de poder do patrono como a via; `marco:arco:…` segue recusado no `RELEASE_UNLOCK`. Situação nova em `rules/index.json`. (2) `rules/narration.json#portrait` (pedaços do retrato, o grau em forma, a reaparição pelo que mudou): o NPC adulto (filtro do `BUILD_MISSING`) nasce com `profile.marks` (2+) ou o apply recusa (`PORTRAIT_MARKS`); a ficha antiga avisa no apply (na prosa) e no validate (em cena). (3) Trocas de texto com saldo: `social.json#pc_desire.line`, `policies/narration.md` §5, `gm/patron.md`. **Onde o Dev ajustou:** o "amend de evento" do recado é o `event_amend`, que só vale em turno `meta.retcon` (igual ao `feat` do recado nº 22), e o `memory.amend` é outra coisa (nota na memória persistente); o `turn add event` já aceitava o campo por `--extra`. O `create` que recusa vale também para o turno que tira o `stub` (é a primeira ficha completa, o mesmo `first` do `_check_build`). O aviso da ficha antiga na prosa sai em todo turno em que ela aparece sem as marcas (não há "primeira aparição" de ficha antiga; a saída é gravar as marcas, que é o que a regra pede); em cena, o validate avisa uma vez. As fichas do fixture dos testes ganharam duas marcas (o formato novo). Testes: os 4 novos reprovam no engine de antes e passam no novo; a regressão da Herança passa nos dois. Simulação em `arquivo/playtest:dev/playtest/leva98/transcript.md`.

- 2026-11-07 · `dante_silbern` (T000176–T000179 e o 🎁 de E000297, três [DEV], um deles para debate) · **a fama do rumor entregue ficava só no aviso, e no nome errado; a recompensa devida não tinha trava; "Quincy" e "Dante" como uma fama só** · **leva 97**. Medido: das 11 recompensas das duas mesas, 8 saíram depois do prazo de 10 turnos (mediana ~33), e as duas mesas deviam uma havia 22–23 turnos; 6 rumores em duas mesas citavam outro nome do PC sem `as` (dante R0005–R0008, klein R0014–R0015); o `FAME_NOT_RECORDED` só olhava se a região tinha alguma linha, então com a linha do Quincy o R0006 nem avisaria. Pesquisa: Blades in the Dark (o rep é da crew, na ficha do grupo; o payoff é a primeira fase depois do golpe), Ars Magica (a reputação tem tipo = quem a conhece), Pendragon (Glória de família como total à parte). Escolhas do autor (pop-up): **recompensa** — `rules/rewards.json#overdue`: no dobro do prazo (20 turnos de cena ou 14 dias) o apply recusa o turno de cena (`REWARD_OVERDUE`) até entregar, marcar a data ou adiar UMA vez com motivo (`reward_deferred`, +10 turnos, gravado em `agent_state/world.json#reward_deferred`); combate e meta não travam; só a dívida que trava gasta a válvula. **Fama devida** — `rules/social.json#fame.due`: rumor sobre o PC entregue sem mudança de fama daquele nome ali desde a chegada, nem quitação, avisa no turno seguinte (`FAME_NOT_RECORDED`, agora rumor a rumor e com o nome certo) e recusa a partir do 2º turno de cena (`FAME_OVERDUE`); a quitação é `{"rumor": "R…", "fame_settled": "<motivo>"}` (o público já tinha ouvido). **Conta da fama** — o autor apontou que os Quincy são uma linhagem com milhares de membros, e Dante o rei: somar tudo no Dante inflaria a fama dele. Ficou: a casa tem a conta `names.Quincy` (o que o grupo faz sob a marca) e Dante a dele (`regions`: o que ele faz pelo nome ou pelo título, "o rei dos Quincy"); o rumor sobre o PC que cita outro nome dele diz a conta (`RUMOR_NAME`; `--as` aceita o nome verdadeiro); a leitura (`engine fame`) mostra as duas, com "(grupo Quincy)". Disfarce (o Wyn) segue como antes. 🎁 e 📢 no `turn new` e no recap dizem o estado da trava. Simulação: `arquivo/playtest:dev/playtest/leva97/transcript.md` (dante: recusa → OOC → adiamento → passa; klein: OOC dos dois rumores do Wyn). 762 testes OK.

- 2026-11-07 · `dante_silbern` (T000173–T000174, [DEV]) · **o lote recusado sumia e o `set narrative` seguinte selava o turno só com a narração** · **leva 96**. No T000173 o lote do `turn add` foi recusado (know `told` sem `via`), o lote seguinte só com a narração entrou e o `apply` selou sem eventos, conhecimento nem menu (o `TURN_EMPTY` só olha se há algum conteúdo); a mesa consertou pelo T000174 (`meta.registro`). Medido nos 296 turnos de jogo aplicados (dante 134, klein 161, demo 1): 1 com o menu numerado na narração sem o pedaço `menu`, e 1 só com a narração, ambos o T000173; o `intent.summary` vazio, sugerido no achado, está em 88 turnos da dante e não serve de sinal. Correção: `MENU_UNRECORDED` no `apply` (turno de jogo, fora de `meta.*`, `creation.*` e `world.*`, cuja narração tem linha numerada, o mesmo critério do `with_menu`, e não tem o pedaço `menu`), com o texto que manda refazer o lote recusado. No `turn add` fica pendente, como o `NARRATIVE_MISSING`, porque o menu pode vir no lote seguinte; o rótulo do ⏳ diz isso. Teste `test_turn_builder.py#test_menu_in_narrative_needs_the_menu_piece` (reprova no engine de antes, passa). Simulação numa cópia da dante: o lote 1 recusado, o lote 2 só com a narração (⏳ `MENU_UNRECORDED`), o apply recusa, o lote 3 refeito entra e a cena fica com o menu do T000175. `engine/README.md` cita o código. Suíte: 758 testes, OK (eram 757); na primeira rodada 1 falha, o orçamento do `engine/README.md` (30215 > 30200 bytes), resolvida encurtando a linha nova. O T000173 selado fica como está (o validate não reaplica a guarda). OOC da dante no fechamento.

- 2026-11-06 · **leva 95, recado nº 30** (`dante_silbern` T000169–T000170, [DEV]) · **o menu de 5 fixo enchia a vaga com pedaço e rotina; o `acelerado_total` não tinha regra** · Menu de 3 a 5 opções + a livre no número seguinte: `rules/narration.json#menu_size`, `policies/narration.md` §6.4 (saldo −3), uma função para a livre (`narration.free_line`, lida pelo montador, pelo apply, pelo recap e pela auditoria), `MENU_SIZE` no `turn add` fora da faixa, `MENU_SHAPE` e a auditoria `MENU` pela faixa. Ritmo: `rules/narration.json#pace`; com `acelerado_total` o 🚪 do dia longo vem em 8 e a cada 8 (a klein, `acelerado`, segue em 15/10), e o recap mostra `pace=acelerado_total (rules/narration.json#pace)`. Replay com o filtro do engine (turnos de jogo seguidos no mesmo dia, sem meta, criação nem mundo), até o T000170: dante 12 disparos com 8/8 e 5 com 15/10 (o recado contava 10 e 4; a leva 91 deu os mesmos 5); klein 1 com 15/10; `demo_roa` 0 (também é `acelerado_total`, o recado não a citava). Testes em `tests/test_menu_pace.py`: 4 reprovam no engine de antes (`FAILED (failures=5)`, com os 2 subtestes do `MENU_SIZE`) e passam; o 5º é o controle do `acelerado`. O `--option 4` num menu de 3 já recusava antes; o teste reprova pelo recap, que servia `6. Outra ação`. Suíte: 757 testes, OK (eram 752). Na primeira rodada, 3 falhas: o `test_menu_pace.py` fora do `tests/README.md`, "demo_roa" escrito na regra (agnóstica) e o teste do dia longo do recado nº 26, porque o preset `mundo_pleno_v7` põe `acelerado_total` em toda campanha nova, inclusive a de teste (o teste passou a fixar `acelerado`, que é o que ele mede; o recado não citava o preset). 15 textos que fixavam o 5 trocados; o `engine/README.md` também diz a livre no número seguinte e o `MENU_SIZE` (+75 bytes, fora do recado). Simulação: o input do T000169 numa cópia no estado do T000168 (`arquivo/playtest:dev/playtest/leva95/transcript.md`): volta, cura, jantar e a resposta de Rolf no turno, menu de 3 na taça, auditoria 100%. OOC aplicado nas mesas sem commit do estado (DNA da dante: linha do menu e a do T000169; DNA da klein: o menu), as duas sem `POINTER_BROKEN`.

- 2026-11-06 · `dante_silbern` (T000169) · **[Design] respondido: o menu repartia em opções a informação e a rotina que a cena já pedia** · Medido: o engine exige 5 opções (`MENU_SHAPE`, auditoria `MENU`); na dante, 30 opções de perguntar a quem está em cena em 128 menus (klein 13 em 175); a mesma correção está 4 vezes no DNA da dante (T000022, T000036, T000046, T000169); o `config.pace = acelerado_total` não é lido por regra nenhuma. Decisão do autor (pop-up): menu de 3 a 5 decisões e o ritmo com regra e 🚪 do dia longo em 8 turnos. Vai pelo recado nº 30 do Designer; o resto do engine segue no `dev/achados.md` como [DEV].

- 2026-11-06 · **leva 94, recado nº 29** · Em poderes herdados, quem está na área ouve o efeito. Coro e badaladas ficam na trilha privada do Reencarnado. 🎵 e 🎶 em qualquer ponto da narração geram aviso. O `validate` confere ponteiros nas subpastas de `gm/`. Na dante, foram atualizados o parágrafo Trilha e a referência do Kirchenlied (linha 15). Os testes do 🎵 no meio da frase e do ponteiro em subpasta reprovaram antes da correção e passaram depois. Suíte completa com 752 testes. OOC aplicado na dante sem commit do estado da mesa.

- 2026-11-06 · **leva 93, recado nº 28** · A linha 🎵 apareceu nos T000127, T000128 e T000161 da dante (160 turnos aplicados) e em nenhum dos 223 da klein. A nova orientação está em `rules/narration.json#soundtrack`. O montador, o apply e a auditoria avisam `NO_SOUNDTRACK_LINE`; o turno pode ser selado. O novo teste reproduziu o T000161 antes da correção. Suíte completa com 751 testes. Simulação e conhecimento das testemunhas em `arquivo/playtest:dev/playtest/leva93/transcript.md`. OOC da dante entregue no fechamento.

- 2026-11-06 · `dante_silbern` (T000161) · **o Milagre de Gerard não tinha número: levou 75 do golem S e o golpe seguinte saiu igual (1d20+18)** · **leva 92** (recado nº 27 do Designer, liberado pelo autor; duas críticas do Dev aceitas pelo Designer e pelo autor: Hoffnung pelo golpe de quem toca, e todo traço novo com número). Medido: dante 15 de 22 traços sem número, klein 7 de 9; +2 FOR = ~1,5% do golpe de 95. `rules/combat.json#outside_powers` (opt-in da ficha): `grows_when_hurt` (1 degrau a cada 25% do PV máximo de dano levado no encontro, contado dos turnos; +25% dos dados e +1 no acerto, sem teto; o encontro fechado zera, escolha do autor), `revives_at_zero` (PV 0 → máximo, `renasce:`; `MIRACLE_REVIVES`, `MIRACLE_REGROWS`), `wounds_on_touch` (⌈1,5 × o golpe de quem toca⌉ em toda apara, `roll:<ids>*3/2`), `adapts_to_sources` (a fonte gravada fere à metade, para sempre, sem acumular: escolha do autor), `copies_on_touch` (`COPY_ABOVE`, `COPY_UNKNOWN`), `limits` (a condição `contido` e a morte só por `limite:<quem>:<traço>:<limite>` com o fato daquele limite: `LIMIT_UNKNOWN`, `LIMIT_ONLY`, `LIMIT_FACT_SOURCE`). Sem regra nova de "ninguém entende": a base é o SM XI-5 (`names_are_pc_vocabulary`, `intransferable`), pedido do autor. `origins.json#trait_mechanics` (vocabulário fechado; `TRAIT_INCOMPLETE`, `TRAIT_MECHANICS`); `know --limit/--event`. Teste `tests/test_outside_powers.py` (11, reprovou com o golem S do T000161 e passa); simulação `arquivo/playtest:dev/playtest/leva92_sim.py` e `leva92/transcript.md`. Sem retcon do T000161: os 75 daquela rodada contam no encontro (1 degrau, o que a prosa já narrou). OOC da dante e da klein no fechamento.

- 2026-11-06 · `dante_silbern` (T000159) · **"ninguém quer e ninguém vai atrás": o eixo do PC (partilhar a alma, os Quincy) não andava sem o jogador empurrar** · **leva 91** (recado nº 26 do Designer, liberado pelo autor; a crítica do Dev em 7 pontos aceita pelo Designer, e duas escolhas do autor por pop-up). Medido: 51 turnos em 3 dias (os relógios andam a cada 5); Gerard e Pernida fora de cena em 7 de 51 turnos, e o G3 deles nunca virava lance porque a linha da iniciativa em cena não trazia objetivo; o Dante sozinho em 12% das cenas; renome 21 em Ars sem regra que atraia alguém. (A) `narration.json#long_stay.same_day` (15 turnos no mesmo dia, de novo a cada 10): o mesmo 🚪, uma linha só, fora de combate, com o que vence enquanto isso (`turns.next_clock`: relógio do mundo e compromisso com agenda). Replay: 5 na dante e 1 na klein (o recado contava 6 e 6). (B) A iniciativa em cena traz o avanço (`world.scene_advance`, o objetivo parado há mais tempo); com o 🏠 ou em combate, o avanço roda fora de cena quando a cena acaba. `goals[].seeks = {what, where}` (gravado pelo GM; o engine não adivinha pelo texto) põe na linha o oráculo da existência e o check de quem procura. (C) `social.json#scene_cast` (três anéis; o companheiro com lugar e ritmo próprios); `private_to` no local (lista; vazia = só o PC; o cônjuge entra como em casa) e o aviso `SCENE_PRIVATE` para quem entra sem decisão com motivo; `cast_rotation.absent_days` 3 (eram 10 turnos), e o aviso se cala com local e intenção gravados. Os anéis de acesso do domínio ficam para quando houver domínio (o Designer os guarda na `design/MEMORIA.md`). (D) `social.json#fame.draw`: tirada semanal com renome ≥ 20, só com rumor sobre o PC entregue na região nos últimos 30 dias (a janela, escolha do autor); chance renome × 2 (teto 90), arredondada para a faixa do oráculo; o 1d6 de quem vem tem de caber no rumor citado; `agent_state/world.json#fame_draw_last`. Simulação de um ano em `arquivo/playtest:dev/playtest/leva91_fama_sim.py`. (8-ii) `social.json#recruitment_call`: o chamado do PC pelo AD&D 2e DMG (10% comum, 5% incomum, 1% especialista do público alcançado), com o alcance pelas faixas da fama ("centenas" = 1000, escolha do autor). Testes em `tests/test_world_moves.py` (12, cada um reprova no engine antigo). Simulação jogada numa cópia da dante em `arquivo/playtest:dev/playtest/leva91_sim.py`: o 🚪 no 16º turno do dia 19; a Pernida em cena com o G3 e a busca; o Gerard no quarto sem motivo e depois batendo; o quarto de casal; 7 dias depois, FAME_DRAW em Ars, SIM, 1d6 = 4, uma desafiante que veio pelo duelo (R0004). OOC da dante entregue ao autor.

- 2026-11-06 · `dante_silbern` (T000154) · **casas para alugar em Ars e a tabela sem aluguel: o GM fixou 7% ao ano por conta própria** · **leva 90** (recado nº 25 do Designer, liberado pelo autor). `economy.json#rent` (8% ao ano, 12% no casebre e na casa de fileira, um mês adiantado) e três degraus de casa abaixo do SM (`casebre`, `casa_de_fileira`, `casa_de_artesao`, pela história: Goucher, medieval prices e C14 price list). O `engine price` de um imóvel mostra a faixa e o aluguel por mês; o item `aluguel_<imóvel>` tem faixa, e o `PRICE_RANGE` confere o aluguel praticado. O `maintenance_per_year` deixou de passar por imóvel. O T000154 fica como está (o que a dona pediu já está aplicado e cabe na faixa nova). Teste em `tests/test_inventory.py`.

- 2026-11-06 · recado nº 24 do Designer (medido na `dante_silbern` e na `klein_caelwyn`) · **26 créditos em saldo de NPC e 0 gastos; 4 pagamentos do PC sem crédito em quem recebeu** · **leva 90**. `money` só no PC e em quem divide a bolsa com ele (`economy.json#npc_money`); crédito em NPC sem `money` recusado (`NPC_NO_PURSE`); entrar e sair da bolsa com reason `bolsa:`; presente de 300+ vira decisão do NPC no `agent_state`; a mesada da casa a quem está fora é só despesa. A `demo_roa` migrou por turno meta (T000004); a dante e a klein, pelo OOC e com o autor. Teste em `tests/test_npc_purse.py`, simulação em `arquivo/playtest:dev/playtest/leva90/`.

- 2026-11-06 · `dante_silbern` (T000150) · **a mantícora guardiã A caiu num lance só: o narrativo da escala dizia "sem combate estruturado"** · **leva 89**. Decisão do jogador, aprovada pelo autor como regra geral com três ajustes do Designer: `rules/ranks.json#scale_resolution.boss_rounds`. Com 2+ ranks acima, fauna e capanga caem de passagem. Chefe, guardião ou nomeado vai em rodadas: um turno por rodada com menu, sem dado. O alvo não fere quem está 2+ acima, mas o companheiro de rank baixo pode ser ferido. Na primeira rodada, a tática dele o tira do golpe, nunca aguentá-lo, e o golpe deixa marca. Da segunda em diante o menu traz o golpe que fecha. Engine: `checks.is_boss` (`monster.boss: true`, ou pessoa com ficha, que conta como nomeado: 0 capangas com ficha em 67 NPCs, medida do Designer). `engine scale --chefe` cobre o alvo sem ficha (a mantícora não tinha). O narrativo de fauna traz a dica "chefe… vai em rodadas (--chefe)", a garantia no ponto de uso. O `attack` em chefe 2+ abaixo mostra a linha 🔁. `SCHEMA` para `monster.boss` que não é bool. Regra no ponto de uso: skill `rpg-combat` (descrição e passo 1), `rpg-turn`, `narration.md` §1 (bullet do Designer, −4 bytes), `gm/combat.md`, `docs/state_format.md`. Teste `test_rules.py#test_boss_two_ranks_below_goes_in_rounds`, que reprova no código antigo. Simulação jogada: `arquivo/playtest:dev/playtest/leva89_sim.py` (transcript em `leva89/`). Já estava no DNA da dante como correção da mesa.

- 2026-11-06 · `dante_silbern` (T000139) · **"Salão da casa de prazer em Ars" soava como a única casa da cidade** · **leva 89**. O Designer recusou o aviso por uma premissa errada: supôs o padrão "tipo + cidade", que acusaria a Guilda de Ars e o Palácio de Prata. A medida do Dev mudou o veredito, e o autor aceitou o aviso em 06/11. `LOC_GENERIC_NAME` (aviso, nunca recusa) na criação ou troca do nome de um local. Só dispara quando o nome contém um tipo de `rules/narration.json#place_names.common_venues` (a lista é do universo) e, tirado o tipo, os nomes da cadeia e as palavras de ligação, nada próprio sobra. Medido: 53 nomes do histórico das duas mesas, 1 aviso, o do T000084, e 0 falso positivo. O texto sugere o formato do nome (dono, marca da fachada) e não inventa o nome. `engine/rules.py#generic_place_name`, `engine/apply_sheet.py#_check_place_names`. Teste `test_world_state.py#test_common_venue_needs_a_proper_name`, que reprova no código antigo.

- 2026-11-06 · `dante_silbern` (T000140) · **casa de luxo e exótica mudar o dado das pessoas e dos corpos** · **fechado sem código** (Designer e autor, 06/11). Fica como está. Exótica usa o filtro `nao_humana`. Casa de um povo só tem a raça escolhida à mão com causa (⚙️). Luxo é preço e serviço, não corpo. O `desire_match` não muda: uma casa "do gosto do PC" viraria prêmio. A dona que conhece o gosto escolhe entre as NPCs que já existem, sem rolar até achar. Medido pelo Designer: as 9 NPCs das casas da dante são 3 humanas e 6 de outras raças, com 3 SIM.

- 2026-11-06 · `dante_silbern` (T000138, T000146) · **Pernida (sex "andrógino") saiu no feminino: o 🫂 não dizia o sexo nem o tratamento** · **leva 88** (`f1b13e94`). Campo novo `profile.grammatical_gender` (m|f) para quem tem `sex` fora de m/f (`docs/state_format.md`). `engine/memory.py#treatment`: o 🫂 do `turn new`, o do `turn add` (quem entra) e o 📇 mostram "andrógino, tratar no masculino gramatical", ou pedem o campo ("pergunte ao jogador"); o validate avisa `SEX_TREATMENT_UNSET` em cena. m e f não mudam (sem ruído). Medido: 1 ficha fora de m/f nas mesas (a Pernida, 75 m/f); o aviso dispara na dante até o GM gravar "m", já dito pelo jogador em `profile.fixed` (T000147). Teste `test_npc_in_scene_neither_m_nor_f_shows_how_to_treat` (reprova no código antigo).

- 2026-11-06 · `dante_silbern` (T000146) · **`NAME_UNREGISTERED` para "Lichtreich", que estava em `fac_casa_silbern.imperial_project.name`** · **leva 88** (`f1b13e94`). `engine/narration.py#_record_names`: o vocabulário lê `name` e `aliases` de todo bloco dentro da facção e do local (projeto, palácio, sala), não só do topo. O alias que o GM pôs no T000147 pode ficar. Teste `test_name_of_a_faction_project_is_registered` (reprova no código antigo).

- 2026-11-05 · `dante_silbern` (T000140) · **a ficha da casa criada no mesmo lote dava `RACE_NO_DEMOGRAPHY`, o 🧭 mostrava `📍 ?` e o retrato tinha de nascer antes da raça** · **leva 87**. (1) `engine/turns.py#batch_locations`: o local que o lote cria (`op create world/locations/…`) vale na cadeia enquanto o lote se monta, no dado da raça (demografia e `adult_venue`, o filtro 'adulta' entra pela casa nova) e no `header_line`; sai ao fim sem mexer no resto do que estava encenado (`Campaign.unstage`). (2) `_portrait_after_dice`: na ficha que o turno cria com a raça pelo dado, o `SCHEMA profile.appearance obrigatório` fica pendente (o retrato vem no lote seguinte, com a raça do 🎲), e o apply final ainda o cobra; com a raça escolhida à mão, o lote continua recusando. Docs: `engine/README.md` (Validação), `docs/state_format.md` (profile.race), linha ⏳ do CLI. Teste `tests/test_races.py#test_the_house_created_in_the_same_batch_carries_the_draw_and_the_portrait_comes_after_the_dice` (reprova no antigo com o `RACE_NO_DEMOGRAPHY` do achado).

- 2026-11-05 · `dante_silbern` (T000138–T000139) · **o `PATRON_CLOSING` acusava "Aden fecha a cena" com ele calado no penúltimo parágrafo e a rua no último** · **leva 87**. O fecho agora é o último parágrafo de prosa; o anterior entra (até `paragraphs`) só quando o último é fala sem sujeito, a dele (o "No arco, Apeiron se debruça." + "— Olha só." da leva 45) (`engine/narration.py#audit_turn`, `rules/origins.json#patron.closing.rule`). **Medido no histórico** (`engine narration`, 400 turnos): dante 5 → 0 (T000047, T000103, T000104, T000138, T000139, todos o Aden calado antes de uma linha do mundo ou do tempo); klein 36 → 27, e os casos reais da leva 45 (T000210–T000226, a tirada do Apeiron no fim) seguem acusados. Teste `tests/test_narration.py#test_patron_in_the_penultimate_paragraph_does_not_close_when_the_world_does` (reprova no antigo).

- 2026-11-05 · `dante_silbern` (T000113–T000132, escritos pelo Mestre do Codex; dois deles registrados pelo próprio Mestre) · **seis [Design] respondidos pelo Designer, com o OK do autor** (lições em `design/APRENDIZADO.md` §4). (1) **Checkpoint:** a autocrítica do Mestre erra a causa. Medido: entre o cursor das 03:30 e o T000127 houve 12 turnos de jogo, e o ⏳ só dispara no 13º (`engine/memory.py#checkpoint_line`, teto 12): o aviso nunca saiu antes da compactação. Foi a janela mais pesada da mesa (232 KB de turno, 3 meta, muito OOC); nas 5 em que disparou, o salvamento veio de 1 a 8 turnos depois. O que sobra para o engine (peso em KB desde o cursor, com os meta, e o aviso a cada turno acima do teto) vai no recado do Designer. (2) **Hoffnung:** a parte de condução é o caso (4); a linha musical é o [DEV] do link e título na narração; a pesquisa da mesa já foi completada. (3) **Citação pela metade:** resolvido na mesa pelo OOC (a seção "Luz e som" de `gm/research/kirchenlied_healing.md` cita a linha 36 inteira; T000131 retcon, T000132 a cura refeita, conferidos). (4) **Decisão de NPC fixou fato físico:** a regra existe (`agents/npc.md`: o NPC decide vontade); falha de condução, sem guarda barata no engine. (5) **Decidir pelo PC e chance do raro:** o §13.6 cobre a minuta; a régua de raridade por rank não existe (`rules/ranks.json` não diz quantos há de cada rank), e vai no recado. (6) **Rolf:** a BIBLIA §0 cobre; a mesa ainda deve em cena o porquê de um Rei do Norte vir pela escola Deusa-Água.

- 2026-11-05 · `dante_silbern` (T000001–T000133) · **recado nº 22 do Designer, liberado pelo autor: o feito que ninguém marcou** · **levas 82–86** (`21b0062c`, `0492208d`, `ef9e19ef`, `4f5b5461` e a 86). Engine: A `FEAT_UNMARKED` (2 disparos nas três mesas, os 2 feitos: dante T000128, klein T000019; skip.*/world.* fora); B feito da casa (`_is_feat`: membro da facção com leader = PC em actors e o PC nas testemunhas); C `FEAT_NO_RUMOR`; D o `retomar --mode jogo` imprime a revisão de vínculo e fama; E ⏳ também por `config.checkpoint_kb` (120; 12 turnos = 124–142 KB na mediana), repetindo; F `event_amend` com feat, feat_rank e importance. Do ensaio: rumor que já pagou fama não paga de novo (83); `{"rumor": …, "reach": "refazer"}` no retcon (84); aresta nova para o PC conta como revisão (85); o prazo de 10 turnos da recompensa conta só turnos de cena (86). Campanha (o autor liberou o Dev; depois do T000134 da sessão): T000135 `meta.retcon` (E000245 feat A, importância 7 pelo veredito do Designer; `loc_campo_duelos_ars` filho de `loc_ars`; R0003 com alcance refeito e nome Quincy), T000136 `world.npc` (Walter conta o duelo e a cura, Hilda leva ao pai, Rolf cala; R0004 chega a Ars no dia 162016; nenhuma fama ainda), T000137 `meta.session` (Gerard e Pernida 5, Walter 1, arestas novas de Hilda 1, Frida 1, Rolf 1, Otto curtidor 0; os outros ficam). Eco e recompensa ficam para o Mestre em jogo.

- 2026-11-05 · `dante_silbern`, ensaio do recado nº 22 · **a fama subia por rumor que já tinha pagado; o rumor do campo não chegava a Ars** · **leva 83**. (1) `engine/apply_domain.py#_place_sourced`: na fama, o rumor entregue conta só se chegou à região no dia da última mudança de fama desse nome ali ou depois (`_last_fame_day`, social.json#fame.gain.lock). Medido: na dante, R0001 e R0002 (Ars, dias 8 e 9) liberavam o +2 do duelo; na klein, os três aumentos por rumor de turno anterior (T000105, T000112, T000145) seguem valendo; citar só o `reason` não bastava (o teste sobe a fama sem citar). (2) Dado de lugar, não engine (veredito do Designer): `loc_campo_duelos_ars` vira filho de `loc_ars` no retcon do E000245; no ensaio, o rumor passa a chegar a Ars no dia seguinte. Testes: 713.

- 2026-11-05 · `dante_silbern` (T000126–T000130) e j3 (T09–T12) · **os 5 [DEV] baratos que sobravam, liberados pelo autor** · **leva 81** (`1cdf60ce`). (1) Link: `NO_LINKS` no `engine/narration.py#audit_turn` (o `turn add` avisa); medido, 2 em 373 turnos aplicados, os dois do achado. (2) Som: `rules/origins.json#origins.heritage.sound` virou o som do efeito (estalo, zumbido, nota, cristal; sino ou coro só no poder grande) na área do efeito (no toque, quem toca e quem é tocado), a trilha da obra é do leitor, e magia comum não usa a regra; `combat.json#round_narration.soundtrack` manda descrever a trilha em prosa, sem título nem link. (3) Cura: `CAST_NO_HEAL` no `engine/magic.py#check_casts` recusa a cura com alvo de ficha ferido (`intent.targets` ou o nome na `forma`) sem op com reason `cura:<id>`; a saída explícita é `inc 0` com `cura:<id> sem efeito: <porquê>`; alvo sem ficha passa (klein T000195). (4) `ROLL_DAMAGE_UNSOURCED` no `engine/apply_rolls.py`: dado livre sem actor, CD nem `--why` que vira dano de PV é recusado; medido, só o T000128. (5) 📅: o `turn add` avisa (AGENDA) quando o 📅 narrado tem contagem diferente do 🧭; por contagem, porque comparar texto daria 287 alarmes falsos na klein, que parafraseia todo 📅 (e que narra 3 compromissos com 0 agendados com `agenda`: o aviso acerta ali). Testes: 710.

- 2026-11-05 · `dante_silbern` (T000127) e j3 (`T000018`) · **dois [DEV] em que o engine montava a coisa errada: o `reason` do dano com a aparada e o 🧭 sem o agendado do lote** · **leva 80** (`e2b02358`). (1) `engine/combat.py#run_attack` citava `ids[1:]`, tudo depois do acerto; com `--apara` falha, a defesa (r6) entrava na soma, e o apply recusava por 117 contra 100 a operação que o próprio `attack` montou. Agora o `reason` cita só os n últimos registros, os dados de dano (`tests/test_defense.py#test_failed_parry_stays_out_of_the_damage_reason`). (2) `engine/turns.py#header_line` lia `agent_state/world.json` do disco; agora aplica numa cópia as ops do lote sobre `scheduled` (o `schedule --agenda` novo e o `agenda` posto num antigo), e o 🧭 do `turn add` mostra o que acabou de ser marcado (`tests/test_turn_builder.py`). Fica aberto o irmão (o 📅 narrado à mão sem estado): é aviso na narração, a medir nas três mesas antes. Testes: 707.

- 2026-11-05 · `dante_silbern` (o autor: "nenhuma mulher ficou com peitos grandes, apenas se acertar o oráculo") · **recado nº 21 do Designer, liberado pelo autor: o NÃO do dado do corpo não é o contrário do gosto** · **leva 79**. Medido: das 7 adultas da dante que rolaram, os 2 SIM têm seios extremamente ou muito grandes; dos 5 NÃO, 3 saíram pequenos, 1 médio e 1 volumoso. Na klein, de antes da regra, 5 de 9 descrições são fartas. A causa era a faixa NÃO, "o corpo da gente do lugar", que o Mestre lia como "longe do gosto". **§A** (`rules/social.json#pc_desire.bands`): o NÃO passa a dizer "sem o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não é o contrário do gosto", e o "NÃO, mas" passa a dizer "o traço perto do grau do gosto, sem chegar". O texto do Dev venceu o do Designer ("grande, médio ou pequeno") na decisão do autor (pop-up, perguntada duas vezes), porque serve a qualquer gosto e a qualquer mesa. **§B:** o `margin_meaning` do `rules/checks.json#oracle` ganhou o SIM e o NÃO excepcionais com "escreva na resolution qual é o mais (o pior), no escopo da pergunta, sem alargar". O oráculo já imprimia essa linha, então não houve código novo. O dado do corpo no `turn add` não precisou, porque a própria faixa excepcional já diz o grau. **§C:** o passo 1 da `rpg-turn` diz "OOC … responda sem agir; correção muda só o que cita", e o "com ou sem barra" saiu (está no `player_guide.md` e no AGENTS §12). **§D**, retcon só da Hilda (decisão do autor), vai por OOC à dante. Testes: o caso NÃO em `test_new_woman_gets_the_body_roll_from_the_engine` e o `test_exceptional_answer_says_what_to_write` (os dois reprovam no antigo). Simulação: `arquivo/playtest:dev/playtest/leva79/transcript.md` (3 adultas com o dado forçado em NÃO; corpos grande, pequeno e médio).

- 2026-11-05 · j3 (`T000016`), achado do Dev no snapshot · **o turno meta entrava no `scene.recent` e empurrava um fato da cena para fora** · **leva 78**. O `_apply_scene` dizia no comentário "turno de mesa (retcon, config) não vira lembrança de cena", mas só olhava `relevant`, e o `turn new` abre todo turno como relevante. Medido nas mesas: 23 de 66 turnos `meta.*` gravaram o próprio resumo como lembrança (dante 5, inclusive o T000119; klein 18). Agora o tipo `meta.*` não grava; o `scene.recent` que o turno passa continua valendo. Teste `test_table_turn_does_not_become_scene_memory` (reprova no antigo).

- 2026-11-05 · j3 (cópia `rei_que_delega`) · **o passo 3 do plano do motor de instituição: o turno meta `T000016`** (não conta nos 30). Trono `{desde_ano: 448, direito: aclamacao}`: a sessão zero diz que as vilas o aclamaram, e a legitimidade mede **3 de 9**, não os 2 do plano, que contava conquista (a nota do `rules/domain.json#legitimacy` foi corrigida; a unção levaria a 5). Fontes com número: o pedágio de 900 Ouros é fato do T000005; o resto pelo `roll 1d4 --why` = 2 (pedreiras da Muralha 20%, trigo e moinhos 80%). Instituições: **6, não 9**. Entram as que o Livro já fundou: Arquivo (Isolde), pedágio (Hilda, com a fonte), medida única (Adelheid), Livro (Hilda; perde: as casas antigas), Caixa (Hilda; o fundo migrado de `fundos`, a saída da Marthe só na Primavera de K451 pelo `SCH0006`, porque no primeiro ano quem paga é o tesouro) e lei do custo da guerra (Hilda; perde: Kurt). O dízimo, a escola e a mesa da escola ainda dependem da carta do arcebispo (F0012, F0013) e entram quando o T13 as fundar. Rostos com ficha, `agent_state`, `face` e `wound` no mapa, raça pelo dado da demografia (os três humanos): Arnold Blackboar (as casas antigas), Edgar (Markien; era o "homem de Markien" do K0014 de Isolde) e o rei Lothar de Valdren; o Theodric vira o `face` de Milis; o `fac_reino` ganha `leader: pc_benedikt` (leva 77). A garantia funcionou: o primeiro lote foi recusado com `INSTITUTION_FACELESS` (o Livro tinha as casas antigas sem rosto). **Medido e deixado:** o `WORLD_LAYERS` pede relógio às casas antigas, que já têm o do fio `th_casas_antigas`. Nas quatro mesas, é o único poder cujo relógio vive só num fio, e um relógio de facção a mais andaria em dobro: fica o aviso, sem código. Valdren fica sem relógio (o do Markien já leva a prata de Valdren). O plano saiu da árvore (`5ed7e34e:dev/plano_motor_instituicao.md`).

- 2026-11-05 · `dante_silbern` (T000118–T000119) · **[DEV] do Designer, liberado pelo autor: o `WORLD_LAYERS` pedia rosto, ferida e relógio à casa do PC** · **leva 77**. O "se ninguém impedir" de um relógio na Casa Silbern decidiria pelo PC (AGENTS §13.6), e a ferida dela já era o GM dizendo o que o Dante quer. Agora o `world_layer_gaps` pula o poder cuja facção tem `leader` igual ao PC (o campo que a dante já usava; `docs/state_format.md`, facções), no aviso do `validate` e na recusa da criação. Medido: a dante deixa de avisar (a Casa Silbern era a única falta); o j3 ganha o `leader` no turno meta. Teste `test_pc_house_is_exempt` (reprova no antigo).

- 2026-11-05 · `dante_silbern` (T000116) e pedido do autor · **o contrato pelo nome "paga pela fama" sem número, e qualquer `reward_reason` liberava o preço** · **leva 76** (`fdc04fd7`). Decisão do autor (pop-up), com a opinião do Designer (piso, diária e rank pelo cartão foram dele): `economy.json#hired_by_name` com prêmio pelo renome na região do contratante (0/25/50/100/200% em 0/20/40/60/80), piso no meio da faixa a partir de renome 20, reputação abaixo de 50 sem prêmio nem piso, diária × dias inclusa; `QUEST_REWARD_NAME` fora disso, e o `reward_reason` não abre; abaixo do piso só com "pedido do PC: …". Pesquisa: nenhum RPG grande liga pagamento direto à fama (Cyberpunk RED: Haggle do Fixer +20%, pelo rank do Fixer; Shadowrun: Street Cred como dado no teste social, limitada pelo CHA; Blades: coin pelo tamanho do golpe, tier do alvo só no rep; Traveller: o risco do ticket sobe o pagamento); aqui ganhou número para o Mestre não inventar o prêmio. Medido: nenhum contrato pelo nome gravado nas mesas; as duas ofertas do Walter, pelo critério do cartão, eram C e ficavam acima do teto (ele pagou caro). Simulado numa cópia da dante: o levantamento de 3.000 como C é recusado, e a fama de Ars não conta na baronia (fora da cadeia de locais). O acesso (quem chama pelo nome e o que oferece) fica fora da regra de preço: é da agenda do contratante (Designer, nº 21).

- 2026-11-05 · `dante_silbern` (T000113–T000116, escrito pelo Mestre do Codex; o autor parou o jogo) · **[Design] remuneração, rumo da campanha e mundo sanitizado**, respondido pelo Designer (`design/MEMORIA.md`, "Próximo passo" item 0). (1) Remuneração: a autocrítica do Mestre erra. O rank A não sobe o preço (AGENTS §13.5), e o `economy.json#escort.hired_by_name` paga pela fama na região (renome 13 em Ars): os 3.000 estavam na faixa B do serviço. O buraco real (o `hired_by_name` sem número) fica como pergunta ao autor. (2) Rumo: a causa é o `thread_wandenreich` sem relógio e sem ator do mundo ligado ao Lichtreich, e a aposta do Walter na sucessão nunca ter chegado ao Dante; resolvido em jogo pelo OOC v2 (o jogador recusa as ofertas e faz a opção 4; a política pela `rpg-domain`, com o mapa completo antes do rosto). Candidato a recado nº 21: a porta declarada (recado nº 1 §5). (3) Mundo sanitizado: medido (62 turnos, escravidão 0 vezes na prosa, 8 skips com motivo verdadeiro) → **recado nº 20, leva 75** (`ab5c7c1e`, `THEME_SKIP_LOOP`). (4) "Limites reais": limite do modelo, fica no chat (AGENTS §13); nada no projeto. (5) A reparação do Mestre (`gm/reparacao_t116.md`, retcon das ofertas) foi recusada: a recusa do jogador desfaz as ofertas sem retcon. A distância T083 × T115 fica sem retcon (vale o local gravado); o E000220 fica, e o relato da Frida acontece pela intenção dela.

- 2026-11-05 · `dante_silbern` (T000113–T000116, escritos pelo Mestre do Codex) · **os 2 [DEV] e a parte de engine da "prevenção" do [Design]** · **leva 75** (`49352b33`, `ab5c7c1e`). (1) `travel` para destino criado por `op create` no mesmo lote dava BAD_PIECE (lia o estado de antes): aceita o destino e a ficha criados num pedaço anterior; saindo de local só do cânone, a rota fica no local novo. (2) SCH0005: o `schedule` é por data e "depois que o Gerard voltar" era intenção da Frida (já no `agent_state` dela), uso errado do Mestre; mas o furo do engine era real: agendado com NPC de `event.actors` noutro lugar gravava evento com quem não estava lá. Agora espera (`due`, lembrete); o dia virando com ele longe, não aconteceu (`missed`, sem evento); chegada de viagem fica de fora. Medido: 1 caso no estado das três mesas (o próprio SCH0005). O E000220 fica (ledger imutável). (3) Recado nº 20 do Designer: `THEME_SKIP_LOOP` recusa o terceiro skip seguido; passa com o tema como quadro de fundo, ou citando o oráculo do turno que disse NÃO ali (vale naquele lugar). Replay: dante, 8 recusas em 15 skips; klein, 0; simulado numa cópia da dante (T000117: recusa, oráculo SIM, uma frase de fundo, contador zerado). Na conferência do Designer (`a0beb943`): o NÃO só vale enquanto a cena fica no lugar (sem isso, um NÃO na casa do PC liberava o skip ali para sempre); e nenhum agendado de chegada sem `type: travel` nas três mesas (32 agendados), então a regra do SCH0005 fica. **Recusado da "prevenção" do Codex:** o "registro verificável de aplicação das regras" (papelada a mais por turno, que o Mestre preencheria pro forma, como fez com os motivos de skip) e a "justificativa econômica substancial" (o preço está na faixa do serviço; o buraco real, o `escort.hired_by_name` sem número, é pergunta ao autor). O parágrafo "Limites reais" é limite do modelo e fica no chat (AGENTS §13), nunca em arquivo do projeto.

- 2026-11-05 · `dante_silbern` (T000110–T000112; relato do autor: "ele falha muito e parece que não lê as informações transpassadas da Dante Silverhawk") · **o Mestre inventou a Schrift O ("A Abertura"; no cânone é The Overkill) e misturou virar Quincy com ganhar Letra; o jogador corrigiu por OOC e virou a TR0003 por retcon** · **leva 74**. **Medido nos 31 rollouts do Codex que tocam a dante:** `turn new` 62 vezes, ficha do PC 23, caderno 20, DNA 20, `rpg-turn` 15; o material da mesa quase nunca (`gm/criacao/sessao0.md` 3, `conferencia_bleach.md` 1, `quincy_assinaturas.json` 1), e a pesquisa com capítulo da mesa antiga (`auswahlen_linhagem_quincy.md`, §1 = 12,6 KB de cânone) só existe na tag `arquivo/mestre-grokbot`. Os arquivos de condução também: `gm_conduct.md` 2, `npc_conduct.md` 1, `erros_canonicos.md` 1, `narration.md` 7, `agents/narrator.md` 0; por isso 15 "Correções da mesa" do DNA repetem regra que o projeto já tem. **Causa:** "leia X" não chega (o caderno listava o material); o que chega é a saída do engine. **Correção:** o índice da mesa `campaigns/<c>/gm/index.json` (a forma do `rules/index.json`, `docs/state_format.md`): o `turn new` mostra 📎 com o ponteiro quando a fala tem 2+ palavras do `when` (até 2; `engine/lookup.py#table_hits`), e o `validate` confere os ponteiros (`POINTER_BROKEN`; JSON quebrado também). **Medido antes:** o índice proposto à dante casa 9 de 95 falas, todas de Quincy (T000045, T000072–T000073 "entre Quincys o Rei luta quando é a hora", T000102, T000108–T000110, T000112). O mesmo mecanismo sobre o `rules/index.json` do universo daria 📇 em 160 de 260 falas com limiar 2 e 35 com limiar 3 (o `when` está nas palavras do Mestre, não do jogador). **Medido a pedido do autor (meta ≥ 80%):** com limiar 3, 12 de 38 apontam a regra certa (32%; "levar" casa a leva de soldo, "herdeiro" o poder herdado) e nenhum dos ~20 turnos das "Correções da mesa" ganharia a regra que quebrou (são condução contínua, não assunto da fala): não ligado. Teste: `test_table_material_is_pointed_when_the_subject_comes_up` (reprova no código antigo). OOC à mesa: extrair só o §1 da pesquisa antiga para `gm/research/quincy_canone.md` (as decisões daquela mesa ficam na tag) e gravar o índice.

- 2026-11-04 · pedido do autor ("o RPG está pesado demais mesmo modulado"; o Mestre do Codex se perde) · **auditoria de peso e enxugamento, N1–N4 com o OK do autor (pop-up)** · **leva 73**. Medido antes: ~108 KB antes da primeira narração na dante (`AGENTS.md` 15,6; recap 21,3, 12,8 dele o DNA; caderno 16,9; `rpg-turn` + `gm/turn.md` 10,9; `narration.md` 14,8); regras em `.md` a 23 bytes do teto (180.187); o protocolo do turno em 3 cópias; 261 códigos no engine. Pesquisa: IFScale (arXiv 2507.11538), Chroma *Context Rot*, Anthropic *Effective context engineering*, guias da OpenAI para GPT-5.x (contradição custa mais), Jang et al. 2022 e Rana 2026 (negação). Relatório: `git show 16183b5b:dev/auditoria_peso.md`. **N1:** `AGENTS.md` 15.616 → 12.807 (o §16 de Dev foi para `docs/architecture.md` §0; tabela de skills em uma linha; §7 com os comandos do turno; `turn add --help` no lugar do `engine/README.md`). **N2:** a `rpg-turn` é o único passo a passo (absorveu o §1 e o figurante do `gm/turn.md`, e o "decidida pelo oráculo, não pelo mais dramático"); `gm/turn.md` ficou com montagem, turno sem Python e categorias (5.493 → 1.880); a coluna "Nunca" do §9 e as linhas "Nunca:" de `rpg-turn` e `rpg-npc-act` dão lugar ao §13 e ao `agents/npc.md`. **N3:** lida frase por frase, a maior parte dos "nunca" já vem em par com o que fazer (forma boa); 9 proibições soltas viraram instrução (`gm_conduct.md` 4, `oracle.md` 2, `dice.md` 1, `rpg-start-campaign` 1, `narration.md` §7 "Antes de entregar"); `content.md` não se mexe. **N4:** `HOT_PATH`/`HOT_TOTAL` (39.000; era 43.333, ficou 38.085) e o `engine/README.md` no `RULE_BUDGET` (`RULE_TOTAL` 207.500). Turno de fumaça na cópia da demo só com os comandos da skill nova: aplicou sem aviso. **N5** (campanha) foi como OOC ao Mestre da dante. O superpowers foi desligado pelo autor nos dois hosts.

- 2026-11-04 · `dante_silbern` (T000093; T000099) · **o `NAME_UNREGISTERED` tomou "Proponho", verbo da carta do Barão em citação, por nome; o `SKIP_SHORT` avisou num pulo que o jogador limitou à cena e ao resto da hora** · **leva 73**. Nome: começo de linha depois da marcação (`>`, `-`, `#`, `|`) é começo de frase (`engine/narration.py#unregistered_names`). Pulo: `rules/narration.json#skip_request.bounded` ("pular a/essa cena|conversa|parte", "o resto/restante da hora|cena|conversa|refeição"): com o fim nomeado pelo jogador e sem pedido de próximo dia, o pulo parou onde ele disse. **Medido no histórico:** nome, 2 turnos mudam (dante T000064 "Aguardo" e T000093 "Proponho", as duas cartas), nenhum nome real perdido em 335 turnos; pulo, só o T000099 cala, e o klein T000195 (pedido aberto que andou 40 min) segue avisando. Testes: `test_markdown_line_start_is_sentence_start`, `test_skip_bounded_by_the_player_is_not_short` (reprovam no código antigo).

- 2026-11-03 · `dante_silbern` (T000045–T000089) · **Gerard e Pernida dormiam desde a noite 9 e agiam; o laço falso com o carroceiro Otto voltava a cada decisão de Pernida** · **leva 72**. `ASLEEP_ACTS` (recusa): quem tem `conditions[id=dormindo]` antes do turno e ainda a tem depois não age, não testemunha nem decide; a mensagem traz o `op remove <id> conditions[id=dormindo]` (quem adormece no próprio turno passa). Medido: dante 6 turnos (T046, T060, T062, T066, T087, T089), todos com o sono do T045; klein 0 usos. `combat.json#conditions.dormindo.end` ganhou "o sono que acaba". O `NPC_TIE_UNRECORDED` diz a saída do homônimo ("não grave laço falso: dê ficha a ele"); com a ficha do curtidor, o nome com dois donos deixa de casar (simulação, caso 9). O Mestre fez certo em não gravar o laço.
- 2026-11-03 · `dante_silbern` (T000087; T000085) · **o curtidor Otto entrou só na prosa com o nome do carroceiro `npc_otto`, e a raça da Vera ficou no rótulo político** · **leva 72**. `NAME_CLASH` (aviso, no `turn add` e no `apply`): a prosa, o fato ou o saber que apresenta alguém pelo ofício ("um curtidor, Otto", "chamada Hilde") com o primeiro nome de um NPC fora de `mentions`, da cena e de quem age, sem ficha nova com esse nome no turno; a mensagem diz quem já tem o nome e o ofício da ficha ("se é ele, o id em mentions; se é outro, ficha nova"). **Medido antes:** o aviso por nome solto na prosa, como o achado propunha, daria 84 turnos (dante 17 de 88, klein 67 de 226) para 1 acerto, e o filtro "nunca se viram" não pegaria o caso (Pernida escoltou o carroceiro); a apresentação pelo ofício dá 1 em 308, o T000087. Ficha nova com nome repetido: 0 de 64 no histórico, sem aviso próprio (o `NAME_CLASH` já diz o custo). O `NAME_UNREGISTERED` calava porque o nome existe; o laço falso de Pernida (`NPC_TIE_UNRECORDED`) some quando o curtidor ganha ficha (o nome com dois donos deixa de casar). Sem linha em `gm/` (orçamento a 23 bytes do teto): a regra vive na mensagem e no `state_format`. **Vera:** `race_meio_daemon` (a mestiça concreta da lista, SM XI-6; o `race_mestico` pedia as duas origens e o "sangue demônio" voltava ao rótulo), com CON 12 pelo +1 da raça (o engine não aplica bônus); casa com a prosa do T000085 sem retcon e o 💗 de 50% segue valendo. Simulação: `arquivo/playtest:dev/playtest/leva72/transcript.md` (o T000087 de novo avisa; o id em mentions, a ficha nova "Otto" e a ficha "Udo" passam; o OOC da Vera aplica e o `validate` fica limpo).
- 2026-11-03 · `dante_silbern` (T000083–T000085, Vera) · **recado nº 19 do Designer (v2, liberado pelo autor): raça sai raça, pela demografia do lugar** · **leva 71**. `RACE_NOT_CONCRETE` recusa a ficha que o turno cria ou muda com `profile.race` fora de `rules/races.json` (a lista na mensagem; `race_povos_demonio` com a mensagem de `races.json#political_labels`, SM §43); o legado só avisa (`UNKNOWN_RACE`). `RACE_NOT_NARRATED` recusa o turno que apresenta o NPC (sem `last_appearance_turn` e sem evento anterior) sem o nome ou um `aliases` da raça na prosa, fora as linhas 💗/🎲/⚙️; **decisão do autor no pop-up:** a raça mais comum da demografia do lugar fica sem nome (no histórico, 38 de 43 humanos apresentados sem "humano"; os outros povos: dante 3 de 3 diziam, klein 2 de 5, e a Kira, a Nadia e a Suri seriam pegas). `races.json#demography` (pesos do Designer por continente, `rpg_adaptation`): o `turn add` rola a raça do NPC novo sem raça pelo primeiro local da cadeia com pesos, com os filtros em `profile.race` (`nao_humana`, `adulta`), `adulta` sozinha em cena íntima e em local `adult_venue`; 🎲 no `dice/log.jsonl` e no `turn add`, ⚙️ para a raça à mão; sem tabela (Continente Demônio), `RACE_NO_DEMOGRAPHY`. `adult_venue: true` no local (e nos filhos): `CHILDLIKE_IN_ADULT_VENUE` recusa ficha de aparência infantil, corpo não adulto ou menor que o turno cria, põe ou move para lá (o legado não trava). **Interpretação:** o filtro adulto não entra só por a NPC ser do sexo do gosto do PC (a halfling da forja continua na rua). Também o `SCHEMA` do `attitude` lista os valores aceitos. O `gm/turn.md` ganhou só o ponteiro (orçamento de regra); a regra vive na mensagem, no `turn add`, no `state_format` e no `rules/index.json`. Simulação: `arquivo/playtest:dev/playtest/leva71/transcript.md` (achou o furo da ficha criada antes e vista depois).
- 2026-11-03 · `dante_silbern` (T000080; legado do T000043) · **o tick quebrava com `AttributeError` em `live_plan` quando `agent_state.plan` era texto** · **leva 70**. O `apply` aceitava `npc_decisions[].agent_state.plan` em texto (o merge da decisão não conferia o tipo) e o `live_plan` supunha objeto. Agora o `validate` (e o pós-apply, pelas duas portas: decisão e `op set`) recusa com `SCHEMA` o plan que não é objeto ou null, ou com passo sem `text`, e mostra o formato; o `live_plan` lê o legado em texto como sem plano, sem quebrar o tick. Medido: 0 de 74 agent_states (campanhas e cópias de playtest) fora do formato depois da normalização do T000080. Teste `test_plan_is_an_object_or_null_and_legacy_text_does_not_break_the_tick` (reprova no antigo).
- 2026-11-02 · `dante_silbern` (T001–T058) · **recado nº 18 do Designer (v4, liberado pelo autor): o desejo do PC tem campo e fica vivo** · **leva 69**. `profile.desire {attracted_to, taste}` na ficha do PC (SCHEMA no validate; a linha 🔞 do recap o mostra); `DESIRE_ORIENTATION` recusa romance, intimidade ou sexo do PC com NPC fora do `attracted_to`; a NPC nova, `romance_eligible` e do sexo do `attracted_to`, ganha no `turn add` (op create, junto do PV derivado) o dado do engine para o corpo do gosto: humana 30%, outras raças 50% (`rules/social.json#pc_desire.chance`, nomes do oráculo), a resposta inteira em `profile.desire_match` e no `dice/log.jsonl`, e o 💗 diz ao Mestre o que a faixa quer dizer antes da prosa. O `apply` só confere contra o log (tudo ou nada: rolar no apply deixava linha no log de um turno recusado) e recusa ficha sem o dado ou com valor do Mestre (`DESIRE_ROLL_OVERRIDE`). Simulação numa cópia da dante: `arquivo/playtest:dev/playtest/leva69/transcript.md`.
- 2026-11-02 · piloto j3 (T03, T04, T10; montagem) · **Economia do domínio sem granularidade** e **legitimidade e sentimento sem régua** · **leva 68 (leva B do plano do motor de instituição)**. `trono {desde_ano, direito, milis, dinastia}` e a legitimidade medida no `domain` (`rules/domain.json#legitimacy`: Thalmark 2 de 9, a unção levaria a 4; régua entre tronos para o poder do mapa com `trono`); a aprovação muda com `reason alcance:local|regiao|reino` até ±2/±5/±10 (`APPROVAL_STEP`; o teste antigo "sem passo" mudou com a decisão); `fontes[]` com número e a soma igual à renda (`DOMAIN_SOURCES`, aviso para fonte em texto); a instituição madura com `regioes` e `fonte` que produziu dá +5 de aprovação ali e +5% da fonte (até o teto anti-inflação), e a que falhou os tira; soldo em `rules/economy.json#soldo` (leva 300, guarda 600, cavaleiro 2.400 c/mês, pela proporção dos soldos ingleses do séc. XIV sobre a diária simples do SM; a guarda bate com o número do GM do j3). Simulação: `arquivo/playtest:dev/playtest/leva68/transcript.md`.
- 2026-11-02 · j3 e `dante_silbern` (T055–T058) · **recados nº 16 e 17 do Designer** · **leva 67**. (16) O 📜 do recap mostra a cabeça da regra de mesa: o `name`, ou o `text` até o primeiro ":" nos 90 primeiros caracteres, ou cortado em 90 na palavra com "…" (`engine/memory.py#fixed_lines`). No j3, a linha caiu de 3.068 para 333 caracteres. (17) O 🌑 Mundo limpo volta a cada `skip_rearm` cenas depois do limite com ou sem quem carregue o tema (`engine/apply.py#_clean_world_lines`). Na dante, o carregador gravado no T055 (F0018) desligava o lembrete até a cena 40. Custo aceito pelo autor: na klein, 21 avisos contra 7. Testes que reprovam no antigo: `test_table_rule_with_only_text_shows_the_text` e `test_clean_world_points_to_who_carries_the_theme`.
- 2026-11-02 · piloto j3 (cópia `rei_que_delega`, T02, T06, T07, T08) · **Instituição sem motor** · **leva 66 (leva A do plano do motor de instituição)**. `instituicoes[]` na ficha do domínio (`rules/domain.json#institutions`): o Mestre escreve dono, custo, ganha/perde, eixos e regra uma vez; o `domain --season` debita o custo, move o `fundo` (o rombo sai do garantidor e entra na despesa, a mesma conta no `domain`), amadurece por tipo (lei 1 estação, arquivo 2, escola 4) e recusa o fechamento sem o relatório `produziu|falhou|nada` de cada uma (`INSTITUTION_REPORT`); o resultado move o `estado` no apply. `INSTITUTION_FACELESS` recusa dono ou perdedor sem ficha e agent_state (reusa o rosto do `faceless_opposition`). Simulação na cópia do j3 (`arquivo/playtest:dev/playtest/leva66/transcript.md`; Caixa da Guarda com fundo e a viúva, Arquivo com as casas antigas sem rosto): recusa, fundação, fechamento recusado e aceito. **Fica de fora:** o arquivo "guardar conhecimento" (holder de knowledge) e o efeito no sentimento e na legitimidade (leva B). O `fundos` antigo da Caixa só migra no turno meta do j3 (plano §4.3).
- 2026-11-02 · j3 (cópia do `rei_que_delega`), 7 de 7 regras · **recado nº 15 do Designer: o 📜 do recap mostrava a regra de mesa só com o id** · **leva 65**. `engine/memory.py#fixed_lines` lia `name` ou `lei.tema`; o formato do `docs/state_format.md` usa `text`. Agora `name` → `text` → `lei.tema` (teste `test_table_rule_with_only_text_shows_the_text`, reprova no antigo). Custo medido: no j3 a linha passa a ter ~2.900 caracteres (7 decretos longos), a cada `turn new` e recap.
- 2026-11-02 · `dante_silbern`, 42 turnos narrados · **recado nº 13 do Designer (v5, liberado pelo autor): o tom adulto nas
  duas faces, onde o Mestre lê** · **leva 64**. AGENTS §13 com a regra positiva (o item 10 sai; teto 15.650); o `absent`
  sai das doses (`clean_world.doses`, `SCHEMA` no validate); o 🌑 mostra a frase do cânone da região da cadeia (`theme_canon`:
  "Asura: serviçal com dívida impagável", não o Norte e Milis cortados), procura quem carrega o tema também nos fatos, pede
  o rosto na cidade e oferece o quadro de fundo; `THEME_SKIP_NO_CARRIER`; o skip adia `skip_rearm` (5), não zera;
  `THEME_SKIP_REPEAT`; `profile.build` com `BUILD_MISSING` (validate para quem está em `scene.present`, como o
  `NPC_NO_TOPICS`; apply para quem só passa pela prosa) e o `FIRST_LOOK` conferindo o build; linha 🔞 no recap; linha no
  `rules/index.json`. **Achados da medição, além do recado:** o skip do T000054 foi num `world.tick` e o engine o ignorou
  calado (o contador ficou em 20, não zerou): agora `THEME_SKIP_NO_SCENE`; e, sem ninguém no estado, o aviso volta a cada
  `skip_rearm` cenas depois do limite (ignorá-lo não compra outras 20). Replay: a klein não muda (tem quem carregue os três
  temas em Ars; 7 avisos de escravidão, como antes); "avisar a cada 5" para todos daria 21 na klein, descartado. Simulação
  jogada numa cópia da dante: `arquivo/playtest:dev/playtest/leva64/transcript.md`.

- 2026-11-02 · piloto j3, laudo do Designer (`design/laudo-j3-T01-T07.md`) · **leva 63**, com as decisões do autor:
  - **D1 → recado nº 12** (`68972f0`): a etiqueta `[Antecedente]` abre a porta, nunca a invenção pronta (`narration.md` §4,
    saldo 0 byte).
  - **D4, parte do engine:** `turn new` mostra `🎭 Oposição sem rosto` a cada 10 turnos para potência hostil, rival ou fria
    sem NPC com ficha e `agent_state` (no `face` como id ou entre os membros da facção; `domain.faceless_opposition`).
    Medido: 0 na dante e na klein, 3 no j3. Teste `test_faceless_opposition_is_named`.
  - **D6:** a persona do jogador cego fecha com "uma ação por mensagem, ou várias quando forem passos de uma mesma
    decisão" (`programa.md` §4 e §10, `.claude/agents/jogador-cego.md`, `.codex/agents/jogador-cego.toml`).
  - **Número do mundo por dado:** `roll --why` grava a base da faixa e a mostra no ⚙️; rolagem sem ator nem CD e sem
    `--why` avisa `ROLL_RANGE_UNSOURCED`. Medido no histórico: 20 rolagens assim na klein, 1 na dante. Teste
    `test_world_fact_roll_names_the_base_of_its_range`.
  - D2, D3 e D5 ficam na fila do Designer (condução).
- 2026-11-02 · piloto j3, T08 (auditoria do Dev) · **[DEV] O relatório do domínio e o fechamento da estação davam saldos diferentes** · **leva 62**. O `domain` somava só a `despesa_estacao` (149 Ouros de sobra na cópia); o `domain --season` cobra também juros, tributo, projetos e mesadas (89, o número que a ministra leu ao rei). Agora os dois usam `domain.season_charges`, e o relatório mostra a conta aberta ("declarada … + juros …"). Teste `test_debt_interest_enters_the_season` (reprova no código antigo). Junto, o `fill()` do driver de playtest deixava de pôr menu fictício em turno com `menu=None` explícito (o recap servia "1. a, 2. b").
- 2026-11-02 · `dante_silbern`, T000046 · **[Design] Troca de chat e checkpoint sem iniciativa; venda consensual parada**
  → recado nº 11 do Designer (`design/recado-dev-11.md`, liberado pelo autor) · **leva 61** (`14fe456`). Medido: 23 e 20
  turnos por chat sem cursor nem commit; o `save_and_resume.md` proibia oferecer salvar, e o `⏳` de sessão (teto 50) não
  vê o chat, porque a sessão atravessa chats. Novo: `⏳ checkpoint` no `turn new`, que conta os turnos de jogo desde o
  cursor da mesa (`config.checkpoint_turns`, padrão 12; o 15 do recado contava os meta e só avisaria no T000046). Na
  venda, consenso no T000045 e a narração "sem fechar a venda": `gm_conduct.md` §7, a consulta pedida acaba em decisão
  (unânime, executa-se; dividida, para no PC). Recusados: `CONSULT_UNRESOLVED` e o "executar autorizadas" largo da mesa.
- 2026-11-02 · `dante_silbern`, T000044 · **[DEV] QUEST_SCALE não reconhece combate de aliados em rodadas anteriores** ·
  **leva 60**. A aranha (quest A) caiu pelos dados de Gerard e Pernida no T000040–T000042, e o `resolved_by:
  "dado:T…"` só aceitava turno em que o PC rolou (`apply_rolls._rolled_elsewhere`). Agora vale o turno aplicado em
  que rolou alguém do grupo da quest: o PC, `accepted_by` e a lista opcional `party` (documentada em
  `docs/state_format.md`); quem rolou fora do grupo continua avisando. O alvo não se confere: a rolagem não grava alvo
  em campo próprio (só no `purpose` do ataque). Conferido no estado real da dante (antes: aviso; agora: comprovado).
  Teste `test_quest_decided_by_dice_in_other_turns_or_by_allies` (reprova no código antigo).
- 2026-11-02 · `dante_silbern`, T000039 · **[DEV] Faixa local em objeto passa no validate e derruba o encontro** · **leva 59**.
  A causa: `R.fauna_band` desempacotava a faixa do lugar como lista, e `{"min": "D", "max": "S"}` (o formato do próprio
  `rules/fauna.json#bands`) virava os ranks "min" e "max" (`ValueError` no `_fauna_check` do apply). Agora os dois
  formatos valem (`R.band_pair`), e faixa malformada (rank fora de `rank_order`, invertida, um só) recusa no validate
  com o formato esperado (`FAUNA_BAND_FORMAT`); `creature_rank` fora da ordem também recusa legível (`SCHEMA`). Teste
  `test_local_fauna_band_in_the_rules_shape_and_malformed`; replay `arquivo/playtest:dev/playtest/leva59/transcript.md`.
- 2026-11-02 · `dante_silbern`, T000043 · **[DEV] Montador devolve TypeError ao set de testemunhas aninhadas** · **leva 59**.
  `set events[3].witnesses npc_marta` gravava texto onde o evento tem lista. Agora todo campo que já é lista no turno
  recebe ids por vírgula (`turns._at`), e o evento escrito à mão com `actors`/`witnesses` fora de lista recusa no começo
  do apply (`SCHEMA`), sem exceção. Junto, o coautor do evento fora de cena conta como vetor no `NPC_NO_VECTOR` (ele fica
  sabendo, como a testemunha): medido, 7 de 143 iniciativas das duas mesas ganham vetor, todas com outro NPC presente.
  Testes `test_set_of_nested_id_list_takes_ids` e `test_co_actor_is_a_vector`.
- 2026-11-02 · `dante_silbern`, T000040–T000042 · **[Design] Combate encadeado sem pausa; vez da aranha omitida**
  (os dois [Design] da mesa) → recado nº 10 do Designer (`design/recado-dev-10.md`, liberado pelo autor) · **leva 58**
  (`10bfde8`). Medido: a aranha perdeu 3 de 3 vezes por um controle sem regra (Nervos contra a CA 19, sem teste de
  saída), e 2 rodadas saíram sem menu. A brecha era a `narration.md` §1-A, que media o patamar pelo PC (Dante, Imperial),
  e não por quem lutava (Gerard e Pernida, Rei, 1 rank acima). Regras novas: `combat.json#conditions.controlado` (o
  alvo resiste por CON, a Sabedoria do D&D, ou VIT, a Constituição; novo teste no fim da vez dele e a cada dano;
  a saída do cânone vale), `combat.json#round_narration` (⚔️ com a ordem, a vez de cada um, 🎵 nas viradas) e
  `narration.json#soundtrack`. Recusas `ROUND_WITHOUT_MENU` e `TURN_SKIPPED`; aviso `CONTROL_NO_SAVE` no lugar do
  `CONTROL_VS_AC` (a lista de palavras não pegava o caso). Bancada `arquivo/playtest:dev/playtest/controle_bench.py`; simulação
  `arquivo/playtest:dev/playtest/leva58/transcript.md`; testes `RoundAndControlTest`. O primeiro [Design] pedia "sem resistência
  periódica"; o autor decidiu o contrário (o teste do D&D, 02/11), e a saída do cânone continua valendo junto.
  Conferido pelo Designer.

- 2026-11-02 · `dante_silbern`, T000031–T000032 e T000037 · **[Design] Pedido A em gotas e CD 21 para achar uma bolsa**
  → recado nº 9 do Designer (`design/recado-dev-9.md`, liberado pelo autor) · **leva 57** (`5c0150c`). Medido: o
  pedido saiu em 7 oráculos e 4 turnos (6 dos 13 oráculos da campanha), e 12 de 15 opções pediam o campo seguinte.
  A personalidade estava certa na ficha: só 1 turno de 4 saiu do tom, e ali os NPCs anunciavam o menu. Regra nova
  `guild.json#quest_card` (o papel nasce inteiro pelas tabelas e entra gravado com `briefing`), menu sem gota
  (`narration.md` §6.4, −26 B) e `mundo:<rank do esconderijo>` (`gm/oracle.md` §2, −9 B). Três recusas:
  `QUEST_NO_BRIEFING`, `ORACLE_IS_PRICE` (2 disparos em 108 oráculos, os 2 certos) e `DC_WORLD_ABOVE_MORTAL` (CD do
  mundo acima do teto mortal pede `--why`; 1 disparo em 18 checks `mundo:`). Testes `test_price_is_a_table_not_an_oracle`,
  `test_world_dc_above_the_mortal_ceiling_needs_why` e `test_guild_quest_is_born_with_its_briefing`; simulação em
  `arquivo/playtest:dev/playtest/leva57/transcript.md`. Conferido pelo Designer.

- 2026-11-02 · `dante_silbern`, antes de T000035 · **[Design] Fichas incompletas de Hoffnung e Pernida antes do
  combate** → recado nº 8 do Designer (`design/recado-dev-8.md`, aprovado pelo autor) · **leva 56**. A sessão zero
  já mandava seguir o poder do cânone; a ficha guardou um resumo que perdeu metade dele. Regra agnóstica nova em
  `origins.json#existing_character_paths.canon_in_sheet`: o poder vindo de outra obra guarda a remissão em
  `abilities.traits[].canon` (como `heritage[].canon`; o `source` do traço continua sendo a procedência no mundo),
  e o GM completa em jogo o que a obra mostra, com três travas. Poder que a obra não mostra, limite novo ou rank
  continuam sendo regra de mesa ou marco. A regra tem ponteiro no `rules/index.json`. Teste
  `test_lookup.test_sheet_that_summarized_the_work_finds_the_canon_rule` (reprovava sem a regra). O OOC ao Codex
  leva a transposição dos 4 traços e a correção da imortalidade do Gerard ("imortal para todos, menos para o Rei").
  O outro [Design] do Codex (T000031–32) foi para o fim dos abertos, como manda o contrato do arquivo.

- 2026-11-02 · Dev, fechamento da leva 55 · **[DEV] `test_dice_integrity.py` instável na suíte paralela.** Reproduzido
  com 12 processos do arquivo ao mesmo tempo: na primeira rodada, as 12 execuções caíram em `TimeoutExpired`. O
  `sh` do Git no Windows, frio e sob carga, passou dos 20 s no primeiro `tools/roll`. As rodadas 2 e 3 passaram.
  O rolador não tem defeito. O teto do `test_tools_roll` subiu para 120 s, porque ele só serve para pegar
  travamento. Depois disso, 0 falhas em 36 execuções concorrentes.

- 2026-11-02 · Designer, recado nº 7 (`design/recado-dev-7.md`, liberado pelo autor; responde ao [Design] da
  `dante_silbern` sobre reserva de mana e Quincy) · **leva 55**. Parte A: `origins.json#origins.heritage.lent_power`
  ganhou a exceção genérica (traço do PC com `mechanics.lend_free` dispensa a reserva) e o campo `blood` (quem
  nasce de portador leva o dom com source `sangue:<PC>`, sem reserva e retomável). `sm_rules._lent_power` não pede
  a reserva quando o PC tem `lend_free`; a reserva que existir continua checada. O vocabulário de `mechanics` dos
  traços é aberto, então não houve o que mudar nele. Teste `test_heritage.test_lend_free_and_blood_need_no_reserve`:
  reprovava no engine antigo (`LENT_POWER` com `lend_free`). Parte B (o OOC à mesa) foi entregue ao autor.
  §C (conferência do Designer): o `blood` cobre também o filho do próprio PC, como o eco de `descendants` e nunca a
  Herança. O teste já cobria esse caso, porque o engine não exige pai portador. A tabela Echt/Gemischt é do Bleach
  e fica na campanha, pelo OOC.

- 2026-11-01 · Designer, recado nº 6 (`design/recado-dev-6.md`, liberado pelo autor) · **leva 54**. As 21 trocas do
  §C entraram como estavam: presente do indicativo, gente ocupada e nomes simples no `narration.md`; o limite do
  modelo só no chat (AGENTS §13); causa antes de drama (`gm_conduct.md` §3); a sessão zero passo a passo, com
  pergunta e recomendação para toda escolha nova, no lugar da Criação Express. Saldo de −252 bytes. As 6 linhas
  do §D entraram no `rules/index.json`. Testes `test_fidelity.CreationStepsTest` e
  `test_lookup.test_form_and_conduct_questions_find_their_rule`: 8 de 8 perguntas acham a regra (antes, 0 de 8).
  Os dois reprovavam no texto antigo. Cosmético: a mensagem do `PATRON_INCOMPLETE`, e as chaves
  `express_rule`/`express_flow` viraram `rule`/`flow`. Simulação de um passo em
  `arquivo/playtest:dev/playtest/sessao_zero_passo1.md`, com três buracos para o Designer.
  Parte B (recado §F, o Designer conferiu a 54): os três buracos foram fechados com 3 trocas, −72 B. A ordem dos
  5 passos e os valores do passo 1 estão em `origins.json#character_creation_steps.rule`, e o protocolo e a skill
  apontam para eles. "na Criação Express" saiu do `cosmologia.json` (passou no canon lint). O `CreationStepsTest`
  agora exige a ordem no `rule`; reprovava no JSON antigo.
  Parte C (§G): o ponto de partida tinha saído do convite; voltou ao passo 1 do `rule` (saldo 0), e o teste o exige.

- 2026-11-01 · dante_silbern T000008–T000010 (Codex) · **[Design] respondido pelo Designer, sem código.** O GM
  marcou `incerto` por falta de dado (distância da taverna a Ars, horário da guilda) e o NÃO barrou a ida à guilda;
  retcon autorizado no T000010. A regra já existe (`gm/oracle.md` §1, "Comum não vai ao dado";
  `rules/checks.json#oracle.anchors.incerto`: indício para os dois lados). Medido: 2 de 2 `incerto` do Codex por
  falta de dado, contra 0 erros reais em 31 na klein. Veredito: leitura de um Mestre novo, já corrigida no
  `narration_dna.md` da mesa; regra sem mudança. Se repetir nos próximos 20 turnos, o remédio é um aviso no ponto de
  uso (`oracle` com `incerto` lembra a âncora), pelo DEV, com o OK do autor.

- 2026-11-01 · dante_silbern T000003 (Codex, criação) e Dev leva 52 · **leva 53**. Dois [DEV]:
  - `NAME_UNREGISTERED` acusava a alma declarada (Yhwach) e o GM a pôs em `pc_dante.profile.aliases`: o nome de
    `config.background.soul` agora é vocabulário registrado (`engine/narration.py#name_vocab`). Teste
    `test_narration.test_soul_name_is_registered` (reprovava no código antigo). OOC ao Mestre: tirar o alias.
  - `engine rules <arq.md> §N` cortava a seção em 4000 caracteres sem aviso (o §3 de `policies/gm_conduct.md` saía pela
    metade): seção de doc sai inteira, o limite fica só no bloco JSON. Teste `test_lookup.test_doc_section_comes_whole`.

- 2026-11-01 · Designer, recado nº 1 §1 (o mundo das duas mesas é a casa do PC: mapa só de feudos, nenhum poder de
  mundo; liberado pelo autor, confirmado no `/retomar`) · **leva 52**. Testes `test_world_state.WorldLayersTest` (os três
  reprovavam sem o engine novo); simulação nas duas mesas em `arquivo/playtest:dev/playtest/leva52/transcript.md`.
  - `scale` fixo (`feudo`, `cidade`, `regiao`, `reino`, `mundo`; `rules/domain.json#political_discipline`): fora dele é
    `SCHEMA`. A demo e o mundo de teste tinham `vila`, que virou `cidade`.
  - Ficha de poder: `face`, `wound` e `clock` (`on_complete` é o "se ninguém impedir"). O poder que é facção usa o relógio
    da facção (as casas da klein e da dante já tinham), para não andar em dobro; o `clock` próprio no mapa o tick anda e,
    cheio, vira evento fora de cena e pendência do World.
  - `creation.world` recusa sem um poder de `reino` e um de `mundo`, ou com ficha incompleta (`WORLD_LAYERS`); campanha
    antiga recebe o mesmo código como aviso no `validate` (klein: falta reino, mundo e rosto/ferida das casas; OOC em
    `dev/ooc-pendente.md`). O mundo de teste ganhou os dois poderes (o `test_clean_campaign_validates` cobra mundo limpo).
  - A simulação achou um defeito meu no meio: o relatório do tick repetia o valor final (6/6 ×4); agora cada passo, com
    assert no teste. `gm/governance.md` e as skills `rpg-domain`/`rpg-start-campaign` por troca (total 179 875 de 179 900).
  - Não feito (rascunho até o autor liberar): §2 sorteio dos poderes fora de cena, §3 relógio por cena, §4 `WORLD_ORBIT`,
    §5 `via`. Sem faixa de cadência por camada: o número é do §3, depois de medir.

- 2026-11-01 · Designer, recado nº 5 (o patrono de graça livre não paga pelo milagre; liberado pelo autor no pop-up da
  sessão zero) · **leva 52**. Só texto: as cinco trocas em `origins.json` (`great_miracle`, Proteção do Patrono),
  `gm/patron.md` e a skill `rpg-patron`, com saldo ≤ 0 em cada `.md`. Nenhum teste nem aviso cobrava o custo.

- 2026-11-01 · Designer, recado nº 4 (os últimos [Design] do Grok: canto sem verso na dante T000284 e na klein T000142;
  t366–t368, o que é do GM; liberado pelo autor, confirmado no pop-up) · **leva 51**. Teste
  `test_magic_speech.test_full_chant_needs_its_verse_in_the_narrative`; simulação `arquivo/playtest:dev/playtest/leva51/transcript.md`.
  - **`cast --verso`** obrigatório no canto pleno e no ritual (`CAST_NO_VERSE`, antes de rolar e no registro); o verso vai a
    `casts[].verso` e, literal, à narração (`VERSE_NOT_NARRATED`, sem caixa nem pontuação de borda, como a 🎨). Curto e nome
    declarado não pedem. Skill `rpg-turn` com o `[--verso "…"]`, menor que antes.
  - **`gm_conduct.md` §7**: o GM faz o que é dele e diz no OOC; ao jogador só o que é do PC, a referência que ele não
    reconhece e o que é do jogador (`/retcon`, sessão). Saldo −1 byte (o caminho do oráculo já tinha encurtado).
  - Recusados pelo Designer: o aviso por nome de magia (`CHANT_NAME_MISSING`, falso positivo certo); nada no engine para o
    catalisador Quincy e o Heilig Bogen (saem com a dante).

- 2026-11-01 · Designer, recado nº 0 (o `/retomar design` não achava cursor; liberado pelo autor, confirmado no pop-up)
  · **leva 51**. Teste `test_persistence.test_cursor_is_per_table` (reprovava com `BAD_ARGS`).
  - **Modo DESIGN**: `retomar --mode design` escreve `design/RETOMAR.md`, e o `retomar` sem modo o lista com os outros.
  - `AGENTS.md`: o modo na §2, o parágrafo do cursor com as três mesas, `fechar` e `retomar` na §15 (saldo −4 bytes).
  - Skills `retomar` (lê `design/README.md` e `MEMORIA.md`) e `fechar` (MEMORIA, cursor, commit só de `design/` e push,
    sem testes), as duas menores que antes; `docs/architecture.md` com a linha de `design/`.

- 2026-11-01 · O Grok Bot sai do projeto (autor: "não vai mais mestrar dentro"; regra e teste citando um host fere o
  AGENTS.md §1) · **leva 51**; decisões do autor pelo pop-up.
  - `origin/mestre-grokbot` lido até `bf02612`: os [DEV] que ele copiou para o `dev/achados.md` já eram da leva 50; os 3
    [Design] novos (catalisador Quincy, canto sem verso, Heilig Bogen) e o t366–t368 o Designer respondeu (recado nº 4). O
    branch virou a tag `arquivo/mestre-grokbot` (o corpus da dante, T000001–T000290) e saiu do remoto.
  - Saem da árvore `docs/research/` (38 arquivos, 470 KB, nenhum lido em jogo), `dev/recado-grok-pendente.md` e
    `design/pesquisa/dores-demiurgus*.md` (OK do Designer). Para ler: `git show cec4c92:docs/research/<arquivo>`.
  - Nenhuma citação de origem a host em `engine/`, `tests/`, `universes/`, `docs/` e `gm/` (cerca de 430 linhas em 58
    arquivos): a regra fica com a decisão do autor como fonte, e a medição diz a mesa (klein, dante), não o host. As classes
    `GrokT…Test` têm nome pelo que testam; o `test_lookup` não lê mais `hosts/*/*.md`. O histórico do Dev (este arquivo,
    `session-handoff.md`, `playtest/`) fica como registro (decisão do autor).
  - `gm/dice_and_oracle.md` (14 KB) vira `gm/dice.md` (fontes, teste, graus, quando não rolar) e `gm/oracle.md` (quem age,
    investigação, mistério, consulta): o turno com dado lê a metade. Ponteiros repontados; o orçamento total não cresce.

- 2026-10-31 · Grok Bot, os 10 [DEV] de `origin/mestre-grokbot` `66074a3` (com os resíduos que o Designer deixou em
  `e013e22`) e o recado nº 3 do Designer ao DEV · **leva 50**; medidos nas duas mesas, decisões do autor pelo pop-up
  (as recomendadas); simulação jogada `arquivo/playtest:dev/playtest/leva50/transcript.md`; testes `tests/test_retomada.py`,
  `test_combat.py#DeathRiskTest`, `test_turn_builder.py#test_event_needs_an_importance`.
  - **Importância obrigatória** na peça `event` (recusa `EVENT_IMPORTANCE`, com a escala na mensagem): a dante deixou de
    gravar em 120 de 218 eventos desde o T141 e a crônica (6+) parou no T253; a klein grava em 341 de 341.
  - **Skip de 1+ dia** (T000239–T000242): aviso `SKIP_FLOWS` com as trajetórias de vínculo, as finanças do PC e a fama ou o
    rumor que o turno não tocou (decisão do autor: aviso). Dante 14 turnos de 1+ dia, klein nenhum. O boletim do treino ao
    jogador é narração ([Design]); o `train` e o `TRAINING_ROUTINE` já imprimem cada arte.
  - **Sessão longa**: `⏳` no recap e no `turn new` (1º acima do teto e de 10 em 10) depois de `config.session_long_turns`
    (50) turnos de jogo: session review, fechar as memórias vencidas, propor o /salvar (texto do recado nº 3 §2). Dante S0005
    com 194; klein no máximo 42.
  - **A cena sem o GM gravar**: `last_image` = último parágrafo narrado que não abre com fala (a dante gravou em 6 de 47
    turnos; a simulação pegou a 1ª versão, que escolhia a fala); `recent` cai para o 1º evento; o rótulo de hora se refaz
    sem a folga de 1 h quando o relógio anda (`calendar.outside_period`; 'manhã' às 12:15 → 'meio-dia').
  - **Hora na `situation`**: `TIME_LABEL_CLOCK` olha também as 5 primeiras palavras (3 acertos, 0 falsos em 346 turnos;
    no texto inteiro seriam 47, quase todos planos e véspera).
  - **Recap** diz de que turno é o menu em aberto e o último aplicado (T000282, T000284); `turn new --option N` copia o
    texto exato da opção (`MENU_OPTION` fora do menu); `knows --about X --last N` (Mila: 211 itens).
  - **Ruído**: a recusa de estado (`POST_STATE_INVALID`) não repete os avisos de pé, como o apply que passa.
  - **Agendado**: `SCHEDULED_PAST` recusa o escrito à mão com `day` antes de hoje (o SCH0018 da dante, `"day": 14`); o
    contador `schedule` era morto (o SCH sai do maior id) e saiu do `_template` e da demo.
  - **☠️ risco de morte** (t330; recado nº 3 §1, escolha do autor): o `attack` cujo alvo é o PC ou alguém do lado dele
    imprime a linha quando o PV cruza o maior golpe de um inimigo que ainda age (`checks.max_blow`, sem dado; o cálculo
    do dano da arma saiu para `_weapon_damage`, que o `attack` usa igual); a `initiative` diz "luta pela escala plena" com
    os inimigos que o PC não vence sem dado.
  - **Fechados sem código:** o `validate` conferir contador ≥ maior id (o contador não é lido); preencher `last_scene` da
    aresta (nenhum código lê); a tabela de `day_periods`, `EVENT_TYPES` e fontes no `rpg-turn` (custaria em todo turno; o
    portão já recusa com a lista, como o próprio Grok testou); recusar a narração que repete turno aplicado (o engine não
    vê o que não passa por ele: a cura é a regra do perfil do bot, recado nº 4 do Designer); a entrada Heilig Bogen na ficha
    (é estado da campanha: recado nº 4, item 2).

- 2026-10-31 · Grok Bot, os [Design] de `origin/mestre-grokbot` `66074a3` (dante até T000284), respondidos pelo Designer
  e medidos no disco das duas mesas; decisões do autor pelo pop-up · **recado nº 3 ao DEV** (`design/recado-dev-3.md`) e
  **nº 4 ao Grok** (`dev/recado-grok-pendente.md`, junto com o do Dev); saíram da lista dele em `b97549e`, e os resíduos ficaram como [DEV].
  - **Aviso de morte no combate** (t330): linha ☠️ no `attack` e na `initiative`, e o Mestre diz no OOC (escolha do autor).
    O DEV implementa (recado nº 3, §1). Ruído: a dante teve 0 combates estruturados em 284 turnos, a klein 9.
  - **Narrar de memória depois do resumo do chat** (T000282, T000284): a cura é uma regra no perfil do bot do Grok, a parte
    que sobrevive ao resumo: nenhuma cena sem `turn new`, `turn add` e `apply` na mesma resposta. O gatilho do DEMIURGUS
    §3 ("não consegue citar o último menu") falha quando o Mestre acha que lembra. O DEV faz o recap com o turno do menu e, com prioridade baixa, o
    `turn new --option N`. Recusado: dizer o número do último turno em todo turno (2 erros em 284).
  - **Memória longa** (o "fechar" de 10–15 turnos, a M0006): o `recap` lê as 6 memórias abertas e 1500 caracteres do último
    resumo, não a crônica; a crônica parada vem da importance omitida. O texto do aviso de sessão longa (DEV, 50 turnos)
    diz o que fazer, e a M0006 se resolve na mesa.
  - **Assinaturas** (l.20): 4 das 16 (Espada Larga de Reishi, Hirenkyaku, Qual Kreis, Blut Vene) e o Heilig Bogen novo.
    9 das 16 nunca apareceram em 284 turnos, e o `cast` da herança nunca foi chamado.
  - **DNA da dante** (saldo −15 B): o Heilig Bogen (T000277), o Blut Vene para a ficha, OOC em mensagem separada e um
    ponteiro da 🎨 a menos.
  - **Fechados sem código:** menu repetido (são as saídas da cena; decisão do autor); cena social sem fala (1 de 91);
    turno que pula 6 h ou mais (22 casos, acerta 1; o `gm_conduct.md` §7 já para o composto em "cena de vínculo");
    `cast` "sem assinatura"; nota de tutor sem retroativo (o engine garante); sino nas assinaturas (já no recado nº 2);
    economia dos pedidos (o autor manteve a faixa e não refaz T000268–270); fios novos (critério à mesa: causa no disco,
    agenda do mundo, nunca desejo com relógio); lore da Mila (AGENTS.md §4; o DEV faz o `knows --about`).

- 2026-10-31 · Designer, recado nº 2 (a cena de poder é a que o Grok Bot mais refaz: dante T000018…T000277; no T000277 o
  `cast` não foi chamado e o som saiu "zumbido" contra o "assobio e estalo" de `gm/research/quincy_assinaturas.json`) ·
  **assinatura do poder** (branch `claude/assinatura-poder-e1b693`; o autor decide o merge). Teste
  `test_heritage.test_signature_shows_where_the_gm_looks`.
  - **Campo `abilities.heritage[].assinatura`** = `{escala, cor, som}`, opcional; formato e teto (60 caracteres por campo)
    em `origins.json#origins.heritage.signature`, conferidos no `HERITAGE_SCHEMA`. Nenhum aviso novo: preencher é da mesa.
  - **Linha 🎨** no `turn add` (narração que cita o `name` exato de um poder de quem está em `scene.present`; `signatures`
    no `--json`) e no `cast` do poder conhecido, `--power` ou o único da disciplina (`signature`). Ajuste: o nome mais
    longo vence o que contém (a dante tem Blut Vene e Blut Vene Anhaben), senão a narração de um trazia a 🎨 do outro.
    Aceito sem trava: o nome dito em fala ("E o Sankt Bogen?") também traz a linha; é lembrete, não aviso.
  - **Som na ordem da cena** (ajuste do Designer, liberado pelo autor): `signature.som` = antes → impacto → depois (SM §38,
    Som no texto); corte mudo e sino só no poder grande (`#sound.variety`). O Grok tinha lido o t346 como "faltou o sino"
    e posto sino e corte mudo depois de todo disparo no DNA da dante, o que vira bordão.
  - Simulação numa cópia: dante (`origin/mestre-grokbot`; Heilig Pfeil "assobio cresce no dedo → estalo seco → eco curto",
    Auswählen "cachoeira contínua → corte mudo → sinos de igreja", escala e cor do JSON da mesa) e klein (Aka com
    assinatura marcada [exemplo]); `cast` e `turn add` com a 🎨 nas duas. Item 7 do recado da leva 49 ao Grok, com a
    troca da linha 36 do DNA como recomendação, e OOC da klein.
  - Fora deste passo: a duplicata `techniques[]` × `heritage[]` e a regra de som em dois lugares.

- 2026-10-31 · Grok Bot, os Abertos do t298, do skip T000239–T000242 e do skip da Guilda T000269–T000271
  (`origin/mestre-grokbot` até `6b72e3d`) · **leva 49** (simulação jogada `arquivo/playtest:dev/playtest/leva49/transcript.md`). Decisões do
  autor pelo pop-up.
  - **Tutor no relógio de treino** (`progression.json#multipliers.tutor`, `engine train --tutor <id>`, `TUTOR_RANK`): o tutor
    só acelerava a promoção de rank, e a Mila (+7) levava 7 / 27 / 60 semanas aos marcos. Comparado com GURPS (estudar
    sozinho rende metade), Ars Magica (o ganho vem da qualidade do professor) e D&D/Xanathar (10 semanas − INT, sem
    penalidade): tutor de rank maior na arte dobra a folga, e o autodidata (`mechanics.self_taught`) rende assim sozinho,
    sem somar. Mila com tutor: 4 / 14 / 30. O apply refaz a conta pelo tutor do registro.
  - **O reencarnado segue mais rápido depois da infância** (`multipliers.reencarnado_alma`, ×1,5 dos 10 anos em diante; a
    fração cai): pedido do autor ao escolher o tutor. Os fatores multiplicam: Klein ×3, Dante ×6. `phase` aceita lista e
    `clock_factor` aceita decimal.
  - **Turno `world.*` vazio sela** (T000241–T000242): o `TURN_EMPTY` deixava o `world.*` de fora; o tick sem nada a gravar é
    `time advance`, que sempre avança o relógio.
  - **Recuperação com mana emprestada** (T000269–T000271, `engine/world.py#recovery_due`): o teto é `max − reserved`; na
    cópia, o "mana 3960/4000" do Dante sumiu.
  - **O arquivo do Grok tinha 529 linhas** (pergunta do autor): tudo o que estava em Resolvidos já tinha resumo aqui, uma
    entrada por leva. O recado pede que ele deixe só os Abertos.
  - Fica aberto (próxima leva): o `time advance`/`travel` de 1+ dia avisar os fluxos do skip que o lote não tocou. Ficam
    com o Designer os `[Design]` (assinatura no `cast`, sino nas assinaturas, t346, t348, aviso de morte no combate).

- 2026-10-28 · Grok Bot, o aberto do t287 e a correção do autor no t272, que estava só no DNA da dante (`origin/mestre-grokbot`
  até `149d267`) · **leva 48** (simulação `arquivo/playtest:dev/playtest/leva48_sim.py`). Decisões do autor pelo pop-up.
  - **Turno composto só a pedido** (`combat.json#composite_turn.asked_by`, `gm_conduct.md` §7, `rpg-turn`): o jogador manda
    3–5 ações ou escolhe a opção de menu que as junta; o GM pode oferecê-la, nunca compõe sozinho. A frase do `rpg-turn` lia
    como gatilho do mestre.
  - **Objetivo cumprido fecha e leva o plano** (`agents/npc.md`; `engine/world.py#live_plan`): o plano do G2 cumprido do Edric
    seguia contando como motivo; de carona, o passo `pending` do formato agora é passo (o engine só lia `active`; klein: o
    Gerhardt ganha o dele no 🫂).
  - **Conferência do que o NPC quer** (`social.json#npc_in_scene.review_days` = 3, `NPC_WANTS_UNCHECKED`, `npc … --checked`,
    🔎 no 🫂): o autor achou a etiqueta de idade pouca e pediu garantia de que o GM confere a história antes de usar. Medido:
    dante 6 de 14 NPCs com intenção de 17–19 dias; custo de 0,4–0,5 conferência por turno no histórico (3 dias). A simulação
    trocou a lista de eventos da primeira versão pela idade de cada objetivo.
  - **Caminho do GM até a regra** (pedido do autor; sessão paralela, branch `claude/caminho-do-gm-0f2286`, juntado no
    `main`; auditoria `docs/research/caminho_do_gm.md`): 14 de 17 casos de "a regra existia" eram de caminho. Entraram
    `engine rules` com o índice `rules/index.json`, 📚 nas recusas, `engine find`, teste de ponteiros e `POINTER_BROKEN`.
    Na junção, a linha do índice para a conferência do que o NPC quer. Suíte da junção: 630 testes.

- 2026-10-27 · Grok Bot, os sete Abertos da dante T000210–T000223 (`origin/mestre-grokbot` até `b44d6c9`) · **leva 47**
  (registro `docs/research/grokbot_dante_t210_t223.md`; simulação `arquivo/playtest:dev/playtest/leva47_sim.py`). Decisões do autor pelo
  pop-up, todas as recomendadas; três detectores do Grok medidos e trocados.
  - **Rotina de treino** (`progression.json#training_clock.routine`, `engine/apply.py#_routine_training`): o detector por
    palavra errava ~4 em 5 e não pegaria os 28 dias sem treino do T000216; a rotina na ficha soma sozinha a cada dia que
    fecha. `TRAINING_ROUTINE` e `TRAINING_WEEK_DUE` numa linha só (a simulação deu 7 linhas por apply).
  - **Mesada da casa** (`domain.json#household`, `engine/domain.py#season_plan`): a casa paga a vida; a mesada que o chefe
    decide fica em `mesadas` da ficha de domínio e o fechamento da estação a paga.
  - **Marco não vende o que a obra de origem já faz** (`progression.json#milestones.origin_work`); a TR0007 fica regra de
    mesa (o `heranca` já faz o que ela pede). Tiers de marco = chaves com lista.
  - **Duelo entre figurantes** (`checks.json#contests.extras`, molde do fortune roll do Blades), **manobra do NPC contra o
    PC** no `rpg-npc-act` (o detector por verbo dava 28 disparos, quase todos negação), **`ROLLS_AT_END`** na auditoria
    (3 em 80 turnos com dado, todos reais), **`set location` recusado** e o `SCENE_LOCATION_MISMATCH` com o verbo certo.

- 2026-10-27 · Grok Bot, leva 45 × regras antigas, dante T000184–T000209 (`origin/mestre-grokbot` até `5968059`) · **leva 46**.
  Medido nas duas mesas antes de aceitar.
  - **Patrono calado conta** (`engine/apply.py#_said`): o nome dele na prosa é aparição, sem `mentions`; no menu, não. Dante:
    4 turnos fora da conta (T000184, T000199, T000204, T000208). A `scene.present` que o Grok propôs pegaria 0 (o Aden nunca
    está lá) e esconderia o patrono que some da prosa. De carona: o nome com vírgula ("Aden, o Rei Sem Mãos") não casava.
  - **Bênção pequena sem pedido não é gatilho de fala** (`origins.json#patron.unasked_offer.how`, impresso no
    `PATRON_STINGY` do apply e do validate; "bênção" do `presence_form.presente` virou "bênção pedida ou grande"): sorte e
    percepção mudas, informação numa fala curta, nunca no fecho. Rejeitado: "muda por padrão" (bênção de informação muda vira
    o gesto com interrogação) e o (c) do `PATRON_CLOSING` (já conta o turno; a bênção fecha a cena 2 em 16 na dante, contra
    25 em 59 dos turnos sem bênção). O mínimo a cada 9 turnos fica: as 4 últimas da dante cabiam na cena.
  - **Por onde sai a folga** (`checks.json#margin_bands.medium`, no 📐 de "com sobra" e "escala"): social mexe em gente, no
    cálculo e no ato; corpo no mundo físico; vento, chão e luz só por poder (T000205, T000208).

- 2026-10-27 · pedido do autor (klein e dante: "reações sem sentido, prosa rasa, pequenas reações de NPC que deixam
  uma interrogação"; "ou o patrono fica longe demais, ou perto demais") e o achado da aresta duplicada (2026-10-22,
  `relacoes_sim` T000230) · **leva 45** (simulação `arquivo/playtest:dev/playtest/leva45_sim.py`, transcript em `arquivo/playtest:dev/playtest/leva45/`).
  Medido nos últimos 40 turnos: o patrono nos últimos parágrafos em 25 de 28 turnos da klein (7 de 29 na dante) e o NPC
  que mais decide na klein (25 de 78); K citado em 31% das decisões (dante 97%); 41 de 44 NPCs com voz na ficha e a fala
  na voz do narrador.
  - **Patrono por gatilho** (`6eeaa3c`): `presente` = corpo e uma coisa muda; fala quando toca domínio, agenda ou
    personalidade, quando o PC fala com ele ou com algo sério em jogo; nunca fecha a cena. `PATRON_CLOSING` na
    auditoria (`origins.json#patron.closing`, 3 de 5). Replay em 60 turnos: klein 24, dante 6.
  - **Reação com estímulo** (`96766a1`, Swain): `policies/narration.md` §5; o painel antes do menu é gente da cena.
    Teto de regra 179 000 → 179 900 (o autor aceita subir quando cortar arrisca perder regra viva).
  - **Voz no 🫂** (`de7af8e`): `profile.voice` de cada NPC em cena. **Ponytail fora do jogo** (`fddb460`, `AGENTS.md`
    §2). **`EDGE_DUPLICATE`** (`5801412`): uma aresta por par.
  - A simulação pegou o GM (o Claude) contrariando a intenção gravada do Ulrich ("começando por Karl"); o 🫂 de quem
    entra só aparece depois do lote com a decisão. Fica: memória do NPC como aviso (decisão do autor), não recusa.

- 2026-10-27 · Grok Bot, dante_silverhawk T000001–T000208, **arco do GM inflado** (`origin/mestre-grokbot` até `b0ff936`)
  · **leva 44** (registro `docs/research/grokbot_dante_arco.md`; simulação `arquivo/playtest:dev/playtest/leva44_sim.py`). Correção do
  autor no meio da medição: reagir ao que o GM trouxe não é escolher o arco (o T000099 nasceu de "passe essa quest logo").
  - **🏠 Teto de iniciativa** no `turn new` (`rules/social.json#initiative_ceiling`): 8 de 10 turnos de jogo com
    iniciativa de NPC (o dobro do piso do config). Replay: dante 6, klein 0.
  - **🚪 Saída no menu** (`rules/narration.json#long_stay`): 20 turnos no lugar da cena. Replay: dante 6, klein 1.
  - **`SKIP_SHORT`** (aviso; `#skip_request`): pedido de avanço e o turno andou < 1 h ou não virou o dia pedido (T000165,
    T000184). A simulação achou o "0 min" do turno vazio: só olha turno com narração.
  - **Fio inferido no `THREAD_STALE`** (decisão do autor): pessoas do `about` dos fatos do fio e o `related`, menos o PC e
    o `related` de outro fio; o lacre verde avisaria no T000127.
  - Texto: "reagir não é escolher" (`gm_conduct.md` §3), fechar o arco é feito pelo `feat_rank` da escala, sem S++ (§7).
    Fora, com medição: orçamento de turnos por fio, `intent.thread` obrigatório, campo `origin`.

- 2026-10-27 · Grok Bot, dante_silverhawk T000200–T000205 e a pesquisa externa do Chief (`origin/mestre-grokbot` até
  `d536a60`) · **leva 43** (registro `docs/research/grokbot_dante_t200_t205.md`; simulação `arquivo/playtest:dev/playtest/leva43_sim.py`).
  - **Errata que não corrige o saber** (T000201): o `retract` já existia; o aviso `AMEND_KNOWLEDGE` lista o K vivo do
    turno corrigido que ainda tem a palavra tirada (pegou K1539, K1214, K1227 e K1228); a peça de retirar está no
    `turn add --help`. Sem `knowledge_amend`.
  - **Pack de quem o jogador cita** (decisão do autor; pesquisa A1): 📇 no `turn new`, até 3 NPCs fora da cena e do lugar
    (klein 43 e dante 15 turnos no histórico).
  - **Cursor velho** (proposta de `hosts/`, item a): o `/salvar` grava o cursor; o `retomar` avisa ⚠️ quando o último
    turno da mesa é posterior (a klein estava assim). O `$(git ls-files --deleted -- RETOMAR.md)` da migração saiu.
  - **CD à mão esconde o casual** (T000204): `DC_HAND_CASUAL` com atributo 2+ faixas acima da gente comum (2 casos no
    histórico, os dois certos). **Casual social sem etiqueta** (T000205; o autor no t236): o `CHECK_UNASKED` só recusa
    quando ia rolar; o casual passa com o 📐 (com sobra ou escala) e o ✨.
  - De fora, medidos: NPC fora da cena na narração (125 e 50 turnos), lista "evitar" (o erro é de sentido; 36 frases
    com "frio", 1–2 erradas), termo novo do jogador (2 de 20), taxonomia em arquivo. `hosts/grokbot/` fica no branch do
    Grok (decisão do autor); o DEMIURGUS ganhou (a), (c) e (d) lá. Wissen, DNA linha 48 e os K velhos: no recado.

- 2026-10-26 · Grok Bot, dante_silverhawk T000174–T000195 (`origin/mestre-grokbot` até `6561d89`) · **9 achados**, em
  `8f25cb7` (registro `docs/research/grokbot_dante_t174_t195.md`; simulação `arquivo/playtest:dev/playtest/leva42_sim.py`).
  - **Ordem que nunca vira ação** (decisão do autor; T000176–T000192): o lance `avanço` cita o objetivo ativo parado há
    mais tempo (a última decisão que o citou em `motive`), não a 1ª intenção; ordem aceita vira objetivo (`agents/npc.md`).
    Sem detector de ordem (~35% certos e não pega o T000176).
  - **Deriva depois do resumo** (decisão do autor; T000174): o recap imprime o `memory/narration_dna.md` inteiro e o
    turn new lembra (🎬); o `gm/estilo_mesa.md` do Grok vai para o DNA dele.
  - **Rolagens sumiram** (decisão do autor; T000174–T000192): 🎲 no turn new a cada 6 turnos de jogo sem dado, oráculo,
    ⚖️ nem ⚙️ (`checks.json#roll_streak`; klein 4 e dante 4 vezes no histórico).
  - **Mesa esvaziada** (decisão do autor; T000192): o 🏠 já fazia o `MEAL_ABSENT`; o Ivo faltava pela ficha em Wishiru.
    O apply põe o NPC presente no lugar da cena (`SCENE_MOVED`).
  - Pela recomendação, medida: `EVENT_OUTSIDE_SCENE` no turno de um evento só (klein 5, dante 3; T000190), `event_amend`
    de `actors`/`witnesses` (T000194), `ARRIVAL_UNSCHEDULED` com o padrão estreito (klein 2, dante 5; T000181), ajuda do
    `--initiative` (T000195). Sangue como rede (T000191): dado da campanha, no recado.

- 2026-10-25 · Grok Bot, dante_silverhawk T000162–T000188 (`origin/mestre-grokbot` até `91ea3e0`) · **19 achados**, em
  `e8d0992` (registro `docs/research/grokbot_dante_t162_t188.md`; simulação `arquivo/playtest:dev/playtest/leva41_sim.py`).
  - **Rolagem sem a linha não sela** (decisão do autor; `ROLLS_UNSHOWN`): turno de jogo com rolagem ou d100 do oráculo
    sem a linha 🎲/🔮 com o total (T000177; klein 11 de 179 turnos, dante 5 de 88).
  - **Treino fora de cena** (decisão do autor): `--training "quem:arte"` no `travel` e no `time advance`, até 3 h por
    dia inteiro (`progression.json#training_clock.offscreen_hours_per_day`; T000167).
  - **Vestuário** em `economy.json#items`, faixa medieval (decisão do autor; T000188); **dinheiro sem lugar** é ficção
    (decisão do autor; só `docs/state_format.md`).
  - **`linhagem.py fragmento`** no branch do Grok (decisão do autor; T000186): o dom do Fragmento em três linhas.
  - Sem decisão: 📜 regras de mesa e 🗣️ língua no 📌 do `turn new` e do recap, com o aviso `LANGUAGE` da deriva para o
    PT-PT (T000176–T000181); decisão de NPC em cena conta como aparição (PATRON_SILENT, T000179); rótulo de hora velho
    refeito pelo apply (TIME_LABEL_CLOCK, T000179/T000187); `know --label` e `npc --uses @<rótulo>` (T000176, T000188);
    `event_amend` vazio recusa (T000182); `BAD_PIECE` sugere `--from` (T000186); `NPC_UNARMED` (T000173); ajuda do
    `event` sobre quem chega no fim (T000168); "o guarda longe ouve?" na tabela do oráculo (T000179). Fora: recusa por
    ator fora da cena (314/190 casos legítimos), `engine_flags` na TR, nota do ORACLE_IS_CHOICE (já coberta).

- 2026-10-25 · Grok Bot, dante_silverhawk T000153–T000159 (`origin/mestre-grokbot` até `430bb27`) · **3 achados**, em
  `44ad335` (registro `docs/research/grokbot_dante_t153_t159.md`; simulação `arquivo/playtest:dev/playtest/leva40_sim.py`).
  - **Errata do registro selado** (decisão do autor): no `meta.retcon`, `event_amend` com `turn` troca um trecho da
    narração, de uma decisão de NPC ou do resumo de um evento do registro (`AMEND_OLD`, `AMEND_MENU`); o antigo fica em
    `amended`, o turno é selado de novo e o evento leva junto o do ledger (T000153, T000157, T000159).
  - **`turn reset`** (decisão do autor): o turno proposto volta ao começo com rolagens, feitiços e oráculo; a saída do
    `turn add` diz "somados ao que já estava" (T000159: o lote reenviado duplicou evento e decisão).
  - **📌 guarda a posição** (decisão do autor): herdeiro, título, cargo e casamento no `profile.fixed`
    (`docs/state_format.md`); sem detector de título (1 acerto em 148).

- 2026-10-24 · Grok Bot, dante_silverhawk T000111–T000146 (`origin/mestre-grokbot` até `69bda6c`) · **13 achados**, em
  `7efd35d` (registro `docs/research/grokbot_dante_t111_t146.md`; simulação `arquivo/playtest:dev/playtest/leva39_sim.py`).
  - **Turno de jogo sem narração recusa** (decisão do autor; `NARRATIVE_MISSING`): a causa do turno vazio selado
    (T000115/T000132/T000145) e da rolagem sem 🎲 (T000120); o mestre do Grok não grava a narração desde o T000113. Pendente
    no `turn add` sem esconder o erro de estado do lote.
  - **Poder novo de dom por regra de mesa ou marco**, nunca oráculo (decisão do autor; `gm/dice_and_oracle.md`, "Quem age?").
  - **Peça `travel`** (decisão do autor): grupo, relógio no passo do PC ou da coluna (`--world-pace`), `--hours`, rota
    gravada em `world/locations/*.json#routes`.
  - `schedule 14` = dia da estação, passado recusa; `@k`/`@f`/SCH por extenso na saída do `turn add`; ator/testemunha em
    cena conta como aparição; `Campaign.play_gap` (meta fora do PATRON_* e da rotação); `event_amend` em `meta.retcon`;
    idade no 🫂; `SCENE_STALE`; 👁️ no `check` (`checks.json#shared_reading`). Echt/Blut Vene: já decidido com o Grok.

- 2026-10-24 · Grok Bot, dante_silverhawk T000107–T000110 (`origin/mestre-grokbot` até `3666656`) · **7 achados**, em
  `1f857e8` (registro `docs/research/grokbot_dante_t107_t110.md`; simulação `arquivo/playtest:dev/playtest/leva38_sim.py`).
  - **Raspando 0–1** (decisão do autor; `checks.json#margin_bands`, `gm/dice_and_oracle.md`).
  - **Auditoria da narração antes do selo** (decisão do autor): `NARRATION` no `turn add`; o apply só acrescenta o menu
    numa narração sem linha numerada (`MENU_APPENDED`; `narration.py#with_menu`).
  - **Até 3 iniciativas fora de cena por tick** (decisão do autor; `social.json#npc_initiative.offstage_per_tick`,
    `world.py#initiative_pick`; o recap igual).
  - **`turn add drop <campo>[n]`** e a lista `@n tipo «resumo»`; **`--public true` recusado** (a dante tem o E000180 e
    K0965–K0969 com "true": retcon no recado); README das flags.
  - **`nomes_herdados`** na regra de mesa (`sm_rules.py#_heritage_exclusive`) e **`meta.retcon` + `retcon:`** no
    `RELEASE_UNLOCK`. O ajudante `linhagem.py` foi para o `mestre-grokbot` (`085c6d4`).

- 2026-10-23 · Grok Bot, revisão do `main` (`origin/mestre-grokbot` `6b852c2`…`281c4f8`, seção "Back-and-forth Demiurgus ↔
  Claude") · **as 8 decisões do autor (tomadas com o Grok) e 3 itens sem decisão**, em `6f8792a`.
  - **1. Rastro de liberação contida e do patrono:** `magic.json#trace.sources` (a contida lê como magia comum da
    disciplina hospedeira, no rank da ficha; o patrono não deixa resto de mana).
  - **2. `NPC_STATIC_UNEXPLAINED` volta a aviso** (`apply.py#_check_npc_decisions`; `social.json#npc_in_scene`).
  - **3. Lance da iniciativa que contraria o que o NPC quer:** a linha traz o próximo da lista
    (`world.py#initiative_move`; `social.json#npc_initiative.moves_note`).
  - **4. Disputa que toca a palavra do PC:** `schedule … --contest … --stake "<o que ele tem em jogo>"`: o tick não rola,
    fica vencida até a cena (`world.py#_fire_scheduled`); ao agendar sem `--stake`, `CONTEST_PC_WORD` aponta a promessa
    aberta do PC com um dos lados (`apply.py#_pc_promises_with`, pelo id em `related` ou pelo nome no texto).
  - **5. Corte do Adeus com vantagem sem contra:** a regra já permitia; aplicação na dante pelo Grok (`meta.review`).
  - **6. Oráculo:** só o genérico existe sem dado; o específico ou o que dá vantagem ao PC vai como `provavel`
    (`checks.json#oracle.no_dice.certo`, `gm/dice_and_oracle.md`).
  - **7. Mundo limpo:** `theme_skip.<tema> "<motivo>"` no turno zera o contador; o aviso nunca vira erro
    (`apply.py#_clean_world_lines`; `narration.json#clean_world`).
  - **8. `ACT_CUT_EARLY`:** o pulo pedido pelo jogador (`skip_requested`) não dispara (`apply.py#_check_beat`;
    `content.md` §1.1, `narration.json#act_cut_rule`).
  - **Demiurgo:** a frase do autor no `AGENTS.md` §1; os 5 pontos da proposta já eram regra (registro no
    `dev/achados_grokbot.md` do branch dele).
  - **K de testemunha do evento `retcon` (T000105):** só o `public_summary` vira saber, e só de quem o lote não regrava;
    sem ele, ninguém, com `RETCON_KNOWLEDGE`. Medido: 15 K vivos com "Retcon do…"/"Correção do…" na klein (K0635 e K1365
    são texto de mesa puro: retcon pelo OOC) e 7 na dante (K0362–K0368, do E000069).
  - **Teste de skills:** o link `.claude/skills` é local (fora do git); o clone sem ele só confere as skills.
  - **Sem código (respondido no recado):** lembrança pelo tópico da cena, 🏠 "sem vida própria" (só antes de pôr em
    cena), gatilho por tempo de jogo (fica por turnos de cena), `DESIRE_SILENT` com a NPC que não quer, técnica de obra
    vaga (vale a citação da fonte).

- 2026-10-22 · simulação `arquivo/playtest:dev/playtest/relacoes_sim.py` (cópia da klein, T000230 e T000234) · **NPC que entra na cena no turno** ganhava `NPC_MEMORY_IGNORED` com K que o 🫂 do `turn new` nunca mostrou. Resolvido: o aviso vale só para quem estava na cena do `turn new` (`apply.py#_check_npc_decisions`, `seen`), e o `turn add` mostra "🫂 Entram na cena" com o que quem entra quer e lembra (`turns.py#entering_lines`, `memory.npc_lines(present=…)`); teste em `test_knowledge.py`; na simulação, o aviso sumiu do pátio e do casamento.
- 2026-10-22 · klein_caelwyn T000223 · **O oráculo matou o pedido do jogador por um lugar comum** (resolvido com as decisões do autor pelo pop-up; simulação jogada antes, `arquivo/playtest:dev/playtest/relacoes/transcript.md`). O comum que o PC procura e a demografia sustenta existe: `certo` não vai ao dado (`ORACLE_CERTAIN`, `rules/checks.json#oracle.no_dice`, também no oráculo à mão do turno); o NÃO vale no escopo da pergunta, sem alargar (`gm/dice_and_oracle.md` §1 e §4). Na campanha: retcon só dos fatos (F0210, F0211, F0213 e os K1355–K1358), aprovado pelo jogador; a Casa do Sino é taverna embaixo e casa em cima. Junto, a pedido do autor: **cena íntima sem teto** (`content.md` §1.1; o corte no limiar vira escolha, antes dele segue evasão).
- 2026-10-21 · Grok Bot, `dante_silverhawk` T000097–T000104 (`origin/mestre-grokbot`, `e9d8e9e`…`3fb2ddb`) · **8 resolvidos**,
  três com decisão do autor pelo pop-up (as recomendadas); registro em `docs/research/grokbot_dante_t97_t104.md`.
  - **Grupo sem ficha no teste social (T000104):** `check --dc vs:<categoria> --vs _group_<nome>` (o grupo gravado ou
    nascido no turno resiste pela categoria).
  - **Bênção com o patrono só em witnesses (T000102):** recusada (`BLESSING_ACTOR`); o `PATRON_STINGY` traz `--actors`.
  - **Técnica de obra (T000099–T000101):** limite e contra-jogo só da obra ou da regra; sem contra-jogo na obra,
    `counter: "nenhum na obra (<fonte>)"` (`swordsmanship.json#technique_mechanics.from_a_work`).
  - **`@f<n>` em `revelations[].found` (T000099):** o `apply` troca; o `validate` avisa o que sobrou (`MYSTERY_BOARD`).
  - **`QUEST_SCALE` com dado de antes (T000099):** `resolved_by` `"dado:T…[,T…]"` e `"aliados"`, conferidos pelo engine.
  - **Rastro de magia (T000098):** `magic.json#trace` (prazo pelo rank, Percepção pelo terço passado, rank lido por quem
    tem rank igual ou maior, assinatura por quem já sentiu a mana).
  - **Saída do `train` (T000098):** linha 🎲 com o total; 🏋️ com o nome.
  - **`TURN_LARGE` no turno composto (T000097):** na cena, o registro de estado não conta; a criação segue contando tudo.

- 2026-10-21 · klein_caelwyn T000211 · **Id de agendado repetido; `--fulfills` achava o errado.** SCH0007–SCH0009
  estavam duas vezes, escritos à mão no T000142/T000143 (2026-10-11), antes do id do engine (`28b2b2a`, que já não
  repete). Agora o `--fulfills` fecha o pendente ou vencido com aquele id, e o `apply` recusa id repetido novo
  (`SCHEDULED_DUP_ID`, só o que o turno acrescenta; o legado fica). Os três repetidos da klein já estão `done`: nada a
  corrigir no estado. Sem aviso no `validate` (com as duas pontas fechadas, o legado não morde mais).

- 2026-10-20 · Grok Bot, `dante_silverhawk` T000086–T000096 (`origin/mestre-grokbot`, `abbee11`, `53bfb83`, `52042e2`) · **10 resolvidos**
  com as decisões do autor pelo pop-up; registro em `docs/research/grokbot_dante_t86_t93.md`.
  - **Sobrecarga × escala (T000090):** a escala é da ficha; o rank efetivo sobe um degrau só no choque de potência pura,
    até vantagem (`scale --potencia`; `ranks.json#scale_resolution.potency`); ⚙️ do `cast` diz isso.
  - **Poder nomeado lido como Herança (T000089):** no lance, o elemento declarado vence o "mapear por efeito"; nome
    ambíguo vira pergunta; efeito canônico na entrada (protocolo); ✨ do `cast` diz o poder herdado; redutor de custo
    na disciplina inteira, escrito.
  - **Contida vista (T000089):** passa por magia comum; efeito só da obra-fonte é inicial, com fama.
  - **⚖️ na auditoria (T000088):** linha de mecânica, vai na narração.
  - **`THREAD_STALE` com quadro cheio (T000086):** pede pergunta aberta ou passo rumo à verdade.
  - **`mundo:` sem oponente (T000092):** só o piso narrativo, sem vantagem nem desvantagem de 1 rank.
  - **Extras sem ficha (T000092):** portador `_group_<nome>` com `group: {who, size, where?}`.
  - **Manter efeito (T000092–T000093):** grátis; segundo efeito CON 10; dano CON 10 + dano; sempre ligado fora
    (`magic.json#sustain`).
  - **Ficha × categoria social (T000093/T000096):** o ofício também sobe a faixa da tarefa (6 feitos casuais da dante mudariam; klein nenhum).
  - **Ficha criada no turno (T000094):** o `check --turn` já a lê; a recusa sem `--turn` diz isso.

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000069/T000074 (`origin/mestre-grokbot`, `797d114`) · **Horas do tutor ao
  ensinar (decisão do autor):** a aula soma na arte de quem ensina, taxa 1 com a própria forma ao lado ou lutando com
  o aluno, 0,5 só corrigindo; reason `ensino:<aluno>` (`progression.json#tutor.teaching_hours`, ponteiro na
  `hours_rule`). Registro em `docs/research/grokbot_dante_t69_t74.md`.

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000051–T000067 (`origin/mestre-grokbot`, `aa3faf0`, `feaa2ab`) ·
  **Resolvidos** com as decisões do autor pelo pop-up; registro em `docs/research/grokbot_dante_t51_t67.md`.
  - **Bênção devida do `graca_livre` (T000060; decisão do autor, que troca a de `00d222e`):** livre quando quiser;
    passado o limiar, a cena em que ele aparece (agindo ou só presente) traz uma pequena ou o `apply` recusa
    (`PATRON_STINGY`); adiar UMA vez com `set blessing_deferred "<motivo>"`, sem zerar a contagem; "passageira"
    definida em `origins.json#patron.unasked_offer`; sem teto.
  - **`AGENCY` falso em fala de NPC e no menu (T000057, T000067):** só a prosa do narrador conta (5 falsos → 0).
  - **"Pai" ambíguo no menu (T000057):** título que serve a dois na cena vai pelo nome (`narration.md` §6 item 4).
  - **Convocação em cena (T000051; decisão do autor):** é agendado que já existe (`schedule +0|+1 --at`), linha no `rpg-turn`.
  - **Errata de menu selado (T000059; decisão do autor):** sem comando; o disco vale.

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000048–T000052 (`origin/mestre-grokbot`, `c05799a`) · **Resolvidos** em
  `7eaaf79`; registro em `docs/research/grokbot_dante_t48_t52.md`.
  - **Fala do PC em batidas sem dono (T000048, T000052):** a parte que volta depois da reação leva quem fala
    (`narration.md` §1); `SPEAKER` na auditoria de narração (10 de 88 falas do PC nas duas campanhas, todas no padrão).
  - **`SUMMARY_MAY_LEAK` falso (T000051, T000052):** só quando o summary narra o pensamento
    (`narration.json#summary_mind_verbs`); 13 avisos viram 6 e os 5 vazamentos reais ficam.

- 2026-10-19 · replay da poda (T000205–T000209, os 9 atritos de 2026-10-16) · **Resolvidos** em `00d222e`, com as
  decisões do autor pelo pop-up; registro em `docs/research/replay_poda_atritos.md`.
  - **Oráculo de outro fio (decisão do autor):** `ORACLE_FISHING` recusa antes do d100; `--thread` aceita qualquer fio
    ativo (sem quadro, sem `--serves`); de fio nenhum, `--seen`.
  - **Bênção do patrono (decisão do autor):** a oferta vem na cena em que ele age (nos `actors`), não pela
    importância que o GM dá.
  - **Salto sobre cena pendente (decisão do autor):** vira montagem com `--fulfills` e para na decisão do jogador.
  - **Figurante (decisão do autor):** quem decide com consequência ganha ficha no mesmo turno.
  - Engine: dono de cada K na saída do `apply`; `TIME_LABEL_CLOCK` diz o rótulo que cabe; nome só no menu não conta
    como aparição. Texto: etiqueta digitada vale como a do menu; o passo 4 do `gm/turn.md` aponta o aviso do mundo vivo.

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000038–T000043 (`origin/mestre-grokbot`, `2003eb7`, `5a8dca8`) ·
  **Resolvidos** em `855a8ad`; registro em `docs/research/grokbot_dante_t27_t38.md` (seção "Depois").
  - **Barreira antes do dado (T000040–T000041, bug):** ordem do autor, escala → acerto → reação → barreira só no que
    pousa; o `--esquiva` já vem antes (o `--prefer-dodge` pedido não precisa existir).
  - **Atacante muito abaixo (decisão do autor):** 2 ranks abaixo rola com desvantagem; 3+ não chega, sem dado
    (`auto_failure`, `ranks.json#scale_resolution.narrative_miss_if_rank_below_at_least`). O 20 natural segue sem
    reação (fica; o Grok recomendava o contrário em `783507e`). Só no ataque: check e disputas seguem a desvantagem
    (confirmado pelo autor). O T000043 do Grok fica como exceção da regra provisória, sem retcon.
  - De passagem: o `engine scale` age pelo rank de guilda do monstro.
  - Só registro: jargão de regra na prosa (T000039) e o segundo turno vazio (T000038, já é `TURN_EMPTY`).

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000027–T000038 (`origin/mestre-grokbot`, `a6aa8c4`; 15 itens) ·
  **Resolvidos** em `c9459ae`, com as decisões do autor pelo pop-up; registro em `docs/research/grokbot_dante_t27_t38.md`.
  - **Agendado vencido até a cena (T000033–T000034, decisão do autor):** o lembrete fica `due` e no recap até um
    `event|npc … --fulfills SCH…` (fecha pendente cumprido antes do dia também); o dia virando sem a cena, acontece
    sem o PC (`missed`).
  - **Traço fixo (T000029/T000033, decisão do autor):** `profile.fixed`, linha 📌 no `turn new` e no recap para quem
    está em cena e para o patrono.
  - **Turno vazio (T000027, T000038):** `TURN_EMPTY` (só esses 2 de 242 turnos aplicados).
  - **`set config` raso (T000028):** JSON Merge Patch. **`--uses @k<n>` (T000029)** e a pista do K do próprio NPC
    (T000033). **`SUMMARY_MAY_LEAK` (T000031):** a mensagem ensina o `event … --public`. **Som do poder
    (T000030–T000031):** `heritage.sound.variety`. **`campaigns/<id>/gm/`** documentado (convenção do autor). **Ofício
    do PC (T000030):** `meta.config` com o sim do jogador.
  - Só registro: bênção aceita em outro turno (a pequena não tem estado), Blut Vene dormindo (a ficha decidiu),
    `ORACLE_IS_CHOICE`, Blut Vene visível em repouso (erro de narração).
  - Regras 178 989 de 179 000: pago tirando o comando inteiro repetido das skills `rpg-world-tick` e `rpg-turn`.

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000025 (`origin/mestre-grokbot`, `7ad7212`; 2 abertos) · **Resolvidos**.
  - **`check --vs <id>` sozinho recusava:** em `d568f02`, sem `--dc` nem `--disputa` o `--vs` vale `--dc vs:<id>` (e
    segue alvo da escala); sem ninguém, o `BAD_ARGS` continua e cita o atalho.
  - **Intimidação de corte fora de "governo e corte":** só registro. O SM 5-A item 7a diz que o domínio define *onde*
    vale a vantagem; a lista de perícias de cada domínio é `config.background.domain_skills` da mesa. Se o jogador do
    Dante quiser, o Grok soma `intimidacao` a "governo e corte" num turno `meta.config`.
  - **"Ofício de nobre veterana" na ⚙️ (pergunta do autor):** o ofício de quem resiste **fica**; em `2e92666`, **dos
    dois lados**: quem age numa perícia social (PC ou NPC) soma o próprio `profile.social_category`, e a vantagem do
    antecedente soma junto (decisões do autor pelo pop-up). Nos 14 testes sociais das duas campanhas, nenhum resultado
    mudaria. Registro em `docs/research/grokbot_dante_t25.md`.

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000023–T000024 (`origin/mestre-grokbot`, `1155561`; 4 abertos, chegados no
  fechamento da leva anterior) · **Resolvidos** em `aac59d9`, com as decisões do autor (fazer já; pagar o texto
  cortando regra repetida); registro em `docs/research/grokbot_dante_t21_t22.md`.
  - **Linha 🔮 sem o d100 (T000023):** `narration.md` §6 item 2 (o 🔮 leva o d100) e a mensagem do `ROLLS`.
  - **Turno encadeado sem menu (T000023–T000024):** §6 item 4, turno que emenda no seguinte vai com `menu: null` (o
    engine já aceitava); o `MENU` reprovado lembra isso.
  - **Onde fica o PC no salto pedido (T000024):** `gm/time_and_world.md`, skip item 6: fica onde estava, sem ação
    nova, até o mundo vir a ele.
  - **`SUMMARY_MAY_LEAK` no visível (T000023):** registro; a dedução que repete o que se viu dispara o aviso; ela
    leva só a conclusão.
  - Cortes que pagam o texto: "leitura generosa" (`narration.md` §6 → ponteiro ao `gm_conduct.md`) e "ameaça nova
    entra no mapa primeiro" (`gm_conduct.md` §5; fica no `governance.md`, no AGENTS §13 e no `agents/world.md`).

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000020–T000022 (`origin/mestre-grokbot`, `b690de9`; 4 abertos) ·
  **Resolvidos** em `ce3afd1`; registro em `docs/research/grokbot_dante_t21_t22.md`.
  - **Linhas de dado no meio da prosa (T000021):** regra geral (decisão do autor): `policies/narration.md` §6 itens 2
    e 3, a linha entra no ponto da história em que acontece, o 🔮 antes do trecho que decide; o `narration_dna` muda.
    O klein já fazia assim em 64 de 77 turnos. A posição não é auditada (frágil); o **menu em bloco de código** é
    (`MENU`), e o exemplo do §6 item 5 saiu do bloco.
  - **Ficha nova copiada de molde (T000021):** `AC_DERIVED` recusa ficha criada no turno com CA acima do teto
    derivado, com a conta; ficha antiga segue no aviso `AC_UNSOURCED`.
  - **`turn add` com o pedaço entre aspas (T000021):** um argumento só é o pedaço inteiro.
  - **Iniciativa de NPC não marcada (T000020–T000022):** turno `meta.*`/`creation.*` não conta como cena nem dispara
    o aviso (no klein, 15 de 171 turnos relevantes contavam; no dante, 10 de 22); o aviso nomeia o último NPC que
    decidiu sem a marca.

- 2026-10-19 · Grok Bot, `dante_silverhawk` T000018–T000020 (`origin/mestre-grokbot`, `5abc838`; 9 abertos) ·
  **Resolvidos** em `70a4833`, com as decisões do autor pelo pop-up de 2026-10-19; registro em
  `docs/research/grokbot_dante_t18_t20.md`.
  - **Renome de um feito visto (T000020):** `social.json#fame.gain`, renome = "quantos ouviram" (SM §28), faixa por
    público (poucos +1–3, dezenas +4–6, centenas +8–12, região +15–20) e trava (público que já ouviu não move: poucos
    a partir de 30, dezenas a partir de 60), do PF2e (Reputation) e do Blades (rep por tier); o `[MANA]` da liberação
    vista e o `agents/world.md` apontam para ela. O +3 do Grok cabe na faixa.
  - **Som dos poderes (T000018):** regra geral, `origins.json#heritage.sound` (quem está na área do efeito ouve, volume
    pela escala, quem ouviu é testemunha).
  - **`ORACLE_IS_CHECK` em "há … que veem" (T000020):** **fica** (decisão do autor): a exceção "há/existe" quebraria o
    T000031 do klein ("há algum vestígio que os Seis Olhos percebam…"). A mensagem mandava "pergunte 'há…?'"; agora
    mostra o verbo a tirar ("há criados no pátio?").
  - **Auditoria sem 🎲/⚙️ (T000020):** o `ROLLS` lê o d100 do oráculo (`turn.oracle`) na linha 🔮, e a 🔮 não conta
    como prosa; no klein, 86 de 89 oráculos já aparecem.
  - **Oráculo sem `--turn` (T000020):** `ROLL_UNATTACHED` em `check`, `attack`, `oracle` e `initiative` sem `--turn`
    (com o turno proposto, se houver); o resultado vale como saiu e se cita na resolution.
  - **`--chant nome` sem fala (T000020):** o `cast` avisa canto fora do padrão (pleno): é pedido do jogador, e o texto
    é fala do PC.
  - **Sintaxe da bênção (T000020):** o `PATRON_STINGY` mostra `event … --extra '{"blessing": …}'`.
  - **Erros do `know` (T000019–T000020):** `source` e `confidence` inválidas listam os valores aceitos.
  - **`SUMMARY_MAY_LEAK` no visível (T000019):** nomes de personagem saem da conta (dante 7 → 3 avisos; klein 7 → 7,
    um falso a menos e um vazamento real a mais, T000023). O evento da Isolde segue avisando: o summary diz a dedução.

- 2026-10-18 · Grok Bot, `dante_silverhawk` T000014–T000017 (`origin/mestre-grokbot`, `72a6a2d`; 5 abertos e 1 fechado
  pelo autor) · **Resolvidos** em `f516fa6`; registro em `docs/research/grokbot_dante_t14_t17.md`.
  - **`cast` de cura imprimia dano (T000014):** `magic.json#healing_table.applies_to` (cura, desintoxicação): sem dano, o
    registro leva `healing` (a escada do SM §15), a linha diz "cura: …", e o 📐 do `--escala` tira "dano/área" e "obra".
    O ×0,5 da Coleta de Mana Pura não depende do canto: a regra corta pela disciplina do poder herdado
    (`origins.json#heritage.cost_reduction`, decidido em `46a4921`), e a cura tem "Dou a mim mesmo"; a desintoxicação, não.
  - **Sono no mesmo turno do gasto (T000014):** `recovery_due` lista quem gastou no próprio turno do descanso, marcado
    "gasto neste turno: recupera se foi antes do descanso" (o engine não sabe a ordem; o GM decide).
  - **`TURN_LARGE` com rolagem já no turno (T000014):** decisão do autor, avisar antes: o `turn new` conta as ações
    numeradas da fala (`turns.actions_in`) e, com 2+, lembra que dividir é antes de rolar; depois das rolagens o aviso
    só pede para enxugar. Recusado: `turn split` (mexe em rolagem, mana e selo).
  - **`npc --agent-state` trocava `reflections` (T000016):** reflexão é histórico; o apply acrescenta, sem repetir a que já
    está (`gm/memory.md`).
  - **Gancho de fio desatualizado (T000017):** o `session review` lista o gancho dos fios ativos tocados na sessão (id ou
    `related` num turno dela) para o DM reler.
  - **Feitiço com nome livre (T000014):** fechado sem regra pelo autor no Grok (o nome é estética com consequência; a
    resolução pelo poder registrado mais próximo está certa; só o feitiço que fica vai para a ficha).

- 2026-10-18 · Grok Bot, `dante_silverhawk` T000011–T000013 (`origin/mestre-grokbot`, `19c3f99`; 10 itens) · **Resolvidos**
  em `85d2bc9`, com as decisões do autor pelo pop-up de 2026-10-18; fontes em `docs/research/grokbot_dante_t11_t13.md`.
  - **CD social × faixa (T000012, T000013):** **fica como está** (decisão do autor: "ele tem 24 de Carisma e deve ser
    tratado assim"; "é efeito colateral, não tem problema ficar acima"). A faixa da tarefa contra ficha segue o atributo
    de quem resiste; o ofício pesa na CD quando há dado. Recusadas: a faixa contar o treino e o "pegar 10" do D&D 3.5.
  - **Fala longa do jogador em batidas (T000013):** regra geral em `policies/narration.md` §1 (nas partes e palavras do
    jogador, a reação de quem ouve entre elas, nenhuma fala nova do PC), paga com dois cortes de texto repetido no §2 e
    no §3; regras em 178 976 de 179 000 bytes.
  - **`TURN_LARGE` pela fala longa (T000012):** o `player_input` não conta no teto (não é texto do GM), e o aviso diz que
    a fala mora no `player_input` e o evento a resume.
  - **Cabeçalho (T000012, T000013):** `policies/narration.md` §6 item 1: todo turno abre com o 🧭, que mostra onde e
    quando o PC decide (o fim do turno, pedido do autor na mesa do Klein, T000062) e o 📅 que ele tem marcado; o
    `narration_dna` da mesa muda o formato e a repetição.
  - **Rumor antigo, 4 anos = 1440 (T000011):** `calendar.span_days`: `--since` do rumor e o dia do `schedule` aceitam
    `"-4 anos"`, `"+2 estações"`, `"3 semanas"` (pelo `calendar.json`; semana = 7 dias, como o `train`); número sem sinal
    segue o dia absoluto; rumor com `+` e agendado com `-` são recusados.
  - **`memory.amend --append` (T000011):** o turno novo traz `memory.amend: []`, e a forma do `engine/README.md` passa.
  - **`op remove` num campo de objeto (T000011):** sem `match`, tira a chave (`docs/state_format.md`); campo ausente é
    `PATH_NOT_FOUND`.
  - **Só registro:** improvisos gravados como fato no mesmo turno (F0017–F0020) e Persuasão, não Intimidação (T000012).

- 2026-10-18 · Grok Bot, `dante_silverhawk` T000010 (`origin/mestre-grokbot`, `76fabf3`; 6 itens) · **Resolvidos** em
  `63764a6`, com as decisões do autor pelo pop-up de 2026-10-18 (todas as recomendadas); medição e fontes em
  `docs/research/grokbot_dante_t10.md`.
  - **Iniciativa "depois do desjejum" vencida à meia-noite:** `next_initiative.at` (período de
    `calendar.json#day_periods`, como o agendado; `SCHEMA` fora dele). No próprio dia só vence no começo do período; o
    turno de horas a lista uma vez; o recap segue o relógio. 1 de 10 iniciativas gravadas nas duas mesas tinha hora.
  - **Bênção oferecida sem estado; oferta x uso de bênção concedida:** fechados **sem regra nova** (o autor: a pequena
    "vai embora", o que fica é a melhoria por marco, o patrono dá quando quiser; regra moldada num patrono não é
    agnóstica). Só a frase: em `gm/patron.md` e na skill `rpg-patron`, só a bênção grande e a de marco viram traço; a
    pequena fica no evento e some no uso (a Klein guardou 3 sortes de uso único como traço).
  - **Rumor em duas camadas:** `rumors[].started_day` no passado (`turn add rumor --since -N|<dia>`): o que o tempo já
    cobriu chega no mesmo apply; dia no futuro é `SCHEMA`. Medido: 4 rumores antigos escritos à mão como conhecimento
    regional (K0025 da Dante; K0017, K0018, K0280 da Klein), nenhum espalhado. O R0001 "chegar" à origem um dia depois
    é a regra (mesmo assentamento: 1 dia); a linha do tick agora diz "espalhou-se em <origem>, a origem".
  - **Só registro:** revelação por ação (Edric, pelo `wants`) e Leon filho de Greta (conferido).
- 2026-10-18 · Grok Bot, `dante_silverhawk` T000003–T000009 (`origin/mestre-grokbot`, `7fa93f7`; 19 abertos) ·
  **Resolvidos** em `28b2b2a`, com as decisões do autor pelo pop-up de 2026-10-18; registro e fontes em
  `docs/research/grokbot_dante_t3_t9.md`.
  - **CD 17 do Ivo (T000004):** a regra jogava qualquer Santo, de qualquer arte, na "mente treinada". Decisão do autor
    ("no D&D é comparado"; "meu Carisma contra o dele"): a resistência social contra ficha é 10 + mod do CAR (CON contra
    Enganação) + o treino do ofício (`social_dc.<categoria>.training`, +0 a +10); o rank de arte não conta; a "Vontade"
    (adaptação, sem base no SM) deixa de ser a resistência social e fica só como teste de quem resiste a medo ou
    pressão (o antecedente do Dante a usa em `domain_skills`; tirá-la travaria a campanha); `social_category` fora da tabela dá `SOCIAL_CATEGORY` no `validate`
    (a `klein_caelwyn` tem um: Matthias, "comerciante"). Vale para trás: Gerhardt e Lorenz deixam o 17 de 2026-10-12.
  - **Tom grosseiro (T000006):** como o Grok decidiu; uma linha em `gm/dice_and_oracle.md`.
  - **Fala do PC no menu e intenção sem palavras (T000004, T000006):** `policies/narration.md` §1 (opção de fala traz a
    fala e vai ao pé da letra; com só a intenção, uma frase mínima sem nada não declarado). Sem aviso do engine.
  - **Cabeçalho (T000004, T000006):** o `turn new` e o `turn add` imprimem o 🧭 (📍 · 🕰️ · 📅 só agendado com
    `agenda: true`); `policies/narration.md` §6 item 1.
  - **Montador (T000004–T000008):** peças `rumor`, `schedule`, `thread`; `turn add --help` com a tabela; rumor com
    `--event @n`. O "estado editado à mão" do fio não aconteceu (foi `op append` no turno). Prazo do plano = agendado.
  - **Nomes (T000004, T000006, T000008):** `aliases` de facção e de local; "Vossa" nos tratamentos; "Dan" vai em
    `profile.aliases` (já existia).
  - **`NO_IDS` na ⚙️ entre crases (T000006):** a linha de mecânica em `code` não é prosa.
  - **Memória sem emenda (T000007):** `memory.amend` acrescenta nota; o recap a mostra.
  - **Suprema travada (T000005):** `traits[].locked_until`, fora do `UNUSED_TRAIT`, destrava por marco (`TRAIT_LOCKED`).
  - **Revisão de vínculo só lista (T000009):** "fica" = linha em `history` com `change: 0`.
  - **Sem código:** iniciativa do mundo vivo (T000008, só registro).
  - **Achado da revisão "o SM é norte" (pedido do autor):** a lista de disputas era fechada no SM e recusava queda de
    braço e corrida. Aberta para casos de mesa com fonte (`facc401`): `queda_de_braco` (FOR), `corrida` (AGI),
    `debate` (CAR + ofício), `jogo_de_estrategia` (INT); no caso sem arte, a faixa do atributo é a escala.
  Testes: `tests/test_rules.py`, `test_narration.py`, `test_persistence.py`, `test_heritage.py`,
  `test_turn_builder.py` (os 7 novos reprovam no código anterior).

- 2026-10-18 · Grok Bot, criação de `dante_silverhawk` (`origin/mestre-grokbot`, `6aeeeb4`;
  `campaigns/dante_silverhawk/gm/criacao/sessao0_notas.md`, "Criação da campanha") · **Turno de criação com 106 KB e as lacunas C1–C4 e
  1–12.** **Resolvido** em `46a4921`, com as decisões do autor (pop-up de 2026-10-18; "o DM se perde em sessão
  longa"): aviso `TURN_LARGE` acima de 16 KB do que o DM escreve num turno (`universe.json#turn_size_cap`; 2× a
  mediana da `klein_caelwyn`, 7,9 KB; pega 5 de 201 turnos comuns, todos compostos) e **criação em três etapas** de
  até 32 KB pelo montador, uma ficha por lote (`gm/character_creation.md` §5; os 71 KB escritos no Dante dariam
  23,7 + 27,5 + 18,4 KB); `via: "fora:<quem>"` para quem contou sem ficha (C1); títulos de nobreza
  (`narration.json#honorifics`), `titles` e `aliases` de traço no vocabulário de nomes (C2); `truth.source: "@f<n>"`
  ou `"@<n>"` do próprio turno (C3); `happened` no feito de antes, só em `creation.*` (`EVENT_HAPPENED`), com a
  data narrada na crônica (7); o feito de antes visto que destravou o estágio grava a fama (`HERITAGE_FAME`, 8);
  `mechanics.barrier_off_when` + condição `dormindo` (4); estágio de liberação por poder, `cast --power`
  (`HERITAGE_AMBIGUOUS`), com o redutor de custo ainda por disciplina, como o Klein usa (6); `turn new` de criação
  sem ator (11). **Sem código:** 9 (a ficha do patrono segue o molde da `npc_apeiron`: atributos 20, mana 4000
  "calamidade"; o Grok fez certo, e o §5 diz isso); C4 (o `UNUSED_TRAIT` é o lembrete do uso obrigatório); 1, 3 e 5 já estavam no `main` (`d13262e`: escola própria, `revealed_to`,
  `BLESSING_STAGE`; o Grok criou a campanha antes dele); 2 (o piso do dial é regra: avisar o jogador); 10 (nomes
  aprovados). Testes: `tests/test_creation.py`, `test_heritage.py`, `test_narration.py`.

- 2026-10-18 · Grok Bot, `dante_silverhawk` T000001 (`origin/mestre-grokbot`, `6aeeeb4`) · **Turno aplicado pode
  ser sobrescrito em silêncio.** Dois agentes montaram a criação ao mesmo tempo e o segundo reescreveu por script o
  `turns/T000001.json` já aplicado; o estado ficou certo, mas o registro se perdeu. **Resolvido** em `5151395`, com as
  decisões do autor (selo no registro, sem trava por campanha, selo só daqui em diante): o `apply` grava `seal`
  (sha256 do conteúdo) e `campaign.json#sealed_from`; o `validate` e o `apply` idempotente acusam `TURN_TAMPERED`
  quando o registro muda, some ou volta a proposto abaixo do contador; turnos de antes do selo e os `applied: manual`
  ficam fora; `turn reseal <c> <T> --reason` para registro reconstruído com /retcon. Achado junto, do próprio
  engine: `attack --turn <aplicado>` gravava o custo da Herança ou da barreira no registro antes de recusar
  (`checks.py#_stage_inc`). Medido: nenhum turno alterado no histórico do git; nenhum falso positivo nas três
  campanhas. Pesquisa: concorrência otimista dos event stores (a `base_revision` já é isso) e a trava velha do
  `index.lock` do git. Testes: `tests/test_persistence.py#TurnSealTest`, `test_heritage.py`.

- 2026-10-18 · Grok Bot, crítica (b) (`origin/mestre-grokbot:dev/achados_grokbot.md`) · **JSON do turno escrito
  à mão (~11 KB), caro e propenso a erro.** Medido na `klein_caelwyn`: 23% dos `apply` recusados (68 de 299), ~25
  deles nas decisões de NPC (K de outro dono ou id ainda por dar; `perceived` com descrição ou com o `E…`
  adivinhado); o turno só encolhe ~12–16% por pedaços, então o ganho é o erro sair no pedaço. **Resolvido** no
  branch `claude/montador-de-turno-f1518e`, com as decisões do autor (lote com erro recusado inteiro; montador como
  caminho principal; o engine preenche `perceived`, ator, local e PV de ficha nova): `turn add` monta o turno
  proposto por pedaços (`op`, `event`, `npc`, `know`, `fact`, `menu`, `set`) e valida cada lote pelo próprio
  `apply` sem gravar (`dry_run`), sem copiar regra. As mensagens de `NPC_UNKNOWN_KNOWLEDGE`, `perceived` e tipo de
  evento passaram a dizer a correção, nos dois caminhos. Pesquisa: `docs/research/turn_builder.md`; plano:
  `b85dd9d:dev/plano_montador_turno.md`; replay: `arquivo/playtest:dev/playtest/montador_replay.py` (5/5 turnos reais com o mesmo estado).
  Testes: `tests/test_turn_builder.py`.

- 2026-10-17 · Grok Bot, revisão do build de `ulrich_silverhawk` (`origin/mestre-grokbot`, `e0321cb`) · **13
  lacunas novas (22–34).** As principais: escola criada fora do catálogo não tem mecânica; técnica sem dano;
  `attack` não confere a arma; aparar exige rank de espada; patrono `presente` sem regra de quem o vê; bênção
  sem estágio; CA de visão somando sem teto; mais a suspeita de dano 1d8 + 11d8 + 7. **Resolvido** em `d13262e`,
  com as decisões do autor:
  - escola própria na ficha, com o teto do catálogo (`SCHOOL_MECHANICS`);
  - arma no inventário ou conjurada (`WEAPON_NOT_CARRIED`);
  - `parry_with`;
  - `ac_max` que não soma;
  - **o patrono só o PC vê**, e mostrá-lo é marco a pedido do jogador (`PATRON_HIDDEN`, `PATRON_REVEAL`);
  - `traits[].stage` com a recompensa (`BLESSING_STAGE`);
  - PV da barreira pela tabela, e barreira que fere;
  - canto herdado pelo tipo e item carregado;
  - Miko nobre cobiçado.

  A suspeita de dano é a paridade golpe Rei = feitiço Rei (sem mudança). Os nomes de lugar ficaram livres.
  Detalhe e medições: `docs/research/grokbot_sessao0.md` (segunda leva).

- 2026-10-17 · Grok Bot, sessão zero de `ulrich_silverhawk` (`origin/mestre-grokbot`, `c5f8c6f` e `2c588fb`)
  · **21 lacunas de regra num build overpower com Herança conceitual, criação passo a passo pedida, nome
  repetido e cinco críticas estruturais.** Conferi cada afirmação no código e todas batiam, menos a de "176 KB
  por turno": esse é o total das regras, e o caminho quente tem ~41 KB. **Resolvido** em `e45b6e1`, com as
  decisões do autor pelo pop-up. O poder sem disciplina natural ancora num traço (`discipline: "heranca"`); a
  absorção tem teto de um descanso leve por dia (`ABSORB_CAP`); o dom emprestado reserva a mana do PC
  (`LENT_POWER`); há piso por dial (`POWER_BELOW_DIAL`); o teleporte da Herança vale com contorno; os filhos não
  herdam; a barreira vence o limite da obra-fonte; há maldição sob medida, vínculo declarado na criação e
  criação passo a passo a pedido; e entraram o `canon search` e o teste de fonte única. Ficaram como estão o PV
  no topo, o especialista × generalista e o caminho quente. O montador de turno (crítica b) roda em sessão
  própria (branch `montador-de-turno`). Pesquisa, decisões, bench e o que ficou de fora:
  `docs/research/grokbot_sessao0.md`.

- 2026-10-17 · Grok Bot, sessão zero (`origin/mestre-grokbot:dev/achados_grokbot.md`) · **`RETOMAR.md` é
  global, não por campanha.** O cursor era um só na raiz, e o `/fechar` de uma mesa (SESSÃO, Grok Bot, Dev)
  sobrescrevia o da outra; por isso o Dev nem podia gravar o seu. **Resolvido** em `eb29a0a`, com a decisão
  do autor (um cursor por mesa): `session close` grava `campaigns/<c>/RETOMAR.md`, `retomar --mode dev` grava
  `dev/RETOMAR.md`, `engine retomar` sem `--mode` lista todos, e o da raiz continua lido até a mesa dele
  fechar de novo. O commit de campanha virou `git add -A campaigns/<c> $(git ls-files --deleted -- RETOMAR.md)`,
  porque a forma antiga falha quando a raiz já saiu do git. Pesquisa: um arquivo por escritor, como o towncrier
  (sem conflito de merge); o `merge=union` foi descartado porque faz linha apagada voltar. Testes:
  `test_cursor_is_per_table`, `test_campaign_commit_survives_the_per_table_cursor`.

- 2026-10-16 · klein_caelwyn T000201 (reclamação do jogador no T000202, válida) · **Marca de NPC
  escrita com conhecimento da Terra e virada em gancho.** A marca de Mirabel ("repete o passo de pés com que
  Klein a desviou no duelo") disparou no treino, e o GM a descreveu como "meio giro curto no calcanhar",
  um pivô de boxe que ninguém do mundo nomeia nem usa com espada, e ainda pôs no menu uma opção para o
  PC perguntar por ele. Quem conhece aquilo é o reencarnado, então quem traz o assunto é o jogador. O GM
  tinha muita coisa para pôr na cena e escolheu justamente o detalhe que só faz sentido com saber de fora.
  Dificuldades do GM: (1) a marca que nasce de um gesto do PC (cópia de técnica da Terra) não diz como o
  NPC a enxerga com as palavras dele; (2) nada lembra o GM de que o narrador também não usa vocabulário
  da Terra para descrever o que um NPC faz, além da fala do NPC; (3) a opção de menu nasceu da própria
  marca, contra o "nunca como assunto". Proposta: quando a marca vem de algo do PC reencarnado, a ficha
  guarda como o NPC a vê ("o passo estranho do herdeiro"), e o narrador descreve só o efeito visível; e
  uma checagem no menu: opção que cita a marca do NPC = aviso.
  **Resolvido (`e774c89`), lendo a fala do jogador no SESSÃO ("o DM poderia colocar muita coisa, e pegou logo algo de
  conhecimento exterior"):** o vocabulário não era o problema (a ficha da Mirabel já fala com palavras do mundo); o
  foco e o gancho eram. `origins.json#…earth_teaching.player_brings` (o saber da Terra é do jogador: nem foco, nem
  gancho; a prosa mostra o que um nativo veria), "Marca, não bordão" ganhou "nunca como opção de menu", e
  `narration.md` §6.4 e a rubrica (Menu) dizem o mesmo. O detector "opção cita a marca" foi medido: 5 de 805
  opções, todas falso positivo, e não pega o T201; ficou regra.
- 2026-10-16 · klein_caelwyn T000181–T000198 (reclamação do jogador no T000199, válida) · **Traço único
  virou a personalidade inteira do NPC.** Kira (povo-cão) tem `unique: "Fareja o ar quando alguém
  interessante entra"` e o cânone diz que o contato físico é a gramática de afeto do povo bestial. O GM
  juntou as duas coisas e fez uma adulta cheirar o pescoço do PC em quase todo turno (T181, T182, T184,
  T185, T186, T198), até ler o dia dele pelo cheiro. Não é comportamento normal de adulto bestial: o
  traço é tique de cena (uma vez, como sinal), não o jeito de falar dela, e "contato físico" é toque de
  afeto (mão, ombro, abraço), não farejar gente. O jogador disse que o GM "está viajando". Dificuldades do
  GM: (1) `profile.unique` não diz com que frequência aparece, e o GM o trata como bordão a repetir;
  (2) a ficha de NPC não tem o que dá variedade (ofício em ação, opiniões, assuntos, o que ela quer da
  noite), então o GM preenche com o traço; (3) `canon/races/povos.json` não separa o que é traço da raça
  do que é caricatura. Proposta: `unique` com nota "uma vez por cena, no máximo"; campos `profile.topics`
  (2–3 assuntos que o NPC puxa) e `profile.habits` comuns de adulto; e uma linha no `policies/narration.md`
  contra o bordão físico repetido (mesmo gesto do NPC em turnos seguidos = erro).
  **Resolvido (`a50337e`), com pesquisa (`docs/research/npc_design.md`) e decisões do autor:** `profile.topics`
  (2–3 assuntos que a pessoa puxa sozinha) e o aviso `NPC_NO_TOPICS` para NPC em cena com `unique` e sem eles;
  "marca, não bordão" (no gatilho, uma vez por cena, nunca em beats seguidos nem como assunto); ficha de vários
  lados, `wants` concreto, a raça como pano de fundo (`gm_conduct.md`, `races.json#individual_variation`); rubrica.
  `profile.habits` ficou nos `topics` e no ofício. Detector de eco medido e descartado (73 de 163 turnos, ruído).
  A Kira não muda: o autor já resolveu a cena com o DM, e a regra vale para os NPCs novos.
- 2026-10-15 · klein_caelwyn T000190–T000192 (reclamação do jogador no T000193, válida) · **GM nerfou o
  Infinito e o estilo de luta do PC.** O menu do T192 ofereceu "abrir o Infinito só para a espada dele e
  aparar de verdade" e "gingar sem aparar", como se o Infinito ligado impedisse o corpo a corpo; o do T190
  ofereceu usar a espada do inimigo. A ficha já dizia o certo ("o que ele autoriza passa"; escola Deus-Norte,
  corpo é arma), e a sessão zero pediu Klein apelão como Gojo: luta de mãos nuas com o Infinito sempre
  ligado, apara com ele, bate com ele ligado. O GM leu "barrado antes do dado" como trava para o próprio
  PC. Dificuldades do GM: (1) nada na ficha diz em uma linha *como o PC luta* (estilo, arma ou não, como
  apara), e a régua do `recap`/`turn new` não mostra isso; (2) o `attack` diz "barrado" para o golpe que
  chega, mas não diz que o golpe que sai do PC passa, e o GM inventou a dúvida; (3) o "warm up" do jogador
  era uma referência (meme do Goku) que o GM não conhecia e preencheu com aquecimento de boxe, sem
  perguntar. Proposta: campo `profile.combat_style` (ou na voz do PC) impresso na régua 📏 do `turn new`, e
  uma linha no `attack` contra quem tem `always_on_barrier` lembrando que o barrado é só o que entra;
  referência cultural que o GM não conhece se pergunta em uma linha, sem inventar. Regra de mesa gravada na
  campanha no T000193.
  **Resolvido (`7f4452f`), sem regra da mesa:** a regra já existia (SM §39 erro 32), mas nada a punha na
  frente do GM ao montar o menu. Entrou `profile.combat_style` (opcional; como o personagem luta, nas palavras
  do jogador) na régua 📏 do `turn new` e do `recap`; o traço `always_on_barrier` aparece na régua com
  `origins.json#…always_on_barrier.outgoing` (só para o que entra), e o `attack` barrado diz que o portador
  segue agindo; `narration.md` §4 (opção não tira do PC o que a ficha dá) e `gm_conduct.md` §7 (referência do
  jogador que o GM não conhece se pergunta). Medido: 2 opções assim em 193 turnos, então sem detector.
- 2026-10-15 · klein_caelwyn T000189 (pergunta do jogador no T000190) · **Escala sem dado não tem
  comando.** Para saber se Santo contra Avançado era luta narrada (2+ ranks) ou estruturada, o GM rodou
  `check --skill atletismo --rank-of espada --vs-rank avancado --dc mundo:B` e anexou ao turno uma rolagem
  que não resolvia nada (CD 18 = `threat_dc.B`). O jogador estranhou a CD. Falta um modo de consulta
  (ex.: `check --scale-only` ou `engine scale <c> --actor --vs-rank`) que devolva a resolução de
  `ranks.json#scale_resolution` sem rolar nem anexar; e o `check --turn` poderia recusar `--dc mundo:`
  junto com `--vs-rank` (ameaça e alvo misturados).
  **Resolvido (`674a994`):** a causa era a skill `rpg-combat`, que mandava "Escala primeiro: `check … --vs`".
  Entrou `engine scale <c> --actor --rank-of --vs|--vs-rank` (compara os ranks por `ranks.json#scale_resolution`,
  sem dado nem log), e a skill e o `gm/combat.md` §0 apontam para ele. A recusa de `mundo:` com `--vs-rank` ficou
  de fora: sem a instrução errada, o combo não tem motivo, e apareceu 1 vez em 190 turnos. A rolagem do T189 não
  mudou nada (o turno a deixou "só como registro de escala"), então não há retcon.
- 2026-10-12 · klein_caelwyn T000178–T000181 (reclamação do jogador no T000181) · **Corpo do NPC não
  segue a raça.** O retcon do T178 trocou a raça de Nadia (para meio-elfa) e manteve o corpo da raça
  anterior (1,84 m, "corpo cheio de curvas"); o jogador estranhou. `rules/races.json` não tem faixa de
  altura nem de compleição por raça (só `individual_variation`), e nada no `apply` lembra de rever
  `profile.appearance` quando `profile.race` muda. Corrigido em jogo no T181 (1,68 m, esguia). Falta:
  faixa física por raça (altura, compleição típica) para ancorar a descrição e um aviso no `apply`
  quando `profile.race` muda sem `profile.appearance` no mesmo turno.
  **Fechado sem código (decisão do autor, 2026-10-13):** o aviso proposto não pegaria o caso (o T178 reescreveu
  `profile.appearance` no mesmo turno; o erro foi editar a descrição da raça antiga em vez de escrever outra); faixa
  de corpo por raça contraria `races.json#individual_variation` (SM §43: a raça dá fisiologia e cultura, não molde
  de corpo); 2 trocas de raça em 181 turnos, ambas no mesmo retcon, corrigidas em um turno.
- 2026-10-12 · klein_caelwyn T000125–T000164 (reclamação do jogador no T000165) · **Investigação sem
  linha: a pista lateral virou a investigação.** A pergunta do fio é quem pagou a flecha (outono de
  K439; Ossian recebeu "de uma casa de cima, em ouro", F0025). O livro-caixa não mostrou ouro sem destino
  no outono (F0081). O GM então perguntou ao oráculo "e fora do outono?" (F0083), achou os 7 ouros da
  primavera e passou ~40 turnos puxando esse fio (estrebaria, folha cortada, relevo, cavalariço velho,
  Jost, bilhetes, Hans, letra) **sem nunca dizer como ele se liga à flecha**. A ligação existe no estado
  (Walter, o valete que em K450 perguntava por quem procura o flecheiro, F0064, é a mão dos bilhetes e
  assinou o recibo dos 7 ouros), mas o jogador nunca a viu escrita, e ninguém mediu se a pista lateral
  pagava a pergunta central. **Correção do autor (2026-10-12, chat Dev):** o GM leu errado a frase do
  T000165. O fio de Ithriel **não** andava em linha: o autor o retirou no T000144 justamente porque o GM se
  perdia nele, e a ida à câmara do veio (T000079–T000084, um dia de jogo) gastou o tempo do jogador sem
  retorno nem compensação. Medido: das 10 perguntas ao oráculo sobre o disco (T071, T081, T083, T123,
  T143), só 1 deu SIM ("Ithriel lê a escrita"); as outras 9 deram NÃO ou "NÃO, mas" ("é um selo?", "há
  algo na câmara?", "ela achou um anel parecido?"). O disco nunca teve verdade gravada nem virou fio em
  `threads.json`, então a regra "pista central não morre num dado" não o protegia. No fio da flecha, a
  pista central (o livro do outono) foi ao oráculo no T000123 e morreu num NÃO; a solução (Walter) saiu
  de um SIM do oráculo no T000164, e não de uma verdade preparada; o `hook` do fio ficou 40 turnos sem
  atualizar e o relógio, em 0/8. **Leitura do autor: o GM se perde em fio longo, e não há sistema para
  isso.** As três recomendações do GM, abaixo, são parte da resposta; o diagnóstico e o que mais falta
  estão em `88334ff:dev/plano_fios_longos.md`. **Esperado:**
  (1) toda pista que o oráculo abre declara, no mesmo turno, a que pergunta do fio ela responde ou se é
  lateral; (2) o fio de mistério mantém um quadro da investigação (o que se sabe, a cadeia e as perguntas
  que faltam, de 1 a 3) que o recap mostra e cada achado atualiza; (3) pergunta de "pescaria" ao oráculo
  ("há algo estranho fora do outono?") só com a ligação à pergunta central no `--why`. O GM corrigiu em
  jogo no T000165: quadro gravado na memória persistente (importância 10), com as duas perguntas que
  fecham o fio. Suspeitos: `gm/dice_and_oracle.md` (investigação), `threads.json` (sem campo de quadro),
  `engine recap`, skill `rpg-turn`.
  **Resolvido (decisão do autor: P1+P2+P3+P5 de `88334ff:dev/plano_fios_longos.md`, verdade antes; `1e894de`):**
  fio de mistério com `threads.json#mystery` (pergunta, verdade por dado ou fato com `truth.source`, 3–5
  revelações com 3 caminhos, 1–3 perguntas abertas com a ligação); `oracle --thread --serves R<n>|Q<n>` (fora do
  quadro é recusado, `ORACLE_SERVES`; sem `--thread` e tocando o quadro, `ORACLE_FISHING`; a verdade entra no
  `ORACLE_HAS_FACTS`); validate `MYSTERY_NO_TRUTH`, `MYSTERY_BOARD`, `REVELATION_PATHS`, `THREAD_STALE`; quadro
  no recap (verdade 🔒 só GM) e no `/fios`; `gm/dice_and_oracle.md` §3-A. Réplica: a palavra não pega a deriva
  (flecha 3/16); quem pega é o `--serves` fechado. **O que sobrou (`88334ff`; o autor pediu para resolver, se
  servisse ao RPG, e sem compensação retroativa):** P4 e P6 juntas como "cena morta paga". Cena do fio
  (`intent.thread` ou oráculo `--thread`) sem mudança no quadro é cena morta; depois de 2 seguidas
  (`#mystery.dead_scenes`, `THREAD_STALE`), a próxima entrega a próxima revelação por outro caminho, com custo, e
  nunca a verdade inteira. P7 é regra: mistério retirado a pedido do jogador fica `dormant`, com a verdade
  guardada.
- 2026-10-12 · revisão do Dev (klein_caelwyn T000049–T000143) · **Treino em cena nunca chega ao relógio.** O
  Klein treinou 6 vezes em cena (19 h de espada, 1 h de barreira), gravadas em `training.<arte>.hours`, que só
  conta para a promoção de rank; o `engine train` (1 teste = 1 semana) nunca rodou. Perda hoje ≈ zero (11 dias
  de jogo, d20+10 dá ~10 de progresso por semana e o 1º marco pede 50), mas cresce com a campanha. Esperado: uma
  semana de treino = N horas de prática focada, e o engine avisa quando as horas desde o último teste somam uma
  semana. Suspeitos: `rules/progression.json#training_clock`, `engine session review`, `rpg-world-tick`.
  **Resolvido (decisão do autor: 20 h; `0983fd9`):** `training_clock.hours_per_week`; o clock guarda `hours_at`; o
  validate avisa `TRAINING_WEEK_DUE` e o `engine train` consome 20 h por semana. O Klein (19 h) ainda não dispara.
- 2026-10-12 · revisão do Dev · **Defesa e Estilo rasos.** O Estilo só vale para quem rola (quem ataca); quem
  defende não declara nada. Mecânicas de escola que o engine nunca lê: Deus-Água `parry_advantage` e
  `counter_on_parry`, Deus-Norte `feint_disarm_bonus` e `improvised_weapon_penalty`. A `--disputa aparar` existe,
  mas não se liga ao `attack`. Duas técnicas do Deus-Água (Espelho d'Água, Quebra de Feitiço) só valem
  defendendo e nunca podem ser usadas. Medido (`arquivo/playtest:dev/playtest/estilo_bench.py`): já hoje o Deus-Água vence 65–67%
  dos duelos entre iguais, porque o +2 de dano do Deus-Espada é 5% de um golpe de Santo e as armas do Deus-Norte
  não existem. Plano e decisões do autor em `88334ff:dev/plano_defesa_e_estilo.md`.
  **Resolvido (decisões do autor no plano):** defesa ativa depois do acerto (`attack --apara | --esquiva`, `--tecnica-alvo`, `--defesa-total`, `--protetor`; `combat.json#defense`), escolas vivas (Deus-Água vantagem e contra com folga ≥ 10; Deus-Espada nega a vantagem e soma 25% dos dados; Deus-Norte +2 em `finta`/`desarme` e arma improvisada), técnicas fiéis ao SM §20 (Golpe da Luz, Xeque Sujo, Roubo de Ritmo 3d20, Espelho d'Água, Quebra de Feitiço só ela apara feitiço), zonas (`encounter.json` engaged/far, `NOT_ENGAGED`, `--oportunidade`, recuar), iniciativa lista reação e Estilos, trava de mecânica sem leitor. Bench: todos os duelos entre iguais entre 41 e 61%. Réplica: os 4 ataques reais da campanha dão o mesmo resultado.
- 2026-10-12 · revisão do Dev · **Multiplicadores de treino mortos.** `progression.json#multipliers` tinha o ×2
  do reencarnado na infância (SM §5-A item 1) e a bênção Crescimento Acelerado (SM XI-4), e nenhum código os lia:
  a criança reencarnada treinava igual à nativa. **Resolvido:** a folga positiva da semana leva o produto dos
  `clock_factor` que valem (origem, fase da vida na data da semana, traço); falha desconta sem fator; juntos dão
  ×4 (decisão do autor). A rolagem guarda `from_day` e o apply refaz o fator. Infância de 7 anos com d20+3: 3
  marcos (nativo), 5 (×2), 6 (×4) (`bench_escala.py` P4). O Klein (18 anos, nunca usou `engine train`) não muda.

- 2026-10-12 · klein_caelwyn T000146 · **CD de furtividade contra gente sem ficha saiu da tabela
  errada.** Para passar sem ser visto pelos desertores, o GM usou `--dc threat:B` (18: CD para
  enfrentar uma ameaça B, `checks.json#threat_dc`). O certo era a Percepção passiva de quem vigia
  (vigias comuns, maga Intermediária; `people_rule`: cada um pelo rank da própria arte), como já vale
  para achar o que alguém escondeu (achado T000125). Os desertores não têm ficha, então `passive:<id>`
  não tem de onde ler, e o engine aceitou o 18 sem reclamar. O jogador notou: 18 está na faixa do teto
  mortal (`attributes.json#scale_bands`), e numa ficha comum (+0 a +2) passa uns 15 a 25% das vezes.
  Esperado: (1) CD de Furtividade, Enganação ou Intimidação contra pessoas = a passiva ou a categoria
  social de quem resiste, nunca o `threat_dc` do bando; (2) passiva para extra sem ficha, por categoria
  (comum, profissional ou rank da arte); (3) o `check` avisa quando uma perícia contra pessoas usa
  `threat:`. Suspeitos: `engine/checks.py` (spec da CD), `rules/checks.json` (passiva por categoria),
  `gm/dice_and_oracle.md`.
  **Em plano (2026-10-12):** o furo é maior que a furtividade: nada liga a CD a quem resiste. Plano, bench e decisões do autor em `88334ff:dev/plano_cd_quem_resiste.md`.
  **Resolvido (`9badbb5`, `a87f93f`, `0ac2f44`; decisões do autor no plano):** a CD se deriva de quem resiste (`checks.json#forms`): mundo (`mundo:<rank>`), pessoa (`vs:<id|categoria>`, a maior passiva; social pela natureza ou pelo rank, físico pela ficha), disputa (`--disputa`, lista fechada do SM). Ameaça ou número à mão em perícia de pessoa é recusado (`DC_WRONG_FORM`); `form`/`derived` no registro e `DC_SOURCE` na auditoria. Réplica nas 26 CDs reais: 9 mudam, 4 formas velhas recusadas, SM 5/5 (`arquivo/playtest:dev/playtest/cd_replay.py`).
- 2026-10-11 · klein_caelwyn T000143 · **Quest C narrada sem dado contra PC Santo.** O GM escreveu
  "quests C contra um PC Santo: 2+ ranks acima → sem dado", mas C = Avançado
  (`ranks.json#guild_rank_to_rank`): é 1 rank abaixo, então pede `check --vs-rank` (vantagem). O
  `apply` aceitou três quests C sem rolagem. Esperado: aviso quando uma quest C+ é concluída num turno
  sem rolagem e o PC está a menos de 2 ranks dela. Suspeitos: `engine/apply.py` (quests), `gm/turn.md`.
  **Resolvido (`28290b2`):** quest de guilda fechada sem dado do PC grava `resolved_by` (a arte 2+ ranks acima ou `"sem_resistencia"`); sem isso, `QUEST_SCALE` mostra a conta por arte. No histórico, dispara em T000058, T000123 e T000143; as quests D ficam caladas.
- 2026-10-11 · klein_caelwyn T000142–T000144 · **Opção de menu com fato inventado.** O GM pôs numa
  opção ("conta que achou outra pista do disco") um fato que não existia. O jogador escolheu, e o GM
  teve que "achar" a novidade depois, pescando oráculos (dois NÃO). O jogador pediu retcon do fio.
  Esperado: opção de menu e pergunta ao jogador só com fatos já gravados ou ações do PC, nunca uma
  descoberta futura. Suspeitos: `agents/narrator.md` (menu), `policies/narration.md` §6.5.
  **Resolvido (`5282907`):** `policies/narration.md` §6 item 4 e `agents/narrator.md`: opção e pergunta são ação ou fala sobre fato gravado; o que não está no estado vira a ação de buscar; fato ausente não se pesca com oráculo. Sem checagem no engine: um detector de palavras pegou 1 caso real em 565 opções e errou o T000074.
- 2026-10-11 · klein_caelwyn T000125 · **CD de "achar o que alguém escondeu" posta à mão.** Releitura do
  livro-caixa: o GM pôs CD 18 pela faixa B de ameaça (`⚠️ À MÃO`). O jogador apontou que isso supõe quem
  escondeu mais INT que Klein. O certo era a passiva de quem escreveu o registro (`passive:npc_odilia:INT` =
  13; o 10 rolado falha do mesmo jeito, então o resultado ficou). Esperado: a regra de investigação
  (`gm/dice_and_oracle.md`) dizer que pista escondida por alguém usa `passive:<autor>:ATR`, e o `check`
  avisar quando a CD de `investigacao` é número cru. Suspeitos: `gm/dice_and_oracle.md`, `engine/checks.py`.
  **Resolvido (`6d820ec`):** a regra de investigação diz que pista escondida por alguém usa a passiva de quem escondeu (INT em papel, AGI em objeto); `checks.json#skills.*.hidden_dc`, e a CD crua em Investigação/Percepção aponta a passiva no ⚙️.
- 2026-10-11 · klein_caelwyn T000130 · **Mandato de investigação sem poderes escritos.** O conselho votou
  (T000017) que "a investigação das tentativas fica com Sir Thomas", e o fato não diz o que ela pode ver,
  pedir ou copiar. No T000130, o GM fez Aurel tratar a cópia do livro do tesouro como algo que exporia o
  herdeiro. O jogador entende que a investigação sempre foi soberana e que isso era drama sem base. Esperado:
  quando um órgão (conselho, guilda, coroa) cria uma investigação ou um cargo, o turno grava o escopo
  (o que pode ver, de quem, com que ordem), e o GM não inventa limite que o estado não tem. Suspeitos:
  `gm/turn.md` (fatos de mandato), `rules/social.json` ou `rules/domain.json` (cargos e mandatos).
  **Resolvido (`d7a3288`):** `gm/turn.md` §4: mandato e cargo gravam o escopo no fato; o que o fato não limita não está limitado; NPC pode contestar, mas é fala dele.
- 2026-10-11 · klein_caelwyn T000129–T000130 · **Patrono `presente` + `graca_livre` ajuda pouco.** O
  jogador reclamou (de novo) que Apeiron só comenta: não oferece bênção pequena por conta própria, não traz
  sonho nem melhora de poder, e "não sabe" das coisas sendo um deus do infinito. As regras dizem o que ele
  pode dar (`origins.json#patron.asked_blessings`), mas não dizem com que frequência ele oferece sem ser
  pedido, nem o que um deus de fora sabe (`gm/patron.md` só diz "registre o que ele sabe"). Resultado: o GM
  joga no mínimo. Esperado: (1) uma cadência de oferta para `presente`/`graca_livre` (ex.: uma bênção pequena
  oferecida por cena relevante, `PATRON_STINGY` no `recap` como o `PATRON_SILENT`); (2) uma régua do que o
  patrono sabe (o que tem mana à vista dele desde que presta atenção; nunca mente; não lê mente sem escolher);
  (3) uma via para bênção grande e melhora de poder (pedido, marco ou sonho). Decisão do autor. Suspeitos:
  `rules/origins.json#patron`, `gm/patron.md`, `engine recap`.
  **Resolvido (`9902854`, decisão do autor):** `origins.json#patron.unasked_offer` (bênção pequena oferecida em cena de importância 6+; evento com `blessing`; `PATRON_STINGY` na janela do `PATRON_SILENT`), `#patron.knows` (vê tudo com mana à vista, nunca mente, não finge ignorância) e `asked_blessings.large_paths` (melhora de poder no marco e no sonho).
- 2026-10-11 · klein_caelwyn T000125 · **Agendado com hora entregue à meia-noite.** O SCH0014 ("conselho
  de manhã", dia 162008) virou `done` e gravou o evento "o conselho se reúne" quando o relógio passou da
  meia-noite, horas antes da reunião acontecer em cena. Esperado: agendado com hora (ou "de manhã") só
  dispara quando o relógio chega lá, e agendado que é cena com o PC presente vira lembrete, não evento
  fechado. Suspeito: o tick de agendados em `engine/world.py`.
  **Resolvido (`96a11a2`):** agendado com `at` (período de `calendar.json#day_periods`) vence quando o relógio chega; vencido hoje onde o PC está vira lembrete, sem evento; `SCHEDULED_NO_TIME` quando o texto cita um período sem `at`.
- 2026-10-11 · klein_caelwyn T000127 · **Ficha do PC fora da cena.** `pc_klein.location` ficou em
  `loc_palacio_de_prata` desde a posse, enquanto a cena estava no solar (T000121–T000126), e o `validate`
  não acusou. Corrigido no turno. Esperado: aviso quando o PC está em `scene.present` e a ficha aponta
  outro local. Suspeito: `engine/validate.py`.
  **Resolvido (`29dadf5`):** `SCENE_LOCATION_MISMATCH` no `validate` para quem está em cena com a ficha noutro lugar (o patrono fica de fora; 0 disparos no estado atual).
- 2026-10-10 · dev (decisão do autor sobre o achado do encantamento) · **A
  magia não passa pelo engine: falta a mecânica de falar a magia.** O autor
  decidiu que o padrão é encantado e anunciado; conjurar em silêncio é pedido
  do jogador (o `cast` já faz assim). O defeito real é outro: o DM não sabe que
  feitiço o jogador soltou, porque o Mushoku cataloga poucas magias (Bola de
  Fogo e poucas mais). ~~Medido: o `cast` nunca foi usado~~ **Remedido
  (2026-10-11, `arquivo/playtest:dev/playtest/magia_bench.py`):** o `cast` foi usado 20 vezes em
  7 turnos, e os 25 gastos de mana da campanha saíram todos do engine (`cast:`,
  `heranca:`, recuperação); a medição anterior estava errada. O defeito é este:
  o rank sai da cabeça do DM (17 de 20 batem com `ranks.json#impact_scale`; os
  3 erros são para cima, como seixo registrado como Avançado), a potência nunca
  é declarada (20 de 20 com ×1, maior gasto 50 de 4000) e a forma não fica no
  registro. O tanque de Calamidade nunca foi usado em escala.
  Esperado: o jogador declara o feitiço pelas três decisões do SM §14 (forma,
  potência, velocidade), e o engine resolve rank, custo, sobrecarga e escala.
  Arquivos suspeitos: `engine/magic.py#plan_cast`, `rules/magic.json#spells`,
  skill `rpg-turn`. **Resolvido (2026-10-11, decisões do autor 1–7, branch
  `worktree-magia`):**
  1. `--escala <rank>`: o DM lê o efeito na escada e o engine escolhe rank e
     sobrecarga (`route_cast`);
  2. `--mana N`: a potência usa o maior degrau que cabe, sem gastar a sobra;
  3. `--forma` obrigatória (`CAST_NO_FORM`);
  4. `--velocidade` só registro;
  5. quem conjura em silêncio encanta por padrão com o canto pleno (SM §17);
  6. o último rank só de conjurador desse rank (`effect_ceiling`; antes o
     Klein chegava a efeito Deus por 100 de mana);
  7. magia mista `agua+vento` com Avançado nos dois e CON CD 15 rolado pelo
     `cast --turn`, e falha que custa metade da mana (`CAST_MIXED_CHECK`).

  O aviso de mana gasta à mão ficou de fora (dispararia 0 vezes no histórico).
  O bench vai de 5/9 a 8/9; o M2 segue 🔴 porque mede o passado.

- 2026-10-10 · dev (`arquivo/playtest:dev/playtest/escala_replay.py`, 10 duelos Klein × Lorenz) ·
  **Crítico frequente entre Santos com Estilo.** Margem 10+ era crítico (dados
  em dobro, `rules/checks.json#degrees`, herança do PF2). O Klein ataca com +9
  contra a CA 13 do Lorenz; com a vantagem da Corte Celeste, critava em ~58%
  dos golpes, o dano médio ia de ~39 (8d8+3) para 65 e o duelo fechava quase
  sempre em 3 golpes. O `combat.json#critical` já dizia "padrão d20" (decisão
  do autor 2026-10-04). **Resolvido (2026-10-10, o autor reafirmou):** crítico
  só no 20 natural (`degrees.critical_success_margin: null`). Isso deixou a
  margem sem efeito no dano; medido em `arquivo/playtest:dev/playtest/margem_bench.py`, o autor
  escolheu a opção D: no golpe, "com sobra" (10–19) soma metade dos dados,
  "escala" (20+) e o 20 natural dobram, sem somar (`combat.json#critical.by_band`).
  Replay: dano médio 48, duelo de 3–5 golpes (mediana 4). A falha crítica ficou
  simétrica, só no 1 natural (decisão do autor 2026-10-11). Turnos antigos guardam o grau que tinham.

- 2026-10-10 · dev (`arquivo/playtest:dev/playtest/bench_escala.py`, decisões do autor no
  `dev/session-handoff.md`) · **O sistema não tinha escala para o jogador cego
  testar.** O sucesso não dizia o tamanho; 2+ ranks e atributo muito acima da
  tarefa ainda rolavam; Santo de PV 10–24 caía com 1–2 golpes; atributo
  sobre-humano não tinha imagem; deslocamento não existia; treino era só horas
  narradas; técnica era só texto. **Resolvido (branch `escala`, 2026-10-10):**
  folga 📐 no `check` e no `attack`; feito casual com `stats.casual_feats`
  (`CASUAL_FEATS_MISSING`); piso de PV Santo 160 / Rei 300
  (`PV_BELOW_RANK_FLOOR`); deslocamento por faixa de AGI (`speed_band`);
  `engine train` com relógio verificado pelo apply (`TRAINING_CLOCK`,
  `TRAINING_SPEND`); técnica com mecânica e origem (`--tecnica`,
  `TECHNIQUE_MECHANICS`, `TECHNIQUE_INCOMPLETE`). O replay de turnos reais
  passa 21/21. Ajuste de ficha da `klein_caelwyn` vai por OOC.

- 2026-10-10 · dev (leitura do SM §17–18 + `engine cast` na `klein_caelwyn`) ·
  **Sobrecarga ×10 saía mais fraca que ×5.** O `cast` do Klein com `--rank santo
  --overcharge 10` imprimia "rank efetivo santo", e com ×5 imprimia "rei". O canto
  pleno sobre ×5 (×15 efetivo) caía do mesmo jeito. Causa: o ramo `oc >= 10` de
  `engine/magic.py#overcharge_effect` devolvia 0 rank a mais. **Resolvido
  (2026-10-10):** ×10 vale no mínimo 1 rank acima e continua evento narrativo (SM
  §18); `rules/magic.json#overcharge.x10` diz isso. O teste em `test_fidelity.py`
  reprova no código antigo. Nenhuma conjuração ×10 na campanha (o `cast` nunca foi
  usado), então nada muda no histórico.

- 2026-10-07 · `klein_caelwyn` T000119 · **TIME_LABEL_CLOCK lê "tarde da
  noite" como "tarde".** A cena gravou "tarde da noite do dia 7" com o
  relógio às 22:32, e o aviso pede 12h–18h. "Tarde da noite" é noite alta em
  português. Esperado: a expressão "tarde da noite" (e "de madrugada") não
  conta como período "tarde". Arquivo suspeito: o checador de
  TIME_LABEL_CLOCK. Causa: o checador fica com o período de nome mais
  longo. "Tarde" e "noite" têm o mesmo tamanho, e no empate vence o
  primeiro da tabela. "De madrugada" já funcionava (a palavra "madrugada"
  está na tabela). **Resolvido (2026-10-07):** "tarde da noite" (22h–2h)
  entrou em `rules/calendar.json#day_periods`, sem código, porque o nome
  mais longo já vence. O teste em `test_world_tick.py` reprova sem a linha.
  Os 87 rótulos de cena da campanha foram reconferidos contra o relógio:
  sobram 3 avisos, e todos são divergências reais da história (T038, T044,
  T093). Também lidos no transcript: `ORACLE_HAS_FACTS` parou a pergunta do
  livro-caixa (T000123) mostrando o F0025, e o DM seguiu com `--seen`, como
  devia. O `PC_ITEM` (capa no T112) e o `NO_IDS` (`.json` no T123) só
  aparecem na auditoria do fim de sessão. Ficam assim: dos 8 `PC_ITEM` da
  campanha, só uns 4 eram falha real (o anel do T043 era de NPC, e a troca
  da faixa pelos óculos no T080 é regra de mesa, M0040). Por isso não viram
  recusa no `apply`.

- 2026-10-07 · `klein_caelwyn` T000104/T000112/T000115 · **Fato errado não
  tem como ser retirado por retcon, e oráculos se contradisseram.** No
  T000104, o oráculo perguntou se "alguém de fora da Casa Caelwyn" pediu
  pelo flecheiro (SIM), e o F0062 gravou "um homem de fora da Casa
  Caelwyn". No T000112, o DM perguntou se "o homem voltou" (SIM) e se era
  "gente da própria casa Caelwyn" (SIM), e no T000113 o oráculo disse que
  era o valete de Gerhardt. O DM não conferiu o F0062 antes de perguntar. O
  jogador aprovou o retcon "mesmo homem" (os vigias não o reconheceram).
  Hoje `world/facts.json` não aceita `set` nem `retract` (PERMISSION, campo
  dedicado `facts`), então a correção entrou como fato novo e o F0062
  continua com o texto errado. Esperado: (1) `facts: [{"retract": "F…",
  "reason": "retcon:…"}]` num `meta.retcon` (ou numa correção aprovada), como
  já existe para conhecimento e rumor; (2) talvez um aviso quando a pergunta
  do oráculo contradiz um fato gravado sobre o mesmo sujeito. Arquivos
  suspeitos: `engine/apply.py` (facts), `gm/dice_and_oracle.md`. **Causa
  achada no Dev:** a resposta do oráculo só virava fato se continuasse no
  campo `facts` do turno, e o script do DM, ao preencher o turno, troca esse
  campo inteiro. Assim, 14 das 42 respostas nunca chegaram a
  `world/facts.json`, entre elas a errada do T000104 e todas as do valete
  (T000112, T000113). O estado não tinha como "responder" na hora de
  perguntar. **Resolvido (2026-10-07):** (1) `facts: [{"retract": "F…",
  "reason": "retcon:…"}]` só em `meta.retcon` (`RETRACT_RETCON_ONLY`). O
  fato fica marcado `retracted` e sai da consulta. (2) O `apply` grava a
  resposta pelo registro `oracle` do turno. A resposta antiga que ficou sem
  fato gera o aviso `ORACLE_FACT_MISSING`, e se grava com `facts:
  [{"oracle_of": "T…"}]` com o turno de origem. (3) Antes de rolar, o
  oráculo procura fatos que dividem 4 palavras de 5 letras ou mais com a
  pergunta (`rules/checks.json#oracle.recorded_facts`). Achando, recusa sem
  dado e mostra os fatos (`ORACLE_HAS_FACTS`); `--seen` confirma que eles
  não respondem. Medido na campanha, pararia 7 das 42 perguntas, entre
  elas a do "homem que voltou", com o F0062. Testes em `test_knowledge.py`
  e `test_rules.py` (reprovam no código antigo). Numa cópia da campanha, as
  14 respostas foram regravadas, o F0062 e a resposta errada do T000104
  foram retirados, e o `validate` ficou limpo.

- 2026-10-07 · `klein_caelwyn` T000112 · **NAME_UNREGISTERED acusa nome de
  técnica herdada que está na ficha.** A narrativa cita "Jutsushiki Junten:
  Ao" e "Jutsushiki Hanten: Aka", nomes exatos de
  `pc_klein.abilities.heritage[].name`. O apply avisa que "Jutsushiki,
  Junten, Hanten" não têm ficha, local, facção nem cânone. Antes, só com
  "Aka", avisou do mesmo jeito. Esperado: os nomes (e as partes deles) de
  `abilities.heritage` e `abilities.techniques` do PC contam como
  registrados, porque são vocabulário do PC (origins.json
  `names_are_pc_vocabulary`). Causa: o vocabulário do aviso
  (`narration.name_vocab`) lia nome, apelido e alias de guilda da ficha,
  mas não as `abilities`. "Ao" escapava só por ter duas letras, e "Aka", na
  segunda vez, porque vinha depois de dois-pontos. **Resolvido
  (2026-10-07):** os nomes de `abilities.heritage`, `techniques` e `traits`
  de toda ficha entram no vocabulário. O teste em `test_narration.py`
  reprova no código antigo. Na campanha, as narrações do T000109 ao
  T000113 e todos os nomes da Herança do Klein (Muryōkūsho inclusive)
  passam sem aviso.

- 2026-10-07 · `klein_caelwyn` S0005 · **`UNUSED_TRAIT` cobrava bênção
  passiva.** O `auge_eterno` e a `protecao_do_patrono` do Klein nunca
  importaram em cena desde a criação (106 turnos, 5 sessões, um arco
  fechado). O aviso saiu nos dois `validate` da sessão, e o DM não fez
  nada. Levado ao autor, que decidiu: as duas são passivas. O Auge Eterno
  para o corpo no auge e já está valendo o tempo todo. A Proteção só
  dispara num golpe que mataria, e o DM não inventa história para ter esse
  golpe. Crescer continua pelo patrono (`bencao_melhoria`). **Resolvido
  (2026-10-07):** `rules/origins.json#mandatory_use.passive`. Passiva é
  `"passive": true` no catálogo (a `protecao_do_patrono` já vem marcada)
  ou no traço da ficha (bênção sob medida), e fica fora do `UNUSED_TRAIT`.
  O teste em `test_world_state.py` reprova no código antigo. Numa cópia da
  campanha, marcar o `auge_eterno` limpa o aviso.

- 2026-10-07 · `klein_caelwyn` T000104–T000105 · **A fama do Wyn não tinha
  onde morar.** Achado no transcript, na recuperação de fama. O DM perguntou
  ao jogador e marcou como trabalho de Dev. Os rumores R0004, R0005 e
  R0007–R0009 contam feitos do "Wyn", o nome de guilda do Klein
  (`guild.alias`). Eles estavam gravados como do `pc_klein`, e
  `world/fame.json` só tinha uma fama por região. A cidade não sabe que o
  Wyn é o herdeiro, então somar esses feitos ao renome do Klein vaza o
  segredo (somados, passariam de 60 em Ars). Deixá-los de fora apaga a fama
  do Wyn e também a reação da Igreja a ela. Além disso, a origem da fama
  (`FAME_UNSOURCED`) aceitava qualquer rumor que já tivesse chegado à
  região: um rumor do Wyn bastava para subir o renome do herdeiro. O
  jogador aprovou deixar os rumores do Wyn fora da fama do Klein (T000105).
  **Resolvido (2026-10-07):** a fama é do nome que a região conhece (SM §28
  e §29, "o nome vira marca e fama"; `rules/social.json#fame.names`). A
  fama sob outro nome do PC (`profile.aliases`, `guild.alias`) fica em
  `world/fame.json#names.<nome>.regions`. O rumor leva `"as": "<nome>"`, e
  um rumor já gravado se marca com `{"rumor": "R…", "as": "<nome>"}` no
  campo `rumors`. Cada nome só sobe com rumor que o conhece por aquele nome
  (ou com evento ali). Nome que a ficha não tem é `REF`. O
  `FAME_NOT_RECORDED`, o `engine fame`, a reação à anomalia (limiar 60 por
  nome) e a `session review` mostram o nome. O teste em `test_sainthood.py`
  reprova no código antigo. Numa cópia da campanha, marcar os cinco
  rumores e gravar a fama do Wyn em Ars passa no mesmo turno, e a
  `klein_caelwyn` continua válida.

- 2026-10-07 · `klein_caelwyn` T000101 · **DNA da narração mandava
  `[Antecedente: Satoru Gojo]`, e o `apply` recusava.** Esse DNA vinha de um
  pedido do jogador no T000005. A etiqueta de antecedente ficou presa aos
  domínios no 3cb65d7 (26 etiquetas genéricas em 68 menus). O jogador
  explicou a intenção: a vida anterior **era** o Gojo, e o PC continuaria
  sendo ele, com outro nome e outro corpo. Isso é o caminho 1 do SM XI-5-A
  (herança de alma), mas o projeto não tinha onde gravar "a alma era esse
  personagem" nem regra de voz. A sessão zero do Klein registrou "alma
  própria, personalidade parecida", e o antecedente dele é um físico. O
  jogador pediu a regra geral: um Goku reencarnado com outro nome tem a
  narração na personalidade do Goku, com as falas dele, e a etiqueta
  `[Antecedente: Goku]`. **Resolvido (2026-10-07):**
  `config.background.soul = {name, work, voice}`
  (`rules/origins.json#existing_character_paths.soul_echo`). A voz sai em
  todo `turn new` e no `recap` (régua 🎭). `[Antecedente: <nome>]` vale
  com a alma declarada, dentro do teto de etiquetas. Campo incompleto é
  recusado (`BACKGROUND_SOUL`). O `gm/character_creation.md` manda dizer
  na proposta se a alma é a do personagem ou própria. O teste em
  `test_narration.py` reprova no código antigo. Depois o jogador escolheu a
  opção B: `soul.kind` é `alma` (caminho 1) ou `inspirada` (alma própria
  com a personalidade do personagem, sem trocar a vida anterior; régua
  "🎭 Voz inspirada em …, alma própria"), e `kind` fora disso é
  `BACKGROUND_SOUL` (teste em `test_narration.py`, que reprova sem o
  `kind`). Assim o Klein declara a voz do Gojo e mantém o físico. A voz
  foi pesquisada e está no DNA (commit de campanha `db32c61`). A ficha foi
  alinhada no T000102, e o `soul` do Klein é gravado pelo DM num turno
  `meta.config`.
- 2026-10-07 · `klein_caelwyn` T000097–T000098 · **Entrega agendada feita em
  cena se repetiria no tick.** Achado na revisão do transcript (o jogador não
  anotou nada). As recompensas SCH0010, SCH0011 e SCH0013 foram marcadas para
  hoje (dia 162005), para serem entregues em cena. O tick só olhava
  `status: pending` e o dia, e nada fechava o agendamento quando a recompensa
  já tinha sido entregue. Na virada do dia, o ledger ganharia uma segunda
  entrega fora de cena ("Ulrich entrega o anel"). No mesmo turno, o
  T000097 agendou com `event.type: "reward"`, um tipo inválido. O `apply`
  aceitou, e o erro só viria no tick do dia marcado, recusando um turno sem
  relação com o agendamento (o DM trocou o tipo por acaso). **Resolvido
  (2026-10-07):** o tick fecha sem evento o agendamento com `reward_of` cujos
  feitos já foram pagos ("📅 agendado já entregue em cena"). O `validate`
  (logo, o `apply` que agenda) recusa agendamento pendente com tipo de evento
  inválido (`SCHEMA`). Testes em `test_rewards.py` (reprovam no código
  antigo). Na cópia da campanha, o anel entregue em cena fecha o SCH0010 sem
  repetir a entrega.

- 2026-10-07 · `klein_caelwyn` T000094 · **Retcon não conseguia retirar
  rumor.** O retcon do T000093 precisava tirar o R0010 ("Calamidade"); o
  campo `rumors` do turno só criava rumor, e o tick entregaria o R0010 no
  dia 162006. **Visto também no transcript:** o `REWARD_DUE` saía em todo
  `apply`, porque o contador ("há 51/52 turnos") fazia o filtro de "aviso
  novo" (60d01f9) tratá-lo como novo; e o DM planejava "marcar o duelo como
  feito", o que não se faz (o ledger não se edita) nem é preciso.
  **Resolvido (2026-10-07):** `rumors: [{"retract", "reason"}]` só em
  `meta.retcon` (`RETRACT_RETCON_ONLY`): marca `retracted`, o tick não
  entrega mais, deixa de ser fonte de fama e retira o conhecimento que já
  espalhou (`via`); o aviso de pé ignora contador solto (nunca id) na
  comparação; `reward_of` paga feito antigo não marcado, pelo rank da
  importância (`docs/state_format.md`). Testes em `test_knowledge.py` e
  `test_rewards.py` (reprovam no código antigo); `recompensa_stress.py`
  24/24 (na cópia, o R0010 já entregue também para).
- 2026-10-07 · `klein_caelwyn` T000093 · **Dois achados do jogador.** (1)
  **Teste não pedido, perícia contrária e falha invertida:** ele pediu um
  efeito respeitoso na posse; ninguém resistia; o DM rolou Intimidação
  contra a corte, e a falha virou medo e "Calamidade". O `gm/dice_and_oracle.md`
  já dizia "sem resistência, sem dado", mas nada no `check` o obrigava. Em
  93 turnos, houve 4 testes sociais do PC: T003 tinha etiqueta escolhida,
  T019 e T042 tinham quem resistisse (Mirabel, Gerhardt), e só o T093 não
  tinha nenhum dos dois. (2) **"As recompensas boas nunca chegam":** a
  dívida M0024 estava paga no estado (E000067, E000073, E000087, E000109),
  mas com convite, chave de arsenal, lanterna e caderno: eco, que o jogador
  quer como motor de história e não como pagamento. Faltava engine: a regra
  de eco aceitava qualquer coisa dada como quitação, e só 3 feitos tinham
  `feat`. **Resolvido (2026-10-07):** `check` recusa teste social do PC
  sem etiqueta escolhida e sem `--vs` (`CHECK_UNASKED`) e com perícia
  diferente da etiqueta (`SKILL_NOT_CHOSEN`); falha do PC imprime ↪️
  "menos efeito, não o oposto" (`rules/checks.json#degrees.failure_meaning`).
  Recompensa vira conta própria em `rules/rewards.json` (catálogo, testes,
  peso e USO HOJE do NARUTO RPG, seção 55; aqui por feito, não por arco):
  `feat_rank` obrigatório em feito novo; evento `reward_of` + `reward`
  com categoria do catálogo, rank ≥ o do feito (D paga D, S beira o
  divino), entrega que muda a ficha no turno dela e bênção só para PC com
  patrono (melhoria A+, nova S). A entrega pode ser marcada numa data
  (`scheduled` com `reward_of`, até 30 dias). Atributo pode vir, mas só de
  corpo ou bênção, com o porquê, +1 (+2 em S) e no máximo 1 a cada 4
  recompensas. `REWARD_DUE` (7 dias ou 10 turnos) no validate, no recap e
  no `turn new`; na campanha, E000066 e E000093. Testes em
  `test_rules.py` e `test_rewards.py` (reprovam no código antigo);
  roteiro `recompensa_stress.py` 21/21.
- 2026-10-07 · `klein_caelwyn` T000082–T000090 · **Lidos no transcript do
  jogo (nenhum anotado em Abertos) e pedido do jogador.** (1) **Patrono
  `presente` virou voz na cabeça** (T000081, T000089): o SM XI-3 dá o
  quanto o patrono aparece, não a forma; "voz e sonho" é o texto do
  `ativo`, e o DNA da campanha, que dizia o certo, só é lido no início da
  sessão. O jogador pediu a forma do Apeiron (corpo e lugar na cena) como
  régua do `presente`. (2) O `apply` repetia **todo aviso já existente**
  da campanha (`UNUSED_TRAIT` em todo turno), e o DM passou a filtrar a
  saída com `grep -v`. (3) A recusa de arquivo gerenciado dizia "use o
  campo dedicado do turno" sem dizer qual (T000082: `config`). (4)
  `remove` com seletor (`inventory.carried[id=x]`) era `BAD_OP` (T000084).
  **Não eram defeito:** o "fim da tarde" de T000083 estava certo pela
  tabela (15:50 é a segunda metade da tarde; a "correção" do OOC é que
  errou); o treino do corpo creditado na espada foi escolha do DM (as
  trilhas `training.<chave>` são livres). **Resolvido (2026-10-07):**
  `rules/origins.json#patron.dials.presence_form` e `rules.patron_ruler`
  (régua 🌌 no `recap` e em todo `turn new`; `gm/patron.md`, skill
  `rpg-patron`); `apply` mostra só os avisos que o turno criou;
  `agents/permissions.json#engine_managed` nomeia o campo de cada arquivo;
  `ops.py` aceita `remove` pelo seletor. Testes em `test_fidelity.py`,
  `test_inventory.py` e `test_agent_limits.py` (reprovam no código antigo).
- 2026-10-06 · rodada `esboco_menu_stress` (sem turno de jogo) · **Achado
  na rodada:** 2 vermelhos que já existiam antes desta rodada. Completar um
  esboço com `stub: false` e `stats` ainda `null` derrubava o validate
  (`AttributeError` → `BAD_INPUT`, sem dizer o que faltava); o roteiro
  copiava a ficha do Benedikt, que virou esboço na campanha real.
  **Resolvido (2026-10-06):** `engine/validate.py` trata `stats`/pools null
  como ficha sem números (`SCHEMA`); roteiro usa a ficha do Thomas. Teste em
  `test_world_state.py` (reprova no código antigo); roteiro 23/23.
- 2026-10-06 · `klein_caelwyn` T000081 · **Pedido do jogador: teste de
  perícia ofertado como em BG3, com o engine dizendo atributo, perícia e
  proficiência; e o impacto cotidiano fraco ("um soco meu deveria ter
  impacto até de voar").** Visto: o check recebia `--attr` cru; a vantagem
  do antecedente ia por `--adv` à mão, e 26 das 52 etiquetas dos menus eram
  `[Antecedente]` genéricas (o "oferecia toda hora"); o dano já estava na
  escala certa (soco Deus-Norte Santo 7d8+4 = 36 em T000029), mas a prosa
  narrava pelo FOR 16 e o "impacto cotidiano" era uma linha sem apoio do
  engine; CAR e CON efetivos são 22 (21+: lenda ambulante). **Decisão (com
  o jogador): tabela de perícias, sem bônus de proficiência** (os números do
  SM ficam iguais; a competência é o rank da arte e o antecedente).
  **Resolvido (2026-10-06):** `rules/checks.json#skills` (14 perícias nos
  seis atributos, com verbos e artes que somam rank); `check --skill`
  (atributo pela tabela, `SKILL_ATTRIBUTE`, `SKILL_ART`) e `--domain`
  (vantagem do antecedente só para o PC, num domínio que cubra a perícia em
  `config.background.domain_skills`; `ANTECEDENT_DOMAIN`;
  `BAD_DOMAIN_SKILLS` no validate); o apply confere o menu
  (`MENU_TAG_ATTRIBUTE`, `MENU_TAG_ANTECEDENT`, `MENU_TAGS_MAX` com
  `rules/narration.json#menu_tags.max_tagged` 2; no histórico: 2 de 68
  menus acima do teto, nenhum atributo trocado, as 26 de antecedente
  reprovariam); régua 📏 do PC (`rules.scale_ruler`: atributo efetivo com
  impacto cotidiano no casual, rank da arte a sério, corpo como arma) no
  `turn new`, no `recap` e na faixa de cada check; `narration.md` (impacto
  cotidiano: casual × a sério, narrar abaixo do piso é nerf; etiquetas).
  Deixado de fora: o alarme "atributo alto sem uso" (empurraria dado em
  cena sem oposição) e a "visão de jogo" (vantagem de INT do reencarnado,
  `origins.json`), que não está na ficha do Klein. Testes em
  `test_rules.py` e `test_narration.py` (reprovam no engine antigo).
- 2026-10-06 · `klein_caelwyn` T000081 · **"Eco do Infinito"** (item 4 do
  pedido de perícias): não existe na ficha e não era um traço a criar. O
  jogador confirmou que era outra coisa: o CAR +4 vem do Fragmento do Vazio
  (`poder_conceitual_heranca`) e o cabelo é só aparência. (**Correção:** o
  +4 não está "no 18": a ficha guarda o valor base 18 e o engine soma o
  traço uma vez, então o CAR efetivo é **22**, como todas as rolagens desde
  T000003 mostram; o mesmo vale para o CON com os Seis Olhos.)
  **Resolvido (2026-10-06):** nada a mudar na ficha nem nas regras.
- 2026-10-06 · `klein_caelwyn` T000075–T000078 · **Dito pelo jogador no chat
  de jogo:** a falta de aresta com Ithriel, Nayra e Bettina **não era furo**:
  são cortesãs, a noite de T000067 foi paga, e o jogador as deixou fora do
  vínculo de propósito; o vínculo de Ithriel começa no disco (T000071). O
  OOC do Dev errou ao chamar isso de furo e deixar o nível "pelo que as cenas
  construíram"; o DM inflou para 3/2/2 com romance (T000075). Correção
  aprovada: Ithriel 1, Nayra 0, Bettina 0, sem romance (T000077–T000078).
  **Diagnóstico do retcon em dois turnos:** o `apply` já isenta `meta.retcon`
  do limite de ±1; o T000076 era `meta.ledger` e por isso levou `BOND_JUMP`,
  e a mensagem não dizia que correção de número é retcon, então o DM concluiu
  que "o engine não isenta retcon". **Pedido do jogador na mesma rodada:**
  NPC de história com vínculo baixo (Ithriel) não pode ficar parado, e
  "iniciativa" de quem só tem plano próprio (Greta: a fama do Wyn; Cordélia:
  a discrição da casa) é avançar o plano, quase sempre fora de cena, não vir
  procurar o Klein. **Resolvido (2026-10-06):** `world.has_own_reason`: sem
  data, vence quem tem vínculo ≥ `bond_at_least` OU intenção/objetivo
  ativo/plano (hoje: Cordélia, Greta, Ithriel, Liese; Nayra e Bettina fora).
  `BOND_JUMP` aponta o `meta.retcon` (um turno só). `BOND_UNRECORDED` pede o
  nível honesto (serviço pago não sobe; 0 é válido). `bond_rules` ganhou a
  linha do serviço pago. Docs: `gm/time_and_world.md` ("Mundo vivo": quem
  entra no ciclo, o que é iniciativa, vínculo honesto), `gm_conduct.md`,
  skill `rpg-turn`. Testes em `test_world_tick.py`, `test_family.py` e
  `test_fidelity.py` (reprovam no código antigo).
- 2026-10-06 · `klein_caelwyn` T000053–T000074 · **Pergunta do jogador:** o
  mundo proativo "meio que parou" nos últimos turnos: é da história ou falta
  algo? (cartas de Mirabel e Bertram chegaram; e aparecer, se declarar,
  querer treinar?) **Diagnóstico:** o projeto já tem tudo isso
  (`gm_conduct.md` "NPC de vínculo": procurar o PC, declarar-se, pegar gosto
  pelas coisas dele, pela `trajectory`); o que faltava era o gatilho chegar
  ao DM. Três furos: (1) o contador `npc_initiative_every_turns` só aparecia
  no `recap` da abertura da sessão; o dia 4 inteiro (T000052–T000067, 15
  turnos) passou sem ninguém tomar iniciativa e sem aviso; (2) NPC sem
  `next_initiative` nunca vencia por data (Liese, vínculo 4, sem iniciativa
  desde T000035); (3) a noite com Ithriel, Nayra e Bettina não gravou
  vínculo nenhum (**corrigido depois:** não era furo, era escolha do
  jogador; ver T000075–T000078 acima).
  A parte recente (madrugada, Klein sozinho no quarto) é da história.
  **Resolvido (2026-10-06):** `apply` lista `Mundo vivo…` no turno quieto
  (nenhum NPC além do patrono decidiu, não é combate); alarmar todo turno
  passado do limite daria 36 de 73 no histórico, o turno quieto dá 2
  (T000031: Klein sozinho pela cidade). `initiative_due`: NPC de vínculo
  (`cast_rotation.bond_at_least`) sem agenda vence (na campanha real, só a
  Liese entra). `BOND_UNRECORDED` (aviso) em cena íntima sem aresta com o
  PC. Docs: `gm/time_and_world.md`, `gm_conduct.md`, skill `rpg-turn`.
  Testes em `test_world_tick.py` e `test_fidelity.py` (reprovam no código
  antigo); `iniciativa_stress.py` 18/18 com o caso Liese;
  `cena_intima_stress.py` 27/27. Narração e regras de cena não mudaram.
- 2026-10-06 · `klein_caelwyn` T000074 · **Visto no chat de jogo:** Klein
  dorme da madrugada (03:40) até a manhã do mesmo dia 5 e o engine não lista
  a recuperação; o DM teve de procurar a regra (aplicou certo, à mão). No
  histórico, o mesmo gatilho errou ao contrário: T000067 (conversa das 17:50
  à 01:40) listou "Recuperação" só por virar a data, e T000051 listou a mana
  que o próprio turno já tinha devolvido. Causa: a pendência estava presa à
  virada do dia (`end_abs > start_abs`), não ao descanso, e lia só a ficha de
  antes. **Resolvido (2026-10-06):** `engine/world.py` `rested()` — o
  gatilho é turno `rest.*`/`time.rest`, um dia inteiro de tick/skip, ou
  `time.rest` declarado num turno composto; `recovery_due` lista só quem
  estava abaixo do máximo antes E continua depois. Documentado em
  `gm/time_and_world.md`, `gm/combat.md`, `docs/state_format.md` e skill
  `rpg-turn`. Quatro testes em `tests/test_world_tick.py` (reprovam no
  código antigo). Sem estresse: nenhum roteiro cobre descanso e o unitário
  basta.
- 2026-10-06 · `klein_caelwyn` T000067 · **Pedido do jogador (continuação):**
  trazer do NARUTO RPG o que faz o NPC de vínculo ser pessoa e andar sozinho.
  **Resolvido (2026-10-06):** `policies/gm_conduct.md` "NPC de vínculo":
  `agent_state.trajectory` (`TRAJECTORY_MISSING`), `profile.unique`
  (`PERSON_INCOMPLETE`), `profile.flaw` opcional (pedido do jogador: nem toda
  pessoa tem), `profile.intimate` (`INTIMATE_UNDEFINED`), o NPC pode iniciar,
  três travas. `content_flags: nudez` exige `profile.body` de quem se despe
  no beat (`exposed`; `BODY_UNDESCRIBED`), e a auditoria mede `BODY_SHOWN`.
  Corpo e roupa do PC são ação do jogador (`PC_ITEM`; NARUTO 53-5).
  Estresse `arquivo/playtest:dev/playtest/cena_intima_stress.py` 15/15, que achou e corrigiu
  dois furos: BODY_UNDESCRIBED duplicado (alvo também em participantes) e
  `exposed` vazio lido como ausente.
- 2026-10-06 · `klein_caelwyn` T000067 · **Achado do jogador:** a cena íntima
  inteira coube num turno (despir, "a noite inteira era deles", +470 min,
  manhã seguinte); o jogador não pôde reagir a nada, e a nudez saiu genérica
  ("branca e comprida como uma vela"). Causas: o projeto não tinha a
  altitude de cena do NARUTO RPG (beat × cena × montagem); e a regra "não
  inventar traço físico" com fichas que só descrevem o corpo vestido deixava
  o GM sem material. O mesmo risco vale para combate perto do PC.
  **Resolvido (2026-10-06):** `policies/narration.md` §1-A (cena íntima e
  combate no patamar do PC rodam em beats; pular só a pedido, com
  `skip_requested`); o engine recusa `BEAT_SKIPPED` (turno
  `intimidade`/`sexual` acima de `rules/narration.json#scene_altitude`,
  30 min). §5: a ficha cresce no mesmo turno quando a cena mostra o que ela
  não descreve, e o ofício de descrição do NARUTO RPG; `content.md` §2:
  nudez de adulto com anatomia concreta (decisão do autor transposta);
  rubrica com a dimensão 9 (descrição e ritmo, /18). Teste em
  `tests/test_fidelity.py`. Combate: só regra escrita (as lutas da campanha
  até aqui foram por escala, legítimas); trava de engine se reincidir.
- 2026-10-06 · `klein_caelwyn` T000065 · Conhecimento automático das
  testemunhas vaza deduções privadas. O resumo do evento E000103 dizia
  "Cordélia, Nayra e Bettina o ligam ao herdeiro Caelwyn". O `apply`
  copiou o resumo como `witnessed` para todas as testemunhas, inclusive
  Ithriel (K0493), que **falhou** no teste de dedução e não devia saber
  disso. A dedução de cada uma estava certa em `knowledge_changes`
  (`deduced`, `secret`), mas o resumo a espalhou. Esperado: o `apply`
  avisa quando o `summary` de um evento cita o conteúdo de um
  conhecimento `secret`/`deduced` do mesmo turno, ou o conhecimento
  automático usa um resumo "visível" separado (ex.: `public_summary`).
  Na ficção, Ithriel fica sem saber (K0493 não foi usado nas decisões
  dela). Arquivo: `engine/apply.py` (conhecimento das testemunhas),
  `docs/state_format.md` (eventos).
  **Resolvido (2026-10-06):** o `apply` avisa `SUMMARY_MAY_LEAK` quando o
  turno dá a só parte dos presentes uma dedução ou segredo que o summary
  cita (≥ 25% das palavras de 5+ letras da crença; no histórico da
  campanha, eventos sem relação dão 0–0.09 e os vazamentos 0.36–0.75: 6
  avisos em 66 turnos, T000049 e T000065 entre eles). `public_summary`,
  quando existe, é o que as testemunhas aprendem. Teste em
  `tests/test_knowledge.py`; doc em `docs/state_format.md` (eventos).
- 2026-10-06 · `klein_caelwyn` T000065 · Nota de GM, não defeito: juntei
  quatro rolagens numa linha 🎲, e a auditoria `ROLLS` reprovou (uma
  linha por rolagem). Está certo assim; fica anotado só para quem ler a
  auditoria.
  **Sem mudança (2026-10-06):** nota de GM; a regra de uma linha 🎲 por
  rolagem fica (gm/narration_review.md).
- 2026-10-06 · `klein_caelwyn` T000055 · `engine narration --turn
  T000055` acusa `NO_EARTH: conceito da Terra em fala: Terra`, mas
  "Terra" ali é a **disciplina mágica** (menu "segurar a abóbada com
  Terra, de Santo" e linha "✨ Terra, Santo, silenciosa"), não o planeta.
  A lista `rules/narration.json#earth_terms` tem "Terra" com maiúscula, e
  o nome da disciplina também vem com maiúscula. Esperado: "Terra" como
  disciplina (perto de rank, magia, Santo, feitiço, ou nas linhas
  ✨/⚙️ e no menu) não conta; só "a Terra"/"na Terra" como mundo de
  origem. Arquivo: `engine/narration.py` (NO_EARTH),
  `universes/mushoku_tensei/rules/narration.json#earth_terms`.
  **Resolvido (2026-10-06):** linha que começa com símbolo (⚙️ ✨ 💧…) e
  opção de menu não são fala (o "Terra" vinha da linha ⚙️, "rank
  terra=santo", que tem travessão); termo com maiúscula só casa com
  maiúscula ("terra" é chão); "Terra" saiu da lista e virou padrão do
  planeta ("a/na/pela/à Terra", fora "Terra Sagrada"), em
  `earth_terms.patterns`. Teste em `tests/test_narration.py`; T000055 100%.
- 2026-10-06 · `klein_caelwyn` T000056 · O traço `bolso_do_viajante`
  (Bolso do Vazio, inventário dimensional) não existe no modelo de carga:
  tudo vai para `inventory.carried`, e o `validate` soma o peso contra a
  FOR (`OVERLOADED`). Para guardar o cristal, o disco e uma cobra do
  tamanho de três barcos, gravei os itens com `weight_kg: 0` e a tag
  `vazio`, um remendo. Esperado: um contêiner previsto (ex.:
  `inventory.void` ou itens com `container: "vazio"`) que não conta no
  peso, com a capacidade, se houver, vinda do catálogo do traço. Arquivo:
  `engine/validate.py:191` (carga), `docs/state_format.md` (inventário),
  `rules/origins.json` (traço).
  **Resolvido (2026-10-06):** item com `"container": "bolso_do_viajante"`
  fica no traço (catálogo com `mechanics.dimensional_storage`) e não pesa;
  contêiner que o dono não tem é recusado (`CONTAINER_UNKNOWN`). Capacidade
  ficou de fora: o SM não dá número; entra quando um traço declarar. Teste
  em `tests/test_inventory.py`; doc em `docs/state_format.md`.
- 2026-10-06 · `klein_caelwyn` T000056 · A quest reclassificada de D para
  C pela regra de Konrad foi recusada com `QUEST_REWARD` (50 cobres fora
  da faixa C), antes de a recompensa ser negociada em cena. Gravei o piso
  da faixa C (100) com `reward_reason` dizendo que o valor está em
  aberto. Esperado: um estado previsto para "recompensa a acertar" (ex.:
  `reward.pending: true`, que o engine aceita sem valor até a quest
  fechar). Arquivo: checagem `QUEST_REWARD` em `engine/validate.py`.
  **Resolvido (2026-10-06):** `reward.pending: true` = recompensa a acertar
  em cena; a faixa não é cobrada até a quest fechar, e concluir com pending
  é recusado (`QUEST_REWARD_PENDING`). Teste em `tests/test_fidelity.py`;
  doc em `docs/state_format.md` e `rules/guild.json#reclassification`.
- 2026-10-05 · rodada de iniciativa (Dev) · **Ideia, não defeito:** com o
  intervalo fixo, o elenco inteiro vence a iniciativa no mesmo dia (13 NPCs
  no dia 162007 da `klein_caelwyn`), e o tick lista todos de uma vez.
  Possível: escalonar pelo plano de cada NPC ou por um desvio determinístico
  por id. Decidir com o autor. Arquivo: `engine/apply.py`
  (`_check_npc_decisions`), `rules/social.json#npc_initiative`.
  **Resolvido (autor pediu, 2026-10-05):** cada NPC tem a sua fase no ciclo
  (md5 do id mod intervalo), na janela [P − P//2, P + P//2]; quem age no seu
  dia volta em P exatos. Simulação (`arquivo/playtest:dev/playtest/iniciativa_fase_sim.py`,
  P 2/3/5/7, elenco 5–150): desvio fixo 0..2 / 0..4 espaça menos e corta o
  ritmo (NPCs agem 33%/66% menos com P=3); desvio aleatório centrado deixa
  aglomerados; a fase mantém o ritmo e fica perto de teto(N/P). Testes em
  `tests/test_world_tick.py`; estresse 17/17 (13 NPCs viram turmas 4/6/3).
  Elenco grande pesa N/P por dia em qualquer esquema (se virar
  problema: intervalo por importância do NPC é decisão do autor).

- 2026-10-05 · `klein_caelwyn` T000049–T000052 · Aurel e Seraphine agiram
  com `"initiative": true` e seguiram em "Iniciativa vencida" até o GM
  gravar `next_initiative` à mão. **Resolvido:** sem `next_initiative` na
  decisão, o `apply` empurra a próxima para o dia do turno +
  `rules/social.json#npc_initiative.default_interval_days` (3, o que o GM
  gravava à mão), se a atual já venceu; a data do GM sempre vence; reação
  sem iniciativa não limpa. `engine/apply.py`, `test_world_tick.py`,
  `arquivo/playtest:dev/playtest/iniciativa_stress.py` (8/8).

- 2026-10-05 · `klein_caelwyn` T000050 · `ORACLE_IS_CHECK` recusou uma
  pergunta de existência por "se encontram" (= reúnem-se). **Resolvido:**
  `rules/checks.json#oracle.reflexive_not_ability` — "encontrar" e "achar"
  com "se"/"nos" colado (antes ou depois, inclusive "encontrou-se",
  "acha-se") são fato; sem o pronome continuam tentativa ("Thomas encontra
  a casa?" segue recusada). Furo conhecido acrescentado: "Thomas se acha
  capaz?" (opinião de NPC) passa. `engine/rules.py`, `test_rules.py`.

- 2026-10-05 · `klein_caelwyn` T000046 · Turno `meta.ledger` sem narrativa
  apagou o menu servido em T000045. Causa: `_apply_scene` limpava o menu
  em todo turno "relevante" (e o tick do mundo também). **Resolvido:** só o
  turno com `narrative` consome o menu. `engine/apply.py`,
  `test_persistence.py`.
- 2026-10-05 · `klein_caelwyn` T000046 · Ossian e Benedikt Arnholt,
  citados e nunca vistos, ganharam aparência de espera e atributos 10.
  **Resolvido:** ficha **esboço** (`stub: true`, só nome e status): não
  rola, não é alvo, não conjura (`STUB_SHEET`), não entra em cena antes de
  ser completada (`STUB_IN_SCENE`). A rodada achou mais um bug: `engine
  narration` quebrava com `appearance: null`. Estresse:
  `arquivo/playtest:dev/playtest/esboco_menu_stress.py` (23/23, inclusive a migração das
  duas fichas).

- 2026-10-05 · `klein_caelwyn` T000031/T000044 (pergunta do jogador sobre o
  oráculo) · 3 de 5 consultas trocaram teste de personagem por cara ou
  coroa: "há vestígio que os Seis Olhos percebam?" (50%, NÃO) ignorou a
  escala do Klein; "Thomas descobriu/achou?" ignorou a ficha do Thomas; o
  NÃO virou fato permanente e travou a pista. **Resolvido com o autor:**
  quem age? → `check`; investigação em duas partes (existe? oráculo → acha?
  check); pista central não morre num dado; `--why` obrigatório
  (`ORACLE_WHY`); recusa de pergunta de capacidade antes de rolar
  (`ORACLE_IS_CHECK`, `rules/checks.json#oracle.ability_words`, também no
  `apply` para oráculo à mão); respostas "SIM, mas"/"NÃO, mas"; tabela do
  oráculo saiu do Python (`DEFAULT_ORACLE`) para o `checks.json`.
  Estresse: `arquivo/playtest:dev/playtest/oraculo_stress.py`.
- 2026-10-05 · rodada do oráculo · **Bug:** `check --vs-rank` sem `--vs` era
  ignorado em silêncio — o Klein (Rei) lendo um rastro de rank D rolou dado.
  **Resolvido:** `--vs-rank` sozinho resolve por escala, e `threat:<rank>`
  com `--rank-of` aplica a escala pelo rank da ameaça (faixa inferior é
  narrativa, SM §34). `engine/checks.py`, `test_rules.py`.
- 2026-10-05 · rodada do oráculo · `dev/playtest/driver.py` quebrava no
  Windows (saída lida em cp1252). **Resolvido:** UTF-8 explícito.

- 2026-10-04 · `klein_caelwyn` T000007 · "Tobi da estrebaria" citado sem
  ficha passou porque o `MENTION_UNREGISTERED` só lê a lista `mentions`.
  **Resolvido:** a prosa é lida (`engine/narration.py#unregistered_names`):
  palavra com maiúscula fora do começo de frase ou fala, que não é nome de
  ficha (nem `guild.alias`), facção, local ou cânone, que não aparece com
  maiúscula nas regras do universo nem em minúscula no universo ou nas
  narrações, e não é pronome de tratamento (`narration.json#honorifics`).
  Aviso `NAME_UNREGISTERED` no `apply` e checagem `NAMES` no `engine
  narration`. Na campanha achou só casos reais: Ossian (o flecheiro, sem
  ficha), Benedikt Arnholt, Rua do Malte e Rua dos Tecidos (sem local).

- 2026-10-05 · `klein_caelwyn` fim da S0001 · `PERSIST_FIRST` acusava 33
  turnos. Causa: 3 palavras soltas de 5+ letras da ficha futura ("cabelo",
  "olhos") casam com qualquer narração longa. **Resolvido:** casa só pares
  de palavras em sequência, sem atravessar pontuação e sem os pares que 2+
  fichas compartilham ("cabelo grisalho"); exige 2 pares. Campanha: 34 → 0.
  Perdeu-se um caso de borda real (o porteiro Osric em T000011, cuja "libré
  celeste" é da casa toda). `engine/narration.py`, `test_narration.py`.
- 2026-10-05 · `klein_caelwyn` abertura da S0002 · Cena "começo da noite do
  dia 3" com o relógio às 15:30. **Resolvido:** `validate`/`apply` leem o
  período e o "dia N" do `scene.time_label` e avisam `TIME_LABEL_CLOCK`
  fora de `rules/calendar.json#day_periods` (folga de 1 h). Pendência de
  jogo: avançar o relógio da `klein_caelwyn` até o começo da noite.

- 2026-10-05 · `klein_caelwyn` T000020/T000036 → retcon T000040 · Mirabel
  pediu para aprender "aquilo dos pés" (gingado do boxe, origem Terra) e
  depois mandou bilhete MARCANDO a aula na hora da missão. O retcon do jogo
  apagou até o pedido, e isso foi longe demais. **Decisão do autor:** o NPC
  que viu pode PEDIR (com palavras do mundo); só o PC decide ensinar; nada
  vira compromisso na agenda do PC antes do sim dele; ensinado, o NPC
  aprende o gesto pela regra de treino, nunca o conceito.
  `rules/origins.json#origins.reincarnated.earth_teaching`, `agents/npc.md`
  (Nunca: comprometer o tempo do PC), `gm/knowledge.md`. Sem checagem no
  engine: tom imperativo e agenda implícita não são visíveis no estado.

- 2026-10-05 · `klein_caelwyn` T000037/38 · (1) Quest "D que vira S" sem
  reclassificação e (2) o GM chamou de recompensa o que o jogador construiu.
  **Resolvido com o autor:** (1) `rules/guild.json#reclassification` — a
  guilda reclassifica pelo relatório e paga pela faixa nova. (2) SM §38-A
  lido ao pé da letra: consequência não é eco; eco é o mundo dar ou oferecer
  (`rules/social.json#victory_echo`, com escala local→mundo e dinheiro na
  faixa de quest do rank da escala). Feito marcado `feat: true`; eco com
  `echo_of` + `echo_kind`. Avisos `ECHO_MISSING` (7 dias sem eco) e
  `ECHO_ONLY_NEGATIVE` (só medo/cobiça) no `apply`, `validate` e `recap`.

- 2026-10-05 · `klein_caelwyn` T000027 · Escolta longa não pagava o tempo
  fora (faixa fixa por rank, sem diária nem custeio). **Resolvido:**
  `rules/economy.json#escort` — quest de escolta grava `escort_days` e o teto
  vira `daily[rank]` × dias (D 2–10, C 20–100, B 40–200 cobres/dia…);
  comida, pousada e montaria são do contratante, à parte; o cartão paga
  pelo rank da quest, e contratar alguém pelo nome paga pela fama dele
  (contrato privado ou `reward_reason`); a estrada roda em montagem
  (`travel.json#conduct`). Engine: `QUEST_REWARD` aceita o teto da diária.
- 2026-10-05 · `klein_caelwyn` T000027 · Fama esquecida por 26 turnos.
  **Resolvido:** aviso `FAME_NOT_RECORDED` (no `apply` e no `validate`)
  quando um rumor com o PC em `about` foi entregue numa região sem linha
  em `world/fame.json`.
- 2026-10-05 · `klein_caelwyn` (T000017 duelo; pergunta do jogador) · O
  PC "overpower" não parecia overpower: o Infinito do contorno ("sempre
  ligado, barra o que atravessa o espaço; golpe ≤ rank = 0 mana") não
  existia no engine — a espada da Mirabel rolou contra CA 15 e errou por 1;
  e o Ilimitado não chegava ao golpe (soco = 1 + FOR). Corrigido com
  mecânicas OPT-IN da ficha (nenhum traço do catálogo as liga; outra
  campanha não muda): `mechanics.always_on_barrier` (o `attack` barra antes
  do dado; acima do rank custa a mana do rank do golpe com o redutor da
  Herança; sem mana, cai) e `mechanics.heritage_strike` + `attack
  --discipline` (golpe carregado pela técnica herdada, com rank, dano,
  escala e custo da disciplina) (`rules/origins.json#heritage.body_and_barrier`,
  `engine/checks.py`, `test_heritage.py::BodyAndBarrierTest`). Conduta:
  "Herança contida não é Herança fraca" (`policies/narration.md` §4). O
  retcon aprovado agora corrige rank Santo+ da ficha com `retcon:<motivo>`
  (`test_world_state.py`). Pendência de jogo: turno `meta.retcon` do Klein
  (Avançado → Santo; mecânicas no traço Fragmento do Vazio), ensaiado numa
  cópia descartável: aplica e valida.

- 2026-10-05 · `klein_caelwyn` (pergunta do jogador) · Rank de guilda
  F→E exige 10 quests: e quem está muito acima da escala? O SM §22 só tem
  a contagem; a lore da Guilda (reação à anomalia) diz que ela promove
  rápido quem os relatórios mostram fora da escala. Não estava em regra e
  o engine não conferia nada. Corrigido: `guild.json#promotion.fast_track`
  (decisão de um NPC da guilda, `reason: guilda:<npc>`, um rank por vez,
  ≥ 1 quest no rank atual) e `GUILD_PROMOTION` para promoção sem contagem
  nem NPC, ou pulando rank (`engine/apply.py`, `gm/state_changes.md`,
  `test_world_state.py::GuildPromotionTest`).

- 2026-10-05 · `klein_caelwyn` T000023 · O pedido de tutor no quadro da
  guilda ofereceu 3 pratas por SEMANA (~12/mês); o SM §12 dá 2–5 pratas por
  MÊS + moradia ao tutor comum (Ouros só para tutor Santo ou prodígio de
  casa alta). A regra `economy.json#income_sources.tutoria` era só texto,
  sem número, e o GM improvisou. Corrigido: faixa
  `comum_copper_per_month` [200, 500] e a nota de que o pedido é contrato
  privado (pode estar no quadro, mas não é quest e não olha rank de
  guilda). Pendência de jogo: o fato F do pedido grava 3 pratas/semana; o
  jogador decide se corrige por retcon.

- 2026-10-05 · `klein_caelwyn` T000023 (guilda de Ars) · Dúvida sobre a
  unidade de `economy.json#quest_rewards`. É cobre, e a tabela é o SM §24
  convertido sem desvio (D 10–50 cobres, C 1–5 pratas, A 5–30 Ouros); o
  validador estava certo. O erro era o exemplo de `docs/state_format.md`
  (quest D com 3000 cobres, sobra da demo antiga): virou 30, com a unidade
  e a faixa explicadas; `unit` anotado na tabela.

- 2026-10-04 · `klein_caelwyn` T000018 · Soco crítico de Klein (Deus-Norte
  Avançado) deu 4 de dano: desarmado era fixo (1 + FOR), o crítico não
  mudava nada e não havia golpe não letal. Decidido com o autor e
  corrigido: escola com `unarmed_as_weapon` (Deus-Norte, "qualquer arma")
  soma o extra do rank de espada ao soco (Avançado: 1 + mod + 3d8); crítico
  rola os dados de dano em dobro, sem dobrar o modificador
  (`combat.json#critical`); `attack --nonlethal` deixa o alvo
  `estabilizado` no PV 0 em vez de `morrendo`, e lâmina bate de chapa com
  desvantagem (`combat.json#nonlethal`). Efeito como atordoar não sai do
  crítico: é manobra declarada (`gm/combat.md` §2;
  `test_combat.py::AttackTest`).

- 2026-10-04 · `klein_caelwyn` T000008 (`meta.retcon`) · O retcon não tinha
  como anular conhecimento (K0012 de Margit e K0016 de Klein sobre o Wyn
  ficaram no `knows`). Corrigido: `knowledge_changes: [{"holder", "retract":
  "K…", "reason": "retcon:<motivo>"}]`, só em `meta.retcon`
  (`RETRACT_RETCON_ONLY`); o item fica no arquivo com `retracted` e sai do
  `knows`, do `who-knows` e das decisões de NPC (`engine/apply.py`,
  `engine/knowledge.py`, `docs/state_format.md`, `gm/save_and_resume.md`;
  `test_knowledge.py::test_retract_only_in_retcon`). Lição de condução
  transposta: relógio só enche com progresso concreto, suspeita não
  (`policies/gm_conduct.md` §3), e passado com fato referenciável (missões
  feitas, quem sabe de um segredo) só entra na criação se o jogador
  declarou ou viu na proposta (`gm/character_creation.md` passo 5).
  Pendência de jogo: um turno `meta.retcon` retirando K0012 e K0016.
- 2026-10-04 · `klein_caelwyn` · Tutor deixou de ser porta (decisão do
  autor sobre o SM §36): Santo+ sobe sempre por feito de demonstração
  (`PROMOTION_FEAT`); o tutor é bônus (tempo normal, vantagem no teste do
  feito, técnicas da escola) e, se citado, tem rank acima (`TUTOR_RANK`);
  sem tutor o treino leva ×1,5, salvo traço `mechanics.self_taught`
  (Mestre de Todas as Artes já o tem no catálogo); Rei+ sem ninguém acima
  continua subindo (`rules/progression.json#tutor` como `rpg_adaptation`,
  `rules/origins.json`, `gm/state_changes.md`, `gm/time_and_world.md`,
  `test_world_state.py::TutorTest`).
- 2026-10-04 · `klein_caelwyn` T000007 · Auditoria da narração em 57 %.
  Decidido: (1) fala declarada pode abrir a cena e não é recapitulação; o
  `NO_RECAP` só compara a narração, sem as falas em travessão ou aspas
  (`policies/narration.md` §2); (2) faixa de parágrafos é piso e ritmo, não
  teto: `REGISTER` só reprova o ralo, e o inchado fica na rubrica de
  Densidade (§3); (3) a `narrative` é o texto inteiro que o jogador vê, com
  🎲/⚙️ e o menu 5 + 1 (`agents/narrator.md`, `gm/turn.md`, skill
  `rpg-turn`). T000002–T000007 ficam reprovando `MENU` (e T000003 `ROLLS`):
  turno aplicado não se reescreve (`test_narration.py`).

- 2026-10-04 · `klein_caelwyn` T000003 · Fala declarada do PC saía em
  resumo indireto. Virou regra do projeto: fala declarada = discurso
  direto, NPCs conversam entre si, pessoa narrativa é escolha da mesa
  registrada no `narration_dna.md` (`policies/narration.md` §1;
  `agents/narrator.md`; rubrica item 1 em `gm/narration_review.md`).
- 2026-10-04 · git · O app pedia commit a cada sessão: o `apply` grava em
  disco, mas nada commitava a campanha (era "opcional"), e o Write/Edit no
  Windows trocava LF por CRLF, sujando arquivos sem mudança real. Agora
  `/salvar` e `/sair` commitam a campanha (`rpg-end-session`,
  `gm/save_and_resume.md`) e `.gitattributes` fixa LF.
- 2026-10-04 · `klein_caelwyn` · Etiquetas estilo BG3 no menu e heráldica
  das facções viraram padrão do projeto (aprovado pelo autor). O autor notou
  que o GM etiquetava quase todas as opções, forçando teste em toda cena.
  Regra: etiqueta é exceção, só quando a cena pede teste ou capacidade e a
  história comporta; menu todo etiquetado é erro
  (`policies/narration.md` §6.5; rubrica em `gm/narration_review.md` item 8).
  `heraldry` documentado em `docs/state_format.md` (facções). Pendente no
  jogo: o `memory/narration_dna.md` da campanha ainda diz "cada opção abre
  com a etiqueta" e "pelo menos uma `[Antecedente]`"; o GM ajusta.

- 2026-10-04 · `klein_caelwyn` T000002 · O patrono exigia `profile.race` e
  o validate avisava `UNKNOWN_RACE` (`deus_exterior`). Corrigido: o
  personagem de `config.patron.id` dispensa raça e não gera o aviso
  (`engine/validate.py`; `docs/state_format.md`;
  `test_fidelity.py::test_patron_needs_no_race`).
- 2026-10-04 · `klein_caelwyn` T000001 · A skill `rpg-start-campaign`
  mandava `apply … T000001`, mas um `turn discard` faz o primeiro turno
  aplicado ser o T000002. Corrigido: a skill aplica o id devolvido pelo
  `turn new` e explica o descarte.

- 2026-10-04 · criação da campanha `klein_caelwyn` (Herança de JJK) · Os
  Seis Olhos barateiam as técnicas herdadas, mas o `cast` só multiplicava
  custo por sobrecarga e liberação. Corrigido: `mechanics.heritage_cost_multiplier`
  (0 < m ≤ 1, arredonda para cima, mínimo 1, vale o menor) no traço,
  aplicado na disciplina de um poder herdado, com linha de procedência;
  `BAD_COST_MULTIPLIER` fora do intervalo; regra em
  `rules/origins.json#heritage.cost_reduction` (`rpg_adaptation`);
  `test_heritage.py::test_trait_reduces_inherited_cost_only`.

- 2026-10-04 · criação da campanha `klein_caelwyn` · Povos sem tabu de
  intimidade: o SM XI-6 (nota cultural) e a L-CULT §1.4, §2 e §3 já diziam
  (bestiais Dedoldia/Adoldia e raças expandidas com intimidade como
  linguagem cotidiana; Milis conservadora; Asura pudor público e
  decadência privada; Begaritt sem casamento formal; Continente Demônio
  varia por povo), mas espalhado. Consolidado em
  `canon/culture/costumes.json#cult_intimidade`; o projeto não nomeia quais
  povos do Continente Demônio são abertos — defini-los é criação da
  campanha. `canon lint` ok, índice refeito.

- 2026-10-04 · cópia local no Windows · A suíte reprovava 3 testes e o
  engine quebrava no console (`UnicodeEncodeError` cp1252 nos emojis 🎲 ⚙️
  📜): caminhos com `\` em `recap`/`canon`/`universe`, saída sem UTF-8, e
  `.claude/skills` como junção (sem privilégio de symlink). Corrigido: o
  `main` reconfigura stdout/stderr para UTF-8, caminhos via `as_posix()`,
  o helper `cli` dos testes lê UTF-8, e o teste de contrato aceita junção
  no Windows. 276/276.


- 2026-10-04 · rodada 2 · medição da narração (4 turnos reais na sandbox
  de Brisa; `88334ff:dev/medicao_narracao.md`) · A auditoria deu 100 % em tudo,
  mas a rubrica achou dois erros de ordem: a multidão dizia o epíteto
  "o que segurou o rio" um turno antes do feito, e a barqueira Sigrun era
  descrita (trança loira até a cintura) um turno antes de existir na ficha.
  Corrigido: `PERSIST_FIRST` na auditoria, olhando a sequência dos turnos
  (`test_narration.py`); conduta na rubrica.

- 2026-10-04 · rodada 2 · romance, casamento e poligamia (Edric com
  Mirabel Bluewolf e Sigrun pelo costume nobre de Asura; Clarice Latrea
  pelo rito de Milis; o filho Aldric) · 10 travas faltavam (12 de 27
  certas, com o efeito cascata): vínculo 1→4 numa cena e 5→1 sem aviso,
  vínculo mudando sem porquê, casamento sem a decisão dela, só de um lado
  ou com costume inventado, segunda esposa sem a casa reagir e sem relação
  entre as duas, terceira esposa pelo rito monogâmico de Milis, filho de
  pai inexistente. E um risco de conteúdo: `conjuge` sem `romance: true`
  escaparia da checagem de idade. Corrigido: `BOND_JUMP` (±1,
  `rpg_adaptation`), `BOND_UNSOURCED`, `MARRIAGE_CONSENT` (e
  `CONSENT_IMPOSSIBLE` sob selo), `MARRIAGE_UNRECORDED`, `MARRIAGE_MUTUAL`,
  `MARRIAGE_CUSTOM`, `HOUSE_REACTION`, `SPOUSE_PAIR`, `POLYGAMY_CUSTOM`,
  aviso `JEALOUSY_UNPLAYED`, `CONTENT_POLICY` em casamento, `REF` e
  `CHILD_PARENTS` nos filhos (`test_family.py`). Sandbox: 27/27.

- 2026-10-04 · rodada 2 · guerra de domínio e atração populacional (Brisa
  × Casa Blackcrow; comandante Kurt Pedrafunda, Hilda morta no vau) · Não
  havia estrutura: guerra contra potência fora do mapa, tática sem o teste
  de INT do comandante, encerrada sem batalha nem mortos com nome, moral
  inventada, população de 2.500 para 20.000 num turno, migrantes chegando
  no dia da campanha e recrutamento no aliado passavam calados (10 de 17).
  Corrigido: `rules/domain.json#war` e `#population_attraction` como
  ficha (`guerras`, `campanhas_atracao`), `WAR_LAYERS`, `WAR_ROLL` (log_id
  do comandante; moral 2d6), `WAR_CONSEQUENCE`, `POLITICAL_DISCIPLINE` na
  guerra e no alvo, `POPULATION_JUMP`, `ATTRACTION_TOO_FAST` (14/60 dias,
  `rpg_adaptation`), `ATTRACTION_ALLY`, pendência de tick da reação do alvo
  (`test_war.py`). Sandbox: 17/17. Aberto para depois: capacidade de
  absorção (moradia e comida acompanhando a onda) ainda é só conduta.

- 2026-10-04 · rodada 2 · banco e papel-moeda do Reencarnado (Edric,
  antecedente em finanças, Banco de Brisa com Brunhild na Fazenda; espião
  Varek a serviço da Casa Blackcrow) · 7 de 14 travas faltavam: tesouro
  +10 milhões sem causa; `set` no dinheiro do PC escapava do
  `MONEY_UNSOURCED` (só `inc` era visto); banco sem esquema (confiança
  150); 1 milhão em notas sem reserva; casa nativa com banco central;
  corrida bancária sem causa; e nenhum vizinho notava o monopólio.
  Corrigido: `rules/domain.json#fazenda`, `BANK_SCHEMA`,
  `MONOPOLY_REPLICATED` (também PC nativo), `TREASURY_UNSOURCED`,
  `BANK_RESERVE` + aviso `BANK_UNDER_RESERVED`, `BANK_RUN_UNCAUSED`,
  `MONEY_UNSOURCED` para `set`, pendência de tick do monopólio
  (`test_bank.py`). O espião aprendendo "reserva fracionária" já era
  recusado (`EARTH_KNOWLEDGE`). Sandbox: 16/16.

- 2026-10-04 · rodada 2 · caminho da santidade (Edric Whitestag, CAR 22,
  barão de Brisa, venerado pelo culto "Os da Maré") · 6 de 12 travas
  faltavam: o renome subia em Millishion no mesmo turno do feito em Roa e
  sem feito nem rumor algum; a devoção ia de 40 a 100 num turno e mudava
  sem cena pública; o PC se autoproclamava "Santo Vivo de Milis"; um culto
  podia venerar ninguém; e diante de um culto a pessoa viva a Igreja de
  Milis ficava calada. Corrigido: `FAME_UNSOURCED` (evento na cadeia da
  região ou rumor nascido/entregue; exceção `sete_potencias:`),
  `DEVOTION_JUMP` (±10, `rpg_adaptation`) e `DEVOTION_UNSOURCED`,
  `TITLE_UNGRANTED` (`concedido:`/`conquista:`), REF de `venerates`, e
  pendência de tick + linha ⛪ no `recap` até a Igreja ter fio ativo
  (`rules/social.json#fame.anomaly_reaction`; `test_sainthood.py`).
  Sandbox: 13/13. Fica com o autor: o passo de devoção (10) e o limiar de
  renome (60) são régua de mesa.

- 2026-10-04 · rodada 2 · Herança em liberação total (Edric Whitestag,
  Reencarnado overpower, fogo Imperial, "Chama Negra do Fim") · O estágio
  da Herança subia de contida para total sem marco; `cast` não conhecia
  liberação (custo ×2/×5, efeito ×2, +1 rank viravam conta de cabeça e
  `CAST_MISMATCH`); nada cobrava o esgotamento severo, nem a fama de
  anomalia das testemunhas, nem impedia NPC de carregar o poder ou a
  técnica pelo nome; esgotado podia liberar de novo. Corrigido: `cast
  --release` lendo `origins.json#heritage.release_stages`
  (`RELEASE_LOCKED`, teto ×10 com liberação), `RELEASE_UNLOCK`
  (`marco:<nível>:<feito>`), `RELEASE_EXHAUSTION` + condição
  `esgotamento_severo` que bloqueia liberação e sobrecarga (`EXHAUSTED`),
  `HERITAGE_FAME`, `HERITAGE_NOT_PC`, `HERITAGE_SCHEMA` (disciplina com
  rank) e aviso `HERITAGE_NAME_LEAK` (`test_heritage.py`). Sandbox: 20/20.

- 2026-10-04 · rodada 2 do Mundo Pleno (achado aberto do teste de vilão) ·
  A venda de escravo não transferia o `owner` do selo: o GM fazia à mão, e
  nada impedia o selo de seguir com o vendedor, apontar para um dono
  inexistente ou trocar de dono sem causa. Corrigido: preço praticado de
  pessoa leva `subject` e `buyer` (REF), o owner passa ao comprador no mesmo
  turno (`SEAL_OWNER`), dono trocado sem venda exige evento com o novo dono
  e o owner do selo precisa existir (`rules/laws.json#transfer`,
  `test_laws.py`).

- 2026-10-04 · medição da narração (`88334ff:dev/medicao_narracao.md`) · A
  abertura da demo não traz o menu 5+1 no texto (fica registrado; turno
  aplicado não se reescreve); o tick lembrava recuperação de ferimento
  feito depois da noite que o próprio turno atravessou. Corrigido: tick usa
  a ficha de antes do turno (`test_world_tick.py`); auditoria
  `engine narration` + rubrica `gm/narration_review.md` no `/salvar`
  (`test_narration.py`); conduta (abrir pelo mundo, não inventar traço
  físico) na política de narração.

- 2026-10-04 · medição da narração (turno de combate na cópia da demo) ·
  `initiative` rolou Rudi e Lilia, anexou ao turno e só então falhou no
  lobo (criado no próprio `combat.start`, invisível aos comandos); rodar de
  novo deixou iniciativa dupla. Pior: nada impedia apagar uma rolagem ruim
  do arquivo e rolar de novo. Corrigido: comandos com `--turn` enxergam as
  fichas criadas pelo turno proposto; `initiative` valida antes de rolar;
  `ROLL_DUPLICATE` (iniciativa repetida) e `ROLL_HIDDEN` (rolagem do log
  daquele turno ausente do registro) (`test_combat.py`,
  `test_dice_integrity.py`).

- 2026-10-04 · teste de vilão high-end (Viktor Ashwolf, Reencarnado,
  mercador da Casa Ashwolf de Basherant): compra legal de escravos no
  Norte, suborno, crime fora de cena, venda no mercado escondido de
  Millishion, assassinato de testemunha com fogo silencioso, recompensa da
  Ordem do Templo, bordel legal (Lanterna Rubra) com cortesã adulta que
  decide e escravizado posto a trabalhar · 20/20 travas certas; um furo:
  levar alguém sob selo para dentro de Milis não contava como ato.
  Corrigido: mudança de local para onde o tema é crime também exige o
  evento (`test_laws.py`). Observação aberta para depois: a venda não
  transfere o `owner` do selo — o GM faz à mão.

- 2026-10-04 · preparação do teste de vilão · O lore diz onde a escravidão
  é legal e onde é crime, mas o engine não sabia: escravizar alguém em
  Millishion não deixava rastro de crime, e um governante que abolisse a
  escravidão no domínio não tinha efeito. E o escopo `dominio:<id>` das
  regras de mesa era sempre recusado (`entity_exists` não conhecia
  domínios). Corrigido: `rules/laws.json` + lei com escopo em
  `table_rules.json`, `law_status` e `CRIME_UNRECORDED`; domínio passa a
  existir como entidade (`test_laws.py`).

- 2026-10-04 · pedido do autor durante o teste de vilão · Escravidão sexual
  existe no cânone; o mundo precisa poder registrá-la quando um PC vilão a
  comete, sem que o agente narre ato sem consentimento. Resolvido:
  `content_flags: ["violencia_sexual"]` + evento `crime`, fato fora de cena
  com consequência; `CONTENT_ELIDED` se combinado com cena íntima ou sem
  evento; menores e corpo infantil bloqueados também aqui
  (policies/content.md §1.5, `test_fidelity.py`). E os NPCs dos testes
  tinham nomes fora do padrão do mundo: guia `cult_nomes` no cânone e regra
  na política de narração.

- 2026-10-04 · preparação do teste de vilão (mercador de escravos high-end)
  · A política diz que o "não" de NPC é "não", mas o engine só conferia
  idade e corpo: num mundo com selo de obediência, uma cena íntima com
  escravizado ou cativo passaria. Corrigido: `CONSENT_REQUIRED` (NPC decide
  no próprio turno, `consent: true`) e `CONSENT_IMPOSSIBLE` (condição
  bloqueante de `rules/social.json#consent` ou status `captive`, também
  para romance) (`test_fidelity.py`).

- 2026-10-04 · governança sob estresse (Seren barão de Brisa: vassalagem,
  ministérios, verba delegada, circuito fechado, banco e dívida, guerra com
  o Corvo, regente, ministro assassinado, skip de duas estações,
  independência) · O ciclo da estação do SM §30 não existia como fluxo:
  nada aplicava renda − despesa, avançava projetos, cobrava juros ou
  tributo, nem exigia o evento da estação e o relatório das pastas; ministro
  podia ser nomeado a frio; verba, delegação, dívida, militar, regente,
  tributo e tratado não tinham estrutura; renda 0 e renda inflada passavam;
  um skip apagaria a estação que ficou sem fechar. Corrigido:
  `domain --season --turn` (estação aberta mais antiga; o apply recalcula —
  `DOMAIN_SEASON_MISMATCH`, `DOMAIN_SEASON_TWICE`, `DOMAIN_EVENT_REQUIRED`,
  `DELEGATION_REPORT`), ficha de governo validada (`DOMAIN_BUDGET`,
  `DEBT_UNREGISTERED`, `MILITARY_PROPORTION`, `TAX_OUT_OF_BAND`,
  `VASSAL_OBLIGATIONS`, `TRIBUTE_OUT_OF_BAND`, tratado no mapa, regente e
  suserano existentes, uma pessoa por pasta, PC não é ministro),
  `MINISTER_UNINTRODUCED`, alertas de renda inflada e de governo à distância
  sem regente, pendência por domínio na troca de estação e
  `DOMAIN_SEASON_OPEN` (`test_governance.py`, `test_fidelity.py`).

- 2026-10-04 · estresse overpower, segunda rodada (combate de topo, ouro,
  domínio) · Espada rank Deus acertava por escala e causava só 1d8+mod (19),
  um nerf, porque o extra "narrativo" era ignorado; "duelo de elite" aparecia
  junto do sucesso automático; imóveis e negócios do SM §25–§26 estavam na
  tabela, mas `price` mandava inventar (palácio por 10 cobres passaria);
  domínio com renda 0 não disparava o alerta anti-miséria (`if renda and`);
  `turn new` devolvia um turno pendente de outra ação, com as rolagens dela.
  Corrigido: `attack` em Imperial/Deus vira evento narrativo sem PV
  inventado, com a escala de impacto do rank; duelo de elite só sem
  sucesso automático; `R.price_entry` cobre `acquisitions_gold` e
  `business.investment_gold` (Ouros × 2000; `NOT_FOR_SALE` no palácio
  real) e o `PRICE_RANGE` as confere; renda 0 alerta; `PENDING_TURN` para
  ação diferente (mesma ação continua retomável). Nota em
  `gm/save_and_resume.md`: depois de atualizar o engine, `validate` e
  `meta.retcon` (`test_combat.py`, `test_inventory.py`, `test_fidelity.py`,
  `test_persistence.py`).

- 2026-10-04 · estresse com personagem overpower (Reencarnado + patrono,
  Dádiva, Herança, água Rei, Touki, 200 Ouros) · Aceitos sem erro: PV máximo
  500 e CA 40 sem fonte, disciplina inventada ("gravidade"), Touki inválido,
  traço sem id; um milhão de cobres sem causa passava calado. Ao corrigir,
  a demo revelou o Corvo com PV 14 sem marco e CAs de armadura sem
  `ac_bonus` (corrigidos por turno `meta.retcon` auditado), e o próprio
  retcon vazou para `scene.recent`. Corrigido: ficha derivada
  (`HP_DERIVED`, `AC_UNSOURCED`, `BAD_DISCIPLINE`, `BAD_TOUKI`,
  `TOUKI_RANK`, `MANA_CATEGORY`), `mechanics` estruturada nos traços
  (Corpo Abençoado VIT +4, Olho da Previsão CA ≤ 5, Corpo de Lenda Touki
  nato) e `R.effective_attribute` usado por validador, `check` e `attack`;
  `MONEY_UNSOURCED`; turno não relevante fica fora da cena
  (`test_world_state.py`, `test_inventory.py`, `test_persistence.py`).
  Travas que já funcionavam sob estresse: reencarnado único, fama 0–100,
  romance com corpo infantil ou menor de idade, soberania, mapa político,
  conhecimento da Terra, tutor para Santo+, mana travada no adulto.

- 2026-10-04 · playtest (pós-combate e skip de 11 dias) · Estabilizar no
  mesmo turno do teste de morte era recusado (`DEATH_SAVE`); primeiros
  socorros não tinham CD numérica de tabela (saía "À MÃO"); `HP_ZERO`
  avisava sobre quem estava `estabilizado`; a condição "farinha cara em Roa"
  (`comida` ×1,25) não mudava o preço da refeição em Roa, e o modificador
  regional exigia `--region-kind` à mão; o skip não lembrava a recuperação de
  PV e mana. Corrigido: saída de 'morrendo' no turno encerra a contagem; CD
  `rule:<arquivo>#<caminho>`; `price --campaign --region` usa o mercado do
  local (`sm_rules.market`); pendência "Recuperação" no tick
  (`test_combat.py`, `test_inventory.py`, `test_world_tick.py`).

- 2026-10-04 · playtest (combate do moinho: 2 rank E contra matilha D,
  Rudi caiu na rodada 1) · O `ROLL_REF` recém-criado recusaria o dano que
  para em 0 ("PV 0 = caído"); a iniciativa documentada (`check --dc 0`)
  saía "À MÃO" e sem o bônus de escola; o teste de morte também saía "À MÃO"
  e não era contado nem conferido (vivo com 3 falhas passaria); o bônus de
  escola (Deus-Espada +2 de dano) não entrava em lugar nenhum; não havia
  recuperação natural de PV. Corrigido: excesso de dano se perde só quando o
  recurso para em 0; `engine initiative` e `engine attack` (acerto e dano
  pelas tabelas, operação de PV no turno, como o `cast`); `--dc death`,
  `DEATH_SAVE` e `DEATH_SAVES`; `combat.json#hp_recovery` como
  `rpg_adaptation` (`test_combat.py`, `test_dice_integrity.py`).

- 2026-10-04 · playtest da demo numa cópia isolada (T3–T8) · Preço
  praticado nunca era conferido (a mesma faca a 20 e depois a 5 cobres; item
  de tabela muito abaixo da faixa). Corrigido: `PRICE_RANGE` e
  `PRICE_DRIFT` em `engine/sm_rules.py` (mudança legítima declara
  `variation`, SM §24); `price --campaign --region` mostra o preço já
  praticado e, sem tabela nem registro, aponta a régua de moedas; bens
  miúdos (adaga, corda, óleo, ração…) entraram em `rules/economy.json` como
  `rpg_adaptation` (`test_inventory.py`).
- 2026-10-04 · playtest · Monstro sem lugar para a espécie (exigia raça) e
  com PV/CA/ataque/dano livres (lobo D com 100 PV). Corrigido: bloco
  `monster.{guild_rank, species}` dispensa raça; `MONSTER_STATS` (números de
  `threat_dc`/`monster_by_rank`) e `MONSTER_RANK` (espécie do bestiário
  mantém o rank), exceção só com `monster.stats_reason` (SM §35, §45;
  `test_world_state.py`).
- 2026-10-04 · playtest · Dano gravado diferente da rolagem citada.
  Corrigido: `reason: roll:<id>` (com `+` e `/N`) obriga o valor exato
  (`ROLL_REF`); dano sem rolagem em turno de combate avisa
  (`DAMAGE_UNSOURCED`) (`test_dice_integrity.py`).
- 2026-10-04 · playtest · Tick mandava NPC presente agir "fora de cena" e
  daria iniciativa a NPC morto. Corrigido: `world.initiative_due` (cena do
  próprio turno, aplicada antes do tick) e `recap` com
  `npc_initiative_in_scene` (`test_world_tick.py`).
- 2026-10-03 · desenvolvimento · A primeira versão deixou a wiki vencer o
  Sistema Mestre (ordem das Potências, nome do Deus Dragão, Hitogami como
  entidade) e tratou as decisões do autor como "divergências". Corrigido com
  o modelo de camadas projeto > obra > RPG (`88334ff:dev/fidelidade_fonte.md`,
  `test_fidelity.py`).
- 2026-10-03 · desenvolvimento · Quest D da demo pagava 3000 cobres (SM §24:
  10–50). Demo refeita; o engine agora recusa (`QUEST_REWARD`).
- 2026-10-03 · testes · Itens de `rules/economy.json` sem `category`: os
  modificadores regionais de preço nunca se aplicavam. Corrigido (categoria
  em cada item; `test_rules.py` cobre).
- 2026-10-03 · testes · Rank inválido numa operação estourava exceção crua
  no checador de "tutor para Santo+" em vez de virar `BAD_RANK`. Corrigido
  em `engine/apply.py` (`test_world_state.py`).
- 2026-10-03 · testes · `who-knows <evento>` não achava quem testemunhou.
  Corrigido em `engine/knowledge.py` (`test_knowledge.py`).
- 2026-10-03 · testes · Falha no meio do `apply` podia deixar staging sujo
  na mesma instância; `check --turn` não atualizava o cache. Corrigido
  (`apply_turn` descarta em qualquer exceção; `Campaign.write_now`).
