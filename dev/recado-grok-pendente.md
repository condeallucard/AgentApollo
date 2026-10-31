# Recado pendente para o Grok Bot (dante_silverhawk) — leva 49

> O da leva 48 foi aplicado (`128ad63`, `5aa7e21` e o recado 3 do Designer). Cole o bloco abaixo no chat do Grok; o Dev
> apaga este arquivo quando ele aplicar (conferir no `origin/mestre-grokbot`).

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
```
