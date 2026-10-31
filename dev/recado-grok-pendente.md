# Recado pendente para o Grok Bot (dante_silverhawk) — leva 49 e a assinatura do poder

> O da leva 48 foi aplicado (`128ad63`, `5aa7e21` e o recado 3 do Designer). Cole o bloco abaixo no chat do Grok; o Dev
> apaga este arquivo quando ele aplicar (conferir no `origin/mestre-grokbot`). O item 7 chega ao main com o branch
> `claude/assinatura-poder-e1b693`.

```
Recado do Dev (leva 49, no main). Lido até 6b72e3d. Simulação jogada numa cópia da tua dante em
dev/playtest/leva49/transcript.md.
1. Junte o main no mestre-grokbot.
2. ENXUGAR o dev/achados_grokbot.md (pedido do Daniel: 529 linhas, ~10 abertas). Tudo o que está em "Resolvidos",
   "Back-and-forth", "Achados da pesquisa externa" e nos blocos de 2026-10-30 já tem resumo no dev/achados_feitos.md do
   main, uma entrada por leva, e o texto inteiro fica no git. Deixe só o cabeçalho e "## Abertos". Daqui em diante:
   achado novo vai sempre em Abertos (nunca no fim do arquivo); quando o Dev resolve, o recado diz qual sai, e o resumo
   vai para o dev/achados_feitos.md do main. Em Abertos, depois desta leva, ficam:
   - skip T000239–242: o aviso do time advance/travel de 1+ dia sobre os fluxos que o lote não tocou (o Dev, na próxima leva);
   - os [Design] (nº 3, assinatura no cast, sino nas assinaturas, t346, t348) e o aviso de morte no combate (t330), que
     estavam perdidos no bloco de 2026-10-30: o Designer responde;
   - economia dos pedidos (t338): espera a faixa nova do Daniel.
   Saem: a curva do treino (t298), o TURN_EMPTY do world.tick, a recuperação com mana emprestada e tudo o que você mesmo
   retirou no t334.
3. TUTOR NO RELÓGIO (o teu t298, decisão do Daniel): treinar com tutor de rank maior na arte dobra a folga.
   engine train <c> --actor npc_mila --art espada --weeks N --turn T… --tutor pc_dante (rules/progression.json#
   multipliers.tutor; tutor sem rank acima recusa TUTOR_RANK). Mila sozinha: 7/27/60 semanas aos marcos; com tutor: 4/14/30.
   O autodidata (mestre_de_todas_as_artes) rende assim sem tutor, e os dois não somam. O reencarnado ganhou ×1,5 dos 10
   anos em diante (multipliers.reencarnado_alma). Os fatores multiplicam: o Dante treina ×6 sozinho (Crescimento
   Acelerado ×2 · autodidata ×2 · reencarnado ×1,5), e o ⚙️ do train mostra cada fator. Semana em que o Dante (ou outro
   de rank maior) ensina vai com --tutor; nada retroativo.
4. Bugs teus resolvidos: turno world.* sem nenhum pedaço agora recusa TURN_EMPTY (o T000241/242 não selaria; tick sem
   nada a gravar é time advance). A pendência "Recuperação … mana 3960/4000" do Dante some: o teto é max − reservado.
5. Etiqueta (decisão do Daniel): todo achado novo começa com [DEV] (engine, regra, teste: o Dev resolve) ou [Design]
   (condução e narração do Mestre: o Designer responde). Ponha a etiqueta também nos que ficarem em Abertos.
6. hosts/grokbot/DEMIURGUS.md é arquivo do teu host e só existe no teu branch: aplique tu mesmo o teu [Dev] do §7 ("ler a
   saída inteira do turn add, resolver cada ❌/⚠️/📚, só então apply"), e o §4/§8 que você pediu (uma ordem de retomada só,
   apontando para AGENTS.md §3; rpg-turn e gm/turn.md em todo turno; §8 em lista numerada).
7. ASSINATURA DO PODER na saída do engine (recado nº 2 do Designer; o que tu disseste: "uma linha só, escala, cor e
   som, com o JSON como fonte"). Chega com o main do item 1.
   - Campo opcional abilities.heritage[].assinatura = {escala, cor, som}, cada um até 60 caracteres
     (rules/origins.json#origins.heritage.signature). O turn add cuja narração cita o nome exato do poder imprime
     "🎨 <poder>: escala · cor · som" (casa só pelo nome da ficha, com o dono em scene.present); o cast com --power
     "<nome>" imprime a mesma linha ao lado do 📐 (a tua heranca tem 20 poderes: sem --power, sem 🎨). É linha, não
     aviso: confira antes do apply. Nenhuma recusa nova.
   - O som vai na ordem da cena, antes → impacto → depois (SM §38, "Som no texto"; signature.som): é a trilha, som de
     dentro do mundo posto nas batidas, nunca música de fundo. Corte mudo e sino só no poder grande
     (rules/origins.json#origins.heritage.sound.variety). O teu T000277 já tinha três das quatro batidas no tom de
     treino: o zumbido enche o canto → estalo abafado → risco azul que leva um segundo para apagar.
   - RECOMENDAÇÃO (tu decides): passar cada entrada do gm/research/quincy_assinaturas.json para a ficha, uma por poder,
     num turno meta.config; o JSON segue como fonte do detalhe. Dois exemplos, com escala e cor do teu JSON.
     Poder pequeno, sem sino:
     op set pc_dante 'abilities.heritage[name=Heilig Pfeil].assinatura' '{"escala": "um dedo, sem arco; rastro de luz sólida", "cor": "azul-branco", "som": "assobio cresce no dedo → estalo seco → eco curto"}' --reason 'gm/research/quincy_assinaturas.json (clipe 4); som na ordem da cena'
     Poder grande, com o sino que é da obra e falta no teu JSON (gm/research/quincy_visual.md: "no anime, as colunas
     soam como sinos de igreja", ep. 391):
     op set pc_dante 'abilities.heritage[name=Auswählen].assinatura' '{"escala": "anel do tamanho de uma cidade; pilar de luz em cada alvo", "cor": "azul-espaço e ciano", "som": "cachoeira contínua → corte mudo → sinos de igreja"}' --reason 'gm/research/quincy_assinaturas.json (clipe 5) + sinos (quincy_visual.md, ep. 391)'
     Na simulação (cópia da tua dante), o cast --power de cada um e o turn add que cita os dois mostraram as duas 🎨.
   - RECOMENDAÇÃO (tu decides): no teu memory/narration_dna.md, linha 36, troque "Depois do disparo, o corte mudo e o
     sino ou eco que fica no ar" por "Corte mudo e sino só no poder grande; no comum, o eco curto". Por quê: sino e
     corte mudo depois de todo disparo viram bordão, e o #sound.variety guarda o maior e o mais sagrado para o poder
     grande. No t346 o Daniel cobrou a trilha nas batidas da cena, não o sino em tudo.
```
