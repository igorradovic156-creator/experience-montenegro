#!/usr/bin/env python3
"""Build de/index.html from index.html using i18n/de-*.json. Re-run after every homepage edit."""
import json, re, sys, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=lambda *a: os.path.join(ROOT,*a)
src=open(P('index.html'),encoding='utf-8').read()
T=json.load(open(P('i18n/de-text.json'),encoding='utf-8'))
A=json.load(open(P('i18n/de-attr.json'),encoding='utf-8'))
J=json.load(open(P('i18n/de-js.json'),encoding='utf-8'))
M=json.load(open(P('i18n/de-map.json'),encoding='utf-8'))
H=json.load(open(P('i18n/de-head.json'),encoding='utf-8'))
miss=set()
# split into protected (script/style) and markup chunks
parts=re.split(r'(<script\b.*?</script>|<style\b.*?</style>)',src,flags=re.S)
def tr_text(m):
    raw=m.group(1); s=raw.strip()
    if not s: return m.group(0)
    if s in T: return '>'+raw.replace(s,T[s],1)+'<'
    if re.search(r'[A-Za-z]{3}',s): miss.add(s)
    return m.group(0)
def tr_attr(m):
    name,q,val=m.group(1),m.group(2),m.group(3)
    if val in A: return f'{name}={q}{A[val]}{q}'
    return m.group(0)
out=[]
for p in parts:
    if p.startswith('<script') or p.startswith('<style'):
        out.append(p); continue
    p=re.sub(r'>([^<>]+)<',tr_text,p)
    p=re.sub(r'\b(alt|placeholder|aria-label|title|data-desc|data-label)=(["\'])(.*?)\2',tr_attr,p)
    out.append(p)
s=''.join(out)
for k,v in J.items():
    if k not in s: print('JS miss:',k[:70],file=sys.stderr)
    s=s.replace(k,v)
# map data
i=s.index('var R=[',s.index('/* regions map */'))+6; j=s.index(';\n',i)
R=json.loads(s[i:j])
for r,d in zip(R,M): r.update(d)
s=s[:i]+json.dumps(R,ensure_ascii=False)+s[j:]
for k,v in H.items():
    if k not in s: print('HEAD miss:',k[:70],file=sys.stderr)
    s=s.replace(k,v)
os.makedirs(P('de'),exist_ok=True)
open(P('de/index.html'),'w',encoding='utf-8').write(s)
for x in sorted(miss): print('TEXT miss:',x[:90],file=sys.stderr)
print('built de/index.html')
