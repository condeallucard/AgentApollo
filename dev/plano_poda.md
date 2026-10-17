# Plano: poda das regras com orçamento (2026-10-16)

> Pedido: `docs/research/revisao_projeto.md` §3. Enxugar o que o DM lê sem perder
> comportamento e travar o crescimento com teste. Nada sai sem o OK do autor;
> `policies/content.md` não se mexe; o SM é norte, não verdade.

## 1. Linha de base (medida em bytes UTF-8, `wc -c`)

Conjunto: `AGENTS.md`, `gm/*.md`, `agents/*.md`, `.agents/skills/*/SKILL.md`,
`universes/mushoku_tensei/policies/*.md` (38 arquivos).

| Data | Total |
|---|---|
| 2026-10-04 (`8b2f388`) | 134 KB |
| 2026-10-16 (`68c67c4`) | **189,0 KB** (+41%) |

Onde cresceu (10-04 → 10-16): `gm/dice_and_oracle.md` 3,2 → 17,8 KB (+14,6:
formas da CD, oráculo, mistério); `narration.md` +7,3; `gm_conduct.md` +5,4;
`gm/combat.md` +3,7; `rpg-turn` +2,9; `time_and_world.md` +2,7. Os seis somam
37 dos 55 KB.

**Caminho quente** (lido em todo turno): `AGENTS.md` 14,8 + `rpg-turn` 5,5 +
`gm/turn.md` 7,4 + `narration.md` 15,5 + `agents/narrator.md` 2,4 = **45,6 KB**.
O `dice_and_oracle.md` (17,8) entra em quase todo turno com dado.

## 2. Cortes, por tipo

(a) regra que o engine cobra → uma linha e o código · (b) caso de borda no
caminho principal → arquivo do assunto · (c) a mesma regra em vários lugares
→ uma fonte e ponteiro · (d) prosa → exemplo canônico.
Bytes = trecho atual medido; "fica" = estimativa do que sobra.

### `gm/dice_and_oracle.md` (17,8 → ~11,5 KB)

| # | Tipo | Trecho | Agora | Fica | O que acontece |
|---|---|---|---|---|---|
| D1 | a | L40–50, depois da tabela das formas | 748 | 300 | `DC_WRONG_FORM` numa linha; a categoria do extra se grava na 1ª aparição (o engine não cobra: fica) |
| D2 | a | L52–80, opções do `check` | 2040 | 1100 | `SKILL_ART`, `ANTECEDENT_DOMAIN`, "⚠️ À MÃO": o engine recusa e explica; fica a lista de opções |
| D3 | c | L95–116, folga + "sem dado" + "quando não rolar" | 1312 | 800 | a escala por distância aparecia 3× no arquivo; fica uma vez |
| D4 | a+d | L151–173, "fato ou escolha" + "detalhe banal" + `ORACLE_IS_CHECK` | 1495 | 450 | a tabela "Quem age?" (L140–149) já é o exemplo canônico; ficam os dois códigos, "grupo sem nome escapa: vale a tabela" e "banal = óbvio, na dúvida `certo`" |
| D5 | a | L186–192, CD de quem escondeu | 510 | 280 | o `check` já imprime a dica `hidden_dc` quando a CD é à mão |
| D6 | a | §3-A mistério, L203–251 | 3413 | 1700 | sai a história do achado (L205–208); os 6 passos ficam, cada código numa linha |
| D7 | a | §4, L253–291 | 2325 | 1500 | `ORACLE_WHY`, `ORACLE_HAS_FACTS`, `ORACLE_FACT_MISSING`, `--seen`: uma linha cada; a tabela do d100 fica |

### `policies/narration.md` (15,5 → ~12,5 KB)

| # | Tipo | Trecho | Agora | Fica | O que acontece |
|---|---|---|---|---|---|
| N1 | c | §4 L131–134, vitória tem eco | 291 | 90 | fonte: `gm_conduct.md` §9 |
| N2 | c | §5 L153–157, gente não caricatura | 347 | 120 | fonte: `gm_conduct.md` "Marca, não bordão" |
| N3 | b+c | §6.5 L224–230, voz de personagem de outra obra | 463 | 90 | já está em `gm/character_creation.md` (L74–83); o que falta lá (régua 🎭, `[Antecedente: <nome>]`) vai junto |
| N4 | d | §6.5 L200–237, etiquetas | 2742 | 1500 | um menu-exemplo canônico (5 + 1, uma etiqueta de perícia, uma de identidade) no lugar do parágrafo do BG3 e de metade das regras; os três códigos ficam |
| N5 | c | L239–241, menu em aberto na retomada | 150 | 0 | está em `gm/turn.md` §0, `save_and_resume.md` e `rpg-resume` |

**§1-A (cena íntima, teto declarado) não se mexe**: é a decisão do autor sobre
o SM §33, colada ao `content.md`.

### `policies/gm_conduct.md` (13,5 → ~11 KB)

| # | Tipo | Trecho | Agora | Fica | O que acontece |
|---|---|---|---|---|---|
| G1 | c | §1 L30, resolução por escala | 69 | 0 | fonte: `gm/dice_and_oracle.md` |
| G2 | c | §8 L168–171, capacidade do PC na investigação | 282 | 0 | fonte: `gm/dice_and_oracle.md` §2–3 e `AGENTS.md` §8 |
| G3 | c | §9 L186–197: impacto cotidiano, escala de atributos, "proibido puxar para trás" (2ª vez no arquivo), descrição física | 852 | 200 | impacto e descrição: `narration.md` §4–5; escala: `rules/attributes.json`; "puxar para trás" se funde no §8 |
| G4 | c | §5 L125–133, disciplina política | 538 | 250 | fonte: `gm/governance.md`; ficam as quatro linhas-regra |
| G5 | — | §7 L159–160, exemplo do "warm up" | 120 | 0 | exemplo só desta campanha |

### `gm/turn.md` (7,4 → ~5,2 KB) e `rpg-turn` (5,5 → ~4,6 KB)

| # | Tipo | Trecho | Agora | Fica | O que acontece |
|---|---|---|---|---|---|
| T1 | b | `turn.md` L82–90, "Mandato e cargo gravam o escopo" | 640 | 90 | vai para `gm/governance.md` (seção nova "Cargos e mandatos"); no `turn.md` fica um ponteiro de uma linha |
| T2 | c | `turn.md` L121–134, "Erros frequentes" | 1237 | 450 | as mensagens do engine já explicam; as 4 correções que não são óbvias (`STALE_REVISION`, `RETRACT_RETCON_ONLY`, `ROLL_REF`, `PERMISSION`) vão para a tabela de recuperação do `save_and_resume.md`, que já tinha `STALE_REVISION` |
| T3 | c | `turn.md` L43–54, passo Rules | 948 | 550 | repete a skill e o `dice_and_oracle.md` |
| R1 | a | `rpg-turn` L25–34, treino e feitiço | 1094 | 750 | o `train` e o `cast` imprimem o pendente e o tamanho |
| R2 | b | `rpg-turn` L47–57, campos de feito, eco e recompensa | 789 | 450 | detalhe em `rules/social.json#victory_echo` e `rules/rewards.json` |

### Outros

| # | Tipo | Trecho | Agora | Fica | O que acontece |
|---|---|---|---|---|---|
| W1 | c | `time_and_world.md` L76–83 (tamanho da iniciativa, reação pública, fios, mapa político) | 600 | 100 | fonte: `gm_conduct.md` §3–5 |
| W2 | — | `time_and_world.md` L52–64, nomes da campanha (Thomas, Lorenz, Mirabel, "o disco") | 1100 | 750 | exemplos genéricos |
| V1 | d | `governance.md` L53–65, lista de campos | 912 | 300 | os campos entram no JSON-exemplo que já está acima |
| V2 | a | `governance.md` L77–83, L98–105, L132–140 (estação, guerra, banco) | 1689 | 1000 | códigos numa linha |
| C1 | c | `character_creation.md` L106–113, uso obrigatório de bênção | 590 | 250 | fonte: `gm_conduct.md` §8 |
| P1 | c | `patron.md` L83–88, turno típico | 341 | 0 | está na skill `rpg-patron` item 4 |
| A1 | c | `agents/rules.md` L14–21, formas da CD | 601 | 250 | fonte: `gm/dice_and_oracle.md` |
| A2 | c | `agents/narrator.md` L20–24, menu | 401 | 200 | fonte: `narration.md` §6 |
| K1 | c | `gm/combat.md` L8–13, escala | 393 | 200 | — |
| AG | c | `AGENTS.md` §8 | ~1300 | ~900 | o mistério e a investigação viram ponteiro para o `dice_and_oracle.md` |

### Procedência e nomes da campanha (decisão do autor, pergunta 3)

14 citações "(achado klein_caelwyn T…)" e 9 exemplos com nomes da campanha
(Klein, Thomas, Lorenz, Aurel, Ithriel, o disco, o Goku) nas regras. A regra é
agnóstica; a procedência fica no `dev/achados_feitos.md` e no git. ~1,2 KB.

## 3. Soma e meta

Cortes acima: **~20 KB** → **~169 KB** (−11%). Caminho quente: 45,6 → ~38,5 KB
(−16%); `dice_and_oracle.md` −35%.

Os números das seções ficam (`narration.md` §6.5, `gm_conduct.md` §8/§9,
`dice_and_oracle.md` §3-A…): outros arquivos e testes os citam.

**Nenhum corte acima muda o sentido de uma regra.** O que muda de lugar:
T1 (mandato), T2 (erros), N3 (voz de outra obra). Voltar aos 134 KB de 10-04
exige cortar regra viva (o `dice_and_oracle.md` cresceu com cinco achados reais).

## 4. Orçamento (teste em `tests/test_project.py`)

Ao lado do `test_agents_md_is_the_lean_contract`: teto por arquivo de regra e
teto do total, com a mensagem "regra nova substitui ou muda de lugar". Forma
e números: pergunta 2.

## 5. Verificação

1. Suíte inteira (`python3 -m unittest discover -s tests`, em segundo plano).
2. `python3 -m engine validate` na `demo_roa` e na `klein_caelwyn`.
3. Replay de turnos reais da `klein_caelwyn` numa cópia (`dev/playtest/driver.py`,
   sandbox no scratchpad), um por regra que mudou de lugar ou encolheu:
   T000130 (mandato → `governance.md`), T000146 (forma da CD), T000142 (menu sem
   fato), T000165 (mistério), T000191 (referência que o GM não conhece) e o
   oráculo de escolha (T000090). Para cada um: o DM, lendo só as regras novas,
   chega à regra? Método: pergunta 4.

## 6. Decisões do autor (2026-10-16, pop-up)

1. Meta: **~169 KB** (−11%), só o que não muda sentido.
2. Orçamento: **teto por arquivo** = tamanho depois da poda + ~5%; total ≤ meta + 2%.
3. Procedência: **tirar** as citações de achado e os nomes da campanha das regras.
4. Replay: **subagente de contexto limpo** como DM.
5. Meta revista (2.º pop-up): a poda sem mudar sentido fechou em 175,8 KB, não nos ~169
   estimados; o autor **aceitou ~176 KB**. Total ≤ 179 000 bytes; teto por arquivo =
   tamanho depois da poda + ~5% (`tests/test_project.py`, `RULE_BUDGET`).

## 7. Resultado

Total: **189,0 → 175,8 KB (−7%)**. Caminho quente: 45,6 → 41,2 KB (−10%).
As estimativas do §2 eram otimistas (a primeira medida também estava inflada por CRLF
do Windows; tudo voltou a LF).

| Arquivo | Antes | Depois | |
|---|---|---|---|
| `AGENTS.md` | 14.8 | 14.7 | -1% |
| `gm/character_creation.md` | 8.5 | 8.2 | -4% |
| `gm/combat.md` | 8.5 | 8.4 | -2% |
| `gm/dice_and_oracle.md` | 17.8 | 13.7 | -23% |
| `gm/governance.md` (recebeu "Cargos e mandatos") | 10.1 | 9.9 | -2% |
| `gm/knowledge.md` | 2.4 | 2.2 | -7% |
| `gm/narration_review.md` | 4.8 | 3.8 | -20% |
| `gm/patron.md` | 5.5 | 5.1 | -7% |
| `gm/save_and_resume.md` (recebeu 2 erros do `apply`) | 4.7 | 4.9 | +4% |
| `gm/time_and_world.md` | 5.9 | 5.2 | -13% |
| `gm/turn.md` | 7.4 | 5.4 | -27% |
| `agents/gm_orchestrator.md` | 2.2 | 1.9 | -13% |
| `agents/narrator.md` | 2.4 | 2.2 | -8% |
| `agents/rules.md` | 3.4 | 3.1 | -10% |
| `rpg-combat` | 3.1 | 3.0 | -3% |
| `rpg-start-campaign` | 2.9 | 2.6 | -9% |
| `rpg-turn` | 5.5 | 5.3 | -4% |
| `policies/gm_conduct.md` | 13.5 | 12.5 | -7% |
| `policies/narration.md` | 15.5 | 13.6 | -12% |

`policies/content.md` e `narration.md` §1-A não mudaram. Citações de achado e nomes da
campanha saíram de todas as regras.

Verificação:
- Suíte: 451 testes, 1 falha que não é da poda (`test_skills_follow_the_open_standard`: neste
  worktree `.claude/skills` é pasta, não link; no checkout principal é junção).
- `validate`: `demo_roa` e `klein_caelwyn` válidas (só avisos de jogo).
- Replay: um subagente de contexto limpo jogou 5 turnos (T000205–T000209) numa cópia da
  `klein_caelwyn` do `main` (T000204) com as regras novas; 5/5 aplicados, `narration` 100%.

| Regra que mudou | O DM achou? |
|---|---|
| Mandato → `governance.md` "Cargos e mandatos" (T1) | sim: seguiu o ponteiro do `turn.md` e gravou o fato com o escopo |
| Forma da CD (D1, D2) | sim: `--dc vs:comum,profissional`, a maior |
| Fato ou escolha do NPC (D4) | sim: local do NPC pela ficha, ir chamar o pai = decisão dela |
| Teste social sem quem resista (`CHECK_UNASKED`) | sim: sem `check` no pedido ao chefe da casa |
| Mistério amarrado (D6) | leu o §3-A; tomou `ORACLE_FISHING` numa pergunta que é de outro fio (lacuna que já existia: vai ao `dev/achados.md`) |
| Menu sem fato, etiquetas (N4) | menus sem fato inventado; nenhum pediu etiqueta, então o exemplo novo não foi exercitado |
| Referência que o GM não conhece (G5) | não testado (só saiu o exemplo; a regra ficou igual) |
