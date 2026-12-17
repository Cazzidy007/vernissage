"""Render the email's posters. Email apps drop web fonts and can't set words over pictures, so those parts are made here as images.

    python tools/render_mail.py <out folder> [id ...]

<id>-title.jpg  a close-up with the title      <id>-closer.jpg  the "look closer" detail with its sentence
Needs: pip install playwright, and Chrome.
"""
import asyncio, html, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / 'scripts'))
import vernissage as V
from playwright.async_api import async_playwright
OUT = pathlib.Path(sys.argv[1]).resolve(); OUT.mkdir(parents=True, exist_ok=True); LIB = V.library(); only = sys.argv[2:]
F = (ROOT / 'site/fonts').as_uri()
CSS = f'''@font-face{{font-family:Italiana;src:url({F}/italiana-latin-400-normal.woff2)}}@font-face{{font-family:Figtree;font-weight:300;src:url({F}/figtree-latin-300-normal.woff2);unicode-range:U+0000-00FF,U+2000-206F}}@font-face{{font-family:Figtree;font-weight:300;src:url({F}/figtree-latin-ext-300-normal.woff2);unicode-range:U+0100-02AF,U+1E00-1EFF}}@font-face{{font-family:Figtree;font-weight:500;src:url({F}/figtree-latin-500-normal.woff2)}}
*{{box-sizing:border-box;margin:0}}body{{width:640px;overflow:hidden;color:#fff;font:300 27px/1.35 Figtree}}.p{{position:relative;width:640px;overflow:hidden;background:var(--n)}}.p img{{position:absolute;left:0;top:0;transform-origin:0 0}}
.s{{position:absolute;inset:0}}.w{{position:absolute;left:36px;right:36px}}.name{{top:30px;font:400 33px/1 Italiana}}h1{{font:400 120px/.92 Italiana;letter-spacing:-.02em;text-wrap:balance}}.q{{font:400 60px/1.08 Italiana;text-wrap:balance}}.k{{color:var(--g);font-weight:500;font-size:24px;margin-bottom:14px}}'''
JS = '''([fx,fy,z,ty,maxH,min])=>{const p=document.querySelector('.p'),i=document.querySelector('img'),W=640,H=p.clientHeight;
if(i){const w=i.naturalWidth,h=i.naturalHeight,c=Math.max(W/w,H/h),r=(w/h)/(W/H),e=Math.min(r,1/r)**.6,k=c*Math.max(1,z*e),f=(a,s,v,t)=>Math.min(0,Math.max(v-s*k,t*v-a*s*k));i.style.transform=`translate(${f(fx,w,W,.5)}px,${f(fy,h,H,ty)}px) scale(${k})`}
const t=document.querySelector('.fit');let s=parseFloat(getComputedStyle(t).fontSize);while(s>min&&(t.scrollWidth>t.clientWidth||t.offsetHeight>maxH)){s-=2;t.style.fontSize=s+'px'}}'''
def doc(p, kind):
    e = html.escape; f = p.get('focus'); H = 800 if kind == 'title' else 760 if f else 540
    pic = f'<img src="{(ROOT / "images/full" / (p["id"]+".jpg")).as_uri()}">' if f else ''
    bg = '' if f else f'background:radial-gradient(ellipse 80% 52% at 92% 2%,{p["glow"]},transparent 68%),radial-gradient(ellipse 130% 78% at 66% 8%,{p["mid"]},transparent 82%),{p["night"]}'
    m = (86, 40, 48, 66) if kind == 'title' else (93, 62, 52, 74)
    shade = f'linear-gradient(0deg,{p["night"]} 2%,color-mix(in srgb,{p["night"]} {m[0]}%,transparent) 26%,color-mix(in srgb,{p["night"]} {m[1]}%,transparent) {m[2]}%,transparent {m[3]}%)' + (f',linear-gradient(180deg,color-mix(in srgb,{p["night"]} 72%,transparent),transparent 18%)' if kind == 'title' else '')
    body = f'<div class="w name">Vernissage</div><div class="w" style="bottom:34px"><h1 class="fit">{e(p["title"])}</h1><p style="margin-top:18px">{e(p["artist"])}, {e(p["date"])}</p></div>' if kind == 'title' else f'<div class="w" style="bottom:38px"><p class="k">Look closer</p><p class="q fit">{e(p["look"])}</p></div>'
    arg = [*(f[0] if kind == 'title' else f[3]), 1.25 if kind == 'title' else 2.1, .36 if kind == 'title' else .27, 330, 44] if f else [.5, .5, 1, .5, 330, 44]
    if kind != 'title': arg[4:] = [380, 34]
    return f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS}</style><body style="--n:{p["night"]};--g:{p["glow"]}"><div class="p" style="height:{H}px;{bg}">{pic}<div class="s" style="background:{shade if f else "none"}"></div>{body}</div>', H, arg
async def main():
    q = V.load('data/queue.json'); ids = only or q['main']+q['sunday']; it = iter(ids); n = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
        async def work(k):
            nonlocal n
            g = await b.new_page(viewport=dict(width=640, height=800), device_scale_factor=1.75); tmp = OUT / f'_{k}.html'
            for i in it:
                p = LIB[i]
                for kind in ('title', 'closer'):
                    if kind == 'closer' and not p['look']: continue
                    h, H, arg = doc(p, kind); tmp.write_text(h, encoding='utf-8'); await g.goto(tmp.as_uri()); await g.evaluate('document.fonts.ready'); await g.evaluate(JS, arg)
                    await g.screenshot(path=OUT / f'{i}-{kind}.jpg', type='jpeg', quality=70, clip=dict(x=0, y=0, width=640, height=H))
                n += 1
            tmp.unlink(missing_ok=True)
        await asyncio.gather(work(0), work(1))
        g = await b.new_page(viewport=dict(width=640, height=120), device_scale_factor=2)
        for f, t in (('looking', 'What you’re looking at'), ('story', 'The story')):  # headings, see-through so they sit on any color
            (OUT / '_h.html').write_text(f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS}body{{background:none}}h2{{display:inline-block;font:400 46px/1.15 Italiana;padding:0 4px 2px 0}}</style><h2>{t}</h2>', encoding='utf-8')
            await g.goto((OUT / '_h.html').as_uri()); await g.evaluate('document.fonts.ready'); await g.locator('h2').screenshot(path=OUT / f'_{f}.png', omit_background=True)
        (OUT / '_h.html').unlink(); await b.close()
    print(n, 'done')
asyncio.run(main())
