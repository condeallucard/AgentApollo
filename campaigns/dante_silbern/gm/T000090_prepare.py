import copy,json
from pathlib import Path
from engine.campaign import Campaign
from engine import turns
c=Campaign.open('dante_silbern')
template=json.loads(Path('universes/mushoku_tensei/templates/character.json').read_text(encoding='utf-8'))
f=copy.deepcopy(template)
f.update(id='npc_frida',kind='npc',location='loc_guilda_ars')
f['profile'].update(name='Frida',race='race_bestial',sex='f',birth={'year':423,'season':'outono','day':8},physically_adult=True,appearance='Mulher bestial adulta de orelhas de cão caídas, cabelo castanho cortado na altura do queixo, olhos castanhos, casaco de couro curtido pela chuva e duas facas curtas no cinto.',personality='Prática, orgulhosa do trabalho bem feito; conhece os próprios limites e não inventa graduação.',voice='Direta, fala com cuidado quando o assunto é a própria formação.',background='Aventureira de Ars que Gerard viu derrubar dois oponentes com facas e cabo de faca; aprendeu combate em trabalhos de estrada, sem filiação a uma das três escolas.',wants='Conseguir trabalhos de combate e escolta compatíveis com a própria capacidade.',wound='Não admite ser tratada como incapaz só por não ter mestre de escola.',topics=['serviços de escolta','combate com facas','trabalho de estrada'],build='Adulta de 1,72 m, ombros e braços firmes de combatente, pernas musculosas, postura equilibrada.')
f['stats']['attributes'].update(FOR=14,AGI=16,VIT=13,INT=11,CON=14,CAR=11)
f['abilities']['sword']={'school':None,'rank':'intermediario'}
f['stats']['hp']={'current':12,'max':12}
f['inventory']['carried']=[{'id':'facas_frida','name':'Duas facas curtas de combate','qty':2,'weight_kg':0.5,'value_copper':0,'weapon':'adaga'}]
o=copy.deepcopy(template)
o.update(id='npc_otto_curtidor',kind='npc',location='loc_oficina_otto_rio')
o['profile'].update(name='Otto, o curtidor',race='race_humano',sex='m',birth={'year':399,'season':'verao','day':12},physically_adult=True,appearance='Homem humano adulto de cabelo grisalho ralo, barba curta cinzenta e antebraços grossos; mãos manchadas de curtume, avental de couro escuro sobre camisa arregaçada.',personality='Paciente ao explicar o ofício, atento a desperdício e a danos no material; distingue o que sabe fazer do que cabe a um armeiro.',voice='Rouca, frases práticas, aponta o material enquanto explica.',background='Curtidor de Ars junto ao rio; limpa, seca e vende placas de monstros para compradores de fora. Pernida observou seu trabalho no dia anterior; não faz armadura de quitina.',wants='Preparar e vender bom material de monstro sem perder peças por tratamento errado.',wound='Detesta ver placa boa estragada por quem a corta sem conhecer as camadas.',topics=['limpeza de carapaça','secagem e conservação','venda de placas'],build='Homem de 1,68 m, tronco largo, barriga arredondada sob o avental, braços fortes de ofício.')
o['stats']['attributes'].update(FOR=13,VIT=12,INT=12,CON=13)
o['stats']['hp']={'current':12,'max':12}
base=Path('campaigns/dante_silbern/gm')
for name,data in [('T000090_frida',f),('T000090_otto_curtidor',o)]:
    (base/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
lines=[
'op create npc_frida --from campaigns/dante_silbern/gm/T000090_frida.json',
'op create npc_otto_curtidor --from campaigns/dante_silbern/gm/T000090_otto_curtidor.json',
'''op create loc_oficina_otto_rio '{"id":"loc_oficina_otto_rio","name":"Oficina de Otto, o curtidor, junto ao rio de Ars","kind":"oficina","parent":"loc_ars","canon_ref":null,"state":"Oficina aberta pela manhã, com bancada de raspar, faca curva, água de lavagem e placas de monstro secando em suportes; trabalha limpeza, conservação e revenda, sem produzir armaduras.","changes":[]}' ''',
'''op create agent_state/npc_frida '{"npc":"npc_frida","goals":[],"intentions":["Escolher serviço adequado no quadro"],"mood":"atenta aos Quincy","trajectory":"Trabalha em escoltas e procura aprimorar o combate com facas"}' ''',
'''op create agent_state/npc_otto_curtidor '{"npc":"npc_otto_curtidor","goals":[],"intentions":["Terminar a limpeza das placas na bancada e orientar Pernida sobre o ofício"],"mood":"concentrado no trabalho","trajectory":"Limpa e conserva material de monstro para vender a compradores de fora"}' ''',
'''op append relationships/npc_pernida edges '{"to":"npc_otto_curtidor","bond":0,"attitude":"friendly","romance":false,"wants":"Aprender como limpa e conserva carapaças"}' ''',
'''op create relationships/npc_otto_curtidor '{"from":"npc_otto_curtidor","edges":[{"to":"npc_pernida","bond":0,"attitude":"friendly","romance":false,"wants":"Que observe sem desperdiçar o material"}]}' '''
]
r=turns.add_pieces(c,lines)
print(r)

