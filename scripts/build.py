#!/usr/bin/env python3
"""生成 12 个语言页 + 根页(x-default) + sitemap.xml + robots.txt + 404.html。用法：python3 scripts/build.py"""
import os, sys, json, html as H
sys.path.insert(0, os.path.dirname(__file__))
from ui_text import UI
from faq import FAQ, SEP
from l10n import T, LIGHTS, AMBIENT, SHOT_IDX, NATIVE, LIVE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://tipsyglow.corebug.top"
PLAY = "https://play.google.com/store/apps/details?id=com.sawyer.afterglow"
PRIVACY = "https://lanxionglab.github.io/tipsy-glow/"
LASTMOD = "2026-12-22"
PLAYHL = {'en':'en','zh':'zh-CN','zh-hant':'zh-TW','ja':'ja','ko':'ko','es':'es','fr':'fr','de':'de','pt':'pt','ru':'ru','ar':'ar','id':'id'}
ORDER = ['en','zh','zh-hant','ja','ko','es','fr','de','pt','ru','ar','id']
HREFLANG = {k: {'zh':'zh-Hans','zh-hant':'zh-Hant'}.get(k,k) for k in ORDER}
e = H.escape

CSS = open(os.path.join(ROOT,'scripts','style.css'),encoding='utf-8').read()
CSS = ' '.join(CSS.split())

def url(k): return f"{BASE}/{k}/"
def alternates():
    out = [f'<link rel="alternate" hreflang="{HREFLANG[k]}" href="{url(k)}">' for k in ORDER]
    out.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}/">')
    return '\n'.join(out)

BADGE_SVG = ('<svg width="30" height="33" viewBox="0 0 30 33" aria-hidden="true" focusable="false">'
 '<path d="M1.2 1.3 17 16.5 1.2 31.7c-.6-.4-.9-1.1-.9-2V3.3c0-.9.3-1.6.9-2z" fill="#00d3ff"/>'
 '<path d="m22.2 11.5-5.2 5 5.2 5 6.3-3.6c1.4-.8 1.4-2.2 0-3z" fill="#ffd400"/>'
 '<path d="M17 16.5 1.2 1.3C1.8.8 2.7.8 3.8 1.4l18.4 10.1z" fill="#00f076"/>'
 '<path d="M17 16.5 1.2 31.7c.6.5 1.5.5 2.6-.1l18.4-10.1z" fill="#ff3a44"/></svg>')

def badge(t, cls='', k='en'):
    return (f'<a class="badge {cls}" href="{PLAY}&amp;hl={PLAYHL[k]}" target="_blank" rel="noopener">'
            f'{BADGE_SVG}<span><small>{e(t["cta"])}</small><b>{e(t["store"])}</b></span></a>')

def head(title, desc, canon, extra, lang, dirn, ld):
    return f'''<!doctype html>
<html lang="{lang}" dir="{dirn}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0a0610">
<link rel="canonical" href="{canon}">
{extra}
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/icon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/img/icon-192.png">
<link rel="apple-touch-icon" href="/assets/img/icon-180.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Tipsy Glow">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}/assets/img/feature-1024x500.png">
<meta property="og:image:width" content="1024">
<meta property="og:image:height" content="500">
<meta property="og:locale" content="{lang.replace('-','_')}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{BASE}/assets/img/feature-1024x500.png">
{''.join('<script type="application/ld+json">'+json.dumps(x, ensure_ascii=False, separators=(',',':'))+'</script>' for x in (ld if isinstance(ld, list) else [ld]))}
<style>{CSS}</style>
</head>
'''

def cur_attr(k,cur):
    return ' aria-current="page"' if k==cur else ''

def langnav(cur):
    items = ''.join(
        f'<li><a href="/{k}/" hreflang="{HREFLANG[k]}" lang="{HREFLANG[k]}"{cur_attr(k,cur)}>{e(NATIVE[k])}</a></li>'
        for k in ORDER)
    return items

def software_ld(t, k, desc):
    return {
      "@context":"https://schema.org","@type":"SoftwareApplication",
      "name":t['name'],"alternateName":["Tipsy Glow","微醺"],
      "description":desc,"url":url(k),"inLanguage":HREFLANG[k],
      "operatingSystem":"Android","applicationCategory":"LifestyleApplication",
      "downloadUrl":PLAY,"installUrl":PLAY,
      "image":f"{BASE}/assets/img/icon-512.png",
      "screenshot":[f"{BASE}/assets/img/phone-0{i}-720.webp" for i in range(1,9)],
      "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},
      "publisher":{"@type":"Organization","name":"Lanxiong Lab"}
    }

KEY = {'candle':'Candle','aurora':'Aurora','heart':'Heart'}

def scene_html(kind):
    """用 CSS 复刻 app 内灯效（参数取自 afterglow lib/features/lights/scenes）。"""
    if kind == 'candle':
        inner = '<i class="c-halo"></i><i class="c-flame"></i><i class="c-core"></i>'
    elif kind == 'aurora':
        inner = '<i class="a-band a1"></i><i class="a-band a2"></i><i class="a-band a3"></i>' + ''.join(
            f'<b class="a-star" style="--x:{x};--y:{y};--d:{d};--i:{i}"></b>' for i,(x,y,d) in enumerate(
            [(40,40,2),(110,90,3),(190,30,2),(260,110,2),(330,60,3),(70,170,2),(300,190,2),(150,150,2)]))
    else:
        inner = '<i class="h-ring"></i><i class="h-ring r2"></i><i class="h-big"></i><i class="h-small"></i>'
    return f'<div class="scene {kind}" aria-hidden="true">{inner}</div>'

def ui_html(kind, k):
    """app 界面文字：相伴计时、灯效名、灯效小诗（取自各语言 arb）。"""
    u = UI[k]; x = KEY[kind]
    return (f'<div class="ui" aria-hidden="true"><div class="tm"><span>{e(u["timer"])}</span><i></i><span class="tick">00:03:27</span></div>'
            f'<div class="nm"><b>{e(u["name"][x])}</b><hr><p>{e(u["poem"][x])}</p></div></div>')

def stage(kind, label, k):
    return f'<div class="stage" role="img" aria-label="{e(label)}">{scene_html(kind)}{ui_html(kind,k)}</div>'

def hero_stage(label, k):
    layers = ''.join(f'<div class="layer l{i+1}" aria-hidden="true">{scene_html(kd)}{ui_html(kd,k)}</div>' for i,kd in enumerate(('candle','aurora','heart')))
    return f'<div class="stage hero-stage" role="img" aria-label="{e(label)}">{layers}</div>'

def faq_items(k):
    sep = SEP.get(k, ', ')
    fill = {'lights': sep.join(LIGHTS[k].split('|')), 'amb': sep.join(AMBIENT[k].split('|')), 'langs': sep.join(NATIVE[x] for x in ORDER)}
    head_, qa = FAQ[k]
    return head_, [(q, a.format(**fill)) for q, a in qa]

def faq_ld(k):
    _, qa = faq_items(k)
    return {"@context":"https://schema.org","@type":"FAQPage","inLanguage":HREFLANG[k],
            "mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in qa]}

def lang_page(k):
    t = T[k]; dirn = t.get('dir','ltr')
    lights = LIGHTS[k].split('|'); amb = AMBIENT[k].split('|')
    desc = t['desc']
    page = head(t['title'], desc, url(k), alternates(), t['html'], dirn, [software_ld(t,k,desc), faq_ld(k)])
    shots = ''
    for i in range(8):
        n = f"phone-0{i+1}"
        alt = f"{t['shot']}: {lights[SHOT_IDX[i]]}"
        shots += (f'<li><img src="/assets/img/{n}-360.webp" srcset="/assets/img/{n}-360.webp 360w, /assets/img/{n}-720.webp 720w" '
                  f'sizes="(min-width:760px) 300px, 72vw" width="360" height="800" loading="lazy" decoding="async" alt="{e(alt)}"></li>')
    chips = ''.join(f'<li>{e(x)}</li>' for x in lights)
    achips = ''.join(f'<li>{e(x)}</li>' for x in amb)
    facts = ''.join(f'<li>{e(x)}</li>' for x in t['facts'])
    def card(key, cls=''):
        h, p = t[key]; return f'<article class="card {cls}"><h3>{e(h)}</h3><p>{e(p)}</p></article>'
    live_items = ''.join(f'<li><figure>{stage(kd, t["name"]+": "+lights[ix], k)}<figcaption>{e(lights[ix])}</figcaption></figure></li>' for kd,ix in (('candle',2),('aurora',9),('heart',4)))
    fh, fqa = faq_items(k)
    faq_html = ''.join(f'<details class="qa"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in fqa)
    body = f'''<body>
<a class="skip" href="#main">{e(t['title'].split(':')[0])}</a>
<div class="glow" aria-hidden="true"></div>
<header class="top"><a class="brand" href="/{k}/" aria-label="{e(t['home'])}"><img src="/assets/img/icon-96.webp" width="40" height="40" alt="" decoding="async"><span>{e(t['name'])}</span></a>
<details class="lang"><summary><span aria-hidden="true">🌐</span> {e(NATIVE[k])}</summary><ul>{langnav(k)}</ul></details></header>
<main id="main">
<section class="hero">
<div class="hero-text">
<h1>{e(t['h1'])}</h1>
<p class="sub">{e(t['sub'])}</p>
{badge(t,'',k)}
<ul class="facts">{facts}</ul>
</div>
<div class="hero-shot">{hero_stage(t['name']+': '+' / '.join(lights[i] for i in (2,9,4)), k)}</div>
</section>
<section class="gallery live" aria-labelledby="l-h">
<h2 id="l-h">{e(LIVE[k])}</h2>
<ul class="track live-track">{live_items}</ul>
</section>
<section class="gallery" aria-labelledby="g-h">
<h2 id="g-h">{e(t['gallery'])}</h2>
<div class="track-wrap"><button class="nav nav-l" type="button" data-d="-1" aria-label="{e(t['prev'])}">‹</button>
<ul class="track" tabindex="0" aria-label="{e(t['gallery'])}">{shots}</ul>
<button class="nav nav-r" type="button" data-d="1" aria-label="{e(t['next'])}">›</button></div>
</section>
<section class="features">
{card('lights','wide')}
<div class="wide"><ul class="chips" aria-label="{e(t['lights'][0])}">{chips}</ul></div>
{card('music')}{card('noise')}
<div class="wide"><ul class="chips ambient" aria-label="{e(t['noise'][0])}">{achips}</ul></div>
{card('imm')}{card('moments')}{card('priv','wide')}
</section>
<section class="faq" aria-labelledby="f-h"><h2 id="f-h">{e(fh)}</h2>{faq_html}</section>
<section class="final"><h2>{e(t['dl'])}</h2>{badge(t,'big',k)}</section>
</main>
<footer>
<p><a href="{PRIVACY}" target="_blank" rel="noopener">{e(t['privlink'])}</a></p>
<p class="credit">{e(t['credit'])}</p>
<ul class="langs">{langnav(k)}</ul>
<p class="copy">© Tipsy Glow</p>
</footer>
<script>document.querySelectorAll('.lang a,.langs a').forEach(function(a){{a.addEventListener('click',function(){{try{{localStorage.setItem('tg-lang',a.getAttribute('hreflang'))}}catch(e){{}}}})}});var tk=document.querySelectorAll('.tick'),sec=207;setInterval(function(){{sec++;var m=Math.floor(sec/60),x=sec%60,h=Math.floor(m/60);m%=60;var v=('0'+h).slice(-2)+':'+('0'+m).slice(-2)+':'+('0'+x).slice(-2);tk.forEach(function(n){{n.textContent=v}})}},1000);var io=window.IntersectionObserver&&new IntersectionObserver(function(es){{es.forEach(function(x){{x.target.classList.toggle('off',!x.isIntersecting)}})}});document.querySelectorAll('.stage').forEach(function(x){{io&&io.observe(x)}});document.querySelectorAll('.nav').forEach(function(b){{b.addEventListener('click',function(){{var t=b.parentNode.querySelector('.track');t.scrollBy({{left:b.dataset.d*t.clientWidth*0.8,behavior:'smooth'}})}})}});</script>
</body>
</html>
'''
    return page + body

def root_page():
    t = T['en']
    title = "Tipsy Glow (微醺): Couples Mood Light | Google Play"
    desc = "Tipsy Glow (微醺) is a romantic couples mood light with music and white noise for Android. Choose your language. Free to download on Google Play."
    ld = software_ld(t,'en',desc); ld['url'] = BASE + '/'
    extra = alternates()
    items = ''.join(f'<li><a href="/{k}/" hreflang="{HREFLANG[k]}" lang="{HREFLANG[k]}">{e(NATIVE[k])}</a></li>' for k in ORDER)
    page = head(title, desc, BASE + '/', extra, 'en', 'ltr', ld)
    js = ("(function(){try{if(/bot|crawl|spider|lighthouse|slurp/i.test(navigator.userAgent))return;"
          "if(document.referrer.indexOf(location.host)>-1)return;"
          "var map={'zh-tw':'zh-hant','zh-hk':'zh-hant','zh-mo':'zh-hant','zh-hant':'zh-hant','zh-hans':'zh','zh-cn':'zh','zh-sg':'zh'},"
          "ok='en zh zh-hant ja ko es fr de pt ru ar id'.split(' '),t='en',s=localStorage.getItem('tg-lang');"
          "if(s){s=s.toLowerCase();s=map[s]||s}"
          "if(s&&ok.indexOf(s)>-1)t=s;else{var L=navigator.languages||[navigator.language||'en'];"
          "for(var i=0;i<L.length;i++){var l=L[i].toLowerCase(),c=map[l]||l.split('-')[0];if(ok.indexOf(c)>-1){t=c;break}}}"
          "location.replace('/'+t+'/')}catch(e){location.replace('/en/')}})();")
    body = f'''<body class="rootpg">
<div class="glow" aria-hidden="true"></div>
<main id="main" class="pick">
<img src="/assets/img/icon-192.png" width="96" height="96" alt="Tipsy Glow" decoding="async">
<h1>Tipsy Glow · 微醺</h1>
<p class="sub">{e(t['h1'])}</p>
{badge(t)}
<h2>Language · 语言</h2>
<ul class="picklist">{items}</ul>
</main>
<footer><p><a href="{PRIVACY}" target="_blank" rel="noopener">Privacy Policy / 隐私政策</a></p><p class="copy">© Tipsy Glow</p></footer>
<script>{js}</script>
</body>
</html>
'''
    return page + body

def sitemap():
    alts = '\n'.join(f'    <xhtml:link rel="alternate" hreflang="{HREFLANG[k]}" href="{url(k)}"/>' for k in ORDER)
    alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/"/>'
    urls = [f'  <url>\n    <loc>{BASE}/</loc>\n    <lastmod>{LASTMOD}</lastmod>\n{alts}\n  </url>']
    for k in ORDER:
        urls.append(f'  <url>\n    <loc>{url(k)}</loc>\n    <lastmod>{LASTMOD}</lastmod>\n{alts}\n  </url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(urls) + '\n</urlset>\n')

def w(path, s):
    p = os.path.join(ROOT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p,'w',encoding='utf-8').write(s)

w('index.html', root_page())
for k in ORDER: w(f'{k}/index.html', lang_page(k))
w('sitemap.xml', sitemap())
BOTS = ['Googlebot','Bingbot','OAI-SearchBot','ChatGPT-User','GPTBot','ClaudeBot','Claude-User','Claude-SearchBot','PerplexityBot','Perplexity-User','Google-Extended','Applebot-Extended']
w('robots.txt', '# 欢迎搜索引擎与 AI 搜索/助手抓取本站\n' + ''.join(f'User-agent: {b}\nAllow: /\n\n' for b in BOTS) + f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
LLMS = f"""# Tipsy Glow (微醺)

> Tipsy Glow (微醺) is a romantic mood light app for couples on Android. It combines 15 living lights, slow instrumental music and 6 white-noise sounds in one full-screen app. Free to download with 30 days of full access, then a single one-time purchase unlocks it for good (no subscription). No account, works offline, collects no data.

## Facts
- Platform: Android only. Install: {PLAY}
- Lights (15): {', '.join(LIGHTS['en'].split('|'))}
- Ambient sounds (6): {', '.join(AMBIENT['en'].split('|'))}
- Music: slow instrumental tracks, built in, plays with the screen locked
- App languages (12): {', '.join(NATIVE[x] for x in ORDER)}
- Privacy policy: {PRIVACY}

## Website (one page per language)
""" + ''.join(f"- [{NATIVE[x]}]({url(x)})\n" for x in ORDER) + f"""
## Optional
- [Sitemap]({BASE}/sitemap.xml)
"""
w('llms.txt', LLMS)
w('CNAME', 'tipsyglow.corebug.top\n')
w('.nojekyll', '')
w('404.html', head('404 | Tipsy Glow','Page not found',BASE+'/404.html','<meta name="robots" content="noindex">','en','ltr',{"@context":"https://schema.org"})
  + '<body class="rootpg"><div class="glow" aria-hidden="true"></div><main id="main" class="pick"><h1>404</h1><p class="sub">Page not found.</p><p><a class="home" href="/">Tipsy Glow</a></p></main></body></html>\n')
print('ok')
