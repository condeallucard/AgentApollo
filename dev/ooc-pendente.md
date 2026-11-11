# OOC pendente do Dev (apagar quando o autor confirmar que colou)

## Mesas: marca de pele com tamanho e cor (achado da Beatriz, no main em 11/11; por colar nas três mesas)

```
OOC: o engine mudou (achado da Beatriz na IA de imagem: «uma pinta escura» virou borrão). Sem retcon de evento.
Toda marca de pele na ficha (pinta, sinal, sarda, verruga, cicatriz, queimadura, tatuagem, estria, mancha de nascença) diz o tamanho pela régua (mm ou cm, ou «do tamanho de uma cabeça de alfinete») e a cor com nome (castanha, rosada, branca, cor de vinho), além do ponto exato. «Escura» e «clara» sozinhas são só contraste. A marca nova ou reescrita sem isso é recusada (MARK_VAGUE); a ficha antiga só avisa quando a pessoa aparece, e o aviso traz o trecho e o op set. Conserte no turno em que o aviso vier, trocando só o trecho da marca (o resto da frase fica). A prosa continua escolhendo o que dizer: «uma pinta no seio» na cena está certo; o detalhe mora na ficha.
Exemplo: «uma pinta escura no alto do seio esquerdo» → «uma pinta castanha do tamanho de uma cabeça de alfinete na curva de cima do seio esquerdo».
Siga a mesa de onde está; sirva o menu em aberto igual.
```

Fichas com aviso hoje: **don_asura** (10): Beatriz (body: a pinta do seio), Cassandra (marks: a pinta da boca; body: as
estrias), Cordelia (body: sardas), Dora (marks: queimaduras), Flora (body: sardas), Mila (body: a pinta do pescoço), Nessa
(marks e body: sardas), Rei Aldric (marks: a cicatriz da mão), Solange (body: a tatuagem), Vivienne (marks e body: sardas).
**dante_silbern** (17) e **klein_caelwyn** (14): o aviso do apply lista cada uma quando ela aparece.

## Mesas: leva 132 (dante: entregue ao autor em 11/11; don_asura: por colar)

```
OOC: Leva 132 no engine. Em jogo, não leia engine/ nem tests/: a recusa e o --help dizem o que gravar; se não disserem, me avise em OOC. Peças por arquivo: grave em campaigns/<c>/gm/.tmp-pecas.txt (o git ignora .tmp-*) e passe com turn add <c> @campaigns/<c>/gm/.tmp-pecas.txt, sem python -c. Rascunho na gm/ com outro nome (_t26_narr.md, gen_npc.py) gera o aviso GM_SCRATCH. Para o que um NPC sabe, use knows <c> <npc> em texto (marca crença falsa e segredo); o --json saiu sem indentação. Nada a aplicar na campanha. Sirva o menu em aberto igual.
```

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
