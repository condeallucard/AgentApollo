# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–35) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 36 — o corpo sob a roupa: aréolas e mamilos na ficha, e a exposição parcial com flag (2026-11-08)

> **Origem:** o [Design] da dante/T000218 (OOC do jogador): "falta aréola e mamilo em um monte de descrição de NPC".
> O pedido dele: a blusa molhada entra na descrição com aréolas e mamilos visíveis.
>
> **Decidido pelo autor** (08/11, pop-up), as três recomendações do Designer:
> - aréolas e mamilos moram no `profile.body`, o corpo sob a roupa; o `build` fica com o corpo vestido;
> - a NPC adulta de um sexo do `profile.desire.attracted_to` do PC **nasce** com `body`; a ficha antiga avisa ao
>   entrar em cena;
> - a exposição parcial (pano molhado ou transparente, roupa rasgada, decote que escapa) ganha a flag `exposicao`.
>
> Crítica é bem-vinda antes de aplicar: meça e diga. Onde o recado diz "o Dev decide", o como é seu.

### Por quê (medido em 08/11, disco até o T000218)

- **O caso pontual já foi resolvido, mas no campo errado.** No T000218, o Mestre gravou as aréolas e os mamilos
  da Frida **antes** de narrar, e a cena saiu boa. Só que gravou no `profile.build`, que pela regra é o corpo
  vestido (`docs/state_format.md`; `portrait.slots.corpo`). Reaparição com o `build` copiado põe aréola em cena de
  rua.
- **Três regras, três campos.** O schema diz que o corpo sob a roupa é `profile.body`. A
  `policies/narration.md` §5 ("a ficha cresce") manda gravar "o corpo sob a roupa" em `profile.appearance`. O
  Mestre usou o `build`. E nenhum slot do `portrait` diz o que o corpo sob a roupa precisa ter. A
  `content.md` §1.1 pede "seios, aréolas e mamilos", mas nada leva o pedido até a ficha.
- **O corpo sob a roupa quase não existe.** Na dante, 18 das 19 adultas não têm `body`, e a única que tem (Hilda)
  está sem aréolas. Na klein, há 3 `body` (Bettina, Ithriel, Nayra), e os três estão incompletos: a Bettina não
  tem mamilo, e as outras duas não têm aréola. Os 4 `body` que existem nas duas mesas falham no slot novo.
- **O mais grave: a exposição parcial passa sem a trava de idade.** O T000218 tem `content_flags: []`. A trava
  `CONTENT_POLICY` (idade e corpo adultos) e o `BODY_UNDESCRIBED` só rodam com `romance`, `intimidade`, `sexual` ou
  `nudez` (`engine/apply_narrative.py:460`). A Frida é adulta, mas o engine não conferiu. A `nudez` não serve:
  o `BODY_SHOWN` cobra 50% das palavras do `body` inteiro, e a cena da blusa viraria um catálogo do corpo.
- **O detector da exposição sem flag** foi medido nos 431 turnos das duas mesas:
  - a lista estreita (`aréola`, `mamilo`, `seios nus`) acha 1 turno sem flag de corpo, o T000218, com 0 falso
    positivo;
  - a lista larga (`nu`, `nua`, `transparente`, `pelado`) acha 11, e 10 são falsos: pedra nua, ombro nu, espada nua,
    cortina transparente.
  - Entra só a estreita.

### O que muda

1. **O slot do corpo sob a roupa:**
   - (`rules/narration.json#portrait.slots`, troca J)
   - O `profile.body` ganha o que tem de dizer: pele, peito (seios ou peitoral; aréolas: tom, largura e forma;
     mamilos: tom e tamanho), ventre, pelos e as marcas que a roupa esconde, com o grau em forma.
   - Vale para os dois sexos: o peitoral também tem mamilo.
2. **`BODY_MISSING`** (o Dev decide o nome e onde):
   - **recusa** no `turn add` que cria uma NPC dentro do `portrait.applies_to` cujo `sex` esteja no
     `profile.desire.attracted_to` do PC, se ela vier sem `profile.body`; a recusa vem na mesma volta das marcas e do
     `outfit`;
   - **aviso** no apply e no validate para a ficha antiga desse filtro que entra em cena ou na prosa sem `body`, ou
     com `body` sem aréola ou sem mamilo (os radicais `aréol` e `mamil`); o Mestre completa no turno em que ela
     aparece (a ficha cresce, como as marcas).
   - PC sem `profile.desire` não cobra nada. É o caso da klein hoje, como no nº 35.
   - A medida diz: dante, 19 avisos possíveis (todas as adultas); klein, 0.
3. **A flag `exposicao`** (o corpo à mostra em parte):
   - entra no conjunto da trava de idade e corpo (`apply_narrative.py:460`);
   - `BODY_UNDESCRIBED` para quem fica exposto (a lista `exposed`, ou todos os envolvidos sem ela), como na `nudez`;
   - **não** cobra o `body_shown_min_share` (50%): cobra só o piso, ao menos 3 palavras do `body` de quem fica
     exposto na prosa. A cena mostra a parte que aparece, e essa parte sai da ficha.
4. **`EXPOSURE_UNFLAGGED`:**
   - a prosa com `aréola`, `mamilo` ou `seios nus` (a lista estreita, em `rules/`, que o Dev nomeia) sem nenhuma das
     flags `nudez`, `exposicao`, `sexual` ou `intimidade` recusa;
   - a recusa é o ponto de uso da trava de idade: sem a flag, o engine não confere quem está exposto;
   - o Dev decide em que passo a narrativa é conferida.
5. **O OOC da dante** (pelo fluxo do Dev; o Designer não escreve em campanha):
   - **Frida:** as aréolas e os mamilos saem do `build` e vão para um `body` novo. O `build` volta ao corpo
     vestido;
   - **Hilda:** o `body` ganha as aréolas;
   - **o resto das adultas:** o `BODY_MISSING` cobra cada uma quando ela aparecer;
   - **o T000218:** fica como está. A cena não muda, só a ficha.

### Texto pronto por troca (saldo ≤ 0 em cada uma)

**Troca N — `universes/mushoku_tensei/policies/narration.md` §5, "A ficha não limita, a ficha cresce"** (−9 bytes)

atual:
```
  quando a cena mostra o que a ficha não descreve (o corpo sob a roupa, uma
  cicatriz, o cabelo solto), o GM grava o detalhe em `profile.appearance`
  no mesmo turno e o narra concreto.
```
novo:
```
  o que a cena mostra e a ficha não descreve o GM grava no mesmo turno (o
  corpo sob a roupa em `profile.body`, a cicatriz e o cabelo solto em
  `appearance`) e narra concreto.
```
sai: o `profile.appearance` como lugar do corpo sob a roupa.

**Troca S1 — `docs/state_format.md`, o `profile.body`** (−3 bytes)

atual:
```
`profile.body` (o corpo sob a roupa,
  exigido por `nudez`)
```
novo:
```
`profile.body` (sob a roupa: peito,
  aréolas, mamilos)
```
sai: "exigido por `nudez`", que a troca S2 diz no lugar dela, junto com a `exposicao`. O Dev acrescenta o código
`BODY_MISSING` onde o texto do aviso o listar, se o teto deixar.

**Troca S2 — `docs/state_format.md`, as `content_flags`** (−3 bytes)

atual:
```
(`romance` · `intimidade` · `sexual` · `nudez`; `nudez` exige `profile.body` de
cada NPC que se despe no beat — `exposed`, ou todos os envolvidos sem a lista —,
`BODY_UNDESCRIBED`)
```
novo:
```
(`romance` · `intimidade` · `sexual` · `nudez` · `exposicao`, em parte; as duas
exigem `profile.body` de quem se expõe — `exposed`, ou todos sem a
lista —, `BODY_UNDESCRIBED`)
```

**Troca J — `universes/mushoku_tensei/rules/narration.json#portrait`** (−19 bytes, as três partes juntas)

- `source`, atual (554 bytes): o texto dos recados nº 31 e 33, com os parênteses de medida.
  novo:
  ```
  "recados nº 31 e 33 do Designer (2026-11-07: a palavra do gosto copiada da ficha; o teste da IA de imagem, que errou idade, silhueta e roupa; legível para humano no turno); nº 36 (2026-11-08: o corpo sob a roupa sem aréolas nem mamilos em 18 de 19 adultas da dante)"
  ```
  As medidas inteiras seguem no `dev/achados_feitos.md` (leva 98 e leva do nº 33).
- `slots`, depois de `"corpo"`, acrescentar:
  ```
  "sob_a_roupa": "profile.body: pele, peito (seios ou peitoral; aréolas: tom, largura, forma; mamilos: tom, tamanho), ventre, pelos e as marcas que a roupa esconde; o grau em forma",
  ```
- `rule`, atual: `… profile.apparent_age (aviso APPARENT_AGE_MISSING); a linha do NPC …`
  novo: `… profile.apparent_age (aviso APPARENT_AGE_MISSING); e profile.body na NPC de um sexo do profile.desire.attracted_to do PC (BODY_MISSING); a linha do NPC …`

### Como o Designer confere

- `test_*` do Dev, com o que reprova antes e passa depois: criar a NPC do gosto sem `body`; a blusa molhada sem
  flag (`EXPOSURE_UNFLAGGED`); a `exposicao` com uma NPC de 16 anos (`CONTENT_POLICY`); e a `exposicao` com 3
  palavras do `body`, que passa sem os 50%.
- O replay do T000218 com o código novo: precisa recusar sem a flag e passar com `exposicao` e o `body` da Frida.
- A simulação jogada numa cópia da dante: a Berta (sem `body`) entra em cena, e o aviso pede o `body`. Depois, a
  cena da chuva: a prosa mostra a parte exposta tirada da ficha, sem catálogo (`portrait.prose`).
- Nos próximos turnos da dante, medir quantas adultas ganham `body` com aréolas e mamilos, e se alguma reaparição
  vestida copia o `body`.
