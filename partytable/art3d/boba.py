"""Sinking Boba's pictures. boba.py [quick] [bg bowl cup faces jug pearls menu pack]; no names means all of them."""
import sys, os
quick = 'quick' in sys.argv; WANT = [a for a in sys.argv[1:] if a != 'quick']; sys.argv[1:] = ['none']
from sushi import *
ALL = ['bg', 'bowl', 'cup', 'faces', 'jug', 'pearls', 'menu', 'pack']
want = WANT or ALL
HERE = os.path.dirname(os.path.abspath(__file__))

# The bowl and the cup are seen from this far up, without perspective, so the game can work out where
# any height on them lands: a point (x, y, z) is drawn at x, -(y sin + z cos). 100 game units are 1 here.
ELEV = math.radians(46)
H, R0, R1 = 2.3, .95, 1.5
def wall(z): return R0 + (R1 - R0) * math.sin(math.pi / 2 * min(1, max(0, z / H)))

def fresh():
    for o in list(col.objects):
        if o is not C: bpy.data.objects.remove(o)
    cam.type = 'PERSP'; cam.dof.use_dof = False
def lamps(k=1.):
    area((-7, -6, 12), (0, 0, 0), 5., '#ffe6c4', 1900 * k); area((9, 5, 7), (0, 0, 0), 4., '#ffb08a', 750 * k)
    area((-8, 8, 6), (0, 0, 0), 4., '#bfe2ff', 600 * k); area((2, -10, 3), (0, 0, 0), 5., '#fff0e0', 350 * k)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffdcb8'); w.node_tree.nodes['Background'].inputs[1].default_value = .42
def snap(name, wu, hu, ppu=1.6, elev=ELEV, look=0., spp=72):
    """An orthographic picture wu by hu game units, centred on the point look above the origin."""
    setup(1., 24 if quick else spp, True); S.view_settings.exposure = -.05
    k = ppu / 2 if quick else ppu; S.render.resolution_x, S.render.resolution_y = int(wu * k), int(hu * k)
    cam.type = 'ORTHO'; cam.ortho_scale = max(wu, hu) / 100
    at = Vector((0, 0, look)); C.location = at + 30 * Vector((0, -math.cos(elev), math.sin(elev)))
    C.rotation_euler = (at - C.location).to_track_quat('-Z', 'Y').to_euler(); render('boba-' + name)
def ring(n): return np.linspace(0, 2 * math.pi, n, endpoint=False)
def box(at, r, mat, p=4., parent=None, step=.035):
    lo = [at[i] - r[i] - .1 for i in range(3)]; hi = [at[i] + r[i] + .1 for i in range(3)]
    return solid('s', lambda x, y, z: sup(x, y, z, at, r, p), lo, hi, mat, step, parent, 3)

gold = Mat('gold', '#ffc649', rough=.18, metal=1.)
cream = Mat('cream', '#fff3da', rough=.16, coat=1.)
teal = Mat('teal', '#0c8890', rough=.14, coat=1.)
pearlm = Mat('pearl', '#2b130c', rough=.08, coat=1., sss=.15, sss_r=(1, .4, .2))

def teamat():
    """Milk tea with the milk still folding into it."""
    m = Mat('tea', rough=.1, coat=.6, coat_rough=.04); (x, y, _), co = m.xyz()
    n = m.add('ShaderNodeTexNoise', i_Scale=.55, i_Detail=2.5, i_Distortion=2.6); m.link(co, n.inputs['Vector'])
    m.color(m.ramp(n.outputs[0], [(.34, '#94684a'), (.5, '#ac805e'), (.62, '#c39a77'), (.74, '#e3c8a8')]))
    return m

# ---------- the big bowl, with the tea's surface at z = 0
def bowlmodel(R=4.2):
    k = R / 4.2
    def put(prof, mat, n=160):
        v, f = lathe([(r * k, z * k) for r, z in prof], n); return obj('l', v, f, mat)
    put([(1e-3, -1.55), (2.2, -1.55), (2.3, -1.72), (2.55, -1.66), (2.62, -1.45), (3.7, -.95), (4.35, -.25), (4.58, .34)], teal)
    put([(4.58, .34), (4.57, .48), (4.46, .55), (4.34, .50), (4.28, .34)], gold)
    put([(4.28, .34), (4.22, .05), (4.12, -.25)], cream)
    put([(4.25, 0.), (3., 0.), (1.5, 0.), (1e-3, 0.)], teamat())
    # Cream dots round the outside.
    for i, a in enumerate(ring(22)):
        r, z = (4.33, -.28) if i % 2 else (3.98, -.66)
        blob((r * k * math.cos(a), r * k * math.sin(a), z * k), (.2 * k, .2 * k, .2 * k), cream, None)

def pearls(spots, r, parent=None):
    for x, y in spots: blob((x, y, .02), (r, r, r * .8), pearlm, parent)

def bowl():
    fresh(); lamps()
    bowlmodel()
    R = random.Random(5)
    for a0, n in ((2.55, 5), (3.6, 3), (.35, 4), (5.6, 6), (1.45, 2)):
        for i in range(n):
            a, q = a0 + R.uniform(-.2, .2), R.uniform(3.3, 3.9); pearls([(q * math.cos(a), q * math.sin(a))], R.uniform(.19, .25))
    o = obj('ground', [(-30, -30, -1.74), (30, -30, -1.74), (30, 30, -1.74), (-30, 30, -1.74)], [(0, 1, 2, 3)], Mat('g')); o.is_shadow_catcher = True
    # Centred on the tea, so the game can put the middle of the picture on it.
    snap('bowl', 1000, 840, 1.2)

# ---------- the little cup
def cupmodel(at=(0, 0, 0), turn=0.):
    e = empty('cup', at); e.rotation_euler.z = turn
    body = Mat('cupbody', rough=.14, coat=1.); (_, _, z), _c = body.xyz()
    # Three bands, which go under one by one as the cup sinks.
    stops = [(0., '#ff5d7e')]
    for lo, hi, c in ((.28, .33, '#fff1d0'), (.49, .54, '#ffd23f'), (.70, .75, '#7fe0d0')):
        stops += [(lo, c), (hi, '#ff5d7e')]
    n = body.ramp(body.math('DIVIDE', z, H), stops, False); body.color(n)
    zs = np.linspace(0, H - .03, 40)
    v, f = lathe([(1e-3, 0.), (R0 - .12, 0.)] + [(wall(q), q) for q in zs], 128); obj('b', v, f, body).parent = e
    v, f = lathe([(wall(q) - .12, q) for q in zs] + [(1e-3, .0)], 128); obj('in', v, [q[::-1] for q in f], cream).parent = e
    tube([((R1 - .06) * math.cos(a), (R1 - .06) * math.sin(a), H) for a in ring(48)], .085, gold, e, True)
    tube([(1.45, 0, 1.92), (1.8, 0, 2.02), (2.12, 0, 1.66), (1.94, 0, 1.16), (1.52, 0, .9), (1.12, 0, .78)], .15, gold, e)
    return e

def cup():
    fresh(); lamps(.9)
    cupmodel()
    snap('cup', 500, 360, 1.6, look=1.0 / math.cos(ELEV))

# ---------- its faces, seen head on
def cupface(e, mood, s=1.):
    g = .42 * s
    def T(pts, r): tube([(x * s, y * s, z * s) for x, y, z in pts], r * s, ink, e)
    def B(at, size, m, rot=(0, 0, 0)): blob(tuple(q * s for q in at), tuple(q * s for q in size), m, e, rot)
    for k in (-1, 1):
        x = k * .42
        if mood == 'happy':
            B((x, 0, 0), (.17, .09, .21), ink); B((x - .05, -.085, .07), (.062, .03, .07), white); B((x + .055, -.085, -.07), (.028, .015, .03), white)
        if mood == 'worried':
            B((x, 0, -.01), (.16, .09, .19), ink); B((x - .045, -.085, .055), (.055, .03, .06), white); B((x + .05, -.085, -.065), (.025, .015, .028), white)
            T([(x + k * .17, -.06, .25), (x, -.1, .3), (x - k * .15, -.08, .39)], .038)
        if mood == 'scared':
            B((x, .03, .01), (.26, .1, .29), ink); B((x, -.015, .01), (.225, .09, .255), white); B((x - k * .03, -.11, -.01), (.075, .03, .085), ink); B((x - k * .03 - .025, -.14, .025), (.025, .012, .028), white)
            T([(x + k * .2, -.08, .34), (x, -.12, .42), (x - k * .18, -.1, .5)], .042)
        if mood == 'bye':
            T([(x - k * .14, -.05, .14), (x + k * .1, -.08, .0), (x - k * .14, -.05, -.14)], .05)
            B((x + k * .16, -.08, -.19), (.085, .05, .12), tearm)
        B((k * .72, .0, -.2), (.15, .04, .09), blush)
    if mood == 'happy':
        B((0, 0, -.27), (.17, .06, .13), mouthm); B((0, -.03, -.33), (.09, .03, .05), blush)
        B((0, -.012, -.2), (.2, .065, .07), ink)
    if mood == 'worried': T([(-.17, -.04, -.32), (-.085, -.06, -.25), (0, -.07, -.31), (.085, -.06, -.25), (.17, -.04, -.32)], .035)
    if mood == 'scared': B((0, 0, -.36), (.13, .07, .17), ink); B((0, -.045, -.42), (.075, .04, .07), mouthm)
    if mood == 'bye': T([(-.16, -.05, -.3), (-.07, -.07, -.36), (.07, -.07, -.36), (.16, -.05, -.3)], .04)
tearm = Mat('tear', '#7fd4ff', rough=.05, coat=1.)

def faces():
    for mood in ('happy', 'worried', 'scared', 'bye'):
        fresh(); lamps(.8); e = empty('f', (0, 0, 0)); cupface(e, mood)
        snap('face-' + mood, 200, 140, 2., 0., -.05, 40)

# ---------- the teapot that pours, its spout to the left
def jug():
    fresh(); lamps(.85)
    body = Mat('pot', '#ffb51f', rough=.13, coat=1.)
    def f(x, y, z):
        d = sup(x, y, z, (.25, 0, -.05), (1.02, .9, .98), 2.5)
        d = smin(d, capsule(x, y, z, (-.45, 0, -.3), (-1.55, 0, .62), .34, .15), .2)
        d = smax(d, z - .74 - .0 * x, .1) if False else d
        return smax(d, -(np.sqrt((x + 1.62) ** 2 + y ** 2 + (z - .69) ** 2) - .11), .03)
    solid('pot', f, (-1.9, -1.1, -1.2), (1.5, 1.1, 1.2), body, .025, None, 3)
    tube([(1.05, 0, .5), (1.65, 0, .55), (1.88, 0, .02), (1.6, 0, -.52), (1.0, 0, -.55)], .17, body, None)
    v, fa = lathe([(.72, .80), (.74, .92), (.55, 1.05), (1e-3, 1.12)], 80); o = obj('lid', v, fa, cream); o.location.x = .25
    blob((.25, 0, 1.24), (.2, .2, .18), gold, None)
    tube([(.25 + .76 * math.cos(a), .76 * math.sin(a), .84) for a in ring(32)], .06, gold, None, True)
    e = empty('face', (.3, -.9, -.02)); cupface(e, 'happy', .82)
    snap('jug', 420, 320, 1.4, math.radians(12), .05)

from shapes import capsule

# ---------- pearls, with faces for the ones that get out
def pearlmodel(mood, at=(0, 0, 0), r=.5):
    e = empty('p', at); e.scale = (r / .5,) * 3
    blob((0, 0, 0), (.5, .5, .5), pearlm, e)
    k = milk
    def B(p, s, m): blob(p, s, m, e)
    def T(pts, rr): tube(pts, rr, k, e)
    if mood == 'plain': return e
    for s in (-1, 1):
        x = s * .17
        if mood == 'joy': T([(x - .09, -.465, .02), (x, -.485, .11), (x + .09, -.465, .02)], .028)
        elif mood == 'wink' and s > 0: T([(x - .09, -.465, .07), (x, -.485, .05), (x + .09, -.465, .07)], .028)
        else:
            B((x, -.455, .06), (.085, .05, .1), white); B((x, -.5, .05), (.045, .02, .055), ink); B((x - .015, -.52, .075), (.015, .006, .016), white)
        B((s * .31, -.385, -.08), (.075, .03, .045), blush)
    if mood == 'wow': B((0, -.48, -.14), (.07, .035, .09), mouthm)
    else: B((0, -.465, -.11), (.11, .05, .075), mouthm); T([(-.11, -.49, -.08), (0, -.51, -.075), (.11, -.49, -.08)], .018)
    return e

def pearlshots():
    for mood in ('plain', 'joy', 'wink', 'wow'):
        fresh(); lamps(.8); pearlmodel(mood)
        snap('pearl-' + mood, 110, 110, 1.6, 0., 0., 40)

# ---------- the table: a woven mat on warm wood, with the makings round the edges
def bg():
    fresh(); lamps(); R = random.Random(12)
    m = Mat('wood', rough=.35, coat=.35, coat_rough=.2); (x, y, _), co = m.xyz()
    mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.3, .11, 1.); m.link(co, mp.inputs[0])
    big = m.add('ShaderNodeTexNoise', i_Scale=1.3, i_Detail=3., i_Distortion=1.3); m.link(mp.outputs[0], big.inputs['Vector'])
    rings = m.math('ABSOLUTE', m.math('SINE', m.math('MULTIPLY', big.outputs[0], 34.)))
    plank = m.math('GREATER_THAN', m.math('SINE', m.math('MULTIPLY', x, math.pi / 1.7)), .9995)
    c = m.ramp(rings, [(.1, '#55290f'), (.5, '#77401d'), (.95, '#985a2c')]); m.color(m.mix(plank, c, '#2a1205'))
    obj('t', [(-30, -30, -.3), (30, -30, -.3), (30, 30, -.3), (-30, 30, -.3)], [(0, 1, 2, 3)], m)
    # A round raspberry cloth under the bowl, stitched.
    felt = Mat('felt', '#b92a55', rough=.85, sss=.05); fn = felt.add('ShaderNodeTexNoise', i_Scale=30.); felt.bump(fn.outputs[0], .35, .03)
    stitch = Mat('stitch', '#ffe3b8', rough=.6)
    v, f = lathe([(5.5, -.28), (5.4, -.17), (5.2, -.15), (1e-3, -.15)], 160); obj('m', v, f, felt)
    for i in range(96):
        a0 = i * math.pi / 48; tube([(5.05 * math.cos(a0 + d), 5.05 * math.sin(a0 + d), -.13) for d in (0, .018, .036)], .045, stitch, None)
    def heap(px, py, n, spread):
        for i in range(n): a, q = i * 2.4, spread * math.sqrt((i + .5) / n); blob((px + q * math.cos(a), py + q * math.sin(a), .02 + .05 * R.random()), (.27, .27, .24), pearlm, None)
    paper = Mat('paper', '#fff7ea', rough=.5)
    def straw(px, py, turn, mat):
        d = Vector((math.cos(turn), math.sin(turn), 0))
        for i in range(10):
            a = Vector((px, py, .02)) + d * (i * .42 - 2.1)
            tube([tuple(a), tuple(a + d * .21), tuple(a + d * .42)], .16, mat if i % 2 else paper, None)
    pink = Mat('pinks', '#ff5d8f', rough=.25, coat=.7); mint = Mat('mints', '#22b8a8', rough=.25, coat=.7)
    cookie = Mat('cookie', '#e2a14e', rough=.65, sss=.2, sss_r=(1, .6, .3)); cn = cookie.add('ShaderNodeTexNoise', i_Scale=3., i_Detail=4.); cookie.color(cookie.ramp(cn.outputs[0], [(.35, '#bd7426'), (.6, '#efbb68')])); cookie.bump(cn.outputs[0], .4, .05)
    choc = Mat('choc', '#4a1f0e', rough=.2, coat=.8)
    def cookies(px, py):
        for k, (dx, dy) in enumerate(((0, 0), (.75, -.65))):
            e = empty('c', (px + dx, py + dy, k * .22)); v, f = lathe([(1e-3, -.1), (.85, -.1), (1., .02), (.88, .16), (1e-3, .2)], 64); obj('k', v, f, cookie).parent = e
            for i in range(9): a, q = i * 2.4, .1 + .075 * i; blob((q * math.cos(a), q * math.sin(a), .18), (.11, .09, .07), choc, e, (0, 0, a))
    mochis = [Mat('mochi%d' % i, c, rough=.55, sss=.4, sss_r=(1, .6, .5)) for i, c in enumerate(('#ffb0c4', '#c9ee9a', '#fff1dc'))]
    dish = Mat('dish', '#fff0d8', rough=.2, coat=.8)
    def mochi(px, py):
        e = empty('m', (px, py, 0))
        v, f = lathe([(1e-3, -.05), (1.25, -.03), (1.5, .28), (1.62, .36), (1.7, .28), (1.3, -.15)], 90); obj('d', v, f, dish).parent = e
        for i, (dx, dy) in enumerate(((-.55, .3), (.55, .3), (0, -.55))):
            blob((dx, dy, .36), (.56, .53, .4), mochis[i], e)
            f_ = empty('f', (dx, dy - .1, .76)); f_.parent = e; f_.rotation_euler.x = -math.radians(90); cupface(f_, 'happy', .42)
    leaf = Mat('leaf', '#4fae45', rough=.4, coat=.4); petal = Mat('petal', '#ff8fb8', rough=.45, sss=.3); yolk = Mat('yolk', '#ffd23f', rough=.4)
    def flower(px, py, s):
        for i in range(5): a = i * 1.2566; blob((px + s * math.cos(a), py + s * math.sin(a), .0), (s * .85, s * .55, .12), petal, None, (0, 0, a))
        blob((px, py, .1), (s * .45, s * .45, .2), yolk, None)
        for t in (.6, 2.9): blob((px + 2 * s * math.cos(t), py + 2 * s * math.sin(t), -.12), (s, s * .5, .08), leaf, None, (0, 0, t))
    # Square screens see to 5, wide ones to 7.5 across, tall ones to 11 up and down.
    heap(-5.3, 3.7, 9, .75); heap(5.5, -3.0, 7, .65); straw(-6.4, -.6, 1.75, pink); straw(6.5, 1.4, 1.4, mint)
    flower(4.7, 4.5, .36); flower(-4.6, -4.6, .3)
    mochi(-2.3, 7.7); cookies(2.6, 7.6); heap(.4, 9.3, 11, .9); straw(1.7, -7.6, .35, pink); straw(2.0, -8.3, .28, mint)
    cookies(-3.0, -8.0); mochi(2.7, -10.0); heap(-1.0, -9.9, 8, .8); flower(-3.6, 10.0, .42); flower(3.9, 10.6, .3)
    for px, py in ((-3.9, 5.7), (3.6, 5.9), (-4.4, -6.2), (4.2, -6.0), (.3, 6.6), (-.5, -6.9), (6.8, 4.8), (-6.7, -4.6)): pearls([(px, py)], .24)
    aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
    setup(.4 if quick else 1., 24 if quick else 48); S.view_settings.exposure = -.12; render('boba-table')

# ---------- the menu picture: the bowl with the cup bobbing in it
def menu():
    fresh(); lamps(.85)
    bowlmodel(3.0)
    e = cupmodel((-.15, -.15, -.42), math.radians(-8)); e.scale = (.98,) * 3
    f = empty('face', (0, 0, 0)); f.parent = e; f.location = (0, -1.52, 1.24); f.rotation_euler.x = math.radians(-6); cupface(f, 'happy', 1.05)
    v, fa = lathe([(1.36, 0.), (.7, 0.), (1e-3, 0.)], 96); o = obj('tea', v, fa, teamat()); o.parent = e; o.location.z = 1.75
    for x, y in ((-.55, .2), (.1, .55), (.6, -.05), (-.05, -.3), (.55, .65)): blob((x, y, 1.8), (.3, .3, .26), pearlm, e)
    for mood, at, r in (('joy', (-2.0, -.9, .25), .5), ('wink', (1.95, -1.05, .2), .45), ('wow', (2.1, .7, .2), .38)): pearlmodel(mood, at, r)
    pearls([(-1.9, 1.0), (-2.4, .3), (1.2, -2.0)], .28)
    o = obj('ground', [(-30, -30, -1.25), (30, -30, -1.25), (30, 30, -1.25), (-30, 30, -1.25)], [(0, 1, 2, 3)], Mat('g')); o.is_shadow_catcher = True
    aim((0, .05, .25), math.radians(40), 30, 6.9); cam.dof.use_dof = False
    setup(.5 if quick else 1., 32 if quick else 80, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render('menu-boba')

def pack():
    from PIL import Image, ImageFilter, ImageDraw
    O = os.path.join(HERE, 'out'); P = os.path.join(HERE, '..', 'public', 'art'); UW, UH = 1350, 2300
    im = lambda n, m='RGBA': Image.open(f'{O}/{n}.png').convert(m)
    def save(i, n, q=82): i.save(f'{P}/{n}.webp', quality=q, method=6)
    c = im('boba-table', 'RGB'); wd, ht = c.size
    x = (np.arange(wd) + .5) / wd * UW - UW / 2; y = (np.arange(ht) + .5) / ht * UH - UH / 2; X, Y = np.meshgrid(x, y)
    v = 1 - .42 * np.clip((np.hypot(X, Y * .72) - 420) / 520, 0, 1) ** 1.3
    rgba = np.dstack([np.asarray(c, float) * v[..., None], 255 * np.clip((UW / 2 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8')
    save(Image.fromarray(rgba, 'RGBA'), 'boba-table', 66)
    save(c.crop((0, (ht - wd) // 2, wd, (ht + wd) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'boba-table-far')
    def clean(i):
        # A shadow catcher leaves a faint haze to the corners.
        a = np.asarray(i).copy(); a[..., 3] = np.where(a[..., 3] < 5, 0, a[..., 3]); return Image.fromarray(a, 'RGBA')
    def soft(i):
        # Fades the shadow out before the edge of its picture, so no square shows.
        a = np.asarray(clean(i)).astype(float); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w]
        f = np.clip((1 - np.hypot((X - w / 2) / (w / 2), (Y - h / 2) / (h / 2))) / .3, 0, 1); f = f * f * (3 - 2 * f)
        a[..., 3] *= f + (1 - f) * np.clip((a[..., 3] / 255 - .6) / .3, 0, 1)
        return Image.fromarray(a.round().astype('uint8'), 'RGBA')
    save(soft(im('boba-bowl')), 'boba-bowl', 82)
    # Open the cup's mouth: the game draws the inside of it, and the tea in it, behind.
    cp = im('boba-cup'); k = cp.width / 500
    hole = Image.new('L', (cp.width * 4, cp.height * 4), 0)
    cx, cy, rx = 250, 280 - H * 100 * math.cos(ELEV), (R1 - .135) * 100; ry = rx * math.sin(ELEV)
    ImageDraw.Draw(hole).ellipse([(cx - rx) * k * 4, (cy - ry) * k * 4, (cx + rx) * k * 4, (cy + ry) * k * 4], fill=255)
    a = np.asarray(cp).copy(); a[..., 3] = (a[..., 3] * (1 - np.asarray(hole.resize(cp.size, Image.LANCZOS), float) / 255)).astype('uint8')
    save(clean(Image.fromarray(a, 'RGBA')), 'boba-cup', 90)
    for n in ['face-happy', 'face-worried', 'face-scared', 'face-bye', 'jug', 'pearl-plain', 'pearl-joy', 'pearl-wink', 'pearl-wow']: save(clean(im('boba-' + n)), 'boba-' + n, 90)
    save(soft(im('menu-boba')), 'menu-boba', 88)
    got = {f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P)) if 'boba' in f}; print(got, sum(got.values()), 'KB')

for n in ALL:
    if n in want: (pearlshots if n == 'pearls' else globals()[n])()
