# Handoff do Dev — próxima leva: falar a magia e o piloto do jogador cego (2026-10-10, noite)

> Arquivo de retomada do chat Dev depois do `/clear` (temporário: a próxima leva de Dev o reescreve).
> Leia inteiro antes de agir. O chat SESSÃO segue em **JOGO**: **não toque no `RETOMAR.md`** nem use a
> skill `fechar`. Fluxo de sempre: memória "Fluxo Dev ← achados do jogo".

## 0. Ao abrir: lembre o autor destas decisões (antes de começar o trabalho)

1. **Falha crítica simétrica?** O crítico de sucesso virou só o 20 natural (padrão d20, `cc9939b`/`95486dd`),
   mas a falha crítica continua em **margem −10 ou 1 natural** (`rules/checks.json#degrees.critical_margin`).
   Pergunta: a falha crítica também fica só no 1 natural? Dado: nas 22 rolagens reais da `klein_caelwyn`
   não houve nenhuma falha crítica. Ela importa porque é a única que traz o efeito oposto ao que o PC quis
   (`degrees.failure_meaning`). Recomendação: simétrica (só o 1), pelo mesmo motivo do sucesso: com a CA e
   as CDs que não crescem com o rank, o −10 pesa só em quem está muito abaixo, e lá a escala já decide.
2. **O DM aplicou o OOC geral?** Conferir no transcript do SESSÃO (memória "Fluxo Dev", lição de ler o
   `.jsonl`): turno `meta.ledger` com PV do Klein 300/300, Gerhardt 160/160, Lorenz 160/160;
   `source: "tutor:npc_lorenz"` na Corte Celeste; imagens de feito casual de CAR e CON (o jogador
   aprova); `speed_band` do Ao (1 = 3×, 2 = 10×; o jogador escolhe). `validate` limpo dos avisos
   `PV_BELOW_RANK_FLOOR`, `CASUAL_FEATS_MISSING`, `TECHNIQUE_INCOMPLETE` = aplicado.
3. **Revisões antigas do autor** ainda em aberto em `dev/proximo_goal.md` (faixas `rpg_adaptation` da
   rodada 1; devoção ±10, migração 14/60 dias e 10 %/2 %, poligamia no Continente Demônio; guia de nomes
   `cult_nomes`; `policies/content.md` §1.5; diárias de escolta). Só lembrar; não bloqueiam o trabalho.

## 1. Estado

- Tudo no **`main`** (`cc9939b`). A branch `escala` foi juntada por fast-forward e o worktree removido; a
  branch ainda existe (`git branch -d escala` apaga sem perigo).
- Suíte: 388 testes OK no `main`. `validate` válido nas duas campanhas (na `klein_caelwyn`, só os avisos
  que o OOC resolve). `python3 dev/playtest/escala_replay.py` passa 21/21.
- Commits da leva: `2dda2ec` attack · `a1e0919` feito casual · `4889510` piso de PV · `0c0c39b`
  deslocamento · `99297e3` treino · `aa6ec0a` técnicas · `38493bb` replay · `842fc52` docs · `8bdacca`
  achados · `03f3cd9` handoff renomeado · `95486dd` crítico só no 20 · `cc9939b` margem do golpe.

## 2. O que entrou (referência rápida)

| Mecânica | Onde | Códigos |
|---|---|---|
| Folga 📐 no `check` e no `attack`; sem dado por 2+ ranks/faixas, a distância escolhe | `checks.json#margin_bands` | — |
| Feito casual ✨ com imagens da ficha (atributo efetivo 21+) | `attributes.json#casual_feats`, `stats.casual_feats` | `CASUAL_FEATS_MISSING` |
| Piso de PV: Santo 160, Rei 300 | `attributes.json#derived.hp_max.rank_floor` | `PV_BELOW_RANK_FLOOR` |
| Deslocamento 1/1,25/1,5/3/10/50× por faixa de AGI; `speed_band` sobe | `attributes.json#speed_by_band` | — |
| `engine train`: d20/semana vs CD 10, marco em 50·(n+1)², gasto baixa pendentes | `progression.json#training_clock` | `TRAINING_CLOCK`, `TRAINING_SPEND` |
| Técnica com mecânica (`advantage {when, counter}` via `--tecnica`, `initiative`, `speed_band`, atributo) e origem | `swordsmanship.json#technique_mechanics` | `TECHNIQUE_MECHANICS`, `TECHNIQUE_INCOMPLETE` |
| Crítico só no 20 natural; no golpe, "com sobra" +½ dos dados, "escala" e 20 dobram | `checks.json#degrees`, `combat.json#critical.by_band` | — |

Não feito (opcional, sem pressa): ×2 do treino na infância do reencarnado no relógio
(`progression.json#multipliers.reencarnado_infancia`; o Klein já é adulto); Estilo do lado de quem
defende (no Naruto vira desvantagem do atacante).

## 3. Próximo trabalho, em ordem (cada passo: teste que reprova no código antigo e passa no novo, suíte, commit)

**j1. Mecânica de falar a magia** (achado aberto em `dev/achados.md`). O `cast` nunca foi usado em 123
turnos: a mana sai por `inc` à mão e o DM não sabe que feitiço o jogador soltou, porque o Mushoku cataloga
poucas magias. Decisão do autor: o padrão é **encantado e anunciado**; silencioso é pedido do jogador.
Esperado: o jogador declara pelas **3 decisões do SM §14** (forma, potência, velocidade) e o engine resolve
rank, custo, sobrecarga e escala. Antes de desenhar: reler SM §14–§18; ler `engine/magic.py#plan_cast`
(já tem sobrecarga por ordem de grandeza, canto, silenciosa, `--release`, `--metodo`) e
`rules/magic.json#spells`; medir no histórico quantos `inc stats.mana.current` sem `reason: cast:` existem
(candidato a aviso, como o `DAMAGE_UNSOURCED`); levar uma proposta ao autor antes de mudar regra.

**j2. `dev/playtest/rodada3/programa.md`** do piloto "O Rei que delega" (já rei, 3 ministros, decreta,
delega tesouro e exército, viaja 2 anos, volta para a crise; 30 turnos). **O autor revisa antes de rodar.**

**j3. Piloto do jogador cego** (seção 4).

Mudança grande de regra vai numa branch em worktree (`.claude/worktrees/<nome>`, `EnterWorktree`), porque o
SESSÃO usa o `main` ao vivo; junta com `ExitWorktree` keep + `git merge --ff-only` no checkout principal.

## 4. O objetivo maior (o autor cobrou que não se esqueça)

**Mundo Pleno = ter sistema para tudo o que o jogador se dispuser a fazer.** A validação é o **jogador
cego**: subagente que vê só narração e menu (não lê código nem regras), **inovador**, com **conhecimento
da Terra** (banco quase perfeito, imprensa, sociedade por ações, saneamento, produção em série…),
**overpower** e às vezes **personagem de outra obra** traduzido para a gramática do mundo (ex.: rei tipo
Yhwach, de Bleach). Ele joga numa cópia isolada; o GM joga o protocolo completo e anota **atritos**; um
auditor lê depois e pega o que o GM não confessou.

- Atritos: `SEM_SISTEMA`, `SISTEMA_RASO`, `RECUSA_INDEVIDA`, `PASSOU_INDEVIDO`, `BUROCRACIA`,
  `INCOERÊNCIA`. Métrica: atritos por 10 turnos.
- Do "loop do Karpathy" fica: `programa.md` do autor (cenários fixos entre rodadas), orçamento fixo por
  episódio, avaliador que eu não edito, "fica ou volta" nas correções. Não fica: otimizar um número.
- Personas: rei tipo Yhwach; engenheiro reencarnado; munchkin caçador de exploit; rei que delega tudo e
  some; patriarca geracional. Os 5 itens da rodada 3 em `dev/proximo_goal.md` viram cenários jogados.
- Motores genéricos (desenhar a partir do que o piloto achar): o relógio que enche com a folga (já existe
  no treino) como base; **Projeto** (invenção, obra, pesquisa, técnica própria, empresa); **Organização**
  (banco, guilda, ordem, exército, escola, espiões, igreja — o Naruto RPG do autor tem
  `engine/organizacao.py`, as 5 qualidades do REIGN).
- Régua por âmbito no formato da Régua B do Naruto (`REFERENCIAS.md` §2): Kingmaker, Birthright, Reign
  (reino); Ars Magica (pesquisa); Pendragon (geração); Blades (projetos, facção); PF2 (feats).
- Toda importação de outro RPG passa por bench contra o SM com dados reais (memória "Importação de outro
  RPG só testada"). Lição do Naruto: não inflar atributo; o impacto vem da camada de escala.

## 5. Armadilhas deste ambiente

- `engine check`/`attack`/`train` gravam no `dice/log.jsonl` da campanha mesmo sem turno: teste pelo CLI
  só numa cópia (`dev/playtest/driver.py`, `sandbox(..., base=<scratchpad>)`).
- `Path.write_text` no Windows grava CRLF: use o Edit ou `write_bytes`. `json.dump` reformata o arquivo
  de regra inteiro: insira blocos como texto. Heredoc transforma `\\n` em quebra real.
- Sessão em worktree recusa comando git encadeado ou com `$TMP`: comandos simples, `.tmp-*` no worktree;
  lá o `test_skills_follow_the_open_standard` falha (sem o link `.claude/skills`), no `main` passa.
- Saída com emoji no Bash: `PYTHONIOENCODING=utf-8`.

## 6. Referências lidas

- Sistema Mestre: §4, 4-B, 5-A, 6, 7, 12–20, 34–36, 39, XI-1, XI-4, XI-5, XI-5-A, XI-7. **Não lidas:**
  §30 (governo), §37 (viagem).
- Naruto RPG do autor (`C:\Users\Daniel\OneDrive\Documentos\NARUTO RPG`): `rules/TESTES.md` §9, 32,
  32-4 a 32-6 (Estilo); `rules/PROGRESSAO.md` §34; cabeçalho do `engine/organizacao.py`;
  `REFERENCIAS.md` §2 e 4-B. **Não lidos:** `dev/DERIVACOES.md`, `dm/RECOMPENSA.md`.
