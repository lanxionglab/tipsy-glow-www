#!/usr/bin/env python3
"""本地校验：内链/资源 404、hreflang 互链、sitemap 合法性。先 python3 -m http.server 8791 再运行。"""
import re, sys, urllib.request, urllib.error, xml.etree.ElementTree as ET
B="http://localhost:8791"; PROD="https://tipsyglow.corebug.top"
ORDER="en zh zh-hant ja ko es fr de pt ru ar id".split()
bad=0
def get(p):
    try: return urllib.request.urlopen(B+p).read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return None
def fail(m):
    global bad; bad+=1; print("FAIL",m)
pages=['/']+[f'/{k}/' for k in ORDER]
alts={}
for p in pages:
    h=get(p)
    if h is None: fail(p); continue
    for m in set(re.findall(r'(?:src|href)="(/[^"]*)"',h)+re.findall(r'srcset="([^"]*)"',h)):
        for u in ([x.split()[0] for x in m.split(',')] if ' ' in m else [m]):
            if u.startswith('/') and not u.startswith('//') and get(u.split('#')[0]) is None: fail(f'{p} -> {u}')
    for u in re.findall(r'content="https://tipsyglow\.corebug\.top(/[^"]*)"',h):
        if get(u) is None: fail(f'{p} og/abs -> {u}')
    a=dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"',h))
    alts[p]=a
    c=re.search(r'<link rel="canonical" href="([^"]+)"',h).group(1)
    if c!=PROD+p: fail(f'canonical {p} {c}')
    if len(a)!=13 or 'x-default' not in a: fail(f'hreflang count {p} {len(a)}')
    if p!='/' and a.get(h and re.search(r'<html lang="([^"]+)"',h).group(1))!=PROD+p: fail(f'self hreflang {p}')
    t=re.search(r'<title>(.*?)</title>',h).group(1)
    if 'Tipsy Glow' not in t or 'Google Play' not in t: fail(f'title {p}')
    for tag in ['meta name="description"','og:image','twitter:card','application/ld+json','target="_blank" rel="noopener"','https://lanxionglab.github.io/tipsy-glow/']:
        if tag not in h: fail(f'{p} missing {tag}')
ref=alts['/']
for p,a in alts.items():
    if a!=ref: fail(f'hreflang set differs {p}')
x=get('/sitemap.xml'); root=ET.fromstring(x)
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','x':'http://www.w3.org/1999/xhtml'}
us=root.findall('s:url',ns)
print('sitemap urls',len(us))
for u in us:
    if len(u.findall('x:link',ns))!=13: fail('sitemap alt count')
print('robots:',get('/robots.txt').strip().splitlines()[-1])
print('FAILS',bad); sys.exit(bad>0)
