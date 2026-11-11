# OOC pendente do Dev (apagar quando o autor confirmar que colou)

## don_asura: levas 133 e 134 juntas (entregue ao autor em 11/11)

```
OOC: Levas 133 e 134 no engine. Sem retcon de evento.
Pode travar: (1) o turn new recusa se um arquivo de estado foi mexido por fora do engine (STATE_EDITED_OUTSIDE); restaure do git e refaça com `fix`. (2) Toda NPC com temperamento precisa de profile.desire_line (como o temperamento aparece nela, concreto, sem contradizer a personalidade); a recusa TEMPERAMENT_LINE pede na cena com desejo. A Beatriz está em cena (libido_alta, sem desire_line): grave a dela pelo `fix` antes do próximo lote.
Correção pedida no OOC: `python3 -m engine fix don_asura --ooc "<pedido>" set npc_x profile.campo '"valor"'`, um comando só, nunca o JSON à mão. O que o engine não sabe fazer: `python3 -m engine ooc don_asura "<o que falta>"` e diga ao jogador a linha que ele devolve.
Desejo: o 🫂 agora diz o que o temperamento faz em cena (a exibicionista mostra o corpo de propósito, não só a roupa fina; a libido alta propõe e toca primeiro). A NPC que quer o PC mostra o desejo, explícito, na medida da guarda, e a decisão movida por ele leva --motive desejo; 3 decisões seguidas em cena com o PC sem ele avisam DESIRE_UNSHOWN. O tipo do fetiche agora sai do dado (profile.fetish_kind, uma prática real); a NPC de fetiche que ainda não o tem rola na próxima cena com o PC, e profile.fetish passa a ser o detalhe dela dentro do tipo (reescreva pelo `fix`; o PC não é fetiche). A que já teve cena íntima não rola: grave o tipo pelo que a mesa mostrou.
Leva 134: «do tamanho de uma cabeça de alfinete» numa marca de pele não conta mais como peito comparado a objeto (era o BODY_MISSING do T000033). A pinta da Beatriz ficou «de 2 mm» só para o lote passar: se o jogador quer a frase que pediu, `python3 -m engine fix don_asura --ooc "a pinta como pedi" set npc_beatriz profile.body '"<o body de agora, com a pinta «castanha do tamanho de uma cabeça de alfinete»>"'`, trocando só o trecho da pinta.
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
