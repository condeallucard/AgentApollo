# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–29) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 30 — o menu de 3 a 5 opções e o ritmo `acelerado_total` (2026-11-06)

> **Decidido pelo autor** (06/11, pop-up): menu de 3 a 5 opções; ritmo com regra e 🚪 mais cedo. **Ainda não liberado
> para envio**: o autor abre o DEV. Responde ao [Design] da dante no T000169.
> Aplique o que está escrito, na ordem. Onde o recado diz "o Dev decide", o como é seu. No resto, não há escolha a fazer.
> (O Grimório e a Pernida, guardados para o "nº 30", passam a ser o nº 31, se o autor o liberar.)

### Por quê (medido)

1. **O 5 fixo pede enchimento.** No T000169 o jogador mandou voltar, e "o carneiro espera vocês e o Ritual também". O
   Mestre parou na chegada e pôs no menu a cura do Gerard, o jantar, a resposta do Rolf a uma fala que o próprio Rolf
   deixou no ar e a leitura do núcleo com o Vislumbre. O Vislumbre está sempre ligado, segundo a narração do T000170. No T000170 o jogador
   escreveu: "eu queria ter essas informações de 1 a 4. Porque é como deveria ser". O engine exige exatamente 5
   opções (`validate.py` `MENU_SHAPE`, `narration.py` auditoria `MENU`). Medido nos turnos das duas mesas, opções que
   só pedem informação a quem está em cena ("Perguntar a…", "Diga-me…", "o que ele sabe"):
   **dante 30 em 128 menus**, klein 13 em 175. A dante repete a mesma opção em 4 menus seguidos: "Perguntar a Helga se o
   arquivo já disse de quem eram as três placas" (T000153, T000154, T000156, T000158).
2. **A correção da mesa não segura.** A mesma lição está **quatro vezes** no DNA da dante: T000022 (rotina em montagem),
   T000036 (sem informação em menus sucessivos), T000046 (sem menu para repetir o aceite) e T000169. O menu é escrito no
   fim, pela regra geral, e a regra geral manda 5. A correção é do sistema.
3. **O ritmo da dante é um dial morto.** `campaign.json#config.pace = "acelerado_total"`; o engine só o imprime no recap
   (`memory.py`, linha `⚙️ CONFIG`), e nenhuma regra diz o que ele faz. No Sistema Mestre o dial é RITMO, "acelerado /
   ACELERADO TOTAL (padrão — skips do jogador + zero side quest)". A dante tem 170 turnos em 19 dias, com 41 no dia 15
   e 30 no dia 9.
4. **🚪 do dia longo.** Replay dos turnos de jogo seguidos no mesmo dia (sem meta, criação e mundo). Com 15 e
   repetição a cada 10, o 🚪 dispara 4 vezes na dante. Com 8 e a cada 8, dispara 10 vezes, e a próxima seria agora:
   o dia 19 já tem 8 turnos, do T000159 ao T000170. A sua contagem da leva 91 deu 5 com 15: refaça o replay com o
   seu filtro e registre os números.

### Passo 1 — regra: `universes/mushoku_tensei/policies/narration.md` §6, item 4

Duas trocas; cada texto atual aparece **uma vez**.

**a)** saldo −1 byte

Atual:
```text
4. **Menu: 5 opções numeradas + "6. Outra ação (descreva)"** (SM §38);
   turno que emenda no seguinte vai sem (`menu: null`). As
   opções saem do estado
```
Novo:
```text
4. **Menu: 3 a 5 opções numeradas + "Outra ação (descreva)"**; turno
   que emenda vai sem (`menu: null`). Vaga não se enche: as
   opções saem do estado
```

**b)** saldo −2 bytes

Atual:
```text
   **Opção é ação ou fala do PC sobre o que já está gravado, nunca
   resultado.** Nem a opção nem a pergunta ao jogador carregam fato do
   mundo que ainda não existe: "conta a outra pista", "tenho novidade",
   "o que ele achou". O que não está no estado vira a ação de buscar ("ir
   perguntar"); o que está vem inteiro, sem opção para o resto. Se foi
   escolhida, o fato sai por `/retcon` da fala ou o PC diz o que sabe.
```
Novo:
```text
   **Opção é decisão sobre o que já está gravado, nunca resultado nem
   pedaço.** Opção ou pergunta com fato que não existe ("tenho novidade")
   vira a ação de buscar ("ir perguntar"); escolhida, `/retcon` da fala ou
   o PC diz o que sabe. Vem no turno, sem opção: o que alguém em cena
   sabe e o PC pediu ou a cena pede, o que sentido sempre ligado vê e a
   rotina declarada (comer, voltar, curar aliado fora de luta).
```

O exemplo do item 5 (o menu de 5 + "6. Outra ação") fica: 5 continua valendo.

### Passo 2 — regra: `universes/mushoku_tensei/rules/narration.json`

Duas chaves novas no nível de cima, depois de `long_stay`. Não mude as outras.

```json
"menu_size": {"source": "recado nº 30 do Designer, decisão do autor 2026-11-06 (dante T000169–T000170: o 5 fixo enchia a vaga com pedaço de informação e rotina; 30 opções de perguntar a quem está em cena em 128 menus)",
  "min": 3, "max": 5, "free": "Outra ação (descreva)",
  "rule": "a livre leva o número seguinte ao da última opção; fora da faixa, o turn add recusa (MENU_SIZE) e o validate avisa (MENU_SHAPE)"},
"pace": {"source": "SM §42, dial RITMO ('skips do jogador + zero side quest'); recado nº 30 do Designer, decisão do autor 2026-11-06 (dante T000170: 'está passando devagar os dias')",
  "acelerado_total": {"same_day_turns": 8, "every": 8,
    "routine": "volta, refeição, espera, viagem sem perigo e cura de aliado fora de luta vão em montagem até a próxima decisão real; o dia vira sem pedir"},
  "rule": "o turn new lê config.pace: com entrada aqui, o 🚪 do dia longo usa same_day_turns e every do ritmo no lugar de long_stay.same_day; ritmo sem entrada (acelerado) fica no long_stay.same_day"}
```

Em `long_stay.same_day`, acrescente ao fim do `note` (texto exato):
`; o ritmo acelerado_total usa narration.json#pace (8 e a cada 8; replay do recado nº 30: 10 na dante)`.
Troque o "10" pelo número do seu replay, se der outro.

### Passo 3 — engine (o Dev decide o como)

O comportamento que tem de existir:

1. **Menu de 3 a 5.** `turn add … menu` aceita de `menu_size.min` a `max` opções; fora disso recusa com `MENU_SIZE`,
   que diz a faixa e aponta `rules/narration.json#menu_size`. A livre gravada é `f"{len(options)+1}. Outra ação
   (descreva)"`: o `FREE` fixo de `turns.py`, o padrão de `apply.py` (`pending_menu.free`) e o de `memory.py` (recap)
   passam a sair da mesma função.
2. **Auditoria.** `narration.py`, critério `MENU`: aceita a faixa e procura a livre no número `len+1`, não no 6. A
   mensagem de falta cita o número certo.
3. **`validate.py` `MENU_SHAPE`**: avisa fora da faixa, com a mensagem `menu deveria ter de 3 a 5 opções + a livre`.
4. **`--option N`** (`turns.py`): com 3 opções, `--option 4` recusa e manda a livre por `--input`, como hoje com o 6.
5. **Ritmo.** O 🚪 do dia longo (`long_stay.same_day`, recado nº 26) lê `config.pace`; com `acelerado_total`, dispara
   em 8 turnos de jogo seguidos no mesmo dia e de novo a cada 8. A klein (`acelerado`) segue em 15 e a cada 10.
6. **Recap.** A linha `⚙️ CONFIG` mostra `pace=acelerado_total (rules/narration.json#pace)` quando o ritmo tem
   entrada. O ponteiro tem de passar no `POINTER_BROKEN`.

### Passo 4 — testes

Cada um reprova no engine de hoje e passa depois. Mostre as duas execuções no registro.

- menu de 3 opções com `4. Outra ação (descreva)` na narração: sem `MENU`, sem `MENU_SHAPE`, e `pending_menu.free` é
  `4. Outra ação (descreva)`;
- menu de 2 e de 6: o `turn add` recusa com `MENU_SIZE`;
- `--option 4` com 3 opções: recusa;
- campanha com `pace: acelerado_total`, 8 turnos de jogo no mesmo dia: o 8º `turn new` mostra o 🚪; com `acelerado`,
  não mostra;
- os testes atuais de menu de 5 seguem passando sem mudança, salvo os que testam a mensagem antiga.

Depois, a suíte inteira tem de dar `OK`. Registre o número de testes.

### Passo 5 — os outros textos que fixam o 5

Troca literal; o resto da linha fica igual. Saldo de cada troca ≤ 0.

| Arquivo | Atual | Novo |
|---|---|---|
| `AGENTS.md` §6, item 6 | `de 5 opções + "6. Outra ação (descreva)".` | `de 3-5 opções + "Outra ação (descreva)".` |
| `.agents/skills/rpg-turn/SKILL.md`, passo 5 | `A \`narrative\` é o texto inteiro que o jogador vê, com 🎲/⚙️`↵`e o menu 5 + 1.` | `A \`narrative\` é tudo o que o jogador vê, com 🎲/⚙️`↵`e o menu 3-5 + 1.` |
| `.agents/skills/rpg-turn/SKILL.md`, passo 7 | `menu 5 + "6. Outra ação (descreva)".` | `menu 3-5 + "Outra ação (descreva)".` |
| `.agents/skills/rpg-start-campaign/SKILL.md` | `e o menu 5 + 1.` | `e o menu 3-5 + 1.` |
| `agents/narrator.md` | `Fecha com o menu de 5 opções + "6. Outra ação (descreva)"` | `Fecha com o menu de 3-5 opções + "Outra ação (descreva)"` |
| `agents/narrator.md` | `(as 5 opções iguais às do` | `(as opções iguais às do` |
| `agents/narrator.md` | `` `menu` + "6. Outra ação (descreva)")`` | `` `menu` + "Outra ação (descreva)")`` |
| `agents/gm_orchestrator.md` | `☐ menu 5 + 1` | `☐ menu 3-5 + 1` |
| `gm/checklist.md` | `5 opções + "6. Outra ação" em todo turno` | `3-5 decisões + "Outra ação", nada de pedaço` |
| `gm/narration_review.md` | `5 opções numeradas + "6. Outra ação" no texto` | `3-5 opções numeradas + "Outra ação" no texto` |
| `gm/narration_review.md` | `as 5 opções saem do estado` | `as opções saem do estado` |
| `docs/architecture.md` | `menu 5 + 1` | `menu 3-5 + 1` |
| `docs/player_guide.md` | `num menu de 5`↵`opções + "6. Outra ação"` | `num menu de 3 a 5`↵`opções + "Outra ação"` |
| `engine/README.md` | `` `menu <1> <2> <3> <4> <5>` `` | `` `menu <1> <2> <3> [<4> <5>]` `` |
| `rules/index.json` | `menu de cinco opções` | `menu de três a cinco opções` |

`gm/checklist.md` e `docs/player_guide.md` sobem alguns bytes; compense na mesma linha ou na vizinha, ou registre o saldo. O `docs/state_format.md` muda só se o exemplo citar o 6 como regra.

### Passo 6 — simulação jogada

Numa cópia da dante no T000168, jogue o input do T000169, palavra por palavra. O turno tem de levar a volta em
montagem, a chegada, a cura do Gerard, o jantar e a resposta do Rolf ("quanto a Coroa paga"), e parar na primeira
decisão que só o PC toma (a taça a Rolf e a Frida). O menu tem de ter de 3 a 5 opções, nenhuma de "perguntar" ou de
"olhar com o Vislumbre". Grave o transcript em `dev/playtest/leva95/transcript.md`.

### Passo 7 — OOC das mesas (sem commit do estado)

**A dante está em jogo**, com estado fora do git. Edite só estes trechos e **não** faça `git add` de nada em
`campaigns/`.

- `campaigns/dante_silbern/memory/narration_dna.md`, linha da etiqueta: troque
  `- Menu: 5 opções + "6. Outra ação (descreva)"; no máximo 2 com etiqueta estilo Baldur's Gate 3`
  por `- Menu: 3 a 5 opções + a livre; no máximo 2 com etiqueta estilo Baldur's Gate 3`.
- Na mesma `narration_dna.md`, troque a linha inteira que começa com `- T000169 (OOC do jogador, 2026-11-06)` por:
  `- T000169 (OOC do jogador, 2026-11-06): menu e ritmo pela regra geral (policies/narration.md §6.4; rules/narration.json#pace, a mesa é acelerado_total).`
- `campaigns/klein_caelwyn/memory/narration_dna.md`: troque `(5 + "6. Outra ação")` por `(3-5 + "Outra ação")`.

Confira com `python3 -m engine validate <c> --json` nas duas: zero `POINTER_BROKEN`.

### Passo 8 — registro e commit

- `dev/achados_feitos.md`, no topo: `2026-11-06 · **leva 95, recado nº 30** · …`, com os números do replay, os testes que
  reprovaram e passaram, a suíte e "OOC aplicado nas mesas sem commit do estado".
- `dev/session-handoff.md` §0 e `dev/RETOMAR.md`: "Designer confere a leva 95".
- Commit só de `AGENTS.md engine tests universes gm agents .agents docs dev`, nunca `git add -A`. Mensagem:
  `Dev leva 95: menu de 3 a 5 decisões e o ritmo acelerado_total (recado nº 30)`. Depois, push.

### Não faça

- Não edite turnos aplicados nem os menus antigos.
- Não crie aviso de "opção de perguntar": medido, 30 na dante e 13 na klein. Parte delas é escolha legítima
  ("Perguntar a Cordélia se alguma das três aceitaria…"). Por isso a garantia fica na regra e na vaga que não se
  enche, e não num regex.
- Não implemente o "zero side quest" do SM: o autor não o decidiu. O `gm/checklist.md` já cobre ("side quest ainda
  menor que o fio").
- Não mude o limite de etiquetas (`menu_tags.max_tagged`).

### Como o Designer confere

O diff das duas trocas da `narration.md` (saldo −3), as chaves `menu_size` e `pace`, os testes novos reprovando e
passando, a suíte, o transcript da simulação (o menu sem pedaço), o `validate` das duas mesas e o `git show --stat`
sem `campaigns/`.
