"""Build the website into dist/. Only paintings whose day has come are included, so there are no spoilers.

    python scripts/build_site.py                                     the real thing
    python scripts/build_site.py --start 2026-11-01 --today 2026-12-16   a preview with a fuller collection
"""
import argparse, datetime as dt, html, json, math, shutil
from email.utils import format_datetime
import vernissage as V

A = argparse.ArgumentParser(); A.add_argument('--out', default='dist'); A.add_argument('--today'); A.add_argument('--start'); A.add_argument('--form', action='store_true', help='show the sign-up form in a preview'); a = A.parse_args()
C, LIB = V.config(), V.library()
today = dt.date.fromisoformat(a.today) if a.today else V.now().date()
start = dt.date.fromisoformat(a.start) if a.start else V.start_date()
if not start: raise SystemExit('config.json has no start date yet, so there is nothing to show. Use --start for a preview.')
H = V.schedule(start, today)
if not H: raise SystemExit('The first painting has not been hung yet.')
TOTAL = len(V.schedule(start, start + dt.timedelta(days=5000)))
OUT = V.ROOT / a.out
shutil.rmtree(OUT, ignore_errors=True); (OUT / 'images/full').mkdir(parents=True); (OUT / 'images/thumb').mkdir()
e = lambda s: html.escape(str(s or ''), quote=True)

def label(p, d):
    rows = [('Date', p['date']), ('Medium', p['medium']), ('Size', V.size(p)), ('Where it is', p['museum'])]
    return f'''<aside class="label"><h1>{e(p['title'])}</h1><div class="by">{e(p['artist'])}</div>{f"<div>{e(p['life'])}</div>" if p['life'] else ''}
<dl>{''.join(f'<dt>{k}</dt><dd>{e(v)}</dd>' for k, v in rows if v)}</dl><p class="when">Hung here on {V.nice(d)}</p></aside>'''

def picture(p, r):
    if p.get('modern'):
        ar = min(max(p['ar'], .7), 1.9)
        return f'''<div class="absent" style="aspect-ratio:{ar}"><p>This painting is still in copyright, so its place on the wall stays empty. It’s worth the click.</p><a class="btn" href="{e(p['link'])}">{'See it at the museum' if 'wikipedia' not in p['link'] else 'See it on Wikipedia'}</a></div>'''
    return f'''<button class="canvas" data-zoom="{e(p['hi'])}" aria-label="Zoom into {e(p['title'])}"><img src="{r}images/full/{p['id']}.jpg" width="{p['pw']}" height="{p['ph']}" alt="{e(p['title'])} by {e(p['artist'])}. {e(p['about'])}"></button>'''

PERSON = 'M0-170c8 0 13 6 13 14 0 7-3 13-7 16v4c12 2 19 7 20 19l3 42c0 5-6 6-7 1l-5-34-2 40-2 66c0 4-11 4-12 0l-1-60-1 60c0 4-11 4-12 0l-2-66-2-40-5 34c-1 5-7 4-7-1l3-42c1-12 8-17 20-19v-4c-4-3-7-9-7-16 0-8 5-14 13-14z'
def room(p, r):
    if not p.get('h') or p.get('modern'): return ''
    h, w = p['h'], p['w']; bottom = 155 - h/2 if h < 230 else 40
    top = bottom + h; HT = max(top + 34, 250); content = w + 190; W = max(HT*3.4, content + 120)
    x = W/2 - content/2; img = f"{r}images/full/{p['id']}{'-strip' if p.get('strip') else ''}.jpg"; fl = 34
    fit = 'slice' if content < HT*1.45 else 'meet'
    area = h*w/1e4
    say = 'You could carry it under one arm.' if area < .2 else 'It would fit over a fireplace.' if area < 1.1 else 'You’d need two people to lift it.' if area < 4 else 'It’s the size of a wall.' if area < 16 else 'You’d have to walk along it to take it all in.'
    if p.get('strip'): say = 'It was made to be unrolled and read a little at a time.'
    elif p['medium'] == 'Fresco': say = 'It’s painted straight onto the wall, so it can’t be moved.'
    elif 'screen' in p['medium']: say = 'It stood in a room as furniture.'
    return f'''<section class="ruler"><h2>How big it really is</h2><p>{V.size(p)}, next to someone 170 cm tall. {say}</p>
<svg class="room" viewBox="0 0 {W:.0f} {HT+fl:.0f}" preserveAspectRatio="xMidYMax {fit}" style="min-height:{'clamp(230px,44vw,0px)' if fit=='meet' else '250px'}" role="img" aria-label="The painting drawn to scale beside a person">
<rect class="floor" x="{-W}" y="{HT:.0f}" width="{W*3:.0f}" height="{fl}"/><g class="person" transform="translate({x+45:.0f} {HT+9:.0f})"><path d="{PERSON}"/></g>
<rect x="{x+190+1:.1f}" y="{HT-top+3:.1f}" width="{w}" height="{h}" fill="#000" opacity=".35"/><image href="{img}" x="{x+190:.1f}" y="{HT-top:.1f}" width="{w}" height="{h}" preserveAspectRatio="none"/></svg></section>'''

def words(p):
    z = '' if p.get('modern') else '<button class="btn" data-zoom-open>Zoom into the painting</button>'
    look = f'<div class="closer"><h2>Look closer</h2><p>{e(p["look"])}</p>{z}</div>' if p['look'] else f'<div class="closer">{z}</div>'
    secs = ''.join(f'<section><h2>{t}</h2><p>{e(x)}</p></section>' for t, x in (('What you’re looking at', p['about']), ('The story', p['story'])) if x)
    img = '' if p.get('modern') else f' Image: <a href="{e(p["file"])}">Wikimedia Commons</a>, public domain.'
    src = f'Read more on <a href="{e(p["source"])}">Wikipedia</a>.' if p['hand'] else f'Text condensed from <a href="{e(p["source"])}">Wikipedia</a>, shared under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.'
    return f'<div class="read">{look}<div class="words">{secs}<p class="credit">{src}{img}</p></div></div>'

def strip(p, r):
    return f'''<section class="strip"><h2>The whole scroll</h2><p>The picture above is one stretch of it. Scroll sideways to see the rest.</p><div class="roll" tabindex="0" role="region" aria-label="The whole scroll"><img loading="lazy" src="{r}images/full/{p['id']}-strip.jpg" alt="The full length of {e(p['title'])}"></div></section>''' if p.get('strip') else ''

def join(r):
    if C['signup_url'] or a.form:
        f = f'''<form action="{e(C['signup_url'] or '#')}" method="post"><label for="em">Your email</label><input id="em" type="email" name="EMAIL" required autocomplete="email" placeholder="you@example.com"><input class="hp" name="email_address_check" tabindex="-1" autocomplete="off" aria-hidden="true"><input type="hidden" name="locale" value="en"><button class="btn">Get the morning email</button><small>You’ll be asked to confirm. Every email has an unsubscribe link.</small></form>'''
    else: f = '<p>Sign-ups open soon.</p>'
    return f'<section class="join" id="join"><div><div><h2>One painting, every morning</h2><p>What it shows, the story behind it, and one thing to look for. It takes a minute to read, and no painting is ever sent twice.</p></div>{f}</div></section>'

def page(title, body, r, p=None, here='', desc='', url=''):
    css = f'--wall:{p["wall"]};--night:{p["night"]};--tint:{p["tint"]}' if p else ''
    og = f'<meta property="og:image" content="{C["site_url"]}images/full/{p["id"]}.jpg">' if p and not p.get('modern') else ''
    nav = ''.join(f'<a href="{r}{h}"{" aria-current=page" if h == here else ""}>{t}</a>' for h, t in (('collection/index.html', 'Collection'), ('index.html#join', 'Subscribe')))
    return f'''<!DOCTYPE html>
<html lang="en" style="{css}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">{og}<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{p['wall'] if p else '#1f4a3d'}"><link rel="canonical" href="{C['site_url']}{url}"><link rel="alternate" type="application/rss+xml" title="{C['name']}" href="{r}feed.xml">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath fill='%231f4a3d' d='M0 0h32v32H0z'/%3E%3Cpath fill='%23dfeae5' d='M8 6h16v20H8z'/%3E%3Cpath fill='%231f4a3d' d='M11 9h10v14H11z'/%3E%3C/svg%3E"><link rel="stylesheet" href="{r}style.css"></head>
<body><header class="top"><a class="name" href="{r}index.html">{C['name']}</a><nav>{nav}</nav></header><main>{body}</main>
<footer><span>A new painting every day.</span><a href="{r}feed.xml">RSS</a><a href="https://github.com/Cazzidy007/vernissage">How it’s made</a></footer>
<script src="{r}site.js"></script></body></html>'''

def card(p, d, r):
    by = f"{p['artist']}, {p['date']}"
    pic = f'<span class="pic none">In copyright</span>' if p.get('modern') else f'<span class="pic" style="background-image:url({r}images/thumb/{p["id"]}.jpg)"></span>'
    sz = f'--w:{p["w"]};--h:{p["h"]};' if p.get('h') else ''
    data = f'data-q="{e((p["title"]+" "+p["artist"]+" "+p["museum"]+" "+p["style"]).lower())}" data-style="{e(p["style"])}" data-color="{" ".join(p["colors"])}" data-year="{p["year"]}" data-day="{d}" data-area="{(p.get("h") or 0)*(p.get("w") or 0):.0f}"'
    return f'<a class="{"" if sz else "nosize"}" href="{r}painting/{p["id"]}/index.html" style="--ar:{min(p["ar"], 2.6)};{sz}" {data}>{pic}<b>{e(p["title"])}</b><span class="by">{e(by)}</span></a>'

def full(p, d, r, i):
    t = ''
    if i > 0: q = LIB[H[i-1][1]]; t += f'<a href="{r}painting/{q["id"]}/index.html"><span>The day before</span><b>{e(q["title"])}</b></a>'
    if i < len(H)-1: q = LIB[H[i+1][1]]; t += f'<a href="{r}painting/{q["id"]}/index.html"><span>The day after</span><b>{e(q["title"])}</b></a>'
    return f'<div class="hang">{picture(p, r)}{label(p, d)}</div>{words(p)}{strip(p, r)}{room(p, r)}{join(r)}' + (f'<nav class="turn" aria-label="Other days">{t}</nav>' if t else '')

def put(path, s): f = OUT / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding='utf-8')

for i, (d, pid) in enumerate(H):
    p = LIB[pid]
    if not p.get('modern'):
        for k in (f'full/{pid}.jpg', f'thumb/{pid}.jpg') + ((f'full/{pid}-strip.jpg',) if p.get('strip') else ()): shutil.copy(V.ROOT / 'images' / k, OUT / 'images' / k)
    put(f'painting/{pid}/index.html', page(f"{p['title']}, {p['artist']}", full(p, d, '../../', i), '../../', p, desc=p['about'], url=f'painting/{pid}/'))
d, pid = H[-1]; p = LIB[pid]
put('index.html', page(f"{C['name']}: a painting every day", full(p, d, '', len(H)-1), '', p, 'index.html', f"Today: {p['title']} by {p['artist']}. {p['look']}"))

styles = sorted({LIB[i]['style'] for _, i in H}); colors = [c for c in ('Red', 'Orange', 'Yellow', 'Green', 'Blue', 'Violet') if any(c in LIB[i]['colors'] for _, i in H)]
order = [i for _, i in V.schedule(start, start + dt.timedelta(days=5000))]
W = lambda i: round(max(9, min(40, 19*LIB[i]['ar'])))
yr = ''.join((f'<a href="../painting/{i}/index.html" title="{e(LIB[i]["title"])}" aria-label="{e(LIB[i]["title"])}" style="--ww:{W(i)}px;width:{W(i)}px;background-color:{LIB[i]["wall"]}' + ('' if LIB[i].get('modern') else f';background-image:url(../images/thumb/{i}.jpg)') + '"></a>') if n < len(H) else f'<i style="--ww:{W(i)}px;width:{W(i)}px"></i>' for n, i in enumerate(order))
opt = lambda L: ''.join(f'<option>{e(x)}</option>' for x in L)
tools = f'''<div class="tools"><label>Search<input type="search" id="q" placeholder="Title, artist or museum"></label><label>Style<select id="style"><option value="">All styles</option>{opt(styles)}</select></label><label>Color<select id="color"><option value="">Any color</option>{opt(colors)}</select></label><label>Order<select id="sort"><option value="day">Newest here</option><option value="old">Oldest painting</option><option value="new">Latest painting</option><option value="big">Biggest</option></select></label><div class="seg" role="group" aria-label="View"><button id="v1" aria-pressed="true">Gallery</button><button id="v2" aria-pressed="false">True size</button></div></div>'''
body = f'''<div class="intro"><h1>The collection</h1><p>{len(H)} of {TOTAL} paintings {'is' if len(H) == 1 else 'are'} on the wall. The empty frames below fill up one day at a time.</p></div><div class="year">{yr}</div>{tools if len(H) > 6 else ''}<div class="salon" id="salon">{''.join(card(LIB[i], d, '../') for d, i in reversed(H))}</div><p class="none-found" id="none" hidden>Nothing on the wall matches that. Try fewer words, or set style and color back to all.</p>{join('../')}'''
put('collection/index.html', page(f"The collection, {C['name']}", body, '../', None, 'collection/index.html', f'{len(H)} paintings and their stories.', 'collection/'))

items = ''.join(f'''<item><title>{e(LIB[i]['title'])}, {e(LIB[i]['artist'])}</title><link>{C['site_url']}painting/{i}/</link><guid>{C['site_url']}painting/{i}/</guid><pubDate>{format_datetime(dt.datetime.combine(d, dt.time(12), dt.timezone.utc))}</pubDate><description>{e(LIB[i]['about'])}</description></item>''' for d, i in reversed(H[-30:]))
put('feed.xml', f'<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>{C["name"]}</title><link>{C["site_url"]}</link><description>A painting every day</description>{items}</channel></rss>')
for f in ('style.css', 'site.js'): shutil.copy(V.ROOT / 'site' / f, OUT / f)
shutil.copytree(V.ROOT / 'site/fonts', OUT / 'fonts'); (OUT / '.nojekyll').touch()
print(f'Built {len(H)} of {TOTAL} paintings. Today: {p["title"]}')
