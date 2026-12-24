"""Cheese Cutter's pictures. cheese.py [quick] [bg board pan scale knife mouse menu pack]; no names means all of them."""
import sys, os
quick = 'quick' in sys.argv; WANT = [a for a in sys.argv[1:] if a != 'quick']; sys.argv[1:] = ['none']
from sushi import *
ALL = ['bg', 'board', 'knife', 'mouse', 'menu', 'pack']
want = WANT or ALL
HERE = os.path.dirname(os.path.abspath(__file__))
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
cam.dof.use_dof = False

def fresh():
    for o in list(col.objects):
        if o is not C: bpy.data.objects.remove(o)
def lamps(k=1., warm=True):
    area((-7, -6, 12), (0, 0, 0), 5., '#ffe6c4', 2300 * k); area((9, 5, 7), (0, 0, 0), 4., '#ffb08a', 800 * k)
    area((-8, 8, 6), (0, 0, 0), 4., '#bfe2ff', 650 * k); area((2, -10, 3), (0, 0, 0), 5., '#fff0e0', 350 * k)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffdcb8'); w.node_tree.nodes['Background'].inputs[1].default_value = .4
def shot(name, px, spp=64):
    setup((px // 2 if quick else px) / 1000, 24 if quick else spp, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render('cheese-' + name)
def box(at, r, mat, p=4., parent=None, step=.035, name='s'):
    lo = [at[i] - r[i] - .1 for i in range(3)]; hi = [at[i] + r[i] + .1 for i in range(3)]
    return solid(name, lambda x, y, z: sup(x, y, z, at, r, p), lo, hi, mat, step, parent, 3)

def wood(name, a, b, c, turn=False):
    m = Mat(name, rough=.34, coat=.4, coat_rough=.2); (x, y, _), co = m.xyz()
    mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.16, 1.5, 1.) if not turn else (1.5, .16, 1.); m.link(co, mp.inputs[0])
    big = m.add('ShaderNodeTexNoise', i_Scale=1.2, i_Detail=3., i_Distortion=1.2); m.link(mp.outputs[0], big.inputs['Vector'])
    rings = m.math('ABSOLUTE', m.math('SINE', m.math('MULTIPLY', big.outputs[0], 30.)))
    fine = m.add('ShaderNodeTexNoise', i_Scale=14., i_Detail=5.); m.link(mp.outputs[0], fine.inputs['Vector'])
    g = m.math('ADD', m.math('MULTIPLY', rings, .4), m.math('MULTIPLY', fine.outputs[0], .65))
    m.color(m.ramp(g, [(.2, a), (.52, b), (.92, c)])); m.bump(g, .1, .03); return m

# ---------- the counter: a gingham cloth and what is left of a picnic round the edges
def bg():
    fresh(); lamps(); R = random.Random(11)
    m = Mat('cloth', rough=.85, sss=.05); (x, y, _), co = m.xyz()
    f = lambda v: m.math('GREATER_THAN', m.math('SINE', m.math('MULTIPLY', v, math.pi / .62)), 0.)
    c = m.ramp(m.math('MULTIPLY', m.math('ADD', f(x), f(y)), .5), [(0., '#bfe6e2'), (.5, '#4fb3b4'), (1., '#17808c')], False)
    n = m.add('ShaderNodeTexNoise', i_Scale=34.); m.link(co, n.inputs['Vector']); m.color(m.mix(m.math('MULTIPLY', n.outputs[0], .18), c, '#0d4a55')); m.bump(n.outputs[0], .3, .03)
    g = np.linspace(-13, 13, 200); X, Y = np.meshgrid(g, g); Z = -.05 + .03 * np.sin(X * .8 + Y * .5) + .025 * np.sin(Y * 1.1 - X * .4)
    obj('cloth', np.c_[X.ravel(), Y.ravel(), Z.ravel()], [(j * 200 + i, j * 200 + i + 1, (j + 1) * 200 + i + 1, (j + 1) * 200 + i) for j in range(199) for i in range(199)], m)
    grape = Mat('grape', '#7a2f9e', rough=.15, coat=1., sss=.3, sss_r=(1, .3, 1)); leaf = Mat('leaf', '#4f9f3a', rough=.45, coat=.3); stem = Mat('stem', '#7a5a2a', rough=.7)
    def grapes(px, py, turn):
        e = empty('g', (px, py, 0)); e.rotation_euler.z = turn
        for row, k in enumerate((4, 5, 4, 3, 2, 1)):
            for i in range(k):
                blob(((i - (k - 1) / 2) * .52 + R.uniform(-.06, .06), 1.0 - row * .42, .3 + (.18 if 0 < i < k - 1 else 0)), (.31, .33, .3), grape, e)
        tube([(0, 1.1, .45), (.1, 1.5, .55), (.35, 1.75, .4)], .09, stem, e)
        for s, t in ((-1, .5), (1, -.6)): blob((s * .55, 1.45, .2), (.55, .34, .06), leaf, e, (0, 0, t))
    cracker = Mat('cracker', '#e9a84e', rough=.65, sss=.2, sss_r=(1, .6, .3)); cn = cracker.add('ShaderNodeTexNoise', i_Scale=3.5, i_Detail=4.); cracker.color(cracker.ramp(cn.outputs[0], [(.35, '#c97c28'), (.6, '#f0bd68')])); cracker.bump(cn.outputs[0], .4, .05)
    hole = Mat('hole', '#7a4510', rough=.8)
    def crackers(px, py):
        for k, (dx, dy, t) in enumerate(((-.5, .55, .2), (.2, -.1, -.35), (-.1, -.85, .6))):
            e = empty('c', (px + dx, py + dy, .08 + k * .2)); e.rotation_euler = (0, 0, t)
            box((0, 0, 0), (.72, .72, .13), cracker, 6., e)
            for i in (-.3, .3):
                for j in (-.3, .3): blob((i, j, .125), (.06, .06, .015), hole, e)
    jammy = Mat('jam', '#c0182c', rough=.05, coat=1.); lid = Mat('lid', '#e8b53c', rough=.25, metal=.9); paper = Mat('paper', '#fff4dc', rough=.7)
    def jar(px, py):
        e = empty('j', (px, py, 0))
        v, f = lathe([(1e-3, .02), (.85, .02), (1.0, .2), (1.0, 1.2), (.8, 1.45), (1e-3, 1.45)], 64); obj('j', v, f, jammy).parent = e
        v, f = lathe([(.86, 1.4), (.9, 1.45), (.9, 1.68), (.82, 1.76), (1e-3, 1.78)], 64); obj('l', v, f, lid).parent = e
        v, f = lathe([(.55, 1.79), (1e-3, 1.8)], 48); obj('t', v, f, paper).parent = e
        for i in range(3): blob((-.2 + i * .2, .05 * (i % 2), 1.82), (.13, .13, .04), jammy, e)
    berry = Mat('berry', '#e5233a', rough=.25, coat=.8, sss=.3, sss_r=(1, .2, .2)); seed = Mat('seed', '#ffe08a', rough=.4)
    def strawberry(px, py, t):
        e = empty('b', (px, py, .42)); e.rotation_euler.z = t
        solid('sb', lambda x, y, z: (np.sqrt((x / (.55 * np.clip(1 + y * .55, .4, 1.3))) ** 2 + (y / .68) ** 2 + (z / .42) ** 2) - 1) * .4, (-.8, -.8, -.5), (.8, .8, .5), berry, .03, e, 3)
        for i in range(5): blob((.34 * math.sin(i * 1.26), .58 + .2 * math.cos(i * 1.26), .24), (.13, .3, .05), leaf, e, (0, 0, -i * 1.26))
        for i in range(14):
            a, q = i * 2.4, .1 + .03 * i; x, y = q * math.cos(a) * .9, q * math.sin(a) - .05
            z = .42 * math.sqrt(max(0, 1 - (x / (.55 * min(1.3, max(.4, 1 + y * .55)))) ** 2 - (y / .68) ** 2))
            blob((x, y, z), (.035, .045, .02), seed, e)
    olive = Mat('olive', '#8fae2a', rough=.2, coat=1.); pim = Mat('pim', '#e8452c', rough=.3, coat=.7); dish = Mat('dish', '#fff0d8', rough=.2, coat=.8)
    def olives(px, py):
        e = empty('o', (px, py, 0))
        v, f = lathe([(1e-3, .08), (.9, .1), (1.15, .42), (1.25, .5), (1.33, .42), (1.0, .02)], 80); obj('d', v, f, dish).parent = e
        for i in range(8):
            a, q = i * 2.4, .14 * i; x, y = q * math.cos(a) * .7, q * math.sin(a) * .7
            blob((x, y, .38), (.29, .35, .27), olive, e, (0, 0, a)); blob((x, y, .63), (.1, .1, .05), pim, e)
    bread = Mat('bread', '#d98a35', rough=.45, coat=.3, sss=.2, sss_r=(1, .6, .3)); bn = bread.add('ShaderNodeTexNoise', i_Scale=2.5, i_Detail=4.); bread.color(bread.ramp(bn.outputs[0], [(.35, '#a9571b'), (.55, '#dc8e38'), (.72, '#f3c878')])); score = Mat('score', '#f7d796', rough=.7)
    def baguette(px, py, t):
        e = empty('bg', (px, py, .55)); e.rotation_euler.z = t
        box((0, 0, 0), (2.6, .68, .52), bread, 2.6, e, .04)
        for i in range(-2, 3): blob((i * .8, 0, .47), (.13, .46, .08), score, e, (0, 0, -.6))
    red = Mat('napred', '#e0474a', rough=.75, sss=.1)
    def napkin(at, turn, s):
        e = empty('n', at); e.rotation_euler.z = turn; box((0, 0, 0), (s, s, .05), red, 10., e, .03)
        for k in (-.82, .82): box((k * s, 0, .055), (.05, s * .93, .012), paper, 8., e, .02)
    # Square screens see to 5, wide ones to 7.5 across, tall ones to 11 up and down.
    grapes(-6.25, 1.6, .25); crackers(6.3, -.9); jar(-6.0, -3.2); olives(6.2, 3.2)
    baguette(-1.2, 8.7, .2); jar(3.4, 7.9); strawberry(2.6, -7.9, .5); strawberry(3.6, -8.7, -.8); strawberry(2.3, -9.3, 2.2)
    napkin((-2.4, -8.6, .02), .35, 1.35); crackers(-2.4, -8.5)
    grapes(-4.3, -10.6, -1.); olives(3.3, 10.6); strawberry(-4.0, 7.0, 1.1)
    crumb = cracker
    for i in range(130):
        x, y = R.uniform(-7, 7), R.uniform(-11, 11)
        if abs(x) < 4.2 and abs(y) < 5.4: continue
        d = R.uniform(.025, .08); blob((x, y, .02), (d, d * .8, d * .6), crumb, None, (0, 0, R.uniform(0, 3)))
    aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
    setup(.4 if quick else 1.1, 24 if quick else 56); S.view_settings.exposure = -.1; render('cheese-bg')

# ---------- the board the cheese lies on: 100 game units to 1 here, 840 across
def board():
    fresh(); lamps()
    face = wood('board', '#9a5320', '#c67a36', '#e8a65c'); lip = wood('lip', '#6a3010', '#8c461a', '#ad6228'); string = Mat('string', '#e9d3a0', rough=.8)
    box((0, 0, -.1), (3.85, 3.6, .3), lip, 7., None, .04); box((0, 0, .06), (3.68, 3.43, .2), face, 7., None, .03)
    hole = Mat('h', '#3a1a08', rough=.6); blob((3.35, 3.1, .25), (.14, .14, .03), hole, None)
    o = obj('ground', [(-30, -30, -.42), (30, -30, -.42), (30, 30, -.42), (-30, 30, -.42)], [(0, 1, 2, 3)], Mat('g')); o.is_shadow_catcher = True
    aim((0, 0, 0), math.radians(89.9), 40, 8.4); shot('board', 1100)

enamel = Mat('enamel', '#e8333f', rough=.18, coat=1.); brass = Mat('brass', '#f2bd3e', rough=.2, metal=1.)
# ---------- the knife, lying flat, point to the right
def knife():
    fresh(); lamps(.8)
    steel = Mat('steel', '#dfe6ee', rough=.16, metal=1.); handle = Mat('handle', '#e8333f', rough=.2, coat=1.)
    def blade(x, y, z):
        half = .46 * np.clip((2.6 - x) / .9, .12, 1.)
        d = sup(x, y, z, (.9, 0, 0), (1.75, 9., .07), 8.)
        d = smax(d, np.abs(y + .12 * np.clip(x - 1.7, 0, 1)) - half, .04)
        for hx, hr in ((.0, .19), (.62, .22), (1.28, .17)): d = smax(d, hr - np.hypot(x - hx, y), .03)
        return d
    solid('blade', blade, (-.9, -.7, -.15), (2.75, .7, .15), steel, .02, None, 2)
    box((-1.75, 0, .02), (1.05, .42, .3), handle, 3.4)
    box((-.72, 0, .02), (.14, .5, .34), brass, 5.)
    e = empty('face', (-1.85, 0, .34)); e.rotation_euler.x = math.radians(-90); face(e, 'sleep', -.02, 0, wide=.9)
    aim((0, 0, 0), math.radians(80), 40, 5.6); shot('knife', 640)

# ---------- the mouse
def mouse():
    fur = Mat('fur', '#a9a6bd', rough=.8, sss=.2, sss_r=(1, .7, .7)); fur.b.inputs['Sheen Weight'].default_value = .6
    n = fur.add('ShaderNodeTexNoise', i_Scale=30.); fur.bump(n.outputs[0], .5, .03)
    belly = Mat('belly', '#eeeaf6', rough=.85, sss=.2); pink = Mat('pink', '#ff9ab0', rough=.45, coat=.3, sss=.3)
    dark = Mat('maw', '#5c0a24', rough=.35, coat=.5); tooth = Mat('tooth2', '#fff8e6', rough=.15, coat=1.); red = Mat('angry', '#e8333f', rough=.3, coat=.6)
    for mood in ('mad', 'chomp', 'burp'):
        fresh(); lamps(.95); e = empty('m', (0, 0, 0))
        blob((0, .5, -1.5), (1.75, 1.2, 1.7), fur, e); blob((0, -.45, -1.6), (1.15, .6, 1.25), belly, e)
        blob((0, 0, .65), (1.6, 1.25, 1.35), fur, e)
        for s in (-1, 1):
            blob((s * 1.45, .35, 1.9), (.98, .24, .98), fur, e, (0, s * .2, 0)); blob((s * 1.45, .14, 1.9), (.68, .14, .68), pink, e, (0, s * .2, 0))
            blob((s * .48, -1.02, .12), (.66, .46, .5), belly, e)
            for k, dz in enumerate((.22, .0, -.2)): tube([(s * .8, -1.35, .12 + dz * .3), (s * 1.6, -1.35, .15 + dz), (s * 2.35, -1.1, .12 + dz * 1.9)], .022, belly, e)
        blob((0, -1.48, .42), (.3, .22, .22), pink, e); blob((-.09, -1.68, .5), (.07, .03, .05), white, e)
        if mood == 'mad':
            for s in (-1, 1):
                blob((s * .58, -1.08, .95), (.34, .2, .36), white, e); blob((s * .5, -1.27, .9), (.17, .08, .19), ink, e); blob((s * .45, -1.34, .97), (.05, .03, .05), white, e)
                tube([(s * 1.1, -1.05, 1.62), (s * .65, -1.3, 1.36), (s * .14, -1.34, 1.08)], .12, ink, e)
            blob((0, -1.27, -.3), (.55, .16, .24), dark, e)
            for i in (-.3, -.1, .1, .3): box((i, -1.43, -.17), (.09, .05, .11), tooth, 4., e, .012)
            # A throbbing vein, so there is no doubt.
            for a in range(4):
                t = a * math.pi / 2; c, s2 = math.cos(t), math.sin(t); px, pz = 1.05, 1.95
                tube([(px + .34 * c - .1 * s2, -.95, pz + .34 * s2 + .1 * c), (px + .12 * (c - s2), -1.0, pz + .12 * (s2 + c)), (px - .34 * s2 + .1 * c, -.95, pz + .34 * c + .1 * s2)], .06, red, e)
        if mood == 'chomp':
            for s in (-1, 1):
                tube([(s * .9, -1.12, .9), (s * .6, -1.3, 1.16), (s * .28, -1.2, .92)], .1, ink, e)
            blob((0, -1.05, -.38), (.92, .46, .8), dark, e); blob((0, -1.32, -.76), (.55, .22, .3), pink, e)
            for i in (-.19, .19): box((i, -1.52, .12), (.18, .08, .24), tooth, 5., e, .015)
        if mood == 'burp':
            for s in (-1, 1):
                tube([(s * .9, -1.12, 1.0), (s * .58, -1.3, .82), (s * .26, -1.2, 1.0)], .09, ink, e)
                blob((s * 1.0, -1.02, .05), (.62, .5, .52), belly, e); blob((s * 1.12, -1.48, .18), (.28, .07, .17), pink, e)
            tube([(.34 * math.cos(a), -1.5, -.42 + .38 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], .11, pink, e, True)
            blob((0, -1.36, -.42), (.33, .12, .37), dark, e)
        for s in (-1, 1):
            blob((s * 1.5, -.75, -1.05 if mood == 'mad' else -.85), (.46, .42, .42), pink, e)
        aim((0, 0, 0), math.radians(8), 40, 6.5); shot('mouse-' + mood, 760)

# ---------- the menu picture: a sleepy wedge on a little board
def menu():
    fresh()
    def lampsm():
        area((-4., -5., 7.5), (0, 0, .5), 3.2, '#ffe6c4', 850); area((5., 4.5, 5.), (0, 0, .5), 2.5, '#ffb066', 560)
        area((-5.6, 3.6, 3.6), (0, 0, .6), 2.2, '#c98bff', 200); area((3., -6., 3.5), (0, 0, .5), 4., '#ffe9d0', 220)
        w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#5a3520')
    lampsm()
    paste = Mat('paste', '#ffcf2e', rough=.24, coat=.7, sss=.35, sss_r=(1, .7, .2)); rind = Mat('rind', '#f4801a', rough=.2, coat=1., sss=.2)
    face_wood = wood('mw', '#8c461a', '#bd7030', '#e09a50')
    v, f = lathe([(1e-3, -.34), (2.5, -.34), (2.66, -.22), (2.66, -.08), (2.52, .0), (1e-3, .0)], 120); obj('board', v, f, face_wood)
    R0 = 3.15; half = .5
    def wedge(x, y, z, grow=0.):
        # point towards the left, rind round the back on the right
        px = x + 1.65
        d = np.maximum(np.hypot(px, y) - R0 - grow, np.abs(np.arctan2(y, px)) * np.hypot(px, y) - half * np.hypot(px, y) - grow)
        d = smax(d, np.abs(z - .78) - .72 - grow, .2)
        for hx, hy, hz, hr in ((.0, -.55, 1.5, .34), (.85, .45, 1.5, .26), (-.75, .05, 1.5, .18), (.25, -1.06, .35, .3), (1.0, -1.4, .9, .24), (.55, .0, 1.52, .15)):
            d = smax(d, hr - np.sqrt((x - hx) ** 2 + (y - hy) ** 2 + (z - hz) ** 2), .07)
        return d
    inside = lambda x, y, z: np.hypot(x + 1.65, y) - (R0 - .3)
    solid('paste', lambda x, y, z: smax(wedge(x, y, z), inside(x, y, z), .04), (-1.9, -1.8, -.1), (1.75, 1.8, 1.7), paste, .025, None, 3)
    solid('rind', lambda x, y, z: smax(wedge(x, y, z, .05), -inside(x, y, z), .06), (-.6, -1.8, -.1), (1.75, 1.8, 1.7), rind, .025, None, 3)
    bpy.context.view_layer.update()
    e = empty('face', (0, 0, 0))
    # On the front cut face, which slopes away to the right.
    a = -half; e.location = (-1.65 + 2.05 * math.cos(a), 2.05 * math.sin(a), .72); e.rotation_euler.z = a
    e.scale = (1.65, 1.65, 1.65)
    face(e, 'sleep', -.02, .0, wide=.95)
    for o in e.children:
        if o.type == 'CURVE': o.data.bevel_depth *= 1.25
    steel = Mat('steel2', '#dfe6ee', rough=.16, metal=1.); handle = Mat('handle2', '#e8333f', rough=.2, coat=1.)
    k = empty('knife', (.15, 1.35, .95)); k.rotation_euler = (0, math.radians(-24), math.radians(12))
    box((.35, 0, 0), (1.05, .07, .34), steel, 6., k, .02); box((1.95, 0, 0), (.68, .2, .26), handle, 3.4, k, .025); box((1.33, 0, 0), (.11, .25, .32), brass, 5., k, .02)
    grape = Mat('grape2', '#7a2f9e', rough=.15, coat=1.)
    for gx, gy, gz in ((1.55, -1.35, .26), (2.0, -.95, .26), (1.75, -1.05, .66)): blob((gx, gy, gz), (.3, .3, .3), grape, None)
    aim((0, .1, .65), math.radians(40), 15, 6.2); cam.dof.use_dof = False
    setup(.5 if quick else 1., 32 if quick else 80, True, (-500, -500, 500, 500)); render('menu-cheese')

def pack():
    from PIL import Image, ImageFilter
    O = os.path.join(HERE, 'out'); P = os.path.join(HERE, '..', 'public', 'art'); UW, UH = 1350, 2300
    im = lambda n, m='RGBA': Image.open(f'{O}/{n}.png').convert(m)
    def save(i, n, q=82): i.save(f'{P}/{n}.webp', quality=q, method=6)
    c = im('cheese-bg', 'RGB'); wd, ht = c.size
    x = (np.arange(wd) + .5) / wd * UW - UW / 2; y = (np.arange(ht) + .5) / ht * UH - UH / 2; X, Y = np.meshgrid(x, y)
    v = 1 - .42 * np.clip((np.hypot(X, Y * .72) - 420) / 520, 0, 1) ** 1.3
    rgba = np.dstack([np.asarray(c, float) * v[..., None], 255 * np.clip((UW / 2 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8')
    save(Image.fromarray(rgba, 'RGBA'), 'cheese-bg', 74)
    save(c.crop((0, (ht - wd) // 2, wd, (ht + wd) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'cheese-bg-far')
    def clean(i):
        # A shadow catcher leaves a faint haze to the corners.
        a = np.asarray(i).copy(); a[..., 3] = np.where(a[..., 3] < 5, 0, a[..., 3]); return Image.fromarray(a, 'RGBA')
    for n in ('board', 'knife', 'mouse-mad', 'mouse-chomp', 'mouse-burp'): save(clean(im('cheese-' + n)), 'cheese-' + n, 82)
    save(clean(im('menu-cheese')), 'menu-cheese', 88)
    print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P)) if 'cheese' in f}, 'KB')

for n in ALL:
    if n in want: globals()[n]()
