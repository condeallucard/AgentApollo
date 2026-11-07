# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–32) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 33 — o retrato que a IA de imagem desenha e o humano lê (2026-11-07)

> **Decidido pelo autor** (07/11): "Sim, escreva", sobre os 7 itens combinados no `design/MEMORIA.md`.
> **Condição do autor:** "tem que sair bom e legível para humano no turno; não adianta virar mecânico, como a trilha
> ('cordas e metálicos')".
>
> **Liberado pelo autor** (07/11: "Pode liberar, talvez o Dev dê uma crítica, vocês podem conversar"), com as duas
> mudanças do Designer (a silhueta no slot `corpo`; a recusa no `create` do NPC novo). Enviado ao DEV.
> **Crítica é bem-vinda:** o DEV vê o engine; se algo aqui custar mais do que vale, ou houver jeito mais barato, diga antes
> de aplicar, e o Designer responde com medida.
> Aplique o que está escrito, na ordem. Onde o recado diz "o Dev decide", o como é seu. No resto, não há escolha a fazer.

### Acordo com o DEV (07/11, depois da crítica dele; vence o texto abaixo onde divergir)

O DEV aceitou os Passos 1b, 1c, 3, 4 e 6 e a recusa no `create`. Medida dele: dante 25 adultos, 0 com outfit, 16 com roupa
misturada; klein 37, 0, 30. A migração fecha em uns 15 turnos de cena por mesa, e o outfit cai no mesmo turno que grava as
marcas. O Designer aceitou as três propostas dele:

- **A. `profile.apparent_age`** (número), só para raça com `lifespan_years` diferente de 80 ou nulo: 6 de 62 fichas. Sem
  ele, essa raça avisa junto do `OUTFIT_MISSING`. Para humano, a idade já sai na linha do NPC ("Frida (npc_frida, 26
  anos)"), e o slot `idade` aponta para essa linha, e não para uma conta pelo lifespan: a conta linear contradiz a ficha
  da Ithriel ("corpo de uns vinte e cinco anos humanos", 120 anos de vida). O exemplo do Passo 5 passa a ser a Ithriel.
- **B. A linha do NPC imprime "veste: <outfit>" e a idade aparente** (o ponto de uso: o Mestre lê sem abrir a ficha).
  **Ajuste do Designer:** a linha sai na entrada em cena **e** no `turn new` em que `scene.location` muda, porque os
  companheiros não "entram". Do T000176 (palácio) ao T000181 (labirinto) ninguém entrou. Custo medido: 13 trocas de local
  em 58 turnos, uns 70 bytes por turno em média. O gatilho "o outfit mudou desde a última linha" fica a critério do DEV.
- **C.** O `portrait` ganha "a roupa vem só do outfit; o appearance e o build não vestem".
- A recusa do outfit sai no mesmo `turn add` da de marcas. O `validate` avisa a cada execução enquanto a pessoa está em
  cena, como o `PORTRAIT_MARKS`.
- **Achado de passagem, para o DEV medir:** no T000181 a Frida é narrada no lugar, mas o `scene.present` não a tem.

### Por quê (medido)

**A. O teste do jogador com o retrato da Frida da leva 98.** O critério de aceite do nº 31 era este: uma IA de imagem
recria a pessoa pela descrição (`dev/playtest/leva98/`, "O retrato da Frida").

- **Acertou:** o cabelo, as orelhas, a pele, as sobrancelhas, as sardas, o peito repuxando a camisa, o casaco aberto e as
  facas.
- **Errou três coisas, e as três são buracos do `portrait`:**
  1. **A idade.** Saiu com uns 45 anos. A descrição não a diz, e o `portrait.slots` não a pede. A ficha tem
     `birth: 423, outono, 8`, e no dia 21 da primavera de K450 ela tem 26.
  2. **O tipo de corpo.** Saiu pesada, em vez de musculosa e seca. "Coxas de estrada" é metáfora, e nenhuma frase diz
     músculo, gordura ou a cintura contra os ombros e os quadris.
  3. **A roupa.** A IA inventou o casaco longo e as botas: a descrição não diz o comprimento nem o calçado.
- A orelha assimétrica e as sardas carimbadas são falha da ferramenta, e não do texto.

**B. O teste de controle no ChatGPT (07/11).** O autor passou duas versões ajustadas, com 26 anos, a silhueta e a roupa
inteira:

- um prompt em lista, em inglês;
- a prosa natural.

As duas acertaram a idade (25 a 30), a silhueta seca, a jaqueta curta, as facas e as botas. A silhueta saiu até forte
demais, de academia; daí a nota "forte de trabalho". A prosa natural deu ainda a cena da escada. **Conclusão:** a prosa
legível passa no teste quando diz os três pedaços. A lista não é necessária na prosa.

**C. A condição do autor, e a autocrítica do Designer.** A Frida ajustada que o Designer mandou ao autor tinha a segunda
metade em catálogo: "A pele é… O rosto é… As orelhas…". É o mesmo defeito da linha 🎵 (nº 28): a regra vira rótulo e a
prosa morre. **Por isso o recado separa duas coisas:**

- a lista completa é da ficha e do prompt;
- a prosa mostra pelo olhar do PC, um ou dois traços por frase, presos ao gesto.

**D. A roupa não tem campo próprio.**

- Na dante, de 34 fichas de personagem sem esboço nem monstro, **22 têm a roupa misturada** no `appearance` ou no
  `build`, e **0** têm `profile.outfit`.
- **O caso que prova:** a Frida veste o branco dos Quincy desde o T000176 ("O branco dos Quincy ajustado no corpo dela";
  T000181: "a túnica branca esticada no peito"). A ficha ainda diz "casaco de couro curtido pela chuva", no
  `appearance`, e "casaco aberto", no `build`.
- A roupa muda; o corpo, não. Misturadas no mesmo campo, a roupa velha volta pela ficha na próxima aparição.

**E. A regra existe? Por que não funcionou?**

- **A idade:** a regra não existe, e nenhum slot a pede. Quando a prosa a diz, é por conta do Mestre (o rei de 68 anos,
  no T000176). A Frida nunca teve idade narrada.
- **A silhueta:** o slot `corpo` diz "profile.build, com o grau escrito em forma". O grau (o tamanho do peito) virou
  forma; a compleição não. Nada pede músculo, gordura ou cintura.
- **A roupa:** o `reappearance` diz "roupa do dia", mas não há onde gravá-la.

### Passo 1 — `rules/narration.json#portrait`

**a) `slots`:** dois slots novos e um trocado. Os outros ficam iguais.

Novo slot, antes de `pele`:

```json
"idade": "a aparente, em número ou faixa ('uns 26', 'beirando os 40'), pelo birth e pelo lifespan_years da raça (rules/races.json: quem vive mais envelhece devagar depois de adulto)",
```

O slot `corpo` atual:

```json
"corpo": "profile.build, com o grau escrito em forma",
```

O novo:

```json
"corpo": "profile.build: a silhueta (músculo e gordura; a cintura contra os ombros e os quadris; 'forte de trabalho' não é 'de academia') e o grau escrito em forma; metáfora só ao lado da forma, nunca no lugar dela",
```

Novo slot, depois de `corpo`:

```json
"roupa": "profile.outfit: o que veste agora (peças, material, cor, comprimento e calçado); muda no turno em que a roupa muda",
```

**Nota do Designer:** o combinado dizia um slot `silhueta` separado. A silhueta entrou no `corpo` porque o
`profile.build` já é o campo do corpo. Um slot a mais faria o Mestre escrever o corpo em dois lugares.

**b) Chave nova `prose`**, depois de `reappearance`:

```json
"prose": "a lista é da ficha e do prompt, nunca da prosa: a prosa mostra pelo olhar do PC, um ou dois traços por frase, presos ao gesto ou ao que a pessoa faz (o casaco que não fecha porque ela respira, a sarda que ela coça); o corpo inteiro só quando a cena para nele; nunca em sequência de catálogo ('A pele é… O rosto é… As orelhas…')",
```

**c) `test`.** O atual:

```json
"test": "um ilustrador desenha a pessoa só com a ficha e não a confunde com outra da mesma raça",
```

O novo:

```json
"test": "o parágrafo do turno, colado como está numa IA de imagem, gera a pessoa (idade, silhueta, roupa e marcas certas) e não a confunde com outra da mesma raça; e um humano o lê como cena, não como ficha",
```

**d) `source`:** acrescente, ao fim, "; recado nº 33 (o teste da IA de imagem com a Frida da leva 98: errou a idade, o tipo
de corpo e a roupa; a condição do autor: legível para humano no turno)".

### Passo 2 — `profile.outfit` (engine e `docs/state_format.md`)

1. **`docs/state_format.md`**, na ficha de personagem, ao lado do `profile.build` e do `profile.marks`:
   `profile.outfit` (string): o que a pessoa veste agora, com as peças, o material, a cor, o comprimento e o calçado. O
   Mestre grava a troca no turno em que a roupa muda. O `appearance` e o `build` ficam só com o corpo.
2. **NPC novo** (o `create` de ficha dentro do `portrait.applies_to`): sem `outfit`, o `turn add` recusa, com o código
   `OUTFIT_MISSING`, como o `PORTRAIT_MARKS` recusa sem marcas.
3. **Ficha antiga** sem `outfit`, quando entra em cena ou na prosa: aviso `OUTFIT_MISSING` no `apply` e no `validate`,
   uma vez, com o mesmo filtro e o mesmo momento do `PORTRAIT_MARKS`. Texto do aviso:
   `"<quem> aparece sem profile.outfit: grave o que veste agora (peças, material, cor, comprimento, calçado) e tire a roupa do appearance e do build (rules/narration.json#portrait)"`.
4. **Medir antes de fechar** e registrar no achado:
   - quantos `OUTFIT_MISSING` o `validate` dá hoje na dante e na klein;
   - quantos turnos a migração levaria, pela frequência de aparição.

   A migração é gradual, pelo aviso. **Não migre** as fichas da dante nem as da klein no commit do engine.

**Por que recusa no NPC novo, e não só aviso** (mudança do Designer sobre o combinado, que dizia "aviso como o
`BUILD_MISSING`"): o aviso de pé não garante nada no ponto de uso. O NPC que nasce sem roupa gravada vai à prosa com a roupa
inventada a cada aparição. A recusa no `create` custa uma linha, e é o que o `PORTRAIT_MARKS` já faz. Se o autor preferir
só o aviso, este item cai, e o 3 vale para todos.

### Passo 3 — troca na `policies/narration.md` §5 (Ofício da descrição)

Saldo: **0 byte** (179 → 179). O arquivo está em 14.805 de 15.000.

**Atual:**

```
cor, forma, tamanho e textura que
  se veem; o grau vira forma (peso, roupa que cede, como se move), nunca
  "extremamente grande"; na reaparição, o que mudou, não a ficha de novo.
```

**Novo:**

```
cor, forma, tamanho e textura que
  se veem, um ou dois por frase, presos ao gesto e nunca em lista; o grau
  vira forma, e a metáfora só ao lado dela; na reaparição, o que mudou.
```

**O que sai** já está no JSON, que o Mestre lê pelo ponteiro da mesma frase (`rules/narration.json#portrait`):

- o "(peso, roupa que cede, como se move)" está no `grade_to_form`;
- o "nunca 'extremamente grande'" está no `grade_to_form` ("todo grau (grande, enorme, extremamente)… se escrevem em
  forma");
- o "não a ficha de novo" está no `reappearance`.

Nenhum teste lê esse texto (busca feita em `tests/`, `engine/`, `gm/`, `agents/` e `.agents/`).

### Passo 4 — testes

No `tests/test_narration.py`, ao lado do `test_adult_npc_is_born_drawable_with_two_marks`:

1. `create` de NPC adulto sem `outfit` recusa (`OUTFIT_MISSING`); com `outfit`, passa. A criança, o esboço e o monstro
   ficam fora.
2. Ficha antiga sem `outfit` em cena avisa uma vez, no `apply` e no `validate`; depois do `set profile.outfit`, o aviso
   some.
3. O `portrait.slots` tem `idade` e `roupa`, e o `portrait.prose` existe (o teste de chave que o Dev já usa para o
   `portrait`).

Os novos reprovam antes da mudança e passam depois. Depois, a suíte inteira tem de dar `OK`. Registre o número de testes.

### Passo 5 — simulação jogada

Numa cópia da dante, jogue e mostre o transcript:

1. **A Frida de branco reaparece** com a ficha antiga:
   - o `OUTFIT_MISSING` avisa;
   - no mesmo turno, a ficha ganha o `outfit` (o branco dos Quincy) e as duas marcas;
   - o casaco sai do `appearance` e do `build`;
   - o `build` ganha a silhueta.
2. **O parágrafo dela narrado pela regra:**
   - a idade, a silhueta, a roupa e uma marca, presos ao que ela faz na cena;
   - um ou dois traços por frase;
   - nenhuma frase "A pele é…".
3. **Um NPC novo de outra raça e de outra idade** (um anão de uns 50, ou uma elfa de 120 anos que aparenta 20) nasce
   pelo `create` com `outfit`, e a prosa o apresenta pela mesma regra.

O Dev escolhe o tom da pele, o rosto e o que a Frida faz na cena, como na leva 98. O transcript mostra o parágrafo
**sozinho**, num bloco, para o autor colar na IA de imagem: é o critério de aceite.

### Passo 6 — OOC para a dante (em `dev/ooc-pendente.md`, para o autor colar)

```
OOC: o retrato mudou (leva <n>, recado nº 33 do Designer): idade, silhueta e roupa.
1. Ficha nova de NPC adulto nasce com profile.outfit (o que veste agora: peças, material, cor, comprimento, calçado);
   sem ele, o turn add recusa (OUTFIT_MISSING). Ficha antiga avisa na próxima aparição: grave o outfit no mesmo turno e
   tire a roupa do appearance e do build.
2. A Frida veste o branco dos Quincy desde o T000176. Na próxima aparição dela, grave no outfit a túnica branca dos
   Quincy, ajustada, com o cinto fechado logo abaixo do peito e as duas facas curtas. A calça e o calçado, o Mestre
   decide pela cena e grava. Tire o casaco de couro do appearance e do build. O sobretudo só entra se o jogador ou a
   cena o disserem.
3. Na prosa, a idade (a Frida tem 26 pelo birth), a silhueta (músculo e gordura, a cintura contra os ombros e os
   quadris) e a roupa entram presos ao gesto, um ou dois traços por frase; nunca "A pele é… O rosto é…".
```

Junte este OOC ao item 4 do OOC das levas 97–98 (o retrato da Frida, da Hilda e dos outros): é uma aparição só para
gravar as marcas, o `outfit` e a silhueta.

### O que não fazer

- Não criar detector de palavra ("extremamente", "coxas de") nem aviso de catálogo por regex. O nº 31 recusou o detector
  por palavra, e um "A pele é…" pode ser legítimo uma vez.
- Não migrar as fichas das mesas no commit do engine.
- Não pôr a lista dos slots na prosa: a prosa é do `portrait.prose`.
- Não cortar o `appearance`: ele fica com o corpo e o rosto, e só a roupa sai dele.

### Passo 7 — fechar

Ao commitar a leva, registre no `dev/achados_feitos.md` "o retrato com idade, silhueta e roupa (`profile.outfit`), recado
nº 33 do Designer", com o commit, os números do Passo 2.4 e as divergências. Commit sem `campaigns/`.
