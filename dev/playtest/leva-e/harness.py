"""Medição descartável da leva E; nunca executa engine no repositório."""
import sys, os, json, subprocess, shutil, hashlib
from pathlib import Path

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[2]
sys.path.insert(0, str(REPO / 'dev/playtest'))
from driver import E, load, load_turn
BASE = json.loads((OUT / 'baseline.json').read_text(encoding='utf-8'))
PROFILE = os.environ.get('E_PROFILE', 'A')
ROOT = Path(BASE['roots'][PROFILE]['root']).resolve()
CAMP = BASE['roots'][PROFILE]['camp']
os.environ['RPG_ROOT'] = str(ROOT)
os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

def G(*args):
    assert Path(os.environ['RPG_ROOT']).resolve() == ROOT != REPO.resolve()
    result = E(*map(str,args), ok=False)
    with (OUT/f'comandos-{PROFILE}.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps({'profile':PROFILE,'root':str(ROOT),'args':args,'result':result},ensure_ascii=False)+'\n')
    return result

def show(*args):
    r=G(*args)
    print(json.dumps(r,ensure_ascii=False,indent=2))
    return r

def H(*args):
    assert Path(os.environ['RPG_ROOT']).resolve() == ROOT != REPO.resolve()
    p=subprocess.run([sys.executable,'-m','engine',*args],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',env=os.environ.copy())
    with (OUT/f'comandos-{PROFILE}.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps({'profile':PROFILE,'root':str(ROOT),'args':args,'human':p.stdout,'stderr':p.stderr,'returncode':p.returncode},ensure_ascii=False)+'\n')
    print(p.stdout+p.stderr)
    return p

def read(rel):
    return load(CAMP,rel)

def command_entries():
    rows=[]
    for p in [OUT/'comandos.jsonl',*sorted(OUT.glob('comandos-?.jsonl'))]:
        if not p.exists():continue
        for line in p.read_text(encoding='utf-8').split('\n'):
            if not line:continue
            try:rows.append(json.loads(line))
            except json.JSONDecodeError:pass  # original preservado; colisão documentada
    return rows

def new(text,kind='social.talk',case='preparo'):
    # Também mede a saída humana: o --json do driver omite pistas de apresentação.
    assert Path(os.environ['RPG_ROOT']).resolve() == ROOT != REPO.resolve()
    tid='T'+str(read('campaign.json')['counters']['turn']).zfill(6)
    args=['turn','new',CAMP,'--input',text,'--type',kind]
    p=subprocess.run([sys.executable,'-m','engine',*args],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',env=os.environ.copy())
    with (OUT/f'comandos-{PROFILE}.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps({'profile':PROFILE,'root':str(ROOT),'args':args,'human':p.stdout,'stderr':p.stderr,'returncode':p.returncode},ensure_ascii=False)+'\n')
    if p.returncode: raise RuntimeError(p.stdout+p.stderr)
    with (OUT/f'casos-{PROFILE}.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps({'profile':PROFILE,'case':case,'turn':tid,'input':text},ensure_ascii=False)+'\n')
    print(tid,'\n'.join(x for x in p.stdout.splitlines() if '🌱' in x or '🧭' in x or x.startswith('📍')))
    return tid

def add(tid,lines):
    p=ROOT/'pieces.txt'
    p.write_text('\n'.join(lines),encoding='utf-8')
    r=G('turn','add',CAMP,'@'+str(p))
    print(json.dumps({'add':tid,'ok':r['ok'],'errors':r['errors'],'warnings':r['warnings'],'pending':(r.get('data') or {}).get('pending',[])},ensure_ascii=False))
    return r

def seal(tid):
    r=G('apply',CAMP,tid)
    print(json.dumps({'apply':tid,'ok':r['ok'],'errors':r['errors'],'warnings':r['warnings'],'tick':(r.get('data') or {}).get('world_tick')},ensure_ascii=False))
    if r['ok']:
        dest=OUT/'evidencias'/PROFILE
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/'campaigns'/CAMP/'turns'/f'{tid}.json',dest/f'{tid}.json')
    return r

def sh(value): return "'"+str(value).replace("'", "'\"'\"'")+"'"
def q(value): return sh(json.dumps(value,ensure_ascii=False,separators=(',',':')))

def op(action,target,path=None,value=None,reason='preparo sintético de playtest',by='gm'):
    s=f'op {action} {target}'
    if path is not None: s+=' '+sh(path)
    if value is not None: s+=' '+q(value)
    return s+' --reason '+sh(reason)+' --by '+by

def finish(tid,narrative,options,minutes=0,extra=None,situation=None):
    lines=list(extra or [])
    lines += ['set resolution '+q(situation or narrative.split('\n')[0]),
              'set scene.situation '+q(situation or narrative.split('\n')[0]),
              'set time.advance_minutes '+str(minutes),
              'menu '+' '.join(sh(x) for x in options)+' --free',
              'set narrative '+q(narrative+'\n\n'+'\n'.join(f'{i+1}. {x}' for i,x in enumerate(options))+f'\n{len(options)+1}. Outra ação (descreva)')]
    r=add(tid,lines)
    return seal(tid) if r['ok'] else r

def event(text,actors='pc_don',witnesses=None,kind='discovery',importance=3,extra=None,off=False):
    s='event '+kind+' '+sh(text)+' --actors '+actors+' --importance '+str(importance)
    if witnesses: s+=' --witnesses '+witnesses
    if extra: s+=' --extra '+q(extra)
    if off: s+=' --offscreen'
    return s

def know(holder,text,about='',source='deduced',secret=False,label=None,via=None):
    s='know '+holder+' '+sh(text)+' --source '+source
    if about: s+=' --about '+about
    if secret: s+=' --secret'
    if label: s+=' --label '+label
    if via: s+=' --via '+via
    return s

def sage(text,uses=None,initiative=False,refused=None):
    s='npc npc_grande_sabio '+sh(text)+' --checked --keeps '+sh('É a habilidade interna executando a consulta autorizada; não adquiriu um objetivo independente.')
    if uses: s+=' --uses '+uses
    if initiative: s+=' --initiative --motive G1'
    if refused: s+=' --refused '+sh(refused)
    return s

if __name__=='__main__':
    show(*sys.argv[1:])
