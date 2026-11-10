import json
W=lambda n,d: json.dump(d,open(n,'w'),ensure_ascii=False,indent=1)
def npc(id,name,sex,birth,loc,p,attrs,cat="comun",extra=None,titles=None,sword=None,disc=None,mana=(30,"pequena")):
    hp=10+2*((attrs["VIT"]-10)//2)
    ac=10+((attrs["AGI"]-10)//2)
    prof={"name":name,"race":"race_humano","sex":sex,"birth":birth,"physically_adult":True,"origin":"native"}
    prof.update(p)
    d={"id":id,"kind":"npc","canon_ref":None,"status":"alive","profile":prof,
       "stats":{"attributes":attrs,"hp":{"current":max(1,hp),"max":max(1,hp)},"mana":{"current":mana[0],"max":mana[0],"category":mana[1]},"ac":ac,"physical_milestones":0},
       "abilities":{"disciplines":disc or {},"silent_casting":[],"sword":sword or {"school":None,"rank":None},"touki":None,"techniques":[],"traits":[],"languages":["lingua_humana"]},
       "training":{},"inventory":{"carried":[],"equipped":{}},"location":loc,"conditions":[],"injuries":[],"titles":titles or [],"guild":{"rank":None,"completed":{},"consecutive":0},"faction_ids":[]}
    W(id+'.json',d)
A=lambda f,a,v,i,c,ca: {"FOR":f,"AGI":a,"VIT":v,"INT":i,"CON":c,"CAR":ca}
PAL="loc_palacio_de_prata"; ALA="loc_ala_herdeiro"
# homens
npc("npc_darius_purplebull","Darius Purplebull","m",{"year":388,"season":"outono","day":3},PAL,{
 "aliases":["o Chanceler"],
 "appearance":"Sessenta e um anos, careca lustrosa cercada de uma coroa de cabelo branco curto, barba branca em ponta bem cuidada, olhos castanhos pequenos e úmidos que sorriem antes da boca; rosto largo de bochechas caídas",
 "build":"1,70 m, corpo pesado de banquete, barriga redonda sob o gibão, mãos gordas e macias de dedos cheios de anéis",
 "marks":["seis anéis de ouro, um em cada dedo menos nos polegares, que ele tira e põe enquanto negocia","cheiro de água de violeta que chega antes dele"],
 "outfit":"túnica longa de veludo púrpura com o touro bordado em prata no peito, corrente de ouro do cargo de Grão-Chanceler, sapatos de cetim",
 "personality":"Cortês, paciente e corrupto até o osso; compra tudo o que pode e chama de presente; quer um rei que ele possa moldar",
 "voice":"Melosa e lenta, cheia de 'Alteza' e de diminutivos; nunca diz não, diz 'vejamos'",
 "background":"Marquês e Grão-Chanceler de Asura há quinze anos, chefe da nobreza velha; segura o caixa da Coroa e metade dos votos do conselho",
 "wants":"Um rei jovem que lhe deva tudo: ouro, poder e mulheres na mão do príncipe, e a filha na cama dele",
 "wound":"Nasceu segundo filho, sem terra; tudo o que tem comprou",
 "topics":["o caixa da Coroa","os votos do conselho","presentes"],
 "stance":{"admira":"quem aceita um presente sem perguntar o preço","nao_suporta":"quem mexe no que funciona"},
 "unique":"Oferece um anel do próprio dedo a quem quer comprar, e conta depois quantos anéis lhe faltam",
 "social_category":"elite_mortal","fixed":["Grão-Chanceler de Asura","marquês, chefe da casa Purplebull"]},A(9,8,9,16,14,16),titles=[])
# mulheres
npc("npc_cassandra_redbat","Cassandra Redbat","f",{"year":409,"season":"outono","day":21},PAL,{
 "aliases":["Consorte Cassandra"],
 "appearance":"Quarenta anos, rosto de beleza fria e acabada, maçãs altas, lábios pintados de vinho, olhos verdes estreitos e pacientes; cabelo ruivo-escuro, cor de sangue seco, preso alto com pentes de ouro",
 "marks":["um leque negro de varetas de osso que ela fecha de um golpe quando a conversa acaba","uma pinta escura no canto da boca, à esquerda"],
 "outfit":"vestido de seda vinho de corte justo, decote quadrado bordado de granadas, luvas negras até o cotovelo, sapatos de salto de cetim",
 "personality":"Bela e venenosa; sorri para quem vai destruir; quer o trono para o filho e não tem pressa nem escrúpulo",
 "voice":"Rouca e baixa, doce na superfície; fala de morte como de jardinagem",
 "background":"Segunda consorte do Rei Aldric, filha da casa Redbat, mãe do Príncipe Gustav; nos quatro anos da ausência do herdeiro, construiu a facção do filho com a nobreza velha e a Igreja",
 "wants":"Gustav no trono, e o herdeiro morto ou desonrado antes da coroação de maioridade, no verão",
 "wound":"Foi dada ao rei como segunda, nunca como rainha",
 "topics":["a coroação de maioridade","a casa Redbat","as falhas dos outros"],
 "stance":{"nao_suporta":"quem passa à frente do filho dela","admira":"quem joga longo e não deixa rastro"},
 "unique":"Manda flores brancas a quem pretende arruinar, sempre na véspera",
 "social_category":"elite_mortal","fixed":["segunda consorte do Rei Aldric","mãe do Príncipe Gustav"]},A(9,11,10,16,14,17),titles=[])
npc("npc_gustav","Príncipe Gustav Asura","m",{"year":431,"season":"inverno","day":2},PAL,{
 "aliases":["Gustav"],
 "appearance":"Dezoito anos, bonito de um jeito afiado: cabelo ruivo-escuro da mãe curto e penteado para trás, olhos âmbar dos Asura mais claros que os do irmão, queixo fino, sorriso de quem já ganhou",
 "build":"1,80 m, magro e rápido, de espadachim de salão, ombros estreitos",
 "marks":["um anel de sinete Redbat no polegar, que ele não usa com o dos Asura","a mão direita sempre enluvada de couro branco, mesmo à mesa"],
 "outfit":"gibão de veludo vinho com o morcego bordado em ouro, capa curta, espada fina de cerimônia com punho de rubi, botas altas de montaria",
 "personality":"Ambicioso, vaidoso e inteligente; cresceu como o príncipe que ficou, e acha que o trono é dele por direito de presença",
 "voice":"Clara e cortante, educada demais; ri baixo das próprias frases",
 "background":"Segundo príncipe, filho do Rei Aldric e da consorte Cassandra Redbat; nos quatro anos da ausência do irmão, foi o príncipe que a corte viu; tem a nobreza velha e a Igreja de Milis atrás dele",
 "wants":"O trono, e o irmão morto ou desonrado antes da coroação de maioridade",
 "wound":"Ouviu a vida inteira que nasceu depois do Príncipe Anunciado",
 "topics":["a corte","esgrima de salão","a Igreja de Milis"],
 "stance":{"nao_suporta":"quem o trata como o segundo","teme":"um poder que ele não consegue medir"},
 "unique":"Ensaia na frente do espelho as frases que vai dizer no conselho",
 "social_category":"elite_mortal","parents":["npc_rei_aldric","npc_cassandra_redbat"],"fixed":["segundo príncipe de Asura"]},A(12,14,12,14,13,15),sword={"school":"deus_espada","rank":"avancado"},titles=[])
npc("npc_cordelia_purplebull","Cordelia Purplebull","f",{"year":427,"season":"verao","day":9},PAL,{
 "aliases":["Lady Cordelia"],
 "appearance":"Vinte e dois anos, rosto redondo de boneca bem pintada, boca pequena e cheia, olhos castanho-mel grandes, cabelo castanho-dourado em cachos longos até o meio das costas, presos de um lado só",
 "marks":["um sorriso ensaiado que sobe um dente a mais do lado esquerdo","uma fita púrpura amarrada no pulso, que ela solta quando está nervosa"],
 "outfit":"vestido de corte de seda lilás com decote de corte baixo, renda creme nas mangas, colar de pérolas de três voltas, sapatos de cetim",
 "personality":"Treinada para agradar e seduzir; obediente ao pai por fora, curiosa e solitária por dentro; ainda não sabe o que quer quando ninguém está mandando",
 "voice":"Doce e ensaiada, ri na hora certa; quando esquece o ensaio, fala rápido e baixo",
 "background":"Filha única do Grão-Chanceler Darius Purplebull, criada na corte para casar no topo; o pai a mandou ao príncipe herdeiro na primeira semana da volta dele",
 "wants":"Por ordem do pai, a cama do príncipe e, depois, o casamento; por ela mesma, ainda não sabe",
 "wound":"Nunca escolheu nada sozinha",
 "topics":["os bailes da corte","as ordens do pai","música de harpa"],
 "stance":{"admira":"quem pergunta o que ela quer","teme":"decepcionar o pai"},
 "unique":"Toca harpa melhor do que qualquer um sabe, e só quando acha que está sozinha",
 "social_category":"profissional","parents":["npc_darius_purplebull"]},A(8,11,10,13,12,15))
npc("npc_vivienne_redbat","Vivienne Redbat","f",{"year":429,"season":"inverno","day":14},PAL,{
 "aliases":["Lady Vivienne"],
 "appearance":"Vinte anos, rosto de raposa, bonito e atrevido: queixo fino, nariz arrebitado, olhos verdes de pálpebra pesada, boca larga pintada de carmim; cabelo ruivo-vivo, liso, solto até a cintura",
 "marks":["uma adaga fina de prata presa na liga, por baixo da saia","sardas no colo e nos ombros, que ela não cobre"],
 "outfit":"vestido de seda verde-escura de alças finas e decote fundo, fenda na saia até o meio da coxa, braceletes de ouro, sapatilhas de dança",
 "personality":"Atrevida, sensual e sem medo; espiã da facção Redbat por gosto, não por dever; quer a cama do príncipe e faz de tudo para chegar lá: o corpo, a ocasião, a mentira e a insistência",
 "voice":"Rouca e risonha, provocadora; diz o que quer na cara e ri depois",
 "background":"Sobrinha da consorte Cassandra e prima do Príncipe Gustav; criada entre os Redbat como a arma bonita da casa; a tia a mandou à cama do herdeiro para tirar dele o que der",
 "wants":"A cama do príncipe herdeiro, a qualquer custo, pela tia e por ela mesma",
 "wound":"A casa sempre a usou como isca; ela aprendeu a gostar do anzol",
 "topics":["os segredos da corte","dança","o que cada homem quer"],
 "stance":{"admira":"quem não se faz de santo","nao_suporta":"homem que finge não olhar"},
 "unique":"Lambe o polegar e apaga a vela com ele quando quer que a conversa fique séria",
 "social_category":"profissional"},A(9,14,11,13,12,16))
npc("npc_mila","Mila","f",{"year":423,"season":"outono","day":5},ALA,{
 "appearance":"Vinte e seis anos, rosto oval de queixo fino e boca cheia, sobrancelhas negras retas, olhos verde-escuros que não piscam quando olham para o príncipe; cabelo negro, liso e pesado, solto até a cintura quando ninguém da casa está vendo, numa trança longa quando está",
 "marks":["o molho de chaves da ala do herdeiro preso ao cinto por uma corrente de prata, que ela toca quando o príncipe passa","passa o dedo em toda superfície para ver se tem pó, menos quando ele está olhando: aí passa a mão no próprio colo"],
 "outfit":"uniforme de governanta de lã negra ajustado de propósito ao corpo, gola branca engomada aberta um botão abaixo do que a casa manda, avental branco curto, meias negras e sapatos de fivela",
 "personality":"Exata, orgulhosa do serviço e obcecada pelo príncipe; exibicionista e sedutora sem rodeio: o botão que ela mesma abre, o corpo que se curva devagar quando ele está na sala, a porta que deixa aberta de propósito, o que quer dito na cara dele, baixinho; sem ciúme das outras mulheres dele: o que ela quer é ser dele e ter as chaves da casa dele",
 "voice":"Baixa e clara, de quem nunca repete uma ordem; com o príncipe, desce meio tom e se demora nas palavras",
 "background":"Filha de uma lavadeira do palácio; subiu de copeira a governanta, a mais nova que a ala leste já teve. Quando a Voz do Mundo anunciou o dragão abatido pelo herdeiro, o rei mandou preparar a ala dele, e ela a preparou por meses com as próprias mãos; ouviu tudo o que se contava do príncipe adulto, dormiu na cama nova dele nas noites antes da volta e, nesta madrugada, já cheirou a camisa de viagem que ele tirou ontem",
 "wants":"Ser dele, inteira, e ficar com as chaves da casa dele para sempre",
 "wound":"A mãe lavou roupa do palácio a vida inteira e morreu sem que ninguém da família real soubesse o nome dela",
 "topics":["a ordem da ala","o que o príncipe gosta de comer e vestir","as criadas da casa"],
 "stance":{"admira":"quem diz uma vez o que quer da casa","nao_suporta":"desordem e quem chama trabalho de casa de trabalho pequeno"},
 "unique":"Dobra a roupa dele e a aperta contra o rosto antes de guardar, e não para quando alguém vê",
 "social_category":"profissional"},A(9,11,10,13,12,13))
npc("npc_nora","Nora","f",{"year":415,"season":"verao","day":17},ALA,{
 "appearance":"Trinta e quatro anos, rosto largo e corado de bochechas altas, boca grande e sempre meio aberta num sorriso, olhos castanhos quentes de cílios espessos; cabelo castanho-acobreado ondulado, preso num coque frouxo que solta fios na nuca",
 "marks":["as mangas sempre arregaçadas até acima do cotovelo, mesmo no frio","uma risada alta que ela abafa com a mão e não consegue"],
 "outfit":"vestido de camareira de algodão azul-claro com avental branco, decote quadrado de aldeia que a casa tolera nela, touca branca torta, tamancos de madeira",
 "personality":"Alegre, mandona e sem vergonha nenhuma; trata o príncipe como quem trata o homem mais bonito que já viu, porque é; insiste no banho, entra junto, fecha a porta por dentro e se mostra",
 "voice":"Alta e calorosa, cheia de 'meu príncipe' e de risadas",
 "background":"Camareira-chefe da coroa, criada na aldeia de uma terra da coroa e no palácio há doze anos; foi posta na ala do herdeiro neste inverno, para a volta dele",
 "wants":"O príncipe no banho, e ela dentro com ele",
 "wound":"Casou cedo com um soldado que morreu na fronteira; não quer mais esperar por nada",
 "topics":["os banhos e a roupa de cama","as fofocas das criadas","a aldeia dela"],
 "stance":{"admira":"homem que ri com ela","nao_suporta":"nobre que fala com criada sem olhar"},
 "unique":"Testa a água do banho com o cotovelo nu e depois com o decote",
 "social_category":"comum"},A(12,11,13,10,10,13))
npc("npc_flora","Flora","f",{"year":410,"season":"outono","day":2},ALA,{
 "appearance":"Trinta e nove anos, beleza madura e séria: rosto comprido de maçãs altas, boca larga e firme, olhos cinza-azulados que encaram sem pressa, rugas finas nos cantos; cabelo louro-escuro com fios prateados, preso num coque baixo e pesado",
 "marks":["um anel de casamento de ferro que ela ainda usa no polegar","o cheiro de óleo de rosa e de sabão de lavanda que fica no ar depois que ela sai"],
 "outfit":"vestido de lã cinza de viúva, de manga comprida e gola alta, avental de linho branco; nos banhos, só a camisa de linho fina, que a água cola ao corpo",
 "personality":"Séria, calada e a mais obcecada da casa; quer o desejo do príncipe jovem nela, nem que seja uma vez, e já não esconde: olha, demora as mãos, diz",
 "voice":"Grave e baixa, poucas palavras; quando fala dele, a voz falha um instante",
 "background":"Viúva de um mestre-de-banhos de Ars; encarregada dos banhos reais há três anos, depois que o herdeiro já tinha partido; nunca o viu antes da volta, só ouviu a Voz do Mundo e as histórias, e foi posta na ala dele neste inverno",
 "wants":"Ser desejada pelo príncipe, nem que seja uma noite; e depois, outra",
 "wound":"Dez anos de casamento com um homem que nunca a olhou com fome",
 "topics":["óleos e ervas do banho","o marido morto","o silêncio da casa à noite"],
 "stance":{"admira":"homem que olha sem pedir desculpa","teme":"envelhecer sem ser desejada"},
 "unique":"Aquece a toalha do príncipe contra o próprio corpo antes de entregá-la",
 "social_category":"comum"},A(10,10,11,11,12,12))
npc("npc_clara","Clara","f",{"year":418,"season":"inverno","day":28},ALA,{
 "appearance":"Trinta e um anos, rosto miúdo e bonito de queixo pontudo, olhos castanho-claros enormes e quietos, boca pequena; cabelo castanho-claro, fino e liso, até os ombros, que ela prende atrás da orelha",
 "marks":["nunca faz barulho: o príncipe só sabe que ela entrou quando ela já está perto","uma pulseira de fita vermelha no tornozelo, que só aparece quando ela se abaixa"],
 "outfit":"de dia, vestido de copeira de linho cinza-claro com avental; à noite, para servir o quarto, camisola de linho fino quase transparente sob um xale que escorrega",
 "personality":"Silenciosa e exibicionista; não diz nada, mostra: a camisola fina, a vela posta onde ele vai olhar, o xale que cai devagar",
 "voice":"Um sussurro; fala só o necessário, e o necessário é quase sempre o nome dele",
 "background":"Copeira do palácio há dez anos, filha de um cocheiro de Ars; foi posta na ala do herdeiro neste inverno para servir o quarto à noite",
 "wants":"Que o príncipe olhe, e depois que a chame",
 "wound":"Ninguém nunca a viu, a vida inteira",
 "topics":["vinho e água da noite","as velas da ala","o que se ouve no palácio de madrugada"],
 "stance":{"admira":"quem nota o que ninguém nota","teme":"ser mandada embora por ser vista"},
 "unique":"Deixa sempre uma vela a mais acesa, perto de onde ela vai ficar",
 "social_category":"comum"},A(9,13,10,11,12,12))
npc("npc_dora","Dora","f",{"year":409,"season":"verao","day":30},ALA,{
 "appearance":"Quarenta anos, rosto redondo e corado do calor do forno, covinhas fundas, boca carnuda que ri fácil, olhos negros brilhantes; cabelo negro com mechas brancas, grosso e crespo, preso num lenço vermelho",
 "marks":["antebraços fortes salpicados de queimaduras pequenas de forno","prova a comida com o dedo e lambe devagar, olhando"],
 "outfit":"vestido de algodão marrom de cozinheira com mangas presas, avental grande manchado de farinha, lenço vermelho na cabeça, chinelos de couro",
 "personality":"Calorosa, sensual e direta; alimenta o príncipe como quem alimenta um amante; o quer na cozinha depois que todos vão dormir, e diz",
 "voice":"Cheia e risonha, com 'meu menino bonito' que ela não diz para mais ninguém",
 "background":"Cozinheira-chefe da ala leste há oito anos, viúva de um padeiro; veio para a ala do herdeiro quando a mandaram prepará-la, e reformou a cozinha inteira para a volta dele",
 "wants":"O príncipe na cozinha de madrugada, comendo da mão dela, e depois o resto",
 "wound":"O padeiro morreu de febre no segundo ano de casamento; ela nunca mais teve um homem para quem cozinhar",
 "topics":["comida","o mercado de Ars","as criadas que comem pouco"],
 "stance":{"admira":"quem come com vontade","nao_suporta":"quem recusa comida"},
 "unique":"Guarda o melhor pedaço de tudo numa panela de cobre para o príncipe, mesmo que ele não peça",
 "social_category":"comum"},A(13,9,13,10,11,12))
