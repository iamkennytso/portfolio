"""Pocky Roulette. pocky.py [quick] sticks [names]|table|box|menu|pack, more than one at once is fine. 100 game units are 1 here."""
import sys; args = sys.argv[1:]; quick = 'quick' in args; sys.argv[1:] = ['none']
import os, math, random
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, 'out'); P = os.path.join(H, '..', 'public', 'art')
# In the order they lie: down the left of the box, then down the right.
FLAVOURS = ['darkchoc', 'matcha', 'banana', 'mango', 'milkchoc', 'mint', 'caramel', 'orange', 'grape', 'lemon', 'berry', 'birthday', 'almond', 'dragonfruit',
    'strawberry', 'cookies', 'blueberry', 'taro', 'coconut', 'peach', 'sakura', 'sesame', 'pistachio', 'coffee', 'melon', 'raspberry', 'cheesecake', 'cinnamon']
TABLE = (0, -1150, 675, 1150)

def pack():
    for f in FLAVOURS: Image.open(f'{O}/pocky-{f}.png').convert('RGBA').save(f'{P}/pocky-{f}.webp', quality=88, method=5)
    for n in ('pocky-box', 'pocky-box-long', 'pocky-sticker', 'menu-pocky'): Image.open(f'{O}/{n}.png').convert('RGBA').save(f'{P}/{n}.webp', quality=88, method=5)
    # Darker towards the ends and see-through at the sides, where only a wide window ever shows; plus the blurred copy.
    i = Image.open(f'{O}/pocky-table.png').convert('RGB'); w, h = i.size; UW, UH = 1350, 2300
    X, Y = np.meshgrid((np.arange(w) + .5) / w * UW - UW / 2, (np.arange(h) + .5) / h * UH - UH / 2)
    a = np.asarray(i, float) * (1 - .45 * np.clip((np.hypot(X, Y * .72) - 520) / 520, 0, 1) ** 1.3)[..., None]
    Image.fromarray(np.dstack([a, 255 * np.clip((UW / 2 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8'), 'RGBA').save(f'{P}/pocky-table.webp', quality=78, method=5)
    c = i.crop((0, (h - w) // 2, w, (h + w) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7))
    c.point(lambda v: int(v * .5)).save(f'{P}/pocky-table-far.webp', quality=86)

if args and args != ['pack']:
    from sushi import *
    import bmesh
    R = random.Random(11)
    def clear():
        for o in list(col.objects):
            if o is not C: bpy.data.objects.remove(o)
    def flat(w, h, spp):
        """Straight down with no perspective: w by h game units at two pixels each."""
        cam.type = 'ORTHO'; cam.ortho_scale = max(w, h) / 100; cam.sensor_fit = 'AUTO'; cam.dof.use_dof = False
        C.location = (0, 0, 20); C.rotation_euler = (0, 0, 0)
        setup(1., spp, True); k = 1 if quick else 2; S.render.resolution_x, S.render.resolution_y = w * k, h * k; S.view_settings.exposure = 0
    def lights(k=1.):
        area((-3.5, 3.5, 6), (0, 0, 0), 4., '#fff2e0', 420 * k); area((4.5, -1, 4), (0, 0, 0), 3., '#ffd9e6', 180 * k); area((0, -5, 3), (0, 0, 0), 3., '#dff0ff', 100 * k)
        w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#fff0e0'); w.node_tree.nodes['Background'].inputs[1].default_value = .45

    # ---------- the sticks, lying along y with the coated tip at +y, 3.8 long
    biscuit = Mat('biscuit', rough=.55, coat=.15, sss=.2, sss_r=(1, .6, .3)); (_, by, _z), bc = biscuit.xyz()
    bn = biscuit.add('ShaderNodeTexNoise', i_Scale=7., i_Detail=4.); biscuit.link(bc, bn.inputs['Vector'])
    biscuit.color(biscuit.ramp(bn.outputs[0], [(.3, '#d98a33'), (.5, '#f0ad52'), (.72, '#ffd083')])); biscuit.bump(bn.outputs[0], .3, .03)
    def glaze(name, c, rough=.17, coat=1.): return Mat('coat_' + name, c, rough=rough, coat=coat, sss=.12, sss_r=(1, .6, .5))
    def bit(name, c, rough=.35, coat=.5): return Mat(name, c, rough=rough, coat=coat)
    coat = {k: glaze(k, *v) for k, v in dict(darkchoc=('#5a2612',), strawberry=('#ff6795',), matcha=('#8dbb2c', .24), cookies=('#fff1d9',), banana=('#ffd638',), blueberry=('#c0a3ea',),
        mango=('#ffb012',), taro=('#ae8de6',), milkchoc=('#74351a',), coconut=('#efe4cf', .4, .4), mint=('#7fe0bb',), peach=('#ff937c',), caramel=('#cc7a22',), sakura=('#ffb2c9',),
        orange=('#ff8416',), sesame=('#38383c',), grape=('#8a3da3',), pistachio=('#b3c948',), lemon=('#ffdf45',), coffee=('#a86f3f', .34, .5), berry=('#b05e78',), melon=('#ffaa5c',),
        birthday=('#ffc6cd',), raspberry=('#e2356a',), almond=('#a35219',), cheesecake=('#ffe678',), dragonfruit=('#d53bd2',), cinnamon=('#dd6c1c', .34, .5)).items()}
    # Two melons in one: cantaloupe, then honeydew at the tip, meeting on a slant.
    m = coat['melon']; (mx, my, _z), _ = m.xyz(); m.color(m.ramp(m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', m.math('ADD', my, m.math('MULTIPLY', mx, -.7)), 1.36), 2.), .5), [(.42, '#ffaa5c'), (.58, '#a8d255')]))
    # Ground coffee and cinnamon are baked into the coating, coarser grains go on top.
    def dusty(name, base, dark, n0, thick):
        m = coat[name]; (_, y, _z), co = m.xyz(); n = m.add('ShaderNodeTexNoise', i_Scale=34., i_Detail=3.); m.link(co, n.inputs['Vector'])
        m.color(m.mix(m.math('MULTIPLY', m.ramp(n.outputs[0], [(n0, '#000000'), (n0 + .1, '#ffffff')]), thick), base, dark)); m.bump(n.outputs[0], .2, .01)
    dusty('coffee', '#b27a48', '#7d4a26', .5, .5); dusty('cinnamon', '#e2741f', '#a8480f', .5, .6)

    RC, TIP, FOOT = .25, 1.9, -.72      # Coating radius, its far end, and where it stops.
    FACE = (.92, 1.56)                  # Kept clear for the face.
    WIDE_EYED = ('darkchoc', 'blueberry', 'milkchoc', 'peach', 'caramel', 'sakura', 'orange', 'sesame', 'coffee', 'cinnamon')
    def on(a, y, out=0.):
        """A point on the coating, a radians round from the top. The tip is a dome."""
        r = RC if y < TIP - RC else math.sqrt(max(RC * RC - (y - TIP + RC) ** 2, 1e-6)); return ((r + out) * math.sin(a), y, (r + out) * math.cos(a))
    def chunk(at, size, mat, e, flat=.7, jag=.22):
        """A chopped bit with flat faces."""
        p = np.array([[R.gauss(0, 1) for _ in range(3)] for _ in range(11)]); p /= np.linalg.norm(p, axis=1)[:, None]; p *= np.array([[1 - R.uniform(0, jag)] for _ in range(11)])
        bm = bmesh.new(); [bm.verts.new(q) for q in p]; bmesh.ops.convex_hull(bm, input=bm.verts); loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
        me = bpy.data.meshes.new('chunk'); bm.to_mesh(me); bm.free(); me.materials.append(mat.m); o = bpy.data.objects.new('chunk', me); col.objects.link(o)
        v = o.modifiers.new('v', 'BEVEL'); v.width = .16; v.segments = 3
        o.location = at; o.scale = (size, size * R.uniform(.65, 1.), size * flat); o.parent = e; return o
    def cube(at, size, mat, e, a):
        o = solid_cube(mat); o.location = at; o.scale = (size * R.uniform(.8, 1.2), size * R.uniform(.8, 1.2), size * .6); o.rotation_euler = (R.uniform(-.2, .2), a, R.uniform(0, 1.6)); o.parent = e
    def solid_cube(mat):
        me = bpy.data.meshes.new('cube'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.); bm.to_mesh(me); bm.free(); me.materials.append(mat.m); o = bpy.data.objects.new('cube', me); col.objects.link(o)
        v = o.modifiers.new('v', 'BEVEL'); v.width = .3; v.segments = 4; return o
    def stick(flavour, faces=True, outward=False):
        R.seed(flavour)
        e = empty('stick', (0, 0, 0))
        solid('b', lambda x, y, z: capsule(x, y, z, (0, -1.72, 0), (0, FOOT + .3, 0), .18, .18), (-.25, -1.95, -.25), (.25, FOOT + .55, .25), biscuit, .018, e, 2)
        def dip(x, y, z):
            d = capsule(x, y, z, (0, FOOT, 0), (0, TIP - RC, 0), RC, RC)
            a = np.arctan2(x, z); return np.maximum(d, FOOT - .02 + .07 * np.sin(a * 3 + 1.) + .03 * np.sin(a * 7) - y) - .0
        solid('c', dip, (-.32, FOOT - .2, -.32), (.32, TIP + .05, .32), coat[flavour], .016, e, 3)
        top = lambda x, out=0.: math.sqrt(max(RC * RC - x * x, 0)) + out
        def spots(n, gap, lo=FOOT + .14, hi=TIP - .1, bias=None, wide=1.25):
            """Places for n bits, at least gap apart and off the face. bias(y) is how likely a place is to be used."""
            out = []
            for _ in range(6000):
                if len(out) == n: break
                a, y = R.uniform(-wide, wide), R.uniform(lo, hi)
                if FACE[0] < y < FACE[1] or (bias and R.random() > bias(y)): continue
                if any((RC * (a - b)) ** 2 + (y - q) ** 2 < gap * gap for b, q in out): continue
                out.append((a, y))
            return out
        def dots(mat, n, size, gap, long=1., tall=.55, out=0., **kw):
            for i, (a, y) in enumerate(spots(n, gap, **kw)):
                s = size * R.uniform(.65, 1.3); m = mat[i % len(mat)] if isinstance(mat, list) else mat
                # A turn about the stick would tip a long bit into it, so it is stood on the surface first.
                o = blob(on(a, y, out), (s, s * long, s * tall), m, e); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix.Rotation(a, 3, 'Y').to_quaternion() @ Matrix.Rotation(R.uniform(0, 3.1), 3, 'Z').to_quaternion()
        def chunks(mat, n, size, gap, out=.0, flat=.7, **kw):
            for i, (a, y) in enumerate(spots(n, gap, **kw)): chunk(on(a, y, out), size * R.uniform(.7, 1.3), mat[i % len(mat)] if isinstance(mat, list) else mat, e, flat)
        def rods(mat, n, size, long, gap, **kw):
            for i, (a, y) in enumerate(spots(n, gap, **kw)):
                q = R.uniform(0, math.pi); l = long * R.uniform(.7, 1.2); da, dy = math.cos(q) * l / RC, math.sin(q) * l
                tube([on(a + da * k, y + dy * k, size * .5) for k in (-.5, 0, .5)], size, mat[i % len(mat)] if isinstance(mat, list) else mat, e)
        def ribbon(mat, r, waves, lean=.0, lo=FOOT + .2, hi=.84, swing=.98):
            """Icing piped side to side along the stick, doubling back on itself."""
            pts = []
            for k in np.linspace(0, 1, waves * 14 + 1):
                q = k * waves * 2 * math.pi + .6; a = swing * math.sin(q); pts.append(on(a, hi - (hi - lo) * k + lean * a + (hi - lo) / waves * .13 * math.sin(2 * q), r * .35))
            tube(pts, r, mat, e)
        def curl(mat, r, y=1.7, size=.1):
            tube([(size * (1 - k * .82) * math.cos(k * 9.5 + 1.2), y + size * (1 - k * .82) * math.sin(k * 9.5 + 1.2), on(0, y)[2] + .0 - size * .18 * (1 - k)) for k in np.linspace(0, 1, 26)], r, mat, e)
        def blossom(a, y, s, petal, heart):
            g = empty('blossom', on(a, y, .012)); g.rotation_euler = (0, a, R.uniform(0, 1)); g.parent = e
            for i in range(5):
                q = i * 2 * math.pi / 5; blob((.6 * s * math.cos(q), .6 * s * math.sin(q), 0), (.52 * s, .4 * s, .16 * s), petal, g, (0, 0, q))
            blob((0, 0, .1 * s), (.24 * s, .24 * s, .16 * s), heart, g)
        f = flavour
        if f == 'darkchoc': ribbon(bit('dark', '#2a0d06', .1, 1.), .027, 4, .06)
        if f == 'strawberry': chunks([bit('berrybit', '#d8123c'), bit('berrybit2', '#ff2f5c')], 24, .05, .11)
        if f == 'matcha': dots([bit('leaf1', '#4f7d12', .7), bit('leaf2', '#66941c', .7)], 60, .024, .055, 1.4, .4)
        if f == 'cookies': chunks([bit('cookie', '#24130f', .6, .1), bit('cookie2', '#3b231b', .6, .1)], 20, .085, .15, wide=1.05)
        if f == 'banana': rods([bit('s%d' % i, c, .2) for i, c in enumerate(('#ff5d8f', '#37b6f0', '#ffffff', '#ff7a2f', '#59c96b'))], 26, .019, .1, .13)
        if f == 'blueberry': dots([bit('blue1', '#7a4fc6'), bit('blue2', '#9a74dc')], 34, .032, .085, 1.15, .35)
        if f == 'mango':
            for a, y in spots(20, .16, wide=1.): cube(on(a, y, .004), .058, mango_, e, a)
        if f == 'taro': ribbon(lilac, .029, 3, .1); curl(lilac, .017)
        if f == 'milkchoc':
            w_ = bit('whitechoc', '#ffe9d0', .2, 1.)
            for y in (-.42, .02, .46): tube([on(a, y + a * .2, .006) for a in np.linspace(-1.45, 1.45, 11)], .024, w_, e)
        if f == 'coconut': rods([bit('shred', '#ffffff', .55), bit('shred2', '#fffaf0', .55)], 130, .0135, .15, .045)
        if f == 'mint': chunks([bit('chip', '#3a1c12', .3), bit('chip2', '#52281a', .3)], 21, .072, .15, wide=1.1)
        if f == 'peach': dots([bit('fuzz', '#ffd35e'), bit('fuzz2', '#ffeaa0')], 60, .02, .055, 1.2)
        if f == 'caramel': chunks([bit('salt', '#ffffff', .15, 1.), bit('salt2', '#fff1dc', .15, 1.)], 60, .03, .05, .004, .9, bias=lambda y: math.exp(-((y - .3) / .55) ** 2) + .06)
        if f == 'sakura':
            petal, heart = bit('petal', '#ffe3ec', .4), bit('heart', '#ff6f9a', .4)
            blossom(-.15, 1.73, .1, petal, heart); blossom(.35, -.12, .13, petal, heart)
            for a, y in ((-.6, .3), (.55, .62), (-.35, .74), (-.7, -.42), (.75, .24)): blob(on(a, y, .006), (.055, .085, .02), petal, e, (0, a, R.uniform(0, 3)))
        if f == 'orange': rods([bit('zest', '#ffd21f'), bit('zest2', '#ffe768')], 90, .0125, .04, .045)
        if f == 'sesame': dots([bit('sesame1', '#fff3dc'), bit('sesame2', '#e9d8b6')], 38, .02, .085, 1.75, .6, .004)
        if f == 'pistachio': chunks([bit('pist1', '#d9c98a'), bit('pist2', '#8a9a34'), bit('pist3', '#c9a562'), bit('pist4', '#e4dfa0')], 26, .074, .13, wide=1.1)
        if f == 'lemon': ribbon(bit('honey', '#ee9a0c', .1, 1.), .028, 4, .06)
        if f == 'coffee': dots([bit('ground', '#5a3117', .8, .1), bit('ground2', '#7a4a26', .8, .1)], 130, .017, .033, 1.2, bias=lambda y: min(1, max(.05, (y + .75) / 1.1)))
        if f == 'berry': dots([bit('fleck', '#5e1a33', .3), bit('fleck2', '#7a2745', .3)], 26, .042, .11, 1.5, .4)
        if f == 'birthday': rods([bit('p%d' % i, c, .2) for i, c in enumerate(('#ff6fa8', '#52b9f2', '#ffd23f', '#5fd08a', '#a884f0', '#ff9348'))], 32, .018, .085, .115)
        if f == 'almond': chunks([bit('nut1', '#f3bf6c'), bit('nut2', '#e3a04c'), bit('nut3', '#ffd894')], 54, .085, .095, .004, .75, wide=1.08)
        if f == 'cheesecake': chunks([bit('crumb', '#d99a35', .7, .1), bit('crumb2', '#efbf5e', .7, .1), bit('crumb3', '#c48428', .7, .1)], 170, .031, .034, bias=lambda y: max(.05, 1 - (y + .7) / 1.7))
        if f == 'dragonfruit': ribbon(pale, .029, 3, .1); curl(pale, .017)
        if f == 'cinnamon': dots([bit('spice', '#8a3a0c', .8, .1), bit('spice2', '#b35414', .8, .1)], 70, .0115, .05, 1.2)
        if faces:
            # Turned round, mouth toward the tip, so each row looks out at whoever sits on its side.
            f = empty('face', (0, 1.24, 0)); f.parent = e; f.rotation_euler.z = math.pi if outward else 0
            dark = flavour in WIDE_EYED
            for k in (-1, 1):
                x = k * .105
                if dark: blob((x, 0, top(x) - .012), (.078, .09, .04), white, f, (0, k * .35, 0))
                blob((x, 0, top(x, .012)), (.052, .066, .035), ink, f, (0, k * .35, 0)); blob((x - .016, .024, top(x, .046)), (.018, .02, .01), white, f)
                blob((k * .16, -.105, top(k * .16, -.012)), (.052, .032, .022), blush, f, (0, k * .6, 0))
            if dark: blob((0, -.14, top(0, -.006)), (.075, .058, .02), white, f)
            tube([(x, -.11 - .055 * (1 - (x / .055) ** 2), top(x, .018)) for x in np.linspace(-.055, .055, 5)], .014, ink, f)
        return e
    mango_ = bit('mangobit', '#ffc935', .2, 1.); lilac = bit('lilac', '#e2d0ff', .2, 1.); pale = bit('palepink', '#ffc9f6', .2, 1.)

    if 'sticks' in args:
        for f in [f for f in FLAVOURS if f in args] or FLAVOURS:
            clear(); lights(); stick(f, outward=True); flat(64, 384, 20 if quick else 80); render('pocky-' + f)

    # ---------- the box the sticks are poking out of
    red = Mat('boxred', '#e8333f', rough=.22, coat=1.); gold = Mat('gold', '#ffcf55', rough=.25, metal=.8); pink = Mat('pinkp', '#ffb6c8', rough=.3, coat=.8)
    yell = Mat('yellow', '#ffd23f', rough=.3, coat=.8); cr = Mat('paper', '#fff4dc', rough=.3, coat=.7)
    def box(at, r, mat, p=6., parent=None, step=.025):
        o = solid('x', lambda x, y, z: sup(x, y, z, (0, 0, 0), r, p), [-v - .06 for v in r], [v + .06 for v in r], mat, step, parent, 3); o.location = at; return o
    def flower(at, s, petal, heart, parent=None):
        for i in range(5):
            a = i * 2 * math.pi / 5 + .3; blob((at[0] + .62 * s * math.cos(a), at[1] + .62 * s * math.sin(a), at[2]), (.55 * s, .4 * s, .14 * s), petal, parent, (0, 0, a))
        blob((at[0], at[1], at[2] + .1 * s), (.34 * s, .34 * s, .2 * s), heart, parent)
    def sleeve(half):
        e = empty('sleeve', (0, 0, 0))
        box((0, 0, 0), (half, .56, .2), red, 8., e)
        for y in (-.42, .42): box((0, y, .19), (half - .1, .035, .025), gold, 4., e, .012)
        n = int(half / .62)
        for i in range(-n, n + 1):
            if i == 0: continue
            flower((i * .62, .06 * (-1) ** i, .2), .2 if i % 2 else .14, cr if i % 2 else pink, yell, e)
    if 'box' in args:
        for name, half in (('pocky-box', 4.66), ('pocky-box-long', 8.5)):
            clear(); lights(1.2); sleeve(half); flat(int(half * 200) + 16, 128, 16 if quick else 72); render(name)
        # A round sticker with a bunny on it, kept upright however the box is turned.
        clear(); lights(1.)
        v, fa = lathe([(1e-3, .12), (.66, .12), (.74, .07), (.74, -.05)], 80); obj('d', v, fa, gold)
        v, fa = lathe([(1e-3, .16), (.63, .15), (.66, .11)], 80); obj('d2', v, fa, cr)
        fur = Mat('fur', '#ffffff', rough=.35, coat=.6, sss=.2, sss_r=(1, .6, .6))
        for k in (-1, 1):
            blob((k * .2, .28, .24), (.12, .3, .1), fur, None, (0, 0, -k * .22)); blob((k * .2, .29, .34), (.055, .2, .02), blush, None, (0, 0, -k * .22))
        blob((0, -.12, .24), (.46, .36, .2), fur, None)
        for k in (-1, 1):
            blob((k * .17, -.06, .43), (.062, .078, .04), ink, None); blob((k * .17 - .02, -.03, .47), (.022, .024, .012), white, None)
            blob((k * .3, -.2, .38), (.09, .055, .03), blush, None)
        tube([(x, -.2 - .05 * abs(math.sin(x / .11 * math.pi)), .44) for x in np.linspace(-.11, .11, 9)], .018, ink, None)
        flat(160, 160, 24 if quick else 80); render('pocky-sticker')

    # ---------- the table: a soda-blue cloth with waves, and snacks round the edges
    if 'table' in args:
        clear()
        area((-7, 9, 13), (0, 0, 0), 5., '#fff0d8', 2600); area((9, -7, 8), (0, 0, 0), 4., '#ffb0c4', 700); area((8, 10, 7), (0, 0, 0), 4., '#cfe8ff', 600)
        w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffe8d8'); w.node_tree.nodes['Background'].inputs[1].default_value = .45
        cloth = Mat('cloth', rough=.85); (x, y, _), co = cloth.xyz()
        # Seigaiha: rows of overlapping fans, the nearer row covering the one behind.
        W, Rw = 1.7, .9
        def fan(row):
            yy = cloth.math('MULTIPLY', cloth.math('SUBTRACT', cloth.math('MULTIPLY', y, 1 / (W / 4)), row), 1.)
            base = cloth.math('MULTIPLY', cloth.math('ADD', cloth.math('FLOOR', cloth.math('DIVIDE', yy, 2.)), 0.), 2.)
            cy = cloth.math('MULTIPLY', cloth.math('ADD', base, row), W / 4)
            dx = cloth.math('SUBTRACT', cloth.math('FLOORED_MODULO', cloth.math('ADD', x, W / 2 * row), W), W / 2)
            dy = cloth.math('SUBTRACT', y, cy)
            return cloth.math('SQRT', cloth.math('ADD', cloth.math('POWER', dx, 2.), cloth.math('POWER', dy, 2.))), dy
        layers = []
        for k in range(5):      # Centres at rows k*W/4 apart, the lowest drawn last so it lies on top.
            step = W / 4
            row = cloth.math('SUBTRACT', cloth.math('FLOOR', cloth.math('DIVIDE', y, step)), float(k - 1))
            odd = cloth.math('FLOORED_MODULO', row, 2.)
            dx = cloth.math('SUBTRACT', cloth.math('FLOORED_MODULO', cloth.math('ADD', x, cloth.math('MULTIPLY', odd, W / 2)), W), W / 2)
            dy = cloth.math('SUBTRACT', y, cloth.math('MULTIPLY', row, step))
            layers.append(cloth.math('SQRT', cloth.math('ADD', cloth.math('POWER', dx, 2.), cloth.math('POWER', dy, 2.))))
        col_ = cloth.ramp(cloth.math('MULTIPLY', layers[0], 1 / Rw), [(0, '#4fb4cc'), (1, '#4fb4cc')])
        for d in layers:        # From the one behind to the one in front.
            r = cloth.math('MULTIPLY', d, 1 / Rw)
            rings = cloth.ramp(r, [(0., '#56b4cc'), (.2, '#7fcbda'), (.34, '#56b4cc'), (.52, '#7fcbda'), (.66, '#56b4cc'), (.84, '#a6dfe8'), (.93, '#4aa6c0')], False)
            col_ = cloth.mix(cloth.math('LESS_THAN', r, 1.), col_, rings)
        cloth.color(col_)
        n = cloth.add('ShaderNodeTexNoise', i_Scale=30., i_Detail=3.); cloth.bump(n.outputs[0], .25, .02)
        g = np.linspace(-13, 13, 240); X, Y = np.meshgrid(g, g); Z = .03 * np.sin(X * .8 + Y * .5) + .02 * np.sin(Y * 1.1 - X * .4)
        obj('cloth', np.c_[X.ravel(), Y.ravel(), Z.ravel()], [(j * 240 + i, j * 240 + i + 1, (j + 1) * 240 + i + 1, (j + 1) * 240 + i) for j in range(239) for i in range(239)], cloth)
        sak = Mat('sakura', '#ffb3cc', rough=.45, coat=.3, sss=.3, sss_r=(1, .4, .6))
        for px, py, s in ((-5.9, 2.6, .6), (5.9, -3.3, .7), (-5.6, -6.4, .45), (5.7, 6.0, .5), (-1.2, 10.9, .55), (.9, -10.8, .6), (-4.9, 8.6, .4), (4.8, -9.0, .45), (-6.1, -1.6, .35), (6.1, 1.4, .4)): flower((px, py, .1), s, sak, yell)
        for i in range(70):
            px, py = R.uniform(-6.6, 6.6), R.uniform(-11.2, 11.2); blob((px, py, .07), (.13, .09, .025), sak, None, (0, 0, R.uniform(0, 6.3)))
        def face(x, y, z, s, e=None):
            for k in (-1, 1):
                blob((x + k * .2 * s, y, z), (.065 * s, .085 * s, .05 * s), ink, e); blob((x + k * .2 * s - .02 * s, y + .03 * s, z + .045 * s), (.022 * s,) * 3, white, e)
                blob((x + k * .34 * s, y - .13 * s, z - .02 * s), (.09 * s, .055 * s, .03 * s), blush, e)
            tube([(x + q * s, y - (.14 + .06 * (1 - (q / .07) ** 2)) * s, z + .02 * s) for q in np.linspace(-.07, .07, 5)], .018 * s, ink, e)
        # Dango on a plate, top left and bottom right.
        plate = Mat('plate', '#fff6e6', rough=.15, coat=1.); trim = Mat('trim', '#e8545c', rough=.2, coat=1.); wood = Mat('wood', '#d9a05a', rough=.5)
        def dish(px, py, r):
            v, fa = lathe([(1e-3, .12), (r * .8, .12), (r * .92, .22), (r, .26), (r, .18), (r * .85, .05)], 96); obj('p', v, fa, plate).location = (px, py, 0)
            tube([(px + r * .9 * math.cos(a), py + r * .9 * math.sin(a), .21) for a in np.linspace(0, 6.28, 40, endpoint=False)], .035, trim, None, True)
        dm = [Mat('d%d' % i, c, rough=.22, coat=1., sss=.3) for i, c in enumerate(('#ff9ab8', '#fff8ea', '#9fd36a'))]
        def dango(px, py, turn):
            e = empty('dango', (px, py, .5)); e.rotation_euler.z = turn
            tube([(-1.55, 0, 0), (1.45, 0, 0)], .06, wood, e)
            for i, m in enumerate(dm):
                blob((-.55 + i * .74, 0, 0), (.4, .4, .38), m, e); face(-.55 + i * .74, 0, .37, .8, e)
        dish(-3.5, 9.6, 2.0); dango(-3.5, 10.1, .12); dango(-3.55, 9.1, -.06)
        dish(3.6, -9.7, 1.9); dango(3.6, -9.3, -.1); dango(3.55, -10.2, .08)
        # Daifuku on a plate, top right.
        def mochi(px, py, c):
            blob((px, py, .5), (.66, .62, .42), Mat('mochi', c, rough=.5, coat=.3, sss=.4, sss_r=(1, .6, .6)), None); face(px, py, .92, 1.2)
        dish(3.6, 9.5, 1.9); mochi(3.0, 9.8, '#ffc2d1'); mochi(4.25, 9.75, '#fff8ea'); mochi(3.65, 8.75, '#c4e59a')
        # Rice balls, bottom left.
        rice_ = Mat('rice_', '#fffaf0', rough=.55, sss=.3, sss_r=(1, .85, .6)); seaweed = Mat('seaweed', '#17302a', rough=.5)
        rv = rice_.add('ShaderNodeTexVoronoi', i_Scale=9.); rc = rice_.add('ShaderNodeTexCoord'); rice_.link(rc.outputs['Object'], rv.inputs['Vector']); rice_.bump(rice_.math('SUBTRACT', 1., rv.outputs['Distance']), .5, .05)
        def tri(x, y, z):      # A plump triangle, point up.
            flatten = np.maximum(np.maximum(-y - .5, .866 * x + .5 * y - .5), -.866 * x + .5 * y - .5)
            return np.maximum(flatten + .0 * z, np.abs(z) - .36) - .28
        def onigiri(px, py, turn):
            e = empty('onigiri', (px, py, .62)); e.rotation_euler.z = turn; e.scale = (.82,) * 3
            solid('o', tri, (-1.7, -1.2, -.85), (1.7, 1.7, .85), rice_, .03, e, 4)
            box((0, -.5, .08), (.5, .42, .6), seaweed, 8., e); face(0, .25, .66, 1.5, e)
        dish(-3.6, -9.5, 2.2); onigiri(-4.3, -9.4, .3); onigiri(-2.8, -9.7, -.25)
        # Konpeito, scattered like little stars.
        kp = [Mat('k%d' % i, c, rough=.3, coat=.8, sss=.3) for i, c in enumerate(('#ff8fb0', '#ffe066', '#ffffff', '#a6e06a', '#c9a0ff'))]
        def konpeito(px, py, s, m):
            blob((px, py, s), (s,) * 3, m, None)
            for i in range(11):
                a, b = R.uniform(0, 6.3), R.uniform(-.2, 1.3); blob((px + s * math.cos(a) * math.cos(b), py + s * math.sin(a) * math.cos(b), s + s * math.sin(b)), (s * .34,) * 3, m, None)
        for i, (cx, cy) in enumerate(((-5.7, 5.2), (5.8, -6.4), (.6, 10.4), (-.7, -10.5), (-5.8, -4.2), (5.8, 3.8), (1.4, 8.9), (-1.6, -8.9))):
            for j in range(5): konpeito(cx + R.uniform(-.55, .55), cy + R.uniform(-.55, .55), R.uniform(.13, .2), kp[(i + j) % 5])
        cam.type = 'PERSP'; cam.sensor_fit = 'HORIZONTAL'; aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
        setup(.4 if quick else 1.1, 24 if quick else 56); S.view_settings.exposure = 0; render('pocky-table')

    # ---------- the menu's toy: an open box with sticks fanning out of it
    if 'menu' in args:
        clear(); lights(1.5)
        for i, f in enumerate(('strawberry', 'matcha', 'birthday', 'cookies', 'taro')):
            a = (i - 2) * -.33; e = stick(f); e.scale = (1.15,) * 3
            e.location = (-math.sin(a) * 1.75 , math.cos(a) * 1.75 - .95, .5 - abs(i - 2) * .06 + i * .02); e.rotation_euler = (0, 0, a)
        # The box in front, its mouth toward the sticks.
        e = empty('menubox', (0, -1.55, .55))
        box((0, 0, 0), (1.8, 1.25, .5), red, 9., e, .03)
        box((0, 1.19, .42), (1.55, .1, .07), gold, 4., e, .02)
        for px, py, s, m in ((-1.2, .55, .34, cr), (1.25, -.55, .36, cr), (1.2, .6, .2, pink), (-1.25, -.6, .22, pink)): flower((px, py, .5), s, m, yell, e)
        v, fa = lathe([(1e-3, .56), (.72, .55), (.8, .5)], 80); o = obj('d', v, fa, cr); o.parent = e
        for k in (-1, 1):
            blob((k * .27, .08, .62), (.1, .13, .06), ink, e); blob((k * .27 - .035, .13, .68), (.035, .04, .02), white, e); blob((k * .46, -.14, .58), (.13, .08, .04), blush, e)
        tube([(q, -.14 - .09 * (1 - (q / .12) ** 2), .6) for q in np.linspace(-.12, .12, 5)], .03, ink, e)
        cam.type = 'PERSP'; cam.sensor_fit = 'HORIZONTAL'; aim((0, .05, .4), math.radians(58), 15, 6.5); cam.dof.use_dof = False
        setup(.5 if quick else 1., 24 if quick else 96, True, (-500, -500, 500, 500)); S.view_settings.exposure = 0; render('menu-pocky')

if 'pack' in args: pack()
