"""Honey Squeeze: the picnic table, the honeycomb, the jellies, the bear and the menu picture.
hive.py [quick] [table|board|pieces|bear|menu|pack ...]   100 game units are 1 here."""
import sys; mine = sys.argv[1:]; sys.argv[1:] = ['none']
from tictac import *
quick = 'quick' in mine
WHAT = [a for a in mine if a != 'quick'] or ['table', 'board', 'pieces', 'bear', 'menu', 'pack']
import tictac; tictac.quick = quick
SIDE, R = 4, .69        # The game's: cells along an edge, and from the middle of a cell to its corner. Corners up and down.
WIDE, DEEP = R * math.sqrt(3), R * 1.5

wax = Mat('wax', rough=.32, coat=.6, sss=.35, sss_r=(1, .6, .15))
(_x, _y, wz), wco = wax.xyz(); wn = wax.add('ShaderNodeTexNoise', i_Scale=2.4, i_Detail=4.); wax.link(wco, wn.inputs['Vector'])
wax.color(wax.ramp(wax.math('ADD', wax.math('MULTIPLY', wz, 1.2), wax.math('MULTIPLY', wax.math('SUBTRACT', wn.outputs[0], .5), .35)), [(.0, '#e88a10'), (.3, '#ffb020'), (.65, '#ffd766')]))
honey = Mat('honey', '#ff9f0a', rough=.04, coat=1., emit='#ff9a00', power=.18)
red = Mat('jr', '#ff2747', rough=.1, coat=1., sss=.4, sss_r=(1, .15, .15)); blue = Mat('jb', '#1f7dff', rough=.1, coat=1., sss=.4, sss_r=(.1, .45, 1))
fur = Mat('fur', '#a5622c', rough=.8, sss=.1); fn = fur.add('ShaderNodeTexNoise', i_Scale=22., i_Detail=4.); fur.bump(fn.outputs[0], .5, .05); fur.b.inputs['Sheen Weight'].default_value = .5
muzzle = Mat('muz', '#f3d3a2', rough=.75, sss=.1); muzzle.b.inputs['Sheen Weight'].default_value = .5; inner = Mat('ear', '#ff9f9f', rough=.7)
tongue3 = Mat('tongue3', '#ff6f8f', rough=.3, coat=.6); wood3 = Mat('wood3', '#c98744', rough=.5, coat=.2); jar = Mat('jar', '#ffd9a0', rough=.05, coat=1.); lid3 = Mat('lid3', '#ff5a6e', rough=.25, coat=1.)

def hexd(X, Y, r):
    """How far outside a hexagon with corners up and down, r from middle to corner."""
    X, Y = np.abs(X), np.abs(Y); return np.maximum(X, X * .5 + Y * math.sqrt(3) / 2) - r * math.sqrt(3) / 2
def cells(side): n = side - 1; return [((q + r / 2) * WIDE, -r * DEEP) for r in range(-n, n + 1) for q in range(max(-n, -n - r), min(n, n - r) + 1)]

def comb(side, parent=None):
    """One waxy sheet with a six-sided well for every cell, its edge following the cells."""
    spots = cells(side); reach = max(abs(x) for x, _ in spots) + R + .5; step = .025
    a = np.arange(-reach, reach + step, step); X, Y = np.meshgrid(a, a)
    d = np.min([hexd(X - x, Y - y, R) for x, y in spots], 0)
    outer = -(d - .17); Zt = .52 * np.sqrt(np.clip(1 - (1 - np.clip(outer / .2, 0, 1)) ** 2, 0, 1))
    Z = Zt - .40 / (1 + np.exp((d + .085) / .017)); m = X.shape[1]; keep = outer >= -.01
    v = [(float(p), float(q), float(c)) for p, q, c in zip(X.ravel(), Y.ravel(), Z.ravel())]
    f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(X.shape[0] - 1) for j in range(m - 1) if keep[i, j] or keep[i + 1, j + 1]]
    o = obj('comb', v, f, wax, parent)
    r = random.Random(6)
    for x, y in spots: blob((x, y, .10), (R * .72, R * .72, .06), honey, parent)
    for x, y in spots:
        if r.random() < .3: a_ = r.uniform(0, 6.3); blob((x + .3 * math.cos(a_), y + .3 * math.sin(a_), .16), (.05, .05, .03), white, parent)
    return o

def jelly(kind, mood, at=(0, 0, 0), size=1., turn=0.):
    e = empty(kind, at); e.scale = (size,) * 3; e.rotation_euler.z = turn; mat = red if kind == 'r' else blue
    def f(x, y, z): return smax(hexd(x, y, .63 - .13) - .11 + .10 * np.clip(z - .2, 0, 1), np.abs(z - .36) - .30, .16)
    solid('jelly', f, (-.75, -.75, -.05), (.75, .75, .85), mat, .014, e, 3)
    for s in (-1, 1): eye(e, s * .215, .06, .66, mood, .9); blob((s * .37, -.10, .64), (.075, .05, .03), blush, e)
    lips(e, 0, -.17, .66, mood)
    if mood == 'scared': sweat(e, -.40, .36, .58)
    return e

def bear(mouth_):
    """His head from above, looking down the screen: 'shut', 'wide' or 'full'."""
    e = empty('bear', (0, 0, 0))
    for s in (-1, 1): blob((s * 1.32, 1.18, .5), (.62, .60, .42), fur, e); blob((s * 1.30, 1.10, .82), (.36, .34, .2), inner, e)
    blob((0, .1, .75), (1.85, 1.60, 1.15), fur, e)
    if mouth_ == 'full':
        for s in (-1, 1): blob((s * 1.05, -.62, 1.05), (.85, .75, .8), fur, e)
    y = -.72; blob((0, y, 1.55), (.98, .74, .52), muzzle, e); blob((0, y + .38, 2.02), (.32, .22, .18), ink, e); blob((-.09, y + .45, 2.18), (.09, .05, .03), white, e)
    if mouth_ == 'wide':
        blob((0, y - .62, 1.50), (.98, .82, .5), fur, e); blob((0, y - .55, 1.70), (.84, .68, .42), mouth, e); blob((0, y - .82, 1.98), (.5, .36, .16), tongue3, e)
        for s in (-1, 1): blob((s * .42, y - .05, 2.0), (.11, .16, .1), white, e)
    elif mouth_ == 'full':
        tube([(-.4, y - .22, 1.98), (-.2, y - .32, 2.0), (0, y - .24, 2.05), (.2, y - .32, 2.0), (.4, y - .22, 1.98)], .05, ink, e); blob((.36, y - .42, 1.92), (.17, .2, .1), tongue3, e)
    else: tube([(-.36, y - .18, 1.99), (-.18, y - .30, 2.02), (0, y - .16, 2.06), (.18, y - .30, 2.02), (.36, y - .18, 1.99)], .05, ink, e)
    for s in (-1, 1): eye(e, s * .62, .28, 1.80, 'happy' if mouth_ == 'full' else 'calm', 1.7); blob((s * 1.12, -.22, 1.62), (.22, .14, .08), blush, e, (0, s * .5, 0))
    return e

if 'table' in WHAT:
    wipe()
    # A picnic cloth in soft green gingham.
    cloth = Mat('cloth', rough=.75, coat=.05); (x, y, _), co = cloth.xyz()
    check = lambda v: cloth.math('GREATER_THAN', cloth.math('SINE', cloth.math('MULTIPLY', v, math.pi / .8)), 0.)
    cloth.color(cloth.ramp(cloth.math('MULTIPLY', cloth.math('ADD', check(x), check(y)), .5), [(0., '#efe3ff'), (.5, '#c6a8ec'), (1., '#9a74cf')], False))
    weave = cloth.add('ShaderNodeTexNoise', i_Scale=30.); cloth.link(co, weave.inputs['Vector']); cloth.bump(weave.outputs[0], .2, .02)
    obj('cloth', [(-16, -16, 0), (16, -16, 0), (16, 16, 0), (-16, 16, 0)], [(0, 1, 2, 3)], cloth)
    area((-6, 6, 10), (0, 0, 0), 5., '#fff0dc', 1400); area((9, -7, 8), (0, 0, 0), 4., '#ffb3c8', 550); area((7, 10, 7), (0, 0, 0), 4., '#ffe2b0', 500); world('#ffe4f0', .35)
    def pot(px, py, r):
        for prof, mt in (([(1e-3, .02), (r, .05), (r * 1.05, 1.0), (r * .9, 1.25), (r * .82, 1.25), (r * .82, .9), (1e-3, .85)], jar), ):
            v, f = lathe(prof, 72); o = obj('p', v, f, mt); o.location = (px, py, 0)
        blob((px, py, 1.0), (r * .84, r * .84, .08), honey, None); blob((px - r * .3, py + r * .35, 1.09), (r * .16, r * .1, .02), white, None)
    def dipper(px, py, turn):
        e = empty('d', (px, py, 0)); e.rotation_euler.z = turn; tube([(0, 0, .3), (0, 2.5, .3)], .1, wood3, e)
        for k in range(5): blob((0, -.1 - .19 * k, .32), ((.3, .38, .4, .36, .26)[k], .075, .3), wood3, e)
    def flower(px, py, s, c):
        for k in range(6): a = k * math.pi / 3; blob((px + .34 * s * math.cos(a), py + .34 * s * math.sin(a), .1), (.26 * s, .17 * s, .07), c, None, (0, 0, a))
        blob((px, py, .16), (.18 * s, .18 * s, .1), sun, None)
    def bee(px, py, turn):
        e = empty('bee', (px, py, .25)); e.rotation_euler.z = turn; blob((0, 0, 0), (.42, .3, .28), sun, e)
        for q in (-.16, .1): tube([(q, .27 * math.cos(a), .27 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], .055, ink, e)
        for s in (-1, 1): blob((-.02, s * .36, .2), (.17, .3, .04), white, e, (0, 0, s * .35)); blob((.36, s * .11, .16), (.045, .045, .04), ink, e)
    pot(-3.7, 7.6, 1.35); dipper(-1.4, 7.4, -.6); pot(4.7, -7.9, 1.15); dipper(2.4, -7.0, 2.3)
    bread = Mat('bread', '#f0b566', rough=.6, sss=.2); crust = Mat('crust', '#b06a2c', rough=.6)
    for px, py, t in ((3.5, 7.9, .3), (-3.6, -7.7, -.25)):
        for r_, mt, z in ((1.28, crust, .18), (1.14, bread, .26)): o = solid('br', lambda x, y, z_: sup(x, y, z_, (0, 0, 0), (r_, r_ * .95, .18), 4.), (-1.5, -1.5, -.3), (1.5, 1.5, .3), mt, .04, None, 2); o.location = (px, py, z); o.rotation_euler.z = t
        blob((px - .1, py, .46), (.78, .62, .07), honey, None); blob((px + .3, py - .6, .44), (.3, .4, .06), honey, None)
    for px, py, s, m in ((.4, 9.1, 1.2, white), (-6.1, 5.4, 1., pink), (6.2, 5.2, 1.1, white), (-6.2, -5.3, 1.1, white), (6.1, -4.9, 1., pink), (-.6, -9.0, 1.2, pink), (-5.8, 9.9, 1., white), (.3, -6.6, .8, white)): flower(px, py, s, m)
    bee(1.2, 6.3, .5); bee(-1.3, -6.7, 2.6); bee(6.0, 9.6, 3.6)
    top(None, 1., 64, 'hive-table', False)

if 'board' in WHAT:
    wipe(); area((-6, 6, 9), (0, 0, 0), 3., '#ffeed8', 1400); area((8, -6, 8), (0, 0, 0), 4., '#ffb8a0', 380); world('#9a7a60', .5)
    comb(SIDE); catcher(-.02); top((-500, -480, 500, 480), 1.25, 64, 'hive-board')

if 'pieces' in WHAT:
    for kind in 'rb':
        for mood in ('calm', 'scared', 'happy'):
            wipe(); studio(); jelly(kind, mood); catcher(0.); top((-100, -100, 100, 100), 1.2, 80, f'hive-{kind}' + ('' if mood == 'calm' else '-' + mood))

if 'bear' in WHAT:
    for m in ('shut', 'wide', 'full'):
        wipe(); studio(1.5); bear(m); top((-250, -270, 250, 290), 1.25, 80, 'hive-bear-' + m)

if 'menu' in WHAT:
    wipe()
    area((-4., -5., 7.5), (0, 0, .5), 3.2, '#ffe6c4', 850); area((5., 4.5, 5.), (0, 0, .5), 2.5, '#ff9ac0', 420); area((-5.6, 3.6, 3.6), (0, 0, .6), 2.2, '#b98bff', 380); world('#6a4560', .5)
    a, k = math.radians(-8), 1.1; e = empty('w', (0, 0, 0)); comb(3, e); e.rotation_euler.z = a; e.scale = (k,) * 3
    for (x, y), what in zip(cells(3), '..r.bbrrbrb.rbb..r.'):
        if what != '.': jelly(what, 'scared' if (what == 'r' and abs(x) < .1 and abs(y) < .1) else 'happy' if what == 'b' else 'calm', (k * (x * math.cos(a) - y * math.sin(a)), k * (x * math.sin(a) + y * math.cos(a)), .16), k, a)
    catcher(-.05); aim((0, -.1, .1), math.radians(58), 22, 7.1); cam.dof.use_dof = False
    setup(.45 if quick else 1., 24 if quick else 96, True, (-500, -500, 500, 500)); render('menu-hive')

if 'pack' in WHAT:
    H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, '..', 'public', 'art')
    im = lambda n, m='RGBA': Image.open(os.path.join(OUT, n + '.png')).convert(m)
    def save(i, n, q=86): i.save(f'{P}/{n}.webp', quality=q, method=6)
    c = im('hive-table', 'RGB'); cw, ch = c.size; X, Y = np.meshgrid((np.arange(cw) + .5) / cw * 1350 - 675, (np.arange(ch) + .5) / ch * 2300 - 1150)
    shade = 1 - .5 * np.clip((np.hypot(X, Y * .72) - 480) / 480, 0, 1) ** 1.3
    a = np.dstack([np.asarray(c, float) * shade[..., None], 255 * np.clip((675 - np.abs(X)) / 110, 0, 1)])
    save(Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA'), 'hive-table', 82)
    save(c.crop((0, (ch - cw) // 2, cw, (ch + cw) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'hive-table-far')
    def soft(t):
        """Fades a shadow out before the edge of its picture, so no square shows."""
        a = np.asarray(t).astype(float); h, w_ = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w_]
        a[..., 3] = np.clip((a[..., 3] - 26) * 255 / 229, 0, 255)
        edge = np.clip(np.minimum(np.minimum(X, w_ - 1 - X), np.minimum(Y, h - 1 - Y)) / (w_ * .06), 0, 1); k = a[..., 3] / 255
        a[..., 3] *= edge + (1 - edge) * np.clip((k - .6) / .3, 0, 1)
        return Image.fromarray(a.round().astype('uint8'), 'RGBA')
    for n in ['hive-board', 'menu-hive'] + [f'hive-{k}{m}' for k in 'rb' for m in ('', '-scared', '-happy')]: save(soft(im(n)), n, 88)
    for n in ('shut', 'wide', 'full'): save(im('hive-bear-' + n), 'hive-bear-' + n, 88)
    print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P)) if 'hive' in f}, 'KB')
