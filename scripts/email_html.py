"""The morning email. The title and "look closer" panels are pictures made by tools/render_mail.py, so the design looks the
same in every inbox. The story itself is real text, so it can be read, copied and spoken aloud."""
import html
import vernissage as V
e = lambda s: html.escape(str(s or ''), quote=True)
FONT = "Figtree,Calibri,Carlito,'Segoe UI',Helvetica,Arial,sans-serif"

def files(p):
    """Every picture the email needs, as name: path in the public repo. Names are used in web addresses and as attachment ids."""
    f = dict(title=f"images/mail/{p['id']}-title.jpg", looking='images/mail/_looking.png', story='images/mail/_story.png')
    if p['look']: f['closer'] = f"images/mail/{p['id']}-closer.jpg"
    if not p.get('modern'): f['painting'] = f"images/full/{p['id']}.jpg"
    return f

def render(p, day, src, footer='', number=None, total=None, note=''):
    """src: name to address, for each of files(p). A modern work has no 'painting' unless one is passed in."""
    C = V.config(); night, glow = p['night'], p['glow']; page = f"{C['site_url']}painting/{p['id']}/"; soft = '#c9ccd6'
    modern = p.get('modern'); link = p.get('link') if modern else page; where = 'on Wikipedia' if modern and 'wikipedia' in link else 'at the museum'
    btn = lambda u, t: f'<a href="{e(u)}" style="display:inline-block;background:{glow};color:#11131a;font:bold 19px/1.3 {FONT};text-decoration:none;padding:16px 34px;border-radius:40px">{t}</a>'
    poster = lambda k, u, h, alt: f'<tr><td style="padding:0;font-size:0;line-height:0"><a href="{e(u)}"><img src="{e(src[k])}" width="640" alt="{e(alt)}" style="display:block;width:100%;max-width:640px;height:auto;border:0;color:#ffffff;font:32px/1.2 {FONT}"></a></td></tr>'
    facts = f"{e(p['medium'])}{'. <span style="white-space:nowrap">' + e(V.size(p)) + '</span>' if V.size(p) else ''}<br>{e(p['museum'])}"
    w = 640 if p['ar'] >= 1.15 else 560 if p['ar'] >= .9 else round(690*p['ar'])
    if src.get('painting'):
        edge = '34px 0 0' if w == 640 else '40px 20px 0'
        whole = f'<tr><td align="center" style="padding:{edge};font-size:0;line-height:0"><a href="{e(link)}"><img src="{e(src["painting"])}" width="{w}" alt="The whole painting" style="display:block;width:100%;max-width:{w}px;height:auto;border:0"></a></td></tr><tr><td class="pad" align="center" style="padding:16px 40px 0;font:17px/1.5 {FONT};color:{soft}">{facts}</td></tr>'
    else:
        whole = f'<tr><td class="pad" align="center" style="padding:34px 40px 0;font:18px/1.55 {FONT};color:{soft}">{facts}<br><br>It’s still in copyright, so the picture can’t be printed here.<br><br>{btn(link, "See it " + where)}</td></tr>'
    sec = lambda k, w, t, x: f'<tr><td class="pad" style="padding:46px 40px 0"><img src="{e(src[k])}" width="{w}" alt="{t}" style="display:block;width:{w}px;max-width:100%;height:auto;border:0;color:#ffffff;font:28px/36px {FONT}"><p class="say" style="margin:12px 0 0;font:21px/1.6 {FONT};color:#f1f2f6">{e(x)}</p></td></tr>'
    count = f' Painting {number} of {total}.' if number else ''
    closer = f'<tr><td style="padding:52px 0 0;font-size:0;line-height:0"><a href="{e(page)}"><img src="{e(src["closer"])}" width="640" alt="Look closer. {e(p["look"])}" style="display:block;width:100%;max-width:640px;height:auto;border:0;color:#ffffff;font:26px/1.35 {FONT}"></a></td></tr>' if p['look'] else ''
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><meta name="supported-color-schemes" content="dark"><title>{e(p['title'])}</title>
<style>:root{{color-scheme:dark}}body{{margin:0}}@media(max-width:560px){{.pad{{padding-left:24px!important;padding-right:24px!important}}.say{{font-size:20px!important}}}}</style></head>
<body style="margin:0;padding:0;background:{night}"><div style="display:none;max-height:0;overflow:hidden">{e(p['look'] or p['about'])}{'&#8199;&#847; ' * 60}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{night}" style="background:{night}"><tr><td align="center" bgcolor="{night}">
<!--[if mso]><table role="presentation" width="640" cellpadding="0" cellspacing="0"><tr><td><![endif]--><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:640px">
{poster('title', page, 800, p['title'] + ', ' + p['artist'])}{whole}{sec('looking', 291, 'What you’re looking at', p['about'])}{sec('story', 120, 'The story', p['story'])}{closer}
<tr><td class="pad" align="center" style="padding:44px 40px 56px;font:17px/1.6 {FONT};color:{soft}">{btn(page, 'See it full screen' if not modern else 'Open today’s page')}
<p style="margin:34px 0 0">{e(V.nice(day))}.{count}<br>Read more on <a href="{e(p['source'])}" style="color:{soft}">Wikipedia</a>.</p>{f'<p style="margin:12px 0 0;font-weight:bold;color:{glow}">{e(note)}</p>' if note else ''}{footer.replace('COLOR', soft)}</td></tr>
</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>'''

def text(p, day):
    link = p.get('link') or f"{V.config()['site_url']}painting/{p['id']}/"
    return f"{p['title']}\n{p['artist']}, {p['date']}\n{p['medium']}. {p['museum']}\n\nWhat you're looking at\n{p['about']}\n\nThe story\n{p['story']}\n\nLook closer\n{p['look']}\n\n{link}\n"

def subject(p): return f"{p['title']}, {p['artist']}"
