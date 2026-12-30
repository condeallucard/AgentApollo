# Levantamento — os seis atributos base (P-14)

> Demiurgus, 2026-12-30. Pedido do autor (`/retomar Demiurgus Naruto`): *"geralmente são 6 atributos: Força,
> agilidade, vitalidade, inteligência, sabedoria e carisma. É isso que tem que ter de atributo. A gente só muda o
> nome por causa da temática e por causa do mundo"*; *"trocar essa velocidade para agilidade"*; *"o mestre está
> confundindo, ele acha que chakra é aquilo, que inteligência é outra coisa"*; e as duas regras de sempre: tudo
> ligado ao Mestre e aos cursores; regra sistêmica, que sirva a qualquer campanha.
>
> **Só levantamento.** Nenhuma regra, engine ou ficha mudou. A mudança pede o OK escrito em `dev/trava_regras.json`.

## 1. Por que o Naruto não tem os seis

O engine já é sistêmico: ele conhece **seis papéis** (`engine/universe.py#role`: FOR, AGI, VIT, INT, CON, CAR) e cada
universo diz, no `universe.json#attribute_aliases`, que atributo dele faz cada papel. O problema é o que cada mundo
pôs em cada papel:

| papel do engine | D&D | Mushoku | Solo Leveling | **Naruto hoje** |
|---|---|---|---|---|
| FOR | Força | FOR Força | FOR Força | FOR Força |
| AGI | Destreza | AGI Agilidade | AGI Agilidade | **VEL** Velocidade |
| VIT | Constituição | VIT Vitalidade | VIT Vitalidade | **FOR** (não existe: a Força faz PV e Resistência, P-10) |
| INT | Inteligência | INT Inteligência | INT Inteligência | INT Inteligência (+ Percepção e Intuição) |
| CON | **Sabedoria** | CON Controle (percepção, vontade, acerto da magia) | PER Percepção (CON → INT só na magia) | **CHAKRA** (a potência do jutsu) |
| CAR | Carisma | CAR Carisma | CAR Carisma | CAR Carisma |
| fora dos papéis | — | — | SOR Sorte (7º, só do PC) | **VONT** Vontade (resistir) |

A ficha do Naruto vem do NSM v3.0 (`source/rules/TESTES.md` §32, T-19 de 14/09/2026): o autor trocou os oito do
databook por **CHAKRA · INT · FOR · VEL · VONT · CAR**. São seis, mas **não são os seis base**: faltam a Vitalidade
e a Sabedoria, e sobram dois que não são papel nenhum de verdade (CHAKRA é atributo de conjuração; VONT é salvamento).
Por isso o Mestre confunde:

1. **CHAKRA é atributo e é recurso ao mesmo tempo.** A reserva (o tanque) e o controle (o multiplicador) moram em
   `stats.mana`; o atributo CHAKRA é a "potência que sai" (TESTES §32: *"CHAKRA NÃO É RESERVA E NÃO É CONTROLE, e a
   distinção é do jogador"*). Três coisas com o mesmo nome; o Mestre lê "chakra" e pensa no tanque.
2. **A Sabedoria do D&D está em três atributos.** Percepção e Intuição leem INT (NSM §9-4); resistir lê VONT; o
   papel CON do engine é CHAKRA. Quem pergunta "qual é a Sabedoria?" não tem resposta (o `dnd_crossing` diz "EM ABERTO").
3. **A Vitalidade não existe.** O PV e a Resistência saem da FOR. O databook tem **Stamina** (`sta`) separada da
   Força — e o cânone separa os dois o tempo todo (tabela 3).
4. **VONT fica fora dos papéis do engine.** O que o engine faz pelo papel "mental" (`engine/sm_rules.py:268`, o piso
   do dial: INT, CON, CAR) conta o CHAKRA como mental e esquece a VONT.

## 2. O defeito é do sistema, não do Naruto

- **O nome do papel "CON" é uma armadilha em todo universo.** No D&D CON é Constituição (o corpo); no engine o papel
  CON é a **Sabedoria** (veio do Controle do Mushoku). O Mestre que sabe D&D lê `CON` e pensa em PV.
- **Só o Naruto tem a tabela D&D → mundo** (`rules/attributes.json#dnd_crossing`). O Mushoku e o Solo Leveling não
  têm (`grep -c dnd_crossing universes/*/rules/attributes.json` → 0, 0, 1, 0): no MT e no SL o Mestre não acha a
  resposta quando pergunta "qual é a Sabedoria aqui?". Não está ligado ao Mestre (regra 1 do autor).
- **Não há trava de que todo universo cubra os seis papéis.** O Naruto aponta VIT para FOR e ninguém reclama.

## 3. O cânone pede a Vitalidade e dá a Sabedoria

O projeto do autor já diz (NSM §5, `source/rules/CHAKRA.md`): *"CHAKRA = ENERGIA FÍSICA (do corpo, das células) +
ENERGIA ESPIRITUAL (da mente, da experiência, do treino)"*; a física *"cresce com condicionamento, alimentação, sono,
idade"*, a espiritual *"com treino mental, estudo, experiência de vida, trauma sobrevivido"*. O cânone registrado
(`NT-CAN-49`): *"Yin (energia espiritual) cria forma do nada; Yang (física) põe vida na forma. O GENJUTSU pertence
ao Yin"*. E a VONT já é espiritual no NSM (TESTES §32-2: *"sobe por trauma sobrevivido (5, energia espiritual)"*).
(A Narutopedia não abriu daqui: o Cloudflare recusa o acesso automático; a fonte acima é a camada 1.)

Os dois lados do chakra **são** a Vitalidade e a Sabedoria. O databook (×4, o piso de canônico) mostra o corpo
que hoje se perde ao juntar VIT na FOR:

| personagem (DB) | FOR hoje (for×4) | **VIT** (sta×4) | diferença | o cânone |
|---|---|---|---|---|
| Naruto (DB1) | 14 | **20** | +6 | a stamina absurda é a marca dele |
| Gaara (DB1) | 8 | **20** | +12 | corpo fraco, aguenta tudo (a areia, o Shukaku) |
| Kakashi (DB1) | 14 | 12 | −2 | o Sharingan o esgota (cai de cama) |
| Itachi (DB1) | 14 | 10 | −4 | a doença |
| Gai (DB1) | 20 | 20 | 0 | |
| Sakura (DB1) | 4 | 4 | 0 | |

Em 78 fotografias do databook, `sta×4 − for×4` vai de −6 a +12 (média +0,6). **No PV isso quase não mexe**: o PV é
`VIT + bônus da reserva` (45 a 580, `attributes.json#derived.hp_max`) com o piso do rank; ±12 sobre 100–600.
Mexe na **Resistência** (veneno, fôlego, aguentar a dor do corpo), que é onde Naruto e Gaara deveriam brilhar.

D&D (SRD 5.1): a Sabedoria é um atributo só que faz Percepção, Intuição, Medicina, Sobrevivência, Lidar com
Animais, os salvamentos contra encanto e medo, e a conjuração do clérigo, do druida e do patrulheiro. Quem a divide
(o Naruto hoje) perde a resposta única: "quem é perceptivo?" vira três contas diferentes.

## 4. A proposta (sistêmica primeiro, o Naruto depois)

### 4-A. Para todo universo (engine e `_base`)

1. **O papel CON passa a se chamar SAB** no engine (`role("SAB")`; `CON` fica como sinônimo do papel só onde o
   atributo do mundo se chama CON, o Mushoku). Uma chamada no engine (`sm_rules.py:268`) e os manifestos.
2. **Todo universo declara os seis papéis com o nome do mundo** em `rules/attributes.json#roles` (o `dnd_crossing`
   do Naruto vira o formato de todos): papel → atributo → nome D&D → o que governa. Mushoku: SAB = CON Controle.
   Solo Leveling: SAB = PER Percepção. O 7º atributo (a Sorte do SL) declara que é extra.
3. **`engine rules sabedoria|constituição|destreza|atributos` responde em qualquer mesa** pela tabela do universo
   dela, e o `--attr` do `check` aceita o nome D&D (`--attr SAB`, `--attr DES`) e diz o do mundo na linha ⚙️.
4. **Trava nos testes**: todo universo cobre os seis papéis com atributo próprio; papel apontado para outro papel
   (VIT → FOR) recusa, salvo o porquê escrito.

### 4-B. Naruto: os seis base com os nomes do mundo

| papel | hoje | **proposto** | governa |
|---|---|---|---|
| FOR | FOR Força | FOR **Força** | golpe, carga, agarrar |
| AGI | VEL Velocidade | AGI **Agilidade** | esquiva, CA, iniciativa, acrobacia, furtividade, mãos leves, escapar, deslocamento |
| VIT | (FOR) | VIT **Vitalidade** (a energia física) | PV, Resistência, veneno, fôlego, conjurar sob exaustão |
| INT | INT Inteligência | INT **Inteligência** | saber, tática, fūinjutsu, medicina, marionete, Kagemane |
| SAB | CHAKRA + VONT + (Percepção/Intuição da INT) | **um atributo só, nome a decidir** (a energia espiritual) | percepção, sensoriamento, intuição, resistir a genjutsu, KI e tortura, **a potência do jutsu** (o que o CHAKRA fazia) |
| CAR | CAR Carisma | CAR **Carisma** | persuadir, intimidar, enganar |

- **O CHAKRA deixa de ser atributo** e fica só recurso (reserva + controle em `stats.mana`, como a mana do Mushoku):
  "chakra" passa a ter um sentido só. A potência do jutsu (`jutsu-alcanca`, `jutsu-prende`, `esconder`,
  ninjutsu e genjutsu em `rules/checks.json`) passa para o atributo SAB, como o Controle no Mushoku e o clérigo no
  D&D. O genjutsu fica simétrico: lança com SAB, resiste com SAB.
- **VEL → AGI** é só o nome (o papel já é AGI). `VEL`, `VELOCIDADE`, `CHAKRA` e `VONT` ficam como sinônimos de
  entrada (`attribute_aliases`), para a ficha velha e o hábito do Mestre.

### 4-C. O que muda de física (é isto que pede o OK)

1. **Percepção e Intuição saem da INT.** Shikamaru (INT 20) deixa de ser o mais perceptivo da mesa se a SAB dele for
   menor; Kurenai (gen 5) e Itachi sobem. O piso canônico da SAB: `gen×4` do databook (o único número espiritual
   que ele tem; provisional).
2. **O jutsu sai da SAB, não do CHAKRA.** Em ficha nova é só o nome; em ficha velha, `SAB = máx(CHAKRA, VONT)`.
3. **A Resistência e o PV saem da VIT.** Ficha nova: piso `sta×4`. Ficha velha: `VIT = FOR` (o PV fica igual).
4. **Fichas das mesas** (a shaka_tenshinkage, no outro repositório): a migração acima por `engine fix`, com a mesa
   parada, e o `validate` avisando a ficha que ainda tem CHAKRA/VEL/VONT.

### 4-D. Tamanho

`universes/naruto/rules/*.json`: ~70 leituras de CHAKRA/VEL/VONT em 14 arquivos; `databook.json`: 78 pisos (VEL →
AGI, + VIT e SAB); `templates/character.json`, `universe.json`, `origins.json#attribute_*`; engine: o papel SAB e a
tabela de papéis (4-A); testes: ~4 que citam VEL/VONT. O NSM (`source/`) não muda: é camada 1, e a divergência fica
declarada na tabela de papéis, como a v3.0 declarou a dela.

## 5. Recomendação

**Fazer**, nos dois passos: 4-A (sistêmico, serve a todo mundo, e resolve o "o Mestre não sabe" em toda mesa) e
4-B com o CHAKRA só recurso. Para o nome da SAB no Naruto, a recomendação é **Espírito (ESP)**: é a palavra do
cânone (energia espiritual, a metade do chakra que não é o corpo), cobre perceber, sentir chakra, ler gente e
resistir, e não colide com nada. Alternativas: **Vontade** (mantém a VONT do NSM, mas "Vontade" para Percepção soa
estranho) ou **Sabedoria** (claro para o Mestre, sem tema).
