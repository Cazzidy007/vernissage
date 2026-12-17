"""The morning email. Plain tables and inline styles, because that is what Gmail and Outlook render reliably."""
import datetime as dt, html
import vernissage as V
e = lambda s: html.escape(str(s or ''), quote=True)
FONT = "Calibri,Carlito,'Segoe UI',Helvetica,Arial,sans-serif"

def render(p, day, image=None, footer='', number=None, total=None, note=''):
    """image: a web address, or cid:... for one attached to the message. None shows an empty frame and a link."""
    C = V.config(); wall, tint = p['wall'], p['tint']; page = f"{C['site_url']}painting/{p['id']}/"
    ar = p['ar']; w = 600 if ar >= .84 else round(720*ar)
    link = p.get('link') if p.get('modern') else page
    if image:
        pic = f'<a href="{e(link)}"><img src="{e(image)}" width="{w}" alt="{e(p["title"])} by {e(p["artist"])}" style="display:block;width:{w}px;max-width:100%;height:auto;border:0;margin:0 auto"></a>'
    else:
        pic = f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td align="center" style="border:2px solid {tint};padding:64px 24px;font:20px/1.5 {FONT};color:#ffffff">This painting is still in copyright, so we can’t print it here.<br><br>
<a href="{e(link)}" style="display:inline-block;background:{tint};color:#16181a;font-weight:bold;text-decoration:none;padding:12px 22px">See it {'on Wikipedia' if 'wikipedia' in link else 'at the museum'}</a></td></tr></table>'''
    facts = '<br>'.join(e(x) for x in (f"{p['date']}, {p['medium'][0].lower() + p['medium'][1:]}", V.size(p), p['museum']) if x)
    sec = lambda t, x: f'<h2 style="margin:30px 0 6px;font:bold 20px/1.3 {FONT};color:#16181a">{t}</h2><p style="margin:0;font:20px/1.5 {FONT};color:#26292c">{e(x)}</p>' if x else ''
    look = f'''<tr><td class="pad" bgcolor="{tint}" style="background:{tint};padding:26px 32px 28px"><p style="margin:0 0 6px;font:bold 18px/1.3 {FONT};color:#16181a">Look closer</p><p style="margin:0;font:25px/1.34 {FONT};color:#16181a">{e(p['look'])}</p></td></tr>''' if p['look'] else ''
    credit = f'Read more on <a href="{e(p["source"])}" style="color:#4b5054">Wikipedia</a>.' if p['hand'] else f'Text condensed from <a href="{e(p["source"])}" style="color:#4b5054">Wikipedia</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/" style="color:#4b5054">CC BY-SA 4.0</a>.'
    count = f' Painting {number} of {total}.' if number else ''
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light"><title>{e(p['title'])}</title>
<style>:root{{color-scheme:light only}}@media(max-width:640px){{.pad{{padding-left:22px!important;padding-right:22px!important}}.wall{{padding:14px 14px 22px!important}}}}</style></head>
<body style="margin:0;padding:0;background:{wall}"><div style="display:none;max-height:0;overflow:hidden">{e(p['look'] or p['about'])}{'&#8199;&#847; ' * 60}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{wall}" style="background:{wall}"><tr><td align="center">
<!--[if mso]><table role="presentation" width="640" cellpadding="0" cellspacing="0"><tr><td><![endif]--><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:640px">
<tr><td class="wall" bgcolor="{wall}" style="background:{wall};padding:20px 20px 30px">{pic}</td></tr>
<tr><td class="pad" bgcolor="#ffffff" style="background:#ffffff;padding:28px 32px 6px"><h1 style="margin:0 0 6px;font:normal 36px/1.15 {FONT};color:#16181a">{e(p['title'])}</h1>
<p style="margin:0;font:bold 21px/1.35 {FONT};color:#16181a">{e(p['artist'])}{f'<span style="font-weight:normal;color:#4b5054">, {e(p["life"])}</span>' if p['life'] else ''}</p><p style="margin:4px 0 0;font:17px/1.45 {FONT};color:#4b5054">{facts}</p>
{sec('What you’re looking at', p['about'])}{sec('The story', p['story'])}<p style="margin:0;font-size:1px;line-height:30px">&nbsp;</p></td></tr>
{look}
<tr><td class="pad" bgcolor="#ffffff" style="background:#ffffff;padding:26px 32px 30px;font:17px/1.5 {FONT};color:#4b5054"><a href="{page}" style="display:inline-block;background:{wall};color:#ffffff;font:bold 18px/1.3 {FONT};text-decoration:none;padding:12px 22px">{'Open today’s page' if p.get('modern') else 'Zoom in and see its true size'}</a>
<p style="margin:20px 0 0">{e(V.nice(day))}.{count} {credit}</p>{f'<p style="margin:10px 0 0;font-weight:bold;color:#16181a">{e(note)}</p>' if note else ''}{footer}</td></tr>
<tr><td style="padding:24px;font:17px/1.5 {FONT};color:#ffffff" align="center"><a href="{C['site_url']}" style="color:#ffffff;text-decoration:none">{C['name']}</a></td></tr>
</table><!--[if mso]></td></tr></table><![endif]--></td></tr></table></body></html>'''

def text(p, day):
    link = p.get('link') or f"{V.config()['site_url']}painting/{p['id']}/"
    return f"{p['title']}\n{p['artist']}, {p['date']}\n{p['medium']}. {p['museum']}\n\nWhat you're looking at\n{p['about']}\n\nThe story\n{p['story']}\n\nLook closer\n{p['look']}\n\n{link}\n"

def subject(p): return f"{p['title']}, {p['artist']}"
