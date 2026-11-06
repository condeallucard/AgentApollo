# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–28) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 29 — as brechas da leva 93: quem ouve o coro, o 🎵 no meio da linha, o ponteiro morto (2026-11-06)

> **Liberado pelo autor** (06/11, "se faltou algo que seria bom como essas brechas coloque no recado para ele fazer").
> A leva 93 (`07887e8a`) foi conferida e cumpre o nº 28. Este recado fecha quatro brechas.
> **O patch abaixo já foi testado pelo Designer** numa worktree do `cbcbf47e`: os dois testes novos reprovam no engine de
> hoje e passam com o patch, e `test_narration` e `test_lookup` passam inteiros (54 testes). A suíte inteira, o Dev roda. Aplique **exatamente** o que está escrito, na ordem. Onde o recado
> não diz "o Dev decide", não há escolha a fazer.
> (O Grimório e a Pernida, guardados para o "nº 29", passam a ser o nº 30, se o autor o liberar.)

### Por quê (curto)

1. **Coro.** `origins.json#origins.heritage.sound.rule` põe "sino ou coro" no som **da área**. `narration.json#soundtrack`
   e o caderno do Kirchenlied (correção aprovada pelo autor) dizem que coro e badaladas são a trilha que só o
   Reencarnado ouve. Quem lê só a primeira regra faz a Hilda ouvir o coro.
2. **🎵.** O aviso só pega o 🎵 no começo da linha. Nos 390 turnos das duas mesas, o 🎵 aparece 3 vezes, todas como
   trilha; o 🎶 nunca aparece. Não há uso legítimo do emoji na prosa.
3. **Ponteiro morto.** O `validate` já tem o `POINTER_BROKEN`, mas só lê `gm/*.md`, sem as subpastas. O caderno
   `gm/research/kirchenlied_healing.md` aponta para a chave que a leva 93 apagou, e ninguém viu. Medido com
   `lookup.broken_pointers`: das 6 notas em subpastas de `gm/` da dante, só essa tem ponteiro morto. A klein não tem
   subpastas.
4. **OOC.** O OOC do nº 28 não chegou à dante: o `## Trilha` ainda manda "Linha 🎵", e o caderno ainda aponta para a chave
   apagada.

### Passo 1 — regra: `universes/mushoku_tensei/rules/origins.json`

Cinco trocas de texto, cada uma aparece **uma vez** no arquivo. Não mude mais nada no JSON.

| # | Texto atual (exato) | Texto novo (exato) |
|---|---|---|
| a | `(estalo, zumbido, nota, cristal; sino ou coro só no poder grande) é ouvido` | `(estalo, zumbido, nota, tilintar, cristal) é ouvido` |
| b | `Para a trilha privada, ver narration.json#soundtrack.` | `Coro e badaladas são a trilha privada (narration.json#soundtrack).` |
| c | `(um estalo, um zumbido, uma nota, um coro)` | `(um estalo, um zumbido, uma nota, um tilintar)` |
| d | `o maior e o mais sagrado ficam para o poder grande` | `o maior fica para o poder grande` |
| e | `corte mudo e sino só no poder grande (#sound.variety)` | `corte mudo só no poder grande (#sound.variety)` |

As trocas a, b e c ficam em `origins.heritage.sound.rule` e `sound.variety`; a troca e fica em
`origins.heritage.signature.som`. Saldo de texto: −40 caracteres. Confira depois com
`grep -n "sino ou coro\|um coro\|e sino só" universes/mushoku_tensei/rules/origins.json`: o resultado tem de ser vazio.

### Passo 2 — engine: `engine/narration.py` (função `soundtrack_line_warning`)

```diff
 def soundtrack_line_warning(text: str) -> str | None:
-    if re.search(r"^[^\S\n]*`?🎵", text, re.M):
+    if re.search("[🎵🎶]", text):  # nenhum uso legítimo do emoji na prosa (3 em 390 turnos, todos trilha)
         return "leve o som para a prosa, junto da ação (rules/narration.json#soundtrack)"
```

Não renomeie a função, não mude a mensagem e não transforme o aviso em erro.

### Passo 3 — engine: `engine/validate.py` (função `_validate_pointers`)

```diff
-    for p in [c.path("memory/narration_dna.md"), *sorted(c.path("gm").glob("*.md")), c.path("gm") / "index.json"]:
+    for p in [c.path("memory/narration_dna.md"), *sorted(c.path("gm").rglob("*.md")), c.path("gm") / "index.json"]:
```

### Passo 4 — testes

`tests/test_narration.py`, dentro de `test_soundtrack_line_warns_without_blocking_the_turn`, na lista de casos, entre o
caso do 🎵 e o da badalada:

```diff
             ("  🎵 Cordas graves e percussão: o ferro acorda.", 1),
+            ("O ferro acorda 🎵 cordas graves.", 1),
             ("O ferro estala sob a lâmina. A primeira badalada acompanha o talho que se fecha.", 0),
```

`tests/test_lookup.py`, na classe `TablePointerTest`, logo antes de `def test_table_material_is_pointed_when_the_subject_comes_up`:

```python
    def test_broken_pointer_in_a_gm_subfolder_warns(self):
        """Recado nº 29: o caderno da dante em gm/research/ apontava a chave que a leva 93 apagou, e o validate só lia gm/*.md."""
        notes = self.root / "campaigns/demo_roa/gm/research"
        notes.mkdir(parents=True, exist_ok=True)
        (notes / "cura.md").write_text("# Cura\n\nSeguir `universes/mushoku_tensei/rules/combat.json#round_narration.soundtrack`.\n",
                                       encoding="utf-8")
        bad = self.warnings()
        self.assertEqual(len(bad), 1, bad)
        self.assertEqual(bad[0]["where"], "gm/research/cura.md:3")
```

Prova de que reprova e passa (rode as duas, nesta ordem, a partir de `tests/`):

```bash
git stash push -- ../engine && python3 -m unittest test_narration.NarrationAuditTest.test_soundtrack_line_warns_without_blocking_the_turn test_lookup.TablePointerTest.test_broken_pointer_in_a_gm_subfolder_warns; git stash pop
```

O primeiro comando tem de dar `FAILED (failures=2)`. Depois, com o engine de volta, rode a suíte inteira:

```bash
python3 -m unittest discover -q
```

Ela tem de dar `OK`. O número de testes sobe em 1, porque o caso novo do 🎵 é um subTest.

### Passo 5 — OOC na dante (duas trocas e nada mais)

**Atenção: a mesa está em jogo.** O estado da dante está fora do git (S0004, T000152–T000162, e o `narration_dna.md` já
modificado pelo Mestre). Edite **só** os dois trechos abaixo e **não** faça `git add` de nada em `campaigns/`. Quem
commita esses arquivos é o `/salvar` da mesa.

a) `campaigns/dante_silbern/memory/narration_dna.md`: troque o parágrafo inteiro sob `## Trilha` por este. O título fica.

```text
Bleach, Thousand-Year Blood War, de Shiro Sagisu: orquestra e coro (London Studio Orchestra, Abbey Road; https://vgmdb.net/album/130777). A fonte serve só ao momento sagrado e grande (Kirchenlied, Vollständig, Auswählen; sinos de igreja nos episódios 369, 382, 385 e 391): coro e badaladas dentro da prosa, presos ao que acontece, que só Dante ouve, como no Kirchenlied do T000132. Nunca em toda flecha. Luta e cena comum: só o som da cena, na prosa, pela paleta Quincy (estalo, zumbido, tilintar, cristal). Sem linha de trilha (`rules/narration.json#soundtrack`).
```

b) `campaigns/dante_silbern/gm/research/kirchenlied_healing.md`, linha 15: troque só o ponteiro.
`universes/mushoku_tensei/rules/combat.json#round_narration.soundtrack` → `universes/mushoku_tensei/rules/narration.json#soundtrack`.
O resto da linha fica igual.

Confira depois:

```bash
python3 -m engine validate dante_silbern --json
```

A saída tem de ter zero avisos `POINTER_BROKEN`. Antes do passo 5 e com o passo 3 aplicado, tem de haver um, o do
`kirchenlied_healing.md:15`.

### Passo 6 — registro e commit

- `dev/achados_feitos.md`, no topo da lista: uma linha `2026-11-06 · **leva 94, recado nº 29** · …` com os quatro itens,
  os dois testes que reprovaram e passaram, o número da suíte e "OOC aplicado na dante sem commit do estado da mesa".
- `dev/session-handoff.md` §0 e `dev/RETOMAR.md`: "Designer confere a leva 94".
- Commit **só** de `engine/`, `tests/`, `universes/` e `dev/`: `git add engine tests universes dev`, nunca `git add -A`.
  Mensagem: `Dev leva 94: coro só na trilha, 🎵 em qualquer ponto, ponteiro em subpasta de gm/ (recado nº 29)`. Depois, push.
- Sem simulação nova: a leva 93 já mostra o comportamento certo (`dev/playtest/leva93/transcript.md`, K0920 só do Dante).

### Não faça

- Não edite turnos aplicados, nem os três 🎵 antigos (T000127, T000128, T000161).
- Não toque a `campaigns/klein_caelwyn` (sem 🎵, sem `## Trilha`, sem subpasta em `gm/`).
- Não mexa no `FEAT_UNMARKED` nem na posição da linha ✨. São observações do Designer, fora deste recado.
- Não crie chave nova nem mude `narration.json#soundtrack`: ele já diz o certo.

### Como o Designer confere

O diff (cinco trocas no `origins.json`, uma linha em cada arquivo do engine, os dois testes), a suíte, o `validate` da
dante sem `POINTER_BROKEN` e o `git show --stat` do commit sem nenhum arquivo de `campaigns/`.
