"""Resize downloaded originals, and work out a gallery wall color for each painting."""
import json, math, os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
RAW, OUT = sys.argv[1], sys.argv[2]
CUT = {'ophelia', 'medusa', 'the-turkish-bath', 'doni-tondo', 'self-portrait-in-a-convex-mirror', 'the-temptation-of-st-anthony', 'virgin-of-the-rocks', 'the-baptism-of-christ', 'the-elevation-of-the-cross', 'portinari-altarpiece', 'the-pioneer', 'ognissanti-madonna', 'the-last-of-england', 'annunciation-with-saint-margaret-and-saint-ansanus'}

def lin(c): c /= 255; return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def oklch(r, g, b):
    r, g, b = lin(r), lin(g), lin(b)
    l = (.4122214708*r + .5363325363*g + .0514459929*b) ** (1/3)
    m = (.2119034982*r + .6806995451*g + .1073969566*b) ** (1/3)
    s = (.0883024619*r + .2817188376*g + .6299787005*b) ** (1/3)
    L = .2104542553*l + .793617785*m - .0040720468*s
    A = 1.9779984951*l - 2.428592205*m + .4505937099*s
    B = .0259040371*l + .7827717662*m - .808675766*s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360
def to_hex(L, C, H):
    while True:
        a, b = C*math.cos(math.radians(H)), C*math.sin(math.radians(H))
        l, m, s = (L+.3963377774*a+.2158037573*b)**3, (L-.1055613458*a-.0638541728*b)**3, (L-.0894841775*a-1.291485548*b)**3
        rgb = (4.0767416621*l-3.3077115913*m+.2309699292*s, -1.2684380046*l+2.6097574011*m-.3413193965*s, -.0041960863*l-.7034186147*m+1.707614701*s)
        if all(-.0005 <= c <= 1.0005 for c in rgb) or C < .005: break
        C *= .93
    f = lambda c: round(255*(12.92*c if c <= .0031308 else 1.055*c**(1/2.4)-.055))
    return '#%02x%02x%02x' % tuple(max(0, min(255, f(max(0, c)))) for c in rgb)

def wall(im):
    """Pick the painting's most telling hue. Old varnish makes everything brown, so brown has to work harder to win."""
    q = im.convert('RGB').resize((96, 96)).quantize(24, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette(); best = (0, 250, .02); cool = (0, 0, 0); bins = [0]*12; light = []
    for n, i in q.getcolors():
        L, C, H = oklch(*pal[i*3:i*3+3]); w = n/9216; light.append(L*w)
        if C < .025 or L < .14: continue
        bins[int(H//30)] += w*C
        score = w**.55 * C
        if not 38 <= H <= 122 and score > cool[0]: cool = (score, H, C)
        if score > best[0]: best = (score, H, C)
    _, H, C = best
    if 38 <= H <= 122:  # brown and ochre: hang it the way old galleries do, on the next color in the picture, or on green or red damask
        if cool[0] > best[0]*.22: _, H, C = cool
        elif H > 72: H, C = 162, .065
        else: H, C = 20, .10
    c = min(.088, max(.042, C*.85))
    total = sum(bins) or 1
    names = ['Red', 'Orange', 'Orange', 'Yellow', 'Green', 'Green', 'Green', 'Blue', 'Blue', 'Violet', 'Violet', 'Red']
    tally = {}
    for k, v in enumerate(bins): tally[names[k]] = tally.get(names[k], 0) + v/total
    colors = [k for k, v in sorted(tally.items(), key=lambda t: -t[1]) if v > .22][:2]
    return dict(wall=to_hex(.385, c, H), night=to_hex(.25, c*.75, H), tint=to_hex(.90, min(c, .05), H), colors=colors)

res = {}
for f in sorted(os.listdir(RAW)):
    pid = f.rsplit('.', 1)[0]; im = Image.open(f'{RAW}/{f}').convert('RGB'); W, H = im.size
    rec = dict(ar=round(W/H, 4)); scroll = W/H > 2.7
    if scroll:  # long handscrolls: keep the whole strip, and crop one readable stretch as the main picture
        strip = im.copy(); strip.thumbnail((6000, 520), Image.LANCZOS); strip.save(f'{OUT}/full/{pid}-strip.jpg', quality=82, progressive=True)
        at = {'a-thousand-li-of-rivers-and-mountains': .36, 'along-the-river-during-the-qingming-festival': .47, 'dwelling-in-the-fuchun-mountains': .62, 'the-night-revels-of-han-xizai': .12}.get(pid, .3)
        cw = int(H*1.9); x = int((W-cw)*at); im = im.crop((x, 0, x+cw, H)); rec['strip'] = True; rec['ar'] = round(im.width/im.height, 4)
    col = wall(im)
    if pid in CUT:  # round, arched or split pictures photographed on white: let the gallery wall show through instead
        from PIL import ImageDraw
        im.thumbnail((1500, 1500), Image.LANCZOS); w0, h0 = im.size; rgb = tuple(int(col['wall'][i:i+2], 16) for i in (1, 3, 5))
        for x in range(0, w0, 6):
            for y in (0, h0-1):
                if min(im.getpixel((x, y))) > 215: ImageDraw.floodfill(im, (x, y), rgb, thresh=60)
        for y in range(0, h0, 6):
            for x in (0, w0-1):
                if min(im.getpixel((x, y))) > 215: ImageDraw.floodfill(im, (x, y), rgb, thresh=60)
    full = im.copy(); full.thumbnail((1400, 1400), Image.LANCZOS); full.save(f'{OUT}/full/{pid}.jpg', quality=82, progressive=True, subsampling=0 if max(full.size) < 900 else 2)
    th = im.copy(); th.thumbnail((720, 480), Image.LANCZOS); th.save(f'{OUT}/thumb/{pid}.jpg', quality=78, progressive=True)
    rec.update(pw=full.width, ph=full.height, **col); res[pid] = rec
json.dump(res, open(sys.argv[3], 'w'), indent=0)
print(len(res))
