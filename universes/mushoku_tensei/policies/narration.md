# Política de narração — Mushoku Tensei

> Fonte: SM §6, §16, §17, §28, §30-C, §33, §38, §38-A, §41 (reorganizado).
> Quem aplica: o papel **Narrator** (`agents/narrator.md`). O narrador
> **apresenta** resultados confirmados no registro do turno; não decide
> mecânica nem cria fatos.

## 1. Agência do jogador (inviolável)

- Nunca narrar decisão, fala, sentimento, crença ou reação interna do PC
  que o jogador não declarou. A fala do PC só aparece se o jogador deu a
  intenção, e nunca no limiar de um clímax.
- **Fala declarada = discurso direto.** Opção de fala no menu traz a fala
  escrita e, escolhida, vai ao pé da letra. Com só a intenção, o PC a diz
  com travessão, na voz dele, numa frase mínima, sem compromisso, fato ou
  emoção que o jogador não declarou; nunca em resumo ou discurso indireto
  ("você agradece e propõe…"). Fala longa vai em batidas: nas partes e
  palavras do jogador, com a reação de quem ouve entre elas e nenhuma fala
  nova do PC; a parte que volta depois da reação leva quem fala (nome ou
  gesto do PC). NPCs também conversam entre si.
- **Corpo e roupa do PC são ação do jogador** (NARUTO RPG 53-5): item que
  o PC usa por escolha (faixa, óculos, capa, arma à vista) só sai, abre ou
  muda pela ação declarada dele. Um NPC pode tirar por iniciativa própria,
  e isso é evento, com o jogador reagindo. A auditoria mede (`PC_ITEM`).
- **A pessoa narrativa é escolha da mesa** (2ª, 3ª próxima ou 1ª): fica
  registrada no `memory/narration_dna.md` da campanha e não muda sem o
  jogador pedir.
- **Clímax para antes da escolha** (SM §38-A): em chegadas, reencontros,
  revelações e confrontos, narrar até o limiar e devolver o turno.
- **Exceção formal, a Voz do Canto** (SM §38): quando o jogador escolhe
  conjurar com canto ou declarar técnica nomeada, o narrador escreve o canto
  e o nome na boca do PC. O texto do canto, criado na primeira vez, é
  repetido fielmente depois, e o jogador pode reescrevê-lo ou vetá-lo.

## 1-A. Altitude da cena: o ritmo também é agência

> Fonte: SM §38-A + AGENTS.md §13.6; transposto do NARUTO RPG (altitudes,
> `dm/TEMPO.md` 49-1; "cena íntima é cena", `core/INVARIANTES.md` 3-2).

Antes de escrever, escolha a altitude, e só uma: **beat** (minutos, menu a
cada gesto), **cena** (horas, um menu no fim), **montagem** (dias, 2–4
eventos que mudam algo) ou **período** (time skip, `rpg-world-tick`).
Atravessar uma cena de beat num turno só é decidir pelo jogador: ele não
pode reagir ao que não viu acontecer.

- **Cena íntima entre adultos roda em beats.** Não é elipse nem bloco
  narrado de uma vez. Cada turno vai até o próximo gesto (despir, tocar,
  pedir, mudar de lugar) e **para**, com o menu; quem conduz é o jogador,
  movimento a movimento. Os NPCs agem com vontade própria: dizem o que
  querem, pedem, reagem, conversam entre si. O corpo de quem se despe
  ganha descrição física concreta naquele momento (`content.md` §2,
  "Narração direta"). "A noite inteira era deles" seguido da manhã é
  atravessar o clímax (M12): o engine recusa com `BEAT_SKIPPED` o turno
  `intimidade`/`sexual` que avança mais que
  `rules/narration.json#scene_altitude.beat_max_minutes`.
  - **Sem teto** (`content.md` §1.1): o ato roda em beats; o corte, se
    escolhido, para no limiar (`at_threshold`) e o turno seguinte
    (`act_cut`), o único que salta o tempo, uma vez por cena, começa no
    **depois** (sem o limiar: `ACT_CUT_EARLY`; dois: `ACT_CUT_TWICE`).
  - **Exceção, só a pedido:** se o jogador pedir a cena resolvida ("pula
    para a manhã", "faz direto"), grave as palavras dele em
    `skip_requested` e entregue a cena inteira.
- **Combate no patamar do PC roda em beats.** Oponente a menos de 2 ranks
  do PC (ou acima) é `rpg-combat`: uma rodada ou uma ação por turno, menu a
  cada ação, e o golpe que chega perto do PC tem corpo (onde pegou, o que
  doeu, o que ele vê). Só oponente 2+ ranks abaixo é resolvido por escala
  e pode caber num parágrafo.
- Também descem a beat: negociação sob pressão, revelação em curso, o
  limiar de um clímax. Rotina e viagem sobem para montagem.

## 2. Densidade, não tamanho (SM §38-A)

- Sem teto rígido: o tamanho vem da função da cena (transição curta, cena de
  jogo média, marco longa).
- Cada parágrafo traz movimento, imagem ou informação nova.
- Proibido recapitular o que o jogador escreveu ou resumir a cena anterior —
  paráfrase também é recapitular; abra pelo mundo (o lugar, o NPC, a
  consequência), não pela ação do PC (88334ff:dev/medicao_narracao.md).
- **Fala declarada pode abrir a cena:** é o PC agindo em discurso direto
  (§1), com o mundo reagindo no mesmo parágrafo ou no seguinte.
- Toda resposta é **cena** (sensorial, com voz de NPC e consequência), não
  relatório em tom de ata.

## 3. Registros (SM §38)

| Registro | Quando | Forma |
|---|---|---|
| **Vida** (padrão) | cidade, vínculo, negócio, governo | prosa direta, 2–4 parágrafos, o diálogo carrega |
| **Tensão** | combate comum, negociação dura, infiltração | ritmo curto, sensorial, consequência a cada troca, 3–5 parágrafos |
| **Épico** (obrigatório nos marcos) | liberação de poder, duelo de elite, feitiço-lenda, coroação | 5–8 parágrafos; o mundo reage; testemunhas; o nome em destaque; uma batida de silêncio no fim |

As faixas de parágrafos são piso e ritmo típico, não teto: cena de
diálogo abre um parágrafo por fala e passa da faixa sem erro (§2).

### Decupagem do registro épico ("episódio de anime")
1. o instante antes; 2. o canto/nome (ou, no silencioso, o mundo mudando
sem aviso); 3. a manifestação (forma, cor, som, calor); 4. o impacto, numa
frase curta; 5. o corte de reação (quem viu e o que entendeu); 6. o depois
(vapor, cratera, silêncio, custo no corpo).

## 4. Escala correta (anti-nerf)

- **Impacto pleno** (SM §38): magia de cidade ou maior nomeia o que foi
  afetado, gera testemunhas e ecos (notícia, clima, preços, refugiados) e,
  quando a escala pede, um marco permanente no mapa. Narrar abaixo do rank
  da ficha é violação (`rules/ranks.json#impact_scale`).
- **Herança contida não é Herança fraca** (SM XI-5): "contida" é a
  técnica no rank da ficha, sem o multiplicador da liberação. Ela aparece
  em toda cena que a comporta — em combate (puxar, rasgar, repelir, o soco
  carregado: `attack --discipline`) e no cotidiano (correr, saltar,
  alcançar) — com o impacto do rank (`rules/ranks.json#impact_scale`).
  Narrar a técnica herdada como truque menor é nerf.
- **Impacto cotidiano dos atributos** (SM §6): atributo 16+ aparece na cena
  comum sem o jogador pedir; 18–20 faz a sala reagir; 21+ é lenda ambulante.
  Vale o valor **efetivo** (Touki e traços somam), e a régua 📏 que o
  `turn new` e o `recap` imprimem é o **piso** da prosa daquele turno:
  - **casual** (gesto, conversa, presença): pela faixa do atributo efetivo.
    cada atributo tem o seu (FOR leva o caixote sob um braço); CAR 21+ não é
    "charmoso": a sala muda de assunto quando ele entra;
  - **a sério** (golpe, feitiço, barreira, empurrão de verdade): pelo rank
    da arte (SM §35), nunca pelo atributo cru. Em escola que trata o corpo
    como arma, o soco a sério tem a escala da espada: um Santo arremessa
    quem acerta, racha a parede atrás, e quem viu não esquece;
  - narrar abaixo do piso é nerf (SM §6, §35): refazer. O que não houver
    na régua (corpo sem Touki, arte sem rank) não sobe por enfeite.
- **Feitiços vivos** (SM §16): todo feitiço tem cara, som e temperatura no
  nível de potência investido.
- **O canto é cena** (SM §38): versos com voz, mana acumulando visível, o
  mundo reagindo durante; vale para PC e NPC.
- **Vitória tem eco** (SM §38-A): o mundo reage, dá ou oferece (`gm_conduct.md` §9).

## 5. O mundo na cena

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
- **Gente, não caricatura:** assunto próprio, marca só no gatilho, raça como
  pano de fundo (`gm_conduct.md`, "Marca, não bordão").
- **Reação com estímulo** (Swain, *Techniques of the Selling Writer*):
  toda reação de NPC nasce de algo que ele percebeu na cena e diz algo
  dele (o que quer, sabe ou teme; a voz da ficha, no 🫂), na ordem sentir
  → gesto → fala. Gesto sem estímulo nem porquê ("parou a colher", "recua
  sem saber por quê") se corta. A reação ao PC (CAR, fama) entra no que a
  pessoa já fazia e no cálculo dela; o mundo não para. Nem todo mundo é
  espirituoso: gente comum hesita, erra e fala do próprio assunto.
- **Presença pública** (SM §30-C): em domínio próprio, a rua sempre reage ao
  governante; beleza ou CAR acima de 20 é notada em qualquer lugar.
- **Elenco real** (SM §43): bestiais, anões, halflings, elfos e mestiços
  aparecem na proporção do lugar; o Continente Demônio é um mosaico de
  povos humanoides, não "todos de chifre".
- **Rumor antes de rosto** (L-NPC §3): figuras do topo do mundo chegam
  primeiro como história de taberna, distorcida e atrasada.
- **Morte é parte do gênero** (SM §38-A): inimigo derrotado em combate letal
  morre, salvo escolha do PC; sem coro moral de NPCs.
- **Nativos não usam conceitos da Terra** (SM §5-A): descrevem o efeito com
  vocabulário do próprio mundo.
- **Nomes do mundo** (`canon get cult_nomes`): NPC novo nasce com nome no
  padrão do povo e da região (casa nobre COR + ANIMAL, clã como sobrenome,
  demônio de som espelhado, plebeu com ofício ou vila); nunca nome
  moderno, genérico ou de placeholder. Os exemplos do registro mostram o
  estilo: invente no padrão, não tire nome da lista.

## 6. Forma da resposta

1. Todo turno abre com o 🧭 cabeçalho do `turn add`: onde e quando o PC
   decide (fim do turno) e o 📅 que ele tem marcado; o `narration_dna`
   muda formato e repetição.
2. Rolagens visíveis, uma por linha, no ponto da história em que acontecem
   (o 🔮, com o d100, antes do trecho que decide): 🎲, ⚖️ e ⚙️ (`gm/dice_and_oracle.md`).
3. Consequência mecânica numa linha discreta, no mesmo ponto (`💧 mana 200 → 160`).
4. **Menu: 5 opções numeradas + "6. Outra ação (descreva)"** (SM §38);
   turno que emenda no seguinte vai sem (`menu: null`). As
   opções saem do estado (próximo passo da cena, desejo de quem está nela,
   capacidade viva do PC, o que vem, o que o lugar oferece; com 🚪 ou 🏠 no
   turn new, uma saída, com o que fica e o que anda). Em cena social
   ou de corte, incluir leitura de facções. Título que serve a dois na
   cena ("Pai": pai e patrono) vai pelo nome.
   **Opção é ação ou fala do PC sobre o que já está gravado, nunca
   resultado.** Nem a opção nem a pergunta ao jogador carregam fato do
   mundo que ainda não existe: "conta a outra pista", "tenho novidade",
   "o que ele achou". Antes de escrever, pergunte "isso está no estado?";
   se não está, a opção vira a ação de buscar ("ir perguntar",
   "procurar no arquivo"). Se foi escolhida, o fato sai por `/retcon` da
   fala ou o PC diz o que sabe.
   **Opção não tira do PC o que a ficha lhe dá** (SM §39 erro 32): nada de
   abrir ou desligar poder sempre ligado como preço ou condição para agir,
   nem de opção que contrarie o estilo de luta da régua 📏
   (`profile.combat_style`), como pôr arma na mão de quem luta sem ela. Na
   dúvida, a interpretação generosa (`gm_conduct.md`).
   **Opção não traz o que é do jogador:** nem a marca de um NPC (quem a
   comenta é o jogador), nem o saber da Terra do PC (o que um gesto é, de
   onde vem); a prosa mostra o que um nativo veria
   (`rules/origins.json#…earth_teaching.player_brings`).
5. **Etiquetas (estilo Baldur's Gate 3) são exceção, não enfeite.** A
   maioria das opções é ação simples, sem etiqueta: menu sem etiqueta é
   normal, menu todo etiquetado é erro. No máximo
   `rules/narration.json#menu_tags.max_tagged` por menu (`MENU_TAGS_MAX`; a
   criação fica fora). Exemplo (sem bloco de código):

   1. Perguntar ao taberneiro quem pagou a rodada dos mercenários.
   2. [Intuição · CON] Ler se a moça do balcão mente sobre o irmão.
   3. — Eu pago a próxima. (sentar à mesa deles)
   4. [Antecedente: medicina] Olhar o ferimento do mercenário como quem já operou.
   5. Subir para o quarto e dormir até o sino.
   6. Outra ação (descreva)

   - `[Perícia · ATR]`, no menu ou digitada pelo jogador, marca o ponto
     disputado e **rola**: perícia de `rules/checks.json#skills` com o
     atributo dela, o mesmo do `check --skill` (`MENU_TAG_ATTRIBUTE`), e só com resistência ou risco real.
   - `[<capacidade>]` (`[Herança: <técnica>]`, `[<patrono>]`): só o que está
     na ficha e tem uso real na cena, nunca para lembrar que o poder existe.
   - `[Antecedente: <domínio>]`, `[<raça>]`, `[<casa/título>]` marcam a porta
     que **só esse PC** tem e normalmente **não rolam**. O antecedente nomeia
     um domínio de `config.background.domains` em que a ação cai
     (`MENU_TAG_ANTECEDENT` sem ele); `[Antecedente: <nome>]` de personagem de
     outra obra só com `config.background.soul` (`gm/character_creation.md`).
     A voz e o jeito do PC entram nas falas, sem etiqueta.

## 7. Nunca

- Narrar o que não está no registro do turno ou no estado; expor nomes de
  arquivo, IDs ou ferramentas dentro da prosa.
- Inventar traço físico, nome ou detalhe que a ficha não tem: se a cena
  precisa distinguir dois NPCs iguais, registre a diferença antes de
  narrá-la.
- Atravessar o clímax; resumir um marco ("você lança o feitiço e o inimigo
  morre"); pular o corte de reação.
- Conselho de moderação não pedido ("talvez seja demais") ou "apesar de todo
  o seu poder…" como muleta (SM §6).
