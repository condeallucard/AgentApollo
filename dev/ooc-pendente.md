# OOC pendente para o chat SESSÃO (levas 80–86 do Dev, 2026-11-05)

> Apague este arquivo quando o SESSÃO tiver aplicado o OOC.

OOC: Recado do Dev (levas 80–86, 05/11), tudo no main. Leia inteiro antes do próximo turno.

PRIMEIRO, O QUE AGORA É RECUSADO NO APPLY:
1. Cura sem efeito no estado (CAST_NO_HEAL): cast de cura em alvo com ficha e ferido (intent.targets ou o nome dele na forma) precisa de uma op com reason "cura:<id do cast>": o PV curado (inc stats.hp.current +N, pela rules/magic.json#healing_table) ou a condição tirada. Se de propósito não fecha nada: inc 0 com reason "cura:<id> sem efeito: <porquê>".
2. Dano por dado inventado (ROLL_DAMAGE_UNSOURCED): roll livre sem --why que vira inc hp negativo é recusado. Dano sai de attack ou cast; fora disso, roll --why "<regra ou ficha de onde sai a fórmula>".
3. Fama por rumor que já pagou (FAME_UNSOURCED mais estrito): um rumor que já fez a fama subir numa região não a faz subir de novo. A fama Quincy em Ars só sobe quando chegarem o R0003 (a chuva) e o R0004 (o duelo e a cura), no dia 17, pelo tick.

AVISOS NOVOS (leia e corrija antes do apply):
- NO_LINKS: link na narração. Livro não tem link; a trilha se descreve em prosa (entrada, registro, cadência, silêncio), sem título de faixa.
- AGENDA: o 📅 narrado tem número de compromissos diferente do 🧭. Copie o 📅 do 🧭; compromisso com dia dito em cena vira schedule --agenda.
- FEAT_UNMARKED: o lote fecha o encontro diante de quem é de fora (ou conclui quest A+) sem feito. Se foi feito do Dante ou da casa dele, --extra '{"feat": true, "feat_rank": "<rank>"}' no evento.
- FEAT_NO_RUMOR: feito sem rumor no lote. Quem viu decide se conta (rumor --as Quincy).
- ⏳ checkpoint agora também pelo peso: mais de 120 KB de turno desde o cursor (com os meta), e repete a cada turno até o /salvar.

O QUE MUDOU SEM VOCÊ PRECISAR FAZER NADA:
- attack --apara: o reason do dano cita só os dados de dano (o conserto à mão do T000127 não é mais preciso).
- O 🧭 do turn add já mostra o agendado criado no mesmo lote.
- Som: rules/origins.json#origins.heritage.sound é o som do EFEITO (estalo, zumbido, nota, cristal; sino ou coro só no poder grande), ouvido por quem está na área do efeito (no toque: quem toca e quem é tocado). A trilha da obra é do leitor, nunca da cena; magia comum não usa essa regra.
- Feito da casa: o ato do Gerard ou da Pernida diante do Dante conta como feito do Dante (eco, recompensa e fama ligam).
- O /salvar (retomar --mode jogo) agora imprime a revisão de vínculo, fama e ganchos: resolva num turno antes do commit.
- O prazo de 10 turnos da recompensa conta só turnos de cena (retcon e revisão não contam).

O QUE O DEV JÁ APLICOU NA CAMPANHA (com o OK do autor; não refaça):
- T000135 meta.retcon: E000245 (a rendição do Rolf) virou feito da casa, rank A, importância 7. O campo de treinos ao norte de Ars agora é parte de Ars (parent loc_ars). O R0003 teve o alcance refeito e passou a correr com o nome Quincy.
- T000136 world.npc: Walter conta o duelo e a cura a quem o cerca; Hilda leva tudo só ao pai, no relato desta noite; Rolf não fala da derrota e pensa no convite. Nasceu o R0004 (o duelo e a cura), que chega a Ars no dia 17. Nenhuma fama mudou ainda.
- T000137 meta.session: revisão de vínculo da S0003, lado dos NPCs. Gerard e Pernida 5 (casa/família), Walter 1; arestas novas: Hilda 1, Frida 1, Rolf 1 (neutro), Otto, o curtidor, 0; os outros ficam. O lado do Dante é do jogador.

PENDÊNCIAS DO JOGO (são suas, no tempo da história):
- Eco do duelo até o dia 23 da primavera: alguém do mundo dá ou oferece algo por iniciativa própria (rpg-npc-act). A resposta do rei Konrad à audiência é o caminho natural.
- Recompensa do mundo no peso A, até o dia 23 ou depois de 10 turnos de cena desde o T000128 (já foram 4), o que vier primeiro. O Vale do Freixo NÃO paga o feito: é construção do Dante (rewards.json#tests.teste_1).
- O engine pede a iniciativa da Helga fora de cena (veio no apply do T000136).
- O cursor da campanha (campaigns/dante_silbern/RETOMAR.md) ainda fala do T000133: regrave no próximo /salvar.

Sirva o menu em aberto do T000134 igual, sem re-narrar.
