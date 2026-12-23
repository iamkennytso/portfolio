"""Turns the renders in out/ into the game's pictures in public/art."""
import json, os, numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, 'out'); P = os.path.join(H, '..', 'public', 'art'); os.makedirs(P, exist_ok=True)
S = 1.5; UW, UH = 1350, 2300
spots = json.load(open(f'{O}/spots.json'))
im = lambda n, m='RGB': Image.open(f'{O}/{n}.png').convert(m)
def save(i, n, q=86): i.save(f'{P}/{n}.webp', quality=q, method=5)

def edges(i, dim=1.):
    """Darker towards the ends, and see-through at the sides, where only a wide window ever shows."""
    w, h = i.size; x = (np.arange(w) + .5) / w * UW - UW / 2; y = (np.arange(h) + .5) / h * UH - UH / 2
    X, Y = np.meshgrid(x, y); v = 1 - .55 * np.clip((np.hypot(X, Y * .72) - 480) / 480, 0, 1) ** 1.3
    a = np.asarray(i, float) * (v * dim)[..., None]
    return Image.fromarray(np.dstack([a, 255 * np.clip((UW / 2 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8'), 'RGBA')

for n, dim in (('plate', 1.), ('menu-wood', .74)):
    e = edges(im(n), dim); save(e, 'croc' if n == 'plate' else n)
    c = im(n); w, h = c.size; c = c.crop((0, (h - w) // 2, w, (h + w) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7))
    save(c.point(lambda v: int(v * .45)), ('croc' if n == 'plate' else n) + '-far')
for k in range(10): save(edges(im(f'bite{k}')), f'bite{k}', 86 if k == 9 else 76)
for n in ('chew0', 'chew1', 'chew2', 'wink'): save(edges(im(n)), n, 82)
for n in ('menu-croc', 'menu-cards', 'menu-title'): save(im(n, 'RGBA'), n, 90)

def atlas(name, tiles, width):
    """tiles: name -> (RGBA picture, its middle in game units)."""
    x = y = row = 0; at = {}
    for k, (t, c) in tiles.items():
        if x + t.width > width: x, y, row = 0, y + row + 2, 0
        at[k] = (x, y, t, c); x += t.width + 2; row = max(row, t.height)
    sheet = Image.new('RGBA', (width, y + row)); frames = {}
    for k, (x, y, t, c) in at.items():
        sheet.paste(t, (x, y)); frames[k] = dict(frame=dict(x=x, y=y, w=t.width, h=t.height), at=[round(v, 1) for v in c])
    save(sheet, name, 90); json.dump(dict(frames=frames, meta=dict(scale='1')), open(f'{P}/{name}.json', 'w'))

L, TOP, R, B = spots['eyes']; tiles = {}
for n in [f'{a}-{b}' for a in ('calm', 'unsure', 'scared') for b in 'lcr'] + ['shut', 'wide']:
    t = im('eyes-' + n); w, h = t.size; X, Y = np.meshgrid(np.arange(w), np.arange(h))
    a = np.clip(np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)) / 18, 0, 1) * 255
    tiles[n] = (Image.fromarray(np.dstack([np.asarray(t), a.astype('uint8')]), 'RGBA'), ((L + R) / 2, (TOP + B) / 2))
atlas('croc-eyes', tiles, 1810)

# A pushed-in tooth is drawn as the pixels it changes. Where two neighbours are both in, the pixels of both come
# from the picture with every tooth in, since a blend of the two shows ghosts.
L, TOP, R, B = spots['mouth']; full = im('pressed'); w, h = full.size
up = im('plate'); ox, oy = round((L + UW / 2) * S), round((TOP + UH / 2) * S); up = np.asarray(up.crop((ox, oy, ox + w, oy + h)), float)
X, Y = np.meshgrid(np.arange(w) / S + L, np.arange(h) / S + TOP); masks = []; raw = []; diff = []; pics = []; tiles = {}
def cut(name, pic, mask):
    ys, xs = np.where(mask > 3)
    if not len(xs): return
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    tiles[name] = (Image.fromarray(np.dstack([np.asarray(pic), mask.astype('uint8')])[y0:y1, x0:x1], 'RGBA'), ((x0 + x1) / 2 / S + L, (y0 + y1) / 2 / S + TOP))
for i, s in enumerate(spots['teeth']):
    pic = im(f'single{i}'); d = np.abs(np.asarray(pic, float) - up).max(2); diff.append(d)
    (ax, ay), (bx, by) = s[0], s[2]; t = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
    near = np.clip((92 - np.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay))) / 22, 0, 1)
    m = Image.fromarray(((d > 7) * 255).astype('uint8')).filter(ImageFilter.MedianFilter(5)); raw.append((np.asarray(m) > 0) & (near > 0))
    m = m.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(2.5))
    m = np.clip(np.asarray(m, float) * 1.5, 0, 255) * near; masks.append(m); pics.append(pic)
def spare(m, i, k):
    """Leaves alone what belongs to tooth k, two along from tooth i, which may still be up."""
    return m * ~(raw[k] & ~raw[i]) if 0 <= k < len(raw) else m
LOW = 10      # Teeth in the bottom row, as in scene.py; the rest are the top row.
def across(m, *own):
    """Leaves alone what the other row's teeth change more than these do, down to the light on the gums: the back ones come close."""
    mine = np.max([diff[i] for i in own], 0); grow = lambda a, n: Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(n))
    for k in range(LOW, len(raw)) if own[0] < LOW else range(LOW):
        more = diff[k] > mine; solid = np.asarray(grow((mine > 40) & ~more, 9)) > 0      # Never nibble at these teeth's own edges.
        m = m * (1 - np.asarray(grow(raw[k] & more, 9).filter(ImageFilter.GaussianBlur(3)), float) / 255 * ~solid)
    return m
for i, pic in enumerate(pics): masks[i] = across(spare(spare(masks[i], i, i - 2), i, i + 2), i); cut(f't{i}', pic, masks[i])
for i in range(len(masks) - 1):
    both = (masks[i] > 2) & (masks[i + 1] > 2)
    if both.sum() < 60: continue      # The two rows do not touch.
    # Solid over everything they share, and soft only outside it, where either picture is right.
    m = Image.fromarray((both * 255).astype('uint8')).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(2))
    cut(f'p{i}', full, across(spare(spare(np.asarray(m, float), i + 1, i - 1), i, i + 2), i, i + 1))
# Every tooth in, put together the way the game does it, should look like the picture of just that.
got = Image.fromarray(up.astype('uint8')).convert('RGBA')
for k, (t, (cx, cy)) in tiles.items(): got.alpha_composite(t, (round((cx - L) * S - t.width / 2), round((cy - TOP) * S - t.height / 2)))
off = np.abs(np.asarray(got.convert('RGB'), float) - np.asarray(full, float)).max(2); got.save(f'{O}/check.png')
print('teeth check: worst 0.1%% of pixels are off by %.0f of 255, average %.1f' % (np.percentile(off, 99.9), off.mean()))
atlas('croc-teeth', tiles, 1400)
json.dump(spots['teeth'], open(os.path.join(H, '..', 'src', 'croc-teeth.json'), 'w'))
print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P))}, 'KB')

# Last Sushi and Donut Roulette.
def stage(n, name=None, dim=1.):
    c = im(n); save(edges(c, dim), name or n); w, h = c.size
    save(c.crop((0, (h - w) // 2, w, (h + w) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), (name or n) + '-far')
stage('sushi'); stage('cloth'); stage('knit')
for n in ('ginger void rag calico tuxedo blue sphynx persian bengal fold martini thief back').split(): save(im('card-' + n, 'RGBA').resize((414, 516), Image.LANCZOS), 'card-' + n, 90); stage('pizza-table', dim=.88)      # The last is from table.py.
for m in ('happy', 'peek', 'shock'):
    t = im('cat-' + m); w, h = t.size; X, Y = np.meshgrid(np.arange(w), np.arange(h)); a = np.clip(np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)) / 14, 0, 1) * 255
    save(Image.fromarray(np.dstack([np.asarray(t), a.astype('uint8')]), 'RGBA'), 'cat-' + m)
def soft(t):
    """Fades a shadow out before the edge of its picture, so no square shows. Solid things keep their edge."""
    a = np.asarray(t).astype(float); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w]
    far = np.hypot((X - w / 2) / (w / 2), (Y - h / 2) / (h / 2)); f = np.clip((1 - far) / .42, 0, 1); f = f * f * (3 - 2 * f)
    k = a[..., 3] / 255; a[..., 3] *= f + (1 - f) * np.clip((k - .6) / .3, 0, 1)
    return Image.fromarray(a.round().astype('uint8'), 'RGBA')
import glob
for f in glob.glob(f'{O}/bit-*.png') + glob.glob(f'{O}/donut-*-[025].png') + [f'{O}/{n}.png' for n in ('goo', 'menu-sushi', 'menu-donut')]: n = os.path.basename(f)[:-4]; save(im(n, 'RGBA') if n == 'goo' else soft(im(n, 'RGBA')), n, 84)
