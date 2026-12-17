"""Send today's painting to subscribers through Brevo. Sends at most once a day, however often it runs.

    python scripts/send_brevo.py            send, if it is time and it has not gone out yet
    python scripts/send_brevo.py --check    confirm the key, sender and list work, and send nothing
"""
import datetime as dt, json, os, sys, urllib.error, urllib.request
import email_html as M, vernissage as V

def api(method, path, body=None):
    r = urllib.request.Request('https://api.brevo.com/v3' + path, method=method, data=json.dumps(body).encode() if body is not None else None,
        headers={'api-key': os.environ['BREVO_API_KEY'], 'content-type': 'application/json', 'accept': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=60) as x: t = x.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as err: sys.exit(f'Brevo said {err.code} on {path}: {err.read().decode()[:400]}')

C = V.config()
if '--check' in sys.argv:
    senders = api('GET', '/senders').get('senders', []); lists = api('GET', '/contacts/lists?limit=50').get('lists', [])
    print('Key works.'); print('Active senders:', sum(1 for s in senders if s.get('active')))
    for l in lists: print(f"List {l['id']}: {l['name']}, {l.get('uniqueSubscribers', l.get('totalSubscribers', '?'))} subscribers")
    sys.exit()

now = V.now(); day = now.date(); pid = V.todays(day)
if not V.start_date(): sys.exit(print('Not launched yet: config.json has no start date.'))
if now.strftime('%H:%M') < C['send_after']: sys.exit(print('Too early, a later run will send it.'))
if day < V.start_date(): sys.exit(print('Starts on', C['start']))
if not pid: sys.exit('The queue has run out. Add more paintings to data/paintings.json and data/queue.json.')
log = V.load('data/log.json')
if any(x['date'] == str(day) for x in log): sys.exit(print('Already sent today.'))
if pid in {x['id'] for x in log}: sys.exit(f'{pid} has been sent before. Was the queue reordered? Only ever add to the end of it.')
if not C['brevo_list_id']: sys.exit(print('Subscriber email is not set up yet: config.json needs brevo_list_id.'))
# The address stays out of this public repo: Brevo already knows which sender is verified.
sender = next((s['email'] for s in api('GET', '/senders').get('senders', []) if s.get('active')), None)
if not sender: sys.exit('Brevo has no verified sender. Add one under Senders.')
p = V.library()[pid]
if not api('GET', f"/contacts/lists/{C['brevo_list_id']}").get('uniqueSubscribers'): print('No subscribers yet, so nothing to send.'); status = 'no subscribers'
else:
    foot = '<p style="margin:10px 0 0">You signed up for this at Vernissage. <a href="{{ unsubscribe }}" style="color:COLOR">Unsubscribe</a></p>'
    n = len(V.hung(day))
    body = M.render(p, day, *(None, None) if p.get('modern') else (f"{C['site_url']}images/full/{pid}.jpg", f"{C['site_url']}images/close/{pid}.jpg"), footer=foot)
    c = api('POST', '/emailCampaigns', dict(name=f'{day} {p["title"]}'[:120], subject=M.subject(p), previewText=(p['look'] or p['about'])[:150], sender=dict(name=C['name'], email=sender), htmlContent=body, recipients=dict(listIds=[C['brevo_list_id']])))
    api('POST', f"/emailCampaigns/{c['id']}/sendNow"); status = 'sent'; print('Sent:', p['title'])
log.append(dict(date=str(day), id=pid, status=status))
(V.ROOT / 'data/log.json').write_text(json.dumps(log, indent=1) + '\n')
