# Achados do Grok Bot, dante_silverhawk T000107–T000110 (leva 38, 2026-10-24)

Fonte: `origin/mestre-grokbot` até `3666656` (`dev/achados_grokbot.md`, Abertos). Decisões do autor pelo pop-up de
2026-10-24 nos itens 2, 5 e 6; os itens 1 e 7 já vinham aprovados (rodadas 1–5 da Linhagem Quincy).

## 1. Ajudante local da Linhagem Quincy (pedido aprovado, só executar)

`campaigns/dante_silverhawk/gm/tools/linhagem.py`, no branch do Grok: `registro`, `auswahlen` (lote de rascunho para o
`turn add`), `check` e `selftest`. Não grava estado e o engine não o importa. Réguas das rodadas 1–5
(`gm/research/auswahlen_linhagem_quincy.md` §0). Escolhas do ajudante, ditas no topo do arquivo: Letra = traço `letra_<x>`;
Schutzstaffel = título; velho = idade a partir de 2/3 da vida da raça (o cânone não dá número; `--velhos`/`--nao-velhos`
corrigem); a subida da redistribuição grava `stage_base`, não reserva mana nova (§3.6 B) e volta na redistribuição seguinte
(Q11). Simulação numa cópia da dante: dois Auswählen seguidos pelo `turn add` + `apply`, `validate` limpo.

## 2. Faixa 📐 "raspando" 0–4 → 0–1 (decisão do autor)

Medido nos turnos aplicados: klein 27 sucessos com CD, 41% em 0–4 e 26% em 0–1; dante 11, 45% e 27%.

- **D&D 5e:** bater a CD é sucesso; o "Success at a Cost" do DMG (p. 242) vale para quem **falha** por 1 ou 2, que pode
  passar com uma complicação ([EN World, DMG 242](https://www.enworld.org/goto/post?id=7116888);
  [Nerdarchy](https://nerdarchy.com/optional-rules-succeeding-with-consequences-in-dd/)).
- **PF2e:** graus de sucesso pela margem de 10 (crítico ±10), sem sucesso parcial
  ([Paizo, Critical Hits and Critical Failures](https://paizo.com/blog/critical-hits-and-critical-failures);
  [Roll20, Checks](https://roll20.net/compendium/pf2/Rules:Checks)).
- **PbtA:** o 7–9 (sucesso com custo) é 15/36 = 42% das rolagens e o 10+ é 17%: o custo é a **maioria** dos sucessos, ao
  contrário do que o Demiurgus disse. É desenho do 2d6; num d20 a régua do autor (+4 é sucesso normal) é a da família d20.

Entrou: `checks.json#margin_bands` (limpo a partir de 2), `gm/dice_and_oracle.md`, testes e o `band()` do bench lendo a
tabela. Ficou de fora: o "sucesso com custo" na falha por pouco (5e), que ninguém pediu.

## 3. `turn add` sem desfazer pedaço

`drop <campo>[n]` tira o pedaço; o `@n`/`@f<n>`/`@k<n>` dos seguintes desce um, e quem cita o tirado recusa o lote.
`set rumors[0].about_event @3` já funcionava (o caminho com índice do `ops.py`); agora está no `--help` e no README. A saída
lista todo evento do turno como `@n tipo «começo do resumo»`.

## 4. `--importance` e `--public` do `event`

O README dizia só o nome da flag. `--importance` é inteiro (1–10, padrão 3, 7+ épico) e `--public` é o resumo público em
texto: `--public true` gravava "true" como o que os de fora viram. Agora recusa true/false com a explicação. Na dante isso já
aconteceu: o E000180 (T000107, o enforcamento na ponte) tem `public_summary: "true"`, e as 5 testemunhas guardaram a crença
"true" (K0965–K0969). O recado ao Grok pede o retcon (a klein não tem nenhum caso).

## 5. MENU só depois do apply (decisão do autor)

O `turn add` mostra a auditoria da narração inteira (`NARRATION`) quando o turno tem `narrative`: medido nos últimos 30
turnos da klein, 6 tinham falha (MENU 2, ROLLS 4, REGISTER 2, NAMES 1), todas corrigíveis antes do selo. O apply só
acrescenta o menu no fim de uma narração sem nenhuma linha numerada (`MENU_APPENDED`); menu diferente do gravado fica no
aviso, e o texto nunca é reescrito.

## 6. Iniciativas em massa (decisão do autor)

Medido: klein, 13 ticks com 4+ iniciativas fora de cena (T000187: 15; T000226: 8, abertas agora); dante, T000107 com 8. O
tick lista até `social.json#npc_initiative.offstage_per_tick` = 3 (plano ou prazo primeiro, depois quem decidiu há mais
tempo); as outras seguem vencidas e voltam no tick seguinte, sem gravar nada. Em cena e com agenda (SCH) vencida aparecem
sempre, fora da conta. O recap usa a mesma escolha. Base: Dungeon World, princípio "Think offscreen, too"
([Roll20, The GM](https://roll20.net/compendium/dw/Rules:The%20GM)).

## 7. Nomes alemães × `HERITAGE_NOT_PC` e o marco falso do Auswählen

- A exceção é **dado da campanha**: `world/table_rules.json`, campo `nomes_herdados` com as fontes de traço
  (`dom:pc_dante`, `linhagem:pc_dante`) cujo portador pode ter técnica com o nome de uma Herança do PC. Sem a regra, ou sem o
  dom, segue recusado; Herança em ficha de NPC nunca passa. Só a dante declara (a TR0001 ganha o campo por turno do GM).
- `RELEASE_UNLOCK`: a reclassificação aprovada levou `marco:medio:…` que não houve. Como na promoção de rank, turno
  `meta.retcon` com `retcon:<motivo>` corrige o estágio sem marco.
