"""Make the pictures the site and email use, and pick two colors from each painting.

    python tools/process_images.py <big scans> <smaller scans> <out.json>

full/    up to 2200 px, for the full-screen view      thumb/   for the film strip and collection
close/   the "look closer" crop, for the email         *-strip  the whole length of a handscroll
"""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
BIG, RAW, RES = sys.argv[1:4]; OUT = 'images'
FOCUS = json.load(open('tools/focus.json')); QUEUE = json.load(open('data/queue.json'))['main']
CUT = {'ophelia', 'the-turkish-bath', 'doni-tondo', 'the-temptation-of-st-anthony', 'virgin-of-the-rocks', 'the-elevation-of-the-cross', 'portinari-altarpiece', 'the-pioneer', 'ognissanti-madonna'}
TRIM = {'the-starry-night': (.019, .012, .981, .985), 'angelus-novus': (.09, .05, .93, .94), 'black-square': (.01, .01, .99, .99), 'composition-with-red-blue-and-yellow': (.03, .03, .97, .97),
        'les-demoiselles-davignon': (.02, .02, .98, .98), 'the-third-class-carriage': (.01, .015, .985, .98), 'pine-trees': (.02, .045, .98, .955), 'wind-god-and-thunder-god': (.02, .06, .98, .94), 'the-court-of-gayumars': (.06, .03, .94, .97),
        'judith-and-the-head-of-holofernes': (.08, .07, .92, .93), 'the-garden-of-earthly-delights': (.005, .01, .995, .99), 'the-scream': (0, 0, .95, 1), 'portrait-of-giovanna-tornabuoni': (.07, .04, .93, .96), 'the-garden-of-death': (.03, .03, .97, .97), 'nymph-of-the-luo-river': (0, .06, 1, .95), 'general-view-of-mount-geumgang': (0, 0, 1, 1)}
AT = {'a-thousand-li-of-rivers-and-mountains': .36, 'along-the-river-during-the-qingming-festival': .47, 'dwelling-in-the-fuchun-mountains': .62, 'the-night-revels-of-han-xizai': .12}

def lin(c): c /= 255; return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def oklch(r, g, b):
    r, g, b = lin(r), lin(g), lin(b)
    l = (.4122214708*r + .5363325363*g + .0514459929*b) ** (1/3); m = (.2119034982*r + .6806995451*g + .1073969566*b) ** (1/3); s = (.0883024619*r + .2817188376*g + .6299787005*b) ** (1/3)
    A = 1.9779984951*l - 2.428592205*m + .4505937099*s; B = .0259040371*l + .7827717662*m - .808675766*s
    return .2104542553*l + .793617785*m - .0040720468*s, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360
def to_hex(L, C, H):
    while True:
        a, b = C*math.cos(math.radians(H)), C*math.sin(math.radians(H))
        l, m, s = (L+.3963377774*a+.2158037573*b)**3, (L-.1055613458*a-.0638541728*b)**3, (L-.0894841775*a-1.291485548*b)**3
        rgb = (4.0767416621*l-3.3077115913*m+.2309699292*s, -1.2684380046*l+2.6097574011*m-.3413193965*s, -.0041960863*l-.7034186147*m+1.707614701*s)
        if all(-.0005 <= c <= 1.0005 for c in rgb) or C < .005: break
        C *= .93
    f = lambda c: round(255*(12.92*c if c <= .0031308 else 1.055*c**(1/2.4)-.055))
    return '#%02x%02x%02x' % tuple(max(0, min(255, f(max(0, c)))) for c in rgb)

def colors(im):
    """night: the dark behind the picture, from its shadows. glow: its most vivid color, lifted until it reads on the dark."""
    q = im.resize((96, 96)).quantize(28, method=Image.Quantize.MEDIANCUT); pal = q.getpalette(); dark = [0, 0, 0]; best = (0, 85, .1); bins = [0]*12
    for n, i in q.getcolors():
        L, C, H = oklch(*pal[i*3:i*3+3]); w = n/9216
        k = w*C*(1.6 if L < .5 else .5); dark[0] += k*math.cos(math.radians(H)); dark[1] += k*math.sin(math.radians(H)); dark[2] += k
        if C > .03 and L > .14: bins[int(H//30)] += w*C
        s = w**.4*C**1.3*(.5+L)
        if C > .035 and L > .35 and s > best[0]: best = (s, H, C)
    H = math.degrees(math.atan2(dark[1], dark[0])) % 360
    total = sum(bins) or 1; names = ['Red', 'Orange', 'Orange', 'Yellow', 'Green', 'Green', 'Green', 'Blue', 'Blue', 'Violet', 'Violet', 'Red']; tally = {}
    for k, v in enumerate(bins): tally[names[k]] = tally.get(names[k], 0)+v/total
    return dict(night=to_hex(.165, .034 if dark[2] > .008 else .008, H), glow=to_hex(.84, min(.15, max(.07, best[2]*1.25)), best[1]), colors=[k for k, v in sorted(tally.items(), key=lambda t: -t[1]) if v > .22][:2])

def one(pid):
    src = next(f for f in (f'{BIG}/{pid}.img', f'{RAW}/{pid}.img') if os.path.exists(f)); im = Image.open(src).convert('RGB')
    if pid in TRIM: a, b, c, d = TRIM[pid]; W, H = im.size; im = im.crop((int(a*W), int(b*H), int(c*W), int(d*H)))
    W, H = im.size; rec = {}
    if W/H > 2.7:
        s = im.copy(); s.thumbnail((7000, 620), Image.LANCZOS); s.save(f'{OUT}/full/{pid}-strip.jpg', quality=80, progressive=True); rec['strip'] = True
        cw = int(H*1.9); x = int((W-cw)*AT.get(pid, .3)); im = im.crop((x, 0, x+cw, H)); W, H = im.size
    col = colors(im)
    if pid in CUT:
        im.thumbnail((2200, 2600), Image.LANCZOS); W, H = im.size; rgb = tuple(int(col['night'][i:i+2], 16) for i in (1, 3, 5))
        for x, y in [(x, y) for x in range(0, W, 8) for y in (0, H-1)]+[(x, y) for y in range(0, H, 8) for x in (0, W-1)]:
            if min(im.getpixel((x, y))) > 215: ImageDraw.floodfill(im, (x, y), rgb, thresh=60)
    full = im.copy(); full.thumbnail((2200, 2500), Image.LANCZOS); full.save(f'{OUT}/full/{pid}.jpg', quality=77, progressive=True)
    th = im.copy(); th.thumbnail((1000, 660), Image.LANCZOS); th.save(f'{OUT}/thumb/{pid}.jpg', quality=76, progressive=True)
    fx, fy = FOCUS[pid][3]; cw = min(W, max(W*.46, min(W, 560)), H*1.6); ch = cw/1.6; x = min(W-cw, max(0, fx*W-cw/2)); y = min(H-ch, max(0, fy*H-ch/2))
    cl = im.crop((int(x), int(y), int(x+cw), int(y+ch))); cl = cl.resize((1200, 750), Image.LANCZOS) if cl.width > 1200 else cl; cl.save(f'{OUT}/close/{pid}.jpg', quality=76, progressive=True)
    rec.update(ar=round(W/H, 4), pw=full.width, ph=full.height, **col); return pid, rec

if __name__ == '__main__':
    for d in ('full', 'thumb', 'close'): os.makedirs(f'{OUT}/{d}', exist_ok=True)
    with ProcessPoolExecutor(2) as ex: res = dict(ex.map(one, QUEUE))
    json.dump(res, open(RES, 'w'), indent=0); print(len(res))
