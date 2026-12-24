"""The cats on the Memory Match cards. cats.py [quick] [names] renders mem-<name> and mem-back, seen from the front, and cats.py knit the blanket they are dealt on."""
import sys; ARGS = sys.argv[1:]; quick = 'quick' in ARGS; sys.argv[1:] = ['none']
from sushi import *
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
area((-3.5, -6, 5.5), (0, 0, 1), 3., '#fff2e0', 560); area((5, -4.5, 2.), (0, 0, 1), 3., '#ffd9c0', 200); area((-3.5, 4.5, 4), (0, 0, 1.2), 2.4, '#ffc4e4', 620); area((4, 4.5, 3), (0, 0, 1), 2.4, '#ffe0a0', 520)
w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#fff0ea'); w.node_tree.nodes['Background'].inputs[1].default_value = .75

lin = lambda h: np.array(srgb(h)[:3], np.float32)
step = lambda v, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((v - lo) / (hi - lo), 0, 1))
def over(c, h, a): a = np.clip(a, 0, 1)[:, None]; return c * (1 - a) + lin(h) * a
inside = lambda x, z, cx, cz, rx, rz, s=.10: 1 - step(np.hypot((x - cx) / rx, (z - cz) / rz), 1 - s, 1 + s)

coatfur = Mat('coatfur', rough=.45, coat=.3, sss=.22, sss_r=(1, .7, .5), coat_rough=.25)
_a = coatfur.add('ShaderNodeAttribute', attribute_name='Fur'); coatfur.color(_a.outputs['Color'])
def furry(fn, lo, hi, paint, e, res=.012, smooth=4):
    """A solid painted by paint(x, y, z), a colour for every point on it."""
    o = solid('fur', fn, lo, hi, coatfur, res, e, smooth); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v)
    c = paint(*v.reshape(-1, 3).T); a = o.data.color_attributes.new('Fur', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.hstack([c, np.ones((len(c), 1), np.float32)]).astype(np.float32).ravel()); return o
flat = lambda h: lambda x, y, z: np.tile(lin(h), (len(x), 1))

EARS = dict(point=((.55, .05, 1.62), (.76, .06, 2.06), .27, .06), big=((.62, .05, 1.52), (1.02, .02, 2.16), .36, .09), small=((.60, .05, 1.60), (.76, .05, 1.88), .24, .11), fold=((.50, .0, 1.66), (.60, .0, 1.76), .22, .16))
def head_of(ear='point', wide=.98, tall=.76, fluff=0., cheeks=0., wrinkle=0.):
    a, b, r0, r1 = EARS[ear]
    def f(x, y, z):
        ax = np.abs(x); s = ell(x, y, z, (0, 0, 1.18), (wide, .80, tall))
        if cheeks: s = smin(s, ell(ax, y, z, (.52, -.12, .92), (.52, .52, .44)), .15)
        if fluff:      # Tufts all round, left off the face.
            t = np.arctan2(z - 1.1, x); s = s - fluff * np.abs(np.sin(t * 7 + .4)) ** .8 * step(np.hypot(x / wide, (z - 1.18) / tall), .62, .98)
        s = smin(s, capsule(ax, y, z, a, b, r0, r1), .08)
        s = smin(s, ell(ax, y, z, (.17, -.66, .98), (.24, .22, .17)), .07)
        if wrinkle: s = s + wrinkle * np.exp(-((np.sin((z - .06 * np.cos(x * 5)) * 26)) / .45) ** 2) * step(z, 1.46, 1.54) * (1 - step(ax, .36, .52)) * (y < 0)
        return s
    return f
def on(f, x, z):
    y = np.linspace(-1.5, .3, 1801); return float(y[np.argmax(f(np.full_like(y, x), y, np.full_like(y, z)) < 0)])

def disc(e, f, x, z, dx, dz, size, mat, out):
    """Laid on the skin at x, z and turned to face the way it does; dx, dz and out are from there."""
    g = (on(f, x + .08, z) - on(f, x - .08, z)) / .16; a = math.atan(g) * .8; at = Vector((x, on(f, x, z), z)) + Vector((dx * math.cos(a), dx * math.sin(a), dz)) + out * Vector((math.sin(a), -math.cos(a), 0))
    return blob(at, size, mat, e, (0, 0, a))

def tabby(base, dark, muzzle=None):
    def p(x, y, z):
        ax = np.abs(x); c = np.tile(lin(base), (len(x), 1)); k = np.zeros(len(x))
        for cx, lo, r in ((0, 1.46, .055), (.23, 1.52, .05)): k = np.maximum(k, (1 - step(np.abs(ax - cx - .10 * (z - 1.5) * (cx > 0)), r * .7, r * 1.3)) * step(z, lo, lo + .04) * (y < .5))
        for cz in (1.24, 1.03, .82): t = np.clip((ax - .66) / .3, 0, 1); k = np.maximum(k, (1 - step(np.abs(z - cz - .15 * (ax - .66)) - .065 * t, -.016, .016)) * (ax > .66))
        c = over(c, dark, k)
        if muzzle: c = over(c, muzzle, inside(ax, z, .10, .88, .34, .24) * (y < 0))
        return c
    return p
def ragdoll(x, y, z):      # Dark ears and a soft grey-brown mask, parted by a white upside-down V.
    ax = np.abs(x); c = np.tile(lin('#fffaf0'), (len(x), 1)); front = y < .1
    c = over(c, '#8d7468', inside(ax, z, .46, 1.36, .44, .44, .30) * front); c = over(c, '#5f4a44', step(z + .30 * ax, 1.90, 2.04))
    return over(c, '#fffdf8', (1 - step(ax - .06 - .62 * np.clip(1.62 - z, 0, 1), -.05, .05)) * (z < 1.66) * front)
def patches(x, y, z):
    c = np.tile(lin('#fffaf2'), (len(x), 1)); c = over(c, '#ff9a3c', inside(x, z, .66, 1.62, .52, .56) * (y < .4)); return over(c, '#3a2a30', inside(x, z, -.72, 1.72, .46, .50) * (y < .4))
def tux(x, y, z):
    c = np.tile(lin('#26222e'), (len(x), 1)); blaze = inside(np.abs(x), z, 0, .86, .44, .32) + (1 - step(np.abs(x) - .20 * np.clip((1.62 - z) / .6, 0, 1), -.03, .03)) * (z > .9) * (z < 1.62)
    return over(c, '#fffaf2', blaze * (y < 0))
def leopard(x, y, z):
    c = np.tile(lin('#f7b04a'), (len(x), 1)); r = random.Random(5); pts = []
    while len(pts) < 34:
        q = (r.uniform(-1, 1), r.uniform(.6, 1.95))
        if (abs(q[0]) > .64 or q[1] > 1.52) and all(math.hypot(q[0] - a, q[1] - b) > .185 for a, b in pts): pts.append(q)
    for a, b in pts:
        t = np.arctan2(z - b, x - a); d = np.hypot(x - a, z - b); s = r.uniform(.8, 1.1); ring = (1 - step(np.abs(d - .062 * s), .020, .030)) * (np.sin(t * 1. + a * 9) > -.75)
        c = over(over(c, '#d9791f', (1 - step(d, .05, .06)) * (y < .3)), '#4a2412', ring * (y < .3))
    return over(c, '#fff3dc', inside(np.abs(x), z, .10, .88, .34, .24) * (y < 0))
def shade(top, low): return lambda x, y, z: over(np.tile(lin(low), (len(x), 1)), top, step(z, .6, 1.7))

red, gold, bell = Mat('red', '#e8304a', rough=.4, coat=.5), Mat('gold', '#f4c04a', rough=.2, metal=1.), Mat('dark', '#1d1822', rough=.35, coat=.6)
tongue = Mat('blep', '#ff6f8b', rough=.35, coat=.6, sss=.3); fang = Mat('fang', '#fffaf0', rough=.15, coat=1.); lashes = ink
IRIS = {}
def iris(h):
    if h not in IRIS: IRIS[h] = Mat('i' + h, h, rough=.1, coat=1., emit=h, power=.25)
    return IRIS[h]

def cat(paint, eyes='dot', mouth='w', body=None, paws=None, eye='#2a1420', nose=pink, whisk=ink, extra=None, blushy=True, mask=False, line=ink, **shape):
    e = empty('cat', (0, 0, 0)); f = head_of(**shape); furry(f, (-1.5, -1.15, .2), (1.5, 1.05, 2.42), paint, e)
    ear = shape.get('ear', 'point'); a, b, r0, r1 = EARS[ear]
    if ear != 'fold':
        x, z = a[0] * .56 + b[0] * .44, a[2] * .56 + b[2] * .44
        for s in (-1, 1): blob((s * x, on(f, x, z) + .030, z), (r0 * .40, .05, r0 * .72), pink, e, (.05, s * math.atan2(b[0] - a[0], b[2] - a[2]), 0))
    furry(lambda x, y, z: ell(x, y, z, (0, .12, -.25), (.90, .72, .95)), (-1.2, -1., -1.3), (1.2, 1.2, .9), body or paint, e, .014)
    for s in (-1, 1):
        furry(lambda x, y, z: ell(x, y, z, (s * .50, -.80, .14), (.25, .24, .20)), (s * .50 - .4, -1.2, -.2), (s * .50 + .4, -.4, .5), paws or body or paint, e, .018)
        for t in (-.075, .075): tube([(s * .50 + t, -1.035, .17), (s * .50 + t, -1.03, .08), (s * .50 + t, -1., .02)], .013, line, e)
    if mask: solid('mask', lambda x, y, z: smax(f(x, y, z) - .035, np.abs(z - 1.24) - .23 + .10 * np.exp(-(x / .16) ** 2), .03), (-1.2, -1.1, .8), (1.2, 1.05, 1.7), bell, .016, e)
    up = .03 if mask else 0.
    q = lambda x, z, out=0.: (x, on(f, x, z) - out - up, z)
    G, Z = .39, 1.23
    for s in (-1, 1):
        k = eyes[s > 0] if isinstance(eyes, tuple) else eyes; arc = lambda *p: tube([q(s * G + s * dx, Z + dz, .02) for dx, dz in p], .034, line, e)
        if k == 'happy': arc((-.16, -.05), (-.09, .10), (.09, .10), (.16, -.05))
        elif k == 'sleep': arc((-.16, .04), (-.09, -.08), (.09, -.08), (.16, .04))
        elif k == 'yum': arc((-.16, .09), (.12, .02), (.12, .0), (-.16, -.07))
        else:
            big = 1.22 if k == 'huge' else 1.; d = lambda dx, dz, size, mat, out: disc(e, f, s * G, Z, dx, dz, size, mat, out + up)
            if mask: d(0, 0, (.19, .05, .165), white, .0); d(.055, 0, (.085, .03, .10), ink, .045); d(.025, .045, (.03, .012, .035), white, .072); continue
            if eye == '#2a1420': d(0, 0, (.145, .06, .175), ink, .0)
            else: d(0, 0, (.205 * big, .06, .215 * big), ink, -.012); d(0, 0, (.180 * big, .055, .190 * big), iris(eye), .012); d(-s * .015, 0, (.066 if k == 'slit' else .108 * big, .03, .145 * big), ink, .050)
            d(-.055 * big, .07 * big, (.052 * big, .02, .058 * big), white, .072); d(.055, -.07, (.024, .012, .028), white, .072)
            if k == 'grump': tube([q(s * (G + .24), Z + .27, .03), q(s * G, Z + .19, .07), q(s * (G - .22), Z + .07, .08)], .05, line, e)
            if k == 'slit': tube([q(s * (G + .23), Z + .26, .03), q(s * G, Z + .22, .07), q(s * (G - .20), Z + .13, .08)], .040, line, e)
            if k == 'lazy': solid('lid', lambda x, y, z: smax(ell(x, y, z, q(s * G, Z, .0), (.235, .13, .235)), Z + .03 - z, .02), (s * G - .3, -1.2, Z - .1), (s * G + .3, -.3, Z + .3), LID[0], .012, e)
            if k == 'worry': tube([q(s * (G + .20), Z + .26, .02), q(s * G, Z + .33, .02), q(s * (G - .16), Z + .37, .02)], .032, line, e)
    blob(q(0, 1.07, .0), (.075, .045, .052), nose, e)
    if mouth in ('w', 'blep', 'fangs'):
        for s in (-1, 1): tube([q(0, 1.02, .012), q(s * .06, .92, .012), q(s * .16, .92, .012), q(s * .23, 1.0, .012)], .022, line, e)
        if mouth == 'blep': blob(q(0, .875, .0), (.085, .055, .10), tongue, e)
        if mouth == 'fangs':
            for s in (-1, 1): blob(q(s * .125, .885, .01), (.034, .03, .07), fang, e)
    elif mouth == 'grin': blob(q(0, .885, -.02), (.19, .07, .135), mouthm, e); blob(q(0, .84, .035), (.11, .04, .07), tongue, e)
    elif mouth == 'frown': tube([q(-.15, .86, .015), q(-.07, .945, .015), q(.07, .945, .015), q(.15, .86, .015)], .024, line, e)
    elif mouth == 'smirk': tube([q(-.14, .93, .015), q(0, .89, .015), q(.14, .92, .015), q(.25, 1.02, .015)], .024, line, e)
    if blushy:
        for s in (-1, 1): blob(q(s * .68, 1.0, -.01), (.115, .035, .07), blush, e, (0, 0, s * .6))
    if whisk:
        for s in (-1, 1):
            for dz in (.06, -.05): tube([q(s * .62, 1.03 + dz, .01), (s * .88, on(f, .62, 1.0) - .04, 1.05 + dz * 1.8), (s * 1.10, on(f, .62, 1.) + .02, 1.05 + dz * 2.8)], .011, whisk, e)
    if extra: extra(e, f, q)
    return e
LID = [None]

def collar(e, mat, ding=True):
    tube([(.73 * math.cos(a), .12 + .58 * math.sin(a), .34) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .07, mat, e, True)
    if ding: blob((0, -.58, .25), (.13, .12, .13), gold, e); tube([(-.07, -.695, .23), (.07, -.695, .23)], .016, ink, e)
def bow(e, f, q):
    blob((0, -.92, .43), (.085, .08, .09), red, e)
    for s in (-1, 1): solid('bow', lambda x, y, z: smax(ell(x, y, z, (s * .24, -.88, .43), (.24, .09, .24)), np.abs(z - .43) - .05 - .55 * np.abs(x), .04), (s * .24 - .3, -1.1, .1), (s * .24 + .3, -.7, .8), red, .015, e)
def crown(e, f, q):
    c = empty('crown', (0, -.16, 1.97)); c.parent = e; c.rotation_euler = (.12, 0, 0); R = .30
    v, fc = lathe([(R, 0), (R * 1.03, .12), (R * .93, .12), (R * .92, -.12), (R, -.12), (R, 0)], 48); obj('band', v, fc, gold, None).parent = c
    for i in range(7):
        a = -math.pi / 2 + i * 2 * math.pi / 7; x, y = R * math.cos(a), R * math.sin(a)
        v, fc = lathe([(.115, 0), (.09, .09), (.045, .19), (1e-3, .25)], 20); p = obj('tip', v, fc, gold); p.location = (x, y, .07); p.parent = c; blob((x * 1.02, y * 1.02, .33), (.045,) * 3, red, c)
def flaps(e, f, q):      # Ears folded down over the brow.
    for s in (-1, 1):
        t = lambda x, y, z: smax(ell(s * x, y, z, (.56, -.40, 1.66), (.27, .17, .25)), (1.44 - z) * .8 + np.abs(s * x - .60) * .9 - .05, .05)
        furry(t, (s * .56 - .4, -.8, 1.3), (s * .56 + .4, .1, 2.), shade('#f0b46a', '#e39a4c'), e, .012)
def flower(e, f, q):
    m = Mat('petal2', '#ff5fa2', rough=.4, coat=.4, sss=.3); at = Vector((.50, -.66, 1.72))
    for i in range(5): a = i * 2 * math.pi / 5 + .3; blob(at + Vector((.13 * math.cos(a), 0, .13 * math.sin(a))), (.105, .05, .105), m, e)
    blob(at + Vector((0, -.05, 0)), (.07, .05, .07), gold, e)
def shake(e, f, q):      # A tall strawberry milkshake, hugged to one side: cream, a cherry and a striped straw.
    pink_shake = Mat('shake', '#ff5c8a', rough=.12, coat=1., sss=.25, sss_r=(1, .4, .4), emit='#ff3d74', power=.12)
    clear = Mat('clear', '#f4ffff', rough=.05, coat=1., emit='#ffffff', power=.3); cream = Mat('cream', '#fffaf0', rough=.4, coat=.3, sss=.3, emit='#fff6e8', power=.08)
    cherry = Mat('cherry', '#e0102f', rough=.08, coat=1.); stripe = [Mat('straw' + h, h, rough=.25, coat=.8) for h in ('#e8203c', '#ffffff')]
    g = empty('shake', (.66, -1.24, -.14)); g.parent = e; g.rotation_euler = (0, .07, 0)
    for prof, m in (([(1e-3, 0), (.25, 0), (.24, .05), (.09, .09), (.08, .17), (1e-3, .18)], clear), ([(1e-3, .16), (.13, .17), (.20, .34), (.33, .98), (1e-3, .99)], pink_shake), ([(.325, .95), (.37, 1.04), (.35, 1.065), (.31, 1.0)], clear)): v, fc = lathe(prof, 56); obj('m', v, fc, m).parent = g
    for x, z in ((-.10, .42), (-.14, .62), (-.17, .82)): blob((x, -.20 - .10 * (z - .4), z), (.022, .014, .085), clear, g)      # A shine down the glass.
    for z, r, fat in ((1.06, .25, .105), (1.19, .165, .09), (1.30, .085, .072)): tube([(r * math.cos(a), r * math.sin(a), z + .025 * a / math.pi) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], fat, cream, g, True)
    blob((0, 0, 1.12), (.22, .22, .17), cream, g); blob((0, 0, 1.38), (.085, .085, .11), cream, g)
    blob((-.06, -.05, 1.52), (.125, .12, .115), cherry, g); blob((-.10, -.155, 1.555), (.032, .018, .024), white, g); tube([(-.06, -.05, 1.62), (-.10, -.05, 1.76), (-.19, -.05, 1.83)], .016, Mat('stalk', '#4f8f2a', rough=.4), g)
    a, b = Vector((.12, 0, .96)), Vector((.50, -.02, 2.14))
    for i in range(9): tube([a.lerp(b, i / 9), a.lerp(b, (i + .5) / 9), a.lerp(b, (i + 1) / 9)], .068, stripe[i % 2], g)
def coin(e, f, q):
    v, fc = lathe([(1e-3, .05), (.21, .05), (.23, .075), (.27, .07), (.28, .0), (.27, -.05), (1e-3, -.05)], 64); o = obj('coin', v, fc, gold); o.location = (.62, -1.10, .36); o.rotation_euler = (math.radians(84), 0, .12); o.parent = e
    # A paw print stamped on it.
    blob((.62, -1.165, .32), (.085, .02, .07), Mat('stamp', '#b97a14', rough=.3, metal=.6), e)
    for x, z in ((-.11, .40), (-.04, .46), (.04, .46), (.11, .40)): blob((.62 + x, -1.165, z), (.032, .02, .04), bpy_stamp(), e)
def bpy_stamp(_m=[]):
    if not _m: _m.append(Mat('stamp2', '#b97a14', rough=.3, metal=.6))
    return _m[0]
def jersey(x, y, z): c = np.tile(lin('#fffaf2'), (len(x), 1)); return over(c, '#1f1b26', step(np.sin((z + .12 * x * x) * 24), -.3, .3))
def bib(base): return lambda x, y, z: over(np.tile(lin(base), (len(x), 1)), '#fffaf2', inside(x, z, 0, .1, .42, .75) * (y < 0))
def lid(h): LID[0] = Mat('lid' + h, h, rough=.45, coat=.3)
pale = Mat('pale', '#efe6f2', rough=.4)

def ginger(): return cat(tabby('#ff9d3f', '#e0661a', '#fff3e0'), 'happy', 'grin', body=flat('#ff9d3f'), paws=flat('#fff3e0'), extra=lambda e, f, q: None)
def void(): return cat(flat('#121013'), 'huge', 'w', eye='#ffd83a', nose=Mat('n', '#5a4a66', rough=.3), whisk=pale, blushy=False, line=pale)
def rag(): return cat(ragdoll, 'huge', 'w', body=flat('#fffaf0'), eye='#3fa4ff', fluff=.06, cheeks=1., wide=.92)
def calico(): return cat(patches, ('happy', 'dot'), 'blep', body=flat('#fffaf2'), extra=lambda e, f, q: collar(e, red))
def tuxedo(): lid('#26222e'); return cat(tux, 'lazy', 'smirk', body=bib('#26222e'), paws=flat('#fffaf2'), eye='#8fe04a', extra=bow, whisk=pale, blushy=False)
def blue(): return cat(shade('#8fa3c0', '#7288aa'), 'dot', 'w', body=flat('#7288aa'), eye='#ff9a2e', ear='small', wide=1.02, cheeks=1., nose=Mat('n', '#4d5d7a', rough=.3), extra=lambda e, f, q: collar(e, Mat('teal', '#ffd23f', rough=.4, coat=.5)))
def sphynx(): return cat(shade('#ffc4b4', '#f7a898'), 'worry', 'frown', ear='big', wide=.88, wrinkle=.035, eye='#5fd6c8', whisk=None)
def persian(): return cat(flat('#fffdf8'), 'grump', 'frown', ear='small', fluff=.09, cheeks=1., wide=.94, eye='#ff8a3c', extra=crown)
def bengal(): return cat(leopard, 'slit', 'fangs', body=flat('#f7b04a'), paws=flat('#fff3dc'), eye='#5fd34a')
def fold(): return cat(shade('#fff0d2', '#ffe0ae'), 'sleep', 'w', ear='fold', cheeks=1., extra=flaps)
def milkshake(): return cat(tabby('#c99a7a', '#8a5a40', '#fff6e8'), 'yum', 'grin', body=bib('#c99a7a'), paws=flat('#fff6e8'), extra=shake)
def thief(): return cat(tabby('#a9a4b4', '#6d6779', '#fffaf2'), 'dot', 'smirk', body=jersey, paws=flat('#a9a4b4'), mask=True, extra=coin, blushy=False)
CATS = [ginger, void, rag, calico, tuxedo, blue, sphynx, persian, bengal, fold, milkshake, thief]

def back():
    e = empty('paw', (0, 0, 0)); m = Mat('pad', '#ffb3c4', rough=.3, coat=.8, sss=.3, sss_r=(1, .5, .5))
    solid('pad', lambda x, y, z: smin(ell(x, y, z, (0, 0, .72), (.40, .20, .32)), ell(np.abs(x), y, z, (.26, 0, .55), (.27, .19, .23)), .12), (-.8, -.4, .1), (.8, .4, 1.3), m, .015, e)
    for x, z, t in ((-.66, 1.06, -.45), (-.25, 1.40, -.12), (.25, 1.40, .12), (.66, 1.06, .45)): blob((x, 0, z), (.19, .17, .26), m, e, (0, t, 0))
    return e
def knit():
    for o in list(col.objects):
        if o is not C: bpy.data.objects.remove(o)
    lights(); wool = [Mat('wool' + h, h, rough=.9, sss=.1) for h in ('#2f9c98', '#2b9290', '#35a5a0')]; r = random.Random(3)
    for m in wool: m.b.inputs['Sheen Weight'].default_value = .5; m.bump(tex(m, 'ShaderNodeTexNoise', m.xyz()[1], 14.), .35, .03)
    first = {m: blob((0, 0, -9), (1, 1, 1), m, None) for m in wool}; CW, RH = .46, .36
    for i in range(-15, 16):
        for j in range(-32, 33):
            for s in (-1, 1): o = bpy.data.objects.new('v', first[r.choice(wool)].data); col.objects.link(o); o.location = (i * CW + s * CW * .24, j * RH, r.uniform(-.01, .01)); o.scale = (.125, .29, .12); o.rotation_euler = (.16, 0, -s * .50)
    obj('under', [(-9, -14, -.06), (9, -14, -.06), (9, 14, -.06), (-9, 14, -.06)], [(0, 1, 2, 3)], Mat('under', '#1b6664', rough=1.))
    aim((0, 0, 0), math.radians(89.9), 16, 9.5); cam.dof.use_dof = False; setup(1.2, 64); S.view_settings.exposure = 0; render('knit')
if __name__ == '__main__' and 'knit' in ARGS: knit()
elif __name__ == '__main__':
    S.view_settings.exposure = 0; want = [a for a in ARGS if a != 'quick']
    for fn in CATS + [back]:
        if want and fn.__name__ not in want: continue
        fn(); aim((0, 0, .95), math.radians(7), 14, 3.0); cam.dof.use_dof = False
        setup(.6 if quick else 1.2, 32 if quick else 128, True, (-400, -500, 400, 500)); S.view_settings.exposure = .12; render('mem-' + fn.__name__)
        for o in list(col.objects):
            if o is not C and o.type != 'LIGHT': bpy.data.objects.remove(o)
