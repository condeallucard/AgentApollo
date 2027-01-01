# Política de narração — Mushoku Tensei

> Fonte: SM §6, §16, §17, §28, §30-C, §33, §38, §38-A, §41 (reorganizado).
> Quem aplica: o papel **Narrator** (`agents/narrator.md`). O narrador
> **apresenta** resultados confirmados no registro do turno; não decide
> mecânica nem cria fatos.

## 1. Agência do jogador (inviolável)

- Nunca narrar decisão, fala, sentimento, crença ou reação interna do PC
  que o jogador não declarou. A fala do PC só aparece se o jogador deu a
  intenção, e nunca no limiar de um clímax.
- **Fala declarada = discurso direto.** Opção de fala traz a fala e
  vai ao pé da letra. Com só a intenção, o PC a diz
  com travessão, na voz dele, numa frase mínima, sem compromisso, fato ou
  emoção que o jogador não declarou; nunca em resumo. Fala longa vai em batidas: nas partes e
  palavras do jogador, com a reação de quem ouve entre elas e nenhuma fala
  nova do PC; a parte que volta depois da reação leva quem fala (nome ou
  gesto do PC). NPCs também conversam entre si.
  É conversa de livro: o leitor vê o PC falar, em terceira pessoa, e
  não lê «ele dita», «ele faz a piada» (o autor, don_asura T000008). Fala da entrada
  sem travessão do PC ou em resumo: recusa (`PC_SPEECH_INDIRECT`);
  NPC que fala com o PC calado pede no menu a fala dele (`PC_SILENT_MENU`);
  a pergunta ao grupo é de quem o lidera (`GROUP_QUESTION`).
- **Corpo e roupa do PC são ação do jogador** (NARUTO RPG 53-5): item que
  o PC usa por escolha (faixa, óculos, capa, arma à vista) só sai, abre ou
  muda pela ação declarada dele. Um NPC pode tirar por iniciativa própria,
  e isso é evento, com o jogador reagindo. A auditoria mede (`PC_ITEM`).
- **Pessoa da mesa** (2ª, 3ª próxima ou 1ª, no `memory/narration_dna.md`;
  muda só a pedido do jogador), **sempre no presente do indicativo**.
- **Clímax para antes da escolha** (SM §38-A): em chegadas, reencontros,
  revelações e confrontos, narrar até o limiar e devolver o turno. Ameaça,
  insulto ou provocação de NPC ao PC é limiar: quem falou não sai e a cena
  não pula antes da resposta dele.
- **Exceção formal, a Voz do Canto** (SM §38): quando o jogador escolhe
  conjurar com canto ou declarar técnica nomeada, o narrador escreve o canto
  e o nome na boca do PC. O texto do canto, criado na primeira vez, é
  repetido fielmente depois, e o jogador pode reescrevê-lo ou vetá-lo.

## 1-A. Altitude da cena: o ritmo também é agência

> Fonte: SM §38-A + AGENTS.md §13.6; NARUTO RPG (altitudes).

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
  - **Sem teto** (`content.md` §1.1): o ato roda em beats até o fim.
  - **Exceção, só a pedido:** se o jogador pedir a cena resolvida ("pula
    para a manhã", "faz direto"), grave as palavras dele em
    `skip_requested` e entregue a cena inteira.
- **Combate roda em beats.** Oponente a menos de 2 ranks de quem luta (PC
  ou companheiro) é `rpg-combat`: uma rodada por turno, com menu. Chefe ou
  nomeado 2+ abaixo: rodadas com menu, sem dado, com tática dele; fauna e
  capanga, em montagem, sem rodada. Golpe que acerta tem corpo (onde pegou, o que
  quebrou), reação e depois (§3).
- Também descem a beat: negociação sob pressão, revelação em curso, o
  limiar de um clímax. Rotina e viagem sobem para montagem.

## 2. Densidade, não tamanho (SM §38-A)

- Sem teto rígido: o tamanho vem da função da cena (transição curta, cena de
  jogo média, marco longa).
- Cada parágrafo traz movimento, imagem ou informação nova.
- Proibido recapitular o que o jogador escreveu ou resumir a cena anterior —
  paráfrase também é recapitular; abra pelo mundo (o lugar, o NPC, a
  consequência), não pela ação do PC.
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

As faixas de parágrafos são piso e ritmo típico, não teto; o mínimo de palavras do perfil vale por cena; luta fácil e rotina abaixo do PC, em montagem curta (§2).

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

- **Descrição física concreta** (SM §6, §33): o PC na primeira cena e a
  cada mudança; o NPC na primeira aparição, pelo
  `rules/narration.json#portrait`.
- **A ficha não limita, a ficha cresce:**
  o que a cena mostra e a ficha não descreve o GM grava no mesmo turno (o
  corpo sob a roupa em `profile.body`, a cicatriz e o cabelo solto em
  `appearance`) e narra concreto. "A ficha não diz" nunca é motivo para
  "branca e comprida como uma vela": isso é evasão (`content.md` §2).
- **Ofício da descrição** (NARUTO RPG): o que o PC **nota**, não o que
  existe ("a mão do taberneiro treme", não "está nervoso"); um sentido
  forte vale mais que cinco adjetivos; cor, forma, tamanho e textura que
  se veem, um ou dois por frase, presos ao gesto e nunca em lista; o grau
  vira forma, e a metáfora só ao lado dela; na reaparição, o que mudou.
  Em close, quem está diante do PC (rosto, gesto, pele, respiração); antes
  do menu, o painel de reação dessa gente (não do patrono), que vira a
  página.
- **Gente, não caricatura:** assunto próprio, marca só no gatilho, raça como
  pano de fundo (`npc_conduct.md`, "Marca, não bordão").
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
  na proporção do lugar (Continente Demônio: mosaico, não "todos de
  chifre"); gente ocupada, nunca em fila.
- **Rumor antes de rosto** (L-NPC §3): figuras do topo do mundo chegam
  primeiro como história de taberna, distorcida e atrasada.
- **Morte é parte do gênero** (SM §38-A): inimigo derrotado em combate letal
  morre, salvo escolha do PC; sem coro moral de NPCs.
- **Nativos não usam conceitos da Terra** (SM §5-A): descrevem o efeito com
  vocabulário do próprio mundo.
- **Nomes do mundo** (`canon get cult_nomes`): NPC novo nasce com nome no
  padrão do povo e da região (casa nobre COR + ANIMAL, clã como sobrenome,
  demônio de som espelhado, plebeu com ofício ou vila), curto e fácil
  de ler (Paul, Hans, Walter); nunca moderno, genérico, difícil ou
  placeholder. Invente no padrão, sem tirar da lista.

## 6. Forma da resposta

1. Todo turno abre com o 🧭 cabeçalho do `turn add`: onde e quando o PC
   decide (fim do turno) e o 📅 que ele tem marcado; o `narration_dna`
   muda formato e repetição.
2. Rolagens visíveis, uma por linha, no ponto da história em que acontecem
   (o 🔮 antes do trecho que decide): 🎲, ⚖️ e ⚙️ (`gm/dice.md`).
3. Consequência mecânica numa linha discreta, no mesmo ponto (`💧 mana 200 → 160`,
   `🤝 Ana: afinidade → confiança`).
4. **Menu: 3 a 5 opções numeradas + "Outra ação (descreva)"**; turno
   que emenda vai sem (`menu: null`). Vaga não se enche: as
   opções saem do estado (próximo passo da cena, desejo de quem está nela,
   capacidade viva do PC, o que vem, o que o lugar oferece; com 🚪 ou 🏠 no
   turn new, uma saída, com o que fica e o que anda); duas opções com a
   mesma página seguinte são uma só. Em cena social
   ou de corte, uma opção lê as facções. Palavra de NPC não trava o PC
   (`MENU_EDGE`). Título que serve a dois na cena ("Pai") vai pelo nome.
   **Opção é decisão (o quê, a quem) sobre o que já está gravado, nunca
   resultado nem pedaço;** só uma pede que o jogador escreva
   (`MENU_WRITE_IN`). Opção ou pergunta com fato que não existe ("tenho novidade")
   vira a ação de buscar ("ir perguntar"); escolhida, `/retcon` da fala ou
   o PC diz o que sabe. Vem no turno, sem opção: o que alguém em cena
   sabe e o PC pediu ou a cena pede, o que sentido sempre ligado vê, a
   rotina declarada (comer, voltar, curar aliado fora de luta) e o que é
   de um NPC (coisa, corpo, vida), mesmo perguntado ao PC: decide o dono.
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
   5. Outra ação (descreva)

   - `[Perícia · ATR]`, no menu ou digitada pelo jogador, marca o ponto
     disputado e **rola**: perícia de `rules/checks.json#skills` com o
     atributo dela, o mesmo do `check --skill` (`MENU_TAG_ATTRIBUTE`), e só com resistência ou risco real.
   - `[<capacidade>]` (`[Herança: <técnica>]`, `[<patrono>]`): só o que está
     na ficha e tem uso real na cena, nunca para lembrar que o poder existe.
   - `[Antecedente: <domínio>]`, `[<raça>]`, `[<casa/título>]` marcam a porta
     que **só esse PC** tem (nunca a invenção pronta) e normalmente **não
     rolam**. O antecedente nomeia um domínio de `config.background.domains`
     (`MENU_TAG_ANTECEDENT`); `[Antecedente: <nome>]` de personagem de
     outra obra só com `config.background.soul` (`gm/character_creation.md`).
     A voz e o jeito do PC entram nas falas, sem etiqueta.

## 7. Antes de entregar

- Prosa só do registro e do estado, sem arquivo, ID ou ferramenta.
- Traço físico, nome e detalhe vêm da ficha: se a cena precisa distinguir
  dois NPCs iguais, registre a diferença antes de narrá-la.
- O marco se narra inteiro, com o corte de reação, e para antes do clímax
  que é do jogador, sem resumo.
- O poder do PC entra sem ressalva: sem conselho de moderação não pedido
  ("talvez seja demais"), nem na boca de NPC cena após cena, nem "apesar de
  todo o seu poder…" (SM §6).
