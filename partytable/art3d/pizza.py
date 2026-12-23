"""Pizza Roulette. Cuts the eight slices out of pizza.webp: uv run --with pillow,numpy,scipy art3d/pizza.py"""
import json, math, os, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, '..', 'public', 'art'); O = os.path.join(H, 'out')
K = 2                                     # Enlarged this much, so edges stay smooth on a sharp screen.
MID, UNIT = (513, 514), 840 / 790         # The middle of the pizza in the picture, and game units per picture pixel.
NAMES = {'margherita': 'Margherita', 'buffalo': 'Buffalo Chicken', 'nduja': 'Nduja', 'veggie': 'Veggie', 'pepperoni': 'Pepperoni', 'prosciutto': 'Prosciutto', 'vodka': 'Vodka Pesto Marinara', 'meat': 'Meat Lovers'}      # Clockwise from the top.
im = Image.open(f'{H}/pizza.webp').convert('RGB'); a = np.asarray(im, float); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w]
r, g, b = a[..., 0], a[..., 1], a[..., 2]
# The table and the shadows in the gaps have next to no green in them; even the sauce has some.
food = nd.gaussian_filter(g, .6) > 32
near = np.hypot(X - MID[0], Y - MID[1]) < 412
lab, n = nd.label(nd.binary_opening(food & near, iterations=2)); size = nd.sum(food, lab, range(1, n + 1))
big = np.argsort(size)[::-1][:8] + 1; print('pieces', n, sorted(size)[::-1][:10])
turn = lambda k: (math.degrees(math.atan2(*(np.array(nd.center_of_mass(lab == k))[::-1] - MID) * (1, -1))) + 22) % 360
spots = {}; look = Image.new('RGBA', (w * K, h * K))
for name, k in zip(NAMES, sorted(big, key=turn)):
    m = nd.binary_fill_holes(nd.binary_closing(np.pad(lab == k, 20), iterations=8))[20:-20, 20:-20]
    m = nd.gaussian_filter(m.astype(float), 1.6); ys, xs = np.where(m > .02); pad = 26
    x0, x1, y0, y1 = xs.min() - pad, xs.max() + pad, ys.min() - pad, ys.max() + pad; box = (x0, y0, x1, y1); sz = ((x1 - x0) * K, (y1 - y0) * K)
    al = Image.fromarray((m * 255).astype('uint8')).crop(box).resize(sz, Image.BICUBIC); al = np.clip((np.asarray(al, float) / 255 - .56) / .2, 0, 1)
    rgb = im.crop(box).resize(sz, Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.4, 70, 2))
    sh = np.roll(nd.gaussian_filter(al, 9), (12, 8), (0, 1)) * .5; out = al + sh * (1 - al)
    c = np.asarray(rgb, float) * (al / np.maximum(out, 1e-6))[..., None]
    t = Image.fromarray(np.dstack([c, out * 255]).clip(0, 255).astype('uint8'), 'RGBA')
    t.save(f'{P}/pizza-{name}.webp', quality=88, method=5); look.alpha_composite(t, (x0 * K, y0 * K))
    cy, cx = nd.center_of_mass(m)
    spots[name] = dict(name=NAMES[name], at=[round(float(v - q) * UNIT, 1) for v, q in zip(((x0 + x1) / 2, (y0 + y1) / 2), MID)], heart=[round(float(cx - MID[0]) * UNIT, 1), round(float(cy - MID[1]) * UNIT, 1)])
json.dump(dict(scale=UNIT / K, slices=spots), open(os.path.join(H, '..', 'src', 'pizza-spots.json'), 'w'), indent=1)
# The ghost pepper, from ghost.py.
for m in ('sly', 'puff', 'roar'): Image.open(f'{O}/ghost-{m}.png').convert('RGBA').save(f'{P}/ghost-{m}.webp', quality=88, method=5)
# The menu's toys are seen from a little lower down, so the whole pizza is squashed to match.
c = look.crop([v * K for v in (MID[0] - 430, MID[1] - 430, MID[0] + 430, MID[1] + 430)]).resize((900, 800), Image.LANCZOS)
c.save(f'{P}/menu-pizza.webp', quality=86, method=5); look.save(f'{O}/pizza-look.png')
