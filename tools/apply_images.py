"""Write the picture data from process_images.py into data/paintings.json."""
import json, sys
img = json.load(open(sys.argv[1])); focus = json.load(open('tools/focus.json')); L = json.load(open('data/paintings.json')); turn = 0
FIELDS = [('#2a0a12', '#a3172e', '#ff9d5c'), ('#071a33', '#1553a6', '#7fd0ff'), ('#1d0b30', '#6a2aa8', '#ff93c8'), ('#06251f', '#0f7d62', '#f3dd6b'), ('#2b1204', '#b5480f', '#ffd166'), ('#10123a', '#3d3fc4', '#ffab8f'), ('#2a0626', '#a11a78', '#ffc46b'), ('#04232b', '#0d7f92', '#ffcf8a')]
for p in L:
    for k in ('wall', 'night', 'tint', 'glow', 'strip', 'hand'): p.pop(k, None)
    if p.get('modern'):  # no picture to take colors from, so each gets one of these deep fields
        n, m, g = FIELDS[turn % len(FIELDS)]; turn += 1; p.update(night=n, mid=m, glow=g, colors=[])
    else: p.update(img[p['id']]); p['focus'] = focus[p['id']]
json.dump(L, open('data/paintings.json', 'w'), ensure_ascii=False, indent=1); print(len(L))
