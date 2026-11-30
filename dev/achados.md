# Achados de engenharia — abertos

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito. Todo achado leva a etiqueta de quem o resolve (decisão do
> autor, 2026-10-31): **[DEV]** (engine, regra, teste: o Dev) ou **[Design]**
> (condução e narração do Mestre: o Designer responde). Achado de simulação leva também **SEM_SISTEMA** (falta
> procedimento para resolver ou gravar a ação) ou **SISTEMA_RASO** (há procedimento, mas o alcance, o custo ou a
> consequência saem de número ou decisão arbitrária do Mestre); fracasso por dado, oposição ou recurso não é achado.
>
> **Aqui só ficam achados abertos.** Achado novo entra no **fim** da lista.
> O Dev, ao resolver um, tira daqui e põe no topo de `dev/achados_feitos.md`
> com o commit; o jogo nunca escreve lá.

## Abertos

> **Série AM-20261111 (auditoria do Codex), decidida com o autor em 12/11.** Feitos: 02, 03, 04, 08, 09 e 10 (leva 144)
> e 05 (Designer), em `dev/achados_feitos.md`. Seguem abertos: 01 (medir antes, no próximo piloto com check de capacidade
> falho fora de combate) e 07 (espera uma liquidação real). O 06 fechou como etiqueta (cabeçalho deste arquivo). O texto original
> da série está no commit `e0868f5d`.

> **Estado dos abertos (14/11, leva 163).** O playtest P01–P12 do Codex (leva E, tag `arquivo/playtest-leva-e`) fechou
> TNS-08, 10, 11, 12 e SIM-03; a leva 163 corrigiu os LE-01 a 04 e fechou o 07; a 164, os LE-05 e 06. Segue o AM-07 (espera uma liquidação real); MED-01, TNS-20261114-01 e 02
> fecharam na leva 171.

### DEM-20261129-01 · [Design] O recado de NPC que engole a cena (dante T000218)

2026-11-29 · dante_silbern T000218 · O PC responde por bilhete e manda a Frida ao palácio («vá logo e volte»); a ação do PC dura minutos, e a narração seguiu a ida e a volta dela até o fim da tarde (240 min), a falha que o autor viu ("responder alguém e passar 2h"). Esperado: a cena para depois da ação do PC; o resultado do recado chega como agendado (ou pela ordem delegada da leva 214, quando é compra), e o menu volta ao jogador. Medido (P-09, triagem.json): é 1 dos 31 turnos sociais de 2h+ nas 3 mesas; por palavra não se separa do turno legítimo, então a trava do engine (TIME_SWALLOWED) saiu por decisão do autor e o caso vai à condução. Suspeito: `.agents/skills/rpg-turn`, `policies/narration.md` (o recado e o pulo).

### DEM-20261129-03 · [Design] O floreio do jogador volta achatado (T-127, absorve o T-021)

2026-11-29 · Demiurgus, pesquisa de storytelling (T-127) · O autor disse em 26/11 que falta o sentido épico e nostálgico. Das 11 peças de narração do NARUTO RPG (dm/NARRACAO.md), 6 já estão aqui e 4 não têm erro visto; a que sobra é "o estilo do jogador se amplifica": ação com floreio (heroico, frio, cômico) recebe o floreio de volta, em vez de uma batida neutra (tabletop-dm e Claude-Code-Game-Master, via NARUTO RPG REFERENCIAS.md ③). Aqui o registro épico (`policies/narration.md` §3) cobre o marco, mas não o floreio que o jogador escreve. Brecha: amplificar sempre infla a rotina em épico; vale só para o floreio escrito pelo jogador. Não medido por palavra: o Designer mede em turnos da don e da dante (entrada com floreio × narração neutra) antes de virar texto. A lista inteira está em `dev/demiurgus/naruto/triagem.json` (T-127, `lista`).
