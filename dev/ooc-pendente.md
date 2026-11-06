# OOC pendente para o chat SESSÃO (levas 89 e 88; e, se ainda não colados, leva 87 e levas 80–86; 2026-11-06)

> Apague cada bloco quando o SESSÃO o tiver aplicado. O mais novo vem primeiro.

OOC: Recado do Dev (leva 89, 06/11), no main. O achado do T000150 virou regra geral, aprovada pelo autor. O do T000139 virou aviso. Nada a refazer na campanha: a mantícora já morreu, e o DNA do T000150 continua valendo.
1. Chefe em rodadas (rules/ranks.json#scale_resolution.boss_rounds). Com 2+ ranks acima, fauna e capanga caem de passagem. Chefe, guardião ou nomeado vai em rodadas: um turno por rodada com menu, sem dado. Ele não fere o Dante, mas pode ferir Frida ou Rolf se estiverem na luta. Na primeira rodada, a tática dele (voar, fugir, chamar a cria, usar o terreno) o tira do golpe, nunca aguentá-lo; o golpe que chega tem o tamanho do rank e deixa marca. Da segunda em diante, o menu traz o golpe que fecha, e a luta acaba quando o jogador o escolhe.
   Como o engine avisa: o engine scale no narrativo agora diz "fauna e capanga caem de passagem; chefe… vai em rodadas (--chefe)". Para alvo sem ficha, rode scale com --chefe. Monstro com ficha leva monster.boss: true no create; pessoa com ficha já conta como nomeado. O attack contra chefe 2+ abaixo mostra a linha 🔁.
2. LOC_GENERIC_NAME (aviso): local novo, ou que troca de nome, que é um de muitos na cidade (casa de prazer, taverna, estalagem, ferraria, templo…) e tem só tipo + cidade no nome ("Taverna de Ars") avisa no turn add. Dê nome próprio no mesmo lote: op set loc_<id> name "…", com o dono ou a marca da fachada. Guilda, palácio e rua não avisam.
Sirva o menu em aberto igual, sem re-narrar.

---

OOC: Recado do Dev (leva 88, 06/11), no main. Os dois [DEV] do T000146–T000147 estão resolvidos.
1. Nome de projeto da facção: o NAME_UNREGISTERED agora lê o name e os aliases de todo bloco dentro da facção e do local (imperial_project, palace_project, sala, ala). "Lichtreich" conta como registrado pelo imperial_project.name. O alias que você pôs no T000147 pode ficar; não precisa repetir o nome do projeto em aliases daqui em diante.
2. Sexo fora de m/f: o 🫂 (turn new, turn add e 📇) agora mostra o sexo de quem não é m nem f e o gênero gramatical da prosa. O campo novo é profile.grammatical_gender ("m" ou "f"). Sem ele, o 🫂 diz "sem gênero gramatical gravado" e o validate avisa SEX_TREATMENT_UNSET enquanto a pessoa estiver em cena.
   Na campanha: a Pernida já tem em profile.fixed "tratar no masculino gramatical", dito pelo jogador. No próximo lote em que ela estiver, junte: op set npc_pernida profile.grammatical_gender "m" (by rules). Não é preciso turno próprio. O aviso some, e o 🫂 passa a mostrar "andrógino, tratar no masculino gramatical".
Sirva o menu em aberto igual, sem re-narrar.

---

OOC: Recado do Dev (leva 87, 05/11), no main (13227b8a). Os dois [DEV] do T138–T140 estão resolvidos; nada a refazer na campanha.
1. PATRON_CLOSING: o fecho agora é só o último parágrafo de prosa; o anterior conta só quando o último é fala sem sujeito (a dele). Aden calado no penúltimo parágrafo, com o mundo no último, não acusa mais (na dante, os 5 avisos do histórico eram todos assim). Se ele avisar, é porque a última imagem ou fala antes do menu é dele.
2. Casa nova e fichas no mesmo lote: pode criar o local (op create loc_…) e, no mesmo lote, as fichas com location nele. O dado da raça usa a cadeia do local novo (e o adult_venue dele põe o filtro 'adulta'), e o 🧭 mostra o nome do local novo. Não precisa mais criar em loc_ars e mover depois.
3. Retrato depois do dado: a ficha nova com a raça pelo dado pode vir sem profile.appearance. O turn add mostra ⏳ pendente e o 🎲 da raça; no lote seguinte, op set <npc> profile.appearance "…" com a raça que saiu. O apply ainda recusa se o retrato faltar. Com raça escolhida à mão, o retrato continua obrigatório no create.
Sirva o menu em aberto igual, sem re-narrar.

---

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
