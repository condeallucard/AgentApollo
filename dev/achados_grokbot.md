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

## Abertos

- 2026-10-18 · dante_silverhawk T000003–T000004 · **Montador (`turn add`) em uso real**: T000003 (meta.config) saiu em
  1 chamada, 2,5 KB; T000004 (cena) em 2 chamadas (27 + 2 pedaços), 12,3 KB de conteúdo do mestre (15,5 KB no arquivo
  aplicado), abaixo do `TURN_LARGE`. A sessão toda usou ~17 comandos do engine. O dry-run a cada lote achou dois avisos
  antes do apply. Sugestão: nenhuma no fluxo; só documentar `set events[N].public_summary` (funciona, mas não aparece
  no `--help` de `turn add`).
- 2026-10-18 · dante_silverhawk T000004 · **`NAME_UNREGISTERED` em "Vossa" (Vossa Senhoria)**: o honorífico de corte
  não está na lista de honoríficos, e o aviso só some trocando por "meu senhor". Sugestão: incluir "Vossa
  Senhoria/Excelência/Majestade/Alteza" (e "Vossa" sozinho no começo de frase) em `honorifics`.
- 2026-10-18 · dante_silverhawk T000004 · **Fala do PC sem palavras declaradas ("responder com a calma de quem já
  reinou")**: a política §1 manda a fala declarada ir em discurso direto, mas não diz o que fazer quando há intenção
  de fala sem texto. Improvisei o mínimo, "— Obrigado, irmão.", sem compromisso novo e no tom pedido. Sugestão: escrever
  na §1 que, com intenção sem palavras, o mestre põe UMA frase mínima que não acrescenta compromisso, fato ou emoção não
  declarada (ou narra o gesto sem fala) e marca isso no `resolution`.
- 2026-10-18 · dante_silverhawk T000004 · **Regra de cabeçalho ausente**: nenhuma política define o cabeçalho de cena
  (Klein usa emoji). Usei uma linha em itálico sem emoji (lugar · data · hora), registrada no `narration_dna`. Sugestão:
  pôr o formato padrão em `policies/narration.md` e aceitar a variante por campanha via `narration_dna`.
- 2026-10-18 · dante_silverhawk T000004 · **Fio de fundo "Um milagre que não é de Milis"**: criado por `op append
  threads.json` (relógio de 10 segmentos, 90 dias) porque não há peça `thread` no montador. Sugestão: uma peça `thread`
  no `turn add` com `--clock N --cadence D`.
- 2026-10-18 · dante_silverhawk · **Perguntas ao jogador em aberto (não aplicadas)**: (a) Água/Desintoxicação Santo
  vs Avançado aprovado; (b) fama regional da Noite das Flechas Azuis (proposta: Vila Alva renome 15 / reputação 60);
  (c) Usurpação como 4ª Suprema vs Sankt Altar inicial. Sugestão: fechar no próximo turno meta.
- 2026-10-18 · dante_silverhawk T000004 · **Estado editado à mão por falta de peça no montador.** Sem peça
  `thread` no `turn add`, o fio lento da Igreja de Millis foi acrescentado direto em `threads.json`, contra o
  AGENTS §7 ("nunca edite JSON de estado à mão"). O `validate` passou, mas o fio não tem evento no ledger.
  Sugestão: peça `thread` (criar/avançar) no `turn add`, e o `validate` acusar fio sem evento de origem.
