"""Piranha Roulette. piranha.py pool|ducks|fish|menu [quick], then piranha.py pack. 100 game units are 1 here."""
import sys, os
job = sys.argv[1]; quick = 'quick' in sys.argv; sys.argv[1:] = ['none']
HERE = os.path.dirname(os.path.abspath(__file__))

# name, body, second colour, pattern
DUCKS = [('yellow', '#ffd21f', None, None), ('pink', '#ff6fb0', None, None), ('mint', '#7ff0c4', None, None), ('blue', '#3f7dff', None, None),
         ('purple', '#9a5cf0', None, None), ('orange', '#ff8a1e', None, None), ('stripy', '#ff3d4f', '#fff6ee', 'stripes'),
         ('spotty', '#fff8ee', '#ff4f8b', 'spots'), ('lime', '#9be02a', None, None), ('ninja', '#2b2440', '#ff3d4f', 'band')]
POSES = ('swim0', 'swim1', 'sweet', 'chomp', 'full')

def pack():
    import numpy as np
    from PIL import Image, ImageFilter
    O = os.path.join(HERE, 'out'); P = os.path.join(HERE, '..', 'public', 'art')
    save = lambda i, n, q: i.save(f'{P}/{n}.webp', quality=q, method=6)
    im = lambda n, m='RGBA': Image.open(f'{O}/{n}.png').convert(m)
    def soft(t):
        """Fades the shadow out before the edge of its picture, so no square shows."""
        a = np.asarray(t).astype(float); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w]
        far = np.hypot((X - w / 2) / (w / 2), (Y - h / 2) / (h / 2)); f = np.clip((1 - far) / .34, 0, 1); f = f * f * (3 - 2 * f)
        k = a[..., 3] / 255; a[..., 3] *= f + (1 - f) * np.clip((k - .6) / .3, 0, 1)
        return Image.fromarray(a.round().astype('uint8'), 'RGBA')
    # The pool, see-through at the sides where only a wide window ever shows, and its blurred copy.
    c = im('piranha-pool', 'RGB'); w, h = c.size; x = (np.arange(w) + .5) / w * 1350 - 675; X = np.tile(x, (h, 1))
    save(Image.fromarray(np.dstack([np.asarray(c), 255 * np.clip((675 - np.abs(X)) / 100, 0, 1)]).astype('uint8'), 'RGBA'), 'piranha-pool', 66)
    save(c.crop((0, (h - w) // 2, w, (h + w) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(6)), 'piranha-pool-far', 80)
    for n, *_ in DUCKS:
        for m in ('happy', 'scared'): save(soft(im(f'piranha-duck-{n}-{m}')), f'piranha-duck-{n}-{m}', 76)
    for p in POSES: save(soft(im(f'piranha-{p}')), f'piranha-{p}', 86)
    save(soft(im('menu-piranha')), 'menu-piranha', 88)
    f = [f for f in os.listdir(P) if 'piranha' in f]; print(sum(os.path.getsize(f'{P}/{q}') for q in f) // 1024, 'KB in', len(f))

if job == 'pack': pack(); sys.exit()

from sushi import *
from shapes import smin, smax

def clear():
    for o in list(col.objects):
        if o is not C and o.type != 'LIGHT': bpy.data.objects.remove(o)
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
def sky(color, k):
    n = w.node_tree.nodes['Background']; n.inputs[0].default_value = srgb(color); n.inputs[1].default_value = k
def shot(name, across, scale, spp, tilt=89.9, look=(0, 0, 0)):
    aim(look, math.radians(tilt), 16, across); cam.dof.use_dof = False
    setup(scale, spp, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render(name)

# ---------- the floats: a swim ring to put a finger in, with a duck on it looking up at the player
def plastic(name, color, rough=.16): return Mat(name, color, rough=rough, coat=1., coat_rough=.04, sss=.15, sss_r=(1, .6, .4))
def duck(n, color, second, pattern, scared):
    e = empty('duck', (0, 0, 0)); skin_ = plastic('skin' + n, color)
    head = skin_
    if pattern == 'stripes':
        skin_ = plastic('stripe' + n, color); (x, y, z), _ = skin_.xyz()
        a = skin_.math('ARCTAN2', y, x); skin_.color(skin_.mix(skin_.math('GREATER_THAN', skin_.math('SINE', skin_.math('MULTIPLY', a, 10.)), 0.), color, second))
        head = plastic('hd' + n, '#ff6070')
    if pattern == 'spots':
        skin_ = plastic('dots' + n, color); _, co = skin_.xyz(); v = skin_.add('ShaderNodeTexVoronoi', i_Scale=3.4, i_Randomness=.55); skin_.link(co, v.inputs['Vector'])
        skin_.color(skin_.mix(skin_.math('LESS_THAN', v.outputs['Distance'], .34), color, second)); head = plastic('hd' + n, color)
    R, r = .95, .35
    v, f = lathe([(R + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)], 120); obj('ring', v, f, skin_, e)
    hy, hz, hr = 1.08, .50, .58
    blob((0, hy, hz), (hr, hr, hr), head, e); blob((0, .98, .18), (.45, .42, .34), head, e)
    for k in (-1, 1): blob((k * 1.20, -.22, .22), (.20, .46, .22), head, e, (0, k * .25, k * .28))
    for i, (px, sz) in enumerate(((0, .26), (-.14, .18), (.14, .18))): blob((px, -1.30 - sz * .2, .24), (sz * .55, sz, sz * .5), head, e, (-.45, 0, -px * 2.5))
    blob((.04, hy + .34, hz + .48), (.05, .13, .10), head, e, (-.6, 0, -.3)); blob((-.05, hy + .28, hz + .50), (.04, .09, .08), head, e, (-.4, 0, .4))
    def on(x, y, out=0.): return (x, y, hz + math.sqrt(max(.02, hr * hr - x * x - (y - hy) ** 2)) + out)
    bill = plastic('bill', '#ff8a12' if n != 'orange' else '#ffcf2a', .22)
    dark = n == 'ninja'
    if pattern == 'band':
        band = plastic('band', second, .5)
        tube([on(x, hy + .38 - .1 * x * x, .012) for x in np.linspace(-.40, .40, 9)], .065, band, e)
        for k in (-1, 1): blob((.50 + k * .05, hy + .42 + k * .14, hz + .22), (.17, .06, .05), band, e, (0, 0, k * .7))
    if scared:
        for k in (-1, 1):
            blob(on(k * .22, hy + .06, -.02), (.19, .20, .10), white, e); blob(on(k * .19, hy + .03, .075), (.07, .075, .045), ink, e); blob(on(k * .21, hy + .06, .115), (.024, .024, .014), white, e)
            tube([on(k * .42, hy + .22, .05), on(k * .26, hy + .34, .07), on(k * .08, hy + .36, .06)], .036, white if dark else ink, e)
        blob((0, hy - .46, hz + .40), (.25, .20, .08), bill, e); blob((0, hy - .42, hz + .47), (.16, .12, .045), ink, e); blob((0, hy - .46, hz + .49), (.09, .06, .035), mouthm, e)
        drop = plastic('sweat', '#8fe3ff', .05)
        blob((-.56, hy + .12, hz + .42), (.10, .11, .09), drop, e); blob((-.54, hy + .24, hz + .41), (.05, .11, .05), drop, e, (0, 0, .2))
    else:
        for k in (-1, 1):
            blob(on(k * .22, hy + .08, .0), (.115, .135, .07), white if dark else ink, e)
            if dark: blob(on(k * .215, hy + .06, .055), (.08, .095, .05), ink, e)
            blob(on(k * .25, hy + .13, .09), (.043, .048, .022), white, e); blob(on(k * .19, hy + .03, .085), (.018, .02, .012), white, e)
        blob((0, hy - .42, hz + .46), (.29, .19, .11), bill, e); tube([(-.24, hy - .37, hz + .545), (0, hy - .49, hz + .575), (.24, hy - .37, hz + .545)], .022, mouthm, e)
    for k in (-1, 1): blob(on(k * .39, hy - .14, -.012), (.11, .08, .05), blush, e)
    return e

# ---------- the piranha, facing -y
def piranha(mood, wag=0.):
    e = empty('fish', (0, 0, 0)); puff = mood == 'full'; swim = mood == 'swim'
    skin_ = Mat('scales', rough=.2, coat=1., sss=.2, sss_r=(1, .5, .3), coat_rough=.05); (x, y, z), co = skin_.xyz()
    base = skin_.ramp(skin_.math('MULTIPLY_ADD', z, .5, .5), [(.14, '#ffc53a'), (.30, '#ff5a2a'), (.48, '#ff6a50'), (.62, '#8a63e8'), (.86, '#4a46c8'), (1., '#3a36a8')])
    v = skin_.add('ShaderNodeTexVoronoi', i_Scale=6.5); skin_.link(co, v.inputs['Vector'])
    dots = skin_.math('MULTIPLY', skin_.math('LESS_THAN', v.outputs['Distance'], .22), skin_.math('GREATER_THAN', z, .22)); skin_.color(skin_.mix(skin_.math('MULTIPLY', dots, .75), base, '#b9e8ff'))
    fin = plastic('fin', '#ff7a1f', .3); lip = plastic('lip', '#ff8a4a', .25); tooth = Mat('tooth', '#fffaf0', rough=.12, coat=1.); tong = plastic('tong', '#ff6f8b', .3); gum = Mat('gum', '#5c0a24', rough=.35, coat=.5)
    def f(x, y, z):
        xx = x - wag * np.clip(y - .35, 0, 2) ** 2 * .55
        s = ell(x, y, z, (0, 0, 0), (1.08 if puff else 1.0, .92, .94))
        s = smin(s, capsule(xx, y, z, (0, .45, 0), (0, 1.38, .02), .60, .15), .22)
        if puff:
            for k in (-1, 1): s = smin(s, ell(x, y, z, (k * .66, -.50, -.20), (.50, .46, .44)), .12)
        return s
    solid('body', f, (-1.8, -1.3, -1.2), (1.8, 1.7, 1.2), skin_, .025, e, 3)
    def on(x, z, out=0.):
        y = np.linspace(-1.5, .3, 1801); return (x, float(y[np.argmax(f(np.full_like(y, x), y, np.full_like(y, z)) < 0)]) - out, z)
    bend = lambda y: wag * max(0, y - .35) ** 2 * .55
    for k in (-1, 1):   # Tail, top fin and two tiny side fins.
        if swim:    # Spread flat, to show from above.
            blob((bend(1.55) + k * .24, 1.62, .02), (.22, .46, .09), fin, e, (0, 0, -k * .55 - wag * .9))
            blob((k * 1.10, -.02, -.10), (.40, .30, .07), fin, e, (0, k * .2, k * (-.45 + wag * .6 * k)))
        else:
            blob((bend(1.62), 1.62, k * .26), (.07, .42, .25), fin, e, (k * .55, 0, -wag * .9))
            blob((k * 1.06, .06, -.30), (.28, .30, .07), fin, e, (0, k * .55, k * (.55 + wag * .5 * k)))
    for i, (y, h) in enumerate(((-.02, .30), (.26, .36), (.52, .27))): blob((0, y + .1, .80 + h * .35 - i * .05), (.06, .17, h), fin, e, (-.5, 0, 0))
    wide = mood in ('sweet', 'chomp')
    ez = .34 if mood == 'chomp' else .22
    for k in (-1, 1):
        ex = k * .43
        if puff:        # Shut with contentment.
            tube([on(ex - .24, .20, .04), on(ex - .12, .34, .05), on(ex, .39, .05), on(ex + .12, .34, .05), on(ex + .24, .20, .04)], .052, ink, e)
        else:
            a = on(ex, ez); at = lambda dx, dz, out: (ex + dx, a[1] - out, ez + dz)
            blob(at(0, 0, -.04), (.37, .24, .40), white, e)
            blob(at(-k * .03, -.01, .15), (.29, .10, .31) if wide else (.26, .10, .28), plastic('iris', '#2b4fa8', .08), e)
            blob(at(-k * .03, -.02, .21), (.22, .08, .24) if wide else (.18, .08, .20), ink, e)
            blob(at(-.11, .12, .28), (.095, .035, .105), white, e); blob(at(.08, -.12, .28), (.048, .022, .05), white, e)
            if mood == 'sweet': blob(at(.11, .09, .28), (.03, .018, .032), white, e); blob(at(-.10, -.11, .27), (.022, .015, .022), white, e)
        if mood == 'sweet': tube([on(k * .70, .62, .03), on(k * .52, .74, .05), on(k * .28, .76, .05)], .038, ink, e)
        blob(on(k * (.82 if puff else .74), -.16, .0), (.16, .07, .10), blush, e)
    def fang(x, y, z, h, r, down=False, lean=0.):
        v, fa = lathe([(r * (1 - t ** 1.6) + 1e-4, h * t) for t in np.linspace(0, 1, 10)], 24); o = obj('fang', v, fa, tooth, e); o.location = (x, y, z); o.rotation_euler = (math.pi if down else 0, lean, 0)
    if mood == 'chomp':
        m = on(0, -.34)
        blob((0, m[1] + .14, -.30), (.70, .28, .52), gum, e); blob((0, m[1] - .06, -.56), (.42, .14, .20), tong, e)
        tube([(.70 * math.cos(t), m[1] - .09 + .14 * math.cos(t) ** 2, -.30 + .52 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], .085, lip, e, True)
        for i, x in enumerate((-.44, -.22, 0, .22, .44)):
            fang(x, m[1] - .16 + .1 * x * x, .11 - .20 * x * x, .20, .09, True); fang(x, m[1] - .16 + .1 * x * x, -.71 + .20 * x * x, .19, .09)
    else:
        jy = -.80
        blob((0, jy, -.54), (.60, .42, .25), lip, e)        # The underbite.
        blob((0, on(0, -.30)[1] + .04, -.31), (.46, .12, .07), gum, e)
        for x, h in ((-.38, .16), (-.14, .20), (.14, .20), (.38, .16)): fang(x, jy - .30 + .5 * x * x, -.37 - .1 * x * x, h, .085, False, x * .25)
        if puff:
            blob(on(0, -.12, .02), (.12, .08, .11), gum, e); blob(on(0, -.12, .03), (.14, .05, .13), lip, e); blob(on(0, -.12, .07), (.085, .04, .08), gum, e)
            for x, t, c in ((.40, -.6, '#ffe14d'), (.52, -1.1, '#7fe0ff')): blob((x, jy - .28, -.34), (.07, .04, .26), plastic('feather', c, .35), e, (0, -t, 0))
        elif mood == 'sweet': tube([on(-.14, -.11, .03), on(0, -.18, .04), on(.14, -.11, .03)], .024, ink, e)
    return e

if job == 'ducks':
    area((-4, 4.5, 8.), (0, 0, 0), 3.4, '#fff4e0', 620); area((5, -3, 5), (0, 0, 0), 3., '#c8f4ff', 260); area((3, 6, 5), (0, 0, 0), 3., '#ffe0f0', 240); sky('#c4f4ff', .45)
    for n, c, second, pattern in DUCKS[:1 if quick else 99]:
        for m in ('happy', 'scared'):
            duck(n, c, second, pattern, m == 'scared'); ground(-.40); shot(f'piranha-duck-{n}-{m}', 3.8, .42, 24 if quick else 56); clear()

def fish_lamps():
    area((-3.5, -6, 5.), (0, 0, 0), 3., '#fff2dc', 520); area((5, -4, 1.5), (0, 0, 0), 2.6, '#a8ecff', 250); area((-3, 5, 4), (0, 0, .3), 2.4, '#ff9ad0', 520); area((4, 5, 2), (0, 0, 0), 2.4, '#ffd070', 420); sky('#bfeaff', .5)

if job == 'fish':
    fish_lamps()
    for p in POSES:
        e = piranha(p if not p.startswith('swim') else 'swim', {'swim0': -.45, 'swim1': .45}.get(p, 0.))
        if p.startswith('swim'):     # From above, nose to the top of the picture, the face tipped up to be seen.
            e.rotation_euler = (math.radians(-57), 0, math.pi)
            shot(f'piranha-{p}', 4.1, .34 if quick else .5, 24 if quick else 80)
        else: shot(f'piranha-{p}', 3.5, .34 if quick else .7, 24 if quick else 80, 7)
        clear()

if job == 'menu':
    fish_lamps(); area((-4, 1, 8.), (0, 0, 0), 3.4, '#fff4e0', 350)
    e = piranha('sweet'); e.location = (.05, -.45, .55); e.rotation_euler = (math.radians(-12), math.radians(-5), math.radians(8)); e.scale = (1.0,) * 3
    for n, x, y, turn, s in ((0, -1.78, .05, .42, .92), (1, 1.82, -.05, -.42, .92)):
        d = duck(*DUCKS[n], n == 1); d.location = (x, y, -.45); d.scale = (s,) * 3; d.rotation_euler = (math.radians(30), 0, math.pi * 0 + turn)
    water = Mat('pond', '#2fd0dc', rough=.08, coat=1.)
    v, f = lathe([(1e-3, -.62), (2.7, -.62), (2.92, -.70), (2.95, -.84), (1e-3, -.9)], 120, .80); obj('pond', v, f, water)
    foam = Mat('foam', '#eaffff', rough=.3, coat=.6)
    for k in (1.0, ):
        tube([(1.55 * math.cos(t), -.55 + 1.05 * math.sin(t), -.61) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .045, foam, empty('r', (0, 0, 0)), True)
    ground(-.95); shot('menu-piranha', 6.5, .5 if quick else 1., 32 if quick else 96, 34, (0, .05, .1))

if job == 'pool':
    R = random.Random(11)
    area((-7, 9, 13), (0, 0, 0), 5., '#fff2d0', 2700); area((9, -7, 8), (0, 0, 0), 4., '#aef4ff', 800); area((8, 10, 7), (0, 0, 0), 4., '#ffd9b0', 600); sky('#bff2ff', .55)
    m = Mat('floor', rough=.55, coat=.1); (x, y, _), co = m.xyz()
    def noise(scale, detail=3.):
        n = m.add('ShaderNodeTexNoise', i_Scale=scale, i_Detail=detail); m.link(co, n.inputs['Vector']); return n
    wob = noise(.55)
    deep = m.ramp(noise(.32).outputs[0], [(.35, '#047fb4'), (.5, '#0a9cc4'), (.68, '#17bcc6')])
    # Shallow and sandy round the edges, further out than anyone plays.
    far = m.math('ADD', m.math('POWER', m.math('DIVIDE', x, 6.), 4.), m.math('POWER', m.math('DIVIDE', y, 8.6), 4.))
    far = m.math('ADD', m.math('POWER', far, .25), m.math('MULTIPLY', m.math('SUBTRACT', wob.outputs[0], .5), .55))
    base = m.mix(m.ramp(far, [(.62, '#000000'), (.92, '#ffffff')]), deep, '#4fd6bc')
    base = m.mix(m.ramp(far, [(.92, '#000000'), (1.06, '#ffffff')]), base, m.ramp(noise(9.).outputs[0], [(.35, '#e9bd72'), (.65, '#f8d894')]))
    def net(scale, thin, shift):
        d = noise(1.1, 1.); add = m.add('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); m.link(d.outputs['Color'], add.inputs[0]); add.inputs[1].default_value = (.95, .95, 0); m.link(co, add.inputs[2])
        move = m.add('ShaderNodeVectorMath', operation='ADD'); m.link(add.outputs[0], move.inputs[0]); move.inputs[1].default_value = (shift, shift * .7, 0)
        v = m.add('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i_Scale=scale); v.voronoi_dimensions = '2D'; m.link(move.outputs[0], v.inputs['Vector'])
        return m.ramp(v.outputs['Distance'], [(0., '#ffffff'), (thin, '#000000')])
    light = m.math('ADD', m.math('MULTIPLY', net(.85, .10, 0.), .42), m.math('MULTIPLY', net(1.5, .08, 3.3), .15))
    c = m.mix(light, base, '#b4f6ec'); m.color(c)
    m.link(c, m.b.inputs['Emission Color']); m.b.inputs['Emission Strength'].default_value = .08
    g = np.linspace(-13, 13, 60); X, Y = np.meshgrid(g, g)
    obj('floor', np.c_[X.ravel(), Y.ravel(), 0 * X.ravel()], [(j * 60 + i, j * 60 + i + 1, (j + 1) * 60 + i + 1, (j + 1) * 60 + i) for j in range(59) for i in range(59)], m)

    stones = [Mat('p' + c, c, rough=.3, coat=.7) for c in ('#f4efe6', '#c9b8d8', '#8fb6c9', '#f2a9a0', '#f7d58a', '#a6dcc8')]
    def pebbles(px, py, n, spread):
        for i in range(n):
            a, q = R.uniform(0, 6.3), spread * math.sqrt(R.random()); s = R.uniform(.11, .34)
            blob((px + q * math.cos(a), py + q * math.sin(a), s * .2), (s, s * R.uniform(.65, .95), s * .42), R.choice(stones), None, (0, 0, R.uniform(0, 3)))
    reds = [plastic('c' + c, c, .38) for c in ('#ff5c6e', '#ff8a3c', '#ff6fb8', '#b074f0', '#ffc02e')]
    def coral(px, py, s, mat):
        k = empty('coral', (px, py, .1))
        def branch(at, a, L, r, depth):
            mid = (at[0] + math.cos(a) * L * .5 + R.uniform(-.08, .08), at[1] + math.sin(a) * L * .5 + R.uniform(-.08, .08), at[2] + .06)
            end = (at[0] + math.cos(a) * L, at[1] + math.sin(a) * L, at[2] + .08)
            tube([at, mid, end], r, mat, k)
            if depth:
                for d in (-.62, .58): branch(end, a + d + R.uniform(-.2, .2), L * .72, r * .80, depth - 1)
        for i in range(6): branch((0, 0, 0), i * 1.05 + R.uniform(-.2, .2), .48 * s, .13 * s, 2)
        blob((0, 0, .02), (.28 * s, .28 * s, .16 * s), mat, k)
    def star(px, py, s, turn, color):
        mat = plastic('star' + color, color, .4); k = empty('star', (px, py, .14)); k.rotation_euler.z = turn
        def fn(x, y, z):
            d = np.full_like(x, 9.)
            for i in range(5):
                a = math.pi / 2 + i * 2 * math.pi / 5; d = smin(d, capsule(x, y, z, (0, 0, 0), (math.cos(a) * s, math.sin(a) * s, -.04), .28 * s, .09 * s), .12 * s)
            return d
        solid('star', fn, (-s * 1.3, -s * 1.3, -.4), (s * 1.3, s * 1.3, .4), mat, .03, k, 3)
        for i in range(5):
            a = math.pi / 2 + i * 2 * math.pi / 5
            for t in (.28, .55, .8): blob((math.cos(a) * s * t, math.sin(a) * s * t, s * (.27 - .17 * t)), (s * .045,) * 3, white, k)
    def shell(px, py, s, turn, color):
        mat = plastic('shell' + color, color, .25); k = empty('shell', (px, py, .06)); k.rotation_euler.z = turn
        for i in range(9):
            a = (i - 4) * .26; tube([(0, 0, .02), (math.sin(a) * s * .55, math.cos(a) * s * .55, .16 * s), (math.sin(a) * s, math.cos(a) * s, .05)], .10 * s, mat, k)
        blob((0, .02, .05), (.28 * s, .14 * s, .12 * s), mat, k)
    weed = plastic('weed', '#35c46a', .4)
    def grass(px, py, s):
        for i in range(9):
            a = R.uniform(0, 6.3); L = R.uniform(.6, 1.2) * s; bend = R.uniform(-.6, .6)
            tube([(px + math.cos(a + bend * t) * L * t, py + math.sin(a + bend * t) * L * t, .08) for t in (0, .35, .7, 1.)], .05 * s, weed, None)
    # The corners of a square screen.
    grass(-5.2, 4.5, 1.2); coral(-4.75, 4.75, 1.15, reds[0]); pebbles(-3.7, 5.15, 7, .7); star(-4.9, 3.3, .46, .4, '#ffb22e')
    coral(4.9, 4.6, 1.0, reds[3]); shell(3.8, 4.85, .62, -.7, '#ffd3e4'); pebbles(4.8, 3.5, 8, .7); grass(5.5, 5.4, 1.)
    pebbles(-4.8, -4.5, 9, .85); coral(-5.3, -3.6, .8, reds[1]); shell(-3.8, -5.0, .5, 2.4, '#fff0c8')
    star(4.55, -4.35, .66, -.3, '#ff6a5a'); coral(5.2, -5.5, .95, reds[2]); pebbles(3.7, -5.4, 6, .7); grass(5.3, -3.4, .9)
    # Sides, for a wide one.
    for sx in (-1, 1):
        coral(sx * 6.3, sx * 1.1, 1.0, reds[2 + sx]); pebbles(sx * 6.0, -sx * 1.4, 10, .9); grass(sx * 6.4, sx * 2.8, 1.1); pebbles(sx * 6.3, sx * 4.0, 6, .7)
    # Top and bottom, for a tall phone.
    for sy in (-1, 1):
        coral(-3.9 * sy, sy * 9.6, 1.35, reds[0 if sy > 0 else 4]); coral(3.7 * sy, sy * 10.3, 1.2, reds[1 if sy > 0 else 3]); grass(-1.8 * sy, sy * 11.0, 1.4); grass(4.8 * sy, sy * 8.3, 1.)
        pebbles(1.3 * sy, sy * 10.2, 16, 1.5); pebbles(-4.6 * sy, sy * 7.6, 9, .9); pebbles(4.4 * sy, sy * 7.1, 7, .8)
        star(-1.6 * sy, sy * 8.9, .72, sy * .8, '#ff8a3c' if sy > 0 else '#b074f0'); shell(2.1 * sy, sy * 8.2, .8, sy * 2., '#ffe0ee')
    for i in range(60):      # Loose grit, well away from the middle.
        px, py = R.uniform(-6.5, 6.5), R.uniform(-11.5, 11.5)
        if (px / 4.6) ** 4 + (py / 6.5) ** 4 > 1: pebbles(px, py, 1, .1)
    aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
    setup(.4 if quick else 1.25, 16 if quick else 48); S.view_settings.exposure = 0; render('piranha-pool')
