# Handoff do Dev — o que o cursor não cabe (2026-11-08, leva 118)

> Lido pelo chat Dev depois do `/clear`, **depois** do cursor (`dev/RETOMAR.md`, que vence este arquivo) e do
> `dev/achados.md`. Aqui fica só o que ainda vale: pendências vivas, como retomar o j3, o objetivo maior e as
> armadilhas. O registro de cada leva está em `dev/achados_feitos.md` (o mais novo no topo) e no git; a versão
> longa deste arquivo (o diário das levas 1–110 e a tabela de mecânicas) está em `git show d01afbed:dev/session-handoff.md`.
> O fluxo da leva (teste que reprova e passa, worktree, OOC, commit + push) está na memória do agente
> ("Fluxo Dev ← achados do jogo", "Mestre da dante"); não se repete aqui.

## 1. Pendências vivas

- **OOC da klein** (levas 97/98, 107, 114, 115, 117 e as que vierem): em `dev/ooc-pendente.md`, para colar quando a
  mesa abrir. Apagar a seção quando o autor confirmar que colou.
- **j3 do jogador cego:** pausado pelo autor no T14 de 30 (o `T000018` da cópia; a narração `T018` não foi ao
  jogador). Só volta quando o autor liberar. Procedimento no §2.
- **Raridade por rank:** fila do Designer, com pesquisa; o Dev não começa sozinho.
- **[Design] abertos** em `dev/achados.md`: são do Designer; o Dev só confere a leva que vier do recado dele.

## 2. Retomar o j3 (quando o autor liberar)

Onde está: programa fixo `dev/playtest/rodada3/programa.md` (o GM não edita), `transcript.md`, `atritos.jsonl`,
`relatorio.md`, `escolhas.json`; laudo do Designer fora da árvore desde `d8a04ac2` (`git show 7b35b4a6:design/laudo-j3-T01-T07.md`, com o adendo T08–T12).
Snapshot da campanha `rei_que_delega` em `dev/playtest/rodada3/copia/rei_que_delega/` (até `T000018`) e os
helpers do GM em `copia/gm/` (`gm.py`, `tr.py`, `eng`, scripts por turno, `narr/` com narrações `T0NN.md` e
respostas `PNN.txt`, `brief_jogador.py`, `retomada.md`).

1. Sandbox nova: `driver.sandbox("rodada3_rei", base=<scratchpad>)` (`dev/playtest/driver.py`), copiar
   `copia/rei_que_delega/` para `<cópia>/campaigns/` e `copia/gm/` para o scratchpad; trocar o caminho fixo em
   `gm.py` e o `ROOT` em `eng`. Conferir com `engine validate rei_que_delega`. **Não** rodar o `mundo.py`
   (remonta do zero). A cópia tem o engine do dia em que foi tirada: um turno `meta.*` migra para o engine de
   hoje antes do próximo turno de jogo (como o `T000010`).
2. Jogador: um `jogador-cego` novo (o id antigo não sobrevive ao `/clear`), com o texto de
   `copia/gm/brief_jogador.py`, a resposta P14 e a narração T018. Anotar a troca no transcript.
3. Próximo do jogo: o conselho da tarde (`SCH0003`): a carta de Milis, as duas contas de Hilda; o dízimo e a
   escola de Milis viram instituição quando o conselho os fundar; o gatilho da fase 2 (o rei anuncia a partida)
   no menu. Número do mundo por dado vai com `roll --why`. Fase 3: um fechamento de estação por vez
   (`rpg-world-tick`), nunca 2 anos num turno.
4. A cada turno: atrito no `atritos.jsonl`, turno no transcript (`tr.py`), uma linha ao autor; o Designer audita
   cada turno. No fim (T30 ou orçamento): auditor novo com o prompt do `programa.md` §8, `relatorio.md` final e a
   lista priorizada (§9).
5. Lições do GM nesta run: o `character()` do driver não deriva PV da VIT (passe `hp=` = 10 + 2×mod(VIT)); NPC
   em `npc_decisions` só percebe eventos em que é ator ou testemunha; narração e script com o Write (heredoc
   come barras).

## 3. O objetivo maior

**Mundo Pleno = ter sistema para tudo o que o jogador se dispuser a fazer.** A validação é o jogador cego:
subagente que vê só narração e menu, inovador, com conhecimento da Terra, overpower e às vezes personagem de
outra obra traduzido para a gramática do mundo. Ele joga numa cópia isolada; o GM joga o protocolo completo e
anota atritos (`SEM_SISTEMA`, `SISTEMA_RASO`, `RECUSA_INDEVIDA`, `PASSOU_INDEVIDO`, `BUROCRACIA`,
`INCOERÊNCIA`; métrica: atritos por 10 turnos); um auditor lê depois.

- Personas que faltam: engenheiro reencarnado, munchkin caçador de exploit, patriarca geracional (os 5 cenários
  da rodada 3 em `dev/proximo_goal.md`).
- Motores genéricos a partir do que o piloto achar: Projeto (invenção, obra, pesquisa, empresa) e Organização
  (banco, guilda, ordem, igreja; o Naruto RPG do autor tem `engine/organizacao.py`, as 5 qualidades do REIGN).
  O de instituição já existe (levas 66 e 68, `rules/domain.json#institutions`).
- Régua por âmbito: Kingmaker, Birthright, REIGN (reino); Ars Magica (pesquisa); Pendragon (geração); Blades
  (projetos, facção). Toda importação passa por bench contra o SM com dados reais.

## 4. Armadilhas deste ambiente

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
