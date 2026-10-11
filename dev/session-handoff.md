# Handoff — escala, feats e o jogador cego (Dev, 2026-10-10)

> Arquivo de retomada do chat Dev depois do `/clear` (temporário: a próxima leva de Dev o reescreve). Leia inteiro antes de agir.
> O chat SESSÃO segue em **JOGO**: **não toque no `RETOMAR.md`** nem use a skill `fechar`.

## 0. Estado (2026-10-10, fim do dia)

Passos **a–h feitos** na `escala` (`2dda2ec` attack · `a1e0919` feito casual ·
`4889510` piso de PV · `0c0c39b` deslocamento · `99297e3` treino · `aa6ec0a`
técnicas · `38493bb` replay 21/21 · `842fc52` docs) e **juntados ao `main`**
(passo i); worktree removido. O OOC geral ao DM foi entregue no chat Dev.
Próximo: **passo j** (mecânica de falar a magia → `programa.md` do piloto →
jogador cego). O crítico agora é só o 20 natural, e no golpe a margem "com
sobra" soma +½ dos dados (decisões do autor; o Estilo fazia o Klein critar ~58%
pela margem 10+; `dev/achados.md`, Resolvidos; `dev/playtest/margem_bench.py`).

## 1. Onde está o trabalho

- **Branch `escala`** numa cópia isolada (git worktree):
  `C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\.claude\worktrees\escala`.
  Entrar com `EnterWorktree` (parâmetro `path` = esse caminho). O `main` continua
  sendo o que o SESSÃO usa; só junta quando tudo passar (passo 4.i).
- Commits no `main` (já valendo para o jogo): `3e37c97` (sobrecarga ×10 ≥ ×5) e
  `14e55b9` (bench).
- Commits na `escala` (ainda NÃO no main): `1f68afe` (sobrecarga por ordem de
  grandeza + Física Aplicada) e `10ed63d` (folga e escala no `check`).

## 2. O objetivo maior (o usuário cobrou que eu não esqueça)

**Mundo Pleno = ter sistema para tudo o que o jogador se dispuser a fazer.** A
validação final é o **jogador cego**: um subagente que vê só narração e menu (não lê
código nem regras), **inovador**, com **conhecimento da Terra** (banco quase perfeito,
imprensa, sociedade por ações, saneamento, produção em série…), **overpower** e às
vezes **personagem de outra obra** traduzido para a gramática do mundo (ex.: um rei
tipo Yhwach, de Bleach: fragmento de alma, dar e tomar poder de súditos, ver o futuro).
Ele joga numa cópia isolada; o GM joga o protocolo completo e anota **atritos**; um
auditor lê depois e pega o que o GM não confessou.

- Tipos de atrito: `SEM_SISTEMA`, `SISTEMA_RASO`, `RECUSA_INDEVIDA`,
  `PASSOU_INDEVIDO`, `BUROCRACIA`, `INCOERÊNCIA`. Métrica: atritos por 10 turnos.
- Do "loop do Karpathy" (autoresearch) fica: `programa.md` escrito pelo autor
  (cenários fixos entre rodadas), orçamento fixo por episódio, avaliador que eu não
  edito, e "fica ou volta" nas correções. Não fica: otimizar um número.
- Personas: rei tipo Yhwach; engenheiro reencarnado; munchkin caçador de exploit;
  rei que delega tudo e some; patriarca geracional.
- **Piloto proposto:** "O Rei que delega" (já rei, 3 ministros, decreta, delega
  tesouro e exército, viaja 2 anos, volta para a crise), 30 turnos. Antes de rodar,
  escrever `dev/playtest/rodada3/programa.md` e o **autor revisa**.
- Os 5 itens da rodada 3 em `dev/proximo_goal.md` viram cenários jogados, não roteiros.
- **Motores genéricos** (desenhar a partir do que o piloto achar): relógio que enche
  com a folga do teste (base); **Projeto** (invenção, obra, pesquisa, técnica própria,
  empresa); **Organização** (banco, guilda, ordem, exército, escola, espiões, igreja).
  O Naruto RPG do autor já tem o de Organização: `engine/organizacao.py` (as 5
  qualidades do REIGN medidas dos insumos).
- **Régua por âmbito** contra RPGs melhores, no formato da Régua B do Naruto
  (`REFERENCIAS.md` §2, nota 0–10 com coluna "comparável?"): Kingmaker, Birthright,
  Reign (reino); Ars Magica (pesquisa); Pendragon (geração); Blades (projetos,
  facção); PF2 (feats).

## 3. Decisões do autor (2026-10-10)

- Os 8 itens ficam **se o teste mostrar que são bons para o RPG** ("é importação de
  conceito de outro mundo"). O bench (`dev/playtest/bench_escala.py`) mediu e ajustou.
- Achado 2: padrão **encantado e anunciado**; silencioso é pedido do jogador. O defeito
  real ficou aberto em `dev/achados.md`: falta a **mecânica de falar a magia**
  (o `cast` nunca foi usado em 123 turnos; a mana sai por `inc` à mão; o Mushoku
  cataloga poucas magias). Esperado: o jogador declara pelas 3 decisões do SM §14.
- Aprovados com "Pode continuar": sobrecarga por ordem de grandeza e piso de PV
  (Santo 160, Rei 300).
- Lição do Naruto (`REFERENCIAS.md` 4-B): **não inflar atributo** (lá o atributo cru
  quebrou a bounded accuracy). O impacto vem da camada de escala.

## 4. O que falta, em ordem (cada passo: teste que reprova no código antigo e passa no novo, suíte, commit na `escala`)

a. **`attack`** (`engine/checks.py#run_attack`): faixa da folga no acerto e, sem
   rolagem por 2+ ranks, faixa pela distância (igual ao `check`; `R.margin_band`,
   `R.gap_band` já existem em `engine/rules.py`).
b. **Imagens de feito casual**: atributo efetivo > 20 pede 2–3 imagens em
   `stats.casual_feats[ATR]` (o `check` já as mostra). Aviso no `validate`
   (`CASUAL_FEATS_MISSING`). O Klein tem CAR 22 e CON 22 efetivos.
c. **Piso de PV por rank**: `rules/attributes.json#derived.hp_max` ganha
   `rank_floor {santo: 160, rei: 300}` (a ameaça equivalente, A ↔ santo, S ↔ rei);
   aviso `PV_BELOW_RANK_FLOOR`. Na campanha: Klein (rei, 20), Gerhardt (santo, 10),
   Lorenz (santo, 24) → OOC.
d. **Deslocamento por faixa de AGI**: `rules/attributes.json#speed_by_band`
   1 / 1,25 / 1,5 / 3 / 10 / 50× (30× reprovou: não deixa o som para trás); traço ou
   técnica com `mechanics.speed_band` sobe a faixa (o Ao do Klein); mostrar no
   `status` e no 📏.
e. **Relógio de treino**: `engine train <c> --actor --art --weeks N --turn T`. Um
   teste por semana: d20 + mod (espada: maior de FOR/AGI; magia: INT) + bônus de rank
   contra **CD 10 fixa**; a folga acumula (falha desconta, piso 0); o marco fecha em
   **50·(n+1)²**; sem teto de calendário (o bench mostrou que é desnecessário). Estado
   `training.<arte>.clock {progress, marcos, pendentes}`. Gastar um marco (+1 atributo
   de treino físico, ou técnica/estilo com `source: "treino:<arte>"`) baixa
   `pendentes`; o `apply` recusa gasto sem pendente. O `training.hours` antigo
   continua para a promoção de rank (`progression.json#training_days`). Números do
   bench: Klein faz o 1º marco na ~4ª semana, 2 no 1º ano, 8 em 20 anos; o nativo vai
   de 14 a 21 em ~18 anos; skip de 1 mês dá no máximo 1.
f. **Feats e técnicas com mecânica**: vocabulário fechado que o engine lê
   (`advantage {when, counter}` = Estilo, declarado com `--tecnica` no `check` e no
   `attack`; `initiative n`; `speed_band n`; deltas de atributo, que
   `R.effective_attribute` passa a ler também das técnicas). O `apply` recusa técnica
   NOVA sem `mechanics` ou sem origem (`tutor:<id>` | `marco:<feito>` |
   `treino:<arte>` | `recompensa:R####` | `criada:<projeto>`). Migrar as técnicas do
   SM §20 em `rules/swordsmanship.json`. Corte Celeste do Klein (T000109, ensinada
   pelo Lorenz) → OOC.
g. **Rejogar turnos reais** numa cópia da `klein_caelwyn` (`dev/playtest/driver.py`,
   como o `recompensa_stress.py`): T000043 (ritual), T000063/T000113/T000115
   (testes), T000084 (treino), um duelo contra o Lorenz. Novo `dev/playtest/escala_replay.py`.
h. **Docs**: `docs/state_format.md` (casual_feats, relógio, mecânica e origem de
   técnica), `engine/README.md` (`train`, `cast --metodo`), `gm/turn.md`,
   `gm/dice_and_oracle.md` (faixas, feito casual), skills `rpg-turn`, `rpg-combat`,
   `rpg-world-tick` ("/skip foco treino" → `engine train`).
i. **Juntar ao main**: do checkout principal, `git merge escala`; suíte inteira;
   `validate` nas duas campanhas; `dev/achados.md` e `dev/playtest/README.md`
   atualizados; remover o worktree (`ExitWorktree` com remove, ou `git worktree
   remove`). **OOC único** para o DM: o que mudou nas regras + os ajustes de ficha
   (piso de PV, imagens de CAR/CON, mecânica do Corte Celeste, `speed_band` do Ao) —
   o DM propõe os números e grava só com o sim do jogador.
j. Depois: **mecânica de falar a magia** (achado aberto), o `programa.md` do piloto
   (o autor revisa) e o **piloto do jogador cego**.

## 5. O que o bench mediu (`python3 dev/playtest/bench_escala.py`, ~25 s, só leitura)

- Folga: muda a leitura de 9 dos 17 sucessos reais da campanha.
- 2+ ranks "rola mesmo assim" (Naruto) reprova: 10–30% de "raspando" contra ameaça
  fraca (SM erro 29). Adaptado: a distância escolhe (2 = com sobra, 3+ = escala).
- Faixa de atributo: 3 de 10 testes reais do Klein seriam feito casual (convencer
  Mirabel, ler o solar com os Seis Olhos, fazer o valete falar).
- Treino: a CD subindo cria teto artificial; 10/216 combinações passam; escolhida
  CD 10 fixa + limiar 50·(n+1)².
- Deslocamento: 30× reprova, 50× passa.
- PV: Gerhardt (Santo, PV 10) cai com 1,6 feitiços de quem está 2 ranks abaixo; com
  piso, 18 golpes de baixo e 5 trocas entre iguais.
- Sobrecarga: o teto +1 não chega ao "sol em miniatura" do SM §16; a dobra passa do
  ponto (deus); a ordem de grandeza bate (santo; com Física Aplicada, rei).

## 6. Armadilhas deste ambiente

- A sessão no worktree recusa comando git "complexo" (redireção para `$TMP`,
  encadeamentos): rode comandos simples e separados, e use arquivos `.tmp-*` no próprio
  worktree (estão no `.gitignore`) para trocar código novo e antigo no teste.
- `test_skills_follow_the_open_standard` falha **só no worktree** (sem o link
  `.claude/skills`); no main passa.
- Rodar `engine check` na `klein_caelwyn` do worktree grava no `dice/log.jsonl` dela:
  desfazer com `git restore campaigns/klein_caelwyn/dice/log.jsonl`.
- Heredoc transforma `\\n` em `\n` real: texto com barra invertida vai pelo Edit.
- `json.dump` reformata o arquivo de regra inteiro: insira blocos como texto.

## 7. Referências lidas

- Sistema Mestre: §4, 4-B, 5-A, 6, 7, 12–20, 34–36, 39, XI-1, XI-4, XI-5, XI-5-A,
  XI-7. **Não lidas:** §30 (governo), §37 (viagem).
- Naruto RPG do autor (`C:\Users\Daniel\OneDrive\Documentos\NARUTO RPG`):
  `rules/TESTES.md` §9, 32, 32-4 a 32-6; `rules/PROGRESSAO.md` §34; cabeçalho do
  `engine/organizacao.py`; `REFERENCIAS.md` §2 e 4-B. **Não lidos:**
  `dev/DERIVACOES.md`, `dm/RECOMPENSA.md`.
