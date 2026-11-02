# Recado nº 6 ao DEV: o que o Mestre sabe só no Claude, e os ponteiros de narração

> Rascunho do Designer (2026-11-01), com as decisões do autor (A5 e A6 valem para toda mesa) e o
> texto pronto (§C, §D). Não enviado: espera o OK do autor.

## Por quê

Desde 01/11 a mesa da `dante_silbern` tem o Codex CLI como Mestre. As 36 notas da memória
automática do Claude ficam fora do projeto, e o Codex não as lê. Das 36, 16 são de fluxo do
DEV e do Designer; as outras 20 mudam o que o Mestre faz em cena. Cada uma foi procurada
nas policies, em `gm/`, nas skills, nas `rules/` e nos DNAs das mesas.

## A. O que o Mestre faz e só o Claude sabe (6)

| # | Preferência do autor | Onde está hoje | Destino proposto |
|---|---|---|---|
| A1 | **Presente do indicativo** em toda mesa (2026-10-27: o pretérito é evasão) | só nos DNAs (klein, dante) | `narration.md`, uma linha na pessoa narrativa |
| A2 | **O limite do modelo se diz no chat**, na hora, e nunca vira texto de arquivo (cursor, DNA, resumo, memória) (2026-10-06) | em lugar nenhum | AGENTS.md §13: todo agente lê no começo, e o cursor e a memória são escritos por ele |
| A3 | **Causa antes de drama:** nada acontece para entreter o PC; nêmesis só com motivo gravado e decisão do NPC (2026-10-27) | `design/BIBLIA.md` §0 (o Mestre não lê) e o erro 29 (só combate) | `gm_conduct.md` §3, uma linha |
| A4 | **Encontro de verdade:** gente fazendo as próprias coisas, não uma fila de apresentação (klein T000177) | `narration.md` só tem o elenco por raça | `narration.md`, junto do "Elenco real" |
| A5 | **Nomes curtos e simples**, no estilo MT ou medieval (Paul, Hans, Walter) (klein T000160) | só no DNA da klein | `narration.md` (autor, 01/11: toda mesa) |
| A6 | **Sessão zero: toda escolha nova vira pergunta, com a recomendação** (2026-11-01) | a skill `rpg-start-campaign` diz o contrário: "no máximo 3–4 perguntas; o resto você decide" | a skill e `gm/character_creation.md` (autor, 01/11: toda sessão zero; a proposta completa segue pronta) |

Ficou de fora: a leitura completa dos Seis Olhos, a faixa e os óculos e o Klein lutando sem
arma. São da klein e já estão nos arquivos dela. A leitura completa já vale para o patrono
(`origins.json`, "nada aparece depois"); estender a regra a todo sentido sobrenatural do PC
fica para quando outra mesa precisar dela.

**Já no projeto (9):**
- o cabeçalho 📍 e a fala do PC em discurso direto (`narration.md`);
- os comandos sem barra (AGENTS §12);
- as etiquetas do menu (§6.5) e a opção sem fato inventado (§6);
- a investigação com quadro (`oracle.md` §3-A);
- o desejo sem preço e a poligamia (`gm_conduct.md` §0, `npc_conduct.md` §2);
- o mundo cruel e a intimidade sem teto (`content.md`, `ACT_CUT_EARLY`);
- o PC overpower sem nerf (erros 32 e 37);
- a recompensa com impacto (`rewards.json`);
- a bênção passageira (engine).

## B. Os ponteiros de narração (pedido do autor: facilitar para qualquer Mestre)

`engine rules <assunto>` lê o `rules/index.json`: 44 situações, todas de regra e engine.
Medido em 01/11 com as palavras que o Mestre usaria:

| Pergunta | Acha a regra certa? |
|---|---|
| oráculo, menu | sim (📇) |
| cabeçalho, tempo verbal, fala do pc, nomes, encontro, sessão zero | **não**: a busca por palavra cai em oráculo, domínio ou combate |

Proposta: até 8 situações novas no `index.json`, só ponteiros, como o arquivo pede, para o
que o Mestre procura sobre forma e condução:
- forma do turno: cabeçalho, pessoa e tempo verbal, fala do PC, tamanho (`narration.md` §§);
- quem está em cena: elenco vivo, raças, nomes, retrato na primeira aparição;
- criação e sessão zero (`gm/character_creation.md`, a skill);
- conteúdo: limite do modelo, intimidade, mundo cruel (`content.md`);
- mundo vivo e causa (`gm_conduct.md` §3–§4).

Custo: zero por turno (o índice nunca se carrega no turno; o comando o lê). Medido numa cópia
do projeto com as linhas do §D: as 8 perguntas caem no 📇 certo (antes, 2 de 8); "encontro"
segue no combate, que é o sentido dele no índice, e "conhecer alguém" cai no elenco. Os 13
ponteiros resolvem pelo `engine/lookup.py#resolve`.

## C. Texto pronto por troca (21 trocas, todas com saldo ≤ 0; total −252 bytes)

Conferido por script: cada trecho atual existe uma única vez no arquivo de hoje (depois da
leva 53), e o `origins.json` segue JSON válido com as trocas aplicadas numa cópia. A A6 mexe
em todo lugar que mandava a "Criação Express" (skill, protocolo, regra, erro M8, patrono e o
README do `gm/`). A síntese: a proposta pronta que erra para cima continua (M5); o que muda é
quem decide o novo. O erro M8 deixa de ser "rodadas" e passa a ser "pergunta sem proposta".

### T1 · A1 · `universes/mushoku_tensei/policies/narration.md` · saldo -17 bytes

atual:
```
- **A pessoa narrativa é escolha da mesa** (2ª, 3ª próxima ou 1ª): fica
  registrada no `memory/narration_dna.md` da campanha e não muda sem o
  jogador pedir.
```
novo:
```
- **Pessoa da mesa** (2ª, 3ª próxima ou 1ª, no `memory/narration_dna.md`;
  muda só a pedido do jogador), **sempre no presente do indicativo**.
```

### T2 · A4 · `universes/mushoku_tensei/policies/narration.md` · saldo -5 bytes

atual:
```
- **Elenco real** (SM §43): bestiais, anões, halflings, elfos e mestiços
  aparecem na proporção do lugar; o Continente Demônio é um mosaico de
  povos humanoides, não "todos de chifre".
```
novo:
```
- **Elenco real** (SM §43): bestiais, anões, halflings, elfos e mestiços
  na proporção do lugar (Continente Demônio: mosaico, não "todos de
  chifre"); gente ocupada, nunca em fila.
```

### T3 · A5 · `universes/mushoku_tensei/policies/narration.md` · saldo -1 bytes

atual:
```
  demônio de som espelhado, plebeu com ofício ou vila); nunca nome
  moderno, genérico ou de placeholder. Os exemplos do registro mostram o
  estilo: invente no padrão, não tire nome da lista.
```
novo:
```
  demônio de som espelhado, plebeu com ofício ou vila), curto e fácil
  de ler (Paul, Hans, Walter); nunca moderno, genérico, difícil ou
  placeholder. Invente no padrão, sem tirar da lista.
```

### T4 · A2 · `AGENTS.md` · saldo -1 bytes

atual:
```
antes do limiar do ato (decisão do autor sobre o SM §33); qualquer conteúdo
```
novo:
```
antes do limiar do ato; limite do modelo fica só no chat; qualquer conteúdo
```

### T5 · A3 · `universes/mushoku_tensei/policies/gm_conduct.md` · saldo -13 bytes

atual:
```
- **Iniciativa reativa:** toda ação pública relevante do PC gera reação de
  pelo menos uma facção ou NPC no turno ou na sessão seguinte.
- **Tamanho da iniciativa:** a iniciativa de NPC entra na altitude da cena e
  não abre arco sozinha;
```
novo:
```
- **Causa, não drama:** ação pública relevante do PC gera reação de
  facção ou NPC no turno ou na sessão seguinte; sem causa, nada vem atrás.
- **Tamanho da iniciativa:** entra na altitude da cena e não abre arco
  sozinha;
```

### T6 · A6 · `.agents/skills/rpg-start-campaign/SKILL.md` · saldo -7 bytes

atual:
```
2. **Criação Express (SM XI-2) — o formato pergunta-a-pergunta é PROIBIDO.**
   - O jogador declara o conceito em 1 mensagem. Se ainda não declarou,
     peça-o numa ÚNICA mensagem que lista o que ele pode dizer (origem,
     ponto de partida, poder, deslocamento, patrono, herança, exposição a
     temas pesados).
   - Pesquise a obra-fonte se houver Herança, personagem existente ou
     patrono inspirado em figura existente.
   - **Proponha o build completo em UMA mensagem**, errando para CIMA (o que
     vai nela: `gm/character_creation.md` §2, item 3, inclusive o perfil do
     patrono e a descrição física concreta).
   - O jogador ajusta por cima; o que não comentar está aceito.
   - **No máximo 3–4 perguntas** de decisão real em toda a criação; o resto
     você decide com a leitura mais generosa e documenta.
```
novo:
```
2. **Criação passo a passo, com proposta** (autor, 2026-11-01; SM XI-2).
   - O jogador declara o conceito em uma mensagem; se não declarou, peça-o
     listando o que ele pode dizer (origem, partida, poder, deslocamento,
     patrono, herança, temas pesados).
   - Pesquise a obra-fonte se houver Herança, personagem existente ou
     patrono inspirado em figura existente.
   - **Um passo por mensagem**, cada um com a proposta pronta, errando para
     CIMA: conceito → alma, poder e patrono → berço e ficha → elenco →
     mundo e abertura (`gm/character_creation.md` §2).
   - O que o jogador disse e o cânone direto entram sem pergunta. **Toda
     escolha nova** (lore, mecânica, limite, elenco, lugar) vira pergunta,
     com a sua recomendação primeiro; você decide sozinho só a ficha que
     sai das decisões.
```

### T7 · A6 · `gm/character_creation.md` · saldo -4 bytes

atual:
```
# Sessão zero e criação de personagem — Criação Express
```
novo:
```
# Sessão zero e criação de personagem — passo a passo
```

### T8 · A6 · `gm/character_creation.md` · saldo -102 bytes

atual:
```
> Mundo Pleno usa **Criação Express**: o formato pergunta-a-pergunta é
> **PROIBIDO** (SM XI-2, M8), salvo pedido do jogador: então blocos de 2–3
> decisões, cada um com a proposta pronta e para cima. O GM propõe o build
> completo em UMA mensagem, **erra para cima** e faz no máximo **3–4
> perguntas** de decisão real em toda a criação (SM XI-2, M5).
```
novo:
```
> A criação anda **um passo por mensagem** (autor, 2026-11-01, sobre o
> SM XI-2), cada passo com a proposta pronta, que **erra para cima** (M5).
> Toda escolha nova vira pergunta com a recomendação do GM primeiro;
> pergunta solta, sem proposta, é o erro M8.
```

### T9 · A6 · `gm/character_creation.md` · saldo -6 bytes

atual:
```
5. Qualquer coisa além das 3–4 perguntas o GM **decide** com a leitura mais
   generosa e documenta na ficha — ajustável depois sem cerimônia.
   O que o GM decide sozinho é **ficha** (números, contornos, retrato).
```
novo:
```
5. O GM decide sozinho só a **ficha** que sai das decisões (números pelas
   fórmulas, contornos, retrato no molde dito). Lore, mecânica, limite,
   elenco e lugar novos são perguntas, com a recomendação dele.
```

### T10 · A6 · `universes/mushoku_tensei/policies/erros_canonicos.md` · saldo +0 bytes

atual:
```
| M8 | Criação em rodadas de negociação | Criação Express: 1 mensagem, 3–4 perguntas |
```
novo:
```
| M8 | Criação negociada sem proposta | passo a passo; toda pergunta traz a recomendação |
```

### T11 · A6 · `universes/mushoku_tensei/rules/origins.json` · saldo -1 bytes

atual:
```
"express_rule": "o GM propõe o build completo em UMA mensagem, erra para cima, máximo 3–4 perguntas reais",
```
novo:
```
"express_rule": "um passo por mensagem, cada um com a proposta pronta, errando para cima (autor, 2026-11-01)",
```

### T12 · A6 · `universes/mushoku_tensei/rules/origins.json` · saldo -23 bytes

atual:
```
"5. Máximo 3–4 perguntas de decisão real em toda a criação; o resto o GM decide com a leitura mais generosa e documenta na ficha"
```
novo:
```
"5. Escolha nova vira pergunta com a recomendação do GM; ele decide sozinho só a ficha que sai das decisões"
```

### T13 · A6 · `universes/mushoku_tensei/rules/origins.json` · saldo -5 bytes

atual:
```
"forbidden": "formato pergunta-a-pergunta; proposta contida esperando reclamação (SM XI-2, M5, M8)",
```
novo:
```
"forbidden": "pergunta sem recomendação; GM decidir o novo sozinho; proposta contida (M5, M8)",
```

### T14 · A6 · `gm/patron.md` · saldo -8 bytes

atual:
```
## Desenho (na Criação Express, junto com o PC)
```
novo:
```
## Desenho (na criação, junto com o PC)
```

### T15 · A6 · `universes/mushoku_tensei/rules/origins.json` · saldo -5 bytes

atual:
```
"when": "na Criação Express, JUNTO com o personagem, na mesma mensagem de proposta — nunca depois, nunca como módulo separado",
```
novo:
```
"when": "na criação, JUNTO com a alma e o poder do personagem, no mesmo passo — nunca depois, nunca como módulo separado",
```

### T16 · A6 · `gm/README.md` · saldo -2 bytes

atual:
```
| `character_creation.md` | sessão zero e **Criação Express** (SM XI-2) |
```
novo:
```
| `character_creation.md` | sessão zero e criação em passos (SM XI-2) |
```

### T17 · A6 · `gm/character_creation.md` · saldo -1 bytes

atual:
```
3. **O GM propõe O BUILD COMPLETO EM UMA MENSAGEM:**
```
novo:
```
3. **O GM propõe O BUILD COMPLETO, passo a passo:**
```

### T18 · A6 · `gm/character_creation.md` · saldo -11 bytes

atual:
```
**Personagem de obra real** (SM XI-5-A): a única pergunta obrigatória é o
caminho —
```
novo:
```
**Personagem de obra real** (SM XI-5-A): a primeira pergunta é o
caminho —
```

### T19 · A6 · `gm/character_creation.md` · saldo -15 bytes

atual:
```
Depois, proposta em
1 mensagem explicando a equivalência mecânica.
```
novo:
```
Depois, a
proposta explica a equivalência mecânica.
```

### T20 · A6 · `universes/mushoku_tensei/rules/origins.json` · saldo -1 bytes

atual:
```
3. O GM propõe o BUILD COMPLETO EM UMA MENSAGEM:
```
novo:
```
3. O GM propõe o BUILD COMPLETO, passo a passo:
```

### T21 · A6 · `universes/mushoku_tensei/rules/origins.json` · saldo -24 bytes

atual:
```
PERGUNTA qual caminho (a única pergunta obrigatória), propõe o build em 1 mensagem e explica
```
novo:
```
PERGUNTA primeiro qual caminho, propõe o build passo a passo e explica
```

## D. Linhas novas do `rules/index.json` (fim de `situations`, ≈1,4 KB, lidas só pelo comando)

```json
[
  {
    "when": "cabeçalho do turno, onde e quando, forma e tamanho da resposta, fala do PC em discurso direto, o PC fala em cena",
    "see": [
      "policies/narration.md §6",
      "policies/narration.md §1"
    ]
  },
  {
    "when": "pessoa narrativa, tempo verbal, presente ou pretérito, 2ª ou 3ª pessoa, estilo da mesa",
    "see": [
      "policies/narration.md §1"
    ]
  },
  {
    "when": "quem está em cena, elenco, raças do lugar, conhecer alguém, gente nova na taverna, retrato na primeira aparição, nome de NPC novo",
    "see": [
      "policies/narration.md §5",
      "rules/races.json#cast_rule",
      "policies/npc_conduct.md §1"
    ]
  },
  {
    "when": "sessão zero, campanha nova, criar personagem, build, perguntas da criação, o que o GM decide sozinho",
    "see": [
      ".agents/skills/rpg-start-campaign/SKILL.md",
      "gm/character_creation.md §2",
      "rules/origins.json#character_creation_steps"
    ]
  },
  {
    "when": "limite do modelo que narra, o modelo recusa, mundo cruel, vilão, achatamento moral",
    "see": [
      "AGENTS.md §13",
      "policies/content.md §3"
    ]
  },
  {
    "when": "por que algo acontece ao PC, nêmesis, ameaça, drama, causa, PC parado, fio do mundo, mundo vivo",
    "see": [
      "policies/gm_conduct.md §3",
      "policies/gm_conduct.md §4"
    ]
  }
]
```

## E. O que é do DEV além do texto

- `tests/test_fidelity.py#CreationExpressTest` exige "3–4 perguntas" e "PROIBIDO" na skill e no
  protocolo: passa a exigir o passo a passo ("um passo por mensagem"), a recomendação e o
  "erra para cima". Caso que reprova: a skill de hoje.
- Teste do índice: as 8 perguntas do §B caem no 📇 certo (reprova no `index.json` de hoje).
- Cosmético, a critério do DEV: "Criação Express" na mensagem de `engine/sm_rules.py`
  (`PATRON_INCOMPLETE`), no `docs/source_coverage.md` (XI-2) e nas chaves `express_*` do
  `origins.json`.
- Simulação: um passo de sessão zero numa cópia, pela skill nova, mostrando a pergunta com a
  recomendação primeiro.
- OOC ao Mestre da dante (Codex), depois da leva: narração no presente, nomes simples e o
  limite do modelo só no chat; a sessão zero não toca a mesa dele.

## Ordem

1. ~~O autor decide A5 e A6~~ (01/11: as duas valem para toda mesa).
2. ~~O Designer escreve o texto pronto e as linhas do índice~~ (01/11, §C e §D).
3. ~~O autor dá o OK e o DEV aplica~~ (01/11, leva 54, `339bb55`).
4. ~~A parte B (§F)~~ aplicada (01/11, `73e2cc0`) e conferida.
5. ~~A parte C (§G)~~ aplicada (01/11, `f32e954`) e conferida. Recado fechado; o DEV apaga este arquivo.

## F. Parte B: depois da leva 54 (`339bb55`)

**Conferido pelo Designer em 01/11:**
- as 21 trocas estão no main (a T11 ficou com a chave renomeada para `rule`, a pedido do DEV);
- os 6 ponteiros acertam as 8 perguntas no projeto real;
- a simulação (`dev/playtest/sessao_zero_passo1.md`) fez 3 perguntas de 3 com a recomendação primeiro.

A simulação achou três buracos. O terceiro causou a primeira escrita com ranks e nomes de dial
inventados:
1. a ordem dos 5 passos só está na skill;
2. nenhum arquivo diz o que vai no passo "conceito";
3. a skill e o protocolo não apontam onde estão os valores das opções.

O DEV estimou +120 B; as trocas abaixo saem por −72. A ordem vai para o JSON, que é onde o
Mestre lê por campo (`character_creation_steps.rule`). O item 3 do `flow` deixa de repetir a
lista do protocolo e aponta para ela. O protocolo e a skill apontam para os valores. Os três
ponteiros resolvem pelo `engine rules`.

### U1 · ordem e passo 1 · `universes/mushoku_tensei/rules/origins.json` · saldo -50 bytes

atual:
```
"rule": "um passo por mensagem, cada um com a proposta pronta, errando para cima (autor, 2026-11-01)",
```
novo:
```
"rule": "um passo por mensagem, com a proposta pronta, errando para cima (autor, 2026-11-01): 1 conceito (origins.json#mundo_pleno_dials, temas de content.md §2); 2 alma, poder e patrono; 3 berço e ficha; 4 elenco; 5 mundo e abertura",
```

atual:
```
      "3. O GM propõe o BUILD COMPLETO, passo a passo: origem e início; antecedente (perfil e domínios); Herança mapeada; Dádiva Suprema recomendada (+ alternativas em 1 linha); bênçãos; escola; atributos; contornos dos poderes já com a leitura generosa; perfil do patrono esboçado",
```
novo:
```
      "3. O GM propõe o BUILD COMPLETO, passo a passo (o que entra: gm/character_creation.md §2, item 3)",
```

### U2 · ordem e valores · `gm/character_creation.md` · saldo -13 bytes

atual:
```
   convidando o conceito e listando o que ele PODE (não precisa) dizer:
   origem, ponto de partida, poder inicial, deslocamento, patrono, herança,
   exposição a temas pesados.
```
novo:
```
   convidando o conceito, com o que ele PODE dizer em
   `origins.json#mundo_pleno_dials` e `content.md` §2.
```

atual:
```
3. **O GM propõe O BUILD COMPLETO, passo a passo:**
```
novo:
```
3. **O GM propõe O BUILD COMPLETO, passo a passo** (ordem em
   `origins.json#character_creation_steps.rule`):
```

### U3 · valores · `.agents/skills/rpg-start-campaign/SKILL.md` · saldo -9 bytes

atual:
```
     listando o que ele pode dizer (origem, partida, poder, deslocamento,
     patrono, herança, temas pesados).
```
novo:
```
     com as opções do arquivo, sem inventar (`origins.json#mundo_pleno_dials`,
     `content.md` §2).
```

**Também para o DEV:** a frase "na Criação Express" do `canon/world/cosmologia.json`. A
recomendação é trocar por "na criação", com `canon lint` e `canon index`, para nenhum texto
mandar o fluxo antigo. O teste da leva 54 (`CreationStepsTest`) pode exigir a ordem no
`rule` (reprova no JSON de hoje).

## G. Parte C: o ponto de partida (achado do DEV na parte B)

Erro do Designer: a U2 e a U3 trocaram a lista do convite por ponteiros, e os ponteiros não
cobrem o ponto de partida (nascimento, adolescência ou vida adulta). A origem, o patrono e a
herança estão no `mundo_pleno_dials` e no passo 2; a partida, não. Ela segue no item 3 e no
`steps` nº 2, mas o convite não a cita mais, e no Dante ela foi parte do conceito (18 anos).

### V1 · `universes/mushoku_tensei/rules/origins.json` · saldo +0 bytes

atual:
```
"rule": "um passo por mensagem, com a proposta pronta, errando para cima (autor, 2026-11-01): 1 conceito (origins.json#mundo_pleno_dials, temas de content.md §2);
```
novo:
```
"rule": "um passo por mensagem, proposta pronta que erra para cima (autor 2026-11-01): 1 conceito (origins.json#mundo_pleno_dials, partida, temas: content.md §2);
```

O trecho "1 conceito (origins.json#mundo_pleno_dials" que o `CreationStepsTest` exige não muda.
