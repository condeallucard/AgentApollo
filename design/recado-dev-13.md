# Recado nº 13 (liberado pelo autor, 2026-11-02) — o tom adulto nas duas faces, onde o Mestre lê

> O autor (02/11), no chat do Designer: "tá faltando ponteiros pro Mestre sobre o contrato que deveria
> estar em Agents, tom adulto é invariável e ele não leu, aparentemente não sabia. Agora ele já se
> ajustou, mas pode se perder de uma sessão a outra." Depois: "coloque mais coisas, porque tem a
> questão de morte, escravidão, que tudo isso faz parte do mundo também. O lado pior do mundo… o
> próprio [Mushoku Tensei] também é regado de ecchi, e também descrições que façam sentido para a
> personagem ou NPC criada… isso é regra inviolável, senão o mundo não fica adulto." E: "make it
> better".
> No chat do Mestre da dante (Codex): "não foi dito as descrições adultas que está escrito… não dava
> pro personagem ver como é o corpo de cada, se é gorda, forte, seios que acompanham o formato do
> corpo".

## Medida (dante_silbern, 42 turnos narrados; config.content com os 3 temas em `present`)

**1. O Mestre não lê a regra.**
- O log do Codex mostra o que ele abriu ao retomar e nos turnos T047–T050: as skills, o cursor, o
  `gm/turn.md`, a cena, o caderno, a `narration.md`, a `gm_conduct.md`, a `oracle.md` e os preços.
  O `content.md` não foi aberto nenhuma vez até o autor pedir.
- O `AGENTS.md` §3 manda ler as regras "sob demanda". O §13, que todo agente recebe em todo chat,
  trata o conteúdo só como **limite**.
- A regra positiva mora só no `content.md` §2: o registro é "ÚNICO e não tem nível", o mundo aparece
  "SEM o jogador pedir", e campanha limpa é violação (M13).

**2. O lado pior do mundo sumiu.**
- Nos 42 turnos narrados há **0 escravidão, 0 bordel, 0 fome ou mendigo**, 1 morte e 1 crime, todos
  medidos na prosa. Ars é a capital de Asura, e o cânone dá quem carrega a escravidão ali
  (`cult_escravidao`: "Asura: serviçal com dívida impagável"; o tráfico de crianças bestiais para
  salões nobres).
- **O aviso que existe foi desarmado.** O `🌑 Mundo limpo` (`rules/narration.json#clean_world`, 20
  cenas) disparou, e o Mestre gravou no T000028 o `theme_skip` "nenhum agente ou situação presente
  carrega esse tema nesta conversa familiar" para a escravidão e para a tragédia. O skip **zera** o
  contador, e o tema ganhou mais 20 cenas. Hoje o contador está em 19.
- O motivo é genérico (vale para qualquer cena sem o tema), e a válvula vira saída.

**3. O corpo não está na ficha.**
- O `content.md` §2 diz "ficha de NPC apresenta o físico completo na primeira aparição (corpo,
  proporção, como a roupa assenta)".
- Na dante, só 3 de 6 NPCs adultos humanoides com ficha conferida têm compleição na `appearance`
  ("Homem adulto de cabelo castanho curto com fios grisalhos"; "Recepcionista adulta de cabelo
  castanho preso"). Na klein, são 14 de 19.
- O engine só cobra o corpo na nudez (`BODY_UNDESCRIBED`, `BODY_SHOWN`). O retrato vestido não tem
  campo próprio, e o Mestre o escreve em meia linha.

**4. O ajuste se perde.**
- O Codex respondeu no OOC "reli a regra… vou conduzir a cena com esse entendimento" e "foi uma
  falha minha", mas não gravou nada. O chat novo começa sem isso.

**5. O recap e o índice não ajudam.**
- O `⚙️ CONFIG` do recap omite o `config.content`.
- `engine rules "tom adulto"` devolve os passos de criação. A linha do `index.json` aponta para o §1
  do `content.md` (limites), não para o §2.

**Causa:** a regra mora num arquivo lido só quando o Mestre se lembra dele. A válvula do 🌑 aceita
qualquer motivo, e o corpo vestido não tem campo. A correção é pôr a regra nos pontos de uso: o
contrato, que vai em todo chat; o recap, em toda retomada; a ficha, na primeira aparição; e o aviso,
quando o tema some. Isso não aumenta a leitura por turno.

## 1. `AGENTS.md` §13, o parágrafo **Conteúdo** (texto pronto, +178 B; pede o teto)

Atual:
```
**Conteúdo** (`universes/mushoku_tensei/policies/content.md`): cena
íntima entre adultos (18+, corpo adulto) em beats, sem teto, nunca cortada
antes do limiar do ato; limite do modelo fica só no chat; qualquer conteúdo romântico, sensual ou sexual
**somente entre adultos** — **nunca** com menores, corpo infantil, raça de
aparência infantil, ou reencarnado em corpo de criança, sob nenhum
enquadramento (inviolável); o "não" de NPC é "não"; temas pesados com peso
e sem gratuidade.
```
Novo:
```
**Conteúdo** (`universes/mushoku_tensei/policies/content.md`): o tom é
adulto e não tem nível; o Mundo Pleno tem as duas faces: desejo, poligamia,
bordel e o ecchi da obra; morte, escravidão, crime e fome com peso, sem
sermão nem gratuidade. Tudo entra sem o jogador pedir (`config.content` só
aproxima ou afasta o tema pesado), e NPC adulto chega com o corpo da ficha
descrito. Cena
íntima de adultos (18+, corpo adulto) em beats, sem teto, nunca cortada
antes do limiar do ato; limite do modelo só no chat; romance,
sensualidade e sexo **só entre adultos**, **nunca** com menor, corpo
infantil, raça de aparência infantil ou reencarnado em corpo de criança,
sob enquadramento nenhum (inviolável); o "não" de NPC é "não".
```
Na lista "Agentes nunca", na mesma troca:

Atual:
```
9. dependem do histórico da conversa;
10. violam a política de conteúdo, sob qualquer enquadramento.
```
Novo:
```
9. dependem do histórico da conversa.
```

- **Saldo: +178 B.** O AGENTS passa de 15.438 para 15.616 B, acima do teto de 15.500 do
  `tests/test_project.py`; pede o teto em 15.650. O total de regras tem folga (179.878 de 180.210).
- Cortar mais custaria regra viva: o limiar do ato, o "não" de NPC e a lista de proibições são
  decisões do autor.
- O autor pediu "coloque mais coisas", e por isso o recado pede o teto em vez de cortar.
- Sai o item 10, que repete o parágrafo logo acima. Nenhum teste nem regra cita o "§13 item 10".
- **O Mundo Pleno** (autor, 02/11: "isso faz parte do Mundo Pleno"): `gm_conduct.md` §8 diz que "o
  mundo é sempre canônico e roda em profundidade total; só o PC tem diais". O tom adulto e o lado
  pior são a profundidade do mundo, não um dial.
- **Decisão do autor (02/11): o `absent` sai.** Era uma das três doses por tema do `config.content`
  (`present`, `background` ou `absent`; SM §8, Passo 0).
  - `present` põe o tema em cena; `background` o deixa na borda, como o rumor, o preço na tabuleta
    ou o carro que passa. As duas mudam só a distância da câmera, e por isso ficam.
  - O `absent` tirava o tema do mundo, o que é um dial no mundo e contraria o §8.
  - Quem não quer o tema em cena tem o `background`. A vida adulta e o registro não têm dose.
  - **Medido:** nenhuma campanha usa o `absent`; a dante, a klein e a demo estão com os três temas
    em `present`, e o `_template` não tem o bloco.

### 1-A. `universes/mushoku_tensei/policies/content.md` §2, a tabela (saldo −36 B)

Atual:
```
| `slavery` (escravidão) | `present` (em cena) · `background` (ao fundo) · `absent` |
| `violence` (violência gráfica) | `present` · `background` · `absent` |
| `tragedy` (perda, luto, morte de vínculos) | `present` · `background` · `absent` |
```
Novo:
```
| `slavery` (escravidão) | `present` (em cena) · `background` (ao fundo) |
| `violence` (violência gráfica) | `present` · `background` |
| `tragedy` (perda, luto, morte de vínculos) | `present` · `background` |
```

### 1-B. O validate recusa a dose fora da lista (engine)

- O valor de tema em `config.content.themes` fora de `present`/`background` é erro (`SCHEMA`), com a
  mensagem "Mundo Pleno: o tema pesado não sai do mundo; `background` o deixa na borda
  (gm_conduct.md §8)".
- Hoje não existe checagem desse campo, e um valor qualquer passa calado.
- **Teste:** `absent` reprova; `present` e `background` passam; campanha sem o bloco passa.
- O passo da sessão zero (`gm/character_creation.md`, onde cita `content.themes`) só oferece as duas
  doses. Se a skill ou o guia listarem o `absent` em outro lugar, sai junto.

## 2. O 🌑 não se desarma com motivo genérico (engine)

- **Hoje:** o `theme_skip` zera o contador (`engine/apply.py`, `_clean_world_lines`).
- **Pedido:** o skip **adia** o tema por `clean_world.skip_rearm` cenas (padrão 5) em vez de zerar
  o contador. Um segundo skip seguido do mesmo tema vira o aviso `THEME_SKIP_REPEAT`, que lista quem
  carrega o tema na cidade da cena (o `theme_carriers` já faz isso).
- Narrar o tema continua sendo a única coisa que zera o contador.
- **Por quê:** o skip existe para "o solar longe do mercado" (a decisão do autor de 23/10). Uma
  conversa familiar dentro de uma capital não é esse caso, e com o adiamento a cidade volta à
  cena em 5 cenas, não em 20.
- **Medida:** na dante, o skip do T000028 teria rearmado o aviso no T000033. O 🌑 teria disparado
  de novo no T000038 e, em Ars, no T000043 e no T000048. Nenhum desses é falso positivo: são
  turnos de cidade.
- **Fica igual** o "entra pela vontade de quem o carrega, nunca por cena solta" (causa antes de
  drama, BIBLIA §0). O aviso aponta quem carrega o tema; o Mestre decide pela vontade dessa pessoa.
- **Teste:** o skip não zera, o aviso volta depois de `skip_rearm` cenas, e o segundo skip
  seguido gera o `THEME_SKIP_REPEAT`.

## 3. O corpo vestido tem campo (engine e ficha)

- **Pedido:** `profile.build` na ficha de NPC adulto humanoide: a compleição e a proporção que se
  veem vestido (por exemplo, "forte, ombros largos, seios médios, cintura marcada sob o cinto";
  "gordo, barriga redonda, braços grossos"). É diferente do `profile.body`, que é o corpo nu e é
  cobrado só na nudez.
- Na primeira aparição (o turno que tira o `stub` ou cria o NPC em cena): aviso `BUILD_MISSING`
  sem o campo.
- A auditoria de primeira aparição (`engine/narration.py`, a que já confere a `appearance`) passa a
  conferir o `build` também: a prosa usa o que a ficha diz.
- O Mestre escreve uma linha uma vez, por NPC, e nada por turno.
- **Por que um campo e não uma palavra na prosa:** "medir por palavra induz a enfiar a palavra"
  (decisão do autor, 23/10). O campo é a ficha, a prosa a usa, e a auditoria só confere uma contra
  a outra.
- **Teste:** NPC adulto novo em cena sem `build` gera o aviso; com `build`, não; esboço (`stub`),
  criança e criatura não são cobrados.

## 4. O recap leva o tom (engine)

- Uma linha logo abaixo do `⚙️ CONFIG`, por exemplo:
  `🔞 tom adulto, sem nível (content.md §2) · escravidão=present (19 cenas sem) · violência=present
  (5) · tragédia=present (19)`
- Os números vêm do `agent_state/world.json#turns_since_theme`.
- São uns 120 bytes por retomada e nada por turno. Sem `config.content`, mostra só o ponteiro do
  tom.
- **Teste:** o recap com `config.content` mostra os temas e os contadores.

## 5. O índice acha o registro

Uma linha nova no `universes/mushoku_tensei/rules/index.json`:
```
{"when": "tom adulto, registro, noitada, taverna, bordel, poligamia, ecchi, descrever corpo, compleição, sanitizar, campanha limpa, lado pior, escravidão, fome, crime", "see": ["policies/content.md §2", "policies/content.md §3", "rules/narration.json#clean_world"]}
```
- **Teste:** `engine rules "tom adulto"`, `"bordel"` e `"escravidão"` acham o `content.md §2`.

## Simulação (o DEV joga numa cópia da dante)

Um turno no Candeeiro, com o contador da escravidão em 19:
- o 🌑 aparece e aponta quem carrega o tema em Ars;
- o `theme_skip` "conversa na taverna" adia o tema por 5 cenas e não zera o contador;
- a Mira e a Lina sem `build` geram o `BUILD_MISSING`;
- o recap mostra a linha 🔞.

## OOC para a dante (depois da leva)

- O tom adulto agora está no AGENTS §13 e no recap. Não vai para o DNA nem para o caderno.
- Um turno meta completa o `profile.build` dos NPCs adultos já vistos: Lina, Mira, as duas da
  taverna, Helga, Albrecht e Otto.
- Sem `/retcon` de narração.
