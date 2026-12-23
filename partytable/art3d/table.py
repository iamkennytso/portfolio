"""The New York slice shop under Pizza Roulette, from straight above. table.py [quick]. 100 game units are 1 here."""
import sys; quick = 'quick' in sys.argv; sys.argv[1:] = ['none']
from sushi import *
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
R = random.Random(7)
area((-7, 9, 13), (0, 0, 0), 5., '#ffe6c4', 3000); area((9, -7, 8), (0, 0, 0), 4., '#ff9a86', 750); area((8, 10, 7), (0, 0, 0), 4., '#9fd8ff', 650)
w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffdcb8'); w.node_tree.nodes['Background'].inputs[1].default_value = .45

# ---------- the cloth, wipe-clean vinyl
m = Mat('cloth', rough=.6, coat=.12, coat_rough=.4); (x, y, _), co = m.xyz()
f = lambda v: m.math('GREATER_THAN', m.math('SINE', m.math('MULTIPLY', v, math.pi / .56)), 0.)
m.color(m.ramp(m.math('MULTIPLY', m.math('ADD', f(x), f(y)), .5), [(0., '#fff3e2'), (.5, '#e0474a'), (1., '#b3121f')], False))
g = np.linspace(-13, 13, 240); X, Y = np.meshgrid(g, g); Z = .03 * np.sin(X * .8 + Y * .5) + .025 * np.sin(Y * 1.1 - X * .4)
obj('cloth', np.c_[X.ravel(), Y.ravel(), Z.ravel()], [(j * 240 + i, j * 240 + i + 1, (j + 1) * 240 + i + 1, (j + 1) * 240 + i) for j in range(239) for i in range(239)], m)

# ---------- the tray, scratched by a thousand pies
tin = Mat('tin', '#d5d8dc', rough=.38, metal=.55); n = tin.add('ShaderNodeTexNoise', i_Scale=3., i_Detail=5.); (tx, ty, _), tco = tin.xyz()
ring = tin.math('SINE', tin.math('MULTIPLY', tin.math('SQRT', tin.math('ADD', tin.math('MULTIPLY', tx, tx), tin.math('MULTIPLY', ty, ty))), 70.))
tin.link(tin.ramp(n.outputs[0], [(.3, '#3c3c3c'), (.7, '#8a8a8a')]), tin.b.inputs['Roughness']); tin.bump(ring, .08, .01)
tin.color(tin.mix(tin.ramp(n.outputs[0], [(.35, '#000000'), (.75, '#ffffff')]), '#aeb4bc', '#dfe3e8'))
v, fa = lathe([(1e-3, .12), (4.3, .12), (4.42, .14), (4.56, .27), (4.66, .30), (4.74, .27), (4.74, .20), (4.6, .06)], 160); obj('tray', v, fa, tin)
crumb = Mat('crumb', '#d99a4e', rough=.7); oil = Mat('oil', '#b98a52', rough=.05, coat=1.); basil = Mat('basil', '#3f8f35', rough=.5)
for i in range(120): a, q = R.uniform(0, 6.3), 4.2 * math.sqrt(R.random()); s = R.uniform(.018, .06); blob((q * math.cos(a), q * math.sin(a), .14), (s, s * .8, s * .6), basil if i % 9 == 0 else crumb, None, (0, 0, a))
for i in range(26): a, q = R.uniform(0, 6.3), 3.9 * math.sqrt(R.random()); s = R.uniform(.03, .11); blob((q * math.cos(a), q * math.sin(a), .118), (s, s * R.uniform(.7, 1), .012), oil, None)

# ---------- shakers
chrome = Mat('chrome', '#e8e8ea', rough=.12, metal=1.); hole = Mat('hole', '#17120f', rough=.6); glass = Mat('glass', '#dff2ee', rough=.05, coat=1.); glass.b.inputs['Transmission Weight'].default_value = .85
cheese = Mat('cheese', '#fff0c0', rough=.8); chili = Mat('chili', '#c81e12', rough=.4, coat=.4); seed = Mat('seed', '#f2c14e', rough=.5)
def shaker(px, py, mats, big):
    e = empty('s', (px, py, 0))
    for prof, mat in (([(1e-3, .02), (.66, .02), (.74, .1), (.74, 1.0), (.62, 1.25)], glass), ([(.55, .05), (.6, .9), (1e-3, .95)], mats[0]), ([(.70, 1.2), (.72, 1.45), (.66, 1.56), (.45, 1.68), (.2, 1.74), (1e-3, 1.75)], chrome)):
        v, fa = lathe(prof, 72); obj('j', v, fa, mat, None).parent = e
    for r, k in ((0, 1), (.2, 6), (.4, 11)):
        for i in range(k): a = i * 2 * math.pi / k; blob((r * math.cos(a), r * math.sin(a), 1.755 - r * r * .45), (.055, .055, .02), hole, e)
    for i in range(150):
        a, q = R.uniform(0, 6.3), .75 + abs(R.gauss(0, .38)); s = R.uniform(.018, .045) * big; blob((px + q * math.cos(a), py + q * math.sin(a), .05), (s, s * R.uniform(.4, .9), s * .5), mats[i % len(mats)], None, (R.uniform(-.4, .4), 0, a * 3))
shaker(-4.12, 4.12, (cheese,), .9); shaker(4.12, 4.12, (chili, chili, chili, seed), 1.25)

# ---------- a cab, a plate and napkin, above
cab = Mat('cab', '#ffc20e', rough=.18, coat=1.); tyre = Mat('tyre', '#1b1a1c', rough=.6); pane = Mat('pane', '#1d2b3a', rough=.05, coat=1.); lamp = Mat('lamp', '#fff6d0', emit='#fff0b0', power=1.6); tail = Mat('tail', '#e0202a', rough=.2, coat=1.)
def taxi(at, turn):
    e = empty('taxi', at); e.rotation_euler.z = turn
    box = lambda c, r, mat, p=4.: solid('t', lambda x, y, z: sup(x, y, z, c, r, p), [c[i] - r[i] - .1 for i in range(3)], [c[i] + r[i] + .1 for i in range(3)], mat, .03, e, 3)
    box((0, 0, .5), (1.75, .82, .36), cab); box((-.12, 0, .92), (1.0, .70, .34), pane); box((-.12, 0, 1.14), (.72, .62, .16), cab)
    for sx in (-1.08, 1.08):
        for sy in (-1, 1): blob((sx, sy * .74, .3), (.34, .15, .32), tyre, e)
    for sy in (-1, 1):
        blob((1.68, sy * .52, .58), (.09, .17, .12), lamp, e); blob((-1.70, sy * .54, .58), (.07, .17, .11), tail, e)
        for i in range(12): box((-1.02 + i * .17, sy * (.795 - .05 * (i % 2)), .80), (.085, .03, .07), tyre if i % 2 else white, 6.)
    for k in range(8):
        for j in range(2): box((1.02 + .10 * j, -.35 + k * .10, .855), (.05, .05, .012), tyre if (k + j) % 2 else white, 8.)
    box((-.12, 0, 1.34), (.15, .36, .10), white); return e
taxi((2.15, 8.3, 0), -.42)
paper = Mat('paper', '#d9d5cc', rough=.85); red = Mat('red', '#d3202c', rough=.35, coat=.5)
v = []; N = 180; prof = [(1e-3, .06), (1.30, .06), (1.42, .16), (1.50, .30), (1.88, .42), (1.98, .43), (2.0, .36)]
for r, z in prof: v += [(r * math.cos(a), r * math.sin(a), z + (.05 * math.cos(a * 48) if 1.40 < r < 1.99 else 0)) for a in np.linspace(0, 2 * math.pi, N, endpoint=False)]
o = obj('plate', v, [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(len(prof) - 1) for i in range(N)], paper); o.location = (-2.5, 8.0, 0)
def napkin(at, turn, s):
    for i in range(3):
        o = obj('nap', [(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0), (-s, -s, .03), (s, -s, .03), (s, s, .03), (-s, s, .03)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], paper, smooth=False); o.location = (at[0] + i * .05, at[1] - i * .04, at[2] + i * .035); o.rotation_euler.z = turn + i * .09
        b = o.modifiers.new('b', 'BEVEL'); b.width = .012; b.segments = 2
# Somebody has already been here: a folded napkin and the crusts they left.
napkin((-1.0, 6.35, .03), .5, .62)
crust = Mat('crust', '#c9843a', rough=.55, sss=.2, sss_r=(1, .6, .3)); cn = crust.add('ShaderNodeTexNoise', i_Scale=2.6, i_Detail=3.); crust.color(crust.ramp(cn.outputs[0], [(.3, '#8f4a18'), (.5, '#cf8a3e'), (.7, '#f0c078')])); crust.bump(cn.outputs[0], .5, .05)
for px, py, t, bend in ((-2.75, 8.35, .35, .30), (-2.25, 7.55, -.5, -.28)):
    k = empty('crust', (px, py, .28)); k.rotation_euler.z = t; tube([(q, bend * (1 - q * q), 0) for q in np.linspace(-.8, .8, 7)], .2, crust, k)
for i in range(22): a, q = R.uniform(0, 6.3), 1.2 * math.sqrt(R.random()); d = R.uniform(.02, .055); blob((-2.5 + q * math.cos(a), 8 + q * math.sin(a), .09), (d, d * .8, d * .6), crumb, None)

# ---------- cola and garlic knots, below
cola = Mat('cola', '#3a1206', rough=.04, coat=1.); ice = Mat('ice', '#dcecf5', rough=.02, coat=1.); ice.b.inputs['Transmission Weight'].default_value = .93
e = empty('cup', (-2.75, -7.5, 0))
for prof, mat in (([(.78, .02), (1.0, 1.9), (1.06, 1.98), (1.10, 1.92), (1.04, 1.86), (.95, 1.8), (.80, .1)], red), ([(.93, 1.62), (1e-3, 1.62)], cola)): v, fa = lathe(prof, 90); obj('c', v, fa, mat).parent = e
for px, py, t in ((-.38, .3, .3), (.36, .38, .9), (.05, -.42, 1.7), (-.5, -.28, 2.2)):
    o = solid('ice', lambda x, y, z: sup(x, y, z, (0, 0, 0), (.29, .29, .24), 7.), (-.35,) * 3, (.35,) * 3, ice, .025, e, 3); o.location = (px, py, 1.62); o.rotation_euler = (.2, .15, t)
for i in range(9): q = i / 8; p = lambda q: (.35 + q * 1.0, -.05 + q * .75, 1.6 + q * 1.1); tube([p(q), p(q + .06), p(q + .125)], .085, red if i % 2 else paper, e)
dough = Mat('knot', '#d98a35', rough=.35, coat=.5, sss=.25, sss_r=(1, .6, .3)); (_, _, dz), dc = dough.xyz('Generated'); dough.color(dough.ramp(dz, [(.15, '#f3c878'), (.55, '#dc8e38'), (.95, '#a9571b')]))
tray = Mat('basket', '#c4161f', rough=.3, coat=.6); wax = Mat('wax', rough=.5, coat=.2); (a1, a2, _), _c = wax.xyz(); h = lambda v: wax.math('GREATER_THAN', wax.math('SINE', wax.math('MULTIPLY', v, math.pi / .2)), 0.)
wax.color(wax.ramp(wax.math('MULTIPLY', wax.math('ADD', h(a1), h(a2)), .5), [(0., '#fffaf0'), (.5, '#a9d3a0'), (1., '#4f9f58')], False))
e = empty('knots', (1.95, -8.0, 0)); e.rotation_euler.z = .25
v, fa = lathe([(1.2, .03), (1.55, .6), (1.63, .66), (1.68, .58), (1.35, 0)], 100, .74); obj('k', v, fa, tray).parent = e
v, fa = lathe([(1e-3, .10), (1.1, .12), (1.48, .55)], 100, .74); v = [(x, y, z + (.05 * math.sin(math.atan2(y, x) * 9) if z > .3 else 0)) for x, y, z in v]; obj('k', v, fa, wax).parent = e
for i, (px, py, pz) in enumerate(((-.8, .1, .36), (.0, .48, .36), (.82, .12, .36), (.38, -.45, .36), (-.42, -.48, .36), (.03, .0, .74))):
    k = empty('knot', (px, py, pz)); k.parent = e; k.rotation_euler = (0, 0, i * 1.3); k.scale = (.155,) * 3
    tube([((math.sin(t) + 2 * math.sin(2 * t)) * .75, (math.cos(t) - 2 * math.cos(2 * t)) * .75, -math.sin(3 * t) * .9) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], .95, dough, k, True)
    for j in range(9): a, q = R.uniform(0, 6.3), R.uniform(0, 1.9); blob((q * math.cos(a), q * math.sin(a), 1.55 - q * .18), (.17, .1, .06), basil if j % 3 else cheese, k, (0, 0, a))

aim((0, 0, 0), math.radians(89.9), 40, 10.); cam.dof.use_dof = False
setup(.45 if quick else 1.3, 32 if quick else 56); S.view_settings.exposure = 0; render('pizza-table')
