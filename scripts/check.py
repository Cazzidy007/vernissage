"""Stops the day's run if anything is wrong with the library: repeats, missing images, missing words, or a reordered queue."""
import datetime as dt, sys
import email_html as M, vernissage as V
L, q, log, bad = V.library(), V.load('data/queue.json'), V.load('data/log.json'), []
ids = q['main'] + q['sunday']
if len(ids) != len(set(ids)): bad.append('a painting is queued twice')
names = [(L[i]['title'].lower(), L[i]['artist']) for i in ids if i in L]
if len(names) != len(set(names)): bad.append('the same title and artist appears twice')
bad += [f'{i} is queued but not in the library' for i in ids if i not in L]
for i in ids:
    p = L.get(i)
    if not p: continue
    bad += [f'{i} has no {k}' for k in ('title', 'artist', 'date', 'medium', 'museum', 'about', 'story', 'source') if not p.get(k)]
    if any('—' in str(p[k]) for k in ('about', 'story', 'look', 'title')): bad.append(f'{i} has an em dash')
    has = (V.ROOT / f'images/full/{i}.jpg').exists()
    if p.get('modern') and has: bad.append(f'{i} is in copyright and must not have an image here')
    if not p.get('modern') and not all((V.ROOT / f'images/{k}/{i}.jpg').exists() for k in ('full', 'thumb')): bad.append(f'{i} is missing a picture')
    if not p.get('modern') and len(p.get('focus') or []) != 4: bad.append(f'{i} has no close-up points')
    if not all((V.ROOT / f).exists() for f in M.files(p).values()): bad.append(f'{i} is missing an email picture')
    if p.get('modern') and not p.get('link'): bad.append(f'{i} has no link')
s = V.start_date() or dt.date(2026, 12, 18)
seq = V.schedule(s, s + dt.timedelta(days=5000)); got = [i for _, i in seq]
if len(got) != len(set(got)): bad.append('the schedule repeats a painting')
if V.start_date():
    plan = {str(d): i for d, i in seq}
    bad += [f"{x['date']} was {x['id']} but the queue now says {plan.get(x['date'])}" for x in log if plan.get(x['date']) != x['id']]
if bad: sys.exit('\n'.join(bad))
print(f'{len(got)} days planned with no repeats, {sum(1 for i in got if L[i].get("modern"))} of them modern works.')
