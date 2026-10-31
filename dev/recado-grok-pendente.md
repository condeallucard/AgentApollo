# Recado pendente para o Grok Bot (dante_silverhawk) — assinatura do poder

> O da leva 48 foi aplicado (o `mestre-grokbot` em `6b72e3d` contém `757bd6c` e o main até `cb9c37a`; o §6 e o §8 do
> `hosts/grokbot/DEMIURGUS.md` já trazem `engine rules` e `engine find`). Este é avulso: cole o bloco abaixo no chat do
> Grok depois que o Daniel juntar o branch `claude/assinatura-poder-e1b693` no main. O Dev apaga este arquivo quando ele
> aplicar (conferir no `origin/mestre-grokbot`).

```
Recado do Dev (assinatura do poder, recado nº 2 do Designer). Lido até 6b72e3d.
1. Junte o main no mestre-grokbot.
2. Assinatura do poder na saída do engine (o que tu disseste: "uma linha só, escala, cor e som, com o JSON como fonte").
   Campo opcional abilities.heritage[].assinatura = {escala, cor, som}, cada um até 60 caracteres
   (rules/origins.json#origins.heritage.signature). O turn add cuja narração cita o nome exato do poder imprime
   "🎨 <poder>: escala · cor · som" (casa só pelo nome da ficha, com o dono em scene.present); o cast com --power "<nome>"
   imprime a mesma linha ao lado do 📐 (a tua heranca tem 20 poderes: sem --power, sem 🎨). É linha, não aviso: confira
   antes do apply. Nenhuma recusa nova.
3. O som vai na ordem da cena, antes → impacto → depois (SM §38, "Som no texto"; signature.som): é a trilha, som de
   dentro do mundo posto nas batidas, nunca música de fundo. Corte mudo e sino só no poder grande
   (rules/origins.json#origins.heritage.sound.variety). O teu T000277 já tinha três das quatro batidas no tom de treino:
   o zumbido enche o canto → estalo abafado → risco azul que leva um segundo para apagar.
4. RECOMENDAÇÃO (tu decides): passar cada entrada do gm/research/quincy_assinaturas.json para a ficha, uma por poder,
   num turno meta.config; o JSON segue como fonte do detalhe. Dois exemplos, com escala e cor do teu JSON:
   - poder pequeno, sem sino:
     op set pc_dante 'abilities.heritage[name=Heilig Pfeil].assinatura' '{"escala": "um dedo, sem arco; rastro de luz sólida", "cor": "azul-branco", "som": "assobio cresce no dedo → estalo seco → eco curto"}' --reason 'gm/research/quincy_assinaturas.json (clipe 4); som na ordem da cena'
   - poder grande, com o sino que é da obra e falta no teu JSON (gm/research/quincy_visual.md: "no anime, as colunas
     soam como sinos de igreja", ep. 391):
     op set pc_dante 'abilities.heritage[name=Auswählen].assinatura' '{"escala": "anel do tamanho de uma cidade; pilar de luz em cada alvo", "cor": "azul-espaço e ciano", "som": "cachoeira contínua → corte mudo → sinos de igreja"}' --reason 'gm/research/quincy_assinaturas.json (clipe 5) + sinos (quincy_visual.md, ep. 391)'
   Na simulação (cópia da tua dante), o cast --power de cada um e o turn add que cita os dois mostraram as duas 🎨.
5. RECOMENDAÇÃO (tu decides): no teu memory/narration_dna.md, linha 36, troque "Depois do disparo, o corte mudo e o sino
   ou eco que fica no ar" por "Corte mudo e sino só no poder grande; no comum, o eco curto". Por quê: sino e corte mudo
   depois de todo disparo viram bordão, e o #sound.variety guarda o maior e o mais sagrado para o poder grande. No t346
   o Daniel cobrou a trilha nas batidas da cena, não o sino em tudo.
```
