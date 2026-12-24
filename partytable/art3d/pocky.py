"""Pocky Roulette. pocky.py [quick] sticks|table|box|menu|pack, more than one at once is fine. 100 game units are 1 here."""
import sys; args = sys.argv[1:]; quick = 'quick' in args; sys.argv[1:] = ['none']
import os, math, random
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, 'out'); P = os.path.join(H, '..', 'public', 'art')
FLAVOURS = ['choc', 'straw', 'matcha', 'cream', 'banana', 'almond']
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
    coat = dict(choc=Mat('choc', '#6b2f16', rough=.16, coat=1.), straw=Mat('straw', '#ff7fa0', rough=.2, coat=1., sss=.2),
        matcha=Mat('matcha', '#93bd3f', rough=.34, coat=.6), cream=Mat('cream', '#fff6e4', rough=.22, coat=1., sss=.2, sss_r=(1, .8, .6)),
        banana=Mat('banana', '#ffd93f', rough=.18, coat=1.), almond=Mat('almondc', '#a4561f', rough=.2, coat=1.))
    def bit(name, c, rough=.35): return Mat(name, c, rough=rough, coat=.5)
    seed, powder, cookie, nut = bit('seed', '#c4123f'), bit('powder', '#5d8a1e', .7), bit('cookie', '#2b1712', .5), bit('nut', '#f2cd8c', .4)
    sprinkles = [bit('s%d' % i, c, .2) for i, c in enumerate(('#ff4d6d', '#3fa7ff', '#4ecb71', '#ffffff', '#b07cff'))]
    drizzle = bit('drizzle', '#ffe9c4', .2)
    RC, TIP, FOOT = .25, 1.9, -.72      # Coating radius, its far end, and where it stops.
    def stick(flavour, faces=True, outward=False):
        e = empty('stick', (0, 0, 0))
        solid('b', lambda x, y, z: capsule(x, y, z, (0, -1.72, 0), (0, FOOT + .3, 0), .18, .18), (-.25, -1.95, -.25), (.25, FOOT + .55, .25), biscuit, .018, e, 2)
        def dip(x, y, z):
            d = capsule(x, y, z, (0, FOOT, 0), (0, TIP - RC, 0), RC, RC)
            a = np.arctan2(x, z); return np.maximum(d, FOOT - .02 + .07 * np.sin(a * 3 + 1.) + .03 * np.sin(a * 7) - y) - .0
        solid('c', dip, (-.32, FOOT - .2, -.32), (.32, TIP + .05, .32), coat[flavour], .016, e, 3)
        top = lambda x, out=0.: math.sqrt(max(RC * RC - x * x, 0)) + out
        def scatter(mats, n, size, lo=FOOT + .12, hi=TIP - .1, keep=(.82, 1.52), squash=1.):
            done = 0
            while done < n:
                x, y = R.uniform(-.22, .22), R.uniform(lo, hi)
                if keep[0] < y < keep[1]: continue
                s = size * R.uniform(.7, 1.3); blob((x, y, top(x)), (s, s * squash, s * .75), mats[done % len(mats)], e, (0, math.asin(x / RC) * .8, R.uniform(0, 3.1))); done += 1
        if flavour == 'straw': scatter([seed], 16, .032)
        if flavour == 'matcha': scatter([powder], 44, .022)
        if flavour == 'cream': scatter([cookie], 18, .055, squash=.75)
        if flavour == 'almond': scatter([nut], 17, .066, squash=.7)
        if flavour == 'banana': scatter(sprinkles, 20, .06, squash=.32)
        if flavour == 'choc':
            for y in (-.45, -.05, .35): tube([(x, y + x * .9, top(x, .004)) for x in np.linspace(-.23, .23, 7)], .026, drizzle, e)
        if faces:
            # Turned round, mouth toward the tip, so each row looks out at whoever sits on its side.
            f = empty('face', (0, 1.2, 0)); f.parent = e; f.rotation_euler.z = math.pi if outward else 0
            dark = flavour in ('choc', 'almond')
            for k in (-1, 1):
                x = k * .105
                if dark: blob((x, 0, top(x) - .012), (.078, .09, .04), white, f, (0, k * .35, 0))
                blob((x, 0, top(x, .012)), (.052, .066, .035), ink, f, (0, k * .35, 0)); blob((x - .016, .024, top(x, .046)), (.018, .02, .01), white, f)
                blob((k * .16, -.105, top(k * .16, -.012)), (.052, .032, .022), blush, f, (0, k * .6, 0))
            if dark: blob((0, -.14, top(0, -.006)), (.075, .058, .02), white, f)
            tube([(x, -.11 - .055 * (1 - (x / .055) ** 2), top(x, .018)) for x in np.linspace(-.055, .055, 5)], .014, ink, f)
        return e

    if 'sticks' in args:
        for f in FLAVOURS:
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
        for i, f in enumerate(('straw', 'matcha', 'banana', 'cream', 'straw')):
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
