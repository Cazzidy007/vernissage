"""Build the website into dist/. Only paintings whose day has come are included, so there are no spoilers.

    python scripts/build_site.py                                                the real thing
    python scripts/build_site.py --start 2026-11-07 --today 2026-12-16 --form    a preview with a fuller collection
"""
import argparse, datetime as dt, html, json, shutil
from email.utils import format_datetime
import email_html as M, vernissage as V

A = argparse.ArgumentParser(); A.add_argument('--out', default='dist'); A.add_argument('--today'); A.add_argument('--start'); A.add_argument('--form', action='store_true', help='show the sign-up form in a preview'); a = A.parse_args()
C, LIB = V.config(), V.library()
today = dt.date.fromisoformat(a.today) if a.today else V.now().date()
start = dt.date.fromisoformat(a.start) if a.start else V.start_date()
if not start: raise SystemExit('config.json has no start date yet, so there is nothing to show. Use --start for a preview.')
H = V.schedule(start, today)
if not H: raise SystemExit('The first painting has not been hung yet.')
TOTAL = len(V.schedule(start, start + dt.timedelta(days=5000)))
OUT = V.ROOT / a.out; shutil.rmtree(OUT, ignore_errors=True)
for d in ('full', 'thumb', 'mail'): (OUT / 'images' / d).mkdir(parents=True)
e = lambda s: html.escape(str(s or ''), quote=True)
ARROW = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{"M15 4 7 12l8 8" if d < 0 else "M9 4l8 8-8 8"}"/></svg>'
size_class = lambda t: ' class="long"' if len(t) > 34 else ' class="mid"' if len(t) > 17 else ''

def show(p, r):
    """The carousel: title, whole painting, what it shows, the story, look closer."""
    t, f = p['title'], p.get('focus'); facts = '. '.join(x for x in (p['medium'], V.size(p), p['museum']) if x)
    cards = [('Title', 'title', f'<h1{size_class(t)}>{e(t)}</h1><p class="by">{e(p["artist"])}, {e(p["date"])}</p>')]
    if p.get('modern'):
        where = 'on Wikipedia' if 'wikipedia' in p['link'] else 'at the museum'
        cards[0] = ('Title', 'title', cards[0][2] + f'<p class="note">Still in copyright, so the picture can’t be shown here. <a class="lk" href="{e(p["link"])}">See it {where}</a></p>')
    else:
        cards.append(('The whole painting', 'whole', f'<p>{e(facts)} <button class="z" data-hi="{e(p["hi"])}">Zoom in</button></p>'))
    cards += [('What you’re looking at', '', f'<h2>What you’re looking at</h2><p class="say">{e(p["about"])}</p>'), ('The story', '', f'<h2>The story</h2><p class="say">{e(p["story"])}</p>')]
    if p['look']: cards.append(('Look closer', 'close', f'<h2>Look closer</h2><p class="say{" long" if len(p["look"]) > 105 else ""}">{e(p["look"])}</p>'))
    if p.get('modern'): stops, pic = [1]*len(cards), ''
    else:
        stops = [f[0]+[1.5], 0, f[1]+[1.75], f[2]+[1.6], f[3]+[2.2]][:len(cards)]
        pic = f'<img src="{r}images/full/{p["id"]}.jpg" width="{p["pw"]}" height="{p["ph"]}" alt="{e(t)} by {e(p["artist"])}. {e(p["about"])}" fetchpriority="high">'
    body = ''.join(f'<article class="card {k}{" on" if n == 0 else ""}" aria-label="{e(l)}">{x}</article>' for n, (l, k, x) in enumerate(cards))
    dots = ''.join(f'<button aria-label="{e(l)}"{" aria-current=true" if n == 0 else ""}><i></i></button>' for n, (l, _, _) in enumerate(cards))
    return f'''<section class="show{' bare' if p.get('modern') else ''}" data-at="0" data-stops="{e(json.dumps(stops))}" aria-roledescription="carousel" aria-label="{e(t)}">{pic}<div class="shade"></div>{body}
<div class="ctl"><button class="go prev" aria-label="Back" disabled>{ARROW(-1)}</button><div class="dots">{dots}</div><button class="go next" aria-label="Next">{ARROW(1)}</button></div></section>'''

def about(p, d):
    img = '' if p.get('modern') else f' Image: <a href="{e(p["file"])}">Wikimedia Commons</a>, public domain.'
    return f'<p class="about">Shown on {V.nice(d)}. {e(p["artist"])}{", " + e(p["life"]) if p["life"] else ""}. Read more on <a href="{e(p["source"])}">Wikipedia</a>.{img}</p>'

def scroll(p, r):
    return f'<section class="scroll"><h2>The whole scroll</h2><p>The picture above is one stretch of it. Move sideways to see the rest.</p><div class="roll" tabindex="0" role="region" aria-label="The whole scroll"><img loading="lazy" src="{r}images/full/{p["id"]}-strip.jpg" alt="The full length of {e(p["title"])}"></div></section>' if p.get('strip') else ''

def tile(p, d, r, kicker='', data=False):
    ar = min(max(p['ar'], .62), 1.95)
    x = f' data-q="{e((p["title"]+" "+p["artist"]+" "+p["museum"]+" "+p["style"]).lower())}" data-style="{e(p["style"])}" data-color="{" ".join(p["colors"])}" data-year="{p["year"]}" data-day="{d}" data-area="{(p.get("h") or 0)*(p.get("w") or 0):.0f}"' if data else ''
    img = '' if p.get('modern') else f'<img loading="lazy" src="{r}images/thumb/{p["id"]}.jpg" alt="">'
    return f'<a class="tile{" bare" if p.get("modern") else ""}" href="{r}painting/{p["id"]}/index.html" style="--ar:{ar};--y:{round((p.get("focus") or [[0, .5]])[0][1]*100)}%;--n:{p["night"]};--g:{p["glow"]};--m:{p.get("mid", p["night"])}"{x}>{img}<span>{f"<small>{kicker}</small>" if kicker else ""}<b>{e(p["title"])}</b>{e(p["artist"])}, {e(p["date"])}{"<em>In copyright, described only</em>" if p.get("modern") else ""}</span></a>'

def join():
    if C['signup_url'] or a.form:
        f = f'<form action="{e(C["signup_url"] or "#")}" method="post"><input id="em" type="email" name="EMAIL" required autocomplete="email" aria-label="Your email" placeholder="you@example.com"><input class="hp" name="email_address_check" tabindex="-1" autocomplete="off" aria-hidden="true"><input type="hidden" name="locale" value="en"><button>Get the morning email</button></form><small>You’ll be asked to confirm. Every email has an unsubscribe link.</small>'
    else: f = '<p>Sign-ups open soon.</p>'
    return f'<section class="join" id="join"><h2>Wake up to a painting</h2><p>One every morning, with its story and one thing to look for. No painting is ever sent twice.</p>{f}</section>'

def page(title, body, r, p=None, here='', desc='', url=''):
    css = f'--night:{p["night"]};--glow:{p["glow"]};--mid:{p.get("mid", p["night"])}' if p else ''
    og = f'<meta property="og:image" content="{C["site_url"]}images/full/{p["id"]}.jpg">' if p and not p.get('modern') else ''
    nav = ''.join(f'<a href="{h}"{" aria-current=page" if k == here else ""}>{t}</a>' for k, h, t in (('c', r+'collection/index.html', 'Collection'), ('s', '#join', 'Subscribe')))
    return f'''<!DOCTYPE html>
<html lang="en" style="{css}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">{og}<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{p['night'] if p else '#10131c'}"><link rel="canonical" href="{C['site_url']}{url}"><link rel="alternate" type="application/rss+xml" title="{C['name']}" href="{r}feed.xml">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath fill='%2310131c' d='M0 0h32v32H0z'/%3E%3Cpath fill='none' stroke='%23f2cf63' stroke-width='2.6' d='M8 8l8 17 8-17'/%3E%3C/svg%3E"><link rel="preload" as="font" type="font/woff2" crossorigin href="{r}fonts/italiana-latin-400-normal.woff2"><link rel="stylesheet" href="{r}style.css"><noscript><style>.show{{height:auto;padding-bottom:40px}}.show>img{{position:static;width:100%;height:auto}}.shade,.ctl{{display:none}}.card{{position:static;opacity:1;visibility:visible;transform:none;padding:28px var(--pad) 0;text-align:left}}</style></noscript></head>
<body><header class="top"><a class="name" href="{r}index.html">{C['name']}</a><nav>{nav}</nav></header><main>{body}</main>
<footer><span>A new painting every day.</span><a href="{r}feed.xml">RSS</a><a href="https://github.com/Cazzidy007/vernissage">How it’s made</a></footer>
<script src="{r}site.js"></script></body></html>'''

def full(p, d, r, i, home=False):
    if home:
        past = H[:-1][-10:][::-1]
        more = f'<section class="film"><h2>{"Recent days" if len(past) > 1 else "Yesterday"}</h2><div class="roll" tabindex="0" role="region" aria-label="Earlier paintings">{"".join(tile(LIB[x], y, r) for y, x in past)}</div></section>' if past else ''
    else:
        t = [(H[i-1], 'The day before')] if i > 0 else []; t += [(H[i+1], 'The day after')] if i < len(H)-1 else []
        more = f'<nav class="turn" style="margin-top:clamp(60px,11vh,110px)" aria-label="Other days">{"".join(tile(LIB[x], y, r, k) for (y, x), k in t)}</nav>' if t else ''
    return show(p, r) + about(p, d) + scroll(p, r) + more + join()

def put(path, s): f = OUT / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding='utf-8')

for i, (d, pid) in enumerate(H):
    p = LIB[pid]
    if not p.get('modern'):
        for k in (f'full/{pid}.jpg', f'thumb/{pid}.jpg') + ((f'full/{pid}-strip.jpg',) if p.get('strip') else ()): shutil.copy(V.ROOT / 'images' / k, OUT / 'images' / k)
    put(f'painting/{pid}/index.html', page(f"{p['title']}, {p['artist']}", full(p, d, '../../', i), '../../', p, desc=p['about'], url=f'painting/{pid}/'))
for _, pid in H[-45:]:  # emails from the last weeks still load these
    for f in M.files(LIB[pid]).values(): shutil.copy(V.ROOT / f, OUT / f)
d, pid = H[-1]; p = LIB[pid]
put('index.html', page(f"{C['name']}: a painting every day", full(p, d, '', len(H)-1, True), '', p, desc=f"Today: {p['title']} by {p['artist']}. {p['look']}"))

styles = sorted({LIB[i]['style'] for _, i in H}); colors = [c for c in ('Red', 'Orange', 'Yellow', 'Green', 'Blue', 'Violet') if any(c in LIB[i]['colors'] for _, i in H)]
opt = lambda L: ''.join(f'<option>{e(x)}</option>' for x in L)
tools = f'''<div class="tools"><input type="search" id="q" aria-label="Search" placeholder="Search title, artist or museum"><select id="style" aria-label="Style"><option value="">All styles</option>{opt(styles)}</select><select id="color" aria-label="Color"><option value="">Any color</option>{opt(colors)}</select><select id="sort" aria-label="Order"><option value="day">Newest here</option><option value="old">Oldest painting</option><option value="new">Latest painting</option><option value="big">Biggest in real life</option></select></div>'''
body = f'''<div class="intro"><h1>Collection</h1><p>{'The first painting is' if len(H) == 1 else f'{len(H)} paintings so far, out of {TOTAL}. A new one joins'} {'here. A new one joins every morning.' if len(H) == 1 else 'every morning.'}</p></div>{tools if len(H) > 6 else ''}<div class="mosaic{' few' if len(H) < 5 else ''}" id="mosaic">{''.join(tile(LIB[i], d, '../', data=True) for d, i in reversed(H))}</div><p class="none-found" id="none" hidden>Nothing matches that. Try fewer words, or set style and color back to all.</p>{join()}'''
put('collection/index.html', page(f"Collection, {C['name']}", body, '../', None, 'c', f'{len(H)} paintings and their stories.', 'collection/'))

items = ''.join(f'''<item><title>{e(LIB[i]['title'])}, {e(LIB[i]['artist'])}</title><link>{C['site_url']}painting/{i}/</link><guid>{C['site_url']}painting/{i}/</guid><pubDate>{format_datetime(dt.datetime.combine(d, dt.time(12), dt.timezone.utc))}</pubDate><description>{e(LIB[i]['about'])}</description></item>''' for d, i in reversed(H[-30:]))
put('feed.xml', f'<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>{C["name"]}</title><link>{C["site_url"]}</link><description>A painting every day</description>{items}</channel></rss>')
for f in ('style.css', 'site.js'): shutil.copy(V.ROOT / 'site' / f, OUT / f)
shutil.copytree(V.ROOT / 'site/fonts', OUT / 'fonts'); (OUT / '.nojekyll').touch()
print(f'Built {len(H)} of {TOTAL} paintings. Today: {p["title"]}')
