# OOC pendente para o chat SESSÃO (leva 89; 2026-11-06)

> Apague cada bloco quando o SESSÃO o tiver aplicado. O mais novo vem primeiro.

OOC: Recado do Dev (leva 89, 06/11), no main. O achado do T000150 virou regra geral, aprovada pelo autor. O do T000139 virou aviso. Nada a refazer na campanha: a mantícora já morreu, e o DNA do T000150 continua valendo.
1. Chefe em rodadas (rules/ranks.json#scale_resolution.boss_rounds). Com 2+ ranks acima, fauna e capanga caem de passagem. Chefe, guardião ou nomeado vai em rodadas: um turno por rodada com menu, sem dado. Ele não fere o Dante, mas pode ferir Frida ou Rolf se estiverem na luta. Na primeira rodada, a tática dele (voar, fugir, chamar a cria, usar o terreno) o tira do golpe, nunca aguentá-lo; o golpe que chega tem o tamanho do rank e deixa marca. Da segunda em diante, o menu traz o golpe que fecha, e a luta acaba quando o jogador o escolhe.
   Como o engine avisa: o engine scale no narrativo agora diz "fauna e capanga caem de passagem; chefe… vai em rodadas (--chefe)". Para alvo sem ficha, rode scale com --chefe. Monstro com ficha leva monster.boss: true no create; pessoa com ficha já conta como nomeado. O attack contra chefe 2+ abaixo mostra a linha 🔁.
2. LOC_GENERIC_NAME (aviso): local novo, ou que troca de nome, que é um de muitos na cidade (casa de prazer, taverna, estalagem, ferraria, templo…) e tem só tipo + cidade no nome ("Taverna de Ars") avisa no turn add. Dê nome próprio no mesmo lote: op set loc_<id> name "…", com o dono ou a marca da fachada. Guilda, palácio e rua não avisam.
Sirva o menu em aberto igual, sem re-narrar.
