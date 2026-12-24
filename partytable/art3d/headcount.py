"""Headcount: the food that waddles, the steamer they waddle in, its lid and the menu picture.
headcount.py [quick] [bits|table|lid|menu|pack ...]   100 game units are 1 here."""
import sys; args = sys.argv[1:]; quick = 'quick' in args; sys.argv[1:] = ['none']
from sushi import *
from PIL import Image, ImageFilter
WHAT = [a for a in args if a != 'quick'] or ['bits', 'table', 'lid', 'menu', 'pack']
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '..', 'public', 'art')
KINDS = ['dumpling', 'bun', 'riceball', 'siumai', 'mochi']

def wipe():
    for o in list(col.objects):
        if o is not C: bpy.data.objects.remove(o)
def world(c, k):
    n = w.node_tree.nodes['Background']; n.inputs[0].default_value = srgb(c); n.inputs[1].default_value = k
def catcher(z):
    o = obj('ground', [(-30, -30, z), (30, -30, z), (30, 30, z), (-30, 30, z)], [(0, 1, 2, 3)], Mat('g')); o.is_shadow_catcher = True
def studio(k=1.):
    area((-4., 3.5, 7.5), (0, 0, 0), 3., '#fff0dc', 620 * k); area((5., -3., 5.), (0, 0, 0), 2.5, '#ffc0b0', 240 * k)
    area((4.5, 4.5, 3.), (0, 0, 0), 2., '#c9d8ff', 260 * k); world('#7a5a48', .55)

# ---------- skins
def dough(name, color, shade, sss=.3, rough=.38, coat=.35, grain=18., bump=.12):
    m = Mat(name, color, rough=rough, coat=coat, coat_rough=.2, sss=sss, sss_r=(1, .7, .45)); co = m.xyz()[1]
    n = m.add('ShaderNodeTexNoise', i_Scale=2.2, i_Detail=3.); m.link(co, n.inputs['Vector'])
    m.color(m.mix(m.ramp(n.outputs[0], [(.35, '#000000'), (.75, '#ffffff')]), color, shade))
    g = m.add('ShaderNodeTexNoise', i_Scale=grain, i_Detail=2.); m.link(co, g.inputs['Vector']); m.bump(g.outputs[0], bump, .03)
    return m
gyoza = dough('gyoza', '#fff0cc', '#fbdc9c')
seared = dough('seared', '#f4bc60', '#e09a3a', sss=.15, coat=.7, rough=.28)
baom = dough('bao', '#fff6e8', '#f6e6d0', coat=.2, rough=.45)
grains = Mat('grains', '#fffdf6', rough=.45, coat=.15, sss=.3, sss_r=(1, .9, .7))
wrap = dough('wrap', '#ffd35a', '#f3b233', coat=.4)
meat = dough('meat', '#ffd9c0', '#f8bca0', grain=9., bump=.5)
roe = Mat('roe', '#ff6a14', rough=.08, coat=1., sss=.5, sss_r=(1, .35, .1))
pea = Mat('pea', '#62bf2c', rough=.25, coat=.8)
mochim = dough('mochim', '#ffb9cb', '#ff9fba', coat=.15, rough=.55, bump=.05, grain=40.)
flour = Mat('flour', '#fff1f4', rough=.9)
wrapped = Mat('nori2', '#14251f', rough=.5, coat=.2)
leafm = Mat('sleaf', '#3f9a36', rough=.4, coat=.4); stemm = Mat('sstem', '#8a5a2a', rough=.5)
cheek = Mat('cheek', '#ff7f9c', rough=.5); tongue = Mat('tongue2', '#e2455e', rough=.3, coat=.6)

def top(fn, x, y, hi=2.):
    """Where the top of a sculpted thing is above x, y, so a face can sit on it."""
    z = np.arange(hi, 0, -.005); d = fn(np.full_like(z, x), np.full_like(z, y), z); return float(z[np.argmax(d < 0)])
def face(e, fn, mood, y, gap=.29, s=1.):
    z = lambda x, yy, lift=.0: top(fn, x, yy) + lift
    for k in (-1, 1):
        x = k * gap * s
        if mood == 'happy':
            tube([(x + a * s, y + b * s, z(x + a * s, y + b * s, .03)) for a, b in ((-.12, -.03), (-.06, .06), (0, .08), (.06, .06), (.12, -.03))], .034 * s, ink, e)
        else:
            h = z(x, y, -.035)
            blob((x, y, h), (.105 * s, .13 * s, .085), ink, e)
            blob((x - .032 * s, y + .048 * s, h + .08), (.038 * s, .042 * s, .016), white, e); blob((x + .038 * s, y - .042 * s, h + .078), (.018 * s, .018 * s, .01), white, e)
        bx, by = k * (gap + .21) * s, y - .15 * s
        blob((bx, by, z(bx, by, -.025)), (.115 * s, .075 * s, .045), cheek, e)
    my = y - .19 * s
    if mood == 'happy':
        blob((0, my, z(0, my, -.03)), (.125 * s, .115 * s, .055), ink, e); blob((0, my - .045 * s, z(0, my - .045 * s, .012)), (.072 * s, .048 * s, .02), tongue, e)
    else:
        tube([(a * s, my + b * s, z(a * s, my + b * s, .022)) for a, b in ((-.09, .03), (-.04, -.035), (.04, -.035), (.09, .03))], .028 * s, ink, e)
def sculpt(fn, mat, e, lo=(-1.4, -1.3, -.1), hi=(1.4, 1.4, 1.5), step=.022): return solid('s', fn, lo, hi, mat, step, e, 3)

# ---------- the five, about 2 across, seen from above, faces up the screen
def dumpling(e, mood):
    """A half moon of pale gold with a ridge of pinches round its back."""
    def body(x, y, z):
        q = y - .16 * (1 - x * x) + .10      # Bends it into a crescent.
        return sup(x, q * (1 + .25 * (q > 0)), z - .34, (0, 0, 0), (1.08, .72, .56), 2.3)
    sculpt(body, gyoza, e)
    for i in range(9):
        a = math.radians(14 + i * 19)
        x, y = 1.00 * math.cos(a), .10 + .60 * math.sin(a)
        blob((x, y, .42), (.20, .15, .30), gyoza, e, (0, 0, a - math.pi / 2 + .45))
        blob((x * 1.09, y + .10 * math.sin(a), .56), (.12, .09, .18), seared, e, (0, 0, a - math.pi / 2 + .45))
    face(e, body, mood, -.10)

def bun(e, mood):
    """White and round, its pleats drawn up into a twist at the back."""
    cy = .36
    def body(x, y, z):
        a = np.arctan2(y - cy, x); r = np.hypot(x, y - cy)
        groove = .055 * (1 - np.abs(np.sin(a * 4.5 + r * 2.2))) ** 3 * np.clip(1.15 - r, 0, 1)
        return sup(x, y, z - .30, (0, 0, 0), (.98, .93, .78), 2.25) + groove * 1.6
    sculpt(body, baom, e)
    z = top(body, 0, cy)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        blob((.10 * math.cos(a), cy + .10 * math.sin(a), z + .02), (.13, .07, .09), baom, e, (0, 0, a + .8))
    blob((0, cy, z + .06), (.075, .075, .05), Mat('dot', '#f0466a', rough=.4, coat=.5), e)
    face(e, body, mood, -.20)

def riceball(e, mood):
    """A soft triangle of rice in a little nori apron."""
    def body(x, y, z):
        d = np.maximum(np.maximum(-(y + .44), .866 * x + .5 * y - .46), -.866 * x + .5 * y - .46) - .30
        zz = np.abs(z - .34) - .24
        out = np.sqrt(np.maximum(d + .22, 0) ** 2 + np.maximum(zz + .22, 0) ** 2) - .22 + np.minimum(np.maximum(d, zz) + .22, 0)
        return out - .03 * np.clip(.7 - np.hypot(x, y), 0, 1)
    sculpt(body, grains, e)
    r = random.Random(5); n = 0
    while n < 210:
        x, y = r.uniform(-.95, .95), r.uniform(-.75, 1.05)
        if body(np.array(x), np.array(y), np.array(.45)) > -.06 or (abs(x) < .55 and -.34 < y < .28): continue
        n += 1; blob((x, y, top(body, x, y) - .012), (.075, .045, .036), grains, e, (0, 0, r.uniform(0, 3.1)))
    sculpt(lambda x, y, z: np.maximum(np.maximum(body(x, y, z) - .045, np.abs(x) - .34), np.maximum(y + .38, -(body(x, y, z) + .05))), wrapped, e)
    face(e, body, mood, .05, .25, .95)

def siumai(e, mood):
    """A yellow frilled cup, full, with orange roe heaped at the back."""
    def cup(t, z, r): return (r * (1 + .075 * math.sin(t * 11)) * math.cos(t), r * (1 + .075 * math.sin(t * 11)) * math.sin(t), z + (.07 * math.sin(t * 11 + 1.3) if z > .5 else 0))
    rings = [(0.0, .60), (.10, .86), (.40, .96), (.62, .93), (.74, 1.04), (.76, .97), (.66, .80), (.45, .70)]
    n = 132; v = [cup(t, z, r) for z, r in rings for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    obj('cup', v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rings) - 1) for i in range(n)], wrap).parent = e
    body = lambda x, y, z: sup(x, y, z - .45, (0, 0, 0), (.80, .80, .46), 2.2)
    sculpt(body, meat, e)
    r = random.Random(8)
    for i in range(80):
        a, q = r.uniform(0, 6.3), math.sqrt(r.random()); x, y = .46 * q * math.cos(a), .36 + .29 * q * math.sin(a)
        blob((x, y, top(body, x, y) + .02 + .07 * (1 - q)), (.082,) * 3, roe, e)
    blob((0, .40, top(body, 0, .40) + .19), (.15, .15, .13), pea, e)
    face(e, body, mood, -.18, .27, .95)

def mochi(e, mood):
    """Smooth, pink and powdery, wearing one leaf."""
    body = lambda x, y, z: sup(x, y, z - .22, (0, 0, 0), (1.02, .90, .68), 2.35)
    sculpt(body, mochim, e)
    r = random.Random(2)
    for i in range(120):
        a, q = r.uniform(0, 6.3), r.uniform(.66, .93); x, y = 1.02 * q * math.cos(a), .90 * q * math.sin(a); s = r.uniform(.008, .018)
        blob((x, y, top(body, x, y)), (s, s, s * .6), flour, e)
    for turn, long in ((.55, .72), (2.45, .50)):
        v = []; f = []
        for i, t in enumerate(np.linspace(0, 1, 20)):
            wd = .24 * math.sin(math.pi * min(1, t * .94 + .03)) ** .8
            for k in (-1, 0, 1):
                a, b = t * long, k * wd; x, y = a * math.cos(turn) - b * math.sin(turn), .40 + a * math.sin(turn) + b * math.cos(turn)
                v.append((x, y, top(body, x * .92, y * .92) + .05 + .05 * abs(k)))
        for i in range(19):
            for k in (0, 1): q = i * 3 + k; f.append((q, q + 3, q + 4, q + 1))
        o = obj('leaf', v, f, leafm); o.parent = e; m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .025
    blob((0, .40, top(body, 0, .40) + .06), (.085, .085, .075), stemm, e)
    face(e, body, mood, -.14)

MAKE = dict(dumpling=dumpling, bun=bun, riceball=riceball, siumai=siumai, mochi=mochi)

def square(px, spp):
    setup(1., spp, True); S.render.resolution_x = S.render.resolution_y = px; S.view_settings.exposure = 0

if 'bits' in WHAT:
    only = [k for k in KINDS if k in args] or KINDS
    for kind in [a for a in KINDS]:
        for mood in ('calm', 'happy'):
            if quick and mood == 'happy' and kind != 'dumpling': continue
            wipe(); studio(); catcher(-.12); e = empty(kind, (0, 0, 0)); MAKE[kind](e, mood)
            aim((0, 0, .3), math.radians(68), 30, 2.7 / 1.35); cam.dof.use_dof = False
            square(200 if quick else 340, 24 if quick else 64); render(f'headcount-{kind}-{mood}')

# ---------- bamboo
def bamboo(name, a, b, scale=(1.4, 14.), rough=.42):
    m = Mat(name, a, rough=rough, coat=.3, coat_rough=.25); co = m.xyz()[1]
    mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (*scale, 8.); m.link(co, mp.inputs[0])
    n = m.add('ShaderNodeTexNoise', i_Scale=1., i_Detail=3.); m.link(mp.outputs[0], n.inputs['Vector'])
    m.color(m.ramp(n.outputs[0], [(.32, a), (.68, b)])); return m
def ring(prof, mat, parent=None, n=180):
    v, f = lathe(prof, n); o = obj('ring', v, f, mat); o.parent = parent; return o
def basket(e, R=4.6, h=.62):
    """The wall of a steamer: two bent hoops and their stitches."""
    hoop = bamboo('hoop', '#d99a4a', '#f2c478', (1.1, 1.1)); inner = bamboo('inner', '#b97a34', '#dca458', (1.1, 1.1))
    tie = Mat('tie', '#8a5a22', rough=.55, coat=.2)
    ring([(R - .34, .0), (R - .34, h * .80), (R - .29, h * .86), (R - .22, h * .80), (R - .22, .0)], inner, e)
    ring([(R - .22, .0), (R - .22, h), (R - .17, h + .09), (R - .05, h + .09), (R, h), (R, .0)], hoop, e)
    for k, z in enumerate((h + .09,)): ring([(R - .115, z - .02), (R - .11, z + .012), (R - .105, z - .02)], tie, e)
    for i in range(12):
        a = i / 12 * 2 * math.pi + .13
        for d in (-.024, .024):
            tube([((R - .34) * math.cos(a + d), (R - .34) * math.sin(a + d), h * .6), ((R - .2) * math.cos(a + d), (R - .2) * math.sin(a + d), h + .13), ((R + .03) * math.cos(a + d), (R + .03) * math.sin(a + d), h * .8)], .035, tie, e)

if 'table' in WHAT:
    wipe(); R = random.Random(11)
    area((-7, 9, 13), (0, 0, 0), 5., '#ffe6c4', 2700); area((9, -7, 8), (0, 0, 0), 4., '#ff9a86', 750); area((8, 10, 7), (0, 0, 0), 4., '#9fd8ff', 500)
    world('#ffdcb8', .42)
    # Dark polished boards, so the steamer stands off them.
    for i in range(-8, 9):
        m = bamboo(f'board{i}', R.choice(('#4a1f14', '#56261a', '#411a11')), R.choice(('#7a3a22', '#6d321f')), (7., .5), .32)
        o = solid('plank', lambda x, y, z: sup(x, y, z, (0, 0, 0), (.70, 13., .2), 14.), (-.76, -13.1, -.25), (.76, 13.1, .25), m, .045, None, 1); o.location = (i * 1.41, 0, -.45)
    # The banana leaf that lines it.
    leaf_ = Mat('banana', '#2c7a39', rough=.45, coat=.35, coat_rough=.3); (x, y, _), co = leaf_.xyz()
    vein = leaf_.math('SINE', leaf_.math('MULTIPLY', leaf_.math('ADD', y, leaf_.math('MULTIPLY', leaf_.math('ABSOLUTE', x), -.55)), 11.))
    nz = leaf_.add('ShaderNodeTexNoise', i_Scale=.6, i_Detail=4.); leaf_.link(co, nz.inputs['Vector'])
    base = leaf_.ramp(nz.outputs[0], [(.3, '#1d5c30'), (.7, '#348a3e')])
    base = leaf_.mix(leaf_.math('MULTIPLY', leaf_.ramp(vein, [(.6, '#000000'), (1., '#ffffff')]), .35), base, '#5cab4a')
    leaf_.color(leaf_.mix(leaf_.ramp(leaf_.math('ABSOLUTE', x), [(.05, '#ffffff'), (.13, '#000000')]), base, '#8cc95a'))
    leaf_.bump(vein, .3, .05)
    ring([(1e-3, .02), (2.0, .02), (3.6, .03), (4.35, .07)], leaf_)
    basket(None)
    # Around it: tea above, sauce and chopsticks below.
    china = Mat('china', '#f4f7fb', rough=.08, coat=1.); blue = Mat('blue', '#2a63c9', rough=.1, coat=1.); tea = Mat('tea', '#b88a1e', rough=.04, coat=1.); soy = Mat('soy', '#2e0f06', rough=.03, coat=1.)
    red = Mat('lacq', '#d3202c', rough=.15, coat=1.); gold = Mat('gold', '#ffc44d', rough=.25, metal=.8); chili = Mat('chili2', '#e02414', rough=.25, coat=.8); scal = Mat('scal', '#7ac943', rough=.35, coat=.4)
    def place(at, turn=0.):
        e = empty('p', at); e.rotation_euler.z = turn; return e
    pot = place((-1.9, 7.3, -.2), -.35)
    blob((0, 0, .75), (1.3, 1.3, .9), china, pot); ring([(1.29, .66), (1.33, .76), (1.29, .86)], blue, pot)
    ring([(.62, 1.55), (.66, 1.68), (.4, 1.78), (1e-3, 1.80)], blue, pot); blob((0, 0, 1.92), (.2, .2, .17), china, pot)
    tube([(1.1, 0, .6), (1.9, 0, .85), (2.2, 0, 1.45)], .17, china, pot); tube([(-1.1, 0, 1.25), (-2.0, 0, 1.2), (-1.95, 0, .45), (-1.1, 0, .4)], .13, blue, pot)
    for px, py in ((1.75, 6.55), (3.5, 7.9)):
        cup = place((px, py, -.25)); ring([(.45, .0), (.72, .75), (.78, .80), (.72, .83), (.66, .74), (.5, .2)], china, cup); ring([(.64, .66), (1e-3, .66)], tea, cup); ring([(.70, .55), (.735, .63), (.745, .72)], blue, cup)
    dish = place((-2.3, -6.6, -.22)); ring([(1e-3, .04), (.85, .05), (1.05, .36), (1.16, .40), (1.20, .32), (.95, .0)], china, dish); ring([(.93, .19), (1e-3, .19)], soy, dish); ring([(1.07, .385), (1.11, .41), (1.15, .40)], blue, dish)
    for k in range(3): blob((-2.3 + R.uniform(-.5, .5), -6.6 + R.uniform(-.5, .5), .0), (.13, .08, .03), chili, None, (0, 0, R.uniform(0, 3)))
    sticks = place((1.5, -6.9, -.2), .28)
    for k in (-1, 1):
        tube([(-2.3, k * .2, .12), (2.3, k * .11, .12)], .085, red, sticks); tube([(-2.3, k * .2, .12), (-1.75, k * .189, .12)], .095, gold, sticks)
    blob((1.6, 0, .02), (.28, .55, .14), china, sticks)
    def scallion(px, py): ring_ = [(px + .16 * math.cos(a), py + .16 * math.sin(a), -.19) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]; tube(ring_, .06, scal, None, True)
    for px, py in ((-4.4, 5.3), (-3.9, 5.6), (4.3, -5.2), (4.7, -5.6), (.2, -8.4), (.7, 9.0), (-4.5, -4.9)): scallion(px, py)
    aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
    setup(.4 if quick else 1.15, 24 if quick else 56); S.view_settings.exposure = 0; render('headcount-table')

if 'lid' in WHAT:
    wipe(); studio(1.15); world('#ffdcb8', .4); catcher(-.1)
    R = random.Random(4); W = .42; RAD = 4.3
    dome = lambda x, y: .55 + .75 * max(0., 1 - (x * x + y * y) / RAD ** 2)
    mats = [bamboo('w0', '#e3a957', '#f7cf86', (.7, 16.)), bamboo('w1', '#cf9243', '#ecbb6e', (16., .7))]
    n = int(RAD / W) + 1
    for axis in (0, 1):
        for i in range(-n, n + 1):
            c = i * W
            if abs(c) - W * .45 > RAD - .05: continue
            v = []; f = []; N = 220
            for k in range(N + 1):
                q = k / N
                for j, side in enumerate((-.47, -.2, .2, .47)):
                    off = c + side * W; half = math.sqrt(max(RAD ** 2 - off ** 2, 1e-4)); a = -half + 2 * half * q
                    x, y = (a, off) if axis == 0 else (off, a)
                    over = math.cos(math.pi * (a / W)) * (1 if (i + axis) % 2 == 0 else -1)      # Over one, under the next.
                    v.append((x, y, dome(x, y) + .055 * over * (1 if axis == 0 else 1) - (.03 if j in (0, 3) else 0)))
            for k in range(N):
                for j in range(3): q = k * 4 + j; f.append((q, q + 4, q + 5, q + 1) if axis == 0 else (q, q + 1, q + 5, q + 4))
            o = obj('strip', v, f, mats[axis]); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .04
    ring([(1e-3, .42), (4.3, .42)], Mat('under', '#6a3f16', rough=.7))
    hoop = bamboo('lhoop', '#d08f3e', '#f0c072', (1.1, 1.1)); tie = Mat('ltie', '#8a5a22', rough=.55, coat=.2)
    ring([(4.18, .3), (4.18, .82), (4.25, .92), (4.55, .92), (4.66, .80), (4.66, .1)], hoop)
    ring([(4.36, .90), (4.375, .945), (4.39, .90)], tie)
    for i in range(12):
        a = i / 12 * 2 * math.pi + .13
        for d in (-.022, .022): tube([(4.12 * math.cos(a + d), 4.12 * math.sin(a + d), .7), (4.4 * math.cos(a + d), 4.4 * math.sin(a + d), 1.02), (4.68 * math.cos(a + d), 4.68 * math.sin(a + d), .6)], .038, tie, None)
    # The handle: a loop tied across the middle.
    for d in (-.13, .13): tube([(-1.25, d, 1.25), (-.9, d, 1.75), (0, d, 1.95), (.9, d, 1.75), (1.25, d, 1.25)], .16, bamboo('grip', '#a8662a', '#d3964c', (1.1, 1.1)), None)
    for sx in (-1, 1):
        for k in (-.07, .07): tube([(sx * 1.14 + k, -.30, 1.28), (sx * 1.14 + k, 0, 1.52), (sx * 1.14 + k, .30, 1.28)], .042, tie, None)
    aim((0, 0, 0), math.radians(89.9), 40, 9.6 / 1.35); cam.dof.use_dof = False
    square(450 if quick else 1000, 24 if quick else 56); render('headcount-lid')

if 'menu' in WHAT:
    wipe(); studio(1.7); catcher(-.02)
    base = empty('basket', (0, 0, 0))
    leaf_ = Mat('mleaf', '#2c7a39', rough=.45, coat=.35)
    ring([(1e-3, .05), (2.2, .06), (2.45, .1)], leaf_, base); basket(base, 2.75, .72)
    def put(kind, mood, at, s, turn=0., lean=0.):
        e = empty(kind, at); MAKE[kind](e, mood); e.scale = (s,) * 3; e.rotation_euler = (lean, 0, turn)
    put('bun', 'calm', (-.95, .90, .35), .95, .12, .25)
    put('mochi', 'calm', (1.15, 1.0, .35), .88, -.15, .25)
    put('riceball', 'calm', (.95, -1.05, .3), .84, -.1, .4)
    put('dumpling', 'happy', (-.75, -.80, .45), 1.0, .1, .5)
    aim((0, .0, .5), math.radians(52), 24, 6.1 / 1.35); cam.dof.use_dof = False
    square(450 if quick else 1000, 24 if quick else 80); S.view_settings.exposure = .1; render('menu-headcount')

if 'pack' in WHAT:
    im = lambda n, m='RGBA': Image.open(os.path.join(OUT, n + '.png')).convert(m)
    def save(i, n, q): i.save(os.path.join(ART, n + '.webp'), quality=q, method=6)
    def soft(t):
        """Fades the shadow out before the edge of the picture."""
        a = np.asarray(t).astype(float); h, wd = a.shape[:2]; Y, X = np.mgrid[0:h, 0:wd]
        far = np.hypot((X - wd / 2) / (wd / 2), (Y - h / 2) / (h / 2)); f = np.clip((1.04 - far) / .2, 0, 1)
        k = a[..., 3] / 255; a[..., 3] *= f + (1 - f) * np.clip((k - .6) / .3, 0, 1)
        return Image.fromarray(a.round().astype('uint8'), 'RGBA')
    for k in KINDS:
        for m in ('calm', 'happy'): save(soft(im(f'headcount-{k}-{m}')).resize((260, 260), Image.LANCZOS), f'headcount-{k}-{m}', 84)
    save(soft(im('headcount-lid')), 'headcount-lid', 74)
    save(soft(im('menu-headcount')), 'menu-headcount', 84)
    # The table, darker towards the ends and see-through at the sides, and its blurred copy for wide windows.
    c = im('headcount-table', 'RGB'); W_, H_ = c.size; UW, UH = 1350, 2300
    x = (np.arange(W_) + .5) / W_ * UW - UW / 2; y = (np.arange(H_) + .5) / H_ * UH - UH / 2
    X, Y = np.meshgrid(x, y); v = 1 - .55 * np.clip((np.hypot(X, Y * .72) - 480) / 480, 0, 1) ** 1.3
    a = np.asarray(c, float) * v[..., None]
    save(Image.fromarray(np.dstack([a, 255 * np.clip((UW / 2 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8'), 'RGBA'), 'headcount-table', 74)
    save(c.crop((0, (H_ - W_) // 2, W_, (H_ + W_) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .5)), 'headcount-table-far', 86)
    print({f: os.path.getsize(os.path.join(ART, f)) // 1024 for f in sorted(os.listdir(ART)) if 'headcount' in f}, 'KB')
