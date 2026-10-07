# Playtest de desenvolvimento

Para estressar o engine jogando, sem tocar o estado real (AGENTS.md §2, §16):
`driver.py` cria uma **cópia isolada** em `/tmp/rpg-playtest-<nome>` e roda o
CLI do engine lá (`RPG_ROOT`). Ele recusa rodar se `RPG_ROOT` não estiver
definido ou apontar para o repositório.

Ciclo: jogar um fluxo (com personagem high-end, nomes de `canon get
cult_nomes`) → caso que deveria passar e caso que deveria ser recusado
(`attempt`) → falha vira entrada em `dev/achados.md` → correção com teste que
reprova e teste que passa → suíte inteira → commit. Para medir a narração,
escreva narrações reais e rode `E("narration", camp)` + a rubrica de
`gm/narration_review.md`.

Depois de mudar engine ou regras no repo: `refresh_engine()`.

Rodadas jogadas: `rodada2/` (2026-10-04 — santidade, Herança, banco, guerra, família,
narração), com o placar de cada roteiro no README da pasta; `oraculo_stress.py`
(2026-10-05 — oráculo × teste, sobre uma cópia da `klein_caelwyn`: 3/3 consultas erradas
da campanha recusadas, 15/18 reformulações maliciosas recusadas, 20/24 perguntas de fato
legítimas aceitas, investigação em duas partes aplicada; furos em
`rules/checks.json#oracle.known_gaps`); `esboco_menu_stress.py` (2026-10-05 — menu pendente e
ficha-esboço sobre uma cópia da `klein_caelwyn`: 23/23, inclusive a migração de Ossian e
Benedikt); `iniciativa_stress.py` (2026-10-05 — iniciativa de NPC que agiu sai da lista e
volta no seu dia do ciclo, em turmas, sobre o elenco real da `klein_caelwyn`: 17/17);
`iniciativa_fase_sim.py` (2026-10-05 — simulação que escolheu a fase contra desvios 0..2/0..4);
`cena_intima_stress.py` (2026-10-06 — rejoga a noite do T000067: como foi narrada é recusada
(`BEAT_SKIPPED`, `BODY_UNDESCRIBED`, `PC_ITEM`); em beats, com o corpo na ficha, passa; corpo, íntimo e trajetória sobrevivem ao tick e a
segunda noite narra pela ficha; descrição pela metade reprova; teto declarado: corte no limiar
passa, corte cedo e segundo corte reprovam: 27/27);
`recompensa_stress.py` (2026-10-07 — rejoga o T000093: Intimidação sem quem resista é recusada,
a etiqueta escolhida manda; as dívidas reais E000066 e E000093 aparecem no validate e no turn new;
convite, rank abaixo, ficha intacta e falta de USO HOJE não pagam; entrega marcada cala o alarme até
a data; atributo só do corpo ou da bênção, com porquê, espaçado; o R0010 só sai por retcon e,
mesmo já entregue, para de se espalhar: 24/24).
