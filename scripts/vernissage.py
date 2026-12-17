"""Shared logic: which painting hangs on which day. Same date in, same painting out, so nothing can repeat."""
import datetime as dt, json, pathlib, re
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent

def load(name): return json.loads((ROOT / name).read_text(encoding='utf-8'))
def config(): return load('config.json')
def curl(s):
    s = re.sub(r"(^|[\s(\[“])'", r'\1‘', s).replace("'", '’')
    return re.sub(r'(^|[\s(\[])"', r'\1“', s).replace('"', '”')
def library():
    out = {}
    for p in load('data/paintings.json'):
        for k in ('title', 'look', 'about', 'story', 'museum'): p[k] = curl(p[k] or '')
        out[p['id']] = p
    return out
def now(): return dt.datetime.now(ZoneInfo(config()['timezone']))

def schedule(start, until):
    """Every (date, id) from start to until. Sundays take the next modern work, other days the next from the main queue."""
    q = load('data/queue.json'); main, modern = iter(q['main']), iter(q['sunday']); out = []; d = start
    while d <= until:
        pid = next(modern, None) if d.weekday() == 6 else next(main, None)
        if pid is None: break
        out.append((d, pid)); d += dt.timedelta(days=1)
    return out

def start_date():
    s = config()['start']; return dt.date.fromisoformat(s) if s else None

def hung(today=None):
    s = start_date(); return schedule(s, today or now().date()) if s else []

def todays(today=None):
    today = today or now().date(); h = hung(today)
    return h[-1][1] if h and h[-1][0] == today else None

def days_left(today=None):
    today = today or now().date(); s = start_date()
    return len(schedule(s, s + dt.timedelta(days=5000))) - len(hung(today)) if s else None

def inches(cm): return f'{cm/2.54:.0f}' if cm >= 25 else f'{cm/2.54:.1f}'.replace('.0', '')
def cm(v): return f'{v:.1f}'.rstrip('0').rstrip('.')
def size(p):
    return f"{cm(p['h'])} × {cm(p['w'])} cm ({inches(p['h'])} × {inches(p['w'])} in)" if p.get('h') and p.get('w') else ''
def nice(d, weekday=True): return (d.strftime('%A, ') if weekday else '') + f"{d.day} {d.strftime('%B %Y')}"
