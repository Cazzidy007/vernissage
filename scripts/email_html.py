"""The morning email. Plain tables and inline styles, because that is what Gmail and Outlook render reliably."""
import html
import vernissage as V
e = lambda s: html.escape(str(s or ''), quote=True)
BIG = "Italiana,'Calibri Light',Calibri,Carlito,'Segoe UI Light','Segoe UI',Helvetica,Arial,sans-serif"
FONT = "Calibri,Carlito,'Segoe UI',Helvetica,Arial,sans-serif"

def render(p, day, image=None, closeup=None, footer='', number=None, total=None, note=''):
    """image, closeup: web addresses, or cid:... for pictures attached to the message. Without an image, shows a link instead."""
    C = V.config(); night, glow = p['night'], p['glow']; page = f"{C['site_url']}painting/{p['id']}/"; soft = '#c3c6d0'
    modern = p.get('modern'); link = p.get('link') if modern else page; where = 'on Wikipedia' if modern and 'wikipedia' in link else 'at the museum'
    w = 640 if p['ar'] >= .8 else round(800*p['ar'])
    pic = f'<tr><td align="center" style="padding:0"><a href="{e(link)}"><img src="{e(image)}" width="{w}" alt="{e(p["title"])} by {e(p["artist"])}" style="display:block;width:100%;max-width:{w}px;height:auto;border:0"></a></td></tr>' if image else ''
    btn = lambda u, t: f'<a href="{e(u)}" style="display:inline-block;background:{glow};color:#11131a;font:bold 18px/1.3 {FONT};text-decoration:none;padding:14px 26px;border-radius:40px">{t}</a>'
    n = len(p['title']); ts = 60 if n <= 17 else 48 if n <= 34 else 38
    gone = f'<p style="margin:22px 0 0;font:19px/1.5 {FONT};color:{soft}">It’s still in copyright, so the picture can’t be printed here.</p><p style="margin:18px 0 0">{btn(link, "See it " + where)}</p>' if modern and not image else ''
    facts = ', '.join(x for x in (p['date'], p['medium'][0].lower() + p['medium'][1:]) if x)
    sec = lambda t, x: f'<h2 style="margin:38px 0 8px;font:normal 31px/1.15 {BIG};color:#ffffff">{t}</h2><p style="margin:0;font:20px/1.55 {FONT};color:#e9eaf0">{e(x)}</p>'
    close = f'<tr><td style="padding:44px 0 0"><img src="{e(closeup)}" width="640" alt="A detail of the painting" style="display:block;width:100%;max-width:640px;height:auto;border:0"></td></tr>' if closeup and p['look'] else ''
    look = f'''{close}<tr><td class="pad" style="padding:{"30" if close else "44"}px 36px 0"><p style="margin:0 0 10px;font:bold 18px/1.3 {FONT};color:{glow}">Look closer</p><p class="say" style="margin:0;font:normal 34px/1.24 {BIG};color:#ffffff">{e(p['look'])}</p></td></tr>''' if p['look'] else ''
    count = f' Painting {number} of {total}.' if number else ''
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><meta name="supported-color-schemes" content="dark"><title>{e(p['title'])}</title>
<style>:root{{color-scheme:dark}}@font-face{{font-family:Italiana;src:url({C['site_url']}fonts/italiana-latin-400-normal.woff2) format('woff2')}}@media(max-width:560px){{.pad{{padding-left:22px!important;padding-right:22px!important}}.t{{font-size:{round(ts*.78)}px!important}}.say{{font-size:28px!important}}}}</style><!--[if mso]><style>h1,h2,p,a{{font-family:Calibri,sans-serif!important}}</style><![endif]--></head>
<body style="margin:0;padding:0;background:{night}"><div style="display:none;max-height:0;overflow:hidden">{e(p['look'] or p['about'])}{'&#8199;&#847; ' * 60}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{night}" style="background:{night}"><tr><td align="center" bgcolor="{night}">
<!--[if mso]><table role="presentation" width="640" cellpadding="0" cellspacing="0"><tr><td><![endif]--><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:640px">
<tr><td class="pad" style="padding:22px 36px 20px;font:normal 25px/1 {BIG};color:#ffffff"><a href="{C['site_url']}" style="color:#ffffff;text-decoration:none">{C['name']}</a></td></tr>
{pic}<tr><td class="pad" style="padding:34px 36px 0"><h1 class="t" style="margin:0;font:normal {ts}px/1 {BIG};color:#ffffff;letter-spacing:-.5px">{e(p['title'])}</h1>
<p style="margin:16px 0 0;font:22px/1.35 {FONT};color:#ffffff">{e(p['artist'])}{f', {e(p["life"])}' if p['life'] else ''}</p><p style="margin:6px 0 0;font:17px/1.5 {FONT};color:{soft}">{e(facts)}<br>{e('. '.join(x for x in (V.size(p), p['museum']) if x))}</p>{gone}
{sec('What you’re looking at', p['about'])}{sec('The story', p['story'])}</td></tr>
{look}
<tr><td class="pad" style="padding:38px 36px 46px;font:17px/1.55 {FONT};color:{soft}">{btn(page, 'See it full screen') if not modern else btn(page, 'Open today’s page') if image else ''}
<p style="margin:28px 0 0">{e(V.nice(day))}.{count} Read more on <a href="{e(p['source'])}" style="color:{soft}">Wikipedia</a>.</p>{f'<p style="margin:10px 0 0;font-weight:bold;color:{glow}">{e(note)}</p>' if note else ''}{footer.replace('COLOR', soft)}</td></tr>
</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>'''

def text(p, day):
    link = p.get('link') or f"{V.config()['site_url']}painting/{p['id']}/"
    return f"{p['title']}\n{p['artist']}, {p['date']}\n{p['medium']}. {p['museum']}\n\nWhat you're looking at\n{p['about']}\n\nThe story\n{p['story']}\n\nLook closer\n{p['look']}\n\n{link}\n"

def subject(p): return f"{p['title']}, {p['artist']}"
