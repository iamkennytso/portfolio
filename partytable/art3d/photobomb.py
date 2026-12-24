"""Photobomb: the picnic table, the food family, the naughty cat and the camera. photobomb.py [quick] [table|foods|cat|camera|menu] pack"""
import sys; MINE = sys.argv[1:]; sys.argv[1:] = ['none']
from cats import *
ARGS = MINE; quick = 'quick' in ARGS

def clear():
    for o in list(col.objects):
        if o is not C: bpy.data.objects.remove(o)
def lamps():
    area((-3.5, -6, 5.5), (0, 0, 1), 3., '#fff2e0', 560); area((5, -4.5, 2.), (0, 0, 1), 3., '#ffd9c0', 200)
    area((-3.5, 4.5, 4), (0, 0, 1.2), 2.4, '#ffc4e4', 560); area((4, 4.5, 3), (0, 0, 1), 2.4, '#ffe0a0', 480)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#fff0ea'); w.node_tree.nodes['Background'].inputs[1].default_value = .7
def bumpy(m, scale, strength, dist=.04):
    _, co = m.xyz(); n = m.add('ShaderNodeTexNoise', i_Scale=scale, i_Detail=3.); m.link(co, n.inputs['Vector']); m.bump(n.outputs[0], strength, dist); return n.outputs[0]
def toasted(name, light, dark, scale=2.5, **kw):
    m = Mat(name, light, **{**dict(rough=.45, coat=.25, sss=.2), **kw}); n = bumpy(m, scale * 4, .3)
    _, co = m.xyz(); b = m.add('ShaderNodeTexNoise', i_Scale=scale, i_Detail=4.); m.link(co, b.inputs['Vector']); m.color(m.ramp(b.outputs[0], [(.42, light), (.68, dark)])); return m
def gloss(name, c, **kw): return Mat(name, c, **{**dict(rough=.15, coat=1., sss=.2), **kw})

def face(e, surf, cx, cz, mood, k=1.):
    """surf(x, z) is how far forward the skin is there."""
    q = lambda dx, dz, out=0.: (cx + dx * k, surf(cx + dx * k, cz + dz * k) - out, cz + dz * k)
    for s in (-1, 1):
        big = 1. if mood == 'happy' else .9
        blob(q(s * .27, 0, .01), (.10 * k * big, .06, .13 * k * big), ink, e)
        blob(q(s * .27 - .035, .048, .07), (.036 * k, .016, .04 * k), white, e); blob(q(s * .27 + .035, -.045, .068), (.017 * k, .01, .019 * k), white, e)
        blob(q(s * .46, -.16, -.005), (.11 * k, .03, .065 * k), blush, e)
        if mood == 'mad': tube([q(s * .43, .25, .07), q(s * .27, .18, .09), q(s * .10, .10, .09)], .045 * k, ink, e)
    if mood == 'happy':
        maw = Mat('maw', '#6d0f2a', rough=.35, coat=.6)
        for dx, dz, rx, rz in ((0, -.23, .15, .085), (-.08, -.20, .10, .06), (.08, -.20, .10, .06)): blob(q(dx, dz, .0), (rx * k, .05, rz * k), maw, e)
        blob(q(0, -.265, .045), (.085 * k, .025, .042 * k), tongue, e)
    else:
        blob(q(0, -.29, .0), (.18 * k, .06, .14 * k), Mat('yell', '#6d0f2a', rough=.4), e); blob(q(0, -.35, .05), (.10 * k, .03, .06 * k), tongue, e)
        blob(q(0, -.20, .055), (.11 * k, .022, .03 * k), white, e)

def taco(mood):
    e = empty('taco', (0, 0, 0)); shell = toasted('shell', '#ffcb45', '#e88f1c', 3.)
    def half(y0): return lambda x, y, z: smax(smax(np.hypot(x, z * 1.12) - 1.25, np.abs(y - y0 - .06 * (x * x + z * z)) - .13, .09), .03 - z, .05)
    solid('front', half(-.34), (-1.4, -.6, -.1), (1.4, .1, 1.35), shell, .02, e); solid('back', half(.20), (-1.4, -.1, -.1), (1.4, .7, 1.35), shell, .02, e)
    leaf = Mat('lettuce', '#5fc93f', rough=.45, coat=.3, sss=.3, sss_r=(.4, 1, .2)); bumpy(leaf, 7., .7, .1)
    tom = gloss('tomato', '#ef3b2e'); meat = toasted('meat', '#9a4f26', '#5c2710', 6.); chz = gloss('cheddar', '#ffa21f', rough=.35, coat=.4)
    r = random.Random(4)
    for i in range(17):
        a = math.pi * (i + .5) / 17; R = 1.14 + r.uniform(-.04, .05)
        blob((R * math.cos(a) * 1.03, -.05 + r.uniform(-.06, .06), R * math.sin(a) / 1.1), (.20, .17, .18), leaf, e, (r.random(), a, r.random()))
    for i, a in enumerate((.42, 1.02, 1.55, 2.15, 2.70)):
        x, z = 1.27 * math.cos(a), 1.27 * math.sin(a) / 1.1
        solid('cube', lambda X, Y, Z: sup(X, Y, Z, (x, -.14, z), (.14, .13, .13), 3.5), (x - .2, -.4, z - .2), (x + .2, .1, z + .2), tom, .012, e)
    for a in (.72, 1.30, 1.86, 2.45): x, z = 1.24 * math.cos(a), 1.24 * math.sin(a) / 1.1; tube([(x - .2, -.22, z - .05), (x, -.30, z + .10), (x + .2, -.22, z - .02)], .032, chz, e)
    for i in range(12): a = math.pi * (i + .5) / 12; blob((.98 * math.cos(a), -.07, .9 * math.sin(a)), (.18, .15, .15), meat, e)
    face(e, lambda x, z: -.47 + .06 * (x * x + z * z), 0, .58, mood, 1.05)

def pancakes(mood):
    e = empty('cakes', (0, 0, 0))
    m = Mat('pancake', '#ffd68a', rough=.55, coat=.12, sss=.35, sss_r=(1, .6, .3)); bumpy(m, 14., .25)
    (_, _, z), co = m.xyz(); n = m.add('ShaderNodeTexNoise', i_Scale=4., i_Detail=4.); m.link(co, n.inputs['Vector'])
    top = m.ramp(m.math('ABSOLUTE', z), [(.11, '#ffdc92'), (.19, '#d9822a')]); m.color(m.mix(m.math('MULTIPLY', m.ramp(n.outputs[0], [(.4, '#000000'), (.7, '#ffffff')]), .35), top, '#c9701f'))
    for i, (dx, R) in enumerate(((0, 1.18), (.06, 1.12), (-.04, 1.08))):
        v, f = lathe([(1e-3, -.21), (R * .7, -.215), (R * .9, -.19), (R, -.09), (R * 1.01, .03), (R * .95, .15), (R * .82, .205), (R * .5, .215), (1e-3, .22)], 72, .8)
        o = obj('pc', v, f, m, e); o.location = (dx, 0, .22 + .40 * i)
    syrup = gloss('syrup', '#b8560a', rough=.06, sss=.4)
    v, f = lathe([(1e-3, .0), (.8, .0), (.88, .04), (.8, .09), (.4, .11), (1e-3, .11)], 72, .8); obj('pool', v, f, syrup, e).location = (-.04, 0, 1.20)
    for x, drop_ in ((-.82, .55), (-.50, .22), (.45, .28), (.80, .70)):
        y = -.8 * math.sqrt(1.08 ** 2 - x * x); tube([(x * .8, y * .75, 1.28), (x, y - .01, 1.21), (x, y - .035, 1.21 - drop_ * .5), (x, y - .04, 1.21 - drop_)], .075, syrup, e); blob((x, y - .045, 1.21 - drop_), (.10, .09, .12), syrup, e)
    butter = gloss('butter', '#ffe66b', rough=.25, coat=.6)
    solid('butter', lambda X, Y, Z: sup(X, Y, Z, (0, 0, 1.45), (.33, .28, .14), 4.), (-.4, -.35, 1.25), (.4, .35, 1.65), butter, .012, e)
    face(e, lambda x, z: -.8 * math.sqrt(max(.1, 1.14 ** 2 - x * x)) - .02, 0, .66, mood, 1.1)

def cupcake(mood):
    e = empty('cup', (0, 0, 0)); paper = gloss('paper', '#3fc7d9', rough=.4, coat=.4)
    n, v, f = 160, [], []
    levels = [(.0, .001), (.0, .62), (.06, .68), (.55, .80), (1.02, .92), (1.06, .86), (1.0, .001)]
    for z, R in levels:
        for i in range(n):
            a = 2 * math.pi * i / n; k = R * (1 + .045 * abs(math.sin(a * 14)) ** .5) if R > .01 else R
            v.append((k * math.cos(a), k * math.sin(a), z))
    for l in range(len(levels) - 1): f += [(l * n + i, l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i) for i in range(n)]
    obj('wrap', v, f, paper, e, False)
    cream = Mat('cream', '#ff86bd', rough=.35, coat=.4, sss=.5, sss_r=(1, .5, .6))
    blob((0, 0, 1.08), (.90, .90, .24), cream, e)
    for R, z, r in ((.66, 1.22, .27), (.44, 1.52, .25), (.22, 1.80, .22)):
        tube([(R * math.cos(a), R * math.sin(a), z + .12 * a / 6.3) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], r, cream, e, True)
    blob((0, 0, 1.85), (.27, .27, .24), cream, e)
    red_ = gloss('cherry', '#e3122f', rough=.05); blob((0, -.02, 2.19), (.25, .25, .23), red_, e); blob((-.09, -.23, 2.27), (.06, .03, .045), white, e)
    tube([(0, 0, 2.38), (.06, 0, 2.55), (.24, 0, 2.66)], .028, Mat('stem', '#5c8a24'), e)
    r = random.Random(8); cols = [gloss('sp' + h, h) for h in ('#ffe04a', '#7fe0ff', '#ffffff', '#9be66a')]
    for i in range(34):
        a = r.uniform(math.pi * .95, math.pi * 2.05); R, z = r.choice(((.91, 1.30), (.69, 1.62), (.45, 1.90))); R += r.uniform(-.03, .0); z += r.uniform(-.07, .05)
        blob((R * math.cos(a), R * math.sin(a), z), (.075, .028, .028), cols[i % 4], e, (0, r.uniform(-1, 1), a + r.uniform(.8, 2.3)))
    face(e, lambda x, z: -math.sqrt(max(.1, (.62 + .29 * z) ** 2 - x * x)) * 1.04, 0, .62, mood, .98)

def strawberry(mood):
    e = empty('berry', (0, 0, 0)); skin_ = gloss('berry', '#ff2f45', rough=.2, sss=.35, sss_r=(1, .3, .2))
    body = lambda x, y, z: capsule(x, y * 1.15, z, (0, 0, .28), (0, 0, 1.0), .26, .72)
    solid('berry', body, (-.9, -.9, -.05), (.9, .9, 1.8), skin_, .016, e)
    seed = gloss('seed', '#ffd84a', rough=.3); surf = lambda x, z: on(body, x, z)
    for z, xs in ((.30, (-.14, .14)), (.55, (-.34, 0, .34)), (.88, (-.58, .58)), (1.22, (-.56, -.2, .2, .56)), (1.45, (-.34, .05, .4))):
        for x in xs: blob((x, surf(x, z) + .005, z), (.035, .025, .05), seed, e)
    leaf = Mat('leaf', '#46b53a', rough=.4, coat=.4, sss=.3, sss_r=(.3, 1, .2))
    for i in range(8): a = i * math.pi / 4 + .2; blob((.34 * math.cos(a), .30 * math.sin(a), 1.68), (.38, .13, .065), leaf, e, (0, .30, a))
    tube([(0, 0, 1.68), (.02, 0, 1.92), (.14, 0, 2.03)], .06, leaf, e)
    face(e, surf, 0, .98, mood, 1.12)

FOODS = dict(taco=(taco, 190), pancakes=(pancakes, 176), cupcake=(cupcake, 148), berry=(strawberry, 112))

# ---------- the cat, side on, walking to the right with its face to the camera
GINGER = tabby('#ff9d3f', '#e0661a', '#fff3e0')
def catbody(pose):
    def catpaint(x, y, z):
        c = np.tile(lin('#ff9d3f'), (len(x), 1))
        c = over(c, '#e0661a', (1 - step(np.abs(np.sin((x + .10 * z) * 7.)), .28, .5)) * step(z, 1.05, 1.3) * (x < .35))
        c = over(c, '#fff3e0', (1 - step(z, .26, .34)) + inside(x, z, .35, .78, .55, .42))
        return c
    feet = dict(a=((-1.30, -.30), (-.62, .30), (-.02, -.30), (.62, .30)), b=((-.88, -.30), (-1.06, .30), (.45, -.30), (.02, .30)),
                smug=((-1.12, -.30), (-.82, .30), (.22, -.30), (.52, .30)), scared=((-1.85, -.30), (-1.45, .30), (.85, -.30), (1.15, .30)),
                lick=((-1.12, -.30), (-.82, .30), None, (.40, .30)))[pose]
    tail = dict(a=((-1.40, .9), (-2.00, 1.25), (-1.98, 1.95), (-1.60, 2.20)), b=((-1.40, .9), (-2.05, 1.20), (-2.12, 1.88), (-1.80, 2.22)),
                smug=((-1.40, .9), (-2.00, 1.20), (-1.95, 2.05), (-1.45, 2.30)), lick=((-1.40, .9), (-2.05, .70), (-2.25, .28), (-1.70, .16)), scared=((-1.40, 1.0), (-1.85, 1.45), (-2.05, 1.95), (-2.20, 2.45)))[pose]
    hips = (-1.02, -.82, .14, .36)
    def f(x, y, z):
        s = ell(x, y, z, (-.48, .08, .95), (1.12, .62, .64))
        s = smin(s, ell(x, y, z, (-1.05, .08, .98), (.66, .66, .66)), .2)
        for foot, hx in zip(feet, hips):
            if foot is None: continue
            fx, fy = foot
            s = smin(s, capsule(x, y, z, (hx, fy, .80), (fx, fy, .24), .28, .22), .09)
            s = smin(s, ell(x, y, z, (fx + .07, fy, .17), (.29, .23, .17)), .06)
        r = .30 if pose == 'scared' else .20
        for p, q_ in zip(tail, tail[1:]): s = smin(s, capsule(x, y, z, (p[0], .1, p[1]), (q_[0], .1, q_[1]), r, r), .08)
        if pose == 'scared': s = s - .05 * np.abs(np.sin((x * 9 + z * 11))) * (x < -1.4)
        return s
    e = empty('body', (0, 0, 0))
    furry(f, (-2.7, -.9, -.1), (1.7, .9, 2.9), catpaint, e, .016)
    # A white tip, and toes.
    blob((tail[-1][0], .1, tail[-1][1]), (.235 if pose != 'scared' else .34,) * 3, Mat('tip', '#fff3e0', rough=.5, sss=.2), e)
    if pose == 'lick':      # One front paw up to the mouth, with the tongue out to meet it.
        paw = Mat('paw', '#fff3e0', rough=.5, sss=.25)
        furry(lambda x, y, z: capsule(x, y, z, (.02, -.45, .75), (.22, -1.05, .82), .25, .20), (-.4, -1.45, .4), (.6, -.1, 1.2), catpaint, e, .016)
        blob((.27, -1.17, .93), (.24, .2, .26), paw, e)
        for t in (-.08, .07): tube([(.27 + t, -1.36, 1.12), (.27 + t, -1.39, 1.0)], .014, ink, e)
    for foot in feet:
        if foot and foot[1] < 0:
            fx, fy = foot
            for t in (.02, .17): tube([(fx + t, fy - .225, .20), (fx + t + .02, fy - .22, .12), (fx + t + .03, fy - .19, .06)], .012, ink, e)

def feline(pose):
    catbody(pose)
    eyes, mouth, kw = dict(a=('dot', 'smirk', {}), b=('dot', 'smirk', {}), smug=('happy', 'grin', {}), scared=('huge', 'frown', dict(eye='#ffd23f')), lick=('happy', 'blep', {}))[pose]
    head = cat(GINGER, eyes, mouth, **kw)
    for o in list(head.children):      # Only the head is wanted: the sitting body and its paws go.
        bpy.context.view_layer.update()
        if sum((o.matrix_local @ Vector(c)).z for c in o.bound_box) / 8 < .5: bpy.data.objects.remove(o)
    s = .93; head.scale = (s,) * 3; head.location = (.66, -.36, .50); head.rotation_euler = (0, 0, .16)

# The same as PLAYERS in table.ts.
COLOURS = ('#ff4d5e', '#3fa7ff', '#ffc93d', '#4ecb71', '#b07cff', '#ff8c3a', '#ff8fc8', '#2fc9c0')
def camera(colour):
    e = empty('cam', (0, 0, 0)); body = gloss('cambody' + colour, colour, rough=.3, coat=.8); dark = gloss('camdark', '#2b2336', rough=.25); silver = Mat('silver', '#e8ecf2', rough=.2, metal=.9)
    solid('body', lambda x, y, z: sup(x, y, z, (0, 0, .9), (1.45, .55, .88), 4.5), (-1.6, -.7, -.1), (1.6, .7, 1.95), body, .02, e)
    solid('top', lambda x, y, z: sup(x, y, z, (0, 0, 1.55), (1.47, .57, .22), 5.), (-1.6, -.7, 1.3), (1.6, .7, 1.95), body, .02, e)
    solid('hump', lambda x, y, z: sup(x, y, z, (-.1, 0, 1.92), (.55, .42, .28), 4.), (-.8, -.5, 1.5), (.6, .5, 2.3), silver, .02, e)
    def ring(R, y, mat, depth=.14):
        v, f = lathe([(1e-3, depth), (R * .88, depth), (R, depth * .6), (R, 0)], 72); o = obj('ring', v, f, mat, e); o.rotation_euler = (math.radians(90), 0, 0); o.location = (0, y, .82)
    ring(.80, -.55, silver); ring(.66, -.66, dark); ring(.48, -.74, gloss('glass', '#2f5fd0', rough=.03), .08)
    blob((0, -.80, .82), (.27, .07, .27), ink, e); blob((-.17, -.87, 1.00), (.12, .03, .12), white, e); blob((.14, -.86, .68), (.05, .02, .05), white, e)
    solid('flash', lambda x, y, z: sup(x, y, z, (.92, -.52, 1.55), (.30, .14, .17), 4.), (.55, -.75, 1.3), (1.3, -.3, 1.8), Mat('flashm', '#fff8d0', rough=.1, emit='#fff2a0', power=1.2), .012, e)
    blob((-.95, 0, 1.90), (.26, .26, .14), gloss('shutter', '#ffd23f'), e)
    for s in (-1, 1): blob((s * 1.08, -.56, .62), (.17, .04, .11), blush, e)

def shoot(name, build, look=1.15, across=5.6, elev=8):
    clear(); lamps(); build()
    aim((0, 0, look), math.radians(elev), 30, across); cam.dof.use_dof = False
    setup(.4 if quick else .9, 24 if quick else 96, True, (-500, -500, 500, 500)); S.view_settings.exposure = .1; render('photobomb-' + name)

# ---------- the picnic table from above; 100 game units are 1 here, and game y down is -y
def picnic():
    clear(); R = random.Random(11)
    area((-7, 9, 13), (0, 0, 0), 5., '#fff0cc', 3000); area((9, -7, 8), (0, 0, 0), 4., '#ffc4a0', 800); area((8, 10, 7), (0, 0, 0), 4., '#bfe4ff', 600)
    w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#fff0d8'); w.node_tree.nodes['Background'].inputs[1].default_value = .5
    woods = []
    for k, h in enumerate(('#9c5c30', '#a86837', '#8f532b')):
        m = Mat('plank%d' % k, h, rough=.45, coat=.2); (x, y, z), co = m.xyz()
        mp = m.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.25, 2.6, 1); mp.inputs['Location'].default_value = (k * 7, k * 3, 0); m.link(co, mp.inputs[0])
        n = m.add('ShaderNodeTexNoise', i_Scale=1.3, i_Detail=4., i_Distortion=1.2); m.link(mp.outputs[0], n.inputs['Vector'])
        m.color(m.mix(m.ramp(m.math('ABSOLUTE', m.math('SINE', m.math('MULTIPLY', n.outputs[0], 30.))), [(0, '#000000'), (.6, '#ffffff')]), '#6e3818', h)); woods.append(m)
    def box(c, r, mat, p=6., step_=.04):
        solid('box', lambda x, y, z: sup(x, y, z, c, r, p), tuple(a - b - .06 for a, b in zip(c, r)), tuple(a + b + .06 for a, b in zip(c, r)), mat, step_)
    for i in range(-9, 10): box((R.uniform(-.3, .3), i * 1.32, -.36), (8.2, .63, .20), woods[i % 3], 8., .05)
    obj('gap', [(-20, -20, -.6), (20, -20, -.6), (20, 20, -.6), (-20, 20, -.6)], [(0, 1, 2, 3)], Mat('gapm', '#3a1a0a', rough=1.))
    # The cloth, blue gingham, a little rumpled.
    m = Mat('gingham', rough=.85, sss=.05); (x, y, _), co = m.xyz()
    g = lambda v: m.math('GREATER_THAN', m.math('SINE', m.math('MULTIPLY', v, math.pi / .42)), 0.)
    m.color(m.ramp(m.math('MULTIPLY', m.math('ADD', g(x), g(y)), .5), [(0., '#fbf6ea'), (.5, '#86cdee'), (1., '#3a9bd8')], False)); bumpy(m, 40., .2, .01)
    nx, ny = 260, 130; X, Y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
    CX = X * (5.75 + .07 * np.sin(Y * 8)); CY = -.05 + Y * (2.75 + .06 * np.sin(X * 17))
    Z = -.10 + .025 * np.sin(CX * 1.7 + CY) + .015 * np.sin(CY * 3 - CX * .7) - .05 * np.maximum(0, (np.maximum(np.abs(X), np.abs(Y)) - .93) / .07)
    cloth = obj('cloth', np.c_[CX.ravel(), CY.ravel(), Z.ravel()], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)], m)
    def plate(at, r, c='#fff6e6'):
        v, f = lathe([(1e-3, .06), (r * .72, .06), (r * .9, .14), (r, .17), (r * .97, .10), (r * .7, .0)], 96); obj('plate', v, f, gloss('pl' + c, c, rough=.2)).location = (at[0], at[1], -.12)
    cookie, chip = toasted('cookie', '#e3a455', '#b9702a', 3.), gloss('chip', '#4a2410', rough=.3)
    def cookies(cx, cy):
        plate((cx, cy), 1.05, '#ff9fb0')
        for dx, dy, z in ((-.35, -.1, .08), (.38, -.28, .1), (.1, .36, .12), (.05, -.02, .3)):
            blob((cx + dx, cy + dy, z), (.42, .42, .14), cookie, None)
            for _ in range(6): a, d = R.uniform(0, 6.3), R.uniform(0, .3); blob((cx + dx + d * math.cos(a), cy + dy + d * math.sin(a), z + .12), (.06, .06, .05), chip, None)
    def melon(cx, cy, turn):
        flesh_, rind, pith, pip = gloss('melon', '#ff4757', sss=.4), gloss('rind', '#2f9a3a', rough=.3), gloss('pith', '#e9f7c4', rough=.4), gloss('pip', '#2a1420')
        ca, sa = math.cos(turn), math.sin(turn)
        def wedge(r0, r1, z, mat, hi):
            def f(x, y, zz):
                u, v_ = (x - cx) * ca + (y - cy) * sa, -(x - cx) * sa + (y - cy) * ca; d = np.hypot(u, v_)
                return smax(smax(smax(d - r1, r0 - d, .03), np.abs(u) - v_ * 1.1, .05), np.abs(zz - z) - hi, .06)
            solid('melon', f, (cx - 1.6, cy - 1.6, z - .3), (cx + 1.6, cy + 1.6, z + .3), mat, .03)
        wedge(0, 1.12, .10, flesh_, .16); wedge(1.10, 1.24, .08, pith, .14); wedge(1.22, 1.45, .08, rind, .16)
        for d, a in ((.55, 0), (.8, -.3), (.8, .3), (.95, 0)):
            u, v_ = d * math.sin(a), d * math.cos(a); blob((cx + u * ca - v_ * sa, cy + u * sa + v_ * ca, .27), (.055, .085, .04), pip, None, (0, 0, turn + a))
    def grapes(cx, cy):
        m_ = gloss('grape', '#8a4fd0', rough=.12, sss=.3)
        for row, n_ in enumerate((4, 5, 4, 3, 2, 1)):
            for i in range(n_): blob((cx + (i - (n_ - 1) / 2) * .34 + R.uniform(-.05, .05), cy - row * .29, .12 + .06 * (row % 2) + R.uniform(0, .05)), (.21,) * 3, m_, None)
        tube([(cx, cy + .1, .2), (cx + .1, cy + .45, .25), (cx + .3, cy + .6, .2)], .05, Mat('gstem', '#6a7a2a'), None)
        for s in (-1, 1): blob((cx + s * .35, cy + .42, .06), (.36, .22, .05), gloss('gleaf', '#4fae3a', rough=.4), None, (0, 0, s * .5))
    def cheese(cx, cy):
        m_ = gloss('cheese', '#ffd23f', rough=.35, coat=.3); holes = [(R.uniform(-.6, .5), R.uniform(-.35, .35), R.uniform(.08, .17)) for _ in range(9)]
        def f(x, y, z):
            u, v_ = x - cx, y - cy; s = smax(smax(np.abs(v_) - (.62 - (u + .9) * .33), np.abs(u) - .9, .06), np.abs(z - .15) - .28, .06)
            for hx, hy, r in holes: s = smax(s, r - np.sqrt((u - hx) ** 2 + (v_ - hy) ** 2 + (z - .43) ** 2), .03)
            return s
        solid('cheese', f, (cx - 1, cy - .8, -.2), (cx + 1, cy + .8, .55), m_, .02)
    def sandwich(cx, cy, turn):
        bread, crust = toasted('bread', '#ffe8b8', '#f0c272', 4.), toasted('crust', '#c9802f', '#9a5a18', 4.)
        ca, sa = math.cos(turn), math.sin(turn)
        def tri(r, z, h, mat):
            def f(x, y, zz):
                u, v_ = (x - cx) * ca + (y - cy) * sa, -(x - cx) * sa + (y - cy) * ca
                return smax(smax(smax(-u - r * .62, -v_ - r * .62, .08), (u + v_) * .707 - r * .26, .08), np.abs(zz - z) - h, .05)
            solid('tri', f, (cx - 1.7, cy - 1.7, z - .25), (cx + 1.7, cy + 1.7, z + .25), mat, .03)
        tri(1.2, .02, .10, crust); tri(1.22, .17, .06, gloss('slet', '#6ccf45', rough=.5)); tri(1.14, .27, .05, gloss('sham', '#ff8a8f', rough=.4)); tri(1.12, .39, .09, bread)
    def berries(cx, cy):
        plate((cx, cy), .8)
        for dx, dy in ((-.25, .1), (.25, .18), (.05, -.28)):
            blob((cx + dx, cy + dy, .2), (.26, .3, .22), gloss('tberry', '#ff2f45', sss=.3), None, (0, 0, R.uniform(-.5, .5)))
            for i in range(5): a = i * 1.26; blob((cx + dx + .09 * math.cos(a), cy + dy + .2 + .09 * math.sin(a), .38), (.11, .05, .03), gloss('tleaf', '#46b53a', rough=.4), None, (0, 0, a))
    def daisy(cx, cy):
        for i in range(8): a = i * math.pi / 4; blob((cx + .17 * math.cos(a), cy + .17 * math.sin(a), -.08), (.18, .085, .04), gloss('dais', '#ffffff', rough=.4), None, (0, 0, a))
        blob((cx, cy, -.03), (.11, .11, .08), gloss('daisc', '#ffc21f'), None)
    def ladybug(cx, cy):
        blob((cx, cy, -.02), (.23, .28, .16), gloss('lady', '#e3122f', rough=.08), None); blob((cx, cy + .27, -.02), (.14, .12, .11), ink, None)
        for dx, dy in ((-.1, .06), (.11, -.02), (-.08, -.15), (.08, .14)): blob((cx + dx, cy + dy, .12), (.05, .05, .025), ink, None)
    # Kept to the far ends and corners: the middle is for the picture.
    cookies(-4.55, 5.9); melon(3.6, 5.7, -.4); grapes(1.0, 6.9); sandwich(-1.6, 6.7, .3); cheese(4.4, -6.0); berries(-4.2, -5.9); melon(-1.2, -7.0, 2.6); cookies(1.7, -6.8)
    cheese(-4.3, 9.4); berries(3.6, 9.2); sandwich(.2, 9.6, 2.0); grapes(4.6, -9.0); sandwich(-3.2, -9.4, -1.2); berries(.6, -9.7)
    ladybug(4.45, 2.35); daisy(-4.7, 3.35); daisy(-4.3, 3.6); daisy(4.75, -3.35); daisy(-4.9, -3.5); daisy(1.9, 3.55)
    aim((0, 0, 0), math.radians(89.9), 45, 10.0); cam.dof.use_dof = False
    setup(.3 if quick else 1., 16 if quick else 64); S.view_settings.exposure = 0; render('photobomb-table')

def pack():
    from PIL import Image, ImageFilter, ImageDraw
    P = os.path.join(OUT, '..', '..', 'public', 'art')
    im = lambda n, mode='RGBA': Image.open(os.path.join(OUT, f'photobomb-{n}.png')).convert(mode)
    def save(i, n, q=86): i.save(os.path.join(P, n + '.webp'), quality=q, method=6)
    def group(names, wide, like=None):
        """Cuts every mood of one thing by the same box, so changing its face does not move it. wide is in game units,
        or with `like`, a (game width, names) to take the scale from."""
        def bbox(ns):
            boxes = [im(n).getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox() for n in ns]
            return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        box = bbox(names); of = bbox(like) if like else box; k = wide * 2.4 / (of[2] - of[0])
        out = [im(n).crop(box).resize((round((box[2] - box[0]) * k), round((box[3] - box[1]) * k)), Image.LANCZOS) for n in names]
        for n, o in zip(names, out): save(o, 'photobomb-' + n)
        return out
    foods = {k: group([f'{k}-happy', f'{k}-mad'], v[1]) for k, v in FOODS.items()}
    walking = ['cat-a', 'cat-b', 'cat-smug', 'cat-lick']; cats_ = group(walking, 244); group(['cat-scared'], 244, walking)
    for i in range(len(COLOURS)): group([f'camera{i}'], 150)
    # The table: darker towards the ends, see-through at the very sides, and a blurred copy for wide windows.
    c = im('table', 'RGB'); W, H = c.size
    x = (np.arange(W) + .5) / W * 1350 - 675; y = (np.arange(H) + .5) / H * 2300 - 1150; X, Y = np.meshgrid(x, y)
    a = np.asarray(c, float) * (1 - .45 * np.clip((np.hypot(X, Y * .72) - 500) / 500, 0, 1) ** 1.3)[..., None]
    save(Image.fromarray(np.dstack([a, 255 * np.clip((675 - np.abs(X)) / 110, 0, 1)]).clip(0, 255).astype('uint8'), 'RGBA'), 'photobomb-table', 80)
    save(c.crop((0, (H - W) // 2, W, (H + W) // 2)).resize((64, 64)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .6)), 'photobomb-table-far')
    if not has('menu'): return
    # The menu picture: a snapshot with the cat square in the middle of it, put together as the game does.
    s = 2.0; FW, FH, FY = 400, 370, -25
    k = W / 1350; photo = c.crop((round((-FW / 2 + 675) * k), round((FY - FH / 2 + 1150) * k), round((FW / 2 + 675) * k), round((FY + FH / 2 + 1150) * k))).resize((int(FW * s), int(FH * s)), Image.LANCZOS).convert('RGBA')
    def put(pic, x_, foot, wide):
        t = pic.resize((int(wide * s), int(wide * s * pic.height / pic.width)), Image.LANCZOS)
        cx, fy = (x_ + FW / 2) * s, (foot - FY + FH / 2) * s
        sh = Image.new('RGBA', photo.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - wide * s * .42, fy - 20 * s, cx + wide * s * .42, fy + 10 * s), fill=(30, 10, 0, 90))
        photo.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * s))); photo.paste(t, (round(cx - t.width / 2), round(fy - t.height + 6 * s)), t)
    put(foods['taco'][1], -128, 25, 190); put(foods['cupcake'][1], 130, 20, 148); put(foods['pancakes'][1], 8, 0, 160)
    put(cats_[2], -2, 160, 290)
    card = Image.new('RGBA', (photo.width + 70, photo.height + 190), (255, 250, 240, 255)); card.paste(photo, (35, 35))
    d = ImageDraw.Draw(card); hx, hy = card.width / 2, card.height - 78
    for dx, dy, rx, ry in ((0, 18, 42, 34), (-52, -20, 18, 23), (-19, -42, 18, 23), (19, -42, 18, 23), (52, -20, 18, 23)): d.ellipse((hx + dx - rx, hy + dy - ry, hx + dx + rx, hy + dy + ry), fill=(255, 111, 139, 255))
    mask_ = Image.new('L', card.size, 0); ImageDraw.Draw(mask_).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 30, fill=255); card.putalpha(mask_)
    card = card.rotate(7, Image.BICUBIC, expand=True); fit = 900 / max(card.size); card = card.resize((round(card.width * fit), round(card.height * fit)), Image.LANCZOS)
    out = Image.new('RGBA', (1000, 1000), (0, 0, 0, 0)); at = ((1000 - card.width) // 2, (1000 - card.height) // 2)
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0)); sh.paste((20, 5, 0, 130), (at[0] + 14, at[1] + 26), card.getchannel('A')); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20))); out.alpha_composite(card, at)
    save(out, 'menu-photobomb', 88)
    total = 0
    for f in sorted(os.listdir(P)):
        if f.startswith(('photobomb-', 'menu-photobomb')): n = os.path.getsize(os.path.join(P, f)); total += n; print(f, n // 1024, 'KB')
    print('total', total // 1024, 'KB')

want = [a for a in ARGS if a != 'quick']
def has(k): return any(a == k or a.startswith(k + ':') for a in want)
def only(k): return next((a.split(':')[1].split(',') for a in want if a.startswith(k + ':')), None)
if has('foods'):
    for k, (fn, _) in FOODS.items():
        if only('foods') and k not in only('foods'): continue
        for mood in ('happy', 'mad'): shoot(f'{k}-{mood}', lambda: fn(mood))
if has('cat'):
    for p in only('cat') or ('a', 'b', 'smug', 'scared', 'lick'): shoot('cat-' + p, lambda: feline(p), 1.3, 6.4)
if has('camera'):
    for i, c in enumerate(COLOURS):
        if not only('camera') or str(i) in only('camera'): shoot(f'camera{i}', lambda: camera(c), 1.1, 4.6, 22)
if has('table'): picnic()
if 'pack' in want: pack()
