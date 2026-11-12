# OOC pendente do Dev (apagar quando o autor confirmar que colou)

> **12/11: a parte de campanha de todos os blocos abaixo o Dev já aplicou** (as mesas estavam paradas; pedido do autor).
> don_asura: T000045 (nomear), T000047–T000048 (desire_line, o tipo do fetiche da Flora pelo que a mesa mostrou, as marcas).
> dante_silbern: T000269 (o peito de Liesel e Irma pela régua, desire_line, as marcas). Falta só o dado do fetiche de quem
> nunca teve cena íntima (don: Cassandra, Clara, Hilda, Nessa; dante: Elin, Magda), que o engine rola na próxima cena com o
> PC, e então a desire_line dela. Os blocos ficam para o Mestre saber o que mudou; os comandos de conserto neles já não
> precisam ser rodados.

## don_asura: leva 142, o Fator Dragão no estágio 1 (por entregar ao autor; nada a aplicar)

```
OOC: Leva 142 no engine. Sem retcon de evento. Nada a aplicar agora.
Quando o Grande Sábio concluir a análise da carcaça do Dragão Vermelho ancião (no Estômago), o Don ganha o Fator Dragão no mesmo turno; o 📎 do turn new traz o cartão com o comando (campaigns/don_asura/gm/index.json; o traço pronto em gm/fator_dragao.json). A mesma análise acha os fragmentos do cristal-isca (pista R1 do fio do dragão).
Forma: o corpo dracônico quando ele quer, pela condição {"id": "forma", "source": "forma:fator_dragao"}; na forma, escamas (CA +4, o attack mostra a linha) e asas (+1 faixa de deslocamento); sai por op remove. Forma sem o traço: FORM_NO_TRAIT. Traço com source analise:<x> só do que o Don carrega ou viu: FACTOR_UNSEEN.
Siga a mesa de onde está; sirva o menu em aberto igual.
```

## don_asura: leva 141, nomear e a Genealogia da Alma (por entregar ao autor)

```
OOC: Leva 141 no engine. Sem retcon de evento. O Don agora nomeia, como no Tensura. O Dev já pôs o traço nomear na ficha dele no T000045; não refaça.
Nomear: quem aceita o nome entra em world/genealogy.json (head pc_don; named com {id, name, by, event, bond}; groups com {id, leader, count, kind, form, bond, event}). O aceite é a decisão do nomeado, pelo que ele sabe e quer, com consent: true (sem ela: NAME_UNWANTED); quem já tem nome precisa querer o novo. No mesmo turno o nomeado ganha um traço com source nome:pc_don e o ganho em mechanics (a forma nova é o nome do traço; a raça da ficha não muda), ou é GENEALOGY_MISMATCH.
Custo, laço pleno: 5 × o custo de feitiço do maior rank do nomeado (op inc pc_don stats.mana.current -N --reason nome:<id>). Passou da mana atual: o Don fica dormindo um dia (source nome:<id>). Passou da máxima: a parte que passou sai da máxima para sempre. Sem isso: NAME_COST. Em massa, pelas magículas do ar: bond ar, sem custo, laço fraco (sem fala à distância), grupo com o Don como líder.
Grupos: nomear o líder leva o povo dele; o grupo entra ou cresce só num evento do turno com o líder em actors (GENEALOGY_UNSEEN), com líder na árvore (GENEALOGY_ORPHAN). Quem do grupo fala com o Don ganha ficha pela regra dos anéis.
O laço é a lealdade: quem está na árvore discorda, opina e recusa, mas não age contra o Don; ficar hostil a ele é recusado (GENEALOGY_BETRAYAL). O turn new mostra 🌳 quem da árvore está em cena, e o recap a árvore resumida.
Siga a mesa de onde está; sirva o menu em aberto igual.
```

## don_asura: levas 138 a 140, o Sábio como no anime (entregue ao autor em 11/11)

```
OOC: Levas 138 a 140 no engine. Sem retcon de evento. O Grande Sábio agora é como no anime.
Forma: voz dentro da cabeça do Don, sem corpo nem lugar na cena. A janela da análise (o hexágono) aparece só às vezes: na análise grande, na evolução e na Pergunta Sim/Não importante. O Dev já gravou isso no T000043 (profile.appearance); não refaça. O turn new não traz mais a régua 🌌 dele, e ele saiu do aviso de quem fecha a cena.
Proativo: o turn new mostra «🧠 Grande Sábio fala agora, sem pedido» quando há gente nova que ele não analisou, técnica vista, dano no Don, alguém hostil em cena ou luta começando. Diga isso na prosa, com os rótulos dele: Informe:, Análise concluída:, Resposta:, Pergunta: … Sim / Não, Sugestão:, Confirmado., Negativo. Sem a fala dele, o apply recusa (SAGE_SILENT); para ele calar com motivo: set sage_quiet "<porquê>". Na cena íntima ele cala sozinho.
Fala do mundo, nunca da mesa: ficha, marco, estágio ou ancorado na fala dele são recusados (SAGE_META). Negue pelo motivo no mundo («Energia insuficiente para a evolução»).
Menu: não traga opção que pede a ele o que ele faz sozinho (analisar, ler, cruzar, avaliar, medir, reconhecer); é recusada (SAGE_MENU). Conversar com ele sobre outra coisa vale. Quando há algo a adquirir, a Pergunta Sim/Não dele vira opção.
Aprende tudo (leva 140; o Dev já ligou no traço grande_sabio do Don no T000044, não refaça): magia ou técnica que o Don vê entra na hora em abilities.heritage com anchor grande_sabio e stage total, sem treino; o 📖 do turn new diz isso, e o grimório com treino não vale para ele. A arte de quem ele viu (rank de espada ou de disciplina) sobe até a do visto com reason copia:<id>; de quem ele nunca viu é recusada (COPY_UNSEEN), acima do visto também (COPY_ABOVE). Resistência: o tipo de dano que fere o Don (corte, impacto, perfuração, fogo, água, vento, terra…) o attack grava sozinho e, dali em diante, ele fere pela metade; o Sábio diz «Informe: resistência a <tipo> adquirida». Veneno, doença, dor e controle você grava à mão, no turno em que feriram (set pc_don abilities.traits[id=grande_sabio].resisted …, stage resistencia); a Anulação só vem no Festival.
Siga a mesa de onde está; sirva o menu em aberto igual.
```

## don_asura: levas 133 a 137 juntas (entregue ao autor em 11/11)

```
OOC: Levas 133 a 137 no engine. Sem retcon de evento.
Pode travar: (1) o turn new recusa se um arquivo de estado foi mexido por fora do engine (STATE_EDITED_OUTSIDE); restaure do git e refaça com `fix`. (2) Toda NPC com temperamento precisa de profile.desire_line (como o temperamento aparece nela, concreto, sem contradizer a personalidade); a recusa TEMPERAMENT_LINE pede na cena com desejo. A Beatriz está em cena (libido_alta, sem desire_line): grave a dela pelo `fix` antes do próximo lote.
Correção pedida no OOC: `python3 -m engine fix don_asura --ooc "<pedido>" set npc_x profile.campo '"valor"'`, um comando só, nunca o JSON à mão. O que o engine não sabe fazer: `python3 -m engine ooc don_asura "<o que falta>"` e diga ao jogador a linha que ele devolve.
Desejo: o 🫂 agora diz o que o temperamento faz em cena (a exibicionista mostra o corpo de propósito, não só a roupa fina; a libido alta propõe e toca primeiro). A NPC que quer o PC mostra o desejo, explícito, na medida da guarda, e a decisão movida por ele leva --motive desejo; 3 decisões seguidas em cena com o PC sem ele avisam DESIRE_UNSHOWN. O tipo do fetiche agora sai do dado (profile.fetish_kind, uma prática real); a NPC de fetiche que ainda não o tem rola na próxima cena com o PC, e profile.fetish passa a ser o detalhe dela dentro do tipo (reescreva pelo `fix`; o PC não é fetiche). A que já teve cena íntima não rola: grave o tipo pelo que a mesa mostrou.
Leva 134: «do tamanho de uma cabeça de alfinete» numa marca de pele não conta mais como peito comparado a objeto (era o BODY_MISSING do T000033).
Levas 135 e 136: o 💞 rola de novo quando o vínculo com o PC sobe e nunca desce (as que só notam o Don rolam quando o vínculo chegar a 2); CAR 30+ dá 35% de quer. A NPC sem guarda que quer o PC recebe o aviso DESIRE_UNSHOWN já na 1ª decisão em cena com ele sem o desejo: o 🫂 traz a linha 💗 de direção, «age primeiro, sem esperar o PC», e é para seguir. profile.desire_only_pc: o desejo dela é só com o PC, com os outros a postura de sempre.
Já aplicado pelo Dev no T000036, não refaça: a Mila com o fetiche cheiro e obediência, desire_only_pc e a desire_line dela (com o Don, e só com ele, obcecada e sem freio: toma a iniciativa, se mostra do que sabe que ele gosta, seduz e provoca, toca primeiro, pede para ficar trancada com ele; com os outros, extremamente bem-educada); a Clara com desire_only_pc; a pinta da Beatriz «do tamanho de uma cabeça de alfinete». Falta a desire_line da Beatriz e das outras com temperamento: o engine cobra na cena com desejo.
Leva 137: o recap traz 🎯 «Como o autor joga, em toda mesa» (agents/author_profile.json): faça cada linha sem o jogador pedir. O nome da magia do PC sai na língua de profile.spell_language; depois do turno em andamento, grave a do Don: `python3 -m engine fix don_asura --ooc "o nome da magia em inglês, como em Tensura" set pc_don profile.spell_language '"inglês"'`.
Siga a mesa de onde está; sirva o menu em aberto igual.
```

## Mesas: leva 133 (desejo que aparece, sem JSON à mão; don_asura: no bloco acima; dante: por colar)

```
OOC: Leva 133 no engine. Sem retcon de evento. Pode travar: (1) o turn new recusa se um arquivo de estado foi mexido por fora do engine (STATE_EDITED_OUTSIDE); restaure do git e refaça com `fix`. (2) Toda NPC com temperamento precisa de profile.desire_line (como o temperamento aparece nela, concreto, sem contradizer a personalidade); a recusa TEMPERAMENT_LINE pede na cena com desejo: grave pelo `fix`.
Correção pedida no OOC: `python3 -m engine fix <c> --ooc "<pedido>" set npc_x profile.campo '"valor"'`, um comando só, nunca o JSON à mão. O que o engine não sabe fazer: `python3 -m engine ooc <c> "<o que falta>"` e diga ao jogador a linha que ele devolve.
Desejo: o 🫂 agora diz o que o temperamento faz em cena (a exibicionista mostra o corpo de propósito, não só a roupa fina; a libido alta propõe e toca primeiro). A NPC que quer o PC mostra o desejo, explícito, na medida da guarda, e a decisão movida por ele leva --motive desejo; 3 decisões seguidas em cena com o PC sem ele avisam DESIRE_UNSHOWN. O tipo do fetiche agora sai do dado (profile.fetish_kind, uma prática real); a NPC de fetiche que ainda não o tem rola na próxima cena com o PC, e profile.fetish passa a ser o detalhe dela dentro do tipo (reescreva pelo `fix`; o PC não é fetiche). A que já teve cena íntima não rola: grave o tipo pelo que a mesa mostrou.
Siga a mesa de onde está; sirva o menu em aberto igual.
```

## Mesas: marca de pele com tamanho e cor (achado da Beatriz, no main em 11/11; don_asura: entregue ao autor em 11/11; dante: por colar)

```
OOC: o engine mudou (achado da Beatriz na IA de imagem: «uma pinta escura» virou borrão). Sem retcon de evento.
Toda marca de pele na ficha (pinta, sinal, sarda, verruga, cicatriz, queimadura, tatuagem, estria, mancha de nascença) diz o tamanho pela régua (mm ou cm, ou «do tamanho de uma cabeça de alfinete») e a cor com nome (castanha, rosada, branca, cor de vinho), além do ponto exato. «Escura» e «clara» sozinhas são só contraste. A marca nova ou reescrita sem isso é recusada (MARK_VAGUE); a ficha antiga só avisa quando a pessoa aparece, e o aviso traz o trecho e o op set. Conserte no turno em que o aviso vier, trocando só o trecho da marca (o resto da frase fica). A prosa continua escolhendo o que dizer: «uma pinta no seio» na cena está certo; o detalhe mora na ficha.
Exemplo: «uma pinta escura no alto do seio esquerdo» → «uma pinta castanha do tamanho de uma cabeça de alfinete na curva de cima do seio esquerdo».
Siga a mesa de onde está; sirva o menu em aberto igual.
```

Na dante, 17 fichas avisam: o aviso do apply lista cada uma quando ela aparece.

## Mesas: leva 130 (no main em 11/11; don_asura: entregue ao autor em 11/11; dante: por colar)

```
OOC: Leva 130 no engine. skip_requested agora só aceita texto com as palavras do jogador (paráfrase vale); true, número ou vazio é recusado (SKIP_REQUEST_TEXT). Se você não conseguir conduzir uma cena, siga gm/limite_do_modelo.md: diga no OOC, não grave nada para contornar, não use pulo, corte, interrupção ou recusa de NPC para encobrir o limite; o jogador decide. Aviso novo WORKSPACE_DIRTY: há edição sem commit no engine, nas regras ou no cânone; não edite esses arquivos em jogo, só me avise. Nada a aplicar na campanha. Sirva o menu em aberto igual.
```

## Mesas: leva 129 (no main em 11/11; don_asura: entregue ao autor em 11/11; dante: por colar)

```
OOC: Leva 129 no engine. Citar um NPC só nas linhas 🔮/⚙️/🎲 (como no menu) não conta mais como aparição e não grava last_appearance_turn, inclusive do patrono; aparição real continua sendo a prosa ou o evento. Em state_changes, caminho com drive do Windows (C:/...) agora é recusado com PATH_ESCAPE: use sempre o caminho relativo à campanha. Nada a aplicar na campanha. Sirva o menu em aberto igual.
```


## dante_silbern: leva 126 (para dar ao autor)

```
OOC: o engine mudou (leva 126; responde ao achado da don_asura: o peito comparado a objeto passava como régua). Sem retcon de evento.
1. O peito na ficha (profile.chest e a frase do peito no build e no body) se mede pela régua (cm ou mãos) e pela proporção no corpo dela. «do tamanho de um melão», «pesado como um odre», «largas como um pires» são recusados (BODY_MISSING) na ficha nova, na tocada e na ficha antiga que aparece num turno fora de meta; o validate avisa.
2. Na dante, 8 fichas têm objeto e travam o turno em que aparecerem: Anke (chest.size e build: tigela), Elin (chest.size: cântaro), Frida (chest.size e build: moringa), Greta (chest.areolae: pires), Gunda (chest.size e build: melão; chest.areolae: moeda), Liesel (chest.size: bilhas e corpete; chest.areolae: tigela e concha), Lotte (chest.size e build: laranja), Magda (chest.size: odre).
Conserte as 8 agora, num turno de mesa, antes da próxima cena. Troque só o trecho do objeto: mantenha o grau e a medida que a ficha já tem; onde não há cm, dê a medida coerente com o grau e a proporção no corpo dela (ombros, costelas, tronco, cintura, a mão dela ou a de um homem). O resto da ficha fica igual; o build mantém a altura e a palavra do gosto onde já tem.
python3 -m engine turn new dante_silbern --input "OOC: leva 126, o peito sem objeto" --type meta.config
python3 -m engine turn add dante_silbern <<'FIM'
op set npc_magda profile.chest.size "<o texto novo, pela régua>" --by gm --reason "leva 126: a régua, sem objeto"
(uma linha op set por campo da lista acima: profile.chest.size, profile.chest.areolae ou profile.build)
set resolution mesa
set narrative "OOC: as fichas do peito pela régua (leva 126)."
FIM
python3 -m engine apply dante_silbern <o turno>
python3 -m engine validate dante_silbern
Se o turn add recusar uma ficha com BODY_MISSING, falta um campo dela (o chest e o build se consertam juntos). Depois, nenhum BODY_MISSING de objeto no validate.
3. O TASTE_WORD_BARE pede «a régua ou a proporção», não mais «do tamanho de quê».
Siga a mesa de onde está; sirva o menu em aberto igual.
```
