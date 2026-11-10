import json
W=lambda n,d: json.dump(d,open(n,'w'),ensure_ascii=False,indent=1)
W('loc_palacio.json',{"id":"loc_palacio_de_prata","canon_ref":"loc_ars","name":"Palácio de Prata","kind":"edificio","parent":"loc_ars","fauna_band":None,"source_layer":"project",
 "state":"No alto da colina de Ars: muralha de pedra clara, torres de telhado de ardósia prateada, jardins em terraço, o Salão Grande, a capela de Milis, a ala do rei, as alas das consortes e a ala do herdeiro; centenas de criados, guardas da coroa em azul e prata","changes":[]})
W('loc_ala.json',{"id":"loc_ala_herdeiro","canon_ref":None,"name":"Ala do Herdeiro","kind":"edificio","parent":"loc_palacio_de_prata","fauna_band":None,
 "state":"Ala leste do Palácio de Prata, preparada por meses para a volta do príncipe: quarto de dormir com cama de dossel azul e janelas altas para o nascente, sala de banho de mármore branco com banheira funda aquecida por cristal de fogo, sala de estar, gabinete com estante vazia, copa e cozinha própria, quartos das criadas da ala no corredor de serviço; cheiro de cera nova e de lavanda nas roupas de cama","changes":[]})
pc=json.load(open('pc_don.json'))
pc['stats']['casual_feats']={
 "FOR":["Levanta com uma mão o canto da carruagem atolada, com os cavalos ainda atrelados","Fecha o punho num lingote de ferro e o ferro dobra"],
 "AGI":["Pega no ar as três taças que a criada derrubou antes de a primeira tocar o chão","Atravessa o salão cheio entre uma batida de coração e outra; o olho comum não acompanha"],
 "VIT":["Mergulha a mão na lareira para endireitar a lenha e a pele nem avermelha","Cavalga quatro dias sem dormir e desce do cavalo como quem desce da cama"],
 "INT":["Olha uma vez o livro-caixa de um ano inteiro e diz onde está o desvio","Desenha de memória a planta de um castelo que viu por fora, com o erro de fundação marcado"],
 "CON":["Sabe pela mana quantas pessoas há atrás da porta fechada e onde está cada uma","Corta a vela acesa ao meio sem apagar a chama"],
 "CAR":["Quando ele entra, a conversa do salão cai meio tom e todas as cabeças se viram sem saber por quê","Uma palavra baixa dele faz o guarda nervoso baixar a lança"]}
W('pc_don.json',pc)
W('npc_rei_aldric.json',{"id":"npc_rei_aldric","kind":"npc","canon_ref":None,"status":"alive",
 "profile":{"name":"Rei Aldric Asura","aliases":["Aldric"],"race":"race_humano","sex":"m","birth":{"year":395,"season":"inverno","day":20},"physically_adult":True,"origin":"native",
  "appearance":"Cinquenta e quatro anos, alto e ainda reto; cabelo negro-grisalho curto, barba aparada rente, olhos âmbar-dourados dos Asura, frios e pesados; rosto anguloso de nariz reto e boca fina que quase não se mexe quando fala",
  "build":"1,88 m, ombros largos de quem lutou na juventude, cintura engrossada pela mesa, mãos grandes e quietas",
  "marks":["um anel de sinete de ouro com o leão dos Asura que ele gira com o polegar quando decide","a cicatriz fina de um corte de espada no dorso da mão esquerda, da juventude"],
  "outfit":"gibão de veludo azul-escuro bordado de prata, manto curto de pele de arminho, botas de couro macio, a coroa fina de prata só nas audiências",
  "personality":"Frio, calculista e paciente; vê no filho o dragão de que o reino precisa e tem medo dele na mesma medida; não escolhe lado na sucessão: deixa os filhos se provarem",
  "voice":"Baixa e lenta, frases curtas; pergunta e espera em silêncio",
  "background":"Rei de Asura há vinte e dois anos; casou com Isolde Bluewolf e tomou consortes das grandes casas para segurar as facções; segura o reino mais rico do mundo pelo equilíbrio entre elas",
  "wants":"Um herdeiro que segure Asura depois dele, e que não o derrube antes da hora",
  "wound":"O próprio pai morreu envenenado por uma facção; desde então não confia em ninguém da corte",
  "topics":["a sucessão","o caixa da Coroa","as grandes casas"],
  "stance":{"admira":"quem mostra força sem pedir licença","teme":"um filho mais forte que o trono"},
  "social_category":"elite_mortal","fixed":["Rei de Asura"]},
 "stats":{"attributes":{"FOR":12,"AGI":11,"VIT":12,"INT":16,"CON":15,"CAR":17},"hp":{"current":12,"max":12},"mana":{"current":80,"max":80,"category":"media"},"ac":10,"physical_milestones":0},
 "abilities":{"disciplines":{},"silent_casting":[],"sword":{"school":"deus_espada","rank":"intermediario"},"touki":None,"techniques":[],"traits":[],"languages":["lingua_humana"]},
 "training":{},"inventory":{"carried":[],"equipped":{}},"location":"loc_palacio_de_prata","conditions":[],"injuries":[],"titles":[],"guild":{"rank":None,"completed":{},"consecutive":0},"faction_ids":[]})
W('npc_rainha_isolde.json',{"id":"npc_rainha_isolde","kind":"npc","status":"alive","stub":True,"profile":{"name":"Rainha Isolde Asura, nascida Bluewolf"}})
