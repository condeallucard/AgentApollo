import json, shlex
from pathlib import Path
from engine.campaign import Campaign
from engine.memory import session_review
c=Campaign.open('dante_silbern')
root=Path('campaigns/dante_silbern')
lines=[]
def piece(*args): lines.append(shlex.join([str(a) if not isinstance(a,(dict,list)) else json.dumps(a,ensure_ascii=False) for a in args]))
for item in session_review(c)['bonds']:
    npc=item['npc']; rel='relationships/'+npc
    doc=c.load(rel+'.json',{})
    edges=doc.get('edges',[])
    edge=next((e for e in edges if e.get('to')=='pc_dante'),None)
    if not doc:
        piece('op','create',rel,{'from':npc,'edges':[]})
    if edge is None:
        piece('op','append',rel,'edges',{'to':'pc_dante','bond':0,'attitude':'neutral','romance':False,'wants':'','wound':'','last_scene':None,'history':[]})
    piece('op','append',rel,'edges[to=pc_dante].history',{'session':'S0001','turn':'T000082','change':0,'reason':'Revisão da sessão: mantém nível estabelecido; trabalho pago, rumores e convivência não justificam aumento automático.'})
    known=c.load('knowledge/'+npc+'.json',{}).get('items',[])
    valid=[k for k in known if k.get('source')=='witnessed' and not k.get('retracted')]
    if valid:
        if not isinstance(c.load('agent_state/'+npc+'.json',{}).get('reflections'),list):
            piece('op','set','agent_state/'+npc,'reflections',[],'--by','npc:'+npc)
        k=valid[-1]
        piece('op','append','agent_state/'+npc,'reflections',{'session':'S0001','text':'Guarda como lembrança da sessão: '+k['belief'],'from_knowledge':[k['id']]},'--by','npc:'+npc)
piece('set','relevant','false')
piece('set','resolution','Encerramento: revisão dos vínculos mantidos no nível estabelecido e reflexões baseadas apenas no conhecimento de cada NPC. Sem avanço de tempo, fama ou cena.')
(root/'gm/fechamento_s0001_lote.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Lote de fechamento preparado:',len(lines),'operações.')

