# Handoff do Dev — o que o cursor não cabe (2026-11-08, leva 118)

> Lido pelo chat Dev depois do `/clear`, **depois** do cursor (`dev/RETOMAR.md`, que vence este arquivo) e do
> `dev/achados.md`. Aqui fica só o que ainda vale: pendências vivas, o objetivo maior e as
> armadilhas. O registro de cada leva está em `dev/achados_feitos.md` (o mais novo no topo) e no git; a versão
> longa deste arquivo (o diário das levas 1–110 e a tabela de mecânicas) está em `git show d01afbed:dev/session-handoff.md`.
> O fluxo autoritativo da leva está em [dev/fluxo-da-leva.md](fluxo-da-leva.md).

## 1. Pendências vivas

- **Leva 133 (feita em 2026-11-11): melhoria do Mestre.** `fix`, `ooc`, selo do estado (`STATE_EDITED_OUTSIDE`) e o desejo
  que aparece (`shows`, `desire_line`, `fetish_kind` do dado, `--motive desejo`, `DESIRE_UNSHOWN`, procura com peso 3);
  registro em `dev/achados_feitos.md`. **Próximo:** remedir com a mesma régua (`git show dfc48bd4:arquivo/playtest:dev/playtest/leva133/mestres.py`
  e `roubo.py`) depois de umas sessões: NPC contra o PC (Claude 12%, Grok Bot 18%, Codex 36%),
  decisões com desejo (dante 5 de 46), sessões com escrita por fora (Claude 24 de 57). Ficaram de fora: o esqueleto do
  turno no `turn new` (ideia 4; medir quais peças faltam nos registros novos) e a coerência com a stance (0 NPCs frias ou
  hostis nas mesas: nada a disparar). O `engine/README.md` está no teto do orçamento: os comandos novos estão no `--help`.
- **Contexto do Mestre por turno (prioridade do autor, 2026-11-11):** medido na leva 132 com uma sessão real do
  Grok no Cursor (retomada, T14, T15, OOC da don_asura, 10/11; o registro que o autor trouxe, fora da árvore).
  Cada chamada foi repetida sobre o estado de hoje: T14 263 KB, T15 153 KB. Peso: **código do engine ~38%** (o
  Grok lia `turns.py`, `apply_narrative.py`, `apply_npc.py` atrás da gramática das peças e do que cada recusa pede,
  antes mesmo de ser recusado), regra e política aos pedaços ~20% (Grep e Read em `rules/*.json`, `gm/oracle.md`,
  em vez de `engine rules`), `knows --json` 40 KB. Feito na leva 132: AGENTS §2 "nem lê `engine/` e `tests/`",
  `@arquivo` no `turn add --help`, `MENTION_UNREGISTERED` com a correção, `--json` sem indentação (−27%), o
  `(segredo)` no `knows` em texto. **Próximo:** (1) medir de novo com o próximo registro do Grok (o autor exporta
  a conversa do Cursor; o registro guarda o comando, não a saída); (2) auditar as mensagens de recusa que não
  dizem a peça a escrever (a leva 132 só fez as que o Grok procurou); (3) a hipótese D: o 📚 `see` e o 📎 viram
  cartão na saída, em vez do caminho do arquivo, medido contra o mesmo registro. A leva 130 (AP-05) já tinha
  visto que o peso é o histórico acumulado: estas são as leituras que o enchem.
  **Simulado na leva 132** (o Claude como Mestre numa cópia da don_asura, engine novo, sem abrir `engine/`): um
  turno com oráculo, dado, NPC que entra em cena e decisão em ~43 KB (5 envios ao `turn add`, todas as recusas com a
  correção; o cartão do NPC na recusa pegou uma contradição da narração; `engine narration` 100%). Atritos achados:
  nenhum comando mostra o mapa político (leu-se `world/political_map.json`); `roll` pede `--campaign` e o erro não
  diz. **Próxima leva (pedido do autor): melhoria do Mestre** — descrição melhor e conferir se ele funciona bem;
  só entra o que deixa o Mestre melhor, nunca pior. O Claude é o Mestre mais usado: os registros do Claude Code
  (`~/.claude/projects/<projeto>/*.jsonl`) guardam a saída das ferramentas, ao contrário do Cursor.
- **Suíte:** leva 132 de 349 s para 291 s em série (−17%): o vocabulário do universo do `name_vocab` fica em cache
  no objeto `Universe` e o `listdir` usa `scandir`. Próximo ponto quente medido: o `validate_campaign` roda duas
  vezes por apply (o de antes, para não repetir aviso velho, e o de depois), ~36% do `test_rewards`; mudar isso
  mexe no que o Mestre vê, então só com proposta medida.
- **`dev/playtest` antigo (89 pastas, 2 MB):** o autor perguntou o ganho; é pequeno (menos ruído na busca do Dev,
  nada para o Mestre). Fazer só junto com outra arrumação, por tag do git, guardando os scripts ainda usados.
- **O ⏳ fica em 12 turnos:** o autor decidiu, em 2026-11-11, que ele mesmo acompanha o contexto.
- **OOC das mesas:** nenhum (2026-11-12: o Dev aplicou tudo nas duas mesas paradas; mesa parada não recebe OOC). A klein saiu em 2026-11-11: o autor recria se voltar.
- **j3 do jogador cego: encerrado no T14** pelo autor (2026-11-11), com os 12 atritos de `rodada3/relatorio.md`.
  As mesas ao vivo servem de teste real. O procedimento para retomar uma cópia está em
  `git show 25c79fb0:dev/session-handoff.md` §2; o `dev/proximo_goal.md` saiu da árvore
  (`git show 25c79fb0:dev/proximo_goal.md`), com as personas e os cenários da rodada 3.
- **Raridade por rank:** fila do Designer, com pesquisa; o Dev não começa sozinho.
- **[Design] abertos** em `dev/achados.md`: são do Designer; o Dev só confere a leva que vier do recado dele.

## 2. O objetivo maior

**Mundo Pleno = ter sistema para tudo o que o jogador se dispuser a fazer.** A validação é o jogador cego:
subagente que vê só narração e menu, inovador, com conhecimento da Terra, overpower e às vezes personagem de
outra obra traduzido para a gramática do mundo. Ele joga numa cópia isolada; o GM joga o protocolo completo e
anota atritos (`SEM_SISTEMA`, `SISTEMA_RASO`, `RECUSA_INDEVIDA`, `PASSOU_INDEVIDO`, `BUROCRACIA`,
`INCOERÊNCIA`; métrica: atritos por 10 turnos); um auditor lê depois.

- Personas que faltam: engenheiro reencarnado, munchkin caçador de exploit, patriarca geracional (os 5 cenários
  da rodada 3 em `git show 25c79fb0:dev/proximo_goal.md`).
- Motores genéricos a partir do que o piloto achar: Projeto (invenção, obra, pesquisa, empresa) e Organização
  (banco, guilda, ordem, igreja; o Naruto RPG do autor tem `engine/organizacao.py`, as 5 qualidades do REIGN).
  O de instituição já existe (levas 66 e 68, `rules/domain.json#institutions`).
- Régua por âmbito: Kingmaker, Birthright, REIGN (reino); Ars Magica (pesquisa); Pendragon (geração); Blades
  (projetos, facção). Toda importação passa por bench contra o SM com dados reais.

## 3. Armadilhas deste ambiente

- A mesa joga ao vivo no mesmo checkout: engine, regra e teste se editam **num worktree desde a primeira
  edição**; antes do `merge --ff-only`, rebase no `main` (ele anda com os commits do Designer e das mesas).
  Commit só de arquivos de dev, nunca `campaigns/`.
- No worktree o `test_skills_follow_the_open_standard` pode falhar (sem o link `.claude/skills`); no `main` passa.
- `engine check`/`attack`/`train` gravam no `dice/log.jsonl`: teste pelo CLI só numa cópia (o driver, ou a
  campanha dentro do worktree, revertida com `git checkout -- campaigns/` e `git clean -fd campaigns/`).
- O PowerShell 5.1 (`Get-Content -Raw` + `Set-Content`) lê e grava em ANSI e estraga a acentuação (o cursor da leva 119): edite
  com o Edit ou com Python em UTF-8, nunca pelo PowerShell.
- `Path.write_text` no Windows grava CRLF: Edit, `write_bytes` ou `open(..., newline="\n")`. `json.dump`
  reformata o arquivo de regra inteiro: insira blocos como texto.
- Saída com emoji: `PYTHONIOENCODING=utf-8`. Os testes rodam de dentro de `tests/` (`cd tests && python3 -m
  unittest test_x`) ou com `discover -s tests`.
- Suíte inteira ~6 min: uma vez por leva, em segundo plano; durante a leva só os arquivos afetados.
  `tests/test_project.py` põe teto de bytes nas skills e no caminho quente (HOT_PATH ≤ 39 KB).
- `Universe.rank_index` começa em 1 (0 = ausente); `u.ranks` é lista de índice 0.
- Evento gravado pelo apply tem as chaves todas (`feat: null` etc.): teste "em branco" com `is None`, não com `in`.
