"""Donut Roulette. donut.py cloth|donuts N|menu|look"""
import sys; job = sys.argv[1]; sys.argv[1] = 'none'
from sushi import *
from shapes import smin, smax
what = job
for o in list(col.objects):
    if o is not C: bpy.data.objects.remove(o)
area((-4, 4.5, 8.), (0, 0, 0), 3.4, '#fff0dc', 900); area((5, -3, 5), (0, 0, 0), 3., '#ffd0ea', 330); area((3, 6, 5), (0, 0, 0), 3., '#d8e4ff', 260)
w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#ffd9e6'); w.node_tree.nodes['Background'].inputs[1].default_value = .5
ICING = [('strawberry', '#ff7fae'), ('mint', '#7fe0c0'), ('blueberry', '#7f9cff'), ('lemon', '#ffd84f'), ('grape', '#b98aff'), ('orange', '#ff9f4a'), ('choc', '#6b3a2a'), ('vanilla', '#fff3df'), ('cherry', '#e8364f'), ('sky', '#6fd0f5')]
dough = Mat('dough', '#e2a35c', rough=.55, sss=.35, sss_r=(1, .6, .3)); (_, _, dz), dc = dough.xyz(); dn = dough.add('ShaderNodeTexNoise', i_Scale=14., i_Detail=3.); dough.bump(dn.outputs[0], .25, .03)
dough.color(dough.ramp(dough.math('ABSOLUTE', dz), [(.0, '#ffe2ab'), (.10, '#f0b86e'), (.30, '#c67f3c')]))
crumb = Mat('crumb', '#ffe7b8', rough=.8, sss=.4)
SPR = [Mat('s' + c, c, rough=.2, coat=.8) for c in ('#ff5c8a', '#ffe14d', '#5cd6ff', '#ffffff', '#8be36b')]
def ring(x, y, z, r=.86, a=.46, b=.40): q = np.hypot(x, y) - r; return (np.sqrt((q / a) ** 2 + (z / b) ** 2) - 1) * b
BITES = [(1.15, .75, .52), (.75, 1.25, .46), (-1.2, .45, .55), (-1.1, -.65, .5), (-.35, -1.3, .52)]
def donut(color, bites=0, seed=1, at=(0, 0, 0)):
    e = empty('donut', at); ice = Mat('ice', color, rough=.14, coat=1., sss=.3, sss_r=(1, .6, .6), coat_rough=.05)
    def gone(x, y, z):
        s = np.full_like(x, 9.)
        for bx, by, br in BITES[:bites]:
            for t in (-.32, 0, .32): s = np.minimum(s, np.hypot(x - bx - t * by * .9, y - by + t * bx * .9) - br * (.80 if t else 1))
        return s
    def base(x, y, z): s = ring(x, y, z); return smax(s, -gone(x, y, z), .03) if bites else s
    def top(x, y, z):
        a = np.arctan2(y, x); edge = .05 + .055 * np.sin(a * 7 + seed) + .035 * np.sin(a * 12 + 2)
        s = smax(ring(x, y, z, .86, .475, .445), edge - z, .07); return smax(s, -gone(x, y, z) - .015, .03) if bites else s
    solid('dough', base, (-1.5, -1.5, -.6), (1.5, 1.5, .6), dough, .022, e); solid('ice', top, (-1.5, -1.5, -.2), (1.5, 1.5, .6), ice, .018, e)
    r = random.Random(seed)
    for i in range(46):
        a, q = i * 2.399 + r.uniform(-.2, .2), .86 + r.uniform(-.29, .29); x, y = q * math.cos(a), q * math.sin(a)
        if bites and float(gone(np.array(x), np.array(y), np.array(0.))) < .06: continue
        z = .445 * math.sqrt(max(0, 1 - ((q - .86) / .475) ** 2)); lean = Vector(((q - .86) * math.cos(a), (q - .86) * math.sin(a), .55)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        o = blob((0, 0, 0), (.028, .028, .085), SPR[(i + seed) % (5 if color != '#fff3df' else 3)], e); o.rotation_mode = 'QUATERNION'
        m = Matrix.Translation((x, y, z + .012)) @ lean @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'); o.rotation_quaternion = m.to_quaternion(); o.location = m.translation
    return e
def cloth():
    m = Mat('cloth', '#ffd6e2', rough=.95); m.b.inputs['Sheen Weight'].default_value = .5; (x, y, _), _c = m.xyz()
    f = lambda v: m.math('GREATER_THAN', m.math('SINE', m.math('MULTIPLY', v, math.pi / .62)), 0.)
    s = m.math('ADD', f(x), f(y)); m.color(m.ramp(m.math('MULTIPLY', s, .5), [(.0, '#fff7f3'), (.5, '#ffc9da'), (1., '#ff9dbd')], False))
    wx = m.add('ShaderNodeTexWave', i_Scale=11.); wx.bands_direction = 'X'; wy = m.add('ShaderNodeTexWave', i_Scale=11.); wy.bands_direction = 'Y'; tc = m.add('ShaderNodeTexCoord')
    for q in (wx, wy): m.link(tc.outputs['Object'], q.inputs['Vector'])
    m.bump(m.math('ADD', wx.outputs[1], wy.outputs[1]), .25, .01)
    g = np.linspace(-9, 9, 200); X, Y = np.meshgrid(g, g); Z = .035 * np.sin(X * .9 + Y * .5) + .03 * np.sin(Y * 1.3 - X * .4)
    obj('cloth', np.c_[X.ravel(), Y.ravel(), Z.ravel()], [(j * 200 + i, j * 200 + i + 1, (j + 1) * 200 + i + 1, (j + 1) * 200 + i) for j in range(199) for i in range(199)], m)
def over(across): aim((0, 0, 0), math.radians(89.9), 16, across)
cam.dof.use_dof = False; S.view_settings.exposure = 0
if what == 'cloth': cloth(); over(9.5); setup(1.2, 48); render('cloth')
if what == 'donuts':
    for n, c in ICING[int(sys.argv[2])::2]:
        for b in (0, 2, 5):
            donut(c, b, len(n)); ground(-.42); over(3.6); setup(.42, 48, True, (-500, -500, 500, 500)); render(f'donut-{n}-{b}')
            for o in list(col.objects):
                if o is not C and o.type != 'LIGHT': bpy.data.objects.remove(o)
if what == 'menu':
    ground(-.44)
    for c, b, x, y, z, s in (('#7fe0c0', 0, -1.0, .75, 0, 1.2), ('#ffd84f', 0, 1.15, .65, 0, 1.2), ('#ff7fae', 0, .05, -.75, .62, 1.3)):
        e = donut(c, b, int(s * 10)); e.location = (x, y, z); e.scale = (s,) * 3; e.rotation_euler = (.16 if z else 0, 0, .3)
    aim((0, .1, .1), math.radians(56), 15, 5.7); setup(1., 80, True, (-500, -500, 500, 500)); render('menu-donut')
if what == 'look':
    cloth()
    for i, (n, c) in enumerate(ICING[:7]): donut(c, (0, 0, 2, 0, 5, 0, 0)[i], i, ((i % 4 - 1.5) * 2.5 + (1.2 if i > 3 else 0), 1.4 - (i // 4) * 2.8, .42))
    over(9.5); setup(.7, 40, crop=(-520, -400, 520, 400)); render('donut-look')
