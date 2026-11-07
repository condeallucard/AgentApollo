# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–30) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 31 — o marco de arco e o retrato que se desenha (2026-11-07)

> **Decidido pelo autor** (07/11: "O Recomendado sem Herança"; e, sobre o retrato, "Sim, assim fica bom. E tem que narrar
> como está. Peso, roupa cedendo por causa do peito, como se move"). **Liberado pelo autor** (07/11, "Liberado, envie") e enviado ao DEV.
> Responde aos dois [Design] da dante de 07/11 (T000178, o Vale; T000176, a descrição de corpo).
> Aplique o que está escrito, na ordem. Onde o recado diz "o Dev decide", o como é seu. No resto, não há escolha a fazer.
> (O Grimório e a Pernida, guardados para o "nº 31", passam a ser o nº 32, se o autor o liberar.)

### Por quê (medido)

**A. O marco de arco tem efeito, mas ninguém diz o que ele é.**

1. "Marco de arco" aparece em três lugares, sempre com efeito:
   - `rules/origins.json#patron.asked_blessings.large_paths`: "no marco de arco e em sonho, ele oferece melhora de poder";
   - `gm/patron.md`;
   - `.agents/skills/rpg-patron/SKILL.md`, passo 3.

   Nenhum arquivo define o termo. `progression.json#milestones` só tem degraus de poder (de menor a supremo). A oferta do
   patrono, então, não tem como disparar: o Mestre não sabe quando vale.
2. Na dante, o tratado que cede o Vale do Freixo à casa Silbern (E000357, T000178) já é `feat: true`, `feat_rank: A`,
   com importância 9. O eco e a recompensa devida já correm por ele. Dois pontos faltam:
   - a crônica põe todo evento de importância 6 ou mais (`apply_memory.py`); no dia 21 são 12 linhas, e a fundação do
     Lichtreich fica no meio delas, igual às outras;
   - o patrono, de graça livre (`npc_aden`), não tem gatilho para oferecer nada nesse marco.
3. **Decisão do autor:** o marco de arco **não é degrau de poder**. Não libera estágio da Herança nem trava de traço. O
   engine lê os degraus por `[k for k, v in milestones.items() if isinstance(v, list)]` (`apply_sheet.py`,
   `sm_rules.py`, `validate.py`). Por isso a definição fica numa chave própria, fora de `milestones`: ela não pode
   virar degrau sem querer.

**B. O retrato copia o rótulo do gosto, e a ficha é rasa.**

1. A dante escreve "extremamente grande(s)" **9 vezes em 7 turnos**: T000090, T000140, T000141, T000143, T000144, T000171,
   T000176. É a palavra literal do gosto do jogador (`pc_dante.profile.desire.taste`: "seios extremamente grandes").
2. A cadeia que leva à cópia é esta:
   - `social.json#pc_desire.line` diz "a ficha tem o gosto do jogador, no grau da faixa: o build e a prosa o descrevem";
   - o Mestre escreve o **rótulo do grau** no `profile.build` (Frida, Irma, Talia: "seios extremamente grandes");
   - a prosa copia o build. A Frida do T000090 e a do T000171 são quase a mesma frase.
3. A ficha não pede o que faz uma pessoa desenhável. São 15 fichas de mulher adulta na dante:
   - só 5 dizem o tom da pele;
   - **só a Hilda** tem pele, rosto, sobrancelha, boca e duas marcas só dela (sardas no dorso do nariz, pinta junto à
     boca, anel escuro na íris);
   - a Frida, companheira fixa, não tem tom de pele, forma do rosto nem marca nenhuma.

   O teste do jogador: dar a descrição a uma IA de imagem, que não consegue recriar a pessoa.
4. A regra existe: `narration.md` §5 pede "cor, forma, tamanho e textura", e `content.md` §2 pede "precisão real". O que
   falha é o caminho. O formato da ficha não pede os pedaços, e a regra do desejo empurra o rótulo.
5. **Recusado no próprio recado:**
   - um aviso de "prosa que copia o build": na dante, só 7 reaparições copiaram 6 ou mais palavras da ficha em 145 turnos
     narrados. O mal maior é o rótulo e a ficha rasa;
   - um detector por palavra dos itens do retrato: o da rotina errava cerca de 4 em 5 (`progression.json#training_clock.routine`).

   O que funciona é um campo que se conta: `profile.marks`.

### Passo 1 — regra: `universes/mushoku_tensei/rules/progression.json`

Uma chave nova no nível de cima, logo depois de `milestones`. Não mude `milestones`.

```json
"arc_milestone": {"source": "projeto (decisão do autor, 2026-11-07; recado nº 31 do Designer): dante T000178, o tratado que cede o Vale do Freixo à casa Silbern; 'marco de arco' estava em origins.json#patron.asked_blessings.large_paths e gm/patron.md sem definição",
  "kinds": {"fundacao": "casa, reino ou território soberano do PC ou da casa dele passa a existir",
            "coroacao": "o PC ou a casa dele assume trono ou título soberano",
            "tratado": "acordo selado entre poderes do mapa político que muda fronteira, soberania ou aliança",
            "queda": "um poder do mapa político cai, é absorvido ou some pela ação do PC ou da casa dele",
            "fio": "um fio central (threads.json) se fecha pela ação do PC ou da casa dele"},
  "min_importance": 8,
  "rule": "evento com arc_milestone: <kind>, feat: true e importância ≥ min_importance, com o PC ou a casa dele em actors (como o feito da casa, social.json#victory_echo.feat); um evento, um kind (o que mais pesa)",
  "effects": "1) a linha da crônica sai marcada '🏛️ Marco de arco (<kind>)'; 2) o eco e a recompensa devida correm pelo feat, como todo feito; 3) com patrono de graça livre, a oferta de poder do patrono (origins.json#patron.asked_blessings.large_paths) é a via da recompensa devida desse feito, e o recap o diz na linha 🎁",
  "not_power_tier": "não é degrau de poder: não vale em reason 'marco:<tier>:<feito>', não libera estágio da Herança nem trava de traço (decisão do autor, 2026-11-07)",
  "validation": "'matei 50 lobos' não é marco de arco; 'o Vale cedido em soberania por tratado selado com o rei' é"}
```

Em `rules/index.json`, na situação dos marcos de treino ("treino de semanas, …, marco pendente, …"), **não** mexa. Crie
uma situação nova:

```json
{"when": "marco de arco, fundação de casa ou reino, coroação, tratado entre poderes, queda de um poder, fio central fechado, marco da campanha", "see": ["rules/progression.json#arc_milestone", "gm/patron.md \"De graça\""]}
```

Confira que `python3 -m engine rules "marco de arco"` acha a situação nova.

### Passo 2 — regra: `universes/mushoku_tensei/rules/narration.json`

Uma chave nova no nível de cima, depois de `place_names`. Não mude as outras.

```json
"portrait": {"source": "recado nº 31 do Designer, decisão do autor 2026-11-07 (dante: 'extremamente grande(s)' 9 vezes em 7 turnos, a palavra do gosto copiada da ficha; de 15 fichas de mulher, só a Hilda com pele, rosto e duas marcas; o teste do jogador: uma IA de imagem recria a pessoa pela descrição?)",
  "slots": {"pele": "tom e textura",
            "cabelo": "cor, textura, comprimento e como está preso",
            "rosto": "forma, sobrancelha, olhos e boca",
            "maos": "como são e o que fazem",
            "corpo": "profile.build, com o grau escrito em forma",
            "marcas": "profile.marks: 2 ou mais detalhes que só essa pessoa tem (sarda, pinta, cicatriz, dente, tatuagem, jeito de prender o cabelo, cor rara)"},
  "grade_to_form": "todo grau (grande, enorme, extremamente) e o gosto do PC (profile.desire.taste) se escrevem em forma: o peso, o volume contra a mão, o tecido ou o cinto, a roupa que cede ou repuxa por causa dele, como se move com o passo e a respiração; o rótulo do gosto nunca entra na ficha nem na prosa",
  "reappearance": "na reaparição, o que mudou (luz, roupa do dia, gesto, cansaço, o que o corpo faz agora) e uma marca; nunca o build copiado de novo",
  "test": "um ilustrador desenha a pessoa só com a ficha e não a confunde com outra da mesma raça",
  "applies_to": "NPC adulto sem stub e sem monster (o mesmo filtro do BUILD_MISSING, rules.romance_eligible), de qualquer sexo",
  "rule": "o turn add que cria NPC dentro do applies_to sem 2 profile.marks recusa (PORTRAIT_MARKS); quem já tem ficha e entra na prosa ou em cena sem elas ganha aviso no apply e no validate, e o Mestre grava as marcas no turno em que a pessoa aparece (a ficha cresce, policies/narration.md §5)"}
```

### Passo 3 — regra: `universes/mushoku_tensei/rules/social.json#pc_desire.line`

Troca do valor inteiro. Saldo **−2 bytes**.

Atual:
```text
a ficha tem o gosto do jogador (profile.desire.taste), no grau da faixa: o build e a prosa o descrevem; é gente da cidade, nunca prêmio nem preço. O dado decide o corpo, nunca o desejo: o que ela sente e quer é dela (rpg-npc-act)
```
Novo:
```text
o build tem o gosto (profile.desire.taste) no grau da faixa, em forma (peso, movimento, roupa que cede), sem a palavra dele; gente da cidade, nunca prêmio nem preço. O dado decide o corpo; o que sente e quer é dela (rpg-npc-act)
```

### Passo 4 — regra: `universes/mushoku_tensei/policies/narration.md` §5

Uma troca só, do bullet "Descrição física concreta" até o fim do bullet "Ofício da descrição". O do meio ("A ficha não
limita") fica igual. O texto atual aparece **uma vez**. Saldo **−3 bytes**.

Atual:
```text
- **Descrição física concreta** (SM §6, §33): o PC é descrito na primeira
  cena e a cada marco de mudança; NPCs ganham descrição física na primeira
  aparição.
- **A ficha não limita, a ficha cresce:**
  quando a cena mostra o que a ficha não descreve (o corpo sob a roupa, uma
  cicatriz, o cabelo solto), o GM grava o detalhe em `profile.appearance`
  no mesmo turno e o narra concreto. "A ficha não diz" nunca é motivo para
  "branca e comprida como uma vela": isso é evasão (`content.md` §2).
- **Ofício da descrição** (transposto do NARUTO RPG, `dm/NARRACAO.md`):
  descreva o que o PC **nota**, não o que existe ("a mão do taberneiro
  treme", não "está nervoso"); um sentido forte por cena vale mais que
  cinco adjetivos; cor, forma, tamanho e textura em palavra que se
  enxerga; perto do PC, o corpo de quem está diante dele em close (rosto,
  gesto, pele, respiração). Antes do menu, um painel de reação: o quadro
  de quem está diante do PC (gente da cena, não o patrono), que faz virar
  a página.
```
Novo:
```text
- **Descrição física concreta** (SM §6, §33): o PC na primeira cena e a
  cada mudança; o NPC na primeira aparição, pelo
  `rules/narration.json#portrait`.
- **A ficha não limita, a ficha cresce:**
  quando a cena mostra o que a ficha não descreve (o corpo sob a roupa, uma
  cicatriz, o cabelo solto), o GM grava o detalhe em `profile.appearance`
  no mesmo turno e o narra concreto. "A ficha não diz" nunca é motivo para
  "branca e comprida como uma vela": isso é evasão (`content.md` §2).
- **Ofício da descrição** (NARUTO RPG): o que o PC **nota**, não o que
  existe ("a mão do taberneiro treme", não "está nervoso"); um sentido
  forte vale mais que cinco adjetivos; cor, forma, tamanho e textura que
  se veem; o grau vira forma (peso, roupa que cede, como se move), nunca
  "extremamente grande"; na reaparição, o que mudou, não a ficha de novo.
  Em close, quem está diante do PC (rosto, gesto, pele, respiração); antes
  do menu, o painel de reação dessa gente (não do patrono), que vira a
  página.
```

O que sai: "transposto do" e o `dm/NARRACAO.md` (arquivo de outro projeto, que nenhum agente daqui abre), "por cena" e a
repetição "o quadro de quem está diante do PC". A checagem de frase repetida dos testes tem de passar.

### Passo 5 — regra: `gm/patron.md`, "De graça"

O texto atual aparece **uma vez**. Saldo **−4 bytes**.

Atual:
```text
No **marco de arco** e em **sonho** ele também oferece
  melhora de poder (técnica, atributo raro e coerente, artefato) no rank do
  feito (`asked_blessings.large_paths`, `rules/rewards.json`).
```
Novo:
```text
No **marco de arco** (`rules/progression.json#arc_milestone`) e em
  **sonho** oferece poder (técnica, atributo raro e coerente, artefato)
  no rank do feito (`asked_blessings.large_paths`).
```

O `rules/rewards.json` sai daqui porque o `arc_milestone.effects` e o `large_paths` já apontam para ele. O ponteiro novo
tem de passar no `POINTER_BROKEN`.

### Passo 6 — engine (o Dev decide o como)

O comportamento que tem de existir:

1. **`arc_milestone` no evento.** O `turn add … event` e o `memory.amend` aceitam o campo.
   - Recusa com `ARC_MILESTONE` quando: o kind não está em `arc_milestone.kinds`; falta `feat: true`; a importância é
     menor que `min_importance`; ou nem o PC nem um membro da casa dele está em `actors`. Use a mesma regra do
     `_is_feat`.
   - A mensagem aponta `rules/progression.json#arc_milestone`.
   - Em `apply_memory.py`, `arc_milestone` entra na lista de campos que o `amend` de evento aceita, ao lado de `feat` e
     `feat_rank`. É por aí que a dante marca o E000357 sem reescrever o evento.
2. **Crônica.** O evento com `arc_milestone` entra na `memory/chronicle.md` com a linha
   `- <quando>: 🏛️ Marco de arco (<kind>): <summary> (<id>)`. Isso vale também quando o kind chega por `amend`: a linha
   nova entra, e a antiga não se apaga.
3. **Recap e `turn new`.** Na linha 🎁 de um feito com `arc_milestone`, quando o patrono da campanha é de graça livre,
   acrescente: `→ marco de arco: a oferta de poder do patrono é a via (rules/progression.json#arc_milestone, rpg-patron)`.
   Fora disso, a linha 🎁 fica como está.
4. **Não é degrau.** `reason 'marco:arco:<feito>'` continua recusado no `RELEASE_UNLOCK` e no `TRAIT_LOCKED`, como hoje.
   Nenhum código que lê `milestones` passa a ler `arc_milestone`.
5. **`PORTRAIT_MARKS`.** O filtro é o mesmo do `BUILD_MISSING`: NPC adulto, sem `stub`, sem `monster`, e
   `romance_eligible` verdadeiro.
   - No `turn add`, o `create` de ficha dentro do filtro sem `profile.marks` com 2 ou mais textos não vazios **recusa**.
     A mensagem dá o exemplo `"marks": ["sardas miúdas no dorso do nariz", "pinta junto ao canto esquerdo da boca"]` e
     aponta `rules/narration.json#portrait`.
   - No apply (`_check_build`, primeira aparição na prosa) e no validate (quem está em `scene.present`), a ficha antiga
     sem as marcas ganha **aviso**, uma vez por NPC, como o `BUILD_MISSING`.
6. **`docs/state_format.md`:** documente `profile.marks` (lista de textos, 2 ou mais) e `event.arc_milestone` (um kind).

### Passo 7 — testes

Cada um reprova no engine de hoje e passa depois. Mostre as duas execuções no registro.

- evento com `arc_milestone: "fundacao"`, `feat: true`, importância 9 e o PC em actors: aplica, e a crônica tem a linha
  `🏛️ Marco de arco (fundacao)`;
- `arc_milestone` sem `feat`, com importância 7 e com o kind `"vitoria"`: três recusas `ARC_MILESTONE`;
- `memory.amend` com `arc_milestone` num feito antigo: aceita, e a crônica ganha a linha;
- recap com feito `arc_milestone` vencido e patrono `graca_livre`: a linha 🎁 traz a via do patrono. Com outro
  `counterpart`, não traz;
- `create` de NPC adulta sem `marks` e com 1 marca: recusa `PORTRAIT_MARKS`. Com 2 marcas, aceita. `stub` e monstro
  ficam fora do filtro;
- validate com NPC adulto antigo em `scene.present` sem marcas: aviso `PORTRAIT_MARKS`;
- regressão (passa hoje e tem de continuar passando): `reason 'marco:arco:x'` não libera a Herança `inicial`.

Depois, a suíte inteira tem de dar `OK`. Registre o número de testes.

### Passo 8 — simulação jogada

Numa cópia da dante, jogue e mostre o transcript:

1. o `memory.amend` que marca o E000357 com `arc_milestone: "fundacao"`, a linha nova da crônica e a linha 🎁 do recap
   com a via do patrono;
2. a Frida entrando numa cena nova:
   - o aviso `PORTRAIT_MARKS`;
   - a ficha ganhando duas marcas e o build reescrito em forma, sem "extremamente";
   - o parágrafo do retrato dela narrado pela regra nova: peso, roupa que cede, como se move, a pele, o rosto e uma marca.

O parágrafo da Frida vai ao autor junto com o "pronto". Ele ou o jogador o passa numa IA de imagem: é o critério de
aceite do jogador.

### Passo 9 — as mesas (OOC)

O jogo nunca escreve no `dev/`. O OOC sai pelo fluxo do DEV, um para cada mesa.

- **dante:**
  - marcar o E000357 com `arc_milestone: "fundacao"` por `memory.amend`;
  - no próximo turno com o patrono em cena, a oferta de poder dele no rank A (o 🎁 do E000357 já está correndo);
  - nas próximas aparições, a Frida, a Talia, a Irma e a Vera ganham `profile.marks` e o build em forma, sem a palavra
    do gosto;
  - a Hilda só move as marcas que já tem no `appearance` para o `marks`;
  - nada de reescrever turno antigo.
- **klein:** as marcas entram pelo aviso, conforme cada NPC aparece. Não há migração em massa.

### Passo 10 — fechar os achados

Ao commitar a leva, tire os dois [Design] da dante de 07/11 do `dev/achados.md` ("fundar território soberano não é
'marco'" e "descrição de corpo pobre e robótica"). Ponha o resumo deles no topo do `dev/achados_feitos.md`, com o
commit e "respondido pelo recado nº 31 do Designer".
