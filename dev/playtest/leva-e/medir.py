"""Extrai métricas e recusas das evidências efetivamente registradas."""
import json, sys
from pathlib import Path
from collections import Counter, defaultdict

OUT=Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
def rows(pattern):
    records=[];bad=[]
    for p in sorted(OUT.glob(pattern)):
        for n,line in enumerate(p.read_text(encoding='utf-8').split('\n'),1):
            if not line:continue
            try:
                value=json.loads(line);value['_log']=f'{p.name}:{n}';records.append(value)
            except json.JSONDecodeError:bad.append({'file':p.name,'line':n,'fragment':line})
    return records,bad
commands,bad=rows('comandos*.jsonl')
cases,bad_cases=rows('casos*.jsonl')
byturn={(x['profile'],x['turn']):x for x in cases}
applied=defaultdict(list)
for p in (OUT/'evidencias').glob('*/T*.json'):
    if not (p.stem.startswith('T') and p.stem[1:].isdigit()): continue
    d=json.loads(p.read_text(encoding='utf-8'))
    row=byturn.get((p.parent.name,d['turn']))
    if row: applied[(p.parent.name,row['case'])].append(d['turn'])
errors=[]; seeds=[]
for i,x in enumerate(commands,1):
    result=x.get('result',{})
    for error in result.get('errors',[]):
        errors.append({'command':x['_log'],'profile':x['profile'],'args':x['args'],**error})
    for line in x.get('human','').splitlines():
        if '🌱' in line: seeds.append({'command':x['_log'],'profile':x['profile'],'args':x['args'],'line':line})
summary={'turns':[{'profile':p,'case':c,'count':len(ts),'turns':sorted(ts)} for (p,c),ts in sorted(applied.items())],
         'error_occurrences':len(errors),'error_codes':dict(Counter(e['code'] for e in errors)),
         'seeds':seeds,'human_new':sum(x['args'][:2]==['turn','new'] and 'human' in x for x in commands),
         'json_new':sum(x['args'][:2]==['turn','new'] and 'result' in x for x in commands),
         'damaged_log_records':bad,'damaged_case_records':bad_cases}
(OUT/'metricas.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines=['# Recusas observadas','', 'Ocorrências por comando, inclusive correções de execução e sondas. A classificação causal fica no relatório.','']
for e in errors:
    lines += [f'## Comando {e["command"]} · perfil {e["profile"]} · {e["code"]}', '', '`'+' '.join(e['args'][:4])+'`', '', e['message'], '']
(OUT/'recusas.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
