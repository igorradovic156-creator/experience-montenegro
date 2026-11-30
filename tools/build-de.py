#!/usr/bin/env python3
"""Build the German pages from the English ones.
   index.html -> de/index.html, adventures/ -> de/adventures/, notes/ -> de/notes/
   Re-run after editing any English page:  python3 tools/build-de.py"""
import json, re, sys, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=lambda *a: os.path.join(ROOT,*a)
L=lambda f: json.load(open(P('i18n',f),encoding='utf-8'))
T=L('de-text.json'); A=L('de-attr.json'); C=L('de-js-common.json'); ADV=L('de-adv.json')
RUNTIME=open(P('i18n','de-runtime.js'),encoding='utf-8').read()
PAGES=[
 dict(src='index.html',path='',out='de/index.html',js='de-js.json',head='de-head.json'),
 dict(src='adventures/index.html',path='adventures/',out='de/adventures/index.html',js='de-js-adventures.json',head='de-head-adventures.json',acts=True),
 dict(src='notes/index.html',path='notes/',out='de/notes/index.html',js='de-js-notes.json',head='de-head-notes.json',notes=True),
]
LINKS=[('href="/"','href="/de/"'),('href="/#','href="/de/#'),('href="/adventures"','href="/de/adventures/"'),
       ('href="/adventures/"','href="/de/adventures/"'),('href="/notes"','href="/de/notes/"'),('href="/notes/"','href="/de/notes/"')]
def build(pg):
    src=open(P(pg['src']),encoding='utf-8').read()
    J=L(pg['js']); H=L(pg['head']); miss=set()
    parts=re.split(r'(<script\b.*?</script>|<style\b.*?</style>)',src,flags=re.S)
    def tr_text(m):
        raw=m.group(1); s=raw.strip()
        if not s: return m.group(0)
        if s in T: return '>'+raw.replace(s,T[s],1)+'<'
        if re.search(r'[A-Za-z]{3}',s): miss.add(s)
        return m.group(0)
    def tr_attr(m):
        name,q,val=m.group(1),m.group(2),m.group(3)
        return f'{name}={q}{A[val]}{q}' if val in A else m.group(0)
    out=[]
    for p in parts:
        if p.startswith('<script') or p.startswith('<style'): out.append(p); continue
        p=re.sub(r'>([^<>]+)<',tr_text,p)
        p=re.sub(r'\b(alt|placeholder|aria-label|title|data-desc|data-label|data-add|data-added)=(["\'])(.*?)\2',tr_attr,p)
        out.append(p)
    s=''.join(out)
    for a,b in LINKS: s=s.replace(a,b)
    X=pg['path']; OC='''onclick="this.href=this.getAttribute('href').split('?')[0]+location.search"'''
    s,n1=re.subn(r'<a href="[^"]*" class="nav-link nav-lang".*?</a>',f'<a href="/{X}" class="nav-link nav-lang" hreflang="en" lang="en" aria-label="English" {OC}>EN</a>',s)
    s,n2=re.subn(r'<div class="mm-lang">.*?</div>',f'<div class="mm-lang"><a href="/{X}" hreflang="en" lang="en" {OC}>English</a><span>·</span><a href="/de/{X}" class="on" hreflang="de">Deutsch</a></div>',s)
    if n1!=1 or n2!=1: print(f'[{pg["src"]}] switcher count',n1,n2,file=sys.stderr)
    for k,v in C.items(): s=s.replace(k,v)
    for k,v in J.items():
        if k not in s: print(f'[{pg["src"]}] JS miss:',k[:80],file=sys.stderr)
        s=s.replace(k,v)
    if pg['src']=='index.html':
        M=L('de-map.json')
        i=s.index('var R=[',s.index('/* regions map */'))+6; j=s.index(';\n',i)
        R=json.loads(s[i:j])
        for r,d in zip(R,M): r.update(d)
        s=s[:i]+json.dumps(R,ensure_ascii=False)+s[j:]
    data={k:ADV[k] for k in ('names','cats','units','factLabels','tags','months')}
    inj='<script>window.EM_DE='+json.dumps(data,ensure_ascii=False)+';'
    if pg.get('acts'): inj+='window.EM_DE_ACTS='+json.dumps(ADV['acts'],ensure_ascii=False)+';'
    if pg.get('notes'):
        NOTES=L('de-notes.json')
        inj+='window.EM_DE_NOTES='+json.dumps(NOTES,ensure_ascii=False).replace('</','<\\/')+';'
        # structured data: German headlines + German URLs
        def ld(m):
            slug=m.group(2); d=NOTES.get(slug)
            if not d: return m.group(0)
            return '{ "@type": "BlogPosting", "headline": '+json.dumps(d['title'],ensure_ascii=False)+', "url": "https://experiencemontenegro.com/de/notes/?n='+slug+'", "inLanguage": "de"'+m.group(3)+'"description": '+json.dumps(d['excerpt'],ensure_ascii=False)+' }'
        s=re.sub(r'\{ "@type": "BlogPosting", "headline": "(.*?)", "url": "https://experiencemontenegro.com/notes#([\w-]+)"(, "datePublished": "[\d-]+", )"description": ".*?" \}',ld,s)
    inj+=RUNTIME+'</script>\n'
    s=s.replace('</head>',inj+'</head>',1)
    for k,v in H.items():
        if k not in s: print(f'[{pg["src"]}] HEAD miss:',k[:80],file=sys.stderr)
        s=s.replace(k,v)
    os.makedirs(os.path.dirname(P(pg['out'])),exist_ok=True)
    open(P(pg['out']),'w',encoding='utf-8').write(s)
    if '-v' in sys.argv:
        for x in sorted(miss): print(f'[{pg["src"]}] text left in English:',x[:90],file=sys.stderr)
    print('built',pg['out'])
for pg in PAGES: build(pg)
