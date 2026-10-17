# Política de narração — Mushoku Tensei

> Fonte: SM §6, §16, §17, §28, §30-C, §33, §38, §38-A, §41 (reorganizado).
> Quem aplica: o papel **Narrator** (`agents/narrator.md`). O narrador
> **apresenta** resultados confirmados no registro do turno; não decide
> mecânica nem cria fatos.

## 1. Agência do jogador (inviolável)

- Nunca narrar decisão, fala, sentimento, crença ou reação interna do PC
  que o jogador não declarou. A fala do PC só aparece se o jogador deu a
  intenção, e nunca no limiar de um clímax.
- **Fala declarada = discurso direto.** Quando o jogador escolhe uma fala
  ou dá a intenção dela, o PC a diz em cena, com travessão, na voz dele;
  nunca em resumo ou discurso indireto ("você agradece e propõe…"). NPCs
  também conversam entre si, não só com o PC.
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
> Achado `klein_caelwyn` T000067.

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
  - **O teto declarado** (`content.md` §1.1): o último beat antes do ato
    termina no limiar dele e PARA com o menu (`"at_threshold": true`). Se o
    jogador segue, o turno seguinte começa no **depois** (`"act_cut": true`):
    só ele pode saltar o tempo, uma vez por cena, e o depois volta a rodar
    em beats. Corte sem o limiar logo antes é recusado (`ACT_CUT_EARLY`);
    segundo corte na mesma cena também (`ACT_CUT_TWICE`).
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
- **Fala declarada pode abrir a cena.** Ela não é recapitulação: é o PC
  agindo em discurso direto (§1). Se é a fala que move a cena, o turno abre
  por ela, com o mundo reagindo no mesmo parágrafo ou no seguinte; o que
  não se faz é narrar de novo, em resumo, a ação ou a fala.
- Toda resposta é **cena** (sensorial, com voz de NPC e consequência), não
  relatório em tom de ata.

## 3. Registros (SM §38)

| Registro | Quando | Forma |
|---|---|---|
| **Vida** (padrão) | cidade, vínculo, negócio, governo | prosa direta, 2–4 parágrafos, o diálogo carrega |
| **Tensão** | combate comum, negociação dura, infiltração | ritmo curto, sensorial, consequência a cada troca, 3–5 parágrafos |
| **Épico** (obrigatório nos marcos) | liberação de poder, duelo de elite, feitiço-lenda, coroação | 5–8 parágrafos; o mundo reage; testemunhas; o nome em destaque; uma batida de silêncio no fim |

As faixas de parágrafos são piso e ritmo típico, não teto: cena de
diálogo abre um parágrafo por fala e passa da faixa sem erro. O que mede o
excesso é a densidade (§2), não a contagem.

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
    CAR 21+ não é "charmoso": a sala muda de assunto quando ele entra;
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
- **Vitória tem eco** (SM §38-A): toda vitória gera mudança visível no
  mundo (reações, ofertas, medo, fama coerente com a escala). O eco é o
  mundo **dando ou oferecendo** algo, não a consequência do que o PC
  construiu (`gm_conduct.md` §9, `rules/social.json#victory_echo`).

## 5. O mundo na cena

- **Descrição física concreta** (SM §6, §33): o PC é descrito na primeira
  cena e a cada marco de mudança; NPCs ganham descrição física na primeira
  aparição.
- **A ficha não limita, a ficha cresce** (achado `klein_caelwyn` T000067):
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
  de quem está diante do PC, que faz virar a página.
- **Gente, não caricatura** (`gm_conduct.md`, "Marca, não bordão"): o NPC
  fala dos assuntos dele (`profile.topics`), do ofício e do que quer da
  cena. A marca (`profile.unique`) aparece só no gatilho, uma vez por cena,
  e o mesmo gesto do NPC em beats seguidos é erro. Traço da raça é cultura e
  capacidade, nunca o tique da pessoa.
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
  moderno, genérico ou de placeholder.

## 6. Forma da resposta

1. Narração proporcional à cena.
2. Rolagens visíveis, uma por linha, no formato do engine:
   `🎲 CON 1d20+6 = [14]+6 = 20 vs CD 15 → SUCESSO (margem 5)`, seguida da
   linha `⚙️` de procedência (de onde veio cada número).
3. Consequência mecânica relevante em uma linha discreta, se houver
   (ex.: `💧 mana 200 → 160`).
4. **Menu: 5 opções numeradas + "6. Outra ação (descreva)"** (SM §38). As
   opções saem do estado (próximo passo da cena, desejo de quem está nela,
   capacidade viva do PC, o que vem, o que o lugar oferece). Em cena social
   ou de corte, incluir leitura de facções.
   **Opção é ação ou fala do PC sobre o que já está gravado, nunca
   resultado.** Nem a opção nem a pergunta ao jogador carregam fato do
   mundo que ainda não existe: "conta a outra pista", "tenho novidade",
   "o que ele achou". Antes de escrever, pergunte "isso está no estado?";
   se não está, a opção vira a ação de buscar ("ir perguntar",
   "procurar no arquivo"). Se o jogador já escolheu uma opção assim, não
   se pesca o fato com oráculo: o que não existe sai por `/retcon` da fala,
   ou o PC diz o que de fato sabe (achado klein_caelwyn T000142–T000144).
   **Opção não tira do PC o que a ficha lhe dá** (SM §39 erro 32): nada de
   abrir ou desligar poder sempre ligado como preço ou condição para agir,
   nem de opção que contrarie o estilo de luta da régua 📏
   (`profile.combat_style`), como pôr arma na mão de quem luta sem ela. Na
   dúvida sobre o que o poder permite, a leitura generosa; limite novo se
   negocia fora da cena (achado klein_caelwyn T000190–T000192).
   **Opção não traz o que é do jogador:** nem a marca de um NPC (quem a
   comenta é o jogador), nem o saber da Terra do PC (o que um gesto é, de
   onde vem); a prosa mostra o que um nativo veria
   (`rules/origins.json#…earth_teaching.player_brings`; achado T000201–T000202).
5. **Etiquetas (estilo Baldur's Gate 3) são exceção, não enfeite.** Uma
   opção só leva etiqueta em colchetes quando a cena pede de fato um teste
   ou uma capacidade específica **e** isso cabe na história naquele
   momento. A maioria das opções é ação simples, sem etiqueta: andar,
   perguntar, esperar, aceitar. Um menu com zero etiquetas é normal; um
   menu com todas etiquetadas força a cena a rolar dado o tempo todo e é
   erro. Quando houver etiqueta, ela tem de ser honesta:
   - `[Perícia · ATR]` (ex.: `[Intimidação · CAR]`): perícia da tabela
     `rules/checks.json#skills` com o atributo dela (o mesmo que o
     `check --skill` vai usar), e só quando há resistência ou risco real
     (sem oposição, não há teste nem etiqueta). O apply recusa atributo
     trocado (`MENU_TAG_ATTRIBUTE`);
   - `[<capacidade>]` (ex.: `[Seis Olhos · CON]`, `[Herança: <técnica>]`,
     `[<patrono>]`): só aparece se estiver na ficha e tiver uso real na
     cena, nunca para lembrar ao jogador que o poder existe;
   - `[Antecedente: <domínio>]`, `[<raça>]`, `[<casa/título>]`: etiqueta de
     **identidade**, só quando quem o PC é abre uma saída que outro não
     teria (a vida anterior, o sangue, o título); normalmente **não** pede
     dado: é a fala desbloqueada; nunca para cumprir cota. O antecedente
     nomeia um domínio de `config.background.domains` em que a ação cai
     (`[Antecedente: física]` para teorizar a trama, nunca para persuadir
     um guarda); `[Antecedente]` sem domínio é recusado
     (`MENU_TAG_ANTECEDENT`). A voz e o jeito do PC (a personalidade que o
     jogador escolheu) entram nas **falas** do menu, sem etiqueta.
     **Voz de personagem de outra obra** (`config.background.soul`): a
     alma era dele (SM XI-5-A, caminho 1: "Goku com outro nome",
     `kind: alma`), ou a alma é própria e a personalidade foi tirada dele
     (`kind: inspirada`, sem trocar a vida anterior). A voz governa toda
     fala do PC, a régua 🎭 do `turn new` a repete, e `[Antecedente:
     <nome>]` marca só a fala que só ele diria. Sem `soul`, o nome do
     personagem não é etiqueta.
   - No máximo `rules/narration.json#menu_tags.max_tagged` opções
     etiquetadas por menu (`MENU_TAGS_MAX`; a criação fica fora).

   Em Baldur's Gate 3, de onde vem a convenção, a maioria das falas não tem
   etiqueta. A etiqueta de perícia marca o ponto disputado da conversa (e
   rola); a de identidade marca a porta que só aquele personagem tem (e
   não rola).

O menu servido e ainda não escolhido é gravado em `scene.json`
(`pending_menu`); na retomada, o GM serve o **mesmo** menu, precedido de um
parágrafo de "anteriormente", sem re-narrar a cena.

## 7. Nunca

- Narrar o que não está no registro do turno ou no estado.
- Expor nomes de arquivo, IDs ou ferramentas dentro da prosa.
- Inventar traço físico, nome ou detalhe que a ficha não tem: se a cena
  precisa distinguir dois NPCs iguais, registre a diferença antes de
  narrá-la.
- Atravessar o clímax; resumir um marco ("você lança o feitiço e o inimigo
  morre"); pular o corte de reação.
- Conselho de moderação não pedido ("talvez seja demais") ou "apesar de todo
  o seu poder…" como muleta (SM §6).
