import json,re,collections,sys
W=json.load(open('/mnt/user-data/uploads/DinoExports/_wiki/wiki_raw.json',encoding='utf-8-sig'))
KEEP={'Dossier','Behavior','Appearance','Abilities','Combat','Taming','Utility','Notes/Trivia','Notes','Lore'}
DROP={'Drops','Base Stats and Growth','Color Scheme and Regions','Damage Multipliers','Collectibles','Variants','Spotlight','Gallery','Changelog','References','Wild Stats','Stats'}
def sections(t):
    out={};cur=None;buf=[];skip=0
    for line in t.split('\n'):
        m=re.match(r'^(==+)\s*(.*?)\s*\1\s*$',line)
        if m:
            lvl=len(m.group(1));name=re.sub(r'<.*?>','',m.group(2)).strip()
            if skip and lvl>skip: continue
            skip=0
            if lvl>=3 and name in DROP: skip=lvl; continue
            if lvl==2 or (lvl==3 and name in('Dossier','Behavior','Appearance') ):
                if cur:out.setdefault(cur,[]).extend(buf)
                cur=name if name in KEEP else None;buf=[];continue
        if not skip: buf.append(line)
    if cur:out.setdefault(cur,[]).extend(buf)
    return {k:'\n'.join(v) for k,v in out.items()}
if __name__=='__main__':
    c=collections.Counter()
    for v in W.values():
        for k,s in sections(v['text']).items():
            for m in re.findall(r'\{\{\s*([^|}\n]+)',s):c[m.strip()]+=1
    for k,n in c.most_common(60):print(n,k)
