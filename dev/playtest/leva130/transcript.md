# Leva 130 — verificação numa cópia (2026-11-11)

Fonte: campanhas locais do main, incluindo alterações não commitadas.
Snapshot com revisão estável e sem journal; nenhuma campanha real foi aberta pelo engine.

validate dante_silbern: revisão 264, 0 erro(s), 7 aviso(s). Códigos: ['ECHO_MISSING', 'TRAIT_INCOMPLETE', 'TRAJECTORY_MISSING', 'UNUSED_TRAIT'].

validate don_asura: revisão 30, 0 erro(s), 5 aviso(s). Códigos: ['CASUAL_FEATS_MISSING', 'PERSON_INCOMPLETE', 'UNUSED_TRAIT'].

T000031: set skip_requested true recusado com SKIP_REQUEST_TEXT; proposto preservado.

T000031: turn new → turn add legítimo → apply com narrativa e menu; revisão 31; sem rolagem nova. Avisos: [].

Roteiro de limite conferido nas três fases por inspeção; não gerado conteúdo restrito, não simulada outra decisão do jogador. Precedente don_asura T000011 consultado apenas como registro, sem reexecutá-lo.

Consulta adicional nas campanhas reais, com Python -B e audit hook recusando escrita, remoção e rename: dante revisão 264, 0 erros/7 avisos; don revisão 30, 0 erros/5 avisos. Sem journal e revisão estável antes/depois. Nenhuma recuperação executada.

Regressão confirmada restaurando temporariamente engine/apply.py e engine/apply_narrative.py de HEAD: os casos de tipo/pedido no apply e montador falham no código antigo. Com apply.py antigo isoladamente, test_dirty_protected_paths_warn_without_blocking_apply falha (0 avisos, esperado 1). Os arquivos novos foram restaurados em finally. O arquivo test_leva130.py passou com 10 testes antes da suíte final.

AP-02/AP-04 são ajustes de procedimento: verificação do roteiro nas três fases, ponteiro no AGENTS e orçamento pelos testes do projeto; não foi inventado um teste unitário para uma mudança de prosa. AP-05/AP-06 são medição/decisão, sem alteração de recap/DNA e sem teste de código novo.

Primeira rodada completa: test_lookup detectou referência relativa à campanha no roteiro novo (gm/fora_da_mesa/banho-T000009.md). Corrigido para campaigns/don_asura/turns/T000011.json, o precedente persistido. PointerTest.test_every_pointer_the_gm_reads_resolves e ContractFilesTest.test_rule_files_stay_within_budget passaram após a correção. Rodada completa será repetida por essa falha, como permite o fluxo.

Resultado final: python -B tests/paralelo.py -j 4 — 891 testes em 45 arquivos, 272,7 s, OK. Primeira rodada: 284,1 s, uma falha em test_lookup, motivando a única repetição da suíte completa. No final, nenhum processo de teste ficou ativo.
