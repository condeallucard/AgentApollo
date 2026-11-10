import json
exec(open('gen_npc.py').read().split('# homens')[0])
W('loc_salao.json',{"id":"loc_salao_camelias","canon_ref":None,"name":"Salão das Camélias","kind":"edificio","parent":"loc_ars","fauna_band":None,
 "state":"Na cidade alta de Ars, a seis ruas do Palácio de Prata: casa de três andares de pedra rosada, portão de ferro com camélias de bronze; salão de música e jogo no térreo, salas reservadas nos andares de cima para mais do que a conversa; frequentado pela nobreza de dinheiro, homens e mulheres; o mais caro de Ars","changes":[]})
W('loc_palacete.json',{"id":"loc_palacete_whitestag","canon_ref":None,"name":"Palacete Whitestag","kind":"edificio","parent":"loc_ars","fauna_band":None,
 "state":"Palacete da Condessa Beatriz Whitestag na cidade alta de Ars: fachada branca com o cervo de mármore sobre a porta, jardim de inverno de vidro, o salão onde ela dá as noites da corte","changes":[]})
npc("npc_solange","Solange","f",{"year":413,"season":"verao","day":11},"loc_salao_camelias",{
 "aliases":["Madame Solange"],
 "appearance":"Trinta e seis anos, beleza escura e madura: rosto em coração, lábios cheios pintados de ameixa, olhos negros delineados de kohl e de pálpebra pesada; cabelo negro-azulado em ondas largas até o meio das costas, preso de um lado por uma camélia branca",
 "marks":["uma camélia branca fresca no cabelo todo dia, a mesma flor do portão","fuma uma piteira longa de marfim e solta a fumaça devagar na direção de quem ela quer"],
 "outfit":"vestido de seda negra de alças, colado ao corpo, decote em V fundo, xale de renda vermelha, luvas curtas de renda, sapatos de salto",
 "personality":"Sensual, segura e dona de si; conduz: decide o ritmo, o lugar e o quê; quer uma noite com o príncipe pelo prazer e pelo prestígio, e não esconde nenhum dos dois; inventa pretexto (o banho, o vinho, a sala de cima) e fecha a porta ela mesma",
 "voice":"Grave e lenta, um ronronar de sotaque do sul; ri com a garganta",
 "background":"Começou como cortesã aos dezessete e aos vinte e oito comprou o salão do antigo dono; hoje recebe metade da nobreza de Ars e sabe o segredo de cada um",
 "wants":"Uma noite com o Príncipe Anunciado, e que Ars inteira saiba que foi no salão dela",
 "wound":"Foi vendida pelo pai por uma dívida de jogo; jurou nunca mais ser de ninguém",
 "topics":["os segredos da nobreza","vinhos do sul","o que os homens pagam para ter"],
 "stance":{"admira":"quem não se faz de santo","nao_suporta":"homem que paga e não olha"},
 "unique":"Tira a camélia do cabelo e a põe na mão de quem ela escolheu para a noite",
 "social_category":"profissional"},A(9,12,11,13,13,16))
npc("npc_beatriz","Beatriz Whitestag","f",{"year":410,"season":"inverno","day":6},"loc_palacete_whitestag",{
 "aliases":["Condessa Beatriz"],
 "appearance":"Trinta e nove anos, beleza loura e aristocrática: rosto de ossos finos, nariz reto, boca larga de sorriso lento, olhos azul-claros e frios que esquentam devagar; cabelo louro-mel preso num penteado alto de corte com fios soltos de propósito",
 "marks":["um monóculo de ouro preso numa corrente, que ela ergue para olhar os homens jovens de cima a baixo","um cervo de prata no broche do decote"],
 "outfit":"vestido de corte de seda azul-gelo de decote largo nos ombros, espartilho por baixo, colar de safiras, luvas brancas longas, sapatos de cetim",
 "personality":"Curiosa, mundana e caprichosa; coleciona homens jovens como coleciona vinhos, e quer o mais jovem e mais raro de todos: o Príncipe Anunciado; convida, insiste e cria a ocasião",
 "voice":"Arrastada e divertida, de quem acha graça em tudo; chama os rapazes de 'meu caro'",
 "background":"Viúva do velho Conde Whitestag, que lhe deixou a maior fortuna de Ars fora das grandes casas; dá os salões mais disputados da corte e decide quem entra",
 "wants":"O príncipe no salão dela e depois na cama dela, para provar o que ninguém provou",
 "wound":"Casou aos dezessete com um homem de sessenta; passou a juventude ao lado de um velho",
 "topics":["os salões da corte","vinhos raros","os rapazes de quem a corte fala"],
 "stance":{"admira":"homem jovem que não se intimida com ela","nao_suporta":"tédio"},
 "unique":"Pergunta a idade exata de todo homem que lhe apresentam e anota numa caderneta de capa de marfim",
 "social_category":"elite_mortal"},A(8,10,10,14,13,16))
