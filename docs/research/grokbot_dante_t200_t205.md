# Achados do Grok Bot, dante_silverhawk T000200–T000205, e a pesquisa externa do Chief (leva 43, 2026-10-27)

Fonte: `origin/mestre-grokbot` até `d536a60` (`git diff ce6de06 d536a60 -- dev/achados_grokbot.md hosts/`): 3 abertos do
T000200–T000202, 6 propostas "A" e 6 "B" da pesquisa do Chief (`aae3426`), a proposta de `hosts/grokbot/` (`85bac91`) e
3 achados do T000204–T000205 (`ca9f48f`, `d536a60`, com o esclarecimento do autor no t236). O autor pediu: pesquisar, ser
crítico e debater o que for pior. Decisões pelo pop-up de 2026-10-27: **pack estreito** de quem o jogador cita fora da
cena; **'evitar' e termo novo de fora**; **Wissen só saber, sem poder, e o Auswählen só passa se o Dante quiser mostrar**
(por padrão não passa); **`hosts/grokbot/` fica no branch do Grok**. O resto pela medição.
Simulação jogada: `dev/playtest/leva43_sim.py` → `dev/playtest/leva43/transcript.md`.

## Medição (klein 171 turnos de jogo, dante 151; dante no `85bac91`/`d536a60`)

| Proposta | Medido | Decisão |
|---|---|---|
| A1 pack por nome (World Info) | a fala do jogador cita NPC fora da cena em 50 turnos da klein e 25 da dante, com citações reais ("avisar Konrad", "escrever a Lorenz"); nenhum dos 39 retcons foi desse tipo. A função final (nome com maiúscula, o que serve a dois fora, quem está no lugar da cena fora porque o 🏠 já traz): klein 43, dante 15 | 📇 no `turn new`, até 3, uma linha cada (onde está, o que quer, último K sobre o PC) |
| A2a NPC fora da cena na narração | klein 125 turnos, dante 50: citar não é estar | fora |
| A2b/A3 lista "evitar" | 36 frases da dante com "frio/fria", 1–2 erradas ("pátio frio", "mão fria" certos); "herdeiro" + "Hugo": 2 frases, as duas certas ("o primogênito que não era herdeiro"). O erro é de sentido | fora; a causa foi a linha 48 do DNA ("reishi azul-branco, frio"), que se corrige na fonte, em forma positiva |
| A2c números na prosa | o próprio Chief: baixa confiança | fora |
| A4 termo novo do jogador | 20 casos nas duas mesas, 2 reais (Wissen): "Gojo", "Relaxa", "Detroit Smash" | fora; "entre inventar e perguntar, pergunte" já cobre |
| A5/aberto 2 errata do saber | o engine já tem `knowledge_changes` com `retract` (o Grok usou no T000170 e no T000194). Errata de turno que tira palavras que um K vivo do turno corrigido ainda carrega: dante 4 retcons com errata → K1539 (Greta, "frio"), K1214 (Hugo, "sol frio" e "sinto Mila e Otto", contra a TR0005), K1227/K1228 ("desde a infância, quando ele o maltratava", que o T000163 tirou como inventado) — os quatro velhos de verdade, três que o Grok não viu — e 6 falsos num só retcon (T000183) | aviso `AMEND_KNOWLEDGE` no retcon, que lista os K; peça de retirar no `turn add --help`; sem campo novo |
| A6 taxonomia de erros | os 39 retcons por classe: saber de quem não estava (T000040, T000170, T000194), posição/título (T000105, T000163), regra de mesa esquecida (T000182), fato inventado (T000144, T000160), hora (T000149), demografia (T000178), imagem fixa (T000201). Cada classe já tem guarda (EVENT_OUTSIDE_SCENE, 📌 da posição, 📜 a cada turno, SCENE_STALE) | fora como arquivo; a classificação fica aqui |
| hosts (a) checkpoint leve | o `/salvar` não grava o cursor: o da klein é de 22/10 ("abrir a S0009") com quatro turnos jogados depois (T000223–T000226) | `/salvar` grava o cursor; o `retomar` avisa ⚠️ o cursor mais velho que o último turno |
| hosts (b) 📍 no fim do turno | o 🧭/📍 já abre todo turno; o do fim só serve contra o resumo automático do Grok Bot | fica no DEMIURGUS |
| hosts (c) retomar enxuto | é a ordem do `rpg-resume` e do AGENTS §3 | nada |
| 1 (T000204) CD à mão | testes rolados com CD à mão por quem tem atributo 18+: klein 1 (T000125, INT 20, a CD escondida), dante 1 (T000204, CON 24 contra CD 12); os outros saíram pela tabela (os da klein antes do T000115 são de antes da regra do casual) | `DC_HAND_CASUAL` recusa: a faixa da tarefa vem da tabela (`mundo:`, `social:`, `vs:`, `passive:`) |
| 2 (T000205) CHECK_UNASKED | o erro vinha antes do feito casual: CAR 24 contra criado comum saía sem 📐 nem ✨ e o GM narrou no mínimo (o autor no t236: casual é no mínimo "com sobra") | a guarda só recusa quando um dado ia rolar; o casual passa com o 📐 (2 faixas = com sobra, 3+ = escala) e o ✨ |
| 3 DEMIURGUS (a)(c)(d) | (a) checkpoint por turno é barato e faz a linha OOC de "ponto salvo" sobrar; (c) CD pela tabela é o achado 1; (d) reler a seção da mesa no DNA antes de revelação | aplicado no `hosts/grokbot/DEMIURGUS.md`, no branch do Grok |

## Pesquisa

- **Gatilho por palavra-chave (A1).** O World Info do SillyTavern
  (<https://docs.sillytavern.app/usage/core-concepts/worldinfo/>) e os Story Cards do AI Dungeon
  (<https://help.aidungeon.com/faq/the-memory-system>) carregam a entrada quando a chave aparece no texto. A doc do
  SillyTavern registra os riscos: chave curta que casa dentro de outra palavra, recursão que puxa mais do que devia e
  orçamento estourado ("If the budget is exhausted, then no more entries are activated"). Por isso o 📇 é estreito: palavra
  inteira com maiúscula, nome que serve a dois fica de fora, sem recursão e com teto de 3.
- **Instrução negativa (A3).** Mandar "não diga X" ativa X: o ReboundBench (<https://arxiv.org/pdf/2511.12381>, nove
  modelos, 5.000 instruções) mede o "rebote irônico", mais forte sob carga semântica; Vrabcová et al.
  (<https://arxiv.org/html/2503.22395v1>) mostram que modelo maior lida melhor com negação, mas o efeito não some. Uma
  lista "evitar: frio" lida a cada turno, antes de narrar, é esse padrão. A correção na fonte, positiva ("o azul-frio é a
  cor; a presença do Rei é um astro"), não tem o problema.
- **Consistência em histórias longas (A6).** O ConStory-Bench ("Lost in Stories", Findings of ACL 2026,
  <https://arxiv.org/abs/2603.05890>) acha os erros mais em fatos e tempo, no meio da narrativa. Os retcons das duas mesas
  batem: fato (posição, saber) e tempo (hora). Os links "Orchestrated Reality" e "CriticaLLM" do Chief não foram conferidos.
- **Quando rolar (achados 1 e 2).** O SM §6 ("teste contra tarefa de faixa inferior = narrativo") e o "say yes or roll the
  dice" (registro da leva 42) dizem o mesmo: sem incerteza não há dado, e o tamanho vem da distância, não do mínimo. O erro
  do `CHECK_UNASKED` era de ordem: a guarda contra o dado não pedido rodava antes de o engine saber que não haveria dado.

## Ficou de fora

- **`knowledge_amend`** (aberto 2, A5): seria um segundo jeito de fazer o `retract` + `know`, que já preserva a história.
- **Pasta `hosts/` na main** e **`hosts/<host>/`**: o procedimento é do Grok, nada na main o lê, e o `CLAUDE.md` já é o
  adaptador do Claude Code.
- **"Narrar no piso" trocado em todo lugar**: só onde confundia (a mensagem do `CHECK_UNASKED` e a 📏 do `check`); o
  "piso da prosa" da régua do `turn new` diz o que quer dizer.
