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
`bench_escala.py` (2026-10-10 — conceitos do Naruto RPG contra frases do SM, sobre a ficha e as
rolagens reais da `klein_caelwyn`, só leitura: a folga muda a leitura de 9 dos 17 sucessos reais; "rolar
mesmo a 2+ ranks" do Naruto reprova (10–30% de "raspando" contra o que não ameaça, SM erro 29) e a
versão adaptada passa (a distância de rank escolhe o tamanho, sem dado); o relógio de treino com a CD
subindo cria teto artificial e 10/216 combinações passam (CD 10 fixa, limiar 50·(n+1)²); deslocamento
30× não deixa o som para trás, 50× deixa; PV 10–20 de Santo cai com 2 golpes de quem está 2 ranks abaixo;
a sobrecarga hoje para em +1 rank e só a regra de ordem de grandeza bate o SM §16).
`escala_replay.py` (2026-10-10 — rejoga turnos reais da `klein_caelwyn` com as regras da escala, depois
de aplicar na cópia o ajuste de ficha do OOC: os avisos novos apontam só Klein, Gerhardt e Lorenz e somem
com o ajuste; o ritual do T000043 não muda; o T000063 rola e traz a faixa; T000113 e T000115 viram feito
casual sem dado; um mês de treino dá ≤ 1 marco e o 1º ano dá 2; gasto sem pendente e relógio à mão são
recusados; contra o Lorenz com piso 160 o duelo dura 3–5 golpes (com PV 24, todo golpe o derrubaria) e o
Infinito barra a espada dele. Com crítico pela margem 10+, a vantagem do Estilo fazia o Klein critar ~58%
contra CA 13 (dano médio 65, duelo sempre de 3); com crítico só no 20 natural e "com sobra" = +½ dos
dados, dano médio 48 e duelo de 3–5 golpes: 21/21).
`margem_bench.py` (2026-10-10 — o que a margem +10 faz no golpe, simulado em 4 cenários do elenco: só o 20
dobra, margem 10 dobra (antigo: Santo crita 35–58%), +1 dado, +½ dos dados; o autor escolheu +½).
`cd_replay.py` (2026-10-12 — a CD derivada de quem resiste, `88334ff:dev/plano_cd_quem_resiste.md`: as 26 CDs reais da
`klein_caelwyn` fora de CA, pela forma nova. 9 mudam: furtividade contra gente sai da ameaça (12→9, 18→13, a
forma velha é recusada); os números escolhidos na faixa social voltam ao meio; a passiva de Odília substitui o 18 à
mão; e Gerhardt, mago de barreira Santo, sobe de elite 15 para a linha "Praticante Santo+" 17 — a escolha livre
errava nos dois sentidos. Critérios do SM §34–35: 5/5).
`montador_replay.py` (2026-10-18 — o montador de turno, `b85dd9d:dev/plano_montador_turno.md`: duas cópias da `klein_caelwyn`
no commit `916614d` jogam T000141–T000145, uma pelo JSON original e outra por `turn add`; o estado sai igual nos 5,
com 12% menos bytes digitados e só os 6 pedaços de retcon em JSON. Achou que o local padrão do evento dependia da
ordem das linhas (corrigido: os padrões saem no fim do lote). Reencena 3 recusas medidas com a linha e a correção: 8/8).
