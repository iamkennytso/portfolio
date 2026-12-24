"""Puts the cats from cats.py on the Memory Match cards: out/card-<name>.png and card-back.png, and a sheet of them all."""
import os, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); K = 4; W, H = 138 * K, 172 * K
# Its background, light and deep, and what is printed on that.
LOOK = dict(ginger=('#5fd8cc', '#1f9fa3', 'dots'), void=('#ffb14a', '#f0701e', 'rays'), rag=('#ffb3d0', '#f0709f', 'dots'), calico=('#8fd2ff', '#3f93e6', 'paws'), tuxedo=('#ffe08a', '#f5b52e', 'stripes'),
    blue=('#ff9a8a', '#e6503f', 'paws'), sphynx=('#c6ec7a', '#74b83a', 'dots'), persian=('#b58cf0', '#6d3fc4', 'rays'), bengal=('#4fc07a', '#14753f', 'stripes'), fold=('#5a74d8', '#263a94', 'stars'), milkshake=('#ff7fc4', '#c22f8c', 'rays'), thief=('#e8495f', '#8f1430', 'stripes'))
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
Y, X = np.mgrid[0:H, 0:W]
def rr(x0, y0, x1, y1, r):
    m = Image.new('L', (W * 2, H * 2)); ImageDraw.Draw(m).rounded_rectangle([v * K * 2 for v in (x0, y0, x1, y1)], r * K * 2, fill=255); return m.resize((W, H), Image.LANCZOS)
def grad(a, b, cy=.42): d = np.clip(np.hypot((X - W / 2) / W, (Y - H * cy) / H) / .68, 0, 1)[..., None]; return Image.fromarray((np.array(rgb(a)) * (1 - d) + np.array(rgb(b)) * d).astype('uint8'), 'RGB')
def motif(kind):
    m = Image.new('L', (W * 2, H * 2)); d = ImageDraw.Draw(m); k = K * 2; o = lambda x, y, rx, ry: d.ellipse([(x - rx) * k, (y - ry) * k, (x + rx) * k, (y + ry) * k], fill=255)
    if kind == 'rays':
        for i in range(12): a = i * math.pi / 6; d.polygon([(69 * k, 72 * k)] + [((69 + 200 * math.cos(t)) * k, (72 + 200 * math.sin(t)) * k) for t in (a, a + math.pi / 12)], fill=255)
    elif kind == 'stripes':
        for i in range(-12, 14): d.polygon([(v * k, w * k) for v, w in ((i * 24, 0), (i * 24 + 12, 0), (i * 24 + 184, 172), (i * 24 + 172, 172))], fill=255)
    else:
        for r in range(9):
            for c in range(7):
                x, y = c * 24 + (r % 2) * 12 - 3, r * 21 + 4
                if kind == 'dots': o(x, y, 4.5, 4.5)
                elif kind == 'paws': o(x, y + 2, 4.2, 3.4); [o(x + a, y - b, 1.5, 1.9) for a, b in ((-4.6, 1.6), (-1.7, 4.2), (1.7, 4.2), (4.6, 1.6))]
                else: d.polygon([((x + q * math.sin(i * math.pi / 5)) * k, (y - q * math.cos(i * math.pi / 5)) * k) for i in range(10) for q in ((5.5, 2.4)[i % 2],)], fill=255)
    return m.resize((W, H), Image.LANCZOS)
outer, inner = rr(5, 4, 133, 166, 17), rr(13, 12, 125, 158, 11)
def blank(top, low):
    """The card itself, thick and rounded like everything else on the table."""
    c = Image.new('RGBA', (W, H)); sh = Image.new('L', (W, H)); sh.paste(outer, (0, int(2.5 * K))); sh = sh.filter(ImageFilter.GaussianBlur(1.6 * K)).point(lambda v: int(v * .45)); c.paste((30, 8, 20, 255), (0, 0), outer); c = Image.new('RGBA', (W, H), (30, 8, 20, 0)); c.putalpha(sh)
    edge = Image.new('RGBA', (W, H), rgb(low) + (255,)); edge.putalpha(Image.fromarray(np.maximum(np.asarray(outer), np.roll(np.asarray(outer), int(1.8 * K), 0)))); c.alpha_composite(edge)
    face = Image.new('RGBA', (W, H), rgb(top) + (255,)); face.putalpha(outer); c.alpha_composite(face); return c
def light(m, dy, blur, k):      # A soft lit or shaded lip just inside a shape.
    a = np.asarray(m, float); b = np.asarray(Image.fromarray(np.roll(a, int(dy * K), 0).astype('uint8')).filter(ImageFilter.GaussianBlur(blur * K)), float); return Image.fromarray((np.clip(a - b, 0, 255) * k * (a / 255)).astype('uint8'))
def on(c, col, m): t = Image.new('RGBA', (W, H), rgb(col) + (255,)); t.putalpha(m); c.alpha_composite(t)
def cut(m, by): return Image.fromarray((np.asarray(m, float) * np.asarray(by, float) / 255).astype('uint8'))
def panel(c, a, b, kind, k=.16):
    p = grad(a, b).convert('RGBA'); p.putalpha(inner); c.alpha_composite(p); on(c, '#ffffff', cut(motif(kind).point(lambda v: int(v * k)), inner))
# Each cat is there twice, like a king or queen, so there is no wrong way up. The two halves meet on a slant.
_d = ((Y - H / 2 + K) - .24 * (X - W / 2)) / K      # Below the line is more than 0. The pictures turn about the middle of the panel.
TOP = Image.fromarray((np.clip(.5 - _d, 0, 1) * 255).astype('uint8')); LINE = Image.fromarray((np.clip(2.1 - np.abs(_d), 0, 1) * 255).astype('uint8'))
UNIT, DROP = 35., dict(persian=5, sphynx=2)      # How big the cats are, and which need to sit lower.
def turned(i): r = Image.new(i.mode, (W, H)); r.paste(i.rotate(180), (0, -2 * K)); return r      # The panel's middle is one unit above the card's.
def card(n):
    a, b, kind = LOOK[n]; c = blank('#fff8ea', '#d9b98c'); p = grad(a, b, .30).convert('RGBA'); on(p, '#ffffff', motif(kind).point(lambda v: int(v * .16)))
    t = Image.open(f'{O}/mem-{n}.png').convert('RGBA'); w = round(2.4 * UNIT * K); t = t.resize((w, round(w * t.height / t.width)), Image.LANCZOS)
    L = Image.new('RGBA', (W, H)); L.paste(t, ((W - w) // 2, round((4 + DROP.get(n, 0)) * K))); al = np.asarray(L.getchannel('A'))
    on(p, '#2a0a20', Image.fromarray(np.roll(np.roll(al, 3 * K, 0), 2 * K, 1)).filter(ImageFilter.GaussianBlur(3 * K)).point(lambda v: int(v * .38))); p.alpha_composite(L)
    both = Image.composite(p, turned(p), TOP); on(both, '#fff8ea', LINE); both.putalpha(inner); c.alpha_composite(both)
    on(c, '#2a0a20', light(inner, 2, 2, .45)); on(c, '#ffffff', light(outer, 1.2, .8, .7)); return c
def back():
    c = blank('#fff8ea', '#d9b98c'); panel(c, '#ff6f8f', '#c4224e', 'paws', .13); t = Image.open(f'{O}/mem-back.png').convert('RGBA'); t = t.crop(t.getbbox()); w = 74 * K; t = t.resize((w, round(w * t.height / t.width)), Image.LANCZOS)
    L = Image.new('RGBA', (W, H)); L.paste(t, ((W - w) // 2, (H - 2 * K - t.height) // 2)); al = L.getchannel('A'); on(c, '#5a0820', Image.fromarray(np.roll(np.asarray(al), 4 * K, 0)).filter(ImageFilter.GaussianBlur(3 * K)).point(lambda v: int(v * .5)))
    c.alpha_composite(L); on(c, '#2a0a20', light(inner, 2, 2, .45)); return c
want = sys.argv[1:]      # Named cards only, when the other cats' renders are not to hand.
pics = {n: card(n) for n in want or LOOK}
if not want: pics['back'] = back()
for n, p in pics.items(): p.save(f'{O}/card-{n}.png')
if want: sys.exit()
wood = Image.open(f'{O}/menu-wood.png').convert('RGB'); cw, ch, g = 276, 344, 14; w, h = 5 * (cw + g) + 60, 3 * (ch + g) + 60
s = wood.resize((w, round(w * wood.height / wood.width))).crop((0, 300, w, 300 + h))
for i, n in enumerate(pics): row = i // 5; k = 3 if row == 2 else 5; p = pics[n].resize((cw, ch), Image.LANCZOS); s.paste(p, (round((w - k * (cw + g) + g) / 2 + i % 5 * (cw + g)), 34 + row * (ch + g)), p)
s.save(f'{O}/memory-cards.png')
