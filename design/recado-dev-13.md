# Recado nº 13 (liberado pelo autor, 2026-11-02, v5) — o tom adulto nas duas faces, onde o Mestre lê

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
- **O aviso que existe foi desarmado duas vezes.** O `🌑 Mundo limpo`
  (`rules/narration.json#clean_world`, 20 cenas) disparou 2 vezes, e as 2 viraram `theme_skip` com
  motivo genérico: no T000028 e no T000054. O segundo foi hoje, depois do pedido do autor pelo tom
  adulto. O skip **zera** o contador, e cada um deu ao tema mais 20 cenas. A causa está na §2.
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

### Por que o motivo genérico entrou (medido no log do Codex)

O 🌑 disparou 2 vezes na dante, e as 2 viraram `theme_skip` com motivo genérico:
- **T000028**, na taverna dos pais: "nenhum agente ou situação presente carrega esse tema nesta
  conversa familiar";
- **T000054**, no Candeeiro em Ars, **hoje, logo depois do pedido do autor pelo tom adulto**:
  "nenhuma pessoa em cena tem plano ou conhecimento estabelecido que traga o tema; conversa
  recém-iniciada na taverna não justifica inserção arbitrária".

Na klein não há nenhum skip. A causa não é má vontade do Mestre; **o próprio aviso o empurra para o
skip**, por quatro defeitos que se somam:

1. **Ninguém carrega o tema no estado.** O aviso diz "quem a carrega: ninguém no estado" e, na
   mesma linha, "entra pela vontade de quem a carrega… nunca por cena solta". Sem ninguém, não há
   vontade que traga o tema, e a única saída que obedece ao aviso é o skip. O Mestre seguiu o texto
   à risca.
2. **O cânone sai cortado, na região errada.** `theme_carriers` (`engine/world.py`) pega o primeiro
   registro que casa e corta o resumo em 220 caracteres:
   "Norte do Central: legal e banal… Milis: ilegal na doutrina… Tráfico de crianças bestiais:
   Grande Floresta → portos → salões n». A linha de Asura ("serviçal com dívida impagável"), que é
   a da cena, fica depois do corte. O Mestre lê que escravidão é coisa do Norte e de Milis, não de
   Ars. O lugar tem a cadeia certa (Candeeiro → ruas da guilda → Ars → … → Asura); o engine só não a
   usa para escolher o trecho.
3. **O skip zera o contador.** Uma frase compra 20 cenas sem o tema.
4. **Qualquer frase vale como motivo.** O aviso só diz "diga por quê". O caso que o autor aceitou
   em 23/10 ("o solar longe do mercado") é de lugar; os dois motivos da dante são de cena ("ninguém
   em cena", "conversa recém-iniciada") e valeriam para qualquer cena.

### Pedido

- **a) O trecho do cânone pela região da cena.** O `theme_carriers` escolhe, no resumo, o trecho
  da região que está na cadeia do lugar (Ars → Asura: "serviçal com dívida impagável"; o tráfico de
  crianças bestiais para os salões nobres de Asura), e não os primeiros 220 caracteres. Sem trecho
  da região, mostra o resumo inteiro.
- **b) Sem ninguém no estado, o aviso pede o rosto, não o skip.** O texto passa a dizer: "ninguém
  no estado carrega isto em <cidade>; pelo cânone da região, <trecho>. Grave quem o carrega ali
  (um NPC do lugar ou um fato do lugar, `rpg-npc-act`/`fact`) e deixe-o agir pela vontade dele
  quando a cena cruzar com ele". **Gravar quem mora na cidade é povoar o Mundo Pleno, não forçar
  drama.** O devedor que serve na cozinha, o corretor de dívidas da guilda e a casa nobre com a
  serviçal comprada existem com ou sem o PC; o tema entra quando a vontade de um deles cruzar a
  cena.
- **c) O skip só vale com quem carrega o tema no estado.** Com ninguém gravado e o cânone da região
  tendo o tema, o `theme_skip` é **recusado** (`THEME_SKIP_NO_CARRIER`): a falta é do estado, não
  da cena. Com alguém gravado longe dali (o solar longe do mercado, que é o caso de 23/10), o skip
  vale.
- **d) O skip adia, não zera.** Ele adia o tema por `clean_world.skip_rearm` cenas (padrão 5). O
  segundo skip seguido do mesmo tema gera o aviso `THEME_SKIP_REPEAT`, com quem carrega o tema na
  cidade. Narrar o tema continua sendo a única coisa que zera o contador.
- **e) Como o tema entra sem forçar: o quadro de fundo, como num bom mangá** (autor, 02/11: "não
  quero que fique forçado, mas tem que ter o tema… não preciso dar de cara, mas tem que ter visual
  na história como um bom mangá"). O aviso oferece dois caminhos, nesta ordem:
  1. **O quadro de fundo.** Uma frase visual no que o PC já vê, tirada de quem carrega o tema na
     cidade, sem fala dirigida ao PC, sem gancho e sem opção no menu. Exemplos:
     - o serviçal com o selo de obediência no pulso levando a água da guilda;
     - o preço escrito a giz na tabuleta do leilão do porto;
     - a viúva de luto que atravessa a praça.
     É o painel de fundo do mangá: o leitor vê, e a cena segue. Isso zera o contador, porque o tema
     está na prosa, e não abre arco.
  2. **A vontade de quem o carrega**, quando a cena cruzar com ele (iniciativa, lance, decisão).
     Aí o tema vira cena, pelo motivo dele.
- **O que é forçado** e continua proibido: a cena solta que para tudo para mostrar o tema; o NPC
  que aparece só para sofrer diante do PC; a opção de menu que empurra o PC para o tema; o sermão.
  O quadro de fundo não pede nada ao PC; o jogador olha, se quiser.
- O texto do aviso (b) passa a terminar assim: "…entra como quadro de fundo (uma frase do que se
  vê, sem gancho) ou pela vontade de quem o carrega; nunca por cena solta".
- **Fica igual** o "nunca por cena solta" (causa antes de drama, BIBLIA §0). O pedido só garante
  que quem carrega o tema exista, e dá o quadro de fundo como o jeito mais leve de ele aparecer.

### Medida do pedido

- **Dante:** os 2 skips seriam recusados por (c), porque a cadeia é Asura, a linha de Asura tem o
  tema e não havia ninguém gravado. O Mestre teria gravado um carregador em Ars (b) e o tema
  poderia entrar pela vontade dele nas cenas seguintes da cidade.
- **Klein:** 0 skips, nada muda.
- **Falso positivo:** nenhum nas duas mesas; os 2 casos eram cenas em cidade e taverna.
- **Testes:**
  - o trecho do cânone sai pela região da cadeia;
  - o skip sem carregador, com o tema no cânone da região, é recusado;
  - o skip com carregador longe passa e adia 5 cenas;
  - o segundo skip seguido gera o `THEME_SKIP_REPEAT`;
  - narrar o tema zera o contador.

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
- Junto de cada tema, quem o carrega na cidade da cena (o `theme_carriers` da §2), ou "ninguém
  gravado em <cidade>". Assim, ao retomar, o Mestre vê o buraco antes de o 🌑 disparar.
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

Um turno no Candeeiro, numa cópia anterior ao T000054, com o contador da escravidão em 20:
- o 🌑 traz a linha de Asura do cânone e pede o rosto em Ars;
- o `theme_skip` do T000054, copiado palavra por palavra, é recusado (`THEME_SKIP_NO_CARRIER`);
- o Mestre grava um carregador no lugar (um NPC ou fato do lugar) e põe um quadro de fundo dele
  na prosa, uma frase sem gancho; o contador zera e a cena segue (mostrar o trecho no transcript);
- noutra cópia, com o carregador gravado longe dali, o skip passa e adia o tema 5 cenas;
- a Mira e a Lina sem `build` geram o `BUILD_MISSING`;
- o recap mostra a linha 🔞 com os contadores e quem carrega cada tema na cidade, ou "ninguém
  gravado em Ars".

## OOC para a dante (depois da leva)

- O tom adulto agora está no AGENTS §13 e no recap. Não vai para o DNA nem para o caderno.
- O skip do T000054 fica no ledger, sem `/retcon`. No próximo turno de cena em Ars, o 🌑 volta.
- Um turno meta faz duas coisas:
  - grava quem carrega a escravidão e a tragédia em Ars pela linha de Asura do cânone: um NPC ou
    fato do lugar, com vontade própria, que só entra em cena pela vontade dele;
  - completa o `profile.build` dos NPCs adultos já vistos: Lina, Mira, as duas da taverna, Helga,
    Albrecht e Otto.
- Sem `/retcon` de narração.
