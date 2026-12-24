"""Pick a Door: the magic kitchen wall, eight doors, what is behind them, the leftovers monster and the menu picture.
doors.py [quick] [bg|nook|doors|duds|feast|monster|menu|pack ...]   100 game units are 1 here, everything seen from the front."""
import sys; args = sys.argv[1:]; quick = 'quick' in args; sys.argv[1:] = ['none']
from sushi import *
from PIL import Image, ImageFilter
WHAT = [a for a in args if a != 'quick'] or ['bg', 'nook', 'doors', 'duds', 'feast', 'monster', 'menu', 'pack']
HERE = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.join(HERE, '..', 'public', 'art')
DUDS = ['sock', 'raccoon', 'broccoli', 'dishes', 'toast', 'fishbone']
R = random.Random(11)

def wipe():
    for o in list(col.objects):
        if o is not C: bpy.data.objects.remove(o)
def world(c, k):
    n = w.node_tree.nodes['Background']; n.inputs[0].default_value = srgb(c); n.inputs[1].default_value = k
def studio(k=1.):
    area((-5., 4., 8.), (0, 0, 0), 4., '#fff0dc', 800 * k); area((6., -3., 6.), (0, 0, 0), 3., '#ffb8c8', 300 * k)
    area((4., 6., 4.), (0, 0, 0), 2.5, '#b9c8ff', 260 * k); world('#806070', .55)

drop_ = Mat('dropd', '#8fd8ff', rough=.05, coat=1.)
M = {}
def mat(color, rough=.34, coat=.5, sss=0., **kw):
    k = (color, rough, coat, sss, tuple(sorted(kw.items())))
    if k not in M: M[k] = Mat('m', color, rough=rough, coat=coat, coat_rough=.15, sss=sss, sss_r=(1, .6, .4), **kw)
    return M[k]
def rbox(c, half, r, m, parent=None, turn=0., seg=5):
    """A box with rounded edges."""
    hx, hy, hz = half
    v = [(x * hx, y * hy, z * hz) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    o = obj('r', v, f, m, smooth=True); o.location = c; o.rotation_euler.z = turn; o.parent = parent
    b = o.modifiers.new('b', 'BEVEL'); b.width = min(r, min(half) * .98); b.segments = seg; b.harden_normals = False
    return o
def ball(c, size, m, parent=None, rot=(0, 0, 0)): return blob(c, (size,) * 3 if isinstance(size, float) else size, m, parent, rot)
def disc(c, r, h, m, parent=None):
    """A flat round thing facing the front."""
    e = min(h * .7, r * .5); v, f = lathe([(1e-3, 0), (r - e, 0), (r, e * .5), (r, h - e * .5), (r - e, h), (1e-3, h)], 56)
    o = obj('d', v, f, m); o.location = c; o.parent = parent; return o
def line(pts, r, m, parent=None): return tube(pts, r, m, parent)
def arc(x, y, z, r, a0, a1, thick, m, parent=None, sq=1., n=9):
    return line([(x + r * math.cos(a), y + r * sq * math.sin(a), z) for a in np.linspace(math.radians(a0), math.radians(a1), n)], thick, m, parent)

def eyes(x, y, z, gap, s, parent=None, mood='open'):
    for k in (-1, 1):
        ex = x + k * gap
        if mood == 'open':
            ball((ex, y, z), (.125 * s, .15 * s, .08 * s), ink, parent)
            ball((ex - .04 * s, y + .055 * s, z + .075 * s), .043 * s, white, parent); ball((ex + .045 * s, y - .05 * s, z + .07 * s), .02 * s, white, parent)
        elif mood == 'happy': arc(ex, y - .07 * s, z + .03, .14 * s, 25, 155, .034 * s, ink, parent)
        else: arc(ex, y + .05 * s, z + .03, .14 * s, 205, 335, .034 * s, ink, parent)
def cheeks(x, y, z, gap, s, parent=None):
    for k in (-1, 1): ball((x + k * gap, y, z), (.14 * s, .09 * s, .03), blush, parent)
def face(x, y, z, s=1., parent=None, mood='open', mouth_='smile', gap=.34):
    eyes(x, y, z, gap * s, s, parent, mood); cheeks(x, y - .2 * s, z - .01, (gap + .22) * s, s, parent)
    my = y - .22 * s
    if mouth_ == 'smile': arc(x, my + .07 * s, z + .03, .14 * s, 215, 325, .033 * s, ink, parent)
    elif mouth_ == 'open': ball((x, my - .02, z), (.13 * s, .14 * s, .05), ink, parent); ball((x, my - .085 * s, z + .04), (.08 * s, .055 * s, .025), mouthm, parent)
    elif mouth_ == 'o': ball((x, my - .02, z), (.085 * s, .10 * s, .05), ink, parent)
    elif mouth_ == 'sad': arc(x, my - .11 * s, z + .03, .14 * s, 45, 135, .033 * s, ink, parent)
    else: line([(x + a * s, my + b * s, z + .03) for a, b in ((-.18, .02), (-.09, -.05), (0, .02), (.09, -.05), (.18, .02))], .03 * s, ink, parent)

def snap(name, l, t, r, b, scale, spp=64):
    """Renders the part of the wall from l,t to r,b in game units."""
    aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
    setup(scale * (.6 if quick else 1.), 16 if quick else spp, True, (l, t, r, b)); S.view_settings.exposure = 0; render(name)
def fresh(k=1.):
    wipe(); studio(k)

# ---------- eight doors, all the same size: 2.92 by 3.92, handle on the right, hinge on the left
HX, HY, T = 1.46, 1.96, .17
chrome = mat('#dfe4ea', .15, 1., metal=1.)
brass = mat('#ffc24a', .2, .8, metal=.85)
def slab(color, r=.2, **kw): rbox((0, 0, T), (HX, HY, T), r, mat(color, **kw))
def knob(m, x=1.08, y=-.45, r=.2):
    disc((x, y, .3), r * 1.25, .1, brass); ball((x, y, .45), r, m)
def handle(m, x=1.1, y=-.4, h=.55):
    line([(x, y - h, .34), (x, y - h, .62), (x, y + h, .62), (x, y + h, .34)], .09, m)

def fridge():
    slab('#8fe3cf', .34, rough=.18, coat=1.)
    rbox((0, 1.04, .33), (HX - .06, .04, .05), .03, mat('#4fa796'))
    handle(chrome, 1.12, -.35, .7); handle(chrome, 1.12, 1.45, .22)
    face(-.12, .42, .36, 1.25)
    # Magnets: a strawberry, a lemon slice and a child's note.
    ball((-.8, -.75, .36), (.24, .27, .12), mat('#f0334a', .25, .8))
    for a in (-35, 0, 35): ball((-.8 + .14 * math.sin(math.radians(a)), -.47, .42), (.06, .13, .05), leaf, None, (0, 0, math.radians(-a)))
    disc((.3, -1.3, .34), .3, .07, mat('#ffe04a', .3, .6))
    for a in range(0, 360, 45): line([(.3, -1.3, .42), (.3 + .22 * math.cos(math.radians(a)), -1.3 + .22 * math.sin(math.radians(a)), .42)], .022, mat('#fff6c0'))
    rbox((-.55, 1.5, .35), (.5, .3, .02), .02, mat('#fff8e8', .6, 0.), turn=.08)
    disc((-.55, 1.76, .37), .1, .06, mat('#7a5cff', .2, .8))
    for i in range(3): line([(-.9, 1.55 - i * .15, .38), (-.25 - .12 * (i == 2), 1.6 - i * .15, .38)], .018, mat('#6a5a70'))

def oven():
    slab('#e8423f', .24, rough=.18, coat=1.)
    rbox((0, 1.42, .33), (HX - .14, .4, .08), .08, mat('#f6e7d4', .3, .6))
    for x in (-.85, 0, .85):
        disc((x, 1.42, .38), .24, .16, mat('#3a2b30', .3, .6)); line([(x, 1.42, .57), (x + .1, 1.57, .57)], .04, white)
    rail_y = .82; line([(-1.0, rail_y, .34), (-1.0, rail_y, .62), (1.0, rail_y, .62), (1.0, rail_y, .34)], .1, chrome)
    rbox((0, -.62, .32), (1.16, 1.06, .07), .26, mat('#f6e7d4', .3, .6))
    rbox((0, -.62, .37), (1.0, .9, .06), .2, mat('#5a2430', .04, 1.))
    face(0, -.42, .46, 1.3)
    line([(-.78, -.25, .45), (-.5, .08, .45)], .045, mat('#ffd8d0', .1, 1.))
    handle(chrome, 1.3, -.2, .3)

def gingerbread():
    icing = mat('#fffaf2', .45, .2, .3)
    slab('#b86a2c', .36, rough=.6, coat=.15)
    pts = [(x, y) for x, y in ((-1.2, -1.7), (1.2, -1.7))]
    def wavy(p0, p1, n):
        d = np.subtract(p1, p0); u = np.array((-d[1], d[0])) / np.hypot(*d)
        return [(*(np.array(p0) + d * k / n + u * .07 * math.sin(k * math.pi / 2)), .36) for k in range(n + 1)]
    for p0, p1 in (((-1.22, -1.72), (1.22, -1.72)), ((1.22, -1.72), (1.22, 1.72)), ((1.22, 1.72), (-1.22, 1.72)), ((-1.22, 1.72), (-1.22, -1.72))): line(wavy(p0, p1, 40), .055, icing)
    for x, y, c in ((0, 1.28, '#ff5a86'), (-.62, 1.2, '#5ad06a'), (.62, 1.2, '#ffc93d')):
        ball((x, y, .34), (.2, .2, .17), mat(c, .25, .7, .3))
    face(-.08, .46, .37, 1.3, mouth_='open')
    for y, c in ((-.55, '#4cc6ff'), (-1.15, '#ff5a86')):
        disc((0, y, .3), .2, .14, mat(c, .2, .9, .3)); line([(-.1, y + .07, .46), (.06, y + .12, .46)], .03, white)
    # A peppermint for a handle.
    disc((1.0, -.35, .34), .27, .14, mat('#fff6ee', .2, 1.))
    for a in range(0, 360, 60):
        line([(1.0 + r * math.cos(math.radians(a + r * 160)), -.35 + r * math.sin(math.radians(a + r * 160)), .49) for r in (.04, .12, .2)], .045, mat('#e0202a', .2, 1.))

def waffle():
    gold, deep = mat('#f4b347', .38, .4, .25), mat('#c97c1f', .4, .3, .2)
    rbox((0, 0, T - .04), (HX, HY, T - .04), .3, deep)
    for i in range(4):
        for j in range(5):
            x, y = -1.035 + i * .69, -1.54 + j * .77
            rbox((x, y, .31), (.295, .335, .07), .06, mat('#e39a30', .34, .5, .2))
    for x in (-1.38, -.69, 0, .69, 1.38): rbox((x, 0, .34), (.075, HY - .03, .1), .07, gold)
    for y in (-1.92, -1.155, -.385, .385, 1.155, 1.92): rbox((0, y, .34), (HX - .03, .075, .1), .07, gold)
    syrup = mat('#a04a08', .05, 1., .4)
    rbox((-.2, 1.72, .44), (1.1, .2, .09), .09, syrup)
    for x, l, r in ((-1.05, .55, .13), (-.5, .25, .1), (.25, .8, .15), (.75, .35, .11)):
        line([(x, 1.65, .46), (x, 1.65 - l, .46)], r * .75, syrup); ball((x, 1.65 - l, .47), (r, r * 1.2, r * .7), syrup)
    rbox((0, .28, .5), (.9, .55, .1), .1, mat('#ffe97a', .3, .5, .3))
    face(0, .42, .62, 1.05)
    rbox((1.02, -.75, .55), (.2, .3, .14), .1, mat('#fff0a0', .3, .6, .3), turn=.2)

def cupboard():
    blue, pale = mat('#3f86e0', .28, .6), mat('#6fb2ff', .28, .6)
    slab('#3f86e0', .16, rough=.28, coat=.6)
    for y, h in ((.82, .92), (-1.02, .74)):
        rbox((0, y, .34), (1.16, h, .06), .06, mat('#2c62b0', .3, .5)); rbox((0, y, .39), (1.0, h - .16, .08), .08, pale)
    face(-.04, .92, .48, 1.3)
    knob(mat('#fff0d0', .15, 1.), 1.14, -.1, .19)
    # A painted teapot on the lower panel.
    cream = mat('#fff4dc', .2, .8)
    ball((0, -1.14, .48), (.46, .36, .1), cream); ball((0, -.76, .5), (.22, .08, .08), cream); ball((0, -.65, .5), .09, mat('#ff6f8b'))
    line([(.4, -1.2, .5), (.62, -1.05, .5), (.7, -.86, .5)], .06, cream); arc(-.45, -1.12, .5, .2, 80, 280, .055, cream)
    for x in (-.2, 0, .2): ball((x, -1.16 + .1 * (x == 0), .58), .055, mat('#ff6f8b'))

def chocolate():
    slab('#5a2a14', .2, rough=.2, coat=.9)
    piece = mat('#7a3d1e', .18, 1., .15)
    for i in range(2):
        for j in range(3):
            x, y = -.66 + i * 1.32, 1.3 - j * .98
            rbox((x, y, .34), (.6, .44, .09), .09, piece); rbox((x, y, .41), (.42, .27, .07), .07, piece)
    foil = mat('#f4f6fc', .28, .8, metal=.25)
    edge = [(-HX - .02, -1.98), (HX + .02, -1.98), (HX + .02, -1.15)] + [(HX - k * 2 * HX / 12, -1.15 + (.2 if k % 2 else -.02)) for k in range(13)]
    obj('foil', [(x, y, .52) for x, y in edge], [tuple(range(len(edge)))], foil, smooth=False)
    rbox((0, -1.6, .54), (HX + .03, .36, .05), .04, mat('#c8246a', .25, .8))
    for x in (-.8, 0, .8): ball((x, -1.6, .6), (.13, .13, .03), mat('#ffd23f'))
    rbox((0, .4, .52), (.86, .52, .04), .04, mat('#8a4a26', .2, 1.))
    face(0, .56, .6, 1.2)
    knob(mat('#ffd23f', .15, 1., metal=.6), 1.12, -.55, .18)

def jar():
    pink = mat('#ff86b4', .14, 1.)
    slab('#ff86b4', .55, rough=.14, coat=1.)
    rbox((0, 1.62, .34), (1.3, .26, .1), .1, mat('#e0364f', .2, .9))
    for x in np.linspace(-1.1, 1.1, 9): line([(x, 1.45, .46), (x, 1.79, .46)], .035, mat('#b81f3c'))
    rbox((0, -.45, .33), (1.12, 1.5, .06), .5, mat('#ffd3e4', .1, 1.))
    dough, chip = mat('#e3a352', .6, .1, .2), mat('#4a2410', .3, .5)
    for x, y, s in ((-.55, -1.35, .5), (.5, -1.42, .47), (.0, -.82, .43)):
        disc((x, y, .36), s, .16 + (y > -1) * .05, dough)
        for i in range(6): a = R.uniform(0, 6.3); q = s * math.sqrt(R.random()) * .75; ball((x + q * math.cos(a), y + q * math.sin(a), .53 + (y > -1) * .05), (.08, .07, .05), chip)
    face(0, .55, .42, 1.3, mouth_='open')
    line([(-.95, .95, .42), (-.98, .2, .42)], .05, white)
    knob(mat('#e0364f', .15, 1.), 1.14, -.3, .19)

def melon():
    slab('#2f9e44', .42, rough=.24, coat=.9)
    for x in (-1.28, 1.28): line([(x + .09 * math.sin(y * 4), y, .32) for y in np.linspace(-1.7, 1.7, 18)], .075, mat('#17652a', .25, .8))
    rbox((0, 0, .33), (1.05, 1.68, .06), .46, mat('#d9f7b0', .3, .5))
    rbox((0, 0, .38), (.93, 1.55, .08), .42, mat('#ff5468', .25, .6, .35))
    for x, y in ((-.55, -.55), (.05, -.8), (.55, -.5), (-.35, -1.15), (.35, -1.2), (-.5, 1.15), (.1, 1.28), (.55, 1.05)):
        ball((x, y, .46), (.065, .11, .035), ink, None, (0, 0, x * .5))
    face(0, .45, .48, 1.3)
    knob(mat('#ffd23f', .15, 1.), 1.14, -.2, .19)

DOORS = [fridge, oven, gingerbread, waffle, cupboard, chocolate, jar, melon]

# ---------- the doorway: a chunky frame round a warm dark hole
def nook():
    stone = mat('#ffe2b8', .4, .35, .2)
    (x, y, z), co = (back := Mat('hole', '#3a1a26', rough=.8)).xyz()
    back.color(back.ramp(back.math('MULTIPLY_ADD', y, .25, .5), [(0, '#7a3c3a'), (.45, '#3c1a30'), (1, '#1d0c1e')]))
    obj('back', [(-1.6, -2.1, -.45), (1.6, -2.1, -.45), (1.6, 2.1, -.45), (-1.6, 2.1, -.45)], [(0, 1, 2, 3)], back)
    for sx in (-1, 1): rbox((sx * 1.66, 0, .0), (.17, 2.22, .46), .15, stone)
    rbox((0, 2.13, .0), (1.82, .19, .48), .17, stone); rbox((0, -2.1, .02), (1.82, .17, .5), .15, mat('#c98a52', .4, .4))
    rbox((0, -1.86, -.25), (1.5, .09, .2), .04, mat('#8a4c34', .5, .2))

# ---------- what is behind the wrong ones, about 2.6 across, standing on y = -1.7
def sock():
    wool = [mat('#f4f0d8', .8, 0., .2), mat('#4fb8b0', .8, 0., .2)]
    path = [(-.35, 1.25), (-.35, .6), (-.34, .0), (-.3, -.55), (-.05, -.95), (.4, -1.12), (.85, -1.13)]
    def at(t): k = min(int(t), len(path) - 2); f = t - k; return (path[k][0] * (1 - f) + path[k + 1][0] * f, path[k][1] * (1 - f) + path[k + 1][1] * f, .3)
    n = 12
    for i in range(n):
        a, b = i / n * 6, (i + 1) / n * 6
        line([at(a), at((a + b) / 2), at(b)], .48, wool[i % 2])
    ball((.9, -1.13, .3), (.5, .48, .48), mat('#f2725c', .8, 0.))
    rbox((-.35, 1.34, .3), (.56, .2, .52), .18, mat('#f2725c', .8, 0.))
    face(-.33, .2, .82, 1.15, mood='happy', mouth_='wavy', gap=.22)
    patch = mat('#9bbf3a', .7, 0.)
    for x, y in ((-.55, .9), (.1, -1.15), (-.55, -.55)): ball((x, y, .72), (.13, .1, .05), patch)

def raccoon():
    fur, dark, pale = mat('#9aa0b4', .75, 0., .25), mat('#3c3a50', .7, 0.), mat('#f4efe8', .75, 0., .2)
    # Tail curled round the front.
    pts = [(1.0 * math.cos(a), -1.05 + .42 * math.sin(a), .55) for a in np.linspace(math.radians(15), math.radians(-175), 13)]
    for i in range(12): line(pts[i:i + 2], .3 - i * .008, dark if (i // 2) % 2 else fur)
    ball((0, -.6, 0), (.95, .85, .6), fur)
    for k in (-1, 1):
        ball((k * .78, 1.05, .1), (.34, .42, .2), fur, None, (0, 0, -k * .5)); ball((k * .78, 1.06, .27), (.18, .25, .1), mat('#ff9db0'), None, (0, 0, -k * .5))
    ball((0, .35, .3), (1.12, .9, .65), fur)
    for k in (-1, 1):
        ball((k * .48, .43, .82), (.45, .3, .16), dark, None, (0, 0, k * .35))
        arc(k * .45, .52, 1.02, .17, 205, 335, .042, pale)
    ball((0, .0, .88), (.46, .34, .2), pale); ball((0, .14, 1.08), (.14, .1, .08), ink)
    arc(-.09, .0, 1.07, .09, 200, 340, .026, ink); arc(.09, .0, 1.07, .09, 200, 340, .026, ink)
    cheeks(0, .12, .93, .72, 1.1)
    for k in (-1, 1): ball((k * .32, -.55, .62), (.22, .17, .17), dark)

def broccoli():
    stalk, green_, lite = mat('#b8e070', .55, .2, .3), mat('#3f9a3a', .65, .1, .2), mat('#57b445', .65, .1, .2)
    rbox((0, -.7, .15), (.5, .85, .42), .4, stalk)
    for x, y, r in ((0, .95, .66), (-.68, .55, .54), (.68, .55, .54), (-.35, .28, .46), (.35, .28, .46), (-.45, 1.0, .44), (.45, 1.0, .44)):
        m = green_ if R.random() < .5 else lite; ball((x, y, .1), (r, r * .9, r * .8), m)
        for i in range(26):
            a, q = R.uniform(0, 6.3), math.sqrt(R.random()) * .92; h = math.sqrt(max(0, 1 - q * q))
            ball((x + r * q * math.cos(a), y + r * .9 * q * math.sin(a), .1 + r * .8 * h), r * .17, m)
    face(0, -.52, .6, 1.1, mouth_='sad', gap=.22)
    ball((-.32, -.55, .64), (.05, .09, .04), drop_)

def dishes():
    plate, rim = mat('#f4f6ff', .1, 1.), mat('#5a9ce8', .15, 1.)
    y = -1.45
    for i, (x, w_, c) in enumerate(((0, 1.35, rim), (.1, 1.2, mat('#ff8aa8', .15, 1.)), (-.12, 1.28, rim), (.08, 1.05, mat('#ffc93d', .15, 1.)))):
        rbox((x, y, .2 + i * .02), (w_, .13, .5), .12, plate); rbox((x, y + .02, .22 + i * .02), (w_ + .02, .035, .52), .03, c)
        y += .3
    ball((0, y + .42, .2), (.95, .6, .55), mat('#8fe0c8', .12, 1.)); rbox((0, y + .84, .2), (1.02, .09, .6), .08, plate)
    face(0, y + .5, .76, 1.05, mouth_='wavy')
    goo_, red = mat('#8a5a20', .25, .8), mat('#d8402c', .2, .9)
    for x, yy, m in ((-.8, -1.1, red), (.6, -.82, goo_), (-.3, -.52, goo_), (.85, -1.42, red)):
        ball((x, yy, .72), (.22, .08, .05), m); line([(x + .06, yy, .73), (x + .08, yy - .2, .73)], .04, m)
    line([(.5, y + .8, .4), (1.05, y + 1.7, .5)], .07, chrome)
    for k in (-1, 0, 1): line([(1.05 + k * .12, y + 1.7 - k * .06, .5), (1.2 + k * .12, y + 1.98 - k * .06, .5)], .04, chrome)
    ball((-.5, y + 1.05, .35), (.3, .22, .2), mat('#f3d27a', .5, .1))
    line([(-.55, y + 1.0, .5), (-1.05, y + 1.55, .5), (-.85, y + 1.8, .5)], .07, leek)

def toast():
    crust, crumb = mat('#2e1a10', .7, .1), mat('#5a3418', .75, .05)
    rbox((0, -.35, .1), (1.05, .95, .3), .25, crust)
    for k in (-1, 1): ball((k * .55, .55, .1), (.66, .55, .3), crust)
    ball((0, .6, .1), (.6, .5, .3), crust)
    rbox((0, -.35, .3), (.88, .8, .16), .15, crumb)
    for k in (-1, 1): ball((k * .48, .5, .3), (.5, .42, .17), crumb)
    for i in range(40): ball((R.uniform(-.8, .8), R.uniform(-1.0, .7), .45), R.uniform(.025, .07), crust)
    for k in (-1, 1):
        ball((k * .38, .05, .52), (.25, .28, .1), white); ball((k * .36, .03, .62), (.11, .13, .06), ink); ball((k * .32, .08, .68), .035, white)
    ball((0, -.5, .5), (.16, .2, .07), ink); ball((0, -.58, .55), (.1, .07, .03), mouthm)
    for k in (-1, 1): line([(k * 1.0, -.3, .2), (k * 1.3, .0, .3), (k * 1.25, .35, .3)], .08, crust)

def fishbone():
    bone, b = mat('#fff6e0', .25, .8, .2), []
    line([(-.55, -.25, .2), (.75, -.25, .2)], .11, bone)
    for i, x in enumerate((-.3, .08, .46)):
        h = .72 - i * .1
        for k in (-1, 1): line([(x, -.25, .2), (x + .13, -.25 + k * h * .55, .28), (x + .3, -.25 + k * h, .2)], .08, bone)
    for k in (-1, 1): line([(.75, -.25, .2), (1.28, -.25 + k * .55, .2)], .1, bone)
    line([(1.28, .3, .2), (1.08, -.25, .2), (1.28, -.8, .2)], .09, bone)
    ball((-.8, -.2, .2), (.62, .72, .36), bone)
    face(-.82, -.05, .58, 1.0, mood='happy', mouth_='open', gap=.24)
    for x, y, s in ((-.8, .95, .12), (-.45, 1.3, .08), (-1.05, 1.4, .06)): ball((x, y, .2), s, drop_)

def feast():
    """A party spread, about 4 across."""
    cream, pink, sponge = mat('#fff4e4', .35, .4, .3), mat('#ff7fab', .25, .7, .2), mat('#f2b45a', .6, .1, .2)
    red, gold = mat('#ee2f48', .18, .9, .2), mat('#ffc93d', .2, .8, .2)
    disc((0, -1.3, -.6), .1, .1, gold)
    rbox((0, -1.55, 0), (2.0, .17, .7), .16, mat('#ffcf4a', .2, .9, metal=.7))
    for y, hx, hy, m in ((-.92, 1.05, .46, sponge), (-.12, .82, .36, pink), (.52, .58, .3, sponge)):
        rbox((0, y, 0), (hx, hy, .55 * hx + .1), .22, m); top_ = y + hy
        rbox((0, top_ - .06, 0), (hx + .06, .11, .55 * hx + .16), .1, cream)
        for i in range(int(hx * 6)):
            x = -hx + .15 + i * (2 * hx - .3) / max(1, int(hx * 6) - 1)
            line([(x, top_ - .08, .55 * hx + .17), (x, top_ - .2 - R.uniform(0, .18), .55 * hx + .17)], .085, cream)
    face(0, -.1, .7, .95)
    for x, c in ((-.3, '#4cc6ff'), (0, '#7be06a'), (.3, '#b07cff')):
        line([(x, .85, .1), (x, 1.3, .1)], .065, mat(c)); ball((x, 1.47, .1), (.09, .15, .09), mat('#ffd23f', .3, .5, emit='#ffb020', power=3.))
    meat_, bone = mat('#c8681f', .22, .8, .3), mat('#fff6e0', .3, .5)
    for k in (-1, 1):
        line([(k * 1.45, -.78, .55), (k * 1.92, -.1, .55)], .11, bone)
        for d in (-1, 1): ball((k * 1.94 + d * .09, -.05 - d * .05 * k, .55), .13, bone)
        ball((k * 1.4, -.88, .6), (.46, .62, .42), meat_, None, (0, 0, -k * .6))
        # Fruit and a doughnut at the ends.
        for x, y, z in ((.98, -1.2, .9), (.72, -1.3, 1.0)):
            ball((k * x, y, z), (.2, .24, .2), red)
            for a in (-40, 0, 40): ball((k * x + .12 * math.sin(math.radians(a)), y + .22, z + .06), (.045, .11, .04), leaf, None, (0, 0, math.radians(-a)))
    ring, f = lathe([(.36 + .19 * math.cos(t), .19 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 32)], 48); o = obj('don', ring, f, pink); o.location = (-1.6, .55, .1)
    for i in range(20): a = R.uniform(0, 6.3); q = R.uniform(.28, .46); line([(-1.6 + q * math.cos(a), .55 + q * math.sin(a), .3), (-1.6 + q * math.cos(a) + .07, .55 + q * math.sin(a) + .04, .3)], .022, gold if i % 2 else cream)
    for x, y, c in ((1.55, .6, '#a86cf0'), (1.82, .42, '#a86cf0'), (1.7, .2, '#8a4ad8'), (1.42, .34, '#b98aff'), (1.6, .42, '#9a5ae8')): ball((x, y, .2), .2, mat(c, .12, 1.))
    line([(1.6, .7, .2), (1.7, 1.0, .2)], .035, leaf); ball((1.88, .95, .2), (.2, .1, .05), leaf, None, (0, 0, .3))

# ---------- the monster made of leftovers, about 5 across
def monster(hug):
    body, lite = mat('#a9cf58', .55, .2, .35), mat('#d3e88a', .55, .2, .35)
    pasta, sauce = mat('#ffd966', .35, .5, .3), mat('#d8361f', .2, .9)
    meat_ = mat('#8a3f22', .55, .2, .2); gm = meat_.add('ShaderNodeTexNoise', i_Scale=9.); meat_.bump(gm.outputs[0], .7, .08)
    ball((0, -.5, -.3), (1.95, 2.0, 1.1), body)
    for x, y, s in ((-1.5, -1.5, .75), (1.5, -1.5, .75), (-1.35, .6, .7), (1.35, .6, .7), (0, -1.9, 1.0)): ball((x, y, -.4), s, body)
    ball((0, -1.4, .5), (1.15, .9, .45), lite)
    # Spaghetti for hair, with sauce and a meatball on top.
    for i in range(46):
        x0 = R.uniform(-.85, .85); s = 1 if x0 + R.uniform(-.3, .3) > 0 else -1; far = R.uniform(.5, 1.5)
        line([(x0 * .5, 1.45 + R.uniform(-.1, .25), R.uniform(.1, .7)), (x0 + s * far * .5, 1.75 + R.uniform(-.2, .25), R.uniform(.4, .8)), (s * (1.05 + far * .55), 1.15 + R.uniform(-.3, .3), .65), (s * (1.15 + far * .5) + R.uniform(-.2, .2), .2 + R.uniform(-.5, .5), .6)], .065, pasta)
    ball((0, 1.62, .55), (.8, .3, .45), sauce); ball((.05, 1.98, .55), .42, meat_)
    for x, y, s in ((-.8, 1.55, .3), (-.98, 1.88, .22), (-.65, 1.93, .24)): ball((x, y, .4), s, mat('#3f9a3a', .7, .1))
    line([(-.82, 1.5, .4), (-.75, 1.2, .4)], .12, mat('#b8e070'))
    ball((.95, 1.95, .4), (.17, .55, .17), mat('#ff8a1e', .35, .5, .2), None, (0, 0, -.55))
    # Fried eggs for eyes.
    for k in (-1, 1):
        ball((k * .66, .62, .72), (.64, .6, .2), mat('#ffffff', .2, .8, .2), None, (0, 0, k * .25))
        for dx, dy, s in ((.45, .25, .24), (-.25, -.45, .2)): ball((k * .66 + k * dx, .62 + dy, .7), (s, s, .14), mat('#ffffff', .2, .8, .2))
        ball((k * .62, .62, .86), (.37, .37, .2), mat('#ffb01e', .1, 1., .4))
        if hug: arc(k * .62, .52, 1.09, .2, 25, 155, .06, ink)
        else:
            ball((k * .58, .6, 1.02), (.19, .21, .1), ink); ball((k * .52, .68, 1.12), .06, white); ball((k * .65, .52, 1.11), .03, white)
    cheeks(0, .02, .86, 1.2, 1.9)
    ball((0, .18, .98), (.28, .24, .3), meat_)
    if hug: arc(0, -.05, 1.08, .48, 215, 325, .075, ink)
    else:
        ball((0, -.6, .72), (.82, .5, .24), mat('#4a1022', .4, .4)); ball((0, -.84, .86), (.48, .24, .16), mat('#ff6f8b', .3, .6, .3))
        for x in (-.42, .42): rbox((x, -.21, .95), (.17, .17, .07), .07, mat('#fff1c8', .4, .4))
    for i in range(14):
        a = R.uniform(math.pi * .95, math.pi * 2.05); ball((1.6 * math.cos(a) * R.uniform(.8, 1), -.4 + 1.5 * math.sin(a) * R.uniform(.8, 1), .72), .1, mat('#55b82c', .25, .7))
    sausage = mat('#e0703c', .22, .8, .3); mine = []
    for k in (-1, 1):
        if hug: pts = [(k * 1.75, -.55, .3), (k * 2.05, -1.55, 1.0), (k * 1.25, -1.95, 1.5), (k * .45, -1.6 - .12 * k, 1.65)]
        else: pts = [(k * 1.65, -.65, .2), (k * 2.45, -.6, .5), (k * 2.75, .2, .8), (k * 2.6, .85, .9)]
        line(pts, .27, sausage); hx, hy, hz = pts[-1]
        mine.append(ball((hx, hy, hz + .1), (.46, .44, .34), body))
        for d in (-1, 0, 1):
            a = math.radians((90 - d * 38) if not hug else (180 if k > 0 else 0) + d * 34 * k)
            mine.append(ball((hx + .42 * math.cos(a), hy + .42 * math.sin(a), hz + .1), .17, body))

    return mine

def hands():
    """Just the hugging hands, to lay over whoever is being held."""
    keep = monster(True)
    for o in list(col.objects):
        if o.type != 'LIGHT' and o != C and o not in keep: bpy.data.objects.remove(o)

def build(fn, k=1.):
    fresh(k); R.seed(11); fn()

if 'nook' in WHAT: build(nook); snap('doors-nook', -200, -245, 200, 245, 1.3)
if 'doors' in WHAT:
    for i, fn in enumerate(DOORS):
        if quick or True: build(fn, .9); snap(f'doors-{i}', -160, -210, 160, 210, 1.4)
if 'duds' in WHAT:
    for n in DUDS: build(globals()[n], .9); snap(f'doors-{n}', -150, -180, 150, 180, 1.4)
if 'feast' in WHAT: build(feast, .9); snap('doors-feast', -225, -185, 225, 185, 1.6)
if 'monster' in WHAT:
    for i, n in enumerate(('doors-monster', 'doors-monster-hug')): build(lambda: monster(bool(i)), .95); snap(n, -350, -300, 350, 300, 1.25)
    build(hands, .95); snap('doors-monster-hands', -350, -300, 350, 300, 1.25)

# ---------- the wall behind it all: kitchen tiles, a shelf of jars above and a counter below
def bg():
    fresh(.8)
    area((0, 2, 9), (0, 0, 0), 9., '#ffd9a8', 500, False); area((-6, -9, 6), (0, -6, 0), 4., '#ff9ac0', 300, False); area((6, 9, 6), (0, 6, 0), 4., '#8ad0ff', 300, False)
    obj('grout', [(-9, -13, -.2), (9, -13, -.2), (9, 13, -.2), (-9, 13, -.2)], [(0, 1, 2, 3)], mat('#c9a98c', .8, 0.))
    tiles = [mat(c, .5, .2) for c in ('#1f6a74', '#22727a', '#1c626c', '#26777c', '#1f6a74')]
    for i in range(-5, 6):
        for j in range(-10, 11):
            x = i * 1.5 + (.75 if j % 2 else 0); rbox((x, j * 1.12, -.2), (.72, .53, .16), .13, R.choice(tiles), seg=4)
    wood, dark = mat('#b8713a', .4, .5), mat('#7a4424', .5, .3)
    def shelf(y): rbox((0, y, .3), (8, .18, .55), .08, wood); rbox((0, y - .3, .1), (8, .12, .2), .05, dark)
    shelf(7.35); shelf(-8.1)
    def pot(x, y, r, h, c, lid):
        rbox((x, y + h, .4), (r, h, r * .8), r * .45, mat(c, .14, 1.)); rbox((x, y + 2 * h + .1, .4), (r * .9, .14, r * .7), .1, mat(lid, .25, .8))
        ball((x, y + 2 * h + .3, .4), .13, mat(lid, .25, .8)); face(x, y + h + .1, .4 + r * .8, min(1.1, r * 1.3))
    for x, r, h, c, l in ((-3.9, .7, .75, '#ff8a5c', '#ffd23f'), (-2.1, .55, .55, '#a86cf0', '#ff6fae'), (-.3, .8, .65, '#ffd23f', '#e8423f'), (1.7, .55, .9, '#ff6fae', '#8fe3cf'), (3.6, .75, .6, '#4fc3e8', '#ffc93d')):
        pot(x, 7.55, r, h, c, l)
    line([(-7, 10.4, .2), (7, 10.4, .2)], .1, brass)
    for i, x in enumerate((-3.6, -1.8, .2, 2.1, 3.9)):
        line([(x, 10.4, .3), (x, 9.7, .3)], .07, brass if i % 2 else chrome)
        if i % 2: ball((x, 9.3, .3), (.42, .5, .3), mat('#e8423f' if i == 1 else '#4fc3e8', .15, 1.))
        else: disc((x, 9.35, .1), .55, .3, mat('#3a2b30', .3, .6)); disc((x, 9.35, .42), .4, .05, mat('#5a4448', .4, .5))
    rbox((0, -10.6, .2), (8, 2.3, .7), .12, mat('#8a4c34', .4, .5))
    for x in (-4.5, -1.5, 1.5, 4.5):
        rbox((x, -10.6, .8), (1.35, 1.9, .15), .14, wood); ball((x + .9, -10.1, 1.05), .2, brass)
    for x, c in ((-4.0, '#e8423f'), (-.4, '#7be06a'), (3.4, '#ffc93d')):
        ball((x, -7.45, .4), (.5, .45, .45), mat(c, .2, .8, .2)); line([(x, -7.05, .4), (x + .12, -6.82, .4)], .05, dark); face(x, -7.4, .84, .85)

if 'bg' in WHAT:
    wipe(); R.seed(5); bg(); aim((0, 0, 0), math.radians(89.9), 60, 10.); cam.dof.use_dof = False
    setup(.4 if quick else 1.0, 16 if quick else 48); S.view_settings.exposure = -.15; render('doors-bg')

# ---------- the menu picture: three doors in a row, the middle one swung open on the feast
def menu():
    fresh(.9)
    def group(fn, x, y, s, turn=0., z=0.):
        before = set(col.objects); R.seed(11); fn()
        new = [o for o in col.objects if o not in before]
        g = empty('g', (0, 0, 0))
        for o in new:
            if o.parent is None and o != g: o.parent = g
        g.location = (x, y, z); g.scale = (s,) * 3; return g
    for x, y, t in ((-3.05, -.2, .1), (0, .45, 0), (3.05, -.2, -.1)):
        group(nook, x, y, .8).rotation_euler.z = t
    for i, x, y, t in ((2, -3.05, -.2, .1), (7, 3.05, -.2, -.1)):
        group(DOORS[i], x, y, .8, z=.45).rotation_euler.z = t
    group(feast, 0, .05, .66, z=.5)
    # Hinged on its left edge and swung out towards us.
    door = group(DOORS[0], 0, 0, 1.)
    for o in door.children: o.location.x += HX
    door.scale = (.8,) * 3; door.location = (-HX * .8, .45, .6); door.rotation_euler = (0, math.radians(-112), 0)
    for x, y, c, r in [(R.uniform(-2.6, 2.6), R.uniform(1.9, 3.9), R.choice(('#ff5a86', '#ffc93d', '#4cc6ff', '#7be06a', '#b07cff')), R.uniform(0, 3)) for _ in range(34)]:
        rbox((x, y, 1.), (.15, .06, .03), .03, mat(c), turn=r)

if 'menu' in WHAT:
    wipe(); menu(); aim((0, .3, 0), math.radians(74), 40, 10.); cam.dof.use_dof = False
    setup(1., 16 if quick else 64, True); S.render.resolution_x = S.render.resolution_y = 500 if quick else 1000
    cam.angle = 2 * math.atan(9.9 / 2 / 40); S.view_settings.exposure = 0; render('menu-doors')

if 'pack' in WHAT:
    im = lambda n, m='RGBA': Image.open(os.path.join(HERE, 'out', n + '.png')).convert(m)
    def save(i, n, q=82): i.save(os.path.join(PUB, n + '.webp'), quality=q, method=6)
    for n in ['nook', *map(str, range(8)), *DUDS, 'feast', 'monster', 'monster-hug', 'monster-hands']: save(im('doors-' + n), 'doors-' + n)
    # Filling its square and sitting a little low, like the other menu toys.
    m = im('menu-doors'); m = m.crop(m.getbbox()); k = 980 / m.width; m = m.resize((980, round(m.height * k)), Image.LANCZOS)
    sq = Image.new('RGBA', (1000, 1000)); sq.alpha_composite(m, (10, 540 - m.height // 2)); save(sq, 'menu-doors', 84)
    # The wall: darker towards the ends, see-through at the sides, and a blurred copy for wide windows.
    UW, UH = 1350, 2300
    c = im('doors-bg', 'RGB'); W, H = c.size
    X, Y = np.meshgrid((np.arange(W) + .5) / W * UW - UW / 2, (np.arange(H) + .5) / H * UH - UH / 2)
    v = 1 - .5 * np.clip((np.hypot(X, Y * .6) - 380) / 520, 0, 1) ** 1.2
    a = np.asarray(c, float) * v[..., None]
    save(Image.fromarray(np.dstack([a, 255 * np.clip((UW / 2 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8'), 'RGBA').resize((int(UW * .8), int(UH * .8)), Image.LANCZOS), 'doors-bg', 74)
    s = c.crop((0, (H - W) // 2, W, (H + W) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7))
    save(s.point(lambda q: int(q * .5)), 'doors-bg-far')
    import glob
    print('total', sum(os.path.getsize(f) for f in glob.glob(PUB + '/doors-*.webp') + [PUB + '/menu-doors.webp']) // 1024, 'KB')
