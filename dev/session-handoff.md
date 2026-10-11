# Handoff do Dev — próxima leva: o piloto do jogador cego (2026-10-11)

> Arquivo de retomada do chat Dev depois do `/clear` (temporário: a próxima leva de Dev o reescreve).
> Leia inteiro antes de agir. O chat SESSÃO segue em **JOGO** (parado enquanto o Dev muda coisas):
> **não toque no `RETOMAR.md`** nem use a skill `fechar`. Fluxo de sempre: memória "Fluxo Dev ← achados
> do jogo".

## 0. Ao abrir: lembre o autor

1. **O OOC geral ainda não foi mandado ao SESSÃO.** O autor segura o OOC enquanto o Dev muda coisas; o
   texto pronto (escala + crítico + falha crítica + falar a magia + ajuste de ficha) está em
   **`dev/ooc-pendente.md`**. Se houver mudança nova, junte-a lá. Ele está aplicado quando o `validate` da
   `klein_caelwyn` não mostra mais `PV_BELOW_RANK_FLOOR`, `CASUAL_FEATS_MISSING` nem `TECHNIQUE_INCOMPLETE`.
2. **O piloto do jogador cego só roda com o OK do autor** (pedido de 2026-10-11): pergunte antes. O autor
   quer **acompanhar a primeira run**: cada turno vai para `dev/playtest/rodada3/transcript.md` (narração,
   menu e escolha do jogador cego), para ele seguir pelo painel sem gastar contexto do chat.

## 1. Estado

- Tudo no **`main`** (`dc1aa3b`). As branches `escala` e `worktree-magia` foram juntadas por
  fast-forward; os worktrees foram removidos e as branches ainda existem (`git branch -d` apaga sem perigo).
- Suíte: 395 testes OK no `main`. `validate` válido nas duas campanhas (na `klein_caelwyn`, só os avisos
  que o OOC resolve). `escala_replay.py` 21/21; `magia_bench.py` 8/9 (o M2 mede o passado e segue 🔴).
- Commits desta leva: `3401618` bench da magia · `3278614` rascunho do programa · `e7765c6` falha crítica
  só no 1 · `44f8aeb` revisões antigas (tudo fica) · `d6e523e` e `3aab60e` programa revisado ·
  `dc1aa3b` falar a magia.
- `dev/playtest/rodada2/narra.py` quebra num `check` social recusado por `CHECK_UNASKED` (trava de uma leva
  anterior, não da magia): o roteiro precisa de `--vs` ou de outro teste. Não corrigido.

## 2. O que entrou (referência rápida)

| Mecânica | Onde | Códigos |
|---|---|---|
| Folga 📐 no `check` e no `attack`; sem dado por 2+ ranks/faixas, a distância escolhe | `checks.json#margin_bands` | — |
| Feito casual ✨ com imagens da ficha (atributo efetivo 21+) | `attributes.json#casual_feats`, `stats.casual_feats` | `CASUAL_FEATS_MISSING` |
| Piso de PV: Santo 160, Rei 300 | `attributes.json#derived.hp_max.rank_floor` | `PV_BELOW_RANK_FLOOR` |
| Deslocamento 1/1,25/1,5/3/10/50× por faixa de AGI; `speed_band` sobe | `attributes.json#speed_by_band` | — |
| `engine train`: d20/semana vs CD 10, marco em 50·(n+1)², gasto baixa pendentes | `progression.json#training_clock` | `TRAINING_CLOCK`, `TRAINING_SPEND` |
| Técnica com mecânica (`advantage {when, counter}` via `--tecnica`, `initiative`, `speed_band`, atributo) e origem | `swordsmanship.json#technique_mechanics` | `TECHNIQUE_MECHANICS`, `TECHNIQUE_INCOMPLETE` |
| Crítico só no 20 natural; **falha crítica só no 1 natural**; no golpe, "com sobra" +½ dos dados, "escala" e 20 dobram | `checks.json#degrees`, `combat.json#critical.by_band` | — |
| **Falar a magia:** `--forma` obrigatória, `--escala <rank>` acha rank e sobrecarga, `--mana N` é a potência, `--velocidade` só registro; quem conjura em silêncio encanta por padrão (canto pleno); efeito Deus só de conjurador Deus; mista `agua+vento` com CON CD 15 (falha = metade da mana) | `magic.json#speaking`, `#effect_ceiling`, `#mixed_magic`, `#amplification_chant.default_for_silent_casters`; `engine/magic.py#route_cast`, `#cast_on_turn` | `CAST_NO_FORM`, `SCALE_OUT_OF_REACH`, `MANA_DECLARED_SHORT`, `BAD_MIXED`, `MIXED_RANK_TOO_LOW`, `CAST_MIXED_CHECK` |

Não feito (opcional, sem pressa): ×2 do treino na infância do reencarnado no relógio
(`progression.json#multipliers.reencarnado_infancia`); Estilo do lado de quem defende.

## 3. Próximo trabalho

**j3. Piloto do jogador cego**, pelo `dev/playtest/rodada3/programa.md` (revisado pelo autor em
2026-10-11: reino fundado pelo PC de maneira overpower, ministros altamente leais, viagem ao Continente
Demônio, 30 turnos / 8 estações / 2 retcons, o jogador vê 🎲/⚙️). **Perguntar ao autor antes de rodar.**
A persona 2 (rei tipo Yhwach) está esboçada no §11 do programa e não roda neste piloto.

**Preparado em 2026-10-11 (nada rodou com o jogador ainda):**
- `.claude/agents/jogador-cego.md`: persona do §4 palavra por palavra, `omitClaudeMd: true`, `model: opus`,
  `tools: ToolSearch` (inerte; zero ferramentas faz o Claude Code recusar o agente). A pasta
  `.claude/agents/` nasceu nesta sessão: **o Claude Code só a enxerga depois de reiniciar** (a lista de
  tipos de agente vem do início da sessão). O status do git (mensagens de commit) chega ao subagente
  sem opção de desligar: o auditor confere.
- **Sessão zero como jogador real** (pedido do autor): a moldura do programa é fixa; o jogador escolhe nome,
  domínios do antecedente, as duas artes de Santo, a mãe do herdeiro e ajusta o resto por cima. A
  proposta (mensagem 1) está pronta no `transcript.md`. Depois das respostas: gravar em `escolhas.json`,
  rodar `python3 dev/playtest/rodada3/mundo.py <scratchpad>` (recusa apagar uma cópia com turno de
  jogador), ajustar `abertura.md` e servir a primeira cena.
- Acompanhamento do autor: `transcript.md` turno a turno (aberto no painel), uma linha por turno no chat
  e o transcript mandado como arquivo no fim de cada fase.
- `atritos.jsonl` já tem 2 atritos da montagem (legitimidade sem número; lealdade na escala de afeto).
- Ensaio feito: os dois turnos de montagem passam, `validate` ✅ (só `UNUSED_TRAIT`), abertura 100% no
  `engine narration`.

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

- `engine check`/`attack`/`train` (e o `cast --turn` da magia mista) gravam no `dice/log.jsonl` da
  campanha: teste pelo CLI só numa cópia (`dev/playtest/driver.py`, `sandbox(..., base=<scratchpad>)`).
  O `cast` sem `--turn` só calcula.
- `Path.write_text` no Windows grava CRLF: use o Edit ou `write_bytes`. `json.dump` reformata o arquivo
  de regra inteiro: insira blocos como texto. Heredoc transforma `\\n` em quebra real.
- Sessão em worktree recusa comando git encadeado, com `$TMP` ou com script `python3 - <<EOF`: comandos
  simples, o Edit, arquivos `.tmp-*` no worktree; lá o `test_skills_follow_the_open_standard` falha (sem o
  link `.claude/skills`), no `main` passa.
- `Universe.rank_index` começa em 1 (0 = ausente); `u.ranks` é lista de índice 0.
- A suíte leva ~2,5 min: rode em segundo plano e espere a notificação.
- Saída com emoji no Bash: `PYTHONIOENCODING=utf-8`.

## 6. Referências lidas

- Sistema Mestre: §4, 4-B, 5-A, 6, 7, 12–20, 30, 30-A, 30-A-1, 30-A-2, 30-B, 30-C, 34–37, 39 (erro 28),
  XI-1, XI-4, XI-5, XI-5-A, XI-7.
- Naruto RPG do autor (`C:\Users\Daniel\OneDrive\Documentos\NARUTO RPG`): `rules/TESTES.md` §9, 32,
  32-4 a 32-6 (Estilo); `rules/PROGRESSAO.md` §34; cabeçalho do `engine/organizacao.py`;
  `REFERENCIAS.md` §2 e 4-B. **Não lidos:** `dev/DERIVACOES.md`, `dm/RECOMPENSA.md`.
