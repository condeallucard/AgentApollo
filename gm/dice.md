# Dados

> "Você não rola, você invoca." O número que o modelo "escolhe" já sabe a
> cena que ele quer (narutorpg). Dado vem de fora do modelo, sempre.
> Fato do mundo que o estado não responde vai ao oráculo (`gm/oracle.md`).

## Fontes (em ordem)

1. **Engine** — `python3 -m engine check|roll|oracle`. RNG do sistema; log
   verificável em `dice/log.jsonl`; `--turn T…` anexa ao registro.
2. **Shell** — `tools/roll 1d20+3` (`source: "tools/roll"`, não
   verificável: o engine avisa).
3. **Pool** — sem shell: a linha `next` de `dice/cursor.json` em
   `dice/pool.txt` (`source: "pool#0042"`; `3d6` consome 3 linhas), e avance
   o cursor. O engine confere contra o pool.

Vale o resultado impresso pela ferramenta, como saiu: sem rolar de cabeça,
sem re-rolar porque não gostou, sem ajustar. Ferramenta fora do ar e sem pool → peça o número ao
jogador (`source: "player"`).

## Teste (check)

```bash
python3 -m engine check <c> --actor pc_rudi --attr CON --rank-of agua --dc mundo:C --turn T000012
python3 -m engine check <c> --actor pc_rudi --skill furtividade --dc vs:npc_maga,comum --turn T000012
python3 -m engine check <c> --actor pc_rudi --disputa contramagia --vs npc_maga --rank-of agua --turn T000012
```

### Quem resiste? (a forma não é escolha, ela se deriva)

Antes do dado, uma pergunta com uma resposta só, na ficção: **tem alguém do
outro lado?** (`rules/checks.json#forms`).

| Forma | Quando | CD |
|---|---|---|
| **Mundo** | ninguém resiste: decifrar, escalar, segurar a abóbada, fechadura, rio, pista sem autor | `--dc mundo:<rank>` (a tabela de ameaça pelo rank do **obstáculo**; `threat:` é o mesmo número) |
| **Pessoa** | alguém resiste sem fazer a mesma coisa: vigia, ouve a mentira, aguenta a ameaça, guarda o bolso | `--dc vs:<quem>`, a **passiva de quem resiste**: ficha `vs:<id>` (o engine calcula; perícia **social**: o CAR dele, ou o CON contra Enganação, + o ofício; rank de arte não conta); extra sem ficha `vs:<categoria>` (comum 9, profissional 13, elite_mortal 15, santo_mente_treinada 17, rei_entidade_menor 19); grupo `vs:a,b,comum`, a maior |
| **Disputa** | os dois fazem a mesma coisa, um contra o outro | `--disputa <caso> --vs <id>`, só os casos de `#contests` (aparar é `attack --apara`) |

- **A tabela de ameaça mede monstro, não quem olha:** perícia de pessoa
  (Furtividade, Intuição, Persuasão, Intimidação, Enganação) com `mundo:`
  ou número é recusada (`DC_WRONG_FORM`).
- **A categoria do extra se grava** na primeira aparição (esboço ou nota da
  cena) e não muda depois.

### Opções

- **Da ficha:** atributo e rank (`--rank-of` = disciplina ou `espada`);
  Touki e traços somam sozinhos.
- **`--skill`:** `rules/checks.json#skills` dá o atributo pelo verbo da ação
  (arrombar → Atletismo · FOR; ler a pessoa → Intuição · CON) e a arte que
  soma rank (`SKILL_ART`). A competência é o rank, o antecedente e, no
  social, o ofício dos dois lados. O nome da perícia é regra de mesa, nunca prosa.
- **`--domain`:** vantagem do antecedente, só do PC, num domínio de
  `config.background.domains` que cubra a perícia (`ANTECEDENT_DOMAIN`). O
  mapa se declara uma vez, com o jogador, num turno `meta.config`.
- **CD:** `mundo:<F..S>[:boss]` · `vs:<id|categoria>[,…]` ·
  `social:<categoria da tabela | divino>[:N]` · `ac:<id>` ·
  `passive:<id>:<ATR>` · `death` · `rule:<arquivo>#<caminho>`. Número solto
  sai "⚠️ À MÃO" e é recusado em perícia de pessoa.
- **Escala:** `--vs <id>` contra quem tem ficha; `--vs-rank <rank>` sem ficha
  (rastro, fechadura, tarefa); com `--rank-of`, `mundo:<rank>` já a aplica.
  2+ acima → sem dado; 1 acima → vantagem; abaixo → desvantagem. Contra o
  PC sempre rola (`#scale_vs_pc`). Só ver: `engine scale`.
- **`--abertura "<truque>"`:** quem não sabe defende sem o domínio,
  uma vez (`#opening`).
- **Vantagem:** `--adv`/`--dis` de situação (terreno, guia de monstros);
  técnica com Estilo por `--tecnica <nome>` (no `check` e no `attack`), só
  quando a condição vale na ficção. Vantagens não somam; com desvantagem,
  anulam. `--bonus N` para modificador situacional (sai marcado).
- **Régua 📏:** o check imprime a faixa do atributo efetivo; o `turn new` e o
  `recap`, a régua inteira do PC: o piso do Mestre; o teto do jogador vale (TM-20).

**Mostre ao jogador as duas linhas:**
```
🎲 CON 1d20+6 = [14]+6 = 20 vs CD 15 → SUCESSO (margem +5)
⚙️ CON 15 → mod +2 (ficha pc_rudi) · rank agua=avancado → +4 · CD 15 = ameaça C padrão (rules/checks.json#threat_dc)
```

## Graus de sucesso (`rules/checks.json#degrees`)

≥ 0 → **sucesso** · < 0 → **falha**; 20 natural sobe um grau (é o único
caminho do **crítico**: padrão d20), 1 natural desce um (é o único caminho
da **falha crítica**). Margem 10+ sem o 20 é sucesso "com sobra", e −10
sem o 1 é falha comum.

**A folga mede a escala** (`rules/checks.json#margin_bands`): o sucesso
rolado sai com a linha 📐 — 0–1 **raspando** (o mínimo, e aparece: custou
fôlego, posição ou tempo) · 2–9 **limpo** · 10–19 **com sobra** (UMA coisa a
mais, que a ficção escolhe) · 20+ **escala** (muda a categoria). Narre a
faixa, nem mais nem menos; a folga entrega mais do que a ficha já faz, nunca
efeito novo. Vale no `check` e no `attack` (no golpe, também no dano:
`combat.json#critical.by_band`).

**Sem dado por rank, a distância escolhe o tamanho:** 2 ranks acima =
**com sobra**, 3+ = **escala**, nunca limpo ou raspando. Atributo 2+ faixas
acima da tarefa (`attributes.json#task_bands`) é **feito casual**, na
mesma régua: 2 faixas = com sobra, 3+ = escala, no tamanho de quem age, pelas
imagens ✨ de `stats.casual_feats` (da perícia testada), também no social
sem pedido. Grave-o com `turn add feito r<n> "<o ato>"` e ponha a frase na
narração (`CASUAL_FEAT_MISSING`, `CASUAL_FEAT_UNNARRATED`; SM §6). CD à mão com atributo 18+:
`DC_HAND_CASUAL`.

## Quando NÃO rolar

- Não há resistência real nem custo relevante: sucesso limpo.
- Escala (2+ ranks acima, pela **arte que age** contra o rank da tarefa;
  ou 2+ faixas: feito casual). Quest de guilda: `guild_rank_to_rank`, a arte em
  `resolved_by` (`QUEST_SCALE`).
- "A cena é importante" não é motivo para rolar nem para subir a CD.
- **Teste social do PC** (CD `social:`) só se o jogador escolheu a etiqueta
  no menu ou se alguém resiste de fato (`--vs`); fora disso o `check`
  recusa (`CHECK_UNASKED`) e a régua 📏 decide o impacto. Com etiqueta, a
  perícia é a dela (`SKILL_NOT_CHOSEN`); sem, segue o verbo da intenção do
  jogador, nunca o que a contraria (pedido respeitoso não é Intimidação).
  O tom (grosseiro, gentil) não mexe na CD nem dá vantagem: vai para a
  reação do NPC (atitude, vínculo, o "não" dele, que dispensa o dado).
- **Falha é menos efeito, não o oposto** (`#degrees.failure_meaning`; o
  `check` imprime ↪️): a intenção não se cumpre ou se cumpre menos. O
  contrário do que ele quis só vem de falha crítica, e só se esse risco foi
  dito antes de rolar.
