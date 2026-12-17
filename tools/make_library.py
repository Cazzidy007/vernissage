"""Turn the working files into data/paintings.json and data/queue.json. Usage: make_library.py records.json images.json files.json"""
import json, random, re, sys
R = json.load(open(sys.argv[1])); IMG = json.load(open(sys.argv[2])); F = json.load(open(sys.argv[3]))
random.seed(1907)
def hi(f):
    v = F.get('File:'+f.replace('_', ' ')) or {}; t = v.get('thumburl', '').split('?')[0]
    if v.get('width', 0) > 2600 and '/1280px-' in t: return t.replace('/1280px-', '/3840px-') if v['width'] > 3840 else v['url'].split('?')[0] if v.get('size', 9e9) < 12e6 else t.replace('/1280px-', '/1920px-')
    return (v.get('url') or '').split('?')[0]
def museum_link(r):
    if r['moma']: return f"https://www.moma.org/collection/works/{r['moma'][0]}"
    for u in r['desc']:
        if re.search(r'(tate\.org|whitney|metmuseum|artic\.edu|nga\.gov|museoreinasofia|moma\.org|lacma|menil|nrm\.org|npg\.si|thebroad|phillips|guggenheim|museothyssen|nga\.gov\.au|sfmoma|glasgow)', u): return u
    return 'https://en.wikipedia.org/wiki/' + r['page'].replace(' ', '_')
words = lambda s: len(s.split())
def good(r):
    if r['hand']: return True
    return bool(r['look']) and words(r['about']) >= 26 and words(r['story']) >= 34
out = {}
for r in R:
    if not good(r): continue
    if not r['modern'] and r['id'] not in IMG: continue
    p = {k: r[k] for k in ('id', 'title', 'artist', 'life', 'date', 'year', 'medium', 'h', 'w', 'museum', 'look', 'about', 'story')}
    p['style'] = r['styleName']; p['hand'] = r['hand']
    p['source'] = 'https://en.wikipedia.org/wiki/' + r['page'].replace(' ', '_')
    if r['modern']:
        p['modern'] = True; p['link'] = museum_link(r); p['colors'] = []
        p.update(wall='#3a4148', night='#23282d', tint='#e1e4e8'); p['ar'] = round(r['w']/r['h'], 4) if r['h'] and r['w'] else 1.3
    else:
        i = IMG[r['id']]; p.update(i); p['file'] = 'https://commons.wikimedia.org/wiki/File:' + r['img'].replace(' ', '_'); p['hi'] = hi(r['img'])
        if p['h'] and p['w'] and not p.get('strip'):  # catalogue sizes are sometimes swapped or include the frame; trust the picture's own shape
            a = p['w']/p['h']
            if abs(a/p['ar']-1) > .13:
                if abs((1/a)/p['ar']-1) < .10: p['h'], p['w'] = p['w'], p['h']
                else: print('size dropped', p['title'], p['h'], p['w'], p['ar']); p['h'] = p['w'] = None
        if not (p['h'] and p['w']): p['h'] = p['w'] = None
    out[p['id']] = p
main = [p for p in out.values() if not p['modern']] if False else [p for p in out.values() if not p.get('modern')]
sunday = [p for p in out.values() if p.get('modern')]
def spread(first, rest, opening):
    """Order with variety: no artist twice in 9 days, no style twice running."""
    seq = list(opening); pools = [[p for p in first if p not in opening], rest]
    for pool in pools:
        random.shuffle(pool)
        while pool:
            def bad(p):
                b = 0
                for k, q in enumerate(reversed(seq[-9:])):
                    if q['artist'] == p['artist']: b += 20-k
                    if q['style'] == p['style']: b += 8/(k+1)
                    if q.get('wall') == p.get('wall'): b += 2/(k+1)
                return b + sum(1 for q in pool if q['artist'] == p['artist'])*-.6
            best = min(pool, key=bad); pool.remove(best); seq.append(best)
    return seq
famous = 'mona-lisa the-hunters-in-the-snow girl-with-a-pearl-earring wanderer-above-the-sea-of-fog the-kiss the-calling-of-saint-matthew'.split()
op = [out[i] for i in famous if i in out]
N, S = 313, 52
hand = [p for p in main if p['hand']]; rest = sorted((p for p in main if not p['hand']), key=lambda p: -next(r['n'] for r in R if r['id'] == p['id']))[:N-len(hand)]
seq = spread(hand, rest, op)[:N]
opm = [out[i] for i in ('nighthawks', 'the-persistence-of-memory', 'guernica') if i in out]
sm = spread([p for p in sunday if p['hand']], [p for p in sunday if not p['hand']], opm)[:S]
keep = {p['id'] for p in seq+sm}
json.dump([out[i] for i in out if i in keep], open('data/paintings.json', 'w'), ensure_ascii=False, indent=1)
json.dump(dict(main=[p['id'] for p in seq], sunday=[p['id'] for p in sm]), open('data/queue.json', 'w'), indent=0)
print('available', len(main), len(sunday), 'queued', len(seq), len(sm), 'handwritten', sum(p['hand'] for p in seq+sm))
