import os,re,json,sys
from PIL import Image
raw='/tmp/simg/raw'; out='/home/claude/build/site/img'
files=[f[:-4] for f in os.listdir(raw) if f.endswith('.png') and not f.endswith('_m.png')]
pairs=[f for f in files if os.path.exists(f'{raw}/{f}_m.png') or True]
rx=re.compile(r'^(?P<n>.+?)(?:_(?P<g>ASA|ASE|\d+))?(?:_s(?P<s>[mf]))?(?:_p(?P<p>\d+))?(?:_v(?P<v>\d+))?(?:_va(?P<va>.+))?$')
info={}
for f in files:
    m=rx.match(f); d=m.groupdict()
    if d['p'] or d['v']: continue
    if d['g'] and d['g'] not in('ASA','ASE'): continue
    info[f]=d
def best(name,game,variants):
    c=[]
    for f,d in info.items():
        if d['n']!=name: continue
        if d['g'] and d['g']!=game.upper(): continue
        if d['va'] and d['va'] not in variants: continue
        score=(2 if d['g'] else 0)+(4 if d['va'] else 0)-(1 if d['s'] else 0)
        c.append((score,f))
    return max(c)[1] if c else None
used=set();res={}
for g in ('ase','asa'):
    p=f'/home/claude/build/site/{g}.json'; L=json.load(open(p))
    for o in L:
        b=best(o['n'],g,o['v'])
        if b: o['img']=b; used.add(b)
        else: o.pop('img',None)
    with open(p,'w') as fh: fh.write('[\n'+',\n'.join(json.dumps(o,separators=(',',':'),ensure_ascii=False) for o in L)+'\n]\n')
    print(g, sum(1 for o in L if 'img' in o), len(L), sum(1 for o in L if 'img' in o and o['main']), sum(o['main'] for o in L))
ok=set()
for f in sorted(used):
    safe=re.sub(r'[^A-Za-z0-9_-]+','-',f)
    try:
        if os.path.exists(f'{out}/{safe}.webp'): ok.add(f); continue
        im=Image.open(f'{raw}/{f}.png').convert('RGBA'); im.save(f'{out}/{safe}.webp','WEBP',quality=82,method=4)
        if os.path.exists(f'{raw}/{f}_m.png'):
            mk=Image.open(f'{raw}/{f}_m.png').convert('RGB').resize(im.size); mk.save(f'{out}/{safe}_m.webp','WEBP',lossless=True,method=4)
        ok.add(f)
    except Exception as e: print('fail',f,e)
# rewrite with safe names and mask flag
for g in ('ase','asa'):
    p=f'/home/claude/build/site/{g}.json'; L=json.load(open(p))
    for o in L:
        if 'img' in o:
            if o['img'] in ok:
                f=o['img']; o['img']=re.sub(r'[^A-Za-z0-9_-]+','-',f)
                if not os.path.exists(f'{raw}/{f}_m.png'): o['nm']=1
            else: del o['img']
    with open(p,'w') as fh: fh.write('[\n'+',\n'.join(json.dumps(o,separators=(',',':'),ensure_ascii=False) for o in L)+'\n]\n')
