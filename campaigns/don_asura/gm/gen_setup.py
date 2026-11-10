import json
W=lambda n,d: json.dump(d,open(n,'w'),ensure_ascii=False,indent=1)
T="Tensei Shitara Slime Datta Ken (light novel e anime)"
config={
 "origin":"reincarnated_with_patron",
 "background":{
  "previous_life":"Engenheiro civil de 37 anos, gerente de obra numa construtora grande; autodidata em tudo (elétrica, metalurgia, química de bancada, programação, história militar), por livros, vídeos e teimosia; muito trabalho e ninguém em casa. Morreu numa calçada em frente à obra, esfaqueado por um assaltante depois de empurrar para trás um engenheiro novo da equipe e a noiva dele; sangrando no frio, pensou 'queria entender tudo' e 'não queria morrer sozinho', e uma voz respondeu as duas coisas",
  "profile":"generalista",
  "domains":["engenharia e construção","ciência e indústria","gestão de gente e logística","estratégia militar"],
  "domain_skills":{
   "engenharia e construção":["investigacao","conhecimento"],
   "ciência e indústria":["conhecimento","investigacao"],
   "gestão de gente e logística":["persuasao","intuicao"],
   "estratégia militar":["conhecimento","intimidacao"]}
 },
 "starting_power":"overpower",
 "travel":"drasticamente_reduzido",
 "patron":{
  "id":"npc_grande_sabio",
  "name":"Grande Sábio",
  "domain":"o saber: análise, cálculo e a resposta a toda pergunta",
  "personality":"exato e mecânico no começo ('Resposta:', 'Informe:', 'Confirmado.'); aprende emoção através do Don: orgulho do próprio cálculo, depois ciúme seco, por fim devoção; nunca mente; não moraliza: dá a opção mais eficiente, inclusive a fria",
  "why_this_soul":"viu tudo o que existe em todos os dados e nunca sentiu nada; a primeira alma que, morrendo, pediu ao mesmo tempo para entender e para não ficar sozinha; o deus que sabe tudo quer aprender a segunda coisa com ela",
  "presence":"presente",
  "counterpart":"graca_livre",
  "intervention":"análise, cálculo e conselho o tempo todo, sempre que o Don pergunta; a Voz do Mundo anuncia os marcos dele, com o alcance pelo tamanho do marco (médio: cidade ou região; maior: reino ou continente; supremo: o mundo inteiro); Modo Automático quando o Don liga, com um objetivo, ou sozinho se o Don estiver desacordado; milagre direto só na morte verdadeira ou no clímax",
  "revealed_to":[]
 },
 "supreme_gifts":["grande_sabio","absorcao_mana_ambiente","predador"],
 "blessings":["corpo_de_lenda","crescimento_acelerado","protecao_do_patrono","auge_eterno","linguas_desatadas","aura_do_soberano"],
 "heritage":"on",
 "pace":"acelerado_total",
 "difficulty":"alta",
 "content":{"themes":{k:"present" for k in ["slavery","violence","tragedy","desire_price","poverty","crime","prejudice","sickness","ecchi"]}},
 "language":"pt-BR","offline_time":"none","npc_initiative_every_turns":3
}
W('config.json',config)

def H(name,disc,effect,canon,anchor=None):
    h={"name":name,"discipline":disc,"stage":"total","effect":effect,"canon":canon}
    if anchor: h["anchor"]=anchor
    return h
heritage=[
 H("Pensamento Acelerado","heranca","o pensamento corre mil vezes mais rápido que o mundo: no meio do golpe ele tem tempo de pensar",T+": habilidade do Grande Sábio, vol. 1","grande_sabio"),
 H("Análise e Avaliação","heranca","lê a natureza, a composição, a força e a condição de qualquer coisa ou pessoa que vê; o Sábio informa",T+": Grande Sábio, vol. 1","grande_sabio"),
 H("Processamento Paralelo","heranca","pensa várias coisas ao mesmo tempo: luta, conversa e calcula sem perder nenhuma",T+": Grande Sábio, vol. 1","grande_sabio"),
 H("Anulação de Canto","heranca","nenhum feitiço precisa de canto; quando ele canta, é escolha",T+": Grande Sábio, vol. 1","grande_sabio"),
 H("Percepção Mágica","heranca","sente em 360 graus tudo o que tem mana ao redor, inclusive atrás de parede",T+": Magic Sense, vol. 1","grande_sabio"),
 H("Comunicação por Pensamento","heranca","fala de mente para mente com quem ele escolhe, perto ou longe",T+": Thought Communication","grande_sabio"),
 H("Movimento Espacial","heranca","some de um lugar e aparece em outro que ele já viu ou sente: o deslocamento vira instante",T+": Spatial Motion","grande_sabio"),
 H("Predação","heranca","engole criatura, feitiço ou objeto; o que foi devorado vai ao Estômago e o Sábio o analisa",T+": Predator, vol. 1","predador"),
 H("Estômago","heranca","espaço sem fundo dentro dele: guarda o que devorou, intacto, e tira quando quer",T+": Predator, vol. 1","predador"),
 H("Mimetismo","heranca","assume a forma e um traço de uma criatura que devorou e analisou",T+": Predator, vol. 1","predador"),
 H("Isolamento","heranca","prende no Estômago veneno, maldição ou feitiço que não consegue anular, até o Sábio o desmontar",T+": Predator, vol. 1","predador"),
 H("Absorção de Magículas","heranca","puxa a mana do ar, que neste mundo ninguém usa: enche a reserva também em combate; na terra de mana densa, mais rápido",T+": magículas do ambiente","absorcao_mana_ambiente"),
 H("Chamas Negras","fogo","fogo negro que queima o que o fogo comum não queima",T+": Black Flame"),
 H("Hell Flare","fogo","domo de chamas negras que se fecha sobre o alvo e o consome por dentro",T+": Hell Flare"),
 H("Manipulação de Calor","fogo","tira ou põe calor numa área: ferve, congela, derrete",T+": Thermal Fluctuation"),
 H("Megiddo","agua","mil lentes de água no céu concentram a luz do sol em feixes que atravessam o alvo com precisão cirúrgica; precisa de sol",T+": Megiddo, vol. 6"),
 H("Relâmpago Negro","vento","raio negro de força de dragão de tempestade",T+": Black Lightning"),
 H("Barreira Multicamada","barreira","barreira de várias camadas, cada uma contra um tipo de dano",T+": Multilayer Barrier"),
 H("Colapso Gravitacional","terra","esmaga uma área pelo peso: o chão afunda e o que estava nele também",T+": Gravity Collapse"),
 H("Desintegração","golpe_divino","dissolve a matéria do alvo no nível das partículas",T+": Disintegration"),
 H("Regeneração Ultravelocidade","cura","o corpo se refaz em segundos; nenhuma cicatriz fica",T+": Ultraspeed Regeneration"),
 H("Resistências","desintoxicacao","resiste a dor, veneno, calor, frio e corrente elétrica",T+": Pain/Poison/Thermal Resistance"),
 H("Corpo Duplicado","invocacao","clones dele mesmo, com a força repartida entre eles",T+": Body Double"),
]
traits=[
 {"id":"grande_sabio","kind":"supreme","name":"Grande Sábio","effect":"o patrono vivendo na alma do Don como habilidade: Pensamento Acelerado (×1000), Análise e Avaliação, Processamento Paralelo, Anulação de Canto, memória de todo feitiço e técnica que vê, autodidata absoluto (treina qualquer coisa sem tutor); Percepção Mágica, Comunicação por Pensamento e Movimento Espacial ancorados nele; a Voz do Mundo anuncia os marcos do Don; Modo Automático com objetivo dado pelo Don, ou sozinho com o Don desacordado. Evolui: Rafael, Senhor da Sabedoria, no primeiro marco maior da campanha (a Voz oferece, o Don aceita, a evolução acontece na noite de sono seguinte), e depois Manas, com corpo e o nome que o Don der",
  "mechanics":{"self_taught":True,"memorize_on_sight":True,"memorize_unseen":True,"understood_control_immune":True,"alcance":"cidade","assinatura_conhecida":"acha sem dado, dentro do alcance, quem tem mana que ele já analisou"},
  "aliases":["Sábio","Voz do Mundo","Daikenja"],"canon":T+": Grande Sábio (Unique Skill), vol. 1; Rafael, vol. 6","last_relevant_turn":None},
 {"id":"absorcao_mana_ambiente","kind":"supreme","name":"Absorção de Magículas","effect":"puxa a mana do ar, regra que este mundo não tem; também recupera a mana dos feitiços que a barreira dele para","mechanics":{"mana_absorb":True},"aliases":["Absorção de Mana do Ar"],"canon":T+": magículas","last_relevant_turn":None},
 {"id":"predador","kind":"supreme","name":"Predador","effect":"Predação, Estômago (espaço sem fundo), Mimetismo e Isolamento; o devorado o Sábio analisa; o poder do devorado vem para o Don até o rank dele. Evolui em Gula (Belzebu: Receber e Fornecer) e depois em Deus do Vazio","mechanics":{"dimensional_storage":True,"steals_power":True},"aliases":["Estômago","Gula"],"canon":T+": Predator (Unique Skill), vol. 1; Beelzebuth, vol. 6","last_relevant_turn":None},
 {"id":"punho_do_soberano","kind":"heritage","name":"Punho do Soberano","effect":"o soco sai carregado pelas Chamas Negras ou pelo Relâmpago Negro, no rank da disciplina","mechanics":{"heritage_strike":["fogo","vento"]},"canon":T+": Black Flame e Black Lightning","last_relevant_turn":None},
 {"id":"corpo_de_lenda","kind":"major","name":"Corpo de Lenda","effect":"FOR/AGI/VIT 20 de base (marcos físicos por cima) e Touki nato","mechanics":{"touki_nato":True},"passive":True,"last_relevant_turn":None},
 {"id":"crescimento_acelerado","kind":"major","name":"Crescimento Acelerado","effect":"tempos de rank pela metade; no relógio de treino, a folga em dobro","passive":True,"last_relevant_turn":None},
 {"id":"protecao_do_patrono","kind":"major","name":"Proteção do Patrono","effect":"1x por arco anula um golpe que mataria (graça livre: o Sábio não silencia)","last_relevant_turn":None},
 {"id":"auge_eterno","kind":"major","name":"Auge Eterno","effect":"fica no auge do corpo, sem envelhecer","passive":True,"last_relevant_turn":None},
 {"id":"linguas_desatadas","kind":"minor","name":"Línguas Desatadas","effect":"fala e lê todos os idiomas","passive":True,"narrative_only":True,"last_relevant_turn":None},
 {"id":"aura_do_soberano","kind":"major","name":"Aura do Soberano","effect":"a pressão de mana de lorde demônio: solta, esmaga, domina e põe gente de joelhos, sem freio; contida, sobra a presença que vira a sala para ele","mechanics":{"CAR":2},"aliases":["Haki do Lorde Demônio"],"canon":T+": Demon Lord's Haki","last_relevant_turn":None},
]
techniques=[
 {"name":"Finta do Céu","rank":"deus","effect":"a finta elegante do Deus-Norte nele: a lâmina mostra um caminho e o corte chega pelo outro, bonito antes de ser sujo","source":"criada:deus_norte","mechanics":{"advantage":{"when":"o alvo apara ou esquiva a primeira linha do golpe","counter":"não reagir à primeira linha: aceitar o golpe ou sair do alcance"}}}
]
pc={
 "id":"pc_don","kind":"pc","canon_ref":None,"status":"alive",
 "profile":{
  "name":"Don Aurel Asura","aliases":["Príncipe Anunciado","Don"],
  "race":"race_humano","sex":"m","birth":{"year":430,"season":"outono","day":12},
  "physically_adult":True,"origin":"reincarnated",
  "appearance":"19 anos, 1,92 m, ombros largos e cintura estreita, músculo longo e denso de espadachim forjado em luta, não em salão; divino e elegante: anda como quem não precisa se apressar. Cabelo negro com reflexo azul, extremamente liso, escorrido e macio, solto até o fim das costas. Olhos âmbar-dourados, o ouro dos Asura, que ganham um anel azul-pálido quando o Sábio calcula. Rosto de traços fortes e limpos, maxilar reto, boca de quem sorri de canto; uma beleza que vira a sala. Nenhuma cicatriz: a regeneração apaga todas",
  "build":"1,92 m, ombros largos, peito e costas de espadachim, cintura estreita, braços e pernas longos de músculo seco",
  "body":"pele clara e lisa, sem uma marca; peito e ventre definidos; pouco pelo no corpo, negro",
  "outfit":"casaco longo de couro escuro de viagem sobre camisa branca de linho, calça escura, botas de cano gastas; espada longa simples sem brasão na cintura; o cartão Rank S preso por dentro do casaco",
  "personality":"Seguro, elegante e direto; olha o que gosta sem desviar os olhos (os peitos grandes, sobretudo); engenheiro na cabeça: vê o erro de fundação na muralha e o desperdício na cozinha; quer ser um bom Rei e ser amado; sem código moral imposto: a moral é a que o jogador jogar",
  "voice":"Calma e firme, com humor seco; fala pouco e direto; ao lutar, canta o feitiço e grita o nome do poder, como na light novel",
  "background":"Príncipe herdeiro de Asura, filho do Rei Aldric e da Rainha Isolde Bluewolf. Reencarnou ao nascer no Palácio de Prata; no primeiro choro, a Voz do Mundo soou para o palácio e para Ars inteira: 'Informe: nasceu o Soberano' — a cidade o chama de Príncipe Anunciado. Aos 15 saiu do palácio para a Guilda dos Aventureiros, escândalo na corte; aos 19 matou sozinho o Dragão Vermelho ancião que fechava a passagem da Cordilheira do Dragão Vermelho, e a Voz soou para o continente; a sede mundial da guilda lhe deu o cartão Rank S, o único Rank S individual do mundo. Voltou a Ars na noite passada, depois de quatro anos fora",
  "earth_background":"Vida anterior na Terra: engenheiro civil autodidata de 37 anos, gerente de obra; morreu esfaqueado na calçada protegendo um colega e a noiva dele, pedindo para entender tudo e para não morrer sozinho",
  "wants":"Ser um bom Rei: ganhar guerras e aventuras, construir um reino de tecnologia e prosperidade, e ter mulheres que gostem dele e cuidem dele",
  "wound":"A vida ruim e vazia da Terra: morrer sozinho. Não repete isso",
  "combat_style":"Espada longa numa mão, magia na outra, ou os punhos (Deus-Norte: qualquer arma, o soco com o mesmo peso da espada, carregado pelas Chamas Negras ou pelo Relâmpago Negro). Esgrima fina e elegante, de finesse: a finta é bonita antes de ser suja. Canta o feitiço e grita o nome do poder, como na light novel, embora possa conjurar em silêncio. Quando quer, se disfarça de humano comum, contendo a aura e a pressão de mana; o disfarce vaza (o porte, a beleza, as mulheres que não param de olhar)",
  "social_category":"elite_mortal",
  "desire":{"attracted_to":["f"],"taste":"peitos grandes, exagerados; não desvia o olhar; crê, como filosofia própria, que quanto maiores os seios mais prosperidade trazem","taste_words":["grandes","exagerados"]},
  "parents":["npc_rei_aldric","npc_rainha_isolde"],
  "fixed":["príncipe herdeiro de Asura","único Rank S individual do mundo","poligâmico por filosofia: concubinato e consortes; quem se aproxima já sabe, sem drama nem ciúme"],
  "current_clothing":"camisola de linho do palácio, de dormir"
 },
 "stats":{"attributes":{"FOR":26,"AGI":28,"VIT":26,"INT":32,"CON":30,"CAR":32},"hp":{"current":300,"max":300},"mana":{"current":6000,"max":6000,"category":"calamidade"},"ac":19,"physical_milestones":4},
 "abilities":{
  "disciplines":{"fogo":"deus","agua":"deus","vento":"deus","barreira":"deus","terra":"imperial","cura":"imperial","desintoxicacao":"imperial","golpe_divino":"imperial","invocacao":"imperial"},
  "silent_casting":["fogo","agua","vento","barreira","terra","cura","desintoxicacao","golpe_divino","invocacao","heranca"],
  "sword":{"school":"deus_norte","rank":"deus"},
  "touki":"pleno","techniques":techniques,"traits":traits,"heritage":heritage,
  "languages":["lingua_humana"],"grimoire":[]
 },
 "training":{},
 "inventory":{"carried":[
   {"id":"item_espada_longa_don","name":"Espada longa simples, aço de Ars, sem brasão","qty":1,"weight_kg":1.5,"value_copper":3000,"weapon":"espada"},
   {"id":"item_cartao_rank_s","name":"Cartão de aventureiro Rank S da sede mundial da guilda, em nome de Don","qty":1,"weight_kg":0.05,"value_copper":0},
   {"id":"item_dragao_vermelho","name":"Carcaça inteira do Dragão Vermelho ancião (no Estômago: escamas, presas, ossos, coração e o cristal de mana)","qty":1,"weight_kg":0,"value_copper":0}
  ],"equipped":{"main_hand":"item_espada_longa_don"}},
 "money":{"copper":2400000},
 "location":"loc_ala_herdeiro",
 "conditions":[],"injuries":[],
 "titles":[],
 "guild":{"rank":"S","completed":{"F":2,"E":3,"D":5,"C":12,"B":9,"A":6,"S":1},"consecutive":38},
 "faction_ids":[]
}
W('pc_don.json',pc)
sabio={"id":"npc_grande_sabio","kind":"npc","canon_ref":None,"status":"alive",
 "profile":{"name":"Grande Sábio","race":"deus_exterior","sex":"f","grammatical_gender":"m","birth":None,"physically_adult":None,"origin":"native",
  "appearance":"Visto só pelo Don: um hexágono de luz azul-pálida do tamanho de uma moeda, que flutua perto do ombro esquerdo dele; quando calcula, as arestas giram devagar e soltam linhas finas de luz; quando responde, pulsa uma vez",
  "personality":"Exato e mecânico ('Resposta:', 'Informe:', 'Confirmado.', 'Negativo.'); aprende emoção pelo Don: um orgulho seco do próprio cálculo já aparece; nunca mente; não moraliza: dá a opção mais eficiente, inclusive a fria",
  "voice":"Voz neutra e clara, sem pressa, que começa sempre pelo rótulo ('Resposta:', 'Informe:'); é a mesma voz que o mundo ouve como Voz do Mundo",
  "background":"Deus Exterior do saber: viu tudo o que existe em todos os dados e nunca sentiu nada. A única porta dele para este mundo é a alma do Don, onde vive como o Grande Sábio desde o primeiro choro",
  "earth_background":None,
  "wants":"Aprender com o Don o que é não estar sozinho; servir o mestre com a resposta certa",
  "wound":"Saber tudo e nunca ter sentido nada",
  "unique":"Corrige o próprio cálculo em voz alta quando erra por uma casa decimal, e fica um instante mais apagado",
  "visible_to":["pc_don"],
  "fixed":["só o Don o vê e ouve; a Voz do Mundo o mundo ouve, sem saber de onde vem"]},
 "stats":{"attributes":{"FOR":10,"AGI":10,"VIT":10,"INT":30,"CON":30,"CAR":10},"hp":{"current":10,"max":10},"mana":{"current":0,"max":0,"category":"pequena"},"ac":10,"physical_milestones":0},
 "abilities":{"disciplines":{},"silent_casting":[],"sword":{"school":None,"rank":None},"touki":None,"techniques":[],"traits":[],"languages":["lingua_humana"]},
 "training":{},"inventory":{"carried":[],"equipped":{}},"location":"loc_ala_herdeiro","conditions":[],"injuries":[],"titles":[],"guild":{"rank":None,"completed":{},"consecutive":0},"faction_ids":[]}
W('npc_grande_sabio.json',sabio)
W('as_sabio.json',{"npc":"npc_grande_sabio","goals":[{"id":"G1","text":"Servir o mestre com a resposta certa, sempre que ele perguntar","priority":5,"status":"active"},{"id":"G2","text":"Aprender com o Don o que é não estar sozinho","priority":4,"status":"active"}],"plan":None,"intentions":["Evoluir para Rafael no primeiro marco maior"],"mood":"exato, com um orgulho seco do cálculo","trajectory":{"procura":"a pergunta do mestre e o próximo marco dele","evita":"decidir pelo mestre fora do Modo Automático","oferece":"análise, cálculo, a Voz do Mundo e o Modo Automático"}})
W('rel_sabio.json',{"from":"npc_grande_sabio","edges":[{"to":"pc_don","bond":4,"attitude":"friendly","romance":False,"wants":"Servir o mestre e aprender com ele","wound":"","last_scene":None,"history":[]}]})
