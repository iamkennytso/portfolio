"""Waffle Four: the breakfast table, the waffle, the berries, the cream and the menu picture.
waffle.py [quick] [table|board|pieces|cream|menu|pack ...]   100 game units are 1 here."""
import sys; mine = sys.argv[1:]; sys.argv[1:] = ['none']
from tictac import *
quick = 'quick' in mine
WHAT = [a for a in mine if a != 'quick'] or ['table', 'board', 'pieces', 'cream', 'menu', 'pack']
import tictac; tictac.quick = quick
COLS, ROWS, CELL = 7, 6, 1.2        # CELL is the game's.

toast_ = Mat('waffle', rough=.62, coat=.12, sss=.15, sss_r=(1, .55, .2))
(_wx, _wy, wz), wco = toast_.xyz()
wn = toast_.add('ShaderNodeTexNoise', i_Scale=2.2, i_Detail=5.); toast_.link(wco, wn.inputs['Vector'])
fine_ = toast_.add('ShaderNodeTexNoise', i_Scale=16., i_Detail=4.); toast_.link(wco, fine_.inputs['Vector'])
heat = toast_.math('ADD', toast_.math('MULTIPLY', wz, 1.05), toast_.math('MULTIPLY', toast_.math('SUBTRACT', wn.outputs[0], .5), .55))
toast_.color(toast_.ramp(heat, [(.0, '#ffd070'), (.28, '#f7b64c'), (.5, '#dd8a2c'), (.72, '#b9621b')]))
toast_.bump(fine_.outputs[0], .35, .03)
syrup = Mat('syrup', '#b4520c', rough=.05, coat=1., emit='#c86410', power=.1)
butter = Mat('butter', '#ffe27a', rough=.35, coat=.5, sss=.3, sss_r=(1, .8, .3))
berry_r = Mat('strawb', '#f0162f', rough=.2, coat=1., sss=.3, sss_r=(1, .15, .1)); seed = Mat('seed', '#ffd873', rough=.3, coat=.6)
leaf = Mat('leafg', '#5cb531', rough=.45, coat=.3)
berry_b = Mat('blueb', rough=.38, coat=.45, sss=.2, sss_r=(.2, .4, 1)); bn = berry_b.add('ShaderNodeTexNoise', i_Scale=1.6, i_Detail=4.)
berry_b.color(berry_b.ramp(bn.outputs[0], [(.3, '#2352d8'), (.7, '#4f86f5')])); crown = Mat('crown', '#1b3aa6', rough=.5, coat=.3)
plate_ = Mat('plate3', '#fff4e4', rough=.12, coat=1.); rim = Mat('rim3', '#ff8fb0', rough=.15, coat=1.)

def iron(parent=None):
    """The whole waffle as one bumpy sheet: ridges, a soft pocket for every berry, and a thick rounded crust."""
    W, H = COLS * CELL / 2, ROWS * CELL / 2; edge, step = .34, .025
    xs = np.arange(-W - edge - .05, W + edge + .051, step); ys = np.arange(-H - edge - .05, H + edge + .051, step)
    X, Y = np.meshgrid(xs, ys)
    qx = np.abs(X) - (W + edge - .45); qy = np.abs(Y) - (H + edge - .45)
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - .45       # Inside is negative.
    top_ = .62 * np.sqrt(np.clip(1 - (1 - np.clip(-d / .3, 0, 1)) ** 2, 0, 1))
    px = (X + W) % CELL - CELL / 2; py = (Y + H) % CELL - CELL / 2
    inside = (np.abs(X) < W) & (np.abs(Y) < H)
    r = (np.abs(px) ** 5 + np.abs(py) ** 5) ** .2
    dip = np.where(inside, 1 / (1 + np.exp((r - .465) / .02)), 0)
    Z = top_ - dip * .46
    n, m = X.shape; keep = d <= 0
    v = [(float(a), float(b), float(c)) for a, b, c in zip(X.ravel(), Y.ravel(), Z.ravel())]
    f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1) if keep[i, j] or keep[i + 1, j + 1]]
    return obj('waffle', v, f, toast_, parent)

def glaze(parent=None):
    """A little syrup caught in the corners of some pockets."""
    r = random.Random(5)
    for c in range(COLS):
        for q in range(ROWS):
            if r.random() < .34:
                a = r.choice([(-1, -1), (1, -1), (-1, 1), (1, 1)]); x, y = (c - 3) * CELL + a[0] * .26, (q - 2.5) * CELL + a[1] * .26
                blob((x, y, .15), (r.uniform(.12, .2), r.uniform(.1, .17), .05), syrup, parent)

def straw_(mood, e):
    blob((0, -.02, .42), (.80, .74, .46), berry_r, e); blob((0, -.36, .40), (.55, .52, .40), berry_r, e)
    r = random.Random(3)
    for x, y in ((-.62, .06), (.62, .06), (-.55, -.30), (.55, -.30), (-.34, -.62), (.34, -.62), (0, -.76), (-.44, .44), (.44, .44), (0, .30)):
        z = .42 + .46 * math.sqrt(max(.02, 1 - (x / .82) ** 2 - ((y + .02) / .80) ** 2)); blob((x, y, z), (.03, .05, .02), seed, e)
    for k in range(6):
        a = math.radians(90 + (k - 2.5) * 34); blob((.34 * math.cos(a), .52 + .24 * math.sin(a), .72), (.27, .10, .05), leaf, e, (0, 0, a))
    tube([(0, .62, .74), (.05, .84, .80)], .055, leaf, e)
def blue_(mood, e):
    blob((0, 0, .44), (.82, .80, .46), berry_b, e)
    for k in range(6):
        a = math.radians(90 + k * 60); blob((.15 * math.cos(a), .60 + .10 * math.sin(a), .78), (.12, .07, .06), crown, e, (0, 0, a))
def berry(kind, mood, at=(0, 0, 0), turn=0., size=1.):
    e = empty(kind, at); e.rotation_euler.z = turn; e.scale = (size,) * 3
    (straw_ if kind == 'r' else blue_)(mood, e)
    for s in (-1, 1): eye(e, s * .27, .0, .87, mood, 1.15); blob((s * .47, -.20, .77), (.10, .065, .04), blush, e, (0, s * .3, 0))
    lips(e, 0, -.24, .87, mood)
    if mood == 'scared': sweat(e, -.55, .42, .74)
    return e

def dish(at, r, inner=plate_):
    x, y = at; v, f = lathe([(1e-3, .06), (r * .68, .06), (r * .8, .14), (r, .24), (r * 1.01, .18), (r * .8, .04), (1e-3, .0)], 96); o = obj('dish', v, f, inner); o.location = (x, y, 0)
    tube([(x + r * .95 * math.cos(a), y + r * .95 * math.sin(a), .235) for a in np.linspace(0, 2 * math.pi, 70, endpoint=False)], .045, rim, None, True)
def cup_(at, r, liquid, mat):
    x, y = at; v, f = lathe([(1e-3, .05), (r * .8, .08), (r * .95, .6), (r, 1.2), (r * .9, 1.22), (r * .84, .7), (1e-3, .6)], 72); o = obj('c', v, f, mat); o.location = (x, y, 0)
    blob((x, y, 1.0), (r * .87, r * .87, .03), liquid, None)

if 'table' in WHAT:
    wipe()
    cloth = Mat('cloth', rough=.75, coat=.05); (x, y, _), co = cloth.xyz()
    check = lambda v: cloth.math('GREATER_THAN', cloth.math('SINE', cloth.math('MULTIPLY', v, math.pi / .8)), 0.)
    cloth.color(cloth.ramp(cloth.math('MULTIPLY', cloth.math('ADD', check(x), check(y)), .5), [(0., '#e6f3ff'), (.5, '#a5d0f2'), (1., '#6fabe0')], False))
    weave = cloth.add('ShaderNodeTexNoise', i_Scale=30.); cloth.link(co, weave.inputs['Vector']); cloth.bump(weave.outputs[0], .2, .02)
    obj('cloth', [(-16, -16, 0), (16, -16, 0), (16, 16, 0), (-16, 16, 0)], [(0, 1, 2, 3)], cloth)
    area((-6, 6, 10), (0, 0, 0), 5., '#fff0dc', 1400); area((9, -7, 8), (0, 0, 0), 4., '#ffb3c8', 550); area((7, 10, 7), (0, 0, 0), 4., '#ffe2b0', 500); world('#ffe4c8', .35)
    juice = Mat('juice', '#ff9d1f', rough=.08, coat=1.); milk = Mat('milk', '#fffaf0', rough=.2, coat=.8); cocoa = Mat('cocoa', '#7a4222', rough=.2, coat=.8)
    yolk = Mat('yolk', '#ffb31a', rough=.1, coat=1., sss=.3, sss_r=(1, .5, .1)); egg = Mat('egg', '#fffdf6', rough=.3, coat=.6)
    mint = Mat('mint3', '#6fd0bd', rough=.15, coat=1.)
    # Above.
    dish((-3.6, 7.6), 2.0); blob((-3.9, 7.8, .2), (1.1, .95, .12), egg, None); blob((-3.2, 7.1, .2), (.9, .8, .11), egg, None); blob((-3.9, 7.9, .3), (.42, .42, .26), yolk, None); blob((-3.1, 7.0, .3), (.38, .38, .24), yolk, None)
    cup_((1.2, 8.2), .95, juice, plate_); cup_((4.9, 6.6), 1.0, cocoa, mint)
    for a, q in ((0, 0), (1.2, .32), (3.3, .34), (5.1, .3)): blob((4.9 + q * math.cos(a), 6.6 + q * math.sin(a), 1.06), (.2, .18, .1), whip, None)
    # Below.
    dish((3.7, -7.7), 2.0, plate_)
    for k in range(3): blob((3.7 + .06 * k, -7.7 - .05 * k, .3 + .28 * k), (1.35, 1.3, .17), toast_, None)
    blob((3.8, -7.7, 1.12), (.3, .3, .14), butter, None, (0, 0, .4))
    dish((-3.9, -7.9), 1.5, mint)
    r = random.Random(8)
    for i in range(9): a = r.uniform(0, 6.3); q = .95 * math.sqrt(r.random()); blob((-3.9 + q * math.cos(a), -7.9 + q * math.sin(a), .45), (.33, .33, .3), berry_b if i % 2 else berry_r, None)
    cup_((-.3, -9.0), .8, milk, rim)
    for px, py in ((-1.2, 6.2), (-6.0, 5.6), (6.2, 9.0), (.7, -6.4), (6.2, -5.4), (-6.1, -5.6), (1.0, -10.4)):
        k = r.random(); blob((px, py, .28), (.32, .32, .28), berry_b if k < .5 else berry_r, None)
        if k >= .5:
            for q in range(5): a = q * 1.256; blob((px + .12 * math.cos(a), py + .12 * math.sin(a), .55), (.14, .05, .03), leaf, None, (0, 0, a))
    top(None, 1., 64, 'waffle-table', False)

if 'board' in WHAT:
    wipe(); area((-6, 6, 9), (0, 0, 0), 3., '#ffeed8', 1500); area((8, -6, 8), (0, 0, 0), 4., '#ffb8a0', 380); world('#9a7a60', .5)
    iron(); glaze(); catcher(-.02); top((-490, -430, 490, 430), 1.25, 64, 'waffle-board')

if 'pieces' in WHAT:
    for kind in 'rb':
        for mood in ('calm', 'scared', 'happy'):
            wipe(); studio(); berry(kind, mood); catcher(0.); top((-120, -120, 120, 120), 1., 80, f'waffle-{kind}' + ('' if mood == 'calm' else '-' + mood))

if 'cream' in WHAT:
    # A great dollop of whipped cream, seen from straight above.
    wipe(); studio(1.1)
    # Piped round and round, each turn higher and tighter than the last.
    n = 420; pts = [((1.28 * (1 - t) ** .8 + .02) * math.cos(t * 23), (1.28 * (1 - t) ** .8 + .02) * math.sin(t * 23), .42 + 1.3 * t) for t in np.linspace(0, 1, n)]
    for i, (x, y, z) in enumerate(pts):
        t = i / n; k = .46 - .24 * t; blob((x, y, z), (k * (1 + .10 * math.sin(i * .9)),) * 2 + (k * .8,), whip, None)
    catcher(0.); top((-200, -200, 200, 200), 1.25, 80, 'waffle-cream')

if 'menu' in WHAT:
    wipe()
    area((-4., -5., 7.5), (0, 0, .5), 3.2, '#ffe6c4', 850); area((5., 4.5, 5.), (0, 0, .5), 2.5, '#ff9ac0', 420); area((-5.6, 3.6, 3.6), (0, 0, .6), 2.2, '#b98bff', 380); world('#6a4560', .5)
    COLS, ROWS = 4, 4; e = empty('w', (0, 0, 0)); iron(e); a = math.radians(-9); e.rotation_euler.z = a; e.scale = (1.18,) * 3
    def at(c, r_): x, y = (c - 1.5) * CELL * 1.18, (r_ - 1.5) * CELL * 1.18; return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), .2)
    for c, q, k, m in ((0, 0, 'r', 'happy'), (1, 1, 'r', 'happy'), (2, 2, 'r', 'happy'), (3, 3, 'r', 'happy'), (1, 0, 'b', 'calm'), (2, 0, 'b', 'scared'), (2, 1, 'b', 'calm'), (3, 0, 'r', 'calm'), (3, 1, 'b', 'scared'), (3, 2, 'b', 'calm')): berry(k, m, at(c, q), a, .84)
    catcher(-.05); aim((0, -.1, .1), math.radians(58), 22, 7.4); cam.dof.use_dof = False
    setup(.45 if quick else 1., 24 if quick else 96, True, (-500, -500, 500, 500)); render('menu-waffle')

if 'pack' in WHAT:
    H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, '..', 'public', 'art')
    im = lambda n, m='RGBA': Image.open(os.path.join(OUT, n + '.png')).convert(m)
    def save(i, n, q=86): i.save(f'{P}/{n}.webp', quality=q, method=6)
    c = im('waffle-table', 'RGB'); cw, ch = c.size; X, Y = np.meshgrid((np.arange(cw) + .5) / cw * 1350 - 675, (np.arange(ch) + .5) / ch * 2300 - 1150)
    shade = 1 - .5 * np.clip((np.hypot(X, Y * .72) - 480) / 480, 0, 1) ** 1.3
    a = np.dstack([np.asarray(c, float) * shade[..., None], 255 * np.clip((675 - np.abs(X)) / 110, 0, 1)])
    save(Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA'), 'waffle-table', 82)
    save(c.crop((0, (ch - cw) // 2, cw, (ch + cw) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'waffle-table-far')
    def soft(t):
        """Fades a shadow out before the edge of its picture, so no square shows."""
        a = np.asarray(t).astype(float); h, w_ = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w_]
        a[..., 3] = np.clip((a[..., 3] - 26) * 255 / 229, 0, 255)
        edge = np.clip(np.minimum(np.minimum(X, w_ - 1 - X), np.minimum(Y, h - 1 - Y)) / (w_ * .06), 0, 1); k = a[..., 3] / 255
        a[..., 3] *= edge + (1 - edge) * np.clip((k - .6) / .3, 0, 1)
        return Image.fromarray(a.round().astype('uint8'), 'RGBA')
    for n in ['waffle-board', 'waffle-cream', 'menu-waffle'] + [f'waffle-{k}{m}' for k in 'rb' for m in ('', '-scared', '-happy')]: save(soft(im(n)), n, 88)
    print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P)) if 'waffle' in f}, 'KB')
