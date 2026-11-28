import json,sys
src=sys.argv[1]
ase=json.load(open(src+'/values.json')); asa=json.load(open(src+'/asa.json'))
colors=ase['colorDefinitions']
dyesE=ase['dyeDefinitions']; dyesA=asa['dyeDefinitions']
def nk(x): return x.lower().replace(' ','').replace('gray','grey')
cname={}
for i,c in enumerate(colors): cname[c[0]]=i; cname.setdefault(nk(c[0]),i)
def cid(c): return cname.get(c, cname.get(nk(c)))
def conv(s):
    o={'bp':s['blueprintPath'].rsplit('.',1)[-1],'p':s['blueprintPath'],'n':s['name'],'v':s.get('variants',[]),'s':s['fullStatsRaw'],'d':s.get('displayedStats',927)}
    if s.get('TamedBaseHealthMultiplier',1)!=1: o['h']=s['TamedBaseHealthMultiplier']
    if 'statImprintMult' in s: o['im']=s['statImprintMult']
    if s.get('noGender'): o['ng']=1
    if s.get('isFlyer'): o['f']=1
    if 'statNames' in s: o['sn']=s['statNames']
    if s.get('skipWildLevelStats'): o['sk']=s['skipWildLevelStats']
    if s.get('statLevelUpsAdditive'): o['la']=sum(1<<int(k) for k,v in s['statLevelUpsAdditive'].items() if v)
    if s.get('mutationMult'): o['mm']=s['mutationMult']
    if s.get('statCaps'): o['cap']={int(k):v for k,v in s['statCaps'].items()}
    b=s.get('breeding')
    if b: o['b']=[round(b.get(k,0) or 0,1) for k in ('gestationTime','incubationTime','maturationTime','matingCooldownMin','matingCooldownMax','eggTempMin','eggTempMax')]
    t=s.get('taming') or {}
    o['t']=[1 if t.get('violent') else 0, 1 if t.get('nonViolent') else 0]
    if 'immobilizedBy' in s: o['ib']=s['immobilizedBy']
    if s.get('colors'):
        rr=[]
        for r in s['colors']:
            if not r: rr.append(None); continue
            rr.append([r.get('name',''),[cid(c) for c in (r.get('colors') or []) if cid(c) is not None]])
        o['c']=rr
    return o
base={s['blueprintPath']:s for s in ase['species']}
asaSp={}
for s in asa['species']:
    bp=s['blueprintPath']
    m=dict(base.get(bp,{})); m.update(s)
    if 'name' in m and 'fullStatsRaw' in m: asaSp[bp]=m
aseL=[conv(s) for s in ase['species']]
# ASA: ASE species not overridden kept too (like ASB), overrides replaced
asaNew=[conv(m) for bp,m in asaSp.items() if bp not in base]
keys={(o['n'],tuple(o['v'])) for o in asaNew}
asaL=[o for o in (conv(asaSp.get(bp,s)) for bp,s in base.items()) if (o['n'],tuple(o['v'])) not in keys]+asaNew
def lin(v): return v*12.92 if v<=0.0031308 else 1.055*v**(1/2.4)-0.055
def hx(c): return '#'+''.join('%02x'%max(0,min(255,round(lin(x)*255))) for x in c[:3])
import collections
for L in (aseL,asaL):
    c=collections.Counter((o['n'],tuple(o['v'])) for o in L)
    for o in L:
        if c[(o['n'],tuple(o['v']))]>1: o['x']=o['bp']
    for o in L: del o['bp']
HIDE={'Mission','Boss','Gauntlet','Gauntlet2','Hunt','Retrieve','Escort','Race','Shmup','Maze','Minion','Summoned','VR','FinalBattle','LifeSupport','Mega','Corrupted','Alpha','Beta','Gamma','Outpost','Overworld','Rockwell','Unused'}
for L in (aseL,asaL):
    for o in L:
        o['main']=1 if (o['t'][0] or o['t'][1] or 'b' in o) and not (set(o['v'])&HIDE) else 0
    L.sort(key=lambda o:(o['n'].lower(),len(o['v']),' '.join(o['v'])))
print('main', sum(o['main'] for o in aseL), sum(o['main'] for o in asaL))
import os
od=sys.argv[2]; os.makedirs(od,exist_ok=True)
def dump(fn,L):
    with open(os.path.join(od,fn),'w') as f: f.write('[\n'+',\n'.join(json.dumps(o,separators=(',',':'),ensure_ascii=False) for o in L)+'\n]\n')
dump('ase.json',aseL); dump('asa.json',asaL)
lc=lambda c:[round(x,6) for x in c[1]]
meta={'lin':{'colors':[lc(c) for c in colors],'ase':[lc(c) for c in dyesE],'asa':[lc(c) for c in dyesA]},'ver':{'ase':ase['version'],'asa':asa['version']},'colors':[[c[0],hx(c[1])] for c in colors],
 'dyes':{'ase':[[c[0],hx(c[1])] for c in dyesE],'asa':[[c[0],hx(c[1])] for c in dyesA],'aseStart':201,'asaStart':asa['dyeStartIndex']}}
open(os.path.join(od,'colors.json'),'w').write(json.dumps(meta,ensure_ascii=False))
