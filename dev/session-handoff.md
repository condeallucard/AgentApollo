# Handoff do Dev — o que o cursor não cabe (2026-11-08, leva 118)

> Lido pelo chat Dev depois do `/clear`, **depois** do cursor (`dev/RETOMAR.md`, que vence este arquivo) e do
> `dev/achados.md`. Aqui fica só o que ainda vale: pendências vivas, como retomar o j3, o objetivo maior e as
> armadilhas. O registro de cada leva está em `dev/achados_feitos.md` (o mais novo no topo) e no git; a versão
> longa deste arquivo (o diário das levas 1–110 e a tabela de mecânicas) está em `git show d01afbed:dev/session-handoff.md`.
> O fluxo autoritativo da leva está em [dev/fluxo-da-leva.md](fluxo-da-leva.md).

## 1. Pendências vivas

- **Contexto do Mestre por turno (prioridade do autor, 2026-11-11):** no Grok (300 mil de contexto), dois turnos
  enchem e há compactação automática; o autor viu ~250 mil num turno. Medido na don_asura (só leitura): caminho
  quente 39 KB, recap 15 KB, ficha do PC 21 KB, 20 fichas 85 KB, `rules/*.json` 309 KB (social 48, origins 47,
  narration 31), `gm/` da mesa 198 KB, campanha inteira 841 KB. 250 mil tokens num turno pedem algo perto de 0,8 MB
  de texto: o Mestre está abrindo arquivos inteiros (regra JSON, fichas, a `gm/` da mesa) ou repetindo leitura e
  recusa. Hipótese: cada ponteiro (📎, `rules`, "ver arquivo X") convida a abrir o arquivo todo. Caminho, pelo
  princípio do autor (o engine cobre a maioria): a saída do engine traz o trecho exato que o Mestre precisa
  (cartão da regra, da ficha, da cena), em vez do caminho do arquivo. **Antes de mexer:** (1) medir um turno real
  do Grok (pedir ao autor o log ou as chamadas daquela sessão); (2) qualidade: comparar a mesma cena numa cópia,
  antes e depois, sem cortar nada de que o Mestre precise. Modularizar continua certo para o Dev: o problema é o
  ponteiro virar leitura inteira para o Mestre.
- **Suíte lenta (pedido do autor, 2026-11-11):** 891 testes; `tests/paralelo.py -j 4` levou 153 s no Dev e
  272 s no Codex; em série, 5 a 6 min. Próximo passo: medir por arquivo e por teste (os mais lentos, o custo
  do `setUp` que copia o workspace por teste, o que roda o CLI em subprocesso) e propor com o ganho medido.
  A cópia por teste é pequena (~0,7 MB, cerca de 55 arquivos), então a causa provável é outra.
- **Rascunhos do Mestre da don_asura no git:** 28 arquivos `_t*`/`_npc_*`/`_mk_*` (~167 KB) em
  `campaigns/don_asura/gm/`, repetindo os turnos. O autor aprovou apagar, mas a mesa estava no meio de um turno
  (2026-11-11): só depois desse turno, num commit de campanha separado, e com uma regra para o Mestre nomear
  rascunho `.tmp-*` (o `.gitignore` já ignora).
- **`dev/playtest` antigo (89 pastas, 2 MB):** o autor perguntou o ganho; é pequeno (menos ruído na busca do Dev,
  nada para o Mestre). Fazer só junto com outra arrumação, por tag do git, guardando os scripts ainda usados.
- **`dev/proximo_goal.md` está parado:** o /goal da rodada 3 virou o j3, e a parte "fica com o autor" já foi
  decidida. Recomendação ao autor: encerrar o arquivo (fica no git) ou reescrevê-lo com o próximo objetivo.
- **O ⏳ fica em 12 turnos:** o autor decidiu, em 2026-11-11, que ele mesmo acompanha o contexto.

- **OOC da klein** (levas 97/98, 107, 114, 115, 117 e as que vierem): em `dev/ooc-pendente.md`, para colar quando a
  mesa abrir. Apagar a seção quando o autor confirmar que colou.
- **j3 do jogador cego:** pausado pelo autor no T14 de 30 (o `T000018` da cópia; a narração `T018` não foi ao
  jogador). Só volta quando o autor liberar. Procedimento no §2. Parado desde 2026-11-05: o Dev lembra o autor
  em toda leva. Recomendação: encerrar o episódio no T14, que já deu 12 atritos (`rodada3/relatorio.md`), porque
  os 16 turnos que faltam custam muito uso. As mesas ao vivo (don_asura, dante) já servem de teste real.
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
